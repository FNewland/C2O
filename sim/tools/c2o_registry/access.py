"""What one account sees and may do: ``/api/registry/me`` and ``/api/registry/now``.

Pure functions over a registry snapshot ``{"classes": {id: class}, "timetable": {...},
"time_zone": ...}`` (the store builds it). The slot rules follow workflow §7.1-7.2 and
CLASS_REGISTRY.md §4.1.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from . import catalog, controller, model, timetable, tz


def memberships(snap: dict, account: str) -> list[tuple[dict, dict]]:
    """(class, person) for every class whose roster has this account, active people only."""
    out = []
    for cls in snap["classes"].values():
        p = model.by_account(cls, account)
        if p is not None and p.get("status") == "active":
            out.append((cls, p))
    return out


def me(snap: dict, account: str | None, *, instructor: bool) -> dict:
    account = (account or "").lower()
    mem = memberships(snap, account) if account else []
    person = None
    if mem:
        p = mem[0][1]
        person = {k: p[k] for k in ("id", "given", "family", "lang", "level")}
    classes = []
    member_ids = set()
    for cls, p in mem:
        member_ids.add(cls["id"])
        team = model.team_of(cls, p["id"])
        classes.append({
            "id": cls["id"], "title": cls["title"], "state": cls.get("state", "active"), "role": "student",
            "team": team,
            "missions": [{"id": m["id"], "access": model.mission_access(cls, m["id"], team)}
                         for m in cls.get("missions") or [] if model.mission_access(cls, m["id"], team) != "none"],
            "design": {"mission": (cls.get("design") or {}).get("mission"), "roles": model.roles_of(cls, p["id"])},
            "ops": model.positions_of(cls, p["id"]),
        })
    if instructor:
        for cls in snap["classes"].values():
            if cls["id"] in member_ids:
                continue
            classes.append({"id": cls["id"], "title": cls["title"], "state": cls.get("state", "active"),
                            "role": "instructor", "team": None,
                            "missions": [{"id": m["id"], "access": "edit"} for m in cls.get("missions") or []],
                            "design": {"mission": (cls.get("design") or {}).get("mission"), "roles": []},
                            "ops": {"operator": [], "observer": []}})
    return {"account": account or None, "instructor": bool(instructor), "person": person, "classes": classes}


def _relevant(p: timetable.Placed, mem: dict[str, dict], instructor: bool, snap: dict) -> bool:
    s = p.slot
    if instructor:
        return True
    if s["audience"] == "instructors" or s["class"] not in mem:
        return False
    if s["audience"] == "team":
        cls = snap["classes"].get(s["class"])
        return cls is not None and model.team_of(cls, mem[s["class"]]["id"]) == s["team"]
    return True


def visible_slots(snap: dict, account: str | None, *, instructor: bool) -> list[timetable.Placed]:
    """Every slot this account may see in the timetable: their classes' slots, not the
    instructors' preparation (instructors see everything)."""
    zone = tz.zone(snap.get("time_zone"))
    ps = timetable.placed(snap["timetable"].get("slots") or [], zone, drafts=instructor)
    if instructor:
        return ps
    mem = {cls["id"]: p for cls, p in memberships(snap, account or "")}
    return [p for p in ps if p.slot["audience"] != "instructors" and p.slot["class"] in mem]


def sim_rights(snap: dict, account: str | None, *, instructor: bool, at: datetime, link_up: bool) -> dict:
    """Who may view and command on the simulator hosts now (workflow §7.2)."""
    zone = tz.zone(snap.get("time_zone"))
    ps = timetable.placed(snap["timetable"].get("slots") or [], zone, drafts=False)
    cur = next((p for p in timetable.current(ps, at) if p.slot["kind"] == "sim"), None)
    res = {"may_view": False, "may_command": False, "as": "none", "positions": [], "reason": None}
    if instructor:
        return {**res, "may_view": True, "may_command": True, "as": "instructor"}
    mem = {cls["id"]: (cls, p) for cls, p in memberships(snap, account or "")}
    if cur is None:
        # the simulator runs outside a slot only by hand (c2o up): class members follow their
        # class's "outside_slot" setting, read-only at most
        if link_up and any(c.get("access", {}).get("sim", {}).get("outside_slot", "view") == "view"
                           for c, _ in mem.values()):
            return {**res, "may_view": True, "as": "viewer", "reason": "no-slot"}
        return {**res, "reason": "no-slot"}
    s = cur.slot
    others_view = (s.get("sim") or {}).get("others", "view") == "view"
    if s["audience"] == "instructors":
        return {**res, "reason": "instructors-only"}
    if s["class"] not in mem:
        return {**res, "may_view": others_view and bool(mem), "as": "viewer" if others_view and mem else "none",
                "reason": "not-in-class"}
    cls, p = mem[s["class"]]
    pos = model.positions_of(cls, p["id"])
    team = model.team_of(cls, p["id"])
    sim = s.get("sim") or {}
    if s["audience"] == "team":
        commanding = [s["team"]]
    elif sim.get("on_console"):
        commanding = [sim["on_console"]]
    else:
        commanding = list(catalog.TEAMS)                  # walkthroughs: both teams command
    ops = [x for x in pos["operator"] if x["team"] in commanding]
    if ops:
        return {**res, "may_view": True, "may_command": True, "as": "operator", "positions": ops}
    obs = [x for x in pos["observer"] if x["team"] in commanding]
    if obs:
        return {**res, "may_view": True, "as": "observer", "positions": obs, "reason": "observing-team"}
    if s["audience"] == "class":
        # in the class session but not commanding: the observing team, or someone without a position
        reason = "observing-team" if team and team not in commanding else "no-position"
        return {**res, "may_view": True, "as": "viewer", "reason": reason}
    return {**res, "may_view": others_view, "as": "viewer" if others_view else "none", "reason": "not-in-slot"}


def now(snap: dict, account: str | None, *, instructor: bool, at: datetime, link_up: bool,
        serving: bool = True, control: dict | None = None) -> dict:
    zone = tz.zone(snap.get("time_zone"))
    mine = visible_slots(snap, account, instructor=instructor)
    mem = {cls["id"]: p for cls, p in memberships(snap, account or "")}
    mine = [p for p in mine if _relevant(p, mem, instructor, snap)]
    mine = [p for p in mine if not p.slot.get("draft")]
    cur = timetable.current(mine, at)
    cur.sort(key=lambda p: (p.slot["kind"] != "sim", p.start))
    nxt = timetable.upcoming(mine, at)
    all_ps = timetable.placed(snap["timetable"].get("slots") or [], zone)
    plan = controller.plan(all_ps, at, control or {})
    stop_at = plan.get("ground_off_at")
    stopping = None
    if stop_at is not None and serving and stop_at - at <= timedelta(hours=3):
        stopping = {"at": tz.utc_iso(stop_at), "in_s": max(0, int((stop_at - at).total_seconds()))}
    return {
        "at": tz.utc_iso(at), "time_zone": snap.get("time_zone"),
        "slot": timetable.view(cur[0], at) if cur else None,
        "next": timetable.view(nxt[0], at) if nxt else None,
        "open": {"design": bool(serving), "tools": bool(serving), "sim": bool(link_up)},
        "sim": sim_rights(snap, account, instructor=instructor, at=at, link_up=link_up),
        "stopping": stopping,
    }
