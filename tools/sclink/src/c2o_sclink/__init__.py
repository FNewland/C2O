"""c2o_sclink: spacecraft-side link budget and antennas (tool T14, MIT), owned by volume S8.

Modules
  budget     geometry, path loss, atmosphere, G/T de-rate, C/N0, Eb/N0, margin, ladder
  modcod     BER and required Eb/N0, CCSDS coding gains, coded symbol rate, occupied bandwidth
  noise      noise figure and temperature, Friis, system temperature, G/T, sensitivity,
             antenna temperature
  antenna    dipole, cos^q, hemisphere and microstrip patch patterns; directivity; patch
             design; pointing, polarisation and mismatch losses; antennas on the body
  stats      worst-case, RSS and statistical margin (JPL 82-76 design-control-table method)
  contacts   SGP4 station contacts and data volume per pass and per day
  eosat1io   EOSAT-1 link parameters from sim/configs/eosat1 (read-only, with provenance)
  methods    which benchmark covers which method ("engineering estimate" otherwise)
  cases      YAML case files -> results, NUMBERS rows and pass/fail checks
  cli        ``c2o-sclink`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_sclink"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from pathlib import Path as _Path  # noqa: E402

_core.i18n.register(_Path(__file__).resolve().parent / "i18n")
from .budget import (Atmosphere, GtDerate, K_DBW, Link, Receiver, Tier, evaluate, fspl_db,  # noqa: E402
                     margin_db, minimum_over_elevation, nadir_angle, slant_range)
from .modcod import ber_bpsk, channel_symbol_rate, occupied_bandwidth_hz, required_ebn0_db  # noqa: E402
from .noise import gt_dbk, nf_to_temp, sensitivity_dbm, tsys  # noqa: E402
from .antenna import (cosq, cosq_q, dipole, directivity, patch_design, pointing_loss_db,  # noqa: E402
                      polarisation_loss_db, mismatch_loss_db)
from .stats import Tolerance, analyse  # noqa: E402

__all__ = ["Atmosphere", "GtDerate", "K_DBW", "Link", "Receiver", "Tier", "evaluate", "fspl_db", "margin_db",
           "minimum_over_elevation", "nadir_angle", "slant_range", "ber_bpsk", "channel_symbol_rate",
           "occupied_bandwidth_hz", "required_ebn0_db", "gt_dbk", "nf_to_temp", "sensitivity_dbm", "tsys",
           "cosq", "cosq_q", "dipole", "directivity", "patch_design", "pointing_loss_db",
           "polarisation_loss_db", "mismatch_loss_db", "Tolerance", "analyse", "__version__"]
