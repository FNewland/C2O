"""Owner rulings of 14 December 2026 in the frontend: the pure modules run under Node's type
stripping (as tests/test_guide_logic.py does); the panels are checked at source level and in a
browser (tests/e2e_audit/walk_rulings.py)."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

DESIGN = Path(__file__).resolve().parents[1]
SRC = DESIGN / "frontend" / "src"
NODE = shutil.which("node")


def _node(code: str):
    if not NODE:
        pytest.skip("node not installed")
    proc = subprocess.run([NODE, "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", code],
                          capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def _fr() -> dict:
    out: dict = {}
    for f in sorted((SRC / "i18n" / "locales").glob("fr*.json")):
        out.update(json.loads(f.read_text(encoding="utf-8")))
    return out


def test_a_failed_write_is_worded_in_plain_language_in_both_languages():
    mod = json.dumps(str(SRC / "workbench" / "apiError.ts"))
    fr = _fr()
    body = {"detail": {"error": "database_write_failed", "code": "database_write_failed", "retry": True,
                       "message": {"en": "server text", "fr": "texte serveur"}}}
    small = {k: fr[k] for k in ("__ui_lang__", next(k for k in fr if k.startswith("Your change was not saved")))}
    code = (f"import * as m from {mod}; const fr = {json.dumps(small, ensure_ascii=False)};"
            "const en = (k) => k; const tfr = (k) => fr[k] ?? k;"
            f"const b = {json.dumps(body)};"
            "console.log(JSON.stringify([m.apiErrorText(503, b, en), m.apiErrorText(503, b, tfr), m.errorCode(b),"
            " m.apiErrorText(409, {detail: {code: 'fit_checks_failed', message: {en: 'EN text', fr: 'Texte FR'}}}, en),"
            " m.apiErrorText(409, {detail: {code: 'fit_checks_failed', message: {en: 'EN text', fr: 'Texte FR'}}}, tfr)]))")
    en_text, fr_text, err, msg_en, msg_fr = _node(code)
    assert err == "database_write_failed"
    assert en_text.startswith("Your change was not saved") and "database" in en_text and "{" not in en_text
    assert fr_text.startswith("Votre modification n’a pas été enregistrée") and "503" not in fr_text
    assert (msg_en, msg_fr) == ("EN text", "Texte FR")          # an {en, fr} message is shown in the UI language
    api = (SRC / "seats" / "api.ts").read_text(encoding="utf-8")
    assert "WRITE_FAILED_CODE" in api and "toast(i18n.t(WRITE_FAILED_TEXT), 'alarm')" in api


def test_an_unchanged_repeat_is_not_noted_as_a_change():
    mod = json.dumps(str(SRC / "guide" / "lastChange.ts"))
    src = (SRC / "guide" / "lastChange.ts").read_text(encoding="utf-8")
    assert "!isUnchanged(res)" in src
    fn = re.search(r"export function isUnchanged\(.*?\n}\n", src, re.S).group(0).replace("export ", "")
    fn = re.sub(r"\(res: [^)]*\)\): boolean", "(res)", fn)
    fn = re.sub(r"\(res: .*?\): boolean \{", "(res) {", fn, flags=re.S)
    out = _node(fn + "const h = (v) => ({ headers: { get: (n) => (n === 'X-C2O-Unchanged' ? v : null) } });"
                "console.log(JSON.stringify([isUnchanged(h('1')), isUnchanged(h(null)), isUnchanged(null), isUnchanged({})]))")
    assert out == [True, False, False, False]
    assert mod  # the module path is the one checked above


def test_a_changed_input_leaves_the_last_result_on_screen_as_stale():
    mod = json.dumps(str(SRC / "guide" / "gating.ts"))
    code = (f"import * as g from {mod};"
            "const id = Object.keys(g.ANALYSES).find(k => g.ANALYSES[k].required.length > 0);"
            "const req = g.ANALYSES[id].required; const values = {}; const acks = {};"
            "for (const k of req) { values[k] = 7; acks[k] = { state: 'defined', value: 7 } }"
            "const open = g.analysisGate(id, values, acks);"
            "const changedValues = { ...values, [req[0]]: 9 };"
            "const changed = g.analysisGate(id, changedValues, acks);"
            "const never = g.analysisGate(id, changedValues, {});"
            "console.log(JSON.stringify([[open.canRun, open.changedOnly, g.showResults(open)],"
            " [changed.canRun, changed.changedOnly, g.showResults(changed)],"
            " [never.canRun, never.changedOnly, g.showResults(never)]]))")
    opened, changed, never = _node(code)
    assert opened == [True, False, True]
    assert changed == [False, True, True]          # confirmed once, changed since: stale, still shown
    assert never == [False, False, False]          # never defined by a person: the numbers stay withheld
    panel = (SRC / "workbench" / "AnalysesPanel.tsx").read_text(encoding="utf-8")
    assert "run?.stale || changedOnly" in panel and "Confirm changed inputs" in panel


def test_suggested_mass_requirement_is_the_spacecraft_launch_mass_by_test():
    mod = json.dumps(str(SRC / "workbench" / "suggestedReqs.ts"))
    reqs = _node(f"import * as m from {mod}; console.log(JSON.stringify(m.SUGGESTED_REQS))")
    assert not any("mission mass" in r["text"] for r in reqs["0"])
    launch = next(r for r in reqs["1"] if r["text"].startswith("The launch mass of the spacecraft"))
    assert launch["method"] == "T"
    assert all(r["method"] == "T" for lvl in ("1", "2") for r in reqs[lvl] if "mass shall not exceed" in r["text"])
    panel = (SRC / "workbench" / "RequirementsPanel.tsx").read_text(encoding="utf-8")
    assert "2: 'system'" in panel and "2: 'subsystem'" not in panel


def test_the_workbench_reads_the_tab_table_from_the_server():
    wb = (SRC / "workbench" / "LevelWorkbench.tsx").read_text(encoding="utf-8")
    tl = (SRC / "workbench" / "tabLevels.ts").read_text(encoding="utf-8")
    assert "/tab-levels" in tl and "useTabLevels(studyId, focusElementId)" in wb
    assert "tabs-not-offered" in wb and "Open it here" in wb and "x.reason?.[lang]" in wb
    # no copy of the rule in the frontend: the tab lists by place exist on the server only
    for copy in ("'fdir', 'aocs'", "mission:", "ground:"):
        assert copy not in tl
    assert "openTabWhereOffered" in (SRC / "workbench" / "VVPanel.tsx").read_text(encoding="utf-8")
    bl = (SRC / "workbench" / "budgetLevels.ts").read_text(encoding="utf-8")
    assert "el.spacecraft_resources" in bl


def test_budget_panel_shows_one_mass_figure_the_daily_closure_and_names_the_peaks():
    bp = (SRC / "workbench" / "BudgetPanel.tsx").read_text(encoding="utf-8")
    assert "DailyDataClosure" in bp and "budget?.daily_closure" in bp and "MB/day" in bp
    assert "Sum of unit peaks" in bp and "t('Peak')" not in bp and "worst_mode_w" in bp
    assert "ruMass.total_dry_kg" in bp and "study hold; ladder {{pct}} %" in bp
    assert "The launch capacity is a limit on the space segment; no other segment takes a share of it." not in bp


def test_stack_builder_asks_for_a_waiver_and_shows_it():
    sb = (SRC / "spacecraft" / "stack" / "StackBuilder.tsx").read_text(encoding="utf-8")
    api = (SRC / "spacecraft" / "stack" / "stackApi.ts").read_text(encoding="utf-8")
    assert "stack-waiver-form" in sb and "act.approve(waiver.trim())" in sb and "real.waiver" in sb
    assert "waiver ? { waiver } : {}" in api


def test_small_carry_overs():
    assert not (SRC / "components" / "ExportsPanel.tsx").exists()
    collab = (SRC / "workbench" / "useCollaboration.ts").read_text(encoding="utf-8")
    assert "?name=" not in collab and "type: 'hello', name: userName" in collab
    fmt = (SRC / "logbook" / "format.ts").read_text(encoding="utf-8")
    assert "data.held_until" in fmt and "until the end of the course" in fmt
    tower = (SRC / "components" / "MarginTower.tsx").read_text(encoding="utf-8")
    assert "soc_computed === false" in tower and "t('not computed')" in tower and "gen <= 0" in tower
    for f in ("workbench/missionDef.ts", "components/TimingBudget.tsx"):
        assert "6371" not in (SRC / f).read_text(encoding="utf-8")


def test_the_rulings_catalogue_is_complete_and_follows_the_french_rules():
    cat = json.loads((SRC / "i18n" / "locales" / "fr.rulings.json").read_text(encoding="utf-8"))
    assert list(cat) == sorted(cat) and cat["__ui_lang__"] == "fr"
    others: dict = {}
    for f in sorted((SRC / "i18n" / "locales").glob("fr*.json")):
        if f.name != "fr.rulings.json":
            others.update(json.loads(f.read_text(encoding="utf-8")))
    assert not [k for k in cat if k in others]
    for k, v in cat.items():
        assert v.strip(), k
        assert "carnet de bord" not in v.lower()
        assert not re.search(r"[^\s  ] ?[:;!?](\s|$)", v.replace("http://", "")) or " :" not in v, (k, v)
        assert " :" not in v and " ;" not in v, (k, v)        # no ordinary space before : or ;
        assert sorted(re.findall(r"\{\{\w+\}\}", k)) == sorted(re.findall(r"\{\{\w+\}\}", v)), k
    # every sentence the changed panels pass to t() has its French
    fr = {**others, **cat}
    need = ["Sum of unit peaks", "Open it here", "Approve with a waiver…", "Confirm changed inputs", "not computed",
            "The launch mass of the spacecraft shall not exceed [N] kg"]
    assert not [k for k in need if k not in fr]
