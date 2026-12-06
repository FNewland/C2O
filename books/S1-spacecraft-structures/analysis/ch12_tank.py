#!/usr/bin/env python3
"""S1 Ch. 12 WE 12.1 -- EOSAT-1 propellant tank: MDP, proof/burst, wall sizing, packaging.

Inputs: sim/configs/eosat1/subsystems/prop.yaml (tank volume, BOL pressure, propellant
mass and density), monitoring/s12_definitions.yaml (0x0B01 alarm band), ECSS-E-ST-32-02C
Rev.2 Table 4-1 (unmanned): metallic PV proof 1.25, burst 1.5; lines/fittings < 38 mm
proof 1.5, burst 4.0; other pressure components 1.5 / 2.5.  PV definition (3.2.36):
stored energy >= 19 310 J or pressure >= 0.69 MPa.
Assumptions are marked ASSUMPTION and repeated in NUMBERS_ch12.md.
Writes analysis/out/ch12_tank.json.  stdlib + numpy + scipy + PyYAML.
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
import yaml
from scipy.sparse import diags, identity, kron
from scipy.sparse.linalg import spsolve

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
OUT = HERE / "out"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def clamped_plate_edge_moment_coeff(n: int) -> tuple[float, float]:
    """FD solution of D del^4 w = p on a clamped unit square (a = 1, D = 1, p = 1).

    Clamped edges: w = 0 and dw/dn = 0, imposed with mirror ghost nodes (w_ghost = w_1).
    Returns (beta_edge, alpha_w): M_edge,max = beta * p a^2 at mid-edge and
    w_max = alpha * p a^4 / D.
    """
    h = 1.0 / (n + 1)
    # 1D second-difference with clamped ghost: d2 at node 1 = (w2 - 2 w1 + w0)/h^2, w0 = 0;
    # the biharmonic needs the 4th difference: use D4 = L^T L style with ghost reflection.
    main = np.full(n, 6.0); main[0] = main[-1] = 7.0     # ghost w_-1 = w_1 adds +1 on the diagonal
    D4 = diags([np.ones(n - 2), -4 * np.ones(n - 1), main, -4 * np.ones(n - 1), np.ones(n - 2)],
               [-2, -1, 0, 1, 2], shape=(n, n)) / h**4
    L = diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(n, n)) / h**2
    I = identity(n)
    A = kron(I, D4) + kron(D4, I) + 2 * kron(L, L)
    w = spsolve(A.tocsc(), np.ones(n * n)).reshape(n, n)
    j = n // 2                                   # mid-edge row (n odd -> exact centre)
    w1 = w[0, j]                                 # first interior node next to edge y = 0
    m_edge = 2.0 * w1 / h**2                     # M = -D w'' at the edge, ghost = w1, w0 = 0
    return m_edge, w[j, j]


def main():
    prop = load("subsystems/prop.yaml")
    s12 = load("monitoring/s12_definitions.yaml")
    # The iodine baseline (2026-12-04) has no pressurised tank. This worked example designs the FORMER
    # module's 560 cm3 blowdown tank, with its values held as constants (prop.yaml at commit 300f32c).
    FORMER = {"tank_volume_cm3": 560.0, "tank_pressure_bol_bar": 22.0, "propellant_mass_kg": 0.400,
              "propellant_density_kg_m3": 1240.0}
    V_tank = FORMER["tank_volume_cm3"] * 1e-6
    p_bol = FORMER["tank_pressure_bol_bar"] * 1e5
    m_p = FORMER["propellant_mass_kg"]
    rho_p = FORMER["propellant_density_kg_m3"]
    V_liq = m_p / rho_p
    V_ull = V_tank - V_liq
    alarm_hi = 26.0   # former S12 high limit on 0x0B01 tank pressure (retired with the module) [held]

    # ---- MDP: blowdown, no regulator -> highest pressure is the loaded tank at its hottest
    T_load = 293.15                                 # ASSUMPTION: loaded and pressurised at 20 C
    T_max = 323.15                                  # ASSUMPTION: 50 C maximum non-operating (S2 to confirm)
    beta_liq = 0.5e-3                               # ASSUMPTION: 0.5e-3 /K volumetric expansion of the blend
    V_liq_hot = V_liq * (1 + beta_liq * (T_max - T_load))
    V_ull_hot = V_tank - V_liq_hot
    p_hot = p_bol * (T_max / T_load) * V_ull / V_ull_hot
    p_hot_gas_only = p_bol * T_max / T_load
    MDP = max(alarm_hi * 1e5, p_hot)                # adopt the larger: ops alarm band 26 bar
    PV_proof, PV_burst = 1.25, 1.5                  # ECSS-E-ST-32-02C Rev.2 Table 4-1, metallic PV
    L_proof, L_burst = 1.5, 4.0                     # lines and fittings < 38 mm
    C_proof, C_burst = 1.5, 2.5                     # other metallic pressure components
    p_proof, p_burst = PV_proof * MDP, PV_burst * MDP

    # ---- stored energy of the ullage gas (isentropic expansion to 1 atm), N2 gamma 1.4
    g = 1.4; pa = 1.01325e5                         # ASSUMPTION: nitrogen pressurant
    E_gas = p_bol * V_ull / (g - 1) * (1 - (pa / p_bol) ** ((g - 1) / g))
    E_gas_mdp = MDP * V_ull_hot / (g - 1) * (1 - (pa / MDP) ** ((g - 1) / g))

    # ---- Ti-6Al-4V (typical, App. A), wall sizing
    su, sy, rho_ti = 950e6, 880e6, 4430.0           # typical Ti-6Al-4V as Ch. 3 (ch03_materials.py), not allowables
    t_min_gauge = 0.8e-3                            # ASSUMPTION: minimum machined/spun wall for handling
    # (a) sphere of the tank volume
    r_s = (3 * V_tank / (4 * math.pi)) ** (1 / 3)
    t_s_burst = p_burst * r_s / (2 * su)
    # (b) cylinder with hemispherical heads, diameter 80 mm
    r_c = 0.040
    L_cyl = (V_tank - 4 / 3 * math.pi * r_c**3) / (math.pi * r_c**2)
    L_tot = L_cyl + 2 * r_c
    t_c_burst = p_burst * r_c / su                  # hoop governs
    t_c = max(t_c_burst, t_min_gauge)
    s_hoop_proof = p_proof * r_c / t_c
    s_hoop_burst = p_burst * r_c / t_c
    MoS_burst = su / s_hoop_burst - 1
    MoS_proof_y = sy / s_hoop_proof - 1
    A_c = 2 * math.pi * r_c * L_cyl + 4 * math.pi * r_c**2
    m_c = A_c * t_c * rho_ti
    # (c) packaging: 1U module envelope available to the tank
    env = (0.090, 0.090, 0.080)                     # ASSUMPTION: X, Y, Z clear envelope inside the 1U module
    V_env = env[0] * env[1] * env[2]
    fill = V_tank / V_env
    d_sphere_max = min(env)
    V_sphere_max = math.pi / 6 * d_sphere_max**3
    # cylinder with hemispherical heads lying along X or Y with diameter = 80 mm (Z limit)
    r_fit = env[2] / 2
    V_cyl_fit = math.pi * r_fit**2 * (env[0] - 2 * r_fit) + 4 / 3 * math.pi * r_fit**3
    # (d) conformal (box) tank with flat clamped walls -- FD clamped plate
    betas = {}
    for n in (21, 41, 81):
        betas[n] = clamped_plate_edge_moment_coeff(n)
    b21, b41, b81 = (betas[k][0] for k in (21, 41, 81))
    beta_rich = (4 * b81 - b41) / 3
    a_wall = env[0]                                 # largest flat span 90 mm
    t_flat = math.sqrt(6 * beta_rich * p_burst * a_wall**2 / su)
    A_box = 2 * (env[0] * env[1] + env[0] * env[2] + env[1] * env[2])
    m_box = A_box * t_flat * rho_ti
    # limiting case: clamped strip, M_edge = p a^2 / 12
    strip = 1 / 12

    res = {
        "inputs": {"V_tank_cm3": V_tank * 1e6, "p_bol_bar": p_bol / 1e5, "m_p_kg": m_p, "rho_p": rho_p,
                   "alarm_high_bar": alarm_hi, "T_load_K": T_load, "T_max_K": T_max, "beta_liq_perK": beta_liq},
        "V_liq_cm3": V_liq * 1e6, "V_ull_cm3": V_ull * 1e6, "V_ull_hot_cm3": V_ull_hot * 1e6,
        "p_hot_bar": p_hot / 1e5, "p_hot_gas_only_bar": p_hot_gas_only / 1e5, "MDP_bar": MDP / 1e5,
        "proof_bar": p_proof / 1e5, "burst_bar": p_burst / 1e5,
        "line_proof_bar": L_proof * MDP / 1e5, "line_burst_bar": L_burst * MDP / 1e5,
        "comp_proof_bar": C_proof * MDP / 1e5, "comp_burst_bar": C_burst * MDP / 1e5,
        "E_gas_bol_J": E_gas, "E_gas_mdp_J": E_gas_mdp, "PV_energy_threshold_J": 19310, "PV_p_threshold_MPa": 0.69,
        "sphere_r_mm": r_s * 1e3, "sphere_d_mm": 2 * r_s * 1e3, "sphere_t_burst_mm": t_s_burst * 1e3,
        "cyl_r_mm": r_c * 1e3, "cyl_Lcyl_mm": L_cyl * 1e3, "cyl_Ltot_mm": L_tot * 1e3,
        "cyl_t_burst_mm": t_c_burst * 1e3, "cyl_t_mm": t_c * 1e3, "cyl_hoop_proof_MPa": s_hoop_proof / 1e6,
        "cyl_hoop_burst_MPa": s_hoop_burst / 1e6, "cyl_MoS_burst": MoS_burst, "cyl_MoS_proof_yield": MoS_proof_y,
        "cyl_mass_kg": m_c, "env_mm": [e * 1e3 for e in env], "V_env_cm3": V_env * 1e6, "fill_fraction": fill,
        "V_sphere_max_cm3": V_sphere_max * 1e6, "V_cyl_fit_cm3": V_cyl_fit * 1e6,
        "beta_edge_fd": {"21": b21, "41": b41, "81": b81, "richardson": beta_rich},
        "alpha_w_fd_81": betas[81][1], "beta_strip_limit": strip,
        "flat_wall_t_mm": t_flat * 1e3, "flat_box_mass_kg": m_box, "flat_over_cyl_t_ratio": t_flat / t_c_burst,
    }
    return res


if __name__ == "__main__":
    r = main()
    OUT.mkdir(exist_ok=True)
    (OUT / "ch12_tank.json").write_text(json.dumps(r, indent=2))
    for k, v in r.items():
        print(k, v if not isinstance(v, float) else round(v, 4))
