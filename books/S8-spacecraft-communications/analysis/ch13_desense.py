#!/usr/bin/env python3
"""Ch 13 - receiver desensitisation and the self-compatibility criterion.

Computes, for the EOSAT-1 S-band telecommand receiver (E5 values):
  * noise temperature referred to the receiver input (cascade), noise floor in the
    4 kHz TC bandwidth, sensitivity at 4 kbit/s;
  * desensitisation D = 10 log(1 + I/N) and the I/N giving 0.1, 0.5, 1, 3 dB;
  * the interference level that meets the E11 criterion (I/N = -10 dB) and the
    desense that E11's quoted -135 dBm would cause;
  * the uplink margin left after a given desense (39.7 dB at 5 deg, N3);
  * transmitter broadband noise falling in the receive channel and the TX-to-RX
    isolation that keeps it at the E11 level.
Independent checks: closed-form kT0 = -174.0 dBm/Hz at 290 K; desense limiting cases
(I/N -> -inf gives 0, I/N = 0 dB gives 3.01 dB); sensitivity rebuilt from N3 route.
"""
import json, math
from pathlib import Path

K = 1.380649e-23
T0 = 290.0
def db(x): return 10*math.log10(x)
def undb(x): return 10**(x/10)

out = {}
# E5 receiver chain
T_ant, L_feed_db, NF_db = 290.0, 0.5, 3.5
L = undb(L_feed_db)
T_rx = T0*(undb(NF_db)-1)
T_sys_in = T_ant/L + T0*(1-1/L) + T_rx        # referred to receiver input
T_sys_ant = T_ant + (L-1)*T0 + L*T_rx         # referred to antenna port
out["T_rx_K"] = T_rx
out["T_sys_rx_input_K"] = T_sys_in
out["T_sys_antenna_port_K"] = T_sys_ant
B = 4000.0                                    # TC bandwidth = symbol rate (BPSK, 4 kBd)
N0_dbm = db(K*T_sys_in)+30
N_dbm = N0_dbm + db(B)
out["N0_dbm_per_hz"] = N0_dbm
out["noise_floor_4kHz_dbm"] = N_dbm
out["kT0_dbm_per_hz"] = db(K*T0)+30
sens = N0_dbm + 9.6 + db(4000.0)
out["sensitivity_dbm"] = sens

def desense(i_over_n_db): return db(1+undb(i_over_n_db))
def ion_for(d_db): return db(undb(d_db)-1)
out["desense_at_IN_m10"] = desense(-10)
out["desense_at_IN_m6"] = desense(-6)
out["desense_at_IN_0"] = desense(0)
out["IN_for_0p1dB"] = ion_for(0.1)
out["IN_for_0p5dB"] = ion_for(0.5)
out["IN_for_1dB"] = ion_for(1.0)
out["IN_for_3dB"] = ion_for(3.0)
I_crit = N_dbm - 10.0
out["E11_criterion_dbm_corrected"] = I_crit
out["E11_quoted_dbm"] = -135.0
out["IN_of_E11_quoted"] = -135.0 - N_dbm
out["desense_of_E11_quoted"] = desense(-135.0 - N_dbm)

# uplink margin consumption (N3: 39.7 dB at 5 deg with manual's 800 K)
m_up = 39.7
out["uplink_margin_5deg_db"] = m_up
# interference that leaves 3 dB of margin
d_allow = m_up - 3.0
out["IN_leaving_3dB_margin"] = ion_for(d_allow)
out["I_leaving_3dB_margin_dbm"] = N_dbm + ion_for(d_allow)

# TX broadband noise in the RX channel
G_tx_db, NF_tx_db = 50.0, 6.0          # [ASSUMPTION] chain gain and NF from modulator to PA output
tx_noise_dbm_hz = out["kT0_dbm_per_hz"] + NF_tx_db + G_tx_db
out["tx_noise_density_dbm_hz"] = tx_noise_dbm_hz
out["tx_noise_in_4kHz_dbm"] = tx_noise_dbm_hz + db(B)
out["isolation_needed_rx_band_db"] = out["tx_noise_in_4kHz_dbm"] - I_crit

# checks
chk = {}
chk["kT0_closed_form_-174.0"] = abs(out["kT0_dbm_per_hz"] - (-173.98)) < 0.01
chk["desense_limit_zero"] = desense(-100) < 1e-8
chk["desense_IN0_3.01"] = abs(desense(0)-3.0103) < 1e-3
chk["sens_route2"] = abs((-228.6 + db(649) + 30 + 9.6 + db(4000)) - sens) < 0.05
chk["Tsys_E5_649"] = abs(T_sys_in-649) < 1.0
chk["inverse"] = abs(desense(ion_for(1.0)) - 1.0) < 1e-9
out["checks"] = chk
for k, v in out.items():
    print(f"{k:34s} {v if isinstance(v, dict) else round(v, 3)}")
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1))
