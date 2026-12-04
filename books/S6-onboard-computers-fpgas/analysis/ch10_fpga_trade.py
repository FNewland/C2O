#!/usr/bin/env python3
"""S6 Chapter 10 - the payload-interface FPGA (EXTENSION E8): data-rate
requirements, the software feasibility screen, configuration-upset exposure
of an SRAM alternative, a weighted trade with sensitivity analysis, and the
LUT counts of two small functions from the open Yosys flow.

    python3 books/S6-onboard-computers-fpgas/analysis/ch10_fpga_trade.py

Writes results_ch10.json. Stdlib + numpy + PyYAML; Yosys (or the YoWASP
build `yowasp-yosys`) is used if present, otherwise the cached .stat files in
analysis/hdl_ch10/ and analysis/hdl_ch11/ are read.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
pay = yaml.safe_load(open(CFG / "subsystems" / "payload.yaml", encoding="utf-8"))
eps = yaml.safe_load(open(CFG / "subsystems" / "eps.yaml", encoding="utf-8"))
obdh = yaml.safe_load(open(CFG / "subsystems" / "obdh.yaml", encoding="utf-8"))
R = {}


def put(k, v, u, note=""):
    R[k] = dict(value=v, unit=u, note=note)


# ------------------------------------------------ payload data path (config)
px, bands, bpp = pay["pixels_across_track"], 4, pay["bits_per_pixel"]
line = pay["line_rate_hz"]
lines = 2048                                  # payload.yaml comment: 2048 lines/strip
pix_rate = px * bands * line
bit_rate = pix_rate * bpp
put("pixel_rate_Mpix_s", pix_rate / 1e6, "Mpixel/s", "8192 px x 4 bands x 244 Hz")
put("bit_rate_Mbit_s", bit_rate / 1e6, "Mbit/s", "check: payload.yaml data_rate_mbps 96")
put("byte_rate_MB_s", bit_rate / 8 / 1e6, "MB/s")
img_b = pay["image_size_mb"] * 1e6
put("readout_4MB_s", img_b * 8 / bit_rate, "s", "configured 4 MB frame")
phys = px * bands * bpp * lines / 8
put("physical_frame_MB", phys / 1e6, "MB", "8192 x 4 x 12 bit x 2048 lines")
put("readout_physical_s", phys * 8 / bit_rate, "s", "= lines / line rate")
put("strip_time_check_s", lines / line, "s")
put("store_images_raw", pay["total_storage_mb"] / pay["image_size_mb"], "images")

# ------------------------------------------------ software feasibility screen
dmips = 1.25 * 80          # E1: 1.25 DMIPS/MHz x 80 MHz, one core
base = obdh["cpu_baseline_pct"] / 100
free = dmips * (1 - base)
put("obc_dmips_core", dmips, "DMIPS")
put("obc_dmips_free", free, "DMIPS", "after the 35 % baseline load")
put("instr_per_pixel_free", free * 1e6 / pix_rate, "instr/pixel")
put("instr_per_pixel_whole_core", dmips * 1e6 / pix_rate, "instr/pixel")
put("instr_per_byte_free", free * 1e6 / (bit_rate / 8), "instr/byte")
put("instr_per_pixel_3x_free", 3 * free * 1e6 / pix_rate, "instr/pixel", "processor 3x faster")
put("p6_instr_per_pixel_400dmips", 400e6 / pix_rate, "instr/pixel", "Problem 10.6")
put("p1_lut4_64", int(np.ceil(63 / 3)), "LUT4", "Problem 10.1")
put("p1_lut6_64", int(np.ceil(63 / 5)), "LUT6", "Problem 10.1")
# CAN and RS-422 (E6) as candidate paths for raw pixels
put("can_ratio", bit_rate / 1e6, "x CAN 1 Mbit/s")
put("rs422_ratio", bit_rate / 2e6, "x RS-422 2 Mbit/s")

# ------------------------------------------------ power envelope (E8)
put("payload_power_w", eps["payload_power_w"], "W")
put("fpga_power_assumed_w", 1.5, "W", "[ASSUMPTION E8]")
put("fpga_share_of_payload", 1.5 / eps["payload_power_w"], "-")

# ------------------------------------------------ SRAM configuration exposure
# [ASSUMPTION A10.1] configuration memory 1.0e8 bits (mid-range SRAM FPGA;
# replace with the selected part's bitstream size). Per-bit rates: D1 rule
# 1-10 upsets/day/GB = 1.25e-10 to 1.25e-9 /bit/day; simulator training rate
# 4.95e-9 /bit/day (S6 NUMBERS H3b).
Nc = 1.0e8
rates = {"D1_low": 1.25e-10, "D1_high": 1.25e-9, "simulator": 4.95e-9}
for k, lam in rates.items():
    put(f"cfg_upsets_per_day_{k}", Nc * lam, "upsets/day")
    put(f"cfg_upsets_3yr_{k}", Nc * lam * 3 * 365.25, "upsets", "3-year design life")
put("cfg_bits_assumed", Nc, "bit", "[ASSUMPTION A10.1]")

# ------------------------------------------------ weighted trade
criteria = ["Configuration-upset handling", "Throughput headroom", "Power",
            "Development effort and tools", "In-orbit reprogramming",
            "Heritage, supply and cost"]
w = np.array([0.30, 0.15, 0.15, 0.15, 0.10, 0.15])
# scores 1 (poor) to 5 (best); rationale in Chapter 10 Table 10.2
opts = {
    "A Flash FPGA (RTG4 class)": np.array([5, 4, 4, 3, 3, 3]),
    "B SRAM FPGA + SEM scrub": np.array([2, 5, 3, 4, 5, 3]),
}
assert abs(w.sum() - 1) < 1e-12
tot = {k: float(w @ s) for k, s in opts.items()}
R["trade"] = dict(criteria=criteria, weights=w.tolist(),
                  scores={k: s.tolist() for k, s in opts.items()}, totals=tot)
names = list(opts)
A, B = opts[names[0]], opts[names[1]]
# one-at-a-time +/-20 % with renormalisation
flips = []
for i in range(len(w)):
    for f in (0.8, 1.2):
        ww = w.copy(); ww[i] *= f; ww /= ww.sum()
        if (ww @ A > ww @ B) != (tot[names[0]] > tot[names[1]]):
            flips.append((criteria[i], f))
R["trade"]["oat_flips"] = flips
# break-even weight on configuration-upset handling (others scaled pro rata)
def margin(x):
    ww = w.copy(); rest = 1 - x
    ww[1:] = w[1:] / w[1:].sum() * rest; ww[0] = x
    return ww @ A - ww @ B
xs = np.linspace(0, 1, 100001)
m = np.array([margin(x) for x in xs])
be = xs[np.argmin(np.abs(m))]
R["trade"]["breakeven_upset_weight"] = float(be)
# Monte Carlo: Dirichlet weights centred on w (concentration 50)
rng = np.random.default_rng(10)
W = rng.dirichlet(w * 50, 20000)
winA = float(np.mean(W @ A > W @ B))
R["trade"]["mc_A_wins_fraction"] = winA
# check: uniform-random weights (no prior)
W2 = rng.dirichlet(np.ones(len(w)), 20000)
R["trade"]["mc_uniform_A_wins_fraction"] = float(np.mean(W2 @ A > W2 @ B))

# ------------------------------------------------ Yosys LUT counts
def yosys_stat(vfile: Path, top: str, statfile: Path):
    exe = shutil.which("yosys") or shutil.which("yowasp-yosys")
    if exe:
        subprocess.run([exe, "-q", "-p",
                        f"read_verilog {vfile.name}; synth_ice40 -noabc -top {top}; "
                        f"tee -q -o {statfile.name} stat -top {top}"],
                       cwd=vfile.parent, check=True, capture_output=True)
    txt = statfile.read_text()
    part = txt.split("design hierarchy")[-1] if "design hierarchy" in txt else txt
    cells = {}
    for mm in re.finditer(r"^\s+(\d+)\s+(SB_\w+)", part, re.M):
        cells[mm.group(2)] = int(mm.group(1))
    return cells


hd10 = HERE / "hdl_ch10"
R["yosys_parity32"] = yosys_stat(hd10 / "parity32.v", "parity32", hd10 / "parity32.stat")
R["parity32_lut4_bound"] = int(np.ceil((32 - 1) / 3))
hd11 = HERE / "hdl_ch11"
R["yosys_counter16"] = yosys_stat(hd11 / "tmr_counter.v", "cnt_simplex",
                                  hd11 / "cnt_simplex.stat")

(HERE / "results_ch10.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
for k, v in R.items():
    if isinstance(v, dict) and "value" in v:
        print(f"{k:32s} {v['value']:.6g} {v['unit']}  {v['note']}" if isinstance(v['value'], (int, float))
              else f"{k:32s} {v['value']} {v['unit']}")
    else:
        print(k, v)
