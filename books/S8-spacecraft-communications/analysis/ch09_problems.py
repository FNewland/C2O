"""S8 Ch 9: numerical answers to the end-of-chapter problems."""
import json
from pathlib import Path
import numpy as np
C = 299792458.0
out = {}
# P9.1 monopole for 145.9 MHz on a 10 x 10 cm face; shortening factor from ch09_dipole MoM resonance
lam = C / 145.9e6
short = 0.4735 / 0.5
out['p1_lambda_m'] = lam; out['p1_quarter_m'] = lam / 4; out['p1_trimmed_m'] = lam / 4 * short
# P9.2 quarter-wave phasing line in coax, velocity factor 0.66, 437.5 MHz
out['p2_line_m'] = C / 437.5e6 / 4 * 0.66
out['p2_phase_435_deg'] = 90 * 435 / 437.5; out['p2_phase_438_deg'] = 90 * 438 / 437.5
# P9.3 deployment success, independent circuits, p_fail 0.02 each
p = 0.02
out['p3_two'] = 1 - p**2; out['p3_three'] = 1 - p**3
# P9.4 stowed-wing match seen by the wing-deployed impedance (values from ch09_body_match)
L, Cp, f = 9.224994779097727e-9, 14.29998377302689e-12, 437.5e6
w = 2 * np.pi * f; z = 5.000228317256677 + 1.3271278246891574j
zi = 1 / (1 / (z + 1j * w * L) + 1j * w * Cp); g = abs((zi - 50) / (zi + 50))
out['p4_vswr'] = (1 + g) / (1 - g); out['p4_ml_dB'] = -10 * np.log10(1 - g**2)
# P9.5 short dipole: fraction of sphere with G >= -3 dBi; G = 1.5 sin^2
out['p5_fraction'] = np.sqrt(1 - 0.5 / 1.5)   # |cos th| <= sqrt(2/3)
# P9.6 short dipole efficiency, 0.15 m at 145.9 MHz, 2 ohm loss
Rr = 20 * np.pi**2 * (0.15 / lam)**2
out['p6_Rrad_ohm'] = Rr; out['p6_eff'] = Rr / (Rr + 2.0); out['p6_eff_dB'] = 10 * np.log10(Rr / (Rr + 2.0))
# P9.7 extra delay so first RF is at 45 min
out['p7_delay_min'] = 45.0 - (30.0 + 70.0 / 60.0)
Path(__file__).with_name('ch09_problems.json').write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(f'{k:18s} {v:.5g}')
