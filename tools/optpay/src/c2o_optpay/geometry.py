"""Imaging geometry and along-track sampling of a pushbroom (or frame) imager.

All inputs and outputs are SI (m, rad, s, Hz). Formulas:

* IFOV = p / f; nadir GSD = h p / f; full FOV = 2 atan(N p / 2f); flat-Earth swath
  = 2 h tan(FOV/2) (which equals N x GSD exactly, because tan(atan x) = x).
* Spherical Earth, nadir angle eta, orbit radius r = R + h: the angle gamma at the target
  between the local vertical and the line of sight (the view zenith angle) follows from the
  law of sines, sin(gamma) = (r / R) sin(eta); the Earth central angle is lambda = gamma - eta;
  slant range rho = R sin(lambda) / sin(eta) (= r cos(eta) - R cos(gamma)). Swath = 2 R
  lambda(FOV/2).
* Off-nadir sample footprint: along the scan line rho IFOV / cos(gamma) (the ground is
  tilted by gamma to the line of sight); across it (along track for a pushbroom) rho IFOV.
  Flat Earth is the limit R -> infinity (gamma = eta, rho = h / cos eta).
* Sub-satellite ground speed on a non-rotating Earth v_g = sqrt(mu / r) R / r
  (``c2o_core.orbit.ground_speed``); with Earth rotation at latitude phi the heading
  satisfies sin(A) = cos(i) / cos(phi) and the surface moves east at omega R cos(phi).
* Velocity-matched line rate = v_g / GSD; along-track sample spacing = v_g / line rate;
  smear during the integration time t = t v_g / GSD (in pixels).
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

from ._core import constants
from c2o_core import orbit as _orbit

R_EARTH_DEFAULT = 6371.0e3     # m; EOSAT-1 orbit.yaml earth_radius_km and SpaceCDF _RE_KM


class GeometryError(ValueError):
    pass


# ----------------------------------------------------------------------------- nadir
def ifov(pitch_m: float, focal_m: float) -> float:
    """Instantaneous field of view of one pixel, rad (small-angle p/f)."""
    return pitch_m / focal_m


def gsd_nadir(alt_m: float, pitch_m: float, focal_m: float) -> float:
    """Ground sample distance at nadir, m: h p / f."""
    return alt_m * pitch_m / focal_m


def fov_full(n_px: int | float, pitch_m: float, focal_m: float) -> float:
    """Full across-track field of view, rad: 2 atan(N p / 2 f)."""
    return 2.0 * math.atan(n_px * pitch_m / (2.0 * focal_m))


def swath_flat(alt_m: float, fov_rad: float) -> float:
    """Flat-Earth swath, m: 2 h tan(FOV / 2)."""
    return 2.0 * alt_m * math.tan(fov_rad / 2.0)


# ----------------------------------------------------------------------------- spherical
@dataclass(frozen=True)
class View:
    """Line of sight at nadir angle ``eta`` from altitude ``alt`` over a sphere of radius R."""
    eta_rad: float
    view_zenith_rad: float     # gamma: angle at the target between vertical and line of sight
    central_angle_rad: float   # lambda: Earth central angle nadir point -> target
    slant_range_m: float       # rho
    ground_range_m: float      # R lambda

    @property
    def elevation_rad(self) -> float:
        return math.pi / 2.0 - self.view_zenith_rad

    def as_dict(self) -> dict:
        d = asdict(self)
        d["elevation_rad"] = self.elevation_rad
        return d


def view(alt_m: float, eta_rad: float, r_earth_m: float | None = R_EARTH_DEFAULT) -> View:
    """Geometry of a line of sight at nadir angle ``eta``; ``r_earth_m=None`` = flat Earth."""
    eta = abs(eta_rad)
    if r_earth_m is None:
        if eta >= math.pi / 2:
            raise GeometryError("flat Earth: nadir angle must be below 90 deg")
        rho = alt_m / math.cos(eta)
        return View(eta, eta, 0.0, rho, alt_m * math.tan(eta))
    r = r_earth_m + alt_m
    s = r / r_earth_m * math.sin(eta)
    if s > 1.0:
        horizon = math.degrees(math.asin(r_earth_m / r))
        raise GeometryError(f"nadir angle {math.degrees(eta):.3f} deg is beyond the Earth's "
                            f"limb ({horizon:.3f} deg at this altitude)")
    gamma = math.asin(s)
    lam = gamma - eta
    rho = alt_m if eta == 0.0 else r_earth_m * math.sin(lam) / math.sin(eta)
    return View(eta, gamma, lam, rho, r_earth_m * lam)


def swath_spherical(alt_m: float, fov_rad: float, r_earth_m: float = R_EARTH_DEFAULT) -> float:
    """Spherical-Earth swath (arc length on the surface), m: 2 R lambda(FOV/2)."""
    return 2.0 * view(alt_m, fov_rad / 2.0, r_earth_m).ground_range_m


def footprint(alt_m: float, ifov_rad: float, eta_rad: float,
              r_earth_m: float | None = R_EARTH_DEFAULT) -> tuple[float, float]:
    """Sample size on the ground at nadir angle ``eta``: (along the scan line, across it), m.

    For a pushbroom the scan line is across track, so this is (cross-track, along-track).
    """
    v = view(alt_m, eta_rad, r_earth_m)
    across_line = v.slant_range_m * ifov_rad
    return across_line / math.cos(v.view_zenith_rad), across_line


def fov_for_swath(swath_m: float, alt_m: float, r_earth_m: float | None = R_EARTH_DEFAULT) -> float:
    """Full FOV that gives ``swath_m`` at ``alt_m`` (flat if ``r_earth_m`` is None), rad."""
    if r_earth_m is None:
        return 2.0 * math.atan(swath_m / (2.0 * alt_m))
    lam = swath_m / (2.0 * r_earth_m)
    r = r_earth_m + alt_m
    return 2.0 * math.atan2(r_earth_m * math.sin(lam), r - r_earth_m * math.cos(lam))


def focal_for_fov(n_px: int | float, pitch_m: float, fov_rad: float) -> float:
    """Focal length that maps N pixels of pitch p onto the full FOV, m."""
    return n_px * pitch_m / (2.0 * math.tan(fov_rad / 2.0))


# ----------------------------------------------------------------------------- motion
def ground_speed(alt_m: float, r_earth_m: float = R_EARTH_DEFAULT,
                 mu: float = float(constants.MU_EARTH)) -> float:
    """Sub-satellite point speed of a circular orbit, non-rotating Earth, m/s."""
    return _orbit.ground_speed(alt_m, r_earth=r_earth_m, mu=mu)


def ground_speed_rotating(alt_m: float, inc_rad: float, lat_rad: float = 0.0,
                          r_earth_m: float = R_EARTH_DEFAULT, mu: float = float(constants.MU_EARTH),
                          omega: float = float(constants.OMEGA_EARTH), ascending: bool = True) -> float:
    """Ground-track speed relative to the rotating Earth at latitude ``lat`` (circular orbit), m/s.

    The inertial sub-satellite speed ``v_g`` points along the heading A with
    sin(A) = cos(i) / cos(phi) (north-going on the ascending pass); the surface moves east at
    omega R cos(phi). At the equator this is sqrt((v_g - v_e cos i)^2 + (v_e sin i)^2).
    """
    vg = ground_speed(alt_m, r_earth_m, mu)
    c = math.cos(lat_rad)
    s_a = math.cos(inc_rad) / c
    if abs(s_a) > 1.0 + 1e-12:
        raise GeometryError("the ground track does not reach this latitude")
    s_a = max(-1.0, min(1.0, s_a))
    c_a = math.sqrt(1.0 - s_a * s_a) * (1.0 if ascending else -1.0)
    east = vg * s_a - omega * r_earth_m * c
    north = vg * c_a
    return math.hypot(east, north)


def matched_line_rate(v_ground_m_s: float, gsd_m: float) -> float:
    """Line rate that gives square samples (along-track spacing = GSD), Hz."""
    return v_ground_m_s / gsd_m


def along_track_spacing(v_ground_m_s: float, line_rate_hz: float) -> float:
    """Distance the ground moves between lines, m."""
    return v_ground_m_s / line_rate_hz


def smear_pixels(t_int_s: float, v_ground_m_s: float, gsd_m: float) -> float:
    """Along-track image motion during one integration, in pixels (of the nadir GSD)."""
    return t_int_s * v_ground_m_s / gsd_m


def strip_length(lines: int | float, line_rate_hz: float, v_ground_m_s: float) -> float:
    """Ground length of ``lines`` lines at ``line_rate_hz``, m."""
    return lines / line_rate_hz * v_ground_m_s


# ----------------------------------------------------------------------------- pointing
def geolocation_error(alt_m: float, angle_rad: float, small_angle: bool = False) -> float:
    """Ground displacement at nadir of a pointing error ``angle``, m: h tan(angle)."""
    return alt_m * angle_rad if small_angle else alt_m * math.tan(angle_rad)


def table_vs_altitude(altitudes_m, n_px: int, pitch_m: float, focal_m: float,
                      r_earth_m: float = R_EARTH_DEFAULT) -> list[dict]:
    """GSD, swath (flat and spherical) and edge sample size at each altitude."""
    fov = fov_full(n_px, pitch_m, focal_m)
    out = []
    for h in altitudes_m:
        cross, along = footprint(h, ifov(pitch_m, focal_m), fov / 2.0, r_earth_m)
        cross_f, along_f = footprint(h, ifov(pitch_m, focal_m), fov / 2.0, None)
        v = view(h, fov / 2.0, r_earth_m)
        out.append({"alt_m": h, "gsd_m": gsd_nadir(h, pitch_m, focal_m),
                    "swath_flat_m": swath_flat(h, fov),
                    "swath_spherical_m": swath_spherical(h, fov, r_earth_m),
                    "edge_cross_m": cross, "edge_along_m": along,
                    "edge_cross_flat_m": cross_f, "edge_along_flat_m": along_f,
                    "edge_slant_range_m": v.slant_range_m,
                    "edge_view_zenith_rad": v.view_zenith_rad})
    return out
