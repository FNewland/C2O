"""The completed ISED rule file (findings CP-01 to CP-03) and the legal notice (CP-04, owner
ruling 2 of 15 December 2026)."""
import json

import pytest
import yaml

from compliance_testutil import EXAMPLES, PKG
from c2o_compliance import cli
from c2o_compliance import rules as rl
from c2o_compliance.cases import run_report
from c2o_compliance.text import NOTICE_CLOSE, NOTICE_KEY, NOTICE_OPEN, legal_notice

TBC = "to be confirmed against the decision text"


def test_every_ised_row_has_source_and_confidence():
    ised = rl.load_rules("ised")
    by_id = {r.id: r for r in ised.rules}
    assert {"ISED-D1", "ISED-D4-D5", "ISED-D7", "ISED-D8", "ISED-D14", "ISED-D15", "ISED-D18",
            "ISED-D19"} <= set(by_id)
    for r in ised.rules:
        assert r.source and r.confidence in rl.CONFIDENCE, r.id
        if r.confidence != "confirmed":
            # the research is the only source: status C and the marker, in both languages
            assert r.status == "C", r.id
            assert TBC in r.note and "confirmer par rapport au texte de la décision" in r.note_fr, r.id
    # rows the tool build read on the page keep their status
    for rid in ("ISED-D10", "ISED-D11", "ISED-D6-L", "ISED-D6-S", "ISED-D9"):
        assert (by_id[rid].status, by_id[rid].confidence) == ("V", "confirmed")
    assert by_id["ISED-D10"].limit == pytest.approx(5 * 365.25 * 86400)
    assert by_id["ISED-D1"].limit == pytest.approx(30e3)


def test_propulsion_rule_above_600_km_and_capability_rule():
    by_id = {r.id: r for r in rl.load_rules("ised").rules}
    d15, d14 = by_id["ISED-D15"], by_id["ISED-D14"]
    assert d15.measure == "has_propulsion" and d15.applies_if["limit"] == pytest.approx(600e3)
    assert d14.measure == "collision_avoidance_capability" and d14.applies_if is None

    def ev(apogee_km, **kw):
        e = {"apogee": rl.Evidence("apogee", {"value": apogee_km * 1e3})}
        e.update({k: rl.Evidence(k, {"value": v}) for k, v in kw.items()})
        return e
    assert rl.evaluate(d15, ev(513, has_propulsion=False))["verdict"] == rl.NA
    assert rl.evaluate(d15, ev(650, has_propulsion=False))["verdict"] == rl.FAIL
    assert rl.evaluate(d15, ev(650, has_propulsion=True))["verdict"] == rl.PASS
    assert rl.evaluate(d15, ev(650))["verdict"] == rl.OPEN
    # a drag device gives the capability of D14 and no propulsion for D15
    assert rl.evaluate(d14, ev(650, collision_avoidance_capability=True))["verdict"] == rl.PASS
    assert rl.evaluate(d14, ev(400))["verdict"] == rl.OPEN


def test_information_rows_are_listed_and_never_judged(tmp_path):
    by_id = {r.id: r for r in rl.load_rules("ised").rules}
    row = rl.evaluate(by_id["ISED-D19"], {})
    assert row["verdict"] == rl.INFO and row["limit"] == "-"
    bad = {"schema": rl.SCHEMA, "id": "u", "rules": [
        {"id": "X", "kind": "information", "measure": "apogee", "requirement": "x"}]}
    p = tmp_path / "r.yaml"
    p.write_text(yaml.safe_dump(bad), encoding="utf-8")
    with pytest.raises(rl.RuleError, match="information row"):
        rl.load_rules(p)
    bad["rules"] = [{"id": "X", "measure": "apogee", "comparator": ">", "limit": "1 km",
                     "confidence": "certain"}]
    p.write_text(yaml.safe_dump(bad), encoding="utf-8")
    with pytest.raises(rl.RuleError, match="confidence"):
        rl.load_rules(p)


def test_eosat1_verdicts_before_and_after(repo):
    """The six rows of the earlier file keep their verdicts; the new rows add no failure."""
    res = run_report(EXAMPLES / "eosat1_report.yaml")
    rows = {r["rule"]: r for r in res.data["rules"]}
    before = {"ISED-D10": "pass", "ISED-D11": "pass", "ISED-D6-L": "pass", "ISED-D6-S": "pass",
              "ISED-D9": "pass", "ISED-D15": "n/a"}
    assert {k: rows[k]["verdict"] for k in before} == before
    new = {k: v["verdict"] for k, v in rows.items() if k.startswith("ISED-") and k not in before}
    assert new == {"ISED-D1": "open", "ISED-D3": "info", "ISED-D4-D5": "open", "ISED-D7": "open",
                   "ISED-D8": "open", "ISED-D13": "info", "ISED-D14": "pass", "ISED-D16": "info",
                   "ISED-D18": "info", "ISED-D19": "info", "ISED-D20": "info"}
    assert res.passed and res.data["summary"]["FAIL"] == 0
    assert rows["ISED-D15"]["confidence"] == "extracted" and rows["ISED-D10"]["source"]
    notes = [str(n) for n in res.notes]
    assert any(n.startswith("ISED-D6-S: Open question") for n in notes)      # CP-03
    assert any(n.startswith("ISED-D15:") and TBC in n for n in notes)


def test_notice_strings_live_only_in_the_catalogue():
    assert legal_notice("en").startswith("Notice. This material is provided for education.")
    assert legal_notice("en").endswith("confirm with the authority concerned.")
    assert legal_notice("fr").startswith("Avis. Ce document est fourni à des fins de formation.")
    src = "\n".join(p.read_text(encoding="utf-8") for p in (PKG / "src" / "c2o_compliance").glob("*.py"))
    assert "not legal advice" not in src and "avis juridique" not in src
    for lang in ("en", "fr"):
        text = (PKG / "src" / "c2o_compliance" / "i18n" / f"{lang}.yaml").read_text(encoding="utf-8")
        assert text.count(NOTICE_KEY + ":") == 1 and "# <!-- legal-notice:v1 -->" in text


@pytest.mark.parametrize("case", ["eosat1_report.yaml", "eosat1_lifetime.yaml"])
@pytest.mark.parametrize("lang", ["en", "fr"])
def test_notice_printed_in_reports(repo, capsys, case, lang):
    cli.main(["run", "--input", str(EXAMPLES / case), "--lang", lang])
    out = capsys.readouterr().out
    i, j = out.index(NOTICE_OPEN), out.index(NOTICE_CLOSE)
    assert out[i + len(NOTICE_OPEN):j].strip() == legal_notice(lang)
    assert out.startswith("# ")
    cli.main(["run", "--input", str(EXAMPLES / case), "--format", "json"])
    doc = json.loads(capsys.readouterr().out)
    assert doc["notice"] == {"en": legal_notice("en"), "fr": legal_notice("fr")}


def test_rules_command_prints_source_confidence_and_notice(capsys):
    assert cli.main(["rules", "ised", "--lang", "fr"]) == 0
    out = capsys.readouterr().out
    assert "confiance: extracted" in out and "[TO CONFIRM]" in out
    assert "Propulsion active" in out and legal_notice("fr") in out
