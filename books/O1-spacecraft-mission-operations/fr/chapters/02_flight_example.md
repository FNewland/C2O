# Chapitre 2 — L'exemple de vol : EOSAT-1 et son segment sol

> **Lectures préalables conseillées.** ECSS-E-ST-70C (*Ground systems and operations*), annexe E (contenu du manuel utilisateur du segment spatial) ; ECSS-E-ST-70-11C Rev.1 (*Space segment operability*), ses exigences relatives aux modes et son article 5.7.5 (gestion des pannes à bord). Ce chapitre suppose acquis les chapitres de conception des sous-systèmes de *Conception concourante d'engins spatiaux* (puissance et thermique, contrôle d'attitude, télécommunications, structures, propulsion et gestion de bord) ainsi que son chapitre sur le segment sol ; il ne répète pas comment un sous-système est dimensionné, seulement comment il est piloté. Le chapitre 1 explique pourquoi ce livre fait voler EOSAT-1. Chaque valeur de ce chapitre provient de la configuration du simulateur d'EOSAT-1 consignée dans le journal des valeurs du livre, ou est calculée à partir d'elle.

Avant de pouvoir piloter un engin spatial, un contrôleur doit le connaître comme un pilote connaît un avion : chaque système qu'il peut voir, chaque interrupteur qu'il peut actionner et chaque façon dont la machine peut se retourner contre lui, sans aller jusqu'au dernier boulon. Ce chapitre présente EOSAT-1 sous cet angle. Il décrit le satellite dans son ensemble, puis prend chaque sous-système à tour de rôle et répond à trois questions : que surveille l'opérateur, que commande-t-il, et qu'est-ce qui tombe en panne ? Il décrit ensuite les modes du satellite et les transitions entre eux, l'orbite et les passages qu'elle offre, les cinq stations sol et le reste du segment sol, ainsi que l'échelle de débits de télémesure qui décide de ce que l'équipe peut voir et descendre à chaque passage. À la fin, le lecteur devrait pouvoir s'asseoir à n'importe quelle console d'EOSAT-1 et savoir ce que signifient les valeurs qui s'y affichent.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Décrire la mission, l'orbite, la configuration et la redondance d'EOSAT-1, et situer chaque équipement que commande un opérateur
2. Pour chaque sous-système, énumérer la télémesure clé que surveille un opérateur, les principales commandes qu'il envoie et les défaillances auxquelles il doit être prêt, avec la fiche qui traite chacune
3. Suivre le satellite à travers ses phases de mission, son mode engin et les modes de ses sous-systèmes, et indiquer quelles transitions sont autonomes et lesquelles exigent une commande sol
4. Calculer les statistiques d'éclipses, de passages et d'intervalles qui structurent une journée d'exploitation d'EOSAT-1, et expliquer comment elles dépendent de l'ensemble de stations
5. Choisir le bon palier de l'échelle de débits de télémesure pour un passage et une activité donnés, et expliquer les conditions qui régissent chaque palier

---

## 2.1 EOSAT-1 en bref

EOSAT-1 est un CubeSat 6U qui surveille les courants océaniques et les eaux côtières le long des côtes canadiennes. Son imageur multispectral observe la surface de la mer dans quatre bandes choisies pour la couleur de l'océan : bleu à 443 nm, vert à 560 nm, rouge à 665 nm et proche infrarouge à 865 nm. Les courants océaniques apparaissent comme des fronts de couleur de l'océan, de chlorophylle et de température de surface ; en photographiant les mêmes régions tous les quelques jours, la mission suit le déplacement de ces fronts.

Le satellite vole sur une orbite héliosynchrone d'altitude moyenne 513 km et franchit l'équateur vers le nord à environ 10 h 00 heure solaire locale. C'est une plateforme stabilisée trois axes, dotée d'ailes solaires déployables, d'un ordinateur de bord en redondance froide, d'une radio en bande S pour la télécommande et la télémesure, d'une balise distincte en ultra-haute fréquence (UHF) et d'un petit module de propulsion pour l'évitement des collisions, le maintien d'orbite et la poussée de retrait de service en fin de vie. Le tableau 2.1 rassemble les données dont un opérateur a le plus souvent besoin.

**Tableau 2.1** — Données clés d'EOSAT-1 (configuration du simulateur au référentiel du livre).

| Élément | Valeur |
|---|---|
| Format et masse | 6U ; 12,0 kg à sec ; 0,378 kg d'iode ; 12,378 kg en début de vie |
| Orbite | Héliosynchrone, altitude géodésique moyenne 513 km, inclinaison 97,39°, quasi circulaire |
| Période | 94,5 min ; 15,24 orbites par jour |
| Heure locale du nœud ascendant | Environ 10 h 00 (10 h 01 à l'époque de référence) |
| Éclipse | À chaque orbite, 33,2–35,2 min, toute l'année |
| Puissance | 0,438 m² de cellules (panneaux du corps et deux ailes sur un entraînement à un axe) ; batterie lithium-ion de 100 Wh, 28,8 V nominal ; bus non régulé |
| Attitude | Quatre roues de réaction, trois magnétocoupleurs ; deux senseurs stellaires, un magnétomètre, trois gyromètres, six senseurs solaires grossiers, récepteur GPS |
| Propulsion | Propulseur ionique à grilles à iode, 0,80 mN ; environ 354 m/s d'incrément de vitesse idéal sur la pleine charge d'iode |
| Gestion de bord | Paire d'ordinateurs de bord en redondance froide ; double bus de données ; mémoire de masse avec magasins de paquets ; magasin d'images de 20 000 Mo |
| Radio | Transpondeur en bande S en redondance froide : liaison montante 2025 MHz à 4 kbit/s ; liaison descendante 2200 MHz à 1, 16 ou 128 kbit/s. Balise UHF : 437,5 MHz, 1 kbit/s, 1 W |
| Charge utile | Imageur à balayage de type *pushbroom* à quatre bandes avec plan focal cryorefroidi ; distance d'échantillonnage au sol d'environ 33 m et fauchée de 273 km à 513 km |
| Segment sol | Cinq stations en bande S : Svalbard, Inuvik et Iqaluit dans l'Arctique ; Troll et O'Higgins dans l'Antarctique |
| Exploitation | Sept postes de console ; 73 procédures d'exploitation |

*[Source : journal des valeurs (Orbit, Mass and propulsion, Battery and bus, Unit powers, TM rate ladder and link, Positions, Procedures) ; mission.yaml (bandes de la charge utile) ; manual/06_payload.md §2 (distance d'échantillonnage au sol et fauchée)]*

### 2.1.1 Configuration et axes

Le repère de l'opérateur est le repère lié au corps du satellite. Dans l'attitude nominale, le satellite pointe sa face −Z vers la Terre (nadir) et sa face +Z vers le zénith ; +X est dirigé selon le vecteur vitesse et +Y selon la normale à l'orbite, ce qui complète un trièdre direct.

Les équipements auxquels pense un opérateur sont montés sur des faces précises, et cette disposition explique une bonne part du comportement opérationnel.

- L'**imageur** et son radiateur sont sur la face nadir (−Z). C'est la seule face sans cellules solaires.
- Les deux **senseurs stellaires** sont sur la face zénith (+Z), de sorte qu'aucun ne regarde la Terre en pointage nominal. Le second est incliné de 45° vers +Y, le côté qui reste à l'abri du Soleil sur cette orbite.
- Des **panneaux solaires montés sur le corps** couvrent les cinq autres faces. Les deux **ailes déployables** sont sur les faces +Y et −Y, sur un entraînement commun qui les fait tourner autour de l'axe Y pour suivre le Soleil.
- Les **antennes en bande S** sont deux antennes patch hémisphériques, l'une sur +Z, l'autre sur −Z ; ensemble, elles sont quasi omnidirectionnelles, de sorte que la liaison survit à un culbutage.
- L'**antenne GPS** est sur +Z ; le magnétomètre est à l'extrémité d'un court mât ; une tête de **senseur solaire grossier** équipe chacune des six faces.

<!-- FIG: Isometric line drawing of the EOSAT-1 6U body with both solar wings deployed, body axes drawn (+X velocity, +Y orbit normal and wing drive axis, +Z zenith, -Z nadir) and labels: imager aperture and radiator (-Z), two star trackers (+Z, ST2 canted 45 deg towards +Y), GPS antenna (+Z), S-band patches (+Z and -Z), UHF beacon whip, magnetometer boom, coarse Sun sensor heads (one per face), solar array drive, propulsion module with thrust axis along +X. Arrows to Earth (nadir) and Sun (on the -Y side, beta -21 to -31 deg). Data source: sim/configs/eosat1/manual/00_mission_overview.md §4.1, manual/02_aocs.md §2.1, subsystems/ttc.yaml sband_antennas, subsystems/prop.yaml thrust_axis. House style. -->

![Figure 2.1](figures/out/fig_b2_02_1_eosat1_axes.png)

**Figure 2.1** — EOSAT-1 dans son attitude nominale, avec les axes du corps et les équipements que commande un opérateur. Le Soleil reste du côté −Y toute l'année : c'est pourquoi la face +Y est la face froide et pourquoi le second senseur stellaire est incliné vers elle.

### 2.1.2 Redondance

EOSAT-1 est en redondance froide là où une panne simple mettrait fin à la mission et où l'équipement peut être doublé à un coût acceptable. L'ordinateur de bord, le transpondeur en bande S et la chaîne de distribution de puissance ont chacun un équipement de secours, hors tension jusqu'à ce que le sol (ou, pour le transpondeur, la minuterie de perte de commande) le sélectionne. Les quatre roues de réaction sont disposées de sorte que trois d'entre elles, quelles qu'elles soient, puissent contrôler les trois axes. Deux senseurs stellaires se partagent la référence d'attitude.

Trois équipements n'ont pas de secours, et l'opérateur doit savoir lesquels : le magnétomètre, le bloc gyrométrique et le module de propulsion. La perte du magnétomètre aveugle la loi d'amortissement des vitesses angulaires et la décharge magnétique du moment cinétique, sans aucun basculement possible ; la seule réponse possible est de continuer dans un mode d'attitude dégradé. Ce type de connaissance, quels équipements sont des points de défaillance uniques et ce que signifie leur perte, a sa place sur la première page des notes d'un opérateur.

*[Source : manual/00_mission_overview.md §4.3 ; manual/02_aocs.md §2.1.1 et §2.2 ; journal des valeurs (roues de réaction)]*

---

## 2.2 Comment lire les sections consacrées aux sous-systèmes

Chaque section consacrée à un sous-système répond aux mêmes questions dans le même ordre : ce qu'il est (juste assez de conception pour donner un sens à la télémesure), ce que vous surveillez, ce que vous commandez et ce qui tombe en panne, avec la fiche qui traite chaque défaillance. Les noms de paramètres comme eps.bat_soc et les noms de commandes comme EPS_POWER_ON sont les identifiants propres d'EOSAT-1, employés sur les fiches et les synoptiques. Les limites sont données sous forme de bandes jaune (avertir) et rouge (agir) ; le chapitre 6 explique comment le sol les traite et l'annexe B donne la référence complète. La raison pour laquelle chaque sous-système est conçu comme il l'est relève de *Conception concourante d'engins spatiaux* et, pour la radio, de *Signals from Orbit* (« Les signaux venus de l’orbite »).

---

## 2.3 Puissance

### 2.3.1 Ce qu'elle est

Cinq panneaux montés sur le corps offrent 0,198 m² de cellules avec les ailes repliées ; les deux ailes, sur un entraînement à un axe qui les oriente pour suivre le Soleil, portent le total à 0,438 m². Une batterie lithium-ion de 100 Wh composée de huit éléments en série stocke l'énergie ; sa tension à vide va de 24,0 V batterie vide à 33,6 V batterie pleine, 28,8 V nominal. Le bus n'est pas régulé : il suit la batterie, plafonné à 33,4 V. Un module de distribution de puissance commute les charges par neuf lignes. Les lignes de l'ordinateur et du récepteur ne sont pas commutables, de sorte que le satellite peut toujours réfléchir et écouter ; les sept autres (émetteur, charge utile, refroidisseur, deux réchauffeurs, roues, propulsion) sont commutées par commande et sont toutes coupées à la mise sous tension.

À la pire saison et en fin de vie, les générateurs produisent 45,1 W en moyenne sur une orbite et la configuration nominale consomme 22,9 W, ce qui laisse une marge confortable pour une prise de vue à rapport cyclique limité. La prise de vue continue consomme 46,1 W et vide la batterie en moins d'une journée.

*[Source : journal des valeurs (Battery and bus ; Unit powers ; Power profiles, cas du bêta le plus défavorable) ; manual/01_eps.md §2.1–§2.3]*

### 2.3.2 Ce que vous surveillez

L'opérateur puissance surveille quatre choses : la batterie, le bus, l'équilibre entre production et consommation, et les lignes.

**Tableau 2.2** — Télémesure clé de puissance et limites du système de contrôle de mission.

| Paramètre | Ce qu'il vous dit | Bande jaune | Bande rouge |
|---|---|---|---|
| État de charge de la batterie (eps.bat_soc) | L'énergie dans la batterie, en pourcentage | 25–100 % | 15–100 % |
| Tension de la batterie (eps.bat_voltage) | Tension aux bornes ; suit l'état de charge et la charge électrique | 25,9–33,8 V | 24,6–34,3 V |
| Tension du bus (eps.bus_voltage) | La tension que voit chaque charge ; les limites basses sont les niveaux de protection de bord | 28,4–34,0 V | 27,7–34,6 V |
| Température de la batterie (eps.bat_temp) | Température des éléments ; la charge est inhibée si elle est trop chaude ou trop froide | 2–40 °C | 0–45 °C |
| Profondeur de décharge (eps.bat_dod) | Jusqu'où chaque éclipse décharge la batterie | 0–60 % | 0–80 % |
| Puissance produite et consommée (eps.power_gen, eps.power_cons) | L'équilibre sur l'orbite ; un déficit durable révèle un problème de configuration ou de générateur | — | — |
| Indicateur d'éclipse | Le satellite est-il dans l'ombre ? | — | — |
| Niveau de délestage et états des lignes | Jusqu'où le satellite est descendu dans l'ordre de délestage ; quelles lignes sont alimentées | — | — |

*[Source : journal des valeurs (Key limits, MCS) ; mcs/limits.yaml ; manual/01_eps.md §4]*

Les limites de tension du bus ont été choisies pour coïncider avec les niveaux de protection sur lesquels le satellite agit lui-même, de sorte que l'alarme que voit l'opérateur et l'action que prend le satellite surviennent ensemble. Le tableau 2.3 énumère ces niveaux.

**Tableau 2.3** — Protection du bus et délestage à bord d'EOSAT-1.

| Tension du bus | État de charge équivalent (courbe de tension à vide linéaire) | Réponse de bord |
|---|---|---|
| 28,4 V | 45,8 % | Indicateur de sous-tension ; délestage de la ligne charge utile |
| 27,8 V | — | Délestage du refroidisseur du plan focal |
| 27,7 V | 38,5 % | Mode survie du sous-système de puissance |
| 27,2 V | — | Délestage de la ligne émetteur |
| 26,5 V | — | Délestage de la ligne roues de réaction |
| 26,1 V | 21,9 % | Mode survie d'attitude ; délestage de la ligne propulsion |
| 25,9 V | 19,8 % | Cascade de sous-tension |
| 34,0 V | — | Indicateur de surtension |

*[Source : journal des valeurs (Bus level rows ; On-board load-shed order and levels) ; simulation.yaml eps.bus_protection et eps.load_shed]*

L'ordre de délestage va de la charge la moins essentielle à la plus essentielle : charge utile, refroidisseur, émetteur, roues, propulsion. La propulsion est délestée en dernier à dessein, car la perte de sa ligne au milieu d'une poussée déclenche un abandon de la poussée à bord. L'émetteur est délesté avant les roues : un satellite en sous-tension profonde perd donc sa liaison descendante en bande S alors qu'il pointe encore. La balise UHF, sur la ligne non commutable du récepteur, continue d'émettre, et c'est ainsi que l'équipe sait que l'ordinateur est toujours vivant.

### 2.3.3 Ce que vous commandez

- **Mise sous tension et hors tension des lignes** (EPS_POWER_ON, EPS_POWER_OFF), par numéro de ligne. La fiche de mise sous tension séquentielle de la LEOP (LEOP-007) est la première occasion d'alimenter chaque ligne commutable.
- **Délestage d'urgence** (EPS_EMERGENCY_LOAD_SHED) par niveaux : le niveau 1 déleste la charge utile, le niveau 2 y ajoute le refroidisseur, le niveau 3 y ajoute l'émetteur et fait donc taire la liaison descendante en bande S du satellite. Le délestage ne fait jamais que couper des lignes ; les rétablir est le travail de l'opérateur, ligne par ligne.
- **Déploiement des ailes** (EPS_DEPLOY_WING), une fois par aile, pendant la LEOP. Le déploiement prend environ 30 s par aile et il est confirmé par un indicateur d'état et par une hausse du courant du panneau correspondant.
- **Réchauffeurs** (par les commandes thermiques du §2.6).

### 2.3.4 Ce qui tombe en panne

**Tableau 2.4** — Pannes de puissance et fiches qui les traitent.

| Panne | Premier indice | Fiche |
|---|---|---|
| Sous-tension du bus | Tension du bus inférieure à 28,4 V ; ligne charge utile délestée | CTG-001 Délestage sur sous-tension |
| Délestage progressif | Niveau de délestage en hausse ; plusieurs lignes coupées | CTG-023 Délestage progressif |
| Mode survie du sous-système de puissance | Bus inférieur à 27,7 V ; événement de mode survie | CTG-005 Mode survie EPS |
| Dégradation du générateur solaire ou panne d'entraînement | Production inférieure à la prévision ; angle d'entraînement figé, ou courants des ailes présentant une ondulation d'une période par orbite | CTG-009 Dégradation du générateur solaire |
| Perte d'un panneau ou d'une aile | Courant d'un panneau nul en plein soleil | CTG-024 Traitement de la perte d'un panneau solaire |
| Surintensité sur une ligne | Indicateur de déclenchement sur surintensité ; ligne coupée | CTG-012 Traitement d'une surintensité |
| Défaillance d'un élément de batterie | Sauts de tension incohérents avec l'état de charge | CTG-013 Défaillance d'un élément de batterie |
| Perte totale d'alimentation | Perte de la bande S ; balise seule, ou rien | EMG-002 Perte totale d'alimentation |

Deux pannes du générateur se ressemblent. Avec l'entraînement coupé, les panneaux du corps produisent encore 15–18 W en plein soleil (exactement zéro signifierait la perte totale du générateur) ; avec l'entraînement bloqué, son angle se fige et les ailes perdent environ un tiers de leur production moyenne sur l'orbite, avec une ondulation d'une période par orbite. Les réponses diffèrent : le diagnostic compte.

*[Source : procedures/procedure_index.yaml ; manual/01_eps.md §2.1 (cas de panne de l'entraînement) et §8]*

---

## 2.4 Attitude

### 2.4.1 Ce qu'elle est

Le système de contrôle d'attitude et d'orbite (SCAO, position AOCS sur la console) mesure au moyen de deux senseurs stellaires, de trois gyromètres, d'un magnétomètre, de six senseurs solaires grossiers et d'un récepteur GPS, et agit au moyen de quatre roues de réaction disposées en pyramide et de trois magnétocoupleurs, qui amortissent les vitesses angulaires après la séparation et déchargent le moment cinétique des roues en s'appuyant sur le champ terrestre. Les roues tournent à une vitesse de polarisation de 1200 tr/min, deux dans chaque sens pour un moment cinétique net nul, et sont limitées à 5500 tr/min ; à mesure que les couples d'environnement accumulent du moment cinétique, elles sont désaturées sur commande, ou automatiquement lorsque l'enveloppe de moment cinétique dépasse son seuil.

### 2.4.2 Modes

Le SCAO compte dix modes. Le tableau 2.5 les énumère avec la puissance consommée par l'ensemble dans chacun et, lorsqu'elle est définie, la précision de pointage atteinte.

**Tableau 2.5** — Modes d'attitude d'EOSAT-1.

| Code | Mode | Ce qu'il fait | Puissance de l'ensemble | Pointage (1σ) |
|---|---|---|---|---|
| 0 | OFF | Aucun contrôle ; capteurs et actionneurs hors tension | 1 W | — |
| 1 | SAFE_BOOT | Stabilisation après un amorçage de l'ordinateur ; aucun actionnement | 2,5 W | — |
| 2 | DETUMBLE | Amortissement des vitesses angulaires par les magnétocoupleurs | 4 W | — |
| 3 | COARSE_SUN | Pointage solaire au moyen des senseurs solaires, du magnétomètre et des magnétocoupleurs ; l'attitude de sécurité | 4 W | 1,5° |
| 4 | NOMINAL | Suivi du nadir sur senseurs stellaires et roues | 9 W | 0,02° |
| 5 | FINE_POINT | Pointage de haute précision pour la prise de vue ; n'est atteint que lorsque ses conditions préalables sont remplies | 15 W | 0,007° |
| 6 | SLEW | Manœuvre à vitesse limitée vers une attitude commandée | 12 W | 0,1° |
| 7 | DESAT | Décharge du moment cinétique par magnétocoupleurs, attitude maintenue | 6 W | 0,05° |
| 8 | ECLIPSE | Maintien du nadir sur gyromètres seuls, sans mise à jour par les senseurs stellaires | 7 W | 0,05° |
| 9 | INERTIAL | Maintien d'une attitude inertielle fixe (étalonnage, manœuvres) | 9 W | 0,02° |

*[Source : journal des valeurs (AOCS suite power and pointing per mode ; AOCS mode codes) ; aocs/aocs_mode_codes.yaml ; manual/02_aocs.md §3]*

Certaines transitions sont autonomes et d'autres exigent une commande sol, et l'opérateur doit savoir lesquelles. Après un amorçage de l'ordinateur, le SCAO passe de lui-même de SAFE_BOOT à DETUMBLE. Il quitte DETUMBLE pour COARSE_SUN de lui-même dès que la vitesse angulaire du corps est restée inférieure à 0,5°/s pendant 30 s, et quitte COARSE_SUN dès que l'erreur solaire est restée inférieure à 15° pendant 60 s, avec des senseurs solaires valides et un senseur stellaire en service. Il entre automatiquement en ECLIPSE quelques secondes après l'entrée dans l'ombre et en ressort à la sortie d'éclipse. Le pointage fin n'est atteint que sur commande, et la commande est refusée si un contrôle d'aptitude n'est pas satisfait. Une entrée en mode survie, depuis n'importe quel état, ramène le SCAO en COARSE_SUN.

*[Source : subsystems/aocs.yaml control.transitions ; manual/02_aocs.md §3.1]*

### 2.4.3 Ce que vous surveillez

L'opérateur attitude surveille le mode, l'erreur de pointage, les vitesses angulaires du corps, les vitesses et les températures des roues, l'enveloppe de moment cinétique et la santé de chaque capteur. L'erreur de pointage (aocs.att_error) a une bande jaune de ±1° et une bande rouge de ±2° ; la charge utile exige bien mieux, et la prise de vue a donc sa propre condition préalable, plus stricte (§2.8). Les vitesses des roues ont une bande jaune de ±5000 tr/min et une bande rouge à la limite de ±5500 tr/min. Les températures des roues ont une bande jaune de 0 à 60 °C et une bande rouge de −5 à 70 °C.

### 2.4.4 Ce que vous commandez

Les changements de mode (AOCS_SET_MODE) ; la désaturation (AOCS_DESATURATE) ; l'activation et la désactivation de chaque roue ; la sélection du senseur stellaire ; le contrôle d'aptitude au pointage fin ; l'étalonnage des gyromètres ; et les basculements d'attitude vers une attitude cible. Pendant la mise en service, le SCAO est mis en route équipement par équipement, les capteurs avant les actionneurs, et chaque étape est une décision GO/NO-GO (chapitre 15).

### 2.4.5 Ce qui tombe en panne

**Tableau 2.6** — Pannes d'attitude et fiches qui les traitent.

| Panne | Premier indice | Fiche |
|---|---|---|
| Anomalie SCAO générale ; changement de mode inattendu | Mode différent du mode commandé ; erreur de pointage en hausse | CTG-002 Reprise après anomalie SCAO |
| Anomalie de roue de réaction | Vitesse, courant ou température hors de la plage habituelle ; survitesse | CTG-007 Anomalie de roue de réaction |
| Panne d'un senseur stellaire | Senseur qui ne suit plus ; repli sur l'autre senseur | CTG-008 Panne du senseur stellaire |
| Perte de plusieurs capteurs | Indicateurs de validité des capteurs qui tombent | CTG-025 Reprise après perte de capteur SCAO |
| Actionneur bloqué | Vitesse d'une roue constante malgré les commandes | CTG-007 Anomalie de roue de réaction (déclencheur roue bloquée) |
| Défaillance d'un gyromètre | Vitesses angulaires incohérentes avec les senseurs stellaires | CTG-029 Reprise après défaillance d'un gyromètre |
| Grand saut d'horloge après une synchronisation GPS | Le SCAO retombe en SAFE_BOOT | CTG-027 Synchronisation temporelle GPS et reprise SCAO |
| Perte d'attitude | Vitesses angulaires au-delà des limites ; culbutage | EMG-005 Perte d'attitude |

Le cas du saut d'horloge montre comment les sous-systèmes sont couplés : la solution d'attitude dépend du temps, si bien qu'une synchronisation GPS qui déplace l'horloge de plus de 5 s fait retomber le SCAO en SAFE_BOOT. L'opérateur qui a synchronisé l'horloge a provoqué un événement d'attitude (chapitre 3).

*[Source : procedures/procedure_index.yaml ; manual/12_time_and_clocks.md §7]*

---

## 2.5 Propulsion

### 2.5.1 Ce qu'elle est

Un propulseur ionique à grilles de la classe NPT30-I2 stocke 0,378 kg d'iode à l'état solide dans un réservoir chauffé ; rien à bord n'est sous pression. Chauffé à 80–100 °C, l'iode donne une vapeur de quelques kilopascals qu'une décharge radiofréquence ionise, et deux grilles accélèrent les ions ; l'un des deux neutraliseurs à filament empêche le satellite de se charger. La poussée est de 0,80 mN selon +X à 60 W, avec une impulsion spécifique de conception de 1165 s, et l'incrément de vitesse idéal sur la pleine charge est d'environ 354 m/s. Le propulseur sert à l'évitement des collisions, à une compensation limitée de la traînée et au retrait de service : la décroissance naturelle depuis 513 km est trop lente pour la règle de retrait de service, si bien que la mission se termine par environ 460 arcs de 20 minutes, répartis sur environ 30 jours, qui abaissent le périgée de 513 km à 390 km (35,6 m/s), et à partir de la mi-mission au moins 40 m/s, 170 h de durée de poussée et 500 allumages lui restent réservés (chapitres 9 et 19). À cette poussée, une manœuvre est un long arc, et les ressources rares sont la durée de poussée, le nombre d'allumages et la puissance disponible de jour, plus que l'iode.

*[Source : subsystems/prop.yaml (charge d'iode, poussée, impulsion spécifique, puissance de poussée, axe de poussée ; valeurs de retrait et de réserve dans les notes du bilan d'incrément de vitesse du fichier) ; docs/compliance/EOSAT1_IODINE_BASELINE.md]*

### 2.5.2 Ce que vous surveillez et commandez

L'opérateur propulsion surveille la température du réservoir (bande jaune −20 à 105 °C, rouge −30 à 110 °C), l'iode restant, les états des neutraliseurs, le courant de faisceau et la tension de grille pendant la poussée, l'incrément de vitesse accumulé pendant un arc, et l'état d'armement avec sa liste d'inhibitions.

Un arc est délibérément difficile à lancer. Le réservoir d'iode doit d'abord être chauffé à au moins 80 °C, ce qui prend environ 12 minutes avec le réchauffeur de 20 W, puis le réchauffeur est confié à son thermostat 85/95 °C. L'arc est ensuite chargé (PROP_SET_BURN), le système de propulsion est armé avec un code d'armement (PROP_ARM), et alors seulement l'arc peut être exécuté ; un allumage de 60 s précède la poussée. L'armement doit suivre le chargement dans un délai de 300 s, faute de quoi il est refusé et l'arc doit être rechargé. L'armement est refusé si l'un des verrouillages n'est pas satisfait : réservoir entre 80 et 110 °C, au moins 19 g d'iode, un neutraliseur sain sélectionné, attitude en NOMINAL, FINE_POINT ou INERTIAL avec une erreur inférieure à 2°, état de charge d'au moins 45 %, phase d'exploitation courante déclarée et satellite au soleil. Une fois l'arc lancé, il est abandonné d'office si l'erreur d'attitude dépasse 2°, si le réservoir tombe sous 75 °C ou dépasse 110 °C, si le satellite entre en éclipse, si le neutraliseur sélectionné tombe en panne ou si l'arc dure plus de 1800 s. Une entrée en mode survie désarme toujours la propulsion.

C'est la commande en deux temps telle que la norme d'opérabilité l'entend : aucune commande isolée, envoyée au mauvais moment, ne peut faire fonctionner le propulseur. Le chargement d'une poussée et l'armement sont deux des cinq commandes que la base de données d'EOSAT-1 classe critiques (chapitre 6).

*[Source : subsystems/prop.yaml (verrouillages, fenêtre d'armement, limites d'abandon) ; monitoring/s19_rules.yaml (abandons d'arc et désarmement en mode survie) ; mcs/limits.yaml (limites de prop.tank_temp) ; commands/tc_catalog.yaml (criticité)]*

### 2.5.3 Ce qui tombe en panne

Les anomalies de propulsion (perte d'iode, neutraliseur défaillant, court-circuit de grille ou allumage manqué, réservoir trop chaud, arc abandonné) sont traitées par CTG-028. Le satellite réagit d'abord à bord : un réservoir hors plage ou une grande erreur d'attitude pendant un arc provoquent son abandon, un réservoir en surchauffe coupe son réchauffeur, et une perte d'iode détectée positionne l'inhibition de la propulsion. Le travail de l'opérateur est de comprendre pourquoi le satellite a agi et de décider si le propulseur peut être réutilisé.

---

## 2.6 Thermique

### 2.6.1 Ce qu'elle est

Le contrôle thermique d'EOSAT-1 est surtout passif : revêtements de surface, emplacement de chaque équipement, et le fait que la température de chaque équipement suit la puissance qu'il dissipe. Un satellite qui déleste se refroidit. Trois réchauffeurs, chacun commandé par thermostat, protègent les équipements qu'on ne peut pas laisser refroidir.

**Tableau 2.7** — Réchauffeurs d'EOSAT-1.

| Réchauffeur | Puissance | Thermostat marche / arrêt | Rôle |
|---|---|---|---|
| Batterie | 8 W | 5 °C / 10 °C | Maintenir les éléments au-dessus de leur limite de charge, surtout en sortie d'éclipse |
| Ordinateur de bord | 4 W | −10 °C / −5 °C | Réchauffeur de survie pour les longs délestages et les saisons froides |
| Réservoir d'iode du propulseur | 20 W | 85 °C / 95 °C | Chauffe avant un arc |

*[Source : journal des valeurs (Unit powers: heaters) ; subsystems/tcs.yaml]*

Le refroidisseur de plan focal de 15 W appartient à la charge utile (§2.8), mais il est surveillé par la console Puissance et thermique, car c'est la plus grosse charge individuelle. Comme l'angle bêta reste entre −20,8° et −31,2° toute l'année, le Soleil est toujours du côté −Y et la face +Y ne le voit jamais ; la batterie est montée sur cette paroi froide.

### 2.6.2 Ce que vous surveillez et commandez

Température de la batterie (jaune 2–40 °C, rouge 0–45 °C), température de l'ordinateur (jaune −10 à 60 °C, rouge −20 à 70 °C), température du plan focal, températures des panneaux et états des réchauffeurs. Les températures des panneaux sont informatives mais ne déclenchent aucune action de bord ; elles servent à corréler le modèle thermique pendant la mise en service et à anticiper le comportement des équipements internes après un changement d'attitude.

L'opérateur met les réchauffeurs en marche et à l'arrêt (en passant outre les thermostats lorsqu'une procédure l'exige) et, en contingence, peut choisir une attitude qui réchauffe ou refroidit une face. En mode survie, l'attitude de pointage solaire assure elle-même un certain réchauffement passif.

### 2.6.3 Ce qui tombe en panne

Un réchauffeur bloqué en marche fait monter la température de la batterie et gaspille de la puissance ; un réchauffeur en circuit ouvert laisse la batterie refroidir sous sa limite en éclipse. Les deux cas sont traités par CTG-004 (dépassement thermique), dont la première étape consiste à couper le réchauffeur et, en cas d'échec, à couper sa ligne d'alimentation. Une température qui monte sans cause connue est traitée comme un emballement thermique, EMG-006. Un long délestage est le danger thermique lent : avec seuls l'ordinateur et le récepteur alimentés, l'ensemble du satellite se refroidit de 15–25 K et, en saison froide, l'ordinateur s'approche de la consigne de son réchauffeur. La règle est de garder les lignes des réchauffeurs alimentées chaque fois que le bilan de puissance le permet.

*[Source : manual/03_tcs.md §3.3, §4 et §9 ; procedures/procedure_index.yaml]*

---

## 2.7 Gestion de bord et radio

### 2.7.1 L'ordinateur de bord

EOSAT-1 possède deux ordinateurs de bord identiques, l'un alimenté et l'autre en attente froide, tous deux alimentés par la ligne non commutable de l'ordinateur et reliés à chaque sous-système par un double bus de données. Chaque démarrage commence dans un **chargeur d'amorçage**, un petit programme protégé qui accepte un jeu restreint de télécommandes et n'émet que le rapport balise ; le logiciel de vol, l'**application**, est lancé depuis lui. À la première mise sous tension après la séparation, le chargeur d'amorçage attend que le sol commande l'amorçage de l'application ; après un redémarrage ultérieur, il le tente de lui-même après un court délai, sauf inhibition. Un chien de garde matériel réinitialise l'ordinateur si l'application cesse de répondre et, après trois réinitialisations consécutives, l'ordinateur reste dans le chargeur d'amorçage et attend le sol.

L'opérateur doit distinguer quel logiciel tourne et dans quel mode il se trouve. L'indicateur d'image logicielle (obdh.sw_image) vaut 0 pour le chargeur d'amorçage et 1 pour l'application ; le mode de l'ordinateur (NOMINAL, SAFE ou EMERGENCY) n'est pas un indicateur d'amorçage et affiche SAFE après un redémarrage. Dans le chargeur d'amorçage, seule une courte liste de commandes est acceptée (amorçage de l'application, redémarrage, basculement d'ordinateur ou de bus, quelques commandes d'alimentation et d'émetteur pour le premier contact, essai de connexion, accès aux paramètres et déclaration de phase de mission) ; tout le reste est refusé avec un code d'échec qui l'indique.

*[Source : manual/04_obdh.md §2.1, §2.2, §3 ; manual/00_mission_overview.md §6.0]*

L'ordinateur enregistre la servitude, les événements, les paquets scientifiques et les alarmes dans quatre magasins de paquets pour la relecture (chapitre 3), conserve les images dans un magasin distinct de 20 000 Mo et entretient l'horloge de bord, qui repart de son origine après chaque réinitialisation du chargeur d'amorçage ; un redémarrage doit donc être suivi d'une synchronisation temporelle avant qu'on puisse se fier à une télécommande datée.

**Ce que vous surveillez :** l'image logicielle et l'état d'amorçage, le mode de l'ordinateur, le nombre de redémarrages et le temps de fonctionnement, la charge du CPU (jaune au-dessus de 85 %, rouge au-dessus de 98 %), les taux de remplissage des magasins, les compteurs d'erreurs du bus et les compteurs de télécommandes, qui comptent les commandes reçues, exécutées et rejetées. Un écart entre les commandes reçues et la somme des commandes exécutées et rejetées signifie qu'une commande s'est perdue à bord.

**Ce qui tombe en panne :** une réinitialisation par le chien de garde (CTG-010) ; un basculement sur l'ordinateur redondant (CTG-011) ; un ordinateur bloqué dans le chargeur d'amorçage (CTG-021) ; une panne du bus de données (CTG-017) ; un segment mémoire défaillant (CTG-016) ; un redémarrage non planifié pendant un passage (EMG-003).

### 2.7.2 La radio en bande S

Le transpondeur en bande S en redondance froide achemine tout sauf la balise. L'organisation de l'alimentation gardu satellite commandable : le récepteur est sur la ligne non commutable et toujours en marche, tandis que l'émetteur et l'amplificateur sont sur une ligne commutable que le satellite alimente pendant 300 s après chaque télécommande acceptée. Couper l'amplificateur ou délester sa ligne arrête toute la télémesure en bande S, mais le satellite écoute toujours. Les deux antennes patch sont libérées par un fil thermique pendant la LEOP, une seule fois et de façon irréversible, et leur déploiement est l'une des conditions du débit de télémesure le plus élevé (§2.12). Après 24 heures sans télécommande acceptée, le satellite bascule de lui-même sur l'autre transpondeur, et répète le basculement toutes les 24 heures jusqu'à ce qu'une commande passe.

*[Source : simulation.yaml ttc.auto_tx_hold_s ; subsystems/ttc.yaml (émetteurs, antennes) ; manual/05_ttc.md §2.1–§2.3 ; monitoring/s19_rules.yaml (règle de la minuterie de perte de commande)]*

### 2.7.3 La balise UHF

La balise est une radio distincte, la seconde du satellite : 437,5 MHz dans la bande des satellites de radioamateurs, 1 kbit/s, 1 W, par une antenne fouet omnidirectionnelle, qui transmet un court rapport de santé toutes les 30 s et rien d'autre. Elle est alimentée par la ligne non commutable du récepteur, de sorte qu'aucune commande de ligne d'alimentation ne peut la faire taire par erreur. Elle répond à la question clé d'un mauvais jour, à savoir si l'ordinateur est vivant, même lorsque l'émetteur en bande S est coupé ou en panne, et une simple station UHF universitaire ou de radioamateur peut l'entendre.

*[Source : subsystems/ttc.yaml, bloc beacon ; journal des valeurs (UHF beacon)]*

**Ce que vous surveillez sur la radio :** l'état de la liaison, la puissance du signal reçu, la marge de liaison, le débit de télémesure actif et le débit commandé (§2.12), les températures du transpondeur et de l'amplificateur (amplificateur jaune 0–55 °C, rouge −10 à 65 °C), l'état de marche de l'émetteur et l'état de la balise.

**Ce que vous commandez :** mise en marche et arrêt de l'émetteur et de l'amplificateur ; sélection du transpondeur ; débit de télémesure ; mode liaison descendante ; déploiement des antennes ; puissance de l'émetteur ; mise en marche et arrêt de la balise.

**Ce qui tombe en panne :** absence de télémesure au début d'un passage (CTG-019) ; perte de liaison pendant un passage (CTG-003) ; taux d'erreur binaire élevé (CTG-014) ; panne d'antenne d'une station sol (CTG-020, une fiche côté sol) ; perte de communication sur plusieurs passages (EMG-004). Dans chacun de ces cas, la première question est de savoir si la panne est au sol ou à bord. Le chapitre 10 développe ce tri.

---

## 2.8 Charge utile

### 2.8.1 Ce qu'elle est, et ses modes

L'imageur est un instrument à balayage de type *pushbroom* monté sur la face nadir, qui offre une distance d'échantillonnage au sol d'environ 33 m et une fauchée de 273 km à 513 km. Les images sont compressées à bord dans un rapport compris entre environ 2:1 (terre) et 8:1 (pleine mer) ; chaque trame brute fait 4 Mo. Un refroidisseur à cycle de Stirling qui consomme 15 W amène le détecteur de sa température de repos non refroidie d'environ +10 °C à la plage de prise de vue en environ 6,5 minutes et à sa consigne de −15 °C en environ 10 minutes ; comme 15 W est trop pour le laisser en marche, il ne fonctionne que pour préparer la prise de vue et pendant celle-ci.

La charge utile a quatre modes : OFF, STANDBY, IMAGING et CALIBRATION. Une séance de prise de vue se déroule ainsi : STANDBY ; refroidisseur en marche au moins dix minutes avant la fenêtre ; attente de l'indicateur d'aptitude ; IMAGING à la fenêtre ; STANDBY à la fin, ce qui coupe aussi le refroidisseur. La prise de vue n'est autorisée qu'avec l'attitude en NOMINAL ou FINE_POINT et une erreur de pointage inférieure à 0,5°, un état de charge d'au moins 40 %, de la place dans le magasin d'images et le plan focal prêt. Au-delà de 1° d'erreur de pointage, l'image est inutilisable, et la surveillance bord signale l'écart par un avertissement.

*[Source : manual/06_payload.md §2, §3, §3.2 ; journal des valeurs (Unit powers: payload and cooler ; image size ; payload mass memory)]*

### 2.8.2 Limites et aptitude sont deux choses distinctes

La charge utile enseigne une distinction qui traverse toute l'exploitation. Une **limite** répond à la question « le matériel est-il en bonne santé ? » ; une **condition d'aptitude** répond à « puis-je l'utiliser maintenant ? ». Les limites du plan focal encadrent ses deux états de repos légitimes, refroidi et non refroidi, de sorte qu'un détecteur non refroidi à +11 °C ne déclenche aucune alarme. Que le détecteur soit assez froid pour la prise de vue relève d'un indicateur distinct (payload.fpa_ready), qui n'est positionné que lorsque la boucle de refroidissement s'est stabilisée près de la consigne active et que le détecteur est à −3 °C ou moins. Un contrôleur qui déclenche la prise de vue sur une température mémorisée plutôt que sur l'indicateur se trompera chaque fois que la consigne aura été modifiée.

**Ce que vous surveillez :** le mode de la charge utile, la température du plan focal et l'indicateur d'aptitude, la puissance du refroidisseur, le nombre d'images, le taux de remplissage du magasin d'images, les erreurs de somme de contrôle.

**Ce que vous commandez :** le mode de la charge utile ; la mise en marche et l'arrêt du refroidisseur ; la consigne du refroidisseur ; la capture ; la suppression d'images ; l'étalonnage.

**Ce qui tombe en panne :** une charge utile qui ne répond pas ou se comporte hors de sa plage habituelle (CTG-006) ; une image corrompue, signalée par une erreur de somme de contrôle (CTG-015) ; un plan focal qui se réchauffe pendant la prise de vue, auquel une règle de bord répond en mettant la charge utile à l'arrêt ou en attente.

---

## 2.9 Modes et transitions

Un engin spatial a des modes à plusieurs niveaux, et un opérateur doit les garder tous à l'esprit en même temps. EOSAT-1 a trois niveaux qui comptent : la phase de mission, le mode engin et les modes des sous-systèmes.

### 2.9.1 La phase de mission

La phase de mission est un nombre que le satellite conserve à bord et transmet en télémesure. Elle indique où en est la mission, et elle conditionne ce que le satellite accepte de faire.

**Tableau 2.8** — Phases de mission d'EOSAT-1.

| Phase | Nom | Signification | Comment on y entre |
|---|---|---|---|
| 0 | PRE_SEPARATION | Sur le lanceur ; tout est éteint | À la mise sous tension |
| 1 | SEPARATION_TIMER | Séparé ; attente réglementaire en cours ; tout est encore éteint | Contacts de séparation |
| 2 | INITIAL_POWER_ON | Attente écoulée ; ordinateur et récepteur alimentés | Automatiquement, après 30 minutes |
| 3 | BOOTLOADER_OPS | Ordinateur dans le chargeur d'amorçage ; rapport balise uniquement | Automatiquement |
| 4 | LEOP | Application en cours d'exécution ; vérification séquentielle | Automatiquement, à l'amorçage de l'application |
| 5 | COMMISSIONING | Équipements en cours de vérification | Déclaration du sol (fin de LEOP-003) |
| 6 | NOMINAL | Déclaré opérationnel | Déclaration du sol (fin de COM-013) |

*[Source : manual/00_mission_overview.md §6.0 ; simulation.yaml phases.separation_timer_s ; procedures/procedure_index.yaml]*

Le satellite passe de lui-même à la phase 4 et retombe en phase 3 après tout redémarrage ; les phases 5 et 6 sont déclarées par le sol, et une déclaration à rebours exige un indicateur de forçage explicite. En dessous de la phase 4, seul le jeu de commandes du chargeur d'amorçage est accepté. En dessous de la phase 6, le mot de mode engin affiche SAFE quelle que soit la santé du satellite, le modèle de propagation des pannes au niveau système et deux règles d'attitude dont les déclencheurs constituent l'état normal d'un satellite non encore mis en service sont désarmés, et la propulsion ne peut pas être armée. Toutes les protections matérielles (batterie, bus, températures, redémarrages, bus de données) restent armées dans toutes les phases : c'est précisément pendant la LEOP qu'un satellite mal conduit vide sa batterie.

Le tableau 2.8 appelle une remarque. La minuterie de 30 minutes respecte le délai minimal de la CubeSat Design Specification avant le déploiement des antennes et des panneaux, mais la même spécification interdit toute émission moins de 45 minutes après le déploiement. La première émission de la balise d'EOSAT-1, environ 31 minutes après la séparation, constitue donc un écart par rapport à la CubeSat Design Specification Rev. 14.1. Le livre conserve la chronologie du simulateur et déclare ouvertement l'écart ; une mission réelle devrait respecter la règle, ce qui décale sa chronologie de LEOP d'environ 15 minutes, ou obtenir une dérogation de son fournisseur de lancement.

*[Source : manual/00_mission_overview.md §6.0–§6.1 ; manual/08_fdir.md §10.1 ; CubeSat Design Specification Rev. 14.1, exigences 2.4.4 et 2.4.5]*

### 2.9.2 Le mode engin

Le mot de mode engin (sat.mode) résume l'état de l'ensemble du véhicule en une seule valeur, et c'est ce qu'affiche l'en-tête de chaque console.

**Tableau 2.9** — Mot de mode engin d'EOSAT-1.

| Valeur | Mode | Signification |
|---|---|---|
| 0 | SAFE | Une réponse aux pannes de niveau survie est verrouillée, ou la phase est inférieure à 6 |
| 1 | NOMINAL | Mis en service, aucune contingence, pas de prise de vue |
| 2 | SCIENCE | Mis en service, aucune contingence, charge utile en prise de vue |
| 3 | EMERGENCY | Une réponse aux pannes de niveau urgence est verrouillée |

*[Source : manual/08_fdir.md §10.2]*

Aucune télécommande ne fixe le mode engin. Il est dérivé de la phase de mission, des verrous de gestion des pannes et de l'état de la charge utile ; on ne peut donc le modifier qu'en modifiant l'un d'eux.

### 2.9.3 Modes des sous-systèmes

Sous le mode engin, chaque sous-système a ses propres modes. Le tableau 2.10 les rassemble.

**Tableau 2.10** — Modes et états des sous-systèmes que suit un opérateur.

| Sous-système | Modes ou états | Commandé ou autonome |
|---|---|---|
| Ordinateur de bord | Image logicielle : chargeur d'amorçage ou application. Mode : NOMINAL, SAFE, EMERGENCY | Amorçage de l'application sur commande (la première fois) ou automatiquement après un redémarrage ; mode sur commande ou par la gestion des pannes |
| Attitude | Dix modes (tableau 2.5) | Mixte (§2.4.2) |
| Charge utile | OFF, STANDBY, IMAGING, CALIBRATION | Commande ; des règles de bord peuvent imposer OFF ou STANDBY |
| Radio | Transpondeur actif ; palier de télémesure (SAFE, LOW, HIGH) ; mode liaison descendante ; mode balise ; émetteur en marche ou à l'arrêt | Commande ; maintien automatique de l'émetteur après chaque commande ; basculement sur perte de commande |
| Puissance | Lignes alimentées ou coupées ; niveau de délestage ; mode du sous-système de puissance | Commande ; délestage à bord |
| Propulsion | SAFED, ARMED, FIRING, INHIBIT | Commande, avec verrouillages ; abandon et désarmement à bord |

### 2.9.4 Le mode survie

Le mode survie est l'état dans lequel le satellite se replie lorsque quelque chose ne va pas et que le sol n'est pas là. Il doit offrir un bilan de puissance positif dans toute attitude que le satellite peut atteindre, être sûr du point de vue thermique et commandable, et pouvoir être maintenu aussi longtemps qu'il faut au sol pour réagir.

Sur EOSAT-1, une entrée en mode survie met l'ordinateur en SAFE, commande le SCAO en COARSE_SUN, coupe la charge utile et son refroidisseur, déleste les charges non essentielles et garde les réchauffeurs essentiels sous thermostat. La télémesure continue au palier de routine de 16 kbit/s : le mode survie ne prive pas l'équipe de sa servitude. La gestion des pannes n'agit que pour mettre le satellite en sécurité ; le retour aux opérations nominales est toujours une décision du sol, prise après que la cause a été comprise (chapitre 17 et fiches du chapitre 18).

*[Source : manual/08_fdir.md §2.2 et §3 ; obcp/02_safe_mode_entry.yaml ; subsystems/ttc.yaml safe_tier]*

### 2.9.5 Les niveaux de gestion des pannes

La détection, l'isolation et la reprise des pannes (FDIR) d'EOSAT-1 opèrent à quatre niveaux, de portée croissante et de rapidité décroissante. La protection au niveau équipement, comme une ligne d'alimentation qui déclenche sur surintensité, agit en moins d'une seconde, dans le matériel. Les réponses au niveau sous-système, comme le thermostat d'un réchauffeur, agissent en quelques secondes. Les réponses au niveau système s'exécutent dans le logiciel de gestion des pannes de l'ordinateur : surveillance bord des paramètres par rapport aux limites, actions déclenchées par événement, changements de mode et délestage, en quelques dizaines de secondes. Le quatrième niveau est le sol : l'équipe de contrôle du vol, qui agit en quelques minutes à quelques heures au moyen de procédures. Le chapitre 3 décrit les services de surveillance bord et d'événement-action qui mettent en œuvre le niveau système, et le chapitre 17 traite les niveaux du point de vue de l'opérateur.

*[Source : manual/08_fdir.md §2.1]*

<!-- FIG: Layered state diagram of EOSAT-1 modes. Top band: mission phase 0 -> 1 -> 2 -> 3 -> 4 (autonomous, solid arrows) -> 5 -> 6 (ground declaration, dashed arrows), with "reboot" arrow from 4/5/6 back to 3. Middle band: spacecraft mode word SAFE / NOMINAL / SCIENCE / EMERGENCY with the conditions that select each (phase < 6 or safe latch; commissioned; imaging; emergency latch). Bottom band: AOCS modes OFF -> SAFE_BOOT -> DETUMBLE -> COARSE_SUN -> NOMINAL <-> ECLIPSE, with SLEW, DESAT, FINE_POINT, INERTIAL branching from NOMINAL; autonomous transitions solid with their thresholds (0.5 deg/s for 30 s; Sun error < 15 deg for 60 s; eclipse entry), commanded transitions dashed; "safe-mode entry" arrow from any AOCS mode to COARSE_SUN. Data source: manual/00_mission_overview.md §6.0, manual/08_fdir.md §10.2, subsystems/aocs.yaml control.transitions. House style. -->

![Figure 2.2](figures/out/fig_b2_02_2_mode_levels.png)

**Figure 2.2** — Les trois niveaux de modes d'EOSAT-1. La phase de mission avance d'elle-même jusqu'à la LEOP et, au-delà, par déclaration du sol ; le mot de mode engin est dérivé de la phase, des verrous de pannes et de l'état de la charge utile ; les modes du SCAO changent de façon autonome selon les vitesses angulaires, l'erreur solaire et l'éclipse, et sur commande pour le pointage, les basculements et la gestion du moment cinétique.

---

## 2.10 Orbite, éclipses et passages

### 2.10.1 L'orbite

L'orbite d'EOSAT-1 est définie par un jeu d'éléments à deux lignes dont l'époque est le 20 août 2026 à 12 h 00 UTC. Son moyen mouvement de 15,24 révolutions par jour donne une période de 94,49 minutes ; son inclinaison de 97,39° est la valeur héliosynchrone exacte pour ce moyen mouvement, de sorte que le plan de l'orbite tourne avec le Soleil et que l'heure locale du nœud ascendant reste proche de 10 h 00 pendant toute la mission. L'orbite est quasi circulaire, et l'altitude géodésique varie entre environ 503 et 530 km autour de sa moyenne de 513 km parce que la Terre n'est pas une sphère.

*[Source : journal des valeurs (Orbit : moyen mouvement du TLE, inclinaison, excentricité, altitude géodésique moyenne, période, T-0, LTAN)]*

Méfiez-vous des altitudes calculées à partir du demi-grand axe : environ 6872 km correspondent à 494 km au-dessus du rayon équatorial, mais pour une orbite polaire autour d'une Terre aplatie, la hauteur moyenne au-dessus de la surface est de 513 km. Retenez 513 km.

### 2.10.2 Éclipses

Comme l'orbite n'est pas aube–crépuscule, EOSAT-1 traverse l'ombre de la Terre à chaque orbite, toute l'année. Sur une année, l'angle bêta solaire reste entre −20,8° et −31,2°, ce qui donne une fraction d'éclipse de 0,351 à 0,372 : une éclipse de 33,2 minutes au bêta le plus grand et de 35,2 minutes au bêta le plus petit. Il n'y a pas de saison sans éclipse.

Les conséquences sont les mêmes en toute saison : un cycle de batterie à chaque orbite, une quinzaine par jour ; le mode ECLIPSE pris et quitté à chaque orbite, avec un bref éblouissement possible des senseurs stellaires en sortie d'éclipse ; des ailes qui se refroidissent jusqu'à environ 2 °C par minute dans l'ombre pendant que le réchauffeur batterie fonctionne par cycles ; et uniquement des images d'obscurité si l'on photographie en éclipse. La saison change le cas le plus défavorable : au bêta le plus grand, les générateurs, qui ne suivent le Soleil qu'au cosinus de bêta près, produisent le moins, bien que l'éclipse soit la plus courte ; au bêta le plus petit, l'éclipse est la plus longue. Les bilans de puissance sont vérifiés dans les deux cas.

*[Source : journal des valeurs (Solar beta angle ; Eclipse fraction ; Eclipse duration min and max) ; manual/07_orbit_ops.md §3.3 ; manual/03_tcs.md §9]*

### 2.10.3 Passages

Un passage est la période pendant laquelle le satellite se trouve au-dessus du masque d'élévation d'une station. Il commence à l'acquisition du signal (AOS), atteint son élévation maximale à l'instant de plus courte distance (TCA) et se termine à la perte du signal (LOS). Les cinq stations d'EOSAT-1 utilisent un masque de 5°. Le tableau 2.11 donne les statistiques sur les 48 heures qui suivent l'époque de l'orbite.

**Tableau 2.11** — Statistiques de contact d'EOSAT-1, les cinq stations (48 h à partir de l'époque, masque de 5°).

| Grandeur | Valeur |
|---|---|
| Passages | 103 en 48 h (51,5 par jour) |
| Durée des passages | Moyenne 7,5 min ; maximum 9,5 min ; minimum 1,8 min |
| Passages atteignant au moins 10° d'élévation | 42,5 par jour |
| Intervalle entre contacts | Médiane 33,3 min ; maximum 79,3 min |
| Temps de passage total par jour, cumulé sur les cinq stations | Environ 386 min (passages simultanés comptés une fois par station) |
| Iqaluit et Troll seules (le réseau de la LEOP et de la mise en service) | 40 passages en 48 h |

*[Source : journal des valeurs (Contacts), calculé avec le propre propagateur du simulateur sur 48 h au pas de 10 s]*

La durée d'un passage dépend de l'élévation maximale. Un passage qui rase le masque est court et bas ; un passage qui croise près du zénith dure près de dix minutes. Les passages bas conviennent à la télécommande et à la servitude au débit de routine, mais le débit haut n'est utilisé qu'au-dessus de 10° (§2.12) : un passage bas ne transporte donc que peu ou pas de données d'image.

Les intervalles entre passages comptent eux aussi. Avec les cinq stations, le satellite n'est jamais hors contact plus d'environ 80 minutes, moins d'une orbite. Avec les deux stations utilisées pour la LEOP et la mise en service, les passages sont moins nombreux et l'intervalle le plus long atteint environ deux heures et demie. L'ensemble de stations est une décision d'exploitation qui a un effet direct sur la rapidité de réaction de l'équipe ; le chapitre 10 discute des choix de réseau.

<!-- FIG: Contact timeline for 24 h from the epoch: five horizontal lanes (Svalbard, Inuvik, Iqaluit, Troll, O'Higgins) with each pass drawn as a bar whose height or shade encodes maximum elevation; a sixth lane showing eclipse intervals; vertical gridlines every orbit (94.5 min). Annotate the longest gap and one high pass with AOS, TCA, LOS. Data source: smo_common OrbitPropagator.contact_windows and eclipse model, 24 h from orbit.yaml t0_epoch, 10 s step (as in number log Contacts). House style; figure script under design/docs/ops_book/figures/. -->

![Figure 2.3](figures/out/fig_b2_02_3_contact_day.png)

**Figure 2.3** — Une journée de contacts et d'éclipses d'EOSAT-1. Les passages au-dessus des cinq stations se répartissent sur chaque orbite, Svalbard voyant les plus nombreux et les plus hauts ; une éclipse survient à chaque orbite ; l'intervalle le plus long entre contacts est plus court qu'une orbite.

---

## 2.11 Le segment sol

### 2.11.1 Les stations

Le segment sol d'EOSAT-1 compte cinq stations en bande S, trois dans l'Arctique et deux dans l'Antarctique. Une orbite polaire héliosynchrone passe au-dessus des hautes latitudes à chaque révolution, si bien que les stations à haute latitude la voient souvent. Le tableau 2.12 énumère les stations.

**Tableau 2.12** — Stations sol d'EOSAT-1 (masque de 5° pour toutes).

| Station | Latitude, longitude | Antenne | G/T | Passages par jour | Passage moyen | Élévation maximale médiane | Priorité du planificateur |
|---|---|---|---|---|---|---|---|
| Svalbard | 78,23° N, 15,40° E | 11,3 m | 21,5 dB/K | 13,0 | 7,8 min | 38,9° | 100 |
| Troll | 72,01° S, 2,54° E | 7,3 m | 18,5 dB/K | 11,0 | 7,8 min | 23,2° | 90 |
| Inuvik | 68,32° N, 133,55° W | 13,0 m | 22,0 dB/K | 10,5 | 7,4 min | 18,8° | 80 |
| O'Higgins | 63,32° S, 57,90° W | 9,0 m | 20,0 dB/K | 8,0 | 7,5 min | 19,8° | 60 |
| Iqaluit | 63,75° N, 68,52° W | 9,0 m | 20,0 dB/K | 9,0 | 6,7 min | 18,6° | 50 |

*[Source : journal des valeurs (Ground stations ; Contacts per station) ; planning/ground_stations.yaml (antenne, G/T) ; planning/planner.yaml (priorité)]*

Toutes les stations ont le même rôle : télémesure, poursuite et télécommande en bande S, et vidage de données. La colonne de priorité n'est utilisée par le planificateur que lorsque deux contacts se chevauchent et qu'il faut en choisir un. Svalbard, la station de plus haute latitude, voit le plus de passages et les élévations les plus hautes, et c'est le premier choix pour les vidages ; Troll est son pendant austral. Iqaluit et Troll forment ensemble le réseau réduit cité dans les fiches de la LEOP et de la mise en service.

### 2.11.2 Le reste du segment sol

Les stations sont l'un des cinq blocs fonctionnels d'un segment sol décrits dans *Conception concourante d'engins spatiaux*. Le logiciel ouvert d'EOSAT-1 met en œuvre les autres : le **système de contrôle de mission**, utilisé depuis les sept postes de console du chapitre 4, qui traite et affiche la télémesure, contrôle les limites, construit, envoie et vérifie les télécommandes et exécute les procédures (chapitre 6) ; la **dynamique du vol**, qui propage l'orbite à partir du jeu d'éléments et de la solution GPS de bord et prédit les passages et les éclipses (chapitre 9) ; le **planificateur de mission**, qui établit les plans en fonction des bilans de puissance, de données et thermique et les convertit en télécommandes datées (chapitre 8) ; l'**archive** et les outils de suivi des tendances (chapitre 11) ; et, pour la validation et la formation, le **simulateur du satellite** (chapitre 13 et annexe C). L'ECSS-E-ST-70C énumère les mêmes fonctions sous le système d'exploitation de la mission.

*[Source : *Conception concourante d'engins spatiaux*, chapitre 17 §17.1 ; ECSS-E-ST-70C, article 4.3.2]*

<!-- FIG: Block diagram of the EOSAT-1 ground segment: spacecraft (S-band link to five stations; UHF beacon to any UHF receiver) -> five ground stations (Svalbard, Inuvik, Iqaluit, Troll, O'Higgins) -> ground network -> operations centre containing: mission control system with seven consoles (Flight Director, FDIR/Systems, Power & Thermal, Flight Dynamics (AOCS), TT&C, Payload Operations, Propulsion), flight dynamics, mission planner, archive and trending; external interfaces: orbit element sets, users of image products. Dashed box: spacecraft simulator replacing the spacecraft and stations for validation and training. Data source: orbit.yaml ground_stations, mcs/positions.yaml. House style. -->

![Figure 2.4](figures/out/fig_b2_02_4_ground_segment.png)

**Figure 2.4** — Le segment sol d'EOSAT-1. Cinq stations en bande S relient le satellite au centre d'opérations, où le système de contrôle de mission, la dynamique du vol, le planificateur et l'archive desservent les sept consoles ; la balise peut être entendue par n'importe quelle station UHF ; le simulateur remplace le satellite et les stations pour la validation et la formation.

---

## 2.12 L'échelle de débits de télémesure

EOSAT-1 dispose de trois débits de liaison descendante. Ils forment une échelle, et le choix du palier est l'une des décisions les plus fréquentes d'un opérateur. Cette section traite l'échelle au niveau de l'exploitation. La raison pour laquelle les paliers sont placés où ils sont, en termes de bilan de liaison, de modulation et de codage, relève de *Signals from Orbit*.

### 2.12.1 Les trois paliers

**Tableau 2.13** — L'échelle de débits de télémesure d'EOSAT-1.

| Palier | Débit | Modulation et codage | Usage | Conditions |
|---|---|---|---|---|
| **SAFE** | 1 kbit/s | Modulation par déplacement de phase à deux états ; codage convolutif et Reed–Solomon | Le chargeur d'amorçage et le mode balise uniquement | Pris depuis le chargeur d'amorçage ou par la commande de mode balise ; ne peut pas être sélectionné par la commande de débit |
| **LOW** | 16 kbit/s | Modulation par déplacement de phase à deux états ; codage convolutif et Reed–Solomon | Exploitation courante ; mode survie ; repli après toute panne | Aucune ; fonctionne avec l'antenne repliée |
| **HIGH** | 128 kbit/s | Modulation par déplacement de phase à quatre états ; codage Reed–Solomon | Relecture de la télémesure stockée et vidages d'images uniquement | À bord : antenne déployée et mode liaison descendante activé. Au sol : élévation de la station d'au moins 10° |

La liaison montante est distincte et fixée à 4 kbit/s ; changer de palier sur la liaison descendante ne change jamais la liaison montante.

*[Source : journal des valeurs (TM rate ladder and link) ; subsystems/ttc.yaml tm_rate_tiers, default_tier, safe_tier, beacon_tier, tc_uplink_rate_bps]*

### 2.12.2 Pourquoi LOW est le débit de routine

La servitude périodique d'EOSAT-1 produit environ 1380 bit/s de paquets, soit environ 1590 bit/s sur le canal après tramage et codage. SAFE, à 1000 bit/s, ne peut pas suivre : un satellite maintenu à ce palier accumule un retard en temps réel qui ne se résorbe jamais, et les paquets les plus anciens sont perdus. SAFE est conservé comme bouée de sauvetage pour le chargeur d'amorçage. LOW achemine la servitude en temps réel à moins d'un dixième de sa capacité et peut relire la plus grande partie de la servitude stockée d'une orbite lors d'un bon passage ; l'exploitation courante ne perd donc rien à LOW.

*[Source : subsystems/ttc.yaml (notes de tm_rate_tiers) et simulation.yaml, notes ttc (production de servitude 1378,5 bit/s, 1588 bit/s sur le canal)]*

### 2.12.3 HIGH se mérite

HIGH sert à descendre les données stockées et les images. Une image de 4 Mo demande 262 s à 128 kbit/s avant surcoûts de protocole, plus de la moitié d'un passage moyen ; un vidage est donc une activité programmée, planifiée en fonction de la géométrie du passage (chapitre 8). Trois conditions doivent être réunies : l'**antenne déployée** et le **mode liaison descendante activé**, tous deux contrôlés à bord ; et une **élévation de la station d'au moins 10°**, une règle sol, puisque le satellite ne connaît pas son élévation vue d'une station. Le planificateur ne programme HIGH qu'au-dessus de 10° et le système de contrôle de mission avertit si HIGH est commandé en dessous ; sous 10°, le bilan de liaison boucle encore, mais avec plus de pertes atmosphériques, plus de bruit et un taux d'erreur binaire plus élevé. Lorsqu'une condition de bord n'est pas remplie, le satellite refuse la commande avec un rapport d'échec qui nomme la condition (chapitre 3).

*[Source : journal des valeurs (Time to dump one image at HIGH) ; subsystems/ttc.yaml (HIGH requires_antenna, requires_downlink_mode, min_elevation_deg) ; manual/05_ttc.md §2.4]*

### 2.12.4 Commandé et actif

L'opérateur surveille deux valeurs : le palier commandé et le palier à l'antenne. Elles divergent lorsqu'une condition cesse d'être remplie, par exemple si le mode liaison descendante est désactivé, et convergent lorsqu'elle l'est de nouveau. Un synoptique qui n'affiche que le palier commandé masque la cause du problème : l'opérateur a commandé HIGH, l'enregistrement de la commande indique HIGH, et le vidage se déroule au huitième de la vitesse attendue.

### 2.12.5 Marge de liaison et puissance au niveau de l'exploitation

À 513 km, vers des antennes de 7 à 13 m, la liaison en bande S n'est pas limitée en puissance : chaque palier boucle avec des dizaines de décibels d'avance, même au masque de 5°. Ce qui sépare les paliers, c'est la bande passante, la puissance et la chaleur de l'émetteur, et la politique d'exploitation. Chaque palier supérieur coûte de la marge dans le rapport des débits, 12 dB de SAFE à LOW et 9 dB de LOW à HIGH, plus un peu pour le codage plus faible de HIGH ; la ligne émetteur consomme 5 W à LOW et 11 W à HIGH, et le satellite revient donc à LOW après un vidage. Une marge qui baisse de l'écart attendu après un changement de débit est saine ; une marge qui baisse alors que rien n'a été commandé est le début d'une anomalie.

*[Source : subsystems/ttc.yaml (écarts entre paliers de 12,04 dB et 9,03 dB ; notes de bilan de liaison) ; manual/05_ttc.md §3.2 ; journal des valeurs (puissance continue de l'émetteur en bande S LOW/SAFE et HIGH)]*

### 2.12.6 La balise n'est pas un palier

Trois choses ont « balise » dans leur histoire : la **balise UHF**, la radio distincte du §2.7.3 ; le **mode balise**, un état verrouillé de la bande S dans lequel tout palier autre que SAFE est refusé ; et l'**palier SAFE**, autrefois appelé palier balise dans d'anciens documents. Sur EOSAT-1, « balise » désigne toujours la radio UHF.

---

## Synthèse

| Sujet | Point clé |
|---|---|
| Le satellite | 6U, 12,0 kg à sec ; orbite héliosynchrone à 513 km, nœud ascendant vers 10 h 00 ; ordinateur, transpondeur et chaîne de puissance en redondance froide ; magnétomètre, gyromètres et propulsion sans redondance |
| Puissance | Batterie de 100 Wh, bus non régulé de 28,8 V ; limites de tension du bus égales aux niveaux de protection de bord ; délestage dans l'ordre charge utile, refroidisseur, émetteur, roues, propulsion ; prise de vue à rapport cyclique limité uniquement |
| Attitude | Dix modes ; amortissement des vitesses angulaires et acquisition du Soleil autonomes sur seuils de vitesse angulaire et d'erreur solaire ; pointage fin uniquement sur commande ; un grand saut d'horloge fait retomber le SCAO en SAFE_BOOT |
| Propulsion | Propulseur ionique à iode de 0,80 mN, environ 354 m/s idéal ; chauffer, charger, armer et exécuter, avec verrouillages et abandons à bord ; au moins 40 m/s, 170 h de durée de poussée et 500 allumages réservés au retrait de service à partir de la mi-mission |
| Thermique | Passif, trois réchauffeurs à thermostat ; les équipements se refroidissent lors des délestages ; la face +Y ne voit jamais le Soleil |
| Gestion de bord et radio | Chargeur d'amorçage puis application ; trois réinitialisations laissent l'ordinateur dans le chargeur d'amorçage ; récepteur toujours en marche, émetteur maintenu 300 s après chaque commande ; basculement sur perte de commande au bout de 24 h ; balise UHF comme bouée de sauvetage |
| Charge utile | Imageur *pushbroom* à quatre bandes ; refroidisseur en marche dix minutes avant la prise de vue ; limites et aptitude sont deux choses distinctes |
| Modes | Phase de mission (autonome jusqu'à la LEOP, déclarée au-delà), mot de mode engin dérivé, modes des sous-systèmes ; le mode survie garde la servitude à LOW ; le retour au nominal est une décision du sol |
| Orbite et passages | Éclipse à chaque orbite, 33–35 min ; 51,5 passages par jour sur cinq stations, 7,5 min en moyenne ; intervalle médian 33 min, le plus long 79 min |
| Échelle de débits | SAFE à 1 kbit/s est une bouée de sauvetage ; LOW à 16 kbit/s est la routine ; HIGH à 128 kbit/s se mérite (antenne, mode liaison descendante, 10° par règle sol) ; surveiller les paliers commandé et actif |

---

## Exercices

1. **Points de défaillance uniques.** Énumérez tous les équipements d'EOSAT-1 qui n'ont pas de secours. Pour chacun, indiquez ce que perd l'opérateur en cas de panne, si une reprise est possible, et quelle fiche ou quelles fiches s'appliquent.

2. **Délestage.** EOSAT-1 est en éclipse, en prise de vue, avec le refroidisseur en marche et en pointage fin, lorsque la tension du bus commence à baisser. À l'aide des tableaux 2.3 et 2.7 et des puissances d'équipements de ce chapitre, énumérez les lignes dans l'ordre où elles seront délestées, la tension du bus à laquelle chacune l'est, et la charge retirée à chaque étape. À quelle étape la liaison descendante en bande S s'arrête-t-elle, et que recevra encore l'équipe ?

3. **Rapport cyclique de prise de vue.** À la pire saison, la production est de 45,1 W en moyenne sur une orbite et la charge nominale de 22,9 W. La prise de vue ajoute la charge utile (5,5 W au lieu de 2,4 W en attente), le refroidisseur (15 W) et le pointage fin (15 W au lieu de 9 W). En négligeant les pertes de la batterie, calculez la plus grande fraction d'une orbite qui peut être consacrée à la prise de vue avec un bilan énergétique nul, et comparez-la au point d'équilibre de 95,5 % consigné dans le journal des valeurs. Expliquez la différence.

4. **Verrouillages d'arc.** Un opérateur chauffe le réservoir d'iode et charge un arc, puis il est interrompu par un appel sur la boucle vocale. Sept minutes plus tard, il envoie la commande d'armement. Que se passe-t-il, et pourquoi ? Énumérez tous les autres verrouillages du §2.5.2 susceptibles de refuser l'armement, et indiquez pour chacun la télémesure que l'opérateur doit contrôler avant d'armer.

5. **Raisonner sur les modes.** Après un redémarrage non planifié, l'en-tête de la console affiche SAFE, le mode d'attitude affiche DETUMBLE et l'horloge de bord affiche une date de l'an 2000. Expliquez chacune de ces trois lectures à partir du §2.7.1 et du §2.9, et énumérez dans l'ordre les fiches que vous vous attendriez à dérouler pour revenir à l'exploitation courante.

6. **Planification d'un vidage.** Un passage à Svalbard a une élévation maximale de 30° et dure 9 minutes, dont environ 77 % au-dessus de 10°. Combien d'images de 4 Mo peut-on vider à HIGH pendant ce passage, en prévoyant 20 % de surcoûts de protocole et 60 s de configuration de la liaison au début ? Recommencez pour un passage à Iqaluit d'élévation maximale 12°, dont 47 % au-dessus de 10°.

7. **Commandé ou actif.** Pendant un vidage, le palier commandé affiche HIGH, le palier actif affiche LOW et l'élévation est de 25°. Énumérez les causes possibles, la télémesure qui permet de les distinguer et, pour chacune, la commande qui rétablirait HIGH.

8. **Retour à EOSat-3U.** EOSat-3U dispose d'une seule station universitaire et d'une liaison descendante en bande S de 1–4 Mbit/s. À l'aide du chapitre 17 de *Conception concourante d'engins spatiaux*, estimez son nombre de passages quotidiens et son intervalle le plus long, et expliquez si EOSat-3U a seulement besoin d'une échelle de débits. De quoi aurait-il besoin à la place pour se rétablir depuis un état de chargeur d'amorçage ?

---

## Références

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 juillet 2008, article 4.3 et annexe E. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 octobre 2025, article 5.7.5 (gestion des pannes à bord). [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
3. California Polytechnic State University, *CubeSat Design Specification (1U – 12U)*, Rev. 14.1, The CubeSat Program, Cal Poly SLO, 2022, exigences 2.4.4 et 2.4.5. Domaine public. [https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf](https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf)
4. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, chapitre 11 « Ground Data Systems and Mission Operations », NASA Ames Research Center, édition 2026. Œuvre du gouvernement des États-Unis. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/)
5. Newland, F., *Concurrent Spacecraft Design*, manuel ouvert (CC BY 4.0), 2027, chapitres 9–12 et 17.
