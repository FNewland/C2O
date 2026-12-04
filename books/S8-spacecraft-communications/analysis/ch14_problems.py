#!/usr/bin/env python3
"""Ch 14 - numerical answers to problems 14.1-14.8 (reads ch14_*.json and ch15_ops_dataset.json)."""
import json, math
from pathlib import Path
from scipy import special, optimize
H = Path(__file__).resolve().parent
tu = json.loads((H/"ch14_test_uncertainty.json").read_text())
ch = json.loads((H/"ch14_chamber_size.json").read_text())
ops = json.loads((H/"ch15_ops_dataset.json").read_text())
out = {}
out["p1_eirp_U_k2_db"] = tu["eirp_U_k2_db"]
u = ch["UHF dipole on the whole 6U"]
out["p2_uhf_r_m"] = u["r_required_m"]; out["p2_uhf_length_m"] = u["chamber_length_m"]; out["p2_2D2"] = u["r_2D2_m"]; out["p2_10D"] = u["r_10D_m"]
out["p2_lambda_m"] = u["lambda_m"]
out["p3_tcxo_2025_khz"] = tu["tcxo_err_2025_khz"]; out["p3_spare_khz"] = tu["acq_spare_khz"]
b = tu["ber_duration"]
out["p4_bits_k0"] = b["p1e-06_cl0.9_k0"]["bits"]; out["p4_t_k0_s"] = b["p1e-06_cl0.9_k0"]["t_4k_s"]
out["p4_bits_k1"] = b["p1e-06_cl0.9_k1"]["bits"]; out["p4_t_k1_s"] = b["p1e-06_cl0.9_k1"]["t_4k_s"]
# 5: mock-up shows -8 dBi minimum toward a station; HIGH Troll 5 deg margin 25.97 at 3 dBi
out["p5_margin_db"] = ops["margins"]["Troll"]["HIGH"]["5.0"] - (3.0 - (-8.0))
# 6: power density at 1 m from 2 W into 3 dBi
eirp_w = 2.0*10**0.3; out["p6_S_W_m2"] = eirp_w/(4*math.pi*1.0**2)
out["p6_r_for_10_W_m2"] = math.sqrt(eirp_w/(4*math.pi*10.0))
# 7: attenuator settings to reproduce station LNA levels from 33.0 dBm conducted
lna = ops["lna_input_dbm"]
out["p7_att_5deg_db"] = 33.0103 - lna["5.0"]; out["p7_att_90deg_db"] = 33.0103 - lna["90.0"]
fac = 255/223*1115/1107
out["p7_symbol_rates"] = {"SAFE": 1000*fac*2, "LOW": 16000*fac*2, "HIGH": 128000*fac/2}
# 8: measured BER 1e-3 at set Eb/N0 7.0 dB, uncoded BPSK
ber = lambda e: 0.5*special.erfc(math.sqrt(10**(e/10)))
e_req = optimize.brentq(lambda e: ber(e) - 1e-3, 0, 12)
out["p8_ber_theory_at_7"] = ber(7.0); out["p8_ebn0_for_1e-3"] = e_req; out["p8_impl_loss_db"] = 7.0 - e_req
print(json.dumps(out, indent=1))
(H/"ch14_problems.json").write_text(json.dumps(out, indent=1))
