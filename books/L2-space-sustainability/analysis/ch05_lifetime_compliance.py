#!/usr/bin/env python3
"""L2 Chapter 5 -- probabilistic orbit lifetime to ESA's verification standard (WE 5.2).

ESSB-ST-U-007 clause 6.2 f-g asks for the orbit lifetime to be assessed probabilistically,
varying the start epoch over a full solar cycle (~11 years), and compares the 50th
percentile with the 5-year limit when the end-of-life eccentricity is below 0.3. The ESA
CubeSat workshop (ESA-TECQI-HO-2025-003724) adds: yearly start epochs, at least two solar
activity models.

Two density models:
  A  CIRA-72 exponential table of 00_baseline_check.py, scaled by k(F) = 0.35 exp(s (F-70)),
     a log-linear law through prop.yaml's own anchors: x0.35 at solar minimum (F10.7 = 70)
     and x1.136 at the F10.7 ~ 150 design case. It gives x1 (the mean table) at F = 141.4.
  B  NRLMSIS 2.1 global-mean density table of SpaceCDF (physics/disposal.py), a different
     model family; below 150 km (outside its table) the CIRA shape is joined continuously.
Solar cycle: F10.7(t) = 135 - 65 cos(2 pi (t - t_min)/11 yr), i.e. 70 at minimum and 200 at
maximum (the D3 activity cases 70/140/200). Start epochs: 0, 1, ..., 10 yr after minimum.
Cases: natural decay from 513 km (circular) and the 513 x 390 km disposal orbit, both
counted from end of mission, with B = 77.9 kg/m2 and B x 0.8, x 1.0, x 1.2.

Checks: (1) with F held at 141.4 (k = 1) model A reproduces H1a/H3a; at F = 70 it
reproduces H1b/H3b (limiting case). (2) the percentile is computed two ways
(numpy median and sorted-sample interpolation). Run time ~1-2 min.
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch05to08_common import base, scdf, dump, show, HERE  # noqa: E402

MU, RE, YEAR = base.MU, base.RE, base.YEAR
H_STOP = base.H_STOP
B0 = 77.9
S_LOG = math.log(1.136 / 0.35) / (150.0 - 70.0)      # per sfu
F_MEAN_EQUIV = 70.0 + math.log(1 / 0.35) / S_LOG       # F at which k = 1


def k_A(F):
    return 0.35 * math.exp(S_LOG * (F - 70.0))


def rho_A(h_m, F):
    return base.rho(h_m, k_A(F))


_CIRA150 = float(base.rho(150e3))
_TF = np.array([float(f) for f, _ in scdf._LOG_RHO])
_TA = np.array(scdf._ALTS) * 1e3
_TL = np.array([list(row) for _, row in scdf._LOG_RHO])     # [F, alt] log10 density


def rho_B(h_m, F):
    """NRLMSIS 2.1 global-mean table (SpaceCDF), linear in log10(rho) in F and altitude."""
    f = min(max(F, _TF[0]), _TF[-1])
    col = np.array([np.interp(f, _TF, _TL[:, j]) for j in range(_TL.shape[1])])
    h = np.asarray(h_m, dtype=float)
    hi = 10.0 ** np.interp(np.clip(h, _TA[0], _TA[-1]), _TA, col)
    lo = base.rho(h) * (10.0 ** col[0]) / _CIRA150
    return np.where(h >= _TA[0], hi, lo)


def F_cycle(t_yr, phase_yr):
    return 135.0 - 65.0 * math.cos(2 * math.pi * (t_yr + phase_yr) / 11.0)


_EG = np.linspace(0.0, 2 * np.pi, 361)[:-1]


def rates(a, e, B, rho_of_h):
    if e < 1e-7:                                   # circular: exact single-point rate
        return float(-rho_of_h(np.array([a - RE]))[0] * math.sqrt(MU * a) / B), 0.0
    cosE = np.cos(_EG)
    r = a * (1 - e * cosE)
    v2 = MU * (2.0 / r - 1.0 / a)
    v = np.sqrt(v2)
    rho = rho_of_h(r - RE)
    aT = -rho * v2 / (2.0 * B)
    cosf = (cosE - e) / (1 - e * cosE)
    w = 1 - e * cosE
    return np.mean(2 * a * a * v * aT / MU * w), np.mean(2 * (e + cosf) * aT / v * w)


def lifetime(ha_km, hp_km, B, model, F_of_t):
    ra, rp = RE + ha_km * 1e3, RE + hp_km * 1e3
    a0, e0 = (ra + rp) / 2, (ra - rp) / (ra + rp)
    rho_fn = rho_A if model == "A" else rho_B

    def f(t, y):
        a, e = max(y[0], RE + 80e3), min(max(y[1], 0.0), 0.5)
        F = F_of_t(t / YEAR)
        da, de = rates(a, e, B, lambda h: rho_fn(h, F))
        return [da, de if e > 1e-6 else min(de, 0.0)]

    def hit(t, y):
        return y[0] * (1 - max(y[1], 0.0)) - (RE + H_STOP)
    hit.terminal, hit.direction = True, -1
    sol = solve_ivp(f, (0, 200 * YEAR), [a0, e0], events=hit, rtol=1e-6, atol=[10.0, 1e-8],
                    max_step=5 * 86400.0)
    return sol.t_events[0][0] / YEAR if sol.t_events[0].size else 200.0


def pct(x, p):
    return float(np.percentile(np.asarray(x), p))


def pct_manual(x, p):
    s = sorted(x)
    pos = (len(s) - 1) * p / 100.0
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def main():
    res = {"inputs": {"B_kg_m2": B0, "s_log_per_sfu": round(S_LOG, 5),
                      "F_at_k_equal_1": round(F_MEAN_EQUIV, 1),
                      "cycle": "F10.7 = 135 - 65 cos(2 pi (t+phase)/11), 70..200",
                      "start_phases_yr": list(range(11)), "B_multipliers": [0.8, 1.0, 1.2],
                      "orbits": {"natural": [513, 513], "disposal": [513, 390]}}}
    # limiting-case checks against H1/H3 (constant activity, model A)
    chk = {}
    for name, (ha, hp) in {"natural": (513, 513), "disposal": (513, 390)}.items():
        chk[f"{name}_k1_yr"] = round(lifetime(ha, hp, B0, "A", lambda t: F_MEAN_EQUIV), 2)
        chk[f"{name}_F70_yr"] = round(lifetime(ha, hp, B0, "A", lambda t: 70.0), 2)
    chk["H_values_expected"] = {"natural": [4.95, 14.15], "disposal": [1.46, 4.17]}
    # model B at constant F (prop.yaml quotes NRLMSIS 2.1 F=140 natural 4.7 yr; F=70 33 yr)
    chk["modelB_natural_F140_yr"] = round(lifetime(513, 513, B0, "B", lambda t: 140.0), 2)
    chk["modelB_natural_F70_yr"] = round(lifetime(513, 513, B0, "B", lambda t: 70.0), 2)
    chk["modelB_disposal_F70_yr"] = round(lifetime(513, 390, B0, "B", lambda t: 70.0), 2)
    for mdl in ("A", "B"):
        chk[f"bracket_natural_model{mdl}_F200_yr"] = round(lifetime(513, 513, B0, mdl, lambda t: 200.0), 2)
        chk[f"bracket_natural_model{mdl}_F70_yr"] = round(lifetime(513, 513, B0, mdl, lambda t: 70.0), 2)
    chk["prop_yaml_NRLMSIS_quotes_yr"] = {"natural_F140": 4.7, "natural_F70": 33,
                                          "from_390km_F70": 7.2}
    res["checks"] = chk

    ens = {}
    for name, (ha, hp) in {"natural": (513, 513), "disposal": (513, 390)}.items():
        ens[name] = {}
        for model in ("A", "B"):
            for bm in (0.8, 1.0, 1.2):
                ens[name][f"{model}_B{bm}"] = [
                    round(lifetime(ha, hp, B0 * bm, model,
                                   lambda t, ph=ph: F_cycle(t, ph)), 3) for ph in range(11)]
    res["ensemble_yr"] = ens

    summ = {}
    for name, d in ens.items():
        core = d["A_B1.0"] + d["B_B1.0"]               # ESA minimum: 11 epochs x 2 models
        full = sum(d.values(), [])                     # with B uncertainty
        summ[name] = {
            "core_n": len(core),
            "core_p50_yr": round(pct(core, 50), 2),
            "core_p50_check_manual_yr": round(pct_manual(core, 50), 2),
            "core_p90_yr": round(pct(core, 90), 2),
            "core_min_yr": round(min(core), 2), "core_max_yr": round(max(core), 2),
            "modelA_p50_yr": round(pct(d["A_B1.0"], 50), 2),
            "modelB_p50_yr": round(pct(d["B_B1.0"], 50), 2),
            "full_n": len(full),
            "full_p50_yr": round(pct(full, 50), 2),
            "full_p90_yr": round(pct(full, 90), 2),
            "frac_core_over_5yr": round(sum(x > 5 for x in core) / len(core), 2),
            "frac_full_over_5yr": round(sum(x > 5 for x in full) / len(full), 2),
            "verdict_p50_vs_5yr": "compliant" if pct(core, 50) < 5 else "non-compliant",
        }
    res["summary"] = summ
    show(res["checks"]); show(res["summary"])
    dump(res, HERE / "ch05_lifetime_compliance.out.json")


if __name__ == "__main__":
    main()
