"""Miles' equation against the exact SDOF integral (books/V1 Ch. 9, S1 Ch. 9)."""
import math

import pytest

from c2o_testlevels.psd import PSD
from c2o_testlevels.response import (miles, miles_grms, peak_transmissibility_at_fn,
                                     random_equivalent_srs, relative_displacement_peak_m, sdof_grms,
                                     transmissibility)
from c2o_testlevels.shock import random_equivalent_limit
from c2o_testlevels.vibration import random_level


@pytest.mark.parametrize("fn,q,g_miles,g_exact", [
    (100, 10, 7.9, 7.84), (100, 25, 12.5, 12.47), (200, 10, 11.2, 11.20),
    (300, 10, 13.7, 13.74), (300, 25, 21.7, 21.69)])
def test_eosat1_unit_responses(spx, fn, q, g_miles, g_exact):
    p = random_level(spx, "protoflight", "gevs").psd
    assert miles(p, fn, q) == pytest.approx(g_miles, abs=0.05)        # V1 NUMBERS_ch09 R.miles_*
    assert sdof_grms(p, fn, q) == pytest.approx(g_exact, abs=0.01)


def test_miles_is_exact_limit_for_white_noise():
    p = PSD.flat(0.04, 1.0, 20000.0)
    for fn, q in ((100, 10), (300, 25)):
        assert miles(p, fn, q) == pytest.approx(sdof_grms(p, fn, q, n=800_001), rel=0.01)


def test_transmissibility():
    assert transmissibility(100.0, 100.0, 10.0) == pytest.approx(peak_transmissibility_at_fn(10.0))
    assert peak_transmissibility_at_fn(10.0) == pytest.approx(10.05, abs=0.001)
    assert transmissibility(1e-3, 100.0, 10.0) == pytest.approx(1.0, abs=1e-6)


def test_imager_prediction(spx):
    p = random_level(spx, "protoflight", "gevs").psd
    g = miles_grms(300, 10, p.value_at(300))
    assert 3 * g == pytest.approx(41.2, abs=0.1)                       # S1 NUMBERS H5.3
    assert relative_displacement_peak_m(miles(p, 100, 10), 100) * 1e3 == pytest.approx(0.59, abs=0.005)


def test_random_equivalent_shock(spx):
    p = random_level(spx, "protoflight", "gevs").psd
    pts, rule = random_equivalent_limit(random_equivalent_srs(p, [100, 500, 1000, 2000, 4000]))
    got = dict(pts)
    for f, v in ((100, 24), (500, 53), (1000, 85), (2000, 60)):         # V1 NUMBERS_ch09 K.*
        assert round(got[f]) == v
    assert rule.confirmed
