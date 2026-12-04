"""Chapter 15: in-orbit magnetorquer sign check with the wheels holding attitude
(manual section 8 step 8), and the star-tracker relative alignment calibration
accuracy (section 15.2.3).

Sign check: in NOMINAL the wheels absorb the rod torque, so commanding one rod
for T seconds changes the wheel-cluster momentum by -m x B T (body frame) and
each wheel by the pseudo-inverse share. Inputs: rod 1.6 A m2, |B| 30 uT taken
perpendicular [ASSUMPTION: the field component perpendicular to the rod; the
ground predicts the actual B_body from the dipole or IGRF], 60 s pulse, pyramid
distribution matrix from the simulator.

Alignment: ST1 and ST2 simultaneous quaternions give the relative rotation;
white noise (NEA 6" cross, 40" roll, per head) averages as 1/sqrt(N); the
low-frequency error (3" 1 sigma per axis, correlation about one orbit, aocs.yaml)
averages only over independent orbits.
"""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from ch13_sim_harness import make_model

Iw = 5.2e-5; RPM = 2*math.pi/60
mdl = make_model(); A = np.array(mdl._A); Ap = np.linalg.pinv(A)
print("== in-orbit rod sign check ==")
for rod, B in ((np.array([1.6, 0, 0]), np.array([0, 0, 30e-6])),
               (np.array([0, 1.6, 0]), np.array([0, 0, 30e-6])),
               (np.array([0, 0, 1.6]), np.array([30e-6, 0, 0]))):
    tau = np.cross(rod, B); T = 60.0
    dh_body_wheels = -tau*T                 # wheels absorb the rod torque
    dhw = Ap @ dh_body_wheels
    print(f"rod {rod} in B {B*1e6} uT: torque {tau} N m; wheel-cluster momentum change {dh_body_wheels*1e3} mN m s; "
          f"per wheel {np.round(dhw*1e3,3)} mN m s = {np.round(dhw/Iw/RPM,0)} rpm")
print(f"equivalent single-wheel speed change for 2.88 mN m s: {2.88e-3/Iw/RPM:.0f} rpm")

print("== tracker relative alignment ==")
AS = 1.0
nea_c, nea_r, lf = 6.0, 40.0, 3.0
# relative rotation between heads: per axis noise of the difference; ST2 is canted 45 deg about X,
# so the body Y and Z axes each see a mix of ST2 cross and roll noise.
c45 = math.cos(math.radians(45))
st1 = np.array([nea_c, nea_c, nea_r])                     # body X, Y, Z (ST1 boresight +Z)
st2 = np.array([nea_c, math.hypot(nea_c*c45, nea_r*c45), math.hypot(nea_c*c45, nea_r*c45)])
white = np.sqrt(st1**2 + st2**2)
for N in (60, 3600, 3600*6):
    print(f"N = {N} simultaneous fixes: white-noise part per body axis {np.round(white/math.sqrt(N),3)} arcsec")
lf_rel = math.sqrt(2)*lf
for k in (1, 4, 16):
    print(f"{k} independent orbits: low-frequency part {lf_rel/math.sqrt(k):.2f} arcsec per axis")
print(f"configured mounting misalignment per head 15 arcsec; relative 1-sigma if independent {math.sqrt(2)*15:.1f} arcsec")
