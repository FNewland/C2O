"""Copper spreading: finite volumes against closed forms; via fields; the OBC example."""
import math

import pytest

from pcb_testutil import EXAMPLES, MM
from c2o_pcb import thermal as T
from c2o_pcb.cases import run_case


def test_two_edge_strip_line_and_uniform():
    g, L, W = 0.02, 0.1, 0.08
    line = T.plate_fd(L, W, g, [T.Source("s", 2.0, L / 2, W / 2, L / 400, W)], cell=L / 400)
    assert line.t_max_k == pytest.approx(T.strip_line_source(2.0, g, L, W), rel=0.01)
    uni = T.plate_fd(L, W, g, [], uniform_w=2.0)
    assert uni.t_max_k == pytest.approx(T.strip_uniform(2.0, g, L, W), rel=1e-3)


def test_radial_disc_and_fin_against_finite_volumes():
    g = 0.02
    # square source of the disc's area, plate with face loss and no clamp: radial fin, adiabatic far edge
    h, r_s = 12.0, 5 * MM
    side = math.sqrt(math.pi) * r_s
    fd = T.plate_fd(0.6, 0.6, g, [T.Source("s", 1.0, 0.3, 0.3, side, side)], clamped=(), h=h, cell=0.6 / 300)
    assert fd.peak_k["s"] == pytest.approx(T.radial_fin(1.0, g, r_s, 0.5, h, "adiabatic", "centre"), rel=0.03)
    assert fd.rise_k["s"] == pytest.approx(T.radial_fin(1.0, g, r_s, 0.5, h, "adiabatic", "mean"), rel=0.05)
    # h -> 0 with a clamped circle: the fin solution tends to the pure radial form
    assert T.radial_fin(1.0, g, r_s, 0.04, 1e-9) == pytest.approx(T.radial(1.0, g, r_s, 0.04), rel=1e-6)


def test_via_field():
    one = T.via_field(1, 0.3 * MM, 25e-6, 1.6 * MM, 0.0)
    assert one == pytest.approx(1.6e-3 / (390 * math.pi * 25e-6 * 0.325e-3), rel=1e-9)
    n = T.vias_for(8.0, 0.3 * MM, 25e-6, 1.6 * MM, 4e-4)
    assert T.via_field(n, 0.3 * MM, 25e-6, 1.6 * MM, 4e-4) <= 8.0 < T.via_field(n - 1, 0.3 * MM, 25e-6, 1.6 * MM, 4e-4)


def test_obc_example():
    r = run_case(EXAMPLES / "obc_thermal.yaml")
    assert r.passed and r.methods["spreading"] == "engineering estimate"
    p = r.data["parts"]["GR712RC"]
    assert p["via_field"]["n_for_target"] == 6                   # 6 vias give the S6 E10-c 8 K/W
    # S6 WE13.3 pad-and-vias design reaches 88.0 C at a +70 C board; this case adds the board rise
    assert p["tj_C"] == pytest.approx(88.6, abs=0.5)
    assert all(row.kind == "estimated" for row in r.rows)
