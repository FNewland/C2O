"""Procurement dates: relative-day arithmetic against calendar dates; example sheet."""
import datetime as dt

import pytest

from launch_if_testutil import EXAMPLES
from c2o_launch_if.cases import CaseError, run_case
from c2o_launch_if.procurement import (DateError, date_text, day_number, duration_days,
                                       order_day_by_dates, schedule)


def test_durations_and_dates():
    assert duration_days("16 week") == 112 and duration_days("6 month") == pytest.approx(182.64)
    assert duration_days("45 d") == 45 and duration_days("36 h") == 1.5
    with pytest.raises(DateError):
        duration_days(12)
    launch = dt.date(2028, 3, 15)
    assert day_number("L-60 d", None) == -60 and day_number("2028-01-15", launch) == -60
    assert date_text(-60, launch).startswith("2028-01-15")
    with pytest.raises(DateError):
        day_number("2028-01-15", None)


def test_order_by_two_routes():
    launch = dt.date(2028, 3, 15)
    for need_rel, lead, margin in [(-270, 112, 28), (-300, 364, 28), (-30, 7, 0)]:
        order, _, _ = schedule(need_rel, lead, margin, -540, 30)
        need = launch + dt.timedelta(days=need_rel)
        assert launch + dt.timedelta(days=order) == order_day_by_dates(need, lead, margin)


def test_example_sheet():
    r = run_case(EXAMPLES / "eosat1_procurement.yaml")
    assert not r.passed                           # the example is late on two lines on purpose
    assert sorted(r.data["late"]) == ["PL-IMAGER", "PROP-MOD"] and r.data["order_now"] == ["AOCS-SUITE"]
    assert r.data["total_mass_kg"] == pytest.approx(0.5 + 2 * 1.07 + 0.30 + 1.1 + 0.9 + 1.15 + 0.35)
    assert len(r.data["export_unclassified"]) == r.data["items"] == 9
    assert r.data["by_grade"]["automotive"] == 3


def test_unknown_grade_refused(tmp_path):
    p = tmp_path / "p.yaml"
    p.write_text("schema: c2o.launch_if.procurement/1\nas_of: L-100 d\nitems:\n"
                 "  - {id: A, lead_time: 4 week, need: L-10 d, grade: golden}\n", encoding="utf-8")
    with pytest.raises(CaseError, match="grade"):
        run_case(p)
