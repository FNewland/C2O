"""Rocket equation (Tsiolkovsky) for one burn, in SI.

    dv = Isp g0 ln(m0/mf)            m_p = m0 (1 - exp(-dv/(Isp g0)))

Constant thrust F with mass flow mdot = F/(Isp g0): the burn that gives dv lasts
t = m_p/mdot exactly (the mass falls during the burn, so t < m0 dv/F).
"""
from __future__ import annotations

import math

from ._core import g0


def exhaust_velocity(isp_s: float) -> float:
    """Effective exhaust velocity c = Isp g0, m/s."""
    return isp_s * g0


def dv_from_masses(m0: float, mf: float, isp_s: float) -> float:
    """Ideal dv of a burn from initial mass m0 to final mass mf, m/s."""
    if not 0 < mf <= m0:
        raise ValueError("need 0 < mf <= m0")
    return exhaust_velocity(isp_s) * math.log(m0 / mf)


def capability(m_dry: float, m_prop: float, isp_s: float) -> float:
    """dv from burning all of m_prop off m_dry + m_prop at one Isp, m/s."""
    return dv_from_masses(m_dry + m_prop, m_dry, isp_s)


def propellant_for_dv(m0: float, dv: float, isp_s: float) -> float:
    """Propellant mass a burn of dv uses, starting from mass m0, kg."""
    return m0 * (1.0 - math.exp(-dv / exhaust_velocity(isp_s)))


def propellant_for_dv_final(mf: float, dv: float, isp_s: float) -> float:
    """Propellant mass for dv given the mass after the burn, kg (m_p = mf (e^(dv/c) - 1))."""
    return mf * math.expm1(dv / exhaust_velocity(isp_s))


def mass_flow(thrust: float, isp_s: float) -> float:
    """kg/s."""
    return thrust / exhaust_velocity(isp_s)


def burn_time(m0: float, dv: float, thrust: float, isp_s: float) -> float:
    """Duration of a constant-thrust burn of dv from mass m0 (mass falls during the burn), s."""
    return propellant_for_dv(m0, dv, isp_s) / mass_flow(thrust, isp_s)


def burn_time_constant_mass(m: float, dv: float, thrust: float) -> float:
    """t = m dv / F, the first estimate (mass held constant), s."""
    return m * dv / thrust


def dv_of_burn(m0: float, thrust: float, isp_s: float, t: float) -> float:
    """dv of a constant-thrust burn of duration t from mass m0, m/s."""
    mf = m0 - mass_flow(thrust, isp_s) * t
    return dv_from_masses(m0, mf, isp_s)


def total_impulse(m_prop: float, isp_s: float) -> float:
    """I = m_p Isp g0, N s."""
    return m_prop * exhaust_velocity(isp_s)


def small_dv_error(m_dry: float, m_prop: float, isp_s: float, reference: str = "dry") -> float:
    """Relative error of the linear form dv ~ c m_p/m_ref against the exact equation.

    ``reference`` is "dry" (m_ref = m_dry) or "mid" (m_ref = m_dry + m_prop/2).
    """
    exact = capability(m_dry, m_prop, isp_s)
    m_ref = m_dry if reference == "dry" else m_dry + 0.5 * m_prop
    return exhaust_velocity(isp_s) * m_prop / m_ref / exact - 1.0
