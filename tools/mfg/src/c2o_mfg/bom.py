"""Configuration-controlled bill of materials.

Two file kinds:

* ``c2o.mfg.parts/1``: the item master. One entry per part number (PN) with
  revision, kind (make/buy/modify/reuse/material/software), configuration item
  number, supplier, unit mass, unit cost and NRE (distributions, see
  :mod:`c2o_mfg.dist`), procurement lead time, heritage category, TRL, export
  classification field (left for L1), source and basis.
* ``c2o.mfg.bom/1``: the product structure of one model (PFM, EM...) at one
  baseline: ``structure: {parent PN: [{pn, qty, refdes, find, note}]}``, the
  parts files it uses, and imports from other tools (KiCad BOM of a board,
  harness wire list, a parts list written by another C2O tool).

Roll-ups: indented explosion with extended quantities, where-used, mass by two
bookkeeping routes (recursive tree and flat leaf sum), cost point estimate,
configuration item data list (CIDL) rows.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from . import importers
from .dist import Dist
from .io import Ref, SchemaError, check_keys, load
from .quantities import days, mass_kg

PARTS_SCHEMA = "c2o.mfg.parts/1"
BOM_SCHEMA = "c2o.mfg.bom/1"
KINDS = ("assembly", "make", "buy", "modify", "reuse", "material", "software", "allowance")
BASIS = ("config", "estimated", "assumed", "measured", "quoted")
PART_KEYS = {"pn", "rev", "name", "kind", "ci", "supplier", "supplier_pn", "mass", "mass_added",
             "cost", "nre", "lead", "heritage", "trl", "eccn", "export_class", "source", "basis", "uom", "note",
             "serialised", "inspection"}
LINE_KEYS = {"pn", "qty", "refdes", "find", "note"}
HERITAGE = ("A", "B", "C", "D")


def _export_class(d: dict, where: str) -> str:
    """``export_class`` (the key ``launch_if`` uses; Canada's Export Control List has item numbers,
    ECCN is the United States term) with ``eccn`` accepted as an older spelling."""
    a, b = str(d.get("export_class", "") or ""), str(d.get("eccn", "") or "")
    if a and b and a != b:
        raise SchemaError(f"{where}: export_class and eccn disagree ({a!r}, {b!r}); give one")
    return a or b


@dataclass
class Part:
    pn: str
    name: str
    kind: str
    rev: str = "-"
    ci: str = ""
    supplier: str = ""
    supplier_pn: str = ""
    mass_kg: float | None = None          # unit mass (leaf) or estimate (assembly, checked against roll-up)
    mass_added_kg: float = 0.0            # assembly-level hardware not itemised (fasteners, potting)
    mass_source: str = ""
    cost: Dist | None = None              # unit recurring cost, file currency
    nre: Dist | None = None               # once per part number
    lead_d: Dist | None = None            # procurement lead time, calendar days
    heritage: str = ""
    trl: int | None = None
    export_class: str = ""                # export classification (L1); the key eccn is an older spelling
    source: str = ""
    basis: str = "estimated"
    uom: str = "ea"
    serialised: bool = False
    inspection: str = ""                  # incoming inspection note

    @property
    def eccn(self) -> str:                # older name of export_class
        return self.export_class
    note: str = ""

    @property
    def is_ci(self) -> bool:
        return bool(self.ci)

    def to_dict(self) -> dict:
        d = {"pn": self.pn, "rev": self.rev, "name": self.name, "kind": self.kind, "ci": self.ci,
             "supplier": self.supplier, "mass_kg": self.mass_kg, "basis": self.basis,
             "heritage": self.heritage, "trl": self.trl, "uom": self.uom}
        if self.cost:
            d["cost"] = self.cost.describe()
        if self.lead_d:
            d["lead_d"] = self.lead_d.describe("{:.0f}")
        return d


@dataclass
class Line:
    parent: str
    pn: str
    qty: float
    refdes: list[str] = field(default_factory=list)
    find: str = ""
    note: str = ""


@dataclass
class Finding:
    level: str      # error / warning
    code: str
    text: str


@dataclass
class Bom:
    top: str
    model: str
    baseline: str
    currency: str
    parts: dict[str, Part]
    lines: list[Line]
    title: str = ""
    path: Path | None = None
    allocation_kg: float | None = None
    allocation_source: str = ""
    findings: list[Finding] = field(default_factory=list)

    # ------------------------------------------------------------ structure
    def children(self, pn: str) -> list[Line]:
        return [ln for ln in self.lines if ln.parent == pn]

    def is_assembly(self, pn: str) -> bool:
        return any(ln.parent == pn for ln in self.lines)

    def explode(self) -> list[dict]:
        """Indented BOM: one row per occurrence, depth-first, with extended quantity."""
        rows: list[dict] = []

        def walk(pn, level, qty_ext, path, find):
            if pn in path:
                raise SchemaError(f"BOM cycle: {' > '.join(path + [pn])}")
            rows.append({"level": level, "pn": pn, "qty_ext": qty_ext, "path": path + [pn], "find": find})
            for ln in self.children(pn):
                walk(ln.pn, level + 1, qty_ext * ln.qty, path + [pn], ln.find)
        walk(self.top, 0, 1.0, [], "")
        return rows

    def leaves(self) -> dict[str, float]:
        """Total quantity of each leaf part (flattened BOM)."""
        out: dict[str, float] = {}
        for r in self.explode():
            if not self.is_assembly(r["pn"]):
                out[r["pn"]] = out.get(r["pn"], 0.0) + r["qty_ext"]
        return out

    def where_used(self, pn: str) -> list[tuple[str, float]]:
        return [(ln.parent, ln.qty) for ln in self.lines if ln.pn == pn]

    # ------------------------------------------------------------ mass
    def mass_tree(self) -> tuple[float, dict[str, float], list[str]]:
        """Route 1: recursive roll-up. Returns (top mass, mass of one of each node, leaves without mass)."""
        memo: dict[str, float] = {}
        missing: list[str] = []

        def m(pn):
            if pn in memo:
                return memo[pn]
            p = self.parts[pn]
            kids = self.children(pn)
            if kids:
                val = sum(ln.qty * m(ln.pn) for ln in kids) + p.mass_added_kg
            else:
                if p.mass_kg is None:
                    if pn not in missing:
                        missing.append(pn)
                    val = 0.0
                else:
                    val = p.mass_kg
            memo[pn] = val
            return val
        return m(self.top), memo, missing

    def mass_flat(self) -> float:
        """Route 2: sum over the flattened BOM (leaf masses x extended quantities, plus
        assembly-level added mass x the number of each assembly)."""
        tot = 0.0
        for r in self.explode():
            p = self.parts[r["pn"]]
            if self.is_assembly(r["pn"]):
                tot += r["qty_ext"] * p.mass_added_kg
            elif p.mass_kg is not None:
                tot += r["qty_ext"] * p.mass_kg
        return tot

    # ------------------------------------------------------------ cost
    def cost_lines(self) -> list[dict]:
        """One line per part number with a cost: recurring = qty x unit (fully correlated
        within the line), NRE once."""
        out = []
        q = self.leaves()
        # assemblies can carry their own recurring cost (integration labour) and NRE
        nodes = {r["pn"]: 0.0 for r in self.explode()}
        for r in self.explode():
            nodes[r["pn"]] += r["qty_ext"]
        for pn, n in nodes.items():
            p = self.parts[pn]
            if p.cost is not None and (pn in q or self.is_assembly(pn)):
                out.append({"name": f"{pn} {p.name}", "pn": pn, "qty": n, "kind": "recurring",
                            "dist": p.cost.scaled(n), "unit": p.cost})
            if p.nre is not None:
                out.append({"name": f"{pn} {p.name} (NRE)", "pn": pn, "qty": 1, "kind": "nre",
                            "dist": p.nre, "unit": p.nre})
        return out

    def cost_point(self) -> float:
        return sum(c["dist"].est for c in self.cost_lines())

    # ------------------------------------------------------------ configuration items
    def cidl(self) -> list[dict]:
        """Configuration item data list rows (ECSS-M-ST-40C Rev.1 Annex C content: CI
        identifier, PN and issue, indenture), one per CI occurrence."""
        rows = []
        for r in self.explode():
            p = self.parts[r["pn"]]
            if p.is_ci:
                rows.append({"ci": f"{p.ci}-{self.model}", "pn": p.pn, "rev": p.rev, "name": p.name,
                             "level": r["level"], "qty_ext": r["qty_ext"], "kind": p.kind,
                             "parent": r["path"][-2] if len(r["path"]) > 1 else ""})
        return rows

    # ------------------------------------------------------------ checks
    def check(self) -> list[Finding]:
        f = list(self.findings)
        used = {ln.pn for ln in self.lines} | {self.top}
        for ln in self.lines:
            for pn in (ln.parent, ln.pn):
                if pn not in self.parts:
                    f.append(Finding("error", "unknown-pn", f"{pn} is used in the structure but not in any parts file"))
            if ln.qty <= 0:
                f.append(Finding("error", "qty", f"{ln.parent} > {ln.pn}: quantity must be > 0"))
            if ln.refdes and len(ln.refdes) != int(round(ln.qty)):
                f.append(Finding("warning", "refdes", f"{ln.parent} > {ln.pn}: {len(ln.refdes)} reference "
                                 f"designators for quantity {ln.qty:g}"))
        if any(x.code == "unknown-pn" for x in f):
            return f
        try:
            rows = self.explode()
        except SchemaError as e:
            return f + [Finding("error", "cycle", str(e))]
        _, memo, missing = self.mass_tree()
        for pn in missing:
            f.append(Finding("warning", "no-mass", f"{pn} {self.parts[pn].name}: no mass"))
        for r in rows:
            p = self.parts[r["pn"]]
            asm = self.is_assembly(p.pn)
            if p.kind == "assembly" and not asm:
                f.append(Finding("error", "empty-assembly", f"{p.pn} is an assembly with no children"))
            if asm and p.mass_kg is not None:
                diff = memo[p.pn] - p.mass_kg
                if abs(diff) > 1e-9 + 0.005 * p.mass_kg:
                    f.append(Finding("warning", "mass-estimate", f"{p.pn}: roll-up {memo[p.pn]:.4f} kg differs "
                                     f"from its stated mass {p.mass_kg:.4f} kg by {diff:+.4f} kg"))
            if p.kind in ("buy", "modify", "reuse", "material") and p.lead_d is None and not asm:
                f.append(Finding("warning", "no-lead", f"{p.pn} {p.name}: bought item without a lead time"))
        for pn in sorted(set(self.parts) - used):
            f.append(Finding("warning", "unused", f"{pn} is in a parts file but not in this BOM"))
        dup = {}
        for ln in self.lines:
            dup.setdefault((ln.parent, ln.pn, ln.find), 0)
            dup[(ln.parent, ln.pn, ln.find)] += 1
        for (par, pn, _), n in dup.items():
            if n > 1:
                f.append(Finding("warning", "duplicate-line", f"{par} > {pn} appears {n} times"))
        return f


# ------------------------------------------------------------------ parsing
def _mass(raw, where) -> tuple[float | None, str]:
    if raw is None:
        return None, ""
    if isinstance(raw, Ref):
        return float(raw.value), raw.source
    return mass_kg(raw, where), ""


def _lead(raw, where) -> Dist | None:
    if raw is None:
        return None
    return Dist.parse(raw, scale=lambda v: days(v, where), where=where)


def parse_part(d: dict, where: str) -> Part:
    check_keys(d, PART_KEYS, where, ("pn", "name"))
    kind = str(d.get("kind", "buy"))
    if kind not in KINDS:
        raise SchemaError(f"{where}: kind must be one of {KINDS}")
    basis = str(d.get("basis", "estimated"))
    if basis not in BASIS:
        raise SchemaError(f"{where}: basis must be one of {BASIS}")
    her = str(d.get("heritage", "") or "")
    if her and her not in HERITAGE:
        raise SchemaError(f"{where}: heritage category must be one of {HERITAGE}")
    m, src = _mass(d.get("mass"), f"{where}.mass")
    madd, _ = _mass(d.get("mass_added"), f"{where}.mass_added")
    return Part(pn=str(d["pn"]), name=str(d["name"]), kind=kind, rev=str(d.get("rev", "-")),
                ci=str(d.get("ci", "") or ""), supplier=str(d.get("supplier", "") or ""),
                supplier_pn=str(d.get("supplier_pn", "") or ""), mass_kg=m, mass_added_kg=madd or 0.0,
                mass_source=src or str(d.get("source", "") or ""),
                cost=Dist.parse(d["cost"], where=f"{where}.cost") if d.get("cost") is not None else None,
                nre=Dist.parse(d["nre"], where=f"{where}.nre") if d.get("nre") is not None else None,
                lead_d=_lead(d.get("lead"), f"{where}.lead"), heritage=her,
                trl=int(d["trl"]) if d.get("trl") is not None else None, export_class=_export_class(d, where),
                source=str(d.get("source", "") or ""), basis="config" if src and basis == "estimated" else basis,
                uom=str(d.get("uom", "ea")), serialised=bool(d.get("serialised", d.get("ci") not in (None, ""))),
                inspection=str(d.get("inspection", "") or ""), note=str(d.get("note", "") or ""))


def load_parts(path: str | Path, eosat1_root=None) -> tuple[list[Part], str]:
    doc = load(path, PARTS_SCHEMA, {"currency", "parts", "source"}, eosat1_root)
    out = [parse_part(p, f"{Path(path).name}: parts[{i}]") for i, p in enumerate(doc.get("parts") or [])]
    return out, str(doc.get("currency", "") or "")


def _add_parts(store: dict[str, Part], new: list[Part], where: str) -> None:
    for p in new:
        if p.pn in store:
            raise SchemaError(f"{where}: part number {p.pn} defined twice")
        store[p.pn] = p


def load_bom(path: str | Path, eosat1_root=None) -> Bom:
    path = Path(path)
    doc = load(path, BOM_SCHEMA, {"top", "model", "baseline", "currency", "parts", "part_list", "imports",
                                  "structure", "allocation"}, eosat1_root)
    base = path.parent
    currency = str(doc.get("currency", "") or "")
    parts: dict[str, Part] = {}
    for rel in doc.get("parts") or []:
        ps, cur = load_parts(base / rel, eosat1_root)
        if cur and currency and cur != currency:
            raise SchemaError(f"{rel}: currency {cur} differs from the BOM's {currency}")
        _add_parts(parts, ps, str(rel))
    _add_parts(parts, [parse_part(p, f"{path.name}: part_list[{i}]")
                       for i, p in enumerate(doc.get("part_list") or [])], path.name)
    lines: list[Line] = []
    for par, kids in (doc.get("structure") or {}).items():
        for i, k in enumerate(kids or []):
            w = f"{path.name}: structure.{par}[{i}]"
            check_keys(k, LINE_KEYS, w, ("pn",))
            rd = k.get("refdes") or []
            lines.append(Line(str(par), str(k["pn"]), float(k.get("qty", 1)),
                              [str(x) for x in (rd if isinstance(rd, list) else str(rd).split(","))],
                              str(k.get("find", "") or ""), str(k.get("note", "") or "")))
    findings: list[Finding] = []
    for i, imp in enumerate(doc.get("imports") or []):
        new_parts, new_lines, fnd = importers.run_import(imp, base, f"{path.name}: imports[{i}]", eosat1_root)
        _add_parts(parts, new_parts, f"imports[{i}]")
        lines += new_lines
        findings += fnd
    if "top" not in doc:
        raise SchemaError(f"{path}: give top (the PN of the top assembly)")
    alloc = doc.get("allocation") or {}
    check_keys(alloc, {"mass", "source"}, f"{path.name}: allocation")
    a_kg, a_src = _mass(alloc.get("mass"), f"{path.name}: allocation.mass")
    return Bom(top=str(doc["top"]), model=str(doc.get("model", "PFM")), baseline=str(doc.get("baseline", "")),
               currency=currency, parts=parts, lines=lines, title=str(doc.get("title", "")), path=path,
               allocation_kg=a_kg, allocation_source=a_src or str(alloc.get("source", "")), findings=findings)
