"""Earned value: D2 cases D-1 to D-5, earned schedule, and independent routes."""
import math

import pytest

from review_pack_testutil import EXAMPLES, book_json, run_baseline
from c2o_review_pack import evm


D2_PROP_PENDING = pytest.mark.xfail(
    strict=False,
    reason="books/D2 analysis/00_baseline_check.py reads prop.yaml isp_bol_s, removed with the iodine "
           "baseline of 2026-12-04 (docs/compliance/EOSAT1_IODINE_BASELINE.md). Remove when D2 is revised.")


@pytest.fixture(scope="module")
def eosat():
    return evm.evaluate(evm.load_evm(EXAMPLES / "evm_month15.yaml"))


@D2_PROP_PENDING
def test_d1_to_d5_against_the_baseline_script(eosat, tmp_path):
    """The tool and 00_baseline_check.py (H5, run as a separate process) agree to round-off."""
    h5 = run_baseline(tmp_path)["H5"]
    i = eosat["indicators"]
    for k_tool, k_book in (("bac", "bac"), ("pv", "pv"), ("ev", "ev"), ("ac", "ac"), ("cpi", "cpi"), ("spi", "spi"),
                           ("eac_cpi", "eac_cpi"), ("eac_budget", "eac_budget"), ("eac_composite", "eac_composite"),
                           ("tcpi_bac", "tcpi")):
        assert i[k_tool] == pytest.approx(h5[k_book], rel=1e-12), k_tool
    assert eosat["forecast_spi_months"] == pytest.approx(h5["eac_months"], rel=1e-12)


def test_d1_to_d4_printed_values(eosat):
    """Appendix D Table D.1 as printed (rounded)."""
    i = eosat["indicators"]
    assert round(i["cv"], 1) == -100.5 and round(i["sv"], 1) == -87.9
    assert round(i["cpi"], 3) == 0.857 and round(i["spi"], 3) == 0.873
    assert [round(i[k]) for k in ("eac_cpi", "eac_budget", "eac_composite")] == [1465, 1356, 1576]
    assert round(i["vac"], 1) == -209.3 and round(i["tcpi_bac"], 3) == 1.182
    assert round(eosat["forecast_spi_months"], 1) == 35.5 and round(eosat["slip_spi_months"], 1) == 4.5


def test_d5_identity(eosat):
    i = eosat["indicators"]
    assert i["ac"] + (i["bac"] - i["ev"]) / i["cpi"] == pytest.approx(i["eac_cpi"], rel=1e-14)
    assert eosat["identity_check"] < 1e-9


def test_earned_schedule_against_chapter_11(eosat):
    """11D: beta(2, b) PV curve fitted to 55 % at month 15; ES 13.62 months, forecast 34.1 months."""
    d = book_json("ch11_results.json")["11D"]
    es = eosat["earned_schedule"]
    assert eosat["pv_model"]["b"] == pytest.approx(d["beta_b"], rel=1e-9)
    assert es["es"] == pytest.approx(d["t_es"], rel=1e-9)
    assert es["spi_t"] == pytest.approx(d["spi_t"], rel=1e-9)
    assert es["ieac_t"] == pytest.approx(d["forecast_es"], rel=1e-9)
    assert eosat["indicators"]["vac"] == pytest.approx(d["vac"], rel=1e-12)


def test_earned_schedule_table_converges_to_the_curve(eosat):
    """Second route: Lipke's interpolation in a tabulated PV converges to the continuous root."""
    case = evm.load_evm(EXAMPLES / "evm_month15.yaml")
    exact = eosat["earned_schedule"]["es"]
    errs = []
    for n in (31, 310, 3100):
        tab = [(31 * k / n, case.pv_fn(31 * k / n)) for k in range(n + 1)]
        errs.append(abs(evm.earned_schedule(tab, case.ev) - exact))
    assert errs[0] < 0.01 and errs[2] < errs[1] < errs[0] and errs[2] < 1e-5


def test_on_schedule_limiting_case():
    """EV equal to PV at the status time gives ES = AT, SPI(t) = 1 and no slip."""
    tab = [(0, 0), (1, 100), (2, 250), (3, 400), (4, 500)]
    assert evm.earned_schedule(tab, 250) == pytest.approx(2.0)
    s = evm.schedule_indicators(evm.earned_schedule(tab, 325), 2.5, 4)
    assert s["spi_t"] == pytest.approx(1.0) and s["slip_t"] == pytest.approx(0.0)
    f = evm.beta_pv(1000, 31, 2, 2.5)
    assert evm.earned_schedule_curve(f, f(12.0), 31) == pytest.approx(12.0, abs=1e-9)


def test_tcpi_limiting_cases():
    i = evm.indicators(100, 50, 50, 50)          # on cost and on schedule
    assert i["cpi"] == i["spi"] == i["tcpi_bac"] == 1.0 and i["eac_cpi"] == i["eac_composite"] == 100
    j = evm.indicators(575000, 230000, 230000, 252000, eac=602000)
    assert j["tcpi_eac"] == pytest.approx(345 / 350)
    # with EAC = BAC/CPI the TCPI against that EAC equals the CPI to date (a known EVM identity)
    k = evm.indicators(575000, 230000, 230000, 252000, eac=575000 / (230000 / 252000))
    assert k["tcpi_eac"] == pytest.approx(k["cpi"], rel=1e-12)


def test_elements_sum_and_unknown_keys(tmp_path):
    p = tmp_path / "e.yaml"
    p.write_text("schema: c2o.review_pack.evm/1\nduration_months: 10\nstatus_month: 4\nunit: k$\n"
                 "elements:\n  - {wbs: '1', name: a, bac: 60, pv: 20, ev: 18, ac: 21}\n"
                 "  - {wbs: '2', name: b, bac: 40, pv: 10, ev: 11, ac: 10}\n", encoding="utf-8")
    e = evm.evaluate(evm.load_evm(p))
    assert e["indicators"]["bac"] == 100 and e["indicators"]["ev"] == 29
    assert e["elements"][0]["cv"] == -3 and e["elements"][1]["spi"] == pytest.approx(1.1)
    assert e["indicators"]["cv"] == pytest.approx(sum(x["cv"] for x in e["elements"]))
    p.write_text("schema: c2o.review_pack.evm/1\nduration_months: 10\nstatus_month: 4\nbac: 1\npv: 1\nev: 1\n"
                 "ac: 1\ncolour: red\n", encoding="utf-8")
    with pytest.raises(evm.EvmError, match="unknown keys"):
        evm.load_evm(p)


def test_pv_table_input(tmp_path):
    """A time-phased cumulative PV table gives PV at the status month and ES by interpolation."""
    p = tmp_path / "t.yaml"
    p.write_text("schema: c2o.review_pack.evm/1\nduration_months: 2\nstatus_month: 2\nbac: 200\n"
                 "pv: {cumulative: [[0, 0], [1, 105], [2, 200]]}\nev: 180\nac: 190\n", encoding="utf-8")
    e = evm.evaluate(evm.load_evm(p))
    assert e["indicators"]["pv"] == 200
    assert e["earned_schedule"]["es"] == pytest.approx(1 + 75 / 95)       # APM 2010 Appendix B
    assert e["earned_schedule"]["sv_t"] == pytest.approx(-0.211, abs=5e-4)
    assert not math.isnan(e["indicators"]["cv_pct"])
