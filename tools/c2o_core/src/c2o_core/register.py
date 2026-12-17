"""Mission values: the SpaceCDF parameter register as the tools read it.

SpaceCDF is the design authority for the system-level values that several tools
need (total mass, orbit altitude, mission life, drag area …). It exports them as
one file, "mission values" (``c2o.register.mission_values/1``,
docs/plan_2026-12/PARAMETER_REGISTER.md)::

    schema: c2o.register.mission_values/1
    study: {id: 3f2a91c0, name: EOSAT-1}
    exported_at: "2026-12-16T15:07:27+00:00"
    version: 57                      # rises whenever any registered value changes
    parameters:
      orbit.altitude_km: {value: 513.0, unit: km, status: baselined, version: 1,
                          changed_at: "2026-09-14T15:00:00+00:00", ...}
      aero.drag_area_m2: {value: null, unit: m2, status: unknown, version: 0, ...}

A case takes a value from the register by writing a reference in place of the
typed number, the way it writes ``{eosat1: ...}`` for a configuration value::

    orbit:
      altitude: {register: orbit.altitude_km}

The reference is resolved before the tool runs (:func:`substitute`): the value
is written as the quantity a tool reads (``"513 km"``; a pure number for a value
without unit), and a provenance row in the form of ``seeded_from``
(:mod:`c2o_core.seed`, source ``spacecdf``) records what was taken. No tool
changes: each still reads a typed quantity. On the tools host the runner does
this for every run; on the command line::

    c2o-core register resolve case.yaml --register mission_values.json > case_resolved.yaml
    c2o-core register check   case.yaml --register mission_values.json

:func:`check` compares a case with a register: which values it takes from the
register, which typed values differ from the register value of the parameter the
field is known to hold (:data:`BINDINGS`), and which register values have moved
since the case last ran (``stale``).

Only the standard library and PyYAML are used.
"""
from __future__ import annotations

import copy
import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from . import units as _u

SCHEMA = "c2o.register.mission_values/1"
FORM = "register"
ENV = "C2O_REGISTER"
#: units written as a pure number: no unit, and the launch load factor in g (the unit module
#: refuses "g" on purpose; a case gives a load factor as a number)
PLAIN_UNITS = ("", "g")
MAX_BYTES = 256 * 1024

#: Which register parameter a case field holds, per case schema: ``{schema: {path: key}}``.
#: Paths are the dotted paths of :mod:`c2o_core.seed` (``mass[0]``, ``load_cases[0].axial_g``).
#: Used to tell a person that a typed value differs from the register, and to offer the
#: reference. Checked against the EOSAT-1 worked example's cases by the test suite; a field that
#: is not listed is simply not compared. Tools with no entry (thermnet, sclink and others) take their
#: values from the simulator configuration as a whole (``orbit.from: eosat1``, ``from_eosat1:``) or hold
#: per-unit values, so they have no field that is one register parameter.
BINDINGS: dict[str, dict[str, str]] = {
    "c2o.adcsbud.actuators/1": {"orbit_altitude": "orbit.altitude_km", "thrust.mass": "mass.with_system_margin_kg",
                                "period": "orbit.period_s"},
    "c2o.adcsbud.disturbances/1": {"orbit.altitude": "orbit.altitude_km", "aero.cd": "aero.drag_coefficient",
                                   "aero.area": "aero.drag_area_m2"},
    "c2o.adcsbud.momentum/1": {"orbit_rate_altitude": "orbit.altitude_km", "spacecraft.cd": "aero.drag_coefficient",
                               "spacecraft.drag_area": "aero.drag_area_m2"},
    "c2o.dvbud.budget/1": {"orbit.altitude": "orbit.altitude_km"},
    "c2o.dvbud.disposal/1": {"orbit.altitude": "orbit.altitude_km", "spacecraft.mass": "mass.with_system_margin_kg"},
    "c2o.orbenv.ao/1": {"duration": "mission.design_lifetime_years", "cira_check.altitude": "orbit.altitude_km"},
    "c2o.orbenv.density/1": {"checks[0].altitude": "orbit.altitude_km"},
    "c2o.orbenv.lifetime/1": {"spacecdf.mass": "mass.with_system_margin_kg", "spacecdf.area": "aero.drag_area_m2",
                              "spacecdf.cd": "aero.drag_coefficient"},
    "c2o.optpay.budget/1": {"geometry.altitudes[1]": "orbit.altitude_km"},
    "c2o.optpay.instrument/1": {"orbit.altitude": "orbit.altitude_km", "orbit.inclination": "orbit.inclination_deg",
                                "data.downlink_rate": "data.downlink_rate_bps"},
    "c2o.mmod.flux/1": {"orbit.altitude": "orbit.altitude_km", "orbit.inclination": "orbit.inclination_deg"},
    "c2o.mmod.risk/1": {"orbit.altitude": "orbit.altitude_km", "orbit.inclination": "orbit.inclination_deg"},
    "c2o.launch_if.fit/1": {"spacecraft.mass[0]": "mass.with_system_margin_kg", "spacecraft.mass[1]": "mass.propellant_kg",
                            "spacecraft.envelope[0]": "geometry.size_x_mm", "spacecraft.envelope[1]": "geometry.size_y_mm",
                            "spacecraft.envelope[2]": "geometry.size_z_mm"},
    "c2o.launch_if.massprops/1": {"box_inertia_mass": "mass.with_system_margin_kg", "mass[0]": "mass.with_system_margin_kg",
                                  "mass[1]": "mass.propellant_kg"},
    "c2o.compliance.casualty/1": {"inclination": "orbit.inclination_deg"},
    "c2o.compliance.lifetime/1": {"orbits[0].altitude": "orbit.altitude_km"},
    "c2o.compliance.report/1": {"spacecdf.altitude": "orbit.altitude_km", "spacecdf.mass": "mass.with_system_margin_kg"},
    "c2o.gnc_lab.control/1": {"altitude": "orbit.altitude_km", "bdot.simulate.orbit.altitude": "orbit.altitude_km",
                              "bdot.simulate.orbit.inclination": "orbit.inclination_deg"},
    "c2o.struct.loads/1": {"mass[0]": "mass.with_system_margin_kg", "mass[1]": "mass.propellant_kg",
                           "load_cases[0].axial_g": "launch.axial_load_g"},
    # added 17 December 2026 (the tools that had no bound field)
    "c2o.fe_bridge.frame6u/1": {"analysis.static.load_cases[0].axial_g": "launch.axial_load_g",
                                "analysis.static.load_cases[1].lateral_g": "launch.lateral_load_g"},
    "c2o.testlevels.environment/1": {"quasi_static.axial_g": "launch.axial_load_g", "quasi_static.lateral_g": "launch.lateral_load_g"},
    "c2o.powerbal.balance/1": {"life.mission": "mission.design_lifetime_years"},
    "c2o.radenv.ddd/1": {"cases[0].years": "mission.design_lifetime_years"},
    "c2o.radenv.dose/1": {"cases[0].years": "mission.design_lifetime_years"},
    "c2o.radenv.sector/1": {"cases[0].years": "mission.design_lifetime_years"},
}


class RegisterError(ValueError):
    """A mission-values file that cannot be read, or a reference it cannot answer.
    ``key`` is a catalogue word for the tools host (``err.register_*``)."""

    def __init__(self, message: str, key: str = "err.register_bad", **kw: Any):
        super().__init__(message)
        self.key, self.kw = key, kw


@dataclass(frozen=True)
class Entry:
    """One parameter of a register."""
    key: str
    value: Any                 # float, str, or None when SpaceCDF has no value yet
    unit: str
    status: str                # working | baselined | unknown
    version: int
    changed_at: str | None
    name: dict

    @property
    def known(self) -> bool:
        return self.value is not None

    @property
    def numeric(self) -> bool:
        return isinstance(self.value, (int, float)) and not isinstance(self.value, bool)

    def written(self) -> Any:
        """The value in the form a case holds: ``"513 km"``, a pure number, or a text."""
        if not self.known:
            raise RegisterError(f"{self.key} has no value in the register yet", "err.register_unknown", key_name=self.key)
        if not self.numeric:
            return str(self.value)
        if self.unit in PLAIN_UNITS:
            return float(self.value)
        return f"{_num(self.value)} {self.unit}"

    def si(self) -> float:
        """The value in SI (a pure number as it is). RegisterError when the unit is not one
        :mod:`c2o_core.units` knows."""
        if not self.known or not self.numeric:
            raise RegisterError(f"{self.key} is not a number", "err.register_unknown", key_name=self.key)
        if self.unit in PLAIN_UNITS:
            return float(self.value)
        try:
            return _u.convert(float(self.value), self.unit)
        except _u.UnitError as exc:
            raise RegisterError(f"{self.key}: {exc}", "err.register_unit", key_name=self.key) from None


def _num(v: float) -> str:
    """A number as text, without losing digits (``513``, ``0.07235``, ``97.39``)."""
    f = float(v)
    if f == int(f) and abs(f) < 1e15:
        return str(int(f))
    return repr(f) if len(repr(f)) <= 17 else format(f, ".12g")


class Register:
    """A loaded mission-values file."""

    def __init__(self, doc: dict, where: str = "mission values"):
        if not isinstance(doc, dict):
            raise RegisterError(f"{where}: a mission-values file is a mapping")
        if doc.get("schema") != SCHEMA:
            raise RegisterError(f"{where}: schema is {doc.get('schema')!r}, expected {SCHEMA!r}", "err.register_schema")
        params = doc.get("parameters")
        if not isinstance(params, dict) or not params:
            raise RegisterError(f"{where}: no parameters")
        self.entries: dict[str, Entry] = {}
        for key, p in params.items():
            if not isinstance(key, str) or not isinstance(p, dict) or "value" not in p:
                raise RegisterError(f"{where}: parameter {key!r} is not {{value, unit, ...}}")
            v = p["value"]
            if isinstance(v, bool) or not (v is None or isinstance(v, (int, float, str))):
                raise RegisterError(f"{where}: {key}: the value is a number, a text or null")
            if isinstance(v, float) and not math.isfinite(v):
                raise RegisterError(f"{where}: {key}: the value is not finite")
            name = p.get("name") if isinstance(p.get("name"), dict) else {}
            self.entries[key] = Entry(key=key, value=v, unit=str(p.get("unit") or ""),
                                      status=str(p.get("status") or ("unknown" if v is None else "working")),
                                      version=int(p.get("version") or 0), changed_at=p.get("changed_at") or None,
                                      name={k: str(x) for k, x in name.items() if k in ("en", "fr")})
        study = doc.get("study") if isinstance(doc.get("study"), dict) else {}
        self.study = {"id": str(study.get("id") or ""), "name": str(study.get("name") or "")}
        self.version = int(doc.get("version") or 0)
        self.exported_at = str(doc.get("exported_at") or "")
        self.doc = doc

    def get(self, key: str) -> Entry:
        try:
            return self.entries[key]
        except KeyError:
            raise RegisterError(f"{key} is not a parameter of the register", "err.register_no_key", key_name=key) from None

    def summary(self) -> dict:
        return {"study": dict(self.study), "version": self.version, "exported_at": self.exported_at,
                "parameters": len(self.entries), "known": sum(1 for e in self.entries.values() if e.known)}

    def used(self, keys) -> dict[str, dict]:
        """What a run records of the values it took: ``{key: {value, unit, version}}``."""
        return {k: {"value": self.entries[k].value, "unit": self.entries[k].unit, "version": self.entries[k].version}
                for k in sorted(set(keys)) if k in self.entries}


def loads(text: str, where: str = "mission values") -> Register:
    """A register from the text of an export (JSON or YAML)."""
    if len(text.encode("utf-8")) > MAX_BYTES:
        raise RegisterError(f"{where}: larger than {MAX_BYTES // 1024} KiB", "err.register_too_big")
    try:
        doc = json.loads(text) if text.lstrip().startswith("{") else yaml.safe_load(text)
    except (ValueError, yaml.YAMLError) as exc:
        raise RegisterError(f"{where}: {str(exc)[:200]}") from None
    return Register(doc, where)


def load(path: str | Path) -> Register:
    p = Path(path)
    try:
        return loads(p.read_text(encoding="utf-8"), str(p))
    except OSError as exc:
        raise RegisterError(f"{p}: {exc}", "err.register_missing") from None


def default_register() -> Register | None:
    """The register named by ``$C2O_REGISTER`` (a path), or ``None``."""
    env = os.environ.get(ENV)
    return load(env) if env else None


# ---------------------------------------------------------------------- references in a case
def is_ref(raw: Any) -> bool:
    """True for ``{register: <key>}`` as written in a case."""
    return isinstance(raw, dict) and len(raw) == 1 and isinstance(raw.get(FORM), str)


def find_refs(doc: Any, where: str = "") -> list[tuple[str, str]]:
    """Every ``{register: key}`` in a case: ``[(path, key)]``."""
    out: list[tuple[str, str]] = []
    if is_ref(doc):
        return [(where, doc[FORM].strip())]
    if isinstance(doc, dict):
        for k, v in doc.items():
            if not where and k in ("context", "seeded_from"):
                continue
            out += find_refs(v, f"{where}.{k}" if where else str(k))
    elif isinstance(doc, list):
        for i, v in enumerate(doc):
            out += find_refs(v, f"{where}[{i}]")
    return out


def has_refs(doc: Any) -> bool:
    return bool(find_refs(doc))


def substitute(doc: dict, register: Register | None) -> tuple[dict, list[dict]]:
    """The case as a tool reads it: every ``{register: key}`` replaced by the register value
    (a quantity ``"513 km"``, a pure number or a text). Returns ``(resolved copy, rows)``; a
    row is a ``seeded_from`` row (``tool: spacecdf``) with the register ``version`` of the
    value and the study. ``doc`` is not changed. RegisterError when the case has references and
    there is no register, a key is not in it, or its value is unknown."""
    refs = find_refs(doc)
    if not refs:
        return doc, []
    if register is None:
        raise RegisterError("the case takes values from the register ({register: ...}) and no mission-values file "
                            "was given", "err.register_missing")
    from . import seed as _seed
    out = copy.deepcopy(doc)
    rows: list[dict] = []
    for path, key in refs:
        e = register.get(key)
        try:
            written = e.written()
        except RegisterError as exc:
            raise RegisterError(f"{path}: {exc}", exc.key, where=path, **exc.kw) from None
        _seed.set_path(out, path, written)
        row = {"tool": "spacecdf", "output": f"register: {key}", "value": e.value, "into": path, "version": e.version}
        if e.unit:
            row["unit"] = e.unit
        if register.study.get("name") or register.study.get("id"):
            row["case"] = register.study.get("name") or register.study.get("id")
        rows.append(row)
    return out, rows


def _typed_si(raw: Any, entry: Entry) -> float | None:
    """A typed case value in SI, read with the dimension of the register unit; None when it
    cannot be compared (a text, a list, another reference, an unknown unit)."""
    if isinstance(raw, bool) or raw is None or isinstance(raw, (dict, list)):
        return None
    if not entry.numeric and entry.known:
        return None
    try:
        if entry.unit in PLAIN_UNITS:
            return float(raw) if isinstance(raw, (int, float)) else float(str(raw).strip())
        dim = _u.dimension_of(entry.unit)
        if isinstance(raw, (int, float)):
            return None                                 # a bare number where a quantity is expected
        return _u.parse(str(raw), dim)
    except (ValueError, _u.UnitError):
        return None


def _close(a: float, b: float, rel: float = 1e-6) -> bool:
    return math.isclose(a, b, rel_tol=rel, abs_tol=1e-12)


def check(doc: dict, register: Register | None, used: dict | None = None) -> dict:
    """A case against a register.

    ``references``: the values the case takes from the register (path, key, the value now, its
    version and status; ``problem`` when the key is unknown to the register or has no value).
    ``typed``: the fields known to hold a register parameter (:data:`BINDINGS`) that carry a typed
    value: ``differs`` is true when the typed value is not the register's, false when it is the
    same, None when the two cannot be compared (a reference of another form, a unit the register
    does not use, no register value yet).
    ``stale``: with ``used`` (what the case's last run recorded, :meth:`Register.used`), the
    referenced values that have moved since: ``[{key, was, now, unit}]``.
    """
    from . import seed as _seed
    schema = doc.get("schema") if isinstance(doc, dict) else None
    refs = find_refs(doc)
    by_path = dict(refs)
    out: dict[str, Any] = {"schema": schema, "register": register.summary() if register else None,
                           "references": [], "typed": [], "stale": [], "follows": len(refs)}
    for path, key in refs:
        row: dict[str, Any] = {"path": path, "key": key}
        if register is None:
            row["problem"] = "no_register"
        elif key not in register.entries:
            row["problem"] = "no_key"
        else:
            e = register.entries[key]
            row.update(value=e.value, unit=e.unit, version=e.version, status=e.status, name=e.name)
            if not e.known:
                row["problem"] = "unknown"
        out["references"].append(row)
    for path, key in (BINDINGS.get(schema or "") or {}).items():
        if path in by_path:
            continue                                    # it follows the register already
        try:
            raw = _seed.get_path(doc, path)
        except _seed.SeedError:
            continue                                    # the case does not use this field
        row = {"path": path, "key": key, "typed": raw if not isinstance(raw, (dict, list)) else None,
               "other_reference": next(iter(raw)) if isinstance(raw, dict) and len(raw) == 1 else None,
               "differs": None}
        e = register.entries.get(key) if register else None
        if e is not None:
            row.update(register_value=e.value, unit=e.unit, version=e.version, status=e.status, name=e.name)
            if e.known and e.numeric:
                si = _typed_si(raw, e)
                if si is not None:
                    try:
                        row["differs"] = not _close(si, e.si())
                    except RegisterError:
                        row["differs"] = None
            elif e.known and isinstance(raw, str):
                row["differs"] = raw.strip() != str(e.value)
        out["typed"].append(row)
    if register is not None and isinstance(used, dict):
        for key in sorted({k for _p, k in refs} | set(used)):
            was = used.get(key)
            e = register.entries.get(key)
            if was is None or e is None or key not in {k for _p, k in refs}:
                continue
            a, b = was.get("value"), e.value
            same = (a is None and b is None) or (
                isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool)
                and _close(float(a), float(b), 1e-9)) or (isinstance(a, str) and a == b)
            if not same:
                out["stale"].append({"key": key, "was": a, "now": b, "unit": e.unit, "name": e.name})
    out["differs"] = sum(1 for r in out["typed"] if r["differs"])
    out["problems"] = sum(1 for r in out["references"] if r.get("problem"))
    return out


def use_register(doc: dict, paths: list[str] | None = None) -> tuple[dict, list[str]]:
    """A copy of the case with the typed value of each bound field replaced by its register
    reference. ``paths``: only these fields (default: every bound field the case has that holds
    a typed value). Returns ``(new case, the paths changed)``."""
    from . import seed as _seed
    bound = BINDINGS.get((doc or {}).get("schema") or "") or {}
    out = copy.deepcopy(doc)
    changed: list[str] = []
    for path, key in bound.items():
        if paths is not None and path not in paths:
            continue
        try:
            raw = _seed.get_path(out, path)
        except _seed.SeedError:
            continue
        if isinstance(raw, (dict, list)):
            continue                                    # a reference already, or not a single value
        _seed.set_path(out, path, {FORM: key})
        changed.append(path)
    return out, changed


__all__ = ["BINDINGS", "ENV", "Entry", "FORM", "Register", "RegisterError", "SCHEMA", "check", "default_register",
           "find_refs", "has_refs", "is_ref", "load", "loads", "substitute", "use_register"]
