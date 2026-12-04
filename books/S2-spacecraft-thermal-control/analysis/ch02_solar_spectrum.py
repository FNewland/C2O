#!/usr/bin/env python3
"""S2 Chapter 2: solar flux over the year and the solar / Earth-infrared bands.

Volume S2, *Spacecraft Thermal Control* (CC BY 4.0).

1. Solar flux S = S0 (a/r)^2 with S0 = 1361 W/m2 (simulation.yaml) and the
   Earth's orbital eccentricity e = 0.0167 (TFAWS-2023): perihelion, aphelion,
   swing; the same numbers from the c2o_core low-precision Sun distance over
   calendar 2027 (independent route: ephemeris instead of the conic formula).
   Also the values the simulator's hot/cold sets imply for S0 = 1367 W/m2.
2. Planck band fractions: share of a 5772 K blackbody (the Sun's effective
   temperature, IAU 2015 B3 nominal) below 0.3, 0.7, 2.5 and 4 um, and of a 290 K
   blackbody above 4 um; Wien peaks.  Check: the fraction function integrates
   to 1, and sigma T^4 recovered by numerical integration of the Planck law.
3. The Sun's blackbody-equivalent flux at 1 AU, sigma T_sun^4 (R_sun/AU)^2, as a
   check on S0.

Run:  python3 ch02_solar_spectrum.py
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.orbit import sun_distance  # noqa: E402
from c2o_core.constants import AU, R_SUN  # noqa: E402

S0 = 1361.0
E = 0.0167
H = 6.62607015e-34
C = 2.99792458e8
KB = 1.380649e-23
SIGMA = 5.670374419e-8
T_SUN = 5772.0
T_EARTH = 290.0

out: dict = {}

# 1. annual cycle -----------------------------------------------------------
peri = S0 / (1 - E) ** 2
aph = S0 / (1 + E) ** 2
out["solar_conic"] = {"S0": S0, "e": E, "perihelion": peri, "aphelion": aph,
                      "swing_pct_of_S0": 100 * (peri - aph) / S0,
                      "peri_pct_above": 100 * (peri / S0 - 1), "aph_pct_below": 100 * (1 - aph / S0),
                      "with_1367_perihelion": 1367 / (1 - E) ** 2, "with_1367_aphelion": 1367 / (1 + E) ** 2}

t0 = datetime(2027, 1, 1, tzinfo=timezone.utc)
days = np.arange(0, 365)
r = np.array([sun_distance(t0 + timedelta(days=int(d))) for d in days])
S = S0 * (float(AU) / r) ** 2
k_max, k_min = int(np.argmax(S)), int(np.argmin(S))
out["solar_ephemeris_2027"] = {
    "max_W_m2": float(S[k_max]), "max_date": (t0 + timedelta(days=k_max)).date().isoformat(),
    "min_W_m2": float(S[k_min]), "min_date": (t0 + timedelta(days=k_min)).date().isoformat(),
    "mean_W_m2": float(S.mean()), "days": days.tolist(), "S": S.tolist()}

# 2. Planck fractions -------------------------------------------------------


def planck(lam_m: np.ndarray, T: float) -> np.ndarray:
    """Spectral exitance M_lambda (W m^-2 m^-1)."""
    x = H * C / (lam_m * KB * T)
    with np.errstate(over="ignore"):
        return 2 * math.pi * H * C ** 2 / lam_m ** 5 / np.expm1(x)


lam = np.logspace(np.log10(0.05e-6), np.log10(1000e-6), 200001)


def frac_below(lam_cut_um: float, T: float) -> float:
    m = planck(lam, T)
    tot = np.trapezoid(m, lam)
    sel = lam <= lam_cut_um * 1e-6
    return float(np.trapezoid(m[sel], lam[sel]) / tot)


out["planck"] = {
    "sun_frac_below_um": {str(c): frac_below(c, T_SUN) for c in (0.3, 0.4, 0.7, 2.5, 4.0)},
    "earth_frac_above_4um": 1 - frac_below(4.0, T_EARTH),
    "earth_frac_below_2p5um": frac_below(2.5, T_EARTH),
    "wien_peak_sun_um": 2897.771955 / T_SUN, "wien_peak_earth_um": 2897.771955 / T_EARTH,
    "check_sigmaT4_sun_numeric": float(np.trapezoid(planck(lam, T_SUN), lam)),
    "check_sigmaT4_sun_exact": SIGMA * T_SUN ** 4,
}
out["sun_bb_flux_1AU"] = SIGMA * T_SUN ** 4 * (float(R_SUN) / float(AU)) ** 2

# spectra for the figure (normalised so the solar curve carries S0 at 1 AU)
lam_fig = np.logspace(np.log10(0.2e-6), np.log10(50e-6), 600)
sun_irr = planck(lam_fig, T_SUN) * (float(R_SUN) / float(AU)) ** 2 * S0 / out["sun_bb_flux_1AU"]
earth_exit = planck(lam_fig, T_EARTH)
out["fig"] = {"lam_um": (lam_fig * 1e6).tolist(), "sun_W_m2_um": (sun_irr * 1e-6).tolist(),
              "earth_W_m2_um": (earth_exit * 1e-6).tolist()}

if __name__ == "__main__":
    (HERE / "ch02_solar_spectrum.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    sc = out["solar_conic"]
    print(f"conic: peri {sc['perihelion']:.1f} aph {sc['aphelion']:.1f} swing {sc['swing_pct_of_S0']:.2f} % "
          f"(+{sc['peri_pct_above']:.2f}/-{sc['aph_pct_below']:.2f}); with 1367: {sc['with_1367_perihelion']:.1f} / "
          f"{sc['with_1367_aphelion']:.1f}")
    se = out["solar_ephemeris_2027"]
    print(f"ephemeris 2027: max {se['max_W_m2']:.1f} on {se['max_date']}, min {se['min_W_m2']:.1f} on "
          f"{se['min_date']}, mean {se['mean_W_m2']:.1f}")
    p = out["planck"]
    print("sun fraction below:", {k: round(v, 4) for k, v in p["sun_frac_below_um"].items()})
    print(f"earth above 4 um {p['earth_frac_above_4um']:.4f}; below 2.5 um {p['earth_frac_below_2p5um']:.2e};"
          f" Wien {p['wien_peak_sun_um']:.3f} / {p['wien_peak_earth_um']:.2f} um")
    print(f"sigmaT4 check {p['check_sigmaT4_sun_numeric']:.4e} vs {p['check_sigmaT4_sun_exact']:.4e};"
          f" BB flux at 1 AU {out['sun_bb_flux_1AU']:.1f} W/m2")
