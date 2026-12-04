"""S8 Ch 12: numerical answers to the end-of-chapter problems."""
import json
from pathlib import Path
import numpy as np
import ch12_feed_cascade as fc
import ch12_matching as mt
import ch12_diplexer_isolation as dx
import ch12_multipactor as mp
out = {}
# P12.1 three sections, 0.3 dB each, VSWR 1.2 at every port; range of total loss over phases
g = fc.gam_from_vswr(1.2); rng = np.random.default_rng(1)
L = []
for _ in range(20000):
    ph = rng.uniform(0, 2 * np.pi, 3)
    S = fc.cascade_T([fc.s_mismatched(0.3, g, g, p) for p in ph])
    L.append(-10 * np.log10(abs(S[1, 0]) ** 2))
L = np.array(L)
out['p1_min_dB'] = L.min(); out['p1_max_dB'] = L.max(); out['p1_mean_dB'] = L.mean()
out['p1_matched_dB'] = 0.9 + 3 * (-10 * np.log10(1 - g ** 2))
# P12.2 quarter-wave transformer 100 -> 50 ohm on RO4003C 1.524 mm at 2200 MHz
zt = np.sqrt(100 * 50); W = mt.ms_width(zt); _, ee = mt.ms_z0(W)
out['p2_ZT_ohm'] = zt; out['p2_W_mm'] = W * 1e3; out['p2_len_mm'] = 299792458.0 / 2200e6 / np.sqrt(ee) / 4 * 1e3
# P12.3 receive-arm order for 80 dB at 2200 MHz, passband 2025-2110 MHz
N, f0, fbw = dx.min_order(2200e6, 2025e6, 2110e6, 80.0)
out['p3_order'] = N; out['p3_IL_Qu2000_dB'] = 4.343 * dx.cheb_g(N).sum() / (fbw * 2000)
# P12.4 switch versus splitter (3.01 dB division + 0.3 dB excess)
out['p4_difference_dB'] = 10 * np.log10(2) + 0.3 - 0.5
# P12.5 phase per mm (from ch12_feed_cascade)
out['p5_phase_per_mm_deg'] = 360 * 0.001 * np.sqrt(2.1) / (299792458.0 / 2200e6)
# P12.6 a 0.3 mm vacuum gap at 2.2 GHz
d = 0.3e-3; phi = np.arctan(2 / np.pi)
out['p6_V_min'] = mp.v_threshold(d, phi); out['p6_E_impact_eV'] = mp.impact_energy_eV(d, phi)
out['p6_margin_dB'] = 20 * np.log10(out['p6_V_min'] / (np.sqrt(2 * 2.0 * 50) * 1.2))
Path(__file__).with_name('ch12_problems.json').write_text(json.dumps(out, indent=1, default=float))
for k, v in out.items():
    print(f'{k:20s} {v:.5g}')
