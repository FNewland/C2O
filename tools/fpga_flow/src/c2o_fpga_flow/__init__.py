"""c2o_fpga_flow: open FPGA flow and SEU budget for volume S6 (tool T17, MIT).

Modules
  toolchain  find Yosys, nextpnr, IceStorm, SymbiYosys, GHDL, Icarus Verilog, Verilator
             (native or YoWASP builds) and record their versions
  flow       synthesis, place and route, bitstream, timing, simulation, formal; report parsers
  models     cycle-level reference models (windowed watchdog, SEC-DED (39,32))
  seu        configuration-memory upset rate, essential upsets, scrub period, TMR partitions
  tmr        TMR reliability (voter, common cause, partitioning, register TMR), overhead
  edac       SEC-DED word model with scrubbing, symbol codes, MBE rate, scrub-engine sizing
  stats      Poisson limits, zero-failure and sample-size rules, beam-test planning
  cases      YAML case files -> results, NUMBERS rows and pass/fail checks
  cli        ``c2o-fpga_flow`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_fpga_flow"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from pathlib import Path as _Path  # noqa: E402

_core.i18n.register(_Path(__file__).resolve().parent / "i18n")
from .edac import mbe_rate, p_ge2, scrub_engine, symbol_code_ue_rate, ue_rate  # noqa: E402
from .flow import bitstream, formal, pnr, simulate, synth  # noqa: E402
from .models import secded_decode, secded_encode, watchdog_bites, watchdog_sizing  # noqa: E402
from .seu import (device_upset_rate, essential_upset_rate, p_tmr_defeat,  # noqa: E402
                  simplex_unavailability, tmr_failure_rate)
from .stats import poisson_upper, zero_failure_trials  # noqa: E402
from .tmr import r_tmr, r_tmr_partitioned, r_tmr_time  # noqa: E402

__all__ = ["mbe_rate", "p_ge2", "scrub_engine", "symbol_code_ue_rate", "ue_rate", "bitstream",
           "formal", "pnr", "simulate", "synth", "secded_decode", "secded_encode", "watchdog_bites",
           "watchdog_sizing", "device_upset_rate", "essential_upset_rate", "p_tmr_defeat",
           "simplex_unavailability", "tmr_failure_rate", "poisson_upper", "zero_failure_trials",
           "r_tmr", "r_tmr_partitioned", "r_tmr_time", "__version__"]
