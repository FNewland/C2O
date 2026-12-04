"""c2o_ait_kit: AIT test procedures and test reports with the sim MCS as EGSE (tool T16, MIT).

P1 core (TOOL_MAP T16: ``procedure`` and ``report`` templates):

  card       read an EOSAT-1 operations card (Markdown) as data
  catalog    the TC and TM catalogues (with git blob provenance) via c2o_core.eosat1
  criteria   **Verify:** line -> tlm_check steps or an operator check
  canonical  the MCS canonical step form (sim/docs/PROCEDURE_SCHEMA.md): checker and renderer
  procedure  card -> AIT test procedure (ECSS-E-ST-10-03C Annex C content) in canonical form
  coverage   G / S / O ground-test coverage of a set of cards; functional-test duration
  report     as-run record -> test report (ECSS-E-ST-10-02C Annex C), NCR stubs, VCD evidence
  ncr        NCR records with the ECSS-Q-ST-10-09C Annex A fields
  drd        the DRD heading lists the documents are checked against
  cases      YAML case files -> results, NUMBERS rows, pass/fail checks
  cli        ``c2o-ait_kit`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_ait_kit"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from pathlib import Path as _Path  # noqa: E402

_core.i18n.register(_Path(__file__).resolve().parent / "i18n")
from .card import Card, load as load_card, parse as parse_card  # noqa: E402
from .catalog import Catalogue, load as load_catalogue  # noqa: E402
from .coverage import card_coverage, duration_h, totals, variant  # noqa: E402
from .criteria import parse as parse_verify  # noqa: E402
from .procedure import TestProcedure, build as build_procedure  # noqa: E402
from .report import TestReport, evaluate as evaluate_report  # noqa: E402

__all__ = ["Card", "load_card", "parse_card", "Catalogue", "load_catalogue", "card_coverage",
           "duration_h", "totals", "variant", "parse_verify", "TestProcedure", "build_procedure",
           "TestReport", "evaluate_report", "__version__"]
