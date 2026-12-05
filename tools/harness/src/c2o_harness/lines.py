"""EOSAT-1 power distribution lines read from sim/configs/eosat1 (as data).

Each PDM line gets its power, trip level, load-shed level and worst-case current. Two
worst-case conventions are offered because two volumes use different ones:

* ``s3`` (books/S3 Ch. 10, ``analysis/ch10_harness.py``): every load at constant power at
  the minimum bus, I = P / V_min.
* ``d4`` (books/D4 §13.7.3): electronic loads at constant power at their load-shed level
  (the minimum bus if never shed); heaters are resistors rated at the nominal bus, worst
  case at the over-voltage flag, I = V_ov / R with R = V_nom^2 / P.

``aocs_power``: ``line`` takes ``simulation.yaml eps.line_power_w.aocs_wheels`` (12 W, as D4
does); ``max_mode`` takes the largest AOCS mode power in ``aocs.yaml control.modes``
(FINE_POINT 15 W, as S3 does).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import data

REF_V = 28.0     # reference bus of the configuration comment "about 150 % of nominal at 28 V"


@dataclass
class Line:
    name: str
    kind: str                    # power / heater
    power_w: float
    switchable: bool
    trip_A: float | None
    shed_V: float | None
    v_worst: float
    current_A: float
    current_ref_A: float         # P / 28 V, the reference of the trip comment (as books/D4 Table 13.4)
    model: str
    sources: dict[str, str] = field(default_factory=dict)

    @property
    def trip_ratio_ref(self) -> float | None:
        return self.trip_A / self.current_ref_A if self.trip_A else None

    @property
    def trip_ratio_worst(self) -> float | None:
        return self.trip_A / self.current_A if self.trip_A else None


@dataclass
class Bus:
    v_min: float
    v_nom: float
    v_max_ocv: float
    v_ov: float
    trip_time_s: float
    sources: dict[str, str]


def bus(cfg) -> Bus:
    m = data.load("eosat1_map.yaml")["bus"]
    vals = {k: cfg.get(m[k]) for k in ("v_min", "v_nom", "v_max_ocv", "v_ov", "trip_time")}
    return Bus(float(vals["v_min"].v), float(vals["v_nom"].v), float(vals["v_max_ocv"].v),
               float(vals["v_ov"].v), float(vals["trip_time"].v),
               {k: str(v.source) for k, v in vals.items()})


def eosat1_lines(cfg, model: str = "d4", aocs_power: str = "line",
                 overrides: dict | None = None) -> list[Line]:
    """PDM lines from the EOSAT-1 configs. ``overrides`` maps a line name to ``power_w`` and/or
    ``trip_A`` (with a ``source``) for a case that reproduces a printed table from an earlier
    baseline, e.g. the S3 Table 10.2 prop line of the former monopropellant module."""
    overrides = overrides or {}
    unknown = set(overrides) - set(cfg.raw(data.load("eosat1_map.yaml")["bus"]["lines"]))
    if unknown:
        raise KeyError(f"line_overrides name unknown PDM lines: {sorted(unknown)}")
    if model not in ("s3", "d4"):
        raise ValueError("current model must be 's3' or 'd4'")
    if aocs_power not in ("line", "max_mode"):
        raise ValueError("aocs_power must be 'line' or 'max_mode'")
    mp = data.load("eosat1_map.yaml")
    b = bus(cfg)
    trips = cfg.raw(mp["bus"]["trips"])
    sheds = cfg.raw(mp["bus"]["shed_levels"])
    states = cfg.raw(mp["bus"]["lines"])
    out = []
    for name in states:                      # config order: obc, ttc_rx, ttc_tx, ...
        spec = mp["lines"].get(name)
        if spec is None:
            raise KeyError(f"PDM line {name!r} of eps.yaml power_lines has no entry in data/eosat1_map.yaml")
        pv = cfg.get(spec["power"])
        p = float(pv.v)
        src = {"power": str(pv.source)}
        if name == "aocs_wheels" and aocs_power == "max_mode":
            modes = cfg.raw(spec["power_max_mode"])
            mode = max(modes, key=lambda k: float(modes[k].get("power_w", 0.0)))
            p = float(modes[mode]["power_w"])
            src["power"] = f"{spec['power_max_mode']}.{mode}.power_w"
        kind = spec["type"]
        shed = float(sheds[name]) if name in sheds else None
        trip = float(trips[name]) if name in trips else None
        o = overrides.get(name) or {}
        if o.get("power_w") is not None:
            p = float(o["power_w"])
            src["power"] = o.get("source", "case line_overrides")
        if o.get("trip_A") is not None:
            trip = float(o["trip_A"])
        if model == "s3":
            v = b.v_min
            i = p / v
            i_ref = p / REF_V
        elif kind == "heater":
            r = b.v_nom ** 2 / p
            v = b.v_ov
            i = v / r
            i_ref = p / REF_V
        else:
            v = shed if shed is not None else b.v_min
            i = p / v
            i_ref = p / REF_V
        src.update({"trip": f"{mp['bus']['trips']}.{name}" if o.get("trip_A") is None
                    else o.get("source", "case line_overrides"), "bus": b.sources["v_min"]})
        out.append(Line(name, kind, p, bool(spec.get("switchable", True)), trip, shed, v, i,
                        i_ref, model, src))
    return out
