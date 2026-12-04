"""c2o_fsw_kit: flight-software analysis helpers for volume S7 (tool T18, MIT).

Modules
  sched       utilisation tests, exact response-time analysis with blocking, breakdown
              and WCET sensitivity, exact event-driven simulation (second route)
  inversion   jobs sharing mutexes under no protocol, priority inheritance and the
              immediate priority ceiling protocol
  dictionary  TM/TC dictionaries from the EOSAT-1 configuration, XTCE and F Prime JSON;
              diff; export to F Prime JSON
  pus         PUS-C (ECSS-E-ST-70-41C) service and subservice coverage of the catalogue
  cases       YAML case files -> results, NUMBERS rows and pass/fail checks
  cli         ``c2o-fsw_kit`` command line

Importable API for other tools (for example T23 ``fsw_sil``)::

    from c2o_fsw_kit import Task, rta, simulate, load_eosat1, load_fprime, diff, coverage
    d = diff(load_eosat1(), load_fprime("Ref.json"), mapping={"commands": {...}})
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_fsw_kit"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from .dictionary import (Dictionary, diff, load_eosat1, load_fprime, load_xtce, to_fprime,  # noqa: E402
                         write_fprime)
from .inversion import Job, compare, simulate_jobs  # noqa: E402
from .pus import coverage, load_standard  # noqa: E402
from .sched import (CriticalSection, Task, blocking_terms, breakdown_factor, hyperperiod,  # noqa: E402
                    ll_bound, max_wcet, rta, simulate, utilisation, utilisation_tests,
                    watchdog_kick_interval)

__all__ = ["Task", "CriticalSection", "rta", "simulate", "utilisation", "utilisation_tests", "ll_bound",
           "hyperperiod", "breakdown_factor", "max_wcet", "blocking_terms", "watchdog_kick_interval",
           "Job", "simulate_jobs", "compare", "Dictionary", "load_eosat1", "load_xtce", "load_fprime",
           "diff", "to_fprime", "write_fprime", "coverage", "load_standard", "__version__"]
