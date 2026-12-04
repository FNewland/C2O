#!/usr/bin/env python3
"""V2 Chapter 4 -- detumble time against initial tip-off rate (independent B-dot model).

A small rigid-body model written for this book (it does not import sim/ code):
  - circular orbit at the orbit.yaml altitude and inclination;
  - geomagnetic field as a centred dipole aligned with the Earth's axis
    (B0 = 3.12e-5 T at the equatorial surface) [ASSUMPTION: simplest field model;
    the simulator uses its own field model];
  - stowed inertia tensor from aocs.yaml mass_properties (equals the stowed box,
    S1 E-15); three magnetorquers saturating at aocs.yaml max_dipole_am2;
  - B-dot law m = -k dB/dt (body frame, finite difference at 1 Hz) with
    k = aocs.yaml bdot_gain_am2_per_tps; no sensor noise;
  - exit when |omega| < detumble_exit_rate_dps held for detumble_exit_hold_s.
Initial rates 2, 5, 10, 14 deg/s, eight random directions each (seeded).
Compared with the aocs.yaml note: 14 deg/s -> exit in 4322 s on the simulator.
Run: python3 ch04_detumble.py   (about one minute)
"""
import json
import math
import random
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
aocs = yaml.safe_load((CFG / "subsystems/aocs.yaml").read_text(encoding="utf-8"))
orb = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))

MU, RE = 398600.4418e9, 6378.137e3
B0 = 3.12e-5
I = aocs["mass_properties"]["inertia_kgm2"]
Ixx, Iyy, Izz = I[0][0], I[1][1], I[2][2]   # products of inertia < 2 % neglected
mmax = float(aocs["magnetorquers"]["max_dipole_am2"])
k = float(aocs["magnetorquers"]["bdot_gain_am2_per_tps"])  # PyYAML reads 5.0e5 as a string
w_exit = math.radians(aocs["control"]["transitions"]["detumble_exit_rate_dps"]) if "control" in aocs else math.radians(0.5)
hold = aocs["control"]["transitions"]["detumble_exit_hold_s"] if "control" in aocs else 30.0
r = RE + orb["altitude_km"] * 1e3
n = math.sqrt(MU / r ** 3)
inc = math.radians(orb["inclination_deg"])


def b_eci(t):
    u = n * t
    x, y, z = r * math.cos(u), r * math.sin(u) * math.cos(inc), r * math.sin(u) * math.sin(inc)
    rr = r
    # dipole moment along -Z (geographic north pole is a magnetic south pole)
    mx, my, mz = 0.0, 0.0, -1.0
    rdotm = (x * mx + y * my + z * mz) / rr
    c = B0 * (RE / rr) ** 3
    return (c * (3 * rdotm * x / rr - mx), c * (3 * rdotm * y / rr - my), c * (3 * rdotm * z / rr - mz))


def rot(q, v):
    """v_body = C(q) v_eci, q = (x, y, z, w) mapping ECI to body."""
    x, y, z, w = q
    vx, vy, vz = v
    # C = (w^2 - |e|^2) I + 2 e e^T - 2 w [e x]
    ee = x * vx + y * vy + z * vz
    s = w * w - (x * x + y * y + z * z)
    cx = y * vz - z * vy; cy = z * vx - x * vz; cz = x * vy - y * vx
    return (s * vx + 2 * ee * x - 2 * w * cx, s * vy + 2 * ee * y - 2 * w * cy, s * vz + 2 * ee * z - 2 * w * cz)


def deriv(q, w, tau):
    x, y, z, s = q
    wx, wy, wz = w
    dq = (0.5 * (s * wx - z * wy + y * wz), 0.5 * (z * wx + s * wy - x * wz),
          0.5 * (-y * wx + x * wy + s * wz), -0.5 * (x * wx + y * wy + z * wz))
    dw = ((tau[0] - (Izz - Iyy) * wy * wz) / Ixx, (tau[1] - (Ixx - Izz) * wz * wx) / Iyy,
          (tau[2] - (Iyy - Ixx) * wx * wy) / Izz)
    return dq, dw


def simulate(w0_dps, direction, t_max=6 * 3600, dt=0.5):
    w = tuple(math.radians(w0_dps) * d for d in direction)
    q = (0.0, 0.0, 0.0, 1.0)
    t, b_prev, m, t_below = 0.0, None, (0.0, 0.0, 0.0), 0.0
    while t < t_max:
        if abs(t - round(t)) < 1e-9:          # 1 Hz controller
            b = rot(q, b_eci(t))
            if b_prev is not None:
                bd = tuple((b[i] - b_prev[i]) for i in range(3))   # per 1 s
                m = tuple(max(-mmax, min(mmax, -k * bd[i])) for i in range(3))
            b_prev = b
            if math.sqrt(sum(c * c for c in w)) < w_exit:
                t_below += 1.0
                if t_below >= hold:
                    return t
            else:
                t_below = 0.0
        bb = rot(q, b_eci(t))
        tau = (m[1] * bb[2] - m[2] * bb[1], m[2] * bb[0] - m[0] * bb[2], m[0] * bb[1] - m[1] * bb[0])
        # RK4 (torque held over the step)
        k1q, k1w = deriv(q, w, tau)
        q2 = tuple(q[i] + 0.5 * dt * k1q[i] for i in range(4)); w2 = tuple(w[i] + 0.5 * dt * k1w[i] for i in range(3))
        k2q, k2w = deriv(q2, w2, tau)
        q3 = tuple(q[i] + 0.5 * dt * k2q[i] for i in range(4)); w3 = tuple(w[i] + 0.5 * dt * k2w[i] for i in range(3))
        k3q, k3w = deriv(q3, w3, tau)
        q4 = tuple(q[i] + dt * k3q[i] for i in range(4)); w4 = tuple(w[i] + dt * k3w[i] for i in range(3))
        k4q, k4w = deriv(q4, w4, tau)
        q = tuple(q[i] + dt / 6 * (k1q[i] + 2 * k2q[i] + 2 * k3q[i] + k4q[i]) for i in range(4))
        w = tuple(w[i] + dt / 6 * (k1w[i] + 2 * k2w[i] + 2 * k3w[i] + k4w[i]) for i in range(3))
        nq = math.sqrt(sum(c * c for c in q)); q = tuple(c / nq for c in q)
        t += dt
    return float("nan")


def main():
    rng = random.Random(20261201)
    dirs = []
    for _ in range(8):
        v = [rng.gauss(0, 1) for _ in range(3)]
        nv = math.sqrt(sum(c * c for c in v)); dirs.append(tuple(c / nv for c in v))
    T_orb = 2 * math.pi / n
    R = {"orbit_period_s": round(T_orb, 1), "rates": {}}
    # energy-based estimate: tau ~ k |B|^2 omega_perp -> time constant I/(k B^2) (aocs.yaml comment)
    Bm = B0 * (RE / r) ** 3 * math.sqrt(1 + 3 * 0.5)      # rms of dipole field over a polar orbit
    R["check_time_constant_s"] = round(Ixx / (k * Bm ** 2), 0)
    R["check_saturation_rate_dps"] = round(math.degrees(mmax / (k * Bm)), 2)
    for w0 in (2, 3.5, 5, 10, 14):
        ts = [simulate(w0, d) for d in dirs]
        ok = [x for x in ts if x == x]
        R["rates"][w0] = {"mean_s": round(sum(ok) / len(ok)), "min_s": round(min(ok)), "max_s": round(max(ok)),
                          "mean_orbits": round(sum(ok) / len(ok) / T_orb, 2), "converged": f"{len(ok)}/{len(ts)}"}
        print(w0, R["rates"][w0], flush=True)
    R["sim_reference_14dps_s"] = 4322
    (HERE / "ch04_detumble_results.json").write_text(json.dumps(R, indent=2))
    print(json.dumps(R, indent=2))


if __name__ == "__main__":
    main()
