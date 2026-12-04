"""Pointing budgets: conversions, summation (checked by Monte Carlo), windows, books/S4 Chapter 11."""
import math

import numpy as np
import pytest

from c2o_adcsbud.pointing import (ARCSEC, Budget, Contributor, combine, deadband_drift, imbalance_allocation,
                                  n_sigma, periodic_window_change, position_to_angle, radial_value,
                                  timing_to_angle)


def test_n_sigma_levels():
    assert (n_sigma(0.6827), n_sigma(0.9545), n_sigma(0.9973)) == (1.0, 2.0, 3.0)
    assert n_sigma(0.95) == pytest.approx(1.959964, abs=1e-6)
    with pytest.raises(ValueError):
        n_sigma(1.2)


def test_distribution_conversions_against_monte_carlo():
    rng = np.random.default_rng(20261204)       # fixed seed (TOOL_MAP principle 12)
    u = Contributor("u", "bias", 10.0, "bound").stats("APE")
    assert u[1] == pytest.approx(np.std(rng.uniform(-10, 10, 400000)), rel=5e-3)
    s = Contributor("s", "periodic", 4.0, "amplitude").stats("APE")
    assert s[1] == pytest.approx(np.std(4.0 * np.sin(rng.uniform(0, 2 * math.pi, 400000))), rel=5e-3)


def test_summation_against_monte_carlo():
    """Gaussian contributors: mean + 3 sigma is the 99.73 % two-sided bound of the sum."""
    cons = [Contributor("a", "random", 3.0), Contributor("b", "bias", 4.0), Contributor("c", "bias", 2.0, "mean")]
    r = combine(cons, "APE")
    assert r.sigma == pytest.approx(5.0) and r.mean == 2.0 and r.total == pytest.approx(17.0)
    rng = np.random.default_rng(1)
    x = rng.normal(0, 3, 2_000_000) + rng.normal(0, 4, 2_000_000)
    assert np.quantile(np.abs(x), 0.9973) == pytest.approx(3 * 5.0, rel=1e-2)


def test_correlated_group_is_linear():
    cons = [Contributor("a", "bias", 3.0, group="g"), Contributor("b", "bias", 4.0, group="g")]
    assert combine(cons, "AKE").sigma == pytest.approx(7.0)


def test_knowledge_and_window_rules():
    ctrl = Contributor("control", "random", 10.0, knowledge=False)
    bias = Contributor("align", "bias", 5.0)
    assert combine([ctrl, bias], "AKE").sigma == pytest.approx(5.0)
    assert combine([ctrl, bias], "APE").sigma == pytest.approx(math.hypot(10, 5))
    assert combine([ctrl, bias], "RPE", window_s=8.4).sigma == pytest.approx(10.0)      # bias drops out
    per = Contributor("thermal", "periodic", 5.0, "amplitude", frequency_hz=1 / 5669.3)
    w = per.stats("RPE", 8.4)[1]
    assert w == pytest.approx(5.0 * math.sin(math.pi * 8.4 / 5669.3) / math.sqrt(2), rel=1e-12)
    dr = Contributor("drift", "drift", 0.005 * 3600, "rate")
    assert dr.stats("RPE", 8.4)[1] == pytest.approx(0.005 * 3600 * 8.4 / 2 / math.sqrt(3))
    with pytest.raises(ValueError):
        Contributor("x", "bias", 1.0, indices=("XYZ",))


def test_periodic_window_change_ecss_hb_c74():
    assert periodic_window_change(0.005, 0.001 / (2 * math.pi), 10.0) == pytest.approx(5e-5, rel=1e-4)
    assert periodic_window_change(0.001, 40.0, 10.0) == pytest.approx(0.002)


def test_radial_routes():
    assert radial_value(0.0, 1.0, 0.9973, "sqrt2") == pytest.approx(3 * math.sqrt(2))
    rng = np.random.default_rng(7)
    r = np.hypot(rng.normal(0, 1, 2_000_000), rng.normal(0, 1, 2_000_000))
    assert radial_value(0.0, 1.0, 0.9973, "rayleigh") == pytest.approx(np.quantile(r, 0.9973), rel=1e-2)


def test_books_s4_ch11_budget():
    """NUMBERS_ch11: AKE 22.60 arcsec 1 sigma, 0.0188 deg per axis, 0.0266 deg radial; APE 0.0240 / 0.0339 deg."""
    lines = [Contributor("est", "random", 4.81 * ARCSEC), Contributor("lf", "periodic", 3.0 * ARCSEC),
             Contributor("mis", "bias", 15 * ARCSEC), Contributor("align", "bias", 15 * ARCSEC),
             Contributor("te", "periodic", 5 * ARCSEC, "amplitude"),
             Contributor("gps", "random", position_to_angle(10.0, 513e3)),
             Contributor("tag", "bias", timing_to_angle(1e-3, math.radians(0.0632))),
             Contributor("ctrl", "random", math.radians(0.007) / math.sqrt(2), knowledge=False, indices=("APE",))]
    b = Budget("fine", lines, radial="sqrt2").evaluate(["AKE", "APE"])
    assert b["AKE"].sigma / ARCSEC == pytest.approx(22.60, abs=0.005)
    assert math.degrees(b["AKE"].total) == pytest.approx(0.0188, abs=5e-5)
    assert math.degrees(b["AKE"].radial) == pytest.approx(0.0266, abs=5e-5)
    assert b["APE"].sigma / ARCSEC == pytest.approx(28.8, abs=0.05)
    assert math.degrees(b["APE"].total) == pytest.approx(0.0240, abs=5e-5)
    assert math.degrees(b["APE"].radial) == pytest.approx(0.0339, abs=5e-5)


def test_stability_helpers_books_s4_ch11():
    d = deadband_drift(6.48e-7, 0.150, math.radians(0.005), 8.4, math.radians(0.002))
    assert d["accel_rad_s2"] == pytest.approx(4.32e-6, abs=5e-9)
    assert d["exit_time_s"] == pytest.approx(6.4, abs=0.05)
    assert d["rate_gate_time_s"] == pytest.approx(8.1, abs=0.05)
    assert d["drift_in_window_rad"] / ARCSEC == pytest.approx(31.4, abs=0.05)
    im = imbalance_allocation(2 * ARCSEC, 0.150, 0.05)
    assert im["dynamic_kgm2"] == pytest.approx(1.45e-6, abs=0.005e-6)
    assert im["static_kgm"] == pytest.approx(2.91e-5, abs=0.005e-5)
