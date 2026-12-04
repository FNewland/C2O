"""S2 Chapter 14 -- WE14.1 correlation of the book model against a synthetic thermal-balance test.

Test article : the simulator's network code (ch14_simarticle.py) with the configured parameters, in the
               thermal-balance chamber of Chapter 13 (wings stowed, black shroud at 100 K, absorbed-flux
               test heaters on each body face).
Measurements : steady temperatures at 14 thermocouple nodes + battery heater duty, three balance cases
               (hot operational, cold operational, survival), with Gaussian noise sigma 0.25 K
               [ASSUMPTION: X5 sensor accuracy +/-0.5 K read as 2 sigma], seed 20261201.
Book model   : ch13_netlib.py (independent code) with 12 parameter multipliers, started from a perturbed
               set (each multiplier 0.7 or 1.3, i.e. +/-30 %).
Method       : (1) check the two codes agree at the true parameters; (2) sensitivity matrix
               dT/d ln p by central differences; (3) GEVS 2.6.4.5 statistics before; (4) weighted least
               squares on ln p (scipy least_squares, trust-region reflective, bounds x0.3..x3);
               (5) statistics after; (6) identifiability from the singular values of the scaled
               Jacobian and the parameter correlation matrix; (7) a fourth balance case designed to
               separate the worst-correlated pair; (8) linearised propagation of the fitted-parameter
               covariance to three flight hot-case temperatures.

Output ch14_correlation.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

import ch13_netlib as nl
import ch14_simarticle as sa

HERE = Path(__file__).resolve().parent
RNG = np.random.default_rng(20261201)
SIG = 0.25
T_SHROUD = 100.0
SENSORS = ["panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz", "structure", "obc",
           "battery", "ttc", "payload", "aocs", "prop", "thruster"]
BAT_SET = 7.5 + nl.K0          # thermostat mid-band (+5/+10 C)

base = nl.load_network()
names = base.names

# parameters: label -> (kind, list of conductor/radiative labels or surface nodes)
PARAMS = {
    "G_panel_pmX": ("g", ["panel_px-structure", "panel_mx-structure"]),
    "G_panel_pmY": ("g", ["panel_py-structure", "panel_my-structure"]),
    "G_panel_pZ": ("g", ["panel_pz-structure"]),
    "G_panel_mZ": ("g", ["panel_mz-structure"]),
    "G_obc": ("g", ["obc-structure"]),
    "G_bat_pY": ("g", ["battery-panel_py"]),
    "G_bat_str": ("g", ["battery-structure"]),
    "G_payload_mZ": ("g", ["payload-panel_mz"]),
    "G_ttc": ("g", ["ttc-structure"]),
    "G_aocs": ("g", ["aocs-structure"]),
    "eA_internal": ("r", [lab for *_, lab in base.rad]),
    "eps_external": ("e", ["panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz"]),
}
PNAMES = list(PARAMS)
START = np.array([1.3, 0.7, 1.3, 0.7, 1.3, 0.7, 1.3, 0.7, 1.3, 0.7, 1.3, 0.92])
# eps_external starts 8 % low: 30 % would push eps above 1 on the radiator.


def model_net(mult):
    gm, rm, em = {}, {}, {}
    for (k, (kind, labs)), m in zip(PARAMS.items(), mult):
        for lab in labs:
            {"g": gm, "r": rm, "e": em}[kind][lab] = m
    return base.copy_with(gmul=gm, radmul=rm, epsmul=em, stowed=True)


# ---- balance cases: heater powers and dissipation ----
FACES = ["panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz"]
CASES = {"hot_op": (-31.2, "hot", "nadir", "hot"),
         "cold_op": (-20.8, "cold", "nadir", "nominal"),
         "survival": (-20.8, "cold", "tumble", "shed")}


def case_inputs(case, extra_face=None):
    beta, env, att, pcase = CASES[case] if case in CASES else CASES["cold_op"]
    q, ea, _ = nl.env_loads(base, beta, nl.ENV[env], attitude=att)
    qh = np.zeros(len(names))
    for f in FACES:
        qh[base.idx[f]] = q[:, base.idx[f]].mean()
    if extra_face:                      # the designed fourth case
        for f, w in extra_face.items():
            qh[base.idx[f]] += w
    P = nl.case_power(base, pcase)
    return qh, P


INPUTS = {c: case_inputs(c) for c in CASES}


def ea_of(net):
    ea = np.zeros(len(names))
    for s in net.surf:
        ea[net.idx[s.node]] += s.eps * s.area
    return ea


def solve_case(net, qh, P, solver="book"):
    """Steady temperatures and battery heater power (W) with the battery thermostat at mid-band."""
    ea = ea_of(net) if solver == "book" else np.array(SIM[2])
    qa = qh + ea * nl.SIGMA * T_SHROUD ** 4
    if solver == "book":
        T = nl.steady(net, qa, ea, P, T0=285.0)
    else:
        T, _ = sa.steady(SIM[0], SIM[1], list(ea), qa, P)
    ib = names.index("battery")
    if T[ib] < BAT_SET:                 # heater regulating: hold at mid-band and read the power
        if solver == "book":
            T = nl.steady(net, qa, ea, P, T0=285.0, fixed={"battery": BAT_SET})
            f = nl.rhs(net, T, qa.copy(), ea, P)
            ph = -f[ib]
        else:
            T, resid = sa.steady(SIM[0], SIM[1], list(ea), qa, P, fixed={"battery": BAT_SET})
            ph = -resid[ib]
        return T, ph
    return T, 0.0


SIM = sa.build(stowed=True)
truth = {c: solve_case(None, *INPUTS[c], solver="sim") for c in CASES}
meas = {c: (truth[c][0][[names.index(s) for s in SENSORS]] + RNG.normal(0, SIG, len(SENSORS)),
            truth[c][1] / 8.0) for c in CASES}

# (1) code-to-code check at true parameters
true_book = {c: solve_case(model_net(np.ones(len(PNAMES))), *INPUTS[c]) for c in CASES}
code_check = max(float(np.max(np.abs(true_book[c][0] - truth[c][0]))) for c in CASES)
duty_check = max(abs(true_book[c][1] - truth[c][1]) for c in CASES)


def predict(lnp, cases=CASES, inputs=INPUTS):
    net = model_net(np.exp(lnp))
    T, D = {}, {}
    for c in cases:
        Tc, ph = solve_case(net, *inputs[c])
        T[c] = Tc[[names.index(s) for s in SENSORS]]
        D[c] = ph / 8.0
    return T, D


W_DUTY = 0.05 / 2.0    # duty residual scaled so that the GEVS 5 % tolerance counts as 2 sigma


def residuals(lnp, cases=CASES, inputs=INPUTS, mz=None):
    T, D = predict(lnp, cases, inputs)
    mz = mz or meas
    r = []
    for c in cases:
        r.extend((T[c] - mz[c][0]) / SIG)
        r.append((D[c] - mz[c][1]) / W_DUTY)
    return np.array(r)


def stats(lnp, cases=CASES, mz=None, inputs=INPUTS):
    mz = mz or meas
    T, D = predict(lnp, cases, inputs)
    dT = np.concatenate([T[c] - mz[c][0] for c in cases])
    return {"mean_dT": float(dT.mean()), "sd_dT": float(dT.std(ddof=1)), "max_abs_dT": float(np.max(np.abs(dT))),
            "n_over_5K": int(np.sum(np.abs(dT) > 5)),
            "duty_model": {c: float(D[c]) for c in cases}, "duty_meas": {c: float(mz[c][1]) for c in cases},
            "max_duty_err": float(max(abs(D[c] - mz[c][1]) for c in cases)),
            "pass_mean": bool(abs(dT.mean()) < 1.0), "pass_sd": bool(dT.std(ddof=1) < 2.5),
            "pass_duty": bool(max(abs(D[c] - mz[c][1]) for c in cases) < 0.05)}


# (2) sensitivity matrix at the true parameters (K per unit ln p)
def sens(lnp0, case):
    S = np.zeros((len(SENSORS), len(PNAMES)))
    for k in range(len(PNAMES)):
        d = np.zeros(len(PNAMES)); d[k] = 0.05
        Tp, _ = predict(lnp0 + d, [case]); Tm, _ = predict(lnp0 - d, [case])
        S[:, k] = (Tp[case] - Tm[case]) / 0.1
    return S


SENS = {c: sens(np.zeros(len(PNAMES)), c) for c in CASES}

lnp0 = np.log(START)
before = stats(lnp0)
fit = least_squares(residuals, lnp0, bounds=(np.log(0.3), np.log(3.0)), x_scale=0.3, diff_step=1e-3)
after = stats(fit.x)

# (6) identifiability
J = fit.jac
U, sv, Vt = np.linalg.svd(J, full_matrices=False)
cov = np.linalg.pinv(J.T @ J)
sd = np.sqrt(np.diag(cov))
corr = cov / np.outer(sd, sd)
pairs = []
for i in range(len(PNAMES)):
    for j in range(i + 1, len(PNAMES)):
        pairs.append((PNAMES[i], PNAMES[j], float(corr[i, j])))
pairs.sort(key=lambda x: -abs(x[2]))

# (7) fourth case: the cold-op case with an extra 3 W test heater on the -Z (radiator) face only
INPUTS4 = dict(INPUTS)
INPUTS4["cold_op_mZ3W"] = case_inputs("cold_op", {"panel_mz": 3.0})
CASES4 = dict(CASES); CASES4["cold_op_mZ3W"] = CASES["cold_op"]
t4 = solve_case(None, *INPUTS4["cold_op_mZ3W"], solver="sim")
meas4 = dict(meas)
meas4["cold_op_mZ3W"] = (t4[0][[names.index(s) for s in SENSORS]] + RNG.normal(0, SIG, len(SENSORS)),
                         t4[1] / 8.0)
fit4 = least_squares(lambda x: residuals(x, CASES4, INPUTS4, meas4), lnp0, bounds=(np.log(0.3), np.log(3.0)),
                     x_scale=0.3, diff_step=1e-3)
cov4 = np.linalg.pinv(fit4.jac.T @ fit4.jac)
sd4 = np.sqrt(np.diag(cov4))
corr4 = cov4 / np.outer(sd4, sd4)

# (8) flight prediction uncertainty: hot-case orbit-average temperatures, linearised
q, ea_f, _ = nl.env_loads(base, -31.2, nl.ENV["hot"])
Pf = nl.case_power(base, "hot")
FL = ["obc", "battery", "payload"]


def flight_T(lnp):
    m = np.exp(lnp)
    gm, rm, em = {}, {}, {}
    for (k, (kind, labs)), mm in zip(PARAMS.items(), m):
        for lab in labs:
            {"g": gm, "r": rm, "e": em}[kind][lab] = mm
    net = base.copy_with(gmul=gm, radmul=rm, epsmul=em)
    ea = np.zeros(len(names))
    for s in net.surf:
        ea[net.idx[s.node]] += s.eps * s.area
    T = nl.steady(net, q.mean(axis=0), ea, Pf, T0=300.0)
    return np.array([T[net.idx[n]] for n in FL])


Gf = np.zeros((len(FL), len(PNAMES)))
for k in range(len(PNAMES)):
    d = np.zeros(len(PNAMES)); d[k] = 0.02
    Gf[:, k] = (flight_T(fit.x + d) - flight_T(fit.x - d)) / 0.04
flight_cov = Gf @ cov @ Gf.T
flight_2sd = {n: float(2 * math.sqrt(flight_cov[i, i])) for i, n in enumerate(FL)}
flight_shift = {n: float(v) for n, v in zip(FL, flight_T(fit.x) - flight_T(np.zeros(len(PNAMES))))}
flight_start_err = {n: float(v) for n, v in zip(FL, flight_T(lnp0) - flight_T(np.zeros(len(PNAMES))))}

out = {
    "seed": 20261201, "sigma_K": SIG, "sensors": SENSORS, "params": PNAMES,
    "start_multipliers": START.tolist(),
    "code_check_max_dT_K": code_check, "code_check_max_dPheater_W": duty_check,
    "truth_C": {c: {s: float(truth[c][0][names.index(s)] - nl.K0) for s in SENSORS} for c in CASES},
    "truth_duty": {c: float(truth[c][1] / 8.0) for c in CASES},
    "before": before, "after": after,
    "fitted_multipliers": dict(zip(PNAMES, np.exp(fit.x).tolist())),
    "fitted_1sd_ln": dict(zip(PNAMES, sd.tolist())),
    "singular_values": sv.tolist(),
    "condition_number": float(sv[0] / sv[-1]),
    "top_correlations": pairs[:6],
    "fit4_multipliers": dict(zip(PNAMES, np.exp(fit4.x).tolist())),
    "fit4_1sd_ln": dict(zip(PNAMES, sd4.tolist())),
    "fit4_corr_of_top_pair": float(corr4[PNAMES.index(pairs[0][0]), PNAMES.index(pairs[0][1])]),
    "fit4_condition_number": float(np.linalg.svd(fit4.jac, compute_uv=False)[0]
                                   / np.linalg.svd(fit4.jac, compute_uv=False)[-1]),
    "fit4_stats": stats(fit4.x, CASES4, meas4, INPUTS4),
    "flight_hot_2sd_K": flight_2sd, "flight_hot_shift_after_fit_K": flight_shift,
    "flight_hot_error_at_start_K": flight_start_err,
    "sensitivity_K_per_lnp": {c: SENS[c].tolist() for c in CASES},
    "nfev": int(fit.nfev),
}
(HERE / "ch14_correlation.json").write_text(json.dumps(out, indent=2))
print("code check", code_check, duty_check)
print("truth duty", out["truth_duty"])
print("before", json.dumps(before, indent=0))
print("after", json.dumps(after, indent=0))
print("fitted", {k: round(v, 3) for k, v in out["fitted_multipliers"].items()})
print("1sd", {k: round(v, 3) for k, v in out["fitted_1sd_ln"].items()})
print("sv", [round(s, 2) for s in sv], "cond", round(out["condition_number"], 1))
print("pairs", pairs[:6])
print("fit4", {k: round(v, 3) for k, v in out["fit4_multipliers"].items()})
print("fit4 1sd", {k: round(v, 3) for k, v in out["fit4_1sd_ln"].items()}, out["fit4_corr_of_top_pair"],
      out["fit4_condition_number"])
print("flight 2sd", flight_2sd, "shift", flight_shift, "start err", flight_start_err)
