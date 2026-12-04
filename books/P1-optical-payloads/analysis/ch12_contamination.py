#!/usr/bin/env python3
"""P1 Ch. 12 -- molecular and particulate contamination of the EOSAT-1 optics.

  K1  Transmittance of an absorbing molecular film on one surface,
      T = exp(-4 pi k t / lambda), per band, for a stated extinction
      coefficient [ASSUMPTION]; thickness and areal mass for a 1 % loss per
      surface at 443 nm.  Check: first-order expansion 4 pi k t / lambda.
  K2  End-of-life budget: two sensitive surfaces (front element, cold
      filter/die window) sharing a 2 % total transmittance-loss allocation at
      443 nm; the signal and SNR consequence through H3 (signal-proportional
      regime check).
  K3  Particulate obscuration: fractional area coverage for a 1 % loss.
Writes ch12_contamination.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
BANDS = [443, 560, 665, 865]
K_EXT = 0.01          # extinction coefficient of the deposit [ASSUMPTION]
RHO = 1.0             # g/cm^3 film density [ASSUMPTION]
LOSS = 0.01

def trans(t_nm: float, lam_nm: float, k: float = K_EXT) -> float:
    return math.exp(-4 * math.pi * k * t_nm / lam_nm)

t1 = -math.log(1 - LOSS) * 443 / (4 * math.pi * K_EXT)      # nm
mass_ng_cm2 = t1 * 1e-7 * RHO * 1e9                          # nm->cm, g->ng
k1 = {"thickness_for_1pct_at_443_nm": round(t1, 1),
      "areal_mass_ng_per_cm2": round(mass_ng_cm2, 0),
      "first_order_loss_at_that_thickness": round(4 * math.pi * K_EXT * t1 / 443, 5),
      "loss_per_band_at_that_thickness_pct": {b: round(100 * (1 - trans(t1, b)), 3) for b in BANDS}}

# K2 budget: 2 % total at 443 nm over two surfaces, equal shares
tot = 0.02
per = 1 - math.sqrt(1 - tot)
t_per = -math.log(1 - per) * 443 / (4 * math.pi * K_EXT)
# H3 at 443 nm: S = 11 374 e-, read 25 e-, dark ~0.8 e- (ch12_thermal_interface T5)
S, R, D = 11374.0, 25.0, 0.82
snr = lambda s: s / math.sqrt(s + D + R * R)
k2 = {"total_allocation": tot, "per_surface_loss": round(per, 5),
      "per_surface_thickness_nm": round(t_per, 1),
      "SNR443_clean": round(snr(S), 1), "SNR443_end_of_life": round(snr(S * (1 - tot)), 1),
      "SNR_change_pct": round(100 * (snr(S * (1 - tot)) / snr(S) - 1), 2),
      "shot_limit_change_pct": round(100 * (math.sqrt(1 - tot) - 1), 2)}

# K3 particulate: geometric obscuration equals fractional area coverage
k3 = {"PAC_for_1pct_ppm": 1e6 * LOSS, "PAC_for_1pct_fraction": LOSS}

out = {"K_ext": K_EXT, "rho_g_cm3": RHO, "K1": k1, "K2": k2, "K3": k3}
with open(HERE / "ch12_contamination.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
