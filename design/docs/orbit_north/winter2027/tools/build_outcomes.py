#!/usr/bin/env python3
"""Write OUTCOMES_MAP_winter2027.en.md / .fr.md and ASSESSMENT_WEIGHTS.md.

    python3 design/docs/orbit_north/winter2027/tools/build_outcomes.py

The map follows design/docs/orbit_north/OUTCOMES_MAP_en.md for the new sequence: course outcome
to programme CLO and PLO (from design/configs/outcomes/orbit_north_outcomes.yaml, unchanged),
week to course outcomes (schedule.yaml), assessment to outcomes and rubric rows (the table below),
and the share of the grade that falls on each programme outcome, for the Learning Facts label.
ASSESSMENT_WEIGHTS.md sets the proposed weights beside those of November 2026 with the reason for
each change.
"""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fr_typography import fr_typo  # noqa: E402

SCHED = yaml.safe_load((HERE / "schedule.yaml").read_text(encoding="utf-8"))
OUT = yaml.safe_load((REPO / "design/configs/outcomes/orbit_north_outcomes.yaml").read_text(encoding="utf-8"))

# assessment: (course outcomes, [(rubric rows, share of the assessment)], large?, weeks, change note)
A = {
    "A1": (["LO1", "LO8"], [], False, "1", "Was a quiz on Brightspace (5 % / 3 %). The brief replaces it with a fillable form about the student; it is marked for completion only, so the weight drops to 2 %."),
    "A2": (["LO1", "LO2", "LO7"], [(["1.1", "4.1", "4.4"], 1.0)], True, "1 (slides), 2 (presentation)", "Was a 10-minute team review (15 %). It is now an individual one-minute presentation, so 8 %. The same three rubric rows apply, through a short marking guide."),
    "A3": (["LO2", "LO4", "LO5", "LO6"], [(["2.4"], 1.0)], False, "1 to 5, 8 to 11", "Was \"CDF daily worksheets and participation\" (10 % / 5 %). The weekly decision log replaces the worksheets; each student submits eight, so 15 % / 10 %. Each log is marked out of 3."),
    "A4": (["LO2", "LO3", "LO4", "LO5", "LO8", "LOG1", "LOG2"], [(["1.2", "3.1", "3.2", "3.4", "2.4", "4.4"], 0.8), (["6.2"], 0.2)], True, "6", "Was 20 % / 22 %, in week 7. Now week 6, with three parts: graded presentation 10 %, report 10 %, individual reflection 5 % (new; the brief asks for it). Total 25 % for both codes."),
    "A5": (["LO6", "LO7"], [(["6.1"], 1.0)], False, "7 to 9", "Was an operations training quiz (5 % / 2 %). The brief asks for a first-pass log and observation logs in its place; 5 % / 3 %."),
    "A6": (["LO6", "LO7", "LOG2"], [(["1.4", "2.3", "4.2", "3.3"], 1.0)], True, "10 or 11", "Was 15 % / 18 %. Each team now flies one three-hour session where the November plan had a six-hour block, so 15 % for both codes. The live-session decision log counts under A3."),
    "A7": (["LO6", "LO7", "LOG3"], [(["4.4", "4.2"], 1.0)], True, "10 or 11", "Unchanged at 10 %. Now individual, due the Thursday after the session observed (it was a team report presented in week 12)."),
    "A8": (["LO6", "LO7", "LOG2"], [(["4.2", "4.4"], 1.0)], True, "12", "Was 10 % / 5 % and covered the whole mission from the need to the last pass (rows 1.3 and 4.4). The brief narrows it to the simulation and the team, so the rows become 4.2 and 4.4, and row 1.3 Integration & verification is no longer assessed. 10 % / 7 %."),
    "A9": (["LO8", "LOG3", "LOG4"], [(["6.2", "6.3", "4.3"], 1.0)], True, "after 12", "Unchanged at 10 % / 20 %. Briefs rewritten: GNG 3100 reviews all the decisions submitted; SYS 5186 writes a critical, literature-informed review."),
}
T = {
    "en": dict(title="ORBIT NORTH, winter 2027: outcomes map", intro="How the course outcomes, the weekly sessions and the assessments of the winter 2027 offering tie to the programme learning outcomes (PLOs) of the Master of Systems Engineering. The course outcomes and their programme links are those of `design/configs/outcomes/orbit_north_outcomes.yaml` (November 2026) and are unchanged; the weeks and the assessments follow the new sequence. Students see the rubric rows and levels on the large assessments. The tags on the small ones are for the instructor.",
               h1="Course outcomes and the programme", h2="Weeks and course outcomes", h3="Assessments, outcomes and rubric rows", h4="Share of the grade per programme outcome",
               lo="Course outcome", clo="Programme CLOs", plo="PLOs", wk="Week", th="Theme", large="Large (students see the rubric)", small="Small (instructor tag)",
               ass="Assessment", wks="Weeks", rows="Rubric rows", kind="Kind", share="Each assessment's weight is split equally over its rubric rows, and each row counted under its PLO. A1 has no rubric row and is shown as course-specific.",
               own="Course-specific (no programme row)", lvl="Levels: GNG 3100 targets level 3. For SYS 5186 level 3 is the baseline and an A shows a good deal of level 4.", gap="Outcome LO 3 (Canadian regulation) has no assessment of its own in the new sequence. It is assessed inside the PDR (the licences the mission needs, in the top-level section) and through rubric row 4.3 in the portfolio. See OPEN_QUESTIONS, Q9."),
    "fr": dict(title="ORBIT NORTH, hiver 2027 : carte des résultats d'apprentissage", intro="Comment les résultats d'apprentissage du cours, les séances hebdomadaires et les évaluations de l'hiver 2027 se rattachent aux résultats d'apprentissage du programme (PLO) de la maîtrise en ingénierie des systèmes. Les résultats du cours et leurs liens avec le programme sont ceux de `design/configs/outcomes/orbit_north_outcomes.yaml` (novembre 2026), inchangés ; les semaines et les évaluations suivent la nouvelle séquence. Les étudiantes et étudiants voient les lignes de la grille et les niveaux pour les grandes évaluations. Les étiquettes des petites évaluations sont destinées à l'enseignant.",
               h1="Résultats du cours et programme", h2="Semaines et résultats du cours", h3="Évaluations, résultats et lignes de la grille", h4="Part de la note par résultat du programme",
               lo="Résultat du cours", clo="CLO du programme", plo="PLO", wk="Semaine", th="Thème", large="Grande (la grille est montrée)", small="Petite (étiquette pour l'enseignant)",
               ass="Évaluation", wks="Semaines", rows="Lignes de la grille", kind="Type", share="La pondération de chaque évaluation est répartie également entre ses lignes de grille, et chaque ligne est comptée sous son PLO. A1 n'a pas de ligne de grille et figure comme propre au cours.",
               own="Propre au cours (sans ligne du programme)", lvl="Niveaux : GNG 3100 vise le niveau 3. Pour SYS 5186, le niveau 3 est le niveau de base et un A montre une bonne part de niveau 4.", gap="Le résultat LO 3 (réglementation canadienne) n'a pas d'évaluation propre dans la nouvelle séquence. Il est évalué dans la PDR (les licences nécessaires à la mission, dans la section de niveau supérieur) et par la ligne 4.3 de la grille dans le portfolio. Voir OPEN_QUESTIONS, Q9."),
}


def per_plo(code: str) -> dict:
    tot = defaultdict(float)
    for k, (los, groups, *_r) in A.items():
        w = SCHED["assessments"][k]["weight"][code]
        if not groups:
            tot["own"] += w
        for rows, share in groups:
            for r in rows:
                tot[OUT["clos"][r]["plo"]] += w * share / len(rows)
    return tot


def lo_label(k: str) -> str:
    return k.replace("LOG", "LO G").replace("LO", "LO ", 1).replace("LO  G", "LO G") if not k.startswith("LOG") else "LO G" + k[3:]


def build_map(lang: str) -> None:
    t = T[lang]
    o = [f"# {t['title']}", "", t["intro"], "", t["lvl"], "", f"## {t['h1']}", "", f"| {t['lo']} | | {t['clo']} | {t['plo']} |", "|---|---|---|---|"]
    for k, c in OUT["course_outcomes"].items():
        clos = ", ".join(f"{x} {OUT['clos'][x][lang]}" for x in c["clos"])
        plos = ", ".join(dict.fromkeys(OUT["clos"][x]["plo"] for x in c["clos"]))
        o.append(f"| {lo_label(k)} | {c[lang]} | {clos} | {plos} |")
    o += ["", f"## {t['h2']}", "", f"| {t['wk']} | {t['th']} | {t['lo']} |", "|---|---|---|"]
    for w in SCHED["weeks"]:
        o.append(f"| {w['week']} | {w['theme'][lang]} | {', '.join(lo_label(x) for x in w['outcomes'])} |")
    o += ["", f"## {t['h3']}", "", f"| | {t['ass']} | GNG 3100 | SYS 5186 | {t['wks']} | {t['lo']} | {t['rows']} | {t['kind']} |", "|---|---|---:|---:|---|---|---|---|"]
    for k, (los, groups, large, weeks, _n) in A.items():
        a = SCHED["assessments"][k]
        rows = "; ".join(f"{r} {OUT['clos'][r][lang]} ({OUT['clos'][r]['plo']})" for g, _s in groups for r in g) or "–"
        o.append(f"| {k} | {a['title'][lang]} | {a['weight']['GNG3100']} % | {a['weight']['SYS5186']} % | {weeks} | {', '.join(lo_label(x) for x in los)} | {rows} | {t['large'] if large else t['small']} |")
    o += ["", t["gap"], "", f"## {t['h4']}", "", t["share"], "", f"| {t['plo']} | | GNG 3100 | SYS 5186 |", "|---|---|---:|---:|"]
    g, s = per_plo("GNG3100"), per_plo("SYS5186")
    for p in [x for x in OUT["plos"] if x in g or x in s] + ["own"]:
        name = t["own"] if p == "own" else OUT["plos"][p][lang]
        o.append(f"| {'' if p == 'own' else p} | {name} | {g.get(p, 0):.1f} % | {s.get(p, 0):.1f} % |")
    o.append(f"| | **Total** | **{sum(g.values()):.0f} %** | **{sum(s.values()):.0f} %** |")
    text = "\n".join(o) + "\n"
    (HERE / f"OUTCOMES_MAP_winter2027.{lang}.md").write_text(fr_typo(text) if lang == "fr" else text, encoding="utf-8")


def build_weights() -> None:
    old = OUT["assessments"]
    o = ["# Assessment weights proposed for winter 2027", "",
         "For the owner's decision. The November 2026 scheme (A1 to A9 in `design/configs/outcomes/orbit_north_outcomes.yaml` and `design/moodle/course/assessments.yaml`) is kept: the same nine assessments, the same identifiers, adapted to the sequence in the brief of 11 December. Nothing below is in force until approved; the syllabus, the briefs and `schedule.yaml` take their figures from the `assessments` block of `tools/build_schedule.py`, so one edit there and a rebuild changes them everywhere.", "",
         "| | November 2026 | GNG | SYS | Winter 2027 (proposed) | GNG | SYS | What changed and why |", "|---|---|---:|---:|---|---:|---:|---|"]
    for k, (_l, _g, _lg, _w, note) in A.items():
        a = SCHED["assessments"][k]
        o.append(f"| {k} | {old[k]['en']} | {old[k]['weight']['GNG3100']} | {old[k]['weight']['SYS5186']} | {a['title']['en']} | {a['weight']['GNG3100']} | {a['weight']['SYS5186']} | {note} |")
    o.append(f"| | **Total** | **{sum(old[k]['weight']['GNG3100'] for k in A)}** | **{sum(old[k]['weight']['SYS5186'] for k in A)}** | | **{sum(SCHED['assessments'][k]['weight']['GNG3100'] for k in A)}** | **{sum(SCHED['assessments'][k]['weight']['SYS5186'] for k in A)}** | |")
    gi = sum(SCHED["assessments"][k]["weight"]["GNG3100"] for k in ("A1", "A2", "A3", "A5", "A7", "A9")) + 5
    si = sum(SCHED["assessments"][k]["weight"]["SYS5186"] for k in ("A1", "A2", "A3", "A5", "A7", "A9")) + 5
    o += ["", "## Things to notice", "",
          f"- Individual work is {gi} % of the GNG 3100 grade and {si} % of the SYS 5186 grade (A1, A2, A3, A5, A7, A9 and the reflection in A4). Team work is the PDR presentation and report, the operator session and the mission review.",
          "- The two quizzes of the November scheme are gone, because the brief replaces them with a form and with logs. If a knowledge check is wanted, the video practice questions on the course site already give one without grades.",
          "- A7 has moved from a team report to an individual one, as the brief describes it (\"observer critique report if observing the team\"). If a team report is preferred, the template works for a team with one section per position.",
          "- A8 no longer assesses rubric row 1.3 (Integration & verification), which no other assessment covers. Adding the question \"what did the simulation show about the design?\" to the mission review would bring it back; the brief currently asks for it only under \"Next time\".",
          "- The reflection in week 6 adds rubric row 6.2 to A4. Parts B and C of the reflection (feedback on the tool and the course) are not marked for content.",
          "- SYS 5186 differs from GNG 3100 in A3, A5, A8 and A9 only. Row 3.3 (Technical decision leadership) in A6 and the two extra portfolio criteria apply to SYS 5186.",
          "- Late penalties and the rule for a missed one-minute MCR or a missed simulation are not set here (OPEN_QUESTIONS, Q10).", "",
          "## Share of the grade per programme outcome (for the Learning Facts label)", "",
          "Each assessment's weight is split equally over its rubric rows (A4: 80 % over the six PDR rows, 20 % on row 6.2) and each row counted under its PLO.", "",
          "| PLO | | GNG 3100 | SYS 5186 |", "|---|---|---:|---:|"]
    g, s = per_plo("GNG3100"), per_plo("SYS5186")
    for p in [x for x in OUT["plos"] if x in g or x in s] + ["own"]:
        o.append(f"| {'' if p == 'own' else p} | {'Course-specific (A1, no programme row)' if p == 'own' else OUT['plos'][p]['en']} | {g.get(p, 0):.1f} % | {s.get(p, 0):.1f} % |")
    (HERE / "ASSESSMENT_WEIGHTS.md").write_text("\n".join(o) + "\n", encoding="utf-8")


if __name__ == "__main__":
    for lg in ("en", "fr"):
        build_map(lg)
    build_weights()
    print("wrote OUTCOMES_MAP_winter2027.en.md, .fr.md and ASSESSMENT_WEIGHTS.md")
