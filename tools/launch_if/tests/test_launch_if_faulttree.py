"""Fault trees: minimal cut sets by two routes, inhibit counts, NUREG-0492 benchmark."""
import itertools
import random

import pytest
import yaml

from launch_if_testutil import EXAMPLES
from c2o_launch_if.faulttree import (FaultTree, TreeError, analyse, min_cut_sets,
                                     min_cut_sets_exhaustive)

TANK = {"top": "E1", "gates": {"E1": {"or": ["T", "E2"]}, "E2": {"or": ["K2", "E3"]},
                               "E3": {"and": ["S", "E4"]}, "E4": {"or": ["S1", "E5"]},
                               "E5": {"or": ["K1", "R"]}}}


def _sets(cuts):
    return {frozenset(c) for c in cuts}


def test_nureg0492_pressure_tank():
    """NUREG-0492 p. VIII-12: K2, T, S.S1, S.K1, S.R."""
    t = FaultTree.from_dict(TANK, "tank")
    want = {frozenset({"T"}), frozenset({"K2"}), frozenset({"S", "S1"}), frozenset({"S", "K1"}),
            frozenset({"S", "R"})}
    assert _sets(min_cut_sets(t)) == want
    assert _sets(min_cut_sets_exhaustive(t)) == want


def test_eosat1_paths_two_routes():
    doc = yaml.safe_load((EXAMPLES / "eosat1_inhibits.yaml").read_text(encoding="utf-8"))
    for name, p in doc["paths"].items():
        t = FaultTree.from_dict(p, name)
        assert _sets(min_cut_sets(t)) == _sets(min_cut_sets_exhaustive(t)), name
        nc = set(p.get("not_credited", []))
        assert _sets(min_cut_sets(t, nc)) == _sets(min_cut_sets_exhaustive(t, nc)), name


def _random_tree(rng, events, depth):
    if depth == 0 or rng.random() < 0.3:
        return rng.choice(events)
    op = rng.choice(["and", "or", "k_of_n"])
    kids = [_random_tree(rng, events, depth - 1) for _ in range(rng.randint(2, 4))]
    if op == "k_of_n":
        return {"k_of_n": [rng.randint(1, len(kids)), kids]}
    return {op: kids}


def test_random_trees_two_routes():
    rng = random.Random(20261204)                  # fixed seed (principle 12)
    events = [f"E{i}" for i in range(9)]
    for i in range(150):
        top = _random_tree(rng, events, 4)
        if isinstance(top, str):
            top = {"or": [top]}
        t = FaultTree.from_dict({"top": top}, f"r{i}")
        assert _sets(min_cut_sets(t)) == _sets(min_cut_sets_exhaustive(t)), top


def test_cut_sets_are_minimal_and_complete():
    """Every minimal cut set causes the top event and no proper subset does."""
    t = FaultTree.from_dict(TANK, "tank")
    for c in min_cut_sets(t):
        assert t.occurs(c)
        for k in range(len(c)):
            for sub in itertools.combinations(sorted(c), k):
                assert not t.occurs(set(sub))


def test_inhibit_count_and_errors():
    t = FaultTree.from_dict({"top": {"and": [{"or": [{"and": ["A", "B", "C"]}, "L"]}, "SW"]}}, "x")
    r = analyse(t, ["SW"])
    assert (r.min_order, r.inhibit_count, r.fault_tolerance) == (2, 1, 0)
    with pytest.raises(TreeError, match="unknown events"):
        analyse(t, ["NOPE"])
    with pytest.raises(TreeError, match="refers to itself"):
        FaultTree.from_dict({"top": "g", "gates": {"g": {"or": ["A", "g"]}}}, "loop")
    with pytest.raises(TreeError, match="a gate is one of"):
        FaultTree.from_dict({"top": {"xor": ["A", "B"]}}, "bad")
