"""SpaceCDF — Study Management API.

CRUD operations for design studies. Accepts full V-model data:
MissionNeed + ConOps + requirements. Auto-generates functional
decomposition and default ConOps modes when mission need is provided.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from spacecdf_common.models.study import Study, MissionRequirements
from spacecdf_common.models.mission_need import MissionNeed
from spacecdf_common.models.conops import ConceptOfOperations, OperationalMode, MissionPhase, ModeType, MissionPhaseType
from spacecdf_common.models.functions import FunctionalDecomposition, generate_starter_decomposition
from spacecdf_common.models.interfaces import generate_standard_interface_matrix
from ..db.study_repo import db_save_study, db_delete_study, db_load_all_studies

import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Write-through cache — primary read path (fast), backed by DB
_studies: dict[str, Study] = {}


async def init_study_cache() -> None:
    """Load all persisted studies from DB into the in-memory cache."""
    loaded = await db_load_all_studies()
    _studies.update(loaded)
    logger.info("Study cache initialized with %d studies", len(_studies))


class CreateStudyRequest(BaseModel):
    """Accepts full V-model input: requirements + optional mission need."""
    requirements: MissionRequirements
    mission_need: dict[str, Any] | None = None
    # SpaceCDF seats (WP9): team size → seat preset ("4", "6", "9"; None/"solo" = no seats)
    # and the optional seats (propulsion_engineer, cost_engineer).
    team_size: str | int | None = None
    optional_seats: list[str] = Field(default_factory=list)
    # WP6: why the team chose the spacecraft type, orbit type and launch option on the
    # create-mission page ({key: rationale}); logged with the three choices as decisions
    choice_rationale: dict[str, str] = Field(default_factory=dict)
    # Ruling 9 (15 December 2026): "measured" makes the thermal models of this study default to the
    # measured board-to-structure conductance, with the warning. The create-mission page sends it
    # for a new design; absent, the study keeps the earlier defaults (existing studies, fixtures).
    thermal_defaults: str | None = None
    choice_ai_use: str = Field(default="", max_length=2000)


@router.get("/")
async def list_studies() -> list[dict]:
    """List all studies."""
    return [
        {"id": s.id, "name": s.name, "phase": s.phase.value, "created": s.created.isoformat()}
        for s in _studies.values()
    ]


@router.post("/")
async def create_study(req: CreateStudyRequest, request: Request) -> dict:
    """Create a new design study from mission requirements + optional mission need.

    When mission_need is provided, auto-generates:
    - Default ConOps modes (safe, nominal, downlink, eclipse)
    - Functional decomposition from objectives
    - Standard interface matrix
    """
    requirements = req.requirements
    if requirements.launch_option:
        # WP6: a launch option from configs/mission_choices.yaml; the free-text vehicle follows it
        from ..services import mission_choices as mc
        opt = mc.option("launch_option", requirements.launch_option)
        if opt is None:
            raise HTTPException(422, f"unknown launch option {requirements.launch_option!r}")
        if not requirements.launch_vehicle:
            requirements = requirements.model_copy(update={"launch_vehicle": opt.get("vehicle")})

    # Parse mission need if provided
    mission_need = MissionNeed()
    if req.mission_need:
        try:
            mission_need = MissionNeed(**req.mission_need)
        except Exception as exc:
            # Do not fail study creation, but say so: a dropped mission_need
            # shows up downstream as "0 objectives" in the traceability tree.
            logger.warning("mission_need rejected, study created without it: %s", exc)
            mission_need = MissionNeed()

    # Auto-generate ConOps with default modes from requirements
    conops = _generate_default_conops(requirements)

    # Auto-generate functional decomposition from objectives
    func_decomp = FunctionalDecomposition()
    if mission_need.objectives:
        obj_dicts = [o.model_dump() for o in mission_need.objectives]
        func_decomp = generate_starter_decomposition(obj_dicts)

    # Auto-generate interface matrix
    interface_matrix = generate_standard_interface_matrix()

    study = Study(
        id=str(uuid.uuid4())[:8],
        name=requirements.name,
        mission_need=mission_need,
        conops=conops,
        functional_decomposition=func_decomp,
        interface_matrix=interface_matrix,
        requirements=requirements,
        created=datetime.now(timezone.utc),
    )
    if req.thermal_defaults:
        from spacecdf_common.physics import thermal_defaults as _td
        if _td.normalise(req.thermal_defaults) is None:
            raise HTTPException(422, f"thermal_defaults must be one of {list(_td.PROFILES)}")
        study.margin_policy[_td.STUDY_KEY] = _td.normalise(req.thermal_defaults)
    _studies[study.id] = study

    # Persist to DB (fire-and-forget — errors logged, never crash the API)
    try:
        await db_save_study(study)
    except Exception:
        logger.exception("Failed to persist study %s to DB", study.id)

    team_preset = None
    if req.team_size not in (None, "", "solo", 0, "0"):
        from ..seats import service as seat_service, store as seat_store
        from ..seats.identity import person as person_of
        state = seat_store.default_state()
        try:
            seat_service.apply_preset(state, str(req.team_size), req.optional_seats)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        creator = person_of(request) if request is not None else None
        if creator is not None and not creator.anonymous:
            state["owner"] = {"person_id": creator.id, "name": creator.name, "at": seat_store.now_iso()}
        await seat_store.save_team(study.id, state)
        await seat_store.log_event(study.id, "", person_of(request) if request is not None else None,
                                   "preset", str(state["preset"]),
                                   {"optional": state["optional"], "at_creation": True})
        team_preset = state["preset"]

    # WP6: the three early choices made on the create-mission page are the first decisions
    try:
        from ..seats.identity import person as person_of_req
        from ..services import mission_choices as mc
        creator = person_of_req(request)
        if not creator.anonymous:
            after = mc.snapshot(study.requirements)
            for key in mc.KEYS:
                if after.get(key) in (None, ""):
                    continue
                await mc.record_changes(study.id, {key: None}, {key: after[key]}, person=creator, seat_id="",
                                        rationale=str(req.choice_rationale.get(key, ""))[:4000],
                                        ai_use=req.choice_ai_use, source="create_mission")
    except Exception:  # noqa: BLE001
        logger.warning("create-mission choices not logged for %s", study.id, exc_info=True)

    return {
        "id": study.id,
        "team_preset": team_preset,
        "name": study.name,
        "phase": study.phase.value,
        "mission_need_populated": bool(mission_need.problem_statement),
        "conops_modes": len(conops.modes),
        "functions": len(func_decomp.functions),
        "interfaces": len(interface_matrix.subsystem_interfaces),
    }


def _generate_default_conops(req: MissionRequirements) -> ConceptOfOperations:
    """Generate default ConOps modes from mission requirements.

    Every spacecraft needs at least: safe, nominal, downlink, eclipse modes.
    Power/pointing profiles are estimated from the requirements.
    """
    # Estimate platform power
    payload_power = sum(p.power_w for p in req.payloads) if req.payloads else 30
    payload_duty = max((p.duty_cycle_percent for p in req.payloads), default=25) / 100
    pointing = min((p.pointing_accuracy_deg for p in req.payloads), default=1.0)
    platform_power = 15 if req.spacecraft_class == "nano" else (25 if req.spacecraft_class == "micro" else 40)

    modes = [
        OperationalMode(
            id="safe", name="Safe Mode", mode_type=ModeType.SAFE,
            power_w=platform_power * 0.6 + 10,  # Reduced bus + heaters
            payload_active=False, payload_power_w=0,
            platform_power_w=platform_power * 0.6, heater_power_w=10,
            pointing_requirement_deg=5.0, sun_illuminated=False,
            is_critical=True, autonomous=True,
            description="Minimum power survival mode. Entered on any anomaly.",
        ),
        OperationalMode(
            id="nominal", name="Nominal Science", mode_type=ModeType.NOMINAL_SCIENCE,
            power_w=platform_power + payload_power * payload_duty,
            payload_active=True, payload_power_w=payload_power,
            platform_power_w=platform_power, heater_power_w=0,
            pointing_requirement_deg=pointing, sun_illuminated=True,
            duty_cycle_percent=payload_duty * 100,
            description="Primary science/payload operations during sunlight.",
        ),
        OperationalMode(
            id="downlink", name="Downlink", mode_type=ModeType.DOWNLINK,
            power_w=platform_power + 15,  # TX power
            payload_active=False, payload_power_w=0,
            platform_power_w=platform_power + 15, heater_power_w=0,
            pointing_requirement_deg=2.0, sun_illuminated=True,
            data_downlink_active=True, requires_ground_contact=True,
            description="Ground station pass — telemetry and data downlink.",
        ),
        OperationalMode(
            id="eclipse", name="Eclipse", mode_type=ModeType.ECLIPSE,
            power_w=platform_power * 0.8 + 5,  # Reduced + heaters
            payload_active=False, payload_power_w=0,
            platform_power_w=platform_power * 0.8, heater_power_w=5,
            pointing_requirement_deg=5.0, sun_illuminated=False,
            description="Eclipse cruise — battery powered, heaters on.",
        ),
    ]

    phases = [
        MissionPhase(id="leop", name="LEOP", phase_type=MissionPhaseType.LEOP,
                     duration_days=3, modes=["safe"], primary_mode="safe"),
        MissionPhase(id="commissioning", name="Commissioning", phase_type=MissionPhaseType.COMMISSIONING,
                     duration_days=30, modes=["safe", "nominal", "downlink"], primary_mode="nominal"),
        MissionPhase(id="nominal", name="Nominal Operations", phase_type=MissionPhaseType.NOMINAL,
                     duration_days=int(req.design_lifetime_years * 365 * 0.8),
                     modes=["nominal", "downlink", "eclipse"], primary_mode="nominal"),
        MissionPhase(id="disposal", name="Disposal", phase_type=MissionPhaseType.DISPOSAL,
                     duration_days=14, modes=["safe"], primary_mode="safe"),
    ]

    return ConceptOfOperations(modes=modes, phases=phases)


@router.get("/{study_id}")
async def get_study(study_id: str) -> Study:
    """Get a study by ID."""
    study = _studies.get(study_id)
    if not study:
        raise HTTPException(status_code=404, detail=f"Study {study_id} not found")
    return study


@router.patch("/{study_id}/mission")
async def update_mission(study_id: str, body: dict[str, Any], request: Request) -> dict:
    """Edit the mission definition after creation (Nov 2026): mission need, orbit, payloads,
    class, lifetime, launch / disposal, link, ground-station names. Validated as a whole
    (422 and nothing changed on error); every analysis run made with the old values comes
    back ``stale`` (the analyses' inputs hash covers the mission definition).
    Body: ``services.mission_definition.MissionPatch``."""
    from pydantic import ValidationError
    from ..services.mission_definition import MissionPatch, apply_mission_patch

    study = _studies.get(study_id)
    if not study:
        raise HTTPException(status_code=404, detail=f"Study {study_id} not found")
    try:
        patch = MissionPatch(**body)
    except ValidationError as exc:
        raise HTTPException(422, detail=[{"loc": e.get("loc"), "msg": e.get("msg")} for e in exc.errors()]) from exc
    from ..services import mission_choices as mc
    from ..services import parameter_register as reg
    # After the first saved baseline a change of a registered value goes through a register request
    # (owner decision, 16 Dec 2026). The patch is tried on a copy to see what it would change.
    trial = study.model_copy(deep=True)
    try:
        apply_mission_patch(trial, patch)
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    registered = reg.mission_changes(reg.mission_values(study.requirements), reg.mission_values(trial.requirements))
    if registered:
        try:
            from ..seats.service import seat_ctx
            block = await reg.direct_edit_block(await seat_ctx(request, study_id), study_id, registered)
        except HTTPException:
            raise
        except Exception:  # noqa: BLE001 — seats unavailable: behave as before
            logger.warning("register gate not evaluated for %s", study_id, exc_info=True)
            block = None
        if block:
            raise HTTPException(409, detail=block)
    choices_before = mc.snapshot(study.requirements)
    try:
        changed, warnings = apply_mission_patch(study, patch)
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    choices_after = mc.snapshot(study.requirements)
    if choices_before != choices_after:
        # WP6: one source of truth; every change of the three early choices is a decision
        try:
            from ..seats.service import seat_ctx
            ctx = await seat_ctx(request, study_id)
            await mc.record_changes(study_id, choices_before, choices_after, person=ctx.person,
                                    seat_id=ctx.active or ("instructor" if ctx.instructor else ""),
                                    rationale=str(getattr(request.state, "choice_rationale", "") or ""),
                                    ai_use=str(getattr(request.state, "choice_ai_use", "") or ""),
                                    source=request.url.path)
        except Exception:  # noqa: BLE001 — the change stands even if the log write fails
            logger.warning("mission choice change not logged for %s", study_id, exc_info=True)
    if changed:
        try:
            await db_save_study(study)
        except Exception:
            logger.exception("Failed to persist study %s to DB", study_id)
    stale: list[str] = []
    try:
        from ..services.analysis_results import list_analyses
        stale = [r["analysis"] for r in await list_analyses(study_id) if r.get("stale")]
    except Exception:  # noqa: BLE001 — informational only
        logger.debug("stale analyses unavailable for %s", study_id, exc_info=True)
    if changed:
        from ._arcadia_events import broadcast_mutation
        await broadcast_mutation(study_id, "mission_updated", "study", study_id,
                                 {"changed": changed, "stale_analyses": stale})
    return {"id": study_id, "changed": changed, "warnings": warnings, "stale_analyses": stale,
            "requirements": study.requirements.model_dump(mode="json"),
            "mission_need": study.mission_need.model_dump(mode="json")}


@router.delete("/{study_id}")
async def delete_study(study_id: str, request: Request) -> dict:
    """Delete a study. Only the instructor (WP9; open on a laptop until someone is instructor)."""
    if study_id not in _studies:
        raise HTTPException(status_code=404, detail=f"Study {study_id} not found")
    from ..seats import service as seat_service, store as seat_store
    from ..seats.identity import person as person_of
    await seat_service.require_study_delete(request)
    await seat_store.log_event(study_id, "instructor", person_of(request), "delete_study", _studies[study_id].name)
    await seat_store.drop_team(study_id)
    # Remove from DB first, then cache
    try:
        await db_delete_study(study_id)
    except Exception:
        logger.exception("Failed to delete study %s from DB", study_id)
    del _studies[study_id]
    return {"deleted": study_id}


def get_study_store() -> dict[str, Study]:
    """Access the study store (for use by other routers)."""
    return _studies
