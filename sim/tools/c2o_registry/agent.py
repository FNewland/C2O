"""The welcome page's background work for the registry (every minute).

1. **Accounts.** Bring people's account states in line with ``accounts.json``.
2. **Controller bucket** (cloud: ``SMO_REGISTRY_CONTROL_BUCKET``). Copy ``timetable.json`` and
   ``control.json`` to the bucket the timetable controller reads whenever they change, and copy
   its ``status.json`` back (shown on the Platform page). The ground VM's service account has
   object rights on that one bucket only.
3. **Start and end of a simulator slot** (workflow §7.3), through the space link the instructor
   console uses (the GSG on this VM, ``/api/breakpoint/load`` and ``/save`` are on its
   allowlist):
   * from the slot's lead time until 20 minutes after its start, once per slot: load its start
     point (a course, card or saved breakpoint; a cold start needs nothing), but never while
     another simulator slot is in force or its end state is not saved yet (back-to-back slots on
     simulator days: class 17:30, practice 20:35 and 21:50);
   * right after the load, when the slot holds (``sim.hold``, the default for class sessions):
     freeze the simulator, so the start point is still 5 minutes before its pass when the
     instructor starts the session from the instructor view (/teach) or the instructor console;
   * in the grace period after its end, once per slot: save a breakpoint named
     ``<class>-<slot>-end``.
   What was done is kept in ``agent_state.json`` so a restart of this page never reloads a
   breakpoint in the middle of a session.
4. **The simulator's breakpoint list**, read while the simulator is linked, kept for the admin
   page (the simulator VM is off between slots).
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
from datetime import datetime, timedelta

from . import controller, timetable, tz
from .store import Store

logger = logging.getLogger("c2o_registry")
LOAD_WINDOW_AFTER_START = timedelta(minutes=20)
BREAKPOINTS_EVERY = timedelta(minutes=5)
MD = "http://metadata.google.internal/computeMetadata/v1"


class Http:
    """The few HTTP calls the agent makes; tests replace it."""

    def __init__(self, session_factory):
        self._mk = session_factory
        self._s = None

    def _sess(self):
        if self._s is None or self._s.closed:
            self._s = self._mk()
        return self._s

    async def request(self, method: str, url: str, *, headers=None, data=None, json_body=None):
        async with self._sess().request(method, url, headers=headers or {}, data=data, json=json_body) as r:
            try:
                body = await r.read()
            except Exception:  # noqa: BLE001
                body = b""
            return r.status, body

    async def close(self):
        if self._s is not None:
            await self._s.close()


def _status(body: bytes, code: int) -> str:
    try:
        d = json.loads(body or b"{}")
    except ValueError:
        d = {}
    if isinstance(d, dict):
        st = str(d.get("status") or "")
        if st in ("loaded", "ok", "saved"):
            return st
        return str(d.get("error") or d.get("message") or st or f"HTTP {code}")
    return f"HTTP {code}"


class Agent:
    def __init__(self, store: Store, *, http: Http, link_state, sim_base: str, sim_host: str | None,
                 bucket: str | None, clock=None):
        self.store, self.http, self.link_state = store, http, link_state
        self.sim_base, self.sim_host, self.bucket = sim_base.rstrip("/"), sim_host, bucket
        self._clock = clock or tz.now_utc
        self._pushed: dict[str, str] = {}
        self._bp_read: datetime | None = None
        self._token: tuple[str, datetime] | None = None

    # ── helpers ───────────────────────────────────────────────────────
    def _sim_headers(self) -> dict:
        h = {"Content-Type": "application/json"}
        if self.sim_host:
            h.update({"Host": self.sim_host, "Origin": f"https://{self.sim_host}"})
        return h

    async def _token_get(self) -> str | None:
        now = self._clock()
        if self._token and self._token[1] > now:
            return self._token[0]
        st, b = await self.http.request("GET", f"{MD}/instance/service-accounts/default/token",
                                        headers={"Metadata-Flavor": "Google"})
        if st != 200:
            return None
        d = json.loads(b)
        self._token = (d["access_token"], now + timedelta(seconds=max(60, int(d.get("expires_in", 300)) - 60)))
        return self._token[0]

    async def gcs_put(self, name: str, data: dict) -> bool:
        tok = await self._token_get()
        if not tok:
            return False
        url = f"https://storage.googleapis.com/upload/storage/v1/b/{self.bucket}/o?uploadType=media&name={name}"
        st, _ = await self.http.request("POST", url, headers={"Authorization": f"Bearer {tok}",
                                                              "Content-Type": "application/json"},
                                        data=json.dumps(data, ensure_ascii=False).encode())
        return st in (200, 201)

    async def gcs_get(self, name: str) -> dict | None:
        tok = await self._token_get()
        if not tok:
            return None
        st, b = await self.http.request("GET", f"https://storage.googleapis.com/storage/v1/b/{self.bucket}/o/{name}?alt=media",
                                        headers={"Authorization": f"Bearer {tok}"})
        if st != 200:
            return None
        try:
            return json.loads(b)
        except ValueError:
            return None

    def _state(self) -> dict:
        return self.store.get_json("agent_state.json", {}) or {}

    def _save_state(self, st: dict) -> None:
        st = {k: v for k, v in st.items() if k != "c2o_registry"}
        # keep the last 200 slot records
        for k in ("loaded", "saved"):
            d = st.get(k) or {}
            if len(d) > 200:
                st[k] = dict(sorted(d.items(), key=lambda kv: kv[1].get("at", ""))[-200:])
        self.store.put_json("agent_state.json", {"kind": "agent_state", **st})

    # ── the steps ─────────────────────────────────────────────────────
    async def sync_bucket(self) -> None:
        if not self.bucket:
            return
        t = self.store.timetable()
        ctl = self.store.control()
        for name, doc in (("timetable.json", t), ("control.json", ctl)):
            h = hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()
            if self._pushed.get(name) != h and await self.gcs_put(name, doc):
                self._pushed[name] = h
        ov = await self.gcs_get("override.json")
        if isinstance(ov, dict):
            self.store.put_json("override.json", {"kind": "override",
                                                  **{k: v for k, v in ov.items() if k in ("up", "down", "paused")}})
        st = await self.gcs_get("status.json")
        if isinstance(st, dict) and st.get("at"):
            self.store.put_json("controller_status.json", {"kind": "controller_status",
                                                           **{k: v for k, v in st.items() if k != "c2o_registry"}})

    async def read_breakpoints(self, at: datetime) -> None:
        if self._bp_read and at - self._bp_read < BREAKPOINTS_EVERY:
            return
        st, b = await self.http.request("GET", f"{self.sim_base}/api/breakpoints", headers=self._sim_headers())
        if st != 200:
            return
        try:
            items = json.loads(b)
        except ValueError:
            return
        if isinstance(items, list):
            keep = [{"name": str(i.get("name"))[:120], "auto": bool(i.get("auto"))}
                    for i in items if isinstance(i, dict) and i.get("name")][:300]
            self.store.put_json("sim_breakpoints.json", {"kind": "sim_breakpoints", "read_at": tz.utc_iso(at),
                                                         "breakpoints": keep})
            self._bp_read = at

    async def sim_command(self, cmd: dict) -> tuple[bool, str]:
        """One instructor command (``freeze``, ``resume``, ``start_scenario``, ``stop_scenario``)
        through the space link, as the instructor console sends it."""
        code, body = await self.http.request("POST", f"{self.sim_base}/api/command",
                                             headers=self._sim_headers(), json_body=cmd)
        return code == 200, _status(body, code)

    async def load(self, name: str) -> tuple[bool, str]:
        """Load a breakpoint by name. The simulator answers 200 with ``{"status": "failed"}``
        when it could not, so the body decides."""
        code, body = await self.http.request("POST", f"{self.sim_base}/api/breakpoint/load",
                                             headers=self._sim_headers(), json_body={"name": name})
        st = _status(body, code)
        return code == 200 and st == "loaded", st

    async def slot_actions(self, at: datetime) -> list[str]:
        """Load the start point at the start of a sim slot (and freeze when the slot holds) and
        save at its end (once each)."""
        done = []
        t = self.store.timetable()
        ps = [p for p in timetable.placed(t.get("slots") or [], tz.zone(t.get("time_zone"))) if p.slot["kind"] == "sim" and not p.slot.get("draft")]
        st = self._state()
        loaded, saved = st.setdefault("loaded", {}), st.setdefault("saved", {})
        for p in ps:
            sid = p.slot["id"]
            sim = p.slot.get("sim") or {}
            start = sim.get("start") or {"type": "cold"}
            if p.end <= at < p.end + controller.GRACE and sid not in saved:
                name = timetable.saved_name(p.slot["class"], sid)
                code, _ = await self.http.request("POST", f"{self.sim_base}/api/breakpoint/save",
                                                  headers=self._sim_headers(), json_body={"name": name})
                saved[sid] = {"at": tz.utc_iso(at), "name": name, "ok": code == 200}
                logger.info("registry agent: slot %s end state saved as %s (HTTP %s)", sid, name, code)
                done.append(f"save {sid}")
            busy = any(q is not p and (q.start <= at < q.end or (q.end <= at < q.end + controller.GRACE
                                                                and q.slot["id"] not in saved))
                       for q in ps)
            if (p.start - controller.LEAD <= at <= p.start + LOAD_WINDOW_AFTER_START and sid not in loaded
                    and start.get("type") != "cold" and start.get("name") and not busy):
                ok, why = await self.load(start["name"])
                rec = {"at": tz.utc_iso(at), "name": start["name"], "ok": ok}
                if not ok:
                    rec["error"] = why[:80]
                if ok and timetable.hold_of(p.slot):
                    rec["held"], _ = await self.sim_command({"type": "freeze"})
                loaded[sid] = rec
                logger.info("registry agent: slot %s start point %s loaded (%s)%s", sid, start["name"],
                            "ok" if ok else why[:40], ", frozen until the instructor starts" if rec.get("held") else "")
                done.append(f"load {sid}")
        if done:
            self._save_state(st)
        return done

    def last_load(self, sid: str) -> dict | None:
        return (self._state().get("loaded") or {}).get(sid)

    async def tick(self) -> list[str]:
        at = self._clock()
        out = []
        try:
            self.store.sync_accounts()
        except Exception as e:  # noqa: BLE001
            logger.warning("registry agent: account sync failed (%s)", type(e).__name__)
        try:
            await self.sync_bucket()
        except Exception as e:  # noqa: BLE001
            logger.warning("registry agent: controller bucket sync failed (%s)", type(e).__name__)
        linked = False
        try:
            linked = (await self.link_state()) in ("UP", "DEGRADED", "DIRECT")
        except Exception:  # noqa: BLE001
            linked = False
        if linked:
            try:
                await self.read_breakpoints(at)
                out += await self.slot_actions(at)
            except Exception as e:  # noqa: BLE001
                logger.warning("registry agent: simulator step failed (%s)", type(e).__name__)
        return out

    async def run(self, every_s: float = 60.0) -> None:
        while True:
            await self.tick()
            await asyncio.sleep(every_s)
