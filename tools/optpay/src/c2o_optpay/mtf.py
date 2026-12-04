"""Modulation transfer function budget.

Spatial frequency ``nu`` in the focal plane is in cycles/m; most component functions also
accept a frequency in cycles per pixel (``nu_px = nu p``), the form the book uses. The
detector Nyquist frequency is 1/(2p) (0.5 cycles/pixel).

Components (each is a closed form; the tests check each by an independent numerical route):

* diffraction, circular unobscured pupil: (2/pi)(acos s - s sqrt(1 - s^2)), s = nu lambda N
  (cut-off 1/(lambda N)); ``diffraction_numeric`` is the normalised autocorrelation of a
  sampled pupil, the independent route;
* detector footprint (square, width a = p sqrt(fill)): sinc(a nu);
* linear smear of d pixels during the integration: sinc(d nu_px);
* Gaussian random jitter of sigma pixels rms: exp(-2 pi^2 sigma^2 nu_px^2);
* sinusoidal jitter of amplitude a pixels, many periods per dwell: J0(2 pi a nu_px);
* residual aberration and fabrication: a Gaussian through a stated value at Nyquist (an
  allocation, not a model: P1 assumption A-01).

``numpy.sinc(x) = sin(pi x) / (pi x)``.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import special

NYQUIST_PX = 0.5


def nyquist(pitch_m: float) -> float:
    """Detector Nyquist frequency, cycles/m."""
    return 1.0 / (2.0 * pitch_m)


def cutoff(wl_m: float, f_number: float) -> float:
    """Diffraction cut-off frequency of a circular pupil, cycles/m."""
    return 1.0 / (wl_m * f_number)


def diffraction(nu, wl_m: float, f_number: float):
    """Diffraction MTF of a circular unobscured pupil at focal-plane frequency nu (cycles/m)."""
    s = np.clip(np.asarray(nu, float) * wl_m * f_number, 0.0, 1.0)
    out = 2.0 / np.pi * (np.arccos(s) - s * np.sqrt(1.0 - s * s))
    return float(out) if np.ndim(out) == 0 else out


def diffraction_s(s):
    """Diffraction MTF at normalised frequency s = nu / cut-off."""
    return diffraction(s, 1.0, 1.0)


def diffraction_numeric(nu: float, wl_m: float, f_number: float, n: int = 1024) -> float:
    """Diffraction MTF as the overlap area of two sampled unit-radius pupils shifted by 2 s."""
    s = nu * wl_m * f_number
    if s >= 1.0:
        return 0.0
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    pupil = (x * x + y * y) <= 1.0
    shifted = ((x - 2.0 * s) ** 2 + y * y) <= 1.0
    return float(np.logical_and(pupil, shifted).sum() / pupil.sum())


def airy_diameter(wl_m: float, f_number: float) -> float:
    """Diameter of the Airy disc to the first dark ring, m: 2.44 lambda N."""
    return 2.0 * 1.21966989 * wl_m * f_number


def detector(nu_px, fill_factor: float = 1.0):
    """Square pixel aperture MTF at nu_px cycles/pixel."""
    out = np.sinc(np.asarray(nu_px, float) * math.sqrt(fill_factor))
    return float(out) if np.ndim(out) == 0 else out


def smear(nu_px, smear_px: float):
    """Linear image motion of ``smear_px`` pixels during the integration."""
    out = np.sinc(np.asarray(nu_px, float) * smear_px)
    return float(out) if np.ndim(out) == 0 else out


def jitter(nu_px, sigma_px: float):
    """Gaussian random line-of-sight jitter of ``sigma_px`` pixels rms within the dwell."""
    out = np.exp(-2.0 * math.pi ** 2 * sigma_px ** 2 * np.asarray(nu_px, float) ** 2)
    return float(out) if np.ndim(out) == 0 else out


def jitter_sine(nu_px, amplitude_px: float):
    """Sinusoidal jitter, high-frequency limit (many periods per dwell): J0(2 pi a nu)."""
    out = special.j0(2.0 * math.pi * amplitude_px * np.asarray(nu_px, float))
    return float(out) if np.ndim(out) == 0 else out


def aberration(nu_px, value_at_nyquist: float):
    """Gaussian residual-aberration MTF passing through ``value_at_nyquist`` at 0.5 cy/px."""
    if not 0.0 < value_at_nyquist <= 1.0:
        raise ValueError("aberration MTF at Nyquist must be in (0, 1]")
    k = -math.log(value_at_nyquist) / NYQUIST_PX ** 2
    out = np.exp(-k * np.asarray(nu_px, float) ** 2)
    return float(out) if np.ndim(out) == 0 else out


def sigma_for_jitter_mtf(target: float, nu_px: float = NYQUIST_PX) -> float:
    """Jitter rms (pixels) that gives MTF ``target`` at ``nu_px``."""
    return math.sqrt(-math.log(target) / (2.0 * math.pi ** 2 * nu_px ** 2))


def smear_for_mtf(target: float, nu_px: float = NYQUIST_PX) -> float:
    """Smear (pixels) whose sinc MTF equals ``target`` at ``nu_px`` (first lobe)."""
    lo, hi = 0.0, 1.0 / nu_px
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if smear(nu_px, mid) > target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def system(nu_px, wl_m: float, f_number: float, pitch_m: float, *, smear_px: float = 0.0,
           jitter_px: float = 0.0, aberration_nyq: float = 1.0, fill_factor: float = 1.0,
           sine_jitter_px: float = 0.0) -> dict:
    """Component and system MTF across track (no smear) and along track (with smear)."""
    nu_px = np.asarray(nu_px, float)
    comp = {"diffraction": diffraction(nu_px / pitch_m, wl_m, f_number),
            "aberration": aberration(nu_px, aberration_nyq),
            "detector": detector(nu_px, fill_factor),
            "jitter": jitter(nu_px, jitter_px),
            "jitter_sine": jitter_sine(nu_px, sine_jitter_px),
            "smear": smear(nu_px, smear_px)}
    across = comp["diffraction"] * comp["aberration"] * comp["detector"] * comp["jitter"] * comp["jitter_sine"]
    comp["across"] = across
    comp["along"] = across * comp["smear"]
    return comp
