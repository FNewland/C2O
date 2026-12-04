"""Quaternion algebra and attitude from vector observations."""
import math

import numpy as np
import pytest

import gnc_lab_testutil  # noqa: F401
from c2o_gnc_lab import quat as Q
from c2o_gnc_lab import wahba as W

STARS = [[1, 0, 0], [0.997121, 0.07584, 0], [0.997121, 0, 0.07584], [0.997121, -0.07584, 0],
         [0.997121, 0, -0.07584]]


def test_quaternion_identities():
    rng = np.random.default_rng(91)
    for _ in range(2000):
        p, q = Q.random_quaternion(rng), Q.random_quaternion(rng)
        assert np.allclose(Q.dcm(Q.qmul(p, q)), Q.dcm(p) @ Q.dcm(q), atol=1e-12)
        assert np.allclose(Q.dcm(Q.from_dcm(Q.dcm(p))), Q.dcm(p), atol=1e-12)
        A = Q.dcm(p)
        assert np.allclose(A @ A.T, np.eye(3), atol=1e-12) and np.linalg.det(A) == pytest.approx(1.0)
        a, b = rng.normal(size=3), rng.normal(size=3)
        assert np.allclose(Q.cross3(a, b), np.cross(a, b))
    # small error convention: dcm(q_true) = (I - [dtheta x]) dcm(q_est)
    q = Q.random_quaternion(rng)
    d = np.array([1e-6, -2e-6, 3e-6])
    qt = Q.qmul(Q.from_rotvec(d), q)
    assert np.allclose(Q.error(qt, q), d, atol=1e-15)
    assert np.allclose(Q.dcm(qt), (np.eye(3) - Q.skew(d)) @ Q.dcm(q), atol=1e-11)
    # exact propagation against RK4 of q' = 1/2 Omega(w) q
    w = np.array([0.01, -0.02, 0.03])
    q0 = Q.random_quaternion(rng)
    qe = Q.propagate(q0, w, 10.0)
    qq, h = q0.copy(), 0.01
    for _ in range(1000):
        k1 = Q.qdot(qq, w); k2 = Q.qdot(qq + h / 2 * k1, w)
        k3 = Q.qdot(qq + h / 2 * k2, w); k4 = Q.qdot(qq + h * k3, w)
        qq = qq + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    assert Q.angle_between(qe, qq / np.linalg.norm(qq)) < 1e-12


def test_nadir_attitude_axes():
    r, v = np.array([7e6, 0, 0]), np.array([0, 7.5e3, 0.0])
    C = Q.dcm(Q.nadir_attitude(r, v))
    assert np.allclose(C @ (-r / 7e6), [0, 0, -1])        # -Z is nadir
    assert np.allclose(C @ np.array([0, 1.0, 0]), [1, 0, 0], atol=1e-12)   # +X along velocity
    assert np.allclose(C @ np.array([0, 0, 1.0]), [0, 1, 0], atol=1e-12)   # +Y orbit normal


def test_solvers_agree_noise_free():
    rng = np.random.default_rng(7)
    for _ in range(200):
        qt = Q.random_quaternion(rng)
        r = [rng.normal(size=3) for _ in range(4)]
        b = [Q.dcm(qt) @ (x / np.linalg.norm(x)) for x in r]
        for fn in (W.q_method, W.quest, W.svd_method):
            assert Q.angle_between(fn(b, r), qt) < 1e-8
        assert Q.angle_between(W.triad(b[0], b[1], r[0], r[1]), qt) < 1e-9
        assert W.loss(W.q_method(b, r), b, r) == pytest.approx(0.0, abs=1e-14)
    # 180 deg rotation: QUEST needs a sequential rotation
    qt = Q.from_axis_angle([0, 0, 1], math.pi)
    r = [np.array([1.0, 0, 0]), np.array([0, 1.0, 0])]
    b = [Q.dcm(qt) @ x for x in r]
    assert Q.angle_between(W.quest(b, r), qt) < 1e-9
    # averaging two attitudes 2 deg apart about one axis gives the midpoint
    q1, q2 = Q.from_axis_angle([0, 0, 1], 0.0), Q.from_axis_angle([0, 0, 1], math.radians(2))
    assert Q.angle_between(W.average([q1, q2]), Q.from_axis_angle([0, 0, 1], math.radians(1))) < 1e-12


def test_star_tracker_scenario_published():
    """Markley and Mortari (2000) Eq. (88): P = diag[1565, 7.2, 7.2] arcsec2 at 6 arcsec."""
    P = W.covariance(STARS, 6 * Q.ARCSEC) / Q.ARCSEC ** 2
    d = np.diag(P)
    assert d[0] == pytest.approx(1565, abs=1.0) and d[1:] == pytest.approx([7.2, 7.2], abs=0.05)
    assert np.allclose(P - np.diag(np.diag(P)), 0, atol=1e-9)


def test_star_tracker_scenario_monte_carlo():
    """Second route: Monte Carlo RSS of three optimal solvers against the covariance and
    against the published Table 1 (x 38.41, yz 3.829 arcsec over 1000 cases)."""
    sd = np.sqrt(np.diag(W.covariance(STARS, 6 * Q.ARCSEC))) / Q.ARCSEC
    for solver in ("q_method", "quest", "svd"):
        r = W.monte_carlo(STARS, 6 * Q.ARCSEC, 1000, 2000, solver)
        rss = np.array(r["rss_axis_rad"]) / Q.ARCSEC
        assert rss == pytest.approx(sd, rel=0.08)
        assert rss[0] == pytest.approx(38.41, rel=0.08)
        assert r["rss_cross_rad"] / Q.ARCSEC == pytest.approx(3.829, rel=0.08)
        assert 3.0 < r["loss_mean"] < 4.0        # 2L ~ chi2(2n - 3 = 7): mean L = 3.5


def test_triad_covariance_against_monte_carlo():
    for sep, rss_book, about_book in ((90, 3.46, 2.00), (30, 6.00, 5.29), (10, 16.41, 16.17)):
        th = math.radians(sep)
        b1, b2 = np.array([1.0, 0, 0]), np.array([math.cos(th), math.sin(th), 0])
        P = W.triad_covariance(b1, b2, 2 * Q.DEG, 2 * Q.DEG)
        assert math.sqrt(np.trace(P)) / Q.DEG == pytest.approx(rss_book, abs=0.005)
        assert math.sqrt(P[0, 0]) / Q.DEG == pytest.approx(about_book, abs=0.005)
        Cm = W.triad_error_mc(b1, b2, 2 * Q.DEG, 2 * Q.DEG, 20000, sep)
        # the linear covariance holds while the noise is small against the separation;
        # at 10 deg with 2 deg noise the Monte Carlo is 5 % larger (nonlinearity)
        assert math.sqrt(np.trace(Cm)) == pytest.approx(math.sqrt(np.trace(P)), rel=0.02 if sep >= 30 else 0.07)
