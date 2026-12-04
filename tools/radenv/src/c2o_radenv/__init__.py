"""c2o_radenv: radiation environment and effects for volume D3 (tool T10, MIT).

Modules
  runits      working units (MeV, g/cm2, rad) and their parsing at the boundary
  data        shipped tables with SHA-256 manifest (NIST, ECSS, EOSAT-1 IRBEM tables)
  stopping    NIST PSTAR/ESTAR/ASTAR range-energy, residual energy, LET, Bethe check
  spectra     integral spectra, mission fluence, EOSAT-1 AP-8/AE-8 orbit averages, user files
  solar       ESP solar-proton fluence, years of high activity, Stormer cutoff, transmission
  dose        solid-sphere and slab dose-depth (D3 CSDA method or SHIELDOSE-2), TID and RDM
  sector      box-model ray tracing and sector dose
  see         Weibull cross sections, heavy-ion and proton SEE rates, EDAC scrubbing
  ddd         NIEL, displacement damage dose, 1 MeV equivalent fluence, cell degradation
  irbem       optional IRBEM route (LGPL, loaded at call time): AE-8/AP-8, L, SHIELDOSE-2
  cases       YAML case files -> results, NUMBERS rows, checks
  validation  benchmark entry points and the VALIDATION.md generator
  cli         ``c2o-radenv`` command line
"""
from __future__ import annotations

from pathlib import Path as _Path

__version__ = "0.1.0"
TOOL = "c2o_radenv"

from . import _core  # noqa: F401,E402
from ._core import i18n as _i18n  # noqa: E402

_i18n.register(_Path(__file__).resolve().parent / "i18n")

from .dose import dose_depth, environment, tid_check  # noqa: E402
from .solar import active_years, esp_fluence, stormer_cutoff_gv, transmission  # noqa: E402
from .spectra import Spectrum, eosat1_trapped  # noqa: E402
from .stopping import let_si, table  # noqa: E402

__all__ = ["dose_depth", "environment", "tid_check", "active_years", "esp_fluence",
           "stormer_cutoff_gv", "transmission", "Spectrum", "eosat1_trapped", "let_si", "table",
           "__version__"]
