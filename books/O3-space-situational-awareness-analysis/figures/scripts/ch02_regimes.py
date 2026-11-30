"""Ch02: where the catalogued objects are. (a) number of objects per logarithmic bin of
mean altitude, by object type, over all regimes; (b) LEO objects per 25 km x 2 deg cell of
mean altitude and inclination.

Data: Orrery live snapshot, 13 Nov 2026: newest GP element set per object (Space-Track GP,
else CelesTrak GP), objects with no decay date; aggregate bin counts only. With the snapshot
database present (ORRERY_BOOK_LIVE_DB, default /tmp/w1/live.db) the counts are rebuilt and
cached in ch02_regimes.json; otherwise the cache is used. Deterministic.
Run from book/: python figures/scripts/ch02_regimes.py
"""
import json, os, pathlib, sqlite3
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch02_regimes.pdf"
CACHE = HERE / "ch02_regimes.json"
DB = os.environ.get("ORRERY_BOOK_LIVE_DB", "/tmp/w1/live.db")
MU, RE = 398600.4418, 6378.137
LOG_EDGES = np.logspace(np.log10(150), np.log10(60000), 81)
ALT_EDGES = np.arange(300, 2001, 25)
INC_EDGES = np.arange(0, 181, 2)
TYPES = ["payload", "rocket_body", "debris"]


def build():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    otype = {n: t for n, t in con.execute(
        "select norad_id, object_type from objects where decay_date is null")}
    best = {}
    for src in ("celestrak_gp", "spacetrack_gp"):          # Space-Track GP overrides
        for nid, body in con.execute(
                "select l.norad_id, o.body from latest_orbit_states l join orbit_states o "
                "on o.id = l.state_id where l.source = ?", (src,)):
            best[nid] = json.loads(body)
    hist = {t: np.zeros(len(LOG_EDGES) - 1, int) for t in TYPES}
    grid = np.zeros((len(ALT_EDGES) - 1, len(INC_EDGES) - 1), int)
    n_used = 0
    for nid, st in best.items():
        t = otype.get(nid)
        omm = st.get("omm") or {}
        if t not in TYPES or not omm.get("mean_motion"):
            continue
        n = omm["mean_motion"] * 2 * np.pi / 86400
        a = (MU / n**2) ** (1 / 3)
        hm = a - RE
        if hm < 100:
            continue
        n_used += 1
        hist[t] += np.histogram([hm], LOG_EDGES)[0]
        grid += np.histogram2d([hm], [omm["inclination"]], [ALT_EDGES, INC_EDGES])[0].astype(int)
    return {"log_edges": LOG_EDGES.tolist(), "hist": {t: v.tolist() for t, v in hist.items()},
            "alt_edges": ALT_EDGES.tolist(), "inc_edges": INC_EDGES.tolist(),
            "grid": grid.tolist(), "n_objects": n_used, "as_of": "2026-11-13"}


if os.path.exists(DB):
    data = build()
    CACHE.write_text(json.dumps(data))
else:
    data = json.loads(CACHE.read_text())

plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.5, 3.2), gridspec_kw={"width_ratios": [1, 1.15]})
edges = np.array(data["log_edges"])
style = {"payload": ("#0072B2", "-", "Payloads"), "rocket_body": ("#E69F00", "--", "Rocket bodies"),
         "debris": ("#009E73", ":", "Debris")}
for t in TYPES:
    c, ls, lab = style[t]
    a1.stairs(np.array(data["hist"][t]), edges, color=c, ls=ls, lw=1.4, label=lab)
a1.set_xscale("log")
a1.set_yscale("log")
a1.set_ylim(0.8, 1e5)
for x0, x1, t in [(150, 2000, "LEO"), (2000, 35286, "MEO"), (35286, 36286, "GEO")]:
    a1.axvspan(x0, x1, color="0.5", alpha=0.06 if t != "GEO" else 0.2, lw=0)
    a1.text(np.sqrt(x0 * x1) if t != "GEO" else 36000, 5e4, t, fontsize=8.5, ha="center")
a1.set_xlabel("Mean altitude $a-R_\\oplus$ (km)")
a1.set_ylabel("Objects per bin")
a1.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.6, 0.93))
g = np.array(data["grid"], float)
g[g == 0] = np.nan
im = a2.pcolormesh(data["inc_edges"], data["alt_edges"], g, norm=LogNorm(1, np.nanmax(g)),
                   cmap="viridis", shading="flat")
cb = fig.colorbar(im, ax=a2, pad=0.02)
cb.set_label("Objects per cell")
a2.set_xlabel("Inclination (deg)")
a2.set_ylabel("Mean altitude (km)")
for ax, t in ((a1, "(a)"), (a2, "(b)")):
    ax.text(-0.02, 1.06, t, transform=ax.transAxes, va="top", fontsize=10.5, fontweight="bold",
            color="black")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT, "objects", data["n_objects"])
