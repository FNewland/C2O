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

# assessment: (course outcomes, [(rubric rows, share)] kept for the record; the rows and shares used are
# those of schedule.yaml (rubric_rows, from tools/course_data.py), large?, weeks, change note)
A = {
    "A1": (["LO1", "LO8"], [], False, "1", "Was a quiz on Brightspace (5 % / 3 %). The brief replaces it with a fillable form about the student; it is marked for completion only, so the weight drops to 2 %."),
    "A2": (["LO1", "LO2", "LO7"], [(["1.1", "4.1", "4.4"], 1.0)], True, "1 (slides), 2 (presentation)", "Was a 10-minute team review (15 %). It is now an individual one-minute presentation, so 8 %. The same three rubric rows apply, through a short marking guide."),
    "A3": (["LO2", "LO4", "LO5", "LO6"], [(["2.4"], 1.0)], False, "1 to 5, 8 to 11", "Was \"CDF daily worksheets and participation\" (10 % / 5 %). The weekly decision log replaces the worksheets; each student submits eight, so 15 % / 10 %. Each log is marked out of 3."),
    "A4": (["LO2", "LO3", "LO4", "LO5", "LO8", "LOG1", "LOG2"], [(["1.2", "1.3", "3.1", "3.2", "3.4", "2.4", "4.4"], 0.8), (["6.2"], 0.2)], True, "6", "Was 20 % / 22 %, in week 7. Now week 6, with three parts: graded presentation 10 %, report 10 %, individual reflection 5 % (new; the brief asks for it). Total 25 % for both codes. Row 1.3 Integration & verification sits inside it (owner ruling, 11 December); the shares of its rows are in the section below."),
    "A5": (["LO6", "LO7"], [(["6.1"], 1.0)], False, "7 to 9", "Was an operations training quiz (5 % / 2 %). The brief asks for a first-pass log and observation logs in its place; 5 % / 3 %."),
    "A6": (["LO6", "LO7", "LOG2"], [(["1.4", "2.3", "4.2", "3.3"], 1.0)], True, "10 or 11", "Was 15 % / 18 %. Each team now flies one three-hour session where the November plan had a six-hour block, so 15 % for both codes. The live-session decision log counts under A3."),
    "A7": (["LO6", "LO7", "LOG3"], [(["4.4", "4.2"], 1.0)], True, "10 or 11", "Unchanged at 10 %. Now individual, due the Thursday after the session observed (it was a team report presented in week 12)."),
    "A8": (["LO6", "LO7", "LOG2"], [(["4.2", "4.4"], 1.0)], True, "12", "Was 10 % / 5 % and covered the whole mission from the need to the last pass (rows 1.3 and 4.4). The brief narrows it to the simulation and the team, so the rows become 4.2 and 4.4; row 1.3 Integration & verification moves to the PDR (A4). 10 % / 7 %."),
    "A9": (["LO8", "LOG3", "LOG4"], [(["6.2", "6.3", "4.3"], 1.0)], True, "after 12", "Unchanged at 10 % / 20 %. Briefs rewritten: GNG 3100 reviews all the decisions submitted; SYS 5186 writes a critical, literature-informed review."),
}
T = {
    "en": dict(title="ORBIT NORTH, winter 2027: outcomes map", intro="How the course outcomes, the weekly sessions and the assessments of the winter 2027 offering tie to the programme learning outcomes (PLOs) of the Master of Systems Engineering. The course outcomes and their programme links are those of `design/configs/outcomes/orbit_north_outcomes.yaml` (November 2026) and are unchanged; the weeks and the assessments follow the new sequence. Students see the rubric rows and levels on the large assessments. The tags on the small ones are for the instructor.",
               h1="Course outcomes and the programme", h2="Weeks and course outcomes", h3="Assessments, outcomes and rubric rows", h4="Share of the grade per programme outcome",
               lo="Course outcome", clo="Programme CLOs", plo="PLOs", wk="Week", th="Theme", large="Large (students see the rubric)", small="Small (instructor tag)",
               ass="Assessment", wks="Weeks", rows="Rubric rows", kind="Kind", share="Each assessment's weight is split equally over its rubric rows, and each row counted under its PLO. A4 is the exception: its eight rows carry the shares given in ASSESSMENT_WEIGHTS.md. A1 has no rubric row and is shown as course-specific.",
               own="Course-specific (no programme row)", lvl="Levels: GNG 3100 work is expected at level 3. SYS 5186 work is expected at level 4. Every brief says what the two levels look like in that assessment.", gap="Outcome LO 3 (Canadian regulation) is worked in class in weeks 3 and 4 (spectrum and remote-sensing licences; debris mitigation, launch and registration, export screening), each obligation written as a requirement with its verification. It is assessed inside the PDR (the licences in the top-level section, the regulatory requirements under row 1.3) and through rubric row 4.3 in the portfolio."),
    "fr": dict(title="ORBIT NORTH, hiver 2027 : carte des résultats d'apprentissage", intro="Comment les résultats d'apprentissage du cours, les séances hebdomadaires et les évaluations de l'hiver 2027 se rattachent aux résultats d'apprentissage du programme (PLO) de la maîtrise en ingénierie des systèmes. Les résultats du cours et leurs liens avec le programme sont ceux de `design/configs/outcomes/orbit_north_outcomes.yaml` (novembre 2026), inchangés ; les semaines et les évaluations suivent la nouvelle séquence. Les étudiantes et étudiants voient les lignes de la grille et les niveaux pour les grandes évaluations. Les étiquettes des petites évaluations sont destinées à l'enseignant.",
               h1="Résultats du cours et programme", h2="Semaines et résultats du cours", h3="Évaluations, résultats et lignes de la grille", h4="Part de la note par résultat du programme",
               lo="Résultat du cours", clo="CLO du programme", plo="PLO", wk="Semaine", th="Thème", large="Grande (la grille est montrée)", small="Petite (étiquette pour l'enseignant)",
               ass="Évaluation", wks="Semaines", rows="Lignes de la grille", kind="Type", share="La pondération de chaque évaluation est répartie également entre ses lignes de grille, et chaque ligne est comptée sous son PLO. A4 fait exception : ses huit lignes portent les parts indiquées dans ASSESSMENT_WEIGHTS.md. A1 n'a pas de ligne de grille et figure comme propre au cours.",
               own="Propre au cours (sans ligne du programme)", lvl="Niveaux : le travail de GNG 3100 est attendu au niveau 3. Le travail de SYS 5186 est attendu au niveau 4. Chaque document de consignes dit à quoi ressemblent les deux niveaux dans cette évaluation.", gap="Le résultat LO 3 (réglementation canadienne) est travaillé en classe aux semaines 3 et 4 (licences de spectre et de télédétection ; réduction des débris, lancement et immatriculation, contrôle des exportations), chaque obligation étant rédigée comme une exigence avec sa vérification. Il est évalué dans la PDR (les licences dans la section de niveau supérieur, les exigences réglementaires sous la ligne 1.3) et par la ligne 4.3 de la grille dans le portfolio."),
}


def rows_of(k: str) -> dict:
    """Rubric rows of an assessment with their shares, from schedule.yaml (tools/course_data.py)."""
    return SCHED["assessments"][k]["rubric_rows"]


def per_plo(code: str) -> dict:
    tot = defaultdict(float)
    for k in A:
        w = SCHED["assessments"][k]["weight"][code]
        rows = rows_of(k)
        if not rows:
            tot["own"] += w
        for r, pts in rows.items():
            tot[OUT["clos"][r]["plo"]] += w * pts / sum(rows.values())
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
        rows = "; ".join(f"{r} {OUT['clos'][r][lang]} ({OUT['clos'][r]['plo']})" for r in rows_of(k)) or "–"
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
    o = ["# Assessment weights, winter 2027", "",
         "Approved by the owner on 11 December 2026. The November 2026 scheme (A1 to A9 in `design/configs/outcomes/orbit_north_outcomes.yaml` and `design/moodle/course/assessments.yaml`) is kept: the same nine assessments, the same identifiers, adapted to the sequence in the brief of 11 December. The syllabus, the briefs, `schedule.yaml` and the Moodle pages take their figures from `assessments_block()` in `tools/build_schedule.py` and the rubric rows from `tools/course_data.py`, so one edit there and a rebuild changes them everywhere.", "",
         "| | November 2026 | GNG | SYS | Winter 2027 | GNG | SYS | What changed and why |", "|---|---|---:|---:|---|---:|---:|---|"]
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
          "- Row 1.3 (Integration & verification) is assessed in the PDR (A4): the design weeks now produce a verification matrix and a test plan, which the report carries in section 1.1 and in its annex.",
          "- The reflection in week 6 adds rubric row 6.2 to A4. Parts B and C of the reflection (feedback on the tool and the course) are not marked for content.",
          "- The weights of SYS 5186 differ from GNG 3100 in A3, A5, A8 and A9. What SYS 5186 adds in each assessment, and what levels 3 and 4 look like there, is in the table below and on every brief. GNG 3100 work is expected at programme level 3, SYS 5186 at level 4.",
          "- The syllabus carries no late or missed-work policy (owner ruling).", "",
          "## Inside A4 (25 %): the rubric rows and their shares", "",
          "The presentation (10 %) and the report (10 %) are marked together on seven rows; the individual reflection (5 %) on row 6.2. Before the ruling the 20 % was split equally over six rows (3.33 % each). With row 1.3 added, six rows carry 3 % and Risk management carries 2 %, because the risk register is also marked through the weekly logs.", "",
          "| Row | | PLO | Share of the course grade | Marked in |", "|---|---|---|---:|---|"]
    for r, pts in rows_of("A4").items():
        o.append(f"| {r} | {OUT['clos'][r]['en']} | {OUT['clos'][r]['plo']} | {pts} % | {'individual reflection' if r == '6.2' else 'presentation and report'} |")
    o += ["| | **Total** | | **25 %** | |", "",
          "## What differs for graduate students", "",
          "| | Same for both codes | SYS 5186 adds | Level 3 here (GNG 3100) | Level 4 here (SYS 5186) |", "|---|---|---|---|---|"]
    for k in A:
        d = SCHED["assessments"][k]["differs"]
        o.append(f"| {k} | {d['same']['en']} | {d['adds']['en']} | {d['l3']['en']} | {d['l4']['en']} |")
    o += ["",
          "## Share of the grade per programme outcome (for the Learning Facts label)", "",
          "Each assessment's weight is split equally over its rubric rows (A4: the shares above) and each row counted under its PLO.", "",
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
