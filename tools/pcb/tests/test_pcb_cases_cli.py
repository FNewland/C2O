"""Case files, CLI, EOSAT-1 references, i18n, licence boundary, VALIDATION.md, SpaceCDF Phase A."""
import json
import re
import sys
from pathlib import Path

import pytest
import yaml

from pcb_testutil import EXAMPLES, PKG, REPO
from c2o_pcb import cli
from c2o_pcb.cases import CaseError, run_case

EXPECT_FAIL = {"obc_stackup.yaml", "obc_powertree.yaml", "pdm_monitor_alternatives.yaml"}


@pytest.mark.parametrize("path", sorted(EXAMPLES.glob("*.yaml")), ids=lambda p: p.name)
def test_every_example_runs(path):
    r = run_case(path)
    assert r.passed == (path.name not in EXPECT_FAIL)
    assert r.rows, "every case writes NUMBERS rows"


def test_cli_exit_codes_and_outputs(tmp_path, capsys):
    assert cli.main(["powertree", "--input", str(EXAMPLES / "pdm_powertree.yaml"), "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["passed"] and d["methods"]["power_tree"] == "benchmarked"
    assert cli.main(["powertree", "--input", str(EXAMPLES / "obc_powertree.yaml")]) == 1   # S6 option A: 3.46 > 3 W
    assert cli.main(["board", "--input", str(EXAMPLES / "pdm_board.yaml"), "--out", str(tmp_path)]) == 0
    assert (tmp_path / "PDM-A.net").is_file() and (tmp_path / "PDM-A_bom.csv").is_file()
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "c2o_pcb" in text and "parts on board PDM-A" in text
    assert cli.main(["derate", "--input", str(EXAMPLES / "pdm_monitor_alternatives.yaml")]) == 1


def test_quick_commands(capsys):
    assert cli.main(["width", "--current", "3.07", "--copper", "2 oz", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["governing"] == "brooks_adam"
    assert cli.main(["impedance", "--kind", "microstrip", "--w", "20 mil", "--h", "10 mil", "--er", "4.0",
                     "--t", "1.4 mil", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["z_ohm"] == pytest.approx(48.88, abs=0.01)
    assert cli.main(["via", "--hole", "0.3 mm", "--length", "1.6 mm", "--current", "0.694", "--drop", "5 mV"]) == 0
    assert "vias_needed: 1" in capsys.readouterr().out
    assert cli.main(["tools"]) == 0


def test_french_output(capsys):
    assert cli.main(["derate", "--input", str(EXAMPLES / "pdm_derating.yaml"), "--lang", "fr"]) == 0
    out = capsys.readouterr().out
    assert "Vérifications" in out and "conforme" in out and "taux de contrainte" in out


def test_i18n_catalogues_complete():
    i18n = PKG / "src" / "c2o_pcb" / "i18n"
    en = yaml.safe_load((i18n / "en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((i18n / "fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k in en:
        assert set(re.findall(r"{(\w+)", en[k])) == set(re.findall(r"{(\w+)", fr[k])), k
    # every key the code uses exists
    src = "".join(p.read_text(encoding="utf-8") for p in (PKG / "src" / "c2o_pcb").glob("*.py"))
    used = set(re.findall(r'_t\("([a-z_.0-9]+)"', src)) | {k[4:] for k in re.findall(r'"(pcb\.[a-z_.0-9]+)"', src)}
    used = {u for u in used if not u.endswith(".")}
    missing = sorted(u for u in used if "pcb." + u not in en)
    assert not missing, missing


def test_case_errors(tmp_path):
    p = tmp_path / "t.yaml"
    p.write_text("schema: c2o.pcb.thermal/1\ng_s: 0.05\nboard: {length: 90 mm, width: 90 mm}\n", encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.pcb.powertree/1\ncolour: blue\n", encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.pcb.nothing/1\n", encoding="utf-8")
    with pytest.raises(CaseError, match="unknown schema"):
        run_case(p)


def test_eosat1_references_carry_provenance(repo):
    r = run_case(EXAMPLES / "pdm_powertree.yaml", repo / "sim" / "configs" / "eosat1")
    prov = r.data["provenance"]
    assert "simulation.yaml:eps.bus_protection.ov_v" in prov["source.max"]
    assert r.data["corners"]["max"]["v_source"] == 34.0


def test_licence_boundary():
    """No module imports sim/ code (smo_*), KiCad's GPL Python modules or KiBot."""
    for f in (PKG / "src" / "c2o_pcb").glob("*.py"):
        text = f.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+(smo_\w+|pcbnew|kibot|kicad_skip)", text, re.M), f.name


def test_validation_md_is_current():
    """VALIDATION.md sections 1-4 are the output of `c2o-pcb validate --report md`."""
    text, ok = cli.validation_report("md")
    assert ok
    have = (PKG / "VALIDATION.md").read_text(encoding="utf-8")
    cut = lambda s: s.split("## 5.")[0]  # noqa: E731  (section 5 lists the programs found here)
    assert cut(text) == cut(have)


def test_spacecdf_phase_a_limiting_case(repo):
    """TOOL_MAP section 0: with ideal elements the power tree's input power equals the SpaceCDF
    Phase A sunlight demand (platform + payload at 100 % duty)."""
    src = repo / "design" / "packages" / "spacecdf-common" / "src"
    if not src.is_dir():
        pytest.skip("SpaceCDF not present")
    sys.path.insert(0, str(src))
    try:
        from spacecdf_common.physics.power import compute_power_budget
    except ImportError as e:  # pragma: no cover
        pytest.skip(f"spacecdf_common not importable: {e}")
    from c2o_pcb.powertree import Element, Tree
    sc = compute_power_budget(eclipse_fraction=0.36, sunlight_fraction=0.64, orbit_period_s=5700.0,
                              platform_power_w=28.8, payload_power_w=5.5, payload_duty_cycle=1.0)
    t = Tree("VBUS", {"min": 24.0, "nom": 28.8, "max": 34.0},
             [Element("platform", "load", "VBUS", power=28.8), Element("payload", "load", "VBUS", power=5.5)])
    assert t.solve(28.8).p_in == pytest.approx(sc.total_power_sunlight_w, rel=1e-12)
