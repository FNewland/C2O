#!/usr/bin/env python3
"""P1 Ch. 14 -- on-orbit SNR from uniform ocean patches (Worked example 14.2).

A synthetic EOSAT-1 ocean scene at the IOCCG typical radiance (signal from H3,
scaled to the commanded 2.0 ms default integration time) carries a smooth
gradient and a small, spatially correlated texture [ASSUMPTIONS], shot and read
noise [X-04] and 12-bit quantisation.  Three estimators of the noise:

  E1  standard deviation in 16 x 16 windows (scene variance biases it);
  E2  adjacent-pixel difference across track, std / sqrt(2) (removes gradients
      and texture that is smooth over one pixel);
  E3  E2 after subtracting a 3 x 3 local mean (residual check).
The median over windows is reported against the true noise-only SNR from the
linear camera model (second route).  Aggregation check: SNR of 9 x 9 block
means against sqrt(81) x the single-pixel SNR.
Writes ch14_onorbit_snr.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RNG = np.random.default_rng(2026)
H3 = json.load(open(HERE / "00_baseline_check.json"))

S_NOM = {"443": 11374.0, "560": 17946.0, "665": 8334.0, "865": 2044.0}   # e-, 4.098 ms (H3)
T_NOM, T_CMD = 1 / 244.0, 2.0e-3
READ, E_DN, DARK = 25.0, 40000 / 4096, 200.0
OFFSET_DN = 100.0                                   # [ASSUMPTION]
NPIX = 256
TEX_REL, TEX_LEN, GRAD = 0.005, 6.0, 0.02           # [ASSUMPTION] texture 0.5 % rms, 6 px, 2 % gradient


def smooth_field(n, length):
    k = np.fft.fftfreq(n)
    kx, ky = np.meshgrid(k, k)
    filt = np.exp(-0.5 * (kx ** 2 + ky ** 2) * (2 * np.pi * length) ** 2)
    f = np.real(np.fft.ifft2(np.fft.fft2(RNG.normal(size=(n, n))) * filt))
    return f / f.std()


out = {"t_cmd_ms": 2.0, "texture_rel": TEX_REL, "texture_len_px": TEX_LEN, "gradient": GRAD}
for b, s_nom in S_NOM.items():
    s = s_nom * T_CMD / T_NOM
    dark = DARK * T_CMD
    q = E_DN / math.sqrt(12)
    snr_true = s / math.sqrt(s + dark + READ ** 2 + q ** 2)
    x = np.linspace(-0.5, 0.5, NPIX)
    scene = s * (1 + GRAD * x[None, :] + TEX_REL * smooth_field(NPIX, TEX_LEN))
    e = RNG.poisson(np.clip(scene + dark, 0, None)).astype(float) + RNG.normal(0, READ, scene.shape)
    dn = np.clip(np.floor(OFFSET_DN + e / E_DN + 0.5), 0, 4095)
    sig_dn = dn - OFFSET_DN - dark / E_DN
    e1, e2, e3 = [], [], []
    for i in range(0, NPIX, 16):
        for j in range(0, NPIX, 16):
            w = sig_dn[i:i + 16, j:j + 16]
            m = w.mean()
            e1.append(m / w.std(ddof=1))
            d = np.diff(w, axis=1)
            e2.append(m / (d.std(ddof=1) / math.sqrt(2)))
            lm = (w[:-2, :-2] + w[1:-1, :-2] + w[2:, :-2] + w[:-2, 1:-1] + w[1:-1, 1:-1] + w[2:, 1:-1]
                  + w[:-2, 2:] + w[1:-1, 2:] + w[2:, 2:]) / 9
            r = w[1:-1, 1:-1] - lm
            e3.append(m / (r.std(ddof=1) / math.sqrt(8 / 9)))
    agg = sig_dn[:252, :252].reshape(28, 9, 28, 9).mean(axis=(1, 3))
    d_agg = np.diff(agg, axis=1)
    snr_agg = agg.mean() / (d_agg.std(ddof=1) / math.sqrt(2))
    out[b] = {"signal_e": round(s, 1), "snr_true_model": round(snr_true, 1),
              "snr_H3_2ms": round(H3["H3"]["bands"][b]["snr_full_default_2ms"], 1),
              "E1_window_std": round(float(np.median(e1)), 1),
              "E2_adjacent_difference": round(float(np.median(e2)), 1),
              "E3_local_mean_residual": round(float(np.median(e3)), 1),
              "E1_bias_pct": round(100 * (np.median(e1) / snr_true - 1), 1),
              "E2_bias_pct": round(100 * (np.median(e2) / snr_true - 1), 1),
              "texture_alone_snr": round(1 / TEX_REL, 1),
              "agg9x9_measured": round(float(snr_agg), 1),
              "agg9x9_sqrt_law": round(9 * snr_true, 1),
              "agg_ratio": round(float(snr_agg / (9 * snr_true)), 3),
              "rel_uncertainty_one_window_E2": round(math.sqrt(1 / (2 * (16 * 15 - 1))), 4)}
# limiting case: no texture, no gradient (443 nm)
s0 = S_NOM["443"] * T_CMD / T_NOM
e0 = RNG.poisson(np.full((NPIX, NPIX), s0 + DARK * T_CMD)).astype(float) + RNG.normal(0, READ, (NPIX, NPIX))
d0 = np.floor(OFFSET_DN + e0 / E_DN + 0.5) - OFFSET_DN - DARK * T_CMD / E_DN
a1, a2 = [], []
for i in range(0, NPIX, 16):
    for j in range(0, NPIX, 16):
        w = d0[i:i + 16, j:j + 16]
        a1.append(w.mean() / w.std(ddof=1)); a2.append(w.mean() / (np.diff(w, axis=1).std(ddof=1) / math.sqrt(2)))
out["limiting_case_443_no_scene"] = {"E1": round(float(np.median(a1)), 1), "E2": round(float(np.median(a2)), 1)}
with open(HERE / "ch14_onorbit_snr.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
