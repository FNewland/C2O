#!/usr/bin/env python3
"""Course breakpoints: build and check the simulator start points of the course sessions.

Reads ``configs/eosat1/course_breakpoints.yaml`` (the manifest: ids, titles EN/FR, where each
breakpoint sits, what it must contain) and builds every breakpoint by flying the simulator
headless with its own engine and its own breakpoint save:

* the LEOP and commissioning cards, exactly as the acceptance fly-through flies them
  (``tests/test_acceptance/test_leop_commissioning_flythrough.py``: real ECSS packets through
  the TC path), but on REAL passes: no pass override, every telecommand waits for the next
  contact. At each hook the spacecraft is held until it is out of contact, coasted to
  ``lead_s`` before the next acquisition of signal (AOS) and saved;
* a commissioned spacecraft coasted to the next day, and the routine day the manifest
  describes (the night's images, the C1 downlink, the C2 image, the orbit-maintenance arc).

Where the breakpoints go: ``workspace/breakpoints/<id>.json`` (relative to sim/), the folder
the simulator reads at start-up and the instructor console and the timetable list. Restart
the simulator after a build (it reads that folder only when it starts).

    python tools/make_course_breakpoints.py              build every course breakpoint
    python tools/make_course_breakpoints.py --check      load each in a fresh simulator and
                                                         assert what the manifest claims
    python tools/make_course_breakpoints.py --ensure     build only if missing or stale
    python tools/make_course_breakpoints.py --report     contacts after each breakpoint
    python tools/make_course_breakpoints.py --only ID    build up to and including ID

Exit codes: 0 good; 1 a check failed; 2 the configuration changed since the build (rebuild).
Each file carries a ``course`` stamp (manifest and generator versions, the hash of the
state-relevant configuration and of the simulator code), so a simulator update that changes
the configuration underneath the breakpoints is caught by --check and --ensure.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

SIM = Path(__file__).resolve().parents[1]
for _pkg in ("smo-common", "smo-simulator", "smo-planner", "smo-mcs"):
    _src = SIM / "packages" / _pkg / "src"
    if _src.is_dir() and str(_src) not in sys.path:
        sys.path.insert(0, str(_src))
if str(SIM / "tools") not in sys.path:
    sys.path.insert(0, str(SIM / "tools"))

CONFIG_DIR = SIM / "configs" / "eosat1"
MANIFEST = CONFIG_DIR / "course_breakpoints.yaml"
LIBRARY = SIM / "workspace" / "breakpoints"
STAMP_NAME = "course_breakpoints.stamp.json"
GENERATOR_VERSION = 1
#: The routine day opens with the first contact of 25 deg or more this long after COM-013.
ROUTINE_DAY_AFTER_H = 24

#: Configuration folders that never change a spacecraft state (text, voice, translations,
#: scenario scripts that only run when an instructor starts them).
_HASH_SKIP_DIRS = {"manual", "i18n", "voice", "worksheets", "reports", "scenarios"}

logger = logging.getLogger("course_breakpoints")


class CheckFailed(AssertionError):
    pass


# ── manifest ───────────────────────────────────────────────────────────────────────

HOOK_KINDS = ("start", "commissioned", "routine_day_start", "routine_midday", "routine_afternoon")
OPS = ("==", "!=", ">=", "<=", "in")


def load_manifest(path: Path = MANIFEST) -> dict:
    import yaml
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    validate_manifest(doc)
    return doc


def hook_key(hook) -> str:
    if isinstance(hook, dict):
        return f"before_card:{hook['before_card']}"
    return str(hook)


def validate_manifest(doc: dict) -> None:
    """Raise ValueError on anything the generator could not build or check."""
    if not isinstance(doc, dict) or not isinstance(doc.get("breakpoints"), list):
        raise ValueError("manifest: a breakpoints list is required")
    if not isinstance(doc.get("manifest_version"), int):
        raise ValueError("manifest: manifest_version must be an integer")
    prefix = doc.get("prefix") or "crs-"
    seen, hooks = set(), set()
    import re
    for bp in doc["breakpoints"]:
        bid = bp.get("id", "")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", bid) or not bid.startswith(prefix):
            raise ValueError(f"manifest: bad id {bid!r} (lower case, digits, dashes, prefix {prefix})")
        if bid in seen:
            raise ValueError(f"manifest: duplicate id {bid}")
        seen.add(bid)
        hook = bp.get("hook")
        if isinstance(hook, dict):
            if set(hook) != {"before_card"} or not re.fullmatch(r"(LEOP|COM)-\d{3}", str(hook["before_card"])):
                raise ValueError(f"{bid}: hook before_card must name a LEOP or COM card")
        elif hook not in HOOK_KINDS:
            raise ValueError(f"{bid}: unknown hook {hook!r}")
        if hook_key(hook) in hooks:
            raise ValueError(f"{bid}: two breakpoints on one hook")
        hooks.add(hook_key(hook))
        for k in ("sunlit_s", "min_el"):
            if k in bp and not (isinstance(bp[k], (int, float)) and 0 <= bp[k] <= 3600):
                raise ValueError(f"{bid}: {k} must be a number 0..3600")
        lead = bp.get("lead_s")
        if not isinstance(lead, (int, float)) or not 30 <= lead <= 1800:
            raise ValueError(f"{bid}: lead_s must be 30..1800 s")
        for k in ("title", "description"):
            t = bp.get(k) or {}
            if not (isinstance(t, dict) and str(t.get("en", "")).strip() and str(t.get("fr", "")).strip()):
                raise ValueError(f"{bid}: {k} needs en and fr")
        chk = bp.get("check") or {}
        if "phase" not in chk or "next_aos_s" not in chk:
            raise ValueError(f"{bid}: check needs phase and next_aos_s")
        lo, hi = chk["next_aos_s"]
        if not lo <= lead <= hi:
            raise ValueError(f"{bid}: lead_s {lead} outside its own next_aos_s check [{lo}, {hi}]")
        for group in ("params", "mcs"):
            for name, cond in (chk.get(group) or {}).items():
                if not (isinstance(cond, list) and len(cond) == 2 and cond[0] in OPS):
                    raise ValueError(f"{bid}: {group}.{name} must be [op, value], op in {OPS}")


# ── stamps ─────────────────────────────────────────────────────────────────────────

def _tree_hash(files: list[Path], root: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(files, key=lambda p: p.relative_to(root).as_posix()):
        h.update(f.relative_to(root).as_posix().encode())
        h.update(b"\0")
        h.update(hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()[:16]


def config_hash(config_dir: Path = CONFIG_DIR) -> str:
    """Hash of every configuration file that can change a spacecraft state: the YAML of the
    configuration minus text-only folders and minus this manifest's prose (its recipe fields,
    which do change the breakpoints, are hashed in)."""
    files = [p for p in config_dir.rglob("*.yaml")
             if not (set(p.relative_to(config_dir).parts[:-1]) & _HASH_SKIP_DIRS)
             and p.name != MANIFEST.name]
    h = _tree_hash(files, config_dir)
    man = config_dir / MANIFEST.name
    if man.exists():
        import yaml
        doc = yaml.safe_load(man.read_text(encoding="utf-8")) or {}
        recipe = [{k: bp.get(k) for k in ("id", "hook", "lead_s", "sunlit_s", "min_el")}
                  for bp in doc.get("breakpoints") or []]
        h = hashlib.sha256((h + json.dumps(recipe, sort_keys=True)).encode()).hexdigest()[:16]
    return h


def code_hash() -> str:
    files = []
    for pkg in ("smo-common", "smo-simulator"):
        files += list((SIM / "packages" / pkg / "src").rglob("*.py"))
    files += [Path(__file__).resolve(),
              SIM / "tests" / "test_acceptance" / "test_leop_commissioning_flythrough.py"]
    return _tree_hash([f for f in files if f.exists() and "__pycache__" not in f.parts], SIM)


def stamp(manifest: dict) -> dict:
    return {"manifest_version": manifest["manifest_version"], "generator_version": GENERATOR_VERSION,
            "config": manifest.get("config", "eosat1"), "config_hash": config_hash(),
            "code_hash": code_hash()}


# ── engine helpers ───────────────────────────────────────────────────────────────

def _quiet_env() -> None:
    for var, prefix in (("SMO_DUMP_DIR", "crs-dumps-"), ("SMO_AUTO_SNAPSHOT_DIR", "crs-auto-"),
                        ("SMO_OPS_DIR", "crs-ops-")):
        os.environ.setdefault(var, tempfile.mkdtemp(prefix=prefix))
    logging.getLogger("smo_simulator").setLevel(logging.ERROR)
    logging.getLogger("smo_common").setLevel(logging.ERROR)


def param_ids() -> dict[str, int]:
    import yaml
    doc = yaml.safe_load((CONFIG_DIR / "telemetry" / "parameters.yaml").read_text(encoding="utf-8"))
    return {p["name"]: int(p["id"]) for p in doc["parameters"]}


def contacts(eng, hours: float = 8.0, step_s: float = 10.0) -> list[dict]:
    """Contact windows from the engine's own propagator and station list, overlapping
    station windows merged into one contact (the engine treats the spacecraft as in contact
    while ANY station sees it). Each: aos, los (datetimes), stations, max_el."""
    wins = eng.orbit.contact_windows(duration_s=hours * 3600.0, step_s=step_s)
    out: list[dict] = []
    for w in sorted(wins, key=lambda w: w["aos"]):
        aos, los = datetime.fromisoformat(w["aos"]), datetime.fromisoformat(w["los"])
        if out and aos <= out[-1]["los"]:
            c = out[-1]
            c["los"] = max(c["los"], los)
            if w["gs_name"] not in c["stations"]:
                c["stations"].append(w["gs_name"])
            c["max_el"] = max(c["max_el"], float(w["max_elevation_deg"]))
        else:
            out.append({"aos": aos, "los": los, "stations": [w["gs_name"]],
                        "max_el": float(w["max_elevation_deg"])})
    return out


def sunlit_for(eng, start: datetime, span_s: float) -> bool:
    """Is the spacecraft out of umbra from ``start`` for ``span_s``? (The propagator's own
    shadow model, evaluated without moving it.)"""
    t = 0.0
    while t <= span_s:
        if eng.orbit._umbra_at(start + timedelta(seconds=t)):
            return False
        t += 30.0
    return True


def next_contact(eng, *, min_el: float = 0.0, not_before: datetime | None = None,
                 sunlit_s: float = 0.0, pre_sunlit_s: float = 900.0) -> dict:
    t0 = not_before or eng._sim_time
    for c in contacts(eng, hours=30.0):
        # sunlit_s also asks for 15 minutes of sunlight BEFORE the AOS: after an eclipse exit
        # the coarse Sun pointing takes about that long to bring the arrays back on the Sun.
        if c["aos"] > t0 and c["max_el"] >= min_el and (
                not sunlit_s or sunlit_for(eng, c["aos"] - timedelta(seconds=pre_sunlit_s),
                                           sunlit_s + pre_sunlit_s)):
            return c
    raise RuntimeError("no contact in the next 30 h: check orbit.yaml")


def eclipse_at(eng, when: datetime) -> bool | None:
    """Is the spacecraft in umbra at ``when``? (The propagator's own shadow model.)"""
    try:
        from smo_common.orbit.propagator import OrbitPropagator  # noqa: F401
        prop = eng.orbit
        here = prop.utc
        st = prop.propagate_to(when)
        prop.propagate_to(here)
        return bool(getattr(st, "in_eclipse", False))
    except Exception:   # noqa: BLE001 -- informative only
        return None


#: Card verifies that hold on the fly-through's compressed timeline (the whole of LEOP and
#: commissioning inside 75 minutes under the pass override) and not on a real-pass timeline.
#: The build logs each one it meets instead of stopping; they are listed for the owner.
TIMELINE_TOLERATED = {
    "FPA at ambient": "COM-009 expects an uncooled detector at -5..+7 C (precondition +5..+25 C); "
                      "about 8 h after separation the unpowered detector reads about -15 C",
}
TOLERATED_SEEN: list[str] = []


class CourseFlight:
    """The acceptance fly-through's harness, on real passes.

    ``send`` waits for the uplink of the next contact (plus 10 s for the lock) before it
    dispatches, so every card step happens in a real pass; ``coast_to`` runs the engine in
    10 s ticks (sub-stepped at 1 s inside the engine) up to a time."""

    def __init__(self, eng, flight_cls):
        self.inner = flight_cls(eng)
        self.eng = eng
        inner_send = self.inner.send

        def send(*a, **kw):
            self.wait_for_uplink()
            return inner_send(*a, **kw)

        self.inner.send = send
        inner_verify = self.inner.verify

        def verify(pid, ok, what):
            if what in TIMELINE_TOLERATED:
                v = eng.params.get(pid)
                if v is None or not ok(v):
                    TOLERATED_SEEN.append(f"{what}: 0x{pid:04X} = {v!r} ({TIMELINE_TOLERATED[what]})")
                    return
            return inner_verify(pid, ok, what)

        self.inner.verify = verify

    def wait_for_uplink(self) -> None:
        if self.eng.uplink_active:
            return
        n = 0
        while not self.eng.uplink_active and n < 30 * 3600:
            self.inner.run(5)
            n += 5
        self.inner.run(10)

    def coast_to(self, when: datetime) -> None:
        eng = self.eng
        while (when - eng._sim_time).total_seconds() >= 20:
            eng._tick_once(10.0)
            self.inner.t += 10.0
            if eng.tm_queue.qsize() > 1000:
                self.inner.drain()
        while eng._sim_time < when:
            eng._tick_once(1.0)
            self.inner.t += 1.0
        self.inner.drain()

    def hold_for_pass(self, lead_s: float, *, min_el: float = 0.0, sunlit_s: float = 0.0) -> dict:
        """Wait out the current contact, then coast to ``lead_s`` before the next AOS."""
        eng = self.eng
        if eng._in_contact:
            cur = next((c for c in contacts(eng, hours=1.0) if c["aos"] <= eng._sim_time + timedelta(seconds=30)), None)
            los = cur["los"] if cur else eng._sim_time + timedelta(seconds=900)
            self.coast_to(los + timedelta(seconds=30))
        c = next_contact(eng, min_el=min_el, sunlit_s=sunlit_s,
                         not_before=eng._sim_time + timedelta(seconds=lead_s))
        self.coast_to(c["aos"] - timedelta(seconds=lead_s))
        return c


def save_state(eng, bp: dict, st: dict, out: Path) -> Path:
    from smo_simulator.breakpoints import BreakpointManager
    state = BreakpointManager(eng).save(name=bp["id"])
    for k in ("saved_at", "wall_time", "created", "timestamp"):
        state.pop(k, None)
    state["name"] = bp["id"]
    state["description"] = f"{bp['title']['en']} / {bp['title']['fr']}"
    state["library"] = True
    state["course"] = dict(st, id=bp["id"], title=bp["title"], weeks=bp.get("weeks", []))
    out.mkdir(parents=True, exist_ok=True)
    f = out / f"{bp['id']}.json"
    f.write_text(json.dumps(state, sort_keys=True, separators=(",", ":"), default=str), encoding="utf-8")
    return f


# ── the routine day ──────────────────────────────────────────────────────────────

def _planner_sequence(name: str) -> list[dict]:
    import yaml
    from smo_planner.activity_scheduler import ActivityScheduler
    types = yaml.safe_load((CONFIG_DIR / "planning" / "activity_types.yaml").read_text(encoding="utf-8"))["activity_types"]
    sched = ActivityScheduler(types)
    act = sched.add_activity(name, "2026-08-21T00:00:00+00:00")
    return sched.get_command_sequence(act["id"]), act


def fly_sequence(cf: CourseFlight, seq: list[dict]) -> list[str]:
    """Fly a planner command sequence (the planner's own expansion, encoded by the MCS's
    ProcedureRunner), as tests/test_planner/test_fly_a_plan.py does. Returns refusals."""
    import struct
    from smo_common.protocol.ecss_packet import build_tc_packet
    from smo_mcs.procedure_runner import ProcedureRunner
    pid = param_ids()
    f = cf.inner
    refusals = []
    for step in seq:
        if "wait_s" in step:
            f.run(float(step["wait_s"]))
            continue
        if "wait_for" in step:
            w = step["wait_for"]
            deadline = f.t + float(w.get("timeout_s", 30))
            while f.t < deadline:
                f.run(1)
                cur = cf.eng.params.get(pid.get(w["parameter"], -1))
                if cur is not None and ProcedureRunner._compare(float(cur), str(w.get("operator", "==")), float(w["value"])):
                    break
            continue
        data_hex = ProcedureRunner._build_data_hex(step)
        f.drain()
        cf.eng._dispatch_tc(build_tc_packet(apid=100, service=int(step["service"]), subtype=int(step["subtype"]),
                                            data=bytes.fromhex(data_hex) if data_hex else b"",
                                            seq_count=f._seq & 0x3FFF))
        f._seq += 1
        for r in f.drain():
            if r.secondary.service == 1 and r.secondary.subtype in (2, 4, 6, 8):
                code = struct.unpack(">H", r.data_field[4:6])[0] if len(r.data_field) >= 6 else 0
                refusals.append(f"{step.get('description', step['service'])}: S1.{r.secondary.subtype} 0x{code:04X}")
    f.run(3)
    return refusals


class _Override:
    """The pass override for a stretch of the generator's own history (the night's
    time-tagged imaging, the out-of-contact arc): it stands in for the on-board schedule
    that would carry those commands. Never left on in a saved breakpoint."""

    def __init__(self, eng):
        self.eng = eng

    def __enter__(self):
        self.eng._override_passes = True
        self.eng.params[0x05FF] = 1

    def __exit__(self, *exc):
        self.eng._override_passes = False
        self.eng.params[0x05FF] = 0


def pass_startup(cf: CourseFlight) -> None:
    """The opening of NOM-001: wait for the uplink, then a connection test (S17.1). Between
    passes the auto-TX hold lapses and the ttc_tx line is cold; TT&C commands are refused by
    the power gate until an accepted command re-arms the hold, and their S1.2 cannot reach
    the ground while the transmitter is off."""
    cf.wait_for_uplink()
    cf.inner.send(17, 1, label="CONNECTION_TEST")
    cf.inner.run(3)


def fly_imaging(cf: CourseFlight, imaging: list[dict], tries: int = 3) -> list[str]:
    """The planner's imaging_pass; a capture refused on the pointing or rate-stability gate
    (S1.8 0x0022 / 0x0023, the spacecraft still settling) is retried after a minute, as an
    operator would. Returns the refusals of the last attempt."""
    pid = param_ids()
    before = int(cf.eng.params.get(pid["payload.image_count"], 0))
    bad: list[str] = []
    for _ in range(tries):
        bad = fly_sequence(cf, imaging)
        if int(cf.eng.params.get(pid["payload.image_count"], 0)) > before:
            return []
        if not any("0x0022" in b or "0x0023" in b for b in bad):
            return bad
        cf.inner.run(60)
    return bad


def _sunlit_for(eng, need_s: float) -> bool:
    nxt = eng.orbit.next_eclipse_transition()
    return (not nxt.get("in_eclipse")) and float(nxt.get("time_to_eclipse_entry_s") or 0.0) >= need_s


def _coast_to_sunlight(cf: CourseFlight, need_s: float) -> None:
    for _ in range(40):
        nxt = cf.eng.orbit.next_eclipse_transition()
        if not nxt.get("in_eclipse") and float(nxt.get("time_to_eclipse_entry_s") or 0.0) >= need_s:
            return
        step = float(nxt.get("time_to_eclipse_exit_s") or 0.0) + 30.0 if nxt.get("in_eclipse") \
            else float(nxt.get("time_to_eclipse_entry_s") or 0.0) + 60.0
        cf.coast_to(cf.eng._sim_time + timedelta(seconds=max(step, 60.0)))
    raise RuntimeError("no sunlit arc long enough")


def routine_day(cf: CourseFlight, save, wanted: set[str], log) -> None:
    """From the commissioned state: the night (two time-tagged images), the routine day."""
    eng = cf.eng
    pid = param_ids()
    # The night: coast to the next day, taking two images on the way as the on-board
    # schedule would (each at the start of a sunlit arc, about two orbits apart).
    day0 = eng._sim_time
    imaging, _ = _planner_sequence("imaging_pass")
    for k in range(2):
        cf.coast_to(day0 + timedelta(hours=9 + 3 * k))
        _coast_to_sunlight(cf, 900)
        with _Override(eng):
            bad = fly_imaging(cf, imaging)
        log(f"    night image {k + 1} at {eng._sim_time:%d %H:%M}Z"
            f" (images on board: {int(eng.params.get(pid['payload.image_count'], 0))})"
            + (f" refusals: {bad}" if bad else ""))
    # Day start: the first contact of good elevation (dump-capable) at least 24 h after the
    # commissioning closure. (18 h put C1 at 03:42Z, where the gaps between contacts are
    # 77 minutes; a day later the contacts come every 35 to 40 minutes.)
    cf.coast_to(day0 + timedelta(hours=ROUTINE_DAY_AFTER_H))
    c1 = cf.hold_for_pass(600, min_el=25.0)
    log(f"    C1 {c1['aos']:%d %H:%M:%S}Z max {c1['max_el']:.0f} deg {'/'.join(c1['stations'])}")
    save("routine_day_start")
    if not wanted & {"routine_midday", "routine_afternoon"}:
        return
    # C1: the downlink of the oldest product (planner data_dump), in the real contact.
    cf.coast_to(c1["aos"] + timedelta(seconds=40))
    pass_startup(cf)
    dump, _ = _planner_sequence("data_dump")
    peak = [0]
    real_run = cf.inner.run

    def sampling_run(seconds):
        for _ in range(int(seconds)):
            real_run(1)
            peak[0] = max(peak[0], int(eng.params.get(pid["ttc.tm_tier"], 0)))

    cf.inner.run = sampling_run
    try:
        bad = fly_sequence(cf, dump)
    finally:
        cf.inner.run = real_run
    if peak[0] < 2:
        raise RuntimeError(f"C1 downlink never reached the HIGH tier (refusals: {bad})")
    log(f"    C1 downlink flown at HIGH{' refusals: ' + str(bad) if bad else ''}")
    # C2: the imaging session, its preparation started before AOS as the plan's time tags do.
    c2 = next_contact(eng, not_before=eng._sim_time + timedelta(seconds=120), sunlit_s=900, pre_sunlit_s=0)
    lead_img = 587.0
    cf.coast_to(c2["aos"] - timedelta(seconds=lead_img - 120))
    with _Override(eng):
        bad = fly_imaging(cf, imaging)
    log(f"    C2 {c2['aos']:%H:%M:%S}Z image flown (on board {int(eng.params.get(pid['payload.image_count'], 0))})"
        + (f" refusals: {bad}" if bad else ""))
    c3 = cf.hold_for_pass(600)
    log(f"    C3 {c3['aos']:%H:%M:%S}Z max {c3['max_el']:.0f} deg")
    save("routine_midday")
    if "routine_afternoon" not in wanted:
        return
    # C3 onwards: the orbit-maintenance arc (planner orbit_manoeuvre), started at C3 AOS and
    # finished out of contact from the time tags; the burn itself needs sunlight.
    burn, act = _planner_sequence("orbit_manoeuvre")
    need = float(act["timing"]["daylight_required_at_offset_s"]) + 120.0
    cf.coast_to(c3["aos"] + timedelta(seconds=30))
    if not _sunlit_for(eng, need):
        _coast_to_sunlight(cf, need)
    t_start = eng._sim_time
    with _Override(eng):
        bad = fly_sequence(cf, burn)
    log(f"    arc started {t_start:%H:%M:%S}Z, burn_status {int(eng.params.get(pid['prop.burn_status'], -1))},"
        f" dv {float(eng.params.get(pid['prop.burn_dv_achieved'], 0.0)):.3f} m/s" + (f" refusals: {bad}" if bad else ""))
    c4 = cf.hold_for_pass(600, min_el=10.0)
    log(f"    C4 {c4['aos']:%H:%M:%S}Z max {c4['max_el']:.0f} deg")
    save("routine_afternoon")


# ── build ──────────────────────────────────────────────────────────────────────────

def build(out: Path, manifest: dict, only: str | None = None, log=print,
          routine_only: bool = False) -> list[Path]:
    _quiet_env()
    import inspect
    from card_breakpoints import _card_id, _flythrough
    from smo_simulator.engine import SimulationEngine

    by_hook = {hook_key(bp["hook"]): bp for bp in manifest["breakpoints"]}
    order = [hook_key(bp["hook"]) for bp in manifest["breakpoints"]]
    if only:
        ids = [bp["id"] for bp in manifest["breakpoints"]]
        if only not in ids:
            raise SystemExit(f"unknown breakpoint {only}")
        order = order[: ids.index(only) + 1]
    wanted = set(order)
    st = stamp(manifest)
    written: list[Path] = []

    mod = _flythrough()
    eng = SimulationEngine(CONFIG_DIR, speed=1.0)
    eng._override_passes = False
    eng.params[0x05FF] = 0
    cf = CourseFlight(eng, mod.Flight)

    def save(key: str) -> None:
        bp = by_hook.get(key)
        if bp is None or key not in wanted:
            return
        assert not eng._override_passes, "a course breakpoint must never carry the pass override"
        f = save_state(eng, bp, st, out)
        written.append(f)
        c = next_contact(eng)
        log(f"  saved {bp['id']:28s} {eng._sim_time:%Y-%m-%d %H:%M:%S}Z  AOS in "
            f"{(c['aos'] - eng._sim_time).total_seconds():5.0f} s ({'/'.join(c['stations'])}, max {c['max_el']:.0f} deg)")
        wanted.discard(key)

    def hold_and_save(key: str) -> None:
        if key in wanted:
            bp = by_hook[key]
            cf.hold_for_pass(float(bp["lead_s"]), min_el=float(bp.get("min_el", 0.0)),
                             sunlit_s=float(bp.get("sunlit_s", 0.0)))
            save(key)

    if routine_only:
        # Continue from the stored commissioned state (same build stamp required).
        from smo_simulator.breakpoints import BreakpointManager
        com = by_hook["commissioned"]
        f = out / f"{com['id']}.json"
        state = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        if (state.get("course") or {}).get("config_hash") != st["config_hash"]:
            raise SystemExit(f"--routine-only needs a current {com['id']} in {out}: run a full build")
        BreakpointManager(eng).load(state=state)
        wanted &= {"routine_day_start", "routine_midday", "routine_afternoon"}
        routine_day(cf, save, set(wanted), log)
        return written
    # Cold boot at the TLE epoch, in the boot loader, out of contact.
    hold_and_save("start")
    cls = mod.TestLeopCommissioningFlyThrough
    methods = [(n, f) for n, f in inspect.getmembers(cls, inspect.isfunction) if n.startswith("test_")]
    methods.sort(key=lambda nf: inspect.getsourcelines(nf[1])[1])
    inst = cls()
    aocs = eng.subsystems["aocs"]
    for name, fn in methods:
        if not wanted:
            return written
        card = _card_id(name)
        key = f"before_card:{card}"
        if key in wanted:
            # Let a wheel-controlled attitude settle first (card_breakpoints.py does the same).
            for _ in range(900):
                if aocs._state.mode not in (4, 5, 9) or aocs.get_telemetry().get(0x0217, 0.0) < 0.2:
                    break
                cf.inner.run(1)
            hold_and_save(key)
        # A card starts in a pass: steps that read the clock before their command (LEOP-006's
        # SET_TIME value) must not be computed and then held for the next AOS.
        cf.wait_for_uplink()
        log(f"    {card} at {eng._sim_time:%d %H:%M:%S}Z")
        fn(inst, cf.inner)
    if not wanted:
        return written
    cf.inner.run(60)
    hold_and_save("commissioned")
    if wanted & {"routine_day_start", "routine_midday", "routine_afternoon"}:
        routine_day(cf, save, set(wanted), log)
    for t in TOLERATED_SEEN:
        log(f"  note: card verify not met on the real-pass timeline: {t}")
    missing = [by_hook[k]["id"] for k in wanted if k in by_hook]
    if missing:
        raise RuntimeError(f"hooks never reached: {missing}")
    return written


def write_stamp(out: Path, manifest: dict, names: list[str]) -> None:
    (out / STAMP_NAME).write_text(json.dumps(dict(stamp(manifest), breakpoints=sorted(names)), indent=2),
                                  encoding="utf-8")


# ── check ──────────────────────────────────────────────────────────────────────────

def _cmp(v, op: str, want) -> bool:
    if v is None:
        return False
    if op == "in":
        return any(abs(float(v) - float(w)) < 1e-6 for w in want)
    v, want = float(v), float(want)
    return {"==": abs(v - want) < 1e-6, "!=": abs(v - want) >= 1e-6,
            ">=": v >= want, "<=": v <= want}[op]


def check_state(eng, bp: dict, pid: dict[str, int]) -> list[str]:
    """What the manifest claims, against a loaded engine. Returns the failures."""
    chk = bp.get("check") or {}
    bad = []
    if eng._spacecraft_phase != chk["phase"]:
        bad.append(f"phase {eng._spacecraft_phase} (claimed {chk['phase']})")
    if "sc_mode" in chk and int(eng.sc_mode) != int(chk["sc_mode"]):
        bad.append(f"sc_mode {eng.sc_mode} (claimed {chk['sc_mode']})")
    if "override" in chk and bool(eng._override_passes) != bool(chk["override"]):
        bad.append(f"pass override {eng._override_passes}")
    if "in_contact" in chk and bool(eng._in_contact) != bool(chk["in_contact"]):
        bad.append(f"in contact {eng._in_contact}")
    if "failures" in chk:
        fm = eng._failure_manager
        n = len(fm.active_failures()) if hasattr(fm, "active_failures") else len(getattr(fm, "_active", {}) or {})
        if n != int(chk["failures"]):
            bad.append(f"{n} active failures (claimed {chk['failures']})")
    lo, hi = chk["next_aos_s"]
    c = next_contact(eng)
    dt = (c["aos"] - eng._sim_time).total_seconds()
    if not lo <= dt <= hi:
        bad.append(f"next AOS in {dt:.0f} s (claimed {lo}..{hi})")
    for name, (op, want) in (chk.get("params") or {}).items():
        v = eng.params.get(pid[name])
        if not _cmp(v, op, want):
            bad.append(f"{name} = {v!r} (claimed {op} {want})")
    return bad


def check_mcs(eng, bp: dict, pid: dict[str, int]) -> tuple[list[str], dict]:
    """Run the loaded spacecraft to its next AOS, send the first command of the pass (the
    connection test LEOP-001 and NOM-001 open with) and an HK request per SID, and decode the
    downlink with mission control's own TM processor (smo_mcs.tm_processor.TMProcessor, built
    as the MCS server builds it). Returns the failures and what MCS shows."""
    import struct
    from smo_common.config.loader import load_hk_structures, load_limits
    from smo_common.protocol.ecss_packet import build_tc_packet
    from smo_mcs.tm_processor import TMProcessor
    hk = {h.sid: [(p.param_id, p.pack_format, p.scale) for p in h.parameters] for h in load_hk_structures(CONFIG_DIR)}
    tmp = TMProcessor(hk_structures=hk, limits=load_limits(CONFIG_DIR))
    c = next_contact(eng)
    seq = [0]

    def tick(n):
        for _ in range(int(n)):
            eng._tick_once(1.0)
            while not eng.tm_queue.empty():
                tmp.process_packet(eng.tm_queue.get_nowait())

    def tc(svc, sub, data=b""):
        eng._dispatch_tc(build_tc_packet(apid=100, service=svc, subtype=sub, data=data, seq_count=seq[0]))
        seq[0] += 1
        tick(2)

    while eng._sim_time < c["aos"] + timedelta(seconds=45):
        tick(5)
    tc(17, 1)
    for sid in sorted(hk):
        tc(3, 27, struct.pack(">H", sid))
    tick(20)
    shown = {}
    bad = []
    for name, (op, want) in ((bp.get("check") or {}).get("mcs") or {}).items():
        v = tmp.get_param(pid[name])
        shown[name] = v
        if not _cmp(v, op, want):
            bad.append(f"mission control shows {name} = {v!r} at AOS+1 min (claimed {op} {want})")
    statuses = tmp.limit_statuses()
    shown["_limit_alarms"] = sorted(n for n, i in pid.items() if str(statuses.get(i, "")).startswith("red"))
    return bad, shown


def run_check(out: Path, manifest: dict, log=print) -> int:
    _quiet_env()
    st = stamp(manifest)
    stamp_file = out / STAMP_NAME
    if not stamp_file.exists():
        log(f"FAIL: no {STAMP_NAME} in {out}: build first (python tools/make_course_breakpoints.py)")
        return 1
    built = json.loads(stamp_file.read_text(encoding="utf-8"))
    if built.get("config_hash") != st["config_hash"] or built.get("manifest_version") != st["manifest_version"]:
        log("FAIL: THE CONFIGURATION CHANGED SINCE THE COURSE BREAKPOINTS WERE BUILT "
            f"(config {built.get('config_hash')} -> {st['config_hash']}, manifest v{built.get('manifest_version')} -> "
            f"v{st['manifest_version']}). Rebuild: python tools/make_course_breakpoints.py")
        return 2
    if built.get("code_hash") != st["code_hash"]:
        log(f"warning: the simulator code changed since the build ({built.get('code_hash')} -> {st['code_hash']});"
            " the state checks below decide whether the breakpoints still hold")
    from smo_simulator.engine import SimulationEngine
    pid = param_ids()
    failures = 0
    cwd = os.getcwd()
    run_dir = tempfile.mkdtemp(prefix="crs-check-")
    try:
        # The simulator reads workspace/breakpoints relative to its working directory: start
        # each fresh engine in a folder whose workspace/breakpoints IS `out`, so it lists the
        # files exactly as the server's simulator does, then load by name.
        (Path(run_dir) / "workspace").mkdir()
        (Path(run_dir) / "workspace" / "breakpoints").symlink_to(out, target_is_directory=True)
        os.chdir(run_dir)
        for bp in manifest["breakpoints"]:
            f = out / f"{bp['id']}.json"
            if not f.exists():
                log(f"FAIL {bp['id']}: missing")
                failures += 1
                continue
            stored = json.loads(f.read_text(encoding="utf-8")).get("course") or {}
            if stored.get("config_hash") != st["config_hash"]:
                log(f"FAIL {bp['id']}: built for configuration {stored.get('config_hash')}, now {st['config_hash']}")
                failures += 1
                continue
            eng = SimulationEngine(CONFIG_DIR, speed=1.0)
            if bp["id"] not in eng._breakpoints:
                log(f"FAIL {bp['id']}: the simulator does not list it after start-up")
                failures += 1
                continue
            outcome: dict = {}
            eng._handle_instructor_cmd({"type": "load_breakpoint", "name": bp["id"], "_outcome": outcome})
            if not outcome.get("ok"):
                log(f"FAIL {bp['id']}: load refused ({outcome.get('reason')})")
                failures += 1
                continue
            bad = check_state(eng, bp, pid)
            eng._tick_once(1.0)
            if not bad:
                mbad, shown = check_mcs(eng, bp, pid)
                bad += mbad
            else:
                shown = {}
            if bad:
                failures += 1
                log(f"FAIL {bp['id']}:\n    " + "\n    ".join(bad))
            else:
                al = shown.pop("_limit_alarms", [])
                log(f"ok   {bp['id']:28s} MCS at AOS: " + ", ".join(f"{k}={v:g}" for k, v in shown.items() if v is not None)
                    + (f"; ground limit alarms: {', '.join(al)}" if al else ""))
    finally:
        os.chdir(cwd)
    log(f"{len(manifest['breakpoints']) - failures} of {len(manifest['breakpoints'])} course breakpoints hold")
    return 1 if failures else 0


def is_current(out: Path, manifest: dict) -> bool:
    f = out / STAMP_NAME
    if not f.exists():
        return False
    built = json.loads(f.read_text(encoding="utf-8"))
    st = stamp(manifest)
    ids = {bp["id"] for bp in manifest["breakpoints"]}
    return (all(built.get(k) == st[k] for k in ("manifest_version", "generator_version", "config_hash", "code_hash"))
            and set(built.get("breakpoints") or []) >= ids
            and all((out / f"{i}.json").exists() for i in ids))


def report(out: Path, manifest: dict, log=print) -> None:
    """The contacts after each breakpoint (the session plans are built on these)."""
    _quiet_env()
    from smo_simulator.breakpoints import BreakpointManager
    from smo_simulator.engine import SimulationEngine
    for bp in manifest["breakpoints"]:
        f = out / f"{bp['id']}.json"
        if not f.exists():
            continue
        eng = SimulationEngine(CONFIG_DIR, speed=1.0)
        BreakpointManager(eng).load(state=json.loads(f.read_text(encoding="utf-8")))
        t0 = eng._sim_time
        log(f"\n{bp['id']}  ({t0:%Y-%m-%d %H:%M:%S}Z)")
        log("| # | AOS | LOS | length | stations | max el | gap before |")
        log("|---|---|---|---|---|---|---|")
        prev = None
        for i, c in enumerate([c for c in contacts(eng, hours=5.0) if c["aos"] > t0][:7], 1):
            a = (c["aos"] - t0).total_seconds() / 60
            lo = (c["los"] - t0).total_seconds() / 60
            gap = "" if prev is None else f"{(c['aos'] - prev).total_seconds() / 60:.0f} min"
            log(f"| {i} | +{a:.1f} min ({c['aos']:%H:%M}Z) | +{lo:.1f} min | {(lo - a):.1f} min | "
                f"{'/'.join(c['stations'])} | {c['max_el']:.0f} deg | {gap} |")
            prev = c["los"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=str(LIBRARY), help="breakpoint folder (default workspace/breakpoints)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true", help="load each in a fresh simulator and assert its claims")
    g.add_argument("--ensure", action="store_true", help="build only if missing or stale, then check")
    g.add_argument("--report", action="store_true", help="the contacts after each breakpoint")
    ap.add_argument("--only", help="build up to and including this breakpoint id")
    ap.add_argument("--routine-only", action="store_true",
                    help="rebuild only the routine-day breakpoints, from the stored commissioned one")
    a = ap.parse_args(argv)
    out = Path(a.out).resolve()
    manifest = load_manifest()
    if a.check:
        return run_check(out, manifest)
    if a.report:
        report(out, manifest)
        return 0
    if a.ensure and is_current(out, manifest):
        print(f"course breakpoints current ({len(manifest['breakpoints'])}, config {config_hash()})")
        return 0
    print(f"building {len(manifest['breakpoints']) if not a.only else 'up to ' + a.only} course breakpoints"
          f" into {out} (several minutes)", flush=True)
    files = build(out, manifest, only=a.only, routine_only=a.routine_only)
    if a.routine_only:
        old = json.loads((out / STAMP_NAME).read_text(encoding="utf-8")) if (out / STAMP_NAME).exists() else {}
        write_stamp(out, manifest, sorted(set(old.get("breakpoints") or []) | {f.stem for f in files}))
    elif not a.only:
        write_stamp(out, manifest, [f.stem for f in files])
    print(f"wrote {len(files)} course breakpoints; restart the simulator to list them", flush=True)
    if a.ensure:
        return run_check(out, manifest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
