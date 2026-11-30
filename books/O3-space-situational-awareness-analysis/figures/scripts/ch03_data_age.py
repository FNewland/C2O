"""Ch03: how old is the newest orbit Orrery holds for each object? Cumulative distribution
of data age (snapshot time minus element-set epoch) for the newest Space-Track GP element
set per object, by object type, and for CelesTrak SupGP, with Orrery's freshness classes.

Data: Orrery live snapshot, 13 Nov 2026 (reference time 2026-11-13T22:44Z, the end of the
last ingest). Aggregate quantiles only. With the snapshot database present
(ORRERY_BOOK_LIVE_DB, default /tmp/w1/live.db) the quantiles are rebuilt and cached in
ch03_data_age.json; otherwise the cache is used. Deterministic.
Run from book/: python figures/scripts/ch03_data_age.py
"""
import json, os, pathlib, sqlite3
from datetime import datetime, timezone
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch03_data_age.pdf"
CACHE = HERE / "ch03_data_age.json"
DB = os.environ.get("ORRERY_BOOK_LIVE_DB", "/tmp/w1/live.db")
T_REF = datetime(2026, 11, 13, 22, 44, tzinfo=timezone.utc).timestamp()
Q = np.linspace(0.0, 1.0, 201)
GROUPS = [("spacetrack_gp", "payload"), ("spacetrack_gp", "rocket_body"),
          ("spacetrack_gp", "debris"), ("spacetrack_gp", "analyst"), ("celestrak_supgp", None)]


def build():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    ot = {n: t for n, t in con.execute("select norad_id, object_type from objects where decay_date is null")}
    out = {}
    for src, typ in GROUPS:
        ages = []
        for nid, ep in con.execute("select norad_id, epoch from latest_orbit_states where source = ?", (src,)):
            if typ is not None and ot.get(nid) != typ:
                continue
            e = datetime.fromisoformat(ep).replace(tzinfo=timezone.utc).timestamp()
            ages.append((T_REF - e) / 3600.0)
        a = np.array(ages)
        out[f"{src}:{typ}"] = {"n": int(a.size), "quantiles_h": np.quantile(a, Q).round(3).tolist(),
                               "share_over_48h": float((a > 48).mean()),
                               "share_over_7d": float((a > 168).mean()),
                               "share_future_epoch": float((a < 0).mean())}
    return {"q": Q.tolist(), "groups": out, "t_ref": "2026-11-13T22:44Z"}


if os.path.exists(DB):
    data = build()
    CACHE.write_text(json.dumps(data, indent=0))
else:
    data = json.loads(CACHE.read_text())

plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(6.3, 3.4))
style = {"spacetrack_gp:payload": ("#0072B2", "-", "GP, payloads"),
         "spacetrack_gp:rocket_body": ("#E69F00", "--", "GP, rocket bodies"),
         "spacetrack_gp:debris": ("#009E73", "-.", "GP, debris"),
         "spacetrack_gp:analyst": ("#CC79A7", ":", "GP, analyst objects"),
         "celestrak_supgp:None": ("black", "-", "SupGP (operator-derived)")}
q = np.array(data["q"])
for k, (c, ls, lab) in style.items():
    g = data["groups"][k]
    x = np.clip(np.array(g["quantiles_h"]), 0.1, None)
    ax.plot(x, q, color=c, ls=ls, lw=1.6 if k.startswith("spacetrack") else 1.1,
            label=f"{lab} (n={g['n']:,})")
for x, t in [(1, "fresh | recent"), (6, "recent | aging"), (48, "aging | stale"), (168, "stale | lost")]:
    ax.axvline(x, color="0.6", lw=0.6, ls=(0, (2, 2)))
    ax.text(x * 1.07, 0.03, t, rotation=90, fontsize=7.5, color="0.35", va="bottom")
ax.set_xscale("log")
ax.set_xlim(0.5, 2000)
ax.set_ylim(0, 1.0)
ax.set_xlabel("Data age at snapshot time (hours)")
ax.set_ylabel("Cumulative share of objects")
ax.grid(True, color="0.92", lw=0.5)
ax.legend(frameon=True, framealpha=0.95, edgecolor="none", fontsize=8, loc="lower right")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
