"""Case files, CLI, i18n, data manifest, licence boundary, SpaceCDF Phase A limiting case."""
import json
import re

import pytest
import yaml

from fe_bridge_testutil import BENCH, EXAMPLES, PKG, S1
from c2o_fe_bridge import cli, datafiles, programs
from c2o_fe_bridge.cases import CaseError, run_case


def test_plate_and_beam_examples(fe, tmp_path, capsys):
    assert cli.main(["plate", "--input", str(EXAMPLES / "eosat1_wing_panel_s8r.yaml"), "--format", "json",
                     "--out", str(tmp_path), "--plot"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["passed"] and round(d["result"]["meshes"][-1]["f_Hz"][0], 2) == 47.45        # F10.9
    assert (tmp_path / "NUMBERS.md").is_file() and list(tmp_path.glob("*.png"))
    assert cli.main(["run", "--input", str(EXAMPLES / "eosat1_cantilever.yaml"), "--lang", "fr"]) == 0
    out = capsys.readouterr().out
    assert "Vérifications" in out and "Poutre en porte-à-faux" in out


def test_frame_cli_quick(fe, tmp_path, capsys):
    rc = cli.main(["frame", "--input", str(EXAMPLES / "eosat1_frame_fe.yaml"), "--nx", "5", "--quick",
                   "--out", str(tmp_path), "--format", "yaml", "--lang", "fr"])
    text = capsys.readouterr().out
    assert rc == 0, text
    d = yaml.safe_load(text)
    assert d["result"]["modal_A"]["f_Hz"][0] == pytest.approx(123.8607, rel=1e-6)
    assert (tmp_path / "frame6u_result.json").is_file()
    assert list((tmp_path / "work").glob("*.inp"))                         # solver decks kept


def _case(tmp_path, text):
    p = tmp_path / "c.yaml"
    p.write_text(text, encoding="utf-8")
    return p


def test_case_errors(tmp_path):
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(_case(tmp_path, "schema: c2o.fe_bridge.plate/1\na: 1 m\ncolour: blue\n"))
    with pytest.raises(CaseError, match="not an fe_bridge case"):
        run_case(_case(tmp_path, "schema: c2o.struct.plate/1\n"))
    from c2o_fe_bridge.cases import FRAME_KEYS, _load, build_frame
    raw = (EXAMPLES / "eosat1_frame_fe.yaml").read_text(encoding="utf-8")
    p = _case(tmp_path, raw.replace('web_thickness: "1.0 mm"', "web_thickness: 1.0"))
    (tmp_path / "fe_s1_extensions.yaml").write_text((EXAMPLES / "fe_s1_extensions.yaml").read_text(encoding="utf-8"),
                                                    encoding="utf-8")
    case, _ = _load(p, "c2o.fe_bridge.frame6u/1", FRAME_KEYS)
    with pytest.raises(CaseError, match="give a unit"):
        build_frame(case)
    p = _case(tmp_path, raw.replace("  route: geo\n", '  route: geo\n  windows: "10 mm"\n'))
    case, _ = _load(p, "c2o.fe_bridge.frame6u/1", FRAME_KEYS)
    with pytest.raises(CaseError, match="needs route: cadquery"):
        build_frame(case)


def test_missing_programs_exit_2(monkeypatch, capsys):
    monkeypatch.setenv("C2O_CCX", "/nonexistent/ccx")
    assert not programs.have_fe()
    assert cli.main(["plate", "--input", str(EXAMPLES / "eosat1_wing_panel_s8r.yaml")]) == 2
    assert "CalculiX" in capsys.readouterr().err


def test_programs_status_validate(fe, capsys):
    assert cli.main(["programs"]) == 0
    assert "ccx" in capsys.readouterr().out
    assert cli.main(["status", "--lang", "fr"]) == 0
    assert "validée" in capsys.readouterr().out
    assert cli.main(["validate", "--report", "json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert {r["id"] for r in rows} == {yaml.safe_load(p.read_text(encoding="utf-8"))["id"] for p in BENCH.glob("*.yaml")}
    assert all(r["passed"] for r in rows)


def test_validation_md_up_to_date():
    text = (PKG / "VALIDATION.md").read_text(encoding="utf-8")
    for p in BENCH.glob("*.yaml"):
        bid = yaml.safe_load(p.read_text(encoding="utf-8"))["title"]
        assert bid.replace("|", "\\|") in text, bid
    assert "| FAIL |" not in text and "**NO**" not in text


def test_reference_data_matches_the_book():
    """Every printed value in data/s1_ch10_reference.yaml is still in S1 NUMBERS_ch10.md."""
    src = S1 / "analysis" / "NUMBERS_ch10.md"
    if not src.is_file():
        pytest.skip("S1 not present")
    text = src.read_text(encoding="utf-8")
    from c2o_fe_bridge.report import reference_rows
    for r in reference_rows():
        assert r["printed"] in text, (r["id"], r["printed"])


def test_data_manifest():
    assert all(datafiles.verify_all().values())


def test_french_catalogue_complete():
    i18n_dir = PKG / "src" / "c2o_fe_bridge" / "i18n"
    en = yaml.safe_load((i18n_dir / "en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((i18n_dir / "fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k, v in en.items():
        assert set(re.findall(r"{(\w+)}", v)) == set(re.findall(r"{(\w+)}", fr[k])), k


def test_licence_boundary():
    """No module imports sim/ code or the Gmsh Python module (GPL): Gmsh and ccx are external programs."""
    for path in (PKG / "src" / "c2o_fe_bridge").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+(smo_|gmsh\b)", text, re.M), path
        assert "subprocess.Popen" not in text and "shell=True" not in text, path


def test_spacecdf_phase_a_limiting_case(repo, fe, tmp_path):
    """SpaceCDF's Phase A structure model: its CubeSat first-frequency estimate (90 Hz) is a floor the
    FE model clears, and the FE unit-g reactions scaled to its falcon_9 factors are m n g0."""
    from c2o_core.units import g0
    from c2o_fe_bridge import bench_cases
    from c2o_fe_bridge.frame import unitg_mass_cg
    src = (repo / "design/packages/spacecdf-common/src/spacecdf_common/physics/structures.py").read_text(encoding="utf-8")
    f_cubesat = float(re.search(r"first_natural_freq_hz = ([\d.]+)\s+# CubeSat", src).group(1))
    ax, lat = (float(x) for x in re.search(r'"falcon_9":\s*\(([\d.]+),\s*([\d.]+)\)', src).groups())
    assert f_cubesat == 90.0 and (ax, lat) == (6.0, 2.0)
    o = bench_cases._frame(5)
    assert o["f"][0] > f_cubesat
    from c2o_fe_bridge.cases import run_frame
    r = run_frame(EXAMPLES / "eosat1_frame_fe.yaml", nx=5, n_modes=6, quick=True, workdir=tmp_path)
    m = unitg_mass_cg(r.data["unitg"]["reactions"])["mass_kg"]
    assert ax * m[2] * g0 == pytest.approx(12.40 * ax * g0, rel=1e-5)
