"""Particle spectra: orbit-averaged trapped fluxes, mission fluences, user files.

A :class:`Spectrum` holds an integral spectrum F(>E) on an energy grid (MeV),
either a flux (cm^-2 s^-1, orbit average) or a fluence (cm^-2). The default
install ships AP-8 MIN/MAX and AE-8 MIN/MAX orbit averages for the EOSAT-1
TLE, computed once with IRBEM (see ``irbem.py`` and ``data/MANIFEST.yaml``);
other orbits come from the optional IRBEM route or from a user file (SPENVIS,
OMERE or IRENE AE9/AP9 output reduced to two columns).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import data
from .runits import YEAR_S

#: Energy grids of the shipped EOSAT-1 tables (MeV), books/D3 ch06_orbit_spectra.py.
EP = (0.1, 0.2, 0.5, 1, 2, 3, 5, 7, 10, 15, 20, 30, 40, 50, 60, 70, 100, 150, 200, 300, 400.0)
EE = (0.04, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5,
      5.0, 5.5, 6.0, 7.0)
TRAPPED_MODELS = {"AP8MIN": ("p", 1), "AP8MAX": ("p", 2), "AE8MIN": ("e", 1), "AE8MAX": ("e", 2)}
#: Upper energy limit used for the differential spectrum (books/D3 Ch. 6).
EMAX = {"p": 400.0, "e": 7.0, "s": 300.0}


@dataclass
class Spectrum:
    """Integral spectrum F(>E). ``kind`` is ``flux`` (per second) or ``fluence``."""
    E: np.ndarray
    F: np.ndarray
    particle: str              # "p" trapped protons, "e" electrons, "s" solar protons
    kind: str = "flux"
    label: str = ""
    source: str = ""
    notes: list[str] = field(default_factory=list)

    def __post_init__(self):
        self.E = np.asarray(self.E, float)
        self.F = np.asarray(self.F, float)
        if self.E.shape != self.F.shape or self.E.ndim != 1:
            raise ValueError("E and F must be 1-D arrays of the same length")
        if np.any(np.diff(self.E) <= 0):
            raise ValueError("energies must increase")
        if self.kind not in ("flux", "fluence"):
            raise ValueError("kind is 'flux' or 'fluence'")

    # -------------------------------------------------------------- arithmetic
    def fluence(self, years: float) -> "Spectrum":
        """Mission fluence for ``years`` (Julian years) of an orbit-average flux."""
        if self.kind != "flux":
            raise ValueError("already a fluence")
        return Spectrum(self.E, self.F * years * YEAR_S, self.particle, "fluence",
                        f"{self.label} x {years:g} yr", self.source, list(self.notes))

    def scaled(self, factor, label: str | None = None) -> "Spectrum":
        """Multiply by a scalar or by an array on the same grid (e.g. a transmission)."""
        return Spectrum(self.E, self.F * np.asarray(factor, float), self.particle, self.kind,
                        label or self.label, self.source, list(self.notes))

    def at(self, E) -> np.ndarray:
        """F(>E) by log-log interpolation (0 outside the positive part of the table)."""
        m = self.F > 0
        E = np.asarray(E, float)
        out = np.exp(np.interp(np.log(E), np.log(self.E[m]), np.log(self.F[m]),
                               left=np.nan, right=-np.inf))
        out = np.where(E < self.E[m][0], self.F[m][0], out)
        return out

    def differential(self, emax: float | None = None, n: int = 600):
        """Differential spectrum on a fine log grid from the integral values.

        Same construction as books/D3 ``ch06_dose_depth.differential``: log-log
        interpolation of F(>E) on ``n`` points from the first positive entry to
        min(emax, last positive entry), then dF/dE = -gradient. Returns
        ``(Eg, dF/dE, F(>Eg))``.
        """
        emax = EMAX.get(self.particle, self.E[-1]) if emax is None else emax
        m = self.F > 0
        Eg = np.logspace(np.log10(self.E[m][0]), np.log10(min(emax, self.E[m][-1])), n)
        Fg = np.exp(np.interp(np.log(Eg), np.log(self.E[m]), np.log(self.F[m])))
        dF = -np.gradient(Fg, Eg)
        return Eg, np.clip(dF, 0, None), Fg

    def to_dict(self) -> dict:
        return {"label": self.label, "particle": self.particle, "kind": self.kind,
                "source": self.source, "E_MeV": self.E.tolist(),
                "F_gt_E": self.F.tolist(), "unit": "cm^-2 s^-1" if self.kind == "flux" else "cm^-2"}

    # -------------------------------------------------------------- files
    @classmethod
    def from_csv(cls, path: str | Path, particle: str, kind: str = "flux",
                 column: int = 1, differential: bool = False, label: str = "") -> "Spectrum":
        """Read ``E_MeV, value`` rows (``#`` comments; extra columns allowed).

        ``differential=True`` integrates a differential spectrum (per MeV) to the
        integral form by the trapezoid rule from the top of the table down, the
        route for SPENVIS/OMERE/IRENE exports that give differential columns.
        """
        rows = []
        with open(path, encoding="utf-8") as fh:
            for r in csv.reader(line for line in fh if line.strip() and not line.lstrip().startswith("#")):
                try:
                    rows.append([float(x) for x in r])
                except ValueError:
                    continue            # header line
        a = np.array(rows)
        E, v = a[:, 0], a[:, column]
        if differential:
            seg = 0.5 * (v[1:] + v[:-1]) * np.diff(E)
            v = np.concatenate([np.cumsum(seg[::-1])[::-1], [0.0]])
        return cls(E, v, particle, kind, label or Path(path).stem, f"file {Path(path).name}")


def eosat1_trapped(model: str = "AP8MIN") -> Spectrum:
    """Orbit-average integral flux of the EOSAT-1 TLE orbit for an AP-8/AE-8 model.

    IRBEM ``fly_in_nasa_aeap1`` (field models of ECSS-E-ST-10-04 Table 9-1),
    SGP4 7 days at 60 s, longitudes shifted 0.3 deg/yr east since 1960
    (ECSS-E-ST-10-04 9.2.1.1e NOTE); shipped table ``eosat1_ap8`` / ``eosat1_ae8``.
    """
    model = model.upper()
    if model not in TRAPPED_MODELS:
        raise KeyError(f"model must be one of {sorted(TRAPPED_MODELS)}")
    part, col = TRAPPED_MODELS[model]
    name = "eosat1_ap8" if part == "p" else "eosat1_ae8"
    a = data.table(name)
    return Spectrum(a[:, 0], a[:, col], part, "flux", f"{model} orbit average (EOSAT-1 TLE)",
                    f"data/{data.entry(name)['file']} (IRBEM AE-8/AP-8)")
