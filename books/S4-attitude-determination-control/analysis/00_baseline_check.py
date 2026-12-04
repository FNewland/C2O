#!/usr/bin/env python3
"""S4 baseline check: the headline AOCS numbers the volume rests on.

Loads the frozen EOSAT-1 configuration (sim/configs/eosat1/) and computes,
each with an independent check:

  H1  orbit rate, radius and velocity at the configured mean altitude
  H2  mass properties: configured inertia vs a uniform-box model, and the
      contribution the deployed wings would add (consistency check)
  H3  worst-case environmental torques at 513 km from the aocs.yaml inputs
  H4  wheel momentum envelope (pyramid) vs momentum accumulated per orbit
  H5  magnetorquer authority and the minimum momentum-dump time
  H6  B-dot detumble time: closed-form estimate and an independent
      numerical rigid-body simulation in a tilted-dipole field
  H7  star-tracker sun-blinding geometry for the configured beta range
  H8  imager pointing scale: IFOV, smear at the rate-stability gate,
      geolocation error from the knowledge budget

Run from anywhere:  python3 analysis/00_baseline_check.py [--json out.json]
Dependencies: Python 3.10+, numpy, scipy, PyYAML (to read the configs).
Writes nothing unless --json is given. Results are copied by hand into
NUMBERS.md with the run date.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]                      # books/S4-.../analysis -> repo root
CFG = REPO / "sim" / "configs" / "eosat1"

MU = 3.986004418e14       # m^3 s^-2 (same constant as smo_common.attitude)
RE = 6378137.0            # m, WGS-84 equatorial radius (as smo_common.attitude)
B0 = 3.12e-5              # T, surface equatorial dipole field (smo_common.attitude)
P_SUN = 1361.0 / 2.99792458e8   # N m^-2 at 1 AU (TSI 1361 W m^-2)
DEG = math.pi / 180.0
ARCSEC = DEG / 3600.0


def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


def section(title: str) -> None:
    print("\n" + "=" * 72 + "\n" + title + "\n" + "=" * 72)


def main() -> dict:
    aocs = load("subsystems/aocs.yaml")
    orbit = load("orbit.yaml")
    geom = load("geometry.yaml")
    payload = load("subsystems/payload.yaml")
    eps = load("subsystems/eps.yaml")
    out: dict = {}

    # ── H1 orbit ────────────────────────────────────────────────────────
    section("H1  Orbit (orbit.yaml)")
    h_km = float(orbit["altitude_km"])
    n_rev_day = float(orbit["tle_line2"].split()[7])
    r = RE + h_km * 1e3
    n_circ = math.sqrt(MU / r ** 3)                    # rad/s
    v = math.sqrt(MU / r)
    n_tle = n_rev_day * 2 * math.pi / 86400.0
    a_kep = (MU / n_tle ** 2) ** (1 / 3)
    P = 2 * math.pi / n_tle
    print(f"mean altitude {h_km} km, r = {r/1e3:.1f} km, v = {v:.1f} m/s")
    print(f"orbit rate (circular at r) n = {n_circ:.4e} rad/s "
          f"= {n_circ/DEG:.4f} deg/s")
    print(f"TLE mean motion {n_rev_day} rev/day -> period {P/60:.2f} min, "
          f"Kepler a = {a_kep/1e3:.1f} km")
    # Check: period from TLE vs period from r (should agree within ~0.5 %)
    P_r = 2 * math.pi / n_circ
    print(f"CHECK period from r = {P_r/60:.2f} min "
          f"(diff {100*(P_r-P)/P:+.2f} %; O1 NUMBER_LOG gives 94.49 min)")
    out["H1"] = dict(r_km=r / 1e3, v_ms=v, n_rad_s=n_circ, period_min=P / 60,
                     period_from_r_min=P_r / 60)

    # ── H2 mass properties ──────────────────────────────────────────────
    section("H2  Mass properties (aocs.yaml, geometry.yaml, eps.yaml)")
    I = np.array(aocs["mass_properties"]["inertia_kgm2"], float)
    m = float(aocs["mass_properties"]["mass_kg"])
    X, Y, Z = (float(s) for s in geom["bus"]["size_m"])
    I_box = m / 12 * np.array([Y**2 + Z**2, X**2 + Z**2, X**2 + Y**2])
    evals, _ = np.linalg.eigh(I)
    print("configured inertia diag  [kg m2]:", np.round(np.diag(I), 4))
    print("principal moments        [kg m2]:", np.round(evals, 4))
    print(f"uniform 12 kg box {X}x{Y}x{Z} m :", np.round(I_box, 4))
    # Wings: two folding panels 209 x 342 mm per wing, ~1.07 kg per wing
    # (eps.yaml comment), deployed outward along +/-Y from the Y faces.
    w_mass = 1.07                              # kg per wing (eps.yaml comment)
    pan_y, pan_z = geom["wings"][0]["panel_size_m"]
    span = 2 * pan_y                            # 2 panels outward
    y0 = Y / 2
    yc = y0 + span / 2
    # thin plate in the Y-Z plane, centroid at (0, +/-yc, 0)
    Ixx_w = 2 * w_mass * (yc**2 + (span**2 + pan_z**2) / 12)
    Iyy_w = 2 * w_mass * (pan_z**2 / 12)
    Izz_w = 2 * w_mass * (yc**2 + span**2 / 12)
    bus_m = m - 2 * w_mass
    I_bus = bus_m / 12 * np.array([Y**2 + Z**2, X**2 + Z**2, X**2 + Y**2])
    I_dep = I_bus + np.array([Ixx_w, Iyy_w, Izz_w])
    print(f"deployed-wing estimate (bus {bus_m:.2f} kg box + 2 x {w_mass} kg"
          f" plates to y = {y0+span:.3f} m):", np.round(I_dep, 3))
    print("CHECK configured diag / box model:",
          np.round(np.diag(I) / I_box, 3),
          "-> the configured tensor matches a STOWED (no-wing) 12 kg box")
    out["H2"] = dict(I_cfg_diag=np.diag(I).tolist(), I_box=I_box.tolist(),
                     I_deployed_est=I_dep.tolist(), principal=evals.tolist())

    # ── H3 disturbance torques ──────────────────────────────────────────
    section("H3  Worst-case disturbance torques at 513 km (aocs.yaml inputs)")
    d = aocs["disturbances"]
    dI = float(evals.max() - evals.min())
    T_gg = 1.5 * MU / r**3 * dI                       # sin(2 theta) = 1
    T_aero = 0.5 * d["rho_kgm3"] * v**2 * d["cd"] * d["drag_area_m2"] \
        * d["cp_cg_offset_m"]
    # SRP: simulator hard-codes P = 4.5e-6 N/m2 and a 0.05 m cp offset on Y
    d_srp = 0.05
    T_srp = P_SUN * d["cr"] * d["srp_area_m2"] * d_srp
    m_res = float(np.linalg.norm(d["residual_dipole_am2"]))
    B_eq = B0 * (RE / r) ** 3
    B_pole = 2 * B_eq
    T_mag = m_res * B_pole
    tot_sum = T_gg + T_aero + T_srp + T_mag
    tot_rss = math.sqrt(T_gg**2 + T_aero**2 + T_srp**2 + T_mag**2)
    for name, val in (("gravity gradient (45 deg, max dI)", T_gg),
                      ("aerodynamic (rho cfg)", T_aero),
                      ("solar radiation pressure", T_srp),
                      ("residual dipole (polar B)", T_mag)):
        print(f"  {name:36s} {val:.3e} N m")
    print(f"  {'sum (worst-case)':36s} {tot_sum:.3e} N m")
    print(f"  {'RSS':36s} {tot_rss:.3e} N m")
    print(f"dipole field at r: equator {B_eq*1e6:.1f} uT, pole {B_pole*1e6:.1f} uT")
    # Independent check 1: aocs.yaml comments quote the same terms at 450 km.
    r450 = RE + 450e3
    print("CHECK vs aocs.yaml 450 km comments: gg ratio (r450/r)^3 =",
          f"{(r450/r)**3:.3f}; config quotes gg 4.5e-7, aero 2.3e-7,",
          "dipole 5e-7, SRP 1.1e-7 N m")
    # Independent check 2: gravity gradient from the full vector formula
    # tau = 3 mu/r^3 * (n x I n) maximised over nadir directions.
    best = 0.0
    for th in np.linspace(0, math.pi, 181):
        for ph in np.linspace(0, 2 * math.pi, 361):
            nb = np.array([math.sin(th)*math.cos(ph), math.sin(th)*math.sin(ph),
                           math.cos(th)])
            best = max(best, np.linalg.norm(np.cross(nb, I @ nb)))
    T_gg_vec = 3 * MU / r**3 * best
    print(f"CHECK gg by vector search over nadir directions: {T_gg_vec:.3e} N m "
          f"(closed form {T_gg:.3e})")
    out["H3"] = dict(T_gg=T_gg, T_gg_vec=T_gg_vec, T_aero=T_aero, T_srp=T_srp,
                     T_mag=T_mag, sum=tot_sum, rss=tot_rss, B_eq_uT=B_eq*1e6,
                     B_pole_uT=B_pole*1e6, m_res=m_res)

    # ── H4 wheel envelope vs accumulated momentum ───────────────────────
    section("H4  Wheel momentum envelope vs accumulation per orbit")
    rw = aocs["reaction_wheels"]
    Iw = float(rw["rotor_inertia_kgm2"])
    h_w = Iw * rw["max_speed_rpm"] * 2 * math.pi / 60
    h_bias = Iw * rw["nominal_speed_rpm"] * 2 * math.pi / 60
    el = 30 * DEG
    A = np.array([[math.cos(el)*math.cos(az*DEG), math.cos(el)*math.sin(az*DEG),
                   math.sin(el)] for az in (45, 135, 225, 315)]).T
    env = {}
    for k, e in zip("XYZ", np.eye(3)):
        # maximise t subject to A w = t e, |w_i| <= h_w  (LP in [w, t])
        c = np.zeros(5); c[4] = -1
        Aeq = np.hstack([A, -e.reshape(3, 1)])
        res = linprog(c, A_eq=Aeq, b_eq=np.zeros(3),
                      bounds=[(-h_w, h_w)] * 4 + [(0, None)])
        env[k] = res.x[4]
    print(f"per-wheel capacity h = I_w w_max = {h_w*1e3:.2f} mN m s "
          f"(datasheet anchor 30), bias {h_bias*1e3:.2f} mN m s "
          f"({100*h_bias/h_w:.0f} %)")
    print("pyramid axis envelope by LP [mN m s]:",
          {k: round(val*1e3, 1) for k, val in env.items()})
    print("CHECK closed form: X,Y = 4 cos30 cos45 h =",
          f"{4*math.cos(el)*math.cos(45*DEG)*h_w*1e3:.1f}; Z = 4 sin30 h =",
          f"{4*math.sin(el)*h_w*1e3:.1f} mN m s",
          "(aocs.yaml comment quotes X/Y 37, Z 60)")
    # Accumulation: secular bound (constant torque all orbit) and cyclic
    # amplitude (torque varying at 2n -> peak momentum T/(2n)).
    H_sec = tot_rss * P
    H_cyc_dip = T_mag / (2 * n_circ)
    H_aero_sec = T_aero * P
    usable = 0.70 * min(env.values())            # 70 % envelope desat trigger
    print(f"secular bound, RSS torque x period : {H_sec*1e3:.2f} mN m s/orbit")
    print(f"aero alone (secular in LVLH)       : {H_aero_sec*1e3:.3f} mN m s/orbit")
    print(f"cyclic amplitude of dipole term T/2n: {H_cyc_dip*1e3:.3f} mN m s")
    print(f"usable to 70 % of smallest axis    : {usable*1e3:.1f} mN m s -> "
          f"{usable/H_sec:.1f} orbits worst-case secular")
    out["H4"] = dict(h_wheel=h_w, h_bias=h_bias, env=env, H_sec_orbit=H_sec,
                     H_aero_orbit=H_aero_sec, H_cyc_dip=H_cyc_dip,
                     orbits_to_70pct=usable / H_sec)

    # ── H5 magnetorquer authority ───────────────────────────────────────
    section("H5  Magnetorquer authority (aocs.yaml magnetorquers)")
    m_max = float(aocs["magnetorquers"]["max_dipole_am2"])
    T_mtq_eq, T_mtq_pole = m_max * B_eq, m_max * B_pole
    print(f"max MTQ torque {T_mtq_eq:.2e} (equator) .. {T_mtq_pole:.2e} N m (pole)")
    print(f"ratio to worst-case disturbance sum: {T_mtq_eq/tot_sum:.0f}x .. "
          f"{T_mtq_pole/tot_sum:.0f}x")
    H_ref = 0.020
    t_inst = H_ref / (m_max * 30e-6)
    print(f"instantaneous-torque dump time for 20 mN m s at 30 uT: {t_inst:.0f} s"
          " (lower bound; config measured 1521 s to 5 mN m s)")
    k_d = aocs["magnetorquers"]["desaturation"]["gain_per_s"]
    print(f"desat gain k = {k_d} s^-1 vs field sweep 2n = {2*n_circ:.2e} s^-1 "
          f"(ratio {k_d/(2*n_circ):.2f})")
    out["H5"] = dict(T_mtq_eq=T_mtq_eq, T_mtq_pole=T_mtq_pole,
                     t_dump_inst_s=t_inst, k_over_2n=k_d / (2 * n_circ))

    # ── H6 B-dot detumble ───────────────────────────────────────────────
    section("H6  B-dot detumble time (gain bdot_gain_am2_per_tps)")
    k = float(aocs["magnetorquers"]["bdot_gain_am2_per_tps"])
    w0 = 14.0 * DEG              # separation tumble the aocs.yaml sweep uses
    w_exit = aocs["control"]["transitions"]["detumble_exit_rate_dps"] * DEG
    Bm = 30e-6                   # representative |B| (aocs.yaml derivation)
    Imax = evals.max()
    # Closed form: rods saturate while k|Bdot| ~ k w B > m_max.
    w_sat = m_max / (k * Bm)
    eta = 2.0 / 3.0              # only w perpendicular to B is damped
    t_sat = Imax * max(0.0, w0 - w_sat) / (eta * m_max * Bm)
    tau_lin = Imax / (eta * k * Bm**2)
    t_lin = tau_lin * math.log(min(w0, w_sat) / w_exit)
    t_cf = t_sat + t_lin
    print(f"rod saturation boundary w_sat = {w_sat/DEG:.2f} deg/s")
    print(f"saturated phase {t_sat:.0f} s + linear phase (tau {tau_lin:.0f} s) "
          f"{t_lin:.0f} s = {t_cf:.0f} s = {t_cf/P:.2f} orbit")

    # Independent route: rigid-body RK4 with ideal (noise-free) B-dot in a
    # tilted dipole on a circular 97.39 deg orbit, gyroscopic coupling, no
    # disturbances. Exit when |w| < w_exit held for 30 s.
    inc = 97.39 * DEG
    m_hat_ecef = np.array([math.sin(9.41*DEG)*math.cos(-72.7*DEG),
                           math.sin(9.41*DEG)*math.sin(-72.7*DEG),
                           math.cos(9.41*DEG)])
    we = 7.2921159e-5

    def B_eci(t):
        ph = n_circ * t
        rv = r * np.array([math.cos(ph), math.sin(ph)*math.cos(inc),
                           math.sin(ph)*math.sin(inc)])
        g = we * t
        Rz = np.array([[math.cos(g), -math.sin(g), 0],
                       [math.sin(g), math.cos(g), 0], [0, 0, 1]])
        mh = Rz @ m_hat_ecef
        rh = rv / r
        return B0 * (RE / r)**3 * (3 * (mh @ rh) * rh - mh)

    def dcm(q):
        x, y, z, w = q
        return np.array([
            [1-2*(y*y+z*z), 2*(x*y+z*w), 2*(x*z-y*w)],
            [2*(x*y-z*w), 1-2*(x*x+z*z), 2*(y*z+x*w)],
            [2*(x*z+y*w), 2*(y*z-x*w), 1-2*(x*x+y*y)]])

    def qdot(q, w):
        x, y, z, s = q
        wx, wy, wz = w
        return 0.5 * np.array([s*wx + y*wz - z*wy, s*wy - x*wz + z*wx,
                               s*wz + x*wy - y*wx, -x*wx - y*wy - z*wz])

    Iinv = np.linalg.inv(I)
    h = 0.5
    q = np.array([0.0, 0.0, 0.0, 1.0])
    w = w0 * np.array([1.0, 1.0, 1.0]) / math.sqrt(3)
    Bb_prev = dcm(q) @ B_eci(0.0)
    t, hold, t_exit = 0.0, 0.0, None
    while t < 4 * P:
        Bb = dcm(q) @ B_eci(t)
        Bdot = (Bb - Bb_prev) / h if t > 0 else -np.cross(w, Bb)
        Bb_prev = Bb
        mc = -k * Bdot
        mc *= min(1.0, m_max / max(np.abs(mc).max(), 1e-30))
        tau = np.cross(mc, Bb)

        def f(qq, ww):
            return qdot(qq, ww), Iinv @ (tau - np.cross(ww, I @ ww))
        k1q, k1w = f(q, w)
        k2q, k2w = f(q + h/2*k1q, w + h/2*k1w)
        k3q, k3w = f(q + h/2*k2q, w + h/2*k2w)
        k4q, k4w = f(q + h*k3q, w + h*k3w)
        q = q + h/6*(k1q + 2*k2q + 2*k3q + k4q); q /= np.linalg.norm(q)
        w = w + h/6*(k1w + 2*k2w + 2*k3w + k4w)
        t += h
        hold = hold + h if np.linalg.norm(w) < w_exit else 0.0
        if hold >= 30.0:
            t_exit = t
            break
    if t_exit is None:
        print("numerical B-dot did not reach exit within 4 orbits")
    else:
        print(f"CHECK numerical RK4 (ideal B-dot, no noise): exit at {t_exit:.0f} s"
              f" = {t_exit/P:.2f} orbit (aocs.yaml sweep with 50 nT noise: 4322 s)")
    out["H6"] = dict(w_sat_dps=w_sat / DEG, t_closed_form_s=t_cf,
                     t_numeric_s=t_exit, tau_lin_s=tau_lin)

    # ── H7 star-tracker sun blinding ────────────────────────────────────
    section("H7  Star-tracker sun-blinding geometry (geometry.yaml)")
    betas = (-20.8, -31.2)      # O1 NUMBER_LOG beta range over a year
    ex_cfg = float(geom["star_tracker_sun_exclusion_deg"])
    ex_nst = 45.0               # NST standard baffle, MDA datasheet
    st2 = np.array(geom["star_trackers"][1]["boresight"], float)
    res7 = {}
    for beta in betas:
        b = beta * DEG
        phis = np.linspace(-math.pi, math.pi, 72001)
        # body frame in nadir attitude: +Z zenith, +Y orbit normal, +X velocity
        # sun = (cos b sin phi, sin b, cos b cos phi), phi = 0 at orbit noon
        S = np.vstack([np.cos(b)*np.sin(phis), np.full_like(phis, math.sin(b)),
                       np.cos(b)*np.cos(phis)])
        ang1 = np.degrees(np.arccos(np.clip(S[2], -1, 1)))
        ang2 = np.degrees(np.arccos(np.clip(st2 @ S, -1, 1)))
        f_cfg = np.mean(ang1 < ex_cfg)
        f_nst = np.mean(ang1 < ex_nst)
        cf = 2 * math.degrees(math.acos(min(1, math.cos(ex_nst*DEG)/math.cos(b)))) / 360
        print(f"beta {beta:+.1f}: ST1 min sun angle {ang1.min():.1f} deg; "
              f"blinded {100*f_cfg:.1f} % (15 deg cfg) / {100*f_nst:.1f} % "
              f"(45 deg NST baffle; closed form {100*cf:.1f} %); "
              f"ST2 min sun angle {ang2.min():.1f} deg")
        res7[beta] = dict(st1_min=ang1.min(), f15=f_cfg, f45=f_nst,
                          st2_min=ang2.min())
    rho = math.degrees(math.asin(RE / r))
    print(f"Earth angular radius from orbit {rho:.1f} deg -> limb is "
          f"{180-rho-45:.1f} deg from ST2 boresight (exclusion 25 deg)")
    out["H7"] = dict(cases=res7, earth_ang_radius_deg=rho)

    # ── H8 imager pointing scale ────────────────────────────────────────
    section("H8  Imager pointing scale (payload.yaml, activity_types gate)")
    ifov = payload["pixel_pitch_um"] * 1e-6 / (payload["focal_length_mm"] * 1e-3)
    gsd = h_km * 1e3 * ifov
    t_line = 1.0 / payload["line_rate_hz"]
    rate_gate = 0.005 * DEG                    # rad/s, capture gate
    smear = rate_gate * t_line
    know3 = 0.05 * DEG                         # manual 02_aocs.md 3-sigma
    geo = h_km * 1e3 * math.tan(know3)
    print(f"IFOV {ifov*1e6:.2f} urad = {ifov/ARCSEC:.2f} arcsec, GSD {gsd:.1f} m")
    print(f"smear at 0.005 deg/s over one line ({t_line*1e3:.2f} ms): "
          f"{smear/ARCSEC:.3f} arcsec = {smear/ifov:.4f} pixel")
    print(f"geolocation from 0.05 deg (3 sigma) knowledge at nadir: {geo:.0f} m "
          f"= {geo/gsd:.1f} GSD")
    print(f"CHECK GSD by h x pitch / f: {h_km*1e3*5.5e-6/84.5e-3:.1f} m "
          "(payload.yaml quotes 33.4 m at 513 km)")
    out["H8"] = dict(ifov_urad=ifov * 1e6, gsd_m=gsd, smear_px=smear / ifov,
                     geoloc_m=geo)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    res = main()
    if a.json:
        a.json.write_text(json.dumps(res, indent=2, default=float))
