#!/usr/bin/env python3
"""P1 Chapter 9 -- sun-glint geometry across EOSAT-1's swath on the day pass.

Method
  * Circular orbit, r = Re + 513 km, i = 97.39 deg, ascending node at local
    solar time 10:01 (O1 NUMBER_LOG LTAN).  The Sun is fixed in inertial space
    over one pass (declination for June solstice, equinox, December solstice).
  * Local solar time of the sub-satellite point depends only on the
    satellite's right ascension relative to the Sun, so the geometry is
    computed in the inertial frame; Earth rotation enters only through the
    ground-relative velocity that sets the cross-track direction.
  * For each pixel (nadir angle eta from atan((k - N/2) p / f)) the line of
    sight is intersected with a spherical Earth; at the surface point the
    glint angle (between the view direction and the specular direction of the
    Sun) and the Cox-Munk glint reflectance are computed:
        rho_g = pi * rho_F(omega) * p(beta) / (4 mu_s mu_v cos^4 beta),
        p = exp(-tan^2 beta / s2) / (pi s2),  s2 = 0.003 + 0.00512 W
    (Cox and Munk isotropic slope statistics, as reviewed by KAY2009).
  * Glint radiance at 865 nm Lg = rho_g F0(865) mu_s / pi (blackbody Sun,
    ch09_instrument.planck_solar_irradiance) is compared with Ltyp(865).
    ASSUMPTION: a pixel is glint-flagged when Lg(865) > 0.1 Ltyp(865).
    ASSUMPTION: wind speed 5 m/s (case 10 m/s also reported).
Checks
  * At nadir the glint angle equals twice the facet tilt and, for a nadir
    view on a flat sea, the glint angle equals the solar zenith angle; the
    script reports both at the sub-satellite point.
  * Planner gate: solar elevation >= 10 deg (planner.yaml) -> sza <= 80 deg.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

import ch09_instrument as M

HERE = Path(__file__).resolve().parent
planner = yaml.safe_load(open(M.CFG / "planning" / "planner.yaml", encoding="utf-8"))
MIN_SUN_EL = float(planner["imaging"].get("min_solar_elevation_deg",
                                           planner.get("default_min_solar_elevation_deg", 10.0))) \
    if isinstance(planner.get("imaging"), dict) else 10.0

LTAN_H = 10.0 + 1.0 / 60.0           # O1 NUMBER_LOG: 10:01
INC = math.radians(M.INC_DEG)
RE = M.RE_KM
R = M.RE_KM + M.ALT_KM
OMEGA_E = 2 * math.pi / 86164.0905
V_ORB = math.sqrt(M.MU_KM3_S2 / R)
N_IDX = 1.34                          # sea-water refractive index (visible/NIR)
FLAG_FRAC = 0.1                       # ASSUMPTION
F0_865 = M.planck_solar_irradiance(865)


def fresnel(omega):
    """Unpolarised Fresnel reflectance of water at incidence omega (rad)."""
    st = np.sin(omega) / N_IDX
    ct = np.sqrt(1 - st ** 2)
    ci = np.cos(omega)
    rs = (ci - N_IDX * ct) / (ci + N_IDX * ct)
    rp = (N_IDX * ci - ct) / (N_IDX * ci + ct)
    return 0.5 * (rs ** 2 + rp ** 2)


def pass_geometry(dec_deg, wind=5.0, n_pix=257, lat_step=2.5):
    dec = math.radians(dec_deg)
    alpha_s = 0.0
    s_hat = np.array([math.cos(dec) * math.cos(alpha_s), math.cos(dec) * math.sin(alpha_s), math.sin(dec)])
    raan = alpha_s + math.radians(15.0 * (LTAN_H - 12.0))
    s2 = 0.003 + 0.00512 * wind
    k = np.arange(n_pix)
    eta = np.arctan((k - (n_pix - 1) / 2) / ((n_pix - 1) / 2) * (M.N_PX * M.PITCH_M / 2) / M.F_M)
    rows = []
    for lat_deg in np.arange(-70.0, 70.0 + 1e-9, lat_step):
        u = math.asin(math.sin(math.radians(lat_deg)) / math.sin(INC))   # ascending branch
        cO, sO, ci, si = math.cos(raan), math.sin(raan), math.cos(INC), math.sin(INC)
        r_hat = np.array([cO * math.cos(u) - sO * math.sin(u) * ci,
                          sO * math.cos(u) + cO * math.sin(u) * ci,
                          math.sin(u) * si])
        v_hat = np.array([-cO * math.sin(u) - sO * math.cos(u) * ci,
                          -sO * math.sin(u) + cO * math.cos(u) * ci,
                          math.cos(u) * si])
        v_rel = V_ORB * v_hat - np.cross([0, 0, OMEGA_E], R * r_hat)
        c_hat = np.cross(r_hat, v_rel)
        c_hat /= np.linalg.norm(c_hat)
        east = np.cross([0, 0, 1], r_hat)
        east /= np.linalg.norm(east)
        S = R * r_hat
        out = []
        for e in eta:
            d = -math.cos(e) * r_hat + math.sin(e) * c_hat
            b = 2 * S @ d
            cc = S @ S - RE ** 2
            t = (-b - math.sqrt(b * b - 4 * cc)) / 2
            P = S + t * d
            n_hat = P / np.linalg.norm(P)
            vs = -d
            mu_s = n_hat @ s_hat
            mu_v = n_hat @ vs
            if mu_s <= 0:
                out.append((e, np.nan, np.nan, np.nan, mu_s))
                continue
            r_spec = 2 * mu_s * n_hat - s_hat
            g_ang = math.degrees(math.acos(np.clip(vs @ r_spec, -1, 1)))
            h = s_hat + vs
            h /= np.linalg.norm(h)
            cb = n_hat @ h
            tb2 = (1 - cb ** 2) / cb ** 2
            omega = 0.5 * math.acos(np.clip(s_hat @ vs, -1, 1))
            p = math.exp(-tb2 / s2) / (math.pi * s2)
            rho_g = math.pi * fresnel(omega) * p / (4 * mu_s * mu_v * cb ** 4)
            Lg = rho_g * F0_865 * mu_s / math.pi
            out.append((e, g_ang, rho_g, Lg, mu_s))
        arr = np.array(out, dtype=float)
        sza_nadir = math.degrees(math.acos(np.clip(r_hat @ s_hat, -1, 1)))
        valid = ~np.isnan(arr[:, 1])
        if not valid.any():
            continue
        i_min = np.nanargmin(arr[:, 1])
        side = "east" if (math.sin(arr[i_min, 0]) * (c_hat @ east)) > 0 else "west"
        flagged = np.nan_to_num(arr[:, 3]) > FLAG_FRAC * M.LTYP[865]
        rows.append(dict(lat=float(lat_deg), sza_nadir=sza_nadir,
                         glint_angle_nadir=float(arr[n_pix // 2, 1]),
                         min_glint_angle=float(arr[i_min, 1]), min_glint_eta_deg=math.degrees(arr[i_min, 0]),
                         min_glint_side=side, max_Lg865=float(np.nanmax(arr[:, 3])),
                         flagged_fraction=float(flagged.mean()),
                         sun_el_ok=bool(90 - sza_nadir >= MIN_SUN_EL),
                         profile_glint=[None if np.isnan(x) else float(x) for x in arr[:, 1]],
                         profile_Lg=[None if np.isnan(x) else float(x) for x in arr[:, 3]]))
    return dict(dec=dec_deg, wind=wind, eta_deg=[math.degrees(e) for e in eta], rows=rows)


SEASONS = {"June solstice": 23.44, "Equinox": 0.0, "December solstice": -23.44}
OUT = {"min_sun_elevation_deg": MIN_SUN_EL, "flag_frac": FLAG_FRAC, "F0_865_planck": F0_865, "cases": {}}
for wind in (5.0, 10.0):
    for name, dec in SEASONS.items():
        g = pass_geometry(dec, wind)
        ok = [r for r in g["rows"] if r["sun_el_ok"]]
        g["summary"] = dict(
            mean_flagged_fraction=float(np.mean([r["flagged_fraction"] for r in ok])),
            max_flagged_fraction=float(np.max([r["flagged_fraction"] for r in ok])),
            lat_of_max_flag=float(ok[int(np.argmax([r["flagged_fraction"] for r in ok]))]["lat"]),
            min_glint_angle_overall=float(np.min([r["min_glint_angle"] for r in ok])),
            lat_min_glint=float(ok[int(np.argmin([r["min_glint_angle"] for r in ok]))]["lat"]),
            sides=sorted(set(r["min_glint_side"] for r in ok if r["min_glint_angle"] < 30)),
            lat_range_sun_ok=[float(ok[0]["lat"]), float(ok[-1]["lat"])],
            max_Lg865_over_Ltyp=float(np.max([r["max_Lg865"] for r in ok])) / M.LTYP[865])
        OUT["cases"][f"{name} | W={wind:.0f}"] = g

(HERE / "ch09_glint.json").write_text(json.dumps(OUT), encoding="utf-8")

print(f"planner min solar elevation {MIN_SUN_EL} deg; F0(865) Planck {F0_865:.0f}; flag Lg865 > {FLAG_FRAC*M.LTYP[865]:.2f} W m-2 um-1 sr-1")
for key, g in OUT["cases"].items():
    s = g["summary"]
    print(f"{key}: mean flagged {100*s['mean_flagged_fraction']:.1f} % of swath (max {100*s['max_flagged_fraction']:.1f} % at {s['lat_of_max_flag']:+.1f}), "
          f"min glint angle {s['min_glint_angle_overall']:.1f} deg at {s['lat_min_glint']:+.1f}, side {s['sides']}, max Lg/Ltyp865 {s['max_Lg865_over_Ltyp']:.2f}, sun-ok lat {s['lat_range_sun_ok']}")
    for r in g["rows"]:
        if abs(r["lat"]) in (0.0, 20.0, 40.0, 60.0):
            print(f"    lat {r['lat']:+5.1f}: sza {r['sza_nadir']:.1f} (glint@nadir {r['glint_angle_nadir']:.1f}), min glint {r['min_glint_angle']:.1f} at eta {r['min_glint_eta_deg']:+.1f} ({r['min_glint_side']}), max Lg865 {r['max_Lg865']:.3f}, flagged {100*r['flagged_fraction']:.0f} %")
