import math

import pytest
from scipy.stats import chi2

from c2o_fpga_flow import stats


@pytest.mark.parametrize("k", [0, 1, 2, 7, 20])
def test_poisson_upper_against_chi_square(k):
    assert stats.poisson_upper(k, 0.95) == pytest.approx(chi2.ppf(0.95, 2 * k + 2) / 2, rel=1e-9)


def test_zero_failure_and_rule_of_three():
    assert stats.zero_failure_trials(0.01) == 299
    assert stats.zero_failure_trials(0.001) == 2995
    for p in (1e-2, 1e-3, 1e-4):
        assert stats.zero_failure_trials(p) == pytest.approx(3 / p, rel=0.01)


def test_proportion_and_beam():
    assert stats.proportion_sample_size(0.01) == 9604
    assert stats.proportion_halfwidth(4000) == pytest.approx(0.0155, abs=1e-4)
    assert stats.fluence_for_events(100, 1.6e-8 * 1e8) == pytest.approx(62.5)
    assert stats.flux_limit(0.1, 1.6, 0.03125) == pytest.approx(2.0)
    assert stats.relative_error(100) == pytest.approx(0.1)
    assert stats.poisson_cdf(0, 0.0) == 1.0
    assert math.isclose(stats.z_value(0.95), 1.959964, rel_tol=1e-6)
