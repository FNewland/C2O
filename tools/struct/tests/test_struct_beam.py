"""Sections, bending, columns and beam frequencies (S1 Ch. 5, NUMBERS N5)."""
import math

import numpy as np
import pytest

from struct_testutil import book_out, examples  # noqa: F401
from c2o_struct import beam as B
from c2o_struct.modal import StickModel
from c2o_struct.sections import box_from_rails, closed_cell_torsion, equal_angle, rectangle, tube


def test_equal_angle_against_hand_and_mohr():
    a = equal_angle(8.5e-3, 2.0e-3)
    assert a["A"] * 1e6 == pytest.approx(2 * 8.5 * 2 - 4)                                   # N5.1 A = 30
    assert a["uc"] * 1e3 == pytest.approx(2.84, abs=0.005)
    assert a["Iu"] * 1e12 == pytest.approx(184.5, abs=0.05)
    assert (a["Imin"] * 1e12, a["Imax"] * 1e12) == pytest.approx((82.7, 286.3), abs=0.05)
    assert a["Imax"] + a["Imin"] == pytest.approx(a["Iu"] + a["Iv"], rel=1e-12)             # invariant
    # independent route: rotate the tensor numerically and take the eigenvalues
    lam = np.linalg.eigvalsh(np.array([[a["Iu"], a["Iuv"]], [a["Iuv"], a["Iv"]]]))
    assert lam == pytest.approx([a["Imin"], a["Imax"]], rel=1e-12)
    assert a["r_min"] * 1e3 == pytest.approx(1.66, abs=0.005) and a["J"] * 1e12 == pytest.approx(40.0)


def test_tube_and_rectangle():
    t = tube(8e-3, 1e-3)
    assert (t["A"] * 1e6, t["I"] * 1e12) == pytest.approx((22.0, 137.4), abs=0.05)          # N5.3
    assert t["J"] / t["J_slit"] == pytest.approx(37.5, abs=0.05)
    assert t["J_thin"] / t["J_slit"] == pytest.approx(3 * (3.5 / 1.0) ** 2)                 # 3 (r_m/t)^2
    r = rectangle(0.01, 0.02)
    assert r["I"] == pytest.approx(0.01 * 0.02 ** 3 / 12)


def test_box_and_torsion():
    a = equal_angle(8.5e-3, 2.0e-3)
    bx = box_from_rails(a, 0.05, 72e9, 72e9 / 2.66, 1e-3, 0.4)
    assert bx["I"] * 1e12 == pytest.approx(4 * (184.5 + 30 * 47.16 ** 2), rel=2e-4)          # N5.4 by hand
    assert bx["EI"] == pytest.approx(19268, abs=1) and bx["GA"] == pytest.approx(2.04e6, rel=0.005)
    by = box_from_rails(a, 0.113, 72e9, 72e9 / 2.66, 1e-3, 0.4)
    assert by["EI"] == pytest.approx(104898, abs=1)                                           # N5.5
    tc = closed_cell_torsion(bx["web_depth"], by["web_depth"], 1e-3, 0.4)
    assert tc["A_enclosed"] == pytest.approx(0.02078, abs=1e-5)                               # N5.24
    assert tc["J"] * 1e12 == pytest.approx(1.098e6, rel=1e-3)


def test_bending_closed_forms_against_beam_fe():
    """Independent route: static solve of the stick-model stiffness under the same uniform load."""
    L, EI, W = 0.366, 19267.7, 2067.2
    for bc, sup in (("pinned", "pinned-pinned"), ("fixed", "fixed-fixed")):
        sm = StickModel(L, EI, None, 120, bc)
        sm.add_mass("load", W / 9.80665, 0.0, "dist")
        K, m, _, _ = sm.matrices()
        u = np.linalg.solve(K, m * 9.80665)
        assert u.max() == pytest.approx(B.bending(sup, L, EI, W=W)["deflection"], rel=1e-3)
    bm = B.bending("pinned", L, EI, W=W)
    assert bm["M_max"] == pytest.approx(94.6, abs=0.05) and bm["V_max"] == pytest.approx(1034, abs=0.5)  # N5.6
    # N5.6 prints 63.1 N m; W L / 12 = 2067.24 x 0.366 / 12 = 63.05 N m (rounding in the book)
    assert B.bending("fixed", L, EI, W=2067.24)["M_max"] == pytest.approx(63.05, abs=0.005)
    c = B.bending("cantilever", 1.0, 1.0, P=3.0)
    assert (c["M_max"], c["deflection"]) == pytest.approx((3.0, 1.0))


def test_columns():
    E, sy = 72e9, 435e6
    lt = B.transition_slenderness(E, sy)
    assert lt == pytest.approx(57.2, abs=0.05)                                                # N5.10
    # the Johnson parabola is tangent to Euler at the transition, where both equal sy / 2
    assert B.euler_stress(E, lt) == pytest.approx(sy / 2) and B.johnson_stress(E, sy, lt) == pytest.approx(sy / 2)
    a = equal_angle(8.5e-3, 2e-3)
    c = B.column(E, sy, a["A"], a["r_min"], 0.122, "pinned")
    assert (round(c["slenderness"], 1), round(c["sigma_cr"] / 1e6, 1), round(c["P_cr"])) == (73.5, 131.7, 3951)
    u = B.column(E, sy, a["A"], a["r_min"], 0.366, "pinned")
    assert u["sigma_cr"] == pytest.approx(c["sigma_cr"] / 9, rel=1e-12)                       # N5.12 check
    short = B.column(E, sy, a["A"], a["r_min"], 0.05, "pinned")
    assert short["governing"] == "Johnson"
    assert B.euler_load(1.0, 1.0, 1.0, "fixed-free") == pytest.approx(math.pi ** 2 / 4)
    assert B.plate_buckling_stress(E, 0.33, 3.75) / 1e6 == pytest.approx(2032, abs=1)        # N5.13
    assert B.plate_buckling_stress(E, 0.33, 10.125) / 1e6 == pytest.approx(279, abs=0.5)     # N5.14


@pytest.mark.parametrize("bc,smbc", [("fixed-fixed", "fixed"), ("pinned-pinned", "pinned"), ("fixed-free", "cantilever")])
def test_beam_frequency_closed_form_against_fe(bc, smbc):
    EI, m, L = 19267.7, 12.40, 0.366
    sm = StickModel(L, EI, None, 200, smbc)
    sm.add_mass("beam", m, 0.0, "dist")
    assert sm.solve().f[0] == pytest.approx(B.bending_frequency(EI, m / L, L, bc), rel=2e-3)


def test_box_frequencies_reproduce_s1():
    EI, GA, m, L = 19267.704, 2042345.86, 12.40, 0.366
    fb, fs = B.bending_frequency(EI, m / L, L, "fixed"), B.shear_frequency(GA, m / L, L)
    assert (round(fb, 1), round(fs, 1), round(B.dunkerley(fb, fs), 1)) == (633.9, 335.4, 296.5)   # N5.16-18
    assert round(B.dunkerley(B.bending_frequency(EI, m / L, L, "pinned"), fs), 1) == 214.8
    # independent route for the shear beam: Timoshenko FE with EI x 1e6 (S1 N5.17 check)
    sm = StickModel(L, EI * 1e6, GA, 200, "fixed")
    sm.add_mass("beam", m, 0.0, "dist")
    assert sm.solve().f[0] == pytest.approx(fs, rel=2e-3)


def test_eosat1_beam_example(examples, book_out):
    r = examples("eosat1_beam_frame.yaml")
    bx, by = r.data["bending"]["x"], r.data["bending"]["y"]
    assert (round(bx["sigma_rail_MPa"], 1), round(bx["q_web_N_per_mm"], 2), round(bx["tau_web_MPa"], 1)) == (16.7, 5.48, 13.7)
    assert (round(bx["mos_yield_rail"], 1), round(bx["mos_ultimate_rail"], 1), round(bx["mos_yield_web"], 1)) == (14.8, 15.2, 10.1)
    assert (round(by["sigma_rail_MPa"], 2), round(by["mos_ultimate_rail"], 1)) == (7.15, 36.7)      # N5.8
    ax = r.data["axial"]
    assert (round(ax["sigma_MPa"], 1), round(ax["P_required_ultimate_N"]), round(ax["mos_yield"], 1)) == (10.1, 570, 25.0)
    cols = r.data["columns"]
    assert round(cols["braced at the deck ribs"]["mos_buckling"], 2) == 5.93                    # N5.11
    assert round(cols["unbraced"]["mos_buckling"], 2) == -0.23                                  # N5.12
    assert not r.passed                       # the unbraced rail fails on purpose (S1 WE 5.3)
    b5 = book_out("ch05_beams")
    assert bx["sigma_rail_MPa"] * 1e6 == pytest.approx(b5["WE5.1"]["cases"]["x"]["sigma_rail"], rel=1e-9)
    assert r.data["frequencies"]["x"]["fixed"]["combined"] == pytest.approx(b5["WE5.3"]["x"]["f_combined_ff"], rel=1e-6)  # book uses (beta L)^2 = 22.3733
