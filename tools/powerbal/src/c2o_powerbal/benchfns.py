"""Scalar entry points for the benchmark files (``method:`` in ``benchmarks/*.yaml``).

Each takes SI keyword inputs (``c2o_core.bench`` parses the unit strings) and
returns one float. They call the tool's public functions; nothing is
recomputed here.
"""
from __future__ import annotations

import math

import numpy as np

from . import array as A
from . import battery as B
from . import radiation as R
from . import sizing as S
from .geometry import OrbitCase


def _stack(cell_efficiency, inherent, temp_coeff_per_k, temp_ref, array_temp, mppt, harness,
           annual=0.0, years=0.0, age_law="linear", solar_constant=A.S_1AU):
    return A.LossStack(cell_efficiency, inherent, temp_coeff_per_k, temp_ref, array_temp, mppt,
                       harness, annual, years / (365.25 * 86400.0), age_law, solar_constant)


def k_factor(life: str = "BOL", **kw) -> float:
    ls = _stack(**kw)
    return ls.k_bol() if life == "BOL" else ls.k()


def _geom(px, mx, py, my, pz, mz, wings, wing_law="track"):
    return A.ArrayGeometry({"px": px, "mx": mx, "py": py, "my": my, "pz": pz, "mz": mz},
                           wings / 2, wings / 2, wing_law)


def gen_orbit_average(k, beta, alt, px, mx, py, my, pz, mz, wings, f_ecl=None,
                      eclipse_model="cylindrical") -> float:
    f = OrbitCase.circular(alt).eclipse_fraction(beta, eclipse_model) if f_ecl is None else f_ecl
    return A.total(A.orbit_average(_geom(px, mx, py, my, pz, mz, wings), k, beta, f))


def gen_peak(k, beta, px, mx, py, my, pz, mz, wings) -> float:
    return A.peak(_geom(px, mx, py, my, pz, mz, wings), k, beta)[0]


def cauchy_cube(n: int = 200000) -> float:
    """Mean projected area of a unit cube over uniformly distributed directions
    (Fibonacci sphere), using the tool's face-illumination sum. Closed form S/4 = 1.5."""
    i = np.arange(n) + 0.5
    z = 1 - 2 * i / n
    r = np.sqrt(1 - z * z)
    th = math.pi * (1 + 5 ** 0.5) * i
    s = np.stack([r * np.cos(th), r * np.sin(th), z], axis=-1)
    g = _geom(1, 1, 1, 1, 1, 1, 0.0, "none")
    tot = 0.0
    for f in A.FACES:
        tot += g.faces[f] * np.maximum(0.0, s @ np.array(A.NORMALS[f], float))
    return float(np.mean(tot))


def d1_chain(output, p_sun, p_ecl, t_sun, t_ecl, eta_sun, eta_ecl, annual, years, temp_coeff_per_k,
             cell_temp, temp_ref, eta_cell, theta, f_pack, f_cover) -> float:
    r = S.d1_chain(p_sun, p_ecl, t_sun, t_ecl, eta_sun, eta_ecl, annual, years / (365.25 * 86400.0),
                   temp_coeff_per_k, cell_temp, temp_ref, eta_cell, theta, f_pack, f_cover)
    return getattr(r, output)


def wing_area(p_load, k, beta, f_ecl, eta_ecl, px, mx, py, my, pz, mz) -> float:
    g = _geom(px, mx, py, my, pz, mz, 0.0)
    return S.wing_area_required(p_load, g, k, beta, f_ecl, eta_ecl)["wing_area_m2"]


def battery_energy(p_ecl, t_ecl, dod, eta_dis=1.0, n_batt=1) -> float:
    return S.battery_energy(p_ecl, t_ecl, dod, eta_dis, n_batt)


def cycle_life(dod, chem="NMC") -> float:
    return S.cycle_life(dod, chem)


def ocv_after_discharge(capacity, soc_0_v, soc_100_v, soc_start, p, t) -> float:
    spec = B.BatterySpec(capacity, soc_0_v, soc_100_v)
    return B.ocv_after_discharge(spec, soc_start, p, t)


def interp_linear(x, x0, y0, x1, y1) -> float:
    return R.interp_linear(x, x0, y0, x1, y1)


def mission_fluence(t_front, rho_front, alt, inc, years, param="pmax", solar="e_max",
                    t_rear=None, rho_rear=None) -> float:
    tf = R.equivalent_thickness_cm(t_front, rho_front / 1000.0)
    tr = R.equivalent_thickness_cm(t_rear, rho_rear / 1000.0) if t_rear is not None else None
    return R.mission_fluence(tf, alt, inc, years / (365.25 * 86400.0), param, solar, tr)["total"]
