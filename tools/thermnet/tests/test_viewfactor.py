"""Closed-form configuration factors, Earth view factor, Gebhart factors, MLI (books/S2 Ch. 4, 7; H2, H7)."""
import math

import numpy as np
import pytest

from c2o_thermnet import viewfactor as vf

H = (6371 + 513) / 6371


def test_catalogue_values_used_by_s2_ch04():
    assert vf.perpendicular_rectangles(1, 1, 1) == pytest.approx(0.20004, abs=5e-6)
    assert vf.parallel_rectangles(1, 1, 1) == pytest.approx(0.19982, abs=5e-6)
    assert vf.parallel_rectangles(2, 1, 0.5) == pytest.approx(0.50899, abs=5e-6)
    assert vf.perpendicular_rectangles(1, 1, 2) == pytest.approx(0.23285, abs=5e-6)
    assert vf.perpendicular_rectangles(1, 2, 1) == pytest.approx(0.11643, abs=5e-6)
    assert vf.coaxial_discs(1, 1, 1) == pytest.approx((3 - math.sqrt(5)) / 2, abs=1e-12)


def test_limiting_cases():
    # very close parallel plates see each other fully; far apart, F -> A/(pi c^2)
    assert vf.parallel_rectangles(100, 100, 0.01) == pytest.approx(1.0, abs=2e-4)
    a, c = 0.1, 50.0
    assert vf.parallel_rectangles(a, a, c) == pytest.approx(a * a / (math.pi * c * c), rel=1e-3)
    assert vf.coaxial_discs(0.01, 1, 1) == pytest.approx(1 / (1 + 1), rel=1e-3)   # disc element: R^2/(1+R^2)
    with pytest.raises(ValueError):
        vf.parallel_rectangles(1, 1, 0)


def test_reciprocity_and_enclosure():
    for l, w, h in ((1, 1, 2), (0.3, 0.7, 0.2), (2, 0.5, 1.5)):
        assert w * vf.perpendicular_rectangles(l, w, h) == pytest.approx(h * vf.perpendicular_rectangles(l, h, w), rel=1e-12)
    assert 1.0 * vf.coaxial_discs(1, 2, 1) == pytest.approx(4.0 * vf.coaxial_discs(2, 1, 1), rel=1e-12)
    F = vf.cube_enclosure()
    assert F.sum(1) == pytest.approx(np.ones(6), abs=2e-5)   # catalogue rounding of the closed forms
    assert vf.reciprocity_error(F, np.ones(6)) < 1e-15
    eps = np.array([0.9, 0.1, 0.5, 0.5, 0.5, 0.5])
    F = F / F.sum(1)[:, None]
    B = vf.gebhart(F, eps)
    assert B.sum(1) == pytest.approx(np.ones(6), abs=1e-12)
    eAB = vf.radiative_couplings(F, eps, np.ones(6))
    assert eAB == pytest.approx(eAB.T, abs=1e-12)


def test_s2_problem_4_4_gebhart():
    B = vf.gebhart(vf.cube_enclosure(), np.array([0.9, 0.1, 0.5, 0.5, 0.5, 0.5]))
    assert B[0, 1] == pytest.approx(0.0358, abs=5e-5) and B[1, 0] == pytest.approx(0.3220, abs=5e-5)
    assert 0.9 * B[0, 1] == pytest.approx(0.0322, abs=5e-5)


def test_plate_to_sphere_quadrature():
    hr = 1 / H
    for th, book in ((0, 0.8565), (math.pi / 4, 0.6322), (math.pi / 3, 0.5086), (math.pi / 2, 0.2647)):
        f = vf.plate_to_sphere(th, hr)
        assert f == pytest.approx(book, abs=5e-5)                       # books/S2 H2 and Ch. 4
        assert f == pytest.approx(vf.plate_to_sphere_numeric(th, hr), abs=3e-4)
    mu = np.linspace(-1, 1, 20001)
    avg = np.mean([vf.plate_to_sphere(math.acos(m), hr) for m in mu])
    assert avg == pytest.approx(vf.plate_to_sphere_average(hr), abs=1e-5)
    assert vf.plate_to_sphere_average(hr) == pytest.approx(0.3106, abs=5e-5)


def test_mli_ideal_and_lockheed():
    assert vf.mli_ideal(20, 0.03) == pytest.approx(7.25e-4, abs=5e-7)                     # H7, I1
    assert vf.mli_ideal(20, 0.031) == pytest.approx(7.50e-4, abs=5e-7)
    assert vf.mli_ideal(0, 0.03) == pytest.approx(vf.parallel_plates_eps_eff(0.03, 0.03))
    assert vf.mli_ideal(10, 0.03, 0.85, 0.05) == pytest.approx(1.48e-3, abs=5e-6)         # P7.1
    assert vf.mli_ideal(3, 0.05, 0.05, 0.05) == pytest.approx(vf.mli_ideal(3, 0.05))
    L = vf.mli_lockheed(20, 20, 290.0, 250.0)                                              # I2
    assert L["q_w_m2"] == pytest.approx(0.230, abs=5e-4) and L["solid_share"] == pytest.approx(0.43, abs=5e-3)
    assert L["eps_eff"] == pytest.approx(1.28e-3, abs=5e-6) and L["status"] == "engineering estimate"
    assert vf.mli_lockheed(20, 10, 290.0, 250.0)["eps_eff"] == pytest.approx(8.28e-4, abs=5e-6)
    # radiation term alone within 2 % of the ideal shield stack at eps_TR (I2 check)
    assert L["eps_eff_rad_only"] == pytest.approx(vf.mli_ideal(20, 0.031), rel=0.025)
