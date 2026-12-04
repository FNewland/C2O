#!/usr/bin/env python3
"""S3 ch. 5 -- wing mass and specific power (WE5.4).

Inputs: wing assembly 1.07 kg each (eps.yaml comment, manual 01_eps.md 2.1.1),
0.120 m2 of cells and 0.143 m2 geometric per wing (eps.yaml), K_BOL/K_EOL
(00_baseline), EnduroSat double-deployable 1.065 kg and 19.2 W per 0.0715 m2
panel 'in LEO' (product data recorded in sim/docs/plan_2026-08b/POWER_SIZING.md),
D1 sect. 9.2 Step 5 areal densities.
"""
from __future__ import annotations

import json

import ch05_orbit_power as op

M_WING = 1.07
A_CELL, A_GEO = op.sp["wing_py_area_m2"], 0.143
out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": v, "unit": unit, "note": note}
    print(f"{k:<36s} {v:>9.4g} {unit:<6s} {note}")


p_bol = 2 * A_CELL * op.K_BOL
p_eol = 2 * A_CELL * op.K_EOL
rec("wings_P_BOL_normal", p_bol, "W")
rec("wings_P_EOL_normal", p_eol, "W")
rec("wings_mass", 2 * M_WING, "kg")
rec("spec_power_BOL", p_bol / (2 * M_WING), "W/kg")
rec("spec_power_EOL", p_eol / (2 * M_WING), "W/kg")
rec("areal_density_geo", M_WING / A_GEO, "kg/m2", "assembly incl. hinges and HDRM")
rec("packing_factor_wing", A_CELL / A_GEO, "")
# orbit-average specific power at worst beta, EOL (wings only)
wt = op.gen_numeric(op.BETA_WORST, op.F_WORST, op.K_EOL)
rec("wings_orbit_avg_EOL_worst", wt["wpy"] + wt["wmy"], "W")
rec("spec_power_orbit_avg_EOL", (wt["wpy"] + wt["wmy"]) / (2 * M_WING), "W/kg")
# EnduroSat cross-check: two panels per double-deployable wing
es_p = 2 * 19.2
rec("endurosat_wing_P_LEO", es_p, "W", "2 x 19.2 W")
rec("endurosat_spec_power", es_p / 1.065, "W/kg")
rec("eosat_vs_endurosat_P", (A_CELL * op.K_EOL) / es_p, "", "one wing EOL normal / product 'in LEO'")
# D1 Step 5 check: rigid deployable 1.5-2.0 kg/m2 + 0.1-0.3 kg mechanism per panel
lo = A_GEO * 1.5 + 2 * 0.1
hi = A_GEO * 2.0 + 2 * 0.3
rec("D1_mass_range_lo", lo, "kg")
rec("D1_mass_range_hi", hi, "kg")
json.dump(out, open(op.HERE / "out" / "ch05_mass.json", "w"), indent=1)
