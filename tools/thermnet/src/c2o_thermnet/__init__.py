"""c2o_thermnet: lumped thermal network solver for volume S2 (tool T6, MIT).

Modules
  network      the network (tcs.yaml ``network:`` schema): nodes, conductors, internal
               radiation, external surfaces, heaters; lumping and multipliers
  environment  orbit geometry, environment presets, absorbed sun / albedo / Earth IR per
               node, electrical extraction by the cells
  solver       Newton steady state, implicit / explicit / BDF transients, periodic orbit
               solution with thermostats and energy closure
  heaters      authority, time constants, required and installed heater power, duty
  viewfactor   closed-form configuration factors, Gebhart factors, MLI
  analytic     closed forms used as benchmarks (single node, two nodes, slab)
  benchcases   benchmark entry points for ``benchmarks/*.yaml``
  methods      validation status of each method ("engineering estimate" when unbenchmarked)
  export       ESATAN-style node and conductor listing
  cases        YAML case files -> results, NUMBERS rows and checks
  cli          ``c2o-thermnet`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_thermnet"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from pathlib import Path as _Path  # noqa: E402

_core.i18n.register(_Path(__file__).resolve().parent / "i18n")
from .analytic import equilibrium_temperature, radiative_time, slab_exact, two_node  # noqa: E402
from .environment import (ArrayModel, Environment, Orbit, orbit_from_eosat1, orbit_loads,  # noqa: E402
                          preset, presets)
from .heaters import authority, installed_power, required_power_hand, required_power_network  # noqa: E402
from .network import Heater, Link, Network, Surface, from_eosat1, from_spec  # noqa: E402
from .solver import integrate, periodic, steady  # noqa: E402
from .viewfactor import (coaxial_discs, gebhart, mli_ideal, parallel_rectangles,  # noqa: E402
                         perpendicular_rectangles, plate_to_sphere)

__all__ = ["equilibrium_temperature", "radiative_time", "slab_exact", "two_node", "ArrayModel", "Environment",
           "Orbit", "preset", "orbit_from_eosat1", "orbit_loads", "presets", "authority", "installed_power",
           "required_power_hand", "required_power_network", "Heater", "Link", "Network", "Surface", "from_eosat1",
           "from_spec", "integrate", "periodic", "steady", "coaxial_discs", "gebhart", "mli_ideal",
           "parallel_rectangles", "perpendicular_rectangles", "plate_to_sphere", "__version__"]
