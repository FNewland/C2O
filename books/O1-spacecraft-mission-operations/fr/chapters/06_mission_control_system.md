# Chapitre 6 — Le système de contrôle de mission : télémesure, limites, alarmes et commande

> **Prérequis conseillés.** ECSS-E-ST-70-41C (*Telemetry and telecommand packet utilization*) ; ECSS-E-ST-70-31C (*Monitoring and control data definition*) ; CCSDS 660.0-B-2 (*XML Telemetric and Command Exchange*, XTCE, version 1.2) ; NUREG-0700, révision 3 (*Human-System Interface Design Review Guidelines*), œuvre du gouvernement des États-Unis dont les chapitres sur les alarmes et les affichages se transposent bien aux opérations spatiales. Ce chapitre s'appuie sur les paquets, les services et le cycle de vie des télécommandes du chapitre 3, ainsi que sur les postes et l'autorité du chapitre 4. Les procédures et les outils qui les exécutent suivent au chapitre 7, l'archive et l'analyse des tendances au chapitre 11.

Le système de contrôle de mission (MCS) est la seule fenêtre de l'opérateur sur le satellite. Tout ce que la salle sait du satellite arrive par lui, et tout ce que la salle fait au satellite passe par lui. Au-delà du traitement des données, le MCS a donc deux devoirs. Il doit montrer ce que sait le sol, l'âge de cette connaissance et son degré de certitude, et rien d'autre. Il doit aussi rendre la bonne commande facile à envoyer, la mauvaise difficile à envoyer, et le sort de chaque commande visible. Ce chapitre suit la télémesure à travers le MCS, de la station à l'écran, décrit la base de données qui indique au MCS la signification de chaque bit, présente les types de vues et les principes qui les rendent lisibles sous pression, explique les limites, la péremption et les alarmes, puis suit une télécommande depuis la pile de commandes jusqu'à sa vérification à bord, y compris les commandes en deux temps réservées aux actions critiques. Il se termine par un panorama des outils de contrôle de mission ouverts qu'une petite mission peut utiliser. L'exemple suivi est le MCS ouvert d'EOSAT-1 ; l'annexe C décrit son interface utilisateur.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Suivre un paquet de télémesure à travers les étapes de la chaîne de traitement d'un MCS, de la trame à l'archive et à l'affichage, et indiquer ce que vérifie chaque étape et comment sa défaillance se manifeste à l'opérateur
2. Décrire le contenu de la base de données des paramètres et des commandes d'une mission, expliquer pourquoi elle doit être une source unique et maîtrisée, et identifier les documents du Comité consultatif pour les systèmes de données spatiales (CCSDS) et de l'Object Management Group (OMG) qui définissent XTCE
3. Choisir des types de vue pour une question opérationnelle et évaluer une vue au regard des principes de conception du §6.5
4. Expliquer les limites sol, les surveillances bord, les conditions de validité et la péremption, et calculer les seuils de fraîcheur d'un paramètre à partir de la cadence de sa télémesure de servitude
5. Décrire les quatre états du cycle de vie d'une alarme et les règles d'acquittement, et remonter d'une alarme à la fiche qui y répond
6. Décrire les piles de commandes, les étapes de vérification des télécommandes et la commande critique en deux temps, et comparer les outils de contrôle de mission ouverts par catégorie et par licence

Les produits logiciels sont cités dans ce chapitre à titre d'exemples, sans aucune recommandation.

---

## 6.1 Ce que fait un système de contrôle de mission

Le chapitre consacré au segment sol de *Conception concourante d'engins spatiaux* (chapitre 17) range le MCS parmi les éléments qu'un concepteur dimensionne et choisit. Du côté de l'opérateur, le MCS remplit neuf fonctions, résumées dans le tableau 6.1.

**Tableau 6.1** — Fonctions d'un système de contrôle de mission, vues de la console.

| Fonction | Ce qu'elle fait pour l'opérateur | Chapitre |
|---|---|---|
| Acquisition et traitement de la télémesure | Reçoit les trames des stations, extrait les paquets, décode les paramètres, les étalonne et les horodate | §6.2 |
| Base de données | Contient la définition de chaque paramètre, paquet, commande, événement et limite | §6.3 |
| Affichage | Présente les paramètres sous forme de tableaux, d'images, de vues d'ensemble et de courbes | §6.4, §6.5 |
| Surveillance | Vérifie les paramètres par rapport aux limites, à la validité et à la fraîcheur ; lève des alarmes | §6.6, §6.7 |
| Commande | Construit les télécommandes à partir de la base de données, vérifie l'autorité et les arguments, les empile et les libère | §6.8 |
| Vérification | Associe les rapports de vérification de bord aux commandes envoyées et montre la progression de chaque commande | §6.8 |
| Exécution des procédures | Déroule les fiches étape par étape, avec contrôles de télémesure et attentes | Chapitre 7 |
| Archivage et restitution | Stocke chaque paquet, paramètre, événement, alarme et commande pour analyse ultérieure | Chapitre 11 |
| Journalisation et interfaces | Consigne les actions des opérateurs ; échange des données avec la planification, la dynamique du vol et les stations | Chapitres 5, 8, 9, 10 |

Pour EOSAT-1, l'ampleur de la tâche est fixée par sa base de données : 458 paramètres de télémesure, portés par 11 structures de rapport de servitude ; 220 définitions de télécommandes ; 49 plages de limites sol vérifiées par le MCS ; 41 définitions de surveillance bord et 30 règles événement-action à bord du satellite ; et les 73 fiches du jeu de procédures. Une mission plus grande compte dix ou cent fois plus de paramètres, mais les fonctions sont les mêmes.

### 6.1.1 Le MCS ne montre que ce que sait le sol

Tout ce qui suit repose sur un principe : le MCS ne peut montrer que ce que sait le segment sol, et il doit indiquer de quel type de connaissance relève chaque valeur.

Certaines valeurs sont **mesurées à bord** et transmises au sol : la tension de la batterie, l'erreur d'attitude. D'autres sont **mesurées au sol** : la puissance du signal reçu à la station, le taux d'erreur binaire du démodulateur sol. D'autres encore sont **calculées au sol** à partir des prévisions d'orbite : le temps jusqu'à la prochaine acquisition du signal (AOS), le fait que le satellite soit ou non en éclipse. D'autres enfin sont des **prévisions** : l'état de charge attendu à la sortie d'éclipse. Chaque type a ses propres modes de défaillance, et un opérateur qui prend une prévision pour une mesure, ou une mesure périmée pour une mesure actuelle, prendra la mauvaise décision.

Un simulateur rend ce principe facile à enfreindre, car le simulateur connaît la vérité : l'attitude réelle, la panne injectée, le fait que l'émetteur du satellite soit réellement allumé. Rien de tout cela ne doit apparaître sur la console d'un opérateur. Le MCS d'EOSAT-1 a été audité spécifiquement pour traquer de telles fuites : les valeurs tirées de l'état interne du simulateur plutôt que de la télémesure ont été retirées des vues opérateur, et une vue radio qui montrait l'émetteur du satellite comme « en émission » a été remplacée par l'indication de la détection ou non d'une porteuse, seule chose qu'une vraie station peut savoir. Dans une vraie mission, la règle s'applique sous une forme plus subtile : la vue opérateur montre la valeur transmise et son âge, et la valeur que l'on s'attend à voir n'y a pas sa place.

---

## 6.2 La chaîne de traitement de la télémesure

La figure 6.1 montre les étapes que traverse la télémesure entre la station et l'écran ou l'archive. Chaque étape vérifie quelque chose, et chacune peut défaillir d'une manière que l'opérateur perçoit comme un symptôme sur une vue. Un opérateur qui connaît la chaîne sait distinguer une panne sol d'une panne du satellite.

![Figure 6.1](figures/out/fig_b2_06_1_tm_chain.png)

**Figure 6.1** — La chaîne de traitement de la télémesure d'un système de contrôle de mission : des trames de la station à l'extraction des paquets, à l'identification, à la décommutation, à l'étalonnage, à la validité et aux paramètres dérivés, au contrôle des limites et aux alarmes, jusqu'aux vues et à l'archive, avec le chemin distinct de la télémesure relue (enregistrée), qui est archivée et analysée mais ne lève ni n'efface jamais une alarme en direct.

<!-- FIG: Left-to-right pipeline with boxes: Station (frames, ground receive time) -> Frame processing (sync, decoding, virtual channel; real-time VC vs playback VC) -> Packet extraction -> Packet identification (APID, service/subtype, report structure) -> Decommutation (raw values) -> Calibration (engineering values, units, states) -> Validity & derived parameters (valid/invalid; ground-derived with reason) -> Monitoring (ground limits, staleness; on-board monitor reports and event reports become alarms) -> Displays. Branches: every stage feeds the Archive; playback VC branch bypasses the live alarm box (dashed, labelled "archived and analysed; never raises or clears a live alarm"). Under each box a one-line "symptom if this stage fails" label (e.g. "no frames: link or station"; "unknown packet: database mismatch"; "wrong value: calibration error"). Source: §6.2; sim smo-mcs alarm_state.py docstring; Chapter 3. -->

### 6.2.1 De la station au paquet

La station sol démodule le signal, synchronise et décode les trames de transfert, puis les transmet au MCS, généralement par une liaison réseau. La couche trame relève de la liaison physique et est traitée dans *Signals from Orbit* (« Les signaux venus de l’orbite ») ; pour l'opérateur, elle compte de trois façons.

- **État de verrouillage.** La station signale le verrouillage de la porteuse, la synchronisation bit et la synchronisation trame, dans cet ordre. Un passage avec porteuse mais sans trames est un problème différent d'un passage sans porteuse (chapitre 10).
- **Canaux virtuels.** La télémesure temps réel et la télémesure enregistrée relue circulent généralement sur des canaux virtuels différents, ce qui permet au MCS de distinguer « maintenant » de « plus tôt ». La distinction compte pour les alarmes (§6.7.4).
- **Horodatage.** Chaque paquet porte le temps bord auquel il a été produit ; la station horodate chaque trame avec son heure de réception sol. Le MCS conserve les deux. Le chapitre 3 explique comment le temps bord est corrélé au temps sol ; une vue qui ne montre que l'heure de réception sol fera paraître actuelles des données relues.

### 6.2.2 Identification et décommutation

Chaque paquet est identifié par son identifiant de processus applicatif (APID), son type et son sous-type de service de la norme d'utilisation des paquets (PUS) et, pour la servitude, sa structure de rapport. La base de données indique quels paramètres porte une structure, dans quel ordre et avec quel codage. La décommutation extrait les valeurs brutes. Si la base de données et le logiciel de vol divergent sur une structure (un paramètre ajouté à bord mais pas au sol, ou un ordre modifié), chaque paramètre situé après la modification est mal décodé, et l'opérateur voit d'un coup tout un rapport de valeurs invraisemblables. Un paquet totalement inconnu de la base de données est compté et consigné comme inconnu ; un nombre croissant de paquets inconnus après une mise à jour du logiciel de vol est un problème de base de données jusqu'à preuve du contraire.

### 6.2.3 Étalonnage

Les valeurs brutes sont converties en valeurs physiques par l'étalonnage. L'étalonnage le plus simple est un facteur d'échelle : dans le rapport de servitude puissance d'EOSAT-1, la tension de la batterie est codée sur un entier non signé de 16 bits multiplié par 100, si bien qu'une valeur brute de 2952 correspond à 29,52 V et que la résolution est de 0,01 V. D'autres étalonnages sont des polynômes, des tables d'interpolation ou des énumérations, qui transforment un nombre en nom d'état : le mode du système de contrôle d'attitude et d'orbite (SCAO) est transmis sous forme d'un code de 0 à 9, que la base de données transforme en noms allant de OFF à INERTIAL en passant par SAFE_BOOT, DETUMBLE, COARSE_SUN, NOMINAL, FINE_POINT, SLEW, DESAT et ECLIPSE.

Les erreurs d'étalonnage sont dangereuses parce qu'elles produisent des nombres vraisemblables. Une température étalonnée avec la mauvaise table peut afficher 22 °C alors que l'équipement est à 40 °C ; rien sur la vue ne semble anormal. La parade consiste à vérifier les étalonnages sur des états connus pendant l'intégration et la mise en service (chapitre 15), et à garder la valeur brute disponible à la demande pour tout paramètre.

### 6.2.4 Validité et paramètres dérivés

Toutes les valeurs n'ont pas de sens en permanence. Une limite de température du plan focal ne signifie rien tant que la charge utile est éteinte et le refroidisseur au repos ; une erreur d'attitude n'a pas le même sens dans un mode grossier de pointage solaire que dans un maintien fin contrôlé par les roues. La base de données associe donc des **conditions de validité** aux paramètres ou à leurs limites : la valeur, ou le contrôle de sa limite, n'est valide que tant qu'un autre paramètre a une valeur donnée (§6.6.4).

Le MCS calcule aussi des **paramètres dérivés** au sol. À partir de sa propre propagation d'orbite, le sol d'EOSAT-1 calcule la station actuellement en visibilité, le temps jusqu'au prochain AOS et le fait que le satellite soit ou non en contact ; il calcule un second bloc de prévisions à partir de l'archive et de l'orbite : l'état de charge prévu à la sortie d'éclipse, le temps restant avant que l'état de charge atteigne sa limite jaune à la pente actuelle, le temps restant avant que les mémoires de bord soient pleines, la capacité de données du passage en cours ou du suivant et le fait que l'arriéré y tienne ou non. Chaque valeur dérivée porte un indicateur de validité et une raison. Lorsque les entrées manquent (pas encore d'historique, pas de télémesure, pas de tendance vers le seuil), la valeur est marquée invalide avec la raison et n'est jamais remplie par un nombre fabriqué. Une prévision qui indique « non disponible : batterie pas en décharge » est utile ; une prévision qui affiche sans avertissement un nombre calculé à partir de rien est un danger.

### 6.2.5 Surveillance, événements et vérification

Une fois étalonnés, les paramètres sont vérifiés par rapport aux limites sol et aux règles de fraîcheur (§6.6). En parallèle, trois types de rapports de bord entrent dans la chaîne :

- les **rapports d'événement** (service PUS 5), qui annoncent quelque chose qui s'est produit à bord : une entrée en éclipse, un niveau de délestage, un changement de mode, un redémarrage ;
- les **rapports de surveillance bord** (service 12), qui indiquent qu'une surveillance bord a vu un paramètre franchir une limite, ou y revenir ; et
- les **rapports de vérification** (service 1), qui indiquent jusqu'où une télécommande a progressé (§6.8.3).

Les événements et les rapports de surveillance peuvent lever des alarmes (§6.7) ; les rapports de vérification sont associés aux commandes envoyées et mettent à jour leur état.

### 6.2.6 Archivage et distribution

Chaque paquet, paramètre décodé, événement, alarme et commande entre dans l'archive avec ses temps bord et sol. C'est l'archive qui rend possibles l'analyse des tendances, l'enquête sur les anomalies et l'établissement de rapports (chapitre 11). Les valeurs en direct sont distribuées aux consoles, chacune recevant les paramètres dont ses vues ont besoin.

Le tableau 6.2 résume la chaîne étape par étape.

**Tableau 6.2** — Étapes de la chaîne de traitement de la télémesure : ce que vérifie chacune et le symptôme que voit l'opérateur quand elle défaille.

| Étape | Vérifie | Symptôme de défaillance |
|---|---|---|
| Station et traitement des trames | Verrouillage porteuse, bit et trame ; décodage ; canal virtuel | Aucune télémesure, ou erreurs de trame ; la station signale des problèmes de verrouillage |
| Extraction et identification des paquets | Structure du paquet, APID, service et sous-type, structure de rapport | Nombre de paquets inconnus en hausse ; un rapport manquant alors que les autres arrivent |
| Décommutation | Disposition de la structure par rapport à la base de données | Tout un rapport de valeurs invraisemblables après une modification du logiciel ou de la base de données |
| Étalonnage | Conversion en valeurs physiques et en états | Une valeur vraisemblable mais fausse ; désaccord avec un paramètre apparenté |
| Validité et dérivation | Applicabilité d'une valeur ou d'une limite ; prévisions sol | Limites « non vérifiées » ; prévisions marquées invalides avec une raison |
| Surveillance | Limites sol ; fraîcheur ; événements et rapports de surveillance bord | Alarmes ; indications périmées ou dégradées |
| Vérification | Association des rapports du service 1 aux commandes | Commandes bloquées à « envoyée » ou « acceptée » ; codes d'échec |
| Archive | Stockage avec temps bord et temps sol | Trous dans les tendances ; données relues dans le désordre |

---

## 6.3 La base de données des paramètres et des commandes

La base de données est le dictionnaire du MCS. Elle indique ce que signifie chaque bit de télémesure et comment chaque télécommande est construite. C'est aussi l'élément le plus sous-estimé de la préparation des opérations : les équipes d'exploitation des satellites emploient des personnes dont tout le travail consiste à la tenir à jour. L'Agence spatiale européenne (ESA), par exemple, compte parmi le personnel de son contrôle de mission des analystes satellite qui tiennent à jour la base de données décrivant toutes les données de télémesure et de télécommande (chapitre 4, §4.2.2).

### 6.3.1 Ce que contient la base de données

Une base de données satellite décrit cinq types d'objets.

- **Paramètres** : nom, description, sous-système, type de données et codage, étalonnage, unités, limites, condition de validité et rapports qui le portent.
- **Paquets et structures de rapport** : quels paramètres porte chaque structure de servitude, dans quel ordre, et à quelle fréquence elle est produite.
- **Télécommandes** : nom, service et sous-type, arguments avec leurs types, unités, plages et valeurs par défaut, criticité, et télémesure montrant que la commande a pris effet.
- **Événements** : identifiant, nom, gravité et sous-système de chaque rapport d'événement.
- **Surveillance et automatismes** : les surveillances bord et les règles événement-action que le sol s'attend à trouver chargées.

Le tableau 6.3 présente trois entrées de la base de données d'EOSAT-1, rédigées en toutes lettres.

**Tableau 6.3** — Trois entrées de la base de données d'EOSAT-1, telles qu'un opérateur les lirait.

| Objet | Entrée |
|---|---|
| Paramètre `eps.bus_voltage` | Tension bus, sous-système d'alimentation, volts ; portée par le rapport de servitude puissance toutes les 1 s ; limites sol jaune en dessous de 28,4 V ou au-dessus de 34,0 V, rouge en dessous de 27,7 V ou au-dessus de 34,6 V ; vérifiée à chaque échantillon |
| Paramètre `aocs.mode` | Mode SCAO, sous-système d'attitude, état énuméré 0–9 (OFF, SAFE_BOOT, DETUMBLE, COARSE_SUN, NOMINAL, FINE_POINT, SLEW, DESAT, ECLIPSE, INERTIAL) ; porté par le rapport de servitude attitude toutes les 4 s |
| Télécommande `PROP_SET_BURN` | Gestion des fonctions (service 8, sous-type 1), relevant de la console Propulsion ; arguments : incrément de vitesse de 0,01 à 20 m/s, direction (prograde ou rétrograde), mode de coupure (temporisée ou sur incrément de vitesse), heure de début ; criticité **critique** ; doit précéder l'armement de 300 s au plus ; l'incrément de vitesse commandé est relu dans la télémesure pour vérification |

### 6.3.2 Une source de vérité unique

La même base de données doit servir tous les outils qui touchent à la télémesure ou aux télécommandes : les équipements d'essai utilisés pendant l'intégration, le simulateur opérationnel, le MCS, le système de planification et l'outil de procédures. Si chacun détient sa propre copie, les copies divergent, et la divergence est découverte en vol. ECSS-E-ST-70-31C existe pour cette raison : la norme définit les données de surveillance et de contrôle que les fournisseurs doivent livrer avec leurs produits pour que le client puisse intégrer, tester et exploiter le système [5].

Les pratiques suivantes maintiennent la base de données en accord avec le satellite.

1. **Gestion de configuration.** Chaque modification a un identifiant, une raison et une approbation, et chaque outil enregistre la version de la base de données qu'il utilise. Une modification de la base de données est une modification opérationnelle et elle est revue comme une modification de procédure (chapitre 7).
2. **Validation.** Des contrôles automatiques s'exécutent à chaque modification : chaque paramètre porté par un rapport, les arguments de chaque commande compatibles avec leur codage, chaque limite cohérente avec la plage du paramètre, chaque alarme liée à une fiche qui existe. La configuration d'EOSAT-1 est maintenue cohérente par de tels tests de contrat, qui font échouer la construction lorsque, par exemple, une alarme cite une fiche qui a été renommée.
3. **Échange dans un format normalisé.** Quand la base de données doit passer d'un organisme ou d'un outil à un autre, elle voyage dans un format que les deux parties peuvent lire et valider (§6.3.3).

### 6.3.3 XTCE

L'*XML Telemetric and Command Exchange* (XTCE) est un modèle d'information pour les données de télémesure et de télécommande des satellites, écrit en XML. Il a été développé par l'Object Management Group (OMG) et adopté par le Comité consultatif pour les systèmes de données spatiales (CCSDS) [6]. Son objet, selon la spécification, est de permettre l'échange des définitions de télémesure et de télécommande entre les nombreux organismes et systèmes qui soutiennent une mission tout au long de sa vie [1].

Les documents en vigueur sont :

- CCSDS 660.0-B-2, *XML Telemetric and Command Exchange — Version 1.2*, norme recommandée (Blue Book), février 2020 [1] ;
- CCSDS 660.1-G-2, *XML Telemetric and Command Exchange (XTCE) — Element Description*, rapport d'information (Green Book), août 2021 [2] ;
- CCSDS 660.2-G-2, *XML Telemetric and Command Exchange (XTCE)*, rapport d'information (Green Book), février 2021 [3] ; et
- la spécification de l'OMG elle-même, dont la dernière version formelle est XTCE 1.3, adoptée en juillet 2025 [6].

XTCE décrit les types de paramètres avec leurs codages et leurs étalonnages, les conteneurs (paquets et leurs structures) qui portent les paramètres, les méta-commandes avec leurs arguments, ainsi que les vérificateurs et les alarmes qui leur sont associés. XTCE est un format d'échange et ne prescrit pas la façon dont un MCS stocke sa base de données en interne. Certains produits MCS emploient pour leur propre base de données une terminologie très proche de celle de XTCE [12].

La configuration d'EOSAT-1 peut être exportée en XTCE. Cet export a montré ce qui vaut pour toute mission : une base de données exportée n'est utile que si elle se charge et se décode correctement dans l'outil qui la reçoit ; l'export doit donc être validé avec au moins un consommateur XTCE indépendant dans le cadre des contrôles propres à la base de données.

### 6.3.4 Les erreurs de base de données sont des dangers opérationnels

Une erreur de base de données laisse en général le MCS fonctionner normalement et donne à l'opérateur une information fausse. Les types d'erreurs suivants sont assez courants pour être recherchés à chaque revue de la base de données.

- **Mauvaise liaison.** Une ligne intitulée « marge de liaison » sur une vue d'ensemble est liée au paramètre de température du transpondeur et affiche « 29,4 dB » à côté d'une marge de liaison correcte d'environ 50 dB sur une autre vue. Chacune semble vraisemblable isolément.
- **Une limite sur une valeur commandable.** Une limite basse jaune du plan focal fixée exactement à la consigne la plus froide à laquelle le refroidisseur peut légalement être commandé fait produire une alarme jaune à une commande légale sur environ la moitié des échantillons. Le remède est de déduire la limite de la plage de consigne, avec une marge pour le bruit (§6.6.3).
- **Deux sources pour un même fait.** Une plage de température définie en plusieurs endroits, par plusieurs personnes, finira tôt ou tard par se contredire. Une définition unique, dont les autres sont déduites, l'évite.

Les erreurs de ce type sont généralement découvertes par un opérateur qui remarque une incohérence. Une revue de la base de données avant le lancement, au cours de laquelle des opérateurs confrontent les vues aux définitions, les découvre plus tôt.

---

## 6.4 Les vues

### 6.4.1 Types de vues

Les MCS de satellites utilisent un petit nombre de types de vues. Chacun répond à une question différente, et une bonne console les combine.

**Tableau 6.4** — Types de vues, question à laquelle répond chacun, forces et faiblesses.

| Type | Répond à | Force | Faiblesse |
|---|---|---|---|
| Alphanumérique (tableau de paramètres) | « Quelle est exactement la valeur, son unité, son état de limite et son âge ? » | Précise ; complète ; facile à générer à partir de la base de données | Lente à parcourir ; ne dit rien des relations |
| Imagée ou schématique (p. ex. flux de puissance, zones thermiques, attitude) | « Comment les éléments sont-ils reliés, et où est le problème ? » | Montre la structure et les flux ; un écart se voit à la forme, sans qu'il faille lire un nombre | Doit être conçue pour chaque sous-système ; masque les valeurs précises sauf à la demande |
| Synoptique d'ensemble | « Tout le satellite va-t-il bien, d'un seul coup d'œil ? » | Tout le périmètre de responsabilité à la fois ; dirige l'attention vers le bon sous-système | Peu détaillée par conception |
| Courbe (série temporelle, x–y) | « Comment cela évolue-t-il, et à quelle vitesse ? » | Tendances, vitesses de variation, périodicité (cycles d'éclipse, vitesses des roues) | Exige un historique ; le choix des échelles peut tromper |
| Liste des événements et des alarmes | « Que s'est-il passé, et qu'est-ce que personne n'a regardé ? » | Chronologie ; état d'acquittement | Déborde lors d'une anomalie ; exige un filtrage |
| Historique des commandes et des vérifications | « Qu'avons-nous envoyé, et cela a-t-il fonctionné ? » | Étape et résultat de chaque commande | Détaillé, sans vue d'ensemble |
| Spécialisée (trace au sol, carte du ciel du passage, planning des contacts) | « Où est-il, et quand pouvons-nous lui parler ? » | Géométrie d'un coup d'œil | Donne une prévision ; aucune mesure |

Le MCS d'EOSAT-1 construit ses vues configurées à partir de cinq types de widgets (jauges, voyants d'état, tableaux de valeurs, courbes et journaux d'événements) et y ajoute des vues imagées (un schéma de flux de puissance, une vue d'attitude, une vue d'ensemble du satellite, une trace au sol et une carte du ciel du passage) partagées avec les outils de conception de la même suite logicielle, afin qu'une image ait le même aspect et le même comportement en conception et en exploitation.

![Figure 6.2](figures/out/fig_b2_06_2_mcs_displays.png)

**Figure 6.2** — Quatre types de vues du MCS ouvert d'EOSAT-1 : a) la vue d'ensemble du satellite, où les sous-systèmes sont dessinés en gris lorsqu'ils sont nominaux et colorés seulement là où l'attention est requise ; b) le schéma de flux de puissance, montrant les générateurs, la batterie, le bus et les charges avec le flux d'énergie ; c) un tableau de paramètres avec valeur, unité, état de limite et âge ; d) une courbe temporelle de l'état de charge sur deux cycles d'éclipse.

<!-- FIG: Four-panel screenshot composite of the author's own SMO MCS (modern UI, EN): (a) overview synoptic, (b) EPS power-flow mimic, (c) a parameter table showing a stale value dimmed with its age and a "no data" cell, (d) TRENDS plot of eps.bat_soc over ~3 h showing the eclipse sawtooth. Capture at 1440x900 or larger; crop to content; no API paths, hex IDs or instructor elements visible. FR variant from the FR UI. Source: sim MCS (GPL, author's software). -->

### 6.4.2 La hiérarchie des vues

Les vues sont organisées en niveaux, de l'ensemble au détail. Les industries de procédé décrivent une hiérarchie à quatre niveaux pour les vues opérateur, et elle convient bien aux satellites.

- **Niveau 1, la vue d'ensemble** : tout le périmètre de responsabilité sur un seul écran, conçu pour reconnaître des formes plutôt que pour lire des nombres. Pour le directeur de vol (DV) et pour l'écran mural, c'est la vue d'ensemble du satellite, plus le compte à rebours du passage et la synthèse des alarmes.
- **Niveau 2, le sous-système** : une image par sous-système, montrant ses équipements et leurs relations, comme le schéma de flux de puissance, la vue d'attitude et les zones thermiques.
- **Niveau 3, l'équipement** : le détail d'un équipement ou d'une fonction, comme une roue de réaction, un circuit de réchauffeur ou le transpondeur.
- **Niveau 4, le détail** : tableaux de paramètres, valeurs brutes, données de diagnostic, lectures à la demande.

L'opérateur descend dans la hiérarchie pour diagnostiquer et remonte pour garder la vue d'ensemble. Une console qui s'ouvre sur un tableau de niveau 4 oblige l'opérateur à construire la vue d'ensemble dans sa tête ; une console qui n'offre que des images de niveau 1 le laisse incapable de lire la valeur qu'une fiche lui demande.

![Figure 6.3](figures/out/fig_b2_06_3_display_hierarchy.png)

**Figure 6.3** — La hiérarchie des vues à quatre niveaux : ensemble, sous-système, équipement et détail, avec les questions auxquelles répond chaque niveau et la navigation entre eux.

<!-- FIG: Pyramid or stacked tiers. L1 Overview (whole spacecraft; "is it well?"), L2 Subsystem (power flow, attitude, thermal; "where is the problem?"), L3 Unit (one wheel, one heater; "what is this unit doing?"), L4 Detail (parameter tables, raw values; "what exactly is the value?"). Arrows: "diagnose" downward, "keep the picture" upward. Small EOSAT-1 example labels on each tier. Source: §6.4.2. -->

### 6.4.3 L'écran mural et la console

L'écran mural sert toute la salle ; les consoles servent leurs titulaires. Pour que les deux restent complémentaires, l'écran mural ne porte que les informations de niveau 1 dont tout le monde a besoin (la vue d'ensemble, la trace au sol et le compte à rebours du passage, la synthèse des alarmes et le plan du passage) et rien qu'un seul poste sache interpréter. Tout ce qui figure sur l'écran mural est aussi disponible aux consoles, afin qu'un opérateur n'ait jamais à se retourner pour lire une valeur qu'une fiche lui demande. Le MCS d'EOSAT-1 permet de régler un écran sur une vue « murale » de l'ensemble du satellite, sans les pages de commande, ce qui est le bon contenu pour un affichage partagé.

---

## 6.5 Principes de conception des vues

La conception des vues est une discipline dotée d'une abondante littérature. Les principes ci-dessous sont ceux qui comptent le plus dans les opérations spatiales ; ils sont tirés des recommandations sur les facteurs humains en salle de contrôle et des études menées auprès des opérateurs. Les recommandations de la Nuclear Regulatory Commission des États-Unis sur l'interface homme-système, NUREG-0700, traitent en détail des affichages d'information, des systèmes d'alarme et des affichages collectifs, et sont librement accessibles [7]. Une étude par entretiens menée auprès des opérateurs du centre de contrôle Columbus a notamment rapporté que les opérateurs souhaitaient une indication claire de la fraîcheur des données et une confirmation plus nette du succès des commandes [8].

**Tableau 6.5** — Principes de conception des vues pour les consoles d'exploitation, avec des exemples d'EOSAT-1.

| N° | Principe | Signification | Exemple EOSAT-1 |
|---|---|---|---|
| 1 | L'image d'abord, le nombre à la demande | L'image du sous-système montre l'état et les flux ; la valeur précise est à une action près | Le schéma de flux de puissance montre la batterie en charge ou en décharge ; le tableau de paramètres donne la valeur |
| 2 | Gris au repos, couleur pour l'état | Les éléments nominaux sont dessinés dans des tons neutres ; la couleur est réservée aux états de limite et à la sélection, si bien qu'elle a toujours un sens | La vue d'ensemble dessine en gris un sous-système nominal et dans la couleur d'alarme un sous-système en alarme |
| 3 | La couleur n'est jamais le seul indice | Chaque état a aussi une forme, une étiquette textuelle ou une position, si bien que la vue fonctionne en niveaux de gris et pour les opérateurs daltoniens | Les pastilles d'alarme portent une étiquette textuelle en plus d'une couleur ; la console propose une vérification en niveaux de gris |
| 4 | Une source par fait sur un écran | Chaque fait apparaît une fois par écran ; les doublons finissent par diverger | Une revue des vues recherche, sur chaque page, un second affichage du même paramètre, comme l'état de charge, et le supprime |
| 5 | Montrer l'âge et la validité | Une valeur périmée se voit comme telle, avec son âge ; une valeur jamais reçue affiche « aucune donnée », jamais zéro | Les valeurs périmées sont estompées et en italique avec leur âge ; les paramètres sans source activée affichent « non activé » (§6.6.5) |
| 6 | Le commandé à côté du réel | Là où une commande fixe un état, montrer côte à côte l'état commandé et l'état réel | Palier de débit de télémesure commandé et actif ; mode SCAO commandé et réel |
| 7 | La seule connaissance sol, étiquetée par type | Ne montrer que ce que le sol peut savoir ; étiqueter comme telles les prévisions et les mesures sol | La qualité de liaison mesurée par la station est étiquetée « sol » ; l'état de l'émetteur du satellite n'est pas affiché, seulement la détection ou non d'une porteuse |
| 8 | Les mots de l'opérateur plutôt que des identifiants | Pas de chemins de fichiers, de routes logicielles, d'identifiants hexadécimaux ni de mnémoniques bruts comme étiquettes ; identifiants disponibles à la demande | Les étiquettes indiquent « tension bus », avec l'identifiant dans une infobulle |
| 9 | Chaque console voit ce dont son rôle a besoin | Filtrer les alarmes et les vues d'ensemble par poste, avec des vues en lecture seule des sous-systèmes voisins | Les compteurs d'alarmes et « tout acquitter » portent sur les sous-systèmes de la console ; seul le DV acquitte tout |
| 10 | Le calme quand tout est nominal | Quand rien ne requiert d'attention, la console reste calme ; l'attention n'est attirée que sur ce qui le nécessite | Ni animation ni couleur sur les éléments nominaux |

Le gris au repos, une source par fait et la seule connaissance sol sont les principes les plus souvent enfreints ; chacun mérite donc une justification.

**Gris au repos.** Il est tentant de colorer en vert chaque sous-système en bonne santé. Il en résulte un écran plein de couleurs sur lequel un élément jaune isolé ne ressort pas, et où le vert ne porte aucune information puisqu'il est toujours là. Dessiner en gris les éléments nominaux fait de toute couleur à l'écran un événement.

**Une source par fait.** Quand une valeur apparaît à plusieurs endroits sur un même écran (dans une image, un tableau, un encart de synthèse et un en-tête), les copies sont alimentées par des chemins de code différents et finissent par afficher des valeurs différentes, ou la même valeur avec des âges différents. L'opérateur doit alors décider laquelle croire. Supprimer le doublon vaut mieux que le réconcilier.

**La seule connaissance sol.** Une vue qui montre une valeur que le sol ne peut pas connaître, comme la vérité d'un simulateur ou l'attente d'un modèle présentée comme une mesure, apprend aux opérateurs à se fier à quelque chose qui n'existera pas en vol. Pour la même raison, les prévisions sont étiquetées, les valeurs dérivées au sol marquées comme telles et les mesures de station distinguées de la télémesure du satellite.

---

## 6.6 Limites, validité et péremption

### 6.6.1 Types de limites

Une **limite** est une plage hors de laquelle la valeur d'un paramètre appelle l'attention. La plupart des MCS utilisent deux niveaux : une limite **d'alerte** (jaune, avertissement, attention), qui dit « regardez ceci », et une limite **d'alarme** (rouge), qui dit « agissez ». Chaque niveau peut avoir un côté bas et un côté haut. D'autres types de contrôles sont courants :

- les **contrôles de variation**, sur l'écart entre échantillons successifs (un saut brutal d'un compteur) ;
- les **contrôles d'état attendu**, sur les énumérations et les mots d'état (une ligne d'alimentation qui devrait être sous tension est lue hors tension) ;
- les **limites dépendant du mode**, qui changent avec le mode ou la phase du satellite ; et
- les **compteurs de répétition**, qui exigent qu'une condition persiste sur plusieurs échantillons avant d'être signalée, afin de supprimer le bruit.

### 6.6.2 Limites sol et surveillances bord

Un satellite est généralement surveillé deux fois : par le sol, sur chaque échantillon reçu, et par le satellite lui-même, en continu, au moyen de son service de surveillance bord. Les deux ensembles de contrôles sont volontairement différents.

- Les **surveillances bord** fonctionnent en permanence, y compris entre les contacts, et peuvent déclencher des actions à bord au moyen de règles événement-action. EOSAT-1 embarque 41 définitions de surveillance, dont deux exigent que le dépassement de limite persiste pendant 30 contrôles consécutifs avant d'être signalé (les surveillances du rendement des générateurs solaires), et 30 règles événement-action.
- Les **limites sol** ne fonctionnent que pendant la réception de la télémesure, ne peuvent rien déclencher à bord et peuvent couvrir des paramètres que le satellite ne surveille pas du tout. Le MCS d'EOSAT-1 vérifie 49 plages de limites sol.

Les deux ensembles ne se recouvrent que partiellement. Parmi les paramètres d'EOSAT-1 dotés de limites sol, 30 n'ont pas de surveillance bord (entre autres les courants par ligne, la température du gyromètre, la dilution de précision de position du récepteur du système de positionnement GPS, les taux de remplissage des tampons de bord et les paramètres de débit de télémesure), et 15 paramètres surveillés à bord n'ont pas de limite sol. Là où les deux existent, leurs seuils sont choisis ensemble. Le tableau 6.6 en donne deux exemples.

**Tableau 6.6** — Limites sol et surveillances bord pour deux paramètres d'EOSAT-1.

| Paramètre | Limites sol (MCS) | Surveillances bord | Justification |
|---|---|---|---|
| Tension bus | Jaune en dessous de 28,4 V ; rouge en dessous de 27,7 V | Avertissement en dessous de 28,4 V ; alarme en dessous de 27,7 V | Les seuils sont les niveaux nommés de protection du bus : le délestage commence à 28,4 V et le sous-système d'alimentation électrique (EPS) passe dans son mode survie à 27,7 V. Le sol et le satellite concordent, si bien que le jaune apparaît sur la console au moment où le satellite commence à délester |
| État de charge de la batterie | Jaune en dessous de 25 % ; rouge en dessous de 15 % | Avertissement en dessous de 20 % ; alarme en dessous de 10 % | Les limites sol sont au-dessus des limites bord, si bien que l'opérateur voit la tendance avant que le satellite n'agisse |

Les deux schémas sont légitimes. Là où le seuil de bord est un niveau de protection dont le franchissement change l'état du satellite, la limite sol lui est égale, afin que la console montre ce que fait le satellite. Là où le paramètre dérive lentement et où le sol peut agir le premier, la limite sol précède la limite bord.

### 6.6.3 Fixer les limites

Les limites découlent des plages de qualification et de recette de l'équipement, du domaine de fonctionnement du sous-système et des marges opérationnelles de la mission. Les règles pratiques suivantes évitent la plupart des problèmes de limites.

1. **Une limite ne doit pas se trouver sur une valeur que l'équipe commandera légitimement.** Les limites du plan focal d'EOSAT-1 sont déduites de la plage de consigne commandable du refroidisseur, moins trois écarts-types du bruit de régulation et une marge, de sorte qu'une consigne légale ne produise jamais d'alarme.
2. **Une limite doit avoir une hystérésis ou un compteur de répétition.** Une valeur proche d'une limite et entachée de bruit de mesure la franchira dans les deux sens plusieurs fois par minute, chaque franchissement levant puis effaçant une alarme. Le retour à la normale n'est déclaré que lorsque la valeur est revenue en deçà d'une marge ou, à bord, seulement après que la condition s'est maintenue pendant un nombre donné de contrôles.
3. **L'intervalle de contrôle suit la dynamique.** EOSAT-1 vérifie la tension bus chaque seconde et l'âge de l'horloge de bord chaque minute : la première peut s'effondrer en quelques secondes, le second évolue lentement.

L'âge de l'horloge de bord montre comment une limite peut exprimer une politique d'exploitation plutôt qu'une plage matérielle. L'horloge d'EOSAT-1 dérive d'environ 12 parties par million, soit à peu près une seconde par jour. La limite sol sur le temps écoulé depuis la dernière synchronisation est jaune à 12 heures et rouge à 24 heures, et une horloge qui n'a jamais été synchronisée (par exemple juste après un redémarrage) s'affiche en rouge à dessein, car les fiches de synchronisation (LEOP-006, NOM-008) existent pour résorber cette condition.

### 6.6.4 Conditions de validité

Un contrôle de limite ne doit s'exécuter que tant qu'il a un sens. Les limites de température du plan focal d'EOSAT-1 ne sont vérifiées que lorsque la charge utile est alimentée ou que le refroidisseur ou le réchauffeur de décontamination fonctionne ; sa limite d'erreur d'attitude n'est vérifiée qu'en maintien contrôlé par les roues, car dans le mode grossier de pointage solaire sous contrôle magnétique, l'erreur d'attitude se chiffre légitimement en degrés et dérive en éclipse. Hors de sa condition de validité, l'état de limite d'un paramètre est **non vérifié** : il n'a pas de couleur et ne lève aucune alarme, et une alarme de limite active sur ce paramètre revient à la normale. Une vue doit distinguer « non vérifié » de « dans les limites », car ces deux états n'ont pas le même sens.

### 6.6.5 Péremption

Une valeur qui a cessé d'être mise à jour peut rester exacte pour l'instant où elle a été échantillonnée, mais un opérateur qui lit une valeur ancienne comme actuelle décidera sur la base d'un état du satellite qui n'existe plus. Chaque valeur d'une console porte donc son âge, et la console la classe.

Un seuil d'âge fixe ne fonctionne pas, car les paramètres arrivent à des cadences très différentes. Le rapport puissance d'EOSAT-1 arrive chaque seconde, son rapport thermique chaque minute et la balise toutes les 30 secondes. Une console qui appliquerait un seuil unique de huit secondes à toutes les valeurs montrerait les vues thermiques « périmées » pendant la plus grande partie de chaque minute, et la balise pendant la plus grande partie de chaque période de trente secondes, et cela dans la seule phase de mission où la balise est l'unique télémesure disponible.

La règle désormais utilisée déduit les seuils de la cadence du rapport qui porte chaque paramètre :

$$t_\mathrm{fresh} = \max(10\ \mathrm{s},\ 0.9\,T), \qquad t_\mathrm{stale} = \max(20\ \mathrm{s},\ 1.5\,T)$$

où $T$ est l'intervalle du rapport. Une valeur est **fraîche** tant que son âge est inférieur à $t_\mathrm{fresh}$, **dégradée** jusqu'à $t_\mathrm{stale}$, et **périmée** au-delà. Le facteur 1,5 exprime qu'une valeur âgée de plus d'un cycle et demi a certainement manqué un rapport ; le facteur 0,9 place la plage dégradée dans le dernier dixième du cycle et dans le premier cycle manqué, c'est-à-dire au moment où l'opérateur veut être averti. Les planchers de 10 s et 20 s empêchent les vues rafraîchies chaque seconde de clignoter sous l'effet de la gigue normale des paquets. Les paramètres qui n'appartiennent à aucun rapport périodique (valeurs lues à la demande) utilisent des seuils fixes de 300 s et 900 s, car une valeur de diagnostic lue une fois reste utile pendant plusieurs minutes.

Un quatrième état, **non activé**, complète l'ensemble. Si tous les rapports qui portent un paramètre sont désactivés, ou n'ont jamais été vus, personne n'a encore demandé cette télémesure, et la bonne réponse est d'activer le rapport (TC[3,5]) plutôt que d'enquêter sur la liaison. Sur EOSAT-1, c'est une situation réelle : au démarrage du logiciel applicatif, seuls le rapport puissance et la balise sont activés, et tous les autres rapports doivent être activés par commande.

**Tableau 6.7** — Seuils de fraîcheur des paramètres d'EOSAT-1, par cadence de rapport.

| Rapport | Intervalle $T$ | Frais jusqu'à | Dégradé jusqu'à | Périmé au-delà de |
|---|---|---|---|---|
| Puissance (EPS) | 1 s | 10 s | 20 s | 20 s |
| Attitude (SCAO) | 4 s | 10 s | 20 s | 20 s |
| Plateforme, charge utile, télémesure, poursuite et télécommande (TT&C), propulsion | 8 s | 10 s | 20 s | 20 s |
| Balise | 30 s | 27 s | 45 s | 45 s |
| Sous-système de contrôle thermique (TCS) | 60 s | 54 s | 90 s | 90 s |
| Valeurs à la demande | — | 300 s | 900 s | 900 s |

![Figure 6.4](figures/out/fig_b2_06_4_freshness.png)

**Figure 6.4** — Plages de fraîcheur d'un paramètre porté par un rapport de 60 secondes : frais jusqu'à 54 s après le dernier échantillon, dégradé jusqu'à 90 s, périmé au-delà ; avec le traitement d'affichage de chaque plage (normal, estompé avec l'âge, estompé en italique avec l'âge et un marqueur de péremption) et l'état distinct « non activé ».

<!-- FIG: Horizontal age axis 0–120 s for T = 60 s. Bands: fresh 0–54 s, degraded 54–90 s, stale >90 s; tick at 60 s "next sample due". Below, three mock value cells showing the display treatment in each band. Separate box: "NOT ENABLED — no enabled report carries this parameter: enable the report (TC[3,5])". Values from mcs/staleness.yaml (fresh_factor 0.9, stale_factor 1.5, floors 10/20 s) and telemetry/hk_structures.yaml (TCS interval 60 s). -->

---

## 6.7 Alarmes et acquittement

Un dépassement de limite est un fait concernant un paramètre. Une **alarme** est l'enregistrement, par le MCS, qu'une condition requiert l'attention d'un opérateur, accompagné de ce que les opérateurs en ont fait. De la conception du système d'alarme dépend que la salle remarque une condition significative parmi beaucoup d'autres qui ne le sont pas.

### 6.7.1 Sources des alarmes

Sur EOSAT-1, les alarmes proviennent de trois sources :

- les **limites sol**, lorsqu'un paramètre franchit une limite sol jaune ou rouge (§6.6.2) ;
- les **surveillances bord**, lorsqu'un rapport de surveillance indique qu'un contrôle de bord a été violé ; et
- les **événements de bord**, lorsqu'arrive un rapport d'événement d'une gravité suffisante.

La source détermine la suite. Une alarme de limite et une alarme de surveillance décrivent une *condition*, qui peut persister puis disparaître. Une alarme d'événement décrit un *instant* : quelque chose s'est produit, et cela ne peut pas « ne pas s'être produit ».

### 6.7.2 Le cycle de vie d'une alarme

Chaque alarme porte deux faits indépendants : la condition est-elle toujours présente, ou est-elle revenue à la normale (RTN) ? Et un opérateur l'a-t-il acquittée ? Les quatre combinaisons donnent les quatre états du tableau 6.8, qui suivent le modèle d'états d'alarme utilisé dans la gestion des alarmes des industries de procédé.

**Tableau 6.8** — Les quatre états d'une alarme.

| État | Condition | Acquittée | Dans la liste des alarmes en direct |
|---|---|---|---|
| Non acquittée, active | Présente | Non | Affichée et signalée |
| Acquittée, active | Présente | Oui | Affichée comme alarme permanente |
| Non acquittée, revenue à la normale | Disparue | Non | Affichée, marquée « revenue à la normale » |
| Acquittée, revenue à la normale | Disparue | Oui | Retirée (conservée dans le journal et l'archive) |

La règle de base est qu'une alarme ne quitte la liste en direct que lorsque la condition a disparu **et** qu'un opérateur l'a acquittée, dans un ordre ou dans l'autre. Un phénomène transitoire que personne n'a vu reste dans la liste, marqué comme revenu à la normale, jusqu'à ce que quelqu'un l'acquitte. Et une condition acquittée ne reste pas sur la console une fois disparue. Les alarmes d'événement, qui n'ont pas de condition, sont levées à l'état non acquitté et se ferment à l'acquittement.

![Figure 6.5](figures/out/fig_b2_06_5_alarm_states.png)

**Figure 6.5** — Le cycle de vie d'une alarme sous forme de diagramme d'états : une condition lève une alarme active non acquittée ; l'acquittement et le retour à la normale peuvent survenir dans un ordre ou dans l'autre ; l'alarme ne quitte la liste en direct qu'à l'état acquitté et revenu à la normale ; les alarmes d'événement passent directement de l'état non acquitté à l'état fermé à l'acquittement.

<!-- FIG: State diagram with four states as rounded boxes arranged in a square: UNACK ACTIVE (top-left, annunciated), ACK ACTIVE (top-right), UNACK RTN (bottom-left), ACK RTN (bottom-right, "removed from live list; kept in journal"). Transitions: "condition raised" -> UNACK ACTIVE; "operator acknowledges" (left->right, both rows); "condition clears" (top->bottom, both columns); "re-raise" from RTN states back to ACTIVE. Separate small path for event alarms: UNACK -> (ack) -> closed. Note box: "played-back telemetry never raises or clears a live alarm". Source: sim smo-mcs alarm_state.py; §6.7.2. -->

### 6.7.3 Retour à la normale

Ce qui fait revenir une alarme à la normale dépend de sa source. Une alarme de limite sol revient à la normale quand le paramètre repasse dans sa limite, avec hystérésis, ou quand elle est remplacée par une transition sur le même paramètre : une alarme jaune qui devient rouge est remplacée par une alarme rouge, car l'ancienne plage n'est plus la condition. Une alarme de surveillance bord revient à la normale quand le satellite signale que le paramètre est revenu dans ses limites, quand la surveillance est désactivée, ou quand une télémesure temps réel fraîche montre, après une interruption, la valeur revenue dans la plage de la surveillance.

### 6.7.4 Télémesure en direct et télémesure relue

La télémesure relue depuis la mémoire de bord décrit le passé. Sur EOSAT-1, la télémesure relue ne lève, ne met à jour ni n'efface jamais une alarme en direct ; elle est archivée et analysée en différé, car une surchauffe survenue il y a une orbite et disparue depuis ne doit pas apparaître comme une nouvelle alarme au milieu du passage en cours, et un rapport de retour dans les limites enregistré pendant l'interruption de contact ne doit pas effacer une alarme dont la condition est visible maintenant. L'opérateur examine les données relues pour ce qu'elles disent de la période sans contact (chapitre 11).

### 6.7.5 Acquittement

Acquitter une alarme signifie « j'ai vu ceci » ; cela ne dit rien de sa résolution ni de son importance. L'acquittement ne porte une information que si l'équipe respecte les règles suivantes.

1. **Le responsable acquitte.** Chaque console acquitte les alarmes de ses propres sous-systèmes. Seul le DV peut tout acquitter ; un opérateur qui acquitte les alarmes d'une autre console les retire de la vue de la personne qui aurait dû les voir.
2. **Acquitter, puis annoncer.** Une alarme qui change ce que la salle doit faire est annoncée sur la boucle en plus d'être acquittée (chapitre 5, §5.6). Un acquittement fait seulement à la console n'apprend rien au reste de la salle.
3. **L'acquittement est consigné** avec l'heure et la console.
4. **« Tout acquitter » est un danger.** Lors d'une avalanche d'alarmes, il est tentant d'acquitter toute la liste pour faire cesser le bruit. L'alarme qui comptait est alors acquittée avec les autres, sans avoir été vue.

### 6.7.6 Priorités, avalanches et alarmes attendues

Un système d'alarme qui lève trop d'alarmes n'est pas utilisé. Les recommandations sur les facteurs humains en salle de contrôle considèrent la hiérarchisation des alarmes, les fonctions de mise en silence, d'acquittement et de réinitialisation, ainsi que le traitement des alarmes (filtrer et supprimer celles qui ne portent aucune information dans l'état actuel) comme des éléments centraux de la conception des alarmes [7]. Les techniques suivantes s'appliquent directement aux opérations spatiales.

- **Hiérarchiser.** Distinguer au moins deux priorités, et rendre la distinction perceptible sans lecture : des couleurs différentes avec des formes différentes, et des sons différents. Les opérateurs de l'étude Columbus ont demandé des alertes sonores distinguant les limites d'alerte des limites d'alarme [8].
- **Utiliser les conditions de validité.** Une limite qui n'a pas de sens dans le mode actuel ne doit pas être vérifiée (§6.6.4). Cela supprime à la source toute une catégorie de fausses alarmes.
- **Signaler les dépassements attendus.** Une activité planifiée peut faire sortir un paramètre de sa plage normale : un essai de réchauffeur, un basculement d'attitude qui augmente l'erreur d'attitude, une mise sous tension de la charge utile qui augmente un courant. Les opérateurs de l'étude Columbus ont indiqué que des fausses alertes fréquentes réduisaient la valeur des alertes [8]. Une alarme levée par une condition qu'une étape de fiche a annoncée comme attendue peut être marquée comme telle, tout en restant consignée.
- **Mettre en attente avec une raison et une échéance.** Une alarme que l'on sait intempestive, due par exemple à un capteur en panne, peut être mise en attente : retirée de la liste en direct pour une durée déclarée, avec une raison, consignée, et rétablie automatiquement à l'échéance. Une alarme mise en attente sans échéance peut masquer une vraie panne des mois plus tard.

### 6.7.7 De l'alarme à la fiche

Une liste d'alarmes dit à l'opérateur que quelque chose ne va pas. Un *système* d'alarme dit aussi quoi faire ensuite. Chaque alarme d'EOSAT-1 porte un lien vers la fiche la plus probablement applicable, déterminé à partir de l'information disponible la plus spécifique :

1. par **paramètre**, pour les alarmes de limite et de surveillance : la tension bus, la tension de la batterie ou l'état de charge mènent à CTG-001 (délestage sur sous-tension), un courant de ligne à CTG-012 (traitement d'une surintensité), la vitesse d'une roue à CTG-007 (anomalie de roue de réaction) ;
2. par **événement**, pour les alarmes d'événement : une entrée de l'EPS en mode survie mène à CTG-005, un éblouissement du senseur stellaire à CTG-008, une perte de verrouillage GPS à CTG-027 ; et
3. par **sous-système**, en dernier recours, afin que chaque alarme porte un point de départ.

Tous les liens ne mènent pas à une fiche de contingence. Une alarme sur l'âge de l'horloge de bord renvoie à NOM-008, la fiche nominale de synchronisation de l'horloge, car la réponse à une horloge non synchronisée est de la remettre à l'heure. Le lien donne un point de départ au diagnostic, et l'opérateur confirme toujours que le déclencheur de la fiche est satisfait avant de l'utiliser (chapitre 17). Les liens sont conservés dans la base de données et vérifiés automatiquement, afin que le renommage d'une fiche ne puisse pas délier une alarme sans que personne ne s'en aperçoive.

---

## 6.8 La commande

### 6.8.1 Le chemin d'une commande

Une télécommande passe par une série de contrôles entre la décision de l'opérateur et son exécution à bord. Le tableau 6.9 les énumère dans l'ordre pour EOSAT-1. Chaque contrôle existe parce que l'erreur qu'il intercepte s'est produite sur une mission ou une autre.

**Tableau 6.9** — Contrôles sur le chemin d'une télécommande, de la console au satellite.

| Étape | Contrôle | Erreur interceptée |
|---|---|---|
| Composition | Commande et arguments tirés de la base de données ; types, plages et énumérations des arguments vérifiés | Une valeur hors de la plage de la commande ; un argument mal saisi |
| Autorité | La commande relève de la console qui l'envoie ; le titulaire de la console est identifié | La mauvaise console, ou un opérateur qui n'est pas titulaire de la console |
| Criticité | Les commandes critiques exigent deux actions distinctes de l'opérateur | Une commande critique envoyée d'un seul clic |
| Empilement et libération | La commande attend dans une pile jusqu'à sa libération, une à la fois | Un envoi avant le GO ; l'envoi de plusieurs commandes sans vérifier chacune |
| Codage | Le paquet est construit avec son compteur de séquence et sa somme de contrôle | Paquets corrompus ou dupliqués |
| Liaison montante | La station émet ; la couche trame confirme l'acceptation par le récepteur du satellite | Une commande perdue sur la liaison (traité dans *Signals from Orbit*) |
| Acceptation à bord | Le satellite vérifie le paquet et l'applicabilité de la commande | Une commande non valide dans le mode ou l'état actuel |
| Exécution | Le satellite exécute et signale le début, la progression et la fin | Une commande qui commence mais échoue |
| Vérification par la télémesure | L'effet est visible dans la télémesure de servitude | Une commande qui se termine mais n'a pas l'effet voulu |

### 6.8.2 Piles de commandes

Les commandes parviennent au satellite de trois façons, et le MCS prend en charge chacune.

- **La pile manuelle.** L'opérateur prépare une ou plusieurs commandes et les libère une à une, chacune après le GO du DV et la vérification de la commande précédente. La pile permet de préparer et de vérifier les commandes avant le passage, afin que le passage soit consacré à l'envoi et à la vérification plutôt qu'à la composition.
- **La pile de procédure.** Un outil d'exécution des procédures envoie les commandes de chaque étape dans l'ordre, attend la vérification que la fiche spécifie et s'arrête là où la fiche prévoit un point d'attente (chapitre 7). Chaque commande qu'il envoie porte l'autorité de la console qui a chargé la procédure, et le journal la marque comme générée par une procédure.
- **Le plan bord.** Les commandes sont envoyées avec une heure de libération et stockées à bord par le service de programmation temporelle, pour être exécutées plus tard, souvent hors contact (chapitre 8). Le sol vérifie le chargement au moment où il est fait, et l'exécution lorsque les rapports sont transmis au sol suivant.

### 6.8.3 Étapes de vérification

Une télécommande n'est pas terminée quand elle est envoyée. Les exigences d'opérabilité de l'ECSS demandent une vérification complète et sans ambiguïté d'étapes d'exécution bien définies : acceptation, début, progression et fin [9]. Le service PUS 1 fournit les rapports de chaque étape (chapitre 3) [4]. Le MCS y ajoute des étapes côté sol avant elles et un contrôle de télémesure après elles. La figure 6.6 montre l'échelle complète.

![Figure 6.6](figures/out/fig_b2_06_6_tc_verification.png)

**Figure 6.6** — Les étapes de vérification d'une télécommande : côté sol (construite, libérée, envoyée), à bord (acceptation TM[1,1] ou échec TM[1,2] ; début TM[1,3] ou TM[1,4] ; progression TM[1,5] ou TM[1,6] ; fin TM[1,7] ou TM[1,8]) et la vérification finale de l'effet de la commande par la télémesure, avec le délai d'attente et la réponse à chaque étape.

<!-- FIG: Vertical ladder or stepper. Ground: "Built" -> "Released to station" -> "Uplinked (frame accepted)". On board: "Accepted TM[1,1] / rejected TM[1,2] (+ failure code)" -> "Started TM[1,3] / start failed TM[1,4]" -> "Progress TM[1,5] (step n of m) / progress failed TM[1,6]" -> "Completed TM[1,7] / completion failed TM[1,8]". Final: "Effect verified in telemetry (e.g. readback parameter, mode, current)". Side annotations: timeout per stage; "completion is not success"; "rejection: do not resend blindly — read the failure code". Source: ECSS-E-ST-70-11C §5.5.4; ECSS-E-ST-70-41C service 1; sim docs/PUS_SERVICE_REFERENCE.md. -->

L'opérateur lit l'échelle comme suit.

- **Rejetée à l'acceptation** signifie que le satellite a refusé la commande avant de l'essayer : mauvais mode, argument invalide ou condition non remplie. Le code d'échec indique laquelle. Renvoyer la même commande provoquera un nouveau rejet ; l'opérateur lit le code et corrige la cause.
- **Échec au début ou pendant l'exécution** signifie que le satellite a essayé et n'a pas pu terminer. C'est une anomalie, annoncée et traitée comme telle.
- **Terminée** signifie que le logiciel de bord a fini d'exécuter la commande. Cela ne signifie pas que la commande a eu l'effet voulu. Un réchauffeur mis sous tension qui ne consomme aucun courant est « terminé ».
- **Vérifiée par la télémesure** est le bout de l'échelle : le paramètre de relecture indique la valeur commandée, le mode indique le mode commandé, le courant montre la charge. Chaque étape de fiche qui envoie une commande désigne la télémesure qui la vérifie, avec un délai d'attente et la réponse à donner si elle n'est pas observée (chapitre 7).

Toutes les commandes ne demandent pas tous les rapports : le sol choisit les étapes à faire signaler. Une mission qui ne demande que l'acceptation et la fin en voit moins, et doit s'appuyer davantage sur la vérification par la télémesure.

### 6.8.4 Commandes critiques et commande en deux temps

Certaines commandes sont dangereuses si elles sont envoyées par erreur : elles sont irréversibles, interrompent la télémesure ou mettent le satellite dans un état dont il ne peut sortir sans aide. L'ECSS exige au moins deux actions de commande distinctes pour les fonctions critiques pour la mission et pour la sécurité (par exemple une commande d'armement ou d'activation suivie d'une commande d'exécution) et une commande d'exécution distincte après un chargement mémoire critique, afin que les données chargées puissent d'abord être vérifiées [9].

La base de données d'EOSAT-1 classe la criticité de chaque commande en normale, attention ou critique. Cinq commandes sont critiques :

- le redémarrage de l'ordinateur de bord (`OBC_REBOOT`) et le basculement sur l'autre ordinateur (`OBC_SWITCH_UNIT`) ;
- le chargement d'une poussée (`PROP_SET_BURN`) et l'armement du système de propulsion (`PROP_ARM`) ; et
- la déclaration de la phase de mission (`SYS_SET_MISSION_PHASE`).

Parmi les commandes classées « attention » figurent la suppression de toutes les commandes programmées, la suppression d'une mémoire de bord, l'arrêt de l'émetteur de la balise en ultra-haute fréquence (UHF), le basculement sur l'autre transpondeur et la modification de la puissance de l'émetteur.

Sur EOSAT-1, la protection en deux temps s'applique à deux niveaux distincts.

**À bord**, le système de propulsion exige lui-même deux temps. Une poussée doit d'abord être chargée avec `PROP_SET_BURN`, qui publie la durée de poussée prévue afin que la dynamique du vol puisse la contre-vérifier. L'armement par `PROP_ARM` doit suivre dans les 300 s et doit porter un code d'armement fixe ; tout autre code est rejeté. L'armement exécute alors tous les verrouillages : température du lit catalytique d'au moins 180 °C, pression du réservoir dans sa plage, ergols suffisants, mode SCAO et erreur d'attitude, état de charge, phase de mission, état d'éclipse et état des vannes. Chaque verrouillage non satisfait est rejeté avec son propre code d'échec et signalé dans la télémesure, si bien que l'opérateur sait exactement lequel corriger. Seul un système armé exécute.

**Au sol**, chaque commande classée critique exige deux actions distinctes de l'opérateur dans le MCS (armer, puis exécuter) au lieu d'un simple envoi. Cela empêche un unique clic malheureux d'envoyer une commande critique.

Aucun des deux niveaux ne fournit l'autorisation du DV entre les deux actions ; c'est l'équipe qui la fournit. Rien de ce qui est classé « attention » ou « critique » ne quitte une console sans un GO du DV prononcé à voix haute et collationné nommément (chapitre 4, §4.4.4, et chapitre 5, §5.3.4).

![Figure 6.7](figures/out/fig_b2_06_7_burn_two_step.png)

**Figure 6.7** — Commande en deux temps d'une poussée d'EOSAT-1 : l'action sol armer-puis-exécuter à la console, le GO du DV sur la boucle, et la séquence de bord chargement–armement–exécution avec sa fenêtre de 300 secondes et ses contrôles de verrouillage, chaque rejet renvoyant son propre code d'échec.

<!-- FIG: Sequence diagram, lanes: Propulsion console, Flight Director (voice), MCS, Spacecraft. 1) Prop requests GO; FD polls (Flight Dynamics (AOCS), Power & Thermal) and gives GO. 2) Console arm -> execute: PROP_SET_BURN sent; spacecraft accepts, publishes predicted burn duration; Flight Dynamics cross-checks. 3) FD GO for arm; console arm -> execute: PROP_ARM with arm code within 300 s; spacecraft runs interlocks (catbed >= 180 °C, tank pressure band, propellant, AOCS mode/att error, SoC, phase, eclipse, valves) -> accept or reject with distinct code. 4) FD GO for execute; PROP_EXECUTE (or time-tagged start) -> burn -> achieved delta-V verified. Do not print the arm code value. Source: commands/tc_catalog.yaml (PROP_SET_BURN, PROP_ARM criticality and descriptions). -->

### 6.8.5 Commander sans télémesure

Il arrive que l'équipe doive commander un satellite qu'elle n'entend pas : la télémesure est perdue, mais la liaison montante fonctionne peut-être encore, et une commande pourrait rétablir la liaison descendante. Une telle commande est envoyée **en aveugle** : aucun rapport d'acceptation ne confirme qu'elle est arrivée. Sur EOSAT-1, chaque commande en aveugle constitue en soi une situation GO/NO-GO, annoncée par TT&C et autorisée individuellement par le DV (chapitre 4, tableau 4.4). Les commandes en aveugle sont choisies pour être sûres si elles sont exécutées deux fois ou pas du tout, et l'équipe prévoit à l'avance comment elle saura, au contact suivant, si la commande a été exécutée. Les chapitres 17 et 18 décrivent les fiches de perte de liaison qui les utilisent.

### 6.8.6 Les erreurs de commande et leurs parades

La plupart des erreurs de commande relèvent de quelques catégories, et chacune a une parade qui combine l'outil et l'équipe (tableau 6.10).

**Tableau 6.10** — Catégories d'erreurs de commande et leurs parades dans l'outil et dans l'équipe.

| Erreur | Exemple | Parade dans l'outil | Parade dans l'équipe |
|---|---|---|---|
| Mauvaise commande | Mise hors tension de la charge utile au lieu de sa mise en attente | Commandes nommées avec les mots de l'opérateur ; filtrées par console | Collationnement du nom de la commande |
| Mauvais argument | Consigne du refroidisseur à −50 °C au lieu de −15 °C | Contrôles de plage issus de la base de données | Collationnement de la valeur avec son unité |
| Mauvaise console ou mauvaise personne | Un opérateur à la console de quelqu'un d'autre | Périmètre de la console et identité du titulaire du poste | Indicatifs ; « j'ai la console » |
| Mauvais moment | Une commande envoyée pendant un basculement d'attitude ou juste avant la perte du signal (LOS) | Temps avant la LOS affiché sur chaque console | Plan de passage ; le DV suit le temps |
| Mauvais état | Une prise de vue envoyée alors que la charge utile est en attente (standby) | Le contrôle d'acceptation à bord la rejette | Les conditions préalables de la fiche et la liste de GO |
| Commande répétée | Une commande de commutation envoyée deux fois parce que la première semblait sans effet | État de vérification visible | Lire la vérification avant de renvoyer |

---

## 6.9 Outils de contrôle de mission ouverts

Une petite mission n'est pas obligée d'écrire son propre MCS. Plusieurs outils éprouvés sont disponibles, avec des licences différentes et des hypothèses différentes sur ce à quoi ressemble une mission. Ils se répartissent en quelques catégories.

- **Les systèmes de contrôle de mission TM/TC complets**, qui acquièrent et traitent la télémesure, détiennent une base de données, affichent, lèvent des alarmes, commandent et archivent.
- **Les cadriciels d'affichage**, qui dessinent des vues et des courbes à partir de télémesure fournie par un autre système.
- **Les outils d'appui**, pour les procédures, la planification, la dynamique du vol et la voix, traités dans les chapitres consacrés à ces sujets.

Le tableau 6.11 résume des outils représentatifs dont les descriptions et les licences ont pu être confirmées auprès des sources de leurs développeurs au moment de la rédaction. Licences et fonctionnalités évoluent ; vérifiez les conditions en vigueur avant de choisir.

**Tableau 6.11** — Outils de contrôle de mission ouverts représentatifs, par catégorie, avec licence et développeur tels qu'indiqués dans leurs sources officielles.

| Outil | Catégorie | Développeur | Licence | Ce qu'il fournit |
|---|---|---|---|---|
| SCOS-2000 (dans l'infrastructure MICONYS de l'ESA) | MCS complet | ESA (ESOC) | ESA Software Community Licence ; l'ESA propose ce type de logiciel aux entités universitaires et commerciales de ses États membres | L'infrastructure de système de contrôle de mission de l'ESA et ses applications annexes [10] |
| Yamcs | MCS complet | Space Applications Services | Serveur sous GNU Affero GPL ; API et clients sous GNU Lesser GPL | Décrit par son développeur comme un cadriciel de contrôle de mission ; une base de données de mission décrivant la télémesure et les commandes à traiter, avec une terminologie proche de XTCE ; piles de commandes, alarmes, vues synoptiques, événements et chronologies [11][12] |
| OpenC3 COSMOS | Système complet de commande et de contrôle | OpenC3, Inc. | OpenC3 Builder's License, fondée sur l'Elastic License 2.0 et modifiée par OpenC3 ; elle ne permet pas de fournir le logiciel ou ses fonctionnalités à des tiers sous forme de service hébergé ou géré | Serveur de commande et de télémesure, surveillance des limites, envoi de commandes, exécution de scripts, visualiseurs de paquets et de télémesure, traceur de télémesure, extracteur de données et outils associés [13][14] |
| Open MCT | Cadriciel d'affichage | NASA Ames Research Center, avec le Jet Propulsion Laboratory (JPL) | Apache License 2.0 | Un cadriciel web de visualisation des données d'exploitation de mission sur ordinateur et sur mobile ; la télémesure est fournie par des fournisseurs de télémesure écrits pour chaque mission [15][16] |
| MCS d'EOSAT-1 (la suite de simulation ouverte utilisée dans ce livre) | MCS complet pour la formation, avec simulateur | L'auteur | GNU GPL version 3 | Sept consoles configurées avec leurs périmètres de commande, prise en charge du GO/NO-GO et de la passation de consignes, exécution des procédures, alarmes liées aux fiches, interface bilingue anglais-français |

### 6.9.1 Choisir un outil

Une petite mission qui choisit un MCS devrait se poser six questions.

1. **Que permet la licence ?** L'outil peut-il être modifié, redistribué, hébergé comme service pour des partenaires ou des étudiants ? Les licences copyleft comme l'Affero GPL exigent que le code source modifié soit proposé aux utilisateurs d'un service en réseau ; la COSMOS Builder's License interdit de le proposer comme service hébergé ; l'ESA Community Licence restreint les personnes autorisées à obtenir le logiciel.
2. **Parle-t-il les protocoles du satellite ?** La prise en charge native des paquets et trames CCSDS et des services PUS qu'utilise le satellite fait gagner des mois ; un outil construit autour d'un autre modèle de paquets nécessite un adaptateur.
3. **Quel est le format de sa base de données ?** Un outil qui importe et exporte du XTCE peut échanger la base de données avec le fournisseur du satellite et avec d'autres outils.
4. **Intègre-t-il l'organisation des opérations ?** Postes avec périmètres de commande, GO/NO-GO, passation de consignes et exécution des procédures sont rarement tous présents ; une équipe qui en a besoin doit les ajouter ou les imposer par procédure.
5. **Qui le maintient, et quelle est l'activité de la communauté ?** Un outil qui n'a qu'un seul mainteneur est un risque pour une mission qui dure cinq ans.
6. **Quelles langues prend-il en charge ?** Une équipe bilingue a besoin d'interfaces et de procédures traduites ; peu d'outils documentent leur localisation.

Aucun outil ne répond bien aux six questions. L'issue habituelle est un MCS éprouvé pour les fonctions de base, entouré des procédures, règles et conventions propres à la mission (l'objet des chapitres 4, 5 et 7).

---

## Résumé

| Thème | À retenir |
|---|---|
| Objet | Le MCS est la seule fenêtre de l'opérateur sur le satellite : il doit montrer ce que sait le sol, avec quel âge et quelle certitude, et rien d'autre |
| Chaîne de traitement | Trames, paquets, identification, décommutation, étalonnage, validité et dérivation, surveillance, affichage et archive ; chaque étape a un symptôme de défaillance caractéristique (tableau 6.2) |
| Base de données | Paramètres, structures, commandes, événements, surveillance ; une source maîtrisée unique pour tous les outils ; échangée en XTCE (CCSDS 660.0-B-2 ; OMG XTCE 1.3) |
| Vues | Alphanumériques, imagées, synoptiques, courbes, listes ; organisées en quatre niveaux, de l'ensemble au détail |
| Principes de conception | L'image d'abord ; gris au repos ; jamais la couleur seule ; une source par fait ; âge et validité affichés ; le commandé à côté du réel ; la seule connaissance sol ; les mots de l'opérateur |
| Limites | D'alerte et d'alarme, basses et hautes ; limites sol et surveillances bord sont des ensembles distincts aux seuils choisis ensemble ; conditions de validité ; jamais de limite sur une valeur commandable |
| Péremption | Seuils déduits de la cadence du rapport : frais jusqu'à max(10 s ; 0,9 T), dégradé jusqu'à max(20 s ; 1,5 T) ; « non activé » appelle l'activation du rapport plutôt qu'une enquête sur la liaison |
| Alarmes | Quatre états ; une alarme ne quitte la liste en direct qu'une fois disparue et acquittée ; la télémesure relue ne lève ni n'efface jamais d'alarme en direct ; chaque alarme renvoie à une fiche |
| Commande | Contrôles de la composition à la vérification par la télémesure ; piles ; étapes de vérification TM[1,1]–TM[1,8] ; une commande « terminée » n'a pas forcément eu l'effet voulu |
| Commandes critiques | Deux actions de commande distinctes (ECSS) ; EOSAT-1 applique la protection en deux temps à bord et dans le MCS ; l'équipe fournit le GO du DV entre les deux temps |
| Outils ouverts | SCOS-2000, Yamcs, OpenC3 COSMOS, Open MCT et le MCS d'EOSAT-1 diffèrent par leur catégorie et leur licence ; choisir selon la licence, les protocoles, la base de données, la prise en charge de l'organisation, la communauté et la langue |

---

## Exercices

1. **Diagnostic de la chaîne.** Pour chacun des symptômes suivants au début d'un passage d'EOSAT-1, identifiez l'étape de la chaîne de traitement (tableau 6.2) la plus probablement en cause et la première vérification que vous feriez : a) verrouillage de la porteuse mais pas de trames ; b) tous les paramètres de puissance arrivent, mais chaque paramètre thermique affiche « non activé » ; c) après un correctif du logiciel de vol, chaque paramètre du rapport plateforme situé après le cinquième est invraisemblable ; d) une température de batterie de 22 °C alors que le courant du réchauffeur de batterie et les températures des panneaux voisins laissent penser que la batterie est beaucoup plus chaude.

2. **Étalonnage.** La tension de la batterie est codée sur un entier non signé de 16 bits multiplié par 100. Quelle est la tension la plus élevée que le champ peut représenter, et quelle est sa résolution ? Une valeur brute de 2840 arrive : quel est l'état de protection du bus du satellite si la tension bus est égale à la tension de la batterie ? Expliquez pourquoi le maintien de la valeur brute disponible à la demande aide à diagnostiquer une erreur d'étalonnage présumée.

3. **Seuils de péremption.** À l'aide de la règle du §6.6.5, calculez les seuils de fraîcheur et de péremption des paramètres portés par des rapports aux intervalles de 2 s, 16 s et 120 s. Un passage dure 7,5 minutes et commence avec seulement le rapport puissance et la balise activés. Esquissez, pour les deux premières minutes du passage, l'état de fraîcheur d'un paramètre thermique si le rapport thermique est activé 30 s après l'AOS.

4. **Conception des limites.** Le refroidisseur peut être commandé à des consignes comprises entre −20 °C et −5 °C, et la boucle de régulation maintient le plan focal à ±0,8 °C (un écart-type) de sa consigne. Proposez des limites basses jaune et rouge pour la température du plan focal qui ne déclenchent d'alarme à aucune consigne légale, avec une tolérance de bruit à 3 sigma et des marges de votre choix. Indiquez la condition de validité sous laquelle les limites devraient être vérifiées, et pourquoi.

5. **États d'alarme.** Une alarme jaune de tension bus est levée à 10:00:00, la tension se rétablit à 10:00:40, l'ingénieur puissance acquitte à 10:01:10, puis la tension repasse sous la limite jaune à 10:03:00 et se rétablit à 10:03:20 sans acquittement. Donnez l'état de l'alarme (ou des alarmes) à 10:00:20, 10:00:50, 10:01:30 et 10:04:00, et dites ce que montre la liste des alarmes en direct à chacun de ces instants.

6. **Limites sol et limites bord.** Expliquez pourquoi les limites sol d'EOSAT-1 sur la tension bus sont égales aux seuils de bord, alors que ses limites sol sur l'état de charge sont au-dessus des seuils de bord. Proposez des seuils sol et bord pour la température de la batterie, en indiquant le schéma choisi et pourquoi.

7. **Échelle de vérification.** Une commande `PAYLOAD_CAPTURE` reçoit TM[1,1] et TM[1,3], mais aucun TM[1,7] n'arrive dans le délai d'attente de la fiche, et le nombre d'images n'augmente pas. Qu'annoncez-vous sur la boucle, que vérifiez-vous ensuite, et pourquoi ne faut-il pas simplement renvoyer la commande ? En quoi votre réponse changerait-elle si la commande avait été rejetée avec TM[1,2] ?

8. **Commande en deux temps.** Écrivez la séquence des appels vocaux et des actions de console pour charger, armer et exécuter une poussée d'EOSAT-1 de 0,85 m/s en prograde, y compris les points de GO du DV, la contre-vérification par la dynamique du vol et la vérification par la télémesure à chaque étape. Indiquez quelles protections sont assurées par le satellite, lesquelles par le MCS et lesquelles par l'équipe.

9. **Choisir un outil.** Une équipe universitaire veut conduire les opérations de son CubeSat depuis un service web hébergé auquel des universités partenaires peuvent se connecter, avec des interfaces en français et en anglais. À l'aide du tableau 6.11 et des six questions du §6.9.1, évaluez deux des outils listés à cette fin, en vous fondant uniquement sur les informations publiées par leurs développeurs, et indiquez ce que l'équipe devrait ajouter elle-même.

---

## Références

1. CCSDS, *XML Telemetric and Command Exchange — Version 1.2* (CCSDS 660.0-B-2), Recommended Standard (Blue Book), Issue 2, février 2020. [https://ccsds.org/Pubs/660x0b2.pdf](https://ccsds.org/Pubs/660x0b2.pdf)
2. CCSDS, *XML Telemetric and Command Exchange (XTCE) — Element Description* (CCSDS 660.1-G-2), Informational Report (Green Book), Issue 2, août 2021. [https://ccsds.org/Pubs/660x1g2.pdf](https://ccsds.org/Pubs/660x1g2.pdf)
3. CCSDS, *XML Telemetric and Command Exchange (XTCE)* (CCSDS 660.2-G-2), Informational Report (Green Book), Issue 2, février 2021. [https://ccsds.org/Pubs/660x2g2.pdf](https://ccsds.org/Pubs/660x2g2.pdf)
4. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 avril 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
5. ECSS, *Space engineering — Ground systems and operations — Monitoring and control data definition* (ECSS-E-ST-70-31C), ECSS Secretariat, ESA-ESTEC, 31 juillet 2008. [https://ecss.nl/standard/ecss-e-st-70-31c-ground-systems-and-operations-monitoring-and-control-data-definition/](https://ecss.nl/standard/ecss-e-st-70-31c-ground-systems-and-operations-monitoring-and-control-data-definition/)
6. Object Management Group, *XML Telemetric and Command Exchange (XTCE)*, page de la spécification listant les versions 1.0 (2005) à 1.3 (juillet 2025). [https://www.omg.org/spec/XTCE](https://www.omg.org/spec/XTCE)
7. O'Hara, J. M. et Fleger, S., *Human-System Interface Design Review Guidelines* (NUREG-0700, Revision 3), US Nuclear Regulatory Commission, juillet 2020. [https://www.nrc.gov/reading-rm/doc-collections/nuregs/staff/sr0700/r3/index.html](https://www.nrc.gov/reading-rm/doc-collections/nuregs/staff/sr0700/r3/index.html)
8. Hartmann, C., Patsch, E., Sabath, D., Bruder, C., Schulze-Kissing, D. et Verspohl, I.-W., « Columbus Ground Systems: What Current Operator Interfaces Can Teach Us About Efficiency, Effectivity and Worker Satisfaction for Future Astronautical Exploration Missions », *18th International Conference on Space Operations (SpaceOps 2025)*, Montréal, 2025. [https://elib.dlr.de/220842/1/SpaceOps2025-Paper-Investigating%20UX-UI%20design%20for%20Columbus%20Operations_FIN1.pdf](https://elib.dlr.de/220842/1/SpaceOps2025-Paper-Investigating%20UX-UI%20design%20for%20Columbus%20Operations_FIN1.pdf)
9. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 octobre 2025, clauses 5.5.2 (télécommandes critiques) et 5.5.4 (vérification des télécommandes). [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
10. ESA ESOC, « Services and software » (page web listant les logiciels de l'ESOC disponibles sous licence, dont MICONYS/SCOS-2000, SIMULUS et GODOT), European Space Agency. [https://esoc.esa.int/services-software](https://esoc.esa.int/services-software)
11. Space Applications Services, site web de Yamcs : page d'accueil et page « About ». [https://yamcs.org/](https://yamcs.org/) et [https://yamcs.org/about](https://yamcs.org/about)
12. Yamcs, « Mission Database », *Yamcs Server Manual*. [https://docs.yamcs.org/yamcs-server-manual/mdb/](https://docs.yamcs.org/yamcs-server-manual/mdb/)
13. OpenC3, *OpenC3 COSMOS* (dépôt de sources et README). [https://github.com/OpenC3/cosmos](https://github.com/OpenC3/cosmos)
14. OpenC3, *OpenC3 Builder's License* (LICENSE.md). [https://github.com/OpenC3/cosmos/blob/main/LICENSE.md](https://github.com/OpenC3/cosmos/blob/main/LICENSE.md)
15. NASA Ames Research Center, *Open MCT* (page du projet). [https://nasa.github.io/openmct/](https://nasa.github.io/openmct/)
16. NASA, *Open MCT* (dépôt de sources, README et documentation de l'API ; Apache License 2.0). [https://github.com/nasa/openmct](https://github.com/nasa/openmct)
17. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, chapitre 17.

**Pour aller plus loin.** Deux normes des industries de procédé traitent en profondeur des vues de console et de la gestion des alarmes. Elles ne sont pas librement accessibles, et rien dans ce chapitre n'en est tiré :

- International Society of Automation, *Human Machine Interfaces for Process Automation Systems* (ANSI/ISA-101.01-2015), 2015.
- International Society of Automation, *Management of Alarm Systems for the Process Industries* (ANSI/ISA-18.2-2016), 2016.
