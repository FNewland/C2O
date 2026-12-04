#!/usr/bin/env python3
"""P2 Chapter 12 -- point-target simulation: range compression of a linear FM
chirp and azimuth compression of the synthetic-aperture phase history, with the
-3 dB widths compared with c/(2B) and L/2 (unweighted: factor 0.886).

Range: B = 100 MHz, tau = 27.2 us (WE12.1 values), fs = 1.2 B (complex).
Azimuth: straight-line flat geometry, v = 7616 m/s, R0 = 585.2 km,
lambda = 31.07 mm, L = 3.2 m, PRF 5520 Hz, rectangular synthetic aperture of
length lambda R0 / L (so the processed Doppler band is 2v/L, unweighted).
Run: python3 analysis/ch12_point_target.py -> stdout + ch12_point_target.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sar = json.loads((HERE / "ch12_sar.json").read_text(encoding="utf-8"))["results"]
C = 299_792_458.0
B = 100e6
TAU = sar["tau_selected_us"] * 1e-6
FS = 1.2 * B
V = sar["v_s_ms"]; R0 = sar["slant_range_km"] * 1e3; LAM = sar["lambda_m"]; L = 3.2
PRF = sar["PRF_selected_Hz"]

def width_3db(x, y):
    """-3 dB width of the main lobe of |y| (linear amplitude), by interpolation."""
    p = np.abs(y) ** 2; p = p / p.max(); k = int(np.argmax(p))
    i = k
    while p[i] > 0.5: i -= 1
    xl = np.interp(0.5, [p[i], p[i + 1]], [x[i], x[i + 1]])
    j = k
    while p[j] > 0.5: j += 1
    xr = np.interp(0.5, [p[j], p[j - 1]], [x[j], x[j - 1]])
    return xr - xl

def pslr_db(y):
    p = np.abs(y) ** 2; p = p / p.max(); k = int(np.argmax(p))
    i = k
    while i + 1 < len(p) and p[i + 1] < p[i]: i += 1
    return 10 * math.log10(p[i:].max())

UP = 16
# ---------------------------------------------------------------- range
n = int(round(TAU * FS))
t = (np.arange(n) - n / 2) / FS
K = B / TAU
chirp = np.exp(1j * math.pi * K * t ** 2)
sig = np.concatenate([np.zeros(200), chirp, np.zeros(200)])
mf = np.conj(chirp[::-1])
N = len(sig) + len(mf) - 1
out = np.fft.ifft(np.fft.fft(sig, N) * np.fft.fft(mf, N))
# upsample by zero-padding the spectrum
Ou = np.fft.fft(out); M = N * UP
Ou2 = np.zeros(M, complex); h = N // 2
Ou2[:h] = Ou[:h]; Ou2[-(N - h):] = Ou[h:]
outu = np.fft.ifft(Ou2)
tt = np.arange(M) / (FS * UP)
k = int(np.argmax(np.abs(outu)))
seg = slice(k - 40 * UP, k + 40 * UP)
w_t = width_3db(tt[seg], outu[seg])
res_r = w_t * C / 2
R = dict(range_tb=TAU * B, range_res_sim_m=res_r, range_res_theory_m=0.886 * C / (2 * B),
         range_res_ideal_m=C / (2 * B), range_pslr_dB=pslr_db(outu[k:k + 60 * UP]))

# ---------------------------------------------------------------- azimuth
Lsa = LAM * R0 / L
Ta = Lsa / V
na = int(round(Ta * PRF))
ta = (np.arange(na) - na / 2) / PRF
rng = np.sqrt(R0 ** 2 + (V * ta) ** 2)
hist = np.exp(-1j * 4 * math.pi * rng / LAM)
ref = np.conj(hist[::-1])
sa = np.concatenate([np.zeros(400), hist, np.zeros(400)])
Na = len(sa) + len(ref) - 1
oa = np.fft.ifft(np.fft.fft(sa, Na) * np.fft.fft(ref, Na))
Oa = np.fft.fft(oa); Ma = Na * UP
Oa2 = np.zeros(Ma, complex); ha = Na // 2
Oa2[:ha] = Oa[:ha]; Oa2[-(Na - ha):] = Oa[ha:]
oau = np.fft.ifft(Oa2)
xa = np.arange(Ma) / (PRF * UP) * V
ka = int(np.argmax(np.abs(oau)))
sega = slice(ka - 40 * UP, ka + 40 * UP)
res_a = width_3db(xa[sega], oau[sega])
R.update(az_aperture_m=Lsa, az_samples=na, az_res_sim_m=res_a, az_res_theory_m=0.886 * L / 2,
         az_res_ideal_m=L / 2, az_pslr_dB=pslr_db(oau[ka:ka + 60 * UP]))

prof_r = (20 * np.log10(np.abs(outu[seg]) / np.abs(outu).max())).tolist()
prof_a = (20 * np.log10(np.abs(oau[sega]) / np.abs(oau).max())).tolist()
outj = dict(results=R, range_profile=dict(x_m=((tt[seg] - tt[k]) * C / 2).tolist(), db=prof_r),
            az_profile=dict(x_m=(xa[sega] - xa[ka]).tolist(), db=prof_a))
(HERE / "ch12_point_target.json").write_text(json.dumps(outj), encoding="utf-8")
for kk, vv in R.items():
    print(f"{kk:24s} {vv:.6g}")
