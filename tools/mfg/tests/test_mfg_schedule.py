"""Calendar and CPM: published PERT example, V1's AIT network, random networks by two routes."""
from datetime import date, timedelta

import numpy as np
import pytest

from c2o_mfg.cases import run_schedule
from c2o_mfg.schedule import Activity, Calendar, cpm, lay_back, longest_path
from mfg_testutil import BENCH, EXAMPLES


def test_wikipedia_pert_example():
    r = run_schedule(BENCH / "cases" / "wikipedia_pert_example.yaml")
    assert r.data["critical"] == ["A", "C", "E", "G"]
    assert r.data["duration"] == pytest.approx(19.51, abs=0.02)        # as printed (rounded te values)
    assert r.data["duration"] == pytest.approx(4 + 3 * 31 / 6, abs=1e-12)


def test_v1_ait_network(repo):
    r = run_schedule(EXAMPLES / "eosat1_ait_schedule.yaml")
    assert r.passed and r.data["duration"] == 85
    # V1 NUMBERS C4.10: A02 A03 A06-A17 A19 A20 A21 (17 activities); A18 has float
    crit = r.data["critical"]
    assert len(crit) == 17 and "A18" not in crit and "A01" not in crit
    assert r.data["activities"]["A18"]["tf"] > 0
    # laid back from AR 2026-05-11 with 20 % margin (17 working days, V1 C4.14 102 d)
    assert r.data["margin_wd"] == 17
    cal = Calendar.parse({"holidays": ["2025-12-25", "2025-12-26", "2026-01-01", "2026-04-03", "2026-05-18"]})
    start, finish = date.fromisoformat(r.data["start"]), date.fromisoformat(r.data["finish"])
    assert cal.between(start, finish) == 85
    assert cal.between(finish, date(2026, 5, 11)) == 17


def test_cpm_equals_path_enumeration_on_random_networks():
    rng = np.random.default_rng(20261204)
    for _ in range(40):
        n = int(rng.integers(3, 12))
        acts = []
        for i in range(n):
            pred = [f"T{j}" for j in range(i) if rng.random() < 0.3]
            acts.append(Activity(f"T{i}", "", float(rng.integers(1, 10)), pred))
        c = cpm(acts)
        L, path = longest_path(acts)
        assert c.T == pytest.approx(L)
        assert set(path) <= set(c.critical)
        assert all(abs(c.ls[a] - c.es[a] - c.tf[a]) < 1e-12 and c.tf[a] >= -1e-12 for a in c.tf)


def test_calendar_inverse_and_weekends():
    cal = Calendar()
    d0 = date(2026, 1, 2)                                   # a Friday
    assert cal.add(d0, 1) == date(2026, 1, 5)
    for n in (0, 1, 7, 33, -5, -40):
        assert cal.between(d0, cal.add(d0, n)) == n
    assert cal.add(cal.add(d0, 10), -10) == d0


def test_lay_back_anchor():
    acts = [Activity("a", "", 5), Activity("b", "", 3, ["a"])]
    cal = Calendar()
    p = lay_back(acts, "M", date(2026, 3, 6), cal, margin_wd=2)
    assert p.finish == date(2026, 3, 4) and cal.between(p.start, p.finish) == 8
    assert p.start_of("b") == cal.add(p.start, 5)
    assert p.start + timedelta(days=0) == p.start_of("a")
