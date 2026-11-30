"""Extract the aggregates used by the Chapter 5-7 figures from an Orrery live snapshot.

Usage (from book/):  python figures/scripts/ch05_extract_live.py /tmp/<copy-of>/live.db
Writes figures/scripts/ch05_live.json, ch06_live.json and ch07_live.json. Aggregates only
(counts per band, histograms, quantiles): no element sets are written, so the figure
scripts run without the snapshot. Source: Orrery live snapshot, 13 Nov 2026. Work on a
COPY of the database: Orrery writes caches.
"""
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))

from orrery.store.schema import get_engine                      # noqa: E402
from orrery.store import repo                                    # noqa: E402
from orrery.core import models as m                              # noqa: E402
from orrery.risk.core import flux as fx                          # noqa: E402
from orrery.risk.environment import orbits_data as od            # noqa: E402
from orrery.risk.environment import orbits_model as om           # noqa: E402
from orrery.analytics import conjunction as cj                   # noqa: E402

NOW = datetime(2026, 11, 13, 12, tzinfo=timezone.utc)
LOGBINS = np.arange(-12.0, 0.01, 0.25)
LABEL = "Orrery live snapshot, 13 Nov 2026"


def dump(name, obj):
    with open(os.path.join(HERE, name), "w") as f:
        json.dump(obj, f, indent=1, default=float)
    print("wrote", name, flush=True)


def hist(x):
    return np.histogram(np.log10(x), LOGBINS)[0].tolist() if len(x) else None


def main(db):
    eng = get_engine(f"sqlite:///{db}")
    pop = od.load_population(eng, NOW, use_cache=False)
    us = pop.in_orbit(NOW.timestamp()) & pop.has_state
    inorb = pop.in_orbit(NOW.timestamp())
    # ------------------------------------------------------------- chapter 5
    tab = od.flux_table(pop, us, NOW, latitude=True)
    tab_avg = od.flux_table(pop, us, NOW, latitude=False)
    leo = [k for k, b in enumerate(tab.band_ids) if b.startswith("LEO-")]
    allr, avgr = fx.pairwise_collision_rate_per_shell(tab), fx.pairwise_collision_rate_per_shell(tab_avg)
    srl = fx.pairwise_collision_rate_per_shell(tab, involving=["S"])
    sra = fx.pairwise_collision_rate_per_shell(tab_avg, involving=["S"])
    leo_mask = us & (pop.apogee < 2000)
    recon = []
    for y in range(2005, 2027):
        at = datetime(y, 7, 1, tzinfo=timezone.utc) if y < 2026 else NOW
        s = od.snapshot(pop, at)
        recon.append({"year": y, "coverage": s.coverage, "objects": s.metrics["objects"],
                      "with_orbit": s.metrics["objects_with_orbit"],
                      "rate_all_pairs": s.metrics["collision_rate_all_pairs"], "crash_days": s.crash_days})
        print("recon", y, flush=True)
    dump("ch05_live.json", {
        "label": LABEL, "in_orbit": int(inorb.sum()), "with_orbit": int(us.sum()),
        "by_type": {k: int((inorb & (pop.otype == k)).sum()) for k in ("payload", "rocket_body", "debris", "unknown", "analyst")},
        "by_regime": {k: int((us & (pop.regime == k)).sum()) for k in ("LEO", "MEO", "GEO", "HEO", "HIGH")},
        "species": {k: int((us & (pop.species == k)).sum()) for k in om.SPECIES},
        "band_lo_km": [float(tab.alt_lo[k]) for k in leo],
        "band_counts_by_group": {g: tab.n[j][leo].sum(axis=1).tolist() for j, g in enumerate(tab.groups)},
        "band_density_km3": [float(tab.n[:, k].sum() / tab.volume_km3[k]) for k in leo],
        "inc_hist_leo": {sp: np.histogram(pop.inc[leo_mask & (pop.species == sp)], bins=np.arange(0, 181, 1))[0].tolist()
                         for sp in om.SPECIES},
        "reconstruction": recon,
        "rate_lat": sum(allr.values()), "rate_avg": sum(avgr.values()),
        "crash_lat_days": om.crash_clock_days(srl), "crash_avg_days": om.crash_clock_days(sra),
        "band_rate_lat": [allr.get(tab.band_ids[k], 0.0) for k in leo],
        "band_rate_avg": [avgr.get(tab.band_ids[k], 0.0) for k in leo]})
    # ------------------------------------------------------------- chapters 6 and 7
    sel = np.flatnonzero(us)
    lam, _ = fx.collision_rates([(pop.objs[i], pop.summaries[i]) for i in sel], tab)
    rows = repo.load(eng, m.ConjunctionEvent)
    starlink = {int(n) for n, nm in zip(pop.norad, pop.name) if str(nm).upper().startswith("STARLINK")}
    out6 = {"label": LABEL, "logbins": LOGBINS.tolist(), "sources": {}}
    sl_pc = []
    for src in ("orrery", "socrates", "spacetrack_cdm"):
        rr = [r for r in rows if r.source == src]
        fl = [cj.event_flags_of(r) for r in rr]
        pc = np.array([r.pc for r in rr if r.pc is not None and r.pc > 0])
        pcd = np.array([r.pc for r, f in zip(rr, fl) if r.pc is not None and r.pc > 0 and f["diluted"]])
        pm = np.array([r.pc_max for r in rr if r.pc_max is not None and r.pc_max > 0])
        miss = np.array([r.miss_m for r in rr if r.miss_m is not None])
        out6["sources"][src] = {
            "events": len(rr), "with_pc": int(pc.size), "with_max_pc": int(pm.size),
            "diluted": int(sum(f["diluted"] for f in fl)),
            "hist_pc": hist(pc), "hist_pc_diluted": hist(pcd), "hist_max_pc": hist(pm),
            "pc_ge": {f"{t:g}": int((pc >= t).sum()) for t in (1e-3, 1e-4, 1e-5, 1e-6, 3e-7)},
            "max_pc_ge": {f"{t:g}": int((pm >= t).sum()) for t in (1e-3, 1e-4, 1e-5)},
            "miss_m_quantiles": np.percentile(miss, [10, 50, 90]).tolist() if miss.size else None}
        if src == "orrery":
            sl_pc = [r.pc for r, f in zip(rr, fl) if r.pc and r.pc > 0 and not f["diluted"]
                     and (int(r.primary) in starlink or int(r.secondary) in starlink)]
    out6["lambda_quantiles"] = np.nanpercentile(lam, [5, 25, 50, 75, 95, 99]).tolist()
    out6["lambda_by_species_median"] = {sp: float(np.nanmedian(lam[pop.species[sel] == sp])) for sp in om.SPECIES}
    dump("ch06_live.json", out6)
    snap = od.snapshot(pop, NOW)
    ar = od.avoidance_residual(eng)
    dump("ch07_live.json", {
        "label": LABEL, "starlink_nondiluted_pc_log10": np.sort(np.log10(sl_pc)).round(4).tolist(),
        "mvr_reasons": Counter(pop.mvr_reason[i] for i in np.flatnonzero(us & (pop.species == "S"))).most_common(),
        "evidence": pop.evidence, "species": {k: int((us & (pop.species == k)).sum()) for k in om.SPECIES},
        "rate_all_pairs": snap.metrics["collision_rate_all_pairs"], "crash_rate": snap.metrics["crash_rate"],
        "rate_with_avoidance": snap.collision_rate, "eps_eff": snap.metrics["eps_avoid"],
        "crash_days": snap.crash_days, "nonmanoeuvrable_share": snap.metrics["nonmanoeuvrable_share"],
        "avoidance_residual": {k: list(v) for k, v in ar.items() if k in ("SPXS", "SpaceX (Starlink)", "default")}})


if __name__ == "__main__":
    main(sys.argv[1])
