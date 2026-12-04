"""Case files, the EOSAT-1 examples, the report, CLI, French output, licence boundary, book prototypes."""
import json
import re

import pytest
import yaml

from compliance_testutil import EXAMPLES, PKG, load_book_module
from c2o_compliance import cli
from c2o_compliance.cases import CaseError, run_case


@pytest.mark.parametrize("name", ["eosat1_lifetime.yaml", "eosat1_casualty.yaml",
                                  "eosat1_casualty_ti_tank.yaml", "eosat1_collision.yaml"])
def test_eosat1_examples_reproduce_l2(name, repo):
    res = run_case(EXAMPLES / name, repo / "sim" / "configs" / "eosat1")
    assert res.passed, [c for c in res.checks if not c.passed]
    assert any(c.key == "compliance.check.reproduce" for c in res.checks)


def test_eosat1_nrlmsis_against_prop_yaml(repo, spacecdf_ok):
    """L2 N-3: NRLMSIS 2.1 global mean gives 5.45 / 29.23 / 6.58 yr, not prop.yaml's 4.7 / 33 / 7.2."""
    res = run_case(EXAMPLES / "eosat1_lifetime_nrlmsis.yaml")
    assert res.passed
    lt_ = res.data["lifetime_yr"]
    for got, quoted in ((lt_["natural"]["F140"], 4.7), (lt_["natural"]["F70"], 33.0), (lt_["disposal"]["F70"], 7.2)):
        assert abs(got / quoted - 1) > 0.08        # the configuration's figures are not reproduced


def test_eosat1_report(repo, spacecdf_ok, capsys):
    """The full evidence table (runs the solar-cycle ensemble once; about a minute)."""
    assert cli.main(["report", "--input", str(EXAMPLES / "eosat1_report.yaml"), "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    rows = {r["rule"]: r for r in d["result"]["rules"]}
    assert rows["ISED-D10"]["verdict"] == "pass" and rows["ISED-D10"]["value"] == pytest.approx(4.17 * 3.15576e7, rel=2e-3)
    assert rows["ESA-5.4.2.3a1"]["verdict"] == "pass"
    assert rows["ESA-5.4.2.3a1"]["value"] == pytest.approx(1.63 * 3.15576e7, rel=4e-3)       # L2 Chapter 5 p50
    assert rows["ESA-5.3.2.2"]["verdict"] == "open"                                       # passivation not declared
    assert rows["ISED-D15"]["verdict"] == "n/a"                                            # apogee 513 km
    assert rows["ESA-5.3.3.3h"]["verdict"] == "n/a"                                        # natural p50 4.83 yr < 5
    assert rows["ESA-5.5"]["value"] == pytest.approx(2.66e-5, rel=2e-3)
    assert d["result"]["summary"]["FAIL"] == 0
    sc = d["result"]["spacecdf_assess_disposal"]
    assert {c["id"] for c in sc["checks"]} >= {"ISED-DM-01", "ISED-DM-03"}


def _report_variant(tmp_path, **changes):
    doc = yaml.safe_load((EXAMPLES / "eosat1_report.yaml").read_text(encoding="utf-8"))
    for k in ("lifetime", "casualty", "collision"):
        doc[k]["case"] = str(EXAMPLES / doc[k]["case"])
    doc.pop("reproduce", None)
    doc.update(changes)
    p = tmp_path / "r.yaml"
    p.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    return p


def test_report_without_disposal_fails(tmp_path, repo, spacecdf_ok):
    """Natural decay as the post-mission orbit: ISED/FCC fail on 14.15 yr, ESA's p50 4.83 yr passes."""
    p = _report_variant(tmp_path, lifetime={"case": str(EXAMPLES / "eosat1_lifetime_solar_cycle.yaml"),
                                            "orbit": "natural"})
    res = run_case(p)
    rows = {r["rule"]: r for r in res.data["rules"]}
    assert rows["ISED-D10"]["verdict"] == "FAIL" and rows["FCC-25.283e"]["verdict"] == "FAIL"
    assert rows["ESA-5.4.2.3a1"]["verdict"] == "pass"
    assert rows["IADC-5.3.2-LT"]["verdict"] == "pass"
    assert cli.main(["report", "--input", str(p)]) == 1


def test_imported_evidence_beside(tmp_path, repo, spacecdf_ok, capsys):
    ev = tmp_path / "das.yaml"
    ev.write_text("schema: c2o.compliance.evidence/1\ntool: TESTTOOL\nversion: '0'\ndate: '2026-12-04'\n"
                  "note: test values, not a real run\nresults:\n"
                  "  - {measure: lifetime_post_mission, statistic: p50, value: 6.0 yr}\n"
                  "  - {measure: casualty_expectation, value: 1.0e-5}\n", encoding="utf-8")
    p = _report_variant(tmp_path, evidence=[str(ev)])
    res = run_case(p)
    rows = {r["rule"]: r for r in res.data["rules"]}
    beside = rows["ESA-5.4.2.3a1"]["imported"][0]
    assert beside["tool"] == "TESTTOOL" and beside["verdict"] == "FAIL"
    assert rows["ESA-5.5"]["imported"][0]["verdict"] == "pass"
    assert any(isinstance(n, tuple) and n[0] == "compliance.note.disagree" for n in res.notes)
    cli.main(["report", "--input", str(p), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "TESTTOOL 0: 6 yr (NON CONFORME)" in out and "Tableau des preuves" in out


def test_template_evidence_loads():
    from c2o_compliance.rules import load_evidence
    imp = load_evidence(PKG / "examples" / "evidence_template.yaml")
    assert imp.tool == "DRAMA" and imp.values == {}


def test_french_output(capsys):
    cli.main(["casualty", "--input", str(EXAMPLES / "eosat1_casualty_ti_tank.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Vérifications" in out and "Fragments survivants" in out and "| oui |" in out
    assert "Statut de la méthode" in out and "validée" in out


def test_out_writes_numbers(tmp_path):
    assert cli.main(["lifetime", "--input", str(EXAMPLES / "eosat1_lifetime.yaml"), "--out", str(tmp_path),
                     "--plot"]) == 0
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "Lifetime natural, mean" in text and "c2o_compliance" in text and "quadrature" in text
    assert (tmp_path / "lifetime_result.md").is_file() and (tmp_path / "compliance_lifetime.png").is_file()


def test_reproduce_miss_fails(tmp_path):
    p = tmp_path / "c.yaml"
    p.write_text("schema: c2o.compliance.casualty/1\nfragments:\n  - {name: a, mass: '1 kg', area: '0.01 m^2'}\n"
                 "reproduce:\n  - {path: casualty_area_m2, value: 1.0, abs: 0.001}\n", encoding="utf-8")
    res = run_case(p)
    assert not res.passed and res.exit_code == 1
    assert cli.main(["run", "--input", str(p)]) == 1


def test_bad_inputs_refused(tmp_path):
    p = tmp_path / "l.yaml"
    p.write_text("schema: c2o.compliance.lifetime/1\nballistic_coefficient: 77.9\norbits: [{name: a, altitude: '513 km'}]\n",
                 encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.compliance.lifetime/1\nballistic_coefficient: '77.9 kg/m^2'\ncolour: blue\n"
                 "orbits: [{name: a, altitude: '513 km'}]\n", encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.compliance.lifetime/1\nballistic_coefficient: '77.9 kg/m^2'\n"
                 "orbits: [{name: a, apogee: '400 km', perigee: '500 km'}]\n", encoding="utf-8")
    with pytest.raises(CaseError, match="perigee above apogee"):
        run_case(p)
    p.write_text("schema: c2o.compliance.thermal/1\n", encoding="utf-8")
    with pytest.raises(CaseError, match="not a compliance case"):
        run_case(p)


def test_mass_cd_area_route(tmp_path):
    p = tmp_path / "l.yaml"
    p.write_text("schema: c2o.compliance.lifetime/1\nmass: '12.0 kg'\ndrag_coefficient: 2.2\ndrag_area: '0.07 m^2'\n"
                 "orbits: [{name: a, altitude: '513 km'}]\n", encoding="utf-8")
    res = run_case(p)
    assert res.data["ballistic_coefficient_kg_m2"] == pytest.approx(77.92, abs=0.005)


def test_quick_commands(capsys):
    assert cli.main(["dv", "--altitude", "513 km", "--perigee", "390 km", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["dv_m_s"] == pytest.approx(34.3204, abs=1e-4)
    assert cli.main(["decay", "--altitude", "513 km", "--b", "77.9 kg/m^2", "--scale", "0.35"]) == 0
    assert "14.14" in capsys.readouterr().out
    assert cli.main(["rules"]) == 0 and cli.main(["rules", "ised"]) == 0
    assert "SMSE-009-26" in capsys.readouterr().out
    assert cli.main(["rules", "esa", "--lang", "fr"]) == 0
    assert "s'applique si" in capsys.readouterr().out
    assert cli.main(["methods"]) == 0


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_compliance").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path


def test_no_network_imports():
    for path in (PKG / "src" / "c2o_compliance").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+(urllib|requests|http|socket)\b", text, re.M), path


def test_matches_book_prototypes(repo, spacecdf_ok):
    """books/L2 00_baseline_check.py and ch05's density model B give the tool's numbers."""
    import numpy as np
    from c2o_compliance import atmosphere as atm
    from c2o_compliance import lifetime as lt
    ana = repo / "books" / "L2-space-sustainability" / "analysis"
    base = load_book_module(ana / "00_baseline_check.py", "_l2base_cmp")
    h = np.linspace(0, 1000e3, 2001)
    np.testing.assert_allclose(atm.cira72(h, 0.35), base.rho(h, 0.35), rtol=1e-14)
    assert lt.lifetime_circular(513e3, 77.9, lt.density_fn("cira72", scale=1.0)) == \
        pytest.approx(base.lifetime_circular(513e3, 77.9, 1.0), rel=1e-9)
    assert lt.lifetime_eccentric(513e3, 390e3, 77.9, lt.density_fn("cira72", scale=0.35)) == \
        pytest.approx(base.lifetime_eccentric(513e3, 390e3, 77.9, 0.35), rel=1e-9)
    c5 = load_book_module(ana / "ch05_lifetime_compliance.py", "_l2ch05_cmp")
    hh = np.linspace(100e3, 800e3, 141)
    for f in (70.0, 135.0, 200.0):
        np.testing.assert_allclose(atm.nrlmsis_table(hh, f), c5.rho_B(hh, f), rtol=1e-12)
        assert atm.k_activity(f) == pytest.approx(c5.k_A(f), rel=1e-14)
