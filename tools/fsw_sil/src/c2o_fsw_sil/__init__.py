"""c2o_fsw_sil: flight software in the loop with the EOSAT-1 simulator (tool T23, MIT).

Modules
  packets    CCSDS space packets with a PUS secondary header; EOSAT-1 and PUS-C profiles; CRC-16; CUC
  framing    the TCP record framing of the simulator's TM/TC ports (length word, VC escape)
  services   S1, S3, S5, S17, S20 application-data codecs (EOSAT-1 wire formats)
  database   the EOSAT-1 TM/TC database read as data (HK structures, parameters, events, TCs, S12)
  obsw       the minimal external OBSW: PUS 1/3/5/17/20, EPS housekeeping and FDIR (no I/O)
  bus        the SIL I/O boundary: sensor frames, actuator commands, the bus protocol of the patch
  runtime    the OBSW as a separate process (proxy, replace, standalone modes)
  harness    simulator and OBSW processes, a ground client that commands like the MCS
  siltest    SIL test cases from the operations cards and the case file; reference comparison
  compat     PUS compatibility findings, packet checks, spacepackets cross-check
  cases      YAML case files -> results, NUMBERS rows and checks
  cli        ``c2o-fsw_sil`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_fsw_sil"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from .database import Database, HkStructure, load as load_database  # noqa: E402
from .obsw import ActuatorCommand, Obsw, ObswConfig, SensorFrame  # noqa: E402
from .packets import EOSAT1, PUSC, Profile, build_tc, build_tm, crc16, parse  # noqa: E402

__all__ = ["Database", "HkStructure", "load_database", "ActuatorCommand", "Obsw", "ObswConfig",
           "SensorFrame", "EOSAT1", "PUSC", "Profile", "build_tc", "build_tm", "crc16", "parse",
           "__version__"]
