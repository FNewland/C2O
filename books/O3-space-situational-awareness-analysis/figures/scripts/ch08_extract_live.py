"""Extract Chapter 8 aggregates (source-sink forecast fans, hindcast, breakup detections)
from an Orrery live snapshot. Usage (from book/):
    python figures/scripts/ch08_extract_live.py /tmp/<copy-of>/live.db
Writes figures/scripts/ch08_live.json (aggregates only). Work on a COPY of the database."""
import json
import os
import sqlite3
import sys
from collections import Counter
from datetime import datetime, timezone

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))

from orrery.store.schema import get_engine                      # noqa: E402
from orrery.risk.environment import orbits_data as od            # noqa: E402

NOW = datetime(2026, 11, 13, 12, tzinfo=timezone.utc)


def main(db):
    eng = get_engine(f"sqlite:///{db}")
    pop = od.load_population(eng, NOW, use_cache=False)
    snap = od.snapshot(pop, NOW)
    us = pop.in_orbit(NOW.timestamp()) & pop.has_state
    t50 = od.flux_table(pop, us, NOW, alt_step=50.0)
    avg = od.collision_rate_now(pop, NOW, latitude=False, alt_step=50.0)
    fc = od.run_forecast(eng, pop, NOW, t50, years=20, members=120, rate_now=snap.collision_rate,
                         rate_now_shell_avg=avg)
    con = sqlite3.connect(db)
    bk = [json.loads(r[0]) for r in con.execute("select body from index_values where \"index\"='orbit_event'")]
    bk = [b for b in bk if b.get("label") == "breakup"]
    fa = Counter(b["components"]["first_appearance"][:10] for b in bk)
    yrs = Counter(int(str(b["components"]["designator"])[:4]) // 10 * 10 for b in bk)
    out = {"label": "Orrery live snapshot, 13 Nov 2026", "forecast": {k: v for k, v in fc.items() if k != "plans"},
           "plans": [{k: p[k] for k in ("id", "to_deploy", "alt_km", "by_years")} for p in fc.get("plans", [])],
           "breakups": {"n": len(bk), "first_appearance_by_day": sorted(fa.items()),
                        "launch_decade": sorted(yrs.items())}}
    with open(os.path.join(HERE, "ch08_live.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    print("wrote ch08_live.json")


if __name__ == "__main__":
    main(sys.argv[1])
