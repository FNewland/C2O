"""Quaternion algebra in the convention of the EOSAT-1 simulator and books/S4 Chapter 2.

* Scalar last: ``q = [x, y, z, w]``.
* ``q`` is the attitude of the body relative to the inertial frame, and ``dcm(q)`` maps
  inertial (ECI) components to body components: ``v_body = dcm(q) @ v_eci``.
* Composition (Shuster's product): ``dcm(qmul(p, q)) == dcm(p) @ dcm(q)``.
* Kinematics: ``q_dot = 0.5 * Omega(omega) q`` with omega the body rate in body axes.
* Small attitude errors are rotation vectors ``dtheta`` (rad) in body axes with
  ``dcm(q_true) = (I - [dtheta x]) dcm(q_est)``, i.e. ``q_true = dq(dtheta) (x) q_est``.

Written from books/S4 Chapter 2 and Appendix A (Markley and Crassidis conventions); no
simulator code is used. ``tests/test_gnc_lab_quat_wahba.py`` checks every identity.
"""
from __future__ import annotations

import math

import numpy as np

DEG = math.pi / 180.0
ARCSEC = DEG / 3600.0


def normalize(q) -> np.ndarray:
    q = np.asarray(q, float)
    q = q / np.linalg.norm(q)
    return q if q[3] >= 0 else -q


def cross3(a, b) -> np.ndarray:
    """Cross product of two 3-vectors (faster than numpy.cross for single vectors)."""
    a0, a1, a2 = float(a[0]), float(a[1]), float(a[2])
    b0, b1, b2 = float(b[0]), float(b[1]), float(b[2])
    return np.array([a1 * b2 - a2 * b1, a2 * b0 - a0 * b2, a0 * b1 - a1 * b0])


def skew(v) -> np.ndarray:
    x, y, z = v
    return np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])


def dcm(q) -> np.ndarray:
    """Attitude matrix (inertial -> body) of a scalar-last quaternion."""
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)],
                     [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)],
                     [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]])


def from_dcm(C) -> np.ndarray:
    """Quaternion of an attitude matrix (Shepperd's method, largest-pivot branch)."""
    C = np.asarray(C, float)
    tr = np.trace(C)
    cand = [tr, C[0, 0], C[1, 1], C[2, 2]]
    i = int(np.argmax(cand))
    if i == 0:
        w = 0.5 * math.sqrt(1 + tr)
        q = np.array([(C[1, 2] - C[2, 1]) / (4 * w), (C[2, 0] - C[0, 2]) / (4 * w),
                      (C[0, 1] - C[1, 0]) / (4 * w), w])
    elif i == 1:
        x = 0.5 * math.sqrt(1 + 2 * C[0, 0] - tr)
        q = np.array([x, (C[0, 1] + C[1, 0]) / (4 * x), (C[0, 2] + C[2, 0]) / (4 * x),
                      (C[1, 2] - C[2, 1]) / (4 * x)])
    elif i == 2:
        y = 0.5 * math.sqrt(1 + 2 * C[1, 1] - tr)
        q = np.array([(C[0, 1] + C[1, 0]) / (4 * y), y, (C[1, 2] + C[2, 1]) / (4 * y),
                      (C[2, 0] - C[0, 2]) / (4 * y)])
    else:
        z = 0.5 * math.sqrt(1 + 2 * C[2, 2] - tr)
        q = np.array([(C[0, 2] + C[2, 0]) / (4 * z), (C[1, 2] + C[2, 1]) / (4 * z), z,
                      (C[0, 1] - C[1, 0]) / (4 * z)])
    return normalize(q)


def qmul(p, q) -> np.ndarray:
    """Shuster product: dcm(qmul(p, q)) = dcm(p) @ dcm(q)."""
    pv, pw = np.asarray(p[:3], float), float(p[3])
    qv, qw = np.asarray(q[:3], float), float(q[3])
    v = pw * qv + qw * pv - cross3(pv, qv)
    return np.array([v[0], v[1], v[2], pw * qw - pv @ qv])


def conj(q) -> np.ndarray:
    return np.array([-q[0], -q[1], -q[2], q[3]], float)


def from_axis_angle(axis, angle: float) -> np.ndarray:
    """Quaternion whose attitude matrix rotates frames by ``angle`` about ``axis``."""
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    return np.concatenate([a * math.sin(angle / 2), [math.cos(angle / 2)]])


def from_rotvec(dtheta) -> np.ndarray:
    """Exact quaternion of a rotation vector (frame rotation, small or large)."""
    d = np.asarray(dtheta, float)
    ang = float(np.linalg.norm(d))
    if ang < 1e-12:
        return normalize(np.concatenate([0.5 * d, [1.0]]))
    return from_axis_angle(d / ang, ang)


def rotvec(q) -> np.ndarray:
    """Rotation vector of a quaternion (shortest rotation), rad."""
    q = normalize(q)
    s = float(np.linalg.norm(q[:3]))
    if s < 1e-15:
        return 2.0 * q[:3]
    return 2.0 * math.atan2(s, q[3]) * q[:3] / s


def error(q_true, q_est) -> np.ndarray:
    """Body-frame rotation vector ``dtheta`` with q_true = dq(dtheta) (x) q_est."""
    return rotvec(qmul(q_true, conj(q_est)))


def angle_between(q1, q2) -> float:
    """Total rotation angle between two attitudes, rad."""
    return float(np.linalg.norm(error(q1, q2)))


def omega_matrix(w) -> np.ndarray:
    wx, wy, wz = w
    return np.array([[0.0, wz, -wy, wx], [-wz, 0.0, wx, wy], [wy, -wx, 0.0, wz],
                     [-wx, -wy, -wz, 0.0]])


def qdot(q, w) -> np.ndarray:
    """Quaternion rate for body rate ``w`` (rad/s, body axes)."""
    return 0.5 * omega_matrix(w) @ np.asarray(q, float)


def propagate(q, w, dt: float) -> np.ndarray:
    """Exact propagation over ``dt`` for a body rate constant over the step."""
    w = np.asarray(w, float)
    return normalize(qmul(from_rotvec(w * dt), q))


def random_quaternion(rng: np.random.Generator) -> np.ndarray:
    """Uniformly distributed attitude (Shoemake's method)."""
    u1, u2, u3 = rng.random(3)
    a, b = math.sqrt(1 - u1), math.sqrt(u1)
    q = np.array([a * math.sin(2 * math.pi * u2), a * math.cos(2 * math.pi * u2),
                  b * math.sin(2 * math.pi * u3), b * math.cos(2 * math.pi * u3)])
    return normalize(q)


def lvlh_dcm(r, v) -> np.ndarray:
    """ECI -> LVLH with z nadir, y = -orbit normal, x completing (about the velocity)."""
    r = np.asarray(r, float)
    z = -r / np.linalg.norm(r)
    h = cross3(r, v)
    y = -h / np.linalg.norm(h)
    return np.vstack([cross3(y, z), y, z])


#: EOSAT-1 body axes from LVLH: +X ~ velocity, +Y = orbit normal, -Z = nadir (aocs.yaml
#: ruling Q4: -Z is the payload boresight, +Z zenith).
BODY_FROM_LVLH_EOSAT1 = np.diag([1.0, -1.0, -1.0])


def nadir_attitude(r, v, body_from_lvlh=BODY_FROM_LVLH_EOSAT1) -> np.ndarray:
    """Quaternion of the nominal nadir attitude at position ``r`` and velocity ``v``."""
    return from_dcm(np.asarray(body_from_lvlh) @ lvlh_dcm(r, v))
