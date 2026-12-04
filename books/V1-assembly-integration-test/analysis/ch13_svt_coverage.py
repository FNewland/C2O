#!/usr/bin/env python3
"""Ch. 13 -- What a system validation test on the PFM can validate of the LEOP cards.

Parses the seven EOSAT-1 LEOP procedures (sim/configs/eosat1/procedures/leop/*.md),
counts steps, telecommands (**TC:** lines) and verifications (**Verify:** lines) per
card, and applies the step classification below:

  G  validated on the PFM in the SVT exactly as it will be flown (MCS -> link -> PFM)
  S  validated on the PFM only with a stimulus standing in for the space environment
     (RF SCOE in place of the station link, solar-array simulator, GPS signal
     simulator, lamp on the Sun sensors, burn-wire dummy load)
  O  cannot be validated on the ground with the PFM: first validated in orbit

The classification is the author's engineering judgement for EOSAT-1, stated per step
with its reason so a reader can disagree with it line by line.
Check: step, TC and Verify counts are re-derived by a second, independent regular
expression pass and must agree.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LEOP = REPO / "sim" / "configs" / "eosat1" / "procedures" / "leop"

CARDS = [  # flight order, O1 Table 14.1
    ("LEOP-001", "first_acquisition.md"),
    ("LEOP-002", "initial_health_check.md"),
    ("LEOP-004", "solar_array_verification.md"),
    ("LEOP-007", "sequential_power_on.md"),
    ("LEOP-005", "sun_acquisition.md"),
    ("LEOP-006", "time_sync.md"),
    ("LEOP-003", "initial_orbit_determination.md"),
]

CLASS = {
    "LEOP-001": {"1": ("S", "station receiver set-up exercised against the RF SCOE with Doppler injected; real station in the RF compatibility test"),
                 "2": ("G", "blind connection test from the MCS through the link chain"),
                 "3": ("S", "carrier lock and link quality measured over cable at set levels, not over the air"),
                 "4": ("G", "boot-loader state read from telemetry"),
                 "5": ("G", "boot into the application image"),
                 "5a": ("G", "beacon mode cleared, LOW rung selected"),
                 "6": ("G", "unset clock observed (clock left at epoch for the test)"),
                 "7": ("G", "EPS housekeeping request"),
                 "8": ("G", "log and report through the archive")},
    "LEOP-002": {k: ("G", "housekeeping read and compared with the card's bands") for k in "123456"},
    "LEOP-004": {"0": ("S", "deployment command verified into a burn-wire dummy load; real release only in the deployment test (Ch. 12)"),
                 "1": ("G", "detailed EPS telemetry"),
                 "2": ("S", "deployment switch states set by the stowed-to-deployed test harness; array current from the solar-array simulator"),
                 "3": ("S", "as step 2 for the -Y wing"),
                 "4": ("S", "generation supplied by the solar-array simulator"),
                 "5": ("S", "eclipse transition played by the solar-array simulator profile"),
                 "6": ("S", "wing symmetry checked on simulator-supplied currents"),
                 "7": ("G", "power-margin estimate from telemetry")},
    "LEOP-007": {"1": ("G", "EPS baseline on the solar-array simulator"),
                 "2": ("G", "heater lines switched on condition"),
                 "3": ("G", "AOCS suite line and SID 2 enable"),
                 "4": ("G", "magnetometer, magnetorquers, GPS enabled"),
                 "5": ("S", "DETUMBLE commanded on a static spacecraft: magnetometer reads the laboratory field; polarity checked with a coil (Ch. 11)"),
                 "6": ("G", "exit power state")},
    "LEOP-005": {"1": ("S", "body rates read from a static spacecraft (near zero)"),
                 "2": ("O", "rate damping needs free rotation in a real field"),
                 "3": ("S", "mode transition logic stepped with a lamp on the Sun sensors"),
                 "4": ("O", "Sun hold needs free attitude motion"),
                 "5": ("O", "generation in the hold needs real Sun pointing"),
                 "6": ("G", "logging of AOCS state")},
    "LEOP-006": {"1": ("G", "OBC status and communication"),
                 "2": ("G", "clock, reference and slant range read (range from the test set-up)"),
                 "3": ("G", "time delta calculated by the ground"),
                 "4": ("G", "time update command"),
                 "5": ("G", "time accuracy against the station reference"),
                 "6": ("G", "clock rate over a timed interval on the bench"),
                 "6a": ("S", "GPS discipline with a GPS signal simulator on the receiver antenna port"),
                 "7": ("G", "time-stamping confirmed and logged")},
    "LEOP-003": {"1": ("S", "navigation report from the GPS signal simulator"),
                 "2": ("S", "position fix of the simulated scenario"),
                 "3": ("S", "ECEF state of the simulated scenario"),
                 "4": ("S", "flight dynamics compares with the scenario truth"),
                 "5": ("S", "second fix from the simulator"),
                 "6": ("G", "orbit determination report distributed"),
                 "7": ("G", "GO/NO-GO poll and phase declaration; the phase counter is returned to its launch value afterwards and the return is a hand-over item")},
}


def parse(text: str):
    steps = re.findall(r"^### Step\s+([0-9]+[a-z]?)\b", text, flags=re.M)
    n_tc = len(re.findall(r"^\*\*TC:\*\*", text, flags=re.M))
    n_ver = len(re.findall(r"^\*\*Verify:\*\*", text, flags=re.M))
    return steps, n_tc, n_ver


def parse2(text: str):
    """Independent pass: line scan without regex anchors."""
    steps = tc = ver = 0
    for line in text.splitlines():
        if line.startswith("### Step"):
            steps += 1
        elif line.startswith("**TC:**"):
            tc += 1
        elif line.startswith("**Verify:**"):
            ver += 1
    return steps, tc, ver


def main():
    out = {"cards": [], "totals": {}}
    tot = {"steps": 0, "tc": 0, "verify": 0, "G": 0, "S": 0, "O": 0}
    for card, fn in CARDS:
        text = (LEOP / fn).read_text(encoding="utf-8")
        steps, n_tc, n_ver = parse(text)
        s2, t2, v2 = parse2(text)
        assert (len(steps), n_tc, n_ver) == (s2, t2, v2), (card, steps, n_tc, n_ver, s2, t2, v2)
        cls = CLASS[card]
        assert set(cls) == set(steps), (card, set(steps) ^ set(cls))
        counts = {k: sum(1 for s in steps if cls[s][0] == k) for k in "GSO"}
        out["cards"].append({"card": card, "file": fn, "steps": len(steps), "tc": n_tc, "verify": n_ver,
                             **counts, "classification": {s: cls[s] for s in steps}})
        tot["steps"] += len(steps); tot["tc"] += n_tc; tot["verify"] += n_ver
        for k in "GSO":
            tot[k] += counts[k]
    tot["pct_G"] = 100 * tot["G"] / tot["steps"]
    tot["pct_S"] = 100 * tot["S"] / tot["steps"]
    tot["pct_O"] = 100 * tot["O"] / tot["steps"]
    out["totals"] = tot
    # variant: no GPS signal simulator -> GPS-stimulated steps become O
    gps_steps = [("LEOP-003", k) for k in "12345"] + [("LEOP-006", "6a")]
    out["variant_no_gps_sim"] = {"moved_to_O": len(gps_steps), "O": tot["O"] + len(gps_steps),
                                 "S": tot["S"] - len(gps_steps),
                                 "pct_O": 100 * (tot["O"] + len(gps_steps)) / tot["steps"]}
    (HERE / "ch13_svt_coverage.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"{'card':9s} steps  TC  Ver   G  S  O")
    for c in out["cards"]:
        print(f"{c['card']:9s} {c['steps']:5d} {c['tc']:3d} {c['verify']:4d} {c['G']:3d}{c['S']:3d}{c['O']:3d}")
    print(f"{'total':9s} {tot['steps']:5d} {tot['tc']:3d} {tot['verify']:4d} {tot['G']:3d}{tot['S']:3d}{tot['O']:3d}"
          f"   G {tot['pct_G']:.0f} %  S {tot['pct_S']:.0f} %  O {tot['pct_O']:.0f} %")
    print("no GPS simulator:", out["variant_no_gps_sim"])


if __name__ == "__main__":
    main()
