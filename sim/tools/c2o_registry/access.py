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


def teaching(snap: dict, account: str | None) -> dict[str, str]:
    """{class id: "instructor" | "ta"} for every active class whose teaching team lists the account."""
    out = {}
    for cls in snap["classes"].values():
        r = model.staff_role(cls, account)
        if r and cls.get("state", "active") == "active":
            out[cls["id"]] = r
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
    staff = teaching(snap, account) if account else {}
    for cls in snap["classes"].values():
        if cls["id"] in member_ids or (not instructor and cls["id"] not in staff):
            continue
        classes.append({"id": cls["id"], "title": cls["title"], "state": cls.get("state", "active"),
                        "role": staff.get(cls["id"], "instructor"), "team": None,
                        "missions": [{"id": m["id"], "access": "edit"} for m in cls.get("missions") or []],
                        "design": {"mission": (cls.get("design") or {}).get("mission"), "roles": []},
                        "ops": {"operator": [], "observer": []}})
    return {"account": account or None, "instructor": bool(instructor), "person": person, "classes": classes,
            "teaching": sorted(staff)}


def _relevant(p: timetable.Placed, mem: dict[str, dict], instructor: bool, snap: dict,
              staff: dict | None = None) -> bool:
    s = p.slot
    if instructor or s["class"] in (staff or {}):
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
    ps = timetable.placed(snap["timetable"].get("slots") or [], zone, drafts=True)
    if instructor:
        return ps
    staff = teaching(snap, account) if account else {}
    mem = {cls["id"]: p for cls, p in memberships(snap, account or "")}
    # the teaching team sees every slot of its classes, drafts and preparation included
    return [p for p in ps if p.slot["class"] in staff
            or (not p.slot.get("draft") and p.slot["audience"] != "instructors" and p.slot["class"] in mem)]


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
    if model.staff_role(snap["classes"].get(s["class"]) or {}, account):
        # the teaching team watches every screen; it acts on the simulator from the instructor
        # view of the welcome page (/teach), not from a console position
        return {**res, "may_view": True, "as": "viewer", "reason": "staff"}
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
    plan = (sim.get("console") or {}) if s["audience"] != "team" else {}

    def on_console(position: str) -> list[str]:
        """Teams commanding one position: the slot's console plan, else the slot's default."""
        return [plan[position]] if plan.get(position) in catalog.TEAMS else commanding

    ops = [x for x in pos["operator"] if x["team"] in on_console(x["position"])]
    # per position: operator where my team flies it; observer where I observe the flying team, or
    # where my own position is flown by the other team (as the mission-control crew code does)
    seats = [{**x, "role": "operator"} for x in ops]
    for x in pos["operator"]:
        if plan and x not in ops and x["position"] in plan:     # a mixed crew: my position flown by the other team
            seats += [{"team": t, "position": x["position"], "role": "observer", "own": x["team"]}
                      for t in on_console(x["position"])]
    seats += [{**x, "role": "observer"} for x in pos["observer"] if x["team"] in on_console(x["position"])]
    seen, uniq = set(), []
    for x in seats:
        k = (x["team"], x["position"], x["role"])
        if k not in seen and not (x["role"] == "observer" and any(o["position"] == x["position"] for o in ops)):
            seen.add(k)
            uniq.append(x)
    if ops:
        return {**res, "may_view": True, "may_command": True, "as": "operator", "positions": ops, "seats": uniq}
    obs = [x for x in pos["observer"] if x["team"] in on_console(x["position"])]
    if obs or uniq:
        return {**res, "may_view": True, "as": "observer", "positions": obs or [{"team": x["team"], "position": x["position"]} for x in uniq],
                "seats": uniq, "reason": "observing-team"}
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
    staff = teaching(snap, account) if account else {}
    mine = [p for p in mine if _relevant(p, mem, instructor, snap, staff)]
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
    def v(p):          # the teaching team's fields only for the teaching team of that slot's class
        return timetable.view(p, at, staff=instructor or p.slot["class"] in staff)
    return {
        "at": tz.utc_iso(at), "time_zone": snap.get("time_zone"),
        "slot": v(cur[0]) if cur else None,
        "next": v(nxt[0]) if nxt else None,
        "open": {"design": bool(serving), "tools": bool(serving), "sim": bool(link_up)},
        "sim": sim_rights(snap, account, instructor=instructor, at=at, link_up=link_up),
        "stopping": stopping,
    }
