"""Case files, CLI, i18n, licence boundary, the VALIDATION.md generator."""
import ast
import json
from pathlib import Path

import pytest
import yaml

from fsw_sil_testutil import EXAMPLES, PKG
from c2o_fsw_sil import cli
from c2o_fsw_sil.cases import CaseError, run_case


def test_budget_example(capsys, tmp_path):
    assert cli.main(["budget", "--input", str(EXAMPLES / "budget_eps_hk.yaml"), "--format", "json",
                     "--out", str(tmp_path)]) == 0
    d = json.loads(capsys.readouterr().out)["result"]
    assert d["sid1_eosat1_octets"] == 105 and d["sid11_eosat1_octets"] == 29
    assert d["total_eosat1_bps"] == pytest.approx(840 + 29 * 8 / 30)                   # closed form
    assert d["pusc_extra_bps"] == pytest.approx(4 * 8 / 1 + 4 * 8 / 30)               # 4 octets per packet
    assert "c2o_fsw_sil" in (tmp_path / "NUMBERS.md").read_text()


def test_compat_example_and_findings(capsys):
    r = run_case(EXAMPLES / "compat_eosat1_pus.yaml")
    assert r.passed, [c for c in r.checks if not c.passed]
    assert r.data["overhead"] == {"eosat1": {"tm": 17, "tc": 11}, "pus-c": {"tm": 21, "tc": 13}}
    assert cli.main(["findings", "--class", "defect", "--lang", "fr"]) == 0
    out = capsys.readouterr().out
    assert "anomalie" in out and "PUS-08" in out and "PUS-01" not in out


def test_ownership_example():
    r = run_case(EXAMPLES / "obsw_eps.yaml")
    assert r.passed and r.data["sids"] == [1] and r.data["reported_params"] == 52
    assert r.data["settable"] == ["0x0139"] and r.data["monitors"] == 4


def test_encode_decode_card(capsys):
    assert cli.main(["encode", "--tc", "CONNECTION_TEST", "--seq", "1", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["hex"] == "18 01 C0 01 00 04 20 11 01 7A 41"
    assert cli.main(["encode", "--tc", "SET_PARAM", "--arg", "param_id=0x0139", "--arg", "value=4.5"]) == 0
    assert "octets: 17" in capsys.readouterr().out
    assert cli.main(["decode", "--hex", "18 01 C0 01 00 04 20 11 01 7A 41"]) == 0
    assert cli.main(["decode", "--hex", "18 01 C0 01 00 04 20 11 01 7A 40"]) == 1          # CRC
    capsys.readouterr()
    assert cli.main(["card", "--card", "commissioning/eps_checkout.md", "--steps", "1,7"]) == 0
    out = capsys.readouterr().out
    assert "HK_REQUEST" in out and "EPS_POWER_OFF" in out and "back to its entry value" in out


def test_validate_and_document():
    assert cli.main(["validate"]) == 0
    doc = cli.validation_document()
    for head in ("## 1. Benchmark", "## 2. Independent", "## 3. EOSAT-1", "## 4. SIL runs", "## 5. PUS"):
        assert head in doc
    stored = (PKG / "VALIDATION.md").read_text(encoding="utf-8")
    assert stored.split("## 1.")[1].split("## 2.")[0] == doc.split("## 1.")[1].split("## 2.")[0], \
        "regenerate: c2o-fsw_sil validate --document > tools/fsw_sil/VALIDATION.md"


def test_unknown_keys_and_schema_refused(tmp_path):
    p = tmp_path / "b.yaml"
    p.write_text("schema: c2o.fsw_sil.budget/1\nsids: [1]\ncolour: blue\n")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.fsw_sil.nothing/1\n")
    with pytest.raises(CaseError, match="unknown schema"):
        run_case(p)
    p.write_text("schema: c2o.fsw_sil.sil_test/1\nmode: proxy\nsteps: []\n")
    with pytest.raises(ValueError, match="needs an obsw"):
        from c2o_fsw_sil import database, siltest
        siltest.load_case(p, database.load())


def test_sil_cases_load(db):
    from c2o_fsw_sil import siltest
    for f in ("sil_com001_eps_checkout.yaml", "sil_we15_3_compare.yaml", "sil_pus_probes.yaml"):
        case = siltest.load_case(EXAMPLES / f, db)
        assert case.steps and all(s.name for s in case.steps)
    c = siltest.load_case(EXAMPLES / "sil_com001_eps_checkout.yaml", db)
    card = [s for s in c.steps if s.origin.startswith("COM-001")]
    assert [s.tc for s in card] == ["HK_REQUEST", "GET_PARAM", "GET_PARAM", "EPS_POWER_ON", "EPS_POWER_OFF"]
    assert sum(len(s.verify) for s in card) == 9 and any(s.operator for s in card)


def test_i18n_complete_and_used():
    en = yaml.safe_load((PKG / "src/c2o_fsw_sil/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_fsw_sil/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr) and all(fr[k].strip() for k in fr)
    from c2o_fsw_sil.compat import FINDINGS
    assert all(f"fsw_sil.finding.{f.id}.item" in fr for f in FINDINGS)


def test_licence_boundary_no_sim_imports():
    for py in (PKG / "src").rglob("*.py"):
        tree = ast.parse(py.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            assert not any(n.startswith(("smo_", "smo-")) for n in names), f"{py.name} imports {names}"


def test_spec_exists():
    spec = PKG.parent / "specs" / "T23_fsw_sil.md"
    text = spec.read_text(encoding="utf-8")
    for h in ("Purpose", "Inputs", "Method", "External tools", "Validation", "P1", "P2", "P3", "Effort"):
        assert h in text
    assert Path(PKG / "sim_patch" / "README.md").is_file()
