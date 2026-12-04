#!/usr/bin/env python3
"""Chapter 9, WE9.3: sun acquisition with magnetorquers only (COARSE_SUN,
wheels not yet enabled, as before COM-004).

AOCSBasicModel via sim_harness; all four wheels disabled; COARSE_SUN
commanded from a post-detumble state: body rate 0.3 deg/s about a random
axis and a random attitude [ASSUMPTION: representative of the DETUMBLE exit
state, |w| < 0.5 deg/s], start in sunlight. Three orbits, four seeds,
beta = -20.8 deg. Law and gains: AOCSBasicModel._mag_sun_dipole with
aocs.yaml magnetorquers.coarse_sun_mag (kp 6e-5 N m, B-dot 1e6, kd 5e-3 N m s).
Records the true angle between +X and the Sun, eclipse flag and |w|.
Writes out/ch09_sim_csm.json.
"""
import json, math
import numpy as np
from sim_harness import make_model, Orbit, run, DEG, HERE

def one(seed):
    rng = np.random.default_rng(seed)
    m = make_model(seed=seed)
    o = Orbit(beta_deg=-20.8, phase0_deg=-100.0)     # phase 0 = ascending node; sunlit start
    s = m._state
    q = rng.normal(size=4); q /= np.linalg.norm(q)
    s.q_true = [float(x) for x in q]
    a = rng.normal(size=3); a /= np.linalg.norm(a)
    s.omega_true = [float(x) for x in 0.3 * DEG * a]
    s.active_wheels = [False] * 4
    m.handle_command({"command": "set_mode", "mode": 3})
    def rec(m, t, st):
        sb = m._true_sun_body()
        ang = math.degrees(math.acos(max(-1, min(1, float(sb[0])))))
        return (t, ang, bool(st.in_eclipse), math.degrees(np.linalg.norm(m._state.omega_true)),
                int(m._state.mode))
    rows, _ = run(m, o, 0.0, 3 * 5669.0, record=rec)
    first = next((r[0] for r in rows if r[1] < 15.0 and not r[2]), None)
    # sunlit statistics after first acquisition, excluding 15 min after each eclipse exit
    lit, last_exit, prev_ecl = [], -1e9, False
    reacq = []
    for r in rows:
        if prev_ecl and not r[2]:
            last_exit = r[0]
        prev_ecl = r[2]
        if first and r[0] > first and not r[2] and r[0] - last_exit > 900.0:
            lit.append(r[1])
    # reacquisition times after each eclipse exit
    exits = [rows[i][0] for i in range(1, len(rows)) if rows[i-1][2] and not rows[i][2]]
    for te in exits:
        t15 = next((r[0] for r in rows if r[0] >= te and r[1] < 15.0 and not r[2]), None)
        reacq.append(None if t15 is None else t15 - te)
    modes = sorted(set(r[4] for r in rows))
    out = dict(seed=seed, first_s=first, lit_mean=float(np.mean(lit)), lit_p95=float(np.percentile(lit, 95)),
               lit_max=float(np.max(lit)), reacq_s=reacq, w_peak=float(max(r[3] for r in rows)),
               modes=modes, trace=[(r[0], r[1], r[2], r[3]) for r in rows[::10]])
    print(f"seed {seed}: first <15 deg at {first} s; sunlit after settle mean {out['lit_mean']:.1f} deg,"
          f" 95th pct {out['lit_p95']:.1f}, max {out['lit_max']:.1f}; reacq after eclipse {reacq} s; "
          f"peak |w| {out['w_peak']:.2f} deg/s; modes {modes}")
    return out

res = [one(sd) for sd in (11, 12, 13, 14)]
json.dump(res, open(HERE / "out" / "ch09_sim_csm.json", "w"), indent=1)
