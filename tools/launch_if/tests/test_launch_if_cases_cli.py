"""Case files, CLI, exit codes, French output, T5 hand-over, licence boundary."""
import json
import re

import pytest

from launch_if_testutil import EXAMPLES, PKG
from c2o_launch_if import cli
from c2o_launch_if.caseio import CaseError
from c2o_launch_if.cases import run_case

ALL = sorted(p.name for p in EXAMPLES.glob("eosat1_*.yaml"))
EXIT = {"eosat1_fit_exopod_6uxl.yaml": 1, "eosat1_fit_cds_6u.yaml": 1, "eosat1_fit_lsp.yaml": 1,
        "eosat1_inhibits.yaml": 1, "eosat1_timeline.yaml": 1, "eosat1_procurement.yaml": 1,
        "eosat1_massprops.yaml": 0, "eosat1_icd.yaml": 0}


def test_every_example_has_an_expected_exit():
    assert set(ALL) == set(EXIT)


@pytest.mark.parametrize("name", ALL)
def test_examples_run(name, capsys):
    assert cli.main(["run", "--input", str(EXAMPLES / name), "--format", "json"]) == EXIT[name]
    d = json.loads(capsys.readouterr().out)
    assert d["tool"] == "c2o_launch_if"


def test_fit_matrix_and_handover(tmp_path):
    r = run_case(EXAMPLES / "eosat1_fit_exopod_6uxl.yaml")
    fails = [m.requirement for m in r.matrix if m.verdict == "fail"]
    assert fails == ["No RF emission before the minimum delay after separation"]
    assert r.data["matrix_counts"] == {"pass": 13, "fail": 1, "open": 5, "info": 2}
    tl = r.data["test_levels"]
    assert tl["run_by"] == "c2o_testlevels" and round(tl["grms"]["protoflight"], 2) == 8.19
    assert all(c.passed for c in r.checks)
    assert cli.main(["fit", "--input", str(EXAMPLES / "eosat1_fit_exopod_6uxl.yaml"), "--out", str(tmp_path),
                     "--plot"]) == 1
    assert "c2o.testlevels.random/1" in (tmp_path / "testlevels_random_case.yaml").read_text(encoding="utf-8")
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "mass margin to exopod-nova 6UXL" in text and "c2o_launch_if" in text
    assert list(tmp_path.glob("*.png"))


def test_lsp_prohibitions():
    r = run_case(EXAMPLES / "eosat1_fit_lsp.yaml")
    fails = {m.clause.split(" (")[0] for m in r.matrix if m.verdict == "fail"}
    assert any("6.2.5" in f for f in fails) and any("6.2.4" in f for f in fails)
    assert not any("6.2.10" in f for f in fails)         # X8 transmitter timer meets 45 min


def test_french_output(capsys):
    cli.main(["fit", "--input", str(EXAMPLES / "eosat1_fit_cds_6u.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Masse au lancement" in out and "NON CONFORME" in out


def test_french_catalogue_complete():
    import yaml
    en = yaml.safe_load((PKG / "src/c2o_launch_if/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_launch_if/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k in en:
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k


def test_quick_commands(capsys):
    assert cli.main(["cutsets", "--top", "and(or(SWA,LIGHT),PA)", "--not-credited", "PA",
                     "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["inhibit_count"] == 1 and d["min_order"] == 2
    assert cli.main(["dispensers"]) == 0
    assert cli.main(["dispensers", "exopod-nova"]) == 0
    assert cli.main(["validate", "--report", "json"]) == 0


def test_validation_md_is_current(capsys):
    """VALIDATION.md is what the validate command writes (apart from nothing)."""
    assert cli.main(["validate", "--report", "md"]) == 0
    out = capsys.readouterr().out
    assert out == (PKG / "VALIDATION.md").read_text(encoding="utf-8")
    assert "| faulttree | validated |" in out and "| tipoff | engineering estimate |" in out


def test_refusals(tmp_path):
    p = tmp_path / "m.yaml"
    p.write_text("schema: c2o.launch_if.massprops/1\nmass: 12.4\ncg: ['0 mm', '0 mm', '0 mm']\n", encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.launch_if.timeline/1\ncolour: blue\ndesigns: []\n", encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.launch_if.nothing/1\n", encoding="utf-8")
    with pytest.raises(CaseError, match="not a launch_if case"):
        run_case(p)


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_launch_if").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path
