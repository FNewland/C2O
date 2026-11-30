# Chapitre 19 — Phases des opérations de mission, procédures et fiches de contingence

> **Lectures préalables conseillées.** ECSS-E-ST-70C (*Ground systems and operations*) ; ECSS-E-ST-70-11C Rev.1 (*Space segment operability*) ; ECSS-E-ST-70-32C (*Test and operations procedure language*) ; ECSS-E-ST-70-41C (*Telemetry and telecommand packet utilization*, PUS-C) ; NASA *Systems Engineering Handbook*, §3.8–§3.9 (phases E et F) ; GSFC-STD-1000 Rev. I, règle 3.10 (préparation des opérations en vol). Lecture complémentaire (ouvrages non libres d'accès) : les chapitres consacrés aux opérations de mission du SMAD et de *The New SMAD*. Ce chapitre suppose acquis le segment sol et la chronologie des opérations du chapitre 17, ainsi que les modes, les niveaux FDIR, les types de procédures et les niveaux d'escalade des anomalies du chapitre 18. Il suit la mission du lancement au retrait de service, phase par phase, et donne les fiches de référence d'opérations qui permettent de conduire chaque phase.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Décrire les phases des opérations de mission — préparation avant le lancement, LEOP, recette en orbite, opérations nominales, opérations de contingence et d'urgence, fin de vie — avec les objectifs, les critères d'entrée et de sortie, les effectifs et la durée typique de chacune
2. Répartir les postes de console d'opérations pour une équipe de toute taille et les relier aux postes d'ingénierie de l'équipe de conception
3. Rédiger une fiche de référence d'opérations comportant des préconditions, la télémesure requise, des étapes vérifiées, des critères d'abandon et un état final
4. Constituer les jeux de fiches LEOP, de recette en orbite et nominaux d'un petit satellite à partir de ses modes, de ses équipements et de sa conception FDIR
5. Appliquer la méthode de traitement des anomalies — détecter, mettre en sécurité, diagnostiquer, rétablir, clore — et rédiger des fiches de contingence et d'urgence pour les principales familles d'anomalies
6. Planifier la passivation de fin de vie et le retrait de service d'un satellite dépourvu de propulsion

---

## 19.1 Les phases des opérations de mission

Un satellite est exploité par des personnes qui suivent des procédures écrites à travers un segment sol. Aucun des trois n'a volé avant le lancement, et chaque phase de la mission leur demande autre chose : la LEOP ne se vole qu'une fois, sous la pression du temps, par une équipe qui n'a jamais vu le vrai satellite ; la recette en orbite est méthodique et lente ; les opérations nominales sont répétitives et doivent devenir peu coûteuses ; les contingences surviennent sans prévenir ; et la fin de vie est la dernière occasion de laisser l'orbite propre. Cette section présente les phases ; le reste du chapitre donne les procédures qui permettent de les conduire.

### 19.1.1 Du lancement au retrait de service

Le tableau 19.1 liste les phases des opérations avec leurs critères d'entrée et de sortie, pour l'exemple fil rouge 3U d'observation de la Terre, EOSat-3U (tableau 18.1 du chapitre 18). Les phases correspondent à la phase E (utilisation) et à la phase F (retrait de service) de l'ECSS et aux phases E et F de la NASA (tableau 1.2 du chapitre 1) ; chaque frontière de phase est une revue au cours de laquelle le projet décide, sur la base de preuves, que la mission peut se poursuivre.

**Tableau 19.1** — Phases des opérations d'EOSat-3U : objectifs, critères d'entrée et de sortie, effectifs et durée typique.

| Phase | Objectif | Critères d'entrée | Critères de sortie (revue) | Effectifs | Durée typique |
|-------|-----------|----------------|------------------------|----------|------------------|
| **Préparation avant le lancement** | Produits d'opérations complets et validés ; équipe formée | Procédures de vol rédigées ; base de données de mission et segment sol livrés | Procédures validées sur le satellite ou sur un modèle représentatif ; équipe certifiée ; segment sol réceptionné (ORR, puis FRR et LRR) | Noyau de l'équipe d'opérations, à temps partiel puis à temps plein | 6 à 12 mois avant le lancement |
| **LEOP** | Établir le contact, confirmer que le satellite a survécu au lancement, l'amener dans un état stable, à bilan d'énergie positif et pointé vers le Soleil | Séparation (T+0) | Liaison bidirectionnelle au débit opérationnel ; attitude stable ; orbite déterminée ; tous les équipements en bonne santé (première revue d'état après le lancement) | 24 h/24, 7 j/7, trois équipes (chapitre 17, §17.4.1) | 0 à 72 h |
| **Recette en orbite** | Vérifier chaque équipement, étalonner les capteurs, activer la FDIR, vérifier les performances de la charge utile | Sortie de la LEOP ; satellite en mode nominal (attente) | Tous les équipements recettés ; performances de la charge utile mesurées par rapport aux exigences ; FDIR activée (revue des résultats de recette en orbite, CRR ; PLAR à la NASA) | 16 h/24, 7 j/7, deux équipes | 1 à 4 semaines |
| **Opérations nominales** | Livrer les données de mission au rythme et au coût prévus | CRR franchie | Fin de la mission prévue, ou décision de fin de mission (revue de fin de vie, ELR) | 8 h/24, 5 j/7, ou passages automatisés | Durée de la mission (3 ans pour EOSat-3U) |
| **Opérations de contingence et d'urgence** | Maintenir le satellite en sécurité, diagnostiquer et rétablir | Une anomalie, dans n'importe quelle phase | Satellite revenu dans l'état qu'il avait quitté, ou dans un état dégradé accepté ; rapport d'anomalie ouvert (§19.6) | Astreinte ; montée en puissance selon le niveau de gravité (chapitre 18, §18.5.1) | Heures à semaines |
| **Fin de vie et retrait de service** | Passiver le satellite et cesser ses émissions ; laisser l'orbite décroître | ELR franchie | Satellite passivé, émetteurs éteints, autorités informées (revue de clôture de mission) | 8 h/24, 5 j/7 | 1 à 4 semaines |

Les opérations de contingence et d'urgence ne sont pas une phase au sens du calendrier : elles se superposent à toutes les autres. Une sous-tension de la batterie en LEOP et la même sous-tension au sixième mois se traitent avec la même fiche, mais par une équipe qui sait des choses très différentes sur ce à quoi ressemble la « normale ».

*[Source : ECSS-M-ST-10C Rev.1 §4.4 (phases E et F et leurs revues : ORR, FRR, LRR, CRR, ELR, revue de clôture de mission) ; NASA SEH Rev 2 §3.8–§3.9 ; ESA, « Liftoff! » (ESOC : la LEOP d'une mission d'agence dure typiquement de trois à quatorze jours, avec une présence 24 h/24) ; chapitre 17, §17.4, pour les durées et les effectifs propres aux CubeSats]*

### 19.1.2 Préparation opérationnelle avant le lancement

Avant le lancement, l'équipe d'opérations produit et valide les produits avec lesquels elle volera : le plan des opérations en vol (le ConOps du chapitre 18 rendu exécutable), les jeux de fiches de ce chapitre, la base de données de mission (chaque paramètre de télémesure avec ses limites et chaque télécommande avec ses paramètres et sa vérification), les produits de dynamique du vol et le programme des passages de la LEOP. L'ECSS-E-ST-70C exige que le segment sol et la préparation des opérations soient validés avant le lancement, et les règles GOLD de Goddard demandent des essais de bout en bout, du satellite au centre de contrôle, ainsi qu'une répétition de chaque opération critique et de contingence prévue avant le vol.

La validation des procédures fait partie de ce travail. Chaque fiche est exécutée au moins une fois sur le satellite de vol pendant l'intégration, ou sur un modèle représentatif de celui-ci, avec le vrai segment sol, de façon à montrer que chaque télécommande est acceptée et que chaque résultat attendu est observable en télémesure. Les agences y ajoutent des essais d'aptitude opérationnelle au cours desquels l'équipe vole les fiches LEOP et de contingence sur un simulateur pendant que des pannes sont injectées sans préavis ; une équipe universitaire peut faire de même autour d'une table, une personne jouant le satellite à partir des bilans de puissance et de données. Les constats deviennent des modifications de procédures, de la FDIR et des effectifs, closes avant la revue d'aptitude opérationnelle (ORR). Une fiche qui n'a jamais été exécutée est un brouillon, pas une procédure.

*[Source : ECSS-E-ST-70C §5.5–§5.6 ; GSFC-STD-1000 Rev. I, règle 3.10 et tableau 3.10 ; ESA, « Is this the real launch, or is this just fantasy? », 2020]*

### 19.1.3 Qui pilote le satellite : les postes de console

L'équipe de contrôle du vol est organisée en postes de console, chacun doté d'une autorité définie et d'un ensemble défini de télémesures qu'il surveille. Le tableau 19.2 donne les postes utilisés sur toutes les fiches de ce chapitre et le poste d'ingénierie de l'équipe de conception (tableau 1.4 du chapitre 1 ; partie IV) qui apporte normalement les connaissances correspondantes — souvent la même personne dans un petit projet.

**Tableau 19.2** — Postes de console d'opérations utilisés sur les fiches.

| Poste | Responsabilité | Autorité | Surveille | Origine dans l'équipe de conception |
|----------|---------------|-----------|---------|--------------------|
| **FD — directeur de vol** | Autorité de décision globale ; coordonne l'équipe ; déclare la gravité des anomalies (chapitre 18, §18.5.1) | GO / NO-GO sur toute commande non routinière | La situation d'ensemble ; l'horloge | Ingénieur des opérations de mission |
| **EPS — énergie et thermique** | Production d'énergie, batterie, commutation des charges, réchauffeurs, températures | Commandes de charges et de réchauffeurs dans le cadre d'une fiche approuvée | Tension du bus, état de charge, courant du générateur, températures | Ingénieur énergie ; ingénieur thermique |
| **AOCS — contrôle d'attitude et d'orbite (SCAO)** | Modes d'attitude, capteurs, roues, magnétocoupleurs, pointage | Commandes SCAO dans le cadre d'une fiche approuvée | Mode, vitesses angulaires, erreur de pointage, vitesses des roues | Ingénieur SCAO |
| **DH — gestion des données et FDIR** | Ordinateur de bord, logiciel, mémoire, programme de bord, configuration FDIR, temps | Commandes logiciel, mémoire et FDIR dans le cadre d'une fiche approuvée | Compteurs de redémarrages et de commandes, journal FDIR, erreurs mémoire, remplissage des mémoires | Ingénieur logiciel (OBDH) |
| **TT&C — télécommunications et station sol** | Programmation de l'antenne, acquisition de la liaison, configuration des liaisons montante et descendante | Configuration de la station sol ; commandes des émetteurs dans le cadre d'une fiche | Porteuse, Doppler, niveau du signal, verrouillage trame, marge de liaison | Ingénieur télécommunications ; ingénieur segment sol |
| **PAY — opérateur charge utile** | Planifie et exécute les observations ; gère le bilan de données | Commandes charge utile dans le cadre d'une fiche approuvée | État et température de la charge utile ; remplissage de la mémoire de masse | Responsable charge utile |
| **FDyn — dynamique du vol** | Détermination d'orbite, prévision des passages et des éclipses, alertes de conjonction | Mises à jour des éléments orbitaux | Orbite, heures d'éclipse, géométrie des passages | Analyste de mission |
| **LOG — responsable du journal** | Consigne chaque événement, lecture, commande et décision avec horodatage ; tient à jour le rapport d'anomalie (chapitre 18, §18.5.3) | Aucune — délibérément | Tout | N'importe lequel |

Les télécommandes sont envoyées par le poste responsable de la fiche, sur le GO du directeur de vol. Les petites équipes combinent des postes, et certaines associations fonctionnent mieux que d'autres parce que les postes surveillent des télémesures apparentées (tableau 19.3). Deux règles valent quelle que soit la taille : le directeur de vol ne devrait pas être aussi la personne qui envoie les commandes pendant une anomalie, et quelqu'un doit tenir le journal.

**Tableau 19.3** — Combinaison des postes de console pour des équipes de différentes tailles.

| Personnes de quart | Répartition |
|-----------------|-----------|
| 2 | FD + LOG + FDyn ; un opérateur pour EPS, AOCS, DH, TT&C et PAY (passages de routine automatisés uniquement) |
| 3 | FD + LOG ; opérateur satellite (EPS, AOCS, DH) + TT&C ; PAY + FDyn |
| 4 | FD ; EPS + DH ; AOCS + PAY ; TT&C + FDyn + LOG |
| 5 | FD ; EPS + DH ; AOCS + PAY ; TT&C + FDyn ; LOG |
| 7–8 | Une personne par poste |

La LEOP exige trois équipes de ce type pendant 72 heures, ce qui explique que même une mission universitaire ait brièvement besoin de trois fois son équipe de routine. Trois habitudes des vraies salles de contrôle s'appliquent quelle que soit la taille : toute commande est annoncée avant d'être envoyée (« EPS à FD : demande de GO pour payload power OFF, étape 2 de CTG-01 ») et acquittée (« FD : GO ») ; toute lecture de télémesure est énoncée avec sa plage attendue (« tension du bus 7,8, attendu 7,0 à 8,4, nominal ») ; et personne n'agit hors d'une fiche sans l'accord du directeur de vol.

---

## 19.2 La fiche de référence d'opérations

Une procédure lue sous la pression du temps, à la fin d'une nuit de quart, doit tenir sur une page et être impossible à mal lire. La fiche de référence d'opérations est cette page. Elle met en œuvre la structure de procédure du chapitre 18, §18.4.2, et les corps d'une procédure ECSS-E-ST-70-32C (préconditions, corps principal, surveillance, confirmation) dans une mise en page fixe.

### 19.2.1 Format de la fiche

Chaque fiche de ce manuel comporte les champs du tableau 19.4, dans un tableau d'en-tête, suivi d'un tableau d'étapes à quatre colonnes : numéro d'étape, action, télécommande, et vérification avec l'action à mener si la vérification échoue. Le tableau 18.2 du chapitre 18 en est un exemple complet.

**Tableau 19.4** — Champs d'une fiche de référence d'opérations et leurs équivalents dans l'ECSS-E-ST-70-32C.

| Champ | Contenu | Équivalent ECSS-E-ST-70-32C |
|-------|---------|------------------------------|
| **Fiche** | Identifiant et titre (p. ex. CTG-01 — Délestage sur sous-tension de la batterie) | Identification de la procédure |
| **Phase / catégorie** | Phase des opérations ; nominale, de contingence ou d'urgence (chapitre 18, §18.4.1) | — |
| **Postes** | Poste responsable, qui envoie les commandes ; postes d'appui ; qui donne le GO | — |
| **Objectif** | Ce que la fiche accomplit, en une phrase | Objectif (*goal*) |
| **Préconditions (GO)** | L'état à vérifier avant l'étape 1 ; pour une fiche de contingence, le déclencheur | Corps de préconditions |
| **Télémesure requise** | Paramètres surveillés tout au long de la fiche, avec valeurs attendues ou limites | Paramètres référencés par le corps de surveillance |
| **Abandon / NO-GO** | Conditions qui arrêtent la fiche, et ce qu'il faut faire alors (généralement une autre fiche) | Corps de surveillance (*watchdog*) |
| **État final / fiche suivante** | L'état vérifié à la fin, et la fiche qui suit | Corps de confirmation |
| **Étapes** | Action, télécommande, vérification (télémesure attendue) et action si elle n'est pas observée | Corps principal |

Trois règles rendent une fiche utilisable. Chaque étape qui envoie une télécommande comporte une vérification observable en télémesure avant l'envoi de l'étape suivante. Chaque vérification indique la réponse en cas d'échec — nouvel essai, attente, abandon ou passage à une autre fiche. Et l'état final d'une fiche est la précondition de la suivante, de sorte qu'un jeu de fiches forme une chaîne sans trou.

### 19.2.2 Notation des télécommandes

Les fiches désignent les télécommandes par le service et le sous-type du standard d'utilisation des paquets, TC[service, sous-type], et les rapports de télémesure de même, TM[service, sous-type] (ECSS-E-ST-70-41C, « PUS-C ») ; la fonction ou le paramètre propre à la mission suit en toutes lettres. Le tableau 19.5 liste les services utilisés par les fiches. EOSat-3U transporte ses télécommandes PUS dans des paquets spatiaux CCSDS sur la liaison montante UHF de sa radio AX100 et envoie sa télémesure sur le canal de balise UHF et sur la liaison descendante en bande S (chapitre 12, §12.5.2 ; chapitre 17, §17.3).

**Tableau 19.5** — Services PUS-C utilisés sur les fiches d'EOSat-3U.

| Service | Requêtes et rapports utilisés | Usage |
|---------|---------------------------|----------|
| ST[1] Vérification des requêtes | TM[1,1] / TM[1,2] succès / échec d'acceptation ; TM[1,7] / TM[1,8] succès / échec d'exécution | Vérification de chaque télécommande |
| ST[3] Servitude | TC[3,5] / TC[3,6] activer / désactiver les rapports périodiques ; TC[3,27] rapport ponctuel ; TM[3,25] rapport de servitude | Bilans de santé, configuration de la télémesure |
| ST[5] Rapports d'événements | TM[5,1]–TM[5,4] rapports d'événements, d'informatif à gravité élevée ; TC[5,5] / TC[5,6] activer / désactiver la génération des rapports | Événements FDIR, anomalies |
| ST[6] Gestion de la mémoire | TC[6,2] chargement ; TC[6,5] vidage ; TC[6,9] contrôle | Correctifs, diagnostic mémoire |
| ST[8] Gestion des fonctions | TC[8,1] exécuter une fonction | Changements de mode, alimentation des équipements, déploiements |
| ST[9] Gestion du temps | TM[9,2] rapport de temps CUC | Corrélation du temps |
| ST[11] Programmation datée | TC[11,1] / TC[11,2] activer / désactiver le programme ; TC[11,4] insérer des activités | Plan quotidien, prises de vue |
| ST[12] Surveillance de bord | TC[12,1] / TC[12,2] activer / désactiver des définitions de surveillance ; TC[12,15] / TC[12,16] activer / désactiver la fonction de surveillance | Configuration FDIR |
| ST[15] Stockage et restitution à bord | TC[15,9] lancer la restitution par plage de temps ; TC[15,11] effacer le contenu d'une mémoire jusqu'à une date donnée | Liaison descendante des données scientifiques et du journal d'événements |
| ST[17] Test | TC[17,1] test de connexion *are-you-alive* ; TM[17,2] rapport | Premier contact, vérification de la liaison montante |
| ST[19] Événement-action | TC[19,4] / TC[19,5] activer / désactiver des définitions événement-action | Réponses FDIR |
| ST[20] Gestion des paramètres de bord | TC[20,1] rapporter des valeurs de paramètres ; TC[20,3] modifier des valeurs de paramètres | Seuils, consignes des réchauffeurs, configuration |

### 19.2.3 Le jeu de fiches

Le jeu de fiches d'une mission découle de ses modes, de ses équipements et de sa conception FDIR. Le tableau 19.6 donne celui d'EOSat-3U. Il a été adapté d'un catalogue de procédures rédigé pour un satellite simulé d'observation de la Terre plus grand (7 procédures LEOP, 13 de recette en orbite, 12 nominales, 27 de contingence et 5 d'urgence), en retirant ce qu'EOSat-3U ne possède pas — propulsion, GNSS, cryoréfrigérateur, transpondeurs et calculateurs redondants — et en ajoutant des fiches de fin de vie. Les identifiants sont LEOP-, COM-, NOM-, CTG-, EMG- et EOL- suivis d'un numéro ; les fiches d'UniSat-1 du §19.9 portent le préfixe U-.

**Tableau 19.6** — Fiches de référence d'opérations d'EOSat-3U par phase.

| Jeu de fiches | Nombre de fiches | Fiches complètes dans ce manuel | Catalogue |
|----------|----------------|-------------------------|-----------|
| LEOP | 7 | LEOP-01 (tableau 19.8) | Tableau 19.7 |
| Recette en orbite | 12 | COM-08 (tableau 19.10) | Tableau 19.9 |
| Nominal | 12 | NOM-02 (tableau 18.2 du chapitre 18), NOM-03 (tableau 19.12) | Tableau 19.11 |
| Contingence | 22 | CTG-01, CTG-05, CTG-10, CTG-12, CTG-20 (tableaux 19.17 et 19.19–19.22) ; esquisses au tableau 19.23 | Tableau 19.16 |
| Urgence | 5 | EMG-02 (tableau 19.18) ; esquisses au tableau 19.23 | Tableau 19.16 |
| Fin de vie | 3 | EOL-02 (tableau 19.25) | Tableau 19.24 |
| **Total** | **61** | | |

---

## 19.3 Phase de lancement et de début d'orbite (LEOP)

### 19.3.1 Objectifs, critères d'entrée et de sortie

La LEOP commence à la séparation et se termine lorsque le satellite est stable, à bilan d'énergie positif, pointé vers le Soleil, en contact bidirectionnel à son débit opérationnel et sur une orbite connue. C'est la phase où l'on dispose du moins d'informations et de la plus forte pression temporelle : l'équipe ne connaît encore ni l'attitude du satellite, ni son orbite exacte, ni lequel des objets libérés par le lanceur il est.

La première heure est fixée par des règles, pas par l'équipe (chapitre 17, §17.4.3). Les interrupteurs de déploiement démarrent les minuteries de bord à la séparation ; aucun déploiement n'est permis pendant 30 minutes et aucune émission pendant 45 minutes (exigences de la CubeSat Design Specification et du fournisseur de lancement, chapitre 3, §3.5.2). La séquence de bord déploie ensuite l'antenne UHF à T+30 min et met la balise en marche à T+45 min. Si le premier passage au-dessus de la station a lieu avant T+45 min, il sera silencieux, et le plan LEOP doit l'annoncer à l'avance, afin qu'un premier passage silencieux ne soit pas pris pour une défaillance. Les ailes solaires sont déployées par la séquence de bord dès que la batterie et les vitesses angulaires le permettent (T+6 à T+12 h au chapitre 17), le SCAO amortit la rotation du satellite avec les magnétocoupleurs puis passe au pointage solaire grossier, et l'émetteur en bande S reste éteint jusqu'à ce que l'équipe l'allume pour la première fois dans LEOP-07.

Critères de sortie pour EOSat-3U : liaison UHF bidirectionnelle et liaison descendante en bande S vérifiée à 4 Mbit/s ; pointage solaire avec des vitesses angulaires inférieures au seuil d'amortissement ; bilan d'énergie positif sur au moins trois orbites ; temps de bord corrélé ; orbite identifiée et déterminée ; tous les équipements en bonne santé.

**Tableau 19.7** — Jeu de fiches LEOP d'EOSat-3U.

| Fiche | Titre | Responsable | Objectif | Entrée → sortie | Suivante |
|------|-------|------|-----------|--------------|------|
| LEOP-01 | Première acquisition du signal et première commande | TT&C | Recevoir la balise ; envoyer et vérifier la première télécommande | Séparé, balise en marche → liaison UHF bidirectionnelle | LEOP-02 |
| LEOP-02 | Bilan de santé initial | EPS | Lire chaque paramètre de servitude par rapport à ses limites ; confirmer le déploiement de l'antenne | Liaison bidirectionnelle → santé confirmée, rien de modifié | LEOP-03 |
| LEOP-03 | Vérification du déploiement des ailes solaires | EPS | Confirmer que les deux ailes sont déployées et produisent | Ailes repliées ou déployées → production confirmée | LEOP-04 |
| LEOP-04 | Amortissement et acquisition du Soleil | AOCS | Observer l'amortissement automatique et le passage au pointage solaire grossier | Amortissement → pointage solaire, vitesses faibles | LEOP-05 |
| LEOP-05 | Corrélation du temps de bord | DH | Régler le temps de bord et le corréler avec le temps sol (ST[9]) | Horloge non réglée → horloge corrélée | LEOP-06 |
| LEOP-06 | Identification de l'objet et détermination d'orbite | FDyn | Identifier EOSat-3U parmi les objets du lancement à partir du Doppler ; ajuster la première orbite | Éléments du lancement → orbite propre | LEOP-07 |
| LEOP-07 | Première liaison descendante en bande S | TT&C | Allumer l'émetteur en bande S pour la première fois et vérifier la liaison descendante au débit opérationnel | UHF seule → UHF + bande S vérifiées | COM-01 |

### 19.3.2 Le jeu de fiches LEOP

Le tableau 19.8 est la première fiche de la mission. Elle ne modifie rien à bord ; son seul but est de prouver que l'équipe peut entendre le satellite et être entendue de lui, et de lire la première télémesure de servitude avant de commander quoi que ce soit.

**Tableau 19.8** — Fiche LEOP-01, « Première acquisition du signal et première commande », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | LEOP-01 — Première acquisition du signal et première commande |
| **Phase / catégorie** | LEOP — nominale |
| **Postes** | Responsable : TT&C. Appui : FDyn (prévision de passage, Doppler), EPS (servitude), LOG. GO : FD |
| **Objectif** | Recevoir et décoder la balise UHF, lire la première télémesure de servitude et établir une liaison bidirectionnelle vérifiée |
| **Préconditions (GO)** | Heure de séparation confirmée par le fournisseur de lancement ; éléments orbitaux du lancement chargés ; passage prévu après T+45 min (un passage antérieur est attendu silencieux et seulement écouté) ; station configurée en réception et émission UHF avec une large fenêtre Doppler ; base de données de mission chargée ; tous les postes armés |
| **Télémesure requise** | Tension du bus 7,0–8,4 V ; état de charge de la batterie > 50 % ; température de la batterie 0 à +45 °C ; température de l'OBC −10 à +50 °C ; mode SCAO = DETUMBLE avec vitesse angulaire en baisse ; indicateur de déploiement de l'antenne UHF = 1 ; compteur de redémarrages = 0 |
| **Abandon / NO-GO** | Un paramètre hors limite : cesser de commander pendant ce passage et passer à la fiche de contingence correspondante (CTG-01 énergie, CTG-18 thermique) ; aucune balise à la fin d'un passage commençant après T+45 min : CTG-05 au passage suivant |
| **État final / fiche suivante** | Liaison UHF bidirectionnelle vérifiée ; satellite inchangé (DETUMBLE, bande S éteinte) — fiche suivante LEOP-02 |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Avant l'AOS, pointer la station sur le passage prévu et ouvrir le récepteur sur toute la plage Doppler | — | Station en poursuite ; récepteur prêt à l'AOS prévue. Sinon : corriger avant l'AOS ou passer la main à la station de secours |
| 2 | À l'AOS, rechercher la balise UHF | — | Porteuse à la fréquence prévue dans la fenêtre Doppler ; trames de balise décodées sous 2 min. Sinon : écouter jusqu'à la LOS ; consigner le passage comme silencieux |
| 3 | Lire la balise à voix haute par rapport aux limites de télémesure requises | — | Toutes les valeurs dans leurs limites. Sinon : abandon (voir ci-dessus) |
| 4 | Envoyer la première télécommande | TC[17,1] *are-you-alive* | TM[1,1] et TM[17,2] sous 10 s ; compteur de télécommandes incrémenté. Sinon : revérifier la fréquence montante et la précompensation Doppler et renvoyer une fois ; puis réessayer au passage suivant |
| 5 | Demander un rapport de servitude complet | TC[3,27] rapport ponctuel (toutes les structures de servitude) | TM[3,25] reçu ; tous les paramètres dans leurs limites |
| 6 | Consigner l'heure d'AOS, la courbe Doppler et le niveau du signal pour FDyn | — | Données transmises à FDyn pour LEOP-06 |
| 7 | Le FD déclare la première acquisition terminée | — | Consigné ; GO pour LEOP-02 pendant ce passage ou le suivant |

Les autres fiches LEOP suivent le même schéma. LEOP-02 lit chaque paramètre mais ne commande que des rapports ponctuels. LEOP-03 et LEOP-04 *observent* des séquences de bord au lieu de les commander ; leur valeur réside dans leurs critères d'abandon — une aile qui ne s'est pas déployée à l'heure prévue, ou une vitesse angulaire qui ne diminue pas —, chacun renvoyant à une fiche de contingence. LEOP-06 mérite un mot : un lancement partagé libère des dizaines d'objets, et les premiers jeux d'éléments publiés ne peuvent pas dire lequel est EOSat-3U. FDyn compare les courbes Doppler enregistrées lors des premiers passages aux prévisions pour chaque objet candidat, et l'équipe continue de poursuivre le satellite avec le jeu le mieux ajusté jusqu'à la confirmation de l'identification (chapitre 17, §17.1.4).

---

## 19.4 Recette en orbite

### 19.4.1 Objectifs, critères d'entrée et de sortie

La recette en orbite transforme un satellite qui a survécu en un satellite prêt à travailler. Son ordre est fixé par les dépendances : d'abord l'énergie et la thermique, parce que tout le reste en dépend ; puis la gestion des données et les télécommunications, parce que toutes les vérifications suivantes passent par elles ; puis le SCAO, les capteurs avant les actionneurs et l'étalonnage avant le pointage fin, parce que le pointage de la charge utile en dépend ; puis la FDIR, dont les seuils exigent une télémesure étalonnée ; et la charge utile en dernier. Une équipe qui passe directement à la charge utile a sauté les étapes dont la charge utile dépend.

Critères d'entrée : critères de sortie de la LEOP satisfaits ; satellite en mode nominal (attente) en pointage solaire grossier. Critères de sortie : chaque fiche du tableau 19.9 exécutée et son état final vérifié ; performances de la charge utile mesurées par rapport aux exigences du chapitre 5, §5.6.1 (GSD, bandes, rapport signal sur bruit) ; FDIR entièrement activée ; rapport de recette présenté à la revue des résultats de recette en orbite (CRR).

**Tableau 19.9** — Jeu de fiches de recette en orbite d'EOSat-3U.

| Fiche | Titre | Responsable | Objectif | Suivante |
|------|-------|------|-----------|------|
| COM-01 | Recette de l'EPS | EPS | Vérifier les chaînes du générateur, la charge et la décharge de la batterie, chaque ligne commutée et son courant | COM-02 |
| COM-02 | Vérification du contrôle thermique | EPS | Vérifier les réchauffeurs, les thermistances et les consignes sur plusieurs orbites, éclipse comprise | COM-03 |
| COM-03 | Recette de l'OBDH et de la mémoire de masse | DH | Vérifier la santé du calculateur, la mémoire (compteurs EDAC), les mémoires de paquets, l'exécution du programme | COM-04 |
| COM-04 | Vérification des liaisons TT&C | TT&C | Caractériser les marges UHF et bande S par rapport au bilan de liaison selon l'élévation | COM-05 |
| COM-05 | Étalonnage des capteurs SCAO | AOCS | Étalonner le magnétomètre par rapport à l'IGRF et les senseurs solaires, et vérifier la solution du senseur stellaire par rapport à eux | COM-06 |
| COM-06 | Recette des actionneurs SCAO | AOCS | Vérifier la réponse en vitesse et en couple de chaque roue et la polarité de chaque magnétocoupleur | COM-07 |
| COM-07 | Transitions de mode SCAO | AOCS | Vérifier pointage solaire grossier → pointage fin → poursuite de cible → retour, ainsi que la désaturation | COM-08 |
| COM-08 | Configuration et activation de la FDIR | DH | Charger les seuils de vol et activer les règles de surveillance et événement-action de niveaux 2–3 | COM-09 |
| COM-09 | Mise sous tension et contrôle fonctionnel de la charge utile | PAY | Allumer l'imageur, vérifier sa servitude, ses modes attente et prise de vue | COM-10 |
| COM-10 | Étalonnage de la charge utile | PAY | Images d'obscurité, champs plats et coalignement des bandes | COM-11 |
| COM-11 | Première lumière | PAY | Acquérir et transmettre la première scène ; mesurer la GSD et le rapport signal sur bruit | COM-12 |
| COM-12 | Clôture de la recette et déclaration des opérations nominales | FD | Confirmer tous les critères de sortie ; figer la configuration ; préparer la CRR | NOM-01 |

### 19.4.2 Le jeu de fiches de recette en orbite

Le tableau 19.10 présente la fiche qui relie la recette en orbite à la conception FDIR du chapitre 18, §18.3. Les protections de niveaux 0 et 1 — le chien de garde, les disjonctions sur surintensité de l'EPS et le déclenchement sur sous-tension de la batterie vers le mode survie — sont actives dès la séparation, car le satellite doit se protéger avant que quiconque l'ait entendu. Les règles de niveaux 2 et 3 exigent des seuils qui ne peuvent être réglés correctement qu'à partir de la télémesure de recette : le courant du générateur attendu dans chaque attitude, les températures d'une éclipse réelle, le frottement de ces roues-là.

**Tableau 19.10** — Fiche COM-08, « Configuration et activation de la FDIR », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | COM-08 — Configuration et activation de la FDIR |
| **Phase / catégorie** | Recette en orbite — nominale |
| **Postes** | Responsable : DH. Appui : EPS, AOCS (propriétaires des seuils), LOG. GO : FD |
| **Objectif** | Charger les seuils de vol et activer les règles de surveillance de bord et événement-action de niveaux 2–3 (chapitre 18, §18.3.4) |
| **Préconditions (GO)** | COM-01 à COM-07 terminées ; table des seuils revue au regard des tendances de recette et approuvée par les propriétaires des seuils ; état de charge de la batterie > 70 % ; deux passages consécutifs disponibles (activation au premier, vérification au second) |
| **Télémesure requise** | Journal FDIR et rapports d'événements (TM[5,x]) ; état de la surveillance et des définitions événement-action ; tension du bus et état de charge ; mode SCAO |
| **Abandon / NO-GO** | Une règle se déclenche à tort en fonctionnement normal : désactiver cette définition (TC[12,2]), laisser les autres actives, réévaluer le seuil ; tout passage en mode survie : CTG-12 |
| **État final / fiche suivante** | Toutes les règles de niveaux 2–3 actives ; version de la configuration FDIR consignée pour la CRR — fiche suivante COM-09 |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Relire la table des seuils en vigueur | TC[20,1] rapporter des valeurs de paramètres | TM[20,2] conforme à la configuration de lancement. Sinon : arrêter ; DH réconcilie avant tout chargement |
| 2 | Charger les seuils de vol approuvés | TC[20,3] modifier des valeurs de paramètres | TM[1,7] ; relecture (TC[20,1]) identique à la table approuvée |
| 3 | Activer les définitions de surveillance | TC[12,1] activer les définitions | État signalé actif pour chaque définition |
| 4 | Activer les définitions événement-action qui relient les événements de surveillance aux réponses | TC[19,4] activer les définitions | État signalé actif |
| 5 | Activer la génération des rapports d'événements | TC[5,5] activer la génération | Événement de test (s'il existe) rapporté en TM[5,1] |
| 6 | Activer la fonction de surveillance | TC[12,15] activer la fonction | État de la fonction de surveillance = active |
| 7 | Au passage suivant, lire le journal FDIR de l'orbite écoulée, éclipse comprise | TC[15,9] restituer la mémoire des événements | Aucun rapport d'événement inattendu ; aucune règle déclenchée par une entrée ou une sortie d'éclipse normale. Sinon : action d'abandon ci-dessus |
| 8 | Consigner la version de la configuration FDIR | — | Consigné ; GO pour COM-09 |

---

## 19.5 Opérations nominales

### 19.5.1 Objectifs et cycle de routine

Les opérations nominales accomplissent la mission. Pour EOSat-3U, elles suivent un cycle quotidien : PAY et FDyn planifient les fenêtres de prise de vue et les passages du lendemain ; le plan est vérifié au regard des contraintes d'énergie, de données et thermiques (pas plus de prises de vue que ne peut en écouler la capacité de liaison descendante de 765 Mo/j, pour 720 Mo/j produits — chapitre 11, §11.9) ; les commandes datées sont chargées lors d'un passage (TC[11,4]) ; le satellite acquiert ses images de façon autonome à partir de son programme (fiche NOM-02, tableau 18.2 du chapitre 18) ; et les données stockées sont transmises lors des passages suivants (NOM-03). Chaque passage commence par NOM-01 et vérifie la santé du satellite avant toute autre chose.

L'objectif de cette phase n'est pas seulement d'exploiter mais de rendre l'exploitation peu coûteuse. Les effectifs passent de deux équipes à une seule, ou à des passages automatisés avec un opérateur d'astreinte (chapitre 17, §17.4.1), ce qui n'est sûr que si les fiches sont assez bonnes pour être exécutées par le programme de bord et vérifiées après coup. La phase est jugée sur des indicateurs revus chaque mois par rapport au plan : données transmises, observations réalisées, anomalies ouvertes, marges d'énergie et de données, et orbite (alertes de conjonction et décroissance prévue pour le retrait, chapitre 3, §3.6). Un retour de données de 60 % du plan au cours des premiers mois est courant, et c'est un constat de conception, pas seulement d'exploitation.

**Tableau 19.11** — Jeu de fiches nominales d'EOSat-3U.

| Fiche | Titre | Responsable | Objectif | Fréquence |
|------|-------|------|-----------|-----------|
| NOM-01 | Début de passage | TT&C | Acquérir la liaison UHF, lire la santé, décider du plan du passage | Chaque passage |
| NOM-02 | Session de prise de vue | PAY | Acquérir une bande de cible (tableau 18.2 du chapitre 18) | Par cible programmée |
| NOM-03 | Liaison descendante des données | TT&C | Transmettre les données stockées en bande S | Passages au-dessus de 10° |
| NOM-04 | Bilan de santé de routine et revue des tendances | EPS | Comparer une journée de servitude aux prévisions ; mettre à jour les tendances | Quotidienne |
| NOM-05 | Chargement du programme | DH | Charger et vérifier les commandes datées du lendemain | Quotidienne |
| NOM-06 | Gestion du moment cinétique | AOCS | Désaturer les roues avec les magnétocoupleurs en mode nominal | Selon les besoins |
| NOM-07 | Corrélation du temps | DH | Corriger la dérive du temps de bord | Hebdomadaire |
| NOM-08 | Configuration de la servitude | DH | Modifier les cadences ou le contenu de la servitude | Selon les besoins |
| NOM-09 | Gestion de la mémoire de masse | PAY | Effacer les données transmises ; gérer l'allocation des mémoires | Quotidienne |
| NOM-10 | Planification des saisons d'éclipse | EPS | Adapter les prises de vue et les consignes des réchauffeurs aux saisons de longues éclipses ou de β élevé | Saisonnière |
| NOM-11 | Chargement de logiciel ou de table de paramètres | DH | Charger et vérifier un correctif ou une nouvelle table (TC[6,2], TC[20,3]) | Selon les besoins |
| NOM-12 | Passation de consignes | FD | Transmettre l'état de la mission d'une équipe à l'autre | À chaque relève |

### 19.5.2 Le jeu de fiches nominales

Le tableau 19.12 est la fiche la plus souvent exécutée de la vie de la mission. Ses valeurs proviennent du tableau de bouclage du chapitre 12, §12.5.3 : en mode liaison descendante, le satellite consomme ≈ 11,2 W pour une allocation de 10,0 W (le point ouvert que le chapitre 12 laisse à la prochaine itération de conception), et un passage de six minutes à 4 Mbit/s transporte environ $4 \times 10^6 \times 360 \times 0.9 / 8 \approx 162$ Mo (chapitre 17, §17.2.2).

**Tableau 19.12** — Fiche NOM-03, « Liaison descendante des données », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | NOM-03 — Liaison descendante des données |
| **Phase / catégorie** | Opérations nominales — nominale |
| **Postes** | Responsable : TT&C. Appui : PAY (plan de transmission), EPS (énergie), LOG. GO : FD (délégué à TT&C pour les passages de routine) |
| **Objectif** | Transmettre en bande S les données scientifiques et d'événements prévues, par ordre de priorité, et confirmer ce qui est arrivé au sol |
| **Préconditions (GO)** | NOM-01 terminée pendant ce passage ; élévation maximale prévue > 10° (marge de liaison ≥ 3 dB, chapitre 11, §11.8.1) ; mode = nominal ; état de charge > 50 % ; aucune fenêtre de prise de vue pendant le passage ; station bande S configurée pour 4 Mbit/s ; plan de transmission (plages de temps par ordre de priorité) préparé par PAY |
| **Télémesure requise** | État et température de l'émetteur en bande S ; tension du bus, état de charge et charge ; à la station, verrouillage trame, Eb/N0 et taux d'erreur trame ; remplissage de la mémoire scientifique |
| **Abandon / NO-GO** | Pas de verrouillage trame 60 s après la mise en marche de l'émetteur, ou marge < 3 dB : émetteur OFF, poursuite en UHF, fiche CTG-07 ; état de charge < 40 % : émetteur OFF ; température de l'émetteur au-dessus de sa limite : émetteur OFF |
| **État final / fiche suivante** | Données prévues au sol et comptabilisées ; émetteur OFF ; mode = nominal — fiche suivante NOM-09 (effacer ce qui a été confirmé) |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Passer le satellite en mode liaison descendante et allumer l'émetteur en bande S | TC[8,1] mode DOWNLINK (émetteur ON) | TM[1,7] ; émetteur = ON ; charge du bus ≈ 11 W ; verrouillage trame à la station sous 30 s. Sinon : abandon (voir ci-dessus) |
| 2 | Vérifier la qualité de la liaison | — | Marge Eb/N0 ≥ 3 dB ; taux d'erreur trame conforme au bilan |
| 3 | Lancer la restitution de la première plage de temps du plan | TC[15,9] restitution par plage de temps | Trames reçues à ≈ 4 Mbit/s ; compteurs de séquence des paquets continus |
| 4 | Poursuivre le plan, plage par plage | TC[15,9] pour chaque plage suivante | Chaque plage complète avant de lancer la suivante |
| 5 | Surveiller l'énergie et la température pendant tout le passage | — | État de charge et température de l'émetteur dans leurs limites |
| 6 | Arrêter à LOS − 30 s | TC[8,1] mode NOMINAL (émetteur OFF) | Émetteur = OFF ; charge du bus revenue à ≈ 5 W |
| 7 | Au sol, vérifier la complétude de chaque plage | — | Chaque plage prévue complète, ou lacunes listées pour le passage suivant |
| 8 | Communiquer les plages confirmées à PAY | — | Consigné ; plages confirmées transmises à NOM-09 pour effacement (TC[15,11]) lors d'un passage ultérieur |

Les données ne sont effacées à bord qu'après confirmation par le sol, et lors d'un passage ultérieur : la fiche qui transmet n'efface jamais.

---

## 19.6 Traiter les anomalies

Une anomalie est tout écart par rapport au comportement attendu, du satellite ou du sol. La plupart sont mineures ; quelques-unes menacent la mission ; toutes se traitent avec la même méthode, qui ne varie d'un cas à l'autre que par la rapidité et par la personne qui doit autoriser chaque étape (chapitre 18, §18.5.1).

### 19.6.1 La méthode de traitement des anomalies

La méthode comporte cinq étapes (tableau 19.13). L'ordre compte plus que tout le reste : le satellite est mis en sécurité *avant* que la cause soit connue, et il n'est rétabli qu'*après* que la cause est connue.

**Tableau 19.13** — La méthode de traitement des anomalies.

| Étape | Question | Actions | Qui | Produit |
|------|----------|---------|-----|--------|
| **1. Détecter** | Quelque chose ne va-t-il pas, et à quel point ? | Alarme de télémesure, rapport d'événement ou observation d'un opérateur ; vérifier qu'elle est réelle (pas une erreur de base de données ou d'affichage) ; la rapprocher d'une fiche connue ; attribuer une gravité (chapitre 18, §18.5.1) | N'importe quel poste ; le FD déclare la gravité | Anomalie ouverte dans le journal |
| **2. Mettre en sécurité** | Le satellite survivra-t-il jusqu'au prochain passage ? | Exécuter la fiche de contingence ou d'urgence si l'une correspond ; confirmer ce que la FDIR a déjà fait (délestage, mode survie) ; sinon placer le satellite dans l'état le plus prudent, à bilan d'énergie positif et thermiquement sûr | Responsable de la fiche ; GO du FD | Satellite dans un état stable ; du temps gagné |
| **3. Diagnostiquer** | Que s'est-il passé, et pourquoi ? | Rassembler le journal FDIR, l'historique des événements et les tendances ; corréler avec la position sur l'orbite, l'éclipse, les commandes récentes ; éliminer l'hypothèse du sol (§19.6.3) ; formuler et tester les hypothèses une à une ; pour une anomalie inconnue, planifier le rétablissement, si nécessaire au sein d'un comité de revue d'anomalie | Postes des sous-systèmes ; FD | Cause première, ou liste hiérarchisée de candidats avec les preuves |
| **4. Rétablir** | Comment revenir, sans aggraver la situation ? | Éliminer ou inhiber la cause ; rétablir charges et modes pas à pas, chacun vérifié en télémesure avant le suivant ; surveiller une éventuelle récidive | Responsable de la fiche ; GO du FD pour chaque étape | Satellite dans l'état antérieur à l'anomalie, ou dans un état dégradé accepté |
| **5. Clore** | Que faut-il changer pour que cela ne se reproduise pas, ou soit mieux traité ? | Compléter le rapport d'anomalie (chapitre 18, §18.5.3) ; transformer chaque enseignement en une modification suivie (§19.6.4) | LOG ; FD ; propriétaires des modifications | Anomalie close ; modifications suivies |

Six principes accompagnent la méthode, chacun appris à ses dépens par une mission :

- **Survivre d'abord.** À l'étape 2, la seule question est de savoir si le satellite sera encore là au prochain passage. Le diagnostic peut attendre un jour ; une batterie vide, non.
- **Éliminer d'abord l'hypothèse du sol.** Un satellite silencieux ou brouillé souffre plus souvent d'une panne sol que d'une panne de bord (§19.6.3).
- **Ne jamais commander à l'aveugle, ni commander ce qui ne peut pas être vérifié.** Chaque télécommande est suivie d'une vérification en télémesure avant la suivante.
- **Le rétablissement exige un diagnostic.** Quitter le mode survie sans savoir pourquoi le satellite y est entré est la manière la plus courante d'y entrer deux fois (chapitre 18, §18.4.3).
- **Une modification à la fois.** Deux modifications simultanées rendent le résultat impossible à interpréter.
- **Respecter les verrouillages.** Une précondition de bord qui rejette une commande a généralement raison ; on ne passe outre que sur autorisation du directeur de vol, motif consigné.

### 19.6.2 Contingence ou urgence ?

Le chapitre 18, §18.4.1, distingue les procédures de contingence, pour des types d'anomalies connus laissant le temps de décider, des procédures d'urgence, pour des événements qui menacent le satellite et exigent une action en temps réel. En pratique, le critère est celui de l'étape 2 : *si rien n'est fait pendant ce passage, le satellite sera-t-il encore en sécurité au suivant ?* Si oui, c'est une contingence, traitée au rythme du niveau de gravité, généralement par une fiche que la FDIR de bord a déjà en partie exécutée. Si non, c'est une urgence : le directeur de vol prend directement la main, l'équipe déroule la fiche d'urgence pendant le passage en cours, et l'escalade passe au rouge (chapitre 18, §18.5.1). Une sous-tension que la FDIR a détectée et traitée par délestage est une contingence (CTG-01) ; une batterie qui continue de se décharger au soleil alors que tout a été délesté est une urgence (EMG-02).

### 19.6.3 Sol ou satellite ?

Une large part des anomalies apparentes du satellite sont des pannes sol : un jeu d'éléments périmé, un signe Doppler erroné, une antenne mal pointée, un amplificateur faible bruit défaillant, une erreur de base de données. Le tableau 19.14 donne les observations discriminantes. On élimine d'abord l'hypothèse du sol parce qu'elle est moins coûteuse à vérifier, parce qu'elle se vérifie sans commander le satellite, et parce qu'une panne sol prise pour une panne de bord conduit à des commandes dont le satellite n'avait pas besoin.

**Tableau 19.14** — Distinguer une panne sol d'une panne du satellite.

| Observation | Oriente vers le sol | Oriente vers le satellite |
|-------------|----------------------|--------------------------|
| Aucune porteuse | Pointage, fréquence, âge des éléments orbitaux, défaillance de la chaîne de réception ; un autre satellite n'est pas reçu non plus par la même chaîne | Balise non entendue non plus par d'autres stations ni par le réseau de volontaires |
| Porteuse mais aucune trame décodée | Mauvais réglage du démodulateur, Doppler non suivi, polarisation, perte dans un câble ou le LNA | Trames en échec dans toutes les stations ; puissance réduite partout |
| Signal inférieur de plusieurs dB à la prévision | Même perte sur un autre satellite par la même chaîne ; météo | Même perte dans des stations indépendantes ; changement d'attitude ou défaut d'antenne à bord |
| Valeur de télémesure hors limites | Courbe d'étalonnage ou limite erronée dans la base de données ; erreur d'affichage | Valeur confirmée dans la télémesure brute et cohérente avec les paramètres associés |
| Commande non exécutée | Non émise, mauvais codage, mauvaise fréquence montante (ni TM[1,1] ni TM[1,2]) | Rejetée avec un code d'échec (TM[1,2] ou TM[1,8]) |

### 19.6.4 Clore une anomalie

Une anomalie est close lorsque son rapport est complet et que chaque enseignement est devenu une modification suivie, avec un propriétaire et une échéance (tableau 19.15). Le même tableau s'applique aux constats des essais d'aptitude avant le lancement du §19.1.2.

**Tableau 19.15** — De l'enseignement d'une anomalie à la modification suivie.

| Enseignement | Devient | Destinataire |
|--------|---------|---------|
| Une fiche était erronée, manquante ou peu claire | Révision de la fiche | Opérations (§19.2 ; chapitre 18, §18.4) |
| Lacune FDIR ou seuil erroné | Modification d'une règle ou d'un seuil FDIR | Logiciel de vol et AMDEC (chapitre 15 ; chapitre 18, §18.3) |
| Ambiguïté de rôle ou d'autorité | Révision du plan d'effectifs | ConOps (chapitre 18, §18.1) |
| Faiblesse de conception | Modification d'exigence, dérogation, ou modification de conception pour le satellite suivant | Exigences et registre des risques (chapitres 5 et 15) ; la revue suivante (chapitre 16) |

---

## 19.7 Fiches de contingence et d'urgence

### 19.7.1 Le catalogue

Le tableau 19.16 est le catalogue des fiches de contingence et d'urgence d'EOSat-3U. Chaque fiche indique son déclencheur — ce que voit l'opérateur — et sa première action, qui est l'étape de mise en sécurité du §19.6.1. Six fiches sont données en entier aux §19.7.2 à §19.7.5, et huit autres sont esquissées au tableau 19.23.

**Tableau 19.16** — Fiches de contingence (CTG) et d'urgence (EMG) d'EOSat-3U.

| Fiche | Titre | Responsable | Déclencheur | Première action |
|------|-------|------|---------|--------------|
| CTG-01 | Délestage sur sous-tension de la batterie | EPS | Tension du bus < 6,5 V ou état de charge < 30 %, ou événement FDIR de sous-tension | Délester par ordre de priorité (tableau 19.17) |
| CTG-02 | Tendance énergétique négative | EPS | État de charge en fin d'éclipse en baisse d'une orbite à l'autre | Réduire les durées de prise de vue et de transmission ; trouver la cause |
| CTG-03 | Dégradation du générateur solaire ou perte d'une chaîne | EPS | Courant du générateur inférieur de plus de 30 % à la prévision pour l'attitude | Vérifier l'attitude ; refaire le bilan de puissance |
| CTG-04 | Disjonction sur surintensité | EPS | Ligne commutée déclenchée par l'EPS | Laisser la ligne coupée ; lire le journal des disjonctions |
| CTG-05 | Pas de télémesure en début de passage | TT&C | Pas de balise 2 min après l'AOS d'un passage > 10° | Éliminer l'hypothèse du sol (tableau 19.19) |
| CTG-06 | Pertes de liaison répétées | TT&C | Liaison perdue à des passages consécutifs, ou indicateur de défaut de l'émetteur | Revenir à l'UHF ; inhiber la bande S |
| CTG-07 | Liaison dégradée : sol ou satellite ? | TT&C | Porteuse présente, trames en échec, ou signal inférieur à la prévision | Vérifications au sol (tableau 19.14) |
| CTG-08 | Défaillance d'un équipement de la station sol | TT&C | Indicateurs de défaut de la station ; un autre satellite n'est pas reçu | Reporter les passages sur une autre station ou un autre réseau |
| CTG-09 | Perte du pointage fin | AOCS | Senseur stellaire « pas de solution » ou erreur de pointage > 0,1° | Interrompre la prise de vue ; pointage grossier |
| CTG-10 | Anomalie d'une roue de réaction | AOCS | Vitesse de roue > 6 000 tr/min, frottement en hausse ou absence de réponse | Interrompre la prise de vue ; éteindre la roue (tableau 19.20) |
| CTG-11 | Chute de mode SCAO | AOCS | Mode SCAO différent du mode commandé | Rester dans le mode de repli ; lire le journal SCAO |
| CTG-12 | Passage inattendu en mode survie et reprise | FD | Mode = SAFE sans commande sol | Confirmer que le mode survie est stable (tableau 19.21) |
| CTG-13 | Réinitialisation du calculateur ou série de redémarrages | DH | Compteur de redémarrages incrémenté | Lire la cause de la réinitialisation ; vérifier la coïncidence avec l'AAS |
| CTG-14 | Erreurs mémoire | DH | Plus de 10 erreurs EDAC non corrigibles par heure | Nettoyage (*scrubbing*) ; isoler le segment |
| CTG-15 | Arriéré en mémoire de masse | PAY | Arriéré scientifique > 2 jours de capacité de transmission | Réduire les prises de vue ; hiérarchiser la transmission |
| CTG-16 | Image ou fichier corrompu | PAY | Échec de la somme de contrôle au sol | Retransmettre la plage ; vérifier la mémoire |
| CTG-17 | Défaillance d'un bus de données | DH | Équipements d'un même bus muets | Réinitialiser le bus ; isoler l'équipement |
| CTG-18 | Dépassement thermique | EPS | Température hors de sa limite de fonctionnement | Supprimer la source de chaleur ou en apporter |
| CTG-19 | Anomalie de la charge utile | PAY | État ou servitude de la charge utile hors limites | Charge utile en attente, puis OFF |
| CTG-20 | Télécommande rejetée | DH | TM[1,2] ou TM[1,8], ou compteur incrémenté sans changement d'état | Arrêter ; lire le code d'échec (tableau 19.22) |
| CTG-21 | Erreur du temps de bord | DH | Résidu de corrélation du temps au-delà de la tolérance | Recorréler ; vérifier le programme |
| CTG-22 | Passation de consignes avec une anomalie ouverte | FD | Fin de quart pendant une anomalie ouverte | Passation structurée (tableau 19.23) |
| EMG-01 | Mode survie d'urgence | FD | Deux limites critiques ou plus dépassées simultanément | Commander le mode survie ; configuration de survie |
| EMG-02 | Panne d'énergie totale | EPS | Balise perdue après une sous-tension, ou redémarrage après coupure de l'EPS | Écouter ; rétablir en mode survie (tableau 19.18) |
| EMG-03 | Perte de communication | TT&C | Aucun contact depuis plus de 24 h après CTG-05 | Campagne sur toutes les stations ; attendre la minuterie d'absence de liaison montante |
| EMG-04 | Perte d'attitude | AOCS | Vitesse angulaire au-dessus du seuil d'amortissement | Amortissement par magnétocoupleurs |
| EMG-05 | Emballement thermique de la batterie | EPS | Température de la batterie en hausse rapide, ou > 45 °C et en hausse | Arrêter la charge ; délester toutes les charges |

### 19.7.2 Énergie : délestage et panne d'énergie totale

Les anomalies d'énergie sont la cause la plus fréquente de perte d'un petit satellite, et la plus critique en temps, car la batterie d'EOSat-3U le fait traverser une éclipse de 36 minutes avec peu de réserve si les charges ne sont pas délestées. CTG-01 (tableau 19.17) déleste les charges dans un ordre de priorité fixe, de la plus grosse et la moins essentielle à la plus petite et la plus essentielle ; l'ordre et les puissances proviennent du tableau des modes du chapitre 12, §12.5.3.

**Tableau 19.17** — Fiche CTG-01, « Délestage sur sous-tension de la batterie », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | CTG-01 — Délestage sur sous-tension de la batterie |
| **Phase / catégorie** | Toute phase — contingence (gravité orange ; rouge sous 6,0 V) |
| **Postes** | Responsable : EPS. Appui : AOCS, PAY, DH, LOG. GO : FD |
| **Objectif** | Rétablir un bilan d'énergie positif en délestant les charges par ordre de priorité, et maintenir le satellite à bilan positif jusqu'à ce que la cause soit connue |
| **Préconditions (déclencheur)** | Tension du bus < 6,5 V, ou état de charge < 30 %, ou rapport d'événement FDIR de sous-tension (le déclenchement de bord à 6,0 V déleste les charges et fait passer en mode survie de façon autonome) |
| **Télémesure requise** | Tension du bus ; état de charge ; courant du générateur par rapport à la prévision pour l'attitude ; courant des charges ; température de la batterie ; mode ; journal FDIR |
| **Abandon / NO-GO** | Tension du bus < 6,0 V avec des charges déjà délestées, ou état de charge toujours en baisse au soleil : passer à EMG-02. Température de la batterie < 0 °C : ne pas charger ; CTG-18 |
| **État final / fiche suivante** | Satellite en mode survie (ou en mode nominal avec charge utile et émetteur éteints), bilan positif sur trois orbites, cause identifiée — fiche suivante CTG-12 pour rétablir les opérations |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Confirmer la situation et lire ce que la FDIR a déjà fait | TC[3,27] rapport EPS ponctuel ; TC[15,9] restituer la mémoire des événements | Valeurs confirmées dans la télémesure brute ; actions FDIR listées. Si l'alarme est fausse (limite de la base de données) : clore comme anomalie sol |
| 2 | Priorité 1 : charge utile OFF | TC[8,1] charge utile OFF | Charge utile = OFF ; la charge baisse de jusqu'à 7,0 W |
| 3 | Priorité 2 : émetteur en bande S OFF | TC[8,1] émetteur OFF | Émetteur = OFF ; la charge baisse d'environ 5 W |
| 4 | Priorité 3 : calculateur en traitement basse consommation | TC[8,1] OBC basse consommation | Consommation de l'OBC de 2,3 W à ≈ 1,0 W |
| 5 | Priorité 4 : commander le mode survie (senseur stellaire et roues éteints, pointage solaire magnétique) | TC[8,1] mode SAFE | Mode = SAFE ; charge totale ≈ 3,9 W (allocation 4,0 W) |
| 6 | Réchauffeurs aux consignes de survie | TC[20,3] consignes des réchauffeurs | Consignes relues ; batterie au-dessus de 0 °C |
| 7 | Surveiller les orbites suivantes | — | État de charge en hausse pendant chaque phase éclairée ; état de charge en fin d'éclipse plus élevé à chaque orbite |
| 8 | Diagnostiquer (§19.6.1) : tendance du courant du générateur par rapport à l'historique d'attitude ; charge inattendue ; température de la batterie ; saison d'éclipses (chapitre 7, §7.1.2) | TC[3,27] selon les besoins | Cause identifiée, ou candidats hiérarchisés avec les preuves |
| 9 | Passer la main à la fiche de rétablissement | — | GO pour CTG-12 lorsque l'état de charge est > 60 % et la cause connue |

**Tableau 19.18** — Fiche EMG-02, « Panne d'énergie totale », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | EMG-02 — Panne d'énergie totale |
| **Phase / catégorie** | Toute phase — urgence (gravité rouge) |
| **Postes** | Responsable : EPS. Appui : DH, AOCS, TT&C, LOG. Le FD a directement la main |
| **Objectif** | Rétablir un satellite dont la batterie s'est vidée et dont l'EPS a déconnecté les charges, sans la vider à nouveau |
| **Préconditions (déclencheur)** | Balise perdue après une tendance de sous-tension, ou balise qui reprend en montrant un redémarrage (compteur de redémarrages incrémenté, temps de bord invalide, état de charge < 10 %) |
| **Télémesure requise** | Tension du bus ; état de charge ; température de la batterie ; courant du générateur ; mode ; compteur de redémarrages ; validité du temps |
| **Abandon / NO-GO** | N'allumer aucune charge tant que l'état de charge en fin d'éclipse n'a pas augmenté sur trois orbites successives ; ne pas charger avec une batterie sous 0 °C |
| **État final / fiche suivante** | Mode survie, bilan positif, batterie au-dessus de 0 °C, temps de bord rétabli, cause connue — fiche suivante CTG-12 |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Écouter à chaque passage, y compris ceux qui se terminent en éclipse | — | La balise reprend dès que l'EPS redémarre sur l'énergie du générateur au soleil. Si silence pendant 24 h : EMG-03 en parallèle |
| 2 | À la première balise, la lire ; ne commander rien qui ajoute de la charge | TC[3,27] rapport ponctuel | Mode = SAFE (l'état après toute réinitialisation) ; charge à la valeur du mode survie |
| 3 | Vérifier la température de la batterie avant d'autoriser la charge | — | Batterie ≥ 0 °C ; réchauffeur de batterie sur thermostat. Sinon : attendre le réchauffeur ; CTG-18 |
| 4 | Surveiller les premières éclipses | — | Balise présente après chaque éclipse ; état de charge en fin d'éclipse > 20 % |
| 5 | Rester en mode survie pendant au moins trois orbites | — | État de charge en hausse d'une orbite à l'autre |
| 6 | Rétablir le temps de bord | Fiche LEOP-05 (corrélation du temps) | Temps valide ; programme toujours désactivé |
| 7 | Diagnostiquer avant de rétablir toute charge (CTG-01, étape 8) | TC[15,9] restituer la mémoire des événements (si elle a survécu) | Cause identifiée |
| 8 | Passer la main à la fiche de rétablissement | — | GO pour CTG-12 |

### 19.7.3 Communication : pas de télémesure et perte de liaison

Un passage silencieux est l'alarme la plus courante dans l'exploitation des CubeSats et, le plus souvent, un problème sol. CTG-05 (tableau 19.19) consacre donc ses premières étapes au sol, et sa seule télécommande est une commande qui ne peut pas modifier l'état du satellite. Si le satellite reste silencieux, la fiche passe à EMG-03 (tableau 19.23), qui s'appuie sur la minuterie de bord de 48 heures d'absence de liaison montante du chapitre 18, §18.3.4, pour réinitialiser la radio et revenir à la balise.

**Tableau 19.19** — Fiche CTG-05, « Pas de télémesure en début de passage », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | CTG-05 — Pas de télémesure en début de passage |
| **Phase / catégorie** | Toute phase — contingence (gravité jaune ; orange après trois passages silencieux) |
| **Postes** | Responsable : TT&C. Appui : FDyn, LOG. GO : FD |
| **Objectif** | Déterminer si un passage silencieux est un problème sol ou un problème du satellite, et rétablir le contact si possible |
| **Préconditions (déclencheur)** | Pas de balise UHF 2 min après l'AOS prévue d'un passage d'élévation maximale > 10° |
| **Télémesure requise** | À la station : pointage de l'antenne, verrouillage du récepteur, spectre à la fréquence de la balise ; époque des éléments orbitaux |
| **Abandon / NO-GO** | N'envoyer aucune commande autre que TC[17,1] ; ne jamais commander un changement d'état à l'aveugle |
| **État final / fiche suivante** | Contact rétabli (fiche suivante NOM-01), ou anomalie escaladée (CTG-07 si une porteuse est vue ; EMG-03 après 24 h sans contact) |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Vérifier la station : pointage, poursuite, fréquence et Doppler, chaîne de réception | — | Station nominale. Sinon : corriger ; CTG-08 |
| 2 | Vérifier les éléments orbitaux : époque de moins de deux jours ; bon objet (LEOP-06) | — | Prévision confirmée par FDyn ; si les éléments sont périmés, les mettre à jour et refaire la prévision |
| 3 | Vérifier la chaîne de réception sur un autre satellite en visibilité, s'il y en a | — | Autre satellite reçu ; chaîne validée |
| 4 | Envoyer un test de connexion (le récepteur UHF est toujours en marche) | TC[17,1] *are-you-alive* | TM[17,2] ou toute trame de balise. Si reçu : satellite vivant, passer à NOM-01 et chercher pourquoi la balise était éteinte |
| 5 | Si une porteuse est vue mais que rien n'est décodé | — | Passer à CTG-07 |
| 6 | Demander aux autres stations et au réseau de volontaires leurs réceptions de balise depuis le dernier contact | — | Rapports recueillis ; heure de la dernière balise établie |
| 7 | Consigner le passage et planifier le suivant | — | Après trois passages silencieux : gravité orange ; après 24 h : EMG-03 |

### 19.7.4 Attitude : anomalie de roue et perte du pointage fin

EOSat-3U emporte quatre roues de réaction afin de pouvoir en perdre une et conserver le pointage fin avec les trois autres (chapitre 10, §10.3.2) ; CTG-10 (tableau 19.20) est la fiche qui utilise cette redondance. Une deuxième défaillance de roue ne laisse plus de pointage fin, et la mission se poursuit alors en mode dégradé, si elle se poursuit — la réponse de Kepler du chapitre 18, §18.5.4, en est le modèle. La fiche associée CTG-09 (perte de la solution du senseur stellaire) suit le même schéma : interrompre la prise de vue, se replier sur le pointage grossier par les senseurs solaires, désaturer, puis tenter la réacquisition.

**Tableau 19.20** — Fiche CTG-10, « Anomalie d'une roue de réaction », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | CTG-10 — Anomalie d'une roue de réaction |
| **Phase / catégorie** | Recette en orbite ou opérations nominales — contingence (gravité jaune ; orange si le pointage est perdu) |
| **Postes** | Responsable : AOCS. Appui : PAY, EPS, LOG. GO : FD |
| **Objectif** | Retirer une roue défaillante de la boucle de contrôle et poursuivre le pointage fin avec les trois autres |
| **Préconditions (déclencheur)** | Vitesse de roue > 6 000 tr/min (chapitre 18, §18.3.4) ; ou courant de roue incohérent avec le couple commandé (frottement en hausse) ; ou roue qui ne répond pas ; avec ou sans erreur de pointage croissante |
| **Télémesure requise** | Vitesse, courant et température de chaque roue ; erreur de pointage ; mode SCAO ; moment cinétique total |
| **Abandon / NO-GO** | Pointage impossible à tenir sur trois roues, ou deuxième roue présentant la même signature : commander le mode survie (CTG-12) et réunir une revue d'ingénierie |
| **État final / fiche suivante** | Pointage fin sur trois roues vérifié pendant une orbite ; registre des risques mis à jour pour la perte de la redondance des roues — fiche suivante NOM-02 à la reprise des prises de vue |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Identifier la roue et la signature ; comparer avec la tendance des 24 dernières heures | TC[3,27] rapport SCAO ponctuel | Une roue identifiée. Si toutes les roues sont hautes : accumulation de moment cinétique, pas une panne de roue — NOM-06 |
| 2 | Si une prise de vue est en cours, l'arrêter | TC[8,1] mode charge utile STANDBY | Charge utile = STANDBY |
| 3 | Éteindre la roue défaillante | TC[8,1] roue *n* OFF | Courant de la roue = 0 ; vitesse en décroissance |
| 4 | Sélectionner la configuration de contrôle à trois roues | TC[20,3] configuration des roues SCAO | Configuration relue ; mode SCAO = FINE |
| 5 | Désaturer les roues restantes avec les magnétocoupleurs | Fiche NOM-06 | Moment cinétique total sous la limite de désaturation |
| 6 | Vérifier le pointage fin pendant une orbite | — | Erreur de pointage < 0,1° en permanence, éclipse comprise |
| 7 | Planifier un diagnostic ultérieur de la roue défaillante (essai de rotation à basse vitesse) | — | Décision d'ingénierie consignée |

### 19.7.5 Mode survie, commande rejetée et autres fiches

CTG-12 (tableau 19.21) est la fiche que la mission utilisera le plus souvent après NOM-01 à NOM-03 : chaque passage autonome en mode survie se termine par elle, de même que CTG-01 et EMG-02. Ses préconditions sont le diagnostic.

**Tableau 19.21** — Fiche CTG-12, « Passage inattendu en mode survie et reprise », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | CTG-12 — Passage inattendu en mode survie et reprise |
| **Phase / catégorie** | Toute phase — contingence (gravité orange) |
| **Postes** | Responsable : DH (journal FDIR), puis le propriétaire de la cause. Appui : EPS, AOCS, LOG. GO : FD |
| **Objectif** | Déterminer pourquoi le satellite est passé en mode survie, éliminer ou inhiber la cause, et le ramener en mode nominal sur commande sol |
| **Préconditions (déclencheur)** | Mode = SAFE sans commande sol ; pour la partie sortie (étape 6), toutes les conditions suivantes : cause identifiée ; cause éliminée ou inhibée ; état de charge > 80 % ; un passage suivant disponible pour vérifier |
| **Télémesure requise** | Mode ; compteur de redémarrages ; journal FDIR et rapports d'événements ; tension du bus et état de charge ; vitesses angulaires ; températures ; compteurs EDAC |
| **Abandon / NO-GO** | Mode survie instable (état de charge en baisse au soleil, vitesses en hausse) : EMG-01 ou EMG-02. Nouveau passage en mode survie après la reprise : arrêter, revenir à l'étape 2 avec les nouvelles preuves |
| **État final / fiche suivante** | Mode = nominal ; programme réactivé ; rapport d'anomalie ouvert jusqu'à la clôture — fiche suivante NOM-01 au passage suivant |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Confirmer que le mode survie est stable | TC[3,27] rapport ponctuel | Bilan positif ; pointage solaire ; vitesses faibles ; températures dans leur plage. Sinon : abandon |
| 2 | Restituer le journal FDIR et l'historique des événements | TC[15,9] restituer la mémoire des événements (TC[6,5] vidage si la mémoire est illisible) | Événement(s) déclencheur(s) identifié(s) |
| 3 | Corréler le déclencheur avec la position sur l'orbite (anomalie de l'Atlantique Sud, chapitre 7, §7.6.2), les transitions d'éclipse, les commandes envoyées avant l'entrée, les compteurs de redémarrages et EDAC | — | Hypothèse cohérente avec toutes les preuves |
| 4 | Éliminer la cause, ou inhiber la règle s'il s'agit d'un faux déclenchement (autorité du FD) | TC[12,2] ou TC[19,5] en cas d'inhibition | État d'inhibition relu ; motif consigné |
| 5 | Vérifier les préconditions de sortie | — | Toutes satisfaites. Sinon : attendre (charge) ou revenir à l'étape 2 |
| 6 | Commander la sortie du mode survie | TC[8,1] mode NOMINAL | Mode = NOMINAL ; SCAO grossier → fin ; charge ≈ 5 W |
| 7 | Réactiver le programme et recharger le plan s'il a été effacé | TC[11,1] ; NOM-05 | Programme actif ; prochaines activités listées |
| 8 | Surveiller une éventuelle récidive au cours des orbites suivantes (plusieurs traversées de l'anomalie de l'Atlantique Sud le cas échéant) | — | Pas de récidive ; rapport d'anomalie mis à jour |

Une télécommande rejetée (tableau 19.22) est le satellite qui se protège ou le sol qui se trompe, et le rôle de la fiche est de déterminer lequel avant de renvoyer quoi que ce soit. Si le rapport d'échec ne dit pas *pourquoi* une commande a été rejetée, c'est en soi un constat pour le logiciel de vol.

**Tableau 19.22** — Fiche CTG-20, « Télécommande rejetée », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | CTG-20 — Télécommande rejetée |
| **Phase / catégorie** | Toute phase — contingence (gravité jaune) |
| **Postes** | Responsable : DH. Appui : le poste qui a envoyé la commande, LOG. GO : FD |
| **Objectif** | Déterminer pourquoi une télécommande n'a pas été exécutée et l'exécuter correctement, sans passer outre une protection qui a raison |
| **Préconditions (déclencheur)** | TM[1,2] (échec d'acceptation) ou TM[1,8] (échec d'exécution) ; ou compteur de commandes incrémenté sans le changement d'état attendu |
| **Télémesure requise** | Code d'échec du rapport TM[1,2] / TM[1,8] ; compteurs de commandes de bord ; mode ; paramètres de tout verrouillage (état de charge, indicateurs d'inhibition FDIR) |
| **Abandon / NO-GO** | Ne pas répéter la même commande plus d'une fois sans nouvelle raison ; ne pas passer outre un verrouillage sans l'autorité du FD |
| **État final / fiche suivante** | Commande exécutée et vérifiée, ou motif documenté et base de données ou fiche corrigée — retour à la fiche qui l'a envoyée |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Cesser d'envoyer ; lire le rapport d'échec et les compteurs | — | Code d'échec lu |
| 2 | Classer : (a) non reçue — aucun TM[1,x] et compteurs inchangés ; (b) rejetée à l'acceptation — mauvais codage, identifiant ou paramètre, ou commande non autorisée dans ce mode ; (c) échec à l'exécution — précondition ou verrouillage non satisfait | — | Classe attribuée. (a) : chaîne montante, CTG-05 |
| 3 | Prouver que la commande passe proprement | TC[17,1] *are-you-alive* | TM[1,1] et TM[17,2] |
| 4 | Corriger la cause : corriger la base de données ou le paramètre (b) ; satisfaire la précondition — attendre la charge, lever l'inhibition par sa propre commande, changer d'abord de mode (c) | Selon les besoins | Précondition vérifiée en télémesure |
| 5 | Renvoyer la commande corrigée | La télécommande d'origine | TM[1,7] et le changement d'état attendu |
| 6 | Si un forçage est réellement nécessaire, obtenir l'autorité du FD et consigner le motif avant l'envoi | — | Consigné |

Les autres thèmes d'anomalie sont esquissés au tableau 19.23 selon la même structure mise en sécurité / diagnostic / rétablissement ; rédigé en entier, chacun devient une fiche au format du tableau 19.4.

**Tableau 19.23** — Esquisses d'autres fiches de contingence et d'urgence.

| Fiche | Déclencheur | Mettre en sécurité | Diagnostiquer | Rétablir / état final |
|------|---------|-----------|----------|---------------------|
| CTG-07 Liaison dégradée : sol ou satellite ? | Porteuse et trames présentes mais trames en échec ; ou signal inférieur de plusieurs dB à la prévision | Poursuivre en UHF ; émetteur OFF si aucune donnée ne passe | Tableau 19.14 : comparer avec un autre satellite par la même chaîne et avec une autre station ; la perte est-elle couverte par la marge de liaison de 7,4 dB à 4 Mbit/s (chapitre 11, §11.8.1) ? | Sol réparé entre deux passages ; si la perte persiste d'une station à l'autre, examiner l'antenne et l'attitude du satellite |
| CTG-15 Arriéré en mémoire de masse | Arriéré scientifique > 2 jours de capacité de transmission | Réduire le plan de prise de vue à ce que les prochains passages peuvent écouler | Passages manqués, indisponibilité de station, ou prises de vue au-delà du plan ? Avec une marge de données de 6 %, une interruption de trois jours met environ 48 jours à se résorber (chapitre 12, §12.3.3) | Hiérarchiser la transmission ; acheter des passages sur un autre réseau ; replanifier les prises de vue jusqu'à résorption de l'arriéré ; reporter le cas d'interruption dans le bilan de données |
| CTG-18 Dépassement thermique | Une température hors de sa limite de fonctionnement (p. ex. charge utile chaude pendant une prise de vue, batterie proche de 45 °C) | Supprimer la source de chaleur (charge utile OFF) ou en apporter (réchauffeur ON) ; changer d'attitude si un radiateur fait face au Soleil | Cas chaud ou froid dépassé ? Saison de β élevé absente du modèle thermique (chapitre 9, §9.4) ? Taux d'utilisation au-delà de la valeur supposée ? | Réduire le taux d'utilisation ; déplacer les prises de vue vers des phases d'orbite plus froides ; mettre à jour le modèle thermique et les contraintes d'exploitation |
| CTG-22 Passation de consignes avec une anomalie ouverte | Fin de quart pendant une anomalie ouverte | Ne pas passer la main au milieu d'une séquence de commandes ; terminer l'étape | — | Passation structurée : mode, anomalies ouvertes et gravité, actions en cours et responsables, prochain passage et son plan, décisions en attente ; l'équipe entrante relit la passation ; le journal est le document de passation |
| EMG-01 Mode survie d'urgence | Deux limites critiques ou plus dépassées simultanément, ou mode survie lui-même instable | Commander le mode survie ; réchauffeurs en survie ; toutes les charges non essentielles OFF | Une fois la situation stabilisée seulement, comme pour CTG-12 | Rester au moins trois orbites ; rétablir une charge par orbite selon l'état de charge ; puis CTG-12 |
| EMG-03 Perte de communication | Aucun contact depuis plus de 24 h après CTG-05 | Rien ne peut être commandé ; la FDIR du satellite est la seule protection | Toutes les stations et le réseau de volontaires à l'écoute ; éléments orbitaux revérifiés ; chaîne sol validée sur d'autres satellites | La minuterie de 48 h d'absence de liaison montante réinitialise la radio et rétablit la balise (chapitre 18, §18.3.4) ; planifier la liaison montante pour le premier passage qui suit ; le FD décide quand escalader et quand déclarer le satellite perdu |
| EMG-04 Perte d'attitude | Vitesse angulaire au-dessus du seuil d'amortissement | Confirmer que la FDIR est passée en amortissement ; charge utile et émetteur OFF | Journal SCAO : panne de roue, panne de capteur, commande erronée, ou collision ? | Amortissement par magnétocoupleurs ; puis LEOP-04 jusqu'au pointage solaire ; puis CTG-11 ou CTG-10 pour la cause |
| EMG-05 Emballement thermique de la batterie | Température de la batterie en hausse rapide, ou > 45 °C et en hausse | Arrêter la charge ; délester toutes les charges que l'EPS permet ; réchauffeur de batterie OFF | La température est-elle réelle (recoupement avec les capteurs voisins) ? Courant de charge et tensions des éléments | Si la température baisse, traiter comme CTG-18 et recetter de nouveau la charge sur avis du fournisseur de l'EPS ; sinon, protéger le reste du satellite et l'orbite (EOL-02) |

---

## 19.8 Fin de vie et retrait de service

La mission se termine sur décision — à la fin de la durée de vie prévue, ou plus tôt si une défaillance rend le reste de la mission indigne de son coût — prise lors de la revue de fin de vie (ELR). La fin de vie a alors deux objectifs : rendre le satellite incapable d'exploser ou de brouiller, et laisser l'orbite décroître. L'ISO 24113 et les lignes directrices de l'IADC (chapitre 3, §3.6) exigent l'épuisement ou la mise en sécurité de toute source d'énergie stockée ; la licence radio (chapitre 2, §2.7) exige que le satellite cesse d'émettre à la fin de son autorisation.

EOSat-3U n'a pas de propulsion ; son retrait se fait donc par décroissance naturelle : à 500 km, sa durée de vie après mission est d'environ cinq ans (chapitre 3, exercice 6), proche de la limite de cinq ans de la FCC, ce qui fait de la décroissance prévue un point de conformité à réexaminer lors de l'ELR avec l'activité solaire du moment. Ses fiches de fin de vie se concentrent donc sur la passivation (tableau 19.24). Un satellite doté de propulsion ajoute une manœuvre de retrait — abaissement du périgée et épuisement des ergols — avant la passivation.

**Tableau 19.24** — Jeu de fiches de fin de vie d'EOSat-3U.

| Fiche | Titre | Responsable | Objectif | Suivante |
|------|-------|------|-----------|------|
| EOL-01 | Décision de fin de mission et campagne finale de données | FD | Présenter le dossier de l'ELR ; transmettre tous les produits stockés et l'intégralité du journal FDIR | EOL-02 |
| EOL-02 | Passivation et fin des émissions | EPS | Mettre en sécurité toute source d'énergie stockée et cesser toute émission | EOL-03 |
| EOL-03 | Notifications et clôture | FD | Informer l'autorité de licence, le registre national et le réseau de surveillance de l'espace ; archiver les données ; rapport final (revue de clôture de mission) | — |

**Tableau 19.25** — Fiche EOL-02, « Passivation et fin des émissions », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | EOL-02 — Passivation et fin des émissions |
| **Phase / catégorie** | Fin de vie — nominale |
| **Postes** | Responsable : EPS. Appui : AOCS, DH, TT&C, LOG. GO : FD (à chaque étape) |
| **Objectif** | Épuiser ou mettre en sécurité toute source d'énergie stockée et cesser définitivement toute émission |
| **Préconditions (GO)** | ELR franchie ; EOL-01 terminée (toutes les données au sol et confirmées) ; autorités informées de la date ; passages réservés pour les commandes et pour deux passages d'écoute après elles |
| **Télémesure requise** | Mode ; état d'alimentation des équipements ; vitesses des roues ; tension, état de charge et courant de charge de la batterie ; état des émetteurs |
| **Abandon / NO-GO** | Toute étape non vérifiée : la répéter avant la suivante ; la commande de coupure RF (étape 7) n'est envoyée que lorsque toutes les étapes précédentes sont vérifiées, car plus rien ne peut être contrôlé ensuite |
| **État final / fiche suivante** | Satellite passivé et silencieux ; toute énergie stockée résiduelle consignée — fiche suivante EOL-03 |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Éteindre la charge utile et désactiver le programme | TC[8,1] charge utile OFF ; TC[11,2] désactiver le programme | Charge utile = OFF ; programme désactivé |
| 2 | Désactiver les réponses FDIR susceptibles de rallumer des charges | TC[19,5] ; TC[12,16] | Événement-action et surveillance désactivés |
| 3 | Ralentir les roues jusqu'à l'arrêt et les éteindre (énergie cinétique stockée) | TC[8,1] roues OFF | Vitesses des roues → 0 |
| 4 | Inhiber définitivement l'émetteur en bande S | TC[8,1] émetteur OFF et inhibition | Émetteur = OFF, inhibition active |
| 5 | Désactiver la charge de la batterie et la décharger autant que l'EPS le permet | TC[8,1] désactivation de la charge | Courant de charge = 0 ; état de charge en baisse. Si l'EPS ne peut pas déconnecter la batterie, consigner le résidu pour EOL-03 |
| 6 | Lire et archiver la servitude finale | TC[3,27] | État final consigné |
| 7 | Désactiver l'émetteur UHF (dernière commande) | TC[8,1] émetteur UHF OFF et inhibition | Aucune balise lors des deux passages suivants |

Bien des systèmes d'alimentation COTS de CubeSats ne peuvent pas déconnecter définitivement la batterie ; dans ce cas, l'étape 5 laisse un risque résiduel lié à l'énergie stockée, qui doit être déclaré dans le plan de réduction des débris dès la conception, et non découvert en fin de vie (chapitre 3, exercice 7).

---

## 19.9 Retour sur UniSat-1 : un jeu de fiches pour une équipe de trois personnes

UniSat-1 (chapitre 18, §18.6) est exploité par trois étudiants, que le tableau 19.3 répartit en directeur de vol + responsable du journal ; opérateur satellite et station sol (EPS, DH, TT&C — le satellite n'a pas de SCAO actif) ; et opérateur charge utile + dynamique du vol. Il a trois modes, un mode survie à balise seule dont le bilan est positif dans n'importe quelle attitude, quatre règles FDIR et une seule station UHF (chapitre 17, §17.6) ; son jeu de fiches est donc réduit (tableau 19.26). Sa liaison utilise un tramage de type AX.25 plutôt que CCSDS et PUS (chapitre 17, §17.6) ; ses fiches désignent donc les commandes propres à la mission.

**Tableau 19.26** — Jeu de fiches d'UniSat-1.

| Fiche | Titre | Responsable | Objectif |
|------|-------|------|-----------|
| U-LEOP-01 | Première balise et première commande | Opérateur satellite | Décoder la balise après l'inhibition RF de 45 min ; *ping* ; lire la santé |
| U-LEOP-02 | Contrôle de santé et de l'antenne | Opérateur satellite | Confirmer le déploiement du monopôle et chaque paramètre dans ses limites |
| U-COM-01 | Recette du magnétomètre | Opérateur charge utile | Vérifier la plausibilité des valeurs de champ par rapport à l'IGRF le long de l'orbite (recette terminée le deuxième jour) |
| U-COM-02 | Contrôle de la stabilisation passive | Opérateur charge utile | Confirmer, d'après la signature du magnétomètre, que les vitesses angulaires diminuent au cours des premiers jours |
| U-NOM-01 | Passage | Opérateur satellite | Bilan de santé, transmission des données, chargement de la liste des passages (tableau 19.27) |
| U-NOM-02 | Changement de cadence d'échantillonnage | Opérateur charge utile | Diviser par deux l'échantillonnage à bord ou activer le moyennage (risque R-02, chapitre 15, §15.5) |
| U-CTG-01 | Sous-tension et mode survie | Opérateur satellite | Confirmer le déclenchement vers le mode survie ; rétablir après diagnostic |
| U-CTG-02 | Balise silencieuse | Opérateur satellite | Éliminer l'hypothèse du sol ; attendre la minuterie de 48 h d'absence de liaison montante |
| U-CTG-03 | Réinitialisation ou erreurs mémoire | Opérateur satellite | Lire la cause de la réinitialisation et les compteurs EDAC de l'OBC sur mesure (risque R-03) |
| U-CTG-04 | Commande rejetée | Opérateur satellite | Classer le rejet ; les verrouillages de l'OBC sur mesure sont sa partie logicielle la moins éprouvée |
| U-EOL-01 | Passivation et fin des émissions | Directeur de vol | Désactiver la charge autant que possible ; balise éteinte ; notifications |

**Tableau 19.27** — Fiche U-NOM-01, « Passage », pour UniSat-1.

| Champ | Contenu |
|-------|---------|
| **Fiche** | U-NOM-01 — Passage |
| **Phase / catégorie** | Opérations nominales — nominale |
| **Postes** | Responsable : opérateur satellite. Appui : opérateur charge utile (plan de données), directeur de vol (GO, journal) |
| **Objectif** | Vérifier la santé, transmettre les données stockées les plus anciennes et charger la liste des passages suivants, ce qui réinitialise aussi la minuterie de 48 h d'absence de liaison montante |
| **Préconditions (GO)** | Passage prévu à partir d'éléments orbitaux à jour ; élévation maximale > 10° (≈ 5 min de contact utile à 400 km, chapitre 11, §11.8.2) ; poursuite Yagi configurée pour 437 MHz avec Doppler |
| **Télémesure requise** | Tension et température de la batterie ; mode ; compteur de redémarrages ; remplissage de la mémoire flash (4 Mo ≈ 3,5 jours de données, chapitre 12, §12.6) |
| **Abandon / NO-GO** | Un paramètre hors limites : pas de transmission, passer à la fiche U-CTG correspondante ; pas de balise : U-CTG-02 |
| **État final / fiche suivante** | Jusqu'à ≈ 153 ko au sol ; liste des passages chargée ; mode = nominal — fiche suivante U-NOM-01 au passage suivant |

| Étape | Action | Commande | Vérification / sinon |
|------|--------|---------|---------------------------|
| 1 | À l'AOS, décoder la balise et lire la santé | — | Valeurs dans les limites ; mode = nominal |
| 2 | *Ping* | PING | Acquittement sous 5 s. Sinon : renvoyer une fois ; puis U-CTG-02 |
| 3 | Lancer la transmission des données les plus anciennes | DOWNLINK START | Trames reçues ; compteur de volume en hausse |
| 4 | Charger la liste des passages des 48 prochaines heures | PASSLIST UPLOAD | Acquitté ; minuterie d'absence de liaison montante réinitialisée en télémesure |
| 5 | Arrêter la transmission 30 s avant la LOS | DOWNLINK STOP | Mode = nominal |
| 6 | Après la LOS, consigner le volume reçu ; demander au réseau de volontaires les trames du passage | — | Arriéré mis à jour ; si l'arriéré augmente pendant trois jours, U-NOM-02 |

Le déficit de données du chapitre 11 (0,61 Mo/j transmis pour 1,13 Mo/j produits) fait du contrôle de l'arriéré de l'étape 6 la ligne la plus importante de la fiche, et d'U-NOM-02 la fiche dont l'équipe aura besoin en premier. Avec un opérateur qui tient trois postes, les fiches doivent être assez bonnes pour être suivies à la lettre, car il n'y a personne pour rattraper une improvisation.

---

## Synthèse

| Thème | Point clé |
|-------|-------------|
| Phases | Préparation avant le lancement → LEOP → recette en orbite → opérations nominales → fin de vie, les opérations de contingence et d'urgence se superposant à toutes ; chaque frontière est une revue (ORR, FRR, LRR, CRR, ELR, clôture) |
| Préparation | Chaque fiche est validée sur le satellite ou sur un modèle représentatif avant le vol ; une fiche jamais exécutée est un brouillon |
| Postes | FD, EPS, AOCS, DH, TT&C, PAY, FDyn, LOG ; combinés dans les petites équipes ; le FD n'envoie pas lui-même les commandes pendant une anomalie |
| Fiches | En-tête (objectif, préconditions, télémesure, abandon, état final) et étapes (action, télécommande en notation PUS-C, vérification, sinon) ; l'état final d'une fiche est la précondition de la suivante |
| Jeux de fiches | EOSat-3U : 7 fiches LEOP, 12 de recette en orbite, 12 nominales, 22 de contingence, 5 d'urgence, 3 de fin de vie |
| LEOP | Fixée par les inhibitions de déploiement de 30 min et d'émission RF de 45 min ; prévoir le premier passage silencieux ; observer les séquences de bord avant de commander |
| Recette en orbite | Énergie et thermique → données et télécommunications → SCAO → FDIR → charge utile |
| Anomalies | Détecter → mettre en sécurité → diagnostiquer → rétablir → clore ; survivre d'abord, éliminer l'hypothèse du sol, ne jamais commander à l'aveugle, le rétablissement exige un diagnostic |
| Fin de vie | Passiver toute source d'énergie stockée et cesser les émissions ; sans propulsion, le retrait se fait par décroissance naturelle (≈ 5 ans pour EOSat-3U à 500 km) |

---

## Exercices

1. **Tableau des phases.** Rédigez le tableau des phases des opérations (au format du tableau 19.1) d'un CubeSat 6U doté d'une propulsion à gaz froid et d'une liaison descendante en bande X, sur une orbite héliosynchrone à 550 km. Ajoutez les phases ou activités qu'introduit la propulsion, indiquez les critères d'entrée et de sortie de chacune et nommez la revue à chaque frontière.

2. **Le premier passage silencieux.** Pour EOSat-3U, le premier passage au-dessus d'une station à 45° N commence à T+38 min et dure 7 min. Réécrivez la fiche LEOP-01 de sorte qu'elle traite correctement ce passage : ce que fait l'équipe pendant celui-ci, ce qu'elle consigne et quelles préconditions changent pour le deuxième passage. Utilisez la chronologie LEOP du chapitre 17, §17.4.3.

3. **Une fiche de recette.** Rédigez en entier la fiche COM-05 (étalonnage des capteurs SCAO) au format du tableau 19.4, pour le magnétomètre, les six senseurs solaires et le senseur stellaire du chapitre 12, §12.5.2. Indiquez la télémesure, la concordance attendue entre les capteurs et les critères d'abandon.

4. **Arithmétique du délestage.** À l'aide du tableau des modes du chapitre 12, §12.5.3, calculez la charge du satellite après chaque étape de CTG-01 (tableau 19.17), en partant du mode prise de vue. Calculez ensuite l'énergie prélevée sur la batterie pendant une éclipse de 36 minutes avec la charge obtenue après chaque étape, et indiquez après quelle étape l'éclipse pourrait être traversée avec la batterie de 22 Wh du chapitre 9, §9.3, à sa limite de profondeur de décharge.

5. **Une fiche de contingence pour la propulsion.** Rédigez en entier une fiche de contingence pour une mission 6U dotée d'une propulsion à gaz froid dont le propulseur ne fournit pas le ΔV commandé pendant une manœuvre d'évitement de collision. Nommez le niveau FDIR du chapitre 18, §18.3.2, qui doit agir en premier, la fonction de dynamique du vol du chapitre 17, §17.1.4, dont dépend la fiche, et les critères d'abandon.

6. **Mode survie un week-end.** EOSat-3U passe en mode survie à 18 h un vendredi ; le prochain passage avec du personnel a lieu le lundi à 9 h. À l'aide de la charge du mode survie du tableau 18.1 du chapitre 18 et de la batterie du chapitre 9, §9.3, déterminez si CTG-12 peut attendre lundi, et rédigez la règle d'astreinte (quelles alarmes réveillent qui) qui rend acceptable un week-end sans personnel.

7. **Clôture.** Trois anomalies sont closes au cours du premier mois : (a) l'étape 4 de CTG-12 attend un point de télémesure qui ne figure que dans le rapport de servitude étendu ; (b) le directeur de vol et l'opérateur SCAO pensaient chacun que l'autre déciderait d'une désaturation ; (c) dans une attitude en rotation libre après une réinitialisation, la puissance moyenne du générateur sur l'orbite s'est révélée inférieure à la charge de 4 W du mode survie. Classez chacune à l'aide du tableau 19.15, rédigez la modification qu'elle devient avec un propriétaire, et identifiez la revue du tableau 1.3 du chapitre 1 à laquelle chacune aurait été détectée sur la mission suivante.

8. **Sol ou satellite ?** Lors d'un passage, la station reçoit une porteuse et des trames, mais chaque trame échoue à son contrôle et le signal est inférieur de 6 dB à la prévision. À l'aide du tableau 19.14 et du bilan de liaison du chapitre 11, §11.8.1, rédigez la séquence de décision de la fiche CTG-07 sous forme de liste numérotée, et indiquez quelle observation ferait passer le diagnostic du sol au satellite.

9. **Effectifs d'UniSat-1.** Les trois opérateurs d'UniSat-1 ne sont disponibles qu'en semaine, de 9 h à 17 h. À l'aide de la géométrie des passages du chapitre 17, §17.6, estimez combien de passages par semaine l'équipe peut assurer, les données qu'elle peut transmettre et la croissance hebdomadaire de l'arriéré ; décidez ensuite quand la fiche U-NOM-02 doit être exécutée.

10. **Passivation.** Pour UniSat-1 à 400 km, estimez la durée de vie après mission par la méthode du chapitre 7, §7.3.3 (l'exercice 6 du chapitre 3 donne ≈ 9 mois pour un 3U à la même altitude), puis rédigez en entier la fiche U-EOL-01. Listez chaque source d'énergie stockée à bord, la commande qui met chacune en sécurité et le risque résiduel si le système d'alimentation ne peut pas déconnecter la batterie.

---

## Références

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 2008, §5.5–§5.6. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 2025. [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
3. ECSS, *Space engineering — Test and operations procedure language* (ECSS-E-ST-70-32C), ECSS Secretariat, ESA-ESTEC, 2008. [https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/](https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/)
4. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
5. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev.1), ECSS Secretariat, ESA-ESTEC, 2009, §4.4 (phases E et F et leurs revues). [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
6. NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000 Rev. I, « GOLD Rules »), NASA GSFC, approuvée le 19 août 2025, règle 3.10 (*Flight Operations Preparations and Team Development*, tableau 3.10). Œuvre du gouvernement des États-Unis. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000)
7. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §3.8 (*Phase E: Operations and Sustainment*) et §3.9 (*Phase F: Closeout*). Œuvre du gouvernement des États-Unis. [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
8. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, chapitre 11 « Ground Data Systems and Mission Operations », NASA Ames Research Center, édition 2026. Œuvre du gouvernement des États-Unis. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/)
9. ESA, « Liftoff! » (page web sur la phase de lancement et de début d'orbite à l'ESOC), Agence spatiale européenne. [https://www.esa.int/About_Us/ESOC/Liftoff](https://www.esa.int/About_Us/ESOC/Liftoff)
10. ESA, « Is this the real launch, or is this just fantasy? » (article web sur les campagnes de simulation de l'ESOC), Agence spatiale européenne, 2020. [https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy](https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy)
11. IADC, *IADC-02-01 Rev. 4 — IADC Space Debris Mitigation Guidelines*, 2025 (reproduit dans le document des Nations unies A/AC.105/C.1/2025/CRP.9), passivation et retrait après mission. [https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf](https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf)
12. FCC, *47 CFR Part 25 — Satellite Communications* (y compris la règle de retrait après mission en cinq ans adoptée dans FCC 22-74). Œuvre du gouvernement des États-Unis. [https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25](https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25)
13. Wertz, J. R. et Larson, W. J. (dir.), *Space Mission Analysis and Design*, 3e éd., Microcosm Press / Kluwer Academic, 1999, chapitre 14 (*Mission Operations*). Lecture complémentaire (ouvrage non libre d'accès).
14. Squibb, G. F., Boden, D. G. et Larson, W. J. (dir.), *Cost-Effective Space Mission Operations*, 2e éd., McGraw-Hill, 2006. Lecture complémentaire (ouvrage non libre d'accès).
15. Wertz, J. R., Everett, D. F. et Puschell, J. J. (dir.), *Space Mission Engineering : The New SMAD*, Microcosm Press, 2011, chapitre 29 (*Mission Operations*). Lecture complémentaire (ouvrage non libre d'accès).
