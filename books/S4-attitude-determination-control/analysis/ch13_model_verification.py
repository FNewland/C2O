"""WE13.1 and WE13.4 - verify the simulator's AOCS model against closed forms,
with tolerances tighter than the unit tests use, and measure sub-step
consistency.

Each check calls the model exactly as sim/tests/test_simulator/test_aocs_dynamics.py
does, but records the measured value so the book can quote the error, and adds
an isolated gravity-gradient check (other disturbances zeroed) that a factor-2
error would fail. Writes nothing; prints results.
"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ch13_sim_harness import make_model, make_orbit, att, np, DEG

R = {}

# 1. Momentum conservation of the free body (test_momentum_conservation_free_body)
m = make_model(); s = m._state
s.omega_true = [0.01, -0.005, 0.02]
m._env = m._environment(make_orbit())
def H_eci():
    C = att.quat_to_dcm(np.asarray(s.q_true, float))
    return C.T @ (m._inertia @ np.array(s.omega_true) + m._A @ np.array(s.h_wheel))
H0 = H_eci(); T0 = 0.5*np.array(s.omega_true) @ m._inertia @ np.array(s.omega_true)
for _ in range(20000):
    m._rk4_step(s, 0.5, np.zeros(3))
R["mom_drift"] = np.linalg.norm(H_eci() - H0)/np.linalg.norm(H0)
w = np.array(s.omega_true)
R["energy_drift"] = abs(0.5*w @ m._inertia @ w - T0)/T0

# 2. Constant torque (test_constant_torque_produces_expected_rate)
m = make_model(); s = m._state
s.h_wheel = [0.0]*4; m._env = m._environment(make_orbit())
tau = 1.0e-4
for _ in range(200):
    m._rk4_step(s, 0.5, np.array([tau, 0, 0]))
R["w_expect"] = tau*100.0/m._inertia[0, 0]
R["w_meas"] = s.omega_true[0]

# 3. Magnetorquer torque (test_mtq_dipole_torque_magnitude)
m = make_model(); s = m._state; s.mtq_enabled = True
t3 = m._mtq_dipole_torque(s, np.array([1.6, 0, 0]), np.array([0, 0, 30e-6]))
R["mtq_expect"] = 1.6*30e-6; R["mtq_meas"] = float(np.linalg.norm(t3))
R["mtq_vec"] = t3

# 4. Gravity gradient at 45 deg, isolated (other terms zeroed)
m = make_model(); o = make_orbit(); m._env = m._environment(o); s = m._state
m._residual_dipole = np.zeros(3); m._rho_kgm3 = 0.0; m._srp_area_m2 = 0.0
r = m._env['r_m']; C_li = att.lvlh_dcm(r, m._env['v_ms'])
q_n = att.dcm_to_quat(C_li)
dq = np.array([0, math.sin(math.radians(22.5)), 0, math.cos(math.radians(22.5))])
s.q_true = [float(x) for x in att.quat_mult(q_n, dq)]
tg = m._disturbance_torques(s)
Rm = np.linalg.norm(r); n3 = 3*att.MU_EARTH/Rm**3
R["gg_closed_diag"] = n3*abs(m._inertia[0, 0]-m._inertia[2, 2])*0.5
C = att.quat_to_dcm(np.asarray(s.q_true, float)); nb = C @ (-r/Rm)
R["gg_vector"] = float(np.linalg.norm(n3*np.cross(nb, m._inertia @ nb)))
R["gg_meas"] = float(np.linalg.norm(tg))
R["gg_r_km"] = Rm/1e3
R["gg_test_band"] = (0.3*R["gg_closed_diag"], 5.0*R["gg_closed_diag"])

# 5. Sub-step consistency (test_substep_consistency_dt1_vs_dt60)
def run(dt):
    mm = make_model(); oo = make_orbit(); p = {}
    mm.handle_command({"command": "st_power", "unit": 1, "on": True})
    mm.handle_command({"command": "set_mode", "mode": 4})
    t = 0.0
    while t < 3600.0:
        mm.tick(dt, oo, p); t += dt
    return mm
m1, m60 = run(1.0), run(60.0)
R["sub_e1"] = m1._state.att_error; R["sub_e60"] = m60._state.att_error
R["sub_ang"] = att.quat_angle_deg(np.array(m1._state.q_true), np.array(m60._state.q_true))

for kx, v in R.items():
    print(f"{kx:16s} {v}")
print(f"constant torque: expected {R['w_expect']:.6f} rad/s, measured {R['w_meas']:.6f}, "
      f"error {100*(R['w_meas']/R['w_expect']-1):+.3f} %")
print(f"MTQ: expected {R['mtq_expect']:.3e}, measured {R['mtq_meas']:.3e} N m, vector {R['mtq_vec']}")
print(f"GG isolated at r = {R['gg_r_km']:.1f} km: diagonal closed form {R['gg_closed_diag']:.4e}, "
      f"full-tensor vector form {R['gg_vector']:.4e}, model {R['gg_meas']:.4e} N m; "
      f"model/vector - 1 = {R['gg_meas']/R['gg_vector']-1:+.2e}; model/diag = {R['gg_meas']/R['gg_closed_diag']:.4f}")
print(f"unit-test band 0.3x..5x = {R['gg_test_band'][0]:.3e} .. {R['gg_test_band'][1]:.3e} N m; "
      f"a factor-2 error ({2*R['gg_closed_diag']:.3e}) would pass")
print(f"sub-step: att_error dt=1 {R['sub_e1']:.4f} deg, dt=60 {R['sub_e60']:.4f} deg, "
      f"attitude difference {R['sub_ang']:.4f} deg")
