"""Orbital debris flux: the NASA-90 screening model, imported model tables and a
particle-in-a-box check.

Two flux conventions appear in the literature and are kept apart here:

* **tumbling-plate flux** F_t: impacts per m^2 of a randomly tumbling one-sided
  plate (NASA-90, Grün, ECSS Annex J "randomly oriented plate");
* **stream-normal (cross-sectional) flux** F_n = 4 F_t: impacts per m^2 of
  area normal to the arrival direction. ORDEM 3.x SIZEFLUX_SC.OUT ("average
  impact cross-sectional area flux") is of this kind. A one-sided plate whose
  normal makes angle alpha with the stream collects F_n A cos(alpha).

SI throughout: diameter in m, altitude in m, inclination in rad, flux in m^-2 s^-1.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from . import models
from ._core import YEAR_S

#: NASA-90 is a screening model (TOOL_MAP T12: "a simple screening fit flagged as such").
SCREENING_FLAG = "[SCREENING] NASA-90 engineering estimate: use ORDEM 3.x or MASTER-8 to close a requirement"


def psi(i_rad: float) -> float:
    """NASA-90 inclination factor Psi(i), linear interpolation in the TM-4527 table."""
    t = models.load("nasa90")["psi_table"]
    return float(np.interp(math.degrees(i_rad), t["inclination_deg"], t["psi"]))


def growth_factors(year: float) -> tuple[float, float]:
    """(g1, g2) of NASA-90: g1 = (1+q)^(t-1988) to 2011 then (1+q')^(t-2011); g2 = 1 + p (t-1988)."""
    g = models.load("nasa90")["growth"]
    t0, sw = g["base_year"], g["q_switch_year"]
    g1 = (1 + g["q"]) ** (min(year, sw) - t0) * (1 + g["q_after"]) ** max(0.0, year - sw)
    g2 = 1 + g["p"] * (year - t0)
    return g1, g2


def nasa90_flux(d_m, alt_m: float, i_rad: float, year: float, s_sfu: float):
    """NASA-90 cumulative debris flux of diameter >= d on a randomly tumbling plate (m^-2 s^-1).

    ``s_sfu``: 13-month mean F10.7 of the year before ``year`` (sfu = 1e4 Jy)."""
    c = models.load("nasa90")
    d = np.asarray(d_m, float) * 100.0          # cm
    h = alt_m / 1e3                              # km
    if h > c["valid"]["h_km_max"]:
        raise ValueError("NASA-90 is defined to 2000 km altitude")
    Hc = c["H"]
    H = 10 ** (0.5 * np.exp(-(np.log10(d) - Hc["centre"]) ** 2 / Hc["width2"]))
    p = c["phi1"]
    phi1 = 10 ** (h / p["h_scale_km"] - s_sfu / p["s_scale"] - p["offset"])
    phi = phi1 / (phi1 + 1.0)
    f1 = c["F1"]["a"] * d ** c["F1"]["e"]
    f2 = c["F2"]["a"] * (d + c["F2"]["c"]) ** c["F2"]["e"]
    g1, g2 = growth_factors(year)
    out = H * phi * psi(i_rad) * (f1 * g1 + f2 * g2) / YEAR_S
    return float(out) if np.ndim(out) == 0 else out


def nasa90_stream_normal(d_m, alt_m, i_rad, year, s_sfu):
    """NASA-90 flux per unit area normal to the stream, 4 x the tumbling-plate flux."""
    return models.load("nasa90")["stream_normal_factor"] * nasa90_flux(d_m, alt_m, i_rad, year, s_sfu)


def particle_in_box_flux(n_objects: float, r_inner_m: float, r_outer_m: float, v_m_s: float) -> float:
    """Stream-normal flux n v (m^-2 s^-1) of ``n_objects`` spread uniformly in a spherical shell."""
    vol = 4.0 / 3.0 * math.pi * (r_outer_m ** 3 - r_inner_m ** 3)
    return n_objects / vol * v_m_s


def spatial_density_flux(n_per_km3: float, v_m_s: float) -> float:
    """Stream-normal flux (m^-2 s^-1) from a spatial density in objects per km^3."""
    return n_per_km3 * 1e-9 * v_m_s


# ------------------------------------------------------------------ tabulated flux
@dataclass
class FluxTable:
    """Cumulative flux vs diameter from a model run (ORDEM, MASTER, NASA-90 sampled ...).

    ``flux`` is per m^2 per second of the given ``kind`` ("stream_normal" or
    "tumbling"). Interpolation is linear in log-log; outside the tabulated sizes
    a ValueError is raised rather than extrapolating."""
    d_m: np.ndarray
    flux: np.ndarray
    kind: str = "stream_normal"
    source: str = ""
    sigma_lo: np.ndarray | None = None
    sigma_hi: np.ndarray | None = None
    meta: dict = field(default_factory=dict)

    def __post_init__(self):
        self.d_m = np.asarray(self.d_m, float)
        self.flux = np.asarray(self.flux, float)
        if self.kind not in ("stream_normal", "tumbling"):
            raise ValueError("kind is 'stream_normal' or 'tumbling'")
        if self.d_m.ndim != 1 or self.d_m.shape != self.flux.shape or len(self.d_m) < 2:
            raise ValueError("a flux table needs matching 1-D diameter and flux columns (2 rows or more)")
        if np.any(np.diff(self.d_m) <= 0):
            raise ValueError("flux table diameters must increase")
        if np.any(self.flux <= 0):
            keep = self.flux > 0
            self.d_m, self.flux = self.d_m[keep], self.flux[keep]

    def stream_normal(self, d_m):
        """Stream-normal flux (m^-2 s^-1) at diameter(s) ``d_m``."""
        d = np.asarray(d_m, float)
        if np.any(d < self.d_m[0] * (1 - 1e-12)) or np.any(d > self.d_m[-1] * (1 + 1e-12)):
            raise ValueError(f"diameter outside the table ({self.d_m[0]:.3g} to {self.d_m[-1]:.3g} m)")
        f = np.exp(np.interp(np.log(d), np.log(self.d_m), np.log(self.flux)))
        if self.kind == "tumbling":
            f = f * models.load("nasa90")["stream_normal_factor"]
        return float(f) if np.ndim(d_m) == 0 else f

    def tumbling(self, d_m):
        return np.asarray(self.stream_normal(d_m)) / models.load("nasa90")["stream_normal_factor"]

    @classmethod
    def from_nasa90(cls, alt_m, i_rad, year, s_sfu, d_min=1e-5, d_max=1.0, n=161) -> "FluxTable":
        d = np.logspace(math.log10(d_min), math.log10(d_max), n)
        return cls(d, nasa90_stream_normal(d, alt_m, i_rad, year, s_sfu), "stream_normal",
                   f"NASA-90 h={alt_m/1e3:g} km i={math.degrees(i_rad):g} deg t={year:g} S={s_sfu:g}")


@dataclass
class DirectionalTable:
    """Debris flux by local azimuth bin and size threshold (ORDEM BFLY_SC.OUT kind).

    ``az_lo_rad``/``az_hi_rad``: bin bounds, azimuth in the local horizontal plane
    measured from the velocity vector, positive to starboard. ``thresholds_m``:
    the size thresholds of the columns. ``flux``: shape (n_bins, n_thresholds),
    stream-normal flux per m^2 per second per radian of azimuth (elevation
    collapsed, arrivals taken in the horizontal plane)."""
    az_lo_rad: np.ndarray
    az_hi_rad: np.ndarray
    thresholds_m: np.ndarray
    flux: np.ndarray
    source: str = ""
    meta: dict = field(default_factory=dict)

    def __post_init__(self):
        self.az_lo_rad = np.asarray(self.az_lo_rad, float)
        self.az_hi_rad = np.asarray(self.az_hi_rad, float)
        self.thresholds_m = np.asarray(self.thresholds_m, float)
        self.flux = np.asarray(self.flux, float)
        if self.flux.shape != (len(self.az_lo_rad), len(self.thresholds_m)):
            raise ValueError("directional table shape mismatch")

    @property
    def az_mid_rad(self) -> np.ndarray:
        return 0.5 * (self.az_lo_rad + self.az_hi_rad)

    @property
    def width_rad(self) -> np.ndarray:
        return self.az_hi_rad - self.az_lo_rad

    def total(self) -> np.ndarray:
        """Stream-normal flux per threshold summed over azimuth (m^-2 s^-1)."""
        return (self.flux * self.width_rad[:, None]).sum(axis=0)

    def at(self, d_m: np.ndarray) -> np.ndarray:
        """Flux per radian at each bin for per-bin diameters ``d_m`` (shape n_bins),
        log-log interpolation between the threshold columns; zero above the largest
        threshold's range is refused (ValueError)."""
        d = np.asarray(d_m, float)
        lt = np.log(self.thresholds_m)
        if np.any(d < self.thresholds_m[0]) or np.any(d > self.thresholds_m[-1]):
            raise ValueError("diameter outside the directional table thresholds")
        out = np.zeros(len(self.az_lo_rad))
        for k in range(len(out)):
            row = self.flux[k]
            if np.all(row <= 0):
                continue
            pos = row > 0
            out[k] = math.exp(np.interp(math.log(d[k]), lt[pos], np.log(row[pos])))
        return out
