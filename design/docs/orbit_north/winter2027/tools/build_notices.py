#!/usr/bin/env python3
"""Write notices/weekNN.en.md and .fr.md from the texts below and the dates in schedule.yaml.

    python3 design/docs/orbit_north/winter2027/tools/build_notices.py

Every date in a notice is a placeholder filled from schedule.yaml ({due}, {next}, {noclass},
{deck}, {portfolio}), so a notice cannot disagree with the calendar. Each notice has the three
parts the brief asks for. The summary is written before the class takes place, as what the class
set out to do; the line between the instructor-edit markers is the one to change after class.
"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fr_typography import fr_typo  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
EN_D = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
EN_M = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
FR_D = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
FR_M = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def d_en(dt, with_time=True):
    s = f"{EN_D[dt.weekday()]} {dt.day} {EN_M[dt.month - 1]}"
    return s + (f" at {dt:%H:%M}" if with_time else "")


def d_fr(dt, with_time=True):
    day = "1er" if dt.day == 1 else str(dt.day)
    s = f"{FR_D[dt.weekday()]} {day} {FR_M[dt.month - 1]}"
    return s + (f" à {dt.hour} h {dt.minute:02d}".replace(" h 00", " h") if with_time else "")


SUBJECT = {"en": "ORBIT NORTH, week {n}: today's class, homework for {due_day}, what comes next",
           "fr": "ORBIT NORTH, semaine {n} : le cours d'aujourd'hui, le travail pour le {due_day}, la suite"}
HEAD = {"en": ("Today's class", "Homework", "Next week"), "fr": ("Le cours d'aujourd'hui", "Travail à remettre", "La semaine prochaine")}
BS = {"en": "Everything is submitted in Brightspace, in the folder named in each item. Add your AI-use note to each file.",
      "fr": "Tout se remet dans Brightspace, dans le dossier indiqué pour chaque élément. Ajoutez votre note sur l'utilisation de l'IA à chaque fichier."}
SIGN = {"en": "Franz", "fr": "Franz"}

# week: lang: (summary, editable line, [homework items], next)
N = {
1: {
 "en": ("Thank you for a good first evening. We introduced ourselves, looked at what Canada does in space, and got everyone signed in to the course site, to c2o.live and to Brightspace. Then we set out to define the need our mission answers, to compare other ways of meeting it, and to press \"Create mission and start design\" with three choices made: spacecraft type, orbit type and launch option.",
        "We got as far as planned: the class mission now exists in SpaceCDF.",
        ["**Readiness form.** Fill in the PDF form (course site, week 1) and upload it to the folder \"W01 Readiness form\".",
         "**Decision log.** Export tonight's log from the logbook and upload it to \"W01 Decision log\". It should hold the need, the alternatives and the three choices, each with your reason.",
         "**MCR slides.** Prepare your own Mission Concept Review: 5 slides, 1 minute, your understanding of the mission. The brief, the template and a short video are now on the course site. Upload a PDF to \"W01 MCR slides\"."],
        "Class starts with the MCR presentations: one minute each, from one merged deck, in the order posted on the course site by Sunday evening. After that everyone takes the customer role to enter the needs, and we work at the mission and segment level, with a first trade study."),
 "fr": ("Merci pour cette première soirée. Nous avons fait connaissance, regardé ce que le Canada fait dans l'espace, et connecté tout le monde au site du cours, à c2o.live et à Brightspace. Nous voulions ensuite définir le besoin auquel répond notre mission, comparer d'autres façons d'y répondre, et appuyer sur « Créer la mission et commencer la conception » avec trois choix faits : le type d'engin spatial, le type d'orbite et l'option de lancement.",
        "Nous sommes allés aussi loin que prévu : la mission de la classe existe maintenant dans SpaceCDF.",
        ["**Formulaire de préparation.** Remplissez le formulaire PDF (site du cours, semaine 1) et déposez-le dans le dossier « W01 Readiness form ».",
         "**Journal des décisions.** Exportez le journal de ce soir depuis le carnet de bord et déposez-le dans « W01 Decision log ». Il doit contenir le besoin, les options et les trois choix, chacun avec votre raison.",
         "**Diapositives de la MCR.** Préparez votre propre revue de concept de mission : 5 diapositives, 1 minute, votre compréhension de la mission. Les consignes, le gabarit et une courte vidéo sont maintenant sur le site du cours. Déposez un PDF dans « W01 MCR slides »."],
        "Le cours commence par les présentations de la MCR : une minute chacun, à partir d'un seul diaporama commun, dans l'ordre affiché sur le site du cours d'ici dimanche soir. Ensuite, tout le monde prend le rôle de client pour saisir les besoins, puis nous travaillons au niveau de la mission et des segments, avec une première étude de compromis."),
},
2: {
 "en": ("Tonight everyone presented their view of the mission in one minute. We then set out to enter the customer needs together, rank them, define the mission and segment blocks, modes and first requirements, settle the ground, launch and user segments, and run a first orbit trade.",
        "We got as far as planned. Your subteam for weeks 3 to 5 is listed on the course site.",
        ["**Decision log.** Export tonight's log and upload it to \"W02 Decision log\".",
         "**Subteam video.** Watch the introduction to your assigned subteam (course site, week 3). Nothing to upload. Come with one question for your subteam."],
        "You work in your space-segment subteam: the requirements on your subsystem, a first sizing with two options, and your numbers in the budget."),
 "fr": ("Ce soir, chacun a présenté sa vision de la mission en une minute. Nous voulions ensuite saisir ensemble les besoins du client, les classer, définir les blocs de la mission et des segments, les modes et les premières exigences, arrêter les segments sol, lancement et utilisateurs, et mener un premier compromis d'orbite.",
        "Nous sommes allés aussi loin que prévu. Votre sous-équipe pour les semaines 3 à 5 est affichée sur le site du cours.",
        ["**Journal des décisions.** Exportez le journal de ce soir et déposez-le dans « W02 Decision log ».",
         "**Vidéo de la sous-équipe.** Regardez l'introduction à votre sous-équipe (site du cours, semaine 3). Rien à déposer. Venez avec une question pour votre sous-équipe."],
        "Vous travaillez dans votre sous-équipe du segment spatial : les exigences de votre sous-système, un premier dimensionnement avec deux options, et vos valeurs dans le bilan."),
},
3: {
 "en": ("Tonight the subteams started on the spacecraft. Each one set out to write the requirements missing from its subsystem, to make a first sizing with two options, and to put its numbers in the budget. We ended with the first roll-up of the whole design.",
        "The first roll-up is on the course site; it shows where the design is over its limits.",
        ["**Decision log.** Export and upload to \"W03 Decision log\".",
         "**Videos.** Watch the first half of the subsystem videos and the video describing the PDR (course site, week 4). Nothing to upload."],
        "Second evening in subteams. By the end, every part of your subsystem will have been looked at: sized, decided, or marked open with an owner. The PDR brief and the report template are now on the course site; the PDR is on {pdr}."),
 "fr": ("Ce soir, les sous-équipes ont commencé le travail sur l'engin spatial. Chacune voulait rédiger les exigences manquantes de son sous-système, faire un premier dimensionnement avec deux options, et inscrire ses valeurs dans le bilan. Nous avons terminé par la première consolidation de l'ensemble de la conception.",
        "La première consolidation est sur le site du cours ; elle montre où la conception dépasse ses limites.",
        ["**Journal des décisions.** Exportez-le et déposez-le dans « W03 Decision log ».",
         "**Vidéos.** Regardez la première moitié des vidéos des sous-systèmes et la vidéo qui décrit la PDR (site du cours, semaine 4). Rien à déposer."],
        "Deuxième soirée en sous-équipes. À la fin, chaque partie de votre sous-système aura été examinée : dimensionnée, décidée, ou marquée ouverte avec un responsable. Les consignes de la PDR et le gabarit du rapport sont maintenant sur le site du cours ; la PDR a lieu le {pdr}."),
},
4: {
 "en": ("Tonight each subteam set out to look at every part of its subsystem, to walk a neighbouring subteam through it, and to answer the issues that subteam raised.",
        "The tally of finished and open elements per subteam is on the course site.",
        ["**Decision log and coverage checklist.** Export the log, add a photo or scan of your subteam's checklist, and upload to \"W04 Decision log\".",
         "**Videos.** Watch the remaining subsystem videos and the one on exporting content (course site, week 5). Nothing to upload."],
        "The subteams come back together. We collect the conflicts between subsystems, settle them at mixed tables, and start preparing the PDR."),
 "fr": ("Ce soir, chaque sous-équipe voulait examiner toutes les parties de son sous-système, le présenter à une sous-équipe voisine, et répondre aux points que celle-ci a soulevés.",
        "Le décompte des éléments terminés et ouverts par sous-équipe est sur le site du cours.",
        ["**Journal des décisions et liste de couverture.** Exportez le journal, ajoutez une photo ou une numérisation de la liste de votre sous-équipe, et déposez le tout dans « W04 Decision log ».",
         "**Vidéos.** Regardez les vidéos des sous-systèmes restantes et celle sur l'exportation du contenu (site du cours, semaine 5). Rien à déposer."],
        "Les sous-équipes se retrouvent. Nous rassemblons les conflits entre sous-systèmes, nous les réglons à des tables mixtes, et nous commençons à préparer la PDR."),
},
5: {
 "en": ("Tonight the whole team set out to resolve the conflicts between subsystems, to run the PDR checklist, and to start the PDR slides and report.",
        "The conflicts still open, with their owners, are listed on the course site.",
        ["**Decision log.** Export and upload to \"W05 Decision log\". Include each conflict you took part in: how it was resolved and who agreed.",
         "**Conflicts.** Every conflict still open is resolved in the tool before the PDR.",
         "**PDR presentation and report.** Keep working on both with your subteam. The merged PDR deck is uploaded to \"W06 PDR presentation\" by {deck}. The report is due after the PDR, on {pdr_report}."],
        "**There is no class next Monday, {noclass}: it is reading week.** We meet again on {next} for the Preliminary Design Review. The whole class presents: the top level first, then each subteam for 7 minutes with 3 minutes of questions. The presentation is graded. The template for your individual reflection is now on the course site."),
 "fr": ("Ce soir, toute l'équipe voulait résoudre les conflits entre sous-systèmes, passer la liste de contrôle de la PDR, et commencer les diapositives et le rapport de la PDR.",
        "Les conflits encore ouverts, avec leurs responsables, sont affichés sur le site du cours.",
        ["**Journal des décisions.** Exportez-le et déposez-le dans « W05 Decision log ». Indiquez chaque conflit auquel vous avez pris part : comment il a été résolu et qui a donné son accord.",
         "**Conflits.** Tous les conflits encore ouverts sont résolus dans l'outil avant la PDR.",
         "**Présentation et rapport de la PDR.** Continuez à y travailler avec votre sous-équipe. Le diaporama commun de la PDR est déposé dans « W06 PDR presentation » au plus tard le {deck}. Le rapport est à remettre après la PDR, le {pdr_report}."],
        "**Il n'y a pas de cours lundi prochain, le {noclass} : c'est la semaine de lecture.** Nous nous retrouvons le {next} pour la revue de conception préliminaire. Toute la classe présente : le niveau supérieur d'abord, puis chaque sous-équipe pendant 7 minutes, suivies de 3 minutes de questions. La présentation est notée. Le gabarit de votre réflexion individuelle est maintenant sur le site du cours."),
},
6: {
 "en": ("Tonight was the Preliminary Design Review. The team leader and Systems presented the top level, each subteam presented its subsystem and answered a review board made up of another subteam, and each board left two actions to answer.",
        "Thank you all: every subteam presented. Marks and the boards' actions come back within a week.",
        ["**PDR report.** One team document with a named section per subteam, with the review package exported from SpaceCDF. Upload to \"W06 PDR report\".",
         "**Individual reflection.** Fill in the template: your reflection on the design process, and your feedback on the design tool and on the course so far. Upload to \"W06 Individual reflection\".",
         "**Videos.** Watch the introduction to operations videos (course site, week 7). Nothing to upload."],
        "Operations training starts. We look at the mission we will fly (EOSAT-1), walk through all the operations tools, assign the operations roles in two teams, Garnet and Grey, and walk through the first spacecraft pass."),
 "fr": ("Ce soir avait lieu la revue de conception préliminaire. Le chef d'équipe et l'ingénierie système ont présenté le niveau supérieur, chaque sous-équipe a présenté son sous-système et répondu à un comité de revue formé d'une autre sous-équipe, et chaque comité a laissé deux actions à traiter.",
        "Merci à toutes et à tous : chaque sous-équipe a présenté. Les notes et les actions des comités vous reviennent d'ici une semaine.",
        ["**Rapport de la PDR.** Un seul document d'équipe, avec une section nommée par sous-équipe et le dossier de revue exporté de SpaceCDF. Déposez-le dans « W06 PDR report ».",
         "**Réflexion individuelle.** Remplissez le gabarit : votre réflexion sur le processus de conception, et vos commentaires sur l'outil de conception et sur le cours jusqu'ici. Déposez-la dans « W06 Individual reflection ».",
         "**Vidéos.** Regardez les vidéos d'introduction à l'exploitation (site du cours, semaine 7). Rien à déposer."],
        "La formation à l'exploitation commence. Nous regardons la mission que nous allons piloter (EOSAT-1), nous parcourons tous les outils d'exploitation, nous attribuons les rôles d'exploitation en deux équipes, Grenat et Gris, et nous suivons pas à pas le premier passage du satellite."),
},
7: {
 "en": ("Tonight we moved from design to operations. We set out to meet EOSAT-1, find our way around mission control, the planner and the wall display, form the Garnet and Grey teams with their positions and observers, and fly the first pass (card LEOP-001) once per team.",
        "Both teams flew the first pass. Your team and position are listed on the course site.",
        ["**First-pass log.** Fill in the template from what you saw and did at your position, as operator and as observer. Upload to \"W07 First-pass log\".",
         "**Videos.** Watch the second set of introduction to operations videos (course site, week 8). Nothing to upload."],
        "We walk through all of LEOP in flight order, the two teams taking turns on console while the other observes. Then each team meets a known contingency. The portfolio briefs are on the course site from this week, so you can start collecting evidence."),
 "fr": ("Ce soir, nous sommes passés de la conception à l'exploitation. Nous voulions découvrir EOSAT-1, nous repérer dans le contrôle de mission, le planificateur et l'affichage mural, former les équipes Grenat et Gris avec leurs postes et leurs observateurs, et réaliser le premier passage (fiche LEOP-001) une fois par équipe.",
        "Les deux équipes ont réalisé le premier passage. Votre équipe et votre poste sont affichés sur le site du cours.",
        ["**Journal du premier passage.** Remplissez le gabarit à partir de ce que vous avez vu et fait à votre poste, aux consoles et en observation. Déposez-le dans « W07 First-pass log ».",
         "**Vidéos.** Regardez la deuxième série de vidéos d'introduction à l'exploitation (site du cours, semaine 8). Rien à déposer."],
        "Nous parcourons toute la LEOP dans l'ordre de vol ; les deux équipes se relaient aux consoles pendant que l'autre observe. Ensuite, chaque équipe affronte une contingence connue. Les consignes du portfolio sont sur le site du cours dès cette semaine, pour que vous puissiez commencer à rassembler vos preuves."),
},
8: {
 "en": ("Tonight the two teams set out to fly every LEOP card in order, from first acquisition to the end of LEOP, taking turns on console and observing. Each team then worked one contingency: no telemetry at the start of a pass, and an under-voltage.",
        "We flew all seven LEOP cards and both contingencies.",
        ["**Decision log.** The decisions you took or advised at your position, with the reason and what you saw in telemetry. Upload to \"W08 Decision log\".",
         "**Observation log.** Your timed comments on the cards you observed. Upload to \"W08 Observation log\".",
         "**Videos.** Watch the console video for your position and the LEOP card videos (course site, week 9). Nothing to upload."],
        "Commissioning. Grey starts on console. We fly five of the commissioning cards, read the others from their entry and exit states, and meet three more contingencies. At the end I explain how the two simulation evenings run."),
 "fr": ("Ce soir, les deux équipes voulaient dérouler toutes les fiches de la LEOP dans l'ordre, de la première acquisition à la fin de la LEOP, en se relayant aux consoles et en observation. Chaque équipe a ensuite traité une contingence : absence de télémesure au début d'un passage, et sous-tension.",
        "Nous avons déroulé les sept fiches de la LEOP et les deux contingences.",
        ["**Journal des décisions.** Les décisions que vous avez prises ou conseillées à votre poste, avec la raison et ce que vous avez vu en télémesure. Déposez-le dans « W08 Decision log ».",
         "**Journal d'observation.** Vos commentaires horodatés sur les fiches que vous avez observées. Déposez-le dans « W08 Observation log ».",
         "**Vidéos.** Regardez la vidéo de console de votre poste et les vidéos des fiches LEOP (site du cours, semaine 9). Rien à déposer."],
        "La mise en service. L'équipe Gris commence aux consoles. Nous déroulons cinq des fiches de mise en service, nous lisons les autres à partir de leurs états d'entrée et de sortie, et nous rencontrons trois nouvelles contingences. À la fin, j'explique le déroulement des deux soirées de simulation."),
},
9: {
 "en": ("Tonight the teams set out to commission the spacecraft: the power checkout, the actuator checkout, the mode transitions, payload power-on and the cooler, and first light with a mixed crew. Three contingencies arrived on the way: a reaction-wheel anomaly, an over-temperature and a rejected telecommand.",
        "We flew the planned cards and all three contingencies.",
        ["**Decision log.** Upload to \"W09 Decision log\".",
         "**Observation log.** Upload to \"W09 Observation log\".",
         "**Videos.** Watch the commissioning and first-light videos and the simulation briefing (course site, week 10). Nothing to upload."],
        "Simulation 1. Team Garnet is on console for the whole session and team Grey observes. I inject failures without announcing them. Arrive by 17:20 so desks and the voice loop are ready at 17:30. Garnet hands in a decision log from the live session; Grey hands in an observer critique report. The briefs are on the course site."),
 "fr": ("Ce soir, les équipes voulaient mettre le satellite en service : la vérification de l'alimentation, la vérification des actionneurs, les transitions de mode, la mise sous tension de la charge utile et du refroidisseur, et la première lumière avec un équipage mixte. Trois contingences sont arrivées en chemin : une anomalie de roue de réaction, une surchauffe et une télécommande rejetée.",
        "Nous avons déroulé les fiches prévues et les trois contingences.",
        ["**Journal des décisions.** Déposez-le dans « W09 Decision log ».",
         "**Journal d'observation.** Déposez-le dans « W09 Observation log ».",
         "**Vidéos.** Regardez les vidéos de la mise en service et de la première lumière, ainsi que le briefing de simulation (site du cours, semaine 10). Rien à déposer."],
        "Simulation 1. L'équipe Grenat est aux consoles pendant toute la séance et l'équipe Gris observe. J'injecte des pannes sans les annoncer. Arrivez pour 17 h 20, afin que les consoles et la boucle vocale soient prêtes à 17 h 30. L'équipe Grenat remet un journal des décisions de la séance en direct ; l'équipe Gris remet un rapport de critique de l'observateur. Les consignes sont sur le site du cours."),
},
10: {
 "en": ("Tonight team Garnet flew EOSAT-1 through LEOP for the whole session while team Grey observed each position. Failures were injected without warning, and we closed with a debrief in which the operators spoke first and the observers second.",
        "Well flown, Garnet, and thank you, Grey, for the careful observation.",
        ["**Team Garnet: decision log from the live session.** Your decisions at your position, with the console log. Upload to \"W10 Decision log\".",
         "**Team Grey: observer critique report.** Your report on the position you observed, with your observation log attached. Upload to \"W10 Observer critique\"."],
        "**There is no class next Monday, {noclass}: it is the Easter break.** We meet again on {next}, when the teams swap: Grey on console, Garnet observing, in commissioning. For {review_day} each team prepares a 15-minute mission review; the brief is now on the course site."),
 "fr": ("Ce soir, l'équipe Grenat a piloté EOSAT-1 pendant la LEOP durant toute la séance, tandis que l'équipe Gris observait chaque poste. Des pannes ont été injectées sans préavis, et nous avons terminé par un débriefing où les opérateurs ont parlé en premier et les observateurs ensuite.",
        "Bravo à l'équipe Grenat, et merci à l'équipe Gris pour son observation attentive.",
        ["**Équipe Grenat : journal des décisions de la séance en direct.** Vos décisions à votre poste, avec le journal de console. Déposez-le dans « W10 Decision log ».",
         "**Équipe Gris : rapport de critique de l'observateur.** Votre rapport sur le poste observé, avec votre journal d'observation en annexe. Déposez-le dans « W10 Observer critique »."],
        "**Il n'y a pas de cours lundi prochain, le {noclass} : c'est le congé de Pâques.** Nous nous retrouvons le {next}, et les équipes échangent : l'équipe Gris aux consoles, l'équipe Grenat en observation, pendant la mise en service. Pour le {review_day}, chaque équipe prépare une revue de mission de 15 minutes ; les consignes sont maintenant sur le site du cours."),
},
11: {
 "en": ("Tonight the teams swapped. Team Grey flew EOSAT-1 through commissioning for the whole session while team Garnet observed, with failures injected and a debrief at the end.",
        "Well flown, Grey, and thank you, Garnet, for the careful observation.",
        ["**Team Grey: decision log from the live session.** Upload to \"W11 Decision log\".",
         "**Team Garnet: observer critique report.** Upload to \"W11 Observer critique\".",
         "**Both teams: mission review.** A 15-minute team presentation on the simulation you ran and what worked well or badly as a team. Upload the slides to \"W12 Mission review\" by {review}. This item has its own deadline."],
        "Our last class. The two mission reviews come first. Then we review the whole course together, look at the Master of Systems Engineering, compare your skills with the systems-engineering outcomes, and go through what the individual portfolio asks for. Bring your exported decision logs."),
 "fr": ("Ce soir, les équipes ont échangé leurs rôles. L'équipe Gris a piloté EOSAT-1 pendant la mise en service durant toute la séance, tandis que l'équipe Grenat observait, avec des pannes injectées et un débriefing à la fin.",
        "Bravo à l'équipe Gris, et merci à l'équipe Grenat pour son observation attentive.",
        ["**Équipe Gris : journal des décisions de la séance en direct.** Déposez-le dans « W11 Decision log ».",
         "**Équipe Grenat : rapport de critique de l'observateur.** Déposez-le dans « W11 Observer critique ».",
         "**Les deux équipes : revue de mission.** Une présentation d'équipe de 15 minutes sur la simulation que vous avez menée et sur ce qui a bien ou mal fonctionné en équipe. Déposez les diapositives dans « W12 Mission review » au plus tard le {review}. Cet élément a sa propre échéance."],
        "Notre dernier cours. Les deux revues de mission viennent en premier. Ensuite, nous faisons ensemble le bilan du cours, nous regardons la maîtrise en ingénierie des systèmes, nous comparons vos compétences aux résultats d'apprentissage en ingénierie des systèmes, et nous passons en revue ce que demande le portfolio individuel. Apportez vos journaux des décisions exportés."),
},
12: {
 "en": ("Tonight both teams presented their mission reviews. We then reviewed the course together, looked at the Master of Systems Engineering, placed our own skills against the systems-engineering outcomes, and started the portfolio outlines.",
        "Thank you for the term, and for everything you wrote on the review boards; I will use it.",
        ["**Individual reflective portfolio.** GNG 3100: a review of all the decisions you submitted over the course. SYS 5186: a critical, literature-informed review of the mission design and the operations training from a systems-engineering perspective (the course textbooks count as literature). The briefs and rubrics are on the course site. Upload to \"W12 Portfolio\" by {portfolio}."],
        "There are no more classes. I answer questions about the portfolio by e-mail until the deadline. Export anything you want to keep from the tools before {portfolio_day}."),
 "fr": ("Ce soir, les deux équipes ont présenté leur revue de mission. Nous avons ensuite fait ensemble le bilan du cours, regardé la maîtrise en ingénierie des systèmes, situé nos propres compétences au regard des résultats d'apprentissage en ingénierie des systèmes, et commencé le plan des portfolios.",
        "Merci pour cette session, et pour tout ce que vous avez écrit sur les tableaux du bilan ; je m'en servirai.",
        ["**Portfolio réflexif individuel.** GNG 3100 : un bilan de toutes les décisions que vous avez remises pendant le cours. SYS 5186 : un examen critique, appuyé sur la littérature, de la conception de la mission et de la formation à l'exploitation du point de vue de l'ingénierie des systèmes (les manuels du cours comptent comme littérature). Les consignes et les grilles sont sur le site du cours. Déposez-le dans « W12 Portfolio » au plus tard le {portfolio}."],
        "Il n'y a plus de cours. Je réponds par courriel aux questions sur le portfolio jusqu'à l'échéance. Exportez des outils tout ce que vous souhaitez conserver avant le {portfolio_day}."),
},
}


def main() -> int:
    sched = yaml.safe_load((HERE / "schedule.yaml").read_text(encoding="utf-8"))
    weeks = {w["week"]: w for w in sched["weeks"]}
    hwdue = {h["id"]: datetime.fromisoformat(h["due"]) for w in sched["weeks"] for h in w["homework"]}
    portfolio = datetime.fromisoformat(sched["portfolio_due"])
    for n, w in weeks.items():
        thursday = datetime.fromisoformat(w["class"]["date"] + "T23:59").replace(tzinfo=None)
        thursday = datetime.fromisoformat(next(h["due"] for h in w["homework"] if datetime.fromisoformat(h["due"]).weekday() == 3)) if n < 12 else portfolio
        assert thursday.weekday() == 3
        for lang, fmt in (("en", d_en), ("fr", d_fr)):
            summary, edit, items, nxt = N[n][lang]
            gap = w["notice"]["no_class_next_monday"]
            ph = {
                "due": fmt(thursday), "due_day": fmt(thursday, False),
                "next": fmt(datetime.fromisoformat(w["next_class"]), False) if w["next_class"] else "",
                "noclass": fmt(datetime.fromisoformat(gap["date"]), False).split(" ", 1)[1] if gap else "",
                "pdr": fmt(datetime.fromisoformat(weeks[6]["class"]["date"]), False),
                "deck": fmt(hwdue["HW06-PDRDECK"]), "pdr_report": fmt(hwdue["HW06-PDRREP"]),
                "review": fmt(hwdue["HW11-REVIEW"]), "review_day": fmt(datetime.fromisoformat(weeks[12]["class"]["date"]), False),
                "portfolio": fmt(portfolio), "portfolio_day": fmt(portfolio, False),
            }
            if ("{noclass}" in nxt) != bool(gap):
                raise SystemExit(f"week {n} {lang}: the no-class line and the calendar disagree")
            h1, h2, h3 = HEAD[lang]
            due_line = {"en": f"Due **{ph['due']}** (Toronto time).", "fr": f"À remettre au plus tard le **{ph['due']}** (heure de Toronto)."}[lang]
            if n == 12:
                due_line = {"en": f"One item, due **{ph['portfolio']}** (Toronto time).", "fr": f"Un seul élément, à remettre au plus tard le **{ph['portfolio']}** (heure de Toronto)."}[lang]
            next_head = h3 if n < 12 else {"en": "After the course", "fr": "Après le cours"}[lang]
            if gap:
                next_head = {"en": "Next class", "fr": "Le prochain cours"}[lang]
            body = [
                "---", f"week: {n}", f"lang: {lang}", f"send_at: \"{w['notice']['send_at']}\"",
                "subject: \"" + SUBJECT[lang].format(n=n, due_day=ph["due_day"]) + "\"", "---", "",
                f"## 1. {h1}", "", summary.format(**ph), "",
                "<!-- instructor-edit:start (change this line after class if needed) -->", edit.format(**ph), "<!-- instructor-edit:end -->", "",
                f"## 2. {h2}", "", due_line, "",
            ] + [f"- {i.format(**ph)}" for i in items] + ["", BS[lang], "", f"## 3. {next_head}", "", nxt.format(**ph), "", SIGN[lang], ""]
            text = "\n".join(body)
            (HERE / "notices" / f"week{n:02d}.{lang}.md").write_text(fr_typo(text) if lang == "fr" else text, encoding="utf-8")
    print("wrote 24 notices")
    return 0


if __name__ == "__main__":
    sys.exit(main())
