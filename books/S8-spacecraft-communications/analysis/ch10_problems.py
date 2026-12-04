"""S8 Ch 10: numerical answers to the end-of-chapter problems."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import ch10_patch_design as pd
import ch10_helix as hx
out = {}
# P10.1 FR-4 patch (er 4.4, tan d 0.02, h 1.6 mm) at 2200 MHz versus RO4003C
er, td, h = 4.4, 0.02, 1.6e-3
W, ee, dL, L = pd.closed_form(2200e6, er, h)
out['p1_fr4_W_mm'] = W * 1e3; out['p1_fr4_L_mm'] = L * 1e3
fr = pd.find_res(W, L, er=er, tand=td, h=h)[0]
y = brentq(lambda s: pd.tl_input(W, L, fr, s, er=er, tand=td, h=h).real - 50, 1e-5, L / 2 * 0.95)
bw, _, _ = pd.vswr_bw(W, L, y, fr, er=er, tand=td, h=h)
Qt = 1 / (bw / fr * np.sqrt(2)); Qc = h * np.sqrt(np.pi * fr * 4e-7 * np.pi * pd.SIGMA_CU)
out['p1_fr4_bw_MHz'] = bw / 1e6; out['p1_fr4_eff'] = 1 - Qt * td - Qt / Qc
out['p1_fr4_eff_dB'] = 10 * np.log10(out['p1_fr4_eff'])
# P10.2 temperature shift (values from ch10_patch_design), fraction of bandwidth
import json as _j
d = _j.loads(Path(__file__).with_name('ch10_patch_design.json').read_text())
out['p2_shift_cold_MHz'] = d['df_minus40_MHz']; out['p2_fraction_of_bw'] = d['df_minus40_MHz'] / d['square_bw_vswr2_MHz']
# P10.3 truncated-corner single-feed CP: mode split f0/Q
Qsq = 1 / (d['square_bw_vswr2_MHz'] / d['square_tl_f_res_MHz'] * np.sqrt(2))
out['p3_Q'] = Qsq; out['p3_split_MHz'] = d['square_tl_f_res_MHz'] / Qsq
out['p3_f1_MHz'] = d['square_tl_f_res_MHz'] * (1 - 1 / (2 * Qsq)); out['p3_f2_MHz'] = d['square_tl_f_res_MHz'] * (1 + 1 / (2 * Qsq))
# P10.4 helix turns for 10 dBi
h10 = _j.loads(Path(__file__).with_name('ch10_helix.json').read_text())
out['p4_turns'] = h10['helix_S_N_for_10dBi']; out['p4_length_mm'] = hx.helix(2200e6, 3)['axial_length_mm']
# P10.5 grating-lobe limits
for a in (30, 60):
    out[f'p5_d_max_{a}'] = 1 / (1 + np.sin(np.radians(a)))
# P10.6 element scan loss at 45 deg and 60 deg
q = 10 ** 0.65 / 2 - 1
for a in (45, 60):
    out[f'p6_loss_{a}_dB'] = -10 * q * np.log10(np.cos(np.radians(a)))
# P10.8 Ka horn 20 dBi
out['p8_A_mm'] = h10['horn_Ka_20dBi']['A_mm']; out['p8_B_mm'] = h10['horn_Ka_20dBi']['B_mm']
Path(__file__).with_name('ch10_problems.json').write_text(json.dumps(out, indent=1, default=float))
for k, v in out.items():
    print(f'{k:22s} {v:.5g}')
