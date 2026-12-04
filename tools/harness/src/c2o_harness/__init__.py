"""c2o_harness: spacecraft wire harness (tool T22, MIT).

Modules
  wire        AWG geometry, copper resistance and mass, wire current derating
              (MSFC-STD-3012A, ECSS-Q-ST-30-11C Rev.2), voltage rules
  connectors  connector families, contact layouts, contact derating, pin allocation
  lines       EOSAT-1 PDM lines (power, trip, shed level, worst-case current)
  routing     trunk graph, Manhattan breakouts, shortest paths, bundle counts
  model       units, connectors, nets and conductors from a case and the EOSAT-1 config
  analysis    gauge selection, drop, derating, trips, contacts, cable checks, grounding, mass
  aittests    continuity, DWV, IR, bond and isolation tables for ait_kit
  wireviz     WireViz input and the run of WireViz as an external program (GPL-3.0)
  cases       YAML case files -> results, NUMBERS rows, checks
  cli         ``c2o-harness`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_harness"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from pathlib import Path as _Path  # noqa: E402

_core.i18n.register(_Path(__file__).resolve().parent / "i18n")
from .connectors import allocate, family, neighbours  # noqa: E402
from .lines import eosat1_lines  # noqa: E402
from .wire import (awg_diameter_m, conductor_mass_per_m, derated_current,  # noqa: E402
                   ecss_annex_c_current, ecss_single_wire_A, msfc_bundle_factor, resistance_per_m)

__all__ = ["allocate", "family", "neighbours", "eosat1_lines", "awg_diameter_m", "conductor_mass_per_m",
           "derated_current", "ecss_annex_c_current", "ecss_single_wire_A", "msfc_bundle_factor",
           "resistance_per_m", "__version__"]
