"""SpaceCDF — the parameter register (December 2026; docs/plan_2026-12/PARAMETER_REGISTER.md).

The system-level values that more than one discipline or engineering tool needs (total mass,
orbit, mission life, drag area, bus voltage, data rate …), each held once. The list is data:
``configs/parameter_register.yaml``. The register adds no second copy of a value SpaceCDF already
holds: an entry names where its value comes from (the roll-up, a key number, the analysis
context, the mission definition) and the register reads it there. Only a value nothing else holds
is kept by the register itself ("typed").

What the register adds:

* one view of every registered parameter: value, unit, source, status (working or baselined),
  owning seat, who may change it, last change, open requests, the tools that read it;
* a log of every value a parameter has had (``register_samples``): filled by ``sample`` whenever
  a value changes, computed roll-ups included (``note_mutation`` samples a few seconds after any
  design change), with a marker each time a baseline is saved;
* requests for change, kept as ``pending_changes`` rows of kind ``register`` (the proposals
  machinery of ``seats/proposals.py``), with the rule the owner set on 16 December 2026:
  anyone on the team raises a request, the owning seat agrees, the systems engineer decides, the
  instructor can override;
* the export the tools site reads (``export``: "mission values").

Nothing here imports a router at module level; the routes are in ``routers/register.py``.
"""
from __future__ import annotations

import asyncio
import contextvars
import functools
import logging
import math
import os
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import yaml

logger = logging.getLogger(__name__)

EXPORT_SCHEMA = "c2o.register.mission_values/1"
SOURCE_KINDS = ("key_number", "rollup", "context", "mass_properties", "envelope", "mission", "typed")
#: sources a person can change through the register (the others are computed from the design)
CHANGEABLE = ("mission", "typed")
VALUE_CAUSES = ("initial", "recompute", "direct", "request", "override", "backfill", "seed")
#: study broadcast types after which the computed values may have moved
MUTATION_TYPES = ("element_created", "element_updated", "element_deleted", "elements_populated",
                  "mission_updated", "modes_changed", "parameter_updated", "parameter_deleted",
                  "parameters_recomputed", "stack_updated", "electrical_changed")
SAMPLE_DELAY_S = 2.0
SE_SEAT = "systems_engineer"


class RegisterError(ValueError):
    """A request the register refuses; ``status`` is the HTTP status, ``code`` a stable word."""

    def __init__(self, status: int, code: str, message: str, **extra: Any):
        super().__init__(message)
        self.status, self.code, self.extra = status, code, extra


# ═══════════════════════════════════════════════════════════════════════
# The list (configs/parameter_register.yaml)
# ═══════════════════════════════════════════════════════════════════════

def _file():
    from .rule_config import _find_configs_dir
    return _find_configs_dir() / "parameter_register.yaml"


@functools.lru_cache(maxsize=1)
def load() -> dict[str, Any]:
    data = yaml.safe_load(_file().read_text(encoding="utf-8")) or {}
    problems = validate(data)
    if problems:
        raise ValueError("configs/parameter_register.yaml: " + "; ".join(problems))
    return data


def validate(data: dict[str, Any]) -> list[str]:
    """Problems of a register list (empty when it is sound)."""
    from ..seats import config as seats_cfg
    out: list[str] = []
    seats = set(seats_cfg.seat_ids())
    discs = {d.get("id") for d in data.get("disciplines") or []}
    seen: set[str] = set()
    for p in data.get("parameters") or []:
        k = p.get("key")
        if not k or k in seen:
            out.append(f"missing or repeated key {k!r}")
            continue
        seen.add(k)
        for lang in ("en", "fr"):
            if not (p.get("name") or {}).get(lang):
                out.append(f"{k}: no {lang} name")
        if p.get("owner") not in seats:
            out.append(f"{k}: unknown owner seat {p.get('owner')!r}")
        if p.get("discipline") not in discs:
            out.append(f"{k}: unknown discipline {p.get('discipline')!r}")
        src = p.get("source") or {}
        if src.get("kind") not in SOURCE_KINDS:
            out.append(f"{k}: source kind must be one of {', '.join(SOURCE_KINDS)}")
        elif src["kind"] != "typed" and src.get("path") in (None, ""):
            out.append(f"{k}: source needs a path")
    return out


def entries() -> list[dict[str, Any]]:
    return list(load().get("parameters") or [])


def entry(key: str) -> dict[str, Any]:
    for p in entries():
        if p["key"] == key:
            return p
    raise RegisterError(404, "unknown_parameter", f"{key} is not a registered parameter")


def is_text(e: dict[str, Any]) -> bool:
    return e.get("kind") == "text"


def changeable(e: dict[str, Any]) -> bool:
    return (e.get("source") or {}).get("kind") in CHANGEABLE


def source_label(e: dict[str, Any]) -> dict[str, str]:
    """Where the value comes from, in words (both languages)."""
    kind = (e.get("source") or {}).get("kind")
    return {
        "key_number": {"en": "computed: key numbers (roll-up, data budget)", "fr": "calculé : chiffres clés (cumul, bilan de données)"},
        "rollup": {"en": "computed: roll-up of the equipment list", "fr": "calculé : cumul de la liste d'équipements"},
        "context": {"en": "computed: orbit and power analysis", "fr": "calculé : analyse d'orbite et d'énergie"},
        "mass_properties": {"en": "computed: mass properties of the placed units", "fr": "calculé : propriétés de masse des équipements placés"},
        "envelope": {"en": "computed: CubeSat Design Specification envelope of the form factor",
                     "fr": "calculé : enveloppe de la CubeSat Design Specification pour le format"},
        "mission": {"en": "mission definition", "fr": "définition de mission"},
        "typed": {"en": "typed in the register", "fr": "saisi dans le registre"},
    }.get(kind, {"en": str(kind), "fr": str(kind)})


# ═══════════════════════════════════════════════════════════════════════
# Current values
# ═══════════════════════════════════════════════════════════════════════

def _dig(d: Any, path: str) -> Any:
    for k in str(path).split("."):
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def _clean(v: Any, text: bool) -> Any:
    """A register value: a finite float, a non-empty string, or None (unknown)."""
    if v is None:
        return None
    if hasattr(v, "value") and not isinstance(v, (int, float, str)):     # an enum
        v = v.value
    if text:
        s = str(v).strip()
        return s or None
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if math.isfinite(float(v)) else None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _study(study_id: str):
    from ..routers.studies import get_study_store
    study = get_study_store().get(study_id)
    if study is None:
        raise RegisterError(404, "study_not_found", f"Study {study_id} not found")
    return study


async def _computed(study_id: str, *, slow: bool) -> dict[str, Any]:
    """What the design gives: key numbers, roll-up, context, mass properties (each best effort)."""
    out: dict[str, Any] = {"kn": {}, "ru": {}, "ctx": None, "mp": None, "has_units": False}
    try:
        from .analysis_context import build_context
        ctx = await build_context(study_id)
    except Exception:  # noqa: BLE001 — a study the analyses cannot read yet
        logger.debug("register: context failed for %s", study_id, exc_info=True)
        return out
    out["ctx"] = ctx
    from . import key_numbers as kn_mod
    rows: list[dict] = []
    if slow:
        try:
            from ..db import cdr_repo
            rows = await cdr_repo.list_rows(study_id)
        except Exception:  # noqa: BLE001
            rows = []
    try:
        out["kn"] = await kn_mod.numbers_from_context(ctx, rows, data=slow, disposal=False)
    except Exception:  # noqa: BLE001
        logger.debug("register: key numbers failed for %s", study_id, exc_info=True)
    try:
        gate = kn_mod._gate_of(ctx, None)
        try:
            res = kn_mod.energy(ctx, gate)
        except Exception:  # noqa: BLE001 — no modes yet
            res = None
        oa, oa_mat = kn_mod._orbit_average(res)
        out["ru"] = kn_mod._rollup(ctx, gate, oa, oa_mat)
    except Exception:  # noqa: BLE001
        logger.debug("register: roll-up failed for %s", study_id, exc_info=True)
    units = ((out["ru"].get("mass") or {}).get("units") or []) if isinstance(out["ru"], dict) else []
    out["has_units"] = bool(units)
    if out["has_units"]:
        try:
            from .physics_closure import run_mass_properties
            mp = run_mass_properties(ctx).result
            if mp.total_mass_kg > 0:
                out["mp"] = {"ixx": mp.ixx, "iyy": mp.iyy, "izz": mp.izz}
        except Exception:  # noqa: BLE001
            logger.debug("register: mass properties failed for %s", study_id, exc_info=True)
    return out


def _envelope_side(form_factor: Any, index: int) -> float | None:
    if not form_factor:
        return None
    try:
        from .stack_builder import envelope
        return float(envelope(str(form_factor))["design_mm"][int(index)])
    except Exception:  # noqa: BLE001 — not a CubeSat form factor
        return None


async def current(study_id: str, *, slow: bool = False) -> dict[str, dict[str, Any]]:
    """``{key: {value, unit, known, computed}}`` for every entry. ``value`` is None when the study
    cannot give it yet. With ``slow=False`` the entries marked ``slow`` are left out."""
    study = _study(study_id)
    comp = await _computed(study_id, slow=slow)
    req = study.requirements.model_dump(mode="json")
    typed = await _latest_values(study_id)
    ctx = comp["ctx"]
    # power: the selected parts first, else the design loop's sizing (analysis_context.power_sources)
    ctx_view: dict[str, Any] = {"orbit": getattr(ctx, "orbit", None) or {}, "power": {}}
    if ctx is not None:
        try:
            from .analysis_context import power_sources
            sa, _s, bat, _b = power_sources(ctx)
            if sa:
                ctx_view["power"]["sa_power_eol_w"] = sa
            if bat:
                ctx_view["power"]["battery_capacity_wh"] = bat
        except Exception:  # noqa: BLE001
            pass
    out: dict[str, dict[str, Any]] = {}
    for e in entries():
        if e.get("slow") and not slow:
            continue
        src = e["source"]
        kind, path, text = src["kind"], src.get("path"), is_text(e)
        v: Any = None
        if kind == "key_number":
            v = (comp["kn"].get(path) or {}).get("value")
            if str(path).startswith(("mass.", "power.")) and not comp["has_units"] and path != "mass.limit_kg":
                v = None                                    # no equipment yet: unknown, not zero
        elif kind == "rollup":
            v = _dig(comp["ru"], path)
            if not comp["has_units"] and path != "form_factor":
                v = None
            if path == "form_factor" and comp["ru"].get("form_factor_source") in ("unknown", "mass_estimate"):
                v = None                                    # a guess from the mass is not a design value
        elif kind == "context":
            v = _dig(ctx_view, path)
            if str(path).startswith("power.") and not v:
                v = None
        elif kind == "mass_properties":
            v = (comp["mp"] or {}).get(path)
        elif kind == "envelope":
            ff = comp["ru"].get("form_factor") if comp["ru"].get("form_factor_source") not in ("unknown", "mass_estimate") else None
            v = _envelope_side(ff, int(path))
        elif kind == "mission":
            v = _dig(req, path)
        elif kind == "typed":
            last = typed.get(e["key"])
            v = (last["value_text"] if text else last["value_num"]) if last else None
        out[e["key"]] = {"value": _clean(v, text), "unit": e.get("unit") or "", "computed": kind not in CHANGEABLE}
    return out


# ═══════════════════════════════════════════════════════════════════════
# The value log (register_samples)
# ═══════════════════════════════════════════════════════════════════════

def _iso(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    return (dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt).isoformat()


#: the time a sample is stamped with when none is given: now, unless a seeded history sets its own
#: (services/register_example.py replays the EOSAT-1 study stage by stage, each at its date)
_clock: contextvars.ContextVar[datetime | None] = contextvars.ContextVar("register_clock", default=None)


def _naive(dt: datetime | None) -> datetime:
    dt = dt or _clock.get() or datetime.now(timezone.utc)
    return dt.astimezone(timezone.utc).replace(tzinfo=None) if dt.tzinfo else dt


def _row(r: Any) -> dict[str, Any]:
    return {"id": r.id, "study_id": r.study_id, "key": r.key, "ts": _iso(r.ts), "version": r.version,
            "marker": bool(r.marker), "value_num": r.value_num, "value_text": r.value_text,
            "value": r.value_text if r.value_text is not None else r.value_num, "unit": r.unit, "source": r.source,
            "cause": r.cause, "actor_id": r.actor_id, "actor_name": r.actor_name, "seat": r.seat,
            "request_id": r.request_id, "gate": r.gate, "baseline_id": r.baseline_id, "note": r.note,
            "data": dict(r.data_json or {})}


async def rows(study_id: str, key: str | None = None, *, markers: bool = True) -> list[dict[str, Any]]:
    """The log of a study (one key or all), oldest first."""
    from sqlalchemy import select

    from ..db.engine import get_session_factory
    from ..db.models_register import RegisterSampleRow as R
    async with get_session_factory()() as s:
        q = select(R).where(R.study_id == study_id)
        if key:
            q = q.where(R.key == key)
        if not markers:
            q = q.where(R.marker.is_(False))
        got = (await s.execute(q.order_by(R.ts, R.version, R.created_at))).scalars().all()
        return [_row(r) for r in got]


async def _latest_values(study_id: str) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for r in await rows(study_id, markers=False):
        out[r["key"]] = r
    return out


def _same(a: Any, b: Any) -> bool:
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, str) or isinstance(b, str):
        return str(a) == str(b)
    return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-12)


def _last_actor(study_id: str, within_s: float = 60.0) -> dict[str, str]:
    """Who last wrote to the study (the seat events in memory), for a sample taken after a change."""
    try:
        from ..seats import store
        cut = datetime.now(timezone.utc) - timedelta(seconds=within_s)
        for ev in reversed(store._events_mem):
            if ev["study_id"] != study_id or ev["action"] not in ("edit", "accept", "write"):
                continue
            if datetime.fromisoformat(ev["ts"]) < cut:
                break
            return {"actor_id": ev["person_id"], "actor_name": ev["person_name"], "seat": ev["seat_id"],
                    "note": str(ev.get("target") or "")[:200]}
    except Exception:  # noqa: BLE001
        pass
    return {}


async def sample(study_id: str, *, cause: str = "recompute", person: Any = None, seat: str = "",
                 request_id: str = "", note: str = "", slow: bool = False, ts: datetime | None = None,
                 attribute: bool = False, only: set[str] | None = None) -> list[dict[str, Any]]:
    """Record every registered value that differs from its last recorded value. Returns the new
    rows. The first value of a parameter is recorded as ``initial`` unless ``cause`` says how it
    came (a request, a direct edit, a seed). ``attribute``: name the person who last wrote to the
    study (a sample taken a moment after a design change). ``only``: the keys that get ``cause``,
    the request and the person (the values the action set); the other values that moved with them
    are recorded as ``recompute``."""
    from ..db.engine import get_session_factory
    from ..db.models_register import RegisterSampleRow as R
    cur = await current(study_id, slow=slow)
    last = await _latest_values(study_id)
    if not last:                                            # first sample of a study: its saved baselines first
        await backfill(study_id)
        last = await _latest_values(study_id)
    who = {"actor_id": getattr(person, "id", "") or "", "actor_name": getattr(person, "name", "") or "",
           "seat": seat or "", "note": note}
    if attribute and not who["actor_id"]:
        who = {**who, **_last_actor(study_id)}
    when = _naive(ts)
    by_key = {e["key"]: e for e in entries()}
    new: list[Any] = []
    for key, c in cur.items():
        prev = last.get(key)
        if prev is None and c["value"] is None:
            continue                                        # never known: nothing to record
        if prev is not None and _same(prev["value"], c["value"]):
            continue
        e = by_key[key]
        mine = only is None or key in only
        row_cause = cause if mine else "recompute"
        if prev is None and row_cause == "recompute":
            row_cause = "initial"
        text = is_text(e)
        new.append(R(id=uuid.uuid4().hex[:24], study_id=study_id, key=key, ts=when,
                     version=(prev["version"] + 1) if prev else 1, marker=False,
                     value_num=None if text else c["value"], value_text=c["value"] if text else None,
                     unit=e.get("unit") or "", source=e["source"]["kind"], cause=row_cause,
                     actor_id=who["actor_id"], actor_name=who["actor_name"], seat=who["seat"],
                     request_id=request_id if mine else "", note=who["note"] if mine else "",
                     data_json={"with_request": request_id} if (request_id and not mine) else None))
    if not new:
        return []
    async with get_session_factory()() as s:
        s.add_all(new)
        await s.commit()
        return [_row(r) for r in new]


async def _write_typed(study_id: str, e: dict[str, Any], value: Any, *, cause: str, person: Any, seat: str,
                       request_id: str, note: str, ts: datetime | None = None) -> dict[str, Any] | None:
    """A new value of a typed parameter (the register keeps it): one row, unless unchanged."""
    from ..db.engine import get_session_factory
    from ..db.models_register import RegisterSampleRow as R
    prev = (await _latest_values(study_id)).get(e["key"])
    if prev is not None and _same(prev["value"], value):
        return None
    text = is_text(e)
    r = R(id=uuid.uuid4().hex[:24], study_id=study_id, key=e["key"], ts=_naive(ts),
          version=(prev["version"] + 1) if prev else 1, marker=False,
          value_num=None if text else value, value_text=value if text else None, unit=e.get("unit") or "",
          source="typed", cause=cause, actor_id=getattr(person, "id", "") or "",
          actor_name=getattr(person, "name", "") or "", seat=seat or "", request_id=request_id, note=note)
    async with get_session_factory()() as s:
        s.add(r)
        await s.commit()
        return _row(r)


async def mark_baseline(study_id: str, gate: str, baseline_id: str, by: str = "",
                        ts: datetime | None = None) -> int:
    """A baseline was saved: record what moved, then one marker per parameter with a value."""
    from ..db.engine import get_session_factory
    from ..db.models_register import RegisterSampleRow as R
    await sample(study_id, cause="recompute", ts=ts, attribute=True)
    if any(r["marker"] and r["baseline_id"] == baseline_id for r in await rows(study_id)):
        return 0                                            # the back-fill of a first sample marked it already
    last = await _latest_values(study_id)
    when = _naive(ts)
    marks = [R(id=uuid.uuid4().hex[:24], study_id=study_id, key=key, ts=when, version=v["version"], marker=True,
               value_num=v["value_num"], value_text=v["value_text"], unit=v["unit"], source=v["source"],
               cause="baseline", actor_name=by[:255], gate=gate[:32], baseline_id=baseline_id[:32])
             for key, v in last.items() if v["value"] is not None]
    if marks:
        async with get_session_factory()() as s:
            s.add_all(marks)
            await s.commit()
    return len(marks)


# ── sampling after a design change ───────────────────────────────────────

_pending_samples: dict[str, asyncio.Task] = {}
_dirty: set[str] = set()                                    # studies changed since their last sample began


def autosample_enabled() -> bool:
    return os.environ.get("SPACECDF_REGISTER_AUTOSAMPLE", "1").strip().lower() not in ("0", "no", "false", "off")


def note_mutation(study_id: str | None, event_type: str | None) -> bool:
    """Called for every study broadcast (``routers/ws._broadcast_study``): after a design change
    the computed values may have moved, so a sample is taken ``SAMPLE_DELAY_S`` later (one per
    burst of changes; a change that arrives while a sample is being taken gives another one).
    Returns True when the change will be sampled."""
    if not study_id or event_type not in MUTATION_TYPES or not autosample_enabled():
        return False
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return False
    _dirty.add(study_id)
    old = _pending_samples.get(study_id)
    if old is None or old.done():
        _pending_samples[study_id] = loop.create_task(_sample_later(study_id))
    return True


async def _sample_later(study_id: str) -> None:
    try:
        while study_id in _dirty:
            await asyncio.sleep(SAMPLE_DELAY_S)
            _dirty.discard(study_id)                        # a change from here on asks for another pass
            new = await sample(study_id, attribute=True)
            if new:
                await _broadcast(study_id, {"keys": sorted({r["key"] for r in new})})
    except asyncio.CancelledError:
        raise
    except RegisterError:
        pass                                                # the study was deleted meanwhile
    except Exception:  # noqa: BLE001 — sampling never breaks an edit
        logger.warning("register sample failed for %s", study_id, exc_info=True)
    finally:
        _dirty.discard(study_id)
        if _pending_samples.get(study_id) is asyncio.current_task():
            _pending_samples.pop(study_id, None)


async def _broadcast(study_id: str, payload: dict[str, Any]) -> None:
    try:
        from ..routers.ws import _broadcast_study
        await _broadcast_study(study_id, {"type": "register_changed", "study_id": study_id, **payload})
    except Exception:  # noqa: BLE001
        logger.debug("register broadcast failed", exc_info=True)


# ═══════════════════════════════════════════════════════════════════════
# Who may do what
# ═══════════════════════════════════════════════════════════════════════

def owner_seat(state: dict[str, Any], e: dict[str, Any]) -> str:
    """The seat that answers for a parameter in this study (a small team merges seats)."""
    from ..seats import config as cfg
    from ..seats.service import used_seats
    if state.get("enabled"):
        return cfg.resolve_in_study(e["owner"], used_seats(state)) or e["owner"]
    return e["owner"]


def deciding_seat(state: dict[str, Any]) -> str:
    from ..seats import config as cfg
    from ..seats.service import used_seats
    if state.get("enabled"):
        return cfg.resolve_in_study(SE_SEAT, used_seats(state)) or SE_SEAT
    return SE_SEAT


def is_member(ctx: Any) -> bool:
    """On the study's team: holds a seat or is on its roster; the instructor; anyone in a study
    without seats (a laptop study has no team to belong to)."""
    if not ctx.enabled or ctx.instructor:
        return True
    if ctx.person.anonymous:
        return False
    return bool(ctx.held) or ctx.person.id in (ctx.state.get("roster") or {})


def may_request(ctx: Any) -> tuple[bool, str]:
    """Anyone on the team raises a request (not an observer, not while the study is frozen)."""
    if not ctx.enabled:
        return True, ""
    if ctx.instructor:
        return True, ""
    if ctx.person.anonymous:
        return False, "anonymous"
    if ctx.state.get("frozen"):
        return False, "study_frozen"
    if not ctx.held:
        return False, "no_seat"
    if ctx.active_kind == "observer":
        return False, "observer_read_only"
    return True, ""


def may_agree(ctx: Any, e: dict[str, Any]) -> bool:
    return bool(not ctx.enabled or ctx.instructor or ctx.holds(owner_seat(ctx.state, e)))


def may_decide(ctx: Any) -> bool:
    return bool(not ctx.enabled or ctx.instructor or ctx.holds(deciding_seat(ctx.state)))


def may_set_directly(ctx: Any) -> bool:
    """Without a request: the instructor (override), or anyone in a study without seats."""
    return bool(not ctx.enabled or ctx.instructor)


def rule(ctx: Any, e: dict[str, Any]) -> dict[str, Any]:
    """Who may change a parameter, for the view."""
    from ..seats import config as cfg
    own, dec = owner_seat(ctx.state, e), deciding_seat(ctx.state)
    ok, why = may_request(ctx)
    can = changeable(e)
    return {"changeable": can, "owner_seat": own, "owner_label": cfg.label(own), "deciding_seat": dec,
            "deciding_label": cfg.label(dec), "override": "instructor", "seats_enabled": ctx.enabled,
            "can_request": can and ok, "cannot_request_reason": "" if ok else why,
            "can_agree": can and may_agree(ctx, e), "can_decide": can and may_decide(ctx),
            "can_set": can and may_set_directly(ctx)}


# ═══════════════════════════════════════════════════════════════════════
# Changing a value
# ═══════════════════════════════════════════════════════════════════════

def coerce(e: dict[str, Any], value: Any) -> Any:
    """The value in the form the register holds, or RegisterError(422)."""
    if is_text(e):
        s = str(value if value is not None else "").strip()
        if not s:
            raise RegisterError(422, "value_required", f"{e['key']}: give a value")
        return s[:200]
    if isinstance(value, bool) or value is None or value == "":
        raise RegisterError(422, "value_required", f"{e['key']}: give a number in {e.get('unit') or 'the unit shown'}")
    try:
        v = float(str(value).replace(",", "."))
    except (TypeError, ValueError):
        raise RegisterError(422, "not_a_number", f"{e['key']}: {value!r} is not a number") from None
    if not math.isfinite(v):
        raise RegisterError(422, "not_a_number", f"{e['key']}: {value!r} is not a finite number")
    lo, hi = e.get("min"), e.get("max")
    if (lo is not None and v < float(lo)) or (hi is not None and v > float(hi)):
        raise RegisterError(422, "out_of_range", f"{e['key']}: {v:g} is outside {lo} to {hi} {e.get('unit') or ''}".strip(),
                            min=lo, max=hi)
    return v


def _mission_patch(path: str, value: Any) -> dict[str, Any]:
    head, _, rest = str(path).partition(".")
    if head in ("orbit", "link") and rest:
        return {head: {rest: value}}
    return {path: value}


async def apply_value(study_id: str, key: str, value: Any, *, cause: str, person: Any = None, seat: str = "",
                      request_id: str = "", note: str = "", ts: datetime | None = None) -> dict[str, Any]:
    """Set a registered value where it lives (the mission definition or the register), then record
    it and whatever moved with it. Returns ``{changed, samples, warnings}``."""
    e = entry(key)
    if not changeable(e):
        raise RegisterError(409, "computed", f"{key} is computed from the design: change what it is computed from",
                            source=source_label(e))
    value = coerce(e, value)
    warnings: list[str] = []
    if e["source"]["kind"] == "typed":
        await _write_typed(study_id, e, value, cause=cause, person=person, seat=seat, request_id=request_id,
                           note=note, ts=ts)
        new = await sample(study_id, cause=cause, person=person, seat=seat, request_id=request_id, note=note, ts=ts,
                           only={key})
        row = (await _latest_values(study_id)).get(key)
        return {"changed": True, "samples": ([row] if row else []) + new, "warnings": warnings}
    study = _study(study_id)
    from pydantic import ValidationError

    from . import mission_choices as mc
    from .mission_definition import MissionPatch, apply_mission_patch
    before = mc.snapshot(study.requirements)
    try:
        changed, warnings = apply_mission_patch(study, MissionPatch(**_mission_patch(e["source"]["path"], value)))
    except ValidationError as exc:
        msg = "; ".join(str(err.get("msg")) for err in exc.errors()) or str(exc)
        raise RegisterError(422, "refused", f"{key}: {msg}") from exc
    except ValueError as exc:
        raise RegisterError(422, "refused", f"{key}: {exc}") from exc
    if changed:
        try:
            from ..db.study_repo import db_save_study
            await db_save_study(study)
        except Exception:  # noqa: BLE001 — as PATCH /mission: the change stands in memory
            logger.exception("register: study %s not persisted", study_id)
        after = mc.snapshot(study.requirements)
        if before != after and person is not None:
            try:
                await mc.record_changes(study_id, before, after, person=person, seat_id=seat, rationale=note,
                                        source=f"register:{request_id or 'direct'}")
            except Exception:  # noqa: BLE001
                logger.warning("register: mission choice not logged for %s", study_id, exc_info=True)
    new = await sample(study_id, cause=cause, person=person, seat=seat, request_id=request_id, note=note, ts=ts,
                       only={key})
    if changed:
        try:
            from ..routers._arcadia_events import broadcast_mutation
            await broadcast_mutation(study_id, "mission_updated", "study", study_id, {"changed": changed})
        except Exception:  # noqa: BLE001
            pass
    return {"changed": bool(changed), "samples": new, "warnings": warnings}


# ═══════════════════════════════════════════════════════════════════════════════════════════════
# Direct edits after the first baseline (owner decision, 16 December 2026)
# ═══════════════════════════════════════════════════════════════════════════════════════════════
# Before a study has a saved gate baseline, the mission definition editor, the orbit trade's Apply
# and the link budget's Apply write a registered value directly, as they always did: the first
# weeks are exploration. Once a baseline exists, a change of a registered value made there is
# refused and has to be raised as a request (the owner agrees, Systems decides). The instructor,
# and anyone in a study without seats, still writes directly.

def mission_keys() -> dict[str, dict[str, Any]]:
    """Registered parameters held in the mission definition, by register key."""
    return {e["key"]: e for e in entries() if e["source"]["kind"] == "mission"}


def mission_values(requirements: Any) -> dict[str, Any]:
    """Value of every registered mission-definition parameter in ``requirements`` (a model or its dump)."""
    dump = requirements.model_dump(mode="json") if hasattr(requirements, "model_dump") else dict(requirements or {})
    return {k: _clean(_dig(dump, e["source"]["path"]), is_text(e)) for k, e in mission_keys().items()}


def mission_changes(before: dict[str, Any], after: dict[str, Any]) -> list[dict[str, Any]]:
    """Registered values that differ between two ``mission_values`` snapshots."""
    out = []
    for key, e in mission_keys().items():
        if not _same(before.get(key), after.get(key)):
            out.append({"key": key, "name": e["name"], "unit": e.get("unit") or "", "from": before.get(key), "to": after.get(key)})
    return out


async def last_baseline(study_id: str) -> dict[str, Any] | None:
    """The latest saved gate baseline of the study, or None."""
    try:
        from ..db.gate_baseline_repo import list_baselines
        rows_ = await list_baselines(study_id)
    except Exception:  # noqa: BLE001 — no table (old database): no baseline, direct edits stay free
        return None
    if not rows_:
        return None
    last = max(rows_, key=lambda r: str(r.get("created_at") or ""))
    return {"gate": last.get("gate"), "baseline_id": last.get("id"), "at": last.get("created_at")}


async def direct_edit_block(ctx: Any, study_id: str, changes: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The refusal for a direct edit of registered values, or None when the edit may go ahead.

    ``changes`` is what the edit would change (``mission_changes``). Free: no registered value changes; a study
    without seats; the instructor; a study with no saved baseline yet.
    """
    if not changes or may_set_directly(ctx):
        return None
    base = await last_baseline(study_id)
    if base is None:
        return None
    gate = str(base.get("gate") or "").upper()
    names_en = ", ".join(c["name"].get("en", c["key"]) for c in changes)
    names_fr = ", ".join(c["name"].get("fr", c["key"]) for c in changes)
    return {"code": "register_request_required", "baseline": base, "parameters": changes,
            "message": {
                "en": f"This study has a saved baseline ({gate}). A change of a registered value now goes through a request in the "
                      f"parameter register: the owning seat agrees and Systems decides. Affected: {names_en}. Nothing was changed.",
                "fr": f"Cette étude a une référence enregistrée ({gate}). Un changement de valeur enregistrée passe désormais par une "
                      f"demande dans le registre des paramètres : le siège responsable donne son accord et le Système décide. "
                      f"Concernés : {names_fr}. Rien n'a été modifié."}}


# ═══════════════════════════════════════════════════════════════════════
# Requests for change (pending_changes, kind "register")
# ═══════════════════════════════════════════════════════════════════════

REQUEST_KIND = "register"


def _agreement(pc: dict[str, Any]) -> dict[str, Any] | None:
    """The owning seat's last answer (kept with the request's comments)."""
    for c in reversed(pc.get("comments") or []):
        if c.get("kind") == "agreement":
            return c
    return None


def request_state(pc: dict[str, Any]) -> str:
    """raised → agreed | objected → approved | rejected | withdrawn."""
    st = pc.get("status")
    if st == "accepted":
        return "approved"
    if st in ("rejected", "withdrawn"):
        return st
    a = _agreement(pc)
    if a is None:
        return "raised"
    return "agreed" if a.get("decision") == "agree" else "objected"


def request_view(pc: dict[str, Any], ctx: Any = None) -> dict[str, Any]:
    from ..seats import config as cfg
    key = (pc.get("new") or {}).get("_register") or ""
    try:
        e = entry(key)
    except RegisterError:
        e = None
    a = _agreement(pc)
    out = {
        "id": pc["id"], "key": key, "name": (e or {}).get("name") or {"en": key, "fr": key},
        "unit": (pc.get("new") or {}).get("unit") or "", "proposed": (pc.get("new") or {}).get("value"),
        "was": (pc.get("old") or {}).get("value"), "title": pc.get("title") or "", "reason": pc.get("rationale") or "",
        "state": request_state(pc), "status": pc.get("status"),
        "raised_by": pc.get("by_name") or "", "raised_seat": pc.get("by_seat") or "", "raised_at": pc.get("created_at"),
        "owner_seat": pc.get("owner_seat") or "", "owner_label": cfg.label(pc["owner_seat"]) if pc.get("owner_seat") else None,
        "agreement": ({"decision": a.get("decision"), "by": a.get("name"), "seat": a.get("seat"), "at": a.get("at"),
                       "note": a.get("text") or ""} if a else None),
        "decision": ({"by": pc.get("reviewed_name") or "", "seat": pc.get("reviewed_seat") or "",
                      "at": pc.get("reviewed_at"), "reason": pc.get("comment") or "",
                      "override": bool((pc.get("new") or {}).get("_override"))}
                     if pc.get("status") in ("accepted", "rejected") else None),
        "comments": [c for c in pc.get("comments") or [] if c.get("kind") != "agreement"],
    }
    if ctx is not None and e is not None:
        open_ = pc.get("status") == "pending"
        own_is_decider = owner_seat(ctx.state, e) == deciding_seat(ctx.state)
        out["awaiting"] = (None if not open_ else "decision" if (own_is_decider or not ctx.enabled or out["state"] == "agreed")
                           else "owner")
        out["can_agree"] = open_ and may_agree(ctx, e) and not own_is_decider
        out["can_decide"] = open_ and may_decide(ctx)
        out["can_approve"] = out["can_decide"] and (out["state"] == "agreed" or own_is_decider or ctx.instructor
                                                    or not ctx.enabled)
        out["can_withdraw"] = open_ and pc.get("by_person") == ctx.person.id
    return out


async def list_requests(study_id: str, *, key: str | None = None, status: str | None = None) -> list[dict[str, Any]]:
    from ..seats import store
    got = [pc for pc in await store.list_pending(study_id, status) if pc.get("kind") == REQUEST_KIND]
    if key:
        got = [pc for pc in got if (pc.get("new") or {}).get("_register") == key]
    return got


async def _request(study_id: str, request_id: str) -> dict[str, Any]:
    from ..seats import store
    pc = await store.get_pending(request_id)
    if pc is None or pc["study_id"] != study_id or pc.get("kind") != REQUEST_KIND:
        raise RegisterError(404, "request_not_found", "Request not found")
    return pc


def _fmt(v: Any, unit: str) -> str:
    if v is None:
        return "unknown"
    s = f"{v:g}" if isinstance(v, (int, float)) else str(v)
    return f"{s} {unit}".strip()


async def raise_request(ctx: Any, key: str, value: Any, reason: str, title: str = "") -> dict[str, Any]:
    from ..seats import decision_log as dl
    from ..seats import store
    e = entry(key)
    ok, why = may_request(ctx)
    if not ok:
        raise RegisterError(423 if why == "study_frozen" else (401 if why == "anonymous" else 403), why,
                            {"anonymous": "Sign in or enter a name first", "study_frozen": "The instructor froze this study",
                             "no_seat": "Join a role to raise a request", "observer_read_only": "Observers have read-only access"}[why])
    if not changeable(e):
        raise RegisterError(409, "computed", f"{key} is computed from the design: raise the request against what it "
                            "is computed from (the equipment list, the modes, the mission definition)",
                            source=source_label(e))
    if len((reason or "").strip()) < 3:
        raise RegisterError(422, "reason_required", "Say why the value should change")
    value = coerce(e, value)
    cur = (await current(ctx.study_id)).get(key) or {}
    if _same(cur.get("value"), value):
        raise RegisterError(409, "no_change", f"{key} already has this value")
    for pc in await list_requests(ctx.study_id, key=key, status="pending"):
        if _same((pc.get("new") or {}).get("value"), value):
            raise RegisterError(409, "duplicate", f"An open request already proposes this value for {key}",
                                request_id=pc["id"])
    unit = e.get("unit") or ""
    by_seat = ctx.active or ("instructor" if ctx.instructor else "")
    own = owner_seat(ctx.state, e)
    ttl = (title or "").strip() or f"{e['name']['en']}: {_fmt(cur.get('value'), unit)} to {_fmt(value, unit)}"
    pc = await store.add_pending({
        "study_id": ctx.study_id, "owner_seat": own, "kind": REQUEST_KIND, "element_id": "",
        "element_name": e["name"]["en"], "param_keys": [key], "old": {"value": cur.get("value"), "unit": unit},
        "new": {"_register": key, "value": value, "unit": unit}, "by_person": ctx.person.id,
        "by_name": ctx.person.name, "by_seat": by_seat, "source": "proposal", "target_type": "parameter",
        "title": ttl[:240], "rationale": reason.strip()[:8000], "level": "system",
        "affected_seats": [s for s in dict.fromkeys([own, deciding_seat(ctx.state)]) if s]})
    await store.log_event(ctx.study_id, by_seat, ctx.person, "propose", ttl[:200], {
        "pending_id": pc["id"], "kind": REQUEST_KIND, "register_key": key, "owner_seat": own,
        "old": pc["old"], "new": {"value": value, "unit": unit}})
    try:
        await dl.add_entry(ctx.study_id, person=ctx.person, seat_id=by_seat, kind="proposal", subject=ttl,
                           choice=f"{e['name']['en']} = {_fmt(value, unit)}", rationale=reason, level="system",
                           alternatives=[{"name": f"Keep: {_fmt(cur.get('value'), unit)}"},
                                         {"name": f"Change: {_fmt(value, unit)}", "chosen": True}],
                           source_ref=f"proposal:{pc['id']}",
                           data={"proposal_id": pc["id"], "status": "pending", "owner_seat": own, "register_key": key})
    except Exception:  # noqa: BLE001 — the request stands even if the decision log write fails
        logger.warning("register: request not written to the decision log", exc_info=True)
    await _team_broadcast(ctx.study_id)
    return pc


async def agree_request(ctx: Any, request_id: str, decision: str, note: str = "") -> dict[str, Any]:
    """The owning seat agrees or objects (an objection needs a reason). It may change its answer
    until the request is decided."""
    from ..seats import store
    if decision not in ("agree", "object"):
        raise RegisterError(422, "bad_decision", "decision must be agree or object")
    pc = await _request(ctx.study_id, request_id)
    if pc["status"] != "pending":
        raise RegisterError(409, "already_decided", f"Already {pc['status']}")
    e = entry(pc["new"]["_register"])
    if not may_agree(ctx, e):
        from ..seats import config as cfg
        raise RegisterError(403, "owner_only", f"Only {cfg.label(owner_seat(ctx.state, e))['en']} or the instructor "
                            "answers for this parameter", owner_seat=owner_seat(ctx.state, e))
    if decision == "object" and len((note or "").strip()) < 3:
        raise RegisterError(422, "reason_required", "An objection needs a reason")
    seat = owner_seat(ctx.state, e) if ctx.holds(owner_seat(ctx.state, e)) else ("instructor" if ctx.instructor else (ctx.active or ""))
    pc = await store.add_comment(request_id, {"id": uuid.uuid4().hex[:10], "at": store.now_iso(), "kind": "agreement",
                                              "decision": decision, "person_id": ctx.person.id, "name": ctx.person.name,
                                              "seat": seat, "text": (note or "").strip()[:4000]})
    await store.log_event(ctx.study_id, seat, ctx.person, "agree" if decision == "agree" else "object",
                          pc.get("title") or request_id, {"pending_id": request_id, "kind": REQUEST_KIND,
                                                          "register_key": pc["new"]["_register"], "note": (note or "")[:500]})
    await _team_broadcast(ctx.study_id)
    return pc


async def decide_request(ctx: Any, request_id: str, decision: str, reason: str) -> dict[str, Any]:
    """The systems engineer approves (once the owning seat agreed) or rejects; the instructor may
    do either at any time (recorded as an override when the owning seat had not agreed). Approval
    sets the value and records it under the request."""
    from ..seats import decision_log as dl
    from ..seats import store
    if decision not in ("approve", "reject"):
        raise RegisterError(422, "bad_decision", "decision must be approve or reject")
    if len((reason or "").strip()) < 3:
        raise RegisterError(422, "reason_required", "Give the reason for the decision")
    async with store.lock_for(ctx.study_id):
        pc = await _request(ctx.study_id, request_id)
        if pc["status"] != "pending":
            raise RegisterError(409, "already_decided", f"Already {pc['status']}")
        key = pc["new"]["_register"]
        e = entry(key)
        if not may_decide(ctx):
            from ..seats import config as cfg
            raise RegisterError(403, "systems_only", f"{cfg.label(deciding_seat(ctx.state))['en']} decides a request "
                                "for change; the instructor can override", deciding_seat=deciding_seat(ctx.state))
        own, dec = owner_seat(ctx.state, e), deciding_seat(ctx.state)
        state = request_state(pc)
        agreed = state == "agreed" or own == dec or not ctx.enabled
        is_se = ctx.holds(dec)
        override = False
        if decision == "approve" and not agreed:
            if not ctx.instructor:
                from ..seats import config as cfg
                raise RegisterError(409, "owner_not_agreed", f"{cfg.label(own)['en']} must agree before approval"
                                    + (" (it objected)" if state == "objected" else ""), owner_seat=own, state=state)
            override = True
        elif ctx.enabled and not is_se:
            override = True                                 # the instructor decided in place of Systems
        seat = dec if is_se else ("instructor" if ctx.instructor else (ctx.active or ""))
        applied: dict[str, Any] | None = None
        if decision == "approve":
            applied = await apply_value(ctx.study_id, key, pc["new"]["value"], cause="override" if override else "request",
                                        person=ctx.person, seat=seat, request_id=request_id, note=reason.strip()[:500])
        if override:
            pc["new"] = {**pc["new"], "_override": True}
            await _save_new(request_id, pc["new"])
        pc = await store.close_pending(request_id, "accepted" if decision == "approve" else "rejected", ctx.person,
                                       seat, reason.strip()[:4000])
        await store.log_event(ctx.study_id, seat, ctx.person, "accept" if decision == "approve" else "reject",
                              pc.get("title") or request_id, {
                                  "pending_id": request_id, "kind": REQUEST_KIND, "register_key": key,
                                  "by_person": pc.get("by_person"), "by_name": pc.get("by_name"), "by_seat": pc.get("by_seat"),
                                  "new": pc.get("new"), "old": pc.get("old"), "comment": reason[:500],
                                  "override": override, "source": "proposal"})
        try:
            unit = e.get("unit") or ""
            await dl.add_entry(ctx.study_id, person=ctx.person, seat_id=seat, kind="review",
                               subject=pc.get("title") or e["name"]["en"],
                               choice=("Approved: " if decision == "approve" else "Rejected: ")
                               + f"{e['name']['en']} = {_fmt(pc['new'].get('value'), unit)}"
                               + (" (instructor override)" if override else ""),
                               alternatives=[{"name": "Approve", "chosen": decision == "approve" or None},
                                             {"name": "Reject", "chosen": decision == "reject" or None}],
                               rationale=reason, level="system", source_ref=f"review:{request_id}",
                               data={"proposal_id": request_id, "proposed_by": pc.get("by_name"), "register_key": key,
                                     "proposal_rationale": pc.get("rationale"), "override": override})
        except Exception:  # noqa: BLE001
            logger.warning("register: decision not written to the decision log", exc_info=True)
    await _team_broadcast(ctx.study_id)
    await _broadcast(ctx.study_id, {"keys": [key]})
    return {"request": pc, "applied": applied, "override": override}


async def withdraw_request(ctx: Any, request_id: str) -> dict[str, Any]:
    from ..seats import store
    pc = await _request(ctx.study_id, request_id)
    if pc["by_person"] != ctx.person.id:
        raise RegisterError(403, "not_author", "Only the author withdraws a request")
    if pc["status"] != "pending":
        raise RegisterError(409, "already_decided", f"Already {pc['status']}")
    pc = await store.close_pending(request_id, "withdrawn", ctx.person, pc["by_seat"], "")
    await store.log_event(ctx.study_id, pc["by_seat"], ctx.person, "withdraw", pc.get("title") or request_id,
                          {"pending_id": request_id, "kind": REQUEST_KIND})
    await _team_broadcast(ctx.study_id)
    return pc


async def _save_new(request_id: str, new: dict[str, Any]) -> None:
    from ..db.engine import get_session_factory
    from ..db.models import PendingChangeRow
    from ..seats import store
    if request_id in store._pending_mem:
        store._pending_mem[request_id]["new"] = dict(new)
    try:
        async with get_session_factory()() as s:
            r = await s.get(PendingChangeRow, request_id)
            if r is not None:
                r.new_json = dict(new)
                await s.commit()
    except Exception:  # noqa: BLE001
        logger.debug("register: request flag not persisted", exc_info=True)


async def _team_broadcast(study_id: str) -> None:
    try:
        from ..seats.router import broadcast_team
        await broadcast_team(study_id, "pending")
    except Exception:  # noqa: BLE001
        logger.debug("register: team broadcast failed", exc_info=True)


# ═══════════════════════════════════════════════════════════════════════
# The view, the log, the history, the export
# ═══════════════════════════════════════════════════════════════════════

def _status(value: Any, marks: list[dict[str, Any]]) -> tuple[str, dict[str, Any] | None]:
    """``baselined`` when the value is the one the last baseline froze, else ``working``."""
    if not marks:
        return "working", None
    m = marks[-1]
    base = {"gate": m["gate"], "baseline_id": m["baseline_id"], "at": m["ts"], "value": m["value"]}
    return ("baselined" if value is not None and _same(m["value"], value) else "working"), base


async def view(ctx: Any, *, slow: bool = False, record: bool = True) -> dict[str, Any]:
    """The master list. Reading it records any value that moved since the last sample (so the
    log cannot lag behind what the page shows)."""
    from ..seats import config as cfg
    study_id = ctx.study_id
    if record and not ctx.state.get("snapshot_of"):         # a review snapshot is read-only: nothing is recorded
        await sample(study_id, slow=slow, attribute=True)
    cur = await current(study_id, slow=slow)
    log = await rows(study_id)
    last: dict[str, dict[str, Any]] = {}
    marks: dict[str, list[dict[str, Any]]] = {}
    for r in log:
        (marks.setdefault(r["key"], []).append(r) if r["marker"] else last.__setitem__(r["key"], r))
    open_reqs: dict[str, list[dict[str, Any]]] = {}
    for pc in await list_requests(study_id, status="pending"):
        open_reqs.setdefault(pc["new"].get("_register") or "", []).append(pc)
    params = []
    for e in entries():
        c = cur.get(e["key"])
        lv = last.get(e["key"])
        if c is None:                                       # a slow entry, not computed now: its last value
            c = {"value": lv["value"] if lv else None, "unit": e.get("unit") or "", "computed": True}
            fresh = False
        else:
            fresh = True
        status, base = _status(c["value"], marks.get(e["key"], []))
        reqs = open_reqs.get(e["key"], [])
        params.append({
            "key": e["key"], "name": e["name"], "unit": e.get("unit") or "", "kind": e.get("kind") or "",
            "discipline": e["discipline"], "value": c["value"], "known": c["value"] is not None, "fresh": fresh,
            "source": e["source"]["kind"], "source_label": source_label(e), "status": status, "baseline": base,
            "version": lv["version"] if lv else 0,
            "last_change": ({"at": lv["ts"], "by": lv["actor_name"], "seat": lv["seat"], "cause": lv["cause"],
                             "request_id": lv["request_id"]} if lv else None),
            "open_requests": len(reqs), "tools": list(e.get("tools") or []), "slow": bool(e.get("slow")),
            "min": e.get("min"), "max": e.get("max"), **rule(ctx, e)})
    used = sorted({p["owner_seat"] for p in params})
    return {"study_id": study_id, "schema": load().get("schema"), "parameters": params,
            "disciplines": list(load().get("disciplines") or []),
            "seats": [{"id": s, "label": cfg.label(s)} for s in used],
            "counts": {"total": len(params), "known": sum(1 for p in params if p["known"]),
                       "computed": sum(1 for p in params if not p["changeable"]),
                       "typed": sum(1 for p in params if p["source"] == "typed"),
                       "open_requests": sum(p["open_requests"] for p in params)},
            "me": {"instructor": bool(ctx.instructor), "seats_enabled": ctx.enabled, "held": list(ctx.held),
                   "active": ctx.active, "member": is_member(ctx)},
            "rule": {"en": "Anyone on the team raises a request. The owning seat agrees, the systems engineer decides, "
                           "the instructor can override.",
                     "fr": "Tout membre de l'équipe peut déposer une demande. Le poste responsable donne son accord, "
                           "l'ingénieur système décide, l'instructeur peut passer outre."}}


async def markers(study_id: str) -> list[dict[str, Any]]:
    """Gate and baseline markers for the plots: one per baseline saved (``gate_baselines``),
    whether or not the register was sampling at the time."""
    out: list[dict[str, Any]] = []
    try:
        from ..db.gate_baseline_repo import list_baselines
        for b in await list_baselines(study_id):
            gate = str(b["gate"])
            out.append({"ts": _iso(datetime.fromisoformat(b["created_at"])) if b.get("created_at") else None,
                        "gate": gate, "baseline_id": b["id"], "by": b.get("created_by") or "",
                        "kind": "change" if gate.startswith("chg:") else "gate",
                        "label": gate[4:] if gate.startswith("chg:") else gate.upper()})
    except Exception:  # noqa: BLE001
        logger.debug("register: baselines unavailable for %s", study_id, exc_info=True)
    seen = {m["baseline_id"] for m in out}
    for r in await rows(study_id):                          # markers of a seeded or imported history
        if r["marker"] and r["baseline_id"] and r["baseline_id"] not in seen:
            seen.add(r["baseline_id"])
            out.append({"ts": r["ts"], "gate": r["gate"], "baseline_id": r["baseline_id"], "by": r["actor_name"],
                        "kind": "change" if r["gate"].startswith("chg:") else "gate",
                        "label": r["gate"][4:] if r["gate"].startswith("chg:") else r["gate"].upper()})
    out.sort(key=lambda m: m["ts"] or "")
    return out


def _baseline_at(marks: list[dict[str, Any]], ts: str | None) -> dict[str, Any] | None:
    """The last gate or baseline saved at or before ``ts`` (``marks`` sorted by time)."""
    found = None
    for m in marks:
        if m["ts"] and ts and m["ts"] <= ts:
            found = m
    return {"gate": found["gate"], "label": found["label"], "baseline_id": found["baseline_id"]} if found else None


async def history(study_id: str, keys: list[str]) -> dict[str, Any]:
    """The time series of one or more parameters, with the gate and baseline markers.

    A point is a value the parameter took and when; the value holds until the next point (plot it
    as steps). ``value`` is null where the value became unknown. ``baseline`` names the last gate
    or baseline saved before the point (null before the first one): the phase the value belongs to."""
    marks = await markers(study_id)
    series = []
    for key in keys:
        e = entry(key)
        pts = [{"ts": r["ts"], "value": r["value"], "version": r["version"], "cause": r["cause"],
                "by": r["actor_name"], "seat": r["seat"], "request_id": r["request_id"], "note": r["note"],
                "source": r["source"], "baseline": _baseline_at(marks, r["ts"])}
               for r in await rows(study_id, key, markers=False)]
        series.append({"key": key, "name": e["name"], "unit": e.get("unit") or "", "kind": e.get("kind") or "",
                       "numeric": not is_text(e), "points": pts})
    return {"study_id": study_id, "series": series, "markers": marks}


async def detail(ctx: Any, key: str) -> dict[str, Any]:
    """One parameter: its entry of the list, every value it has had (newest first, with the
    request each came from), its baselines, and its requests, the rejected ones included."""
    e = entry(key)
    v = await view(ctx)
    p = next(x for x in v["parameters"] if x["key"] == key)
    log = await rows(ctx.study_id, key)
    reqs = await list_requests(ctx.study_id, key=key)
    by_id = {pc["id"]: pc for pc in reqs}
    marks = await markers(ctx.study_id)
    values = []
    for r in reversed([x for x in log if not x["marker"]]):
        pc = by_id.get(r["request_id"] or (r["data"] or {}).get("with_request") or "")
        values.append({"ts": r["ts"], "value": r["value"], "unit": r["unit"], "version": r["version"], "cause": r["cause"],
                       "by": r["actor_name"], "seat": r["seat"], "request_id": r["request_id"],
                       "baseline": _baseline_at(marks, r["ts"]),
                       "with_request": (r["data"] or {}).get("with_request") or "",
                       "request_title": (pc or {}).get("title") or "", "note": r["note"], "source": r["source"]})
    return {"study_id": ctx.study_id, "parameter": p, "description": e.get("description") or None,
            "values": values,
            "baselines": [{"ts": r["ts"], "gate": r["gate"], "baseline_id": r["baseline_id"], "value": r["value"],
                           "version": r["version"], "by": r["actor_name"]} for r in log if r["marker"]],
            "requests": [request_view(pc, ctx) for pc in sorted(reqs, key=lambda x: x.get("created_at") or "", reverse=True)],
            "history": (await history(ctx.study_id, [key]))}


async def export(study_id: str, *, slow: bool = True, record: bool = True) -> dict[str, Any]:
    """The register as the tools site reads it ("mission values"), ``c2o.register.mission_values/1``.

    ``version`` counts every value recorded in the study so far: it rises whenever any registered
    value changes, so a reader can tell a newer export from an older one. Each parameter carries
    its own ``version`` (the n-th value it has had) and ``changed_at``."""
    study = _study(study_id)
    if record:
        await sample(study_id, slow=slow, attribute=True)
    cur = await current(study_id, slow=slow)
    log = await rows(study_id)
    last: dict[str, dict[str, Any]] = {}
    marks: dict[str, list[dict[str, Any]]] = {}
    for r in log:
        (marks.setdefault(r["key"], []).append(r) if r["marker"] else last.__setitem__(r["key"], r))
    params: dict[str, Any] = {}
    for e in entries():
        c, lv = cur.get(e["key"]) or {"value": None}, last.get(e["key"])
        status, base = _status(c["value"], marks.get(e["key"], []))
        params[e["key"]] = {
            "value": c["value"], "unit": e.get("unit") or "", "name": e["name"], "kind": e.get("kind") or "",
            "status": status if c["value"] is not None else "unknown", "baseline": (base or {}).get("gate") or None,
            "version": lv["version"] if lv else 0, "changed_at": lv["ts"] if lv else None,
            "source": e["source"]["kind"], "owner": e["owner"]}
    return {"schema": EXPORT_SCHEMA, "study": {"id": study_id, "name": getattr(study, "name", "") or ""},
            "exported_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "version": sum(1 for r in log if not r["marker"]),
            "parameters": params}


# ═══════════════════════════════════════════════════════════════════════
# Back-fill from what the study already recorded
# ═══════════════════════════════════════════════════════════════════════

def _from_baseline(snapshot: dict[str, Any]) -> dict[str, Any]:
    """The registered values a gate baseline froze, as far as its snapshot holds them: the mission
    definition fields, and the mass roll-up and form factor recomputed from its element list.
    The power, data, inertia and typed values are not in a baseline snapshot."""
    out: dict[str, Any] = {}
    req = snapshot.get("requirements_model") or {}
    ru: dict[str, Any] = {}
    els = [e for e in snapshot.get("elements") or [] if isinstance(e, dict) and not e.get("deleted_at")]
    if els:
        try:
            from .rollup import rollup_elements
            gate = str(snapshot.get("gate") or "") or None
            ru = rollup_elements(els, gate=None if (gate or "").startswith("chg:") else gate,
                                 target_mass_kg=req.get("target_mass_kg")).as_dict()
        except Exception:  # noqa: BLE001
            logger.debug("register back-fill: roll-up of a baseline failed", exc_info=True)
            ru = {}
    has_units = bool((ru.get("mass") or {}).get("units"))
    for e in entries():
        src = e["source"]
        if src["kind"] == "mission":
            out[e["key"]] = _clean(_dig(req, src["path"]), is_text(e))
        elif has_units and src["kind"] == "key_number" and str(src["path"]).startswith("mass."):
            out[e["key"]] = _clean(_dig(ru, src["path"]), False)
        elif has_units and src["kind"] == "rollup" and src["path"] == "form_factor" \
                and ru.get("form_factor_source") not in ("unknown", "mass_estimate"):
            out[e["key"]] = _clean(ru.get("form_factor"), True)
    return {k: v for k, v in out.items() if v is not None}


async def backfill(study_id: str) -> dict[str, Any]:
    """Fill the log of a study that has none from the baselines it already saved.

    Sound: each saved baseline (``gate_baselines``) holds the mission definition and the element
    list at that moment, so the mission values and the mass roll-up of that moment are recorded
    with the baseline's date and a marker. Not back-filled: the values between baselines, and
    power, data, inertia and typed values (no stored row holds them at a past time: the edit
    trail records single fields, not the state the roll-up needs). Runs once: a study that
    already has samples is left alone."""
    from ..db.engine import get_session_factory
    from ..db.gate_baseline_repo import get_baseline, list_baselines
    from ..db.models_register import RegisterSampleRow as R
    _study(study_id)
    if await rows(study_id):
        return {"baselines": 0, "samples": 0, "skipped": "the study already has a log"}
    by_key = {e["key"]: e for e in entries()}
    last: dict[str, Any] = {}
    version: dict[str, int] = {}
    new: list[Any] = []
    n_base = 0
    try:
        baselines = await list_baselines(study_id)
    except Exception:  # noqa: BLE001
        baselines = []
    for b in baselines:
        full = await get_baseline(b["id"])
        vals = _from_baseline((full or {}).get("snapshot") or {})
        if not vals:
            continue
        n_base += 1
        when = _naive(datetime.fromisoformat(b["created_at"])) if b.get("created_at") else _naive(None)
        for key, v in vals.items():
            e = by_key[key]
            text = is_text(e)
            if key not in last or not _same(last[key], v):
                version[key] = version.get(key, 0) + 1
                last[key] = v
                new.append(R(id=uuid.uuid4().hex[:24], study_id=study_id, key=key, ts=when, version=version[key],
                             marker=False, value_num=None if text else v, value_text=v if text else None,
                             unit=e.get("unit") or "", source=e["source"]["kind"], cause="backfill",
                             actor_name=b.get("created_by") or "", gate=str(b["gate"])[:32], baseline_id=b["id"],
                             note="from the saved baseline"))
            new.append(R(id=uuid.uuid4().hex[:24], study_id=study_id, key=key, ts=when, version=version[key],
                         marker=True, value_num=None if text else v, value_text=v if text else None,
                         unit=e.get("unit") or "", source=e["source"]["kind"], cause="baseline",
                         actor_name=b.get("created_by") or "", gate=str(b["gate"])[:32], baseline_id=b["id"]))
    if new:
        async with get_session_factory()() as s:
            s.add_all(new)
            await s.commit()
    return {"baselines": n_base, "samples": sum(1 for r in new if not r.marker)}


__all__ = ["EXPORT_SCHEMA", "RegisterError", "agree_request", "apply_value", "backfill", "current", "decide_request",
           "detail", "entries", "entry", "export", "history", "list_requests", "load", "mark_baseline", "note_mutation",
           "raise_request", "request_state", "request_view", "rows", "sample", "view", "withdraw_request"]
