#!/usr/bin/env python3
"""S6 Chapter 3, WE3.1: CPU budget of the EOSAT-1 OBC by mode, plus the
derivations used in the chapter's examples and problems.

Capacity: GR712RC 250 DMIPS at 100 MHz for two cores [ESA-uP] -> 1.25 DMIPS/MHz/core
[EXTENSION E1]; one core at 80 MHz (manual 04 §2.1).
Demand: obdh.yaml cpu_baseline_pct; mode offsets from obdh_basic.py
(SAFE -10, EMERGENCY +20 points; bootloader 15 %). Limits: mcs/limits.yaml 0x0302.
tools/obc-budget does not exist yet (tools/TOOL_MAP.md: plan only), so this script
computes directly.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
SRC = (REPO / "sim/packages/smo-simulator/src/smo_simulator/models/obdh_basic.py").read_text(encoding="utf-8")

obdh = yaml.safe_load(open(CFG / "subsystems/obdh.yaml", encoding="utf-8"))
limits = yaml.safe_load(open(CFG / "mcs/limits.yaml", encoding="utf-8"))

# parse mode offsets and bootloader load from the simulator source
m = re.search(r"mode_load = \{0: (-?\d+), 1: (-?\d+), 2: (-?\d+)\}", SRC)
off = {0: int(m.group(1)), 1: int(m.group(2)), 2: int(m.group(3))}
boot = float(re.search(r"s\.cpu_load = max\(0, min\(100, ([0-9.]+) \+ self\.rng", SRC).group(1))

lim = None
for sect in limits.values():
    if isinstance(sect, list):
        for e in sect:
            if isinstance(e, dict) and e.get("param_id") == 0x0302:
                lim = e
if lim is None:
    for e in limits.get("limits", []):
        if e.get("param_id") == 0x0302:
            lim = e
YEL, RED = lim["yellow_high"], lim["red_high"]
TARGET = 50.0   # ASSUMPTION: design target for CPU load at PDR (NUMBERS.md H8)

DMIPS_PER_MHZ = 250.0 / (2 * 100.0)
F_MHZ = 80.0
CAP = DMIPS_PER_MHZ * F_MHZ
base = float(obdh["cpu_baseline_pct"])
print(f"Capacity: {DMIPS_PER_MHZ:.2f} DMIPS/MHz x {F_MHZ:.0f} MHz = {CAP:.0f} DMIPS per core "
      f"(dual-core device at 80 MHz: {2*CAP:.0f} DMIPS)")
print(f"Limits: yellow {YEL:.0f} %, red {RED:.0f} %, design target {TARGET:.0f} % [ASSUMPTION]")
modes = {"NOMINAL": base + off[0], "SAFE": base + off[1], "EMERGENCY": base + off[2], "BOOTLOADER": boot}
res = {}
for k, u in modes.items():
    d = u / 100 * CAP
    res[k] = dict(load_pct=u, dmips=d, margin_target=TARGET - u, margin_yellow=YEL - u,
                  headroom_yellow_pct=(YEL - u) / u * 100)
    print(f"  {k:<10} {u:5.1f} % = {d:5.1f} DMIPS; to target {TARGET-u:+5.1f} pts; to yellow {YEL-u:+5.1f} pts;"
          f" growth allowed before yellow {(YEL-u)/u*100:5.0f} %")
# check: same numbers through a second route (absolute DMIPS against absolute limits)
assert abs(res["NOMINAL"]["dmips"] - 35.0) < 1e-9
print(f"Check: yellow limit = {YEL/100*CAP:.0f} DMIPS; nominal demand 35 DMIPS -> ratio {YEL/100*CAP/35:.2f}"
      f" (= 1 + growth {(YEL/100*CAP/35-1)*100:.0f} %)")

# representative task split of the 35 DMIPS nominal demand [ASSUMPTION, to be replaced by S7 WCET data]
tasks = [("AOCS estimation and control (1 Hz)", 10.0, 1.0),
         ("TC reception, PUS services, verification", 6.0, None),
         ("HK sampling and TM packet build", 4.0, None),
         ("On-board monitoring and FDIR (S12)", 4.0, None),
         ("CAN bus drivers and redundancy management", 3.0, None),
         ("Packet stores and flash writes (S15)", 3.0, None),
         ("Time management and clock discipline (S9)", 1.0, None),
         ("RTOS kernel, interrupts, background tasks", 4.0, None)]
tot = sum(t[1] for t in tasks)
assert abs(tot - base / 100 * CAP) < 1e-9
print(f"\nTask split sums to {tot:.1f} DMIPS = {tot/CAP*100:.0f} % (matches cpu_baseline_pct)")
for n, d, _ in tasks:
    print(f"  {n:<44} {d:5.1f} DMIPS {d/CAP*100:5.1f} %")

# Problem: add a 4 Hz control loop. Assume 6 of the 10 AOCS DMIPS scale with loop rate.
ctrl = 6.0
new_nom = base + ctrl * (4 - 1) / CAP * 100
print(f"\n4 Hz loop: +{ctrl*3:.0f} DMIPS -> NOMINAL {new_nom:.0f} %, EMERGENCY {new_nom+off[2]:.0f} %")

# Clock conversion: DMIPS scale linearly with f for a cache-resident benchmark
print(f"At 100 MHz one core gives {DMIPS_PER_MHZ*100:.0f} DMIPS; nominal load would be {35/(DMIPS_PER_MHZ*100)*100:.0f} %")

# WCET with cache misses: t = N (CPI0 + m P) / f   [ASSUMPTIONS stated in text]
N, CPI0, P = 2.0e5, 1.4, 20
for mrate in (0.0, 0.02, 0.10):
    t = N * (CPI0 + mrate * P) / (F_MHZ * 1e6)
    print(f"WCET model: miss rate {mrate:4.2f}/instr -> {t*1e3:.2f} ms (factor {(CPI0+mrate*P)/CPI0:.2f})")

# Power per DMIPS: GR712RC 1.5 W at 80 MHz [GR712RC], both cores
print(f"\nGR712RC: {2*CAP:.0f} DMIPS / 1.5 W = {2*CAP/1.5:.0f} DMIPS/W both cores; "
      f"{CAP/1.5:.0f} DMIPS/W if only one core does work")
# LEON family DMIPS/MHz from [ESA-uP]
for nm, dm, f in (("UT699", 75, 66), ("LEON3FT-RTAX", 20, 25), ("GR712RC (per core)", 125, 100)):
    print(f"  {nm:<20} {dm/f:.2f} DMIPS/MHz")
print("  LEON3 (non-FT) 1.4 DMIPS/MHz, LEON4 1.7 DMIPS/MHz (stated on [ESA-uP])")

(HERE / "ch03_cpu_budget.json").write_text(json.dumps(dict(cap=CAP, yellow=YEL, red=RED, target=TARGET,
                                                            modes=res, tasks=tasks), indent=1))

# ---------------- Problem answers ----------------
print("\nProblems")
print(f"P3.1 one GR712RC core at 66 MHz: {DMIPS_PER_MHZ*66:.1f} DMIPS")
