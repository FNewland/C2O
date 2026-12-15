"""Verification planning and regulation in the guided task lists (winter 2027): which role sees which
task in which week, progress read from the verification summary, and the facts behind it. The pure
modules of frontend/src/guide run under Node's type stripping, as in tests/test_guide_logic.py."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "design" / "frontend" / "src"
NODE = shutil.which("node")


def _node(expr: str, modules=("tasks", "content")):
    if not NODE:
        pytest.skip("node not installed")
    imports = "".join(f"import * as {m} from {json.dumps(str(SRC / 'guide' / (m + '.ts')))};" for m in modules)
    proc = subprocess.run([NODE, "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e",
                           f"{imports} console.log(JSON.stringify({expr}))"], capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


FACTS = """((over) => Object.assign(tasks.emptyFacts(), { studyExists: true, problem: true, objectives: 2, stakeholders: 2,
  alternativeChosen: true, segments: 5, nonSpaceSegments: 4 }, over))"""
LIST = "((l) => Object.fromEntries(l.map(t => [t.def.id, [t.status, t.progress]])))"
VV = "Object.assign({}, tasks.EMPTY_VV, VVOVER)"


def rows(over: str, who: str):
    return _node(f"{LIST}(tasks.deriveTasks({FACTS}({over}), {who}))")


def test_week_2_customers_and_systems_say_how_needs_are_checked():
    over = "{stakeholdersWithNeeds: 2, needs: 3, vv: " + VV.replace("VVOVER", "{needs: 3, needsComplete: 1, mission: 2, missionComplete: 1}") + "}"
    r = rows(over, "{roles: ['customer'], week: 2}")
    assert r["w2.verify"] == ["ready", [2, 5]]
    assert "w2.verify" in rows(over, "{roles: ['systems_engineer'], week: 2}")
    assert "w2.verify" not in rows(over, "{roles: ['power_engineer'], week: 2}")
    assert rows("{}", "{roles: ['customer'], week: 2}")["w2.verify"][0] == "waiting"     # the needs come first


def test_each_subsystem_role_defines_verification_in_week_3():
    sub = ("{power: {id: 'e', name: 'EPS', hasNumbers: true, children: 0, childrenSized: 0, childrenCovered: 0, childrenOpen: 0,"
           " requirements: 4, requirementsVerified: 3, interfaces: 0, interfacesSuggested: 0, conflictsOpen: 0}}")
    r = rows("{subsystems: " + sub + "}", "{roles: ['power_engineer'], week: 3}")
    assert r["w3.verify:power_engineer"][1] == [3, 4]
    for role in ("payload_lead", "aocs_engineer", "comms_engineer", "thermal_engineer", "structures_engineer", "propulsion_engineer"):
        assert f"w3.verify:{role}" in rows("{}", f"{{roles: ['{role}'], week: 3}}")


def test_regulation_tasks_go_to_the_roles_that_use_the_licensing_tab():
    assert "w3.lic.spectrum" in rows("{}", "{roles: ['comms_engineer'], week: 3}")
    # Owner ruling 2026-12-14 (logic audit P9): a licensing task is listed for the roles the server
    # lets write the record (Team leader, Comms; Propulsion for disposal). Payload, Mission analysis,
    # Structures and Systems take part (``with``) and no longer meet a read-only tab and a 403.
    assert "w3.lic.remote" not in rows("{}", "{roles: ['payload_lead'], week: 3}")
    assert "payload_lead" in _node("tasks.TASK_BY_ID['w3.lic.remote'].with")
    prop = rows("{}", "{roles: ['propulsion_engineer'], week: 4}")
    assert "w4.lic.debris" in prop and "w4.lic.verify" in prop
    assert "w4.lic.debris" not in rows("{}", "{roles: ['mission_analyst'], week: 4}")
    tl = rows("{}", "{roles: ['team_leader'], week: 4}")
    assert {"w3.lic.remote", "w4.lic.launch", "w4.lic.export", "w4.lic.verify"} <= set(tl)
    reg = "{vv: " + VV.replace("VVOVER", "{regulatory: 6, regulatoryComplete: 4}") + "}"
    assert rows(reg, "{roles: ['team_leader'], week: 4}")["w4.lic.verify"][1] == [4, 6]
    tabs = _node("tasks.TASKS.filter(t => t.id.startsWith('w3.lic') || t.id.startsWith('w4.lic')).map(t => t.tabs)")
    assert all("licensing" in t for t in tabs[:-1]) and all("requirements" in t for t in tabs)


def test_week_5_builds_the_test_plan_before_the_pdr():
    vv = VV.replace("VVOVER", "{requirements: 40, alarm: 5, entries: 30, inCampaign: 30, campaigns: 6, campaignsAgreed: 4, philosophy: true}")
    r = rows("{vv: " + vv + "}", "{roles: ['systems_engineer'], week: 5}")
    assert r["w5.testplan"][1] == [6, 8]                        # philosophy + every entry placed + 4 of 6 agreed
    assert r["w5.vgaps"][0] == "waiting" and r["w5.vgaps"][1] == [35, 40]
    assert "w5.testplan" in rows("{}", "{roles: ['thermal_engineer'], week: 5}")
    order = _node("tasks.TASKS.filter(t => t.week === 5).map(t => t.id)")
    assert order.index("w5.testplan") < order.index("w5.vgaps") < order.index("w5.pdr")
    opened = _node("tasks.TASK_BY_ID['w5.testplan'].open")
    assert opened == {"level": 4, "panel": "blocks", "section": "testplan"}


def test_help_names_the_other_volumes_and_the_example_mission():
    for k in ("w2.verify", "w3.verify", "w3.lic.spectrum", "w3.lic.remote", "w4.lic.debris", "w4.lic.launch", "w4.lic.export",
              "w4.lic.verify", "w5.testplan", "w5.vgaps"):
        t = _node(f"content.TASK_TEXT[{json.dumps(k)}]")
        assert t["more"] and "Northern Fire and Ice" in t["example"]["en"] and "Northern Fire and Ice" in t["example"]["fr"], k
    tx = _node("content.taskText('w3.verify', 'aocs_engineer', 'fr')")
    assert "sous-système de contrôle d’attitude" in tx["why"] and tx["more"].startswith("D2")
    mistakes = _node("content.TASK_TEXT['w2.verify'].mistakes.map(m => m.en)")
    assert any("Tested by analysis" in m for m in mistakes)


def test_facts_read_the_verification_summary():
    raw = """{
      study: {mission_need: {}},
      elements: [{id: 'eps', element_type: 'subsystem', subsystem_domain: 'power', name: 'EPS'}],
      requirements: [
        {id: 'n1', level: 'stakeholder'}, {id: 'm1', level: 'mission', verification_method: 'A'}, {id: 'm2', level: 'mission'},
        {id: 'g1', level: 'mission', req_type: 'regulatory'}, {id: 's1', level: 'subsystem', element_id: 'eps'},
        {id: 's2', level: 'subsystem', element_id: 'eps'}],
      verification: {summary: {entries: 7, in_campaign: 5}, complete_ids: ['n1', 'm2', 's1'], alarm_ids: ['m1', 'g1', 's2'],
        campaigns: 3, campaigns_agreed: 1, philosophy: 'protoflight'}}"""
    f = _node(f"facts.buildFacts({raw}, {{}}, {{}})", modules=("facts",))
    assert f["missionReqsNoMethod"] == 2                       # m1's record method no longer counts; m2 has an entry
    assert f["subsystems"]["power"]["requirementsVerified"] == 1
    assert f["vv"] == {"requirements": 6, "complete": 3, "needs": 1, "needsComplete": 1, "mission": 3, "missionComplete": 1,
                       "regulatory": 1, "regulatoryComplete": 0, "alarm": 3, "entries": 7, "inCampaign": 5, "campaigns": 3,
                       "campaignsAgreed": 1, "philosophy": True}
