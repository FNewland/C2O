"""Ground-leg inhibits (finding LI-05, owner ruling 3) and the legal notice (ruling 2)."""
import json

import pytest
import yaml

from launch_if_testutil import EXAMPLES, PKG
from c2o_launch_if import cli
from c2o_launch_if._core import i18n
from c2o_launch_if.caseio import CaseError
from c2o_launch_if.cases import (NOTICE_CLOSE, NOTICE_KEY, NOTICE_OPEN, legal_notice, run_case,
                                 run_inhibits)

CHAIN = """schema: c2o.launch_if.inhibits/1
rules_from: [{rules}]
events:
  SWA: {{leg: positive{wire}}}
  SWB: {{leg: positive}}
  SWC: {{leg: {legc}}}
paths:
  rf:
    hazard: inadvertent RF emission
    top: {{and: [SWA, SWB, SWC, PA_SW]}}
    not_credited: [PA_SW]
    required: {{rule: rf_inhibits_min}}
"""


def _case(tmp_path, **kw):
    kw.setdefault("wire", "")
    p = tmp_path / "inh.yaml"
    p.write_text(CHAIN.format(**kw), encoding="utf-8")
    return p


def _user_rules(tmp_path):
    """A user dispenser file with the count rule and the two ground-leg rules."""
    p = tmp_path / "icd.yaml"
    p.write_text("schema: c2o.launch_if.dispenser/1\nid: my-icd\nrules:\n"
                 "  rf_inhibits_min: {value: 3, clause: 'ICD 4.1', status: V}\n"
                 "  ground_leg_inhibits_min: {value: 1, clause: 'ICD 4.2', status: V}\n"
                 "  battery_to_first_inhibit_wire_max_mm: {value: 152.4, clause: 'ICD 4.3', status: V}\n",
                 encoding="utf-8")
    return str(p)


def test_ground_leg_inhibit_expressed_and_checked(tmp_path):
    rules = _user_rules(tmp_path)
    ok = run_inhibits(_case(tmp_path, rules=rules, legc="negative"))
    d = ok.data["paths"]["rf"]
    assert d["ground_leg_inhibits"] == 1 and d["inhibit_count"] == 3
    assert d["event_attributes"]["SWC"] == {"leg": "negative"}
    assert ok.passed and len(ok.checks) == 2
    assert ok.findings and "wire length" in ok.findings[0]      # rule present, no run stated
    bad = run_inhibits(_case(tmp_path, rules=rules, legc="positive"))
    assert bad.data["paths"]["rf"]["ground_leg_inhibits"] == 0
    assert not bad.passed and [c.passed for c in bad.checks] == [True, False]


def test_wire_run_to_first_inhibit(tmp_path):
    rules = _user_rules(tmp_path)
    short = run_inhibits(_case(tmp_path, rules=rules, legc="negative", wire=", wire_length: 100 mm"))
    assert short.passed and short.data["paths"]["rf"]["first_inhibit_wire_mm"]["length_mm"] == pytest.approx(100.0)
    long_ = run_inhibits(_case(tmp_path, rules=rules, legc="negative", wire=", wire_length: 0.3 m"))
    assert [c.passed for c in long_.checks] == [True, True, False]


def test_no_rule_means_reported_not_judged(tmp_path):
    """CDS Rev. 14.1 asks for no ground-leg inhibit: the count is reported, nothing is judged."""
    res = run_inhibits(_case(tmp_path, rules="cds-14.1", legc="positive"))
    assert res.passed and len(res.checks) == 1
    assert res.data["paths"]["rf"]["ground_leg_inhibits"] == 0


def test_bad_event_attributes(tmp_path):
    p = tmp_path / "inh.yaml"
    p.write_text(CHAIN.format(rules="cds-14.1", legc="sideways", wire=""), encoding="utf-8")
    with pytest.raises(CaseError, match="leg"):
        run_inhibits(p)
    doc = yaml.safe_load(CHAIN.format(rules="cds-14.1", legc="negative", wire=""))
    doc["paths"]["rf"]["events"] = {"NOPE": {"leg": "negative"}}
    p.write_text(yaml.safe_dump(doc), encoding="utf-8")
    with pytest.raises(CaseError, match="not a basic event"):
        run_inhibits(p)


def test_eosat1_chain_has_one_ground_leg_switch(repo):
    """V2 X2: SW-A and SW-B in the positive line, SW-C in the return. Verdicts unchanged."""
    res = run_case(EXAMPLES / "eosat1_inhibits.yaml", repo / "sim" / "configs" / "eosat1")
    paths = res.data["paths"]
    assert paths["rf_corrected"]["ground_leg_inhibits"] == 1
    assert paths["rf_as_written"]["ground_leg_inhibits"] == 0       # the LIGHT route bypasses all three
    assert paths["prop_activation"]["ground_leg_inhibits"] == 1
    assert {n: d["inhibit_count"] for n, d in paths.items()} == {
        "rf_as_written": 1, "rf_corrected": 3, "deploy_corrected": 3, "prop_activation": 6,
        "prop_with_seats": 2, "prop_single_command": 5}
    by_name = {c.name: c.passed for c in res.checks}
    assert sum(by_name.values()) == 3 and len(by_name) == 4        # rf_as_written fails, as before
    assert paths["deploy_corrected"]["required"] == 3               # CDS 2.3.8 now judged (LI-04)


def test_notice_strings_live_only_in_the_catalogue():
    en, fr = legal_notice("en"), legal_notice("fr")
    assert en.startswith("Notice. This material is provided for education.")
    assert en.endswith("confirm with the authority concerned.")
    assert fr.startswith("Avis. Ce document est fourni à des fins de formation.")
    assert fr.endswith("vérifiez auprès de l'autorité compétente.")
    src = "\n".join(p.read_text(encoding="utf-8") for p in (PKG / "src" / "c2o_launch_if").glob("*.py"))
    assert "not legal advice" not in src and "avis juridique" not in src
    for lang in ("en", "fr"):
        text = (PKG / "src" / "c2o_launch_if" / "i18n" / f"{lang}.yaml").read_text(encoding="utf-8")
        assert text.count(NOTICE_KEY + ":") == 1
        assert "# <!-- legal-notice:v1 -->" in text and "# <!-- /legal-notice:v1 -->" in text
    assert "launch_if.legal_notice" not in i18n.status()["fr"]["missing"]


@pytest.mark.parametrize("case", ["eosat1_inhibits.yaml", "eosat1_procurement.yaml", "eosat1_fit_cds_6u.yaml"])
@pytest.mark.parametrize("lang", ["en", "fr"])
def test_notice_printed_in_outputs(repo, capsys, case, lang):
    cli.main(["run", "--input", str(EXAMPLES / case), "--lang", lang])
    out = capsys.readouterr().out
    i, j = out.index(NOTICE_OPEN), out.index(NOTICE_CLOSE)
    assert out[i + len(NOTICE_OPEN):j].strip() == legal_notice(lang)
    cli.main(["run", "--input", str(EXAMPLES / case), "--format", "json"])
    doc = json.loads(capsys.readouterr().out)
    assert doc["notice"] == {"en": legal_notice("en"), "fr": legal_notice("fr")}


def test_notice_on_the_dispenser_list(capsys):
    cli.main(["dispensers"])
    assert legal_notice("en") in capsys.readouterr().out
