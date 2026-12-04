#!/usr/bin/env python3
"""S2 baseline check: the headline thermal numbers the volume rests on.

Volume S2, *Spacecraft Thermal Control: Design, Analysis and Test*.
Loads the EOSAT-1 configuration (sim/configs/eosat1/) and computes, each with an
independent second route:

  H1  Solar beta range over a year and eclipse fraction at the extreme betas
      (cylindrical shadow).  Check: independent low-precision Sun ephemeris
      (Meeus/Astronomical Almanac) + SSO node tracking; NUMBER_LOG values
      from the SGP4 propagator.
  H2  Flat-plate Earth view factors at 513 km (nadir, side, orientation
      average).  Check: numerical quadrature over the plate's hemisphere.
  H3  Orbit-average absorbed environmental heat per body face, nominal nadir
      attitude, at both extreme betas, nominal environment.  Check: closed-form
      orbit average of the direct-solar term on the zenith and -Y faces.
  H4  Single-node (body) orbit-average equilibrium temperatures, hot / nominal /
      cold cases, and the transient orbit swing.  Check: energy closure of the
      transient over the last orbit; comparison with the simulator network
      results in docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md section 8.1.
  H5  Heater authority P/G and time constants of the battery and OBC nodes.
      Check: two-node steady state solved numerically.
  H6  FPA cooler: required COP at the -15 C setpoint and fraction of Carnot.
      Check: against the derivation recorded in tcs.yaml.

Run from anywhere:  python3 00_baseline_check.py [--json out.json]
Only numpy and PyYAML are needed.  No simulator code is imported, so the
numbers are an independent re-implementation of the same physics.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

SIGMA = 5.670374419e-8          # W m^-2 K^-4 (CODATA 2018)
K0 = 273.15
RE_WGS84 = 6378.137             # km, as D1 uses
MU = 398600.4418                # km^3 s^-2


def load(p: str) -> dict:
    with open(CFG / p, encoding="utf-8") as f:
        return yaml.safe_load(f)


tcs = load("subsystems/tcs.yaml")
eps = load("subsystems/eps.yaml")
orbit = load("orbit.yaml")
geom = load("geometry.yaml")
sim = load("simulation.yaml")
env_nom = sim["tcs"]["environment"]

H_KM = float(orbit["altitude_km"])
MEAN_MOTION = float(orbit["tle_line2"][52:63])          # rev/day
PERIOD_S = 86400.0 / MEAN_MOTION
RE_SIM = float(orbit["earth_radius_km"])

out: dict = {"inputs": {
    "altitude_km": H_KM, "mean_motion_rev_day": MEAN_MOTION,
    "period_min": PERIOD_S / 60, "earth_radius_sim_km": RE_SIM,
    "earth_radius_wgs84_km": RE_WGS84, "environment_nominal": env_nom}}

# ─────────────────────────────────────────────────────────────────────────
# H1  beta and eclipse
# ─────────────────────────────────────────────────────────────────────────

def eclipse_fraction(beta_deg: float, h_km: float, re_km: float) -> float:
    """Cylindrical-shadow eclipse fraction of a circular orbit (D1 eq. V.5)."""
    r = re_km + h_km
    b_star = math.asin(re_km / r)
    b = math.radians(abs(beta_deg))
    if b >= b_star:
        return 0.0
    return math.acos(math.sqrt(h_km ** 2 + 2 * re_km * h_km) / (r * math.cos(b))) / math.pi


def sun_ra_dec(jd: float) -> tuple[float, float]:
    """Low-precision Sun RA/Dec (Astronomical Almanac, ~0.01 deg)."""
    n = jd - 2451545.0
    L = math.radians((280.460 + 0.9856474 * n) % 360)
    g = math.radians((357.528 + 0.9856003 * n) % 360)
    lam = L + math.radians(1.915) * math.sin(g) + math.radians(0.020) * math.sin(2 * g)
    eps_ob = math.radians(23.439 - 0.0000004 * n)
    ra = math.atan2(math.cos(eps_ob) * math.sin(lam), math.cos(lam))
    dec = math.asin(math.sin(eps_ob) * math.sin(lam))
    return ra, dec


def jd_from_iso(iso: str) -> float:
    from datetime import datetime, timezone
    t = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(timezone.utc)
    return 2440587.5 + t.timestamp() / 86400.0


inc = math.radians(float(orbit["inclination_deg"]))
raan0 = math.radians(float(orbit["tle_line2"][17:25]))
jd0 = jd_from_iso(orbit["t0_epoch"])
SSO_RATE = math.radians(0.98565)            # rad/day, SSO node rate (orbit.yaml comment)

betas = []
for d in range(366):
    jd = jd0 + d
    ra, dec = sun_ra_dec(jd)
    raan = raan0 + SSO_RATE * d
    sb = math.cos(dec) * math.sin(inc) * math.sin(raan - ra) + math.sin(dec) * math.cos(inc)
    betas.append(math.degrees(math.asin(sb)))
betas = np.array(betas)
ra0, _ = sun_ra_dec(jd0)
ltan_h = 12 + math.degrees(raan0 - ra0) / 15
b_min_abs, b_max_abs = float(np.min(np.abs(betas))), float(np.max(np.abs(betas)))

h1 = {"ltan_at_epoch_h": ltan_h,
      "beta_range_deg_independent": [float(betas.min()), float(betas.max())],
      "beta_abs_range_deg_independent": [b_min_abs, b_max_abs],
      "beta_range_deg_number_log": [-31.2, -20.8],
      "eclipse_fraction_number_log": [0.351, 0.372]}
for tag, re in (("wgs84", RE_WGS84), ("sim_6371", RE_SIM)):
    r = re + H_KM
    h1[f"beta_star_deg_{tag}"] = math.degrees(math.asin(re / r))
    for b in (0.0, 20.8, 31.2):
        f = eclipse_fraction(b, H_KM, re)
        h1[f"f_ecl_beta{b:g}_{tag}"] = f
        h1[f"t_ecl_min_beta{b:g}_{tag}"] = f * PERIOD_S / 60
out["H1_beta_eclipse"] = h1

# ─────────────────────────────────────────────────────────────────────────
# H2  Earth view factors
# ─────────────────────────────────────────────────────────────────────────

def plate_vf(cos_theta: float, H: float) -> float:
    """Closed-form flat-plate (differential) view factor to a spherical Earth."""
    c = max(-1.0, min(1.0, cos_theta))
    th = math.acos(c)
    rho = math.asin(1 / H)
    if th <= math.pi / 2 - rho:
        return c / H ** 2
    if th >= math.pi / 2 + rho:
        return 0.0
    s = math.sin(th)
    x = math.sqrt(H * H - 1)
    return (0.5 - math.asin(min(1, x / (H * s))) / math.pi
            + (c * math.acos(max(-1, min(1, -x * c / s))) - x * math.sqrt(max(0, 1 - H * H * c * c)))
            / (math.pi * H * H))


def plate_vf_numeric(theta: float, H: float, n: int = 1500) -> float:
    """Quadrature: F = (1/pi) * integral over Earth-disc directions of cos(angle to normal) dOmega."""
    rho = math.asin(1 / H)
    # directions within cone of half-angle rho about nadir (0,0,-1)
    a = np.linspace(0, rho, n)[:, None] + 0.5 * rho / n
    p = np.linspace(0, 2 * math.pi, 2 * n, endpoint=False)[None, :]
    da, dp = rho / n, math.pi / n
    dx = np.sin(a) * np.cos(p)
    dz = -np.cos(a)
    nx, nz = math.sin(theta), -math.cos(theta)      # normal tilted theta from nadir in x-z plane
    cosg = np.clip(dx * nx + dz * nz, 0, None)
    return float(np.sum(cosg * np.sin(a)) * da * dp / math.pi)


Hs = (RE_SIM + H_KM) / RE_SIM
Hw = (RE_WGS84 + H_KM) / RE_WGS84
h2 = {"H_ratio_sim": Hs}
for name, th in (("nadir", 0.0), ("side", math.pi / 2), ("zenith", math.pi), ("tilt45", math.pi / 4)):
    h2[f"F_{name}_closed"] = plate_vf(math.cos(th), Hs)
    h2[f"F_{name}_numeric"] = plate_vf_numeric(th, Hs)
h2["F_tumble_closed"] = 0.5 * (1 - math.sqrt(1 - 1 / Hs ** 2))
mu = np.linspace(-1, 1, 20001)
h2["F_tumble_numeric_avg"] = float(np.mean([plate_vf(m, Hs) for m in mu]))
h2["F_nadir_wgs84"] = 1 / Hw ** 2
out["H2_view_factors"] = h2

# ─────────────────────────────────────────────────────────────────────────
# H3  orbit-average absorbed heat per face, nominal nadir attitude
# ─────────────────────────────────────────────────────────────────────────

surfs = []
for s in tcs["network"]["surfaces"]:
    if "normal" not in s:
        continue
    if "coatings" in s:
        a = sum(c["fraction"] * c["alpha"] for c in s["coatings"])
        e = sum(c["fraction"] * c["epsilon"] for c in s["coatings"])
    else:
        a, e = s["alpha"], s["epsilon"]
    surfs.append({"node": s["node"], "n": np.array(s["normal"], float), "A": s["area_m2"],
                  "alpha": a, "eps": e, "array_face": s.get("array_face")})

# Cell areas (eps.yaml) and the plane-of-array electrical constant K (eps.yaml comment)
al = eps["array_losses"]
K_BOL = (1361 * eps["cell_efficiency"] * al["inherent_degradation"]
         * (1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"]))
         * 0.97 * al["harness_efficiency"])           # W per m2 of cell, normal sun, 1361 W/m2
cell_area = {f: eps["solar_panels"][f"{f}_area_m2"] for f in ("px", "mx", "py", "my", "pz", "mz")}
h3 = {"K_bol_w_per_m2": K_BOL}

N_PHASE = 3600
u = np.linspace(0, 2 * math.pi, N_PHASE, endpoint=False)


def orbit_fluxes(beta_deg: float, S: float, alb: float, olr: float, re_km: float = RE_SIM,
                 extract_electric: bool = True) -> dict:
    """Per-face absorbed W along the orbit (arrays over phase u from orbit noon)."""
    b = math.radians(beta_deg)
    sun = np.stack([-math.cos(b) * np.sin(u), np.full_like(u, math.sin(b)), math.cos(b) * np.cos(u)])
    rdots = math.cos(b) * np.cos(u)                       # zenith . sun
    rho_r = re_km / (re_km + H_KM)
    lit = ~((rdots < 0) & (np.sqrt(1 - rdots ** 2) < rho_r))
    nadir = np.array([0, 0, -1.0])
    H = (re_km + H_KM) / re_km
    res = {"lit": lit}
    for sf in surfs:
        cs = np.clip(sf["n"] @ sun, 0, None) * lit
        F = plate_vf(float(sf["n"] @ nadir), H)
        q_sun = sf["alpha"] * S * sf["A"] * cs
        q_alb = sf["alpha"] * S * alb * F * sf["A"] * np.clip(rdots, 0, None)
        q_ir = sf["eps"] * olr * F * sf["A"] * np.ones_like(u)
        q_el = np.zeros_like(u)
        if extract_electric and sf["array_face"]:
            q_el = K_BOL * (S / 1361) * cell_area[sf["array_face"]] * cs
        res[sf["node"]] = {"sun": q_sun, "alb": q_alb, "ir": q_ir, "elec": q_el,
                           "F": F, "epsA": sf["eps"] * sf["A"]}
    return res


cases_env = {
    "nominal": (env_nom["solar_flux_w_m2"], env_nom["albedo"], env_nom["earth_ir_w_m2"]),
    "hot": (1414.0, 0.35, 261.0),     # THERMAL_MODEL.md / OBC_THERMAL_ANALYSIS 8.1 hot case
    "cold": (1322.0, 0.25, 218.0),    # cold season
}
for beta in (-31.2, -20.8):
    S, alb, olr = cases_env["nominal"]
    fl = orbit_fluxes(beta, S, alb, olr)
    row = {}
    for sf in surfs:
        d = fl[sf["node"]]
        row[sf["node"]] = {k: float(np.mean(d[k])) for k in ("sun", "alb", "ir", "elec")}
        row[sf["node"]]["net_abs"] = (row[sf["node"]]["sun"] + row[sf["node"]]["alb"]
                                      + row[sf["node"]]["ir"] - row[sf["node"]]["elec"])
        row[sf["node"]]["per_m2_net"] = row[sf["node"]]["net_abs"] / sf["A"]
    row["total_net_abs_W"] = sum(row[s["node"]]["net_abs"] for s in surfs)
    row["sunlit_fraction"] = float(np.mean(fl["lit"]))
    # independent check: closed-form orbit average of direct sun on +Z and -Y
    b = math.radians(beta)
    sz = next(s for s in surfs if s["node"] == "panel_pz")
    smy = next(s for s in surfs if s["node"] == "panel_my")
    row["check_pz_sun_closed_W"] = sz["alpha"] * S * sz["A"] * math.cos(b) / math.pi
    row["check_my_sun_closed_W"] = smy["alpha"] * S * smy["A"] * abs(math.sin(b)) * (1 - eclipse_fraction(beta, H_KM, RE_SIM))
    h3[f"beta{beta:g}"] = row
out["H3_face_flux_nominal"] = h3

# ─────────────────────────────────────────────────────────────────────────
# H4  single-node body: orbit-average equilibrium and transient swing
# ─────────────────────────────────────────────────────────────────────────
# Body only: the wings sit on 0.05 W/K hinges (tcs.yaml) and are left out.
nodes = {n["name"]: (n["capacitance_j_per_k"] if "capacitance_j_per_k" in n
                     else n["mass_kg"] * n["cp_j_per_kg_k"]) for n in tcs["network"]["nodes"]}
C_body = sum(c for k, c in nodes.items() if not k.startswith("wing"))
epsA_body = sum(s["eps"] * s["A"] for s in surfs)
A_body = sum(s["A"] for s in surfs)

# Internal dissipation per case: loads as measured in OBC_THERMAL_ANALYSIS.md 8.1 (P_int column)
P_int = {"hot": 41.6, "nominal": 23.7, "cold": 7.7}
beta_for = {"hot": -20.8, "nominal": -31.2, "cold": -31.2}  # hot: shortest... see note below
# Note: in nadir attitude a smaller |beta| puts more sun on +Z and +-X and less on -Y; H3 shows which
# beta gives the larger total, and the hot case takes that beta.
tot = {b: h3[f"beta{b:g}"]["total_net_abs_W"] for b in (-31.2, -20.8)}
beta_hot = max(tot, key=tot.get)
beta_cold = min(tot, key=tot.get)
beta_for = {"hot": beta_hot, "nominal": -31.2, "cold": beta_cold}
h4 = {"C_body_J_per_K": C_body, "epsA_body_m2": epsA_body, "A_body_m2": A_body,
      "eps_mean_body": epsA_body / A_body, "beta_hot": beta_hot, "beta_cold": beta_cold,
      "P_int_W": P_int}
for case in ("hot", "nominal", "cold"):
    S, alb, olr = cases_env[case]
    fl = orbit_fluxes(beta_for[case], S, alb, olr)
    q_t = sum(fl[s["node"]]["sun"] + fl[s["node"]]["alb"] + fl[s["node"]]["ir"] - fl[s["node"]]["elec"]
              for s in surfs)
    # Electrical power generated on the body faces returns as dissipation: it is inside P_int
    # (P_int is the whole load, supplied by wings + body cells + battery), so it is not added back.
    Qavg = float(np.mean(q_t))
    T_eq = ((Qavg + P_int[case]) / (epsA_body * SIGMA)) ** 0.25
    # transient: integrate several orbits, report last-orbit min/max/mean
    dt = PERIOD_S / N_PHASE
    T = T_eq
    E_in = E_out = 0.0
    trace = []
    for k in range(N_PHASE * 8):
        q = q_t[k % N_PHASE] + P_int[case]
        r = epsA_body * SIGMA * T ** 4
        if k >= N_PHASE * 7:
            trace.append(T)
            E_in += q * dt
            E_out += r * dt
        T += (q - r) * dt / C_body
    trace = np.array(trace)
    h4[case] = {"beta_deg": beta_for[case], "S": S, "albedo": alb, "olr": olr,
                "Q_env_avg_W": Qavg, "T_eq_orbit_avg_C": T_eq - K0,
                "T_transient_mean_C": float(trace.mean() - K0),
                "T_transient_min_C": float(trace.min() - K0),
                "T_transient_max_C": float(trace.max() - K0),
                "energy_closure_last_orbit_J": E_in - E_out,
                "energy_throughput_last_orbit_J": E_in}
h4["sim_network_structure_mean_C"] = {"hot": 27.7, "nominal": 9.9, "cold": -11.4,
                                      "source": "docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md 8.1 "
                                                "(hot; nominal cooler off; load shed cold season)"}
out["H4_single_node"] = h4

# ─────────────────────────────────────────────────────────────────────────
# H5  heater authority
# ─────────────────────────────────────────────────────────────────────────
heaters = {h["name"]: h for h in tcs["heaters"]}
cond = tcs["network"]["conductors"]


def g_total(node: str) -> float:
    return sum(c["g_w_per_k"] for c in cond if node in (c["a"], c["b"]))


rad_obc = sum(r["ea_m2"] for r in tcs["network"]["radiative"] if "obc" in (r["a"], r["b"]))
h5 = {}
for name in ("battery", "obc"):
    G = g_total(name)
    G_rad = 4 * SIGMA * rad_obc * (288.15 ** 3) if name == "obc" else 0.0
    P = heaters[name]["power_w"]
    h5[name] = {"P_W": P, "G_cond_W_per_K": G, "G_rad_lin_W_per_K": G_rad,
                "authority_K": P / (G + G_rad), "C_J_per_K": nodes[name],
                "tau_s": nodes[name] / (G + G_rad),
                "thermostat_on_off_C": [heaters[name]["on_temp_c"], heaters[name]["off_temp_c"]]}
# check: 3-node steady state (structure fixed at 0 C, +Y panel fixed at -10 C) solved numerically
from scipy.optimize import brentq
Tstruct, Tpy = 0.0, -10.0
gb_py = next(c["g_w_per_k"] for c in cond if {c["a"], c["b"]} == {"battery", "panel_py"})
gb_st = next(c["g_w_per_k"] for c in cond if {c["a"], c["b"]} == {"battery", "structure"})
f = lambda T, P: P + gb_py * (Tpy - T) + gb_st * (Tstruct - T)
T_off = brentq(lambda T: f(T, 0), -100, 100)
T_on = brentq(lambda T: f(T, heaters["battery"]["power_w"]), -100, 100)
h5["check_battery_rise_numeric_K"] = T_on - T_off
out["H5_heaters"] = h5

# ─────────────────────────────────────────────────────────────────────────
# H6  FPA cooler COP
# ─────────────────────────────────────────────────────────────────────────
z = next(zz for zz in tcs["zones"] if zz["name"] == "fpa")
UA = z["capacitance_j_per_c"] / z["time_constant_s"]
Tc = tcs["fpa_cooler_target_c"] + K0
Th = 12.0 + K0                          # +12 C sink quoted in tcs.yaml derivation
lift = Th - Tc
Q_c = UA * lift
COP = Q_c / tcs["fpa_cooler_power_w"]
COP_carnot = Tc / lift
out["H6_fpa_cooler"] = {"UA_W_per_K": UA, "lift_K": lift, "Q_pumped_W": Q_c, "COP_required": COP,
                        "COP_carnot": COP_carnot, "fraction_of_carnot": COP / COP_carnot,
                        "tcs_yaml_quoted": {"COP": 1.50, "carnot": 9.56, "fraction": 0.157}}


# ─────────────────────────────────────────────────────────────────────────
# H7  (interface check, not EOSAT-1) ideal MLI effective emittance, D1 9.4.7
# ─────────────────────────────────────────────────────────────────────────
# N radiation shields of emittance e between two boundary surfaces of the same e:
#   eps_eff = 1 / ((N + 1) (2/e - 1))      (series of N+1 parallel-plate gaps)
# D1 prints eps_eff = 1 / (2/e_in + (N-1)(2/e - 1)) and quotes ~0.002 for N = 20, e = 0.03.
e_l, N = 0.03, 20
out["H7_mli_ideal"] = {
    "eps_eff_series_gaps": 1 / ((N + 1) * (2 / e_l - 1)),
    "eps_eff_D1_formula": 1 / (2 / e_l + (N - 1) * (2 / e_l - 1)),
    "D1_quoted": 0.002,
    "check_N0_two_plates": 1 / ((0 + 1) * (2 / e_l - 1)),   # must equal 1/(1/e+1/e-1)
    "check_two_plates_direct": 1 / (1 / e_l + 1 / e_l - 1),
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", type=Path, default=HERE / "00_baseline_check.json")
    args = ap.parse_args()
    args.json.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    h1, h2, h4, h5, h6 = (out[k] for k in ("H1_beta_eclipse", "H2_view_factors", "H4_single_node",
                                           "H5_heaters", "H6_fpa_cooler"))
    p = print
    p(f"Period {PERIOD_S/60:.2f} min; LTAN at epoch {h1['ltan_at_epoch_h']:.2f} h")
    p(f"H1 beta (independent ephemeris): {h1['beta_range_deg_independent'][0]:.1f} .. "
      f"{h1['beta_range_deg_independent'][1]:.1f} deg   (NUMBER_LOG -31.2 .. -20.8)")
    for tag in ("wgs84", "sim_6371"):
        p(f"   [{tag}] beta*={h1[f'beta_star_deg_{tag}']:.2f}  f_ecl beta0 {h1[f'f_ecl_beta0_{tag}']:.4f}"
          f"  beta20.8 {h1[f'f_ecl_beta20.8_{tag}']:.4f} ({h1[f't_ecl_min_beta20.8_{tag}']:.1f} min)"
          f"  beta31.2 {h1[f'f_ecl_beta31.2_{tag}']:.4f} ({h1[f't_ecl_min_beta31.2_{tag}']:.1f} min)")
    p(f"H2 F nadir {h2['F_nadir_closed']:.4f} (num {h2['F_nadir_numeric']:.4f}); side "
      f"{h2['F_side_closed']:.4f} (num {h2['F_side_numeric']:.4f}); tilt45 {h2['F_tilt45_closed']:.4f} "
      f"(num {h2['F_tilt45_numeric']:.4f}); tumble {h2['F_tumble_closed']:.4f} (avg {h2['F_tumble_numeric_avg']:.4f})")
    for beta in (-31.2, -20.8):
        r = out["H3_face_flux_nominal"][f"beta{beta:g}"]
        p(f"H3 beta {beta}: sunlit {r['sunlit_fraction']:.4f}  total net absorbed {r['total_net_abs_W']:.2f} W")
        for s in surfs:
            d = r[s["node"]]
            p(f"    {s['node']:9s} sun {d['sun']:6.2f} alb {d['alb']:5.2f} ir {d['ir']:5.2f} "
              f"elec -{d['elec']:5.2f}  net {d['net_abs']:6.2f} W ({d['per_m2_net']:6.1f} W/m2)")
        p(f"    check +Z sun closed {r['check_pz_sun_closed_W']:.3f}; -Y sun closed {r['check_my_sun_closed_W']:.3f}")
    p(f"H4 C_body {h4['C_body_J_per_K']:.0f} J/K, epsA {h4['epsA_body_m2']:.4f} m2, A {h4['A_body_m2']:.4f} m2")
    for c in ("hot", "nominal", "cold"):
        d = h4[c]
        p(f"   {c:8s} beta {d['beta_deg']}: Qenv {d['Q_env_avg_W']:.1f} W + P {P_int[c]} W -> Teq "
          f"{d['T_eq_orbit_avg_C']:.1f} C; transient mean {d['T_transient_mean_C']:.1f} "
          f"[{d['T_transient_min_C']:.1f} .. {d['T_transient_max_C']:.1f}]  closure "
          f"{d['energy_closure_last_orbit_J']:.0f} J of {d['energy_throughput_last_orbit_J']:.3g}")
    for n in ("battery", "obc"):
        d = h5[n]
        p(f"H5 {n}: {d['P_W']} W / {d['G_cond_W_per_K']+d['G_rad_lin_W_per_K']:.3f} W/K = "
          f"{d['authority_K']:.1f} K authority, tau {d['tau_s']:.0f} s")
    p(f"   check battery rise (numeric) {h5['check_battery_rise_numeric_K']:.2f} K")
    p(f"H6 FPA: lift {h6['lift_K']:.1f} K, Q {h6['Q_pumped_W']:.2f} W, COP {h6['COP_required']:.3f}, "
      f"Carnot {h6['COP_carnot']:.2f}, fraction {h6['fraction_of_carnot']:.3f}")
    h7 = out["H7_mli_ideal"]
    p(f"H7 MLI N=20 e=0.03: series-gap eps_eff {h7['eps_eff_series_gaps']:.2e}; D1 formula "
      f"{h7['eps_eff_D1_formula']:.2e}; D1 quoted {h7['D1_quoted']}; N=0 check "
      f"{h7['check_N0_two_plates']:.5f} = {h7['check_two_plates_direct']:.5f}")


if __name__ == "__main__":
    main()
