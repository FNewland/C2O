"""c2o_mmod: meteoroid and orbital-debris flux and impact risk (tool T12, MIT).

Modules
  meteoroid  Grün interplanetary flux (ECSS-E-ST-10-04C), Earth focusing and shielding
  debris     NASA-90 screening model, tabulated model output, particle-in-a-box check
  importers  readers for ORDEM 3.1 SIZEFLUX_SC.OUT / BFLY_SC.OUT and plain flux tables
  ble        Cour-Palais single-wall ballistic limit equation (NASA JSC-64399)
  risk       Poisson statistics and the face-by-face sum of impacts and penetrations
  geometry   EOSAT-1 faces and wings from the configuration (read-only)
  altitude   mean WGS-84 geodetic altitude along the SGP4 track
  models     the data tables (with SHA-256 check)
  cases      YAML case files -> results, NUMBERS rows and pass/fail checks
  cli        ``c2o-mmod`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_mmod"

from pathlib import Path as _Path  # noqa: E402

from . import _core  # noqa: F401,E402  (locates c2o_core)
from ._core import YEAR_S, i18n as _i18n  # noqa: E402

_i18n.register(_Path(__file__).resolve().parent / "i18n")
from .ble import Wall, critical_diameter, penetration_depth, thickness_for  # noqa: E402
from .debris import (DirectionalTable, FluxTable, nasa90_flux, nasa90_stream_normal,  # noqa: E402
                     particle_in_box_flux)
from .meteoroid import (focusing_factor, grun_flux, grun_flux_diameter, shielding_angle,  # noqa: E402
                        shielding_mean, unblocked_fraction)
from .risk import (Environment, Surface, Wings, body_risk, effective_debris_area,  # noqa: E402
                   expected_impacts, p_impact_debris, p_no_impact, thickness_for_pnp, wing_impacts)

__all__ = ["YEAR_S", "Wall", "critical_diameter", "penetration_depth", "thickness_for",
           "DirectionalTable", "FluxTable", "nasa90_flux", "nasa90_stream_normal", "particle_in_box_flux",
           "focusing_factor", "grun_flux", "grun_flux_diameter", "shielding_angle", "shielding_mean",
           "unblocked_fraction", "Environment", "Surface", "Wings", "body_risk", "effective_debris_area",
           "expected_impacts", "p_impact_debris", "p_no_impact", "thickness_for_pnp", "wing_impacts",
           "__version__"]
