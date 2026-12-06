"""Build the EOSAT-1 study in SpaceCDF, headless, and export what the tools read.

    python tools/missions/_build/spacecdf_eosat1.py OUT_DIR

Follows design/tests/test_api/test_sim_export.py (the EOSAT-1 round trip): a throw-away
SQLite database, the 6u_eo_cubesat template's mission requirements, an EOSAT-like product
tree from knowledge-base parts, three ground stations, the read-only EOSAT-1 CDR import.
Writes OUT_DIR/study.yaml (what was entered), rollup.json, rtm.csv, requirements.csv,
sim_config/ (the simulator-layout directory) and readiness.json. Nothing is written
outside OUT_DIR and a temporary directory.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import yaml

REPO = Path(__file__).resolve().parents[3]
os.environ.setdefault("SPACECDF_AUTO_PROPOSE", "0")
os.environ.setdefault("SPACECDF_AUTO_IRD", "0")

TREE = [
    ("Structure", "structure", [("Structure 6U", "struct-isis-6u", 1, {})]),
    ("EPS", "power", [
        ("EPS PCDU", "eps-gom-nanopow-p60", 1, {"power_avg_w": 3.0}),
        ("Battery", "bat-gom-nanopow-bp8", 1, {}),
        ("Body solar cells", None, 1, {"performance": {
            "face_areas_m2": {"px": 0.06, "mx": 0.06, "py": 0.03, "my": 0.03, "pz": 0.018, "mz": 0.0},
            "cell_efficiency_percent": 29.5, "cell_type": "triple_junction_gaas",
            "deployment": "body_mounted"}}),
        ("Solar wing", None, 2, {"performance": {"area_m2": 0.12, "deployment": "deployable"}}),
        ("Solar array drive", None, 1, {"power_avg_w": 0.0}),
    ]),
    ("AOCS", "aocs", [
        ("Reaction wheel", "rw-cubespace-cubewheel-medium", 4, {"power_avg_w": 0.5}),
        ("Star tracker", "st-berlin-space-nst1", 2, {}),
        ("Magnetorquer", "mtq-newspace-nctr-m012", 1, {}),
        ("GNSS receiver", "gps-skyfox-picostar", 1, {}),
    ]),
    ("Communications", "ttc", [
        ("S-band transceiver", "txr-endurosat-sband", 1, {"power_avg_w": 5.0, "power_peak_w": 11.0}),
        ("S-band patch", "ant-endurosat-sband-patch", 1, {})]),
    ("On-Board Computer", "obc", [("OBC", "obc-gom-nanomind-a3200", 1, {"power_avg_w": 3.0})]),
    ("Payload", "payload", [("Imager", "pl-imager-2u-eosat", 1, {"power_avg_w": 2.4, "power_peak_w": 5.5})]),
    ("Thermal", "thermal", [("Battery heater", "th-heater-kapton-05", 1, {"power_avg_w": 8.0})]),
    ("Propulsion", "propulsion", [("Iodine ion thruster", "thr-thrustme-npt30-1u", 1, {})]),
]
NEED = {
    "problem_statement": "Coastal agencies lack frequent multispectral ocean-colour imagery to follow surface "
                         "currents and blooms between the passes of the large missions.",
    "operational_context": "One 6U spacecraft in a 513 km Sun-synchronous orbit (LTAN 10:00), operated by a "
                           "student team from one control room through Svalbard, Troll and Inuvik.",
    "objectives": [
        {"id": "OBJ-1", "text": "Image coastal waters in four bands (443, 560, 665, 865 nm).", "priority": "primary",
         "type": "performance", "measurable_criterion": "Ground sample distance <= 10 m at nadir, SNR >= 100 at 443 nm"},
        {"id": "OBJ-2", "text": "Deliver the images of a day to the ground within 24 h.", "priority": "primary",
         "type": "timeliness", "measurable_criterion": ">= 2 GB per day downlinked"},
        {"id": "OBJ-3", "text": "Operate for 3 years.", "priority": "primary", "type": "performance",
         "measurable_criterion": "Design life 3 years with end-of-life power balance positive"},
        {"id": "OBJ-4", "text": "Leave orbit within 5 years of the end of the mission.", "priority": "constraint",
         "type": "sustainability", "measurable_criterion": "Residual lifetime <= 5 years after disposal"},
    ],
    "success_criteria": ["One year of four-band imagery of the reference coastal sites delivered",
                         "Disposal manoeuvres completed and passivation confirmed"],
}
STATIONS = ("svalbard", "troll", "inuvik")


async def build(out: Path, tmp: Path) -> dict:
    from httpx import ASGITransport, AsyncClient
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from spacecdf_common.models.study import MissionRequirements, Study
    from spacecdf_server.db import engine as engine_mod
    from spacecdf_server.db.migrate import ensure_schema_upgrades
    from spacecdf_server.db.models import Base, StudyRow

    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp}/study.db", echo=False)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await ensure_schema_upgrades(engine)
    notes: list[str] = []
    with patch.object(engine_mod, "_engine", engine), patch.object(engine_mod, "_session_factory", factory):
        from spacecdf_server.app import app
        from spacecdf_server.routers.studies import get_study_store
        sid = "eosat1-thread"
        async with factory() as s:
            s.add(StudyRow(id=sid, name="EOSAT-1", meta_json={}))
            await s.commit()
        tpl = yaml.safe_load((REPO / "design/configs/templates/6u_eo_cubesat.yaml").read_text(encoding="utf-8"))
        req = MissionRequirements.model_validate(tpl["requirements"])
        req.name = "EOSAT-1"
        study = Study(id=sid, name="EOSAT-1")
        study.requirements = req
        from spacecdf_common.models.mission_need import Objective
        study.mission_need.problem_statement = NEED["problem_statement"]
        study.mission_need.operational_context = NEED["operational_context"]
        study.mission_need.objectives = [Objective(**o) for o in NEED["objectives"]]
        study.mission_need.success_criteria = NEED["success_criteria"]
        get_study_store()[sid] = study
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            async def post(url, body=None):
                r = await c.post(url, json=body if body is not None else {})
                if r.status_code not in (200, 201):
                    raise RuntimeError(f"{url}: {r.status_code} {r.text[:300]}")
                return r.json()

            async def el(**b):
                return await post(f"/api/elements/?study_id={sid}", b)

            mission = await el(name="Mission", element_type="mission")
            space = await el(name="Space Segment", element_type="segment", parent_id=mission["id"], segment="space")
            await el(name="Ground Segment", element_type="segment", parent_id=mission["id"], segment="ground")
            sc = await el(name="Spacecraft", element_type="system", parent_id=space["id"])
            for sname, dom, parts in TREE:
                sub = await el(name=sname, element_type="subsystem", parent_id=sc["id"], subsystem_domain=dom)
                for name, kb, q, extra in parts:
                    body = {"name": name, "element_type": "component", "parent_id": sub["id"],
                            "subsystem_domain": dom, "quantity": q, **extra}
                    if kb:
                        body["kb_component_id"] = kb
                    await el(**body)
            for gs in STATIONS:
                await post(f"/api/studies/{sid}/ground-stations", {"kb_station_id": gs})
            imp = await post(f"/api/studies/{sid}/cdr/import/eosat1", {})
            notes.append(f"CDR import: dataset {imp.get('dataset')}, {imp.get('imported')} rows")

            out.mkdir(parents=True, exist_ok=True)
            # requirements: SpaceCDF suggests them from the mission requirements; the team accepts
            r = await c.get(f"/api/lifecycle/requirements/generate/{sid}")
            sugg = r.json().get("suggestions", []) if r.status_code == 200 else []
            accepted = 0
            for i, sg in enumerate(sugg, 1):
                body = {"id": sg.get("id") or f"SYS-{i:03d}", "study_id": sid, "level": "system",
                        "text": sg["text"], "rationale": sg.get("rationale") or "",
                        "verification_method": sg.get("verification_method") or "analysis"}
                rr = await c.post("/api/requirements/", json=body)
                accepted += rr.status_code == 200
                if rr.status_code != 200 and i == 1:
                    notes.append(f"requirement create: HTTP {rr.status_code} {rr.text[:200]}")
            notes.append(f"requirements: {len(sugg)} suggested by SpaceCDF, {accepted} accepted")
            try:                                   # the verification plan gives the RTM its rows
                vv = await c.post(f"/api/studies/{sid}/analyses/vv/run", json={})
                notes.append(f"verification plan (analyses/vv/run): HTTP {vv.status_code}")
            except Exception as exc:  # noqa: BLE001
                notes.append(f"verification plan: {type(exc).__name__}: {str(exc)[:160]}")
            got = {}
            for name, url in (("rollup.json", f"/api/studies/{sid}/rollup"),
                              ("rollup_pdr.json", f"/api/studies/{sid}/rollup?gate=pdr"),
                              ("rtm.csv", f"/api/studies/{sid}/export/rtm.csv"),
                              ("requirements.json", f"/api/requirements/tree?study_id={sid}"),
                              ("readiness.json", f"/api/studies/{sid}/export/sim-config")):
                try:
                    r = await c.get(url)
                except Exception as exc:  # noqa: BLE001  (an export that needs a missing package)
                    notes.append(f"{url}: {type(exc).__name__}: {str(exc)[:200]}")
                    continue
                got[name] = r.status_code
                if r.status_code == 200:
                    data = r.content
                    if name.endswith(".json"):
                        data = (json.dumps(r.json(), indent=1, ensure_ascii=False, default=str) + "\n").encode()
                    (out / name).write_bytes(data)
                else:
                    notes.append(f"{url}: HTTP {r.status_code} {r.text[:200]}")
            from spacecdf_server.services.sim_export import builder, facts, template_dir, validate
            ex = builder.build(await facts.gather(sid), template_dir())
            ex.write(out / "sim_config")
            v = validate.validate_dir(out / "sim_config", template_dir())
            notes.append(f"sim-config validation: available {v.get('available')}, errors {len(v.get('errors') or [])}")
            (out / "study.yaml").write_text(yaml.safe_dump({
                "schema": "c2o.spacecdf.study/1", "title": "EOSAT-1 study as entered in SpaceCDF",
                "template": "6u_eo_cubesat", "mission_need": NEED, "requirements": json.loads(req.model_dump_json()),
                "product_tree": [{"subsystem": s, "domain": d,
                                  "parts": [{"name": n, "kb": k, "quantity": q, **({"overrides": e} if e else {})}
                                            for n, k, q, e in parts]} for s, d, parts in TREE],
                "ground_stations": list(STATIONS), "cdr_database": "EOSAT-1 reference import (read only)"},
                sort_keys=False, allow_unicode=True), encoding="utf-8")
            return {"exports": got, "notes": notes}
    await engine.dispose()


def main(argv):
    out = Path(argv[0]).resolve()
    with tempfile.TemporaryDirectory(prefix="c2o-scdf-") as tmp:
        os.environ.setdefault("SMO_DUMP_DIR", str(Path(tmp) / "dumps"))
        os.environ.setdefault("SMO_AUTO_SNAPSHOT_DIR", str(Path(tmp) / "snaps"))
        res = asyncio.run(build(out, Path(tmp)))
    (out / "build_notes.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
