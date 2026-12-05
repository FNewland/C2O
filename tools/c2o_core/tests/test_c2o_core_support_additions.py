"""i18n, data, casefile, bench and result additions of 2026-12-04."""
import hashlib
import warnings
from pathlib import Path

import pytest
import yaml

from c2o_core import bench, casefile, data, i18n, numbers, result


# --- i18n -------------------------------------------------------------------------
def test_c2o_core_i18n_placeholder_named_key(tmp_path):
    for lang, text in (("en", "missing key {key} in {lang}"), ("fr", "clé {key} absente ({lang})")):
        (tmp_path / f"{lang}.yaml").write_text(f"t.k: \"{text}\"\nt.plain: \"hello {{who}}\"\n",
                                               encoding="utf-8")
    i18n.register(tmp_path)
    assert i18n.t("t.k", "en", key="mass", lang="FR") == "missing key mass in FR"
    assert i18n.t("t.k", "fr", key="masse", lang="fr") == "clé masse absente (fr)"
    # calls written before the change keep working: lang= as a keyword selects the language
    assert i18n.t("result.pass", lang="fr") == "conforme"
    assert i18n.t("t.plain", lang="en", who="Franz") == "hello Franz"


# --- data -------------------------------------------------------------------------
def _manifest(tmp_path, section="tables", sha=None):
    f = tmp_path / "mat.yaml"
    f.write_text("schema: c2o.test.mat/1\nE: 70.0e+9\n", encoding="utf-8")
    good = hashlib.sha256(f.read_bytes()).hexdigest()
    (tmp_path / "MANIFEST.yaml").write_text(yaml.safe_dump({
        "schema": "c2o.data_manifest/1",
        section: {"materials": {"file": "mat.yaml", "sha256": sha or good}}}), encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize("section", ["tables", "files"])
def test_c2o_core_tool_manifest(tmp_path, section):
    d = _manifest(tmp_path, section)
    assert data.verify_manifest(d) == {"materials": True}
    assert data.verify_manifest(d, "mat.yaml") == {"materials": True}     # by file name
    m = data.Manifest(d)
    assert m.load_yaml("materials", schema="c2o.test.mat/1")["E"] == 70e9
    assert m.unlisted() == []
    (d / "stray.csv").write_text("1,2\n", encoding="utf-8")
    assert m.unlisted() == ["stray.csv"]
    with pytest.raises(KeyError):
        data.verify_manifest(d, "nothing")


def test_c2o_core_tool_manifest_list_form(tmp_path):
    f = tmp_path / "p" / "a.yaml"
    f.parent.mkdir()
    f.write_text("x: 1\n", encoding="utf-8")
    sha = hashlib.sha256(f.read_bytes()).hexdigest()
    (tmp_path / "MANIFEST.yaml").write_text(yaml.safe_dump({
        "schema": "c2o.data_manifest/1", "files": [{"file": "p/a.yaml", "sha256": sha}]}),
        encoding="utf-8")
    assert data.verify_manifest(tmp_path) == {"p/a.yaml": True}
    assert data.Manifest(tmp_path).load_yaml("p/a.yaml") == {"x": 1}


def test_c2o_core_tool_manifest_mismatch(tmp_path):
    d = _manifest(tmp_path, sha="0" * 64)
    assert data.verify_manifest(d, "materials") == {"materials": False}
    with pytest.raises(data.ChecksumError):
        data.Manifest(d).load_yaml("materials")


def test_c2o_core_tool_manifests_in_tree_verify():
    # the tools finished on 2026-12-04 (others may be mid-build and are not checked here)
    tools = Path(__file__).resolve().parents[2]
    found = 0
    for name in ("c2o_core", "testlevels", "se_trace", "struct", "thermnet", "powerbal",
                 "adcsbud", "ait_kit"):
        mf = next(iter(tools.glob(f"{name}/src/*/data/MANIFEST.yaml")), None)
        if mf is None:
            continue
        res = data.verify_manifest(mf.parent)
        assert all(res.values()), (mf, res)
        found += 1
    assert found >= 1


# --- casefile ---------------------------------------------------------------------
CASE = """schema: c2o.test.case/1
mass: {eosat1: aocs.mass_properties.mass_kg}
items: ["1.5 kg", {eosat1: subsystems/prop.yaml:propellant_mass_kg}, "250 g_mass"]
article: {temp: "-15 degC", width: 0.1, inertia: {eosat1: aocs.mass_properties.inertia_kgm2}}
cd: 2.2
"""


def test_c2o_core_read_case_and_quantities(tmp_path, cfg):
    p = tmp_path / "c.yaml"
    p.write_text(CASE, encoding="utf-8")
    case = casefile.read_case(p, "c2o.test.case/1", eosat1=cfg)
    old = casefile.load_case(p, "c2o.test.case/1", eosat1=cfg)
    assert case.values == old                                  # load_case unchanged
    assert case.is_ref("mass") and case.refs["mass"].raw == 12.0
    assert case.refs["items[1]"].source.file == "subsystems/prop.yaml"
    assert "items[1]" in case.provenance
    assert case.q("mass", "mass") == 12.0
    assert case.q("items", "mass") == pytest.approx(1.5 + 0.378 + 0.25)  # list summed (iodine load)
    assert case.q("article.temp", "temperature") == pytest.approx(258.15)
    assert case.q("cd", "dimensionless") == 2.2
    assert case.q("missing", "mass", default=None) is None
    with pytest.raises(casefile.CaseError, match="give a unit"):
        case.q("article.width", "length")
    with pytest.raises(casefile.CaseError, match="pick an element"):
        case.q("article.inertia", "inertia")
    with pytest.raises(casefile.CaseError):
        case.q("items", "mass", sum_lists=False)
    rd = case.reader("article")
    assert rd("temp", "temperature") == pytest.approx(258.15) and rd.unknown({"temp"}) == ["inertia", "width"]
    assert casefile.has_ref(case.raw) and not casefile.has_ref({"a": "1 kg"})


# --- bench ------------------------------------------------------------------------
def _case(**kw):
    d = {"schema": bench.SCHEMA, "id": "x", "title": "sum of masses", "expected": 2.0,
         "tolerance": {"abs": 1e-9}, "citation": "closed form", "output_unit": "kg",
         "inputs": {"m": ["1.5 kg", "500 g_mass"]}, "input_dims": {"m": "mass"}}
    d.update(kw)
    return bench.Benchmark.from_dict(d)


def test_c2o_core_bench_list_inputs_and_kind_column():
    c = _case(kind="closed form")
    r = c.run(lambda m: sum(m))
    assert r.passed and r.value == pytest.approx(2.0)
    md = bench.report([r])
    assert md.splitlines()[0].startswith("| Case | Kind | Expected")
    assert "| sum of masses | closed form | 2 kg |" in md
    assert bench.report([r], "md", kind_header="Type").splitlines()[0].startswith("| Case | Type |")
    assert yaml.safe_load(bench.report([r], "yaml"))[0]["kind"] == "closed form"
    plain = _case().run(lambda m: sum(m))
    assert bench.report([plain]).splitlines()[0] == (
        "| Case | Expected | Computed | Tolerance | Result | Source (status, checked) |")
    assert "kind" not in yaml.safe_load(bench.report([plain], "yaml"))[0]


def test_c2o_core_bench_warns_on_yaml_string_number():
    doc = yaml.safe_load("inputs: {E: 20.0e9, F: 2.0e+10, G: '4e-12 kg/m3'}")
    assert isinstance(doc["inputs"]["E"], str) and isinstance(doc["inputs"]["F"], float)
    assert bench.yaml_number_strings(doc) == ["inputs.E"]
    with pytest.warns(bench.YamlNumberWarning, match="inputs.E"):
        _case(inputs=doc["inputs"], input_dims={})
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        _case()                                                   # no warning


# --- result -----------------------------------------------------------------------
def test_c2o_core_result_model_and_markdown():
    res = result.CaseResult("random", "Random vibration", data={"grms": 6.8},
                            tool="c2o_test", version="0.0.1", method_status="validated")
    res.check("grms below limit", True, "6.8 < 14.1")
    res.check("x", False, "MoS -0.1", key="margin.fail", kw={"margin": -10.0, "required": 0.0})
    res.table("levels", ["f (Hz)", "ASD (g2/Hz)"], [[20, 0.026], [2000, 0.0263], ["mass", "[TO CONFIRM]"]])
    res.note("plain note")
    res.note(("bench.title", {}))
    row = res.number("g_rms", 6.8, "g", {"a": 1}, check="closed form")
    assert isinstance(row, numbers.NumberRow) and row.tool == "c2o_test"
    assert not res.passed and res.exit_code == 1
    md = result.render_md(res, "en")
    assert md.startswith("# Random vibration") and "*Method status: validated*" in md
    assert "| f (Hz) | ASD (g2/Hz) |" in md and "| 2000 | 0.0263 |" in md
    assert "- **pass** grms below limit (6.8 < 14.1)" in md
    assert "- **FAIL** margin -10.0 % (required 0.0 %): FAIL (MoS -0.1)" in md
    assert "[TO CONFIRM] come from" in md and "- Validation cases" in md and "grms: 6.8" in md
    fr = result.render_md(res, "fr")
    assert "## Vérifications" in fr and "**NON CONFORME**" in fr and "- Cas de validation" in fr
    d = yaml.safe_load(res.dump("yaml"))
    assert d["passed"] is False and d["checks"][0]["name"] == "grms below limit"
    assert d["notes"] == ["plain note", "Validation cases"]
    import numpy as np
    res.data["arr"] = np.array([1.0, 2.0])
    assert '"arr": [' in res.dump("json")


def test_c2o_core_result_fr_catalogue_complete():
    st = i18n.status()
    assert not [k for k in st["fr"]["missing"] if k.startswith(("result.", "bench.kind"))]
