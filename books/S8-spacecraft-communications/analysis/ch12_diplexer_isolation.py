"""S8 Ch 12: diplexer requirements and filter order for the EOSAT-1 S-band chain.

Requirements (Chapter 13 criteria, assumptions carried from there):
  * blocking: the 2 W (33 dBm) carrier at 2200 MHz must reach the LNA input at
    <= -60 dBm  ->  receive-arm rejection at 2200 MHz >= 93 dB;
  * transmitter noise: PA output noise -118 dBm/Hz must reach the receiver at
    <= -144.5 dBm in 4 kHz (-180.5 dBm/Hz)  ->  transmit-arm rejection at
    2025 MHz >= 62.5 dB.
Chebyshev (0.1 dB ripple) bandpass prototypes; order for each requirement for
(i) a fixed-channel diplexer (10 MHz passbands at 2025 and 2200 MHz) and (ii) a
full-band diplexer (2025-2110 and 2200-2290 MHz).  Mid-band insertion loss from
the unloaded Q of the resonators, IL = 4.343 sum(g_k) / (FBW Qu).
"""
import json
from pathlib import Path
import numpy as np

P_TX = 33.0; BLOCK = -60.0
N_TX_DENS = -118.0; CRIT = -144.5; BW_TC = 4000.0
RIPPLE = 0.1
QU = {'ceramic coaxial (Qu 500)': 500.0, 'air cavity / combline (Qu 2000)': 2000.0}   # [ASSUMPTION]


def cheb_g(N, ripple_db=RIPPLE):
    beta = np.log(1 / np.tanh(ripple_db / 17.37)); gam = np.sinh(beta / (2 * N))
    a = [np.sin((2 * k - 1) * np.pi / (2 * N)) for k in range(1, N + 1)]
    b = [gam ** 2 + np.sin(k * np.pi / N) ** 2 for k in range(1, N + 1)]
    g = [2 * a[0] / gam]
    for k in range(2, N + 1):
        g.append(4 * a[k - 2] * a[k - 1] / (b[k - 2] * g[-1]))
    return np.array(g)


def cheb_atten(f, f0, fbw, N, ripple_db=RIPPLE):
    om = (f / f0 - f0 / f) / fbw
    eps2 = 10 ** (ripple_db / 10) - 1
    T = np.cosh(N * np.arccosh(abs(om))) if abs(om) >= 1 else np.cos(N * np.arccos(om))
    return 10 * np.log10(1 + eps2 * T ** 2)


def min_order(f_rej, f_lo, f_hi, req):
    f0 = np.sqrt(f_lo * f_hi); fbw = (f_hi - f_lo) / f0
    for N in range(1, 40):
        if cheb_atten(f_rej, f0, fbw, N) >= req:
            return N, f0, fbw
    return None, f0, fbw


out = {}
out['rx_rejection_req_dB'] = P_TX - BLOCK
out['tx_noise_in_4kHz_dBm'] = N_TX_DENS + 10 * np.log10(BW_TC)
out['tx_rejection_req_dB'] = out['tx_noise_in_4kHz_dBm'] - CRIT
cases = {'fixed_channel': {'rx': (2020e6, 2030e6), 'tx': (2195e6, 2205e6)},
         'full_band': {'rx': (2025e6, 2110e6), 'tx': (2200e6, 2290e6)}}
for name, c in cases.items():
    Nrx, f0r, fbwr = min_order(2200e6, *c['rx'], out['rx_rejection_req_dB'])
    # transmitter noise must be rejected across the whole receive passband: worst at its upper edge
    Ntx, f0t, fbwt = min_order(c['rx'][1], *c['tx'], out['tx_rejection_req_dB'])
    row = dict(rx_order=Nrx, rx_fbw=fbwr, tx_order=Ntx, tx_fbw=fbwt)
    for qn, qu in QU.items():
        row[f'rx_IL_dB_{qn}'] = 4.343 * cheb_g(Nrx).sum() / (fbwr * qu)
        row[f'tx_IL_dB_{qn}'] = 4.343 * cheb_g(Ntx).sum() / (fbwt * qu)
    out[name] = row
# response curves for the full-band design (figure)
c = cases['full_band']; fr = np.linspace(1950e6, 2370e6, 1681)
Nrx = out['full_band']['rx_order']; Ntx = out['full_band']['tx_order']
f0r = np.sqrt(c['rx'][0] * c['rx'][1]); fbwr = (c['rx'][1] - c['rx'][0]) / f0r
f0t = np.sqrt(c['tx'][0] * c['tx'][1]); fbwt = (c['tx'][1] - c['tx'][0]) / f0t
Arx = np.array([cheb_atten(f, f0r, fbwr, Nrx) for f in fr]); Atx = np.array([cheb_atten(f, f0t, fbwt, Ntx) for f in fr])
np.savez(Path(__file__).with_name('ch12_diplexer.npz'), f=fr, Arx=Arx, Atx=Atx, rx_req=out['rx_rejection_req_dB'], tx_req=out['tx_rejection_req_dB'])
# check: prototype g-values for N = 3, 0.1 dB (tabulated 1.0316, 1.1474, 1.0316)
out['check_g_N3'] = list(cheb_g(3))
# receive front-end loss ahead of the LNA: feed (Ch 12 cascade, 1.0 dB) + diplexer receive arm
fe = json.loads(Path(__file__).with_name('ch12_feed_cascade.json').read_text())
for name in cases:
    for qn in QU:
        il = out[name][f'rx_IL_dB_{qn}']
        out[name][f'front_end_loss_dB_{qn}'] = fe['dissipative_loss_dB'] + il
        out[name][f'sensitivity_at_antenna_dBm_{qn}'] = -124.9 + fe['dissipative_loss_dB'] + il - 0.5
        out[name][f'downlink_extra_loss_vs_E4_dB_{qn}'] = out[name][f'tx_IL_dB_{qn}']
Path(__file__).with_name('ch12_diplexer_isolation.json').write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
