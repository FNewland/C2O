#!/usr/bin/env python3
"""S5 Ch 11: commitment point for an EOSAT-1 collision-avoidance manoeuvre.

Chain (worst case and typical) from a go decision to the burn, built from configuration values:
  wait for the next pass (max gap 79.3 min / median 33 min, O1 NUMBER_LOG; orbit.yaml comment)
  upload and verify during the pass (mean pass 7.5 min; one pass assumed sufficient)
  orbit_manoeuvre activity up to the burn (activity_types.yaml timing.lead_time_s 1230 s to PROP_SET_BURN;
  the catbed wait_for can add up to 600 s more in the worst case)
  burn must be in daylight (prop.yaml allow_eclipse_burn: false; worst wait = max eclipse 35.2 min)
  and the activity requires contact (activity_types.yaml requires_contact: true; worst wait = max
  gap 79.3 min); the two waits overlap, so the worst burn-window wait is the larger of them
Lead time from burn to TCA: half an orbit (radial-displacement design) or one orbit (along-track).
Screening of the planned manoeuvre by the screening service: turnaround [ASSUMPTION: 1 h].
Run: python3 -I ch11_commitment_point.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import load_yaml, tle_elements, dump

acts = load_yaml("planning/activity_types.yaml")
act = next(a for a in acts["activity_types"] if a["name"] == "orbit_manoeuvre") if isinstance(acts, dict) and "activity_types" in acts else None
if act is None:
    for v in (acts.values() if isinstance(acts, dict) else acts):
        if isinstance(v, list):
            for a in v:
                if isinstance(a, dict) and a.get("name") == "orbit_manoeuvre":
                    act = a
T_min = tle_elements()["period_s"] / 60
dur_min = act["duration_s"] / 60
lead_min = act["timing"]["lead_time_s"] / 60
catbed_extra_min = 600 / 60
chain_worst = {"pass_wait": 79.3, "upload": 7.5, "activity_to_burn": lead_min + catbed_extra_min,
               "burn_window_wait": max(35.2, 79.3)}
chain_typ = {"pass_wait": 33.0, "upload": 7.5, "activity_to_burn": lead_min, "burn_window_wait": 0.0}
screen = 60.0
out = {"T_min": T_min, "activity_duration_min": dur_min, "lead_min": lead_min,
       "requires_daylight": act.get("requires_daylight"), "requires_contact": act.get("requires_contact")}
for name, ch in (("worst", chain_worst), ("typical", chain_typ)):
    s = sum(ch.values())
    out[name] = {"chain_min": s, "chain_plus_screen_min": s + screen,
                 "commit_before_TCA_halforbit_h": (s + screen + T_min / 2) / 60,
                 "commit_before_TCA_1orbit_h": (s + screen + T_min) / 60, "parts": ch}
dump("ch11_commitment_point", out)
print(json.dumps(out, indent=1))
