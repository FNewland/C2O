"""WP7 (winter 2027): guided use. The pure modules of frontend/src/guide run under Node's type
stripping (as tests/test_frontend_logic.py does): task-state derivation per role and week,
analysis gating on inputs defined by a person, the trade option list shared by a trade and its
decision, and the help content (both languages, house writing rules, book sections, videos)."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "design" / "frontend" / "src"
NODE = shutil.which("node")


def _node(expr: str, modules=("tasks", "gating", "content", "tradeOptions")):
    if not NODE:
        pytest.skip("node not installed")
    imports = "".join(f"import * as {m} from {json.dumps(str(SRC / 'guide' / (m + '.ts')))};" for m in modules)
    code = f"{imports} console.log(JSON.stringify({expr}))"
    proc = subprocess.run([NODE, "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", code],
                          capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


FACTS = """((over) => Object.assign(tasks.emptyFacts(), { studyExists: true, problem: true, objectives: 2, stakeholders: 2,
  alternativeChosen: true, segments: 5, nonSpaceSegments: 4 }, over))"""
LIST = "((l) => l.map(t => [t.def.id, t.status, t.current, t.progress]))"


def _by_id(rows):
    return {r[0]: r for r in rows}


# ── task state ────────────────────────────────────────────────────────────────

def test_a_customer_in_week_2_is_told_to_write_needs():
    rows = _by_id(_node(f"{LIST}(tasks.deriveTasks({FACTS}({{}}), {{roles: ['customer'], week: 2}}))"))
    assert rows["w1.need"][1] == "done" and rows["w1.create"][1] == "done"
    assert rows["w2.needs"][1] == "ready" and rows["w2.needs"][2] is True
    assert rows["w2.needs"][3] == [0, 3]             # two stakeholder groups, and every need with a measure
    assert rows["w2.needs.review"][1] == "waiting"          # opens when the needs exist
    assert rows["w3.customer"][1] == "later"                 # next week: outline only
    assert "w2.orbit" not in rows                            # another role's task is not listed


def test_a_task_opens_when_its_inputs_exist():
    base = f"{FACTS}({{stakeholdersWithNeeds: 2, needs: 4, doneMarks: {{'w2.needs.review': {{by: 'Ana'}}}}}})"
    rows = _by_id(_node(f"{LIST}(tasks.deriveTasks({base}, {{roles: ['mission_analyst'], week: 2}}))"))
    assert rows["w2.orbit"][1] == "waiting"
    missing = _node(f"tasks.deriveTasks({base}, {{roles: ['mission_analyst'], week: 2}}).find(t => t.def.id === 'w2.orbit').missing")
    assert {m["input"] for m in missing} == {"payload.performance", "mission.lifetime"}
    assert missing[0]["from"] == ["payload_lead"]
    ready = base.replace("doneMarks:", "inputs: {'payload.performance': 'defined', 'mission.lifetime': 'default_accepted'}, doneMarks:")
    rows = _by_id(_node(f"{LIST}(tasks.deriveTasks({ready}, {{roles: ['mission_analyst'], week: 2}}))"))
    assert rows["w2.orbit"][1] == "ready"
    assert rows["w2.blocks"][2] is True and rows["w2.modes"][1] == "ready"    # the first ready task of the week is current


def test_the_orbit_task_is_done_only_with_a_decided_trade_and_a_confirmed_orbit():
    f = (f"{FACTS}({{inputs: {{'payload.performance': 'defined', 'mission.lifetime': 'defined', orbit: 'defined'}},"
         "trades: [{id: 'T-M01', title: 'Operational orbit', level: 'mission', seat: 'mission_analyst', tool: 'orbit', decided: DEC, rationale: DEC, options: 3}]})")
    rows = _by_id(_node(f"{LIST}(tasks.deriveTasks({f.replace('DEC', 'false')}, {{roles: ['mission_analyst'], week: 2}}))"))
    assert rows["w2.orbit"][1] != "done" and rows["w2.orbit"][3] == [1, 2]
    rows = _by_id(_node(f"{LIST}(tasks.deriveTasks({f.replace('DEC', 'true')}, {{roles: ['mission_analyst'], week: 2}}))"))
    assert rows["w2.orbit"][1] == "done"


def test_iteration_comes_back_as_a_recheck_task():
    """The orbit changed after the power sizing: the sizing task asks to be checked again."""
    f = (f"{FACTS}({{inputs: {{orbit: ORBIT, modes: 'defined', 'budget.power': 'defined'}}, options: 1,"
         "subsystems: {power: {id: 'e', name: 'EPS', hasNumbers: true, children: 0, childrenSized: 0, childrenCovered: 0, childrenOpen: 0, requirements: 1, interfaces: 0, interfacesSuggested: 0, conflictsOpen: 0}},"
         "decisionsRecorded: ['D-3.1-EPS'],"
         "analyses: {mission_simulation: {status: 'ok', stale: STALE, gateOpen: true}}})")
    who = "{roles: ['power_engineer'], week: 3}"
    ok = _by_id(_node(f"{LIST}(tasks.deriveTasks({f.replace('ORBIT', repr('defined')).replace('STALE', 'false')}, {who}))"))
    assert ok["w3.size:power_engineer"][1] == "done"
    changed = f.replace("ORBIT", repr("changed")).replace("STALE", "true")
    rows = _by_id(_node(f"{LIST}(tasks.deriveTasks({changed}, {who}))"))
    assert rows["w3.size:power_engineer"][1] == "recheck"
    t = _node(f"tasks.deriveTasks({changed}, {who}).find(t => t.def.id === 'w3.size:power_engineer')")
    assert t["changed"] == ["orbit"] and t["stale"] is True
    # the architecture rested on the orbit too; the first recheck in order is the current task
    assert rows["w3.arch:power_engineer"][1] == "recheck" and rows["w3.arch:power_engineer"][2] is True


def test_merged_roles_of_a_six_role_room_get_both_task_lists():
    rows = _node(f"{LIST}(tasks.deriveTasks({FACTS}({{}}), {{roles: ['power_engineer+thermal_engineer'], week: 3}}))")
    ids = [r[0] for r in rows]
    assert "w3.read:power_engineer" in ids and "w3.read:thermal_engineer" in ids
    assert "w3.read:aocs_engineer" not in ids
    assert _node("tasks.splitRoles(['team_leader+systems_engineer', 'customer', null])") == ["team_leader", "systems_engineer", "customer"]


def test_the_instructor_unlocks_a_week_ahead_and_sees_every_role():
    rows = _by_id(_node(f"{LIST}(tasks.deriveTasks({FACTS}({{}}), {{roles: ['customer'], week: 2, unlocked: [3]}}))"))
    assert rows["w3.customer"][1] == "ready"
    n_all = _node(f"tasks.deriveTasks({FACTS}({{}}), {{roles: [], week: 5, instructor: true}}).length")
    assert n_all == _node("tasks.TASKS.length")
    assert _node(f"tasks.deriveTasks({FACTS}({{}}), {{roles: ['observer'], week: 5}}).length") == 0


def test_the_current_task_prefers_the_week_the_class_is_on_and_keeps_closing_tasks_last():
    f = f"{FACTS}({{logbook: {{count: 3, unsaved: 3}}}})"
    rows = _node(f"{LIST}(tasks.deriveTasks({f}, {{roles: ['power_engineer'], week: 3}}))")
    cur = [r for r in rows if r[2]]
    assert len(cur) == 1 and cur[0][0] == "w3.read:power_engineer"
    by = _by_id(rows)
    assert by["w2.log"][1] == "ready" and by["w2.log"][2] is False
    # a person may pick another workable task; a later-week pick falls back to the derived one
    assert _node(f"tasks.currentTask(tasks.deriveTasks({f}, {{roles: ['power_engineer'], week: 3}}), 'w2.log').def.id") == "w2.log"
    assert _node(f"tasks.currentTask(tasks.deriveTasks({f}, {{roles: ['power_engineer'], week: 3}}), 'w5.pdr').def.id") == "w3.read:power_engineer"


def test_a_task_closed_by_hand_is_done_and_a_done_task_without_a_decision_is_flagged():
    f = f"{FACTS}({{stakeholdersWithNeeds: 2, needs: 3, doneMarks: {{'w2.needs.review': {{by: 'Ana', role: 'customer'}}}}}})"
    t = _node(f"tasks.deriveTasks({f}, {{roles: ['customer'], week: 2}}).find(t => t.def.id === 'w2.needs.review')")
    assert t["status"] == "done" and t["closedBy"]["by"] == "Ana" and t["decisionOpen"] is True
    f2 = f.replace("doneMarks:", "decisionsRecorded: ['D-1.4-OBJECTIVES'], doneMarks:")
    assert _node(f"tasks.deriveTasks({f2}, {{roles: ['customer'], week: 2}}).find(t => t.def.id === 'w2.needs.review').decisionOpen") is False


def test_focus_tabs_follow_the_task():
    assert _node("tasks.focusTabs({def: tasks.TASK_BY_ID['w2.orbit']})") == ["decide", "analyses"]
    assert _node("tasks.TASK_BY_ID['w2.orbit'].sections") == ["orbit-trade", "trades"]
    assert _node("tasks.focusTabs(undefined)") == []


# ── analysis gating ───────────────────────────────────────────────────────────

WIZARD = """{study: {requirements: {spacecraft_class: 'nano', design_lifetime_years: 3, target_mass_kg: 6,
  orbit: {orbit_type: 'sso', altitude_km: 500, inclination_deg: 97.39, ltan: '10:30'},
  payloads: [{name: 'Payload', mass_kg: 1, power_w: 10, data_rate_mbps: 10, duty_cycle_percent: 25, pointing_accuracy_deg: 1}], link: {}}},
  elements: [{id: 'p', element_type: 'subsystem', subsystem_domain: 'power', mass_kg: 0.6, power_avg_w: 0.5},
             {id: 'a', element_type: 'subsystem', subsystem_domain: 'adcs', mass_kg: 0.5, power_avg_w: 1.5}], modes: [], stationsSelected: []}"""


def test_a_study_fresh_from_the_wizard_may_run_nothing():
    for a in ("design_loop", "mission_simulation", "ground_segment", "physics", "vv", "fmeca"):
        g = _node(f"gating.analysisGate('{a}', gating.readInputValues({WIZARD}), {{}})")
        assert g["canRun"] is False, a
        assert _node(f"gating.showResults(gating.analysisGate('{a}', gating.readInputValues({WIZARD}), {{}}))") is False
    g = _node(f"gating.analysisGate('mission_simulation', gating.readInputValues({WIZARD}), {{}})")
    states = {l["key"]: l["state"] for l in g["lines"]}
    assert states["orbit"] == "unconfirmed"        # a value is there; nobody said it is theirs
    assert states["modes"] == "missing"
    assert states["budget.power"] == "unconfirmed"
    offer = {l["key"]: l["canOfferDefault"] for l in g["lines"]}
    assert offer == {"orbit": True, "modes": True, "budget.power": True, "payload.resources": True, "ground.stations": True}


def test_confirming_or_accepting_a_default_opens_the_gate_and_a_later_change_closes_it():
    vals = f"gating.readInputValues({WIZARD})"
    acks = ("{orbit: {state: 'defined', value: V.orbit, by: 'Ana', role: 'mission_analyst'},"
            " modes: {state: 'default_accepted', value: null, by: 'Ana'},"
            " 'budget.power': {state: 'default_accepted', value: V['budget.power'], by: 'Bram', role: 'power_engineer'}}")
    g = _node(f"((V) => gating.analysisGate('mission_simulation', V, {acks}))({vals})")
    assert g["canRun"] is True and g["blocking"] == []
    assert {l["key"]: l["state"] for l in g["lines"] if l["required"]} == {
        "orbit": "defined", "modes": "default_accepted", "budget.power": "default_accepted"}
    moved = WIZARD.replace("altitude_km: 500", "altitude_km: 590")
    g = _node(f"((V, W) => gating.analysisGate('mission_simulation', W, {acks}))({vals}, gating.readInputValues({moved}))")
    assert g["canRun"] is False and [l["key"] for l in g["changed"]] == ["orbit"]


def test_a_missing_input_with_no_fallback_cannot_be_defaulted():
    g = _node("gating.analysisGate('vv', gating.readInputValues({}), {'requirements.thresholds': {state: 'default_accepted'}})")
    assert g["canRun"] is False and g["lines"][0]["state"] == "missing" and g["lines"][0]["canOfferDefault"] is False


def test_every_analysis_states_purpose_inputs_outputs_and_the_decision_it_informs():
    specs = _node("gating.ANALYSES")
    inputs = _node("gating.INPUTS")
    assert set(specs) == {"design_loop", "mission_simulation", "ground_segment", "physics", "vv", "fmeca"}
    for a, s in specs.items():
        for lang in ("en", "fr"):
            assert len(s["purpose"][lang]) > 40 and len(s["informs"][lang]) > 15, a
            assert all(len(o[lang]) > 8 for o in s["outputs"]) and s["outputs"], a
        assert s["required"] and s["decisions"] and s["book"].startswith("§"), a
        for k in [*s["required"], *s["optional"]]:
            assert k in inputs and inputs[k]["owners"] and inputs[k]["where"]["label"]["fr"], (a, k)


def test_domain_names_and_fingerprints():
    assert _node("['eps', 'ADCS', 'comms', 'obdh', 'structures', 'thermal'].map(d => gating.domainOf({subsystem_domain: d}))") == \
        ["power", "aocs", "ttc", "obc", "structure", "thermal"]
    assert _node("gating.fingerprint({b: 1.0004, a: [2, 1]}) === gating.fingerprint({a: [2, 1], b: 1})") is True
    assert _node("gating.valueText('orbit', {type: 'sso', altitude_km: 590, inclination_deg: 97.75, ltan: '22:30'})") == "SSO, 590 km, 97.75°, LTAN 22:30"


# ── trade options: one list for the trade and the decision ────────────────────

CANDS = """[{name: 'SSO 500 km', orbit_type: 'sso', altitude_km: 500, inclination_deg: 97.4, achievable_gsd_m: 2.7, revisit_days: 194, natural_lifetime_years: 4.3, eclipse_fraction: 0.38, total_score: 0.8},
  {name: 'Polar non-SSO (500 km, 90°)', orbit_type: 'leo', altitude_km: 500, inclination_deg: 90, total_score: 0.8},
  {name: 'Current mission orbit (500 km, 97.4°)', orbit_type: 'sso', altitude_km: 500, inclination_deg: 97.4, total_score: 0.8},
  {name: 'SSO 450 km', orbit_type: 'sso', altitude_km: 450, inclination_deg: 97.2, total_score: 0.77},
  {name: 'SSO 550 km', orbit_type: 'sso', altitude_km: 550, inclination_deg: 97.6, total_score: 0.76},
  {name: 'SSO 400 km', orbit_type: 'sso', altitude_km: 400, inclination_deg: 97.0, total_score: 0.70},
  {name: 'SSO 600 km', orbit_type: 'sso', altitude_km: 600, inclination_deg: 97.8, total_score: 0.68},
  {name: 'SSO 700 km', orbit_type: 'sso', altitude_km: 700, inclination_deg: 98.2, total_score: 0.68},
  {name: 'SSO 800 km', orbit_type: 'sso', altitude_km: 800, inclination_deg: 98.6, total_score: 0.68}]"""


def test_a_subset_of_candidates_is_the_one_list_for_trade_and_decision():
    sel = _node(f"tradeOptions.chosenOptions(tradeOptions.orbitRows({CANDS}), ['k3', 'k0', 'k6'])")
    assert [o["id"] for o in sel] == ["A", "B", "C"]                       # letters follow the table order of the chosen rows
    assert [o["label"] for o in sel] == ["SSO 500 km, 97.4°", "SSO 450 km, 97.2°", "SSO 600 km, 97.8°"]
    trade = _node(f"tradeOptions.tradePayload(tradeOptions.chosenOptions(tradeOptions.orbitRows({CANDS}), ['k3', 'k0', 'k6']))")
    record = _node(f"tradeOptions.decisionOptions(tradeOptions.chosenOptions(tradeOptions.orbitRows({CANDS}), ['k3', 'k0', 'k6']), 'k3')")
    assert [o["label"] for o in trade] == [o["name"].split(" · ", 1)[1] for o in record]     # same options, same order
    assert [o["name"].split(" · ")[0] for o in record] == ["A", "B", "C"]
    assert [bool(o.get("chosen")) for o in record] == [False, True, False]
    assert trade[0]["metrics"]["GSD (m)"] == 2.7 and "Revisit (days)" in trade[0]["metrics"]


def test_duplicates_of_the_current_orbit_are_marked_and_not_preselected():
    rows = _node(f"tradeOptions.orbitRows({CANDS})")
    assert len(rows) == 9
    dup = [r for r in rows if r["duplicateOf"]]
    assert len(dup) == 1 and dup[0]["label"].startswith("Current mission orbit") and dup[0]["duplicateOf"] == "k0"
    assert _node(f"tradeOptions.defaultSelection(tradeOptions.orbitRows({CANDS}))") == []      # the team chooses; nothing is ticked for it
    assert _node(f"tradeOptions.selectionProblem(tradeOptions.orbitRows({CANDS}), ['k0'])") == "few"
    assert _node(f"tradeOptions.selectionProblem(tradeOptions.orbitRows({CANDS}), ['k0', 'k3'])") is None
    assert _node(f"tradeOptions.selectionProblem(tradeOptions.orbitRows({CANDS}), ['k0','k1','k2','k3','k4','k5','k6','k7','k8'])") == "many"


def test_an_existing_trade_supplies_the_decision_options():
    state = "{options: ['A', 'B'], option_labels: {A: '590 km SSO, LTDN 10:30', B: '550 km SSO'}, decision: {selected: 'A'}}"
    rec = _node(f"tradeOptions.decisionOptionsFromTrade({state})")
    assert [o["name"] for o in rec] == ["A · 590 km SSO, LTDN 10:30", "B · 550 km SSO"] and rec[0]["chosen"] is True


# ── help content ──────────────────────────────────────────────────────────────

BANNED_EN = ["crucial", "vital", "robust", "seamless", "leverage", "landscape", "holistic", "nuanced", "genuinely", "truly",
             "pivotal", "realm", "foster", "underscore", "myriad", "paramount", "quietly"]
BANNED_FR = ["crucial", "vital", "robuste", "holistique", "nuancé", "véritablement", "primordial", "il ne s’agit pas de", "non pas"]
REVERSAL = re.compile(r"\b(is|are) not [^.;]{1,60}(, | — |; )(it|they) (is|are)\b|\bnot [^.,;]{1,40} but\b", re.I)


def _texts(obj):
    if isinstance(obj, dict):
        if set(obj) == {"en", "fr"}:
            yield obj
        else:
            for v in obj.values():
                yield from _texts(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _texts(v)


def test_every_task_has_help_in_both_languages_with_a_book_section_and_a_video():
    keys = _node("[...new Set(tasks.TASKS.map(t => t.content))]")
    text = _node("content.TASK_TEXT")
    videos = {p.stem for p in (ROOT / "video" / "storyboards").glob("V-*.yaml")}
    sched = (ROOT / "design" / "docs" / "orbit_north" / "winter2027" / "schedule.yaml").read_text(encoding="utf-8")
    planned = set(re.findall(r"id: (NEW-[A-Z0-9-]+)", sched))
    assert not [k for k in keys if k not in text]
    for k, t in text.items():
        for f in ("title", "why", "produce", "done"):
            assert t[f]["en"].strip() and t[f]["fr"].strip(), (k, f)
        assert len(t["consider"]) >= 1 and len(t["steps"]) >= 1 and len(t["mistakes"]) >= 1, k
        assert re.fullmatch(r"§\d+\.\d+(, §\d+\.\d+)*", t["book"]), (k, t["book"])
        assert t["videos"], k
        for v in t["videos"]:
            assert v in videos or v in planned, (k, v)


def test_every_screen_a_task_uses_has_help():
    tabs = set(_node("[...new Set(tasks.TASKS.flatMap(t => t.tabs))]"))
    screens = _node("content.SCREEN_TEXT")
    assert not [t for t in tabs if t not in screens]
    for k in ("wizard:problem", "wizard:stakeholders", "wizard:alternatives", "wizard:architecture"):
        assert k in screens
    for k, s in screens.items():
        for f in ("what", "enter", "from"):
            assert s[f]["en"].strip() and s[f]["fr"].strip(), (k, f)


def test_house_writing_rules_in_both_languages():
    blob = _node("[content.TASK_TEXT, content.SCREEN_TEXT, content.KIND_TEXT, gating.ANALYSES, gating.INPUTS]")
    n = 0
    for t in _texts(blob):
        n += 1
        en, fr = t["en"], t["fr"]
        assert not [w for w in BANNED_EN if re.search(rf"\b{w}", en, re.I)], en
        assert not [w for w in BANNED_FR if w in fr.lower()], fr
        assert "—" not in en and "—" not in fr, en
        assert not REVERSAL.search(en), en
        assert not re.match(r"^(The (lesson|point|key)|Key insight|Remember|Note)\s*:", en), en
        assert " '" not in fr and "l'" not in fr and "d'" not in fr, fr        # typographic apostrophe in French
    assert n > 300


def test_task_text_names_the_subsystem_of_the_role():
    en = _node("content.taskText('w3.numbers', 'power_engineer', 'en')")
    fr = _node("content.taskText('w4.equipment', 'power_engineer', 'fr')")
    assert "for the power subsystem" in en["produce"]
    assert "du sous-système de puissance" in fr["produce"]
    fr2 = _node("content.taskText('w4.parts', 'comms_engineer', 'fr')")
    assert "des sous-systèmes de communications" in fr2["produce"]
    assert " :" in fr2["produce"]                       # French spacing before the colon
    assert _node("content.taskText('nope', 'x', 'en')") is None


# ── facts from the API objects ────────────────────────────────────────────────

def test_facts_are_read_from_the_api_objects():
    raw = """{
      study: {mission_need: {problem_statement: 'x', objectives: [1, 2], selected_alternative_id: 'New dedicated CubeSat', selection_rationale: 'r'}},
      stakeholders: {items: [{name: 'Fire agency'}, {name: 'Science team'}]},
      elements: [
        {id: 'm', element_type: 'mission'}, {id: 's1', parent_id: 'm', element_type: 'segment', segment: 'space', description: 'Carries the imager and returns data'},
        {id: 's2', parent_id: 'm', element_type: 'segment', segment: 'ground', description: ''},
        {id: 'sc', parent_id: 's1', element_type: 'system'},
        {id: 'eps', parent_id: 'sc', element_type: 'subsystem', subsystem_domain: 'eps', mass_kg: 0.6, power_avg_w: 0.5, name: 'EPS'},
        {id: 'bat', parent_id: 'eps', element_type: 'equipment', mass_kg: 0.26, power_avg_w: 0.1},
        {id: 'sa', parent_id: 'eps', element_type: 'equipment', mass_kg: 0.3}],
      requirements: [
        {id: 'n1', level: 'stakeholder', text: 'Morning detections', rationale: '90 % of mornings', source_ref: 'Fire agency'},
        {id: 'n2', level: 'stakeholder', text: 'Science team needs 60 m imagery'},
        {id: 'r1', level: 'mission', parent_id: 'n1', verification_method: 'A', threshold_param_path: 'x'},
        {id: 'r2', level: 'subsystem', element_id: 'eps'}],
      interfaces: [{from_element_id: 'bat', to_element_id: 'x', status: 'suggested'}, {from_element_id: 'y', to_element_id: 'eps', status: 'accepted'}],
      trades: {items: [{id: 'T-M01', state: {title: 'Operational orbit', level: 'mission', seat: 'mission_analyst', note: 'Recorded from the orbit tool',
        options: ['A', 'B', 'C'], status: 'decided', decision: {selected: 'B', rationale: 'Illumination at overpass'}}}]},
      runs: [{analysis: 'physics', status: 'failed', finished_at: '2027-01-25T18:00'}, {analysis: 'physics', status: 'ok', stale: true, finished_at: '2027-01-25T19:00'}],
      conflicts: {analysis: [{resolved: false}, {resolved: true}]},
      options: [{is_baseline: true}, {is_baseline: false}],
      pending: [{status: 'pending', owner_seat: 'power_engineer'}, {status: 'pending', owner_seat: 'aocs_engineer'}],
      decisions: [{id: 'D-2.3-ORBIT', status: 'recorded'}, {id: 'D-3.1-EPS', status: 'open'}],
      parts: {bat: {state: 'sized'}, sa: {state: 'open', owner: 'Bram', due: '2027-02-08'}},
      logbook: {count: 4, unsaved: 1}, myRoles: ['power_engineer']}"""
    f = _node(f"facts.buildFacts({raw}, {{orbit: 'defined'}}, {{physics: true}})", modules=("facts",))
    assert f["problem"] and f["objectives"] == 2 and f["alternativeChosen"]
    assert (f["stakeholders"], f["stakeholdersWithNeeds"], f["needs"], f["needsNoMeasure"], f["needsCovered"]) == (2, 2, 2, 1, 1)
    assert (f["missionReqs"], f["missionReqsNoMethod"]) == (1, 0)
    assert (f["segments"], f["segmentsDescribed"], f["nonSpaceSegments"], f["nonSpaceSegmentsDefined"]) == (2, 1, 1, 0)
    eps = f["subsystems"]["power"]
    assert (eps["children"], eps["childrenSized"], eps["requirements"], eps["interfaces"], eps["interfacesSuggested"]) == (2, 1, 1, 2, 1)
    assert (eps["childrenCovered"], eps["childrenOpen"]) == (2, 1)              # week 4: sized, decided, or open with owner and date
    assert f["trades"][0] == {"id": "T-M01", "title": "Operational orbit", "level": "mission", "seat": "mission_analyst", "tool": "orbit",
                              "decided": True, "rationale": True, "options": 3}
    assert f["analyses"]["physics"] == {"status": "ok", "stale": True, "gateOpen": True}       # the latest run
    assert f["conflictsOpen"] == 1 and f["options"] == 1 and f["pendingForMe"] == 1
    assert f["decisionsRecorded"] == ["D-2.3-ORBIT"] and f["logbook"] == {"count": 4, "unsaved": 1}
    assert _node(f"facts.reqsWithThreshold({raw}.requirements)", modules=("facts",)) == 1


def test_with_nothing_workable_the_current_task_is_what_the_person_waits_for():
    rows = _node(f"{LIST}(tasks.deriveTasks({FACTS}({{}}), {{roles: ['mission_analyst'], week: 2}}))")
    cur = [r for r in rows if r[2]]
    assert cur[0][0] == "w2.blocks" and cur[0][1] == "waiting"      # the needs review is not closed yet
