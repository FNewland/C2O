"""Exports of the verification matrix and the test plan, and the files the detailed-design tools
read next (winter 2027; docs/plan_2027-01/SPACECDF_VERIFICATION.md §5).

* :func:`matrix_csv`, :func:`matrix_pdf` — the verification matrix as a table.
* :func:`se_trace_files` — ``c2o.se_trace.requirements/1`` and ``c2o.se_trace.vcd/1`` (tools/se_trace,
  D2 Appendix B): one requirement record per SpaceCDF requirement, one VCD line per requirement
  with every counted method and the latest closing stage.
* :func:`ait_kit_skeletons` — one ``c2o.ait_kit.procedure/1`` header per test campaign (tools/ait_kit,
  V1 Appendix C.2). The ``card`` is left for the team: ait_kit builds the step table from an
  operations card, which the design weeks do not write.
* :func:`mfg_schedule` — the campaigns as a ``c2o.mfg.schedule/1`` activity network (tools/mfg),
  durations the team gave or, marked as an assumption, V1 Table 4.3's typical duration.

Nothing here imports the tools; tests/test_verification_handoff.py loads the output with them.
"""
from __future__ import annotations

import csv
import io
import re
from typing import Any

import yaml

from .verification_entries import (GAP_SEVERITY, GAP_TEXT, LEVEL_LABEL, METHOD_LABEL, STAGE_LABEL, STAGE_RANK,
                           STAGE_REVIEW, STATUS_LABEL, TEST_KIND_LABEL, entry_level, label)

MATRIX_COLUMNS = {
    "en": ["Code", "Level", "Requirement", "Owner role", "Must-have", "Method", "Kind of test", "Verification level",
           "Stage", "What will be done", "Success criterion", "Responsible role", "Model or item", "Facilities or tools",
           "Status", "Evidence", "Campaign", "Gaps"],
    "fr": ["Code", "Niveau", "Exigence", "Rôle propriétaire", "Essentielle", "Méthode", "Type d’essai", "Niveau de vérification",
           "Étape", "Ce qui sera fait", "Critère de réussite", "Rôle responsable", "Modèle ou article", "Installations ou outils",
           "État", "Preuve", "Campagne", "Lacunes"],
}


def _yes(b: bool, lang: str) -> str:
    return ("oui" if b else "non") if lang == "fr" else ("yes" if b else "no")


def matrix_table(rows: list[dict], campaigns: dict[str, str], role_label, lang: str = "en") -> list[list[str]]:
    out = []
    for r in rows:
        gaps = "; ".join(GAP_TEXT[g][lang] for g in r["gaps"] if GAP_SEVERITY[g] != "info")
        base = [r["code"], r.get("level") or "", r["text"], role_label(r.get("owner_role") or ""), _yes(r["must_have"], lang)]
        if not r["entries"]:
            out.append(base + [""] * 12 + [gaps])
            continue
        for e in r["entries"]:
            out.append(base + [
                label(METHOD_LABEL, e.get("method"), lang), label(TEST_KIND_LABEL, e.get("test_kind"), lang),
                label(LEVEL_LABEL, entry_level(e), lang), label(STAGE_LABEL, e.get("stage"), lang),
                e.get("activity") or "", e.get("acceptance_criterion") or "", role_label(e.get("role") or ""),
                e.get("item_model") or "", e.get("facility") or "", label(STATUS_LABEL, e.get("status"), lang),
                e.get("evidence_ref") or e.get("waiver_reason") or "", campaigns.get(e.get("campaign_id") or "", ""), gaps])
    return out


def matrix_csv(rows: list[dict], campaigns: dict[str, str], role_label, lang: str = "en") -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(MATRIX_COLUMNS[lang])
    w.writerows(matrix_table(rows, campaigns, role_label, lang))
    return buf.getvalue().encode("utf-8-sig")


def matrix_pdf(rows: list[dict], campaigns: dict[str, str], role_label, *, study_name: str, summary: dict,
               lang: str = "en", assembled: str = "") -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import LETTER, landscape
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    from ..seats.decision_log import _pdf_text
    title = "Verification matrix" if lang == "en" else "Matrice de vérification"
    ss = getSampleStyleSheet()
    tiny = ParagraphStyle("t", parent=ss["BodyText"], fontName="Helvetica", fontSize=7, leading=8.5)
    head = ParagraphStyle("h", parent=tiny, fontName="Helvetica-Bold")
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=14, leading=18, alignment=0)
    body = ParagraphStyle("b", parent=ss["BodyText"], fontName="Helvetica", fontSize=9, leading=11)
    buf = io.BytesIO()
    page = landscape(LETTER)
    doc = SimpleDocTemplate(buf, pagesize=page, leftMargin=10 * mm, rightMargin=10 * mm, topMargin=12 * mm,
                            bottomMargin=12 * mm, title=f"{title}: {study_name}", lang=lang)
    sep = " :" if lang == "fr" else ":"
    s = summary
    line = (f"{s['complete']} / {s['requirements']} requirements with verification or a recorded reason; "
            f"{s['entries']} entries; {s['alarm']} requirements with a gap that stops the PDR line."
            if lang == "en" else
            f"{s['complete']} / {s['requirements']} exigences avec une vérification ou une raison consignée ; "
            f"{s['entries']} entrées ; {s['alarm']} exigences avec une lacune qui bloque la ligne de la PDR.")
    flow: list[Any] = [Paragraph(_pdf_text(f"{title}{sep} {study_name}"), h1), Paragraph(_pdf_text(line), body),
                       Paragraph(_pdf_text(assembled), body), Spacer(1, 4)]
    cols = MATRIX_COLUMNS[lang]
    keep = [0, 2, 5, 7, 8, 9, 10, 11, 12, 14, 16, 17]       # the columns that fit a landscape page
    widths = [17, 52, 16, 19, 19, 38, 38, 20, 18, 14, 24, 40]
    data = [[Paragraph(_pdf_text(cols[i]), head) for i in keep]]
    for row in matrix_table(rows, campaigns, role_label, lang):
        data.append([Paragraph(_pdf_text(row[i]), tiny) for i in keep])
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    style = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#bbbbbb")),
             ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8e8e8"))]
    for i, row in enumerate(matrix_table(rows, campaigns, role_label, lang), start=1):
        if row[17]:
            style.append(("BACKGROUND", (11, i), (11, i), colors.HexColor("#fff1e0")))
    t.setStyle(TableStyle(style))
    flow.append(t)
    doc.build(flow)
    return buf.getvalue()


# ── se_trace ────────────────────────────────────────────────────────────────

_SE_LEVEL = {"stakeholder": "mission", "mission": "mission", "segment": "system", "system": "system",
             "interface": "interface", "subsystem": "subsystem", "unit": "unit", "component": "unit"}
_SE_STAGE = {"development": "CDR", "qualification": "QR", "acceptance": "AR", "pre_launch": "FRR", "in_orbit": "IOV"}


def _se_id(code: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.\-]+", "-", code or "").strip("-") or "REQ"


def _se_status(entries: list[dict]) -> str:
    active = [e for e in entries if e.get("status") != "waived"]
    if not entries:
        return "draft"
    if any(e.get("status") == "failed" for e in active):
        return "open-ncr"
    if active and all(e.get("status") == "passed" for e in active):
        return "closed"
    if not active:
        return "closed-rfw"
    if any(e.get("stage") == "in_orbit" for e in active) and all(e.get("status") == "passed" for e in active
                                                                  if e.get("stage") != "in_orbit"):
        return "open-iov"
    return "open"


def _closes_at(entries: list[dict]) -> str:
    st = [e.get("stage") for e in entries if e.get("stage") and e.get("status") != "waived"]
    if not st:
        return ""
    last = max(st, key=lambda s: STAGE_RANK.get(s, 0))
    if last == "development":
        phases = [str(e.get("phase") or "").upper() for e in entries if e.get("stage") == "development"]
        return "CDR" if "CDR" in phases or not phases else "PDR"
    return _SE_STAGE[last]


def se_trace_files(rows: list[dict], *, study_name: str, role_label) -> dict[str, str]:
    """``{file name: YAML text}``: the requirements case and the VCD case."""
    ids = {r["id"]: _se_id(r["code"]) for r in rows}
    reqs, lines = [], []
    for r in rows:
        es = r["entries"]
        methods = sorted({e["method"] for e in es if e.get("method") and e.get("status") != "waived"}, key="TAIRD".index)
        rec: dict[str, Any] = {"id": ids[r["id"]], "text": " ".join((r["text"] or r["code"]).split()),
                               "level": _SE_LEVEL.get(r.get("level") or "", "system"),
                               "parent": [ids[p] for p in r["parents"] if p in ids], "method": methods,
                               "status": _se_status(es)}
        if r.get("req_type"):
            rec["type"] = r["req_type"]
        lvs = sorted({entry_level(e) for e in es if e.get("level")}, key=lambda x: ("unit", "subsystem", "spacecraft",
                                                                                     "segment", "in_orbit").index(x) if x in
                     ("unit", "subsystem", "spacecraft", "segment", "in_orbit") else 9)
        if lvs:
            rec["verification_level"] = ", ".join(lvs)
        ca = _closes_at(es)
        if ca:
            rec["closes_at"] = ca
        if r.get("owner_role"):
            rec["owner"] = role_label(r["owner_role"])
        crit = [e.get("acceptance_criterion") for e in es if str(e.get("acceptance_criterion") or "").strip()]
        if crit or r.get("measure"):
            rec["acceptance"] = "; ".join(crit) if crit else r["measure"]
        models = sorted({e.get("item_model") for e in es if e.get("item_model")})
        if models:
            rec["verification_model"] = ", ".join(models)
        gaps = [g for g in r["gaps"] if GAP_SEVERITY[g] != "info"]
        if gaps:
            rec["note"] = "SpaceCDF gaps: " + ", ".join(gaps)
        reqs.append(rec)
        if es:
            line = {"id": ids[r["id"]], "level": rec["level"], "method": methods, "closes_at": ca or "CDR",
                    "status": rec["status"], "text": rec["text"][:200]}
            ev = "; ".join(e.get("evidence_ref") for e in es if e.get("evidence_ref"))
            if ev:
                line["evidence"] = ev
            if rec["parent"]:
                line["parent"] = rec["parent"]
            if lvs:
                line["verification_level"] = rec["verification_level"]
            lines.append(line)
    spec = _se_id(study_name).upper()[:40] or "SPACECDF"
    req_doc = {"schema": "c2o.se_trace.requirements/1", "spec": f"{spec}-SPACECDF",
               "title": f"{study_name}: requirements and verification from SpaceCDF",
               "note": "Written by SpaceCDF (verification matrix export). Methods, levels, stages and criteria are "
                       "the team's verification entries; requirements without an entry have an empty method list.",
               "requirements": reqs}
    vcd_doc = {"schema": "c2o.se_trace.vcd/1", "title": f"{study_name}: verification control document from SpaceCDF",
               "source": "SpaceCDF verification matrix", "stages": ["PDR", "CDR", "QR", "AR", "FRR", "CRR"],
               "lines": lines}
    dump = lambda d: yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=100)  # noqa: E731
    return {"requirements.yaml": dump(req_doc), "vcd.yaml": dump(vcd_doc)}


# ── ait_kit ─────────────────────────────────────────────────────────────────

def ait_kit_skeletons(campaigns: list[dict], entries: list[dict], rows: list[dict], *, study_name: str,
                      role_label) -> dict[str, str]:
    """One procedure header per test campaign. The keys are those of ``c2o.ait_kit.procedure/1``."""
    by_id = {e["id"]: e for e in entries}
    code_of = {r["id"]: r["code"] for r in rows}
    out = {}
    for c in campaigns:
        if c.get("family") != "test":
            continue
        es = [by_id[i] for i in c.get("entry_ids") or [] if i in by_id]
        p = c.get("plan") or {}
        pid = _se_id(f"TP-{c.get('code') or c['id']}").upper()
        doc = {
            "schema": "c2o.ait_kit.procedure/1",
            "title": c.get("name") or pid,
            "note": "Skeleton written by SpaceCDF from the test plan builder. Name the operations card (card:) "
                    "that the procedure runs, then c2o-ait_kit procedure builds the step table.",
            "id": pid, "version": "0.1", "card": "[TO BE CHOSEN: an operations card under sim/procedures]",
            "test_spec": {"id": f"TSPE-{pid}", "title": f"{study_name}: {c.get('name')}"},
            "purpose": p.get("objectives") or "; ".join(str(e.get("activity")) for e in es if e.get("activity"))
                       or "[TO BE WRITTEN]",
            "requirements": [{"id": code_of.get(e["requirement_id"], e["requirement_id"]),
                              "text": e.get("acceptance_criterion") or e.get("activity") or "[criterion to write]",
                              "steps": []} for e in es],
            "item_under_test": {"model": c.get("model") or "[TO BE DECIDED]", "configuration": "[TO BE COMPLETED]"},
            "setup": [s for s in str(p.get("setup") or "").splitlines() if s.strip()] or ["[TO BE WRITTEN]"],
            "facility": c.get("facility") or "[TO BE NAMED]",
            "participants": [{"role": role_label(c.get("owner_role") or "") or "[test conductor]", "name": "[TO BE NAMED]"}],
            "open_issues": [f"{code_of.get(e['requirement_id'], '')}: no success criterion" for e in es
                            if not str(e.get("acceptance_criterion") or "").strip()],
        }
        out[f"{pid.lower()}_procedure.yaml"] = yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=100)
    return out


# ── mfg ─────────────────────────────────────────────────────────────────────

#: typical working days of a campaign kind (V1 Table 4.3 orders of magnitude), used when the team gave none
TYPICAL_WD = {"functional": 3, "flatsat": 10, "mass": 1, "deployment": 2, "vibration": 5, "tvac": 10, "emc": 3,
              "e2e": 3, "calibration": 5, "commissioning": 60, "analysis": 10, "review": 2, "inspection": 1}


def mfg_schedule(campaigns: list[dict], *, study_name: str) -> str:
    cs = sorted(campaigns, key=lambda c: c.get("order") or 0)
    ids = {c["id"]: f"V{n:02d}" for n, c in enumerate(cs, start=1)}
    acts, assumed = [], []
    for c in cs:
        p = c.get("plan") or {}
        d = p.get("duration_wd")
        if not isinstance(d, (int, float)) or d <= 0:
            d = TYPICAL_WD.get(c.get("kind") or c.get("family") or "", 3)
            assumed.append(ids[c["id"]])
        a = {"id": ids[c["id"]], "name": c.get("name") or ids[c["id"]], "d": d,
             "pred": [ids[x] for x in c.get("depends_on") or [] if x in ids],
             "resource": (c.get("facility") or "")[:60]}
        if ids[c["id"]] in assumed:
            a["note"] = "[ASSUMPTION] typical duration (V1 Table 4.3 order of magnitude); the team sets its own"
        acts.append(a)
    doc = {"schema": "c2o.mfg.schedule/1", "title": f"{study_name}: verification campaigns from SpaceCDF",
           "source": "SpaceCDF test plan builder: campaigns in the team's order, dependencies as the team set them. "
                     + (f"Durations of {', '.join(assumed)} are assumptions." if assumed else "Durations set by the team."),
           "unit": "working days", "activities": acts}
    return yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=100)
