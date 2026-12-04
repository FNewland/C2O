"""Contact layouts and pin allocation, checked by an independent geometric route."""
import math
import random

import pytest

from c2o_harness import connectors as cx

# MIL-DTL-83513 Micro-D insert: 1.27 mm contact pitch, 1.09 mm between rows, the narrow row
# offset by half a pitch. Built here from the dimensions, not from the package.
PITCH, ROW = 1.27e-3, 1.09e-3


def micro_d_coords(n):
    a = (n + 1) // 2
    pts = {i + 1: (i * PITCH, ROW) for i in range(a)}
    pts.update({a + j + 1: ((j + 0.5) * PITCH, 0.0) for j in range(n - a)})
    return pts


def geo_neighbours(n, p):
    c = micro_d_coords(n)
    return {q for q in c if q != p and math.dist(c[p], c[q]) < 1.3e-3}


@pytest.mark.parametrize("n", [9, 15, 21, 25, 31, 37, 51])
def test_index_neighbours_equal_geometric_neighbours(n):
    for p in range(1, n + 1):
        assert cx.neighbours("d_type", n, p) == geo_neighbours(n, p), (n, p)


def independent_check(al, requests):
    """Rules 2 and 3 and completeness, from geometry only."""
    n = al.size
    kind = {}
    for p, (net, rk) in al.pins.items():
        r = next(r for r in requests if r.net == net)
        role = rk.split("_")[0] if r.suffix else rk
        if r.power:
            kind[p] = r.power[role]
    for p, k in kind.items():
        for q in geo_neighbours(n, p):
            assert kind.get(q, k) == k, f"power and return touch at {p}/{q}"
    for p in range(1, n + 1):
        if p not in al.pins:
            continue
        nb = {kind.get(q) for q in geo_neighbours(n, p)}
        if p not in kind:
            assert not {"supply", "return"} <= nb, f"signal contact {p} between supply and return"
    for r in requests:
        got = [p for p, (net, _) in al.pins.items() if net == r.net]
        assert len(got) == len(r.roles) * r.multiplicity
        if r.pair:
            assert got[1] in geo_neighbours(n, got[0]) or got[0] in geo_neighbours(n, got[1])


def random_requests(rng, n_power, n_pairs):
    reqs = [cx.Request(f"P{i}", ["supply", "return"], {"supply": "supply", "return": "return"},
                       False, rng.choice([1, 1, 2]), rng.uniform(0.05, 2.0)) for i in range(n_power)]
    reqs += [cx.Request(f"S{i}", ["H", "L"], {}, True) for i in range(n_pairs)]
    return reqs


@pytest.mark.parametrize("seed", range(12))
def test_random_allocations_obey_the_rules(seed):
    rng = random.Random(seed)
    reqs = random_requests(rng, rng.randint(1, 6), rng.randint(0, 5))
    fam = cx.family("micro-d")
    al = cx.allocate_auto(reqs, fam, 0.10)
    assert al.ok, al.problems
    independent_check(al, reqs)
    assert al.spare >= math.ceil(0.10 * al.size - 1e-9)
    smaller = [s for s in fam.sizes if s < al.size]
    if smaller:      # auto-size picked the smallest size that works
        assert not cx.allocate(reqs, smaller[-1], "d_type", 0.10).ok


def test_keepouts_separate_supply_and_return():
    reqs = [cx.Request(f"P{i}", ["supply", "return"], {"supply": "supply", "return": "return"}, False, 1, 1.0)
            for i in range(4)]
    al = cx.allocate(reqs, 15, "d_type")
    assert al.ok
    kind = {p: v[1] for p, v in al.pins.items()}
    for p in range(1, 16):
        touch = {kind.get(q) for q in geo_neighbours(15, p)}
        if {"supply", "return"} <= touch:
            assert p in al.keepout and p not in al.pins
    one = cx.allocate(reqs[:1], 9, "d_type")
    sup = next(p for p, v in one.pins.items() if v[1] == "supply")
    ret = next(p for p, v in one.pins.items() if v[1] == "return")
    assert ret not in geo_neighbours(9, sup) and not (geo_neighbours(9, sup) & geo_neighbours(9, ret) & set(one.pins))


def test_contact_derating_and_voltage():
    md = cx.family("micro-d")
    assert md.contact_rating_A == 3.0 and md.dwv_V == 600.0
    assert cx.contact_current_A(md, "ecss")[0] == pytest.approx(1.5)
    assert cx.contact_current_A(md, "msfc", 1.53)[0] == pytest.approx(1.53)
    assert cx.contact_voltage_limit_V(md, "ecss")[0] == pytest.approx(150.0)


def test_coax_takes_one_conductor():
    one = cx.Request("RF", ["core"])
    assert cx.allocate([one], 1, "coax").ok
    assert not cx.allocate([one, cx.Request("RF2", ["core"])], 1, "coax").ok
