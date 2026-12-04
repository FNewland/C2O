#!/usr/bin/env python3
"""L2 Chapter 11 -- dark and quiet skies: EOSAT-1 brightness and radio emissions.

Computes every number quoted in Chapter 11 and writes ch11_brightness.out.json:

  B1  Brightness recommendation at 513 km: 7.0 + 2.5 log10(h/550) and the Vmag 7 floor
      (DQSCRP17 Sat_Con-5; ESSB-ST-U-007 5.6 a note).
  B2  Facet model of EOSAT-1 (geometry.yaml faces and wings, tcs.yaml absorptivities,
      X-8 specular fraction 0.2 on cell areas, Phong exponent assumed) with the Lambertian
      and Phong terms of ESSB-HB-U-002 §4.6; magnitude m = m_sun - 2.5 log10(sum f_r / d^2).
      Checks: flat plate and Lambert sphere closed forms; equivalent-sphere bound.
  B3  One-month pass statistics from the six ESA reference observatories (ESADQS2026) with
      the orbit.yaml TLE propagated by SGP4 (sgp4 package): nominal attitude (NOMINAL,
      Sun-tracking wings) and random tumbling; median, maximum (brightest) and fraction of
      sunlit dark-sky samples brighter than the limits.
  B4  Radio: pfd of the S-band carrier and the UHF beacon on the ground against the
      ITU-R RA.769-2 Table 1 thresholds (2 695 MHz and 408.05 MHz); attenuation of
      unwanted emission needed in the radio-astronomy bands.
  B5  Magnitude vs altitude for a diffuse sphere of EOSAT-1's tumbling area and of a 6 m2
      payload (SER2026 average active LEO payload area) for Figure 11.1.

Only stdlib + numpy + pyyaml + sgp4.  Usage: python3 ch11_brightness.py
"""
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("l2base", HERE / "00_baseline_check.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

M_SUN_V = -26.76         # Johnson V apparent magnitude of the Sun (Willmer 2018, Table 3)
H_SAT_KM = 513.0
RE_KM = 6378.137
PHONG_N = 100.0          # [ASSUMPTION] Phong shininess of coverglass areas
SPEC_FRAC = 0.2          # X-8 specular fraction of cell-area reflectance
MIN_ELEV = 10.0          # deg [ASSUMPTION] lowest satellite elevation counted
SUN_MAX = -12.0          # deg, observer Sun elevation (end of nautical twilight) [ASSUMPTION]
DAYS, STEP_S = 365, 30.0

SITES = {   # ESA-TECQI-HO-2026-003111 recommended reference locations (lat, lon, alt m)
    "VLT (Chile)": (-(24 + 37 / 60 + 39 / 3600), -(70 + 24 / 60 + 15 / 3600), 2636),
    "Mauna Kea (Hawaii)": (19 + 49 / 60 + 20 / 3600, -(155 + 28 / 60 + 30 / 3600), 4205),
    "Roque de los Muchachos": (28 + 45 / 60 + 49 / 3600, -(17 + 53 / 60 + 41 / 3600), 2396),
    "Yunnan (China)": (25 + 2 / 60, 102 + 47 / 60, 2014),
    "Vainu Bappu (India)": (12 + 34 / 60 + 29 / 3600, 78 + 49 / 60 + 14 / 3600, 700),
    "SALT (South Africa)": (-(32 + 22 / 60 + 33 / 3600), 20 + 48 / 60 + 39 / 3600, 1798),
}


def r3(x, n=3):
    return float(f"{x:.{n}g}")


# ------------------------------------------------------------------ B1
def limit(h_km):
    return max(7.0, 7.0 + 2.5 * math.log10(h_km / 550.0))


def formula(h_km):
    return 7.0 + 2.5 * math.log10(h_km / 550.0)


# ------------------------------------------------------------------ facet model
def facets():
    geom, tcs = base.load("geometry.yaml"), base.load("subsystems/tcs.yaml")
    surf = tcs["thermal_network"]["surfaces"] if "thermal_network" in tcs else tcs["network"]["surfaces"]
    out = []      # (kind, normal-key or vector, area, rho_d, rho_s)
    for s in surf:
        area = float(s["area_m2"])
        coats = s.get("coatings", [{"fraction": 1.0, "alpha": s.get("alpha")}])
        rd = rs = 0.0
        for c in coats:
            refl = 1.0 - float(c["alpha"])
            cell = abs(float(c["alpha"]) - 0.91) < 1e-6        # TJ GaAs cells with coverglass
            rs += c["fraction"] * refl * (SPEC_FRAC if cell else 0.0)
            rd += c["fraction"] * refl * (1 - SPEC_FRAC if cell else 1.0)
        if "wing" in s:
            out.append(("wing_" + s["side"], None, area, rd, rs))
        else:
            out.append(("body", tuple(float(v) for v in s["normal"]), area, rd, rs))
    return out


FACETS = None


def intensity(nb, l, v, area, rd, rs):
    """Reflected intensity per unit solar irradiance (m2/sr) of a flat facet: Lambertian
    rd/pi*A*(n.l)(n.v) + normalised Phong rs*(N+2)/(2pi)*A*(n.l)*(r.v)^N, both for n.l, n.v > 0."""
    nl, nv = float(nb @ l), float(nb @ v)
    if nl <= 0 or nv <= 0:
        return 0.0
    I = rd / math.pi * area * nl * nv
    if rs > 0:
        r = 2 * nl * nb - l
        rv = max(float(r @ v), 0.0)
        I += rs * (PHONG_N + 2) / (2 * math.pi) * area * nl * rv ** PHONG_N
    return I


def sat_intensity(l, v, xb, yb, zb, tumble_R=None):
    """Sum of facet intensities. l, v unit vectors (sat->Sun, sat->observer) in ECI.
    NOMINAL attitude: body axes xb (ram), yb, zb (zenith); wings Sun-tracking about yb."""
    tot = 0.0
    if tumble_R is not None:
        xb, yb, zb = tumble_R[:, 0], tumble_R[:, 1], tumble_R[:, 2]
        th = 0.0                                     # drive frozen at 0 deg after EOL
    else:
        th = math.atan2(float(l @ zb), float(l @ xb))
    wn = math.cos(th) * xb + math.sin(th) * zb
    for kind, n, area, rd, rs in FACETS:
        if kind == "body":
            nb = n[0] * xb + n[1] * yb + n[2] * zb
        elif kind == "wing_front":
            nb = wn
        else:
            nb = -wn
        tot += intensity(nb, l, v, area, rd, rs)
    return tot


def mag(I_over_E, d_m):
    if I_over_E <= 0:
        return float("nan")
    return M_SUN_V - 2.5 * math.log10(I_over_E / d_m ** 2)


# ------------------------------------------------------------------ ephemerides
def sun_eci(jd):
    """Low-precision solar unit vector (Astronomical Almanac formula), mean equator/equinox."""
    n = jd - 2451545.0
    L = np.radians((280.460 + 0.9856474 * n) % 360)
    g = np.radians((357.528 + 0.9856003 * n) % 360)
    lam = L + np.radians(1.915) * np.sin(g) + np.radians(0.020) * np.sin(2 * g)
    eps = np.radians(23.439 - 4e-7 * n)
    return np.stack([np.cos(lam), np.cos(eps) * np.sin(lam), np.sin(eps) * np.sin(lam)], -1)


def gmst(jd):
    T = (jd - 2451545.0) / 36525
    g = 280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * T * T
    return np.radians(g % 360)


def site_eci(lat, lon, alt, jd):
    a, f = 6378.137, 1 / 298.257223563
    e2 = f * (2 - f)
    la, lo = math.radians(lat), math.radians(lon)
    N = a / math.sqrt(1 - e2 * math.sin(la) ** 2)
    x = (N + alt / 1e3) * math.cos(la) * math.cos(lo)
    y = (N + alt / 1e3) * math.cos(la) * math.sin(lo)
    z = (N * (1 - e2) + alt / 1e3) * math.sin(la)
    th = gmst(jd)
    c, s = np.cos(th), np.sin(th)
    r = np.stack([c * x - s * y, s * x + c * y, np.full_like(th, z)], -1)
    up = np.stack([c * math.cos(la) * math.cos(lo) - s * math.cos(la) * math.sin(lo),
                   s * math.cos(la) * math.cos(lo) + c * math.cos(la) * math.sin(lo),
                   np.full_like(th, math.sin(la))], -1)
    return r, up


def propagate():
    orbit = base.load("orbit.yaml")
    sat = Satrec.twoline2rv(orbit["tle_line1"], orbit["tle_line2"])
    jd0, fr0 = jday(2026, 8, 20, 12, 0, 0)
    t = np.arange(0, DAYS * 86400, STEP_S)
    jd = np.full(t.shape, jd0)
    fr = fr0 + t / 86400.0
    e, r, v = sat.sgp4_array(jd, fr)
    assert np.all(e == 0)
    return jd + fr, np.asarray(r), np.asarray(v)


def b3():
    jdt, r, vel = propagate()
    s = sun_eci(jdt)
    rn = np.linalg.norm(r, axis=1)
    # sunlit: cylindrical shadow
    proj = np.einsum("ij,ij->i", r, s)
    perp = np.linalg.norm(r - proj[:, None] * s, axis=1)
    sunlit = (proj > 0) | (perp > RE_KM)
    zb = r / rn[:, None]
    xb = vel - np.einsum("ij,ij->i", vel, zb)[:, None] * zb
    xb /= np.linalg.norm(xb, axis=1)[:, None]
    yb = np.cross(zb, xb)
    rng = np.random.default_rng(11)
    res, allm = {}, {"nominal": [], "tumble": []}
    for name, (lat, lon, alt) in SITES.items():
        ro, up = site_eci(lat, lon, alt, jdt)
        los = r - ro
        d = np.linalg.norm(los, axis=1)
        el = np.degrees(np.arcsin(np.einsum("ij,ij->i", los, up) / d))
        sun_el = np.degrees(np.arcsin(np.einsum("ij,ij->i", s, up)))
        ok = np.where(sunlit & (el >= MIN_ELEV) & (sun_el <= SUN_MAX))[0]
        mn, mt = [], []
        for i in ok:
            l = s[i]
            v = -los[i] / d[i]
            mn.append(mag(sat_intensity(l, v, xb[i], yb[i], zb[i]), d[i] * 1e3))
            q = rng.normal(size=4); q /= np.linalg.norm(q)
            w, x, y, z = q
            R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
            mt.append(mag(sat_intensity(l, v, None, None, None, tumble_R=R), d[i] * 1e3))
        mn, mt = np.array(mn), np.array(mt)
        mn, mt = mn[np.isfinite(mn)], mt[np.isfinite(mt)]
        allm["nominal"] += list(mn); allm["tumble"] += list(mt)
        ok20 = int((sunlit & (el >= 20.0) & (sun_el <= SUN_MAX)).sum())
        dark = int(((el >= MIN_ELEV) & (sun_el <= SUN_MAX)).sum())
        res[name] = {"samples": int(len(ok)), "minutes_per_year_el10": round(len(ok) * STEP_S / 60, 1),
                     "minutes_per_year_el20": round(ok20 * STEP_S / 60, 1),
                     "minutes_per_year_above10_dark_any_illum": round(dark * STEP_S / 60, 1),
                     "nominal_median": round(float(np.median(mn)), 2) if len(mn) else None,
                     "nominal_brightest": round(float(np.min(mn)), 2) if len(mn) else None,
                     "tumble_median": round(float(np.median(mt)), 2) if len(mt) else None,
                     "tumble_brightest": round(float(np.min(mt)), 2) if len(mt) else None}
    out = {"sites": res}
    for k in ("nominal", "tumble"):
        a = np.array(allm[k])
        out[f"{k}_all_median"] = round(float(np.median(a)), 2)
        out[f"{k}_all_p05"] = round(float(np.percentile(a, 5)), 2)
        out[f"{k}_all_brightest"] = round(float(np.min(a)), 2)
        out[f"{k}_frac_brighter_than_7p0"] = round(float(np.mean(a < 7.0)), 3)
        out[f"{k}_frac_brighter_than_6p92"] = round(float(np.mean(a < formula(H_SAT_KM))), 3)
        out[f"{k}_n"] = int(len(a))
    return out, allm


# ------------------------------------------------------------------ B2 checks
def b2():
    global FACETS
    FACETS = facets()
    area_tot = sum(f[2] for f in FACETS)
    rho_mean = sum(f[2] * (f[3] + f[4]) for f in FACETS) / area_tot
    out = {"n_facets": len(FACETS), "total_area_m2": round(area_tot, 4),
           "area_weighted_reflectance": round(rho_mean, 3),
           "facets": [(k, n, round(a, 4), round(rd, 4), round(rs, 4)) for k, n, a, rd, rs in FACETS]}
    # check 1: flat plate, normal incidence and view (n.l = n.v = 1): I = rd A / pi
    I = intensity(np.array([0, 0, 1.0]), np.array([0, 0, 1.0]), np.array([0, 0, 1.0]), 1.0, 0.25, 0.0)
    out["check_flat_plate_I_over_E"] = round(I, 5)
    out["check_flat_plate_closed_form"] = round(0.25 / math.pi, 5)
    # check 2: Lambert sphere vs many random flat facets (Monte Carlo over orientation of a plate)
    rng = np.random.default_rng(3)
    n = rng.normal(size=(200000, 3)); n /= np.linalg.norm(n, axis=1)[:, None]
    l = np.array([1.0, 0, 0]); ph = math.radians(60)
    v = np.array([math.cos(ph), math.sin(ph), 0])
    nl, nv = n @ l, n @ v
    mask = (nl > 0) & (nv > 0)
    # sphere of cross-section A=1: surface 4 m2; each facet dS = 4/N
    I_mc = float((0.3 / math.pi * nl[mask] * nv[mask]).sum() * 4.0 / len(n))
    I_cf = 2 * 0.3 * 1.0 / (3 * math.pi ** 2) * (math.sin(ph) + (math.pi - ph) * math.cos(ph))
    out["check_lambert_sphere_phase60_MC"] = round(I_mc, 5)
    out["check_lambert_sphere_phase60_closed"] = round(I_cf, 5)
    # zenith, phase 75 deg (DQS normalisation), nominal attitude: Sun in orbit plane behind
    zb = np.array([0, 0, 1.0]); xb = np.array([1.0, 0, 0]); yb = np.array([0, 1.0, 0])
    v_z = -zb
    for phase in (30.0, 67.5, 75.0, 90.0):
        p = math.radians(phase)
        l = np.array([math.sin(p), 0, -math.cos(p)])           # angle to v_z = phase
        I = sat_intensity(l / np.linalg.norm(l), v_z, xb, yb, zb)
        out[f"zenith_mag_phase{phase}_nominal"] = round(mag(I, H_SAT_KM * 1e3), 2)
    return out


# ------------------------------------------------------------------ B4 radio
def b4():
    ttc = base.load("subsystems/ttc.yaml")
    eirp_s = float(ttc["eirp_dbw"]) + float(ttc["sc_gain_dbi"])       # 6 dBW at 2 W
    eirp_u = 10 * math.log10(float(ttc["beacon"]["rf_power_w"])) + float(ttc["beacon"]["sc_gain_dbi"])
    out = {"S_EIRP_dBW": eirp_s, "UHF_EIRP_dBW": round(eirp_u, 2)}
    for el in (90.0, 30.0, 5.0):
        e = math.radians(el)
        R = RE_KM
        rho = math.sqrt((R + H_SAT_KM) ** 2 - (R * math.cos(e)) ** 2) - R * math.sin(e)   # km
        spread = 10 * math.log10(4 * math.pi * (rho * 1e3) ** 2)
        out[f"slant_km_el{int(el)}"] = round(rho, 1)
        out[f"pfd_S_dBW_m2_el{int(el)}"] = round(eirp_s - spread, 1)
        out[f"pfd_UHF_dBW_m2_el{int(el)}"] = round(eirp_u - spread, 1)
    # ITU-R RA.769-2 Table 1 (continuum, 2000 s): pfd thresholds dB(W/m2) in the band
    th_2695, th_408 = -177.0, -189.0
    out["RA769_2695MHz_pfd_dBW_m2_10MHz"] = th_2695
    out["RA769_408MHz_pfd_dBW_m2_3p9MHz"] = th_408
    out["required_attenuation_S_into_2690_2700_dB_zenith"] = round(out["pfd_S_dBW_m2_el90"] - th_2695, 1)
    out["required_attenuation_UHF_into_406_410_dB_zenith"] = round(out["pfd_UHF_dBW_m2_el90"] - th_408, 1)
    out["separation_S_carrier_to_2690_MHz"] = 2690.0 - float(ttc["dl_freq_mhz"])
    out["separation_UHF_to_410_MHz"] = float(ttc["beacon"]["dl_freq_mhz"]) - 410.0
    out["UHF_beacon_duty_pct"] = 0.75     # ttc.yaml comment: 0.224 s every 30 s
    out["check_duty_dB"] = round(10 * math.log10(0.224 / 30.0), 1)
    return out


# ------------------------------------------------------------------ B5
def sphere_mag(A, rho, h_km, phase_deg):
    p = math.radians(phase_deg)
    I = 2 * rho * A / (3 * math.pi ** 2) * (math.sin(p) + (math.pi - p) * math.cos(p))
    return mag(I, h_km * 1e3)


def b5(rho):
    out = {}
    for A, lab in ((0.214, "EOSAT1_tumble_area"), (6.0, "avg_LEO_payload_6m2")):
        for h in (400, 513, 550, 800, 1200):
            out[f"{lab}_h{h}"] = round(sphere_mag(A, rho, h, 75.0), 2)
    out["EOSAT1_sphere_phase0_h513_ESA_bound"] = round(sphere_mag(0.214, rho, 513, 0.0), 2)
    out["EOSAT1_sphere_phase67p5_h513"] = round(sphere_mag(0.214, rho, 513, 67.5), 2)
    out["min_phase_overhead_sunlit_deg"] = round(90 - math.degrees(math.acos(RE_KM / (RE_KM + H_SAT_KM))), 1)
    from scipy.optimize import brentq
    out["EOSAT1_equiv_crosses_7_at_km"] = round(brentq(lambda h: sphere_mag(0.214, rho, h, 75.0) - 7.0, 200, 800), 0)
    out["rho_used"] = rho
    out["phase_deg"] = 75.0
    return out


def problems():
    global FACETS
    out = {}
    zb = np.array([0, 0, 1.0]); xb = np.array([1.0, 0, 0]); yb = np.array([0, 1.0, 0])
    p = math.radians(75.0)
    l = np.array([math.sin(p), 0, -math.cos(p)])
    out["P3_base_zenith_phase75"] = round(mag(sat_intensity(l, -zb, xb, yb, zb), H_SAT_KM * 1e3), 2)
    keep = FACETS
    FACETS = [(k, n, a, (0.10 if (k == "body" and n == (0.0, 0.0, -1.0)) else rd),
               (0.0 if (k == "body" and n == (0.0, 0.0, -1.0)) else rs)) for k, n, a, rd, rs in keep]
    out["P3_black_minusZ_zenith_phase75"] = round(mag(sat_intensity(l, -zb, xb, yb, zb), H_SAT_KM * 1e3), 2)
    FACETS = keep
    dep = math.degrees(math.acos(RE_KM / (RE_KM + H_SAT_KM)))
    out["P6_max_depression_deg"] = round(dep, 1); out["P6_min_phase_deg"] = round(90 - dep, 1)
    fs = 0.015 * (PHONG_N + 2) / (2 * math.pi) * 0.143 * 0.7
    out["P7_fs_m2_sr"] = round(fs, 4); out["P7_mag"] = round(mag(fs, 600e3), 2)
    out["P1_sphere_513_phase75"] = round(sphere_mag(0.214, 0.223, 513, 75.0), 2)
    out["mag_gain_1100_vs_550"] = round(5 * math.log10(1100 / 550), 2)
    return out


def main():
    res = {"B1": {"formula_513": round(formula(H_SAT_KM), 2), "limit_with_floor_513": limit(H_SAT_KM),
                  "formula_390": round(formula(390.0), 2), "formula_1200": round(formula(1200.0), 2)}}
    res["B2"] = b2()
    res["B3"], allm = b3()
    res["B4"] = b4()
    res["B5"] = b5(res["B2"]["area_weighted_reflectance"])
    res["P"] = problems()
    with open(HERE / "ch11_brightness.out.json", "w", encoding="utf-8") as fh:
        json.dump({"script": "ch11_brightness.py", "results": res}, fh, indent=2)
    np.savez(HERE / "ch11_brightness_samples.npz", nominal=np.array(allm["nominal"]),
             tumble=np.array(allm["tumble"]))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
