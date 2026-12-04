"""S2 Appendix B -- numerical checks of the derivations collected in the appendix.

B.1 plate-sphere view factor: closed form vs quadrature (nadir, 45 deg, side) at 513 km.
B.2 eclipse fraction: cylindrical formula vs direct geometric count over an orbit; beta = 0 limit beta*/pi.
B.3 radiative cooling of an isolated node: exact t(T) vs explicit integration.
B.4 N-shield effective emittance: series formula vs radiosity chain solved numerically.
B.5 radiating fin: linearised efficiency tanh(mL)/mL (tangent coefficient 4 eps sigma Tb^3) vs solve_bvp of the nonlinear fin.
B.6 explicit Euler on one node: amplification factor 1 - dt/tau; oscillation for dt > tau, divergence for dt > 2 tau.
B.7 Newton Jacobian of the network: analytic vs finite difference (ch13_netlib).
B.8 cooler lift quadratic: root satisfies both balances.
Output appB_checks.json.
"""
import json
import math
from pathlib import Path

import numpy as np

import ch13_netlib as nl

HERE = Path(__file__).resolve().parent
S = nl.SIGMA
out = {}
H = nl.HRATIO
# B.1
def vf_quad(theta, n=1200):
    rho = math.asin(1 / H)
    a = (np.arange(n) + 0.5) * rho / n
    p = (np.arange(2 * n) + 0.5) * math.pi / n
    A, Pp = np.meshgrid(a, p, indexing="ij")
    dx, dz = np.sin(A) * np.cos(Pp), -np.cos(A)
    nx, nz = math.sin(theta), -math.cos(theta)
    c = np.clip(dx * nx + dz * nz, 0, None)
    return float(np.sum(c * np.sin(A)) * (rho / n) * (math.pi / n) / math.pi)
out["B1"] = {k: {"closed": nl.plate_vf(math.cos(t)), "quad": vf_quad(t)} for k, t in
             (("nadir", 0.0), ("tilt45", math.pi / 4), ("side", math.pi / 2))}
out["B1"]["nadir_exact"] = 1 / H ** 2
# B.2
R, h = nl.RE_KM, nl.H_KM
def fcyl(b):
    return math.acos(math.sqrt(h * h + 2 * R * h) / ((R + h) * math.cos(math.radians(b)))) / math.pi
B2 = {}
for b in (0.0, 20.8, 31.2):
    u, sun, rd, lit = nl.orbit_geometry(-b, 200000)
    B2[f"beta{b}"] = {"formula": fcyl(b), "count": float(1 - lit.mean())}
B2["beta_star_over_pi"] = math.asin(R / (R + h)) / math.pi
out["B2"] = B2
# B.3 node C=1000 J/K, eA=0.1 m2 from 300 K to 200 K
C, eA, T0, T1 = 1000.0, 0.1, 300.0, 200.0
t_exact = C / (3 * eA * S) * (1 / T1 ** 3 - 1 / T0 ** 3)
T, t, dt = T0, 0.0, 0.5
while T > T1:
    T -= dt * eA * S * T ** 4 / C
    t += dt
out["B3"] = {"t_exact_s": t_exact, "t_numeric_s": t}
# B.4 N shields eps 0.03 between two eps 0.03 walls: series of N+1 gaps
def eps_eff_series(N, e):
    return 1 / ((N + 1) * (2 / e - 1))
def eps_eff_chain(N, e, Th=300.0, Tc=100.0):
    # solve shield temperatures by bisection on equal flux through each gap
    from scipy.optimize import brentq
    g = 1 / (2 / e - 1)
    def flux_mismatch(q):
        T = Th
        for _ in range(N):
            T4 = T ** 4 - q / (g * S)
            if T4 <= 0:
                return -1.0
            T = T4 ** 0.25
        return g * S * (T ** 4 - Tc ** 4) - q
    q = brentq(flux_mismatch, 1e-9, g * S * (Th ** 4 - Tc ** 4))
    return q / (S * (Th ** 4 - Tc ** 4))
out["B4"] = {f"N{N}": {"series": eps_eff_series(N, 0.03), "chain": eps_eff_chain(N, 0.03)} for N in (0, 1, 5, 20)}
# B.5 fin: Al 1 mm, L = 0.113 m (half of 226 mm, root at one edge), eps 0.87, root 300 K, sink 0 K, both... one side
k5 = json.loads((HERE / "ch05_conductance.json").read_text())["k_293K"]
k = k5["Al6061-T6"]
t_th, e, L, Tb = 0.001, 0.87, 0.113, 300.0   # [ASSUMPTION: 1 mm Al skin, as Ch. 5 WE5.3]
from scipy.integrate import solve_bvp
h_sec = e * S * Tb ** 3            # secant coefficient: e S T^4 = (e S T^3)(T - 0) for a 0 K sink
h_tan = 4 * e * S * Tb ** 3        # tangent coefficient (deviation equation)
m_sec, m_tan = math.sqrt(h_sec / (k * t_th)), math.sqrt(h_tan / (k * t_th))
def ode(x, y):
    return np.vstack([y[1], e * S * y[0] ** 4 / (k * t_th)])
def bc(ya, yb):
    return np.array([ya[0] - Tb, yb[1]])
xs = np.linspace(0, L, 201)
sol = solve_bvp(ode, bc, xs, np.vstack([np.full_like(xs, Tb), np.zeros_like(xs)]), tol=1e-8)
Tn = sol.sol(xs)[0]
q_fin = float(np.trapezoid(e * S * Tn ** 4, xs))
q_root = float(k * t_th * sol.sol(0.0)[1] * -1)
out["B5"] = {"k_W_per_mK": k, "h_secant": h_sec, "mL_secant": m_sec * L, "eta_secant_misused": math.tanh(m_sec * L) / (m_sec * L),
             "mL_tangent": m_tan * L, "eta_tangent": math.tanh(m_tan * L) / (m_tan * L),
             "eta_nonlinear_bvp": q_fin / (e * S * Tb ** 4 * L), "root_flux_check": q_root / q_fin,
             "tip_drop_K": float(Tb - Tn[-1])}
# B.6
tau = 100.0
out["B6"] = {f"dt_over_tau_{r}": {"amplification": 1 - r} for r in (0.4, 1.0, 1.5, 2.0, 2.5)}
# B.7 Jacobian check on the network at a non-uniform state
net = nl.load_network()
q, ea, _ = nl.env_loads(net, -31.2, nl.ENV["nominal"])
Tst = np.linspace(260, 320, len(net.names))
J = nl.jacobian(net, Tst, ea)
Jfd = np.zeros_like(J)
P = nl.case_power(net, "nominal")
for j in range(len(Tst)):
    d = np.zeros(len(Tst)); d[j] = 1e-3
    Jfd[:, j] = (nl.rhs(net, Tst + d, q[0].copy(), ea, P) - nl.rhs(net, Tst - d, q[0].copy(), ea, P)) / 2e-3
out["B7"] = {"max_abs_diff_W_per_K": float(np.max(np.abs(J - Jfd))), "max_abs_J": float(np.max(np.abs(J)))}
# B.8 cooler lift at sink 12 C, imaging
UA, etaP, Q = 100 / 120, 0.23 * 15, 2.0
Th = 285.15
dT = (math.sqrt((Q + etaP) ** 2 + 4 * UA * etaP * Th) - (Q + etaP)) / (2 * UA)
out["B8"] = {"lift_K": dT, "Qc_carnot": etaP * (Th - dT) / dT, "Qc_balance": UA * dT + Q}
(HERE / "appB_checks.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
