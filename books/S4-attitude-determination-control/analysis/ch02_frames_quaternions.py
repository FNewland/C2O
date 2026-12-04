#!/usr/bin/env python3
"""S4 Chapter 2: reference frames, time and attitude representations.

Also the shared helper module for the S4 analysis scripts of Chapters 1-4
(constants, configuration loader, an independent quaternion library, SGP4
orbit, low-precision Sun, GMST and frames). The helpers are written from the
equations in Chapter 2, not copied from the simulator; the simulator's own
functions (smo_common.attitude) are imported only to CHECK them.

Worked examples
  WE2.1  nominal attitude quaternion at t0 + 600 s: simulator dcm_to_quat
         against this module's Shepperd conversion; orthogonality check
  WE2.2  error quaternion, small-angle vector and full angle
Problems: answers for P2.1, P2.3, P2.6, P2.7 (printed under 'PROBLEMS').

Run:  python3 analysis/ch02_frames_quaternions.py
Dependencies: numpy, PyYAML, sgp4 (and the repository's sim/ for checks).
"""
from __future__ import annotations

import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
SIM_COMMON = REPO / "sim" / "packages" / "smo-common" / "src"

MU = 3.986004418e14          # m^3 s^-2 (as smo_common.attitude)
RE = 6378137.0               # m
B0 = 3.12e-5                 # T, simulator dipole surface equatorial field
OMEGA_E = 7.2921159e-5       # rad s^-1
AU_KM = 149597870.7
DEG = math.pi / 180.0
ARCSEC = DEG / 3600.0
P_SUN = 1361.0 / 2.99792458e8    # N m^-2


def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------------------
# Quaternion library (scalar-last [x, y, z, w], Hamilton product, q maps
# reference -> body passively: v_b = C(q) v_ref).  Written from Chapter 2.
# ---------------------------------------------------------------------------

def qmul(a, b):
    """Hamilton product a (x) b, scalar last."""
    av, aw = np.asarray(a[:3], float), float(a[3])
    bv, bw = np.asarray(b[:3], float), float(b[3])
    v = aw * bv + bw * av + np.cross(av, bv)
    return np.array([v[0], v[1], v[2], aw * bw - av @ bv])


def qconj(q):
    return np.array([-q[0], -q[1], -q[2], q[3]], float)


def skew(v):
    return np.array([[0.0, -v[2], v[1]], [v[2], 0.0, -v[0]], [-v[1], v[0], 0.0]])


def q2dcm(q):
    """C(q) = (w^2 - |e|^2) I + 2 e e^T - 2 w [e x]   (passive, ref -> body)."""
    e = np.asarray(q[:3], float)
    w = float(q[3])
    return (w * w - e @ e) * np.eye(3) + 2.0 * np.outer(e, e) - 2.0 * w * skew(e)


def dcm2q_shepperd(C):
    """Shepperd's method: pick the largest of 4w^2, 4x^2, 4y^2, 4z^2."""
    C = np.asarray(C, float)
    tr = np.trace(C)
    cand = [1 + 2 * C[0, 0] - tr, 1 + 2 * C[1, 1] - tr, 1 + 2 * C[2, 2] - tr, 1 + tr]
    i = int(np.argmax(cand))
    if i == 3:
        w = 0.5 * math.sqrt(cand[3])
        x = (C[1, 2] - C[2, 1]) / (4 * w)
        y = (C[2, 0] - C[0, 2]) / (4 * w)
        z = (C[0, 1] - C[1, 0]) / (4 * w)
    elif i == 0:
        x = 0.5 * math.sqrt(cand[0])
        w = (C[1, 2] - C[2, 1]) / (4 * x)
        y = (C[0, 1] + C[1, 0]) / (4 * x)
        z = (C[0, 2] + C[2, 0]) / (4 * x)
    elif i == 1:
        y = 0.5 * math.sqrt(cand[1])
        w = (C[2, 0] - C[0, 2]) / (4 * y)
        x = (C[0, 1] + C[1, 0]) / (4 * y)
        z = (C[1, 2] + C[2, 1]) / (4 * y)
    else:
        z = 0.5 * math.sqrt(cand[2])
        w = (C[0, 1] - C[1, 0]) / (4 * z)
        x = (C[0, 2] + C[2, 0]) / (4 * z)
        y = (C[1, 2] + C[2, 1]) / (4 * z)
    q = np.array([x, y, z, w])
    q /= np.linalg.norm(q)
    return q if q[3] >= 0 else -q


def axis_angle_to_q(axis, angle):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    return np.r_[math.sin(angle / 2) * a, math.cos(angle / 2)]


def R1(t):   # elementary passive (frame) rotation about axis 1
    c, s = math.cos(t), math.sin(t)
    return np.array([[1, 0, 0], [0, c, s], [0, -s, c]])


def R2(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def R3(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def euler321_to_dcm(yaw, pitch, roll):
    return R1(roll) @ R2(pitch) @ R3(yaw)


def dcm_to_euler321(C):
    yaw = math.atan2(C[0, 1], C[0, 0])
    pitch = -math.asin(max(-1.0, min(1.0, C[0, 2])))
    roll = math.atan2(C[1, 2], C[2, 2])
    return yaw, pitch, roll


def q_error(q_est, q_ref):
    """q_err = q_est^-1 (x) q_ref, shortest path (w >= 0)."""
    qe = qmul(qconj(q_est), q_ref)
    return qe if qe[3] >= 0 else -qe


def q_angle(q_a, q_b):
    qe = q_error(q_a, q_b)
    return 2.0 * math.atan2(np.linalg.norm(qe[:3]), qe[3])


# ---------------------------------------------------------------------------
# Time, orbit, Sun and frames
# ---------------------------------------------------------------------------

def jday(t: datetime):
    from sgp4.api import jday as _jd
    return _jd(t.year, t.month, t.day, t.hour, t.minute,
               t.second + t.microsecond * 1e-6)


def gmst(jd_ut1: float) -> float:
    """GMST (IAU-82 polynomial in its degree form, as sim/ propagator._gmst)."""
    T = (jd_ut1 - 2451545.0) / 36525.0
    g = (280.46061837 + 360.98564736629 * (jd_ut1 - 2451545.0)
         + 0.000387933 * T * T - T ** 3 / 38710000.0) % 360.0
    return g * DEG


def sun_eci_unit(jd: float) -> np.ndarray:
    """Low-precision solar direction (same series as sim/ propagator._sun_eci)."""
    n = jd - 2451545.0
    L = (280.460 + 0.9856474 * n) % 360.0
    g = ((357.528 + 0.9856003 * n) % 360.0) * DEG
    lam = (L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)) * DEG
    eps = (23.439 - 0.0000004 * n) * DEG
    return np.array([math.cos(lam), math.sin(lam) * math.cos(eps),
                     math.sin(lam) * math.sin(eps)])


def satrec():
    from sgp4.api import Satrec
    o = load("orbit.yaml")
    return Satrec.twoline2rv(o["tle_line1"], o["tle_line2"])


T0 = datetime(2026, 8, 20, 12, 0, 0, tzinfo=timezone.utc)   # orbit.yaml t0_epoch


def propagate(times_s, t0: datetime = T0):
    """SGP4 (TEME, treated as ECI as the simulator does). Returns r, v in m,
    m/s, and the Julian dates."""
    sat = satrec()
    jd0, fr0 = jday(t0)
    t = np.asarray(times_s, float)
    jd = np.full(t.shape, jd0)
    fr = fr0 + t / 86400.0
    e, r, v = sat.sgp4_array(jd, fr)
    if np.any(e):
        raise RuntimeError("SGP4 error")
    return np.asarray(r) * 1e3, np.asarray(v) * 1e3, jd + fr


def lvlh_dcm(r, v):
    """ECI -> LVLH: z = nadir, y = -orbit normal, x completes (~ velocity)."""
    z = -r / np.linalg.norm(r)
    h = np.cross(r, v)
    y = -h / np.linalg.norm(h)
    x = np.cross(y, z)
    return np.vstack([x, y, z])


BODY_FROM_LVLH = np.diag([1.0, -1.0, -1.0])    # aocs_basic.BODY_FROM_LVLH


def nominal_dcm(r, v):
    return BODY_FROM_LVLH @ lvlh_dcm(r, v)


def sun_frame_dcm(s, r):
    """+X to the Sun, Y along s x nadir (as smo_common.attitude.sun_frame_dcm)."""
    s = s / np.linalg.norm(s)
    nad = -r / np.linalg.norm(r)
    y = np.cross(s, nad)
    y /= np.linalg.norm(y)
    return np.vstack([s, y, np.cross(s, y)])


def eclipse_cyl(r, s_hat):
    """Cylindrical umbra (Chapter 4 uses it for the torque budget)."""
    p = r @ s_hat
    return (p < 0) and (np.linalg.norm(r - p * s_hat) < RE)


def beta_angle(r, v, s_hat):
    h = np.cross(r, v)
    return math.asin(np.clip(h @ s_hat / np.linalg.norm(h), -1, 1))


# ---------------------------------------------------------------------------

def main():
    print("=" * 72 + "\nWE2.1 nominal attitude quaternion at t0 + 600 s\n" + "=" * 72)
    r, v, jd = propagate([600.0])
    r, v = r[0], v[0]
    C = nominal_dcm(r, v)
    q_shep = dcm2q_shepperd(C)
    sys.path.insert(0, str(SIM_COMMON))
    from smo_common import attitude as att            # check only
    q_sim = att.dcm_to_quat(C)
    if q_sim[3] < 0:
        q_sim = -q_sim
    print("r_eci [km]  =", np.round(r / 1e3, 3), " |r| =", round(np.linalg.norm(r) / 1e3, 3))
    print("v_eci [m/s] =", np.round(v, 3))
    print("C_BI (body <- ECI) =\n", np.round(C, 6))
    print("q (Shepperd, xyzw)  =", np.round(q_shep, 6))
    print("q (sim dcm_to_quat) =", np.round(q_sim, 6))
    print(f"CHECK |q_shep - q_sim| = {np.linalg.norm(q_shep - q_sim):.2e}")
    print(f"CHECK ||C C^T - I|| = {np.linalg.norm(C @ C.T - np.eye(3)):.2e}, det C = {np.linalg.det(C):.12f}")
    print(f"CHECK ||q2dcm(q) - C|| = {np.linalg.norm(q2dcm(q_shep) - C):.2e}")
    print(f"CHECK sim quat_to_dcm vs this q2dcm: {np.linalg.norm(att.quat_to_dcm(q_shep) - q2dcm(q_shep)):.2e}")
    # body axes in ECI
    print("body +Z (zenith) in ECI . r_hat =", round(float(C[2] @ (r / np.linalg.norm(r))), 9))
    ang = 2 * math.degrees(math.acos(min(1, abs(q_shep[3]))))
    ax = q_shep[:3] / np.linalg.norm(q_shep[:3])
    print(f"Euler angle of C_BI = {ang:.4f} deg about ECI/body axis {np.round(ax, 5)}")
    s_hat = sun_eci_unit(jd[0])
    print(f"beta at t0+600 s = {math.degrees(beta_angle(r, v, s_hat)):.2f} deg")
    # composition rule check: C(qa (x) qb) = C(qb) C(qa)
    qa = axis_angle_to_q([1, 2, 3], 0.7)
    qb = axis_angle_to_q([-2, 0.5, 1], 1.1)
    comp = np.linalg.norm(q2dcm(qmul(qa, qb)) - q2dcm(qb) @ q2dcm(qa))
    print(f"CHECK composition C(qa x qb) = C(qb) C(qa): residual {comp:.1e}")
    print(f"CHECK sim quat_mult = this qmul: {np.linalg.norm(att.quat_mult(qa, qb) - qmul(qa, qb)):.1e}")

    print("\n" + "=" * 72 + "\nWE2.2 attitude error: small-angle vector vs full angle\n" + "=" * 72)
    rows = []
    for deg in (0.01, 0.05, 0.1, 1.0, 5.0, 10.0, 30.0, 90.0):
        dq = axis_angle_to_q([0.3, -0.5, 0.81], deg * DEG)
        q_est = qmul(q_shep, dq)       # est = ref turned by deg about body axis
        e_vec = 2 * q_error(q_est, q_shep)[:3]
        e_sim = att.quat_error_vec(q_est, q_shep)
        full = q_angle(q_est, q_shep)
        a_sim = math.radians(att.quat_angle_deg(q_est, q_shep))
        small = np.linalg.norm(e_vec)
        rows.append((deg, small, full, (full - small), np.linalg.norm(e_vec - e_sim), abs(a_sim - full)))
        print(f"{deg:6.2f} deg: |2 q_v| = {small:.9e} rad, full = {full:.9e} rad, "
              f"diff {full - small:.2e} rad ({100*(full-small)/full:.4f} %), sim vec diff {rows[-1][4]:.1e}, sim angle diff {rows[-1][5]:.1e}")
    # where the small-angle error first exceeds 1e-6 rad
    for d in np.arange(0.1, 10.0, 0.01):
        th = d * DEG
        if th - 2 * math.sin(th / 2) > 1e-6:
            print(f"small-angle error exceeds 1e-6 rad above {d:.2f} deg (theta^3/24)")
            break
    print(f"at 1 deg: theta - 2 sin(theta/2) = {DEG - 2*math.sin(DEG/2):.3e} rad; theta^3/24 = {DEG**3/24:.3e}")

    print("\n" + "=" * 72 + "\nPROBLEMS\n" + "=" * 72)
    # P2.1: 3-2-1 set (yaw 30, pitch 20, roll 10 deg) to quaternion two ways
    y, p, rl = 30 * DEG, 20 * DEG, 10 * DEG
    Cq = euler321_to_dcm(y, p, rl)
    qa_ = dcm2q_shepperd(Cq)
    # second way: product of elementary quaternions (passive 3-2-1: q = q3 (x) q2 (x) q1)
    q3 = axis_angle_to_q([0, 0, 1], y)
    q2 = axis_angle_to_q([0, 1, 0], p)
    q1 = axis_angle_to_q([1, 0, 0], rl)
    qb_ = qmul(qmul(q3, q2), q1)
    print("P2.1 q (via DCM)          =", np.round(qa_, 6))
    print("P2.1 q (q_yaw q_pitch q_roll) =", np.round(qb_, 6), " diff", f"{np.linalg.norm(qa_-qb_):.1e}")
    print("P2.1 back to Euler:", np.round(np.degrees(dcm_to_euler321(q2dcm(qb_))), 6))
    # P2.3 nadir vs sun pointing at orbit noon, beta = -20.8 deg (body frame of Ch.2)
    b = -20.8 * DEG
    rr = np.array([1.0, 0, 0]) * 6891e3          # orbit noon: sun in the r-direction plane
    vv = np.array([0, 0, 1.0]) * 7605.0
    hh = np.cross(rr, vv); hh /= np.linalg.norm(hh)
    s = math.cos(b) * rr / np.linalg.norm(rr) + math.sin(b) * hh
    Cn = nominal_dcm(rr, vv)
    Cs = sun_frame_dcm(s, rr)
    qn, qs = dcm2q_shepperd(Cn), dcm2q_shepperd(Cs)
    print(f"P2.3 nadir->sun attitude change at orbit noon, beta -20.8: {math.degrees(q_angle(qn, qs)):.2f} deg")
    print("     sun in nominal body frame:", np.round(Cn @ s, 4))
    # P2.6 operation counts
    print("P2.6 DCM product: 27 multiplications + 18 additions; Hamilton product: 16 multiplications + 12 additions")
    # P2.7 GMST recovered from position and longitude
    rE, vE, jdE = propagate(np.arange(0, 5670, 30.0))
    errs = []
    for ri, ji in zip(rE, jdE):
        g = gmst(ji)
        recef = R3(g) @ ri
        lon = math.atan2(recef[1], recef[0])
        g_back = att.gmst_from_position(ri, math.degrees(lon))
        errs.append(abs(((g_back - g + math.pi) % (2 * math.pi)) - math.pi))
    print(f"P2.7 gmst_from_position round trip max error {max(errs):.1e} rad over one orbit")
    from sgp4.propagation import gstime
    print(f"P2.7 GMST at t0 this module {math.degrees(gmst(sum(jday(T0)))):.6f} deg, sgp4.gstime {math.degrees(gstime(sum(jday(T0)))):.6f} deg")
    # rate of GMST
    print(f"Earth rotation rate implied by GMST series: {360.98564736629/86400:.9f} deg/s; 1 s of time error = {360.98564736629/86400*3600:.2f} arcsec")
    return dict(q=q_shep, rows=rows)


if __name__ == "__main__":
    main()
