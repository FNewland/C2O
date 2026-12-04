"""Distributions: closed-form quantiles and moments checked by sampling (second route)."""
import math

import numpy as np
import pytest

from c2o_mfg.dist import Dist, DistError, pert_te
from c2o_mfg.quantities import QuantityError, days, mass_kg

CASES = [
    {"est": 100, "dist": "normal", "sigma": 0.1},
    {"est": 100, "dist": "lognormal", "sigma": 0.3},
    {"est": 100, "dist": "triangular", "sigma": 0.4},
    {"est": 100, "dist": "uniform", "sigma": 0.25},
    {"dist": "pert", "o": 8, "m": 12, "p": 20},
    {"dist": "triangular", "low": 8, "mode": 12, "high": 20},
]


@pytest.mark.parametrize("spec", CASES)
def test_quantiles_and_moments_against_sampling(spec):
    d = Dist.parse(spec)
    x = d.sample(np.random.default_rng(7), 400_000)
    assert x.mean() == pytest.approx(d.mean(), rel=2e-3)
    assert x.std() == pytest.approx(d.sd(), rel=5e-3)
    for p in (0.1, 0.5, 0.8, 0.95):
        assert np.percentile(x, 100 * p) == pytest.approx(d.ppf(p), rel=4e-3)


def test_lognormal_convention_matches_d2():
    """D2 00_baseline_check.py: median at the estimate, standard deviation sigma x estimate."""
    d = Dist.parse({"est": 300, "dist": "lognormal", "sigma": 0.3})
    assert d.ppf(0.5) == pytest.approx(300, rel=1e-12)
    assert d.sd() == pytest.approx(0.3 * 300, rel=1e-12)


def test_pert_expected_time_wikipedia():
    # Wikipedia PERT example: B (3, 5, 9) -> 5.33; D (4, 6, 10) -> 6.33
    assert pert_te(3, 5, 9) == pytest.approx(5.33, abs=0.005)
    assert pert_te(4, 6, 10) == pytest.approx(6.33, abs=0.005)
    assert Dist.parse({"dist": "pert", "o": 3, "m": 5, "p": 9}).mean() == pytest.approx(32 / 6)


def test_symmetric_triangular_and_uniform_half_widths():
    t = Dist.parse({"est": 76, "dist": "triangular", "sigma": 0.4})
    assert t.half_width() == pytest.approx(0.4 * math.sqrt(6) * 76)
    # sd of a symmetric triangular of half-width h is h / sqrt(6)
    assert t.half_width() / math.sqrt(6) == pytest.approx(t.sd())
    u = Dist.parse({"est": 190, "dist": "uniform", "sigma": 0.25})
    assert u.ppf(0.0) == pytest.approx(190 - 0.25 * math.sqrt(3) * 190)


def test_parse_errors_and_units():
    with pytest.raises(DistError):
        Dist.parse({"dist": "pert", "o": 5, "m": 4, "p": 9})
    with pytest.raises(DistError):
        Dist.parse({"est": 1, "dist": "gamma"})
    with pytest.raises(DistError):
        Dist.parse({"est": 1, "sigma": 0.1, "spread": 2})
    assert Dist.parse(5).kind == "fixed"
    assert days("12 wk") == 84 and days("10 d") == 10 and days("36 h") == 1.5
    with pytest.raises(QuantityError):
        days(12)
    with pytest.raises(QuantityError):
        days("3 months")
    assert mass_kg("185 gram") == pytest.approx(0.185)
    with pytest.raises(QuantityError):
        mass_kg(350)                     # bare number: grams or kilograms?
    with pytest.raises(QuantityError):
        mass_kg("5 g")                   # g is acceleration in c2o_core
