"""Thin wrappers that give the benchmark files (``benchmarks/*.yaml``) a single number.

Each takes SI keyword arguments (``c2o_core.bench`` parses the units) and returns one
float. The EOSAT-1 consistency cases run the shipped example case files.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from . import wheels
from .slew import bang_bang_time

EXAMPLES = Path(__file__).resolve().parents[2] / "examples" / "eosat1"


def pyramid_envelope(elevation: float, capacity: float, axis: str = "Z") -> float:
    """Envelope of a 4-wheel pyramid (azimuths 45/135/225/315 deg) along a body axis, N m s."""
    return wheels.envelope_exact(wheels.pyramid(elevation), capacity, np.eye(3)["XYZ".index(axis)])


def pyramid_inscribed(elevation: float, capacity: float) -> float:
    return wheels.inscribed(wheels.pyramid(elevation), capacity)[0]


def pyramid_trigger_worst(elevation: float, capacity: float, bias: float, fraction: float = 0.7) -> float:
    b = bias * np.array([1.0, -1.0, 1.0, -1.0])
    return wheels.worst_trigger(wheels.pyramid(elevation), capacity, fraction, b)[0]


def slew_time(theta: float, inertia: float, torque: float) -> float:
    return bang_bang_time(theta, inertia, torque)


def example_value(case: str, path: str) -> float:
    """A number from an EOSAT-1 example case result, by a dotted path into ``result``."""
    from .cases import run_case
    d = run_case(EXAMPLES / case).data
    for k in path.split("/"):
        d = d[int(k)] if isinstance(d, list) else d[k]
    return float(d)


def arcsec_to_deg(x: float) -> float:
    return x / 3600.0


def example_value_deg(case: str, path: str) -> float:
    return arcsec_to_deg(example_value(case, path))


__all__ = ["pyramid_envelope", "pyramid_inscribed", "pyramid_trigger_worst", "slew_time", "example_value",
           "example_value_deg", "math"]


def igrf_dipole_b0(year: float) -> float:
    """IGRF-14 degree-1 dipole strength at ``year``, microtesla."""
    from .env import field_model
    return field_model("igrf14_dipole", year=year).b0 * 1e6
