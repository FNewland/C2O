#!/usr/bin/env python3
"""Brightspace: the course's submission folders, groups, rubrics, grade items and dates as one
Brightspace-format package (the format of "Export as Brightspace Package").

    python3 tools/build_brightspace_d2l.py            # writes build/brightspace/
    python3 tools/build_brightspace_d2l.py --check    # builds in memory and runs the consistency checks

The format is modelled on an export of the course shell made on 12 December 2026 (one assignment
with a start date, a due date, a release condition, a rubric and a grade item). Only elements and
attributes seen in exports of that shell are written. A first package was imported there the same
day: folders, dates, group folders, release conditions and rubric associations all came through.
The export made after that import showed how a grade item names its category, so the categories
and their weights are now written too.

Design (owner, 12 December 2026)
  - Two cohorts, each a group category with one group: GNG (GNG 3100) and SYS (SYS 5186). Every
    submission has a folder per cohort, shown only to that cohort, because the weights of four
    assessments and the points of every rubric differ between the two.
  - Rubrics are the MSE program rubric rows mapped to each assessment (schedule.yaml), one rubric
    per cohort with the same wording. The level expected (3 for GNG 3100, 4 for SYS 5186) earns
    80 %: one level above 100 %, one below 60 %, two below 40 %. In points out of 5 per row:
    4 at the expected level, so SYS 5186 scores its level number and GNG 3100 its level plus one.
  - Class-wide and team files are uploaded once, by SYS 5186 students. The GNG 3100 folder of the
    same work exists for the mark and the feedback and says that nothing is to be uploaded.
  - PDR presentation and report: group folders on the cohort (one mark per cohort).
    Mission review: group folders on the ops team within the cohort (Garnet and Grey).
  - Everything a student reads is in English and French.

No student data is involved: this is the empty structure only.
"""
from __future__ import annotations

import argparse
import csv
import html
import io
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_brightspace_package as cc  # noqa: E402  (folders(), when_en(), when_fr())

OUT = HERE / "build" / "brightspace"
NAME = "ORBIT_NORTH_W27_brightspace"
RUBRICS = HERE.parents[2] / "configs" / "outcomes" / "mse_clo_rubrics.yaml"
RC = "on27w"                       # prefix of every resource code in the package

COHORTS = [  # key, label, schedule key, level expected
    ("GNG", "GNG 3100", "GNG3100", 3),
    ("SYS", "SYS 5186", "SYS5186", 4),
]
UPLOADS = "SYS"                    # the cohort that uploads class-wide and team files
LEVEL_FR = "Niveau"

# The two further portfolio criteria of SYS 5186 (templates/portfolio_brief_grad.*.md): only levels 3 and 4 are worded.
PORTFOLIO_EXTRA = [
    {"name": {"en": "Use of the literature (LO G4)", "fr": "Usage de la littérature (LO G4)"},
     "levels": {3: {"en": "Sources are relevant, cited correctly and used to explain what happened",
                    "fr": "Les sources sont pertinentes, citées correctement et servent à expliquer ce qui s'est passé"},
                4: {"en": "Sources are compared with each other and with the evidence; the review says where practice in the course departed from the literature and judges whether that was justified",
                    "fr": "Les sources sont comparées entre elles et aux éléments recueillis ; l'examen dit où la pratique du cours s'est écartée de la littérature et juge si c'était justifié"}}},
    {"name": {"en": "The improvement proposal (LO G3)", "fr": "La proposition d'amélioration (LO G3)"},
     "levels": {3: {"en": "A specific change, argued from evidence, with a way to check it",
                    "fr": "Un changement précis, défendu à partir d'éléments, avec un moyen de le vérifier"},
                4: {"en": "The proposal accounts for what it costs other roles or positions, considers an alternative, and could be adopted by the next class as written",
                    "fr": "La proposition tient compte de ce qu'elle coûte aux autres rôles ou postes, envisage une autre option, et pourrait être adoptée telle quelle par la prochaine classe"}}},
]

# Short French name of each kind of folder (the schedule's French titles are whole sentences).
FOLDER_FR = {"Readiness form": "Formulaire de préparation", "Decision log": "Journal des décisions", "MCR slides": "Diapositives de la MCR",
             "PDR presentation": "Diaporama de la PDR", "PDR report": "Rapport de la PDR", "Individual reflection": "Réflexion individuelle",
             "First-pass log": "Journal du premier passage", "Observation log": "Journal d'observation",
             "Observer critique": "Rapport de critique", "Mission review": "Revue de mission", "Portfolio": "Portfolio réflexif"}

# rubric per kind of submission: (rubric key, rows). A4's team rubric leaves out 6.2, which is the reflection's row.
A4_TEAM = ["1.2", "1.3", "3.1", "3.2", "3.4", "2.4", "4.4"]


def e(s) -> str:
    return html.escape(str(s), quote=True)


def utc(iso: str, end_of_minute: bool = False) -> str:
    d = datetime.fromisoformat(iso).astimezone(timezone.utc)
    if end_of_minute and d.second == 0 and datetime.fromisoformat(iso).minute == 59:
        d = d.replace(second=59)          # 23:59 means to the end of that minute, as Brightspace stores it
    return d.strftime("%Y-%m-%dT%H:%M:%S")


def points(level: int, expected: int) -> int:
    return max(0, min(5, 4 + level - expected))


def rubric_rows(data: dict, a: str, part: str | None) -> list[str]:
    if a == "A4":
        return ["6.2"] if part == "reflection" else A4_TEAM
    return list((data["assessments"][a].get("rubric_rows") or {}).keys())


class Pack:
    """Builds every file of the package and keeps the cross-references in one place."""

    def __init__(self, data: dict, clo: dict):
        self.data, self.clo = data, clo
        self.fs = cc.folders(data)
        self.ids = iter(range(1, 100000))
        self.level_ids = iter(range(900001, 999999))
        self.rubrics: dict[tuple, dict] = {}      # (rubric key, cohort) -> {id, rc, name, rows, total}
        self.folders: list[dict] = []
        self.items: list[dict] = []               # grade items
        self.conditions: list[tuple[str, str]] = []   # (condition rc, group category rc)
        self.categories: list[dict] = []          # grade categories: one per assessment (A4: per part) and cohort
        self.cat = {"GNG": f"{RC}-gc-gng", "SYS": f"{RC}-gc-sys", "TEAMS": f"{RC}-gc-teams",
                    "OPS_GNG": f"{RC}-gc-ops-gng", "OPS_SYS": f"{RC}-gc-ops-sys"}
        self._plan()

    # ── rubrics ─────────────────────────────────────────────────────────────────────
    def rubric(self, key: str, rows: list[str], cohort: tuple, title: dict, extra: list[dict] = ()) -> dict:
        k = (key, cohort[0])
        if k not in self.rubrics:
            self.rubrics[k] = {"id": len(self.rubrics) + 1, "rc": f"{RC}-rub-{key.lower()}-{cohort[0].lower()}",
                               "name": f"{key} {title['en']} - {title['fr']} ({cohort[1]})",
                               "rows": rows, "extra": list(extra), "cohort": cohort,
                               "total": 5 * (len(rows) + len(extra))}
        return self.rubrics[k]

    def rubric_xml(self, r: dict) -> str:
        expected = r["cohort"][3]
        top = 5 if expected == 4 else 4                     # GNG 3100: level 4 already earns the full 5 points
        levels = [0] + list(range(1, top + 1))
        names = self.clo["levels"]
        ids = {lv: next(self.level_ids) for lv in levels}

        def lname(lv: int) -> str:
            if lv == 0:
                return "0 · Not shown - Non démontré"
            more = " (or above - ou plus)" if lv == top and top < 5 else ""
            return f"{lv} · {names[lv]['en']} - {names[lv]['fr']}{more}"

        def cell(lv: int, text: dict | None) -> str:
            if lv == 0:
                d = "<p>Nothing handed in on this row.</p><p lang=\"fr\">Rien de remis pour cette ligne.</p>"
            elif text:
                d = f"<p>{e(text['en'])}</p><p lang=\"fr\">{e(text['fr'])}</p>"
            else:
                d = ""
            desc = (f'<description text_type="text/html"><text>{e(d)}</text></description>' if d
                    else '<description text_type="text"><text /></description>')
            return f'<cell level_id="{ids[lv]}" cell_value="">{desc}<feedback text_type="text"><text /></feedback></cell>'

        crit = []
        for n, row in enumerate(r["rows"], 1):
            c = self.clo["clos"][row]
            crit.append(f'<criterion name="{e(row + " " + c["name"]["en"] + " - " + c["name"]["fr"])}" sort_order="{n}"><cells>'
                        + "".join(cell(lv, c["levels"].get(lv)) for lv in levels) + "</cells></criterion>")
        for n, x in enumerate(r["extra"], len(r["rows"]) + 1):
            crit.append(f'<criterion name="{e(x["name"]["en"] + " - " + x["name"]["fr"])}" sort_order="{n}"><cells>'
                        + "".join(cell(lv, x["levels"].get(lv)) for lv in levels) + "</cells></criterion>")
        nrows = len(crit)
        order = {lv: len(levels) - i for i, lv in enumerate(levels)}        # highest level first
        lv_xml = "".join(f'<level name="{e(lname(lv))}" sort_order="{order[lv]}" level_value="{points(lv, expected) if lv else 0}.000000000" level_id="{ids[lv]}" />'
                         for lv in levels)
        ov_xml = "".join(
            f'<overall_level name="{e(lname(lv))}" sort_order="{order[lv]}" range_start_value="{(points(lv, expected) if lv else 0) * nrows}.000000000">'
            '<description text_type="text"><text /></description><feedback text_type="text"><text /></feedback></overall_level>'
            for lv in levels)
        return (f'<rubric id="{r["id"]}" resource_code="{r["rc"]}" name="{e(r["name"])}" type="1" scoring_method="2" '
                'display_levels_in_des_order="True" state="0" visibility="0" uses_overall_score="True" has_manual_alignment="False" '
                'score_visible_to_assessed_users="True" enabled_feedback_copy="False" usage_restrictions="Competency,ePortfolio">'
                f'<description text_type="text/html"><text>{e(self.rubric_note(r))}</text></description>'
                f'<criteria_groups><criteria_group name="Criteria - Critères" sort_order="1"><level_set><levels>{lv_xml}</levels></level_set>'
                f'<criteria>{"".join(crit)}</criteria></criteria_group></criteria_groups>'
                f'<overall_level_set><overall_levels>{ov_xml}</overall_levels></overall_level_set></rubric>')

    @staticmethod
    def rubric_note(r: dict) -> str:
        lab, exp = r["cohort"][1], r["cohort"][3]
        return (f"<p>{lab}: level {exp} is the level expected and earns 4 points out of 5 on a row (80 %). "
                "Rows are from the Master of Systems Engineering program rubrics.</p>"
                f"<p lang=\"fr\">{lab} : le niveau {exp} est le niveau attendu et vaut 4 points sur 5 par ligne (80 %). "
                "Les lignes viennent des grilles du programme de maîtrise en ingénierie des systèmes.</p>")

    # ── folders, grade items, conditions ────────────────────────────────────────────
    def _plan(self) -> None:
        A = self.data["assessments"]
        part_of = {"W06 PDR presentation": "presentation", "W06 PDR report": "report", "W06 Individual reflection": "reflection"}
        sort = 0
        for f in self.fs:
            a, part = f["assessment"], part_of.get(f["folder"])
            rows = rubric_rows(self.data, a, part)
            for co in COHORTS:
                sort += 1
                key, lab = co[0], co[1]
                slug = cc.slug(f["folder"]) + "-" + key.lower()
                rub = None
                if rows:
                    if a == "A4":
                        rkey, title = ("A4R", {"en": "PDR individual reflection", "fr": "Réflexion individuelle de la PDR"}) if part == "reflection" \
                            else ("A4", {"en": "PDR presentation and report", "fr": "Présentation et rapport de la PDR"})
                    else:
                        rkey, title = a, {"en": A[a]["title"]["en"].split(":")[0].split(" (")[0], "fr": A[a]["title"]["fr"].split(":")[0].split(" (")[0]}
                    rub = self.rubric(rkey, rows, co, title, PORTFOLIO_EXTRA if (a == "A9" and key == "SYS") else ())
                out_of = rub["total"] if rub else 1
                team = f["who"] == "team"
                group_cat = None
                if team:
                    group_cat = self.cat[f"OPS_{key}"] if a == "A8" else self.cat[key]
                cond = f"{RC}-cond-{slug}"
                self.conditions.append((cond, self.cat[key]))
                gi = f"{RC}-gi-{slug}"
                name = f"{f['folder']} - {FOLDER_FR[f['folder'][4:]]} ({lab})"      # no "/": Brightspace refuses it in an assignment name
                self.items.append({"rc": gi, "name": name, "out_of": out_of, "assessment": a, "cohort": key, "part": part})
                self.folders.append({**f, "name": name, "rc": f"{RC}-db-{slug}", "cohort": co, "team": team, "group_cat": group_cat,
                                     "rubric": rub, "out_of": out_of, "grade_item": gi, "cond": cond, "sort": sort,
                                     "uploads": (not team) or key == UPLOADS})
        for co in COHORTS:                      # A6, the operator session: marked in class, no folder
            self.rubric("A6", rubric_rows(self.data, "A6", None), co,
                        {"en": "Simulation, operator session", "fr": "Simulation, séance d'opération"})
            self.items.append({"rc": f"{RC}-gi-a6-operator-session-{co[0].lower()}",
                               "name": f"W10-W11 Operator session - Séance d'opération ({co[1]})",
                               "out_of": self.rubrics[("A6", co[0])]["total"], "assessment": "A6", "cohort": co[0], "part": None})
        self._categories()

    CAT_FR = {"A1": "Formulaire de préparation", "A2": "Revue de concept de mission", "A3": "Journaux des décisions",
              "A4presentation": "Présentation de la PDR", "A4report": "Rapport de la PDR", "A4reflection": "Réflexion de la PDR",
              "A5": "Journaux de formation à l'exploitation", "A6": "Simulation, séance d'opération", "A7": "Rapports de critique",
              "A8": "Revue de mission en équipe", "A9": "Portfolio réflexif"}
    CAT_EN = {"A1": "Readiness form", "A2": "Mission Concept Review", "A3": "Decision logs", "A4presentation": "PDR presentation",
              "A4report": "PDR report", "A4reflection": "PDR reflection", "A5": "Operations training logs",
              "A6": "Simulation, operator session", "A7": "Observer critiques", "A8": "Team mission review", "A9": "Reflective portfolio"}

    def _categories(self) -> None:
        """One weighted category per assessment and cohort, its items sharing the weight evenly. The PDR is three
        categories (presentation 10, report 10, reflection 5), so that no category needs unequal items."""
        A = self.data["assessments"]
        order = [("A1", None), ("A2", None), ("A3", None), ("A4", "presentation"), ("A4", "report"), ("A4", "reflection"),
                 ("A5", None), ("A6", None), ("A7", None), ("A8", None), ("A9", None)]
        for co in COHORTS:
            for a, part in order:
                key = a + (part or "")
                w = next(x["points"] for x in A["A4"]["parts"] if x["id"] == part) if a == "A4" else A[a]["weight"][co[2]]
                mine = [it for it in self.items if it["assessment"] == a and it["part"] == part and it["cohort"] == co[0]]
                assert mine, (a, part, co[0])
                cat = {"rc": f"{RC}-gcat-{key.lower()}-{co[0].lower()}", "weight": w, "items": mine, "cohort": co,
                       "name": f"{a} {self.CAT_EN[key]} - {self.CAT_FR[key]} ({co[1]})"}
                for it in mine:
                    it["category"] = cat
                self.categories.append(cat)

    def instructions(self, f: dict) -> str:
        lab, other = f["cohort"][1], next(c[1] for c in COHORTS if c[0] == UPLOADS)
        note = ""
        if f["team"] and not f["uploads"]:
            note = (f"<p><strong>{lab}: nothing to upload here.</strong> The {other} students upload this file for everyone. "
                    "Your mark and feedback for it appear in this folder.</p>"
                    f"<p lang=\"fr\"><strong>{lab} : rien à téléverser ici.</strong> Les étudiantes et étudiants de {other} téléversent ce fichier pour tout le monde. "
                    "Votre note et vos commentaires apparaîtront dans ce dossier.</p><hr>")
        elif f["team"]:
            who = "of each ops team (Garnet, Grey)" if f["assessment"] == "A8" else "of the class"
            qui = "de chaque équipe d'opérations (Garnet, Grey)" if f["assessment"] == "A8" else "de la classe"
            note = (f"<p><strong>One {lab} student {who} uploads the file.</strong> It counts for everyone, including the students of the other course code, who do not upload.</p>"
                    f"<p lang=\"fr\"><strong>Une étudiante ou un étudiant de {lab} {qui} téléverse le fichier.</strong> Il compte pour tout le monde, y compris pour les personnes inscrites à l'autre code de cours, qui ne téléversent rien.</p><hr>")
        g = dict(f)
        if f["cohort"][0] != "SYS":
            g["adds"] = {}
        return note + cc.body(g)

    def dropbox_xml(self) -> str:
        out = []
        for n, f in enumerate(self.folders, 1):
            grp = f' folder_group_type_rc="{f["group_cat"]}"' if f["group_cat"] else ""
            assoc = (f'<d2l_2p0:associations><d2l_2p0:rubric isDefault="false">{f["rubric"]["id"]}</d2l_2p0:rubric></d2l_2p0:associations>'
                     if f["rubric"] else "")
            out.append(
                f'<folder name="{e(f["name"])}" id="{n}" submission_type="0" completion_type="0" allowable_file_type="0" '
                f'folder_type="{1 if f["group_cat"] else 2}"{grp} sort_order="{f["sort"]}" out_of="{f["out_of"]}.000000000" '
                f'grade_item="{f["grade_item"]}" folder_is_retricted="false" files_per_submission="0" '
                f'submissions="{3 if f["group_cat"] else 4}" ai_human_origin="0" resource_code="{f["rc"]}" is_hidden="false" '
                f'condition_set="{f["cond"]}" is_anonymous="false">{assoc}<blti xmlns="asset_processors" />'
                f'<instructions text_type="text/html"><text>{e(self.instructions(f))}</text></instructions>'
                f'<availability_start><availability_date>{utc(f["opens"])}</availability_date><availability_type>0</availability_type></availability_start>'
                f'<date_due>{utc(f["due"], True)}</date_due></folder>')
        return '<dropbox xmlns:d2l_2p0="http://desire2learn.com/xsd/d2lcp_v2p0">' + "".join(out) + "</dropbox>"

    def rubrics_xml(self) -> str:
        return '<rubrics schemaversion="v2011">' + "".join(self.rubric_xml(r) for r in self.rubrics.values()) + "</rubrics>"

    def conditions_xml(self) -> str:
        return ("<conditional_release>" + "".join(
            f'<condition_set resource_code="{c}" tool="2000" operator="1"><condition condition_type="7" group_category="{g}" operator="0" /></condition_set>'
            for c, g in self.conditions) + "</conditional_release>")

    def groups_xml(self) -> str:
        def gt(rc, name, groups):
            return (f'<group_type resource_code="{rc}" name="{e(name)}" description="" description_is_html="True" enrollment_type="0" '
                    f'max_number_of_groups="{len(groups)}" max_users_per_group="" group_name_prefix="Group" group_code_prefix="grp_" '
                    'description_visible_to_enrollees="False" auto_enroll="False" randomize_enrollments="False" '
                    'self_enrollment_start_date="" self_enrollment_expiry_date="" allocate_after_expiry="False" has_locker="False">'
                    + "".join(f'<group resource_code="{rc}-{i}" name="{e(g)}" description="" description_is_html="True" />' for i, g in enumerate(groups, 1))
                    + "</group_type>")
        return ("<groups>" + gt(self.cat["GNG"], "GNG", ["GNG 3100"]) + gt(self.cat["SYS"], "SYS", ["SYS 5186"])
                + gt(self.cat["TEAMS"], "GarnetAndGrey", ["Garnet", "Grey"])
                + gt(self.cat["OPS_GNG"], "Ops teams GNG", ["Garnet (GNG 3100)", "Grey (GNG 3100)"])
                + gt(self.cat["OPS_SYS"], "Ops teams SYS", ["Garnet (SYS 5186)", "Grey (SYS 5186)"]) + "</groups>")

    def grades_xml(self) -> str:
        """Categories and items as the course shell exports them (12 December 2026, third export): an item names its
        category by the category's identifier in <category_id>, a category spreads its weight evenly with
        WeightDistributionType 2, and an item's <max_grade> is its share of the category in per cent."""
        n = 0
        cats, items = [], []
        for c in self.categories:
            n += 1
            cid = 700000 + n
            cats.append(
                f'<category id="{n}" identifier="{cid}" resource_code="{c["rc"]}"><name>{e(c["name"])}</name><short_name />'
                f'<sort_order>{n}</sort_order><show_average>false</show_average><show_distribution>false</show_distribution>'
                '<description text_type="text/html" is_displayed="false" /><is_active>true</is_active>'
                f'<scoring><weight>{c["weight"]}</weight><can_exceed_weight>false</can_exceed_weight><WeightDistributionType>2</WeightDistributionType>'
                '<is_auto_pointed>false</is_auto_pointed><high_non_bonus_drop>0</high_non_bonus_drop><low_non_bonus_drop>0</low_non_bonus_drop>'
                '<max_item_points>10</max_item_points><exclude_from_final_grade_calc>false</exclude_from_final_grade_calc></scoring></category>')
            share = 100 / len(c["items"])
            share_s = str(int(share)) if share == int(share) else f"{share:.2f}"
            for it in c["items"]:
                n += 1
                items.append(
                    f'<item id="{n}" identifier="{700000 + n}" dates_in_calendar="false" resource_code="{it["rc"]}"><category_id>{cid}</category_id>'
                    f'<name>{e(it["name"])}</name><short_name /><sort_order>{n}</sort_order><show_average>false</show_average>'
                    '<show_distribution>false</show_distribution><description text_type="text/html" is_displayed="false" /><type_id>1</type_id>'
                    f'<is_active>true</is_active><scoring><can_exceed_weight>false</can_exceed_weight><out_of>{it["out_of"]}</out_of><is_bonus>false</is_bonus>'
                    f'<max_grade>{share_s}</max_grade><exclude_from_final_grade_calc>false</exclude_from_final_grade_calc>'
                    '<is_milestone_grade>false</is_milestone_grade></scoring></item>')
        # schemes and configuration exactly as the course shell exported them, so the import changes neither
        return ('<grades xmlns:d2l_2p0="http://desire2learn.com/xsd/d2lcp_v2p0"><schemes default_scheme_identifier="2">'
                '<scheme identifier="2" name="uOttawa Alpha" short_name="uoAlpha" is_valid="true" is_org_scheme="true" />'
                '<scheme identifier="1761" name="uOttawa Num10" short_name="uON10" is_valid="true" is_org_scheme="true" /></schemes>'
                '<configuration><calculation_options auto_update_final_grade="1" grading_system="1" include_empty_grades_in_final="0" '
                'release_adjusted_grade="1" auto_release_final_grade="1" /><org_unit_display_options decimals_displayed="2" show_points="1" '
                'show_colour="0" show_symbol="1" show_weighted="1" decimals_displayed_my_grades="2" max_characters="50" show_final_grade_calc="0" />'
                f'</configuration><categories>{"".join(cats)}</categories><items>{"".join(items)}</items></grades>')

    def manifest_xml(self) -> str:
        course = f"{' / '.join(self.data['course']['codes'])} {self.data['course']['name']}: submissions - remises"
        org, res = [], []
        cid = iter(range(1, 100000))
        by_week: dict[int, list[dict]] = {}
        for f in self.folders:
            by_week.setdefault(f["week"], []).append(f)
        for wk in sorted(by_week):
            m = next(cid)
            sub = []
            for f in by_week[wk]:
                i = next(cid)
                sub.append(
                    f'<item identifier="ON27_{i}" identifierref="RES_CONTENT_ON27_{i}" d2l_2p0:id="{i}" d2l_2p0:resource_code="{RC}-ct-{i}" '
                    f'description="" completion_type="2" resource_type_key="D2L.LE.Dropbox.Dropbox" date_start="{utc(f["opens"])}" '
                    f'date_due="{utc(f["due"], True)}" condition_set="{f["cond"]}" d2l_2p0:ai_human_origin="0"><title>{e(f["name"])}</title></item>')
                res.append(f'<resource identifier="RES_CONTENT_ON27_{i}" type="webcontent" d2l_2p0:material_type="contentlink" d2l_2p0:link_target="_self" '
                           f'href="/d2l/common/dialogs/quickLink/quickLink.d2l?ou={{orgUnitId}}&amp;type=dropbox&amp;rCode={f["rc"]}" title="" />')
            org.append(f'<item identifier="ON27_{m}" identifierref="RES_CONTENT_ON27_{m}" d2l_2p0:id="{m}" d2l_2p0:resource_code="{RC}-ct-{m}" '
                       f'description="" completion_type="2" d2l_2p0:ai_human_origin="0"><title>{e(f"Week {wk} - Semaine {wk}: submissions - remises")}</title>'
                       + "".join(sub) + "</item>")
            res.append(f'<resource identifier="RES_CONTENT_ON27_{m}" type="webcontent" d2l_2p0:material_type="contentmodule" d2l_2p0:link_target="" href="" title="" />')
        for ident, mt, href in [("res_dropbox", "d2ldropbox", "dropbox_d2l.xml"), ("res_rubrics", "d2lrubrics", "rubrics_d2l.xml"),
                                ("res_grades", "d2lgrades", "grades_d2l.xml"), ("res_conditionalrelease", "d2lconditionalrelease", "conditionalrelease_d2l.xml"),
                                ("res_groups", "d2lgroups", "groups_d2l.xml")]:
            res.append(f'<resource identifier="{ident}" type="webcontent" d2l_2p0:material_type="{mt}" d2l_2p0:link_target="" href="{href}" title="" />')
        return ('<manifest identifier="D2L_ON27W" xmlns:d2l_2p0="http://desire2learn.com/xsd/d2lcp_v2p0" '
                'xmlns:scorm_1p2="http://www.adlnet.org/xsd/adlcp_rootv1p2" xmlns:imsmd="http://www.imsglobal.org/xsd/imsmd_rootv1p2p1" '
                'xmlns="http://www.imsglobal.org/xsd/imscp_v1p1"><metadata><imsmd:lom><imsmd:general><imsmd:title>'
                f'<imsmd:langstring xml:lang="en-ca">{e(course)}</imsmd:langstring></imsmd:title><imsmd:language>en-ca</imsmd:language>'
                '</imsmd:general></imsmd:lom></metadata><organizations default="d2l_orgs"><organization identifier="d2l_org">'
                + "".join(org) + "</organization></organizations><resources>" + "".join(res) + "</resources></manifest>")

    # ── output ──────────────────────────────────────────────────────────────────────
    def files(self) -> dict[str, str]:
        decl = '<?xml version="1.0" encoding="UTF-8"?>'
        return {"imsmanifest.xml": decl + self.manifest_xml(), "dropbox_d2l.xml": decl + self.dropbox_xml(),
                "rubrics_d2l.xml": decl + self.rubrics_xml(), "grades_d2l.xml": decl + self.grades_xml(),
                "conditionalrelease_d2l.xml": decl + self.conditions_xml(), "groups_d2l.xml": decl + self.groups_xml()}

    def zip_bytes(self) -> bytes:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for name, text in self.files().items():
                zi = zipfile.ZipInfo(name, date_time=(2026, 12, 12, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(zi, b"\xef\xbb\xbf" + text.encode("utf-8"))      # BOM, as Brightspace writes its own files
        return buf.getvalue()

    def check(self) -> list[str]:
        """Every reference inside the package resolves, and nothing is written that the model export did not show."""
        import xml.dom.minidom as md
        bad = []
        fl = self.files()
        for name, text in fl.items():
            try:
                md.parseString(text.encode("utf-8"))
            except Exception as ex:      # noqa: BLE001
                bad.append(f"{name}: not well-formed ({ex})")
        gi = {i["rc"] for i in self.items}
        cond = {c for c, _ in self.conditions}
        cats = set(self.cat.values())
        rub = {r["id"] for r in self.rubrics.values()}
        if len(gi) != len(self.items):
            bad.append("grade item codes repeat")
        for f in self.folders:
            if f["grade_item"] not in gi:
                bad.append(f"{f['name']}: grade item missing")
            if f["cond"] not in cond:
                bad.append(f"{f['name']}: condition missing")
            if f["group_cat"] and f["group_cat"] not in cats:
                bad.append(f"{f['name']}: group category missing")
            if f["rubric"] and f["rubric"]["id"] not in rub:
                bad.append(f"{f['name']}: rubric missing")
            if len(f["name"]) > 128:
                bad.append(f"{f['name']}: name longer than 128 characters")
        if any(g not in cats for _, g in self.conditions):
            bad.append("a condition names a group category that is not in the package")
        if any("/" in x for x in [f["name"] for f in self.folders] + [i["name"] for i in self.items] + [c["name"] for c in self.categories]
               + [r["name"] for r in self.rubrics.values()]):
            bad.append('a name contains "/"')
        if any("category" not in it for it in self.items):
            bad.append("a grade item has no category")
        for co in COHORTS:
            if sum(c["weight"] for c in self.categories if c["cohort"][0] == co[0]) != 100:
                bad.append(f"{co[1]}: category weights do not add up to 100")
        names = [f["name"] for f in self.folders]
        if len(set(names)) != len(names):
            bad.append("folder names repeat")
        known = {"folder": {"name", "id", "submission_type", "completion_type", "allowable_file_type", "folder_type", "folder_group_type_rc",
                            "sort_order", "out_of", "grade_item", "folder_is_retricted", "files_per_submission", "submissions",
                            "ai_human_origin", "resource_code", "is_hidden", "condition_set", "is_anonymous"}}
        used = set(re.findall(r' ([a-z_]+)="', re.search(r"<folder [^>]*>", fl["dropbox_d2l.xml"]).group(0)))
        if not used <= known["folder"]:
            bad.append(f"folder attributes not in the model export: {sorted(used - known['folder'])}")
        return bad


def checklist(p: Pack, data: dict) -> str:
    L = ["# Brightspace package: import and what to finish by hand", "",
         f"Package: `{NAME}.zip`. Dates and settings of every folder: `{NAME}_dates.csv`.", "",
         "The format is the one Brightspace writes for its own exports. A first version of this package was imported into the course "
         "shell on 12 December 2026: the folders, dates, group folders, release conditions, rubrics and their links all arrived. "
         "This version adds the grade categories and their weights and takes the \"/\" out of every name. It has not been imported yet.", "",
         "## Before importing: clear the first import", "",
         "Brightspace does not merge an import with what is there: importing over the first version gives everything twice. Delete, in this order:", "",
         "1. **Assignments.** Select all, More Actions, Delete. (Folders must go before their rubrics and grade items can.)",
         "2. **Grades**, Manage Grades. More Actions, Delete: every grade item, then TestCategory.",
         "3. **Rubrics.** Each of the 18 imported rubrics and TestRubric: set to Archived or Draft if Delete is not offered, then delete.",
         "4. **Groups.** Delete every category: GNG (twice), SYS, GarnetAndGrey (twice), Ops teams GNG, Ops teams SYS.",
         "5. **Content.** Delete the twelve weekly modules. Keep your Introduction module.", "",
         "## Import", "",
         "Course Admin, Import/Export/Copy Components, Import Components, from a course package. Upload the zip, choose Import All Components.", "",
         "## Check after the import", "",
         f"- Assignments: {len(p.folders)} folders, two per submission (GNG 3100 and SYS 5186), each with a start date, a due date and, except the readiness form, a rubric. "
         "Six are group assignments: the PDR presentation and report (by cohort) and the mission review (by ops team within the cohort).",
         f"- Rubrics: {len(p.rubrics)}. The expected level (3 for GNG 3100, 4 for SYS 5186) is worth 4 of 5 on each row.",
         "- Groups: categories GNG, SYS, GarnetAndGrey, Ops teams GNG, Ops teams SYS, all empty.",
         f"- Grades: {len(p.categories)} categories and {len(p.items)} items. Each cohort's categories add up to 100 %, so Brightspace reports a total of 200 %: "
         "that is expected with two cohorts in one grade book. Keep the setting that leaves ungraded items out of the final grade, so a student is graded on their own cohort's items only.",
         "- Maximum points of an item: 5 for each row of its rubric (1 for the readiness form). The weight of an item is its equal share of its category.",
         "- Content: one module per week linking to that week's folders.", "",
         "| Category | Weight GNG 3100 | Weight SYS 5186 | Items per cohort |", "|---|---|---|---|"]
    half = len(p.categories) // 2
    for cg, cs in zip(p.categories[:half], p.categories[half:]):
        L.append(f"| {cg['name'].rsplit(' (', 1)[0]} | {cg['weight']} % | {cs['weight']} % | {len(cg['items'])} |")
    L += ["", "## Finish by hand", "",
          "1. **Enrol the students in the groups.** Everyone in GNG 3100 or SYS 5186 (category GNG or SYS): a student in neither sees no folder. "
          "After the ops teams are formed in week 7: Garnet or Grey in GarnetAndGrey, and the same team in Ops teams GNG or Ops teams SYS.",
          "2. **The PDR's rubric rows.** Brightspace gives every row of a rubric the same points, so Risk management (3.4) counts as much as the other six rows of the PDR; "
          "the course pack gives it 2 % against 3 %. Adjust by hand if the difference matters.",
          "3. **A6, the operator session,** has a grade item and a rubric per cohort and no folder: it is marked in class.",
          "4. **A team with no SYS 5186 student** has nobody to upload its mission review. Ask one GNG 3100 member to send the file to you, or move one upload by hand.",
          "5. **The traffic-light survey** is not in the package: one anonymous survey, reused each week."]
    return "\n".join(L) + "\n"


def dates_csv(p: Pack) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["Folder", "Week", "Cohort", "Type", "Who uploads", "Start (Ottawa)", "Due (Ottawa)", "File name", "Assessment", "Rubric", "Out of"])
    for f in p.folders:
        o, d = datetime.fromisoformat(f["opens"]), datetime.fromisoformat(f["due"])
        typ = "individual" if not f["team"] else ("group: ops team in cohort" if f["assessment"] == "A8" else "group: cohort")
        w.writerow([f["name"], f["week"], f["cohort"][1], typ, "each student" if not f["team"] else ("one student" if f["uploads"] else "nobody (SYS 5186 uploads)"),
                    f"{o:%Y-%m-%d %H:%M}", f"{d:%Y-%m-%d %H:%M}", f["filename"], f["assessment"], f["rubric"]["name"] if f["rubric"] else "", f["out_of"]])
    return buf.getvalue()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    data = yaml.safe_load((HERE / "schedule.yaml").read_text(encoding="utf-8"))
    clo = yaml.safe_load(RUBRICS.read_text(encoding="utf-8"))
    p = Pack(data, clo)
    bad = p.check()
    if bad:
        print("\n".join(bad), file=sys.stderr)
        return 1
    if a.check:
        print(f"{len(p.folders)} folders, {len(p.rubrics)} rubrics, {len(p.items)} grade items: consistent")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{NAME}.zip").write_bytes(p.zip_bytes())
    (OUT / f"{NAME}_dates.csv").write_text(dates_csv(p), encoding="utf-8")
    (OUT / f"{NAME}_CHECKLIST.md").write_text(checklist(p, data), encoding="utf-8")
    print(f"{len(p.folders)} folders, {len(p.rubrics)} rubrics, {len(p.items)} grade items -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
