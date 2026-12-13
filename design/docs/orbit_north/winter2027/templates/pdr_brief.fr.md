# Revue de conception préliminaire (PDR) : consignes, gabarit de rapport et grille

**Quoi.** Toute la classe présente sa conception préliminaire : le niveau supérieur, puis chaque sous-système. Ensuite, un rapport d'équipe.

**Quand.** En classe le {{class:6}}. Le diaporama commun est à déposer dans Brightspace au plus tard le {{due:HW06-PDRDECK}} (dossier « W06 PDR presentation »). Le rapport est à remettre au plus tard le {{due:HW06-PDRREP}}. Votre réflexion individuelle est à remettre au même moment et a son propre gabarit.

**Pondération.** {{weight:A4}}, en trois parties.

| Partie | Qui | Part de la note du cours |
|---|---|---|
| Présentation | Notée par sous-équipe ; la section de niveau supérieur est notée pour les rôles de chef d'équipe et d'ingénierie système | 10 % |
| Rapport | Un seul document d'équipe ; chaque sous-équipe est notée sur sa section et sur l'ensemble | 10 % |
| Réflexion individuelle (processus de conception, outil de conception, cours jusqu'ici) | Individuel | 5 % |

{{grad:A4}}

## Ce que décide une PDR

Une revue de conception préliminaire (Preliminary Design Review, PDR) vérifie que la conception est assez complète et cohérente pour passer à la conception détaillée : les exigences sont arrêtées, chaque sous-système a une conception qui les satisfait avec de la marge, les interfaces sont connues, les principaux risques ont un responsable, et chaque exigence dit comment elle sera vérifiée. Un comité de revue pose des questions et laisse des actions.

## La présentation

| Partie | Qui | Durée |
|---|---|---|
| Niveau supérieur : le besoin, le concept, les exigences, les bilans avec marges, les principaux risques, les licences nécessaires à la mission, la philosophie des modèles, l'enchaînement des essais et les lacunes de vérification encore ouvertes, les conflits résolus | Chef d'équipe et ingénierie système | 15 minutes, puis 5 de questions |
| Chaque sous-système : ce qu'il doit faire, la conception retenue et une option écartée, ses lignes de bilan et ses marges, ses interfaces, la vérification de ses exigences, ses points ouverts | Chaque sous-équipe à son tour | 7 minutes, puis 3 de questions |

- Un seul diaporama pour la classe. Le rôle de chef d'équipe le dépose.
- Une seule personne parle par diapositive. Chaque membre d'une sous-équipe parle ou répond à une question.
- Incluez la décision sur laquelle vous aimeriez le moins être interrogés.
- Chaque sous-équipe forme aussi le comité de revue d'une autre sous-équipe : elle pose la première question et laisse deux actions, saisies dans l'outil.
- Vous pouvez présenter en français ou en anglais.

## Le rapport

Un seul document pour la classe, construit à partir du dossier de revue exporté de SpaceCDF (voir la vidéo sur l'exportation du contenu). Longueur suggérée : 4 pages pour le niveau supérieur, 2 à 3 pages par sous-système, et les tableaux exportés en annexe.

### Gabarit du rapport

**1. La mission (chef d'équipe, ingénierie système).** Le besoin et qui l'éprouve. Le concept et les options écartées. L'architecture de la mission et des segments, avec les segments non spatiaux. Les exigences de haut niveau. Les bilans de masse, de puissance, de données et de liaison, avec leurs marges. Les cinq principaux risques. Les licences et les démarches réglementaires nécessaires à la mission (spectre, télédétection, atténuation des débris, contrôle des exportations) et les points où un avis professionnel serait requis. Les conflits entre sous-systèmes et la façon dont chacun a été résolu.

- 1.1 Vérification : la matrice de vérification en résumé (combien d'exigences à chaque niveau, par quelles méthodes), la philosophie des modèles et sa raison, les campagnes dans l'ordre, et l'ébauche du plan d'essais corrigée par l'équipe. Indiquez les lacunes encore ouvertes, qui en est responsable, et celles qui font l'objet d'une dérogation, avec quel risque. Chaque besoin et chaque exigence de mission indispensables montrent leur chemin jusqu'à la recette ou jusqu'à une vérification en orbite.

**2. à 10. Une section par sous-système (la sous-équipe, nommée).**

- 2.1 Ce que le sous-système doit faire : les exigences qui portent sur lui, y compris celles que la sous-équipe a rédigées.
- 2.2 La conception : les éléments, les équipements choisis, une option étudiée et la raison de son rejet.
- 2.3 Les chiffres : résultats de dimensionnement, lignes de bilan, marges, et les hypothèses sous-jacentes.
- 2.4 Interfaces : ce que le sous-système attend des autres et ce qu'il leur fournit.
- 2.5 La vérification de chaque exigence (méthode, niveau, étape, critère), et les campagnes auxquelles la sous-équipe participe.
- 2.6 Points ouverts et risques, chacun avec un responsable.
- 2.7 Les deux actions du comité de revue et la réponse à chacune.

**11. Annexe.** Le dossier de revue exporté (arborescence des exigences, bilans, fiches de décision, registre des risques), la matrice de vérification (CSV ou PDF) et le plan d'essais corrigé par l'équipe.

**12. Utilisation de l'IA.** Une note pour l'équipe (voir ci-dessous).

## Grille

La présentation et le rapport sont notés sur sept lignes de la grille du programme ; la réflexion est notée sur la ligne 6.2, reproduite dans son gabarit. Le tableau donne la part de la note du cours que porte chaque ligne dans cette évaluation.

{{rows:A4}}

Deux lignes de la liste de contrôle de la PDR dans l'outil doivent être satisfaites avant la revue : aucune exigence ne garde une lacune de vérification qui bloque la PDR, et la philosophie des modèles est consignée comme décision d'équipe.

Pour la ligne 1.3, voici ce que montre chaque niveau dans l'outil et dans le rapport.

| Niveau | Ce que montre le dossier de la PDR |
|---|---|
| 1 | Des méthodes nommées pour quelques exigences ; ni niveaux ni étapes ; pas de plan. |
| 2 | Chaque exigence a une entrée ; les essais n'ont pas de critère ; les vérifications se situent à un seul niveau ; pas de campagnes. |
| 3 (attendu de GNG 3100) | Chaque exigence est complète ; les critères sont tirés des mesures ; la consolidation atteint le niveau de chaque exigence ; les besoins indispensables vont jusqu'à la recette ou à l'orbite ; les campagnes sont proposées, modifiées et acceptées ; la philosophie des modèles est consignée avec sa raison. |
| 4 (attendu de SYS 5186) | Le plan justifie ses choix : des analyses avec les essais qui les valident, les risques du protovol nommés, les exigences réglementaires closes à la bonne étape, des dérogations avec leur risque, les problèmes d'ordre résolus, l'ébauche corrigée par l'équipe. |

{{rubric:1.2,1.3,3.1,3.2,3.4,2.4,4.4}}

Résultats d'apprentissage du cours évalués : LO 2, LO 3, LO 4, LO 5 et, pour SYS 5186, LO G1 et LO G2.

{{ai}}
