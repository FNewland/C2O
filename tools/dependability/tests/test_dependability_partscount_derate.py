"""Parts count and derating."""
import math

import pytest

from dependability_testutil import T3Y
from c2o_dependability import derate as D
from c2o_dependability import life as L
from c2o_dependability import partscount as PC
from c2o_dependability import rbd as RB

ROWS = [{"part": "R", "quantity": 40, "fit": 0.5, "source": "s"},
        {"part": "C", "quantity": 25, "lambda_per_1e6h": 0.002, "pi": {"pi_Q": 1.5}, "source": "s"},
        {"part": "U", "quantity": 3, "mtbf": "2e6 h", "pi": {"pi_Q": 2, "pi_E": 0.5}, "source": "s"}]


def test_partscount_sum():
    rows = PC.parse_rows(ROWS)
    fit = L.lambda_to_fit(PC.total_lambda(rows))
    assert fit == pytest.approx(40 * 0.5 + 25 * 2.0 * 1.5 + 3 * 500.0 * 2 * 0.5, rel=1e-12)
    s = PC.summary(rows, T3Y)
    assert s["mtbf_h"] == pytest.approx(1e9 / fit, rel=1e-12)
    assert sum(x[2] for x in s["pareto"]) == pytest.approx(1.0)


def test_partscount_equals_series_rbd():
    rows = PC.parse_rows(ROWS)
    blocks = []
    for r in rows:
        each = L.lambda_to_fit(r.lam_each) * math.prod(r.pi.values())
        blocks.append({"name": r.part, "type": "series", "n": r.quantity, "fit": each})
    root = RB.build({"name": "board", "type": "series", "blocks": blocks})
    assert PC.summary(rows, T3Y)["R"] == pytest.approx(RB.R(root, T3Y), abs=1e-12)


@pytest.mark.parametrize("row, msg", [
    ({"part": "x", "fit": 1}, "source"),
    ({"part": "x", "fit": 1, "mtbf": "1 h", "source": "s"}, "exactly one"),
    ({"part": "x", "mtbf": 1000, "source": "s"}, "unit"),
    ({"part": "x", "fit": 1, "source": "s", "quantity": -1}, ">= 0"),
])
def test_partscount_errors(row, msg):
    with pytest.raises(PC.PartsCountError, match=msg):
        PC.parse_rows([row])


def test_derating_reverse_and_curves():
    eee = D.load_table("eee-inst-002")
    ecss = D.load_table("ecss-q-st-30-11c-r2")
    m = D.minimum_rating(eee, "capacitor_ceramic", "voltage", 34.0, 60.0)
    assert m["selected"] == 63 and m["selected"] * m["allowed"] >= 34.0                   # reverse calculation
    assert 63 * 0.60 == pytest.approx(37.8)                                                # D4 H5 check
    r = lambda t, fam="capacitor_ceramic", par="voltage", tab=ecss: D.allowed_ratio(tab.rule(fam, par), t)
    assert [r(85), r(97.5), r(110), r(111)] == pytest.approx([0.60, 0.50, 0.40, 0.0])
    assert [r(70, "resistor_chip_rm", "power", eee), r(94, "resistor_chip_rm", "power", eee),
            r(118, "resistor_chip_rm", "power", eee)] == pytest.approx([0.60, 0.30, 0.0])
    # D4 10.2.3 says EEE-INST-002 is the more generous chip-resistor rule below 77 C; the two
    # curves cross at 78 C (0.6 - 0.0125 (T - 70) = 0.5), VALIDATION.md section 5
    from scipy import optimize
    diff = lambda t: r(t, "resistor_chip_rm", "power", eee) - r(t, "resistor_chip", "power", ecss)
    assert optimize.brentq(diff, 70, 85) == pytest.approx(78.0, abs=1e-9)
    assert diff(77.9) > 0 > diff(78.1)
    assert D.junction_limit_c(eee.family("microcircuit_digital")["junction"], 150) == 110
    assert D.junction_limit_c(ecss.family("mosfet_power")["junction"], 125) == 85          # D4 problem 10.7
    assert D.next_rating(56.67, eee.voltage_ratings_v) == 63 and D.next_rating(600, eee.voltage_ratings_v) is None


def test_derating_errors_and_flags():
    eee = D.load_table("eee-inst-002")
    with pytest.raises(D.DerateError, match="not in"):
        eee.family("unobtainium")
    with pytest.raises(D.DerateError, match="no rule"):
        eee.rule("capacitor_ceramic", "power")
    with pytest.raises(D.DerateError, match="temperature"):
        D.allowed_ratio(eee.rule("capacitor_ceramic", "voltage"), None)
    s = D.check_stress(eee, "U1", "microcircuit_linear", "voltage", 34.0, 36.0)
    assert not s.passed and s.ratio == pytest.approx(0.944, abs=5e-4)
    assert "[TO CONFIRM]" not in eee.cite("capacitor_ceramic")


def test_mosfet_eee_stricter_than_ecss():
    """D4 10.2.3: EEE-INST-002 is stricter on FET voltage and power."""
    eee, ecss = D.load_table("eee-inst-002"), D.load_table("ecss-q-st-30-11c-r2")
    for par in ("vds", "vgs", "power"):
        assert eee.rule("mosfet_power", par)["factor"] < ecss.rule("mosfet_power", par)["factor"]
