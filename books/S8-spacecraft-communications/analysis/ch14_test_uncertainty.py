#!/usr/bin/env python3
"""Ch 14 - numbers for the RF verification campaign.

(1) Conducted sensitivity test: attenuator chain from a signal generator to the E5
    sensitivity (-124.9 dBm at 4 kbit/s), and its uncertainty budget (GUM method:
    standard uncertainties by distribution, RSS, expanded k = 2).
(2) BER test duration: bits needed to claim BER <= p at confidence CL with k errors
    observed (Poisson), and the time at the EOSAT-1 rates.
(3) EIRP measurement uncertainty budget (Problem 14.1 and Section 14.4).
(4) Frequency acceptance: TCXO +/-2 ppm (E5) at 2025 and 2200 MHz against the +/-60 kHz
    acquisition window with the +/-47.4 kHz uplink Doppler (N5).
(5) BPSK BER Monte Carlo (numpy) against theory, as the test-set self-check.
Checks: k = 0 Poisson result -ln(1-CL)/p in closed form vs scipy; Monte Carlo vs erfc.
"""
import json, math
from pathlib import Path
import numpy as np
from scipy import special, optimize

def db(x): return 10*math.log10(x)
out = {}
# (1)
target = -124.855          # E5 / ch13_desense.py sensitivity, dBm
gen, cable, pads, step = -19.9, 2.0, 60.0, 43.0
out["chain_level_dbm"] = gen - cable - pads - step
out["chain_target_dbm"] = target
contrib = {   # name: (half-width or std, distribution)
    "chain calibrated with power meter at -21.9 dBm (cal cert, k=2)": (0.15, "normal_k2"),
    "two 30 dB pads (cal cert, k=2)": (0.20, "normal_k2"),
    "step attenuator 43 dB setting (cal cert)": (0.30, "rect"),
    "mismatch, receiver VSWR 1.5 vs pad VSWR 1.1": (20*math.log10(1+0.2*0.0476), "U"),
    "cable flexing and temperature": (0.05, "rect"),
    "repeatability (n = 5 readings)": (0.05, "normal_k1"),
}
u2 = 0; tab = {}
for k, (a, d) in contrib.items():
    u = {"normal_k2": a/2, "normal_k1": a, "rect": a/math.sqrt(3), "U": a/math.sqrt(2)}[d]
    tab[k] = dict(value=a, dist=d, u=u); u2 += u*u
uc = math.sqrt(u2)
out["sens_budget"] = tab; out["sens_uc_db"] = uc; out["sens_U_k2_db"] = 2*uc
out["guard_level_RF08_dbm"] = -120.0 - 2*uc          # Ch 1 RF-08 requirement
out["guard_level_E5_dbm"] = target - 2*uc
out["E5_margin_on_RF08_db"] = -120.0 - target
out["gamma_receiver_vswr1p5"] = 0.5/2.5
out["gamma_pad_vswr1p1"] = 0.1/2.1
# (2)
def bits_needed(p, cl, k):
    if k == 0:
        lam = -math.log(1-cl)
    else:
        f = lambda lam: special.gammaincc(k+1, lam) - (1-cl)  # P(N<=k) = Q(k+1, lam)
        lam = optimize.brentq(f, 1e-6, 100)
    return lam/p
ber = {}
for p, cl, k in ((1e-6, 0.90, 0), (1e-6, 0.95, 0), (1e-5, 0.90, 0), (1e-6, 0.90, 1), (1e-6, 0.90, 3)):
    n = bits_needed(p, cl, k)
    ber[f"p{p:g}_cl{cl}_k{k}"] = dict(bits=n, t_4k_s=n/4000, t_16k_s=n/16000, t_128k_s=n/128000, t_1k_s=n/1000)
out["ber_duration"] = ber
out["check_k0_closed"] = -math.log(0.1)/1e-6
# (3) EIRP measurement, gain-substitution with a standard-gain horn at the receive end
eirp = {
    "standard gain horn gain (cal, k=2)": (0.30, "normal_k2"),
    "receiver/power meter level (cal, k=2)": (0.20, "normal_k2"),
    "range length 3.0 m +/- 0.02 m": (20*math.log10(3.02/3.0), "rect"),
    "alignment and pointing": (0.20, "rect"),
    "cables and connectors": (0.10, "rect"),
    "mismatch at horn and receiver": (0.10, "U"),
    "chamber reflections (quiet-zone ripple)": (0.25, "rect"),
}
u2 = 0; tab = {}
for k, (a, d) in eirp.items():
    u = {"normal_k2": a/2, "rect": a/math.sqrt(3), "U": a/math.sqrt(2)}[d]
    tab[k] = dict(value=a, dist=d, u=u); u2 += u*u
out["eirp_budget"] = tab; out["eirp_uc_db"] = math.sqrt(u2); out["eirp_U_k2_db"] = 2*math.sqrt(u2)
# (4)
ppm = 2.0
out["tcxo_err_2025_khz"] = 2025e6*ppm*1e-6/1e3
out["tcxo_err_2200_khz"] = 2200e6*ppm*1e-6/1e3
out["acq_spare_khz"] = 60.0 - 47.4 - out["tcxo_err_2025_khz"]
# (5) Monte Carlo
rng = np.random.default_rng(42)
mc = {}
for e in (2.0, 4.0, 6.0, 8.0):
    n = 2_000_000
    bits = rng.integers(0, 2, n); s = 1-2*bits
    sigma = math.sqrt(1/(2*10**(e/10)))
    r = s + sigma*rng.standard_normal(n)
    errs = int(np.sum((r < 0) != (bits == 1)))
    th = 0.5*special.erfc(math.sqrt(10**(e/10)))
    mc[e] = dict(errors=errs, ber_mc=errs/n, ber_theory=th, ratio=errs/n/th)
out["bpsk_mc"] = mc
print(json.dumps(out, indent=1))
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1))
