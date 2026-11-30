"""Ch03: which facts does the public record hold for objects in orbit? Share of on-orbit
catalogued objects (no decay date; analyst objects excluded) with each field filled in
Orrery's merged object record, by object type.

Data: Orrery live snapshot, 13 Nov 2026 (aggregate shares only). With the snapshot database
present (ORRERY_BOOK_LIVE_DB, default /tmp/w1/live.db) the shares are rebuilt and cached in
ch03_field_coverage.json; otherwise the cache is used. Deterministic.
Run from book/: python figures/scripts/ch03_field_coverage.py
"""
import json, os, pathlib, sqlite3  # reference time 2026-11-13T22:44Z
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch03_field_coverage.pdf"
CACHE = HERE / "ch03_field_coverage.json"
DB = os.environ.get("ORRERY_BOOK_LIVE_DB", "/tmp/w1/live.db")
TYPES = ["payload", "rocket_body", "debris"]
FIELDS = [("state", "Orbit with epoch < 48 h old"), ("owner", "Owner (launching state)"),
          ("status", "Operational status code"), ("rcs_m2", "Radar cross-section"),
          ("operator", "Operator"), ("mass_kg", "Mass"), ("mission_type", "Mission type"),
          ("area_m2", "Mean cross-section area (DISCOS)"), ("end_of_mission", "End-of-mission date")]


def build():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    with_state = {r[0] for r in con.execute(
        "select distinct norad_id from latest_orbit_states where epoch >= '2026-11-11 22:44'")}
    cnt = {t: {f: 0 for f, _ in FIELDS} for t in TYPES}
    tot = {t: 0 for t in TYPES}
    for nid, typ, body in con.execute("select norad_id, object_type, body from objects "
                                      "where decay_date is null"):
        if typ not in TYPES:
            continue
        b = json.loads(body)
        tot[typ] += 1
        for f, _ in FIELDS:
            v = (nid in with_state) if f == "state" else b.get(f)
            if v is not False and v not in (None, "", [], {}):
                cnt[typ][f] += 1
    return {"totals": tot, "share": {t: {f: cnt[t][f] / max(tot[t], 1) for f, _ in FIELDS} for t in TYPES},
            "as_of": "2026-11-13"}


if os.path.exists(DB):
    data = build()
    CACHE.write_text(json.dumps(data, indent=0))
else:
    data = json.loads(CACHE.read_text())

plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(6.3, 3.9))
y = np.arange(len(FIELDS))[::-1]
h = 0.26
style = {"payload": ("#0072B2", "", "Payloads"), "rocket_body": ("#E69F00", "///", "Rocket bodies"),
         "debris": ("#009E73", "...", "Debris")}
for k, t in enumerate(TYPES):
    c, hatch, lab = style[t]
    v = [100 * data["share"][t][f] for f, _ in FIELDS]
    ax.barh(y + (1 - k) * h, v, height=h, color=c, hatch=hatch, edgecolor="white", lw=0.3,
            label=f"{lab} (n={data['totals'][t]:,})")
ax.set_yticks(y)
ax.set_yticklabels([lab for _, lab in FIELDS], fontsize=9)
ax.set_xlim(0, 100)
ax.set_xlabel("Share of on-orbit objects with the field filled (%)")
ax.grid(True, axis="x", color="0.92", lw=0.5)
ax.legend(frameon=False, fontsize=8.5, loc="lower right")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
print(json.dumps(data["share"], indent=1))
