#!/usr/bin/env python3
"""D3 Chapter 11: vacuum, outgassing kinetics and the EOSAT-1 imager molecular
contamination budget.

Model (all parameters stated; assumptions marked):
  * Outgassing source: first-order depletion of a condensable reservoir
      m_c(t) = m_c0 exp(-t / tau_s(T_s)),  tau_s(T) = tau_s(T_ref) exp[(Ea/R)(1/T - 1/T_ref)]
    with tau_s at the ASTM E595 / ECSS-Q-ST-70-02 test temperature (125 C).
  * Transport: a fixed fraction f_w of the condensable molecules released ends on
    the cold FPA window (multiple bounces off warm walls, which re-emit quickly,
    end on the coldest surface in view).
  * Window: deposit mass per area D obeys
      dD/dt = f_w * (-dm_c/dt) / A_w  -  D / tau_r(T_w),
    tau_r(T) = tau_0 exp(E_d / R T)  (Frenkel residence time).
  * Optics: film absorption at 443 nm, T = exp(-alpha_443 * d), d = D / rho_film.
Outputs: residence times, bake-out factors, deposit and transmission loss over the
2-year phase for three plans, decontamination clearing time, analytic checks.

Run: python3 analysis/ch11_contamination.py  (writes analysis/ch11_contamination.out.json)
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
R = 8.314462618
K_B = 1.380649e-23
YEAR_S = 365.25 * 86400.0
C2K = 273.15

# --- assumptions (each recorded in NUMBERS_ch11.md) --------------------------------
EA = 80e3              # J/mol, activation energy of outgassing diffusion  [ASSUMPTION]
TAU_S_125C_H = 8.0     # h, source time constant at 125 C (E595 24 h extracts 95 %)  [ASSUMPTION]
E_D = 100e3            # J/mol, desorption energy of the condensable species  [ASSUMPTION]
TAU_0 = 1e-13          # s, vibrational period in the Frenkel relation  [ASSUMPTION]
M_SRC_G = 100.0        # g of organic material in the imager compartment  [ASSUMPTION]
CVCM = 0.0010          # condensable fraction: the 0.10 % screening limit
F_W = 1.0e-3           # fraction of released condensables that reach the window  [ASSUMPTION]
A_W_CM2 = 6.0          # cm^2, FPA window area  [ASSUMPTION]
RHO_FILM = 1.0         # g/cm^3, film density  [ASSUMPTION]
ALPHA_443 = 1.0e4      # cm^-1, film absorption coefficient at 443 nm  [ASSUMPTION]
T_SRC_C = 12.0         # C, payload node / imager structure (tcs.yaml payload initial_c)
ALLOC_LOSS = 0.01      # proposed X-8: 1 % transmission loss at 443 nm at the window, 2 yr


def tau_s(T_c):
    T, Tr = T_c + C2K, 125.0 + C2K
    return TAU_S_125C_H * 3600.0 * math.exp(EA / R * (1.0 / T - 1.0 / Tr))


def tau_r(T_c, E=E_D):
    return TAU_0 * math.exp(E / (R * (T_c + C2K)))


def thickness_nm(D_g_cm2):
    return D_g_cm2 / RHO_FILM * 1e7


def trans_loss(D_g_cm2):
    return 1.0 - math.exp(-ALPHA_443 * D_g_cm2 / RHO_FILM)


def simulate(m_c0_g, T_w_c, decon_every_days=None, decon_hours=6.0, years=2.0, dt=3600.0, E=E_D):
    """Integrate window deposit; returns (t_days, D_g_cm2) arrays."""
    ts, tr_cold, tr_hot = tau_s(T_SRC_C), tau_r(T_w_c, E), tau_r(50.0, E)
    n = int(years * YEAR_S / dt)
    D, m = 0.0, m_c0_g
    out_t, out_D = [0.0], [0.0]
    for k in range(n):
        t = k * dt
        in_decon = False
        if decon_every_days:
            phase = (t / 86400.0) % decon_every_days
            in_decon = t > 0 and phase < decon_hours / 24.0
        dm = m * (1 - math.exp(-dt / ts))
        m -= dm
        trr = tr_hot if in_decon else tr_cold
        src = 0.0 if in_decon else F_W * dm / A_W_CM2     # during decon the window is not the cold trap
        # exact step for dD/dt = s - D/tau with constant s over dt
        s = src / dt
        if trr > 1e6 * YEAR_S:            # no re-evaporation
            D += src
        else:
            D = s * trr + (D - s * trr) * math.exp(-dt / trr)
        if k % 24 == 0:
            out_t.append(t / 86400.0); out_D.append(D)
    return np.array(out_t), np.array(out_D)


def main():
    tcs = yaml.safe_load(open(CFG / "subsystems" / "tcs.yaml", encoding="utf-8"))
    T_fpa = float(tcs["fpa_cooler_target_c"])
    out = {"run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "inputs": {"Ea_J_mol": EA, "tau_s_125C_h": TAU_S_125C_H, "E_d_J_mol": E_D, "tau0_s": TAU_0,
                      "M_src_g": M_SRC_G, "CVCM": CVCM, "f_w": F_W, "A_w_cm2": A_W_CM2,
                      "rho_film": RHO_FILM, "alpha_443_cm-1": ALPHA_443, "T_src_C": T_SRC_C,
                      "T_window_C": T_fpa, "alloc_loss": ALLOC_LOSS}}

    # 11a kinetics -----------------------------------------------------------
    k = {}
    for Tc in (125.0, 80.0, 60.0, 40.0, 25.0, 12.0):
        k[f"tau_s_{Tc:g}C_h"] = tau_s(Tc) / 3600.0
    k["E595_24h_extracted_fraction"] = 1 - math.exp(-24.0 / TAU_S_125C_H)
    k["fraction_released_2yr_at_12C"] = 1 - math.exp(-2 * YEAR_S / tau_s(T_SRC_C))
    k["bake_60_vs_40_time_ratio"] = tau_s(40.0) / tau_s(60.0)
    k["bake_72h_60C_removed_fraction"] = 1 - math.exp(-72 * 3600 / tau_s(60.0))
    k["bake_72h_40C_removed_fraction"] = 1 - math.exp(-72 * 3600 / tau_s(40.0))
    k["hours_at_60C_to_remove_90pct"] = math.log(10) * tau_s(60.0) / 3600
    k["hours_at_40C_to_remove_90pct"] = math.log(10) * tau_s(40.0) / 3600
    out["11a_kinetics"] = k

    # 11b residence times ------------------------------------------------------
    rr = {}
    for Tc in (-40.0, T_fpa, -5.0, 12.0, 20.0, 50.0):
        rr[f"{Tc:g}C"] = {f"Ed{int(E/1e3)}": tau_r(Tc, E) for E in (60e3, 80e3, 100e3)}
    out["11b_residence_s"] = rr
    out["11b_ratio_tau_r_FPA_over_12C"] = tau_r(T_fpa) / tau_r(12.0)
    out["11b_decon_clear_to_1e-3_h"] = math.log(1e3) * tau_r(50.0) / 3600
    temps = np.linspace(-60, 80, 141)
    np.save(HERE / "data" / "ch11_residence.npy", np.column_stack(
        [temps] + [[tau_r(t, E) for t in temps] for E in (60e3, 80e3, 100e3)]))

    # 11c budget -------------------------------------------------------------
    m_c0 = M_SRC_G * CVCM
    plans = {}
    curves = {}
    for name, m0, decon in (("A_no_bake", m_c0, None),
                            ("B_parts_bake_125C_24h", m_c0 * math.exp(-24.0 / TAU_S_125C_H), None),
                            ("C_no_bake_decon_90d", m_c0, 90.0)):
        t, D = simulate(m0, T_fpa, decon)
        curves[name] = (t, D)
        Dend = D[-1]
        plans[name] = {"m_c0_g": m0, "D_end_ug_cm2": Dend * 1e6, "d_end_nm": thickness_nm(Dend),
                       "loss_443_end": trans_loss(Dend), "D_max_ug_cm2": D.max() * 1e6,
                       "d_max_nm": thickness_nm(D.max()), "loss_443_max": trans_loss(D.max()),
                       "meets_alloc_end": trans_loss(Dend) <= ALLOC_LOSS,
                       "meets_alloc_max": trans_loss(D.max()) <= ALLOC_LOSS}
    out["11c_plans"] = plans
    # sensitivity to desorption energy and window temperature
    sens = {}
    for E in (90e3, 100e3, 105e3, 110e3):
        for Tw in (T_fpa, -20.0):
            for name, m0, decon in (("A", m_c0, None), ("B", m_c0 * math.exp(-24.0 / TAU_S_125C_H), None),
                                    ("C", m_c0, 90.0)):
                t, D = simulate(m0, Tw, decon, E=E)
                sens[f"Ed{int(E/1e3)}_Tw{Tw:g}_{name}"] = {"loss_max": trans_loss(D.max()),
                                                          "d_max_nm": thickness_nm(D.max()),
                                                          "loss_end": trans_loss(D[-1])}
        sens[f"Ed{int(E/1e3)}_tau_r_FPA_s"] = tau_r(T_fpa, E)
        sens[f"Ed{int(E/1e3)}_tau_r_50C_s"] = tau_r(50.0, E)
        sens[f"Ed{int(E/1e3)}_decon_clear_1e-3_h"] = math.log(1e3) * tau_r(50.0, E) / 3600
    out["11c_sensitivity"] = sens
    # desorption energy at which plan A reaches the allocation (bisection)
    lo, hi = 95e3, 115e3
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        t, D = simulate(m_c0, T_fpa, None, E=mid)
        if trans_loss(D.max()) > ALLOC_LOSS:
            hi = mid
        else:
            lo = mid
    out["11c_Ed_threshold_planA_kJ_mol"] = 0.5 * (lo + hi) / 1e3
    tB, DB = simulate(m_c0, T_fpa, 90.0, E=110e3)
    curves["C_Ed110"] = (tB, DB)
    tA, DA = simulate(m_c0, T_fpa, None, E=110e3)
    curves["A_Ed110"] = (tA, DA)
    # limiting-case checks
    rel = 1 - math.exp(-2 * YEAR_S / tau_s(T_SRC_C))
    out["11c_check_no_reevap_closed_form_ug_cm2"] = F_W * m_c0 * rel / A_W_CM2 * 1e6
    tt, DD = simulate(m_c0, -200.0)        # window so cold tau_r -> inf
    out["11c_check_no_reevap_numeric_ug_cm2"] = DD[-1] * 1e6
    out["11c_check_steady_state_limit"] = "D -> s*tau_r when source constant; D -> 0 as source exhausted"
    out["11c_alloc_max_deposit_nm"] = -math.log(1 - ALLOC_LOSS) / ALPHA_443 * 1e7
    out["11c_alloc_max_deposit_ug_cm2"] = -math.log(1 - ALLOC_LOSS) / ALPHA_443 * RHO_FILM * 1e6
    out["11c_loss_per_10nm"] = 1 - math.exp(-ALPHA_443 * 10e-7)
    out["11c_max_source_mass_no_bake_g"] = M_SRC_G * ALLOC_LOSS / plans["A_no_bake"]["loss_443_end"]
    np.save(HERE / "data" / "ch11_deposit.npy", np.column_stack(
        [curves["A_no_bake"][0]] + [thickness_nm(curves[k][1]) for k in curves]))

    # 11d vacuum numbers -------------------------------------------------------
    a10 = json.loads((HERE / "ch10_ao_fluence.out.json").read_text())["10a_profiles"]["F140"]["505.8"]
    n_tot = a10["nO_m3"] / a10["O_number_fraction"]     # NRLMSIS 2.1 total, 505.8 km, F10.7 = 140
    out["11d_n_total_m3"] = n_tot
    sigma = math.pi * (3.0e-10) ** 2
    out["11d_mean_free_path_km"] = 1 / (math.sqrt(2) * n_tot * sigma) / 1e3
    txt = json.dumps(out, indent=2, default=float)
    (HERE / "ch11_contamination.out.json").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
