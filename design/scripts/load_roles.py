#!/usr/bin/env python3
"""Scripted class load on one SpaceCDF study (WP6, winter 2027): N people in one session.

Each simulated person does what the browser does (frontend/src/seats/hooks.ts, workbench/
useCollaboration.ts): the study WebSocket; GET /team every 5 s, /team/pending every 10 s,
/team/subscriptions every 15 s, /team/next every 20 s; a heartbeat every 30 s; on a
``team_changed`` message the team, pending and next queries again; and one write every
``--write-every`` seconds (a mission-level need as Customer, or an element edit in their role).
The instructor puts everyone in Customer in one action at the start (week 2).

Usage (server already running, laptop mode or with SPACECDF_INSTRUCTORS=prof@c2o.live):

    python scripts/load_roles.py --base http://127.0.0.1:8765 --people 40 --seconds 90 [--pid <server pid>]

Prints per-route latency (p50, p95, max), errors, WebSocket messages, and with --pid the server's
CPU and memory. Invented people only.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import statistics
import time
from collections import defaultdict
from urllib.parse import quote

import httpx

PROF = "prof@c2o.live"


def hdr(email: str, name: str, seat: str | None = None) -> dict[str, str]:
    h = {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{email}", "X-C2O-Name": quote(name)}
    if seat:
        h["X-C2O-Seat"] = seat
    return h


class Stats:
    def __init__(self) -> None:
        self.lat: dict[str, list[float]] = defaultdict(list)
        self.err: dict[str, int] = defaultdict(int)
        self.codes: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
        self.ws_msgs = 0
        self.ws_errors = 0

    def add(self, route: str, ms: float, ok: bool) -> None:
        self.lat[route].append(ms)
        if not ok:
            self.err[route] += 1


async def call(c: httpx.AsyncClient, st: Stats, route: str, method: str, url: str, **kw) -> httpx.Response | None:
    t = time.perf_counter()
    try:
        r = await c.request(method, url, **kw)
        st.add(route, (time.perf_counter() - t) * 1000, r.status_code < 400)
        if r.status_code >= 400:
            st.codes[route][r.status_code] += 1
        return r
    except Exception:  # noqa: BLE001
        st.add(route, (time.perf_counter() - t) * 1000, False)
        return None


async def setup(base: str, people: int) -> tuple[str, list[dict], dict]:
    async with httpx.AsyncClient(base_url=base, timeout=60) as c:
        r = await c.post("/api/studies/", headers=hdr(PROF, "Prof"), json={
            "requirements": {"name": "Load test", "spacecraft_class": "nano", "launch_option": "rideshare_sso",
                             "orbit": {"orbit_type": "sso", "altitude_km": 500, "inclination_deg": 97.4}},
            "team_size": "6"})
        r.raise_for_status()
        sid = r.json()["id"]
        r = await c.post(f"/api/studies/{sid}/product-tree/default", headers=hdr(PROF, "Prof"),
                         json={"architecture": "single-leo", "mission_name": "Load test", "spacecraft_class": "nano"})
        tree = r.json() if r.status_code < 400 else {}
        ppl = [{"name": f"Person{i:02d} Loadtest", "email": f"p{i:02d}.load@c2o.live"} for i in range(people)]
        r = await c.post(f"/api/studies/{sid}/team/roster", headers=hdr(PROF, "Prof"), json={"people": ppl})
        r.raise_for_status()
        t0 = time.perf_counter()
        r = await c.post(f"/api/studies/{sid}/team/roles/assign-all", headers=hdr(PROF, "Prof"), json={"role": "customer"})
        r.raise_for_status()
        assign_ms = (time.perf_counter() - t0) * 1000
        # a second role for a third of the class, so edits go through ownership too
        roles = ["power_engineer+thermal_engineer", "comms_engineer", "mission_analyst"]
        for i, p in enumerate(ppl[: people // 3]):
            await c.post(f"/api/studies/{sid}/team/roles/assign", headers=hdr(PROF, "Prof"),
                         json={"role": roles[i % 3], "person_ids": [f"iap:{p['email']}"]})
        els = (await c.get(f"/api/studies/{sid}/elements")).json()
    return sid, ppl, {"assign_all_ms": assign_ms, "elements": els, "tree": tree}


async def person(base: str, sid: str, p: dict, idx: int, st: Stats, stop: float, write_every: float, els: list,
                 power: bool = False) -> None:
    email, name = p["email"], p["name"]
    ws_url = base.replace("http", "ws", 1) + f"/ws/study/{sid}?name={quote(name)}&client_id=load{idx}"
    seat = "customer"
    eps = next((e for e in els if e.get("subsystem_domain") == "power"), None)
    async with httpx.AsyncClient(base_url=base, timeout=30) as c:
        h = hdr(email, name, seat)
        refresh = asyncio.Event()

        async def ws_loop() -> None:
            import websockets
            try:
                async with websockets.connect(ws_url, additional_headers={"X-Goog-Authenticated-User-Email": f"accounts.google.com:{email}"},
                                              open_timeout=20, ping_interval=None) as ws:
                    while time.time() < stop:
                        try:
                            msg = await asyncio.wait_for(ws.recv(), timeout=max(0.1, stop - time.time()))
                        except asyncio.TimeoutError:
                            break
                        st.ws_msgs += 1
                        try:
                            if json.loads(msg).get("type") == "team_changed":
                                refresh.set()
                        except ValueError:
                            pass
            except Exception:  # noqa: BLE001
                st.ws_errors += 1

        async def poll(route: str, url: str, every: float) -> None:
            await asyncio.sleep(random.uniform(0, every))
            while time.time() < stop:
                await call(c, st, route, "GET", url, headers=h)
                await asyncio.sleep(every)

        async def on_change() -> None:
            while time.time() < stop:
                try:
                    await asyncio.wait_for(refresh.wait(), timeout=1)
                except asyncio.TimeoutError:
                    continue
                refresh.clear()
                await asyncio.gather(call(c, st, "GET team (push)", "GET", f"/api/studies/{sid}/team", headers=h),
                                     call(c, st, "GET pending (push)", "GET", f"/api/studies/{sid}/team/pending", headers=h),
                                     call(c, st, "GET next (push)", "GET", f"/api/studies/{sid}/team/next?seat={seat}", headers=h))

        async def beat() -> None:
            while time.time() < stop:
                await call(c, st, "POST heartbeat", "POST", f"/api/studies/{sid}/team/heartbeat", headers=h, json={})
                await asyncio.sleep(30)

        async def writes() -> None:
            n = 0
            await asyncio.sleep(random.uniform(0, write_every))
            while time.time() < stop:
                n += 1
                if eps is not None and power:
                    el = (await c.get(f"/api/elements/{eps['id']}", headers=h)).json()
                    await call(c, st, "PATCH element", "PATCH", f"/api/elements/{eps['id']}", json={"version": el.get("version", 1), "mass_kg": round(random.uniform(0.5, 2), 3)},
                               headers={**h, "X-C2O-Seat": "power_engineer", "X-C2O-Confirm-Review": "1"})
                else:
                    await call(c, st, "POST need (requirement)", "POST", "/api/requirements/", headers=h, json={
                        "study_id": sid, "level": "stakeholder", "text": f"Need {idx}-{n} of {name}", "measure": "daily", "must_have": n % 2 == 0})
                await asyncio.sleep(write_every * random.uniform(0.7, 1.3))

        await asyncio.gather(ws_loop(), poll("GET team", f"/api/studies/{sid}/team", 5),
                             poll("GET pending", f"/api/studies/{sid}/team/pending", 10),
                             poll("GET subscriptions", f"/api/studies/{sid}/team/subscriptions?seat={seat}", 15),
                             poll("GET next", f"/api/studies/{sid}/team/next?seat={seat}", 20),
                             beat(), writes(), on_change())


async def sampler(pid: int | None, stop: float, out: dict) -> None:
    if not pid:
        return
    import psutil
    proc = psutil.Process(pid)
    proc.cpu_percent(None)
    cpu, rss = [], []
    while time.time() < stop:
        await asyncio.sleep(2)
        cpu.append(proc.cpu_percent(None))
        rss.append(proc.memory_info().rss / 2**20)
    out.update(cpu_mean=statistics.mean(cpu) if cpu else 0, cpu_max=max(cpu or [0]),
               rss_start=rss[0] if rss else 0, rss_max=max(rss or [0]))


def pct(v: list[float], q: float) -> float:
    s = sorted(v)
    return s[min(len(s) - 1, int(q * len(s)))] if s else 0.0


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8765")
    ap.add_argument("--people", type=int, default=40)
    ap.add_argument("--seconds", type=float, default=90)
    ap.add_argument("--write-every", type=float, default=30)
    ap.add_argument("--pid", type=int, default=0)
    a = ap.parse_args()
    sid, ppl, info = await setup(a.base, a.people)
    st = Stats()
    stop = time.time() + a.seconds
    proc: dict = {}
    await asyncio.gather(sampler(a.pid, stop, proc),
                         *(person(a.base, sid, p, i, st, stop, a.write_every, info["elements"],
                                  power=i < a.people // 3 and i % 3 == 0) for i, p in enumerate(ppl)))
    total = sum(len(v) for v in st.lat.values())
    print(f"study {sid}: {a.people} people, {a.seconds:.0f} s, assign-all {info['assign_all_ms']:.0f} ms")
    print(f"{'route':28s} {'n':>6s} {'p50 ms':>8s} {'p95 ms':>8s} {'max ms':>8s} {'errors':>7s}")
    for route in sorted(st.lat):
        v = st.lat[route]
        print(f"{route:28s} {len(v):6d} {pct(v, .5):8.0f} {pct(v, .95):8.0f} {max(v):8.0f} {st.err[route]:7d}")
    for route, codes in st.codes.items():
        print(f"  {route}: " + ", ".join(f"HTTP {k} x{v}" for k, v in sorted(codes.items())))
    print(f"requests {total} ({total / a.seconds:.1f}/s), ws messages {st.ws_msgs}, ws errors {st.ws_errors}")
    if proc:
        print(f"server cpu mean {proc['cpu_mean']:.0f} % max {proc['cpu_max']:.0f} %, rss {proc['rss_start']:.0f} -> {proc['rss_max']:.0f} MB")


if __name__ == "__main__":
    asyncio.run(main())
