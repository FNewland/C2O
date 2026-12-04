"""Poisson statistics, face factors, the face sum and its variants."""
import math


import pytest

from mmod_testutil import H_D3, d3_env
from c2o_mmod import ble, meteoroid, risk
from c2o_mmod._core import YEAR_S
from c2o_mmod.geometry import eosat1_surfaces


def test_poisson():
    for n in (1e-4, 0.0644, 1.1, 5.0):
        assert risk.p_no_impact(n) + sum(risk.poisson(k, n) for k in range(1, 80)) == pytest.approx(1.0, rel=1e-12)
        assert risk.p_at_least_one(n) == pytest.approx(1 - math.exp(-n), rel=1e-12)
    assert 1 - risk.p_no_impact(1e-4) == pytest.approx(1e-4, rel=1e-4)       # small-N limit
    assert risk.expected_impacts(2.0, 3.0, 4.0) == 24.0


@pytest.mark.parametrize("normal", [(1, 0, 0), (0, 1, 0), (0, -1, 0), (-1, 0, 0), (0.6, 0.8, 0), (0, 0, 1)])
@pytest.mark.parametrize("w_deg", [90, 60, 30])
def test_debris_face_factor_closed_vs_grid(normal, w_deg):
    w = math.radians(w_deg)
    assert risk.debris_face_factor(normal, w, 20001) == pytest.approx(risk.debris_face_factor_closed(normal, w),
                                                                      abs=2e-4)


def test_face_factor_d3_values():
    assert risk.debris_face_factor((1, 0, 0)) == pytest.approx(0.6364429422602572, rel=1e-12)   # D3 R15.3 grid
    assert risk.debris_face_factor((0, 1, 0)) == pytest.approx(0.3183603214494844, rel=1e-12)
    assert risk.debris_face_factor_closed((1, 0, 0)) == pytest.approx(2 / math.pi)
    assert risk.wing_debris_factor() == pytest.approx((2 / math.pi) ** 2)
    assert risk.wing_debris_factor_grid() == pytest.approx((2 / math.pi) ** 2, abs=5e-4)
    assert risk.wing_debris_factor(math.radians(45)) == pytest.approx(risk.wing_debris_factor_grid(math.radians(45)),
                                                                      abs=5e-4)


def test_joint_equals_separable_on_zenith_and_nadir_closed_form():
    faces, _, _ = eosat1_surfaces()
    wall = ble.Wall.of("al6061-t6", 1.5e-3)
    sep, joint = d3_env(), d3_env(meteoroid_angle="joint")
    zen = next(f for f in faces if f.name == "+Z")
    nad = next(f for f in faces if f.name == "-Z")
    assert risk.surface_meteoroid(zen, wall, joint, YEAR_S) == pytest.approx(
        risk.surface_meteoroid(zen, wall, sep, YEAR_S), rel=1e-12)
    # nadir face, closed route: integrate theta over [eta, pi/2] only (quad)
    from scipy.integrate import quad
    eta = meteoroid.shielding_angle(H_D3)

    def f(th):
        c = max(math.cos(th), 1e-3)
        dc = ble.critical_diameter(wall, 1000.0, 20e3, c)
        return meteoroid.grun_flux_diameter(dc) * math.cos(th) * math.sin(th)
    ref = quad(f, eta, math.pi / 2, limit=200, points=[1.0, 1.4])[0] / 0.5
    ref *= joint.met_enhancement() * nad.area_m2 * YEAR_S
    assert risk.surface_meteoroid(nad, wall, joint, YEAR_S) == pytest.approx(ref, rel=0.02)


def test_joint_vs_separable_size_of_difference():
    """The finding reported in VALIDATION.md section 4: +6.8 % meteoroid, +1.5 % total at 1.5 mm."""
    faces, _, _ = eosat1_surfaces()
    wall = ble.Wall.of("al6061-t6", 1.5e-3)
    a = risk.body_risk(faces, wall, d3_env(), 2 * YEAR_S)
    b = risk.body_risk(faces, wall, d3_env(meteoroid_angle="joint"), 2 * YEAR_S)
    assert b.n_met / a.n_met - 1 == pytest.approx(0.068, abs=0.003)
    assert b.n_total / a.n_total - 1 == pytest.approx(0.015, abs=0.001)
    assert round(b.pnp, 4) == 0.9367


def test_scaling_with_thickness():
    """D3 15.6.4: from 1.5 to 3.0 mm the expected number falls by about 5.9 (t^-2.4 gives 5.3)."""
    faces, _, _ = eosat1_surfaces()
    env = d3_env()
    n15 = risk.body_risk(faces, ble.Wall.of("al6061-t6", 1.5e-3), env, 2 * YEAR_S).n_total
    n30 = risk.body_risk(faces, ble.Wall.of("al6061-t6", 3.0e-3), env, 2 * YEAR_S).n_total
    assert round(n15 / n30, 1) == 5.8 or round(n15 / n30, 1) == 5.9


def test_ecss_focusing_option_raises_meteoroid_count():
    faces, _, _ = eosat1_surfaces()
    wall = ble.Wall.of("al6061-t6", 1.5e-3)
    a = risk.body_risk(faces, wall, d3_env(), 2 * YEAR_S)
    b = risk.body_risk(faces, wall, d3_env(focusing="ecss_table"), 2 * YEAR_S)
    f = meteoroid.ecss_table_factors(H_D3)
    assert b.n_met / a.n_met == pytest.approx(f["G_bar"] * f["K"] / meteoroid.focusing_factor(H_D3), rel=1e-12)
    assert b.n_debris == pytest.approx(a.n_debris)


def test_thickness_for_pnp_brackets():
    faces, _, _ = eosat1_surfaces()
    with pytest.raises(ValueError):
        risk.thickness_for_pnp(faces, ble.Wall.of("al6061-t6", 1e-3), d3_env(), 2 * YEAR_S, 0.999999,
                               hi_m=4e-3)
    with pytest.raises(ValueError):
        risk.surface_meteoroid(faces[0], ble.Wall.of("al6061-t6", 1e-3), d3_env(meteoroid_angle="x"), YEAR_S)
    with pytest.raises(ValueError):
        d3_env(focusing="x").met_enhancement()
