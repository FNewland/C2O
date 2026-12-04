#!/usr/bin/env python3
"""P1 Ch. 13 -- photon-transfer (EMVA 1288) test plan for the EOSAT-1 detector.

EMVA 1288 Release 4.0 Linear [EMVA1288-L] asks for at least 50 about equally
spaced radiant exposures from dark to saturation, two images per step (and two
dark images per exposure time), temporal variance from the difference of the
two images, the gain regression over 0-70 % of saturation and the linearity
regression over 5-95 %.

  P1  Plan: images, data volume per band and test time for a linear array read
      as blocks of lines [ASSUMPTIONS stated below].
  P2  Precision: relative standard deviation of one variance estimate from M
      pixels (sqrt(2/(M-1))), and the gain K from the 0-70 % regression by
      Monte Carlo on the X-04 detector model (Poisson shot, Gaussian read noise,
      12-bit quantisation at 9.77 e-/DN).  Check: the recovered K equals the
      true K within the Monte Carlo scatter; analytic variance precision vs
      the scatter of simulated variances.
Writes ch13_ptc_plan.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RNG = np.random.default_rng(1288)

FULL_WELL, READ, BITS = 40000.0, 25.0, 12            # X-04, payload.yaml
E_PER_DN = FULL_WELL / 2 ** BITS                      # 9.77 e-/DN
K_TRUE = 1 / E_PER_DN                                 # DN/e-
OFFSET_DN = 100.0                                     # [ASSUMPTION] dark offset
N_STEPS, IMG_PER_STEP, DARK_PER_STEP = 50, 2, 2       # EMVA 1288 sec. 6.5 (dark pair per exposure time)
LINES_PER_IMAGE, PX, BANDS = 64, 8192, 4              # [ASSUMPTION] block of lines per "image"
SETTLE_S = 30.0                                       # [ASSUMPTION] sphere change and settle per step

M = LINES_PER_IMAGE * PX
images = N_STEPS * (IMG_PER_STEP + DARK_PER_STEP)
bytes_img = LINES_PER_IMAGE * PX * BANDS * BITS / 8
p1 = {"steps": N_STEPS, "images_total": images, "pixels_per_image_per_band": M,
      "MB_per_image_all_bands": round(bytes_img / 1e6, 2),
      "data_total_MB": round(images * bytes_img / 1e6, 1),
      "test_time_min": round(N_STEPS * SETTLE_S / 60, 1),
      "e_per_DN": round(E_PER_DN, 3), "K_DN_per_e": round(K_TRUE, 5)}

rel_var = math.sqrt(2 / (M - 1))
# Monte Carlo on a sub-sample of pixels (statistics scale with M)
MS = 8192
mu_e = np.linspace(0, FULL_WELL * 0.98, N_STEPS)
def frame(mu):
    e = RNG.poisson(mu, MS).astype(float) + RNG.normal(0, READ, MS)
    dn = np.clip(np.floor(OFFSET_DN + K_TRUE * e + 0.5), 0, 2 ** BITS - 1)
    return dn
k_est = []
var_rel_scatter = []
for trial in range(500):
    d1, d2 = frame(0), frame(0)
    dark_mean = 0.5 * (d1.mean() + d2.mean())
    dark_var = 0.5 * np.mean((d1 - d2) ** 2) - 0.5 * (d1.mean() - d2.mean()) ** 2
    means, vars_ = [], []
    for mu in mu_e:
        a, b = frame(mu), frame(mu)
        means.append(0.5 * (a.mean() + b.mean()) - dark_mean)
        vars_.append(0.5 * np.mean((a - b) ** 2) - 0.5 * (a.mean() - b.mean()) ** 2 - dark_var)
    means, vars_ = np.array(means), np.array(vars_)
    sat = means.max()
    fit = means <= 0.7 * sat
    k_est.append(np.polyfit(means[fit], vars_[fit], 1)[0])
    var_rel_scatter.append(vars_[25] )
k_est = np.array(k_est)
vs = np.array(var_rel_scatter)
p2 = {"rel_sigma_one_variance_full_block": round(rel_var, 5),
      "rel_sigma_one_variance_8192px_analytic": round(math.sqrt(2 / (MS - 1)), 5),
      "rel_sigma_one_variance_8192px_mc": round(float(vs.std() / vs.mean()), 5),
      "K_true": round(K_TRUE, 6), "K_mc_mean": round(float(k_est.mean()), 6),
      "K_mc_rel_sigma_8192px": round(float(k_est.std() / k_est.mean()), 5),
      "K_rel_sigma_full_block_scaled": round(float(k_est.std() / k_est.mean()) * math.sqrt(MS / M), 6),
      "K_bias_pct": round(float((k_est.mean() / K_TRUE - 1) * 100), 3)}
out = {"P1": p1, "P2": p2}
with open(HERE / "ch13_ptc_plan.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
