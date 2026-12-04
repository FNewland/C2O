"""Dose-depth: the D3 method reproduced, second routes, SHIELDOSE-2 comparison."""
import numpy as np
import pytest

from radenv_testutil import book_json, irbem_or_skip, load_book_module
from c2o_radenv import dose, runits


@pytest.fixture(scope="module")
def dd3():
    return dose.dose_depth(dose.environment(3.0, 0.95))


def test_reproduces_d3_dose_depth(d3, dd3):
    b = book_json(d3, "ch06_dose_depth.out.json")
    for k, (yrs, cl) in {"3yr_0.95": (3, 0.95), "2yr_0.95": (2, 0.95), "3yr_0.9": (3, 0.9)}.items():
        r = dd3 if k == "3yr_0.95" else dose.dose_depth(dose.environment(yrs, cl))
        assert r.components["p"] == pytest.approx(np.array(b[k]["p"]), rel=1e-8)
        assert r.components["brem"] == pytest.approx(np.array(b[k]["brem"]), rel=1e-8)
        assert r.components["e"] == pytest.approx(np.array(b[k]["e"]), rel=1e-8, abs=1e-9)
        # solar term: the shipped L table differs from the book's run in 1 sample of 10 080
        assert r.components["s"] == pytest.approx(np.array(b[k]["s"]), rel=2e-3)
        assert r.total == pytest.approx(np.array(b[k]["total"]), rel=5e-4)
        assert r.slab_semi == pytest.approx(np.array(b[k]["slab_semi"]), rel=5e-4)


def test_matches_book_prototype_functions(d3):
    """The D3 ch05/ch06 functions, imported read-only, give the tool's numbers."""
    ch05 = load_book_module(d3 / "ch05_range_energy.py", "_d3ch05")
    from c2o_radenv import stopping
    for prog, mat in (("pstar", "Al"), ("pstar", "Si"), ("estar", "Al"), ("pstar", "Pyrex")):
        E = np.geomspace(0.05, 300, 30)
        assert stopping.table(prog, mat).range(E) == pytest.approx(ch05.table(prog, mat).range(E), rel=1e-12)
    assert float(stopping.bethe_proton(50.0)) == pytest.approx(float(ch05.bethe_proton(50.0)), rel=1e-12)


def test_proton_term_second_route(dd3):
    env = dose.environment(3.0, 0.95)
    c = dose.penetrating_check(env, 0.675)
    assert c["dose_rad"] == pytest.approx(dd3.at_mm(2.5)["p"], rel=1e-9)
    assert c["rough_N_x_S50_rad"] == pytest.approx(284.2, abs=0.5)      # D3 6-18
    assert c["N_penetrating_cm2"] == pytest.approx(1.80e9, rel=5e-3)


def test_limiting_cases(dd3):
    tot = dd3.total
    assert np.all(np.diff(tot) < 0)                     # dose falls with depth
    assert np.all(dd3.slab_semi < tot)                  # slab < sphere at every depth
    assert dd3.at_mm(15.0)["e"] == 0.0                  # beyond the AE-8 6 MeV cut-off
    assert dd3.at_mm(2.5)["slab_two_sided"] == pytest.approx(2 * dd3.at_mm(2.5)["slab_semi"])


def test_slab_closed_form():
    """D_sph = x^-k -> D_slab = 1/2 int_0^1 (x/mu)^-k dmu = x^-k / (2 (k + 1))."""
    xg = np.geomspace(1e-3, 1e4, 400)
    for k in (0.5, 1.0, 2.0):
        got = dose.slab_from_sphere(xg, xg ** -k, 1.0, n=4000)
        assert got == pytest.approx(1 / (2 * (k + 1)), rel=5e-3)


def test_tid_check():
    t = dose.tid_check(2907, runits.dose_rad("20 krad"), 2.0)
    assert t["rdm"] == pytest.approx(6.88, abs=0.01) and t["passed"]
    assert dose.tid_check(2907)["rating_required_rad"] == pytest.approx(5814)    # D3 6-31: 5.8 krad
    assert not dose.tid_check(6000, 10000, 2.0)["passed"]


def test_shieldose2_comparison_shipped(dd3):
    sd = dose.eosat1_shieldose2(3.0, 0.95)
    j = list(sd["depth_mm"]).index(2.5)
    sph = {k: float(v[j]) for k, v in sd["sphere"].items()}
    h = dd3.at_mm(2.5)
    assert h["p"] == pytest.approx(sph["p"], rel=0.10)                 # protons validated
    assert h["s"] == pytest.approx(sph["solar"], rel=0.10)
    assert h["e"] > sph["e"]                                           # CSDA electrons conservative
    assert h["total"] / sph["total"] == pytest.approx(1.35, abs=0.01)  # the R7 finding
    assert h["brem"] < sph["brem"] / 5                                 # D3 brems 'upper bound' is low


def test_shieldose2_live_equals_shipped():
    irbem_or_skip()
    env = dose.environment(3.0, 0.95)
    r = dose.dose_depth(env, dose.DEPTHS_MM, "shieldose2")
    sd = dose.eosat1_shieldose2(3.0, 0.95)
    assert r.total == pytest.approx(sd["sphere"]["total"], rel=1e-5)
    assert r.slab_semi == pytest.approx(sd["semi_infinite"]["total"], rel=1e-5)
    # SHIELDOSE-2's own geometry ordering: finite slab <= semi-infinite <= sphere
    fs = np.array(r.meta["finite_slab"])
    assert np.all(fs <= r.slab_semi + 1e-9) and np.all(r.slab_semi < r.total)


def test_other_orbit_needs_irbem_for_shieldose2(monkeypatch):
    from c2o_radenv import irbem
    monkeypatch.setattr(irbem, "available", lambda: False)
    env = dose.environment(3.0, 0.95, t0_year=2030.0)
    with pytest.raises(RuntimeError):
        dose.dose_depth(env, (2.5,), "shieldose2")
    env0 = dose.environment(3.0, 0.95)
    r = dose.dose_depth(env0, (1.0, 2.5), "shieldose2")
    assert r.total[1] == pytest.approx(5060.6, rel=1e-4)
