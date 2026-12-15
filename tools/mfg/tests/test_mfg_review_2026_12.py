"""Changes of the 15 December 2026 review: iodine unit in the parts list (MF-02), the harness
reconciliation (MF-04), the export field name (MF-03) and the legal notice (owner ruling 2)."""
import json
import subprocess
import sys

import pytest
import yaml

from mfg_testutil import EXAMPLES, PKG
from c2o_mfg import cli
from c2o_mfg.bom import SchemaError, load_bom, parse_part
from c2o_mfg.cases import NOTICE_CLOSE, NOTICE_KEY, NOTICE_OPEN, legal_notice, run_bom

BOM = EXAMPLES / "eosat1_bom_pfm.yaml"


def test_propulsion_item_is_the_iodine_unit(repo):
    bom = load_bom(BOM)
    part = bom.parts["EO1-1710-001"]
    assert "iodine" in part.name and "monopropellant" not in part.name
    cfg = repo / "sim" / "configs" / "eosat1" / "subsystems" / "prop.yaml"
    prop = yaml.safe_load(cfg.read_text(encoding="utf-8"))
    assert "iodine" in prop["propellant"]
    # 1.2 kg wet (product sheet, prop.yaml header) less the configured iodine load
    assert part.mass_kg == pytest.approx(1.2 - prop["propellant_mass_kg"], abs=0.005)
    tree, memo, _ = bom.mass_tree()
    assert tree == pytest.approx(prop["sc_dry_mass_kg"], abs=1e-9)        # dry total unchanged
    assert memo["EO1-1990"] == pytest.approx(0.77 + (1.15 - 0.82), abs=1e-9)
    text = (EXAMPLES / "eosat1_parts.yaml").read_text(encoding="utf-8")
    assert "LMP-103S" not in text and "0.400 kg" not in text


def test_harness_reference_finding_and_agreement_with_the_harness_tool():
    res = run_bom(BOM)
    assert res.passed
    f = [x for x in res.data["findings"] if x["code"] == "harness-reference"]
    assert len(f) == 1 and f[0]["level"] == "warning"
    assert "195.2 g" in f[0]["text"] and "158.0 g" in f[0]["text"] and "+37.2 g" in f[0]["text"]
    # the figure typed in the wire list is the harness tool's own result
    harness = PKG.parent / "harness"
    out = subprocess.run([sys.executable, "-m", "c2o_harness.cli", "mass", "--format", "json", "--input",
                          str(harness / "examples" / "eosat1" / "eosat1_harness.yaml")],
                         capture_output=True, text=True,
                         env={"PYTHONPATH": f"{harness / 'src'}:{PKG.parent / 'c2o_core' / 'src'}",
                              "PATH": "/usr/bin:/bin"})
    if not out.stdout.strip().startswith("{"):
        pytest.skip("c2o_harness not runnable here")
    doc = json.loads(out.stdout)
    total = doc["result"]["mass"]["total_kg"] if "mass" in doc.get("result", {}) else None
    if total is None:
        pytest.skip("harness result layout changed")
    ref = yaml.safe_load((EXAMPLES / "eosat1_harness.yaml").read_text(encoding="utf-8"))["design_reference"]
    assert float(ref["mass"].split()[0]) == pytest.approx(total, abs=5e-5)


def test_export_class_and_the_older_eccn_key():
    base = {"pn": "X-1", "name": "x", "kind": "buy"}
    assert parse_part({**base, "export_class": "ECL 1-9.A.4"}, "t").export_class == "ECL 1-9.A.4"
    old = parse_part({**base, "eccn": "9A515"}, "t")
    assert old.export_class == "9A515" and old.eccn == "9A515"
    with pytest.raises(SchemaError, match="disagree"):
        parse_part({**base, "eccn": "a", "export_class": "b"}, "t")


def test_notice_strings_live_only_in_the_catalogue():
    assert legal_notice("en").startswith("Notice. This material is provided for education.")
    assert legal_notice("fr").startswith("Avis. Ce document est fourni à des fins de formation.")
    src = "\n".join(p.read_text(encoding="utf-8") for p in (PKG / "src" / "c2o_mfg").glob("*.py"))
    assert "not legal advice" not in src and "avis juridique" not in src
    for lang in ("en", "fr"):
        text = (PKG / "src" / "c2o_mfg" / "i18n" / f"{lang}.yaml").read_text(encoding="utf-8")
        assert text.count(NOTICE_KEY + ":") == 1 and "# <!-- legal-notice:v1 -->" in text


@pytest.mark.parametrize("lang", ["en", "fr"])
def test_notice_printed(capsys, lang):
    cli.main(["run", "--input", str(BOM), "--lang", lang])
    out = capsys.readouterr().out
    i, j = out.index(NOTICE_OPEN), out.index(NOTICE_CLOSE)
    assert out[i + len(NOTICE_OPEN):j].strip() == legal_notice(lang)
    cli.main(["run", "--input", str(BOM), "--format", "json"])
    assert json.loads(capsys.readouterr().out)["notice"]["fr"] == legal_notice("fr")
