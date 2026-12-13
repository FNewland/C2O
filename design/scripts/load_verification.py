#!/usr/bin/env python3
"""Class load with verification planning (winter 2027): scripts/load_roles.py's class (N people in one
study, polling the team as the browser does, writing needs and element edits) plus, for the same N
people, what the verification screens add:

* every ``--write-every`` seconds a verification entry written on a requirement (method, level, stage,
  what, criterion, role), and every other time an existing entry edited;
* the requirement's row read after each write (the editor refreshes it);
* the matrix every 30 s and the verification summary every 30 s (VerificationMatrix, guide facts);
* the test plan every 60 s; one person re-proposes the groupings every 45 s and agrees to a campaign.

    python scripts/load_verification.py --base http://127.0.0.1:8765 --people 40 --seconds 90 [--pid <server pid>] [--only-roles]

``--only-roles`` runs load_roles.py's class alone on the same set-up, for the comparison.
Prints per-route latency (p50, p95, max), errors, and with --pid the server's CPU and memory.
Invented people only.
"""
from __future__ import annotations

import argparse
import asyncio
import random
import sys
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import load_roles as lr  # noqa: E402

METHODS = [("A", "subsystem", "development"), ("T", "spacecraft", "qualification"), ("T", "unit", "acceptance"),
           ("I", "spacecraft", "acceptance"), ("R", "segment", "development"), ("T", "in_orbit", "in_orbit")]
WHAT = ["Thermal vacuum cycling", "Random vibration, 3 axes", "Pointing budget", "End-to-end test with the ground station",
        "Inspection of workmanship", "Flat-sat software integration", "Review of the filing plan"]


async def add_requirements(base: str, sid: str, n: int) -> dict[str, list[str]]:
    ids: dict[str, list[str]] = {"mission": [], "system": [], "subsystem": []}
    async with httpx.AsyncClient(base_url=base, timeout=60) as c:
        for i in range(n):
            lvl = ["mission", "system", "subsystem"][i % 3]
            r = await c.post("/api/requirements/", headers=lr.hdr(lr.PROF, "Prof"), json={
                "study_id": sid, "code": f"LD-{i:03d}", "level": lvl, "req_type": "performance",
                "text": f"The spacecraft shall meet load case {i} within its margin."})
            r.raise_for_status()
            ids[lvl].append(r.json()["id"])
    return ids


#: the second roles load_roles.setup gives to the first third of the class (their seats)
SECOND = ["power_engineer", "comms_engineer", "mission_analyst"]


async def verifier(base: str, sid: str, p: dict, idx: int, st: lr.Stats, stop: float, write_every: float,
                   reqs_by_level: dict[str, list[str]], people: int) -> None:
    # as in class: the Customers write on mission requirements, the subsystem roles on theirs
    seat = SECOND[idx % 3] if idx < people // 3 else "customer"
    reqs = reqs_by_level["mission"] if seat == "customer" else reqs_by_level["system"] + reqs_by_level["subsystem"]
    h = {**lr.hdr(p["email"], p["name"], seat), "Content-Type": "application/json"}
    mine: list[str] = []
    async with httpx.AsyncClient(base_url=base, timeout=60, headers=h) as c:
        async def poll(route: str, url: str, every: float) -> None:
            await asyncio.sleep(random.uniform(0, every))
            while time.time() < stop:
                await lr.call(c, st, route, "GET", url)
                await asyncio.sleep(every)

        async def writes() -> None:
            await asyncio.sleep(random.uniform(0, write_every))
            n = 0
            while time.time() < stop:
                rid = random.choice(reqs)
                if mine and n % 2:
                    eid = random.choice(mine)
                    r = await lr.call(c, st, "PATCH entry", "PATCH", f"/api/verification-entries/{eid}",
                                      json={"acceptance_criterion": f"criterion {random.randint(1, 99)}"})
                else:
                    m, lv, stg = random.choice(METHODS)
                    r = await lr.call(c, st, "POST entry", "POST", f"/api/requirements/{rid}/verification", json={
                        "method": m, "level": lv, "stage": stg, "activity": random.choice(WHAT), "role": seat,
                        "acceptance_criterion": "within the limits", "item_model": "PFM"})
                    if r is not None and r.status_code < 400:
                        mine.append(r.json()["entry"]["id"])
                await lr.call(c, st, "GET row", "GET", f"/api/requirements/{rid}/verification")
                n += 1
                await asyncio.sleep(write_every)

        async def planner() -> None:
            if idx != 2:                     # the Mission analysis seat builds the plan
                return
            await asyncio.sleep(10)
            while time.time() < stop:
                r = await lr.call(c, st, "POST propose", "POST", f"/api/studies/{sid}/test-plan/propose")
                if r is not None and r.status_code < 400:
                    cs = r.json().get("campaigns") or []
                    if cs:
                        await lr.call(c, st, "POST agree", "POST", f"/api/test-plan/campaigns/{random.choice(cs)['id']}/agree",
                                      json={"role": seat})
                await asyncio.sleep(45)

        await asyncio.gather(poll("GET matrix", f"/api/studies/{sid}/verification/matrix", 30),
                             poll("GET summary", f"/api/studies/{sid}/verification/summary", 30),
                             poll("GET test-plan", f"/api/studies/{sid}/test-plan", 60), writes(), planner())


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8765")
    ap.add_argument("--people", type=int, default=40)
    ap.add_argument("--seconds", type=float, default=90)
    ap.add_argument("--write-every", type=float, default=20)
    ap.add_argument("--requirements", type=int, default=60)
    ap.add_argument("--pid", type=int, default=0)
    ap.add_argument("--only-roles", action="store_true")
    a = ap.parse_args()
    sid, ppl, info = await lr.setup(a.base, a.people)
    reqs = await add_requirements(a.base, sid, a.requirements)
    st = lr.Stats()
    stop = time.time() + a.seconds
    proc: dict = {}
    tasks = [lr.sampler(a.pid, stop, proc)]
    tasks += [lr.person(a.base, sid, p, i, st, stop, 30, info["elements"], power=i < a.people // 3 and i % 3 == 0)
              for i, p in enumerate(ppl)]
    if not a.only_roles:
        tasks += [verifier(a.base, sid, p, i, st, stop, a.write_every, reqs, a.people) for i, p in enumerate(ppl)]
    await asyncio.gather(*tasks)
    total = sum(len(v) for v in st.lat.values())
    print(f"study {sid}: {a.people} people, {a.seconds:.0f} s, {a.requirements} requirements, "
          f"{'class load only' if a.only_roles else 'class load + verification'}")
    print(f"{'route':28s} {'n':>6s} {'p50 ms':>8s} {'p95 ms':>8s} {'max ms':>8s} {'errors':>7s}")
    for route in sorted(st.lat):
        v = st.lat[route]
        print(f"{route:28s} {len(v):6d} {lr.pct(v, .5):8.0f} {lr.pct(v, .95):8.0f} {max(v):8.0f} {st.err[route]:7d}")
    for route, codes in st.codes.items():
        print(f"  {route}: " + ", ".join(f"HTTP {k} x{v}" for k, v in sorted(codes.items())))
    print(f"requests {total} ({total / a.seconds:.1f}/s), ws messages {st.ws_msgs}, ws errors {st.ws_errors}")
    if proc:
        print(f"server cpu mean {proc['cpu_mean']:.0f} % max {proc['cpu_max']:.0f} %, rss {proc['rss_start']:.0f} -> {proc['rss_max']:.0f} MB")


if __name__ == "__main__":
    asyncio.run(main())
