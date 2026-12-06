#!/usr/bin/env python3
"""S4 Chapter 4: the orbital environment and disturbance torques.

WE4.1  worst-case torques at 513 km (reuses the H3 formulas, adds the vector
       search and the per-attitude cases)
WE4.2  simulator tilted dipole against IGRF-14 along one day of the EOSAT-1
       orbit (SGP4 from orbit.yaml): magnitude and direction statistics
WE4.3  wheel momentum needed to hold the perfect nominal attitude over three
       orbits, per torque, for (S) the simulator's disturbance model as coded
       in aocs_basic._disturbance_torques and (W) a worst-case physical model
       (cp-cg offset across the flow, IGRF field)
WE4.4  NRLMSIS 2.0 density at 513 km for F10.7 = 70, 140, 200 (series
       baseline) and the aerodynamic torque and momentum that follow
Also:  torque against altitude (Fig 4.5), thrust-misalignment momentum
       (design-review finding), problem answers.

Run:  python3 analysis/ch04_disturbances.py
Dependencies: numpy, sgp4, pymsis (NRLMSIS 2.0 via version=2.0), PyYAML.
"""
from __future__ import annotations

import math
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch02_frames_quaternions import (B0, DEG, MU, OMEGA_E, P_SUN, RE, R3, T0,  # noqa: E402
                                     beta_angle, gmst, load, nominal_dcm,
                                     propagate, sun_eci_unit, sun_frame_dcm,
                                     lvlh_dcm)
from ch04_igrf14_coeffs import IGRF14_2025  # noqa: E402

AOCS = load("subsystems/aocs.yaml")
ORBIT = load("orbit.yaml")
PROP = load("subsystems/prop.yaml")
DIST = AOCS["disturbances"]
I_CFG = np.array(AOCS["mass_properties"]["inertia_kgm2"], float)
H_KM = float(ORBIT["altitude_km"])
R_ORB = RE + H_KM * 1e3
N_ORB = math.sqrt(MU / R_ORB ** 3)
V_ORB = math.sqrt(MU / R_ORB)
PERIOD = 86400.0 / float(ORBIT["tle_line2"].split()[7])
EPOCH_YR = 2026.0 + (T0.timetuple().tm_yday - 1 + 0.5) / 365.0
F107_CASES = (70.0, 140.0, 200.0)       # series baseline (D3)
AP_ASSUMED = 15.0                        # [ASSUMPTION] moderate activity, all cases
WGS_F = 1 / 298.257223563

# ------------------------------------------------------------------ IGRF-14

def _coeffs(year):
    nmax = 13
    g = np.zeros((nmax + 1, nmax + 1)); h = np.zeros_like(g)
    for kind, n, m, val, sv in IGRF14_2025:
        v = val + sv * (year - 2025.0)
        (g if kind == "g" else h)[n, m] = v
    return g, h


def _schmidt_P(nmax, theta):
    """Schmidt semi-normalised P_n^m(cos theta) and d/dtheta."""
    c, s = math.cos(theta), math.sin(theta)
    P = np.zeros((nmax + 1, nmax + 1)); dP = np.zeros_like(P)
    P[0, 0] = 1.0
    # unnormalised (Gauss) recursion then convert
    for n in range(1, nmax + 1):
        for m in range(0, n + 1):
            if n == m:
                P[n, m] = s * P[n - 1, m - 1]
                dP[n, m] = c * P[n - 1, m - 1] + s * dP[n - 1, m - 1]
            elif n == 1:
                P[n, m] = c * P[n - 1, m]
                dP[n, m] = -s * P[n - 1, m] + c * dP[n - 1, m]
            else:
                K = ((n - 1) ** 2 - m * m) / ((2 * n - 1) * (2 * n - 3))
                P[n, m] = c * P[n - 1, m] - K * P[n - 2, m]
                dP[n, m] = -s * P[n - 1, m] + c * dP[n - 1, m] - K * dP[n - 2, m]
    # Gauss -> Schmidt semi-normalised
    S = np.zeros_like(P); S[0, 0] = 1.0
    for n in range(1, nmax + 1):
        S[n, 0] = S[n - 1, 0] * (2 * n - 1) / n
        for m in range(1, n + 1):
            S[n, m] = S[n, m - 1] * math.sqrt((n - m + 1) * (2 if m == 1 else 1) / (n + m))
    return P * S, dP * S


A_REF = 6371200.0      # IGRF reference radius, m


def igrf_ecef(r_ecef, year=EPOCH_YR, nmax=13):
    """IGRF field in ECEF [T] at geocentric position r_ecef [m]."""
    g, h = _coeffs(year)
    x, y, z = r_ecef
    r = math.sqrt(x * x + y * y + z * z)
    theta = math.acos(z / r)
    phi = math.atan2(y, x)
    P, dP = _schmidt_P(nmax, theta)
    Br = Bt = Bp = 0.0
    st = math.sin(theta)
    for n in range(1, nmax + 1):
        ar = (A_REF / r) ** (n + 2)
        for m in range(0, n + 1):
            cm, sm = math.cos(m * phi), math.sin(m * phi)
            gh = g[n, m] * cm + h[n, m] * sm
            Br += ar * (n + 1) * gh * P[n, m]
            Bt -= ar * gh * dP[n, m]
            Bp += ar * m * (g[n, m] * sm - h[n, m] * cm) * P[n, m] / max(st, 1e-12)
    ct, cp, sp = math.cos(theta), math.cos(phi), math.sin(phi)
    # spherical (r, theta, phi) -> ECEF
    e_r = np.array([st * cp, st * sp, ct])
    e_t = np.array([ct * cp, ct * sp, -st])
    e_p = np.array([-sp, cp, 0.0])
    return 1e-9 * (Br * e_r + Bt * e_t + Bp * e_p)


def igrf_potential(r_ecef, year=EPOCH_YR, nmax=13):
    g, h = _coeffs(year)
    x, y, z = r_ecef
    r = math.sqrt(x * x + y * y + z * z)
    theta = math.acos(z / r); phi = math.atan2(y, x)
    P, _ = _schmidt_P(nmax, theta)
    V = 0.0
    for n in range(1, nmax + 1):
        for m in range(0, n + 1):
            V += A_REF * (A_REF / r) ** (n + 1) * (g[n, m] * math.cos(m * phi) + h[n, m] * math.sin(m * phi)) * P[n, m]
    return V * 1e-9          # T m


def sim_dipole_eci(r_eci, gm):
    """smo_common.attitude.igrf_dipole_eci, re-implemented (checked below)."""
    colat, elong = 9.41 * DEG, -72.7 * DEG
    m_ecef = np.array([math.sin(colat) * math.cos(elong), math.sin(colat) * math.sin(elong), math.cos(colat)])
    m_hat = R3(-gm) @ m_ecef
    r = np.linalg.norm(r_eci); rh = r_eci / r
    return B0 * (RE / r) ** 3 * (3 * (m_hat @ rh) * rh - m_hat)


def igrf_eci(r_eci, gm, year=EPOCH_YR):
    return R3(-gm) @ igrf_ecef(R3(gm) @ r_eci, year)


def dipole_from_igrf(year=EPOCH_YR):
    g, h = _coeffs(year)
    B0i = math.sqrt(g[1, 0] ** 2 + g[1, 1] ** 2 + h[1, 1] ** 2) * 1e-9
    # moment direction (points to the southern geomagnetic pole for g10 < 0)
    m = -np.array([g[1, 1], h[1, 1], g[1, 0]])   # direction of the north geomagnetic pole
    m /= np.linalg.norm(m)
    return B0i, math.degrees(math.acos(m[2])), math.degrees(math.atan2(m[1], m[0]))

# ------------------------------------------------------------------ geodesy / MSIS

def ecef_to_geodetic(r):
    a = RE; e2 = 2 * WGS_F - WGS_F ** 2
    x, y, z = r
    p = math.hypot(x, y); lon = math.atan2(y, x)
    lat = math.atan2(z, p * (1 - e2))
    for _ in range(6):
        N = a / math.sqrt(1 - e2 * math.sin(lat) ** 2)
        lat = math.atan2(z + e2 * N * math.sin(lat), p)
    N = a / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    return math.degrees(lat), math.degrees(lon), p / math.cos(lat) - N


def orbit_track(days=1.0, step=30.0):
    t = np.arange(0.0, days * 86400.0 + 1e-9, step)
    r, v, jd = propagate(t)
    gm = np.array([gmst(j) for j in jd])
    return t, r, v, jd, gm


def msis_density(dates, lats, lons, alts_km, f107, ap=AP_ASSUMED):
    import pymsis
    n = len(alts_km)
    out = pymsis.calculate(np.asarray(dates), np.asarray(lons), np.asarray(lats), np.asarray(alts_km),
                           f107s=np.full(n, f107), f107as=np.full(n, f107),
                           aps=np.full((n, 7), ap), version=2.0)
    return np.asarray(out)[..., 0].reshape(n)

# ------------------------------------------------------------------ torques

RW_EL = 30 * DEG
A_RW = np.array([[math.cos(RW_EL) * math.cos(az * DEG), math.cos(RW_EL) * math.sin(az * DEG), math.sin(RW_EL)]
                 for az in (45, 135, 225, 315)]).T


def torques_nominal(t, r, v, jd, gm, model="S", rho=None, field="dipole"):
    """Body-frame disturbance torques along the track in the perfect nominal
    attitude. model 'S': aocs_basic as coded (cp offset +X body along the
    flow, SRP arm +Y 0.05 m, P = 4.5e-6, dipole field). model 'W': cp offset
    0.03 m along +Z (across the flow), SRP arm along +Z, IGRF field."""
    N = len(t)
    out = {k: np.zeros((N, 3)) for k in ("gg", "aero", "srp", "mag", "gyro")}
    ecl = np.zeros(N, bool)
    m_res = np.array(DIST["residual_dipole_am2"], float)
    w_b = np.array([0.0, N_ORB, 0.0])
    for i in range(N):
        C = nominal_dcm(r[i], v[i])
        R = np.linalg.norm(r[i])
        nad = C @ (-r[i] / R)
        out["gg"][i] = 3 * MU / R ** 3 * np.cross(nad, I_CFG @ nad)
        rr = DIST["rho_kgm3"] if rho is None else (rho[i] if np.ndim(rho) else rho)
        vb = C @ v[i]
        f_aero = -0.5 * rr * np.linalg.norm(vb) * DIST["cd"] * DIST["drag_area_m2"] * vb
        arm_a = np.array([DIST["cp_cg_offset_m"], 0, 0]) if model == "S" else np.array([0, 0, DIST["cp_cg_offset_m"]])
        out["aero"][i] = np.cross(arm_a, f_aero)
        s = sun_eci_unit(jd[i])
        p = r[i] @ s
        ecl[i] = (p < 0) and (np.linalg.norm(r[i] - p * s) < RE)
        if not ecl[i]:
            sb = C @ s
            P = 4.5e-6 if model == "S" else P_SUN
            arm_s = np.array([0, 0.05, 0]) if model == "S" else np.array([0, 0, 0.05])
            out["srp"][i] = np.cross(arm_s, -P * DIST["cr"] * DIST["srp_area_m2"] * sb)
        B = sim_dipole_eci(r[i], gm[i]) if (field == "dipole") else igrf_eci(r[i], gm[i])
        out["mag"][i] = np.cross(m_res, C @ B)
        # the rate of the nominal frame is n about +Y body: holding it needs
        # -w x (I w) from the wheels (non-zero only with products of inertia)
        out["gyro"][i] = -np.cross(w_b, I_CFG @ w_b)
    return out, ecl


def wheel_momentum(t, tau):
    """Wheel momentum (body) needed to hold the nominal attitude:
    dh/dt = -tau_ext - w x h   (I w constant, its gyroscopic term is in tau)."""
    w_b = np.array([0.0, N_ORB, 0.0])
    h = np.zeros((len(t), 3))
    for i in range(1, len(t)):
        dt = t[i] - t[i - 1]
        # trapezoid on torque, exact rotation for the w x h term
        f = -0.5 * (tau[i] + tau[i - 1])
        hp = h[i - 1] + dt * (f - np.cross(w_b, h[i - 1]))
        h[i] = h[i - 1] + dt * (f - 0.5 * (np.cross(w_b, h[i - 1]) + np.cross(w_b, hp)))
    return h


def main():
    res = {}
    print("=" * 72 + "\nOrbit and geometry at the epoch\n" + "=" * 72)
    t, r, v, jd, gm = orbit_track(days=1.0, step=30.0)
    s0 = sun_eci_unit(jd[0])
    beta0 = math.degrees(beta_angle(r[0], v[0], s0))
    print(f"r = {R_ORB/1e3:.1f} km, n = {N_ORB:.4e} rad/s, v = {V_ORB:.1f} m/s, period (TLE) {PERIOD:.1f} s")
    print(f"epoch {T0.isoformat()} = decimal year {EPOCH_YR:.3f}; beta at epoch {beta0:.2f} deg")
    geo = np.array([ecef_to_geodetic(R3(g) @ ri) for ri, g in zip(r, gm)])
    print(f"geodetic altitude over one day: {geo[:,2].min()/1e3:.1f} to {geo[:,2].max()/1e3:.1f} km, mean {geo[:,2].mean()/1e3:.1f} km")
    mask1 = t <= PERIOD
    ecl = np.array([(ri @ sun_eci_unit(j) < 0) and np.linalg.norm(ri - (ri @ sun_eci_unit(j)) * sun_eci_unit(j)) < RE
                    for ri, j in zip(r, jd)])
    print(f"eclipse fraction (cylindrical, one day) {ecl.mean():.3f}")

    print("\n" + "=" * 72 + "\nWE4.1 worst-case torques at 513 km\n" + "=" * 72)
    ev = np.linalg.eigvalsh(I_CFG)
    Tgg = 1.5 * MU / R_ORB ** 3 * (ev[2] - ev[0])
    Ta = 0.5 * DIST["rho_kgm3"] * V_ORB ** 2 * DIST["cd"] * DIST["drag_area_m2"] * DIST["cp_cg_offset_m"]
    Ts = P_SUN * DIST["cr"] * DIST["srp_area_m2"] * 0.05
    m_res = np.linalg.norm(DIST["residual_dipole_am2"])
    Beq = B0 * (RE / R_ORB) ** 3
    Tm = m_res * 2 * Beq
    print(f"gg {Tgg:.3e}, aero {Ta:.3e}, srp {Ts:.3e}, dipole {Tm:.3e} N m; sum {Tgg+Ta+Ts+Tm:.3e}, RSS {math.sqrt(Tgg**2+Ta**2+Ts**2+Tm**2):.3e}")
    print(f"B2 check: config comment formula 3 mu/r^3 dI = {3*MU/R_ORB**3*(ev[2]-ev[0]):.3e} N m (2x the correct maximum)")
    # gg in the nominal attitude (products of inertia) and in COARSE_SUN at orbit noon
    C = nominal_dcm(r[0], v[0]); nad = C @ (-r[0] / np.linalg.norm(r[0]))
    tg_nom = 3 * MU / np.linalg.norm(r[0]) ** 3 * np.cross(nad, I_CFG @ nad)
    print(f"gg in perfect nominal attitude (products of inertia only): {np.round(tg_nom*1e9,3)} nN m, |.| = {np.linalg.norm(tg_nom):.3e}")
    # COARSE_SUN at orbit noon, beta = -20.8 deg
    for bdeg in (-20.8, -31.2):
        b = bdeg * DEG
        rr = np.array([R_ORB, 0, 0]); vv = np.array([0, 0, V_ORB])
        hh = np.cross(rr, vv) / np.linalg.norm(np.cross(rr, vv))
        sv = math.cos(b) * np.array([1, 0, 0]) + math.sin(b) * hh
        Cs = sun_frame_dcm(sv, rr)
        nb = Cs @ (-rr / R_ORB)
        tg = 3 * MU / R_ORB ** 3 * np.cross(nb, I_CFG @ nb)
        print(f"P4.4 gg in COARSE_SUN at orbit noon, beta {bdeg}: {np.round(tg*1e9,2)} nN m, |.| = {np.linalg.norm(tg):.3e} N m; nadir in body {np.round(nb,3)}")
    res["WE41"] = dict(Tgg=Tgg, Ta=Ta, Ts=Ts, Tm=Tm)

    print("\n" + "=" * 72 + "\nWE4.2 simulator dipole vs IGRF-14 over one day\n" + "=" * 72)
    B0i, colat_i, lon_i = dipole_from_igrf()
    print(f"IGRF-14 at {EPOCH_YR:.3f}: dipole B0 = {B0i*1e6:.3f} uT (sim {B0*1e6:.2f} uT, ratio sim/IGRF {B0/B0i:.4f}); "
          f"north geomagnetic pole colatitude {colat_i:.2f} deg, longitude {lon_i:.2f} deg (sim 9.41, -72.70)")
    Beq_i = B0i * (A_REF / R_ORB) ** 3
    print(f"IGRF-14 dipole at r = {R_ORB/1e3:.1f} km: equator {Beq_i*1e6:.2f} uT, pole {2*Beq_i*1e6:.2f} uT")
    print(f"co-rotation wind at the equator {OMEGA_E*R_ORB:.0f} m/s = {100*OMEGA_E*R_ORB/V_ORB:.1f} % of orbital speed")
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "sim/packages/smo-common/src"))
    from smo_common import attitude as att
    chk = max(np.linalg.norm(sim_dipole_eci(ri, g) - att.igrf_dipole_eci(ri, g)) for ri, g in zip(r[:200], gm[:200]))
    print(f"CHECK re-implemented sim dipole vs smo_common.attitude.igrf_dipole_eci: max diff {chk:.1e} T")
    # sign at the north pole and at the equator
    for lab, pos in (("N pole surface", np.array([0, 0, RE])), ("equator lon 0 surface", np.array([RE, 0, 0]))):
        Bi = igrf_ecef(pos); Bs = sim_dipole_eci(pos, 0.0)
        print(f"  {lab}: IGRF z/x = {Bi[2]*1e6:+.2f}/{Bi[0]*1e6:+.2f} uT (Bz, Bx), sim {Bs[2]*1e6:+.2f}/{Bs[0]*1e6:+.2f} uT")
    # potential-gradient check of the synthesis
    p = R3(gm[100]) @ r[100]
    Bf = igrf_ecef(p)
    eps = 1.0
    grad = np.array([(igrf_potential(p + eps * e) - igrf_potential(p - eps * e)) / (2 * eps) for e in np.eye(3)])
    print(f"CHECK B = -grad V by central differences: |B + grad V| / |B| = {np.linalg.norm(Bf + grad)/np.linalg.norm(Bf):.1e}")
    # dipole-only synthesis equals the dipole formula
    Bd = igrf_ecef(p, nmax=1)
    g, h = _coeffs(EPOCH_YR)
    mvec = np.array([g[1, 1], h[1, 1], g[1, 0]]) * 1e-9
    rn = np.linalg.norm(p); rh = p / rn
    Bdf = (A_REF / rn) ** 3 * (3 * (mvec @ rh) * rh - mvec)
    print(f"CHECK n=1 synthesis vs closed-form centred dipole: rel diff {np.linalg.norm(Bd-Bdf)/np.linalg.norm(Bdf):.1e}")
    Bi = np.array([igrf_eci(ri, g) for ri, g in zip(r, gm)])
    Bs = np.array([sim_dipole_eci(ri, g) for ri, g in zip(r, gm)])
    mi, ms = np.linalg.norm(Bi, axis=1), np.linalg.norm(Bs, axis=1)
    cosang = np.einsum("ij,ij->i", Bi, Bs) / (mi * ms)
    ang = np.degrees(np.arccos(np.clip(cosang, -1, 1)))
    ang_flip = 180 - ang
    dmag = (ms - mi) / mi
    print(f"|B| IGRF: {mi.min()*1e6:.1f} to {mi.max()*1e6:.1f} uT (mean {mi.mean()*1e6:.1f}); sim dipole {ms.min()*1e6:.1f} to {ms.max()*1e6:.1f} uT")
    print(f"magnitude error sim vs IGRF: mean {100*dmag.mean():+.1f} %, RMS {100*math.sqrt(np.mean(dmag**2)):.1f} %, range {100*dmag.min():+.1f} to {100*dmag.max():+.1f} %")
    print(f"direction angle sim vs IGRF: mean {ang.mean():.1f}, min {ang.min():.1f}, max {ang.max():.1f} deg")
    print(f"direction angle with the sim field SIGN-REVERSED: mean {ang_flip.mean():.2f}, RMS {math.sqrt(np.mean(ang_flip**2)):.2f}, "
          f"95th pct {np.percentile(ang_flip,95):.2f}, max {ang_flip.max():.2f} deg")
    # same with an IGRF-derived tilted dipole (sign right, IGRF strength): residual = non-dipole field
    Bd_eci = np.array([R3(-gg_) @ igrf_ecef(R3(gg_) @ ri, nmax=1) for ri, gg_ in zip(r, gm)])
    angd = np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", Bi, Bd_eci) / (mi * np.linalg.norm(Bd_eci, axis=1)), -1, 1)))
    dmd = (np.linalg.norm(Bd_eci, axis=1) - mi) / mi
    print(f"IGRF centred dipole (n=1) vs full IGRF: direction mean {angd.mean():.2f}, max {angd.max():.2f} deg; magnitude RMS {100*math.sqrt(np.mean(dmd**2)):.1f} %, range {100*dmd.min():+.1f} to {100*dmd.max():+.1f} %")
    res["WE42"] = dict(t=t, mi=mi, ms=ms, ang_flip=ang_flip, angd=angd)

    print("\n" + "=" * 72 + "\nWE4.4 NRLMSIS 2.0 density at 513 km (orbit track, one day)\n" + "=" * 72)
    dates = np.array([np.datetime64(T0.replace(tzinfo=None)) + np.timedelta64(int(ti), "s") for ti in t])
    dens = {}
    for f in F107_CASES:
        rho = msis_density(dates, geo[:, 0], geo[:, 1], geo[:, 2] / 1e3, f)
        dens[f] = rho
        print(f"F10.7 = F10.7a = {f:.0f}, Ap = {AP_ASSUMED:.0f}: orbit-mean rho = {rho.mean():.3e} kg/m3 (min {rho.min():.2e}, max {rho.max():.2e}); "
              f"aero torque {0.5*rho.mean()*V_ORB**2*DIST['cd']*DIST['drag_area_m2']*DIST['cp_cg_offset_m']:.3e} N m; "
              f"secular {0.5*rho.mean()*V_ORB**2*DIST['cd']*DIST['drag_area_m2']*DIST['cp_cg_offset_m']*PERIOD*1e3:.3f} mN m s/orbit")
    rho_cfg = DIST["rho_kgm3"]
    print(f"configured rho {rho_cfg:.1e} = {rho_cfg/dens[140.0].mean():.2f} x the F10.7=140 mean, {rho_cfg/dens[200.0].mean():.2f} x the F10.7=200 mean")
    # fixed-altitude check: MSIS at exactly 513 km at the track points
    rho513 = msis_density(dates, geo[:, 0], geo[:, 1], np.full(len(t), 513.0), 140.0)
    print(f"CHECK fixed 513 km on the same track, F10.7 140: {rho513.mean():.3e} (track altitude effect {100*(dens[140.0].mean()/rho513.mean()-1):+.1f} %)")
    print(f"CHECK prop.yaml design density at 513 km (F10.7 ~150): 6.45e-13 kg/m3; D1 band at 500 km 6e-13 to 5e-12")
    Hscale = None
    rho_a = msis_density(dates[:200], geo[:200, 0], geo[:200, 1], np.full(200, 500.0), 140.0).mean()
    rho_b = msis_density(dates[:200], geo[:200, 0], geo[:200, 1], np.full(200, 530.0), 140.0).mean()
    Hscale = 30.0 / math.log(rho_a / rho_b)
    print(f"density scale height 500-530 km (F10.7 140): {Hscale:.1f} km")
    res["dens"] = dens

    print("\n" + "=" * 72 + "\nWE4.3 wheel momentum to hold the nominal attitude, three orbits\n" + "=" * 72)
    t3 = np.arange(0.0, 3 * PERIOD + 1e-6, 10.0)
    r3, v3, jd3 = propagate(t3)
    gm3 = np.array([gmst(j) for j in jd3])
    resS, eclS = torques_nominal(t3, r3, v3, jd3, gm3, "S")
    resW, _ = torques_nominal(t3, r3, v3, jd3, gm3, "W", field="igrf")
    res["WE43"] = dict(t=t3, S=resS, W=resW, ecl=eclS)
    for lab, rr_ in (("S (simulator model as coded)", resS), ("W (worst-case physical)", resW)):
        print(lab)
        tot = sum(rr_.values())
        for k in ("gg", "gyro", "aero", "srp", "mag"):
            tau = rr_[k]
            h = wheel_momentum(t3, tau)
            i1 = int(round(PERIOD / 10.0))
            print(f"  {k:5s}: |tau| max {np.linalg.norm(tau,axis=1).max():.2e} N m; |h| after 1 orbit {np.linalg.norm(h[i1])*1e3:.4f}, "
                  f"after 3 {np.linalg.norm(h[-1])*1e3:.4f} mN m s; peak |h| {np.linalg.norm(h,axis=1).max()*1e3:.4f}")
        h = wheel_momentum(t3, tot)
        i1 = int(round(PERIOD / 10.0))
        print(f"  TOTAL: h after 1 orbit {np.round(h[i1]*1e3,4)} (|h| {np.linalg.norm(h[i1])*1e3:.4f}); after 3 {np.round(h[-1]*1e3,4)} "
              f"(|h| {np.linalg.norm(h[-1])*1e3:.4f}) mN m s; peak |h| {np.linalg.norm(h,axis=1).max()*1e3:.4f}")
        res["WE43"][lab[0] + "_h"] = h
        # secular rate per orbit: fit a line to |h| at whole-orbit samples
    env_z = 4 * math.sin(30 * DEG) * 5.2e-5 * 5500 * 2 * math.pi / 60
    for key in ("S_h", "W_h"):
        hh = res["WE43"][key]
        rate = np.linalg.norm(hh[-1]) / 3.0
        print(f"  {key[0]}: mean growth of |h| over 3 orbits {rate*1e3:.3f} mN m s/orbit -> 70 % of the Z envelope "
              f"({0.7*env_z*1e3:.1f} mN m s) in {0.7*env_z/rate:.0f} orbits = {0.7*env_z/rate*PERIOD/86400:.1f} days (linear extrapolation)")
    # independent check: pitch (Y) aero accumulation in W equals T_aero x t (no coupling about Y)
    hW = wheel_momentum(t3, resW["aero"])
    print(f"CHECK W aero pitch momentum after 3 orbits {-hW[-1,1]*1e3:.4f} mN m s vs T_aero x 3P = {Ta*3*PERIOD*1e3:.4f}")
    # check the w x h handling: constant inertial torque -> bounded body momentum
    tau_in = np.array([lvlh_dcm(ri, vi) @ np.array([1e-7, 0, 0]) for ri, vi in zip(r3, v3)])
    tau_b = np.array([np.diag([1, -1, -1]) @ ti for ti in tau_in])
    tau_b_inertial = []
    for ri, vi in zip(r3, v3):
        C = nominal_dcm(ri, vi)
        tau_b_inertial.append(C @ np.array([1e-7, 0, 0]))
    h_in = wheel_momentum(t3, np.array(tau_b_inertial))
    print(f"CHECK constant INERTIAL 1e-7 N m torque along ECI X: body-frame |h| bounded? peak {np.linalg.norm(h_in,axis=1).max()*1e3:.4f}, "
          f"after 3 orbits {np.linalg.norm(h_in[-1])*1e3:.4f} mN m s (inertial accumulation would be {1e-7*3*PERIOD*1e3:.3f})")
    h_l = wheel_momentum(t3, np.tile(np.array([1e-7, 0, 0]), (len(t3), 1)))
    print(f"CHECK constant BODY 1e-7 N m about X (roll): |h| after 3 orbits {np.linalg.norm(h_l[-1])*1e3:.4f}, peak {np.linalg.norm(h_l,axis=1).max()*1e3:.4f} mN m s "
          f"(roll-yaw exchange bounds it at 2T/n = {2e-7/N_ORB*1e3:.4f})")
    h_p = wheel_momentum(t3, np.tile(np.array([0, 1e-7, 0]), (len(t3), 1)))
    print(f"CHECK constant BODY 1e-7 N m about Y (pitch): |h| after 3 orbits {np.linalg.norm(h_p[-1])*1e3:.4f} mN m s (= T x 3P {1e-7*3*PERIOD*1e3:.4f})")

    print("\n" + "=" * 72 + "\nSolar-cycle sensitivity of the pitch (Y) wheel loading, model W aero\n" + "=" * 72)
    env_y = 4 * math.cos(30 * DEG) * math.cos(45 * DEG) * 5.2e-5 * 5500 * 2 * math.pi / 60
    for f in F107_CASES + ("config",):
        rho = rho_cfg if f == "config" else dens[f].mean()
        T = 0.5 * rho * V_ORB ** 2 * DIST["cd"] * DIST["drag_area_m2"] * DIST["cp_cg_offset_m"]
        Horb = T * PERIOD
        orbits = 0.70 * env_y / Horb
        print(f"  {str(f):>6}: T_aero {T:.3e} N m, {Horb*1e3:.3f} mN m s/orbit -> 70 % of the Y envelope ({0.7*env_y*1e3:.1f} mN m s) "
              f"in {orbits:.0f} orbits = {orbits*PERIOD/86400:.1f} days")

    print("\n" + "=" * 72 + "\nTorque against altitude (Fig 4.5, P4.1)\n" + "=" * 72)
    alts = np.arange(300.0, 801.0, 25.0)
    tab = altitude_table(alts, dates[:96], geo[:96])
    for a_, row in zip(alts[::4], tab[::4]):
        print(f"  {a_:5.0f} km: gg {row['gg']:.2e}, mag {row['mag']:.2e}, srp {row['srp']:.2e}, aero(70/140/200) "
              f"{row['aero'][70.0]:.2e}/{row['aero'][140.0]:.2e}/{row['aero'][200.0]:.2e}")
    for f in (70.0, 200.0):
        d = np.array([row["aero"][f] - row["mag"] for row in tab])
        k = np.where(np.diff(np.sign(d)) != 0)[0]
        if len(k):
            i = k[0]
            a_x = alts[i] + (alts[i + 1] - alts[i]) * (-d[i]) / (d[i + 1] - d[i])
            # refine with log interpolation
            print(f"P4.1 aero = dipole torque at about {a_x:.0f} km for F10.7 = {f:.0f}")

    print("\n" + "=" * 72 + "\nThrust misalignment (design-review finding)\n" + "=" * 72)
    d_off = PROP["thrust_offset_mm"] * 1e-3
    # Iodine baseline (prop.yaml since 2026-12-04): 0.80 mN in 20-min arcs.
    F_io, T_arc = PROP["thrust_n"], 1200.0
    H_arc = F_io * d_off * T_arc
    print(f"IODINE: torque {F_io*d_off*1e6:.2f} uN m; per 20-min arc {H_arc*1e3:.2f} mN m s about Y = "
          f"{H_arc/env_y*100:.1f} % of the Y envelope ({env_y*1e3:.1f} mN m s); arcs to saturate from zero {env_y/H_arc:.1f}")
    print(f"IODINE: rods max {1.6*2*Beq*1e6:.0f} uN m = {1.6*2*Beq/(F_io*d_off):.1f} x the thrust torque")
    # FORMER LMP-103S module, held constants (prop.yaml at commit 300f32c): kept as worked example
    F_bol, F_eol = 0.33, 0.14
    m_disp = PROP["sc_dry_mass_kg"] + 0.044 + 0.211      # former prop.yaml: start of disposal
    print("FORMER MODULE (worked example):")
    dv_burn = 5.72
    J = m_disp * dv_burn
    Hb = d_off * J
    print(f"torque BOL {F_bol*d_off*1e3:.3f} mN m, EOL {F_eol*d_off*1e3:.3f} mN m (wheel limit 2 mN m per wheel)")
    print(f"impulse per 5.72 m/s disposal burn {J:.1f} N s (m = {m_disp:.3f} kg) -> momentum {Hb*1e3:.0f} mN m s about Y")
    print(f"Y envelope {env_y*1e3:.1f} mN m s: ratio {Hb/env_y:.2f}; time to saturate from zero at BOL {env_y/(F_bol*d_off):.1f} s, at EOL {env_y/(F_eol*d_off):.1f} s")
    print(f"burn duration BOL {J/F_bol:.0f} s, EOL {J/F_eol:.0f} s; rods max {1.6*2*Beq*1e6:.0f} uN m = {1.6*2*Beq/(F_bol*d_off)*100:.1f} % of the BOL torque")
    print(f"max offset for one burn inside 70 % of the Y envelope: {0.7*env_y/J*1e3:.2f} mm; max impulse at 5 mm: {0.7*env_y/d_off:.1f} N s = {0.7*env_y/d_off/m_disp:.2f} m/s")
    print(f"burns needed for the 34.3 m/s disposal at that impulse: {math.ceil(34.3/(0.7*env_y/d_off/m_disp))}")
    print(f"P4.6 1 mm offset: H = {1e-3*J*1e3:.1f} mN m s = {1e-3*J/env_y*100:.0f} % of the Y envelope")
    H_dump = 0.7 * env_y
    print(f"dump of {H_dump*1e3:.1f} mN m s at the measured 1521-2857 s per 20 mN m s: {H_dump/0.020*1521/60:.0f} to {H_dump/0.020*2857/60:.0f} min")
    J_pre = 2 * 0.7 * env_y / d_off
    print(f"pre-biased wheels (-70 % to +70 %): impulse {J_pre:.1f} N s = {J_pre/m_disp:.2f} m/s per burn -> {math.ceil(34.3/(J_pre/m_disp))} burns")
    # one-wing failure CoM shift lever arm
    print(f"one wing failed: CoM shift 28.7 mm along Y -> thrust lever ~28.7 mm: torque {F_bol*0.0287*1e3:.2f} mN m about Z")

    print("\n" + "=" * 72 + "\nOther problem answers\n" + "=" * 72)
    print(f"P4.3 residual dipole for <= 0.1 uN m at the polar field ({2*Beq*1e6:.1f} uT): |m| <= {0.1e-6/(2*Beq)*1e3:.2f} mA m^2 (now {m_res*1e3:.1f})")
    print(f"P4.7 torque T0 sin(2nt): cyclic momentum amplitude T0/(2n); for 0.553 uN m: {0.553e-6/(2*N_ORB)*1e3:.3f} mN m s peak, {2*0.553e-6/(2*N_ORB)*1e3:.3f} peak-to-peak")
    print(f"P4.8 IGRF-14 dipole B0 at the epoch {B0i*1e6:.2f} uT vs sim 31.20 uT: sim stronger by {100*(B0/B0i-1):.1f} %")
    # P4.2 plate model: wings at drive angle 0 and 90 deg, one wing failed CoM shift
    q = 0.5 * rho_cfg * V_ORB ** 2
    A_ram = 0.226 * 0.366
    A_wing = 0.209 * 0.342 * 2
    for ang_d in (0.0, 90.0):
        Aw = A_wing * abs(math.cos(ang_d * DEG))
        F_tot = q * DIST["cd"] * (A_ram + 2 * Aw)
        # one-wing-failed: only +Y wing; CoM at +28.7 mm; wing centre at y = 0.322 m
        Fw = q * DIST["cd"] * Aw; Fb = q * DIST["cd"] * A_ram
        tz = Fw * (0.322 - 0.0287) - Fb * 0.0287
        print(f"P4.2 drive {ang_d:.0f} deg: symmetric wings drag {F_tot:.2e} N, torque 0 (symmetry); one wing failed: yaw torque {tz:.2e} N m")
    return res


def altitude_table(alts, dates, geo):
    ev = np.linalg.eigvalsh(I_CFG)
    m_res = np.linalg.norm(DIST["residual_dipole_am2"])
    rows = []
    for a in alts:
        r = RE + a * 1e3
        v = math.sqrt(MU / r)
        row = dict(gg=1.5 * MU / r ** 3 * (ev[2] - ev[0]), mag=m_res * 2 * B0 * (RE / r) ** 3,
                   srp=P_SUN * DIST["cr"] * DIST["srp_area_m2"] * 0.05, aero={})
        for f in F107_CASES:
            rho = msis_density(dates, geo[:, 0], geo[:, 1], np.full(len(dates), a), f).mean()
            row["aero"][f] = 0.5 * rho * v * v * DIST["cd"] * DIST["drag_area_m2"] * DIST["cp_cg_offset_m"]
        rows.append(row)
    return rows


if __name__ == "__main__":
    main()
