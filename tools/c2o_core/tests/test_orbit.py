import math
from datetime import datetime, timezone

import numpy as np
import pytest

from c2o_core import orbit
from c2o_core.constants import J2, MU_EARTH, R_EARTH_EQ, SSO_NODE_RATE

DEG = math.pi / 180.0
DAY = 86400.0
H = 513e3                                  # EOSAT-1 mean geodetic altitude (orbit.yaml)
TLE1 = "1 99001U 26001A   26232.50000000  .00000100  00000-0  10000-4 0  9994"
TLE2 = "2 99001  97.3900 120.0000 0001200  90.0000 270.0000 15.24000000 00016"


# --- sun-synchronous inclination --------------------------------------------
def test_sso_inclination_513km():
    """Check: 513 km is a MEAN GEODETIC altitude (orbit.yaml). The mean WGS-84 radius
    under a 97.39 deg ground track is 6367.6 km, so a = 6880.6 km; the J2 secular
    SSO condition then gives 97.411 deg, within 0.05 deg of the config's 97.39 deg.
    """
    r_track = orbit.mean_ground_track_radius(97.39 * DEG)
    assert r_track == pytest.approx(6367.6e3, abs=0.2e3)
    i = orbit.sso_inclination(r_track + H)
    assert abs(math.degrees(i) - 97.39) < 0.05


def test_sso_inclination_from_tle_semi_major_axis():
    """Second route: SGP4's Brouwer mean semi-major axis from the TLE mean motion
    (6868.9 km) with the J2 SSO condition gives 97.367 deg, again within 0.05 deg."""
    sgp4 = pytest.importorskip("sgp4.api")
    sat = sgp4.Satrec.twoline2rv(TLE1, TLE2, sgp4.WGS84)
    a = sat.a * sat.radiusearthkm * 1e3
    assert a == pytest.approx(6868.9e3, abs=0.1e3)
    assert abs(math.degrees(orbit.sso_inclination(a)) - 97.39) < 0.05


def test_sso_naive_equatorial_route_is_the_retired_interim_value():
    # a = R_eq + 513 km gives 97.45 deg: orbit.yaml records it as the retired interim value
    i = math.degrees(orbit.sso_inclination(R_EARTH_EQ + H))
    assert i == pytest.approx(97.45, abs=0.005)


def test_sso_limiting_case_closed_form():
    # cos i = -(2/3) (dOmega/dt) a^(7/2) / (J2 R^2 sqrt(mu)), written out independently
    a = 7000e3
    c = -(2.0 / 3.0) * SSO_NODE_RATE * a ** 3.5 / (J2 * R_EARTH_EQ ** 2 * math.sqrt(MU_EARTH))
    assert orbit.sso_inclination(a) == pytest.approx(math.acos(c), abs=1e-12)


# --- RAAN rate ---------------------------------------------------------------
def test_raan_rate_sso_is_0p9856_deg_per_day():
    a = orbit.mean_ground_track_radius(97.39 * DEG) + H
    i = orbit.sso_inclination(a)
    rate = math.degrees(orbit.raan_rate(a, 0.0, i)) * DAY
    assert rate == pytest.approx(0.9856, abs=1e-4)
    # at the config inclination 97.39 deg the J2 rate is within 0.005 deg/day
    rate_cfg = math.degrees(orbit.raan_rate(a, 0.0, 97.39 * DEG)) * DAY
    assert rate_cfg == pytest.approx(0.9856, abs=0.005)


def test_raan_rate_against_sgp4_secular_rate():
    """Independent route: SGP4's own secular node rate (J2 + J4 + J2^2) for the canonical TLE."""
    sgp4 = pytest.importorskip("sgp4.api")
    sat = sgp4.Satrec.twoline2rv(TLE1, TLE2, sgp4.WGS84)
    sgp4_rate = math.degrees(sat.nodedot) * 1440.0
    assert sgp4_rate == pytest.approx(0.98565, abs=5e-4)


def test_raan_rate_sign_and_polar():
    assert orbit.raan_rate(7000e3, 0.0, 90 * DEG) == pytest.approx(0.0, abs=1e-20)
    assert orbit.raan_rate(7000e3, 0.0, 51.6 * DEG) < 0       # prograde regresses


# --- eclipse -------------------------------------------------------------------
def test_eclipse_fraction_beta0_closed_form():
    f = orbit.eclipse_fraction(H, 0.0)
    closed = math.asin(R_EARTH_EQ / (R_EARTH_EQ + H)) / math.pi
    assert f == pytest.approx(closed, abs=1e-12)
    assert f == pytest.approx(0.3764, abs=1e-4)


def test_eclipse_fraction_numerical_route():
    for beta in (0.0, 20.8, 31.2, 60.0):
        f = orbit.eclipse_fraction(H, beta * DEG)
        num = orbit.eclipse_fraction_numerical(H, beta * DEG, n=400000)
        assert num == pytest.approx(f, abs=2e-5), beta


def test_eclipse_tool_map_form_and_values():
    # TOOL_MAP section 2.3 form acos(sqrt(h^2 + 2 R h)/((R + h) cos beta))/pi
    R = R_EARTH_EQ
    for beta, expect in ((20.8, 0.367), (31.2, 0.354)):
        b = beta * DEG
        f_map = math.acos(math.sqrt(H * H + 2 * R * H) / ((R + H) * math.cos(b))) / math.pi
        assert orbit.eclipse_fraction(H, b) == pytest.approx(f_map, abs=1e-12)
        assert f_map == pytest.approx(expect, abs=5e-4)


def test_eclipse_beta_star_and_models():
    bs = orbit.beta_star(H)
    assert orbit.eclipse_fraction(H, bs + 1e-6) == 0.0
    assert orbit.eclipse_fraction(H, bs - 1e-3) > 0.0
    fc = orbit.eclipse_fraction(H, 0.0, "conical")
    fy = orbit.eclipse_fraction(H, 0.0, "cylindrical")
    fp = orbit.eclipse_fraction(H, 0.0, "penumbra")
    assert fc < fy < fp
    # umbra and umbra+penumbra bracket the cylinder by about rho_sun / pi each
    assert (fp - fc) / 2 == pytest.approx(math.asin(6.957e8 / 1.495978707e11) / math.pi, rel=0.05)


def test_eclipse_duration_eosat1():
    T = orbit.period(R_EARTH_EQ + H)
    assert T / 60 == pytest.approx(94.88, abs=0.01)
    assert orbit.eclipse_duration(H, 0.0) == pytest.approx(0.3764 * T, rel=1e-3)


# --- Sun and beta ---------------------------------------------------------------
J2000 = datetime(2000, 1, 1, 12, 0, 0, tzinfo=timezone.utc)


def test_sun_vector_hand_computed_j2000():
    """USNO formula worked by hand at D = 0 (2000-01-01 12:00):
    g = 357.529, q = 280.459, L = q + 1.915 sin g + 0.020 sin 2g = 280.37472 deg,
    e = 23.439 deg -> s = (cos L, cos e sin L, sin e sin L)."""
    g = 357.529
    L = 280.459 + 1.915 * math.sin(math.radians(g)) + 0.020 * math.sin(math.radians(2 * g))
    assert L == pytest.approx(280.37472, abs=1e-5)
    e = math.radians(23.439)
    expect = np.array([math.cos(math.radians(L)), math.cos(e) * math.sin(math.radians(L)),
                       math.sin(e) * math.sin(math.radians(L))])
    assert np.allclose(orbit.sun_vector_eci(J2000), expect, atol=1e-12)
    ra, dec = orbit.sun_ra_dec(J2000)
    # sanity: early January the Sun is near RA 18h45m, Dec -23.0 deg (limiting-case check)
    assert math.degrees(dec) == pytest.approx(-23.03, abs=0.05)
    assert math.degrees(ra) / 15 == pytest.approx(18.75, abs=0.02)


def test_sun_seasons():
    # near the June solstice the declination equals the obliquity (23.44 deg)
    jun = datetime(2026, 6, 21, 8, 24, tzinfo=timezone.utc)
    dec_jun = math.degrees(orbit.sun_ra_dec(jun)[1])
    assert dec_jun == pytest.approx(23.44, abs=0.02)
    jan = datetime(2026, 1, 3, tzinfo=timezone.utc)
    assert orbit.sun_distance(jan) / 1.495978707e11 == pytest.approx(0.9833, abs=1e-3)


def test_beta_angle_hand_geometric_cases():
    s = [1.0, 0.0, 0.0]                       # Sun at the vernal equinox direction
    assert math.degrees(orbit.beta_angle_from_sun(90 * DEG, 90 * DEG, s)) == pytest.approx(90.0)
    assert math.degrees(orbit.beta_angle_from_sun(0.0, 90 * DEG, s)) == pytest.approx(0.0, abs=1e-12)
    # h = (sin i sin RAAN, -sin i cos RAAN, cos i) = (sin 97.39, 0, cos 97.39): beta = 82.61 deg
    assert math.degrees(orbit.beta_angle_from_sun(90 * DEG, 97.39 * DEG, s)) == pytest.approx(
        82.61, abs=1e-9)


def test_beta_angle_hand_computed_with_sun():
    """At J2000 (L = 280.37472 deg, e = 23.439 deg), orbit RAAN 0, i = 90 deg:
    h = (0, -1, 0), so beta = asin(-cos e sin L) = asin(0.917484 * 0.983651)
    = asin(0.902484) = 64.487 deg."""
    L = math.radians(280.37472)
    e = math.radians(23.439)
    beta_hand = math.degrees(math.asin(-math.cos(e) * math.sin(L)))
    assert beta_hand == pytest.approx(64.487, abs=1e-3)
    assert math.degrees(orbit.beta_angle(0.0, 90 * DEG, J2000)) == pytest.approx(beta_hand, abs=1e-4)


def test_eosat1_beta_year_sweep_matches_sim_power_budget(cfg):
    """Consistency: sim/tools/power_budget.py reports |beta| 20.8-31.2 deg over the year
    (TOOL_MAP section 0); the LTAN-driven sweep here must agree within 0.3 deg."""
    _, b = orbit.beta_series_for(cfg.orbit, days=365.0, step_days=1.0)
    ab = np.abs(np.degrees(b))
    assert ab.min() == pytest.approx(20.8, abs=0.3)
    assert ab.max() == pytest.approx(31.2, abs=0.3)
    assert (np.degrees(b) < 0).all()          # tcs.yaml: sun on -Y all year (negative beta)


def test_ltan_roundtrip():
    t = datetime(2026, 8, 20, 12, tzinfo=timezone.utc)
    raan = orbit.raan_from_ltan(10.0, t)
    assert orbit.ltan_from_raan(raan, t) == pytest.approx(10.0)


# --- Earth view factor -------------------------------------------------------------
def test_view_factor_nadir_and_limits():
    hr = R_EARTH_EQ / (R_EARTH_EQ + H)
    assert orbit.albedo_view_factor_plate(1.0, hr) == pytest.approx(hr ** 2)
    assert orbit.albedo_view_factor_plate(-1.0, hr) == 0.0


def test_view_factor_continuity():
    hr = R_EARTH_EQ / (R_EARTH_EQ + H)
    rho = math.asin(hr)
    for edge in (math.pi / 2 - rho, math.pi / 2 + rho):
        lo = orbit.albedo_view_factor_plate(math.cos(edge - 1e-7), hr)
        hi = orbit.albedo_view_factor_plate(math.cos(edge + 1e-7), hr)
        assert lo == pytest.approx(hi, abs=1e-5)


def test_view_factor_sphere_average():
    """Average over all orientations = (1 - cos rho)/2 = 0.311 at 513 km (THERMAL_MODEL.md)."""
    hr = R_EARTH_EQ / (R_EARTH_EQ + H)
    th = np.linspace(0, math.pi, 20001)
    F = np.array([orbit.albedo_view_factor_plate(math.cos(t), hr) for t in th])
    avg = 0.5 * np.trapezoid(F * np.sin(th), th)
    assert avg == pytest.approx(orbit.earth_view_factor_tumbling(hr), abs=1e-6)
    assert avg == pytest.approx(0.311, abs=5e-4)


def _vf_numerical(theta, D, R, n=1200):
    """Element-to-sphere view factor by direct quadrature over the visible cap."""
    amax = math.acos(R / D)
    a = (np.arange(n) + 0.5) * amax / n
    p = (np.arange(2 * n) + 0.5) * 2 * math.pi / (2 * n)
    A, P = np.meshgrid(a, p, indexing="ij")
    pts = R * np.stack([np.sin(A) * np.cos(P), np.sin(A) * np.sin(P), np.cos(A)], -1)
    P0 = np.array([0, 0, D])
    nrm = np.array([math.sin(theta), 0.0, -math.cos(theta)])   # theta from nadir (-z)
    d = pts - P0
    S = np.linalg.norm(d, axis=-1)
    c1 = (d @ nrm) / S
    c2 = -np.einsum("ijk,ijk->ij", d, pts / R) / S
    dA = R * R * np.sin(A) * (amax / n) * (2 * math.pi / (2 * n))
    integrand = np.where((c1 > 0) & (c2 > 0), c1 * c2 / (math.pi * S * S), 0.0)
    return float(np.sum(integrand * dA))


@pytest.mark.parametrize("theta_deg", [0.0, 45.0, 80.0, 90.0, 100.0])
def test_view_factor_against_numerical_quadrature(theta_deg):
    R, D = R_EARTH_EQ, R_EARTH_EQ + H
    F = orbit.albedo_view_factor_plate(math.cos(math.radians(theta_deg)), R / D)
    assert _vf_numerical(math.radians(theta_deg), D, R) == pytest.approx(F, abs=2e-4)


# --- SGP4 (optional) -----------------------------------------------------------------
def test_sgp4_altitude_vs_config():
    """Independent route to orbit.yaml's 'mean 513 km, 503-530 km' statement.

    The open sgp4 package (WGS-72, as the TLE standard requires) gives a mean
    height above the WGS-84 ellipsoid of 505.8 km (495.8-523.0 km) over one orbit
    (the same over 48 h). The 27 km spread matches the config; the mean is 7.2 km
    lower. Recorded as an open finding in VALIDATION.md; this test pins the
    measured value and requires agreement with the config within 10 km.
    """
    pytest.importorskip("sgp4")
    from datetime import timedelta
    t0 = datetime(2026, 8, 20, 12, tzinfo=timezone.utc)
    times = [t0 + timedelta(seconds=s) for s in range(0, 5700, 20)]
    r, v = orbit.propagate_sgp4(TLE1, TLE2, times)
    rn = np.linalg.norm(r, axis=1)
    a, b = 6378137.0, 6356752.314245
    sinphi = r[:, 2] / rn
    r_ell = a * b / np.sqrt((b * np.sqrt(1 - sinphi ** 2)) ** 2 + (a * sinphi) ** 2)
    alt = rn - r_ell
    assert alt.mean() == pytest.approx(505.8e3, abs=0.5e3)
    assert abs(alt.mean() - 513e3) < 10e3
    assert (alt.max() - alt.min()) == pytest.approx(27e3, abs=1.5e3)   # config: 503-530 km
