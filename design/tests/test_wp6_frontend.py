"""WP6 (winter 2027) frontend checks: the create-mission helpers under Node's type stripping,
and the wiring of the create-mission page, the roles panel, proposals and the decision log."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "frontend" / "src"
NODE = shutil.which("node")
DOC = {"choices": [
    {"key": "orbit_type", "default": "sso", "options": [{"value": "sso", "orbit": {"altitude_km": 500, "ltan": "10:30"}},
                                                         {"value": "leo", "orbit": {"altitude_km": 420, "inclination_deg": 51.6, "ltan": None}}]},
    {"key": "launch_option", "default": "rideshare_sso", "options": [{"value": "rideshare_sso", "orbits": ["sso"]},
                                                                     {"value": "iss_deployment", "orbits": ["leo"]}]},
    {"key": "spacecraft_class", "default": "nano", "options": [{"value": "nano"}]}], "later": []}


def _node(expr: str):
    if not NODE:
        pytest.skip("node not installed")
    code = (f"import * as m from {json.dumps(str(SRC / 'workbench/missionChoices.ts'))}; const DOC = {json.dumps(DOC)};"
            f" console.log(JSON.stringify({expr}))")
    proc = subprocess.run([NODE, "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", code],
                          capture_output=True, text=True, timeout=60, cwd=str(SRC.parent))
    if proc.returncode != 0 and "Cannot find package 'react'" in proc.stderr:
        pytest.skip("frontend node_modules not installed")
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def test_defaults_and_requirements_from_three_choices():
    assert _node("m.defaultChoices(DOC)") == {"spacecraft_class": "nano", "orbit_type": "sso", "launch_option": "rideshare_sso"}
    req = _node("m.choicesToRequirements(DOC, {spacecraft_class: 'nano', orbit_type: 'leo', launch_option: 'iss_deployment'})")
    assert req == {"spacecraft_class": "nano", "launch_option": "iss_deployment",
                   "orbit": {"orbit_type": "leo", "altitude_km": 420, "inclination_deg": 51.6, "ltan": None}}
    assert set(_node("Object.keys(m.choicesToRequirements(DOC, m.defaultChoices(DOC)))")) == {"spacecraft_class", "launch_option", "orbit"}


def test_launch_mismatch_warning():
    assert _node("m.launchMismatch(DOC, {spacecraft_class: 'nano', orbit_type: 'leo', launch_option: 'rideshare_sso'})") is True
    assert _node("m.launchMismatch(DOC, {spacecraft_class: 'nano', orbit_type: 'sso', launch_option: 'rideshare_sso'})") is False


def test_create_mission_page_offers_three_choices_only():
    src = (SRC / "workbench/MissionWizard.tsx").read_text(encoding="utf-8")
    assert "MissionDefinitionFields" not in src            # payload, link, lifetime, mass moved later in the flow
    assert "<CreateMissionChoices" in src and "choice_rationale" in src
    assert "/team/decisions/import-logbook" in src          # the wizard's decisions join the study log
    page = (SRC / "workbench/CreateMissionChoices.tsx").read_text(encoding="utf-8")
    for needle in ("c.explain[lang]", "c.affects[lang]", "c.change_later[lang]", "c.book.map", "c.videos.map"):
        assert needle in page


def test_seat_drawer_has_roles_proposals_and_decision_log():
    drawer = (SRC / "seats/SeatDrawer.tsx").read_text(encoding="utf-8")
    for needle in ("<RolesPanel />", "<ProposalsTab />", "<DecisionLogTab />"):
        assert needle in drawer
    props = (SRC / "seats/ProposalsTab.tsx").read_text(encoding="utf-8")
    assert "decision: 'counter'" in props and "decision: 'accept'" in props and "/comments" in props
    log = (SRC / "seats/DecisionLogTab.tsx").read_text(encoding="utf-8")
    assert "format=${format}" in log and "await fetch(" in log     # fetch keeps the identity headers


def test_french_catalogue_covers_the_new_strings():
    import re
    fr = json.loads((SRC / "i18n/locales/fr.wp6.json").read_text(encoding="utf-8"))
    merged = {}
    for f in sorted((SRC / "i18n/locales").glob("fr*.json")):
        merged.update(json.loads(f.read_text(encoding="utf-8")))
    missing = []
    for f in ("seats/RolesPanel.tsx", "seats/ProposalsTab.tsx", "seats/DecisionLogTab.tsx", "workbench/CreateMissionChoices.tsx"):
        for k in re.findall(r"\bt\('((?:[^'\\]|\\.)*)'", (SRC / f).read_text(encoding="utf-8")):
            if not (merged.get(k) or merged.get(k + "_other")):
                missing.append((f, k))
    assert not missing, missing
    assert all(v for v in fr.values())
