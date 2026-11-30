"""Ch01: catalogued objects in Earth orbit at the end of each year, 1957-2026, by object
type, reconstructed from catalogue launch and decay dates (survivor reconstruction).

Data: Orrery live snapshot, 13 Nov 2026 (aggregate yearly counts only). If the snapshot
database is present (ORRERY_BOOK_LIVE_DB, default /tmp/w1/live.db) the counts are rebuilt
and cached in ch01_population_history.json next to this script; otherwise the cache is used.
Deterministic. Run from book/: python figures/scripts/ch01_population_history.py
"""
import json, os, pathlib, sqlite3
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch01_population_history.pdf"
CACHE = HERE / "ch01_population_history.json"
DB = os.environ.get("ORRERY_BOOK_LIVE_DB", "/tmp/w1/live.db")
TYPES = ["payload", "rocket_body", "debris"]
# Debris inherits its parent's launch date, so a survivor reconstruction back-dates
# fragments. For the four largest events the fragments are re-dated to the event.
EVENTS = {"1999-025": "2007-01-11", "1982-092": "2021-11-15", "1993-036": "2009-02-10",
          "1997-051": "2009-02-10"}
YEARS = list(range(1957, 2027))


def build():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    rows = con.execute("select object_type, substr(launch_date,1,10), substr(decay_date,1,10), "
                       "substr(cospar_id,1,8) from objects where object_type in "
                       "('payload','rocket_body','debris') and launch_date is not null").fetchall()
    out = {t: [] for t in TYPES + ["debris_redated"]}
    for y in YEARS:
        end = f"{y}-12-31" if y < 2026 else "2026-11-13"
        for t in TYPES:
            n = sum(1 for (ty, l, d, c) in rows if ty == t and l <= end and (d is None or d > end))
            out[t].append(n)
        n = sum(1 for (ty, l, d, c) in rows if ty == "debris" and max(l, EVENTS.get(c, l)) <= end
                and (d is None or d > end))
        out["debris_redated"].append(n)
    return {"years": YEARS, "counts": out, "as_of": "2026-11-13",
            "note": "survivor reconstruction from launch/decay dates; public US catalogue"}


if os.path.exists(DB):
    data = build()
    CACHE.write_text(json.dumps(data, indent=0))
else:
    data = json.loads(CACHE.read_text())

plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(6.3, 3.4))
yrs = np.array(data["years"])
style = {"payload": ("#0072B2", "-", "o", "Payloads"),
         "rocket_body": ("#E69F00", "--", "s", "Rocket bodies"),
         "debris": ("#009E73", ":", None, "Debris, dated by parent launch"),
         "debris_redated": ("#009E73", "-.", "^", "Debris, four largest events re-dated")}
for t in TYPES + ["debris_redated"]:
    col, ls, mk, lab = style[t]
    y = np.array(data["counts"][t])
    ax.plot(yrs, y, color=col, ls=ls, lw=1.6 if mk else 1.1, marker=mk, markevery=5, ms=4, label=lab)
tot = sum(np.array(data["counts"][t]) for t in ["payload", "rocket_body", "debris_redated"])
ax.plot(yrs, tot, color="black", lw=1.2, label="Total (re-dated debris)")
for yr, txt, (tx, ty) in [(2007, "FY-1C ASAT", (1986, 25000)), (2009, "Iridium-Cosmos", (1989, 29500)),
                           (2019, "Starlink begins", (1999, 34000)),
                           (2021, "Cosmos 1408 ASAT", (2003, 38000))]:
    i = yr - yrs[0]
    ax.annotate(txt, (yr, tot[i]), xytext=(tx, ty), fontsize=8,
                arrowprops=dict(arrowstyle="-", lw=0.5, color="0.4"))
ax.set_ylim(0, 40000)
ax.set_xlabel("Year (end of year; 2026 to 13 November)")
ax.set_ylabel("Objects in orbit")
ax.set_xlim(1957, 2027)
ax.grid(True, color="0.9", lw=0.5)
ax.legend(frameon=False, loc="center left", bbox_to_anchor=(0.0, 0.55), fontsize=9)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
