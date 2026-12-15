"""Board-to-structure conductance defaults for the three SpaceCDF thermal models.

Owner ruling 9 of 15 December 2026: a new design defaults to the measured stack conductance
range, with a warning that states the handbook and the measured values. Existing studies and the
EOSAT-1 and NFI fixtures keep the numbers they had ("legacy").

Values and their sources (GenCube research note 11, sections A1 and A6):

* 0.05 W/K: measured conductance of a stack board to the structure (note 11, A1; confirmed there).
* 0.05 to 0.30 W/K: working range for a stack board until the joint is measured (note 11, A6; a
  synthesis, not a measurement of this design).
* 1.04 W/K: handbook value for a bolted board (note 11, A1).

The default for a new design is the low end of the range, 0.05 W/K, which gives the hotter board.

Which set a study uses is its own choice, held in ``Study.margin_policy["thermal_defaults"]``:
``"measured"`` for a new design (the create-study request sets it), absent or ``"legacy"`` for a
study made before this change. The environment variable ``SPACECDF_THERMAL_DEFAULTS`` sets the
default for studies that carry no choice (``legacy`` when it is not set).
"""
from __future__ import annotations

import os
from typing import Any

LEGACY = "legacy"
MEASURED = "measured"
PROFILES = (LEGACY, MEASURED)
ENV = "SPACECDF_THERMAL_DEFAULTS"
STUDY_KEY = "thermal_defaults"

MEASURED_W_K = 0.05
MEASURED_RANGE_W_K = (0.05, 0.30)
HANDBOOK_W_K = 1.04
SOURCE = ("GenCube research note 11 (thermal, grounding and EMC), sections A1 and A6: 0.05 W/K measured, "
          "0.05 to 0.30 W/K working range for a stack board, 1.04 W/K handbook value for a bolted board")

#: The numbers each model used before the ruling (kept for existing studies and the fixtures).
LEGACY_W_K: dict[str, float] = {
    "thermal_network.chassis_eps": 2.5,
    "thermal_network.chassis_obc": 2.0,
    "thermal_model.stack_mount": 0.3,
    "physics_closure.joint": 0.5,
    "physics_closure.interface": 0.5,
}


def _fr(v: float) -> str:
    return f"{v:g}".replace(".", ",")


def normalise(profile: Any) -> str | None:
    p = str(profile or "").strip().lower()
    return p if p in PROFILES else None


def profile_of(study: Any = None, explicit: Any = None) -> str:
    """``measured`` or ``legacy`` for a study: the explicit choice, the study's own
    ``margin_policy["thermal_defaults"]``, the environment default, then ``legacy``."""
    p = normalise(explicit)
    if p:
        return p
    mp = getattr(study, "margin_policy", None)
    if mp is None and isinstance(study, dict):
        mp = study.get("margin_policy")
    if isinstance(mp, dict):
        p = normalise(mp.get(STUDY_KEY))
        if p:
            return p
    return normalise(os.environ.get(ENV)) or LEGACY


def board_to_structure_w_k(key: str, profile: str) -> float:
    """The default conductance of one board-to-structure path (``key`` of ``LEGACY_W_K``)."""
    return MEASURED_W_K if normalise(profile) == MEASURED else LEGACY_W_K[key]


def warning(profile: str, legacy_value: float | None = None) -> dict[str, str] | None:
    """The bilingual warning a result carries while the joint is not measured.

    ``measured`` profile: the result rests on the low end of the measured range. ``legacy``
    profile with ``legacy_value``: the study keeps its earlier default, stated beside the measured
    and handbook values so the gap is visible (a note, the numbers do not change).
    """
    lo, hi = MEASURED_RANGE_W_K
    if normalise(profile) == MEASURED:
        return {
            "en": (f"Board-to-structure conductance not measured for this design: the model uses {MEASURED_W_K:g} W/K, "
                   f"the low end of the measured range {lo:g} to {hi:g} W/K. The handbook value for a bolted "
                   f"board is {HANDBOOK_W_K:g} W/K. Enter a measured value with its source to replace the default."),
            "fr": (f"Conductance carte-structure non mesurée pour cette conception : le modèle utilise "
                   f"{_fr(MEASURED_W_K)} W/K, le bas de la plage mesurée de {_fr(lo)} à {_fr(hi)} W/K. La valeur du "
                   f"manuel pour une carte boulonnée est de {_fr(HANDBOOK_W_K)} W/K. Saisissez une valeur mesurée "
                   f"avec sa source pour remplacer la valeur par défaut."),
        }
    if legacy_value is None:
        return None
    return {
        "en": (f"Board-to-structure conductance not measured: this study keeps its earlier default of "
               f"{legacy_value:g} W/K. Measured values run from {lo:g} to {hi:g} W/K and the handbook value is "
               f"{HANDBOOK_W_K:g} W/K."),
        "fr": (f"Conductance carte-structure non mesurée : cette étude conserve sa valeur par défaut antérieure de "
               f"{_fr(legacy_value)} W/K. Les valeurs mesurées vont de {_fr(lo)} à {_fr(hi)} W/K et la valeur du "
               f"manuel est de {_fr(HANDBOOK_W_K)} W/K."),
    }


def describe(profile: str, legacy_value: float | None = None) -> dict[str, Any]:
    """The block a thermal result carries: profile, value used, range, handbook value, source."""
    p = normalise(profile) or LEGACY
    return {"profile": p, "measured": False,
            "value_w_k": MEASURED_W_K if p == MEASURED else legacy_value,
            "measured_range_w_k": list(MEASURED_RANGE_W_K), "handbook_w_k": HANDBOOK_W_K, "source": SOURCE}
