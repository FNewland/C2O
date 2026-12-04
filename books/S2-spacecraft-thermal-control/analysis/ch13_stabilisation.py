"""S2 Chapter 13 -- WE13.2 stabilisation time and WE13.3 campaign duration.

WE13.2. A node that relaxes exponentially, T - T_inf = dT0 exp(-t/tau), has rate |dT/dt| = (dT0/tau)
exp(-t/tau). It meets the GEVS 2.6.4.2.5 thermal-balance criterion r* = 0.1 C/h at

    t* = tau ln( dT0 / (tau r*) )          (zero if the initial rate is already below r*)

and the criterion then has to hold for 4 h. Checked two ways: (a) closed form for single nodes and for the
slowest eigenmode of the linearised network in a chamber; (b) numerical integration of the full nonlinear
network in the chamber, started 5 K above its steady state, recording when every sensor node's rate falls
below 0.1 C/h.

Chamber model (thermal-balance configuration): wings stowed (tcs.yaml stowed_wing_contact_w_per_k,
no external wing surfaces), body faces radiating to a black LN2 shroud at 100 K [ASSUMPTION: typical
LN2-cooled shroud; at 100 K it radiates 5.67 W/m2, 1.4 % of a black surface's 401 W/m2 at 290 K] and heated by
test heaters on each face equal to the orbit-average absorbed flux of the hot case (the absorbed-flux
method, Section 13.3), internal dissipation of the hot case.

WE13.3. System TVAC duration for 4 (tailored, D1/X7) and 12 (GEVS goal) cycles, with the spacecraft
driven between the plateau temperatures of ch13_test_levels.json through a conductive mounting plate and
the shroud. Article treated as one node: C_body, G = G_plate + 4 sigma (eps A) T^3. Plate commanded to
target +/- 10 K overdrive [ASSUMPTION], article rate capped at 1 C/min (GEVS Table 2.6-1 note 6);
transition ends when the article is within 2 C of target (GEVS 2.6.3.2.3). Dwell = stabilisation to
0.1 C/h from the 2 C end point + a 2 h functional test [ASSUMPTION], or the GEVS default 24 h.
Plate conductance to the rails [ASSUMPTION: 1.0 W/K for four hard-anodised rails clamped to a plate].

Output ch13_stabilisation.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import ch13_netlib as nl

HERE = Path(__file__).resolve().parent
R_STAR = 0.1 / 3600.0      # K/s
DT0 = 5.0                  # K
T_SHROUD = 100.0           # K
HOLD_H = 4.0


def t_star(tau, dT0=DT0, r=R_STAR):
    x = dT0 / (tau * r)
    return tau * math.log(x) if x > 1 else 0.0


out = {}
net = nl.load_network()
ch = net.copy_with(stowed=True)

# hot-case orbit-average absorbed flux on each face -> test heaters
q_orb, ea_fl, _ = nl.env_loads(net, -31.2, nl.ENV["hot"])
q_avg = q_orb.mean(axis=0)
ea_ch = np.zeros(len(net.names))
for s in ch.surf:
    ea_ch[ch.idx[s.node]] += s.eps * s.area
q_heater = q_avg.copy()
for w in ("wing_py", "wing_my"):        # stowed wings: no space view, no test heater
    q_heater[net.idx[w]] = 0.0
q_ch = q_heater + ea_ch * nl.SIGMA * T_SHROUD ** 4
P = nl.case_power(net, "hot")
Tss = nl.steady(ch, q_ch, ea_ch, P, T0=300.0)
J = nl.jacobian(ch, Tss, ea_ch)
A = J / ch.C[:, None]
lam = np.linalg.eigvals(A).real
taus = np.sort(-1.0 / lam)[::-1]
out["chamber_steady_C"] = {n: float(Tss[i] - nl.K0) for i, n in enumerate(ch.names)}
out["eigen_time_constants_s"] = [float(t) for t in taus]

# single-node estimates
C_body = float(sum(c for n, c in zip(net.names, net.C) if not n.startswith("wing")))
C_all = float(net.C.sum())
epsA = float(ea_ch.sum())
Tm = float(Tss[net.idx["structure"]])
G_rad = 4 * nl.SIGMA * epsA * Tm ** 3
out["single_node"] = {"C_body": C_body, "C_with_stowed_wings": C_all, "epsA": epsA, "T_K": Tm,
                      "G_rad_W_per_K": G_rad, "tau_body_s": C_body / G_rad, "tau_all_s": C_all / G_rad}
nodes_tau = {}
for name in ("structure", "battery", "obc", "payload", "panel_px", "panel_mz"):
    i = net.idx[name]
    tau_i = ch.C[i] / (-J[i, i])
    nodes_tau[name] = {"tau_local_s": float(tau_i), "t_star_s": t_star(tau_i)}
out["node_local"] = nodes_tau
out["closed_form"] = {
    "tau1_s": float(taus[0]), "t_star_tau1_s": t_star(taus[0]),
    "t_star_tau1_h": t_star(taus[0]) / 3600, "with_hold_h": t_star(taus[0]) / 3600 + HOLD_H,
    "tau_all_single_node_t_star_h": t_star(C_all / G_rad) / 3600,
}

# numerical: full network from Tss + 5 K
T = Tss + DT0
h = 5.0
sensors = [net.idx[n] for n in ("panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz",
                                 "obc", "battery", "structure", "payload", "ttc", "aocs", "prop")]
t = 0.0
t_hit = None
hist = []
while t < 40 * 3600:
    f = nl.rhs(ch, T, q_ch.copy(), ea_ch, P)
    rate = np.abs(f / ch.C)[sensors]
    if int(t) % 600 == 0:
        hist.append((t / 3600, float(np.max(rate) * 3600), float(np.max(T[sensors] - Tss[sensors]))))
    if t_hit is None and np.max(rate) < R_STAR:
        t_hit = t
    T = T + h * f / ch.C
    t += h
out["numerical"] = {"t_star_s": t_hit, "t_star_h": t_hit / 3600, "with_hold_h": t_hit / 3600 + HOLD_H,
                    "history_h_maxrate_maxdT": hist}

# ---------------- WE13.3 campaign duration ----------------
lev = json.loads((HERE / "ch13_test_levels.json").read_text())["system"]
T_hot = lev["structure_hot_plateau_max_C"]
T_cold = lev["structure_cold_plateau_min_C"]
G_plate = 1.0
OD, TOL, RATE_MAX = 10.0, 2.0, 1.0 / 60.0   # K, K, K/s


def transition(T0c, T1c, Cc=C_all):
    """Integrate a one-node article from T0 to within TOL of T1 with plate overdrive and rate cap."""
    Tc = T0c
    sgn = 1.0 if T1c > T0c else -1.0
    tt, dt = 0.0, 10.0
    while abs(T1c - Tc) > TOL:
        Tp = T1c + sgn * OD
        Tk = Tc + nl.K0
        q = G_plate * (Tp - Tc) + epsA * nl.SIGMA * ((Tp + nl.K0) ** 4 - Tk ** 4)  # shroud tracks plate
        r = q / Cc
        if abs(r) > RATE_MAX:
            r = math.copysign(RATE_MAX, r)
        Tc += r * dt
        tt += dt
    return tt


def g_at(Tc):
    return G_plate + 4 * epsA * nl.SIGMA * (Tc + nl.K0) ** 3


t_up = transition(T_cold, T_hot)
t_dn = transition(T_hot, T_cold)
tau_hot = C_all / g_at(T_hot)
tau_cold = C_all / g_at(T_cold)
dwell_hot = t_star(tau_hot, TOL) + 2 * 3600
dwell_cold = t_star(tau_cold, TOL) + 2 * 3600
ambient = 20.0
t_first = transition(ambient, T_hot)
t_last = transition(T_cold, ambient)
camp = {"T_hot_C": T_hot, "T_cold_C": T_cold, "G_plate": G_plate, "C_article": C_all,
        "transition_up_h": t_up / 3600, "transition_down_h": t_dn / 3600,
        "tau_hot_h": tau_hot / 3600, "tau_cold_h": tau_cold / 3600,
        "dwell_hot_tailored_h": dwell_hot / 3600, "dwell_cold_tailored_h": dwell_cold / 3600,
        "first_ramp_h": t_first / 3600, "last_ramp_h": t_last / 3600}
PUMP, BAKE, RETURN = 8.0, 24.0, 6.0   # h [ASSUMPTION]
TB_CASES = 3
tb_each = out["numerical"]["with_hold_h"]
for ncyc in (4, 12):
    for label, dh, dc in (("tailored", dwell_hot, dwell_cold), ("gevs24", 24 * 3600, 24 * 3600)):
        cyc = ncyc * (dh + dc) + (ncyc - 1) * t_dn + ncyc * t_up - t_up + t_first + t_dn + t_last
        # sequence: ambient->hot, then per cycle hot dwell, down, cold dwell, up (last cycle ends cold)
        cyc_s = t_first + ncyc * (dh + t_dn + dc) + (ncyc - 1) * t_up + t_last
        tvac_h = cyc_s / 3600
        hot_hours = ncyc * dh / 3600
        total = PUMP + BAKE + tvac_h + TB_CASES * tb_each + RETURN
        camp[f"{label}_{ncyc}cyc"] = {"tvac_h": tvac_h, "total_chamber_h": total,
                                      "total_days": total / 24, "hot_dwell_hours": hot_hours,
                                      "cold_dwell_hours": ncyc * dc / 3600}
camp["fixed_h"] = {"pumpdown": PUMP, "bakeout": BAKE, "return": RETURN, "tb_cases": TB_CASES,
                   "tb_each_h": tb_each}
out["campaign"] = camp

(HERE / "ch13_stabilisation.json").write_text(json.dumps(out, indent=2))
print("tau (h) top 5:", [round(t / 3600, 3) for t in taus[:5]])
print("single node", {k: round(v, 3) for k, v in out["single_node"].items()})
print("node local", {k: {a: round(b, 1) for a, b in v.items()} for k, v in nodes_tau.items()})
print("closed", {k: round(v, 3) for k, v in out["closed_form"].items()})
print("numerical", round(t_hit / 3600, 3), "h")
print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in camp.items()}, indent=1))
print("chamber steady", {k: round(v, 2) for k, v in out["chamber_steady_C"].items()})
