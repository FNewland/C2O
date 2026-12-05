"""Manoeuvre planning from an orbit-determination solution and the hand-off file for tool T9
``dvbud`` (books/S5 Chapters 8 and 9).

P1 scope: in-plane semi-major-axis corrections of a near-circular orbit.

* Mean semi-major axis from the estimated state: the average of the osculating a over one
  orbit of the J2 model (books/S5 P8.3: 6868.94 km against Brouwer 6868.88 km).
* Along-track impulse for a change of a: Delta-a = 2 a Delta-v / v (Gauss, first order;
  books/S5 F1: 2 a Delta-v / v = 1533.9 m for 0.85 m/s). A two-burn split half an orbit apart
  (small Hohmann transfer) keeps the orbit circular; both burns carry Delta-v / 2.
* Delta-v uncertainty from the OD covariance: the semi-major-axis variance from the energy
  partials da/dx = (2 a^2 / r^3) r^T, (2 a^2 / mu) v^T, mapped to sigma_dv = v sigma_a / (2 a).

The hand-off file (schema ``c2o.gnc_lab.manoeuvre_handoff/1``) lists each burn with its
epoch offset, direction (RIC), Delta-v, 1-sigma and basis, in SI. ``dvbud_case`` also writes the
same burns as a T9 ``dvbud`` blow-down case (``c2o.dvbud.blowdown/1``: ``sequence`` with the burns
in order from the loaded propellant, and ``burn_times``), which ``c2o-dvbud run`` reads directly.
Propellant, Isp and burn durations are T9's job and are not computed here. EOSAT-1's iodine
thruster delivers at most 0.078 m/s per 20 min arc, so its cases pass ``max_burn`` and the plan
becomes a train of arcs.
"""
from __future__ import annotations

import math
from datetime import datetime

import numpy as np

from . import od

HANDOFF_SCHEMA = "c2o.gnc_lab.manoeuvre_handoff/1"


def dv_for_da(a: float, da: float, mu: float = od.MU) -> float:
    """Total along-track Delta-v (m/s) that changes a circular orbit's a by ``da`` (m)."""
    v = math.sqrt(mu / a)
    return v * da / (2.0 * a)


def da_for_dv(a: float, dv: float, mu: float = od.MU) -> float:
    v = math.sqrt(mu / a)
    return 2.0 * a * dv / v


def hohmann_dv(a1: float, a2: float, mu: float = od.MU) -> tuple[float, float]:
    """Exact two-impulse Hohmann Delta-vs between circular orbits (independent route)."""
    at = 0.5 * (a1 + a2)
    v1, v2 = math.sqrt(mu / a1), math.sqrt(mu / a2)
    dv1 = math.sqrt(mu * (2 / a1 - 1 / at)) - v1
    dv2 = v2 - math.sqrt(mu * (2 / a2 - 1 / at))
    return dv1, dv2


def sigma_a(x, P) -> float:
    """1-sigma of the osculating semi-major axis from a 6 x 6 state covariance."""
    r = np.asarray(x[:3], float)
    v = np.asarray(x[3:6], float)
    a = od.semi_major_axis(x)
    rn = float(np.linalg.norm(r))
    g = np.concatenate([2 * a * a / rn ** 3 * r, 2 * a * a / od.MU * v])
    return math.sqrt(float(g @ np.asarray(P)[:6, :6] @ g))


def plan_sma_correction(x_est, P_est, target_mean_a: float, zonals: int = 2,
                        first_burn_s: float = 0.0, name: str = "SMA correction",
                        max_burn_dv: float | None = None) -> dict:
    """Along-track plan from an OD solution to a target mean semi-major axis.

    Without ``max_burn_dv`` the plan is the two-burn small Hohmann transfer. With it (a low-thrust
    system whose firing per orbit is bounded, e.g. EOSAT-1's 0.078 m/s iodine arc) the same total
    is split into an even number of equal burns no larger than the limit, half an orbit apart,
    so the eccentricity contributions of successive burns cancel in pairs.
    """
    a_mean = od.mean_semi_major_axis(x_est, zonals)
    da = target_mean_a - a_mean
    dv = dv_for_da(a_mean, da)
    sa = sigma_a(x_est, P_est)
    s_dv = math.sqrt(od.MU / a_mean) * sa / (2 * a_mean)
    T = 2 * math.pi * math.sqrt(a_mean ** 3 / od.MU)
    direction = [0.0, 1.0 if dv >= 0 else -1.0, 0.0]
    n = 2
    if max_burn_dv is not None:
        if max_burn_dv <= 0:
            raise ValueError("max_burn_dv must be > 0")
        n = max(2, math.ceil(abs(dv) / max_burn_dv - 1e-12))
        n += n % 2
    basis = ("Delta-a = 2 a Delta-v / v, half at each burn, half an orbit apart" if n == 2 else
             f"Delta-a = 2 a Delta-v / v in {n} equal burns of at most {max_burn_dv:g} m/s, half an orbit apart")
    burns = [{"name": f"{name} burn {k + 1}", "type": "along_track",
              "epoch_offset_s": first_burn_s + k * T / 2, "delta_v_m_s": abs(dv) / n,
              "direction_ric": direction, "sigma_delta_v_m_s": s_dv / n,
              "basis": basis if k == 0 else ("second impulse of the small Hohmann transfer" if n == 2 else basis)}
             for k in range(n)]
    h1, h2 = hohmann_dv(a_mean, a_mean + da) if abs(da) > 0 else (0.0, 0.0)
    return {"mean_a_m": a_mean, "target_mean_a_m": target_mean_a, "delta_a_m": da,
            "sigma_a_m": sa, "delta_v_total_m_s": abs(dv), "sigma_delta_v_m_s": s_dv,
            "hohmann_check_m_s": abs(h1) + abs(h2), "period_s": T, "burns": burns}


def handoff_document(plan: dict, spacecraft: str = "EOSAT-1", epoch: datetime | str | None = None,
                     od_source: str = "", tool_version: str = "") -> dict:
    """The YAML mapping written for T9 ``dvbud``."""
    return {"schema": HANDOFF_SCHEMA, "spacecraft": spacecraft,
            "epoch": str(epoch) if epoch is not None else None,
            "producer": f"c2o_gnc_lab {tool_version}".strip(), "consumer": "dvbud (T9)",
            "orbit_estimate": {"mean_a_m": plan["mean_a_m"], "sigma_a_m": plan["sigma_a_m"],
                               "source": od_source},
            "target": {"mean_a_m": plan["target_mean_a_m"]},
            "manoeuvres": plan["burns"],
            "delta_v_total_m_s": plan["delta_v_total_m_s"],
            "note": "In-plane burns planned as impulses at the arc midpoints; propellant, Isp, "
                    "firing time and finite-burn (arc) losses are computed by dvbud for the "
                    "propulsion system of prop.yaml. Directions are radial, in-track, cross-track "
                    "unit vectors at each burn."}


def dvbud_case(plan: dict, propulsion: str = "eosat1", start_propellant: str | None = None,
               title: str | None = None) -> dict:
    """A T9 ``dvbud`` case for the planned burns (schema ``c2o.dvbud.blowdown/1``, which also
    runs the constant-thrust electric system prop.yaml carries since 2026-12)."""
    seq: dict = {"burns": [{"dv": f"{b['delta_v_m_s']:.6g} m/s"} for b in plan["burns"]]}
    if start_propellant:
        seq["start_propellant"] = start_propellant
    return {"schema": "c2o.dvbud.blowdown/1",
            "title": title or "Burns planned by c2o_gnc_lab (semi-major-axis correction)",
            "propulsion": propulsion, "sequence": seq,
            "burn_times": [{"name": b["name"], "dv": f"{b['delta_v_m_s']:.6g} m/s"} for b in plan["burns"]]}
