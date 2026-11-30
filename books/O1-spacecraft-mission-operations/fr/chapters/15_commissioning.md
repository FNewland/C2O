# Chapitre 15 — Mise en service

> **Prérequis recommandés.** ECSS-E-ST-70C (Ground systems and operations), clauses 5.8.2.2 et 5.8.2.4 c (opérations de mise en service et rapport de mise en service) et 7.6 (phase E1). Ce chapitre part de l'état de sortie de la LEOP (chapitre 14) et applique la méthode des chaînes de fiches du chapitre 12, §12.4. Il s'appuie sur les notions d'étalonnage et de limites du chapitre 6, sur le suivi des tendances du chapitre 11, ainsi que sur la vérification en orbite et la conception de la FDIR présentées dans *Conception concourante d'engins spatiaux* (chapitres 14 et 18). Il reproduit les treize fiches de mise en service.

La LEOP prouve que le satellite a survécu, et la mise en service prouve qu'il fonctionne. À la fin de la LEOP, EOSAT-1 maintient le Soleil sur ses magnétocoupleurs ; ses roues de réaction sont désactivées, ses senseurs stellaires et ses gyromètres éteints, son antenne haut débit repliée, sa protection contre les pannes en partie désarmée et sa charge utile éteinte. À la fin de la mise en service, il pointe son imageur vers la Terre sur quatre roues à quelques centièmes de degré près, transmet au sol à 128 kbit/s, se protège avec toutes ses règles armées et a livré une image étalonnée. Entre les deux, chaque équipement est mis sous tension, sollicité et mesuré, une fiche à la fois, dans un ordre fixé par les dépendances. Ce chapitre explique cet ordre, l'objet et la décision principale de chacune des treize fiches, les valeurs de référence que la mise en service transmet à l'exploitation courante, et la manière dont la mise en service est close.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Énoncer les trois produits de la mise en service (équipements vérifiés, valeurs de référence et configuration de vol) ainsi que les éléments de preuve qui closent la phase
2. Justifier l'ordre de mise en service d'EOSAT-1 à partir des dépendances entre alimentation, actionneurs d'attitude, capteurs, liaison, gestion de bord, protection contre les pannes et charge utile
3. Expliquer l'objet et la décision principale de chaque fiche de mise en service, y compris les étapes irréversibles et celles qui sont volontairement perturbatrices
4. Rédiger le contenu d'un rapport de mise en service et expliquer comment ses valeurs de référence sont utilisées en exploitation courante
5. Décider de la réponse à apporter quand la mise en service révèle un équipement non conforme à sa spécification

---

## 15.1 À quoi sert la mise en service

### 15.1.1 Trois produits

La mise en service produit trois choses, et une équipe qui ne vise que la première passe à côté de la valeur des deux autres.

- **Des équipements vérifiés.** Chaque équipement est mis sous tension en orbite, sollicité dans chacun des modes où il servira, et son bon fonctionnement est démontré. C'est l'aboutissement en orbite du programme de vérification décrit au chapitre 14 de *Conception concourante d'engins spatiaux* : ce qui a été vérifié par essai au sol est contrôlé à nouveau dans l'environnement pour lequel il a été conçu.
- **Des valeurs de référence.** Chaque contrôle enregistre à quoi ressemble la normale pour ce satellite en orbite : la tension du bus en charge, la température de chaque zone pendant un arc éclairé et une éclipse, la vitesse et le courant de chaque roue, la marge de liaison à chaque station et à chaque élévation, le signal d'obscurité du détecteur. Ces valeurs deviennent la référence à laquelle toute tendance ultérieure est comparée (chapitre 11, §11.3), et elles remplacent les prévisions sur lesquelles les produits d'exploitation avaient été bâtis.
- **Une configuration de vol.** La protection de bord contre les pannes est inventoriée et testée, les limites du système de contrôle de mission sont vérifiées par rapport aux valeurs mesurées, les étalonnages sont confirmés sur des états connus (chapitre 6, §6.2.3), la configuration de la télémesure de servitude est réglée pour l'exploitation courante, et la configuration est enregistrée avec sa version.

La phase est close quand ces trois produits sont complets, que le rapport de mise en service est rédigé et que la fiche de clôture de la mise en service a interrogé tous les postes et déclaré la phase de mission 6.

### 15.1.2 Pourquoi elle est lente

La mise en service est volontairement plus lente qu'elle ne pourrait l'être. Un satellite qui a survécu à la LEOP tient indéfiniment un état sûr : rien ne presse, et le coût d'une erreur est élevé. Une charge utile mise sous tension avant que le système électrique soit compris, ou une règle de protection armée avant que son seuil ait été confronté à la télémesure réelle, peut transformer un satellite qui fonctionne en anomalie. Les fiches d'EOSAT-1 intègrent ce temps : la vérification de l'alimentation exige, avant de commencer, deux orbites complètes de télémesure continue depuis la LEOP ; la vérification thermique, un cycle complet éclairement-éclipse ; la vérification de la liaison, des passages au-dessus de plus d'une station ; l'étalonnage de la charge utile, le survol d'un site d'étalonnage. Le chapitre 12, §12.2.3, en fixe la durée de planification à deux à quatre semaines.

---

## 15.2 L'ordre de la mise en service

### 15.2.1 Dépendances

L'ordre de mise en service suit la règle de dépendance du chapitre 12, §12.4.2 : un équipement est mis en service après tout ce dont il dépend et avant tout ce qui dépend de lui.

- **L'alimentation et la thermique d'abord.** Tous les autres équipements en dépendent, et un système électrique mal compris rend ambiguë chaque mesure ultérieure.
- **Les actionneurs d'attitude, puis les capteurs, puis les modes.** Pour EOSAT-1, les roues de réaction sont activées et testées avant l'étalonnage des gyromètres, car cet étalonnage exige des vitesses angulaires inférieures à 0,10 °/s, alors que le maintien solaire par magnétocoupleurs seuls laissé par la LEOP oscille entre 0,1 et 0,4 °/s. Les roues stabilisent suffisamment le satellite pour l'étalonnage. Les transitions de modes viennent après les deux, car elles exigent des capteurs étalonnés et des actionneurs en état de marche.
- **La liaison et la gestion de bord.** L'antenne haut débit est déployée et chaque palier de l'échelle de débits est mesuré ; l'ordinateur de bord est contrôlé, y compris par un passage volontaire dans son mode survie et retour.
- **La protection contre les pannes.** L'ensemble des protections est inventorié et testé une fois que les équipements qu'il protège sont reconnus opérationnels et que leur télémesure est étalonnée.
- **La charge utile en dernier.** Elle est mise sous tension, refroidie, utilisée pour la première lumière, puis étalonnée, dans cet ordre.
- **La clôture.** Une relecture consolidée de l'ensemble du satellite et la déclaration de la phase nominale.

*[Source : conditions préalables des procédures COM-003 et COM-004 (seuil de vitesse angulaire 0,10 °/s ; maintien par magnétocoupleurs 0,1–0,4 °/s) ; procedure_index.yaml]*

### 15.2.2 L'ordre d'exécution

Le tableau 15.1 liste les fiches de mise en service dans l'ordre où elles sont exécutées. Comme en LEOP, l'ordre de vol diffère de l'ordre numérique à deux endroits : les roues (COM-004) passent avant l'étalonnage des capteurs (COM-003), pour la raison donnée plus haut ; et la première lumière (COM-012) passe avant l'étalonnage (COM-011), afin que toute la chaîne image (acquisition, stockage et transmission au sol) soit démontrée avant qu'on investisse dans son étalonnage.

**Tableau 15.1** — Fiches de mise en service d'EOSAT-1 dans l'ordre de vol. Indicatifs tels qu'imprimés sur les fiches : DV, SYS (FDIR / Systèmes), EPS/TCS (Puissance et thermique), DYN (Dynamique du vol, SCAO), TT&C, CU (Opérations charge utile).

| Ordre | Fiche | Objectif | Responsable (appui) | État laissé |
|---|---|---|---|---|
| 1 | COM-001 | Vérification du système électrique | EPS/TCS | Aucun changement ; référence de puissance |
| 2 | COM-002 | Vérification du contrôle thermique | EPS/TCS | Réchauffeurs batterie et ordinateur alimentés, sous contrôle thermostatique |
| 3 | COM-004 | Vérification des roues de réaction | DYN | Quatre roues activées ; mode nominal piloté par les roues |
| 4 | COM-003 | Étalonnage des capteurs d'attitude | DYN | Gyromètres étalonnés ; senseur stellaire dans la boucle |
| 5 | COM-005 | Transitions de modes d'attitude | DYN | Mode nominal verrouillé ; transitions documentées |
| 6 | COM-006 | Vérification de la liaison | TT&C (EPS/TCS) | Antenne déployée ; deux transpondeurs mesurés ; palier de routine |
| 7 | COM-007 | Vérification de l'ordinateur de bord | SYS | Mode nominal revérifié ; chien de garde activé |
| 8 | COM-008 | Configuration de la protection contre les pannes | SYS (EPS/TCS) | Aucun changement ; protections inventoriées et testées |
| 9 | COM-009 | Mise sous tension de la charge utile | CU (EPS/TCS) | Charge utile en attente |
| 10 | COM-010 | Activation du refroidisseur du plan focal | CU (EPS/TCS) | Refroidisseur en marche ; plan focal à la consigne |
| 11 | COM-012 | Première lumière | CU (DYN, TT&C) | Première image transmise au sol ; charge utile en attente |
| 12 | COM-011 | Étalonnage de la charge utile | CU (DYN) | Produits d'étalonnage stockés pour le vidage |
| 13 | COM-013 | Clôture de la mise en service et déclaration nominale | DYN (EPS/TCS) | Phase 6 ; l'état de routine |

*[Source : champs next_card et entrée/sortie des fiches ; procedures/procedure_index.yaml]*

Quatre des treize fiches se terminent exactement dans l'état où elles ont commencé. Elles mesurent, testent et restaurent : la vérification de l'alimentation, le test de la protection contre les pannes et, dans les faits, la vérification de l'ordinateur et les transitions de modes. Une fiche qui teste quelque chose de perturbateur (un verrou de délestage, un passage en mode survie) et qui restaure l'état d'entrée avant de se terminer laisse à la fiche suivante un point de départ connu.

---

## 15.3 Mise en service de la plateforme

### 15.3.1 Système électrique (COM-001)

La vérification de l'alimentation mesure la tension du bus et sa régulation, la tension et l'état de charge de la batterie, les générateurs solaires au soleil sous différents angles d'incidence, la décharge pendant une éclipse et la recharge qui suit, le bilan de puissance par rapport à la prévision, et la réponse du bus à un échelon de charge.

Son produit principal est la référence de puissance. L'analyse de bouclage du simulateur prévoit une production moyenne sur l'orbite d'environ 45–47 W pour une charge nominale d'environ 23 W ; la mise en service remplace la prévision par la valeur mesurée, et dès lors le calcul de sortie d'éclipse du chapitre 16, §16.3.5, utilise la charge et la profondeur de décharge mesurées. Une marge mesurée nettement inférieure à la prévision est un constat pour l'équipe de conception et une contrainte pour les planificateurs, et mieux vaut la découvrir maintenant que pendant le premier mois de prises de vue.

La fiche ne démarre qu'après deux orbites complètes de télémesure continue depuis la LEOP et avec un état de charge supérieur à 70 %. Elle se termine en restaurant chaque ligne sur laquelle elle a agi.

*[Source : procédure COM-001 ; journal des valeurs (profils de puissance)]*

{{card COM-001}}

### 15.3.2 Contrôle thermique (COM-002)

La vérification thermique enregistre chaque zone surveillée pendant un arc éclairé complet et une éclipse complète, teste les circuits des réchauffeurs de la batterie et de l'ordinateur, contrôle les réglages des thermostats et confirme l'interface avec le refroidisseur du plan focal avant la mise sous tension de la charge utile.

Chaque essai de réchauffeur commence par établir l'état de la ligne du réchauffeur (alimentée ou non, et pourquoi) avant toute commande. Un essai qui bascule un réchauffeur sans connaître son état initial peut le laisser éteint alors qu'il devait être allumé, et la LEOP a pu alimenter une ligne de réchauffeur pour une bonne raison. La fiche se termine en laissant les deux lignes de réchauffeurs alimentées, avec les réchauffeurs sous contrôle thermostatique : c'est la configuration pour le reste de la mission, de sorte que toute commande ultérieure de réchauffeur trouve sa ligne déjà alimentée.

{{card COM-002}}

### 15.3.3 Roues de réaction (COM-004)

La vérification des roues active les quatre roues, commande le passage du maintien solaire de la LEOP au mode nominal piloté par les roues, enregistre les vitesses de référence, accélère puis ralentit chaque roue à tour de rôle, contrôle les températures des roues et teste un déchargement du moment cinétique.

Activer les roues revient à changer d'autorité de contrôle : désormais, l'attitude est tenue par les roues, et les magnétocoupleurs ne font que les décharger. La fiche contrôle donc les vitesses angulaires et l'état de charge avant de commencer, et l'essai de chaque roue est vérifié avant le suivant. Les valeurs de référence qu'elle enregistre (réponse en vitesse, courant à vitesse donnée, température) sont celles à l'aune desquelles la fiche d'anomalie de roue (CTG-007) jugera plus tard une roue qui « consomme plus de courant que d'habitude ». L'essai de déchargement est la première preuve que les magnétocoupleurs savent décharger les roues, ce dont dépend l'exploitation courante (chapitre 16, §16.3.9).

{{card COM-004}}

### 15.3.4 Étalonnage des capteurs d'attitude (COM-003)

Les roues tenant le satellite stable, la fiche des capteurs met en ligne les trois gyromètres, introduit un senseur stellaire dans la boucle de détermination d'attitude, attend que le senseur assiste l'estimateur, enregistre le biais gyrométrique, commande l'étalonnage du biais à bord, suit l'arc d'étalonnage, puis confirme que la compensation a pris effet et que la détermination d'attitude tient pendant plusieurs minutes.

Le senseur est introduit dans la boucle sans commande de mode : l'estimateur l'utilise dès qu'il est valide, et commander un changement de mode au même moment brouillerait la vérification. L'étalonnage lui-même s'exécute à bord sur un arc de 300 s, et la fiche exige qu'il reste au moins 20 minutes de passage, afin que toute la séquence, y compris le contrôle final de la détermination, puisse être suivie. Le contrôle après l'étalonnage va au-delà de « la commande s'est exécutée » : il vérifie que « les vitesses corrigées sont maintenant proches de zéro quand le satellite est immobile », ce qui était le but de l'étalonnage.

{{card COM-003}}

### 15.3.5 Transitions de modes (COM-005)

La fiche des transitions de modes est le contrôle en orbite de la table des modes d'attitude. Elle commande chaque transition utilisée par le concept d'exploitation : du mode nominal au pointage fin (en passant par sa condition d'aptitude), du pointage fin au mode nominal, du mode nominal au mode inertiel et retour, et le déchargement commandé du moment cinétique avec son retour automatique. Elle observe chaque transition automatique : le mode solaire grossier comme mode d'attente plutôt que comme destination, et le relais d'éclipse. Elle se termine en documentant la matrice des transitions : quelles transitions ont été démontrées, combien de temps chacune a pris, et à quoi chacune ressemblait en télémesure.

La fiche énonce la règle qui régit toutes les fiches d'attitude d'EOSAT-1 : le sol commande les transitions commandées, attend et vérifie les transitions automatiques, et ne vérifie jamais le mode qu'il vient de quitter. Elle verrouille aussi le mode commandé au début, de sorte que la mémoire bord de l'intention du sol soit fixée avant que les transitions commencent. Plusieurs des fenêtres d'observation durent plus longtemps qu'un passage ; les transitions automatiques se poursuivent sans le sol et sont vérifiées au contact suivant.

{{card COM-005}}

### 15.3.6 Vérification de la liaison (COM-006)

La fiche de la liaison mesure la liaison en bande S dans chacune des configurations où elle servira. Elle déploie l'antenne haut débit ; mesure la puissance du signal reçu et la marge du transpondeur principal en fonction de l'élévation ; établit la référence de chaque palier de l'échelle de débits ; met à l'épreuve la règle du sol pour le palier haut ; bascule sur le transpondeur redondant, le mesure et revient ; teste le débit des télécommandes ; répète les mesures sur une deuxième station lors de passages ultérieurs ; compile le rapport de liaison ; et ramène la liaison au palier de routine en libérant le mode de liaison descendante.

Le déploiement de l'antenne est irréversible et conditionne le palier haut : à partir de cette fiche, toute fiche qui règle le mode de liaison descendante peut utiliser 128 kbit/s. Le basculement sur le transpondeur redondant est volontairement perturbateur, puisque la liaison est brièvement perdue, et il est fait maintenant, pendant un passage calme, pour que le basculement ait été démontré avant qu'une anomalie l'exige. Les valeurs de référence qu'elle produit sont celles auxquelles se compare le contrôle de cohérence de la liaison du chapitre 16, §16.3.8 : une marge relevée en exploitation courante est jugée par rapport à ce que cette fiche a mesuré à la même station, au même palier et à la même élévation, plutôt que par rapport à la prévision.

{{card COM-006}}

### 15.3.7 Ordinateur de bord (COM-007)

La vérification de l'ordinateur confirme son mode, la charge du processeur, l'état de la mémoire, les compteurs de paquets, les services, la génération autonome de la télémesure de servitude et le chien de garde, puis fait passer l'ordinateur de son mode nominal à son mode survie et retour.

Ce passage est la décision principale de la fiche. Il s'agit d'une transition volontaire, semblable à une panne, effectuée pendant un passage calme alors que l'ensemble du satellite est compris, pour démontrer que le chemin de reprise fonctionne et enregistrer à quoi la transition ressemble en télémesure. L'autre option serait de découvrir le comportement de l'ordinateur en mode survie lors d'une véritable anomalie, avec moins de temps et moins d'informations. La fiche se termine en revérifiant explicitement le mode nominal.

{{card COM-007}}

### 15.3.8 Protection contre les pannes (COM-008)

Avant que la charge utile entre en service, il faut démontrer que l'ensemble des protections est configuré et vivant. La fiche de protection contre les pannes active et inventorie le service de surveillance bord et ses définitions, inventorie la table événement-action qui associe les événements de surveillance aux actions de reprise, lit la télémesure de synthèse de la protection contre les pannes et effectue un essai fonctionnel du verrou de délestage commandé.

*[Source : procédure COM-008 ; monitoring/s12_definitions.yaml (41 définitions) ; monitoring/s19_rules.yaml (30 règles événement-action)]*

L'inventaire est une comparaison : ce qui est à bord par rapport à ce que la configuration de référence dit devoir y être. La configuration d'EOSAT-1 contient 41 définitions de surveillance et 30 règles événement-action ; l'annexe B les liste. Une règle manquante ou désactivée découverte maintenant est une erreur de configuration ; découverte après une panne, c'est une fiche d'anomalie avec une cause.

L'essai fonctionnel est choisi pour être instructif et réversible. Un niveau de délestage commandé se verrouille et coupe les charges dans l'ordre fixé (d'abord la charge utile, puis le refroidisseur, puis l'émetteur en bande S), et la commande du niveau zéro lève le verrou sans réalimenter quoi que ce soit. L'essai confirme que chaque niveau coupe ce qu'il doit et rend compte de ce qu'il doit, et la fiche se termine avec le verrou levé et chaque ligne dans son état d'entrée. Lever le verrou et réalimenter les charges sont deux étapes distinctes par conception : une protection qui réalimenterait d'elle-même les charges lorsque le sol la lève annulerait la protection avant que quiconque ait vérifié pourquoi elle s'est déclenchée.

Deux règles de la table de protection restent désarmées jusqu'à la déclaration de la phase 6 à la fin de la mise en service (chapitre 12, §12.1.2). La fiche les relève et les laisse désarmées ; c'est la déclaration qui les arme.

{{card COM-008}}

---

## 15.4 Mise en service de la charge utile

### 15.4.1 Mise sous tension de la charge utile (COM-009)

La charge utile est mise sous tension pour la première fois en orbite : la ligne est alimentée, la charge utile est commandée en attente, sa consommation est comparée au bilan, l'état de son électronique et l'interface de données sont vérifiés, et la température du plan focal est enregistrée avant le démarrage du refroidisseur. La charge utile est ensuite maintenue en attente pour sa stabilisation thermique.

Les conditions préalables sont des conditions de puissance : plateforme entièrement mise en service, attitude tenue en mode nominal, état de charge supérieur à 75 % et production supérieure à 40 W. Le mode attente ajoute environ 2,4 W ; le refroidisseur de 15 W suit sur la fiche suivante. Faire passer l'alimentation et les données d'abord, le refroidissement ensuite, fait qu'une panne de charge utile découverte ici l'est avec une charge minimale sur le bus.

*[Source : procédure COM-009 ; subsystems/eps.yaml payload_standby_power_w, fpa_cooler_power_w]*

{{card COM-009}}

### 15.4.2 Refroidisseur du plan focal (COM-010)

Le refroidisseur amène le détecteur de son équilibre non refroidi à la consigne de fonctionnement, −15 °C, et l'y maintient dans une bande de ±1,5 °C. La fiche enregistre la température initiale, démarre le refroidisseur, contrôle sa consommation, suit les cinq premières minutes de refroidissement puis la stabilisation, confirme que la consigne est atteinte et stable, et suit la température pendant une éclipse si l'une d'elles tombe dans la fenêtre. La charge utile se déclare prête quand le plan focal est à la consigne ; le refroidisseur l'atteint en six minutes et demie environ depuis l'état non refroidi, puis se stabilise.

Le refroidisseur est la plus grosse charge commutable d'EOSAT-1, et en exploitation courante il ne fonctionne que pour préparer une prise de vue et pendant celle-ci. Cette fiche le laisse en marche pour la première lumière, qui suit immédiatement ; une commande ultérieure de passage en attente le coupe à nouveau.

*[Source : conditions préalables des procédures COM-010 et COM-011 (consigne et bande ; délai de disponibilité) ; subsystems/eps.yaml fpa_cooler_power_w]*

{{card COM-010}}

### 15.4.3 Première lumière (COM-012)

La première lumière est le jalon de la mise en service, et la fiche la traite comme un essai de toute la chaîne image plutôt que comme une photographie. Elle fait passer le contrôle d'attitude en pointage fin et compare l'erreur de pointage totale au seuil d'acquisition de 0,05° ; confirme que le plan focal est à sa consigne et que la charge utile est prête ; commande le mode imagerie et déclenche l'acquisition au-dessus d'un site connu ; confirme l'écriture de l'image en mémoire ; ramène la charge utile en attente ; transmet le produit au sol au débit haut par un transfert de gros volume de données ; et l'évalue.

Chaque maillon de la chaîne dont dépendront les prises de vue de routine est sollicité : pointage, aptitude thermique, acquisition, stockage, catalogue, liaison descendante haut débit et somme de contrôle au sol. La scène est choisie pour être facile à évaluer : un site dont l'aspect est bien connu, comme les sites désertiques et de lacs asséchés utilisés internationalement pour l'étalonnage, parmi lesquels Libya-4 et Railroad Valley Playa. La fiche se termine avec le débit haut libéré, la charge utile en attente refroidisseur éteint et le contrôle d'attitude revenu en mode nominal, si bien que la première lumière ne laisse aucune condition ouverte.

*[Source : procédure COM-012 ; USGS EROS, Calibration/Validation Test Sites]*

{{card COM-012}}

### 15.4.4 Étalonnage de la charge utile (COM-011)

La chaîne étant démontrée, la fiche d'étalonnage caractérise le détecteur. Elle ferme l'obturateur et acquiert une série d'images d'obscurité, qui mesurent le signal d'obscurité et le bruit spatial fixe du détecteur à la température de fonctionnement ; acquiert une série d'images de champ plat avec la lampe de bord ; ouvre l'obturateur ; puis, au-dessus d'un site d'étalonnage, acquiert deux images avec des temps d'intégration différents, qui contrôlent la linéarité du détecteur et le recalage entre bandes. Elle ramène la charge utile en attente, rétablit le temps d'intégration nominal et confirme que les produits sont stockés pour un vidage.

La fiche illustre un schéma à reconnaître : elle modifie plusieurs réglages (obturateur, lampe, temps d'intégration, mode), et son état final liste chacun d'eux restauré. Une fiche d'étalonnage qui laisse l'obturateur fermé ou la lampe allumée produit une première image de routine très uniforme.

Le traitement des données d'étalonnage se fait au sol, entre les passages, et ses résultats (la carte du signal d'obscurité, le champ plat, les coefficients radiométriques) entrent dans la chaîne de traitement sol et font partie des valeurs de référence de la charge utile.

{{card COM-011}}

---

## 15.5 Clore la mise en service

### 15.5.1 La fiche de clôture (COM-013)

La fiche de clôture ne met rien en service. Elle relit l'ensemble du satellite (attitude, plateforme et charge utile) et compare chaque valeur à l'état de sortie déclaré par la fiche qui l'a fixée. Quand toutes les relectures concordent, le directeur de vol interroge chaque poste et, si tous donnent GO, la fiche envoie la déclaration de la phase 6.

La déclaration est l'unique transition commandée qui fait d'EOSAT-1 un satellite opérationnel. Elle déverrouille le mode satellite nominal dérivé, arme les deux règles de protection conditionnées par la phase et autorise l'armement de la propulsion (chapitre 12, §12.1.2). La relecture consolidée existe à cause de ces effets : une règle armée sur un satellite qui ne la satisfait pas se déclenchera, et la relecture est le dernier contrôle que le satellite est dans l'état attendu par les règles. La fiche passe ensuite en attente et passe la main au premier passage de routine (NOM-001).

{{card COM-013}}

### 15.5.2 Le rapport de mise en service

L'ECSS-E-ST-70C demande un rapport de mise en service à la fin de la mise en service en orbite, et la revue qui clôt la phase se tient sur cette base : la revue des résultats de mise en service dans l'ECSS-M-ST-10C, la revue de qualification en vol dans l'ECSS-E-ST-70C. Pour une petite mission, le rapport est court, mais il doit contenir les éléments du tableau 15.2.

*[Source : ECSS-E-ST-70C, clause 5.8.2.4 c et Table 7-5 ; ECSS-M-ST-10C Rev.1, §4.4]*

**Tableau 15.2** — Contenu d'un rapport de mise en service.

| Section | Contenu | Utilisé ensuite par |
|---|---|---|
| Synthèse | Dates de la phase ; fiches exécutées ; résultat global ; déclaration de la phase 6 | La revue de mise en service |
| Par équipement | Chaque contrôle : la fiche, la date, le résultat, les valeurs mesurées, la comparaison avec la prévision et l'essai au sol | Enquêtes sur anomalie ; l'équipe de conception |
| Valeurs de référence | Valeurs de référence avec leurs conditions (angle solaire, température, mode, station, élévation) | Suivi des tendances (chapitre 11) ; contrôle de cohérence de la liaison et calculs de puissance (chapitre 16) |
| Étalonnages | Modifications des courbes d'étalonnage et des coefficients de la charge utile | La base de données de mission (chapitre 6) ; traitement sol |
| Configuration | Inventaire et version de la protection contre les pannes ; modifications de limites ; configuration de la télémesure de servitude ; versions logicielles | Gestion de configuration (chapitre 7, §7.6) |
| Écarts | Équipements hors spécification ; dégradations acceptées ; solutions de contournement | Contraintes de planification ; modifications de procédures |
| Points ouverts | Anomalies non closes, avec responsables et dates | La commission d'examen des anomalies (chapitre 11, §11.6) |
| Enseignements | Ce que le plan de mise en service a mal prévu ; changements pour la mission suivante | Retour d'expérience (chapitre 11, §11.7) |

Les valeurs de référence sont le produit le plus durable du rapport. Elles doivent être enregistrées avec leurs conditions, car une valeur sans ses conditions ne peut pas être comparée plus tard : un courant de roue à une vitesse inconnue, un courant de générateur à un angle solaire inconnu, une marge à une élévation inconnue. Le chapitre 11, §11.3.3, explique pourquoi les tendances se lisent par rapport aux valeurs de référence plutôt que par rapport aux limites.

### 15.5.3 Quand la mise en service révèle un problème

La mise en service existe pour trouver des problèmes, et elle en trouve habituellement. Un équipement qui ne satisfait pas à sa spécification laisse à l'équipe quatre options, entre lesquelles la revue de mise en service tranche.

- **Accepter l'équipement tel quel.** Si l'écart n'affecte pas la mission, l'enregistrer, ajuster la valeur de référence et les limites, et continuer.
- **Accepter une configuration dégradée.** La conception d'EOSAT-1 permet le pointage fin sur trois roues : trois roues quelconques parmi les quatre de la pyramide peuvent encore contrôler les trois axes, et sur le simulateur le pointage fin sur trois roues tient environ 0,019°, contre environ 0,021° sur quatre. Ce qui est perdu, c'est la redondance et la capacité de gérer les vitesses des roues dans la direction de réserve, si bien que la gigue à court terme est plus forte. Le contrôle d'attitude signale le mode comme dégradé et autorise quand même la prise de vue : avec trois roues, le satellite reste opérationnel.
- **Contourner le problème.** Modifier une procédure, une règle de planification ou une limite pour que les opérations évitent le problème, par exemple en programmant les acquisitions hors d'une fenêtre d'éblouissement du senseur stellaire.
- **Répéter ou reporter.** Répéter le contrôle après une modification, ou reporter la mise en service de l'équipement et déclarer le satellite opérationnel sans lui, si la mission peut commencer sans lui.

*[Source : subsystems/aocs.yaml (note sur le pointage fin sur trois roues)]*

Quelle que soit la décision, elle est consignée dans le rapport et dans le système de suivi des anomalies, et elle se répercute dans les fiches. Un écart accepté à la mise en service et non reporté dans les procédures surprendra l'équipe de routine.

---

## 15.6 Contingences pendant la mise en service

Les fiches de mise en service sollicitent des équipements pour la première fois, et chacune présente des modes de défaillance qui renvoient l'équipe vers une fiche de contingence (chapitre 18). Le tableau 15.3 liste les plus probables.

**Tableau 15.3** — Défaillances probables pendant la mise en service et fiche de réponse.

| Pendant | Défaillance | Fiche |
|---|---|---|
| COM-004 | Une roue ne suit pas sa consigne de vitesse, se bloque ou surchauffe | CTG-007 |
| COM-003 | Le senseur stellaire n'accroche pas, ou un gyromètre se comporte mal | CTG-008 ; CTG-029 ; CTG-025 |
| COM-005 | Le contrôle d'attitude retombe dans son mode survie pendant une transition | CTG-002 |
| COM-006 | La liaison se dégrade sur un palier ou sur le transpondeur redondant | CTG-014 ; CTG-003 |
| COM-007 | L'ordinateur ne revient pas de son mode survie, ou redémarre | CTG-010 ; CTG-021 |
| COM-008 | Un niveau de délestage ne se lève pas, ou une règle se déclenche pendant l'essai | CTG-023 ; CTG-001 |
| COM-009 à COM-011 | La charge utile signale une panne, le refroidisseur n'atteint pas sa consigne, ou le plan focal surchauffe | CTG-006 ; CTG-004 |
| Toutes | Une télécommande est refusée | CTG-030 |

*[Source : procedure_index.yaml]*

Une télécommande refusée mérite une mention particulière en mise en service, car de nombreuses commandes sont envoyées pour la première fois en orbite. EOSAT-1 refuse une commande par un rapport d'échec qui en donne la raison (condition non remplie, verrouillage, paramètre hors plage), et la fiche de rejet de télécommande (CTG-030) commence par lire cette raison. La plupart des refus en mise en service sont le satellite qui se protège à juste titre d'une commande envoyée dans le désordre, et la bonne réponse est de trouver quelle condition préalable a été manquée plutôt que de renvoyer la commande.

---

## Synthèse

| Thème | Point clé |
|---|---|
| Objet | Équipements vérifiés, valeurs de référence et configuration de vol ; close par le rapport de mise en service et la déclaration de la phase 6 |
| Rythme | Volontairement lent : fenêtres d'observation d'orbites entières, plusieurs stations, survols d'étalonnage ; deux à quatre semaines pour EOSAT-1 |
| Ordre | Alimentation et thermique ; roues, puis étalonnage des capteurs, puis modes ; liaison ; ordinateur ; protection contre les pannes ; charge utile (alimentation, refroidisseur, première lumière, étalonnage) ; clôture |
| Ordre hors numérotation | COM-004 avant COM-003 (l'étalonnage exige la stabilité apportée par les roues) ; COM-012 avant COM-011 (démontrer la chaîne avant de l'étalonner) |
| Étapes perturbatrices | Basculement sur le transpondeur redondant, passage de l'ordinateur en mode survie, essai du verrou de délestage : faits pendant des passages calmes pour que les chemins soient démontrés avant d'être nécessaires |
| Étapes irréversibles | Déploiement de l'antenne (conditionne le palier haut) |
| Charge utile | Alimentation et données d'abord, refroidisseur ensuite ; la première lumière teste toute la chaîne ; l'étalonnage restaure chaque réglage modifié |
| Clôture | Relecture consolidée par rapport à l'état de sortie de chaque fiche ; tour de table ; la phase 6 arme les dernières protections et autorise la propulsion |
| Problèmes | Accepter, accepter dégradé, contourner, ou répéter et reporter ; consigner la décision et modifier les fiches |

---

## Exercices

1. **Ordre.** Une équipe propose d'exécuter COM-003 avant COM-004 « pour étalonner les gyromètres pendant que le satellite est calme dans le maintien solaire ». À l'aide des conditions préalables des deux fiches, expliquez pourquoi la proposition échoue, et ce que montrerait la vérification de l'étalonnage des gyromètres si on la tentait.

2. **Essais perturbateurs.** Pour le basculement de transpondeur de COM-006 et le passage en mode survie de COM-007, indiquez (a) ce qui pourrait mal tourner, (b) pourquoi l'essai vaut quand même d'être fait en mise en service, et (c) ce que vous exigeriez du passage pendant lequel il est fait.

3. **Valeurs de référence.** Rédigez l'enregistrement de référence d'une roue de réaction d'EOSAT-1 après COM-004 tel qu'il devrait figurer dans le rapport de mise en service : les grandeurs, les conditions dans lesquelles chacune a été mesurée, et pourquoi chaque condition compte pour le suivi ultérieur des tendances.

4. **La première lumière avant l'étalonnage.** Donnez deux raisons d'exécuter la première lumière avant l'étalonnage de la charge utile, et un argument en faveur de l'ordre inverse. Lequel choisiriez-vous pour une charge utile dont le détecteur a un signal d'obscurité connu pour être élevé et variable ?

5. **Verrou de délestage.** Expliquez pourquoi la commande du niveau zéro lève le verrou de délestage d'EOSAT-1 sans réalimenter les charges. Rédigez les deux étapes d'une fiche de reprise qui réalimente la charge utile après un délestage verrouillé, avec la vérification de chacune.

6. **La relecture de clôture.** La relecture de COM-013 trouve le contrôle d'attitude en mode nominal, mais avec le mode commandé non verrouillé. Quel est le risque de déclarer quand même la phase 6 ? Quelle fiche antérieure aurait dû le verrouiller, et que feriez-vous ?

7. **Acceptation en mode dégradé.** Pendant COM-004, la roue 3 présente un couple de frottement double de celui des autres, mais suit ses commandes. Listez les informations que vous soumettriez à la revue de mise en service, les options du §15.5.3, et les modifications de procédures et de limites qu'implique chaque option.

8. **Rapport.** Rédigez les sections « Écarts » et « Points ouverts » d'un rapport de mise en service pour un satellite dont l'image de première lumière était bonne, mais dont le second transpondeur a présenté une marge de liaison inférieure de 6 dB à celle du premier à toutes les élévations.

---

## Références

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clauses 5.8.2.2, 5.8.2.4 et 7.6 (Table 7-5). [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev.1), ECSS Secretariat, ESA-ESTEC, 6 March 2009, §4.4. [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
3. U.S. Geological Survey, Earth Resources Observation and Science (EROS) Center, « Calibration/Validation Test Sites » (page web). [https://www.usgs.gov/centers/eros/calibrationvalidation-test-sites](https://www.usgs.gov/centers/eros/calibrationvalidation-test-sites)
4. Newland, F., *Concurrent Spacecraft Design*, manuel ouvert (CC BY 4.0), 2027, chapitres 14 et 18.
