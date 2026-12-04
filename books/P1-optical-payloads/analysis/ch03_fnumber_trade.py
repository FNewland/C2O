#!/usr/bin/env python3
"""P1 Chapter 3 -- f-number trade for the EOSAT-1 imager (WE 3.4, Figure 3.3).

For N from 2.0 to 5.6 at fixed f = 84.5 mm: aperture D, signal and SNR at the
IOCCG-13 typical radiance (full resolution and 1 km), well fill at Ltyp,
diffraction MTF at the detector Nyquist frequency, system MTF across track,
sampling parameter Q and quarter-wave depth of focus.  The radiometric and MTF
models are those of analysis/00_baseline_check.py (H3, H4), repeated here so the
script stands alone; at N = 2.8 the script must reproduce H3 and H4 exactly
(independent check, asserted below).
Run: python3 books/P1-optical-payloads/analysis/ch03_fnumber_trade.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
payload = yaml.safe_load(open(CFG / "subsystems" / "payload.yaml", encoding="utf-8"))
orbit = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
base = json.load(open(HERE / "00_baseline_check.json", encoding="utf-8"))

P = float(payload["pixel_pitch_um"]) * 1e-6
F = float(payload["focal_length_mm"]) * 1e-3
BITS = int(payload["bits_per_pixel"])
TINT = 1 / float(payload["line_rate_hz"])          # X-07
GSD = float(orbit["altitude_km"]) * 1e3 * P / F
H_PL, C_L = 6.62607015e-34, 2.99792458e8
BANDS = [443, 560, 665, 865]
DL = {443: 20.0, 560: 35.0, 665: 30.0, 865: 40.0}   # X-06
TAU = {443: 0.65, 560: 0.72, 665: 0.72, 865: 0.70}  # X-05
QE = {443: 0.45, 560: 0.60, 665: 0.58, 865: 0.30}   # X-04
RN, FW, DARK = 25.0, 40000.0, 200.0                 # X-04
LTYP = {443: 70.2, 560: 33.9, 665: 16.0, 865: 4.5}  # IOCCG-13 Table 4.1
LMAX = {443: 664.0, 560: 643.0, 665: 536.0, 865: 333.0}
A01, JIT = 0.75, 0.10
NYQ = 1 / (2 * P)


def electrons(L, b, N, t=TINT):
    D = F / N
    E = L * DL[b] * 1e-3 * TAU[b] * (math.pi * D * D / 4) * (P / F) ** 2 / P ** 2
    return E * P * P * t * b * 1e-9 / (H_PL * C_L) * QE[b]


def snr(S, t=TINT):
    q = (FW / 2 ** BITS) / math.sqrt(12)
    return S / math.sqrt(S + DARK * t + RN ** 2 + q * q)


def mtf_diff(nu, lam, N):
    x = nu * lam * N
    return 0.0 if x >= 1 else 2 / math.pi * (math.acos(x) - x * math.sqrt(1 - x * x))


MTF_DET = math.sin(math.pi * 0.5) / (math.pi * 0.5)
MTF_JIT = math.exp(-2 * math.pi ** 2 * JIT ** 2 * 0.25)
n1k = (1000 / GSD) ** 2

Ns = [2.0, 2.4, 2.8, 3.2, 4.0, 4.8, 5.6]
grid = np.round(np.arange(2.0, 5.61, 0.05), 2)
table, curve = [], []
for Nn in list(grid):
    rec = dict(N=float(Nn), D_mm=F / Nn * 1e3)
    for b in BANDS:
        S = electrons(LTYP[b], b, Nn)
        s1 = snr(S)
        md = mtf_diff(NYQ, b * 1e-9, Nn)
        rec[b] = dict(S=S, snr=s1, snr_1km=s1 * math.sqrt(n1k), fill_ltyp=S / FW,
                      lmax_fill=electrons(LMAX[b], b, Nn) / FW, mtf_diff=md,
                      mtf_sys=md * A01 * MTF_DET * MTF_JIT, Q=b * 1e-9 * Nn / P,
                      dof_um=2 * b * 1e-9 * Nn ** 2 * 1e6)
    curve.append(rec)
    if any(abs(Nn - x) < 1e-9 for x in Ns):
        table.append(rec)

# Check against H3/H4 at N = 2.8
r28 = [c for c in curve if abs(c["N"] - 2.8) < 1e-9][0]
for b in BANDS:
    assert abs(r28[b]["snr"] - base["H3"]["bands"][str(b)]["snr_full"]) < 1e-6
    assert abs(r28[b]["mtf_sys"] - base["H4"]["bands"][str(b)]["mtf_system_across"]) < 1e-9

# N at which SNR(865, 1 km) falls to the IOCCG spec 600, and N where full-res SNR(865) = 30
def solve(fn, target, lo=2.0, hi=12.0):
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if fn(mid) > target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


N_spec865 = solve(lambda n: snr(electrons(LTYP[865], 865, n)) * math.sqrt(n1k), 600.0)
N_spec443 = solve(lambda n: snr(electrons(LTYP[443], 443, n)) * math.sqrt(n1k), 1000.0)
# N at which Ltyp(560) fills 50 % of the well
N_fill50 = solve(lambda n: electrons(LTYP[560], 560, n) / FW, 0.5, 1.0, 12.0)
snr865_at_spec = snr(electrons(LTYP[865], 865, N_spec865))
out = dict(table=table, curve=curve, snr865_full_at_N_spec=snr865_at_spec, ratio_to_28=snr865_at_spec / r28[865]["snr"], N_where_snr865_1km_eq_600=N_spec865,
           N_where_snr443_1km_eq_1000=N_spec443, N_where_ltyp560_fills_half_well=N_fill50)
with open(HERE / "ch03_fnumber_trade.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, default=float)

print("Check: N = 2.8 reproduces H3 SNR and H4 system MTF (asserted).")
print("| N | D (mm) | SNR 443 | SNR 865 | SNR 865 at 1 km | Ltyp(560) well fill | MTF_diff 443 | MTF_diff 865 | MTF_sys 865 | Q 865 | DOF 443 (+/- um) | Lmax(443) fill |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in table:
    print(f"| {r['N']:.1f} | {r['D_mm']:.1f} | {r[443]['snr']:.1f} | {r[865]['snr']:.1f} | {r[865]['snr_1km']:.0f} | "
          f"{r[560]['fill_ltyp']:.3f} | {r[443]['mtf_diff']:.3f} | {r[865]['mtf_diff']:.3f} | {r[865]['mtf_sys']:.3f} | "
          f"{r[865]['Q']:.2f} | {r[443]['dof_um']:.1f} | {r[443]['lmax_fill']:.2f} |")
print(f"N where SNR(865, 1 km) = 600: {N_spec865:.2f}; N where SNR(443, 1 km) = 1000: {N_spec443:.2f}; "
      f"N where Ltyp(560) fills 50 % of the well: {N_fill50:.2f}")
print(f"Full-resolution SNR(865) at N = {N_spec865:.2f}: {snr865_at_spec:.1f} ({snr865_at_spec / r28[865]['snr']:.2f} of the N = 2.8 value)")
