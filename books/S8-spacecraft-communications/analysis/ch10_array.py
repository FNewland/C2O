"""S8 Ch 10: planar patch arrays, grating lobes, scan loss, and an X-band
successor link (2x2 / 4x4 at 8.2 GHz) with the pointing it needs.

Element: the E2 cos^q pattern (6.5 dBic, q = 1.233).  Array directivity by
numerical integration of |AF|^2 x element over the forward hemisphere (second
route: N x element directivity).  X-band budget inputs marked [ASSUMPTION].
"""
import json
from pathlib import Path
import numpy as np
C = 299792458.0
Q = 10 ** 0.65 / 2 - 1
G0 = 10 ** 0.65


def elem(th):
    return np.where(th < np.pi / 2, G0 * np.cos(np.minimum(th, np.pi / 2)) ** Q, 0.0)


def array_pattern(nx, ny, d, th0=0.0, ph0=0.0, n=721):
    th = np.linspace(0, np.pi / 2, n); ph = np.linspace(0, 2 * np.pi, 2 * n, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing='ij')
    k = 2 * np.pi
    u = np.sin(TH) * np.cos(PH) - np.sin(th0) * np.cos(ph0)
    v = np.sin(TH) * np.sin(PH) - np.sin(th0) * np.sin(ph0)
    ix = np.arange(nx) - (nx - 1) / 2; iy = np.arange(ny) - (ny - 1) / 2
    AFx = np.exp(1j * k * d * np.multiply.outer(u, ix)).sum(-1)
    AFy = np.exp(1j * k * d * np.multiply.outer(v, iy)).sum(-1)
    U = np.abs(AFx * AFy) ** 2 * elem(TH)
    dth = th[1] - th[0]; dph = ph[1] - ph[0]
    P = np.sum(U * np.sin(TH)) * dth * dph
    D = 4 * np.pi * U / P
    return th, ph, D


def hpbw_cut(th, D):
    i = np.argmax(D <= D[0] / 2)
    return 2 * np.degrees(th[i])


out = {}
for (nx, ny) in [(2, 2), (4, 4)]:
    for d in (0.5, 0.7):
        th, ph, D = array_pattern(nx, ny, d)
        key = f'{nx}x{ny}_d{d}'
        out[key] = dict(D0_dBi=10 * np.log10(D[0, 0]), N_times_elem_dBi=10 * np.log10(nx * ny * G0),
                        hpbw_deg=hpbw_cut(th, D[:, 0]))
# scan: 4x4, d = 0.5 and 0.7, scan 45 deg in phi = 0
for d in (0.5, 0.7):
    th, ph, D = array_pattern(4, 4, d, th0=np.radians(45))
    # peak and grating lobe search in the phi = 0 / 180 cut
    cut = np.concatenate([D[::-1, len(ph) // 2], D[1:, 0]])
    ang = np.concatenate([-np.degrees(th[::-1]), np.degrees(th[1:])])
    ipk = np.argmax(cut)
    main = ang[ipk]
    mask = np.abs(ang - main) > 25
    out[f'scan45_d{d}'] = dict(peak_dir_deg=main, peak_dBi=10 * np.log10(cut[ipk]),
                               broadside_dBi=out[f'4x4_d{d}']['D0_dBi'],
                               scan_loss_dB=out[f'4x4_d{d}']['D0_dBi'] - 10 * np.log10(cut[ipk]),
                               largest_other_lobe_dB=10 * np.log10(cut[mask].max() / cut[ipk]))
    np.savez(Path(__file__).with_name(f'ch10_scan45_d{d}.npz'), ang=ang, cut=cut)
out['grating_limit_d_over_lambda_45deg'] = 1 / (1 + np.sin(np.radians(45)))
out['element_scan_loss_45_dB'] = -10 * Q * np.log10(np.cos(np.radians(45)))
# broadside cuts for figure
for d in (0.5, 0.7):
    th, ph, D = array_pattern(4, 4, d)
    cut = np.concatenate([D[::-1, len(ph) // 2], D[1:, 0]])
    ang = np.concatenate([-np.degrees(th[::-1]), np.degrees(th[1:])])
    np.savez(Path(__file__).with_name(f'ch10_broadside_d{d}.npz'), ang=ang, cut=cut)
# pointing: allowed error for 1 dB loss, Gaussian-beam rule L = 12 (phi/hpbw)^2
for key in ('2x2_d0.7', '4x4_d0.7'):
    out[key]['pointing_for_1dB_deg'] = out[key]['hpbw_deg'] / np.sqrt(12)
out['aocs_nominal_sigma_deg'] = 0.020          # TOOL_MAP / aocs.yaml NOMINAL pointing sigma
# X-band successor budget at 5 deg
f = 8.2e9; lam = C / f
d_km = 2110.8                                  # NUMBERS N1 slant range at 5 deg
fspl = 20 * np.log10(4 * np.pi * d_km * 1e3 / lam)
P_dbw = 10 * np.log10(2.0)                     # same 2 W RF as the S-band reference
feed = 1.0                                     # [ASSUMPTION] feed + mismatch
atm = 1.0                                      # [ASSUMPTION] X-band gaseous + scintillation at 5 deg, clear sky
pol = 0.3                                      # as ttc.yaml
gt = 30.0                                      # [ASSUMPTION] G/T of an X-band polar station
req = 4.0                                      # [ASSUMPTION] Eb/N0 with a rate-1/2 LDPC-class code incl. implementation
marg = 3.0
for key in ('2x2_d0.7', '4x4_d0.7'):
    eirp = P_dbw - feed + out[key]['D0_dBi']
    cn0 = eirp - fspl - atm - pol + gt + 228.6
    rb = 10 ** ((cn0 - req - marg) / 10)
    out[key]['xband_EIRP_dBW'] = eirp; out[key]['xband_CN0_dBHz'] = cn0; out[key]['xband_rate_Mbps'] = rb / 1e6
out['xband_fspl_dB'] = fspl
out['eess_band_MHz'] = 8400 - 8025
out['xband_rate_bw_limit_qpsk_r12_Mbps'] = 375e6 / 1.35 * 2 * 0.5 / 1e6
Path(__file__).with_name('ch10_array.json').write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
