"""Dispenser and launch-requirement data files (schema ``c2o.launch_if.dispenser/1``).

The code holds no limits (TOOL_MAP T19): every mass limit, envelope, CG box,
protrusion allowance, inhibit count and timer delay comes from a row of a data
file with the clause it was read from and a status (``V`` read in the document,
``C`` to confirm). Shipped files are in ``c2o_launch_if/data/`` (checksummed by
``data/MANIFEST.yaml``); a user may pass the path of a dispenser ICD of their
own wherever an id is accepted.

A file has ``slots`` (per size: ``mass_max_kg`` or ``mass_per_u_max_kg`` with
``u``, ``envelope_mm``, ``rail_length_mm`` with ``tol_mm``, ``rail_width_mm``,
``space_between_rails_mm``, ``protrusion_max_mm``, ``cg_box_mm``) and ``rules``
(document-wide: inhibit counts, timer delays, outgassing, prohibitions).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from .datafiles import load_shipped, manifest, shipped_names

SCHEMA = "c2o.launch_if.dispenser/1"
_TOP = {"schema", "id", "title", "document", "url", "licence", "checked", "axes", "note",
        "slots", "rules"}
SLOT_KEYS = {"mass_max_kg", "mass_per_u_max_kg", "envelope_mm", "rail_length_mm", "rail_width_mm",
             "space_between_rails_mm", "protrusion_max_mm", "cg_box_mm"}
RULE_KEYS = {"rail_min_width_mm", "rail_end_contact_mm", "deployment_switches_min", "rbf_required",
             "battery_protection_required", "rf_inhibits_min", "timer_counts_as_inhibit",
             "propulsion_inhibits_min", "deploy_delay_min_s", "rf_delay_min_s", "tml_max_pct",
             "cvcm_max_pct", "tipoff_max_deg_s", "ejection_velocity_m_s", "pressure_vessel_allowed",
             "propulsion_allowed", "powered_off_until_deployment", "release_inclination_deg",
             "deployable_inhibits_min", "ground_leg_inhibits_min",
             "battery_to_first_inhibit_wire_max_mm", "ballistic_number_max_kg_m2"}
_ROW_KEYS = {"value", "clause", "status", "tol_mm", "u", "guideline"}


class DispenserError(KeyError):
    pass


@dataclass(frozen=True)
class Rule:
    """One row: a value, the clause it was read from, its status and the document id."""
    value: Any
    clause: str
    status: str
    source: str
    tol: float | None = None
    guideline: bool = False

    @property
    def confirmed(self) -> bool:
        return self.status == "V"

    def cite(self) -> str:
        flag = "" if self.confirmed else " [TO CONFIRM]"
        return f"{self.source} {self.clause} ({self.status}){flag}"


class Dispenser:
    def __init__(self, doc: dict, path: Path | None = None):
        if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
            raise DispenserError(f"{path}: schema must be {SCHEMA}")
        unknown = set(doc) - _TOP
        if unknown:
            raise DispenserError(f"{path}: unknown keys {sorted(unknown)}")
        for sname, slot in (doc.get("slots") or {}).items():
            bad = set(slot) - SLOT_KEYS
            if bad:
                raise DispenserError(f"{path}: slot {sname}: unknown keys {sorted(bad)}")
            for k, row in slot.items():
                self._check_row(path, f"slots.{sname}.{k}", row)
        bad = set(doc.get("rules") or {}) - RULE_KEYS
        if bad:
            raise DispenserError(f"{path}: unknown rules {sorted(bad)}")
        for k, row in (doc.get("rules") or {}).items():
            self._check_row(path, f"rules.{k}", row)
        self.doc, self.path = doc, path
        self.id = str(doc["id"])
        self.title = doc.get("title", "")
        self.document = doc.get("document", "")
        self.url = doc.get("url", "")

    @staticmethod
    def _check_row(path, where, row):
        if not isinstance(row, dict) or "value" not in row or "clause" not in row:
            raise DispenserError(f"{path}: {where} needs value and clause")
        bad = set(row) - _ROW_KEYS
        if bad:
            raise DispenserError(f"{path}: {where}: unknown keys {sorted(bad)}")
        if row.get("status", "C") not in ("V", "C"):
            raise DispenserError(f"{path}: {where}: status must be V or C")

    def __repr__(self) -> str:
        return f"Dispenser({self.id!r})"

    @property
    def slots(self) -> list[str]:
        return list((self.doc.get("slots") or {}).keys())

    def _rule(self, row: dict) -> Rule:
        return Rule(row["value"], row.get("clause", ""), row.get("status", "C"), self.id,
                    row.get("tol_mm"), bool(row.get("guideline", False)))

    def slot(self, size: str, key: str) -> Rule | None:
        slots = self.doc.get("slots") or {}
        if size not in slots:
            raise DispenserError(f"{self.id}: no slot {size!r}; slots: {self.slots}")
        row = slots[size].get(key)
        return None if row is None else self._rule(row)

    def mass_limit(self, size: str) -> Rule:
        """Mass limit of a slot: ``mass_max_kg`` or ``mass_per_u_max_kg`` x ``u``."""
        r = self.slot(size, "mass_max_kg")
        if r is not None:
            return r
        row = (self.doc["slots"][size]).get("mass_per_u_max_kg")
        if row is None:
            raise DispenserError(f"{self.id} {size}: no mass limit")
        u = row.get("u")
        if u is None:
            raise DispenserError(f"{self.id} {size}: mass_per_u_max_kg needs u")
        return Rule(float(row["value"]) * float(u), f"{row['clause']} x {u} U",
                    row.get("status", "C"), self.id)

    def rule(self, key: str) -> Rule | None:
        row = (self.doc.get("rules") or {}).get(key)
        return None if row is None else self._rule(row)


def load_dispenser(name_or_path: str | Path | Dispenser) -> Dispenser:
    """A shipped file by id (``cds-14.1``, ``exopod-nova``, ``jssod``, ``nrcsd``, ``lsp-317``)
    or a user file by path."""
    if isinstance(name_or_path, Dispenser):
        return name_or_path
    key = str(name_or_path)
    if key in manifest() and manifest()[key].get("kind") == "dispenser":
        return Dispenser(load_shipped(key), Path(manifest()[key]["file"]))
    p = Path(key)
    if p.suffix in (".yaml", ".yml") and p.is_file():
        return Dispenser(yaml.safe_load(p.read_text(encoding="utf-8")), p)
    raise DispenserError(f"unknown dispenser {key!r}; shipped: {shipped()}")


def shipped() -> list[str]:
    return shipped_names("dispenser")


def find_rule(key: str, sources: list[Dispenser]) -> Rule | None:
    """The first document in ``sources`` that has rule ``key``."""
    for d in sources:
        r = d.rule(key)
        if r is not None:
            return r
    return None
