#!/usr/bin/env python3
"""S2 Chapter 8: radiators, heat transport and the EOSAT-1 imager island.

  Fig 8.1  Net rejection per m^2 vs temperature for a Z-93 radiator facing nadir,
           facing the never-sunlit +Y side and facing zenith (orbit averages,
           nominal environment, beta -31.2 deg, nadir attitude).
  WE8.1  Imager island steady state (payload + panel_mz, structure prescribed from
         the simulator case), orbit-average loads from ch06_network; FPA cooler floor
         from the simulator's lift law (tcs_basic._fpa_achievable_lift_k, re-derived):
           lift = (sqrt(b^2 + 4 UA eta P T_h) - b) / (2 UA),  b = q_load + eta P.
         Check: the full transient network of ch06 (hot and nominal) and the engine.
  WE8.2  Survival of the unpowered imager in the cold-season load shed (tumbling,
         cold environment): full network (ch06_network, as ch07) and the island model;
         options: survival heater, standby power, isolation, against TriScape100 -25 C.
  WE8.3  Bus heat rejection: single body node with the cooler running (38.5 W case)
         and the largest internal power that keeps the body at +30 C in the hot case.
  Finding  The FPA controlled node exchanges only C dT/dt with the payload: in steady
         state the lifted heat UA (T_sink - T_fpa) + q_load is neither removed from the
         imager nor rejected (with the input power) at the frame.  Consequence computed.
  Heat pipe  Capillary limit of an axially grooved ammonia pipe in orbit and against
         adverse elevation on the ground (properties [ASSUMPTION: rounded handbook values
         at 20 C, to be replaced from a property database before design use]).
  Problems 8.1-8.7.

Run: python3 ch08_imager_radiator.py -> ch08_imager_radiator.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import fsolve

from ch05_conductance import k_poly, k_cu
from ch06_network import Model, ENV, HEATERS, SIGMA, K0, TCS, EPS, NET, SUMMARY, stats, loads, plate_vf, H_KM, RE_SIM

HERE = Path(__file__).resolve().parent
UA = TCS["zones"][0]["capacitance_j_per_c"] / TCS["zones"][0]["time_constant_s"]
ETA_P = TCS["fpa_cooler_carnot_fraction"] * TCS["fpa_cooler_power_w"]
G_PM = 1.5
G_PS = 0.02
G_MS = 0.04
R_MS = 0.003


def lift(sink_c: float, q_load: float) -> float:
    th = sink_c + K0
    b = q_load + ETA_P
    L = (math.sqrt(b * b + 4 * UA * ETA_P * th) - b) / (2 * UA)
    return min(L, TCS["fpa_cooler_max_lift_k"])


def island(T_s_c: float, P_pl: float, Q_mz: float, eps_A: float, g_ps: float = G_PS, g_ms: float = G_MS,
           extra_A_rad: float = 0.0, extra_eps: float = 0.92, extra_q_per_m2: float = 0.0,
           ua_fpa: float = 0.0, t_fpa_c: float = -15.0) -> tuple[float, float]:
    """Orbit-average steady state of payload and panel_mz with the structure at T_s."""
    Ts = T_s_c + K0

    def f(x):
        Tp, Tm = x
        r1 = P_pl - ua_fpa * (Tp - (t_fpa_c + K0)) + g_ps * (Ts - Tp) + G_PM * (Tm - Tp)
        r2 = (Q_mz + extra_q_per_m2 * extra_A_rad - (eps_A + extra_eps * extra_A_rad) * SIGMA * Tm ** 4
              + G_PM * (Tp - Tm) + g_ms * (Ts - Tm) + R_MS * SIGMA * (Ts ** 4 - Tm ** 4))
        return [r1, r2]
    # xtol 1e-10: at 1e-12 fsolve reports "not making good progress" once the residual is at
    # round-off; the residual is checked explicitly instead (review 2026-12-03).
    Tp, Tm = fsolve(f, [Ts, Ts], xtol=1e-10)
    res = max(abs(v) for v in f([Tp, Tm]))
    if res > 1e-6:
        raise RuntimeError(f"island steady state not converged: residual {res:.2e} W")
    return Tp - K0, Tm - K0


def main() -> dict:
    out = {"UA_W_per_K": UA, "eta_P_W": ETA_P}
    m = Model()
    summ = json.loads(SUMMARY.read_text(encoding="utf-8"))
    i_mz = m.idx["panel_mz"]
    s_mz = next(s for s in m.surfaces if s["node"] == "panel_mz")
    epsA_mz = s_mz["eps"] * s_mz["A"]
    out["mz"] = {"alpha": s_mz["alpha"], "eps": s_mz["eps"], "A_m2": s_mz["A"], "epsA_m2": epsA_mz}

    # ── Fig 8.1: rejection per m2 ───────────────────────────────────────
    inp = m.orbit_inputs(-31.2, ENV["nominal"])
    a_z, e_z = 0.17, 0.92
    H = inp["H"]
    F_n, F_s = plate_vf(1.0, H), plate_vf(0.0, H)
    alb_avg = float(inp["albedo_cos"].mean())
    S, alb, olr = 1361.0, 0.30, 237.0
    b = math.radians(-31.2)
    q_back = {"nadir": a_z * S * alb * F_n * alb_avg + e_z * olr * F_n,
              "plus_y_antisun": a_z * S * alb * F_s * alb_avg + e_z * olr * F_s,
              "zenith": a_z * S * math.cos(b) / math.pi}
    Tg = np.linspace(-40, 60, 101)
    out["fig81"] = {"T_C": Tg.tolist(), "q_back_W_m2": q_back, "albedo_cos_avg": alb_avg,
                    "net": {k: (e_z * SIGMA * (Tg + K0) ** 4 - v).tolist() for k, v in q_back.items()}}
    out["fig81"]["net_at_20C"] = {k: e_z * SIGMA * 293.15 ** 4 - v for k, v in q_back.items()}
    out["fig81"]["gross_at_20C"] = e_z * SIGMA * 293.15 ** 4
    out["fig81"]["T_zero_net_nadir_C"] = (q_back["nadir"] / (e_z * SIGMA)) ** 0.25 - K0
    out["fig81"]["area_ratio_nadir_to_plus_y"] = out["fig81"]["net_at_20C"]["plus_y_antisun"] / out["fig81"]["net_at_20C"]["nadir"]

    # ── WE8.1 island, three cases ───────────────────────────────────────
    we81 = {}
    cases = {"nominal_cooler": ("nominal", "nominal", EPS["payload_standby_power_w"], 0.0),
             "nominal_nocooler": ("nominal_nocooler", "nominal", EPS["payload_standby_power_w"], 0.0),
             "hot_imaging": ("hot", "hot", EPS["payload_power_w"], TCS["fpa_imaging_load_w"])}
    for tag, (eng_case, envn, P_pl, q_load) in cases.items():
        inpc = m.orbit_inputs(-30.44, ENV[envn])
        Q_mz = float(inpc["q_abs"][:, i_mz].mean())
        Ts = summ[eng_case]["structure"]["mean"]
        Tp, Tm = island(Ts, P_pl, Q_mz, epsA_mz)
        L = lift(Tp, q_load)
        floor = Tp - L
        we81[tag] = {"T_structure_engine_C": Ts, "P_payload_W": P_pl, "Q_abs_mz_W": Q_mz,
                     "T_payload_C": Tp, "T_mz_C": Tm,
                     "engine_payload_C": summ[eng_case]["payload"]["mean"],
                     "engine_mz_C": summ[eng_case]["panel_mz"]["mean"],
                     "q_load_W": q_load, "lift_K": L, "fpa_floor_C": floor,
                     "margin_to_minus15_K": -15.0 - floor,
                     "lift_engine_sink_K": lift(summ[eng_case]["payload"]["mean"], q_load),
                     "floor_engine_sink_C": summ[eng_case]["payload"]["mean"] - lift(summ[eng_case]["payload"]["mean"], q_load)}
    # check against tcs.yaml quoted lift values
    out["lift_checks"] = {"sink12_idle": lift(12.0, 0.0), "sink12_imaging": lift(12.0, 2.0), "sink20_idle": lift(20.0, 0.0),
                          "tcs_yaml_quoted": [32.35, 31.24, 32.83]}
    out["WE8_1"] = we81
    # sensitivity: payload temperature per W on the island and per K of structure
    base = we81["hot_imaging"]
    inph = m.orbit_inputs(-30.44, ENV["hot"])
    Qh = float(inph["q_abs"][:, i_mz].mean())
    Tp1, _ = island(base["T_structure_engine_C"], base["P_payload_W"] + 1.0, Qh, epsA_mz)
    Tp2, _ = island(base["T_structure_engine_C"] + 1.0, base["P_payload_W"], Qh, epsA_mz)
    out["island_sensitivity"] = {"G_rad_mz_lin_hot_W_per_K": 4 * SIGMA * epsA_mz * (base["T_mz_C"] + K0) ** 3,"dTp_dP_K_per_W": Tp1 - base["T_payload_C"], "dTp_dTs": Tp2 - base["T_payload_C"]}

    # ── WE8.2 survival in the cold-season load shed ─────────────────────
    P_shed = {"obc": 3.0, "structure": 3.0, "ttc": 1.5}
    inpc = m.orbit_inputs(-30.44, ENV["cold"], attitude="tumble")
    rN = m.periodic(inpc, P_shed, {})
    stN = stats(rN["T"], m.names)
    Q_mz_c = float(inpc["q_abs"][:, i_mz].mean())
    Ts_c = stN["structure"]["mean"]
    Tp_c, Tm_c = island(Ts_c, 0.0, Q_mz_c, epsA_mz)
    survival = -25.0
    unc = 10.0
    # heater on the payload to hold survival + uncertainty (orbit-average, island model)
    target = survival + unc
    from scipy.optimize import brentq
    P_heat = brentq(lambda P: island(Ts_c, P, Q_mz_c, epsA_mz)[0] - target, 0, 20)
    P_heat_bare = brentq(lambda P: island(Ts_c, P, Q_mz_c, epsA_mz)[0] - survival, 0, 20)
    Tp_stby, _ = island(Ts_c, EPS["payload_standby_power_w"], Q_mz_c, epsA_mz)
    g_needed = brentq(lambda g: island(Ts_c, 0.0, Q_mz_c, epsA_mz, g_ps=g)[0] - target, 0.02, 50)
    # full network with a 2.4 W payload (standby kept on in load shed) as the second route
    P_stb = dict(P_shed); P_stb["payload"] = EPS["payload_standby_power_w"]
    rS = m.periodic(inpc, P_stb, {})
    stS = stats(rS["T"], m.names)
    # hot imaging consequence of the isolation change that would fix survival
    Tp_hot_g, _ = island(base["T_structure_engine_C"], base["P_payload_W"], Qh, epsA_mz, g_ps=g_needed)
    out["WE8_2"] = {"network_payload_C": stN["payload"], "network_mz_C": stN["panel_mz"],
                    "network_structure_C": stN["structure"], "engine_cold_payload_C": summ["cold"]["payload"],
                    "engine_cold_structure_C": summ["cold"]["structure"]["mean"],
                    "island_payload_C": Tp_c, "island_mz_C": Tm_c, "Q_abs_mz_tumble_W": Q_mz_c,
                    "survival_C": survival, "uncertainty_K": unc,
                    "margin_engine_K": summ["cold"]["payload"]["mean"] - survival,
                    "margin_engine_min_K": summ["cold"]["payload"]["min"] - survival,
                    "margin_network_min_K": stN["payload"]["min"] - survival,
                    "heater_for_survival_plus_unc_W": P_heat, "heater_for_survival_W": P_heat_bare,
                    "standby_payload_island_C": Tp_stby, "standby_network_payload_C": stS["payload"],
                    "standby_network_structure_C": stS["structure"]["mean"],
                    "g_ps_needed_W_per_K": g_needed, "hot_imaging_payload_with_g_needed_C": Tp_hot_g,
                    "hot_imaging_payload_base_C": base["T_payload_C"],
                    "fpa_floor_hot_with_g_needed_C": Tp_hot_g - lift(Tp_hot_g, 2.0)}

    # ── WE8.3 bus rejection ─────────────────────────────────────────────
    body = [s for s in m.surfaces if s["wing"] is None]
    epsA_body = sum(s["eps"] * s["A"] for s in body)
    idx_body = [i for i, nm in enumerate(m.names) if not nm.startswith("wing")]
    q_nom = float(m.orbit_inputs(-30.44, ENV["nominal"])["q_abs"][:, idx_body].mean(0).sum())
    q_hot = float(inph["q_abs"][:, idx_body].mean(0).sum())
    Teq = lambda Q, P: ((Q + P) / (SIGMA * epsA_body)) ** 0.25 - K0
    P_max_30 = SIGMA * epsA_body * 303.15 ** 4 - q_hot
    out["WE8_3"] = {"epsA_body_m2": epsA_body, "Q_env_nominal_W": q_nom, "Q_env_hot_W": q_hot,
                    "T_eq_38p5W_nominal_C": Teq(q_nom, 38.46), "engine_structure_nominal_C": summ["nominal"]["structure"]["mean"],
                    "T_eq_23p65W_nominal_C": Teq(q_nom, 23.65), "engine_structure_nocooler_C": summ["nominal_nocooler"]["structure"]["mean"],
                    "T_eq_41p6W_hot_C": Teq(q_hot, 41.64), "engine_structure_hot_C": summ["hot"]["structure"]["mean"],
                    "P_max_body_30C_hot_W": P_max_30, "dT_dP_nominal_K_per_W": (Teq(q_nom, 39.46) - Teq(q_nom, 38.46))}

    # ── finding: cooler energy path ─────────────────────────────────────
    Tp0 = we81["nominal_cooler"]["T_payload_C"]
    Qc = UA * (Tp0 - (-15.0))
    # physical routing: payload loses Qc; structure gains Qc (input power already there)
    inpn = m.orbit_inputs(-30.44, ENV["nominal"])
    Qn = float(inpn["q_abs"][:, i_mz].mean())
    Ts_n = summ["nominal"]["structure"]["mean"]

    def selfcons(ua: float) -> dict:
        Tp, Tm = island(Ts_n, EPS["payload_standby_power_w"], Qn, epsA_mz, ua_fpa=ua)
        q = ua * (Tp - (-15.0))
        return {"UA_W_per_K": ua, "Q_lifted_W": q, "T_payload_C": Tp, "T_mz_C": Tm,
                "COP_needed": q / TCS["fpa_cooler_power_w"],
                "structure_extra_W": q, "structure_rise_est_K": q * out["WE8_3"]["dT_dP_nominal_K_per_W"]}
    out["finding_cooler"] = {"as_configured_Q_lifted_not_routed_W": Qc, "payload_C_as_sim": Tp0,
                             "routed_UA_cfg": selfcons(UA), "routed_UA_0p05": selfcons(0.05)}

    # ── heat pipe capillary limit ───────────────────────────────────────
    rho, sig, hfg, mu = 610.0, 0.021, 1.19e6, 1.4e-4            # [ASSUMPTION] ammonia, 20 C, rounded
    Ngr, w, d, Leff, Ltot = 20, 0.4e-3, 0.8e-3, 0.30, 0.40
    KA = Ngr * w ** 3 * d / 12.0
    dp_cap = 2 * sig / w
    Nl = rho * sig * hfg / mu
    Q0 = (rho * hfg / mu) * KA * dp_cap / Leff
    elev = np.linspace(0, 0.02, 81)
    Qg = np.clip((rho * hfg / mu) * KA * (dp_cap - rho * 9.81 * elev) / Leff, 0, None)
    out["heat_pipe"] = {"rho": rho, "sigma": sig, "hfg": hfg, "mu": mu, "N_l_W_m2": Nl,
                        "grooves": Ngr, "w_m": w, "d_m": d, "L_eff_m": Leff, "L_tot_m": Ltot, "KA_m4": KA,
                        "dp_cap_Pa": dp_cap, "Q_cap_orbit_W": Q0, "QL_W_m": Q0 * Leff,
                        "elev_zero_m": dp_cap / (rho * 9.81),
                        "tilt_zero_deg": math.degrees(math.asin(dp_cap / (rho * 9.81) / Ltot)),
                        "elev_m": elev.tolist(), "Q_vs_elev_W": Qg.tolist()}

    # ── problems ───────────────────────────────────────────────────────
    pr = {}
    for k in ("nadir", "zenith", "plus_y_antisun"):
        pr[f"P8_1_area_10W_20C_{k}_m2"] = 10.0 / out["fig81"]["net_at_20C"][k]
    G = 3.0 / 2.0
    kcu, kal = k_cu(293.15), k_poly("Al6061-T6", 293.15)
    pr["P8_2_G_needed_W_per_K"] = G
    pr["P8_2_area_cu_100mm_mm2"] = G * 0.1 / kcu * 1e6
    pr["P8_2_area_al_100mm_mm2"] = G * 0.1 / kal * 1e6
    pr["P8_2_mass_cu_kg"] = G * 0.1 / kcu * 0.1 * 8960
    pr["P8_2_area_graphite700_mm2"] = G * 0.1 / 700.0 * 1e6
    pr["P8_3_Q_cap_W"] = Q0
    # P8.4: EOL alpha shift on the -Z Z-93 area by 0.05 (X3 placeholder), hot imaging
    dQ = 0.05 * 0.85 * s_mz["A"] * (Qh / (s_mz["alpha"] * s_mz["A"]) - s_mz["eps"] / s_mz["alpha"] * 0)  # placeholder, replaced below
    # absorbed solar+albedo part scales with alpha; IR part with eps: recompute directly
    parts = inph["parts"][("panel_mz", "front")]
    q_alpha = float((parts[0] + parts[1]).mean())
    dQ = q_alpha * (0.05 * 0.85) / s_mz["alpha"]
    Tp_eol, _ = island(base["T_structure_engine_C"], base["P_payload_W"], Qh + dQ, epsA_mz)
    pr["P8_4_dQ_W"] = dQ
    pr["P8_4_payload_EOL_C"] = Tp_eol
    pr["P8_4_rise_K"] = Tp_eol - base["T_payload_C"]
    # P8.5: deployable radiator (one side nadir-facing Z-93, other side to space) to cool the payload 5 K, hot imaging
    q_back_hot = a_z * 1414 * 0.35 * F_n * alb_avg + e_z * 261 * F_n
    A5 = brentq(lambda A: island(base["T_structure_engine_C"], base["P_payload_W"], Qh, epsA_mz,
                                 extra_A_rad=A, extra_eps=0.92, extra_q_per_m2=q_back_hot)[0]
                - (base["T_payload_C"] - 5.0), 0.0, 1.0)
    pr["P8_5_extra_area_m2"] = A5
    pr["P8_5_fpa_floor_after_C"] = (base["T_payload_C"] - 5.0) - lift(base["T_payload_C"] - 5.0, 2.0)
    pr["P8_6_heater_W"] = P_heat
    pr["P8_6_standby_payload_C"] = Tp_stby
    Tp7n, _ = island(we81["nominal_nocooler"]["T_structure_engine_C"], EPS["payload_standby_power_w"],
                     we81["nominal_nocooler"]["Q_abs_mz_W"], epsA_mz, g_ps=0.04)
    Tp7s, _ = island(Ts_c, 0.0, Q_mz_c, epsA_mz, g_ps=0.04)
    Tp7h, _ = island(base["T_structure_engine_C"], base["P_payload_W"], Qh, epsA_mz, g_ps=0.04)
    pr["P8_7_payload_nominal_g0p04_C"] = Tp7n
    pr["P8_7_payload_survival_g0p04_C"] = Tp7s
    pr["P8_7_payload_hot_g0p04_C"] = Tp7h
    pr["P8_7_base"] = {"nominal": we81["nominal_nocooler"]["T_payload_C"], "survival": Tp_c, "hot": base["T_payload_C"]}
    out["problems"] = pr
    (HERE / "ch08_imager_radiator.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print("fig81 back", o["fig81"]["q_back_W_m2"], "net20", o["fig81"]["net_at_20C"])
    print("lift checks", o["lift_checks"])
    for k, v in o["WE8_1"].items():
        print(k, {a: round(b, 2) for a, b in v.items()})
    print("sens", o["island_sensitivity"])
    print(json.dumps(o["WE8_2"], indent=1, default=float))
    print(json.dumps(o["WE8_3"], indent=1))
    print(json.dumps(o["finding_cooler"], indent=1))
    print({k: v for k, v in o["heat_pipe"].items() if k not in ("elev_m", "Q_vs_elev_W")})
    print(json.dumps(o["problems"], indent=1))
