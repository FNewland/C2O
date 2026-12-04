"""Orbit inputs for the power balance: period, beta and eclipse over a year.

Thin layer over :mod:`c2o_core.orbit` (no duplicated physics). The eclipse
altitude is a choice: ``tle`` uses a - R_eq from the TLE mean motion (the S3
convention, 493.8 km for EOSAT-1), ``config`` uses the configured mean
altitude (513 km). The node rate is ``j2`` (S3 ch. 2) or ``sgp4`` (the
secular rate of the TLE, closer to the simulator).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import numpy as np

from ._core import c2o_core  # noqa: F401
from c2o_core import orbit as corb
from c2o_core.constants import R_EARTH_EQ


@dataclass
class OrbitCase:
    period_s: float
    alt_m: float                 # altitude used for the eclipse geometry
    inc_rad: float
    raan0_rad: float
    epoch: datetime
    a_m: float
    ecc: float = 0.0
    tle: tuple[str, str] | None = None

    @classmethod
    def circular(cls, alt_m: float, inc_rad: float = 0.0, raan0_rad: float = 0.0,
                 epoch: datetime | None = None) -> "OrbitCase":
        a = R_EARTH_EQ + alt_m
        return cls(corb.period(a), alt_m, inc_rad, raan0_rad,
                   epoch or datetime(2026, 1, 1, tzinfo=timezone.utc), a)

    @classmethod
    def from_spec(cls, spec, altitude: str = "tle") -> "OrbitCase":
        """From a :class:`c2o_core.eosat1.OrbitSpec`."""
        n = spec.mean_motion_rev_day * 2 * math.pi / 86400.0
        a = corb.semi_major_axis_from_mean_motion(n)
        if altitude == "tle":
            alt = a - float(R_EARTH_EQ)
        elif altitude == "config":
            alt = spec.alt_mean_m
        else:
            raise ValueError("altitude must be tle or config")
        return cls(2 * math.pi / n, alt, spec.inc_rad, spec.raan_rad, spec.epoch, a, spec.ecc,
                   (spec.tle1, spec.tle2))

    def node_rate(self, model: str = "j2") -> float:
        if model == "j2":
            return corb.raan_rate(self.a_m, 0.0, self.inc_rad)
        if model == "sgp4":
            if not self.tle:
                raise ValueError("sgp4 node rate needs a TLE")
            from sgp4.api import WGS84, Satrec
            return Satrec.twoline2rv(self.tle[0], self.tle[1], WGS84).nodedot / 60.0
        raise ValueError("node_rate must be j2 or sgp4")

    def eclipse_fraction(self, beta_rad: float, model: str = "cylindrical") -> float:
        return corb.eclipse_fraction(self.alt_m, beta_rad, model)


@dataclass
class Sweep:
    days: np.ndarray
    beta_rad: np.ndarray
    f_ecl: np.ndarray
    start: datetime

    def index(self, which: str) -> int:
        if which == "worst_beta":          # largest |beta|: least generation for tracked wings
            return int(np.argmax(np.abs(self.beta_rad)))
        if which == "max_eclipse":
            return int(np.argmax(self.f_ecl))
        if which == "min_beta":
            return int(np.argmin(np.abs(self.beta_rad)))
        raise ValueError(which)

    def case(self, which: str) -> tuple[float, float, float]:
        i = self.index(which)
        return float(self.beta_rad[i]), float(self.f_ecl[i]), float(self.days[i])

    def date(self, day: float) -> str:
        return (self.start + timedelta(days=float(day))).date().isoformat()


def year_sweep(oc: OrbitCase, days: float = 365.0, step_days: float = 1.0,
               node_rate: str = "j2", eclipse_model: str = "cylindrical",
               start: datetime | None = None) -> Sweep:
    start = start or oc.epoch
    d, b = corb.beta_series(oc.raan0_rad, oc.inc_rad, oc.epoch, start, days, step_days,
                            raan_dot=oc.node_rate(node_rate))
    f = np.array([oc.eclipse_fraction(x, eclipse_model) for x in b])
    return Sweep(d, b, f, start)
