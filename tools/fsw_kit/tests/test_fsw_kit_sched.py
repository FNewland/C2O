"""Schedulability: utilisation tests, RTA, blocking, sensitivity, simulation as second route."""
import math
from fractions import Fraction

import pytest

from c2o_fsw_kit import sched
from c2o_fsw_kit.sched import CriticalSection, Task

E3 = [Task("RG-A", 0.5, 0.070), Task("RG-1", 1.0, 0.120), Task("RG-S", 10.0, 0.300)]
SETS = {
    "bw_c": [Task("a", 80, 40), Task("b", 40, 10), Task("c", 20, 5)],
    "bw_d": [Task("a", 7, 3), Task("b", 12, 3), Task("c", 20, 5)],
    "p3_1": [Task("t1", 20, 4), Task("t2", 50, 10), Task("t3", 100, 25), Task("t4", 200, 30)],
    "e3": E3,
    "wiki3": [Task("P1", 32, 7), Task("P2", 5, 2), Task("P3", 10, 2)],
}


def test_ll_bound_limits():
    assert sched.ll_bound(1) == pytest.approx(1.0)
    assert sched.ll_bound(2) == pytest.approx(2 * (math.sqrt(2) - 1), rel=1e-12)
    assert sched.ll_bound(3) == pytest.approx(0.7798, abs=5e-5)
    assert sched.ll_bound(1000) == pytest.approx(math.log(2), abs=1e-3)
    assert sched.ll_bound(10 ** 6) == pytest.approx(math.log(2), abs=1e-6)
    with pytest.raises(sched.SchedError):
        sched.ll_bound(0)


@pytest.mark.parametrize("name", sorted(SETS))
def test_rta_equals_simulation(name):
    ts = SETS[name]
    rs = sched.rta(ts)
    sim = sched.simulate(ts)
    for r in rs:
        assert r.schedulable
        assert r.response == pytest.approx(sim.worst_response[r.name], abs=1e-12)
    assert sum(sim.misses.values()) == 0
    assert sim.busy_fraction == pytest.approx(sched.utilisation(ts), abs=1e-12)


def test_book_e3_numbers():
    rs = {r.name: r.response for r in sched.rta(E3)}
    assert rs == pytest.approx({"RG-A": 0.070, "RG-1": 0.190, "RG-S": 0.490}, abs=1e-12)
    ut = sched.utilisation_tests(E3)
    assert ut.u == pytest.approx(0.29) and ut.ll_pass and ut.harmonic and ut.hyperbolic_pass
    assert sched.hyperperiod(E3) == pytest.approx(10.0)


def test_iteration_sequences():
    r = sched.rta(SETS["bw_d"])
    assert r[2].iterations == [5, 11, 14, 17, 20]          # Burns-Wellings slides: 5, 11, 14, 17, 20, 20
    assert r[1].iterations == [3, 6]
    ch = [Task("t1", 5, 2, 4, blocking=2), Task("t2", 12, 3, 12, blocking=2), Task("t3", 24, 8, 24)]
    r = sched.rta(ch, order="dm")
    assert [x.response for x in r] == [4, 9, 24]
    assert r[1].iterations == [5, 7, 9] and r[2].iterations == [8, 15, 20, 22, 24]   # Chalmers L14 iterations


def test_deadline_miss_and_simulation_agree():
    ts = [Task("a", 4, 2), Task("b", 6, 3)]                # U = 1.0, not harmonic: b misses
    r = sched.rta(ts)
    assert r[0].schedulable and not r[1].schedulable and r[1].response is None
    sim = sched.simulate(ts)
    assert sim.misses["b"] > 0 and sim.worst_response["b"] > 6
    assert not sched.schedulable(ts)


def test_breakdown_two_routes():
    for ts in (E3, SETS["bw_d"], SETS["p3_1"]):
        k = sched.breakdown_factor(ts)
        lo, hi = 0.0, 50.0                                   # bisection on the exact RTA
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if sched.schedulable(sched.scaled(ts, mid)) else (lo, mid)
        assert k == pytest.approx(lo, abs=1e-6)
    k = sched.breakdown_factor(E3)
    assert k == pytest.approx(1 / 0.29) and sched.utilisation(E3) * k == pytest.approx(1.0)
    assert sched.schedulable(sched.scaled(E3, Fraction(100, 29)))          # harmonic: U = 1 schedulable
    assert not sched.schedulable(sched.scaled(E3, 1 / 0.29 + 1e-6))


def test_max_wcet_two_routes():
    assert sched.max_wcet(E3, "RG-A", ["RG-1"]) == pytest.approx(0.440)
    assert sched.max_wcet(E3, "RG-A", ["RG-S"]) == pytest.approx(0.425)
    assert sched.max_wcet(E3, "RG-A") == pytest.approx(0.425)
    # second route: 1 ms search with the RTA, as ch03_rta.py does
    for keep, want in ((["RG-1"], 440), (["RG-S"], 425)):
        c = 70
        while True:
            ts = [Task("RG-A", 0.5, (c + 1) / 1000), E3[1], E3[2]]
            if not all(r.schedulable for r in sched.rta(ts) if r.name in keep):
                break
            c += 1
        assert c == want
    assert (1000 - 120) // 2 == 440                          # closed form of the book


def test_scaling_p3_5():
    k = 84 / (100 * 0.29)
    rs = [round(r.response * 1e3, 1) for r in sched.rta(sched.scaled(E3, k))]
    assert rs == [202.8, 753.1, 3881.4]


def test_watchdog_we3_2():
    r1 = sched.rta(E3)[1].response
    kick = sched.watchdog_kick_interval(1.0, r1, 0.060)
    assert kick == pytest.approx(1.130)
    assert sched.watchdog_kick_interval(1.0, r1, 0.120) == pytest.approx(1.070)
    assert sched.missed_kicks_tolerated(30.0, kick) == 25
    assert sched.missed_kicks_tolerated(0.5, 0.140) == 2          # P3.6: 500 ms / 140 ms = 3.57


def test_blocking_terms():
    ts = [Task("H", 50, 4, 10, priority=3), Task("M", 100, 25, priority=2), Task("L", 200, 9, priority=1)]
    cs = [CriticalSection("H", "m", 2), CriticalSection("L", "m", 6)]
    assert sched.blocking_terms(ts, cs, "pcp", "given") == {"H": 6, "M": 6, "L": 0}
    assert sched.blocking_terms(ts, cs, "pip", "given") == {"H": 6, "M": 6, "L": 0}
    assert sched.blocking_terms(ts, cs, "none", "given") == {"H": 0, "M": 0, "L": 0}
    # PIP sums over tasks / resources; PCP takes one section
    ts4 = [Task("A", 10, 1, priority=4), Task("B", 20, 1, priority=3), Task("C", 40, 1, priority=2),
           Task("D", 80, 1, priority=1)]
    cs4 = [CriticalSection("A", "r1", 1), CriticalSection("A", "r2", 1),
           CriticalSection("C", "r1", 3), CriticalSection("D", "r2", 2)]
    assert sched.blocking_terms(ts4, cs4, "pcp", "given")["A"] == 3
    assert sched.blocking_terms(ts4, cs4, "pip", "given")["A"] == 5
    with pytest.raises(sched.SchedError):
        sched.blocking_terms(ts4, [CriticalSection("X", "r", 1)], "pcp", "given")
    with pytest.raises(sched.SchedError):
        sched.blocking_terms(ts4, cs4, "srp", "given")


def test_errors_and_orders():
    with pytest.raises(sched.SchedError):
        Task("x", 0, 1)
    with pytest.raises(sched.SchedError):
        sched.rta([Task("x", 1, 0.1, 2)])                   # D > T
    with pytest.raises(sched.SchedError):
        sched.order_tasks([Task("x", 1, 0.1)], "given")
    with pytest.raises(sched.SchedError):
        sched.order_tasks([Task("x", 1, 0.1)], "edf")
    dm = sched.order_tasks([Task("a", 10, 1, 9), Task("b", 8, 1, 8)], "dm")
    assert [t.name for t in dm] == ["b", "a"]
    assert sched.frac(0.07) == Fraction(7, 100)
    with pytest.raises(sched.SchedError):
        sched.max_wcet(E3, "nope")
    with pytest.raises(sched.SchedError):
        sched.max_wcet(E3, "RG-S", ["RG-A"])


def test_offsets_simulation():
    ts = [Task("a", 10, 2, offset=1), Task("b", 10, 3)]
    sim = sched.simulate(ts)
    assert sim.worst_response == {"a": 2, "b": 5}      # a (listed first) pre-empts b at 1
    assert sim.segments[0] == (0.0, 1.0, "b")
