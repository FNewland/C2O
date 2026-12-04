"""Chapter 14 numbers: air-bearing balancing (WE14.2), residual-dipole
acceptance (WE14.4), wheel run-down and spin-up tests, rod dipole bench check,
gyro Allan record length, polarity expectations (WE14.3).
Inputs from sim/configs/eosat1/subsystems/aocs.yaml unless marked."""
import math, sys
from pathlib import Path
import numpy as np
import yaml
from scipy.integrate import solve_ivp
sys.path.insert(0, str(Path(__file__).parent))
from ch13_sim_harness import ROOT, make_model

aocs = yaml.safe_load((ROOT/"sim/configs/eosat1/subsystems/aocs.yaml").read_text())
G0 = 9.80665
MU0_4PI = 1e-7
M = aocs["mass_properties"]["mass_kg"]
I = np.array(aocs["mass_properties"]["inertia_kgm2"])
rw = aocs["reaction_wheels"]
Iw, c, v = rw["rotor_inertia_kgm2"], rw["coulomb_friction_nm"], rw["viscous_friction_nm_per_rads"]
RPM = 2*math.pi/60
TMAX = rw["max_torque_nm"]
H_ENV_MIN = 59.9e-3              # N m s, Z envelope (NUMBERS H4)
T_DIST = 0.648e-6                # N m, RSS disturbance (NUMBERS H3)

print("== WE14.2 air bearing (12.0 kg test article, g0) ==")
for T, lab in [(TMAX, "wheel torque limit 2 mN m"), (T_DIST, "orbital RSS disturbance 0.65 uN m"),
               (1e-6, "1 uN m (problem)")]:
    print(f"CoM offset for gravity torque = {lab}: {T/(M*G0)*1e6:.4g} um")
for d in (1e-6, 10e-6, 100e-6):
    T = M*G0*d
    print(f"offset {d*1e6:.0f} um: torque {T*1e3:.4f} mN m, time to fill 59.9 mN m s envelope "
          f"{H_ENV_MIN/T:.0f} s, pendulum period about Y (I=0.150) {2*math.pi*math.sqrt(I[1,1]/T):.1f} s")
# check: pendulum period formula by small-angle simulation
d = 10e-6; Iy = I[1, 1]
sol = solve_ivp(lambda t, y: [y[1], -M*G0*d*math.sin(y[0])/Iy], [0, 200], [0.01, 0], max_step=0.05, rtol=1e-10)
th = sol.y[0]; t = sol.t
zc = t[1:][(th[:-1] > 0) & (th[1:] <= 0)]
print(f"CHECK pendulum period numerically (10 um): {zc[1]-zc[0]:.1f} s (downward zero crossings one period apart)")

print("\n== WE14.4 residual dipole acceptance ==")
mres = np.array(aocs["disturbances"]["residual_dipole_am2"]); mm = np.linalg.norm(mres)
for r in (1.0, 2.0):
    print(f"|m| = {mm:.4f} A m2 at {r} m: axial {MU0_4PI*2*mm/r**3*1e9:.3f} nT, equatorial {MU0_4PI*mm/r**3*1e9:.3f} nT")
r50 = (MU0_4PI*2*mm/50e-9)**(1/3)
print(f"distance at which the on-axis field equals the 50 nT magnetometer noise: {r50:.3f} m")
print(f"CHECK dimensional: (T m/A)(A m2)/m3 = T; torque check |m|B_pole = {mm*49.5e-6:.3e} N m (H3: 5.53e-7)")

print("\n== Wheel unit tests ==")
for w_rpm in (rw["max_speed_rpm"], rw["nominal_speed_rpm"]):
    w0 = w_rpm*RPM
    for deg, lab in ((0.0, "healthy"), (0.1, "bearing degradation 0.1 (coulomb x2)")):
        cc = c*(1+10*deg)
        t_cf = Iw/v*math.log(1 + v*w0/cc)
        sol = solve_ivp(lambda t, y: [-(cc + v*y[0])/Iw], [0, 3e4], [w0],
                        events=lambda t, y: y[0], max_step=5, rtol=1e-9)
        sol_t = sol.t_events[0][0]
        print(f"run-down from {w_rpm} rpm, {lab}: closed form {t_cf:.0f} s, numerical {sol_t:.0f} s")
t_spin = Iw*2000*RPM/TMAX
print(f"spin-up 0 -> 2000 rpm at the 2 mN m limit: {t_spin:.2f} s; torque to do it in 60 s "
      f"(COM-004 window): {Iw*2000*RPM/60*1e3:.3f} mN m")
P_fric = (c + v*4000*RPM)*4000*RPM
print(f"friction loss at 4000 rpm: {(c + v*4000*RPM)*1e6:.3f} uN m, {P_fric*1e3:.3f} mW")

print("\n== Rod bench check ==")
mrod = aocs["magnetorquers"]["max_dipole_am2"]
for r in (0.5, 1.0):
    print(f"1.6 A m2 rod, axial field at {r} m: {MU0_4PI*2*mrod/r**3*1e6:.3f} uT")

print("\n== Gyro Allan record length ==")
tau_c = aocs["sensors"]["gyro"]["bias_tau_s"]
tau_min = 1.89*tau_c       # Allan minimum of a first-order Gauss-Markov process
for err in (0.25, 0.10):
    K = 1 + 1/(2*err**2)
    print(f"+-{err*100:.0f} % (1 sigma) on sigma_A at tau = {tau_min:.0f} s needs K = {K:.0f} clusters, "
          f"record {K*tau_min/3600:.1f} h")

print("\n== WE14.3 polarity expectations ==")
mdl = make_model()
A = np.array(mdl._A)
print("wheel spin axes in body (columns of A):")
for i in range(4):
    print(f"  RW{i+1}: {np.round(A[:, i], 4)}")
print("positive wheel acceleration on RW1 gives body reaction torque direction", np.round(-A[:, 0], 4))
for mx, B, lab in (([1.6, 0, 0], [0, 0, 30e-6], "rod X +, cage field +Z"),
                   ([0, 1.6, 0], [0, 0, 30e-6], "rod Y +, cage field +Z"),
                   ([0, 0, 1.6], [30e-6, 0, 0], "rod Z +, cage field +X")):
    print(f"  {lab}: torque {np.cross(mx, B)} N m")

print("\n== Problem 14.4 gyro thermal bias ==")
tc = aocs["sensors"]["gyro"]["tempco_dps_per_k"]
for dT in (10, 30):
    print(f"tempco {tc} deg/s/K x {dT} K = {tc*dT:.1e} deg/s = {tc*dT*3600:.3f} deg/h")
print(f"ratio of 30 K shift to the steady-state Gauss-Markov sigma 2.8e-5 deg/s: {tc*30/2.8e-5:.1f}")
