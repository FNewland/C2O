"""c2o_struct: structural hand analysis for volume S1 (tool T3 of tools/TOOL_MAP.md, MIT).

Modules
  loads      limit loads, ECSS / GEVS / NASA-STD-5001 factor sets, margins of safety
  sections   section properties (rectangle, tube, equal angle, rail box, closed cell)
  beam       bending, Euler and Johnson columns, local buckling, beam frequencies
  plate      plate and sandwich rigidity, SSSS closed form, SSSS/CCCC finite differences
  joint      thread geometry, preload range, joint stiffness, separation, slip, strength
  modal      lumped stick models: eigenmodes, effective mass, Rayleigh, Dunkerley
  randvib    break-point ASD, Miles' equation and the direct SDOF integral, 3-sigma loads
  sine       transmissibility, sweep through resonance, notching, burst frequency
  materials  material table (typical values, flagged as not allowables)
  cases      YAML case files -> results, NUMBERS rows and pass/fail checks
  validation method status from the benchmark files
  cli        ``c2o-struct`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_struct"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from .beam import bending, bending_frequency, column, dunkerley, euler_load  # noqa: E402
from .joint import preload, thread  # noqa: E402
from .loads import factor_set, limit_force  # noqa: E402
from .materials import material  # noqa: E402
from .modal import StickModel  # noqa: E402
from .plate import fd_study, rigidity, sandwich_rigidity, ssss_frequency  # noqa: E402
from .randvib import PSD, Envelope, miles, sdof_grms  # noqa: E402
from .sine import transmissibility  # noqa: E402

__all__ = ["bending", "bending_frequency", "column", "dunkerley", "euler_load", "preload", "thread",
           "factor_set", "limit_force", "material", "StickModel", "fd_study", "rigidity",
           "sandwich_rigidity", "ssss_frequency", "PSD", "Envelope", "miles", "sdof_grms",
           "transmissibility", "__version__"]
