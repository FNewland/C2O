"""Case files, CLI, benchmarks, VALIDATION.md, i18n, data manifest and the licence boundary."""
import json
import re

import pytest
import yaml

from dependability_testutil import BENCH, EXAMPLES, PKG
from c2o_core import bench
from c2o_dependability import cli
from c2o_dependability.cases import CaseError, run_case


@pytest.fixture(scope="module")
def results(repo):
    return {r.case.id: r for r in bench.run(bench.load_dir(BENCH))}


@pytest.mark.parametrize("path", sorted(BENCH.glob("*.yaml")), ids=lambda p: p.stem)
def test_benchmark_file(path, results):
    r = results[bench.Benchmark.from_yaml(path).id]
    assert r.passed, f"{r.case.id}: {r.value} vs {r.case.expected}"


def test_every_method_benchmarked(results):
    from c2o_dependability.methods import table
    assert {st for *_, st in table(list(results.values()))} == {"benchmarked"}


def test_validation_md_is_current(results, tmp_path):
    from c2o_dependability.validation import write_validation
    new = write_validation(tmp_path / "V.md", list(results.values())).read_text(encoding="utf-8")
    assert new == (PKG / "VALIDATION.md").read_text(encoding="utf-8"), \
        "VALIDATION.md is stale: run c2o-dependability validate --write tools/dependability/VALIDATION.md"
    assert "FAIL" not in new


def test_cli_rbd_json_and_numbers(capsys, tmp_path, repo):
    assert cli.main(["rbd", "--input", str(EXAMPLES / "eosat1_rbd_obc_pair.yaml"), "--format", "json",
                     "--out", str(tmp_path), "--seed", "5"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["passed"] and round(d["result"]["numbers"]["R@3 yr"], 6) == 0.999167
    assert d["result"]["monte_carlo"]["seed"] == 5 and d["methods"]["standby"] == "benchmarked"
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "c2o_dependability" in text and "R(3 yr)" in text
    assert (tmp_path / "rbd_result.json").is_file()


def test_cli_exit_status_on_failed_check(capsys, repo):
    assert cli.main(["derate", "--input", str(EXAMPLES / "eosat1_derating.yaml")]) == 1
    assert "**FAIL** INA226-Q1" in capsys.readouterr().out


def test_cli_plots(tmp_path, repo, capsys):
    assert cli.main(["rbd", "--input", str(EXAMPLES / "eosat1_rbd_mission.yaml"), "--out", str(tmp_path),
                     "--plot", "--format", "yaml"]) == 0
    assert cli.main(["fmeca", "--input", str(EXAMPLES / "eosat1_fmeca.yaml"), "--out", str(tmp_path), "--plot",
                     "--lang", "fr"]) == 0
    assert (tmp_path / "dependability_rbd.png").is_file() and (tmp_path / "dependability_fmeca_matrix_fr.png").is_file()


def test_quick_commands(capsys):
    assert cli.main(["kofn", "--r", "0.98", "--k", "3", "--n", "4"]) == 0
    assert yaml.safe_load(capsys.readouterr().out)["R"] == pytest.approx(0.99766, abs=1e-5)
    assert cli.main(["standby", "--fit", "1500", "--time", "3 yr", "--dormant", "0.1"]) == 0
    out = yaml.safe_load(capsys.readouterr().out)
    assert out["R"] == pytest.approx(out["R_closed_form"], abs=1e-12) and round(out["R"], 6) == 0.999167
    assert cli.main(["successrun", "--R", "0.98", "--C", "0.9"]) == 0
    assert yaml.safe_load(capsys.readouterr().out)["n"] == 114
    assert cli.main(["tables"]) == 0 and "eee-inst-002" in capsys.readouterr().out
    assert cli.main(["tables", "ecss-q-st-30-02c"]) == 0
    capsys.readouterr()
    assert cli.main(["data"]) == 0
    assert all(yaml.safe_load(capsys.readouterr().out).values())


def test_french_output(capsys, repo):
    cli.main(["fta", "--input", str(EXAMPLES / "eosat1_fta_command_link.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Vérifications" in out and "Coupe" in out and "conforme" in out


def test_french_catalogue_complete():
    from c2o_core import i18n
    i18n._catalogues()
    st = i18n.status()
    en = yaml.safe_load((PKG / "src/c2o_dependability/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_dependability/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr) and not [k for k in st["fr"]["missing"] if k.startswith("dep.")]
    used = set()
    for p in (PKG / "src/c2o_dependability").glob("*.py"):
        txt = p.read_text(encoding="utf-8")
        used |= set(re.findall(r'"(dep\.[a-z_.]+[a-z_])"', txt))
        for hdr in re.findall(r"_hdr\(lang, ([^)]*)\)", txt):
            used |= {f"dep.col.{k}" for k in re.findall(r'"([A-Za-z_]+)"', hdr)}
    missing = {k for k in used if k not in en and not k.endswith(".")}
    assert not missing, missing


def test_data_manifest():
    from c2o_dependability.datafiles import manifest, verify_all
    assert all(verify_all().values())
    files = {p.name for p in (PKG / "src/c2o_dependability/data").glob("*.yaml")} - {"MANIFEST.yaml"}
    assert files == set(manifest())


@pytest.mark.parametrize("text, msg", [
    ("schema: c2o.dependability.rbd/1\nmission_time: 3\nroot: {name: u, fit: 1}\n", "give a unit"),
    ("schema: c2o.dependability.rbd/1\nmission_time: 3 yr\nroot: {name: u, fit: 1}\ncolour: red\n", "unknown keys"),
    ("schema: c2o.dependability.rbd/1\nmission_time: 3 yr\nroot: {name: u, fit: 1}\nexpect: [{key: nope, value: 1}]\n",
     "no result named"),
    ("schema: c2o.dependability.partscount/1\nmission_time: 1 yr\nparts: [{part: a, fit: 1}]\n", "source"),
    ("schema: c2o.dependability.fta/1\nevents: {A: {q: 0.1}}\ngates: {TOP: {type: or, inputs: [B]}}\n", "neither"),
    ("schema: c2o.dependability.derate/1\nparts: [{ref: x, family: capacitor_ceramic, rating: {voltage: 63},"
     " applied: {voltage: 34 V}, temperature: {ambient: 25 degC}}]\n", "give a unit"),
    ("schema: c2o.dependability.derate/1\nparts: [{ref: x, family: capacitor_ceramic, rating: {voltage: 63 V},"
     " applied: {voltage: 34 V}, temperature: {case: 25 degC}}]\n", "ambient"),
    ("schema: c2o.other/1\n", "not a dependability case"),
])
def test_case_errors(tmp_path, text, msg):
    p = tmp_path / "c.yaml"
    p.write_text(text, encoding="utf-8")
    with pytest.raises(CaseError, match=msg):
        run_case(p)


def test_engineering_estimate_label(tmp_path, monkeypatch, capsys):
    from c2o_dependability import methods
    monkeypatch.setattr(methods, "benchmark_ids", lambda *a: frozenset())
    p = tmp_path / "c.yaml"
    p.write_text("schema: c2o.dependability.rbd/1\nmission_time: 1 yr\nroot: {name: u, fit: 1000}\n", encoding="utf-8")
    assert cli.main(["rbd", "--input", str(p)]) == 0
    assert "Engineering estimate" in capsys.readouterr().out


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_dependability").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path


def test_examples_have_schema_and_title():
    for p in EXAMPLES.glob("*.yaml"):
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        assert d["schema"].startswith("c2o.dependability.") and d.get("title"), p.name
