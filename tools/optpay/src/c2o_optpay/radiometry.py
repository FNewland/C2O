"""Radiometry: signal electrons per pixel, the EMVA 1288 linear noise model, SNR, NEdL,
aggregation and saturation.

Units: spectral radiance L in W m^-3 sr^-1 (per metre of wavelength; see ``qty``),
wavelengths and pitches in m, times in s, signals in electrons (bare floats).

Signal (TOOL_MAP T15). For an extended scene of spectral radiance L seen through optics of
f-number N and in-band transmittance tau, the focal-plane irradiance is

    E = pi L_band tau / (4 N^2)          (paraxial, = etendue route A_ap (p/f)^2 / p^2)
    E = pi L_band tau / (1 + 4 N^2)      (exact cone of half-angle atan(1/2N), on axis)

and the photo-electrons in one pixel of pitch p during t_int are

    S = E p^2 t_int (lambda / h c) eta = pi L tau A_d t_int eta lambda dlambda / (4 N^2 h c)

with L_band = L dlambda for a top-hat band. ``signal_electrons(..., route="spectral")``
integrates L(lambda) tau(lambda) eta(lambda) lambda over the band numerically, which for flat
curves equals the top-hat value exactly (the integrand is linear in lambda).

Photons from irradiance follow EMVA 1288 Release 4.0 Linear Eq. 3/4:
mu_p = A E t_exp / (h c / lambda) = 50.34 A[um^2] t_exp[ms] lambda[um] E[uW/cm^2].

Noise (EMVA 1288 Release 4.0 Linear Eq. 21, written in electrons):

    SNR = S / sqrt(S + S_dark + sigma_read^2 + sigma_q^2),   sigma_q = K / sqrt(12)

with K the conversion gain in e-/DN (default full well / 2^bits). The absolute sensitivity
threshold is the signal where SNR = 1 (Eq. 26): S_min = 1/2 + sqrt(sigma_d^2 + 1/4) with
sigma_d^2 = sigma_read^2 + sigma_q^2 + S_dark; SNR_max = SNR at full well (Eq. 55 gives the
shot-noise limit sqrt(full well)); dynamic range = full well / S_min.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from ._core import constants

H = float(constants.H_PLANCK)
C = float(constants.C_LIGHT)


@dataclass(frozen=True)
class Detector:
    pitch_m: float
    n_px: int
    bits: int
    read_noise_e: float = 0.0
    full_well_e: float = float("inf")
    dark_e_per_s: float = 0.0
    gain_e_per_dn: float | None = None     # None -> full_well / 2^bits
    fill_factor: float = 1.0

    @property
    def gain(self) -> float:
        if self.gain_e_per_dn is not None:
            return self.gain_e_per_dn
        if not math.isfinite(self.full_well_e):
            return 0.0
        return self.full_well_e / 2 ** self.bits

    @property
    def quant_noise_e(self) -> float:
        return self.gain / math.sqrt(12.0)


@dataclass(frozen=True)
class Band:
    name: str
    centre_m: float
    width_m: float
    transmittance: float = 1.0
    qe: float = 1.0
    radiance: dict = field(default_factory=dict)       # level -> spectral radiance (SI)
    snr_spec: float | None = None
    snr_spec_cell_m: float | None = None
    snr_spec_level: str = "typ"
    spectral: dict | None = None    # {"wavelength_m": [...], "radiance": [...] SI,
    #                                  "transmittance": [...], "qe": [...]} (any may be absent)


# ----------------------------------------------------------------------------- signal
def photon_energy(wl_m: float) -> float:
    return H * C / wl_m


def photons_from_irradiance(e_w_m2: float, area_m2: float, t_s: float, wl_m: float) -> float:
    """EMVA 1288 Eq. 3: mean photons on area A in t_exp at irradiance E and wavelength lambda."""
    return area_m2 * e_w_m2 * t_s * wl_m / (H * C)


def image_irradiance(l_band_w_m2_sr: float, transmittance: float, f_number: float,
                     exact: bool = False) -> float:
    """Focal-plane irradiance from a band radiance, W/m^2 (paraxial or exact on-axis cone)."""
    k = (1.0 + 4.0 * f_number ** 2) if exact else 4.0 * f_number ** 2
    return math.pi * l_band_w_m2_sr * transmittance / k


def etendue_pixel(focal_m: float, f_number: float, pitch_m: float) -> float:
    """A_aperture x Omega_pixel, m^2 sr (object side, small angle)."""
    d = focal_m / f_number
    return math.pi * d * d / 4.0 * (pitch_m / focal_m) ** 2


def signal_electrons(l_spectral: float, band: Band, f_number: float, det: Detector, t_int_s: float,
                     route: str = "etendue", focal_m: float | None = None) -> float:
    """Photo-electrons per pixel for spectral radiance ``l_spectral`` (SI) in ``band``.

    route: ``etendue`` (A_ap Omega_px L_band tau; needs ``focal_m``; identical to the
    paraxial camera equation), ``paraxial`` (pi/4N^2), ``cone`` (pi/(1+4N^2)), or
    ``spectral`` (numerical integral over the band, paraxial cone; uses ``band.spectral``
    curves if given, else top-hat L, tau and QE across centre +/- width/2).
    """
    area = det.pitch_m ** 2 * det.fill_factor
    if route == "spectral":
        return _signal_spectral(l_spectral, band, f_number, area, t_int_s)
    l_band = l_spectral * band.width_m
    if route == "etendue":
        if focal_m is None:
            raise ValueError("route='etendue' needs focal_m")
        power = l_band * band.transmittance * etendue_pixel(focal_m, f_number, det.pitch_m)
        power *= det.fill_factor
    elif route in ("paraxial", "cone"):
        power = image_irradiance(l_band, band.transmittance, f_number, exact=route == "cone") * area
    else:
        raise ValueError(f"unknown route {route!r}")
    return power * t_int_s * band.centre_m / (H * C) * band.qe


def _signal_spectral(l_spectral, band: Band, f_number, area, t_int_s, n: int = 4001) -> float:
    sp = band.spectral or {}
    lo, hi = band.centre_m - band.width_m / 2.0, band.centre_m + band.width_m / 2.0
    if "wavelength_m" in sp:
        wl_tab = np.asarray(sp["wavelength_m"], float)
        lo, hi = float(wl_tab[0]), float(wl_tab[-1])
    wl = np.linspace(lo, hi, n)

    def curve(key, const):
        if key in sp:
            return np.interp(wl, np.asarray(sp["wavelength_m"], float), np.asarray(sp[key], float))
        return np.full_like(wl, const)

    integrand = (curve("radiance", l_spectral) * curve("transmittance", band.transmittance)
                 * curve("qe", band.qe) * wl)
    integral = float(np.sum((integrand[1:] + integrand[:-1]) * np.diff(wl)) / 2.0)
    return math.pi / (4.0 * f_number ** 2) * area * t_int_s * integral / (H * C)


# ----------------------------------------------------------------------------- noise
def noise_terms(signal_e: float, det: Detector, t_int_s: float) -> dict:
    return {"shot_e": math.sqrt(max(signal_e, 0.0)), "dark_shot_e": math.sqrt(det.dark_e_per_s * t_int_s),
            "read_e": det.read_noise_e, "quant_e": det.quant_noise_e}


def total_noise(signal_e: float, det: Detector, t_int_s: float) -> float:
    return math.sqrt(max(signal_e, 0.0) + det.dark_e_per_s * t_int_s + det.read_noise_e ** 2
                     + det.quant_noise_e ** 2)


def snr(signal_e: float, det: Detector, t_int_s: float) -> float:
    """EMVA 1288 linear SNR in electrons (Eq. 21)."""
    return signal_e / total_noise(signal_e, det, t_int_s)


def snr_aggregate(snr_px: float, n_samples: float) -> float:
    """SNR after averaging ``n`` samples with uncorrelated noise: SNR sqrt(n)."""
    return snr_px * math.sqrt(n_samples)


def n_aggregate(cell_m: float, gsd_m: float) -> float:
    """Number of samples in a square cell (not rounded): (cell / GSD)^2."""
    return (cell_m / gsd_m) ** 2


def nedl(l_spectral: float, snr_value: float) -> float:
    """Noise-equivalent spectral radiance at level L: L / SNR(L) (SI)."""
    return l_spectral / snr_value


def dark_noise_variance(det: Detector, t_int_s: float) -> float:
    return det.read_noise_e ** 2 + det.quant_noise_e ** 2 + det.dark_e_per_s * t_int_s


def threshold_electrons(det: Detector, t_int_s: float = 0.0) -> float:
    """Absolute sensitivity threshold in electrons (SNR = 1), EMVA 1288 Eq. 26 times eta."""
    return 0.5 + math.sqrt(dark_noise_variance(det, t_int_s) + 0.25)


def snr_max(det: Detector, t_int_s: float = 0.0) -> float:
    """SNR at full well with the dark terms included (-> sqrt(full well), EMVA Eq. 55)."""
    return snr(det.full_well_e, det, t_int_s)


def dynamic_range(det: Detector, t_int_s: float = 0.0) -> float:
    """Full well / absolute sensitivity threshold (EMVA 1288 Eq. 28, in electrons)."""
    return det.full_well_e / threshold_electrons(det, t_int_s)


def to_db20(x: float) -> float:
    return 20.0 * math.log10(x)


def saturation_radiance(responsivity_e_per_l: float, det: Detector) -> float:
    """Spectral radiance that fills the well, SI (responsivity = S / L at the dwell)."""
    return det.full_well_e / responsivity_e_per_l


def integration_for_fill(fill: float, l_spectral: float, responsivity_e_per_l_s: float,
                         det: Detector) -> float:
    """Integration time that puts radiance L at ``fill`` x full well, s."""
    return fill * det.full_well_e / (l_spectral * responsivity_e_per_l_s)


# ----------------------------------------------------------------------------- shipped data
def reference_radiances(name: str = "ioccg13_table4_1_subset") -> dict:
    """A shipped radiance table (after its SHA-256 is checked against data/MANIFEST.yaml).

    Returns ``{band_nm: {level: spectral radiance in SI, ..., "snr_spec_1km": value}}``.
    """
    from pathlib import Path

    import yaml
    from c2o_core.data import sha256_file

    d = Path(__file__).resolve().parent / "data"
    entry = yaml.safe_load((d / "MANIFEST.yaml").read_text(encoding="utf-8"))["tables"][name]
    path = d / entry["file"]
    if sha256_file(path) != entry["sha256"]:
        raise RuntimeError(f"{path.name}: SHA-256 does not match data/MANIFEST.yaml")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    from .qty import RADIANCE_UNITS
    k = RADIANCE_UNITS[doc["unit"]]
    return {int(b): {lv: (float(v) * k if lv != "snr_spec_1km" else float(v)) for lv, v in row.items()}
            for b, row in doc["bands"].items()}
