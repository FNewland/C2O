#!/usr/bin/env python3
"""Load of the guided view (WP7, winter 2027): what N browsers add on top of scripts/load_roles.py.

Each simulated person polls as frontend/src/guide/useFacts.ts does: the guide state every 15 s,
and every 30 s the study, elements, requirement tree, stakeholders, modes, ground stations,
trades, analyses, conflicts, negotiations, allocation ledger, interfaces, options and pending
changes; now and then one confirms an analysis input. Run it beside load_roles.py on the same
study to see the two together.

    python scripts/load_guide.py --base http://127.0.0.1:8765 --study <id> --people 40 --seconds 60

Prints per-route latency (p50, p95, max) and errors. Invented people only.
"""
from __future__ import annotations

import argparse
import asyncio
import random
import statistics
import time
from collections import defaultdict
from urllib.parse import quote

import httpx

SLOW = ["/api/studies/{s}", "/api/studies/{s}/elements", "/api/requirements/tree?study_id={s}", "/api/studies/{s}/stakeholders",
        "/api/studies/{s}/modes", "/api/studies/{s}/ground-stations", "/api/studies/{s}/trades", "/api/studies/{s}/analyses",
        "/api/studies/{s}/conflicts", "/api/studies/{s}/negotiations", "/api/studies/{s}/allocation-ledger",
        "/api/studies/{s}/interfaces", "/api/studies/{s}/options", "/api/studies/{s}/team/pending"]


async def person(base: str, sid: str, i: int, stop: float, lat: dict, errs: dict) -> None:
    h = {"X-Goog-Authenticated-User-Email": f"accounts.google.com:load{i}.t@c2o.live", "X-C2O-Name": quote(f"Load{i} Testperson"), "X-C2O-Seat": "customer"}
    async with httpx.AsyncClient(base_url=base, headers=h, timeout=30) as c:
        await asyncio.sleep(random.random() * 15)
        nxt_fast = nxt_slow = 0.0
        while time.time() < stop:
            now = time.time()
            todo = []
            if now >= nxt_fast:
                todo.append(("guide", "GET", f"/api/guide/{sid}", None)); nxt_fast = now + 15
            if now >= nxt_slow:
                todo += [(u.split("{s}")[-1].split("?")[0] or "study", "GET", u.format(s=sid), None) for u in SLOW]; nxt_slow = now + 30
                if random.random() < 0.2:
                    todo.append(("guide put input", "PUT", f"/api/guide/{sid}/inputs/mission.lifetime", {"state": "defined", "value": 3}))
            for name, method, url, body in todo:
                t0 = time.perf_counter()
                try:
                    r = await c.request(method, url, json=body)
                    lat[name].append((time.perf_counter() - t0) * 1000)
                    if r.status_code >= 400 and not (r.status_code == 403 and "put" in name):
                        errs[f"{name} {r.status_code}"] += 1
                except Exception as e:  # noqa: BLE001
                    errs[f"{name} {type(e).__name__}"] += 1
            await asyncio.sleep(1)


async def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://127.0.0.1:8765")
    ap.add_argument("--study", required=True)
    ap.add_argument("--people", type=int, default=40)
    ap.add_argument("--seconds", type=int, default=60)
    a = ap.parse_args()
    lat: dict[str, list[float]] = defaultdict(list)
    errs: dict[str, int] = defaultdict(int)
    stop = time.time() + a.seconds
    await asyncio.gather(*[person(a.base, a.study, i, stop, lat, errs) for i in range(a.people)])
    total = sum(len(v) for v in lat.values())
    print(f"{a.people} people, {a.seconds} s, {total} requests ({total / a.seconds:.1f}/s)")
    print(f"{'route':28s} {'n':>5s} {'p50 ms':>8s} {'p95 ms':>8s} {'max ms':>8s}")
    for k, v in sorted(lat.items(), key=lambda kv: -statistics.median(kv[1])):
        v.sort()
        print(f"{k:28s} {len(v):5d} {statistics.median(v):8.0f} {v[int(0.95 * (len(v) - 1))]:8.0f} {v[-1]:8.0f}")
    print("errors:", dict(errs) or "none")


if __name__ == "__main__":
    asyncio.run(main())
