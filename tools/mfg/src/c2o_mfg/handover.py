"""Hand-over data package from manufacture to AIT and to verification close-out.

From one as-built record and its travellers (``c2o.mfg.handover/1``):

* the end item data package (EIDP) index against the 18 items of
  ECSS-Q-ST-20C Rev.2 Annex B (as listed in D4 §15.6.2; data file
  ``data/ecss_q_st_20c_r2_eidp.yaml``). Items 7, 8, 9 and 18 are generated here
  (NCR list, ABCL, RFW status, MIP reports); the others are document references
  supplied in the case and listed as missing when absent;
* evidence records for T1 ``se_trace`` (schema ``c2o.se_trace.evidence/1``):
  inspection evidence such as the measured mass against its requirement, the
  ABCL audit and the traveller close-out, with result pass or fail;
* an integration-status record for T16 ``ait_kit``: per configuration item,
  serial number and whether it is ready to integrate (traveller complete, no
  open NCR), plus the ``configuration`` and ``item`` strings an as-run record
  carries;
* a CycloneDX 1.6 JSON BOM of the as-built configuration (hardware as
  ``device`` components, flight software as ``firmware``), written with the
  standard library and validated in the tests with the Apache-2.0
  ``cyclonedx-python-lib`` when it is installed.
"""
from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from . import TOOL, __version__
from .asbuilt import AsBuilt, load_asbuilt
from .io import Ref, SchemaError, check_keys, load
from .quantities import mass_kg
from .traveller import Traveller, load_traveller

SCHEMA = "c2o.mfg.handover/1"
DATA = Path(__file__).resolve().parent / "data"
EVIDENCE_KEYS = {"id", "requirement", "from", "limit", "document", "produced_by", "checked_by", "date", "test",
                 "note", "traveller"}


def eidp_items() -> dict:
    return yaml.safe_load((DATA / "ecss_q_st_20c_r2_eidp.yaml").read_text(encoding="utf-8"))


@dataclass
class Handover:
    id: str
    asbuilt: AsBuilt
    travellers: list[Traveller]
    eidp: list[dict]
    evidence: list[dict]
    integration: dict
    findings: list[str] = field(default_factory=list)
    title: str = ""

    @property
    def ready(self) -> bool:
        return all(i["ready"] for i in self.integration["items"]) and not self.asbuilt.uncovered

    def evidence_doc(self) -> dict:
        return {"schema": "c2o.se_trace.evidence/1",
                "note": f"written by {TOOL} {__version__} from hand-over {self.id}; configuration "
                        f"{self.asbuilt.tag}",
                "evidence": self.evidence}

    def integration_doc(self) -> dict:
        return {"schema": "c2o.mfg.integration_status/1", **self.integration}


def _limit(spec, where) -> tuple[str, float]:
    check_keys(spec, {"max", "min"}, where)
    if len(spec) != 1:
        raise SchemaError(f"{where}: give one of max, min")
    k, v = next(iter(spec.items()))
    return k, float(v.value) if isinstance(v, Ref) else mass_kg(v, where)


def build(path: str | Path, eosat1_root=None) -> Handover:
    path = Path(path)
    doc = load(path, SCHEMA, {"id", "asbuilt", "travellers", "documents", "evidence", "date", "source"}, eosat1_root)
    base = path.parent
    ab = load_asbuilt(base / doc["asbuilt"], eosat1_root)
    trav = [load_traveller(base / t) for t in doc.get("travellers") or []]
    tmap = {t.id: t for t in trav}
    findings: list[str] = []
    # ---------------------------------------------------------------- integration status
    items = []
    for row in ab.abcl:
        if not row["ci"]:
            continue
        reasons = []
        for tid in [x for x in row["traveller"].split(",") if x]:
            t = tmap.get(tid)
            if t is None:
                reasons.append(f"traveller {tid} not supplied")
            elif not t.complete or t.violations():
                reasons.append(f"traveller {tid} {'incomplete' if not t.complete else 'has violations'}")
        for n in [x for x in row["ncr"].split(",") if x]:
            if ab.ncrs[n].get("status", "open") != "closed":
                reasons.append(f"NCR {n} open")
        p = ab.bom.parts[row["pn"]]
        if p.serialised and not row["serial"]:
            reasons.append("no serial number recorded")
        items.append({"ci": row["ci"], "pn": row["pn"], "rev": row["rev_built"] or row["rev_designed"],
                      "serial": row["serial"], "ready": not reasons, "reasons": reasons})
    integration = {"configuration": ab.tag, "item": f"{ab.bom.parts[ab.bom.top].name} {ab.model} s/n {ab.serial}",
                   "model": ab.model, "serial": ab.serial, "items": items}
    # ---------------------------------------------------------------- evidence for se_trace
    ev = []
    for i, e in enumerate(doc.get("evidence") or []):
        w = f"{path.name}: evidence[{i}]"
        check_keys(e, EVIDENCE_KEYS, w, ("id", "requirement", "from"))
        src = str(e["from"])
        note = ""
        if src == "mass":
            if ab.measured_mass_kg is None:
                raise SchemaError(f"{w}: from: mass needs measured.mass in the as-built record")
            k, lim = _limit(e.get("limit") or {}, f"{w}.limit")
            ok = ab.measured_mass_kg <= lim if k == "max" else ab.measured_mass_kg >= lim
            note = f"measured {ab.measured_mass_kg:.3f} kg vs {k} {lim:.3f} kg"
        elif src == "abcl":
            ok = not ab.uncovered and not ab.open_ncrs
            note = (f"{len(ab.discrepancies)} discrepancies, {len(ab.uncovered)} uncovered; "
                    f"open NCRs: {', '.join(ab.open_ncrs) or 'none'}")
        elif src.startswith("traveller:"):
            tid = src.split(":", 1)[1]
            if tid not in tmap:
                raise SchemaError(f"{w}: traveller {tid} not in travellers")
            t = tmap[tid]
            ok = t.complete and not t.violations()
            c = t.counts()
            note = f"{c['closed']}/{c['steps']} steps closed, {c['MIP']} MIP, {len(t.violations())} violations"
        else:
            raise SchemaError(f"{w}: from must be mass, abcl or traveller:<id>")
        rec = {"id": str(e["id"]), "requirement": str(e["requirement"]), "kind": "inspection",
               "document": str(e.get("document", "") or f"{doc.get('id', path.stem)} ({src})"),
               "tool": f"{TOOL} {__version__}", "configuration_tag": ab.tag, "result": "pass" if ok else "fail",
               "produced_by": str(e.get("produced_by", "") or ""), "checked_by": str(e.get("checked_by", "") or ""),
               "model": ab.model, "date": str(e.get("date", doc.get("date", "")) or ""), "note": note}
        if e.get("test"):
            rec["test"] = str(e["test"])
        ev.append(rec)
    # ---------------------------------------------------------------- EIDP
    docs = doc.get("documents") or {}
    spec = eidp_items()
    keys = {it["key"] for it in spec["items"]}
    unknown = set(docs) - keys
    if unknown:
        raise SchemaError(f"{path.name}: documents: unknown EIDP keys {sorted(unknown)} (known: {sorted(keys)})")
    gen = {"ncr_list": ("mfg.gen.ncr_list", {"n": len(ab.ncrs), "open": len(ab.open_ncrs)}),
           "abcl": ("mfg.gen.abcl", {"rows": len(ab.abcl), "disc": len(ab.discrepancies)}),
           "rfd_rfw_status": ("mfg.gen.rfw", {"n": len(ab.rfws),
                                              "approved": sum(r.get("status") == "approved" for r in ab.rfws.values())}),
           "mip_reports": ("mfg.gen.mip", {"n": sum(t.counts()["MIP"] for t in trav), "t": len(trav)})}
    eidp = []
    for it in spec["items"]:
        k = it["key"]
        if k in gen and not docs.get(k):
            from ._core import i18n
            eidp.append({**it, "status": "generated", "ref": i18n.t(gen[k][0], "en", **gen[k][1]),
                         "gen_key": gen[k][0], "gen_kw": gen[k][1]})
        elif docs.get(k):
            eidp.append({**it, "status": "supplied", "ref": str(docs[k])})
        else:
            eidp.append({**it, "status": "missing", "ref": ""})
    return Handover(str(doc.get("id", path.stem)), ab, trav, eidp, ev, integration, findings,
                    str(doc.get("title", "") or ""))


# ------------------------------------------------------------------ CycloneDX
def cyclonedx(ab: AsBuilt, timestamp: str | None = None) -> dict:
    """CycloneDX 1.6 JSON of the as-built configuration (deterministic serial number)."""
    ns = uuid.uuid5(uuid.NAMESPACE_URL, f"c2o-mfg:{ab.tag}:{ab.model}:{ab.serial}")
    comps, deps = [], {}
    stack: list[tuple[int, str]] = []
    top = None
    for i, row in enumerate(ab.abcl):
        p = ab.bom.parts[row["pn"]]
        ref = f"{row['pn']}#{i}"
        props = [{"name": "cdx:device:quantity", "value": f"{row['qty']:g}"},
                 {"name": "c2o:mfg:kind", "value": p.kind}]
        if row["serial"]:
            props.append({"name": "cdx:device:serialNumber", "value": row["serial"]})
        if row["lot"]:
            props.append({"name": "cdx:device:lotNumber", "value": row["lot"]})
        for key in ("ci", "ncr", "rfw", "traveller"):
            if row[key]:
                props.append({"name": f"c2o:mfg:{key}", "value": row[key]})
        if p.mass_kg is not None:
            props.append({"name": "c2o:mfg:unit_mass_kg", "value": f"{p.mass_kg:.6g}"})
        c = {"type": "firmware" if p.kind == "software" else "device", "bom-ref": ref, "name": p.name,
             "version": row["rev_built"] or p.rev, "description": f"{p.pn}", "properties": props}
        if p.supplier:
            c["supplier"] = {"name": p.supplier}
        if row["software"]:
            c["properties"].append({"name": "c2o:mfg:software", "value": row["software"]})
        while stack and stack[-1][0] >= row["level"]:
            stack.pop()
        if stack:
            deps.setdefault(stack[-1][1], []).append(ref)
        stack.append((row["level"], ref))
        deps.setdefault(ref, [])
        if row["level"] == 0:
            top = c
        else:
            comps.append(c)
    meta = {"tools": {"components": [{"type": "application", "name": "c2o-mfg", "version": __version__}]},
            "component": top,
            "properties": [{"name": "c2o:mfg:configuration_tag", "value": ab.tag},
                           {"name": "c2o:mfg:model", "value": ab.model}]}
    if timestamp:
        meta["timestamp"] = timestamp
    return {"bomFormat": "CycloneDX", "specVersion": "1.6", "serialNumber": f"urn:uuid:{ns}", "version": 1,
            "metadata": meta, "components": comps,
            "dependencies": [{"ref": k, "dependsOn": v} for k, v in deps.items()]}


def cyclonedx_json(ab: AsBuilt, timestamp: str | None = None) -> str:
    return json.dumps(cyclonedx(ab, timestamp), indent=2, ensure_ascii=False)
