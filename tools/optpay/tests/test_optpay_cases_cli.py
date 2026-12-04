"""Case files, CLI, schema strictness, benchmarks, method labels, i18n, licence boundary."""
import json
import re

import pytest
import yaml

from optpay_testutil import BENCH, EXAMPLES, PKG
from c2o_optpay import cli, methods
from c2o_optpay.cases import CaseError, run_case

EXIT = {"geometry": 0, "radiometry": 1, "mtf": 0, "datavol": 0, "budget": 0}


@pytest.mark.parametrize("kind", sorted(EXIT))
def test_examples_exit_status(kind, tmp_path, capsys):
    assert cli.main([kind, "--input", str(EXAMPLES / f"eosat1_{kind}.yaml"), "--format", "json",
                     "--out", str(tmp_path)]) == EXIT[kind]
    d = json.loads(capsys.readouterr().out)
    assert d["kind"] == kind and d["tool"] == "c2o_optpay"
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "c2o_optpay" in text and "| Label |" in text


def test_budget_merges_all_four():
    r = run_case(EXAMPLES / "eosat1_budget.yaml")
    assert set(r.data) == {"geometry", "radiometry", "mtf", "datavol"}
    assert r.passed and r.findings          # the 240 km ruling finding is reported
    assert r.data["geometry"]["swath_ruling"]["focal_for_ruling_mm"] == pytest.approx(96.3, abs=0.05)


def test_estimated_rows_for_engineering_estimates():
    r = run_case(EXAMPLES / "eosat1_datavol.yaml")
    rows = {x.label: x for x in r.number_rows()}
    assert rows["Data stored per day"].kind == "estimated"            # rests on an input compression ratio
    assert "engineering estimate" in rows["Data stored per day"].basis
    assert rows["Raw frame size"].kind == "calculated"
    m = run_case(EXAMPLES / "eosat1_mtf.yaml")
    kinds = {x.label: x.kind for x in m.number_rows()}
    assert kinds["System MTF at Nyquist along track, band 865"] == "estimated"   # aberration allocation A-01
    assert kinds["Diffraction MTF at Nyquist, band 865"] == "calculated"


def test_french_output(capsys):
    cli.main(["geometry", "--input", str(EXAMPLES / "eosat1_geometry.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Vérifications" in out and "Fauchée, Terre plate" in out and "conforme" in out
    cli.main(["radiometry", "--input", str(EXAMPLES / "eosat1_radiometry.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "RSB 300 m" in out and "ÉCHEC" in out


def test_catalogues_complete():
    en = yaml.safe_load((PKG / "src/c2o_optpay/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_optpay/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    used = set()
    for p in (PKG / "src/c2o_optpay").glob("*.py"):
        used |= set(re.findall(r'"(optpay\.[a-z_]+\.[A-Za-z_.0-9]+|optpay\.[a-z_]+)"', p.read_text(encoding="utf-8")))
    missing = {k for k in used if k not in en and not k.endswith(".")}
    assert not missing, missing
    for m in methods.METHODS:
        assert f"optpay.method.{m}" in en
    for s in methods.LABELS:
        assert f"optpay.status.{s}" in en


def test_unknown_keys_and_bare_numbers_refused(tmp_path):
    p = tmp_path / "g.yaml"
    p.write_text(f"schema: c2o.optpay.geometry/1\ninstrument: {EXAMPLES / 'eosat1_instrument.yaml'}\ncolour: blue\n",
                 encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    inst = {"schema": "c2o.optpay.instrument/1", "orbit": {"altitude": 513},
            "optics": {"focal_length": "84.5 mm"}, "detector": {"pixels_across": 8192, "pitch": "5.5 um", "bits": 12}}
    p.write_text(yaml.safe_dump({"schema": "c2o.optpay.geometry/1", "instrument": inst}), encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    inst["orbit"]["altitude"] = "513 km"
    inst["optics"]["lens"] = "x"
    p.write_text(yaml.safe_dump({"schema": "c2o.optpay.geometry/1", "instrument": inst}), encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    del inst["optics"]["lens"]
    p.write_text(yaml.safe_dump({"schema": "c2o.optpay.geometry/1", "instrument": inst,
                                 "checks": {"swath_min": "200 km", "gsd_max": "30 m"}}), encoding="utf-8")
    r = run_case(p)                        # inline instrument, no EOSAT-1 reference needed
    assert [c.passed for c in r.checks] == [True, False]


def test_quick_commands(capsys):
    assert cli.main(["gsd", "--alt", "500 km", "--pitch", "5.5 um", "--focal", "580 mm", "--pixels", "4096",
                     "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert round(d["swath_flat_km"], 1) == 19.4
    assert cli.main(["mtf-diff", "--wavelength", "865 nm", "--f-number", "2.8", "--pitch", "5.5 um"]) == 0
    assert "0.7219" in capsys.readouterr().out
    assert cli.main(["methods"]) == 0
    assert "validated" in capsys.readouterr().out


def test_validate_and_validation_md(capsys):
    assert cli.main(["validate", "--report", "md"]) == 0
    out = capsys.readouterr().out
    assert "FAIL" not in out.split("## 2.")[0]
    stored = (PKG / "VALIDATION.md").read_text(encoding="utf-8")
    # VALIDATION.md is the output of this command (only the run date line may differ)
    strip = lambda t: re.sub(r"on \d{4}-\d{2}-\d{2} with Python [^.]*\d\.", "", t)   # noqa: E731
    assert strip(stored).split("## 1.")[1] == strip(out).split("## 1.")[1]


def test_every_benchmark_is_registered_and_passes():
    ids = {yaml.safe_load(p.read_text(encoding="utf-8"))["id"] for p in BENCH.glob("*.yaml")}
    mapped = {i for v in methods.METHODS.values() for i in v}
    assert ids == mapped
    res = methods.results()
    assert all(r.passed for r in res.values()), [r.case.id for r in res.values() if not r.passed]
    for r in res.values():
        assert r.case.status in ("V", "closed form", "consistency")
        if r.case.status == "V":
            assert r.case.url.startswith("https://") and r.case.date_checked


def test_method_status_policy():
    st = {m: methods.status(m) for m in methods.METHODS}
    assert st["geometry.nadir"] == st["geometry.spherical"] == st["mtf.diffraction"] == "validated"
    assert st["radiometry.snr"] == st["radiometry.photons"] == "validated"
    assert st["mtf.system"] == "engineering estimate"            # only consistency cases + allocation
    assert st["datavol.compressed"] == "engineering estimate"


def test_no_gpl_imports_and_no_network():
    for path in (PKG / "src" / "c2o_optpay").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path
        assert not re.search(r"^\s*(from|import)\s+(urllib|requests|http|socket)", text, re.M), path


def test_data_manifest_checksums():
    from c2o_core import data
    man = PKG / "src" / "c2o_optpay" / "data" / "MANIFEST.yaml"
    tables = yaml.safe_load(man.read_text(encoding="utf-8"))["tables"] or {}
    for name, e in tables.items():
        assert data.sha256_file(man.parent / e["file"]) == e["sha256"], name


def test_plot(tmp_path):
    assert cli.main(["mtf", "--input", str(EXAMPLES / "eosat1_mtf.yaml"), "--out", str(tmp_path), "--plot"]) == 0
    assert list(tmp_path.glob("optpay_mtf*.png"))
