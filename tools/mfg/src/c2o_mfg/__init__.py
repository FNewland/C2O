"""c2o_mfg: manufacturing, procurement and build (tool T25, MIT).

Modules
  bom        configuration-controlled BOM: item master, product structure, explosion,
             where-used, mass roll-up by two routes, CIDL rows, checks
  importers  KiCad BOM CSV and intermediate-netlist XML, harness wire lists, parts lists
             from other C2O tools
  dist       cost and lead-time distributions (normal, lognormal, triangular, uniform, beta-PERT)
  cost       cost roll-up with uncertainty: Monte Carlo (seeded) and method of moments
  schedule   working-day calendar, CPM, longest-path check, plans laid back from a milestone
  procure    procurement plan: need dates from the AIT flow, order-by dates, float, long-lead items
  traveller  manufacturing and inspection travellers with MIP/KIP hold points
  asbuilt    as-built against as-designed (ABCL, discrepancies covered by NCR/RFW)
  handover   EIDP index, se_trace evidence, ait_kit integration status, CycloneDX export
  cases      YAML case files -> results, NUMBERS rows and pass/fail checks
  cli        ``c2o-mfg`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_mfg"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from pathlib import Path as _Path  # noqa: E402

_core.i18n.register(_Path(__file__).resolve().parent / "i18n")
from .asbuilt import load_asbuilt  # noqa: E402
from .bom import Bom, Part, load_bom, load_parts  # noqa: E402
from .cost import CostLine, moments, rollup  # noqa: E402
from .dist import Dist, pert_te  # noqa: E402
from .procure import build_plan  # noqa: E402
from .schedule import Activity, Calendar, cpm, longest_path  # noqa: E402
from .traveller import load_traveller  # noqa: E402

__all__ = ["Bom", "Part", "load_bom", "load_parts", "CostLine", "moments", "rollup", "Dist", "pert_te",
           "build_plan", "Activity", "Calendar", "cpm", "longest_path", "load_traveller", "load_asbuilt",
           "__version__"]
