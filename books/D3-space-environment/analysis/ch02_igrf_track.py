"""D3 Chapter 2: geomagnetic field, magnetic coordinates and the SAA for EOSAT-1.

Inputs: orbit.yaml TLE (SGP4, WGS-84 geodetic conversion); IGRF-14 (ppigrf 2.1.0 bundled
IGRF14.shc, NOAA-IGRF); McIlwain L from IRBEM (SpacePy 0.7 irbempy, IGRF internal field,
no external field); simulator tilted dipole constants from smo_common.attitude
(B0 = 31.2 uT at RE = 6378.137 km, pole colatitude 9.41 deg, east longitude -72.7 deg,
as recorded in NUMBERS.md H2); ground stations from orbit.yaml.

Run: python3 analysis/ch02_igrf_track.py -> analysis/ch02_igrf_track.out.json
"""
from __future__ import annotations

import math
import sys
from datetime import datetime, timezone

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ch01_04_common import (HERE, RE, RE_IGRF, C_LIGHT, M_P_MEV, track, igrf_B,  # noqa: E402
                            dipole_params, irbem_Lm_B, load_orbit, write_json)

EPOCH = datetime(2026, 8, 20, 12, tzinfo=timezone.utc)
SIM_B0, SIM_COLAT, SIM_ELON = 31.2e-6, 9.41, -72.7
SAA_B_NT = 23000.0      # |B| threshold defining the SAA core at EOSAT-1 altitude (chosen from Fig 2.1)
Q = 1.602176634e-19
ME_MEV = 0.51099895


def sim_dipole_B(r_ecef_km):
    """Simulator tilted dipole |B| (T) in ECEF (same constants as NUMBERS.md H2)."""
    c, l = math.radians(SIM_COLAT), math.radians(SIM_ELON)
    m = np.array([math.sin(c) * math.cos(l), math.sin(c) * math.sin(l), math.cos(c)])
    r = np.linalg.norm(r_ecef_km, axis=1)
    rh = r_ecef_km / r[:, None]
    # the field points along -m at the north magnetic pole region; magnitude only needed
    mr = rh @ m
    return SIM_B0 * (RE / r) ** 3 * np.sqrt(1 + 3 * mr ** 2)


def passes(mask, dt_s):
    """Contiguous True runs -> list of durations (s)."""
    d, run = [], 0
    for v in mask:
        if v:
            run += 1
        elif run:
            d.append(run * dt_s); run = 0
    if run:
        d.append(run * dt_s)
    return d


def bmap(h_km, date, dlat=1.0, dlon=1.0):
    lats = np.arange(-89.5, 90, dlat)
    lons = np.arange(-179.5, 180, dlon)
    LO, LA = np.meshgrid(lons, lats)
    B, *_ = igrf_B(LA.ravel(), LO.ravel(), np.full(LA.size, h_km), date)
    return lats, lons, B.reshape(LA.shape)


def saa_min(date, h_km=513.0):
    lats, lons, B = bmap(h_km, date, 1.0, 1.0)
    i, j = np.unravel_index(np.argmin(B), B.shape)
    la0, lo0 = lats[i], lons[j]
    la = np.arange(la0 - 1.5, la0 + 1.51, 0.1)
    lo = np.arange(lo0 - 1.5, lo0 + 1.51, 0.1)
    LO, LA = np.meshgrid(lo, la)
    b, *_ = igrf_B(LA.ravel(), LO.ravel(), np.full(LA.size, h_km), date)
    k = int(np.argmin(b))
    return float(LA.ravel()[k]), float(LO.ravel()[k]), float(b[k])


def particle(E_mev, m_mev):
    g = 1 + E_mev / m_mev
    beta = math.sqrt(1 - 1 / g ** 2)
    p = g * beta * m_mev * 1e6 * Q / C_LIGHT       # kg m/s
    return g, beta * C_LIGHT, p


def guiding_centre(E_mev, m_mev, L, B0):
    """Equatorially mirroring particle in a centred dipole: gyroradius, gyro-, bounce-
    (numerical, small-alpha limit and a 45 deg case) and drift periods."""
    g, v, p = particle(E_mev, m_mev)
    m_kg = m_mev * 1e6 * Q / C_LIGHT ** 2
    Beq = B0 / L ** 3
    rg = p / (Q * Beq)
    Tg = 2 * math.pi * g * m_kg / (Q * Beq)
    r = L * RE_IGRF * 1e3
    Td = 4 * math.pi * Q * B0 * (RE_IGRF * 1e3) ** 2 / (3 * L * p * v)

    def bounce(alpha_eq_deg):
        a = math.radians(alpha_eq_deg)
        # integrate ds / v_par along the dipole line between mirror points
        lam_m = None
        lam = np.linspace(0, math.radians(89.9), 200001)
        c = np.cos(lam); s = np.sin(lam)
        BBeq = np.sqrt(1 + 3 * s ** 2) / c ** 6
        ok = BBeq * math.sin(a) ** 2 < 1
        lam_m = lam[ok][-1]
        sel = lam <= lam_m
        lam, c, s, BBeq = lam[sel], c[sel], s[sel], BBeq[sel]
        ds = r * c * np.sqrt(1 + 3 * s ** 2)            # ds/dlam
        vpar = v * np.sqrt(np.clip(1 - BBeq * math.sin(a) ** 2, 1e-12, None))
        f = ds / vpar
        integ = np.sum(0.5 * (f[1:] + f[:-1]) * np.diff(lam))
        return 4 * integ, math.degrees(lam_m)
    Tb5, lm5 = bounce(5.0)
    Tb45, lm45 = bounce(45.0)
    Tb85, lm85 = bounce(85.0)
    return {"E_MeV": E_mev, "L": L, "B_eq_nT": Beq * 1e9, "gamma": g, "v_m_s": v,
            "gyroradius_km": rg / 1e3, "gyroperiod_s": Tg, "bounce_s_alpha5": Tb5,
            "mirror_lat_alpha5": lm5, "bounce_s_alpha45": Tb45, "mirror_lat_alpha45": lm45,
            "bounce_s_alpha85": Tb85, "drift_period_s_eq": Td,
            "check_bounce_limit_4LRE_1p30_over_v": 4 * r * 1.30 / v}


def main():
    R = {}
    dp = dipole_params(EPOCH)
    R["dipole_2026"] = dp
    R["dipole_1955"] = dipole_params(datetime(1955, 1, 1, tzinfo=timezone.utc))
    R["dipole_2000"] = dipole_params(datetime(2000, 1, 1, tzinfo=timezone.utc))
    R["sim_B0_at_RE_IGRF_uT"] = SIM_B0 * (RE / RE_IGRF) ** 3 * 1e6
    R["sim_vs_igrf_B0_pct"] = 100 * (SIM_B0 * (RE / RE_IGRF) ** 3 / dp["B0_T"] - 1)
    R["moment_decline_pct_per_decade_2000_2026"] = 100 * (
        (dp["M_Am2"] / R["dipole_2000"]["M_Am2"]) ** (10 / 26.6) - 1)

    # --- track
    tr = track(24.0, 30.0)
    Bt, Be, Bn, Bu = igrf_B(tr["lat"], tr["lon"], tr["h"], EPOCH)
    Bd = sim_dipole_B(tr["r_ecef"]) * 1e9
    R["track_h_min"], R["track_h_mean"], R["track_h_max"] = map(float, (tr["h"].min(), tr["h"].mean(), tr["h"].max()))
    R["igrf_track_B_min_uT"] = float(Bt.min() / 1e3)
    R["igrf_track_B_mean_uT"] = float(Bt.mean() / 1e3)
    R["igrf_track_B_max_uT"] = float(Bt.max() / 1e3)
    R["dip_track_B_min_uT"] = float(Bd.min() / 1e3)
    R["dip_track_B_max_uT"] = float(Bd.max() / 1e3)
    err = Bd - Bt
    k = int(np.argmax(np.abs(err)))
    R["dip_minus_igrf_max_abs_uT"] = float(err[k] / 1e3)
    R["dip_minus_igrf_max_at"] = {"lat": float(tr["lat"][k]), "lon": float(tr["lon"][k])}
    R["dip_minus_igrf_rms_uT"] = float(np.sqrt(np.mean(err ** 2)) / 1e3)
    R["dip_minus_igrf_max_rel_pct"] = float(100 * np.max(np.abs(err) / Bt))
    # closed-form dipole bounds at the mean radius (check)
    rmean = float(tr["rmag"].mean())
    R["igrf_dipole_eq_mean_r_uT"] = dp["B0_T"] * (RE_IGRF / rmean) ** 3 * 1e6
    R["igrf_dipole_pole_mean_r_uT"] = 2 * R["igrf_dipole_eq_mean_r_uT"]

    # --- SAA statistics (|B| threshold)
    saa = Bt < SAA_B_NT
    d = passes(saa, 30.0)
    R["saa_threshold_uT"] = SAA_B_NT / 1e3
    R["saa_pct_time"] = float(100 * saa.mean())
    R["saa_passes_per_day"] = len(d)
    R["saa_pass_durations_min"] = [round(x / 60, 1) for x in d]
    R["saa_pass_mean_min"] = float(np.mean(d) / 60)
    R["saa_pass_max_min"] = float(np.max(d) / 60)
    R["saa_minutes_per_day"] = float(np.sum(d) / 60)

    # --- McIlwain L, invariant latitude
    Ls_, Bl, Bmin = irbem_Lm_B(tr["t"], tr["lat"], tr["lon"], tr["h"], signed=True)
    L = np.abs(Ls_)
    open_ = ~np.isfinite(L)
    R["pct_drift_shell_not_closed"] = float(100 * np.mean(Ls_ < 0))
    R["pct_L_undefined"] = float(100 * np.mean(open_))
    R["L_track_min"] = float(np.nanmin(L))
    R["pct_L_gt10"] = float(100 * np.mean(open_ | (L > 10)))
    R["pct_L_gt4"] = float(100 * np.mean(open_ | (L > 4)))       # invariant lat > 60 deg
    R["pct_L_lt2"] = float(100 * np.mean(L < 2))
    R["pct_L_2_4"] = float(100 * np.mean((L >= 2) & (L <= 4)))
    hi = open_ | (L > 4)
    dh = passes(hi, 30.0)
    R["highlat_passes_per_day"] = len(dh)
    R["highlat_pass_mean_min"] = float(np.mean(dh) / 60)
    R["irbem_vs_ppigrf_B_rms_nT"] = float(np.sqrt(np.mean((Bl - Bt) ** 2)))
    np.savez(HERE / "ch02_track_cache.npz", lat=tr["lat"], lon=tr["lon"], h=tr["h"],
             B=Bt, Bdip=Bd, L=L, Bmin=Bmin, Blocal=Bl)

    # --- 513 km map statistics
    lats, lons, B = bmap(513.0, EPOCH)
    i, j = np.unravel_index(np.argmin(B), B.shape)
    R["map513_Bmin_uT"] = float(B.min() / 1e3)
    R["map513_Bmax_uT"] = float(B.max() / 1e3)
    la, lo, bm = saa_min(EPOCH)
    R["saa_min_2026"] = {"lat": la, "lon": lo, "B_uT": bm / 1e3}
    w = np.cos(np.radians(lats))[:, None] * np.ones_like(B)
    R["map513_area_pct_below_threshold"] = float(100 * np.sum(w * (B < SAA_B_NT)) / np.sum(w))
    np.savez(HERE / "ch02_bmap513.npz", lats=lats, lons=lons, B=B)

    # --- SAA drift
    drift = []
    for y in (1900, 1925, 1950, 1975, 2000, 2010, 2020, 2025, 2030):
        la, lo, bm = saa_min(datetime(y, 1, 1, tzinfo=timezone.utc))
        drift.append({"year": y, "lat": la, "lon": lo, "B_uT": bm / 1e3})
    R["saa_drift"] = drift
    d0 = [x for x in drift if x["year"] == 2000][0]
    d1 = [x for x in drift if x["year"] == 2025][0]
    R["saa_lon_rate_deg_per_yr_2000_2025"] = (d1["lon"] - d0["lon"]) / 25
    R["saa_lat_rate_deg_per_yr_2000_2025"] = (d1["lat"] - d0["lat"]) / 25
    R["saa_Bmin_rate_nT_per_yr_2000_2025"] = (d1["B_uT"] - d0["B_uT"]) * 1e3 / 25
    d2 = [x for x in drift if x["year"] == 1900][0]
    R["saa_lon_rate_deg_per_yr_1900_2025"] = (d1["lon"] - d2["lon"]) / 125
    km_per_deg = math.pi * (RE + 513) / 180
    R["saa_move_5yr_km"] = 5 * math.hypot(R["saa_lon_rate_deg_per_yr_2000_2025"] * math.cos(math.radians(d1["lat"])),
                                          R["saa_lat_rate_deg_per_yr_2000_2025"]) * km_per_deg

    # --- ground stations: invariant latitude at 110 km (auroral E-region height)
    st = load_orbit()["ground_stations"]
    Ls, _, _ = irbem_Lm_B([EPOCH] * len(st), [s["lat_deg"] for s in st],
                          [s["lon_deg"] for s in st], [110.0] * len(st))
    # second route: radius of the field-line apex (magnetic equator crossing) by tracing
    import spacepy.time as spt
    import spacepy.coordinates as spc
    import spacepy.irbempy as ib
    yy = spc.Coords([[110.0, s["lat_deg"], s["lon_deg"]] for s in st], "GDZ", "sph", use_irbem=True)
    meq = ib.find_magequator(spt.Ticktock([EPOCH.replace(tzinfo=None)] * len(st), "UTC"), yy, extMag="0")
    xeq = np.asarray(meq["loci"].data if hasattr(meq["loci"], "data") else meq["loci"])
    r_apex = np.linalg.norm(xeq, axis=1)
    R["stations"] = []
    for s, l, ra in zip(st, Ls, r_apex):
        R["stations"].append({"name": s["name"], "lat": s["lat_deg"], "L110": float(l),
                              "apex_RE": float(ra),
                              "inv_lat": float(np.degrees(np.arccos(math.sqrt(1 / l)))) if np.isfinite(l) else None})

    # --- guiding-centre examples
    R["gc_p30_L1p3"] = guiding_centre(30.0, M_P_MEV, 1.3, dp["B0_T"])
    R["gc_e1_L4p5"] = guiding_centre(1.0, ME_MEV, 4.5, dp["B0_T"])
    R["gc_p10_L1p2"] = guiding_centre(10.0, M_P_MEV, 1.2, dp["B0_T"])
    # loss cone and mirror altitude in a centred dipole (L = 1.3)
    def bratio(lam):
        return math.sqrt(1 + 3 * math.sin(lam) ** 2) / math.cos(lam) ** 6
    for Lx in (1.2, 1.3):
        for h_atm in (0.0, 100.0):
            r_foot = 1 + h_atm / RE_IGRF
            lam_f = math.acos(math.sqrt(r_foot / Lx))
            R[f"loss_cone_deg_L{Lx}_h{int(h_atm)}"] = math.degrees(math.asin(math.sqrt(1 / bratio(lam_f))))
    lm = math.radians(R["gc_p30_L1p3"]["mirror_lat_alpha45"])
    R["mirror_alt_km_L1p3_alpha45"] = (1.3 * math.cos(lm) ** 2 - 1) * RE_IGRF
    # equatorial pitch angle that mirrors at EOSAT-1's mean radius on L = 1.3
    r_e = rmean / RE_IGRF
    lam_e = math.acos(math.sqrt(r_e / 1.3))
    R["alpha_eq_mirror_at_eosat_L1p3_deg"] = math.degrees(math.asin(math.sqrt(1 / bratio(lam_e))))
    R["dipole_tilt_deg_2026"] = 90 - dp["pole_lat"]
    R["ecss_shift_5yr_km"] = 5 * 0.3 * math.cos(math.radians(d1["lat"])) * km_per_deg
    R["L2_inv_lat_deg"] = math.degrees(math.acos(math.sqrt(1 / 2)))
    r513 = RE_IGRF + 513.0
    R["attn_deg13_field_513"] = (RE_IGRF / r513) ** 15
    R["attn_dipole_field_513"] = (RE_IGRF / r513) ** 3
    # dipole pole/equator ratio check
    R["check_pole_eq_ratio"] = R["igrf_dipole_pole_mean_r_uT"] / R["igrf_dipole_eq_mean_r_uT"]

    write_json(R, HERE / "ch02_igrf_track.out.json")
    for k_, v in R.items():
        print(f"{k_}: {v}")


if __name__ == "__main__":
    main()
