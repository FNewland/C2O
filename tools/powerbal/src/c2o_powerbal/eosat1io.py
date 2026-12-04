"""EOSAT-1 inputs through the read-only loader :mod:`c2o_core.eosat1`.

Every value carries its provenance (file, key, blob SHA). Two values are not
in the configuration and are labelled:

* MPPT efficiency 0.97: a code constant of the simulator's EPS model
  (``eps_basic.EPSState.mppt_efficiency``), not a config key.  [ASSUMPTION]
* ``array_losses.temp_coeff_per_c`` is read raw: the loader's suffix rule
  reads the trailing ``_c`` as degrees Celsius and converts -0.002 to
  273.148 K (reported to the c2o_core owner). A coefficient per degC equals
  the coefficient per K, so the raw number is the SI value.
"""
from __future__ import annotations

from ._core import c2o_core  # noqa: F401
from c2o_core import eosat1 as _e

from .array import ArrayGeometry, LossStack
from .battery import BatterySpec

EPS = "subsystems/eps.yaml:"
MPPT_EFFICIENCY = 0.97
MPPT_NOTE = "[ASSUMPTION: eps_basic.EPSState.mppt_efficiency code constant 0.97, not in eps.yaml]"


def load(root=None):
    return _e.load(root) if root else _e.load()


def loss_stack(cfg, age_law: str = "linear") -> tuple[LossStack, dict]:
    g = lambda k: cfg.get(EPS + k)
    src = {}

    def v(key):
        val = g(key)
        src[key] = str(val.source)
        return float(val.v)

    raw_tc = cfg.raw(EPS + "array_losses.temp_coeff_per_c")
    src["array_losses.temp_coeff_per_c"] = "subsystems/eps.yaml:array_losses.temp_coeff_per_c (read raw)"
    ls = LossStack(cell_efficiency=v("cell_efficiency"),
                   inherent_degradation=v("array_losses.inherent_degradation"),
                   temp_coeff_per_k=float(raw_tc),
                   temp_ref_k=v("array_losses.temp_ref_c"),
                   array_temp_k=v("array_losses.array_temp_sunlit_c"),
                   mppt_efficiency=MPPT_EFFICIENCY,
                   harness_efficiency=v("array_losses.harness_efficiency"),
                   annual_degradation=v("array_losses.annual_degradation"),
                   life_years=float(cfg.raw(EPS + "array_losses.design_life_years")),
                   age_law=age_law)
    src["array_losses.design_life_years"] = str(g("array_losses.design_life_years").source)
    src["mppt_efficiency"] = MPPT_NOTE
    return ls, src


def geometry(cfg) -> ArrayGeometry:
    sp = cfg.raw(EPS + "solar_panels")
    faces = {f: float(sp.get(f"{f}_area_m2", 0.0)) for f in ("px", "mx", "py", "my", "pz", "mz")}
    law = "track" if sp.get("sada_present") and sp.get("sada_tracking") else "fixed"
    return ArrayGeometry(faces, float(sp["wing_py_area_m2"]), float(sp["wing_my_area_m2"]), law)


def battery(cfg) -> BatterySpec:
    b = lambda k: cfg.get(EPS + "battery." + k).v
    return BatterySpec(capacity_j=float(b("capacity_wh")), soc_0_v=float(b("soc_0_v")),
                       soc_100_v=float(b("soc_100_v")), internal_r_ohm=float(b("internal_r_ohm")),
                       charge_efficiency=float(b("charge_efficiency")),
                       discharge_efficiency=float(b("discharge_efficiency")),
                       cv_taper_start=float(b("cv_taper_start_soc_pct")))
