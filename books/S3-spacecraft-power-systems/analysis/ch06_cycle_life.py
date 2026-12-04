#!/usr/bin/env python3
"""S3 ch. 6 -- cycle-life screen for the EOSAT-1 battery (WE6.3, Fig. 6.4).

Power-law fits N = A DoD^-k to the open Sandia dataset of Preger et al. (2020),
25 C, 0.5C/1C, cycles to 80 % capacity, as tabulated in D1 sect. 9.3.2:
NMC A=618 k=1.88; NCA A=278 k=2.08; LFP A=6555 k=1.11; measured NMC points
(DoD, N) = (1.0, 430), (0.6, 2750), (0.2, 10750).
EOSAT-1 demand: 15.24 orbits/day (TLE) -> 5566 cycles/yr (NUMBERS H5.4);
eclipse DoD 13.34 % nameplate (H5.2).  Second route: NASA PCoE cell B0005
(100 % DoD, 2 A, 24 C) cycles to 80 % from ch06_cell_fit.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FITS = {"NMC": (618.0, 1.88), "NCA": (278.0, 2.08), "LFP": (6555.0, 1.11)}
MEAS_NMC = [(1.0, 430), (0.6, 2750), (0.2, 10750)]
CYC_YR = 15.24 * 365.25
DOD = 13.34 / 100 * 1.0
base = json.loads((HERE / "out" / "00_baseline.json").read_text())
DOD = base["H5.DoD_nameplate"]["value"]
E_ECL = base["H5.eclipse_energy_Wh"]["value"]
fit6 = json.loads((HERE / "out" / "ch06_cell_fit.json").read_text())["numbers"]
out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    print(f"{k:<40s} {v:>10.5g} {unit:<7s} {note}")


N = lambda chem, d: FITS[chem][0] * d ** -FITS[chem][1]
dod_allow = lambda chem, n: (FITS[chem][0] / n) ** (1 / FITS[chem][1])
req3 = 3 * CYC_YR
rec("cycles_per_year", CYC_YR, "1/yr")
rec("required_3yr", req3, "cycles")
rec("required_5yr", 5 * CYC_YR, "cycles")
rec("dod_nameplate", DOD, "")
for chem in FITS:
    rec(f"N_{chem}_at_dod", N(chem, DOD), "cycles")
    rec(f"ratio_{chem}_3yr", N(chem, DOD) / req3, "")
    rec(f"dod_allow_{chem}_3yr", dod_allow(chem, req3), "")
    rec(f"dod_allow_{chem}_5yr", dod_allow(chem, 5 * CYC_YR), "")
# fit quality at the measured NMC points
for d, n in MEAS_NMC:
    rec(f"NMC_fit_vs_meas_{int(d*100)}", N("NMC", d) / n, "", f"measured {n}")
# sensitivities on NMC
cases = {"window_87Wh": E_ECL / 87.0,
         "fade20_nameplate": DOD / 0.8,
         "eclipse_no_TX": 11.0 / 100,      # NUMBERS note N3: 18.9 W fixed loads -> 11.0 Wh
         "fade20_window": E_ECL / 87.0 / 0.8}
for k, d in cases.items():
    rec(f"dod_{k}", d, "")
    rec(f"N_NMC_{k}", N("NMC", d), "cycles")
    rec(f"ratio_NMC_{k}_3yr", N("NMC", d) / req3, "")
# second route: PCoE B0005 at 100 % DoD vs the NMC fit at 100 %
rec("pcoe_b0005_cycles_80", fit6["b0005_cycles_to_80pct"]["value"], "cycles")
rec("pcoe_vs_NMCfit_100", fit6["b0005_cycles_to_80pct"]["value"] / N("NMC", 1.0), "")
# battery energy needed for a 3-yr life at the allowable NMC DoD, with 20 % fade at EOL
e_req = E_ECL / dod_allow("NMC", req3)
rec("E_bat_req_cycle_life", e_req, "Wh", "13.34 Wh / allowable DoD")
rec("E_bat_req_cycle_life_fade20", e_req / 0.8, "Wh")
json.dump(out, open(HERE / "out" / "ch06_cycle_life.json", "w"), indent=1)
