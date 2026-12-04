#!/usr/bin/env python3
"""Ch 13 - numerical answers to the end-of-chapter problems (13.1-13.8)."""
import json, math
from pathlib import Path
C = 299_792_458.0
def db(x): return 10*math.log10(x)
def undb(x): return 10**(x/10)
N = -134.455                      # ch13_desense.py, dBm in 4 kHz
out = {}
# 13.1 desense from a -130 dBm spur
ion = -130 - N; out["p1_IN_db"] = ion; out["p1_desense_db"] = db(1+undb(ion))
out["p1_margin_left_db"] = 39.7 - out["p1_desense_db"]
# 13.2 GPS L1 third harmonic of a 525.14 MHz, 1 W emitter, 40 dB isolation; GPS NF 2 dB, 2.046 MHz
Ngps = -173.975 + 2.0 + db(2.046e6); out["p2_gps_noise_dbm"] = Ngps
out["p2_crit_dbm"] = Ngps - 10; out["p2_suppression_dbc"] = 30 - 40 - (Ngps - 10)
out["p2_h3_mhz"] = 3*525.14
# 13.3 third-order products of 2200 and 437.5
f1, f2 = 2200.0, 437.5
p3 = sorted({abs(a*f1 + b*f2) for a, b in ((2, 1), (2, -1), (1, 2), (-1, 2))})
out["p3_products_mhz"] = p3
out["p3_nearest_L2_offset"] = min(abs(p-1227.60) for p in p3)
# 13.4 field strength at the patch producing -144.5 dBm through 3 dBi at 2025 MHz
lam = C/2025e6; Ae = undb(3.0)*lam**2/(4*math.pi)
P = undb(-144.455)/1000; S = P/Ae; E = math.sqrt(S*376.73)
out["p4_Ae_m2"] = Ae; out["p4_E_dbuV_m"] = 20*math.log10(E/1e-6)
# 13.5 DC/DC harmonic order and level in the TC channel (triangular ripple, 1/n^2)
n = 2025e6/0.5e6; out["p5_order"] = n; out["p5_rolloff_db"] = 40*math.log10(n)
out["p5_level_dbuA"] = 80.785 - out["p5_rolloff_db"]
# 13.6 shielding effectiveness: -70 dBm inside, 30 dB coupling, target -144.455 dBm
out["p6_SE_db"] = -70 - 30 - (-144.455)
# 13.7 terrestrial emitter 30 dBW EIRP at 2000 km, patch gain -3 dBi toward horizon, 2025 MHz
fs = 20*math.log10(4*math.pi*2000e3*2025e6/C)
I = 30 + 30 - fs - 3.0; out["p7_fspl_db"] = fs; out["p7_I_dbm"] = I
out["p7_IN_db"] = I - N; out["p7_desense_db"] = db(1+undb(I-N)); out["p7_margin_left_db"] = 39.7 - out["p7_desense_db"]
# 13.8 number of two-tone products to ninth order and hits within 2025 +/- 15 MHz
prods = [(m*f1+n2*f2) for m in range(-9, 10) for n2 in range(-9, 10) if 0 < abs(m)+abs(n2) <= 9 and m*f1+n2*f2 > 0]
out["p8_count"] = len(prods); out["p8_closed"] = 9*9+9
out["p8_hits_rx"] = sorted(p for p in prods if abs(p-2025) <= 15)
print(json.dumps(out, indent=1))
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1))
