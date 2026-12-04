#!/usr/bin/env python3
"""P1 Optical Payloads, chapters 9-11 -- shared EOSAT-1 instrument model.

Importable helper used by the ch09_*, ch10_* and ch11_* analysis scripts so
that the three chapters use one radiometric model, identical to
analysis/00_baseline_check.py (H1-H3).  Config values are read from
sim/configs/eosat1/; values EOSAT-1 does not define come from
EOSAT1_EXTENSIONS.md (X-02, X-04, X-05, X-06, X-07).

Run directly to print a self-check against 00_baseline_check.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

H_PLANCK = 6.62607015e-34
C_LIGHT = 2.99792458e8
K_BOLTZ = 1.380649e-23
MU_KM3_S2 = 398600.4418


def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


payload = load("subsystems/payload.yaml")
mission = load("mission.yaml")
orbit = load("orbit.yaml")
ttc = load("subsystems/ttc.yaml")
aocs = load("subsystems/aocs.yaml")

N_PX = int(payload["pixels_across_track"])
PITCH_M = float(payload["pixel_pitch_um"]) * 1e-6
F_M = float(payload["focal_length_mm"]) * 1e-3
BITS = int(payload["bits_per_pixel"])
LINE_RATE_CFG = float(payload["line_rate_hz"])
IMAGE_MB_CFG = float(payload["image_size_mb"])
STORE_MB = float(payload["total_storage_mb"])
BANDS = list(mission["payload"]["bands"])
ALT_KM = float(orbit["altitude_km"])
RE_KM = float(orbit["earth_radius_km"])
INC_DEG = float(orbit["inclination_deg"])
REV_PER_DAY = float(orbit["tle_line2"].split()[7])
HIGH_BPS = max(t["bps"] for t in ttc["tm_rate_tiers"])
DOWNLINK_EFF = 0.8                       # mission planner protocol allowance (O1 Ch. 8)
DEFAULT_LINES = 2048                     # PAYLOAD_CAPTURE default (manual 06)
DEFAULT_TINT_S = 2.0e-3                  # PAYLOAD_SET_INTEGRATION_TIME default (manual 06)

# Extensions (EOSAT1_EXTENSIONS.md)
F_NUMBER = 2.8                                            # X-02
TAU = {443: 0.65, 560: 0.72, 665: 0.72, 865: 0.70}        # X-05
QE = {443: 0.45, 560: 0.60, 665: 0.58, 865: 0.30}         # X-04
READ_E = 25.0                                             # X-04
FULL_WELL_E = 40000.0                                     # X-04
DARK_E_S = 200.0                                          # X-04 (at -15 C)
DLAMBDA = {443: 20.0, 560: 35.0, 665: 30.0, 865: 40.0}    # X-06 (manual 06 2.1)
T_INT_S = 1.0 / LINE_RATE_CFG                             # X-07 nominal = 4.098 ms

# IOCCG-13 Table 4.1 (W m-2 um-1 sr-1); 560 nm uses the 555 nm entry
LTYP = {443: 70.2, 560: 33.9, 665: 16.0, 865: 4.5}
LMAX = {443: 664.0, 560: 643.0, 665: 536.0, 865: 333.0}
LMIN = {443: 42.0, 560: 19.0, 665: 10.0, 865: 2.2}
LHIGH = {443: 101.0, 560: 52.0, 665: 38.0, 865: 16.0}
SNR_SPEC_1KM = {443: 1000, 560: 1000, 665: 1000, 865: 600}

GSD_M = ALT_KM * 1e3 * PITCH_M / F_M
GAIN_E_PER_DN = FULL_WELL_E / 2 ** BITS                   # 9.77 e-/DN
Q_NOISE_E = GAIN_E_PER_DN / math.sqrt(12)


def electrons(L_um: float, band: int, tint: float = T_INT_S, fnum: float = F_NUMBER) -> float:
    """Signal electrons per pixel for in-band spectral radiance L (W m-2 um-1 sr-1).

    Etendue route, identical to 00_baseline_check.py.
    """
    L_band = L_um * DLAMBDA[band] * 1e-3
    D = F_M / fnum
    A_ap = math.pi * D ** 2 / 4
    omega_px = (PITCH_M / F_M) ** 2
    P = L_band * TAU[band] * A_ap * omega_px
    return P * tint * band * 1e-9 / (H_PLANCK * C_LIGHT) * QE[band]


def noise_e(S: float, tint: float = T_INT_S) -> float:
    return math.sqrt(S + DARK_E_S * tint + READ_E ** 2 + Q_NOISE_E ** 2)


def snr(S: float, tint: float = T_INT_S) -> float:
    return S / noise_e(S, tint)


def snr_at(L_um: float, band: int, tint: float = T_INT_S, n_agg: float = 1.0) -> float:
    S = electrons(L_um, band, tint)
    return snr(S, tint) * math.sqrt(n_agg)


def n_pixels(size_m: float) -> float:
    """Pixels in a square aggregate of side size_m (as H3: (size/GSD)^2)."""
    return (size_m / GSD_M) ** 2


def ground_speed_km_s() -> float:
    r = RE_KM + ALT_KM
    return math.sqrt(MU_KM3_S2 / r) * RE_KM / r


def planck_solar_irradiance(lam_nm: float, T: float = 5772.0) -> float:
    """Top-of-atmosphere solar spectral irradiance at 1 au, W m-2 um-1, for a
    blackbody Sun of effective temperature T (5772 K, IAU 2015 nominal value).

    ASSUMPTION (stated in the text): a blackbody Sun.  Used only for band
    RATIOS of irradiance; a measured reference spectrum would replace it.
    """
    lam = lam_nm * 1e-9
    R_SUN = 6.957e8          # m, IAU 2015 nominal solar radius
    AU = 1.495978707e11      # m
    B = 2 * H_PLANCK * C_LIGHT ** 2 / lam ** 5 / (math.exp(H_PLANCK * C_LIGHT / (lam * K_BOLTZ * T)) - 1)
    return math.pi * B * (R_SUN / AU) ** 2 * 1e-6   # per um


if __name__ == "__main__":
    base = json.loads((HERE / "00_baseline_check.json").read_text(encoding="utf-8"))
    print(f"GSD {GSD_M:.2f} m (H1 {base['H1']['gsd_m']:.2f}); t_int {T_INT_S*1e3:.3f} ms; gain {GAIN_E_PER_DN:.2f} e-/DN")
    for b in BANDS:
        S = electrons(LTYP[b], b)
        ref = base["H3"]["bands"][str(b)]
        print(f"{b} nm: S {S:.0f} (H3 {ref['signal_e']:.0f}); SNR {snr(S):.1f} (H3 {ref['snr_full']:.1f})")
    tot = sum(planck_solar_irradiance(l) * 1e-3 for l in range(200, 100001))  # crude check of the integral
    print(f"Planck Sun total irradiance (200 nm-100 um, 1 nm steps): {tot:.0f} W m-2")
    for b in BANDS:
        print(f"F0_planck({b}) = {planck_solar_irradiance(b):.0f} W m-2 um-1")
