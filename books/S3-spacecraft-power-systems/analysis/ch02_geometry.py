#!/usr/bin/env python3
"""S3 chapter 2 -- Sunlight, orbit and eclipse for EOSAT-1.

Computes every number of chapter 2 and is imported by the chapter 1, 3 and 4
scripts for the shared orbit and generation quantities (so no number is typed
twice). Independent of the simulator's tick model; the simulator figures quoted
for comparison are the power_budget.py results recorded in NUMBERS.md / the O1
number log.

Run:  python3 books/S3-spacecraft-power-systems/analysis/ch02_geometry.py
Writes analysis/out/ch02_geometry.json.
Dependencies: numpy, PyYAML.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

# ---------------------------------------------------------------- constants
MU_E = 398600.4418        # km^3/s^2 (WGS-84)
RE_EQ = 6378.137          # km (WGS-84)
J2 = 1.08263e-3
S0 = 1361.0               # W/m^2, Kopp & Lean (2011)
AU_KM = 1.495978707e8
R_SUN_KM = 6.957e5        # nominal solar radius (IAU 2015 B3)
E_ORBIT_EARTH = 0.0167    # eccentricity of Earth's orbit (low-precision almanac)
SIDEREAL_YEAR_DAYS = 365.2422
ALBEDO = 0.30             # [ASSUMPTION: global-mean Bond albedo used for the albedo bound]

SIM = {  # simulator references (power_budget.py, O1 number log; NUMBERS.md)
    "beta_range_deg": (20.8, 31.2), "eclipse_fraction": (0.351, 0.372),
    "eclipse_min": (33.2, 35.2),
    "gen_bol_worst_beta_w": 49.1, "gen_eol_worst_beta_w": 45.1,
    "gen_bol_max_ecl_w": 51.2, "gen_eol_max_ecl_w": 47.0,
}


def load(name: str) -> dict:
    return yaml.safe_load((CFG / name).read_text(encoding="utf-8"))


eps = load("subsystems/eps.yaml")
orbit = load("orbit.yaml")
sp = eps["solar_panels"]
al = eps["array_losses"]

# ---------------------------------------------------------------- orbit
MM = float(orbit["tle_line2"][52:63])
INC = float(orbit["tle_line2"][8:16])
RAAN0 = float(orbit["tle_line2"][17:25])
T_S = 86400.0 / MM
N_RAD = 2 * math.pi / T_S
A_KM = (MU_E / N_RAD**2) ** (1 / 3)
H_KM = A_KM - RE_EQ
RAAN_DOT = math.degrees(-1.5 * N_RAD * J2 * (RE_EQ / A_KM) ** 2
                        * math.cos(math.radians(INC))) * 86400
TLE_EPOCH = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(days=232.5 - 1)


def sun_vector(t: datetime):
    """Low-precision solar ephemeris (Astronomical Almanac); unit vector, r in AU."""
    jd = (t - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400
    L = math.radians((280.460 + 0.9856474 * jd) % 360)
    g = math.radians((357.528 + 0.9856003 * jd) % 360)
    lam = L + math.radians(1.915) * math.sin(g) + math.radians(0.020) * math.sin(2 * g)
    eps_ob = math.radians(23.439 - 0.0000004 * jd)
    r_au = 1.00014 - 0.01671 * math.cos(g) - 0.00014 * math.cos(2 * g)
    return (np.array([math.cos(lam), math.cos(eps_ob) * math.sin(lam),
                      math.sin(eps_ob) * math.sin(lam)]), r_au)


def orbit_normal(raan_deg: float, inc_deg: float = INC):
    i, O = math.radians(inc_deg), math.radians(raan_deg)
    return np.array([math.sin(i) * math.sin(O), -math.sin(i) * math.cos(O), math.cos(i)])


def eclipse_fraction_cyl(beta_rad: float, a_km: float = A_KM, h_km: float = H_KM) -> float:
    c = math.sqrt(h_km**2 + 2 * RE_EQ * h_km) / (a_km * math.cos(beta_rad))
    return 0.0 if c >= 1 else math.acos(c) / math.pi


def beta_year(raan_offset_deg: float = 0.0, days: int = 366):
    out = []
    for d in range(days):
        t = TLE_EPOCH + timedelta(days=d)
        s, r = sun_vector(t)
        n = orbit_normal(RAAN0 + raan_offset_deg + RAAN_DOT * d)
        out.append((d, math.degrees(math.asin(float(n @ s))), r))
    return out


def conical_shadow(beta_deg: float, r_au: float = 1.0, n: int = 200000):
    """Umbra and total-shadow fractions from apparent disc sizes (numerical)."""
    b = math.radians(beta_deg)
    rho = math.asin(RE_EQ / A_KM)                  # Earth angular radius
    alpha = math.asin(R_SUN_KM / (r_au * AU_KM))   # Sun angular radius
    phi = np.linspace(-math.pi, math.pi, n, endpoint=False)
    # Sun along x of an orbit-fixed frame tilted by beta; phi = 0 at orbit noon
    cos_psi = math.cos(b) * np.cos(phi)            # cos(angle sat->sun vs sat->-r) = -s.r_hat
    psi = np.arccos(-cos_psi)                      # angle between Sun and Earth centre seen from sat
    umbra = np.mean(psi < rho - alpha)
    total = np.mean(psi < rho + alpha)
    return umbra, total, rho, alpha


# ---------------------------------------------------------------- array model
MPPT = 0.97  # eps_basic EPSState.mppt_efficiency (code constant, NUMBERS N2)
TEMP_F = 1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"])
K_BOL = S0 * eps["cell_efficiency"] * al["inherent_degradation"] * TEMP_F * MPPT * al["harness_efficiency"]
AGE_EOL = 1 - al["annual_degradation"] * al["design_life_years"]
K_EOL = K_BOL * AGE_EOL
A_W = sp["wing_py_area_m2"] + sp["wing_my_area_m2"]
A_BODY = sum(sp[k] for k in ("px_area_m2", "mx_area_m2", "py_area_m2", "my_area_m2",
                             "pz_area_m2", "mz_area_m2"))


def gen_closed(beta_deg: float, f: float, K: float, wings: float = 1.0) -> dict:
    """Closed-form orbit-average generation per face group (W)."""
    b = math.radians(beta_deg)
    ps = math.pi * (1 - f)
    cb, sb = math.cos(b), abs(math.sin(b))
    side_area = sp["py_area_m2"] if beta_deg > 0 else sp["my_area_m2"]
    d = {
        "wings": K * A_W * wings * cb * (1 - f),
        "side": K * side_area * sb * (1 - f),
        "zenith": K * sp["pz_area_m2"] * cb * 2 * math.sin(min(ps, math.pi / 2)) / (2 * math.pi),
        "ram_wake": K * (sp["px_area_m2"] + sp["mx_area_m2"]) * cb * (1 - math.cos(ps)) / (2 * math.pi),
    }
    d["total"] = sum(d.values())
    return d


def face_projection(beta_deg: float, phi: np.ndarray) -> dict:
    """Projected (cosine-weighted) cell area per face, m^2, nadir attitude, tracking wings."""
    b = math.radians(beta_deg)
    sx, sy, sz = math.cos(b) * np.sin(phi), math.sin(b) * np.ones_like(phi), math.cos(b) * np.cos(phi)
    return {
        "wings (tracking)": A_W * np.sqrt(np.clip(1 - sy**2, 0, None)),
        "+X ram": sp["px_area_m2"] * np.clip(sx, 0, None),
        "-X wake": sp["mx_area_m2"] * np.clip(-sx, 0, None),
        "+Y": sp["py_area_m2"] * np.clip(sy, 0, None),
        "-Y": sp["my_area_m2"] * np.clip(-sy, 0, None),
        "+Z zenith": sp["pz_area_m2"] * np.clip(sz, 0, None),
    }


def gen_numeric(beta_deg: float, f: float, K: float, n: int = 20000) -> float:
    phi = -math.pi + 2 * math.pi * (np.arange(n) + 0.5) / n
    lit = np.abs(phi) < math.pi * (1 - f)
    proj = face_projection(beta_deg, phi)
    tot = sum(v for v in proj.values())
    return float(K * np.sum(tot * lit) / n)


def albedo_irradiance(normal: np.ndarray, sat_r: np.ndarray, sun: np.ndarray, ngrid: int = 120) -> float:
    """Albedo irradiance (W/m^2) on a flat plate, Lambertian Earth, numerical integral.

    normal, sun: unit vectors; sat_r: satellite position (km) in the same frame.
    """
    th = np.linspace(0, math.pi, ngrid)
    ph = np.linspace(0, 2 * math.pi, 2 * ngrid, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    P = RE_EQ * np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], -1)
    dA = (RE_EQ**2) * np.sin(TH) * (math.pi / (ngrid - 1)) * (math.pi / ngrid)  # km^2
    nrm = P / RE_EQ
    cos_sun = np.clip(nrm @ sun, 0, None)
    d = sat_r - P
    dist = np.linalg.norm(d, axis=-1)
    u = d / dist[..., None]
    cos_emit = np.clip(np.sum(nrm * u, -1), 0, None)
    cos_inc = np.clip(-(u @ normal), 0, None)
    L = ALBEDO * S0 * cos_sun / math.pi            # W/m^2/sr
    return float(np.sum(L * cos_emit * cos_inc * dA / dist**2))


def albedo_orbit_average(beta_deg: float, f: float, K: float, n: int = 72) -> dict:
    """Orbit-average albedo-driven generation on each cell group, nadir attitude."""
    b = math.radians(beta_deg)
    sun = np.array([math.cos(b), 0.0, math.sin(b)])   # orbit frame: x to noon point, z orbit normal
    res = {"wings": 0.0, "side": 0.0, "ram_wake": 0.0, "zenith": 0.0}
    for k in range(n):
        phi = -math.pi + 2 * math.pi * (k + 0.5) / n
        if abs(phi) >= math.pi * (1 - f):
            continue  # eclipse: the sub-satellite Earth is mostly dark and cells off
        rhat = np.array([math.cos(phi), math.sin(phi), 0.0])
        vhat = np.array([-math.sin(phi), math.cos(phi), 0.0])
        hhat = np.array([0.0, 0.0, 1.0])
        r = A_KM * rhat
        # tracking wing normal: Sun projected on plane normal to orbit normal
        wn = sun - (sun @ hhat) * hhat
        wn /= np.linalg.norm(wn)
        side_n = -hhat if beta_deg < 0 else hhat
        e = {"wings": A_W * albedo_irradiance(wn, r, sun),
             "side": (sp["my_area_m2"]) * albedo_irradiance(side_n, r, sun),
             "ram_wake": sp["px_area_m2"] * albedo_irradiance(vhat, r, sun)
             + sp["mx_area_m2"] * albedo_irradiance(-vhat, r, sun),
             "zenith": sp["pz_area_m2"] * albedo_irradiance(rhat, r, sun)}
        for kk in res:
            res[kk] += e[kk] / n
    # irradiance x area -> power with the same loss chain as K (K/S0 per W/m^2)
    out = {kk: v * K / S0 for kk, v in res.items()}
    out["total"] = sum(out.values())
    return out


def main() -> dict:
    R: dict = {}

    def rec(key, val, unit, note=""):
        R[key] = {"value": val, "unit": unit, "note": note}
        v = ", ".join(f"{x:.5g}" for x in val) if isinstance(val, (list, tuple)) else f"{val:.5g}"
        print(f"{key:<44s} {v:>24s} {unit:<8s} {note}")

    # 2.1 irradiance
    rec("S_perihelion", S0 / (1 - E_ORBIT_EARTH) ** 2, "W/m2", "1361/(1-e)^2")
    rec("S_aphelion", S0 / (1 + E_ORBIT_EARTH) ** 2, "W/m2", "1361/(1+e)^2")
    yr = beta_year()
    r_all = [r for _, _, r in yr]
    rec("S_year_range", (S0 / max(r_all) ** 2, S0 / min(r_all) ** 2), "W/m2", "ephemeris r over 366 d from epoch")

    # 2.2 orbit
    rec("period_min", T_S / 60, "min")
    rec("a_km", A_KM, "km")
    rec("h_above_Req_km", H_KM, "km")
    rec("raan_rate_deg_day", RAAN_DOT, "deg/day", f"SSO rate {360/SIDEREAL_YEAR_DAYS:.4f}")
    s, _ = sun_vector(TLE_EPOCH)
    ra_sun = math.degrees(math.atan2(s[1], s[0])) % 360
    rec("LTAN_h", (12 + (RAAN0 - ra_sun) / 15) % 24, "h")
    betas = [b for _, b, _ in yr]
    fr = [eclipse_fraction_cyl(math.radians(b)) for b in betas]
    ab = [abs(b) for b in betas]
    rec("beta_abs_range_deg", (min(ab), max(ab)), "deg", f"sim {SIM['beta_range_deg']}")
    rec("beta_max_signed_deg", max(betas), "deg", "negative all year if < 0")
    rec("eclipse_fraction_range", (min(fr), max(fr)), "", f"sim {SIM['eclipse_fraction']}")
    rec("eclipse_min_range", (min(fr) * T_S / 60, max(fr) * T_S / 60), "min", f"sim {SIM['eclipse_min']}")
    beta_star = math.degrees(math.acos(math.sqrt(H_KM**2 + 2 * RE_EQ * H_KM) / A_KM))
    rec("beta_eclipse_free_deg", beta_star, "deg", "cylindrical: |beta| above which no eclipse")
    # LTAN sensitivity 10:00 -> 10:30 (+7.5 deg RAAN)
    yr2 = beta_year(7.5)
    ab2 = [abs(b) for _, b, _ in yr2]
    rec("beta_abs_range_LTAN1030_deg", (min(ab2), max(ab2)), "deg")
    # dawn-dusk and noon SSO beta at an equinox (problem 2): 6:00 LTAN -> RAAN = RA_sun - 90
    t_eq = datetime(2027, 3, 20, 12, tzinfo=timezone.utc)
    s_eq, _ = sun_vector(t_eq)
    ra_eq = math.degrees(math.atan2(s_eq[1], s_eq[0]))
    for name, ltan in (("noon", 12.0), ("dawn_dusk_0600", 6.0), ("1000", 10.0)):
        raan = ra_eq + (ltan - 12) * 15
        rec(f"beta_equinox_{name}_deg", math.degrees(math.asin(float(orbit_normal(raan) @ s_eq))), "deg")
    # cases
    i_w = ab.index(max(ab)); i_e = fr.index(max(fr))
    cases = {"worst_beta": (betas[i_w], fr[i_w]), "max_eclipse": (betas[i_e], fr[i_e])}
    rec("worst_beta_case", cases["worst_beta"], "deg, -")
    rec("max_eclipse_case", cases["max_eclipse"], "deg, -")
    R["_day_series"] = {"day": [d for d, _, _ in yr], "beta": betas, "frac": fr,
                        "epoch": TLE_EPOCH.isoformat()}

    # 2.3 conical shadow
    for name, (b, f) in cases.items():
        um, tot, rho, alpha = conical_shadow(b)
        rec(f"conical_umbra_frac_{name}", um, "")
        rec(f"conical_total_frac_{name}", tot, "", f"cylindrical {f:.4f}")
        rec(f"penumbra_each_s_{name}", (tot - um) * T_S / 2, "s", "per entry or exit")
    rec("earth_angular_radius_deg", math.degrees(rho), "deg")
    rec("sun_angular_radius_deg", math.degrees(alpha), "deg")

    # 2.4/2.5 K and generation
    rec("temp_factor_65C", TEMP_F, "")
    rec("K_BOL", K_BOL, "W/m2")
    rec("age_EOL_linear", AGE_EOL, "")
    rec("K_EOL", K_EOL, "W/m2")
    rec("A_body_m2", A_BODY, "m2")
    rec("A_total_deployed_m2", A_BODY + A_W, "m2")
    rec("P_wings_BOL_normal_W", K_BOL * A_W, "W")
    rec("P_noon_BOL_beta0_W", K_BOL * (A_W + sp["pz_area_m2"]), "W", "wings + zenith at orbit noon, beta 0")
    rec("P_peak_BOL_beta0_W", K_BOL * (A_W + math.hypot(sp["pz_area_m2"], sp["px_area_m2"])), "W",
        "max over orbit angle: wings + sqrt(Az^2 + Ax^2); manual ~89 W")
    phi_pk = math.degrees(math.atan2(sp["px_area_m2"], sp["pz_area_m2"]))
    rec("phi_peak_deg", phi_pk, "deg", "orbit angle of the peak from noon")
    for name, (b, f) in cases.items():
        for life, K in (("BOL", K_BOL), ("EOL", K_EOL)):
            g = gen_closed(b, f, K)
            gn = gen_numeric(b, f, K)
            ref = SIM[f"gen_{life.lower()}_{'worst_beta' if name == 'worst_beta' else 'max_ecl'}_w"]
            rec(f"gen_{life}_{name}_W", g["total"], "W", f"numeric {gn:.3f}; sim {ref} ({100*(g['total']-ref)/ref:+.1f} %)")
            rec(f"gen_{life}_{name}_numeric_W", gn, "W")
            for k in ("wings", "side", "zenith", "ram_wake"):
                rec(f"gen_{life}_{name}_{k}_W", g[k], "W")
    # LTAN 10:30 generation at its worst beta (EOL)
    b2 = -max(ab2); f2 = eclipse_fraction_cyl(math.radians(b2))
    rec("gen_EOL_worst_beta_LTAN1030_W", gen_closed(b2, f2, K_EOL)["total"], "W", f"beta {b2:.2f}")
    # SADA parked with wing normal at zenith (+Z): wings illumination max(0, cos b cos phi)
    b, f = cases["worst_beta"]
    ps = math.pi * (1 - f)
    wings_parked = K_EOL * A_W * math.cos(math.radians(b)) * 2 * math.sin(min(ps, math.pi / 2)) / (2 * math.pi)
    g = gen_closed(b, f, K_EOL)
    rec("gen_EOL_worst_SADA_parked_zenith_W", g["total"] - g["wings"] + wings_parked, "W")
    rec("wing_ratio_parked_vs_tracking", wings_parked / g["wings"], "")

    # problem support
    from datetime import timedelta as _td
    rec("day_worst_beta", float(i_w), "d", (TLE_EPOCH + _td(days=i_w)).date().isoformat())
    rec("day_max_eclipse", float(i_e), "d", (TLE_EPOCH + _td(days=i_e)).date().isoformat())
    g_w = gen_closed(*cases["worst_beta"], K_EOL)["total"]
    rec("P_gen_EOL_worst_perihelion_W", g_w * (1 / (1 - E_ORBIT_EARTH)) ** 2, "W")
    rec("P_gen_EOL_worst_aphelion_W", g_w * (1 / (1 + E_ORBIT_EARTH)) ** 2, "W")
    bw_, fw_ = cases["worst_beta"]
    cphi = -math.cos(rho) / math.cos(math.radians(bw_))
    dpsi_dphi = math.cos(math.radians(bw_)) * math.sqrt(1 - cphi**2) / math.sin(rho)
    rec("P_dpsi_dphi_at_boundary", dpsi_dphi, "-")
    rec("P_penumbra_estimate_s", 2 * alpha / (2 * math.pi / T_S * dpsi_dphi), "s", "2 alpha / (n dpsi/dphi)")
    A_str = 18 * 30.18e-4
    d_park = K_EOL * A_str * math.cos(math.radians(bw_)) / math.pi
    rec("P_parked_plus_string_lost_W", g["total"] - g["wings"] + wings_parked - d_park, "W", "parked at zenith, one wing string lost")
    rec("P_cos_gain_1030", math.cos(math.radians(b2)) / math.cos(math.radians(bw_)), "-")

    # 2.4.4 tumbling (Cauchy) -- LEOP before deployment, and with wings deployed
    for name, (b, f) in cases.items():
        for life, K in (("BOL", K_BOL),):
            body = K * A_BODY / 4 * (1 - f)
            rec(f"tumble_body_only_{life}_{name}_W", body, "W", "K x A_body/4 x (1-f)")
            sim_style = body * abs(math.cos(math.radians(b)))
            rec(f"tumble_body_only_sim_cosbeta_{life}_{name}_W", sim_style, "W",
                "eps_basic fallback multiplies by |cos beta| (finding)")
            rec(f"tumble_deployed_{life}_{name}_W", K * (A_BODY + A_W) / 4 * (1 - f), "W")
    rec("leop_unswitched_load_W", eps["obc_power_w"] + eps["transponder_rx_power_w"], "W")
    rec("tumble_body_sunlit_BOL_W", K_BOL * A_BODY / 4, "W")

    # 2.5.3 albedo (orbit average, nadir attitude, worst beta, BOL)
    b, f = cases["worst_beta"]
    alb = albedo_orbit_average(b, f, K_BOL)
    for k, v in alb.items():
        rec(f"albedo_BOL_worst_{k}_W", v, "W")
    rec("albedo_share_of_direct", alb["total"] / gen_closed(b, f, K_BOL)["total"], "")
    # check of albedo integrator: plate facing nadir directly below sub-solar point
    rhat = np.array([1.0, 0, 0])
    e_nadir = albedo_irradiance(-rhat, A_KM * rhat, rhat)
    F = (RE_EQ / A_KM) ** 2   # view factor of a nadir-facing plate to a sphere
    rec("albedo_check_nadir_subsolar_Wm2", e_nadir, "W/m2", f"analytic upper a S F = {ALBEDO*S0*F:.2f}")
    R["_check_albedo_analytic_upper"] = ALBEDO * S0 * F

    # projected area series for figure
    phi = np.linspace(-math.pi, math.pi, 721)
    pr = face_projection(cases["worst_beta"][0], phi)
    R["_proj_series"] = {"phi_deg": np.degrees(phi).tolist(),
                         **{k: v.tolist() for k, v in pr.items()},
                         "phi_s_deg": 180 * (1 - cases["worst_beta"][1])}
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "ch02_geometry.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
    return R


if __name__ == "__main__":
    main()
