"""Appendix A - numerical check of every identity in the quaternion and rotation
toolkit, in the EOSAT-1 convention (scalar last, Hamilton product, passive
ECI -> body; Chapter 2 section 2.6). Each identity is evaluated on 2000 random
attitudes (seeded) with independent implementations written here from the
appendix formulas, and the core functions are compared with the simulator's
smo_common.attitude. Prints the largest residual of each identity."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from ch13_sim_harness import att

rng = np.random.default_rng(91)
N = 2000


def qmul(a, b):
    av, aw = a[:3], a[3]; bv, bw = b[:3], b[3]
    return np.r_[aw*bv + bw*av + np.cross(av, bv), aw*bw - av @ bv]


def conj(q): return np.r_[-q[:3], q[3]]
def skew(v): return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


def C_of(q):
    v, w = q[:3], q[3]
    return (w*w - v @ v)*np.eye(3) + 2*np.outer(v, v) - 2*w*skew(v)


def C_axis(e, th):
    return math.cos(th)*np.eye(3) + (1-math.cos(th))*np.outer(e, e) - math.sin(th)*skew(e)


def shepperd(C):
    tr = np.trace(C)
    d = np.array([C[0, 0], C[1, 1], C[2, 2], tr])
    i = int(np.argmax(d))
    if i == 3:
        w = 0.5*math.sqrt(1 + tr)
        q = np.array([(C[1, 2]-C[2, 1])/(4*w), (C[2, 0]-C[0, 2])/(4*w), (C[0, 1]-C[1, 0])/(4*w), w])
    else:
        j, k = (i+1) % 3, (i+2) % 3
        x = 0.5*math.sqrt(1 + 2*C[i, i] - tr)
        q = np.zeros(4); q[i] = x
        q[j] = (C[i, j] + C[j, i])/(4*x); q[k] = (C[i, k] + C[k, i])/(4*x)
        q[3] = (C[j, k] - C[k, j])/(4*x)
    return q/np.linalg.norm(q)


def rq():
    q = rng.normal(size=4); return q/np.linalg.norm(q)


def same(q1, q2): return min(np.linalg.norm(q1-q2), np.linalg.norm(q1+q2))


res = {}
def rec(k, v): res[k] = max(res.get(k, 0.0), float(v))


for _ in range(N):
    p, q = rq(), rq()
    e = rng.normal(size=3); e /= np.linalg.norm(e); th = rng.uniform(-math.pi, math.pi)
    w = rng.normal(size=3)*0.1; v = rng.normal(size=3)
    C = C_of(q)
    rec("A.1 product vs smo_common.quat_mult", np.abs(qmul(p, q) - att.quat_mult(p, q)).max())
    rec("A.2 C(q) vs smo_common.quat_to_dcm", np.abs(C - att.quat_to_dcm(q)).max())
    rec("A.3 C C^T = I", np.abs(C @ C.T - np.eye(3)).max())
    rec("A.3 det C = 1", abs(np.linalg.det(C) - 1))
    rec("A.4 C(-q) = C(q)", np.abs(C_of(-q) - C).max())
    rec("A.5 q (x) q^-1 = identity", np.abs(qmul(q, conj(q)) - np.r_[0, 0, 0, 1]).max())
    rec("A.6 C(p (x) q) = C(q) C(p)", np.abs(C_of(qmul(p, q)) - C_of(q) @ C_of(p)).max())
    qa = np.r_[e*math.sin(th/2), math.cos(th/2)]
    rec("A.7 axis-angle DCM", np.abs(C_of(qa) - C_axis(e, th)).max())
    rec("A.8 Shepperd round trip", same(shepperd(C), q))
    rec("A.8 smo_common.dcm_to_quat round trip", same(att.dcm_to_quat(C), q))
    vq = np.r_[v, 0.0]
    rec("A.9 v_B = q^* (x) v (x) q", np.abs(qmul(qmul(conj(q), vq), q)[:3] - C @ v).max())
    # rotation vector exp / log
    phi = e*th; qe = np.r_[math.sin(np.linalg.norm(phi)/2)*phi/np.linalg.norm(phi), math.cos(np.linalg.norm(phi)/2)]
    qq = qe if qe[3] >= 0 else -qe
    phi_back = 2*math.atan2(np.linalg.norm(qq[:3]), qq[3])*qq[:3]/np.linalg.norm(qq[:3])
    rec("A.10 log(exp(phi)) = phi (|phi| < pi)", np.abs(phi_back - phi).max())
    # MRP
    qq = q if q[3] >= 0 else -q
    s = qq[:3]/(1 + qq[3]); s2 = s @ s
    C_mrp = np.eye(3) + (8*skew(s) @ skew(s) - 4*(1 - s2)*skew(s))/(1 + s2)**2
    rec("A.11 MRP DCM", np.abs(C_mrp - C).max())
    ss = -s/s2
    ss2 = ss @ ss
    C_sh = np.eye(3) + (8*skew(ss) @ skew(ss) - 4*(1 - ss2)*skew(ss))/(1 + ss2)**2
    rec("A.12 MRP shadow set same DCM", np.abs(C_sh - C).max())
    # MRP kinematics: sigma_dot = 1/4[(1-s2)I + 2[s x] + 2 s s^T] w, against
    # a central difference of sigma(q(t)) with qdot = 1/2 q (x) [w;0]
    def mrp(qx):
        qx = qx/np.linalg.norm(qx); qx = qx if qx[3] >= 0 else -qx
        return qx[:3]/(1 + qx[3])
    hh = 1e-6; qdk = 0.5*qmul(qq, np.r_[w, 0.0])
    sd_num = (mrp(qq + hh*qdk) - mrp(qq - hh*qdk))/(2*hh)
    sd = 0.25*((1 - s2)*np.eye(3) + 2*skew(s) + 2*np.outer(s, s)) @ w
    rec("A.19 MRP kinematics (central difference)", np.abs(sd_num - sd).max())
    # kinematics
    h = 1e-6
    qd = 0.5*qmul(q, np.r_[w, 0.0])
    Xi = np.array([[q[3], -q[2], q[1]], [q[2], q[3], -q[0]], [-q[1], q[0], q[3]], [-q[0], -q[1], -q[2]]])
    rec("A.13 qdot = 1/2 Xi(q) w", np.abs(qd - 0.5*Xi @ w).max())
    Cd_num = (C_of(q + h*qd) - C_of(q - h*qd))/(2*h)
    rec("A.14 Cdot = -[w x] C (from qdot)", np.abs(Cd_num + skew(w) @ C).max())
    # small-angle error
    dth = rng.normal(size=3)*1e-4
    dq = np.r_[np.sin(np.linalg.norm(dth)/2)*dth/np.linalg.norm(dth), math.cos(np.linalg.norm(dth)/2)]
    qr = qmul(q, dq)
    rec("A.15 2 dq_v vs smo_common.quat_error_vec (1e-4 rad)", np.abs(att.quat_error_vec(q, qr) - 2*dq[:3]).max())
    rec("A.15 2 dq_v - dtheta (1e-4 rad, third order)", np.abs(2*dq[:3] - dth).max())
    rec("A.16 C(dq) ~ I - [dth x] (first order)", np.abs(C_of(dq) - (np.eye(3) - skew(dth))).max())

# Euler 3-2-1 and gimbal lock
psi, theta, phi_ = math.radians(30), math.radians(20), math.radians(10)
def R1(a): return np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])
def R2(a): return np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
def R3(a): return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
Ce = R1(phi_) @ R2(theta) @ R3(psi)
def qax(ax, a):
    e = np.zeros(3); e[ax] = 1; return np.r_[e*math.sin(a/2), math.cos(a/2)]
qe = qmul(qmul(qax(2, psi), qax(1, theta)), qax(0, phi_))
rec("A.17 3-2-1 Euler: q_yaw (x) q_pitch (x) q_roll", same(qe, shepperd(Ce)))
print("Euler 30/20/10 quaternion:", np.round(qe, 6), "(Chapter 2 Problem 2.1: [0.038135, 0.189308, 0.239298, 0.951549])")

# quaternion averaging (MARKLEY-2007): eigenvector of M = sum w q q^T
q0 = rq(); qs = []
for _ in range(50):
    d = rng.normal(size=3)*1e-3
    qs.append(qmul(q0, np.r_[d/2, 1.0]/np.linalg.norm(np.r_[d/2, 1.0]))*rng.choice([-1, 1]))
M = sum(np.outer(x, x) for x in qs)
ev, V = np.linalg.eigh(M); qavg = V[:, -1]
rec("A.18 averaging: eigenvector vs truth (50 x 1 mrad, sign-mixed)", 2*math.degrees(math.acos(min(1, abs(qavg @ q0))))*3600)

for k, v in res.items():
    print(f"{k:58s} {v:.2e}")
print("A.18 is in arcsec (noise-limited, expected ~ 1 mrad/sqrt(50) = 29 arcsec per axis); all others are pure residuals")
