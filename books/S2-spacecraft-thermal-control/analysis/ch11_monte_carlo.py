#!/usr/bin/env python3
"""S2 Chapter 11, WE11.3: sensitivity (tornado), deterministic stack and Monte Carlo.

Cases: HOT-OP (outputs: OBC maximum, imager maximum) and SURV-ON (outputs: OBC
minimum, imager minimum, battery heater duty), as defined in ch11_cases.py.

Uncertain parameters [ASSUMPTION: ranges chosen for a pre-correlation model, stated
in the chapter]:
  G_own   conductors touching the output's unit        x U(0.8, 1.2) each
  G_rest  every other conductor                        x U(0.8, 1.2) each
  R_int   internal radiative couplings (eps A)_eff     x U(0.8, 1.2) each
  alpha   area-weighted solar absorptance per node     + U(-0.02, +0.02)
  eps     area-weighted IR emittance per node          + U(-0.02, +0.02)
  albedo  case value                                   + U(-0.03, +0.03)
  OLR     case value                                   + U(-12, +12) W/m2
  P_int   every internal load                          x U(0.9, 1.1) (common factor)
Tornado: one group at a time at each end of its range (all members together).
Deterministic stack: every group at the end that is adverse for that output.
Monte Carlo: N = 2000 independent draws per case; 95th/5th percentile and the
binomial 95 % confidence interval on the percentile.

Run: python3 ch11_monte_carlo.py [N]   (writes ch11_monte_carlo.json)
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np

import ch09_harness as h
from ch11_cases import EOL_SHIFT

NPH = 120
ORB = 12
LG0, LR0 = h.LG.copy(), h.LR.copy()
COND = list(h.NET.conductors)
RADS = list(h.NET.radiators)
SURF_NODES = sorted({s.node for s in h.NET.surfaces})
BASE_EPS = {}
for s in h.NET.surfaces:
    BASE_EPS.setdefault(s.node, s.epsilon)


def build_L(gscale: np.ndarray, rscale: np.ndarray):
    LG = np.zeros_like(LG0); LR = np.zeros_like(LR0)
    for (i, j, g), f in zip(COND, gscale):
        g = g * f
        LG[i, i] -= g; LG[j, j] -= g; LG[i, j] += g; LG[j, i] += g
    for (i, j, ea), f in zip(RADS, rscale):
        ea = ea * f
        LR[i, i] -= ea; LR[j, j] -= ea; LR[i, j] += ea; LR[j, i] += ea
    return LG, LR


CASES = {
    "HOT-OP": dict(name="hot", beta=-31.2, extraction="physical", base_alpha=EOL_SHIFT,
                   env=dict(h.ENV["hot"]), outputs=(("obc", "max"), ("payload", "max"))),
    "SURV-ON": dict(name="cold_htr", beta=-20.8, extraction="sim", base_alpha={},
                    env=dict(h.ENV["cold"]), outputs=(("obc", "min"), ("payload", "min"), ("battery", "duty"))),
}


def evaluate(cdef: dict, p: dict) -> dict:
    LG, LR = build_L(p["g"], p["r"])
    h.LG, h.LR = LG, LR
    try:
        env = dict(cdef["env"])
        env["albedo"] += p["d_alb"]
        env["earth_ir_w_m2"] += p["d_olr"]
        ash = {n: cdef["base_alpha"].get(n, 0.0) + p["d_alpha"].get(n, 0.0) for n in SURF_NODES}
        eov = {n: BASE_EPS[n] + p["d_eps"].get(n, 0.0) for n in SURF_NODES}
        r = h.run_case(cdef["name"], beta=cdef["beta"], extraction=cdef["extraction"], env_override=env,
                       alpha_shift=ash, eps_override=eov, n_phase=NPH, orbits=ORB, load_scale=p["load"])
    finally:
        h.LG, h.LR = LG0, LR0
    res = {}
    for unit, stat in cdef["outputs"]:
        res[f"{unit}_{stat}"] = r["duty"]["battery"] if stat == "duty" else r[stat][unit]
    return res


def nominal_p() -> dict:
    return {"g": np.ones(len(COND)), "r": np.ones(len(RADS)), "d_alpha": {}, "d_eps": {},
            "d_alb": 0.0, "d_olr": 0.0, "load": 1.0}


def touching(unit: str) -> np.ndarray:
    i = h.IDX[unit]
    return np.array([(a == i or b == i) for a, b, _ in COND])


def group_p(group: str, sign: int, unit: str) -> dict:
    p = nominal_p()
    own = touching(unit)
    if group == "G_own":
        p["g"] = np.where(own, 1 + 0.2 * sign, 1.0)
    elif group == "G_rest":
        p["g"] = np.where(own, 1.0, 1 + 0.2 * sign)
    elif group == "R_int":
        p["r"] = np.full(len(RADS), 1 + 0.2 * sign)
    elif group == "alpha":
        p["d_alpha"] = {n: 0.02 * sign for n in SURF_NODES}
    elif group == "eps":
        p["d_eps"] = {n: 0.02 * sign for n in SURF_NODES}
    elif group == "albedo":
        p["d_alb"] = 0.03 * sign
    elif group == "OLR":
        p["d_olr"] = 12.0 * sign
    elif group == "P_int":
        p["load"] = 1 + 0.1 * sign
    return p


GROUPS = ("G_own", "G_rest", "R_int", "alpha", "eps", "albedo", "OLR", "P_int")


def random_p(rng) -> dict:
    return {"g": rng.uniform(0.8, 1.2, len(COND)), "r": rng.uniform(0.8, 1.2, len(RADS)),
            "d_alpha": {n: rng.uniform(-0.02, 0.02) for n in SURF_NODES},
            "d_eps": {n: rng.uniform(-0.02, 0.02) for n in SURF_NODES},
            "d_alb": rng.uniform(-0.03, 0.03), "d_olr": rng.uniform(-12, 12), "load": rng.uniform(0.9, 1.1)}


def main() -> None:
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    rng = np.random.default_rng(20261201)
    out = {"N": N, "n_phase": NPH, "orbits": ORB}
    t0 = time.time()
    for cname, cdef in CASES.items():
        base = evaluate(cdef, nominal_p())
        # resolution check: the 360-point orbit of ch11_cases.json
        ref = json.loads((h.HERE / "ch11_cases.json").read_text())[cname]
        res_check = {}
        for unit, stat in cdef["outputs"]:
            if stat != "duty":
                res_check[f"{unit}_{stat}"] = base[f"{unit}_{stat}"] - ref[unit][stat]
        tornado = {}
        for key in base:
            unit = key.rsplit("_", 1)[0]
            tornado[key] = {}
            for g in GROUPS:
                lo = evaluate(cdef, group_p(g, -1, unit))[key]
                hi = evaluate(cdef, group_p(g, +1, unit))[key]
                tornado[key][g] = {"minus": lo - base[key], "plus": hi - base[key]}
        # deterministic stack: adverse end of every group (hot outputs: max; cold: min; duty: max)
        stack = {}
        for key in base:
            unit, stat = key.rsplit("_", 1)
            want_high = stat in ("max", "duty")
            p = nominal_p()
            for g in GROUPS:
                d = tornado[key][g]
                sgn = (+1 if d["plus"] > d["minus"] else -1) if want_high else (+1 if d["plus"] < d["minus"] else -1)
                q = group_p(g, sgn, unit)
                for k2 in ("d_alb", "d_olr"):
                    if q[k2] != 0.0:
                        p[k2] = q[k2]
                if q["load"] != 1.0:
                    p["load"] = q["load"]
                if q["d_alpha"]:
                    p["d_alpha"] = q["d_alpha"]
                if q["d_eps"]:
                    p["d_eps"] = q["d_eps"]
                if g == "R_int":
                    p["r"] = q["r"]
                if g == "G_own":
                    own = touching(unit)
                    p["g"] = np.where(own, q["g"], p["g"])
                if g == "G_rest":
                    own = touching(unit)
                    p["g"] = np.where(own, p["g"], q["g"])
            stack[key] = evaluate(cdef, p)[key]
        # Monte Carlo
        samples = {k: [] for k in base}
        for _ in range(N):
            r = evaluate(cdef, random_p(rng))
            for k, v in r.items():
                samples[k].append(v)
        mc = {}
        for k, v in samples.items():
            v = np.sort(np.array(v))
            unit, stat = k.rsplit("_", 1)
            q = 0.95 if stat in ("max", "duty") else 0.05
            # binomial CI on the order statistic for the q-quantile
            from scipy.stats import binom
            lo_i = int(binom.ppf(0.025, N, q)); hi_i = int(binom.ppf(0.975, N, q))
            mc[k] = {"mean": float(v.mean()), "std": float(v.std(ddof=1)), "p": q,
                     "percentile": float(np.quantile(v, q)),
                     "ci95": [float(v[max(0, lo_i - 1)]), float(v[min(N - 1, hi_i - 1)])],
                     "min": float(v[0]), "max": float(v[-1]),
                     "hist": np.histogram(v, bins=30)[0].tolist(),
                     "edges": np.histogram(v, bins=30)[1].tolist(),
                     "rss_tornado_K": float(np.sqrt(sum(((d["plus"] - d["minus"]) / 2) ** 2 / 3.0
                                                        for d in tornado[k].values())))}
        out[cname] = {"base": base, "resolution_check_vs_360pt": res_check, "tornado": tornado,
                      "stack": stack, "mc": mc}
        print(cname, "base", {k: round(v, 3) for k, v in base.items()}, "stack", {k: round(v, 3) for k, v in stack.items()})
        for k, m in mc.items():
            print(f"   {k}: mean {m['mean']:.3f} sd {m['std']:.3f} P{int(m['p']*100)} {m['percentile']:.3f} "
                  f"CI {m['ci95'][0]:.3f}..{m['ci95'][1]:.3f}  rss-tornado sd {m['rss_tornado_K']:.3f}")
    out["runtime_s"] = time.time() - t0
    (h.HERE / "ch11_monte_carlo.json").write_text(json.dumps(out, indent=1, default=float))
    print("runtime", round(out["runtime_s"], 1), "s")


if __name__ == "__main__":
    main()
