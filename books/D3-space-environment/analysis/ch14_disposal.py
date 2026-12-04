#!/usr/bin/env python3
"""D3 Chapter 14: EOSAT-1 disposal orbit (513 x 390 km) residual lifetime and compliance.

Run:  python3 ch14_disposal.py     (after ch14_lifetime.py; writes ch14_disposal.out.json)

Method: orbit-averaged Gauss equations for a and e under tangential drag,
    da/dt = <2 a^2 v a_T / mu>,  de/dt = <2 (e + cos nu) a_T / v>,  a_T = -rho v^2 / (2B),
averaged over mean anomaly by 96-point quadrature in eccentric anomaly
(dM = (1 - e cos E) dE). Atmosphere non-rotating, density from the global-mean
NRLMSIS 2.1 table of ch14_lifetime.py (or CIRA-72 for the prop.yaml reproduction).
End: apogee altitude below 120 km.

Inputs: prop.yaml disposal perigee 390 km from 513 km, dV 34.3 m/s, residual lifetimes
1.5 yr (mean) / 4.2 yr (solar minimum) by the CIRA-72 method, NRLMSIS sustained-F10.7-70
cross-check 7.2 yr; B = 77.9 kg/m^2; R = 6378.137 km spherical, as prop.yaml.
Disposal epochs: end of the 2-year active phase (2028-08-20) and end of the 3-year design life
(2029-08-20, EOSAT1_SERIES_BASELINE).

Checks: e -> 0 limit against the circular integrator; prop.yaml CIRA-72 reproduction;
Hohmann-type delta-v for the perigee lowering recomputed.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

import numpy as np

import ch13_orbitlib as L
import ch14_lifetime as LT

OUT = L.HERE / "ch14_disposal.out.json"
R = 6378.137
MU = L.MU
UTC = timezone.utc
NE = 96
EE = (np.arange(NE) + 0.5) * 2 * math.pi / NE


def rates(a, e, B, rfn, f, vec=False):
    """Orbit-averaged da/dt (km/s) and de/dt (1/s)."""
    cE = np.cos(EE)
    r = a * (1 - e * cE)
    v = np.sqrt(MU * (2 / r - 1 / a))                     # km/s
    cnu = (cE - e) / (1 - e * cE)
    rho = rfn(r - R, f) if vec else np.array([rfn(float(ri - R), f) for ri in r])
    aT = -rho * (v * 1e3) ** 2 / (2 * B) / 1e3             # km/s^2
    w = (1 - e * cE) / NE
    dadt = np.sum(w * 2 * a ** 2 * v * aT / MU)
    dedt = np.sum(w * 2 * (e + cnu) * aT / v)
    return dadt, dedt


def decay_ecc(hp, ha, B, fseries, t0, rfn=None, max_years=200.0):
    vec = rfn is None
    rfn = rfn or LT.rho_msis_vec
    a = R + 0.5 * (hp + ha); e = (ha - hp) / (2 * a)
    t = 0.0
    hist = [(0.0, hp, ha)]
    while a * (1 + e) - R > 120.0 and t < max_years * L.YEAR_S:
        f = fseries(t0 + timedelta(seconds=t))
        da, de = rates(a, e, B, rfn, f, vec)
        dt = min(5 * 86400.0, max(300.0, 0.3 / abs(da)))
        # RK2 (midpoint) is adequate with this step control
        a2, e2 = a + 0.5 * dt * da, max(0.0, e + 0.5 * dt * de)
        da2, de2 = rates(a2, e2, B, rfn, f, vec)
        a += dt * da2; e = max(0.0, e + dt * de2); t += dt
        if t / L.YEAR_S - hist[-1][0] > 0.02:
            hist.append((t / L.YEAR_S, a * (1 - e) - R, a * (1 + e) - R))
    return t / L.YEAR_S, hist


def dv_perigee_lowering(h1, hp):
    r1, rp = R + h1, R + hp
    return 1e3 * (math.sqrt(MU / r1) - math.sqrt(MU * (2 / r1 - 2 / (r1 + rp))))


def main():
    B = LT.B_CFG
    out = {"dv_390_m_s": dv_perigee_lowering(513, 390), "dv_405_m_s": dv_perigee_lowering(513, 405),
           "dv_360_m_s": dv_perigee_lowering(513, 360)}
    cira = lambda h, f: LT.rho_cira(h)
    cira_min = lambda h, f: LT.rho_cira(h, 0.35)
    out["cira_mean_disposal_yr"] = decay_ecc(390, 513, B, LT.const(0), LT.EPOCH, rfn=cira)[0]
    out["cira_min_disposal_yr"] = decay_ecc(390, 513, B, LT.const(0), LT.EPOCH, rfn=cira_min)[0]
    # e -> 0 limit: circular from 513 km with the same density and R convention
    out["ecc_integrator_circular_513_cira_yr"] = decay_ecc(513, 513, B, LT.const(0), LT.EPOCH, rfn=cira)[0]
    out["msis_F70_disposal_yr"] = decay_ecc(390, 513, B, LT.const(70.0), LT.EPOCH)[0]
    out["msis_F140_disposal_yr"] = decay_ecc(390, 513, B, LT.const(140.0), LT.EPOCH)[0]
    hist = {}
    for lab, ep in (("2028-08", datetime(2028, 8, 20, tzinfo=UTC)),
                    ("2029-08", datetime(2029, 8, 20, tzinfo=UTC))):
        for flab, which, after in (("pred", "predicted_f10.7", "analogue"),
                                   ("low75", "low75_f10.7", "analogue"),
                                   ("weak26", "predicted_f10.7", "weak")):
            fs, _ = LT.build_forecast(which, after)
            life, hh = decay_ecc(390, 513, B, fs, ep)
            out[f"disp_{lab}_{flab}_yr"] = life
            if flab == "pred":
                hist[lab] = hh
            # no-burn natural decay from the same epoch (513 circular)
            out[f"nat_{lab}_{flab}_yr"] = decay_ecc(513, 513, B, fs, ep)[0]
    # sensitivity: apogee at the WGS-84 mean geodetic altitude 505.8 km instead of 513
    fsp, _ = LT.build_forecast()
    out["disp_2028-08_pred_ha505p8_yr"] = decay_ecc(390, 505.8, B, fsp, datetime(2028, 8, 20, tzinfo=UTC))[0]
    # perigee giving 5.0 yr at sustained F10.7 = 70 (bisection)
    lo, hi = 300.0, 450.0
    for _ in range(25):
        mid = 0.5 * (lo + hi)
        if decay_ecc(mid, 513, B, LT.const(70.0), LT.EPOCH)[0] > 5.0:
            hi = mid
        else:
            lo = mid
    out["hp_for_5yr_F70_km"] = 0.5 * (lo + hi)
    out["dv_for_5yr_F70_m_s"] = dv_perigee_lowering(513, out["hp_for_5yr_F70_km"])
    # weak-cycle perigee from 2028-08
    fsw, _ = LT.build_forecast("predicted_f10.7", "weak")
    ep = datetime(2028, 8, 20, tzinfo=UTC)
    lo, hi = 300.0, 450.0
    for _ in range(25):
        mid = 0.5 * (lo + hi)
        if decay_ecc(mid, 513, B, fsw, ep)[0] > 4.0:
            hi = mid
        else:
            lo = mid
    out["hp_for_4yr_weak26_2028_km"] = 0.5 * (lo + hi)
    out["dv_for_4yr_weak26_2028_m_s"] = dv_perigee_lowering(513, out["hp_for_4yr_weak26_2028_km"])
    out["histories_pred"] = hist
    L.write_json(out, OUT)
    for k, v in out.items():
        if k != "histories_pred":
            print(f"{k}: {v}")


if __name__ == "__main__":
    main()
