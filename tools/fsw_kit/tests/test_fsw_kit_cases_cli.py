"""Case files, CLI, i18n, licence boundary, SpaceCDF Phase A limiting case, VALIDATION.md."""
import ast
import json
import re
from pathlib import Path

import pytest
import yaml

from fsw_kit_testutil import EXAMPLES, PKG, REPO
from c2o_fsw_kit import cli, pus
from c2o_fsw_kit.cases import CaseError, run_case

CASES = sorted(p for p in EXAMPLES.glob("*.yaml") if not p.name.endswith(("_extensions.yaml", "_map.yaml")))


@pytest.mark.parametrize("path", CASES, ids=[p.stem for p in CASES])
def test_every_example_passes(path, repo):
    r = run_case(path)
    assert r.passed, [(c.name, c.detail) for c in r.checks if not c.passed]
    assert r.checks


def test_rate_groups_example_reproduces_s7(repo):
    r = run_case(EXAMPLES / "eosat1_rate_groups.yaml")
    assert [x["response_ms"] for x in r.data["rta"]] == [70.0, 190.0, 490.0]
    assert r.data["simulation"]["worst_response_ms"] == {"RG-A": 70.0, "RG-1": 190.0, "RG-S": 490.0}
    assert [m["max_wcet_ms"] for m in r.data["max_wcet"]] == [440.0, 425.0]
    assert round(r.data["breakdown"]["factor"], 3) == 3.448
    assert [round(v, 1) for v in r.data["scale"][0]["response_ms"].values()] == [202.8, 753.1, 3881.4]
    wd = r.data["watchdog"]
    assert (wd["timeout_s"], wd["kick_interval_max_ms"], wd["missed_kicks_tolerated"]) == (30.0, 1130.0, 25)
    assert wd["detection_latency_worst_s"] == pytest.approx(31.13)


def test_extension_provenance(repo):
    from c2o_fsw_kit.cases import _load, SCHED_KEYS
    case, _ = _load(EXAMPLES / "eosat1_rate_groups.yaml", "c2o.fsw_kit.sched/1", SCHED_KEYS)
    prov = case["_provenance"]
    assert "s7_extensions.yaml [S7]" in prov["tasks[0].wcet"]
    assert prov["tasks[0].period"].startswith("subsystems/aocs.yaml:integration.h_s")


def test_blocking_case_is_labelled(repo):
    r = run_case(EXAMPLES / "s7_we3_3_blocking_bound.yaml")
    assert r.data["blocking"]["B_ms"] == {"H": 6.0, "M": 6.0, "L": 0.0}
    assert any("engineering estimate" in x for x in r.labels)


def test_refusals(tmp_path):
    p = tmp_path / "s.yaml"
    p.write_text("schema: c2o.fsw_kit.sched/1\ntasks:\n  - {name: a, period: 10, wcet: \"1 ms\"}\n")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.fsw_kit.sched/1\ntasks:\n  - {name: a, period: \"10 ms\", wcet: \"1 ms\"}\ncolour: x\n")
    with pytest.raises(Exception, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.fsw_kit.sched/1\ntasks:\n  - {name: a, period: \"10 ms\", rate: \"1 Hz\", wcet: \"1 ms\"}\n")
    with pytest.raises(CaseError, match="exactly one"):
        run_case(p)
    p.write_text("schema: c2o.fsw_kit.sched/1\ntasks:\n  - {name: a, period: \"10 ms\", wcet: \"1 ms\", jitter: \"1 ms\"}\n")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.fsw_kit.other/1\n")
    with pytest.raises(CaseError):
        run_case(p)
    p.write_text("schema: c2o.fsw_kit.inversion/1\njobs:\n  - {name: a, priority: 1, release: \"0 ms\", "
                 "segments: [[io, \"1 ms\"]]}\n")
    with pytest.raises(CaseError):
        run_case(p)
    p.write_text("schema: c2o.fsw_kit.dictdiff/1\na: {kind: eosat1}\nb: xtce\n")
    with pytest.raises(CaseError):
        run_case(p)


def test_failing_case_exits_1(tmp_path, capsys):
    p = tmp_path / "m.yaml"
    p.write_text("schema: c2o.fsw_kit.sched/1\ntasks:\n  - {name: a, period: \"4 ms\", wcet: \"2 ms\"}\n"
                 "  - {name: b, period: \"6 ms\", wcet: \"3 ms\"}\n")
    assert cli.main(["sched", "--input", str(p)]) == 1
    assert "FAIL" in capsys.readouterr().out


def test_cli_outputs(tmp_path, capsys, repo):
    assert cli.main(["run", "--input", str(EXAMPLES / "s7_we3_3_inversion.yaml"), "--out", str(tmp_path),
                     "--format", "json", "--plot"]) == 0
    d = json.loads((tmp_path / "inversion_result.json").read_text())
    assert d["passed"] and d["result"]["protocols"]["none"]["response"]["H"] == 0.034
    assert "Response H (none)" in (tmp_path / "NUMBERS.md").read_text()
    assert (tmp_path / "fsw_kit_inversion.png").is_file()
    assert cli.main(["sched", "--input", str(EXAMPLES / "eosat1_rate_groups.yaml"), "--out", str(tmp_path),
                     "--plot", "--lang", "fr"]) == 0
    assert (tmp_path / "fsw_kit_schedule_fr.png").is_file()
    out = capsys.readouterr().out
    assert "ordonnançable" in out and "Vérifications" in out
    assert cli.main(["rta", "--tasks", "a:7ms:3ms,b:12ms:3ms,c:20ms:5ms", "--format", "json"]) == 0
    rta = json.loads(capsys.readouterr().out)
    assert rta["response_ms"] == {"a": 3.0, "b": 6.0, "c": 20.0}
    assert cli.main(["bound", "--n", "3"]) == 0 and "0.7797" in capsys.readouterr().out
    assert cli.main(["standard", "17"]) == 0 and "TM[17,2]" in capsys.readouterr().out
    assert cli.main(["coverage", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["totals"]["telecommands"] == 220
    assert cli.main(["export-fprime", "--out", str(tmp_path / "e.json")]) == 0
    assert len(json.loads((tmp_path / "e.json").read_text())["commands"]) == 220
    assert cli.main(["pus", "--input", str(EXAMPLES / "eosat1_pus_coverage.yaml"), "--lang", "fr"]) == 0
    assert "sous-service" in capsys.readouterr().out
    assert cli.main(["dictdiff", "--input", str(EXAMPLES / "eosat1_dictdiff_fprime.yaml"), "--format", "yaml"]) == 0


def test_validate_and_validation_md(capsys, repo):
    assert cli.main(["validate"]) == 0
    table = capsys.readouterr().out
    assert table.count("| pass |") == len(list((PKG / "benchmarks").glob("*.yaml")))
    assert cli.main(["validate", "--document"]) == 0
    doc = capsys.readouterr().out
    shipped = (PKG / "VALIDATION.md").read_text(encoding="utf-8")
    strip = lambda s: re.sub(r"\(version .*?\):", "", s.split("\n", 3)[3])   # noqa: E731  (date/Python line)
    assert strip(doc) == strip(shipped), "VALIDATION.md is stale: run c2o-fsw_kit validate --document"


def test_french_catalogue_complete():
    en = yaml.safe_load((PKG / "src/c2o_fsw_kit/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_fsw_kit/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k in en:
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k
    # every key the code uses exists
    used = set()
    for py in (PKG / "src/c2o_fsw_kit").glob("*.py"):
        used |= set(re.findall(r"\"(fsw\.[a-z_.]+)\"", py.read_text(encoding="utf-8")))
    assert used <= set(en), used - set(en)


def test_licence_boundary():
    for py in (PKG / "src").rglob("*.py"):
        tree = ast.parse(py.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    continue                                   # relative import inside the package
                names = [node.module or ""]
            else:
                continue
            for n in names:
                assert not n.startswith(("smo_", "sim")), f"{py.name} imports {n}"
                assert n.split(".")[0] in {"c2o_core", "yaml", "json", "re", "math", "sys", "platform",
                                           "argparse", "dataclasses", "fractions", "functools", "typing",
                                           "pathlib", "collections", "xml", "datetime", "__future__",
                                           "matplotlib", "importlib"}, n


def test_spacecdf_phase_a_limiting_case(repo):
    """SpaceCDF's Phase A PUS service list (design/configs/cdr_rules.yaml, marked 'to verify') against
    the standard file and EOSAT-1's configured services: same service numbers, same default set."""
    rules = yaml.safe_load((repo / "design" / "configs" / "cdr_rules.yaml").read_text(encoding="utf-8"))
    lst = rules["pus_services"]["list"]
    std = pus.load_standard()
    assert sorted(s["service"] for s in lst) == sorted(std.names)
    default = sorted(s["service"] for s in lst if s.get("default"))
    cov = pus.coverage(repo / "sim" / "configs" / "eosat1")
    assert default == sorted(r.service for r in cov.services if r.configured)
    # names: every SpaceCDF name matches the standard's except ST[18] (PUS-A wording)
    differ = [s["service"] for s in lst if s["name"]["en"].lower().replace("on-board ", "")
              not in std.names[s["service"]].lower().replace("on-board ", "")
              and std.names[s["service"]].lower().replace("on-board ", "") not in s["name"]["en"].lower()]
    assert differ == [18]
