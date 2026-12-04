#!/usr/bin/env python3
"""D3 Chapter 14: drag, decay rate, make-up delta-v and natural lifetime of EOSAT-1.

Run:  python3 ch14_lifetime.py        (about 1 min; writes ch14_lifetime.out.json and the
                                       density cache ch14_density_table.npz)

Inputs
  * subsystems/prop.yaml: B = m/(C_D A) = 77.9 kg/m^2 (decay-method comment), design-case
    density 6.45e-13 kg/m^3, natural lifetimes 5.0 / 14.2 yr (CIRA-72 method).
  * orbit.yaml TLE: a = 6871.9 km (mean motion 15.24 rev/day); mean WGS-84 geodetic altitude
    505.8 km along the track (NUMBERS.md H1); configured label 513 km.
  * NRLMSIS 2.1 (pymsis 0.13): global-mean density, cos-latitude weighted over 15 deg x 5 deg,
    four dates (equinoxes and solstices), Ap = 15 [ASSUMPTION], F10.7 daily = 81-day mean.
  * SWPC Cycle 25 prediction (analysis/data/swpc_predicted_solar_cycle.json, to 2030-12),
    then Cycle 24 observed F10.7 (GFZ file) shifted by +22.0 years as a Cycle 26 analogue
    [ASSUMPTION]; weak-cycle bound: F10.7 = 70 after 2030-12.
  * S5 sensitivity: B = 21 kg/m^2 (S5 NUMBERS.md finding 1: orbit-mean area 0.265 m^2 with
    Sun-tracking wings, wet mass, C_D 2.2).

Independent checks
  * CIRA-72 x prop.yaml method reproduces 4.95 / 14.15 yr (NUMBERS.md H3).
  * Closed form tau ~ H B / (rho sqrt(mu a)) at the start altitude, local scale height from the
    table, against the integration.
  * NRLMSIS 2.1 against NRLMSISE-00 global mean at 505.8 km (model-to-model spread).
  * dimensional check of the make-up delta-v: a_D = rho v^2 / (2B) [m/s^2].
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

import numpy as np

import ch13_orbitlib as L

OUT = L.HERE / "ch14_lifetime.out.json"
CACHE = L.HERE / "ch14_density_table.npz"
ALTS = np.arange(100.0, 811.0, 10.0)
FGRID = np.array([65, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 180, 200, 230, 260], float)
B_CFG = 77.9
B_S5 = 21.0
B_BODY = 12.4 / (2.2 * 0.0827)          # wet mass, body ram face only, C_D 2.2
A0 = 6871.9                              # km, from mean motion (H1)
H_MEAN = 505.8                           # km, mean WGS-84 geodetic altitude (H1)
H_CFG = 513.0
R_EFF = A0 - H_MEAN                      # km: radius that maps mean altitude to a
UTC = timezone.utc
EPOCH = datetime(2026, 8, 20, 12, tzinfo=UTC)


def global_mean(f107, version=2.1, ap=15.0):
    import pymsis
    lats = np.arange(-87.5, 90.0, 5.0)
    lons = np.arange(0.0, 360.0, 15.0)
    dates = np.array(["2026-03-20T12:00", "2026-06-21T12:00",
                      "2026-09-22T12:00", "2026-12-21T12:00"], dtype="datetime64[m]")
    o = pymsis.calculate(dates, lons, lats, ALTS, f107s=np.full(4, f107), f107as=np.full(4, f107),
                         aps=np.full((4, 7), ap), version=version)
    rho = o[..., pymsis.Variable.MASS_DENSITY]
    w = np.cos(np.radians(lats))[None, None, :, None]
    return (rho * w).sum(axis=(0, 1, 2)) / (w.sum() * 4 * len(lons))


def density_table():
    if CACHE.exists():
        z = np.load(CACHE)
        if np.array_equal(z["alts"], ALTS) and np.array_equal(z["f"], FGRID):
            return z["logrho"]
    lr = np.array([np.log(global_mean(f)) for f in FGRID])   # (nF, nalt)
    np.savez(CACHE, alts=ALTS, f=FGRID, logrho=lr)
    return lr


LOGRHO = None


def rho_msis(h, f107):
    """Global-mean NRLMSIS 2.1 density (kg/m^3), bilinear in (F10.7, h) on log rho."""
    global LOGRHO
    if LOGRHO is None:
        LOGRHO = density_table()
    f = min(max(f107, FGRID[0]), FGRID[-1])
    j = int(np.searchsorted(FGRID, f) - 1); j = max(0, min(j, len(FGRID) - 2))
    wf = (f - FGRID[j]) / (FGRID[j + 1] - FGRID[j])
    row = (1 - wf) * LOGRHO[j] + wf * LOGRHO[j + 1]
    if h >= ALTS[-1]:
        # extrapolate with the top scale height
        H = (ALTS[-1] - ALTS[-2]) / (row[-2] - row[-1])
        return float(math.exp(row[-1] - (h - ALTS[-1]) / H))
    return float(math.exp(np.interp(h, ALTS, row)))


# ------------------------------------------------------------------ F10.7 scenarios
def monthly_f107_obs():
    rows = L.load_gfz()
    acc = {}
    for r in rows:
        if r["f107obs"] > 0:
            acc.setdefault((r["date"].year, r["date"].month), []).append(r["f107obs"])
    return {k: float(np.mean(v)) for k, v in acc.items()}


def build_forecast(which="predicted_f10.7", after="analogue"):
    pred = {(int(p["time-tag"][:4]), int(p["time-tag"][5:7])): float(p[which])
            for p in L.load_swpc_pred()}
    obs = monthly_f107_obs()
    last = max(pred)

    def f(t: datetime):
        key = (t.year, t.month)
        if key in pred:
            return pred[key]
        if key < min(pred):
            return obs.get(key, 140.0)
        if after == "weak":
            return 70.0
        # analogue: Cycle 24/25 observed, shifted +22 years (repeat if beyond data)
        y, m = t.year - 22, t.month
        while (y, m) not in obs:
            y -= 22
            if y < 1950:
                return 70.0
        return obs[(y, m)]
    return f, last


# ------------------------------------------------------------------ integrators
def decay_circular(h0, B, fseries, t0=EPOCH, h_end=120.0, rfn=None, max_years=200.0):
    """RK4 on h with da/dt = -sqrt(mu a) rho / B, a = R_EFF + h. fseries(t) -> F10.7.
    Returns lifetime (yr) and a thinned history [(years, h)]."""
    rfn = rfn or rho_msis
    mu = L.MU * 1e9
    t, h, hist = 0.0, h0, [(0.0, h0)]
    while h > h_end and t < max_years * L.YEAR_S:
        now = t0 + timedelta(seconds=t)
        f = fseries(now)

        def dhdt(hh):
            a = (R_EFF + hh) * 1e3
            return -math.sqrt(mu * a) * rfn(hh, f) / B / 1e3

        k1 = dhdt(h)
        dt = min(5 * 86400.0, max(600.0, 0.5 / abs(k1)))
        k2 = dhdt(h + 0.5 * dt * k1); k3 = dhdt(h + 0.5 * dt * k2); k4 = dhdt(h + dt * k3)
        h += dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6; t += dt
        if not hist or t / L.YEAR_S - hist[-1][0] > 0.02 or h < 200:
            hist.append((t / L.YEAR_S, h))
    return t / L.YEAR_S, hist


def const(f):
    return lambda t: f


# CIRA-72 (prop.yaml method reproduction) from the baseline script
_BL = None


def rho_cira(h, scale=1.0):
    global _BL
    if _BL is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("bl", L.HERE / "00_baseline_check.py")
        _BL = importlib.util.module_from_spec(spec); spec.loader.exec_module(_BL)
    return _BL.rho_cira(h, scale)


def rho_msis_vec(h, f107):
    """Vectorised rho_msis for an array of altitudes (km)."""
    global LOGRHO
    if LOGRHO is None:
        LOGRHO = density_table()
    f = min(max(f107, FGRID[0]), FGRID[-1])
    j = int(np.searchsorted(FGRID, f) - 1); j = max(0, min(j, len(FGRID) - 2))
    wf = (f - FGRID[j]) / (FGRID[j + 1] - FGRID[j])
    row = (1 - wf) * LOGRHO[j] + wf * LOGRHO[j + 1]
    h = np.asarray(h, float)
    Ht = (ALTS[-1] - ALTS[-2]) / (row[-2] - row[-1])
    val = np.interp(h, ALTS, row)
    hi = h > ALTS[-1]
    val[hi] = row[-1] - (h[hi] - ALTS[-1]) / Ht
    return np.exp(val)


def main():
    out = {"B_cfg": B_CFG, "B_S5": B_S5, "B_body_face": B_BODY, "a0_km": A0,
           "h_mean_km": H_MEAN, "R_eff_km": R_EFF}
    # densities at the start altitudes
    for f in (70.0, 140.0, 200.0):
        out[f"rho_gm_{int(f)}_at_513"] = rho_msis(H_CFG, f)
        out[f"rho_gm_{int(f)}_at_505p8"] = rho_msis(H_MEAN, f)
    out["rho_ratio_505p8_over_513_F140"] = out["rho_gm_140_at_505p8"] / out["rho_gm_140_at_513"]
    # model-to-model: NRLMSISE-00 global mean at 505.8 km, F10.7 140
    gm00 = global_mean(140.0, version=0)
    out["rho_msise00_140_at_505p8"] = float(math.exp(np.interp(H_MEAN, ALTS, np.log(gm00))))
    out["ratio_msis21_over_msise00_F140"] = out["rho_gm_140_at_505p8"] / out["rho_msise00_140_at_505p8"]
    gm00_70 = global_mean(70.0, version=0)
    out["rho_msise00_70_at_505p8"] = float(math.exp(np.interp(H_MEAN, ALTS, np.log(gm00_70))))
    out["ratio_msis21_over_msise00_F70"] = out["rho_gm_70_at_505p8"] / out["rho_msise00_70_at_505p8"]

    # decay rates and make-up delta-v at the start (along-track density from ch13 run)
    import json
    mtq = json.loads((L.HERE / "ch13_mtq_authority.out.json").read_text())
    v = mtq["v_rel_mean_m_s"]
    mu = L.MU * 1e9
    for f in (70, 140, 200):
        rho_t = mtq[f"rho_track_mean_F{f}"]
        aD = rho_t * v ** 2 / (2 * B_CFG)
        out[f"rho_track_F{f}"] = rho_t
        out[f"aD_F{f}_m_s2"] = aD
        out[f"dv_per_yr_F{f}_B77p9"] = aD * L.YEAR_S
        out[f"dv_per_yr_F{f}_B21"] = rho_t * v ** 2 / (2 * B_S5) * L.YEAR_S
        out[f"dadt_F{f}_km_per_yr"] = math.sqrt(mu * A0 * 1e3) * rho_t / B_CFG * L.YEAR_S / 1e3
    out["dv_per_yr_design_prop_yaml"] = 6.45e-13 * 7605.0 ** 2 / (2 * B_CFG) * L.YEAR_S
    out["dv_2yr_budget_line_prop_yaml"] = 15.1

    # sustained-activity lifetimes
    for f in (70.0, 140.0, 200.0):
        for lab, h0 in (("513", H_CFG), ("505p8", H_MEAN)):
            out[f"life_F{int(f)}_h{lab}_B77p9"] = decay_circular(h0, B_CFG, const(f))[0]
        out[f"life_F{int(f)}_h505p8_B21"] = decay_circular(H_MEAN, B_S5, const(f))[0]
    # closed-form check at F140, 505.8 km
    lr = np.log([rho_msis(H_MEAN - 5, 140), rho_msis(H_MEAN + 5, 140)])
    Hs = 10.0 / (lr[0] - lr[1])
    out["scale_height_505p8_F140_km"] = Hs
    out["closed_form_F140_yr"] = (Hs * 1e3 * B_CFG / (rho_msis(H_MEAN, 140) * math.sqrt(mu * A0 * 1e3))
                                  / L.YEAR_S)
    # CIRA-72 method reproduction (prop.yaml): integrate with R = RE + h and h0 = 513
    out["cira_mean_reproduction_yr"] = decay_circular(
        H_CFG, B_CFG, const(0), rfn=lambda h, f: rho_cira(h))[0]

    # forecast-driven lifetimes
    hist = {}
    for lab, which, after in (("pred", "predicted_f10.7", "analogue"),
                              ("high75", "high75_f10.7", "analogue"),
                              ("low75", "low75_f10.7", "analogue"),
                              ("pred_weak26", "predicted_f10.7", "weak")):
        fs, last = build_forecast(which, after)
        for lab2, h0 in (("513", H_CFG), ("505p8", H_MEAN)):
            life, hh = decay_circular(h0, B_CFG, fs)
            out[f"life_fc_{lab}_h{lab2}_B77p9"] = life
            if lab2 == "505p8":
                hist[lab] = hh
        out[f"life_fc_{lab}_h505p8_B21"] = decay_circular(H_MEAN, B_S5, fs)[0]
    fs, last = build_forecast()
    out["forecast_last_month"] = f"{last[0]}-{last[1]:02d}"
    out["forecast_mean_f107_2026_08_to_2028_08"] = float(np.mean(
        [fs(EPOCH + timedelta(days=30.44 * k)) for k in range(24)]))
    out["forecast_series"] = [(k / 12.0, fs(EPOCH + timedelta(days=30.44 * k))) for k in range(0, 12 * 30)]
    # histories for Figure 14.1
    for f in (70.0, 140.0, 200.0):
        hist[f"F{int(f)}"] = decay_circular(H_MEAN, B_CFG, const(f))[1]
    out["histories_h505p8_B77p9"] = hist
    # lifetime vs initial altitude (Figure 14.2)
    grid = list(range(300, 701, 25))
    lv = {}
    for lab, fser in (("F70", const(70.0)), ("F140", const(140.0)), ("F200", const(200.0)),
                      ("forecast", build_forecast()[0])):
        lv[lab] = [decay_circular(float(h), B_CFG, fser, max_years=400)[0] for h in grid]
    out["life_vs_alt"] = {"h_km": grid, **lv}
    # altitude for a 5-year and a 25-year life at sustained F10.7 = 70 (bisection)
    def h_for(target, f):
        lo, hi = 300.0, 700.0
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            if decay_circular(mid, B_CFG, const(f), max_years=400)[0] > target:
                hi = mid
            else:
                lo = mid
        return 0.5 * (lo + hi)
    out["h_for_5yr_F70"] = h_for(5.0, 70.0)
    out["h_for_25yr_F70"] = h_for(25.0, 70.0)
    out["h_for_5yr_F140"] = h_for(5.0, 140.0)
    L.write_json(out, OUT)
    for k, val in out.items():
        if k not in ("forecast_series", "histories_h505p8_B77p9", "life_vs_alt"):
            print(f"{k}: {val}")
    print("life_vs_alt:", {k: [round(x, 2) for x in v] for k, v in out["life_vs_alt"].items()})


if __name__ == "__main__":
    main()
