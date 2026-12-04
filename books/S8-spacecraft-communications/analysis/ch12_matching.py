"""S8 Ch 12: matching the square EOSAT-1 patch (Chapter 10) to 50 ohm.

Load: the transmission-line model of ch10_patch_design.py, fed at the radiating
edge (inset 0), over 2100-2350 MHz.  Three matches, each designed at the
edge-fed resonance:
  (a) quarter-wave microstrip transformer, Z_T = sqrt(50 R_edge);
  (b) lumped L-section (series L, shunt C) for the edge impedance;
  (c) probe inset to the 50 ohm point (the Chapter 10 design).
Return loss against frequency, and the -10 dB and VSWR 2 bandwidths.
Second method for (a): the transformer input recomputed with ABCD matrices.
Microstrip widths synthesised with the Hammerstad formulas and checked by analysis.
"""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import ch10_patch_design as pd

C = 299792458.0; Z0 = 50.0
ER, H = pd.ER, pd.H


def ms_z0(W, h=H, er=ER):
    u = W / h
    ee = (er + 1) / 2 + (er - 1) / 2 * (1 + 12 / u) ** -0.5
    if u <= 1:
        z = 60 / np.sqrt(ee) * np.log(8 / u + u / 4)
    else:
        z = 120 * np.pi / (np.sqrt(ee) * (u + 1.393 + 0.667 * np.log(u + 1.444)))
    return z, ee


def ms_width(z, h=H, er=ER):
    return brentq(lambda W: ms_z0(W, h, er)[0] - z, 0.01e-3, 30e-3)


def rl_db(z):
    g = abs((z - Z0) / (z + Z0)); return -20 * np.log10(g), (1 + g) / (1 - g)


def bw(fs, rl, lim):
    ok = fs[rl >= lim]
    return (ok.max() - ok.min()) / 1e6 if len(ok) else 0.0


d = json.loads(Path(__file__).with_name('ch10_patch_design.json').read_text())
a_cf = d['square_side_mm'] * 1e-3                 # closed-form square side
out = {}
# the closed-form patch fed at its own 50 ohm inset, evaluated at 2200 MHz
f_cf, _ = pd.find_res(a_cf, a_cf)
y_cf = brentq(lambda s: pd.tl_input(a_cf, a_cf, f_cf, s).real - Z0, 1e-5, a_cf / 2 * 0.95)
z22 = pd.tl_input(a_cf, a_cf, 2200e6, y_cf); g22 = abs((z22 - Z0) / (z22 + Z0))
out['closed_form_side_mm'] = a_cf * 1e3; out['closed_form_tl_res_MHz'] = f_cf / 1e6
out['closed_form_rl_at_2200_dB'] = -20 * np.log10(g22); out['closed_form_mismatch_at_2200_dB'] = -10 * np.log10(1 - g22 ** 2)
# retune: side for a transmission-line-model resonance at 2200 MHz
a = brentq(lambda s: pd.find_res(s, s, lo=2.0e9, hi=2.45e9)[0] - 2200e6, 0.0355, 0.0375)
f0, Redge = pd.find_res(a, a, lo=2.0e9, hi=2.45e9)
out.update(retuned_side_mm=a * 1e3, retune_mm=(a - a_cf) * 1e3, f_res_MHz=f0 / 1e6, R_edge_ohm=Redge)
zt = np.sqrt(Z0 * Redge)
Wt = ms_width(zt); _, eet = ms_z0(Wt)
lq = C / f0 / np.sqrt(eet) / 4
W50 = ms_width(50.0); _, ee50 = ms_z0(W50)
out.update(ZT_ohm=zt, WT_mm=Wt * 1e3, eeff_T=eet, quarter_len_mm=lq * 1e3, W50_mm=W50 * 1e3, eeff_50=ee50)
out['WT_check_ohm'] = ms_z0(Wt)[0]
zl0 = pd.tl_input(a, a, f0, 0.0)
Rl, Xl = zl0.real, zl0.imag
Q = np.sqrt(Rl / Z0 - 1)                 # load R > 50: shunt element at the load, series at 50 ohm side
# shunt susceptance at load to bring Re(Y) to 1/Z0 ... use standard formulas for R_L > Z0
B = (Xl + np.sqrt(Rl / Z0) * np.sqrt(Rl ** 2 + Xl ** 2 - Z0 * Rl)) / (Rl ** 2 + Xl ** 2)
X = 1 / B + Xl * Z0 / Rl - Z0 / (B * Rl)
w0 = 2 * np.pi * f0
out.update(L_section_B_S=B, L_section_X_ohm=X, shunt_C_pF=B / w0 * 1e12 if B > 0 else None,
           series_L_nH=X / w0 * 1e9 if X > 0 else None, L_section_Q=Q)
fs = np.linspace(2080e6, 2320e6, 1201)
res = {}
rlA, rlA2, rlB, rlC, rlN = [], [], [], [], []
y50 = brentq(lambda s: pd.tl_input(a, a, f0, s).real - Z0, 1e-5, a / 2 * 0.95)
for f in fs:
    zl = pd.tl_input(a, a, f, 0.0)
    rlN.append(rl_db(zl)[0])
    # (a) quarter-wave line, lossless, eeff fixed
    bl = 2 * np.pi * f * np.sqrt(eet) / C * lq
    zin = zt * (zl + 1j * zt * np.tan(bl)) / (zt + 1j * zl * np.tan(bl))
    rlA.append(rl_db(zin)[0])
    M = np.array([[np.cos(bl), 1j * zt * np.sin(bl)], [1j * np.sin(bl) / zt, np.cos(bl)]])
    zin2 = (M[0, 0] * zl + M[0, 1]) / (M[1, 0] * zl + M[1, 1]); rlA2.append(rl_db(zin2)[0])
    # (b) L-section: shunt B at the load, series X towards the source (lumped, frequency-scaled)
    w = 2 * np.pi * f
    Bf = B * w / w0                       # capacitor
    Xf = X * w / w0 if X > 0 else X * w0 / w
    zb = 1 / (1 / zl + 1j * Bf) + 1j * Xf
    rlB.append(rl_db(zb)[0])
    # (c) probe inset
    rlC.append(rl_db(pd.tl_input(a, a, f, y50))[0])
rlA, rlA2, rlB, rlC, rlN = map(np.array, (rlA, rlA2, rlB, rlC, rlN))
out['abcd_vs_formula_max_diff_dB'] = float(np.abs(rlA - rlA2).max())
for name, r in (('quarter_wave', rlA), ('L_section', rlB), ('probe_inset', rlC), ('unmatched_edge', rlN)):
    res[name] = dict(bw_rl10_MHz=bw(fs, r, 10.0), bw_vswr2_MHz=bw(fs, r, 9.542), rl_at_f0_dB=float(np.interp(f0, fs, r)),
                     rl_at_2200_dB=float(np.interp(2200e6, fs, r)))
out['matches'] = res
out['probe_inset_mm'] = y50 * 1e3
np.savez(Path(__file__).with_name('ch12_matching.npz'), f=fs, rlA=rlA, rlB=rlB, rlC=rlC, rlN=rlN)
Path(__file__).with_name('ch12_matching.json').write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
