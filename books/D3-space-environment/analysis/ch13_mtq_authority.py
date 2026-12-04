#!/usr/bin/env python3
"""D3 Chapter 13: magnetorquer authority, residual-dipole torque, disturbance
comparison, storm-time magnetometer error and storm statistics for EOSAT-1.

Run:  python3 ch13_mtq_authority.py   (needs ch13_igrf_vs_dipole.out.json for nothing;
                                      recomputes its own IGRF track)
Writes ch13_mtq_authority.out.json.

Inputs (configuration, read-only):
  aocs.yaml  magnetorquers.max_dipole_am2 1.6; disturbances.residual_dipole_am2;
             drag_area_m2 0.06; cp_cg_offset_m 0.03; cd 2.2; rho_kgm3 2.0e-12;
             mass_properties.inertia_kgm2; magnetometer noise 50 nT (aocs_basic.py
             AOCSState.mag_noise); desaturation reference loading 0.020 N m s and the
             measured dump times quoted in the aocs.yaml comment.
  NRLMSIS 2.1 (pymsis) along the SGP4 track for F10.7 70/140/200, Ap 15 [X-5].
  GFZ Kp file (cached in analysis/data/) for storm statistics.
"""
from __future__ import annotations

import math
from datetime import datetime, timezone

import numpy as np

import ch13_orbitlib as L

OUT = L.HERE / "ch13_mtq_authority.out.json"


def msis_track_density(trk, f107, ap=15.0):
    import pymsis
    dates = np.array([np.datetime64(s["t"].replace(tzinfo=None), "s") for s in trk])
    lons = np.array([s["lon"] for s in trk]); lats = np.array([s["lat"] for s in trk])
    alts = np.array([s["h"] for s in trk])
    o = pymsis.calculate(dates, lons, lats, alts, f107s=np.full(len(dates), f107),
                         f107as=np.full(len(dates), f107),
                         aps=np.full((len(dates), 7), ap), version=2.1)
    return np.squeeze(o[..., pymsis.Variable.MASS_DENSITY])


def main():
    aocs = L.cfg("subsystems/aocs.yaml")
    mmax = float(aocs["magnetorquers"]["max_dipole_am2"])
    mres = np.array(aocs["disturbances"]["residual_dipole_am2"], float)
    dist = aocs["disturbances"]
    I = np.array(aocs["mass_properties"]["inertia_kgm2"], float)
    mag_noise_nT = 50.0     # aocs_basic.py AOCSState.mag_noise
    h_ref = 0.020           # aocs.yaml desaturation reference loading [N m s]

    trk = L.track(hours=24.0, step_s=30.0)
    year = L.decimal_year(trk[0]["t"])
    Bb = []
    for s in trk:
        b = L.igrf_ecef(s["r_ecef"], year) * 1e-9
        C = L.body_frame(s["r"], s["v"])
        Bb.append(C @ L.ecef_to_eci(b, s["g"]))
    Bb = np.array(Bb)                      # tesla, body frame (NOMINAL)
    Bm = np.linalg.norm(Bb, axis=1)
    out = {"mmax_Am2": mmax, "residual_dipole_Am2": mres.tolist(),
           "residual_dipole_mag_Am2": float(np.linalg.norm(mres))}

    # magnetorquer torque envelope (dipole perpendicular to B)
    out["mtq_torque_min_Nm"] = float(mmax * Bm.min())
    out["mtq_torque_max_Nm"] = float(mmax * Bm.max())
    out["mtq_torque_mean_Nm"] = float(mmax * Bm.mean())
    out["mtq_torque_at_30uT_Nm"] = mmax * 30e-6

    # residual-dipole torque along track (vector)
    tres = np.linalg.norm(np.cross(mres, Bb), axis=1)
    out["res_torque_min_Nm"] = float(tres.min())
    out["res_torque_max_Nm"] = float(tres.max())
    out["res_torque_rms_Nm"] = float(np.sqrt(np.mean(tres ** 2)))
    out["res_torque_bound_min_Nm"] = float(np.linalg.norm(mres) * Bm.min())
    out["res_torque_bound_max_Nm"] = float(np.linalg.norm(mres) * Bm.max())

    # dump authority for stored momentum along each body axis
    per_axis = {}
    T = 94.49 * 60.0
    for name, ax in (("X", [1, 0, 0]), ("Y", [0, 1, 0]), ("Z", [0, 0, 1])):
        ax = np.array(ax, float)
        cospsi = (Bb @ ax) / Bm
        sinpsi = np.sqrt(np.clip(1 - cospsi ** 2, 0, 1))
        tdump = mmax * Bm * sinpsi                  # max torque component along -h
        per_axis[name] = {
            "mean_sinpsi": float(sinpsi.mean()),
            "frac_time_psi_lt_30deg": float(np.mean(sinpsi < 0.5)),
            "mean_dump_torque_Nm": float(tdump.mean()),
            "min_dump_torque_Nm": float(tdump.min()),
            "ideal_dump_time_href_min": float(h_ref / tdump.mean() / 60.0),
        }
    out["dump_per_axis"] = per_axis
    out["dump_series_first_orbit"] = {
        "t_min": [k * 0.5 for k in range(int(round(T / 30)))],
        "B_uT": (Bm[:int(round(T / 30))] * 1e6).tolist(),
        **{f"tdump_{n}_Nm": (mmax * Bm * np.sqrt(np.clip(1 - ((Bb @ np.eye(3)[i]) / Bm) ** 2, 0, 1)))[
            :int(round(T / 30))].tolist() for i, n in enumerate("XYZ")},
        "lat": [s["lat"] for s in trk[:int(round(T / 30))]],
    }
    out["config_measured_dump"] = {"to_0p005_min": 1521 / 60, "to_0p001_min": 2857 / 60}

    # aerodynamic torque: configured density vs NRLMSIS along track at 513 km
    v = float(np.mean([s["vrel"] for s in trk])) * 1e3
    A, d, cd = float(dist["drag_area_m2"]), float(dist["cp_cg_offset_m"]), float(dist["cd"])
    def aero(rho):
        return 0.5 * rho * v ** 2 * cd * A * d
    rho_cfg = float(dist["rho_kgm3"])
    out["v_rel_mean_m_s"] = v
    out["aero_torque_cfg_rho_Nm"] = aero(rho_cfg)
    out["rho_design_prop_yaml"] = 6.45e-13
    out["aero_torque_design_rho_Nm"] = aero(6.45e-13)
    for f in (70.0, 140.0, 200.0):
        rho = msis_track_density(trk, f)
        out[f"rho_track_mean_F{int(f)}"] = float(rho.mean())
        out[f"aero_torque_F{int(f)}_Nm"] = aero(float(rho.mean()))
        out[f"aero_momentum_per_orbit_F{int(f)}_Nms"] = aero(float(rho.mean())) * T
    out["cfg_over_F200_ratio"] = rho_cfg / out["rho_track_mean_F200"]

    # gravity gradient: zero in ideal nadir pointing; at 1 deg and 45 deg pitch
    r = float(np.mean([np.linalg.norm(s["r"]) for s in trk])) * 1e3
    dI = abs(I[0, 0] - I[2, 2])
    for ang in (1.0, 45.0):
        out[f"gg_torque_pitch_{int(ang)}deg_Nm"] = 1.5 * 3.986004418e14 / r ** 3 * dI * math.sin(
            2 * math.radians(ang))

    # magnetometer error budget for attitude (small-angle: dtheta ~ dB_perp/|B|)
    for dB in (mag_noise_nT, 500.0):
        out[f"angle_err_dB{int(dB)}nT_at_Bmin_deg"] = math.degrees(dB * 1e-9 / Bm.min())
        out[f"angle_err_dB{int(dB)}nT_at_Bmax_deg"] = math.degrees(dB * 1e-9 / Bm.max())
    out["B_min_uT"] = float(Bm.min() * 1e6); out["B_max_uT"] = float(Bm.max() * 1e6)

    # storm statistics from GFZ Kp: analogue window two cycles' phase earlier
    rows = L.load_gfz()
    def stats(t0, t1):
        sel = [r for r in rows if t0 <= r["date"] < t1]
        kp = np.array([k for r in sel for k in r["kp"]])
        dmax = np.array([max(r["kp"]) for r in sel])
        return {"days": len(sel),
                "frac_3h_kp_ge5": float(np.mean(kp >= 5.0 - 1e-6)),
                "frac_3h_kp_ge7": float(np.mean(kp >= 7.0 - 1e-6)),
                "days_kp_ge5": int(np.sum(dmax >= 5.0 - 1e-6)),
                "days_kp_ge6": int(np.sum(dmax >= 6.0 - 1e-6)),
                "days_kp_ge7": int(np.sum(dmax >= 7.0 - 1e-6)),
                "days_kp_ge8": int(np.sum(dmax >= 8.0 - 1e-6)),
                "days_kp_ge9": int(np.sum(dmax >= 9.0 - 1e-6))}
    utc = timezone.utc
    # Cycle 24 maximum 2014-04, Cycle 25 maximum about 2024-10 (SWPC-CYCLE): shift 10.5 yr
    out["storms_analogue_2016-02_2018-02"] = stats(datetime(2016, 2, 20, tzinfo=utc),
                                                   datetime(2018, 2, 20, tzinfo=utc))
    out["storms_1957_2025"] = stats(datetime(1957, 1, 1, tzinfo=utc), datetime(2026, 1, 1, tzinfo=utc))
    out["storms_2024"] = stats(datetime(2024, 1, 1, tzinfo=utc), datetime(2025, 1, 1, tzinfo=utc))
    L.write_json(out, OUT)
    for k, val in out.items():
        if k != "dump_series_first_orbit":
            print(f"{k}: {val}")


if __name__ == "__main__":
    main()
