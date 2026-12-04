"""c2o_se_trace: requirements, traceability, configuration traces, VCD and margins (tool T1, MIT).

Owned by volume D2 (Space Systems Engineering Through the Lifecycle), used by V1 and D4.

Modules
  model     requirement, evidence and VCD records; versioned YAML files
  graph     structure, coverage, orphans and widows, impact sets, TBD/TBC burn-down, RTM rows
  quality   requirement quality rules (D2/ECSS-E-ST-10-06C set; SpaceCDF's engine when present)
  trace     configuration traces against sim/configs/eosat1 (read-only), flow-down findings
  vcd       verification control document (ECSS-E-ST-10-02C Annex B), roll-up, test matrix
  budgets   technical budgets and margins by phase and policy (D2 Chapter 7, Appendix C)
  exchange  ReqIF 1.2, StrictDoc .sdoc, CSV; import of SpaceCDF's RTM export
  cases     command implementations -> results, NUMBERS rows and pass/fail checks
  cli       ``c2o-se_trace`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_se_trace"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from .budgets import evaluate_budget, load_budget, load_policy  # noqa: E402
from .graph import impact, structure, tbx_register  # noqa: E402
from .model import load_evidence, load_requirements, load_vcd  # noqa: E402
from .quality import check_all  # noqa: E402
from .trace import evaluate_requirements, flowdown_findings  # noqa: E402
from .vcd import drd_rows, rollup, test_matrix  # noqa: E402

__all__ = ["evaluate_budget", "load_budget", "load_policy", "impact", "structure", "tbx_register",
           "load_evidence", "load_requirements", "load_vcd", "check_all", "evaluate_requirements",
           "flowdown_findings", "drd_rows", "rollup", "test_matrix", "__version__", "TOOL"]
