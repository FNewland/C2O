"""As-built against as-designed: ABCL content, discrepancy coverage, mass by two routes."""
import pytest

from c2o_mfg.asbuilt import load_asbuilt
from c2o_mfg.cases import run_asbuilt
from mfg_testutil import EXAMPLES, copy_examples, edit_yaml

AB = "eosat1_asbuilt_pfm.yaml"


def test_example_discrepancies_covered():
    ab = load_asbuilt(EXAMPLES / AB)
    kinds = sorted((d.kind, d.pn) for d in ab.discrepancies)
    assert kinds == [("revision", "EO1-1310-001"), ("substitute", "EO1-1190-MDM9A")]
    assert all(d.covered for d in ab.discrepancies) and not ab.open_ncrs
    assert run_asbuilt(EXAMPLES / AB).passed


def test_abcl_rows_follow_annex_d():
    ab = load_asbuilt(EXAMPLES / AB)
    import yaml
    cols = yaml.safe_load((EXAMPLES.parents[1] / "src" / "c2o_mfg" / "data" / "ecss_m_st_40c_r1_abcl.yaml")
                          .read_text())["abcl_columns"]
    assert all(set(cols) <= set(r) for r in ab.abcl)
    assert len(ab.abcl) == len(ab.bom.explode())                 # indentured as the CIDL
    wheels = [r for r in ab.abcl if r["pn"] == "EO1-1410-001"][0]
    assert wheels["serial"].count("PFM-") == 4
    fsw = [r for r in ab.abcl if r["pn"] == "EO1-1330-001"][0]
    assert "crc32" in fsw["software"]


def test_as_built_mass_two_routes():
    ab = load_asbuilt(EXAMPLES / AB)
    designed = {"EO1-1810-001": 1.1, "EO1-1710-001": 1.15, "EO1-1230-001": 0.6, "EO1-1210-001": 1.07}
    delta = sum(it["_mass"] - designed[it["pn"]] for it in ab.items if it.get("_mass") is not None)
    assert ab.as_built_mass_kg() == pytest.approx(ab.predicted_mass_kg() + delta, abs=1e-12)
    assert ab.as_built_mass_kg() == pytest.approx(12.029, abs=1e-9)


@pytest.mark.parametrize("edit,kind", [
    (lambda d: [it.pop("ncr", None) for it in d["items"] if it["pn"] == "EO1-1310-001"], "revision"),
    (lambda d: d.update({"items": [it for it in d["items"] if it["pn"] != "EO1-1420-001" or
                                   not it["serial"].endswith("002")]}), "missing"),
    (lambda d: d["items"].append({"pn": "EO1-1190-MDM9A", "qty": 1}), "extra"),
    (lambda d: [it.update({"qty": 160}) for it in d["items"] if it["pn"] == "EO1-1190-CT24"], "quantity"),
    (lambda d: d["rfws"][0].update({"status": "open"}) or [it.pop("ncr", None) for it in d["items"]
                                                           if it["pn"] == "EO1-1190-MDM9A"], "substitute"),
])
def test_uncovered_discrepancies_fail(tmp_path, edit, kind):
    d = copy_examples(tmp_path)
    edit_yaml(d / AB, edit)
    ab = load_asbuilt(d / AB)
    assert kind in {x.kind for x in ab.uncovered}
    assert not run_asbuilt(d / AB).passed


def test_measured_mass_check(tmp_path):
    d = copy_examples(tmp_path)
    edit_yaml(d / AB, lambda doc: doc["measured"].update({"mass": "12.20 kg"}))
    res = run_asbuilt(d / AB)
    assert not res.passed and res.data["mass_error_pct"] == pytest.approx(100 * (12.2 / 12.029 - 1))
