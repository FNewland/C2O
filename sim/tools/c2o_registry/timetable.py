"""Timetable slots: checking, placing in time, copying, importing.

A slot is stored with a date and wall-clock start and end in the timetable's time zone
(CLASS_REGISTRY.md §3.2). Everything here is pure: no files, no clock (``now`` is passed in).
"""
from __future__ import annotations

import copy
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Iterable

from . import catalog, tz

KINDS = ("class", "open-lab", "sim")
RUNS = ("design", "tools", "sim")
AUDIENCES = ("class", "team", "instructors")
START_TYPES = ("cold", "breakpoint", "saved")
OTHERS = ("view", "blocked")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,79}$")
HHMM_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


class SlotError(ValueError):
    def __init__(self, code: str, message: str, slot: str = ""):
        super().__init__(message)
        self.code, self.slot = code, slot


@dataclass(frozen=True)
class Placed:
    """A slot with its absolute start and end."""
    slot: dict
    start: datetime
    end: datetime

    @property
    def id(self) -> str:
        return self.slot["id"]


def _text(v, n=200) -> str:
    return str(v or "").strip()[:n]


def normalise(raw: dict, *, classes: dict[str, dict] | None = None) -> dict:
    """A checked copy of one slot, or SlotError. ``classes``: id -> class (to check class and
    team names; None skips that check)."""
    if not isinstance(raw, dict):
        raise SlotError("bad-slot", "a slot must be an object")
    s = {}
    sid = _text(raw.get("id"), 80).lower()
    if not ID_RE.match(sid):
        raise SlotError("bad-id", "slot id: lower-case letters, digits, dot, dash, underscore", sid)
    s["id"] = sid
    try:
        d = date.fromisoformat(_text(raw.get("date"), 10))
    except ValueError:
        raise SlotError("bad-date", "date must be YYYY-MM-DD", sid) from None
    s["date"] = d.isoformat()
    for k in ("start", "end"):
        v = _text(raw.get(k), 5)
        if len(v) == 4 and v[1] == ":":
            v = "0" + v
        if not HHMM_RE.match(v):
            raise SlotError("bad-time", f"{k} must be HH:MM (24 h)", sid)
        s[k] = v
    if s["end"] <= s["start"]:
        raise SlotError("bad-time", "the end must be later the same day than the start", sid)
    kind = _text(raw.get("kind"), 20)
    if kind not in KINDS:
        raise SlotError("bad-kind", "kind must be class, open-lab or sim", sid)
    s["kind"] = kind
    s["class"] = _text(raw.get("class"), 80)
    if classes is not None and s["class"] not in classes:
        raise SlotError("bad-class", f"unknown class {s['class']!r}", sid)
    team = raw.get("team") or None
    if team is not None and team not in catalog.TEAMS:
        raise SlotError("bad-team", "team must be garnet, grey or empty", sid)
    s["team"] = team
    aud = _text(raw.get("audience") or ("team" if team else "class"), 20)
    if aud not in AUDIENCES:
        raise SlotError("bad-audience", "audience must be class, team or instructors", sid)
    if aud == "team" and not team:
        raise SlotError("bad-audience", "a team slot needs a team", sid)
    s["audience"] = aud
    runs = raw.get("runs")
    if runs is None:
        runs = ["design", "tools", "sim"] if kind == "sim" else ["design", "tools"]
    runs = [r for r in RUNS if r in set(runs)]
    if kind == "sim" and "sim" not in runs:
        runs.append("sim")
    if kind != "sim" and "sim" in runs:
        raise SlotError("bad-runs", "only a sim slot runs the simulator", sid)
    if not runs:
        raise SlotError("bad-runs", "a slot must run something", sid)
    s["runs"] = runs
    title = raw.get("title") or {}
    if isinstance(title, str):
        title = {"en": title, "fr": title}
    s["title"] = {"en": _text(title.get("en"), 160), "fr": _text(title.get("fr") or title.get("en"), 160)}
    if kind == "sim":
        sim = raw.get("sim") or {}
        start = sim.get("start") or {"type": "cold"}
        if isinstance(start, str):
            start = {"type": "cold"} if start == "cold" else {"type": "breakpoint", "name": start}
        st = _text(start.get("type") or "cold", 20)
        if st not in START_TYPES:
            raise SlotError("bad-start", "start type must be cold, breakpoint or saved", sid)
        name = _text(start.get("name"), 120) or None
        if st != "cold" and not name:
            raise SlotError("bad-start", "a breakpoint start needs a name", sid)
        if name and not re.fullmatch(r"[A-Za-z0-9._ -]{1,120}", name):
            raise SlotError("bad-start", "breakpoint names: letters, digits, dot, dash, underscore, space", sid)
        cfg = _text(sim.get("config") or "eosat1", 60)
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,59}", cfg):
            raise SlotError("bad-config", "configuration name: lower-case letters, digits, dash, underscore", sid)
        others = _text(sim.get("others") or "view", 10)
        if others not in OTHERS:
            raise SlotError("bad-others", "others must be view or blocked", sid)
        on, obs = sim.get("on_console") or None, sim.get("observing") or None
        for t in (on, obs):
            if t is not None and t not in catalog.TEAMS:
                raise SlotError("bad-team", "on_console and observing take garnet, grey or nothing", sid)
        if on and on == obs:
            raise SlotError("bad-team", "one team cannot be on console and observing", sid)
        scen = _text(sim.get("scenario"), 80) or None
        also = []
        for b in sim.get("also") or []:
            b = _text(b, 120)
            if b and re.fullmatch(r"[A-Za-z0-9._ -]{1,120}", b) and b not in also:
                also.append(b)
        # per-position console plan (week 9's mixed crew): {position: team}; a position not listed
        # follows on_console (or both teams). Read by mission control as the starting plan.
        console = {}
        for pos, team in (sim.get("console") or {}).items():
            if not team:
                continue
            if pos not in catalog.POSITIONS:
                raise SlotError("bad-position", f"console plan: unknown position {pos}", sid)
            if team not in catalog.TEAMS:
                raise SlotError("bad-team", "console plan: each position takes garnet or grey", sid)
            console[pos] = team
        # hold: freeze the simulator right after the agent loads the start point, until the
        # instructor starts it (class sessions); a team's practice slot runs on from the load
        hold = sim.get("hold")
        hold = (aud == "class") if hold is None else bool(hold)
        s["sim"] = {"config": cfg, "start": {"type": st, "name": name if st != "cold" else None},
                    "scenario": scen, "voice": bool(sim.get("voice", True)),
                    "on_console": on, "observing": obs, "others": others, "also": also[:20], "hold": hold}
        if console:
            s["sim"]["console"] = {k: console[k] for k in catalog.POSITIONS if k in console}
    note = _text(raw.get("note"), 400)
    if note:
        s["note"] = note
    if raw.get("draft"):
        s["draft"] = True          # proposed: shown to instructors only, ignored by the controller
    return s


def place(slot: dict, zone) -> Placed:
    return Placed(slot, tz.local(slot["date"], slot["start"], zone), tz.local(slot["date"], slot["end"], zone))


def placed(slots: Iterable[dict], zone, *, drafts: bool = True) -> list[Placed]:
    """Slots placed in time. ``drafts=False`` leaves out proposed slots (the controller, the
    access rules and students never see them)."""
    return sorted((place(s, zone) for s in slots if drafts or not s.get("draft")), key=lambda p: (p.start, p.id))


def check_all(slots: list[dict], zone, *, classes: dict[str, dict] | None = None) -> list[dict]:
    """Normalise every slot; unique ids; no two sim slots overlap (one simulator)."""
    out, seen = [], set()
    for raw in slots:
        s = normalise(raw, classes=classes)
        if s["id"] in seen:
            raise SlotError("duplicate-id", f"two slots have the id {s['id']}", s["id"])
        seen.add(s["id"])
        out.append(s)
    sims = [p for p in placed(out, zone) if p.slot["kind"] == "sim" and not p.slot.get("draft")]
    for a, b in zip(sims, sims[1:]):
        if b.start < a.end:
            raise SlotError("overlap", f"simulator slots {a.id} and {b.id} overlap: one simulator", b.id)
    return sorted(out, key=lambda s: (s["date"], s["start"], s["id"]))


#: Fields of a slot's ``sim`` block that only the teaching team receives. ``scenario`` names the
#: training scenario the slot starts with; for a graded simulation it would tell the observed team
#: what is coming. (The instructor's private pick of failures is not in the slot at all: it is kept
#: in its own file, store.picks, and only the teaching team's routes read it.)
STAFF_ONLY_SIM = ("scenario",)


def hold_of(slot: dict) -> bool:
    """Whether the agent freezes the simulator after loading this slot's start point: the slot's
    ``sim.hold``, else on for a class session and off for a team's practice."""
    h = (slot.get("sim") or {}).get("hold")
    return (slot.get("audience") == "class") if h is None else bool(h)


def saved_name(class_id: str, slot_id: str) -> str:
    """The breakpoint the registry agent saves at the end of a sim slot (and a later slot may
    start from): ``<class>-<slot>-end``."""
    return f"{class_id}-{slot_id}-end"[:100]


def view(p: Placed, now: datetime | None = None, *, staff: bool = False) -> dict:
    """A slot as the API returns it: the stored fields plus ISO start and end and a state.
    ``staff=False`` (the default, and every student's answer) leaves out the teaching team's
    fields (STAFF_ONLY_SIM)."""
    d = copy.deepcopy(p.slot)
    if not staff and isinstance(d.get("sim"), dict):
        for k in STAFF_ONLY_SIM:
            d["sim"].pop(k, None)
    d["starts_at"], d["ends_at"] = tz.iso(p.start), tz.iso(p.end)
    if now is not None:
        d["state"] = "past" if p.end <= now else ("now" if p.start <= now else "later")
    return d


def in_range(ps: list[Placed], start: datetime | None, end: datetime | None) -> list[Placed]:
    return [p for p in ps if (start is None or p.end > start) and (end is None or p.start < end)]


def current(ps: list[Placed], now: datetime) -> list[Placed]:
    return [p for p in ps if p.start <= now < p.end]


def upcoming(ps: list[Placed], now: datetime) -> list[Placed]:
    return [p for p in ps if p.start > now]


def week_monday(d: date) -> date:
    return d - timedelta(days=d.weekday())


def copy_slot(slot: dict, to_date: date, taken_ids: set[str]) -> dict:
    """The same slot on another date, same wall-clock times, a new id."""
    new = copy.deepcopy(slot)
    new["date"] = to_date.isoformat()
    base = re.sub(r"-?\d{4}-\d{2}-\d{2}$", "", slot["id"]) or "slot"
    nid = f"{base}-{to_date.isoformat()}"[:80]
    n = 2
    while nid in taken_ids:
        nid = f"{base}-{to_date.isoformat()}-{n}"[:80]
        n += 1
    new["id"] = nid
    taken_ids.add(nid)
    return new


def copy_week(slots: list[dict], week_of: date, to_weeks: list[date]) -> list[dict]:
    """Copies of every slot in the week of ``week_of`` into each week in ``to_weeks``, same
    weekday and wall-clock time."""
    src_monday = week_monday(week_of)
    src = [s for s in slots if week_monday(date.fromisoformat(s["date"])) == src_monday]
    taken = {s["id"] for s in slots}
    out = []
    for w in to_weeks:
        dst_monday = week_monday(w)
        if dst_monday == src_monday:
            continue
        for s in src:
            delta = date.fromisoformat(s["date"]) - src_monday
            out.append(copy_slot(s, dst_monday + delta, taken))
    return out


# ── WP1's schedule.yaml ────────────────────────────────────────────────

def _local_parts(value: str, zone) -> tuple[str, str]:
    dt = tz.parse(value).astimezone(zone)
    return dt.date().isoformat(), dt.strftime("%H:%M")


def from_schedule(doc: dict, class_id: str | None = None, zone=None) -> list[dict]:
    """Slots from WP1's ``design/docs/orbit_north/winter2027/schedule.yaml``.

    Its shape (2026-12-11): ``course.class_id`` and ``course.timezone``; ``weeks[]`` with
    ``week``, ``class: {date, start, end}``, ``theme: {en, fr}`` and ``platform.slots[]``, each
    ``{kind, start, end (ISO with offset), team: all|garnet|grey, running: [...], sim: {config,
    breakpoint, scenario, ...}, note, proposed}``. A sim slot at class time with one team named
    is the class session with that team on console and the other observing (weeks 10 and 11);
    a slot on another day with a team is that team's practice. ``proposed`` slots come in with
    "Proposed:" in their note. Returns unchecked slots (``check_all`` checks them)."""
    course = doc.get("course") or {}
    class_id = class_id or str(course.get("class_id") or "")
    zone = zone or tz.zone(course.get("timezone") or tz.DEFAULT_TZ)
    out: list[dict] = []
    used: set[str] = set()
    for w in doc.get("weeks") or []:
        if not isinstance(w, dict):
            continue
        n = int(w.get("week") or 0)
        cls = w.get("class") if isinstance(w.get("class"), dict) else {}
        class_day = str(cls.get("date") or "")
        class_start = _local_parts(cls["start"], zone)[1] if cls.get("start") else "17:30"
        theme = w.get("theme") or {}
        if isinstance(theme, str):
            theme = {"en": theme, "fr": theme}
        for s in ((w.get("platform") or {}).get("slots") or []):
            if not isinstance(s, dict) or not s.get("start") or not s.get("end"):
                continue
            day, start = _local_parts(s["start"], zone)
            _, end = _local_parts(s["end"], zone)
            kind = str(s.get("kind") or "class")
            team = s.get("team")
            team = None if team in (None, "all", "") else str(team)
            at_class = day == class_day and start == class_start and kind in ("class", "sim")
            slot = {"date": day, "start": start, "end": end, "kind": kind, "class": class_id,
                    "runs": list(s.get("running") or [])}
            if kind == "sim" and "sim" not in slot["runs"]:
                slot["runs"].append("sim")
            sim = s.get("sim") if isinstance(s.get("sim"), dict) else {}
            on_console = observing = None
            if at_class:
                sid = f"w{n:02d}-class"
                slot.update(team=None, audience="class",
                            title={"en": f"Week {n}: {theme.get('en', '')}".rstrip(": "),
                                   "fr": f"Semaine {n} : {theme.get('fr') or theme.get('en', '')}".rstrip(" :")})
                if team:
                    on_console = team
                    observing = next((t for t in catalog.TEAMS if t != team), None)
            elif kind == "open-lab":
                sid = f"lab-{day}" + (f"-{team}" if team else "")
                slot.update(team=team, audience="team" if team else "class",
                            title={"en": "Open lab", "fr": "Atelier libre"})
            else:
                sid = f"{kind}-{day}" + (f"-{team}" if team else "")
                if team:
                    tl = catalog.TEAMS.get(team, (team, team))
                    slot.update(team=team, audience="team",
                                title={"en": f"Team practice: {tl[0]}", "fr": f"Entraînement d’équipe : {tl[1]}"})
                    on_console = team
                else:
                    slot.update(team=None, audience="class", title={"en": "Session", "fr": "Séance"})
            base, k = sid, 2
            while sid in used:
                sid, k = f"{base}-{k}", k + 1
            used.add(sid)
            slot["id"] = sid
            if kind == "sim":
                bp = sim.get("breakpoint") or (sim.get("start") if isinstance(sim.get("start"), str) else None)
                if sim.get("start_saved"):
                    # a later slot starts from the end state the agent saved after an earlier one
                    # (weeks 10 and 11, practice 2: the class session's end)
                    start = {"type": "saved", "name": saved_name(class_id, str(sim["start_saved"]))}
                elif bp and bp != "cold":
                    start = {"type": "breakpoint", "name": bp}
                else:
                    start = {"type": "cold"}
                # failures, failures_menu and any pick of contingencies are never imported: the
                # instructor's choice is kept on the server only (SIM_SESSIONS_SCHEDULE_PATCH §4)
                slot["sim"] = {"config": sim.get("config") or "eosat1",
                               "start": start,
                               "scenario": sim.get("scenario"), "voice": True,
                               "on_console": on_console, "observing": observing, "others": "view",
                               "also": [b for b in sim.get("further_breakpoints") or [] if isinstance(b, str)]}
            note = str(s.get("note") or "").strip()
            if s.get("proposed"):
                note = ("Proposed: " + note).strip()
                slot["draft"] = True
            if note:
                slot["note"] = note[:400]
            out.append(slot)
    return out
