"""Thin wrappers that let ``benchmarks/*.yaml`` call the tool with SI keyword inputs."""
from __future__ import annotations

from datetime import datetime, timezone

from . import ao, atmosphere as atm, lifetime as lt, msis, solar


def msis_point(date: str, lon_deg: float, lat_deg: float, alt_km: float, f107: float, f107a: float,
               ap: float, version: float, variable: str = "rho") -> float:
    """pymsis at one point (raises msis.MsisUnavailable when pymsis is not installed)."""
    return msis.raw_single(date, lon_deg, lat_deg, alt_km, f107, f107a, ap, version, variable)


def mean_speed(T: float) -> float:
    return ao.mean_speed(T)


def side_face_ratio(V: float, T: float) -> float:
    return ao.side_face_ratio(V, T)


def erosion_yield_1e24(material: str, yield_set: str) -> float:
    return ao.erosion_yield(material, yield_set) / 1e-30


def canx7_lifetime(h0: float, mass_kg: float, sail_m2: float, bus_m2: float, sail_fraction: float,
                   cd: float, start: str, route: str) -> float:
    """CanX-7 decay after sail deployment.

    ``route = "tool"``: this tool's RK4, shipped NRLMSIS 2.1 table, observed monthly
    F10.7 (GFZ) before 2026; ``route = "spacecdf"``: SpaceCDF ``decay_lifetime_years``.
    Both use SpaceCDF's effective area (fraction x sail + bus).
    """
    t0 = datetime.fromisoformat(start).replace(tzinfo=timezone.utc)
    area = sail_fraction * sail_m2 + bus_m2
    if route == "spacecdf":
        return lt.spacecdf_lifetime(h0, solar.decimal_year(t0), mass_kg, area, "nominal", cd)
    B = lt.ballistic_coefficient(mass_kg, cd, area)
    return lt.decay_circular(h0, B, solar.swpc_series(), atm.density_function("table"), lt.RE,
                             t0=t0, h_end_m=150e3).years


def eosat1_cira_lifetime(h0: float, B: float, scale: float, dh_step: float) -> float:
    """prop.yaml decay method: CIRA-72 exponential, R = WGS-84 equatorial + h, to 120 km."""
    return lt.decay_circular(h0, B, solar.constant(0.0),
                             lambda h, f: atm.cira72_density(h, scale), lt.RE, dh_step_m=dh_step).years


def eosat1_msis_lifetime(h0: float, B: float, f107: float, r_ref: float) -> float:
    return lt.decay_circular(h0, B, solar.constant(f107), atm.density_function("table"), r_ref).years


def table_density(h: float, f107: float) -> float:
    return atm.table().rho(h, f107)
