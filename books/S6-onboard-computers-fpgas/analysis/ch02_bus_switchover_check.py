#!/usr/bin/env python3
"""S6 Chapter 2 §2.3.2: does a failure of CAN-A alone switch EOSAT-1 to CAN-B, or does it
trip the on-board 'CAN bus loss' rule? Runs the simulator's own OBDH model at 1 Hz.

Inputs: obdh.yaml; fdir.yaml rule obdh.can_bus_status < 1 -> spacecraft_emergency;
manual 04 §3.6 ('the OBC automatically switches to CAN-B').
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.path[:0] = [str(REPO / "sim/packages/smo-simulator/src"), str(REPO / "sim/packages/smo-common/src")]
from smo_simulator.models.obdh_basic import OBDHBasicModel  # noqa: E402

obdh = yaml.safe_load(open(CFG / "subsystems/obdh.yaml", encoding="utf-8"))
fdir = yaml.safe_load(open(CFG / "subsystems/fdir.yaml", encoding="utf-8"))
rule = next(r for r in fdir["rules"] if r["parameter"] == "obdh.can_bus_status") if "rules" in fdir else None
print("FDIR rule:", rule)

m = OBDHBasicModel(); m.configure(obdh)
sp = {0x0110: 1.0}
m.handle_command({"command": "obc_boot_app"})
for _ in range(12):
    m.tick(1.0, None, sp)
print(f"before: active_bus={m._state.active_bus} can_bus_status(0x0A11)={sp.get(0x0A11)}")
m.inject_failure("bus_failure", bus="A")
for k in range(1, 31):
    m.tick(1.0, None, sp)
print(f"30 s after CAN-A failure: active_bus={m._state.active_bus}, bus_a={m._state.bus_a_status}, "
      f"bus_b={m._state.bus_b_status}, can_bus_status={sp.get(0x0A11)}")
tripped = sp.get(0x0A11, 1.0) < 1.0
print(f"rule 'can_bus_status < 1' would fire with CAN-B healthy: {tripped}")
r = m.handle_command({"command": "obc_select_bus", "bus": 1})
m.tick(1.0, None, sp)
print(f"after OBC_SELECT_BUS bus=1: {r}, can_bus_status={sp.get(0x0A11)}")
