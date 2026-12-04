"""Benchmarks, method status labels, rule data, manifest and the French catalogue."""
import pytest
import yaml

from compliance_testutil import BENCH, PKG
from c2o_compliance import cli
from c2o_compliance import rules as rl
from c2o_compliance._core import bench, manifest
from c2o_compliance.methods import METHODS, STATUS

CASES = bench.load_dir(BENCH)


@pytest.mark.parametrize("case", CASES, ids=[c.id for c in CASES])
def test_benchmark(case):
    r = case.run()
    assert r.passed, f"{case.id}: {r.value} vs {case.expected}"
    assert case.citation and case.date_checked and case.kind


def test_method_status_matches_benchmarks():
    ids = {c.id: c for c in CASES}
    for method, bench_ids in METHODS.items():
        kinds = set()
        for b in bench_ids:
            assert b in ids, f"{method}: benchmark {b} has no file"
            kinds.add(ids[b].kind.split(" (")[0])
        validated = bool(kinds & {"published", "closed form"})
        if method == "report":
            continue
        assert (STATUS[method] == "validated") == validated, method
    listed = {b for v in METHODS.values() for b in v}
    assert set(ids) <= listed, f"benchmarks not attached to a method: {set(ids) - listed}"
    assert any(c.kind.startswith("published") and c.status == "V" for c in CASES)


def test_validate_command_and_document(capsys, tmp_path):
    assert cli.main(["validate"]) == 0
    table = capsys.readouterr().out
    assert table.count("| pass |") == len(CASES)
    assert cli.main(["validate", "--write", str(tmp_path / "V.md")]) == 0
    doc = (tmp_path / "V.md").read_text(encoding="utf-8")
    shipped = (PKG / "VALIDATION.md").read_text(encoding="utf-8")
    for c in CASES:
        assert c.title in shipped
    # the shipped file is the generated one (regenerate with: c2o-compliance validate --write VALIDATION.md)
    assert doc == shipped


def test_manifest_and_rule_sets():
    m = manifest()
    assert all(m.verify_all().values())
    assert m.unlisted() == []
    for sid in rl.SHIPPED:
        rs = rl.load_rules(sid)
        assert rs.rules and rs.url.startswith("https://")
        for r in rs.rules:
            assert r.status in ("V", "C") and r.clause and r.requirement and r.requirement_fr
    ised = rl.load_rules("ised")
    assert "SMSE-009-26" in ised.document
    assert {r.clause for r in ised.rules} == {"D6", "D9", "D10", "D11", "D15"}


def test_rule_evaluation():
    r = rl.Rule("t", "T1", "1", "lifetime_post_mission", "<=", 5 * 3.15576e7, "x")
    ev = {"lifetime_post_mission": rl.Evidence("lifetime_post_mission", {"mean": 1e8, "solmin": 2e8})}
    row = rl.evaluate(r, ev)
    assert row["verdict"] == rl.FAIL and row["value"] == 2e8          # worst of a ceiling = largest
    ev["lifetime_post_mission"].values = {"mean": 1e8}
    assert rl.evaluate(r, ev)["verdict"] == rl.PASS
    assert rl.evaluate(r, {})["verdict"] == rl.OPEN
    floor = rl.Rule("t", "T2", "1", "smallest_dimension", ">=", 0.1, "x")
    row = rl.evaluate(floor, {"smallest_dimension": rl.Evidence("smallest_dimension", {"a": 0.2, "b": 0.05})})
    assert row["value"] == 0.05 and row["verdict"] == rl.FAIL         # worst of a floor = smallest
    p50 = rl.Rule("t", "T3", "1", "lifetime_post_mission", "<", 5 * 3.15576e7, "x", statistic="p50")
    assert rl.evaluate(p50, ev)["verdict"] == rl.OPEN                 # p50 not computed


def test_rule_file_checks(tmp_path):
    p = tmp_path / "r.yaml"
    p.write_text("schema: c2o.compliance.rules/1\nid: x\nrules:\n  - {id: a, measure: lifetime_post_mission, "
                 "comparator: '<', limit: 5}\n", encoding="utf-8")
    with pytest.raises(rl.RuleError, match="needs a unit"):
        rl.load_rules(p)
    p.write_text("schema: c2o.compliance.rules/1\nid: x\nrules:\n  - {id: a, measure: brightness, "
                 "comparator: '<', limit: 7}\n", encoding="utf-8")
    with pytest.raises(rl.RuleError, match="unknown measure"):
        rl.load_rules(p)
    p.write_text("schema: c2o.compliance.rules/1\nid: x\nrules:\n  - {id: a, measure: casualty_expectation, "
                 "comparator: '<', limit: 1.0e-4, status: C}\n", encoding="utf-8")
    rs = rl.load_rules(p)
    assert rs.rules[0].status == "C"
    with pytest.raises(rl.RuleError):
        rl.load_rules("nasa")


def test_french_catalogue_complete():
    i18n_dir = PKG / "src" / "c2o_compliance" / "i18n"
    en = yaml.safe_load((i18n_dir / "en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((i18n_dir / "fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k, v in en.items():
        assert set(_fields(v)) == set(_fields(fr[k])), k


def _fields(text):
    import string
    return [f for _, f, _, _ in string.Formatter().parse(str(text)) if f]
