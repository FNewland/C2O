"""S8 Ch 11: numerical answers to the end-of-chapter problems."""
import json
from pathlib import Path
import numpy as np
import ch11_two_patch as tp
out = {}
lam = tp.C / tp.F
# P11.1 lobe spacing lambda/d for 0.366 m and 0.10 m separations along Z
for d in (0.366, 0.10):
    out[f'p1_spacing_deg_{d}'] = float(np.degrees(lam / d))
# P11.2 third patch on +X, switched: exceedance at +3 and -3 dBi
TH, PH, r = tp.grid(); w = np.sin(TH)
g_z = tp.elem_gain(np.arccos(np.clip(r[..., 2], -1, 1)))
g_n = tp.elem_gain(np.arccos(np.clip(-r[..., 2], -1, 1)))
g_x = tp.elem_gain(np.arccos(np.clip(r[..., 0], -1, 1)))
for name, g in (('two', np.maximum(g_z, g_n)), ('three', np.maximum(np.maximum(g_z, g_n), g_x))):
    gd = 10 * np.log10(g)
    for t in (3, -3):
        out[f'p2_{name}_ge_{t}'] = float((w * (gd >= t - 1e-6)).sum() / w.sum())
# P11.3 from ch11_coverage_stats.json
cs = json.loads(Path(__file__).with_name('ch11_coverage_stats.json').read_text())
out['p3_forward_blocked_max'] = max(v[p]['frac_forward_blocked'] for v in cs['root_centre'].values() for p in v)
out['p3_power_blocked_max'] = max(v[p]['frac_power_blocked'] for v in cs['root_centre'].values() for p in v)
# P11.4 from ch11_pass_switching.json
ps = json.loads(Path(__file__).with_name('ch11_pass_switching.json').read_text())
out['p4_psi90_mean_dBi'] = ps['coarse_sun']['90']['switch_mean_dB']; out['p4_psi90_frac_ge3'] = ps['coarse_sun']['90']['frac_ge_3dBi_switch']
out['p4_psi0_dBi'] = ps['coarse_sun']['0']['switch_min']
# P11.6 Friis estimate of UHF-dipole to zenith-patch coupling at 2187.5 MHz
f = 2187.5e6; l = tp.C / f
pd_ = np.array([-0.065, 0.0, 0.15]); pz = tp.PATCHES['zenith']['pos']
d = np.linalg.norm(pz - pd_)
u = (pd_ - pz) / d
thp = np.arccos(u[2])
g_patch = 10 * np.log10(float(tp.elem_gain(np.array([thp]))[0]))
out['p6_distance_m'] = float(d); out['p6_angle_from_patch_boresight_deg'] = float(np.degrees(thp))
out['p6_patch_gain_dBi'] = g_patch
out['p6_fspl_dB'] = float(20 * np.log10(4 * np.pi * d / l))
out['p6_coupling_dB'] = float(0.0 + g_patch - out['p6_fspl_dB'])
out['p6_far_field_2D2_over_lambda_m'] = float(2 * 0.036 ** 2 / l)
Path(__file__).with_name('ch11_problems.json').write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(f'{k:36s} {v:.5g}')
