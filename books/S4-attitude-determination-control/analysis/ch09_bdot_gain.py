#!/usr/bin/env python3
"""Chapter 9, Fig 9.2: detumble time against B-dot gain, ensemble of initial
conditions, independent rigid-body model (ideal, noise-free B-dot), with the
planar 'locking' estimate of the optimum gain.

Ensemble: 8 initial conditions (random tumble axis at 14 deg/s, random
attitude, random orbit phase and Earth rotation angle; numpy seed 2026),
stowed inertia, rods 1.6 A m2, exit |w| < 0.5 deg/s held 30 s, cap 4 orbits.
Writes out/ch09_bdot_gain.json.
"""
import json, math
import numpy as np
import ch09_bdot as c

GAINS = (1e5, 2e5, 5e5, 1e6, 1.5e6, 2.5e6, 4e6)


def run(k, w0dir, q0, t0, h=0.5, tmax=4*c.P):
    I = c.I_STOW; Iinv = np.linalg.inv(I)
    q, w = q0.copy(), c.W0 * w0dir
    t, hold, Bprev = t0, 0.0, None
    while t - t0 < tmax:
        Bb = c.dcm(q) @ c.B_eci(t)
        Bdot = (Bb - Bprev) / h if Bprev is not None else -np.cross(w, Bb)
        Bprev = Bb
        mc = -k * Bdot
        mx = np.abs(mc).max()
        if mx > c.MMAX:
            mc *= c.MMAX / mx
        tau = np.cross(mc, Bb)
        f = lambda qq, ww: (c.qdot(qq, ww), Iinv @ (tau - np.cross(ww, I @ ww)))
        k1q, k1w = f(q, w); k2q, k2w = f(q+h/2*k1q, w+h/2*k1w)
        k3q, k3w = f(q+h/2*k2q, w+h/2*k2w); k4q, k4w = f(q+h*k3q, w+h*k3w)
        q = q + h/6*(k1q+2*k2q+2*k3q+k4q); q /= np.linalg.norm(q)
        w = w + h/6*(k1w+2*k2w+2*k3w+k4w)
        t += h
        hold = hold + h if np.linalg.norm(w) < c.W_EXIT else 0.0
        if hold >= c.HOLD:
            return t - t0
    return None


rng = np.random.default_rng(2026)
ics = []
for i in range(8):
    d = rng.normal(size=3); d /= np.linalg.norm(d)
    q = rng.normal(size=4); q /= np.linalg.norm(q)
    ics.append((d, q, rng.uniform(0, c.P), ))
res = {}
for k in GAINS:
    ts = [run(k, d, q, t0) for d, q, t0 in ics]
    ok = [x for x in ts if x is not None]
    res[str(k)] = dict(times=ts, mean=float(np.mean(ok)) if ok else None,
                       min=min(ok) if ok else None, max=max(ok) if ok else None,
                       n_fail=len(ts) - len(ok))
    print(f"k {k:.1e}: mean {res[str(k)]['mean']:.0f} s, range {res[str(k)]['min']:.0f}"
          f" .. {res[str(k)]['max']:.0f} s, not converged {res[str(k)]['n_fail']}/8")

# planar locking estimate: damping rate a = k B^2 / I, field sweep w_B ~ 2n
Brms = 39.0e-6
wB = 2 * c.N
for lab, Iax in (("I_max 0.180", 0.180), ("I_min 0.060", 0.060)):
    kopt = 2 * wB * Iax / Brms**2
    print(f"planar optimum k* = 2 w_B I / B^2 with {lab}: {kopt:.2e} A m2 (T/s)^-1")
    res[f"kopt_{Iax}"] = kopt
json.dump(res, open(c.HERE / "out" / "ch09_bdot_gain.json", "w"), indent=1)
