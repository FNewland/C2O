"""WE13.5 - scripted disposal-burn check of finding S4-DR-05 (Chapter 4) on the
simulator's AOCS model.

The propulsion model publishes its thrust-misalignment torque at 0x0B17 (uN m
about body Y; prop_basic: F x offset). Here it is set directly for the 212 s of
one 5.72 m/s burn [ASSUMPTION: constant thrust during the burn, no blowdown]:
beginning of life 0.33 N x 5 mm = 1.65 mN m and end of life 0.14 N x 5 mm =
0.70 mN m (prop.yaml), from settled NOMINAL (or FINE_POINT) with the 1200 rpm
wheel bias. Records the first wheel saturation, the time the attitude error
passes 2 deg (propulsion abort threshold, Chapter 4), the peak body rate and the
mode at the end. Also computes the largest proportional torque the PD law can
command once its error is saturated by the acquisition rate cap
(aocs_basic._pd_torque: err_max = rate_cap zeta / omega_n, rate cap 0.5 deg/s)."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from ch13_sim_harness import make_model, make_orbit

DEG = math.pi/180


def run(tau, mode, seed=505, T=212):
    m = make_model(seed=seed); o = make_orbit(); p = {}
    m.handle_command({"command": "st_power", "unit": 1, "on": True})
    m.handle_command({"command": "set_mode", "mode": 4})
    for _ in range(1200):
        m.tick(1.0, o, p)
    if mode == 5:
        m.handle_command({"command": "set_mode", "mode": 5})
        for _ in range(400):
            m.tick(1.0, o, p)
    s = m._state
    t_sat = t_2 = None; wmax = 0.0; modes = []
    p[0x0B17] = tau*1e6
    for k in range(T):
        m.tick(1.0, o, p)
        wmax = max(wmax, float(np.linalg.norm(s.omega_true))/DEG)
        if t_sat is None and max(abs(x) for x in s.rw_speed) >= m._rw_max_speed - 1.0:
            t_sat = k + 1
        if t_2 is None and s.att_error > 2.0:
            t_2 = k + 1
        if not modes or modes[-1][1] != s.mode:
            modes.append((k + 1, s.mode))
    return t_sat, t_2, wmax, modes, m


I = None
for lab, tau, mode in (("BOL, NOMINAL", 1.65e-3, 4), ("EOL, NOMINAL", 0.70e-3, 4), ("BOL, FINE_POINT", 1.65e-3, 5)):
    t_sat, t_2, wmax, modes, m = run(tau, mode)
    print(f"{lab}: torque {tau*1e3:.2f} mN m; first wheel at limit {t_sat} s; att_error > 2 deg at {t_2} s; "
          f"peak body rate {wmax:.2f} deg/s; mode changes {modes}")
    I = m._inertia
for name, wn, z in (("NOMINAL", 0.040, 0.70), ("FINE_POINT", 0.080, 0.75)):
    err_max = 0.5*DEG*z/wn
    kp = 2*I[1, 1]*wn**2
    print(f"{name}: saturated error {err_max/DEG:.2f} deg; max proportional torque about Y {kp*err_max*1e6:.1f} uN m "
          f"(BOL burn torque is {1.65e-3/(kp*err_max):.0f} x this)")
print(f"angular acceleration about Y from 1.65 mN m: {1.65e-3/I[1,1]/DEG:.3f} deg/s^2; time to 2 deg/s from rest {2*DEG*I[1,1]/1.65e-3:.1f} s")
