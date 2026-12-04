"""Blow-down monopropellant system: tank pressure, Isp(P), F(P), burn by burn.

The model is the one the EOSAT-1 configuration describes (``prop.yaml``):

* ullage gas expands as P V_u^n = const (n = 1 isothermal, the configuration's choice;
  n = gamma gives the adiabatic limit), V_u = V_tank - m_p/rho_p;
* thrust proportional to tank pressure, F = F_BOL P/P_BOL;
* Isp linear in pressure between (P_EOL, Isp_EOL) and (P_BOL, Isp_BOL), where P_EOL is the
  stated end-of-life pressure (the isothermal depletion pressure for EOSAT-1).

A burn of dv from propellant state m_1 ends at the m_2 that solves

    dv = integral_{m_2}^{m_1} Isp(m) g0 / (m_dry + m) dm,

and lasts t = integral_{m_2}^{m_1} Isp(m) g0 / F(m) dm. Both integrals are done by adaptive
quadrature (``scipy.integrate.quad``) and the end state by Brent's method, so there is no
time step. The book's scripts step in time (0.02-0.05 s); the tests compare the two.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from scipy.integrate import quad
from scipy.optimize import brentq

from ._core import g0

_QUAD = {"epsabs": 0.0, "epsrel": 1e-11, "limit": 200}


@dataclass(frozen=True)
class BurnResult:
    dv: float                 # m/s achieved
    m_p_before: float         # kg
    m_p_after: float          # kg
    t: float                  # s, burn duration
    p_before: float           # Pa
    p_after: float            # Pa
    thrust_before: float      # N
    thrust_after: float       # N
    isp_before: float         # s
    isp_after: float          # s
    impulse: float            # N s (= integral of Isp g0 dm)
    exhausted: bool = False   # True if the propellant (above the floor) ran out first

    @property
    def used(self) -> float:
        return self.m_p_before - self.m_p_after

    @property
    def isp_mean(self) -> float:
        """Mass-averaged Isp over the burn, s."""
        return self.impulse / (self.used * g0) if self.used > 0 else self.isp_before

    def to_dict(self) -> dict:
        d = asdict(self)
        d.update(used=self.used, isp_mean=self.isp_mean)
        return d


@dataclass(frozen=True)
class BlowdownSystem:
    """A blow-down tank and thruster on a spacecraft. All quantities SI."""

    m_dry: float              # kg, spacecraft dry mass (includes the propulsion dry mass)
    m_prop: float             # kg, propellant loaded at BOL
    rho_prop: float           # kg/m^3
    v_tank: float             # m^3
    p_bol: float              # Pa at m_prop
    p_eol: float              # Pa, end-of-life pressure that anchors Isp(P)
    isp_bol: float            # s
    isp_eol: float            # s
    thrust_bol: float         # N
    polytropic_n: float = 1.0
    propellant: str = ""

    # -- construction -------------------------------------------------------------------
    @classmethod
    def from_prop_yaml(cls, d: dict, polytropic_n: float = 1.0) -> "BlowdownSystem":
        """From a mapping in the ``prop.yaml`` key convention (bar, cm3, kg, s, N)."""
        return cls(m_dry=float(d["sc_dry_mass_kg"]), m_prop=float(d["propellant_mass_kg"]),
                   rho_prop=float(d["propellant_density_kg_m3"]),
                   v_tank=float(d["tank_volume_cm3"]) * 1e-6,
                   p_bol=float(d["tank_pressure_bol_bar"]) * 1e5,
                   p_eol=float(d["tank_pressure_eol_bar"]) * 1e5,
                   isp_bol=float(d["isp_bol_s"]), isp_eol=float(d["isp_eol_s"]),
                   thrust_bol=float(d["thrust_bol_n"]), polytropic_n=polytropic_n,
                   propellant=str(d.get("propellant", "")))

    @classmethod
    def from_eosat1(cls, cfg, polytropic_n: float = 1.0) -> tuple["BlowdownSystem", dict]:
        """From the EOSAT-1 loader; returns the system and the provenance of each value."""
        f = "subsystems/prop.yaml:"
        keys = {"m_dry": "sc_dry_mass_kg", "m_prop": "propellant_mass_kg",
                "rho_prop": "propellant_density_kg_m3", "v_tank": "tank_volume_cm3",
                "p_bol": "tank_pressure_bol_bar", "p_eol": "tank_pressure_eol_bar",
                "isp_bol": "isp_bol_s", "isp_eol": "isp_eol_s", "thrust_bol": "thrust_bol_n"}
        vals, prov = {}, {}
        for k, key in keys.items():
            v = cfg.get(f + key)
            vals[k], prov[k] = float(v.v), str(v.source)
        vals["propellant"] = str(cfg.get(f + "propellant").v)
        return cls(polytropic_n=polytropic_n, **vals), prov

    # -- state ----------------------------------------------------------------------------
    @property
    def v_prop0(self) -> float:
        return self.m_prop / self.rho_prop

    @property
    def v_ullage0(self) -> float:
        v = self.v_tank - self.v_prop0
        if v <= 0:
            raise ValueError("tank too small for the propellant load")
        return v

    @property
    def blowdown_ratio(self) -> float:
        """V_tank / V_ullage,0 (equals P_BOL/P_end for isothermal expansion)."""
        return self.v_tank / self.v_ullage0

    def pressure(self, m_p: float) -> float:
        return self.p_bol * (self.v_ullage0 / (self.v_tank - m_p / self.rho_prop)) ** self.polytropic_n

    @property
    def p_end(self) -> float:
        """Tank pressure when the propellant is gone, Pa."""
        return self.pressure(0.0)

    def isp(self, m_p: float) -> float:
        p = self.pressure(m_p)
        return self.isp_eol + (self.isp_bol - self.isp_eol) * (p - self.p_eol) / (self.p_bol - self.p_eol)

    def thrust(self, m_p: float) -> float:
        return self.thrust_bol * self.pressure(m_p) / self.p_bol

    def state(self, m_p: float) -> tuple[float, float, float]:
        """(P Pa, Isp s, F N) at propellant mass m_p."""
        return self.pressure(m_p), self.isp(m_p), self.thrust(m_p)

    @property
    def m_wet(self) -> float:
        return self.m_dry + self.m_prop

    # -- integrals ------------------------------------------------------------------------
    def dv_between(self, m_lo: float, m_hi: float, m_dry: float | None = None) -> float:
        md = self.m_dry if m_dry is None else m_dry
        if m_hi <= m_lo:
            return 0.0
        return quad(lambda m: self.isp(m) * g0 / (md + m), m_lo, m_hi, **_QUAD)[0]

    def time_between(self, m_lo: float, m_hi: float) -> float:
        if m_hi <= m_lo:
            return 0.0
        return quad(lambda m: self.isp(m) * g0 / self.thrust(m), m_lo, m_hi, **_QUAD)[0]

    def impulse_between(self, m_lo: float, m_hi: float) -> float:
        if m_hi <= m_lo:
            return 0.0
        return quad(lambda m: self.isp(m) * g0, m_lo, m_hi, **_QUAD)[0]

    def capability(self, floor: float = 0.0, m_p: float | None = None) -> float:
        """dv from burning the load (or m_p) down to ``floor`` kg, m/s."""
        return self.dv_between(floor, self.m_prop if m_p is None else m_p)

    def total_impulse(self, floor: float = 0.0) -> float:
        return self.impulse_between(floor, self.m_prop)

    def firing_time(self, floor: float = 0.0) -> float:
        return self.time_between(floor, self.m_prop)

    def mass_averaged_isp(self) -> float:
        return self.total_impulse() / (self.m_prop * g0)

    def burn(self, m_p: float, dv: float, floor: float = 0.0, m_dry: float | None = None) -> BurnResult:
        """Burn dv starting at propellant mass m_p; stops at ``floor`` if the propellant runs out."""
        if dv < 0:
            raise ValueError("dv must be >= 0 (the sign of a burn is a direction, not a mass)")
        avail = self.dv_between(floor, m_p, m_dry)
        if dv == 0:
            m2, exhausted = m_p, False
        elif dv >= avail:
            m2, exhausted = floor, dv > avail * (1 + 1e-12)
        else:
            m2 = brentq(lambda x: self.dv_between(x, m_p, m_dry) - dv, floor, m_p,
                        xtol=1e-15, rtol=1e-14, maxiter=200)
            exhausted = False
        p1, i1, f1 = self.state(m_p)
        p2, i2, f2 = self.state(m2)
        res = BurnResult(dv=min(dv, avail), m_p_before=m_p, m_p_after=m2,
                         t=self.time_between(m2, m_p), p_before=p1, p_after=p2,
                         thrust_before=f1, thrust_after=f2, isp_before=i1, isp_after=i2,
                         impulse=self.impulse_between(m2, m_p), exhausted=exhausted)
        return res

    def sequence(self, dvs: list[float], m_p: float | None = None, floor: float = 0.0) -> list[BurnResult]:
        """Burns in order; each starts where the last ended."""
        out, m = [], self.m_prop if m_p is None else m_p
        for dv in dvs:
            r = self.burn(m, dv, floor)
            out.append(r)
            m = r.m_p_after
        return out

    def summary(self, floor: float = 0.0) -> dict:
        isp_mean = 0.5 * (self.isp_bol + self.isp_eol)
        from .rocket import capability as cap
        t = self.firing_time()
        imp = self.total_impulse()
        return {
            "propellant": self.propellant, "m_dry_kg": self.m_dry, "m_prop_kg": self.m_prop,
            "m_wet_kg": self.m_wet, "polytropic_n": self.polytropic_n,
            "v_prop_cm3": self.v_prop0 * 1e6, "v_ullage_cm3": self.v_ullage0 * 1e6,
            "ullage_fraction": self.v_ullage0 / self.v_tank, "blowdown_ratio": self.blowdown_ratio,
            "p_end_bar": self.p_end / 1e5, "p_eol_stated_bar": self.p_eol / 1e5,
            "thrust_end_N": self.thrust(0.0),
            "dv_bol_isp": cap(self.m_dry, self.m_prop, self.isp_bol),
            "dv_mean_isp": cap(self.m_dry, self.m_prop, isp_mean),
            "dv_eol_isp": cap(self.m_dry, self.m_prop, self.isp_eol),
            "dv_blowdown": self.capability(),
            "dv_blowdown_floor": self.capability(floor), "floor_kg": floor,
            "total_impulse_mean_isp_Ns": self.m_prop * isp_mean * g0,
            "total_impulse_blowdown_Ns": imp, "firing_time_s": t,
            "mean_thrust_N": imp / t, "mass_averaged_isp_s": imp / (self.m_prop * g0),
            "mdot_bol_kg_s": self.thrust(self.m_prop) / (self.isp(self.m_prop) * g0),
            "mdot_end_kg_s": self.thrust(0.0) / (self.isp(0.0) * g0),
        }


def tank_volume_for(v_prop: float, blowdown_ratio: float) -> float:
    """Tank volume that gives a blow-down ratio B with a propellant volume V_p: V_p B/(B - 1)."""
    return v_prop * blowdown_ratio / (blowdown_ratio - 1.0)


def isothermal_end_pressure(p0: float, v_ullage0: float, v_tank: float) -> float:
    """Boyle: P_end = P0 V_u0 / V_tank."""
    return p0 * v_ullage0 / v_tank


def adiabatic_end_pressure(p0: float, v_ullage0: float, v_tank: float, gamma: float) -> float:
    return p0 * (v_ullage0 / v_tank) ** gamma


def adiabatic_end_temperature(t0: float, v_ullage0: float, v_tank: float, gamma: float) -> float:
    return t0 * (v_ullage0 / v_tank) ** (gamma - 1.0)


def gas_energy(p: float, v: float, gamma: float) -> float:
    """Stored energy of the pressurant P V/(gamma - 1), J (the pressure-vessel criterion)."""
    return p * v / (gamma - 1.0)


__all__ = ["BlowdownSystem", "BurnResult", "tank_volume_for", "isothermal_end_pressure",
           "adiabatic_end_pressure", "adiabatic_end_temperature", "gas_energy"]
