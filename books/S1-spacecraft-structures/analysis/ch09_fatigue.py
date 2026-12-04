#!/usr/bin/env python3
"""S1 Ch. 9 -- WE 9.3: random-vibration fatigue of a wing hinge-bracket bolt.

Hinge-line load from the WE 9.2 panel model (free FR-4 plate on the 12-point hold-down grid,
Ritz modal superposition): the summed reactions of the hinge-side row of four points, shared by
the four M2.5 bracket bolts of Chapter 7. Bolt load factor and S-N curve are ASSUMPTIONS stated
below. Damage by Steinberg's three-band method and by the Rayleigh closed form (independent
check). Writes analysis/out/ch09_fatigue.json.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.special import gamma

from ch09_psd import G0, envelope, mpe, save
from ch09_random_response import RitzPanel, grid_points

PA, PB, NU = 0.209, 0.342, 0.13
D = 20e9 * 1.6e-3**3 / (12 * (1 - NU**2))
RHO_H = 0.535 / (PA * PB)
KS = 1.0e8            # effectively rigid hold-down points (WE 9.2)
Q = 10.0
N_PANELS = 2          # [ASSUMPTION] both stowed panels load the root hinge brackets equally (conservative)
N_BOLTS = 4           # two hinge brackets, two M2.5 A286 bolts each (Chapter 7, EXTENSION S1-X7-02)
PHI = 0.2             # [ASSUMPTION] bolt load factor (share of external load seen by the bolt), Ch. 7
AS_M25 = 3.39e-6      # M2.5 coarse tensile stress area, m^2 (ISO 898-1: 3.39 mm^2)
# [ASSUMPTION] S-N curve of the bolt thread, alternating stress: N = N_REF * (S_REF / S)^B
S_REF, N_REF, B = 100e6, 1.0e6, 5.0
C_SN = N_REF * S_REF**B
SCATTER = 4.0         # [ASSUMPTION] fatigue life (scatter) factor applied to the exposure


def hinge_psd(fq, spec):
    rp = RitzPanel(PA, PB, D, NU, RHO_H, N=14)
    pts = grid_points(PA, PB, 3, 4, 0.010)
    wn, V, Ph, K = rp.modes(pts, KS)
    wn, V = wn[:60], V[:, :60]
    gam = V.T @ rp.M @ rp.e0
    z = 1 / (2 * Q)
    om = 2 * np.pi * fq
    Hq = -gam[None, :] / (wn[None, :]**2 - om[:, None]**2 + 2j * z * wn[None, :] * om[:, None])
    hinge = [i for i, p in enumerate(pts) if p[0] < PA / 3]
    F_hinge = N_PANELS * KS * (Hq @ (Ph[hinge] @ V).T).sum(axis=1)
    sig = PHI * F_hinge / (N_BOLTS * AS_M25)
    return np.abs(sig)**2 * spec(fq) * G0**2, np.abs(F_hinge)**2 * spec(fq) * G0**2


def damage(psd, fq, T):
    m0 = np.trapezoid(psd, fq)
    m2 = np.trapezoid(psd * fq**2, fq)
    s = math.sqrt(m0)
    nu0 = math.sqrt(m2 / m0)
    n = nu0 * T
    d_st = sum(fr * n / (C_SN / (k * s)**B) for k, fr in ((1, 0.683), (2, 0.271), (3, 0.0433)))
    d_ray = n / C_SN * (math.sqrt(2) * s)**B * gamma(1 + B / 2)
    return {"sigma_rms_MPa": s / 1e6, "nu0_Hz": nu0, "cycles": n, "D_steinberg": d_st, "D_rayleigh": d_ray}


def main():
    fq = np.geomspace(20, 2000, 6001)
    exposures = [("protoflight test, envelope 8.19 g rms", envelope, 60.0),
                 ("integrated dispenser acceptance, MPE", mpe, 60.0),     # [ASSUMPTION] 60 s
                 ("flight, MPE", mpe, 120.0)]                             # [ASSUMPTION] 120 s
    rows, tot_st, tot_ray = [], 0.0, 0.0
    for name, spec, T in exposures:
        ps, pf = hinge_psd(fq, spec)
        d = damage(ps, fq, T)
        d.update({"case": name, "T_s": T, "F_hinge_rms_N": math.sqrt(np.trapezoid(pf, fq))})
        rows.append(d)
        tot_st += d["D_steinberg"]
        tot_ray += d["D_rayleigh"]
    # allowable rms bolt stress for the envelope case so that SCATTER x total damage = 1
    env = rows[0]
    ratio_tot = tot_ray / env["D_rayleigh"]   # total damage per unit envelope damage
    n_env = env["cycles"]
    s_allow = (C_SN / (SCATTER * ratio_tot * n_env * math.sqrt(2)**B * gamma(1 + B / 2)))**(1 / B)
    # gapped-joint case: bolt sees the full load (PHI = 1)
    res = {"assumptions": {"n_panels": N_PANELS, "n_bolts": N_BOLTS,
                           "phi": PHI, "As_m2": AS_M25, "S_ref_Pa": S_REF, "N_ref": N_REF, "b": B,
                           "scatter": SCATTER},
           "rows": rows, "D_total_steinberg": tot_st, "D_total_rayleigh": tot_ray,
           "D_total_x_scatter": SCATTER * tot_ray,
           "sigma_allow_rms_envelope_MPa": s_allow / 1e6,
           "factor_allow_over_actual": s_allow / 1e6 / env["sigma_rms_MPa"],
           "gapped_sigma_rms_envelope_MPa": env["sigma_rms_MPa"] / PHI,
           "gapped_factor": s_allow / 1e6 / (env["sigma_rms_MPa"] / PHI)}
    save("ch09_fatigue", res)
    return res


if __name__ == "__main__":
    r = main()
    for x in r["rows"]:
        print(f"{x['case']}: F_hinge {x['F_hinge_rms_N']:.2f} N rms, sigma {x['sigma_rms_MPa']:.4f} MPa rms, nu0 {x['nu0_Hz']:.0f}, n {x['cycles']:.0f}, D_st {x['D_steinberg']:.3e}, D_ray {x['D_rayleigh']:.3e}")
    print("total", r["D_total_steinberg"], r["D_total_rayleigh"], "x4", r["D_total_x_scatter"])
    print("allow", r["sigma_allow_rms_envelope_MPa"], "factor", r["factor_allow_over_actual"], "gapped", r["gapped_sigma_rms_envelope_MPa"], r["gapped_factor"])
