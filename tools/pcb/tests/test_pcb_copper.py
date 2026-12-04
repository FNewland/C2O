"""Copper resistivity, traces and vias: closed forms against independent routes."""
import math

import pytest

from pcb_testutil import MM
from c2o_pcb import copper as C


def test_iacs_constants_and_temperature_slope():
    assert C.resistivity() == pytest.approx(1 / 58 * 1e-6, rel=2e-5)      # 0.017 241 = 1/58.0004
    r20, r70 = C.resistivity(293.15), C.resistivity(343.15)
    assert (r70 / r20 - 1) / 50 == pytest.approx(0.00393, rel=1e-12)


def test_trace_resistance_equals_sheet_times_squares():
    t, w, L = 35e-6, 0.5 * MM, 40 * MM
    assert C.trace_resistance(L, w, t) == pytest.approx(C.sheet_resistance(t) * L / w, rel=1e-12)


def test_via_barrel_area_against_annulus_integral():
    d, t = 0.3 * MM, 25e-6
    # numerical integral of 2 pi r dr over the copper ring, both hole conventions
    n = 20000
    for hole, (r0, r1) in (("finished", (d / 2, d / 2 + t)), ("drilled", (d / 2 - t, d / 2))):
        dr = (r1 - r0) / n
        a = sum(2 * math.pi * (r0 + (i + 0.5) * dr) * dr for i in range(n))
        assert C.via_barrel_area(d, t, hole) == pytest.approx(a, rel=1e-9)


def test_vias_needed_and_skin_depth():
    r = C.via_resistance(0.3 * MM, 25e-6, 1.6 * MM)
    n = C.vias_needed(5.0, 1e-3, 0.3 * MM, 25e-6, 1.6 * MM)
    assert 5.0 * r / n <= 1e-3 < 5.0 * r / (n - 1)
    # skin depth of copper at 1 MHz: 65.2 um at 20 C (sqrt(rho/(pi f mu0)))
    assert C.skin_depth(1e6) == pytest.approx(math.sqrt(C.RHO_IACS_20C / (math.pi * 1e6 * 4e-7 * math.pi)))
    assert C.skin_depth(1e6) * 1e6 == pytest.approx(66.1, abs=0.2)
