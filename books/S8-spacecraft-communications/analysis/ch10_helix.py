"""S8 Ch 10: axial-mode helix and pyramidal horn sizing.

Helix: classical axial-mode relations (circumference C ~ lambda, pitch angle
12-14 deg): D = 15 (C/lam)^2 N S/lam, HPBW = 52 deg / ((C/lam) sqrt(N S/lam)),
R_in ~ 140 (C/lam) ohm.  Second route: directivity from the beamwidth,
D ~ 41253/HPBW^2 (ideal pencil-beam bound).  Benchmark: CASTRO23 deployable UHF
helix, about 7 dBi measured with about 60 deg beamwidth.
Horn: optimum pyramidal horn gain G = 0.51 (4 pi A B / lam^2).
"""
import json
from pathlib import Path
import numpy as np
C = 299792458.0


def helix(f, N, alpha_deg=12.5, c_over_lam=1.0):
    lam = C / f
    S = c_over_lam * lam * np.tan(np.radians(alpha_deg))
    D = 15 * c_over_lam ** 2 * N * S / lam
    hpbw = 52.0 / (c_over_lam * np.sqrt(N * S / lam))
    return dict(lambda_mm=lam * 1e3, diameter_mm=c_over_lam * lam / np.pi * 1e3, pitch_mm=S * 1e3,
                axial_length_mm=N * S * 1e3, D_dBi=10 * np.log10(D), hpbw_deg=hpbw,
                D_from_hpbw_dBi=10 * np.log10(41253 / hpbw ** 2), R_in_ohm=140 * c_over_lam)


def horn(f, G_dBi, aspect=1.3):
    lam = C / f; G = 10 ** (G_dBi / 10)
    AB = G * lam ** 2 / (0.51 * 4 * np.pi)
    B = np.sqrt(AB / aspect); A = aspect * B
    return dict(A_mm=A * 1e3, B_mm=B * 1e3, R1_mm=A ** 2 / (3 * lam) * 1e3, R2_mm=B ** 2 / (2 * lam) * 1e3)


out = {}
out['helix_S_3turn'] = helix(2200e6, 3)
out['helix_S_N_for_10dBi'] = None
for N in np.arange(2, 20.01, 0.01):
    if helix(2200e6, N)['D_dBi'] >= 10.0:
        out['helix_S_N_for_10dBi'] = float(N); break
out['helix_S_N_for_7dBi_formula'] = float(10 ** 0.7 / (15 * np.tan(np.radians(12.5))))
out['helix_S_10turn'] = helix(2200e6, 10)
out['helix_UHF_3turn'] = helix(437.5e6, 3)
out['castro23_gain_from_60deg_dBi'] = 10 * np.log10(41253 / 60 ** 2)
out['castro23_shortfall_dB'] = out['castro23_gain_from_60deg_dBi'] - 7.0
out['horn_X_15dBi'] = horn(8.2e9, 15.0)
out['horn_Ka_20dBi'] = horn(26.0e9, 20.0)
out['horn_S_10dBi'] = horn(2.2e9, 10.0)
Path(__file__).with_name('ch10_helix.json').write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
