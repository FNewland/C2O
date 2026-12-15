"""Test-standard data files.

The code holds no test levels (TOOL_MAP T5): every factor, margin, duration,
cycle count and spectrum comes from a YAML file with schema
``c2o.testlevels.standard/1`` whose rows carry the clause they come from and a
status (``V`` read by a C2O volume, ``C`` to confirm, ``project`` a project
choice). Shipped files are in ``c2o_testlevels/data/``; a user may pass the
path of their own file (for example a launch provider's test table).

``Rule`` objects returned here keep the clause and status so every derived
number can say where its margin came from, and so output can flag values that
rest on an unconfirmed row.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

SCHEMA = "c2o.testlevels.standard/1"
DATA = Path(__file__).resolve().parent / "data"
_FILES = {"gevs": "gevs_7000b.yaml", "ecss": "ecss_e_st_10_03c_rev1.yaml",
          "nasa-std-7003": "nasa_std_7003a.yaml", "lsp-317": "lsp_req_317_01b.yaml",
          "spx-rpug": "spx_rpug_v11.yaml"}
_TOP = {"schema", "id", "title", "document", "url", "licence", "checked", "random", "sine",
        "quasi_static", "shock", "thermal", "signature", "note"}
MODELS = ("qualification", "protoflight", "acceptance")


class StandardError(KeyError):
    pass


@dataclass(frozen=True)
class Rule:
    """One row of a standard: a value (or a mapping), its clause and status."""
    value: Any
    clause: str
    status: str
    standard: str

    @property
    def confirmed(self) -> bool:
        return self.status in ("V", "project")

    def cite(self) -> str:
        flag = "" if self.confirmed else " [TO CONFIRM]"
        return f"{self.standard} {self.clause} ({self.status}){flag}"


class Standard:
    def __init__(self, doc: dict, path: Path | None = None):
        if doc.get("schema") != SCHEMA:
            raise StandardError(f"{path}: schema must be {SCHEMA}")
        unknown = set(doc) - _TOP
        if unknown:
            raise StandardError(f"{path}: unknown keys {sorted(unknown)}")
        self.doc = doc
        self.path = path
        self.id = doc["id"]
        self.title = doc.get("title", "")
        self.document = doc.get("document", "")
        self.url = doc.get("url", "")

    def __repr__(self) -> str:
        return f"Standard({self.id!r})"

    def _node(self, *keys: str) -> Any:
        node: Any = self.doc
        for k in keys:
            if not isinstance(node, dict) or k not in node:
                raise StandardError(f"standard {self.id!r} has no {'.'.join(keys)!r}")
            node = node[k]
        return node

    def has(self, *keys: str) -> bool:
        try:
            self._node(*keys)
            return True
        except StandardError:
            return False

    def section(self, *keys: str) -> dict:
        return self._node(*keys)

    def rule(self, *keys: str) -> Rule:
        """A row. A mapping with ``value`` gives that value; other mappings are
        returned whole (minus clause/status) as the value."""
        node = self._node(*keys)
        if not isinstance(node, dict):
            parent = self._node(*keys[:-1]) if len(keys) > 1 else {}
            return Rule(node, parent.get("clause", ""), parent.get("status", "C"), self.id)
        clause, status = node.get("clause", ""), node.get("status", "C")
        if "value" in node:
            return Rule(node["value"], clause, status, self.id)
        return Rule({k: v for k, v in node.items() if k not in ("clause", "status")},
                    clause, status, self.id)

    def model_rule(self, kind: str, model: str) -> Rule:
        if model not in MODELS:
            raise StandardError(f"model must be one of {MODELS}, not {model!r}")
        return self.rule(kind, "models", model)


def load_standard(name_or_path: str | Path | Standard) -> Standard:
    """Load a shipped standard by id (``gevs``, ``ecss``, ``nasa-std-7003``,
    ``lsp-317``, ``spx-rpug``) or a user file by path."""
    if isinstance(name_or_path, Standard):
        return name_or_path
    key = str(name_or_path)
    path = DATA / _FILES[key] if key in _FILES else Path(key)
    if not path.is_file():
        raise StandardError(f"unknown standard {key!r}; shipped: {sorted(_FILES)}")
    return Standard(yaml.safe_load(path.read_text(encoding="utf-8")), path)


def shipped() -> dict[str, Path]:
    return {k: DATA / v for k, v in _FILES.items()}
