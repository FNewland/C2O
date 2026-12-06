#!/usr/bin/env python3
"""V1 Chapter 10 -- thermal vacuum, cycling and balance: every number in the chapter.

    python3 books/V1-assembly-integration-test/analysis/ch10_tvac.py

Writes analysis/ch10_tvac.json, analysis/ch10_tvac_profile.json (for Fig. 10.1)
and analysis/NUMBERS_ch10.md.

Sections
  M  margin chains: plateau targets per unit by three routes (V1-X06 as written,
     GEVS note 5 with the 5 C uncertainty, ECSS with 10 K uncertainty), capped by
     the allowable flight temperatures of S2 X1
  C  chamber model: the 16-node EOSAT-1 network of tcs.yaml placed in a chamber
     (shroud and baseplate at Tc, wings stowed). Steady states find the chamber
     temperature at which the governing unit reaches its plateau, and report
     every published thermistor (0x0400-0x0409) there. Check: global energy
     balance and a one-node hand balance.
  T  time: radiative and baseplate time constants, settling, a full-network
     transient of one cycle, cycle and campaign durations for 4 and 12 cycles
  B  thermal balance: GEVS stabilisation criteria turned into rates and times
  F  FPA cooler at the hot plateau (extrapolated from tcs.yaml measured lifts)

The thermal network is read from sim/configs/eosat1/subsystems/tcs.yaml as data;
no simulator code is imported.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, fsolve

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
SIG = 5.670374419e-8
K0 = 273.15
R: dict[str, dict] = {}


def rec(key, value, unit, inputs, check, label="calculated", fmt=None):
    R[key] = dict(value=value, unit=unit, inputs=inputs, check=check, label=label, fmt=fmt)
    v = value if isinstance(value, str) else (fmt.format(value) if fmt else f"{value:.4g}")
    print(f"{key:<44} {v:>14} {unit:<6} | {check}")


tcs = yaml.safe_load(open(CFG / "subsystems/tcs.yaml", encoding="utf-8"))
net = tcs["network"]
NODES = [n["name"] for n in net["nodes"]]
IDX = {n: i for i, n in enumerate(NODES)}
N = len(NODES)
C = np.array([n.get("capacitance_j_per_k", n.get("mass_kg", 0) * n.get("cp_j_per_kg_k", 0)) for n in net["nodes"]])
G = np.zeros((N, N))
for c in net["conductors"]:
    a, b = IDX[c["a"]], IDX[c["b"]]
    G[a, b] += c["g_w_per_k"]; G[b, a] += c["g_w_per_k"]
# stowed wings: contact to their body panels
for w, p in net["wing_panels"].items():
    g = net["stowed_wing_contact_w_per_k"]
    G[IDX[w], IDX[p]] += g; G[IDX[p], IDX[w]] += g
EA = np.zeros((N, N))
for r in net["radiative"]:
    a, b = IDX[r["a"]], IDX[r["b"]]
    EA[a, b] += r["ea_m2"]; EA[b, a] += r["ea_m2"]
EXT = np.zeros(N)       # eps*A to the shroud, body surfaces only (wings stowed)
for s in net["surfaces"]:
    if "wing" in s:
        continue
    eps = sum(c["fraction"] * c["epsilon"] for c in s["coatings"]) if "coatings" in s else s["epsilon"]
    EXT[IDX[s["node"]]] += eps * s["area_m2"]
G_BP = 2.0   # W/K structure-to-baseplate through the rails and adapter [ASSUMPTION, V1 Ch. 10]
HEATERS = {h["name"]: h for h in tcs["heaters"]}

# Dissipation cases (W into nodes), built from eps.yaml line powers and tcs.yaml dissipation map
HOT_OP = {"obc": 3.0, "structure": 3.0 + 15.0, "ttc": 1.5 + 0.85 * 5.0, "payload": 5.5, "aocs": 9.0}
COLD_OP = {"obc": 3.0, "structure": 3.0, "ttc": 1.5, "aocs": 4.0}
NON_OP = {}


def qvec(d):
    q = np.zeros(N)
    for k, v in d.items():
        q[IDX[k]] += v
    return q


ZMASK = np.zeros(N); ZMASK[IDX["panel_mz"]] = 1.0   # -Z face (imager radiator) can see its own shroud zone


def flows(T, Tc, q, bp=True, Tz=None):
    """Net heat into each node (W); T in K. Tz: temperature of the -Z shroud zone (default Tc)."""
    Tz = Tc if Tz is None else Tz
    dT = T[None, :] - T[:, None]
    cond = (G * dT).sum(axis=1)
    rad = (EA * SIG * (T[None, :] ** 4 - T[:, None] ** 4)).sum(axis=1)
    Tsh = Tc * (1 - ZMASK) + Tz * ZMASK
    ext = -EXT * SIG * (T ** 4 - Tsh ** 4)
    f = cond + rad + ext + q
    if bp:
        f[IDX["structure"]] += -G_BP * (T[IDX["structure"]] - Tc)
    return f


def steady(Tc_c, case, heaters=True, Tz_c=None, disabled=()):
    """Steady state with ideal thermostats (hold ON setpoint until saturated)."""
    Tc = Tc_c + K0
    Tz = None if Tz_c is None else Tz_c + K0
    q0 = qvec(case)
    hp = {"battery": 0.0, "obc": 0.0}
    T = np.full(N, Tc + 10.0)
    for _ in range(30):
        q = q0.copy()
        for h, p in hp.items():
            q[IDX[h]] += p
        T = fsolve(lambda x: flows(x, Tc, q, Tz=Tz), T, xtol=1e-11)
        if not heaters:
            break
        changed = False
        for h in hp:
            on = HEATERS[h]["on_temp_c"] + K0; pmax = 0.0 if h in disabled else HEATERS[h]["power_w"]
            if T[IDX[h]] < on - 1e-6 and hp[h] < pmax - 1e-9:
                # power needed to hold the node at its ON set point
                def resid(p):
                    qq = q0.copy()
                    for hh, pp in hp.items():
                        qq[IDX[hh]] += (p if hh == h else pp)
                    TT = fsolve(lambda x: flows(x, Tc, qq, Tz=Tz), T, xtol=1e-11)
                    return TT[IDX[h]] - on
                if resid(0.0) >= 0:
                    hp[h] = 0.0
                elif resid(pmax) < 0:
                    hp[h] = pmax
                else:
                    hp[h] = brentq(resid, 0.0, pmax, xtol=1e-6)
                changed = True
            elif T[IDX[h]] > HEATERS[h]["off_temp_c"] + K0 and hp[h] > 0:
                hp[h] = 0.0; changed = True
        if not changed:
            break
    q = q0.copy()
    for h, p in hp.items():
        q[IDX[h]] += p
    T = fsolve(lambda x: flows(x, Tc, q, Tz=Tz), T, xtol=1e-11)
    return T - K0, hp, q


# --------------------------------------------------------------------------
def margins():
    print("\n== M Margin chains ==")
    pred = {"battery": (5.0, 22.0), "obc": (-12.6, 33.0)}          # NUMBERS H3 assumption
    aft = {"battery": (0.0, 45.0), "obc": (-25.0, 65.0)}           # S2 X1 (charge range; iOBC class)
    out = {}
    for u, (lo, hi) in pred.items():
        a = (lo - 10, hi + 10); g = (lo - 15, hi + 15); e = (lo - 20, hi + 20)
        cap = (max(g[0], aft[u][0]), min(g[1], aft[u][1]))
        out[u] = dict(pred=(lo, hi), x06=a, gevs=g, ecss=e, aft=aft[u], plateau=cap)
        rec(f"M.{u}_x06", f"{a[0]:+.1f} .. {a[1]:+.1f}", "C", "predicted +/- 10 (V1-X06 as written)", "no uncertainty allowance on uncorrelated predictions")
        rec(f"M.{u}_gevs", f"{g[0]:+.1f} .. {g[1]:+.1f}", "C", "predicted +/- (5 uncertainty + 10 test), GEVS Table 2.6-1 note 5", "")
        rec(f"M.{u}_ecss", f"{e[0]:+.1f} .. {e[1]:+.1f}", "C", "predicted +/- (10 K uncertainty + 5 acceptance + 5 qualification)", "ECSS-E-ST-31 / -10-03 chain as read by S2 X2")
        rec(f"M.{u}_target", f"{cap[0]:+.1f} .. {cap[1]:+.1f}", "C", "GEVS route capped by S2 X1 AFT", "")
    o = out["obc"]
    rec("M.obc_cold_shortfall_K", o["aft"][0] - o["gevs"][0], "K", "AFT -25 vs GEVS -27.6", "cold margin achieved 12.4 K, not 15 K", fmt="{:.1f}")
    rec("M.obc_cold_margin_achieved_K", o["pred"][0] - o["plateau"][0], "K", "-12.6 - (-25)", "", fmt="{:.1f}")
    rec("M.obc_hot_to_aft_K", o["aft"][1] - o["plateau"][1], "K", "65 - 48", "S2 X1 +65 C (H3.2 assumed +85)", fmt="{:.0f}")
    b = out["battery"]
    rec("M.battery_hot_to_charge_K", b["aft"][1] - b["plateau"][1], "K", "45 - 37", "", fmt="{:.0f}")
    rec("M.battery_cold_nonop_c", max(5.0 - 15.0, -20.0), "C", "max(5-15, discharge AFT -20); no charging", "battery heater-controlled when operating (GEVS 2.6.3.2.1.1)", fmt="{:+.0f}")
    return out


LIM_HOT = {"battery": 45.0, "obc": 65.0, "payload": 50.0}     # S2 X1 AFT (battery charge max; imager op max)
LIM_COLD = {"battery": 0.0, "obc": -25.0, "payload": -25.0}   # battery charge min; OBC AFT; imager survival (off)


def node_at(tc, case, n, tz=None):
    T, _, _ = steady(tc, case, Tz_c=tz)
    return T[IDX[n]]


def tc_for(case, n, value, lo, hi, tzfun=None):
    f = lambda tc: node_at(tc, case, n, None if tzfun is None else tzfun(tc)) - value
    return brentq(f, lo, hi, xtol=1e-3)


def chamber(out):
    print("\n== C Chamber model ==")
    rec("C.nodes", N, "-", "tcs.yaml network nodes", "16 expected", fmt="{:d}")
    rec("C.conductors", len(net["conductors"]), "-", "tcs.yaml conductors (+2 stowed wing contacts added here)", "", fmt="{:d}")
    rec("C.radiative", len(net["radiative"]), "-", "tcs.yaml internal radiative couplings", "", fmt="{:d}")
    rec("C.ext_epsA_m2", float(EXT.sum()), "m2", "sum eps*A body surfaces", f"H4.2 x H4.3 = {0.2838*0.871:.4f}", fmt="{:.4f}")
    rec("C.hot_op_power_W", float(qvec(HOT_OP).sum()), "W", "OBC 6, RX 1.5, TX 5 x 0.85, payload 5.5, cooler 15, AOCS 9", "eps.yaml / aocs.yaml line powers", fmt="{:.2f}")
    rec("C.cold_op_power_W", float(qvec(COLD_OP).sum()), "W", "OBC 6, RX 1.5, AOCS 4 (COARSE_SUN)", "heaters on thermostat in addition", fmt="{:.1f}")
    tg_hot = {"obc": out["obc"]["plateau"][1], "battery": out["battery"]["plateau"][1]}
    # --- single zone, hot: targets vs limits
    need = {u: tc_for(HOT_OP, u, t, -40, 80) for u, t in tg_hot.items()}
    lim = {u: tc_for(HOT_OP, u, t, -40, 100) for u, t in LIM_HOT.items()}
    for u, v in need.items():
        rec(f"C.sz_hot_tc_need_{u}", v, "C", f"chamber at which {u} reaches its target {tg_hot[u]:+.1f} C", "single zone", fmt="{:+.1f}")
    for u, v in lim.items():
        rec(f"C.sz_hot_tc_limit_{u}", v, "C", f"chamber at which {u} reaches its limit {LIM_HOT[u]:+.0f} C", "single zone", fmt="{:+.1f}")
    gov = min(lim, key=lim.get); tc1 = min(lim.values())
    T1, _, _ = steady(tc1, HOT_OP)
    rec("C.sz_hot_governing", gov, "-", "first unit to reach a limit", "", label="calculated")
    rec("C.sz_hot_tc_c", tc1, "C", "single-zone hot plateau", "", fmt="{:+.1f}")
    for u in ("battery", "obc"):
        rec(f"C.sz_hot_{u}_c", T1[IDX[u]], "C", "at the single-zone hot plateau", f"target {tg_hot[u]:+.1f}; shortfall {tg_hot[u]-T1[IDX[u]]:.1f} K", fmt="{:+.1f}")
    # --- two zones, hot: -Z zone holds the imager at its limit; main zone for targets
    def tz_hot(tc):
        if node_at(tc, HOT_OP, "payload") <= LIM_HOT["payload"]:
            return tc
        return brentq(lambda tz: node_at(tc, HOT_OP, "payload", tz) - LIM_HOT["payload"], -150, tc, xtol=1e-3)
    need2 = {u: tc_for(HOT_OP, u, t, -40, 80, tz_hot) for u, t in tg_hot.items()}
    tc2 = max(need2.values()); gov2 = max(need2, key=need2.get)
    tz2 = tz_hot(tc2)
    T2, hp2, q2 = steady(tc2, HOT_OP, Tz_c=tz2)
    rec("C.tz_hot_tc_c", tc2, "C", "two-zone hot plateau, main zone", f"set by {gov2} reaching its target", fmt="{:+.1f}")
    rec("C.tz_hot_tz_c", tz2, "C", "-Z zone temperature holding the imager at +50 C", "", fmt="{:+.1f}")
    rec("C.tz_hot_governing", gov2, "-", "", "")
    # --- cold op, single zone: limits (imager survival -25, battery 0, OBC -25)
    limc = {u: tc_for(COLD_OP, u, t, -150, 30) for u, t in LIM_COLD.items()}
    for u, v in limc.items():
        rec(f"C.sz_cold_tc_limit_{u}", v, "C", f"chamber at which {u} reaches {LIM_COLD[u]:+.0f} C", "single zone, heaters on thermostat", fmt="{:+.1f}")
    govc = max(limc, key=limc.get); tc3 = max(limc.values())
    T3, hp3, _ = steady(tc3, COLD_OP)
    rec("C.sz_cold_governing", govc, "-", "first unit to reach a limit", "")
    rec("C.sz_cold_obc_c", T3[IDX["obc"]], "C", "OBC at the single-zone cold plateau", f"target -25; shortfall {T3[IDX['obc']]+25:.1f} K", fmt="{:+.1f}")
    # --- cold op, two zones: -Z zone keeps the imager at -25 while main zone drives OBC to -25 or battery to 0
    def tz_cold(tc):
        if node_at(tc, COLD_OP, "payload") >= LIM_COLD["payload"]:
            return tc
        return brentq(lambda tz: node_at(tc, COLD_OP, "payload", tz) - LIM_COLD["payload"], tc, 150, xtol=1e-3)
    obc_tc = tc_for(COLD_OP, "obc", -25.0, -150, 30, tz_cold)
    bat_tc = tc_for(COLD_OP, "battery", 0.0, -150, 30, tz_cold)
    tzb = tz_cold(bat_tc)
    Tb, _, _ = steady(bat_tc, COLD_OP, Tz_c=tzb)
    rec("C.tz_cold_charging_tc_c", bat_tc, "C", "two-zone cold plateau if the battery may charge (limit 0 C)", "battery heater saturated", fmt="{:+.1f}")
    rec("C.tz_cold_charging_obc_c", Tb[IDX["obc"]], "C", "OBC reached in that case", f"shortfall {Tb[IDX['obc']]+25:.1f} K to -25 C", fmt="{:+.1f}")
    # recommended: charging inhibited (bus on EGSE), battery limit becomes the -20 C discharge AFT; OBC governs
    tc4 = obc_tc; gov4 = "obc"
    tz4 = tz_cold(tc4)
    T4, hp4, _ = steady(tc4, COLD_OP, Tz_c=tz4)
    rec("C.tz_cold_tc_c", tc4, "C", "two-zone cold op plateau, charging inhibited, main zone", f"governing: {gov4}", fmt="{:+.1f}")
    rec("C.tz_cold_tz_c", tz4, "C", "-Z zone holding the imager at -25 C", "", fmt="{:+.1f}")
    rec("C.tz_cold_governing", gov4, "-", "", "")
    rec("C.tz_cold_bat_heater_W", hp4["battery"], "W", "battery heater at cold op plateau", f"duty {100*hp4['battery']/8:.0f} %", fmt="{:.2f}")
    rec("C.tz_cold_obc_heater_W", hp4["obc"], "W", "OBC heater at cold op plateau", f"duty {100*hp4['obc']/4:.0f} %", fmt="{:.2f}")
    # cold non-op soak: all off, uniform with chamber; battery -10 governs (no charging)
    tc5 = -10.0
    T5, _, _ = steady(tc5, NON_OP, heaters=False)
    rec("C.nonop_tc_c", tc5, "C", "cold non-op soak, everything off", "spacecraft equilibrates to the chamber", fmt="{:+.1f}")
    tm = [("panel_px", "0x0400"), ("panel_mx", "0x0401"), ("panel_py", "0x0402"), ("panel_my", "0x0403"),
          ("panel_pz", "0x0404"), ("panel_mz", "0x0405"), ("obc", "0x0406"), ("battery", "0x0407"),
          ("payload", "0x0603 imager body"), ("thruster", "0x0409")]
    table = []
    for n, pid in tm + [("structure", "-"), ("ttc", "-"), ("aocs", "-"), ("prop", "-")]:
        table.append((pid, n, T1[IDX[n]], T2[IDX[n]], T3[IDX[n]], T4[IDX[n]]))
        rec(f"C.T_{n}", f"{T1[IDX[n]]:+.1f} / {T2[IDX[n]]:+.1f} / {T3[IDX[n]]:+.1f} / {T4[IDX[n]]:+.1f}", "C",
            f"{pid}: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone", "")
    # checks at the two-zone hot plateau: global balance and one-node hand balance
    Tk = T2 + K0; Tc = tc2 + K0; Tz = tz2 + K0
    Tsh = Tc * (1 - ZMASK) + Tz * ZMASK
    out_rad = float((EXT * SIG * (Tk ** 4 - Tsh ** 4)).sum()); out_bp = G_BP * (Tk[IDX["structure"]] - Tc)
    rec("C.hot_balance_residual_W", float(q2.sum()) - out_rad - out_bp, "W", "sum P - radiation - baseplate (2-zone hot)", "should be ~0", fmt="{:.1e}")
    P = float(qvec(HOT_OP).sum()); Tc1 = tc1 + K0; Tk1 = T1 + K0
    Tm = brentq(lambda T: EXT.sum() * SIG * (T ** 4 - Tc1 ** 4) + G_BP * (T - Tc1) - P, Tc1, Tc1 + 100)
    wmean = float((EXT * Tk1).sum() / EXT.sum())
    rec("C.hand_one_node_c", Tm - K0, "C", "one-node balance at the single-zone hot plateau", f"area-weighted network skin {wmean-K0:+.1f} C", fmt="{:+.1f}")
    rb = float((EXT * SIG * (Tk1 ** 4 - Tc1 ** 4)).sum())
    rec("C.sz_hot_rad_share_pct", 100 * rb / P, "%", "radiated / dissipated, single zone hot", f"baseplate {100*(1-rb/P):.0f} %", fmt="{:.0f}")
    return dict(tc_hot=tc2, tz_hot=tz2, tc_cold=tc4, tz_cold=tz4, table=table, Th=T2, Tco=T4, T1=T1, T3=T3)


def times(out, ch):
    print("\n== T Time ==")
    Ctot = float(C.sum())
    eps_a = float(EXT.sum())
    T0 = 293.15
    g_rad = 4 * SIG * eps_a * T0 ** 3
    tau_r = Ctot / g_rad
    tau_b = Ctot / (g_rad + G_BP)
    rec("T.C_total_JK", Ctot, "J/K", "sum of node capacitances", "H4.1 9 859", fmt="{:.0f}")
    rec("T.G_rad_WK", g_rad, "W/K", "4 sigma epsA T^3, 293 K", "", fmt="{:.2f}")
    rec("T.tau_rad_h", tau_r / 3600, "h", "C/G_rad", "H4.4 1.94 h", fmt="{:.2f}")
    rec("T.tau_bp_h", tau_b / 3600, "h", f"C/(G_rad + {G_BP} W/K)", "baseplate shortens tau", fmt="{:.2f}")
    for name, tau in (("rad", tau_r), ("bp", tau_b)):
        th = tau / 3600
        rec(f"T.t_1K_{name}_h", th * math.log(10), "h", "tau ln(10 K / 1 K), linear", "", fmt="{:.2f}")
        rec(f"T.t_0p1Kph_{name}_h", th * math.log(10 / (0.1 * th)), "h", "tau ln(dT0/(0.1 K/h x tau))", "GEVS system criterion < 0.1 C/h", fmt="{:.1f}")
    ramp = 1.0 / 60.0
    t_test = 3.0 * 3600

    def run_leg(T_start, a, b, case, nodes, hold_h=16.0):
        (tc0, tz0), (tc1, tz1) = a, b
        span = max(abs(tc1 - tc0), abs(tz1 - tz0)); t_ramp = span / ramp
        q = qvec(case)

        def zone(t, x0, x1):
            return x0 + (x1 - x0) * min(t / t_ramp, 1.0)

        def rhs(t, T):
            qq = q.copy()
            if True:   # heaters stay enabled (flight configuration) through every transition
                for h in ("battery", "obc"):
                    if T[IDX[h]] < HEATERS[h]["on_temp_c"] + K0:
                        qq[IDX[h]] += HEATERS[h]["power_w"]
            return flows(T, zone(t, tc0, tc1) + K0, qq, Tz=zone(t, tz0, tz1) + K0) / C
        sol = solve_ivp(rhs, (0, t_ramp + hold_h * 3600), T_start + K0, method="LSODA", max_step=120, rtol=1e-6, atol=1e-4, dense_output=True)
        Tss, _, _ = steady(tc1, case, Tz_c=tz1)
        ts = np.linspace(0, sol.t[-1], 3000)
        Y = sol.sol(ts) - K0
        ii = [IDX[n] for n in nodes]
        ok = np.all(np.abs(Y[ii] - Tss[ii, None]) <= 2.0, axis=0)
        first = ts[np.argmax(ok)] if ok.any() else float("nan")
        return first, t_ramp, ts, Y, (lambda t: zone(t, tc0, tc1)), (lambda t: zone(t, tz0, tz1))
    nodes = ["obc", "battery", "payload", "ttc", "aocs", "structure", "prop"]
    hot = (ch["tc_hot"], ch["tz_hot"]); cold = (ch["tc_cold"], ch["tz_cold"])
    t_hot, r1, ts1, Y1, f1, g1 = run_leg(ch["Tco"], cold, hot, HOT_OP, nodes)
    t_cold, r2, ts2, Y2, f2, g2 = run_leg(ch["Th"], hot, cold, COLD_OP, nodes)
    rec("T.ramp_h", r1 / 3600, "h", "largest zone change at 1 C/min", "chamber transition", fmt="{:.2f}")
    rec("T.to_hot_stable_h", t_hot / 3600, "h", "full network: start of ramp to all units within 2 C of hot steady state", "GEVS system criterion (98 % within 2 C)", fmt="{:.1f}")
    rec("T.to_cold_stable_h", t_cold / 3600, "h", "same, hot to cold (heaters on thermostat)", "", fmt="{:.1f}")
    lin = 2 * abs(ch["tc_hot"] - ch["tc_cold"]) / 60 + 2 * (2 + 3)
    rec("T.cycle_linear_formula_h", lin, "h", "2 dT/rate + 2(2 h dwell + 3 h CPT), H4.7 formula with these plateaus", "first-order lag ignored", fmt="{:.1f}")
    cyc = t_hot / 3600 + t_cold / 3600 + 2 * t_test / 3600
    rec("T.cycle_h", cyc, "h", "network transitions to stability + 2 x 3 h CPT", "", fmt="{:.1f}")
    fixed = 24 + 8 + 24
    for ncyc in (4, 12):
        rec(f"T.hot_cpt_hours_{ncyc}cyc", ncyc * t_test / 3600, "h", f"{ncyc} x 3 h CPT at the hot plateau", "GEVS App. B suggests 100 h hot and 100 h cold failure-free", fmt="{:.0f}")
        tot = ncyc * cyc + fixed
        rec(f"T.campaign_{ncyc}cyc_h", tot, "h", f"{ncyc} cycles + 24 h pump/bake + 8 h set-up + 24 h balance (H4.8 assumptions)", f"{tot/24:.1f} days", fmt="{:.0f}")
        rec(f"T.campaign_{ncyc}cyc_d", tot / 24, "d", "", "", fmt="{:.1f}")
    prof = {"t1_h": (ts1 / 3600).tolist(), "obc1": Y1[IDX["obc"]].tolist(), "bat1": Y1[IDX["battery"]].tolist(),
            "pay1": Y1[IDX["payload"]].tolist(), "tc1": [f1(t) for t in ts1], "tz1": [g1(t) for t in ts1],
            "t2_h": (ts2 / 3600).tolist(), "obc2": Y2[IDX["obc"]].tolist(), "bat2": Y2[IDX["battery"]].tolist(),
            "pay2": Y2[IDX["payload"]].tolist(), "tc2": [f2(t) for t in ts2], "tz2": [g2(t) for t in ts2],
            "t_hot_h": t_hot / 3600, "t_cold_h": t_cold / 3600, "test_h": t_test / 3600}
    json.dump(prof, open(HERE / "ch10_tvac_profile.json", "w"), indent=0)
    json.dump({"table": ch["table"]}, open(HERE / "ch10_tvac_table.json", "w"), indent=0, default=str)


def balance(ch):
    print("\n== B Thermal balance stabilisation ==")
    Ctot = float(C.sum())
    for name, case in (("hot", HOT_OP), ("cold", COLD_OP)):
        q = float(qvec(case).sum())
        rate = 0.03 * q / Ctot * 3600   # K/h for dQ = 3 % of dissipation (GEVS 2.6.4)
        rec(f"B.rate_3pct_{name}_Kph", rate, "K/h", f"0.03 x {q:.1f} W / {Ctot:.0f} J/K", "compare with 0.1 C/h overall criterion", fmt="{:.2f}")
        # time to reach that rate after a 10 K step, radiation-only coupling (balance set-up: no baseplate)
        eps_a = float(EXT.sum()); tau = Ctot / (4 * SIG * eps_a * 293.15 ** 3) / 3600
        rec(f"B.t_to_3pct_{name}_h", tau * math.log(10 / (rate * tau)), "h", "tau_rad ln(10 K/(rate x tau))", "first-order estimate", fmt="{:.1f}")


def fpa():
    print("\n== F FPA cooler at the hot plateau ==")
    # tcs.yaml measured: sink +12 C idle lift 32.35 K; sink +20 C idle 32.83 K (comments)
    s1, l1, s2, l2 = 12.0, 32.35, 20.0, 32.83
    slope = (l2 - l1) / (s2 - s1)
    rec("F.lift_slope_K_per_K", slope, "K/K", "tcs.yaml measured lifts at +12 and +20 C sink", "", fmt="{:.3f}")
    return slope


def text_values(ch):
    print("\n== P Values quoted in the text and problem answers ==")
    rec("P.bat_hot_to_charge_2zone_K", 45.0 - ch["Th"][IDX["battery"]], "K", "45 C minus battery at two-zone hot plateau", "", fmt="{:.1f}")
    rec("P.imager_cold_below_opmin_K", -10.0 - (-25.0), "K", "-10 minus -25", "imager not switched on at the cold plateau", fmt="{:.0f}")
    rec("P.bake_over_imager_survival_K", 70.0 - 65.0, "K", "LSP 70 C minus TriScape100 +65 C survival", "", fmt="{:.0f}")
    rec("P.prop_propellant_C_JK", 0.378 * 145.0, "J/K", "0.378 kg iodine x 145 J/(kg K) (tcs.yaml comment)", "of the reservoir node's 200 J/K", fmt="{:.0f}")
    # Problem 1: imager hypothetical predicted +5..+30 -> GEVS +/-15
    rec("P.p1_imager_targets", f"{5-15:+.0f} .. {30+15:+.0f}", "C", "hypothetical +5..+30 +/- 15", "within -10..+50 operating", label="calculated (hypothetical input)")
    # Problem 2: ramp at 1 and 3 C/min
    span = abs(ch["tc_hot"] - ch["tc_cold"])
    rec("P.p2_ramp_1cpm_h", span / 60, "h", f"{span:.1f} K at 1 C/min", "", fmt="{:.2f}")
    rec("P.p2_ramp_3cpm_h", span / 180, "h", f"{span:.1f} K at 3 C/min", "", fmt="{:.2f}")
    # Problem 3: battery heater failed open at the two-zone cold plateau
    T, hp, _ = steady(ch["tc_cold"], COLD_OP, Tz_c=ch["tz_cold"], disabled=("battery",))
    rec("P.p3_battery_no_heater_c", T[IDX["battery"]], "C", "two-zone cold plateau, battery heater disabled", "discharge AFT -20 C", fmt="{:+.1f}")
    rec("P.p3_obc_no_bat_heater_c", T[IDX["obc"]], "C", "OBC in the same case", "", fmt="{:+.1f}")
    # Problem 6: four cycles plus fixed allowances against 120 h
    # Problem 7: ECSS route for the OBC
    rec("P.p7_obc_ecss_cold_beyond_aft_K", -25.0 - (-32.6), "K", "-25 - (-32.6)", "", fmt="{:.1f}")


def main():
    out = margins()
    ch = chamber(out)
    times(out, ch)
    balance(ch)
    text_values(ch)
    slope = fpa()
    Tp = ch["Th"][IDX["payload"]]
    lift = 32.83 + slope * (Tp - 20.0)
    rec("F.floor_hot_c", Tp - lift, "C", f"payload sink {Tp:+.1f} C, linear extrapolation of lift", "imaging needs <= -3 C (tcs.yaml); -15 C setpoint not holdable", label="estimated", fmt="{:+.1f}")
    with open(HERE / "ch10_tvac.json", "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=1, default=float)
    lines = ["# V1 Chapter 10 — number log", "",
             "Generated by `analysis/ch10_tvac.py` (rerun to refresh). Inputs: `tcs.yaml` network (nodes, conductors, "
             "internal radiation, surfaces, heaters), `eps.yaml`/`aocs.yaml` line powers, NUMBERS H3 predicted ranges "
             "(simulator thermal network; S2 to replace), S2 X1 allowable flight temperatures, GEVS Table 2.6-1 and "
             "§2.6.3.2. Assumptions: structure-to-baseplate conductance 2 W/K; shroud and baseplate driven together; "
             "wings stowed with no view to the shroud; 3 h CPT per plateau, 24 h pump-down and bake, 8 h set-up, "
             "24 h thermal balance (H4.7/H4.8).", "",
             "| ID | Value | Unit | Inputs | Independent check | Label |", "|---|---|---|---|---|---|"]
    for k, v in R.items():
        val = v["value"] if isinstance(v["value"], str) else (v["fmt"].format(v["value"]) if v["fmt"] else f"{v['value']:.4g}")
        lines.append(f"| {k} | {val} | {v['unit']} | {v['inputs']} | {v['check']} | {v['label']} |")
    (HERE / "NUMBERS_ch10.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{len(R)} numbers -> NUMBERS_ch10.md")


if __name__ == "__main__":
    main()
