#!/usr/bin/env python3
"""L2 Chapter 3 -- orbital lifetime and natural cleansing for EOSAT-1.

Produces every computed number of Chapter 3:

  L1  WE 3.1: natural lifetime from 513 km with the CIRA-72 exponential table (mean, x0.35),
      reusing the integrator of 00_baseline_check.py (H1), plus the closed-form single-scale-
      height lifetime t = H B/(rho0 sqrt(mu a0)) (1 - exp(-dh/H)) as an analytic check
  L2  decay histories for Figure 3.1 (circular natural decay; 513 x 390 km disposal orbit)
  L3  lifetime map vs initial altitude for B = 25.5, 77.9, 150 kg/m2 (Figure 3.2)
  L4  WE 3.2: sensitivity to area and attitude (bus ram face, tumbling, wings face-on)
  L5  WE 3.3: NRLMSIS 2.1 cross-check with pymsis: global-mean density profiles for
      F10.7 = F10.7a = 70 and 140 (Ap 12) and lifetimes from 513 km and from 513 x 390 km;
      the targets are prop.yaml's 4.7 yr (F 140), 33 yr (sustained F 70) and 7.2 yr
      (disposal orbit, sustained F 70)  (NUMBERS.md note N-3)
  L6  equivalent constant F10.7 of the CIRA x1 and x0.35 cases (NRLMSIS table of SpaceCDF)
  L7  WE 3.4: lifetime as a distribution for EOSAT-1's own end-of-mission date: NOAA cycle-25
      prediction and three cycle-26 amplitudes (SpaceCDF physics/disposal.py, MIT), five
      ballistic-coefficient multipliers, end of mission spread over 2028-08 to 2029-08
      (2-yr active phase to 3-yr design life). Percentiles p10/p50/p90 (Figure 3.3)
  L8  scaling checks: lifetime proportional to B and to 1/k; thermospheric cooling example

Checks: quadrature vs ODE (H1); 1/k and B scaling; closed form vs numerical; the vectorised
fixed-step ensemble integrator against solve_ivp for one member; pymsis global mean against
the SpaceCDF NRLMSIS 2.1 table at 400/513/600 km.

Usage: python3 ch03_lifetime.py   (writes ch03_lifetime.out.json/.out.txt and ch03_series.out.json)
Runtime ~1-2 min.
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("l2base", HERE / "00_baseline_check.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
sys.path.insert(0, str(REPO / "design" / "packages" / "spacecdf-common" / "src"))
from spacecdf_common.physics import disposal as scdf  # noqa: E402

MU, RE, YEAR = base.MU, base.RE, base.YEAR
H_STOP = base.H_STOP
B0 = 77.9
M_DRY, CD = 12.0, 2.2
T_EPOCH = 2026 + (232.5 - 1) / 365.25          # TLE epoch 2026-08-20T12:00Z (orbit.yaml)


def r3(x):
    return float(f"{x:.3g}")


# ------------------------------------------------------------------ generic decay with any rho(h)
_EG = np.linspace(0.0, 2 * np.pi, 361)[:-1]


def avg_rates(a, e, B, rho_fn):
    cosE = np.cos(_EG)
    r = a * (1 - e * cosE)
    v2 = MU * (2.0 / r - 1.0 / a)
    v = np.sqrt(v2)
    aT = -rho_fn(r - RE) * v2 / (2.0 * B)
    cosf = (cosE - e) / (1 - e * cosE)
    w = 1 - e * cosE
    return np.mean(2 * a * a * v * aT / MU * w), np.mean(2 * (e + cosf) * aT / v * w)


def lifetime_generic(ha_km, hp_km, B, rho_fn, tmax_yr=300.0):
    ra, rp = RE + ha_km * 1e3, RE + hp_km * 1e3
    a0, e0 = (ra + rp) / 2, (ra - rp) / (ra + rp)

    def f(t, y):
        a, e = max(y[0], RE + 50e3), min(max(y[1], 0.0), 0.5)
        da, de = avg_rates(a, e, B, rho_fn)
        return [da, de if e > 1e-6 else min(de, 0.0)]

    def hit(t, y):
        return y[0] * (1 - max(y[1], 0.0)) - (RE + H_STOP)
    hit.terminal, hit.direction = True, -1
    sol = solve_ivp(f, (0, tmax_yr * YEAR), [a0, e0], events=hit, rtol=1e-7, atol=[1.0, 1e-9],
                    max_step=5 * 86400.0)
    return sol.t_events[0][0] / YEAR if sol.t_events[0].size else float("inf")


# ------------------------------------------------------------------ NRLMSIS (pymsis) global mean
def msis_global_mean(f107, ap=12.0):
    import pymsis
    alts = np.arange(100.0, 801.0, 5.0)
    lats = np.arange(-87.5, 90.0, 5.0)
    lons = np.arange(0.0, 360.0, 15.0)
    dates = np.array(["2026-03-20T12:00", "2026-06-21T12:00", "2026-09-22T12:00",
                      "2026-12-21T12:00"], dtype="datetime64[m]")
    out = pymsis.calculate(dates, lons, lats, alts, f107s=[f107] * len(dates),
                           f107as=[f107] * len(dates), aps=[[ap] * 7] * len(dates))
    rho = out[..., 0]                                # (date, lon, lat, alt)
    w = np.cos(np.radians(lats))
    rho_m = np.average(rho.mean(axis=(0, 1)), axis=0, weights=w)
    return alts, rho_m


def make_rho_interp(alts_km, rho):
    la = np.log(rho)

    def fn(h_m):
        h = np.asarray(h_m, float) / 1e3
        return np.exp(np.interp(h, alts_km, la, left=la[0], right=la[-1]))
    return fn


# ------------------------------------------------------------------ SpaceCDF NRLMSIS 2.1 table, vectorised
_TAB_ALT = np.array(scdf._ALTS)
_TAB_F = np.array([f for f, _ in scdf._LOG_RHO], float)
_TAB = np.array([row for _, row in scdf._LOG_RHO])        # (nF, nalt) log10 rho


def _lin_extrap(x, xs, ys):
    """Vectorised linear interpolation with linear extrapolation (as scdf._interp1)."""
    i = np.clip(np.searchsorted(xs, x, side="right") - 1, 0, len(xs) - 2)
    t = (x - xs[i]) / (xs[i + 1] - xs[i])
    return ys[..., i] + t * (ys[..., i + 1] - ys[..., i]) if ys.ndim == 1 else None


def rho_table(h_km, F):
    """log-bilinear SpaceCDF table, linear extrapolation in altitude, F clamped (as scdf)."""
    h = np.asarray(h_km, float)
    F = np.clip(np.asarray(F, float), _TAB_F[0], _TAB_F[-1])
    i = np.clip(np.searchsorted(_TAB_ALT, h, side="right") - 1, 0, len(_TAB_ALT) - 2)
    t = (h - _TAB_ALT[i]) / (_TAB_ALT[i + 1] - _TAB_ALT[i])
    j = np.clip(np.searchsorted(_TAB_F, F, side="right") - 1, 0, len(_TAB_F) - 2)
    u = (F - _TAB_F[j]) / (_TAB_F[j + 1] - _TAB_F[j])
    l00, l01 = _TAB[j, i], _TAB[j, i + 1]
    l10, l11 = _TAB[j + 1, i], _TAB[j + 1, i + 1]
    lo = l00 + t * (l01 - l00)
    hi = l10 + t * (l11 - l10)
    return 10.0 ** (lo + u * (hi - lo))


def ensemble_lifetimes(ha_km, hp_km, B, t0_yr, scen, dt_days=1.0, tmax_yr=60.0, ne=90):
    """Vectorised fixed-step (RK2) orbit-averaged decay with time-varying F10.7(t)."""
    B = np.asarray(B, float)
    t0 = np.asarray(t0_yr, float)
    n = B.size
    ra, rp = RE + ha_km * 1e3, RE + hp_km * 1e3
    a = np.full(n, (ra + rp) / 2)
    e = np.full(n, (ra - rp) / (ra + rp))
    E = np.linspace(0, 2 * np.pi, ne, endpoint=False)
    cosE = np.cos(E)[None, :]
    life = np.full(n, np.nan)
    alive = np.ones(n, bool)
    dt = dt_days * 86400.0
    t = 0.0
    fcache = {}

    def F_of(tt):
        key = round(tt * 365.25 / dt_days)
        if key not in fcache:
            fcache[key] = np.array([scdf.f107_at(float(x), s) for x, s in zip(t0 + tt, scen)])
        return fcache[key]

    def rates(a, e, F):
        r = a[:, None] * (1 - e[:, None] * cosE)
        v2 = MU * (2.0 / r - 1.0 / a[:, None])
        v = np.sqrt(v2)
        rho = rho_table((r - RE) / 1e3, F[:, None])
        aT = -rho * v2 / (2.0 * B[:, None])
        cosf = (cosE - e[:, None]) / (1 - e[:, None] * cosE)
        w = 1 - e[:, None] * cosE
        da = np.mean(2 * a[:, None] ** 2 * v * aT / MU * w, axis=1)
        de = np.mean(2 * (e[:, None] + cosf) * aT / v * w, axis=1)
        de = np.where(e > 1e-6, de, np.minimum(de, 0.0))
        return da, de

    while alive.any() and t < tmax_yr * YEAR:
        F1 = F_of(t / YEAR)
        da1, de1 = rates(a, e, F1)
        am, em = a + 0.5 * dt * da1, np.clip(e + 0.5 * dt * de1, 0, 0.5)
        F2 = F_of((t + 0.5 * dt) / YEAR)
        da2, de2 = rates(am, em, F2)
        a_new = np.where(alive, a + dt * da2, a)
        e_new = np.where(alive, np.clip(e + dt * de2, 0, 0.5), e)
        t += dt
        down = alive & (a_new * (1 - e_new) - RE < H_STOP)
        life[down] = t / YEAR
        alive &= ~down
        a, e = a_new, e_new
    return life


def scdf_rho_fn(F):
    return lambda h_m: rho_table(np.asarray(h_m) / 1e3, F)


# ------------------------------------------------------------------ main
def main():
    out = {"inputs": {"B_kg_m2": B0, "h0_km": 513.0, "disposal_perigee_km": 390.0,
                      "solmin_scale": base.SOLMIN, "stop_km": H_STOP / 1e3,
                      "tle_epoch_decimal_year": round(T_EPOCH, 3)},
           "checks": {}}
    series = {}

    # L1 baseline
    Lm = base.lifetime_circular(513e3, B0, 1.0)
    Ls = base.lifetime_circular(513e3, B0, base.SOLMIN)
    out["L1"] = {"natural_mean_yr": round(Lm, 2), "natural_solmin_yr": round(Ls, 2),
                 "ratio": round(Ls / Lm, 3)}
    out["checks"]["quadrature_mean_yr"] = round(base.lifetime_circular_quadrature(513e3, B0, 1.0), 2)
    # closed form, single scale height from the 500 km layer
    H = 63.822e3
    rho0 = float(base.rho(513e3))
    a0 = RE + 513e3
    t_cf = H * B0 / (rho0 * math.sqrt(MU * a0)) * (1 - math.exp(-(513e3 - H_STOP) / H)) / YEAR
    out["L1"]["closed_form_H63.8_yr"] = round(t_cf, 2)
    out["L1"]["closed_form_over_numerical"] = round(t_cf / Lm, 3)
    out["L1"]["rho_513_mean_kg_m3"] = r3(rho0)
    out["L1"]["time_to_fall_one_H_yr"] = round(H * B0 / (rho0 * math.sqrt(MU * a0)) / YEAR, 2)
    # decay rate at 513 km
    dadt = rho0 * math.sqrt(MU * a0) / B0
    out["L1"]["decay_rate_513_mean_km_per_yr"] = round(dadt * YEAR / 1e3, 1)
    out["L1"]["decay_rate_513_mean_m_per_day"] = round(dadt * 86400.0, 1)
    # energy method check: delta a per rev = -2 pi rho a^2 / B
    da_rev = 2 * math.pi * rho0 * a0 ** 2 / B0
    T_orb = 2 * math.pi * math.sqrt(a0 ** 3 / MU)
    out["checks"]["energy_method_da_per_rev_m"] = round(da_rev, 3)
    out["checks"]["energy_method_rate_m_per_day"] = round(da_rev / T_orb * 86400, 1)

    # L2 histories
    for lab, (ha, hp, sc) in {"natural_mean": (513, 513, 1.0), "natural_solmin": (513, 513, base.SOLMIN),
                              "disposal_mean": (513, 390, 1.0), "disposal_solmin": (513, 390, base.SOLMIN)}.items():
        ra, rp = RE + ha * 1e3, RE + hp * 1e3
        a_0, e_0 = (ra + rp) / 2, (ra - rp) / (ra + rp)

        def f(t, y, sc=sc):
            a, e = max(y[0], RE + 50e3), min(max(y[1], 0.0), 0.5)
            da, de = base._avg_rates(a, e, B0, sc)
            return [da, de if e > 1e-6 else min(de, 0.0)]

        def hit(t, y):
            return y[0] * (1 - max(y[1], 0.0)) - (RE + H_STOP)
        hit.terminal, hit.direction = True, -1
        sol = solve_ivp(f, (0, 100 * YEAR), [a_0, e_0], events=hit, rtol=1e-7, atol=[1.0, 1e-9],
                        max_step=5 * 86400.0, dense_output=True)
        T = sol.t_events[0][0]
        tt = np.linspace(0, T, 600)
        y = sol.sol(tt)
        series[lab] = {"t_yr": (tt / YEAR).round(4).tolist(),
                       "hp_km": ((y[0] * (1 - y[1]) - RE) / 1e3).round(2).tolist(),
                       "ha_km": ((y[0] * (1 + y[1]) - RE) / 1e3).round(2).tolist()}
        out.setdefault("L2", {})[lab + "_yr"] = round(T / YEAR, 2)
        # time for the disposal orbit to circularise (e < 0.001)
        if lab.startswith("disposal"):
            ecc = y[1]
            k = int(np.argmax(ecc < 1e-3)) if (ecc < 1e-3).any() else -1
            out["L2"][lab + "_circularised_at_yr"] = round(float(tt[k] / YEAR), 2) if k >= 0 else None
            out["L2"][lab + "_alt_at_circularisation_km"] = round(float((y[0][k] - RE) / 1e3), 0) if k >= 0 else None

    # L3 lifetime map
    hs = np.arange(300.0, 801.0, 10.0)
    lmap = {}
    for Bv in (25.5, 77.9, 150.0):
        for sc, lab in ((1.0, "mean"), (base.SOLMIN, "solmin")):
            vals = []
            for h in hs:
                L = base.lifetime_circular(h * 1e3, Bv, sc)
                vals.append(round(L, 3) if math.isfinite(L) else 300.0)
            lmap[f"B{Bv:g}_{lab}"] = vals
    series["lifetime_map"] = {"h_km": hs.tolist(), **lmap}

    def alt_for(target, Bv, sc):
        lo, hi = 300.0, 800.0
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if base.lifetime_circular(mid * 1e3, Bv, sc) > target:
                hi = mid
            else:
                lo = mid
        return round(0.5 * (lo + hi), 1)
    out["L3"] = {"alt_5yr_B77.9_mean_km": alt_for(5.0, 77.9, 1.0),
                 "alt_5yr_B77.9_solmin_km": alt_for(5.0, 77.9, base.SOLMIN),
                 "alt_25yr_B77.9_mean_km": alt_for(25.0, 77.9, 1.0),
                 "alt_25yr_B77.9_solmin_km": alt_for(25.0, 77.9, base.SOLMIN),
                 "alt_5yr_B25.5_solmin_km": alt_for(5.0, 25.5, base.SOLMIN),
                 "alt_5yr_B150_solmin_km": alt_for(5.0, 150.0, base.SOLMIN),
                 "L_400km_B77.9_mean_yr": round(base.lifetime_circular(400e3, 77.9, 1.0), 2),
                 "L_550km_B77.9_mean_yr": round(base.lifetime_circular(550e3, 77.9, 1.0), 2)}
    # Problem 3: a 3U CubeSat, 4.0 kg, C_D 2.2, mean area 0.03 m2 [ASSUMPTION]
    B3u = 4.0 / (2.2 * 0.03)
    out["L3"]["P3_3U_B_kg_m2"] = round(B3u, 1)
    out["L3"]["P3_3U_400km_mean_yr"] = round(base.lifetime_circular(400e3, B3u, 1.0), 2)
    out["L3"]["P3_3U_550km_mean_yr"] = round(base.lifetime_circular(550e3, B3u, 1.0), 2)
    out["L3"]["P3_3U_400km_solmin_yr"] = round(base.lifetime_circular(400e3, B3u, base.SOLMIN), 2)
    out["L3"]["P3_3U_550km_solmin_yr"] = round(base.lifetime_circular(550e3, B3u, base.SOLMIN), 2)

    # L4 area / attitude sensitivity
    cases = {"config_0.07": 0.07, "bus_ram_face_0.0827": 0.0827, "tumbling_0.214": 0.214,
             "bus_plus_wings_faceon_0.369": 0.3686}
    L4 = {}
    for k, A in cases.items():
        Bv = M_DRY / (CD * A)
        L4[k] = {"B": round(Bv, 1), "mean_yr": round(base.lifetime_circular(513e3, Bv, 1.0), 2),
                 "solmin_yr": round(base.lifetime_circular(513e3, Bv, base.SOLMIN), 2),
                 "disposal_solmin_yr": round(base.lifetime_eccentric(513e3, 390e3, Bv, base.SOLMIN), 2)}
    out["L4"] = L4
    out["checks"]["B_scaling_tumble_vs_config_solmin"] = round(L4["config_0.07"]["solmin_yr"] *
                                                             (M_DRY / (CD * 0.214)) / B0, 2)

    # L5 NRLMSIS via pymsis
    prof = {}
    for F in (70.0, 140.0):
        alts, rm = msis_global_mean(F)
        prof[F] = (alts, rm)
    out["L5"] = {}
    for F in (70.0, 140.0):
        alts, rm = prof[F]
        fn = make_rho_interp(alts, rm)
        out["L5"][f"rho_513_F{F:g}"] = r3(float(fn(513e3)))
        out["L5"][f"natural_F{F:g}_yr"] = round(lifetime_generic(513, 513, B0, fn), 2)
        out["L5"][f"disposal_F{F:g}_yr"] = round(lifetime_generic(513, 390, B0, fn), 2)
    out["L5"]["targets_prop_yaml"] = {"natural_F140": 4.7, "natural_F70": 33, "disposal_F70": 7.2}
    out["L5"]["rho_513_CIRA_mean"] = r3(rho0)
    out["L5"]["rho_513_CIRA_solmin"] = r3(rho0 * base.SOLMIN)
    # check against SpaceCDF table
    chk = {}
    for F in (70.0, 140.0):
        alts, rm = prof[F]
        fn = make_rho_interp(alts, rm)
        for h in (400.0, 513.0, 600.0):
            chk[f"F{F:g}_{h:g}km_pymsis_over_table"] = round(float(fn(h * 1e3)) / float(rho_table(h, F)), 3)
    out["checks"]["pymsis_vs_spacecdf_table"] = chk
    series["msis_profiles"] = {"alt_km": prof[70.0][0].tolist(),
                               "rho_F70": [r3(x) for x in prof[70.0][1]],
                               "rho_F140": [r3(x) for x in prof[140.0][1]]}

    # L6 equivalent constant F10.7 of the CIRA cases (table model)
    def life_F(F):
        return lifetime_generic(513, 513, B0, scdf_rho_fn(F))

    def F_for(target):
        lo, hi = 65.0, 230.0
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            if life_F(mid) > target:
                lo = mid
            else:
                hi = mid
        return round(0.5 * (lo + hi), 1)
    out["L6"] = {"F_equiv_CIRA_mean": F_for(Lm), "F_equiv_CIRA_solmin": F_for(Ls),
                 "table_natural_F140_yr": round(life_F(140.0), 2),
                 "table_natural_F70_yr": round(life_F(70.0), 2)}

    # L7 ensemble from EOSAT-1's own end-of-mission date
    eom = T_EPOCH + 2.0 + np.arange(0, 13) / 12.0
    Bm = np.array([0.70, 0.85, 1.00, 1.15, 1.30])
    scen = ["weak", "nominal", "strong"]
    grid = [(t, b, s) for t in eom for b in Bm for s in scen]
    t0s = np.array([g[0] for g in grid])
    Bs = B0 * np.array([g[1] for g in grid])
    ss = [g[2] for g in grid]
    nat = ensemble_lifetimes(513, 513, Bs, t0s, ss)
    dis = ensemble_lifetimes(513, 390, Bs, t0s, ss)
    out["checks"]["ensemble_member_count"] = len(grid)

    def pct(x):
        return {"p10": round(float(np.percentile(x, 10)), 2), "p50": round(float(np.percentile(x, 50)), 2),
                "p90": round(float(np.percentile(x, 90)), 2), "min": round(float(np.min(x)), 2),
                "max": round(float(np.max(x)), 2),
                "frac_le_5yr": round(float(np.mean(x <= 5.0)), 3)}
    out["L7"] = {"natural": pct(nat), "disposal": pct(dis),
                 "eom_range": [round(float(eom[0]), 3), round(float(eom[-1]), 3)],
                 "B_multipliers": Bm.tolist(), "cycle26_scenarios": scen}
    # nominal single case at 2-yr EOM
    one_nat = ensemble_lifetimes(513, 513, np.array([B0] * 3), np.array([eom[0]] * 3), scen)
    one_dis = ensemble_lifetimes(513, 390, np.array([B0] * 3), np.array([eom[0]] * 3), scen)
    out["L7"]["eom2028_B77.9_natural_weak_nom_strong"] = [round(float(x), 2) for x in one_nat]
    out["L7"]["eom2028_B77.9_disposal_weak_nom_strong"] = [round(float(x), 2) for x in one_dis]
    out["L7"]["F107_at_eom2028"] = round(scdf.f107_at(float(eom[0]), "nominal"), 1)
    out["L7"]["F107_min_2028_2034_nominal"] = round(min(scdf.f107_at(x, "nominal") for x in np.arange(2028.6, 2034, 0.05)), 1)
    yrs = np.arange(2026.5, 2045.0, 1 / 12)
    series["f107"] = {"year": yrs.round(3).tolist(),
                      **{s: [round(scdf.f107_at(float(y), s), 1) for y in yrs] for s in scen}}
    series["ensemble"] = {"natural": [round(float(x), 3) for x in nat],
                          "disposal": [round(float(x), 3) for x in dis]}
    # check vectorised integrator against solve_ivp with constant F = 140
    v1 = ensemble_lifetimes(513, 513, np.array([B0]), np.array([2000.0]), ["nominal"], tmax_yr=40)
    # constant-F version via the generic ODE (monkey: use table rho at F140)
    ode = lifetime_generic(513, 513, B0, scdf_rho_fn(140.0))
    out["checks"]["vectorised_vs_ode_F140_note"] = "vectorised uses F(t) from 2000.0 (cycle 23 shape); ODE constant F140"
    # constant-F vectorised check
    saved = scdf.f107_at
    scdf.f107_at = lambda y, s="nominal": 140.0
    v2 = ensemble_lifetimes(513, 513, np.array([B0]), np.array([2030.0]), ["nominal"])
    v3 = ensemble_lifetimes(513, 390, np.array([B0]), np.array([2030.0]), ["nominal"])
    scdf.f107_at = saved
    out["checks"]["vectorised_constF140_natural_yr"] = round(float(v2[0]), 2)
    out["checks"]["ode_constF140_natural_yr"] = round(ode, 2)
    out["checks"]["vectorised_constF140_disposal_yr"] = round(float(v3[0]), 2)
    out["checks"]["ode_constF140_disposal_yr"] = round(lifetime_generic(513, 390, B0, scdf_rho_fn(140.0)), 2)

    # L8 scaling and cooling example
    out["L8"] = {"B_double_mean_yr": round(base.lifetime_circular(513e3, 2 * B0, 1.0), 2),
                 "B_double_ratio": round(base.lifetime_circular(513e3, 2 * B0, 1.0) / Lm, 3),
                 "density_minus10pct_mean_yr": round(base.lifetime_circular(513e3, B0, 0.9), 2),
                 "density_minus20pct_solmin_yr": round(base.lifetime_circular(513e3, B0, 0.8 * base.SOLMIN), 2),
                 "disposal_solmin_density_minus10pct_yr": round(base.lifetime_eccentric(513e3, 390e3, B0, 0.9 * base.SOLMIN), 2),
                 "disposal_solmin_density_minus20pct_yr": round(base.lifetime_eccentric(513e3, 390e3, B0, 0.8 * base.SOLMIN), 2)}
    # Problem 5: lognormal B, sigma 30 %, mean activity: fraction meeting 5 yr
    # L proportional to B -> P(L<=5) = P(B <= 5/4.95 * 77.9) with lnB ~ N(ln 77.9, 0.3)
    z = math.log(5.0 / Lm) / 0.30
    out["L8"]["P5_frac_meeting_5yr_mean_sigma30"] = round(0.5 * (1 + math.erf(z / math.sqrt(2))), 3)

    with open(HERE / "ch03_series.out.json", "w", encoding="utf-8") as fh:
        json.dump(series, fh)
    txt = json.dumps(out, indent=2)
    (HERE / "ch03_lifetime.out.json").write_text(txt, encoding="utf-8")
    (HERE / "ch03_lifetime.out.txt").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
