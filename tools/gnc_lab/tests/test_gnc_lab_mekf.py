"""MEKF, single-axis Riccati steady state, coast, consistency."""
import math

import numpy as np
import pytest

import gnc_lab_testutil  # noqa: F401
from c2o_gnc_lab import mekf as M
from c2o_gnc_lab import montecarlo as MC
from c2o_gnc_lab import quat as Q

D, A = Q.DEG, Q.ARCSEC
ARW, SB, TAU = 0.001 * D, 2.8e-5 * D, 1800.0
FLOOR = math.hypot(3, 15) * A
G = M.GyroModel(ARW, SB, TAU)


def test_riccati_two_routes():
    for n in (1, 4):
        sm = M.measurement_sigma(6 * A, n, FLOOR)
        s = M.steady_state_axis(ARW, sm, 1.0, sigma_b=SB, tau=TAU)
        it = M.steady_state_iterated(ARW, sm, 1.0, sigma_b=SB, tau=TAU, n_steps=40000)
        assert s.prior_angle == pytest.approx(it.prior_angle, rel=1e-9)
        assert s.post_angle == pytest.approx(it.post_angle, rel=1e-9)
        cont = M.continuous_closed_form(ARW, sm, 1.0, math.sqrt(2 * SB ** 2 / TAU))
        assert s.post_angle < cont < s.prior_angle           # books/S4 WE8.1
    # Markley (2000) numerical example: bias sigma 0.0467-0.0468 urad/s for 0.01-100 s
    for dt in (0.01, 0.1, 1.0, 10.0, 100.0):
        b = M.steady_state_axis(7.27e-6, 15e-6, dt, sigma_u=3e-10, exact_q=True).post_bias
        assert 0.0467e-6 <= b <= 0.0468e-6
    assert math.sqrt(7.27e-6 * 3e-10) == pytest.approx(0.0467e-6, abs=5e-11)   # common limit


def test_s4_table_8_1():
    s1 = M.steady_state_axis(ARW, M.measurement_sigma(6 * A, 1, FLOOR), 1.0, sigma_b=SB, tau=TAU)
    s4 = M.steady_state_axis(ARW, M.measurement_sigma(6 * A, 4, FLOOR), 1.0, sigma_b=SB, tau=TAU)
    assert (round(s1.prior_angle / A, 2), round(s1.post_angle / A, 2)) == (8.13, 7.29)
    assert round(s4.prior_angle / A, 2) == 7.95
    assert round(s1.post_bias / D * 3600, 3) == pytest.approx(0.083, abs=0.0005)


def test_filter_converges_to_riccati():
    """The 6-state filter at zero rate reaches the single-axis DARE prior on each axis."""
    sm = M.measurement_sigma(6 * A, 1, FLOOR)
    f = M.MEKF(G, P=np.diag([(100 * A) ** 2] * 3 + [SB ** 2] * 3))
    for _ in range(3000):
        f.propagate(np.zeros(3), 1.0)
        prior = np.sqrt(np.diag(f.P)[:3])
        f.update_quaternion(f.q, sm ** 2 * np.eye(3))
    ss = M.steady_state_axis(ARW, sm, 1.0, sigma_b=SB, tau=TAU)
    assert prior == pytest.approx([ss.prior_angle] * 3, rel=0.01)


def test_vector_update_corrects_the_right_axis():
    """books/S4 WE8.5 (a): a 1 deg error about X seen through a vector along Z is corrected
    about X, with no residual."""
    f = M.MEKF(G, P=np.diag([(2 * D) ** 2] * 3 + [1e-12] * 3))
    q_true = np.array([0, 0, 0, 1.0])
    f.q = Q.from_rotvec([math.radians(1.0), 0, 0])
    r = np.array([0, 1.0, 0])
    f.update_vector(Q.dcm(q_true) @ r, r, 1e-4)
    e = Q.error(q_true, f.q)
    # one linear update removes the error to second order (residual ~ theta^2 / 4)
    assert abs(e[0]) < 0.01 * math.radians(1) and abs(e[1]) < 1e-6 and abs(e[2]) < 1e-6


def test_nees_matched_and_mismatched():
    """books/S4 WE8.2: case A (matched) inside the 50-run band, ARW 1.5x outside."""
    sm = M.measurement_sigma(6 * A, 1, FLOOR)
    lo, hi = M.chi2_band(3, 50)
    assert (round(lo, 2), round(hi, 2)) == (2.36, 3.72)

    def mean_nees(scale):
        gt = M.GyroModel(ARW * scale, SB, TAU)
        v = []
        for s in MC.child_seeds(800, 50):
            r = M.nees_run(gt, G, sm, [0, 0.0632 * D, 0], 600.0, 1.0, s)
            e = r["angle_error"]
            v.append(e @ np.linalg.solve(r["P"][:3, :3], e))
        return float(np.mean(v))
    assert lo <= mean_nees(1.0) <= hi
    assert mean_nees(1.5) > hi


def test_coast_closed_form_against_filter():
    """WE8.4: random-walk bound 0.0851 deg per axis, 0.442 deg 3 sigma at 35.2 min; the
    closed form equals the 6-state filter propagated without updates (random-walk bias)."""
    ss = M.steady_state_axis(ARW, M.measurement_sigma(6 * A, 1, FLOOR), 1.0, sigma_b=SB, tau=TAU)
    su = math.sqrt(2 * SB ** 2 / TAU)
    t = 35.2 * 60
    s = M.coast_sigma(ss.post_angle, ss.post_bias, t, ARW, su)
    assert s / D == pytest.approx(0.0851, abs=0.0002)
    assert 3 * math.sqrt(3) * s / D == pytest.approx(0.442, abs=0.001)
    g_rw = M.GyroModel(ARW, 0.0, math.inf, su)
    f = M.MEKF(g_rw, P=np.diag([ss.post_angle ** 2] * 3 + [ss.post_bias ** 2] * 3))
    for _ in range(int(t)):
        f.propagate(np.zeros(3), 1.0)
    assert math.sqrt(f.P[0, 0]) == pytest.approx(s, rel=0.02)


def test_tracker_fusion_and_gate():
    c1 = M.tracker_covariance([0, 0, 1], 6 * A, 40 * A)
    c2 = M.tracker_covariance([0, math.sqrt(0.5), math.sqrt(0.5)], 6 * A, 40 * A)
    s = np.sqrt(np.diag(M.fuse_trackers([c1, c2]))) / A
    assert s == pytest.approx([4.24, 5.82, 9.79], abs=0.005)
    assert s[0] == pytest.approx(6 / math.sqrt(2), rel=1e-12)
    assert M.gate_threshold(3, 5.89e-6) == pytest.approx(27.0, abs=0.01)   # WE8.3
