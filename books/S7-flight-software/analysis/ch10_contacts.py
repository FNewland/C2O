#!/usr/bin/env python3
"""S7 Ch. 10/11 -- EOSAT-1 contact windows used by the storage and uplink analyses.

Propagates the canonical TLE (sim/configs/eosat1/orbit.yaml) for 48 h from the
mission T-0 epoch with the simulator's own SGP4 propagator and contact predictor
(smo_common.orbit.propagator.OrbitPropagator.contact_windows, 10 s step), for
  * the routine five-station network (all stations in orbit.yaml), and
  * the two-station LEOP/commissioning network (Iqaluit + Troll).
The simulator package is run read-only as a library, exactly as
sim/tools/pass_gap_analysis.py does; nothing in sim/ is changed.

Independent check: the five-station statistics must reproduce O1 NUMBER_LOG
(103 passes per 48 h, mean 7.5 min, max 9.5 min, median gap 33.3 min, max gap
79.3 min) and the Iqaluit + Troll pass count (40 per 48 h).

Output: ch10_contacts.json (windows as seconds from T-0, plus statistics).
"""
from __future__ import annotations

import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-common" / "src"))

from smo_common.config.loader import load_orbit_config  # noqa: E402
from smo_common.orbit.propagator import OrbitPropagator, GroundStation  # noqa: E402

HOURS = 48.0
STEP_S = 10.0


def windows_for(names: list[str] | None):
    cfg = load_orbit_config(CFG)
    stations = [GroundStation(name=g.name, lat_deg=g.lat_deg, lon_deg=g.lon_deg,
                              alt_km=g.alt_km, min_elevation_deg=g.min_elevation_deg)
                for g in cfg.ground_stations if names is None or g.name in names]
    prop = OrbitPropagator(cfg.tle_line1, cfg.tle_line2, ground_stations=stations,
                           earth_radius_km=cfg.earth_radius_km)
    raw = yaml.safe_load((CFG / "orbit.yaml").read_text()) or {}
    t0 = datetime.fromisoformat(raw["t0_epoch"].replace("Z", "+00:00"))
    prop.reset(t0)
    wins = prop.contact_windows(duration_s=HOURS * 3600.0, step_s=STEP_S)
    out = []
    for w in wins:
        aos = datetime.fromisoformat(w["aos"])
        if aos.tzinfo is None:
            aos = aos.replace(tzinfo=timezone.utc)
        t_aos = (aos - t0).total_seconds()
        out.append({"gs": w["gs_name"], "aos_s": t_aos, "dur_s": w["duration_s"],
                    "los_s": t_aos + w["duration_s"],
                    "max_el_deg": w["max_elevation_deg"]})
    return out, [s.name for s in stations]


def merged_gaps(wins):
    """Gaps between the end of one contact and the start of the next, any station,
    after merging overlapping windows (two stations seeing the spacecraft at once)."""
    iv = sorted((w["aos_s"], w["los_s"]) for w in wins)
    merged = [list(iv[0])]
    for a, b in iv[1:]:
        if a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    gaps = [merged[i + 1][0] - merged[i][1] for i in range(len(merged) - 1)]
    return merged, gaps


def o1_gaps(wins):
    """O1 / sim/tools/pass_gap_analysis.py convention: LOS[i] -> AOS[i+1] for
    windows sorted by AOS, keeping positive values only."""
    w = sorted(wins, key=lambda x: x["aos_s"])
    g = [w[i + 1]["aos_s"] - w[i]["los_s"] for i in range(len(w) - 1)]
    return [x for x in g if x > 0]


def stats(wins):
    durs = [w["dur_s"] for w in wins]
    _, gaps = merged_gaps(wins)
    g1 = o1_gaps(wins)
    return {"gap_o1_median_min": statistics.median(g1) / 60, "gap_o1_max_min": max(g1) / 60,
            "passes_48h": len(wins), "passes_per_day": len(wins) / (HOURS / 24),
            "dur_mean_min": statistics.mean(durs) / 60, "dur_max_min": max(durs) / 60,
            "dur_min_min": min(durs) / 60, "dur_max_s": max(durs),
            "gap_median_min": statistics.median(gaps) / 60, "gap_max_min": max(gaps) / 60,
            "passes_ge10_per_day": sum(1 for w in wins if w["max_el_deg"] >= 10.0) / (HOURS / 24)}


def main():
    all5, names5 = windows_for(None)
    leop, names2 = windows_for(["Iqaluit", "Troll"])
    res = {"t_hours": HOURS, "step_s": STEP_S,
           "routine": {"stations": names5, "stats": stats(all5), "windows": all5},
           "leop": {"stations": names2, "stats": stats(leop), "windows": leop}}
    s = res["routine"]["stats"]
    o1 = {"passes_48h": 103, "dur_mean_min": 7.5, "dur_max_min": 9.5,
          "gap_o1_median_min": 33.3, "gap_o1_max_min": 79.3}
    res["check_vs_O1"] = {k: {"here": round(s[k], 1), "O1": v,
                              "ok": abs(s[k] - v) <= 0.15 + 0.01 * abs(v)} for k, v in o1.items()}
    res["check_vs_O1"]["leop_passes_48h"] = {"here": res["leop"]["stats"]["passes_48h"], "O1": 40,
                                            "ok": res["leop"]["stats"]["passes_48h"] == 40}
    (HERE / "ch10_contacts.json").write_text(json.dumps(res, indent=1))
    for net in ("routine", "leop"):
        print(net, {k: round(v, 2) for k, v in res[net]["stats"].items()})
    print("check vs O1:", res["check_vs_O1"])


if __name__ == "__main__":
    main()
