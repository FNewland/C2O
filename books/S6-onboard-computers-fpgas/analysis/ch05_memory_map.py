#!/usr/bin/env python3
"""S6 Ch 5 -- memory-map audit (two map files), HK packet sizes, S6 dump/check limits,
HK store retention and flash endurance of the circular HK store.

Inputs: subsystems/memory_map.yaml, memory/memory_map.yaml, mcs/pus_services.yaml,
telemetry/hk_structures.yaml, simulation.yaml default_enabled_sids; packet overheads from the
simulator protocol layer (6 primary + 9 PUS-C TM secondary incl. 6-octet CUC + 2 SID + 2 CRC).
Checks: packet sizes recomputed by the simulator's own TMBuilder (second route); retention
checked by a discrete-event fill of the circular store; endurance by limiting cases.
"""
from __future__ import annotations

import math
import struct
import sys

from ch05_08_common import Log, cfg, REPO, DAY, YEAR, DESIGN_LIFE_YR

L = Log("ch05_memory_map")

# ------------------------------------------------------------- 1. the two maps
sub = cfg("subsystems/memory_map.yaml")["memory_regions"]
pus = cfg("memory/memory_map.yaml")
pr = pus["regions"]

def overlaps(regs, s="start", z="size"):
    r = sorted(regs, key=lambda x: x[s])
    return [(a["name"], b["name"]) for a, b in zip(r, r[1:]) if a[s] + a[z] > b[s]]

nv = [r for r in sub if r["type"] in ("readonly", "flash")]
ram = [r for r in sub if r["type"] == "ram"]
L.rec("subsystem map regions", len(sub))
L.rec("subsystem map non-volatile total", sum(r["size"] for r in nv) / 2**20, "MiB")
L.rec("subsystem map RAM total", sum(r["size"] for r in ram) / 2**10, "KiB")
L.rec("subsystem map top of NV", f"0x{max(r['start']+r['size'] for r in nv):08X}")
L.rec("subsystem map overlaps", len(overlaps(sub)))
L.rec("PUS S6 map regions", len(pr))
L.rec("PUS S6 map overlaps", len(overlaps(pr)))
sub_set = {(r["start"], r["size"]) for r in sub}
pus_set = {(r["start"], r["size"]) for r in pr}
only_sub = [r["name"] for r in sub if (r["start"], r["size"]) not in pus_set]
only_pus = [r["name"] for r in pr if (r["start"], r["size"]) not in sub_set]
L.rec("regions only in subsystem map", ", ".join(only_sub))
L.rec("regions only in PUS S6 map", ", ".join(only_pus))
L.rec("bytes reachable by S6 but absent from subsystem map", sum(r["size"] for r in pr if r["name"] in only_pus), "B")
L.rec("subsystem-map bytes not reachable by S6", sum(r["size"] for r in sub if r["name"] in only_sub) / 2**20, "MiB")
for r in nv:
    pass
# patchable window share of 256 MiB SDRAM (E2)
pus_ram = sum(r["size"] for r in pr if r["start"] >= 0x20000000)
L.rec("S6 patchable RAM window", pus_ram, "B")
L.rec("S6 RAM window share of 256 MiB", pus_ram / (256 * 2**20) * 100, "%")

# ------------------------------------------------------------- 2. HK packet sizes
FMT = {"B": 1, "b": 1, "H": 2, "h": 2, "I": 4, "i": 4, "f": 4, "d": 8}
OVH = 6 + 9 + 2 + 2
hk = cfg("telemetry/hk_structures.yaml")["structures"]
sizes = {}
for s in hk:
    pay = sum(FMT[p["pack_format"]] for p in s["parameters"])
    sizes[s["sid"]] = (s["name"], s["interval_s"], pay, pay + OVH)
# second route: the simulator's TMBuilder
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-common" / "src"))
try:
    from smo_common.telemetry.tm_builder import TMBuilder
    b = TMBuilder(apid=1, time_source=lambda: 1000.0)
    built = {s["sid"]: len(b.build_hk_packet(s["sid"], {}, [(p["param_id"], p["pack_format"], p.get("scale", 1)) for p in s["parameters"]])) for s in hk}
except Exception as e:  # pragma: no cover
    built = {}
for sid, (n, iv, pay, tot) in sorted(sizes.items()):
    L.rec(f"HK SID {sid} {n}: payload/packet", f"{pay}/{tot}", "octets", f"TMBuilder {built.get(sid)} interval {iv} s")
big = max(sizes.values(), key=lambda x: x[3])
L.rec("largest HK packet", big[3], "octets", f"{big[0]}; configs/tests quote 152")
slot = cfg("mcs/pus_services.yaml")["services"]["s15"]["stores"][0]
slot_b = slot["capacity_bytes"] / slot["capacity_packets"]
L.rec("HK store bytes per slot", slot_b, "B")
L.rec("HK slot margin over largest packet", (slot_b / big[3] - 1) * 100, "%")

# ------------------------------------------------------------- 3. S6 dump / check limits
lim = pus["limits"]
s6svc = cfg("mcs/pus_services.yaml")["services"]["s6"]
L.rec("max_dump_bytes memory_map / pus_services", f"{lim['max_dump_bytes']} / {s6svc['max_dump_bytes']}")
dump_pkt = 6 + 9 + 4 + 2 + lim["max_dump_bytes"] + 2
L.rec("TM(6,6) octets at max_dump_bytes", dump_pkt, "octets", "limit 256 (tm_builder MAX_TM_PACKET_OCTETS)")
max_in_256 = 256 - (6 + 9 + 4 + 2 + 2)
L.rec("largest dump that fits one 256-octet packet", max_in_256, "B")
img = 0x80000
L.rec("dumps to read one 512 KiB image at 233 B", math.ceil(img / max_in_256))
L.rec("checks to cover one 512 KiB image (max_check 1 MiB)", math.ceil(img / lim["max_check_bytes"]))
L.rec("checks to cover the 4 MiB HK store", math.ceil(0x400000 / lim["max_check_bytes"]), "", "if the store were mapped for S6")
L.rec("loads to patch one image at max_load 512 B", math.ceil(img / lim["max_load_bytes"]))

# ------------------------------------------------------------- 4. HK store retention
default = cfg("simulation.yaml")
dsids = None
def find(d):
    global dsids
    if isinstance(d, dict):
        for k, v in d.items():
            if k == "default_enabled_sids": dsids = v
            else: find(v)
find(default)
cap = slot["capacity_packets"]
def rate(sids):
    return sum(1.0 / sizes[s][1] for s in sids)
def byterate(sids):
    return sum(sizes[s][3] / sizes[s][1] for s in sids)
for label, sids in (("default SIDs", dsids), ("all SIDs", sorted(sizes))):
    r = rate(sids)
    L.rec(f"HK packets/s, {label} {sids}" if label == "default SIDs" else f"HK packets/s, {label}", r, "1/s")
    L.rec(f"HK store retention, {label}", cap / r / 3600, "h")
    L.rec(f"HK bytes/s, {label}", byterate(sids), "B/s")
    L.rec(f"HK store wraps per day, {label}", r * DAY / cap, "1/day")
    L.rec(f"HK store P/E cycles over {DESIGN_LIFE_YR:g} yr, {label}", r * DAY / cap * DESIGN_LIFE_YR * 365.25, "cycles")
# discrete-event check: fill a circular store, read age of oldest packet at steady state
from collections import deque
q = deque(maxlen=cap)
t = 0.0
sids = dsids
nxt = {s: 0.0 for s in sids}
while t < 30 * 3600:
    s = min(nxt, key=nxt.get); t = nxt[s]; q.append(t); nxt[s] += sizes[s][1]
L.rec("discrete-event retention, default SIDs", (q[-1] - q[0]) / 3600, "h")
# contact gap from O1 NUMBER_LOG (max 79.3 min)
L.rec("retention / max contact gap (79.3 min), default", cap / rate(dsids) / 60 / 79.3)
L.rec("retention / max contact gap (79.3 min), all SIDs", cap / rate(sorted(sizes)) / 60 / 79.3)

# ------------------------------------------------------------- 5. endurance requirement
for endu in (1e4, 1e5):
    for label, sids in (("default", dsids), ("all", sorted(sizes))):
        cyc = rate(sids) * DAY / cap * DESIGN_LIFE_YR * 365.25
        L.rec(f"endurance use {label} SIDs vs {endu:.0e}", cyc / endu * 100, "%")
# required endurance with factor 2 margin (assumption, text) for all SIDs
L.rec("required endurance, all SIDs, margin x2", 2 * rate(sorted(sizes)) * DAY / cap * DESIGN_LIFE_YR * 365.25, "cycles")
# configuration table: assume 1 rewrite per day (ASSUMPTION) -> cycles in 3 yr
L.rec("config table cycles at one rewrite/day, 3 yr", 365.25 * DESIGN_LIFE_YR, "cycles")
# limiting case: wear levelling over whole 16 MiB NOR instead of 4 MiB partition
L.rec("cycles if HK wear levelled over 16 MiB (all SIDs, bytes model)",
      byterate(sorted(sizes)) * DESIGN_LIFE_YR * YEAR / (16 * 2**20), "cycles")
L.save()
