"""c2o_testlevels: environmental test levels shared by volumes S1, S2 and V1 (tool T5, MIT).

Modules
  curve      log-log break-point curves: exact integrals, envelopes, crossings, band scaling
  psd        random ASD (g^2/Hz): g_rms, velocity and displacement rms in closed form
  vibration  random test levels from an MPE (margins, durations, workmanship floor,
             tolerances, run-up, notching, P95/50)
  response   Miles' equation and the exact SDOF integral that checks it
  sine       sine levels, sweep time, displacement/velocity, crossover, notching
  shock      SRS levels, envelopes, margins, SRS of a time history, half-sine benchmark
  thermal    TVAC ranges by the ECSS ladder and by GEVS, cycles, dwell, durations
  standards  the data files that hold every level and margin (with clause and status)
  cases      YAML case files -> results, NUMBERS rows and pass/fail checks
  cli        ``c2o-testlevels`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_testlevels"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from .curve import Curve, crossings, envelope  # noqa: E402
from .psd import PSD, as_psd, grms_breakpoints, psd_envelope  # noqa: E402
from .response import miles, miles_grms, sdof_grms, transmissibility  # noqa: E402
from .shock import SRS, as_srs, srs_envelope, srs_level, srs_margin_db  # noqa: E402
from .sine import crossover_frequency, sine_level, sweep_time_s  # noqa: E402
from .standards import load_standard  # noqa: E402
from .thermal import TempRange, ecss_ranges, gevs_ranges  # noqa: E402
from .vibration import random_level, random_levels, tolerance_band, workmanship  # noqa: E402

__all__ = ["Curve", "crossings", "envelope", "PSD", "as_psd", "grms_breakpoints", "psd_envelope",
           "miles", "miles_grms", "sdof_grms", "transmissibility", "SRS", "as_srs", "srs_envelope",
           "srs_level", "srs_margin_db", "crossover_frequency", "sine_level", "sweep_time_s",
           "load_standard", "TempRange", "ecss_ranges", "gevs_ranges", "random_level",
           "random_levels", "tolerance_band", "workmanship", "__version__"]
