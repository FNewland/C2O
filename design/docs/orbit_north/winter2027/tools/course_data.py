"""Data the owner ruled on, 11 December 2026 (evening), read by build_schedule.py and written into
schedule.yaml so that the syllabus, the briefs, the notices and the Moodle course take it from one
place.

1. REQUIRED: per week, what a student must watch or read before class. The rule is 30 minutes of
   video at most (or a book chapter in its place); everything else in the week's section is an
   optional resource. A week where each person watches one video of a set (their own design role
   in week 3, their own console in week 9) lists the set under ``one_of``.
2. READING and LINKS: optional resources per week (chapters of the two published books, D1
   Concurrent Spacecraft Design and O1 Spacecraft Mission Operations, and open web references).
3. DIFFERS: per assessment, what is the same for GNG 3100 and SYS 5186, what SYS 5186 adds, and what
   level 3 (expected of GNG 3100) and level 4 (expected of SYS 5186) look like in that assessment.
4. RUBRIC_ROWS: the programme rubric rows of each assessment with their share of the assessment.
   Row 1.3 sits inside A4 (owner ruling 5 on verification planning).

Video lengths come from the storyboards (``length_min``). The 54 storyboards written before
December 2026 state none; their length is estimated from the narration at 75 English words a
minute, the mean rate of the 29 storyboards that do state one, and marked as an estimate.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[5]
STORYBOARDS = REPO / "video" / "storyboards"
MAX_REQUIRED_MIN = 30
WORDS_PER_MIN = 75


def _says(x, out: list) -> None:
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "say":
                out.append(v.get("en", "") if isinstance(v, dict) else str(v))
            else:
                _says(v, out)
    elif isinstance(x, list):
        for v in x:
            _says(v, out)


def video_minutes() -> dict[str, dict]:
    """{id: {"min": n, "source": "storyboard" | "estimate"}} for every storyboard."""
    out = {}
    for p in sorted(STORYBOARDS.glob("*.yaml")):
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        if d.get("length_min"):
            out[d["id"]] = {"min": int(d["length_min"]), "source": "storyboard"}
        else:
            said: list[str] = []
            _says(d, said)
            words = len(re.findall(r"\w+", " ".join(said)))
            out[d["id"]] = {"min": max(2, round(words / WORDS_PER_MIN)), "source": "estimate"}
    return out


def L(en: str, fr: str) -> dict:
    return {"en": en, "fr": fr}


SEAT_VIDEOS = [f"V-SEAT-{i:02d}" for i in range(1, 12)]
CONSOLE_VIDEOS = [f"V-CNSL-{i:02d}" for i in range(1, 8)]

# week: videos (everyone), one_of (each person watches one of the set), reading (required reading)
REQUIRED = {
    1: dict(videos=["V-DES-01", "V-DES-02", "V-CRS-01"],
            reading=[L("The sheet of candidate mission needs (one page) and how the class will choose between them",
                       "La feuille des besoins de mission proposés (une page) et la façon dont la classe choisira")]),
    2: dict(videos=["V-CRS-02", "V-DES-03", "V-SCDF-01", "V-SCDF-25", "V-SCDF-27"]),
    3: dict(videos=["V-DES-04", "V-SCDF-04"],
            one_of=dict(label=L("The introduction to your own design role", "L'introduction à votre propre rôle de conception"), videos=SEAT_VIDEOS)),
    4: dict(videos=["V-CRS-03", "V-DES-06", "V-SCDF-02", "V-SCDF-18"]),
    5: dict(videos=["V-SCDF-26", "V-SCDF-05", "V-SCDF-19", "V-SCDF-20"]),
    6: dict(videos=["V-DES-13", "V-SCDF-15", "V-SCDF-07", "V-SCDF-23", "V-DES-12", "V-SCDF-21"]),
    7: dict(videos=["V-OPS-14", "V-OPS-15", "V-OPS-01", "V-CON-06"]),
    8: dict(videos=["V-OPS-16", "V-OPS-02", "V-OPS-03", "V-PLN-01"]),
    9: dict(videos=["V-OPS-10", "V-OPS-11"],
            one_of=dict(label=L("The console video of your own position", "La vidéo de console de votre propre poste"), videos=CONSOLE_VIDEOS)),
    10: dict(videos=["V-CRS-04"],
             reading=[L("Book 2, Spacecraft Mission Operations, chapter 16 (Routine Operations), sections 16.1, 16.2 and 16.4",
                        "Livre 2, Exploitation des missions spatiales, chapitre 16 (les opérations de routine), sections 16.1, 16.2 et 16.4")]),
    11: dict(videos=[],
             reading=[L("Book 2, Spacecraft Mission Operations, chapter 17 (Handling Anomalies), sections 17.4 to 17.7. This chapter takes the place of a video this week.",
                        "Livre 2, Exploitation des missions spatiales, chapitre 17 (le traitement des anomalies), sections 17.4 à 17.7. Ce chapitre remplace la vidéo cette semaine.")]),
    12: dict(videos=["V-CRS-05"]),
}

B1 = ("Book 1, Concurrent Spacecraft Design, ", "Livre 1, Conception concourante d'engins spatiaux, ")
B2 = ("Book 2, Spacecraft Mission Operations, ", "Livre 2, Exploitation des missions spatiales, ")


def b1(en: str, fr: str) -> dict:
    return L(B1[0] + en, B1[1] + fr)


def b2(en: str, fr: str) -> dict:
    return L(B2[0] + en, B2[1] + fr)


# Optional reading per week: chapters of the two published books (titles as printed).
READING = {
    1: [b1("chapters 1 to 3: concurrent design, the Canadian space ecosystem and its regulation, international standards",
           "chapitres 1 à 3 : la conception concourante, l'écosystème spatial canadien et sa réglementation, les normes internationales")],
    2: [b1("chapters 4 to 7: mission needs and the concept of operations, requirements, functions, the orbit",
           "chapitres 4 à 7 : les besoins de mission et le concept d'opérations, les exigences, les fonctions, l'orbite")],
    3: [b1("chapter 8 (architecture, interfaces and budgets) and the chapter of your subsystem among 9 to 12",
           "chapitre 8 (architecture, interfaces et bilans) et le chapitre de votre sous-système parmi les chapitres 9 à 12"),
        b1("chapter 2, the sections on licences, for the Comms and Payload subteams and the team leader",
           "chapitre 2, les sections sur les licences, pour les sous-équipes Communications et Charge utile et le chef d'équipe")],
    4: [b1("chapters 9 to 13: the subsystems and the choice of equipment", "chapitres 9 à 13 : les sous-systèmes et le choix des équipements"),
        b1("chapter 14, verification and validation", "chapitre 14, vérification et validation")],
    5: [b1("chapters 14 and 15: verification and validation; risk, interface control and FMECA",
           "chapitres 14 et 15 : vérification et validation ; risques, maîtrise des interfaces et AMDEC")],
    6: [b1("chapter 16, cost estimation and design reviews", "chapitre 16, estimation des coûts et revues de conception")],
    7: [b2("chapters 1 to 3 and 6: from design to operations, EOSAT-1, packets and services, the mission control system",
           "chapitres 1 à 3 et 6 : de la conception à l'exploitation, EOSAT-1, paquets et services, le système de contrôle de mission")],
    8: [b2("chapters 4, 5, 7 and 14: the operations centre, voice loops, procedures, LEOP",
           "chapitres 4, 5, 7 et 14 : le centre d'opérations, les boucles vocales, les procédures, la LEOP")],
    9: [b2("chapters 15 and 18, and sections 17.1 to 17.3: commissioning, contingency cards, the method for anomalies",
           "chapitres 15 et 18, et sections 17.1 à 17.3 : la mise en service, les fiches de contingence, la méthode face aux anomalies")],
    10: [b2("chapters 8 and 12, and section 13.4: planning, phases and readiness, simulation campaigns",
            "chapitres 8 et 12, et section 13.4 : la planification, les phases et l'aptitude opérationnelle, les campagnes de simulation")],
    11: [b2("sections 17.8 and 17.9 (cases) and chapter 19 (emergencies and end of life)",
            "sections 17.8 et 17.9 (cas) et chapitre 19 (urgences et fin de vie)")],
    12: [b2("sections 1.4 and 1.6", "sections 1.4 et 1.6"),
         b1("chapter 19, rehearsing the mission: an operations walk-through of the design",
            "chapitre 19, répéter la mission : un parcours opérationnel de la conception")],
}

# Optional web links per week (open references already named in the syllabus, and the regulators' own pages).
LINKS = {
    1: [dict(title=L("NASA, CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers", "NASA, CubeSat 101 (en anglais)"),
             url="https://www.nasa.gov/wp-content/uploads/2017/03/nasa_csli_cubesat_101_508.pdf")],
    2: [dict(title=L("NASA Systems Engineering Handbook (SP-2016-6105 Rev 2)", "NASA Systems Engineering Handbook (SP-2016-6105 Rev 2, en anglais)"),
             url="https://www.nasa.gov/reference/systems-engineering-handbook/")],
    3: [dict(title=L("Global Affairs Canada, guide to the Remote Sensing Space Systems Act", "Affaires mondiales Canada, guide de la Loi sur les systèmes de télédétection spatiale"),
             url="https://international.gc.ca/world-monde/issues_development-enjeux_developpement/peace_security-paix_securite/RSSSA-guide-LSTS.aspx?lang=eng")],
    5: [dict(title=L("Space Systems Engineering curriculum (Lisa Guerra, NASA and Texas Space Grant), for self-study", "Programme Space Systems Engineering (Lisa Guerra, NASA et Texas Space Grant), en anglais, pour l'étude autonome"),
             url="https://spacese.spacegrant.org")],
}

# ---------------------------------------------------------------------------------------------
# Rubric rows per assessment, with the share of the assessment each row carries. Equal shares
# unless stated. A4 is 25 % of the course: 20 % on the presentation and the report, marked on seven
# rows (row 1.3 added by the owner's ruling), and 5 % on the individual reflection (row 6.2).
# ---------------------------------------------------------------------------------------------
RUBRIC_ROWS = {
    "A1": {},
    "A2": {"1.1": 1, "4.1": 1, "4.4": 1},
    "A3": {"2.4": 1},
    "A4": {"1.2": 3, "1.3": 3, "3.1": 3, "3.2": 3, "3.4": 2, "2.4": 3, "4.4": 3, "6.2": 5},
    "A5": {"6.1": 1},
    "A6": {"1.4": 1, "2.3": 1, "4.2": 1, "3.3": 1},
    "A7": {"4.4": 1, "4.2": 1},
    "A8": {"4.2": 1, "4.4": 1},
    "A9": {"6.2": 1, "6.3": 1, "4.3": 1},
}
A4_PARTS = [
    dict(id="presentation", title=L("Presentation", "Présentation"), points=10, who="team"),
    dict(id="report", title=L("Report", "Rapport"), points=10, who="team"),
    dict(id="reflection", title=L("Individual reflection", "Réflexion individuelle"), points=5, who="individual"),
]

# ---------------------------------------------------------------------------------------------
# GNG 3100 (expected at programme level 3) and SYS 5186 (expected at level 4), per assessment.
# same: what both codes do. adds: what SYS 5186 adds. l3, l4: what the level looks like here.
# ---------------------------------------------------------------------------------------------
DIFFERS = {
    "A1": dict(
        same=L("The same form, marked for completion.", "Le même formulaire, noté sur le fait qu'il est rempli."),
        adds=L("Nothing.", "Rien."),
        l3=L("Every field filled.", "Tous les champs remplis."),
        l4=L("Every field filled.", "Tous les champs remplis.")),
    "A2": dict(
        same=L("Five slides, one minute, the same marking guide and the same three rubric rows.",
               "Cinq diapositives, une minute, le même guide de notation et les trois mêmes lignes de grille."),
        adds=L("Slide 4 names two stakeholders whose needs pull in different directions. Slide 5 names one other way of putting the mission together and why you set it aside.",
               "La diapositive 4 nomme deux parties prenantes dont les besoins tirent dans des directions différentes. La diapositive 5 nomme une autre façon d'assembler la mission et la raison de l'écarter."),
        l3=L("The need, who has it, measured needs and a picture of the segments, within the minute.",
             "Le besoin, qui l'éprouve, des besoins mesurés et un schéma des segments, dans la minute."),
        l4=L("The same, plus the tension between stakeholders and what would make the class change the concept.",
             "La même chose, avec en plus la tension entre parties prenantes et ce qui amènerait la classe à changer de concept.")),
    "A3": dict(
        same=L("The same weekly export from the tool, the same weeks and the same key out of 3.",
               "Le même export hebdomadaire de l'outil, les mêmes semaines et le même barème sur 3."),
        adds=L("Each week, one decision in the log carries the number behind it (a margin, a risk rating, a comparison of two options) and what it changes for another role or position.",
               "Chaque semaine, une décision du journal porte le chiffre qui la fonde (une marge, une cote de risque, une comparaison de deux options) et ce qu'elle change pour un autre rôle ou un autre poste."),
        l3=L("Each decision has its options, the choice and the reason, in your own words.",
             "Chaque décision a ses options, le choix et la raison, dans vos propres mots."),
        l4=L("One decision a week is argued with a number and followed to its effect on another role.",
             "Une décision par semaine est argumentée par un chiffre et suivie jusqu'à son effet sur un autre rôle.")),
    "A4": dict(
        same=L("The same presentation, the same team report, the same individual reflection and the same rubric rows.",
               "La même présentation, le même rapport d'équipe, la même réflexion individuelle et les mêmes lignes de grille."),
        adds=L("You coordinate the interfaces of your subteam's subsystem and sign section 2.4 of its part of the report. You add one page, under your name, that evaluates a trade with numbers (margins or a risk-adjusted comparison), and answer the board's question on it.",
               "Vous coordonnez les interfaces du sous-système de votre sous-équipe et signez la section 2.4 de sa partie du rapport. Vous y ajoutez, sous votre nom, une page qui évalue un compromis par des chiffres (marges ou comparaison pondérée par le risque), et vous répondez à la question du comité à son sujet."),
        l3=L("Requirements traced, a design that meets them with margin, one alternative rejected with a reason, every requirement with its verification.",
             "Des exigences tracées, une conception qui les satisfait avec marge, une option écartée avec sa raison, chaque exigence avec sa vérification."),
        l4=L("The same, plus the interfaces led across subteams, the trade defended with numbers, and a verification plan that argues its choices.",
             "La même chose, avec en plus les interfaces menées entre sous-équipes, le compromis défendu par des chiffres, et un plan de vérification qui justifie ses choix.")),
    "A5": dict(
        same=L("The same first-pass log and observation logs, on the same key out of 3.",
               "Le même journal du premier passage et les mêmes journaux d'observation, sur le même barème sur 3."),
        adds=L("Nothing more to hand in. The weight is lower because the portfolio carries more.",
               "Rien de plus à remettre. La pondération est plus faible parce que le portfolio compte davantage."),
        l3=L("What happened, when, and what the operator did, in timed entries.",
             "Ce qui s'est passé, quand, et ce que l'opérateur a fait, en entrées horodatées."),
        l4=L("Timed entries that also give the likely cause and the effect on another position.",
             "Des entrées horodatées qui donnent aussi la cause probable et l'effet sur un autre poste.")),
    "A6": dict(
        same=L("The same session, the same team mark on rows 1.4, 2.3 and 4.2.",
               "La même séance, la même note d'équipe sur les lignes 1.4, 2.3 et 4.2."),
        adds=L("You lead a named part of the team's operations (for example a recovery, or the plan for the next two passes) and are marked on row 3.3, Technical decision leadership, for it.",
               "Vous menez une partie nommée des opérations de l'équipe (par exemple une reprise, ou le plan des deux prochains passages) et vous êtes noté à ce titre sur la ligne 3.3, leadership des décisions techniques."),
        l3=L("Decisions at your position taken from telemetry, with the card, and said on the loop.",
             "Des décisions à votre poste prises à partir de la télémesure, avec la fiche, et annoncées sur la boucle."),
        l4=L("The same, plus a decision that involved several positions, led to its end and handed over in writing.",
             "La même chose, avec en plus une décision touchant plusieurs postes, menée à son terme et transmise par écrit.")),
    "A7": dict(
        same=L("The same report on the position you observed, sections 1 to 6, on rows 4.4 and 4.2.",
               "Le même rapport sur le poste observé, sections 1 à 6, sur les lignes 4.4 et 4.2."),
        adds=L("Section 7: one finding related to a source on operations, human factors or systems engineering, and what the source adds to your recommendation.",
               "La section 7 : une constatation reliée à une source sur l'exploitation, les facteurs humains ou l'ingénierie des systèmes, et ce que la source ajoute à votre recommandation."),
        l3=L("Findings with times and effects, and recommendations the operators could act on.",
             "Des constatations avec leurs heures et leurs effets, et des recommandations que les opérateurs peuvent appliquer."),
        l4=L("The same, plus a finding tested against a source and a recommendation that says what it costs the team.",
             "La même chose, avec en plus une constatation confrontée à une source et une recommandation qui dit ce qu'elle coûte à l'équipe.")),
    "A8": dict(
        same=L("The same 15-minute team presentation and the same rubric rows; every member speaks or answers.",
               "La même présentation d'équipe de 15 minutes et les mêmes lignes de grille ; chaque membre parle ou répond."),
        adds=L("The SYS 5186 members of the team prepare and present the part \"Next time\" as a proposal argued from the logs and the observers' reports.",
               "Les membres SYS 5186 de l'équipe préparent et présentent la partie « La prochaine fois » comme une proposition appuyée sur les journaux et les rapports des observateurs."),
        l3=L("An accurate account of what worked and what did not, with evidence.",
             "Un compte rendu exact de ce qui a fonctionné ou non, preuves à l'appui."),
        l4=L("The same, plus a change the next team could adopt, with how they would know it worked.",
             "La même chose, avec en plus un changement que la prochaine équipe pourrait adopter, et la façon de savoir s'il a fonctionné.")),
    "A9": dict(
        same=L("An individual portfolio built on your own submitted logs, on rows 6.2, 6.3 and 4.3.",
               "Un portfolio individuel construit sur vos propres journaux remis, sur les lignes 6.2, 6.3 et 4.3."),
        adds=L("Its own brief: a critical, literature-informed review of 2500 to 3000 words (GNG 3100 reviews its decisions in 1500 to 2000), five sources or more, an improvement proposal, and two further criteria.",
               "Ses propres consignes : un examen critique appuyé sur la littérature, de 2500 à 3000 mots (GNG 3100 fait le bilan de ses décisions en 1500 à 2000 mots), cinq sources ou plus, une proposition d'amélioration, et deux critères supplémentaires."),
        l3=L("Your decisions reviewed with evidence: what changed in how you decide, and where your knowledge ran out.",
             "Vos décisions passées en revue, preuves à l'appui : ce qui a changé dans votre façon de décider, et là où vos connaissances se sont arrêtées."),
        l4=L("A position argued from evidence and sources, which says where the course departed from recognised practice and whether that was justified.",
             "Une position argumentée à partir de preuves et de sources, qui dit où le cours s'est écarté des pratiques reconnues et si cela se justifiait.")),
}

# What the owner settled on 11 December 2026 (written into schedule.yaml under ``decided``).
DECIDED = {
    "mission_need": "chosen by the class in week 1 from a sheet of candidate needs (templates/mission_need_examples)",
    "homework_deadline": "Thursday 23:59 after the class",
    "pdr_deck": "Monday 22 February 12:00",
    "pdr_report": "Thursday 25 February 23:59",
    "mission_review_slides": "Monday 12 April 12:00",
    "portfolio": "Thursday 22 April 23:59",
    "required_video_minutes_per_week": MAX_REQUIRED_MIN,
    "mcr": "individual, 5 slides, 1 minute; the instructor builds the merged deck; 30 minutes in class",
    "class_size": "10 to 40; every session plan says how each hands-on block scales at 10, 20 and 40",
    "simulator_days": "class 17:30 to 20:30, two team practice slots to 23:00, simulator off at 23:10",
    "weeks_10_11": "a routine operations day, the same for both teams, with a different contingency each week; the choice is kept on the server",
    "lecture_decks": "not posted on Moodle",
    "design_margin_percent": 10,
    "logbooks_kept_until": "2027-05-14",
    "spacecdf_guided_mode": True,
    "late_work": "no late or missed-work policy text in the syllabus",
    "levels": "GNG 3100 is expected at programme level 3, SYS 5186 at level 4",
}
