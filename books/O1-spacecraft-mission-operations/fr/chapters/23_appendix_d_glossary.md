# Annexe D — Glossaire et sigles (FR/EN)

Cette annexe recense les sigles et les principaux termes d'exploitation employés dans les chapitres 1 à 19 et sur les fiches, avec le terme anglais correspondant et une brève définition. Le tableau D.1 donne les sigles et le tableau D.2 les termes ; dans les deux, les entrées sont classées dans l'ordre alphabétique du français.

Trois conventions s'appliquent dans les deux éditions. Premièrement, les identifiants restent en anglais : identifiants de fiche (LEOP-001), noms de paramètres (`eps.bat_soc`), mnémoniques de commandes (`AOCS_SET_MODE`), noms de modes (SAFE, DETUMBLE, NOMINAL) et libellés du système de contrôle de mission (MCS) décrit à l'annexe C. Deuxièmement, la plupart des sigles d'exploitation sont conservés sous leur forme anglaise en français, comme le font les opérateurs européens (AOS, LOS, TC, TM, FDIR, LEOP) ; lorsque l'usage français possède son propre sigle, celui-ci est donné avec le développement français (SCAO, AMDEC, PIRE, ASC). Troisièmement, les termes français suivent l'usage européen de l'exploitation spatiale, tel que le pratiquent le CNES et les versions françaises des documents de l'ESA et de l'ECSS, et, lorsqu'ils existent, les termes officiels publiés par la Commission d'enrichissement de la langue française (FranceTerme). Les termes français sont ceux du glossaire bilingue de la collection, partagé avec le simulateur et les vidéos du cours.

**Tableau D.1** — Sigles.

| Sigle (français) | Sigle (anglais) | Définition |
|---|---|---|
| ACK — acquitter | ACK — acknowledge | Confirmer qu'une alarme a été vue ; l'alarme cesse de clignoter mais reste active jusqu'au retour de la valeur à la normale |
| ADCS — système de détermination et de contrôle d'attitude | ADCS — attitude determination and control system | La partie attitude du SCAO ; le nom usuel sur les petits satellites dépourvus de contrôle d'orbite |
| AMDEC — analyse des modes de défaillance, de leurs effets et de leur criticité | FMECA — failure modes, effects and criticality analysis | Une analyse de conception qui recense comment chaque élément peut défaillir et ce qui en découle ; la source de nombreuses fiches de contingence |
| AOS — acquisition du signal | AOS — acquisition of signal | L'instant où une station sol commence à recevoir le satellite, au début d'un passage |
| APID — identifiant de processus applicatif | APID — application process identifier | Le champ d'un paquet CCSDS qui désigne l'application de bord qui l'a émis ou doit le recevoir |
| ARB — commission d'examen des anomalies | ARB — anomaly review board | La commission qui examine l'investigation d'une anomalie, en accepte la cause première et approuve l'action corrective |
| ASC — Agence spatiale canadienne | CSA — Canadian Space Agency | L'agence spatiale du Canada |
| BCH — code de Bose–Chaudhuri–Hocquenghem | BCH — Bose–Chaudhuri–Hocquenghem code | Le code correcteur d'erreurs en blocs utilisé pour protéger les télécommandes sur la liaison montante |
| BOL — début de vie | BOL — beginning of life | Le début de la mission, quand les générateurs solaires et la batterie sont neufs |
| BPSK — modulation par déplacement de phase à deux états | BPSK — binary phase-shift keying | Une modulation qui transporte un bit par symbole en commutant la phase de la porteuse |
| CAM — manœuvre d'évitement de collision | CAM — collision avoidance manoeuvre | Une manœuvre effectuée pour augmenter la distance de passage avec un autre objet lors d'une conjonction prévue |
| CAN — bus CAN | CAN — controller area network | Le bus de données série qui relie l'ordinateur de bord aux sous-systèmes d'EOSAT-1 |
| CCSDS — Comité consultatif pour les systèmes de données spatiales | CCSDS — Consultative Committee for Space Data Systems | L'organisme d'agences spatiales qui publie des normes ouvertes pour les données, les liaisons et l'exploitation spatiales |
| CDM — message de données de conjonction | CDM — conjunction data message | Le message normalisé du CCSDS qui signale un rapprochement prévu entre deux objets |
| CLTU — unité de transmission de la liaison | CLTU — communications link transmission unit | Le bloc codé dans lequel les télécommandes sont envoyées sur la liaison montante |
| COM — mise en service (famille de fiches) | COM — commissioning (card family) | Les fiches qui contrôlent et étalonnent le satellite après la LEOP |
| CPU — processeur | CPU — central processing unit | Le processeur de l'ordinateur de bord ; sa charge est un paramètre surveillé |
| CRC — contrôle de redondance cyclique | CRC — cyclic redundancy check | Une valeur de contrôle qui détecte les paquets ou la mémoire corrompus |
| CRM — gestion des ressources de l'équipage | CRM — crew resource management | Une formation à la communication en équipe, à la charge de travail et à la prise de décision, issue de l'aviation et appliquée à la salle de contrôle |
| CRR — revue des résultats de mise en service | CRR — commissioning result review | La revue qui clôt la mise en service et remet le satellite à l'exploitation courante |
| CSS — senseur solaire grossier | CSS — coarse sun sensor | Un capteur simple qui donne la direction approximative du Soleil |
| CTG — contingence (famille de fiches) | CTG — contingency (card family) | Les fiches pour une panne dont la réponse est connue |
| CU — charge utile (indicatif de fiche) | PAY — Payload Operations (card call-sign) | L'indicatif de fiche de la console Opérations charge utile |
| CUC — code temporel non segmenté du CCSDS | CUC — CCSDS unsegmented time code | Le format binaire du temps bord : secondes et fractions de seconde depuis une époque |
| DLR — Centre allemand pour l'aéronautique et l'astronautique | DLR — German Aerospace Center | Le centre allemand de recherche aérospatiale, qui est aussi l'agence spatiale de l'Allemagne |
| DoD — profondeur de décharge | DoD — depth of discharge | La fraction de la capacité de la batterie utilisée au cours d'une décharge |
| DV — directeur ou directrice de vol | FD — Flight Director | La personne responsable du quart, qui donne le GO ; jamais employé pour la dynamique du vol |
| DYN — dynamique du vol (indicatif de fiche) | FDYN — Flight Dynamics (card call-sign) | L'indicatif de fiche de la console Dynamique du vol (SCAO) |
| ECEF — repère géocentrique lié à la Terre | ECEF — Earth-centred, Earth-fixed | Un repère de référence qui tourne avec la Terre |
| ECSS — Coopération européenne pour la normalisation spatiale | ECSS — European Cooperation for Space Standardization | L'organisation qui publie les normes spatiales européennes, dont les normes d'exploitation et la norme PUS |
| EDAC — détection et correction d'erreurs | EDAC — error detection and correction | Une protection de la mémoire qui détecte et corrige les erreurs binaires, par exemple celles dues au rayonnement |
| ELR — revue de fin de vie | ELR — end-of-life review | La revue qui décide et planifie la fin de la mission et le retrait de service |
| EMG — urgence (famille de fiches) | EMG — emergency (card family) | Les fiches pour une menace sur le satellite à laquelle il faut répondre immédiatement |
| EOL — fin de vie | EOL — end of life | La fin de la mission ; aussi la famille de fiches de fin de vie (EOL-001…) consacrée au retrait de service |
| EPS — sous-système d'alimentation électrique | EPS — electrical power subsystem | Les générateurs solaires, la batterie et la distribution d'énergie |
| ESA — Agence spatiale européenne | ESA — European Space Agency | L'agence spatiale intergouvernementale de l'Europe |
| ESOC — Centre européen d'opérations spatiales | ESOC — European Space Operations Centre | Le centre d'opérations des missions de l'ESA, à Darmstadt |
| ESTRACK — réseau de stations de poursuite de l'ESA | ESTRACK — ESA tracking station network | Le réseau mondial de stations sol de l'ESA |
| FAA — Administration fédérale de l'aviation (États-Unis) | FAA — Federal Aviation Administration | L'autorité de l'aviation civile des États-Unis ; ses recommandations sur la gestion des ressources de l'équipage sont citées aux chapitres 5 et 17 |
| FDIR — détection, isolation et reprise des pannes | FDIR — fault detection, isolation and recovery | Les fonctions de bord et sol qui détectent une panne, la circonscrivent et rétablissent le service |
| FPA — plan focal | FPA — focal plane array | Le détecteur de l'imageur ; sa température est régulée pour la prise de vue |
| FRR — revue d'aptitude au vol | FRR — flight readiness review | La revue qui confirme que le satellite et le segment sol sont prêts pour le lancement |
| GPL — licence publique générale GNU | GPL — GNU General Public License | La licence de logiciel libre du simulateur et du MCS ouverts d'EOSAT-1 |
| GPS — système de positionnement GPS | GPS — Global Positioning System | Le système de navigation par satellites des États-Unis ; le récepteur d'EOSAT-1 fournit la position, la vitesse et le temps |
| GSOC — centre allemand d'opérations spatiales | GSOC — German Space Operations Center | Le centre d'opérations du DLR, à Oberpfaffenhofen |
| HK — données de servitude | HK — housekeeping | La télémesure qui rend compte de la santé et de l'état du satellite, par opposition aux données de la charge utile |
| IADC — Comité de coordination inter-agences sur les débris spatiaux | IADC — Inter-Agency Space Debris Coordination Committee | L'organisme d'agences spatiales qui coordonne la recherche sur les débris spatiaux et publie des lignes directrices de réduction |
| IARU — Union internationale des radioamateurs | IARU — International Amateur Radio Union | La fédération des associations de radioamateurs qui coordonne les fréquences des satellites amateurs |
| IMU — centrale inertielle | IMU — inertial measurement unit | Un ensemble de gyroscopes (et parfois d'accéléromètres) qui mesure la rotation |
| ISDE — Innovation, Sciences et Développement économique Canada | ISED — Innovation, Science and Economic Development Canada | Le ministère canadien qui délivre les licences des stations radio des engins spatiaux |
| ISO — Organisation internationale de normalisation | ISO — International Organization for Standardization | L'organisme international de normalisation ; ses normes spatiales sur le soutien mutuel entre stations sol et sur la réduction des débris sont citées aux chapitres 10 et 19 |
| JAXA — Agence japonaise d'exploration aérospatiale | JAXA — Japan Aerospace Exploration Agency | L'agence spatiale du Japon |
| LEO — orbite basse | LEO — low Earth orbit | Une orbite d'altitude inférieure à environ 2 000 km |
| LEOP — phase de lancement et de début d'orbite | LEOP — launch and early orbit phase | De la séparation jusqu'à un satellite stable, pointé vers le Soleil, commandable et dont l'orbite est connue ; aussi la famille de fiches LEOP |
| LLIS — système d'information sur le retour d'expérience de la NASA | LLIS — Lessons Learned Information System | La base de données publique de la NASA sur le retour d'expérience |
| LNA — amplificateur à faible bruit | LNA — low-noise amplifier | Le premier amplificateur d'un récepteur, qui fixe ses performances en bruit |
| LOS — perte du signal | LOS — loss of signal | L'instant où une station sol cesse de recevoir le satellite, à la fin d'un passage |
| LRR — revue d'aptitude au lancement | LRR — launch readiness review | La dernière revue avant le lancement, qui confirme que le lancement peut avoir lieu |
| LTAN — heure locale du nœud ascendant | LTAN — local time of the ascending node | L'heure solaire locale à laquelle une orbite héliosynchrone franchit l'équateur vers le nord |
| MCR — salle de contrôle principale | MCR — main control room | La salle principale d'un centre d'opérations, d'où un quart conduit le satellite |
| MCS — système de contrôle de mission | MCS — mission control system | Le logiciel sol qui traite la télémesure, envoie les télécommandes et exécute les procédures |
| Mio — mébioctet | MiB — mebibyte | 2²⁰ octets (1 048 576 octets) |
| Mo — mégaoctet | MB — megabyte | 10⁶ octets |
| MOC — centre d'opérations de la mission | MOC — mission operations centre | Les installations, les personnes et les outils qui conduisent une mission |
| NASA — Agence spatiale des États-Unis | NASA — National Aeronautics and Space Administration | L'agence spatiale des États-Unis |
| NOM — nominal (famille de fiches) | NOM — nominal (card family) | Les fiches de l'exploitation courante |
| OBC — ordinateur de bord | OBC — on-board computer | L'ordinateur qui exécute le logiciel de vol et les télécommandes et produit la télémesure |
| OBCP — procédure de contrôle bord | OBCP — on-board control procedure | Une procédure stockée et exécutée à bord (service PUS 18) |
| OBDH — gestion de bord | OBDH — on-board data handling | L'ordinateur de bord, les bus de données, le stockage et leur logiciel |
| OCM — message orbital complet | OCM — orbit comprehensive message | Le message du CCSDS qui réunit trajectoire, manœuvres, covariance et données physiques |
| OD — détermination d'orbite | OD — orbit determination | L'estimation de l'orbite du satellite à partir de mesures de poursuite ou du GPS |
| OEM — message d'éphémérides d'orbite | OEM — orbit ephemeris message | Le message du CCSDS qui donne une trajectoire prévue ou reconstituée sous forme de table d'états |
| OMM — message d'éléments orbitaux moyens | OMM — orbit mean-elements message | Le message du CCSDS qui transporte des éléments orbitaux moyens ; la forme moderne d'un TLE |
| OPM — message de paramètres d'orbite | OPM — orbit parameter message | Le message du CCSDS qui donne un état orbital, avec éventuellement les manœuvres prévues |
| ORR — revue d'aptitude opérationnelle | ORR — operational readiness review | La revue qui confirme que l'équipe d'exploitation, les procédures et le segment sol sont prêts |
| OWLT — temps de propagation aller | OWLT — one-way light time | Le temps que met un signal pour aller du satellite au sol, ou l'inverse |
| PA — amplificateur de puissance | PA — power amplifier | L'étage de l'émetteur qui attaque l'antenne ; sa température est surveillée |
| PDOP — dilution de précision de position | PDOP — position dilution of precision | Une mesure de la dégradation de la solution de position due à la géométrie des satellites GPS visibles |
| PIRE — puissance isotrope rayonnée équivalente | EIRP — equivalent isotropic radiated power | La puissance de l'émetteur multipliée par le gain d'antenne : la puissance que l'émetteur semble rayonner vers le récepteur |
| PLUTO — langage de procédures pour essais et opérations | PLUTO — procedure language for users in test and operations | Le langage de procédures défini par l'ECSS-E-ST-70-32C |
| PROP — propulsion (indicatif de fiche) | PROP — Propulsion (card call-sign) | L'indicatif de fiche de la console Propulsion |
| PUS — norme d'utilisation des paquets | PUS — Packet Utilisation Standard | La norme de l'ECSS (ECSS-E-ST-70-41C) qui définit les services de télécommande et de télémesure ; notés TC[s,st] et TM[s,st] |
| PVT — position, vitesse et temps | PVT — position, velocity and time | La solution que fournit un récepteur GPS |
| QPSK — modulation par déplacement de phase à quatre états | QPSK — quadrature phase-shift keying | Une modulation qui transporte deux bits par symbole au moyen de quatre phases de la porteuse |
| RF — radiofréquence | RF — radio frequency | La partie radio de la liaison |
| RFI — brouillage radioélectrique | RFI — radio-frequency interference | Des signaux radio indésirables qui dégradent la réception |
| RSB — rapport signal sur bruit | SNR — signal-to-noise ratio | Le rapport entre la puissance du signal et la puissance du bruit au récepteur |
| RSSI — indicateur de puissance du signal reçu | RSSI — received signal strength indicator | La mesure, par le récepteur, du niveau du signal reçu |
| RTN — retour à la normale | RTN — return to normal | Une alarme dont la valeur est revenue dans ses limites ; elle reste dans la liste jusqu'à son acquittement |
| RW — roue de réaction | RW — reaction wheel | Une roue en rotation dont on fait varier la vitesse pour faire tourner le satellite |
| SatNOGS — réseau ouvert de stations sol | SatNOGS — Satellite Networked Open Ground Station | Un réseau ouvert de stations sol bénévoles, à logiciel libre, qui reçoivent et partagent les signaux des satellites |
| SCAO — système de contrôle d'attitude et d'orbite | AOCS — attitude and orbit control system | Le sous-système qui mesure et contrôle l'attitude du satellite et, avec la propulsion, son orbite |
| SCOS-2000 — système de contrôle et d'opérations de l'ESA | SCOS-2000 — Spacecraft Control and Operations System | Le logiciel de système de contrôle de mission de l'ESA |
| SEU — aléa logique | SEU — single-event upset | Un bit basculé dans la mémoire ou la logique par une particule chargée |
| SGP4 — modèle de perturbations générales simplifié 4 | SGP4 — Simplified General Perturbations 4 | Le propagateur d'orbite à utiliser obligatoirement avec les jeux d'éléments à deux lignes |
| SLE — extension de la liaison spatiale | SLE — space link extension | Les services du CCSDS qui acheminent la télémesure et les télécommandes entre une station et un centre de contrôle distant |
| SoC — état de charge | SoC — state of charge | La charge restante de la batterie, en pourcentage de sa capacité |
| SPACON — contrôleur satellite | SPACON — spacecraft controller | L'opérateur qui exécute les procédures et tient le journal ; à la console FDIR / Systèmes sur EOSAT-1 |
| SSA — surveillance de l'espace | SSA — space situational awareness | La connaissance des objets en orbite et des dangers qu'ils présentent |
| ST — senseur stellaire | ST — star tracker | Une caméra qui détermine l'attitude à partir des étoiles ; EOSAT-1 en a deux (ST1, ST2) |
| SYS — FDIR / systèmes (indicatif de fiche) | SYS — FDIR / Systems (card call-sign) | L'indicatif de fiche de la console FDIR / Systèmes |
| TC — télécommande | TC — telecommand | Une commande envoyée du sol au satellite |
| TCA — instant de plus courte distance | TCA — time of closest approach | L'instant de distance minimale lors d'une conjonction prévue |
| TCS — sous-système de contrôle thermique | TCS — thermal control subsystem | Les réchauffeurs, l'isolation et les radiateurs qui maintiennent les équipements dans leurs plages de température |
| TEB — taux d'erreur binaire | BER — bit error rate | La proportion de bits reçus erronés ; une mesure de la qualité de la liaison |
| TLE — jeu d'éléments à deux lignes | TLE — two-line element set | Un jeu compact d'éléments orbitaux moyens, utilisé avec le propagateur SGP4 |
| TM — télémesure | TM — telemetry | Les données envoyées du satellite au sol |
| TraCSS — système de coordination du trafic spatial (États-Unis) | TraCSS — Traffic Coordination System for Space | Le service civil des États-Unis, en cours de mise en place, qui fournira aux exploitants un criblage de base des conjonctions |
| TT&C — télémesure, poursuite et télécommande | TT&C — telemetry, tracking and command | Le sous-système radio et la console qui acheminent la télémesure, la mesure de distance et les télécommandes ; aussi son indicatif de fiche |
| TX — émetteur | TX — transmitter | La partie émettrice de la radio |
| UHF — ultra-haute fréquence | UHF — ultra-high frequency | La bande de 300 MHz à 3 GHz ; la balise d'EOSAT-1 est dans la bande UHF des satellites amateurs |
| UIT — Union internationale des télécommunications | ITU — International Telecommunication Union | L'agence des Nations unies qui coordonne les fréquences radioélectriques et les déclarations de satellites |
| UTC — temps universel coordonné | UTC — Coordinated Universal Time | L'échelle de temps utilisée pour toutes les chronologies et tous les journaux d'exploitation |
| VC — canal virtuel | VC — virtual channel | Un canal logique qui partage une même liaison physique, par exemple la télémesure temps réel et la télémesure stockée |
| XTCE — format XML d'échange de télémesure et de télécommande | XTCE — XML Telemetric and Command Exchange | Le format normalisé ouvert d'échange de la base de données de télémesure et de télécommande d'une mission |

**Tableau D.2** — Termes clés.

| Terme français | Terme anglais | Définition |
|---|---|---|
| abandon (ABORT) | abort | L'arrêt d'une fiche ou d'une activité et la mise en sécurité du satellite, lorsqu'un critère de la fiche est rempli |
| alarme | alarm | Une indication qu'un paramètre ou un événement requiert l'attention d'un opérateur |
| amortissement des vitesses angulaires | detumbling | La réduction des vitesses de rotation du satellite après la séparation ou une panne |
| anomalie | anomaly | Tout comportement différent de celui attendu, qu'une panne en soit la cause ou non |
| archive (des données) | archive | Le stockage au sol de toute la télémesure, de toutes les commandes et de tous les événements, utilisé pour l'analyse de tendances et l'investigation |
| attente (HOLD) | hold | Une pause dans une fiche pendant que l'équipe évalue la situation ; la reprise se fait sur l'autorité du DV |
| balise | beacon | Un signal à bas débit que le satellite émet sans être commandé, pour qu'on puisse le trouver et lire son état de santé |
| basculement | switchover | Le passage d'un équipement à son jumeau redondant |
| bilan de liaison | link budget | Le calcul de la qualité du signal reçu à partir de la puissance d'émission, des gains et des pertes |
| boucle vocale | voice loop | Un canal audio partagé par les postes qui doivent échanger sur un même sujet |
| campagne de simulations | simulation campaign | Une série planifiée de simulations destinée à valider les procédures et à entraîner l'équipe |
| centre d'opérations | operations centre | Les salles, les personnes et les outils depuis lesquels une mission est conduite |
| charge utile | payload | L'instrument qui remplit la mission, ici l'imageur multispectral |
| chargeur d'amorçage | bootloader | Le logiciel de bord minimal qui démarre l'ordinateur et charge le logiciel applicatif |
| chien de garde | watchdog | Une minuterie qui redémarre l'ordinateur de bord si le logiciel cesse de répondre |
| commande critique | critical command | Une télécommande dont un mauvais usage pourrait nuire à la mission ; elle exige une seconde action (l'armement) et le GO du DV |
| condition préalable | precondition | Un état qui doit être vrai avant qu'une fiche puisse démarrer ; une case que l'on ne peut pas cocher est un NO-GO |
| conjonction | conjunction | Un rapprochement prévu entre le satellite et un autre objet |
| console | console | Un pupitre de la salle de contrôle, occupé par un poste |
| contact (passage) | contact (pass) | Le temps pendant lequel une station sol voit le satellite et peut échanger des données avec lui |
| contingence | contingency | Une panne ou une situation anormale pour laquelle une réponse a été préparée |
| défaillance | failure | La perte d'une fonction requise |
| défaut (panne) | fault | Un état anormal d'un équipement ou d'une fonction, susceptible de provoquer une défaillance |
| délestage | load shedding | La coupure de charges, dans un ordre fixé, pour protéger la batterie |
| désaturation des roues | momentum desaturation | L'évacuation du moment cinétique stocké dans les roues de réaction au moyen des magnéto-coupleurs ou des propulseurs |
| désorbitation | de-orbit | L'abaissement de l'orbite pour que le satellite rentre dans l'atmosphère |
| dynamique du vol | flight dynamics | La détermination et la prévision de l'orbite et de l'attitude, et la planification des manœuvres |
| éclipse | eclipse | La partie de l'orbite située dans l'ombre de la Terre, où la batterie fournit toute la puissance |
| escalade | escalation | Le passage à une réponse plus large, ou à une autorité plus haute, lorsqu'une réponse plus étroite n'a pas éliminé la panne |
| état de charge | state of charge | Voir SoC (tableau D.1) |
| état final | end state | L'état dans lequel une fiche laisse le satellite, qui est la précondition de la fiche suivante |
| événement | event | Un rapport que le satellite produit lorsqu'il se passe quelque chose à bord (service PUS 5) |
| exécuteur de procédures | procedure runner | Le logiciel du MCS qui parcourt une procédure étape par étape, envoie ses commandes et contrôle ses vérifications |
| exploitation courante | routine operations | La longue phase d'opérations planifiées et répétées qui suit la mise en service |
| fiche d'anomalie | anomaly report | L'enregistrement d'une anomalie, du premier indice à la clôture : ce qui a été vu, fait, trouvé et modifié |
| fiche (fiche d'exploitation) | card (operations card) | Une procédure validée, mise en forme pour être utilisée en console : briefing, étapes, état final et fiche suivante |
| GO / NO-GO | GO / NO-GO | La décision, donnée par le DV après avoir consulté les postes, de poursuivre ou non |
| indicatif | call sign | Le nom qu'utilise un poste sur la boucle vocale (« Flight », « Systems ») |
| journal de bord (journal de console) | logbook (console log) | L'enregistrement horodaté des commandes, décisions, notes et événements d'un quart |
| liaison descendante | downlink | La liaison du satellite vers le sol |
| liaison montante | uplink | La liaison du sol vers le satellite |
| ligne rouge | red line | Une limite à ne jamais franchir ; la franchir appelle une action immédiate |
| limite (jaune, rouge) | limit (yellow, red) | Les bandes par rapport auxquelles un paramètre est contrôlé : le jaune avertit, le rouge appelle une action |
| manœuvre | manoeuvre | Une mise à feu planifiée du propulseur qui modifie l'orbite |
| marge de liaison | link margin | L'écart entre la qualité du signal reçu et celle qui est nécessaire |
| mettre en attente | shelve (an alarm) | Neutraliser temporairement une alarme connue, avec autorisation et pour une durée limitée |
| mise en service | commissioning | La phase qui suit la LEOP, au cours de laquelle chaque équipement est contrôlé, étalonné et mis en service opérationnel |
| mnémonique | mnemonic | L'identifiant court d'un paramètre ou d'une commande, comme `eps.bat_soc` ou `EPS_POWER_ON` |
| mode survie | safe mode | Une configuration autonome, à puissance minimale, dans laquelle le satellite se place pour se protéger après une panne |
| paramètre dérivé | derived parameter | Une valeur calculée au sol à partir de la télémesure et d'autres données, non mesurée à bord |
| passation de consignes | handover (shift handover) | La transmission structurée de l'état du satellite, des points ouverts et des plans d'un quart au suivant |
| passivation | passivation | L'élimination de l'énergie stockée (ergols, charge de la batterie, roues en rotation) en fin de vie, afin que le satellite ne puisse pas se fragmenter |
| péremption | staleness | L'âge d'une valeur de télémesure ; une valeur périmée est une valeur que le sol ne connaît plus |
| phase de mission | mission phase | Une période de la mission avec ses propres objectifs et règles : LEOP, mise en service, exploitation courante, fin de vie |
| pile de commandes | command stack | La file des télécommandes préparées et contrôlées avant leur envoi |
| plan bord | on-board schedule | La liste des télécommandes datées stockées à bord pour exécution ultérieure (service PUS 11) |
| plan de passage | pass plan | La séquence planifiée d'activités, de commandes et de contrôles pour un passage au-dessus d'une station sol |
| poste | position | Un rôle dans la salle de contrôle, avec sa console, ses tâches et son périmètre de commande |
| procédure | procedure | Une instruction validée, pas à pas, pour une opération |
| quart (équipe de quart) | shift | L'équipe de service pendant une période, et cette période elle-même |
| redondance | redundancy | Le fait de disposer d'un équipement ou d'un chemin de secours pour prendre le relais d'un élément défaillant |
| règle événement-action | event-action rule | Une règle de bord qui exécute automatiquement une fonction lorsqu'un événement survient ou qu'une surveillance se déclenche (service PUS 19) |
| rentrée atmosphérique | re-entry | La descente du satellite dans l'atmosphère, où il se consume |
| répétition (simulation opérationnelle) | rehearsal | Une exécution complète d'une opération, avec l'équipe, sur le simulateur, avant le vol |
| reprise | recovery | Le retour du satellite à sa configuration normale après une panne |
| retour d'expérience (REX) | lessons learned | Ce qu'enseigne une anomalie, une répétition ou une mission, consigné et traduit en changements |
| retrait de service | disposal | Les actions de fin de vie qui retirent le satellite de son orbite opérationnelle ou le rendent inoffensif |
| roue de réaction | reaction wheel | Voir RW (tableau D.1) |
| segment sol | ground segment | Tout ce qui, au sol, est nécessaire pour exploiter la mission : stations, réseaux, centre de contrôle et outils |
| sous-tension | under-voltage | Une tension du bus ou de la batterie inférieure à sa limite |
| station sol | ground station | Une antenne et ses équipements, qui communiquent avec le satellite |
| surveillance bord | on-board monitoring | Le contrôle à bord des paramètres par rapport à des limites (service PUS 12) |
| synoptique | synoptic display | Un affichage qui présente un sous-système sous forme de schéma avec des valeurs en direct |
| télécommande datée | time-tagged command | Une télécommande stockée à bord et exécutée à une heure donnée |
| télémesure de servitude | housekeeping telemetry | La télémesure périodique qui rend compte de la santé du satellite (service PUS 3) |
| télémesure différée | delayed telemetry | La télémesure enregistrée à bord hors contact et transmise plus tard |
| tendance | trend | L'évolution d'un paramètre dans le temps, utilisée pour déceler une dégradation lente |
| trace au sol | ground track | Le trajet, à la surface de la Terre, du point situé à la verticale du satellite |
| vérification (des requêtes) | verification (command verification) | La confirmation qu'une télécommande a été acceptée, démarrée et exécutée jusqu'au bout à bord (service PUS 1) |
| verrouillage | interlock | Une condition à remplir avant qu'une commande soit acceptée, par exemple avant l'armement du propulseur |
| vidage | data dump | La transmission vers le sol de données stockées à bord, comme la télémesure stockée ou les images |
