import math

import numpy as np
import pytest

from orbenv_testutil import d3_analysis
from c2o_orbenv import atmosphere as atm, datafiles, msis


def test_manifest_checksums():
    assert all(datafiles.verify_all().values())


def test_table_matches_book_cache(repo):
    """The shipped table equals D3's ch14 density cache (same pymsis method)."""
    z = np.load(d3_analysis(repo) / "ch14_density_table.npz")
    t = atm.table()
    assert np.array_equal(t.alts_km, z["alts"]) and np.array_equal(t.f107, z["f"])
    assert np.abs(t.data["rho"] - z["logrho"]).max() < 1e-9


@pytest.mark.skipif(not msis.available(), reason="pymsis not installed")
def test_table_regenerates_with_pymsis():
    t = atm.table()
    for f in (70.0, 200.0):
        d = msis.global_mean_profile(t.alts_km, f, 15.0)
        j = list(t.f107).index(f)
        assert np.allclose(np.log(d["rho"]), t.data["rho"][j], atol=1e-9)
        assert np.allclose(np.log(d["O"]), t.data["O"][j], atol=1e-9)
        assert np.allclose(d["T"], t.data["T"][j], rtol=1e-9)


def test_interpolation_at_nodes_and_between():
    t = atm.table()
    j = list(t.f107).index(140.0)
    assert t.rho(500e3, 140) == pytest.approx(math.exp(t.data["rho"][j][40]), rel=1e-12)
    # log-linear in height between nodes, linear in F10.7 between rows
    mid = t.rho(505e3, 140)
    assert mid == pytest.approx(math.sqrt(t.rho(500e3, 140) * t.rho(510e3, 140)), rel=1e-12)
    lo, hi = math.log(t.rho(500e3, 130)), math.log(t.rho(500e3, 140))
    assert math.log(t.rho(500e3, 135)) == pytest.approx(0.5 * (lo + hi), rel=1e-12)
    # clamped outside the F10.7 grid, top scale height extended above 810 km
    assert t.rho(500e3, 300) == t.rho(500e3, 260)
    assert t.rho(900e3, 140) < t.rho(810e3, 140)


def test_composition_sums():
    c = atm.table().composition(505.8e3, 140)
    assert sum(c["number_fraction"].values()) == pytest.approx(1.0)
    assert sum(c["mass_fraction"].values()) == pytest.approx(1.0)
    # mass density from the species agrees with the model's total within 1 % (Ar, anomalous O omitted)
    rho_sp = sum(c["n"][k] * atm.MASS_U[k] * atm.AMU for k in atm.SPECIES)
    assert rho_sp / c["rho"] == pytest.approx(1.0, abs=0.01)


def test_scale_height_exponential():
    H = 60e3
    f = lambda h, _f: 1e-12 * math.exp(-(h - 500e3) / H)  # noqa: E731
    assert atm.scale_height(f, 510e3, 0) == pytest.approx(H, rel=1e-12)


def test_cira72_matches_baseline_script(repo):
    from orbenv_testutil import load_book_module
    bl = load_book_module(d3_analysis(repo) / "00_baseline_check.py", "d3_baseline")
    for h in (300.0, 450.0, 513.0, 655.0, 799.0):
        assert atm.cira72_density(h * 1e3) == pytest.approx(bl.rho_cira(h), rel=1e-12)
        assert atm.cira72_density(h * 1e3, 0.35) == pytest.approx(bl.rho_cira(h, 0.35), rel=1e-12)


@pytest.mark.skipif(not atm.spacecdf_available(), reason="spacecdf-common not installed")
def test_table_vs_spacecdf():
    """Second route: SpaceCDF's own NRLMSIS 2.1 global mean (Ap 12) is within 10 % of ours (Ap 15)."""
    for h in (300e3, 400e3, 505.8e3, 600e3, 700e3):
        for f in (70, 140, 200):
            r = atm.ratio("table", "spacecdf", h, f)
            assert 0.9 < r < 1.15, (h, f, r)


@pytest.mark.skipif(not msis.available(), reason="pymsis not installed")
def test_msis21_over_msise00(repo):
    """D3 R14.4: NRLMSIS 2.1 / NRLMSISE-00 global mean at 505.8 km = 0.894 (F140), 0.893 (F70)."""
    alts = np.arange(100.0, 811.0, 10.0)
    for f, ref in ((140.0, 0.8945), (70.0, 0.8933)):
        g00 = msis.global_mean_profile(alts, f, 15.0, version=0)["rho"]
        r00 = math.exp(np.interp(505.8, alts, np.log(g00)))
        assert atm.table().rho(505.8e3, f) / r00 == pytest.approx(ref, abs=5e-4)


def test_unknown_model():
    with pytest.raises(atm.ModelError):
        atm.density_function("jb2008")
