"""WE15.2 analytic side and Problem 15.2 - how well a star-tracker-aided filter
sees the gyro bias, and what averaging its bias state over a calibration arc
leaves behind.

Single-axis discrete Kalman model at the NOMINAL star-tracker rate (1 Hz):
  theta[k+1] = theta[k] + dt*b[k] + w_theta,  var(w_theta) = sigma_v^2 dt
  b[k+1]     = phi*b[k] + w_b,                var(w_b) = sigma_b^2 (1 - phi^2)
  z[k]       = theta[k] + n,                  var(n) = sigma_n^2
with aocs.yaml values: sigma_v = ARW 0.001 deg/sqrt(s), sigma_b = 2.8e-5 deg/s,
tau = 1800 s, sigma_n = NEA 6 arcsec (cross-boresight) or 40 arcsec (roll).
Method 1: iterate the Riccati recursion to steady state. Method 2 (check):
Monte Carlo of the same filter, sample variance of the bias error, and of the
arc-average of the bias estimate (what COM-003 loads).
"""
import math
import numpy as np

DEG = math.pi/180; AS = DEG/3600
sv = 0.001*DEG; sb = 2.8e-5*DEG; tau = 1800.0; dt = 1.0
phi = math.exp(-dt/tau)
F = np.array([[1, dt], [0, phi]]); H = np.array([[1.0, 0.0]])
Q = np.diag([sv**2*dt, sb**2*(1 - phi**2)])
T_ARC = 300.0; SETTLE = 30.0


def steady(sn):
    P = np.diag([(1*DEG)**2, sb**2])
    for _ in range(200000):
        Pm = F @ P @ F.T + Q
        K = Pm @ H.T / (H @ Pm @ H.T + sn**2)
        Pn = (np.eye(2) - K @ H) @ Pm
        if np.max(np.abs(Pn - P)) < 1e-30:
            P = Pn; break
        P = Pn
    Pm = F @ P @ F.T + Q
    K = Pm @ H.T / (H @ Pm @ H.T + sn**2)
    A = (np.eye(2) - K @ H) @ F
    lam = np.sort(np.abs(np.linalg.eigvals(A)))
    return P, K, lam


def mc(sn, n=400, rng=np.random.default_rng(15)):
    P0, K, _ = steady(sn)
    errs, avgs = [], []
    nsteps = int(T_ARC/dt)
    for _ in range(n):
        x = np.array([0.0, rng.normal(0, sb)])
        xh = x + rng.multivariate_normal([0, 0], P0)
        acc, cnt = 0.0, 0
        for k in range(nsteps):
            x = F @ x + rng.multivariate_normal([0, 0], Q)
            xh = F @ xh
            z = x[0] + rng.normal(0, sn)
            xh = xh + (K * (z - xh[0])).ravel()
            if k*dt >= SETTLE:
                acc += xh[1] - x[1]; cnt += 1
        errs.append(xh[1] - x[1]); avgs.append(acc/cnt)
    return np.std(errs), np.std(avgs)


for lab, sn in (("cross-boresight NEA 6 arcsec", 6*AS), ("roll NEA 40 arcsec", 40*AS)):
    P, K, lam = steady(sn)
    sth = math.sqrt(P[0, 0]); sbe = math.sqrt(P[1, 1])
    Tb = -dt/math.log(lam[-1])
    pred = sbe*math.sqrt(2*Tb/(T_ARC - SETTLE)) if Tb < (T_ARC - SETTLE) else sbe
    s_mc, a_mc = mc(sn)
    print(f"{lab}: steady sigma_theta {sth/AS:.2f} arcsec, sigma_b {sbe/DEG:.3e} deg/s "
          f"({sbe/DEG*3600:.4f} deg/h); slow error mode time constant {Tb:.0f} s")
    print(f"   arc-average residual: correlated-noise estimate {pred/DEG:.2e} deg/s; "
          f"Monte Carlo bias error {s_mc/DEG:.3e}, arc-average error {a_mc/DEG:.3e} deg/s")
    for T in (30, 300, 1800):
        print(f"   arc {T:5d} s: Tb/T = {Tb/T:.2f}")
print(f"prior Gauss-Markov sigma_b {sb/DEG:.2e} deg/s; COM-003 residual limit 0.005 deg/s = {0.005/(sb/DEG):.0f} x prior")
