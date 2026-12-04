"""Disposal manoeuvre size: perigee lowering from a circular orbit (vis-viva).

Delta-v = v_circ(r1) - v_apo(r1, rp), the single tangential burn (or its sum over several
burns at the same apocentre) that lowers the perigee to ``rp`` (prop.yaml's formula, books/L2
H2). Second route: the first-order expansion dv ~ v dr_p / (4 r), which is 1 % low at
EOSAT-1's 123 km lowering.
"""
from __future__ import annotations

import math

from ._core import MU, RE


def perigee_lowering_dv(h_circ_m: float, hp_m: float, re: float = RE) -> float:
    r1, rp = re + h_circ_m, re + hp_m
    return math.sqrt(MU / r1) - math.sqrt(MU * (2 / r1 - 2 / (r1 + rp)))


def perigee_lowering_dv_linear(h_circ_m: float, hp_m: float, re: float = RE) -> float:
    r1, rp = re + h_circ_m, re + hp_m
    return math.sqrt(MU / r1) * (r1 - rp) / (4 * r1)


def reserve_margin(capability_m_s: float, required_m_s: float) -> float:
    """(capability - required) / required."""
    return capability_m_s / required_m_s - 1.0
