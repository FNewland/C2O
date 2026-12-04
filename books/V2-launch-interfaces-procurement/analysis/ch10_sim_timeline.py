#!/usr/bin/env python3
"""V2 Ch 10 -- run the EOSAT-1 simulator from separation and log the timeline.

Starts the open simulator (sim/packages/smo-simulator) in the separation state
(engine.configure_separation_state(): phase 1, 1800 s timer) at orbit.yaml
t0_epoch and ticks it for 2400 s in 5 s steps, logging every change of
  spacecraft phase (engine._spacecraft_phase),
  UHF beacon commanded state (0x0526 beacon_tx_on) and radiating flag
  (0x0527 beacon_active), S-band transmit flag (0x0525 tx_active),
  antenna_deployed and the station-in-view flag used by the TTC model.

Purpose: confirm the timer and phase transitions the chapter quotes (H4) and
check whether any transmitter radiates while the separation timer runs.
Run:  python3 ch10_sim_timeline.py [--json out.json]
"""
import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SIM = REPO / "sim"
sys.path[:0] = [str(SIM / "packages" / "smo-simulator" / "src"),
                str(SIM / "packages" / "smo-common" / "src")]
# Simulator dump files go inside the volume folder (reviewer change 2026-12-03; was a /tmp mkdtemp).
_DUMP = HERE / "_smo_dump"
_DUMP.mkdir(exist_ok=True)
os.environ["SMO_DUMP_DIR"] = str(_DUMP)

import logging  # noqa: E402
logging.disable(logging.WARNING)

from smo_simulator.engine import SimulationEngine  # noqa: E402

DT = 5.0
T_END = 2400.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    args = ap.parse_args()
    eng = SimulationEngine(SIM / "configs" / "eosat1")
    eng.configure_separation_state()
    ttc = eng.subsystems["ttc"]
    events, last, t = [], None, 0.0
    beacon_on_phase1 = 0.0
    while t < T_END:
        eng._tick_once(DT)
        t += DT
        s = ttc._state
        key = {
            "phase": int(eng._spacecraft_phase),
            "beacon_tx_on": int(eng.params.get(0x0526, 0)),
            "beacon_active": int(eng.params.get(0x0527, 0)),
            "sband_tx_active": int(eng.params.get(0x0525, 0)),
            "antenna_deployed": bool(getattr(s, "antenna_deployed", False)),
            "in_contact": bool(getattr(s, "in_contact", False)),
        }
        if key["phase"] <= 1 and key["beacon_active"]:
            beacon_on_phase1 += DT
        if key != last:
            events.append({"t_s": t, **key})
            last = key
    out = {"dt_s": DT, "events": events,
           "beacon_active_seconds_in_phase_le_1": beacon_on_phase1}
    for e in events:
        print(f"t = {e['t_s']:7.1f} s ({e['t_s']/60:6.2f} min)  " +
              "  ".join(f"{k}={v}" for k, v in e.items() if k != "t_s"))
    print(f"beacon radiating while phase <= 1: {beacon_on_phase1:.0f} s "
          f"(resolution {DT:.0f} s)")
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
