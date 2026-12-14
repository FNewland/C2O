"""UI audit (December 2026): refusals in plain words, one change at a time, no lost edits.

The pure helper (workbench/apiError.ts) runs under Node's TypeScript type stripping; the
wiring in the panels is checked on the source, as in test_frontend_logic.py. The browser
reproductions are in tests/e2e_audit/ (they need a running server).
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "frontend" / "src"
NODE = shutil.which("node")
T = "(k, o) => o ? k + ' ' + JSON.stringify(o) : k"


def _node(expr: str):
    if not NODE:
        pytest.skip("node not installed")
    mod = json.dumps(str(SRC / "workbench" / "apiError.ts"))
    code = f"import * as m from {mod}; const t = {T}; console.log(JSON.stringify({expr}))"
    proc = subprocess.run([NODE, "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", code],
                          capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def _src(rel: str) -> str:
    return (SRC / rel).read_text(encoding="utf-8")


# ── what the student reads ───────────────────────────────────────────────────

def test_version_conflict_is_one_sentence_not_json():
    body = {"detail": {"error": "version_conflict", "your_version": 1, "current_version": 2, "current_state": {"id": "x"}}}
    text = _node(f"m.apiErrorText(409, {json.dumps(body)}, t)")
    assert text.startswith("This was changed a moment ago")
    assert "{" not in text and "current_state" not in text


def test_stale_trade_is_a_conflict_too():
    assert _node("m.errorCode({detail: {code: 'stale', current: {}}})") == "stale"
    assert _node("m.apiErrorText(409, {detail: {code: 'stale', current: {}}}, t)").startswith("This was changed")


def test_plain_detail_and_message_pass_through():
    assert _node("m.apiErrorText(409, {detail: 'Code OBJ-O1 is already used in this study'}, t)") == \
        "Code OBJ-O1 is already used in this study"
    assert _node("m.apiErrorText(423, {detail: {code: 'x', message: 'Read-only'}}, t)") == "Read-only"


def test_validation_list_names_the_fields():
    body = {"detail": [{"loc": ["body", "mass_kg"], "msg": "Input should be a valid number"}]}
    text = _node(f"m.apiErrorText(422, {json.dumps(body)}, t)")
    assert text.startswith("Check the values: {{list}}")
    assert "mass_kg: Input should be a valid number" in text
    assert "loc" not in text


def test_unknown_object_falls_back_to_the_status():
    text = _node("m.apiErrorText(500, {detail: {weird: 1}}, t)")
    assert text.startswith("Request failed ({{status}})") and "weird" not in text


def test_seat_text_wins_for_known_codes():
    text = _node("m.apiErrorText(403, {detail: {code: 'no_seat', message: 'Claim a seat'}}, t, d => d.code === 'no_seat' ? 'SEAT' : null)")
    assert text == "SEAT"


# ── the panels use it ────────────────────────────────────────────────────────

RAW = ("JSON.stringify(b.detail", "JSON.stringify(d ??", "JSON.stringify(j.detail", "JSON.stringify(data?.detail",
       "JSON.stringify(body.detail")


@pytest.mark.parametrize("rel", [
    "workbench/interfaceApi.ts", "workbench/electricalApi.ts", "cdr/cdrApi.ts", "workbench/RequirementsTable.tsx",
    "workbench/AnalysesPanel.tsx", "components/FunctionTree.tsx", "components/ICDTable.tsx", "components/ConflictsPanel.tsx",
    "components/ExchangePanel.tsx", "components/OptionSwitcher.tsx", "components/OptionCompare.tsx",
    "components/VVPlanPanel.tsx", "components/GroundSegmentPanel.tsx", "components/MissionSimulationPanel.tsx",
    "components/PhysicsClosurePanel.tsx", "components/ParameterPanel.tsx",
])
def test_no_raw_json_error_text(rel):
    src = _src(rel)
    for pat in RAW:
        assert pat not in src, f"{rel} still shows the server's JSON ({pat})"


@pytest.mark.parametrize("rel", ["workbench/ElectricalPanel.tsx", "workbench/DataBusPanel.tsx", "cdr/cdrUtil.ts"])
def test_row_panels_take_one_change_at_a_time_and_send_the_version(rel):
    src = _src(rel)
    assert "useSerialRun(invalidate)" in src
    assert "withVersion(" in src or "version: versionOf(" in src


def test_serial_run_waits_for_the_refetch():
    src = _src("workbench/useSerialRun.ts")
    assert "if (running.current) return" in src
    assert "await invalidate()" in src
    for rel in ("workbench/electricalApi.ts", "cdr/cdrApi.ts"):
        assert "Promise.all(" in _src(rel), f"{rel}: the invalidate helper must resolve after the refetch"


def test_review_actions_carry_no_version_edits_do():
    # electricalApi imports React Query: the rule is checked on the source instead of run
    src = _src("workbench/electricalApi.ts")
    assert "REVIEW_KEYS = new Set(['status', 'accept_update', 'dismiss_update'])" in src


def test_requirement_add_and_block_edits_say_why_they_failed():
    req = _src("workbench/RequirementsPanel.tsx")
    assert "The requirement was not added: {{message}}" in req
    assert "busy={addMutation.isPending}" in req
    blocks = _src("workbench/BlocksPanel.tsx")
    assert "toggleScope = useCallback((elementId: string, currentScope: boolean) => patchElement(" in blocks
    assert "shownError" in blocks


def test_dragging_a_block_twice_keeps_the_new_version():
    src = _src("workbench/BlockDiagram.tsx")
    assert "dragVersion.current[node.id] = saved.version" in src


def test_new_french_strings_exist():
    fr = json.loads((SRC / "i18n" / "locales" / "fr.audit_ui.json").read_text(encoding="utf-8"))
    for k in ("This was changed a moment ago, by you or by someone else. The list is now up to date: check it and try again.",
              "Check the values: {{list}}", "The requirement was not added: {{message}}",
              "{{seat}} owns this, so nothing was changed. To change it, send it to them for review."):
        assert fr.get(k), k
    assert "carnet de bord" not in json.dumps(fr, ensure_ascii=False)


# ── second pass: layout in the docked pane, French, forms ───────────────────

@pytest.mark.parametrize("rel,cls", [
    ("components/ui/primitives.css", ".c2o-an { container-type: inline-size; }"),
    ("components/ui/primitives.css", ".c2o-blocks { container-type: inline-size; }"),
    ("workbench/links.css", ".c2o-links { container-type: inline-size; }"),
])
def test_rows_stack_by_the_pane_width_not_only_the_window(rel, cls):
    src = _src(rel)
    assert cls in src
    assert "@container (max-width:" in src


def test_modes_are_not_listed_as_blocks():
    for rel in ("workbench/BlocksPanel.tsx", "workbench/BlockDiagram.tsx"):
        assert "el.element_type !== 'mode'" in _src(rel), rel
    assert "element_type !== 'mode'" in _src("seats/ProposalsTab.tsx")


def test_proposal_send_says_what_is_missing():
    src = _src("seats/ProposalsTab.tsx")
    assert "disabledReason={ready ? undefined : missingReason}" in src
    assert "t('Block', { context: 'element' })" in src
    fr = json.loads((SRC / "i18n" / "locales" / "fr.audit_ui.json").read_text(encoding="utf-8"))
    assert fr["Block_element"] == "Bloc"


def test_trade_conflict_is_said_not_swallowed():
    src = _src("workbench/DecisionPanel.tsx")
    assert "Someone saved this trade a moment ago" in src


def test_traceability_shows_interface_requirements_in_the_ui_language():
    src = _src("components/TraceabilityTree.tsx")
    assert "irText(ir, i18n.language)" in src


def test_a_dry_run_is_not_a_change_and_not_a_seat_toast():
    """Viewing the Interfaces tab polls POST …/interfaces/propose {dry_run: true}: the logbook said
    'You just changed: An interface', and a person with no seat got 'Claim a seat' toasts."""
    lc = _src("guide/lastChange.ts")
    assert "if (isDryRun(body)) return null" in lc
    assert "!isDryRun(body)) onWrite?.()" in lc
    assert "!dry)" in _src("seats/api.ts")


def test_small_wording_fixes():
    assert "t('Choose an ICD in the list first')" in _src("components/ICDTable.tsx")
    wiz = _src("workbench/MissionWizard.tsx")
    assert "obj.text[0].toLowerCase() + obj.text.slice(1)" in wiz          # "shall detect", not "shall Detect"
    assert "defaultValue_one: '{{count}} study — most recent first'" in wiz


def test_budget_refusals_are_said_and_the_launch_note_names_data_too():
    src = _src("workbench/BudgetPanel.tsx")
    assert "The allocation was not saved: {{message}}" in src
    assert "await qc.invalidateQueries({ queryKey: ['budget'] })\n      setAsideBusy(false)" in src
    assert "hiddenKinds.some(b => b.id === 'data') &&" in src
    fr = json.loads((SRC / "i18n" / "locales" / "fr.u_ait.json").read_text(encoding="utf-8"))
    assert "Proposer date" not in json.dumps(fr, ensure_ascii=False)
