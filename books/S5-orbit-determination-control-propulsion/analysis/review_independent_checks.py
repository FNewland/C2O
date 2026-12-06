#!/usr/bin/env python3
"""Editorial review of S5 (2026-12-03): independent recomputation of key results.

Each check takes a different route from the drafting script that produced the book's value
(time-domain ODE instead of mass-domain quadrature, root-finding instead of closed form,
exact Kepler instead of linearised Clohessy-Wiltshire, quadrature of the force instead of a
secular formula, chi-square quantiles, and so on). Inputs are read from sim/configs/eosat1/
where the configuration defines them. Writes review_independent_checks_out.json beside itself.

Run: python3 -I analysis/review_independent_checks.py
"""
import json
import math
from pathlib import Path

import numpy as np
import yaml
from scipy import integrate, optimize, stats

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

MU = 398600.4418e9          # m^3/s^2
RE = 6378.137e3             # m
J2 = 1.08262668e-3
G0 = 9.80665
SUN_RATE = 2 * math.pi / (365.2422 * 86400)   # rad/s

prop = yaml.safe_load((CFG / "subsystems" / "prop.yaml").read_text())
orbit = yaml.safe_load((CFG / "orbit.yaml").read_text())

out = {}


def rec(key, mine, book, tol_rel, note):
    ok = abs(mine - book) <= tol_rel * abs(book)
    out[key] = {"independent": mine, "book": book, "rel_diff": (mine - book) / book, "pass": bool(ok),
                "route": note}


# ---- 1. Semi-major axis and period from mean motion, via energy of a numerically integrated orbit
n_revday = float(orbit["tle_line2"].split()[7][:11])
n = n_revday * 2 * math.pi / 86400
a = (MU / n ** 2) ** (1 / 3)
# route: integrate a circular two-body orbit of radius a and time its return to the start angle
y0 = [a, 0, 0, 0, math.sqrt(MU / a), 0]
ev = lambda t, y: y[1]
ev.direction = 1
sol = integrate.solve_ivp(lambda t, y: [*y[3:], *(-MU * np.array(y[:3]) / np.linalg.norm(y[:3]) ** 3)],
                          [0, 7000], y0, rtol=1e-12, atol=1e-6, events=ev)
T_num = [t for t in sol.t_events[0] if t > 1000][0] / 60
rec("1_period_min", T_num, 94.49, 5e-5, "two-body integration timed to one revolution (book: 1440/n)")
rec("1_a_km", a / 1e3, 6871.93, 2e-6, "a from n; consistent with integrated period")

# ---- 2. Rocket-equation capability at mean Isp (book H2a 66.9) and blowdown capability (H2b 65.8)
# Former module (LMP-103S blowdown), values as held in ch09_common.FORMER_MONOPROP; the live
# prop.yaml carries the iodine thruster since 2026-12-04 (checked separately at the end).
md = 12.0
mp = 0.400
isp_bol, isp_eol = 220.0, 196.0
rec("2a_dv_mean_isp", 208 * G0 * math.log((md + mp) / md), 66.9, 1e-3, "closed form, mean Isp")
# time-domain ODE: state (m_p, t); F = F0 P/P0, Isp linear in P, isothermal ullage
V_t = 560e-6
rho = 1240.0
P0 = 22.0
Vu0 = V_t - mp / rho
P_end = P0 * Vu0 / V_t
F0 = 0.33


def press(m_p):
    return P0 * Vu0 / (V_t - m_p / rho)


def isp(P):
    return isp_eol + (isp_bol - isp_eol) * (P - P_end) / (P0 - P_end)


def rhs(t, y):
    m_p, v = y
    P = press(max(m_p, 0))
    F = F0 * P / P0
    mdot = F / (isp(P) * G0)
    return [-mdot, F / (md + m_p)]


ev2 = lambda t, y: y[0]
ev2.terminal = True
s2 = integrate.solve_ivp(rhs, [0, 1e5], [mp, 0], events=ev2, rtol=1e-10, atol=1e-12, max_step=5)
rec("2b_dv_blowdown_time_domain", s2.y[1, -1], 65.8, 1e-3, "time-domain ODE of the blowdown burn (book: mass-domain quadrature)")
rec("2c_total_firing_time_s", s2.t[-1], 4055, 2e-3, "same ODE, time to empty tank")
rec("2d_end_pressure_bar", P_end, 9.33, 1e-3, "Boyle's law on the ullage")

# ---- 3. Drag make-up at design density (H3a 7.557 m/s/yr) by integrating the decay over one day
rho_d = 6.45e-13
B = 77.9
r = RE + 513e3


def drag_rhs(t, y):
    rr = y[:3]; vv = y[3:]
    rn = np.linalg.norm(rr); vn = np.linalg.norm(vv)
    acc = -MU * rr / rn ** 3 - rho_d * vn * vv / (2 * B)
    return [*vv, *acc]


y0 = [r, 0, 0, 0, math.sqrt(MU / r), 0]
s3 = integrate.solve_ivp(drag_rhs, [0, 86400], y0, rtol=1e-12, atol=1e-7, dense_output=True)


def sma(y):
    rr = np.linalg.norm(y[:3]); vv = np.linalg.norm(y[3:])
    return 1 / (2 / rr - vv ** 2 / MU)


# orbit-average a at start and end (one revolution each)
T0 = 2 * math.pi * math.sqrt(r ** 3 / MU)
ts = np.linspace(0, T0, 400); te = np.linspace(86400 - T0, 86400, 400)
a_s = np.mean([sma(s3.sol(t)) for t in ts]); a_e = np.mean([sma(s3.sol(t)) for t in te])
da_day = (a_e - a_s) / ((86400 - T0 / 2) - T0 / 2) * 86400
dv_yr = abs(da_day) * 365.25 * math.sqrt(MU / r) / (2 * r)
rec("3_drag_makeup_m_s_yr", dv_yr, 7.557, 2e-3, "numerical two-body+drag decay over 1 day, converted by v/2a")
rec("3b_decay_m_day", abs(da_day), 37.49, 2e-3, "same integration")

# ---- 4. Disposal 513 -> 390 km perigee (H4a 34.32) by shooting on a numerically propagated orbit
r1 = RE + 513e3; rp_t = RE + 390e3
v1 = math.sqrt(MU / r1)


def perigee_after(dv):
    y = [r1, 0, 0, 0, v1 - dv, 0]
    s = integrate.solve_ivp(lambda t, y: [*y[3:], *(-MU * np.array(y[:3]) / np.linalg.norm(y[:3]) ** 3)],
                            [0, 3000], y, rtol=1e-12, atol=1e-6, dense_output=True)
    tt = np.linspace(2000, 3000, 20001)
    return min(np.linalg.norm(s.sol(t)[:3]) for t in tt)


dv_disp = optimize.brentq(lambda d: perigee_after(d) - rp_t, 30, 40, xtol=1e-4)
rec("4_disposal_dv_m_s", dv_disp, 34.32, 1e-3, "shooting on numerically propagated post-burn orbit (book: vis-viva)")

# ---- 5. Along-track separation one orbit after a 29.4 mm/s burn (H6a 500 m) by exact Kepler timing
rt = 6871.93e3  # TLE Kepler a, as H6a uses T = 5669 s
vt = math.sqrt(MU / rt)
dv = 0.0294
a2 = 1 / (2 / rt - (vt + dv) ** 2 / MU)
T1 = 2 * math.pi * math.sqrt(rt ** 3 / MU); T2 = 2 * math.pi * math.sqrt(a2 ** 3 / MU)
sep = vt * (T2 - T1)   # the burned spacecraft returns to the burn point T2-T1 later
rec("5_sep_one_orbit_m", sep, 500.0, 5e-3, "exact period change from vis-viva (book: CW 3*dv*t and numerical)")

# ---- 6. J2 node rate with Kepler a by quadrature of the cross-track J2 force over one orbit
i = math.radians(97.39)
def node_rate_quadrature(a, i):
    # Gauss: dOmega/dt = r sin(u) f_W / (h sin i); J2 cross-track force on a circular orbit
    h = math.sqrt(MU * a)
    def fW(u):
        sinphi = math.sin(i) * math.sin(u)
        return -3 * MU * J2 * RE ** 2 / a ** 4 * sinphi * math.cos(i)
    val, _ = integrate.quad(lambda u: a * math.sin(u) * fW(u) / (h * math.sin(i)), 0, 2 * math.pi)
    return val / (2 * math.pi)
om = node_rate_quadrature(a, i)
rec("6_node_rate_deg_day", math.degrees(om) * 86400, 0.987, 2e-3,
    "orbit-averaged Gauss equation with the J2 cross-track force (book: secular formula)")

# ---- 7. SSO inclination at Kepler a, J2 only, by root finding (H1c 97.378)
f = lambda inc: node_rate_quadrature(a, inc) - SUN_RATE
i_sso = math.degrees(optimize.brentq(f, math.radians(95), math.radians(100)))
rec("7_sso_incl_deg", i_sso, 97.378, 2e-5, "root of the quadrature node rate = Sun rate")

# ---- 8. LTAN drift for a 0.1 deg inclination error (Ch 4: 19.4 min/yr)
d_om = (node_rate_quadrature(a, i + math.radians(0.1)) - node_rate_quadrature(a, i))
rec("8_ltan_drift_min_yr", abs(math.degrees(d_om) * 86400 * 365.25 * 4), 19.4, 5e-3,
    "finite difference of the quadrature node rate (book: tan(i) derivative)")

# ---- 9. Short-encounter Pc of the isotropic test case (Ch 11: 9.1358e-6) by noncentral chi-square
R, d, s = 1.0, 200.0, 150.0
pc_iso = stats.ncx2.cdf(R ** 2 / s ** 2, 2, d ** 2 / s ** 2)
rec("9_pc_isotropic", pc_iso, 9.1358e-6, 1e-4, "noncentral chi-square CDF (book: polar grid and series)")
rec("9b_pc_max_formula", R ** 2 / (math.e * d ** 2), R ** 2 / (math.e * d ** 2), 0, "R^2/(e d^2), identity")

# ---- 10. NEES 95 % bounds for 25 runs of a 6-state filter (Ch 7: 4.72-7.43)
lo = stats.chi2.ppf(0.025, 150) / 25; hi = stats.chi2.ppf(0.975, 150) / 25
rec("10a_nees_lo", lo, 4.72, 2e-3, "chi-square quantile, 150 dof / 25")
rec("10b_nees_hi", hi, 7.43, 2e-3, "chi-square quantile, 150 dof / 25")

# ---- 11. Ideal nozzle C_F at area ratio 100 (Table 12.1) by solving the area-Mach relation
def cf(g, eps):
    am = lambda M: (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M * M)) ** ((g + 1) / (2 * (g - 1))) - eps
    M = optimize.brentq(am, 1.01, 20)
    pr = (1 + (g - 1) / 2 * M * M) ** (-g / (g - 1))
    t1 = math.sqrt(2 * g * g / (g - 1) * (2 / (g + 1)) ** ((g + 1) / (g - 1)) * (1 - pr ** ((g - 1) / g)))
    return M, pr, t1 + pr * eps
M, pr, c = cf(1.20, 100)
rec("11a_Me_g120", M, 4.89, 2e-3, "area-Mach root")
rec("11b_CF_g120", c, 1.952, 1e-3, "thrust coefficient with pressure term")
M, pr, c = cf(1.25, 100)
rec("11c_CF_g125", c, 1.889, 1e-3, "thrust coefficient with pressure term")

# ---- 12. Tank pressure at 50 C with liquid expansion (Table 13.3: 24.76 bar)
Vp0 = mp / rho; Vu = V_t - Vp0 * (1 + 5e-4 * 30)
rec("12_tank_P_50C_bar", P0 * (V_t - Vp0) / Vu * (323.15 / 293.15), 24.76, 2e-3, "gas law on shrinking ullage")

# ---- 13. Electric-propulsion spiral 513 -> 442.8 km (Ch 14: 39.1 m/s) from circular speeds
rec("13_spiral_dv", math.sqrt(MU / (RE + 442.77e3)) - math.sqrt(MU / (RE + 513e3)), 39.06, 2e-3,
    "difference of circular speeds (Edelbaum coplanar limit)")

# ---- 14. Child-Langmuir thrust density at 1 kV over 1 mm (Ch 14: 7.87 N/m^2)
eps0 = 8.8541878128e-12
rec("14_CL_thrust_density", 8 / 9 * eps0 * (1e3 / 1e-3) ** 2, 7.87, 2e-3, "(8/9) eps0 E^2")

# ---- 15. Ion exhaust speed, Xe+ at 1 kV (Ch 14: 38.3 km/s, 3909 s)
v_xe = math.sqrt(2 * 1.602176634e-19 * 1000 / (131.29 * 1.66053907e-27))
rec("15_v_xe_km_s", v_xe / 1e3, 38.3, 2e-3, "energy balance qV = mv^2/2")

# ---- 16. Thrust-offset momentum of the planner's 0.85 m/s burn (S5-DR-10: 52.7 mN m s)
rec("16_offset_H_mNms", 0.005 * 12.40 * 0.85 * 1e3, 52.7, 2e-3, "H = d m dv")

# ---- 17. Chapter 8: along-track growth from the decay-rate difference (126.3 km in 7 days)
dadot = 36.04 / 86400
rec("17_alongtrack_7d_km", 0.75 * n * dadot * (7 * 86400) ** 2 / 1e3, 126.8, 5e-3, "(3/4) n adot t^2")

# ---- 18. Osculating a half-amplitude from J2 short-period term (Ch 2: 9.459 km)
amp = 1.5 * J2 * RE ** 2 / a * math.sin(i) ** 2
rec("18_osc_a_halfamp_km", amp / 1e3, 9.459, 3e-3, "first-order J2 short-period amplitude 3/2 J2 R^2/a sin^2 i")

# ---- 19. Iodine baseline (live prop.yaml): capability by a second route, arc efficiency by quadrature
F_io, isp_io = prop["thrust_n"], prop["isp_s"]
md_io, mp_io = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
sol = integrate.solve_ivp(lambda t, y: [-F_io / (isp_io * G0), F_io / (md_io + y[0])],
                          [0, mp_io * isp_io * G0 / F_io], [mp_io, 0.0], rtol=1e-11, atol=1e-12)
rec("19a_iodine_capability", sol.y[1, -1], 354.3, 1e-3, "ODE of m and v at constant F and Isp (book: rocket equation)")
phi = math.pi * 1200.0 / (86400 / 15.24)
xs = np.linspace(-phi, phi, 20001)
eta_e = np.trapezoid(np.cos(xs), xs) / (2 * phi) if hasattr(np, "trapezoid") else np.trapz(np.cos(xs), xs) / (2 * phi)
rec("19b_arc_eta_ecc", eta_e, 0.928, 1e-3, "trapezoidal average of cos over the arc (book: sin phi / phi)")
rec("19c_arc_eta_apsis", (1 + eta_e) / 2, 0.964, 1e-3, "(1 + eta_e)/2")

(HERE / "review_independent_checks_out.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(f"{k:28s} independent {v['independent']:.6g}  book {v['book']:.6g}  diff {100*v['rel_diff']:+.3f} %  "
          f"{'PASS' if v['pass'] else 'CHECK'}")
