"""Classes, people, design roles, operations teams: checking and the views each caller gets.

Pure functions over the class document of CLASS_REGISTRY.md §3.1. They return new documents and
raise :class:`Invalid` with a code the API returns.
"""
from __future__ import annotations

import copy
import re

from . import catalog, usernames

LANGS = ("en", "fr")
LEVELS = ("ug", "grad")
PERSON_STATUS = ("active", "withdrawn")
ACCOUNT_STATES = ("none", "prepared", "active", "suspended", "missing", "error")
ACCESS = ("edit", "view", "none")
#: The teaching team of a class (CLASS_REGISTRY.md §2): an instructor or a teaching assistant runs a
#: session (today's plan, who is where, start points, failure scenarios, prepared sets) without the
#: owner's rights over accounts, class lists, the timetable or the platform. Both roles have the same
#: rights today; the label is what students and the pages show.
STAFF_ROLES = ("instructor", "ta")
CLASS_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,59}$")
PID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,79}$")
EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,}$")


class Invalid(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _t(v, n=120) -> str:
    return re.sub(r"[\x00-\x1f\x7f]", "", str(v or "")).strip()[:n]


def new_class(cid: str, title_en: str, title_fr: str = "", *, starts: str = "", ends: str = "") -> dict:
    cid = _t(cid, 60).lower()
    if not CLASS_ID_RE.match(cid):
        raise Invalid("bad-class-id", "class id: 2-60 lower-case letters, digits and dashes")
    if not _t(title_en):
        raise Invalid("bad-title", "the class needs a title")
    return {
        "c2o_registry": 1, "kind": "class", "rev": 0, "id": cid,
        "title": {"en": _t(title_en, 160), "fr": _t(title_fr or title_en, 160)},
        "term": {"starts": _t(starts, 10), "ends": _t(ends, 10)},
        "state": "active", "people": [], "missions": [],
        "design": {"mission": None, "preset": "9", "optional": [], "roles": {k: [] for k in catalog.roles_for("9")}},
        "teams": {t: {"members": []} for t in catalog.TEAMS},
        "ops": {t: {p: {"operators": [], "observers": []} for p in catalog.POSITIONS} for t in catalog.TEAMS},
        "access": {"missions": {}, "sim": {"configs": ["eosat1"], "start_points": ["cold"] + list(catalog.CARD_BREAKPOINTS),
                                           "outside_slot": "view"}},
        "staff": [], "settings": {"week": None},
    }


def ids(cls: dict, *, active_only: bool = False) -> list[str]:
    return [p["id"] for p in cls.get("people") or [] if not active_only or p.get("status") == "active"]


def person(cls: dict, pid: str) -> dict | None:
    return next((p for p in cls.get("people") or [] if p["id"] == pid), None)


def by_account(cls: dict, account: str) -> dict | None:
    a = (account or "").lower()
    return next((p for p in cls.get("people") or [] if (p.get("account") or "").lower() == a), None)


def check_person(raw: dict, *, domain: str) -> dict:
    given, family = _t(raw.get("given")), _t(raw.get("family"))
    if not given or not family:
        raise Invalid("bad-name", "given and family names are required")
    lang = _t(raw.get("lang") or "en", 2).lower()
    level = _t(raw.get("level") or "ug", 4).lower()
    if lang not in LANGS:
        raise Invalid("bad-lang", "language must be en or fr")
    if level not in LEVELS:
        raise Invalid("bad-level", "level must be ug or grad")
    contact = _t(raw.get("contact"), 254)
    if contact and not EMAIL_RE.match(contact):
        raise Invalid("bad-contact", "the contact address is not an e-mail address")
    acct = _t(raw.get("account"), 254).lower()
    if acct:
        if "@" not in acct:
            acct = f"{acct}@{domain}"
        if not acct.endswith("@" + domain) or not usernames.valid_local(acct.split("@")[0]):
            raise Invalid("bad-account", f"the account must be a name @{domain}")
    status = _t(raw.get("status") or "active", 12)
    if status not in PERSON_STATUS:
        raise Invalid("bad-status", "status must be active or withdrawn")
    return {"given": given, "family": family, "lang": lang, "level": level, "contact": contact.lower(),
            "account": acct, "status": status}


def add_person(cls: dict, raw: dict, *, domain: str, taken: set[str]) -> dict:
    """Add one person (account made if none given). Returns the new person."""
    p = check_person(raw, domain=domain)
    if not p["account"]:
        p["account"] = usernames.make(p["given"], p["family"], taken, domain=domain)
        if not p["account"]:
            raise Invalid("needs-account", "this name has no Latin letters: give the account name by hand")
    if p["account"].split("@")[0] in usernames.RESERVED:
        raise Invalid("reserved", f"{p['account']} is reserved")
    if any((q.get("account") or "").lower() == p["account"] for q in cls["people"]):
        raise Invalid("exists", f"{p['account']} is already in this class")
    pid = usernames.person_id(p["account"])
    if person(cls, pid):
        raise Invalid("exists", f"{pid} is already in this class")
    entry = {"id": pid, **p, "account_state": "none", "twosv": None}
    cls["people"].append(entry)
    taken.add(p["account"])
    return entry


def edit_person(cls: dict, pid: str, raw: dict, *, domain: str) -> dict:
    cur = person(cls, pid)
    if cur is None:
        raise Invalid("not-found", "no such person in this class")
    merged = {**cur, **{k: v for k, v in raw.items() if k in ("given", "family", "lang", "level", "contact", "status", "account")}}
    p = check_person(merged, domain=domain)
    if p["account"] != cur.get("account") and cur.get("account_state") in ("active", "suspended", "prepared"):
        raise Invalid("account-fixed", "the account already exists or is in a batch; it cannot be renamed here")
    if p["account"] != cur.get("account") and any(
            (q.get("account") or "") == p["account"] for q in cls["people"] if q["id"] != pid):
        raise Invalid("exists", f"{p['account']} is already in this class")
    cur.update(p)
    return cur


def remove_person(cls: dict, pid: str) -> dict:
    """Take a person out of the class and of every role, team and position."""
    cur = person(cls, pid)
    if cur is None:
        raise Invalid("not-found", "no such person in this class")
    cls["people"] = [p for p in cls["people"] if p["id"] != pid]
    for k, v in (cls["design"].get("roles") or {}).items():
        cls["design"]["roles"][k] = [x for x in v if x != pid]
    for t in cls.get("teams") or {}:
        cls["teams"][t]["members"] = [x for x in cls["teams"][t]["members"] if x != pid]
    for t, pos in (cls.get("ops") or {}).items():
        for p, d in pos.items():
            d["operators"] = [x for x in d["operators"] if x != pid]
            d["observers"] = [x for x in d["observers"] if x != pid]
    return cur


def _id_list(v, known: set[str], where: str) -> list[str]:
    if not isinstance(v, list):
        raise Invalid("bad-body", f"{where}: a list of person ids")
    out = []
    for x in v:
        x = str(x)
        if x not in known:
            raise Invalid("unknown-person", f"{where}: unknown person {x!r}")
        if x not in out:
            out.append(x)
    return out


def set_design(cls: dict, body: dict) -> dict:
    """Replace the design role assignment. Body ``{role_key: [ids]}`` or ``{"preset", "optional",
    "roles", "mission"}``. A role missing from the body is emptied."""
    if not isinstance(body, dict):
        raise Invalid("bad-body", "an object")
    d = cls["design"]
    if "roles" in body or "preset" in body:
        preset = str(body.get("preset", d.get("preset") or "9"))
        optional = list(body.get("optional", d.get("optional") or []))
        roles = body.get("roles", {})
        mission = body.get("mission", d.get("mission"))
    else:
        preset, optional, roles, mission = d.get("preset") or "9", d.get("optional") or [], body, d.get("mission")
    if preset not in catalog.DESIGN_PRESETS:
        raise Invalid("bad-preset", "room size must be solo, 4, 6 or 9")
    bad = [o for o in optional if o not in catalog.OPTIONAL_ROLES]
    if bad:
        raise Invalid("bad-role", f"not an optional role: {bad[0]}")
    keys = catalog.roles_for(preset, optional)
    if not isinstance(roles, dict):
        raise Invalid("bad-body", "roles must be an object")
    known = set(ids(cls))
    out = {}
    for k in roles:
        if k not in keys:
            raise Invalid("bad-role", f"{k!r} is not a role in a room of {preset}")
    for k in keys:
        out[k] = _id_list(roles.get(k, []), known, k)
    if mission is not None and mission not in {m["id"] for m in cls.get("missions") or []}:
        raise Invalid("bad-mission", "unknown mission")
    cls["design"] = {"mission": mission, "preset": preset, "optional": optional, "roles": out}
    return out


def set_teams(cls: dict, body: dict) -> dict:
    known = set(ids(cls))
    if not isinstance(body, dict) or set(body) - set(catalog.TEAMS):
        raise Invalid("bad-team", "teams are garnet and grey")
    new = {t: _id_list(body.get(t, cls["teams"][t]["members"]), known, t) for t in catalog.TEAMS}
    both = set(new["garnet"]) & set(new["grey"])
    if both:
        raise Invalid("two-teams", f"{sorted(both)[0]} is in both teams")
    for t in catalog.TEAMS:
        cls["teams"][t]["members"] = new[t]
    return new


def set_ops(cls: dict, body: dict) -> dict:
    """Replace operators and observers. Operators join their team (and may not be in the other
    team); a team or position missing from the body keeps its current assignment."""
    if not isinstance(body, dict) or set(body) - set(catalog.TEAMS):
        raise Invalid("bad-team", "teams are garnet and grey")
    known = set(ids(cls))
    ops = copy.deepcopy(cls["ops"])
    for t, pos in body.items():
        if not isinstance(pos, dict) or set(pos) - set(catalog.POSITIONS):
            bad = sorted(set(pos) - set(catalog.POSITIONS)) if isinstance(pos, dict) else ["?"]
            raise Invalid("bad-position", f"unknown position {bad[0]!r}")
        for p, d in pos.items():
            if not isinstance(d, dict):
                raise Invalid("bad-body", f"{t}.{p}: an object with operators and observers")
            ops[t][p] = {"operators": _id_list(d.get("operators", []), known, f"{t}.{p}.operators"),
                         "observers": _id_list(d.get("observers", []), known, f"{t}.{p}.observers")}
    members = {t: list(cls["teams"][t]["members"]) for t in catalog.TEAMS}
    for t in catalog.TEAMS:
        other = next(o for o in catalog.TEAMS if o != t)
        for p in catalog.POSITIONS:
            for pid in ops[t][p]["operators"]:
                if pid in members[other] or any(pid in ops[other][q]["operators"] for q in catalog.POSITIONS):
                    raise Invalid("two-teams", f"{pid} operates for both teams")
                if pid not in members[t]:
                    members[t].append(pid)
                if pid in ops[t][p]["observers"]:
                    raise Invalid("operator-observer", f"{pid} cannot operate and observe the same position")
    cls["ops"] = ops
    for t in catalog.TEAMS:
        cls["teams"][t]["members"] = members[t]
    return ops


def set_missions(cls: dict, body: dict) -> dict:
    ms = body.get("missions", cls.get("missions") or [])
    if not isinstance(ms, list):
        raise Invalid("bad-body", "missions: a list")
    out, seen = [], set()
    for m in ms:
        mid = _t(m.get("id"), 40).lower()
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", mid) or mid in seen:
            raise Invalid("bad-mission", f"mission id {mid!r}: lower-case letters, digits, dashes, unique")
        seen.add(mid)
        title = m.get("title") or {}
        if isinstance(title, str):
            title = {"en": title, "fr": title}
        kind = m.get("kind") or "design"
        if kind not in ("design", "example"):
            raise Invalid("bad-mission", "mission kind: design or example")
        frm = m.get("from") or ("eosat1" if kind == "example" else "blank")
        if frm not in ("blank", "eosat1"):
            raise Invalid("bad-mission", "a mission starts blank or from eosat1")
        study = _t(m.get("spacecdf_study"), 80) or None
        out.append({"id": mid, "title": {"en": _t(title.get("en"), 160) or mid, "fr": _t(title.get("fr") or title.get("en"), 160) or mid},
                    "kind": kind, "from": frm, "spacecdf_study": study})
    acc = body.get("access", cls.get("access") or {})
    am = {}
    for mid, a in (acc.get("missions") or {}).items():
        if mid not in seen:
            continue
        cl = (a or {}).get("class", "view")
        if cl not in ACCESS:
            raise Invalid("bad-access", "access is edit, view or none")
        teams = {t: v for t, v in ((a or {}).get("teams") or {}).items() if t in catalog.TEAMS and v in ACCESS}
        am[mid] = {"class": cl, **({"teams": teams} if teams else {})}
    for mid in seen - set(am):
        am[mid] = {"class": "view"}
    sim = acc.get("sim") or cls.get("access", {}).get("sim") or {}
    outside = sim.get("outside_slot", "view")
    if outside not in ("view", "blocked"):
        raise Invalid("bad-access", "outside a slot: view or blocked")
    cfgs = [c for c in sim.get("configs") or [] if re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,59}", str(c))]
    sps = [str(s) for s in sim.get("start_points") or [] if re.fullmatch(r"[A-Za-z0-9._ -]{1,120}", str(s))]
    cls["missions"] = out
    cls["access"] = {"missions": am, "sim": {"configs": cfgs, "start_points": sps, "outside_slot": outside}}
    if cls["design"].get("mission") not in seen:
        cls["design"]["mission"] = next((m["id"] for m in out if m["kind"] == "design"), None)
    return cls["access"]


# ── teaching team and settings ─────────────────────────────────────────

def staff_role(cls: dict, account: str | None) -> str | None:
    """``instructor`` or ``ta`` when the account is in the class's teaching team, else None."""
    a = (account or "").lower()
    if not a:
        return None
    return next((m.get("role") for m in cls.get("staff") or [] if (m.get("account") or "").lower() == a), None)


def set_staff(cls: dict, body, *, domain: str) -> list[dict]:
    """Replace the teaching team: ``[{"account", "given", "family", "role"}]``. Accounts are
    ``name@<domain>``; a student of the class cannot also be on its teaching team."""
    items = body.get("staff") if isinstance(body, dict) else body
    if not isinstance(items, list):
        raise Invalid("bad-body", "staff: a list")
    out, seen = [], set()
    students = {(p.get("account") or "").lower() for p in cls.get("people") or [] if p.get("status") == "active"}
    for m in items[:20]:
        if not isinstance(m, dict):
            raise Invalid("bad-body", "each member of the teaching team is an object")
        acct = _t(m.get("account"), 254).lower()
        if acct and "@" not in acct:
            acct = f"{acct}@{domain}"
        if not acct.endswith("@" + domain) or not usernames.valid_local(acct.split("@")[0]):
            raise Invalid("bad-account", f"the account must be a name @{domain}")
        if acct in seen:
            raise Invalid("exists", f"{acct} is listed twice")
        if acct in students:
            raise Invalid("student", f"{acct} is a student of this class")
        role = _t(m.get("role") or "instructor", 12)
        if role not in STAFF_ROLES:
            raise Invalid("bad-role", "role: instructor or ta")
        given, family = _t(m.get("given")), _t(m.get("family"))
        if not given or not family:
            raise Invalid("bad-name", "given and family names are required")
        seen.add(acct)
        out.append({"account": acct, "given": given, "family": family, "role": role})
    cls["staff"] = out
    return out


def course_week(cls: dict, today) -> int | None:
    """The course week in force: the pinned week of the settings, else the week of the term the
    date falls in (week 1 is the week of the first day; a break week counts with the week before
    it, so reading week shows 5). None before the term."""
    from datetime import date as _date, timedelta as _td
    pinned = (cls.get("settings") or {}).get("week")
    if isinstance(pinned, int) and 1 <= pinned <= 20:
        return pinned
    starts = (cls.get("term") or {}).get("starts") or ""
    try:
        d0 = _date.fromisoformat(starts)
    except ValueError:
        return None
    if today < d0:
        return None
    breaks = [_date.fromisoformat(b) for b in (cls.get("settings") or {}).get("breaks") or []
              if isinstance(b, str) and len(b) == 10]
    monday0 = d0 - _td(days=d0.weekday())
    weeks = (today - monday0).days // 7 + 1
    monday = today - _td(days=today.weekday())
    skipped = sum(1 for b in breaks if monday0 <= b - _td(days=b.weekday()) <= monday)
    return max(1, weeks - skipped)


def set_settings(cls: dict, body: dict) -> dict:
    """``week``: a pinned course week (1-20) or null for the calendar's; ``breaks``: the Mondays of
    weeks without class (reading week, Easter), so the calendar's count skips them."""
    if not isinstance(body, dict):
        raise Invalid("bad-body", "an object")
    cur = dict(cls.get("settings") or {"week": None})
    if "week" in body:
        w = body["week"]
        if w in (None, "", 0):
            cur["week"] = None
        else:
            try:
                w = int(w)
            except (TypeError, ValueError):
                raise Invalid("bad-week", "week: a number from 1 to 20, or empty") from None
            if not 1 <= w <= 20:
                raise Invalid("bad-week", "week: a number from 1 to 20, or empty")
            cur["week"] = w
    if "breaks" in body:
        bs = body["breaks"] or []
        if not isinstance(bs, list):
            raise Invalid("bad-body", "breaks: a list of dates")
        out = []
        for b in bs[:10]:
            b = _t(b, 10)
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", b):
                raise Invalid("bad-date", "breaks: dates YYYY-MM-DD")
            out.append(b)
        cur["breaks"] = sorted(set(out))
    cls["settings"] = cur
    return cur


# ── views ──────────────────────────────────────────────────────────────

def team_of(cls: dict, pid: str) -> str | None:
    return next((t for t in catalog.TEAMS if pid in (cls.get("teams") or {}).get(t, {}).get("members", [])), None)


def mission_access(cls: dict, mid: str, team: str | None) -> str:
    a = (cls.get("access") or {}).get("missions", {}).get(mid) or {"class": "view"}
    if team and team in (a.get("teams") or {}):
        return a["teams"][team]
    return a.get("class", "view")


def roles_of(cls: dict, pid: str) -> list[str]:
    return [k for k, v in (cls.get("design") or {}).get("roles", {}).items() if pid in v]


def positions_of(cls: dict, pid: str) -> dict:
    op, ob = [], []
    for t, pos in (cls.get("ops") or {}).items():
        for p in catalog.POSITIONS:
            d = pos.get(p) or {}
            if pid in d.get("operators", []):
                op.append({"team": t, "position": p})
            if pid in d.get("observers", []):
                ob.append({"team": t, "position": p})
    return {"operator": op, "observer": ob}


def for_instructor(cls: dict) -> dict:
    """Everything but the contact addresses."""
    d = copy.deepcopy(cls)
    d.setdefault("staged", {})
    for p in d.get("people") or []:
        p.pop("contact", None)
    return d


def for_member(cls: dict, pid: str) -> dict:
    """What a student of the class sees: names of classmates, roles and teams, their own access."""
    team = team_of(cls, pid)
    return {
        "id": cls["id"], "title": cls["title"], "term": cls.get("term"), "state": cls.get("state"),
        "people": [{"id": p["id"], "given": p["given"], "family": p["family"]}
                   for p in cls.get("people") or [] if p.get("status") == "active"],
        "missions": [{**m, "access": mission_access(cls, m["id"], team)} for m in cls.get("missions") or []
                     if mission_access(cls, m["id"], team) != "none"],
        "design": copy.deepcopy(cls.get("design")),
        "teams": {t: list(v.get("members", [])) for t, v in (cls.get("teams") or {}).items()},
        "ops": copy.deepcopy(cls.get("ops")),
        # the teaching team by name and role (no accounts), and the course week
        "staff": [{"given": m["given"], "family": m["family"], "role": m["role"]} for m in cls.get("staff") or []],
        "settings": {"week": (cls.get("settings") or {}).get("week")},
    }


def for_staff(cls: dict) -> dict:
    """What the teaching team sees of its own class: the instructors' view without the account
    states and 2-step verification flags (accounts are the owner's)."""
    d = for_instructor(cls)
    for p in d.get("people") or []:
        p.pop("account_state", None)
        p.pop("twosv", None)
    return d


# ── prepared sets: role and team assignments made ahead, applied in one action ──

STAGE_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")


def stage(cls: dict, name: str, body: dict) -> dict:
    """Keep a prepared assignment (design roles, teams, ops; any of them) under ``name``.
    It is checked now against the roster, exactly as applying it would be."""
    if not STAGE_RE.match(name or ""):
        raise Invalid("bad-name", "a prepared set's name: lower-case letters, digits and dashes")
    if not isinstance(body, dict) or not ({"design", "teams", "ops"} & set(body)):
        raise Invalid("bad-body", "a prepared set holds design, teams or ops")
    trial = copy.deepcopy(cls)
    entry = {"title": _t(body.get("title") or name, 120)}
    if "design" in body:
        set_design(trial, body["design"])
        entry["design"] = copy.deepcopy(trial["design"])
    if "teams" in body:
        entry["teams"] = set_teams(trial, body["teams"])
    if "ops" in body:
        set_ops(trial, body["ops"])
        entry["ops"] = copy.deepcopy(trial["ops"])
        entry["teams"] = {t: list(trial["teams"][t]["members"]) for t in catalog.TEAMS}
    cls.setdefault("staged", {})[name] = entry
    return entry


def apply_stage(cls: dict, name: str) -> dict:
    entry = (cls.get("staged") or {}).get(name)
    if entry is None:
        raise Invalid("not-found", "no such prepared set")
    if "design" in entry:
        set_design(cls, {k: v for k, v in entry["design"].items()})
    if "teams" in entry:
        set_teams(cls, entry["teams"])
    if "ops" in entry:
        set_ops(cls, entry["ops"])
    return entry
