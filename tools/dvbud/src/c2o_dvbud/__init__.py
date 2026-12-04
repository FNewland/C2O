"""c2o_dvbud: delta-v and propellant budgets, disposal and drag-sail sizing (tool T9, MIT).

Modules
  rocket       Tsiolkovsky: dv, propellant, burn time, total impulse
  blowdown     blow-down tank: P(m_p), Isp(P), F(P); burns by quadrature, capability, impulse
  manoeuvres   Hohmann, apsis change (disposal), small a changes, plane changes, drag make-up,
               collision-avoidance sizing (Clohessy-Wiltshire)
  finite_burn  arc losses of finite burns (closed forms)
  lifetime     drag decay of circular and eccentric orbits, perigee and sail sizing
  spacecdf     SpaceCDF's disposal model (MIT), imported for the NRLMSIS 2.1 density
  budget       manoeuvre-by-manoeuvre budget with margins, capability and propellant check
  cases        YAML case files -> results, NUMBERS rows and pass/fail checks
  cli          ``c2o-dvbud`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_dvbud"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from pathlib import Path as _Path  # noqa: E402

_core.i18n.register(_Path(__file__).resolve().parent / "i18n")
from .blowdown import BlowdownSystem, BurnResult  # noqa: E402
from .finite_burn import perigee_lowering_loss_fraction, sma_loss_fraction  # noqa: E402
from .lifetime import (Exponential, SpaceCDFMsis, lifetime_circular, lifetime_eccentric,  # noqa: E402
                       perigee_for_lifetime, sail_area_for_lifetime)
from .manoeuvres import (YEAR, cam_alongtrack_dv, circular_speed, drag_makeup_per_year,  # noqa: E402
                         hohmann, perigee_lowering, plane_change)
from .rocket import burn_time, capability, dv_from_masses, propellant_for_dv, total_impulse  # noqa: E402

__all__ = ["BlowdownSystem", "BurnResult", "perigee_lowering_loss_fraction", "sma_loss_fraction",
           "Exponential", "SpaceCDFMsis", "lifetime_circular", "lifetime_eccentric",
           "perigee_for_lifetime", "sail_area_for_lifetime", "YEAR", "cam_alongtrack_dv",
           "circular_speed", "drag_makeup_per_year", "hohmann", "perigee_lowering", "plane_change",
           "burn_time", "capability", "dv_from_masses", "propellant_for_dv", "total_impulse",
           "__version__"]
