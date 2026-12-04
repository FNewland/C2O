"""Command line, i18n, data manifest and licence boundary."""
import hashlib
import re

import pytest
import yaml

from c2o_mfg import cli
from c2o_mfg.io import schema_of
from mfg_testutil import EXAMPLES, PKG, copy_examples, edit_yaml

RUNNABLE = sorted(p for p in EXAMPLES.glob("*.yaml")
                  if schema_of(p).split("/")[0].rsplit(".", 1)[-1] in
                  {"bom", "cost", "schedule", "procurement", "traveller", "asbuilt", "handover"})


@pytest.mark.parametrize("case", RUNNABLE, ids=lambda p: p.stem)
def test_every_example_runs_and_passes(case, capsys):
    assert cli.main(["run", "--input", str(case), "--format", "json"]) == 0
    assert '"passed": true' in capsys.readouterr().out


def test_out_dir_and_french(tmp_path, capsys):
    out = tmp_path / "out"
    rc = cli.main(["handover", "--input", str(EXAMPLES / "eosat1_handover_pfm.yaml"), "--out", str(out),
                   "--lang", "fr"])
    assert rc == 0
    text = capsys.readouterr().out
    assert "Liste de configuration telle que construite" in text and "Vérifications" in text
    for f in ("handover_result.md", "se_trace_evidence.yaml", "ait_integration_status.yaml", "cyclonedx.json"):
        assert (out / f).is_file()
    cli.main(["cost", "--input", str(EXAMPLES / "eosat1_cost.yaml"), "--out", str(out)])
    assert "cost P80" in (out / "NUMBERS.md").read_text()


def test_exit_status_on_failure(tmp_path):
    d = copy_examples(tmp_path)
    edit_yaml(d / "eosat1_traveller_harness.yaml",
              lambda doc: doc["steps"][4]["record"].update({"inspector": "A. Tremblay"}))
    assert cli.main(["traveller", "--input", str(d / "eosat1_traveller_harness.yaml")]) == 1


def test_small_commands(capsys):
    assert cli.main(["pert", "--o", "3", "--m", "5", "--p", "9"]) == 0
    assert yaml.safe_load(capsys.readouterr().out)["te"] == pytest.approx(32 / 6)
    assert cli.main(["explode", "--input", str(EXAMPLES / "eosat1_bom_pfm.yaml")]) == 0
    assert "..EO1-1410-001" in capsys.readouterr().out
    assert cli.main(["whereused", "--input", str(EXAMPLES / "eosat1_bom_pfm.yaml"), "--pn", "EO1-1210-001"]) == 0
    assert "EO1-1200" in capsys.readouterr().out
    assert cli.main(["kicad", "--csv", str(EXAMPLES / "eosat1_switch_board_kicad_bom.csv"), "--parent", "X"]) == 0
    doc = yaml.safe_load(capsys.readouterr().out)
    assert doc["schema"] == "c2o.mfg.parts/1" and len(doc["structure"]["X"]) == 4


def test_validate_all_benchmarks_pass(capsys):
    assert cli.main(["validate"]) == 0
    out = capsys.readouterr().out
    assert out.count("| pass |") == len(list((PKG / "benchmarks").glob("*.yaml")))


def test_i18n_catalogues_complete():
    en = yaml.safe_load((PKG / "src" / "c2o_mfg" / "i18n" / "en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src" / "c2o_mfg" / "i18n" / "fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k in en:
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k
    # every key used in the code exists
    src = "".join(p.read_text(encoding="utf-8") for p in (PKG / "src" / "c2o_mfg").glob("*.py"))
    for k in set(re.findall(r'"(mfg\.[a-z_]+\.[a-z_0-9]+|mfg\.[a-z_]+)"', src)):
        assert k in en, k


def test_data_manifest():
    data = PKG / "src" / "c2o_mfg" / "data"
    man = yaml.safe_load((data / "MANIFEST.yaml").read_text())
    for row in man["files"]:
        assert hashlib.sha256((data / row["file"]).read_bytes()).hexdigest() == row["sha256"], row["file"]


def test_licence_boundary():
    for p in (PKG / "src").rglob("*.py"):
        text = p.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+(smo_|sim\b|kicad|pcbnew|erpnext|odoo)", text, re.M), p
        # cyclonedx-python-lib is used only by the tests; no network library at run time (principle 9)
        assert not re.search(r"^\s*(from|import)\s+(cyclonedx|requests|urllib|http|socket)\b", text, re.M), p
