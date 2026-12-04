"""S8 Ch 10: aperture-limited gain of 6U faces and deployables by band (Figure 10.4).
G = eta 4 pi A / lambda^2, eta = 0.55 [ASSUMPTION, typical aperture efficiency]."""
import json
from pathlib import Path
import numpy as np
C = 299792458.0; ETA = 0.55
areas = {'pz_face': 0.100 * 0.226, 'px_face': 0.226 * 0.366,
         'dish_0p5m': np.pi * 0.25 ** 2, 'dish_1m': np.pi * 0.5 ** 2}
bands = {'UHF': 437.5e6, 'S': 2.2e9, 'X': 8.2e9, 'Ka': 26e9}
out = {a: {b: 10 * np.log10(ETA * 4 * np.pi * A / (C / f) ** 2) for b, f in bands.items()} for a, A in areas.items()}
out['areas_m2'] = areas
lam_s = C / 2.2e9
out['face_in_lambda_S'] = [0.100 / lam_s, 0.226 / lam_s]
out['area_for_25dBi_X_m2'] = 10 ** 2.5 * (C / 8.2e9) ** 2 / (ETA * 4 * np.pi)
out['h_over_lambda_S'] = 1.524e-3 / lam_s
# E2 with a 5.0 dBic peak instead of 6.5: q and the 3.0 dBi cone
q5 = 10 ** 0.5 / 2 - 1
out['q_for_5dBic'] = q5; out['cone_3dBi_for_5dBic_deg'] = float(np.degrees(np.arccos((10 ** 0.3 / 10 ** 0.5) ** (1 / q5))))
out['orthogonal_mode_gap_MHz'] = 2200 - 1766.51
out['xband_over_high_rung'] = 277.78e6 / 128e3
Path(__file__).with_name('ch10_apertures.json').write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
