"""The study decision log and its weekly export (WP6, winter 2027).

Every design decision made in SpaceCDF is kept here with the person, the role (seat), the level,
what was decided, the alternatives considered, the rationale, links to the trade or analysis and
the person's note on AI use. Sources:

* ``mission_choice``  a change of spacecraft type, orbit type or launch option, from any screen
                      (services/mission_choices.record_changes, hooked into PATCH /mission);
* ``proposal``        a proposal a person wrote (seats/proposals.py), and ``review``: its
                      acceptance or rejection by the owning role, with the reason;
* ``record``          a decision recorded in the logbook ("Record decision") while a study is
                      open, mirrored here when it is saved (logbook/router.py), or posted here.

Kept with the study: the private logbook's 48-hour purge does not touch it, so the weekly
submission (Monday class → Thursday 23:59) never depends on it. The person exports their own
entries for a date range as PDF (for Brightspace) and JSON or CSV (machine-readable); the role's
and the team's entries likewise. File names follow WP1's rule
``ON27_W<week>_DL_<Familyname>_<Givenname>.pdf`` (design/docs/orbit_north/winter2027/schedule.yaml).
"""
from __future__ import annotations

import csv
import io
import json
import logging
import os
import re
import unicodedata
import uuid
from datetime import date, datetime, time as dtime, timedelta, timezone
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy import select

from ..db.engine import get_session_factory
from ..db.models import DecisionLogRow
from . import config as cfg

logger = logging.getLogger(__name__)

KINDS = ("record", "mission_choice", "proposal", "review", "verification")
TZ = ZoneInfo("America/Toronto")
_mem: dict[str, dict[str, Any]] = {}      # used when the DB is down (same rule as the seat store)

#: Course calendar (ARCHITECTURE §1): the Monday of each class week. SPACECDF_COURSE_WEEKS
#: (comma-separated ISO dates) and SPACECDF_COURSE_PREFIX ("ON27") override them.
DEFAULT_WEEKS = ("2027-01-11", "2027-01-18", "2027-01-25", "2027-02-01", "2027-02-08", "2027-02-22",
                 "2027-03-01", "2027-03-08", "2027-03-15", "2027-03-22", "2027-04-05", "2027-04-12")


def course_prefix() -> str:
    return (os.environ.get("SPACECDF_COURSE_PREFIX") or "ON27").strip() or "ON27"


def course_weeks() -> list[date]:
    raw = os.environ.get("SPACECDF_COURSE_WEEKS") or ",".join(DEFAULT_WEEKS)
    out = []
    for p in raw.split(","):
        try:
            out.append(date.fromisoformat(p.strip()))
        except ValueError:
            continue
    return sorted(out)


def week_of(day: date) -> int | None:
    """The class week a date belongs to: the latest class Monday on or before it (a reading week
    or a break counts with the week before). None before week 1."""
    n = None
    for i, d in enumerate(course_weeks(), start=1):
        if d <= day:
            n = i
    return n


def default_range(now: datetime | None = None) -> tuple[datetime, datetime]:
    """This week's submission window: from the latest class Monday 00:00 (Toronto) to now."""
    now = now or datetime.now(timezone.utc)
    local = now.astimezone(TZ).date()
    start = max((d for d in course_weeks() if d <= local), default=local - timedelta(days=local.weekday()))
    return datetime.combine(start, dtime(0, 0), TZ).astimezone(timezone.utc), now


# ─── storage ─────────────────────────────────────────────────────────────────

def _iso(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.isoformat()


def _row_dict(r: DecisionLogRow) -> dict[str, Any]:
    return {"id": r.id, "study_id": r.study_id, "ts": _iso(r.ts), "person_id": r.person_id,
            "person_name": r.person_name, "seat_id": r.seat_id, "role_key": r.role_key,
            "seat_label": cfg.label(r.seat_id) if r.seat_id else None, "level": r.level, "kind": r.kind,
            "decision_id": r.decision_id, "subject": r.subject, "choice": r.choice,
            "alternatives": list(r.alternatives_json or []), "rationale": r.rationale,
            "links": list(r.links_json or []), "ai_use": r.ai_use, "source_ref": r.source_ref,
            "data": dict(r.data_json or {}), "updated_at": _iso(r.updated_at)}


def _clip(v: Any, n: int) -> str:
    return str(v or "").strip()[:n]


def _clean_alts(alts: Any) -> list[dict[str, Any]]:
    out = []
    for a in (alts or [])[:20]:
        if isinstance(a, str):
            a = {"name": a}
        if not isinstance(a, dict) or not str(a.get("name") or "").strip():
            continue
        d = {"name": _clip(a.get("name"), 200)}
        if a.get("summary"):
            d["summary"] = _clip(a.get("summary"), 400)
        if a.get("chosen"):
            d["chosen"] = True
        if isinstance(a.get("score"), (int, float)):
            d["score"] = a["score"]
        out.append(d)
    return out


def _clean_links(links: Any) -> list[dict[str, Any]]:
    out = []
    for lk in (links or [])[:12]:
        if not isinstance(lk, dict):
            continue
        d = {"label": _clip(lk.get("label"), 200)}
        url = str(lk.get("url") or "")
        if url.startswith("https://"):
            d["url"] = url[:500]
        if lk.get("where"):
            d["where"] = _clip(lk.get("where"), 120)
        if d.get("label") or d.get("url") or d.get("where"):
            out.append(d)
    return out


async def add_entry(study_id: str, *, person: Any, seat_id: str, kind: str, subject: str = "", choice: str = "",
                    alternatives: Any = None, rationale: str = "", level: str = "", links: Any = None,
                    ai_use: str = "", decision_id: str = "", source_ref: str = "",
                    data: dict[str, Any] | None = None, ts: datetime | None = None) -> dict[str, Any]:
    from . import roles as rl
    from . import store
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}")
    state = store.peek_team(study_id) or await store.get_team(study_id)
    role = rl.role_of_seat(state, seat_id) if seat_id else None
    lv = rl.norm_level(level) or (state.get("level") or {}).get("current") or ""
    row = DecisionLogRow(
        id=uuid.uuid4().hex[:16], study_id=study_id, ts=(ts or datetime.now(timezone.utc)).replace(tzinfo=None),
        person_id=getattr(person, "id", "") or "", person_name=getattr(person, "name", "") or "",
        seat_id=seat_id or "", role_key=(role or {}).get("key", seat_id or ""), level=lv, kind=kind,
        decision_id=_clip(decision_id, 40), subject=_clip(subject, 240), choice=_clip(choice, 4000),
        alternatives_json=_clean_alts(alternatives), rationale=_clip(rationale, 8000),
        links_json=_clean_links(links), ai_use=_clip(ai_use, 2000), source_ref=_clip(source_ref, 64),
        data_json=dict(data or {}))
    d = _row_dict(row)
    d["ts"] = _iso(row.ts)
    try:
        async with get_session_factory()() as s:
            s.add(row)
            await s.commit()
    except Exception:  # noqa: BLE001
        logger.warning("decision log entry kept in memory only (study %s)", study_id, exc_info=True)
        _mem[row.id] = d
    return d


async def has_source(study_id: str, source_ref: str) -> bool:
    if not source_ref:
        return False
    try:
        async with get_session_factory()() as s:
            q = select(DecisionLogRow.id).where(DecisionLogRow.study_id == study_id,
                                                DecisionLogRow.source_ref == source_ref).limit(1)
            return (await s.execute(q)).first() is not None
    except Exception:  # noqa: BLE001
        return any(e["source_ref"] == source_ref and e["study_id"] == study_id for e in _mem.values())


async def list_entries(study_id: str, *, person_id: str | None = None, seats: list[str] | None = None,
                       start: datetime | None = None, end: datetime | None = None,
                       level: str | None = None, include_private: bool = True) -> list[dict[str, Any]]:
    try:
        async with get_session_factory()() as s:
            q = select(DecisionLogRow).where(DecisionLogRow.study_id == study_id)
            if person_id:
                q = q.where(DecisionLogRow.person_id == person_id)
            if seats:
                q = q.where(DecisionLogRow.seat_id.in_(seats))
            if start:
                q = q.where(DecisionLogRow.ts >= start.astimezone(timezone.utc).replace(tzinfo=None))
            if end:
                q = q.where(DecisionLogRow.ts <= end.astimezone(timezone.utc).replace(tzinfo=None))
            if level:
                q = q.where(DecisionLogRow.level == level)
            if not include_private:
                q = q.where(DecisionLogRow.kind.not_in(PRIVATE_KINDS))
            rows = (await s.execute(q.order_by(DecisionLogRow.ts))).scalars().all()
            out = [_row_dict(r) for r in rows]
    except Exception:  # noqa: BLE001
        out = [e for e in _mem.values() if e["study_id"] == study_id]
    mem = [e for e in _mem.values() if e["study_id"] == study_id and e["id"] not in {x["id"] for x in out}]
    for e in mem:
        ts = datetime.fromisoformat(e["ts"])
        if (person_id and e["person_id"] != person_id) or (seats and e["seat_id"] not in seats) \
                or (start and ts < start) or (end and ts > end) or (level and e["level"] != level) \
                or (not include_private and e["kind"] in PRIVATE_KINDS):
            continue
        out.append(e)
    return sorted(out, key=lambda e: e["ts"] or "")


async def get_entry(entry_id: str) -> dict[str, Any] | None:
    try:
        async with get_session_factory()() as s:
            r = await s.get(DecisionLogRow, entry_id)
            if r is not None:
                return _row_dict(r)
    except Exception:  # noqa: BLE001
        pass
    return _mem.get(entry_id)


async def update_entry(entry_id: str, fields: dict[str, Any]) -> dict[str, Any] | None:
    """The author adds or corrects the rationale, links, alternatives or the AI-use note."""
    allowed = {"ai_use": 2000, "rationale": 8000, "subject": 240, "choice": 4000}
    try:
        async with get_session_factory()() as s:
            r = await s.get(DecisionLogRow, entry_id)
            if r is None:
                return None
            for k, n in allowed.items():
                if k in fields and fields[k] is not None:
                    setattr(r, k, _clip(fields[k], n))
            if fields.get("links") is not None:
                r.links_json = _clean_links(fields["links"])
            if fields.get("alternatives") is not None:
                r.alternatives_json = _clean_alts(fields["alternatives"])
            await s.commit()
            await s.refresh(r)
            return _row_dict(r)
    except Exception:  # noqa: BLE001
        e = _mem.get(entry_id)
        if e:
            e.update({k: v for k, v in fields.items() if k in allowed})
        return e


#: Personal records (kind ``record``: what a person recorded with "Record decision" or here) are
#: private to that person (ruling L1: the instructor sees them only when handed in). Team records
#: (mission choices, proposals, reviews) are part of the shared design and visible to the team.
PRIVATE_KINDS = ("record",)


async def purge_private(now: datetime | None = None) -> int:
    """Delete personal records on the logbook's schedule: before the course hold date
    (``SMO_LOGBOOK_KEEP_UNTIL``) nothing; after it every personal record older than the
    retention; with no hold set, records older than the logbook's max age (7 days)."""
    from datetime import timedelta as _td
    from sqlalchemy import delete
    from ..logbook.store import keep_until, max_age_hours, retention_hours
    now = now or datetime.now(timezone.utc)
    hold = keep_until()
    if hold is not None and now < hold:
        return 0
    cut = now - _td(hours=retention_hours() if hold is not None else max_age_hours())
    try:
        async with get_session_factory()() as s:
            res = await s.execute(delete(DecisionLogRow).where(DecisionLogRow.kind.in_(PRIVATE_KINDS),
                                                               DecisionLogRow.ts < cut.replace(tzinfo=None)))
            await s.commit()
            return int(res.rowcount or 0)
    except Exception:  # noqa: BLE001
        logger.debug("decision log purge failed", exc_info=True)
        return 0


# ─── logbook mirror ──────────────────────────────────────────────────────────

def from_logbook(entry: dict[str, Any]) -> dict[str, Any]:
    """A logbook decision entry → add_entry fields (LOGBOOK_SPEC §2 + decisions.py record)."""
    rec = entry.get("record") if isinstance(entry.get("record"), dict) else {}
    ctx = entry.get("context") if isinstance(entry.get("context"), dict) else {}
    links = []
    if ctx.get("tab") or ctx.get("step"):
        links.append({"label": str(ctx.get("tab") or ctx.get("step")), "where": str(ctx.get("tab") or ctx.get("step"))})
    if rec.get("capture"):
        links.append({"label": str(rec["capture"]), "where": str(rec["capture"])})
    lvl = ctx.get("level")
    level = {0: "mission", 1: "segment", 2: "system", 3: "subsystem"}.get(lvl) if isinstance(lvl, int) else None
    if level is None and str(ctx.get("step") or "").startswith("wizard:"):
        level = "mission"
    return {"subject": rec.get("subject") or rec.get("question") or ctx.get("decision") or "",
            "choice": rec.get("choice") or (entry.get("text") if not rec else ""),
            "alternatives": rec.get("options") or [], "rationale": rec.get("rationale") or "",
            "links": links, "ai_use": rec.get("ai_use") or "", "decision_id": rec.get("decision_id") or "",
            "level": level or "", "data": {"logbook_entry": entry.get("id"), "evidence": rec.get("evidence") or [],
                                            "consequences": rec.get("consequences") or ""}}


# ─── export ──────────────────────────────────────────────────────────────────

_L = {
    "en": {"title": "Decision log", "study": "Mission", "person": "Person", "role": "Role", "scope": "Scope",
           "period": "Period", "exported": "Exported", "entries": "Decisions", "level": "Level", "kind": "Type",
           "decided": "Decided", "alternatives": "Alternatives considered", "rationale": "Rationale",
           "links": "Links", "ai": "AI use", "none": "No decisions in this period.", "no_ai": "none stated",
           "by": "By", "chosen": "chosen", "team": "whole team",
           "kinds": {"record": "Recorded decision", "mission_choice": "Mission choice", "proposal": "Proposal",
                     "review": "Review of a proposal", "verification": "Verification planning"},
           "footer": "Exported from SpaceCDF. Times in Toronto time. Kept with the study, not purged."},
    "fr": {"title": "Journal des décisions", "study": "Mission", "person": "Personne", "role": "Rôle",
           "scope": "Portée", "period": "Période", "exported": "Exporté le", "entries": "Décisions",
           "level": "Niveau", "kind": "Type", "decided": "Décision", "alternatives": "Options envisagées",
           "rationale": "Justification", "links": "Liens", "ai": "Usage de l’IA", "none": "Aucune décision sur cette période.",
           "no_ai": "aucun déclaré", "by": "Par", "chosen": "retenue", "team": "toute l’équipe",
           "kinds": {"record": "Décision consignée", "mission_choice": "Choix de mission", "proposal": "Proposition",
                     "review": "Examen d’une proposition", "verification": "Planification de la vérification"},
           "footer": "Exporté de SpaceCDF. Heures de Toronto. Conservé avec l’étude, sans purge."},
}
_LEVEL_FR = {"mission": "Mission", "segment": "Segment", "system": "Système", "subsystem": "Sous-système", "unit": "Équipement"}


def _ascii(text: str) -> str:
    t = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-")


def split_name(name: str, roster_entry: dict[str, Any] | None = None) -> tuple[str, str]:
    """(family, given). A registry entry has both; otherwise the last word is the family name."""
    r = roster_entry or {}
    if r.get("family_name") or r.get("given_name"):
        return str(r.get("family_name") or ""), str(r.get("given_name") or "")
    parts = (name or "").split()
    if len(parts) < 2:
        return (parts[0] if parts else "Person"), ""
    return parts[-1], " ".join(parts[:-1])


def file_name(*, scope: str, week: int | None, fmt: str, family: str = "", given: str = "", team: str = "",
              role: str = "") -> str:
    w = f"W{(week or 1):02d}"          # before week 1: the first submission (W01)
    if scope == "person":
        who = "_".join(x for x in (_ascii(family), _ascii(given)) if x) or "Person"
    elif scope == "role":
        who = "-".join(x for x in (_ascii(team), _ascii(role)) if x) or "role"
    else:
        who = _ascii(team) or "team"
    return f"{course_prefix()}_{w}_DL_{who}.{fmt}"


def _local(ts: str | None) -> str:
    if not ts:
        return ""
    try:
        return datetime.fromisoformat(ts).astimezone(TZ).strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return ts


def _level_label(lv: str, lang: str) -> str:
    if not lv:
        return "—"
    return _LEVEL_FR.get(lv, lv) if lang == "fr" else lv.capitalize()


def _role_label(e: dict[str, Any], lang: str) -> str:
    seat = e.get("seat_id") or ""
    if not seat:
        return "—"
    return cfg.label(seat).get(lang) or seat


def to_json(entries: list[dict[str, Any]], meta: dict[str, Any]) -> str:
    return json.dumps({"schema": "c2o.decision-log/1", **meta, "entries": entries}, ensure_ascii=False, indent=2)


CSV_COLS = ("ts", "person_name", "person_id", "role", "seat_id", "level", "kind", "decision_id", "subject", "choice",
            "alternatives", "rationale", "links", "ai_use", "id")


def to_csv(entries: list[dict[str, Any]], lang: str = "en") -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(CSV_COLS)
    for e in entries:
        w.writerow([_local(e["ts"]), e["person_name"], e["person_id"], _role_label(e, lang), e["seat_id"], e["level"],
                    e["kind"], e["decision_id"], e["subject"], e["choice"],
                    " | ".join(a["name"] + (" *" if a.get("chosen") else "") for a in e["alternatives"]),
                    e["rationale"], " | ".join((lk.get("label") or "") + (f" <{lk['url']}>" if lk.get("url") else "")
                                               for lk in e["links"]), e["ai_use"], e["id"]])
    return buf.getvalue()


_PDF_MAP = {"Δ": "Delta ", "→": "->", "←": "<-", "≤": "<=", "≥": ">=", "≈": "~", "·": "·", " ": " ",
            "−": "-", "✓": "v", "×": "x", "°": "°", "µ": "µ", "β": "beta", "α": "alpha", "λ": "lambda"}


def _pdf_text(s: str) -> str:
    """Helvetica (WinAnsi) safe text, XML-escaped for reportlab paragraphs."""
    from xml.sax.saxutils import escape
    out = []
    for ch in str(s or ""):
        ch = _PDF_MAP.get(ch, ch)
        try:
            ch.encode("cp1252")
            out.append(ch)
        except UnicodeEncodeError:
            out.append("?")
    return escape("".join(out)).replace("\n", "<br/>")


def to_pdf(entries: list[dict[str, Any]], meta: dict[str, Any], lang: str = "en") -> bytes:
    """A clean A4/Letter-safe PDF: header table, then one block per decision."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    L = _L[lang]
    ss = getSampleStyleSheet()
    body = ParagraphStyle("b", parent=ss["BodyText"], fontName="Helvetica", fontSize=9.5, leading=12.5)
    small = ParagraphStyle("s", parent=body, fontSize=8.5, leading=11, textColor=colors.HexColor("#333333"))
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=16, leading=20, alignment=0)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14,
                        spaceBefore=8, spaceAfter=2)
    lab = ParagraphStyle("l", parent=small, fontName="Helvetica-Bold")
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=LETTER, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                            bottomMargin=16 * mm, title=f"{L['title']} — {meta.get('who', '')}",
                            author=meta.get("who", ""), subject=meta.get("study_name", ""), lang=lang)
    colon = "\u00a0:" if lang == "fr" else ":"
    flow: list[Any] = [Paragraph(_pdf_text(f"{L['title']}{colon} {meta.get('who', '')}"), h1)]
    head = [[Paragraph(L[k], lab), Paragraph(_pdf_text(v), small)] for k, v in (
        ("study", meta.get("study_name", "")), ("scope", meta.get("scope_label", "")),
        ("period", meta.get("period", "")), ("exported", meta.get("exported", "")),
        ("entries", str(len(entries))))]
    t = Table(head, colWidths=[32 * mm, None])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                           ("LINEBELOW", (0, -1), (-1, -1), 0.5, colors.HexColor("#999999"))]))
    flow += [t, Spacer(1, 6)]
    if not entries:
        flow.append(Paragraph(_pdf_text(L["none"]), body))
    for i, e in enumerate(entries, start=1):
        kind = L["kinds"].get(e["kind"], e["kind"])
        title = f"{i}. {e['subject'] or kind}"
        block: list[Any] = [Paragraph(_pdf_text(title), h2)]
        rows = [(L["by"], f"{e['person_name']} · {_role_label(e, lang)} · {_local(e['ts'])}"),
                (L["level"], _level_label(e["level"], lang)), (L["kind"], kind),
                (L["decided"], e["choice"] or "—")]
        if e["alternatives"]:
            rows.append((L["alternatives"], "\n".join(
                f"• {a['name']}" + (f" ({L['chosen']})" if a.get("chosen") else "") +
                (f": {a['summary']}" if a.get("summary") else "") for a in e["alternatives"])))
        rows.append((L["rationale"], e["rationale"] or "—"))
        if e["links"]:
            rows.append((L["links"], "\n".join((lk.get("label") or lk.get("where") or "") +
                                               (f" {lk['url']}" if lk.get("url") else "") for lk in e["links"])))
        rows.append((L["ai"], e["ai_use"] or L["no_ai"]))
        tb = Table([[Paragraph(_pdf_text(k), lab), Paragraph(_pdf_text(v), body)] for k, v in rows],
                   colWidths=[38 * mm, None])
        tb.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 1.5),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
                                ("LINEBELOW", (0, -1), (-1, -1), 0.25, colors.HexColor("#bbbbbb"))]))
        block.append(tb)
        flow.append(KeepTogether(block))
    flow += [Spacer(1, 10), Paragraph(_pdf_text(L["footer"]), small)]

    def _page(canvas, _doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(LETTER[0] - 18 * mm, 10 * mm, f"{meta.get('file_name', '')}  ·  {canvas.getPageNumber()}")
        canvas.restoreState()

    doc.build(flow, onFirstPage=_page, onLaterPages=_page)
    return buf.getvalue()


def to_markdown(entries: list[dict[str, Any]], meta: dict[str, Any], lang: str = "en") -> str:
    L = _L[lang]
    c = "\u00a0:" if lang == "fr" else ":"
    out = [f"# {L['title']}{c} {meta.get('who', '')}", "",
           f"- {L['study']}{c} {meta.get('study_name', '')}", f"- {L['scope']}{c} {meta.get('scope_label', '')}",
           f"- {L['period']}{c} {meta.get('period', '')}", f"- {L['exported']}{c} {meta.get('exported', '')}", ""]
    if not entries:
        out.append(L["none"])
    for i, e in enumerate(entries, start=1):
        out += [f"## {i}. {e['subject'] or L['kinds'].get(e['kind'], e['kind'])}", "",
                f"- {L['by']}{c} {e['person_name']} · {_role_label(e, lang)} · {_local(e['ts'])}",
                f"- {L['level']}{c} {_level_label(e['level'], lang)}", f"- {L['decided']}{c} {e['choice'] or '—'}"]
        if e["alternatives"]:
            out.append(f"- {L['alternatives']}{c} " + "; ".join(a["name"] + (f" ({L['chosen']})" if a.get("chosen") else "")
                                                             for a in e["alternatives"]))
        out += [f"- {L['rationale']}{c} {e['rationale'] or '—'}", f"- {L['ai']}{c} {e['ai_use'] or L['no_ai']}", ""]
    return "\n".join(out)
