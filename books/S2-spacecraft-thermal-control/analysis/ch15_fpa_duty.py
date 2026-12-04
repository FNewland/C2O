"""S2 Chapter 15 -- WE15.2 imaging duty and FPA readiness in the hot case.

Cooler model (tcs_basic._fpa_achievable_lift_k, configured in tcs.yaml): Carnot-fraction machine
    Qc = eta P Tc / dT  and  Qc = UA dT + Q_load  =>  UA dT^2 + (Q_load + eta P) dT - eta P T_h = 0
with UA = C/tau = 100/120 W/K, eta = 0.23, P = 15 W, Q_load = 2 W while imaging; the sink T_h is the
payload (imager) node. Floor = T_sink - lift. The FPA holds the -15 C setpoint while floor <= -15 C and
is imaging-ready while floor <= -15 + 5 = -10 C (ready_band_above_k) and <= -3 C (imaging_max_c).

Network: ch13_netlib, nadir, beta -31.2 deg. Imaging block of d x period centred on orbit noon, with a
600 s pre-cool before it (cooler on, imager idle) [ASSUMPTION: rounds up the 579 s cool-down measured
in OBC_THERMAL_ANALYSIS.md 8.6]. Base load: OBC 6 W, receiver 1.5 W, AOCS 12 W, imager idle 2.4 W,
battery 0.7 W, thermostats active. Imaging adds 3.1 W on the imager and 15 W (cooler) on the structure.
Environment: simulator hot (1414/0.35/261), nominal, and Chapter 2's TM 90-min hot set (1407.6/0.321/244)
for the imager island, whose time constant is hours. Check case: d = 1 with the hot-case loads must reproduce
the simulator's imager +37.9 C and FPA +5.1 C (OBC_THERMAL_ANALYSIS.md 8.1).
Output ch15_fpa_duty.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

import ch13_netlib as nl

HERE = Path(__file__).resolve().parent
UA = nl.TCS["zones"][0]["capacitance_j_per_c"] / nl.TCS["zones"][0]["time_constant_s"]
ETA_P = nl.TCS["fpa_cooler_carnot_fraction"] * nl.TCS["fpa_cooler_power_w"]
Q_IMG = nl.TCS["fpa_imaging_load_w"]
SET = nl.TCS["fpa_envelope"]["setpoint_default_c"]
READY = SET + nl.TCS["fpa_envelope"]["ready_band_above_k"]
PRECOOL = 600.0


def lift(sink_c, q):
    th = sink_c + nl.K0
    b = q + ETA_P
    return (math.sqrt(b * b + 4 * UA * ETA_P * th) - b) / (2 * UA)


def floor(sink_c, q=Q_IMG):
    return sink_c - lift(sink_c, q)


sink_hold = brentq(lambda s: floor(s) - SET, -40, 60)
sink_ready = brentq(lambda s: floor(s) - READY, -40, 80)
net = nl.load_network()
N = 720
ip, ist = net.idx["payload"], net.idx["structure"]


def run(d, env, hotloads=False):
    q, ea, lit = nl.env_loads(net, -31.2, nl.ENV[env], n_phase=N)
    u = np.linspace(0, 2 * math.pi, N, endpoint=False)
    ph = np.where(u > math.pi, u - 2 * math.pi, u)         # -pi..pi, 0 = orbit noon
    half = math.pi * d
    img = np.abs(ph) <= half if d < 1 else np.ones(N, bool)
    pre = (ph < -half) & (ph >= -half - 2 * math.pi * PRECOOL / nl.PERIOD_S) if d < 1 else np.zeros(N, bool)
    if hotloads:
        P0 = nl.case_power(net, "hot")
        Ptab = np.tile(P0, (N, 1))
    else:
        P0 = nl.case_power(net, "nominal")
        Ptab = np.tile(P0, (N, 1))
        Ptab[img, ip] += nl.EPS["payload_power_w"] - nl.EPS["payload_standby_power_w"]
        Ptab[img | pre, ist] += nl.EPS["fpa_cooler_power_w"]
    r = nl.transient(net, q, ea, Ptab, n_orbits=16, heaters=[nl.HEATERS["battery"], nl.HEATERS["obc"]],
                     T_init=295.0)
    Tp = r["T"][:, ip] - nl.K0
    Tp_img = Tp[img]
    fl = np.array([floor(t) for t in Tp_img])
    return {"d": d, "payload_max_img_C": float(Tp_img.max()), "payload_mean_C": float(Tp.mean()),
            "floor_max_C": float(fl.max()), "fpa_max_C": float(max(SET, fl.max())),
            "holds_setpoint": bool(fl.max() <= SET), "ready": bool(fl.max() <= READY),
            "structure_mean_C": float((r["T"][:, ist] - nl.K0).mean()),
            "P_mean_W": float(Ptab.mean(axis=0).sum())}


check = run(1.0, "hot", hotloads=True)
sweep = {}
for env in ("hot", "nominal", "tm90_hot"):
    sweep[env] = [run(d, env) for d in (0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)]


def d_max(rows, key):
    ok = [r["d"] for r in rows if r[key]]
    return max(ok) if ok else 0.0


def refine(env, key):
    """Bisection on d between the last passing and first failing sweep points (8 halvings)."""
    lo = d_max(sweep[env], key)
    hi = min([r["d"] for r in sweep[env] if not r[key] and r["d"] > lo] or [1.0])
    for _ in range(8):
        mid = 0.5 * (lo + hi)
        if run(mid, env)[key]:
            lo = mid
        else:
            hi = mid
    return lo


lims = {f"{env}_{key}": refine(env, key) for env in ("hot", "nominal", "tm90_hot") for key in ("holds_setpoint", "ready")}
lo = lims["hot_holds_setpoint"]
out = {"UA": UA, "eta_P": ETA_P, "sink_max_hold_C": sink_hold, "sink_max_ready_C": sink_ready,
       "floor_at_sink_12C_idle": floor(12.0, 0.0), "floor_at_sink_12C_img": floor(12.0),
       "check_d1_hotloads": check, "sweep": sweep,
       "hot_dmax_hold": lims["hot_holds_setpoint"], "hot_dmax_ready": lims["hot_ready"],
       "nominal_dmax_hold": lims["nominal_holds_setpoint"], "nominal_dmax_ready": lims["nominal_ready"],
       "tm90_dmax_hold": lims["tm90_hot_holds_setpoint"], "tm90_dmax_ready": lims["tm90_hot_ready"],
       "period_min": nl.PERIOD_S / 60}
(HERE / "ch15_fpa_duty.json").write_text(json.dumps(out, indent=1))
print({k: v for k, v in out.items() if k != "sweep"})
for env in sweep:
    for r in sweep[env]:
        print(env, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
