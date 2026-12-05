"""EOSAT-1 PDM lines against the books' own scripts (independent implementations)."""
import pytest

from harness_testutil import EXAMPLES, load_book_module
from c2o_harness import lines, wire
from c2o_harness.cases import flatten, run_lines


def test_s3_example_reproduces_table_10_2(repo):
    res = run_lines(EXAMPLES / "s3_we10_2_drop.yaml", repo / "sim" / "configs" / "eosat1")
    assert res.passed
    s3 = load_book_module(repo / "books/S3-spacecraft-power-systems/analysis/ch10_harness.py", "_s3ch10")
    flat = flatten(res)
    for line, L in s3.LENGTH.items():
        i = s3.P_MAX[line] / s3.V_MIN
        assert flat[f"{line}.current_A"] == pytest.approx(i, rel=1e-12)
        for n in (28, 26, 24):
            book = i * 2 * L * s3.awg_ohm_per_m(n, s3.T_HOT)
            assert flat[f"{line}.drop_mV_awg{n}"] == pytest.approx(book * 1e3, rel=1e-12)
    for n in (20, 22, 24, 26, 28):
        assert wire.resistance_per_m(n, 333.15, rounded=False) == pytest.approx(s3.awg_ohm_per_m(n, 60.0), rel=1e-12)


def test_d4_example_reproduces_table_13_4(repo):
    res = run_lines(EXAMPLES / "d4_pdm_bundle.yaml", repo / "sim" / "configs" / "eosat1")
    assert res.passed
    d4 = load_book_module(repo / "books/D4-product-assurance-reliability/analysis/ch13_harness.py", "_d4ch13")
    flat = flatten(res)
    import yaml
    case = yaml.safe_load((EXAMPLES / "d4_pdm_bundle.yaml").read_text(encoding="utf-8"))
    frozen = set(case.get("line_overrides") or {})      # printed values of a former baseline
    for r in d4.rows:
        if r["line"] in frozen:
            continue
        assert flat[f"{r['line']}.current_A"] == pytest.approx(r["i_worst"], rel=1e-12)
        assert flat[f"{r['line']}.trip_over_ref"] == pytest.approx(r["trip_over_nom"], rel=1e-12)
        assert flat[f"{r['line']}.trip_over_worst"] == pytest.approx(r["trip_over_worst"], rel=1e-12)
    assert res.data["bundle"]["derated_A_150C"] == pytest.approx(d4.I_der["150C"], rel=1e-12)
    if not frozen:
        assert res.data["bundle"]["trips_above_150C"] == d4.over["150C"]
        assert res.data["bundle"]["trips_above_200C"] == d4.over["200C"]


def test_line_overrides_and_live_prop_line(repo):
    """The book cases freeze the former 14 W prop line; the live config carries the iodine line."""
    from c2o_core import eosat1
    cfg = eosat1.load(repo / "sim" / "configs" / "eosat1")
    live = {ln.name: ln for ln in lines.eosat1_lines(cfg, "d4", "line")}
    assert live["prop"].power_w == 82.0 and live["prop"].trip_A == 4.0
    old = {ln.name: ln for ln in lines.eosat1_lines(cfg, "d4", "line",
                                                     overrides={"prop": {"power_w": 14.0, "trip_A": 0.8}})}
    assert old["prop"].trip_ratio_worst == pytest.approx(1.49, abs=0.005)
    assert old["obc"].current_A == live["obc"].current_A
    with pytest.raises(KeyError):
        lines.eosat1_lines(cfg, "d4", "line", overrides={"thruster": {"power_w": 1.0}})


def test_worst_case_conventions_by_hand(repo):
    from c2o_core import eosat1
    cfg = eosat1.load(repo / "sim" / "configs" / "eosat1")
    d4 = {ln.name: ln for ln in lines.eosat1_lines(cfg, "d4", "line")}
    assert d4["fpa_cooler"].current_A == pytest.approx(15.0 / 27.8)          # shed level
    assert d4["obc"].current_A == pytest.approx(6.0 / 24.0)                  # never shed
    assert d4["htr_bat"].current_A == pytest.approx(34.0 / (28.8 ** 2 / 8.0))  # resistive at OV
    s3 = {ln.name: ln for ln in lines.eosat1_lines(cfg, "s3", "max_mode")}
    assert s3["aocs_wheels"].power_w == 15.0 and s3["aocs_wheels"].current_A == pytest.approx(0.625)
    # limiting case: at the reference bus a resistive heater draws its rated power / V
    b = lines.bus(cfg)
    assert b.v_nom / (b.v_nom ** 2 / 8.0) == pytest.approx(8.0 / 28.8)
