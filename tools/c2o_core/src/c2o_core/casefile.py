"""Versioned YAML case files (TOOL_MAP principle 3).

A case file starts with ``schema: c2o.<tool>.<case>/<n>``. Unknown keys are
errors, except the two provenance keys ``context`` and ``seeded_from``
(TOOLS_WEB section 11, the mission-package contract): a case downloaded from
the tools host or a worked example carries them, and every loader here drops
them before checking keys, so the case runs on the command line as it is.
Values may be quantities with units (``"513 km"``) for keys whose dimension is
declared, and may pull values by reference:

* ``{eosat1: aocs.mass_properties.mass_kg}`` from the simulator-layout
  configuration (``sim/configs/eosat1`` or ``$C2O_EOSAT1``);
* ``{config: aocs.mass_properties.mass_kg}``, the general spelling of the same
  form for any mission's configuration directory (``$C2O_CONFIG``);
* ``{part: "eps#power.outputs[0].current_limit"}``, ``{profile:
  "electrical.rails.VBAT.max"}`` and ``{mission: "orbit.altitude_km"}`` from a
  GenCube mission file through :mod:`c2o_core.parts` (optional: a case that uses
  them needs GenCube installed and a mission, given as ``mission=`` or by
  ``$C2O_MISSION``; the error says so when either is absent).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

import yaml

from . import units as _u


class CaseError(ValueError):
    pass


#: provenance keys a case may carry (written by c2o_core.seed and the tools host); not tool inputs
META_KEYS = ("context", "seeded_from")

#: reference forms a case value may be written in: {<form>: "<reference>"}
CONFIG_FORMS = ("eosat1", "config")
PART_FORMS = ("part", "profile", "mission")
REF_FORMS = CONFIG_FORMS + PART_FORMS


def ref_form(raw: Any) -> str | None:
    """The reference form of a case entry as written, or ``None``. ``{eosat1: ...}`` is a
    reference whatever it holds (as before); the other forms hold a string, so a case block
    that happens to have one key named ``mission`` or ``part`` is left alone."""
    if not isinstance(raw, dict) or len(raw) != 1:
        return None
    form, target = next(iter(raw.items()))
    if form == "eosat1":
        return form
    if form in REF_FORMS and isinstance(target, str):
        return form
    return None


def without_meta(doc: Any) -> Any:
    """``doc`` without the provenance keys :data:`META_KEYS` (a mapping; anything else as is)."""
    if isinstance(doc, dict) and any(k in doc for k in META_KEYS):
        return {k: v for k, v in doc.items() if k not in META_KEYS}
    return doc


def load_case(path: str | Path, schema: str, allowed: set[str] | None = None,
              dims: Mapping[str, str] | None = None, eosat1=None, mission=None) -> dict[str, Any]:
    """Load and check a case file.

    ``schema``: required exact schema string. ``allowed``: top-level keys accepted
    (besides ``schema``); ``None`` accepts any. ``dims``: key -> dimension for
    unit parsing (dotted keys for nested values). ``eosat1``: an
    :class:`~c2o_core.eosat1.Eosat1Config` used to resolve ``{eosat1: ...}`` and
    ``{config: ...}``. ``mission``: a :class:`~c2o_core.parts.MissionView` used to
    resolve ``{part: ...}``, ``{profile: ...}`` and ``{mission: ...}`` (default: the
    file named by ``$C2O_MISSION``).
    The result carries ``_provenance`` (key -> provenance text); use
    :func:`read_case` to also keep the raw document and the resolved
    :class:`~c2o_core.eosat1.Value` objects.
    """
    return _load(path, schema, allowed, dims, eosat1, mission)[0]


def _load(path, schema, allowed, dims, eosat1, mission=None):
    doc = without_meta(yaml.safe_load(Path(path).read_text(encoding="utf-8")))
    if not isinstance(doc, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    if doc.get("schema") != schema:
        raise CaseError(f"{path}: schema is {doc.get('schema')!r}, expected {schema!r}")
    if allowed is not None:
        unknown = set(doc) - set(allowed) - {"schema"}
        if unknown:
            raise CaseError(f"{path}: unknown keys {sorted(unknown)}")
    dims = dict(dims or {})
    provenance: dict[str, str] = {}
    refs: dict[str, Any] = {}

    def resolve(v: Any, key: str) -> Any:
        form = ref_form(v)
        if form in CONFIG_FORMS:
            if eosat1 is None:
                what = "EOSAT-1" if form == "eosat1" else "the mission configuration"
                raise CaseError(f"{path}: {key} references {what} but no config was given")
            val = eosat1.resolve(str(v[form]))
            provenance[key] = str(val.source)
            refs[key] = val
            return val.v
        if form in PART_FORMS:
            from . import parts as _parts
            try:
                val = _parts.resolve(v, mission)
            except _parts.PartsUnavailable as exc:
                raise CaseError(f"{path}: {key} is a {{{form}: ...}} reference. {exc}") from None
            except _parts.PartsError as exc:
                raise CaseError(f"{path}: {key}: {exc}") from None
            provenance[key] = f"{val.source} {val.tag}"
            refs[key] = val
            return val.v
        if isinstance(v, dict):
            return {k: resolve(x, f"{key}.{k}" if key else k) for k, x in v.items()}
        if isinstance(v, list):
            return [resolve(x, f"{key}[{i}]") for i, x in enumerate(v)]
        if key in dims:
            return _u.parse(v, dims[key])
        return v

    out = {k: resolve(v, k) for k, v in doc.items()}
    out["_provenance"] = provenance
    return out, doc, refs


# ---------------------------------------------------------------------------
# quantity reader (added 2026-12-04)
# ---------------------------------------------------------------------------
def is_ref(raw: Any) -> bool:
    """True for a reference as written in a case file: ``{eosat1: ...}``, ``{config: ...}``,
    ``{part: ...}``, ``{profile: ...}`` or ``{mission: ...}``."""
    return ref_form(raw) is not None


def has_ref(raw: Any) -> bool:
    """True if ``raw`` contains a reference (:func:`is_ref`) anywhere."""
    if is_ref(raw):
        return True
    if isinstance(raw, dict):
        return any(has_ref(v) for v in raw.values())
    if isinstance(raw, list):
        return any(has_ref(v) for v in raw)
    return False


def quantity(value: Any, raw: Any, dim: str, key: str = "", sum_lists: bool = True,
             bare: str = "refuse") -> float:
    """One SI float from a case-file entry.

    ``value`` is the entry after :func:`load_case` (references resolved) and
    ``raw`` the same entry as written. A resolved ``{eosat1: ...}`` value is
    already SI and is returned as is (a list from a reference is refused: pick
    an element with ``[i]``); a string with units is parsed for dimension
    ``dim``; a list is summed element by element when ``sum_lists`` (a mass
    list, a power list). A bare number is refused unless ``dim`` is
    dimensionless or ``bare="si"`` (take it as SI). Errors are
    :class:`CaseError` naming ``key``.
    """
    if isinstance(raw, list) and isinstance(value, list):
        if not sum_lists:
            raise CaseError(f"{key}: a single value is needed, not a list")
        return sum(quantity(v, r, dim, f"{key}[{i}]", True, bare)
                   for i, (v, r) in enumerate(zip(value, raw)))
    if is_ref(raw):
        if isinstance(value, (list, tuple, dict)):
            raise CaseError(f"{key}: the reference gives a {type(value).__name__}; "
                            "pick an element with [i]")
        try:
            return float(value)
        except (TypeError, ValueError):
            raise CaseError(f"{key}: the reference gives {value!r}, not a number") from None
    if isinstance(raw, bool):
        raise CaseError(f"{key}: a boolean is not a quantity")
    if isinstance(raw, (int, float)):
        if _u.canonical_dim(dim) == "dimensionless" or bare == "si":
            return float(raw)
        raise CaseError(f"{key}: give a unit ({dim}), for example \"{raw} "
                        f"{_example_unit(dim)}\"")
    if isinstance(value, float) and not isinstance(raw, str):
        return value                       # parsed by load_case(dims=...)
    try:
        return _u.parse(raw if raw is not None else value, dim)
    except _u.UnitError as exc:
        raise CaseError(f"{key}: {exc}") from None


def _example_unit(dim: str) -> str:
    try:
        return _u.si_unit(dim) or "1"
    except _u.UnitError:
        return "<unit>"


_TOK = re.compile(r"([^.\[\]]+)|\[(\d+)\]")


def _walk(obj: Any, path: str) -> Any:
    cur = obj
    for m in _TOK.finditer(path):
        name, idx = m.group(1), m.group(2)
        if idx is not None:
            cur = cur[int(idx)] if isinstance(cur, list) and int(idx) < len(cur) else _MISSING
        else:
            cur = cur.get(name, _MISSING) if isinstance(cur, dict) else _MISSING
        if cur is _MISSING:
            return _MISSING
    return cur


_MISSING = object()


@dataclass
class Case:
    """A loaded case: resolved values, the document as written, and the references.

    ``values`` is exactly what :func:`load_case` returns (including
    ``_provenance``); ``raw`` the YAML as written; ``refs`` maps each key path
    that held an ``{eosat1: ...}`` reference to its
    :class:`~c2o_core.eosat1.Value` (SI value, raw value and unit, provenance).
    """
    path: Path
    values: dict
    raw: dict
    refs: dict = field(default_factory=dict)

    @property
    def provenance(self) -> dict[str, str]:
        return self.values.get("_provenance", {})

    def __getitem__(self, key: str) -> Any:
        return self.values[key]

    def __contains__(self, key: str) -> bool:
        return key in self.values

    def get(self, key: str, default=None):
        return self.values.get(key, default)

    def is_ref(self, path: str) -> bool:
        return path in self.refs

    def q(self, path: str, dim: str, default: Any = _MISSING, **kw) -> float:
        """SI float at the dotted ``path`` (``"article.mass"``, ``"items[2]"``)."""
        v, r = _walk(self.values, path), _walk(self.raw, path)
        if v is _MISSING:
            if default is not _MISSING:
                return default
            raise CaseError(f"{self.path}: missing {path}")
        return quantity(v, r, dim, path, **kw)

    def reader(self, path: str = "") -> "QuantityReader":
        v = self.values if not path else _walk(self.values, path)
        r = self.raw if not path else _walk(self.raw, path)
        return QuantityReader(v if v is not _MISSING else {}, r if r is not _MISSING else {},
                              path or str(self.path.name))


class QuantityReader:
    """Reads quantities from a resolved mapping and its raw twin (sub-blocks, lists)."""

    def __init__(self, resolved: Any, raw: Any, where: str = "case"):
        self.d = resolved if isinstance(resolved, dict) else {}
        self.r = raw if isinstance(raw, dict) else {}
        self.where = where

    def has(self, key: str) -> bool:
        return key in self.d

    def __call__(self, key: str, dim: str, default: Any = _MISSING, **kw) -> float:
        if key not in self.d:
            if default is not _MISSING:
                return default
            raise CaseError(f"{self.where}: missing {key}")
        return quantity(self.d[key], self.r.get(key), dim, f"{self.where}.{key}", **kw)

    def get(self, key: str, default=None):
        return self.d.get(key, default)

    def sub(self, key: str) -> "QuantityReader":
        return QuantityReader(self.d.get(key) or {}, self.r.get(key) or {}, f"{self.where}.{key}")

    def items(self, key: str) -> list["QuantityReader"]:
        vals, raws = self.d.get(key) or [], self.r.get(key) or []
        return [QuantityReader(v, raws[i] if i < len(raws) else {}, f"{self.where}.{key}[{i}]")
                for i, v in enumerate(vals)]

    def unknown(self, allowed: set[str]) -> list[str]:
        return sorted(set(self.d) - set(allowed) - {"_provenance"})


def read_case(path: str | Path, schema: str, allowed: set[str] | None = None,
              dims: Mapping[str, str] | None = None, eosat1=None, mission=None) -> Case:
    """As :func:`load_case`, returning a :class:`Case` that keeps the raw document
    and the resolved reference :class:`~c2o_core.eosat1.Value` objects."""
    values, raw, refs = _load(path, schema, allowed, dims, eosat1, mission)
    return Case(Path(path), values, raw, refs)


def dump_result(obj: Any, fmt: str = "yaml") -> str:
    if fmt == "json":
        return json.dumps(obj, indent=2, default=str)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(obj, default=str)), sort_keys=False)
    if fmt == "md":
        if isinstance(obj, Mapping):
            lines = ["| Key | Value |", "|---|---|"]
            lines += [f"| {k} | {v} |" for k, v in obj.items()]
            return "\n".join(lines) + "\n"
        return str(obj)
    raise ValueError(f"unknown format {fmt!r}")
