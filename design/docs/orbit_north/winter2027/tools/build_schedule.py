#!/usr/bin/env python3
"""Write schedule.yaml, the machine-readable spine of the winter 2027 offering.

    python3 design/docs/orbit_north/winter2027/tools/build_schedule.py          # write
    python3 design/docs/orbit_north/winter2027/tools/build_schedule.py --check  # is the file current?

Every date and time is computed here from the first class day (zoneinfo, America/Toronto, so the
change to daylight time on 14 March 2027 is handled); nothing is typed by hand. The content of
each week (themes, videos, homework, what must be running) is the data below. Other packages read
schedule.yaml only.
"""
from __future__ import annotations

import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from new_videos import expanded as new_videos  # noqa: E402
from fr_typography import fr_typo  # noqa: E402
import course_data as CD  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "schedule.yaml"
TZ = ZoneInfo("America/Toronto")
FIRST_CLASS = date(2027, 1, 11)
NO_CLASS = {date(2027, 2, 15): {"en": "Reading week (14 to 20 February)", "fr": "Semaine de lecture (14 au 20 février)"},
            date(2027, 3, 29): {"en": "Easter break (26 to 29 March)", "fr": "Congé de Pâques (26 au 29 mars)"}}
CLASS_START, CLASS_END, NOTICE = time(17, 30), time(20, 30), time(20, 45)
WEEK1_OPENS = datetime(2027, 1, 4, 9, 0, tzinfo=TZ)
PORTFOLIO_DUE = datetime(2027, 4, 22, 23, 59, tzinfo=TZ)   # decided 11 December 2026 (Q2)


def class_days() -> list[date]:
    days, d = [], FIRST_CLASS
    while len(days) < 12:
        if d not in NO_CLASS:
            days.append(d)
        d += timedelta(days=7)
    return days


DAYS = class_days()


def at(d: date, t: time) -> datetime:
    return datetime.combine(d, t, tzinfo=TZ)


def iso(dt: datetime) -> str:
    return dt.isoformat(timespec="minutes")


def opens(week: int) -> datetime:
    """Default release: with the previous class's notice (20:45 on the previous class day)."""
    return WEEK1_OPENS if week == 1 else at(DAYS[week - 2], NOTICE)


def due(week: int) -> datetime:
    """Thursday 23:59 after the class of that week."""
    return at(DAYS[week - 1] + timedelta(days=3), time(23, 59))


def L(en: str, fr: str) -> dict:
    return {"en": en, "fr": fr_typo(fr)}


SEATS = ["team_leader", "systems_engineer", "mission_analyst", "payload_lead", "power_engineer",
         "aocs_engineer", "comms_engineer", "thermal_engineer", "structures_engineer",
         "propulsion_engineer", "cost_engineer"]
POSITIONS = ["flight_director", "eps_tcs", "aocs", "ttc", "payload_ops", "fdir_systems", "propulsion"]
BS = "brightspace"


def hw(id_, en, fr, what_en, what_fr, folder, filename, week, who="individual", assessment=None,
       due_at=None, fmt="PDF"):
    return {"id": id_, "title": L(en, fr), "who": who,
            "submit": {"what": L(what_en, what_fr), "where": BS, "folder": folder,
                       "filename": filename, "format": fmt},
            "due": iso(due_at or due(week)), "assessment": assessment}


def dlog(week: int, extra_en: str = "", extra_fr: str = "") -> dict:
    return hw(f"HW{week:02d}-DL", "Decision log", "Journal des décisions",
              ("Your decision log for this week, downloaded from SpaceCDF (Seats › Decision log › Download PDF)" if week <= 5 else
               "Your decision log for this week: your console log from mission control (My console log), printed to PDF") + extra_en,
              ("Votre journal des décisions de la semaine, téléchargé de SpaceCDF (Postes › Journal des décisions › Télécharger le PDF)" if week <= 5 else
               "Votre journal des décisions de la semaine : votre journal de console du contrôle de mission (Mon journal de console), imprimé en PDF") + extra_fr,
              f"W{week:02d} Decision log", f"ON27_W{week:02d}_DL_Familyname_Givenname.pdf", week,
              assessment="A3")


def slot(week, kind, running, team="all", sim=None, note=None, start=None, end=None, proposed=False):
    d = DAYS[week - 1]
    s = {"kind": kind, "start": iso(start or at(d, CLASS_START)), "end": iso(end or at(d, CLASS_END)),
         "team": team, "running": running}
    if sim:
        s["sim"] = sim
    if note:
        s["note"] = note
    if proposed:
        s["proposed"] = True
    return s


def open_lab(week, weekday_offset, team, running, sim=None, note=None):
    """An optional slot between classes (proposed; the owner confirms days and times, Q6)."""
    d = DAYS[week - 1] + timedelta(days=weekday_offset)
    return slot(week, "open-lab" if not sim else "sim", running, team, sim, note,
                at(d, time(17, 30)), at(d, time(19, 30)), proposed=True)


EOSAT = "eosat1"
ROUTINE_CARDS = ["NOM-001", "NOM-002", "NOM-003", "NOM-004", "NOM-007", "NOM-009", "NOM-011", "NOM-012", "NOM-013"]
FREEZE = ("The instructor freezes the simulator at 17:30 and reloads the start point of each block at the "
          "block's start (SIM_SESSIONS.md §1).")
PRIVATE = "instructor's choice, kept on the server"


def practice(week, n, team, breakpoint, saved=None):
    """One of the two team practice slots after a simulator class (20:35 to 21:45, 21:50 to 23:00).
    The simulator goes off at 23:10. ``saved`` names the class slot whose end state the team starts
    from; until the registry imports it, ``breakpoint`` is the start point and the instructor
    chooses the saved state on the admin page."""
    d = DAYS[week - 1]
    start, end = ((time(20, 35), time(21, 45)), (time(21, 50), time(23, 0)))[n - 1]
    sim = dict(config=EOSAT, breakpoint=breakpoint, scenario=None, failures=[])
    if saved:
        sim["start_saved"] = saved
    return slot(week, "sim", ["tools", "sim"], team, sim,
                f"Practice slot {n} after class, team {team.capitalize()}; no injected failure."
                + (f" Starts from the team's own end state of the class ({saved}) if it wants to continue." if saved else ""),
                at(d, start), at(d, end))

# ---------------------------------------------------------------------------------------------
# The twelve weeks. Video ids are storyboards in video/storyboards (the 28 new ones are listed in videos_needed.md
# with their working ids). Weeks 3 and 9 list the role and console videos in the order of the roles and positions.
# before_class: watched before that class (released with the previous notice).
# homework: assigned by that class's notice, due the Thursday; they are the next week's opening
# material, so WP2 puts them in the NEXT week's section unless `section` says otherwise.
# ---------------------------------------------------------------------------------------------
W = {}

W[1] = dict(
    theme=L("Introductions, Canada in space, getting set up, the mission need and the alternatives, \"Create mission and start design\"",
            "Présentations, le Canada dans l'espace, mise en route, le besoin de mission et les options, « Créer la mission et commencer la conception »"),
    outcomes=["LO1", "LO2", "LO7"],
    videos_before=["V-DES-01", "V-DES-02", "V-CRS-01"],
    videos_homework=["V-CRS-02", "V-DES-03", "V-SCDF-01", "V-SCDF-25", "V-SCDF-27", "V-SCDF-14"],
    handouts=[
        dict(id="H-SYLLABUS", title=L("Syllabus, winter 2027", "Plan de cours, hiver 2027"), file="syllabus_winter2027.{lang}.md"),
        dict(id="H-READINESS", title=L("Pre-course readiness form (fillable PDF)", "Formulaire de préparation au cours (PDF à remplir)"), file="templates/readiness_form.{lang}.pdf"),
        dict(id="H-SETUP", title=L("Getting set up: communiversity.studio, c2o.live, Brightspace", "Mise en route : communiversity.studio, c2o.live, Brightspace"), file="templates/setup_guide.{lang}.md"),
        dict(id="H-NEEDS", title=L("Candidate mission needs, and how the class chooses one", "Besoins de mission proposés, et comment la classe en choisit un"), file="templates/mission_need_examples.{lang}.md"),
        dict(id="H-NEED", title=L("Mission need worksheet: need, stakeholders, alternatives", "Feuille du besoin de mission : besoin, parties prenantes, options"), file="templates/mission_need_worksheet.{lang}.md"),
        dict(id="H-DLOG", title=L("The weekly decision log: what to export, how to name it, what a good entry looks like", "Le journal des décisions hebdomadaire : quoi exporter, comment le nommer, à quoi ressemble une bonne entrée"), file="templates/decision_log_guide.{lang}.md"),
        dict(id="H-MCR", title=L("MCR brief and marking guide", "Consignes de la MCR et guide de notation"), file="templates/mcr_brief.{lang}.md", release="class_notice"),
        dict(id="H-MCR-PPTX", title=L("MCR 5-slide template (PowerPoint)", "Gabarit de 5 diapositives pour la MCR (PowerPoint)"), file="templates/mcr_template.{lang}.pptx", release="class_notice"),
    ],
    homework=[
        hw("HW01-READY", "Pre-course readiness form", "Formulaire de préparation au cours",
           "The filled readiness form (it may be sent before the course starts)", "Le formulaire de préparation rempli (il peut être remis avant le début du cours)",
           "W01 Readiness form", "ON27_W01_READY_Familyname_Givenname.pdf", 1, assessment="A1"),
        dlog(1, " (the need the class chose and the one you would have chosen, the alternatives and the three choices made at \"Create mission\")", " (le besoin choisi par la classe et celui que vous auriez choisi, les options et les trois choix faits à « Créer la mission »)"),
        hw("HW01-MCR", "MCR slides (5 slides, 1 minute, individual)", "Diapositives de la MCR (5 diapositives, 1 minute, individuel)",
           "Your 5 slides as PDF, 16:9; the instructor puts them into the merged class deck shown on 18 January", "Vos 5 diapositives en PDF, 16:9 ; l'enseignant les place dans le diaporama commun présenté le 18 janvier",
           "W01 MCR slides", "ON27_W01_MCR_Familyname_Givenname.pdf", 1, assessment="A2"),
    ],
    platform=dict(
        design_roles=dict(preset="solo-then-9", assignment="everyone holds `customer`; the instructor holds `instructor` and drives the create-mission page on the room screen",
                          mission="one class mission, on the need the class chooses at about 19:10; created in class at about 20:05"),
        slots=[slot(1, "class", ["design"], note="Accounts must work by 18:20 (set-up block). The class mission is created during this slot; until then students only need sign-in and the create-mission page with its supporting material.")],
    ),
)

W[2] = dict(
    theme=L("MCR presentations; everyone as customer; the mission and segment levels; the non-space segments defined together; simple trades",
            "Présentations de la MCR ; tout le monde en client ; les niveaux mission et segment ; les segments non spatiaux définis ensemble ; compromis simples"),
    outcomes=["LO1", "LO2", "LO4", "LO7"],
    videos_before=["V-CRS-02", "V-DES-03", "V-SCDF-01", "V-SCDF-25", "V-SCDF-27", "V-SCDF-14"],
    videos_homework=["V-SEAT-01", "V-SEAT-02", "V-SEAT-03", "V-SEAT-04", "V-SEAT-05", "V-SEAT-06",
                     "V-SEAT-07", "V-SEAT-08", "V-SEAT-09", "V-SEAT-10", "V-SEAT-11",
                     "V-SCDF-17", "V-DES-04", "V-SCDF-04"],
    videos_in_class=["V-SCDF-08", "V-SCDF-10", "V-DES-05", "V-SCDF-11"],
    handouts=[
        dict(id="H-W02-FLOW", title=L("Week 2 task order: needs and how each will be checked, mission blocks, modes, requirements, segment trades", "Ordre des tâches de la semaine 2 : besoins et leur vérification, blocs de mission, modes, exigences, compromis des segments"), file="templates/task_cards.{lang}.md"),
        dict(id="H-SEATS", title=L("The design roles and what each one owns", "Les rôles de conception et ce que chacun possède"), file="templates/design_roles.{lang}.md", release="class_notice"),
    ],
    homework=[
        dlog(2),
    ],
    platform=dict(
        design_roles=dict(preset="9", assignment="17:30 to 19:10 everyone holds `customer`; from 19:20 the 9-seat preset plus `propulsion_engineer` and `cost_engineer`, 2 to 4 people per role, assigned by the instructor from the readiness forms (published in the week 2 notice)"),
        slots=[slot(2, "class", ["design"], note="Needs entry by everyone in one role at once (10 to 40 people); the orbit trade takes a chosen subset of options A to H.")],
    ),
)

SUBSYS = ["V-DES-06", "V-SCDF-12", "V-SCDF-02", "V-SCDF-18", "V-DES-07", "V-CON-02", "V-DES-08", "V-DES-09",
          "V-DES-10", "V-SCDF-03", "V-DES-14", "V-SCDF-09", "V-SCDF-13", "V-SCDF-19"]
W[3] = dict(
    theme=L("Space-segment subteams, part 1: requirements and how each is verified, first sizing, the first budget, the licences", "Sous-équipes du segment spatial, partie 1 : exigences et leur vérification, premier dimensionnement, premier bilan, les licences"),
    outcomes=["LO2", "LO3", "LO4", "LO5", "LO7", "LOG2"],
    videos_before=["V-SEAT-01", "V-SEAT-02", "V-SEAT-03", "V-SEAT-04", "V-SEAT-05", "V-SEAT-06", "V-SEAT-07", "V-SEAT-08", "V-SEAT-09", "V-SEAT-10", "V-SEAT-11", "V-SCDF-17", "V-DES-04", "V-SCDF-04"],
    videos_homework=SUBSYS[:7] + ["V-CRS-03"],
    handouts=[
        dict(id="H-W03-SUBTEAM", title=L("Subteam task card, part 1", "Fiche de tâches de la sous-équipe, partie 1"), file="templates/task_cards.{lang}.md"),
        dict(id="H-PDR", title=L("PDR brief, report template and rubric", "Consignes de la PDR, gabarit de rapport et grille"), file="templates/pdr_brief.{lang}.md", release="class_notice"),
    ],
    homework=[
        dlog(3),
    ],
    platform=dict(
        design_roles=dict(preset="9", assignment="subteams as assigned in week 2; `team_leader` and `systems_engineer` circulate"),
        slots=[slot(3, "class", ["design", "tools"], note="A subteam proposes a change to a value another role owns (Seats, Proposals). Lists and issues are scoped to the subsystem level."),
               open_lab(3, 2, "all", ["design"], note="Optional design open lab (Wednesday)")],
    ),
)

W[4] = dict(
    theme=L("Space-segment subteams, part 2: every part of the subsystem looked at; debris, launch, registration and export rules", "Sous-équipes du segment spatial, partie 2 : chaque partie du sous-système examinée ; débris, lancement, immatriculation et règles d'exportation"),
    outcomes=["LO2", "LO3", "LO4", "LO5", "LO7", "LOG1", "LOG2"],
    videos_before=SUBSYS[:7] + ["V-CRS-03"],
    videos_homework=SUBSYS[7:] + ["V-SCDF-26", "V-SCDF-05", "V-SCDF-20"],
    handouts=[
        dict(id="H-W04-COVER", title=L("Subsystem coverage checklist: every element opened, sized or marked open", "Liste de couverture du sous-système : chaque élément ouvert, dimensionné ou marqué ouvert"), file="templates/subsystem_coverage.{lang}.md"),
    ],
    homework=[
        dlog(4),
    ],
    platform=dict(
        design_roles=dict(preset="9", assignment="as week 3"),
        slots=[slot(4, "class", ["design", "tools"]),
               open_lab(4, 2, "all", ["design"], note="Optional design open lab (Wednesday)")],
    ),
)

W[5] = dict(
    theme=L("Whole team: resolve the conflicts across subsystems, build the test plan and prepare the PDR", "Toute l'équipe : résoudre les conflits entre sous-systèmes, construire le plan d'essais et préparer la PDR"),
    outcomes=["LO2", "LO4", "LO5", "LO7", "LOG1", "LOG2"],
    videos_before=SUBSYS[7:] + ["V-SCDF-26", "V-SCDF-05", "V-SCDF-20"],
    videos_homework=["V-SCDF-06", "V-DES-11", "V-DES-12", "V-DES-13", "V-SCDF-22", "V-SCDF-23", "V-SCDF-15", "V-SCDF-24", "V-SCDF-07", "V-SCDF-21"],
    handouts=[
        dict(id="H-W05-CONFLICT", title=L("Conflict board: the shared numbers, who owns each, who is affected", "Tableau des conflits : les valeurs partagées, qui possède chacune, qui est touché"), file="templates/conflict_board.{lang}.md"),
        dict(id="H-REFLECT", title=L("Week 6 individual reflection template", "Gabarit de la réflexion individuelle de la semaine 6"), file="templates/reflection_week6.{lang}.md", release="class_notice"),
    ],
    homework=[
        dlog(5, " (with every conflict you were part of: its resolution and who agreed)", " (avec chaque conflit auquel vous avez pris part : sa résolution et qui a donné son accord)"),
        hw("HW05-PDRPREP", "PDR presentation and report: working drafts", "Présentation et rapport de la PDR : versions de travail",
           "Nothing to upload this week. The merged PDR deck goes to Brightspace by Monday 22 February, 12:00.", "Rien à déposer cette semaine. Le diaporama commun de la PDR est déposé dans Brightspace au plus tard le lundi 22 février à 12 h.",
           None, None, 5, who="team"),
    ],
    platform=dict(
        design_roles=dict(preset="9", assignment="as week 3; conflict tables mix roles"),
        slots=[slot(5, "class", ["design", "tools"], note="Cross-subsystem view of open proposals, budgets and issues at mission level; the test plan builder; the review-package export."),
               open_lab(5, 2, "all", ["design"], note="Optional design open lab (Wednesday)"),
               open_lab(5, 9, "all", ["design"], note="Optional design open lab in reading week (Wednesday 17 February) for PDR preparation")],
    ),
)

W[6] = dict(
    theme=L("Preliminary Design Review: whole class, top level and each subsystem; graded presentation", "Revue de conception préliminaire : toute la classe, niveau supérieur et chaque sous-système ; présentation notée"),
    outcomes=["LO2", "LO3", "LO4", "LO5", "LO7", "LO8", "LOG1", "LOG2"],
    videos_before=["V-SCDF-06", "V-DES-11", "V-DES-12", "V-DES-13", "V-SCDF-22", "V-SCDF-23", "V-SCDF-15", "V-SCDF-24", "V-SCDF-07", "V-SCDF-21"],
    videos_homework=["V-OPS-14", "V-OPS-15", "V-CON-05", "V-CON-06", "V-OPS-01"],
    handouts=[
        dict(id="H-PDR-BOARD", title=L("PDR review-board sheet (questions and actions)", "Fiche du comité de revue de la PDR (questions et actions)"), file="templates/pdr_board_sheet.{lang}.md"),
    ],
    homework=[
        hw("HW06-PDRDECK", "PDR presentation deck (merged, one per class)", "Diaporama de la PDR (commun, un pour la classe)",
           "The merged deck as PDF, uploaded by the team leader role", "Le diaporama commun en PDF, déposé par le rôle de chef d'équipe",
           "W06 PDR presentation", "ON27_W06_PDR_deck.pdf", 6, who="team", assessment="A4",
           due_at=at(DAYS[5], time(12, 0))),
        hw("HW06-PDRREP", "PDR report", "Rapport de la PDR",
           "The PDR report (team document with a named section per subteam), with the review package, the verification matrix and the corrected test plan exported from SpaceCDF in annex", "Le rapport de la PDR (document d'équipe avec une section nommée par sous-équipe), avec en annexe le dossier de revue, la matrice de vérification et le plan d'essais corrigé exportés de SpaceCDF",
           "W06 PDR report", "ON27_W06_PDR_report.pdf", 6, who="team", assessment="A4"),
        hw("HW06-REFLECT", "Individual reflection on the design process, the design tool and the course so far", "Réflexion individuelle sur le processus de conception, l'outil de conception et le cours jusqu'ici",
           "The filled reflection template", "Le gabarit de réflexion rempli",
           "W06 Individual reflection", "ON27_W06_REFL_Familyname_Givenname.pdf", 6, assessment="A4"),
    ],
    platform=dict(
        design_roles=dict(preset="9", assignment="as week 3; presenters by subteam"),
        slots=[slot(6, "class", ["design"], note="The class mission is open read-only on the room screen for board questions; the design is frozen at 17:30 (snapshot).")],
    ),
)

W[7] = dict(
    theme=L("Operations training starts: the mission, the tools, operations roles assigned, the first pass walked through", "Début de la formation à l'exploitation : la mission, les outils, attribution des rôles d'exploitation, premier passage pas à pas"),
    outcomes=["LO6", "LO7"],
    videos_before=["V-OPS-14", "V-OPS-15", "V-CON-05", "V-CON-06", "V-OPS-01"],
    videos_homework=["V-OPS-16", "V-OPS-02", "V-OPS-03", "V-PLN-01", "V-CON-04"],
    handouts=[
        dict(id="H-FIRSTPASS", title=L("First-pass log template", "Gabarit du journal du premier passage"), file="templates/first_pass_log.{lang}.md"),
        dict(id="H-OPS-ROLES", title=L("The seven positions, the two teams and the observer role", "Les sept postes, les deux équipes et le rôle d'observateur"), file="templates/ops_roles.{lang}.md"),
        dict(id="H-PORTFOLIO-UG", title=L("Portfolio brief and rubric, GNG 3100 (released early so you can collect evidence)", "Consignes et grille du portfolio, GNG 3100 (publiées tôt pour rassembler vos preuves)"), file="templates/portfolio_brief_ug.{lang}.md"),
        dict(id="H-PORTFOLIO-GRAD", title=L("Portfolio brief and rubric, SYS 5186 (released early so you can collect evidence)", "Consignes et grille du portfolio, SYS 5186 (publiées tôt pour rassembler vos preuves)"), file="templates/portfolio_brief_grad.{lang}.md"),
    ],
    homework=[
        hw("HW07-FPL", "First-pass log", "Journal du premier passage",
           "Your first-pass log (the template, filled from what you saw and did at your position)", "Votre journal du premier passage (le gabarit, rempli à partir de ce que vous avez vu et fait à votre poste)",
           "W07 First-pass log", "ON27_W07_FPL_Familyname_Givenname.pdf", 7, assessment="A5"),
    ],
    platform=dict(
        ops=dict(teams=["garnet", "grey"], assignment="positions assigned in class at 18:35 (one or more operators per position, or two positions per person in a small class; observers on the same position of the other team)"),
        slots=[slot(7, "sim", ["tools", "sim"], team="all",
                    sim=dict(config=EOSAT, breakpoint="crs-com-07-commissioned", scenario=None,
                             further_breakpoints=["crs-leop-01-first-pass"], cards=["LEOP-001"], failures=[]),
                    note="Tool hunt on the commissioned spacecraft with the pass override on (a training aid, announced as such); the first pass is real: "
                         "load crs-leop-01-first-pass at the break (19:25 to 19:38 for Garnet), reload it at 19:55 for Grey (20:00 to 20:13). " + FREEZE),
               practice(7, 1, "grey", "crs-leop-01-first-pass"),
               practice(7, 2, "garnet", "crs-leop-01-first-pass")],
    ),
)

W[8] = dict(
    theme=L("LEOP walkthrough with both teams, and known contingencies (1)", "Parcours de la LEOP avec les deux équipes, et contingences connues (1)"),
    outcomes=["LO6", "LO7", "LOG2"],
    videos_before=["V-OPS-16", "V-OPS-02", "V-OPS-03", "V-PLN-01", "V-CON-04"],
    videos_homework=["V-CNSL-01", "V-CNSL-02", "V-CNSL-03", "V-CNSL-04", "V-CNSL-05", "V-CNSL-06", "V-CNSL-07",
                     "V-OPS-04", "V-OPS-05", "V-OPS-06", "V-OPS-07", "V-OPS-08", "V-OPS-09", "V-OPS-10", "V-OPS-11"],
    handouts=[
        dict(id="H-OBSLOG", title=L("Observation log template", "Gabarit du journal d'observation"), file="templates/observation_log.{lang}.md"),
        dict(id="H-LEOP-CARDS", title=L("LEOP cards LEOP-001 to LEOP-007 in flight order, with CTG-019 and CTG-001", "Fiches LEOP-001 à LEOP-007 dans l'ordre de vol, avec CTG-019 et CTG-001"), file="sim/configs/eosat1/procedures/leop/ (Book 2, chapter 14)"),
    ],
    homework=[
        dlog(8, " (operations: the decisions you took or advised at your position)", " (exploitation : les décisions que vous avez prises ou conseillées à votre poste)"),
        hw("HW08-OBS", "Observation log", "Journal d'observation",
           "Your observation log for the cards you observed (exported from mission control, or the template)", "Votre journal d'observation pour les fiches que vous avez observées (exporté du contrôle de mission, ou le gabarit)",
           "W08 Observation log", "ON27_W08_OBS_Familyname_Givenname.pdf", 8, assessment="A5"),
    ],
    platform=dict(
        ops=dict(teams=["garnet", "grey"], assignment="as assigned in week 7; teams alternate operator and observer by card"),
        slots=[slot(8, "sim", ["tools", "sim"], team="all",
                    sim=dict(config=EOSAT, breakpoint="crs-leop-01-first-pass", scenario=None,
                             cards=["LEOP-001", "LEOP-004", "LEOP-007", "LEOP-005", "LEOP-006", "LEOP-003", "LEOP-002"],
                             further_breakpoints=["crs-leop-03-wings", "crs-leop-04-sun-acq", "crs-leop-02-second-pass", "crs-leop-05-time-orbit"],
                             failures=["ttc_no_tm_at_aos (CTG-019)", "eps_undervoltage (CTG-001)"]),
                    note="One card or one tight pair of cards per real contact, the team on console alternating by block (sessions/week08.md). "
                         "crs-leop-02-second-pass is loaded with ttc_no_tm_at_aos for the first contingency, crs-leop-04-sun-acq with eps_undervoltage for the second. " + FREEZE),
               practice(8, 1, "grey", "crs-leop-01-first-pass"),
               practice(8, 2, "garnet", "crs-leop-02-second-pass"),
               open_lab(8, 2, "garnet", ["tools", "sim"], sim=dict(config=EOSAT, breakpoint="crs-leop-01-first-pass", failures=[]), note="Optional practice slot, team Garnet (Wednesday)"),
               open_lab(8, 3, "grey", ["tools", "sim"], sim=dict(config=EOSAT, breakpoint="crs-leop-01-first-pass", failures=[]), note="Optional practice slot, team Grey (Thursday)")],
    ),
)

W[9] = dict(
    theme=L("Commissioning walkthrough with both teams, and known contingencies (2)", "Parcours de la mise en service avec les deux équipes, et contingences connues (2)"),
    outcomes=["LO6", "LO7", "LOG2"],
    videos_before=["V-CNSL-01", "V-CNSL-02", "V-CNSL-03", "V-CNSL-04", "V-CNSL-05", "V-CNSL-06", "V-CNSL-07", "V-OPS-04", "V-OPS-05", "V-OPS-06", "V-OPS-07", "V-OPS-08", "V-OPS-09", "V-OPS-10", "V-OPS-11"],
    videos_homework=["V-OPS-12", "V-OPS-13", "V-CRS-04"],
    handouts=[
        dict(id="H-COM-CARDS", title=L("Commissioning cards COM-001 to COM-013 in flight order, with CTG-007, CTG-004 and CTG-030", "Fiches COM-001 à COM-013 dans l'ordre de vol, avec CTG-007, CTG-004 et CTG-030"), file="sim/configs/eosat1/procedures/commissioning/ (Book 2, chapter 15)"),
        dict(id="H-CRITIQUE", title=L("Observer critique report: brief, template and rubric", "Rapport de critique de l'observateur : consignes, gabarit et grille"), file="templates/observer_critique.{lang}.md", release="class_notice"),
        dict(id="H-SIMRULES", title=L("Simulation day: how the session runs, what is assessed", "Jour de simulation : déroulement de la séance, ce qui est évalué"), file="templates/simulation_brief.{lang}.md", release="class_notice"),
    ],
    homework=[
        dlog(9, " (operations)", " (exploitation)"),
        hw("HW09-OBS", "Observation log", "Journal d'observation",
           "Your observation log for the cards you observed", "Votre journal d'observation pour les fiches que vous avez observées",
           "W09 Observation log", "ON27_W09_OBS_Familyname_Givenname.pdf", 9, assessment="A5"),
    ],
    platform=dict(
        ops=dict(teams=["garnet", "grey"], assignment="as week 8, starting with Grey on console"),
        slots=[slot(9, "sim", ["tools", "sim"], team="all",
                    sim=dict(config=EOSAT, breakpoint="crs-com-01-eps", scenario=None,
                             cards=["COM-001", "COM-002", "COM-004", "COM-003", "COM-005", "COM-009", "COM-010", "COM-012"],
                             further_breakpoints=["crs-com-02-wheels", "crs-com-03-modes", "crs-com-04-payload", "crs-com-05-first-light", "crs-com-06-closure"],
                             failures=["rw_bearing (CTG-007)", "fpa_overtemp (CTG-004)", "TC rejection by hand (CTG-030)"]),
                    note="Thirteen cards do not fit in one evening on real passes: the plan flies COM-001, COM-002, COM-004, COM-003, COM-005, COM-009, COM-010 and COM-012 "
                         "and reads the others from their entry and exit states. " + FREEZE),
               practice(9, 1, "garnet", "crs-rout-01-day-start"),
               practice(9, 2, "grey", "crs-rout-01-day-start"),
               open_lab(9, 2, "grey", ["tools", "sim"], sim=dict(config=EOSAT, breakpoint="crs-rout-01-day-start", failures=[]), note="Optional practice slot, team Grey (Wednesday)"),
               open_lab(9, 3, "garnet", ["tools", "sim"], sim=dict(config=EOSAT, breakpoint="crs-rout-01-day-start", failures=[]), note="Optional practice slot, team Garnet (Thursday)")],
    ),
)

W[10] = dict(
    theme=L("Simulation 1: a routine operations day; team Garnet on console, team Grey observing", "Simulation 1 : une journée d'opérations de routine ; l'équipe Grenat aux consoles, l'équipe Gris en observation"),
    outcomes=["LO6", "LO7", "LOG2", "LOG3"],
    videos_before=["V-OPS-12", "V-OPS-13", "V-CRS-04"],
    videos_homework=[],
    handouts=[
        dict(id="H-NOM-CARDS", title=L("Routine cards NOM-001 to NOM-013, with every contingency and emergency card", "Fiches de routine NOM-001 à NOM-013, avec toutes les fiches de contingence et d'urgence"), file="sim/configs/eosat1/procedures/nominal/ (Book 2, chapter 16 and appendix A)"),
        dict(id="H-REVIEW", title=L("Week 12 team mission-review brief (15 minutes)", "Consignes de la revue de mission en équipe de la semaine 12 (15 minutes)"), file="templates/mission_review_brief.{lang}.md", release="class_notice"),
    ],
    homework=[
        dlog(10, " (team Garnet, operators: decisions from the live session, with the console log)", " (équipe Grenat, aux consoles : décisions de la séance en direct, avec le journal de console)"),
        hw("HW10-CRIT", "Observer critique report (team Grey)", "Rapport de critique de l'observateur (équipe Gris)",
           "Your critique report on the position you observed, with your observation log attached", "Votre rapport de critique sur le poste observé, avec votre journal d'observation en annexe",
           "W10 Observer critique", "ON27_W10_CRIT_Familyname_Givenname.pdf", 10, assessment="A7"),
    ],
    platform=dict(
        ops=dict(teams=["garnet", "grey"], operators="garnet", observers="grey"),
        slots=[slot(10, "sim", ["tools", "sim"], team="garnet",
                    sim=dict(config=EOSAT, breakpoint="crs-rout-01-day-start", scenario=None,
                             further_breakpoints=["crs-rout-02-midday", "crs-rout-03-afternoon"],
                             cards=ROUTINE_CARDS, failures=PRIVATE),
                    note="Garnet operates the whole session, Grey observes (observer role on the matching position). A routine operations day from the first contact of the morning. "
                         "Nothing is injected in the first 25 minutes. " + FREEZE),
               practice(10, 1, "grey", "crs-rout-01-day-start"),
               practice(10, 2, "garnet", "crs-rout-01-day-start", saved="w10-class")],
    ),
)

W[11] = dict(
    theme=L("Simulation 2: a routine operations day; the teams swap", "Simulation 2 : une journée d'opérations de routine ; les équipes échangent"),
    outcomes=["LO6", "LO7", "LOG2", "LOG3"],
    videos_before=[],
    videos_homework=["V-CRS-05"],
    handouts=[],
    homework=[
        dlog(11, " (team Grey, operators: decisions from the live session, with the console log)", " (équipe Gris, aux consoles : décisions de la séance en direct, avec le journal de console)"),
        hw("HW11-CRIT", "Observer critique report (team Garnet)", "Rapport de critique de l'observateur (équipe Grenat)",
           "Your critique report on the position you observed, with your observation log attached", "Votre rapport de critique sur le poste observé, avec votre journal d'observation en annexe",
           "W11 Observer critique", "ON27_W11_CRIT_Familyname_Givenname.pdf", 11, assessment="A7"),
        hw("HW11-REVIEW", "Prepare the 15-minute team mission review for 12 April", "Préparer la revue de mission en équipe de 15 minutes pour le 12 avril",
           "Slides as PDF, one per team, uploaded by Monday 12 April, 12:00", "Diapositives en PDF, un fichier par équipe, déposées au plus tard le lundi 12 avril à 12 h",
           "W12 Mission review", "ON27_W12_REVIEW_Garnet.pdf / ON27_W12_REVIEW_Grey.pdf", 11, who="team", assessment="A8",
           due_at=at(DAYS[11], time(12, 0))),
    ],
    platform=dict(
        ops=dict(teams=["garnet", "grey"], operators="grey", observers="garnet"),
        slots=[slot(11, "sim", ["tools", "sim"], team="grey",
                    sim=dict(config=EOSAT, breakpoint="crs-rout-01-day-start", scenario=None,
                             further_breakpoints=["crs-rout-02-midday", "crs-rout-03-afternoon"],
                             cards=ROUTINE_CARDS, failures=PRIVATE),
                    note="Grey operates the whole session, Garnet observes. The same routine operations day as week 10. "
                         "Nothing is injected in the first 25 minutes. " + FREEZE),
               practice(11, 1, "garnet", "crs-rout-01-day-start"),
               practice(11, 2, "grey", "crs-rout-01-day-start", saved="w11-class"),
               open_lab(11, -5, "grey", ["tools", "sim"], sim=dict(config=EOSAT, breakpoint="crs-rout-01-day-start", failures=[]), note="Optional practice slot, team Grey (Wednesday 31 March, before its simulation)")],
    ),
)

for _n, _ops in ((10, ("Garnet", "Grenat")), (11, ("Grey", "Gris"))):
    W[_n]["homework"][0]["title"] = L(f"Decision log from the live session (team {_ops[0]})", f"Journal des décisions de la séance en direct (équipe {_ops[1]})")

W[12] = dict(
    theme=L("Two mission reviews (15 minutes per team); review of the course; the Master of Systems Engineering; your skills against the outcomes; the portfolio", "Deux revues de mission (15 minutes par équipe) ; bilan du cours ; la maîtrise en ingénierie des systèmes ; vos compétences au regard des résultats d'apprentissage ; le portfolio"),
    outcomes=["LO4", "LO6", "LO7", "LO8", "LOG3", "LOG4"],
    videos_before=["V-CRS-05"],
    videos_homework=[],
    handouts=[
        dict(id="H-SKILLS", title=L("Skills self-review against the systems-engineering outcomes", "Auto-bilan des compétences au regard des résultats d'apprentissage en ingénierie des systèmes"), file="templates/skills_self_review.{lang}.md"),
    ],
    homework=[
        hw("HW12-PORT", "Individual reflective portfolio", "Portfolio réflexif individuel",
           "GNG 3100: a review of all the decisions you submitted over the course. SYS 5186: a critical, literature-informed review of the mission design and the operations training from a systems-engineering perspective.",
           "GNG 3100 : un bilan de toutes les décisions que vous avez remises pendant le cours. SYS 5186 : un examen critique, appuyé sur la littérature, de la conception de la mission et de la formation à l'exploitation du point de vue de l'ingénierie des systèmes.",
           "W12 Portfolio", "ON27_PORT_Familyname_Givenname.pdf", 12, assessment="A9", due_at=PORTFOLIO_DUE),
    ],
    platform=dict(
        slots=[slot(12, "class", ["design", "tools"], note="No simulator. Design tool and mission-control archives open read-only for the reviews and the skills self-review.")],
    ),
)


def required_block(n: int, mins: dict) -> dict:
    """The required watching and reading of week n, with its minutes (the limit is 30)."""
    r = CD.REQUIRED[n]
    placed = W[n]["videos_before"] + W[n].get("videos_in_class", [])
    vids = list(r.get("videos", []))
    one = r.get("one_of")
    for v in vids + (one["videos"] if one else []):
        assert v in placed, f"week {n}: required video {v} is not in that week's section"
    total = sum(mins[v]["min"] for v in vids) + (max(mins[v]["min"] for v in one["videos"]) if one else 0)
    assert total <= CD.MAX_REQUIRED_MIN, f"week {n}: {total} required minutes"
    return {"videos": vids,
            "one_of": {"label": L(one["label"]["en"], one["label"]["fr"]), "videos": one["videos"]} if one else None,
            "minutes": total, "reading": [L(x["en"], x["fr"]) for x in r.get("reading", [])]}


def watch_homework(n: int, nxt: dict) -> dict:
    """The "watch and read for next week" homework item of week n, made from week n+1's required set."""
    m = nxt["minutes"]
    if m and nxt["reading"]:
        en, fr = f"Required watching (about {m} minutes) and reading for week {n + 1}", f"Visionnement (environ {m} minutes) et lecture obligatoires pour la semaine {n + 1}"
    elif m:
        en, fr = f"Required watching for week {n + 1} (about {m} minutes)", f"Visionnement obligatoire pour la semaine {n + 1} (environ {m} minutes)"
    else:
        en, fr = f"Required reading for week {n + 1} (in place of a video)", f"Lecture obligatoire pour la semaine {n + 1} (à la place d'une vidéo)"
    return hw(f"HW{n:02d}-WATCH", en, fr,
              f"Nothing to upload. The required items are listed first in the week {n + 1} section of the course site; everything under \"Optional resources\" is a bonus.",
              f"Rien à déposer. Les éléments obligatoires figurent en premier dans la section de la semaine {n + 1} du site du cours ; tout ce qui se trouve sous « Ressources facultatives » est un complément.",
              None, None, n)


def assessments_block() -> dict:
    base = {
        "A1": (L("Pre-course readiness form", "Formulaire de préparation au cours"), 2, 2),
        "A2": (L("Mission Concept Review, individual (5 slides, 1 minute)", "Revue de concept de mission, individuelle (5 diapositives, 1 minute)"), 8, 8),
        "A3": (L("Weekly decision logs (weeks 1 to 5 and 8 to 11)", "Journaux des décisions hebdomadaires (semaines 1 à 5 et 8 à 11)"), 15, 10),
        "A4": (L("Preliminary Design Review: presentation, report and individual reflection", "Revue de conception préliminaire : présentation, rapport et réflexion individuelle"), 25, 25),
        "A5": (L("Operations training logs (first-pass log, observation logs)", "Journaux de la formation à l'exploitation (premier passage, observation)"), 5, 3),
        "A6": (L("Simulation: operator session", "Simulation : séance aux consoles"), 15, 15),
        "A7": (L("Observer critique report", "Rapport de critique de l'observateur"), 10, 10),
        "A8": (L("Team mission review (15 minutes)", "Revue de mission en équipe (15 minutes)"), 10, 7),
        "A9": (L("Individual reflective portfolio", "Portfolio réflexif individuel"), 10, 20),
    }
    out = {}
    for k, (title, g, s_) in base.items():
        d = CD.DIFFERS[k]
        out[k] = {"title": title, "weight": {"GNG3100": g, "SYS5186": s_},
                  "rubric_rows": {r: v for r, v in CD.RUBRIC_ROWS[k].items()},
                  "differs": {f: L(d[f]["en"], d[f]["fr"]) for f in ("same", "adds", "l3", "l4")}}
    out["A4"]["parts"] = [{"id": x["id"], "title": L(x["title"]["en"], x["title"]["fr"]), "points": x["points"], "who": x["who"]} for x in CD.A4_PARTS]
    assert sum(CD.RUBRIC_ROWS["A4"].values()) == 25 == sum(x["points"] for x in CD.A4_PARTS)
    out["status"] = "weights approved by the owner on 11 December 2026; the shares of the rubric rows inside A4 were recomputed with row 1.3 (ASSESSMENT_WEIGHTS.md)"
    return out


def build() -> dict:
    weeks = []
    mins = CD.video_minutes()
    required = {n: required_block(n, mins) for n in range(1, 13)}
    for n in range(1, 13):
        w = W[n]
        if n < 12:
            w["homework"] = w["homework"] + [watch_homework(n, required[n + 1])]
        d = DAYS[n - 1]
        nxt = DAYS[n] if n < 12 else None
        gap = None
        if nxt and (nxt - d).days > 7:
            skipped = d + timedelta(days=7)
            gap = {"date": skipped.isoformat(), "reason": NO_CLASS[skipped]}
        mats = []
        for h in w["handouts"]:
            rel = {"class_notice": at(d, NOTICE), "class_time": at(d, CLASS_START)}.get(h.get("release"), opens(n))
            m = {"id": h["id"], "kind": "handout", "title": h["title"], "file": h["file"], "release_at": iso(rel)}
            if h["file"].startswith("templates/") and h["file"].endswith(".md"):
                stem = h["file"][len("templates/"):-len(".{lang}.md")]
                m["built"] = {"pdf": f"build/{{lang}}/{stem}.pdf", "docx": f"build/{{lang}}/{stem}.docx", "md": f"build/{{lang}}/{stem}.md"}
            elif h["file"].startswith("syllabus"):
                m["built"] = {"pdf": "build/{lang}/syllabus_winter2027.pdf", "docx": "build/{lang}/syllabus_winter2027.docx"}
            mats.append(m)
        weeks.append({
            "week": n,
            "class": {"date": d.isoformat(), "weekday": d.strftime("%A"), "start": iso(at(d, CLASS_START)), "end": iso(at(d, CLASS_END))},
            "theme": w["theme"],
            "outcomes": w["outcomes"],
            "session_plan": f"sessions/week{n:02d}.md",
            "release": {"opens_at": iso(opens(n)),
                        "rule": "week 1 opens Monday 4 January 09:00" if n == 1 else "with the previous class's notice"},
            "videos": {"before_class": w["videos_before"], "in_class": w.get("videos_in_class", []),
                       "assigned_as_homework": w["videos_homework"],
                       "required": required[n]["videos"], "required_one_of": required[n]["one_of"],
                       "required_minutes": required[n]["minutes"],
                       "optional": [v for v in w["videos_before"] + w.get("videos_in_class", [])
                                    if v not in required[n]["videos"]]},
            "required_reading": required[n]["reading"],
            "optional_resources": {"reading": [dict(r) for r in CD.READING.get(n, [])],
                                   "links": [dict(title=L(x["title"]["en"], x["title"]["fr"]), url=x["url"]) for x in CD.LINKS.get(n, [])]},
            "materials": mats,
            "homework": w["homework"],
            "notice": {"send_at": iso(at(d, NOTICE)), "en": f"notices/week{n:02d}.en.md", "fr": f"notices/week{n:02d}.fr.md",
                       "no_class_next_monday": gap},
            "next_class": nxt.isoformat() if nxt else None,
            "traffic_light_survey": {"when": "last 5 minutes of the session" if n in (10, 11) else "5 minutes before the break", "reported_back": "first minutes of the next class"},
            "platform": w["platform"],
        })
    return {
        "version": "2026-12-11b",
        "generated_by": "design/docs/orbit_north/winter2027/tools/build_schedule.py (edit the script, then rebuild)",
        "course": {"codes": ["GNG 3100", "SYS 5186"], "name": "ORBIT NORTH", "term": "Winter 2027",
                   "class_id": "orbit-north-2027w", "timezone": "America/Toronto",
                   "term_start": "2027-01-11", "term_end": "2027-04-14"},
        "conventions": {
            "class_time": "Mondays 17:30 to 20:30",
            "notice_time": "class day 20:45, English and French",
            "homework_deadline": "Thursday 23:59 after the class, in Brightspace",
            "default_release": "a week's section opens at 20:45 on the previous class day, with that day's notice; week 1 opens Monday 4 January 2027 09:00",
            "release_exceptions": [
                "A material marked with a release_at equal to its own week's notice time is handed out after that class (it supports the homework), although it is listed under that week.",
                "The sheet of candidate mission needs opens with week 1 (4 January): students arrive having read it, and the class chooses in the room.",
                "Required and optional: each week's `videos.required` (plus one video of `required_one_of`, where given) and `required_reading` are what a student must do before class, 30 minutes of video at most; `videos.optional` and `optional_resources` are bonus material.",
                "Simulator days (weeks 7 to 11): the class slot 17:30 to 20:30 is followed by two team practice slots, 20:35 to 21:45 and 21:50 to 23:00; the simulator goes off at 23:10.",
                "Weeks 10 and 11: which contingency runs in which week is chosen by the instructor and kept on the server; it appears nowhere in this file.",
                "Videos listed under assigned_as_homework in week N are the before_class videos of week N+1: they open with the week N notice, in the week N+1 section.",
                "The PDR brief opens with the week 3 notice (25 January), three weeks before the PDR.",
                "The portfolio briefs open with week 7 (22 February 20:45) so students can collect evidence; they are reviewed in class in week 12.",
                "The week 12 mission-review brief opens with the week 10 notice (22 March).",
                "After a break the section opens with the notice of the last class before the break (week 6 on 8 February, week 11 on 22 March).",
                "Two team decks are due at 12:00 on a class day (PDR deck 22 February; mission-review slides 12 April) so the instructor can load them before class. The portfolio is due Thursday 22 April 23:59.",
            ],
            "submission_file_naming": "ON27_W<week>_<code>_<Familyname>_<Givenname>.pdf (team files: ON27_W<week>_<code>_<team or 'class'>.pdf); codes READY, DL, MCR, PDR, REFL, FPL, OBS, CRIT, REVIEW, PORT",
            "where": {"content_and_notices": "Moodle on communiversity.studio", "submissions_and_grades": "Brightspace only",
                      "design": "design.c2o.live", "operations": "c2o.live tools, simulator and mission control during timetabled slots"},
        },
        "no_class": [{"date": d.isoformat(), "reason": r} for d, r in sorted(NO_CLASS.items())],
        "design_roles": SEATS + ["customer", "observer", "instructor"],
        "ops_teams": [{"id": "garnet", "label": L("Garnet", "Grenat")}, {"id": "grey", "label": L("Grey", "Gris")}],
        "ops_positions": POSITIONS,
        "assessments": assessments_block(),
        "levels_expected": {"GNG3100": 3, "SYS5186": 4},
        "decided": CD.DECIDED,
        "video_minutes": mins,
        "portfolio_due": iso(PORTFOLIO_DUE),
        "new_videos": [{k: v[k] for k in ("id", "was", "title", "week", "when", "minutes", "priority") } for v in new_videos()],
        "weeks": weeks,
    }


def write_videos_needed() -> None:
    vs = new_videos()
    out = ["# New videos needed for winter 2027", "",
           "For the video package (WP3). The list is held in `tools/new_videos.py`; this file and the `new_videos` block of `schedule.yaml` are written from it (`python3 tools/build_schedule.py`).", "",
           f"There are {len(vs)} new videos, {sum(v['minutes'] for v in vs)} minutes in total. Each is needed in English and French, as an H5P activity like the existing ones, with two or three practice questions. Priority 1 means the week does not run as planned without it. Priority 2 means a handout can stand in for a first offering.", "",
           "The existing 55 storyboards are placed in the new weeks in `schedule.yaml` (`videos.before_class`, `videos.in_class` and `videos.assigned_as_homework` per week). `tools/check_pack.py` checks that every storyboard is placed.", "",
           "House rules for the scripts: plain wording, no slogans, the same term for the same thing as the tool's screen, identifiers in English in both languages. Show the real screens of the winter 2027 build (the guided task list and the always-open logbook from WP7, the roles from WP6, the Garnet and Grey teams and the observer view from WP5). The seat and console videos are best recorded after those packages land.", "",
           "Each video has the pipeline id that the video package gave it (`video/new_video_ids.yaml`) and, in the second column, the working id it was planned under.", "",
           "| Id | Working id | Title | Week | When watched | Min | Priority |", "|---|---|---|---|---|---|---|"]
    for v in vs:
        out.append(f"| `{v['id']}` | `{v['was']}` | {v['title']} | {v['week']} | {v['when']} | {v['minutes']} | {v['priority']} |")
    out.append("")
    for v in vs:
        out += [f"## `{v['id']}` {v['title']}", "", f"- Working id: `{v['was']}`", f"- Purpose: {v['purpose']}", f"- Audience: {v['audience']}",
                f"- Length: about {v['minutes']} minutes", f"- Watched: week {v['week']}, {v['when']}"]
        if "seat" in v:
            out.append(f"- SpaceCDF role id: `{v['seat']}`")
        if "position" in v:
            out.append(f"- Mission-control position id: `{v['position']}`")
        out.append("- Content, in order:")
        out += [f"  - {p}" for p in v["points"]]
        out.append("")
    (HERE / "videos_needed.md").write_text("\n".join(out), encoding="utf-8")


def write_release_calendar(data: dict) -> None:
    """RELEASE_CALENDAR.md (what opens when, for the instructor's weekly check), BRIGHTSPACE_FOLDERS.md
    (the folders to create) and course_order_winter2027.yaml (each video in the week it prepares)."""
    def when(s: str) -> str:
        dt = datetime.fromisoformat(s)
        return f"{dt.strftime('%a')} {dt.day} {dt.strftime('%b')} {dt:%H:%M}"
    new = {v["id"]: v for v in new_videos()}

    def ids(lst):
        out = []
        for v in lst:
            out += sorted(k for k in new if k.startswith(v[:-1])) if v.endswith("*") else [v]
        return out
    cal = ["# Release calendar, winter 2027", "", "Generated by `tools/build_schedule.py`. One block per week: when the section opens on the course site, what it holds, what goes out with the notice, and what is due. Times are Toronto time.", ""]
    order = []
    for w in data["weeks"]:
        n = w["week"]
        cal += [f"## Week {n}: class {when(w['class']['start'])}", "", f"- Section opens: **{when(w['release']['opens_at'])}** ({w['release']['rule']}).",
                f"- Required before class ({w['videos']['required_minutes']} minutes of video): {', '.join('`' + v + '`' for v in w['videos']['required']) or 'no video'}"
                + (f"; one of {', '.join('`' + v + '`' for v in w['videos']['required_one_of']['videos'])} ({w['videos']['required_one_of']['label']['en'].lower()})" if w['videos']['required_one_of'] else "")
                + ("; reading: " + "; ".join(r['en'] for r in w['required_reading']) if w['required_reading'] else "") + ".",
                f"- Optional videos in the section: {', '.join('`' + v + '`' for v in w['videos']['optional'] if v not in (w['videos']['required_one_of'] or {'videos': []})['videos']) or 'none'}."]
        if w["videos"]["in_class"]:
            cal.append(f"- Of these, shown in class: {', '.join('`' + v + '`' for v in w['videos']['in_class'])}.")
        needed = [v for v in ids(w["videos"]["before_class"]) if v in new]
        if needed:
            cal.append(f"- New videos that must exist by then: {', '.join('`' + v + '`' + (' (priority 2)' if new[v]['priority'] == 2 else '') for v in needed)}.")
        for m in w["materials"]:
            cal.append(f"- Handout `{m['id']}` opens {when(m['release_at'])}: {m['title']['en']}.")
        cal.append(f"- Notice: {when(w['notice']['send_at'])} (`{w['notice']['en']}`, `{w['notice']['fr']}`)" + (" **says there is no class the following Monday**." if w["notice"]["no_class_next_monday"] else "."))
        for h in w["homework"]:
            cal.append(f"- Due {when(h['due'])}: {h['title']['en']}" + (f" (Brightspace \"{h['submit']['folder']}\")." if h["submit"]["folder"] else " (nothing to upload)."))
        for sl in w["platform"]["slots"]:
            sim = sl.get("sim")
            cal.append(f"- Slot {'(proposed) ' if sl.get('proposed') else ''}`{sl['kind']}` {when(sl['start'])} to {datetime.fromisoformat(sl['end']):%H:%M}, team {sl['team']}, running {', '.join(sl['running'])}" + (f", breakpoint `{sim['breakpoint']}`" if sim else "") + ".")
        cal.append("")
        order.append({"week": n, "title": w["theme"], "videos": ids(w["videos"]["before_class"]) + w["videos"]["in_class"]})
    (HERE / "RELEASE_CALENDAR.md").write_text("\n".join(cal), encoding="utf-8")
    placed = [v for o in order for v in o["videos"]]
    assert len(placed) == len(set(placed)), sorted(v for v in set(placed) if placed.count(v) > 1)
    (HERE / "course_order_winter2027.yaml").write_text(
        "# Proposed replacement for video/course_order.yaml (WP3 owns that file): each video in the week whose\n"
        "# class it prepares (it opens with the previous class's notice). Generated by tools/build_schedule.py.\n"
        + yaml.safe_dump({"weeks": order}, sort_keys=False, allow_unicode=True, width=110), encoding="utf-8")
    rub = {"A1": "completion", "A2": "MCR marking guide (4 rows, 0 to 2)", "A3": "decision-log key (0 to 3)", "A4": "CLO 1.2, 1.3, 3.1, 3.2, 3.4, 2.4, 4.4; reflection: 6.2",
           "A5": "completion and quality key (0 to 3)", "A6": "CLO 1.4, 2.3, 4.2, 3.3", "A7": "CLO 4.4, 4.2", "A8": "CLO 4.2, 4.4", "A9": "CLO 6.2, 6.3, 4.3 (plus two SYS 5186 criteria)"}
    bs = ["# Brightspace folders to create", "", "Generated by `tools/build_schedule.py`. One assignment folder per row. Open each folder when the homework is announced (the notice of that week). The due time is the one shown; what happens to a folder after its due time is the instructor's setting in Brightspace.", "",
          "| Folder | Individual or team | Opens | Due | File name | Assessment | Rubric or key to attach |", "|---|---|---|---|---|---|---|"]
    seen = set()
    for w in data["weeks"]:
        for h in w["homework"]:
            f = h["submit"]["folder"]
            if not f or f in seen:
                continue
            seen.add(f)
            op = w["notice"]["send_at"] if h["id"] not in ("HW06-PDRDECK", "HW01-READY") else (data["weeks"][4]["notice"]["send_at"] if h["id"] == "HW06-PDRDECK" else data["weeks"][0]["release"]["opens_at"])
            bs.append(f"| {f} | {h['who']} | {when(op)} | {when(h['due'])} | `{h['submit']['filename']}` | {h['assessment'] or ''} | {rub.get(h['assessment'], '')} |")
    bs += ["", "A6 (the operator session) is marked live in class and needs a grade item without a folder. The traffic-light survey needs one anonymous survey that can be reused each week."]
    (HERE / "BRIGHTSPACE_FOLDERS.md").write_text("\n".join(bs) + "\n", encoding="utf-8")


def main() -> int:
    data = build()
    assert sum(a["weight"]["GNG3100"] for k, a in data["assessments"].items() if k != "status") == 100
    assert sum(a["weight"]["SYS5186"] for k, a in data["assessments"].items() if k != "status") == 100
    for w in data["weeks"]:
        assert date.fromisoformat(w["class"]["date"]).weekday() == 0, w["week"]
        for h in w["homework"]:
            dt = datetime.fromisoformat(h["due"])
            assert dt.weekday() in (0, 3), (w["week"], h["id"])
    header = ("# ORBIT NORTH (GNG 3100 / SYS 5186), winter 2027: the weekly schedule.\n"
              "# GENERATED by tools/build_schedule.py. Do not edit by hand.\n"
              "# Times are ISO 8601 with the America/Toronto offset (-05:00 until 14 March 2027, then -04:00).\n")
    text = header + yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=110)
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("schedule.yaml current" if ok else "schedule.yaml is STALE: rebuild")
        return 0 if ok else 1
    OUT.write_text(text, encoding="utf-8")
    write_videos_needed()
    write_release_calendar(data)
    print(f"wrote {OUT} ({len(data['weeks'])} weeks)")
    for w in data["weeks"]:
        print(w["week"], w["class"]["weekday"], w["class"]["date"], "opens", w["release"]["opens_at"], "hw", sorted({h['due'] for h in w['homework']}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
