"""Routing: Dijkstra against brute force, closed-form routes, bounds."""
import itertools
import math
import random

import numpy as np
import pytest

from c2o_harness.routing import Trunk, route


def brute_force(nodes, edges, a, b):
    """Shortest path by enumerating every simple path (independent route)."""
    adj = {n: set() for n in nodes}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    best = math.inf

    def walk(u, seen, d):
        nonlocal best
        if d >= best:
            return
        if u == b:
            best = d
            return
        for v in adj[u]:
            if v not in seen:
                walk(v, seen | {v}, d + float(np.linalg.norm(nodes[u] - nodes[v])))
    walk(a, {a}, 0.0)
    return best


@pytest.mark.parametrize("seed", range(6))
def test_dijkstra_equals_brute_force(seed):
    rng = random.Random(seed)
    nodes = {f"N{i}": np.array([rng.uniform(-.1, .1) for _ in range(3)]) for i in range(8)}
    names = sorted(nodes)
    edges = [(names[i], names[i + 1]) for i in range(7)]          # connected chain ...
    edges += [tuple(rng.sample(names, 2)) for _ in range(6)]       # ... plus shortcuts
    t = Trunk(nodes, edges)
    for a, b in itertools.combinations(names, 2):
        assert t.shortest(a, b)[0] == pytest.approx(brute_force(nodes, edges, a, b), rel=1e-12)


def test_l_shaped_trunk_by_hand():
    t = Trunk({"A": np.array([0, 0, 0.]), "B": np.array([0, 0, 0.2]), "C": np.array([0.1, 0, 0.2])},
              [("A", "B"), ("B", "C")])
    pa, pb = np.array([0.0, 0.03, -0.01]), np.array([0.12, 0.0, 0.2])
    r = route(t, pa, pb, service_loop_m=0.02, growth=0.10, twist=1.04)
    raw = (0.03 + 0.01) + (0.2 + 0.1) + 0.02 + 2 * 0.02
    assert r.raw_m == pytest.approx(raw)
    assert r.length_m == pytest.approx(raw * 1.10 * 1.04)
    assert r.edges == [("A", "B"), ("B", "C")]


def test_route_is_never_shorter_than_the_straight_line():
    rng = np.random.default_rng(3)
    t = Trunk({"A": np.zeros(3), "B": np.array([0, 0, .3]), "C": np.array([0, .2, .3])},
              [("A", "B"), ("B", "C")])
    for _ in range(200):
        pa, pb = rng.uniform(-.2, .2, 3), rng.uniform(-.2, .2, 3)
        assert route(t, pa, pb).length_m >= np.linalg.norm(pa - pb) - 1e-12


def test_bundle_counts_add_up(eosat1_run):
    h = eosat1_run.harness
    assert sum(h.edge_count.values()) == sum(len(c.route.edges) for c in h.conductors)
    for c in h.conductors:
        if c.route.edges:
            assert c.n_bundle == max(h.edge_count[e] for e in c.route.edges)
