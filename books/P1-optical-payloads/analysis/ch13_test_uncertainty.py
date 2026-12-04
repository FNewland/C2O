#!/usr/bin/env python3
"""P1 Ch. 13 -- optical test uncertainty for the EOSAT-1 imager.

  U1  Diffraction MTF at the detector Nyquist frequency against defocus, from a
      direct numerical overlap integral of a circular pupil carrying a defocus
      phase W020 = dz / (8 N^2 lambda) waves.  Check: dz = 0 reproduces the closed
      form (H4); the quarter-wave depth of focus (+-2 lambda N^2) gives
      W020 = 0.25 waves.
  U2  Through-focus focus determination in thermal vacuum: Monte Carlo of a
      9-position sweep with additive MTF noise [ASSUMPTION], quadratic fit,
      standard deviation of the fitted best focus; compared with the
      requirement DoF / TUR (TUR = 4).
  U3  Collimator: focal length that images a 50 um target slit onto one
      5.5 um pixel; angular frequency of the UUT Nyquist; collimator MTF from
      diffraction (D = 100 mm) and a lambda/20 rms residual wavefront
      (modelled as defocus); MTF removal and the propagated uncertainty.
  U4  Pass/fail with guard band: measured MTF and its uncertainty against a
      requirement; the guard-banded acceptance limit.
  U5  Integrating-sphere stability needed for a 0.5 % linearity test (TUR 4).
  U6  Thermal-vacuum temperature levels for the imager from tools/testlevels
      (GEVS and ECSS routes) on the S2 predicted range, against the
      TriScape100-class AFT (S2 X1).
Writes ch13_test_uncertainty.json.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools/testlevels/src"))
sys.path.insert(0, str(REPO / "tools/c2o_core/src"))
import c2o_testlevels as tl                                    # noqa: E402

P_MM, F_MM, N = 5.5e-3, 84.5, 2.8
NYQ = 1 / (2 * P_MM)                                           # cycles/mm
RNG = np.random.default_rng(20261201)

# pupil grid (unit radius)
G = 1201
x = np.linspace(-1, 1, G)
X, Y = np.meshgrid(x, x)
R2 = X ** 2 + Y ** 2


def otf(s: float, w020: float, w_rms_defocus: float = 0.0) -> float:
    """|OTF| at normalised shift s = nu/nu_c (pupil shift 2s in unit-radius coords)."""
    w = w020 + w_rms_defocus * math.sqrt(12.0)
    a = (X + s) ** 2 + Y ** 2
    b = (X - s) ** 2 + Y ** 2
    m = (a <= 1) & (b <= 1)
    phase = 2 * np.pi * w * (a - b)
    num = np.abs(np.sum(np.exp(1j * phase[m])))
    return float(num / np.count_nonzero(R2 <= 1))


def closed(s: float) -> float:
    return (2 / math.pi) * (math.acos(s) - s * math.sqrt(1 - s * s))


out: dict = {"nyquist_cy_per_mm": round(NYQ, 2)}

# U1
u1 = {}
dz_grid = np.arange(-20.0, 20.01, 1.0)
for lam_nm in (443, 865):
    lam = lam_nm * 1e-6
    nu_c = 1 / (lam * N)
    s = NYQ / nu_c
    dof = 2 * lam * N ** 2 * 1e3                                # um
    vals = [otf(s / 1.0, dz * 1e-3 / (8 * N ** 2 * lam)) for dz in dz_grid]
    u1[str(lam_nm)] = {"s_nyq": round(s, 4), "closed_form_dz0": round(closed(s), 4),
                       "numerical_dz0": round(vals[20], 4), "dof_um": round(dof, 2),
                       "W020_at_dof_waves": round(dof * 1e-3 / (8 * N ** 2 * lam), 3),
                       "mtf_at_dof": round(otf(s, 0.25), 4),
                       "mtf_ratio_at_dof": round(otf(s, 0.25) / closed(s), 4),
                       "curve_dz_um": dz_grid.tolist(), "curve_mtf": [round(v, 5) for v in vals]}
out["U1"] = u1

# U2 through-focus Monte Carlo (443 nm, the tightest band)
DET, AB = 2 / math.pi, 0.75                                     # detector, A-01
SIG_M = 0.005                                                   # [ASSUMPTION] MTF noise per point
lam = 443e-6
s443 = NYQ * lam * N
pos = np.linspace(-12, 12, 9)
TRUE = 1.3                                                      # um, arbitrary true focus
def sysmtf(dz):
    return DET * AB * otf(s443, dz * 1e-3 / (8 * N ** 2 * lam))
clean = np.array([sysmtf(p - TRUE) for p in pos])
est = []
for _ in range(4000):
    y = clean + RNG.normal(0, SIG_M, pos.size)
    c2, c1, _c0 = np.polyfit(pos, y, 2)
    est.append(-c1 / (2 * c2))
est = np.array(est)
req = u1["443"]["dof_um"] / 4.0
out["U2"] = {"positions_um": pos.tolist(), "sigma_mtf": SIG_M, "true_focus_um": TRUE,
             "mean_estimate_um": round(float(est.mean()), 3), "bias_um": round(float(est.mean() - TRUE), 3),
             "sigma_estimate_um": round(float(est.std()), 3), "requirement_um": round(req, 2),
             "meets": bool(est.std() <= req), "peak_system_mtf": round(float(sysmtf(0.0)), 4),
             "detectable_shift_2sigma_two_measurements_um": round(float(2 * math.sqrt(2) * est.std()), 2),
             "system_mtf_drop_across_dof": round(float(sysmtf(0.0) - sysmtf(u1["443"]["dof_um"])), 4)}

# U3 collimator
SLIT = 50e-3
f_c = F_MM * SLIT / P_MM
nu_ang = NYQ * F_MM                                             # cycles/rad
D_C = 100.0                                                     # mm [ASSUMPTION]
u3 = {"f_collimator_mm_for_50um_slit": round(f_c, 1), "nu_angular_cy_per_rad": round(nu_ang, 1)}
for lam_nm in (443, 865):
    lam = lam_nm * 1e-6
    s_c = nu_ang * lam / D_C
    m_diff = closed(s_c)
    m_wfe = otf(s_c, 0.0, w_rms_defocus=1 / 20)
    u3[str(lam_nm)] = {"s_collimator": round(s_c, 4), "mtf_diffraction": round(m_diff, 4),
                       "mtf_with_lambda20_rms": round(m_wfe, 4)}
out["U3"] = u3

# U4 pass/fail: measured at 443 nm across-track
M_MEAS, SIG_REL_MEAS = 0.373, 0.02                              # example measurement and 1-sigma rel. [ASSUMPTION]
M_COLL, SIG_REL_COLL = u3["443"]["mtf_with_lambda20_rms"], 0.01  # collimator MTF, 1 % rel. [ASSUMPTION]
m_uut = M_MEAS / M_COLL
sig_rel = math.sqrt(SIG_REL_MEAS ** 2 + SIG_REL_COLL ** 2)
_m7 = json.load(open(HERE / "ch07_mtf_budget.json"))["M1"]["nyquist"]
PLR08 = 0.2                                                     # Ch. 1 PLR-08, incl. smear and jitter
REQ = PLR08 / (_m7["smear"] * _m7["jitter"])                     # static-bench equivalent (Ch. 7 terms)
k = 2.0
out["U4"] = {"PLR08": PLR08, "smear_mtf": round(_m7["smear"], 4), "jitter_mtf": round(_m7["jitter"], 4),
             "measured": M_MEAS, "collimator_mtf": M_COLL, "uut_mtf": round(m_uut, 4),
             "rel_sigma": round(sig_rel, 4), "abs_sigma": round(m_uut * sig_rel, 4),
             "requirement": round(REQ, 4), "guard_band_k": k,
             "acceptance_limit": round(REQ * (1 + k * sig_rel), 4),
             "pass": bool(m_uut >= REQ * (1 + k * sig_rel)),
             "false_accept_at_limit_pct": round(50 * math.erfc(k / math.sqrt(2)), 2)}

# U5 sphere stability
out["U5"] = {"linearity_tolerance_pct": 0.5, "TUR": 4, "sphere_stability_pct": 0.5 / 4}

# U6 TVAC levels
pred = tl.TempRange.from_c(10.9, 37.9)
aft_lim = tl.TempRange.from_c(-10.0, 50.0)
gev = tl.gevs_ranges(predicted=pred, aft_from="predicted")
ecs = tl.ecss_ranges(pred, basis="predicted")
u6 = {"predicted_C": [10.9, 37.9], "AFT_rating_C": [-10.0, 50.0],
      "gevs": {k2: [round(v.c[0], 1), round(v.c[1], 1)] for k2, v in gev.ranges.items()},
      "ecss": {k2: [round(v.c[0], 1), round(v.c[1], 1)] for k2, v in ecs.ranges.items()}}
pf = gev.ranges["protoflight"]
u6["gevs_protoflight_within_rating"] = bool(aft_lim.contains(pf))
_dz = json.load(open(HERE / "ch12_defocus.json"))
_t0 = _dz["D3_focus_set_C"]
for _m, _k in (("Invar 36", "invar"), ("titanium Ti-6Al-4V", "ti"), ("aluminium 6061", "al")):
    _r = _dz["D2"][_m]["defocus_um_per_K"]
    u6[f"defocus_at_pf_extremes_{_k}_um"] = [round(_r * (t - _t0), 2) for t in pf.c]
out["U6"] = u6

with open(HERE / "ch13_test_uncertainty.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k2: v for k2, v in out.items() if k2 != "U1"}, indent=1))
print({k2: {kk: vv for kk, vv in v.items() if not kk.startswith("curve")} for k2, v in out["U1"].items()})
