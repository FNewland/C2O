"""Case files, CLI, EOSAT-1 references and extensions, i18n, data checksums, licence boundary."""
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

from struct_testutil import BENCH, EXAMPLES, PKG, repo  # noqa: F401
from c2o_struct import cli, validation
from c2o_struct.cases import CaseError, run_case

EXPECTED_EXIT = {"eosat1_beam_frame.yaml": 1,          # unbraced rail buckles (S1 WE 5.3, N5.12)
                 "eosat1_joint_imager_m3.yaml": 1}     # slip MoS -0.57, fixed by dowel pins (N7.12, N7.19)


@pytest.mark.parametrize("name", sorted(p.name for p in EXAMPLES.glob("eosat1_*.yaml")))
def test_every_example_runs_with_expected_exit(name, capsys):
    code = cli.main(["run", "--input", str(EXAMPLES / name), "--format", "json"])
    d = json.loads(capsys.readouterr().out)
    assert code == EXPECTED_EXIT.get(name, 0)
    assert d["method_status"] in (validation.VALIDATED, validation.TO_CONFIRM, validation.ESTIMATE)


def test_extension_values_are_tagged(repo):
    from c2o_core import eosat1
    cfg = eosat1.load(repo / "sim/configs/eosat1", extensions=[EXAMPLES / "s1_extensions.yaml"])
    v = cfg.resolve("s1.e02.qs_lateral_load_factor")
    assert v.v == 17.0 and v.tag == "[EXTENSION]"
    assert cfg.resolve("s1.e06.wing_substrate_thickness").v == pytest.approx(1.6e-3)


def test_out_dir_numbers_and_plot(tmp_path):
    assert cli.main(["random", "--input", str(EXAMPLES / "eosat1_random_imager.yaml"), "--out", str(tmp_path),
                     "--plot"]) == 0
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "Miles response" in text and "c2o_struct" in text
    assert (tmp_path / "random_result.md").is_file()
    assert list(tmp_path.glob("*.png"))


def test_french_output(capsys):
    cli.main(["joint", "--input", str(EXAMPLES / "eosat1_joint_imager_m3.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Vérifications" in out and "MS au glissement" in out and "ÉCHEC" in out
    assert "Statut de la méthode" in out and "[VALEUR TYPIQUE" in out


def test_french_catalogue_complete():
    import yaml
    en = yaml.safe_load((PKG / "src/c2o_struct/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_struct/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k, v in en.items():   # same placeholders in both languages
        assert set(re.findall(r"{(\w+)}", v)) == set(re.findall(r"{(\w+)}", fr[k])), k


def test_unknown_keys_and_units_refused(tmp_path):
    p = tmp_path / "a.yaml"
    p.write_text("schema: c2o.struct.random/1\nspectra: [{breakpoints: [[20, 0.04], [2000, 0.04]]}]\ncolour: blue\n",
                 encoding="utf-8")
    with pytest.raises(Exception, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.struct.plate/1\npanels:\n  - {name: x, a: 0.2, b: '0.3 m', areal_density: '5 kg/m2',"
                 " material: FR-4, thickness: '1 mm'}\n", encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.struct.plate/1\npanels:\n  - {name: x, a: '0.2 m', b: '0.3 m', areal_density: '5 kg/m2',"
                 " material: FR-4, thickness: '1 mm', colour: red}\n", encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.struct.loads/1\nmass: '12 kg'\nload_cases: [{name: a, axial_g: 10}]\n"
                 "elements: [{name: e, material: Al6061-T6, area: '1 mm2', directions: [axial]}]\n", encoding="utf-8")
    assert run_case(p).passed is False        # 117.7 kN on 1 mm2: negative margins, exit 1
    p.write_text("schema: c2o.struct.sine/2\n", encoding="utf-8")
    with pytest.raises(Exception, match="expected 'c2o.struct.sine/1'"):
        run_case(p)
    p.write_text("schema: c2o.testlevels.sine/1\n", encoding="utf-8")
    with pytest.raises(CaseError, match="not a c2o.struct case"):
        run_case(p)


def test_quick_commands_and_validate(capsys):
    assert cli.main(["miles", "--fn", "100", "--q", "10", "--asd", "0.04"]) == 0
    assert "7.92" in capsys.readouterr().out
    assert cli.main(["factors", "--standard", "ecss", "--kld", "typical"]) == 0
    assert "1.98" in capsys.readouterr().out
    assert cli.main(["materials"]) == 0 and cli.main(["status"]) == 0
    assert cli.main(["data", "verify"]) == 0
    capsys.readouterr()
    assert cli.main(["validate"]) == 0
    assert capsys.readouterr().out.count("| pass |") == len(list(BENCH.glob("*.yaml")))


def test_method_status():
    t = validation.table()
    assert t["loads"] == t["beam"] == t["joint"] == t["modal"] == t["random"] == validation.VALIDATED
    assert t["plate"] == validation.TO_CONFIRM         # Leissa value still to re-read (status C)
    assert t["sine"] == validation.ESTIMATE            # closed form and consistency only


def test_every_method_has_a_benchmark():
    import yaml
    fams = {validation.family(yaml.safe_load(p.read_text(encoding="utf-8"))["method"]) for p in BENCH.glob("*.yaml")}
    assert set(validation.FAMILIES) <= fams


def test_data_manifest_checksums():
    from c2o_struct.datafiles import ChecksumError, verify_all
    assert all(verify_all().values())
    assert ChecksumError


def test_validation_md_is_current():
    """VALIDATION.md is exactly the output of `c2o-struct validate --report md --full`."""
    from c2o_struct.report import document
    assert (PKG / "VALIDATION.md").read_text(encoding="utf-8") == document(BENCH)


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_struct").glob("*.py"):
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


def test_matches_book_prototypes(repo):
    """The S1 prototype functions (books/S1 analysis/ch05_common.py) and the tool agree."""
    from c2o_struct import randvib
    from c2o_struct.sections import box_from_rails, equal_angle
    from c2o_struct.materials import material
    c = _load_book_module(repo / "books/S1-spacecraft-structures/analysis/ch05_common.py", "_s1ch05c")
    a_book, a_tool = c.angle_props(8.5e-3, 2.0e-3), equal_angle(8.5e-3, 2.0e-3)
    for k in ("A", "Iu", "Imin", "Imax", "J"):
        assert a_tool[k] == pytest.approx(a_book[k], rel=1e-12)
    m = material("Al7075-T7351")
    for ax, w in (("x", 0.100), ("y", 0.226)):
        bb = c.box_props(ax)
        bt = box_from_rails(a_tool, w / 2, m.E, m.shear_modulus, 1e-3, 0.40)
        assert (bt["EI"], bt["GA"]) == pytest.approx((bb["EI"], bb["GA"]), rel=1e-12)
    env = randvib.Envelope([randvib.PSD.from_points(list(zip(c.SPX_F, c.SPX_P)), factor=2),
                            randvib.PSD.from_points(list(zip(c.WM_F, c.WM_P)))])
    assert float(env.value_at(300.0)) == pytest.approx(float(c.envelope([300.0])[0]), rel=1e-12)
    assert randvib.miles(env, 300, 10) == pytest.approx(c.miles(300, 10, float(c.envelope([300.0])[0])), rel=1e-12)
    # S1's ch05_common.py reads prop.yaml live: 12.0 + 0.378 kg iodine since 2026-12-04 (S1 prints 12.40)
    assert c.M_WET == pytest.approx(12.378) and c.J_Y == pytest.approx(1.65)
    assert not list((repo / "books/S1-spacecraft-structures/analysis").glob("__pycache__/_s1ch05c*"))
