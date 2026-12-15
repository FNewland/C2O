"""Physical constants shared by every SpaceCDF module.

One Earth radius (owner ruling 2026-12-14, logic audit P14). Before, the orbit physics used the
mean radius 6371 km and the seasonal, thermal and link-case services the WGS-84 equatorial radius
6378.137 km, so the period at 590 km was 5779.9 s in the Modes energy balance and 5788.8 s in the
link cases and the course textbook. Altitude is measured above the equatorial radius everywhere.
"""
from __future__ import annotations

#: WGS-84 equatorial radius of the Earth
R_EARTH_KM: float = 6378.137
R_EARTH_M: float = R_EARTH_KM * 1000.0
#: Earth's gravitational parameter (EGM96), m^3/s^2 and km^3/s^2
MU_EARTH_M3_S2: float = 3.986004418e14
MU_EARTH_KM3_S2: float = 398600.4418

__all__ = ["MU_EARTH_KM3_S2", "MU_EARTH_M3_S2", "R_EARTH_KM", "R_EARTH_M"]
