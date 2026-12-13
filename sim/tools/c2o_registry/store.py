"""The registry's files on the ground VM (CLASS_REGISTRY.md §3).

* JSON, written atomically (temporary file in the same folder, ``fsync``, ``os.replace``), mode
  600 for files and 700 for folders;
* the previous ``HISTORY`` versions of every file kept in ``history/``;
* one audit line per change in ``audit.jsonl``;
* a revision number per class and for the timetable (optimistic concurrency, ``If-Match``);
* one writer at a time: a thread lock plus ``fcntl.flock`` on ``.lock`` (the ``c2o`` commands
  that drop files in through ``vm-bootstrap.sh`` rename into place, which is atomic too).

``Store.from_fixture(path)`` reads ``shared/registry_fixture.json`` and refuses writes.
"""
from __future__ import annotations

import copy
import hashlib
import json
import logging
import os
import re
import shutil
import threading
import time
from contextlib import contextmanager
from pathlib import Path

from . import model, timetable, tz

logger = logging.getLogger("c2o_registry")
HISTORY = 20
DEFAULT_TZ = tz.DEFAULT_TZ


def acct_ref(account: str | None) -> str:
    """How logs name an account: a short hash, never the address."""
    if not account:
        return "acct#local"
    return "acct#" + hashlib.sha256(account.lower().encode()).hexdigest()[:8]


class Conflict(Exception):
    def __init__(self, code: str, message: str, rev: int | None = None):
        super().__init__(message)
        self.code, self.rev = code, rev


class Store:
    def __init__(self, root: Path, *, domain: str = "c2o.live", time_zone: str = DEFAULT_TZ,
                 fixture: dict | None = None):
        self.root = Path(root)
        self.domain = domain
        self.time_zone = time_zone
        self._fixture = fixture
        self._lock = threading.RLock()
        self._cache: dict[str, tuple[float, object]] = {}
        if fixture is None:
            for sub in ("", "classes", "batches", "history"):
                (self.root / sub).mkdir(parents=True, exist_ok=True)
                try:
                    os.chmod(self.root / sub, 0o700)
                except OSError:
                    pass

    @classmethod
    def from_fixture(cls, path: Path) -> "Store":
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(Path(path).parent, domain=doc.get("domain", "c2o.live"),
                   time_zone=doc.get("time_zone", DEFAULT_TZ), fixture=doc)

    @property
    def read_only(self) -> bool:
        return self._fixture is not None

    # ── low level ────────────────────────────────────────────────────
    @contextmanager
    def locked(self):
        with self._lock:
            if self.read_only:
                yield
                return
            fd = os.open(self.root / ".lock", os.O_CREAT | os.O_RDWR, 0o600)
            try:
                try:
                    import fcntl
                    fcntl.flock(fd, fcntl.LOCK_EX)
                except ImportError:          # not on the VM (Windows laptop): thread lock only
                    pass
                yield
            finally:
                os.close(fd)

    def _read(self, rel: str, default):
        if self.read_only:
            return copy.deepcopy(default)
        f = self.root / rel
        try:
            mt = f.stat().st_mtime_ns
        except OSError:
            return copy.deepcopy(default)
        hit = self._cache.get(rel)
        if hit and hit[0] == mt:
            return copy.deepcopy(hit[1])
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            logger.warning("registry: %s unreadable (%s); using the default", rel, type(e).__name__)
            return copy.deepcopy(default)
        self._cache[rel] = (mt, data)
        return copy.deepcopy(data)

    def _write(self, rel: str, data) -> None:
        if self.read_only:
            raise Conflict("fixture-read-only", "this server reads the shared fixture; writes are refused")
        f = self.root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        if f.exists():
            hist = self.root / "history"
            stamp = time.strftime("%Y%m%dT%H%M%S", time.gmtime()) + f"{time.time_ns() % 1_000_000:06d}"
            name = rel.replace("/", "__")
            try:                         # a copy: readers never see the file missing
                shutil.copyfile(f, hist / f"{name}.{stamp}")
                os.chmod(hist / f"{name}.{stamp}", 0o600)
            except OSError:
                pass
            olds = sorted(hist.glob(f"{name}.*"))
            for old in olds[:-HISTORY]:
                try:
                    old.unlink()
                except OSError:
                    pass
        tmp = f.with_name(f".{f.name}.{os.getpid()}.tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, f)
        self._cache.pop(rel, None)

    def audit(self, by: str | None, action: str, *, cls: str | None = None, target=None, detail=None) -> None:
        if self.read_only:
            return
        line = {"at": tz.utc_iso(tz.now_utc()), "by": by or "local", "action": action}
        if cls:
            line["class"] = cls
        if target is not None:
            line["target"] = target
        if detail is not None:
            line["detail"] = detail
        with open(self.root / "audit.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(line, ensure_ascii=False) + "\n")
        try:
            os.chmod(self.root / "audit.jsonl", 0o600)
        except OSError:
            pass
        logger.info("registry %s by %s class=%s n=%s", action, acct_ref(by), cls or "-",
                    len(target) if isinstance(target, list) else (1 if target else 0))

    def audit_tail(self, n: int = 200) -> list[dict]:
        if self.read_only:
            return []
        try:
            lines = (self.root / "audit.jsonl").read_text(encoding="utf-8").splitlines()[-n:]
        except OSError:
            return []
        out = []
        for ln in lines:
            try:
                out.append(json.loads(ln))
            except ValueError:
                pass
        return out

    # ── classes ──────────────────────────────────────────────────────
    def class_ids(self) -> list[str]:
        if self.read_only:
            return [c["id"] for c in self._fixture.get("classes") or []]
        return sorted(p.stem for p in (self.root / "classes").glob("*.json")
                      if re.fullmatch(r"[a-z0-9][a-z0-9-]{1,59}", p.stem))

    def get_class(self, cid: str) -> dict | None:
        if self.read_only:
            c = next((c for c in self._fixture.get("classes") or [] if c["id"] == cid), None)
            return copy.deepcopy(c) if c else None
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,59}", cid or ""):
            return None
        return self._read(f"classes/{cid}.json", None)

    def classes(self) -> dict[str, dict]:
        out = {}
        for cid in self.class_ids():
            c = self.get_class(cid)
            if c:
                c.setdefault("rev", 0)
                out[cid] = c
        return out

    def create_class(self, cls: dict, by: str | None) -> dict:
        with self.locked():
            if self.get_class(cls["id"]) is not None:
                raise Conflict("exists", f"a class {cls['id']} already exists")
            cls = {**cls, "rev": 1}
            self._write(f"classes/{cls['id']}.json", cls)
            self.audit(by, "class.create", cls=cls["id"])
            return cls

    def update_class(self, cid: str, fn, *, by: str | None, action: str, if_rev: int | None = None,
                     target=None, detail=None):
        """Apply ``fn(cls) -> result`` to a fresh copy under the lock and save it. Archived classes
        refuse every change except un-archiving."""
        with self.locked():
            cls = self.get_class(cid)
            if cls is None:
                raise Conflict("not-found", "no such class")
            rev = int(cls.get("rev", 0))
            if if_rev is not None and if_rev != rev:
                raise Conflict("stale", "the class changed since you loaded it: reload", rev)
            if cls.get("state") == "archived" and action != "class.state":
                raise Conflict("archived", "this class is archived: read only")
            res = fn(cls)
            cls["rev"] = rev + 1
            self._write(f"classes/{cid}.json", cls)
            self.audit(by, action, cls=cid, target=target if target is not None else (res if isinstance(res, list) else None),
                       detail=detail)
            return cls, res

    # ── timetable ────────────────────────────────────────────────────
    def timetable(self) -> dict:
        if self.read_only:
            t = copy.deepcopy(self._fixture.get("timetable") or {})
            t.setdefault("rev", 0)
            t.setdefault("time_zone", self._fixture.get("time_zone", DEFAULT_TZ))
            return t
        t = self._read("timetable.json", None) or {"c2o_registry": 1, "kind": "timetable", "rev": 0,
                                                   "time_zone": self.time_zone, "slots": []}
        t.setdefault("time_zone", self.time_zone)
        return t

    def set_slots(self, slots: list[dict], *, by: str | None, action: str, if_rev: int | None = None,
                  detail=None) -> dict:
        with self.locked():
            t = self.timetable()
            rev = int(t.get("rev", 0))
            if if_rev is not None and if_rev != rev:
                raise Conflict("stale", "the timetable changed since you loaded it: reload", rev)
            try:
                checked = timetable.check_all(slots, tz.zone(t["time_zone"]), classes=self.classes())
            except timetable.SlotError as e:
                raise Conflict(e.code if e.code == "overlap" else "bad-slot", str(e)) from None
            t = {"c2o_registry": 1, "kind": "timetable", "rev": rev + 1, "time_zone": t["time_zone"], "slots": checked}
            self._write("timetable.json", t)
            self.audit(by, action, detail=detail)
            return t

    # ── other files ──────────────────────────────────────────────────
    def accounts(self) -> dict:
        if self.read_only:
            return {"c2o_registry": 1, "kind": "accounts", "read_at": None, "accounts": {}}
        return self._read("accounts.json", {"c2o_registry": 1, "kind": "accounts", "read_at": None, "accounts": {}})

    def control(self) -> dict:
        return self._read("control.json", {"c2o_registry": 1, "kind": "control"})

    def set_control(self, ctl: dict, *, by: str | None, action: str) -> dict:
        with self.locked():
            ctl = {**ctl, "c2o_registry": 1, "kind": "control"}
            self._write("control.json", ctl)
            self.audit(by, action, detail={k: v for k, v in ctl.items() if k not in ("c2o_registry", "kind")})
            return ctl

    def merged_control(self) -> dict:
        """The admin page's control.json with the owner's c2o up/down override (from the bucket)."""
        from . import controller
        return controller.merge_control(self.control(), self.get_json("override.json", {}) or {})

    def controller_status(self) -> dict | None:
        return self._read("controller_status.json", None)

    def put_json(self, rel: str, data: dict) -> None:
        """A file the server writes for itself (simulator breakpoint list, controller status)."""
        if self.read_only:
            return
        with self.locked():
            self._write(rel, {"c2o_registry": 1, **data})

    def get_json(self, rel: str, default=None):
        return self._read(rel, default)

    # ── the instructor's private pick (CLASS_REGISTRY.md §3.7) ──────────
    def picks(self) -> dict:
        """{slot id: {"failures": [...], "note": str, "at", "by"}}: the failure scenarios the
        teaching team chose for a simulator slot. Its own file, never in timetable.json (which the
        controller bucket receives and every timetable answer is built from)."""
        d = self._read("picks.json", {}) or {}
        return {k: v for k, v in d.items() if k not in ("c2o_registry", "kind") and isinstance(v, dict)}

    def set_pick(self, sid: str, pick: dict | None, *, by: str | None, cls: str | None) -> dict | None:
        with self.locked():
            d = self.picks()
            if pick:
                d[sid] = {**pick, "at": tz.utc_iso(tz.now_utc()), "by": acct_ref(by)}
            else:
                d.pop(sid, None)
            self._write("picks.json", {"c2o_registry": 1, "kind": "picks", **d})
            # the audit names the slot only, never what was chosen
            self.audit(by, "timetable.pick", cls=cls, detail={"slot": sid, "set": bool(pick)})
            return d.get(sid)

    def batch(self, bid: str) -> dict | None:
        if not re.fullmatch(r"b-[0-9]{8}-[0-9]{4}-[0-9a-f]{4}", bid or ""):
            return None
        return self._read(f"batches/{bid}.json", None)

    def put_batch(self, batch: dict, by: str | None) -> None:
        with self.locked():
            self._write(f"batches/{batch['id']}.json", batch)
            self.audit(by, "accounts.batch", cls=batch.get("class"),
                       target=[a["account"].split("@")[0] for a in batch["accounts"]])

    def batches(self) -> list[dict]:
        if self.read_only:
            return []
        out = []
        for f in sorted((self.root / "batches").glob("b-*.json"), reverse=True):
            b = self._read(f"batches/{f.name}", None)
            if b:
                out.append(b)
        return out

    # ── accounts snapshot → people ───────────────────────────────────
    def sync_accounts(self) -> int:
        """Bring every person's ``account_state`` and ``twosv`` in line with accounts.json.
        Returns how many people changed (classes are saved only when something changed)."""
        if self.read_only:
            return 0
        snap = self.accounts()
        if not snap.get("read_at"):
            return 0
        accts = {k.lower(): v for k, v in (snap.get("accounts") or {}).items()}
        pending = {a["account"] for b in self.batches() for a in b.get("accounts", [])}
        changed = 0
        for cid in self.class_ids():
            cls = self.get_class(cid)
            if not cls or cls.get("state") == "archived":
                continue
            diff = []
            for p in cls.get("people") or []:
                a = accts.get((p.get("account") or "").lower())
                if a is not None:
                    st = "suspended" if a.get("suspended") else "active"
                    tw = a.get("twosv")
                elif p.get("account_state") in ("active", "suspended"):
                    st, tw = "missing", None
                elif p.get("account") in pending and p.get("account_state") in ("none", "prepared", "error"):
                    st, tw = "prepared", None
                else:
                    st, tw = p.get("account_state", "none"), p.get("twosv")
                if (st, tw) != (p.get("account_state"), p.get("twosv")):
                    diff.append((p["id"], st, tw))
            if diff:
                def fn(c, diff=diff):
                    for pid, st, tw in diff:
                        q = model.person(c, pid)
                        if q:
                            q["account_state"], q["twosv"] = st, tw
                    return [d[0] for d in diff]
                self.update_class(cid, fn, by="c2o-sync", action="accounts.sync")
                changed += len(diff)
        return changed

    def snapshot(self) -> dict:
        """Everything the access rules need, in one dict."""
        t = self.timetable()
        return {"classes": self.classes(), "timetable": t, "time_zone": t.get("time_zone", self.time_zone),
                "domain": self.domain}
