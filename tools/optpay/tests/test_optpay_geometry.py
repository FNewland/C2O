"""Geometry: closed forms against independent routes (TOOL_MAP principle 7)."""
import math

import numpy as np
import pytest

from c2o_optpay import geometry as geo

P, F, N = 5.5e-6, 84.5e-3, 8192
R = 6371.0e3


def test_flat_swath_is_n_times_gsd():
    for h in (400e3, 513e3, 800e3):
        fov = geo.fov_full(N, P, F)
        assert geo.swath_flat(h, fov) == pytest.approx(N * geo.gsd_nadir(h, P, F), rel=1e-13)


def test_spherical_tends_to_flat_for_a_large_sphere():
    fov = geo.fov_full(N, P, F)
    big = 1e12
    assert geo.swath_spherical(513e3, fov, big) == pytest.approx(geo.swath_flat(513e3, fov), rel=1e-5)
    cs, as_ = geo.footprint(513e3, P / F, fov / 2, big)
    cf, af = geo.footprint(513e3, P / F, fov / 2, None)
    assert (cs, as_) == pytest.approx((cf, af), rel=1e-5)


def test_slant_range_law_of_sines_against_law_of_cosines():
    for h in (503e3, 513e3, 705e3):
        for eta_deg in (1.0, 14.928, 40.0, 55.0):
            v = geo.view(h, math.radians(eta_deg), R)
            r = R + h
            rho_cos = math.sqrt(R * R + r * r - 2 * R * r * math.cos(v.central_angle_rad))
            assert v.slant_range_m == pytest.approx(rho_cos, rel=1e-10)
            # projection form rho = r cos(eta) - R cos(gamma)
            assert v.slant_range_m == pytest.approx(r * math.cos(v.view_zenith_rad - v.central_angle_rad)
                                                    - R * math.cos(v.view_zenith_rad), rel=1e-10)


def test_cross_track_sample_is_derivative_of_ground_range():
    """Cross-track sample = R dlambda/deta x IFOV, by a central finite difference."""
    h, ifov = 513e3, P / F
    for eta_deg in (5.0, 14.928, 30.0):
        eta, d = math.radians(eta_deg), 1e-7
        dl = (geo.view(h, eta + d, R).ground_range_m - geo.view(h, eta - d, R).ground_range_m) / (2 * d)
        assert geo.footprint(h, ifov, eta, R)[0] == pytest.approx(dl * ifov, rel=1e-6)


def test_modis_edge_pixel_area_factor():
    """Sayer et al. 2015: edge pixel area grows by 'almost a factor of 10' (1 km nadir pixel)."""
    h = 705e3
    ifov = 1e3 / h
    cross, along = geo.footprint(h, ifov, math.radians(55.0), R)
    assert along == pytest.approx(2.0e3, rel=0.01)
    assert cross == pytest.approx(4.8e3, rel=0.01)
    assert 9.0 < cross * along / 1e6 < 10.0


def test_beyond_limb_refused():
    with pytest.raises(geo.GeometryError):
        geo.view(513e3, math.radians(80.0), R)


def test_ground_speed_route_equals_orbit_period():
    from c2o_core import orbit
    for h in (400e3, 513e3, 800e3):
        vg = geo.ground_speed(h, R)
        assert 2 * math.pi * R / vg == pytest.approx(orbit.period(R + h), rel=1e-12)


def _v_rel_vector(h, inc, lat, omega):
    """Independent route: ground-track velocity in an Earth-fixed frame (P1 ch02 method)."""
    vg = geo.ground_speed(h, R)
    u = math.asin(math.sin(lat) / math.sin(inc))
    rhat = np.array([math.cos(u), math.sin(u) * math.cos(inc), math.sin(u) * math.sin(inc)])
    that = np.array([-math.sin(u), math.cos(u) * math.cos(inc), math.cos(u) * math.sin(inc)])
    return float(np.linalg.norm(vg * that - np.cross([0, 0, omega], rhat * R)))


def test_ground_speed_with_rotation_against_vector_route():
    from c2o_core import constants
    inc = math.radians(97.39)
    for lat in (0.0, 15.0, 45.0, 75.0):
        got = geo.ground_speed_rotating(513e3, inc, math.radians(lat), R)
        assert got == pytest.approx(_v_rel_vector(513e3, inc, math.radians(lat),
                                                  float(constants.OMEGA_EARTH)), rel=1e-12)
    # equator closed form of P1 00_baseline_check (H2)
    vg, ve = geo.ground_speed(513e3, R), float(constants.OMEGA_EARTH) * R
    eq = math.hypot(vg - ve * math.cos(inc), ve * math.sin(inc))
    assert geo.ground_speed_rotating(513e3, inc, 0.0, R) == pytest.approx(eq, rel=1e-12)
    with pytest.raises(geo.GeometryError):
        geo.ground_speed_rotating(513e3, inc, math.radians(85.0), R)


def test_sampling_identities():
    h = 513e3
    vg, gsd = geo.ground_speed(h, R), geo.gsd_nadir(h, P, F)
    lr = geo.matched_line_rate(vg, gsd)
    assert geo.along_track_spacing(vg, lr) == pytest.approx(gsd)
    assert geo.smear_pixels(1 / 244.0, vg, gsd) == pytest.approx(lr / 244.0)   # = 1/oversampling
    assert geo.strip_length(2048, 244.0, vg) == pytest.approx(2048 * geo.along_track_spacing(vg, 244.0))


def test_swath_ruling_inverse():
    fov = geo.fov_for_swath(240e3, 513e3, None)
    assert geo.swath_flat(513e3, fov) == pytest.approx(240e3)
    fov_s = geo.fov_for_swath(240e3, 513e3, R)
    assert geo.swath_spherical(513e3, fov_s, R) == pytest.approx(240e3, rel=1e-12)
    f = geo.focal_for_fov(N, P, fov)
    assert geo.fov_full(N, P, f) == pytest.approx(fov)


def test_geolocation_small_angle():
    assert geo.geolocation_error(513e3, math.radians(0.007)) == pytest.approx(
        geo.geolocation_error(513e3, math.radians(0.007), small_angle=True), abs=0.01)
