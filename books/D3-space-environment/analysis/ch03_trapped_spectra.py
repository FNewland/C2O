"""D3 Chapter 3: trapped proton and electron spectra and fluence for EOSAT-1 (AP-8/AE-8).

Inputs: orbit.yaml TLE (SGP4, 7 days at 60 s, WGS-84 geodetic); AP-8 MIN/MAX and AE-8 MIN/MAX
[SAWYER1976, VETTE1991] through IRBEM (SpacePy 0.7) [IRBEM]; active phase 2 yr (prop.yaml),
design life 3 yr (eps.yaml, series baseline); ground stations (orbit.yaml).

Method A (baseline, ECSS-E-ST-10-04 9.2.1.1b and e): IRBEM fly_in_nasa_aeap1 -- B/B0 and L from
the field model Table 9-1 pairs with each AE-8/AP-8 map -- with the orbit locations translated
eastward by 0.3 deg/yr since 1960 (9.2.1.1e NOTE) to follow the SAA drift.
Method A0: as A without the drift translation (SAA at the model-epoch position).
Method B (sensitivity): B/B0 and L from IGRF (IRBEM, 2025 coefficients) for the actual date,
fed to get_ae8_ap8_flux.

Run: python3 analysis/ch03_trapped_spectra.py -> analysis/ch03_trapped_spectra.out.json
"""
from __future__ import annotations

import math
import sys
from datetime import datetime, timezone

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ch01_04_common import (HERE, YEAR_S, track, circular_track, aep8_fly,  # noqa: E402
                            aep8_flux, irbem_Lm_B, load_orbit, geodetic_to_ecef, write_json)

EP = [0.1, 0.5, 1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 70, 100, 150, 200, 300, 400]
EE = [0.04, 0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 7.0]
SAA_BOX = (-60.0, 10.0, -110.0, 40.0)     # lat_min, lat_max, lon_min, lon_max (geographic)
T_MISSION = 2026.64                         # decimal year of the TLE epoch (2026-08-20)
SHIFT = 0.3 * (T_MISSION - 1960.0)          # deg east, ECSS-E-ST-10-04 9.2.1.1e NOTE


def wrap(lon):
    return (np.asarray(lon) + 180.0) % 360.0 - 180.0


def in_box(lat, lon, box=SAA_BOX):
    return (lat >= box[0]) & (lat <= box[1]) & (lon >= box[2]) & (lon <= box[3])


def runs(mask):
    n, prev = 0, False
    for v in mask:
        if v and not prev:
            n += 1
        prev = v
    return n


def elevation(st, r_ecef):
    x, y, z = geodetic_to_ecef(st["lat_deg"], st["lon_deg"], st["alt_km"])
    s = np.array([x, y, z])
    d = r_ecef - s
    la, lo = math.radians(st["lat_deg"]), math.radians(st["lon_deg"])
    up = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
    return np.degrees(np.arcsin((d @ up) / np.linalg.norm(d, axis=1)))


def main():
    R = {"E_p": EP, "E_e": EE}
    tr = track(24 * 7, 60.0)
    t, lat, lon, h = tr["t"], tr["lat"], tr["lon"], tr["h"]
    N = len(lat)
    R["n_samples"] = N

    R["lon_shift_deg"] = SHIFT
    lon_m = wrap(lon + SHIFT)
    fl = {}
    for key, part, model, E in (("AP8MIN", "p", "MIN", EP), ("AP8MAX", "p", "MAX", EP),
                                ("AE8MAX", "e", "MAX", EE), ("AE8MIN", "e", "MIN", EE)):
        fl[key] = aep8_fly(t, lat, lon_m, h, E, model, part, "INT")
    flA0_p = aep8_fly(t, lat, lon, h, EP, "MIN", "p", "INT")
    flA0_e = aep8_fly(t, lat, lon, h, EE, "MAX", "e", "INT")
    # Method B: current-field B/B0 and L
    L, Bl, Bmin = irbem_Lm_B(t, lat, lon, h)
    flB_p = aep8_flux(Bl / Bmin, L, EP, "MIN", "p", "INT")
    flB_e = aep8_flux(Bl / Bmin, L, EE, "MAX", "e", "INT")

    # --- orbit averages and fluences
    for key, E in (("AP8MIN", EP), ("AP8MAX", EP), ("AE8MAX", EE), ("AE8MIN", EE)):
        avg = fl[key].mean(axis=0)
        R[f"{key}_avg_int"] = dict(zip(map(str, E), avg.tolist()))
        R[f"{key}_fluence_2yr"] = dict(zip(map(str, E), (avg * 2 * YEAR_S).tolist()))
        R[f"{key}_fluence_3yr"] = dict(zip(map(str, E), (avg * 3 * YEAR_S).tolist()))
    R["methodB_AP8MIN_avg_int"] = dict(zip(map(str, EP), flB_p.mean(0).tolist()))
    R["methodB_AE8MAX_avg_int"] = dict(zip(map(str, EE), flB_e.mean(0).tolist()))
    i10, i1e = EP.index(10), EE.index(1.0)
    R["methodA0_AP8MIN_avg_int"] = dict(zip(map(str, EP), flA0_p.mean(0).tolist()))
    R["methodA0_AE8MAX_avg_int"] = dict(zip(map(str, EE), flA0_e.mean(0).tolist()))
    R["ratio_A0_over_A_p10"] = float(flA0_p[:, i10].mean() / fl["AP8MIN"][:, i10].mean())
    R["ratio_A0_over_A_e1"] = float(flA0_e[:, i1e].mean() / fl["AE8MAX"][:, i1e].mean())
    R["ratio_B_over_A_p10"] = float(flB_p[:, i10].mean() / fl["AP8MIN"][:, i10].mean())
    R["ratio_B_over_A_e1"] = float(flB_e[:, i1e].mean() / fl["AE8MAX"][:, i1e].mean())
    R["ratio_AP8MAX_over_MIN_p10"] = float(fl["AP8MAX"][:, i10].mean() / fl["AP8MIN"][:, i10].mean())
    R["ratio_AE8MAX_over_MIN_e1"] = float(fl["AE8MAX"][:, i1e].mean() / fl["AE8MIN"][:, i1e].mean())

    # SAA location in each method: flux-weighted mean longitude of >10 MeV protons
    w = fl["AP8MIN"][:, i10]
    box = in_box(lat, lon)
    R["saa_centroid_lon_A"] = float(np.sum(w * lon * box) / np.sum(w * box))
    R["saa_centroid_lat_A"] = float(np.sum(w * lat * box) / np.sum(w * box))
    wA0 = flA0_p[:, i10]
    R["saa_centroid_lon_A0"] = float(np.sum(wA0 * lon * box) / np.sum(wA0 * box))
    R["saa_centroid_lat_A0"] = float(np.sum(wA0 * lat * box) / np.sum(wA0 * box))
    wB = flB_p[:, i10]
    R["saa_centroid_lon_B"] = float(np.sum(wB * lon * box) / np.sum(wB * box))
    R["saa_centroid_lat_B"] = float(np.sum(wB * lat * box) / np.sum(wB * box))

    # --- SAA share and high-latitude electron share
    R["saa_box"] = SAA_BOX
    R["saa_box_time_pct"] = float(100 * box.mean())
    R["saa_share_p10_pct"] = float(100 * w[box].sum() / w.sum())
    for E in (1, 30, 100):
        wE = fl["AP8MIN"][:, EP.index(E)]
        R[f"saa_share_p{E}_pct"] = float(100 * wE[box].sum() / wE.sum())
    we = fl["AE8MAX"][:, i1e]
    R["saa_share_e1_pct"] = float(100 * we[box].sum() / we.sum())
    R["horn_share_e1_pct"] = float(100 * we[~box].sum() / we.sum())
    R["pct_time_p10_nonzero"] = float(100 * np.mean(w > 0))
    thr = 1.0
    R["pct_time_p10_gt1"] = float(100 * np.mean(w > thr))
    R["saa_p10_gt1_passes_per_day"] = runs(w > thr) / 7.0
    R["p10_max_on_track"] = float(w.max())
    R["e1_max_on_track"] = float(we.max())
    R["pct_time_e1_gt1e3"] = float(100 * np.mean(we > 1e3))
    R["pct_time_e1_gt1e3_outside_saa"] = float(100 * np.mean((we > 1e3) & ~box))

    # --- checks
    import spacepy.irbempy as ib
    j = int(np.argmax(w))
    R["check_single_point_p10"] = {"batch": float(flB_p[j, i10]), "spacepy_get_AEP8": float(
        ib.get_AEP8(10.0, [float(Bl[j] / Bmin[j]), float(L[j])], model="MIN", fluxtype="INT", particles="p"))}
    t1970 = [datetime(1970, 1, 1, tzinfo=timezone.utc)] * 50
    a = aep8_fly(t1970, lat[:50], lon_m[:50], h[:50], [10], "MIN", "p")[:, 0]
    R["check_date_independence_maxdiff"] = float(np.max(np.abs(a - fl["AP8MIN"][:50, i10])))
    avgp = fl["AP8MIN"].mean(0)
    R["check_monotone_p"] = bool(np.all(np.diff(avgp) <= 1e-9))
    # differential vs integral: integrate DIFF between 10 and 30 MeV on a fine grid (sub-sample)
    sub = slice(0, N, 7)
    Eg = np.geomspace(10, 30, 21)
    dif = aep8_fly([t[k] for k in range(0, N, 7)], lat[sub], lon_m[sub], h[sub], Eg, "MIN", "p", "DIFF").mean(0)
    integ = float(np.sum(0.5 * (dif[1:] + dif[:-1]) * np.diff(Eg)))
    ii = aep8_fly([t[k] for k in range(0, N, 7)], lat[sub], lon_m[sub], h[sub], [10, 30], "MIN", "p", "INT").mean(0)
    R["check_diff_integral_10_30"] = {"from_diff": integ, "from_int": float(ii[0] - ii[1])}

    # --- station passes and electron horns (problem 6)
    st = {s["name"]: s for s in load_orbit()["ground_stations"]}
    for name in ("Troll", "O'Higgins", "Svalbard"):
        el = elevation(st[name], tr["r_ecef"])
        vis = el > st[name]["min_elevation_deg"]
        R[f"{name}_vis_pct"] = float(100 * vis.mean())
        R[f"{name}_vis_time_with_e1_gt1e3_pct"] = float(100 * np.mean(we[vis] > 1e3)) if vis.any() else 0.0
        # passes with any sample above 1e3
        k, inpass, hit, npass, nhit = 0, False, False, 0, 0
        for v, f in zip(vis, we):
            if v and not inpass:
                inpass, hit = True, False; npass += 1
            if v and f > 1e3:
                hit = True
            if not v and inpass:
                inpass = False; nhit += hit
        R[f"{name}_passes_7d"] = npass
        R[f"{name}_passes_touching_e1_gt1e3"] = nhit

    # --- timeline cache (first 24 h) and spectra for figures
    n1 = 24 * 60
    np.savez(HERE / "ch03_timeline.npz", tmin=np.arange(n1), lat=lat[:n1], lon=lon[:n1],
             p10=fl["AP8MIN"][:n1, i10], e1=fl["AE8MAX"][:n1, i1e], box=box[:n1])
    np.savez(HERE / "ch03_spectra.npz", EP=EP, EE=EE,
             **{k: fl[k].mean(0) for k in fl}, B_p=flB_p.mean(0), B_e=flB_e.mean(0),
             A0_p=flA0_p.mean(0), A0_e=flA0_e.mean(0))

    # --- altitude and inclination sweeps (idealised circular orbits, 7 d at 60 s)
    sweep_alt = {}
    for alt in (400, 513, 600, 800):
        c = circular_track(alt, 97.39, days=7, step_s=60)
        p = aep8_fly(c["t"], c["lat"], wrap(c["lon"] + SHIFT), c["h"], [10], "MIN", "p")[:, 0].mean()
        e = aep8_fly(c["t"], c["lat"], wrap(c["lon"] + SHIFT), c["h"], [1.0], "MAX", "e")[:, 0].mean()
        sweep_alt[alt] = {"p10_avg": float(p), "p10_fluence_2yr": float(p * 2 * YEAR_S),
                          "e1_avg": float(e), "e1_fluence_2yr": float(e * 2 * YEAR_S)}
    R["sweep_alt"] = sweep_alt
    sweep_inc = {}
    for inc in (0, 15, 30, 45, 51.6, 60, 75, 97.39):
        c = circular_track(513, inc, days=7, step_s=60)
        p = aep8_fly(c["t"], c["lat"], wrap(c["lon"] + SHIFT), c["h"], [10], "MIN", "p")[:, 0].mean()
        e = aep8_fly(c["t"], c["lat"], wrap(c["lon"] + SHIFT), c["h"], [1.0], "MAX", "e")[:, 0].mean()
        sweep_inc[inc] = {"p10_avg": float(p), "p10_fluence_2yr": float(p * 2 * YEAR_S),
                          "e1_avg": float(e), "e1_fluence_2yr": float(e * 2 * YEAR_S)}
    R["sweep_inc"] = sweep_inc
    R["check_circular_vs_tle_513_p10_ratio"] = sweep_alt[513]["p10_avg"] / float(w.mean())

    # problems
    import json as _j
    gc = _j.loads((HERE / "ch02_igrf_track.out.json").read_text())["gc_p10_L1p2"]
    R["problems"] = {"p1_drifts_in_11min": 660.0 / gc["drift_period_s_eq"],
                     "p4_ratio_p": 1 / R["ratio_AP8MAX_over_MIN_p10"], "p4_ratio_e": R["ratio_AE8MAX_over_MIN_e1"],
                     "p5_twice_2yr_p10": 2 * R["AP8MIN_fluence_2yr"]["10"],
                     "p8_mean_400_513": 0.5 * (sweep_alt[400]["p10_avg"] + sweep_alt[513]["p10_avg"]),
                     "p8_ratio_to_513": 0.5 * (sweep_alt[400]["p10_avg"] + sweep_alt[513]["p10_avg"]) / sweep_alt[513]["p10_avg"],
                     "AE8MIN_e1_avg": float(fl["AE8MIN"][:, i1e].mean()),
                     "troll_frac": R["Troll_passes_touching_e1_gt1e3"] / R["Troll_passes_7d"]}
    write_json(R, HERE / "ch03_trapped_spectra.out.json")
    for k, v in R.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
