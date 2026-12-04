"""Block diagrams: R(t), MTTF, importance, Monte Carlo, uncertainty, variants and errors."""
import math

import pytest

from dependability_testutil import HOUR, T3Y
from c2o_dependability import life as L
from c2o_dependability import rbd as RB


def _b(spec, rates=None):
    return RB.build(spec, rates)


def test_series_parallel_kofn_closed_forms():
    s = _b({"name": "s", "type": "series", "blocks": [{"name": "a", "R": 0.9}, {"name": "b", "R": 0.8}]})
    assert RB.R(s, 0) == pytest.approx(0.72)
    p = _b({"name": "p", "type": "parallel", "blocks": [{"name": "a", "R": 0.9}, {"name": "b", "R": 0.8}]})
    assert RB.R(p, 0) == pytest.approx(0.98)
    k = _b({"name": "k", "type": "k_of_n", "k": 2,
            "blocks": [{"name": "a", "R": 0.9}, {"name": "b", "R": 0.8}, {"name": "c", "R": 0.7}]})
    assert RB.R(k, 0) == pytest.approx(0.9 * 0.8 + 0.9 * 0.7 + 0.8 * 0.7 - 2 * 0.9 * 0.8 * 0.7)
    assert RB.R(k, 0, single_string=True) == pytest.approx(0.72)


def test_one_shot_per_unit_in_k_of_n():
    """D4 convention: each unit must deploy and survive, r1 = p R_life."""
    b = _b({"name": "w", "type": "k_of_n", "k": 1, "n": 2, "fit": 400, "one_shot": 0.99})
    r1 = 0.99 * math.exp(-L.fit_to_lambda(400) * T3Y)
    assert RB.R(b, T3Y) == pytest.approx(1 - (1 - r1) ** 2, abs=1e-15)
    assert RB.R(b, 0.0) == pytest.approx(1 - 0.01 ** 2)


def test_duty_cycle_dormant_ratio():
    # D4 ch02 2E problem: 1000 FIT, 25 % duty, dormant 0.1 -> lambda (0.25 + 0.75 x 0.1)
    b = _b({"name": "tx", "fit": 1000, "duty": 0.25, "dormant_ratio": 0.1})
    lam = L.fit_to_lambda(1000) * (0.25 + 0.75 * 0.1)
    assert RB.R(b, T3Y) == pytest.approx(math.exp(-lam * T3Y), rel=1e-14)


def test_mttf_closed_forms():
    lam = L.fit_to_lambda(1500)
    one = _b({"name": "u", "fit": 1500})
    assert RB.mttf(one) == pytest.approx(1 / lam, rel=1e-8)
    ser = _b({"name": "s", "type": "series", "blocks": [{"name": "a", "fit": 1500}, {"name": "b", "fit": 500}]})
    assert RB.mttf(ser) == pytest.approx(1 / L.fit_to_lambda(2000), rel=1e-8)
    cold = _b({"name": "c", "type": "standby", "n": 2, "fit": 1500, "dormant_ratio": 0.0})
    assert RB.mttf(cold) == pytest.approx(2 / lam, rel=1e-8)
    hot = _b({"name": "h", "type": "parallel", "n": 2, "fit": 1500})
    assert RB.mttf(hot) == pytest.approx(1.5 / lam, rel=1e-8)
    w = _b({"name": "w", "weibull": {"beta": 0.54, "eta": "200.25 d"}})
    assert RB.mttf(w) == pytest.approx(L.weibull_mean(0.54, 200.25 * 86400), rel=1e-6)
    assert RB.mttf(_b({"name": "f", "R": 0.9})) == math.inf


def test_beta_factor_limits():
    lam = L.fit_to_lambda(1500)
    full = _b({"name": "p", "type": "parallel", "n": 2, "fit": 1500, "beta": 1.0})
    assert RB.R(full, T3Y) == pytest.approx(math.exp(-lam * T3Y), rel=1e-14)       # beta 1: one unit
    none = _b({"name": "p", "type": "parallel", "n": 2, "fit": 1500, "beta": 0.0})
    assert RB.R(none, T3Y) == pytest.approx(1 - (1 - math.exp(-lam * T3Y)) ** 2, rel=1e-14)
    cold = _b({"name": "c", "type": "standby", "n": 2, "fit": 2000, "beta": 0.05, "dormant_ratio": 0.1})
    want = math.exp(-0.05 * L.fit_to_lambda(2000) * T3Y) * L.r_cold_pair(0.95 * L.fit_to_lambda(2000), T3Y, 0.1)
    assert RB.R(cold, T3Y) == pytest.approx(want, rel=1e-14)


@pytest.mark.parametrize("spec", [
    {"name": "u", "fit": 30000, "one_shot": 0.97},
    {"name": "s", "type": "series", "n": 3, "fit": 20000, "one_shot": 0.99},
    {"name": "k", "type": "k_of_n", "k": 2, "n": 3, "fit": 40000, "one_shot": 0.98},
    {"name": "p", "type": "parallel", "n": 2, "fit": 50000, "beta": 0.1},
    {"name": "c", "type": "standby", "n": 2, "fit": 50000, "dormant_ratio": 0.3, "coverage": 0.9, "beta": 0.05},
    {"name": "c3", "type": "standby", "n": 3, "fit": 60000, "dormant_ratio": 0.2},
    {"name": "w", "weibull": {"beta": 0.54, "eta": "2 yr"}},
    {"name": "g", "type": "k_of_n", "k": 2, "blocks": [{"name": "a", "fit": 30000}, {"name": "b", "mtbf": "50000 h"},
                                                       {"name": "c", "weibull": {"beta": 2.0, "eta": "5 yr"}}]},
])
def test_monte_carlo_every_arrangement(spec):
    b = _b(spec)
    r = RB.R(b, T3Y)
    m, se = RB.monte_carlo(b, T3Y, 300_000, seed=11)
    assert abs(m - r) <= 4 * se + 1e-12, (m, r, se)


def test_monte_carlo_eosat1_mission(repo, rates):
    from c2o_dependability.cases import run_case
    from dependability_testutil import EXAMPLES
    res = run_case(EXAMPLES / "eosat1_rbd_mission.yaml")
    mc = res.data["monte_carlo"]
    assert abs(mc["deviation_sigma"]) < 4 and mc["seed"] == 20261201


def test_birnbaum_is_derivative():
    spec = {"name": "s", "type": "series", "blocks": [
        {"name": "a", "fit": 3000}, {"name": "pair", "type": "k_of_n", "k": 1, "blocks": [
            {"name": "b", "fit": 9000}, {"name": "c", "fit": 7000}]}, {"name": "d", "R": 0.95}]}
    root = _b(spec)
    imp = {d["block"]: d for d in RB.importance(root, T3Y, ["a", "b", "pair", "d"])}
    for nm in ("a", "b", "pair", "d"):
        r0 = RB.R(root.find(nm), T3Y)
        h = 1e-6
        fd = (RB.R(root, T3Y, fixed={nm: r0 + h}) - RB.R(root, T3Y, fixed={nm: r0 - h})) / (2 * h)
        assert imp[nm]["birnbaum"] == pytest.approx(fd, abs=1e-7)
    # improvement potential of a series block = R_sys / R_b - R_sys (D4 3.6 "gain if perfect")
    rs = RB.R(root, T3Y)
    assert imp["a"]["improvement_potential"] == pytest.approx(rs / RB.R(root.find("a"), T3Y) - rs, rel=1e-12)


def test_uncertainty_limits():
    b = _b({"name": "u", "fit": 1500, "ef": 1.0})
    u = RB.uncertainty(b, T3Y, 50, 3)
    assert u["quantiles"]["0.5"] == pytest.approx(RB.R(b, T3Y), abs=1e-15)
    b2 = _b({"name": "s", "type": "series", "blocks": [{"name": "a", "fit": 1500, "ef": 3},
                                                      {"name": "b", "fit": 800, "ef": 10}]})
    u2 = RB.uncertainty(b2, T3Y, 2000, 5)
    q = u2["quantiles"]
    assert q["0.05"] < q["0.5"] < q["0.95"] and u2["seed"] == 5
    assert RB.uncertainty(b2, T3Y, 2000, 5) == u2                     # deterministic for a seed


def test_single_string_rules():
    k = _b({"name": "k", "type": "k_of_n", "k": 3, "n": 4, "fit": 1500})
    r1 = math.exp(-L.fit_to_lambda(1500) * T3Y)
    assert RB.R(k, T3Y, single_string=True) == pytest.approx(r1 ** 3)
    c = _b({"name": "c", "type": "standby", "n": 2, "fit": 1500, "dormant_ratio": 0.1})
    assert RB.R(c, T3Y, single_string=True) == pytest.approx(r1)


def test_variants():
    spec = {"name": "root", "type": "series", "blocks": [{"name": "a", "fit": 100}, {"name": "b", "fit": 200}]}
    v = RB.apply_variant(spec, {"name": "x", "remove": ["a"], "add": [{"name": "c", "fit": 5}],
                                "set": {"b": {"fit": 300}}})
    assert [x["name"] for x in v["blocks"]] == ["b", "c"] and v["blocks"][0]["fit"] == 300
    assert spec["blocks"][1]["fit"] == 200                            # original untouched
    with pytest.raises(RB.RBDError, match="no block named"):
        RB.apply_variant(spec, {"name": "y", "remove": ["zz"]})


@pytest.mark.parametrize("spec, msg", [
    ({"name": "u", "fit": 1, "colour": "red"}, "unknown keys"),
    ({"name": "u", "mtbf": 1000}, "give a unit"),
    ({"name": "c", "type": "standby", "n": 2, "weibull": {"beta": 2, "eta": "1 yr"}}, "exponential"),
    ({"name": "c", "type": "standby", "n": 2, "fit": 10, "one_shot": 0.9}, "one-shot"),
    ({"name": "k", "type": "k_of_n", "k": 5, "n": 4, "fit": 10}, "1 <= k <= n"),
    ({"name": "s", "type": "series", "blocks": [{"name": "a", "fit": 1}, {"name": "a", "fit": 2}]}, "unique"),
    ({"name": "u"}, "give fit"),
])
def test_build_errors(spec, msg):
    with pytest.raises(RB.RBDError, match=msg):
        RB.build(spec)


def test_hours_round_trip():
    b = _b({"name": "u", "mtbf": "666666.6666666666 h"})
    assert b.life.lam * HOUR == pytest.approx(1.5e-6, rel=1e-12)
