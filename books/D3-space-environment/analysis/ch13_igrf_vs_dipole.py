#!/usr/bin/env python3
"""D3 Chapter 13: IGRF-14 against the simulator's tilted dipole along the EOSAT-1 orbit.

Run:  python3 ch13_igrf_vs_dipole.py      (writes ch13_igrf_vs_dipole.out.json)

Inputs: orbit.yaml TLE and epoch; IGRF-14 coefficients (ch13_igrf14_coeffs.py,
NOAA-IGRF); simulator dipole constants (smo_common/attitude.py: B0 31.2 uT at
6378.137 km, pole colatitude 9.41 deg, east longitude -72.7 deg).

Checks:
  * own IGRF synthesis against ppigrf 2.1 (independent code, same coefficients)
  * B = -grad V by central differences of the scalar potential (second route)
  * degree-1 IGRF against the closed-form centred dipole (limiting case)
  * divergence of B by finite differences (must be ~0)
"""
from __future__ import annotations

import math
import warnings
from datetime import datetime

import numpy as np

import ch13_orbitlib as L

OUT = L.HERE / "ch13_igrf_vs_dipole.out.json"


def angle_deg(a, b):
    c = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def checks(year):
    res = {}
    # 1. ppigrf comparison at four points
    import ppigrf
    pts = [(45.4, -75.7, 0.0), (-26.0, -55.0, 506.0), (78.2, 15.4, 506.0), (0.0, 100.0, 506.0)]
    dmax = 0.0
    for lat, lon, h in pts:
        r = L.geodetic_to_ecef(lat, lon, h)
        B = L.igrf_ecef(r, year)
        la, lo = math.radians(lat), math.radians(lon)
        e = np.array([-math.sin(lo), math.cos(lo), 0.0])
        n = np.array([-math.sin(la) * math.cos(lo), -math.sin(la) * math.sin(lo), math.cos(la)])
        u = np.cross(e, n)
        y = int(year); frac = year - y
        date = datetime(y, 1, 1) + (datetime(y + 1, 1, 1) - datetime(y, 1, 1)) * frac
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            Be, Bn, Bu = ppigrf.igrf(lon, lat, h, date)
        ref = np.array([float(np.squeeze(Be)), float(np.squeeze(Bn)), float(np.squeeze(Bu))])
        dmax = max(dmax, float(np.max(np.abs(np.array([B @ e, B @ n, B @ u]) - ref))))
    res["ppigrf_max_abs_diff_nT"] = dmax
    # 2. gradient of potential at the SAA point
    r = L.geodetic_to_ecef(-26.0, -55.0, 506.0)
    B = L.igrf_ecef(r, year)
    hstep = 0.05
    grad = np.zeros(3)
    for k in range(3):
        dr = np.zeros(3); dr[k] = hstep
        grad[k] = (L.igrf_potential(r + dr, year) - L.igrf_potential(r - dr, year)) / (2 * hstep)
    res["minus_gradV_vs_B_max_diff_nT"] = float(np.max(np.abs(-grad - B)))
    # 3. divergence
    div = 0.0
    for k in range(3):
        dr = np.zeros(3); dr[k] = hstep
        div += (L.igrf_ecef(r + dr, year)[k] - L.igrf_ecef(r - dr, year)[k]) / (2 * hstep)
    res["divergence_nT_per_km"] = float(div)
    res["divergence_relative_to_B_over_r"] = float(abs(div) / (np.linalg.norm(B) / np.linalg.norm(r)))
    # 4. degree-1 vs closed-form centred dipole at the north geomagnetic pole and equator
    d = L.igrf_dipole(year)
    rr = L.RE_IGRF + 506.0
    th, ph = math.radians(d["pole_colat_deg"]), math.radians(d["pole_lon_deg"])
    pole = rr * np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])
    Bp = np.linalg.norm(L.igrf_ecef(pole, year, nmax=1))
    res["deg1_pole_nT"] = float(Bp)
    res["closed_form_pole_nT"] = float(2 * d["B0_nT"] * (L.RE_IGRF / rr) ** 3)
    # point on the geomagnetic equator: rotate pole by 90 deg in colatitude
    th2 = th + math.pi / 2
    eq = rr * np.array([math.sin(th2) * math.cos(ph), math.sin(th2) * math.sin(ph), math.cos(th2)])
    res["deg1_equator_nT"] = float(np.linalg.norm(L.igrf_ecef(eq, year, nmax=1)))
    res["closed_form_equator_nT"] = float(d["B0_nT"] * (L.RE_IGRF / rr) ** 3)
    return res


def main():
    trk = L.track(hours=24.0, step_s=30.0)
    year = L.decimal_year(trk[0]["t"])
    out = {"epoch": trk[0]["t"].isoformat(), "decimal_year": year, "n_samples": len(trk)}
    d = L.igrf_dipole(year)
    out["igrf_dipole"] = d
    out["igrf_dipole_B0_at_6378km_nT"] = d["B0_nT"] * (L.RE_IGRF / L.RE) ** 3
    out["sim_B0_at_6371p2km_nT"] = L.SIM_B0_T * 1e9 * (L.RE / L.RE_IGRF) ** 3
    out["sim_B0_excess_pct"] = 100 * (out["sim_B0_at_6371p2km_nT"] / d["B0_nT"] - 1)
    # pole positions: angle between simulator pole and IGRF dipole pole
    def unit(colat, lon):
        a, b = math.radians(colat), math.radians(lon)
        return np.array([math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)])
    out["pole_separation_deg"] = angle_deg(unit(L.SIM_COLAT_DEG, L.SIM_ELONG_DEG),
                                           unit(d["pole_colat_deg"], d["pole_lon_deg"]))

    Bi, Bs, B1, Bb_i, Bb_s, lat, lon, h, tmin = [], [], [], [], [], [], [], [], []
    for k, s in enumerate(trk):
        bi = L.igrf_ecef(s["r_ecef"], year)
        bs = L.sim_dipole_ecef(s["r_ecef"])
        b1 = L.igrf_ecef(s["r_ecef"], year, nmax=1)
        # to ECI then body
        C = L.body_frame(s["r"], s["v"])
        bi_eci, bs_eci = L.ecef_to_eci(bi, s["g"]), L.ecef_to_eci(bs, s["g"])
        Bi.append(bi); Bs.append(bs); B1.append(b1)
        Bb_i.append(C @ bi_eci); Bb_s.append(C @ bs_eci)
        lat.append(s["lat"]); lon.append(s["lon"]); h.append(s["h"])
        tmin.append(k * 0.5)
    Bi, Bs, B1 = np.array(Bi), np.array(Bs), np.array(B1)
    Bb_i, Bb_s = np.array(Bb_i), np.array(Bb_s)
    mi, ms, m1 = (np.linalg.norm(x, axis=1) for x in (Bi, Bs, B1))
    raw = np.array([angle_deg(a, b) for a, b in zip(Bi, Bs)])
    corr = np.array([angle_deg(a, -b) for a, b in zip(Bi, Bs)])
    ang1 = np.array([angle_deg(a, b) for a, b in zip(Bi, B1)])
    out["igrf_B_min_uT"] = mi.min() / 1e3
    out["igrf_B_mean_uT"] = mi.mean() / 1e3
    out["igrf_B_max_uT"] = mi.max() / 1e3
    kmin = int(np.argmin(mi))
    out["igrf_B_min_at"] = {"lat": lat[kmin], "lon": lon[kmin], "h_km": h[kmin]}
    out["sim_B_min_uT"] = ms.min() / 1e3
    out["sim_B_mean_uT"] = ms.mean() / 1e3
    out["sim_B_max_uT"] = ms.max() / 1e3
    out["mag_ratio_sim_over_igrf_mean"] = float(np.mean(ms / mi))
    out["mag_ratio_sim_over_igrf_max"] = float(np.max(ms / mi))
    out["mag_ratio_sim_over_igrf_min"] = float(np.min(ms / mi))
    out["mag_err_rms_uT"] = float(np.sqrt(np.mean((ms - mi) ** 2)) / 1e3)
    out["mag_err_max_uT"] = float(np.max(np.abs(ms - mi)) / 1e3)
    out["raw_angle_sim_vs_igrf_mean_deg"] = float(raw.mean())
    out["raw_angle_sim_vs_igrf_min_deg"] = float(raw.min())
    out["polarity_reversed"] = bool(raw.min() > 90.0)
    out["dir_err_after_sign_mean_deg"] = float(corr.mean())
    out["dir_err_after_sign_rms_deg"] = float(np.sqrt(np.mean(corr ** 2)))
    out["dir_err_after_sign_p95_deg"] = float(np.percentile(corr, 95))
    out["dir_err_after_sign_max_deg"] = float(corr.max())
    out["deg1_dir_err_mean_deg"] = float(ang1.mean())
    out["deg1_dir_err_max_deg"] = float(ang1.max())
    out["deg1_mag_err_rms_uT"] = float(np.sqrt(np.mean((m1 - mi) ** 2)) / 1e3)
    # vector error (after sign correction) as a fraction of |B|
    vec = np.linalg.norm(Bi + Bs, axis=1)
    out["vector_err_rms_uT"] = float(np.sqrt(np.mean(vec ** 2)) / 1e3)
    out["vector_err_max_uT"] = float(vec.max() / 1e3)
    out["checks"] = checks(year)
    # first orbit series for the figures
    n1 = int(round(94.49 * 2))
    out["series_first_orbit"] = {
        "t_min": tmin[:n1], "lat": lat[:n1], "lon": lon[:n1],
        "B_igrf_uT": (mi[:n1] / 1e3).tolist(), "B_sim_uT": (ms[:n1] / 1e3).tolist(),
        "B_deg1_uT": (m1[:n1] / 1e3).tolist(),
        "dir_err_deg": corr[:n1].tolist(), "dir_err_deg1_deg": ang1[:n1].tolist(),
        "Bbody_igrf_nT": Bb_i[:n1].tolist(),
    }
    out["series_day"] = {"t_min": tmin, "B_igrf_uT": (mi / 1e3).tolist(),
                         "B_sim_uT": (ms / 1e3).tolist(), "dir_err_deg": corr.tolist(),
                         "lat": lat, "lon": lon, "Bbody_igrf_nT": Bb_i.tolist()}
    L.write_json(out, OUT)
    skip = {"series_first_orbit", "series_day"}
    for k, v in out.items():
        if k not in skip:
            print(f"{k}: {v}")


if __name__ == "__main__":
    main()
