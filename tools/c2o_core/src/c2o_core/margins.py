"""Margin helpers.

* Structural margin of safety (NASA-STD-5001 and ECSS-E-ST-32-10C usage):
  ``MoS = allowable / (FoS * applied) - 1``; a positive MoS passes.
* Budget margin as a percentage of demand: ``(capability - demand) / demand``.
* Budget margin against an allocation with maturity contingency (the T1
  form): ``M = (A - CBE (1 + c)) / A``.
* :class:`MarginPolicy`: phase- and maturity-dependent contingencies and a
  system margin, loaded from YAML. No policy numbers are built into the code;
  the policy file states its own source per row.

Policy YAML::

    schema: c2o.margin_policy/1
    name: example
    source: "<citation of the policy document>"
    budgets:
      mass:
        system_margin: {A: 0.20, B: 0.20, C: 0.10, D: 0.05}   # by phase
        contingency:                                         # by maturity class
          off_the_shelf: 0.05
          modified: 0.10
          new_design: 0.20
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


def mos(allowable: float, applied: float, fos: float = 1.0) -> float:
    """Margin of safety ``allowable / (fos * applied) - 1``."""
    if applied == 0:
        return float("inf")
    if fos <= 0:
        raise ValueError("factor of safety must be positive")
    return allowable / (fos * abs(applied)) - 1.0


def margin_pct(capability: float, demand: float) -> float:
    """Margin as a percentage of demand: 100 (capability - demand) / demand."""
    if demand == 0:
        return float("inf")
    return 100.0 * (capability - demand) / abs(demand)


def margin_vs_allocation(allocation: float, cbe: float, contingency: float = 0.0) -> float:
    """``(A - CBE (1 + c)) / A`` as a fraction."""
    if allocation == 0:
        raise ValueError("allocation must be non-zero")
    return (allocation - cbe * (1.0 + contingency)) / allocation


def ratio(capability: float, demand: float) -> float:
    """Closure ratio capability / demand (e.g. 1.57x)."""
    return capability / demand if demand else float("inf")


@dataclass(frozen=True)
class MarginCheck:
    budget: str
    phase: str
    maturity: str
    allocation: float
    cbe: float
    contingency: float
    margin: float            # fraction of allocation left after contingency
    required: float          # system margin required for the phase
    passed: bool

    def as_row(self) -> dict[str, Any]:
        return self.__dict__.copy()


class MarginPolicy:
    SCHEMA = "c2o.margin_policy/1"

    def __init__(self, doc: dict):
        if doc.get("schema") != self.SCHEMA:
            raise ValueError(f"margin policy must start with schema: {self.SCHEMA}")
        unknown = set(doc) - {"schema", "name", "source", "budgets", "note"}
        if unknown:
            raise ValueError(f"unknown keys in margin policy: {sorted(unknown)}")
        self.name = doc.get("name", "")
        self.source = doc.get("source", "")
        self.budgets: dict = doc.get("budgets") or {}

    @classmethod
    def from_yaml(cls, path: str | Path) -> "MarginPolicy":
        return cls(yaml.safe_load(Path(path).read_text(encoding="utf-8")))

    def contingency(self, budget: str, maturity: str) -> float:
        try:
            return float(self.budgets[budget]["contingency"][maturity])
        except KeyError:
            raise KeyError(f"policy {self.name!r}: no contingency for {budget}/{maturity}") from None

    def system_margin(self, budget: str, phase: str) -> float:
        try:
            return float(self.budgets[budget]["system_margin"][phase])
        except KeyError:
            raise KeyError(f"policy {self.name!r}: no system margin for {budget}/{phase}") from None

    def check(self, budget: str, phase: str, maturity: str, allocation: float,
              cbe: float) -> MarginCheck:
        c = self.contingency(budget, maturity)
        req = self.system_margin(budget, phase)
        m = margin_vs_allocation(allocation, cbe, c)
        return MarginCheck(budget, phase, maturity, allocation, cbe, c, m, req, m >= req)
