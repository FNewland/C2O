"""Stick models, effective masses, Rayleigh and Dunkerley (S1 Ch. 5 and 8)."""
import math

import numpy as np
import pytest

from struct_testutil import book_out, examples  # noqa: F401
from c2o_struct.modal import StickModel, bench_cantilever_f1


def test_two_dof_closed_form():
    """Two masses on a massless pinned-pinned beam: eigenvalues of the 2 x 2 flexibility problem."""
    L, EI, m = 1.0, 1000.0, 2.0
    sm = StickModel(L, EI, None, 30, "pinned").add_mass("a", m, L / 3).add_mass("b", m, 2 * L / 3)
    r = sm.solve()
    # flexibility of a pinned beam (load at a, deflection at x <= a): b x (L^2 - b^2 - x^2) / (6 EI L)
    def flex(x, a):
        b = L - a
        return b * x * (L ** 2 - b ** 2 - x ** 2) / (6 * EI * L) if x <= a else flex(a, x)
    F = np.array([[flex(L / 3, L / 3), flex(L / 3, 2 * L / 3)], [flex(2 * L / 3, L / 3), flex(2 * L / 3, 2 * L / 3)]])
    w2 = 1 / np.linalg.eigvalsh(F * m)[::-1]
    # the massless nodes are condensed out, leaving the two mass DOFs
    assert list(r.f) == pytest.approx(np.sqrt(w2) / (2 * math.pi), rel=1e-9)
    assert r.meff.sum() == pytest.approx(2 * m)
    # symmetric case: the 1 g static shape is the first mode, so Rayleigh is exact here
    assert r.dunkerley < r.f[0] and r.rayleigh == pytest.approx(r.f[0], rel=1e-9)


def test_ccx_cantilever_and_bounds():
    f = bench_cantilever_f1(210000.0, 7.8e-9, 1.5, 1.0, 8.0)
    assert f == pytest.approx(13096, rel=1e-3)                    # CalculiX manual, mode 1
    sm = StickModel(8.0, 210000.0 * 1.5 / 12, None, 60, "cantilever").add_mass("b", 7.8e-9 * 12, 0, "dist")
    r = sm.solve()
    assert r.dunkerley < r.f[0] < r.rayleigh
    assert r.rayleigh / r.f[0] == pytest.approx(math.sqrt(162 / 13) / 1.875104069 ** 2, rel=1e-3)


def test_effective_mass_sum_and_support_mass(examples):
    r = examples("eosat1_modal_box_layout.yaml")
    assert r.data["mass_free_kg"] + r.data["mass_support_kg"] == pytest.approx(12.40)
    assert r.data["sum_meff_kg"] == pytest.approx(r.data["mass_free_kg"], rel=1e-9)
    assert round(r.data["modes"][0]["f_hz"], 1) == 290.5 and round(r.data["rayleigh_hz"], 1) == 291.5   # N5.20
    assert r.passed


def test_eosat1_x_model_reproduces_s1(examples, book_out):
    r = examples("eosat1_modal_x.yaml")
    m = r.data["modes"]
    assert [round(x["f_hz"], 1) for x in m] == [122.5, 128.0, 268.8, 327.2, 567.4]          # N8.6-N8.10 (327.3)
    assert [round(x["meff_kg"], 2) for x in m] == [3.16, 0.0, 4.70, 1.89, 0.95]
    assert r.data["mass_free_kg"] == pytest.approx(11.265) and r.data["mass_support_kg"] == pytest.approx(1.135)  # N8.5
    assert (round(r.data["rayleigh_hz"], 1), round(r.data["dunkerley_hz"], 1)) == (140.1, 79.7)        # N8.21
    assert round(m[4]["cum_meff_kg"], 2) == 10.70                                          # N8.11 10.695
    b8 = book_out("ch08_dynamics")["WE8.1"]["models"]["x"]
    # the book feeds the unrounded local frequencies (127.966 Hz, 462.52 Hz); the example uses the printed ones
    assert m[0]["f_hz"] == pytest.approx(b8["modes"][0]["f"], rel=2e-4)
    assert r.data["rayleigh_hz"] == pytest.approx(b8["rayleigh"], rel=2e-4)
