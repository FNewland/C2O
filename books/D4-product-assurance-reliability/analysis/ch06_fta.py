#!/usr/bin/env python3
"""D4 Chapter 6 -- fault tree of the EOSAT-1 command link, with common cause.

Top event: "no telecommand can be accepted for longer than 48 h" (two periods of
ttc.yaml cmd_loss_switch_timeout_s) at any time up to the 3-year design life, i.e.
permanent loss of the command function by T. Gates: transponder cold pair with the
command-loss toggle, OBC A/B cold pair, PDM A/B cold pair (power to the non-switchable
obc and ttc_rx lines), and a beta-factor common cause on the transponders.

Computes: minimal cut sets (top-down expansion with absorption), static quantification by
rare-event approximation, min-cut upper bound and exact enumeration; the dynamic
(cold-spare) exact value; the equivalent RBD branch; a Monte Carlo check; sensitivities to
switching coverage and beta; the rare-event error curve; and problem answers.

    python3 analysis/ch06_fta.py [--json]
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[3]
CFG = ROOT / "sim" / "configs" / "eosat1"
RATES = yaml.safe_load((ROOT / "design" / "configs" / "reliability_rates.yaml").read_text())
EPS = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text())
TTC = yaml.safe_load((CFG / "subsystems" / "ttc.yaml").read_text())
HPY = 365.25 * 24
T = float(EPS["array_losses"]["design_life_years"]) * HPY
FIT = {k: v["fit"] for k, v in RATES["types"].items()}
D = float(RATES["dormant_ratio"])
L_X = FIT["transceiver"] * 1e-9
L_O = FIT["obc"] * 1e-9
L_P = FIT["eps"] / 2 * 1e-9          # X2: PDM path 750 FIT
TOP_H = 2 * TTC["cmd_loss_switch_timeout_s"] / 3600
RNG = np.random.default_rng(20261206)


def r_csp(lam, t=T, d=D, c=1.0):
    """Cold spare pair with dormant ratio d and switching coverage c."""
    if d == 0:
        return math.exp(-lam * t) * (1 + c * lam * t)
    return math.exp(-lam * t) * (1 + c * (1 - math.exp(-d * lam * t)) / d)


def q_exp(lam, t=T):
    return 1 - math.exp(-lam * t)


# ---------------------------------------------------------------- tree and cut sets
# gate: (type, [children]); leaves are basic-event names
TREE = {
    "TOP": ("OR", ["G_X", "CCF_X", "G_O", "G_P"]),
    "G_X": ("OR", ["G_X1", "G_X2"]),
    "G_X1": ("AND", ["XP", "XR"]),
    "G_X2": ("AND", ["XP", "SW_X"]),
    "G_O": ("OR", ["G_O1", "G_O2"]),
    "G_O1": ("AND", ["OA", "OB"]),
    "G_O2": ("AND", ["OA", "SW_O"]),
    "G_P": ("OR", ["G_P1", "G_P2"]),
    "G_P1": ("AND", ["PA", "PB"]),
    "G_P2": ("AND", ["PA", "SW_P"]),
}
EVENTS = ["XP", "XR", "SW_X", "CCF_X", "OA", "OB", "SW_O", "PA", "PB", "SW_P"]


def expand(node):
    """Top-down (MOCUS-style) expansion to a list of cut sets (frozensets)."""
    if node not in TREE:
        return [frozenset([node])]
    typ, kids = TREE[node]
    sets = [expand(k) for k in kids]
    if typ == "OR":
        return [cs for s in sets for cs in s]
    out = [frozenset()]
    for s in sets:
        out = [a | b for a in out for b in s]
    return out


def minimise(cuts):
    cuts = sorted(set(cuts), key=len)
    keep = []
    for c in cuts:
        if not any(k <= c for k in keep):
            keep.append(c)
    return keep


MCS = minimise(expand("TOP"))


def static_q(c_x=1.0, c_o=1.0, c_p=1.0, beta=0.0):
    """Static basic-event probabilities at T (spares treated as hot: conservative)."""
    lx = (1 - beta) * L_X
    return {"XP": q_exp(lx), "XR": q_exp(lx), "SW_X": 1 - c_x, "CCF_X": q_exp(beta * L_X),
            "OA": q_exp(L_O), "OB": q_exp(L_O), "SW_O": 1 - c_o,
            "PA": q_exp(L_P), "PB": q_exp(L_P), "SW_P": 1 - c_p}


def top_struct(state):
    return any(all(state[e] for e in cs) for cs in MCS)


def exact_enum(q):
    tot = 0.0
    for bits in itertools.product([0, 1], repeat=len(EVENTS)):
        st = dict(zip(EVENTS, bits))
        if top_struct(st):
            p = 1.0
            for e, b in st.items():
                p *= q[e] if b else 1 - q[e]
            tot += p
        # else contributes nothing
    return tot


def rare(q):
    return sum(math.prod(q[e] for e in cs) for cs in MCS)


def mcub(q):
    return 1 - math.prod(1 - math.prod(q[e] for e in cs) for cs in MCS)


def rbd_static(q):
    """Equivalent RBD: series of hot pairs with switch, and the CCF block."""
    def pair(a, b, sw):
        # function lost if a fails and (b fails or switch fails)
        return 1 - q[a] * (1 - (1 - q[b]) * (1 - q[sw]))
    return pair("XP", "XR", "SW_X") * (1 - q["CCF_X"]) * pair("OA", "OB", "SW_O") * pair("PA", "PB", "SW_P")


def dynamic_exact(c_x=1.0, c_o=1.0, c_p=1.0, beta=0.0):
    r = (r_csp((1 - beta) * L_X, c=c_x) * math.exp(-beta * L_X * T)
         * r_csp(L_O, c=c_o) * r_csp(L_P, c=c_p))
    return 1 - r


def mc_dynamic(n=8_000_000, c_x=1.0, c_o=1.0, c_p=1.0, beta=0.0):
    ok = np.ones(n, bool)
    for lam, c in (((1 - beta) * L_X, c_x), (L_O, c_o), (L_P, c_p)):
        t1 = RNG.exponential(1 / lam, n)
        td = RNG.exponential(1 / (D * lam), n)
        t2 = RNG.exponential(1 / lam, n)
        sw = RNG.random(n) < c
        ok &= (t1 > T) | (sw & (td > t1) & (t1 + t2 > T))
    if beta > 0:
        ok &= RNG.exponential(1 / (beta * L_X), n) > T
    q = 1 - ok.mean()
    return q, math.sqrt(q * (1 - q) / n)


# ---------------------------------------------------------------- baseline
q0 = static_q()
base = dict(
    mcs=[sorted(c) for c in MCS],
    static=dict(rare=rare(q0), mcub=mcub(q0), exact=exact_enum(q0), rbd=1 - rbd_static(q0)),
    dynamic_exact=dynamic_exact(),
    q_basic=q0,
)
mc_q, mc_se = mc_dynamic()
base["mc"] = (mc_q, mc_se)
groups = dict(transponder=1 - r_csp(L_X), obc=1 - r_csp(L_O), pdm=1 - r_csp(L_P))

# ---------------------------------------------------------------- sensitivities
sens = []
for beta in (0.0, 0.05, 0.10):
    for c_x in (1.0, 0.95, 0.90):
        sens.append(dict(beta=beta, c_x=c_x, Q=dynamic_exact(c_x=c_x, beta=beta)))
# hidden single points: switchover that needs the lost command path
hidden = dict(
    obc_switch_needs_command=dynamic_exact(c_o=0.0),
    pdm_switch_needs_command=dynamic_exact(c_p=0.0),
    both=dynamic_exact(c_o=0.0, c_p=0.0),
    obc_single=q_exp(L_O), pdm_single=q_exp(L_P),
)
mc_hidden = mc_dynamic(c_o=0.0, c_p=0.0)
# coverage within the 48 h window: two toggle attempts
c = 0.90
cov48 = dict(c=c, random=1 - (1 - c) ** 2, systematic=c)

# importance (Fussell-Vesely on static exact, baseline with beta 0.05, c_x 0.95)
qi = static_q(c_x=0.95, beta=0.05)
Qi = exact_enum(qi)
fv = {}
for e in EVENTS:
    if qi[e] == 0:
        continue
    fv[e] = sum(math.prod(qi[x] for x in cs) for cs in MCS if e in cs) / Qi

# ---------------------------------------------------------------- rare-event error curve
def rare_err(q, n):
    ex = 1 - (1 - q) ** n
    return (n * q - ex) / ex


err_tab = {n: {q: rare_err(q, n) for q in (1e-3, 1e-2, 0.05, 0.1, 0.2)} for n in (2, 7, 18)}

# ---------------------------------------------------------------- problem answers
lw = FIT["reaction_wheel"] * 1e-9
rw = math.exp(-lw * T)
q_3of4 = 1 - sum(math.comb(4, k) * rw ** k * (1 - rw) ** (4 - k) for k in (3, 4))
b = 0.10
rwi = math.exp(-(1 - b) * lw * T)
q_3of4_ccf = 1 - sum(math.comb(4, k) * rwi ** k * (1 - rwi) ** (4 - k) for k in (3, 4)) * math.exp(-b * lw * T)
# 2-of-3 voting with p = 0.01: cut sets {AB, AC, BC}
p = 0.01
q23_exact = 3 * p ** 2 * (1 - p) + p ** 3
q23_rare = 3 * p ** 2

res = dict(T_h=T, top_window_h=TOP_H, lambdas_per_h=dict(X=L_X, O=L_O, P=L_P), dormant=D, baseline=base,
           groups=groups, sensitivity=sens, hidden_spf=hidden, mc_hidden=mc_hidden, coverage_48h=cov48,
           fussell_vesely=fv, Q_for_fv=Qi, rare_event_error=err_tab,
           problems=dict(q_3of4=q_3of4, q_3of4_beta010=q_3of4_ccf, q23_exact=q23_exact, q23_rare=q23_rare))

if "--json" in sys.argv and __name__ == "__main__":
    print(json.dumps(res, indent=1, default=str))
    sys.exit(0)

print(f"T = {T:.0f} h; top-event window {TOP_H:.0f} h")
print("minimal cut sets:", sorted((sorted(c) for c in MCS), key=lambda c: (len(c), c)))  # sorted: set order varies between runs
print("basic-event q at T:", {k: f"{v:.5g}" for k, v in q0.items()})
s = base["static"]
print(f"static (hot-spare) : rare {s['rare']:.6e}  MCUB {s['mcub']:.6e}  exact {s['exact']:.6e}  RBD {s['rbd']:.6e}"
      f"  |exact-RBD| {abs(s['exact']-s['rbd']):.1e}")
print(f"dynamic exact (cold spares, d={D}): {base['dynamic_exact']:.6e}; MC {mc_q:.6e} +/- {mc_se:.1e}")
print("group unreliabilities (cold):", {k: f"{v:.6e}" for k, v in groups.items()})
print("sensitivity:")
for r in sens:
    print(f"   beta {r['beta']:.2f} c_x {r['c_x']:.2f}: Q = {r['Q']:.5f}")
print("hidden SPF:", {k: f"{v:.5f}" for k, v in hidden.items()}, "MC both", mc_hidden)
print("coverage in 48 h:", cov48)
print(f"Fussell-Vesely (beta 0.05, c_x 0.95; Q = {Qi:.5f}):", {k: round(v, 3) for k, v in fv.items()})
print("rare-event relative error:", {n: {q: f"{e:.3%}" for q, e in d.items()} for n, d in err_tab.items()})
print(f"wheels 3-of-4 Q(3 y) = {q_3of4:.5f}; with beta 0.10: {q_3of4_ccf:.5f}")
print(f"2-of-3 p=0.01: exact {q23_exact:.6f}, rare {q23_rare:.6f}, rel err {(q23_rare-q23_exact)/q23_exact:.2%}")
print(f"ratios: static/dynamic {s['exact']/base['dynamic_exact']:.2f}; rare excess {(s['rare']-s['exact'])/s['exact']:.3%}; "
      f"MC dev {(mc_q-base['dynamic_exact'])/mc_se:+.1f} sigma; hidden/baseline {hidden['both']/base['dynamic_exact']:.1f}; "
      f"worst sens/baseline {sens[-1]['Q']/base['dynamic_exact']:.2f}; wheels CCF factor {q_3of4_ccf/q_3of4:.3f}")
q18 = 0.05
print(f"P6.7: rare {18*q18:.2f}, exact {1-(1-q18)**18:.3f}, err {(18*q18-(1-(1-q18)**18))/(1-(1-q18)**18):.1%}")
for seed in (1, 2, 3):
    RNG = np.random.default_rng(seed)
    qq, se = mc_dynamic()
    print(f"extra MC seed {seed}: {qq:.6e} +/- {se:.1e}")
