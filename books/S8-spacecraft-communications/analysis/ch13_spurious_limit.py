#!/usr/bin/env python3
"""Spurious-domain limits of RR Appendix 3 for EOSAT-1's two transmitters (added in the review pass,
2026-12-03). Space services (space stations): attenuation below the total mean power of
43 + 10 log10(P[W]) dB or 60 dBc, whichever is less stringent, in a 4 kHz reference bandwidth
[ITU_RR, Appendix 3]. Compares the limits with the design values of Chapters 7 and 13."""
import json, math
from pathlib import Path
import yaml
HERE = Path(__file__).resolve(); CFG = HERE.parents[3] / "sim" / "configs" / "eosat1"
ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
def limit_dbc(p_w): return min(43.0 + 10 * math.log10(p_w), 60.0)
p_s = ttc["pa_ref_power_w"]; p_max = ttc["pa_max_power_w"]; p_b = ttc["beacon"]["rf_power_w"]
r = {
 "s_band_nominal_w": p_s, "limit_s_nominal_dbc": round(limit_dbc(p_s), 2),
 "s_band_max_w": p_max, "limit_s_max_dbc": round(limit_dbc(p_max), 2),
 "ch07_project_requirement_dbc": 60.0,
 "ch07_requirement_tighter_by_db": round(60.0 - limit_dbc(p_s), 2),
 "beacon_w": p_b, "limit_beacon_dbc": round(limit_dbc(p_b), 2),
 "beacon_h5_requirement_selfcompat_dbc_23p5_coupling_40dB_rx_arm": 26.5,   # Ch 13 WE 13.3
 "beacon_h5_governing_requirement_dbc": round(max(26.5, limit_dbc(p_b)), 2),
 "beacon_h5_eirp_dbw_at_limit": round(10 * math.log10(p_b) - limit_dbc(p_b), 2),   # 0 dBi at the harmonic
 "beacon_h5_example_40dBc_shortfall_db": round(limit_dbc(p_b) - 40.0, 2),
}
# checks: limiting cases of the formula
assert abs(limit_dbc(1.0) - 43.0) < 1e-9 and limit_dbc(100.0) == 60.0 and abs(limit_dbc(10 ** 1.7) - 60.0) < 1e-9
print(json.dumps(r, indent=1)); HERE.with_suffix(".json").write_text(json.dumps(r, indent=1))
