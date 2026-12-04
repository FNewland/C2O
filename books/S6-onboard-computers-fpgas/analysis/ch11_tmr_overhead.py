#!/usr/bin/env python3
"""S6 Chapter 11 - WE11.2 TMR overhead from synthesis, and a cycle-level
fault-injection campaign on the same three counters.

    python3 books/S6-onboard-computers-fpgas/analysis/ch11_tmr_overhead.py

Part 1 runs Yosys (`yosys` or the YoWASP build `yowasp-yosys`) with
`synth_ice40 -noabc` on analysis/hdl_ch11/tmr_counter.v for the three tops
cnt_simplex, cnt_ltmr and cnt_gtmr, parses `stat`, and compares the counts
with the structural estimate (3x the protected logic plus one 3-input voter
LUT per voted bit). Without Yosys it reads the cached .stat files.

Part 2 is a Python model of the same three netlists at register-transfer
level (16-bit registers, majority voters, incrementers) with single-fault
injection: transient flips of flip-flops, single-event transients on
combinational outputs (one cycle), and configuration upsets modelled as a
combinational output stuck at 0 or 1 until the next scrub (100 cycles).
Outcomes: masked (no register ever differs from the fault-free run),
corrected (registers differed, outputs never wrong, final state right),
failure (an output was wrong in some cycle, or the final state is wrong).
Writes results_ch11_tmr.json.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
HDL = HERE / "hdl_ch11"
TOPS = ["cnt_simplex", "cnt_ltmr", "cnt_gtmr"]
R = {}


def stat(top):
    exe = shutil.which("yosys") or shutil.which("yowasp-yosys")
    sf = HDL / f"{top}.stat"
    if exe:
        subprocess.run([exe, "-q", "-p",
                        f"read_verilog tmr_counter.v; synth_ice40 -noabc -top {top}; "
                        f"tee -q -o {top}.stat stat -top {top}"],
                       cwd=HDL, check=True, capture_output=True)
    part = sf.read_text().split("design hierarchy")[-1]
    return {m.group(2): int(m.group(1))
            for m in re.finditer(r"^\s+(\d+)\s+(SB_\w+)", part, re.M)}


cells = {t: stat(t) for t in TOPS}
R["cells"] = cells
W = 16
s = cells["cnt_simplex"]
est = {
    "cnt_ltmr": dict(SB_DFF=3 * W, SB_LUT4=s["SB_LUT4"] + W, SB_CARRY=s["SB_CARRY"]),
    "cnt_gtmr": dict(SB_DFF=3 * W, SB_LUT4=3 * s["SB_LUT4"] + 4 * W,
                     SB_CARRY=3 * s["SB_CARRY"]),
}
R["estimate"] = est
R["ratios"] = {t: {k: cells[t].get(k, 0) / s[k] for k in s} for t in TOPS}
R["estimate_matches"] = {t: all(cells[t].get(k, 0) == v for k, v in est[t].items())
                         for t in est}

# ------------------------------------------------- Part 1b: place and route
# nextpnr-ice40 (or yowasp-nextpnr-ice40), iCE40 UP5K SG48 [EXTENSION E9],
# seeds 1-5; report logic-cell use and the median post-route Fmax.
def pnr(top, seed):
    exe = shutil.which("nextpnr-ice40") or shutil.which("yowasp-nextpnr-ice40")
    yexe = shutil.which("yosys") or shutil.which("yowasp-yosys")
    log = HDL / f"{top}_s{seed}.pnr"
    if exe and yexe:
        if not (HDL / f"{top}.json").exists():
            subprocess.run([yexe, "-q", "-p", f"read_verilog tmr_counter.v; synth_ice40 -noabc "
                            f"-top {top} -json {top}.json"], cwd=HDL, check=True, capture_output=True)
        r = subprocess.run([exe, "--up5k", "--package", "sg48", "--json", f"{top}.json",
                            "--seed", str(seed), "--freq", "12"], cwd=HDL,
                           capture_output=True, text=True)
        log.write_text(r.stdout + r.stderr)
    txt = log.read_text()
    fmax = [float(x) for x in re.findall(r"Max frequency for clock .*?: ([0-9.]+) MHz", txt)][-1]
    lc = int(re.findall(r"ICESTORM_LC:\s+(\d+)/", txt)[-1])
    return fmax, lc


R["pnr"] = {}
for t in TOPS:
    res = [pnr(t, sd) for sd in range(1, 6)]
    f = sorted(x[0] for x in res)
    R["pnr"][t] = dict(fmax_MHz_seeds=f, fmax_MHz_median=f[2], logic_cells=res[0][1])
R["pnr_ratio_fmax"] = {t: R["pnr"][t]["fmax_MHz_median"] / R["pnr"]["cnt_simplex"]["fmax_MHz_median"]
                       for t in TOPS}
R["pnr_ratio_lc"] = {t: R["pnr"][t]["logic_cells"] / R["pnr"]["cnt_simplex"]["logic_cells"]
                     for t in TOPS}

# ------------------------------------------------------------- Part 2
M = (1 << W) - 1
rng = np.random.default_rng(2026)
CYC, F0, SCRUB = 200, 10, 100


def maj(a, b, c):
    return (a & b) | (a & c) | (b & c)


def sites(design):
    if design == "cnt_simplex":
        return [("r", 0, "ff"), ("n", 0, "comb")]
    if design == "cnt_ltmr":
        return [("r", 0, "ff"), ("r", 1, "ff"), ("r", 2, "ff"),
                ("v", 0, "comb"), ("n", 0, "comb")]
    return ([("r", d, "ff") for d in range(3)] + [("v", d, "comb") for d in range(3)]
            + [("n", d, "comb") for d in range(3)] + [("vo", 0, "comb")])


def apply(val, fault, name, dom, k):
    if fault is None:
        return val
    fname, fdom, bit, kind, sval = fault
    if fname != name or fdom != dom:
        return val
    if kind == "flip" and k == F0:
        return val ^ (1 << bit)
    if kind == "stuck" and F0 <= k < F0 + SCRUB:
        return (val & ~(1 << bit)) | (sval << bit)
    return val


def run(design, c0, fault):
    r = [c0, c0, c0]
    outs, regs = [], []
    for k in range(CYC):
        if fault and fault[0] == "r" and k == F0:      # flip-flop upset
            r[fault[1]] ^= (1 << fault[2])
        regs.append(tuple(r))                           # state seen this cycle
        if design == "cnt_simplex":
            q = r[0]
            n = apply((r[0] + 1) & M, fault, "n", 0, k)
            r = [n, n, n]
        elif design == "cnt_ltmr":
            v = apply(maj(*r), fault, "v", 0, k)
            q = v
            n = apply((v + 1) & M, fault, "n", 0, k)
            r = [n, n, n]
        else:
            v = [apply(maj(*r), fault, "v", d, k) for d in range(3)]
            q = apply(maj(*r), fault, "vo", 0, k)
            r = [apply((v[d] + 1) & M, fault, "n", d, k) for d in range(3)]
        outs.append(q)
    regs.append(tuple(r))
    return outs, regs


def classify(design, n_inj):
    counts = dict(masked=0, corrected=0, failure=0)
    S = sites(design)
    for _ in range(n_inj):
        c0 = int(rng.integers(0, M + 1))
        name, dom, kind = S[rng.integers(len(S))]
        bit = int(rng.integers(W))
        if kind == "ff":
            fault = (name, dom, bit, "flip", 0)
        else:
            if rng.random() < 0.5:
                fault = (name, dom, bit, "flip", 0)          # SET, one cycle
            else:
                fault = (name, dom, bit, "stuck", int(rng.integers(2)))
        go, gr = run(design, c0, None)
        fo, fr = run(design, c0, fault)
        if fo != go or fr[-1] != gr[-1]:
            counts["failure"] += 1
        elif fr != gr:
            counts["corrected"] += 1
        else:
            counts["masked"] += 1
    return {k: v / n_inj for k, v in counts.items()}


N_INJ = 4000
R["fault_injection"] = {t: classify(t, N_INJ) for t in TOPS}
R["fault_injection_n"] = N_INJ
# check (limiting case): with no fault, every design reproduces the golden count
for t in TOPS:
    o, _ = run(t, 65530, None)
    assert o[:8] == [(65530 + i) & M for i in range(8)]
# check: a flip-flop upset in one TMR domain is always corrected in both TMR forms
for t in ("cnt_ltmr", "cnt_gtmr"):
    o, rr = run(t, 1234, ("r", 1, 3, "flip", 0))
    g, gr = run(t, 1234, None)
    assert o == g and rr[-1] == gr[-1]
R["checks"] = "golden count reproduced; single-domain FF upset corrected in both TMR forms"

(HERE / "results_ch11_tmr.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
print(json.dumps(R, indent=1))
