#!/usr/bin/env python3
"""L2 Chapter 10 -- orbital capacity and the space environmental footprint (EOSAT-1).

Computes every number quoted in Chapter 10 and writes ch10_footprint.out.json:

  F1  Area-time product (ATP) with the volume's drag area 0.07 m2 (reproduces NUMBERS H6)
      and with the tumbling collision area 0.214 m2 (X-1), for four end-of-life options:
      natural decay, NOM-014 perigee 390 km, perigee 300 km, and a 2.2 m2 drag sail
      (ARTICA-class, SSTSOA2026) deployed at end of life; mean and solar-minimum activity.
  F2  Expected footprint with the probability of successful disposal (0.90 / 0.92 / 0.99).
  F3  A simplified environmental index I = sum over time of F * A * C(h), with consequence
      C(h) = residual lifetime of fragments released at h (B_f = 10 kg/m2), normalised at
      513 km; relative index against the natural-decay reference; altitude and P_d map.
  F4  Constellation scaling: 100 and 1000 copies of EOSAT-1.

Inputs from 00_baseline_check.py (decay physics), ch09_collision.py (1 cm effective flux,
residence/decay helpers). Only stdlib + numpy/scipy/pyyaml.
Usage: python3 ch10_footprint.py
"""
import importlib.util
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def _imp(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


base = _imp("l2base", "00_baseline_check.py")
ch09 = _imp("ch09", "ch09_collision.py")
MU, RE, YEAR, SOLMIN = base.MU, base.RE, base.YEAR, base.SOLMIN


def r3(x, n=3):
    return float(f"{x:.{n}g}")


H0 = 513e3
B = 77.9
M_DRY = 12.0
CD = 2.2
A_DRAG = 0.07          # m2, volume drag area (NUMBERS N-1)
A_TUMBLE = 0.214       # m2, X-1
T_ACTIVE = 2.0         # yr (prop.yaml)
SAIL_AREA = 2.2        # m2, ARTICA-class (SSTSOA2026: 0.285 kg / 2.2 m2)
SAIL_MASS = 0.285      # kg
B_FRAG = 10.0          # kg/m2 [ASSUMPTION] representative fragment ballistic coefficient
HORIZON = 200.0        # yr, ESA health-index horizon (ESAHealthIndex2025)
F_1CM = 4.15e-4        # m^-2 yr^-1, effective >1 cm flux (Chapter 9, ch09 C4)
PD = (0.90, 0.92, 0.95, 0.99)


def dv_perigee(h1, hp):
    r1, rp = RE + h1, RE + hp
    return math.sqrt(MU / r1) - math.sqrt(MU * (2 / r1 - 2 / (r1 + rp)))


# ------------------------------------------------------------------ F1/F2 area-time
def f1():
    life = {}
    for s_name, sc in (("mean", 1.0), ("solmin", SOLMIN)):
        life[f"natural_{s_name}"] = base.lifetime_circular(H0, B, sc)
        life[f"p390_{s_name}"] = base.lifetime_eccentric(H0, 390e3, B, sc)
        life[f"p300_{s_name}"] = base.lifetime_eccentric(H0, 300e3, B, sc)
        # drag sail deployed at EOL; tumbling sail: mean projected area = half its area
        A_sail_eff = A_TUMBLE + SAIL_AREA / 2
        B_sail = (M_DRY + SAIL_MASS) / (CD * A_sail_eff)
        life[f"sail_{s_name}"] = base.lifetime_circular(H0, B_sail, sc)
    out = {"lifetimes_yr": {k: round(v, 2) for k, v in life.items()},
           "B_sail_kg_m2": round((M_DRY + SAIL_MASS) / (CD * (A_TUMBLE + SAIL_AREA / 2)), 2),
           "dv_p390_m_s": round(dv_perigee(H0, 390e3), 2),
           "dv_p300_m_s": round(dv_perigee(H0, 300e3), 2)}
    atp07, atpT = {}, {}
    for s in ("mean", "solmin"):
        for opt in ("natural", "p390", "p300"):
            L = life[f"{opt}_{s}"]
            atp07[f"{opt}_{s}"] = round(A_DRAG * (T_ACTIVE + L), 3)
            atpT[f"{opt}_{s}"] = round(A_TUMBLE * (T_ACTIVE + L), 3)
        Ls = life[f"sail_{s}"]
        atpT[f"sail_counted_{s}"] = round(A_TUMBLE * T_ACTIVE + (A_TUMBLE + SAIL_AREA / 2) * Ls, 3)
        atpT[f"sail_not_counted_{s}"] = round(A_TUMBLE * (T_ACTIVE + Ls), 3)
    out["ATP_A0p07_m2yr"] = atp07
    out["ATP_A0p214_m2yr"] = atpT
    out["check_H6_natural_mean"] = atp07["natural_mean"]
    out["check_H6_disposal_solmin"] = atp07["p390_solmin"]
    # expected ATP with disposal probability (tumbling area)
    exp = {}
    for pd in PD:
        for s in ("mean", "solmin"):
            exp[f"Pd{pd}_{s}"] = round(pd * atpT[f"p390_{s}"] + (1 - pd) * atpT[f"natural_{s}"], 3)
    out["expected_ATP_A0p214"] = exp
    # post-mission part only
    out["post_mission_ATP_A0p214"] = {k: round(A_TUMBLE * life[k], 3) for k in
                                      ("natural_mean", "natural_solmin", "p390_mean", "p390_solmin")}
    # tumbling-lifetime variant (Problem 1): B_tumble 25.5 after passivation, disposal orbit
    B_t = M_DRY / (CD * A_TUMBLE)
    L_t = base.lifetime_eccentric(H0, 390e3, B_t, SOLMIN)
    out["tumbling_B_kg_m2"] = round(B_t, 1)
    out["tumbling_disposal_solmin_life_yr"] = round(L_t, 2)
    out["tumbling_disposal_solmin_ATP_m2yr"] = round(A_TUMBLE * (T_ACTIVE + L_t), 3)
    # expected collisions with >1 cm objects over the life (flux x ATP)
    out["expected_1cm_impacts"] = {k: r3(F_1CM * v) for k, v in atpT.items()}
    return out, life


# ------------------------------------------------------------------ F3 index
H_GRID = ch09.EDGES[:-1] + 2.5                     # 5 km bin centres (km)


def tau_frag(h_km):
    if h_km < 130:
        return 0.0
    return min(base.lifetime_circular(h_km * 1e3, B_FRAG, 1.0), HORIZON)


TAU = np.array([tau_frag(h) for h in H_GRID])
TAU513 = tau_frag(513.0)
C_H = TAU / TAU513


def index_traj(ha_m, hp_m, Bsc, scale, t_active=T_ACTIVE, h_op=None, n=3000):
    """Index (units m2*yr*[C]) per unit flux: active phase at h_op + decay from (ha, hp)."""
    h_op = (ha_m / 1e3) if h_op is None else h_op
    c_op = float(np.interp(h_op, H_GRID, C_H))
    I = A_TUMBLE * t_active * c_op
    from scipy.integrate import solve_ivp
    ra, rp = RE + ha_m, RE + hp_m
    a0, e0 = (ra + rp) / 2, (ra - rp) / (ra + rp)

    def f(t, y):
        a, e = max(y[0], RE + 50e3), min(max(y[1], 0.0), 0.5)
        da, de = base._avg_rates(a, e, Bsc, scale)
        return [da, de if e > 1e-6 else min(de, 0.0)]

    def hit(t, y):
        return y[0] * (1 - max(y[1], 0.0)) - (RE + base.H_STOP)
    hit.terminal, hit.direction = True, -1
    tmax = (HORIZON - t_active) * YEAR
    sol = solve_ivp(f, (0, tmax), [a0, max(e0, 0.0)], events=hit, rtol=1e-6,
                    atol=[1.0, 1e-9], max_step=5 * 86400.0, dense_output=True)
    tend = sol.t_events[0][0] if sol.t_events[0].size else tmax
    ts = np.linspace(0, tend, n)
    acc = 0.0
    for i in range(n - 1):
        a, e = sol.sol(0.5 * (ts[i] + ts[i + 1]))
        acc += float((ch09.residence(a, max(e, 0.0)) * C_H).sum()) * (ts[i + 1] - ts[i])
    return I + A_TUMBLE * acc / YEAR, tend / YEAR


def f3():
    out = {"tau_frag_513_yr": round(TAU513, 2),
           "tau_frag_390_yr": round(tau_frag(390.0), 2),
           "tau_frag_800_yr": round(tau_frag(800.0), 1)}
    I_nat, _ = index_traj(H0, H0, B, 1.0)
    I_disp, _ = index_traj(H0, 390e3, B, 1.0, h_op=513.0)
    out["I_natural_m2yr"] = round(I_nat, 3)
    out["I_disposal_m2yr"] = round(I_disp, 3)
    out["ratio_disposal_to_natural"] = round(I_disp / I_nat, 3)
    for pd in PD:
        out[f"relative_index_Pd{pd}"] = round(pd * I_disp / I_nat + (1 - pd), 3)
    # check: with C(h)=1 the index reduces to the ATP with A=0.214 (mean)
    global C_H
    keep = C_H.copy(); C_H = np.ones_like(keep)
    out["check_C1_index_natural_mean"] = round(index_traj(H0, H0, B, 1.0)[0], 3)
    C_H = keep
    out["check_C1_limit_equals_ATP_natural_mean"] = round(A_TUMBLE * (T_ACTIVE + base.lifetime_circular(H0, B, 1.0)), 3)
    # expected 1 cm impacts weighted by consequence (flux x index)
    out["flux_x_I_natural"] = r3(F_1CM * I_nat)
    # altitude map (disposal to 390 km perigee) for F3 figure
    hs = list(range(450, 851, 50))
    In, Id, dv = [], [], []
    for h in hs:
        a, _ = index_traj(h * 1e3, h * 1e3, B, 1.0)
        d, _ = index_traj(h * 1e3, 390e3, B, 1.0, h_op=float(h))
        In.append(a); Id.append(d); dv.append(dv_perigee(h * 1e3, 390e3))
    I_ref = 0.92 * I_disp + 0.08 * I_nat
    out["map_altitudes_km"] = hs
    out["map_I_natural"] = [round(x, 3) for x in In]
    out["map_I_disposal"] = [round(x, 3) for x in Id]
    out["map_dv_to_390_m_s"] = [round(x, 1) for x in dv]
    out["map_I_ref_EOSAT1_Pd0p92"] = round(I_ref, 4)
    out["map_ratio_800_vs_513_natural"] = round(In[hs.index(800)] / I_nat, 1)
    out["map_ratio_800_vs_513_Pd0p92"] = round((0.92 * Id[hs.index(800)] + 0.08 * In[hs.index(800)]) / I_ref, 1)
    return out


# ------------------------------------------------------------------ F4 constellation
def f4(f1o, f3o):
    out = {}
    for N in (100, 1000):
        for pd in PD:
            out[f"N{N}_Pd{pd}_expected_derelicts"] = round(N * (1 - pd), 1)
            out[f"N{N}_Pd{pd}_expected_ATP_mean_m2yr"] = round(N * f1o["expected_ATP_A0p214"][f"Pd{pd}_mean"], 1)
            out[f"N{N}_Pd{pd}_relative_index_sum"] = round(N * f3o[f"relative_index_Pd{pd}"], 1)
        out[f"N{N}_expected_1cm_impacts_Pd0p92_mean"] = r3(N * F_1CM * f1o["expected_ATP_A0p214"]["Pd0.92_mean"])
    return out


def main():
    f1o, life = f1()
    f3o = f3()
    res = {"F1_F2": f1o, "F3": f3o, "F4": f4(f1o, f3o)}
    hs = f3o["map_altitudes_km"]; i8 = hs.index(800)
    In8, Id8 = f3o["map_I_natural"][i8], f3o["map_I_disposal"][i8]
    A = f1o["ATP_A0p214_m2yr"]
    res["derived"] = {
        "dv_p300_minus_p390_m_s": round(f1o["dv_p300_m_s"] - f1o["dv_p390_m_s"], 2),
        "active_phase_ATP_m2yr": round(A_TUMBLE * T_ACTIVE, 3),
        "active_share_of_p390_mean_pct": round(100 * A_TUMBLE * T_ACTIVE / A["p390_mean"], 1),
        "sail_mean_area_m2": round(A_TUMBLE + SAIL_AREA / 2, 2),
        "sail_area_ratio_to_bare": round((A_TUMBLE + SAIL_AREA / 2) / A_TUMBLE, 1),
        "relative_index_gain_0p90_to_0p99_pct": round(100 * (1 - f3o["relative_index_Pd0.99"] / f3o["relative_index_Pd0.9"]), 1),
        "index800_Pd0p90_over_Pd0p99": round((0.9 * Id8 + 0.1 * In8) / (0.99 * Id8 + 0.01 * In8), 2),
        "Pd_for_relative_index_0p53": round((1 - 0.53) / (1 - f3o["ratio_disposal_to_natural"]), 3),
        "area_ratio_0p214_over_0p07": round(A_TUMBLE / A_DRAG, 2),
        "solmin_over_mean_natural_ATP": round(A["natural_solmin"] / A["natural_mean"], 2),
        "ATP_ratio_p390_over_natural_mean": round(A["p390_mean"] / A["natural_mean"], 3),
    }
    with open(HERE / "ch10_footprint.out.json", "w", encoding="utf-8") as fh:
        json.dump({"script": "ch10_footprint.py", "results": res}, fh, indent=2)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
