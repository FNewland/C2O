#!/usr/bin/env python3
"""Chapter 9, WE9.4: magnetic momentum dump in the EOSAT-1 simulator.

Settles AOCSBasicModel in NOMINAL (ST1 powered, 1200 s), loads the wheels
with 20 mN m s of body momentum along +Z on top of the null-space bias
(each wheel +10 mN m s), and commands DESAT. Cases:
  A  configured law (k = 0.002 1/s) and configured exit logic;
  B  k = 0.002 with the envelope exit disabled (mom_mgmt_exit_pct = 0) so
     the 5 and 1 mN m s crossing times can be read;
  C  k = 0.0044 1/s (the planar optimum 4n), exit disabled;
  D  k = 1.0 1/s (the old shipped value), exit disabled;
  E  bang-bang (saturate_rods: true) at k = 0.002, exit disabled.
Writes out/ch09_sim_dump.json (traces every 10 s).
"""
import json, math
import numpy as np
from sim_harness import make_model, Orbit, run, DEG, HERE

RPM = 2 * math.pi / 60

def case(k, exit_on=True, bang=False, seed=4):
    m = make_model({"magnetorquers.desaturation.gain_per_s": k,
                    "magnetorquers.desaturation.saturate_rods": bang}, seed=seed)
    o = Orbit(beta_deg=-20.8, phase0_deg=30.0)
    m.handle_command({"command": "st_power", "unit": 1, "on": True})
    m.handle_command({"command": "set_mode", "mode": 4})
    run(m, o, 0.0, 1200.0)
    s = m._state
    hw = np.array(s.h_wheel) + 0.010
    s.h_wheel = [float(x) for x in hw]
    s.rw_speed = [float(x / m._rw_inertia / RPM) for x in hw]
    if not exit_on:
        s.mom_mgmt_exit_pct = 0.0
    m.handle_command({"command": "set_mode", "mode": 7})
    h0 = float(np.linalg.norm(m._A @ np.array(s.h_wheel)))
    def rec(m, t, st):
        s = m._state
        return (t - 1200.0, float(np.linalg.norm(m._A @ np.array(s.h_wheel))),
                list(map(float, s.rw_speed)),
                math.sqrt(s.mtq_x_duty**2 + s.mtq_y_duty**2 + s.mtq_z_duty**2),
                max(abs(s.mtq_x_duty), abs(s.mtq_y_duty), abs(s.mtq_z_duty)),
                float(s.att_error), int(s.mode))
    rows, t = run(m, o, 1200.0, 1200.0 + 3700.0, record=rec,
                  stop=lambda m, t: m._state.mode != 7)
    def cross(lim):
        for r in rows:
            if r[1] <= lim:
                return r[0]
        return None
    out = dict(k=k, exit_on=exit_on, bang=bang, h0=h0, t5=cross(0.005), t1=cross(0.001),
               t_end=rows[-1][0], end_mode=rows[-1][6], h_end=rows[-1][1],
               duty_max_mean=float(np.mean([r[4] for r in rows])),
               att_err_max=float(max(r[5] for r in rows if r[6] == 7)),
               err_after_exit=float(rows[-1][5]) if rows[-1][6] != 7 else None,
               ineffective=bool(m._state.desat_ineffective),
               trace=[(r[0], r[1], r[2], r[4], r[5]) for r in rows[::10]])
    print(f"k {k} exit {exit_on} bang {bang}: h0 {h0*1e3:.2f} mN m s; t(5) {out['t5']} s, "
          f"t(1) {out['t1']} s; left DESAT at {out['t_end']:.0f} s (mode {out['end_mode']}, "
          f"|h| {out['h_end']*1e3:.2f} mN m s, ineffective {out['ineffective']}); "
          f"mean max-rod duty {out['duty_max_mean']:.2f}; max hold error {out['att_err_max']:.3f} deg; nadir error on return {out['err_after_exit']}")
    return out

res = {"A": case(0.002), "B": case(0.002, exit_on=False), "C": case(0.0044, exit_on=False),
       "D": case(1.0, exit_on=False), "E": case(0.002, exit_on=False, bang=True)}
json.dump(res, open(HERE / "out" / "ch09_sim_dump.json", "w"), indent=1)
