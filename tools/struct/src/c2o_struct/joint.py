"""Preloaded bolted joints (TOOL_MAP T3 ``joint``).

Method of NASA-STD-5020B and NASA TM-106943 (Chambers 1995), as used in S1 Ch. 7:

* ISO 68-1 thread geometry, tensile stress area A_s = pi/4 ((d2 + d3)/2)^2
* preload from torque P = T / (K d) with a preload variation Gamma (+-) and relaxation;
  relaxation either as a factor on the minimum (``factor``: P_min = (1 - Gamma)(1 - r) P) or
  as a fraction of the minimum itself (``chambers``: P_min (1 + r) = (1 - Gamma) P, TM-106943
  Eq. 16)
* bolt stiffness E A_s / (grip + 0.8 d); clamped member by a single pressure cone of half angle
  alpha from the bearing face through the grip (tapped joint)
* stiffness factor phi = k_b / (k_b + k_c), load-introduction factor n
* separation, slip, bolt tension at ultimate (with or without separation), tension-shear
  interaction, thermal preload change, thread stripping area, tightening stress
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

# ------------------------------------------------------------------ geometry


def thread(d: float, p: float) -> dict:
    """ISO 68-1 basic profile: pitch diameter d2, minor diameter d3, stress area A_s."""
    d2 = d - 0.649519 * p
    d3 = d - 1.226869 * p
    ds = (d2 + d3) / 2.0
    return dict(d=d, p=p, d2=d2, d3=d3, ds=ds, As=math.pi / 4.0 * ds ** 2,
                A_minor=math.pi / 4.0 * d3 ** 2)


def thread_strip_area(d: float, d2: float, p: float, Le: float) -> float:
    """Shear area of an internal thread along the cylinder at diameter d over length Le."""
    return math.pi * d * Le * (0.5 + (d - d2) / (math.sqrt(3.0) * p))


# ------------------------------------------------------------------ preload
@dataclass
class Preload:
    torque: float
    nut_factor: float
    P_nom: float
    P_max: float
    P_min_sep: float
    P_min_slip: float
    variation: float
    relaxation: float
    relaxation_model: str

    def as_dict(self) -> dict:
        return asdict(self)


def preload(torque: float, K: float, d: float, variation: float = 0.35, relaxation: float = 0.05,
            n_bolts_slip: int = 1, relaxation_model: str = "factor") -> Preload:
    """Preload range from torque. Slip uses the statistical variation Gamma / sqrt(n)."""
    P = torque / (K * d)
    return preload_from_nominal(P, variation, relaxation, n_bolts_slip, relaxation_model,
                                torque=torque, K=K)


def preload_from_nominal(P: float, variation: float = 0.35, relaxation: float = 0.05,
                         n_bolts_slip: int = 1, relaxation_model: str = "factor",
                         torque: float = float("nan"), K: float = float("nan")) -> Preload:
    lo_sep = (1.0 - variation) * P
    lo_slip = (1.0 - variation / math.sqrt(n_bolts_slip)) * P
    if relaxation_model == "factor":
        lo_sep, lo_slip = lo_sep * (1 - relaxation), lo_slip * (1 - relaxation)
    elif relaxation_model == "chambers":
        lo_sep, lo_slip = lo_sep / (1 + relaxation), lo_slip / (1 + relaxation)
    else:
        raise ValueError("relaxation_model is 'factor' or 'chambers'")
    return Preload(torque, K, P, (1.0 + variation) * P, lo_sep, lo_slip, variation, relaxation,
                   relaxation_model)


def bench_preload(p_nom: float, variation: float, relaxation: float, which: str,
                  relaxation_model: str = "chambers") -> float:
    """Benchmark wrapper (any consistent force unit)."""
    pre = preload_from_nominal(p_nom, variation, relaxation, 1, relaxation_model)
    return {"min": pre.P_min_sep, "max": pre.P_max}[which]


# ------------------------------------------------------------------ stiffness
def bolt_stiffness(E: float, As: float, grip: float, d: float, extra: float = 0.8) -> tuple[float, float]:
    """k_b = E A_s / (grip + extra d) (0.4 d head + 0.4 d engaged thread by default)."""
    L = grip + extra * d
    return E * As / L, L


def cone_stiffness(E: float, grip: float, Dw: float, dh: float, alpha_deg: float = 30.0) -> float:
    """Single frustum from the bearing face (diameter Dw) through the grip, hole dh."""
    ta = math.tan(math.radians(alpha_deg))
    num = (2 * grip * ta + Dw - dh) * (Dw + dh)
    den = (2 * grip * ta + Dw + dh) * (Dw - dh)
    return math.pi * E * dh * ta / math.log(num / den)


def thermal_preload_change(alpha_bolt: float, layers: list[tuple[float, float]], dT: float,
                           k_bolt: float, k_member: float) -> float:
    """Delta P = (alpha_members - alpha_bolt) dT L k_series; layers = [(thickness, alpha), ...]."""
    L = sum(t for t, _ in layers)
    a_m = sum(t * a for t, a in layers) / L
    ks = 1.0 / (1.0 / k_bolt + 1.0 / k_member)
    return (a_m - alpha_bolt) * dT * L * ks


def tightening_stress(P: float, th: dict, mu_thread: float = 0.15) -> dict:
    """Von Mises stress in the shank at preload P with the thread torque of tightening."""
    T_th = P * (th["p"] / (2 * math.pi) + mu_thread * th["d2"] / (2 * math.cos(math.radians(30))))
    sig = P / th["As"]
    tau = 16 * T_th / (math.pi * th["ds"] ** 3)
    return dict(T_thread=T_th, sigma=sig, tau=tau, sigma_vm=math.sqrt(sig ** 2 + 3 * tau ** 2))


# ------------------------------------------------------------------ margins
@dataclass
class JointCase:
    name: str
    T: float                # external tension per bolt at limit, N
    V: float                # shear per bolt at limit, N
    mos_separation: float | None
    mos_slip: float | None
    separated_at_ultimate: bool
    bolt_load_ultimate: float
    mos_tension_ultimate: float
    mos_yield: float
    Rt: float
    Rs: float
    mos_interaction: float
    T_separation: float

    def as_dict(self) -> dict:
        return asdict(self)


def joint_case(name: str, T: float, V: float, pre: Preload, phi: float, n: float,
               f_gap: float, f_y: float, f_u: float, P_u: float, P_y: float, V_u: float,
               mu: float, dP_cold: float = 0.0, dP_hot: float = 0.0) -> JointCase:
    """Margins of one bolt under limit tension T and shear V (S1 Ch. 7 / NASA-STD-5020B logic).

    Separation: P_min_sep / (f_gap (1 - n phi) T) - 1. Slip: mu (P_min_slip - (1 - n phi) f_gap T)
    / (f_gap V) - 1. Ultimate bolt load: P_max + n phi f_u T, or f_u T once the joint has
    separated. Interaction: 1 / sqrt(R_t^2 + R_s^2) - 1.
    """
    P_sep = pre.P_min_sep + min(0.0, dP_cold)
    P_slip = pre.P_min_slip + min(0.0, dP_cold)
    P_max = pre.P_max + max(0.0, dP_hot)
    sep = P_sep / (f_gap * (1 - n * phi) * T) - 1 if T > 0 else None
    slip = (mu * (P_slip - (1 - n * phi) * f_gap * T) / (f_gap * V) - 1) if V > 0 else None
    Tu = f_u * T
    separated = (1 - n * phi) * Tu >= P_sep
    Pb_u = Tu if separated else P_max + n * phi * Tu
    Rt, Rs = Pb_u / P_u, f_u * V / V_u
    Pb_y = P_max + n * phi * f_y * T
    return JointCase(name, T, V, sep, slip, separated, Pb_u, P_u / Pb_u - 1, P_y / Pb_y - 1, Rt, Rs,
                     1 / math.hypot(Rt, Rs) - 1, P_sep / (1 - n * phi))


def pattern_loads(F: float, n_bolts: int, side: float, cg_height: float) -> dict[str, tuple[float, float]]:
    """Per-bolt (T, V) of a square four-bolt pattern under a force F along and across the axis.

    Axial: T = F / n, V = 0. Lateral: overturning couple F h carried by the two bolts of one
    row at lever ``side`` (T = F h / (2 side)), shear V = F / n.
    """
    return {"axial": (F / n_bolts, 0.0), "lateral": (F * cg_height / (2.0 * side), F / n_bolts)}


def bench_eosat1_we71(which: str) -> float:
    """Benchmark wrapper: run the EOSAT-1 imager joint example (S1 WE 7.1) and pick a value."""
    from pathlib import Path

    from .cases import run_case
    ex = Path(__file__).resolve().parents[2] / "examples" / "eosat1" / "eosat1_joint_imager_m3.yaml"
    res = run_case(ex)
    case, _, key = which.rpartition("_")
    return float(res.data["cases"][key][case])
