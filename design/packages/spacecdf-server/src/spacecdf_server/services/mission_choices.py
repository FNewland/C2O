"""The three early mission choices (WP6, winter 2027): spacecraft type, orbit type, launch option.

``configs/mission_choices.yaml`` holds the options and the supporting material shown on the
create-mission page (explanation, what the choice affects later, textbook section, video, where
it can be changed again). The values live in one place, ``study.requirements``
(``spacecraft_class``, ``orbit.orbit_type``, ``launch_option``), and are written only through
``services.mission_definition.apply_mission_patch``; every analysis reads them from there, and
its inputs hash makes the runs made with the old value come back ``stale``.

``snapshot`` / ``record_changes`` turn a before/after pair into decision-log entries, so a change
made from any screen (the create-mission page, the mission definition editor, the orbit trade's
Apply, a proposal accepted by the owning role) lands in the decision log with the person and role.
"""
from __future__ import annotations

import functools
import os
from pathlib import Path
from typing import Any

import yaml

KEYS = ("spacecraft_class", "orbit_type", "launch_option")


def _file() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        c = parent / "configs" / "mission_choices.yaml"
        if c.is_file():
            return c
    raise FileNotFoundError("configs/mission_choices.yaml not found")


@functools.lru_cache(maxsize=1)
def load() -> dict[str, Any]:
    return yaml.safe_load(_file().read_text(encoding="utf-8")) or {}


def public_base() -> str:
    return (os.environ.get("SPACECDF_PUBLIC_BASE") or "https://c2o.live").rstrip("/")


def choice(key: str) -> dict[str, Any] | None:
    return next((c for c in load().get("choices") or [] if c["key"] == key), None)


def option(key: str, value: str | None) -> dict[str, Any] | None:
    c = choice(key)
    if c is None or value is None:
        return None
    return next((o for o in c.get("options") or [] if o["value"] == str(value)), None)


def _book_link(b: dict[str, Any]) -> dict[str, Any]:
    base = public_base()
    return {**b, "url": {"en": f"{base}/books/", "fr": f"{base}/fr/books/"},
            "cite": {"en": f"Concurrent Spacecraft Design, §{b['section']}",
                     "fr": f"Conception concourante d’engins spatiaux, §{b['section']}"}}


def _video_link(v: dict[str, Any]) -> dict[str, Any]:
    base = public_base()
    slug = str(v["id"]).lower()
    return {**v, "url": {"en": f"{base}/videos/{slug}/", "fr": f"{base}/fr/videos/{slug}/"}}


def public() -> dict[str, Any]:
    """The choices with their links resolved, for the create-mission page."""
    out = []
    for c in load().get("choices") or []:
        out.append({**c, "book": [_book_link(b) for b in c.get("book") or []],
                    "videos": [_video_link(v) for v in c.get("videos") or []]})
    return {"choices": out, "later": load().get("later") or []}


def snapshot(requirements: Any) -> dict[str, Any]:
    """The three choices from a study's requirements (model or dict)."""
    req = requirements.model_dump(mode="json") if hasattr(requirements, "model_dump") else dict(requirements or {})
    orbit = req.get("orbit") or {}
    return {"spacecraft_class": req.get("spacecraft_class"), "orbit_type": orbit.get("orbit_type"),
            "launch_option": req.get("launch_option")}


def label(key: str, value: Any, lang: str = "en") -> str:
    o = option(key, value)
    if o:
        return (o.get("label") or {}).get(lang) or str(value)
    return "—" if value in (None, "") else str(value)


def patch_for(key: str, value: str, current_orbit: dict[str, Any] | None = None) -> dict[str, Any]:
    """The PATCH /mission body that sets one choice. A new orbit type brings that family's
    starting altitude, inclination and LTAN (the orbit trade refines them at mission level)."""
    if key == "spacecraft_class":
        return {"spacecraft_class": value}
    if key == "launch_option":
        return {"launch_option": value}
    if key == "orbit_type":
        o = option("orbit_type", value) or {}
        orbit = {"orbit_type": value, **{k: v for k, v in (o.get("orbit") or {}).items()}}
        if value == "sso":
            orbit["auto_inclination"] = True
        return {"orbit": orbit}
    raise ValueError(f"unknown choice {key}")


def validate(key: str, value: Any) -> None:
    if key not in KEYS:
        raise ValueError(f"choice must be one of {', '.join(KEYS)}")
    if option(key, value) is None:
        c = choice(key) or {}
        raise ValueError(f"{key} must be one of {', '.join(o['value'] for o in c.get('options') or [])}")


def compatible(values: dict[str, Any]) -> list[str]:
    """Plain warnings when the launch option does not reach the orbit type."""
    o = option("launch_option", values.get("launch_option"))
    ot = values.get("orbit_type")
    if o and ot and o.get("orbits") and ot not in o["orbits"]:
        return [f"launch option {values.get('launch_option')} does not usually reach a {str(ot).upper()} orbit"]
    return []


async def record_changes(study_id: str, before: dict[str, Any], after: dict[str, Any], *, person: Any,
                         seat_id: str, rationale: str = "", source: str = "", ai_use: str = "",
                         alternatives: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """One decision-log entry per changed choice (person, role, level ``mission``)."""
    from ..seats import decision_log as dl
    out = []
    for key in KEYS:
        if before.get(key) == after.get(key):
            continue
        c = choice(key) or {}
        alts = alternatives if alternatives is not None else [
            {"name": label(key, o["value"]), "chosen": o["value"] == after.get(key) or None}
            for o in c.get("options") or []]
        entry = await dl.add_entry(study_id, person=person, seat_id=seat_id, kind="mission_choice",
                                   subject=(c.get("label") or {}).get("en", key),
                                   choice=label(key, after.get(key)),
                                   alternatives=alts, rationale=rationale, level="mission", ai_use=ai_use,
                                   links=[{"label": "Mission definition", "where": "trace:mission-need"}],
                                   data={"key": key, "from": before.get(key), "to": after.get(key),
                                         "from_label": label(key, before.get(key)), "source": source},
                                   decision_id=f"CHOICE-{key.upper()}")
        out.append(entry)
    return out
