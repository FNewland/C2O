#!/usr/bin/env python3
"""S6 Ch 14 WE14.2 -- fault-injection campaign on the EOSAT-1 simulator's OBC model.

The real SimulationEngine (sim/packages/smo-simulator) is driven headless with FDIR enabled.
A prepared state (application booted, OBC NOMINAL, 60 s settled) is saved with the
simulator's BreakpointManager and restored before every test case, so the cases are
independent and the run is reproducible (simulation.yaml seed). Each case injects one
catalogued failure through the FailureManager, as the instructor console does, and records
every telemetry parameter at 1 s for the window, plus the S5 events.

Recorded per case: time to first symptom, reboot (0x030A), cause (0x0316), software image
(0x0311), boot state (0x0A15), OBC mode (0x0300), uptime (0x0308), time reference (0x0A13),
EDAC counters (0x0319 seu_count, 0x031E mem_errors), bus status (0x030E/0x030F/0x0A11),
storage fill (0x0303). Expected responses come from manual 04 (sections 2.2, 3.1, 3.4, 3.6),
fdir.yaml (reboot_count > 4 -> emergency, can_bus_status < 1 -> emergency) and the O1 cards.
Output: analysis/results_ch14_campaign.json and traces for Figure 14.3.
"""
from __future__ import annotations

import json
import logging
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SIM = REPO / "sim"
for pkg in ("smo-common", "smo-simulator"):
    sys.path.insert(0, str(SIM / "packages" / pkg / "src"))
_SCR = Path(__file__).resolve().parent / "_scratch"; _SCR.mkdir(exist_ok=True)  # keep dumps inside the volume
os.environ.setdefault("SMO_DUMP_DIR", tempfile.mkdtemp(prefix="s6ch14_", dir=_SCR))
logging.disable(logging.WARNING)

from smo_simulator.engine import SimulationEngine          # noqa: E402
from smo_simulator.breakpoints import BreakpointManager    # noqa: E402

P = {"mode": 0x0300, "uptime": 0x0308, "obc_time": 0x0309, "reboot": 0x030A, "active_obc": 0x030C,
     "active_bus": 0x030E, "bus_a": 0x030F, "bus_b": 0x0310, "sw_image": 0x0311, "cause": 0x0316,
     "seu": 0x0319, "mem_err": 0x031E, "mmm_used": 0x0303, "can_ok": 0x0A11, "time_ref": 0x0A13,
     "boot_state": 0x0A15, "cpu": 0x0302, "obc_fine": 0x0A12}

eng = SimulationEngine(SIM / "configs" / "eosat1", speed=1.0)


def tc(svc, sub, *data):
    r = eng._dispatcher.dispatch(svc, sub, bytes(data), None)
    if r.error is not None:
        raise RuntimeError(f"TC {svc},{sub} {data} refused: {r.error}")
    return r


tc(8, 1, 55)                                  # OBC_BOOT_APP
for _ in range(60):
    eng._tick_once(1.0)
assert int(eng.params[P["sw_image"]]) == 1 and int(eng.params[P["mode"]]) == 0
BASE = BreakpointManager(eng).save("s6_ch14_nominal")


def restore():
    BreakpointManager(eng).load(json.loads(json.dumps(BASE, default=str)))
    eng._fdir_enabled = True
    for _ in range(3):
        eng._tick_once(1.0)


class Spy:
    def __init__(self):
        self.t = 0.0
        self.events = []
        self.orig = eng._emit_event

        def spy(ev, _o=self.orig):
            self.events.append((self.t, int(ev.get("event_id", 0)), str(ev.get("description", ""))[:60]))
            return _o(ev)
        eng._emit_event = spy

    def close(self):
        eng._emit_event = self.orig


def snap():
    d = {k: eng.params.get(v) for k, v in P.items()}
    return {k: (float(v) if v is not None else None) for k, v in d.items()}


def run_case(name, setup=None, inject=None, window=120, actions=None):
    restore()
    if setup:
        setup()
        for _ in range(5):
            eng._tick_once(1.0)
    spy = Spy()
    base = snap()
    if inject:
        sub, fail, kw = inject
        eng._failure_manager.inject(sub, fail, magnitude=1.0, onset="step", **kw)
    trace = [(0.0, base)]
    acts = dict(actions or {})
    for k in range(1, window + 1):
        if k in acts:
            acts[k]()
        eng._tick_once(1.0)
        spy.t = float(k)
        trace.append((float(k), snap()))
    spy.close()
    eng._failure_manager.clear_all()
    return {"name": name, "base": base, "trace": trace, "events": spy.events}


def first(trace, cond):
    return next((t for t, s in trace if cond(s)), None)


def summarise(c):
    tr = c["trace"]
    b = c["base"]
    out = {"name": c["name"]}
    out["t_bootloader"] = first(tr, lambda s: s["sw_image"] == 0)
    tb = out["t_bootloader"]
    out["t_application_back"] = (first([x for x in tr if tb is not None and x[0] > tb],
                                       lambda s: s["sw_image"] == 1 and s["boot_state"] == 2)
                                 if tb is not None else None)
    out["outage_s"] = (out["t_application_back"] - tb
                       if (tb is not None and out["t_application_back"] is not None) else None)
    f = tr[-1][1]
    out["reboots"] = f["reboot"] - b["reboot"]
    out["final"] = {k: f[k] for k in ("mode", "sw_image", "boot_state", "cause", "time_ref",
                                      "active_bus", "bus_a", "can_ok", "mem_err", "mmm_used", "reboot")}
    out["delta_mem_err"] = f["mem_err"] - b["mem_err"]
    out["delta_mmm_used"] = f["mmm_used"] - b["mmm_used"]
    out["events"] = sorted({(hex(e), d) for _, e, d in c["events"]})[:12]
    out["first_event_t"] = c["events"][0][0] if c["events"] else None
    out["modes_seen"] = sorted({s["mode"] for _, s in tr})
    out["min_uptime_after"] = min(s["uptime"] for _, s in tr[1:])
    return out


cases = {}
traces = {}

c = run_case("watchdog_reset (NOMINAL)", inject=("obdh", "watchdog_reset", {}), window=60)
cases["wd_nominal"] = summarise(c); traces["wd_nominal"] = c["trace"]

c = run_case("watchdog_reset (NOMINAL), ground OBC_BOOT_APP at t=30 s",
             inject=("obdh", "watchdog_reset", {}), window=60, actions={30: lambda: tc(8, 1, 55)})
cases["wd_nominal_boot_cmd"] = summarise(c)
cases["wd_nominal_boot_cmd"]["boot_cmd_to_application_s"] = (
    cases["wd_nominal_boot_cmd"]["t_application_back"] - 29 if cases["wd_nominal_boot_cmd"]["t_application_back"] else None)

c = run_case("watchdog_reset (SAFE)", setup=lambda: tc(8, 1, 50, 1),
             inject=("obdh", "watchdog_reset", {}), window=120)
cases["wd_safe"] = summarise(c)

c = run_case("obc_crash", inject=("obdh", "obc_crash", {}), window=60)
cases["obc_crash"] = summarise(c)

c = run_case("memory_errors x5", inject=("obdh", "memory_errors", {"count": 5}), window=60)
cases["mem_errors"] = summarise(c)

c = run_case("memory_corruption", inject=("obdh", "memory_corruption", {"count": 10}), window=60)
cases["mem_corruption"] = summarise(c)

c = run_case("memory_segment_fail seg 0", inject=("obdh", "memory_segment_fail", {"segment": 0}), window=60)
cases["seg_fail"] = summarise(c)

c = run_case("bus_failure A", inject=("obdh", "bus_failure", {"bus": "A"}), window=60)
cases["bus_a"] = summarise(c)

c = run_case("bus_failure A, then OBC_SELECT_BUS B at t=30 s",
             inject=("obdh", "bus_failure", {"bus": "A"}), window=90,
             actions={30: lambda: tc(8, 1, 54, 1)})
cases["bus_a_select_b"] = summarise(c)

c = run_case("cpu_spike 100 %", inject=("obdh", "cpu_spike", {"load": 100.0}), window=120)
cases["cpu_spike"] = summarise(c)
cases["cpu_spike"]["cpu_max"] = max(s["cpu"] for _, s in c["trace"])

# repeated crashes: one every 40 s, five in all
acts = {40 * k: (lambda: eng._failure_manager.inject("obdh", "obc_crash", magnitude=1.0, onset="step"))
        for k in range(1, 5)}
c = run_case("five obc_crash, 40 s apart", inject=("obdh", "obc_crash", {}), window=220, actions=acts)
s = summarise(c)
tr = c["trace"]
s["sw_image_after_each_crash"] = [next((x[1]["sw_image"] for x in tr if x[0] == t0 + 30), None)
                                  for t0 in (0, 40, 80, 120, 160)]
s["reboot_count_trace"] = [x[1]["reboot"] for x in tr if x[0] in (5, 45, 85, 125, 165, 215)]
s["t_app_after_crash_at_40"] = first([x for x in tr if x[0] > 40], lambda q: q["sw_image"] == 1)
s["auto_boot_delay_s"] = s["t_app_after_crash_at_40"] - 39 if s["t_app_after_crash_at_40"] else None
cases["five_crashes"] = s; traces["five_crashes"] = c["trace"]

# image corrupt, then a commanded reboot
c = run_case("boot_image_corrupt + OBC_REBOOT", inject=("obdh", "boot_image_corrupt", {}), window=60,
             actions={5: lambda: tc(8, 1, 52)})
cases["image_corrupt"] = summarise(c)

# clock drift: 500 ppm on a free-running clock (no GPS discipline in this state)
c = run_case("clock_drift 500 ppm", inject=("obdh", "clock_drift", {"ppm": 500.0}), window=3600)
t0, s0 = c["trace"][0]
t1, s1 = c["trace"][-1]
o0 = s0["obc_time"] + s0["obc_fine"] / 65536.0
o1 = s1["obc_time"] + s1["obc_fine"] / 65536.0
cases["clock_drift"] = {"name": c["name"], "time_ref": s1["time_ref"],
                        "obc_seconds_elapsed": o1 - o0, "sim_seconds": t1 - t0,
                        "rate_ppm_measured": ((o1 - o0) / (t1 - t0) - 1) * 1e6,
                        "offset_after_1h_s": (o1 - o0) - (t1 - t0),
                        "expected_offset_1h_s": 500e-6 * 3600}

R = {"cases": cases, "seed_note": "simulation.yaml seed; BreakpointManager restore per case"}
(HERE / "results_ch14_campaign.json").write_text(json.dumps(R, indent=1, default=str))
(HERE / "results_ch14_traces.json").write_text(json.dumps(
    {k: [(t, {kk: s[kk] for kk in ("sw_image", "boot_state", "mode", "uptime", "reboot", "time_ref")})
         for t, s in v] for k, v in traces.items()}, default=str))
for k, v in cases.items():
    print(k, json.dumps({a: b for a, b in v.items() if a not in ("events",)}, default=str))
    if "events" in v:
        print("   events:", v["events"][:6])
