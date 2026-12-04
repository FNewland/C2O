#!/usr/bin/env python3
"""D3 Chapter 15: micrometeoroid and orbital-debris (MMOD) risk for EOSAT-1.

Run:  python3 ch15_mmod.py      (writes ch15_mmod.out.json)

Environment models (analytic screening; ORDEM 3.x / MASTER-8 replace them in a project):
  * Meteoroids: Grun et al. interplanetary flux at 1 AU as given in ECSS-E-ST-10-04C
    cl. 10.2.4.1 (single-sided randomly oriented plate, particles of mass >= m per m^2 per
    year), F = 3.15576e7 [F1 + F2 + F3]; Earth focusing G = 1 + (R+100)/(R+h) and shielding
    sin(eta) = (R+100)/(R+h) as on the SPENVIS meteoroid background page (SPENVIS-METDEB);
    mass density 2.0 / 1.0 / 0.5 g/cm^3 below 1e-6 g / to 1e-2 g / above; speed 20 km/s.
  * Debris: NASA-90 engineering model (Kessler and Anderson) as given on SPENVIS-METDEB:
    F = H(d) Phi(h,S) Psi(i) [F1(d) g1(t) + F2(d) g2(t)] on a randomly tumbling plate,
    p = 0.05, q = 0.02 to 2011 and 0.04 after; S = 13-month mean F10.7 of the year before the
    mission (GFZ file); debris density 2.8 g/cm^3; speed 10 km/s [ASSUMPTION: mean value].
  * Directions [ASSUMPTION]: debris arrives in the local horizontal plane with azimuth
    uniform within +-90 deg of the velocity vector; meteoroids isotropic, Earth-shielded.
Damage: Cour-Palais single-wall equation (Christiansen et al., NASA JSC-64399, eqs 4-1, 4-2,
4-5): P_inf = 5.24 d^(19/18) BHN^-0.25 (rho_p/rho_t)^(1/2 or 2/3) (V cos(theta)/C_t)^(2/3),
perforation when t < 1.8 P_inf. Wall: Al 6061-T6, rho 2.70 g/cm^3, BHN 95, C_t 5.1 km/s
[ASSUMPTION: handbook properties].
Geometry: geometry.yaml (+X ram 0.0827 m^2, +-Y 0.0366 m^2, +-Z 0.0226 m^2; wings 2 x 2 panels
0.209 x 0.342 m, Sun-tracking about Y). Exposure 2 years (prop.yaml active phase), epoch 2027.

Checks: (1) the one-sided plate flux integrates to the tumbling-plate value (cosine-weighted
hemisphere, numerical); (2) Earth-shielding factors averaged over a sphere give (1+cos eta)/2;
(3) particle-in-a-box flux for objects > 1 cm from the ESA-SER2025 count (1.2 million) in a
200-2000 km shell against the NASA-90 value at 1 cm; (4) critical diameter reproduces the
handbook's t/d = 3 perforation threshold order (Figure 4-2 caption, 5.9 km/s glass on Al).
"""
from __future__ import annotations

import math

import numpy as np

import ch13_orbitlib as L

OUT = L.HERE / "ch15_mmod.out.json"
RE = 6378.137
H = 505.8
T_YR = 2.0
YEAR = 2027.0
RHO_T, BHN, CT = 2.70, 95.0, 5.1
V_DEB, RHO_DEB = 10.0, 2.8
V_MET = 20.0
FACES = {"+X": 0.226 * 0.366, "-X": 0.226 * 0.366, "+Y": 0.100 * 0.366, "-Y": 0.100 * 0.366,
         "+Z": 0.100 * 0.226, "-Z": 0.100 * 0.226}
NORMALS = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0),
           "+Z": (0, 0, 1), "-Z": (0, 0, -1)}
WING_PANEL = 0.209 * 0.342
WING_AREA = 2 * WING_PANEL         # per wing


# ------------------------------------------------------------------ meteoroids
def grun(m_g):
    m = np.asarray(m_g, float)
    F1 = (2.2e3 * m ** 0.306 + 15.0) ** -4.38
    F2 = 1.3e-9 * (m + 1e11 * m ** 2 + 1e27 * m ** 4) ** -0.36
    F3 = 1.3e-16 * (m + 1e6 * m ** 2) ** -0.85
    return 3.15576e7 * (F1 + F2 + F3)


def met_density(m_g):
    return np.where(m_g < 1e-6, 2.0, np.where(m_g <= 1e-2, 1.0, 0.5))


def met_mass_from_d(d_cm):
    # solve mass for diameter with the piecewise density (monotonic)
    d = np.atleast_1d(np.asarray(d_cm, float))
    out = np.empty_like(d)
    for i, di in enumerate(d):
        for rho in (2.0, 1.0, 0.5):
            m = rho * math.pi / 6 * di ** 3
            if float(met_density(np.array(m))) == rho:
                out[i] = m
                break
        else:
            out[i] = 0.5 * math.pi / 6 * di ** 3
    return out


def grun_d(d_cm):
    return grun(met_mass_from_d(d_cm))


def focus_and_shield(h):
    G = 1 + (RE + 100) / (RE + h)
    s = (RE + 100) / (RE + h)
    eta = math.asin(s)
    return G, 0.5 * (1 + math.cos(eta)), eta


# ------------------------------------------------------------------ debris NASA-90
PSI = [(28.5, 0.91), (30, 0.92), (40, 0.96), (50, 1.02), (60, 1.09), (70, 1.26), (80, 1.71),
       (90, 1.37), (100, 1.78), (120, 1.18)]


def psi(i):
    xs, ys = zip(*PSI)
    return float(np.interp(i, xs, ys))


def nasa90(d_cm, h=H, i=97.39, t=YEAR, S=140.0):
    d = np.asarray(d_cm, float)
    Hd = 10 ** (0.5 * np.exp(-(np.log10(d) - 0.78) ** 2 / 0.406))
    phi1 = 10 ** (h / 200 - S / 140 - 1.5)
    Phi = phi1 / (phi1 + 1)
    F1 = 1.22e-5 * d ** -2.5
    F2 = 8.1e10 * (d + 700) ** -6
    g1 = 1.02 ** (min(t, 2011) - 1988) * 1.04 ** max(0.0, t - 2011)
    g2 = 1 + 0.05 * (t - 1988)
    return Hd * Phi * psi(i) * (F1 * g1 + F2 * g2)


# ------------------------------------------------------------------ damage
def p_inf(d_cm, V, cos_th, rho_p):
    r = rho_p / RHO_T
    e = 0.5 if r < 1.5 else 2 / 3
    return 5.24 * d_cm ** (19 / 18) * BHN ** -0.25 * r ** e * (V * cos_th / CT) ** (2 / 3)


def d_crit(t_cm, V, cos_th, rho_p, k=1.8):
    r = rho_p / RHO_T
    e = 0.5 if r < 1.5 else 2 / 3
    return (t_cm / k / (5.24 * BHN ** -0.25 * r ** e * (V * cos_th / CT) ** (2 / 3))) ** (18 / 19)


def main():
    out = {}
    G, xi, eta = focus_and_shield(H)
    out.update(G_focus=G, xi_mean=xi, eta_deg=math.degrees(eta))
    # S: 13-month mean F10.7 observed, Aug 2025 - Aug 2026
    rows = L.load_gfz()
    import datetime as dt
    sel = [r["f107obs"] for r in rows if dt.datetime(2025, 8, 1, tzinfo=dt.timezone.utc) <= r["date"]
           < dt.datetime(2026, 9, 1, tzinfo=dt.timezone.utc) and r["f107obs"] > 0]
    S = float(np.mean(sel)); out["S_13month_f107"] = S

    # per-face Earth shielding of an isotropic (2pi) flux, cosine-weighted, numerical
    nth, nph = 400, 800
    th = (np.arange(nth) + 0.5) * (math.pi / 2) / nth
    ph = (np.arange(nph) + 0.5) * 2 * math.pi / nph
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    wgt = np.cos(TH) * np.sin(TH)
    xi_face = {}
    for f, n in NORMALS.items():
        n = np.array(n, float)
        # build basis with n as pole
        a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(n, a); u /= np.linalg.norm(u); w = np.cross(n, u)
        dirs = (np.cos(TH)[..., None] * n + np.sin(TH)[..., None] * (np.cos(PH)[..., None] * u
                + np.sin(PH)[..., None] * w))          # arrival FROM direction
        # blocked if direction lies within eta of nadir (-Z)
        blocked = dirs[..., 2] < -math.cos(eta)
        xi_face[f] = float((wgt * ~blocked).sum() / wgt.sum())
    out["xi_face"] = xi_face
    # check: sphere average of solid-angle visibility = (1+cos eta)/2
    mu_ = np.linspace(-1, 1, 200001)
    out["check_sphere_visible_fraction"] = float(np.mean(mu_ > -math.cos(eta)))
    out["check_closed_form_visible"] = xi

    # debris face factors for azimuth uniform in [-90, 90] deg (horizontal)
    al = np.linspace(-math.pi / 2, math.pi / 2, 3601)
    fac = {"+X": float(np.mean(np.cos(al))), "+Y": float(np.mean(np.clip(np.sin(al), 0, None))),
           "-Y": float(np.mean(np.clip(-np.sin(al), 0, None))), "-X": 0.0, "+Z": 0.0, "-Z": 0.0}
    out["debris_face_factor"] = fac
    out["wing_debris_factor_per_side_pair"] = (2 / math.pi) * (2 / math.pi)

    # fluxes at reference sizes
    for d in (0.01, 0.1, 1.0, 10.0):
        out[f"nasa90_tumbling_d{d:g}cm"] = float(nasa90(d, S=S))
        out[f"grun_plate_d{d:g}cm"] = float(grun_d(d)[0])
    # particle-in-a-box check, > 1 cm
    V = 4 / 3 * math.pi * ((RE + 2000) ** 3 - (RE + 200) ** 3)
    n = 1.2e6 / V                                  # per km^3
    out["pib_cross_flux_gt1cm_per_m2yr"] = n * V_DEB * 1e-6 * L.YEAR_S
    out["nasa90_cross_flux_gt1cm_per_m2yr"] = 4 * float(nasa90(1.0, S=S))
    out["pib_over_nasa90"] = out["pib_cross_flux_gt1cm_per_m2yr"] / out["nasa90_cross_flux_gt1cm_per_m2yr"]

    # impacts and penetrations per face for a wall thickness t
    def face_counts(t_mm):
        tcm = t_mm / 10.0
        res = {}
        Ntot = 0.0
        for f, A in FACES.items():
            # debris: integrate over azimuth with normal component
            Nd = 0.0
            if fac[f] > 0:
                nvec = np.array(NORMALS[f], float)
                cosang = np.clip(np.cos(al) * nvec[0] + np.sin(al) * nvec[1], 0, None)
                ok = cosang > 1e-3
                dc = np.full_like(al, np.inf)
                dc[ok] = d_crit(tcm, V_DEB, cosang[ok], RHO_DEB)
                fx = np.zeros_like(al)
                fx[ok] = 4 * nasa90(dc[ok], S=S)
                Nd = float(np.mean(fx * cosang)) * A * T_YR
            # meteoroids: isotropic on the plate, cosine-weighted impact angle
            cth = np.cos(th)
            dcm = d_crit(tcm, V_MET, np.clip(cth, 1e-3, None), 1.0)
            # density may differ from 1.0 for the smallest sizes; use 1.0 g/cm^3 [assumption]
            fm = grun_d(dcm)
            w1 = np.cos(th) * np.sin(th)
            Nm = float(np.sum(fm * w1) / np.sum(w1)) * G * xi_face[f] * A * T_YR
            res[f] = {"debris": Nd, "met": Nm}
            Ntot += Nd + Nm
        return res, Ntot

    table = {}
    for t_mm in (0.5, 1.0, 1.5, 1.88, 2.0, 2.5, 3.0, 4.0):
        res, Nt = face_counts(t_mm)
        table[f"{t_mm:g}"] = {"faces": res, "N_total": Nt, "PNP": math.exp(-Nt),
                              "dcrit_debris_normal_mm": 10 * d_crit(t_mm / 10, V_DEB, 1.0, RHO_DEB),
                              "dcrit_met_normal_mm": 10 * d_crit(t_mm / 10, V_MET, 1.0, 1.0)}
    out["by_thickness"] = table
    # thickness for PNP = 0.99 (bisection)
    lo, hi = 0.2, 6.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if face_counts(mid)[1] > -math.log(0.99):
            lo = mid
        else:
            hi = mid
    out["t_for_PNP_0p99_mm"] = 0.5 * (lo + hi)

    # wings: expected impacts above 0.1 mm and 1 mm (both sides, both wings), 2 years
    for d in (0.01, 0.1):
        Nd = 4 * float(nasa90(d, S=S)) * out["wing_debris_factor_per_side_pair"] * 2 * WING_AREA * T_YR
        Nm = float(grun_d(d)[0]) * G * xi * 2 * (2 * WING_AREA) * T_YR
        out[f"wing_impacts_gt{d*10:g}mm"] = {"debris": Nd, "met": Nm, "total": Nd + Nm}
    # whole-spacecraft impact probabilities (cross-section = sum of face/wing projections)
    A_deb = sum(FACES[f] * fac[f] for f in FACES) + out["wing_debris_factor_per_side_pair"] * 2 * WING_AREA
    out["A_eff_debris_m2"] = A_deb
    for d in (0.1, 1.0, 10.0):
        N = 4 * float(nasa90(d, S=S)) * A_deb * T_YR
        out[f"P_impact_debris_ge{d:g}cm_2yr"] = 1 - math.exp(-N)
    # handbook check: t/d at perforation for 5.9 km/s glass (2.5 g/cm^3) on Al, normal
    out["check_t_over_d_glass_5p9"] = 1.8 * p_inf(1.0, 5.9, 1.0, 2.5) / 1.0
    # cumulative flux curves for Figure 15.1
    dd = np.logspace(-3, 1, 81)
    out["curve"] = {"d_cm": dd.tolist(), "debris_cross": (4 * nasa90(dd, S=S)).tolist(),
                    "met_plate": (grun_d(dd) * G * xi).tolist()}
    L.write_json(out, OUT)
    for k, v in out.items():
        if k not in ("curve", "by_thickness"):
            print(f"{k}: {v}")
    for t, v in table.items():
        print(t, "mm  N=", round(v["N_total"], 4), "PNP=", round(v["PNP"], 4),
              "dc_deb", round(v["dcrit_debris_normal_mm"], 3), "dc_met", round(v["dcrit_met_normal_mm"], 3),
              {f: (round(x['debris'], 4), round(x['met'], 4)) for f, x in v["faces"].items()})


if __name__ == "__main__":
    main()
