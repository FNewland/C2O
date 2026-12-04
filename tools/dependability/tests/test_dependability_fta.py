"""Fault trees: cut sets, exact probability (two routes), bounds, importance, RBD equivalence."""
import math

import pytest

from dependability_testutil import T3Y
from c2o_dependability import fta as FT
from c2o_dependability import rbd as RB


def _cmd_link(qx=0.05, qo=0.04, qp=0.02, sw=(0.1, 0.05, 0.02), ccf=0.01):
    q = {"XP": qx, "XR": qx, "SW_X": sw[0], "CCF_X": ccf, "OA": qo, "OB": qo, "SW_O": sw[1],
         "PA": qp, "PB": qp, "SW_P": sw[2]}
    G = FT.Gate
    gates = {"TOP": G("or", ["G_X", "CCF_X", "G_O", "G_P"]), "G_X": G("or", ["G_X1", "G_X2"]),
             "G_X1": G("and", ["XP", "XR"]), "G_X2": G("and", ["XP", "SW_X"]),
             "G_O": G("or", ["G_O1", "G_O2"]), "G_O1": G("and", ["OA", "OB"]), "G_O2": G("and", ["OA", "SW_O"]),
             "G_P": G("or", ["G_P1", "G_P2"]), "G_P1": G("and", ["PA", "PB"]), "G_P2": G("and", ["PA", "SW_P"])}
    return FT.FaultTree(gates, q)


def test_cut_sets_and_repeated_events():
    t = _cmd_link()
    cs = FT.cut_sets(t)
    assert sorted(sorted(c) for c in cs) == sorted([["CCF_X"], ["XP", "XR"], ["SW_X", "XP"], ["OA", "OB"],
                                                    ["OA", "SW_O"], ["PA", "PB"], ["PA", "SW_P"]])
    assert t.repeated_events() == ["OA", "PA", "XP"]


def test_exact_against_enumeration():
    t = _cmd_link()
    a = FT.analyse(t)
    cs = FT.cut_sets(t)
    assert a["exact"] == pytest.approx(FT.enumerate_exact(cs, t.q), abs=1e-15)
    assert a["rare_event"] >= a["mcub"] >= a["exact"]
    # a tree with a vote gate over shared events
    G = FT.Gate
    q = {"A": 0.1, "B": 0.2, "C": 0.3, "D": 0.05}
    t2 = FT.FaultTree({"TOP": G("or", ["V", "G2"]), "V": G("vote", ["A", "B", "C"], 2), "G2": G("and", ["A", "D"])}, q)
    assert FT.top_exact(t2) == pytest.approx(FT.enumerate_exact(FT.cut_sets(t2), q), abs=1e-15)


def test_vote_gate_closed_form():
    G = FT.Gate
    q = {"A": 0.01, "B": 0.01, "C": 0.01}
    t = FT.FaultTree({"TOP": G("vote", ["A", "B", "C"], 2)}, q)
    assert FT.top_exact(t) == pytest.approx(3 * 0.01 ** 2 * 0.99 + 0.01 ** 3, abs=1e-18)
    assert FT.rare_event(FT.cut_sets(t), q) == pytest.approx(3e-4)          # D4 ch. 6: rare 3.00e-4
    err = (3e-4 - FT.top_exact(t)) / FT.top_exact(t)
    assert err == pytest.approx(0.0067, abs=5e-5)                            # D4 ch. 6: 0.67 %


def test_rare_event_error_curve():
    # D4 ch. 6: n = 18 identical cut sets at q = 0.05 -> rare 0.90, exact 0.603, error 49.3 %
    G = FT.Gate
    q = {f"E{i}": 0.05 for i in range(18)}
    t = FT.FaultTree({"TOP": G("or", list(q))}, q)
    ex = FT.top_exact(t)
    assert ex == pytest.approx(1 - 0.95 ** 18, abs=1e-15)
    assert (FT.rare_event(FT.cut_sets(t), q) - ex) / ex == pytest.approx(0.493, abs=5e-4)


def test_importance_measures():
    t = _cmd_link()
    imp = {d["event"]: d for d in FT.importance(t)}
    Q = FT.top_exact(t)
    for e, d in imp.items():
        assert d["birnbaum"] == pytest.approx(FT.top_exact(t, {**t.q, e: 1.0}) - FT.top_exact(t, {**t.q, e: 0.0}))
        assert 0.0 <= d["fv"] <= 1.0 and d["raw"] >= 1.0
    # rare-event FV of XP by hand: (qx^2 + qx sw) / Q
    assert imp["XP"]["fv_rare"] == pytest.approx((0.05 * 0.05 + 0.05 * 0.1) / Q, rel=1e-12)


def test_rbd_fault_tree_equivalence():
    """Static tree of an RBD equals 1 - R of the same RBD with spares hot."""
    spec = {"name": "sys", "type": "series", "blocks": [
        {"name": "a", "fit": 5000, "one_shot": 0.99},
        {"name": "w", "type": "k_of_n", "k": 2, "n": 4, "fit": 9000},
        {"name": "p", "type": "parallel", "n": 2, "fit": 8000, "beta": 0.1},
        {"name": "g", "type": "k_of_n", "k": 1, "blocks": [{"name": "b", "fit": 7000}, {"name": "c", "fit": 3000}]}]}
    root = RB.build(spec)
    ft = FT.from_rbd(root, T3Y)
    assert FT.top_exact(ft) == pytest.approx(1 - RB.R(root, T3Y), abs=1e-12)
    # standby: static (hot) tree is conservative against the cold-spare RBD
    sb = RB.build({"name": "s", "type": "standby", "n": 2, "fit": 9000, "dormant_ratio": 0.1, "coverage": 0.9})
    hot = RB.build({"name": "h", "type": "parallel", "n": 2, "fit": 9000})
    ft2 = FT.from_rbd(sb, T3Y)
    lam_t = 9000e-9 * 26298
    q = 1 - math.exp(-lam_t)
    assert FT.top_exact(ft2) == pytest.approx(q * (1 - (1 - q) * 0.9), abs=1e-15)
    assert FT.top_exact(ft2) > 1 - RB.R(sb, T3Y)
    assert FT.top_exact(FT.from_rbd(hot, T3Y)) == pytest.approx(q * q, abs=1e-15)


@pytest.mark.parametrize("gates, q, msg", [
    ({"TOP": ("or", ["X"])}, {}, "neither a gate"),
    ({"TOP": ("nand", ["A"])}, {"A": 0.1}, "type must be"),
    ({"TOP": ("vote", ["A"], 3)}, {"A": 0.1}, "1 <= k"),
    ({"TOP": ("or", ["G"]), "G": ("and", ["TOP"])}, {}, "cycle"),
    ({"TOP": ("or", ["A"])}, {"A": 1.5}, "outside"),
])
def test_tree_errors(gates, q, msg):
    t = FT.FaultTree({k: FT.Gate(v[0], v[1], v[2] if len(v) > 2 else 1) for k, v in gates.items()}, q)
    with pytest.raises(FT.FTAError, match=msg):
        t.check()
