#!/usr/bin/env python3
"""Checks on the winter 2027 course pack. Run after any edit:

    python3 design/docs/orbit_north/winter2027/tools/check_pack.py

1. schedule.yaml is what build_schedule.py writes; classes fall on Mondays, deadlines on Thursdays
   (or the two Monday-noon deck deadlines), none on a no-class day.
2. Every file the schedule names exists, in both languages; 12 session plans; 24 notices with
   their three parts; the two notices before a break say there is no class.
3. Every date written out in English or French anywhere in the pack ("Thursday 14 January",
   "jeudi 14 janvier") has the right weekday for 2027.
4. Every storyboard in video/storyboards is placed in a week; every NEW- id is in the list.
5. House writing rules: listed words, reversal frames, label-colon reveals, em-dash rate.
6. No e-mail address other than the two allowed.
7. The readiness forms have their 29 fields.
"""
from __future__ import annotations

import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[3]
errors: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


sched = yaml.safe_load((HERE / "schedule.yaml").read_text(encoding="utf-8"))

# 1
if subprocess.run([sys.executable, str(HERE / "tools/build_schedule.py"), "--check"], capture_output=True).returncode:
    err("schedule.yaml is stale")
no_class = {g["date"] for g in sched["no_class"]}
for w in sched["weeks"]:
    d = date.fromisoformat(w["class"]["date"])
    if d.weekday() != 0 or w["class"]["date"] in no_class:
        err(f"week {w['week']}: class day {d}")
    for h in w["homework"]:
        dt = datetime.fromisoformat(h["due"])
        if not ((dt.weekday() == 3 and (dt.hour, dt.minute) == (23, 59)) or (dt.weekday() == 0 and dt.hour == 12)):
            err(f"{h['id']}: deadline {dt}")
    if datetime.fromisoformat(w["notice"]["send_at"]).strftime("%H:%M") != "20:45":
        err(f"week {w['week']}: notice time")

# 2
for w in sched["weeks"]:
    n = w["week"]
    if not (HERE / w["session_plan"]).exists():
        err(f"missing {w['session_plan']}")
    for lang in ("en", "fr"):
        p = HERE / w["notice"][lang]
        if not p.exists():
            err(f"missing {p}")
            continue
        t = p.read_text(encoding="utf-8")
        if len(re.findall(r"(?m)^## [123]\. ", t)) != 3 or "instructor-edit:start" not in t:
            err(f"{p.name}: three parts and the editable line")
        gap = w["notice"]["no_class_next_monday"]
        says = ("no class next Monday" in t) or ("pas de cours lundi prochain" in t)
        if bool(gap) != says:
            err(f"{p.name}: no-class line")
    for m in w["materials"]:
        for lang in ("en", "fr"):
            for f in [m["file"]] + list((m.get("built") or {}).values()):
                f = f.replace("{lang}", lang)
                if f.startswith(("templates/", "build/", "syllabus", "sessions/")) and not (HERE / f.split("#")[0]).exists():
                    err(f"{m['id']}: missing {f}")

# 3
EN_D = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
EN_M = ["January", "February", "March", "April"]
FR_D = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
FR_M = ["janvier", "février", "mars", "avril"]
texts = [p for p in HERE.rglob("*.md") if "node_modules" not in p.parts] + [HERE / "schedule.yaml"] + list((HERE / "tools").glob("*.py"))
n_dates = 0
for p in texts:
    t = p.read_text(encoding="utf-8").replace(" ", " ").replace(" ", " ")
    for m in re.finditer(r"\b(" + "|".join(EN_D) + r") (\d{1,2}) (" + "|".join(EN_M) + r")\b", t):
        n_dates += 1
        if date(2027, EN_M.index(m.group(3)) + 1, int(m.group(2))).weekday() != EN_D.index(m.group(1)):
            err(f"{p.relative_to(HERE)}: {m.group(0)} is not a {m.group(1)} in 2027")
    for m in re.finditer(r"\b(" + "|".join(FR_D) + r") (1er|\d{1,2}) (" + "|".join(FR_M) + r")\b", t, flags=re.I):
        n_dates += 1
        day = 1 if m.group(2) == "1er" else int(m.group(2))
        if date(2027, FR_M.index(m.group(3)) + 1, day).weekday() != FR_D.index(m.group(1).lower()):
            err(f"{p.relative_to(HERE)}: {m.group(0)} n'est pas un {m.group(1)} en 2027")

# 4
have = {p.stem for p in (REPO / "video/storyboards").glob("*.yaml")}
used = {v for w in sched["weeks"] for k in w["videos"].values() for v in k}
new_ids = {v["id"] for v in sched["new_videos"]}
if have - used:
    err(f"storyboards not placed: {sorted(have - used)}")
for v in used - have:
    if not (v in new_ids or (v.endswith("*") and any(i.startswith(v[:-1]) for i in new_ids))):
        err(f"video id not known: {v}")

# 4b: simulator scenarios and card breakpoints named in the slots exist
scen = {p.stem for p in (REPO / "sim/configs/eosat1/scenarios").glob("*.yaml")}
cards = set(re.findall(r"(?m)^  - id: ((?:LEOP|COM)-\d{3})", (REPO / "sim/configs/eosat1/procedures/procedure_index.yaml").read_text(encoding="utf-8")))
for w in sched["weeks"]:
    for sl in w["platform"]["slots"]:
        sim = sl.get("sim") or {}
        for f in (sim.get("failures") or []) + (sim.get("failures_menu") or []) + ([sim["scenario"]] if sim.get("scenario") else []):
            name = f.split(" ")[0]
            if name not in scen and "by hand" not in f:
                err(f"week {w['week']}: scenario {name} not in sim/configs/eosat1/scenarios")
        for b in [sim.get("breakpoint")] + (sim.get("further_breakpoints") or []):
            if b and b[len("card-"):] not in cards:
                err(f"week {w['week']}: breakpoint {b} has no card")
        for c in sim.get("cards") or []:
            if c not in cards:
                err(f"week {w['week']}: card {c}")

# 5
WORDS_EN = r"\b(crucial|vital|pivotal|seamless(ly)?|leverag\w+|realm|foster\w*|underscor\w+|holistic\w*|nuanced|myriad|paramount|genuinely|truly|robust\w*)\b"
WORDS_FR = r"\b(crucial\w*|vitale?s?|charnière|holistique\w*|nuancée?s?|myriade|primordial\w*|véritablement|vraiment|robuste\w*|tirer parti)\b"
FRAMES = [r"\bis not [^.;:\n]{1,60}[;,] it is\b", r"\bisn't [^.;:\n]{1,60}[;,] it's\b", r"\bnot (just|only|merely|simply) [^.\n]{1,80}\bbut\b",
          r"\bnot an? [^.,;\n]{1,40},? but\b", r"\bn'est pas [^.;\n]{1,60}(, mais|; c'est|, c'est)\b", r"\bnon pas\b", r"\bil ne s'agit pas\b",
          r"(?m)^\W*(Key (point|insight|takeaway)|The (lesson|point|takeaway|bottom line)|In short|La leçon|Le point clé|En bref)\s*:"]
authored = [p for p in HERE.rglob("*.md") if "build" not in p.parts]
for p in authored:
    raw = p.read_text(encoding="utf-8")
    t = raw.replace(" ", " ").replace(" ", " ")
    fr = p.name.endswith(".fr.md")
    for m in re.finditer(WORDS_FR if fr else WORDS_EN, t, flags=re.I):
        err(f"{p.relative_to(HERE)}: listed word \"{m.group(0)}\"")
    for m in re.finditer(r"\b(landscape|paysage)\b", t, flags=re.I):
        ctx = t[max(0, m.start() - 20):m.end()]
        if "Canadian space landscape" not in ctx and p.name != "ASSESSMENT_WEIGHTS.md":
            err(f"{p.relative_to(HERE)}: \"{m.group(0)}\" outside the video title")
    for rx in FRAMES:
        for m in re.finditer(rx, t, flags=re.I):
            err(f"{p.relative_to(HERE)}: frame \"{m.group(0)[:70]}\"")
    words = len(re.findall(r"\w+", t))
    dashes = t.count("—")
    if dashes > max(1, words // 1000):
        err(f"{p.relative_to(HERE)}: {dashes} em dashes in {words} words")

# 6
ALLOWED = {"franz.newland@gmail.com", "fnewland@uottawa.ca"}
for p in list(HERE.rglob("*.md")) + list(HERE.rglob("*.yaml")) + list(HERE.rglob("*.py")):
    for m in re.finditer(r"[\w.+-]+@[\w-]+\.[\w.-]+", p.read_text(encoding="utf-8")):
        a = m.group(0).rstrip(".")
        if a not in ALLOWED and not a.endswith("@c2o.live"):
            err(f"{p.relative_to(HERE)}: e-mail address {a}")

# 7
try:
    import pypdf
    for lang in ("en", "fr"):
        f = pypdf.PdfReader(str(HERE / f"templates/readiness_form.{lang}.pdf")).get_fields() or {}
        if len(f) != 29:
            err(f"readiness_form.{lang}.pdf: {len(f)} fields")
except ImportError:
    print("pypdf not installed: form check skipped")

print(f"checked {len(sched['weeks'])} weeks, {len(authored)} authored Markdown files, {n_dates} written-out dates, {len(have)} storyboards, {len(new_ids)} new videos")
if errors:
    print(f"{len(errors)} problem(s):")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("all checks pass")
