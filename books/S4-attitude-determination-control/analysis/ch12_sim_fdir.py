#!/usr/bin/env python3
"""Chapter 12: mode-management and fault cases in the EOSAT-1 simulator.

  acq     NOMINAL re-acquisition from 120, 166 (the nadir error left by a
          2631 s DESAT, Chapter 9) and 175 deg: time until att_error < 5 deg,
          against the 420 s persistence of FDIR rule aocs.att_error > 5.
  mag     magnetometer failure (inject_failure('mag_failure')):
            (a) DETUMBLE from 3 deg/s, 1500 s: rate history;
            (b) DESAT commanded with 20 mN m s loaded: is it refused, does
                the momentum fall?
            (c) COARSE_SUN on wheels with no star tracker, 1 orbit: sun error.
  st45    ST1 sun exclusion raised to 45 deg [EXTENSION E4] by setting the
          module constant at run time (no file edited); FINE commanded, two
          orbits at beta -20.8 deg, with ST1 selected and with ST2 selected:
          time ST1 blind, FINE time lost, knowledge 3 sigma, pointing error.
Writes out/ch12_sim.json.
"""
import json, math
import numpy as np
from sim_harness import make_model, Orbit, run, DEG, HERE, att, aocs_basic

RPM = 2 * math.pi / 60
P = 5669.0

def settled(seed=7, beta=-20.8, phase0=-60.0, st=1):
    m = make_model(seed=seed)
    o = Orbit(beta_deg=beta, phase0_deg=phase0)
    m.handle_command({"command": "st_power", "unit": 1, "on": True})
    if st == 2:
        m.handle_command({"command": "st_power", "unit": 2, "on": True})
    m.handle_command({"command": "set_mode", "mode": 4})
    run(m, o, 0.0, 1200.0)
    if st == 2:
        print("   st_select 2:", m.handle_command({"command": "st_select", "unit": 2}))
    return m, o, 1200.0

import sys
ONLY_ST = len(sys.argv) > 1 and sys.argv[1] == "st"
res = json.load(open(HERE / "out" / "ch12_sim.json")) if ONLY_ST else {}
# ---------------- acquisition times
acq = {}
for ang in (() if ONLY_ST else (120.0, 166.0, 175.0)):
    m, o, t0 = settled()
    s = m._state
    qoff = np.array([math.sin(math.radians(ang / 2)), 0, 0, math.cos(math.radians(ang / 2))])
    s.q_true = [float(x) for x in att.quat_mult(np.asarray(s.q_true, float), qoff)]
    m._ekf.init_from_quat(np.asarray(s.q_true, float), math.radians(0.01))
    rows, _ = run(m, o, t0, t0 + 900, record=lambda m, t, st: (t - t0, float(m._state.att_error)))
    t5 = next((r[0] for r in rows if r[1] < 5.0), None)
    t01 = next((r[0] for r in rows if r[1] < 0.1), None)
    acq[str(ang)] = dict(t5=t5, t01=t01)
    print(f"acquisition from {ang:.0f} deg: < 5 deg after {t5} s, < 0.1 deg after {t01} s (FDIR persistence 420 s)")
if not ONLY_ST:
    res["acq"] = acq

if not ONLY_ST:
    # ---------------- magnetometer failure
    m0 = make_model(seed=8); m0.inject_failure("mag_failure")
    r0 = m0.handle_command({"command": "set_mode", "mode": 2})
    print(f"DETUMBLE commanded with the magnetometer failed: {r0}")
    res["mag_refuse"] = r0
    m = make_model(seed=8); o = Orbit()
    s = m._state
    s.omega_true = [3.0 * DEG / math.sqrt(3)] * 3
    m.handle_command({"command": "set_mode", "mode": 2})
    rows_a, _ = run(m, o, 0.0, 300.0, record=lambda m, t, st: (t, math.degrees(np.linalg.norm(m._state.omega_true)),
                  int(m._state.mode), bool(m._state.mag_valid)))
    m.inject_failure("mag_failure")
    rows_b, _ = run(m, o, 300.0, 1500.0, record=lambda m, t, st: (t, math.degrees(np.linalg.norm(m._state.omega_true)),
                  int(m._state.mode), bool(m._state.mag_valid)))
    rows = rows_a + rows_b
    print(f"mag fails at 300 s during DETUMBLE from 3 deg/s: |w| {rows_a[-1][1]:.2f} deg/s at 300 s, "
          f"{rows[-1][1]:.2f} deg/s at 1500 s; mode {rows[-1][2]}; mag_valid {rows[-1][3]}")
    m2 = make_model(seed=8); s2 = m2._state; s2.omega_true = [3.0 * DEG / math.sqrt(3)] * 3
    m2.handle_command({"command": "set_mode", "mode": 2})
    rows2, _ = run(m2, o, 0.0, 1500.0, record=lambda m, t, st: (t, math.degrees(np.linalg.norm(m._state.omega_true)), int(m._state.mode)))
    print(f"healthy, DETUMBLE from 3 deg/s: |w| after 1500 s {rows2[-1][1]:.2f} deg/s; left DETUMBLE at "
          f"{next((r[0] for r in rows2 if r[2] != 2), None)} s")
    res["mag_detumble"] = dict(failed=[(r[0], r[1]) for r in rows[::10]], healthy=[(r[0], r[1]) for r in rows2[::10]],
                               w_end_failed=rows[-1][1], w_end_healthy=rows2[-1][1],
                               t_exit_healthy=next((r[0] for r in rows2 if r[2] != 2), None))
    # (b) desat with mag failed
    m, o, t0 = settled()
    s = m._state
    hw = np.array(s.h_wheel) + 0.010
    s.h_wheel = [float(x) for x in hw]; s.rw_speed = [float(x / m._rw_inertia / RPM) for x in hw]
    m.inject_failure("mag_failure")
    r = m.handle_command({"command": "desaturate"})
    rows, _ = run(m, o, t0, t0 + 1500, record=lambda m, t, st: (t - t0, float(np.linalg.norm(m._A @ np.array(m._state.h_wheel))),
                  int(m._state.mode)))
    print(f"mag failed, DESAT command: {r}; |h| {rows[0][1]*1e3:.2f} -> {rows[-1][1]*1e3:.2f} mN m s in 1500 s; modes "
          f"{sorted(set(x[2] for x in rows))}")
    res["mag_desat"] = dict(cmd=r, h0=rows[0][1], h_end=rows[-1][1])
    # (c) coarse sun on wheels, no tracker, mag failed vs healthy
    for failed, sd in ((False, 9), (True, 9), (False, 10), (True, 10)):
        m = make_model(seed=sd); o = Orbit(phase0_deg=-100.0)
        m.handle_command({"command": "set_mode", "mode": 3})
        if failed:
            m.inject_failure("mag_failure")
        rows, _ = run(m, o, 0.0, 1.25 * P, record=lambda m, t, st: (t, float(m._state.att_error), bool(st.in_eclipse),
                      float(m._state.knowledge_err_3sig_deg)))
        i_ex = next(i for i in range(1, len(rows)) if rows[i - 1][2] and not rows[i][2])
        lit = [x[1] for x in rows[:i_ex] if not x[2] and x[0] > 900]
        kmax = max(x[3] for x in rows if x[2])
        print(f"COARSE_SUN wheels, seed {sd}, mag {'FAILED' if failed else 'healthy'}: first sunlit arc after 15 min mean "
              f"{np.mean(lit):.1f} deg, max {np.max(lit):.1f} deg; max knowledge 3s in eclipse {kmax:.1f} deg; "
              f"sun error at eclipse exit {rows[i_ex][1]:.1f} deg")
        res[f"csun_{sd}_{'failed' if failed else 'ok'}"] = dict(mean=float(np.mean(lit)), max=float(np.max(lit)),
                                                              kn_ecl=kmax, err_exit=rows[i_ex][1])

# ---------------- ST1 blinding at 45 deg
def st_case(excl, st, T=2 * P):
    aocs_basic._ST_EXCLUSION_DEG = excl
    m, o, t0 = settled(st=st)
    run(m, o, t0, t0 + 300)
    t0 += 300
    r = m.handle_command({"command": "set_mode", "mode": 5})
    while not r.get("success") and t0 < 1500 + 3 * P:     # operator retries every 60 s
        run(m, o, t0, t0 + 60); t0 += 60
        r = m.handle_command({"command": "set_mode", "mode": 5})
    print(f"   FINE accepted at t = {t0:.0f} s: {r.get('success')}")
    def rec(m, t, st_):
        s = m._state
        return (t, int(s.mode), int(s.st1_status), int(s.st2_status), bool(s.st_valid),
                float(s.knowledge_err_3sig_deg), float(s.att_error), bool(st_.in_eclipse))
    rows, _ = run(m, o, t0, t0 + T, record=rec)
    n = len(rows)
    blind1 = sum(1 for x in rows if x[2] == 3) / n
    blind2 = sum(1 for x in rows if x[3] == 3) / n
    fine = sum(1 for x in rows if x[1] == 5) / n
    nominal = sum(1 for x in rows if x[1] == 4) / n
    ecl = sum(1 for x in rows if x[7]) / n
    kn = max(x[5] for x in rows if x[1] in (4, 5, 8))
    err = max(x[6] for x in rows if x[1] in (4, 5, 8))
    out = dict(excl=excl, st=st, fine_cmd=r.get("success"), blind1=blind1, blind2=blind2, fine=fine,
               nominal=nominal, ecl=ecl, kn_max=kn, err_max=err,
               trace=[(x[0], x[1], x[2], x[5], x[6]) for x in rows[::10]])
    print(f"exclusion {excl} deg, ST{st} selected: ST1 blind {100*blind1:.1f} %, ST2 blind {100*blind2:.1f} %, "
          f"eclipse {100*ecl:.1f} %; FINE {100*fine:.1f} %, NOMINAL {100*nominal:.1f} %; max knowledge 3s "
          f"{kn:.3f} deg; max pointing error {err:.3f} deg")
    aocs_basic._ST_EXCLUSION_DEG = 15.0
    return out
res["st15_1"] = st_case(15.0, 1)
res["st45_1"] = st_case(45.0, 1)
res["st45_2"] = st_case(45.0, 2)
json.dump(res, open(HERE / "out" / "ch12_sim.json", "w"))
