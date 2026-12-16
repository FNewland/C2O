"""The held videos lifted on 13 December 2026 (HELD_TAKES_2026-12-13.md) stay tied to what they film.

* the room seed puts only invented laptop people in the roles, the filmed person in hers with a
  classmate, every role of the 9-role room filled, and the week set as the instructor of the capture
  server (``stack.INSTRUCTOR``, the server's instructor list);
* the class-1 decision records of the filmed person name catalogue decisions, in both languages;
* the verification seed reads the walk's own requirements and entries, and adds the pointing
  requirement and its child under requirements of the walk;
* the document panel shows parts of real files: the course template's report sections exist in
  both languages, and a missing heading is an error, not an empty panel;
* every test id and catalogue string the lifted storyboards rely on exists in SpaceCDF;
* a storyboard that is not held has no placeholder step left.
"""
import base64
import json
import re

import pytest
import yaml

from c2ovideo import doc_seed, room_seed, stack, vv_seed
from c2ovideo.storyboard import REPO, ROOT

FRONT = REPO / "design" / "frontend" / "src"
SEATS = yaml.safe_load((REPO / "design" / "configs" / "seats.yaml").read_text(encoding="utf-8"))


def test_room_plan_is_invented_and_complete():
    for role in room_seed.ROLES + ("customer",):
        plan = room_seed.plan(role)
        assert plan[0] == (room_seed.ME[0], room_seed.ME[1], role)
        assert plan[1][2] == role, "the filmed person shares her role with a classmate"
        assert {r for _, _, r in plan} >= set(room_seed.ROLES) | {"customer"}
        assert len({cid for cid, _, _ in plan}) == len(plan), "one browser id per person"
        for cid, name, _ in plan:
            assert "@" not in cid + name and name.endswith(" Testperson")
    seat_ids = {s["id"] for s in SEATS["seats"]}
    assert set(room_seed.ROLES) <= seat_ids
    with pytest.raises(ValueError):
        room_seed.plan("captain")


def test_week_is_set_by_the_capture_servers_instructor():
    src = (ROOT / "c2ovideo" / "stack.py").read_text(encoding="utf-8")
    assert "SPACECDF_INSTRUCTORS=INSTRUCTOR" in src
    assert re.fullmatch(r"[a-z.]+@c2o\.live", stack.INSTRUCTOR)
    # the same invented instructor as the ops tools' browser walk
    walk = (REPO / "sim" / "tests" / "test_e2e_browser" / "ops_seats_walk.py").read_text(encoding="utf-8")
    assert stack.INSTRUCTOR in walk


def test_class1_records_name_catalogue_decisions():
    cat = (REPO / "design" / "configs" / "worksheets" / "decision_catalogue.yaml").read_text(encoding="utf-8")
    ids = set(re.findall(r"- id: (D-[\w.-]+)", cat))
    for lang in ("en", "fr"):
        recs = json.loads(base64.b64decode(room_seed.records_b64(lang)).decode("utf-8"))
        assert [r["decision_id"] for r in recs] == [r["decision_id"] for r in room_seed.CLASS1_RECORDS["en"]]
        for r in recs:
            assert r["decision_id"] in ids and r["choice"] and r["rationale"]


def test_verification_seed_uses_the_walk():
    # walk() imports the capture walk, which imports Playwright; the CI job for this folder runs
    # without a browser, so the test is skipped there and runs wherever Playwright is installed.
    pytest.importorskip("playwright")
    w = vv_seed.walk()
    codes = {r[0] for r in w.REQS}
    assert vv_seed.POINTING[0] not in codes and vv_seed.POINTING_CHILD[0] not in codes
    assert vv_seed.POINTING[3] in codes and vv_seed.POINTING_CHILD[3] == vv_seed.POINTING[0]
    assert len(w.ENTRIES) >= 20
    # SN-05 keeps no entry: the matrix's gap that stops the PDR
    assert "SN-05" in codes and all(e[0] != "SN-05" for e in w.ENTRIES)


def test_document_panel_shows_real_template_lines():
    for lang in ("en", "fr"):
        text = base64.b64decode(doc_seed.template("pdr_brief", lang, "**2.", "## ")).decode("utf-8")
        for sec in ("- 2.2", "- 2.3", "- 2.4", "- 2.5", "- 2.6", "- 2.7", "**11.", "**12."):
            assert any(ln.startswith(sec) for ln in text.splitlines()), (lang, sec)
    with pytest.raises(RuntimeError):
        doc_seed._part("a\nb", "no such heading")
    assert doc_seed._part("x\n# A\n1\n# B\n2", "# A", "# B") == "# A\n1"
    assert "window.__vdoc" in doc_seed.DOC_JS and "data-t" in doc_seed.DOC_JS


def test_lifted_storyboards_find_their_screens():
    rail = (FRONT / "guide" / "GuideRail.tsx").read_text(encoding="utf-8")
    roles = (FRONT / "seats" / "RolesPanel.tsx").read_text(encoding="utf-8")
    dlog = (FRONT / "seats" / "DecisionLogTab.tsx").read_text(encoding="utf-8")
    vv = (FRONT / "verification" / "VerificationEditor.tsx").read_text(encoding="utf-8")
    tp = (FRONT / "verification" / "TestPlanBuilder.tsx").read_text(encoding="utf-8")
    mx = (FRONT / "verification" / "VerificationMatrix.tsx").read_text(encoding="utf-8")
    assert 'data-testid="guide-current"' in rail and 'data-testid="guide-open"' in rail and "c2o-outline__row" in rail
    assert "data-testid={`role-${role.key}`}" in roles and "data-testid={`join-${role.key}`}" in roles
    assert 'data-testid="dl-pdf"' in dlog and 'data-testid="dl-scope"' in dlog
    for tid in ("verification-chip", "verification-offer", "verification-form", "verification-add", "verification-rollup"):
        assert f'data-testid="{tid}"' in vv, tid
    for tid in ("tp-propose", "tp-philosophy", "tp-agreement", "tp-campaign", "tp-draft-pdf"):
        assert f'data-testid="{tid}"' in tp, tid
    assert 'data-testid="matrix-row"' in mx and "data-code" in mx
    content = (FRONT / "guide" / "content.ts").read_text(encoding="utf-8")
    for en, fr in (("Read what your subsystem must do", "Lire ce que votre sous-système doit faire"),
                   ("Put your own numbers in", "Saisir vos propres valeurs"),
                   ("Choose the architecture of your subsystem", "Choisir l’architecture de votre sous-système")):
        assert f"L('{en}', '{fr}')" in content, en


def test_no_placeholder_step_outside_a_hold():
    for f in sorted((ROOT / "storyboards").glob("*.yaml")):
        sb = yaml.safe_load(f.read_text(encoding="utf-8"))
        if "hold" in sb:
            continue
        for st in sb["steps"]:
            assert (st.get("do") or []) != [{"wait": 1.0}], f"{f.name} step {st['id']}: placeholder actions"


def test_seeded_proposals_name_real_roles_and_fields():
    seat_ids = {s["id"] for s in SEATS["seats"]}
    for key, p in room_seed.PROPOSALS.items():
        assert p["from"] in seat_ids and set(p["affected"]) <= seat_ids, key
        assert p["field"] in ("power_avg_w", "mass_kg") and p["add"] > 0, key
        for lang in ("en", "fr"):
            title, why = p[lang]
            assert 3 <= len(title) <= 240 and len(why) >= 3, (key, lang)
