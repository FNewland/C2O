#!/usr/bin/env python3
"""Ch. 8 -- on-board autonomy: S12/S19 chains, OBCP timing, rule graph.

WE8.1  Battery-critical chain. Flies the simulator engine (reference model, GPL-3.0, run not
       reused): payload on, SoC placed just above 10 % and a 1 Hz discharge forced through
       the threshold; records, per tick, the S5 events, the TM(12,12) reports and the S19
       rules that fire. Check: the order and the tick count against the code reading of
       engine._tick_once (models -> S12 -> model events -> S19, same tick).
WE8.2  OBCP timing. (a) Closed form: cumulative step times of obcp/04_orbit_manoeuvre.yaml
       and 02_safe_mode_entry.yaml. (b) Second route: the engine runs OBCP 2 with the AOCS
       wheel line OFF and OBCP 4 as shipped; each step's dispatch tick and S1 outcome is
       recorded, and whether OBCP_STEP_FAILED (0x0703) is raised.
WE8.3  Trigger-action graph of monitoring/s19_rules.yaml: rules per trigger, rules bound to a
       parameter that more than one S12 definition monitors, cycles in the graph built from
       the action -> event table (from code reading, listed below), one-sided arming.
8.2.2  Repetition count: false-alarm rate and added latency for a noisy sensor.

Run: python3 ch08_autonomy.py -> ch08_autonomy.json
"""
from __future__ import annotations

import json
import logging
import math
import os
import struct
import sys
from collections import defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
for p in ("smo-common", "smo-simulator", "smo-rfsim"):
    sys.path.insert(0, str(REPO / f"sim/packages/{p}/src"))
os.environ.setdefault("SMO_DUMP_DIR", str(HERE / "_dumps" / "ch08"))  # inside the volume
logging.disable(logging.CRITICAL)


def load(rel):
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


R: dict = {}
rules = load("monitoring/s19_rules.yaml")["s19_rules"]
s12 = load("monitoring/s12_definitions.yaml")["s12_definitions"]
events = {int(e["id"]) if isinstance(e["id"], int) else int(str(e["id"]), 0): e["name"]
          for e in load("events/event_catalog.yaml")["events"]}
funcs = {c["func_id"]: c["name"] for c in load("commands/tc_catalog.yaml")["commands"]
         if c["service"] == 8}

# =============================================================== WE8.2 (a) closed form
def cum(fname):
    st = yaml.safe_load((CFG / "obcp" / fname).read_text())["procedure"]["steps"]
    t, out = 0.0, []
    for s in st:
        t += float(s["delay_s"])
        out.append({"t_s": t, "func": s.get("func_id"), "name": funcs.get(s.get("func_id")),
                    "data": s.get("data_hex", "")})
    return out


ob4, ob2 = cum("04_orbit_manoeuvre.yaml"), cum("02_safe_mode_entry.yaml")
# Iodine OBCP 4 (2026-12): steps located by function id, not by position (110 SET_BURN, 108 ARM,
# 111 EXECUTE, 109 DISARM). Arc duration = ignition + dv / (F / m_wet) from prop.yaml.
ix = {s["func"]: i for i, s in enumerate(ob4)}
i_set, i_arm, i_exe, i_dis = ix[110], ix[108], ix[111], ix[109]
burn_dv = struct.unpack(">f", bytes.fromhex(ob4[i_set]["data"][:8]))[0]
prop = load("subsystems/prop.yaml")
m_wet = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
fire_s = burn_dv * m_wet / prop["thrust_n"]
arc_s = prop["ignition_time_s"] + fire_s
R["we82_closed"] = {"obcp4": ob4, "obcp4_total_s": ob4[-1]["t_s"], "obcp2": ob2,
                    "obcp2_total_s": ob2[-1]["t_s"], "set_to_arm_s": ob4[i_arm]["t_s"] - ob4[i_set]["t_s"],
                    "execute_to_disarm_s": ob4[i_dis]["t_s"] - ob4[i_exe]["t_s"],
                    "arm_window_s": 300, "firing_s": round(fire_s, 1), "ignition_s": prop["ignition_time_s"],
                    "burn_duration_s": round(arc_s, 1),
                    "disarm_margin_s": round(ob4[i_dis]["t_s"] - ob4[i_exe]["t_s"] - arc_s, 1),
                    "warmup_to_set_s": ob4[i_set]["t_s"] - ob4[1]["t_s"],
                    "burn_dv_m_s": round(burn_dv, 3)}

# =============================================================== engine helpers
from smo_simulator.engine import SimulationEngine  # noqa: E402
from smo_common.protocol.ecss_packet import decommutate_packet  # noqa: E402


def new_engine():
    e = SimulationEngine(CFG)
    e._spacecraft_phase = 6
    e.subsystems["obdh"]._state.sw_image = 1
    e.tm_builder.set_apid(1)
    return e


def tap(e):
    log = []
    orig_ev, orig_tm, orig_s19 = e._emit_event, e._enqueue_tm, e._dispatcher._s19_dispatch
    clock = {"tick": 0}

    def ev(d):
        log.append(("event", clock["tick"], int(d.get("event_id", 0)), str(d.get("description", ""))[:90]))
        return orig_ev(d)

    def tm(p):
        d = decommutate_packet(p)
        if d and d.secondary:
            s, st = d.secondary.service, d.secondary.subtype
            if s == 1 and st in (2, 8):
                code = struct.unpack(">H", d.data_field[4:6])[0]
                n = d.data_field[6] if len(d.data_field) > 6 else 0
                log.append(("s1", clock["tick"], f"TM[1,{st}]", f"0x{code:04X} "
                            + d.data_field[7:7 + n].decode("utf-8", "replace")[:80]))
            elif s == 1 and st == 7:
                log.append(("s1", clock["tick"], "TM[1,7]", ""))
            elif s == 12 and st == 12:
                log.append(("s12", clock["tick"], "TM[12,12]", d.data_field[:6].hex()))
        return orig_tm(p)

    def s19(ea, f, data=b""):
        log.append(("s19", clock["tick"], ea, funcs.get(f, f)))
        return orig_s19(ea, f, data)

    e._emit_event, e._enqueue_tm, e._dispatcher._s19_dispatch = ev, tm, s19
    return log, clock


# =============================================================== WE8.1 battery chain
e = new_engine()
eps = e.subsystems["eps"]
eps._state.power_lines["payload"] = True
e.subsystems["payload"].handle_command({"command": "set_mode", "mode": 1})
e._tick_once(1.0)
log, clock = tap(e)
soc_trace = []
# Force the SoC down through 10 % at 0.2 %/tick (a deep discharge, compressed in time)
eps._state.bat_soc_pct = 10.5
eps._state._prev_soc = 10.5
for k in range(1, 6):
    clock["tick"] = k
    eps._state.bat_soc_pct = 10.5 - 0.2 * k
    e._tick_once(1.0)
    soc_trace.append((k, round(eps._state.bat_soc_pct, 2), round(e.params.get(0x0101, -1), 2)))
first_cross = next(k for k, soc, _ in soc_trace if soc < 10.0)
fired = [x for x in log if x[0] == "s19"]
R["we81"] = {"soc_trace": soc_trace, "first_tick_below_10": first_cross,
             "s19_fired": fired,
             "events": [x for x in log if x[0] == "event" and x[2] in (0x0102, 0x9101, 0x0101)],
             "tm12": [x for x in log if x[0] == "s12"],
             "payload_line_after": eps._state.power_lines.get("payload"),
             "payload_mode_after": e.subsystems["payload"]._state.mode,
             "rules_on_event_0x0102": [r["ea_id"] for r in rules
                                       if r["trigger"]["kind"] == "event" and r["trigger"]["id"] == 0x0102]}
R["we81"]["latency_ticks"] = (min(x[1] for x in fired) - first_cross) if fired else None

# =============================================================== WE8.2 (b) OBCP 2 with wheels unpowered
e = new_engine()
e.subsystems["eps"]._state.power_lines["aocs_wheels"] = False
e._tick_once(1.0)
log, clock = tap(e)
e._obcp_manager.start(2)
for k in range(1, 8):
    clock["tick"] = k
    e._tick_once(1.0)
R["we82_obcp2"] = {"log": [x for x in log if x[0] in ("s1",) or
                           (x[0] == "event" and 0x0700 <= x[2] <= 0x0703)],
                   "step_failed_raised": any(x[0] == "event" and x[2] == 0x0703 for x in log),
                   "rejections": sum(1 for x in log if x[0] == "s1" and x[2] in ("TM[1,2]", "TM[1,8]"))}

# =============================================================== WE8.2 (b) OBCP 4 as shipped
e = new_engine()
e._tick_once(1.0)
log, clock = tap(e)
e._obcp_manager.start(4)
for k in range(1, int(R["we82_closed"]["obcp4_total_s"]) + 40):
    clock["tick"] = k
    e._tick_once(1.0)
R["we82_obcp4"] = {"log": [x for x in log if x[0] == "s1" or
                           (x[0] == "event" and (0x0700 <= x[2] <= 0x0703 or 0x0800 <= x[2] <= 0x08FF))],
                   "step_failed_raised": any(x[0] == "event" and x[2] == 0x0703 for x in log),
                   "completed": any(x[0] == "event" and x[2] == 0x0701 for x in log)}

# =============================================================== WE8.3 rule graph
# Action -> events it can raise (from reading the simulator source; each entry names the file):
ACTION_EVENTS = {
    50: [0x0F0A],   # OBC_SET_MODE(1) -> sc mode SAFE -> SAFE_MODE_ENTRY (engine._check_safe_mode_events)
    83: [0x0111, 0x0F0A],  # EPS_SET_MODE -> EPS_SAFE_MODE_ENTRY (engine)
    112: [],        # PROP_ABORT -> burn abort events 0x08xx not used as triggers (prop_basic)
    109: [], 114: [], 20: [], 16: [], 17: [], 1: [], 2: [], 6: [], 26: [], 32: [],
    51: [], 54: [], 61: [], 67: [], 68: [], 99: [], 0: [],
}
graph = defaultdict(set)
trig = defaultdict(list)
for r in rules:
    if not r.get("enabled", True):
        continue
    t = r["trigger"]
    key = ("E" if t["kind"] == "event" else "P") + f"{t['id']:04X}"
    trig[key].append(r["ea_id"])
    for ev_id in ACTION_EVENTS.get(r["action_func_id"], []):
        graph[r["ea_id"]].add("E" + f"{ev_id:04X}")
# rule -> rule edges
edges = []
for r in rules:
    for ek in graph.get(r["ea_id"], []):
        for r2 in trig.get(ek, []):
            edges.append((r["ea_id"], r2))
adj = defaultdict(list)
for a, b in edges:
    adj[a].append(b)


def has_cycle():
    color = {}

    def dfs(u):
        color[u] = 1
        for v in adj[u]:
            if color.get(v) == 1 or (color.get(v) is None and dfs(v)):
                return True
        color[u] = 2
        return False
    return any(color.get(u) is None and dfs(u) for u in list(adj))


mon_count = defaultdict(list)
for i, d in enumerate(s12):
    mon_count[d["param_id"]].append((i, d["name"], d["low_limit"], d["high_limit"], d["severity"]))
multi = []
for r in rules:
    t = r["trigger"]
    if t["kind"] == "param" and len(mon_count[t["id"]]) > 1:
        multi.append({"ea_id": r["ea_id"], "param": f"0x{t['id']:04X}", "limit": t.get("limit", "any"),
                      "monitors": mon_count[t["id"]], "action": funcs.get(r["action_func_id"])})
shared = {k: v for k, v in trig.items() if len(v) > 1}
R["we83"] = {"n_rules": len(rules), "n_enabled": sum(1 for r in rules if r.get("enabled", True)),
             "n_event_triggers": sum(1 for r in rules if r["trigger"]["kind"] == "event"),
             "n_param_triggers": sum(1 for r in rules if r["trigger"]["kind"] == "param"),
             "rule_edges": edges, "cycle": has_cycle(),
             "shared_triggers": shared, "multi_monitor_bindings": multi,
             "one_sided": [r["ea_id"] for r in rules if r["trigger"].get("limit") in ("high", "low")],
             "bootloader_blocked_funcs": [52, 53, 55, 56],
             "actions_in_rules": sorted({r["action_func_id"] for r in rules}),
             "reboot_reachable": any(r["action_func_id"] in (52, 53) for r in rules)}

# =============================================================== 8.2.2 repetition
def fa_per_day(p, n, fs=1.0):
    # expected number of runs of >= n consecutive exceedances per day (stationary, independent)
    return 86400 * fs * (1 - p) * p ** n


R["rep"] = {f"p{p}_n{n}": {"fa_per_day": fa_per_day(p, n), "added_latency_s": n - 1}
            for p in (0.02, 0.05) for n in (1, 2, 3, 4, 5)}
# smallest N giving < 1 false alarm per year at p = 0.02
p = 0.02
n = 1
while fa_per_day(p, n) * 365.25 >= 1.0:
    n += 1
R["rep"]["n_for_1_per_year_p0.02"] = n
R["rep"]["fa_per_year_at_that_n"] = fa_per_day(p, n) * 365.25
R["rep"]["solar_array_rep_30_latency_s"] = 29
month = 30.44
R["rep"]["prob81"] = {n: round(fa_per_day(0.05, n) * month, 3) for n in (3, 4, 5)}
R["prob85_total_s"] = sum([0, 30, 120, 1, 300, 1])
R["n_rep1_defs"] = sum(1 for d in s12 if int(d.get("repetition", 1) or 1) == 1)
R["n_delta_defs"] = sum(1 for d in s12 if d["check_type"] == 1)

(HERE / "ch08_autonomy.json").write_text(json.dumps(R, indent=2, default=str), encoding="utf-8")
print(json.dumps(R, indent=1, default=str)[:9000])
