#!/usr/bin/env python3
"""Chapter 10: closed-loop checks in the EOSAT-1 simulator (AOCSBasicModel).

Cases (each from a model settled 1200 s in NOMINAL, ST1 powered, beta -20.8):
  kick   rate impulse of 0.05 deg/s about body Y; error about Y recorded at
         1 s; damping ratio from the ratio of the first two opposite peaks
         and frequency from the peak spacing.
  noff   the orbit-rate feed-forward removed (reference rate returned as zero
         by wrapping _compute_reference at run time; no file edited); mean
         pitch error over the last 600 s against the analytic zeta n / wn.
  acq    the body turned 120 deg about X off the nadir reference with zero
         rate; peak |w|, time to < 1 deg and < 0.1 deg; emergency 2 deg/s.
  slew   30 deg slew about Y at 0.5 deg/s (as test_slew_30deg).
  fine4 / fine3  FINE_POINT for 3000 s on four wheels, then on three wheels
         (wheel 4 disabled); total error mean, max; per-axis error vectors
         stored for Chapter 11 (RPE windows).
Writes out/ch10_sim.json.
"""
import json, math
import numpy as np
from sim_harness import make_model, Orbit, run, DEG, HERE, att

def settled(seed=5, t=1200.0, beta=-20.8):
    m = make_model(seed=seed)
    o = Orbit(beta_deg=beta, phase0_deg=-60.0)
    m.handle_command({"command": "st_power", "unit": 1, "on": True})
    m.handle_command({"command": "set_mode", "mode": 4})
    run(m, o, 0.0, t)
    return m, o, t

def errvec(m):
    s = m._state
    return att.quat_error_vec(np.asarray(s.q_ref, float), np.asarray(s.q_true, float)) / DEG

res = {}
# ---- kick
m, o, t0 = settled()
pre, _ = run(m, o, t0, t0 + 200, record=lambda m, t, st: errvec(m)[1])
bias = float(np.mean(pre))
s = m._state
w = list(s.omega_true); w[1] += 0.05 * DEG; s.omega_true = w
rows, _ = run(m, o, t0 + 200, t0 + 600, record=lambda m, t, st: (t - t0 - 200, errvec(m)[1] - bias))
tt = np.array([r[0] for r in rows]); ee = np.array([r[1] for r in rows])
i1 = int(np.argmax(np.abs(ee[:150]))); s1 = np.sign(ee[i1])
i2 = i1 + 5 + int(np.argmax(-s1 * ee[i1 + 5:i1 + 200]))
ratio = abs(ee[i2] / ee[i1])
ln = math.log(1 / ratio)
zeta_m = ln / math.sqrt(math.pi ** 2 + ln ** 2)
wd = math.pi / (tt[i2] - tt[i1])
wn_m = wd / math.sqrt(1 - zeta_m ** 2)
print(f"kick: first peak {ee[i1]:.4f} deg at {tt[i1]:.0f} s, second {ee[i2]:.4f} deg at {tt[i2]:.0f} s; "
      f"ratio {ratio:.3f} -> zeta {zeta_m:.3f}, w_n {wn_m:.4f} rad/s (pre-kick Y offset {bias:.4f} deg)")
res["kick"] = dict(p1=float(ee[i1]), t1=float(tt[i1]), p2=float(ee[i2]), t2=float(tt[i2]), ratio=ratio,
                   zeta=zeta_m, wn=wn_m, bias=bias, trace=[(float(a), float(b)) for a, b in zip(tt, ee)])
# ---- no feed-forward
m, o, t0 = settled()
orig = m._compute_reference
def no_ff(s, mode, dt=0.0):
    q, w = orig(s, mode, dt)
    return q, np.zeros(3)
m._compute_reference = no_ff
rows, _ = run(m, o, t0, t0 + 1500, record=lambda m, t, st: errvec(m))
ev = np.array(rows[-600:])
print(f"no FF: mean error X {ev[:,0].mean():.3f} Y {ev[:,1].mean():.3f} Z {ev[:,2].mean():.3f} deg; "
      f"|mean| {np.linalg.norm(ev.mean(0)):.3f} deg")
m2, o2, _ = settled()
rows2, _ = run(m2, o2, t0, t0 + 600, record=lambda m, t, st: errvec(m))
ev2 = np.array(rows2)
print(f"with FF: mean error X {ev2[:,0].mean():.4f} Y {ev2[:,1].mean():.4f} Z {ev2[:,2].mean():.4f} deg; "
      f"mean total {np.mean(np.linalg.norm(ev2,axis=1)):.4f} deg, max {np.max(np.linalg.norm(ev2,axis=1)):.4f}")
res["noff"] = dict(mean=ev.mean(0).tolist(), ff_mean=ev2.mean(0).tolist(),
                   ff_tot_mean=float(np.mean(np.linalg.norm(ev2, axis=1))),
                   ff_tot_max=float(np.max(np.linalg.norm(ev2, axis=1))))
# ---- 120 deg acquisition
m, o, t0 = settled()
s = m._state
qoff = np.array([math.sin(math.radians(60)), 0, 0, math.cos(math.radians(60))])
s.q_true = [float(x) for x in att.quat_mult(np.asarray(s.q_true, float), qoff)]
m._ekf.init_from_quat(np.asarray(s.q_true, float), math.radians(0.01))
rows, _ = run(m, o, t0, t0 + 900, record=lambda m, t, st: (t - t0, float(m._state.att_error),
              math.degrees(float(np.linalg.norm(np.asarray(m._state.omega_true) - np.asarray(m._state.omega_ref)))),
              int(m._state.mode)))
wpk = max(r[2] for r in rows)
t1 = next((r[0] for r in rows if r[1] < 1.0), None)
t01 = next((r[0] for r in rows if r[1] < 0.1), None)
print(f"acq 120 deg: peak relative rate {wpk:.3f} deg/s; < 1 deg at {t1} s; < 0.1 deg at {t01} s; "
      f"modes {sorted(set(r[3] for r in rows))}")
res["acq"] = dict(w_peak=wpk, t1=t1, t01=t01, trace=[r[:3] for r in rows[::5]])
# ---- 30 deg slew
m, o, t0 = settled()
s = m._state
q0 = np.asarray(s.q_true, float)
qt = att.quat_mult(q0, np.array([0, math.sin(math.radians(15)), 0, math.cos(math.radians(15))]))
m.handle_command({"command": "slew_to_quaternion", "quaternion": [float(x) for x in qt], "rate_dps": 0.5})
rows, _ = run(m, o, t0, t0 + 400, record=lambda m, t, st: (t - t0, att.quat_angle_deg(np.asarray(m._state.q_true), qt),
              math.degrees(float(np.linalg.norm(m._state.omega_true))), int(m._state.mode),
              max(abs(x) for x in m._state.tau_wheel)))
tdone = next((r[0] for r in rows if r[3] != 6), None)
print(f"slew 30 deg: back in mode {rows[-1][3]} at {tdone} s; peak |w| {max(r[2] for r in rows):.3f} deg/s; "
      f"peak wheel torque {max(r[4] for r in rows)*1e6:.1f} uN m")
res["slew"] = dict(t_done=tdone, w_peak=max(r[2] for r in rows), tau_peak=max(r[4] for r in rows),
                   trace=[r[:3] for r in rows])
# ---- FINE four and three wheels
def fine(n3=False, seed=5, T=3000):
    m, o, t0 = settled(seed=seed)
    if n3:                      # wheel 4 off in NOMINAL; let it spin down first
        m._state.active_wheels = [True, True, True, False]
    run(m, o, t0, t0 + 600)
    t0 += 300
    r = m.handle_command({"command": "set_mode", "mode": 5})
    rows, _ = run(m, o, t0 + 300, t0 + 300 + T, record=lambda m, t, st: (
        t, float(m._state.att_error), errvec(m).tolist(), int(m._state.mode),
        bool(m._state.fine_degraded), bool(st.in_eclipse)))
    fr = [x for x in rows if x[3] == 5]
    tot = np.array([x[1] for x in fr])
    out = dict(accepted=r.get("success"), n_fine=len(fr), mean=float(tot.mean()), max=float(tot.max()),
               p99=float(np.percentile(tot, 99)), degraded=any(x[4] for x in fr),
               modes=sorted(set(x[3] for x in rows)),
               ev=[x[2] for x in rows], mode_tr=[x[3] for x in rows], ecl=[x[5] for x in rows])
    print(f"FINE {'3' if n3 else '4'} wheels: accepted {r.get('success')}, {len(fr)} s in FINE; "
          f"total error mean {out['mean']:.4f} deg, 99th {out['p99']:.4f}, max {out['max']:.4f}; "
          f"degraded flag {out['degraded']}; modes seen {out['modes']}")
    return out
res["fine4"] = fine(False)
res["fine3"] = fine(True)
# ---- wheel lost while in FINE (transient)
m, o, t0 = settled()
run(m, o, t0, t0 + 300)
m.handle_command({"command": "set_mode", "mode": 5})
run(m, o, t0 + 300, t0 + 600)
h4 = m._state.h_wheel[3]
m._state.active_wheels = [True, True, True, False]
rows, _ = run(m, o, t0 + 600, t0 + 1200, record=lambda m, t, st: (t - t0 - 600, float(m._state.att_error),
              int(m._state.mode), float(m._state.rw_speed[3])))
pk = max(rows, key=lambda r: r[1])
back = next((r[0] for r in rows if r[0] > pk[0] and r[1] < 0.05), None)
print(f"wheel 4 lost in FINE: its momentum {h4*1e3:.2f} mN m s; peak error {pk[1]:.3f} deg at {pk[0]:.0f} s; "
      f"back under 0.05 deg at {back} s; modes {sorted(set(r[2] for r in rows))}")
res["wloss"] = dict(h4=h4, peak=pk[1], t_peak=pk[0], back=back, trace=[r[:2] for r in rows])
json.dump(res, open(HERE / "out" / "ch10_sim.json", "w"))
