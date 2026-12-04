"""D3 analysis functions imported read-only and run on the same inputs as the tool."""
import math

import numpy as np
import pytest

from orbenv_testutil import d3_analysis, load_book_module
from c2o_orbenv import ao, atmosphere as atm, lifetime as lt, solar


@pytest.fixture(scope="module")
def ch14(repo):
    return load_book_module(d3_analysis(repo) / "ch14_lifetime.py", "d3_ch14_lifetime")


@pytest.fixture(scope="module")
def ch10(repo):
    pytest.importorskip("sgp4")
    return load_book_module(d3_analysis(repo) / "ch10_ao_fluence.py", "d3_ch10_ao")


def test_density_interpolation_same_as_book(ch14):
    for h in (150.0, 333.3, 505.8, 513.0, 777.7, 850.0):
        for f in (65.0, 77.0, 109.0, 140.0, 255.0, 300.0):
            assert atm.table().rho(h * 1e3, f) == pytest.approx(ch14.rho_msis(h, f), rel=1e-9)


def test_decay_same_as_book(ch14):
    fs = solar.swpc_series("low75_f10.7")
    bf, _ = ch14.build_forecast("low75_f10.7", "analogue")
    mine = lt.decay_circular(505.8e3, 50.0, fs, atm.density_function("table"), ch14.R_EFF * 1e3).years
    assert mine == pytest.approx(ch14.decay_circular(505.8, 50.0, bf)[0], rel=1e-9)


def test_flux_same_as_book(ch10):
    for n, V, T, c in ((1e13, 7685.0, 1022.0, 0.3), (2e12, 7600.0, 760.0, -0.1), (5e13, 7700.0, 1200.0, 1.0)):
        assert ao.flux(n, V, T, c) == pytest.approx(float(ch10.flux_drifting_maxwellian(n, V, T, c)), rel=1e-6)


def test_book_mass_of_oxygen(ch10):
    assert atm.M_O == pytest.approx(ch10.M_O, rel=1e-9)
    assert math.isclose(ao.K_B, ch10.K_B)
    assert np.isclose(atm.MASS_U["He"], 4.003)
