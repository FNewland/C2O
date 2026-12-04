"""Priority inversion simulator: book numbers, closed forms and the blocking bound."""
import pytest

from c2o_fsw_kit import inversion as inv
from c2o_fsw_kit import sched


def jobs(m_cpu=25.0, h_release=2.0):
    return [inv.Job("H", 3, h_release, [("cpu", 1.0), ("cs", "mutex", 2.0), ("cpu", 1.0)], 10.0),
            inv.Job("M", 2, 3.0, [("cpu", m_cpu)]),
            inv.Job("L", 1, 0.0, [("cpu", 1.0), ("cs", "mutex", 6.0), ("cpu", 2.0)])]


def test_book_numbers():
    r = inv.compare(jobs())
    assert r["none"].response == {"H": 34.0, "M": 25.0, "L": 38.0}
    assert r["pip"].response == {"H": 9.0, "M": 33.0, "L": 38.0}
    assert r["ipcp"].response == {"H": 9.0, "M": 33.0, "L": 38.0}
    assert r["none"].deadline_met["H"] is False and r["pip"].deadline_met["H"] is True
    p38 = inv.compare(jobs(m_cpu=50.0), ("none", "pip"))
    assert p38["none"].response["H"] == 59.0 and p38["pip"].response["H"] == 9.0     # P3.8


def test_closed_forms():
    # L entered its 6 ms section at 1 ms; H arrives at 2 ms: 5 ms of section left.
    c_h, rest = 4.0, 6.0 - (2.0 - 1.0)
    for m_cpu in (5.0, 25.0, 50.0):
        r = inv.compare(jobs(m_cpu))
        assert r["pip"].response["H"] == c_h + rest                 # M never delays H
        assert r["ipcp"].response["H"] == c_h + rest
        assert r["none"].response["H"] == c_h + rest + m_cpu        # M runs inside the inversion
        assert r["pip"].blocked_time["H"] == rest


def test_bound_is_tight_at_worst_phasing():
    # H released just after L locks (1 ms): blocked for almost the whole 6 ms section = the PIP bound
    r = inv.simulate_jobs(jobs(h_release=1.0 + 1e-6), "pip")
    ts = [sched.Task("H", 50, 4, 10, priority=3), sched.Task("M", 100, 25, priority=2),
          sched.Task("L", 200, 9, priority=1)]
    b = sched.blocking_terms(ts, [sched.CriticalSection("H", "mutex", 2), sched.CriticalSection("L", "mutex", 6)],
                             "pip", "given")
    assert b["H"] == 6.0
    assert r.response["H"] == pytest.approx(4.0 + b["H"] - 1e-6, abs=1e-12)
    for h_rel in (1.0, 1.5, 2.0, 4.0, 6.5):
        assert inv.simulate_jobs(jobs(h_release=h_rel), "pip").response["H"] <= 4.0 + b["H"]


def test_inheritance_takes_the_highest_waiter():
    # L holds m; H and W both wait on it; X (between L and both) needs no mutex
    js = [inv.Job("H", 4, 1.0, [("cs", "m", 1.0)]),
          inv.Job("W", 3, 1.0, [("cs", "m", 1.0)]),
          inv.Job("X", 2, 1.0, [("cpu", 20.0)]),
          inv.Job("L", 1, 0.0, [("cs", "m", 3.0)])]
    pip = inv.simulate_jobs(js, "pip")
    none = inv.simulate_jobs(js, "none")
    assert pip.response["H"] == 3.0          # rest of L's section (2) + own 1
    assert pip.response["W"] == 4.0
    assert none.response["H"] == 23.0        # X runs 20 ms inside the inversion
    ipcp = inv.simulate_jobs(js, "ipcp")
    assert ipcp.response["H"] == 3.0


def test_errors():
    with pytest.raises(inv.InversionError):
        inv.simulate_jobs(jobs(), "srp")
    with pytest.raises(inv.InversionError):
        inv.simulate_jobs([inv.Job("a", 1, 0, [("io", 1.0)])])
    with pytest.raises(inv.InversionError):
        inv.simulate_jobs([inv.Job("a", 1, 0, [("cpu", 0.0)])])
    with pytest.raises(inv.InversionError):
        inv.simulate_jobs([inv.Job("a", 1, 0, [("cpu", 1.0)]), inv.Job("a", 2, 0, [("cpu", 1.0)])])
    with pytest.raises(inv.InversionError):
        inv.simulate_jobs([inv.Job("a", 1, 0, [])])
    r = inv.simulate_jobs([inv.Job("a", 1, 5.0, [("cpu", 1.0)])])
    assert r.response["a"] == 1.0 and r.finish["a"] == 6.0 and r.as_dict()["protocol"] == "pip"
