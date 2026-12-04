"""Appendix D - numerical checks of the longer derivations.
D.1 gravity-gradient torque: closed form 3mu/r^3 n x I n against the exact
    torque on a cloud of point masses (sum of r_i x F_i).
D.2 gyrostat: inertial momentum conserved while internal wheel torque acts.
D.3 tracker-gyro filter steady state: continuous (Kalman-Bucy) closed form
    against the discrete Riccati at a small step and at the EOSAT-1 1 s step.
D.4 B-dot: omega . tau = -k |omega x B|^2 for random cases.
D.5 cross-product dump, planar model: eigenvalues -k/2 +- sqrt(k^2/4 - wB^2)
    against direct integration of h' = -k h_perp with a rotating field.
D.6 Helmholtz: d^2B/dz^2 = 0 at the centre when d = R; centre field.
"""
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import solve_continuous_are

rng = np.random.default_rng(94)
MU = 3.986004418e14; RE = 6378.137e3

print("== D.1 gravity gradient ==")
r = RE + 513e3
pts = rng.normal(size=(400, 3))*np.array([0.05, 0.11, 0.18]); ms = rng.uniform(0.01, 0.05, 400)
cm = (ms[:, None]*pts).sum(0)/ms.sum(); pts -= cm
I = sum(mi*((p @ p)*np.eye(3) - np.outer(p, p)) for mi, p in zip(ms, pts))
worst = 0
for _ in range(20):
    n = rng.normal(size=3); n /= np.linalg.norm(n)        # unit vector body->Earth centre (nadir)
    Rc = -r*n                                            # Earth centre to CoM is +r(-n)... CoM position from Earth = -r*n_hat_nadir
    tau_exact = np.zeros(3)
    for mi, p in zip(ms, pts):
        Rv = Rc + p
        F = -MU*mi*Rv/np.linalg.norm(Rv)**3
        tau_exact += np.cross(p, F)
    tau_cf = 3*MU/r**3*np.cross(n, I @ n)
    worst = max(worst, np.linalg.norm(tau_exact - tau_cf)/np.linalg.norm(tau_cf))
print(f"relative difference exact vs closed form (20 directions): {worst:.2e} (expected O(size/r) ~ {0.2/r:.1e})")

print("== D.2 gyrostat ==")
Ib = np.diag([0.180, 0.150, 0.060]); A = np.array([[0.6124, -0.6124, -0.6124, 0.6124],
                                                   [0.6124, 0.6124, -0.6124, -0.6124], [0.5]*4])
def f(t, y):
    q = y[:4]/np.linalg.norm(y[:4]); w = y[4:7]; hw = y[7:]
    tw = 1e-4*np.array([math.sin(0.01*t), math.cos(0.013*t), -math.sin(0.02*t), 0.3])   # internal motor torques
    hb = A @ hw
    wd = np.linalg.solve(Ib, -A @ tw - np.cross(w, Ib @ w + hb))
    x, yq, z, s = q
    qd = 0.5*np.array([s*w[0]+yq*w[2]-z*w[1], s*w[1]-x*w[2]+z*w[0], s*w[2]+x*w[1]-yq*w[0], -x*w[0]-yq*w[1]-z*w[2]])
    return np.r_[qd, wd, tw]
def Hi(y):
    x, yq, z, s = y[:4]/np.linalg.norm(y[:4])
    C = np.array([[1-2*(yq*yq+z*z), 2*(x*yq+z*s), 2*(x*z-yq*s)], [2*(x*yq-z*s), 1-2*(x*x+z*z), 2*(yq*z+x*s)], [2*(x*z+yq*s), 2*(yq*z-x*s), 1-2*(x*x+yq*yq)]])
    return C.T @ (Ib @ y[4:7] + A @ y[7:])
y0 = np.r_[0, 0, 0, 1, 0.01, -0.02, 0.005, 6.5e-3, -6.5e-3, 6.5e-3, -6.5e-3]
sol = solve_ivp(f, [0, 2000], y0, rtol=1e-11, atol=1e-13)
print(f"inertial |H| drift over 2000 s with internal torques: {np.linalg.norm(Hi(sol.y[:, -1]) - Hi(y0))/np.linalg.norm(Hi(y0)):.2e}")

print("== D.3 filter steady state (single axis, tracker + gyro) ==")
DEG = math.pi/180; AS = DEG/3600
sv = 0.001*DEG; sb = 2.8e-5*DEG; tau = 1800.0; sn = 6*AS
for dt in (0.01, 1.0):
    q1 = sv**2; q2 = 2*sb**2/tau; R = sn**2*dt
    P12 = math.sqrt(q2*R); P11 = math.sqrt(R*(q1 + 2*P12)); P22 = math.sqrt(q2)*math.sqrt(q1 + 2*P12)
    Ac = np.array([[0, 1], [0, -1/tau]]); Pcare = solve_continuous_are(Ac.T, np.array([[1.0], [0.0]]), np.diag([q1, q2]), np.array([[R]]))
    phi = math.exp(-dt/tau); F = np.array([[1, dt], [0, phi]]); Q = np.diag([q1*dt, sb**2*(1-phi**2)]); H = np.array([[1.0, 0]])
    P = np.diag([1e-6, sb**2])
    for _ in range(400000 if dt < 0.1 else 50000):
        Pm = F @ P @ F.T + Q; K = Pm @ H.T/(H @ Pm @ H.T + sn**2); P = (np.eye(2) - K @ H) @ Pm
    print(f"dt = {dt}: closed form (random-walk bias) sigma_theta {math.sqrt(P11)/AS:.3f} arcsec, sigma_b {math.sqrt(P22)/DEG:.3e} deg/s; "
          f"CARE with Gauss-Markov bias {math.sqrt(Pcare[0,0])/AS:.3f}, {math.sqrt(Pcare[1,1])/DEG:.3e}; "
          f"discrete Riccati (after update) {math.sqrt(P[0,0])/AS:.3f}, {math.sqrt(P[1,1])/DEG:.3e}")

print("== D.4 B-dot dissipation ==")
k = 5e5; mx = 0
for _ in range(1000):
    w = rng.normal(size=3)*0.1; B = rng.normal(size=3)*3e-5
    Bdot = -np.cross(w, B); m = -k*Bdot; t = np.cross(m, B)
    mx = max(mx, abs(w @ t + k*np.linalg.norm(np.cross(w, B))**2)/(k*np.linalg.norm(np.cross(w, B))**2))
print(f"max relative residual of w.tau = -k|w x B|^2: {mx:.1e}")
w = np.array([0.10, 0.05, 0]); B = np.array([20e-6, 0, -30e-6]); m = -k*(-np.cross(w, B)); t = np.cross(m, B)
print(f"Chapter 9 case: m {m}, tau {t}, w.tau {w @ t:.4e} W")

print("== D.5 cross-product dump, planar ==")
wB = 2*1.1037e-3
for kk in (0.5*wB, 0.91*wB, 2*wB, 4*wB, 20*wB):
    disc = kk**2/4 - wB**2
    lam = (-kk/2 + math.sqrt(disc)) if disc > 0 else -kk/2
    def rhs(t, h):
        b = np.array([math.cos(wB*t), math.sin(wB*t)]); return -kk*(h - (h @ b)*b)
    T = 12/abs(lam)
    s = solve_ivp(rhs, [0, T], [1.0, 0.3], rtol=1e-10, atol=1e-14, dense_output=True)
    ts = np.linspace(0.5*T, T, 200); hn = np.linalg.norm(s.sol(ts), axis=0)
    rate = -np.polyfit(ts, np.log(hn), 1)[0]
    print(f"k/wB = {kk/wB:5.2f}: eigenvalue decay {abs(lam):.4e} 1/s, integrated {rate:.4e} 1/s; asymptotes k/2 {kk/2:.3e}, wB^2/k {wB**2/kk:.3e}")
print(f"optimum k = 2 wB = {2*wB:.3e} 1/s, e-folding 1/wB = {1/wB:.0f} s")

print("== D.6 Helmholtz ==")
R = 0.5
def Bz(z, d): return sum(R**2/(2*(R**2 + (z - zc)**2)**1.5) for zc in (-d/2, d/2))   # mu0 N I = 1
for d in (0.8*R, R, 1.2*R):
    h = 1e-4
    dd = (Bz(h, d) - 2*Bz(0, d) + Bz(-h, d))/h**2
    print(f"d/R = {d/R:.1f}: second derivative at centre {dd:+.4e} (relative {dd*R**2/Bz(0,d):+.3e})")
print(f"centre field at d = R, mu0 N I = 1: B0 R = {Bz(0, R)*R:.6f}; (4/5)^1.5 = {(4/5)**1.5:.6f}")
