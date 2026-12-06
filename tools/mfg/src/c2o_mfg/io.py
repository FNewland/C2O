"""Reading versioned YAML files (TOOL_MAP principle 3).

Every file starts with ``schema: c2o.mfg.<kind>/<n>``; unknown keys are errors.
``{eosat1: <file.yaml:key>}`` references are resolved through the read-only
``c2o_core.eosat1`` loader into :class:`Ref` objects that keep the SI value and
its provenance (file, key path, git blob SHA), so a BOM line can say where its
mass came from.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from . import _core as _c2o_core_path  # noqa: F401,E402  (puts c2o_core on the path)
from c2o_core.casefile import without_meta  # provenance keys context, seeded_from  # noqa: E402


class SchemaError(ValueError):
    pass


@dataclass(frozen=True)
class Ref:
    value: Any
    source: str


def read(path: str | Path) -> dict:
    p = Path(path)
    try:
        doc = without_meta(yaml.safe_load(p.read_text(encoding="utf-8")))
    except FileNotFoundError as e:
        raise SchemaError(f"{p}: file not found") from e
    if not isinstance(doc, dict):
        raise SchemaError(f"{p}: a case file is a mapping")
    return doc


def schema_of(path: str | Path) -> str:
    try:
        return str(read(path).get("schema", ""))
    except SchemaError:
        return ""


def check(doc: dict, schema: str, allowed: set[str], where) -> None:
    if doc.get("schema") != schema:
        raise SchemaError(f"{where}: schema is {doc.get('schema')!r}, expected {schema!r}")
    unknown = set(doc) - allowed - {"schema", "title", "note", "source"}
    if unknown:
        raise SchemaError(f"{where}: unknown keys {sorted(unknown)}")


def check_keys(d: dict, allowed: set[str], where: str, required: tuple[str, ...] = ()) -> None:
    if not isinstance(d, dict):
        raise SchemaError(f"{where}: expected a mapping")
    unknown = set(d) - allowed
    if unknown:
        raise SchemaError(f"{where}: unknown keys {sorted(unknown)}")
    for k in required:
        if d.get(k) in (None, ""):
            raise SchemaError(f"{where}: field {k!r} is required")


def has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(has_ref(v) for v in x)
    return False


_cfg_cache: dict = {}


def eosat1_config(root=None):
    from c2o_core import eosat1
    key = str(root or "")
    if key not in _cfg_cache:
        _cfg_cache[key] = eosat1.load(root) if root else eosat1.load()
    return _cfg_cache[key]


def resolve(x, cfg_getter):
    """Replace every ``{eosat1: ref}`` with a :class:`Ref`."""
    if isinstance(x, dict):
        if set(x) == {"eosat1"}:
            val = cfg_getter().resolve(str(x["eosat1"]))
            return Ref(val.v, str(val.source))
        return {k: resolve(v, cfg_getter) for k, v in x.items()}
    if isinstance(x, list):
        return [resolve(v, cfg_getter) for v in x]
    return x


def load(path: str | Path, schema: str, allowed: set[str], eosat1_root=None) -> dict:
    p = Path(path)
    doc = read(p)
    check(doc, schema, allowed, p)
    if has_ref(doc):
        doc = resolve(doc, lambda: eosat1_config(eosat1_root))
    doc["_path"] = p
    return doc
