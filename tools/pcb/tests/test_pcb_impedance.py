"""Impedance closed forms against the finite-volume field solver and exact limits."""
import math

import pytest

from pcb_testutil import MM, MIL
from c2o_pcb import impedance as Z
from c2o_pcb.fieldsolve import solve_line


def test_stripline_exact_and_wheeler():
    for w, b in ((0.2, 0.4), (0.1, 0.5), (0.5, 0.6)):
        exact = Z.stripline_cohn(w * MM, b * MM, 4.0)
        fs = solve_line("stripline", w * MM, 4.0, 0.0, h1=b / 2 * MM, h2=b / 2 * MM).z0
        assert fs == pytest.approx(exact, rel=0.005)
        assert Z.stripline_wheeler(w * MM, b * MM, 4.0, 1e-4 * b * MM) == pytest.approx(exact, rel=0.01)


def test_wide_strip_limits():
    # wide strip: stripline -> eta0 b / (4 w sqrt(er)); microstrip (fringe-free) -> eta0 h/(w sqrt(er_eff))
    w, b, er = 20 * MM, 0.4 * MM, 4.0
    assert Z.stripline_cohn(w, b, er) == pytest.approx(Z.ETA0 * b / (4 * w * math.sqrt(er)), rel=0.02)
    z, ee = Z.microstrip(w, 0.1 * MM, er)
    assert ee == pytest.approx(er, rel=0.03)
    assert z == pytest.approx(Z.ETA0 * 0.1 / 20 / math.sqrt(ee), rel=0.03)


@pytest.mark.parametrize("kind,w,geom,t", [
    ("microstrip", 20 * MIL, {"h": 10 * MIL}, 1.4 * MIL),
    ("microstrip", 0.3 * MM, {"h": 0.18 * MM}, 70e-6),
    ("stripline", 0.2 * MM, {"h1": 0.1825 * MM, "h2": 0.1825 * MM}, 35e-6),
    ("stripline_asym", 0.12 * MM, {"h1": 0.2 * MM, "h2": 0.15 * MM}, 18e-6),
])
def test_closed_forms_against_field_solver(kind, w, geom, t):
    z, ee = Z.line_z0(kind, w, 4.3, t, **geom)
    f = solve_line(kind, w, 4.3, t, **geom)
    assert f.z0 == pytest.approx(z, rel=0.01)
    assert f.eeff == pytest.approx(ee, rel=0.01)


@pytest.mark.parametrize("kind,geom", [("diff_microstrip", {"h": 0.18 * MM, "s": 0.3 * MM}),
                                       ("diff_stripline", {"h1": 0.15 * MM, "h2": 0.15 * MM, "s": 0.15 * MM})])
def test_pairs_within_ipc2141_accuracy(kind, geom):
    z, _ = Z.line_z0(kind, 0.15 * MM, 4.3, 35e-6, **geom)
    f = solve_line(kind, 0.15 * MM, 4.3, 35e-6, **geom)
    assert f.z0 == pytest.approx(z, rel=0.05)


def test_solve_width_round_trip():
    for kind, geom in (("microstrip", {"h": 0.2 * MM}), ("stripline_asym", {"h1": 0.2 * MM, "h2": 0.15 * MM}),
                       ("diff_microstrip", {"h": 0.2 * MM, "s": 0.2 * MM})):
        w = Z.solve_width(77.0, kind, 4.3, 35e-6, **geom)
        assert Z.line_z0(kind, w, 4.3, 35e-6, **geom)[0] == pytest.approx(77.0, rel=1e-9)
    with pytest.raises(ValueError):
        Z.solve_width(500, "microstrip", 4.3, 0, h=0.1 * MM)


def test_ipc2141_and_delay():
    assert Z.microstrip_ipc(20 * MIL, 10 * MIL, 4.0, 1.4 * MIL) == pytest.approx(
        87 / math.sqrt(5.41) * math.log(59.8 / 17.4), rel=1e-12)
    assert Z.delay_ipc_microstrip_ps_per_in(4.0) == pytest.approx(136, abs=0.5)    # MT-094: about 136 ps/in
