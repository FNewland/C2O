#!/usr/bin/env python3
"""S6 Chapter 12 -- the open FPGA flow run end to end on four EOSAT-1 OBC lab blocks.

Runs, from the HDL in analysis/hdl_ch12/:
  1. GHDL simulation of the VHDL watchdog (scaled: 30-cycle timeout, 5-cycle window)
     and comparison of the bite times with a cycle-level Python reference model;
  2. SymbiYosys k-induction proofs: watchdog at lab scale and at the full 30 s / 12 MHz
     parameters, a deliberately mutated watchdog (must fail), TMR counter under the
     single-event hypothesis (must pass) and with two copies hit in one cycle (must fail);
  3. cocotb (Icarus) test of the SEC-DED (39,32) encoder/decoder against the Chapter 5
     Python model (exhaustive single errors on 201 words, all double errors on 20);
  4. Icarus vs Verilator run time on a 10^6-vector self-checking SEC-DED testbench;
  5. Yosys synth_ice40 resource counts and nextpnr-ice40 (UP5K, sg48) Fmax for every block,
     and an IceStorm bitstream for the watchdog;
  6. a fault-injection campaign on the scrub engine, compared with the Poisson model of
     Chapter 8 (closed form and an independent Python Monte Carlo).

Tools (open source): GHDL 4.1, Icarus Verilog 12, Verilator 5.020, cocotb 2.1, Yosys 0.71
and nextpnr 0.11 (YoWASP builds), IceStorm icepack (YoWASP), SymbiYosys with Z3.
Output: analysis/results_ch12.json, figures data in analysis/hdl_ch12/build/.
"""
from __future__ import annotations

import json
import math
import os
import random
import re
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
HDL = HERE / "hdl_ch12"
B = HDL / "build"
B.mkdir(exist_ok=True)
ENV = dict(os.environ)
# SymbiYosys looks for 'yosys' and 'yosys-smtbmc' on PATH; point them at the YoWASP builds.
SHIM = HERE / "_scratch" / "hdlbin"  # inside the volume (was /tmp/hdlbin)
SHIM.mkdir(parents=True, exist_ok=True)
for name, target in (("yosys", "yowasp-yosys"), ("yosys-smtbmc", "yowasp-yosys-smtbmc"),
                     ("yosys-witness", "yowasp-yosys-witness")):
    f = SHIM / name
    f.write_text(f'#!/bin/sh\nexec {target} "$@"\n')
    f.chmod(0o755)
ENV["PATH"] = f"{SHIM}:{ENV['PATH']}"

R: dict = {}


def run(cmd, cwd=B, timeout=1800):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=cwd, env=ENV, shell=isinstance(cmd, str), capture_output=True,
                       text=True, timeout=timeout)
    return p, time.time() - t0


def version(cmd):
    p, _ = run(cmd)
    return (p.stdout + p.stderr).strip().splitlines()[-1][:80] if (p.stdout or p.stderr) else "?"


R["tool_versions"] = {
    "ghdl": version("ghdl --version | head -1"),
    "iverilog": version("iverilog -V 2>&1 | head -1"),
    "verilator": version("verilator --version"),
    "yosys": version("yowasp-yosys -V"),
    "nextpnr": version("yowasp-nextpnr-ice40 --version 2>&1 | tail -1"),
    "cocotb": version("python3 -c 'import cocotb; print(cocotb.__version__)'"),
}

# ------------------------------------------------------------------ 1. GHDL watchdog
for f in ("wdt.vhd", "tb_wdt.vhd"):
    shutil.copy(HDL / f, B / f)
p, _ = run("ghdl -a --std=08 wdt.vhd tb_wdt.vhd && ghdl -e --std=08 tb_wdt && "
           "ghdl -r --std=08 tb_wdt --vcd=wdt.vcd")
bites = [(int(m.group(1)), m.group(2) == "1")
         for m in re.finditer(r"bite at cycle (\d+) early='(\d)'", p.stdout + p.stderr)]


def wdt_model(T, Wn, kicks_set_at, n_end):
    """Cycle model with the testbench timing: the stimulus process assigns kick at edge n,
    the DUT samples it at edge n+1; bite assigned at an edge is seen by the report at the
    next edge. Reset is held for edges n < 2 (seen from edge 1 to edge 2)."""
    cnt, out, kick, rst = 0, [], 0, 1
    bite_reg = early_reg = 0
    for n in range(n_end):
        if bite_reg:
            out.append((n, bool(early_reg)))
        # DUT update at edge n with signals as they were before the edge
        nb = ne = 0
        if rst:
            cnt = 0
        elif kick:
            if cnt < Wn:
                nb = ne = 1
            cnt = 0
        elif cnt == T - 1:
            cnt, nb = 0, 1
        else:
            cnt += 1
        bite_reg, early_reg = nb, ne
        # testbench process at edge n (values seen by the DUT from edge n+1)
        rst = 1 if n < 2 else 0
        kick = 1 if n in kicks_set_at else 0
    return out


model = wdt_model(30, 5, {12, 22, 32, 42, 106}, 130)
R["ghdl_wdt"] = {"bites_sim": bites, "bites_model": model, "match": bites == model,
                 "last_valid_kick_sampled_edge": 43,
                 "timeout_cycles_observed": bites[0][0] - 1 - 43 if bites else None}

# ------------------------------------------------------------------ 2. formal proofs
for f in ("wdt.v", "tmr.v", "wdt_small.sby", "wdt_full.sby", "tmr_single.sby", "tmr_two.sby"):
    shutil.copy(HDL / f, B / f)
# mutated watchdog: off-by-one in the timeout compare (bites one cycle late)
(B / "wdt_mut.v").write_text((HDL / "wdt.v").read_text().replace(
    "end else if (cnt == TIMEOUT - 1) begin", "end else if (cnt == TIMEOUT) begin"))
(B / "wdt_mut.sby").write_text((HDL / "wdt_small.sby").read_text().replace("wdt.v", "wdt_mut.v")
                                .replace("prove: depth 4", "prove: depth 40"))


def sby(fname, task=""):
    shutil.rmtree(B / (fname.replace(".sby", "") + (f"_{task}" if task else "")), ignore_errors=True)
    p, dt = run(f"yowasp-sby -f {fname} {task}")
    txt = p.stdout + p.stderr
    status = ("PASS" if "DONE (PASS" in txt else "FAIL" if "DONE (FAIL" in txt
              else "UNKNOWN" if "DONE (UNKNOWN" in txt else "ERROR")
    base_fail = "FAIL for basecase" in txt
    m = re.search(r"failed assertion .*? at (\S+)", txt)
    return {"status": status, "seconds": round(dt, 1), "failed_at": m.group(1) if m else None,
            "counterexample_in_basecase": base_fail}


R["formal"] = {
    "wdt_small_prove": sby("wdt_small.sby", "prove"),
    "wdt_full_prove": sby("wdt_full.sby", "prove"),
    "wdt_small_cover": sby("wdt_small.sby", "cover"),
    "wdt_mutant_prove": sby("wdt_mut.sby", "prove"),
    "tmr_single_event": sby("tmr_single.sby"),
    "tmr_two_copies": sby("tmr_two.sby"),
}

# ------------------------------------------------------------------ 3. cocotb SEC-DED
cdir = HDL / "cocotb_secded"
shutil.rmtree(cdir / "sim_build", ignore_errors=True)
p, dt = run("make", cwd=cdir)
txt = p.stdout + p.stderr
m = re.search(r"RESULT single=(\d+) double=(\d+) codeword0=0x([0-9A-F]+)", txt)
R["cocotb_secded"] = {"pass": "FAIL=0" in txt and "PASS=1" in txt,
                      "single_errors": int(m.group(1)), "double_errors": int(m.group(2)),
                      "codeword_0x0801C000": "0x" + m.group(3), "seconds": round(dt, 1)}
ch05 = json.loads((HERE / "ch05_secded.out.json").read_text())
R["cocotb_secded"]["matches_ch05_codeword"] = (
    ch05["SECDED codeword (39 bits, hex)"]["value"].upper() == R["cocotb_secded"]["codeword_0x0801C000"].upper())
for f in ("cocotb_secded/results.xml",):
    pass

# ------------------------------------------------------------------ 4. Icarus vs Verilator
for f in ("secded.v", "tb_secded_speed.v"):
    shutil.copy(HDL / f, B / f)
p, _ = run("iverilog -g2012 -o spd.vvp secded.v tb_secded_speed.v")
p, t_icarus = run("vvp -n spd.vvp")
ok_i = "RESULT N=1000000 errors=0" in p.stdout
shutil.rmtree(B / "obj_dir", ignore_errors=True)
p, t_build = run("verilator --binary -Wno-fatal --timing -O3 --top-module tb_secded_speed "
                 "secded.v tb_secded_speed.v -o vspd")
p, t_verilator = run("./obj_dir/vspd")
ok_v = "RESULT N=1000000 errors=0" in p.stdout
R["speed"] = {"vectors": 1_000_000, "icarus_s": round(t_icarus, 2), "verilator_run_s": round(t_verilator, 2),
              "verilator_build_s": round(t_build, 1), "speedup": round(t_icarus / t_verilator, 1),
              "icarus_errors0": ok_i, "verilator_errors0": ok_v}
p, _ = run("verilator --lint-only -Wall --top-module secded_top secded.v")
R["verilator_lint_secded"] = (p.stdout + p.stderr).strip() or "clean"

# ------------------------------------------------------------------ 5. synthesis and P&R
for f in ("scrub.v", "bench.v"):
    shutil.copy(HDL / f, B / f)
SRC = "wdt.v secded.v tmr.v scrub.v bench.v"
synth = {}
for top in ("wdt_top", "secded_bist", "simplex_top", "tmr_top", "tmr_keep_top", "scrub_top"):
    (B / f"syn_{top}.ys").write_text(
        f"read_verilog {SRC}\nsynth_ice40 -top {top} -json {top}.json\ntee -o {top}.stat stat\n")
    p, dt_s = run(f"yowasp-yosys -q syn_{top}.ys")
    stat = (B / f"{top}.stat").read_text()
    cells = {k: int(v) for v, k in re.findall(r"^\s+(\d+)\s+(SB_\w+)", stat, re.M)}
    p, dt_p = run(f"yowasp-nextpnr-ice40 --up5k --package sg48 --json {top}.json --freq 12 "
                  f"--pcf-allow-unconstrained --seed 1 --report {top}_rep.json --asc {top}.asc "
                  f"--write {top}_routed.json -q")
    rep = json.loads((B / f"{top}_rep.json").read_text())
    fmax = min(v["achieved"] for v in rep["fmax"].values()) if rep["fmax"] else None
    util = {k: v["used"] for k, v in rep["utilization"].items() if v["used"]}
    synth[top] = {"cells": cells, "lut4": cells.get("SB_LUT4", 0),
                  "ff": sum(v for k, v in cells.items() if k.startswith("SB_DFF")),
                  "carry": cells.get("SB_CARRY", 0), "bram": cells.get("SB_RAM40_4K", 0),
                  "logic_cells": util.get("ICESTORM_LC"), "fmax_mhz": round(fmax, 1) if fmax else None,
                  "slack_at_12MHz_ns": round(1e3 / 12 - 1e3 / fmax, 1) if fmax else None,
                  "synth_s": round(dt_s, 1), "pnr_s": round(dt_p, 1)}
R["synth"] = synth
R["up5k_capacity"] = {"logic_cells": 5280, "bram_4k": 30, "io_sg48": 39}
p, _ = run("yowasp-icepack wdt_top.asc wdt_top.bin")
R["bitstream_bytes_wdt"] = (B / "wdt_top.bin").stat().st_size
t, s = synth["tmr_keep_top"], synth["simplex_top"]
R["tmr_overhead"] = {"lut_ratio": round(t["lut4"] / s["lut4"], 2), "ff_ratio": round(t["ff"] / s["ff"], 2),
                     "lc_ratio": round(t["logic_cells"] / s["logic_cells"], 2),
                     "fmax_ratio": round(t["fmax_mhz"] / s["fmax_mhz"], 2)}
R["tmr_merged_ff"] = synth["tmr_top"]["ff"]
R["wdt_counter_bits"] = math.ceil(math.log2(360_000_000))

# parity of 32 bits with and without the ABC logic optimiser (link to Chapter 10)
(B / "parity32.v").write_text("module parity32 (input [31:0] d, output p);\n  assign p = ^d;\nendmodule\n")
par = {}
for lab, opt in (("abc9_default", ""), ("noabc", " -noabc")):
    (B / f"par_{lab}.ys").write_text(f"read_verilog parity32.v\nsynth_ice40{opt} -top parity32\ntee -o par_{lab}.stat stat\n")
    run(f"yowasp-yosys -q par_{lab}.ys")
    m = re.search(r"(\d+)\s+SB_LUT4", (B / f"par_{lab}.stat").read_text())
    par[lab] = int(m.group(1))
par["bound"] = math.ceil(31 / 3)
R["parity32_lut4"] = par

# ------------------------------------------------------------------ 6. scrub fault injection
shutil.copy(HDL / "tb_scrub.v", B / "tb_scrub.v")
CYC = 1_000_000
cases = [("A", 0, 12500), ("B", 4, 12500), ("C", 0, 25000)]   # (label, GAP, P_PPM)
camp = {}
for lab, gap, ppm in cases:
    p, _ = run(f"iverilog -g2012 -o tbs_{lab}.vvp -P tb_scrub.GAP={gap} -P tb_scrub.P_PPM={ppm} "
               f"-P tb_scrub.CYCLES={CYC} -P tb_scrub.SEED=11 secded.v scrub.v tb_scrub.v")
    p, dt = run(f"vvp -n tbs_{lab}.vvp")
    m = re.search(r"injected=(\d+) visits=(\d+) corrected=(\d+) uncorrectable=(\d+)", p.stdout)
    inj, vis, cor, unc = map(int, m.groups())
    depth = 256
    period = depth * (4 + gap)                      # cycles between visits to one word
    m_w = ppm * 1e-6 * period / depth               # expected upsets per word per scrub period
    p2 = 1 - math.exp(-m_w) * (1 + m_w)             # P(>=2 upsets in a word between visits)
    # second route: Monte Carlo of the same renewal process in Python, counting a word as
    # uncorrectable when it holds an even number >= 2 of distinct flipped bits (odd >= 3 would
    # be miscorrected or flagged; counted separately)
    rng = random.Random(3)
    n_mc, even2, odd3 = 400_000, 0, 0
    for _ in range(n_mc):
        k = 0
        # Poisson draw by inversion
        u, pk, cdf = rng.random(), math.exp(-m_w), math.exp(-m_w)
        while u > cdf:
            k += 1
            pk *= m_w / k
            cdf += pk
        if k >= 2:
            bits = 0
            for _ in range(k):
                bits ^= 1 << rng.randrange(39)
            w = bin(bits).count("1")
            if w >= 2 and w % 2 == 0:
                even2 += 1
            elif w >= 3:
                odd3 += 1
    camp[lab] = {"gap": gap, "p_ppm": ppm, "cycles": CYC, "injected": inj, "visits": vis,
                 "corrected": cor, "uncorrectable": unc, "scrub_period_cycles": period,
                 "m_per_word_per_period": m_w, "p_ge2_closed_form": p2,
                 "expected_unc_closed_form": p2 * vis,
                 "p_detected_mc": even2 / n_mc, "expected_unc_mc": even2 / n_mc * vis,
                 "p_odd3_mc": odd3 / n_mc,
                 "sigma_poisson": math.sqrt(p2 * vis),
                 "z_vs_closed_form": (unc - p2 * vis) / math.sqrt(p2 * vis),
                 "unc_per_megacycle": unc / (CYC / 1e6), "sim_s": round(dt, 1)}
R["scrub_campaign"] = camp
R["scrub_ratio_B_over_A_per_visit"] = (camp["B"]["uncorrectable"] / camp["B"]["visits"]) / \
                                      (camp["A"]["uncorrectable"] / camp["A"]["visits"])
R["scrub_ratio_B_over_A_closed_form"] = camp["B"]["p_ge2_closed_form"] / camp["A"]["p_ge2_closed_form"]
R["scrub_ratio_B_over_A_per_time"] = camp["B"]["uncorrectable"] / camp["A"]["uncorrectable"]

# EOSAT-1 scale: scrub engine visit rate at 80 MHz for 256 MiB of 32-bit words
words = 256 * 2**20 // 4
R["eosat1_scrub"] = {"words": words, "cycles_per_visit": 4,
                     "min_full_pass_s_at_80MHz": words * 4 / 80e6,
                     "gap_cycles_for_20min": (20 * 60 * 80e6) / words - 4,
                     "duty_for_20min": words * 4 / (20 * 60 * 80e6)}

(HERE / "results_ch12.json").write_text(json.dumps(R, indent=1, default=str))
print(json.dumps(R, indent=1, default=str))
