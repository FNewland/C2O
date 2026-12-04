"""CLI, case files, examples, benchmarks, DRD data, French catalogue, licence boundary."""
import json
import re
import shutil

import pytest
import yaml

from aitk_common import BENCH, EXAMPLES, PKG
from c2o_ait_kit import cli, drd
from c2o_ait_kit.cases import CaseError, run_case
from c2o_ait_kit._core import bench, i18n


def test_examples_run():
    """Every EOSAT-1 example reproduces its V1 numbers; the NCR log fails on purpose (test_ncr)."""
    for f in sorted(EXAMPLES.glob("*.yaml")):
        doc = yaml.safe_load(f.read_text(encoding="utf-8"))
        if doc["schema"] == "c2o.ait_kit.asrun/1":
            continue
        r = run_case(f)
        assert r.passed == (f.name != "ncr_log_tvac.yaml"), (f.name, [c for c in r.checks if not c.passed])


def test_procedure_cli_writes_documents(tmp_path, capsys):
    assert cli.main(["procedure", "--input", str(EXAMPLES / "ait_eps_001_procedure.yaml"),
                     "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "## 14. Step-by-step procedure" in out and "GET_PARAM_COMMENT" in out
    canon = yaml.safe_load((tmp_path / "AIT-EPS-001.yaml").read_text(encoding="utf-8"))
    assert canon["schema_version"] == 1 and len(canon["steps"]) == 53
    nums = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "c2o_ait_kit" in nums and "engineering estimate" in nums
    assert (tmp_path / "AIT-EPS-001.md").is_file() and (tmp_path / "procedure_result.md").is_file()


def test_report_cli_json(tmp_path, capsys):
    assert cli.main(["report", "--input", str(EXAMPLES / "ait_eps_001b_report.yaml"), "--format", "json",
                     "--out", str(tmp_path)]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["passed"] and d["result"]["summary"]["near_limit"] == 1
    ev = yaml.safe_load((tmp_path / "TR-AIT-EPS-001B-EX_vcd_evidence.yaml").read_text(encoding="utf-8"))
    assert ev["schema"] == "c2o.ait_kit.evidence/1" and ev["synthetic"] is True


def test_quick_commands(capsys):
    assert cli.main(["duration", "--tc", "20", "--verify", "30", "--setup", "30 min", "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert round(d["hours"], 2) == 1.08 and d["label"] == "engineering estimate"       # V1 P8.6
    assert cli.main(["card", "--card", "commissioning/eps_checkout.md", "--format", "json"]) == 0
    c = json.loads(capsys.readouterr().out)
    assert c["counts"]["tlm_checks"] == 11
    assert cli.main(["card", "--card", "commissioning/eps_checkout.md", "--grammar", "lenient", "--format", "json"]) == 0
    c = json.loads(capsys.readouterr().out)
    assert (c["counts"]["verify_convertible"], c["counts"]["tlm_checks"]) == (9, 14)
    assert cli.main(["drd", "tpro"]) == 0 and "Step-by-step procedure" in capsys.readouterr().out
    assert cli.main(["ncr-new", "--id", "NCR-100"]) == 0
    assert "procedure_no" in capsys.readouterr().out
    assert cli.main(["ncr", "--input", str(EXAMPLES / "ncr_log_tvac.yaml")]) == 1
    assert cli.main(["validate"]) == 0


def test_benchmarks_all_pass():
    res = bench.run(bench.load_dir(BENCH))
    assert len(res) >= 19 and all(r.passed for r in res), [r.case.id for r in res if not r.passed]
    verified = [r for r in res if r.case.status == "V"]
    assert {r.case.id for r in verified} == {"ecss-tpro-drd-headings", "ecss-trpt-drd-headings",
                                             "ecss-ncr-drd-fields"}
    assert all(r.case.url.startswith("https://ecss.nl/") for r in verified)


def test_drd_manifest_checksum(tmp_path, monkeypatch):
    for k in drd.FILES:
        assert drd.load(k).status == "V"
    shutil.copytree(drd.DATA, tmp_path / "data")
    f = tmp_path / "data" / drd.FILES["trpt"]
    f.write_text(f.read_text(encoding="utf-8").replace("Anomalies", "Anomaly"), encoding="utf-8")
    monkeypatch.setattr(drd, "DATA", tmp_path / "data")
    with pytest.raises(drd.ChecksumError):
        drd.load("trpt")


def test_french(capsys):
    en = yaml.safe_load((PKG / "src/c2o_ait_kit/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_ait_kit/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr) and all(fr[k].strip() for k in fr)
    assert cli.main(["procedure", "--input", str(EXAMPLES / "ait_eps_001_procedure.yaml"), "--lang", "fr"]) == 0
    out = capsys.readouterr().out
    assert "## 14. Procédure pas à pas" in out and "Vérifications" in out and "Contrôler la télémesure" in out
    d = drd.load("tpro")
    titles = {h["key"]: i18n.t(f"ait.drd.tpro.{h['key']}", "fr") for h in d.headings}
    assert len(drd.covered(out, d, titles)) == 14
    assert cli.main(["report", "--input", str(EXAMPLES / "ait_eps_001b_report.yaml"), "--lang", "fr"]) == 0
    assert "## 4. Résultats d'essai" in capsys.readouterr().out


def test_case_errors(tmp_path):
    p = tmp_path / "c.yaml"
    p.write_text("schema: c2o.ait_kit.procedure/1\ncard: commissioning/eps_checkout.md\ncolour: blue\n",
                 encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.ait_kit.procedure/1\ncard: commissioning/eps_checkout.md\nduration: {setup: 60}\n",
                 encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.ait_kit.procedure/1\ncard: commissioning/eps_checkout.md\nexpected: {nonsense: 1}\n",
                 encoding="utf-8")
    with pytest.raises(CaseError, match="unknown quantity"):
        run_case(p)
    p.write_text("schema: c2o.other/1\n", encoding="utf-8")
    with pytest.raises(CaseError, match="not an ait_kit case"):
        run_case(p)


def test_no_gpl_imports_and_no_sim_writes(repo):
    for path in (PKG / "src" / "c2o_ait_kit").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path
        assert "write_text" not in text or path.name == "cli.py", path      # only the CLI writes, to --out
