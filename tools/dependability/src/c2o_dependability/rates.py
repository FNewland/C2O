"""Failure-rate tables in the SpaceCDF format (``design/configs/reliability_rates.yaml``).

The tool shares the table schema with SpaceCDF so that a team's planning rates feed the
Phase A block diagram and the Phase B analysis the same way (TOOL_MAP T13: "SpaceCDF's
FMECA closure (MIT) shares the worksheet schema")::

    dormant_ratio: 0.1
    default_fit: 1000
    types:
      obc:     {fit: 1500}
      antenna: {fit: 100, one_shot: 0.98}

The table is read as data. Every rate a result uses carries the table path and type as its
source, so a reader can see which numbers are C2O planning values rather than supplier data.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml


class RateError(ValueError):
    pass


@dataclass
class RateTable:
    path: str = ""
    types: dict[str, dict] = field(default_factory=dict)
    dormant_ratio: float | None = None
    default_fit: float | None = None
    verified: bool | None = None
    title: str = ""

    @classmethod
    def load(cls, path: str | Path) -> "RateTable":
        p = Path(path)
        doc = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        if "types" not in doc or not isinstance(doc["types"], dict):
            raise RateError(f"{p}: a rate table needs a 'types' mapping")
        verified = None
        title = ""
        for s in (doc.get("sources") or {}).values():
            if isinstance(s, dict):
                verified = s.get("verified", verified)
                title = s.get("title", title)
        return cls(path=str(p), types=doc["types"],
                   dormant_ratio=float(doc["dormant_ratio"]) if "dormant_ratio" in doc else None,
                   default_fit=float(doc["default_fit"]) if "default_fit" in doc else None,
                   verified=verified, title=title)

    def fit(self, unit: str | None) -> float:
        if unit and unit in self.types:
            return float(self.types[unit]["fit"])
        if unit and unit not in self.types and self.default_fit is None:
            raise RateError(f"unit type {unit!r} not in {self.path} and no default_fit")
        if self.default_fit is None:
            raise RateError(f"{self.path}: no default_fit")
        return self.default_fit

    def one_shot(self, unit: str | None) -> float:
        if unit and unit in self.types:
            return float(self.types[unit].get("one_shot", 1.0))
        return 1.0

    def source(self, unit: str | None) -> str:
        name = Path(self.path).name
        if unit and unit in self.types:
            return f"{name}: types.{unit}"
        return f"{name}: default_fit"
