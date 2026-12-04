"""c2o_orbenv: neutral environment for spacecraft design (tool T11, MIT).

Density and composition, atomic-oxygen flux, fluence and erosion, and drag
lifetime, for volume D3 (also used by L2, S5 and S2).

Modules
  atmosphere  global-mean NRLMSIS 2.1 table, CIRA-72, SpaceCDF density; scale height
  msis        optional pymsis route (NRLMSIS 2.1 / NRLMSISE-00 at a point, global means)
  track       SGP4 track, WGS-84 geodetic height, air-relative velocity, body frame
  ao          drifting-Maxwellian flux, fluence, erosion yields and depth
  orbit_ao    density and AO flux along a track, per face, forecast fluence
  solar       F10.7 scenarios: constant, SWPC Cycle 25 prediction, Cycle 26 analogue, SpaceCDF
  lifetime    circular decay (RK4), closed form, decay rate, make-up delta-v, SpaceCDF route
  cases       YAML case files -> results, NUMBERS rows and checks
  cli         ``c2o-orbenv`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_orbenv"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from .ao import (erosion_depth, erosion_yield, flux, flux_cold_beam, mean_speed,  # noqa: E402
                 side_face_ratio, tumbling_flux)
from .atmosphere import cira72_density, density_function, scale_height, table  # noqa: E402
from .lifetime import (closed_form_lifetime, decay_circular, decay_rate, makeup_dv_per_year,  # noqa: E402
                       spacecdf_lifetime)
from .solar import constant, swpc_series  # noqa: E402

__all__ = ["erosion_depth", "erosion_yield", "flux", "flux_cold_beam", "mean_speed",
           "side_face_ratio", "tumbling_flux", "cira72_density", "density_function",
           "scale_height", "table", "closed_form_lifetime", "decay_circular", "decay_rate",
           "makeup_dv_per_year", "spacecdf_lifetime", "constant", "swpc_series", "__version__"]
