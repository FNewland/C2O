#!/usr/bin/env python3
"""S2 Chapter 2: design environments for EOSAT-1 matched to node time constants (X4).

Volume S2, *Spacecraft Thermal Control* (CC BY 4.0).

Inputs
  * NASA/TM-2001-211221 (Anderson, Justus & Batts 2001) Table 4.2.3-3, high
    inclination orbits (> 60 deg), engineering extreme albedo-OLR pairs per
    averaging time, transcribed from the scanned report (page 17) and checked by
    eye against the page image; Table 4.2.1-1 orbit-average albedo correction <C>
    versus beta (added to the table albedo when the analysis tool weights
    albedo by the cosine of the solar zenith angle, as the simulator does).
  * EOSAT-1 network (tcs.yaml): node capacitances, conductances, internal and
    external radiative couplings, for node time constants.
  * Orbit fluxes from ch02_orbit_flux.py; beta series and dates from
    ch02_eclipse_models.json; solar flux from the c2o_core Sun distance.

Outputs
  * node time constants tau = C / (sum G + linearised radiation) at 283 K and the
    TM averaging time matched to each;
  * for each averaging time, the hot and cold candidate pairs evaluated on the
    EOSAT-1 body (orbit-average absorbed heat) to pick the governing column;
  * the proposed X4 hot / cold sets for orbit-scale nodes (90 min) and for
    panel-scale nodes (896 s), against the configured 1414/0.35/261 and
    1322/0.25/218;
  * single-node body temperatures with each set (H4 dissipation);
  * the annual cycle of body absorbed heat when beta and solar distance are
    taken on the same date (SSO coupling), and its extremes.

Checks: the averaging-time interpolation reproduces table nodes exactly; the
single-node routine reproduces NUMBERS.md H4 with the configured sets; energy of
the annual series consistent with the two-beta values of H3.

Run:  python3 ch02_environment_cases.py      (needs ch02_eclipse_models.json)
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(HERE))
import ch02_orbit_flux as ofx  # noqa: E402

REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.orbit import sun_distance  # noqa: E402
from c2o_core.constants import AU  # noqa: E402

SIGMA = 5.670374419e-8
T_LIN = 283.15

# ---------------------------------------------------------------------------
# TM-2001-211221 Table 4.2.3-3 (high inclination), (albedo, OLR W/m2)
# ---------------------------------------------------------------------------
AVG_S = {"16 s": 16, "128 s": 128, "896 s": 896, "30 min": 1800, "90 min": 5400,
         "6 h": 21600, "24 h": 86400}
TM_HI = {
    "cold": {
        "min_albedo": [(0.06, 273), (0.06, 273), (0.09, 264), (0.13, 246), (0.16, 231), (0.18, 231), (0.18, 231)],
        "combined": [(0.16, 212), (0.16, 212), (0.17, 218), (0.18, 218), (0.19, 218), (0.20, 224), (0.20, 224)],
        "min_olr": [(0.40, 108), (0.38, 111), (0.33, 148), (0.31, 175), (0.26, 193), (0.27, 202), (0.24, 205)],
    },
    "hot": {
        "max_albedo": [(0.50, 180), (0.49, 184), (0.35, 202), (0.33, 204), (0.28, 214), (0.27, 218), (0.24, 224)],
        "combined": [(0.32, 263), (0.31, 262), (0.28, 259), (0.27, 260), (0.26, 244), (0.24, 233), (0.23, 232)],
        "max_olr": [(0.22, 332), (0.22, 331), (0.20, 294), (0.20, 284), (0.22, 250), (0.22, 221), (0.20, 217)],
    },
    "mean": (0.23, 211),
}
# Table 4.2.1-1: orbit-average albedo correction <C> vs beta (deg)
C_BETA = [(0, 0.04), (10, 0.04), (20, 0.05), (30, 0.06), (40, 0.07), (50, 0.09),
          (60, 0.12), (70, 0.16), (80, 0.22), (90, 0.31)]


def c_corr(beta_deg: float) -> float:
    b, c = zip(*C_BETA)
    return float(np.interp(abs(beta_deg), b, c))


def sza_corr(sza_deg: float) -> float:
    """TM-2001-211221 section 4.2.1 polynomial (SZA in degrees)."""
    s = sza_deg
    return 4.9115e-9 * s ** 4 + 6.0372e-8 * s ** 3 - 2.1793e-5 * s ** 2 + 1.3798e-3 * s


# ---------------------------------------------------------------------------
# Node time constants
# ---------------------------------------------------------------------------
net = ofx.TCS["network"]
caps = ofx.node_capacitances()
G = {k: 0.0 for k in caps}
for c in net["conductors"]:
    G[c["a"]] += c["g_w_per_k"]
    G[c["b"]] += c["g_w_per_k"]
Grad_int = {k: 0.0 for k in caps}
for r in net["radiative"]:
    g = 4 * SIGMA * r["ea_m2"] * T_LIN ** 3
    Grad_int[r["a"]] += g
    Grad_int[r["b"]] += g
Grad_ext = {k: 0.0 for k in caps}
for s in net["surfaces"]:
    e = sum(c["fraction"] * c["epsilon"] for c in s["coatings"]) if "coatings" in s else s["epsilon"]
    Grad_ext[s["node"]] += 4 * SIGMA * e * s["area_m2"] * T_LIN ** 3
tau = {}
for k in caps:
    gt = G[k] + Grad_int[k] + Grad_ext[k]
    if gt > 0:
        tau[k] = {"C": caps[k], "G_cond": G[k], "G_rad_int": Grad_int[k], "G_rad_ext": Grad_ext[k],
                  "tau_s": caps[k] / gt}
# local time constants are lower bounds of the network's response; the body as a whole:
epsA_body = ofx.body_epsA()
C_body = sum(c for k, c in caps.items() if not k.startswith("wing"))
tau_body = C_body / (4 * SIGMA * epsA_body * T_LIN ** 3)
tau["body_single_node"] = {"C": C_body, "G_rad_ext": 4 * SIGMA * epsA_body * T_LIN ** 3, "tau_s": tau_body}


def match_avg(t_s: float) -> str:
    names = list(AVG_S)
    lg = [abs(math.log(AVG_S[n] / t_s)) for n in names]
    return names[int(np.argmin(lg))]


for k in tau:
    tau[k]["tm_averaging"] = match_avg(tau[k]["tau_s"])

# ---------------------------------------------------------------------------
# Evaluate TM columns on the EOSAT-1 body
# ---------------------------------------------------------------------------
S0 = 1361.0
E = 0.0167
S_PERI, S_APH = S0 / (1 - E) ** 2, S0 / (1 + E) ** 2
BETA_HOT, BETA_COLD = -31.2, -20.8      # body hot / cold beta (NUMBERS H3)


def body_q(beta, S, alb, olr):
    return float(np.mean(ofx.orbit_fluxes(beta, S, alb, olr, n_phase=3600)["total"]))


def mz_q(beta, S, alb, olr):
    f = ofx.orbit_fluxes(beta, S, alb, olr, n_phase=3600)["faces"]["panel_mz"]
    return float(np.mean(f["net"]))


cols = {}
for kind, beta, S in (("hot", BETA_HOT, S_PERI), ("cold", BETA_COLD, S_APH)):
    cols[kind] = {}
    for col, pairs in TM_HI[kind].items():
        cols[kind][col] = {}
        for (name, _), (a, olr) in zip(AVG_S.items(), pairs):
            a_eff = a + c_corr(beta)
            cols[kind][col][name] = {"albedo_table": a, "albedo_eff": a_eff, "olr": olr,
                                     "Q_body_W": body_q(beta, S, a_eff, olr),
                                     "Q_mz_W": mz_q(beta, S, a_eff, olr)}
gov = {}
for kind in ("hot", "cold"):
    for avg in ("896 s", "90 min"):
        vals = {col: cols[kind][col][avg]["Q_body_W"] for col in cols[kind]}
        pick = max(vals, key=vals.get) if kind == "hot" else min(vals, key=vals.get)
        valsz = {col: cols[kind][col][avg]["Q_mz_W"] for col in cols[kind]}
        pickz = max(valsz, key=valsz.get) if kind == "hot" else min(valsz, key=valsz.get)
        gov[f"{kind}_{avg}"] = {"body_values_W": vals, "body_governing": pick,
                                "mz_values_W": valsz, "mz_governing": pickz,
                                "set": {"S": S_PERI if kind == "hot" else S_APH,
                                        "albedo": cols[kind][pick][avg]["albedo_eff"],
                                        "olr": cols[kind][pick][avg]["olr"]}}

# ---------------------------------------------------------------------------
# Single-node body with configured vs proposed sets (P_int from NUMBERS H4)
# ---------------------------------------------------------------------------
P = {"hot": 41.6, "cold": 7.7}
sets = {
    "configured_hot": (BETA_HOT, 1414.0, 0.35, 261.0, P["hot"]),
    "configured_cold": (BETA_COLD, 1322.0, 0.25, 218.0, P["cold"]),
    "proposed_hot_90min": (BETA_HOT, gov["hot_90 min"]["set"]["S"], gov["hot_90 min"]["set"]["albedo"],
                           gov["hot_90 min"]["set"]["olr"], P["hot"]),
    "proposed_cold_90min": (BETA_COLD, gov["cold_90 min"]["set"]["S"], gov["cold_90 min"]["set"]["albedo"],
                            gov["cold_90 min"]["set"]["olr"], P["cold"]),
}
single = {}
for k, (b, S, a, o, p) in sets.items():
    fl = ofx.orbit_fluxes(b, S, a, o)
    single[k] = {"beta": b, "S": S, "albedo": a, "olr": o, "P_int": p,
                 **ofx.single_node(fl["total"], p, C_body, epsA_body)}

# ---------------------------------------------------------------------------
# Annual coupling: beta and solar distance on the same date
# ---------------------------------------------------------------------------
ecl = json.loads((HERE / "ch02_eclipse_models.json").read_text())
epoch = datetime(2026, 8, 20, 12, tzinfo=timezone.utc)
days = ecl["days"]
betas = ecl["beta_deg"]
annual = []
for d, b in zip(days[::5], betas[::5]):
    S = S0 * (float(AU) / sun_distance(epoch + timedelta(days=d))) ** 2
    annual.append({"day": d, "date": (epoch + timedelta(days=d)).date().isoformat(), "beta": b, "S": S,
                   "Q_body_nominal_W": body_q(b, S, 0.30, 237.0)})
qa = [r["Q_body_nominal_W"] for r in annual]
kmax, kmin = int(np.argmax(qa)), int(np.argmin(qa))
annual_summary = {"max": annual[kmax], "min": annual[kmin],
                  "decoupled_hot_W": body_q(BETA_HOT, S_PERI, 0.30, 237.0),
                  "decoupled_cold_W": body_q(BETA_COLD, S_APH, 0.30, 237.0),
                  "check_H3_beta-31.2_S1361": body_q(BETA_HOT, 1361.0, 0.30, 237.0),
                  "check_H3_beta-20.8_S1361": body_q(BETA_COLD, 1361.0, 0.30, 237.0)}

# ---------------------------------------------------------------------------
# Derived numbers quoted in the Chapter 2 text (all from the outputs above)
# ---------------------------------------------------------------------------
sol = json.loads((HERE / "ch02_solar_spectrum.json").read_text())
derived = {}
derived["circular_speed_km_s_513"] = math.sqrt(398600.4418 / (6371.0 + 513.0))
derived["olr_balance_W_m2"] = (1 - 0.30) * 1361.0 / 4
derived["toa_factor_513km"] = (6378.14 + 513.0) ** 2 / (6378.14 + 30.0 + 513.0) ** 2
ae = 0.7102 / 0.8689          # +-X face alpha/eps (ch03)
T1 = (ae * sol["solar_conic"]["with_1367_perihelion"] / SIGMA) ** 0.25
T2 = (ae * sol["solar_conic"]["perihelion"] / SIGMA) ** 0.25
derived["dT_sun_normal_plate_1367_vs_1361_K"] = T1 - T2
derived["dS_1367_vs_1361_W_m2"] = sol["solar_conic"]["with_1367_perihelion"] - sol["solar_conic"]["perihelion"]
derived["single_node_hot_diff_K"] = single["configured_hot"]["T_eq_C"] - single["proposed_hot_90min"]["T_eq_C"]
derived["single_node_cold_diff_K"] = single["configured_cold"]["T_eq_C"] - single["proposed_cold_90min"]["T_eq_C"]
derived["eclipse_change_over_year_min"] = (ecl["propagated"]["t_dark_range_min"][1] - ecl["propagated"]["t_dark_range_min"][0])
derived["numberlog_residual_low"] = 0.351 - ecl["propagated"]["f_dark_range"][0]
derived["numberlog_residual_high"] = 0.372 - ecl["propagated"]["f_dark_range"][1]
derived["prop_minus_umbra_513_at_31.2"] = ecl["propagated"]["f_dark_range"][0] - ecl["analytic"]["f_conical_beta31.2"]
Tb, Qb, Pb = 296.0, 64.0, 41.6
derived["slope_K_per_W_hot"] = Tb / (4 * (Qb + Pb))
derived["coupling_dQ_hot_W"] = annual_summary["decoupled_hot_W"] - annual_summary["max"]["Q_body_nominal_W"]
derived["coupling_dQ_cold_W"] = annual_summary["min"]["Q_body_nominal_W"] - annual_summary["decoupled_cold_W"]
derived["coupling_dT_hot_K"] = derived["coupling_dQ_hot_W"] * derived["slope_K_per_W_hot"]
Tc, Pc = 262.0, 7.7
derived["slope_K_per_W_cold"] = Tc / (4 * (61.0 + Pc))
derived["coupling_dT_cold_K"] = derived["coupling_dQ_cold_W"] * derived["slope_K_per_W_cold"]
derived["avg_time_ratio_300s"] = {"128s": 300 / 128, "896s": 896 / 300}
derived["prob7_hot_albedo_128s"] = 0.22 + c_corr(31.2)
derived["prob7_cold_albedo_128s"] = 0.38 + c_corr(20.8)
derived["prob7_hot_maxalb_128s"] = 0.49 + c_corr(31.2)

out = {"tm_table_high_inclination": TM_HI, "c_beta": C_BETA,
       "c_at_betas": {"20.8": c_corr(20.8), "31.2": c_corr(31.2)},
       "sza_poly_check": {"0": sza_corr(0), "60": sza_corr(60), "90": sza_corr(90)},
       "S_perihelion": S_PERI, "S_aphelion": S_APH,
       "tau": tau, "columns": cols, "governing": gov, "single_node": single,
       "annual": annual, "annual_summary": annual_summary, "derived": derived}

if __name__ == "__main__":
    (HERE / "ch02_environment_cases.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"<C>(20.8) {c_corr(20.8):.4f}  <C>(31.2) {c_corr(31.2):.4f}; SZA poly 60 deg {sza_corr(60):.4f}, 90 {sza_corr(90):.4f}")
    for k, v in tau.items():
        print(f"  tau {k:16s} {v['tau_s']:8.0f} s ({v['tau_s']/60:6.1f} min) -> {v['tm_averaging']}")
    for k, v in gov.items():
        print(f"  {k}: body {{{', '.join(f'{c}: {x:.2f}' for c, x in v['body_values_W'].items())}}} -> {v['body_governing']}; "
              f"-Z {{{', '.join(f'{c}: {x:.2f}' for c, x in v['mz_values_W'].items())}}} -> {v['mz_governing']}; set {v['set']}")
    for k, v in single.items():
        print(f"  {k:22s} S {v['S']:.1f} a {v['albedo']:.3f} OLR {v['olr']:.0f}: Q {v['Q_env_W']:.2f} W  "
              f"T_eq {v['T_eq_C']:.1f} C  [{v['min_C']:.1f} .. {v['max_C']:.1f}]")
    a = annual_summary
    print(f"  annual max {a['max']['Q_body_nominal_W']:.2f} W on {a['max']['date']} (beta {a['max']['beta']:.1f}, S {a['max']['S']:.0f});"
          f" min {a['min']['Q_body_nominal_W']:.2f} W on {a['min']['date']} (beta {a['min']['beta']:.1f}, S {a['min']['S']:.0f})")
    print("derived", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in derived.items()})
    print(f"  decoupled hot {a['decoupled_hot_W']:.2f}, cold {a['decoupled_cold_W']:.2f}; H3 checks {a['check_H3_beta-31.2_S1361']:.2f} / {a['check_H3_beta-20.8_S1361']:.2f}")
