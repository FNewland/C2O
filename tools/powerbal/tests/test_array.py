"""Array generation: closed forms against quadrature, limiting cases, Cauchy, peak."""
import math

import numpy as np
import pytest

from c2o_powerbal import array as A


def _geom(rng, law="track"):
    faces = {f: float(rng.uniform(0, 0.1)) for f in A.FACES}
    w = float(rng.uniform(0, 0.3))
    return A.ArrayGeometry(faces, w / 2, w / 2, law)


def test_k_stack_is_the_product():
    ls = A.LossStack(0.295, 0.85, -0.002, 301.15, 338.15, 0.97, 0.95, 0.0275, 3.0)
    by_hand = 1361 * 0.295 * 0.85 * (1 - 0.002 * 37) * 0.97 * 0.95
    assert ls.k_bol() == pytest.approx(by_hand, rel=1e-14)
    assert ls.age_factor() == pytest.approx(0.9175, abs=1e-15)
    assert ls.age_factor(law="compounded") == pytest.approx(0.9725 ** 3, rel=1e-14)
    assert ls.k() == pytest.approx(by_hand * 0.9175, rel=1e-14)
    with pytest.raises(ValueError):
        A.age_factor(0.1, 1, "exponential")


@pytest.mark.parametrize("seed", range(12))
def test_closed_form_matches_quadrature(seed):
    """Independent route: every face's closed-form average against 2 000 000-point quadrature (the eclipse step limits it to O(1/n)),
    for both beta signs, eclipse fractions from 0 to 0.45 (incl. phi_s < pi/2 never; > pi/2 always)."""
    rng = np.random.default_rng(seed)
    g = _geom(rng)
    beta = math.radians(rng.uniform(-80, 80))
    f = float(rng.uniform(0.0, 0.45))
    closed = A.orbit_average(g, 250.0, beta, f)
    num = A.orbit_average_numeric(g, 250.0, beta, f, n=2000000)
    for k in closed:
        assert closed[k] == pytest.approx(num[k], rel=5e-6, abs=1e-6), k


def test_profile_mean_and_sunlit_average(eos):
    g, ls, oc = eos["geom"], eos["ls"], eos["oc"]
    b, f, _ = eos["sweep"].case("worst_beta")
    t, p = A.profile(g, ls.k(), b, f, oc.period_s, 1.0)
    avg = A.total(A.orbit_average(g, ls.k(), b, f))
    assert p.mean() == pytest.approx(avg, rel=2e-4)
    assert A.sunlit_average(g, ls.k(), b, f) == pytest.approx(p[p > 0].mean(), rel=2e-3)


def test_fixed_wing_limiting_cases():
    """A fixed wing facing zenith (theta = 90 deg) behaves as extra +Z area; theta = 0 as +X area."""
    rng = np.random.default_rng(7)
    for theta, face in ((90.0, "pz"), (0.0, "px")):
        g = A.ArrayGeometry({f: 0.0 for f in A.FACES}, 0.05, 0.05, "fixed", math.radians(theta))
        ref = A.ArrayGeometry({**{f: 0.0 for f in A.FACES}, face: 0.10}, 0, 0, "none")
        b, fe = math.radians(rng.uniform(-60, 60)), 0.35
        assert A.total(A.orbit_average(g, 300, b, fe)) == pytest.approx(
            A.total(A.orbit_average(ref, 300, b, fe)), abs=1e-5)


def test_wings_none_and_beta_zero_symmetry():
    g = A.ArrayGeometry({"py": 0.03, "my": 0.03}, 0.1, 0.1, "none")
    assert A.orbit_average(g, 300, 0.0, 0.35)["wings"] == 0.0
    assert A.orbit_average(g, 300, 0.0, 0.35)["py"] == 0.0     # side faces see nothing at beta 0


def test_cauchy_quarter_for_any_convex_box():
    from c2o_powerbal.benchfns import cauchy_cube
    assert cauchy_cube() == pytest.approx(1.5, rel=1e-6)
    assert A.tumbling_average(0.2, 300.0, 0.0) == pytest.approx(0.2 * 300 / 4)


def test_peak_against_dense_grid(eos):
    g, k = eos["geom"], eos["ls"].k_bol()
    pk, phi = A.peak(g, k, 0.0)
    grid = np.linspace(-math.pi, math.pi, 400001)
    dense = sum(A.instantaneous(g, k, 0.0, grid).values()).max()
    assert pk == pytest.approx(dense, rel=1e-9) and pk >= dense - 1e-9
    # closed form at beta 0: wings + sqrt(Az^2 + Ax^2) (S3 ch. 2)
    a = g.faces
    assert pk == pytest.approx(k * (g.wing_area + math.hypot(a["pz"], a["px"])), rel=1e-9)


def test_wing_area_for_is_the_inverse():
    g = A.ArrayGeometry({"px": 0.06, "mx": 0.06, "pz": 0.018, "my": 0.03}, 0.0, 0.0, "track")
    b, f = math.radians(-30), 0.36
    a = A.wing_area_for(40.0, g, 267.0, b, f)
    assert A.total(A.orbit_average(g.with_wing_area(a), 267.0, b, f)) == pytest.approx(40.0, rel=1e-12)
