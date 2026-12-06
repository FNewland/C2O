"""SIL test cases (schema ``c2o.fsw_sil.sil_test/1``): steps from the operations cards
and from the case file, run against the simulator with the external OBSW in the loop,
and, for S7 WE15.3, again against the simulator's own on-board model for comparison.

A step is one of

* a telecommand: ``tc: MNEMONIC`` + ``args`` (encoded from ``tc_catalog.yaml``), or
  ``raw_hex`` (a whole packet, e.g. a corrupted one); expectations: ``verification``
  (the S1 subtypes for its sequence count, in order; default ``[1, 3, 7]``),
  ``reports`` (``[service, subtype]`` pairs that must follow), ``events``,
  ``no_events``, ``verify`` (telemetry criteria);
* an instructor command to the simulator (``instructor: {type: ...}``);
* a wait (``wait_s``).

Card steps come from a card (``card`` + ``card_steps``): each ``**TC:**`` line becomes a
telecommand step and each ``**Verify:**`` line that converts (the T16 ``ait_kit``
criteria parser) becomes a telemetry check on the telecommand before it; the rest
are recorded as operator checks and not evaluated.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import _core as _c2o_core_path  # noqa: F401,E402  (puts c2o_core on the path)
from c2o_core.casefile import without_meta  # provenance keys context, seeded_from  # noqa: E402

from . import harness as H
from . import packets as P
from ._core import ait_kit
from .database import Database, as_int

SCHEMA = "c2o.fsw_sil.sil_test/1"
KEYS = {"schema", "title", "obsw", "mode", "sim", "card", "card_steps", "grammar", "steps",
        "compare_with_reference", "compare_exclude", "checks", "expected", "source", "note",
        "approx_tolerance", "_provenance"}


@dataclass
class Step:
    name: str
    tc: str | None = None
    args: dict = field(default_factory=dict)
    raw_hex: str | None = None
    instructor: dict | None = None
    wait_s: float = 0.0
    verification: list[int] | None = None
    reports: list[tuple[int, int]] = field(default_factory=list)
    events: list[int] = field(default_factory=list)
    no_events: list[int] = field(default_factory=list)
    verify: list[dict] = field(default_factory=list)
    actuated: list[str] = field(default_factory=list)
    operator: list[str] = field(default_factory=list)
    timeout_s: float = 10.0
    origin: str = "case"


def _verify_item(db: Database, v: dict) -> dict:
    return {"param_id": db.param_id(v["param"]), "param": str(v["param"]), "op": str(v.get("op", "==")),
            "value": float(v["value"]), "within_s": float(v.get("within_s", 10))}


def step_from_dict(d: dict, db: Database, i: int) -> Step:
    allowed = {"name", "tc", "args", "raw_hex", "instructor", "wait_s", "expect", "timeout_s"}
    unknown = set(d) - allowed
    if unknown:
        raise ValueError(f"step {i}: unknown keys {sorted(unknown)}")
    e = d.get("expect") or {}
    unknown = set(e) - {"verification", "reports", "events", "no_events", "verify", "actuated"}
    if unknown:
        raise ValueError(f"step {i}: unknown expect keys {sorted(unknown)}")
    st = Step(name=str(d.get("name", f"step {i}")), tc=d.get("tc"), args=dict(d.get("args") or {}),
              raw_hex=d.get("raw_hex"), instructor=d.get("instructor"), wait_s=float(d.get("wait_s", 0)),
              timeout_s=float(d.get("timeout_s", 10.0)))
    if st.tc:
        db.encode_args(st.tc, st.args)       # fail early on an unknown mnemonic or argument
    if "verification" in e:
        st.verification = [int(x) for x in e["verification"]]
    elif st.tc or st.raw_hex:
        st.verification = [1, 3, 7]
    st.reports = [tuple(int(x) for x in r) for r in e.get("reports", [])]
    st.events = [as_int(x) for x in e.get("events", [])]
    st.no_events = [as_int(x) for x in e.get("no_events", [])]
    st.verify = [_verify_item(db, v) for v in e.get("verify", [])]
    st.actuated = [str(x) for x in e.get("actuated", [])]
    for mn in st.actuated:
        db.command(mn)
    return st


def steps_from_card(card_ref: str, db: Database, only: list[str] | None = None,
                    grammar: str = "lenient", approx_tolerance: dict | None = None) -> list[Step]:
    """Telecommand steps with their telemetry checks from an operations card (needs T16 ait_kit)."""
    ak = ait_kit()
    if ak is None:
        raise RuntimeError("tools/ait_kit is needed to read operations cards")
    from c2o_ait_kit import card as akcard, criteria as akcrit
    from c2o_ait_kit.procedure import parse_tc
    path = Path(card_ref)
    if not path.is_file():
        path = db.root / "procedures" / card_ref
    card = akcard.load(path)
    out: list[Step] = []
    for cs in card.steps:
        if only and cs.id not in only:
            continue
        cur: Step | None = None
        for it in cs.items:
            if it.kind == "tc":
                tc = parse_tc(it.text)
                mn = tc.get("mnemonic")
                args = {k: v for k, v in (tc.get("args") or {}).items()}
                cur = Step(name=f"{card.id} step {cs.id}: {tc.get('span', mn)}", tc=mn, args=args,
                           verification=[1, 3, 7], origin=f"{card.id}:{cs.id}:{it.line}")
                try:
                    db.encode_args(mn, args)
                except (KeyError, ValueError) as e:
                    cur.operator.append(f"TC not encodable: {e}")
                    cur.tc = None
                    cur.verification = None
                out.append(cur)
            elif it.kind == "verify":
                v = akcrit.parse(it.text, grammar, approx_tolerance)
                target = cur if cur is not None else None
                if target is None:
                    target = Step(name=f"{card.id} step {cs.id}: check", origin=f"{card.id}:{cs.id}:{it.line}")
                    out.append(target)
                if v.convertible and v.parameter in db.params_by_name:
                    for c in v.checks:
                        target.verify.append({"param_id": db.param_id(c["parameter"]), "param": c["parameter"],
                                              "op": c["condition"], "value": float(c["value"]),
                                              "within_s": float(c["timeout_s"]), "approximate": v.approximate})
                else:
                    target.operator.append(it.text)
    return out


@dataclass
class SilCase:
    path: Path
    title: str
    obsw: Path | None
    mode: str
    sim: dict
    steps: list[Step]
    compare: bool
    compare_exclude: list[str]
    checks: dict
    expected: dict
    raw: dict


def load_case(path: str | Path, db: Database) -> SilCase:
    path = Path(path)
    d = without_meta(yaml.safe_load(path.read_text(encoding="utf-8")))
    if not isinstance(d, dict) or d.get("schema") != SCHEMA:
        raise ValueError(f"{path}: schema must be {SCHEMA}")
    unknown = set(d) - KEYS
    if unknown:
        raise ValueError(f"{path}: unknown keys {sorted(unknown)}")
    mode = str(d.get("mode", "proxy"))
    if mode not in ("proxy", "replace", "reference"):
        raise ValueError(f"{path}: mode must be proxy, replace or reference")
    steps: list[Step] = []
    if d.get("card"):
        steps += steps_from_card(d["card"], db, [str(s) for s in d.get("card_steps") or []] or None,
                                 str(d.get("grammar", "lenient")), d.get("approx_tolerance"))
    steps += [step_from_dict(s, db, i) for i, s in enumerate(d.get("steps") or [], 1)]
    obsw = (path.parent / d["obsw"]).resolve() if d.get("obsw") else None
    if mode != "reference" and obsw is None:
        raise ValueError(f"{path}: mode {mode} needs an obsw configuration")
    return SilCase(path, str(d.get("title", path.stem)), obsw, mode, dict(d.get("sim") or {}), steps,
                   bool(d.get("compare_with_reference", False)), list(d.get("compare_exclude") or []),
                   dict(d.get("checks") or {}), dict(d.get("expected") or {}), d)


# ---------------------------------------------------------------- running
DEFAULT_SETUP = [{"type": "set_phase", "phase": 6}, {"type": "override_passes", "enabled": True}]


def _wall(sim_s: float, speed: float) -> float:
    return sim_s / max(speed, 1e-6) + 3.0


def _actuations(obsw: H.ObswProcess | None, after_wall: float) -> list[dict]:
    """Actuator commands of the OBSW completed by the simulator (TM[1,7] seen by the OBSW)."""
    if obsw is None:
        return []
    log = obsw.log()
    done: dict[str, int] = {}
    refs: dict[str, str] = {}
    for x in log:
        if x.get("kind") == "actuate" and x.get("ref"):
            refs[x["ref"]] = x.get("label", "")
        if x.get("t", 0) < after_wall:
            continue
        if x.get("kind") == "internal" and (x.get("s1") or {}).get("subtype") in (7, 8, 2, 4):
            done[x["label"]] = x["s1"]["subtype"]          # proxy: the model's TM[1,x]
        msg = x.get("msg") or {}
        if x.get("kind") == "bus_msg" and msg.get("type") == "ack":
            done[refs.get(msg.get("ref"), str(msg.get("ref")))] = 7 if msg.get("ok") else 8   # replace: bus ack
    return [{"label": k, "final": v} for k, v in done.items()]


def run_steps(ground: H.Ground, sim: H.SimProcess, steps: list[Step], speed: float,
              obsw: H.ObswProcess | None = None) -> list[dict]:
    results = []
    for st in steps:
        r: dict[str, Any] = {"name": st.name, "origin": st.origin, "operator_checks": list(st.operator)}
        t0 = time.monotonic()
        t0_wall = time.time()
        if st.instructor:
            r["instructor"] = st.instructor
            try:
                sim.instructor(st.instructor)
            except Exception as e:  # noqa: BLE001
                r["instructor_error"] = str(e)
        seq = None
        if st.tc or st.raw_hex:
            if st.raw_hex:
                raw = bytes.fromhex(st.raw_hex)
                seq, t0 = ground.send(0, 0, raw=raw, label=st.name)
                seq = P.parse(raw).seq
            else:
                svc, sub, data = ground.db.encode_args(st.tc, st.args)
                seq, t0 = ground.send(svc, sub, data, label=st.name)
            r["tc"] = {"mnemonic": st.tc, "args": st.args, "seq": seq}
            s1 = ground.wait_s1(seq, t0, _wall(st.timeout_s, speed)) if st.verification is not None else []
            r["verification"] = [x[0] for x in s1]
            r["s1_latency_s"] = {f"1.{x[0]}": round(x[1] - t0, 4) for x in s1}
            r["failure"] = next((x[2] for x in s1 if x[0] in (2, 4, 8)), None)
            r["verification_ok"] = st.verification is None or r["verification"] == st.verification
        if st.wait_s:
            time.sleep(st.wait_s / max(speed, 1e-6))
        checks = []
        for v in st.verify:
            c = H.check_param(ground, v["param_id"], v["op"], v["value"], t0, _wall(v["within_s"], speed))
            c["param"] = v["param"]
            c["approximate"] = v.get("approximate", False)
            checks.append(c)
        r["verify"] = checks
        if st.reports:
            def rep_ok(_rx, want=st.reports):
                got = ground.reports(t0)
                return all(tuple(w) in got for w in want)
            ground.wait(rep_ok, _wall(st.timeout_s, speed))
            got = ground.reports(t0)
            r["reports"] = {f"{a},{b}": (a, b) in got for a, b in st.reports}
        if st.events:
            def ev_ok(_rx, want=st.events):
                ids = {e["event_id"] for e in ground.events(t0)}
                return all(w in ids for w in want)
            ground.wait(ev_ok, _wall(st.timeout_s, speed))
        if st.actuated:
            def act_ok(_rx, want=st.actuated, tw=t0_wall):
                acts = _actuations(obsw, tw)
                return all(any(a["label"].startswith(w) and a["final"] == 7 for a in acts) for w in want)
            ground.wait(act_ok, _wall(st.timeout_s, speed))
            acts = _actuations(obsw, t0_wall)
            r["actuations"] = acts
            r["actuated_ok"] = all(any(a["label"].startswith(w) and a["final"] == 7 for a in acts)
                                   for w in st.actuated)
        evs = ground.events(t0)
        ids = {e["event_id"] for e in evs}
        r["events_seen"] = sorted(ids)
        r["events_ok"] = all(e in ids for e in st.events)
        r["no_events_ok"] = not any(e in ids for e in st.no_events)
        r["passed"] = (r.get("verification_ok", True) and all(c["passed"] for c in checks)
                       and all((r.get("reports") or {}).values()) and r["events_ok"] and r["no_events_ok"]
                       and r.get("actuated_ok", True))
        results.append(r)
    return results


def run(case: SilCase, db: Database, mode: str | None = None, sim_root: str | Path | None = None,
        bus_port: int | None = None) -> dict:
    """Run a SIL case once. ``mode`` overrides the case (``reference`` runs the simulator alone)."""
    mode = mode or case.mode
    speed = float(case.sim.get("speed", 4.0))
    setup = case.sim.get("setup", DEFAULT_SETUP)
    warm = float(case.sim.get("warmup_s", 3.0))
    patched = None
    if mode == "replace":
        patched = bus_port or H.free_port()
    sim = H.SimProcess(root=sim_root, speed=speed, patched_bus_port=patched).start()
    obsw = None
    ground = None
    out: dict[str, Any] = {"title": case.title, "mode": mode, "speed": speed}
    try:
        for c in setup:
            sim.instructor(c)
        if mode == "proxy":
            obsw = H.ObswProcess(case.obsw, "proxy", sim_host=sim.host, speed=speed, eosat1_root=db.root).start()
            ground = H.Ground("127.0.0.1", obsw.ports["tc"], obsw.ports["tm"], db=db)
        elif mode == "replace":
            obsw = H.ObswProcess(case.obsw, "replace", sim_host=sim.host, speed=speed, bus_port=patched,
                                 eosat1_root=db.root).start()
            ground = H.Ground(sim.host, 8001, 8002, db=db)
        else:
            ground = H.Ground(sim.host, 8001, 8002, db=db)
        time.sleep(warm)
        out["steps"] = run_steps(ground, sim, case.steps, speed, obsw)
        out["sim"] = sim.provenance
        out["rx_packets"] = len(ground.rx)
    finally:
        if ground:
            ground.close()
        if obsw:
            obsw.stop()
            log = obsw.log()
            stop = next((x for x in reversed(log) if x.get("kind") == "stop"), {})
            out["obsw"] = {"stats": stop.get("stats"), "status": stop.get("status"),
                           "actuations": [x for x in log if x.get("kind") == "actuate"],
                           "internal_s1": [x for x in log if x.get("kind") == "internal"],
                           "log": str(obsw.log_path) if os.environ.get("C2O_FSW_SIL_KEEP") else "",
                           "packets_logged": sum(x.get("kind") in ("up", "down") for x in log)}
            H.cleanup(obsw.workdir)
        sim.stop()
    out["passed"] = all(s["passed"] for s in out.get("steps", []))
    return out


def compare(sil: dict, ref: dict, exclude: list[str] | None = None) -> dict:
    """WE15.3 comparison: per step, the S1 subtypes and the outcome of every checked
    parameter; fields named in ``exclude`` (e.g. a step name) are not compared."""
    exclude = set(exclude or [])
    rows = []
    for a, b in zip(sil.get("steps", []), ref.get("steps", [])):
        if a["name"] in exclude:
            continue
        diffs = []
        if a.get("verification") != b.get("verification"):
            diffs.append(f"S1 {a.get('verification')} vs {b.get('verification')}")
        for ca, cb in zip(a.get("verify", []), b.get("verify", [])):
            if ca["passed"] != cb["passed"]:
                diffs.append(f"{ca['param']} {ca['op']} {ca['value']}: {ca['passed']} vs {cb['passed']}")
        if a.get("events_ok") != b.get("events_ok"):
            diffs.append(f"expected events {a.get('events_ok')} vs {b.get('events_ok')}")
        rows.append({"step": a["name"], "same": not diffs, "differences": diffs})
    return {"rows": rows, "identical": all(r["same"] for r in rows), "n": len(rows)}
