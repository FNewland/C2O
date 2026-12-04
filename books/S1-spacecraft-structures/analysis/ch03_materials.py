#!/usr/bin/env python3
"""S1 Chapter 3 -- materials: indices, frame-material trade, laminate stiffness (CLT),
outgassing bound and fastener thermal mismatch.

All material properties are TYPICAL room-temperature values [ASSUMPTION], round numbers of the
kind published for each alloy/temper; they are not design allowables. Appendix A replaces them
with values from a controlled source. FR-4 values are those of E-06 (NUMBERS H4.3).
Run: python3 books/S1-spacecraft-structures/analysis/ch03_materials.py
"""
from __future__ import annotations

import math

import numpy as np

from _s1common import load, save

res: dict = {}

# name: rho kg/m3, E GPa, sy MPa, su MPa, CTE 1e-6/K, k W/m/K
MAT = {
    "Al 7075-T7351": (2810, 72.0, 435, 505, 23.4, 155),
    "Al 7075-T6":    (2810, 71.7, 503, 572, 23.4, 130),
    "Al 6061-T6":    (2700, 68.9, 276, 310, 23.6, 167),
    "Al 6082-T6":    (2700, 70.0, 260, 310, 23.4, 170),
    "Al 5052-H32":   (2680, 70.3, 193, 228, 23.8, 138),
    "Ti-6Al-4V":     (4430, 114.0, 880, 950, 8.6, 6.7),
    "A286":          (7940, 201.0, 827, 1103, 16.5, 12.7),
    "SS 304":        (8000, 193.0, 215, 505, 17.3, 16.2),
    "FR-4":          (1850, 20.0, None, 310, 14.0, 0.3),
}
idx = {}
for k, (rho, E, sy, su, a, kk) in MAT.items():
    s = sy if sy is not None else su
    idx[k] = {"E_rho_MJkg": E * 1e9 / rho / 1e6, "s_rho_kNm_kg": s * 1e6 / rho / 1e3,
              "E13_rho": (E * 1e9) ** (1 / 3) / rho, "E12_rho": (E * 1e9) ** 0.5 / rho,
              "alpha_over_k": a / kk}
res["indices"] = idx

# ----------------------------------------------------------------- CLT
def Qbar(E1, E2, G12, n12, th_deg):
    n21 = n12 * E2 / E1
    d = 1 - n12 * n21
    Q11, Q22, Q12, Q66 = E1 / d, E2 / d, n12 * E2 / d, G12
    c, s = math.cos(math.radians(th_deg)), math.sin(math.radians(th_deg))
    Qb = np.zeros((3, 3))
    Qb[0, 0] = Q11 * c**4 + 2 * (Q12 + 2 * Q66) * s**2 * c**2 + Q22 * s**4
    Qb[1, 1] = Q11 * s**4 + 2 * (Q12 + 2 * Q66) * s**2 * c**2 + Q22 * c**4
    Qb[0, 1] = Qb[1, 0] = (Q11 + Q22 - 4 * Q66) * s**2 * c**2 + Q12 * (s**4 + c**4)
    Qb[2, 2] = (Q11 + Q22 - 2 * Q12 - 2 * Q66) * s**2 * c**2 + Q66 * (s**4 + c**4)
    Qb[0, 2] = Qb[2, 0] = (Q11 - Q12 - 2 * Q66) * s * c**3 + (Q12 - Q22 + 2 * Q66) * s**3 * c
    Qb[1, 2] = Qb[2, 1] = (Q11 - Q12 - 2 * Q66) * s**3 * c + (Q12 - Q22 + 2 * Q66) * s * c**3
    return Qb


def abd(plies, t_ply, props):
    h = len(plies) * t_ply
    z = np.linspace(-h / 2, h / 2, len(plies) + 1)
    A = np.zeros((3, 3)); B = np.zeros((3, 3)); D = np.zeros((3, 3))
    for k, th in enumerate(plies):
        Q = Qbar(*props, th)
        A += Q * (z[k + 1] - z[k]); B += Q * (z[k + 1]**2 - z[k]**2) / 2; D += Q * (z[k + 1]**3 - z[k]**3) / 3
    return A, B, D, h


CFRP = (135e9, 10e9, 5e9, 0.30)   # [ASSUMPTION] typical T300-class/epoxy UD ply, Vf ~ 0.6
rho_cfrp = 1600.0
t_ply = 0.2e-3
lam = [0, 90, 0, 90, 90, 0, 90, 0]      # [0/90/0/90]s, 1.6 mm
A, B, D, h = abd(lam, t_ply, CFRP)
# isotropic limiting case: every ply FR-4 (E=20 GPa, nu=0.13) must give D = Eh^3/12(1-nu^2)
Ai, Bi, Di, _ = abd(lam, t_ply, (20e9, 20e9, 20e9 / (2 * 1.13), 0.13))
D_fr4 = 20e9 * 1.6e-3**3 / (12 * (1 - 0.13**2))
# effective in-plane moduli
a_inv = np.linalg.inv(A)
Ex = 1 / (a_inv[0, 0] * h); Ey = 1 / (a_inv[1, 1] * h)
# quasi-isotropic [0/45/-45/90]s with 0.125 mm plies (Problem 2)
qi = [0, 45, -45, 90, 90, -45, 45, 0]
Aq, Bq, Dq, hq = abd(qi, 0.125e-3, CFRP)
aq = np.linalg.inv(Aq)
Ex_qi = 1 / (aq[0, 0] * hq); nu_qi = -aq[0, 1] / aq[0, 0]

# stowed wing panel f11 with CFRP substrate (SSSS orthotropic), same non-substrate mass
geom = load("geometry.yaml"); tcs_wing = 1.07
pa, pb = geom["wings"][0]["panel_size_m"]
m_panel = tcs_wing / 2
m_sub_fr4 = 1850 * 1.6e-3 * pa * pb
m_other = m_panel - m_sub_fr4
m_sub_cfrp = rho_cfrp * h * pa * pb
m_panel_cfrp = m_other + m_sub_cfrp


def f11_ortho(D11, D22, D12, D66, rho_h):
    lamb = math.pi**4 * (D11 / pa**4 + 2 * (D12 + 2 * D66) / (pa**2 * pb**2) + D22 / pb**4)
    return math.sqrt(lamb / rho_h) / (2 * math.pi)


rh_fr4 = m_panel / (pa * pb)
rh_cfrp = m_panel_cfrp / (pa * pb)
f_fr4 = f11_ortho(D_fr4, D_fr4, 0.13 * D_fr4, (1 - 0.13) / 2 * D_fr4, rh_fr4)
f_cfrp = f11_ortho(D[0, 0], D[1, 1], D[0, 1], D[2, 2], rh_cfrp)
# swap orientation: 0-deg fibres along the long side b
f_cfrp_rot = f11_ortho(D[1, 1], D[0, 0], D[0, 1], D[2, 2], rh_cfrp)
res["CLT"] = {
    "D_cfrp_Nm": D.round(3).tolist(), "B_max": float(np.abs(B).max()), "Ex_GPa": Ex / 1e9, "Ey_GPa": Ey / 1e9,
    "D_iso_check_Nm": float(Di[0, 0]), "D_fr4_closed_Nm": D_fr4,
    "Ex_qi_GPa": Ex_qi / 1e9, "nu_qi": nu_qi, "A_qi_MN_m": (Aq / 1e6).round(2).tolist(),
    "D_qi_Nm": Dq.round(4).tolist(),
    "areal_fr4": 1850 * 1.6e-3, "areal_cfrp": rho_cfrp * h,
    "D11_per_areal_fr4": D_fr4 / (1850 * 1.6e-3), "D11_per_areal_cfrp": D[0, 0] / (rho_cfrp * h),
    "m_sub_fr4": m_sub_fr4, "m_other": m_other, "m_panel_cfrp": m_panel_cfrp,
    "f11_fr4_Hz": f_fr4, "f11_cfrp_Hz": f_cfrp, "f11_cfrp_rot_Hz": f_cfrp_rot,
}
# Ex of [+th/-th]s vs theta (figure data)
th = np.arange(0, 91, 5)
exs = []
for t in th:
    Ae, _, _, he = abd([t, -t, -t, t], 0.125e-3, CFRP)
    exs.append(1 / (np.linalg.inv(Ae)[0, 0] * he) / 1e9)
res["Ex_vs_theta"] = {"theta": th.tolist(), "Ex_GPa": exs}

# ----------------------------------------------------------------- WE 3.1 trade
cands = ["Al 7075-T7351", "Al 7075-T6", "Al 6061-T6", "Al 6082-T6"]
# criteria: weight; scores 1-5. Strength from sy/rho (linear map), others assessed
weights = {"specific strength": 0.30, "SCC resistance": 0.25, "machinability": 0.15,
           "cost and availability": 0.15, "specific stiffness": 0.15}
sy_rho = {c: idx[c]["s_rho_kNm_kg"] for c in cands}
lo, hi = min(sy_rho.values()), max(sy_rho.values())
score = {}
assessed = {  # [ASSUMPTION] engineering judgement scores, reasons in Chapter 3
    "Al 7075-T7351": {"SCC resistance": 5, "machinability": 4, "cost and availability": 3},
    "Al 7075-T6":    {"SCC resistance": 1, "machinability": 4, "cost and availability": 4},
    "Al 6061-T6":    {"SCC resistance": 5, "machinability": 4, "cost and availability": 5},
    "Al 6082-T6":    {"SCC resistance": 5, "machinability": 4, "cost and availability": 4},
}
for c in cands:
    s = {"specific strength": 1 + 4 * (sy_rho[c] - lo) / (hi - lo)}
    # E/rho of the four alloys lies within 25.5-25.9 MJ/kg (1.6 %): the criterion does not
    # discriminate, so every candidate scores 3 rather than stretching a 1.6 % spread over 1-5.
    s["specific stiffness"] = 3.0
    s.update(assessed[c])
    score[c] = {"scores": s, "total": sum(weights[k] * s[k] for k in weights)}
res["trade"] = {"weights": weights, "scores": score}
# with SCC as a pass/fail gate rather than a score
res["trade"]["equal_weight_totals"] = {c: sum(score[c]["scores"].values()) / 5 for c in cands}
res["trade"]["note"] = "7075-T6 fails the SCC gate before scoring"

# ----------------------------------------------------------------- WE 3.3 outgassing bound
nonmet = {  # [ASSUMPTION] inventory of non-metallics (kg)
    "FR-4 substrates (wings and body panels)": 1.40, "Polyimide film and tape": 0.05,
    "Staking and potting adhesives": 0.03, "Wire insulation (fluoropolymer)": 0.12,
    "Conformal coating": 0.02, "UHMWPE tie lines": 0.002,
}
M_nm = sum(nonmet.values())
res["outgas"] = {"inventory": nonmet, "M_nonmetal_kg": M_nm,
                 "TML_bound_g": 1000 * M_nm * 0.010, "CVCM_bound_g": 1000 * M_nm * 0.001,
                 "fraction_of_dry_pct": 100 * M_nm / 12.0}

# ----------------------------------------------------------------- WE 3.4 thermal mismatch
a_al, a_a286 = MAT["Al 7075-T7351"][4] * 1e-6, MAT["A286"][4] * 1e-6
E_b, E_c = 201e9, 72e9
d, d_w, d_h, Lg = 3.0e-3, 5.5e-3, 3.2e-3, 6.0e-3   # M3, head bearing dia, hole, grip [ASSUMPTION]
A_s = 5.03e-6                                       # M3 tensile stress area (ISO 898-1)
A_nom = math.pi / 4 * d**2
D_eff = d_w + Lg / 2                                # simplified pressure-cone rule [ASSUMPTION]
A_c = math.pi / 4 * (D_eff**2 - d_h**2)
k_b = E_b * A_nom / Lg
k_c = E_c * A_c / Lg
T_assy = 20.0
mm = {}
for T in (-20.0, 60.0):
    dT = T - T_assy
    strain = (a_a286 - a_al) * dT                    # bolt minus clamp
    dF = -strain * Lg * k_b * k_c / (k_b + k_c)      # bolt shorter relative -> tension up
    mm[str(T)] = {"dT": dT, "mismatch_strain": strain, "dF_N": dF}
T_torque, K_nut = 1.0, 0.2                           # [ASSUMPTION] 1.0 N m, nut factor 0.2 (RP-1228)
F0 = T_torque / (K_nut * d)
res["mismatch"] = {"d_alpha": a_a286 - a_al, "k_b_N_m": k_b, "k_c_N_m": k_c, "A_c_mm2": A_c * 1e6,
                   "cases": mm, "F0_N": F0,
                   "loss_cold_pct": 100 * mm["-20.0"]["dF_N"] / F0,
                   "gain_hot_pct": 100 * mm["60.0"]["dF_N"] / F0,
                   "bolt_stress_F0_MPa": F0 / A_s / 1e6}
res["checks"] = {
    "rigid_clamp_dF_N": abs(a_a286 - a_al) * 40 * E_b * A_nom,
    "fr4_share_of_nonmetal_pct": 100 * nonmet["FR-4 substrates (wings and body panels)"] / M_nm,
    "cfrp_over_fr4_D_per_areal": res["CLT"]["D11_per_areal_cfrp"] / res["CLT"]["D11_per_areal_fr4"],
    "t7351_yield_reduction_vs_t6_pct": 100 * (1 - 435 / 503),
    "rise_needed_cfrp_to_100Hz_pct": 100 * (100 / f_cfrp - 1),
    "panel_index_al7075_over_ss304": idx["Al 7075-T7351"]["E13_rho"] / idx["SS 304"]["E13_rho"],
    "cfrp_density_over_al7075": rho_cfrp / 2810,
    "Ex_theta30_GPa": exs[6],
}
# Problem 5: Ti vs Al over 80 K, fully restrained stress in the Al (and in Ti)
d_a = (MAT["Al 6061-T6"][4] - MAT["Ti-6Al-4V"][4]) * 1e-6
res["P5"] = {"strain": d_a * 80, "stress_al_MPa": d_a * 80 * 68.9e3, "stress_ti_MPa": d_a * 80 * 114e3}

if __name__ == "__main__":
    save("ch03_materials", res)
    for k, v in idx.items():
        print(f"{k:14s} E/rho {v['E_rho_MJkg']:.1f} MJ/kg  s/rho {v['s_rho_kNm_kg']:.1f} kN m/kg  E^1/3/rho {v['E13_rho']:.2f}  E^1/2/rho {v['E12_rho']:.2f} a/k {v['alpha_over_k']:.3f}")
    c = res["CLT"]
    print("CLT D", c["D_cfrp_Nm"], "Bmax", c["B_max"], f"Ex {c['Ex_GPa']:.2f} Ey {c['Ey_GPa']:.2f}; iso check {c['D_iso_check_Nm']:.4f} vs {c['D_fr4_closed_Nm']:.4f}")
    print(f"   QI Ex {c['Ex_qi_GPa']:.2f} GPa nu {c['nu_qi']:.3f}; A {c['A_qi_MN_m']}; D {c['D_qi_Nm']}")
    print(f"   D/areal fr4 {c['D11_per_areal_fr4']:.3f} cfrp {c['D11_per_areal_cfrp']:.3f}; m_sub {c['m_sub_fr4']:.4f} other {c['m_other']:.4f} panel_cfrp {c['m_panel_cfrp']:.4f}; f11 fr4 {c['f11_fr4_Hz']:.2f} cfrp {c['f11_cfrp_Hz']:.2f} rot {c['f11_cfrp_rot_Hz']:.2f}")
    for k, v in res["trade"]["scores"].items():
        print(f"   {k}: {', '.join(f'{kk} {vv:.2f}' for kk, vv in v['scores'].items())} -> {v['total']:.2f}")
    print("equal weights", {k: round(v, 2) for k, v in res["trade"]["equal_weight_totals"].items()})
    print("outgas", {k: v for k, v in res["outgas"].items() if k != "inventory"})
    print("mismatch", res["mismatch"])
    print("P5", res["P5"]); print("checks", res["checks"])
    print("Ex vs theta", [round(x, 1) for x in exs])
