# Appendix D — Glossary and Acronyms (EN/FR)

This appendix lists the acronyms and the key operations terms used in Chapters 1–19 and on the cards, with the French term used in the French edition and a short definition. Table D.1 gives the acronyms and Table D.2 the terms.

Three conventions apply in both editions. First, identifiers stay in English: card IDs (LEOP-001), parameter names (`eps.bat_soc`), command mnemonics (`AOCS_SET_MODE`), mode names (SAFE, DETUMBLE, NOMINAL) and the labels of the mission control system (MCS) described in Appendix C. Second, most operations acronyms are kept in their English form in French, as European operators do (AOS, LOS, TC, TM, FDIR, LEOP); where French usage has its own acronym, it is given after the French expansion (SCAO, AMDEC, PIRE, ASC). Third, the French terms follow European French space-operations usage, as used by CNES and in the French versions of ESA and ECSS documents, and, where they exist, the official French terms published by the French terminology commission (FranceTerme). The French terms are those of the series' bilingual glossary, which is shared with the simulator and the course videos.

**Table D.1** — Acronyms.

| Acronym (English) | French | Definition |
|---|---|---|
| ACK — acknowledge | ACK — acquitter | To confirm that an alarm has been seen; the alarm stops flashing but stays active until the value returns to normal |
| ADCS — attitude determination and control system | ADCS — système de détermination et de contrôle d'attitude | The attitude part of the AOCS; the usual name on small satellites with no orbit control |
| AOCS — attitude and orbit control system | SCAO — système de contrôle d'attitude et d'orbite | The subsystem that measures and controls the spacecraft's attitude and, with propulsion, its orbit |
| AOS — acquisition of signal | AOS — acquisition du signal | The moment a ground station starts receiving the spacecraft at the start of a pass |
| APID — application process identifier | APID — identifiant de processus applicatif | The field of a CCSDS packet that names the on-board application that sent or must receive it |
| ARB — anomaly review board | ARB — commission d'examen des anomalies | The board that reviews an anomaly's investigation, accepts its root cause and approves the corrective action |
| BCH — Bose–Chaudhuri–Hocquenghem code | BCH — code de Bose–Chaudhuri–Hocquenghem | The error-correcting block code used to protect telecommands on the uplink |
| BER — bit error rate | TEB — taux d'erreur binaire | The fraction of received bits that are wrong; a measure of link quality |
| BOL — beginning of life | BOL — début de vie | The start of the mission, when the solar arrays and battery are new |
| BPSK — binary phase-shift keying | BPSK — modulation par déplacement de phase à deux états | A modulation that carries one bit per symbol by switching the carrier phase |
| CAM — collision avoidance manoeuvre | CAM — manœuvre d'évitement de collision | A manoeuvre made to increase the miss distance from another object at a predicted conjunction |
| CAN — controller area network | CAN — bus CAN | The serial data bus that links the on-board computer to the subsystems on EOSAT-1 |
| CCSDS — Consultative Committee for Space Data Systems | CCSDS — Comité consultatif pour les systèmes de données spatiales | The body of space agencies that publishes open standards for space data, links and operations |
| CDM — conjunction data message | CDM — message de données de conjonction | The CCSDS standard message that reports a predicted close approach between two objects |
| CLTU — communications link transmission unit | CLTU — unité de transmission de la liaison | The coded block in which telecommands are sent on the uplink |
| COM — commissioning (card family) | COM — mise en service (famille de fiches) | Cards that check out and calibrate the spacecraft after LEOP |
| CPU — central processing unit | CPU — processeur | The processor of the on-board computer; its load is a monitored parameter |
| CRC — cyclic redundancy check | CRC — contrôle de redondance cyclique | A check value that detects corrupted packets or memory |
| CRM — crew resource management | CRM — gestion des ressources de l'équipage | Training in team communication, workload and decision-making, from aviation, applied to the control room |
| CRR — commissioning result review | CRR — revue des résultats de mise en service | The review that closes commissioning and hands the spacecraft over to routine operations |
| CSA — Canadian Space Agency | ASC — Agence spatiale canadienne | Canada's space agency |
| CSS — coarse sun sensor | CSS — senseur solaire grossier | A simple sensor that gives the approximate direction of the Sun |
| CTG — contingency (card family) | CTG — contingence (famille de fiches) | Cards for a failure that has a known response |
| CUC — CCSDS unsegmented time code | CUC — code temporel non segmenté du CCSDS | The binary on-board time format: seconds and fractions of a second from an epoch |
| DLR — German Aerospace Center | DLR — Centre allemand pour l'aéronautique et l'astronautique | Germany's aerospace research centre and space agency |
| DoD — depth of discharge | DoD — profondeur de décharge | The fraction of the battery's capacity used in a discharge |
| ECEF — Earth-centred, Earth-fixed | ECEF — repère géocentrique lié à la Terre | A reference frame that rotates with the Earth |
| ECSS — European Cooperation for Space Standardization | ECSS — Coopération européenne pour la normalisation spatiale | The organisation that publishes European space standards, including the operations and PUS standards |
| EDAC — error detection and correction | EDAC — détection et correction d'erreurs | Memory protection that finds and corrects bit errors, for example from radiation |
| EIRP — equivalent isotropic radiated power | PIRE — puissance isotrope rayonnée équivalente | Transmitter power times antenna gain, the power a transmitter appears to radiate towards the receiver |
| ELR — end-of-life review | ELR — revue de fin de vie | The review that decides and plans the end of the mission and disposal |
| EMG — emergency (card family) | EMG — urgence (famille de fiches) | Cards for a threat to the spacecraft that must be met at once |
| EOL — end of life | EOL — fin de vie | The end of the mission; also the end-of-life card family (EOL-001 …) for disposal |
| EPS — electrical power subsystem | EPS — sous-système d'alimentation électrique | Solar arrays, battery and power distribution |
| ESA — European Space Agency | ESA — Agence spatiale européenne | Europe's intergovernmental space agency |
| ESOC — European Space Operations Centre | ESOC — Centre européen d'opérations spatiales | ESA's mission operations centre, in Darmstadt |
| ESTRACK — ESA tracking station network | ESTRACK — réseau de stations de poursuite de l'ESA | ESA's worldwide network of ground stations |
| FAA — Federal Aviation Administration | FAA — Administration fédérale de l'aviation (États-Unis) | The US civil aviation authority; its guidance on crew resource management is cited in Chapters 5 and 17 |
| FD — Flight Director | DV — directeur ou directrice de vol | The person in charge of the shift, who gives the GO; never used for flight dynamics |
| FDIR — fault detection, isolation and recovery | FDIR — détection, isolation et reprise des pannes | The on-board and ground functions that detect a fault, contain it and restore service |
| FDYN — Flight Dynamics (card call-sign) | DYN — dynamique du vol (indicatif de fiche) | The card call-sign of the Flight Dynamics (AOCS) console |
| FMECA — failure modes, effects and criticality analysis | AMDEC — analyse des modes de défaillance, de leurs effets et de leur criticité | A design analysis listing how each part can fail and what follows; the source of many contingency cards |
| FPA — focal plane array | FPA — plan focal | The detector of the imager; its temperature is controlled for imaging |
| FRR — flight readiness review | FRR — revue d'aptitude au vol | The review that confirms the spacecraft and ground segment are ready for launch |
| GPL — GNU General Public License | GPL — licence publique générale GNU | The free-software licence of the open EOSAT-1 simulator and MCS |
| GPS — Global Positioning System | GPS — système de positionnement GPS | The US navigation satellite system; EOSAT-1's receiver gives position, velocity and time |
| GSOC — German Space Operations Center | GSOC — centre allemand d'opérations spatiales | DLR's operations centre, at Oberpfaffenhofen |
| HK — housekeeping | HK — données de servitude | Telemetry that reports the health and status of the spacecraft, as opposed to payload data |
| IADC — Inter-Agency Space Debris Coordination Committee | IADC — Comité de coordination inter-agences sur les débris spatiaux | The body of space agencies that coordinates space-debris research and publishes mitigation guidelines |
| IARU — International Amateur Radio Union | IARU — Union internationale des radioamateurs | The federation of amateur radio societies that coordinates amateur-satellite frequencies |
| IMU — inertial measurement unit | IMU — centrale inertielle | A unit of gyroscopes (and sometimes accelerometers) that measures rotation |
| ISED — Innovation, Science and Economic Development Canada | ISDE — Innovation, Sciences et Développement économique Canada | The Canadian department that licenses spacecraft radio stations |
| ISO — International Organization for Standardization | ISO — Organisation internationale de normalisation | The international standards body; its space standards on ground-station cross support and debris mitigation are cited in Chapters 10 and 19 |
| ITU — International Telecommunication Union | UIT — Union internationale des télécommunications | The United Nations agency that coordinates radio frequencies and satellite filings |
| JAXA — Japan Aerospace Exploration Agency | JAXA — Agence japonaise d'exploration aérospatiale | Japan's space agency |
| LEO — low Earth orbit | LEO — orbite basse | An orbit below about 2 000 km altitude |
| LEOP — launch and early orbit phase | LEOP — phase de lancement et de début d'orbite | From separation to a stable, sun-pointing, commandable spacecraft with a known orbit; also the LEOP card family |
| LLIS — Lessons Learned Information System | LLIS — système d'information sur le retour d'expérience de la NASA | NASA's public database of lessons learned |
| LNA — low-noise amplifier | LNA — amplificateur à faible bruit | The first amplifier of a receiver, which sets its noise performance |
| LOS — loss of signal | LOS — perte du signal | The moment a ground station stops receiving the spacecraft at the end of a pass |
| LRR — launch readiness review | LRR — revue d'aptitude au lancement | The last review before launch, which confirms the launch can proceed |
| LTAN — local time of the ascending node | LTAN — heure locale du nœud ascendant | The local solar time at which a Sun-synchronous orbit crosses the equator northbound |
| MB — megabyte | Mo — mégaoctet | 10⁶ bytes |
| MCR — main control room | MCR — salle de contrôle principale | The main room of an operations centre, where a shift flies the spacecraft |
| MCS — mission control system | MCS — système de contrôle de mission | The ground software that processes telemetry, sends telecommands and runs procedures |
| MiB — mebibyte | Mio — mébioctet | 2²⁰ bytes (1 048 576 bytes) |
| MOC — mission operations centre | MOC — centre d'opérations de la mission | The facility, people and tools that fly a mission |
| NASA — National Aeronautics and Space Administration | NASA — Agence spatiale des États-Unis | The United States space agency |
| NOM — nominal (card family) | NOM — nominal (famille de fiches) | Cards for routine operations |
| OBC — on-board computer | OBC — ordinateur de bord | The computer that runs the flight software, executes telecommands and produces telemetry |
| OBCP — on-board control procedure | OBCP — procédure de contrôle bord | A procedure stored and run on board (PUS service 18) |
| OBDH — on-board data handling | OBDH — gestion de bord | The on-board computer, data buses, storage and their software |
| OCM — orbit comprehensive message | OCM — message orbital complet | The CCSDS message that combines trajectory, manoeuvre, covariance and physical data |
| OD — orbit determination | OD — détermination d'orbite | Estimating the spacecraft's orbit from tracking or GPS measurements |
| OEM — orbit ephemeris message | OEM — message d'éphémérides d'orbite | The CCSDS message that gives a predicted or reconstructed trajectory as a table of states |
| OMM — orbit mean-elements message | OMM — message d'éléments orbitaux moyens | The CCSDS message that carries mean orbital elements, the modern form of a TLE |
| OPM — orbit parameter message | OPM — message de paramètres d'orbite | The CCSDS message that gives one orbit state, optionally with planned manoeuvres |
| ORR — operational readiness review | ORR — revue d'aptitude opérationnelle | The review that confirms the operations team, procedures and ground segment are ready |
| OWLT — one-way light time | OWLT — temps de propagation aller | The time a signal takes to travel from the spacecraft to the ground, or the reverse |
| PA — power amplifier | PA — amplificateur de puissance | The transmitter stage that drives the antenna; its temperature is monitored |
| PAY — Payload Operations (card call-sign) | CU — charge utile (indicatif de fiche) | The card call-sign of the Payload Operations console |
| PDOP — position dilution of precision | PDOP — dilution de précision de position | A measure of how the geometry of the visible GPS satellites degrades the position solution |
| PLUTO — procedure language for users in test and operations | PLUTO — langage de procédures pour essais et opérations | The procedure language defined by ECSS-E-ST-70-32C |
| PROP — Propulsion (card call-sign) | PROP — propulsion (indicatif de fiche) | The card call-sign of the Propulsion console |
| PUS — Packet Utilisation Standard | PUS — norme d'utilisation des paquets | The ECSS standard (ECSS-E-ST-70-41C) that defines telecommand and telemetry services; written TC[s,st] and TM[s,st] |
| PVT — position, velocity and time | PVT — position, vitesse et temps | The solution a GPS receiver provides |
| QPSK — quadrature phase-shift keying | QPSK — modulation par déplacement de phase à quatre états | A modulation that carries two bits per symbol using four carrier phases |
| RF — radio frequency | RF — radiofréquence | The radio part of the link |
| RFI — radio-frequency interference | RFI — brouillage radioélectrique | Unwanted radio signals that degrade reception |
| RSSI — received signal strength indicator | RSSI — indicateur de puissance du signal reçu | The receiver's measure of the received signal level |
| RTN — return to normal | RTN — retour à la normale | An alarm whose value is back inside its limits; it stays in the list until acknowledged |
| RW — reaction wheel | RW — roue de réaction | A spinning wheel whose speed is changed to turn the spacecraft |
| SatNOGS — Satellite Networked Open Ground Station | SatNOGS — réseau ouvert de stations sol | An open-source, volunteer network of ground stations that receive and share satellite signals |
| SCOS-2000 — Spacecraft Control and Operations System | SCOS-2000 — système de contrôle et d'opérations de l'ESA | ESA's mission control system software |
| SEU — single-event upset | SEU — aléa logique | A bit flipped in memory or logic by a charged particle |
| SGP4 — Simplified General Perturbations 4 | SGP4 — modèle de perturbations générales simplifié 4 | The orbit propagator that must be used with two-line element sets |
| SLE — space link extension | SLE — extension de la liaison spatiale | CCSDS services that carry telemetry and telecommands between a station and a remote control centre |
| SNR — signal-to-noise ratio | RSB — rapport signal sur bruit | The ratio of signal power to noise power at the receiver |
| SoC — state of charge | SoC — état de charge | The charge left in the battery, as a percentage of its capacity |
| SPACON — spacecraft controller | SPACON — contrôleur satellite | The operator who executes procedures and keeps the log; at the FDIR / Systems console on EOSAT-1 |
| SSA — space situational awareness | SSA — surveillance de l'espace | Knowledge of the objects in orbit and the hazards they pose |
| ST — star tracker | ST — senseur stellaire | A camera that determines attitude from the stars; EOSAT-1 has two (ST1, ST2) |
| SYS — FDIR / Systems (card call-sign) | SYS — FDIR / systèmes (indicatif de fiche) | The card call-sign of the FDIR / Systems console |
| TC — telecommand | TC — télécommande | A command sent from the ground to the spacecraft |
| TCA — time of closest approach | TCA — instant de plus courte distance | The time of minimum distance in a predicted conjunction |
| TCS — thermal control subsystem | TCS — sous-système de contrôle thermique | Heaters, insulation and radiators that keep the equipment in its temperature ranges |
| TLE — two-line element set | TLE — jeu d'éléments à deux lignes | A compact set of mean orbital elements, used with the SGP4 propagator |
| TM — telemetry | TM — télémesure | Data sent from the spacecraft to the ground |
| TraCSS — Traffic Coordination System for Space | TraCSS — système de coordination du trafic spatial (États-Unis) | The US civil service being introduced to provide basic conjunction screening to operators |
| TT&C — telemetry, tracking and command | TT&C — télémesure, poursuite et télécommande | The radio subsystem and console that carry telemetry, ranging and telecommands; also its card call-sign |
| TX — transmitter | TX — émetteur | The transmitting part of the radio |
| UHF — ultra-high frequency | UHF — ultra-haute fréquence | The 300 MHz–3 GHz band; EOSAT-1's beacon is in the UHF amateur-satellite band |
| UTC — Coordinated Universal Time | UTC — temps universel coordonné | The time scale used for all operations timelines and logs |
| VC — virtual channel | VC — canal virtuel | A logical channel that shares one physical link, for example real-time and stored telemetry |
| XTCE — XML Telemetric and Command Exchange | XTCE — format XML d'échange de télémesure et de télécommande | The open standard format for exchanging a mission's telemetry and command database |

**Table D.2** — Key terms.

| Term (English) | French | Definition |
|---|---|---|
| abort | interruption (ABORT) | Stopping a card or an activity and making the spacecraft safe, when a criterion on the card is met |
| alarm | alarme | An indication that a parameter or event needs an operator's attention |
| anomaly | anomalie | Any behaviour different from what is expected, whether or not a fault is behind it |
| anomaly report | fiche d'anomalie | The record of an anomaly from first indicator to closure: what was seen, done, found and changed |
| archive | archive (des données) | The ground store of all telemetry, commands and events, used for trending and investigation |
| beacon | balise | A low-rate signal the spacecraft transmits without being commanded, so it can be found and its health read |
| bootloader | chargeur d'amorçage | The minimal on-board software that starts the computer and loads the application software |
| call sign | indicatif | The name a position uses on the voice loop ("Flight", "Systems") |
| card (operations card) | fiche (fiche d'exploitation) | A validated procedure laid out for use at the console: brief, steps, end state and next card |
| command stack | pile de commandes | The queue of telecommands prepared and checked before they are sent |
| commissioning | mise en service (recette en orbite) | The phase after LEOP in which each unit is checked out, calibrated and brought to operational use |
| conjunction | conjonction | A predicted close approach between the spacecraft and another object |
| console | console | A workstation in the control room, held by one position |
| contact (pass) | contact (passage) | The time a ground station can see the spacecraft and exchange data with it |
| contingency | contingence | A failure or abnormal situation for which a response has been prepared |
| critical command | commande critique | A telecommand whose wrong use could harm the mission; it needs a second action (arming) and the FD's GO |
| data dump | vidage | Downlinking data stored on board, such as stored telemetry or images |
| delayed telemetry | télémesure différée | Telemetry recorded on board when out of contact and downlinked later |
| de-orbit | désorbitation | Lowering the orbit so that the spacecraft re-enters the atmosphere |
| derived parameter | paramètre dérivé | A value computed on the ground from telemetry and other data, not measured on board |
| detumbling | amortissement des vitesses angulaires | Reducing the spacecraft's rotation rates after separation or a fault |
| disposal | retrait de service | The end-of-life actions that remove the spacecraft from its operational orbit or make it harmless |
| downlink | liaison descendante | The link from the spacecraft to the ground |
| eclipse | éclipse | The part of the orbit in the Earth's shadow, when the battery supplies all the power |
| end state | état final | The spacecraft state a card leaves, which is the precondition of the next card |
| escalation | escalade | Moving to a wider response, or to higher authority, when a narrower one has not cleared the fault |
| event | événement | A report the spacecraft generates when something happens on board (PUS service 5) |
| event-action rule | règle événement-action | An on-board rule that runs a function automatically when an event or monitor occurs (PUS service 19) |
| fault | défaut (panne) | An abnormal condition of a unit or function that can cause a failure |
| failure | défaillance | The loss of a required function |
| flight dynamics | dynamique du vol | Orbit and attitude determination, prediction and manoeuvre planning |
| GO / NO-GO | GO / NO-GO | The decision, given by the FD after polling the positions, to proceed or not |
| ground segment | segment sol | Everything on the ground needed to operate the mission: stations, networks, control centre and tools |
| ground station | station sol | An antenna and its equipment that communicate with the spacecraft |
| ground track | trace au sol | The path of the point directly below the spacecraft on the Earth's surface |
| handover (shift handover) | passation de consignes | The structured transfer of the spacecraft's state, open items and plans from one shift to the next |
| hold | attente (HOLD) | A pause in a card while the team assesses; resumed on the FD's authority |
| housekeeping telemetry | télémesure de servitude | Periodic telemetry reporting the spacecraft's health (PUS service 3) |
| interlock | verrouillage | A condition that must be met before a command is accepted, such as before arming the thruster |
| lessons learned | retour d'expérience (REX) | What an anomaly, rehearsal or mission teaches, recorded and turned into changes |
| limit (yellow, red) | limite (jaune, rouge) | The bands against which a parameter is checked: yellow warns, red calls for action |
| link budget | bilan de liaison | The calculation of received signal quality from transmitter power, gains and losses |
| link margin | marge de liaison | How far the received signal quality exceeds what is needed |
| load shedding | délestage | Switching off loads, in a fixed order, to protect the battery |
| logbook (console log) | journal de bord (journal de console) | The time-stamped record of commands, decisions, notes and events of a shift |
| manoeuvre | manœuvre | A planned thruster firing that changes the orbit |
| mission phase | phase de mission | A period of the mission with its own objectives and rules: LEOP, commissioning, routine operations, end of life |
| mnemonic | mnémonique | The short identifier of a parameter or command, such as `eps.bat_soc` or `EPS_POWER_ON` |
| momentum desaturation | désaturation des roues | Removing stored angular momentum from the reaction wheels with magnetorquers or thrusters |
| on-board monitoring | surveillance bord | On-board checking of parameters against limits (PUS service 12) |
| on-board schedule | plan bord | The list of time-tagged telecommands stored on board for later execution (PUS service 11) |
| operations centre | centre d'opérations | The rooms, people and tools from which a mission is flown |
| pass plan | plan de passage | The planned sequence of activities, commands and checks for one ground-station pass |
| passivation | passivation | Removing stored energy (propellant, battery charge, spinning wheels) at end of life so the spacecraft cannot break up |
| payload | charge utile | The instrument that performs the mission, here the multispectral imager |
| position | poste | A role in the control room with its own console, duties and command scope |
| precondition | condition préalable | A state that must be true before a card may start; a box that cannot be ticked is a NO-GO |
| procedure | procédure | A validated, step-by-step instruction for an operation |
| procedure runner | exécuteur de procédures | MCS software that steps through a procedure, sends its commands and checks its verifications |
| reaction wheel | roue de réaction | See RW (Table D.1) |
| recovery | reprise | Restoring the spacecraft to its normal configuration after a fault |
| red line | ligne rouge | A limit that must never be crossed; crossing it calls for immediate action |
| redundancy | redondance | Having a spare unit or path to take over from a failed one |
| re-entry | rentrée atmosphérique | The spacecraft's descent into the atmosphere, where it burns up |
| rehearsal | répétition (simulation opérationnelle) | A full run of an operation, with the team, on the simulator before flight |
| routine operations | opérations de routine | The long phase of planned, repeated operations after commissioning |
| safe mode | mode survie | An autonomous, minimal-power configuration the spacecraft enters to protect itself after a fault |
| shelve (an alarm) | mettre en attente | Temporarily suppress a known alarm, with authority and a time limit |
| shift | quart (équipe de quart) | The team on duty for a period, and that period |
| simulation campaign | campagne de simulations | A planned series of simulations to validate procedures and train the team |
| staleness | péremption | The age of a telemetry value; a stale value is one the ground no longer knows |
| state of charge | état de charge | See SoC (Table D.1) |
| switchover | basculement | Changing from a unit to its redundant twin |
| synoptic display | synoptique | A display that shows a subsystem as a diagram with live values |
| time-tagged command | télécommande datée | A telecommand stored on board and executed at a given time |
| trend | tendance | The evolution of a parameter over time, used to see slow degradation |
| under-voltage | sous-tension | A bus or battery voltage below its limit |
| uplink | liaison montante | The link from the ground to the spacecraft |
| verification (command verification) | vérification (des requêtes) | Confirmation that a telecommand was accepted, started and completed on board (PUS service 1) |
| voice loop | boucle vocale | An audio channel shared by the positions that need to talk about one subject |
| watchdog | chien de garde | A timer that restarts the on-board computer if the software stops responding |
