"""Configuration traces (D2 Appendix B cases B-2 to B-5), units, the safe evaluator."""
import math
import shutil

import pytest

from se_trace_testutil import EXAMPLES
from c2o_core import eosat1
from c2o_core.units import g0
from c2o_se_trace import cases, expr, model, trace


def _t(**kw):
    return model.parse_trace(kw, "test")


def test_compare_semantics():
    assert trace.compare(5.5, "<=", 5.5) and trace.compare(5.5, "==", 5.5 * (1 + 1e-12))
    assert not trace.compare(5.6, "<=", 5.5)
    assert trace.compare([24.0, 33.6], "range", [24.0, 33.6])
    assert not trace.compare([23.9, 33.6], "range", [24.0, 33.6])
    assert trace.compare([443, 560], "==", [443, 560]) and not trace.compare([443, 561], "==", [443, 560])


def test_threshold_units_are_parsed():
    th = trace.parse_threshold("-15 degC")
    assert th.si == pytest.approx(258.15) and th.unit == "degC"
    assert trace.parse_threshold("24 h").si == 86400.0
    assert trace.parse_threshold(8192).unit == ""
    with pytest.raises(Exception):
        trace.parse_threshold("6.8 grms")      # g is refused (TOOL_MAP principle 5)


def test_expression_evaluator_refuses_code():
    assert expr.evaluate("mean(a, b) * 2", {"a": 1.0, "b": 3.0}) == 4.0
    for bad in ("__import__('os')", "a.__class__", "[x for x in a]", "(lambda: 1)()", "open('f')"):
        with pytest.raises(expr.ExprError):
            expr.evaluate(bad, {"a": [1]})


def test_rocket_helpers_are_inverse():
    dv = expr.rocket_dv(208.0, 12.4, 12.0)
    assert expr.rocket_propellant(dv, 208.0, 12.0) == pytest.approx(0.4, rel=1e-12)


def test_seed_traces_reproduce_chapter_2(seed, cfg):
    res = trace.evaluate_requirements(seed, cfg)
    st = trace.requirement_status(res)
    by = {r.requirement: r for r in res}
    assert sum(1 for r in seed if r.config) == 40                              # traced
    assert sum(1 for v in st.values() if v in ("PASS", "FAIL")) == 33          # evaluated automatically
    # SSR-PROP-001 still asks for the former 0.400 kg load: D2 finding D2-DR-20
    assert sorted(k for k, v in st.items() if v == "FAIL") == ["SR-MASS-001", "SSR-PROP-001"]
    assert sum(1 for v in st.values() if v == "PASS") == 31
    assert by["SR-PL-001"].value == pytest.approx(33.3905, abs=1e-4)          # GSD, m
    assert by["SR-PL-002"].value_display == pytest.approx(273.535, abs=1e-3)  # swath, km
    assert by["SR-DAT-001"].value == pytest.approx(262.144)                   # s
    assert by["SR-PWR-001"].value == pytest.approx(45.1 / 26.5)
    assert by["SR-MASS-001"].margin == pytest.approx(-0.378)
    # second routes: GSD by hand from payload.yaml numbers; dump time from the definition
    assert by["SR-PL-001"].value == pytest.approx(513e3 * 5.5e-6 / 0.0845)
    assert by["SR-DAT-001"].value == pytest.approx(4 * 1048576 * 8 / 128000)


def test_b2_dv_trace_passes_with_provenance(seed, cfg):
    r = next(x for x in seed if x.id == "SR-DV-001")
    tr = trace.evaluate_trace(r.config[0], cfg, r.id)
    assert tr.status == "PASS" and round(tr.value, 1) == 354.3 and round(tr.margin, 1) == 288.6
    # since D2's iodine revision (2026-12-04) every value comes from prop.yaml itself
    assert any("prop.yaml:propellant_mass_kg (blob" in s for s in tr.sources)
    assert any("prop.yaml:isp_s (blob" in s for s in tr.sources)
    assert any("prop.yaml:sc_dry_mass_kg (blob" in s for s in tr.sources)
    # second route: series expansion of ln(1 + x) (D2 ch13_verification.py 13E)
    x = 0.378 / 12.0
    assert tr.value == pytest.approx(1165 * g0 * (x - x * x / 2 + x ** 3 / 3), abs=0.01)
    # threshold of propellant: the inverted rocket equation (D2 Chapter 2, answer 2.8: 0.0693 kg)
    assert 12.0 * (math.exp(65.76 / (1165 * g0)) - 1) == pytest.approx(0.0693, abs=5e-5)


def test_b3_dv_trace_fails_on_drift_in_a_temporary_copy(repo, tmp_path):
    """Removing 310 g of the 378 g of iodine in a copy of prop.yaml breaks SR-DV-001; the CLI exits 1.

    D2 Worked example 2C and Appendix B case B-3. The source configuration is not touched.
    """
    src = repo / "sim" / "configs" / "eosat1"
    dst = tmp_path / "eosat1"
    shutil.copytree(src, dst)
    p = dst / "subsystems" / "prop.yaml"
    txt = p.read_text(encoding="utf-8")
    assert txt.count("propellant_mass_kg: 0.378") == 1
    p.write_text(txt.replace("propellant_mass_kg: 0.378", "propellant_mass_kg: 0.068"), encoding="utf-8")
    pert = eosat1.load(dst, numbers=None, extensions=[cases.PROP_UNIT])
    reqs = [r for r in model.load_requirements(EXAMPLES / "requirements") if r.id == "SR-DV-001"]
    tr = trace.evaluate_trace(reqs[0].config[0], pert, "SR-DV-001")
    assert tr.status == "FAIL" and round(tr.value, 1) == 64.6 and round(tr.margin, 1) == -1.2
    # second route: the closed form on the perturbed load
    assert tr.value == pytest.approx(1165 * g0 * math.log(12.068 / 12.0), rel=1e-9)
    res = cases.run_trace(EXAMPLES / "requirements", cfg=pert)
    assert not res.passed and "SR-DV-001" in res.data["failed"]
    assert (src / "subsystems" / "prop.yaml").read_text(encoding="utf-8").count("propellant_mass_kg: 0.378") == 1


def test_b4_b5_timers_and_flowdown(cfg):
    res = cases.run_trace(EXAMPLES / "timers", cfg=cfg)
    st = res.data["requirement_status"]
    assert st["OR-001"] == "PASS" and st["OR-002"] == "PASS" and st["SR-CDS-001"] == "FAIL"
    vals = {t["requirement"]: t for t in res.data["traces"]}
    assert vals["OR-001"]["value_display"] == 1800.0 and vals["OR-002"]["value_display"] == 86400.0
    assert res.data["flowdown"] == [{"child": "OR-001", "parent": "SR-CDS-001", "parent_value": 1800.0,
                                     "parent_threshold": "2700 s", "unit": "s", "shortfall": pytest.approx(900.0)}]
    assert not res.passed


def test_unknown_config_key_is_an_error_not_a_pass(cfg):
    tr = trace.evaluate_trace(_t(key="subsystems/prop.yaml:no_such_key", compare=">=", threshold="1 kg"), cfg)
    assert tr.status == "ERROR"


def test_unit_mismatch_is_an_error(cfg):
    tr = trace.evaluate_trace(_t(key="subsystems/prop.yaml:propellant_mass_kg", compare=">=", threshold="1 s"), cfg)
    assert tr.status == "ERROR" and "mass" in tr.detail
    tr2 = trace.evaluate_trace(_t(key="planning/ground_stations.yaml:ground_stations", compare=">=",
                                  threshold="1 kg"), cfg)
    assert tr2.status == "ERROR"
