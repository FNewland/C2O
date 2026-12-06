"""Command line, exit codes, NUMBERS rows, French output, data manifest, licence boundary,
and every EOSAT-1 example run through the CLI."""
import hashlib
import json
import re
from pathlib import Path

import pytest
import yaml

from se_trace_testutil import BENCH, EXAMPLES, PKG
from c2o_se_trace import cli


def _run(capsys, *argv):
    code = cli.main([str(a) for a in argv])
    return code, capsys.readouterr()


def test_eosat1_examples_through_the_cli(capsys, tmp_path):
    """Each EOSAT-1 example with the exit status its content implies."""
    expect = [
        (("check", "--input", EXAMPLES / "requirements"), 0),
        (("check", "--input", EXAMPLES / "requirements", "--strict"), 1),       # forbidden terms
        (("rtm", "--input", EXAMPLES / "requirements"), 0),
        (("trace", "--input", EXAMPLES / "requirements"), 1),                   # SR-MASS-001 12.40 > 12.00 kg
        (("trace", "--input", EXAMPLES / "requirements", "--report-only"), 0),
        (("trace", "--input", EXAMPLES / "timers"), 1),                         # SR-CDS-001 900 s short
        (("vcd", "--input", EXAMPLES / "vcd", "--evidence", EXAMPLES / "evidence"), 0),
        (("vcd", "--input", EXAMPLES / "requirements", "--at", "CDR"), 0),
        (("testmatrix", "--input", EXAMPLES / "vcd", "--evidence", EXAMPLES / "evidence"), 0),
        (("margins", "--input", EXAMPLES / "budgets" / "eosat1_dv.yaml", "--policy", "eosat1_prop_rule"), 0),
        (("margins", "--input", EXAMPLES / "budgets" / "eosat1_dv.yaml"), 0),   # iodine thruster: both rules close
        (("margins", "--input", EXAMPLES / "budgets" / "eosat1_power.yaml"), 0),
        (("margins", "--input", EXAMPLES / "budgets" / "eosat1_dv_elr_reserve.yaml"), 0),
        (("margins", "--input", EXAMPLES / "budgets" / "eosat1_mass.yaml"), 1),  # negative against 12.00 kg
        (("history", "--input", EXAMPLES / "budgets", "--budget", "mass", "--plot", "--out", tmp_path), 1),
        (("run", "--input", EXAMPLES / "vcd" / "eosat1_vcd_ar_sample.yaml"), 0),
        (("policies",), 0),
    ]
    for argv, code in expect:
        got, _ = _run(capsys, *argv)
        assert got == code, argv
    assert list(tmp_path.glob("se_trace_history_mass*.png"))


def test_json_output_and_numbers_rows(capsys, tmp_path):
    code, out = _run(capsys, "margins", "--input", EXAMPLES / "budgets" / "eosat1_dv.yaml", "--format", "json",
                     "--out", tmp_path)
    d = json.loads(out.out)
    # iodine thruster: both policies close (the former module failed the ESA rule, exit status 1)
    assert code == 0 and d["passed"] is True and d["tool"] == "c2o_se_trace"
    req = {r["policy"]: round(r["required"], 1) for r in d["result"]["budgets"][0]["results"]}
    assert req == {"eosat1_prop_rule": 65.8, "esa_sre_pa_2011_097": 75.7}
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "dv required at CDR (eosat1_prop_rule)" in text and "c2o_se_trace" in text
    assert (tmp_path / "margins_result.json").is_file()


def test_french_output(capsys):
    _, out = _run(capsys, "vcd", "--input", EXAMPLES / "vcd", "--lang", "fr")
    assert "Fermées par une demande de dérogation (RFD)" in out.out and "Vérifications" in out.out
    _, out = _run(capsys, "trace", "--input", EXAMPLES / "timers", "--lang", "fr")
    assert "NON CONFORME" in out.out and "Écart sur l'exigence mère" in out.out


def test_export_and_import_round_trip(capsys, tmp_path):
    for fmt in ("reqif", "sdoc", "csv", "yaml"):
        code, _ = _run(capsys, "export", "--input", EXAMPLES / "requirements", "--to", fmt, "--out", tmp_path)
        assert code == 0
    for ext in ("reqif", "sdoc"):
        code, _ = _run(capsys, "import", "--input", tmp_path / f"requirements.{ext}", "--out", tmp_path / ext)
        assert code == 0
        code, out = _run(capsys, "check", "--input", tmp_path / ext / f"requirements.yaml", "--format", "json")
        assert json.loads(out.out)["result"]["n"] == 47


def test_validate_reports_every_benchmark(capsys):
    code, out = _run(capsys, "validate")
    n = len(list(BENCH.glob("*.yaml")))
    assert code == 0 and out.out.count("| pass |") == n and "FAIL" not in out.out


def test_benchmarks_cite_their_source():
    for p in BENCH.glob("*.yaml"):
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        assert d["citation"] and d["status"] in ("V", "C", "closed form", "consistency"), p.name
        if d["status"] in ("V", "C") and "books/D1" not in d["citation"]:
            assert d.get("url", "").startswith("https://"), p.name


def test_validation_md_matches_the_validate_command(capsys):
    """VALIDATION.md section 1 is the output of `c2o-se_trace validate --report md`."""
    _, out = _run(capsys, "validate")
    text = (PKG / "VALIDATION.md").read_text(encoding="utf-8")
    assert out.out.strip() in text


def test_data_manifest_hashes():
    man = yaml.safe_load((PKG / "src" / "c2o_se_trace" / "data" / "MANIFEST.yaml").read_text(encoding="utf-8"))
    files = {f["file"] for f in man["files"]}
    data = PKG / "src" / "c2o_se_trace" / "data"
    assert files == {str(p.relative_to(data)) for p in data.rglob("*.yaml") if p.name != "MANIFEST.yaml"}
    for f in man["files"]:
        assert hashlib.sha256((data / f["file"]).read_bytes()).hexdigest() == f["sha256"], f["file"]


def test_i18n_catalogues_complete():
    i18n_dir = PKG / "src" / "c2o_se_trace" / "i18n"
    en = yaml.safe_load((i18n_dir / "en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((i18n_dir / "fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr) and all(fr[k] for k in fr)
    used = set()
    for p in (PKG / "src" / "c2o_se_trace").glob("*.py"):
        used |= set(re.findall(r'\bt\(\s*"([a-z_]+\.[a-z0-9_.-]+)"', p.read_text(encoding="utf-8")))
    missing = {k for k in used if (k if k.startswith("se_trace.") else f"se_trace.{k}") not in en}
    assert not missing


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_se_trace").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path


def test_unknown_schema_refused(tmp_path, capsys):
    p = tmp_path / "x.yaml"
    p.write_text("schema: c2o.other/1\n", encoding="utf-8")
    with pytest.raises(Exception, match="not a se_trace case"):
        cli.main(["run", "--input", str(p)])
