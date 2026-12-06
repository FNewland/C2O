# Chapitre 8 — Planification et programmation

> **Prérequis conseillés.** ECSS-E-ST-70C (*Ground systems and operations*), clause 5.8.2.3 (planification de la mission) ; ECSS-E-ST-70-41C, services 11 (programmation temporelle) et 18 (procédures de contrôle bord) ; NASA, *State-of-the-Art of Small Spacecraft Technology*, chapitre 11 (*Ground Data Systems and Mission Operations*). Ce chapitre s'appuie sur la chronologie des opérations et l'analyse des volumes de données de *Conception concourante d'engins spatiaux*, chapitre 17, §17.2 et §17.4, sur la gestion du temps et la programmation de bord du chapitre 3, et sur les procédures et leurs formes de bord du chapitre 7. Les prévisions de passages et d'éclipses sont des produits de la dynamique du vol (chapitre 9) ; les réservations de stations font l'objet du chapitre 10.

Un satellite en orbite basse passe l'essentiel de son temps hors contact, et presque tout ce qu'il fait d'utile se produit alors. La planification consiste à décider, de quelques jours à quelques minutes à l'avance, ce que fera le satellite, quand, avec quelles ressources et par quelle station, puis à traduire cette décision en commandes que le satellite peut exécuter seul. Ce chapitre traite des trois horizons de planification, des activités et des ressources que modélise un planificateur, du plan de passage, des mécanismes de bord qui portent le plan au-delà de la perte du signal, des contrôles qu'un plan doit passer avant d'être envoyé à bord, et du cycle quotidien qui relie le tout. L'outil de planification et la configuration d'EOSAT-1 fournissent les chiffres.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Distinguer la planification à long, moyen et court terme par l'horizon, les entrées, les produits et le décideur
2. Modéliser une activité du satellite par sa durée, sa consommation de ressources, ses contraintes temporelles et ses conflits, et vérifier une suite d'activités par rapport aux limites de puissance, de données et thermiques
3. Construire un plan de passage pour un contact donné et calculer les données qu'il peut rapatrier à chaque débit de l'échelle de télémesure
4. Choisir entre la commande en direct, les télécommandes datées et une procédure de contrôle bord pour une activité planifiée, et indiquer ce que chacune fait perdre
5. Valider un plan avant son envoi à bord et vérifier le plan bord après coup
6. Décrire le cycle de planification quotidien d'une petite mission et les événements qui déclenchent une replanification

Les produits commerciaux et logiciels sont cités dans ce chapitre à titre d'exemples représentatifs, sans aucune recommandation.

---

## 8.1 Pourquoi planifier les opérations

EOSAT-1 voit au moins l'une de ses cinq stations sol pendant environ 23 % du temps (en comptant une seule fois les passages qui se chevauchent), au cours de passages qui durent 7,5 minutes en moyenne (tableau 8.1). Les trois autres quarts du temps, il est livré à lui-même : il prend des images, enregistre, gère son moment cinétique, entre en éclipse et en sort. Personne ne le regarde faire ; tout ce qu'il fait doit donc avoir été décidé, vérifié et chargé à l'avance.

Trois raretés déterminent le problème de planification.

- **Le temps de contact.** Chaque commande, chaque vérification et chaque octet de données stockées passe par quelques minutes de contact. Le temps de contact est la ressource dont la mission dispose le moins, et celle qui est le plus souvent gaspillée.
- **Les ressources du satellite.** L'énergie, le stockage, la marge thermique, le moment cinétique des roues et les ergols sont limités, et la plupart des activités puisent dans plusieurs à la fois.
- **Les personnes.** Une petite équipe ne peut pas armer chaque passage. Le plan décide quels passages sont exploités en direct et lesquels se déroulent sans opérateur.

*[Source : ECSS-E-ST-70C, §5.8.2.3 (planification de la mission en fonction des demandes des utilisateurs finaux et des contraintes des segments spatial et sol ; programmes détaillés établis, exécutés et vérifiés)]*
*[URL : https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/]*

**Tableau 8.1** — Statistiques de contact d'EOSAT-1 sur les 48 h suivant l'époque de la mission (20 août 2026, 12:00 UTC), calculées avec le propagateur du simulateur, le TLE de la mission et les masques d'élévation de 5° des cinq stations (scripts/D3_calc.py).

| Station | Passages par jour | Passage moyen (min) | Passage le plus long (min) | Élévation maximale médiane (°) | Passages atteignant 10° en 48 h |
|---|---|---|---|---|---|
| Svalbard | 13,0 | 7,8 | 9,2 | 38,9 | 21 sur 26 |
| Troll | 11,0 | 7,8 | 9,5 | 23,2 | 18 sur 22 |
| Inuvik | 10,5 | 7,4 | 9,2 | 18,8 | 20 sur 21 |
| Iqaluit | 9,0 | 6,7 | 9,3 | 18,6 | 13 sur 18 |
| O'Higgins | 8,0 | 7,5 | 9,5 | 19,8 | 13 sur 16 |
| **Toutes stations** | **51,5** | **7,5** | **9,5** | — | **85 sur 103** |

Certains passages se chevauchent, car deux stations peuvent voir le satellite en même temps. En comptant une seule fois les chevauchements, les cinq stations offrent environ 5,6 heures de contact par jour. L'intervalle médian entre deux contacts successifs est d'environ 33 minutes et le plus long d'environ 79 minutes.

---

## 8.2 Horizons de planification

La planification s'exerce sur trois horizons, chacun avec ses entrées, ses produits et son décideur. Les agences emploient des noms et des frontières différents ; la structure ci-dessous est commune à la plupart.

**Tableau 8.2** — Les trois horizons de planification d'une petite mission en orbite basse.

| | Long terme | Moyen terme | Court terme |
|---|---|---|---|
| Horizon | De quelques mois à la fin de la mission | Une à quatre semaines | Les 24 à 48 prochaines heures |
| Entrées principales | Objectifs de la mission, demandes de campagne, saisons (éclipses, angle bêta), bilans d'ergols et de durée de vie, contrats de stations | Demandes de cibles, disponibilité des stations, maintenance planifiée (chargements de logiciel, étalonnages), manœuvres prévues | Dernières prévisions d'orbite et de passages, état du satellite, résultats de la veille, anomalies |
| Produits | Plan de campagne, stratégie de manœuvres, contrat de stations et schéma de réservation, calendrier des étalonnages | Plan d'activités hebdomadaire, réservations de stations, créneaux de maintenance | Chronologie détaillée, plans de passage, programme de commandes à envoyer à bord |
| Décidé par | Le responsable de mission avec le responsable scientifique ou utilisateurs | Le responsable de la planification de mission avec le directeur de vol | Le planificateur de quart, avec l'approbation du directeur de vol |
| Refait quand | Une saison, une campagne ou le bilan d'ergols change | Chaque semaine, ou quand une anomalie supprime une capacité | Chaque jour, et après tout événement qui invalide le plan en cours |

La planification à long terme fixe l'enveloppe : combien d'images par mois la liaison descendante peut supporter, quand la saison d'éclipses resserrera le bilan de puissance, combien d'ergols peuvent être consacrés au maintien d'orbite sans entamer la réserve de retrait de service. La planification à moyen terme réserve les stations et la maintenance. La planification à court terme produit le détail exécutable ; elle fait l'objet de l'essentiel de ce chapitre.

### 8.2.1 Le cycle de planification

<!-- FIG: The planning cycle as a loop across the three horizons. Long-term (campaigns, seasons, budgets) feeds medium-term (weekly plan, station bookings), which feeds short-term (daily timeline, pass plans, command schedule). Short-term executes on board and produces telemetry, which returns as "plan vs actual" into the next short-term cycle and as trends into medium- and long-term. Side inputs: flight dynamics products (orbit, passes, eclipses), user requests, anomaly reports. Data source: generic; house style. -->

![Figure 8.1](figures/out/fig_b2_08_1_planning_cycle.png)

**Figure 8.1** — Le cycle de planification. La planification à long terme fixe les campagnes, les saisons et les bilans ; la planification à moyen terme réserve les stations et la maintenance ; la planification à court terme produit la chronologie quotidienne et le programme de commandes. Ce que le satellite a réellement fait revient sous forme de « prévu par rapport au réalisé » dans le cycle à court terme suivant, et sous forme de tendances vers les horizons plus lointains.

La boucle de retour fait de la planification une boucle de régulation plutôt qu'une simple prévision. Chaque matin, le planificateur compare ce qui était prévu avec ce qui s'est passé : quelles images ont été prises, quels vidages se sont achevés, quelles activités ont été refusées par le satellite et pourquoi. Un plan qui échoue toujours de la même façon dit quelque chose à l'équipe sur ses modèles.

---

## 8.3 Activités et modélisation des ressources

Un planificateur travaille avec des **activités** : des unités de travail du satellite dotées d'un type, d'une heure de début, d'une durée et d'un ensemble de besoins. Le type d'activité décrit ce dont a besoin chaque occurrence de ce genre d'activité ; le plan place les occurrences sur une chronologie.

### 8.3.1 Types d'activités

Chaque type d'activité indique au minimum :

- sa **durée**, avec un minimum et un maximum ;
- ses **besoins en ressources** : puissance, données produites, données transmises, ergols ;
- ses **contraintes temporelles** : doit-elle se dérouler en contact, de jour, au-dessus d'une élévation minimale de station, un temps donné avant ou après autre chose ?
- l'**attitude** et les **sous-systèmes** dont elle a besoin ;
- les **activités avec lesquelles elle est en conflit** ;
- la **procédure** qui l'exécute, et donc la séquence de commandes qu'elle placera à bord ;
- ses **conditions préalables** en télémesure, afin que le plan puisse être vérifié par rapport à l'état réel du satellite.

**Tableau 8.3** — Principaux types d'activités d'EOSAT-1 (configuration du planificateur au commit de référence).

| Activité | Durée réservée | Contact requis | Jour requis | Contrainte principale | En conflit avec | Procédure |
|---|---|---|---|---|---|---|
| Acquisition d'image | 660 s (630–900 s) | Non | Oui | Pointage fin ; détecteur refroidi dans sa plage de prise de vue ; au plus 30 min de prise de vue par orbite | Chargement de logiciel, désaturation des roues | NOM-002 |
| Vidage de données stockées | 360 s (210–900 s) | Oui | Non | Palier de haut débit seulement au-dessus de 10° d'élévation, antenne déployée et mode liaison descendante activé | Prise de vue, chargement de logiciel | NOM-003 |
| Étalonnage des gyromètres | 330 s (300–1800 s) | Non | Oui, sur tout l'arc de 300 s | Senseur stellaire valide ; satellite au repos | Prise de vue | COM-003 |
| Collecte de servitude | 60 s | Non | Non | — | — | NOM-009 |
| Chargement de logiciel | 1200 s (600–2400 s) | Oui | Non | État de charge de la batterie supérieur à 60 % | Prise de vue, vidage | NOM-006 |
| Désaturation des roues | 1800 s (1200–3600 s) | Non | Non | Pas en pointage fin ; pas pendant une prise de vue | Prise de vue, vidage | NOM-007 |
| Manœuvre orbitale | 2700 s (2400–3600 s) | Oui | Oui, pour l'arc | Chauffe du réservoir d'environ 12 min, puis un arc de 20 min ; pas de poussée en éclipse | Prise de vue, vidage, désaturation, étalonnage | NOM-004 / NOM-013 |

Les durées du tableau 8.3 couvrent toute la séquence, bien plus longue que sa partie « intéressante ». L'acquisition d'image, par exemple, prend des vues pendant environ 2 minutes, mais l'activité est réservée pour 660 s, car la séquence met d'abord en marche le refroidisseur du détecteur et attend 480 s que le plan focal atteigne sa température de prise de vue, attend ensuite que le contrôle d'attitude se stabilise en pointage fin, et seulement alors ouvre l'obturateur et prend les vues. La configuration de planification d'EOSAT-1 réservait autrefois 120 s pour cette même activité ; le contrôleur de conflits ne pouvait pas voir les chevauchements qui en résultaient, et des acquisitions planifiées échouaient à bord. La durée réservée doit couvrir toute la séquence.

Il en va de même pour le vidage de données stockées. Ses 360 s réservées correspondent à un produit image de 4 Mio au palier de haut débit (330 s), plus le temps de monter et de libérer le palier de part et d'autre. Une activité de vidage est dimensionnée pour transférer exactement un produit, afin que l'arithmétique du plan reste lisible : *n* images exigent *n* vidages.

### 8.3.2 Délai d'anticipation et remise en état

Deux propriétés temporelles d'une activité s'oublient facilement. Le **délai d'anticipation** est le temps qui doit séparer le début de l'activité de l'événement visé : pour une acquisition d'image d'EOSAT-1, il est de 587 s, si bien qu'une activité visant une cible survolée à 10:00:00 commence à 09:50:13. La **remise en état** est ce que l'activité doit laisser derrière elle : l'activité de prise de vue se termine en remettant la charge utile en attente (STANDBY, ce qui arrête le refroidisseur) et le contrôle d'attitude dans son mode nominal, car l'activité suivante, une désaturation par exemple, sera refusée si le satellite est encore en pointage fin. Une activité qui laisse le satellite hors de sa configuration de routine peut faire échouer l'activité suivante.

### 8.3.3 Puissance

Le modèle de puissance vérifie que la batterie reste au-dessus de son plancher tout au long du plan. Pour EOSAT-1, le planificateur part d'un état de charge supposé (80 % par défaut) et refuse un plan qui fait descendre la batterie sous 25 %. La vision en moyenne orbitale provient de la clôture du bilan de puissance du satellite, résumée dans le tableau 8.4.

**Tableau 8.4** — Puissance moyenne orbitale d'EOSAT-1 par profil d'exploitation, en fin de vie (outil de clôture du bilan de puissance du simulateur appliqué à la configuration de référence ; valeurs telles qu'enregistrées dans le journal des chiffres du livre). Deux époques sont présentées : l'époque de plus faible production de l'année (angle bêta solaire −31,2°, production 45,1 W) et l'époque d'éclipse la plus longue (bêta −20,8°, fraction d'éclipse 0,372, production 47,0 W).

| Profil | Bêta défavorable : charge (W) | Bêta défavorable : marge (W) | Éclipse la plus longue : charge (W) | Éclipse la plus longue : marge (W) |
|---|---|---|---|---|
| Repos (sans charge utile) | 19,8 | +25,3 | 19,9 | +27,1 |
| Opérations nominales | 22,9 | +22,2 | 22,9 | +24,1 |
| Journée nominale avec prise de vue | 26,5 | +18,6 | 26,4 | +20,6 |
| Journée de manœuvre (un arc de 20 min par orbite) | 39,6 | +5,5 | 39,0 | +8,0 |
| Prise de vue continue | 46,1 | −1,0 | 46,6 | +0,4 |

L'exploitation courante d'EOSAT-1 est largement excédentaire en puissance : une journée nominale avec deux acquisitions d'image laisse une marge de plus de 18 W au point le plus défavorable de l'année. Une journée de manœuvre avec un arc de 60 W à chaque orbite, le rythme de la campagne de retrait, laisse 5,5 W, et le planificateur refuse déjà toute prise de vue pendant l'arc lui-même. La prise de vue continue, en revanche, ne peut pas être tenue. Le refroidisseur du détecteur et la charge des roues en pointage fin doublent à peu près la charge du bus. À l'époque de plus faible production, la batterie n'est à l'équilibre que si la prise de vue n'occupe pas plus d'environ 95 % de chaque orbite, et la limite tenable qui conserve une marge de conception de 10 % est d'environ 78 %. En pratique, une limite plus stricte s'impose avant (§8.3.5).

Le modèle de planification n'est qu'une approximation. Le modèle de puissance d'un planificateur est généralement plus simple que le modèle d'ingénierie : il peut utiliser une charge de base fixe, une production fixe des générateurs pondérée par le cosinus de l'angle bêta, et une puissance d'activité ajoutée par-dessus. L'outil de planification d'EOSAT-1 est volontairement prudent de cette façon, et son état de charge absolu est inférieur à celui que prévoit la clôture d'ingénierie. L'équipe l'utilise pour ce qu'il fait bien : l'ordre des contraintes, les tendances sur une journée et les avertissements. L'affirmation de clôture relève de l'analyse d'ingénierie. Le même partage existe dans toute mission, et le travail de l'opérateur est de savoir à quel chiffre se fier pour quelle question.

### 8.3.4 Données

Le modèle de données suit deux grandeurs : ce qui est stocké à bord, et ce qui peut être rapatrié. Pour EOSAT-1, le stockage est largement suffisant : la mémoire de masse de la charge utile contient 20 000 Mo, soit environ 5000 images brutes de 4 Mio. La contrainte déterminante est la liaison descendante.

La liaison descendante d'EOSAT-1 est une échelle de trois paliers (chapitre 2) : un palier de survie à 1 kbit/s utilisé par le chargeur d'amorçage et en contingence, un palier courant à 16 kbit/s sur lequel le satellite se trouve normalement, et un palier de haut débit à 128 kbit/s utilisé pour les vidages de données stockées. Le palier de haut débit doit se mériter : il exige que l'antenne soit déployée, que le satellite soit en mode liaison descendante et, selon la règle sol, que l'élévation de la station soit d'au moins 10°.

Avec la provision de 20 % du planificateur pour les surcoûts de tramage et de codage, le calcul est le suivant :

$$t_{\text{image}} = \frac{4 \times 1\,048\,576 \times 8\ \text{bit}}{128\,000\ \text{bit/s} \times 0.8} = 327.7\ \text{s}$$

Un passage qui atteint 10° passe en moyenne 353 s au-dessus de cette élévation ; il peut donc rapatrier environ une image au haut débit (4,3 Mio). Le même passage moyen au débit courant rapatrie environ 0,7 Mio, assez pour la servitude et les événements, mais pas pour l'imagerie. Un vidage d'image consomme donc l'essentiel d'un passage, et ce seul chiffre façonne le plan quotidien d'EOSAT-1.

Les mémoires de paquets de bord ont leur propre comportement. La mémoire de servitude d'EOSAT-1 est circulaire : elle écrase ses paquets les plus anciens lorsqu'elle est pleine et ne bloque donc jamais le plan, mais cela signifie aussi que la servitude qui n'est pas vidée à temps est perdue. Les mémoires d'événements, de science et d'alarmes sont linéaires : elles cessent d'enregistrer lorsqu'elles sont pleines et lèvent un indicateur. Le chapitre 11 décrit les mémoires et leur restitution.

### 8.3.5 Thermique

Les contraintes thermiques entrent généralement dans le plan sous forme de limites de taux d'utilisation plutôt que sous forme de modèle thermique complet. L'acquisition d'image d'EOSAT-1 en comporte trois : le détecteur doit se trouver dans sa plage de prise de vue (entre −20 °C et −3 °C), la prise de vue peut durer au plus 30 minutes en continu et 30 minutes par orbite, et un intervalle de refroidissement de 300 s suit. La limite par orbite représente 32 % d'une orbite de 94,5 minutes, bien en deçà des quelque 78 % que permettrait la seule puissance. La limite thermique s'impose donc la première, et le plan la respecte.

### 8.3.6 Attitude, moment cinétique et ergols

Les activités qui exigent une attitude particulière se la disputent. Sur EOSAT-1, la prise de vue exige le pointage fin, une désaturation des roues ne peut pas se dérouler en pointage fin, et la manœuvre orbitale exige un mode compatible avec la poussée, avec une erreur d'attitude maintenue sous 2°. Le planificateur les traite comme des conflits et comme des intervalles obligatoires : une désaturation de 30 minutes au plus, suivie du temps de réacquisition du pointage fin, doit être achevée avant qu'une acquisition d'image puisse commencer.

Les ergols interviennent à l'horizon à long terme. EOSAT-1 emporte 0,378 kg d'iode pour son propulseur électrique, de quoi fournir environ 354 m/s d'incrément de vitesse ; les heures de poussée, le nombre d'allumages et la puissance de jour qu'exige chaque arc s'épuisent avant l'iode. Le chapitre 9 explique comment ce bilan est réparti, et pourquoi l'essentiel en est une réserve à laquelle le plan ne doit jamais toucher.

### 8.3.7 Visualiser les ressources

<!-- FIG: 24-hour resource timeline for the EOSAT-1 "nominal ops day" template. Top band: eclipse arcs (shaded) and contact arcs per station (coloured bars with station initials). Middle: activity bars (imaging ×2, calibration, 8 dumps at every third ≥10° pass, HK collection). Bottom two plots: battery state of charge (%) from the planner and payload store fill (images). Data source: smo-planner run of standard_plans.yaml template nominal_ops_day at the orbit.yaml epoch; mark the planner SoC as "planning model (conservative)". House figure style, greyscale-safe. -->

![Figure 8.2](figures/out/fig_b2_08_2_resource_day.png)

**Figure 8.2** — Chronologie des ressources pour une journée de routine d'EOSAT-1. Les arcs d'éclipse et de contact figurent en haut, les activités planifiées au milieu, et l'état de charge prévu de la batterie ainsi que le nombre d'images stockées en bas. Chaque acquisition d'image ajoute un produit à la mémoire ; chaque vidage sur un passage haut en retire un tant qu'il reste des images. L'état de charge du modèle de planification est prudent et atteint son plafond en fin de journée.

---

## 8.4 Le plan de passage

Un plan de passage est le plan à court terme d'un contact : ce qui sera fait, par qui, dans quel ordre, et ce que l'équipe décidera à chaque point. C'est le document à partir duquel le directeur de vol tient son briefing avant l'acquisition du signal (AOS), et celui par rapport auquel le quart tient son journal.

### 8.4.1 Contenu

Un plan de passage d'EOSAT-1 contient :

- **L'identification du passage** : station, AOS prévue, instant de plus courte distance, perte du signal (LOS), élévation maximale et portion au-dessus de 10°.
- **Les objectifs** : ce qui doit être obtenu (par exemple « vider le produit image 0412 ; collecter toute la servitude ; vérifier le plan bord ») et ce qui serait souhaitable.
- **La séquence** : les fiches à exécuter, dans l'ordre, avec l'heure de début prévue de chacune par rapport à l'AOS.
- **La liaison montante** : les commandes à envoyer en direct, et les éventuelles télécommandes datées ou modifications du plan bord à charger.
- **Les points de décision** : les tours de table GO/NO-GO, chacun avec son responsable.
- **Les notes de contingence** : ce qu'il faut abandonner si le passage commence en retard, vers quelle fiche se tourner si le satellite n'est pas là où on l'attend.
- **Le relais** : ce que le passage suivant, ou le quart suivant, doit reprendre.

### 8.4.2 Organiser un passage selon sa géométrie

Les conditions évoluent au cours d'un passage. Près de l'AOS et de la LOS, l'élévation est faible, la distance grande et la marge de liaison mince ; près de l'instant de plus courte distance, la marge est maximale. Le plan de passage place les activités en conséquence : l'acquisition de la liaison et les contrôles d'ouverture (NOM-001) au début, le vidage à haut débit autour de l'instant de plus courte distance, là où l'élévation dépasse 10°, puis la libération du palier de haut débit et la servitude finale avant que l'élévation ne retombe. Les plans types d'EOSAT-1 centrent chaque vidage sur le milieu du passage, en le faisant commencer trois minutes avant.

<!-- FIG: Pass-plan timeline for one EOSAT-1 Svalbard pass of about 9 min reaching about 40° peak elevation. X axis: minutes from AOS. Upper panel: elevation profile with the 5° mask and the 10° high-rate gate marked. Lower panel: Gantt bars: station ready / AOS lock; NOM-001 pass start-up (link check, health, GO poll); HK collection; NOM-003 dump window (raise tier to HIGH, dump one product 330 s, release to LOW) centred on mid-pass; schedule verification; LOS. Data source: a real pass from scripts/D3_calc.py (orbit.yaml TLE, Svalbard, 5° mask) and activity_types.yaml durations. House style. -->

![Figure 8.3](figures/out/fig_b2_08_3_pass_plan.png)

**Figure 8.3** — Chronologie du plan d'un passage haut d'EOSAT-1 au-dessus de Svalbard. L'ouverture et la servitude occupent le début du passage, à faible élévation ; le vidage à haut débit d'un produit image est centré sur l'instant de plus courte distance, dans la partie du passage située au-dessus du seuil de 10° ; le palier de haut débit est libéré et le plan bord vérifié avant que l'élévation ne retombe.

### 8.4.3 Exemple traité : le vidage tient-il ?

Un passage illustratif au-dessus de Svalbard est prévu avec l'AOS à 14:02:10, l'instant de plus courte distance à 14:06:45 et la LOS à 14:11:20 UTC, et le planificateur indique que l'élévation dépasse 10° de 14:03:20 à 14:10:10, soit un arc de 410 s. Le plan demande un vidage d'image.

1. L'activité de vidage dure 360 s : 2 s pour entrer en mode liaison descendante, 3 s pour monter le palier, 330 s de vidage, puis la libération.
2. Centrée sur le milieu du passage (14:06:45) et commençant trois minutes avant, elle commencerait à 14:03:45 et se terminerait à 14:09:45, à l'intérieur de l'arc situé au-dessus de 10°.
3. La fiche d'ouverture de passage doit avoir proclamé le GO avant le début du vidage. Commençant à l'AOS, elle dispose de 95 s, ce qui suffit pour le contrôle de liaison et le bilan de santé si la station se verrouille rapidement.
4. Si l'AOS a plus d'une minute environ de retard, le GO d'ouverture glisse au-delà de 14:03:45. La note de contingence du plan de passage dit ce qu'il faut alors faire : commencer le vidage en retard et accepter un produit partiel, qui reste à bord pour le passage suivant, plutôt que de prolonger le vidage au-delà du point des 10°.

Le plan énonce la décision avant le passage, afin que personne n'ait à l'inventer pendant le passage.

### 8.4.4 Passages sans opérateur

Tous les passages n'ont pas besoin d'une personne. Avec 51 passages par jour, une petite équipe en exploite quelques-uns en direct et laisse les autres se dérouler sans opérateur : le satellite exécute ses vidages datés, la station enregistre tout ce qui arrive, et le système sol lève une alarme si un passage ne rapporte rien ou rapporte une valeur hors limites. Le chapitre 10 traite de l'automatisation des stations. Du point de vue de la planification, un passage sans opérateur a tout de même un plan : ce qui va se passer, et ce qui constituerait un échec, est écrit avant le passage.

---

## 8.5 Traduire le plan en commandes

Le plan parvient au satellite de l'une de trois façons : des commandes en direct pendant un passage, des télécommandes datées chargées à l'avance, ou des procédures de contrôle bord démarrées par une commande. Le chapitre 7, §7.3.4, a décrit ces trois formes. La question est ici de savoir laquelle employer pour quoi.

### 8.5.1 La commande datée

Le service PUS 11 permet au sol d'insérer des télécommandes dans un plan bord, chacune avec une heure d'exécution absolue en temps bord. La commande d'insertion, TC[11,4], porte l'heure d'exécution et la télécommande complète à libérer ; le satellite accuse réception de chaque insertion avec un identifiant que le sol peut utiliser pour la supprimer ultérieurement. À l'heure dite, la télécommande stockée est distribuée comme si elle venait d'arriver du sol, et elle produit ses propres rapports de vérification.

La commande datée est la façon normale d'exécuter des activités hors contact : prise de vue, désaturation et vidages lors des passages sans opérateur. Le planificateur doit maîtriser les risques qu'elle comporte.

- **La corrélation temporelle.** Les heures d'exécution sont exprimées en temps bord. Si l'horloge de bord a dérivé par rapport à l'UTC et que le sol ne l'a pas corrigée, chaque commande se déclenche trop tôt ou trop tard de la valeur de la dérive. Le chapitre 3 traite de la corrélation temporelle et de la fiche de synchronisation de l'horloge (NOM-008).
- **Aucun contrôle.** Le plan bord exécute des commandes et ne prend aucune décision. Les contrôles de télémesure et les points GO/NO-GO disparaissent à l'envoi à bord ; la séquence doit donc être construite pour rester sûre si l'une de ses commandes est refusée.
- **Pas de contact, pas de données.** Sur EOSAT-1, une restitution de données stockées libère les paquets au débit descendant actif, qu'une station écoute ou non, et la mémoire se vide au fur et à mesure du départ des paquets. Un vidage daté qui se déclenche hors passage perd ses données. Un vidage doit être daté par rapport au passage prévu, avec une marge, et la prévision doit être à jour.
- **Les plans bord périmés.** Un plan chargé le lundi pour une orbite prévue le lundi peut être faux dès le mercredi si l'orbite a été mise à jour ou si une manœuvre a été effectuée. Le chapitre 9 montre de combien une petite poussée décale les passages.

### 8.5.2 Les procédures de contrôle bord

Quand une suite de commandes doit s'exécuter d'un bloc mais hors contact, une procédure de contrôle bord (service 18) est souvent plus propre qu'une série de télécommandes datées. Le sol charge ou sélectionne la procédure, et une seule commande, qui peut elle-même être datée, la démarre. EOSAT-1 emporte quatre procédures de ce type au démarrage, dont l'une configure la radio pour un passage : elle met l'émetteur sous tension, allume l'amplificateur de puissance, règle le débit et active l'émission.

OBCP et télécommandes datées se combinent bien : dater le démarrage de la procédure, et laisser la procédure gérer la temporisation relative de ses étapes.

*[Source : ECSS-E-ST-70-01C (procédures de contrôle bord des engins spatiaux) ; ECSS-E-ST-70-41C, services 11 et 18]*

### 8.5.3 La commande en direct

Tout ce qui exige une décision est commandé en direct : la première commande d'un nouveau type d'activité, tout ce qui suit une anomalie, tout ce qui est irréversible. La commande en direct est aussi le seul moyen de réagir à ce que montre la télémesure. Son coût est le temps de contact, et son risque la cadence : une séquence en direct dans un passage court pousse à la précipitation.

**Tableau 8.5** — Choisir comment commander une activité planifiée.

| Si l'activité… | Préférer | Parce que |
|---|---|---|
| doit avoir lieu hors contact et tient en une seule commande | Télécommande datée | Le plus simple ; vérifiable au passage suivant |
| doit avoir lieu hors contact et forme une séquence fixe | OBCP démarrée par une télécommande datée | Conserve la temporisation relative à bord ; un seul élément à vérifier |
| dépend de ce que montre la télémesure | En direct, depuis une procédure | Seul le sol peut décider |
| est irréversible ou nouvelle | En direct, avec attentes | Exige un GO du directeur de vol |
| est un vidage sur un passage sans opérateur | Datée, par rapport à une prévision de passage à jour | Les données sont perdues si elle se déclenche hors passage |

---

## 8.6 Valider et envoyer le plan

Un plan est un ensemble de commandes qui s'exécuteront sans supervision. Il est vérifié avant d'être chargé, puis contrôlé après.

### 8.6.1 Contrôles avant l'envoi à bord

L'outil de planification vérifie chaque activité par rapport aux règles de son type et aux autres activités. Le planificateur d'EOSAT-1 applique notamment les contrôles suivants :

- **Conflits** : aucune paire d'activités en conflit ne se chevauche, et les intervalles obligatoires sont respectés.
- **Contact et jour** : les activités qui exigent un contact se situent dans un passage ; celles qui exigent le jour sont au soleil aussi longtemps que nécessaire (l'étalonnage des gyromètres exige 300 s de jour à partir de son début ; la manœuvre orbitale exige le jour pendant toute la poussée comme au début de l'activité).
- **Seuil d'élévation** : les vidages au palier de haut débit se situent au-dessus de 10°.
- **Puissance** : l'état de charge prévu reste au-dessus du plancher.
- **Données** : la mémoire ne dépasse pas sa capacité diminuée d'une marge de 10 % ; un avertissement est levé au-delà de 80 % d'occupation.
- **Thermique et taux d'utilisation** : la prise de vue respecte la limite par orbite.
- **Temporisation des séquences** : la durée réservée de chaque activité couvre les attentes explicites de sa séquence de commandes.
- **Conditions préalables** : les conditions préalables en télémesure de l'activité sont évaluables et, pour les activités suivantes, vraies dans la dernière télémesure.

Le dernier contrôle est plus subtil qu'il n'y paraît. Une condition préalable qui cite un paramètre que le satellite ne transmet pas, ou qui le compare d'une manière que le vérificateur ne sait pas évaluer, est signalée comme « non disponible » plutôt que comme un échec, et un planificateur inattentif lit « non disponible » comme « pas de problème ». La configuration de planification d'EOSAT-1 consigne deux cas de ce type, dans lesquels des conditions préalables citaient des paramètres que le satellite ne transmet pas et n'étaient donc jamais évaluées. Un contrôle de plan qui ne peut pas évaluer une condition doit le signaler haut et fort.

### 8.6.2 La revue humaine

Les contrôles automatiques détectent les violations de règles, mais pas un plan légal et pourtant inutile ou risqué : trois acquisitions d'image sur des cibles sous les nuages, un vidage réservé sur un passage que la station vient de déclarer indisponible, un chargement de logiciel au dernier passage avant un week-end. Le directeur de vol, ou le responsable de la planification, revoit le plan sur le fond autant que sur sa légalité, avec l'avis des ingénieurs satellite sur tout ce qui sort de l'ordinaire. La revue est consignée.

### 8.6.3 Envoi à bord et vérification

Après l'envoi à bord, l'équipe vérifie le plan bord par rapport au plan. EOSAT-1 répond à une demande de rapport du plan bord par la liste des commandes stockées : identité, heure d'exécution, et service et sous-type de chaque commande. Le plan de passage comporte une étape consistant à demander ce rapport après le chargement et à le comparer ligne à ligne avec le plan. La comparaison intercepte les insertions rejetées, les commandes chargées deux fois, les commandes à la mauvaise heure et les commandes périmées d'un plan antérieur qui auraient dû être supprimées.

Le plan bord fait aussi partie de chaque passation de consignes (NOM-012) : le directeur de vol entrant confirme ce qui est stocké à bord et à quel moment cela se déclenchera.

### 8.6.4 Versions du plan

Les outils sol lient de plus en plus le plan à son exécution : Yamcs, par exemple, permet de placer des activités planifiées (commandes isolées, piles de commandes ou scripts) sur une chronologie et de les soumettre à l'exécution le moment venu. Quel que soit l'outil, le plan et l'enregistrement de ce qui a été exécuté doivent pouvoir être comparés ligne à ligne.

*[Source : Yamcs Server Manual, « Activities »]*


Chaque plan envoyé à bord a une version, et le journal d'exploitation consigne la version qui se trouve à bord. Quand un plan est modifié (une activité ajoutée, un vidage supprimé), la modification constitue une nouvelle version, de nouveau vérifiée, et le plan bord est mis à jour par la suppression et l'insertion de commandes précises plutôt que par un rechargement complet, afin que la modification soit traçable.

---

## 8.7 Le cycle quotidien

<!-- FIG: Daily planning cycle for a small LEO mission as a 24-hour clock or horizontal timeline. Morning: overnight passes reviewed (plan vs actual, pass reports, anomalies); flight dynamics delivers updated orbit, pass and eclipse predictions; planner builds the next 24–48 h plan; constraint check; FD review and approval. Midday: uplink on a worked pass, schedule verification. Afternoon/evening: worked passes; unattended passes with automatic monitoring; daily operations report issued; handover. Data source: generic, informed by EOSAT-1 planner horizons (24 h) and report templates; house style. -->

![Figure 8.4](figures/out/fig_b2_08_4_daily_cycle.png)

**Figure 8.4** — Un cycle de planification quotidien. Le matin, on examine ce que le satellite a fait pendant la nuit et on reçoit les nouveaux produits de dynamique du vol ; le planificateur construit et vérifie le plan suivant ; le directeur de vol l'approuve ; il est envoyé à bord et vérifié lors d'un passage exploité ; les autres passages de la journée se déroulent avec ou sans opérateur ; le rapport quotidien clôt le cycle.

La journée d'une petite mission se déroule généralement ainsi.

1. **Examen.** La première tâche de la journée est de découvrir ce qui s'est passé pendant la nuit. Les rapports de passage et le rapport quotidien d'exploitation (chapitre 11) indiquent quelles activités se sont exécutées, quelles commandes ont été refusées, quelles données ont été rapatriées, et les éventuelles alarmes. Toute surprise ouvre une fiche d'anomalie.
2. **Produits de dynamique du vol.** Le poste de dynamique du vol fournit des prévisions d'orbite, de passages et d'éclipses mises à jour pour au moins les 24 heures suivantes (chapitre 9). Le planificateur d'EOSAT-1 calcule les contacts et les occasions de prise de vue 24 heures à l'avance et les recalcule régulièrement.
3. **Construction.** Le planificateur part du plan à moyen terme et de la journée type, ajoute les demandes du jour et ancre chaque activité sur un passage réel ou un arc éclairé réel. La journée de routine type d'EOSAT-1 comprend une collecte de servitude en début de quart, deux acquisitions d'image sur des arcs éclairés successifs, un étalonnage des gyromètres et un vidage de données stockées tous les trois passages atteignant 10°, soit huit au total.
4. **Vérification et approbation.** Les contrôles automatiques, puis la revue humaine du §8.6.2.
5. **Envoi à bord et vérification.** Lors du prochain passage exploité, avec comparaison du rapport du plan bord au plan.
6. **Exécution et surveillance.** Les passages exploités suivent leur plan de passage ; les passages sans opérateur sont surveillés automatiquement.
7. **Rapport et passation.** La journée se termine par le rapport quotidien d'exploitation et la passation de consignes.

### 8.7.1 Replanification

Le plan change quand ses hypothèses changent. Les déclencheurs typiques sont :

- une nouvelle prévision d'orbite qui décale les passages au-delà des marges du plan (après une manœuvre, ou une tempête solaire qui modifie le freinage atmosphérique) ;
- une indisponibilité de station (chapitre 10) ;
- une anomalie qui supprime une capacité ou met le satellite en mode survie ;
- une alerte de conjonction susceptible d'exiger une manœuvre (chapitre 9) ;
- un arriéré de données stockées, qui appelle un plan de rattrapage de la liaison descendante. EOSAT-1 conserve un plan type à cet effet : un vidage à chacun des huit passages suivants capables de tenir le haut débit, et aucune nouvelle acquisition.

Après un mode survie, le plan bord stocké est lui-même un danger : des commandes écrites pour un satellite nominal se déclencheront sur un satellite qui ne l'est plus. Les procédures de reprise vérifient donc le plan bord, et le plus souvent le désactivent ou l'effacent, avant de rétablir quoi que ce soit d'autre.

### 8.7.2 Week-ends et petites équipes

Une équipe qui ne travaille pas le week-end le planifie le vendredi. Le plan du week-end est prudent : uniquement des vidages de routine et de la servitude, aucun nouveau type d'activité, aucun chargement de logiciel ou de mémoire, et uniquement des télécommandes datées sans danger en cas d'échec. Le plan indique qui est d'astreinte, quelles alarmes déclenchent son appel, et ce que fera le satellite de lui-même si quelque chose tourne mal. *Conception concourante d'engins spatiaux*, au chapitre 18, montre pourquoi un mode survie capable de tenir un week-end relève des exigences de conception.

---

## Résumé

| Thème | À retenir |
|---|---|
| Pourquoi planifier | EOSAT-1 est en contact environ 23 % du temps, par passages de 7,5 minutes ; tout le reste doit être décidé et chargé à l'avance |
| Horizons | Le long terme fixe les enveloppes et les bilans ; le moyen terme réserve les stations et la maintenance ; le court terme produit la chronologie, les plans de passage et le programme de commandes |
| Activités | Réserver toute la séquence, y compris la préparation et la remise en état ; consigner contact, jour, attitude, conflits, procédure et conditions préalables en télémesure |
| Puissance | Charge nominale d'EOSAT-1 de 22,9 W pour une production de 45,1 W dans le cas le plus défavorable ; la prise de vue continue (environ 46 W) n'est pas tenable ; les modèles de planification sont plus simples que les modèles d'ingénierie |
| Données | La liaison descendante limite davantage que le stockage : une image de 4 Mio demande 262 s à 128 kbit/s (328 s avec la provision de protocole du planificateur), soit environ une par passage au-dessus de 10° |
| Thermique | La prise de vue est limitée à 30 min par orbite, limite plus stricte que celle de la puissance |
| Plan de passage | Organiser le passage selon sa géométrie ; énoncer les décisions et les solutions de repli avant l'AOS |
| Commande | Datée pour les commandes isolées hors contact ; OBCP pour les séquences fixes ; en direct pour les décisions ; un vidage hors passage perd ses données |
| Validation | Contrôles automatiques plus revue humaine ; vérifier le plan bord après chaque envoi ; les conditions préalables non évaluables doivent être signalées haut et fort |
| Cycle quotidien | Examen, produits de dynamique du vol, construction, vérification, approbation, envoi, vérification, exécution, rapport ; replanifier quand les hypothèses changent ; effacer le plan bord après un mode survie |

---

## Exercices

1. **Horizons.** Pour EOSAT-1, citez deux décisions prises à chacun des trois horizons du tableau 8.2 et, pour chacune, indiquez l'entrée dont la modification obligerait à revoir la décision.

2. **Délai d'anticipation.** Une cible de prise de vue doit passer sous la trace au sol d'EOSAT-1 à 11:23:40 UTC. À l'aide du délai d'anticipation du §8.3.2, donnez l'heure de début au plus tard de l'activité de prise de vue et l'heure à laquelle elle se terminera. Vérifiez que toute l'activité se déroule de jour si le satellite sort d'éclipse à 11:10:00.

3. **Arithmétique des vidages.** Refaites le calcul du §8.3.4 pour a) le débit courant de 16 kbit/s et b) un produit hypothétique compressé à 2,0 Mo. Combien de passages au débit courant faudrait-il pour l'image non compressée ? Expliquez pourquoi le plan ne vide jamais d'imagerie au débit courant.

4. **Bilan quotidien de données.** EOSAT-1 suit sa journée type (deux images, huit vidages). Montrez que la mémoire ne se remplit pas. Calculez ensuite combien d'images par jour la liaison descendante pourrait supporter si chaque passage atteignant 10° portait un vidage, et donnez deux raisons pour lesquelles la journée type en utilise moins.

5. **Contrôle de puissance.** À l'aide du tableau 8.4, estimez l'énergie par orbite (Wh) de la marge d'une journée nominale avec prise de vue à l'époque de bêta défavorable. La batterie contient 100 Wh. Combien d'orbites de prise de vue continue, en partant d'un état de charge de 80 %, amèneraient la batterie au plancher de 25 % du planificateur à l'époque de bêta défavorable ? Quelle autre limite arrêterait la prise de vue continue avant ?

6. **Plan de passage.** Rédigez un plan de passage, selon le contenu du §8.4.1, pour un passage au-dessus d'Inuvik avec une élévation maximale de 14° et 190 s au-dessus de 10°. L'objectif est de vider un produit. Décidez s'il faut tenter le vidage, le tenter partiellement ou le déplacer, et justifiez votre décision.

7. **Forme de commande.** Pour chacun des cas suivants, choisissez la commande en direct, la commande datée ou une OBCP, et justifiez votre choix à l'aide du tableau 8.5 : a) une acquisition d'image au-dessus de l'océan Austral ; b) toute première acquisition après une mise à jour du logiciel de la charge utile ; c) un vidage sur un passage sans opérateur au-dessus d'O'Higgins à 03:00 UTC ; d) la configuration radio de chaque passage ; e) une désaturation après une anomalie au cours de laquelle une roue a été trouvée en surchauffe.

8. **Le plan bord après un mode survie.** EOSAT-1 passe en mode survie à 02:14 UTC avec six télécommandes datées encore stockées : deux séquences de prise de vue, trois vidages et une désaturation. Pour chacune, décidez s'il faut la laisser se déclencher, la supprimer, ou désactiver l'ensemble du plan bord, et rédigez les trois premières étapes de la reprise en ce qui concerne le plan bord.

9. **Condition préalable périmée.** Une condition préalable du planificateur indique « état de charge de la batterie supérieur à 60 », mais le nom réel du paramètre a changé et le vérificateur la signale comme « non disponible » à chaque plan. Décrivez la défaillance qui en résulte, combien de temps elle pourrait passer inaperçue, et deux modifications du processus de planification qui l'intercepteraient.

---

## Références

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 juillet 2008, clauses 5.8.2.3 (planification de la mission) et 5.8.2.4 (établissement des rapports). [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 avril 2016, services 11 et 18. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
3. ECSS, *Space engineering — Spacecraft on-board control procedures* (ECSS-E-ST-70-01C), ECSS Secretariat, ESA-ESTEC, 2010. [https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/](https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/)
4. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, chapitre 11, « Ground Data Systems and Mission Operations », NASA Ames Research Center, édition 2026, §11.6.1 et §11.9.3. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations)
5. Yamcs, *Yamcs Server Manual*, « Activities » (activités planifiées sur la chronologie), Space Applications Services (documentation web, consultée en novembre 2026). [https://docs.yamcs.org/yamcs-server-manual/activities/](https://docs.yamcs.org/yamcs-server-manual/activities/)
6. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, chapitres 17 et 18.
