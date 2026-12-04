#!/usr/bin/env python3
"""Ch. 16 WE16.1 and WE16.3 -- threat coverage and the unauthenticated boot-loader channel.

1. The boot-loader command allowlist as implemented in the simulator engine
   (sim/packages/smo-simulator/src/smo_simulator/engine.py, the in_bootloader gate):
   S17.1; S9.128; S3.1/3/5/6/27 for SID 11; S20.1/3; S8.1 functions 19, 20, 52-57, 61, 66,
   67, 69, 120. Each entry is classified by what a spoofer could do with it
   (classification is this chapter's analysis):
     read      - no state change of consequence
     denial    - loses downlink, commanding or the application
     irreversible - cannot be undone
     integrity - corrupts state the ground relies on
     resource  - spends power or radiates
2. Threat table coverage: every telecommand path of EOSAT-1 has at least one mitigation.
Writes ch16_threats.json.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
BL = [
    ("S17.1 connection test", "read"),
    ("S9.128 set time (fails until application runs)", "integrity"),
    ("S3.1 create HK structure (SID 11 only)", "read"),
    ("S3.3 delete HK structure (SID 11)", "denial"),
    ("S3.5 enable HK (SID 11)", "read"),
    ("S3.6 disable HK (SID 11): beacon off", "denial"),
    ("S3.27 one-shot HK report (SID 11)", "read"),
    ("S20.1 parameter get", "read"),
    ("S20.3 parameter set", "integrity"),
    ("S8 f19 EPS_POWER_ON (any line)", "resource"),
    ("S8 f20 EPS_POWER_OFF (any line, incl. transmitter)", "denial"),
    ("S8 f52 OBC_REBOOT", "denial"),
    ("S8 f53 OBC_SWITCH_UNIT", "denial"),
    ("S8 f54 OBC_SELECT_BUS", "denial"),
    ("S8 f55 OBC_BOOT_APP", "read"),
    ("S8 f56 OBC_BOOT_INHIBIT", "denial"),
    ("S8 f57 OBC_CLEAR_REBOOT_CNT", "integrity"),
    ("S8 f61 OBC_DIAGNOSTIC", "read"),
    ("S8 f66 TTC_PA_ON", "resource"),
    ("S8 f67 TTC_PA_OFF", "denial"),
    ("S8 f69 TTC_DEPLOY_ANTENNA", "irreversible"),
    ("S8 f120 SYS_SET_MISSION_PHASE (guarded)", "integrity"),
]
NARROW = {"S17.1 connection test", "S3.27 one-shot HK report (SID 11)",
          "S20.1 parameter get", "S8 f55 OBC_BOOT_APP", "S8 f61 OBC_DIAGNOSTIC"}

PATHS = {
    "application VC, real-time TC": ["SDLS authentication", "anti-replay window", "S1 reports", "COP-1"],
    "application VC, time-tagged TC (S11)": ["SDLS authentication at uplink", "schedule report TC[11,17]"],
    "S6 memory load and image upload": ["SDLS authentication", "TC[6,9] check", "image CRC/hash before boot", "critical command arm-and-execute"],
    "S18/S19 on-board procedures and rules": ["SDLS authentication", "report all definitions", "ground database check"],
    "boot-loader channel": ["restricted set", "beacon shows sw_image and reboot_count", "proposed narrowing (WE16.3)"],
    "ground software and keys": ["access control", "key store separation", "two-person rule for critical commands"],
    "build chain (images, database)": ["signed releases", "reproducible builds", "ground reference copy"],
    "RF link (passive)": ["no encryption needed for TM by policy", "ITU-compliant emissions"],
}


def main():
    cls = Counter(c for _, c in BL)
    out = {
        "bootloader_entries": len(BL),
        "by_class": dict(cls),
        "harmful_entries": len(BL) - cls["read"],
        "entries": [{"command": n, "class": c} for n, c in BL],
        "narrow_unauthenticated_set": sorted(NARROW),
        "narrow_set_size": len(NARROW),
        "narrow_set_all_read": all(dict(BL)[n] == "read" for n in NARROW),
        "tc_paths": len(PATHS),
        "paths_without_mitigation": [p for p, m in PATHS.items() if not m],
        "paths": PATHS,
    }
    (HERE / "ch16_threats.json").write_text(json.dumps(out, indent=2))
    print(json.dumps({k: v for k, v in out.items() if k not in ("entries", "paths")}, indent=2))


if __name__ == "__main__":
    main()
