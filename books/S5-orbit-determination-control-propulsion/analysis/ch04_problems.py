#!/usr/bin/env python3
"""S5 Ch 4 problem answers (numerical parts). Run: python3 -I ch04_problems.py"""
import json, math, sys
from pathlib import Path
from scipy.optimize import brentq
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
from c2o_core import orbit as CO  # noqa: E402
from ch04_rgt_search import nodal_revs_per_day  # noqa: E402

out = {}
for h in (400.0, 600.0, 800.0):
    out[f"p1_i_sso_{h:.0f}km_deg"] = math.degrees(CO.sso_inclination((A.RE + h) * 1e3))
inj = json.loads((HERE / "ch04_injection.json").read_text())
out["p2_ltan_drift_0p1_min_per_yr"] = inj["ltan_drift_di_0.1_min_per_yr"]
out["p2_ltan_after_2yr_min"] = 2 * inj["ltan_drift_di_0.1_min_per_yr"]
a15 = brentq(lambda a: nodal_revs_per_day(a) - 15.0, 6800, 7200, xtol=1e-9)
out["p3_15rev_1day_alt_km"] = a15 - A.RE
a16 = brentq(lambda a: nodal_revs_per_day(a) - 16.0, 6500, 6900, xtol=1e-9)
out["p3_16rev_1day_alt_km"] = a16 - A.RE
rg = json.loads((HERE / "ch04_rgt_search.json").read_text())
out["p4_sentinel2_alt_km"] = rg["sentinel2_alt_above_RE_km"]; out["p4_sentinel2_grid_km"] = rg["sentinel2_grid_km"]
a_s2 = A.RE + 786.0
out["p5_e_frozen_sentinel2"] = -(A.J3 / (2 * A.J2)) * (A.RE / a_s2) * math.sin(math.radians(98.62))
be = json.loads((HERE / "ch04_beta_eclipse.json").read_text())
out["p6_beta_star_deg"] = be["beta_star_cyl_deg"]
out["p6_dawn_dusk_beta_range_deg"] = be["ltan_06_00_beta_range_deg"]
out["p6_dawn_dusk_eclipse_max_min"] = be["ltan_06_00_eclipse_conical_range_min"][1]
out["p7_dv_0p05_m_s"] = inj["dv_plane_change_0.05_m_s"]
out["p7_fraction_of_capability"] = inj["dv_plane_change_0.05_m_s"] / 354.3277227687325   # iodine full load (Ch 10)
out["p7_fraction_of_former_capability"] = inj["dv_plane_change_0.05_m_s"] / 66.9
cv = json.loads((HERE / "ch04_coverage.json").read_text())
out["p8_revisit_20km_45deg_day"] = cv["mean_revisit_45deg_20km_swath_day"]
out["p8_revisit_273km_45deg_day"] = cv["mean_revisit_45deg_273km_swath_day"]
print(json.dumps(out, indent=2)); (HERE / "ch04_problems.json").write_text(json.dumps(out, indent=2))
