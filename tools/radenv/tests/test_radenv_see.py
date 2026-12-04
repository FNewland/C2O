"""SEE rates: closed forms, Monte Carlo, the D3 SDRAM case, EDAC."""
import numpy as np
import pytest

from radenv_testutil import book_json, case
from c2o_radenv import see, spectra


def test_step_cross_section_closed_form():
    step = lambda L: np.where(L > 10.0, 1.0, 0.0)  # noqa: E731
    for L in (2.0, 5.0, 9.9, 20.0):
        let = see.LetSpectrum(np.array([L]), np.array([1.0]))
        assert see.heavy_ion_rate(let, step, nmu=20000) == pytest.approx(
            see.step_rate_closed_form(L, 10.0), rel=1e-3, abs=1e-6)


def test_monte_carlo_thin_plate():
    """Isotropic tracks through a thin plate (cosine-weighted crossing directions):
    upset when L x chord >= L0 x h. Expectation s0/2 (L/L0)^2."""
    rng = np.random.default_rng(20261204)
    mu = np.sqrt(rng.random(400000))
    L, L0 = 5.0, 10.0
    mc = np.mean(L / mu >= L0) * 0.5
    assert mc == pytest.approx(see.step_rate_closed_form(L, L0), rel=0.01)


def test_weibull_and_fit():
    w = see.Weibull(2e-9, 1.2, 18.0, 1.6)
    assert float(w(1.0)) == 0.0 and float(w(1e6)) == pytest.approx(2e-9)
    L = np.array([1.8, 2.8, 5.0, 8.0, 12.0, 20.0, 28.0, 40.0, 60.0, 80.0])
    f = see.weibull_fit(L, w(L))
    assert f.sat == pytest.approx(2e-9, rel=0.01) and f.x0 == pytest.approx(1.2, rel=0.01)
    assert f.w == pytest.approx(18.0, rel=0.01) and f.s == pytest.approx(1.6, rel=0.01)
    with pytest.raises(KeyError):
        see.Weibull.from_dict({"sigma": 1})


def test_let_spectrum_assign():
    L = np.array([1.0, 2.0, 4.0])
    F = np.array([3.0, 1.0, 0.5])
    a = see.LetSpectrum.from_integral(L, F, "point")
    assert a.dphi.tolist() == [2.0, 0.5, 0.5] and a.dphi.sum() == F[0]
    b = see.LetSpectrum.from_integral(L, F, "mid")
    assert b.L == pytest.approx([2 ** 0.5, 8 ** 0.5])


def test_proton_rate_bounds():
    """Rays all at the thinnest path give a higher rate than the sector distribution;
    a very thick shield gives a lower one."""
    sp = spectra.eosat1_trapped("AP8MIN")
    pr = see.Weibull(2e-15, 5.0, 30.0, 1.2)
    r = case("eosat1_see_sdram.yaml").data["trapped_proton"]["rate_per_bit_day"] / 86400
    assert see.proton_rate(sp, pr, [0.508]) > r > see.proton_rate(sp, pr, [50.0])


def test_sdram_case_reproduces_d3(d3):
    b = book_json(d3, "ch07_see_rate.out.json")
    r = case("eosat1_see_sdram.yaml")
    assert r.data["trapped_proton"]["rate_per_bit_day"] == pytest.approx(b["trapped_p_rate_bit_day"], rel=1e-6)
    lis = r.data["heavy_ion"]["GCR LIS (upper bound)"]
    ff = r.data["heavy_ion"]["GCR force field 400 MV"]
    assert lis["rate_per_bit_day"] == pytest.approx(b["gcr_LIS_rate_bit_day"], rel=1e-9)
    assert ff["rate_per_bit_day"] == pytest.approx(b["gcr_FF400_rate_bit_day"], rel=1e-9)
    assert lis["upsets_per_day"] == pytest.approx(b["quiet_upsets_per_day_256MB_LIS"], rel=1e-6)
    assert lis["sel_rate_per_day"] == pytest.approx(b["sel_rate_per_day_LIS"], rel=1e-9)
    assert lis["flux_LET_gt_10"] == pytest.approx(b["gcr_LIS_flux_LET_gt_10"], rel=1e-9)
    assert r.data["seed"] == 7 and r.passed


def test_edac_analytic_and_monte_carlo(d3):
    lam, W = 10.665 / 86400, 67108864
    b = book_json(d3, "ch07_edac_scrub.out.json")
    assert see.uncorrectable_per_year(lam, 86400, W) == pytest.approx(b["quiet_LIS"]["24 h"], rel=1e-3)
    T = 30 * 86400
    mc = see.edac_monte_carlo(lam, T, W, 20000, seed=11)
    exp_ = see.uncorrectable_no_scrub(lam, T, W)
    # Poisson count of ~15 events in 20 000 trials: 3-sigma band
    n = exp_ * 20000
    assert abs(mc * 20000 - n) < 3 * np.sqrt(n)
    tmax = see.scrub_period_for(1e-3, lam, W)
    assert see.uncorrectable_per_year(lam, tmax, W) == pytest.approx(1e-3)


def test_poisson():
    assert see.p_at_least_one(0.0, 1e9) == 0.0
    assert see.p_at_least_one(1.0, 1e-9) == pytest.approx(1e-9)
