#!/usr/bin/env python3
"""Ch 13 - two EMC worked examples on the transmitter side.

(a) UHF beacon fifth harmonic (2187.5 MHz) at the S-band receiver: level chain from
    the beacon PA through harmonic suppression, antenna-to-antenna isolation and the
    diplexer's receive-arm rejection, against an out-of-band blocking criterion.
(b) Conducted emission on the ttc_tx line at 11 W: DC current, load step, ripple
    current of the transceiver's input converter (fundamental of a triangular ripple)
    and the input-filter attenuation needed to meet a tailored limit.
All [ASSUMPTION] values are labelled and listed in NUMBERS_ch13.md.
Checks: Fourier coefficient of a triangle wave computed numerically (FFT) against the
closed form 8/pi^2; filter corner from 40 dB/decade law reverse-checked.
"""
import json, math
from pathlib import Path
import numpy as np
import yaml
REPO = Path(__file__).resolve().parents[3]
eps = yaml.safe_load(open(REPO/"sim/configs/eosat1/subsystems/eps.yaml", encoding="utf-8"))
ttc = yaml.safe_load(open(REPO/"sim/configs/eosat1/subsystems/ttc.yaml", encoding="utf-8"))
def db(x): return 10*math.log10(x)
out = {}
# (a)
P_uhf_dbm = db(ttc["beacon"]["rf_power_w"]*1000)
out["P_uhf_dbm"] = P_uhf_dbm
iso_db = 30.0      # [ASSUMPTION] UHF dipole to S-band patch coupling loss at 2187.5 MHz (different faces)
g_h5 = 0.0         # [ASSUMPTION] dipole gain at 5th harmonic, budgeted 0 dBi (included in isolation)
block_crit = -60.0 # [ASSUMPTION] out-of-band level at LNA input: 10 dB below E5 maximum input -50 dBm
for presel_rej in (0.0, 40.0):
    need = P_uhf_dbm - iso_db - presel_rej - block_crit
    out[f"h5_suppression_needed_presel{int(presel_rej)}_dbc"] = need
    # Chapter 11 Friis estimate of the coupling (S8-DR-16): 23.5 dB
    out[f"h5_suppression_needed_ch11coupling_presel{int(presel_rej)}_dbc"] = P_uhf_dbm - 23.5 - presel_rej - block_crit
# in-band check: harmonic at the patch with diplexer RX arm; how far under the noise floor would
# it need to be if it fell in-channel (it does not: 162.5 MHz away)
out["h5_offset_from_rx_mhz"] = 5*437.5 - 2025.0
# EIRP of the harmonic vs the S-band carrier EIRP (6.0 dBW) for 40 dBc suppression
out["h5_eirp_dbw_at_40dBc"] = (P_uhf_dbm - 30) - 40 + g_h5
out["sband_eirp_dbw"] = ttc["eirp_dbw"] + ttc["sc_gain_dbi"]
# (b)
V = float(eps["battery"]["voltage_nom"]); P_hi = float(eps["transponder_hi_power_w"]); P_lo = float(eps["transponder_power_w"])
P_rx = float(eps["transponder_rx_power_w"])
I_hi = P_hi/V; I_lo = P_lo/V
out.update(V_bus=V, I_tx_hi_A=I_hi, I_tx_lo_A=I_lo, dI_lo_to_hi_A=I_hi-I_lo, I_rx_A=P_rx/V)
ripple_frac = 0.10    # [ASSUMPTION] converter input ripple current, peak-to-peak, fraction of DC
f_sw = 0.5e6          # [ASSUMPTION] as ch13_spur_scan
Ipp = ripple_frac*I_hi
a1 = 8/math.pi**2*(Ipp/2)                 # peak amplitude of fundamental
a1_rms = a1/math.sqrt(2)
out["ripple_pp_A"] = Ipp
out["ripple_fund_rms_A"] = a1_rms
out["ripple_fund_dbuA"] = 20*math.log10(a1_rms/1e-6)
out["ripple_fund_dbuV_on_50ohm"] = 20*math.log10(a1_rms*50/1e-6)
# numerical check of triangle coefficient
n = 4096; t = np.arange(n)/n
tri = (Ipp/2)*(1-4*np.abs(((t+0.25) % 1)-0.5))   # triangle, peak +/- Ipp/2
c = np.abs(np.fft.rfft(tri))[1]*2/n
out["fft_fund_peak_A"] = float(c); out["closed_fund_peak_A"] = a1
limit_dbuA = 20.0     # [ASSUMPTION] tailored differential-mode limit at f_sw (set by S3 bus budget)
att = out["ripple_fund_dbuA"] - limit_dbuA
out["limit_dbuA"] = limit_dbuA
out["filter_attenuation_needed_db"] = att
fc_1 = f_sw/10**(att/40)                  # single LC stage, 40 dB/decade
fc_2 = f_sw/10**(att/80)                  # two cascaded LC stages, 80 dB/decade (ideal)
out["fc_single_LC_kHz"] = fc_1/1e3
out["fc_two_stage_LC_kHz"] = fc_2/1e3
out["check_fc_reverse"] = 40*math.log10(f_sw/fc_1)
# bus step with assumed source impedance
Zb = 0.05             # [ASSUMPTION] bus source impedance at the PCDU output, ohm
out["bus_step_V_lo_hi"] = (I_hi-I_lo)*Zb
out["bus_step_V_off_hi"] = I_hi*Zb
print(json.dumps(out, indent=1))
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1))
