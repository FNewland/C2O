"""S2 Chapter 14 -- WE14.2 in-orbit correlation of panel-to-structure conductances from housekeeping.

"Flight" data : the simulator's network code (ch14_simarticle.orbit_hk) flying the nominal case (cooler
                off, nadir, beta -31.2 deg, nominal environment, battery heater on thermostat), sampled at
                the TCS housekeeping period of 60 s (hk_structures.yaml SID 3), three orbits after eight
                orbits of settling. Each sample gets Gaussian noise sigma 0.25 K (X5, read as 2 sigma) and
                is quantised to 0.01 K (SID 3 packs temperatures as int16 x 100).
Published     : 0x0400-0x0407 (six panels, OBC, battery).
Book model    : ch13_netlib.transient with multipliers on four conductance groups, started at +/-30 %.
Fit           : least squares on all samples; the eclipse transients carry the information because the
                panels' cooling rate after eclipse entry is set by C / (G + 4 eps sigma A T^3).
Output ch14_inflight.json (also the arrays for Figure 14.3).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

import ch13_netlib as nl
import ch14_simarticle as sa

HERE = Path(__file__).resolve().parent
RNG = np.random.default_rng(20261202)
SIG = 0.25
BETA = -31.2
ENVN = nl.ENV["nominal"]
HK = ["panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz", "obc", "battery"]
base = nl.load_network()
P = nl.case_power(base, "nominal")
heaters = [nl.HEATERS["battery"], nl.HEATERS["obc"]]

names, t_hk, T_hk = sa.orbit_hk(BETA, ENVN, list(P), heaters=heaters)
idx_hk = [names.index(n) for n in HK]
truth = T_hk[:, idx_hk]
meas = np.round(truth + RNG.normal(0, SIG, truth.shape), 2)

GROUPS = {"G_pmX": ["panel_px-structure", "panel_mx-structure"],
          "G_pmY": ["panel_py-structure", "panel_my-structure"],
          "G_pZ": ["panel_pz-structure"],
          "G_obc": ["obc-structure"]}
GN = list(GROUPS)
START = np.array([1.3, 0.7, 1.3, 0.7])
N_PHASE = int(round(nl.PERIOD_S / 7.874))     # ~7.9 s per phase step, ~720 per orbit
q, ea, lit = nl.env_loads(base, BETA, ENVN, n_phase=N_PHASE)
P_tab = np.tile(P, (N_PHASE, 1))
dtp = nl.PERIOD_S / N_PHASE


def model(lnp, n_orbits=11):
    gm = {}
    for g, m in zip(GN, np.exp(lnp)):
        for lab in GROUPS[g]:
            gm[lab] = m
    net = base.copy_with(gmul=gm)
    r = nl.transient(net, q, ea, P_tab, n_orbits=n_orbits, heaters=heaters, T_init=288.0, record_all=True)
    t0 = (n_orbits - 3) * nl.PERIOD_S
    tt = r["t"] - t0
    out = np.zeros_like(meas)
    for k, nm in enumerate(HK):
        out[:, k] = np.interp(t_hk, tt, r["T"][:, net.idx[nm]])
    return out


def resid(lnp):
    return ((model(lnp) - meas) / SIG).ravel()


m0 = model(np.log(START))
mt = model(np.zeros(4))
fit = least_squares(resid, np.log(START), bounds=(np.log(0.3), np.log(3)), x_scale=0.3, diff_step=1e-3)
mf = model(fit.x)
cov = np.linalg.pinv(fit.jac.T @ fit.jac)
sd = np.sqrt(np.diag(cov))
corr = (cov / np.outer(sd, sd)).tolist()
# eclipse windows (first recorded orbit) for the figure: lit flag at the sample times
u = 2 * np.pi * ((t_hk % nl.PERIOD_S) / nl.PERIOD_S)
rd = np.cos(np.radians(BETA)) * np.cos(u)
lit_s = ~((rd < 0) & (np.sqrt(1 - rd ** 2) < 1 / nl.HRATIO))


def st(a):
    d = a - meas
    return {"mean": float(d.mean()), "sd": float(d.std(ddof=1)), "max_abs": float(np.abs(d).max()),
            "rms_by_node": dict(zip(HK, np.sqrt((d ** 2).mean(axis=0)).tolist()))}


out = {"n_samples": int(meas.shape[0]), "sensors": HK, "start": START.tolist(),
       "code_check_true_params": st(mt), "before": st(m0), "after": st(mf),
       "fitted": dict(zip(GN, np.exp(fit.x).tolist())), "fitted_1sd_ln": dict(zip(GN, sd.tolist())),
       "corr": corr, "nfev": int(fit.nfev),
       "fig": {"t_min": (t_hk / 60).tolist(), "lit": lit_s.astype(int).tolist(),
               "meas_px": meas[:, 0].tolist(), "start_px": m0[:, 0].tolist(), "fit_px": mf[:, 0].tolist(),
               "meas_my": meas[:, 3].tolist(), "start_my": m0[:, 3].tolist(), "fit_my": mf[:, 3].tolist()}}
(HERE / "ch14_inflight.json").write_text(json.dumps(out, indent=1))
print("n", out["n_samples"])
for k in ("code_check_true_params", "before", "after"):
    print(k, {a: (round(b, 3) if isinstance(b, float) else {x: round(y, 3) for x, y in b.items()})
              for a, b in out[k].items()})
print("fitted", {k: round(v, 3) for k, v in out["fitted"].items()}, {k: round(v, 3) for k, v in out["fitted_1sd_ln"].items()})
print("corr", np.round(np.array(corr), 2))
