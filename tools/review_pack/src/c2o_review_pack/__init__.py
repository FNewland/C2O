"""c2o_review_pack: review data packs and earned value (tool T2, MIT).

Owned by volume D2 (Space Systems Engineering Through the Lifecycle, Chapters 9 to 11 and
Appendix D), used by V1 (test review boards).

Modules
  reviews   review names, lifecycle order, margin phase (D2 Appendix E)
  gates     gate criteria, auto checks against the pack's evidence, board outcome; SpaceCDF import
  margins   budget margins at a review through tool T1 (c2o_se_trace)
  risks     risk register, scoring schemes (D1 5 x 5, ECSS-M-ST-80C example index)
  items     RIDs, NCRs, RFDs, RFWs and actions; tallies; RID closure model
  evm       earned value indicators, estimates at completion, TCPI, earned schedule
  stale     results manifest, input hashes, stale-result list
  pack      assemble and write a pack (Markdown, HTML, JSON, RID sheet CSV, NUMBERS.md)
  render    Markdown, HTML and CSV writers
  cases     command implementations -> results and pass/fail checks
  cli       ``c2o-review_pack`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_review_pack"

from . import _core  # noqa: F401,E402  (locates c2o_core and c2o_se_trace)
from .evm import (earned_schedule, earned_schedule_curve, evaluate as evaluate_evm,  # noqa: E402
                  indicators, load_evm, schedule_indicators)
from .gates import evaluate as evaluate_gate, import_spacecdf, load_gate, outcome  # noqa: E402
from .items import expected_open, load_items, p_any_open, summary as items_summary, time_to_close  # noqa: E402
from .pack import build, write_pack  # noqa: E402
from .risks import assess, load_register, load_scheme  # noqa: E402
from .stale import check as check_results, load_manifest, stamp  # noqa: E402

__all__ = ["earned_schedule", "earned_schedule_curve", "evaluate_evm", "indicators", "load_evm",
           "schedule_indicators", "evaluate_gate", "import_spacecdf", "load_gate", "outcome",
           "expected_open", "load_items", "p_any_open", "items_summary", "time_to_close", "build",
           "write_pack", "assess", "load_register", "load_scheme", "check_results", "load_manifest",
           "stamp", "__version__", "TOOL"]
