"""Operations crews from the class registry (WP5, winter 2027).

ARCHITECTURE §3 (docs/plan_2027-01): a class flies as two teams, Garnet and
Grey. Each team staffs the seven positions; a position takes one or more
operators and one or more observers (normally from the other team). The
class registry (``sim/tools/c2o_registry``, run by the welcome page on the
same ground VM) says who is what; this module turns that, the timetable slot
in force and the instructor's choices during the session into the seats of
one person:

    seat = {"team": "garnet", "position": "aocs", "role": "operator"}

Where the registry comes from
-----------------------------
The registry files sit in the ground workspace volume (``registry/``), which
the MCS mounts too. The MCS reads them (never writes) through the registry's
own pure functions (``c2o_registry.access``), so ``/api/registry/now`` and
the console agree on who may command. ``SMO_REGISTRY_FIXTURE`` (a fixture of
the shared shape) replaces the folder for tests and laptop trials, and
``SMO_REGISTRY_NOW`` fixes the clock as in the registry server.

Without a registry (a laptop, a stand-alone course) nothing here is used and
the seat board works as before: any person claims any free desk.

The rules
---------
* The slot in force decides who is in the room (``access.sim_rights``):
  instructors always; in a class slot every class member; in a team slot that
  team; outside a slot class members may watch, read-only, unless the class
  or the slot says ``blocked`` (or ``SMO_CREW_OUTSIDE_SLOT`` overrides it).
* **Console teams per position.** The slot names the team on console (week
  10: Garnet, week 11: Grey) or none (weeks 7 to 9: both teams command). The
  instructor narrows it during the session, per position or for all at
  once: in week 9 block E a mixed crew flies FD, TT&C and Payload from Grey
  and the other four positions from Garnet.
* A registered **operator** of (team, position) is an operator there while
  that team is on console at that position, and an observer of the same
  position while the other team flies it (week 7: "Grey observes at the
  matching position").
* A registered **observer** of (team, position) observes it while that team
  is on console there.
* **Commanding at a shared position** (``policy``): ``one`` (default) means
  one operator at a time holds the command key (the desk holder of
  ``seats.py``); the others see everything, prepare commands, acknowledge
  alarms, answer polls and keep notes, and ask for the key to send. ``any``
  lets every operator of the position send (practice).
* While the instructor has the class **paused** (the break in weeks 10 and
  11) nobody but an instructor sends a telecommand and nobody's desk times out.

Observer comments and the attributed journal of the session are kept in
``workspace/ops_sessions`` (see :class:`OpsSessions`) until a deletion date
stated on every export.
"""
from __future__ import annotations

import json
import logging
import os
import sys
import threading
import time
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Optional

logger = logging.getLogger(__name__)

TEAMS = ("garnet", "grey")
TEAM_LABELS = {"garnet": ("Garnet", "Grenat"), "grey": ("Grey", "Gris")}
ROLES = ("operator", "observer")
POLICIES = ("one", "any")
OUTSIDE = ("registry", "view", "blocked")
#: The five comment tags of the course pack (templates/observation_log.*.md).
TAGS = ("P", "C", "D", "T", "A")
TAG_LABELS = {
    "P": ("Procedure followed or departed from", "Procédure suivie ou écart"),
    "C": ("Communication on the loop", "Communication sur la boucle"),
    "D": ("A decision", "Une décision"),
    "T": ("Teamwork across positions", "Travail d’équipe entre postes"),
    "A": ("An anomaly noticed, missed or handled", "Une anomalie remarquée, manquée ou traitée"),
}
SESSION_MAX_AGE = timedelta(hours=8)          # the registry's own limit (controller.py)
CACHE_S = 5.0
MAX_COMMENTS_PER_PERSON = 400
TEXT_MAX = 1000


# ════════════════════════════════════════════════════ the registry ═══

def _registry_modules():
    """``c2o_registry`` (access, model, timetable, tz, store, catalog).

    It lives in ``sim/tools`` (the welcome page's folder), next to the
    packages in the image (/opt/smo/tools) and in a checkout."""
    try:
        import c2o_registry  # noqa: F401
    except ImportError:
        cands = []
        if os.environ.get("SMO_REGISTRY_CODE"):
            cands.append(Path(os.environ["SMO_REGISTRY_CODE"]))
        here = Path(__file__).resolve()
        if len(here.parents) > 4:
            cands.append(here.parents[4] / "tools")
        cands.append(Path.cwd() / "tools")
        for c in cands:
            if (c / "c2o_registry" / "access.py").is_file():
                sys.path.insert(0, str(c))
                break
        import c2o_registry  # noqa: F401  (ImportError propagates: no registry code)
    from c2o_registry import access, catalog, model, store, timetable, tz
    return {"access": access, "catalog": catalog, "model": model, "store": store,
            "timetable": timetable, "tz": tz}


class RegistrySource:
    """Read-only view of the class registry on this host."""

    def __init__(self, *, fixture: Optional[Path] = None, directory: Optional[Path] = None,
                 fixed_now: str = "", mods: Optional[dict] = None):
        self.mods = mods or _registry_modules()
        S = self.mods["store"].Store
        if fixture is not None:
            self.store = S.from_fixture(Path(fixture))
            self.kind = "fixture"
        else:
            self.store = S(Path(directory))
            self.kind = "directory"
        self.fixed_now = (fixed_now or "").strip()
        self._snap: tuple[float, Optional[dict]] = (0.0, None)
        self._ctl: tuple[float, dict] = (0.0, {})
        self._lock = threading.Lock()

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> Optional["RegistrySource"]:
        """The registry this MCS should read, or None (stand-alone)."""
        if str(env.get("SMO_CREW", "")).strip().lower() == "off":
            return None
        fx = str(env.get("SMO_REGISTRY_FIXTURE", "") or "").strip()
        now = str(env.get("SMO_REGISTRY_NOW", "") or "")
        try:
            if fx:
                if not Path(fx).is_file():
                    logger.warning("crew: SMO_REGISTRY_FIXTURE=%s is not a file: crews off", fx)
                    return None
                return cls(fixture=Path(fx), fixed_now=now)
            d = Path(str(env.get("SMO_REGISTRY_DIR", "") or "").strip() or "workspace/registry")
            if not (d / "classes").is_dir() or not any((d / "classes").glob("*.json")):
                return None
            return cls(directory=d, fixed_now=now)
        except ImportError:
            logger.warning("crew: the registry code (sim/tools/c2o_registry) is not importable: crews off")
            return None

    def now(self) -> datetime:
        if self.fixed_now:
            return self.mods["tz"].parse(self.fixed_now)
        return datetime.now(timezone.utc)

    def snapshot(self) -> dict:
        with self._lock:
            t, s = self._snap
            if s is None or time.monotonic() - t > CACHE_S:
                s = self.store.snapshot()
                self._snap = (time.monotonic(), s)
            return s

    def control(self) -> dict:
        if self.store.read_only:
            return {}
        with self._lock:
            t, c = self._ctl
            if time.monotonic() - t > CACHE_S:
                try:
                    c = self.store.merged_control() or {}
                except Exception as e:  # noqa: BLE001 -- a bad control file never stops the console
                    logger.debug("crew: control unreadable: %s", e)
                    c = {}
                self._ctl = (time.monotonic(), c)
            return c

    def refresh(self) -> None:
        with self._lock:
            self._snap = (0.0, None)
            self._ctl = (0.0, {})


# ════════════════════════════════════════════════════ resolution ═══

def _session_running(control: Mapping, at: datetime, tz) -> bool:
    s = (control or {}).get("session") or {}
    if not s.get("running"):
        return False
    try:
        return at - tz.parse(s.get("at")) < SESSION_MAX_AGE
    except Exception:  # noqa: BLE001 -- no time: believe it for this run
        return True


def slot_in_force(mods: dict, snap: dict, at: datetime, control: Mapping) -> tuple[Any, bool]:
    """(placed sim slot in force, overrun). A slot whose end has passed stays in force
    while the instructor has the session marked running (admin page), for up to 8 h."""
    tt, tz = mods["timetable"], mods["tz"]
    zone = tz.zone(snap.get("time_zone"))
    ps = [p for p in tt.placed((snap.get("timetable") or {}).get("slots") or [], zone, drafts=False)
          if p.slot.get("kind") == "sim"]
    cur = next(iter(tt.current(ps, at)), None)
    if cur is not None:
        return cur, False
    if _session_running(control, at, tz):
        done = [p for p in ps if p.end <= at and at - p.end < SESSION_MAX_AGE]
        if done:
            return done[-1], True
    return None, False


def default_console(slot: Optional[dict]) -> list[str]:
    """Teams on console by default in this slot (every position)."""
    if not slot:
        return list(TEAMS)
    sim = slot.get("sim") or {}
    if slot.get("audience") == "team" and slot.get("team") in TEAMS:
        return [slot["team"]]
    if sim.get("on_console") in TEAMS:
        return [sim["on_console"]]
    return list(TEAMS)


def effective_console(slot: Optional[dict], plan: Mapping, positions: list[str]) -> dict:
    """{position: [teams on console]}: the slot's default, then the slot's own console plan
    (``sim.console``: {position: team}, prepared in the timetable, e.g. week 9's mixed crew), then
    the instructor's live plan (kept only for the slot it was made in)."""
    base = default_console(slot)
    prepared = {} if slot is None or slot.get("audience") == "team" else ((slot.get("sim") or {}).get("console") or {})
    over = (plan or {}).get("console") or {}
    if slot is None or (plan or {}).get("slot") != slot.get("id"):
        over = {}
    out = {}
    for p in positions:
        v = over.get(p)
        if isinstance(v, list) and v:
            out[p] = [t for t in TEAMS if t in v]
        elif prepared.get(p) in TEAMS:
            out[p] = [prepared[p]]
        else:
            out[p] = list(base)
    return out


def seats_for(cls: dict, pid: str, console: Mapping[str, list[str]], positions: list[str],
              model) -> list[dict]:
    """Operator and observer seats of one person, operator seats first."""
    reg = model.positions_of(cls, pid)
    ops, obs = [], []
    for e in reg["operator"]:
        t, p = e["team"], e["position"]
        if p not in positions:
            continue
        on = console.get(p) or []
        if t in on:
            ops.append({"team": t, "position": p, "role": "operator"})
        else:
            for ot in on:               # the other team flies this position: watch it
                obs.append({"team": ot, "position": p, "role": "observer", "own": t})
    for e in reg["observer"]:
        t, p = e["team"], e["position"]
        if p in positions and t in (console.get(p) or []):
            obs.append({"team": t, "position": p, "role": "observer"})
    op_pos = {s["position"] for s in ops}
    seen, out = set(), []
    for s in ops + [o for o in obs if o["position"] not in op_pos]:
        k = (s["team"], s["position"], s["role"])
        if k not in seen:
            seen.add(k)
            out.append(s)
    return out


def _slot_view(mods: dict, p, at: datetime) -> dict:
    v = mods["timetable"].view(p, at)
    keep = ("id", "date", "start", "end", "kind", "class", "team", "audience", "title",
            "starts_at", "ends_at", "state")
    out = {k: v.get(k) for k in keep}
    sim = v.get("sim") or {}
    out["sim"] = {k: sim.get(k) for k in ("config", "start", "scenario", "voice", "on_console",
                                          "observing", "others", "also", "console")}
    return out


def resolve(mods: dict, snap: dict, account: Optional[str], *, instructor: bool, at: datetime,
            control: Mapping, plan: Mapping, positions: list[str], outside: str = "registry") -> dict:
    """Everything the console needs to know about one account now.

    ``access``: ``instructor`` | ``crew`` (in the slot: seats below) | ``viewer`` (read-only,
    whole spacecraft) | ``none`` (blocked)."""
    acc, model = mods["access"], mods["model"]
    account = (account or "").strip().lower() or None
    cur, overrun = slot_in_force(mods, snap, at, control)
    eval_at = (cur.end - timedelta(seconds=1)) if (cur is not None and overrun) else at
    rights = acc.sim_rights(snap, account, instructor=instructor, at=eval_at, link_up=True)
    me = acc.me(snap, account, instructor=instructor)
    slot = _slot_view(mods, cur, at) if cur is not None else None
    console = effective_console(slot, plan, positions)
    person = me.get("person")
    out = {"mode": "registry", "account": account, "instructor": bool(instructor),
           "person": person, "class": None, "team": None, "slot": slot, "overrun": overrun,
           "session_running": _session_running(control, at, mods["tz"]),
           "access": "none", "reason": rights.get("reason"), "seats": [],
           "console": console, "next": None}
    mine = [c for c in me.get("classes") or [] if c.get("role") == "student"]
    cls_entry = None
    if slot is not None:
        cls_entry = next((c for c in mine if c["id"] == slot.get("class")), None)
    if cls_entry is None and mine:
        cls_entry = mine[0]
    if cls_entry is not None:
        out["class"] = {"id": cls_entry["id"], "title": cls_entry.get("title")}
        out["team"] = cls_entry.get("team")
    # next slot of this person (sim kind), for the gate page
    try:
        zone = mods["tz"].zone(snap.get("time_zone"))
        vis = [p for p in acc.visible_slots(snap, account, instructor=instructor)
               if p.slot.get("kind") == "sim" and not p.slot.get("draft")
               and (instructor or p.slot.get("audience") != "team"
                    or p.slot.get("team") == out["team"])]
        nxt = [p for p in vis if p.start > at]
        if nxt:
            out["next"] = _slot_view(mods, nxt[0], at)
        del zone
    except Exception as e:  # noqa: BLE001 -- the next slot is a courtesy
        logger.debug("crew: next slot: %s", e)
    if instructor:
        out["access"] = "instructor"
        return out
    as_ = rights.get("as")
    in_class_slot = (slot is not None and cls_entry is not None and slot.get("class") == cls_entry["id"]
                     and (slot.get("audience") == "class"
                          or (slot.get("audience") == "team" and slot.get("team") == out["team"])))
    if as_ in ("operator", "observer") or (as_ == "viewer" and in_class_slot):
        cls = (snap.get("classes") or {}).get(slot["class"]) if slot else None
        pid = (person or {}).get("id")
        seats = seats_for(cls, pid, console, positions, model) if cls and pid else []
        out["access"] = "crew" if seats else "viewer"
        out["seats"] = seats
        if not seats and not out["reason"]:
            out["reason"] = "no-position"
    elif as_ == "viewer":
        out["access"] = "viewer"
    else:
        out["access"] = "none"
    # The console's own setting (the owner's choice, ops brief item 4) wins over the registry's
    # for people outside their slot; it never narrows a crew in its own slot.
    if out["access"] in ("viewer", "none") and out["seats"] == [] and not in_class_slot:
        if outside == "view" and mine:
            out["access"] = "viewer"
        elif outside == "blocked":
            out["access"] = "none"
    return out


def standalone(account: Optional[str], *, instructor: bool) -> dict:
    """The answer without a registry: nothing to say; the seat board decides."""
    return {"mode": "off", "account": account, "instructor": bool(instructor), "person": None,
            "class": None, "team": None, "slot": None, "overrun": False, "session_running": False,
            "access": "instructor" if instructor else "open", "reason": None, "seats": [],
            "console": {}, "next": None}


# ════════════════════════════════════════════════ session storage ═══

def keep_until(env: Optional[Mapping[str, str]] = None) -> Optional[datetime]:
    """The course hold (``SMO_LOGBOOK_KEEP_UNTIL``, the same setting SpaceCDF and the logbook
    read): an ISO date (end of that day, Toronto) or an ISO time."""
    from smo_common.logbook.store import keep_until as _ku
    return _ku(env)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse(s: Any) -> Optional[datetime]:
    if not isinstance(s, str) or not s:
        return None
    try:
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _clean(v: Any, n: int = TEXT_MAX) -> str:
    s = " ".join(str(v or "").replace("\r", "").split(" "))
    s = "".join(ch for ch in s if ch.isprintable() or ch == "\n").strip()
    return s[:n]


@dataclass
class Session:
    key: str
    meta: dict
    comments: dict = field(default_factory=dict)        # id -> comment
    acts: list = field(default_factory=list)            # attributed journal
    released: dict = field(default_factory=dict)        # team -> iso when released


class OpsSessions:
    """Observer comments and the attributed journal, one file per session.

    ``<dir>/<session key>.jsonl``, mode 0600 in a 0700 folder on the ground VM
    (``SMO_OPS_DIR``, default ``workspace/ops_sessions``). Append-only lines:
    ``meta`` (slot, deletion date), ``comment``, ``comment_del``, ``release``, ``act``.
    Only this MCS writes them. The hourly purge deletes a session file after its
    ``delete_after`` date, which every export states.
    """

    def __init__(self, directory: Optional[Path] = None, *, env: Optional[Mapping[str, str]] = None,
                 clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc)):
        env = os.environ if env is None else env
        self.env = env
        self.dir = Path(directory or str(env.get("SMO_OPS_DIR", "") or "").strip()
                        or os.environ.get("SMO_OPS_DIR", "").strip()
                        or Path("workspace") / "ops_sessions")
        self.clock = clock
        self._lock = threading.RLock()
        self.sessions: dict[str, Session] = {}
        self._loaded = False

    # ── retention ──
    def days(self, name: str, default: int) -> int:
        try:
            v = int(str(self.env.get(name, "") or default))
            return v if v > 0 else default
        except ValueError:
            return default

    def delete_after(self, slot: Optional[dict], term_end: Optional[str], *, today: date) -> datetime:
        """Deletion date of a session: 14 days after it (``SMO_OPS_RETENTION_DAYS``), or for a
        class session 30 days after the end of term (``SMO_OPS_AFTER_TERM_DAYS``), whichever is
        later, and never before the course hold (``SMO_LOGBOOK_KEEP_UNTIL``)."""
        d = date.fromisoformat(slot["date"]) if slot and slot.get("date") else today
        cands = [datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
                 + timedelta(days=self.days("SMO_OPS_RETENTION_DAYS", 14))]
        if term_end:
            try:
                te = date.fromisoformat(term_end)
                cands.append(datetime(te.year, te.month, te.day, tzinfo=timezone.utc)
                             + timedelta(days=self.days("SMO_OPS_AFTER_TERM_DAYS", 30)))
            except ValueError:
                pass
        hold = keep_until(self.env)
        if hold is not None:
            cands.append(hold)
        return max(cands).replace(hour=23, minute=59, second=59, microsecond=0)

    # ── files ──
    def _ensure_dir(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(self.dir, 0o700)
        except OSError:
            pass

    def _path(self, key: str) -> Path:
        safe = "".join(ch for ch in key if ch.isalnum() or ch in "-_.")[:80] or "session"
        return self.dir / f"{safe}.jsonl"

    def _append(self, key: str, rec: dict) -> None:
        self._ensure_dir()
        p = self._path(key)
        fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.write(fd, (json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n").encode())
        finally:
            os.close(fd)

    def load(self) -> None:
        with self._lock:
            if self._loaded:
                return
            self._loaded = True
            if not self.dir.is_dir():
                return
            for p in sorted(self.dir.glob("*.jsonl")):
                try:
                    lines = p.read_text(encoding="utf-8").splitlines()
                except OSError as e:
                    logger.warning("ops sessions: %s unreadable: %s", p.name, e)
                    continue
                s = None
                for ln in lines:
                    try:
                        r = json.loads(ln)
                    except ValueError:
                        continue
                    if r.get("t") == "meta":
                        s = self.sessions.setdefault(r["session"], Session(r["session"], r))
                        s.meta = r
                    elif s is not None:
                        self._apply(s, r)

    @staticmethod
    def _apply(s: Session, r: dict) -> None:
        t = r.get("t")
        if t == "comment":
            s.comments[r["id"]] = r
        elif t == "comment_del":
            c = s.comments.get(r.get("id"))
            if c is not None and c.get("by") == r.get("by"):
                s.comments.pop(r["id"], None)
        elif t == "release":
            if r.get("on"):
                s.released[r["team"]] = r.get("at")
            else:
                s.released.pop(r["team"], None)
        elif t == "act":
            s.acts.append(r)

    def session(self, key: str, *, slot: Optional[dict], term_end: Optional[str], title=None) -> Session:
        self.load()
        with self._lock:
            s = self.sessions.get(key)
            if s is None:
                now = self.clock()
                meta = {"t": "meta", "session": key, "created": _iso(now),
                        "slot": slot, "title": title or (slot or {}).get("title"),
                        "delete_after": _iso(self.delete_after(slot, term_end, today=now.date()))}
                s = Session(key, meta)
                self.sessions[key] = s
                self._append(key, meta)
            return s

    def record(self, s: Session, rec: dict) -> dict:
        with self._lock:
            self._apply(s, rec)
            try:
                self._append(s.key, rec)
            except OSError as e:          # a full disk never stops a console
                logger.warning("ops sessions: could not write %s: %s", s.key, e)
            return rec

    def purge(self, *, now: Optional[datetime] = None) -> int:
        now = now or self.clock()
        self.load()
        gone = 0
        with self._lock:
            for key, s in list(self.sessions.items()):
                da = _parse(s.meta.get("delete_after"))
                hold = keep_until(self.env)
                if da is not None and hold is not None and hold > da:
                    da = hold
                if da is not None and da < now:
                    try:
                        self._path(key).unlink()
                    except FileNotFoundError:
                        pass
                    except OSError as e:
                        logger.warning("ops sessions: could not delete %s: %s", key, e)
                        continue
                    del self.sessions[key]
                    gone += 1
        return gone


def new_comment(*, by: str, name: str, team: Optional[str], observed_team: Optional[str],
                position: str, tag: str, happened: str, did: str, effect: str,
                wall: datetime, sim: Optional[float], card: Optional[dict], phase: Optional[str]) -> dict:
    if tag not in TAGS:
        raise ValueError("tag")
    happened = _clean(happened)
    if not happened:
        raise ValueError("happened")
    return {"t": "comment", "id": uuid.uuid4().hex[:16], "by": by, "name": name,
            "team": team, "observed_team": observed_team, "position": position, "tag": tag,
            "happened": happened, "did": _clean(did), "effect": _clean(effect),
            "wall": _iso(wall), "sim": sim, "card": card or None, "phase": phase}


def new_act(*, kind: str, by: str, name: str, team: Optional[str], role: Optional[str],
            position: str, wall: datetime, sim: Optional[float], **detail) -> dict:
    d = {k: (v if isinstance(v, (int, float, bool)) or v is None else _clean(v, 300))
         for k, v in detail.items()}
    return {"t": "act", "kind": kind, "by": by, "name": name, "team": team, "role": role,
            "position": position, "wall": _iso(wall), "sim": sim, "detail": d}
