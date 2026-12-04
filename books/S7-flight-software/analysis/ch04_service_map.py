#!/usr/bin/env python3
"""S7 Chapter 4 -- mapping EOSAT-1's PUS services onto NASA cFS and F Prime
(worked example 4.1).

Service list read from mcs/pus_services.yaml; TC counts from
commands/tc_catalog.yaml.  The mapping itself is engineering judgement from
the cFS bundle app list (CFS) and the F Prime component list (FPRIME-UM,
fetched 2026-12-01).  Check: every configured service appears exactly once
with one primary element (or GAP) per framework; gaps counted.
Writes ch04_service_map.json.
"""
from __future__ import annotations
import json, collections
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
svc = sorted(int(k[1:]) for k in yaml.safe_load(open(CFG / "mcs/pus_services.yaml"))["services"])
cnt = collections.Counter(c["service"] for c in yaml.safe_load(open(CFG / "commands/tc_catalog.yaml"))["commands"])
GAP = "GAP"
MAP = {  # service: (cFS element, F Prime element, fit: full/partial/gap per framework)
    1:  ("GAP (command counters in each app; no TM[1,x] reports)", "Svc.CmdDispatcher (command response status)", "gap", "partial"),
    2:  ("GAP (device access lives inside each app)", "GAP (project driver components)", "gap", "gap"),
    3:  ("HK app + per-app HK packets", "Svc.TlmPacketizer / Svc.TlmChan", "full", "full"),
    5:  ("cFE Event Services (EVS)", "Svc.EventManager", "full", "full"),
    6:  ("MM (memory manager) + CS (checksum)", "GAP (no standard memory load/dump component)", "full", "gap"),
    8:  ("App commands routed over the software bus by CI", "Svc.CmdDispatcher to component commands", "full", "full"),
    9:  ("cFE Time Services (TIME)", "Time component (Svc.PosixTime / Svc.OsTime)", "full", "partial"),
    11: ("SC absolute-time sequences (ATS)", "Svc.CmdSequencer / Svc.FpySequencer (absolute time tags)", "full", "full"),
    12: ("LC watchpoints", "GAP (no standard limit-check component)", "full", "gap"),
    13: ("CF (CFDP)", "Svc.FileDownlink / Svc.FileUplink / Svc.CfdpManager", "partial", "partial"),
    15: ("DS (data storage) + FM", "Svc.ComLogger / Svc.DpManager", "partial", "partial"),
    17: ("NOOP command of each app", "Svc.CmdDispatcher NO_OP", "full", "full"),
    18: ("SC relative-time sequences (RTS)", "Svc.CmdSequencer / Svc.FpySequencer", "partial", "partial"),
    19: ("LC actionpoints starting SC RTS; HS event monitor", "GAP (no standard event-action component)", "partial", "gap"),
    20: ("cFE Table Services (TBL)", "Svc.PrmDb", "partial", "full"),
}
rows = []
for s in svc:
    c, f, fc, ff = MAP[s]
    rows.append({"service": s, "tcs": cnt.get(s, 0), "cfs": c, "fprime": f, "cfs_fit": fc, "fprime_fit": ff})
fit = lambda key: dict(collections.Counter(r[key] for r in rows))
out = {"rows": rows, "n_services": len(svc), "cfs_fit": fit("cfs_fit"), "fprime_fit": fit("fprime_fit"),
       "check_every_service_once": sorted(MAP) == svc,
       "tcs_in_gap_services_cfs": sum(r["tcs"] for r in rows if r["cfs_fit"] == "gap"),
       "tcs_in_gap_services_fprime": sum(r["tcs"] for r in rows if r["fprime_fit"] == "gap")}
(HERE / "ch04_service_map.json").write_text(json.dumps(out, indent=1))
print({k: v for k, v in out.items() if k != "rows"})
