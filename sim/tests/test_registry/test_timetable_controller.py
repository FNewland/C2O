"""Timetable arithmetic (summer time on 14 March 2027, the two no-class Mondays) and the
controller's decisions with a fake clock."""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

from c2o_registry import controller as c, timetable as tt, tz

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = json.loads((ROOT / "shared" / "registry_fixture.json").read_text(encoding="utf-8"))
SCHEDULE = ROOT / "design" / "docs" / "orbit_north" / "winter2027" / "schedule.yaml"
Z = tz.zone("America/Toronto")
U = lambda s: tz.parse(s)  # noqa: E731
PS = tt.placed(FIXTURE["timetable"]["slots"], Z)


def _slot(id_, d, a="17:30", b="20:30", kind="class", **kw):
    s = {"id": id_, "date": d, "start": a, "end": b, "kind": kind, "class": "c1", **kw}
    return tt.normalise(s)


# ── time zone ──────────────────────────────────────────────────────────

def test_class_time_stays_1730_across_the_change_to_summer_time():
    before = tz.local("2027-03-08", "17:30", Z)
    after = tz.local("2027-03-15", "17:30", Z)
    assert tz.utc_iso(before) == "2027-03-08T22:30:00Z"     # EST, UTC-5
    assert tz.utc_iso(after) == "2027-03-15T21:30:00Z"      # EDT, UTC-4
    assert after.astimezone(timezone.utc) - before.astimezone(timezone.utc) == timedelta(days=7) - timedelta(hours=1)


def test_builtin_rule_matches_the_time_zone_database():
    builtin = tz._BUILTIN
    for d in ("2027-01-11", "2027-03-13", "2027-03-14", "2027-03-15", "2027-11-06", "2027-11-07", "2027-11-08"):
        for hm in ("00:30", "01:30", "02:30", "03:30", "17:30"):
            a, b = tz.local(d, hm, Z), tz.local(d, hm, builtin)
            assert a.astimezone(timezone.utc) == b.astimezone(timezone.utc), (d, hm)
    for h in range(0, 48):
        t = datetime(2027, 3, 14, 0, tzinfo=timezone.utc) + timedelta(hours=h)
        assert t.astimezone(builtin).utcoffset() == t.astimezone(Z).utcoffset()


def test_skipped_hour_moves_forward():
    assert tz.local("2027-03-14", "02:30", Z).strftime("%H:%M") == "03:30"


# ── slots ──────────────────────────────────────────────────────────────

def test_fixture_mondays_skip_reading_week_and_easter():
    mondays = sorted({s["date"] for s in FIXTURE["timetable"]["slots"] if s["id"].endswith("-class")})
    assert len(mondays) == 12
    assert "2027-02-15" not in mondays and "2027-03-29" not in mondays
    assert all(date.fromisoformat(d).weekday() == 0 for d in mondays)
    assert tt.check_all(FIXTURE["timetable"]["slots"], Z, classes={"orbit-north-2027w": {}})


def test_weekly_copy_keeps_wall_clock_time_across_dst():
    src = [_slot("w08", "2027-03-08"), _slot("lab-w08", "2027-03-10", "18:00", "20:00", "open-lab")]
    new = tt.copy_week(src, date(2027, 3, 8), [date(2027, 3, 15), date(2027, 3, 22)])
    assert [(s["date"], s["start"]) for s in new] == [("2027-03-15", "17:30"), ("2027-03-17", "18:00"),
                                                      ("2027-03-22", "17:30"), ("2027-03-24", "18:00")]
    assert len({s["id"] for s in src + new}) == 6
    p = tt.place(new[0], Z)
    assert tz.utc_iso(p.start) == "2027-03-15T21:30:00Z"


def test_bad_slots_and_overlapping_simulator_slots_are_refused():
    with pytest.raises(tt.SlotError):
        tt.normalise({"id": "x", "date": "2027-01-11", "start": "20:30", "end": "17:30", "kind": "class", "class": "c"})
    with pytest.raises(tt.SlotError):
        tt.normalise({"id": "x", "date": "2027-01-11", "start": "17:30", "end": "20:30", "kind": "class",
                      "class": "c", "runs": ["sim"]})
    with pytest.raises(tt.SlotError):
        tt.normalise({"id": "x", "date": "2027-01-11", "start": "17:30", "end": "20:30", "kind": "sim",
                      "class": "c", "sim": {"on_console": "grey", "observing": "grey"}})
    a = _slot("a", "2027-03-22", kind="sim")
    b = _slot("b", "2027-03-22", "19:00", "21:00", kind="sim")
    with pytest.raises(tt.SlotError) as e:
        tt.check_all([a, b], Z)
    assert e.value.code == "overlap"
    # a draft does not take the simulator
    tt.check_all([a, dict(b, draft=True)], Z)


def test_import_from_wp1_schedule():
    if not SCHEDULE.is_file():
        pytest.skip("WP1 schedule.yaml not present")
    doc = yaml.safe_load(SCHEDULE.read_text(encoding="utf-8"))
    slots = tt.check_all(tt.from_schedule(doc), Z)
    by = {s["id"]: s for s in slots}
    assert len([s for s in slots if s["id"].endswith("-class")]) == 12
    assert by["w10-class"]["sim"]["on_console"] == "garnet" and by["w10-class"]["sim"]["observing"] == "grey"
    assert by["w10-class"]["audience"] == "class"
    assert all(s.get("draft") for s in slots if "Proposed" in s.get("note", ""))
    assert any(s.get("draft") for s in slots)
    assert by["w08-class"]["sim"]["also"]


# ── controller ─────────────────────────────────────────────────────────

ALL_OFF = {"ground": "TERMINATED", "sim": "TERMINATED", "voice": "TERMINATED"}
ALL_ON = {"ground": "RUNNING", "sim": "RUNNING", "voice": "RUNNING"}


def test_windows_have_lead_and_grace_and_merge_close_slots():
    slots = [_slot("a", "2027-01-20", "17:30", "19:30", "open-lab"), _slot("b", "2027-01-20", "19:50", "21:00", "open-lab"),
             _slot("c", "2027-01-20", "22:00", "22:30", "open-lab")]
    w = c.windows(tt.placed(slots, Z), "ground")
    assert [(a.astimezone(Z).strftime("%H:%M"), b.astimezone(Z).strftime("%H:%M")) for a, b in w] == [
        ("17:15", "21:10"), ("21:45", "22:40")]
    assert c.windows(tt.placed(slots, Z), "sim") == []


@pytest.mark.parametrize("at,want,actions", [
    ("2027-03-22T21:10:00Z", "off", []),                                              # 17:10: before the lead
    ("2027-03-22T21:16:00Z", "on", [["ground", "start"], ["sim", "start"], ["voice", "start"]]),
    ("2027-03-23T00:35:00Z", "on", []),                                               # 20:35: grace
])
def test_week_10_start_and_grace(at, want, actions):
    actual = ALL_ON if want == "on" and not actions else ALL_OFF
    d = c.decide(PS, U(at), {}, actual)
    assert d["wanted"]["sim"] == want and d["actions"] == actions


def test_stop_after_the_grace_period_and_idempotence():
    d = c.decide(PS, U("2027-03-23T00:41:00Z"), {}, ALL_ON)
    assert d["wanted"] == {"ground": "off", "sim": "off", "voice": "off"}
    assert sorted(a[0] for a in d["actions"]) == ["ground", "sim", "voice"]
    again = c.decide(PS, U("2027-03-23T00:46:00Z"), {}, ALL_OFF)
    assert again["actions"] == []


def test_design_class_needs_only_the_ground_vm():
    d = c.decide(PS, U("2027-01-11T23:00:00Z"), {}, ALL_OFF)
    assert d["wanted"] == {"ground": "on", "sim": "off", "voice": "off"}
    assert d["actions"] == [["ground", "start"]]


def test_running_session_holds_the_stop_with_a_warning_then_gives_up():
    ctl = {"session": {"running": True, "at": "2027-03-22T21:30:00Z"}}
    d = c.decide(PS, U("2027-03-23T00:50:00Z"), ctl, ALL_ON)
    assert d["actions"] == [] and {w["code"] for w in d["warnings"]} == {"held-session"}
    late = c.decide(PS, U("2027-03-23T01:45:00Z"), ctl, ALL_ON)
    assert {a[1] for a in late["actions"]} == {"stop"} and any(w["code"] == "hold-expired" for w in late["warnings"])
    stale = {"session": {"running": True, "at": "2027-03-21T12:00:00Z"}}     # marked long ago: ignored
    assert c.decide(PS, U("2027-03-23T00:50:00Z"), stale, ALL_ON)["actions"]


def test_warning_before_the_planned_stop():
    d = c.decide(PS, U("2027-03-23T00:30:00Z"), {}, ALL_ON)
    assert any(w["code"] == "stopping-soon" for w in d["warnings"])


def test_overrides_up_down_extend_pause_and_laptop_simulator():
    at = U("2027-01-12T15:00:00Z")                                   # Tuesday: no slot
    up = {"up": {"until": "2027-01-12T18:00:00Z", "sim": True}}
    assert c.decide(PS, at, up, ALL_OFF)["wanted"] == {"ground": "on", "sim": "on", "voice": "on"}
    assert c.decide(PS, at, up, ALL_OFF, sim_mode="laptop")["wanted"]["sim"] == "off"
    during = U("2027-03-22T22:00:00Z")
    down = {"down": {"until": "2027-03-23T00:40:00Z"}}
    d = c.decide(PS, during, down, ALL_ON)
    assert d["reason"] == "down" and len(d["actions"]) == 3
    sim_only = {"down": {"until": "2027-03-23T00:40:00Z", "vms": ["sim"]}}
    assert c.decide(PS, during, sim_only, ALL_ON)["wanted"] == {"ground": "on", "sim": "off", "voice": "on"}
    ext = {"extend": {"until": "2027-03-23T01:10:00Z", "vms": ["ground", "sim", "voice"]}}
    assert c.decide(PS, U("2027-03-23T00:55:00Z"), ext, ALL_ON)["actions"] == []
    assert c.decide(PS, U("2027-03-23T01:11:00Z"), ext, ALL_ON)["actions"]
    paused = c.decide(PS, U("2027-03-23T02:00:00Z"), {"paused": True}, ALL_ON)
    assert paused["actions"] == [] and paused["paused"]


def test_merge_control_keeps_each_writers_fields():
    m = c.merge_control({"extend": {"until": "x"}, "session": {"running": True}, "up": {"until": "evil"}},
                        {"down": {"until": "y"}, "paused": True, "extend": {"until": "evil"}})
    assert m == {"extend": {"until": "x"}, "session": {"running": True}, "down": {"until": "y"}, "paused": True}


def test_drafts_do_not_start_anything():
    draft = [_slot("p", "2027-03-31", kind="sim", draft=True)]
    assert c.decide(tt.placed(draft, Z), U("2027-03-31T22:00:00Z"), {}, ALL_OFF)["actions"] == []


def test_vm_that_does_not_exist_is_left_alone():
    d = c.decide(PS, U("2027-03-22T22:00:00Z"), {}, {"ground": "RUNNING", "sim": "RUNNING", "voice": "NONE"})
    assert d["actions"] == []


def test_plan_reports_next_start_and_stop():
    p = c.plan(PS, U("2027-01-12T15:00:00Z"), {})
    assert tz.utc_iso(p["next_on_at"]) == "2027-01-18T22:15:00Z"
    p2 = c.plan(PS, U("2027-01-18T23:00:00Z"), {})
    assert tz.utc_iso(p2["ground_off_at"]) == "2027-01-19T01:40:00Z"


def test_cost_estimate_for_the_winter_timetable():
    est = c.cost_estimate(PS)
    months = {m["month"]: m for m in est["months"]}
    assert set(months) == {"2027-01", "2027-02", "2027-03", "2027-04"}
    assert months["2027-01"]["hours"]["sim"] == 0
    assert months["2027-03"]["hours"]["sim"] > 20
    assert 200 < est["total_cad"] < 320                      # fixed costs dominate
    assert sum(m["vms_cad"] for m in est["months"]) < 20     # VM time for the whole term


def test_asleep_page_is_plain_bilingual_and_names_the_next_session():
    nxt = c.next_public_slot(PS, U("2027-01-12T15:00:00Z"))
    page = c.asleep_html(nxt, site="c2o.live", contact="franz.newland@gmail.com")
    assert "<script" not in page and "style=" not in page
    assert "Monday 18 January, 17:30 to 20:30" in page and "lundi 18 janvier, de 17 h 30 à 20 h 30" in page
    assert page.count("mailto:franz.newland@gmail.com") == 2 and 'href="https://c2o.live/"' in page
    assert "Instructor" not in page                           # no slot titles, no names
    assert "No session is planned" in c.asleep_html(None, site="c2o.live", contact="x@y.z")
