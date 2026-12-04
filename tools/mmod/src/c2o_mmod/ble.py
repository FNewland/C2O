"""Single-wall ballistic limit: the Cour-Palais equation (NASA JSC-64399 eqs. 4-1 to 4-6).

SI in and out: diameter and thickness in m, density in kg/m^3, speed in m/s,
angles as cosines. The equation itself is written in cm, g/cm^3 and km/s; the
conversion is done here.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import models


@dataclass(frozen=True)
class Wall:
    """A monolithic plate. ``bhn`` is the Brinell hardness (dimensionless number)."""
    thickness_m: float
    density_kg_m3: float = 2700.0
    bhn: float = 95.0
    sound_speed_m_s: float = 5100.0
    material: str = "al6061-t6"

    @classmethod
    def of(cls, material: str, thickness_m: float) -> "Wall":
        m = models.load("cour_palais")["materials"].get(material)
        if m is None:
            raise KeyError(f"unknown wall material {material!r}")
        return cls(thickness_m, m["density_g_cm3"] * 1e3, m["bhn"], m["sound_speed_km_s"] * 1e3, material)


def _c():
    return models.load("cour_palais")


def damage_factor(mode: str = "perforation") -> float:
    k = _c()["k"]
    if mode not in k:
        raise KeyError(f"damage mode is one of {sorted(k)}")
    return float(k[mode])


def _beta(rho_p, rho_t):
    c = _c()
    r = np.asarray(rho_p, float) / rho_t
    return r, np.where(r < c["density_ratio_split"], c["beta_low"], c["beta_high"])


def penetration_depth(d_m, rho_p, v_m_s, cos_theta, wall: Wall):
    """Crater depth P_inf (m) in a semi-infinite plate of the wall's material."""
    c = _c()
    r, beta = _beta(rho_p, wall.density_kg_m3)
    d_cm = np.asarray(d_m, float) * 100.0
    vn = np.asarray(v_m_s, float) * np.asarray(cos_theta, float) / wall.sound_speed_m_s
    p_cm = (c["coefficient"] * d_cm ** c["d_exponent"] * wall.bhn ** c["bhn_exponent"]
            * r ** beta * vn ** c["velocity_exponent"])
    out = p_cm / 100.0
    return float(out) if np.ndim(out) == 0 else out


def critical_diameter(wall: Wall, rho_p, v_m_s, cos_theta=1.0, mode: str = "perforation"):
    """Projectile diameter (m) on the threshold of ``mode`` (eq. 4-6): t = k P_inf(d_c)."""
    c = _c()
    k = damage_factor(mode)
    r, beta = _beta(rho_p, wall.density_kg_m3)
    vn = np.asarray(v_m_s, float) * np.asarray(cos_theta, float) / wall.sound_speed_m_s
    t_cm = wall.thickness_m * 100.0
    unit = c["coefficient"] * wall.bhn ** c["bhn_exponent"] * r ** beta * vn ** c["velocity_exponent"]
    out = (t_cm / (k * unit)) ** (1.0 / c["d_exponent"]) / 100.0
    return float(out) if np.ndim(out) == 0 else out


def thickness_for(d_m, rho_p, v_m_s, cos_theta=1.0, wall: Wall | None = None,
                  mode: str = "perforation") -> float:
    """Wall thickness (m) that just resists ``mode`` for the given projectile: k P_inf."""
    wall = wall or Wall(1.0)
    return damage_factor(mode) * penetration_depth(d_m, rho_p, v_m_s, cos_theta, wall)


def validity_notes(v_m_s: float, theta_max_deg: float | None = None) -> list[str]:
    """Plain-language flags when the use leaves JSC-64399 Table 4-1's validated range."""
    val = _c()["validity"]
    notes = []
    if v_m_s > val["velocity_km_s_max"] * 1e3:
        notes.append(f"speed {v_m_s/1e3:g} km/s is above the {val['velocity_km_s_max']:g} km/s validated "
                     "for the Cour-Palais equation (JSC-64399 Table 4-1): extrapolated")
    if theta_max_deg is not None and theta_max_deg > val["angle_deg_note"]:
        notes.append("impact angles above 45 deg: the equation slightly over-predicts penetration (Table 4-1)")
    return notes
