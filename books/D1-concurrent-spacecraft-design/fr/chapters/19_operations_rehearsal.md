# Chapitre 19 — Répéter la mission : un parcours opérationnel de la conception

> **Lectures préalables conseillées.** ECSS-E-ST-70-11C Rev.1 (*Space segment operability*) ; ECSS-E-ST-70C (*Ground systems and operations*, §5.5–§5.6) ; ECSS-E-ST-70-41C (*Telemetry and telecommand packet utilization*, PUS-C) ; NASA *Systems Engineering Handbook*, §2.3 et annexe S (concept d'opérations) et §3.8–§3.9 (phases E et F) ; GSFC-STD-1000 Rev. I, règle 3.10 (préparation des opérations en vol). Lecture complémentaire (ouvrages non libres d'accès) : les chapitres consacrés aux opérations de mission du SMAD et de *The New SMAD*. Ce chapitre suppose acquis les bilans des chapitres 8 à 12, le segment sol et la chronologie des opérations du chapitre 17, ainsi que les modes, les règles FDIR et la structure des procédures du chapitre 18. La pratique de la salle de contrôle, le catalogue complet des procédures et les opérations de contingence font l'objet du volume compagnon consacré aux opérations ; ce chapitre n'utilise les opérations que pour éprouver la conception.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Expliquer pourquoi les équipes de conception concourante et les agences spatiales répètent les opérations pendant la conception, et ce qu'un parcours opérationnel révèle que l'analyse des bilans ne révèle pas
2. Préparer un parcours sur table de toute une mission : la chronologie, le scénario d'injections, les rôles des seize postes du centre de conception concourante (CDF) autour de la table et les éléments de conception à apporter
3. Structurer le parcours sur les phases des opérations (préparation avant le lancement, LEOP, recette en orbite, opérations nominales, contingences, fin de vie) avec leurs critères d'entrée et de sortie
4. Lire une fiche d'opérations comme l'énoncé de ce que la conception doit fournir : télémesure, télécommandes, verrouillages, autonomie et énergie
5. Injecter des anomalies et décider, à partir des bilans, du tableau des modes et des règles FDIR, si la conception y fait face
6. Transformer les constats en modifications des exigences, des bilans, des règles FDIR et du registre des risques, et les rattacher à la revue suivante

---

## 19.1 Pourquoi répéter les opérations pendant la conception

Un bilan montre qu'une conception boucle en un point de fonctionnement. Une mission est une suite de points de fonctionnement (la séparation, la première heure de silence, le premier passage, une éclipse froide avec un plan de prises de vue complet, un week-end en mode survie, la dernière commande), et une conception qui boucle en moyenne peut encore échouer en l'un d'eux. L'endroit le moins coûteux pour le découvrir est la table de la CDF, avant que rien ne soit construit : l'équipe parcourt la mission dans l'ordre, phase par phase, et pose à chaque étape une seule question, *la conception permet-elle cette opération ?* Ce chapitre montre comment conduire ce parcours, et le conduit pour EOSat-3U.

### 19.1.1 L'opérabilité est une propriété de la conception

L'ECSS-E-ST-70-11C définit l'*opérabilité* comme un ensemble d'exigences portant sur le segment spatial ; elle n'en impose aucune aux opérateurs. Ses exigences générales sont l'observabilité (chaque fonction et chaque défaillance que le sol doit gérer est visible en télémesure), la commandabilité (chaque fonction que le sol doit contrôler peut être commandée, et chaque commande vérifiée), la compatibilité avec les liaisons sol-bord, la sécurité et la tolérance aux pannes, la flexibilité, la testabilité et la désactivation en fin de vie (§4.2–§4.8). Ses clauses détaillées fixent ensuite l'autonomie de bord dont la mission a besoin : les niveaux E1 à E4 pour l'exécution des opérations (du contrôle sol en temps réel jusqu'à la replanification à bord orientée vers des objectifs, §5.7.3), D1 et D2 pour la conservation des données de mission pendant une interruption du sol (§5.7.4), et la gestion des pannes à bord du §5.7.5. L'annexe A liste les *constantes de mission* qu'un projet doit fixer, parmi lesquelles la durée pendant laquelle le satellite doit conduire les opérations nominales sans contact avec le sol, la durée pendant laquelle sa sécurité est assurée, et le délai sans télécommande qui déclenche la reprise à bord.

Chacune de ces valeurs est une décision de conception, avec des conséquences de masse, de puissance, de logiciel et de coût, et aucune ne peut être fixée en analysant un seul sous-système. On les fixe en se demandant de quoi la mission aura besoin le pire jour, et c'est une question d'opérations. Le *Systems Engineering Handbook* de la NASA fait la même remarque par l'autre bout : le concept d'opérations doit être élaboré tôt, doit couvrir toutes les situations opérationnelles significatives, y compris les situations non nominales connues, et sert à déceler des exigences manquantes ou contradictoires (§2.3 ; plan annoté du ConOps de l'annexe S).

*[Source : ECSS-E-ST-70-11C Rev.1, §4.2–§4.8, §5.7.3–§5.7.5 et annexe A ; NASA SEH Rev 2, §2.3, §2.5 et annexe S]*

### 19.1.2 La répétition des opérations dans la pratique des agences

Les agences répètent les opérations à deux moments. Pendant les phases de conception, des ingénieurs d'opérations siègent dans l'équipe de conception concourante : la CDF de l'ESA comporte un poste *Ground Systems and Operations*, dont l'ingénieur détermine ce qu'il faut pour soutenir le satellite depuis le sol, choisit les stations sol avec l'ingénieur télécommunications, chiffre les opérations avec l'analyste des coûts et arbitre entre complexité opérationnelle et coût avec l'ingénieur système. En fin de phase D, les produits d'opérations sont validés sur le satellite : l'ECSS-E-ST-70C exige que le segment sol et la préparation des opérations soient validés avant le lancement ; le centre de contrôle de l'ESA mène des campagnes de simulations au cours desquelles l'équipe de contrôle du vol pilote la phase de lancement et de début d'orbite sur un simulateur du satellite pendant que des pannes sont injectées sans préavis ; et les règles GOLD de Goddard demandent des essais de bout en bout, du satellite au centre de contrôle, ainsi qu'une répétition de chaque opération critique et de contingence prévue avant le vol.

Le second type de répétition (l'entraînement de l'équipe de vol à ses procédures) relève du volume compagnon consacré aux opérations. Le premier relève de ce chapitre. Un parcours sur table de la chronologie de la mission n'exige aucun simulateur, peut être conduit dès qu'existent un tableau des modes et un jeu de bilans, et transforme les questions d'opérations en constats de conception tant qu'il est encore peu coûteux d'y remédier.

*[Source : ESA, « Design Stations 1/2 » (disciplines de la CDF : Ground Systems and Operations) ; ECSS-E-ST-70C §5.5–§5.6 ; ESA, « Is this the real launch, or is this just fantasy? », 2020 ; GSFC-STD-1000 Rev. I, règle 3.10]*

### 19.1.3 Ce que révèle un parcours

L'expérience des missions d'agences et des missions universitaires donne une liste constante (tableau 19.1). Seules les deux premières lignes sont des constats d'opérations au sens étroit ; les autres sont des constats de conception que les bilans n'ont pas révélés parce que chaque bilan a été calculé en un seul point de fonctionnement.

**Tableau 19.1** — Ce que révèle un parcours opérationnel, et où cela aurait dû être détecté autrement.

| Constat | Exemple typique | Où il aurait dû être détecté autrement |
|---------|-----------------|--------------------------------------------|
| État inobservable | Une étape de fiche dont le résultat attendu est un paramètre absent de tout rapport de servitude | Définition de la télémesure (chapitre 18, §18.4.2) |
| Action non commandable ou invérifiable | Une reprise qui exige une commande absente du dictionnaire, ou un rejet qui n'en donne pas la raison | Dictionnaire des commandes ; ECSS-E-ST-70-11C §5.5 |
| Énergie en un point de fonctionnement transitoire | La batterie entre la séparation et le déploiement des ailes solaires ; une éclipse avec une charge bloquée | Bilan de puissance (chapitre 9) |
| Géométrie que le bilan a moyennée | Gain d'antenne à faible élévation ; cibles de prise de vue situées dans le cercle de visibilité de la station | Bilans de liaison et de données (chapitre 11) |
| Lacune FDIR ou seuil erroné | Une règle qui se déclenche lors d'un passage normal, ou aucune règle pour un danger que l'AMDEC recense | Tableau FDIR (chapitre 18, §18.3.4), AMDEC (chapitre 15) |
| Autonomie plus courte que la plus longue interruption | Une minuterie d'absence de liaison montante plus courte qu'un week-end sans personnel | Constantes de mission (ECSS-E-ST-70-11C, annexe A) |
| Optimisme sur les effectifs et le segment sol | Une LEOP de 72 heures qui exige trois équipes formées ; une seule station | Chronologie des opérations (chapitre 17, §17.4–§17.5) |

---

## 19.2 Préparer le parcours

### 19.2.1 Chronologie et scénario d'injections

Le parcours suit la chronologie de la mission dans l'ordre, car chaque phase part de l'état laissé par la précédente : préparation avant le lancement, lancement et LEOP, recette en orbite, opérations nominales, contingences et fin de vie (§19.3). Le temps est comprimé : l'animateur annonce chaque saut (« T+45 min : l'inhibition RF a expiré ; aucune station n'est en visibilité »), et l'équipe ne traite que les événements et les décisions. Un premier parcours d'un CubeSat prend une demi-journée ; un second, une fois les constats traités, prend moins de temps.

L'animateur prépare à l'avance un *scénario d'injections* : cinq à huit anomalies, chacune placée dans la phase où elle est la plus difficile (une sous-tension de la batterie pendant la recette en orbite, avant que l'équipe ait vu une éclipse normale, est un problème plus difficile que le même événement au sixième mois). Chaque injection est rédigée comme l'observation dont disposerait l'équipe (ce que montrent la télémesure ou la station) plutôt que comme sa cause, avec la question de conception qu'elle doit éprouver et les éléments qui devraient y répondre (le tableau 19.13 donne le scénario d'EOSat-3U). Le scénario n'est pas montré à l'équipe.

### 19.2.2 Les rôles autour de la table

Le parcours est conduit par l'équipe de la CDF elle-même, chaque ingénieur tenant le rôle d'opérations le plus proche de son poste de conception (tableau 19.2), avec un animateur qui détient le scénario, fait avancer le temps et joue le satellite et le monde extérieur. L'animateur ne devrait pas appartenir à l'équipe de conception : un enseignant, un réviseur ou un ingénieur d'une autre étude. Les noms des rôles d'opérations sont ceux d'une équipe de contrôle du vol (on les retrouve dans le volume compagnon) ; ici, ce ne sont que des casquettes qui indiquent à chaque ingénieur quelle partie de la chronologie surveiller.

**Tableau 19.2** — Les rôles autour de la table : les seize postes de la CDF (tableau 1.4 du chapitre 1) dans le parcours.

| Poste de la CDF | Rôle autour de la table | Surveille et répond de |
|--------------|-------------------|-------------------------|
| Opérations de mission | Directeur de vol (FD) | La séquence des événements ; GO / NO-GO ; la possibilité d'exécuter chaque fiche telle qu'elle est écrite |
| Ingénieur système | Autorité de conception | Les bilans tenus à jour tout au long du parcours ; décide si chaque constat est une modification de conception |
| Chef de projet | Président | L'horloge ; le registre des constats et le registre des risques ; les décisions et leurs responsables |
| Analyste de mission | Dynamique du vol (FDyn) | Heures de passage, heures d'éclipse, géométrie des passages, identification de l'objet, décroissance de l'orbite |
| Responsable charge utile | Opérateur charge utile (PAY) | Plan de prises de vue, données produites, remplissage des mémoires |
| Ingénieur énergie | Énergie (EPS) | État de charge de la batterie orbite par orbite ; charges dans chaque mode ; délestage |
| Ingénieur thermique | Thermique (avec EPS) | Températures à chaque étape ; consignes des réchauffeurs ; limites de charge et de fonctionnement |
| Ingénieur SCAO | Attitude (AOCS) | Amortissement, acquisition du Soleil, basculements, pointage, moment cinétique des roues |
| Ingénieur télécommunications | TT&C bord | Marges de liaison en fonction de l'élévation ; configuration des liaisons montante et descendante |
| Ingénieur segment sol | Station sol (GS) | Disponibilité et programmation des stations, réseaux de secours |
| Ingénieur logiciel | Gestion des données et FDIR (DH) | Modes, dictionnaire de télémesure et de télécommande, règles FDIR, programme de bord, temps |
| Ingénieur structures | Mécanismes | Déploiement de l'antenne et des ailes solaires : séquence, charges, vérification en télémesure |
| Ingénieur propulsion | Retrait de service (avec FDyn) ; ou responsable du journal sur une mission sans propulsion | Stratégie de retrait de service ; passivation de l'énergie stockée |
| Ingénieur coûts | Coût de chaque correction | Effectifs, stations supplémentaires, modifications de conception |
| Ingénieur conformité | Licences et règles | Inhibitions RF, conditions des licences, atténuation des débris et passivation |
| Représentant des utilisateurs | Client | Effet de chaque constat sur les produits de données et leur délai de livraison |
| *(pas un poste de conception)* | Animateur | Le scénario ; le temps simulé ; les réponses du satellite |

Les petites équipes combinent des rôles, mais quelle que soit la taille, le directeur de vol ne répond pas en même temps d'un sous-système, et quelqu'un (le responsable du journal) consigne chaque événement, chaque décision et chaque constat au moment où ils surviennent.

### 19.2.3 Les éléments à apporter

Le parcours s'appuie sur les chiffres posés sur la table. Chaque poste apporte sa part du dossier de conception courant, à la révision examinée, afin que chaque question reçoive pour réponse un chiffre plutôt qu'une opinion. Le tableau 19.3 liste les éléments pour EOSat-3U, avec les valeurs qu'utilise ce chapitre.

**Tableau 19.3** — Éléments posés sur la table pour le parcours d'EOSat-3U.

| Élément | Source | Valeurs utilisées dans ce chapitre |
|----------|--------|-----------------------------|
| Tableau des modes (allocations) | Tableau 18.1 du chapitre 18 ; tableau 8.5 du chapitre 8 | Survie 4,0 W, nominal 5,0 W, prise de vue 13,5 W, liaison descendante 10,0 W, éclipse 4,5 W ; amortissement non donné |
| Tableau des modes (équipements) | Chapitre 12, §12.5.3 | 3,9 / 4,9 / 13,2 / 11,2 / 4,4 W ; moyenne orbitale 5,97 W pour 6,01 W alloués |
| Orbite et éclipse | Chapitre 7, §7.7 ; chapitre 8, §8.4.4 | SSO à 500 km ; période de 94,6 min ; 58,8 min d'ensoleillement, 35,8 min d'éclipse |
| Générateur et batterie | Chapitre 12, §12.5.2–§12.5.3 ; chapitre 9, §9.3 | Deux ailes de 18 W (36 W en début de vie) ; BP4 de 43 Wh, 2,75 Wh et 6,4 % de profondeur de décharge par éclipse ; déclenchement FDIR à 6,0 V |
| Bilan de liaison | Chapitre 11, §11.8.1 | Bande S à 1 W, antenne plaquée de 6 dBi, marge de 7,4 dB à 4 Mbit/s à 10° d'élévation ; télécommande UHF par l'AX100 |
| Bilan de données et stockage | Chapitre 11, §11.9 ; chapitre 12, §12.3.3 | 720 Mo/j produits, 765 Mo/j transmis (6 %) ; 153 Mo par passage ; mémoire de 32 Go de l'OBC et de 128 Go de l'imageur |
| Tableau FDIR | Chapitre 18, §18.3.4 | Huit règles FDIR, dont le déclenchement sur sous-tension à 6,0 V, la minuterie de 48 h d'absence de liaison montante et la limite de 6 000 tr/min des roues |
| Segment sol et chronologie | Chapitre 17, §17.2.3, §17.4 | Une station (52° N dans l'exemple du chapitre 17), 3 à 5 passages par jour d'environ 6 min ; LEOP 24 h/24 pendant 72 h ; déploiement des ailes à T+6 à T+12 h |
| Points ouverts | Chapitre 12, §12.5.3 | Puissance en liaison descendante rouge (−1,2 W) ; bilan de données orange (6 %) ; masse orange (19,3 %) |

### 19.2.4 Conduire la séance et consigner les constats

À chaque étape, le directeur de vol énonce l'opération (« premier passage, T+50 min : la station écoute la balise »), les postes disent ce que fait leur partie du satellite et du segment sol, et l'autorité de conception pose la question du §19.1 : la conception le permet-elle ? Trois réponses sont possibles : oui, avec l'élément qui le montre ; non, ce qui est un constat ; ou *nous ne savons pas* (l'élément ne figure pas dans le dossier de conception), ce qui est aussi un constat, et souvent le plus utile. L'animateur lit les injections aux moments prévus ; l'équipe répond avec les fiches et les règles dont elle dispose, et l'animateur joue la réponse du satellite à partir des bilans.

Le responsable du journal consigne chaque constat sous la forme du tableau 19.4. Un constat porte sur la conception, non sur l'équipe : « la batterie est vide avant le déploiement des ailes » est un constat ; « l'ingénieur énergie a oublié le cas replié » n'en est pas un.

**Tableau 19.4** — La fiche de constat.

| Champ | Contenu |
|-------|---------|
| **Identifiant** | RF-nn, dans l'ordre de découverte |
| **Phase / injection** | L'endroit de la chronologie où il a été trouvé |
| **Constat** | Ce que la conception ne permet pas, ou ce que le dossier de conception ne montre pas |
| **Élément** | Le chiffre, le tableau ou la règle qui le montre |
| **Destination** | Exigence, bilan, règle FDIR, ConOps ou registre des risques (tableau 19.15) |
| **Responsable et revue** | Le poste qui le clôt, et la revue à laquelle la clôture est vérifiée |

---

## 19.3 Les phases des opérations en bref

Le parcours a besoin d'un squelette, et les phases des opérations le fournissent. Le tableau 19.5 les donne pour EOSat-3U sous forme condensée ; chaque frontière est une revue au cours de laquelle le projet décide, sur la base de preuves, que la mission peut se poursuivre. Les phases correspondent à la phase E (utilisation) et à la phase F (retrait de service) de l'ECSS et aux phases E et F de la NASA (tableau 1.2 du chapitre 1). Les opérations de contingence ne sont pas une phase au sens du calendrier : elles peuvent commencer dans n'importe quelle phase, et le parcours répartit donc ses injections sur toutes.

**Tableau 19.5** — Phases des opérations d'EOSat-3U.

| Phase | Objectifs | Critères d'entrée et de sortie | Durée | Revue à la sortie |
| --- | --- | --- | --- | --- |
| **Préparation avant le lancement** | Produits d'opérations complets et validés ; équipe formée ; segment sol réceptionné | **Entrée :** Procédures de vol rédigées ; base de données de mission et segment sol livrés<br>**Sortie :** Procédures validées sur le satellite ou sur un modèle représentatif ; équipe certifiée | 6 à 12 mois avant le lancement | ORR, puis FRR et LRR |
| **Lancement et LEOP** | Contact ; survie confirmée ; satellite stable, à bilan d'énergie positif, pointé vers le Soleil ; orbite connue | **Entrée :** Séparation (T+0)<br>**Sortie :** Liaison bidirectionnelle au débit opérationnel ; pointage solaire à faibles vitesses angulaires ; bilan d'énergie positif sur trois orbites ; orbite déterminée | 0 à 72 h, 24 h/24 | Première revue d'état après le lancement |
| **Recette en orbite** | Chaque équipement vérifié ; capteurs étalonnés ; FDIR activée ; performances de la charge utile mesurées | **Entrée :** Sortie de la LEOP<br>**Sortie :** Tous les équipements recettés ; charge utile mesurée par rapport au chapitre 5, §5.6.1 ; FDIR activée | 1 à 4 semaines, deux équipes | Revue des résultats de recette en orbite (CRR ; PLAR à la NASA) |
| **Opérations nominales** | Données de mission au rythme et au coût prévus | **Entrée :** CRR franchie<br>**Sortie :** Fin de la mission prévue ou décision de fin de mission | 3 ans, une équipe ou passages automatisés | Revue de fin de vie (ELR) |
| **Opérations de contingence** | Maintenir le satellite en sécurité ; diagnostiquer ; rétablir | **Entrée :** Une anomalie, dans n'importe quelle phase<br>**Sortie :** Satellite revenu dans son état antérieur ou dans un état dégradé accepté | Heures à semaines ; astreinte | Commission d'examen des anomalies si nécessaire |
| **Fin de vie et retrait de service** | Passiver ; cesser les émissions ; laisser l'orbite décroître | **Entrée :** ELR franchie<br>**Sortie :** Satellite passivé, silencieux, autorités informées | 1 à 4 semaines | Revue de clôture de mission |

*[Source : ECSS-M-ST-10C Rev.1 §4.4 (phases E et F et leurs revues) ; NASA SEH Rev 2 §3.8–§3.9 ; ESA, « Liftoff! » (la LEOP d'une mission d'agence dure de trois à quatorze jours, avec une présence 24 h/24) ; chapitre 17, §17.4, pour les durées et les effectifs propres aux CubeSats]*

---

## 19.4 Fiches d'opérations clés : ce que la conception doit permettre

Une fiche d'opérations est la page que suit un opérateur sous la pression du temps. Lue par un concepteur, elle est autre chose : la liste de ce que le satellite doit rendre observable, commandable et sûr pour que la fiche fonctionne. Cette section donne quatre fiches pour EOSat-3U, choisies parce que chacune éprouve une partie différente de la conception : la liaison et la balise (LEOP-01), la chaîne d'attitude et le bilan d'énergie des premières heures (LEOP-04), le sous-système d'énergie et son ordre de délestage (CTG-01), le journal FDIR et la sortie du mode survie (CTG-12). Chaque fiche est suivie des dispositions de conception dont elle dépend. Le tableau 18.2 du chapitre 18 en donne une cinquième, la fiche de prise de vue NOM-02. Les fiches citées dans ces pages sans y être reproduites (par exemple NOM-01, CTG-05, CTG-18, EMG-02) appartiennent au catalogue complet des procédures du volume compagnon consacré aux opérations.

### 19.4.1 Format de la fiche

Chaque fiche comporte un tableau d'en-tête avec les champs du tableau 19.6 et un tableau d'étapes à quatre colonnes : étape, action, télécommande, et vérification avec l'action à mener si la vérification échoue. Les champs mettent en œuvre la structure de procédure du chapitre 18, §18.4.2, et les corps de préconditions, principal, de surveillance et de confirmation d'une procédure ECSS-E-ST-70-32C. Les télécommandes sont désignées par leur service et leur sous-type du standard d'utilisation des paquets (ECSS-E-ST-70-41C) : TC[3,27] rapport de servitude ponctuel et TM[3,25] le rapport ; TM[1,1], TM[1,2], TM[1,7] et TM[1,8] succès et échec de l'acceptation et de l'exécution ; TC[8,1] exécuter une fonction (changements de mode, alimentation des équipements) ; TC[11,1] et TC[11,4] activer le programme de bord et y insérer des activités ; TC[12,2] et TC[19,5] désactiver une définition de surveillance ou d'événement-action ; TC[15,9] restituer des données stockées par plage de temps ; TC[17,1] le test *are-you-alive* ; TC[20,1] et TC[20,3] lire et régler des paramètres. EOSat-3U les transporte dans des paquets spatiaux CCSDS sur la liaison montante UHF de sa radio AX100 (chapitre 12, §12.5.2 ; chapitre 17, §17.3). Les limites numériques des quatre fiches de cette section sont des valeurs illustratives d'EOSat-3U, tirées des bilans de ce manuel ; ce ne sont pas des valeurs de vol, car une fiche de vol tire ses limites des données de qualification des équipements et de la base de données de mission.

**Tableau 19.6** — Champs d'une fiche d'opérations.

| Champ | Contenu | Équivalent ECSS-E-ST-70-32C |
|-------|---------|------------------------------|
| **Fiche** | Identifiant et titre | Identification de la procédure |
| **Phase / catégorie** | Phase des opérations ; nominale, de contingence ou d'urgence (chapitre 18, §18.4.1) | — |
| **Postes** | Poste responsable, qui envoie les commandes ; postes d'appui ; qui donne le GO | — |
| **Objectif** | Ce que la fiche accomplit, en une phrase | Objectif (*goal*) |
| **Préconditions** | L'état vérifié avant l'étape 1 ; pour une fiche de contingence, le déclencheur | Corps de préconditions |
| **Télémesure requise** | Paramètres surveillés tout au long de la fiche, avec valeurs attendues ou limites | Paramètres du corps de surveillance |
| **Abandon / NO-GO** | Conditions qui arrêtent la fiche, et ce qu'il faut faire alors | Corps de surveillance (*watchdog*) |
| **État final / fiche suivante** | L'état vérifié à la fin, et la fiche qui suit | Corps de confirmation |
| **Étapes** | Action, télécommande, vérification et action si elle n'est pas observée | Corps principal |

Les règles qui rendent une fiche utilisable sont aussi des exigences de conception. Chaque étape commandée comporte une vérification visible en télémesure avant l'étape suivante : le satellite doit la rapporter. Chaque vérification indique la réponse en cas d'échec : le satellite doit dire pourquoi. Et l'état final d'une fiche est la précondition de la suivante : la logique des modes ne doit pas avoir de trou.

### 19.4.2 Première acquisition du signal (LEOP-01)

LEOP-01 (tableau 19.7) est la première fiche de la mission. Elle ne modifie rien à bord ; elle prouve que l'équipe peut entendre le satellite et être entendue de lui, et lit la première télémesure de servitude avant de commander quoi que ce soit.

**Tableau 19.7** — Fiche LEOP-01, « Première acquisition du signal et première commande », pour EOSat-3U.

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
| 6 | Consigner l'heure d'AOS, la courbe Doppler et le niveau du signal pour FDyn | — | Données transmises à FDyn pour la détermination d'orbite et l'identification de l'objet |
| 7 | Le FD déclare la première acquisition terminée | — | Consigné ; GO pour LEOP-02 pendant ce passage ou le suivant |

**Ce que la conception doit fournir.** Une balise qui transporte, dans une seule trame, chaque paramètre de la ligne de télémesure requise, dans un format publié que les stations de volontaires peuvent décoder ; un récepteur UHF en marche dès la séparation et qui n'a besoin d'aucune commande pour écouter ; un indicateur de déploiement de l'antenne qui lit le contacteur de déploiement plutôt que la commande ; un compteur de redémarrages ; et une séquence de bord qui déploie l'antenne à T+30 min et met la balise en marche à T+45 min sans le sol. Chaque élément est une ligne de la définition de la télémesure ou des exigences du logiciel de vol, et chacun doit exister avant que LEOP-01 puisse être rédigée.

### 19.4.3 Amortissement et acquisition du Soleil (LEOP-04)

LEOP-04 (tableau 19.8) observe une séquence de bord au lieu d'en commander une : le calculateur SCAO exécute l'amortissement B-dot à l'aide du magnétomètre et des magnétocoupleurs dès la séparation, puis passe au pointage solaire magnétique sur les senseurs solaires. Sa valeur réside dans ses critères d'abandon, et dans ce qu'elle révèle de la chaîne d'attitude.

**Tableau 19.8** — Fiche LEOP-04, « Amortissement et acquisition du Soleil », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | LEOP-04 — Amortissement et acquisition du Soleil |
| **Phase / catégorie** | LEOP — nominale (observation d'une séquence autonome) |
| **Postes** | Responsable : AOCS. Appui : EPS (courant du générateur, état de charge), FDyn (champ et direction du Soleil prévus), DH, LOG. GO : FD |
| **Objectif** | Confirmer que l'amortissement autonome a ramené les vitesses angulaires sous le seuil d'amortissement et que le satellite a acquis le Soleil en contrôle magnétique, le générateur produisant |
| **Préconditions (GO)** | LEOP-01 à LEOP-03 terminées (liaison bidirectionnelle ; les deux ailes déployées et produisant) ; mode SCAO = DETUMBLE depuis la séparation ; servitude du magnétomètre et du calculateur SCAO valide ; prévision par FDyn de l'intensité du champ géomagnétique le long de l'orbite (IGRF) disponible |
| **Télémesure requise** | Vitesses angulaires et leur tendance ; vecteur et intensité du champ mesuré ; niveaux de commande des magnétocoupleurs ; direction du Soleil donnée par les senseurs solaires ; mode SCAO ; courant du générateur ; tension du bus et état de charge |
| **Abandon / NO-GO** | Vitesses qui ne diminuent pas après deux orbites, ou qui augmentent : soupçonner une erreur de polarité ou de gain — GO du FD pour éteindre les magnétocoupleurs (TC[8,1]) et réunir une revue SCAO (EMG-04). État de charge < 30 % : CTG-01. Intensité du champ incohérente de plus d'environ 10 % avec la prévision IGRF : soupçonner le magnétomètre ; voir l'étape 2 |
| **État final / fiche suivante** | Mode SCAO = SUN-POINTING (grossier, magnétique) ; vitesses sous le seuil ; courant du générateur cohérent avec le pointage solaire ; bilan d'énergie positif sur une orbite — fiche suivante LEOP-05 (corrélation du temps) |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Lire la servitude SCAO et l'historique des vitesses depuis la séparation | TC[3,27] rapport SCAO ponctuel ; TC[15,9] restituer la servitude stockée | Mode = DETUMBLE ; vitesses en baisse d'une orbite à l'autre. Si elles augmentent : abandon |
| 2 | Comparer l'intensité du champ mesuré à la prévision IGRF le long de l'orbite | — | Accord à environ 10 % près. Sinon : sélectionner le magnétomètre interne du calculateur SCAO en secours (TC[20,3]), GO du FD |
| 3 | Vérifier la commande des magnétocoupleurs par rapport à la variation du champ (B-dot) | — | La commande s'oppose à la variation mesurée du champ sur chaque axe. Sinon : abandon (polarité) |
| 4 | Attendre la transition automatique lorsque les vitesses passent sous le seuil | — | Mode → SUN-ACQUISITION → SUN-POINTING ; direction du Soleil convergeant vers la normale du générateur |
| 5 | Vérifier la production en pointage solaire | — | Courant du générateur en hausse vers la valeur prévue en pointage solaire ; état de charge en hausse au soleil |
| 6 | Si les vitesses sont sous le seuil mais qu'aucune transition n'a eu lieu après une orbite | TC[8,1] mode SCAO SUN-POINTING | Mode = SUN-POINTING. En cas de rejet : CTG-20 |
| 7 | Vérifier le bilan d'énergie sur une orbite complète, éclipse comprise | — | État de charge en fin d'éclipse plus élevé qu'à l'orbite précédente |
| 8 | Consigner la durée d'amortissement et l'historique des vitesses pour la recette du SCAO | — | Consigné ; GO pour LEOP-05 |

**Ce que la conception doit fournir.** Un magnétomètre et un calculateur capables d'exécuter le B-dot et le pointage solaire magnétique sans le senseur stellaire, les roues ni le calculateur principal, soit sur EOSat-3U le MM200 et l'A3200 (chapitre 12, §12.5.2) ; une mesure de champ de secours, que fournit le magnétomètre interne de l'A3200, de moindre qualité ; un chemin de modes de l'amortissement au pointage solaire grossier qui n'exige pas d'équipements encore non recettés (constat RF-06) ; la télémesure des vitesses, du champ, de la commande et de la direction du Soleil ; et un bilan d'énergie pour la période d'amortissement elle-même (constat RF-04).

### 19.4.4 Sous-tension de la batterie (CTG-01)

CTG-01 (tableau 19.9) déleste les charges dans un ordre de priorité fixe, de la plus grosse et la moins essentielle à la plus petite et la plus essentielle ; l'ordre et les puissances proviennent du tableau des modes du chapitre 12, §12.5.3. Le déclenchement de bord sur sous-tension (chapitre 18, §18.3.4) fait de même de façon autonome à 6,0 V ; la fiche est ce que fait le sol lorsqu'il voit la tendance le premier, ou après le déclenchement.

**Tableau 19.9** — Fiche CTG-01, « Délestage sur sous-tension de la batterie », pour EOSat-3U.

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
| 8 | Diagnostiquer avant de rétablir : tendance du courant du générateur par rapport à l'historique d'attitude ; charge inattendue ; température de la batterie ; saison d'éclipses (chapitre 7, §7.1.2) | TC[3,27] selon les besoins | Cause identifiée, ou candidats hiérarchisés avec les preuves |
| 9 | Passer la main à la fiche de rétablissement | — | GO pour CTG-12 lorsque l'état de charge est > 60 % et la cause connue |

**Ce que la conception doit fournir.** Des lignes commutables individuellement pour la charge utile, l'émetteur et le senseur stellaire, chacune avec son courant en télémesure ; un état basse consommation de l'OBC ; un mode survie dont la charge (3,9 W pour une allocation de 4,0 W) est inférieure à la production la plus défavorable dans l'attitude de survie ; des consignes de réchauffeurs modifiables par paramètre ; une mémoire des événements qui survit au déclenchement ; et une estimation de l'état de charge en plus de la tension du bus, car une batterie de 43 Wh se vide lentement et un seuil de tension voit le problème tard (constat RF-13).

### 19.4.5 Reprise après passage en mode survie (CTG-12)

Chaque passage autonome en mode survie se termine par CTG-12 (tableau 19.10), de même que CTG-01 et la fiche de panne d'énergie totale. Ses préconditions sont le diagnostic, car un satellite qui quitte le mode survie avant que la cause soit connue tend à y retourner (chapitre 18, §18.4.3).

**Tableau 19.10** — Fiche CTG-12, « Passage inattendu en mode survie et reprise », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | CTG-12 — Passage inattendu en mode survie et reprise |
| **Phase / catégorie** | Toute phase — contingence (gravité orange) |
| **Postes** | Responsable : DH (journal FDIR), puis le propriétaire de la cause. Appui : EPS, AOCS, LOG. GO : FD |
| **Objectif** | Déterminer pourquoi le satellite est passé en mode survie, éliminer ou inhiber la cause, et le ramener en mode nominal sur commande sol |
| **Préconditions (déclencheur)** | Mode = SAFE sans commande sol ; pour la partie sortie (étape 6), toutes les conditions suivantes : cause identifiée ; cause éliminée ou inhibée ; état de charge > 80 % ; un passage suivant disponible pour vérifier |
| **Télémesure requise** | Mode ; compteur de redémarrages ; journal FDIR et rapports d'événements ; tension du bus et état de charge ; vitesses angulaires ; températures ; compteurs EDAC |
| **Abandon / NO-GO** | Mode survie instable (état de charge en baisse au soleil, vitesses en hausse) : fiches d'urgence EMG-01 ou EMG-02. Nouveau passage en mode survie après la reprise : arrêter, revenir à l'étape 2 avec les nouvelles preuves |
| **État final / fiche suivante** | Mode = nominal ; programme réactivé ; rapport d'anomalie ouvert jusqu'à la clôture — fiche suivante NOM-01 au passage suivant |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Confirmer que le mode survie est stable | TC[3,27] rapport ponctuel | Bilan positif ; pointage solaire ; vitesses faibles ; températures dans leur plage. Sinon : abandon |
| 2 | Restituer le journal FDIR et l'historique des événements | TC[15,9] restituer la mémoire des événements (TC[6,5] vidage si la mémoire est illisible) | Événement(s) déclencheur(s) identifié(s) |
| 3 | Corréler le déclencheur avec la position sur l'orbite (anomalie de l'Atlantique Sud, chapitre 7, §7.6.2), les transitions d'éclipse, les commandes envoyées avant l'entrée, les compteurs de redémarrages et EDAC | — | Hypothèse cohérente avec toutes les preuves |
| 4 | Éliminer la cause, ou inhiber la règle s'il s'agit d'un faux déclenchement (autorité du FD) | TC[12,2] ou TC[19,5] en cas d'inhibition | État d'inhibition relu ; motif consigné |
| 5 | Vérifier les préconditions de sortie | — | Toutes satisfaites. Sinon : attendre (charge) ou revenir à l'étape 2 |
| 6 | Commander la sortie du mode survie | TC[8,1] mode NOMINAL | Mode = NOMINAL ; SCAO grossier → fin ; charge ≈ 5 W |
| 7 | Réactiver le programme et recharger le plan s'il a été effacé | TC[11,1] ; TC[11,4] | Programme actif ; prochaines activités listées |
| 8 | Surveiller une éventuelle récidive au cours des orbites suivantes (plusieurs traversées de l'anomalie de l'Atlantique Sud le cas échéant) | — | Pas de récidive ; rapport d'anomalie mis à jour |

**Ce que la conception doit fournir.** Un journal FDIR en mémoire non volatile qui enregistre le déclencheur, l'heure et les actions de chaque réponse autonome (chapitre 18, §18.3.5) ; un compteur de redémarrages et des compteurs EDAC ; des définitions de surveillance et d'événement-action inhibables une à une depuis le sol ; un mode survie qui peut être tenu plus longtemps que la plus longue interruption entre deux passages avec personnel (constat RF-12) ; et un programme de bord qui survit au mode survie ou peut être rechargé en un passage.

---

## 19.5 Parcourir la chronologie : de la préparation aux opérations nominales

Le parcours d'EOSat-3U est donné ici étape par étape, avec les chiffres que les postes posent sur la table. Les constats qu'il produit sont numérotés de RF-01 à RF-20 et rassemblés dans le tableau 19.14.

### 19.5.1 Préparation avant le lancement

Le parcours commence par les produits dont l'équipe d'opérations a besoin avant le lancement et vérifie que le dossier de conception peut les fournir. Les premières lacunes apparaissent avant même que le satellite ait quitté le sol. Le tableau des modes ne donne aucune puissance pour l'amortissement (le tableau 18.1 du chapitre 18 indique « —, magnétocoupleurs seuls »), alors que l'amortissement fonctionne de la séparation jusqu'à l'acquisition du Soleil ; ses équipements sont ceux du mode survie (calculateur, EPS, senseurs solaires, magnétomètre, calculateur SCAO, magnétocoupleurs à pleine commande, récepteur UHF et réchauffeurs), de sorte qu'il consomme environ 3,9 W (RF-01). Le bilan de liaison du chapitre 11 couvre la liaison descendante en bande S, mais il n'existe pas de bilan UHF pour la liaison montante de télécommande et la balise d'EOSat-3U, dont LEOP-01 dépend pourtant (RF-02). Enfin, une LEOP de 72 heures en 24 h/24 exige trois équipes ; avec la répartition à trois personnes d'une petite équipe, cela fait neuf personnes formées pendant trois jours, pour une ligne d'opérations chiffrée à environ 0,5 ETP (chapitre 17, §17.5) ; les effectifs de la LEOP doivent donc être empruntés à l'équipe de conception et formés avant l'ORR (RF-03).

### 19.5.2 Lancement et LEOP

**De la séparation au premier contact.** La CubeSat Design Specification et le fournisseur de lancement fixent la première heure : aucun déploiement pendant 30 minutes et aucune émission pendant 45 (chapitre 17, §17.4.3). L'animateur demande alors à l'ingénieur énergie comment se porte la batterie jusqu'au déploiement des ailes. La liste des équipements ne donne aucune production avec les ailes HaWK repliées ; le parcours n'en suppose donc aucune tant que le fournisseur n'a pas dit le contraire. Le tableau 19.11 montre la conséquence de la chronologie du chapitre 17, qui déploie les ailes à T+6 à T+12 h.

**Tableau 19.11** — Énergie de la batterie de la séparation au déploiement des ailes solaires, à la charge d'amortissement (≈ 3,9 W, batterie pleine au départ, rendement de décharge 0,95, aucune production ailes repliées).

| Ailes déployées à | Énergie prélevée (Wh) | Profondeur de décharge, BP4 de 43 Wh | Profondeur de décharge, batterie à deux éléments de 22 Wh |
|-------------------|-------------------|-------------------------------|------------------------------------------|
| T+1 h | 4,1 | 10 % | 19 % |
| T+3 h | 12,3 | 29 % | 56 % |
| T+6 h | 24,6 | 57 % | vide à T+5,4 h |
| T+12 h | 49,3 | vide à T+10,5 h | vide |

La batterie de 43 Wh retenue survit à un déploiement à T+6 h avec plus de la moitié de profondeur de décharge ; un déploiement à T+12 h, que la chronologie du chapitre 17 autorise, la vide. La batterie à deux éléments de 22 Wh que le chapitre 12, §12.5.3, cite comme réserve de masse ne survit même pas à T+6 h. La conception doit donc déployer les ailes tôt par la séquence de bord (dès que les vitesses angulaires le permettent et au plus tard vers T+3 h), ou bien la production ailes repliées doit être démontrée (RF-04). C'est une exigence sur la séquence de déploiement, une donnée d'entrée pour l'ingénieur structures sur les charges de déploiement à la vitesse résiduelle, et un argument dans l'arbitrage de masse (§19.8.1).

**Le premier passage.** Depuis une station à 52° N, un satellite héliosynchrone est vu sur trois à cinq orbites par jour (chapitre 17, §17.2.3), et ces orbites se répartissent en deux séries distantes d'environ douze heures, autour des passages du matin et du soir à la latitude de la station. Selon le moment de la séparation, le premier passage peut survenir avant T+45 min, lorsque la balise est encore éteinte (LEOP-01 le prévoit), ou pas avant de nombreuses heures. Tout ce qui maintient le satellite en vie jusque-là (amortissement, déploiement des ailes, acquisition du Soleil, déclenchement sur sous-tension) doit donc être autonome, et le plan LEOP devrait réserver des passages sur d'autres stations et sur un réseau de volontaires pendant les 48 premières heures, afin que la première balise soit entendue le plus tôt possible (RF-05).

**Amortissement et acquisition du Soleil.** L'ingénieur SCAO estime l'amortissement à partir d'une vitesse de séparation de 10°/s : $H = I\omega = 0.035 \times 0.175 \approx 6.1 \times 10^{-3}$ N m s ; avec des barreaux de 0,2 A m² dans un champ d'environ 30 µT, dont le B-dot n'exploite en moyenne qu'environ un tiers, le couple effectif est d'environ 2 µN m et les vitesses sont éliminées en une heure environ, en une ou deux orbites. Le dossier de conception ne contient pas une telle estimation, et devrait la contenir (RF-06). Le parcours trouve aussi une lacune dans la logique des modes : la figure 18.1 du chapitre 18 fait passer de l'amortissement au mode nominal, mais le mode nominal pointe avec le senseur stellaire et les roues, dont aucun n'est recetté pendant la LEOP. Le chemin de LEOP doit être amortissement → pointage solaire magnétique grossier (la loi d'attitude du mode survie sur l'A3200) → mode nominal seulement après la vérification du senseur stellaire et des roues pendant la recette en orbite, et c'est ainsi qu'est rédigée la fiche LEOP-04 (RF-06).

### 19.5.3 Recette en orbite

La recette en orbite suit l'ordre de ses dépendances : énergie et thermique d'abord, puis gestion des données et télécommunications, puis SCAO (capteurs avant actionneurs, étalonnage avant pointage fin), puis FDIR, dont les seuils exigent une télémesure étalonnée, et la charge utile en dernier. À l'étape thermique, l'ingénieur thermique lit le chapitre 9, §9.4.11 : la batterie devrait atteindre −8 °C dans la pire éclipse, et le réchauffeur de survie recommandé a son thermostat à −5 °C. Mais un élément Li-ion ne doit pas être chargé sous 0 °C (chapitre 9, §9.3), et à la sortie d'éclipse le générateur commence aussitôt à charger. Soit la consigne du réchauffeur de la batterie est relevée au-dessus de 0 °C, ce qui coûte une énergie d'éclipse que le bilan de la batterie doit porter, soit l'EPS doit inhiber la charge sous 0 °C et la FDIR doit avoir une règle pour cela (RF-07). Le constat relève de la conception, et il contraint l'une des options du point ouvert de puissance en liaison descendante (§19.5.4).

À l'étape TT&C, la fiche COM-04 caractériserait en vol la marge en bande S en fonction de l'élévation. Le parcours le fait sur le papier et trouve RF-08, décrit ci-dessous avec la journée nominale. À l'étape FDIR (fiche COM-08 du catalogue complet), les seuils de niveau 2–3 sont réglés à partir de la télémesure de recette ; le parcours demande quels seuils proviennent des allocations et lesquels des valeurs des équipements, et trouve le conflit de RF-10.

### 19.5.4 Opérations nominales

Le cycle quotidien d'EOSat-3U est le suivant : planifier les prises de vue et les passages du lendemain ; vérifier le plan au regard des contraintes d'énergie, de données et de thermique ; le charger sous forme de commandes datées pendant un passage ; laisser le satellite basculer en mode nominal, prendre des vues pendant environ une minute par fenêtre (fiche NOM-02, tableau 18.2 du chapitre 18) et revenir en mode nominal ; et transmettre lors des passages suivants. Quatre fenêtres de prise de vue par jour produisent 720 Mo (180 Mo chacune, chapitre 11, §11.9) ; un passage de six minutes à 4 Mbit/s transporte $4 \times 10^6 \times 360 \times 0.85/8 = 153$ Mo ; cinq passages transportent 765 Mo.

**Énergie.** La demande moyenne orbitale, 5,97 W pour 6,01 W alloués, est couverte par le générateur avec 37 % de marge (chapitre 12, §12.5.3), et une éclipse coûte 2,75 Wh, soit 6,4 % de la batterie. Deux vérifications échouent. La première est le point ouvert de la liaison descendante : le satellite consomme ≈ 11,2 W en mode liaison descendante pour une allocation de 10,0 W. Son coût énergétique est négligeable (un passage de six minutes en éclipse prélève ≈ 0,1 Wh de plus que ce que promettait l'allocation), mais le parcours en montre trois conséquences opérationnelles. La vérification « charge du bus ≈ 10 W » de la fiche NOM-03, rédigée à partir de l'allocation, échoue à chaque passage ; toute surveillance de charge ou de surintensité réglée à partir de l'allocation se déclenche à chaque passage ; et l'option qui consiste à inhiber les réchauffeurs pendant le passage entre en conflit avec RF-07 lorsque le passage tombe en éclipse, c'est-à-dire quand la batterie est la plus froide (RF-10). La seconde est la désaturation des roues : elle a lieu en mode nominal, mais l'allocation du mode nominal ne compte pas les magnétocoupleurs, qui ajoutent jusqu'à 1,47 W lorsqu'ils sont commandés (6,4 W pour 5,0 W). La désaturation devrait être programmée au soleil, en dehors des passages et des prises de vue, et soit comptée dans l'allocation, soit limitée en durée (RF-11).

**Liaison et géométrie des passages.** Les règles d'exploitation du chapitre 12, §12.5.3, excluent tout basculement pendant un passage, au motif que l'antenne plaquée de 6 dBi est assez large pour un pointage au nadir. Le bilan de liaison du chapitre 11, §11.8.1, ne prévoit pourtant que 1 dB de perte de pointage pour un dépointage de 5° ; il suppose que l'antenne fait face à la station. Satellite pointé au nadir, une station à 10° d'élévation se trouve à 66° de l'axe de l'antenne. Le tableau 19.12 applique au bilan du chapitre 11 une approximation parabolique courante du lobe principal, $L(\theta) \approx 12\,(\theta/\theta_{3\text{dB}})^2$ dB avec $\theta_{3\text{dB}} = 80°$, en remplacement de sa provision de pointage de 1 dB, et ajoute le gain de distance à chaque élévation.

**Tableau 19.12** — Marge de la liaison descendante en bande S à 4 Mbit/s en fonction de l'élévation pour une antenne plaquée de 6 dBi pointée au nadir (diagramme approché ; bilan du chapitre 11, §11.8.1, inchangé par ailleurs).

| Élévation | Distance oblique (km) | Angle par rapport à l'axe | Perte de diagramme (dB) | Marge (dB) |
|-----------|------------------|---------------------|-------------------|-------------|
| 10° | 1695 | 66,0° | 8,2 | 0,2 |
| 15° | 1408 | 63,6° | 7,6 | 2,4 |
| 20° | 1193 | 60,6° | 6,9 | 4,6 |
| 30° | 910 | 53,4° | 5,4 | 8,5 |
| 50° | 637 | 36,6° | 2,5 | 14,4 |
| 90° | 500 | 0° | 0 | 19,0 |

L'exigence de 3 dB n'est satisfaite qu'au-dessus d'environ 16° d'élévation ; sur un passage au zénith, cela représente environ 5,8 min de contact utile au lieu de 7,4 min au-dessus de 10°, et les passages plus bas perdent proportionnellement davantage. Les chiffres sont approchés, et le diagramme mesuré par le fournisseur est nécessaire, mais le constat demeure : le bilan de liaison et les règles d'exploitation supposent des attitudes différentes (RF-08). Les options sont de suivre la station avec les roues pendant le passage (ce qui remet en cause la règle d'absence de basculement et la puissance en liaison descendante), de relever le masque de la station à l'élévation où la marge atteint 3 dB et de refaire le bilan de données, de réduire le débit à faible élévation, ou de choisir une antenne au diagramme plus large.

**Données.** Le bilan de données boucle avec 6 % de marge (chapitre 11, §11.9), le point ouvert orange. Le parcours montre à quel point il est mince. Il suppose cinq passages utiles par jour, le haut de la fourchette de trois à cinq que donne le chapitre 17, §17.2.3, pour une station à 52° N ; avec quatre passages, la capacité est de 612 Mo/j, soit 15 % de moins que le besoin. Il suppose des passages de six minutes ; si RF-08 ramène le passage utile moyen à 4,5 min, cinq passages transportent 574 Mo/j. Et il suppose que les prises de vue ne prennent jamais de temps de passage ; or les cibles canadiennes se trouvent dans le cercle de visibilité de la station, et comme les modes prise de vue et liaison descendante s'excluent (chapitre 12, §12.5.3), une cible par jour prise pendant un passage coûte environ 90 s de liaison descendante, soit 38 Mo, et laisse 727 Mo/j pour 720 Mo (1 %) (RF-09). Le point ouvert n'est orange qu'au point de fonctionnement le plus favorable ; en un point réaliste, il est rouge. Le parcours ne peut pas départager les options du chapitre 12, §12.5.3 (une deuxième station ou une station plus haute en latitude, où six passages donnent 918 Mo/j ; un émetteur DVB-S2/LDPC ; une compression plus forte ou l'élimination des scènes nuageuses ; un plafond de prises de vue dans le ConOps), mais il ajoute un critère : l'option retenue doit boucler avec quatre passages et avec les durées de passage du bilan de liaison corrigé.

**Autonomie.** Les passages de routine sont automatisés et les opérateurs présents huit heures par jour, cinq jours par semaine. Du vendredi 17 h au lundi 9 h, le satellite reste sans surveillance pendant 64 heures. C'est plus long que la minuterie de 48 h d'absence de liaison montante du chapitre 18, §18.3.4 ; à moins qu'un passage automatisé n'envoie une commande pendant le week-end, la minuterie réinitialise donc la radio chaque week-end. C'est aussi plus long qu'un programme de bord d'une journée. Le dimensionnement du stockage du chapitre 12, §12.3.3, suppose déjà une interruption de trois jours. Les constantes de mission de l'annexe A de l'ECSS-E-ST-70-11C devraient être fixées ensemble : un délai sans télécommande plus long que la plus longue interruption prévue (au moins 72 h), un programme de bord qui contient au moins 72 h d'activités, et un mode survie qui peut être tenu plus longtemps encore (RF-12).

---

## 19.6 Contingences : injecter des anomalies

### 19.6.1 Le scénario d'injections

Le tableau 19.13 est le scénario de l'animateur pour EOSat-3U. Chaque injection est lue comme une observation, au point de la chronologie indiqué ; l'équipe répond avec les fiches et les règles FDIR dont elle dispose, et l'animateur joue le satellite à partir des bilans. Le but est de vérifier que la conception donne à l'équipe ce dont elle a besoin : une télémesure qui montre la cause, des commandes qui permettent d'agir, une autonomie qui tient jusqu'au passage suivant et une énergie qui dure. L'entraînement de l'équipe au traitement des anomalies est l'objet du volume compagnon consacré aux opérations.

**Tableau 19.13** — Scénario d'injections pour le parcours d'EOSat-3U.

| Injection | Quand | Ce que dit l'animateur | Question de conception | Éléments |
|--------|------|---------------------------|-----------------|----------|
| Sous-tension de la batterie en éclipse | Recette en orbite, première semaine | « Milieu d'éclipse : bus à 6,2 V, état de charge 18 %, batterie à 5 °C » | Une batterie de 43 Wh peut-elle en arriver là, et qu'est-ce qui le détecte en premier ? | Tableau des modes ; batterie ; règles FDIR |
| Premier passage manqué | LEOP, T+50 min | « AOS : pas de porteuse » | Un passage silencieux est-il attendu, et qu'est-ce qui maintient le satellite en sécurité jusqu'au suivant ? | Chronologie LEOP ; prévisions de passage ; séquence de bord |
| Défaillance d'une roue de réaction | Opérations nominales, quatrième mois | « Courant de la roue 3 au maximum, vitesse en baisse, erreur de pointage croissante » | La mission peut-elle continuer, et sur quoi ? | Nombre de roues ; bilan de pointage |
| Passage inattendu en mode survie | Opérations nominales, vendredi 18 h | « La balise indique SAFE ; compteur de redémarrages +3 en 10 min » | Le mode survie tient-il jusqu'au lundi ? La cause peut-elle être trouvée ? | Charge en survie ; journal FDIR ; constantes d'autonomie |
| Imageur resté allumé | Opérations nominales | « Charge utile ON pendant une orbite entière après une erreur de programme ; température de la charge utile en hausse » | Quelque chose l'arrête-t-il avant des dégâts ? | Tableau FDIR ; cas thermique |
| Mémoire de masse pleine | Opérations nominales, après une interruption de la station | « Opérateur charge utile : mémoire à 97 % » | La mémoire peut-elle se remplir, et qu'est-ce qui se remplit d'abord ? | Dimensionnement du stockage ; bilan de données |
| Commande rejetée | Reprise après mode survie | « Commande de sortie du mode survie : compteur incrémenté, mode inchangé, TM[1,8] » | Le satellite dit-il pourquoi ? | Dictionnaire des commandes ; verrouillages |
| Interruption de la station sol | Opérations nominales | « Motorisation de l'antenne de la station en panne ; réparation sous 5 jours » | Qui d'autre peut commander le satellite et recevoir ses données ? | Segment sol ; protocole ; bilan de données |

### 19.6.2 Injections d'énergie, d'attitude et de mode survie

**Sous-tension de la batterie en éclipse.** La première réponse de l'ingénieur énergie est que l'injection est difficile à atteindre : avec une batterie de 43 Wh, une éclipse coûte 6,4 %, et même la pire panne sur une orbite que l'équipe puisse imaginer (l'imageur resté allumé pendant toute une éclipse) prélève $13.5 \times 0.597/0.95 = 8.5$ Wh, soit 20 %. Un état de charge de 18 % ne peut donc résulter que d'une tendance négative du bilan d'énergie sur de nombreuses orbites (perte d'une chaîne de cellules, réchauffeur bloqué en marche, attitude qui prive le générateur de soleil, batterie froide délivrant moins de capacité), et cette tendance est le constat. Le tableau FDIR n'a que le déclenchement à 6,0 V, qui voit la fin d'une telle tendance plutôt que son début ; une règle de niveau 2 portant sur la baisse de l'état de charge en fin d'éclipse sur trois orbites successives la détecterait plusieurs jours plus tôt (RF-13). L'injection pèse aussi sur l'arbitrage de masse : avec la batterie de réserve de 22 Wh, la même éclipse avec l'imageur bloqué prélève 39 %, ce qui reste survivable mais n'est plus un non-événement.

**Défaillance d'une roue de réaction.** EOSat-3U emporte quatre roues afin de pouvoir en perdre une et conserver le pointage fin sur les trois autres (chapitre 10, §10.3.2 ; fiche CTG-10 du catalogue complet). L'injection est surmontable telle que la conception la prévoit : la roue est éteinte, la configuration à trois roues est sélectionnée par paramètre, les roues restantes sont désaturées et les prises de vue reprennent. Avec la réserve de masse à trois roues du chapitre 12, §12.5.3, la même injection met fin au pointage fin et donc à la mission de prise de vue ; le parcours rejette cette réserve, à moins que le projet n'accepte la perte de la mission sur une seule panne (RF-14).

**Passage inattendu en mode survie avant un week-end.** Le mode survie consomme 3,9 W pour une allocation de 4,0 W (la marge la plus mince de tous les modes), et une éclipse en mode survie prélève 2,5 Wh, soit 5,7 % de la batterie ; le pointage solaire en contrôle magnétique est à bilan positif, et le mode survie tient donc tout le week-end (l'exercice 3 du chapitre 18 demande s'il tient aussi en culbutage). La reprise, CTG-12, dépend d'un journal FDIR qui survit aux trois redémarrages et peut être restitué en un passage. Le constat est que la marge du mode survie devrait être suivie comme une mesure de performance technique, puisque toute charge ajoutée en survie l'efface, et que la minuterie de 48 h se déclenchera aussi pendant le week-end (RF-12, RF-15).

**Imageur resté allumé.** L'imageur consomme 7,0 W ; resté allumé une orbite entière après une erreur de programme, il ajoute environ 11 Wh et échauffe la charge utile bien au-delà du fonctionnement d'une minute que supposait le cas thermique ; le cas chaud à un nœud du chapitre 9, §9.4.11, atteint déjà +96 °C, valeur de tri qui appelle un modèle à plusieurs nœuds. Le tableau FDIR du chapitre 18, §18.3.4, comporte une règle de surchauffe pour la batterie, mais aucune pour la charge utile. Une règle qui éteint la charge utile sur sa propre température, ou après une durée de fonctionnement maximale, est peu coûteuse et supprime le danger (RF-16).

### 19.6.3 Injections de liaison, de données et de commande

**Premier passage manqué.** L'injection a deux réponses, et l'équipe doit trouver les deux. Si le passage a commencé avant T+45 min, le silence est attendu et LEOP-01 le dit déjà. S'il a commencé après T+45 min, l'équipe élimine d'abord l'hypothèse du sol (pointage, fréquence, Doppler, éléments orbitaux, chaîne de réception), puis attend le passage suivant, qui peut être éloigné de plusieurs heures (§19.5.2). Dans les deux cas, la question de conception est de savoir ce qui protège le satellite entre-temps, et la réponse est entièrement autonome : la séquence de déploiement, l'amortissement, l'acquisition du Soleil et le déclenchement sur sous-tension. Le parcours confirme RF-04 et RF-05.

**Mémoire de masse pleine.** La réponse du responsable charge utile est que la mémoire ne peut pas se remplir : le besoin est de 4,3 Go (chapitre 12, §12.3.3), l'OBC en contient 32 et l'imageur 128, et à 720 Mo/j il faudrait environ 44 jours sans aucune liaison descendante pour remplir la mémoire de l'OBC. L'injection se transforme donc en une autre question : *que deviennent les données pendant qu'elles attendent ?* Après une interruption de trois jours, l'arriéré met 48 jours à se résorber avec la marge de 6 %, si bien que les images parviennent à l'utilisateur avec des semaines de retard ; et une mémoire pleine, si cela devait arriver, doit avoir une politique définie (arrêter les prises de vue, ou écraser les données les plus anciennes) plutôt qu'un comportement indéfini (RF-17). La contrainte déterminante est le bilan de données orange ; le stockage est largement suffisant.

**Commande rejetée.** La commande de sortie du mode survie est rejetée à l'exécution. La fiche (CTG-20 du catalogue complet) classe le rejet (non reçue, rejetée à l'acceptation ou échouée à l'exécution) et a ensuite besoin de la raison : verrouillage sur l'état de charge, inhibition FDIR toujours active, mauvais mode. Si le rapport d'échec TM[1,8] ne dit pas quel verrouillage a refusé la commande, l'équipe ne peut pas rétablir la situation sans deviner. L'ECSS-E-ST-70-11C, §5.5.4, exige que la vérification des télécommandes, échecs compris, soit complète et sans ambiguïté ; pour cela, chaque verrouillage du logiciel de vol doit avoir son propre code d'échec dans le dictionnaire des commandes (RF-18).

**Interruption de la station sol.** Avec une seule station, une interruption arrête à la fois la commande et les données. EOSat-3U utilise le tramage CCSDS (chapitre 17, §17.3), si bien que toute station conforme peut le prendre en charge, mais seulement si un contrat ou un accord existe avant l'interruption ; les réseaux commerciaux de segment sol en tant que service vendent ces passages à la minute (NASA SST-SoA, chapitre 11, §11.4.2). Une interruption de cinq jours ajoute 3,6 Go d'arriéré, qu'il faut 80 jours pour résorber avec la marge nominale. Le constat, un réseau de secours convenu avant le lancement, coïncide avec l'une des options du bilan de données orange et constitue donc l'option préférée du parcours (RF-19).

---

## 19.7 Fin de vie et retrait de service

EOSat-3U n'a pas de propulsion ; son retrait de service se fait donc par décroissance naturelle : à 500 km, sa durée de vie après la mission est d'environ cinq ans (chapitre 3, exercice 6), proche des limites de cinq ans de la FCC et, pour les satellites LEO sous licence canadienne, d'ISDE (SMSE-009-26, décision D10), ce qui fait de la décroissance prévue un point de conformité à examiner à la revue de fin de vie avec l'activité solaire du moment (chapitre 3, §3.6). Le parcours suit ensuite la séquence de passivation : charge utile éteinte et programme de bord désactivé ; réponses FDIR susceptibles de rallumer des charges désactivées ; roues arrêtées ; émetteur en bande S inhibé ; charge de la batterie désactivée et batterie déchargée autant que l'EPS le permet ; dernière télémesure de servitude archivée ; et émetteur UHF désactivé en dernier, car plus rien ne peut être vérifié après lui. Le P31u et le BP4 peuvent-ils déconnecter la batterie de façon permanente ? Le dossier de conception ne le dit pas ; beaucoup de systèmes d'énergie de CubeSat sur étagère en sont incapables, et dans ce cas le risque résiduel d'énergie stockée doit être déclaré dès maintenant dans le plan d'atténuation des débris plutôt que découvert en fin de vie. Et chaque émetteur dispose-t-il d'une inhibition permanente commandée depuis le sol, comme l'exige la licence radio (chapitre 2, §2.7) ? Les deux points sont consignés sous RF-20.

---

## 19.8 Des constats aux modifications de conception

### 19.8.1 Les constats d'EOSat-3U

Le tableau 19.14 rassemble les constats du parcours. La colonne « Destination » utilise les destinations du tableau 19.15 : Exig (exigence), Bil (bilan), FDIR (règle FDIR), ConOps, Risque (registre des risques).

**Tableau 19.14** — Constats du parcours opérationnel d'EOSat-3U.

| Id. | Phase / injection | Constat | Élément | Destination | Responsable |
|----|----------------|---------|----------|-------|-------|
| RF-01 | Préparation | Aucune puissance d'amortissement dans le tableau des modes ; ≈ 3,9 W (équipements du mode survie) | Tableau 18.1 du chapitre 18 | Bil | Énergie |
| RF-02 | Préparation | Aucun bilan de liaison montante UHF ni de balise pour EOSat-3U | Le chapitre 11 ne couvre que la bande S | Bil, Exig | Télécommunications |
| RF-03 | Préparation | La LEOP exige environ neuf personnes formées pendant 72 h ; opérations chiffrées à ≈ 0,5 ETP | Chapitre 17, §17.4–§17.5 | ConOps, Risque | Opérations de mission, chef de projet |
| RF-04 | LEOP | La batterie atteint 57 % de profondeur de décharge si les ailes se déploient à T+6 h et est vide avant T+12 h ; une batterie de 22 Wh est vide à T+5,4 h | Tableau 19.11 | Exig, Bil, Risque | Énergie, structures |
| RF-05 | LEOP / premier passage manqué | Le premier contact peut survenir des heures après la séparation ; tout doit être autonome jusque-là ; stations supplémentaires nécessaires pour la LEOP | Chapitre 17, §17.2.3 | ConOps, Exig | Segment sol, opérations de mission |
| RF-06 | LEOP | Pas d'estimation de la durée d'amortissement ; la logique des modes fait passer de l'amortissement au mode nominal, qui exige des équipements non recettés | Figure 18.1 du chapitre 18 | Exig, FDIR | SCAO, logiciel |
| RF-07 | Recette en orbite | Thermostat de survie de la batterie (−5 °C) sous la limite de charge de 0 °C ; la charge démarre à froid en sortie d'éclipse | Chapitre 9, §9.3, §9.4.11 | Exig, FDIR, Bil | Thermique, énergie |
| RF-08 | Opérations nominales | Le bilan de liaison suppose que l'antenne fait face à la station ; le pointage au nadir donne ≈ 0 dB à 10° et 3 dB seulement au-dessus de ≈ 16° | Tableau 19.12 | Bil, Exig | Télécommunications |
| RF-09 | Opérations nominales | Le bilan de données ne boucle qu'avec cinq passages de 6 min sans prise de vue pendant les passages ; 612 Mo/j avec quatre passages, 727 Mo/j avec une cible par jour pendant un passage | Chapitre 11, §11.9 ; chapitre 17, §17.2.3 | Bil, Risque | Télécommunications, charge utile, analyste de mission |
| RF-10 | Opérations nominales | La liaison descendante à 11,2 W fait échouer la vérification de la fiche et toute surveillance réglée sur l'allocation de 10 W ; l'inhibition des réchauffeurs entre en conflit avec RF-07 en éclipse | Chapitre 12, §12.5.3 | Bil, FDIR | Système, énergie, thermique |
| RF-11 | Opérations nominales | La désaturation ajoute jusqu'à 1,47 W en mode nominal, hors allocation | Chapitre 12, §12.5.2 | Bil, ConOps | SCAO, énergie |
| RF-12 | Opérations nominales / mode survie | Minuterie de 48 h d'absence de liaison montante plus courte que le week-end de 64 h et que l'interruption de 72 h du dimensionnement du stockage ; horizon du programme de bord non fixé | Chapitre 18, §18.3.4 ; chapitre 12, §12.3.3 | FDIR, Exig | Logiciel, opérations de mission |
| RF-13 | Sous-tension | Seulement un déclenchement à 6,0 V ; aucune règle de tendance de l'état de charge ; avec 43 Wh, la sous-tension est une tendance sur plusieurs orbites | Chapitre 18, §18.3.4 | FDIR | Énergie, logiciel |
| RF-14 | Défaillance d'une roue | Surmontable avec quatre roues ; la réserve de masse à trois roues mettrait fin à la mission de prise de vue | Chapitre 10, §10.3.2 | Risque | SCAO, système |
| RF-15 | Mode survie | Marge du mode survie de 0,1 W ; le journal FDIR doit survivre aux redémarrages et être restituable en un passage | Chapitre 12, §12.5.3 | Bil, Exig | Énergie, logiciel |
| RF-16 | Imageur resté allumé | Aucune règle de surchauffe de la charge utile ni de durée de fonctionnement maximale | Chapitre 18, §18.3.4 | FDIR | Thermique, logiciel |
| RF-17 | Mémoire de masse | La mémoire ne peut pas se remplir (4,3 Go nécessaires, 32 + 128 Go installés) ; délai de 48 jours après une interruption ; aucune politique de mémoire pleine | Chapitre 12, §12.3.3 | Exig, ConOps | Charge utile, représentant des utilisateurs |
| RF-18 | Commande rejetée | Les rapports d'échec doivent nommer le verrouillage | ECSS-E-ST-70-11C §5.5.4 | Exig | Logiciel |
| RF-19 | Interruption de la station | Une station unique est un point de défaillance unique pour la commande et les données | Chapitre 17, §17.5 | Risque, ConOps | Segment sol, coûts |
| RF-20 | Fin de vie | Déconnexion de la batterie et inhibition permanente des émetteurs non démontrées ; décroissance ≈ 5 ans | Chapitre 3, §3.6 | Risque, Exig | Conformité, énergie |

**Ce que le parcours dit des points ouverts.** Il met en évidence les trois points que le chapitre 12, §12.5.3, laisse ouverts, et il change la manière de les arbitrer.

- **Puissance en liaison descendante (rouge).** Le bilan y voit un contrat rompu sans conséquence physique. Le parcours en trouve les conséquences : une vérification de fiche qui échoue à chaque passage, un seuil de surveillance qui se déclencherait, et une option d'inhibition des réchauffeurs dangereuse lors des passages en éclipse (RF-10, RF-07). Des quatre options, il en laisse deux : relever l'allocation de la liaison descendante à ≈ 11,2 W avec l'accord de l'ingénieur thermique, ou laisser l'émetteur lire directement la mémoire de l'imageur. Si RF-08 est résolu en suivant la station, les roues s'ajoutent à la charge en liaison descendante, et le relèvement de l'allocation devient le choix naturel.
- **Bilan de données (orange).** Au point de fonctionnement du bilan, il est orange ; avec quatre passages, avec la géométrie de passage du tableau 19.12 ou avec des cibles canadiennes prises pendant les passages, il est rouge (RF-08, RF-09, RF-17). Le parcours recommande de le considérer comme rouge tant que le diagramme d'antenne n'est pas connu, et privilégie l'option de la station de secours, parce qu'elle clôt aussi RF-19.
- **Masse (orange).** Des trois réserves qui rendraient la marge de masse verte, le parcours rejette l'option à trois roues (RF-14) et contraint la batterie à deux éléments, qui ne survit à la LEOP que si les ailes se déploient en trois heures environ (RF-04) et qui divise par deux la marge d'énergie en contingence (RF-13). Il laisse le senseur stellaire miniature comme réserve préférée, sous réserve de la vérification du bilan de pointage du chapitre 10, §10.4.

### 19.8.2 Boucler la boucle

Un constat est clos lorsqu'il est devenu une modification suivie, avec un responsable et une échéance, et lorsque la revue qui le vérifie est désignée (tableau 19.15).

**Tableau 19.15** — Du constat à la modification de conception.

| Type de constat | Devient | Destinataire | Vérifié à |
|--------------|---------|---------|-----------|
| Exigence manquante ou erronée | Exigence nouvelle ou modifiée, avec sa méthode de vérification | Exigences (chapitre 5) ; matrice de vérification (chapitre 14) | Revue de conception suivante (chapitre 16) |
| Lacune de bilan ou mauvais point de fonctionnement | Modification d'une ligne de bilan, d'une allocation ou d'une marge | Bilans (chapitres 8 à 12) | Séance de conception suivante ; revue suivante |
| Lacune FDIR ou seuil erroné | Nouvelle règle FDIR ou seuil modifié, rattaché à l'AMDEC | Tableau FDIR (chapitre 18, §18.3.4) ; AMDEC (chapitre 15, §15.4) | CDR ; puis COM-08 pendant la recette en orbite |
| Contrainte d'opérations | Règle du ConOps, modification des effectifs ou révision de fiche | ConOps (chapitre 18, §18.1) ; jeu de fiches | ORR |
| Risque résiduel | Entrée du registre des risques avec probabilité, gravité et atténuation | Registre des risques (chapitre 15, §15.2) | Chaque revue |

Pour EOSat-3U, trois constats entrent dans le registre des risques, sur l'échelle 5 × 5 du chapitre 15, §15.2, jusqu'à leur clôture : l'épuisement de la batterie avant le déploiement des ailes (RF-04 : probabilité 2, gravité 5, score 10, élevé), le délai de livraison et l'arriéré des données avec une seule station (RF-09, RF-19 : 4 × 3 = 12, élevé) et l'énergie stockée résiduelle en fin de vie (RF-20 : 3 × 2 = 6, moyen). Quatorze constats modifient une exigence ou une règle FDIR pour l'itération suivante et neuf modifient un bilan ; plusieurs font les deux. Des constats qui ne sont pas suivis jusqu'à leur clôture laissent la conception telle qu'elle était. Conduit de nouveau après la séance de conception suivante, le parcours devrait trouver moins de problèmes, et d'autres.

---

## 19.9 Retour sur UniSat-1 : une répétition à trois personnes

UniSat-1 est conçu et exploité par trois étudiants. Autour de la table, l'un est l'animateur, un autre le directeur de vol et le responsable du journal, et le troisième répond du satellite, de la station sol et de la charge utile ; le rôle d'animateur peut être tenu par un étudiant d'une autre équipe. Le parcours est court parce que le satellite l'est : trois modes, un mode survie à balise seule dont le bilan est positif dans n'importe quelle attitude, quatre règles FDIR et une seule station UHF (chapitre 18, §18.6 ; chapitre 17, §17.6). Il n'y a ni aile à déployer ni SCAO à recetter ; la LEOP s'achève donc avec la première balise, et la recette en orbite avec des mesures plausibles du magnétomètre le deuxième jour. Le tableau 19.16 donne les injections qui valent d'être jouées.

**Tableau 19.16** — Injections pour le parcours d'UniSat-1.

| Injection | Question de conception | Constat attendu |
|--------|-----------------|------------------|
| Premier passage manqué | Faut-il quelque chose avant le premier contact ? | Non : le mode survie à balise seule n'a besoin de rien du sol ; il faut réserver le réseau de volontaires |
| Sous-tension de la batterie | Le mode survie est-il à bilan positif dans toutes les attitudes ? | Oui, avec le générateur monté sur la structure (chapitre 9, §9.5) ; vérifier la batterie froide (risque R-05) |
| Série de réinitialisations dans l'anomalie de l'Atlantique Sud | L'OBC sur mesure consigne-t-il la cause ? | Les compteurs du chien de garde et EDAC doivent figurer dans la balise (risque R-03) |
| Commande rejetée | Les verrouillages de l'OBC sur mesure disent-ils pourquoi ? | Des codes d'échec sont nécessaires ; les verrouillages sont la partie logicielle la moins éprouvée |
| Une semaine de passages | Le bilan de données boucle-t-il ? | Non : 0,61 Mo/j transmis pour 1,13 Mo/j produits (chapitre 11, §11.8.2) ; le mode de moyennage est nécessaire dès le départ (risque R-02) |

Pour une mission étudiante, le constat le plus important est le dernier : le déficit de données est un constat de conception, et le parcours le transforme en règle d'exploitation (diviser par deux l'échantillonnage ou activer le moyennage avant que l'arriéré ne grossisse) et en exigence imposant au logiciel de vol de fournir ce mode avant le lancement.

---

## Synthèse

| Thème | À retenir |
|-------|-------------|
| Pourquoi répéter pendant la conception | L'opérabilité (ECSS-E-ST-70-11C) est une propriété de la conception ; les bilans bouclent en un point de fonctionnement, les missions en traversent beaucoup ; le parcours révèle les cas d'énergie transitoires, la géométrie moyennée, les lacunes FDIR et une autonomie plus courte que la plus longue interruption |
| Préparation | Chronologie en temps comprimé ; scénario d'injections rédigé sous forme d'observations ; les seize postes de la CDF dans des rôles d'opérations, avec un animateur indépendant ; le dossier de conception courant sur la table |
| Structure | Préparation avant le lancement → LEOP → recette en orbite → opérations nominales → contingences → fin de vie, chaque phase s'achevant par une revue |
| Fiches | Lue par un concepteur, une fiche liste ce que le satellite doit rendre observable, commandable et sûr ; quatre fiches d'EOSat-3U : LEOP-01, LEOP-04, CTG-01, CTG-12 |
| Constats d'EOSat-3U | 20 constats ; la batterie avant le déploiement des ailes, le diagramme en bande S à faible élévation et les constantes d'autonomie sont les plus importants |
| Points ouverts | Puissance en liaison descendante : relever l'allocation ou contourner l'OBC ; bilan de données : rouge avec des nombres et une géométrie de passages réalistes, station de secours privilégiée ; masse : senseur stellaire miniature privilégié, trois roues rejetées |
| Boucler la boucle | Chaque constat devient une modification d'exigence, de bilan, de FDIR, de ConOps ou de risque, avec un responsable et une revue |
| Volume compagnon | La pratique de la salle de contrôle, le catalogue complet des procédures et les opérations de contingence sont traités dans le volume compagnon consacré aux opérations |

---

## Exercices

1. **Préparer un parcours.** Pour un CubeSat 6U doté d'une propulsion à gaz froid et d'une liaison descendante en bande X sur une orbite héliosynchrone à 550 km, rédigez le plan du parcours : la séquence des phases avec les critères d'entrée et de sortie (format du tableau 19.5), les éléments qu'apporte chaque poste (format du tableau 19.3) et le rôle de l'ingénieur propulsion autour de la table. Ajoutez les phases ou les événements qu'introduit la propulsion.

2. **La batterie ailes repliées.** Recalculez le tableau 19.11 pour EOSat-3U avec les ailes solaires déployées à T+2 h et une production ailes repliées de 2 W au soleil. Trouvez l'heure de déploiement la plus tardive qui maintient la profondeur de décharge de la batterie à deux éléments de 22 Wh sous 30 %, et rédigez l'exigence portant sur la séquence de déploiement sous la forme d'un énoncé « doit », avec sa méthode de vérification.

3. **Géométrie des passages.** À l'aide de l'approximation de diagramme du §19.5.4, trouvez l'élévation à laquelle la marge de la liaison descendante d'EOSat-3U est de 3 dB à 2 Mbit/s. À l'aide de la formule de durée de passage du chapitre 17, §17.2.1, comparez la capacité quotidienne à 2 Mbit/s avec un masque de 10° et à 4 Mbit/s avec le masque placé à l'élévation de 3 dB, pour cinq passages au zénith par jour.

4. **Une fiche de déploiement.** Rédigez la fiche LEOP-03 (vérification du déploiement des ailes solaires) au format du tableau 19.6, et listez les dispositions de conception dont elle dépend : contacteurs, télémesure, séquence de bord et sa minuterie, et le critère d'abandon qui renvoie à une fiche de contingence.

5. **Rédiger une injection.** Rédigez une injection pour EOSat-3U au format du tableau 19.13 (« le senseur stellaire perd sa solution pendant le basculement qui précède une fenêtre de prise de vue »), avec la question de conception, les éléments et le constat attendu. Utilisez le chapitre 10 pour la suite de capteurs et le chapitre 18, §18.3.4, pour les règles.

6. **Le week-end.** EOSat-3U passe en mode survie un vendredi à 18 h et le prochain passage avec personnel a lieu le lundi à 9 h. À l'aide de la charge en survie du tableau 18.1 du chapitre 18, de la batterie de 43 Wh et de la minuterie de 48 h d'absence de liaison montante, décrivez ce que fait le satellite pendant le week-end, et fixez les trois constantes de mission de l'ECSS-E-ST-70-11C citées au §19.5.4 à des valeurs qui rendent le week-end acceptable.

7. **Du constat à l'exigence.** Pour RF-07, RF-12 et RF-18, rédigez l'exigence que devient chacun, avec son identifiant, sa justification et sa méthode de vérification (ATIR(D), chapitre 14), et indiquez à quelle revue du tableau 1.3 du chapitre 1 chacune est vérifiée.

8. **L'arbitrage de masse.** Classez les trois réserves de masse du chapitre 12, §12.5.3, à l'aide des injections du §19.6. Quelle injection ajouteriez-vous au scénario pour éprouver l'option du senseur stellaire miniature, et quels éléments permettraient de la clore ?

9. **Clôture.** Trois constats sont faits lors d'un parcours : (a) l'étape 4 de CTG-12 attend un point de télémesure qui ne figure que dans le rapport de servitude étendu ; (b) le directeur de vol et le poste AOCS croyaient chacun que l'autre déciderait d'une désaturation ; (c) dans une attitude de culbutage après une réinitialisation, la puissance moyenne orbitale du générateur s'est révélée inférieure à la charge de 4 W du mode survie. Classez chacun à l'aide du tableau 19.15, rédigez la modification qu'il devient avec un responsable, et indiquez la revue à laquelle chacun est vérifié.

10. **UniSat-1.** Jouez les injections de sous-tension de la batterie et de premier passage manqué du tableau 19.16 sur la conception d'UniSat-1 des chapitres 9, 17 et 18. Consignez les constats au format du tableau 19.4, et décidez si l'un d'eux modifie une exigence.

---

## Références

1. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 octobre 2025, §4.2–§4.8 (exigences générales d'opérabilité), §5.5 (télécommande), §5.7.3–§5.7.5 (niveaux d'autonomie de bord et gestion des pannes) et annexe A (constantes de mission). [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
2. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 2008, §5.5–§5.6. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
3. ECSS, *Space engineering — Test and operations procedure language* (ECSS-E-ST-70-32C), ECSS Secretariat, ESA-ESTEC, 2008. [https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/](https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/)
4. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
5. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev.1), ECSS Secretariat, ESA-ESTEC, 2009, §4.4 (phases E et F et leurs revues). [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
6. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §2.3 et §2.5 (ConOps précoce ; coût du cycle de vie figé dès le début de la conception), §3.8–§3.9 (phases E et F) et annexe S (plan annoté du concept d'opérations). Œuvre du gouvernement des États-Unis. [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
7. NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000 Rev. I, les « règles GOLD »), NASA GSFC, approuvé le 19 août 2025, règle 3.10 (*Flight Operations Preparations and Team Development*, tableau 3.10). Œuvre du gouvernement des États-Unis. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000)
8. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, chapitre 11 « Ground Data Systems and Mission Operations », NASA Ames Research Center, édition 2026. Œuvre du gouvernement des États-Unis. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/)
9. ESA, « Design Stations 1/2 » (page web sur les disciplines du centre de conception concourante, dont *Ground Systems and Operations*), Agence spatiale européenne. [https://www.esa.int/Enabling_Support/Space_Engineering_Technology/CDF/Design_Stations_1_2](https://www.esa.int/Enabling_Support/Space_Engineering_Technology/CDF/Design_Stations_1_2)
10. ESA, « Liftoff! » (page web sur la phase de lancement et de début d'orbite à l'ESOC), Agence spatiale européenne. [https://www.esa.int/About_Us/ESOC/Liftoff](https://www.esa.int/About_Us/ESOC/Liftoff)
11. ESA, « Is this the real launch, or is this just fantasy? » (article web sur les campagnes de simulations de l'ESOC), Agence spatiale européenne, 2020. [https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy](https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy)
12. IADC, *IADC-02-01 Rev. 4 — IADC Space Debris Mitigation Guidelines*, 2025 (reproduit comme document ONU A/AC.105/C.1/2025/CRP.9), passivation et retrait de service après la mission. [https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf](https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf)
13. FCC, *47 CFR Part 25 — Satellite Communications* (y compris la règle de retrait de service en cinq ans après la mission adoptée par la décision FCC 22-74). Œuvre du gouvernement des États-Unis. [https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25](https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25)
14. Wertz, J. R. & Larson, W. J. (dir.), *Space Mission Analysis and Design*, 3e éd., Microcosm Press / Kluwer Academic, 1999, chapitre 14 (*Mission Operations*). Lecture complémentaire (ouvrage non libre d'accès).
15. Squibb, G. F., Boden, D. G. & Larson, W. J. (dir.), *Cost-Effective Space Mission Operations*, 2e éd., McGraw-Hill, 2006. Lecture complémentaire (ouvrage non libre d'accès).
16. Wertz, J. R., Everett, D. F. & Puschell, J. J. (dir.), *Space Mission Engineering: The New SMAD*, Microcosm Press, 2011, chapitre 29 (*Mission Operations*). Lecture complémentaire (ouvrage non libre d'accès).
17. ISDE Canada, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation* (SMSE-009-26), Innovation, Sciences et Développement économique Canada, avril 2026, décision D10 (retrait de service en LEO dans les cinq ans). [https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486)
