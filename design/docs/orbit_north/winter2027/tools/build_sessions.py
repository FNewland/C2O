#!/usr/bin/env python3
"""Write sessions/weekNN.md from tools/sessions_data.py. Clock times and the hands-on share are
computed from the durations; the script fails if an evening does not add up to 180 minutes.

    python3 design/docs/orbit_north/winter2027/tools/build_sessions.py
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sessions_data import S  # noqa: E402

CLASS = {"T": "trivial", "J": "judgement", "C": "collaborative"}


def long_date(iso_date: str) -> str:
    d = datetime.fromisoformat(iso_date)
    return f"{d.strftime('%A')} {d.day} {d.strftime('%B %Y')}"


def main() -> int:
    sched = yaml.safe_load((HERE / "schedule.yaml").read_text(encoding="utf-8"))
    summary = []
    for w in sched["weeks"]:
        n = w["week"]
        s = S[n]
        total = sum(r[0] for r in s["rows"])
        assert total == 180, f"week {n}: {total} minutes"
        assert any(r[1] == "break" for r in s["rows"]) and any(r[1] == "survey" for r in s["rows"]), n
        hands = sum(r[0] for r in s["rows"] if r[1] == "hands-on")
        led = sum(r[0] for r in s["rows"] if r[1] == "student-led")
        t = datetime.fromisoformat(w["class"]["start"])
        out = [f"# Week {n}: {s['title']}", "",
               f"**{long_date(w['class']['date'])}, 17:30 to 20:30.** Outcomes: {', '.join(w['outcomes'])}.", "",
               f"Hands-on time: {hands} of 180 minutes ({round(100 * hands / 180)} %). Student-led time without the instructor leading (presenting, reviewing, debating): {led} minutes. "
               f"Together: {round(100 * (hands + led) / 180)} %.", ""]
        if hands < 90:
            out += [f"The hands-on share is under half this week. {s['notes'][0]}", ""]
        vr, one, rd = w["videos"]["required"], w["videos"]["required_one_of"], w["required_reading"]
        req = ", ".join("`" + v + "`" for v in vr)
        if one:
            req += (", and " if req else "") + f"one of `{one['videos'][0]}` to `{one['videos'][-1]}` ({one['label']['en'].lower()})"
        out += ["## Before class", ""] + [f"- {b}" for b in s["before"]]
        out += [f"- Required of students before class ({w['videos']['required_minutes']} minutes of video): {req or 'no video'}" + ("; reading: " + "; ".join(r["en"] for r in rd) if rd else "") + ". Everything else in the section is optional.",
                f"- This week's section opened on the course site at {datetime.fromisoformat(w['release']['opens_at']).strftime('%H:%M on %A %-d %B')}.", ""]
        out += ["## Timetable", "", "| Time | Min | Mode | What | The instructor | The students |", "|---|---|---|---|---|---|"]
        for mins, mode, what, ins, stu in s["rows"]:
            end = t + timedelta(minutes=mins)
            out.append(f"| {t.strftime('%H:%M')}–{end.strftime('%H:%M')} | {mins} | {mode} | {what} | {ins} | {stu} |")
            t = end
        assert t == datetime.fromisoformat(w["class"]["end"]), n
        for mins, mode, what, *_ in s["rows"]:
            if mode == "hands-on":
                assert any(what.startswith(blk) for blk, *_x in s["scale"]), f"week {n}: no class-size line for \"{what}\""
        out += ["", "## Class size: 10, 20 or 40", ""]
        if s.get("scale_rule"):
            out += [s["scale_rule"], ""]
        out += ["| Block | 10 students | 20 students | 40 students |", "|---|---|---|---|"]
        out += [f"| {blk} | {a10} | {a20} | {a40} |" for blk, a10, a20, a40 in s["scale"]]
        out += ["", "## Decisions the students make", "",
                "Classes as in the learner-journey study: trivial (a default or a lookup), judgement (one role weighing a trade), collaborative (several roles needed at once).", "",
                "| Decision | Class | Who | What keeps it from being a click-through |", "|---|---|---|---|"]
        out += [f"| {d} | {CLASS[c]} | {who} | {how} |" for d, c, who, how in s["decisions"]]
        out += ["", "## Done by the end of class", ""] + [f"- {x}" for x in s["done"]]
        out += ["", "## If things run long", ""] + [f"- {x}" for x in s["long"]]
        out += ["", "## Traffic-light survey", "",
                "Run it at the time shown in the timetable (green, amber or red on pace, clarity and the tools, with one line of comment; anonymous). "
                "Report the counts and what changes because of them in the first minutes of the next class."]
        out += ["", "## After class", "", f"- The notice goes out at 20:45 (`{w['notice']['en']}`, `{w['notice']['fr']}`). Edit its one marked line first if the class did not get as far as planned."]
        for h in w["homework"]:
            due = datetime.fromisoformat(h["due"])
            where = f"Brightspace folder \"{h['submit']['folder']}\"" if h["submit"]["folder"] else "nothing to upload"
            out.append(f"- Homework: {h['title']['en']} ({where}; due {due.strftime('%A %-d %B, %H:%M')}).")
        out += [f"- {x}" for x in s["notes"]]
        if "card" in s:
            title, items = s["card"]
            out += ["", f"## {title}", "", "For the students, on the course site (WP2 publishes it in both languages; French in `templates/task_cards.fr.md`).", ""]
            out += [f"{i}. {x}" for i, x in enumerate(items, 1)]
        (HERE / "sessions" / f"week{n:02d}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
        summary.append((n, hands, led))
    for n, h, l in summary:
        print(f"week {n:2d}: hands-on {h:3d} min ({round(100*h/180)} %), student-led {l:3d} min, together {round(100*(h+l)/180)} %")
    return 0


if __name__ == "__main__":
    sys.exit(main())
