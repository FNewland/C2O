"""Case files, CLI, EOSAT-1 references, licence boundary, SpaceCDF Phase A consistency."""
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

from testlevels_testutil import EXAMPLES, PKG
from c2o_testlevels import cli
from c2o_testlevels.cases import CaseError, run_case


def test_random_example(capsys):
    assert cli.main(["random", "--input", str(EXAMPLES / "eosat1_random_protoflight.yaml"),
                     "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["passed"] and round(d["result"]["protoflight"]["grms"], 2) == 8.19
    assert round(d["result"]["mpe"]["grms"], 2) == 5.57


def test_sine_shock_examples():
    r = run_case(EXAMPLES / "eosat1_sine_protoflight.yaml")
    lat = r.data["protoflight"]["lateral"]
    assert round(lat["crossover_hz"], 2) == 6.06 and round(lat["modes"][1]["notch_db"], 1) == -6.9
    assert r.data["quasi_static"]["protoflight"]["lateral"] == pytest.approx(21.25)   # V1 R.qs_lateral_test_g
    assert r.passed
    s = run_case(EXAMPLES / "eosat1_shock.yaml")
    assert [round(g) for _, g in s.data["random_equivalent"]["points"]] == [24, 53, 85, 60]


def test_thermal_examples_and_exit_codes(tmp_path):
    r = run_case(EXAMPLES / "eosat1_tvac_protoflight.yaml")
    cyc = r.data["cycle"]
    assert round(cyc["span_K"], 1) == 65.6 and round(cyc["cycle_h"], 2) == 12.19
    assert round(cyc["campaign_h"], 1) == 104.7
    assert not r.passed       # the battery cold plateau is 5 K below its 0 C charge limit (V1 H3.3)
    assert cli.main(["thermal", "--input", str(EXAMPLES / "eosat1_tvac_protoflight.yaml"),
                     "--out", str(tmp_path)]) == 1
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "TVAC cycle duration" in text and "c2o_testlevels" in text
    m = run_case(EXAMPLES / "eosat1_tvac_margin_chains.yaml")
    assert m.passed
    u = m.data["units"]["obc"]["gevs"]
    assert u["protoflight_capped_c"] == pytest.approx([-25.0, 48.0])


def test_eosat1_reference_resolved(repo):
    m = run_case(EXAMPLES / "eosat1_tvac_margin_chains.yaml", repo / "sim" / "configs" / "eosat1")
    h = m.data["units"]["battery heater (from tcs.yaml)"]["gevs"]["ranges_c"]
    assert h["aft"][0] == pytest.approx(4.5)       # tcs.yaml battery heater ON 5 C - 0.5 K sensor


def test_bare_temperature_refused(tmp_path):
    p = tmp_path / "t.yaml"
    p.write_text("schema: c2o.testlevels.thermal/1\nunits:\n  - name: x\n    predicted: [5, 22]\n",
                 encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)


def test_unknown_key_refused(tmp_path):
    p = tmp_path / "r.yaml"
    p.write_text("schema: c2o.testlevels.random/1\nmpe: {breakpoints: [[20, 0.01], [2000, 0.01]]}\n"
                 "colour: blue\n", encoding="utf-8")
    with pytest.raises(Exception, match="unknown keys"):
        run_case(p)


def test_quick_commands(capsys):
    assert cli.main(["grms", "--bp", "20:0.04,2000:0.04", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["grms"] == pytest.approx(79.2 ** 0.5)
    assert cli.main(["miles", "--fn", "100", "--q", "10", "--asd", "0.04"]) == 0
    assert cli.main(["crossover", "--accel-g", "1.25", "--stroke", "12.5 mm"]) == 0
    assert "4.98" in capsys.readouterr().out
    assert cli.main(["validate"]) == 0
    assert cli.main(["standards"]) == 0


def test_french_output(capsys):
    cli.main(["random", "--input", str(EXAMPLES / "eosat1_random_protoflight.yaml"), "--lang", "fr"])
    assert "Vérifications" in capsys.readouterr().out


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_testlevels").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path


def _load_book_module(path: Path, name: str):
    sys.dont_write_bytecode = True                 # do not write __pycache__ into the book folder
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(path.parent))
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(path.parent))
        sys.dont_write_bytecode = False


def test_matches_book_prototypes(repo, spx):
    """The V1 and S1 prototype functions and the tool give the same numbers."""
    from c2o_testlevels import random_level, workmanship
    from c2o_testlevels.psd import PSD
    v1 = _load_book_module(repo / "books/V1-assembly-integration-test/analysis/ch03_test_levels.py", "_v1ch03")
    assert v1.grms(v1.SPX_MPE) == pytest.approx(spx.grms(), rel=1e-12)
    assert v1.grms(v1.GEVS_WM) == pytest.approx(workmanship().grms(), rel=1e-12)
    assert v1.grms_fn(v1.envelope) == pytest.approx(random_level(spx).grms, rel=1e-6)
    s1 = _load_book_module(repo / "books/S1-spacecraft-structures/analysis/ch09_psd.py", "_s1ch09")
    assert s1.grms_breakpoints(s1.SPX_F, s1.SPX_P) == pytest.approx(spx.grms(), rel=1e-12)
    assert s1.grms_breakpoints(s1.WM_F, s1.WM_P) == pytest.approx(
        PSD.from_points(list(zip(s1.WM_F, s1.WM_P))).grms(), rel=1e-12)


def test_spacecdf_phase_a_limiting_case(repo):
    """SpaceCDF's Phase A AIT defaults (no launch vehicle) equal the tool's GEVS values."""
    from c2o_testlevels.thermal import cycles
    from c2o_testlevels.standards import load_standard
    from c2o_testlevels.vibration import generalized
    src = (repo / "design/packages/spacecdf-server/src/spacecdf_server/services/ait.py").read_text(encoding="utf-8")
    grms = float(re.search(r'"random":\s*\{[^}]*"grms":\s*([\d.]+)', src).group(1))
    margin = float(re.search(r'"tvac":\s*\{[^}]*"margin_c":\s*([\d.]+)', src).group(1))
    ncyc = int(re.search(r'"tvac":\s*\{[^}]*"cycles":\s*(\d+)', src).group(1))
    assert round(generalized("qualification").grms(), 1) == grms
    assert load_standard("gevs").rule("thermal", "margins_beyond_aft_K", "protoflight").value == margin
    assert cycles("gevs", "system")[0] == ncyc
