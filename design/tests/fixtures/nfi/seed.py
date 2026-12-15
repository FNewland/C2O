"""Staged API seed of the Northern Fire and Ice teaching mission (W0.4).

Builds the study through the public HTTP API only, so the same code runs on the in-process test
client (``httpx.AsyncClient`` over ``ASGITransport``) and against a running server (videos,
screenshots, the textbook number extractor)::

    from tests.fixtures.nfi.seed import seed_nfi
    s = await seed_nfi(client, "S2")      # -> NfiSeed(study_id, elements, requirements, modes, report)

Stages (VIDEO_REVIEW §2.4; each includes the previous one):

=====  ==========================================================================================
S0     the study, created solo (no seats) with the full mission definition and mission need
       (``mission.yaml``: what the wizard plus the mission editor produce)
S1     + product tree (mission, segments, spacecraft, 8 subsystems, 4 ground stations, mission
       control, launch segment) + the objective requirements OBJ-* and the mission-level rows
S2     + equipment (``equipment.yaml``: mass, ON power, quantity, TRL, maturity category, KB id)
       + modes (template patched to ``modes.yaml``, Night SWIR and Sail deploy added, shares of
       orbit, the mode x unit power matrix, the extra transitions) + links, electrical and data
       proposed and accepted
S3     + every requirement of ``requirements.yaml`` (v2: 302) + the risk register (``risks.yaml``)
S4     + CDR design model proposed and accepted, stack auto-placed and approved, analyses run
       (V&V, mission simulation, ground segment, physics); AIT model philosophy and test matrix,
       schedule settings (launch provided), milestones and WBS; the design loop re-run on the placed
       stack before the analyses and the link cases' earth-station values in the licensing
       record (wave 2, agent D)
=====  ==========================================================================================

Known gaps, each owned by a later work package (the seed grows with them):

* requirement levels ``stakeholder``/``segment``/``interface`` are posted as ``tool_level`` (W2.01);
  extra parents/objectives (``derives``/``traces``), priority, category, unit and source are not
  stored (W2.02/W2.03); requirements are created one by one, not by the bulk import (W2.04);
* housekeeping SIDs (``hk_sids.yaml``) are loaded at the end of S4 (W3: the rule-proposed SIDs are
  rejected, the baseline SIDs with their per-mode intervals, stores, profiles, service reports,
  framing and payload products are entered as user rows);
* W1.03 (end of S2): the "Sail deploy / end of life" mode is the template's disposal mode (kind
  ``disposal``), so the drag sail is powered there only;

Loaded by agent D (wave 1), each at the end of its stage: S0 the mission-need fields (success
criteria, alternative types; W1.06); S2 the mission phases from ``modes.yaml`` (W7.01) and the
eight link cases of NUMBERS.yaml ``links`` with the design cases applied (W4.04); S3 every trade of
``trades.yaml`` with its pairwise weights, links to requirements, risks and elements, the decision
and decision record of each (W6), the design loop (wave 2: MDR-EC-07 reads its results) and the MDR
review record: three RIDs and the chair's decision (W4.08).

The seed never writes a person's or an institution's name; the YAML files are the frozen
teaching baseline (``NUMBERS.yaml`` wins over every other file).

Wave 3, step 0 (v2 baseline, ``/home/claude/nfi/v2``): the requirements are imported by their own
``level`` (mission 68, segment 40, system 67, subsystem 115, interface 12) with the v2 fields; the
maturity classes of ``budgets.yaml`` (``mass.items``, ``power.units``) are laid over the equipment
by item name; the study holds the 20 % system margin through PDR (``budgets.yaml``
``margin_policy.adopted``). ``seed_nfi(client, stage, recording=True)`` (``python -m
tests.fixtures.nfi --recording``) builds the walkthrough's seed: the Licensing tab, the
allocation ledger and the negotiation records are left empty because they are filled on camera
(PI ruling); the tests and the example project use the full seed.

Named step functions of the wave-3 agents (each fills only its own; append-only inside a step,
never reorder; W0_SEAMS §9): S0 ``_s0_stakeholders`` (S); S1 ``_s1_functions``, ``_s1_bindings``
(R); S2 ``_s2_allocations`` (A), ``_s2_readiness`` (L), ``_s2_conops_scenarios`` (D); S3
``_s3_trades``, ``_s3_risks``, ``_s3_open_items`` (D), ``_s3_changes`` (L), ``_s3_validation``,
``_s3_assumptions`` (S), ``_s3_negotiations`` (H); S4 ``_s4_ait_v2`` (A), ``_s4_verification``
(verification planning, winter 2027: one person's entry per requirement from ``vv_plan.yaml``
``matrix``, each in the campaign of its event, and the model philosophy recorded with its reason,
so the PDR checklist lines PDR-EC-09 and PDR-EC-10 read what the plan decided).
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
STAGES = ("S0", "S1", "S2", "S3", "S4")

#: maturity of equipment.yaml -> margin_policy category (A/B 5 %, C 10 %, D 20 %)
MATURITY_CATEGORY = {"OTS": "A", "MOD": "C", "NEW": "D"}
#: v2 maturity percentage of budgets.yaml (mass.items, power.units) -> margin_policy category
MATURITY_PCT_CATEGORY = {5: "A", 10: "C", 20: "D"}

#: v2 element ids (functions.yaml ``elements``, requirements.yaml ``allocation``) -> the name of
#: the element the seed creates (S1). GS, OPS, SCI and SCT have no element of their own in the
#: tool: the four stations are ground-station records of the Ground Segment, the operations team
#: is the Operations segment, the science data system and the science team are the Science
#: Segment. 3.R1 resolves these into relations.
ELEMENT_IDS = {
    "MIS": "Northern Fire and Ice",
    "SSEG": "Space Segment",
    "SC": "Northern Fire and Ice spacecraft",
    "PAY": "Payload",
    "EPS": "EPS",
    "AOCS": "AOCS",
    "COM": "Communications",
    "OBC": "On-Board Computer",
    "THM": "Thermal",
    "STR": "Structure",
    "DIS": "Disposal (drag sail)",
    "HAR": "Harness",
    "GSEG": "Ground Segment",
    "MCC": "Mission control centre (Ottawa, VPN to the remote sites)",
    "GS": "Ground Segment",
    "OPS": "Operations",
    "USEG": "Science Segment",
    "SCI": "Science Segment",
    "SCT": "Science Segment",
    "LSEG": "Launch Segment",
}

#: short unit labels of modes.yaml -> element name in equipment.yaml (Radio RX + TX = one radio)
MODE_UNITS = {
    "OBC": "NanoMind A3200 (in P60 slot X3)",
    "EPS": "NanoPower P60 (Dock + ACU-200 + PDU-200)",
    "Battery heater": "NanoPower BP4 43 Wh (1P-4S, 12-16.8 V)",
    "ADCS unit": "CubeADCS Gen 2 (Core + 3x CW0017 + CR torquers + CubeStar)",
    "Sun sensor": "CubeSense Sun (fine sun sensor)",
    "GNSS": "NanoSense GPS Kit (OEM719 + TW1322)",
    "Radio RX": "Spacemanic Murgas UHF transceiver (401 TX / 450 RX, receive edge TBC)",
    "Radio TX": "Spacemanic Murgas UHF transceiver (401 TX / 450 RX, receive edge TBC)",
    "SWIR camera": "Alvium 1800 C-530 VSWIR (SWIR camera, 35 mm f/1.4, 1610/90 filter)",
    "VNIR camera": "Alvium 1800 C-1620m (VNIR camera, 50 mm f/2.4, 875/50 filter)",
    "Payload controller": "Payload controller (Raspberry Pi CM4 on custom carrier)",
    "Bench heater": "Kapton heater 2 W (payload bench survival)",
    "Drag sail": "NPC Spacemind ARTICA drag sail (config A, 2.1 m2, 0.35U)",
}


def load(name: str) -> Any:
    """One companion file of the fixture, parsed (``load("requirements")``, ``load("NUMBERS")``)."""
    from spacecdf_common.config.loader import read_yaml_cached  # parsed once, a fresh copy per call
    return read_yaml_cached(HERE / f"{name}.yaml")


class SeedError(RuntimeError):
    pass


@dataclass
class NfiSeed:
    study_id: str = ""
    stage: str = "S0"
    recording: bool = False     # the walkthrough's seed: scenes filmed on camera are left empty
    elements: dict[str, dict] = field(default_factory=dict)     # name -> element
    requirements: dict[str, str] = field(default_factory=dict)  # code -> requirement id
    modes: dict[str, dict] = field(default_factory=dict)        # modes.yaml key -> mode
    risks: list[dict] = field(default_factory=list)
    trades: dict[str, dict] = field(default_factory=dict)       # trade id -> trade (state, evaluation)
    link_cases: dict[str, dict] = field(default_factory=dict)   # case name -> link case
    rids: list[dict] = field(default_factory=list)              # MDR RIDs and actions
    report: dict[str, Any] = field(default_factory=lambda: {"calls": 0, "forbidden": 0, "seconds": {}})
    negotiations: dict[str, dict] = field(default_factory=dict)  # wave 3 (H): template code -> record


class _Api:
    def __init__(self, client, seed: NfiSeed):
        self.c, self.s = client, seed

    async def call(self, method: str, url: str, body: Any = None, ok: tuple[int, ...] = (200, 201)) -> Any:
        r = await self.c.request(method, url, json=body if body is not None or method != "GET" else None)
        self.s.report["calls"] += 1
        if r.status_code == 403:
            self.s.report["forbidden"] += 1
        if r.status_code not in ok:
            raise SeedError(f"{method} {url}: {r.status_code} {r.text[:400]}")
        return r.json() if r.content else None

    async def post(self, url: str, body: Any = None, **kw) -> Any:
        return await self.call("POST", url, body if body is not None else {}, **kw)

    async def element(self, sid: str, **body) -> dict:
        return await self.post(f"/api/elements/?study_id={sid}", {k: v for k, v in body.items() if v is not None})


# ───────────────────────────────────────────────────────────────── stages

async def _s0(api: _Api, seed: NfiSeed) -> None:
    m = load("mission")
    wiz = m["wizard"]
    req = dict(m["mission_patch"]["requirements"])
    objectives = load("requirements")["objectives"]
    alts = wiz["step3_alternatives"]
    need = {
        "problem_statement": wiz["step1_problem"]["problem_statement"],
        "operational_context": wiz["step1_problem"]["operational_context"],
        "stakeholders": [{"id": f"SH-{i + 1:02d}", "name": s["name"], "role": s["role"], "needs": [s["need"]]}
                         for i, s in enumerate(wiz["step2_stakeholders"])],
        "objectives": [{"id": o["id"], "text": o["text"], "priority": o["priority"],
                        "measurable_criterion": o.get("measure", "")} for o in objectives],
        "alternatives_considered": [{"id": f"ALT-{i + 1:02d}", "name": n,
                                     "decision": "selected" if n == alts["select"] else "rejected"}
                                    for i, n in enumerate(alts["expected_list"])],
        "selection_rationale": alts["rationale"],
        "conops_summary": m["mission_patch"]["mission_need"]["conops_summary"],
    }
    need["selected_alternative_id"] = next(a["id"] for a in need["alternatives_considered"]
                                           if a["decision"] == "selected")
    res = await api.post("/api/studies/", {"requirements": req, "mission_need": need, "team_size": None})
    seed.study_id = res["id"]
    st = await api.call("GET", f"/api/studies/{seed.study_id}")
    if len((st.get("mission_need") or {}).get("objectives") or []) != len(objectives):
        raise SeedError("mission need was not accepted by POST /api/studies/")
    await _s0_mission_need(api, seed)
    await _s0_stakeholders(api, seed)
    await _s0_mission_success(api, seed)


async def _s1(api: _Api, seed: NfiSeed) -> None:
    sid, eq, els = seed.study_id, load("equipment"), seed.elements
    mission = await api.element(sid, name="Northern Fire and Ice", element_type="mission")
    space = await api.element(sid, name="Space Segment", element_type="segment", parent_id=mission["id"], segment="space")
    ground = await api.element(sid, name="Ground Segment", element_type="segment", parent_id=mission["id"],
                               segment="ground", subsystem_domain="ground")
    launch = await api.element(sid, name="Launch Segment", element_type="segment", parent_id=mission["id"],
                               segment="launch")
    sc_def = eq["spacecraft"]
    sc = await api.element(sid, name=sc_def["name"], element_type="system", parent_id=space["id"],
                           performance=sc_def.get("properties"))
    els.update({"mission": mission, "space": space, "ground": ground, "launch": launch, "spacecraft": sc})
    for sub in sc_def["subsystems"]:
        els[sub["name"]] = await api.element(sid, name=sub["name"], element_type="subsystem", parent_id=sc["id"],
                                             subsystem_domain=sub["domain"], owner_position=sub.get("seat"),
                                             performance=sub.get("properties"))
    for st in eq["ground_segment"]["stations"]:
        await api.post(f"/api/studies/{sid}/ground-stations",
                       {"name": st["name"], "lat": st["lat"], "lon": st["lon"], "min_elevation_deg": 10,
                        "antenna_m": eq["ground_segment"]["properties_all"].get("antenna_diameter_m"),
                        "bands": ["UHF"]})
    for op in eq.get("operations") or []:
        els[op["name"]] = await api.element(sid, name=op["name"], element_type="system", parent_id=ground["id"],
                                            segment="ground", subsystem_domain="ground", description=op.get("note", ""))
    for ls in eq.get("launch_segment") or []:
        els[ls["name"]] = await api.element(sid, name=ls["name"], element_type="system", parent_id=launch["id"],
                                            segment="launch", in_scope=bool(ls.get("in_scope", False)),
                                            description=ls.get("note", ""))
    # objective requirements, then the mission-level rows
    for o in load("requirements")["objectives"]:
        await _post_requirement(api, seed, {"id": o["code"], "level": "mission", "type": "functional",
                                            "text": f"The mission shall {o['text'][0].lower()}{o['text'][1:]}",
                                            "rationale": o.get("measure"), "objectives": [o["id"]]})
    await _post_requirements(api, seed, lambda r: r["tool_level"] == "mission")
    # W2.09 (agent R): the elements the baseline allocates to that the tree above lacks, then the
    # whole baseline through the bulk import (W2.04): needs, objectives and every row (v2: 302)
    # with every field, extra parents and objectives; the rows posted above are updated in place.
    # Wave 3: the functions first (the v2 rows reference them), the threshold bindings after.
    await _s1_functions(api, seed)
    await _w2_import_baseline(api, seed)
    await _s1_bindings(api, seed)


def element_name(code: str) -> str | None:
    """The tool element name of a v2 element id (``ELEMENT_IDS``)."""
    return ELEMENT_IDS.get(code)


def _element_for(seed: NfiSeed, name: str | None) -> str | None:
    """Element id by element name (requirements.yaml ``subsystem``); None when the tree has no such
    element yet (Science Segment, Harness, Operations: W2.09)."""
    for e in seed.elements.values():
        if e.get("name") == name:
            return e["id"]
    return None


async def _post_requirement(api: _Api, seed: NfiSeed, r: dict) -> None:
    code = r["id"]
    parents = [p for p in (r.get("parents") or []) if p in seed.requirements]
    th = r.get("threshold") or {}
    body = {
        "id": f"{seed.study_id}:{code}"[:32], "study_id": seed.study_id, "code": code,
        "level": r.get("tool_level") or r.get("level") or "system", "text": r["text"],
        "rationale": r.get("rationale"), "req_type": r.get("type"),
        "parent_id": seed.requirements[parents[0]] if parents else None,
        "derived_from_requirement_id": seed.requirements[parents[0]] if parents else None,
        "objective_id": (r.get("objectives") or [None])[0],
        "verification_method": r.get("verification_method"),
        "verification_phase": r.get("verification_phase"),
        "responsible_position": r.get("owner_seat"),
        "element_id": _element_for(seed, r.get("subsystem")),
        "threshold_op": th.get("op"), "threshold_value": th.get("value"),
        "status": r.get("status") or "draft",
    }
    res = await api.post("/api/requirements/", {k: v for k, v in body.items() if v is not None})
    seed.requirements[code] = res["id"]


async def _post_requirements(api: _Api, seed: NfiSeed, which) -> None:
    data = load("requirements")
    rows = {r["id"]: r for r in data["requirements"]}
    for code in data["import_order"]:
        r = rows[code]
        if code not in seed.requirements and which(r):
            await _post_requirement(api, seed, r)


async def _accept_all_suggestions(api: _Api, sid: str) -> None:
    await api.post(f"/api/studies/{sid}/interfaces/propose")
    for i in await api.call("GET", f"/api/studies/{sid}/interfaces?status=suggested"):
        await api.call("PATCH", f"/api/interfaces/{i['id']}", {"status": "accepted"})
    await api.post(f"/api/studies/{sid}/electrical/propose")
    elec = await api.call("GET", f"/api/studies/{sid}/electrical")
    for kind in ("rails", "lines", "buses", "nodes"):
        for row in elec.get(kind) or []:
            if row.get("status") == "suggested":
                await api.call("PATCH", f"/api/studies/{sid}/electrical/{kind}/{row['id']}", {"status": "accepted"})


def maturity_overlay() -> tuple[dict[str, str], dict[str, str]]:
    """v2 maturity classes by equipment name: (mass category, power category). ``budgets.yaml``
    ``mass.items`` names the items; ``power.units`` uses the short labels of ``modes.yaml``
    (``MODE_UNITS``); two labels on one element (radio RX and TX) take the larger margin."""
    b = load("budgets")
    mass = {it["item"]: MATURITY_PCT_CATEGORY[int(it["maturity_pct"])] for it in b["mass"]["items"]}
    power: dict[str, str] = {}
    for u in b["power"]["units"]:
        name = MODE_UNITS.get(u["unit"])
        if name is None:
            continue
        cat = MATURITY_PCT_CATEGORY[int(u["maturity_pct"])]
        power[name] = max(power.get(name, "A"), cat)      # A < C < D: the larger margin wins
    return mass, power


async def _s2(api: _Api, seed: NfiSeed) -> None:
    sid, eq = seed.study_id, load("equipment")
    mass_cat, power_cat = maturity_overlay()
    for sub in eq["spacecraft"]["subsystems"]:
        parent = seed.elements[sub["name"]]
        for it in sub["items"]:
            perf = {}
            if it.get("maturity"):
                perf["maturity_category"] = MATURITY_CATEGORY[it["maturity"]]
            # v2: the classes of budgets.yaml win (DMSA wing mass, radio TX power, ADCS power)
            if it["name"] in mass_cat:
                perf["maturity_category"] = mass_cat[it["name"]]
            if it["name"] in power_cat:
                perf["power_maturity_category"] = power_cat[it["name"]]
            # P10 (owner ruling 2026-12-14): how the unit sits in the stack (equipment.yaml ``stack``)
            stack = it.get("stack") or {}
            if stack.get("mount_class"):
                perf["mount_class"] = stack["mount_class"]
            if stack.get("housed_in"):
                perf["housed_in"] = stack["housed_in"]
                perf["housed_offset_mm"] = [float(x) for x in stack.get("offset_mm") or [0, 0, 0]]
            dims = [float(x) for x in stack["dims_mm"]] if stack.get("dims_mm") else None
            seed.elements[it["name"]] = await api.element(
                sid, name=it["name"], element_type="component", parent_id=parent["id"],
                subsystem_domain=sub["domain"], kb_component_id=None if it.get("custom") else it.get("kb"),
                quantity=int(it.get("qty") or 1), mass_kg=float(it.get("mass_kg") or 0.0),
                power_avg_w=float(it.get("power_w") or 0.0), trl=it.get("trl"),
                cost_recurring_keur=it.get("cost_keur"), owner_position=sub.get("seat"),
                performance=perf or None, **({"dimensions_mm": dims} if dims else {}))
    await _accept_all_suggestions(api, sid)
    await _modes(api, seed)
    await _w103_disposal_mode(api, seed)
    await _s2_conops_phases(api, seed)
    await _s2_link_cases(api, seed)
    await _s2_margin_hold(api, seed)
    await _s2_array_generation(api, seed)
    await _s2_allocations(api, seed)
    await _s2_readiness(api, seed)
    await _s2_conops_scenarios(api, seed)


async def _modes(api: _Api, seed: NfiSeed) -> None:
    sid, md = seed.study_id, load("modes")
    await api.post(f"/api/studies/{sid}/modes/template", {})
    have = {m.get("template_key"): m for m in (await api.call("GET", f"/api/studies/{sid}/modes"))["modes"]}
    for i, row in enumerate(md["modes"]):
        body = {"name": row["name"], "kind": row["kind"], "pointing": row["pointing"],
                "sunlit_only": bool(row["sunlit_only"]), "initial": bool(row["initial"]),
                "orbit_fraction": round(float(row["share_pct"]) / 100.0, 4), "order": i}
        if row["key"] in have:
            m = await api.call("PATCH", f"/api/studies/{sid}/modes/{have[row['key']]['id']}", body)
        else:
            if row["key"] == "eol":
                body["phase"] = "disposal"
            m = await api.post(f"/api/studies/{sid}/modes", body)
        seed.modes[row["key"]] = m
    for t in md.get("transitions_added") or []:
        await api.post(f"/api/studies/{sid}/mode-transitions",
                       {"from_mode_id": seed.modes[t["from"]]["id"], "to_mode_id": seed.modes[t["to"]]["id"],
                        "trigger": t["trigger"], "description": t.get("guard", "")})
    # the power matrix: every space unit in every mode, matrix value or 0 W
    await api.post(f"/api/studies/{sid}/modes/propose")
    units = md["units"]
    names = {e.get("name"): e for e in seed.elements.values()}
    comps = [e for e in seed.elements.values() if e.get("element_type") == "component"]
    for key, row in md["matrix_w"].items():
        per_el: dict[str, float] = {}
        for label, w in zip(units, row):
            el = names.get(MODE_UNITS[label])
            if el is None:
                raise SeedError(f"mode unit {label!r} has no element")
            per_el[el["id"]] = per_el.get(el["id"], 0.0) + float(w or 0.0)
        for e in comps:
            w = round(per_el.get(e["id"], 0.0), 4)
            await api.call("PUT", f"/api/studies/{sid}/modes/{seed.modes[key]['id']}/members/{e['id']}",
                           {"power_w_in_mode": w, "power_state": "nominal" if w > 0 else "off"})


async def _w103_disposal_mode(api: _Api, seed: NfiSeed) -> None:
    """W1.03: the end-of-life mode is the template's disposal mode ("Sail deploy", template key
    ``eol``), patched above to the baseline name. Its kind goes back to ``disposal`` (modes.yaml
    says custom: the baseline predates the disposal kind) and the template's ARM + FIRE transition,
    which the baseline adds again, is kept once."""
    sid = seed.study_id
    eol = seed.modes.get("eol")
    if not eol:
        return
    seed.modes["eol"] = await api.call("PATCH", f"/api/studies/{sid}/modes/{eol['id']}", {"kind": "disposal", "phase": "disposal"})
    ov = await api.call("GET", f"/api/studies/{sid}/modes")
    seen: set[tuple] = set()
    for t in sorted(ov["transitions"], key=lambda t: 0 if t.get("origin") != "template" else 1):
        k = (t["from_mode_id"], t["to_mode_id"], t.get("trigger"))
        if k in seen:
            await api.call("DELETE", f"/api/studies/{sid}/mode-transitions/{t['id']}")
        seen.add(k)


async def _s3(api: _Api, seed: NfiSeed) -> None:
    await _post_requirements(api, seed, lambda r: True)
    for r in load("risks")["risks"]:
        res = await api.post(f"/api/studies/{seed.study_id}/risks", {
            "description": r["desc"], "category": r.get("cat", "Technical"), "likelihood": int(r["L"]),
            "consequence": int(r["C"]), "mitigation": r.get("mit", ""), "owner": r.get("owner", ""),
            "status": r.get("status", "open"), "source": str(r.get("src", ""))[:120]})
        seed.risks.append(res)
    await _s3_risks(api, seed)
    # W2.07 (agent R): the 12 IF rows linked to their interfaces and ICD rows; the interfaces
    # they name that the proposer did not make (IF-02 suggestions) are accepted
    await _w2_link_interfaces(api, seed)
    await _s3_trades(api, seed)
    await _s3_mdr_review(api, seed)
    await _s3_open_items(api, seed)
    await _s3_changes(api, seed)
    await _s3_validation(api, seed)
    await _s3_assumptions(api, seed)
    await _s3_negotiations(api, seed)
    await _s3_icd_inventory(api, seed)


#: why the example's stack is approved before every face check passes (shown in the review packs)
STACK_WAIVER = ("Accepted for the preliminary design: the column fits the internal length. The face items "
                "(body panels, sun sensor, antenna) keep the knowledge-base envelopes until the supplier "
                "drawings arrive; their fit and the centre of gravity are rechecked before the CDR.")


async def _s4(api: _Api, seed: NfiSeed) -> None:
    sid = seed.study_id
    await api.post(f"/api/studies/{sid}/cdr/propose")
    await api.post(f"/api/studies/{sid}/cdr/accept-all")
    r = await api.call("POST", f"/api/studies/{sid}/stack/auto-place", {}, ok=(200, 409, 422))
    if r and not r.get("detail"):
        # P10 (owner ruling 2026-12-14): a layout with failed fit checks is approved only with a
        # recorded waiver. The example's column fits; what still fails is waived with the reason
        # the team would give at this stage, and the waiver shows in the review packs.
        failed = [c["id"] for c in ((r.get("proposal") or {}).get("checks") or []) if c.get("status") == "fail"]
        seed.report["stack_failed_checks"] = failed
        await api.call("POST", f"/api/studies/{sid}/stack/approve",
                       {"waiver": STACK_WAIVER} if failed else {}, ok=(200, 409, 422))
    # wave 2 (agent D): the design loop again on the placed stack, before the analyses that read
    # its results, so no run is stale at S4 (its write-back feeds ground, physics and simulation)
    await _s3_design_loop(api, seed)
    # FMECA too (script 5.9 "Run from study"): the review packs list an analysis that never ran
    for a in ("vv", "ground_segment", "physics", "mission_simulation", "fmeca"):
        await api.post(f"/api/studies/{sid}/analyses/{a}/run")
    # W8a / W11a: model philosophy and test matrix; the launch is provided by the agency, so the
    # cost carries no launch; milestones from the gate profile and the WBS from the product tree
    await api.post(f"/api/studies/{sid}/ait/propose")
    await _s4_ait_v2(api, seed)
    await _s4_verification(api, seed)
    await api.call("PUT", f"/api/studies/{sid}/schedule/settings", {"launch_provided": True, "currency": "CAD"})
    await api.post(f"/api/studies/{sid}/schedule/propose")
    await _hk_sids(api, seed)
    if not seed.recording:       # PI ruling: the team fills the Licensing tab on camera
        await _s4_licensing(api, seed)
    await _s4_link_licensing(api, seed)
    await _s4_negotiations(api, seed)        # wave 3 (H): options on the S4 design, signed


# ───────────────────────────────────── agent D (wave 1): mission need, ConOps, links, trades, review

#: success criteria = the measures of the primary objectives (mission.yaml ``step2_objectives``)
#: alternative types from the alternative names (MissionNeed ``AlternativeType``)
_ALT_TYPES = (("Sentinel", "space_existing"), ("Landsat", "space_existing"), ("SuperDove", "space_existing"),
              ("WorldView", "space_existing"), ("Drone", "aerial_drone"), ("aircraft", "aerial_aircraft"),
              ("IoT", "ground_sensor"), ("Hybrid", "hybrid"), ("CubeSat", "space_dedicated"))


async def _s0_mission_need(api: _Api, seed: NfiSeed) -> None:
    """W1.06: success criteria (the primary objectives' measures) and alternative types."""
    wiz = load("mission")["wizard"]
    success = [f"{o['text'][0].upper()}{o['text'][1:]}: {o['measure']}"
               for o in wiz["step2_objectives"] if o["priority"] == "primary" and o.get("measure")]
    st = await api.call("GET", f"/api/studies/{seed.study_id}")
    alts = []
    for a in (st.get("mission_need") or {}).get("alternatives_considered") or []:
        kind = next((k for word, k in _ALT_TYPES if word.lower() in a["name"].lower()), "other")
        alts.append({**a, "type": kind})
    await api.call("PATCH", f"/api/studies/{seed.study_id}/mission",
                   {"mission_need": {"success_criteria": success, "alternatives_considered": alts}})


_PHASE_TYPES = (("LEOP", "leop"), ("commissioning", "commissioning"), ("Nominal", "nominal"),
                ("Extended", "extended"), ("disposal", "disposal"))


def _phase_days(window: str, start: float, n: dict) -> tuple[float, float]:
    """(start, end) day of a ``modes.yaml`` phase window such as "L+7 to L+30 d", "L+90 d to
    L+15 mo"; open windows end at the design life (extended) or the decay time (disposal)."""
    import re
    vals = []
    for num, unit in re.findall(r"L\+(\d+(?:\.\d+)?)\s*(d|mo|y)?", window):
        v = float(num) * {"mo": 365.25 / 12, "y": 365.25}.get(unit or "d", 1.0)
        vals.append(v)
    if re.match(r"^L to L\+", window):
        vals.insert(0, 0.0)
    if len(vals) >= 2:
        return vals[0], vals[1]
    if "EOL" in window:
        return start, n["schedule"]["design_life_y"] * 365.25
    return start, start + n["disposal"]["lifetime_with_sail_y_590km"]["nominal"] * 365.25


async def _s2_conops_phases(api: _Api, seed: NfiSeed) -> None:
    """W7.01: the mission phases of ``modes.yaml`` (pre-launch is not a flight phase)."""
    n, rows = load("NUMBERS"), load("modes")["phases"]
    phases, end, prev_exit = [], 0.0, "Separation from the deployer"
    for name, window, activities, exit_crit in rows:
        ptype = next((t for word, t in _PHASE_TYPES if word.lower() in name.lower()), None)
        if ptype is None:
            prev_exit = exit_crit
            continue
        a, b = _phase_days(window, end, n)
        phases.append({"id": name.lower().replace(" ", "_").replace("/", "")[:40], "name": name, "phase_type": ptype,
                       "duration_days": round(b - a, 1), "description": activities,
                       "entry_criteria": prev_exit if phases else "Separation from the deployer",
                       "exit_criteria": exit_crit})
        end, prev_exit = b, exit_crit
    await api.call("PUT", f"/api/studies/{seed.study_id}/conops/phases", {"phases": phases})


def _link_cases(n: dict) -> list[dict]:
    """The link cases of NUMBERS.yaml ``links`` (calc/link.py assumptions: spacecraft antenna 0 dBi
    with a 3 dB pattern allowance, 1 dB line loss, 3 dB polarisation, 1 dB scintillation, 0.5 dB
    pointing, a 13 dBic ground antenna and 0.3 dB cable; RS(255,223) needs 6.0 dB + 2 dB
    implementation, uncoded 10.6 dB)."""
    lk, gn = n["links"], n["ground_network"]
    el = gn["min_elevation_deg"]
    dl = {"direction": "downlink", "band": "UHF", "elevation_deg": el, "frequency_mhz": 401.5,
          "data_rate_bps": lk["downlink"]["rate_kbps"] * 1000, "rate_tier": f"high {lk['downlink']['rate_kbps']} kbit/s",
          "modulation": lk["downlink"]["modulation"], "coding": lk["downlink"]["coding"],
          "tx_antenna_gain_dbi": -3.0, "tx_losses_db": 1.0, "polarisation_loss_db": 3.0,
          "atmospheric_loss_db": 1.0, "pointing_loss_db": 0.5, "rx_antenna_gain_dbi": 13.0, "rx_losses_db": 0.3,
          "required_ebn0_db": 6.0, "implementation_loss_db": 2.0, "source": "seed"}
    sites = lk["margin_by_site"]
    cases = []
    for site in ("Ottawa", "Yellowknife", "Iqaluit", "Inuvik"):
        tsys = sites[site].get("planning_tsys_k") or sites[site]["tsys_k"]
        kind = "urban" if tsys > 300 else "rural"
        cases.append({**dl, "name": f"DL {site} 1 W {kind} ({tsys:.0f} K)", "station": site,
                      "tx_power_w": lk["downlink"]["tx_power_w"], "system_noise_temp_k": tsys})
    cases.append({**dl, "name": "DL Ottawa 2 W urban (700 K)", "station": "Ottawa", "tx_power_w": 2.0,
                  "system_noise_temp_k": sites["Ottawa"]["planning_tsys_k"]})
    cases.append({**dl, "name": "DL Ottawa 1 W urban uncoded", "station": "Ottawa", "coding": "uncoded",
                  "tx_power_w": lk["downlink"]["tx_power_w"], "system_noise_temp_k": sites["Ottawa"]["planning_tsys_k"],
                  "required_ebn0_db": 10.6})
    ul = {"direction": "uplink", "band": "UHF", "elevation_deg": el, "frequency_mhz": 450.0, "station": "all four sites",
          "data_rate_bps": lk["uplink"]["rate_kbps"] * 1000, "rate_tier": f"{lk['uplink']['rate_kbps']} kbit/s",
          "modulation": "GMSK", "coding": "uncoded", "tx_power_w": float(lk["uplink"]["ground_tx_w_max"]),
          "tx_antenna_gain_dbi": 13.0, "tx_losses_db": 1.5, "pointing_loss_db": 0.5, "polarisation_loss_db": 3.0,
          "atmospheric_loss_db": 1.0, "rx_antenna_gain_dbi": -3.0, "rx_losses_db": 1.0, "required_ebn0_db": 10.6,
          "implementation_loss_db": 2.0, "source": "seed"}
    for key in lk["uplink_margin_db_10deg_9k6"]:
        if key == "src":
            continue
        tsys = float(key.split("_")[1].rstrip("K"))
        cases.append({**ul, "name": f"UL {lk['uplink']['ground_tx_w_max']} W, spacecraft {tsys:.0f} K",
                      "system_noise_temp_k": tsys})
    return cases


async def _s2_link_cases(api: _Api, seed: NfiSeed) -> None:
    """W4.04: the eight named link cases; the rural 1 W downlink and the 600 K uplink become the
    design cases (``requirements.link``)."""
    sid = seed.study_id
    for i, c in enumerate(_link_cases(load("NUMBERS"))):
        seed.link_cases[c["name"]] = await api.post(f"/api/studies/{sid}/link-budgets", {**c, "order": i})
    for name in ("DL Yellowknife 1 W rural (300 K)", "UL 25 W, spacecraft 600 K"):
        await api.post(f"/api/studies/{sid}/link-budgets/{seed.link_cases[name]['id']}/apply")


#: requirements each trade's criteria are about (beyond the rows that cite the trade id)
TRADE_REQUIREMENTS = {
    "T-01": ["PAY-OPT-01", "PAY-OPT-02"], "T-02": ["PAY-OPT-01", "PAY-OPT-04", "PAY-FUN-01"],
    "T-03": ["PAY-FUN-03", "PAY-FUN-04"], "T-04": ["EPS-SA-01", "SYS-BUD-03"],
    "T-05": ["EPS-BAT-01", "SYS-BUD-04", "SYS-BUD-08"], "T-06": ["DIS-SAIL-01", "DIS-TRG-01", "DIS-REL-01"],
    "T-07": ["COM-DL-01", "COM-DL-03", "COM-UL-01", "SYS-BUD-06"], "T-08": ["ADC-PNT-01", "ADC-PNT-03"],
}
#: risks of risks.yaml each trade bears on
TRADE_RISKS = {"T-01": ["RSK-020"], "T-02": ["RSK-005"], "T-03": ["RSK-019"], "T-04": ["RSK-003"],
               "T-05": ["RSK-016"], "T-06": ["RSK-002"], "T-07": ["RSK-010", "RSK-011"],
               "T-08": ["RSK-009", "RSK-022"]}
#: the option each trade's decision kept (logbook.yaml "decide:pugh T-nn"), by option index
TRADE_CHOICE = {"T-01": 1, "T-02": 0, "T-03": 0, "T-04": 1, "T-05": 1, "T-06": 0, "T-07": 0, "T-08": 1}


async def _s3_trades(api: _Api, seed: NfiSeed) -> None:
    """W6, rewritten in wave 3 (3.D3): the v2 system trades (T-M01 orbit and T-M02 launch at MDR,
    T-S01 data architecture at SRR; PI ruling), the architecture trades of the PDR (T-A01, T-A02)
    and the eight subsystem trades of ``trades.yaml``, each linked to the requirements, risks and
    the subsystem it affects; then decided: the subsystem trades as the logbook records them, the
    system trades and T-A02 on their recommendation (option A), T-A01 left open (ECP-01)."""
    import re
    sid, data = seed.study_id, load("trades")
    cites: dict[str, list[str]] = {}
    for r in load("requirements")["requirements"]:
        blob = " ".join(str(r.get(k) or "") for k in ("source", "rationale", "text"))
        for tid in set(re.findall(r"\bT-(?:[MSA])?0\d\b", blob)):
            cites.setdefault(tid, []).append(r["id"])
    names = {e.get("name"): e for e in seed.elements.values()}
    trades = []
    for t in [*data["system_trades"], *data["architecture_trades"]]:
        tid = t["id"]
        blob = " ".join(str(x) for x in [*(t.get("must") or []), *(t.get("acceptance_conditions") or []),
                                          *[c.get("weight_rationale") or "" for c in t.get("criteria") or []]])
        codes = [c for c in re.findall(r"\b[A-Z]{3}-[A-Z]{2,4}-\d{2}\b", blob) if c in seed.requirements]
        reqs = list(dict.fromkeys([*codes, *[c for c in cites.get(tid, []) if c in seed.requirements]]))
        risks = list(dict.fromkeys(m for x in t.get("risks_of_selected") or [] for m in re.findall(r"RSK-\d{3}", str(x))))
        trades.append({**t, "links": {"requirements": reqs, "risks": risks, "elements": []}})
    for t in data["trades"]:
        tid = t["id"]
        reqs = [c for c in dict.fromkeys([*TRADE_REQUIREMENTS.get(tid, []), *cites.get(tid, [])]) if c in seed.requirements]
        sub = str(t.get("level") or "").split(":", 1)[-1].strip()
        els = [names[sub]["id"]] if sub in names else []
        trades.append({**t, "links": {"requirements": reqs, "risks": TRADE_RISKS.get(tid, []), "elements": els,
                                      "decision_record": t.get("decision_record")}})
    res = await api.post(f"/api/studies/{sid}/trades/import", {"trades": trades, "pairwise_inputs": data["pairwise_inputs"]})
    if len(res["added"]) != len(trades):
        raise SeedError(f"trades import: {res}")
    for t in [*data["system_trades"], *data["architecture_trades"]]:
        if t["id"] in SYSTEM_TRADE_CHOICE:
            seed.trades[t["id"]] = await api.post(f"/api/studies/{sid}/trades/{t['id']}/decision", {
                "selected": SYSTEM_TRADE_CHOICE[t["id"]], "rationale": t.get("recommendation", ""), "seat": t.get("seat", "")})
        else:
            seed.trades[t["id"]] = await api.call("GET", f"/api/studies/{sid}/trades/{t['id']}")
    notes = {e["decision"].split()[-1]: e for e in load("logbook")["entries"] if str(e["decision"]).startswith("decide:pugh")}
    for t in data["trades"]:
        tid = t["id"]
        entry = notes.get(tid) or {}
        out = await api.post(f"/api/studies/{sid}/trades/{tid}/decision",
                             {"selected": t["options"][TRADE_CHOICE[tid]], "rationale": entry.get("text", ""),
                              "seat": t.get("seat", "")})
        seed.trades[tid] = out
        if entry:
            await api.post("/api/logbook/entries", {"kind": "decision", "text": f"{entry['title']}: {entry['text']}",
                                                    "context": {"study_id": sid, "where": "decide", "trade": tid,
                                                                "decision_record": t.get("decision_record") or ""}},
                           ok=(200, 201))


#: wave 3 (3.D3): the decided v2 system and architecture trades (their recommendation); T-A01 stays
#: open until ECP-01 is decided at the PDR
SYSTEM_TRADE_CHOICE = {"T-M01": "A", "T-M02": "A", "T-S01": "A", "T-A02": "A"}


#: three MDR RIDs / actions (logbook.yaml LB-23 lists the MCR actions), neutral wording
MDR_RIDS = [
    {"kind": "rid", "severity": "major", "raised_by_seat": "systems_engineer", "owner_seat": "comms_engineer",
     "criterion_id": "", "due_date": "2027-09-30",
     "description": "The radio's receive band is not confirmed to cover the 449.75-450.25 MHz uplink; obtain the vendor confirmation or select the fallback radio."},
    {"kind": "action", "severity": "minor", "raised_by_seat": "team_leader", "owner_seat": "comms_engineer",
     "criterion_id": "", "due_date": "2027-09-30",
     "description": "Start the spectrum pre-consultation for the 450 MHz uplink and the 401 MHz downlink."},
    {"kind": "action", "severity": "minor", "raised_by_seat": "mission_analyst", "owner_seat": "propulsion_engineer",
     "criterion_id": "", "due_date": "2027-12-15",
     "description": "Obtain in-orbit deployment evidence for the selected drag sail, or keep the documented fallback."},
]


async def _s3_design_loop(api: _Api, seed: NfiSeed) -> None:
    """Wave 2: the design loop, run once the mission, equipment, modes, link design cases and the
    requirement baseline are in, as a team does before its MDR: MDR-EC-07 (and the budget criteria
    of the later gates) read its end-of-life generation and margins. Equipment values entered by
    the seats are sticky, so the roll-up is unchanged by the run."""
    res = await api.post(f"/api/design/{seed.study_id}/run")
    seed.report["design_loop"] = {"converged": res.get("converged"), "iterations": res.get("iterations")}


async def _s4_link_licensing(api: _Api, seed: NfiSeed) -> None:
    """Wave 2: the link cases' per-station earth-station values into the licensing record
    (W4.04 -> W5.04)."""
    seed.report["licensing_sync"] = await api.post(f"/api/studies/{seed.study_id}/link-budgets/licensing-sync")


async def _s3_mdr_review(api: _Api, seed: NfiSeed) -> None:
    """W4.08: the MDR review record: three RIDs / actions and the chair's GO-with-actions, after
    the design loop has run (the MDR's power and mass criterion needs it)."""
    sid = seed.study_id
    await _s3_design_loop(api, seed)
    for r in MDR_RIDS:
        seed.rids.append(await api.post(f"/api/studies/{sid}/gates/mdr/rids", r))
    await api.call("PUT", f"/api/studies/{sid}/gates/mdr/record", {
        "decision": "go_with_actions", "board": "Team leader (chair), Systems, Mission analysis & ops, Customer",
        "chair_note": "Mission definition accepted. The radio receive band, the spectrum pre-consultation and the "
                      "drag-sail evidence are carried as actions to the PRR."})



def _mode_map(seed: NfiSeed, table: dict | None) -> dict | None:
    """``{leop: 1, ...}`` keyed by the modes.yaml keys -> keyed by the study's mode ids."""
    if not isinstance(table, dict):
        return None
    return {seed.modes[k]["id"]: v for k, v in table.items() if k in seed.modes}


async def _hk_sids(api: _Api, seed: NfiSeed) -> None:
    """W3: the housekeeping design of ``hk_sids.yaml`` replaces the rule-proposed SIDs: every SID
    with its parameter list, real-time and stored intervals per mode, enable flags and stores; the
    real-time profiles, service reports, link framing and the payload products of NUMBERS.yaml."""
    sid, hk, n = seed.study_id, load("hk_sids"), load("NUMBERS")
    view = await api.call("GET", f"/api/studies/{sid}/cdr")
    for r in view["rows"]["hk"]:
        if r["status"] != "rejected":
            await api.call("DELETE", f"/api/studies/{sid}/cdr/hk/{r['id']}")
    for x in hk["sids"]:
        rt = _mode_map(seed, x.get("rt_interval_s"))
        st = _mode_map(seed, x.get("store_interval_s")) if x.get("store_sid") is not None else None
        nominal = (x.get("rt_interval_s") or {}).get("nominal") or (x.get("rt_interval_s") or {}).get("leop") or 30
        data = {"sid": x["id"], "store_sid": x.get("store_sid"), "name": x["name"], "subsystem": x["subsystem"],
                "apid": x["apid"], "params": x["parameters"], "period_s": nominal,
                "enabled": dict(x["enabled_by_default"]), "enabled_at_boot": bool(x["enabled_by_default"]["realtime"]),
                "diagnostic": bool(x.get("diagnostic")), "beacon": bool(x.get("beacon")),
                "rt_period_by_mode": rt, "store_period_by_mode": st,
                "store_id": (3 if x.get("diagnostic") else 1) if x.get("store_sid") is not None else None,
                "rationale_text": x.get("rationale")}
        if x.get("diagnostic"):
            data.update({"auto_disable_s": 5796, "obcp": "disable SID 20 and 120 after one orbit"})
        await api.post(f"/api/studies/{sid}/cdr/hk", {"data": data})
    rows = (await api.call("GET", f"/api/studies/{sid}/cdr"))["rows"]

    async def put(kind: str, key_field: str | None, data: dict) -> None:
        mine = [r for r in rows.get(kind) or [] if r["status"] != "rejected" and
                (key_field is None or str(r["data"].get(key_field)) == str(data.get(key_field)))]
        if mine:
            await api.call("PATCH", f"/api/studies/{sid}/cdr/{kind}/{mine[0]['id']}", {"data": data})
        else:
            await api.post(f"/api/studies/{sid}/cdr/{kind}", {"data": data})

    fr = hk["link_framing"]
    await put("link_framing", None, {"rs_n": 255, "rs_k": 223, "rs_interleave": 2, "asm_bytes": 4,
                                     **{f"{k}_bytes" if not k.endswith("_bytes") else k: v for k, v in
                                        {"tf_header": fr["frame_overhead_bytes"]["tf_primary_header"],
                                         "sdls_header": fr["frame_overhead_bytes"]["sdls_security_header"],
                                         "sdls_mac": fr["frame_overhead_bytes"]["sdls_mac_truncated"],
                                         "ocf": fr["frame_overhead_bytes"]["ocf_clcw"]}.items()},
                                     "acquisition_s": n["data_budget"]["pass_overheads"]["acquisition_s_per_window"],
                                     "availability": n["data_budget"]["pass_overheads"]["availability"],
                                     "virtual_channels": fr["virtual_channels"]})
    for st in hk["stores"]:
        content = ({"sids": list(range(101, 111))} if st["id"] == 1 else {"services": [5]} if st["id"] == 2 else
                   {"stored_diagnostic": True} if st["id"] == 3 else {"payload": True} if st["id"] == 5 else {"services": [6, 23]})
        await put("stores", "id", {"id": st["id"], "name": st["name"], "size_mb": st.get("size_mb"), "size_gb": st.get("size_gb"),
                                   "circular": bool(st.get("circular")), "content": content, "location": st.get("location") or "OBC",
                                   "description": st.get("content")})
    pr = hk["rt_profiles"]
    await put("rt_profiles", "name", {"name": "FULL", "mode_intervals": True, "allocation_bps": pr["FULL"]["allocation_bps"],
                                      "interval_factor": None, "description": {"en": pr["FULL"]["note"], "fr": pr["FULL"]["note"]}})
    await put("rt_profiles", "name", {"name": "LEAN", "mode_intervals": False, "interval_factor": None,
                                      "intervals_s": {str(k): v for k, v in pr["LEAN"]["intervals_s"].items()},
                                      "description": {"en": pr["LEAN"]["note"], "fr": pr["LEAN"]["note"]}})
    sa = hk["service_allowances"]
    await put("service_allowances", None, {k: sa[k] for k in ("S1_verification", "S5_events", "S9_time_report", "S15_store_status")})
    pp = n["data_budget"]["products"]
    await put("payload_products", None, {
        "science_mb_per_day": n["data_budget"]["science_target_mb_per_day_after_compression"]["value"],
        "compression_ratio": 1.5, "cfdp_efficiency": n["data_budget"]["pass_overheads"]["cfdp_efficiency"],
        "products": [{"name": "ROI pair", "mb_raw": pp["roi_pair_mb_raw"]["value"], "per_day": pp["planned_set_per_day"]["roi_pairs"], "priority": 2},
                     {"name": "Quicklook", "mb_raw": pp["quicklook_mb_raw"]["value"], "per_day": pp["planned_set_per_day"]["quicklooks"], "priority": 1}],
        "compression_required": pp["compression_required"]["value"]})
    # wave 3 (3.H5): the radio's rate ladder of hk_sids.yaml (1.2 / 9.6 / 19.2 / 38.4 kbit/s) over the
    # rule-proposed tiers, so the fallback case and the sensitivity run at the baseline's 19.2 kbit/s.
    # The rule-proposed tier names are kept (the TT&C configuration names them).
    ladder = {t["name"]: t for t in hk["rate_tiers"]}
    tiers = [r for r in rows.get("rate_tiers") or [] if r["status"] != "rejected"]
    by_role = {r["data"].get("role"): r for r in tiers}
    for role, src in (("beacon", "BEACON"), ("default", "LOW"), ("downlink", "HIGH")):
        if role in by_role and src in ladder:
            await api.call("PATCH", f"/api/studies/{sid}/cdr/rate_tiers/{by_role[role]['id']}",
                           {"data": {**by_role[role]["data"], "bps": ladder[src]["bps"]}})
    if "DEFAULT" in ladder and not any(r["data"].get("bps") == ladder["DEFAULT"]["bps"] for r in tiers):
        base = dict((by_role.get("default") or {}).get("data") or {})
        await api.post(f"/api/studies/{sid}/cdr/rate_tiers", {"data": {**base, "name": "DEFAULT", "role": "fallback",
                                                                      "bps": ladder["DEFAULT"]["bps"]}})


_STEPS ={"S0": _s0, "S1": _s1, "S2": _s2, "S3": _s3, "S4": _s4}


async def seed_nfi(client, stage: str = "S4", recording: bool = False) -> NfiSeed:
    """Build the Northern Fire and Ice study up to ``stage`` (S0..S4). Raises SeedError on any
    unexpected HTTP status; ``report`` counts the calls, 403 responses and seconds per stage.

    ``recording=True`` builds the walkthrough's seed: the scenes filmed on camera (the Licensing
    tab, the allocation ledger, the negotiation records) are left for the team to fill."""
    stage = stage.upper()
    if stage not in STAGES:
        raise ValueError(f"stage must be one of {STAGES}")
    seed = NfiSeed(recording=bool(recording))
    api = _Api(client, seed)
    for s in STAGES[: STAGES.index(stage) + 1]:
        t0 = time.perf_counter()
        await _STEPS[s](api, seed)
        seed.report["seconds"][s] = round(time.perf_counter() - t0, 2)
        seed.stage = s
    return seed


# ───────────────────────────────────────────── W2 (agent R): bulk import of the baseline

#: elements the requirement baseline allocates rows to, beyond the S1 tree above
W2_EXTRA_ELEMENTS = (
    # name, element_type, parent key in seed.elements, segment
    ("Science Segment", "segment", "mission", "user"),
    ("Operations", "segment", "mission", "operations"),
    ("Harness", "subsystem", "spacecraft", "space"),
)


async def _w2_import_baseline(api: _Api, seed: NfiSeed) -> None:
    sid = seed.study_id
    for name, etype, parent, segment in W2_EXTRA_ELEMENTS:
        if name not in seed.elements:
            seed.elements[name] = await api.element(
                sid, name=name, element_type=etype, parent_id=seed.elements[parent]["id"], segment=segment,
                subsystem_domain="harness" if name == "Harness" else ("ground" if segment == "operations" else None),
                owner_position="systems_engineer" if name == "Harness" else None)
    rep = await api.post(f"/api/studies/{sid}/requirements/import",
                         {"document": load("requirements"), "study_id": sid})
    if rep.get("errors"):
        raise SeedError(f"requirement import: {rep['errors'][:5]}")
    for code, rid in rep["id_map"].items():
        if not code.startswith("SN-"):
            seed.requirements[code] = rid
    seed.report["requirements_import"] = {k: rep[k] for k in ("created", "updated", "unchanged", "by_level",
                                                                "relations_created", "unallocated", "seconds")}
    # wave 3 (3.R2): the budget rows are bound to the study's computed figures by
    # ``_s1_bindings`` (the proposals of services/threshold_binding, accepted as a student does
    # in the "checked against" column); the wave-2 constant of five paths is gone


async def _w2_link_interfaces(api: _Api, seed: NfiSeed) -> None:
    sid = seed.study_id
    rep = await api.post(f"/api/studies/{sid}/interface-requirements/link")
    for i in await api.call("GET", f"/api/studies/{sid}/interfaces?status=suggested"):
        if i.get("origin") == "rule:IF-02":
            await api.call("PATCH", f"/api/interfaces/{i['id']}", {"status": "accepted"})
    await api.post(f"/api/studies/{sid}/interface-requirements/sync")
    seed.report["interface_link"] = rep


# ───────────────────────────────────── agent L (wave 2): the Licensing tab

#: Neutral applicant placeholders: the example names no institution, person or real address.
LICENSING_APPLICANT = {
    "legal_name": "Example university (applicant placeholder)", "address": "Example address, Ottawa, Ontario, Canada",
    "country": "Canada", "canadian_entity": True, "contact_name": "Mission manager (placeholder)",
    "contact_email": "licensing@example.org", "contact_phone": "+1 555 0100",
    "security_officer": "Security officer (placeholder)",
}


def licensing_record(n: dict) -> dict:
    """The Licensing tab of the Northern Fire and Ice mission at S4, from the baseline requirements
    (codes cited) and NUMBERS.yaml. What the baseline does not say (backup facility, personnel and
    physical security, data disposal, priority access, launch provider and vehicle) stays empty, so
    the documents print it as an applicant input."""
    d = n["disposal"]
    return {
        "applicant": dict(LICENSING_APPLICANT),
        "contacts": [{"role": "24/7 operations contact (conjunction screening, REG-DEB-02)",
                      "name": "Operations duty officer (placeholder)", "email": "ops@example.org", "phone": "+1 555 0101"}],
        "participants": [
            {"name": "Student engineering team (placeholder)", "role": "design, build and operation", "country": "Canada"},
            {"name": "Science team (placeholder)", "role": "science processing and archive", "country": "Canada"},
            {"name": "Funding agency student CubeSat programme (placeholder)", "role": "sponsor", "country": "Canada"}],
        "itu_network_name": "NFI-1",
        "cdpp": {
            "command_facility": "Mission control centre, Ottawa: the single licensed command centre; the four ground "
                                "stations are reached only over its site-to-site VPN (MIS-OPS-03, SEG-GS-08).",
            "data_facility": "Science segment: Level-0 to Level-2 processing and archive for at least 10 years after "
                             "the end of the mission (MIS-DAT-07).",
            "command_encryption": "CCSDS SDLS authenticated encryption, AES-256, in the on-board computer software, "
                                  "independent of the radio (REG-RSS-03).",
            "command_authentication": "Every accepted telecommand authenticated (SDLS); irreversible commands need "
                                      "ARM + FIRE, a second certified operator and a GO from the Team leader.",
            "downlink_encryption": "Payload data encrypted on the space-to-ground link (SDLS, AES-256) and held in "
                                   "access-controlled storage on the ground (REG-RSS-04).",
            "key_management": "Encrypted key store with two-person access control, logged key loading and a "
                              "documented key-compromise procedure (SEG-GS-10).",
            "key_custody": "Mission control centre, two-person control (SEG-GS-10).",
            "command_process": "Pass schedule for all four stations at least 24 h ahead (SEG-GS-09); every "
                               "telecommand logged with operator identity, time and verification result for the "
                               "life of the licence (SEG-GS-11).",
            "network_security": "Site-to-site VPN between mission control and each station, mutual certificate "
                                "authentication and AES-256 (SEG-GS-08).",
        },
        "data_policy": {
            "distribution": "Level-1C and Level-2 products released openly within 6 months of acquisition, subject "
                            "to the RSSSA licence conditions (MIS-DAT-05).",
            "eula": "CC BY 4.0 or an equivalent open licence (MIS-DAT-05).",
            "retention": "All Level-0 data, products, calibration data and software versions for at least 10 years "
                         "after the end of the mission (MIS-DAT-07).",
            "sensed_state_access": "Raw data of a sensed state's territory provided within 30 days of a request when "
                                   "the licence requires it (REG-RSS-05).",
        },
        "launch": {"deployer": "3U CubeSat deployer (rideshare)"},
        "disposal": {"independent_circuits": int(d["release_circuits"]),
                     "independent_timer_days": int(d["independent_timer_days"]),
                     "trigger": ["ground command (ARM + FIRE)", "independent timer (OBC-independent)",
                                 "battery under-voltage"],
                     "mass_basis": "allocation"},
        "notes": "Applicant placeholder for the teaching example: replace with the real applicant, its ownership and "
                 "control before any filing.",
    }


async def _s4_licensing(api: _Api, seed: NfiSeed) -> None:
    """W5.03 / W5.04: the Licensing tab filled from the baseline (neutral applicant placeholders)."""
    sid = seed.study_id
    cur = await api.call("GET", f"/api/lifecycle/licensing/{sid}")
    saved = await api.call("PUT", f"/api/lifecycle/licensing/{sid}",
                           {**licensing_record(load("NUMBERS")), "version": cur["version"]})
    seed.report["licensing_version"] = saved["version"]


# ───────────────────────────────────── wave 3, step 0: v2 margin hold and the agents' steps

async def _s2_margin_hold(api: _Api, seed: NfiSeed) -> None:
    """3.0c: the study holds 20 % system margin on mass and power through PDR (``budgets.yaml``
    ``margin_policy``: "hold 20 % system margin on mass and power through PDR"); the course
    ladder (10 % at SRR and PDR) is unchanged and quoted next to it."""
    mp = load("budgets")["margin_policy"]
    pct = load("budgets")["mass"]["system_margin_pct"]
    await api.call("PUT", f"/api/studies/{seed.study_id}/margin-policy", {"study_override": {
        "percent": pct, "through_gate": "pdr", "resources": ["mass", "power"],
        "rationale": f"{mp['adopted']}. {mp['note']}"}})


# Each step below is EMPTY in step 0 and belongs to one agent of the parallel wave; the owner
# fills it (append-only, never reorder the calls in the stage functions above). Use
# ``seed.recording`` to leave out what the walkthrough films on camera.

async def _s0_stakeholders(api: _Api, seed: NfiSeed) -> None:
    """3.S3 (S): ``stakeholders.yaml`` in one call: 12 stakeholders in 5 categories with authority
    and engagement, the 12 needs (SN-*), the 15 MOEs (MOE-04 and MOE-10 placeholders to co-define
    with the communities), the governance notes; each objective linked to the holders of its needs."""
    sh = load("stakeholders")
    objectives = {o["id"]: list(o.get("needs") or []) for o in load("requirements")["objectives"]}
    seed.report["stakeholders"] = await api.post(f"/api/studies/{seed.study_id}/stakeholders/import", {
        "stakeholders": sh["stakeholders"], "needs": sh["needs"], "moes": sh["moes"],
        "governance_notes": sh.get("governance_notes") or {}, "objective_needs": objectives, "replace": True})


async def _s1_functions(api: _Api, seed: NfiSeed) -> None:
    """3.R1: ``functions.yaml`` in one call, before the requirements: 86 functions (13 / 70 / 3),
    5 enabling processes (PR-*), the leaf allocations to the elements (``ELEMENT_IDS``) and the
    37 functional exchanges. The elements the leaves are allocated to that the S1 tree lacks
    (Science Segment, Operations, Harness; ``W2_EXTRA_ELEMENTS``) are made first."""
    sid = seed.study_id
    for name, etype, parent, segment in W2_EXTRA_ELEMENTS:
        if name not in seed.elements:
            seed.elements[name] = await api.element(
                sid, name=name, element_type=etype, parent_id=seed.elements[parent]["id"], segment=segment,
                subsystem_domain="harness" if name == "Harness" else ("ground" if segment == "operations" else None),
                owner_position="systems_engineer" if name == "Harness" else None)
    emap = {code: _element_for(seed, name) for code, name in ELEMENT_IDS.items()}
    rep = await api.post(f"/api/studies/{sid}/functions/import",
                         {"document": load("functions"), "element_map": {c: e for c, e in emap.items() if e}})
    if rep.get("unresolved_elements"):
        raise SeedError(f"function import: unresolved elements {rep['unresolved_elements']}")
    seed.report["functions_import"] = {k: rep[k] for k in ("functions", "processes", "by_depth", "leaves",
                                                             "leaves_allocated", "exchanges_created", "seconds")}


async def _s1_bindings(api: _Api, seed: NfiSeed) -> None:
    """3.R2: accept every threshold-binding proposal (``budget_ref``, unit and keywords → roll-up,
    allocation closure, per-mode power, data budget, link and design-loop figures) in one call,
    as a student accepts the "checked against" column of the Requirements tab."""
    rep = await api.post(f"/api/studies/{seed.study_id}/requirements/bindings/accept", {})
    seed.report["bindings"] = {"accepted": rep["accepted"]}


#: the ICDs the v2 baseline needs at Issue A by the PDR, signed by both interface owners
#: (v2 REVIEW_READINESS, PDR item 11): deployer, radio–OBC, payload–OBC, sail–EPS, space–ground
PDR_ICDS = ("ICD-LAUNCH", "ICD-RADIO-OBC", "ICD-PAY-OBC", "ICD-SAIL", "ICD-SPACE-GROUND")


async def _s3_icd_inventory(api: _Api, seed: NfiSeed) -> None:
    """3.R5/3.R6 (agent R, end of S3): the five ICDs the PDR needs are put under issue control
    as drafts (the PDR inventory), so PDR-EC-02 lists them as not agreed. Raising Issue A and
    the two seats' sign-offs are done on camera (ICD tab), not seeded."""
    await api.post(f"/api/studies/{seed.study_id}/icds/inventory", {"icd_refs": list(PDR_ICDS), "required_at": "pdr"})


async def _s2_allocations(api: _Api, seed: NfiSeed) -> None:
    """3.A2: every allocation of ``budgets.yaml`` (8 mass, 8 power, the payload peak, 4 mode, 4 data,
    pointing, registration and timing lines) in one call, agreed by its owner seat, plus the Systems
    reserves. Not in the recording seed (the scene is filmed: Systems proposes, each seat agrees)."""
    if seed.recording:
        return
    res = await api.post(f"/api/studies/{seed.study_id}/allocation-ledger/import",
                         {"budgets": load("budgets"), "agree": True, "by": "baseline v2"})
    seed.report["allocation_ledger"] = res.get("counts")


#: 3.L7: ``risks.yaml`` ``readiness.trl`` item -> the equipment it names (an element-name prefix);
#: the last row ("All other units") covers every other space component
READINESS_ITEMS = {
    "SWIR camera (Alvium C-530 VSWIR)": "Alvium 1800 C-530 VSWIR",
    "VNIR camera (Alvium C-1620m)": "Alvium 1800 C-1620m",
    "SWIR filter 1610/90 (custom)": "SWIR filter 1610/90",
    "Optical bench and baffles": "Optical bench and baffles",
    "Payload controller (CM4 on custom carrier)": "Payload controller",
    "Independent disposal timer and battery": "Independent deorbit timer",
    "Payload harness": "Payload harness",
}


async def _s2_readiness(api: _Api, seed: NfiSeed) -> None:
    """3.L7: ``risks.yaml`` ``readiness.trl``: TRL targets at PDR and CDR and the maturation text per
    element (``performance.trl_target_pdr`` / ``trl_target_cdr`` / ``trl_maturation`` /
    ``readiness_item``); "All other units" goes on every other space component."""
    rows = load("risks")["readiness"]["trl"]
    comps = {n: e for n, e in seed.elements.items() if e.get("element_type") == "component"
             and (e.get("segment") or "space") == "space"}
    done: set[str] = set()
    other = None
    for r in rows:
        prefix = READINESS_ITEMS.get(r["item"])
        if prefix is None:
            other = r
            continue
        hits = [n for n in comps if n.startswith(prefix)]
        if len(hits) != 1:
            raise SeedError(f"readiness item {r['item']!r} matches {hits}")
        done.add(hits[0])
        await _readiness_patch(api, seed, hits[0], r)
    if other is not None:
        for n in comps:
            if n not in done:
                await _readiness_patch(api, seed, n, other)


async def _readiness_patch(api: _Api, seed: NfiSeed, name: str, r: dict) -> None:
    e = seed.elements[name]
    cur = await api.call("GET", f"/api/elements/{e['id']}")
    perf = {**(cur.get("performance") or {}), "trl_target_pdr": int(r["target_pdr"]), "trl_target_cdr": int(r["target_cdr"]),
            "trl_maturation": r.get("maturation", ""), "readiness_item": r["item"]}
    seed.elements[name] = await api.call("PATCH", f"/api/elements/{e['id']}",
                                         {"performance": perf, "version": cur.get("version")})


async def _s2_conops_scenarios(api: _Api, seed: NfiSeed) -> None:
    """3.D5: the 12 ConOps scenarios of ``vv_plan.yaml`` ``conops_scenarios_for_requirements_validation``
    with their requirement codes (resolved when the requirements arrive at S3), in one call."""
    sc = load("vv_plan")["conops_scenarios_for_requirements_validation"]
    res = await api.post(f"/api/studies/{seed.study_id}/conops/scenarios/import", {"scenarios": sc})
    seed.report["conops_scenarios"] = res["counts"]["total"]


async def _s3_risks(api: _Api, seed: NfiSeed) -> None:
    """3.D6: the residual L × C and the owner seat (from the v2 owner label) of every v2 risk, in
    one call, on the risks the loop in ``_s3`` posted (same order, so the same RSK ids)."""
    rows = load("risks")["risks"]
    patch = [{"id": posted["id"], "residual_likelihood": int(r["residual"][0]), "residual_consequence": int(r["residual"][1]),
              "owner_seat": r.get("owner", "")} for posted, r in zip(seed.risks, rows) if r.get("residual")]
    res = await api.post(f"/api/studies/{seed.study_id}/risks/bulk-update", {"risks": patch})
    if res["missing"]:
        raise SeedError(f"risks bulk-update: {res}")
    seed.risks = await api.call("GET", f"/api/studies/{seed.study_id}/risks")


#: 3.D4: the gate each open decision of NUMBERS blocks (v2 REVIEW_READINESS, PDR actions 3, 4, 6)
#: and the PI's ruling on the two PI decisions (PI_DECISIONS: 13 MB/day after compression; >= 1.3:1)
OPEN_DECISION_GATES = {"D-PI-01": "prr", "D-PI-02": "prr", "D-GND-01": "pdr", "D-GND-02": "pdr",
                       "D-PAY-01": "pdr", "D-COM-01": "pdr"}
PI_RULINGS = {
    "D-PI-01": "PI ruling: keep 13 MB/day of science delivered after lossless compression as the target "
               "(robust to losing a site).",
    "D-PI-02": "PI ruling: lossless compression of at least 1.3:1 is a payload requirement, 1.5:1 the goal, "
               "verified on simulated scenes before CDR.",
}


async def _s3_open_items(api: _Api, seed: NfiSeed) -> None:
    """3.D4: NUMBERS ``open_decisions`` in one call (D-PI-01/02 closed by the PI ruling; D-GND-01/02,
    D-PAY-01, D-COM-01 open, blocking the PDR); then the T-07 radio decision becomes conditional:
    "450.25 MHz receive edge confirmed", fallback AX100UL + R0405, risks RSK-001 and RSK-010."""
    sid = seed.study_id
    items = [{**d, "blocks_gate": OPEN_DECISION_GATES.get(d["id"], ""),
              **({"status": "closed", "resolution": PI_RULINGS[d["id"]]} if d["id"] in PI_RULINGS else {})}
             for d in load("NUMBERS")["open_decisions"]]
    res = await api.post(f"/api/studies/{sid}/open-items/import", {"items": items})
    seed.report["open_items"] = len(res["added"])
    seed.trades["T-07"] = await api.call("PUT", f"/api/studies/{sid}/trades/T-07/condition", {
        "condition": "450.25 MHz receive edge confirmed by the radio vendor", "fallback": "AX100UL + R0405",
        "risks": ["RSK-001", "RSK-010"], "blocks_gate": "pdr"})


#: 3.L4: the impact-preview specs of the change records, read from their ``impact`` lines in
#: ``risks.yaml``: ECP-01 "payload allocation 0.76 -> 0.82 kg; imaging power -1.1 W" (the second
#: IMX992 camera draws 2.7 W where the VNIR camera drew 3.8 W, ``modes.yaml``); ECP-02 "nominal
#: 590 km, acceptable injection altitude 550-600 km" (the low end is the case that moves numbers)
CHANGE_PREVIEWS = {
    "ECP-01": [{"kind": "allocation", "element": "payload", "resource": "mass", "from": 0.76, "value": 0.82},
               {"kind": "mode_member", "mode": "imaging", "element": "Alvium 1800 C-1620m", "power_w": 2.7}],
    "ECP-02": [{"kind": "orbit", "altitude_km": 550}],
}


#: the requirement edits an approved change makes (change control ``data.apply``, fields in
#: ``services/change_control.APPLY_FIELDS``). ECP-02 widens the launch request from "590 km" to
#: "590 km nominal, 550-600 km acceptable": the launch-request row names the range, the orbit row
#: records why its 520 km perigee floor still holds, and the swath row is restated at the bottom of
#: the range, where it just meets 140 km (140.5 km). ECP-01 is rejected on camera, so it has none.
CHANGE_APPLY = {
    "ECP-02": [
        {"code": "SEG-LS-02",
         "text": "The launch request shall specify a sun-synchronous orbit with nominal altitude 590 km and an "
                 "acceptable injection altitude of 550 to 600 km, apogee at most 600 km including dispersion, "
                 "inclination error at most 0.15 deg and a daylight descending node at 10:30 ±30 min local time.",
         "acceptance": "590 km nominal and 550-600 km acceptable injection altitude requested, apogee <= 600 km, "
                       "confirmed by review in RV-PDR-LCH",
         "rationale": "Secondary slot: RAAN not guaranteed; the request is the only lever on apogee and LTAN drift. "
                      "ECP-02 (approved at SRR): accepting 550-600 km widens the rideshare options; at 550 km the "
                      "no-sail lifetime in a strong cycle is 4.1 y and contact time stays >= 117.6 min/day."},
        {"code": "MIS-COV-03",
         "rationale": "ISED April 2026 conditions require propulsion above 600 km apogee (research: mission analysis "
                      "R7). ECP-02 (approved at SRR): the launch request asks for 590 km nominal and accepts "
                      "550-600 km; the 520 km perigee floor covers the whole range."},
        {"code": "PAY-OPT-04",
         "text": "The common-grid swath of the two bands shall be at least 140 km at nadir over the accepted "
                 "injection range 550-600 km.",
         "acceptance": ">= 140 km common swath at 550 km (worst case of the range), shown by analysis in AN-PAY",
         "rationale": "SWIR swath 150.7 km and VNIR 172.3 km at 590 km; the revisit analysis assumed 150 km. "
                      "ECP-02: at 550 km the common swath is 140.5 km, which just meets the requirement."},
    ],
}


#: the review each change record is decided at (v2 REVIEW_READINESS; PI decision 2): ECP-01 at the
#: PDR (NIR filter quote and breadboard), ECP-02 at the SRR (the launch request), CR-V2 approved
#: with the allocated baseline at the PDR
CHANGE_GATES = {"ECP-01": "pdr", "ECP-02": "srr", "CR-V2": "pdr"}


async def _s3_changes(api: _Api, seed: NfiSeed) -> None:
    """3.L4: ``risks.yaml`` ``configuration_management.change_records``: ECP-01, ECP-02, CR-V2, in
    one call, with their impact-preview specs and decision gates. Imported as proposed: the
    walkthrough decides ECP-01 and ECP-02 on camera (change control, agent D)."""
    recs = [{**r, "decision_gate": CHANGE_GATES.get(r["id"], r.get("decision_gate")),
             **({"apply": CHANGE_APPLY[r["id"]]} if r["id"] in CHANGE_APPLY else {})}
            for r in load("risks")["configuration_management"]["change_records"]]
    rep = await api.post(f"/api/studies/{seed.study_id}/changes/import", {"records": recs, "previews": CHANGE_PREVIEWS})
    seed.report["changes"] = {"created": rep["created"], "updated": rep["updated"]}


async def _s3_validation(api: _Api, seed: NfiSeed) -> None:
    """3.S5 (S): the v2 validation plan V1–V7 (``vv_plan.yaml``) and the 12 need-validation rows
    (``stakeholders.yaml``) in one call; the MOEs tie each activity to its objectives."""
    sh = load("stakeholders")
    seed.report["validation"] = await api.post(f"/api/studies/{seed.study_id}/validation/import", {
        "validation_plan": load("vv_plan")["validation_plan"], "need_validation": sh["need_validation"],
        "moes": sh["moes"], "replace": True})


async def _s3_assumptions(api: _Api, seed: NfiSeed) -> None:
    """3.S6 (S): the ``[ASSUMPTION]`` tags of ``budgets.yaml`` and the requirement rows whose
    ``open_item_note`` names an assumption, in one call (the register merges a budget tag with the
    requirement row it names)."""
    keep = ("id", "rationale", "open_item_note", "budget_ref", "allocation", "subsystem")
    rows = [{k: r.get(k) for k in keep} for r in load("requirements")["requirements"] if r.get("open_item_note")]
    res = await api.post(f"/api/studies/{seed.study_id}/assumptions/import",
                         {"budgets": load("budgets"), "requirements": rows, "replace": True})
    seed.report["assumptions"] = len(res["items"])


#: wave 3 (3.H6): the four negotiation scenes and the option each ends on (PI: all four in the
#: walkthrough, each signed by every involved seat); the recording seed leaves them to the team
NEGOTIATIONS = (("N1", "keep"), ("N3", "keep"), ("N7", "hold"), ("GS4", "with"))


async def _s3_negotiations(api: _Api, seed: NfiSeed) -> None:
    """Negotiation records from the four templates: N1 (science volume and downlink), N3 (payload
    peak and imaging duty against the battery), N7 (mass envelopes) and GS4 (the ground-station
    ripple), proposed with their options computed from the study. Not in the recording seed (the
    scenes are filmed); ``_s4_negotiations`` recomputes the options on the full S4 design and signs."""
    if seed.recording:
        return
    for code, _opt in NEGOTIATIONS:
        rec = await api.post(f"/api/studies/{seed.study_id}/negotiations?live=false", {"template": code})
        seed.negotiations[code] = rec


async def _s4_negotiations(api: _Api, seed: NfiSeed) -> None:
    """Wave 3 (3.H6): the S3 records with their options recomputed on the S4 design (housekeeping,
    products, stations), the option of the baseline chosen and every seat's sign-off."""
    if seed.recording:
        return
    sid = seed.study_id
    for code, opt in NEGOTIATIONS:
        rec = seed.negotiations.get(code)
        if not rec:
            continue
        url = f"/api/studies/{sid}/negotiations/{rec['id']}"
        rec = await api.call("PATCH", f"{url}?live=false", {"recompute_options": True})
        if any(o.get("key") == opt for o in rec["options"]):
            rec = await api.call("PATCH", f"{url}?live=false", {"chosen_option": opt})
        for seat in rec["seats"]:
            rec = await api.post(f"{url}/signoff?live=false",
                                 {"seat": seat, "by": "seed", "note": "baseline"})
        seed.negotiations[code] = rec


async def _s4_ait_v2(api: _Api, seed: NfiSeed) -> None:
    """3.A4: the 6 models of the v2 model philosophy and the 75 verification events of
    ``vv_plan.yaml`` with their requirements, as test-matrix events (replacing the default proposal
    of ``ait/propose``); the requirement rows' ``verification_event`` names them."""
    res = await api.post(f"/api/studies/{seed.study_id}/ait/import", {"plan": load("vv_plan"), "replace_proposed": True})
    seed.report["ait_v2"] = {"models": len(res["models"]), "events": len(res["tests"])}


#: vv_plan.yaml ``matrix`` stage (the review the check closes at) -> verification stage
VV_STAGE = {"PRR": "development", "SRR": "development", "PDR": "development", "CDR": "development",
            "QR": "qualification", "AR": "acceptance", "IOV": "in_orbit"}
#: ... and the entry's close-out review (PRR and SRR checks close by the PDR at the latest)
VV_PHASE = {"PRR": "PDR", "SRR": "PDR", "PDR": "PDR", "CDR": "CDR", "QR": "QR", "AR": "AR", "IOV": "IOV"}
#: vv_plan.yaml models -> the model or item named on an entry
VV_MODEL = {"design": "design files", "GS": "ground segment", "BB+EM": "BB, EM"}
#: the model philosophy of vv_plan.yaml (BB, EM and flat-sat, PFM; no qualification model), as the team records it
VV_PHILOSOPHY = {
    "philosophy": "protoflight",
    "rationale": "One flight spacecraft and no separate qualification model. The units with the least heritage, the "
                 "payload camera chain and the disposal timer, retire their risk on breadboards (TRL 4 to 5, month 6) "
                 "and on the engineering model and flat-sat (TRL 6 before CDR, month 18), where every subsystem also "
                 "has its functional, interface and deployment tests and the software runs on the simulator. The "
                 "protoflight model then takes qualification levels at acceptance durations (month 30), and the "
                 "launch provider shakes the integrated deployer at acceptance level.",
}


def vv_entry(m: dict, ev: dict | None) -> dict:
    """One ``vv_plan.yaml`` matrix row as a verification entry (method, level, stage, what will be
    done, criterion, role, model). A mission-level check made in orbit (stage IOV or the flight
    model) is at the in-orbit level; other mission-level checks look at the whole system."""
    lv = m.get("verification_level") or m.get("level")
    if lv == "mission":
        lv = "in_orbit" if m.get("stage") == "IOV" or m.get("model") == "flight" else "segment"
    elif lv == "system":
        lv = "spacecraft"
    what = str((ev or {}).get("description") or "").strip()
    return {"method": m["method"], "level": lv, "stage": VV_STAGE[m["stage"]], "phase": VV_PHASE[m["stage"]],
            "activity": f"{m['event']}: {what}" if what else m["event"],
            "acceptance_criterion": m.get("acceptance") or "", "role": m.get("owner_seat"),
            "item_model": VV_MODEL.get(m.get("model"), m.get("model"))}


#: stakeholder needs (vv_plan.yaml ``need_validation``; the activities V1-V7 of ``validation_plan``,
#: whose ``exit`` is the criterion): (validation activity or None, method, level, stage, review,
#: what will be done, criterion when there is no activity, role)
NEED_CHECKS: dict[str, list[tuple]] = {
    "SN-01": [("V1", "R", "segment", "development", "PDR", "Sponsor review of the mission need and objectives", None, "customer"),
              ("V7", "R", "in_orbit", "in_orbit", "IOV", "Mission results review at the end of year 1: the MOEs measured against the need", None, "customer")],
    "SN-02": [("V1", "R", "segment", "development", "PDR", "Walkthrough of the need, objectives and MOEs with community representatives", None, "customer"),
              ("V3", "R", "segment", "acceptance", "AR", "Simulated products for every site reviewed by the communities", None, "customer"),
              ("V6", "R", "in_orbit", "in_orbit", "IOV", "Seasonal assessment by the site communities", None, "customer")],
    "SN-03": [("V1", "R", "segment", "development", "PDR", "Science requirements review", None, "customer"),
              ("V3", "R", "segment", "development", "CDR", "Simulated products from Sentinel-2 and Landsat reviewed by the science team", None, "customer"),
              ("V5", "T", "in_orbit", "in_orbit", "IOV", "Same-day matchups with Sentinel-2 and Landsat before commissioning closes", None, "customer")],
    "SN-04": [("V2", "R", "segment", "development", "PDR", "Each ConOps scenario traced through the requirements with the operators", None, "customer"),
              ("V4", "T", "segment", "pre_launch", "FRR", "Operational rehearsals on the simulator and the flight model: cold start, nominal day, Safe entry and recovery, station outage, sail ARM/FIRE with two operators", None, "customer")],
    "SN-05": [("V1", "R", "segment", "development", "PDR", "Review of the pre-consultation records", None, "team_leader"),
              (None, "I", "segment", "pre_launch", "FRR", "Inspection of the licences granted", "Every licence granted at least 12 months before launch", "team_leader")],
    "SN-06": [("V1", "R", "segment", "development", "PDR", "Team review of the interfaces and the schedule, with a role retrospective at each gate", None, "team_leader")],
    "SN-07": [("V3", "T", "segment", "acceptance", "AR", "Catalogue test with an outside user: find, download without registration and read the products", None, "customer"),
              ("V7", "R", "in_orbit", "in_orbit", "IOV", "Catalogue usage statistics reviewed in Phase E", None, "customer")],
    "SN-08": [(None, "I", "segment", "development", "CDR", "Inspection of the launch ICD signed by both sides", "Launch ICD signed by the launch provider and the team", "team_leader"),
              (None, "I", "segment", "acceptance", "AR", "Inspection of the acceptance data package accepted by the launch provider", "Acceptance data package accepted", "team_leader")],
    "SN-09": [("V1", "R", "segment", "development", "CDR", "Site agreements drafted with each community's governance", None, "customer"),
              ("V6", "R", "in_orbit", "in_orbit", "IOV", "Record of releases checked against each site agreement", None, "customer")],
    "SN-10": [("V3", "R", "segment", "acceptance", "AR", "Simulated products reviewed in each community's language", None, "customer"),
              ("V6", "R", "in_orbit", "in_orbit", "IOV", "Seasonal assessment (SEG-US-10)", None, "customer")],
    "SN-11": [(None, "A", "segment", "development", "PDR", "Disposal analysis with ESA DRAMA or NASA DAS", "Re-entry within 5 years with probability >= 0.90; casualty risk <= 1 in 10 000", "mission_analyst"),
              (None, "I", "segment", "pre_launch", "FRR", "Inspection of the registration with a conjunction-assessment service", "Registered at least 90 days before launch", "mission_analyst")],
    "SN-12": [(None, "I", "segment", "pre_launch", "FRR", "Inspection of the siting consultation records of each station", "Consultation complete, or a documented exemption, for every station at least 12 months before launch", "comms_engineer")],
}

#: the must-have mission requirements whose ``vv_plan.yaml`` check closes at PDR or CDR get the check
#: that reaches acceptance or orbit (owner ruling 1, 11 December 2026), from the plan's own in-orbit
#: events (IOV-COM, IOV-OPS) and validation activities (V4, V6), and, for a filing, the inspection of
#: the documents before shipment: (method, level, stage, review, what will be done, criterion, model)
MUST_HAVE_PATHS: dict[str, tuple] = {
    "MIS-COV-02": ("T", "in_orbit", "in_orbit", "IOV", "IOV-COM: first images at low sun elevation checked in commissioning", "A usable daytime image at >= 15 deg sun elevation", "flight"),
    "MIS-COV-04": ("T", "in_orbit", "in_orbit", "IOV", "IOV-COM: orbit determination after injection, local time of the descending node", "Descending node between 09:30 and 13:30 local time", "flight"),
    "MIS-DIS-01": ("A", "in_orbit", "in_orbit", "IOV", "IOV-OPS: orbit decay tracked after the sail deploys, compared with the predicted re-entry", "Decay consistent with re-entry within 5 years at probability >= 0.90", "flight"),
    "MIS-DIS-03": ("T", "spacecraft", "acceptance", "AR", "Disposal timer and autonomous trigger run in the PFM functional test before shipment", "Disposal starts within 90 days of the end of life, also with no ground contact", "PFM"),
    "MIS-DIS-04": ("T", "in_orbit", "in_orbit", "IOV", "IOV-OPS: after the sail deploys, the stations listen for the spacecraft", "No transmission received after passivation", "flight"),
    "MIS-IF-06": ("R", "in_orbit", "in_orbit", "IOV", "V6: the record of releases checked against each site agreement", "Every release, embargo or withholding as the site agreement sets out", "flight"),
    "MIS-LIF-01": ("R", "in_orbit", "in_orbit", "IOV", "IOV-OPS: operations records in Phase E", ">= 24 months of science operations after commissioning", "flight"),
    "MIS-OPS-02": ("T", "in_orbit", "in_orbit", "IOV", "IOV-OPS: planned acquisitions through a planned 48 h gap in ground contact", "Acquisitions continue for >= 48 h without contact", "flight"),
    "MIS-VAL-02": ("R", "segment", "acceptance", "AR", "V4: the ConOps scenarios rehearsed on the simulator and the flight model; the trace reviewed again before AR", "Every scenario covered and rehearsed; gaps raised as requirement changes", "flight"),
    "REG-DEB-01": ("I", "segment", "acceptance", "AR", "Inspection of the debris mitigation assessment as filed, final issue", "DRAMA or DAS assessment on file, updated after CDR", "design files"),
    "REG-DEB-03": ("I", "segment", "acceptance", "AR", "Inspection of the casualty risk in the filed debris mitigation assessment", "Casualty risk <= 1 in 10 000", "design files"),
    "REG-DEB-04": ("I", "spacecraft", "acceptance", "AR", "Inspection of the PFM before shipment: covers, pins and the stowed sail retained", "No object larger than 1 mm can be released", "PFM"),
    "REG-EXP-01": ("I", "segment", "acceptance", "AR", "Inspection of the export classification on file in the acceptance data package", "Written ECCN from the supplier on file", "design files"),
    "REG-RSS-01": ("I", "segment", "acceptance", "AR", "Inspection of the RSSSA application record", "Submitted >= 24 months before launch, with the three plans", "design files"),
    "REG-RSS-02": ("I", "segment", "acceptance", "AR", "Inspection of the transmittals of the PDR and CDR reports", "Each sent <= 45 days after its review", "design files"),
    "REG-RSS-04": ("T", "in_orbit", "in_orbit", "IOV", "IOV-COM: payload data received encrypted; access to the ground store checked", "Encrypted on the link and access-controlled on the ground, as the Data Protection Plan sets out", "flight"),
    "REG-SPC-01": ("I", "segment", "acceptance", "AR", "Inspection of the ISED pre-consultation record", "Held before 31 March 2027", "design files"),
    "REG-SPC-02": ("I", "segment", "acceptance", "AR", "Inspection of the ITU advance publication and agreement-seeking record", "Submitted >= 30 months before launch", "design files"),
    "REG-SPC-03": ("I", "segment", "acceptance", "AR", "Inspection of the ISED space station licence application record", "Submitted >= 24 months before launch, with the debris plan and the Annex C link budgets", "design files"),
    "REG-SPC-05": ("I", "segment", "acceptance", "AR", "Inspection of the antenna-siting consultation records", "Complete, or exempted, for every station >= 12 months before launch", "design files"),
    "REG-SPC-06": ("T", "in_orbit", "in_orbit", "IOV", "IOV-COM: downlink spectrum measured at a station against the licence", "Frequencies, bandwidths and powers within the ISED licences", "flight"),
}

#: the interface requirements the tool generates from the accepted interfaces (IR-…): the method
#: their record names, done on the engineering model (tests, inspections) or the design (analyses)
IR_CHECK = {"T": ("Integration test on the engineering model and flat-sat where the two sides meet", "EM"),
            "I": ("Inspection of the engineering model against the ICD", "EM"),
            "A": ("Analysis of the interface in the thermal model", "design files"),
            "R": ("Review of both sides against the ICD", "design files")}


_STAGE_RANK = {"development": 0, "qualification": 1, "acceptance": 2, "pre_launch": 3, "in_orbit": 4}
_RECORD_REVIEW = {"qualification": "QR", "acceptance": "AR", "pre_launch": "AR", "in_orbit": "IOV"}


def record_stage(code: str) -> str | None:
    """The review the requirement record closes at once ``_s4_verification`` has written its entries
    (the record follows the decided entries: the latest stage, routers/verification._sync_record).
    A check of the plan that closes at PRR or SRR is recorded as closing by the PDR."""
    plan = load("vv_plan")
    m = next((r for r in plan["matrix"] if r["id"] == code), None)
    es: list[tuple[str, str]] = []                          # (stage, review)
    if m is not None:
        es.append((VV_STAGE[m["stage"]], VV_PHASE[m["stage"]]))
    if code in MUST_HAVE_PATHS:
        es.append((MUST_HAVE_PATHS[code][2], MUST_HAVE_PATHS[code][3]))
    es += [(c[3], c[4]) for c in NEED_CHECKS.get(code, [])]
    if code.startswith("OBJ-"):
        es.append(("in_orbit", "IOV"))
    if code.startswith("IR-"):                              # the tool's interface requirements: IR_CHECK
        es.append(("development", "CDR"))
    if not es:
        return None
    st, rv = max(es, key=lambda e: _STAGE_RANK[e[0]])
    return _RECORD_REVIEW.get(st) or ("PDR" if rv == "PDR" else "CDR")


async def _s4_verification(api: _Api, seed: NfiSeed) -> None:
    """Verification planning (winter 2027; owner rulings of 11 December 2026): every requirement
    says how it will be verified, as ``vv_plan.yaml`` ``matrix`` decides it (one person's entry
    each, in the campaign of its verification event), and the model philosophy of the plan is
    recorded with its reason. The PDR checklist reads both (PDR-EC-09, PDR-EC-10)."""
    sid = seed.study_id
    plan = load("vv_plan")
    events = {e["id"]: e for e in plan["events"]}
    campaigns = {c["code"]: c["id"] for c in (await api.call("GET", f"/api/studies/{sid}/test-plan"))["campaigns"]}
    by_campaign: dict[str, list[str]] = {}
    n = 0
    for m in plan["matrix"]:
        rid = seed.requirements.get(m["id"])
        if rid is None:
            continue
        res = await api.post(f"/api/requirements/{rid}/verification", vv_entry(m, events.get(m.get("event"))))
        n += 1
        cid = campaigns.get(m.get("event"))
        if cid:
            by_campaign.setdefault(cid, []).append(res["entry"]["id"])
    for cid, ids in by_campaign.items():
        await api.post(f"/api/test-plan/campaigns/{cid}/entries", {"add": ids})
    rows = {m["id"]: m for m in plan["matrix"]}
    for code, (meth, lv, st, rv, what, crit, model) in MUST_HAVE_PATHS.items():
        if code in seed.requirements:
            await api.post(f"/api/requirements/{seed.requirements[code]}/verification", {
                "method": meth, "level": lv, "stage": st, "phase": rv, "activity": what, "acceptance_criterion": crit,
                "role": rows[code]["owner_seat"], "item_model": model})
            n += 1
    # the needs, the objectives and the tool's own interface requirements (not in the plan's matrix)
    exits = {v["id"]: v["exit"] for v in plan["validation_plan"]}
    measures = {o["code"]: o["measure"] for o in load("requirements")["objectives"]}
    for q in await api.call("GET", f"/api/requirements/tree?study_id={sid}"):
        code = q.get("code") or ""
        bodies = []
        if code in NEED_CHECKS:
            bodies = [{"method": meth, "level": lv, "stage": st, "phase": rv,
                       "activity": f"{va}: {what}" if va else what, "acceptance_criterion": exits[va] if va else crit,
                       "role": role, "item_model": "flight" if lv == "in_orbit" else "design files"}
                      for va, meth, lv, st, rv, what, crit, role in NEED_CHECKS[code]]
        elif code in measures:
            bodies = [{"method": "R", "level": "in_orbit", "stage": "in_orbit", "phase": "IOV",
                       "activity": "V7: mission results review, the objective's measures from the first year of operations",
                       "acceptance_criterion": measures[code], "role": "customer", "item_model": "flight"}]
        elif code.startswith("IR-") and q.get("verification_method"):
            what, model = IR_CHECK[q["verification_method"][:1].upper()]
            bodies = [{"method": q["verification_method"], "level": "spacecraft", "stage": "development",
                       "activity": what, "acceptance_criterion": "Both sides as the requirement states and the ICD defines",
                       "role": q.get("responsible_position"), "item_model": model}]
        for b in bodies:
            await api.post(f"/api/requirements/{q['id']}/verification", b)
            n += 1
    await api.call("PUT", f"/api/studies/{sid}/test-plan/philosophy", VV_PHILOSOPHY)
    seed.report["verification"] = {"entries": n, "campaigns": len(by_campaign)}


async def _s2_array_generation(api: _Api, seed: NfiSeed) -> None:
    """3.A1: the Power seat's orbit-average end-of-life generation on the selected arrays
    (``NUMBERS.power``: 12.2 W for the body and the two deployed wings, 3.98 W body only), so the
    Modes energy balance and the design loop read the arrays the study chose, not the loop's own
    sizing. Body panels share the body-only figure; the wings share the rest."""
    p = load("NUMBERS")["power"]
    total, body = float(p["eol_generation_w"]["value"]), float(p["body_mounted_only_eol_w"]["value"])
    eq = load("equipment")
    parts = {it["kb"]: it for sub in eq["spacecraft"]["subsystems"] for it in sub["items"] if it.get("kb")}
    share = {"sp-endurosat-3u-body": body, "sp-exa-dmsa-3u-a": total - body}
    for kb, w in share.items():
        it = parts.get(kb)
        el = seed.elements.get(it["name"]) if it else None
        if el is None:
            continue
        cur = await api.call("GET", f"/api/elements/{el['id']}")
        perf = dict(cur.get("performance") or {})
        perf["orbit_average_eol_w"] = round(w / int(it.get("qty") or 1), 4)
        seed.elements[it["name"]] = await api.call("PATCH", f"/api/elements/{el['id']}",
                                                   {"version": cur["version"], "performance": perf})


async def _s0_mission_success(api: _Api, seed: NfiSeed) -> None:
    """3.A1 / 3.A5: the mission-success horizon of MIS-LIF-02 (12 months of science operations
    after commissioning, probability at least 0.80), kept apart from the 3-year design life."""
    await api.call("PUT", f"/api/studies/{seed.study_id}/reliability/horizon",
                   {"success_horizon_months": 12, "reliability_target": 0.80})
