"""Reviewer's independent recomputation of key S2 results (REVIEW.md, step 2).

Each check uses a different route from the author's script: Monte Carlo or numerical
quadrature against a closed form, direct ODE integration against an eigenvalue formula,
or a limiting case. Writes review_independent_checks.json beside this file.
Run: python3 analysis/review_independent_checks.py   (numpy, scipy)
"""
import json, math, warnings
warnings.filterwarnings('ignore')
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
SIG = 5.670374419e-8
R, h = 6371.0, 513.0
rng = np.random.default_rng(20261203)
out = {}

# 1. Eclipse fraction, cylindrical shadow, by sampling orbit points (author: closed form)
def ecl_frac_sampled(beta_deg, Re=R, n=400000):
    b = math.radians(beta_deg); r = Re + h
    u = np.linspace(0, 2*np.pi, n, endpoint=False)
    # Sun direction in orbit frame: (cos b, 0, sin b); position (cos u, sin u, 0)*r
    s = np.array([math.cos(b), 0, math.sin(b)])
    p = np.stack([np.cos(u), np.sin(u), np.zeros_like(u)], 1) * r
    along = p @ s
    perp = np.linalg.norm(p - np.outer(along, s), axis=1)
    return float(np.mean((along < 0) & (perp < Re)))
out["eclipse_fraction_beta_20.75"] = ecl_frac_sampled(20.754)
out["eclipse_fraction_beta_31.17"] = ecl_frac_sampled(31.166)
out["eclipse_fraction_beta_0"] = ecl_frac_sampled(0.0)

# 2-4. Earth view factors by Monte Carlo cosine-weighted rays (author: closed form)
def vf_mc(theta_deg, n=2_000_000):
    rr = (R + h) / R
    u1, u2 = rng.random(n), rng.random(n)
    st = np.sqrt(u1); ct = np.sqrt(1 - u1); ph = 2*np.pi*u2
    d_local = np.stack([st*np.cos(ph), st*np.sin(ph), ct], 1)  # about +z = plate normal
    th = math.radians(theta_deg)  # tilt from nadir, nadir = -x direction in world
    # plate normal n = rotate nadir (-1,0,0) by th about z
    nvec = np.array([-math.cos(th), math.sin(th), 0.0])
    a = np.array([0, 0, 1.0]); t1 = np.cross(nvec, a); t1 /= np.linalg.norm(t1); t2 = np.cross(nvec, t1)
    d = d_local[:, :1]*t1 + d_local[:, 1:2]*t2 + d_local[:, 2:3]*nvec
    o = np.array([rr, 0, 0])  # Earth radius = 1 at origin
    b = d @ o; c = o @ o - 1
    hit = (b*b - c > 0) & (b < 0)
    return float(hit.mean())
out["F_nadir_MC"] = vf_mc(0); out["F_side_MC"] = vf_mc(90)
out["F_nadir_closed_sin2"] = (R/(R+h))**2
# orientation average: sphere F = (1 - sqrt(1-(R/r)^2))/2
out["F_sphere_closed"] = 0.5*(1 - math.sqrt(1 - (R/(R+h))**2))
ths = np.degrees(np.arccos(rng.uniform(-1, 1, 3000)))
out["F_sphere_MC_orient_avg"] = float(np.mean([vf_mc(t, 4000) for t in ths]))

# 5. Ideal MLI: solve N floating shields between 300 K and 0 K walls, all eps 0.03, by Newton on T^4
def mli_eff(N=20, e=0.03, Th=300.0):
    # unknown shield E=sigT^4; series grey gaps q = (E_i - E_{i+1})/(2/e-1)
    Rg = 2/e - 1; n = N + 2
    A = np.zeros((n, n)); bvec = np.zeros(n)
    A[0, 0] = 1; bvec[0] = SIG*Th**4; A[-1, -1] = 1; bvec[-1] = 0
    for i in range(1, n-1):
        A[i, i-1] = 1; A[i, i] = -2; A[i, i+1] = 1
    E = np.linalg.solve(A, bvec)
    q = (E[0]-E[1])/Rg
    return q/(SIG*Th**4)
out["mli_eps_eff_N20_eps0.03"] = mli_eff()

# 6. Single-node body temperatures from Q_env (author: same formula) -> check by ODE transient mean
eA, C = 0.24704118, 9013.2
for case, Q, P in (("hot", 67.15491556956839, 41.6), ("nominal", 62.65228377916003, 23.7), ("cold", 58.26517300076604, 7.7)):
    Teq = ((Q+P)/(SIG*eA))**0.25 - 273.15
    sol = solve_ivp(lambda t, T: [(Q+P - SIG*eA*T[0]**4)/C], (0, 3e5), [250.0], rtol=1e-9)
    out[f"single_node_{case}_C"] = [Teq, float(sol.y[0, -1] - 273.15)]

# 7. OBC time constant and authority, from tcs.yaml numbers directly
G_rad = 4*SIG*0.01*288.15**3
out["obc_tau_s"] = 0.35*900/(0.6 + G_rad); out["obc_authority_K"] = 4/(0.6 + G_rad)
out["battery_authority_K"] = 8/0.30

# 8. Two-node critical explicit step by direct explicit-Euler experiment (author: eigenvalues)
def two_node_dtcrit():
    C1 = 0.12*900; C2 = 3.2*896
    G = 0.6 + 4*SIG*0.01*288.15**3
    h1 = 4*SIG*0.0226*(0.8*0.85+0.2*0.92)*288.15**3
    M = np.array([[-(G+h1)/C1, G/C1], [G/C2, -G/C2]])
    lam = max(abs(np.linalg.eigvals(M)))
    def grows(dt):
        x = np.array([1.0, -1.0])
        for _ in range(4000): x = x + dt*M@x
        nx = np.linalg.norm(x)
        return (not np.isfinite(nx)) or nx > 1e3
    lo, hi = 10.0, 1000.0
    for _ in range(40):
        mid = 0.5*(lo+hi)
        if grows(mid): hi = mid
        else: lo = mid
    return 2/lam, lo
out["two_node_dt_crit_eig_vs_experiment_s"] = two_node_dtcrit()

# 9. Perpendicular unit squares sharing an edge: Monte Carlo of the double-area integral (author: closed form)
def perp_mc(n=4_000_000):
    x1, y1 = rng.random(n), rng.random(n)   # surface 1 in z=0 plane, normal +z
    y2, z2 = rng.random(n), rng.random(n)   # surface 2 in x=0 plane, normal +x
    dx, dy, dz = -x1, y2-y1, z2
    r2 = dx*dx + dy*dy + dz*dz
    f = (dz)*(-dx)/(np.pi*r2*r2)
    return float(f.mean()), float(f.std()/math.sqrt(n))
out["perp_squares_MC"] = perp_mc()

# 10. Face properties, cell extraction, heater rates
out["px_alpha_eps"] = [0.73*0.91+0.27*0.17, 0.73*0.85+0.27*0.92]
out["mz_alpha_eps"] = [0.85*0.17+0.15*0.90, 0.85*0.92+0.15*0.88]
out["cell_alpha_drop_K_over_S"] = 291.2094/1361
out["stuck_rate_K_per_min"] = {"battery": 8/540*60, "obc": 4/315*60, "catbed": 12/50*60}
# 11. Solar flux at perihelion/aphelion
out["S_perihelion_aphelion"] = [1361/0.98329**2, 1361/1.01671**2]
# 12. FPA cooler Carnot COP at -15 C with 27 K lift
out["cooler_carnot_cop"] = 258.15/27
# 13. Radiator plate equilibrium at alpha/eps = 1 sun-normal, insulated back
out["T_plate_alpha_eps_1_K"] = (1361/SIG)**0.25

(HERE / "review_independent_checks.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in out.items(): print(k, v)
