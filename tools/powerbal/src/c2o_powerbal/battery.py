"""Battery state of charge by time stepping (the energy-bucket model of eps.yaml).

The model is the one ``eps.yaml`` describes and S3 WE13.2 calls model S:

* SoC is stored energy over nameplate energy;
* net power ``P = generation - load`` charges with coulombic efficiency
  ``eta_c`` (on power) and discharges through ``eta_d``;
* above ``cv_taper_start`` the charge power falls linearly to zero at 100 % (CV phase);
* terminal voltage ``V = OCV(SoC) + I R`` with a linear OCV between ``soc_0_v``
  and ``soc_100_v`` and ``I = P / OCV``.

Independent routes in the tests: constant-power discharge against
``dSoC = P t / E``; the CV taper against its exponential closed form.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

import numpy as np


@dataclass
class BatterySpec:
    capacity_j: float
    soc_0_v: float
    soc_100_v: float
    internal_r_ohm: float = 0.0
    charge_efficiency: float = 1.0
    discharge_efficiency: float = 1.0
    cv_taper_start: float = 1.0          # fraction of SoC; 1.0 = no taper
    max_charge_w: float = math.inf

    def ocv(self, soc):
        return self.soc_0_v + (self.soc_100_v - self.soc_0_v) * np.clip(soc, 0.0, 1.0)

    def soc_at_voltage(self, v: float) -> float:
        return (v - self.soc_0_v) / (self.soc_100_v - self.soc_0_v)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class SocTrace:
    t_s: np.ndarray
    soc: np.ndarray          # fraction, after each step
    v: np.ndarray            # terminal voltage, V
    p_batt_w: np.ndarray     # power into (+) or out of (-) the battery terminals
    shunted_w: np.ndarray    # surplus the array could not put into the battery

    @property
    def soc_min(self) -> float:
        return float(self.soc.min())

    @property
    def soc_max(self) -> float:
        return float(self.soc.max())


def step(spec: BatterySpec, soc: float, p_net_w: float, dt_s: float) -> tuple[float, float, float]:
    """One explicit step. Returns (new SoC, battery terminal power, shunted power)."""
    net = p_net_w
    shunt = 0.0
    if net > 0:
        cap = min(net, spec.max_charge_w)
        if soc > spec.cv_taper_start and spec.cv_taper_start < 1.0:
            cap *= max(0.0, (1.0 - soc) / (1.0 - spec.cv_taper_start))
        shunt = net - cap
        net = cap
        stored = net * spec.charge_efficiency
    else:
        stored = net / spec.discharge_efficiency
    soc = min(1.0, max(0.0, soc + stored * dt_s / spec.capacity_j))
    return soc, net, shunt


def simulate(spec: BatterySpec, p_net_w, dt_s, soc0: float = 1.0) -> SocTrace:
    """Integrate SoC for a net-power history (W, one value per step).

    ``dt_s`` is one step length or an array of step lengths (same size as the power).
    """
    p = np.asarray(p_net_w, dtype=float)
    n = p.size
    dts = np.broadcast_to(np.asarray(dt_s, dtype=float), (n,))
    soc_a, v_a, pb_a, sh_a = np.empty(n), np.empty(n), np.empty(n), np.empty(n)
    soc = soc0
    for i in range(n):
        soc, pb, sh = step(spec, soc, float(p[i]), float(dts[i]))
        e = float(spec.ocv(soc))
        cur = pb / e if e > 0 else 0.0
        soc_a[i], v_a[i], pb_a[i], sh_a[i] = soc, e + cur * spec.internal_r_ohm, pb, sh
    return SocTrace(np.cumsum(dts), soc_a, v_a, pb_a, sh_a)


def periodic(spec: BatterySpec, p_net_orbit_w, dt_s: float, soc0: float = 1.0,
             max_orbits: int = 200, tol: float = 1e-7) -> tuple[SocTrace, int]:
    """Repeat one orbit's net-power profile until SoC at the orbit start repeats.

    Returns (trace of the last orbit, number of orbits run). If the orbit has a
    net energy deficit the SoC walks down and the last orbit run is returned.
    """
    soc = soc0
    tr = None
    for k in range(1, max_orbits + 1):
        tr = simulate(spec, p_net_orbit_w, dt_s, soc)
        if abs(tr.soc[-1] - soc) < tol:
            return tr, k
        soc = float(tr.soc[-1])
    return tr, max_orbits


def orbit_swing(trace: SocTrace) -> dict:
    """SoC extremes and the depth of the orbit's discharge (max before min to min)."""
    i_min = int(np.argmin(trace.soc))
    pre = trace.soc[: i_min + 1]
    top = float(pre.max()) if pre.size else float(trace.soc[0])
    return {"soc_min": float(trace.soc.min()), "soc_max": float(trace.soc.max()),
            "dod": top - float(trace.soc.min()), "v_min": float(trace.v.min()),
            "v_max": float(trace.v.max())}


def eclipse_dod(p_ecl_w: float, t_ecl_s: float, spec: BatterySpec) -> float:
    """Closed form: energy drawn in eclipse over nameplate energy."""
    return p_ecl_w * t_ecl_s / spec.discharge_efficiency / spec.capacity_j


def ocv_after_discharge(spec: BatterySpec, soc_start: float, p_w: float, t_s: float) -> float:
    """Open-circuit voltage after a constant-power discharge (time-stepped)."""
    n = max(1, int(math.ceil(t_s / 1.0)))
    tr = simulate(spec, np.full(n, -abs(p_w)), t_s / n, soc_start)
    return float(spec.ocv(tr.soc[-1]))
