"""As-built against as-designed configuration (ECSS-M-ST-40C Rev.1 Annex D).

The as-designed configuration is a ``c2o.mfg.bom/1`` at a baseline (normally the
CDR design baseline). The as-built record (``c2o.mfg.asbuilt/1``) lists what was
installed in one model: part number and revision, serial or lot number, the
traveller that built it, measured mass, and the NCR and RFW (request for waiver)
references that cover any departure.

The as-built configuration list (ABCL) produced here follows the Annex D DRD
content read on 2026-12-04: the CI breakdown from the CIDL, indentured by part
number, with serial, lot or batch number and the applicable NCR/RFW references,
and the list of every discrepancy between as-designed and as-built documented
by an NCR or a waiver. A discrepancy that no NCR or approved RFW covers is an
error (exit status 1): it is the configuration audit finding the physical
configuration audit (PCA) exists to catch (D2 Ch. 6).

Discrepancy kinds: ``missing`` (a serialised item with fewer serial numbers than
its extended quantity), ``extra`` (installed, not designed), ``revision``
(installed revision differs), ``quantity`` (lot-tracked quantity differs),
``substitute`` (a different PN installed in place of a designed one, declared
with ``replaces:``).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .bom import Bom, load_bom
from .io import Ref, SchemaError, check_keys, load
from .quantities import mass_kg

SCHEMA = "c2o.mfg.asbuilt/1"
ITEM_KEYS = {"pn", "rev", "serial", "lot", "qty", "traveller", "ncr", "rfw", "mass", "replaces", "date", "note",
             "software", "checksum"}
NCR_KEYS = {"id", "status", "class", "disposition", "title", "items", "rfw"}
RFW_KEYS = {"id", "status", "title", "items", "requirement"}


@dataclass
class Discrepancy:
    kind: str
    pn: str
    text: str
    refs: list[str] = field(default_factory=list)
    covered: bool = False


@dataclass
class AsBuilt:
    bom: Bom
    tag: str
    model: str
    serial: str
    items: list[dict]
    ncrs: dict[str, dict]
    rfws: dict[str, dict]
    measured_mass_kg: float | None
    mass_tol_pct: float
    discrepancies: list[Discrepancy]
    abcl: list[dict]
    path: Path | None = None

    @property
    def uncovered(self) -> list[Discrepancy]:
        return [d for d in self.discrepancies if not d.covered]

    @property
    def open_ncrs(self) -> list[str]:
        return sorted(k for k, v in self.ncrs.items() if v.get("status", "open") != "closed")

    def predicted_mass_kg(self) -> float:
        return self.bom.mass_tree()[0]

    def as_built_mass_kg(self) -> float:
        """Predicted mass with each measured item mass in place of its designed unit mass."""
        meas: dict[str, list[float]] = {}
        for it in self.items:
            if it.get("_mass") is not None:
                meas.setdefault(it["pn"], []).append(it["_mass"])
        tot = 0.0
        designed_pns = set()
        for r in self.bom.explode():
            p = self.bom.parts[r["pn"]]
            if self.bom.is_assembly(p.pn):
                tot += r["qty_ext"] * p.mass_added_kg
                continue
            designed_pns.add(p.pn)
            n = r["qty_ext"]
            vals = meas.get(p.pn, [])
            take = vals[: int(round(n))] if len(vals) >= n else vals
            tot += sum(take) + (n - len(take)) * (p.mass_kg or 0.0)
            meas[p.pn] = vals[len(take):]
        return tot

    def to_dict(self) -> dict:
        return {"configuration_tag": self.tag, "model": self.model, "serial": self.serial,
                "predicted_mass_kg": self.predicted_mass_kg(), "as_built_mass_kg": self.as_built_mass_kg(),
                "measured_mass_kg": self.measured_mass_kg, "open_ncrs": self.open_ncrs,
                "discrepancies": [d.__dict__ for d in self.discrepancies], "abcl": self.abcl}


def _refs(x) -> list[str]:
    if not x:
        return []
    return [str(v) for v in (x if isinstance(x, list) else [x])]


def load_asbuilt(path: str | Path, eosat1_root=None) -> AsBuilt:
    path = Path(path)
    doc = load(path, SCHEMA, {"bom", "configuration_tag", "model", "serial", "items", "ncrs", "rfws", "measured",
                              "checks", "date", "source"}, eosat1_root)
    if "bom" not in doc:
        raise SchemaError(f"{path}: give bom (the as-designed BOM file)")
    bom = load_bom(path.parent / doc["bom"], eosat1_root)
    model = str(doc.get("model", bom.model))
    if model != bom.model:
        raise SchemaError(f"{path}: model {model} but the BOM describes {bom.model}")
    ncrs, rfws = {}, {}
    for i, n in enumerate(doc.get("ncrs") or []):
        check_keys(n, NCR_KEYS, f"{path.name}: ncrs[{i}]", ("id",))
        ncrs[str(n["id"])] = n
    for i, r in enumerate(doc.get("rfws") or []):
        check_keys(r, RFW_KEYS, f"{path.name}: rfws[{i}]", ("id",))
        rfws[str(r["id"])] = r
    items = []
    for i, it in enumerate(doc.get("items") or []):
        w = f"{path.name}: items[{i}]"
        check_keys(it, ITEM_KEYS, w, ("pn",))
        it = dict(it)
        m = it.get("mass")
        it["_mass"] = float(m.value) if isinstance(m, Ref) else (mass_kg(m, f"{w}.mass") if m is not None else None)
        for r in _refs(it.get("ncr")):
            if r not in ncrs:
                raise SchemaError(f"{w}: NCR {r} is not in ncrs")
        for r in _refs(it.get("rfw")):
            if r not in rfws:
                raise SchemaError(f"{w}: RFW {r} is not in rfws")
        items.append(it)
    meas = doc.get("measured") or {}
    check_keys(meas, {"mass", "method", "date"}, f"{path.name}: measured")
    mm = meas.get("mass")
    m_kg = float(mm.value) if isinstance(mm, Ref) else (mass_kg(mm, f"{path.name}: measured.mass") if mm else None)
    chk = doc.get("checks") or {}
    check_keys(chk, {"mass_tol_pct"}, f"{path.name}: checks")
    disc, abcl = compare(bom, items, ncrs, rfws)
    return AsBuilt(bom, str(doc.get("configuration_tag", "")), model, str(doc.get("serial", "")), items, ncrs, rfws,
                   m_kg, float(chk.get("mass_tol_pct", 2.0)), disc, abcl, path)


def _covered(refs_ncr, refs_rfw, ncrs, rfws) -> bool:
    if any(rfws[r].get("status") == "approved" for r in refs_rfw):
        return True
    return any(n in ncrs for n in refs_ncr)


def compare(bom: Bom, items: list[dict], ncrs: dict, rfws: dict) -> tuple[list[Discrepancy], list[dict]]:
    designed: dict[str, float] = {}
    for r in bom.explode():
        designed[r["pn"]] = designed.get(r["pn"], 0.0) + r["qty_ext"]
    by_pn: dict[str, list[dict]] = {}
    for it in items:
        by_pn.setdefault(str(it["pn"]), []).append(it)
    replaced = {str(it["replaces"]): it for it in items if it.get("replaces")}
    disc: list[Discrepancy] = []

    def add(kind, pn, text, its):
        rn = [x for it in its for x in _refs(it.get("ncr"))]
        rr = [x for it in its for x in _refs(it.get("rfw"))]
        disc.append(Discrepancy(kind, pn, text, sorted(set(rn + rr)), _covered(rn, rr, ncrs, rfws)))

    for pn, its in by_pn.items():
        if pn not in designed:
            subs = [it for it in its if it.get("replaces")]
            for it in subs:
                add("substitute", pn, f"{pn} installed in place of {it['replaces']}", [it])
            extra = [it for it in its if not it.get("replaces")]
            if extra:
                add("extra", pn, f"{pn} installed but not in the {bom.baseline or 'design'} BOM", extra)
            continue
        if pn not in bom.parts:
            continue
        p = bom.parts[pn]
        for it in its:
            rev = str(it.get("rev", p.rev))
            if rev != p.rev:
                add("revision", pn, f"{pn} serial {it.get('serial', '-')}: revision {rev} installed, {p.rev} designed",
                    [it])
    for pn, n in designed.items():
        p = bom.parts[pn]
        if bom.is_assembly(pn) and not p.serialised:
            continue
        its = by_pn.get(pn, [])
        if p.serialised:
            got = sum(1 for it in its if it.get("serial"))
            if pn in replaced:
                got += 1
            if got < round(n):
                add("missing", pn, f"{pn} {p.name}: {got} serial numbers recorded for {n:g} designed", its)
        elif (its and any("qty" in it for it in its)) or pn in replaced:
            q = sum(float(it.get("qty", 0)) for it in its)
            q += sum(float(it.get("qty", 1)) for it in items if str(it.get("replaces", "")) == pn)
            if abs(q - n) > 1e-9 * max(1.0, n):
                add("quantity", pn, f"{pn} {p.name}: {q:g} {p.uom} installed for {n:g} designed", its)
    # ABCL rows: as-designed indenture with as-built identity
    abcl = []
    used: dict[str, int] = {}
    for r in bom.explode():
        p = bom.parts[r["pn"]]
        its = by_pn.get(p.pn, []) or ([replaced[p.pn]] if p.pn in replaced else [])
        k = used.get(p.pn, 0)
        take = its[k:k + max(1, int(round(r["qty_ext"])))] if p.serialised else its
        used[p.pn] = k + len(take) if p.serialised else 0
        abcl.append({"level": r["level"], "ci": f"{p.ci}-{bom.model}" if p.ci else "", "pn": p.pn,
                     "rev_designed": p.rev,
                     "rev_built": ",".join(sorted({str(it.get("rev", p.rev)) for it in take})) or "",
                     "installed_pn": ",".join(sorted({str(it["pn"]) for it in take})) or "",
                     "name": p.name, "qty": r["qty_ext"],
                     "serial": ",".join(str(it["serial"]) for it in take if it.get("serial")),
                     "lot": ",".join(sorted({str(it["lot"]) for it in take if it.get("lot")})),
                     "ncr": ",".join(sorted({x for it in take for x in _refs(it.get("ncr"))})),
                     "rfw": ",".join(sorted({x for it in take for x in _refs(it.get("rfw"))})),
                     "traveller": ",".join(sorted({str(it["traveller"]) for it in take if it.get("traveller")})),
                     "software": ",".join(f"{it['software']} {it.get('checksum', '')}".strip()
                                          for it in take if it.get("software"))})
    return disc, abcl
