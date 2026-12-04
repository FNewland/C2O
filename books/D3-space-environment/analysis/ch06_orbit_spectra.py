#!/usr/bin/env python3
"""D3 Chapters 6-8 -- EOSAT-1 particle spectra used by the effects chapters.

Computes, from the EOSAT-1 TLE (sim/configs/eosat1/orbit.yaml):
  * the SGP4 track over 7 days at 60 s steps (an SSO repeats its geometry; the
    7-day sample covers all longitudes many times);
  * AP-8 MIN trapped protons and AE-8 MAX trapped electrons along the track with
    IRBEM (fly_in_nasa_aeap1, which evaluates each model with the geomagnetic
    field ECSS-E-ST-10-04 Table 9-1 pairs it with), after shifting the track
    longitudes eastward by 0.3 deg/yr since 1960 (ECSS-E-ST-10-04 9.2.1.1e NOTE);
  * orbit-averaged integral and differential spectra and mission fluences
    (2-year active phase and 3-year design life);
  * McIlwain L along the track (IRBEM, IGRF, no external field), the vertical
    Stormer cutoff P_c = 16/L^2 GV (ECSS-E-ST-10-04 eq. B-14) and the
    orbit-averaged geomagnetic transmission of solar protons;
  * the ESP solar-proton fluence model (ECSS-E-ST-10-04 Annex B.6, Table B-8
    parameters) at 50/90/95 % confidence for the mission's years of high solar
    activity (Annex B.1 rule), with the model's own Table I-4 reproduced as a
    benchmark;
  * the SAA share of trapped-proton fluence.

Output: analysis/data/ch06_spectra.json (read by ch06/ch07/ch08 scripts) and
printed headline numbers.  Needs: numpy, scipy, sgp4, spacepy (IRBEM).
"""
from __future__ import annotations

import importlib.util
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from scipy.special import erfinv

HERE = Path(__file__).resolve().parent
OUT = HERE / "data" / "ch06_spectra.json"

spec = importlib.util.spec_from_file_location("base", HERE / "00_baseline_check.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

YEAR_S = 365.25 * 86400
EP = np.array([0.1, 0.2, 0.5, 1, 2, 3, 5, 7, 10, 15, 20, 30, 40, 50, 60, 70, 100,
               150, 200, 300, 400.0])
EE = np.array([0.04, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.25, 1.5, 2.0, 2.5,
               3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 7.0])
ACTIVE_YR = 2.0     # prop.yaml "2-yr active phase"
DESIGN_YR = 3.0     # eps.yaml design_life_years; series baseline sizing case

# ESP model parameters, ECSS-E-ST-10-04 Table B-8 (>E MeV: Phi_mean cm^-2, Phi_RV)
ESP = {1: (8.877e10, 0.940), 3: (3.297e10, 3.038), 5: (1.973e10, 5.250),
       7: (1.371e10, 7.575), 10: (9.089e9, 11.239), 15: (5.476e9, 17.675),
       20: (3.707e9, 24.351), 25: (2.687e9, 31.126), 30: (2.034e9, 37.889),
       35: (1.589e9, 44.572), 40: (1.273e9, 51.130), 45: (1.038e9, 57.504),
       50: (8.602e8, 63.674), 55: (7.215e8, 69.642), 60: (6.117e8, 75.368),
       70: (4.518e8, 86.122), 80: (3.431e8, 95.852), 90: (2.665e8, 104.635),
       100: (2.109e8, 112.465)}
ESP_HI = {125: 0.603, 150: 0.390, 175: 0.267, 200: 0.191, 225: 0.141, 250: 0.107,
          275: 0.0823, 300: 0.0647}   # Table B-9 scale factors on phi(>100)
# Table I-4 benchmark (>E, CL%, years) -> fluence cm^-2
ESP_I4 = {(10, 90, 1): 1.97e10, (10, 90, 2): 4.11e10, (10, 90, 3): 6.19e10,
          (10, 95, 2): 6.78e10, (30, 95, 3): 2.36e10, (100, 90, 2): 7.34e8,
          (1, 50, 1): 6.37e10, (100, 99, 3): 8.69e9}


def esp_fluence(E, T_yr, cl):
    """ESP: fluence of protons > E exceeded with probability 1-cl in T_yr active years."""
    if E > 100:
        return ESP_HI[E] * esp_fluence(100, T_yr, cl)
    mean, rv = ESP[E]
    s2 = math.log(1 + rv / T_yr)
    mu = math.log(T_yr * mean) - s2 / 2
    z = math.sqrt(2) * erfinv(2 * cl - 1)
    return math.exp(mu + math.sqrt(s2) * z)


def active_years(t0_dec, t1_dec, cycle=25):
    ymax = 2013.5 + 11 * (cycle - 24)          # ECSS-E-ST-10-04 eq. B-1
    a0, a1 = ymax - 2.5, ymax + 4.5
    return max(0.0, min(t1_dec, a1) - max(t0_dec, a0)), (ymax, a0, a1)


def track_ecef(days=7.0, step_s=60.0):
    from sgp4.api import Satrec, jday
    inp = base.read_inputs()
    sat = Satrec.twoline2rv(inp["tle1"], inp["tle2"])
    t0 = datetime(2026, 8, 20, 12, 0, 0, tzinfo=timezone.utc)
    n = int(days * 86400 / step_s)
    xs, ts = [], []
    for k in range(n):
        t = t0 + timedelta(seconds=k * step_s)
        jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute, t.second)
        e, r, v = sat.sgp4(jd, fr)
        g = base.gmst_rad(jd + fr)
        c, s = math.cos(g), math.sin(g)
        xs.append([c * r[0] + s * r[1], -s * r[0] + c * r[1], r[2]])
        ts.append(t)
    return np.array(xs), ts


def irbem_fluxes(xyz_km, ts, energies, whichm, shift_deg):
    import ctypes
    import spacepy.coordinates as spc
    import spacepy.irbempy as ib
    import spacepy.time as spt
    lib = ib.irbemlib
    r = np.linalg.norm(xyz_km, axis=1)
    lat = np.degrees(np.arcsin(xyz_km[:, 2] / r))
    lon = np.degrees(np.arctan2(xyz_km[:, 1], xyz_km[:, 0])) + shift_deg
    out = np.full((len(energies), len(r)), np.nan)
    CH = 20000
    for i0 in range(0, len(r), CH):
        sl = slice(i0, min(len(r), i0 + CH))
        N = sl.stop - sl.start
        tt = spt.Ticktock([t.strftime("%Y-%m-%dT%H:%M:%S") for t in ts[sl]], "ISO")
        y = spc.Coords(np.c_[r[sl] / 6371.2, lat[sl], lon[sl]], "GEO", "sph", use_irbem=True)
        y.ticks = tt
        dum = {k: [0] * N for k in ["Kp", "Dst", "dens", "velo", "Pdyn", "ByIMF", "BzIMF",
                                    "G1", "G2", "G3", "W1", "W2", "W3", "W4", "W5", "W6"]}
        d = ib.prep_irbem(ticks=tt, loci=y, omnivals=dum)
        dc = ib.prep_ctypes(d)
        nem, ntm = d["nalp_max"], d["ntime_max"]
        Ea = np.zeros((nem, 2))
        Ea[:len(energies), 0] = energies
        fl = np.zeros((nem, ntm))
        lib.fly_in_nasa_aeap1(ctypes.c_int(N), dc["sysaxes"], ctypes.c_int(whichm),
                              ctypes.c_int(3), ctypes.c_int(len(energies)),
                              Ea.ctypes.data_as(ctypes.POINTER((ctypes.c_double * 2) * nem)),
                              dc["iyearsat"], dc["idoysat"], dc["utsat"],
                              dc["xin1"], dc["xin2"], dc["xin3"],
                              fl.ctypes.data_as(ctypes.POINTER((ctypes.c_double * ntm) * nem)))
        f = fl[:len(energies), :N]
        f[f < 0] = 0.0          # IRBEM bad value (-1e31) = outside model = zero flux
        out[:, sl] = f
    return out, lat, lon - shift_deg


def mcilwain_L(xyz_km, ts, step=5):
    import spacepy.coordinates as spc
    import spacepy.irbempy as ib
    import spacepy.time as spt
    idx = np.arange(0, len(ts), step)
    tt = spt.Ticktock([ts[i].strftime("%Y-%m-%dT%H:%M:%S") for i in idx], "ISO")
    y = spc.Coords(xyz_km[idx] / 6371.2, "GEO", "car", use_irbem=True)
    y.ticks = tt
    res = ib.get_Lm(tt, y, [90.0], extMag="0", intMag="IGRF")
    L = np.abs(np.asarray(res["Lm"]).ravel())
    # IRBEM returns no L on open field lines (polar cap): treat as L = infinity,
    # i.e. zero cutoff.  Interpolate on 1/L so the open-line points map to 0.
    invL = np.where(np.isfinite(L) & (L > 0), 1.0 / L, 0.0)
    invfull = np.interp(np.arange(len(ts)), idx, invL)
    with np.errstate(divide="ignore"):
        return np.where(invfull > 0, 1.0 / invfull, np.inf)


def proton_rigidity_GV(E):
    return np.sqrt(E * (E + 2 * 938.272)) / 1000.0


def main():
    xyz, ts = track_ecef()
    shift = 0.3 * (2026.64 - 1960.0)
    fp, lat, lon = irbem_fluxes(xyz, ts, EP, 3, shift)      # AP-8 MIN integral
    fe, _, _ = irbem_fluxes(xyz, ts, EE, 2, shift)          # AE-8 MAX integral
    avg_p = fp.mean(axis=1)
    avg_e = fe.mean(axis=1)
    L = mcilwain_L(xyz, ts)
    Pc = 16.0 / L**2
    # SEP transmission: fraction of time the local cutoff is below the proton rigidity
    Esep = np.array(sorted(list(ESP) + list(ESP_HI)), float)
    trans = np.array([np.mean(Pc < proton_rigidity_GV(E)) for E in Esep])
    frac_L5 = float(np.mean(L > 5))
    # storm-time cutoff (ECSS eq. B-15): dPc/Pc = 0.54 exp(-Pc/2.9)
    Pc_storm = Pc * (1 - 0.54 * np.exp(-Pc / 2.9))
    trans_storm = np.array([np.mean(Pc_storm < proton_rigidity_GV(E)) for E in Esep])

    t0, t1 = 2026.64, 2026.64 + DESIGN_YR
    ay3, cyc = active_years(t0, t1)
    ay2, _ = active_years(t0, t0 + ACTIVE_YR)
    esp = {}
    for cl in (0.5, 0.9, 0.95):
        esp[str(cl)] = {"3yr": [esp_fluence(int(E), ay3, cl) for E in Esep],
                        "2yr": [esp_fluence(int(E), ay2, cl) for E in Esep]}
    bench = {f"{k}": (esp_fluence(k[0], k[2], k[1] / 100), v) for k, v in ESP_I4.items()}

    # SAA share: proton >10 MeV flux at |lat| < 60 deg vs total; electrons >1 MeV split polar/SAA
    i10 = int(np.where(EP == 10)[0][0])
    i1e = int(np.where(EE == 1.0)[0][0])
    saa_mask = (np.abs(lat) < 55) & (lon > -110) & (lon < 30) & (lat < 10)
    saa_share_p = float(fp[i10, saa_mask].sum() / fp[i10].sum())
    hi = np.abs(lat) > 55
    hl_share_e = float(fe[i1e, hi].sum() / fe[i1e].sum())
    saa_time = float(np.mean(fp[i10] > 1.0))    # fraction of time >10 MeV flux above 1 cm^-2 s^-1
    res = {
        "track": {"days": 7, "step_s": 60, "n": len(ts), "lon_shift_deg": shift},
        "EP": EP.tolist(), "EE": EE.tolist(),
        "ap8min_int_avg": avg_p.tolist(), "ae8max_int_avg": avg_e.tolist(),
        "flu_p_3yr": (avg_p * DESIGN_YR * YEAR_S).tolist(),
        "flu_e_3yr": (avg_e * DESIGN_YR * YEAR_S).tolist(),
        "flu_p_2yr": (avg_p * ACTIVE_YR * YEAR_S).tolist(),
        "flu_e_2yr": (avg_e * ACTIVE_YR * YEAR_S).tolist(),
        "Esep": Esep.tolist(), "sep_trans": trans.tolist(), "sep_trans_storm": trans_storm.tolist(),
        "frac_time_L_gt_5": frac_L5, "L_median": float(np.median(L)), "frac_open": float(np.mean(~np.isfinite(L))),
        "active_years_3yr": ay3, "active_years_2yr": ay2, "cycle25": cyc,
        "esp": esp, "esp_benchmark": bench,
        "saa_share_p10": saa_share_p, "highlat_share_e1": hl_share_e,
        "frac_time_p10_gt1": saa_time,
        "peak_p10_flux": float(fp[i10].max()), "peak_e1_flux": float(fe[i1e].max()),
    }
    res["L_all"] = np.where(np.isfinite(L), L, 999.0).round(4).tolist()
    # time series (1 day) for figures of Ch. 7
    nday = 1440
    res["series"] = {"lat": lat[:nday].tolist(), "lon": lon[:nday].tolist(),
                     "L": np.where(np.isfinite(L[:nday]), L[:nday], 99.0).tolist(), "p": fp[:, :nday].tolist(), "e": fe[:, :nday].tolist()}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res))
    np.set_printoptions(precision=3)
    print("orbit-avg AP8MIN >E p/cm2/s:", dict(zip(EP, np.round(avg_p, 3))))
    print("orbit-avg AE8MAX >E e/cm2/s:", dict(zip(EE, np.round(avg_e, 1))))
    print("3yr fluence p>10:", avg_p[i10] * 3 * YEAR_S, " e>1:", avg_e[i1e] * 3 * YEAR_S)
    print("L>5 fraction:", frac_L5, " median L", np.median(L))
    print("SEP transmission:", dict(zip(Esep, np.round(trans, 3))))
    print("storm transmission:", dict(zip(Esep, np.round(trans_storm, 3))))
    print("active years 3yr/2yr:", ay3, ay2, cyc)
    print("ESP benchmark:", bench)
    print("ESP 3yr 95% >10, >30, >100:", [esp["0.95"]["3yr"][list(Esep).index(E)] for E in (10, 30, 100)])
    print("SAA share p>10:", saa_share_p, " high-lat share e>1:", hl_share_e, " time p10>1:", saa_time)
    print("peaks:", res["peak_p10_flux"], res["peak_e1_flux"])


if __name__ == "__main__":
    main()
