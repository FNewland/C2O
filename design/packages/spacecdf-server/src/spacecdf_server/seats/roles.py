"""Roles in the room, separate from people (winter 2027, WP6).

The team-size preset ("solo", 4, 6, 7-9) now fixes the number of ROLES in the room. A role is
one group of the preset (``[team_leader, systems_engineer]`` in the 4- and 6-role presets, one
seat each in the 7-9 preset) plus the Customer and Observer roles every seat study has. Any
number of people hold a role; one person may hold several roles; the instructor (or, stand-alone
on a laptop, the session owner) can put everyone on the roster in one role in one action.

People who share a role work as one seat: the same permissions (ownership, review inbox,
pending changes), and every edit, decision, proposal and logbook entry is attributed to the
person, with the role (seat) beside it.

State added to the team document (``study_teams.state_json``), schema version 2:

``version``   2
``multi``     True: every seat takes any number of holders (the old ``exclusive`` flag of
              seats.yaml only applies to version-1 documents that were not migrated)
``roster``    {person_id: {id, name, verified, email, source}}: everyone known to the session
              (registry, typed by the owner, or seen in the study)
``owner``     {person_id, name, at}: who created the session (stand-alone assignment rights)
``self_claim`` True: a person may join a role themselves; False after a registry sync or when
              the instructor chooses "assigned roles only"
``level``     {current, by, at}: the level the team works at (mission … unit), for WP7's display
``registry``  {class_id, synced_at, url}: where the role assignments came from

``migrate_state`` upgrades a version-1 document in place (lazy, on first load).
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any

from . import config as cfg

STATE_VERSION = 2
LEVELS = ("mission", "segment", "system", "subsystem", "unit")
LEVEL_LABELS = {
    "mission": {"en": "Mission", "fr": "Mission"},
    "segment": {"en": "Segment", "fr": "Segment"},
    "system": {"en": "System (spacecraft)", "fr": "Système (engin spatial)"},
    "subsystem": {"en": "Subsystem", "fr": "Sous-système"},
    "unit": {"en": "Unit", "fr": "Équipement"},
}
#: element_type → level (ECSS product tree; assemblies, equipment and components are units)
ELEMENT_LEVEL = {"mission": "mission", "segment": "segment", "system": "system", "subsystem": "subsystem",
                 "assembly": "unit", "equipment": "unit", "component": "unit", "unit": "unit"}
#: requirement level → level (stakeholder needs belong to the mission level, interfaces to the system)
REQUIREMENT_LEVEL = {"stakeholder": "mission", "mission": "mission", "segment": "segment", "system": "system",
                     "subsystem": "subsystem", "interface": "system", "unit": "unit", "component": "unit",
                     "equipment": "unit"}
SHARED_ROLES = ("customer", "observer")


# ─── levels ──────────────────────────────────────────────────────────────────

def norm_level(value: Any, default: str | None = None) -> str | None:
    v = str(value or "").strip().lower()
    if v in LEVELS:
        return v
    if v in ELEMENT_LEVEL:
        return ELEMENT_LEVEL[v]
    if v in REQUIREMENT_LEVEL:
        return REQUIREMENT_LEVEL[v]
    if v in ("spacecraft", "space_segment_system"):
        return "system"
    return default


def level_index(level: str | None) -> int:
    return LEVELS.index(level) if level in LEVELS else -1


def level_above(level: str | None) -> str | None:
    i = level_index(level)
    return LEVELS[i - 1] if i > 0 else None


def element_level(element: dict[str, Any] | None) -> str | None:
    if not element:
        return None
    return ELEMENT_LEVEL.get(str(element.get("element_type") or "").lower())


def seat_level(seat_id: str | None) -> str | None:
    """The level a seat's own work sits at (catalogue decisions, rules, items without a level)."""
    if not seat_id:
        return None
    if seat_id in ("team_leader", "customer", "mission_analyst", "cost_engineer"):
        return "mission"
    k = cfg.kind(seat_id)
    if k == "systems":
        return "system"
    if k == "domain":
        return "subsystem"
    return None


def level_matches(item_level: str | None, level: str | None, mode: str = "exact") -> bool:
    """``exact``: same level; ``upto``: the level and the levels above it (what a team working
    at that level still sees); an item with no level is shown everywhere."""
    if not level or not item_level:
        return True
    if mode == "upto":
        return level_index(item_level) <= level_index(level)
    return item_level == level


# ─── roles ───────────────────────────────────────────────────────────────────

def role_key(group: list[str]) -> str:
    return "+".join(group)


def roles(state: dict[str, Any]) -> list[dict[str, Any]]:
    """The roles of a seat study: the preset groups, then Customer and Observer."""
    out = []
    for g in state.get("groups") or []:
        out.append({"key": role_key(g), "seats": list(g), "kind": cfg.kind(g[0]),
                    "label": {lang: " + ".join(cfg.label(s)[lang] for s in g) for lang in ("en", "fr")}})
    for sid in SHARED_ROLES:
        if not any(sid in r["seats"] for r in out):
            out.append({"key": sid, "seats": [sid], "kind": cfg.kind(sid), "label": cfg.label(sid)})
    return out


def find_role(state: dict[str, Any], key: str) -> dict[str, Any] | None:
    """A role by its key, or by any one of its seats (registry role keys may be seat ids)."""
    rs = roles(state)
    hit = next((r for r in rs if r["key"] == key), None)
    if hit:
        return hit
    return next((r for r in rs if key in r["seats"]), None)


def role_of_seat(state: dict[str, Any], seat_id: str | None) -> dict[str, Any] | None:
    if not seat_id:
        return None
    return next((r for r in roles(state) if seat_id in r["seats"]), None)


def is_exclusive(state: dict[str, Any], seat_id: str) -> bool:
    """Version-2 (multi) studies: no seat is exclusive. Version-1 documents keep seats.yaml."""
    if state.get("multi"):
        return False
    return cfg.is_exclusive(seat_id)


def people_in_role(state: dict[str, Any], role: dict[str, Any]) -> list[dict[str, Any]]:
    """Everyone holding every seat of the role (a person holds a role when they hold its seats)."""
    hold = state.get("holdings") or {}
    first = hold.get(role["seats"][0]) or []
    out = []
    for h in first:
        if all(any(x["person_id"] == h["person_id"] for x in (hold.get(s) or [])) for s in role["seats"][1:]):
            out.append(h)
    return out


def roles_of_person(state: dict[str, Any], person_id: str) -> list[str]:
    return [r["key"] for r in roles(state)
            if any(h["person_id"] == person_id for h in people_in_role(state, r))]


# ─── people ──────────────────────────────────────────────────────────────────

def slug(text: str) -> str:
    t = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:48] or "person"


def name_key(name: str) -> str:
    return " ".join(slug(name).split("-"))


def person_entry(pid: str, name: str, *, verified: bool = False, email: str = "", source: str = "manual",
                 registry_id: str = "") -> dict[str, Any]:
    d = {"id": pid, "name": (name or pid)[:80], "verified": bool(verified), "email": email or "", "source": source}
    if registry_id:
        d["registry_id"] = registry_id
    return d


def roster_add(state: dict[str, Any], entry: dict[str, Any]) -> dict[str, Any]:
    roster = state.setdefault("roster", {})
    cur = roster.get(entry["id"])
    if cur:
        # a registry or verified entry is not downgraded by a later manual or seen one
        if cur.get("source") == "registry" and entry.get("source") != "registry":
            return cur
        cur.update({k: v for k, v in entry.items() if v not in (None, "")})
        return cur
    roster[entry["id"]] = dict(entry)
    return roster[entry["id"]]


def manual_person(name: str, email: str = "") -> dict[str, Any]:
    """A person typed by the session owner. With an account e-mail they are the IAP identity
    ``iap:<email>``; without one a ``name:<slug>`` placeholder that binds to the first laptop
    browser that joins with the same typed name (``bind_name_placeholder``)."""
    email = (email or "").strip().lower()
    if email:
        return person_entry(f"iap:{email}", name or email.split("@")[0], verified=True, email=email)
    return person_entry(f"name:{slug(name)}", name)


def holding(entry: dict[str, Any], assigned_by: str, now_iso: str) -> dict[str, Any]:
    return {"person_id": entry["id"], "name": entry.get("name") or entry["id"],
            "verified": bool(entry.get("verified")), "since": now_iso, "assigned_by": assigned_by}


def assign(state: dict[str, Any], role: dict[str, Any], entries: list[dict[str, Any]], mode: str,
           assigned_by: str, now_iso: str) -> dict[str, list[str]]:
    """Put people in a role. ``add`` keeps the people already there, ``replace`` makes the
    list exactly ``entries``, ``remove`` takes them out. Returns {added: [...], removed: [...]}."""
    hold = state.setdefault("holdings", {})
    ids = {e["id"] for e in entries}
    added: list[str] = []
    removed: list[str] = []
    for sid in role["seats"]:
        hs = hold.setdefault(sid, [])
        if mode in ("replace", "remove"):
            keep = []
            for h in hs:
                gone = (h["person_id"] in ids) if mode == "remove" else (h["person_id"] not in ids)
                if gone:
                    if h["person_id"] not in removed:
                        removed.append(h["person_id"])
                else:
                    keep.append(h)
            hs[:] = keep
        if mode in ("add", "replace"):
            for e in entries:
                if not any(h["person_id"] == e["id"] for h in hs):
                    hs.append(holding(e, assigned_by, now_iso))
                    if e["id"] not in added:
                        added.append(e["id"])
    for e in entries:
        roster_add(state, {**e, "source": e.get("source") or "manual"})
    # The active seat of someone who left every seat of the role falls back on the next read.
    act = state.get("active") or {}
    for pid in removed:
        if act.get(pid) in role["seats"]:
            act.pop(pid, None)
    return {"added": added, "removed": removed}


def bind_name_placeholder(state: dict[str, Any], person_id: str, name: str, verified: bool) -> bool:
    """Laptop mode: the owner typed "Ana Ruiz" in the roster before Ana's browser joined. When a
    browser with that typed name (and no seat yet) arrives, its id replaces the placeholder in
    the roster and in every holding. Returns True when something was bound."""
    if verified or not name or not person_id.startswith("local:"):
        return False
    key = f"name:{slug(name)}"
    roster = state.get("roster") or {}
    if key not in roster:
        return False
    entry = roster.pop(key)
    entry.update(id=person_id, source="manual")
    roster[person_id] = entry
    for hs in (state.get("holdings") or {}).values():
        for h in hs:
            if h["person_id"] == key:
                h["person_id"] = person_id
    act = state.get("active") or {}
    if key in act:
        act[person_id] = act.pop(key)
    return True


# ─── migration ───────────────────────────────────────────────────────────────

def migrate_state(state: dict[str, Any]) -> bool:
    """Version 1 → 2, in place. Returns True when the document changed.

    * ``multi`` on: the seats keep their holders, and more people may join each role;
    * every holder (and every person seen in the audit "hands") goes on the roster;
    * ``owner``: the first Team leader holder, if any (the instructor keeps every right);
    * ``self_claim`` stays on, so a team that organised itself keeps working the same way;
    * ``level``: mission.
    """
    if int(state.get("version") or 1) >= STATE_VERSION:
        return False
    state["version"] = STATE_VERSION
    state["multi"] = True
    state.setdefault("self_claim", True)
    state.setdefault("roster", {})
    for hs in (state.get("holdings") or {}).values():
        for h in hs:
            roster_add(state, person_entry(h["person_id"], h.get("name", ""), verified=bool(h.get("verified")),
                                           email=h["person_id"][4:] if h["person_id"].startswith("iap:") else "",
                                           source="seen"))
    if not state.get("owner"):
        tl = ((state.get("holdings") or {}).get("team_leader") or [])
        state["owner"] = ({"person_id": tl[0]["person_id"], "name": tl[0].get("name", ""), "at": tl[0].get("since")}
                          if tl else None)
    state.setdefault("level", {"current": "mission", "by": "", "at": None})
    return True


def new_state_defaults(state: dict[str, Any]) -> None:
    """A study created after WP6 starts at version 2."""
    state.setdefault("version", STATE_VERSION)
    state.setdefault("multi", True)
    state.setdefault("self_claim", True)
    state.setdefault("roster", {})
    state.setdefault("owner", None)
    state.setdefault("level", {"current": "mission", "by": "", "at": None})
