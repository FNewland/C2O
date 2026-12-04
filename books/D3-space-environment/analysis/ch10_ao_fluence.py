#!/usr/bin/env python3
"""D3 Chapter 10: neutral atmosphere, atomic-oxygen flux and fluence for EOSAT-1.

Extends NUMBERS.md H4 (baseline) to:

  10a Global-mean density and composition profiles 200-800 km (NRLMSIS 2.1 via
      pymsis) at F10.7 = 70/140/200, Ap = 15; O number and mass fractions at
      400, 505.8 (WGS-84 mean of the TLE track), 513 and 700 km.
  10b AO flux on each body face and on the Sun-tracking wings along one day of
      the track, with the drifting-Maxwellian flux formula (thermal spread from
      the MSIS neutral temperature) and the co-rotating atmosphere; Monte Carlo
      check of the flux formula; hyperthermal (cold-beam) limit.
  10c Two-year fluence per face at constant F10.7 and along the SWPC Cycle 25
      forecast (predicted and 75 % bounds), month by month from 2026-08.
  10d Erosion depths for Kapton H, polyethylene, Mylar and FEP from BANKS2004
      yields; time to erode a 25 um (1 mil) Kapton layer on the ram face.
  10e Independent route: CIRA-72 x O fraction (as H4).

Run: python3 analysis/ch10_ao_fluence.py  (writes analysis/ch10_ao_fluence.out.json)
Needs: numpy, scipy, sgp4, pymsis.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from scipy.special import erf

import ch09_12_orbitlib as ol

HERE = Path(__file__).resolve().parent
K_B = 1.380649e-23
AMU = 1.66053907e-27
M_O = 15.999 * AMU
AP = 15.0
YEAR_S = ol.YEAR_S
# Erosion yields, 1e-24 cm^3/atom, BANKS2004 Table 1 (measured in LEO)
EY = {"Kapton H": 3.0, "polyethylene": 3.97, "Mylar D": 3.0, "FEP Teflon": 0.037}
FACES = {"+X (ram)": (1, 0, 0), "-X (wake)": (-1, 0, 0), "+Y": (0, 1, 0), "-Y (sun side)": (0, -1, 0),
         "+Z (zenith)": (0, 0, 1), "-Z (nadir)": (0, 0, -1)}


def flux_drifting_maxwellian(n, V, T, cos_theta, m=M_O):
    """Number flux onto one side of a plate (m^-2 s^-1).

    n: density (m^-3); V: bulk speed of gas relative to plate (m/s);
    T: gas temperature (K); cos_theta: cosine between plate outward normal and
    the direction the gas comes FROM (i.e. -v_rel of gas = +v of spacecraft).
    Gamma = n c/(2 sqrt(pi)) [exp(-(s cos)^2) + sqrt(pi) s cos (1 + erf(s cos))],
    c = sqrt(2kT/m), s = V/c.
    """
    c = np.sqrt(2 * K_B * T / m)
    sc = (V / c) * cos_theta
    return n * c / (2 * np.sqrt(np.pi)) * (np.exp(-sc ** 2) + np.sqrt(np.pi) * sc * (1 + erf(sc)))


def mc_flux(n, V, T, cos_theta, m=M_O, N=2_000_000, seed=3):
    """Monte Carlo check: sample gas velocities in the plate frame, count flux."""
    rng = np.random.default_rng(seed)
    sig = math.sqrt(K_B * T / m)
    # plate normal along +x; gas bulk velocity (relative to plate) points INTO the plate
    vb = np.array([-V * cos_theta, -V * math.sqrt(max(0.0, 1 - cos_theta ** 2)), 0.0])
    vx = rng.normal(vb[0], sig, N)
    # flux onto plate = n * <max(0, -vx)>
    return n * np.mean(np.clip(-vx, 0, None))


def track_arrays(hours=24.0, step=30.0, start=None):
    trk = ol.track(hours, step, start)
    t = [r[0] for r in trk]
    lat = np.array([r[1] for r in trk]); lon = np.array([r[2] for r in trk])
    alt = np.array([r[3] for r in trk])
    R = np.array([r[4] for r in trk]); Vv = np.array([r[5] for r in trk])
    vrel = Vv - np.cross([0, 0, ol.OMEGA_E], R)           # km/s, s/c relative to air
    return trk, t, lat, lon, alt, R, Vv, vrel


def msis(dates, lon, lat, alt, f107):
    import pymsis
    out = pymsis.calculate(dates, lon, lat, alt, f107s=np.full(len(dates), f107),
                           f107as=np.full(len(dates), f107), aps=np.full((len(dates), 7), AP),
                           version=2.1)
    out = out.reshape(len(dates), -1)
    V = pymsis.Variable
    return {"rho": out[:, V.MASS_DENSITY], "O": out[:, V.O], "N2": out[:, V.N2], "O2": out[:, V.O2],
            "He": out[:, V.HE], "H": out[:, V.H], "N": out[:, V.N], "T": out[:, V.TEMPERATURE]}


def face_fluxes(t, R, Vv, vrel, m, sun_track=True):
    """Flux on each face and on wing front/back for one track (m^-2 s^-1 arrays)."""
    res = {k: np.zeros(len(t)) for k in FACES}
    res["wing front"] = np.zeros(len(t)); res["wing back"] = np.zeros(len(t))
    for i in range(len(t)):
        x, y, z = ol.lvlh(R[i], Vv[i])
        vr = vrel[i] * 1e3
        V = np.linalg.norm(vr)
        u = vr / V                          # direction the air comes from, in s/c frame
        for k, (a, b, c) in FACES.items():
            nrm = a * x + b * y + c * z
            res[k][i] = flux_drifting_maxwellian(m["O"][i], V, m["T"][i], float(np.dot(nrm, u)))
        s_hat, _ = ol.sun_eci(t[i])
        # wing normal tracks the Sun's projection on the body X-Z plane (SADA about Y)
        sp = np.array([np.dot(s_hat, x), np.dot(s_hat, z)])
        if np.linalg.norm(sp) < 1e-9:
            sp = np.array([1.0, 0.0])
        sp /= np.linalg.norm(sp)
        nw = sp[0] * x + sp[1] * z
        res["wing front"][i] = flux_drifting_maxwellian(m["O"][i], V, m["T"][i], float(np.dot(nw, u)))
        res["wing back"][i] = flux_drifting_maxwellian(m["O"][i], V, m["T"][i], float(np.dot(-nw, u)))
    return res


def global_profiles():
    import pymsis
    alts = np.arange(200.0, 801.0, 10.0)
    lats = np.arange(-87.5, 90.0, 5.0)
    lons = np.arange(0.0, 360.0, 15.0)
    dates = np.array(["2026-03-20T12:00", "2026-06-21T12:00", "2026-09-22T12:00",
                      "2026-12-21T12:00"], dtype="datetime64[m]")
    w = np.cos(np.radians(lats))[None, None, :, None]
    prof = {}
    for f in (70.0, 140.0, 200.0):
        out = pymsis.calculate(dates, lons, lats, alts, f107s=np.full(4, f), f107as=np.full(4, f),
                               aps=np.full((4, 7), AP), version=2.1)
        V = pymsis.Variable
        gm = lambda a: ((a * w).sum(axis=(0, 1, 2)) / (w.sum() * 4 * len(lons)))
        d = {k: gm(out[..., getattr(V, k)]) for k in ("MASS_DENSITY", "O", "N2", "O2", "HE", "H", "N")}
        d["TEMPERATURE"] = gm(out[..., V.TEMPERATURE])
        prof[f] = d
    return alts, prof


def main():
    inp = ol.inputs()
    out = {"run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "inputs": {"Ap": AP, "erosion_yields_1e-24": EY, "active_phase_yr": inp["active_phase_yr"]}}
    T2 = inp["active_phase_yr"] * YEAR_S

    # 10a ---------------------------------------------------------------
    alts, prof = global_profiles()
    a = {}
    masses = {"O": 15.999, "N2": 28.014, "O2": 31.998, "HE": 4.003, "H": 1.008, "N": 14.007}
    for f, d in prof.items():
        rows = {}
        for h in (400.0, 505.8, 513.0, 700.0):
            sp = {k: float(np.exp(np.interp(h, alts, np.log(np.maximum(d[k], 1e-30))))) for k in masses}
            ntot = sum(sp.values())
            mtot = sum(sp[k] * masses[k] for k in masses)
            rows[str(h)] = {"rho": float(np.exp(np.interp(h, alts, np.log(d["MASS_DENSITY"])))),
                            "T_K": float(np.interp(h, alts, d["TEMPERATURE"])),
                            "O_number_fraction": sp["O"] / ntot, "O_mass_fraction": sp["O"] * masses["O"] / mtot,
                            "He_number_fraction": sp["HE"] / ntot, "nO_m3": sp["O"]}
        a[f"F{int(f)}"] = rows
    out["10a_profiles"] = a
    np.savez(HERE / "data" / "ch10_profiles.npz", alts=alts,
             **{f"F{int(f)}_{k}": v for f, d in prof.items() for k, v in d.items()})

    # 10b ---------------------------------------------------------------
    trk, t, lat, lon, alt, R, Vv, vrel = track_arrays()
    dates = np.array([np.datetime64(x.replace(tzinfo=None), "s") for x in t])
    fb = {}
    store = {}
    for f in (70.0, 140.0, 200.0):
        m = msis(dates, lon, lat, alt, f)
        ff = face_fluxes(t, R, Vv, vrel, m)
        store[f] = ff
        fb[f"F{int(f)}"] = {
            "T_neutral_mean_K": float(m["T"].mean()),
            "nO_mean_m3": float(m["O"].mean()),
            "cold_beam_ram_flux_cm2_s": float((m["O"] * np.linalg.norm(vrel, axis=1) * 1e3).mean() * 1e-4),
            **{f"{k}_flux_cm2_s": float(v.mean() * 1e-4) for k, v in ff.items()},
        }
        if f == 140.0:
            np.save(HERE / "data" / "ch10_track_flux_F140.npy", np.column_stack(
                [[(x - t[0]).total_seconds() / 60 for x in t]] + [ff[k] * 1e-4 for k in FACES] +
                [ff["wing front"] * 1e-4, ff["wing back"] * 1e-4]))
    out["10b_face_flux"] = fb
    # speed ratio and checks
    Tm = fb["F140"]["T_neutral_mean_K"]
    c_mp = math.sqrt(2 * K_B * Tm / M_O)
    V = float(np.linalg.norm(vrel, axis=1).mean() * 1e3)
    chk = {"T_K": Tm, "c_mp_m_s": c_mp, "speed_ratio_s": V / c_mp, "V_rel_m_s": V}
    for cth in (1.0, 0.5, 0.0, -0.5, -1.0):
        an = float(flux_drifting_maxwellian(1.0, V, Tm, cth))
        mc = mc_flux(1.0, V, Tm, cth)
        chk[f"cos{cth}"] = {"analytic_over_nV": an / V, "monte_carlo_over_nV": mc / V,
                            "cold_beam_over_nV": max(cth, 0.0)}
    chk["side_face_limit_over_nV"] = (c_mp / (2 * math.sqrt(math.pi))) / V
    out["10b_check"] = chk

    # 10c ---------------------------------------------------------------
    fl = {}
    for f in (70.0, 140.0, 200.0):
        fl[f"F{int(f)}"] = {k: float(v.mean() * 1e-4 * T2) for k, v in store[f].items()}
    out["10c_fluence_constant"] = fl
    pred = json.loads((HERE / "data" / "swpc_predicted_solar_cycle.json").read_text())
    pred = {p["time-tag"]: p for p in pred}
    t0 = datetime(2026, 8, 20, 12, tzinfo=timezone.utc)
    months = []
    for k in range(24):
        y, mo = 2026 + (7 + k) // 12, (7 + k) % 12 + 1
        months.append(f"{y:04d}-{mo:02d}")
    series = {}
    for key in ("predicted_f10.7", "high75_f10.7", "low75_f10.7"):
        cum = 0.0
        curve = []
        for k, tag in enumerate(months):
            f = pred[tag][key]
            shift = np.timedelta64(int(round(k * 30.4375 * 86400)), "s")
            m = msis(dates + shift, lon, lat, alt, f)
            ram = np.array([flux_drifting_maxwellian(m["O"][i], np.linalg.norm(vrel[i]) * 1e3, m["T"][i],
                                                     float(np.dot(ol.lvlh(R[i], Vv[i])[0],
                                                                  vrel[i] / np.linalg.norm(vrel[i]))))
                            for i in range(0, len(t), 4)])
            cum += ram.mean() * 1e-4 * (T2 / 24)
            curve.append((tag, f, float(ram.mean() * 1e-4), cum))
        series[key] = {"fluence_2yr_ram_cm2": cum, "curve": curve,
                       "mean_f107": float(np.mean([c[1] for c in curve]))}
    out["10c_fluence_forecast"] = series

    # 10d ---------------------------------------------------------------
    er = {}
    for case, fdict in list(fl.items()) + [("forecast_predicted", {"+X (ram)": series["predicted_f10.7"]["fluence_2yr_ram_cm2"]}),
                                           ("forecast_high75", {"+X (ram)": series["high75_f10.7"]["fluence_2yr_ram_cm2"]})]:
        er[case] = {mat: {face: y * 1e-24 * F * 1e4 for face, F in fdict.items()} for mat, y in EY.items()}
    out["10d_erosion_um"] = er
    ram140 = fb["F140"]["+X (ram)_flux_cm2_s"]
    out["10d_time_to_erode_25um_kapton_days"] = {
        f"F{int(f)}": 25e-4 / (EY["Kapton H"] * 1e-24 * fb[f"F{int(f)}"]["+X (ram)_flux_cm2_s"]) / 86400
        for f in (70.0, 140.0, 200.0)}

    # 10e ---------------------------------------------------------------
    rho_c = ol.baseline.rho_cira(inp["alt_km"])
    nO = 0.9 * rho_c / M_O
    out["10e_check_cira"] = {"rho_cira_513": rho_c, "nO_m3": nO,
                             "ram_flux_cm2_s": nO * V * 1e-4,
                             "ratio_to_msis_F140_ram": nO * V * 1e-4 / ram140}
    out["10e_check_baseline_H4_F140_coldbeam_fluence"] = fb["F140"]["cold_beam_ram_flux_cm2_s"] * T2

    txt = json.dumps(out, indent=2, default=float)
    (HERE / "ch10_ao_fluence.out.json").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
