"""c2o_adcsbud: ADCS budgets for volume S4 (tool T8 of tools/TOOL_MAP.md, MIT).

Modules
  env       circular-orbit rates, geomagnetic field (centred dipole, IGRF-14), solar
            pressure, GMST, cylindrical eclipse
  torques   worst-case disturbance torques (gravity gradient, aerodynamic, solar
            pressure, magnetic), vector forms, thrust misalignment
  profile   torques along the orbit (SGP4 or circular) in the nominal attitude and the
            wheel momentum they build up
  wheels    wheel-array momentum and torque envelopes (LP and exact facets), desaturation
            trigger, intervals, 3-of-4 subsets
  mtq       magnetorquer authority, dipole sizing, dump time bound, desaturation gain
  slew      rest-to-rest slew time, torque and momentum (bang-bang and rate-limited)
  pointing  ECSS-E-ST-60-10C error indices: contributors, classes, windows, summation,
            stability helpers
  cases     YAML case files -> results, NUMBERS rows, pass/fail checks
  cli       ``c2o-adcsbud`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_adcsbud"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from .env import dipole_field, dipole_field_range, field_model, orbit_rate, orbital_speed  # noqa: E402
from .mtq import desat_gain_ratio, dipole_needed, dump_time_lower_bound, torque_range  # noqa: E402
from .pointing import Budget, Contributor, combine, n_sigma, periodic_window_change  # noqa: E402
from .profile import model_preset, momentum_summary, torques_along, track_circular, track_tle  # noqa: E402
from .slew import bang_bang_time, bang_bang_torque  # noqa: E402
from .torques import (aero_torque, gravity_gradient, gravity_gradient_max, magnetic_torque,  # noqa: E402
                      srp_torque, worst_case)
from .wheels import envelope, envelope_exact, inscribed, pyramid, trigger_momentum  # noqa: E402

__all__ = ["dipole_field", "dipole_field_range", "field_model", "orbit_rate", "orbital_speed",
           "desat_gain_ratio", "dipole_needed", "dump_time_lower_bound", "torque_range", "Budget",
           "Contributor", "combine", "n_sigma", "periodic_window_change", "model_preset",
           "momentum_summary", "torques_along", "track_circular", "track_tle", "bang_bang_time",
           "bang_bang_torque", "aero_torque", "gravity_gradient", "gravity_gradient_max",
           "magnetic_torque", "srp_torque", "worst_case", "envelope", "envelope_exact", "inscribed",
           "pyramid", "trigger_momentum", "__version__"]
