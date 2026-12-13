"""The owner's landing page (``/admin/today``): today's slots and what needs attention.

Pure apart from reading the store. Every item is ``{"level": "warn" | "info", "code", ...}`` with
the values the page needs to write the sentence in English or French; the page holds the words.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from . import catalog, controller, model, timetable, tz

STALE_REPORT = timedelta(minutes=20)
LOOKAHEAD = timedelta(days=14)


def clock_changes(zone, start: datetime, days: int = 14) -> list[str]:
    """The local dates in the next ``days`` on which the clocks change (offset at noon differs
    from the day before)."""
    out = []
    d0 = start.astimezone(zone).date()
    prev = tz.local(d0.isoformat(), "12:00", zone).utcoffset()
    for i in range(1, days + 1):
        d = d0 + timedelta(days=i)
        off = tz.local(d.isoformat(), "12:00", zone).utcoffset()
        if off != prev:
            out.append(d.isoformat())
        prev = off
    return out


def today(snap: dict, store, *, at: datetime, link_up: bool) -> dict:
    zone = tz.zone(snap.get("time_zone"))
    ps = timetable.placed(snap["timetable"].get("slots") or [], zone)
    live = [p for p in ps if not p.slot.get("draft")]
    local_day = at.astimezone(zone).date()
    picks = store.picks()
    agent_state = store.get_json("agent_state.json", {}) or {}
    loaded = agent_state.get("loaded") or {}
    items: list[dict] = []

    # the controller
    status = store.controller_status()
    ctl = store.merged_control()
    plan = controller.plan(ps, at, ctl)
    if status is None:
        items.append({"level": "info", "code": "controller-silent"})
    else:
        try:
            age = at - tz.parse(status.get("at"))
        except (TypeError, ValueError):
            age = None
        if age is not None and age > STALE_REPORT:
            items.append({"level": "warn", "code": "controller-stale", "at": status.get("at")})
        for w in status.get("warnings") or []:
            items.append({"level": "warn", "code": "controller-warning", "warning": w})
    for k in ("up", "down"):
        if ctl.get(k):
            items.append({"level": "info", "code": f"override-{k}", "until": (ctl[k] or {}).get("until")})
    if ctl.get("paused"):
        items.append({"level": "warn", "code": "controller-paused"})
    if ctl.get("extend"):
        items.append({"level": "info", "code": "extended", "until": (ctl["extend"] or {}).get("until")})

    # the next two weeks of the timetable
    soon = [p for p in ps if at - timedelta(hours=1) <= p.start <= at + LOOKAHEAD]
    drafts = [p for p in soon if p.slot.get("draft")]
    if drafts:
        items.append({"level": "info", "code": "drafts", "n": len(drafts), "first": drafts[0].slot["date"]})
    bps = {b["name"]: b for b in catalog.known_breakpoints(None if store.read_only else store.root)}
    listed_ever = bool((store.get_json("sim_breakpoints.json", {}) or {}).get("read_at"))
    for p in soon:
        if p.slot["kind"] != "sim" or p.slot.get("draft"):
            continue
        st = (p.slot.get("sim") or {}).get("start") or {}
        b = bps.get(st.get("name") or "")
        if st.get("type") == "breakpoint" and b and b.get("kind") == "course" and b.get("built") is False:
            items.append({"level": "warn", "code": "breakpoint-not-built", "slot": p.id, "name": st["name"],
                          "date": p.slot["date"]})
        if st.get("type") == "breakpoint" and st.get("name") and st["name"] not in bps and listed_ever:
            items.append({"level": "warn", "code": "breakpoint-unknown", "slot": p.id, "name": st["name"],
                          "date": p.slot["date"]})
        sim = p.slot.get("sim") or {}
        if p.slot["audience"] == "class" and sim.get("on_console") and not picks.get(p.id):
            items.append({"level": "info", "code": "no-pick", "slot": p.id, "date": p.slot["date"]})
    if not listed_ever and any(p.slot["kind"] == "sim" for p in soon if not p.slot.get("draft")):
        items.append({"level": "info", "code": "breakpoints-never-read"})
    for d in clock_changes(zone, at):
        items.append({"level": "info", "code": "clock-change", "date": d})

    # today's agent work
    for p in live:
        if p.start.astimezone(zone).date() == local_day and p.slot["kind"] == "sim":
            rec = loaded.get(p.id)
            if rec and not rec.get("ok"):
                items.append({"level": "warn", "code": "load-failed", "slot": p.id, "name": rec.get("name")})

    # people and accounts, per active class
    classes = []
    for cls in snap["classes"].values():
        if cls.get("state", "active") != "active":
            continue
        people = [p for p in cls.get("people") or [] if p.get("status") == "active"]
        cnt = {s: sum(1 for p in people if p.get("account_state") == s) for s in model.ACCOUNT_STATES}
        no_2sv = sum(1 for p in people if p.get("account_state") == "active" and p.get("twosv") is False)
        in_role = {pid for v in (cls.get("design") or {}).get("roles", {}).values() for pid in v}
        in_team = {pid for t in (cls.get("teams") or {}).values() for pid in t.get("members", [])}
        cid = cls["id"]
        for code, n in (("no-account", cnt["none"] + cnt["error"]), ("batch-waiting", cnt["prepared"]),
                        ("account-missing", cnt["missing"]), ("no-2sv", no_2sv)):
            if n:
                items.append({"level": "warn" if code in ("account-missing", "no-2sv") else "info",
                              "code": code, "class": cid, "n": n})
        cls_sim_soon = any(p.slot["class"] == cid and p.slot["kind"] == "sim" and not p.slot.get("draft")
                           for p in soon)
        no_team = [p["id"] for p in people if p["id"] not in in_team]
        if cls_sim_soon and no_team:
            items.append({"level": "info", "code": "no-team", "class": cid, "n": len(no_team)})
        no_role = [p["id"] for p in people if p["id"] not in in_role]
        if no_role and people:
            items.append({"level": "info", "code": "no-role", "class": cid, "n": len(no_role)})
        classes.append({"id": cid, "title": cls["title"], "people": len(people),
                        "week": model.course_week(cls, local_day), "staff": len(cls.get("staff") or [])})

    todays = [timetable.view(p, at, staff=True) for p in ps if p.start.astimezone(zone).date() == local_day]
    nxt = next((timetable.view(p, at, staff=True) for p in live if p.start > at), None)
    return {
        "at": tz.utc_iso(at), "time_zone": snap.get("time_zone"), "date": local_day.isoformat(),
        "today": todays, "next": nxt, "classes": classes,
        "wanted": {k: "on" if v else "off" for k, v in plan["wanted"].items()},
        "actual": (status or {}).get("actual") or {}, "controller_at": (status or {}).get("at"),
        "ground_off_at": tz.utc_iso(plan["ground_off_at"]) if plan["ground_off_at"] else None,
        "link_up": link_up,
        "control": {k: v for k, v in ctl.items() if k not in ("c2o_registry", "kind")},
        "attention": items,
    }
