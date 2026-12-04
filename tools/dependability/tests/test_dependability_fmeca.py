"""FMECA scoring against the ECSS scheme and hand rules."""
import math

import pytest

from dependability_testutil import EXAMPLES, T3Y
from c2o_dependability import fmeca as F
from c2o_dependability import life as L


def test_scheme_numbers():
    s = F.scheme()
    assert [F.sn_of(k) for k in (1, 2, 3, 4)] == [4, 3, 2, 1]
    # Table 5-2 boundaries: P > 1e-1 -> 4; 1e-3 < P <= 1e-1 -> 3; 1e-5 < P <= 1e-3 -> 2
    assert [F.pn_of(p) for p in (0.5, 0.1, 0.0011, 1e-3, 2e-5, 1e-5, 0.0)] == [4, 3, 3, 2, 2, 1, 1]
    assert s["criticality"]["cn_min"] == 6


@pytest.mark.parametrize("sev, pn, crit", [((1), 1, True), (2, 2, True), (3, 2, False), (3, 3, True),
                                           (4, 4, False), (2, 1, False)])
def test_critical_rule_hand_rows(sev, pn, crit):
    """books/D4 Appendix C case C-FMECA-1, row by row."""
    rows = F.score_rows([{"id": "r", "item": "i", "mode": "m", "severity": sev, "probability": {"level": pn}}], T3Y)
    assert rows[0].critical is crit and rows[0].CN == F.sn_of(sev) * pn


def test_process_rule():
    # D4 Chapter 5 problem 5.4: SN 2, PN 3, DN 2 -> CN 12, critical (CN >= 12)
    assert F.process_critical(2, 3, 2) and not F.process_critical(2, 2, 2) and F.process_critical(3, 1, 1)


def test_probability_first_order(repo, rates):
    import yaml
    doc = yaml.safe_load((EXAMPLES / "eosat1_fmeca.yaml").read_text(encoding="utf-8"))
    for r in doc["rows"]:
        pr = r["probability"]
        if "fraction" in pr:
            fit = pr.get("fit") or rates.fit(pr["unit"])
            p, _, _ = F.mode_probability(pr, T3Y, rates)
            first = pr["fraction"] * L.fit_to_lambda(fit) * T3Y
            assert abs(first / p - 1) < 0.03, r["id"]        # D4 NUMBERS ch. 5: < 3 % for all fit rows


def test_tailored_scale_and_spearman():
    lv = F.levels_from([[2e-2, 4], [2e-3, 3], [2e-4, 2]])
    assert [F.pn_of(p, lv) for p in (0.03, 0.01, 1e-3, 1e-4)] == [4, 3, 2, 1]
    assert F.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert F.spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    assert F.ranks([5, 5, 1]) == [1.5, 1.5, 3.0]


@pytest.mark.parametrize("row, msg", [
    ({"id": "a", "item": "i", "mode": "m", "severity": 5, "probability": {"level": 1}}, "severity category"),
    ({"id": "a", "item": "i", "mode": "m", "severity": 2, "probability": {"given": 0.1}}, "basis"),
    ({"id": "a", "item": "i", "mode": "m", "severity": 2, "probability": {"fit": 10, "fraction": 1.5}}, "fraction"),
    ({"id": "a", "item": "i", "mode": "m", "severity": 2, "probability": {"unit": "obc"}}, "rates table"),
    ({"id": "a", "item": "i", "mode": "m", "severity": 2, "probability": {"level": 1}, "detection": [{"radar": 1}]}, "detection kind"),
    ({"id": "a", "item": "i", "mode": "m", "severity": 2, "probability": {"level": 1}, "colour": 1}, "unknown keys"),
])
def test_row_errors(row, msg):
    with pytest.raises(F.FMECAError, match=msg):
        F.score_rows([row], T3Y)


def test_duplicate_ids():
    r = {"id": "a", "item": "i", "mode": "m", "severity": 2, "probability": {"level": 1}}
    with pytest.raises(F.FMECAError, match="duplicate"):
        F.score_rows([r, dict(r)], T3Y)


def test_detection_index(repo):
    from c2o_core import eosat1
    idx = F.ConfigIndex.from_eosat1(eosat1.load())
    assert idx.exists("fdir", ("eps.bus_voltage", 27.7)) and not idx.exists("fdir", ("eps.bus_voltage", 99.0))
    assert idx.exists("s12", 0x0105) and not idx.exists("s12", 0xFFFF)
    assert idx.exists("prop", "eps_undervoltage") and idx.exists("ttc", "cmd_loss_switch_timeout_s")
    assert idx.exists("ground", "anything")
    assert math.isfinite(len(idx.fdir))
