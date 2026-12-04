"""Single-event effect rates from a device cross-section curve, and EDAC scrubbing.

Heavy ions (ECSS-E-HB-10-12A eq. 16, thin sensitive volume; the thin-RPP limit
of ECSS-E-ST-10-12C 9.5.2): an ion of LET L crossing at angle theta deposits as
an ion of L / cos(theta) at normal incidence, so for an omnidirectional
differential LET flux dPhi/dL the rate per bit is

    R = int dPhi/dL  int_0^1 sigma(L / mu) mu dmu  dL

(the factor mu with the 0..1 range normalises an isotropic flux crossing a
plane; a step cross section s0 above L0 gives R = s0/2 min(1, (L/L0)^2) per
unit flux, the closed form used as a check).

Protons (ECSS-E-ST-10-12C 9.5.3a.2): R = int dPhi/dE sigma_p(E') dE, where E'
is the energy left after the shield (mean over sector rays).

Cross sections are four-parameter Weibull curves
sigma(x) = s_sat (1 - exp(-((x - x0)/W)^s)) for x > x0.

EDAC: a codeword is lost when two or more upsets land in it between scrubs;
expected uncorrectable words per year U = lam^2 T Y / (2 W) (Poisson pairs,
lam T << W), checked in the tests by Monte Carlo.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .spectra import Spectrum
from .stopping import table

DAY_S = 86400.0
YEAR_S = 365.25 * DAY_S


@dataclass(frozen=True)
class Weibull:
    sat: float      # saturated cross section, cm2 (per bit or per device)
    x0: float       # threshold (LET MeV cm2/mg, or energy MeV for protons)
    w: float        # width, same unit as x0
    s: float        # shape

    def __call__(self, x):
        x = np.asarray(x, float)
        return np.where(x > self.x0,
                        self.sat * (1 - np.exp(-(np.clip(x - self.x0, 0, None) / self.w) ** self.s)), 0.0)

    @classmethod
    def from_dict(cls, d: dict) -> "Weibull":
        keys = {"sigma_sat_cm2": "sat", "sat": "sat", "L0": "x0", "E0_MeV": "x0", "x0": "x0",
                "W": "w", "w": "w", "s": "s"}
        kw = {}
        for k, v in d.items():
            if k not in keys:
                raise KeyError(f"Weibull: unknown key {k!r} (use sigma_sat_cm2, L0 or E0_MeV, W, s)")
            kw[keys[k]] = float(v)
        return cls(**kw)


def weibull_fit(x, sigma, p0=(-9.0, 1.0, 10.0, 1.5), bounds=((-12, 0.0, 1.0, 0.5), (-6, 1.75, 100, 5))):
    """Least-squares Weibull fit in log(sigma) (books/D3 Ch. 7 method).
    ``p0``/``bounds`` are (log10 sat, x0, W, s). Returns a :class:`Weibull`."""
    from scipy.optimize import curve_fit
    f = lambda L, a, b, c, e: np.log(Weibull(10 ** a, b, c, e)(L) + 1e-30)  # noqa: E731
    popt, _ = curve_fit(f, np.asarray(x, float), np.log(np.asarray(sigma, float)), p0=p0, bounds=bounds)
    return Weibull(10 ** popt[0], popt[1], popt[2], popt[3])


@dataclass
class LetSpectrum:
    """Omnidirectional LET flux in bins: centres ``L`` (MeV cm2/mg) and flux per
    bin ``dphi`` (cm^-2 s^-1)."""
    L: np.ndarray
    dphi: np.ndarray
    label: str = ""

    @classmethod
    def from_integral(cls, L, F_gt_L, assign: str = "mid", label: str = "") -> "LetSpectrum":
        """From an integral spectrum F(>L). ``assign="mid"`` puts the flux between
        two points at their geometric mean (smooth spectra such as CREME96 tables);
        ``"point"`` puts F_i - F_(i+1) at L_i (exact when the table was built as the
        reverse cumulative sum of a histogram at bin centres)."""
        L, F = np.asarray(L, float), np.asarray(F_gt_L, float)
        if assign == "point":
            return cls(L, np.append(F[:-1] - F[1:], F[-1]), label)
        if assign == "mid":
            return cls(np.sqrt(L[1:] * L[:-1]), F[:-1] - F[1:], label)
        raise ValueError("assign is 'mid' or 'point'")

    def integral(self, L) -> float:
        return float(self.dphi[self.L > L].sum())


def heavy_ion_rate(let: LetSpectrum, sigma, nmu: int = 400) -> float:
    """Upset rate (s^-1 per unit of sigma: per bit or per device) for an
    omnidirectional LET flux and a cross section sigma(LET)."""
    mu = (np.arange(nmu) + 0.5) / nmu
    seff = np.array([np.mean(sigma(L / mu) * mu) for L in let.L])
    return float(np.sum(let.dphi * seff))


def step_rate_closed_form(L: float, L0: float, s0: float = 1.0) -> float:
    """Thin-plate rate per unit omnidirectional flux for a step cross section."""
    return s0 / 2 * min(1.0, (L / L0) ** 2)


def shielded_proton_sigma(E, sigma_p, shield_g_cm2) -> np.ndarray:
    """Effective proton cross section at outside energy E: mean over shield rays of
    sigma_p at the residual energy (Al, CSDA)."""
    pAl = table("pstar", "Al")
    E = np.asarray(E, float)
    acc = np.zeros_like(E)
    rays = np.atleast_1d(np.asarray(shield_g_cm2, float))
    for x in rays:
        acc += sigma_p(pAl.residual(E, x))
    return acc / len(rays)


def proton_rate(spectrum: Spectrum, sigma_p, shield_g_cm2) -> float:
    """Proton SEE rate (s^-1 per unit sigma) for an orbit-average flux spectrum
    behind a set of shield areal densities (sector rays or one thickness)."""
    if spectrum.kind != "flux":
        raise ValueError("give an orbit-average flux spectrum (per second)")
    Eg, dF, _ = spectrum.differential()
    return float(np.trapezoid(dF * shielded_proton_sigma(Eg, sigma_p, shield_g_cm2), Eg))


def sample_rays(sig, n: int, seed: int) -> np.ndarray:
    """``n`` sector rays drawn without replacement (numpy default_rng(seed)); the
    seed is recorded in the result (TOOL_MAP principle 12)."""
    return np.random.default_rng(seed).choice(np.asarray(sig), n, replace=False)


def p_at_least_one(rate_per_s: float, t_s: float) -> float:
    return 1.0 - math.exp(-rate_per_s * t_s)


# ------------------------------------------------------------------ EDAC
def uncorrectable_per_year(lam_per_s: float, scrub_s: float, words: int) -> float:
    """Expected uncorrectable codewords per year, upset rate lam over the whole memory."""
    return lam_per_s ** 2 * scrub_s * YEAR_S / (2 * words)


def uncorrectable_no_scrub(lam_per_s: float, t_s: float, words: int) -> float:
    return (lam_per_s * t_s) ** 2 / (2 * words)


def scrub_period_for(target_per_year: float, lam_per_s: float, words: int) -> float:
    """Longest scrub period (s) that keeps U below ``target_per_year``."""
    return 2 * words * target_per_year / (lam_per_s ** 2 * YEAR_S)


def edac_monte_carlo(lam_per_s: float, scrub_s: float, words: int, trials: int, seed: int) -> float:
    """Mean number of codewords with >= 2 upsets in one scrub interval."""
    rng = np.random.default_rng(seed)
    tot = 0
    for _ in range(trials):
        n = rng.poisson(lam_per_s * scrub_s)
        w = rng.integers(0, words, n)
        _, c = np.unique(w, return_counts=True)
        tot += int(np.sum(c >= 2))
    return tot / trials
