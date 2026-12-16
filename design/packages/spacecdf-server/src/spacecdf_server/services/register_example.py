"""SpaceCDF — the EOSAT-1 worked example as a parameter-register history (December 2026).

``configs/examples/eosat1_register.yaml`` enters the worked example's study in stages (the
mission definition, then one subsystem at a time) and names, per stage, the requests for change
the team raised and the baselines it passed. :func:`build` replays it into a new study through
the ordinary routes of the application, sampling the register after every stage at the stage's
date, so the history the register page shows is what SpaceCDF computed at each stage. Nothing in
the history is typed as a result; what is typed (dates, three figures of the worked example) is
listed at the head of the YAML with its source.

    python scripts/seed_register_example.py            # into the database DATABASE_URL names

The baselines of the example are register markers only (``example-mdr`` …): the study's gates
are not passed for it, so its Gates view stays as a new study's.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from . import parameter_register as reg

logger = logging.getLogger(__name__)

SCHEMA = "spacecdf.register_example/1"


def story_path() -> Path:
    from .rule_config import _find_configs_dir
    return _find_configs_dir() / "examples" / "eosat1_register.yaml"


def load_story(path: Path | None = None) -> dict[str, Any]:
    doc = yaml.safe_load((path or story_path()).read_text(encoding="utf-8")) or {}
    if doc.get("schema") != SCHEMA:
        raise ValueError(f"{path or story_path()}: schema is {doc.get('schema')!r}, expected {SCHEMA!r}")
    return doc


def product_tree(story: dict[str, Any]) -> list[dict[str, Any]]:
    """The product tree the story enters, in order (to compare with the worked example's study)."""
    out = []
    for st in story.get("stages") or []:
        for sub in st.get("add") or []:
            out.append({"subsystem": sub["subsystem"], "domain": sub["domain"],
                        "parts": [{"name": p["name"], "kb": p.get("kb"), "quantity": p.get("quantity", 1),
                                   **({"overrides": p["overrides"]} if p.get("overrides") else {})}
                                  for p in sub.get("parts") or []]})
    return out


def _when(text: str) -> datetime:
    return datetime.fromisoformat(str(text).replace("Z", "+00:00")).astimezone(timezone.utc)


def _ctx(study_id: str, state: dict[str, Any], people: dict[str, str], seat: str):
    """A seat of the example team: a person named after the seat (the worked example signs by seat)."""
    from ..seats.identity import Person
    from ..seats.roles import slug
    from ..seats.service import SeatCtx
    name = people.get(seat) or seat
    return SeatCtx(study_id=study_id, person=Person(id=f"name:{slug(name)}", name=name, verified=False),
                   state=state, held=[seat], active=seat, instructor=False)


async def _stamp_request(request_id: str, raised: datetime, decided: datetime | None) -> None:
    """Give a request and its decision-log entries the dates of the stage they belong to."""
    from sqlalchemy import select

    from ..db.engine import get_session_factory
    from ..db.models import DecisionLogRow, PendingChangeRow
    from ..seats import store
    iso = raised.isoformat()
    async with get_session_factory()() as s:
        r = await s.get(PendingChangeRow, request_id)
        if r is not None:
            r.created_at = raised.replace(tzinfo=None)
            if decided is not None and r.reviewed_at is not None:
                r.reviewed_at = decided.replace(tzinfo=None)
            r.comments_json = [dict(c, at=iso) for c in (r.comments_json or [])]
        for ref, when in ((f"proposal:{request_id}", raised), (f"review:{request_id}", decided or raised)):
            for d in (await s.execute(select(DecisionLogRow).where(DecisionLogRow.source_ref == ref))).scalars().all():
                d.ts = when.replace(tzinfo=None)
        await s.commit()
    store._pending_mem.pop(request_id, None)                # read it again from the database


async def build(*, story: dict[str, Any] | None = None, client: Any = None) -> dict[str, Any]:
    """Create the example study and replay the story into it. Returns ``{study_id, stages,
    samples, requests}``. ``client``: an ``httpx.AsyncClient`` bound to the application (tests);
    by default one is made on the application in this process."""
    story = story or load_story()
    if client is None:
        from httpx import ASGITransport, AsyncClient

        from ..app import app
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://register-example") as c:
            return await build(story=story, client=c)

    from spacecdf_common.models.study import MissionRequirements

    from ..seats import store
    from .rule_config import _find_configs_dir

    async def post(url: str, body: dict[str, Any]) -> dict[str, Any]:
        r = await client.post(url, json=body)
        if r.status_code not in (200, 201):
            raise RuntimeError(f"{url}: HTTP {r.status_code} {r.text[:300]}")
        return r.json()

    meta = story["study"]
    tpl = yaml.safe_load((_find_configs_dir() / "templates" / f"{meta['template']}.yaml").read_text(encoding="utf-8"))
    req = MissionRequirements.model_validate(tpl["requirements"])
    req.name = meta["name"]
    people = dict(story.get("people") or {})
    stages = story.get("stages") or []
    first = _when(stages[0]["at"])
    token = reg._clock.set(first)
    out: dict[str, Any] = {"stages": [], "samples": 0, "requests": []}
    try:
        sid = (await post("/api/studies/", {"requirements": req.model_dump(mode="json")}))["id"]
        out["study_id"] = sid
        state = await store.get_team(sid)
        spacecraft: dict[str, Any] | None = None
        for st in stages:
            when = _when(st["at"])
            reg._clock.set(when)
            actor = _ctx(sid, state, people, st.get("by") or "systems_engineer")
            if st.get("skeleton"):
                mission = await post(f"/api/elements/?study_id={sid}", {"name": "Mission", "element_type": "mission"})
                space = await post(f"/api/elements/?study_id={sid}", {"name": "Space Segment", "element_type": "segment",
                                                                      "parent_id": mission["id"], "segment": "space"})
                await post(f"/api/elements/?study_id={sid}", {"name": "Ground Segment", "element_type": "segment",
                                                              "parent_id": mission["id"], "segment": "ground"})
                spacecraft = await post(f"/api/elements/?study_id={sid}", {"name": "Spacecraft", "element_type": "system",
                                                                           "parent_id": space["id"]})
            for sub in st.get("add") or []:
                if spacecraft is None:
                    raise RuntimeError(f"stage {st['id']}: add the skeleton before a subsystem")
                node = await post(f"/api/elements/?study_id={sid}", {
                    "name": sub["subsystem"], "element_type": "subsystem", "parent_id": spacecraft["id"],
                    "subsystem_domain": sub["domain"]})
                for p in sub.get("parts") or []:
                    body = {"name": p["name"], "element_type": "component", "parent_id": node["id"],
                            "subsystem_domain": sub["domain"], "quantity": p.get("quantity", 1), **(p.get("overrides") or {})}
                    if p.get("kb"):
                        body["kb_component_id"] = p["kb"]
                    await post(f"/api/elements/?study_id={sid}", body)
            # what the design gives at this stage, then the values the stage types
            new = await reg.sample(sid, cause="seed", person=actor.person, seat=actor.active or "",
                                   note=(st.get("title") or {}).get("en") or st["id"], ts=when)
            for t in st.get("typed") or []:
                who = _ctx(sid, state, people, t.get("by") or "systems_engineer")
                got = await reg.apply_value(sid, t["key"], t["value"], cause="seed", person=who.person,
                                            seat=who.active or "", note=t.get("note") or "", ts=when)
                new += got["samples"]
            for rq in st.get("requests") or []:
                raiser = _ctx(sid, state, people, rq["raised_by"])
                pc = await reg.raise_request(raiser, rq["key"], rq["value"], rq["reason"])
                if rq.get("agree"):
                    a = rq["agree"]
                    await reg.agree_request(_ctx(sid, state, people, a["by"]), pc["id"], a.get("decision") or "agree",
                                            a.get("note") or "")
                final = None
                if rq.get("decide"):
                    d = rq["decide"]
                    res = await reg.decide_request(_ctx(sid, state, people, d["by"]), pc["id"], d["decision"], d["reason"])
                    final = res["request"]["status"]
                    new += res.get("applied", {}).get("samples", []) if res.get("applied") else []
                await _stamp_request(pc["id"], when, when if rq.get("decide") else None)
                out["requests"].append({"id": pc["id"], "key": rq["key"], "status": final or "pending"})
            if st.get("baseline"):
                await reg.mark_baseline(sid, st["baseline"], f"example-{st['baseline']}",
                                        by=people.get("team_leader") or "", ts=when)
            out["stages"].append({"id": st["id"], "at": when.isoformat(), "recorded": len(new)})
            out["samples"] += len(new)
    finally:
        reg._clock.reset(token)
    return out


__all__ = ["SCHEMA", "build", "load_story", "product_tree", "story_path"]
