"""Constant-thrust electric propulsion (EOSAT-1's iodine thruster since 2026-12).

A thrust-locked electric thruster delivers constant thrust F and specific impulse Isp
until the usable propellant is gone, so the burn integrals of :class:`BlowdownSystem`
collapse to closed forms: dv = Isp g0 ln(m1/m2), t = Isp g0 (m_p1 - m_p2)/F. The class
reuses the blow-down API (``state``, ``burn``, ``sequence``, ``capability`` and the
quadrature behind them) with P := 0, so the budget and the finite-burn machinery work
unchanged; the finite-burn (arc) loss of a long low-thrust burn comes from
:mod:`c2o_dvbud.finite_burn` as for any burn.

Design note: docs/compliance/EOSAT1_IODINE_BASELINE.md.
"""
from __future__ import annotations

from dataclasses import dataclass

from ._core import g0
from .blowdown import BlowdownSystem


@dataclass(frozen=True)
class ElectricSystem(BlowdownSystem):
    """Constant thrust and Isp; ``isp_bol == isp_eol``, no tank pressure."""

    firing_power: float = 0.0     # W

    @classmethod
    def from_prop_yaml(cls, d: dict, polytropic_n: float = 1.0) -> "ElectricSystem":
        """From a mapping in the current ``prop.yaml`` key convention (kg, s, N, W)."""
        isp = float(d["isp_s"])
        return cls(m_dry=float(d["sc_dry_mass_kg"]), m_prop=float(d["propellant_mass_kg"]),
                   rho_prop=1.0, v_tank=float("inf"), p_bol=0.0, p_eol=0.0,
                   isp_bol=isp, isp_eol=isp, thrust_bol=float(d["thrust_n"]),
                   firing_power=float(d.get("firing_power_w", 0.0)),
                   propellant=str(d.get("propellant", "")))

    @classmethod
    def from_eosat1(cls, cfg, polytropic_n: float = 1.0) -> tuple["ElectricSystem", dict]:
        f = "subsystems/prop.yaml:"
        keys = {"m_dry": "sc_dry_mass_kg", "m_prop": "propellant_mass_kg", "isp": "isp_s",
                "thrust": "thrust_n", "power": "firing_power_w"}
        vals, prov = {}, {}
        for k, key in keys.items():
            v = cfg.get(f + key)
            vals[k], prov[k] = float(v.v), str(v.source)
        return cls(m_dry=vals["m_dry"], m_prop=vals["m_prop"], rho_prop=1.0, v_tank=float("inf"),
                   p_bol=0.0, p_eol=0.0, isp_bol=vals["isp"], isp_eol=vals["isp"],
                   thrust_bol=vals["thrust"], firing_power=vals["power"],
                   propellant=str(cfg.get(f + "propellant").v)), prov

    # no tank: the blow-down state is degenerate
    @property
    def v_ullage0(self) -> float:
        return float("inf")

    @property
    def blowdown_ratio(self) -> float:
        return 1.0

    def pressure(self, m_p: float) -> float:
        return 0.0

    def isp(self, m_p: float) -> float:
        return self.isp_bol

    def thrust(self, m_p: float) -> float:
        return self.thrust_bol

    def summary(self, floor: float = 0.0) -> dict:
        t = self.firing_time()
        imp = self.total_impulse()
        return {
            "propellant": self.propellant, "type": "electric (constant thrust)",
            "m_dry_kg": self.m_dry, "m_prop_kg": self.m_prop, "m_wet_kg": self.m_wet,
            "thrust_N": self.thrust_bol, "isp_s": self.isp_bol, "firing_power_W": self.firing_power,
            "dv_mean_isp": self.capability(), "dv_blowdown": self.capability(),
            "dv_blowdown_floor": self.capability(floor), "floor_kg": floor,
            "total_impulse_mean_isp_Ns": imp, "total_impulse_blowdown_Ns": imp,
            "firing_time_s": t, "firing_time_h": t / 3600.0, "mean_thrust_N": self.thrust_bol,
            "mass_averaged_isp_s": self.isp_bol,
            "mdot_bol_kg_s": self.thrust_bol / (self.isp_bol * g0),
            "firing_energy_kWh": self.firing_power * t / 3.6e6,
        }


__all__ = ["ElectricSystem"]
