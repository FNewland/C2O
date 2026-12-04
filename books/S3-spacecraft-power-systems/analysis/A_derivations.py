#!/usr/bin/env python3
"""S3 Appendix A -- numerical checks of the derivations collected in the appendix.

A.1 cylindrical eclipse fraction: closed form against a point-by-point shadow test along
    the orbit (beta -30.66 deg and 0 deg).
A.2 conical shadow: umbra and total-shadow fractions bracket the cylindrical value (ch02).
A.3 orbit-average projected area per face group: closed form against quadrature (ch02).
A.4 single-diode model: explicit Lambert-W solution against bracketed root finding (ch05 cell).
A.5 buck converter inductor ripple: closed form against a piecewise-linear time simulation
    at the ch09 OP1 operating point.
A.6 equivalent-circuit step response: analytic R0 + RC response against explicit Euler
    integration with 1 s and 10 s steps.
A.7 rainflow cycle counting (three-point method): a sine limiting case, a hand-counted
    sequence, and the simulator's nominal and unshed worst-profile SoC traces, with Miner
    damage from the D1 cycle-life fit N = 618 DoD^-1.88.
Outputs: out/A_derivations.json, .log
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import lambertw

import ch02_geometry as g
import ch05_cell_model as cm

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
out = {}
lines = []


def rec(k, v, unit="", note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    s = f"{k:<40s} {v:.8g} {unit} {note}"
    print(s)
    lines.append(s)


# A.1
def f_numeric(beta_deg, n=400000):
    b = math.radians(beta_deg)
    phi = 2 * math.pi * (np.arange(n) + 0.5) / n
    # orbit frame: sun direction s = (cos b, 0, sin b); position r = a (cos phi, sin phi, 0)
    rx, ry = g.A_KM * np.cos(phi), g.A_KM * np.sin(phi)
    dot = rx * math.cos(b)
    perp2 = rx ** 2 + ry ** 2 - dot ** 2
    shadow = (dot < 0) & (perp2 < g.RE_EQ ** 2)
    return shadow.mean()


for bd in (-30.66, 0.0):
    fc = g.eclipse_fraction_cyl(math.radians(bd))
    fn = f_numeric(bd)
    rec(f"A1_f_closed_beta{bd:g}", fc); rec(f"A1_f_numeric_beta{bd:g}", fn); rec(f"A1_diff_beta{bd:g}", fc - fn)
# A.2
u, tot, rho, alpha = g.conical_shadow(-30.66)
rec("A2_umbra", u); rec("A2_total", tot); rec("A2_cyl", g.eclipse_fraction_cyl(math.radians(-30.66)))
# A.3
for bd, f in ((-30.66, 0.35756), (-20.62, 0.36977)):
    c = g.gen_closed(bd, f, g.K_EOL)["total"]; q = g.gen_numeric(bd, f, g.K_EOL, n=200000)
    rec(f"A3_closed_beta{bd:g}", c, "W"); rec(f"A3_quad_beta{bd:g}", q, "W"); rec(f"A3_rel_diff_beta{bd:g}", c / q - 1)
# A.4
c = cm.cell_at(28.0)
Vt = c.Vt * c.n
maxd = 0.0
for V in np.linspace(0, c.pts[1], 271):
    I1 = c.current(V)
    # Lambert-W explicit form (Jain & Kapoor form of the single-diode equation)
    x = c.Rs * c.I0 * c.Rsh / (Vt * (c.Rs + c.Rsh)) * math.exp(c.Rsh * (c.Rs * (c.IL + c.I0) + V) / (Vt * (c.Rs + c.Rsh)))
    I2 = (c.Rsh * (c.IL + c.I0) - V) / (c.Rs + c.Rsh) - Vt / c.Rs * np.real(lambertw(x))
    maxd = max(maxd, abs(I1 - I2))
rec("A4_max_abs_diff_A", maxd, "A", "271 voltages, 0 to Voc")
# A.5 buck ripple at ch09 OP1 (N9.15: Pout 16.58 W, Iout 0.553 A, D 0.767; L 291.7 uH, 150 kHz)
L, fs = 291.7e-6, 150e3
D = 0.767
Vo = 16.58 / 0.553
Vin = Vo / D
dI_closed = Vo * (1 - D) / (L * fs)
# time simulation of one period with ideal switch
Ts = 1 / fs; n = 20000; dt = Ts / n
i = 0.0; imin = imax = 0.0
for k in range(n):
    v_L = (Vin - Vo) if (k * dt) < D * Ts else -Vo
    i += v_L / L * dt
    imin, imax = min(imin, i), max(imax, i)
rec("A5_Vout_V", Vo, "V"); rec("A5_ripple_closed_A", dI_closed, "A"); rec("A5_ripple_sim_A", imax - imin, "A")
# A.6 ECM step response
I_s, R0, R1, tau = -0.8, 0.32, 0.08, 300.0
tt = np.arange(0, 1801)
v_an = I_s * (R0 + R1 * (1 - np.exp(-tt / tau)))
for dts in (1.0, 10.0):
    vrc = 0.0; err = 0.0
    for k in range(int(1800 / dts) + 1):
        t = k * dts
        err = max(err, abs(I_s * R0 + vrc - I_s * (R0 + R1 * (1 - math.exp(-t / tau)))))
        vrc += dts * (I_s * R1 - vrc) / tau
    rec(f"A6_euler_max_err_dt{dts:g}_mV", 1e3 * err, "mV")
rec("A6_final_value_V", v_an[-1], "V", "I (R0 + R1 (1 - e^-6))")


# A.7 rainflow
def turning_points(x):
    x = np.asarray(x, float)
    tp = [x[0]]
    for k in range(1, len(x) - 1):
        if (x[k] - x[k - 1]) * (x[k + 1] - x[k]) < 0:
            tp.append(x[k])
    tp.append(x[-1])
    return tp


def rainflow(x):
    """Three-point rainflow counting; returns list of (range, count) with count 1 or 0.5."""
    stack, cycles = [], []
    for p in turning_points(x):
        stack.append(p)
        while len(stack) >= 3:
            X = abs(stack[-1] - stack[-2]); Y = abs(stack[-2] - stack[-3])
            if X < Y:
                break
            if len(stack) == 3:
                cycles.append((Y, 0.5)); stack.pop(0)
            else:
                cycles.append((Y, 1.0)); last = stack.pop(); stack.pop(); stack.pop(); stack.append(last)
    for k in range(len(stack) - 1):
        cycles.append((abs(stack[k + 1] - stack[k]), 0.5))
    return cycles


sine = 50 + 5 * np.sin(2 * math.pi * np.arange(0, 10.0001, 0.001))
cs = rainflow(sine)
full = sum(c for r, c in cs if abs(r - 10) < 1e-3)
rec("A7_sine_cycles_range10", full, "", "10 periods from the mean: expect 9.5 full cycles of range 10 plus two half cycles of range 5")
hand = rainflow([0, 5, 1, 4, 0])
rec("A7_hand_n", len(hand)); rec("A7_hand_full_range", next(r for r, c in hand if c == 1.0))
runs = json.loads((OUT / "ch13_sim_runs.json").read_text())
for prof in ("nominal", "worst"):
    socs = np.array(runs[prof]["trace"]["soc"])
    if prof == "worst":
        socs = socs[: int(6 * runs["period_s"] / runs["dt_s"])]     # first 6 orbits, before deep discharge
    cyc = rainflow(socs)
    big = [(r, c) for r, c in cyc if r >= 1.0]
    dmg = sum(c / (618 * (r / 100) ** -1.88) for r, c in cyc if r > 0.05)
    nfull = sum(c for r, c in big)
    rec(f"A7_{prof}_cycles_ge1pt", nfull, "", "counted cycles of range >= 1 SoC point")
    rec(f"A7_{prof}_mean_range_ge1pt", sum(r * c for r, c in big) / max(nfull, 1e-9), "points")
    rec(f"A7_{prof}_damage_per_orbit", dmg / (len(socs) * runs["dt_s"] / runs["period_s"]), "", "Miner sum per orbit")
rec("A7_damage_per_orbit_one_13pct_cycle", 1 / (618 * 0.1334 ** -1.88), "", "H5.5: 1/27 285")

(OUT / "A_derivations.json").write_text(json.dumps(out, indent=1))
(OUT / "A_derivations.log").write_text("\n".join(lines) + "\n")
