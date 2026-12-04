"""c2o_optpay: optical payload budgets (tool T15 of tools/TOOL_MAP.md, MIT).

Modules
  geometry    GSD, IFOV, FOV, flat and spherical swath, off-nadir samples, ground speed (with
              Earth rotation), matched line rate, along-track sampling, smear, geolocation
  radiometry  signal electrons (etendue, exact cone, spectral integral), EMVA 1288 noise model,
              SNR, aggregation, NEdL, saturation, threshold, dynamic range
  mtf         diffraction (closed form and numerical pupil autocorrelation), detector, smear,
              Gaussian and sinusoidal jitter, aberration allocation, system MTF
  datavol     raw and compressed rate and volume, store, downlink time and daily capacity
  instrument  the instrument file (schema c2o.optpay.instrument/1)
  cases       YAML case files -> results, NUMBERS rows and checks
  methods     method registry and validation status (validated / closed form / engineering estimate)
  cli         ``c2o-optpay`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_optpay"

from pathlib import Path as _Path  # noqa: E402

from . import _core  # noqa: F401,E402  (locates c2o_core)

_core.i18n.register(_Path(__file__).resolve().parent / "i18n")
from .datavol import downlink_time, frame_bits, raw_rate  # noqa: E402
from .geometry import (fov_full, footprint, ground_speed, ground_speed_rotating, gsd_nadir,  # noqa: E402
                       ifov, matched_line_rate, smear_pixels, swath_flat, swath_spherical, view)
from .instrument import Instrument  # noqa: E402
from .instrument import load as load_instrument  # noqa: E402
from .radiometry import Band, Detector, signal_electrons, snr  # noqa: E402

__all__ = ["downlink_time", "frame_bits", "raw_rate", "fov_full", "footprint", "ground_speed",
           "ground_speed_rotating", "gsd_nadir", "ifov", "matched_line_rate", "smear_pixels",
           "swath_flat", "swath_spherical", "view", "Instrument", "load_instrument", "Band",
           "Detector", "signal_electrons", "snr", "__version__"]
