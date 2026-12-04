#!/usr/bin/env python3
"""Chapter 9, WE9.1-9.2: B-dot detumble in the EOSAT-1 simulator.

Runs AOCSBasicModel (via sim_harness) in DETUMBLE from a 14 deg/s tumble
split equally over the body axes [ASSUMPTION, as NUMBERS.md H6], at
k = 5e5 (configured), 1.5e6 and 4e6 A m2 (T/s)^-1, three seeds and two
initial orbit phases each. Records the time at which the model leaves
DETUMBLE (exit guard |w| < 0.5 deg/s held 30 s, from the gyro-based rate
estimate), the mean rod dipole and a rate trace for the configured gain.
Writes out/ch09_sim_bdot.json.
"""
import json, math
import numpy as np
from sim_harness import make_model, Orbit, run, DEG, HERE

def one(k, seed, phase0, tmax=4*5669.0, trace=False):
    m = make_model({"magnetorquers.bdot_gain_am2_per_tps": k}, seed=seed)
    o = Orbit(phase0_deg=phase0, gmst0_deg=37.0 * seed)
    s = m._state
    s.omega_true = [14.0 * DEG / math.sqrt(3)] * 3
    m.handle_command({"command": "set_mode", "mode": 2})
    mags = []
    def rec(m, t, st):
        s = m._state
        mags.append(math.sqrt(s.mtq_x_duty**2 + s.mtq_y_duty**2 + s.mtq_z_duty**2) * 1.6)
        return (t, math.degrees(np.linalg.norm(s.omega_true)), s.mode)
    rows, t = run(m, o, 0.0, tmax, record=rec, stop=lambda m, t: m._state.mode != 2)
    t_exit = t if m._state.mode != 2 else None
    out = dict(k=k, seed=seed, phase0=phase0, t_exit=t_exit, m_mean=float(np.mean(mags)))
    if trace:
        out["trace"] = [(r[0], r[1]) for r in rows[::10]]
    return out

res = []
for k in (5e5, 1.5e6, 4e6):
    for seed in (1, 2, 3):
        for ph in (0.0, 90.0):
            r = one(k, seed, ph, trace=(seed == 1 and ph == 0.0 and k == 5e5))
            res.append(r)
            print(f"k {k:.1e} seed {seed} phase {ph:5.1f}: exit "
                  f"{r['t_exit']} s, mean |m| {r['m_mean']:.2f} A m2")
summary = {}
for k in (5e5, 1.5e6, 4e6):
    ts = [r["t_exit"] for r in res if r["k"] == k]
    ok = [x for x in ts if x is not None]
    summary[str(k)] = dict(n=len(ts), n_exit=len(ok),
                           mean=float(np.mean(ok)) if ok else None,
                           min=min(ok) if ok else None, max=max(ok) if ok else None)
    print(f"k {k:.1e}: {len(ok)}/{len(ts)} exited; mean {summary[str(k)]['mean']}, "
          f"range {summary[str(k)]['min']} .. {summary[str(k)]['max']} s")
json.dump(dict(runs=res, summary=summary), open(HERE / "out" / "ch09_sim_bdot.json", "w"), indent=1)
