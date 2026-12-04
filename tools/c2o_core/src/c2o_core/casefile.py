"""Versioned YAML case files (TOOL_MAP principle 3).

A case file starts with ``schema: c2o.<tool>.<case>/<n>``. Unknown keys are
errors. Values may be quantities with units (``"513 km"``) for keys whose
dimension is declared, and may pull EOSAT-1 values by reference:
``mass: {eosat1: aocs.mass_properties.mass_kg}``.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

import yaml

from . import units as _u


class CaseError(ValueError):
    pass


def load_case(path: str | Path, schema: str, allowed: set[str] | None = None,
              dims: Mapping[str, str] | None = None, eosat1=None) -> dict[str, Any]:
    """Load and check a case file.

    ``schema``: required exact schema string. ``allowed``: top-level keys accepted
    (besides ``schema``); ``None`` accepts any. ``dims``: key -> dimension for
    unit parsing (dotted keys for nested values). ``eosat1``: an
    :class:`~c2o_core.eosat1.Eosat1Config` used to resolve ``{eosat1: ...}``.
    """
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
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

    def resolve(v: Any, key: str) -> Any:
        if isinstance(v, dict) and set(v) == {"eosat1"}:
            if eosat1 is None:
                raise CaseError(f"{path}: {key} references EOSAT-1 but no config was given")
            val = eosat1.resolve(str(v["eosat1"]))
            provenance[key] = str(val.source)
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
    return out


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
