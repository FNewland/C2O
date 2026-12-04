"""Antenna patterns and the spacecraft-side antenna quantities of a link budget.

Patterns (power gain, linear, against the angle theta from the antenna axis or
boresight; the gain functions are normalised so the closed-form directivity
holds):

* ``short_dipole``: sin^2 theta, D = 1.5 (1.76 dBi);
* ``dipole(theta, length/lambda)``: thin centre-fed wire with a sinusoidal
  current, [cos(k l cos theta) - cos(k l)]^2 / sin^2 theta; half wave:
  D = 4 / Cin(2 pi) = 1.641 (2.15 dBi), R_r = 30 Cin(2 pi) = 73.1 ohm;
* ``hemisphere``: uniform over the forward hemisphere, D = 2 (3.01 dBi);
* ``cosq``: D0 cos^q theta in the forward hemisphere with D0 = 2 (q + 1), with an
  optional floor behind the ground plane (the S8 EOSAT1_EXTENSIONS E2 model);
* ``patch``: rectangular microstrip patch, closed-form design (Hammerstad
  fringing, Balanis ch. 14) and the two-slot (cavity, TM010) far field over an
  infinite ground plane.

Directivity is integrated numerically (route 1) and compared with the closed
form (route 2) in the tests. Attitude-dependent gain: a set of antennas with
body-frame boresights, combined by an RF switch (the best antenna) or an equal
splitter (power sum at -3.01 dB each, with the coherent envelope limits).
Also: pointing loss 12 (theta/theta_3dB)^2 dB, polarisation mismatch from two
axial ratios, mismatch loss from VSWR, effective aperture and dish gain.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Sequence

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import sici

from ._core import C_LIGHT

ETA0 = 376.730313412      # free-space impedance, ohm (CODATA 2018 mu0 c)


def db(x):
    return 10.0 * np.log10(x)


# ------------------------------------------------------------------ patterns
def short_dipole(theta):
    return 1.5 * np.sin(np.asarray(theta, dtype=float)) ** 2


def _dipole_f2(theta, l_over_lambda):
    th = np.asarray(theta, dtype=float)
    kl = math.pi * l_over_lambda              # k * (L/2)
    s = np.sin(th)
    with np.errstate(divide="ignore", invalid="ignore"):
        f = (np.cos(kl * np.cos(th)) - math.cos(kl)) / s
    return np.nan_to_num(f) ** 2


def dipole_integral(l_over_lambda: float) -> float:
    """I = int_0^pi F^2 sin(theta) d theta for a dipole of total length L = l_over_lambda * lambda."""
    return quad(lambda t: float(_dipole_f2(t, l_over_lambda)) * math.sin(t), 0, math.pi, limit=400)[0]


def dipole(theta, l_over_lambda: float = 0.5):
    """Power gain (lossless) of a thin dipole of total length L = l_over_lambda * lambda."""
    return 2.0 * _dipole_f2(theta, l_over_lambda) / dipole_integral(l_over_lambda)


def cin(x: float) -> float:
    """Cin(x) = int_0^x (1 - cos t)/t dt = gamma + ln x - Ci(x)."""
    return float(np.euler_gamma + math.log(x) - sici(x)[1])


def halfwave_directivity_closed() -> float:
    return 4.0 / cin(2 * math.pi)


def dipole_radiation_resistance(l_over_lambda: float = 0.5) -> float:
    """Radiation resistance (referred to the current maximum) R = eta0/(2 pi) * I."""
    return ETA0 / (2 * math.pi) * dipole_integral(l_over_lambda)


def dipole_input_resistance(l_over_lambda: float = 0.5) -> float:
    """Radiation resistance at the centre feed: R_max / sin^2(k L/2) (equal for a half-wave dipole)."""
    return dipole_radiation_resistance(l_over_lambda) / math.sin(math.pi * l_over_lambda) ** 2


def halfwave_resistance_closed() -> float:
    return ETA0 / (4 * math.pi) * cin(2 * math.pi)


def hemisphere(theta):
    th = np.asarray(theta, dtype=float)
    return np.where(th <= math.pi / 2, 2.0, 0.0)


def cosq_q(boresight_dbi: float) -> float:
    """Exponent q of a cos^q forward-hemisphere pattern with boresight directivity D0: q = D0/2 - 1."""
    return 10 ** (boresight_dbi / 10) / 2 - 1


def cosq(theta, q: float, floor_dbi: float | None = None):
    """D0 cos^q theta (D0 = 2(q+1)) in the forward hemisphere, ``floor_dbi`` elsewhere and as a floor."""
    th = np.asarray(theta, dtype=float)
    d0 = 2.0 * (q + 1.0)
    c = np.cos(th)
    g = np.where(c > 0, d0 * np.clip(c, 0, None) ** q, 0.0)
    if floor_dbi is not None:
        g = np.maximum(g, 10 ** (floor_dbi / 10))
    return g


def cosq_gain_dbi(theta, q: float, floor_dbi: float | None = None):
    with np.errstate(divide="ignore"):
        return 10 * np.log10(cosq(theta, q, floor_dbi))


def cosq_angle_for_gain(g_dbi: float, q: float) -> float:
    """Angle off boresight (rad) where the cos^q pattern falls to ``g_dbi``."""
    d0 = 2.0 * (q + 1.0)
    return math.acos((10 ** (g_dbi / 10) / d0) ** (1.0 / q))


def cosq_hpbw(q: float) -> float:
    return 2 * math.acos(0.5 ** (1.0 / q))


def directivity(pattern: Callable[[np.ndarray], np.ndarray], n: int = 200001) -> float:
    """Numerical directivity 4 pi U_max / P_rad of an axisymmetric pattern U(theta) (route 1)."""
    th = np.linspace(0.0, math.pi, n)
    u = pattern(th)
    prad = 2 * math.pi * np.trapezoid(u * np.sin(th), th)
    return float(4 * math.pi * np.max(u) / prad)


def hpbw_numeric(pattern: Callable[[np.ndarray], np.ndarray], n: int = 200001) -> float:
    """Full half-power beamwidth about the maximum of an axisymmetric pattern (rad)."""
    th = np.linspace(0.0, math.pi, n)
    u = pattern(th)
    k = int(np.argmax(u))
    half = u[k] / 2
    hi = k + int(np.argmax(u[k:] < half))
    lo = k - int(np.argmax(u[k::-1] < half)) if k > 0 else None
    w_hi = th[hi] - th[k]
    w_lo = th[k] - th[lo] if lo is not None and u[lo] < half else w_hi
    return float(w_hi + w_lo)


# ------------------------------------------------------------------ microstrip patch
@dataclass(frozen=True)
class PatchDesign:
    freq_hz: float
    eps_r: float
    h_m: float
    width_m: float
    eps_eff: float
    delta_l_m: float
    length_m: float

    def as_dict(self) -> dict:
        return {"freq_hz": self.freq_hz, "eps_r": self.eps_r, "h_mm": self.h_m * 1e3,
                "width_mm": self.width_m * 1e3, "eps_eff": self.eps_eff,
                "delta_l_mm": self.delta_l_m * 1e3, "length_mm": self.length_m * 1e3,
                "length_eff_mm": (self.length_m + 2 * self.delta_l_m) * 1e3}


def patch_eps_eff(w_m: float, eps_r: float, h_m: float) -> float:
    return (eps_r + 1) / 2 + (eps_r - 1) / 2 * (1 + 12 * h_m / w_m) ** -0.5


def patch_delta_l(w_m: float, eps_eff: float, h_m: float) -> float:
    return 0.412 * h_m * ((eps_eff + 0.3) * (w_m / h_m + 0.264)) / ((eps_eff - 0.258) * (w_m / h_m + 0.8))


def patch_design(freq_hz: float, eps_r: float, h_m: float, width_m: float | None = None) -> PatchDesign:
    """Rectangular patch for the TM010 mode at ``freq_hz`` (Balanis, Antenna Theory, ch. 14
    design procedure: W for efficient radiation, Hammerstad fringing extension)."""
    w = width_m if width_m is not None else C_LIGHT / (2 * freq_hz) * math.sqrt(2 / (eps_r + 1))
    ee = patch_eps_eff(w, eps_r, h_m)
    dl = patch_delta_l(w, ee, h_m)
    length = C_LIGHT / (2 * freq_hz * math.sqrt(ee)) - 2 * dl
    return PatchDesign(freq_hz, eps_r, h_m, w, ee, dl, length)


def patch_resonance(width_m: float, length_m: float, eps_r: float, h_m: float) -> float:
    """Second route for the resonant frequency of a given W x L: f = c / (2 (L + 2 dL) sqrt(eps_eff))."""
    ee = patch_eps_eff(width_m, eps_r, h_m)
    return C_LIGHT / (2 * (length_m + 2 * patch_delta_l(width_m, ee, h_m)) * math.sqrt(ee))


def patch_two_slot_pattern(width_m: float, length_m: float, eps_r: float, h_m: float, freq_hz: float,
                           n_theta: int = 901, n_phi: int = 721):
    """Two-slot (cavity TM010) far field over an infinite ground plane.

    Returns (theta, phi, D) with D the directivity on the forward-hemisphere
    grid (theta from the patch normal, phi from the resonant-length axis x;
    phi = 0 is the E-plane, phi = 90 deg the H-plane).
    """
    k0 = 2 * math.pi * freq_hz / C_LIGHT
    ee = patch_eps_eff(width_m, eps_r, h_m)
    le = length_m + 2 * patch_delta_l(width_m, ee, h_m)
    th = np.linspace(0, math.pi / 2, n_theta)
    ph = np.linspace(0, 2 * math.pi, n_phi)
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    sinc = lambda a: np.sinc(a / np.pi)
    slot = sinc(k0 * width_m / 2 * np.sin(TH) * np.sin(PH)) * sinc(k0 * h_m / 2 * np.sin(TH) * np.cos(PH))
    af = np.cos(k0 * le / 2 * np.sin(TH) * np.cos(PH))
    e_th = slot * af * np.cos(PH)
    e_ph = -slot * af * np.cos(TH) * np.sin(PH)
    u = e_th ** 2 + e_ph ** 2
    # trapezoid over theta and phi (periodic in phi)
    p = np.trapezoid(np.trapezoid(u * np.sin(TH), ph, axis=1), th)
    return th, ph, 4 * math.pi * u / p


def patch_summary(width_m, length_m, eps_r, h_m, freq_hz) -> dict:
    th, ph, d = patch_two_slot_pattern(width_m, length_m, eps_r, h_m, freq_hz)
    i_h = int(np.argmin(abs(ph - math.pi / 2)))
    de, dh = d[:, 0], d[:, i_h]
    half = lambda g: 2 * math.degrees(float(np.interp(0.5, (g / g[0])[::-1], th[::-1])))
    return {"directivity_dbi": float(10 * np.log10(d.max())), "hpbw_e_deg": half(de),
            "hpbw_h_deg": half(dh), "boresight_dbi": float(10 * np.log10(d[0, 0]))}


# ------------------------------------------------------------------ link-budget antenna terms
def pointing_loss_db(offset_rad, hpbw_rad):
    """Gaussian-beam pointing loss 12 (theta / theta_3dB)^2 dB (3 dB at theta = theta_3dB / 2)."""
    return 12.0 * (np.asarray(offset_rad, dtype=float) / hpbw_rad) ** 2


def polarisation_loss_db(ar1_db: float, ar2_db: float, same_sense: bool = True, dtau_rad: float = 0.0) -> float:
    """Mismatch loss between two elliptical polarisations of axial ratios ``ar1_db``, ``ar2_db``
    (math.inf for linear), senses equal or opposite, major axes ``dtau_rad`` apart."""
    def r(ar_db):
        return math.inf if math.isinf(ar_db) else 10 ** (ar_db / 20)
    r1, r2 = r(ar1_db), r(ar2_db)
    s = 1 if same_sense else -1

    def term(rr):   # (r^2 - 1)/(r^2 + 1) and 2r/(r^2 + 1), with the linear limit
        return (1.0, 0.0) if math.isinf(rr) else ((rr * rr - 1) / (rr * rr + 1), 2 * rr / (rr * rr + 1))
    a1, b1 = term(r1)
    a2, b2 = term(r2)
    plf = 0.5 * (1 + s * b1 * b2 + a1 * a2 * math.cos(2 * dtau_rad))
    return -10 * math.log10(max(plf, 1e-300))


def polarisation_loss_jones(ar1_db: float, ar2_db: float, same_sense: bool = True, dtau_rad: float = 0.0) -> float:
    """Second route: |<e_rx, e_tx>|^2 with unit Jones vectors."""
    def jones(ar_db, sense, tau):
        if math.isinf(ar_db):
            e = np.array([1.0, 0.0], dtype=complex)
        else:
            rr = 10 ** (ar_db / 20)
            e = np.array([rr, 1j * sense], dtype=complex) / math.sqrt(rr * rr + 1)
        c, s = math.cos(tau), math.sin(tau)
        return np.array([[c, -s], [s, c]]) @ e
    e1 = jones(ar1_db, 1, 0.0)
    e2 = jones(ar2_db, 1 if same_sense else -1, dtau_rad)
    return -10 * math.log10(max(abs(np.vdot(e2, e1)) ** 2, 1e-300))


def mismatch_loss_db(vswr: float) -> float:
    g = (vswr - 1) / (vswr + 1)
    return -10 * math.log10(1 - g * g)


def return_loss_db(vswr: float) -> float:
    return -20 * math.log10((vswr - 1) / (vswr + 1))


def vswr_for_mismatch_loss(loss_db: float) -> float:
    g = math.sqrt(1 - 10 ** (-loss_db / 10))
    return (1 + g) / (1 - g)


def effective_aperture_m2(gain_dbi: float, freq_hz: float) -> float:
    lam = C_LIGHT / freq_hz
    return lam * lam * 10 ** (gain_dbi / 10) / (4 * math.pi)


def dish_gain_dbi(diameter_m: float, freq_hz: float, efficiency: float = 0.55) -> float:
    return 10 * math.log10(efficiency * (math.pi * diameter_m * freq_hz / C_LIGHT) ** 2)


def dish_hpbw_rad(diameter_m: float, freq_hz: float, k_deg: float = 70.0) -> float:
    """theta_3dB ~ k lambda / D (k ~ 70 deg for a typical illumination taper)."""
    return math.radians(k_deg * C_LIGHT / freq_hz / diameter_m)


# ------------------------------------------------------------------ antennas on a body
@dataclass(frozen=True)
class BodyAntenna:
    name: str
    boresight: tuple[float, float, float]
    gain_fn: Callable[[np.ndarray], np.ndarray]   # linear gain vs angle from boresight

    def gain_lin(self, dirs: np.ndarray) -> np.ndarray:
        b = np.asarray(self.boresight, dtype=float)
        b = b / np.linalg.norm(b)
        c = np.clip(np.asarray(dirs, dtype=float) @ b, -1.0, 1.0)
        return self.gain_fn(np.arccos(c))


def combined_gain_dbi(antennas: Sequence[BodyAntenna], dirs: np.ndarray, combine: str = "switch") -> np.ndarray:
    """Gain toward unit direction(s) ``dirs`` (N x 3, body frame).

    ``switch``: the best single antenna (an RF switch selected by attitude).
    ``splitter``: equal power split, power sum (the mean over relative phase);
    the coherent envelope limits come from :func:`splitter_envelope_dbi`.
    """
    g = np.array([a.gain_lin(dirs) for a in antennas])
    if combine == "switch":
        return 10 * np.log10(np.max(g, axis=0))
    if combine == "splitter":
        return 10 * np.log10(np.sum(g, axis=0) / len(antennas))
    raise ValueError("combine is 'switch' or 'splitter'")


def splitter_envelope_dbi(antennas: Sequence[BodyAntenna], dirs: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(max, min) of the coherent sum of an equal split over the relative phase."""
    a = np.array([np.sqrt(x.gain_lin(dirs) / len(antennas)) for x in antennas])
    amax = np.sum(a, axis=0)
    amin = np.abs(2 * np.max(a, axis=0) - amax) if len(antennas) == 2 else np.zeros_like(amax)
    with np.errstate(divide="ignore"):
        return 20 * np.log10(amax), 20 * np.log10(np.maximum(amin, 1e-12))


def sphere_statistics(gain_dbi_of_theta: Callable[[np.ndarray], np.ndarray], thresholds_dbi: Sequence[float],
                      n: int = 3601) -> dict:
    """Area-weighted statistics over the sphere of an axisymmetric gain (theta from +Z)."""
    th = np.linspace(0, math.pi, n)
    w = np.sin(th)
    w = w / w.sum()
    g = gain_dbi_of_theta(th)
    out = {"min_gain_dbi": float(g.min()), "theta_at_min_deg": float(math.degrees(th[int(np.argmin(g))])),
           "mean_gain_lin": float(np.sum(w * 10 ** (g / 10)))}
    out["fraction_below"] = {float(t): float(w[g < t].sum()) for t in thresholds_dbi}
    return out


def nadir_direction(eta_rad, azimuth_rad=0.0) -> np.ndarray:
    """Body-frame unit vector at nadir angle ``eta`` from -Z (the EOSAT-1 nadir face), toward azimuth."""
    eta = np.atleast_1d(np.asarray(eta_rad, dtype=float))
    az = np.broadcast_to(np.asarray(azimuth_rad, dtype=float), eta.shape)
    return np.stack([np.sin(eta) * np.cos(az), np.sin(eta) * np.sin(az), -np.cos(eta)], axis=-1)


def gain_of_kind(kind: str, **p) -> Callable[[np.ndarray], np.ndarray]:
    """Linear gain function of angle from the antenna axis for a pattern ``kind``."""
    k = kind.lower()
    if k == "cosq":
        q = p["q"] if "q" in p else cosq_q(p["boresight_dbi"])
        return lambda th: cosq(th, q, p.get("floor_dbi"))
    if k == "hemisphere":
        return hemisphere
    if k == "short_dipole":
        return short_dipole
    if k == "dipole":
        lol = p.get("length_over_lambda", 0.5)
        return lambda th: dipole(th, lol)
    if k == "isotropic":
        g = 10 ** (p.get("gain_dbi", 0.0) / 10)
        return lambda th: np.full_like(np.asarray(th, dtype=float), g)
    raise ValueError(f"unknown pattern kind {kind!r}")


def find_angle(fn: Callable[[float], float], level: float, lo: float, hi: float) -> float:
    return brentq(lambda a: fn(a) - level, lo, hi)
