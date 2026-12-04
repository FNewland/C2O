"""c2o_launch_if: launch interface compliance and procurement sheets (tool T19, MIT).

Owning volume: V2 *Launch: Interfaces and Procurement* (also S1, L1).

Modules
  dispensers   dispenser and launch-requirement data files (every limit with its clause and status)
  massprops    composite CG, dry CG, CG shifts, CG box use, box inertia, tip-off bound
  faulttree    hazard paths as fault trees: minimal cut sets (two routes), inhibit counts
  timeline     deployables and first-RF times, timer tolerances
  procurement  BOM lines: lead time, grade, need-by and order-by dates, export field for L1
  cases        YAML case files -> compliance matrix, results, NUMBERS rows, checks
  validation   benchmarks, method labels, VALIDATION.md
  cli          ``c2o-launch_if`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_launch_if"

from pathlib import Path as _Path  # noqa: E402

from . import _core  # noqa: F401,E402  (locates c2o_core)

_core.i18n.register(_Path(__file__).resolve().parent / "i18n")
from .dispensers import Dispenser, Rule, find_rule, load_dispenser  # noqa: E402
from .faulttree import FaultTree, analyse, min_cut_sets, min_cut_sets_exhaustive  # noqa: E402
from .massprops import (box_inertia, box_use, cg_after_removal, cg_shift, composite_cg,  # noqa: E402
                        tipoff_rate, tipoff_rate_closed_form)
from .timeline import TimerDesign, min_nominal, single_timer_for_rf, tolerance_covered  # noqa: E402

__all__ = ["Dispenser", "Rule", "find_rule", "load_dispenser", "FaultTree", "analyse", "min_cut_sets",
           "min_cut_sets_exhaustive", "box_inertia", "box_use", "cg_after_removal", "cg_shift",
           "composite_cg", "tipoff_rate", "tipoff_rate_closed_form", "TimerDesign", "min_nominal",
           "single_timer_for_rf", "tolerance_covered", "__version__"]
