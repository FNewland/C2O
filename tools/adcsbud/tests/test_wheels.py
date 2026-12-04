"""Wheel envelopes, triggers and subsets (books/S4 H4, WE6.1, Table 6.2)."""
import math

import numpy as np
import pytest

from c2o_adcsbud import wheels as W

H = 5.2e-5 * 5500 * W.RPM
A = W.pyramid(math.radians(30))
BIAS = 5.2e-5 * 1200 * W.RPM * np.array([1, -1, 1, -1])


def test_capacity_and_axis_envelopes():
    assert H * 1e3 == pytest.approx(29.95, abs=0.005)
    ex = [W.envelope_exact(A, H, e) for e in np.eye(3)]
    assert ex[0] == pytest.approx(4 * math.cos(math.radians(30)) * math.cos(math.pi / 4) * H, rel=1e-12)
    assert ex[2] == pytest.approx(4 * math.sin(math.radians(30)) * H, rel=1e-12)
    assert [round(x * 1e3, 1) for x in ex] == [73.4, 73.4, 59.9]
    assert [round(W.envelope_exact(A, 0.002, e) * 1e3, 2) for e in np.eye(3)] == [4.90, 4.90, 4.00]


def test_lp_and_facets_agree_everywhere():
    for d in W.sphere_directions(300):
        assert W.envelope(A, H, d) == pytest.approx(W.envelope_exact(A, H, d), rel=1e-7)


def test_inscribed_exact_vs_sampling():
    ins, d = W.inscribed(A, H)
    assert ins * 1e3 == pytest.approx(46.4, abs=0.05)                              # WE6.1
    sampled = min(W.envelope_exact(A, H, x) for x in W.sphere_directions(4000))
    assert ins <= sampled + 1e-12 and sampled == pytest.approx(ins, rel=2e-3)
    assert W.envelope(A, H, d) == pytest.approx(ins, rel=1e-7)


def test_trigger_closed_form_and_bisection():
    for d in W.sphere_directions(200):
        assert W.trigger_momentum_exact(A, H, d, 0.7, BIAS) == pytest.approx(
            W.trigger_momentum(A, H, d, 0.7, BIAS), rel=1e-9)
    t = [W.trigger_momentum_exact(A, H, e, 0.7, BIAS) * 1e3 for e in np.eye(3)]
    assert [round(x, 1) for x in t] == [35.3, 35.3, 28.9]
    assert W.trigger_momentum_exact(A, H, [0, 0, 1], 0.7, None) * 1e3 == pytest.approx(41.9, abs=0.05)
    assert W.trigger_momentum_exact(A, H, [0, 0, 1], 0.7, BIAS) == pytest.approx(2 * (0.7 * H - BIAS[0]))
    assert round(W.worst_trigger(A, H, 0.7, BIAS)[0] * 1e3, 1) == 18.9


def test_three_of_four():
    subs = W.subsets(A, H)
    assert all(s["condition"] == pytest.approx(2.175, abs=5e-4) for s in subs)
    assert [round(x * 1e3, 1) for x in subs[0]["envelope_xyz_Nms"]] == [36.7, 36.7, 29.9]
    assert round(subs[0]["inscribed_Nms"] * 1e3, 1) == 23.2
    assert np.allclose(np.linalg.svd(A, compute_uv=False), [math.sqrt(1.5), math.sqrt(1.5), 1.0])
    assert np.linalg.norm(A @ W.null_vector(A)) < 1e-12


def test_orbits_to_threshold():
    assert W.orbits_to_threshold(0.7 * 4 * 0.5 * H, 3.67e-3) == pytest.approx(11.4, abs=0.05)   # H4
    assert W.orbits_to_threshold(18.9e-3, 3.67e-3) == pytest.approx(5.1, abs=0.05)              # WE6.1
    assert W.orbits_to_threshold(1.0, 0.0) == math.inf
