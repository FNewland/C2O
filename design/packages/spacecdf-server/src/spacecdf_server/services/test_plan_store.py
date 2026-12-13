"""Database side of the test plan builder (winter 2027): campaigns as ``ait_tests`` rows, entries'
``campaign_id``, the plan row. Pure grouping and ordering are in ``services/campaigns.py``."""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select

from ..db._arcadia_common import get_session_factory, row_to_dict
from ..db.models import VerificationItemRow
from ..db.models_ait import AitTestRow, VerificationPlanRow
from . import campaigns as cp

logger = logging.getLogger(__name__)

#: verification level -> the AIT matrix's level column (unit | subsystem | system)
_AIT_LEVEL = {"unit": "unit", "subsystem": "subsystem", "spacecraft": "system", "system": "system",
              "segment": "system", "in_orbit": "system"}
_AIT_STAGE = {"development": "CDR", "qualification": "QR", "acceptance": "AR", "pre_launch": "AR", "in_orbit": "IOV"}
PLAN_TEXT_FIELDS = ("objectives", "setup", "success", "risks")


def now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def campaign_dict(row: AitTestRow, entry_ids: list[str]) -> dict:
    p = dict(row.plan_json or {})
    return {
        "id": row.id, "code": row.code, "name": row.name, "name_fr": row.name_fr, "category": row.category,
        "family": p.get("family") or ("test" if row.category not in ("analysis", "review", "inspection") else row.category),
        "kind": p.get("kind") or row.category, "level": p.get("level") or row.level, "stage": p.get("stage") or
        {"QR": "qualification", "AR": "acceptance", "IOV": "in_orbit"}.get(row.stage, "development"),
        "model": p.get("model") or ", ".join(row.models_json or []), "facility": row.facility or "",
        "owner_role": row.owner_role, "order": row.order or 0, "depends_on": list(row.depends_on_json or []),
        "plan": {k: p.get(k) or "" for k in PLAN_TEXT_FIELDS} | {"duration_wd": p.get("duration_wd")},
        "reason": p.get("reason") or {}, "agreements": dict(row.agreements_json or {}), "group_key": row.group_key,
        "origin": row.origin, "requirement_codes": list(row.requirement_codes_json or []), "entry_ids": entry_ids,
        "status": row.status, "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


async def load(study_id: str) -> tuple[list[dict], list[dict]]:
    """(campaigns, person entries) of a study."""
    async with get_session_factory()() as s:
        rows = (await s.execute(select(AitTestRow).where(AitTestRow.study_id == study_id))).scalars().all()
        items = (await s.execute(select(VerificationItemRow).where(
            VerificationItemRow.study_id == study_id, VerificationItemRow.deleted_at.is_(None)))).scalars().all()
        entries = [row_to_dict(i) for i in items]
    by_c: dict[str, list[str]] = {}
    for e in entries:
        if e.get("campaign_id") and e.get("origin") == "person":
            by_c.setdefault(e["campaign_id"], []).append(e["id"])
    cs = [campaign_dict(r, by_c.get(r.id, [])) for r in rows]
    cs.sort(key=lambda c: (c["order"] or 10_000, cp.order_key(c)))
    return cs, entries


async def get_plan(study_id: str) -> dict:
    async with get_session_factory()() as s:
        row = await s.get(VerificationPlanRow, study_id)
        if row is None:
            return {"study_id": study_id, "philosophy": None, "rationale": "", "decided_by": None, "decided_role": None,
                    "decided_at": None, "data": {}}
        return {"study_id": study_id, "philosophy": row.philosophy, "rationale": row.rationale or "",
                "decided_by": row.decided_by, "decided_role": row.decided_role,
                "decided_at": row.decided_at.isoformat() if row.decided_at else None, "data": dict(row.data_json or {})}


async def set_plan(study_id: str, **fields: Any) -> dict:
    async with get_session_factory()() as s:
        row = await s.get(VerificationPlanRow, study_id)
        if row is None:
            row = VerificationPlanRow(study_id=study_id, rationale="", data_json={})
            s.add(row)
        for k, v in fields.items():
            if k == "data":
                row.data_json = {**(row.data_json or {}), **v}
            else:
                setattr(row, k, v)
        row.updated_at = now()
        await s.commit()
    return await get_plan(study_id)


async def _next_code(s, study_id: str) -> str:
    codes = {r for r in (await s.execute(select(AitTestRow.code).where(AitTestRow.study_id == study_id))).scalars()}
    n = 1
    while f"VC-{n:02d}" in codes:
        n += 1
    return f"VC-{n:02d}"


async def create_campaign(study_id: str, data: dict, *, origin: str = "user") -> str:
    async with get_session_factory()() as s:
        cid = uuid.uuid4().hex
        lvl = data.get("level") or "spacecraft"
        st = data.get("stage") or "development"
        plan = {"family": data.get("family") or "test", "kind": data.get("kind") or data.get("family") or "functional",
                "level": lvl, "stage": st, "model": data.get("model") or "", "reason": data.get("reason") or {}}
        plan.update({k: data.get("plan", {}).get(k) for k in (*PLAN_TEXT_FIELDS, "duration_wd") if data.get("plan", {}).get(k)})
        row = AitTestRow(id=cid, study_id=study_id, code=data.get("code") or await _next_code(s, study_id),
                         name=(data.get("name") or "")[:160], name_fr=(data.get("name_fr") or data.get("name") or "")[:160],
                         category=(cp.KIND_BY_KEY.get(plan["kind"], cp.FUNCTIONAL)[5] if plan["family"] == "test" else plan["family"])[:24],
                         models_json=[plan["model"]] if plan["model"] else [], level=_AIT_LEVEL.get(lvl, "system"),
                         level_source="", facility=(data.get("facility") or "")[:160], environment_json=None,
                         requirement_codes_json=[], stage=_AIT_STAGE.get(st, "CDR"), status="planned", notes="",
                         origin=origin, order=int(data.get("order") or 0), group_key=data.get("group_key"),
                         owner_role=data.get("owner_role"), depends_on_json=list(data.get("depends_on") or []),
                         plan_json=plan, agreements_json={})
        s.add(row)
        await s.commit()
        return cid


async def update_campaign(campaign_id: str, fields: dict, *, keep_agreements: bool = False) -> dict | None:
    async with get_session_factory()() as s:
        row = await s.get(AitTestRow, campaign_id)
        if row is None:
            return None
        plan = dict(row.plan_json or {})
        for k, v in fields.items():
            if k in ("name", "name_fr"):
                setattr(row, k, str(v or "")[:160])
            elif k == "facility":
                row.facility = str(v or "")[:160]
            elif k == "owner_role":
                row.owner_role = v or None
            elif k == "order":
                row.order = int(v or 0)
            elif k == "depends_on":
                row.depends_on_json = [str(x) for x in (v or []) if str(x) != campaign_id]
            elif k == "model":
                plan["model"] = str(v or "")
                row.models_json = [plan["model"]] if plan["model"] else []
            elif k == "stage":
                plan["stage"] = v
                row.stage = _AIT_STAGE.get(v, row.stage)
            elif k == "level":
                plan["level"] = v
                row.level = _AIT_LEVEL.get(v, row.level)
            elif k == "plan" and isinstance(v, dict):
                for pk in (*PLAN_TEXT_FIELDS, "duration_wd"):
                    if pk in v:
                        plan[pk] = v[pk]
            elif k == "requirement_codes":
                row.requirement_codes_json = list(v or [])
        row.plan_json = plan
        if not keep_agreements:
            row.agreements_json = {}
            row.origin = "user"
        row.updated_at = now()
        await s.commit()
        return campaign_dict(row, [])


async def set_agreement(campaign_id: str, role: str, by: str) -> dict | None:
    async with get_session_factory()() as s:
        row = await s.get(AitTestRow, campaign_id)
        if row is None:
            return None
        ag = dict(row.agreements_json or {})
        ag[role] = {"by": by, "at": now().isoformat() + "Z"}
        row.agreements_json = ag
        await s.commit()
        return campaign_dict(row, [])


async def clear_agreements(campaign_ids: set[str]) -> None:
    ids = {c for c in campaign_ids if c}
    if not ids:
        return
    async with get_session_factory()() as s:
        for row in (await s.execute(select(AitTestRow).where(AitTestRow.id.in_(ids)))).scalars():
            row.agreements_json = {}
            row.origin = "user"
            row.updated_at = now()
        await s.commit()


async def delete_campaign(campaign_id: str) -> bool:
    async with get_session_factory()() as s:
        row = await s.get(AitTestRow, campaign_id)
        if row is None:
            return False
        for it in (await s.execute(select(VerificationItemRow).where(VerificationItemRow.campaign_id == campaign_id))).scalars():
            it.campaign_id = None
        for other in (await s.execute(select(AitTestRow).where(AitTestRow.study_id == row.study_id))).scalars():
            if campaign_id in (other.depends_on_json or []):
                other.depends_on_json = [d for d in other.depends_on_json if d != campaign_id]
        await s.delete(row)
        await s.commit()
        return True


async def assign(entry_ids: list[str], campaign_id: str | None, study_id: str) -> set[str]:
    """Move entries into ``campaign_id`` (None = out of any). Returns the campaigns touched."""
    touched: set[str] = set()
    if not entry_ids:
        return touched
    async with get_session_factory()() as s:
        for it in (await s.execute(select(VerificationItemRow).where(VerificationItemRow.id.in_(entry_ids),
                                                                       VerificationItemRow.study_id == study_id))).scalars():
            if it.campaign_id:
                touched.add(it.campaign_id)
            it.campaign_id = campaign_id
        await s.commit()
    if campaign_id:
        touched.add(campaign_id)
    return touched


async def sync_requirement_codes(study_id: str, code_of: dict[str, str],
                                 loaded: tuple[list[dict], list[dict]] | None = None) -> tuple[list[dict], list[dict]]:
    """Keep each campaign's requirement codes (read by the AIT panel and the VP document) in step.
    ``loaded``: the study's ``load()`` already read; returned with the campaigns' codes updated,
    so a caller can answer from it without reading the plan again."""
    cs, entries = loaded if loaded is not None else await load(study_id)
    by_id = {e["id"]: e for e in entries}
    async with get_session_factory()() as s:
        for c in cs:
            if not c["entry_ids"]:
                continue
            codes = sorted({code_of.get(by_id[i]["requirement_id"], by_id[i]["requirement_id"]) for i in c["entry_ids"] if i in by_id})
            if list(c.get("requirement_codes") or []) == codes:
                continue
            row = await s.get(AitTestRow, c["id"])
            if row is not None and list(row.requirement_codes_json or []) != codes:
                row.requirement_codes_json = codes
            c["requirement_codes"] = codes
        await s.commit()
    return cs, entries


async def propose(study_id: str) -> dict:
    """Re-propose: drop the proposer's own campaigns that nobody edited or agreed, then group every
    entry that is in no campaign. A campaign the team edited keeps its entries; new entries whose
    key matches it join it (and its agreements are cleared)."""
    cs, entries = await load(study_id)
    async with get_session_factory()() as s:
        for c in cs:
            if c["group_key"] and c["origin"] == "proposed" and not c["agreements"]:
                row = await s.get(AitTestRow, c["id"])
                if row is not None:
                    await s.delete(row)
                for it in (await s.execute(select(VerificationItemRow).where(VerificationItemRow.campaign_id == c["id"]))).scalars():
                    it.campaign_id = None
        await s.commit()
    cs, entries = await load(study_id)
    loose = [e for e in entries if e.get("origin") == "person" and not e.get("campaign_id")]
    groups = cp.propose_groups(loose)
    kept = {c["group_key"]: c for c in cs if c["group_key"]}
    plan = await get_plan(study_id)
    order_set = bool((plan.get("data") or {}).get("order_set"))
    base = max([c["order"] for c in cs] + [0])
    key_to_id: dict[str, str] = {}
    made = 0
    for g in groups:
        if g["group_key"] in kept:
            cid = kept[g["group_key"]]["id"]
            await assign(g["entry_ids"], cid, study_id)
            await clear_agreements({cid})
        else:
            cid = await create_campaign(study_id, {**g, "order": base + g["order"]}, origin="proposed")
            await assign(g["entry_ids"], cid, study_id)
            made += 1
        key_to_id[g["group_key"]] = cid
    async with get_session_factory()() as s:
        for g in groups:
            row = await s.get(AitTestRow, key_to_id[g["group_key"]])
            if row is not None and row.origin == "proposed":
                row.depends_on_json = [key_to_id[k] for k in g["depends_on"] if k in key_to_id]
        await s.commit()
    if not order_set:
        cs, _ = await load(study_id)
        ordered = sorted(cs, key=cp.order_key)
        async with get_session_factory()() as s:
            for i, c in enumerate(ordered, start=1):
                row = await s.get(AitTestRow, c["id"])
                if row is not None:
                    row.order = i
            await s.commit()
    return {"created": made, "grouped": sum(len(g["entry_ids"]) for g in groups)}
