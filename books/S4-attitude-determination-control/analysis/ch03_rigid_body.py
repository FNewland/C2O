#!/usr/bin/env python3
"""S4 Chapter 3: attitude kinematics and rigid-body dynamics.

WE3.1  inertia, stowed (configured) and deployed (EXTENSION E1); one wing
       failed to deploy (P3.1)
WE3.2  separation tumble at 14 deg/s: torque-free motion, conservation of
       |H| and T over one orbit, polhode classification, nutation period
WE3.3  gravity-gradient stability in the nominal attitude, stowed and
       deployed: analytic characteristic equations against the eigenvalues
       of a numerically linearised nonlinear model
Also:  intermediate-axis run (Fig 3.3), quaternion norm drift (Fig 3.1, P3.5),
       wheel bias momentum (P3.3), major-axis rule with dissipation (P3.2).

Run:  python3 analysis/ch03_rigid_body.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch02_frames_quaternions import (DEG, MU, RE, load, qmul, skew,  # noqa: E402
                                     R1, R2, R3)

AOCS = load("subsystems/aocs.yaml")
GEOM = load("geometry.yaml")
ORBIT = load("orbit.yaml")
I_CFG = np.array(AOCS["mass_properties"]["inertia_kgm2"], float)
M_SC = float(AOCS["mass_properties"]["mass_kg"])
R_ORB = RE + float(ORBIT["altitude_km"]) * 1e3
N_ORB = math.sqrt(MU / R_ORB ** 3)
PERIOD = 86400.0 / float(ORBIT["tle_line2"].split()[7])
W_MASS = 1.07                                  # kg per wing, eps.yaml comment


def box(m, a, b, c):
    """Uniform box with edges a, b, c along x, y, z."""
    return m / 12 * np.diag([b * b + c * c, a * a + c * c, a * a + b * b])


def wing_plate(m, y_root, span, height, side=+1):
    """Thin plate in the y-z plane from |y| = y_root outward; returns (I about
    its own centroid expressed in body axes, centroid)."""
    yc = side * (y_root + span / 2)
    Ic = m / 12 * np.diag([span ** 2 + height ** 2, height ** 2, span ** 2])
    return Ic, np.array([0.0, yc, 0.0])


def parallel(Ic, m, d):
    d = np.asarray(d, float)
    return Ic + m * ((d @ d) * np.eye(3) - np.outer(d, d))


def composite(parts):
    """parts: list of (mass, I_c, r_c). Returns (mass, CoM, I about CoM)."""
    m = sum(p[0] for p in parts)
    c = sum(p[0] * np.asarray(p[2]) for p in parts) / m
    I = sum(parallel(p[1], p[0], np.asarray(p[2]) - c) for p in parts)
    return m, c, I


def inertia_cases():
    X, Y, Z = (float(s) for s in GEOM["bus"]["size_m"])
    pan_y, pan_z = GEOM["wings"][0]["panel_size_m"]
    span = 2 * pan_y
    bus_m = M_SC - 2 * W_MASS
    Ibus = box(bus_m, X, Y, Z)
    Iw1, c1 = wing_plate(W_MASS, Y / 2, span, pan_z, +1)
    Iw2, c2 = wing_plate(W_MASS, Y / 2, span, pan_z, -1)
    _, _, I_dep = composite([(bus_m, Ibus, [0, 0, 0]), (W_MASS, Iw1, c1), (W_MASS, Iw2, c2)])
    # one wing (-Y) stowed: model its mass as part of a uniform box (its panels
    # fold against the -Y face inside the envelope), the +Y wing deployed
    m1, cf, I_fail = composite([(M_SC - W_MASS, box(M_SC - W_MASS, X, Y, Z), [0, 0, 0]),
                                (W_MASS, Iw1, c1)])
    return dict(box=box(M_SC, X, Y, Z), deployed=I_dep, failed=I_fail, failed_com=cf,
                span_tip=Y / 2 + span, bus_m=bus_m)


def euler_rhs(I, Iinv, w, tau=np.zeros(3), h_w=np.zeros(3)):
    return Iinv @ (tau - np.cross(w, I @ w + h_w))


def qdot(q, w):
    return 0.5 * qmul(q, np.r_[w, 0.0])


def rk4_free(I, w0, h, n, q0=np.array([0, 0, 0, 1.0]), renorm=True):
    Iinv = np.linalg.inv(I)
    w, q = np.array(w0, float), np.array(q0, float)
    W = np.empty((n + 1, 3)); Q = np.empty((n + 1, 4))
    W[0], Q[0] = w, q
    for k in range(n):
        def f(qq, ww):
            return qdot(qq, ww), euler_rhs(I, Iinv, ww)
        k1q, k1w = f(q, w)
        k2q, k2w = f(q + h / 2 * k1q, w + h / 2 * k1w)
        k3q, k3w = f(q + h / 2 * k2q, w + h / 2 * k2w)
        k4q, k4w = f(q + h * k3q, w + h * k3w)
        q = q + h / 6 * (k1q + 2 * k2q + 2 * k3q + k4q)
        w = w + h / 6 * (k1w + 2 * k2w + 2 * k3w + k4w)
        if renorm:
            q /= np.linalg.norm(q)
        W[k + 1], Q[k + 1] = w, q
    return W, Q


def tumble():
    w0 = 14.0 * DEG * np.ones(3) / math.sqrt(3)
    h = 0.5
    n = int(round(PERIOD / h))
    W, Q = rk4_free(I_CFG, w0, h, n)
    return w0, h, W, Q


def tennis_racket(T=600.0, h=0.05):
    """Spin about the intermediate principal axis of the configured tensor."""
    ev, V = np.linalg.eigh(I_CFG)
    Ip = np.diag(ev)                              # principal frame: 1 min, 2 mid, 3 max
    w0 = np.array([1e-3, 0.5, 1e-3])              # rad/s, mostly about the middle axis
    n = int(T / h)
    W, _ = rk4_free(Ip, w0, h, n)
    return np.arange(n + 1) * h, W, ev


def norm_drift(T=3600.0, h=0.5, w_dps=1.0):
    """Norm of the quaternion integrated without renormalisation."""
    w = np.array([w_dps * DEG, 0.0, 0.0])
    n = int(T / h)
    t = np.arange(n + 1) * h
    out = {}
    # explicit Euler
    q = np.array([0, 0, 0, 1.0]); nr = [1.0]
    for _ in range(n):
        q = q + h * qdot(q, w); nr.append(np.linalg.norm(q))
    out["euler"] = np.array(nr)
    # RK4, no renormalisation
    q = np.array([0, 0, 0, 1.0]); nr = [1.0]
    for _ in range(n):
        k1 = qdot(q, w); k2 = qdot(q + h / 2 * k1, w)
        k3 = qdot(q + h / 2 * k2, w); k4 = qdot(q + h * k3, w)
        q = q + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); nr.append(np.linalg.norm(q))
    out["rk4"] = np.array(nr)
    # exponential map (exact for constant w)
    th = np.linalg.norm(w) * h
    dq = np.r_[math.sin(th / 2) * w / np.linalg.norm(w), math.cos(th / 2)]
    q = np.array([0, 0, 0, 1.0]); nr = [1.0]
    for _ in range(n):
        q = qmul(q, dq); nr.append(np.linalg.norm(q))
    out["expmap"] = np.array(nr)
    return t, out


# ---------------------------------------------------------------- GG stability

def k_ratios(I):
    Ix, Iy, Iz = np.diag(I)
    return (Iy - Iz) / Ix, (Iy - Ix) / Iz


def analytic_gg(I):
    """Pitch: s^2 + 3 n^2 (Ix - Iz)/Iy = 0.  Roll-yaw (x along velocity, y orbit
    normal, z nadir axis):  s^4 + (1 + 3 kR + kR kY) n^2 s^2 + 4 kR kY n^4 = 0."""
    Ix, Iy, Iz = np.diag(I)
    kR, kY = k_ratios(I)
    pitch = 3 * (Ix - Iz) / Iy
    b, c = 1 + 3 * kR + kR * kY, 4 * kR * kY
    s2 = np.roots([1, b, c])                       # in units of n^2
    s = np.concatenate([np.sqrt(s2.astype(complex)), -np.sqrt(s2.astype(complex))])
    return dict(kR=kR, kY=kY, pitch_w2=pitch, b=b, c=c, disc=b * b - 4 * c, s_rollyaw=s)


def nonlinear_rhs(x, I, n=N_ORB):
    """x = [roll, pitch, yaw (3-2-1 rel. to LVLH), w_body (inertial, body)].
    Body axes coincide with LVLH axes at zero angles (inertia only matters)."""
    phi, th, psi = x[:3]
    w = x[3:]
    C = R1(phi) @ R2(th) @ R3(psi)                   # body <- LVLH
    w_O = np.array([0.0, -n, 0.0])                   # LVLH rate (y = -orbit normal)
    w_rel = w - C @ w_O
    # 3-2-1 kinematics: w_rel = B(angles) d(angles)/dt
    B = np.array([[1, 0, -math.sin(th)],
                  [0, math.cos(phi), math.sin(phi) * math.cos(th)],
                  [0, -math.sin(phi), math.cos(phi) * math.cos(th)]])
    ang_dot = np.linalg.solve(B, w_rel)
    zb = C @ np.array([0, 0, 1.0])
    tau = 3 * n * n * np.cross(zb, I @ zb)
    wdot = np.linalg.solve(I, tau - np.cross(w, I @ w))
    return np.r_[ang_dot, wdot]


def numeric_gg(I, n=N_ORB):
    x0 = np.r_[0, 0, 0, np.array([0.0, -n, 0.0])]
    eps = 1e-7
    J = np.zeros((6, 6))
    f0 = nonlinear_rhs(x0, I, n)
    for j in range(6):
        dx = np.zeros(6); dx[j] = eps
        J[:, j] = (nonlinear_rhs(x0 + dx, I, n) - f0) / eps
    return np.linalg.eigvals(J) / n, np.max(np.abs(f0))


def gg_region(kR, kY):
    """Returns 'Lagrange', 'DeBra-Delp', or the failing condition."""
    pitch_ok = kR > kY
    b, c = 1 + 3 * kR + kR * kY, 4 * kR * kY
    ry_ok = (c > 0) and (b > 0) and (b * b - 4 * c > 0)
    if pitch_ok and ry_ok:
        return "Lagrange" if kY > 0 else "DeBra-Delp"
    if not pitch_ok and not ry_ok:
        return "pitch and roll-yaw unstable"
    return "pitch unstable" if not pitch_ok else "roll-yaw unstable"


def main():
    print("=" * 72 + "\nWE3.1 inertia\n" + "=" * 72)
    cases = inertia_cases()
    ev, V = np.linalg.eigh(I_CFG)
    print("configured tensor:\n", I_CFG)
    print("principal moments [kg m2]:", np.round(ev, 5))
    for i in range(3):
        v = V[:, i] * np.sign(V[np.argmax(np.abs(V[:, i])), i])
        j = int(np.argmax(np.abs(v)))
        print(f"  axis {i}: {np.round(v, 4)}  ~ body {'XYZ'[j]}, misalignment {math.degrees(math.acos(abs(v[j]))):.2f} deg")
    print("uniform box:", np.round(np.diag(cases['box']), 4), " ratio cfg/box",
          np.round(np.diag(I_CFG) / np.diag(cases['box']), 3))
    Id = cases["deployed"]
    print("deployed (E1):", np.round(np.diag(Id), 4), f" wing tip at |y| = {cases['span_tip']:.3f} m, bus {cases['bus_m']:.2f} kg")
    print(f"  ratio deployed/stowed: {np.round(np.diag(Id)/np.diag(I_CFG), 2)}")
    If = cases["failed"]
    evf, Vf = np.linalg.eigh(If)
    print("one wing failed (+Y deployed, -Y stowed):", np.round(np.diag(If), 4),
          " CoM", np.round(cases['failed_com'] * 1e3, 1), "mm; principal", np.round(evf, 4))
    print(f"  off-diagonal max {np.max(np.abs(If - np.diag(np.diag(If)))):.2e}")
    # check: plate parallel-axis term alone
    yc = cases['span_tip'] - GEOM['wings'][0]['panel_size_m'][0]
    print(f"CHECK parallel-axis term 2 m yc^2 = {2*W_MASS*yc**2:.3f} kg m2 (yc = {yc:.3f} m)")
    print(f"CHECK trace inequality (each Ii <= sum of others): stowed {all(2*np.diag(I_CFG) <= np.trace(I_CFG))}, deployed {all(2*np.diag(Id) <= np.trace(Id))}")

    print("\n" + "=" * 72 + "\nWE3.2 separation tumble, torque-free, one orbit\n" + "=" * 72)
    w0, h, W, Q = tumble()
    T = 0.5 * np.einsum("ij,jk,ik->i", W, I_CFG, W)
    Hb = W @ I_CFG.T
    # inertial H: rotate to inertial frame with C(q)^T
    from ch02_frames_quaternions import q2dcm
    Hi = np.array([q2dcm(q).T @ hb for q, hb in zip(Q, Hb)])
    Hm = np.linalg.norm(Hb, axis=1)
    print(f"w0 = {np.round(w0, 5)} rad/s (|w| = 14 deg/s, equal split), h = {h} s, {len(W)-1} steps = 1 orbit ({PERIOD:.0f} s)")
    print(f"T0 = {T[0]:.6e} J, |H|0 = {Hm[0]:.6e} N m s")
    print(f"CHECK rel. drift over one orbit: T {abs(T[-1]-T[0])/T[0]:.1e}, |H| {abs(Hm[-1]-Hm[0])/Hm[0]:.1e}, "
          f"inertial H vector {np.linalg.norm(Hi[-1]-Hi[0])/Hm[0]:.1e}")
    D = Hm[0] ** 2 / (2 * T[0])
    print(f"effective inertia H^2/2T = {D:.5f} kg m2 vs principal {np.round(ev, 4)} -> polhode about the "
          f"{'maximum' if D > ev[1] else 'minimum'}-inertia axis")
    print(f"rate magnitude range over orbit: {np.degrees(np.linalg.norm(W,axis=1)).min():.2f} to {np.degrees(np.linalg.norm(W,axis=1)).max():.2f} deg/s")
    # nutation period: zero crossings of w component along mid axis (principal)
    wp = W @ V
    sgn = np.sign(wp[:, 1])
    zc = np.where(np.diff(sgn) != 0)[0]
    if len(zc) > 2:
        per = 2 * np.mean(np.diff(zc)) * h
        print(f"polhode period (mid-axis rate sign changes) ~ {per:.1f} s")
    # momentum direction: nutation (cone) angle of max axis about H
    hhat = Hi[0] / Hm[0]
    ang = [math.degrees(math.acos(np.clip(abs(q2dcm(q).T @ V[:, 2] @ hhat), -1, 1))) for q in Q[::20]]
    print(f"angle between max-inertia axis and H: {min(ang):.1f} to {max(ang):.1f} deg")
    # 0.5 deg/s DETUMBLE exit means |H| =
    print(f"momentum at the 0.5 deg/s exit about the max axis: {ev[2]*0.5*DEG*1e3:.3f} mN m s; tumble |H|0 / wheel capacity 29.95 mN m s = {Hm[0]/29.95e-3:.2f}")

    print("\n" + "=" * 72 + "\nIntermediate-axis run (Fig 3.3)\n" + "=" * 72)
    t, Wt, evp = tennis_racket()
    flips = np.where(np.diff(np.sign(Wt[:, 1])) != 0)[0]
    print(f"spin 0.5 rad/s about mid axis (I = {evp[1]:.4f}); sign reversals of w2 at t =",
          np.round(t[flips][:4], 1), "s")
    # linear growth rate of perturbation: lambda^2 = w^2 (I2-I1)(I3-I2)/(I1 I3)
    I1, I2, I3 = evp
    lam = 0.5 * math.sqrt((I2 - I1) * (I3 - I2) / (I1 * I3))
    print(f"CHECK linear growth rate lambda = w sqrt((I2-I1)(I3-I2)/(I1 I3)) = {lam:.4f} s^-1 (e-fold {1/lam:.1f} s)")
    # stable spins: about max and min axes the same formula gives imaginary lambda
    for ax_name, (a, b, c) in (("max", (I3, I1, I2)), ("min", (I1, I2, I3))):
        pass

    print("\n" + "=" * 72 + "\nNorm drift (Fig 3.1, P3.5)\n" + "=" * 72)
    t, nd = norm_drift()
    for k, v in nd.items():
        print(f"{k:7s}: |q|-1 after 1 h = {v[-1]-1:.3e}")
    i = int(np.argmax(nd["euler"] - 1 >= 1e-3))
    a = (0.5 * 1.0 * DEG / 2) ** 2
    k_cf = 2 * math.log(1.001) / math.log(1 + a)
    print(f"Euler: |q| drifts by 1e-3 after {t[i]:.1f} s (closed form (1+(h w/2)^2)^(k/2): {k_cf:.1f} steps = {k_cf*0.5:.1f} s)")
    j = np.argmax(np.abs(nd["rk4"] - 1) >= 1e-12) if np.any(np.abs(nd["rk4"] - 1) >= 1e-12) else None
    # RK4 per-step norm factor for constant w (analytic): |1 + x + x^2/2 + x^3/6 + x^4/24| with x = h Omega/2
    x = 0.5 * 1.0 * DEG / 2
    re = 1 - x * x / 2 + x ** 4 / 24
    im = x - x ** 3 / 6
    g = math.hypot(re, im)
    print(f"RK4 per-step norm factor (closed form) = 1 - {1-g:.3e}; after 7200 steps {g**7200 - 1:.3e}")

    print("\n" + "=" * 72 + "\nP3.3 wheel bias momentum in the body\n" + "=" * 72)
    rw = AOCS["reaction_wheels"]
    el = 30 * DEG
    A = np.array([[math.cos(el) * math.cos(az * DEG), math.cos(el) * math.sin(az * DEG), math.sin(el)]
                  for az in (45, 135, 225, 315)]).T
    hb = rw["rotor_inertia_kgm2"] * rw["nominal_speed_rpm"] * 2 * math.pi / 60
    hw = hb * np.array([1, -1, 1, -1])
    print(f"bias momentum per wheel {hb*1e3:.3f} mN m s; body sum A h = {np.round(A @ hw * 1e3, 12)} mN m s")
    print(f"with signs [+,+,+,+]: {np.round(A @ (hb*np.ones(4)) * 1e3, 3)} mN m s")
    print("null space of A:", np.round(np.linalg.svd(A)[2][-1], 4))
    hz = A @ (hb * np.ones(4))
    tg = np.cross(np.array([0, N_ORB, 0]), hz)
    print(f"P3.4 gyroscopic torque w x (A h) for all-positive bias at body rate n about +Y: {np.round(tg*1e6, 3)} uN m (|.| {np.linalg.norm(tg):.4e} N m)")
    print(f"P3.7 FINE_POINT omega_n 0.08 rad/s; a 10x separation puts the first flexible mode above {0.8:.2f} rad/s = {0.8/(2*math.pi):.3f} Hz")

    print("\n" + "=" * 72 + "\nWE3.3 gravity-gradient stability (nominal attitude)\n" + "=" * 72)
    print(f"n = {N_ORB:.5e} rad/s")
    for name, I in (("stowed (configured diagonal)", np.diag(np.diag(I_CFG))),
                    ("deployed (E1)", np.diag(np.diag(Id))),
                    ("one wing failed", np.diag(np.diag(If)))):
        a = analytic_gg(I)
        num, f0 = numeric_gg(I)
        print(f"{name}: kR = {a['kR']:+.3f}, kY = {a['kY']:+.3f} -> {gg_region(a['kR'], a['kY'])}")
        print(f"   pitch w^2/n^2 = {a['pitch_w2']:.3f} (pitch libration {math.sqrt(max(a['pitch_w2'],0)):.3f} n = "
              f"{2*math.pi/ (math.sqrt(max(a['pitch_w2'],1e-12))*N_ORB):.0f} s period)")
        print(f"   roll-yaw b = {a['b']:.3f}, c = {a['c']:.3f}, disc = {a['disc']:.3f}; analytic s/n =",
              np.round(np.sort_complex(a['s_rollyaw']), 4))
        print("   numerical eigenvalues s/n =", np.round(np.sort_complex(num), 4), f"(equilibrium residual {f0:.1e})")
        osc = [abs(x.imag) for x in a['s_rollyaw'] if abs(x.imag) > 1e-9]
        if osc:
            print(f"   roll-yaw oscillation {max(osc):.4f} n -> period {2*math.pi/(max(osc)*N_ORB):.0f} s")
        re_max = max(np.real(num))
        if re_max > 1e-6:
            print(f"   fastest divergence e-fold time {1/(re_max*N_ORB):.0f} s = {1/(re_max*N_ORB)/PERIOD:.2f} orbit")
    # limiting case: symmetric body
    a = analytic_gg(np.eye(3) * 0.1)
    print(f"CHECK symmetric body: kR = kY = 0, pitch w^2 = {a['pitch_w2']}, roll-yaw s/n =",
          np.round(np.sort_complex(a['s_rollyaw']), 4), "(free nutation at n, zero torque)")
    return dict(cases=cases)


if __name__ == "__main__":
    main()
