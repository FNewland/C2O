#!/usr/bin/env python3
"""S5 Ch 11: commitment point for an EOSAT-1 collision-avoidance manoeuvre.

Chain (worst case and typical) from a go decision to the burn, built from configuration values:
  wait for the next pass (max gap 79.3 min / median 33 min, O1 NUMBER_LOG; orbit.yaml comment)
  upload and verify during the pass (mean pass 7.5 min; one pass assumed sufficient)
  orbit_manoeuvre activity up to the arc centre (iodine baseline: activity_types.yaml timing.lead_time_s
  1080 s to PROP_SET_BURN/ARM; the reservoir wait_for can add up to its 600 s timeout in the worst case;
  60 s ignition (prop.yaml ignition_time_s); then half the firing time, because the CW lead is counted
  from the arc centre)
  arc must be in daylight (prop.yaml allow_eclipse_burn: false; worst wait = max eclipse 35.2 min)
  and the activity requires contact (activity_types.yaml requires_contact: true; worst wait = max
  gap 79.3 min); the two waits overlap, so the worst burn-window wait is the larger of them
Lead time from burn to TCA: half an orbit (radial-displacement design) or one orbit (along-track).
Screening of the planned manoeuvre by the screening service: turnaround [ASSUMPTION: 1 h].
Firing time per manoeuvre from ch11_cam_sizing_out.json (41.0 mm/s for the synthetic CDM at one orbit,
17.0 mm/s at half an orbit, 0.1 m/s the budgeted event). The former monopropellant chain (lead 1230 s,
catbed wait 600 s, burn of seconds) is kept under 'former'.
Run: python3 -I ch11_commitment_point.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import load_yaml, tle_elements, iodine, dump

io = iodine()
cam = json.loads((Path(__file__).resolve().parent / "ch11_cam_sizing_out.json").read_text())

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
reservoir_extra_min = 600 / 60          # wait_for timeout on prop.tank_temp >= 80 C
ign_min = io["t_ign"] / 60
screen = 60.0
out = {"T_min": T_min, "activity_duration_min": dur_min, "lead_min": lead_min,
       "requires_daylight": act.get("requires_daylight"), "requires_contact": act.get("requires_contact")}
cases = {"halforbit_17mm": (cam["iodine"]["17p0"]["t_min"], T_min / 2),
         "1orbit_41mm": (cam["iodine"]["41p0"]["t_min"], T_min),
         "1orbit_100mm_budget": (cam["iodine"]["100"]["t_min"], T_min)}
for cname, (t_fire, lead) in cases.items():
    for name, worst in (("worst", True), ("typical", False)):
        ch = {"pass_wait": 79.3 if worst else 33.0, "upload": 7.5,
              "activity_to_arc_centre": lead_min + (reservoir_extra_min if worst else 0.0) + ign_min + t_fire / 2,
              "arc_window_wait": max(35.2, 79.3) if worst else 0.0}
        s_ = sum(ch.values())
        out[f"{cname}_{name}"] = {"chain_min": s_, "chain_plus_screen_min": s_ + screen,
                                  "commit_before_TCA_h": (s_ + screen + lead) / 60, "parts": ch,
                                  "arm_to_cutoff_min": ign_min + t_fire}
# former monopropellant chain (lead 1230 s, catbed wait up to 600 s, burn of about a second)
fl = 1230 / 60
for name, ch in (("worst", {"pass_wait": 79.3, "upload": 7.5, "activity_to_burn": fl + 10.0,
                            "burn_window_wait": 79.3}),
                 ("typical", {"pass_wait": 33.0, "upload": 7.5, "activity_to_burn": fl,
                              "burn_window_wait": 0.0})):
    s_ = sum(ch.values())
    out[f"former_{name}"] = {"chain_min": s_, "chain_plus_screen_min": s_ + screen,
                             "commit_before_TCA_halforbit_h": (s_ + screen + T_min / 2) / 60,
                             "commit_before_TCA_1orbit_h": (s_ + screen + T_min) / 60, "parts": ch}
out["shift_vs_former_worst_min"] = {c: out[f"{c}_worst"]["chain_min"] - out["former_worst"]["chain_min"]
                                    for c in cases}
dump("ch11_commitment_point", out)
print(json.dumps(out, indent=1))
