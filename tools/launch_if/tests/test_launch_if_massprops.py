"""Mass properties: CG, shifts, box use, box inertia, tip-off, each with a second route."""
import math

import numpy as np
import pytest

from c2o_launch_if.massprops import (box_inertia, box_use, cg_after_removal, cg_shift, composite_cg,
                                     tipoff_rate, tipoff_rate_closed_form)


def test_composite_cg_against_numpy():
    rng = np.random.default_rng(1)
    m = rng.uniform(0.1, 3, 12)
    r = rng.normal(size=(12, 3))
    _, cg = composite_cg(zip(m, r))
    assert cg == pytest.approx(np.average(r, axis=0, weights=m), rel=1e-12)


def test_removal_against_rebuild():
    rng = np.random.default_rng(2)
    m = rng.uniform(0.1, 3, 6)
    r = rng.normal(size=(6, 3))
    M, cg = composite_cg(zip(m, r))
    M2, cg2 = cg_after_removal(M, cg, m[-1], r[-1])
    M3, cg3 = composite_cg(zip(m[:-1], r[:-1]))
    assert M2 == pytest.approx(M3) and cg2 == pytest.approx(cg3, abs=1e-12)


def test_shift_against_composite():
    M, cg, mi, d = 12.4, (0.0, -0.0051, 0.0004), 0.6, 0.03
    s = cg_shift(mi, d, M)
    _, c = composite_cg([(M, cg), (-mi, (0, 0, 0)), (mi, (0, d, 0))])
    assert s == pytest.approx(c[1] - cg[1], rel=1e-12)


def test_box_use_axis_map():
    use = box_use((0.0, -0.0051, 0.0004), {"x": 0.045, "y": 0.020, "z": 0.070}, {"x": "y", "y": "x", "z": "z"})
    assert use["y"] == pytest.approx(5.1 / 45) and use["x"] == 0


def test_box_inertia_monte_carlo():
    rng = np.random.default_rng(20261204)
    dims = np.array([0.100, 0.226, 0.366])
    p = (rng.random((400_000, 3)) - 0.5) * dims
    mc = 12.0 * np.array([np.mean(p[:, 1] ** 2 + p[:, 2] ** 2), np.mean(p[:, 0] ** 2 + p[:, 2] ** 2),
                          np.mean(p[:, 0] ** 2 + p[:, 1] ** 2)])
    assert box_inertia(12.0, dims) == pytest.approx(mc, rel=5e-3)


def test_tipoff_tensor_against_closed_form():
    I = [[0.18, 0, 0], [0, 0.15, 0], [0, 0, 0.06]]
    w = tipoff_rate(12.4, 1.5, [0.0, -0.0051, 0.0], I)
    assert abs(w[0]) == pytest.approx(tipoff_rate_closed_form(12.4, 1.5, 0.0051, 0.18), rel=1e-12)
    assert w[1] == pytest.approx(0) and w[2] == pytest.approx(0)
    # an offset along the impulse makes no torque
    assert np.allclose(tipoff_rate(12.4, 1.5, [0, 0, 0.01], I), 0)
    assert math.degrees(abs(w[0])) == pytest.approx(30.19, abs=0.01)
