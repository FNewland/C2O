#!/usr/bin/env python3
"""S5 Ch 1 numbers: the EOSAT-1 orbit and propulsion baseline read from the configs.

Worked example 1.1 (orbit from the TLE) and 1.2 (capability bounds), plus the
altitude-convention table of section 1.4.1.

Checks: Kepler a vs SGP4's Brouwer a; period two ways; altitude statistics on
a spherical 6371 km Earth (the simulator's convention, which gives the
configured 513 km) and on the WGS-84 ellipsoid (the D3 convention); rocket
equation bounds bracket the blowdown-integrated capability (00_baseline_check).
Run: python3 -I ch01_baseline.py   (writes ch01_baseline.json beside it)
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402

spec = importlib.util.spec_from_file_location("bc", HERE / "00_baseline_check.py")
bc = importlib.util.module_from_spec(spec); spec.loader.exec_module(bc)


def main():
    cfg = A.load_cfg()
    tf = A.tle_fields(cfg)
    sat = A.satrec(cfg)
    t0 = A.epoch(cfg)
    n = tf["n_rev_day"]
    a_k = A.a_kepler(n)
    T_min = 1440.0 / n
    T_check = 2 * math.pi * math.sqrt(a_k**3 / A.MU) / 60
    a_b = sat.a * sat.radiusearthkm
    v_circ = math.sqrt(A.MU / a_k)

    # altitude statistics over 1 day at 10 s
    hs_sph, hs_geo, rs, lats, hs_sim = [], [], [], [], []
    for k in range(0, 8640):
        t = t0 + timedelta(seconds=10 * k)
        r, v = A.teme_state(sat, t)
        re, ve = A.teme_to_ecef(r, v, t)
        lat, lon, h = A.ecef_to_geodetic(re)
        hs_geo.append(h); rs.append(np.linalg.norm(r)); lats.append(lat)
        hs_sph.append(np.linalg.norm(r) - A.R_SPHERE_SIM)
        hs_sim.append(A.ecef_to_sim_lla(re)[2])
    hs_geo, hs_sph, rs, hs_sim = map(np.array, (hs_geo, hs_sph, rs, hs_sim))
    # local Earth radius under the track (WGS-84 geocentric radius at the geodetic latitude)
    lat_arr = np.array(lats)
    out = {
        "n_rev_day": n, "inc_deg": tf["inc_deg"], "raan_deg": tf["raan_deg"], "ecc": tf["ecc"],
        "argp_deg": tf["argp_deg"],
        "a_kepler_km": a_k, "a_brouwer_km": a_b, "a_minus_RE_km": a_k - A.RE,
        "period_min": T_min, "period_check_min": T_check, "v_circ_km_s": v_circ,
        "r_mean_km": rs.mean(), "r_min_km": rs.min(), "r_max_km": rs.max(),
        "h_spherical6371_mean_km": hs_sph.mean(), "h_spherical6371_min_km": hs_sph.min(),
        "h_spherical6371_max_km": hs_sph.max(),
        "h_wgs84_mean_km": hs_geo.mean(), "h_wgs84_min_km": hs_geo.min(), "h_wgs84_max_km": hs_geo.max(),
        "h_sim_convention_mean_km": hs_sim.mean(), "h_sim_convention_min_km": hs_sim.min(),
        "h_sim_convention_max_km": hs_sim.max(),
        "r_prop_yaml_km": A.RE + 513.0,
        "orbits_per_day_check": 86400 / (T_min * 60),
    }
    # difference between h above sphere and a - RE: mean r exceeds a? decompose
    out["mean_r_minus_a_kepler_km"] = out["r_mean_km"] - a_k
    out["mean_r_minus_a_brouwer_km"] = out["r_mean_km"] - a_b
    out["RE_minus_6371_km"] = A.RE - A.R_SPHERE_SIM
    # propulsion: iodine baseline (prop.yaml since 2026-12-04)
    prop = cfg["prop"]
    cap = bc.h2_iodine(prop)
    m0 = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
    out.update({
        "m_dry_kg": prop["sc_dry_mass_kg"], "m_p_kg": prop["propellant_mass_kg"], "m_wet_kg": m0,
        "mass_ratio": m0 / prop["sc_dry_mass_kg"], "ln_mass_ratio": math.log(m0 / prop["sc_dry_mass_kg"]),
        "isp_s": prop["isp_s"], "thrust_n": prop["thrust_n"], "firing_power_w": prop["firing_power_w"],
        "dv_full_m_s": cap["dv_rocket_eq_m_s"], "dv_integrated_m_s": cap["dv_integrated_m_s"],
        "dv_above_residual_m_s": cap["dv_above_residual_m_s"],
        "total_impulse_n_s": cap["total_impulse_n_s"], "firing_time_load_h": cap["total_firing_time_h"],
        "accel_um_s2": prop["thrust_n"] / m0 * 1e6,
        "dv_per_20min_arc_m_s": prop["thrust_n"] / m0 * 1200.0,
        "dv_linear_check_m_s": prop["isp_s"] * 9.80665 * prop["propellant_mass_kg"] / (m0 - prop["propellant_mass_kg"] / 2),
        "t_1m_s_min": m0 * 1.0 / prop["thrust_n"] / 60,
    })
    # former baseline (LMP-103S blowdown), values from ch09_common.FORMER_MONOPROP
    fp = bc._C.former_prop()
    fcap = bc.h2_capability(fp)
    fm0 = fp["sc_dry_mass_kg"] + fp["propellant_mass_kg"]
    out["former"] = {"dv_bol_m_s": fcap["dv_bol_isp_m_s"], "dv_eol_m_s": fcap["dv_eol_isp_m_s"],
                     "dv_mean_m_s": fcap["dv_mean_isp_m_s"], "dv_blowdown_m_s": fcap["dv_blowdown_integrated_m_s"],
                     "total_impulse_n_s": fcap["total_impulse_mean_isp_n_s"], "burn_time_total_s": fcap["total_burn_time_s"],
                     "t_1m_s_bol_s": fm0 * 1.0 / fp["thrust_bol_n"],
                     "t_1m_s_eol_s": fp["sc_dry_mass_kg"] * 1.0 / (fp["thrust_bol_n"] * fp["tank_pressure_eol_bar"] / fp["tank_pressure_bol_bar"])}
    # sensitivity of v to the 19 km convention difference
    out["v_rel_change_pct_19km"] = (math.sqrt(A.MU / a_k) / math.sqrt(A.MU / (A.RE + 513)) - 1) * 100
    # WGS-84 geocentric radius of the surface at the equator and at the track's
    # highest geodetic latitude (180 - i), for the altitude-variation statement
    def r_surf(phi):
        a_, b_ = A.RE, A.RE * (1 - A.F)
        c, s_ = math.cos(phi), math.sin(phi)
        return math.sqrt(((a_**2 * c) ** 2 + (b_**2 * s_) ** 2) / ((a_ * c) ** 2 + (b_ * s_) ** 2))
    phimax = math.radians(180 - tf["inc_deg"])
    out["r_surface_at_max_lat_km"] = r_surf(phimax)
    out["surface_radius_change_eq_to_maxlat_km"] = A.RE - r_surf(phimax)
    out["r_range_km"] = out["r_max_km"] - out["r_min_km"]
    out["h_wgs84_range_km"] = out["h_wgs84_max_km"] - out["h_wgs84_min_km"]
    # design-review check (S5-DR-01): the design density is quoted "at 513 km"; the
    # WGS-84 mean altitude is lower. Density ratio from the NRLMSIS 2.1 global-mean
    # scale height at F10.7 = 140 (ch03_density), drag make-up rescaled.
    try:
        import ch03_density as D
        H = D.scale_height(480, 540, 140)
        rho_ratio_msis = (D.global_mean_density([out["h_wgs84_mean_km"]], 140)[0]
                          / D.global_mean_density([513.0], 140)[0])
    except ImportError:
        H, rho_ratio_msis = 64.69, float("nan")
    ratio = math.exp((513.0 - out["h_wgs84_mean_km"]) / H)
    dv_yr = 7.556                       # NUMBERS H3a
    out.update({"dr01_scale_height_km": H, "dr01_density_ratio": ratio,
                "dr01_density_ratio_msis_direct": rho_ratio_msis,
                "dr01_drag_dv_per_yr_m_s": dv_yr * ratio,
                "dr01_extra_2yr_with_margins_m_s": 2 * dv_yr * (ratio - 1) * 1.05 * 1.10})
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch01_baseline.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
