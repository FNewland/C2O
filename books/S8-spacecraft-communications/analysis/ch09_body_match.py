"""S8 Ch 9: mismatch of the body-mounted UHF dipole and an L-section match.

Uses the MoM impedances of ch09_body_dipole.json (body, wings stowed, 15 mm
standoff, 0.03 m grid).  Designs a lossless low-pass L-section (series L at the
antenna, shunt C at the 50 ohm side) that matches Z_A(437.5 MHz) to 50 ohm, then
evaluates VSWR across 435-438 MHz with Z_A interpolated from the sweep.
Second route: the matched input impedance is recomputed by ABCD matrices.
"""
import json
from pathlib import Path
import numpy as np

H = Path(__file__).parent
d = json.loads((H / 'ch09_body_dipole.json').read_text())
F0 = 437.5e6; Z0 = 50.0
sweep = d['body_sweep']
fs = np.array([float(k) for k in sweep]) * 1e6
zs = np.array([complex(*v) for v in sweep.values()])


def za(f):
    return np.interp(f, fs, zs.real) + 1j * np.interp(f, fs, zs.imag)


def gamma(z, z0=Z0):
    return (z - z0) / (z + z0)


def ml(g):
    return -10 * np.log10(1 - abs(g)**2)


out = {}
for name, c in d['cases'].items():
    z = complex(*c['Zin']); g = gamma(z)
    out[f'{name}_vswr'] = (1 + abs(g)) / (1 - abs(g))
    out[f'{name}_mismatch_dB'] = ml(g)
zA = za(F0)
out['ZA_437p5'] = [zA.real, zA.imag]
R, X = zA.real, zA.imag
Q = np.sqrt(Z0 / R - 1)
Xs = Q * R - X                  # series reactance needed (inductive if > 0)
Bp = Q / Z0                     # shunt susceptance at the 50 ohm side (capacitive)
w0 = 2 * np.pi * F0
Ls = Xs / w0; Cp = Bp / w0
out['L_section_Q'] = Q
out['series_X_ohm'] = Xs; out['series_L_nH'] = Ls * 1e9
out['shunt_B_S'] = Bp; out['shunt_C_pF'] = Cp * 1e12


def zin_matched(f):
    w = 2 * np.pi * f
    z1 = za(f) + 1j * w * Ls                  # series L
    y = 1 / z1 + 1j * w * Cp                  # shunt C
    return 1 / y


def zin_abcd(f):
    w = 2 * np.pi * f
    S = np.array([[1, 1j * w * Ls], [0, 1]]); P = np.array([[1, 0], [1j * w * Cp, 1]])
    M = P @ S                                  # source side first: shunt C, then series L
    A, B, C, D = M.ravel()
    zl = za(f)
    return (A * zl + B) / (C * zl + D)


out['matched_Zin_437p5'] = [zin_matched(F0).real, zin_matched(F0).imag]
out['matched_Zin_abcd_437p5'] = [zin_abcd(F0).real, zin_abcd(F0).imag]
band = np.linspace(435e6, 438e6, 31)
v = [(1 + abs(gamma(zin_matched(f)))) / (1 - abs(gamma(zin_matched(f)))) for f in band]
out['matched_vswr_max_435_438'] = max(v)
out['matched_mismatch_max_dB'] = max(ml(gamma(zin_matched(f))) for f in band)
wide = np.linspace(410e6, 465e6, 221)
vw = np.array([(1 + abs(gamma(zin_matched(f)))) / (1 - abs(gamma(zin_matched(f)))) for f in wide])
ok = wide[vw <= 2.0]
out['matched_bw_vswr2_MHz'] = (ok.max() - ok.min()) / 1e6
out['antenna_Q_from_matched_bw'] = 1 / (out['matched_bw_vswr2_MHz'] * 1e6 / F0 * np.sqrt(2))
# unloaded-Q estimate of component loss: inductor Q_L = 50 [ASSUMPTION]; loss ~ X_s/(Q_L R)
QL = 50.0
out['inductor_Q_assumed'] = QL
out['match_loss_dB_est'] = 10 * np.log10(1 + Xs / (QL * R))
# the stowed-wing match seen by the other configurations at 437.5 MHz
for name, c in d['cases'].items():
    z = complex(*c['Zin'])
    zi = 1 / (1 / (z + 1j * w0 * Ls) + 1j * w0 * Cp)
    g = gamma(zi)
    out[f'matched_{name}_vswr'] = (1 + abs(g)) / (1 - abs(g))
    out[f'matched_{name}_mismatch_dB'] = ml(g)
(H / 'ch09_body_match.json').write_text(json.dumps(out, indent=1, default=float))
for k, val in out.items():
    print(f'{k:34s} {val}')
