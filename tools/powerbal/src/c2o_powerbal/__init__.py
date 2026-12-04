"""c2o_powerbal: solar array sizing, energy balance and battery cycling (tool T7, MIT).

Modules
  array      loss stack K, generation by face and attitude, peak, tumbling
  geometry   orbit inputs: period, beta and eclipse over the year (c2o_core.orbit)
  sizing     D1 array chain, wing area for a load, battery energy, cycle life
  battery    time-stepped state of charge (linear OCV, R, coulombic efficiency, CV taper)
  radiation  JPL equivalent 1 MeV fluence tables and remaining factors
  eosat1io   EOSAT-1 inputs through the read-only loader c2o_core.eosat1
  methods    benchmark coverage of each method ("engineering estimate" labels)
  cases      YAML case files -> results, NUMBERS rows and pass/fail checks
  cli        ``c2o-powerbal`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_powerbal"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from .array import (ArrayGeometry, LossStack, age_factor, orbit_average,  # noqa: E402
                    orbit_average_numeric, peak, total, tumbling_average)
from .battery import BatterySpec, periodic, simulate  # noqa: E402
from .geometry import OrbitCase, year_sweep  # noqa: E402
from .radiation import mission_fluence, remaining_factor  # noqa: E402
from .sizing import (array_area, array_power_bol, array_power_eol, battery_energy,  # noqa: E402
                     cycle_life, d1_chain, dod_allowed, wing_area_required)

__all__ = ["ArrayGeometry", "LossStack", "age_factor", "orbit_average", "orbit_average_numeric",
           "peak", "total", "tumbling_average", "BatterySpec", "periodic", "simulate", "OrbitCase",
           "year_sweep", "mission_fluence", "remaining_factor", "array_area", "array_power_bol",
           "array_power_eol", "battery_energy", "cycle_life", "d1_chain", "dod_allowed",
           "wing_area_required", "__version__"]
