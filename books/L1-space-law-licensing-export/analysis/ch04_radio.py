#!/usr/bin/env python3
"""L1 Chapter 4: radio-regulation numbers for EOSAT-1.

Extends analysis/00_baseline_check.py (H2 designators, H3 PFD) with
  1. emission designators recomputed and cross-checked against 00_baseline_check.json;
  2. a continuous PFD-versus-elevation sweep (0.1 deg steps, 5-90 deg) for each S-band
     rung at each PA level, against RR (2024) Table 21-4, 2 200-2 300 MHz;
  3. the antenna-pattern sensitivity: ideal cos^n patterns with directivity 2(n+1)
     (n = 0 is the configured attitude-independent 3 dBi), nadir-pointed patch;
  4. link margin at 5 deg per rung and station from the simulator's own model
     (sim/tools/link_budget_ladder.py, run as a subprocess), and the margin left
     after the compliance back-off;
  5. design responses: per-rung power cap, whole-dB attenuator steps, and the
     spreading (chip) rate that would comply at full NOMINAL power;
  6. numbers for the end-of-chapter problems.
Writes ch04_radio.json and ch04_pfd_sweep.npz (for the figures).
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
RE = 6378.137
ALPHA = 0.35
FRAME = 1115.0 / 1107.0
RSC = 255.0 / 223.0
REF_BW = 4000.0


def db(x):
    return 10.0 * np.log10(x)


ttc = yaml.safe_load((CFG / "subsystems" / "ttc.yaml").read_text(encoding="utf-8"))
orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
H = float(orbit["altitude_km"])
G0 = float(ttc["sc_gain_dbi"])
PA = {"LOW": ttc["pa_low_power_w"], "NOMINAL": ttc["pa_nominal_power_w"], "HIGH": ttc["pa_max_power_w"]}
BPS = {"BPSK": 1, "QPSK": 2}


def symbol_rate(bps, coding, mod):
    r = bps * FRAME
    if "RS" in coding:
        r *= RSC
    if coding.startswith("CONV"):
        r *= 2.0
    return r / BPS[mod]


def designator(bw_hz, cls="G1D"):
    from decimal import Decimal, ROUND_HALF_UP
    for unit, scale in (("H", 1.0), ("K", 1e3), ("M", 1e6), ("G", 1e9)):
        v = Decimal(repr(bw_hz / scale))
        if v < 1000:
            break
    exp = v.adjusted()
    v = v.quantize(Decimal(1).scaleb(exp - 2), rounding=ROUND_HALF_UP)
    if v >= 1000:
        return designator(float(v) * scale, cls)
    digits = f"{v:f}".replace(".", "").lstrip("0").ljust(3, "0")[:3]
    pos = exp + 1
    code = digits[:pos] + unit + digits[pos:] if pos < 3 else digits + unit
    return code + cls


for hz, code in ((2400, "2K40"), (6000, "6K00"), (12500, "12K5"), (180400, "180K"), (180500, "181K"),
                 (180700, "181K"), (1.25e6, "1M25"), (2e6, "2M00"), (10e6, "10M0"), (202e6, "202M"),
                 (400, "400H"), (25.3, "25H3"), (5.65e9, "5G65")):
    assert designator(hz)[:4] == code, (hz, designator(hz))

rungs = []
for t in ttc["tm_rate_tiers"]:
    rs = symbol_rate(t["bps"], t["coding"], t["modulation"])
    rungs.append({"name": t["name"], "bps": t["bps"], "mod": t["modulation"], "coding": t["coding"],
                  "Rs": rs, "occ_bw": (1 + ALPHA) * rs, "designator": designator((1 + ALPHA) * rs)})

base = json.loads((HERE / "00_baseline_check.json").read_text(encoding="utf-8"))
for r, b in zip(rungs, base["H2"]["links"]):
    assert r["designator"] == b["designator"], (r, b)
    assert abs(round(r["Rs"], 1) - b["Rs_sps"]) < 0.05


def slant(el_deg, h=H):
    e = np.radians(el_deg)
    return -RE * np.sin(e) + np.sqrt((RE * np.sin(e)) ** 2 + h * (h + 2 * RE))


def nadir_angle(el_deg, h=H):
    return np.degrees(np.arcsin(RE / (RE + h) * np.cos(np.radians(el_deg))))


def limit(el):
    el = np.asarray(el, float)
    return np.where(el <= 5, -154.0, np.where(el <= 25, -154.0 + 0.5 * (el - 5), -144.0))


def frac_4k_exact(rs, alpha=ALPHA, n=40001):
    """Largest fraction of a raised-cosine power spectrum inside any 4 kHz window (centred)."""
    half = min(REF_BW / 2, (1 + alpha) * rs / 2)
    f = np.linspace(0, half, n)
    f1 = (1 - alpha) * rs / 2
    s = np.where(f <= f1, 1.0, 0.5 * (1 + np.cos(math.pi / (alpha * rs) * (f - f1))))
    inside = 2 * np.trapezoid(s, f)
    total = rs  # integral of RC spectrum with unit peak = Rs
    return min(1.0, inside / total)


def pfd(eirp_dbw, rs, el, gain_rel_db=0.0):
    return eirp_dbw + gain_rel_db - db(4 * math.pi * (slant(el) * 1e3) ** 2) + db(min(1.0, REF_BW / rs))


el = np.round(np.arange(5.0, 90.0001, 0.1), 1)
sweep = {}
worst = {}
for r in rungs:
    for lvl, pw in PA.items():
        e = db(pw) + G0
        p = pfd(e, r["Rs"], el)
        exc = p - limit(el)
        k = int(np.argmax(exc))
        worst[f"{r['name']}_{lvl}"] = {"worst_excess_dB": round(float(exc[k]), 1), "at_el_deg": float(el[k]),
                                       "excess_at_5deg_dB": round(float(exc[0]), 1)}
        if lvl == "NOMINAL":
            sweep[r["name"]] = p
# consistency with H3 (sampled at 5 points)
for r in rungs:
    h3 = max(pt["excess_dB"] for row in base["H3"]["rows"] if row["link"] == f"S-band {r['name']}" and row["pa"] == "NOMINAL"
             for pt in row["points"])
    assert abs(h3 - worst[f"{r['name']}_NOMINAL"]["worst_excess_dB"]) < 0.051

# exact 4 kHz fraction check (flat-top assumption) for LOW and HIGH; SAFE fits entirely
frac_check = {r["name"]: {"exact": round(frac_4k_exact(r["Rs"]), 5), "flat_top": round(min(1, REF_BW / r["Rs"]), 5)}
              for r in rungs}

# Pattern sensitivity: nadir patch, cos^n, D = 2(n+1); n = 0 reproduces the configured 3 dBi
pattern = {}
for nexp in (0, 1, 2):
    D0 = db(2 * (nexp + 1))
    th = np.radians(nadir_angle(el))
    g = D0 + db(np.maximum(np.cos(th), 1e-6) ** nexp) if nexp else np.full_like(el, D0)
    rows = {}
    for r in rungs:
        p = db(PA["NOMINAL"]) + g - db(4 * math.pi * (slant(el) * 1e3) ** 2) + db(min(1.0, REF_BW / r["Rs"]))
        exc = p - limit(el)
        k = int(np.argmax(exc))
        rows[r["name"]] = {"worst_excess_dB": round(float(exc[k]), 1), "at_el_deg": float(el[k]),
                           "excess_at_5deg_dB": round(float(exc[0]), 1)}
        if r["name"] == "SAFE":
            sweep[f"SAFE_n{nexp}"] = p
    pattern[f"n{nexp}"] = {"boresight_gain_dBi": round(float(D0), 2),
                           "gain_at_5deg_el_dBi": round(float(g[0]), 2), "rungs": rows}
nadir_angle_5deg = round(float(nadir_angle(5.0)), 1)

# Margins from the simulator's own link model
txt = subprocess.run([sys.executable, str(REPO / "sim" / "tools" / "link_budget_ladder.py"), "--elevations", "5,10,30,90"],
                     capture_output=True, text=True, cwd=str(REPO / "sim"), check=True).stdout
blk = txt.split("Link margin (dB) at 5 deg")[1].split("Link margin (dB) at 10 deg")[0]
m5 = {}
for line in blk.splitlines():
    m = re.match(r"\s+(\S+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$", line)
    if m:
        m5[m.group(1)] = {"G/T": float(m.group(2)), "SAFE": float(m.group(3)), "LOW": float(m.group(4)), "HIGH": float(m.group(5))}
min5 = {k: min(v[k] for v in m5.values()) for k in ("SAFE", "LOW", "HIGH")}
assert abs(min5["HIGH"] - base["H3"]["O1_margins_at_NOMINAL_dB"]["worst_5deg"]) < 0.05

design = {}
for r in rungs:
    bo = worst[f"{r['name']}_NOMINAL"]["worst_excess_dB"]
    step = math.ceil(bo)
    design[r["name"]] = {
        "backoff_from_NOMINAL_dB": bo,
        "power_cap_mW": round(2000 * 10 ** (-bo / 10), 1),
        "whole_dB_step": step,
        "power_after_step_mW": round(2000 * 10 ** (-step / 10), 1),
        "worst_station_margin_5deg_at_NOMINAL_dB": min5[r["name"]],
        "margin_5deg_after_step_dB": round(min5[r["name"]] - step, 1),
    }
# Spreading: chip rate so that the NOMINAL carrier meets the limit at every elevation
pfd_total_nom = db(2.0) + G0 - db(4 * math.pi * (slant(el) * 1e3) ** 2)
need_rs = REF_BW * 10 ** ((pfd_total_nom - limit(el)) / 10)
k = int(np.argmax(need_rs))
chip = float(need_rs[k])
spreading = {"min_chip_rate_cps": round(chip, -3), "at_el_deg": float(el[k]),
             "occupied_bw_kHz": round((1 + ALPHA) * chip / 1e3, 0),
             "fraction_of_5MHz_allocation": round((1 + ALPHA) * chip / 5e6, 3),
             "processing_gain_SAFE_dB": round(float(db(chip / rungs[0]["Rs"])), 1)}

# Problems
probs = {}
probs["P4.2_UHF_beacon_pfd_nadir_dBWm2"] = round(float(db(1.0) + 0.0 - db(4 * math.pi * (H * 1e3) ** 2)), 2)
probs["P4.2_UHF_beacon_pfd_5deg_dBWm2"] = round(float(db(1.0) - db(4 * math.pi * (slant(5.0) * 1e3) ** 2)), 2)
probs["P4.3_min_Rs_nadir_2W_sps"] = round(float(REF_BW * 10 ** ((db(2.0) + G0 - db(4 * math.pi * (H * 1e3) ** 2) + 144.0) / 10)), -3)
probs["P4.4_designator_14.5kHz_GMSK"] = designator(14500, "F1D")
probs["P4.5_SAFE_minus_LOW_excess_dB"] = round(worst["SAFE_NOMINAL"]["worst_excess_dB"] - worst["LOW_NOMINAL"]["worst_excess_dB"], 1)
probs["P4.5_10log_RsLOW_over_4k_dB"] = round(float(db(rungs[1]["Rs"] / REF_BW)), 1)
probs["P4.6_LOW_16dB_step_margin_5deg_dB"] = design["LOW"]["margin_5deg_after_step_dB"]
probs["P4.6_LOW_16dB_step_worst_excess_dB"] = round(worst["LOW_NOMINAL"]["worst_excess_dB"] - 16, 1)
# X-band: 8 025-8 500 MHz Table 21-4 limit is 4 dB above the S-band one (-150/-140 vs -154/-144)
probs["P4.1_Xband_limit_relief_vs_Sband_dB"] = 4.0
# free-space difference 2200 vs 8200 MHz at equal EIRP (for discussion)
probs["P4.1_fspl_diff_8200_vs_2200_dB"] = round(float(20 * np.log10(8200 / 2200)), 1)

# RR Appendix 2 (space stations, 470-2 450 MHz: 20 ppm) and Appendix 3 (space services:
# 43 + 10 log P or 60 dBc, whichever is less stringent)
f_dl = float(ttc["dl_freq_mhz"]) * 1e6
unwanted = {"tolerance_ppm": 20, "tolerance_Hz_at_dl": round(f_dl * 20e-6, 0),
            "tolerance_over_LOW_occ_bw": round(f_dl * 20e-6 / rungs[1]["occ_bw"], 3)}
for lvl, pw in PA.items():
    att = min(43 + 10 * math.log10(pw), 60.0)
    unwanted[f"spurious_{lvl}"] = {"attenuation_dBc": round(att, 2), "abs_limit_dBW": round(10 * math.log10(pw) - att, 2),
                                   "abs_limit_uW": round(pw * 10 ** (-att / 10) * 1e6, 1)}
out = {
    "unwanted_emissions": unwanted,
    "inputs": {"altitude_km": H, "sc_gain_dbi": G0, "pa_w": PA, "alpha": ALPHA, "frame": "1115/1107", "RS": "255/223",
               "table_21_4": "2 200-2 300 MHz: -154 / -154+0.5(d-5) / -144 dB(W/m2) in 4 kHz (RR 2024)"},
    "rungs": [{**r, "Rs": round(r["Rs"], 1), "occ_bw": round(r["occ_bw"])} for r in rungs],
    "worst_excess": worst,
    "frac_4k_check": frac_check,
    "pattern_sensitivity": pattern,
    "nadir_angle_at_5deg_el_deg": nadir_angle_5deg,
    "margins_5deg_from_sim_tool_dB": m5,
    "min_margin_5deg_by_rung_dB": min5,
    "design_responses": design,
    "spreading": spreading,
    "problems": probs,
}
(HERE / "ch04_radio.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
np.savez(HERE / "ch04_pfd_sweep.npz", el=el, limit=limit(el), **{k: v for k, v in sweep.items()})
print(json.dumps(out, indent=1))
