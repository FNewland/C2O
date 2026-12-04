#!/usr/bin/env python3
"""Ch. 13 -- Doppler shift and Doppler rate on the EOSAT-1 S-band links.

Propagates the canonical EOSAT-1 TLE (sim/configs/eosat1/orbit.yaml) with SGP4
for 48 h from the TLE epoch, computes the topocentric range rate to each of the
five stations of planning/ground_stations.yaml, and reports per-pass and overall
maxima of Doppler shift and Doppler rate for the 2200.0 MHz downlink and the
2025.0 MHz uplink (ttc.yaml).

Independent checks (closed form, non-rotating spherical Earth, circular orbit):
  * upper bound f v / c with v = sqrt(mu / r);
  * range rate of an overhead pass at the 5 deg mask;
  * Doppler rate at closest approach of an overhead pass,
    rho'' = v^2 R / (r h)  ->  f rho'' / c.

Writes ch13_doppler.json beside this script. Run:
    python3 books/V1-assembly-integration-test/analysis/ch13_doppler.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

C = 299_792_458.0
MU = 3.986004418e14
RE_WGS = 6378137.0
F_WGS = 1 / 298.257223563
OMEGA_E = 7.2921150e-5


def gmst_rad(jd_ut1: np.ndarray) -> np.ndarray:
    """IAU-82 GMST (rad), Vallado eq. 3-47."""
    t = (jd_ut1 - 2451545.0) / 36525.0
    sec = (67310.54841 + (876600.0 * 3600 + 8640184.812866) * t
           + 0.093104 * t ** 2 - 6.2e-6 * t ** 3)
    return np.mod(np.deg2rad(sec / 240.0), 2 * math.pi)


def station_ecef(lat_deg, lon_deg, alt_km):
    lat, lon = math.radians(lat_deg), math.radians(lon_deg)
    e2 = F_WGS * (2 - F_WGS)
    n = RE_WGS / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    h = alt_km * 1e3
    return np.array([(n + h) * math.cos(lat) * math.cos(lon),
                     (n + h) * math.cos(lat) * math.sin(lon),
                     (n * (1 - e2) + h) * math.sin(lat)]), lat, lon


def main() -> dict:
    orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
    ttc = yaml.safe_load((CFG / "subsystems" / "ttc.yaml").read_text(encoding="utf-8"))
    gs = yaml.safe_load((CFG / "planning" / "ground_stations.yaml").read_text(encoding="utf-8"))
    f_dl = float(ttc["dl_freq_mhz"]) * 1e6
    f_ul = float(ttc["ul_freq_mhz"]) * 1e6

    sat = Satrec.twoline2rv(orbit["tle_line1"], orbit["tle_line2"])
    jd0 = sat.jdsatepoch + sat.jdsatepochF
    dt = 1.0
    n = int(48 * 3600 / dt)
    t = np.arange(n) * dt
    jd = jd0 + t / 86400.0
    jd_i = np.floor(jd)
    fr = jd - jd_i
    e, r_teme, v_teme = sat.sgp4_array(jd_i, fr)
    assert np.all(e == 0), "SGP4 error"
    r_teme = r_teme * 1e3
    th = gmst_rad(jd)
    c, s = np.cos(th), np.sin(th)
    r_ecef = np.stack([c * r_teme[:, 0] + s * r_teme[:, 1],
                       -s * r_teme[:, 0] + c * r_teme[:, 1],
                       r_teme[:, 2]], axis=1)
    r_mag = np.linalg.norm(r_teme, axis=1)
    mean_radius_km = float(r_mag.mean() / 1e3)

    results = {"stations": {}, "inputs": {
        "tle_line1": orbit["tle_line1"], "tle_line2": orbit["tle_line2"],
        "f_dl_hz": f_dl, "f_ul_hz": f_ul, "span_h": 48, "step_s": dt,
        "mask_deg": 5.0}}
    best = None
    for st in gs["ground_stations"]:
        p, lat, lon = station_ecef(st["lat_deg"], st["lon_deg"], st["alt_km"])
        d = r_ecef - p
        rng = np.linalg.norm(d, axis=1)
        up = np.array([math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)])
        el = np.degrees(np.arcsin((d @ up) / rng))
        rr = np.gradient(rng, dt)                 # range rate, m/s
        rra = np.gradient(rr, dt)                 # range acceleration, m/s^2
        vis = el >= st.get("min_elevation_deg", 5.0)
        # split into passes
        idx = np.flatnonzero(vis)
        passes = []
        if idx.size:
            breaks = np.flatnonzero(np.diff(idx) > 1)
            starts = np.r_[idx[0], idx[breaks + 1]]
            ends = np.r_[idx[breaks], idx[-1]]
            for a, b in zip(starts, ends):
                sl = slice(a, b + 1)
                passes.append({
                    "aos_s": float(t[a]), "los_s": float(t[b]),
                    "duration_s": float(t[b] - t[a]),
                    "max_el_deg": float(el[sl].max()),
                    "max_abs_rr_m_s": float(np.abs(rr[sl]).max()),
                    "max_abs_rra_m_s2": float(np.abs(rra[sl]).max()),
                })
        st_res = {
            "n_passes_48h": len(passes),
            "max_doppler_dl_hz": max((p_["max_abs_rr_m_s"] for p_ in passes), default=0) * f_dl / C,
            "max_doppler_ul_hz": max((p_["max_abs_rr_m_s"] for p_ in passes), default=0) * f_ul / C,
            "max_rate_dl_hz_s": max((p_["max_abs_rra_m_s2"] for p_ in passes), default=0) * f_dl / C,
            "max_rate_ul_hz_s": max((p_["max_abs_rra_m_s2"] for p_ in passes), default=0) * f_ul / C,
            "highest_pass_el_deg": max((p_["max_el_deg"] for p_ in passes), default=0),
            "passes": passes,
        }
        results["stations"][st["name"]] = st_res
        if st["name"] == "Svalbard" and passes:
            hp = max(passes, key=lambda q: q["max_el_deg"])
            a = int(hp["aos_s"] / dt); b = int(hp["los_s"] / dt)
            results["svalbard_highest_pass_profile"] = {
                "t_s": (t[a:b + 1] - t[a]).tolist()[::5],
                "el_deg": el[a:b + 1].tolist()[::5],
                "doppler_dl_hz": (-rr[a:b + 1] * f_dl / C).tolist()[::5],
                "doppler_rate_dl_hz_s": (-rra[a:b + 1] * f_dl / C).tolist()[::5],
                "max_el_deg": hp["max_el_deg"], "duration_s": hp["duration_s"],
            }

    allst = results["stations"].values()
    results["overall"] = {
        "max_doppler_dl_hz": max(s_["max_doppler_dl_hz"] for s_ in allst),
        "max_doppler_ul_hz": max(s_["max_doppler_ul_hz"] for s_ in allst),
        "max_rate_dl_hz_s": max(s_["max_rate_dl_hz_s"] for s_ in allst),
        "max_rate_ul_hz_s": max(s_["max_rate_ul_hz_s"] for s_ in allst),
        "sgp4_mean_orbit_radius_km": mean_radius_km,
    }

    # closed-form checks (non-rotating Earth, circular orbit at the configured 513 km)
    R = 6371.0e3
    h = float(orbit["altitude_km"]) * 1e3
    r = R + h
    v = math.sqrt(MU / r)
    w = v / r
    # overhead pass, elevation eps: Earth-central angle theta from geometry
    def overhead_rr(eps_deg):
        eps = math.radians(eps_deg)
        theta = math.acos(R * math.cos(eps) / r) - eps
        rho = math.sqrt(r * r + R * R - 2 * r * R * math.cos(theta))
        return r * R * w * math.sin(theta) / rho
    rr5 = overhead_rr(5.0)
    rho_dd = v * v * R / (r * h)
    results["checks"] = {
        "v_circ_m_s": v,
        "bound_f_v_over_c_dl_hz": f_dl * v / C,
        "overhead_rr_at_5deg_m_s": rr5,
        "overhead_doppler_at_5deg_dl_hz": f_dl * rr5 / C,
        "overhead_doppler_at_5deg_ul_hz": f_ul * rr5 / C,
        "overhead_tca_rate_dl_hz_s": f_dl * rho_dd / C,
        "overhead_tca_rate_ul_hz_s": f_ul * rho_dd / C,
        "ratio_sgp4_to_closed_form_doppler": results["overall"]["max_doppler_dl_hz"] / (f_dl * rr5 / C),
        "ratio_sgp4_to_closed_form_rate": results["overall"]["max_rate_dl_hz_s"] / (f_dl * rho_dd / C),
        "ul_dl_ratio": results["overall"]["max_doppler_ul_hz"] / results["overall"]["max_doppler_dl_hz"],
        "ul_dl_freq_ratio": f_ul / f_dl,
    }
    (HERE / "ch13_doppler.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    o, k = results["overall"], results["checks"]
    print(f"SGP4 mean orbit radius: {o['sgp4_mean_orbit_radius_km']:.1f} km (configured 6371 + 513 = 6884 km)")
    for name, s_ in results["stations"].items():
        print(f"{name:10s} passes/48h {s_['n_passes_48h']:2d}  max el {s_['highest_pass_el_deg']:5.1f} deg  "
              f"fd_dl {s_['max_doppler_dl_hz']/1e3:6.2f} kHz  rate_dl {s_['max_rate_dl_hz_s']:6.1f} Hz/s")
    print(f"Overall: fd_dl {o['max_doppler_dl_hz']/1e3:.2f} kHz, fd_ul {o['max_doppler_ul_hz']/1e3:.2f} kHz, "
          f"rate_dl {o['max_rate_dl_hz_s']:.1f} Hz/s, rate_ul {o['max_rate_ul_hz_s']:.1f} Hz/s")
    print(f"Checks: v {k['v_circ_m_s']:.1f} m/s, bound {k['bound_f_v_over_c_dl_hz']/1e3:.2f} kHz, "
          f"overhead@5deg {k['overhead_doppler_at_5deg_dl_hz']/1e3:.2f} kHz, TCA rate {k['overhead_tca_rate_dl_hz_s']:.1f} Hz/s, "
          f"ratios {k['ratio_sgp4_to_closed_form_doppler']:.3f} / {k['ratio_sgp4_to_closed_form_rate']:.3f}")
    sp = results.get("svalbard_highest_pass_profile")
    if sp:
        print(f"Svalbard highest pass: max el {sp['max_el_deg']:.1f} deg, duration {sp['duration_s']:.0f} s")
    return results


if __name__ == "__main__":
    main()
