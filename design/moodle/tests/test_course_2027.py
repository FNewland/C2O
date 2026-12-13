"""Consistency of the winter 2027 Moodle course: WP1's schedule, the manifest and the server scripts.

    cd design/moodle && python3 -m pytest -q tests

The manifest is built in a subprocess against throw-away H5P packages (one tiny, valid package per
storyboard and language), so the tests need neither the rendered videos nor a Moodle server.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
import yaml

HERE = Path(__file__).resolve().parent
COURSE = HERE.parent / "course"
REPO = HERE.parents[2]
sys.path.insert(0, str(COURSE))
import c2o_schedule as CS  # noqa: E402

TZ = ZoneInfo("America/Toronto")
S = CS.load()
STORYBOARDS = {p.stem for p in (REPO / "video/storyboards").glob("*.yaml")}
PLACEHOLDER_EMAILS = {"name@c2o.live", "nom@c2o.live"}
# The instructor's own contact addresses: the one he asked the sites to give, and the university
# address the syllabus has always carried. No other address may appear.
INSTRUCTOR_EMAILS = {"franz.newland@gmail.com", "fnewland@uottawa.ca"}
ALLOWED_EMAILS = PLACEHOLDER_EMAILS | INSTRUCTOR_EMAILS | {x.strip() for x in os.environ.get("C2O_ALLOWED_EMAILS", "").split(",") if x.strip()}


def fake_package(path: Path, lang: str, wrong_lang: str | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("h5p.json", json.dumps({"language": wrong_lang or lang}))
        z.writestr("content/content.json", json.dumps(
            {"interactiveVideo": {"video": {"files": [{"path": f"videos/{path.stem}.mp4"}]}}}))
        z.writestr(f"content/videos/{path.stem}.mp4", b"video")


def build_manifest(tmp: Path, videos: Path, *args: str) -> tuple[int, dict | None, str]:
    out = tmp / "manifest.json"
    env = dict(os.environ, C2O_VIDEO_OUT=str(videos), C2O_COURSE_LAYOUT="term")
    env.pop("C2O_MANIFEST_DRY", None)
    r = subprocess.run([sys.executable, str(COURSE / "manifest.py"), "--out", str(out), *args],
                       cwd=COURSE, env=env, capture_output=True, text=True)
    m = json.loads(out.read_text(encoding="utf-8")) if r.returncode == 0 and out.exists() else None
    return r.returncode, m, r.stdout + r.stderr


@pytest.fixture(scope="module")
def videos(tmp_path_factory) -> Path:
    d = tmp_path_factory.mktemp("videos")
    for vid in STORYBOARDS:
        slug = vid.lower()
        for lang in ("en", "fr"):
            fake_package(d / slug / f"{slug}.{lang}.h5p", lang)
    return d


@pytest.fixture(scope="module")
def manifest(tmp_path_factory, videos) -> dict:
    rc, m, log = build_manifest(tmp_path_factory.mktemp("m"), videos, "--allow-missing")
    assert rc == 0, log
    return m


def items(m):
    return [it for s in m["sections"] for it in s["items"]]


# ── the calendar ───────────────────────────────────────────────────────────────────────────
def test_twelve_classes_on_mondays_17_30_to_20_30():
    assert len(S.weeks) == 12
    for wk in S.weeks:
        assert wk.class_start.weekday() == 0, wk.n
        assert (wk.class_start.time(), wk.class_end.time()) == (time(17, 30), time(20, 30)), wk.n
        assert date(2027, 1, 11) <= wk.class_start.date() <= date(2027, 4, 14)


def test_no_class_in_reading_week_or_at_easter():
    days = [wk.class_start.date() for wk in S.weeks]
    assert date(2027, 2, 15) not in days and date(2027, 3, 29) not in days
    assert set(S.no_class()) == {date(2027, 2, 15), date(2027, 3, 29)}
    gaps = [b - a for a, b in zip(days, days[1:])]
    assert sorted(set(gaps)) == [timedelta(days=7), timedelta(days=14)] and gaps.count(timedelta(days=14)) == 2


def test_homework_due_thursday_23_59_or_a_named_exception():
    for wk in S.weeks:
        thursday = wk.class_start.date() + timedelta(days=3)
        for h in wk.homework:
            due = CS.when(h["due"])
            if (due.date(), due.time()) == (thursday, time(23, 59)):
                continue
            if due.time() == time(12, 0) and due.weekday() == 0:        # team decks, due before a class
                assert due.date() in [w.class_start.date() for w in S.weeks], h["id"]
                continue
            assert h["assessment"] == "A9" and due == CS.when(S.raw["portfolio_due"]), h["id"]
            assert due.weekday() == 3 and due.time() == time(23, 59), h["id"]


def test_notices_at_20_45_on_the_class_day_toronto_time():
    for wk in S.weeks:
        assert wk.notice_at.date() == wk.class_start.date()
        assert wk.notice_at.time() == time(20, 45)
        independent = datetime.combine(wk.class_start.date(), time(20, 45), tzinfo=TZ)
        assert CS.epoch(wk.notice["send_at"]) == int(independent.timestamp()), wk.n


def test_daylight_time_change_on_14_march_2027():
    for wk in S.weeks:
        off = wk.notice_at.utcoffset()
        assert off == (timedelta(hours=-5) if wk.class_start.date() < date(2027, 3, 14) else timedelta(hours=-4)), wk.n
    with pytest.raises(CS.ScheduleError):
        CS.when("2027-03-15T20:45-05:00")          # a winter offset after the change is refused


def test_each_week_opens_with_the_previous_notice():
    assert S.weeks[0].opens_at == datetime(2027, 1, 4, 9, 0, tzinfo=TZ)
    for prev, wk in zip(S.weeks, S.weeks[1:]):
        assert wk.opens_at == prev.notice_at, wk.n


# ── the manifest ───────────────────────────────────────────────────────────────────────────
def test_sections(manifest):
    secs = manifest["sections"]
    assert len(secs) == 16                       # general, assignments, 12 weeks, project space, textbooks
    weeks = [s for s in secs if s.get("week")]
    assert [s["week"] for s in weeks] == list(range(1, 13))
    opens = [s["available_from"] for s in weeks]
    assert opens == sorted(opens) and len(set(opens)) == 12
    for s in secs:
        if not s.get("week"):
            assert not s.get("available_from")


def test_items_open_no_earlier_than_their_section(manifest):
    for s in manifest["sections"]:
        for it in s["items"]:
            if it.get("available_from"):
                assert s.get("available_from") and it["available_from"] > s["available_from"], it["idnumber"]


def test_every_video_in_both_languages_in_its_week(manifest):
    pairs: dict[str, dict[str, int]] = {}
    for s in manifest["sections"]:
        for it in s["items"]:
            if it["type"] == "h5pactivity":
                pairs.setdefault(it["video"], {})[it["lang"]] = s.get("week")
                assert it["idnumber"] == f"{it['video']}-{it['lang'].upper()}"
                assert it["package"]["lang"] == it["lang"] and it["package"]["size"] > 0
    for vid, langs in pairs.items():
        assert set(langs) == {"en", "fr"}, vid
        assert langs["en"] == langs["fr"] == S.placement[vid], vid
    scheduled = set(S.all_videos())
    assert {v for v in scheduled if v in STORYBOARDS} == set(pairs)
    for v in scheduled - set(pairs):                     # only videos WP3 has not written yet are missing
        assert v not in STORYBOARDS
        assert any(x.startswith(f"video {v}:") for x in manifest["missing"])
    assert scheduled >= STORYBOARDS, f"storyboards with no week: {sorted(STORYBOARDS - scheduled)}"


def test_required_first_then_optional_resources(manifest):
    """Owner ruling, 11 December 2026: at most 30 minutes of required video a week; each week's
    section shows what is required first and separately, then "Optional resources"."""
    mins = S.raw["video_minutes"]
    for wk in S.weeks:
        v = wk.raw["videos"]
        one = v["required_one_of"]
        total = sum(mins[x]["min"] for x in v["required"]) + (max(mins[x]["min"] for x in one["videos"]) if one else 0)
        assert total == v["required_minutes"] <= 30, wk.n
        assert v["required"] or one or wk.raw["required_reading"], wk.n
        sec = next(s for s in manifest["sections"] if s.get("week") == wk.n)
        summ = sec["summary"]
        assert "Required before class" in summ and "Obligatoire avant le cours" in summ, wk.n
        if v["optional"] or wk.raw["optional_resources"]["reading"]:
            assert summ.index("Required before class") < summ.index("Optional resources"), wk.n
            assert "Ressources facultatives" in summ
        req = set(v["required"]) | set(one["videos"] if one else [])
        vids = [it for it in sec["items"] if it["type"] == "h5pactivity"]
        flags = [it["optional"] for it in vids]
        assert flags == sorted(flags), f"week {wk.n}: an optional video is listed before a required one"
        for it in vids:
            assert it["optional"] == (it["video"] not in req), it["idnumber"]
            assert ("Optional video" in it["name"]) == it["optional"]


def test_weeks_10_and_11_name_no_failure(manifest):
    """The repository is public: which contingency runs in which week is kept on the server."""
    for wk in S.weeks:
        if wk.n not in (10, 11):
            continue
        for sl in wk.raw["platform"]["slots"]:
            sim = sl.get("sim") or {}
            assert "failures_menu" not in sim and not sim.get("scenario")
            assert sim.get("failures") in ([], "instructor's choice, kept on the server")
    text = _visible_text(manifest)
    assert not re.search(r"routine_ctg_rt|\bRT-\d\b|injects failures|injecte des pannes", text)


def test_assignment_pages_say_what_differs_for_graduate_students(manifest):
    pages = [it for it in items(manifest) if it["idnumber"].startswith("ASSESS-")]
    assert pages
    for it in pages:
        assert "What differs for graduate students" in it["content"], it["idnumber"]
        assert "Ce qui diffère aux cycles supérieurs" in it["content"], it["idnumber"]
    pdr = next(it for it in pages if it["idnumber"] == "ASSESS-PDR")
    assert "1.3 Integration" in pdr["content"]            # rubric row 1.3 sits inside the PDR assessment


def test_a_package_in_the_wrong_language_is_refused(tmp_path, videos):
    bad = tmp_path / "videos"
    shutil.copytree(videos, bad)
    slug = "v-des-01"
    fake_package(bad / slug / f"{slug}.fr.h5p", "fr", wrong_lang="en")
    (bad / "v-des-02" / "v-des-02.fr.h5p").write_bytes(b"")
    rc, m, log = build_manifest(tmp_path, bad, "--allow-missing")
    assert rc == 0
    ids = {it["idnumber"] for it in items(m)}
    assert "V-DES-01-EN" in ids and "V-DES-01-FR" not in ids and "V-DES-02-FR" not in ids
    assert any("V-DES-01-FR" in x and "language" in x for x in m["missing"])
    assert any("V-DES-02-FR" in x and "empty" in x for x in m["missing"])
    rc, _, log = build_manifest(tmp_path, bad)              # strict: refuses to build
    assert rc != 0 and "missing" in log


def test_every_notice_in_both_languages(manifest):
    assert [n["week"] for n in manifest["notices"]] == list(range(1, 13))
    for wk in S.weeks:
        for lang in ("en", "fr"):
            f = S.notice_path(wk, lang)
            assert f.exists() and f.read_text(encoding="utf-8").strip(), f"{f} missing or empty"
    for n in manifest["notices"]:
        assert not n["standin"], n["key"]
        assert '<div lang="en">' in n["message"] and '<div lang="fr">' in n["message"]
        assert n["send_at"] == CS.epoch(S.weeks[n["week"] - 1].notice["send_at"])


def test_no_graded_or_submission_activity(manifest):
    for it in items(manifest):
        assert it["type"] in {"page", "h5pactivity", "data", "forum", "wiki"}, it["idnumber"]
        assert not it.get("graded"), it["idnumber"]
    php = (COURSE / "build_course.php").read_text(encoding="utf-8")
    assert "'grade' => 0" in php and "'assessed' => 0" in php
    for mod in ("assign", "quiz", "workshop", "lesson"):
        assert f"'modulename' => '{mod}'" not in php


def _visible_text(m) -> str:
    keep = []
    for s in m["sections"]:
        keep += [s.get("name") or "", s.get("summary") or ""]
        for it in s["items"]:
            keep += [it.get("name", ""), it.get("content", ""), it.get("intro", "")]
            keep += [f.get("description", "") + f.get("name", "") for f in it.get("fields", [])]
    keep += [n["subject"] + n["message"] for n in m["notices"]]
    keep += [m["course"]["fullname"], m["course"]["summary"]]
    return "\n".join(keep)


def test_no_email_addresses_or_student_data(manifest):
    text = _visible_text(manifest)
    emails = set(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text)) - ALLOWED_EMAILS
    assert not emails, (f"e-mail addresses in course text: {sorted(emails)} (remove them at the source, or allow an "
                        "institutional address with C2O_ALLOWED_EMAILS)")
    assert not re.findall(r"(?<![\w.#-])\d{9}(?![\w.-])", text), "a nine-digit number (student number?) in course text"
    fixture = REPO / "shared/registry_fixture.json"
    if fixture.exists():                                   # invented people of the registry fixture stay out too
        people = json.loads(fixture.read_text(encoding="utf-8"))
        names = {p.get("family_name") for p in _walk_people(people)} - {None, ""}
        assert not [n for n in names if re.search(rf"\b{re.escape(n)}\b", text)]


def _walk_people(x):
    if isinstance(x, dict):
        if "family_name" in x:
            yield x
        for v in x.values():
            yield from _walk_people(v)
    elif isinstance(x, list):
        for v in x:
            yield from _walk_people(v)


def test_assignment_pages_cover_every_upload_and_end_with_brightspace(manifest):
    spec = yaml.safe_load((COURSE / "assessments.yaml").read_text(encoding="utf-8"))
    covered = {h for pg in spec["pages"] for h in pg["homework"]}
    uploads = {h["id"] for wk in S.weeks for h in wk.homework if (h.get("submit") or {}).get("folder")}
    assert uploads <= covered, f"uploads without an assignment page: {sorted(uploads - covered)}"
    pages = {it["idnumber"]: it for it in items(manifest) if it["idnumber"].startswith("ASSESS-")}
    assert {f"ASSESS-{pg['id']}" for pg in spec["pages"]} == set(pages)
    for idn, it in pages.items():
        for block in re.findall(r'<div class="c2o-(?:en|fr)" lang="(?:en|fr)">(.*?)</div>(?=<div class="c2o-|$)',
                                it["content"], re.S):
            assert "Brightspace" in block[-700:], idn


def test_links_point_to_items_in_the_course(manifest):
    ids = {it["idnumber"] for it in items(manifest)}
    text = _visible_text(manifest)
    for ref in set(re.findall(r"@@CM:([A-Za-z0-9_-]+)@@", text)):
        assert ref in ids, f"link to {ref}, which the manifest does not build"


def test_php_scripts_parse():
    php = shutil.which("php8.3") or shutil.which("php")
    if not php:
        pytest.skip("no php here")
    for f in ("build_course.php", "notices.php", "verify_course.php", "c2o_moodle_lib.php"):
        r = subprocess.run([php, "-l", str(COURSE / f)], capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
