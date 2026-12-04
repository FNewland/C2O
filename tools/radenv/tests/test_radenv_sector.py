"""Sector analysis: the D3 OBC case, limiting cases, convergence."""
import numpy as np
import pytest

from radenv_testutil import book_json, case
from c2o_radenv import dose, sector


def test_fib_dirs_unit_and_balanced():
    d = sector.fib_dirs(5000)
    assert np.linalg.norm(d, axis=1) == pytest.approx(np.ones(5000))
    assert np.abs(d.mean(axis=0)).max() < 1e-3


def test_six_faces_sum_to_one():
    for half in ((0.05, 0.113, 0.183), (0.1, 0.1, 0.1), (0.01, 0.2, 0.5)):
        assert sum(sector.six_face_fractions(half).values()) == pytest.approx(1.0, abs=1e-12)
    cube = sector.six_face_fractions((0.1, 0.1, 0.1))
    assert cube["px"] == pytest.approx(1 / 6)


def test_uniform_cube_bounds():
    """Equal walls, no boxes: every path lies between the wall and sqrt(3) x wall,
    so the sector dose lies between the sphere doses at those two thicknesses."""
    dd = dose.dose_depth(dose.environment(3.0, 0.95))
    m = sector.BoxModel((0.1, 0.1, 0.1), {f: 0.675 for f in sector.FACES})
    r = sector.analyse(m, dd.sphere, n_rays=4000, threshold_g_cm2=0.675)
    lo, hi = float(dd.sphere(np.array([0.675 * 3 ** 0.5]))[0]), float(dd.sphere(np.array([0.675]))[0])
    assert lo < r["sector_dose_rad"] < hi
    assert r["sigma_min_g_cm2"] == pytest.approx(0.675, rel=1e-3)
    # second formula for the slant path from the centre of a cube: wall / max(|d_x|, |d_y|, |d_z|)
    sig, _ = m.areal_density((0, 0, 0), sector.fib_dirs(200000))
    assert sig.mean() / 0.675 == pytest.approx(np.mean(1 / np.max(np.abs(sector.fib_dirs(200000)), axis=1)), rel=1e-9)


def test_box_chord():
    d = np.array([[1.0, 0, 0], [0, 1.0, 0], [np.sqrt(0.5), np.sqrt(0.5), 0]])
    L = sector.box_chord(np.zeros(3), d, np.array([0.1, -1, -1]), np.array([0.3, 1, 1]))
    assert L == pytest.approx([0.2, 0.0, 0.2 * np.sqrt(2)])


def test_obc_case_reproduces_d3(d3):
    b = book_json(d3, "ch06_sector.out.json")
    r = case("eosat1_sector_obc.yaml")
    for k in ("3yr_0.95", "2yr_0.95", "3yr_0.9"):
        assert r.data[k]["sector_dose_rad"] == pytest.approx(b[k]["sector_dose_rad"], rel=1e-6)
        assert r.data[k]["walls_only_rad"] == pytest.approx(b[k]["walls_only_rad"], rel=1e-6)
        assert r.data[k]["share_by_face"]["px"] == pytest.approx(b[k]["share_by_face"]["px"], rel=1e-6)
    assert r.data["3yr_0.95"]["dose_walls_at_threshold_rad"] == pytest.approx(b["optionA_dose_3yr_95_rad"], rel=1e-6)
    assert r.data["3yr_0.95"]["enclosure"]["dose_rad"] == pytest.approx(b["enclosure"]["dose_3yr_95_rad"], rel=1e-6)
    assert r.data["3yr_0.95"]["converge_1800_rays_rad"] == pytest.approx(b["sector_1800_rays_rad"], rel=1e-6)
    sig = np.load(d3 / "data" / "ch06_sector_sigma.npy")[:, 3]
    assert r.data["_sigma"] == pytest.approx(sig, rel=1e-12)
    assert r.passed


def test_too_few_rays_refused():
    m = sector.BoxModel((0.1, 0.1, 0.1), {f: 0.5 for f in sector.FACES})
    with pytest.raises(ValueError):
        sector.analyse(m, lambda x: x, n_rays=1000)
