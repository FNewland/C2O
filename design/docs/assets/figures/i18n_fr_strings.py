"""French text for the textbook figures (used by i18n_fig.tr when FIG_LANG=fr).

Keys are the exact strings each English generator sets (titles, labels, ticks,
legend entries, annotations, table cells, including the numbers its f-strings
produce). Values are European French per i18n/STYLE_FR.md and glossary.csv:
decimal comma, units after a no-break space, guillemets, bilan, PIRE/TEB,
SCAO, k€, Go. Plain spaces are fine here — i18n_fig applies the no-break /
narrow no-break spaces (before units, ':', ';', '?', inside « »,
thousands groups) when it renders the string.

Bare numbers and strings made only of numbers, units, symbols and acronyms
(e.g. '−164.1 dB', 'PDR', '300 km') need no entry: i18n_fig converts them.
If a generator's English text changes, its old key no longer matches and the
French build prints FR-MISSING for the new string.

To refresh the list of source strings:
    FIG_HARVEST=/tmp/h python3 make_all.py     # writes /tmp/h/<figure>.json
"""

# Strings that recur across figures
COMMON = {
    "Phase A": "Phase A",
    "Phase B": "Phase B",
    "Phase C": "Phase C",
    "Phase D": "Phase D",
    "Phase E": "Phase E",
    "Phase F": "Phase F",
    "Payload": "Charge utile",
    "Commissioning": "Recette en orbite",
    "Nominal operations": "Opérations nominales",
    "Thermal": "Thermique",
    "Power": "Énergie",
    "Comms": "Télécom",
    "Stakeholder need": "Besoin des parties prenantes",
    "Space segment": "Segment spatial",
    "Ground segment": "Segment sol",
    "User segment": "Segment utilisateur",
    "Gain (dBi)": "Gain (dBi)",
    "Launch": "Lancement",
    "Operations": "Opérations",
}

PER_FIGURE = {
# ---------------------------------------------------------------- Ch 11
"fig_antenna_pattern": {
    "Angle from boresight (deg)": "Angle par rapport à l'axe de visée (°)",
    "3 m parabolic dish — G = 35 dBi, HPBW ≈ 3.1°": "Parabole 3 m — G = 35 dBi, ouverture ≈ 3,1°",
    "S-band patch — G = 6 dBi, HPBW ≈ 80°": "Patch bande S — G = 6 dBi, ouverture ≈ 80°",
    "half-power beamwidth\n(shaded)": "ouverture à\nmi-puissance (grisée)",
    "sidelobes\n(−17.6 dB first)": "lobes secondaires\n(premier à −17,6 dB)",
    "half-power beamwidth (shaded)": "ouverture à mi-puissance (zone grisée)",
    "Antenna gain patterns at 2.25 GHz\nhigh-gain dish vs low-gain patch":
        "Diagrammes de rayonnement à 2,25 GHz\nparabole à grand gain et patch à faible gain",
},
# ---------------------------------------------------------------- Ch 10
"fig_aocs_loop": {
    "Controller": "Correcteur",
    "control law\n(PD / PID)": "loi de commande\n(PD / PID)",
    "Actuators": "Actionneurs",
    "wheels,\nmagnetorquers,\nthrusters": "roues,\nmagnétocoupleurs,\npropulseurs",
    "Spacecraft\ndynamics": "Dynamique\nde l'engin",
    "reference\nattitude $q_{ref}$": "attitude de\nréférence $q_{ref}$",
    "error": "erreur",
    "torque\ndemand": "couple\ndemandé",
    "Disturbance torques $T_{ext}$": "Couples perturbateurs $T_{ext}$",
    "gravity gradient, drag, SRP,\nresidual magnetic dipole (§10.2)":
        "gradient de gravité, traînée, pression\nsolaire, dipôle magnétique résiduel (§10.2)",
    "true\nattitude\n$q, \\omega$": "attitude\nréelle\n$q, \\omega$",
    "Sensors": "Capteurs",
    "star tracker,\nSun sensors,\nmagnetometer, gyros": "senseur stellaire,\nsenseurs solaires,\nmagnétomètre, gyros",
    "Attitude estimator": "Estimateur d'attitude",
    "Kalman filter fuses the\nmeasurements into $\\hat{q}, \\hat{\\omega}$":
        "le filtre de Kalman fusionne\nles mesures en $\\hat{q}, \\hat{\\omega}$",
    "measurements": "mesures",
    "estimated\nattitude $\\hat{q}$": "attitude\nestimée $\\hat{q}$",
    "sensor noise, bias, misalignment": "bruit, biais et désalignement des capteurs",
    "The loop runs in the flight software; the same structure applies\nto every "
    "sensor/actuator architecture in this chapter.":
        "La boucle s'exécute dans le logiciel de vol ; la même structure vaut pour\ntoutes "
        "les architectures capteurs/actionneurs du chapitre.",
},
# ---------------------------------------------------------------- Ch 09
"fig_battery_dod": {
    "NMC (fit)": "NMC (ajustement)",
    "NCA (fit)": "NCA (ajustement)",
    "LFP (fit)": "LFP (ajustement)",
    "Measured (Preger et al. 2020)": "Mesures (Preger et al. 2020)",
    "1-yr LEO": "LEO 1 an",
    "3-yr LEO": "LEO 3 ans",
    "5-yr LEO": "LEO 5 ans",
    "EOSat-3U: 22 Wh pack,\nDoD 13 % → 29 k cycles": "EOSat-3U : batterie de 22 Wh,\nDoD 13 % → 29 000 cycles",
    "Depth of discharge (% of full capacity)": "Profondeur de décharge (% de la capacité totale)",
    "Cycles to 80 % capacity": "Cycles jusqu'à 80 % de la capacité",
    "Cycle life vs DoD — commercial 18650 cells, 25 °C": "Durée de vie selon la DoD — éléments 18650 commerciaux, 25 °C",
},
# ---------------------------------------------------------------- Ch 07
"fig_beta_eclipse": {
    "ISS envelope ±(i + 23.4°) = ±75°": "Enveloppe ISS ±(i + 23,4°) = ±75°",
    "β* = 70° at 400 km — fully sunlit beyond": "β* = 70° à 400 km — sans éclipse au-delà",
    "SSO band −24° … −17° (set by LTAN)": "Bande SSO −24° … −17° (fixée par la LTAN)",
    "Day of year": "Jour de l'année",
    "β-angle (deg)": "Angle β (°)",
    "β-angle through the year": "Angle β au cours de l'année",
    "ISS-like (51.6°, 400 km)": "Type ISS (51,6°, 400 km)",
    "SSO 10:30 LTAN (98°, 600 km)": "SSO, LTAN 10:30 (98°, 600 km)",
    "max 39 % at β = 0 (400 km)": "max. 39 % à β = 0 (400 km)",
    "max 37 % (600 km)": "max. 37 % (600 km)",
    "fully sunlit for |β| ≥ β*:\nβ* = 70° (400 km), 66° (600 km)":
        "sans éclipse pour |β| ≥ β* :\nβ* = 70° (400 km), 66° (600 km)",
    "Eclipse fraction of orbit (%)": "Fraction d'éclipse de l'orbite (%)",
    "Eclipse fraction vs β-angle": "Fraction d'éclipse selon l'angle β",
},
# ---------------------------------------------------------------- Ch 13
"fig_bom_tree": {
    "Item ID": "Réf. article",
    "Description": "Désignation",
    "Qty": "Qté",
    "Mass\n(g)": "Masse\n(g)",
    "Power\n(W)": "Puiss.\n(W)",
    "Cost\n(kCAD)": "Coût\n(k\\$ CA)",
    "TRL\n(min)": "TRL\nmin.",
    "Lead\n(wk)": "Délai\n(sem.)",
    "Indent = BOM level (0 spacecraft, 1 subsystem, 2 assembly,\n"
    "3 component, 4 part). Bold rows are roll-ups of the rows beneath them.":
        "Retrait = niveau de nomenclature (0 satellite, 1 sous-système,\n"
        "2 ensemble, 3 composant, 4 pièce). Les lignes en gras consolident\n"
        "les lignes situées en dessous.",
    "Spacecraft": "Satellite",
    "Structure": "Structure",
    "Electrical power": "Énergie",
    "Solar array assembly": "Générateur solaire",
    "Solar cell string": "Chaîne de cellules",
    "Azur 3G30C cell": "Cellule Azur 3G30C",
    "Bypass diode": "Diode de dérivation",
    "Substrate panel": "Panneau substrat",
    "Battery assembly": "Ensemble batterie",
    "Power board": "Carte d'alimentation",
    "On-board computer": "Calculateur de bord",
    "Attitude control": "Contrôle d'attitude",
    "Communications": "Télécommunications",
    "Payload (imager)": "Charge utile (imageur)",
    "Harness": "Harnais",
    "Roll-up rules: mass, power and cost are quantity-weighted sums of the\n"
    "children; TRL is the minimum and lead time the maximum over the children.\n"
    "Leaf values are per unit (illustrative).":
        "Consolidation : masse, puissance et coût sont les sommes des enfants\n"
        "pondérées par les quantités ; le TRL est le minimum et le délai le\n"
        "maximum des enfants. Valeurs des feuilles par unité (indicatives).",
},
# ---------------------------------------------------------------- Ch 02
"fig_canadian_sector": {
    "The Canadian space sector — illustrative map of actors": "Le secteur spatial canadien — carte indicative des acteurs",
    "Federal": "Fédéral",
    "· Canadian Space Agency (CSA)": "· Agence spatiale canadienne (ASC)",
    "· ISED (spectrum licensing)": "· ISDE (licences de spectre)",
    "· Global Affairs Canada (GAC)": "· Affaires mondiales Canada (AMC)",
    "· GAC: RSSSA, export permits": "· AMC : LSTS, licences d'exportation",
    "Industry primes": "Maîtres d'œuvre",
    "New space": "New Space",
    "· GHGSat (methane)": "· GHGSat (méthane)",
    "Universities & labs": "Universités et laboratoires",
    "Funding": "Financement",
    "· CSA STDP": "· ASC — PDTS",
    "· CSA FAST": "· ASC — VITES (FAST)",
    "· CSA CSEP": "· ASC — CSEP",
    "· NSERC / CFI · Provincial": "· CRSNG / FCI · provinces",
    "International ties": "Liens internationaux",
    "· NASA Artemis · ISS": "· NASA Artemis · ISS",
    "· ESA cooperation": "· Coopération avec l'ESA",
    "· ITU · COPUOS": "· UIT · CUPEEA",
    "· Five Eyes (defence)": "· Groupe des cinq (défense)",
    "End users": "Utilisateurs finaux",
    "· Climate / GHG monitoring · Arctic surveillance · Maritime traffic":
        "· Surveillance du climat et des GES · surveillance de l'Arctique · trafic maritime",
    "· Remote-area connectivity (broadband / IoT)": "· Connectivité des régions éloignées (haut débit / IdO)",
    "· Defence ISR · Disaster response · Forestry & agriculture":
        "· Renseignement et surveillance (défense) · catastrophes · forêts et agriculture",
    "· Indigenous community-led monitoring": "· Surveillance menée par les communautés autochtones",
    "· MDA Space · Telesat": "· MDA Space · Telesat",
    "· Magellan Aerospace": "· Magellan Aerospace",
    "· ABB Canada": "· ABB Canada",
    "· Kepler Communications": "· Kepler Communications",
    "· NorthStar (SSA)": "· NorthStar (SSA)",
    "· Mission Control · ExoFly": "· Mission Control · ExoFly",
    "· UTIAS · McGill · uOttawa": "· UTIAS · McGill · uOttawa",
    "· Western · Calgary · UBC": "· Western · Calgary · UBC",
    "· Concordia · Sherbrooke": "· Concordia · Sherbrooke",
    "· York · Laval · Dalhousie": "· York · Laval · Dalhousie",
},
# ---------------------------------------------------------------- Ch 12
"fig_cds_envelope": {
    "deployment switches\n(−Z rail ends; CDS: at least\none, actuated in the deployer)":
        "interrupteurs de déploiement\n(extrémités −Z des rails ; CDS : au\nmoins un, actionné dans le déployeur)",
    "6.5 mm protrusion\nenvelope on ±X/±Y faces\n(between rails, stowed)":
        "saillie max. 6,5 mm\nsur les faces ±X/±Y\n(entre les rails, replié)",
    "RBF pin access\n(accessible in the deployer)": "accès à la goupille RBF\n(dans le déployeur)",
    "CG within ±2 cm (X, Y)\nand ±7 cm (Z) of the\ngeometric centre (3U)": "CdG à ±2 cm (X, Y)\net ±7 cm (Z) du centre\ngéométrique (3U)",
    "hard-anodised Al rails\n(4 ×, 8.5 × 8.5 mm)": "rails Al anodisé dur\n(4 ×, 8,5 × 8,5 mm)",
    "rail-end contact pads\n(stand-offs)": "patins de contact en bout\nde rail (entretoises)",
    "Side view (X–Z)": "Vue de côté (X–Z)",
    "CG box\n±20 mm": "boîte CdG\n±20 mm",
    "rails slide in the deployer guide channels;\nno protrusion beyond the rail envelope\n"
    "except the 6.5 mm allowance\nbetween the rails":
        "les rails coulissent dans les\nglissières du déployeur ; aucune saillie\nhors de l'enveloppe des rails, sauf la\n"
        "tolérance de 6,5 mm entre les rails",
    "PC/104 stack\ninside": "pile PC/104\nà l'intérieur",
    "End view (X–Y), 1U cross-section": "Vue en bout (X–Y), section 1U",
},
# ---------------------------------------------------------------- Ch 04
"fig_conops_timeline": {
    "Mission operations timeline (representative LEO mission)":
        "Chronologie des opérations (mission LEO représentative)",
    "LEOP": "LEOP",
    "1–3 days": "1 à 3 jours",
    "Separation, antenna deploy,\nfirst contact, detumble,\ninitial health check":
        "séparation, déploiement d'antenne,\npremier contact, amortissement,\nbilan de santé initial",
    "2–4 weeks": "2 à 4 semaines",
    "Subsystem checkout,\npayload calibration, first light,\norbit determination":
        "vérification des sous-systèmes,\nétalonnage charge utile, première\nlumière, restitution d'orbite",
    "Months to years": "Mois à années",
    "Pass planning, imaging, downlink,\nmomentum management,\nanomaly response":
        "planification des passages, prises\nde vue, transmission au sol, gestion\ndu moment cinétique, anomalies",
    "Extended ops": "Prolongation",
    "Beyond design life": "Hors durée nominale",
    "Continued operations\nwith degraded performance": "poursuite des opérations\navec performances dégradées",
    "Disposal": "Fin de vie",
    "Days to months": "Jours à mois",
    "Passivation; de-orbit\nmanoeuvre or natural decay\n(≤ 25-yr decay clock)":
        "passivation ; manœuvre de\ndésorbitation ou rentrée naturelle\n(délai de rentrée ≤ 25 ans)",
    "time": "temps",
},
# ---------------------------------------------------------------- Ch 16
"fig_cost_funnel": {
    "point estimate": "estimation ponctuelle",
    "Parametric  ± 30–50 %": "Paramétrique  ± 30–50 %",
    "Analogy  ± 20–40 %": "Analogique  ± 20–40 %",
    "Bottom-up  ± 10–20 %": "Ascendante  ± 10–20 %",
    "Phase 0/A": "Phase 0/A",
    "Estimate accuracy, ± 1σ (% of estimate)": "Précision de l'estimation, ± 1σ (% de l'estimation)",
    "Lifecycle phase (design maturity)": "Phase du cycle de vie (maturité de la conception)",
    "± 1σ accuracy band": "bande de précision ± 1σ",
},
"fig_cost_scurve": {
    "Total mission cost (kCAD)": "Coût total de la mission (k\\$ CA)",
    "Probability that cost ≤ x": "Probabilité que le coût soit ≤ x",
    "point estimate (CBE)\n889.0 kCAD → P47": "estimation ponctuelle (CBE)\n889,0 k\\$ CA → P47",
    "right-skewed tail →": "queue étirée à droite →",
    "cost reserve P50 → P80\n= 56 kCAD": "réserve P50 → P80\n= 56 k\\$ CA",
    "P50 = 893 kCAD": "P50 = 893 k\\$ CA",
    "P70 = 928 kCAD": "P70 = 928 k\\$ CA",
    "P80 = 949 kCAD": "P80 = 949 k\\$ CA",
    "Monte Carlo, 200 000 draws, elements independent (1σ as % of estimate):\n"
    "  COTS bus hardware (5.0): normal, 1σ = 10 %\n"
    "  Custom payload (4.0): lognormal, 1σ = 30 %\n"
    "  Integration and test (6.0): lognormal, 1σ = 25 %\n"
    "  Software (7.0): triangular, 1σ = 40 %\n"
    "  PM / SE / MA (1.0–3.0): uniform, 1σ = 25 %\n"
    "  Launch (8.0): normal, 1σ = 15 %\n"
    "  Ground segment (9.0): normal, 1σ = 10 %\n"
    "  Operations (10.0): uniform, 1σ = 25 %":
        ("Monte-Carlo, 200 000 tirages, éléments indépendants (1σ en % de l'estimation) :\n"
        "  Matériel plateforme COTS (5.0) : normale, 1σ = 10 %\n"
        "  Charge utile spécifique (4.0) : log-normale, 1σ = 30 %\n"
        "  Intégration et essais (6.0) : log-normale, 1σ = 25 %\n"
        "  Logiciel (7.0) : triangulaire, 1σ = 40 %\n"
        "  GP / IS / AM (1.0–3.0) : uniforme, 1σ = 25 %\n"
        "  Lancement (8.0) : normale, 1σ = 15 %\n"
        "  Segment sol (9.0) : normale, 1σ = 10 %\n"
        "  Opérations (10.0) : uniforme, 1σ = 25 %"),
},
# ---------------------------------------------------------------- Ch 04
"fig_data_pipeline": {
    "Instrument": "Instrument",
    "GB/day =\nrate × duty\ncycle": "Go/jour =\ndébit × rapport\ncyclique",
    "On-board\nstorage": "Stockage\nà bord",
    "GB ≥ 1 day\nof data\n(2× margin)": "Go ≥ 1 jour\nde données\n(marge 2×)",
    "Downlink": "Liaison\ndescendante",
    "GB/pass =\nrate × contact\ntime": "Go/passage =\ndébit × durée\nde contact",
    "Ground\nreception": "Réception\nau sol",
    "passes/day,\nstation\nnetwork": "passages/jour,\nréseau de\nstations",
    "Processing\nL0→L1→L2": "Traitement\nL0→L1→L2",
    "latency (h):\nalgorithms,\ncompute": "latence (h) :\nalgorithmes,\ncalcul",
    "Archive": "Archive",
    "catalogue,\nAPI, long-term\nstorage": "catalogue,\nAPI, stockage\nà long terme",
    "User\ndelivery": "Livraison aux\nutilisateurs",
    "latency (h):\nnetwork\nbandwidth": "latence (h) :\nbande passante\ndu réseau",
    "RF link\n(S/X-band)": "liaison RF\n(bande S/X)",
    "terrestrial\nnetwork": "réseau\nterrestre",
    "Sustainability condition: daily downlink capacity ≥ daily data generated,\n"
    "otherwise on-board storage fills.":
        "Condition de viabilité : capacité quotidienne de transmission ≥ données\n"
        "produites par jour, sinon le stockage à bord se remplit.",
},
# ---------------------------------------------------------------- Ch 11
"fig_data_volume": {
    "0.0023 GB/day": "0,0023 Go/jour",
    "0.24 GB/day": "0,24 Go/jour",
    "0.96 GB/day": "0,96 Go/jour",
    "12 GB/day": "12 Go/jour",
    "48 GB/day": "48 Go/jour",
    "UHF 9.6 kbit/s": "UHF 9,6 kbit/s",
    "S-band 1 Mbit/s": "Bande S 1 Mbit/s",
    "S-band 4 Mbit/s": "Bande S 4 Mbit/s",
    "X-band 50 Mbit/s": "Bande X 50 Mbit/s",
    "X-band 200 Mbit/s": "Bande X 200 Mbit/s",
    "Daily downlink capacity (GB/day, log)": "Capacité quotidienne de transmission (Go/jour, log)",
    "Daily downlink capacity by band\n(4 × 8-min passes, single polar station)":
        "Capacité quotidienne de transmission par bande\n(4 passages de 8 min, une station polaire)",
    "HK only (5 MB)": "Servitude seule (5 Mo)",
    "Imager, 1 band (0.5 GB)": "Imageur, 1 bande (0,5 Go)",
    "4-band imager (2.5 GB)": "Imageur 4 bandes (2,5 Go)",
    "SAR, compressed (30 GB)": "SAR, compressé (30 Go)",
    "Hyperspectral (60 GB)": "Hyperspectral (60 Go)",
    "payload\nproduction:": "production\ncharge utile :",
},
# ---------------------------------------------------------------- Ch 18
"fig_fdir_hierarchy": {
    "Level 0": "Niveau 0",
    "Hardware": "Matériel",
    "Detection: built-in watchdog": "Détection : chien de garde intégré",
    "Response: component reset": "Réponse : réinitialisation du composant",
    "Latency: milliseconds": "Latence : millisecondes",
    "e.g. processor watchdog timer": "p. ex. chien de garde du processeur",
    "Level 1": "Niveau 1",
    "Unit": "Équipement",
    "Detection: unit-level monitoring": "Détection : surveillance au niveau équipement",
    "Response: unit reconfiguration": "Réponse : reconfiguration de l'équipement",
    "Latency: seconds": "Latence : secondes",
    "e.g. EPS over-current trip": "p. ex. disjonction sur surintensité EPS",
    "Level 2": "Niveau 2",
    "Subsystem": "Sous-système",
    "Detection: subsystem health check": "Détection : contrôle de santé du sous-système",
    "Response: subsystem fallback mode": "Réponse : mode de repli du sous-système",
    "Latency: seconds to minutes": "Latence : secondes à minutes",
    "e.g. switch to backup star tracker": "p. ex. bascule sur le senseur stellaire secours",
    "Level 3": "Niveau 3",
    "System": "Système",
    "Detection: system-level anomaly detection": "Détection : anomalies au niveau système",
    "Response: mode change: enter Safe": "Réponse : changement de mode → survie",
    "Latency: minutes": "Latence : minutes",
    "e.g. transition to safe mode": "p. ex. passage en mode survie",
    "Level 4": "Niveau 4",
    "Ground": "Sol",
    "Detection: human-in-the-loop diagnosis": "Détection : diagnostic avec opérateur humain",
    "Response: ground-command recovery": "Réponse : reprise par télécommande sol",
    "Latency: hours to days": "Latence : heures à jours",
    "e.g. anomaly investigation and patch": "p. ex. analyse d'anomalie et correctif",
    "What each layer does": "Rôle de chaque niveau",
    "FDIR layer": "Niveau FDIR",
    "escalate if the fault is not cleared": "escalade si le défaut persiste",
    "ground override: every autonomous action is\nvisible in telemetry and reversible by command":
        "primauté du sol : toute action autonome est\nvisible en télémesure et réversible par télécommande",
    "faults enter at the lowest layer that can detect them;\nthe ground is the top level":
        "un défaut est pris en charge au plus bas niveau capable de le détecter ;\nle sol est le niveau supérieur",
},
"fig_fspl": {
    "1000 km LEO slant": "LEO, oblique 1000 km",
    "polar pass, low elevation": "passage polaire, faible élévation",
    "GEO (zenith)": "GEO (zénith)",
    "Slant range (km, log)": "Distance oblique (km, log)",
    "Free-space path loss (dB)": "Affaiblissement en espace libre (dB)",
    "Free-space path loss vs slant range\nacross frequency bands":
        "Affaiblissement en espace libre selon la\ndistance oblique, par bande de fréquences",
    "VHF (150 MHz)": "VHF (150 MHz)",
    "UHF (435 MHz)": "UHF (435 MHz)",
    "S-band (2.2 GHz)": "Bande S (2,2 GHz)",
    "X-band (8.0 GHz)": "Bande X (8,0 GHz)",
    "Ka-band (26 GHz)": "Bande Ka (26 GHz)",
},
# ---------------------------------------------------------------- Ch 17
"fig_ground_segment": {
    "GROUND SEGMENT": "SEGMENT SOL",
    "Ground-station network": "Réseau de stations sol",
    "• Antenna(s)\n• RF front-end (LNA, PA)\n• Modem / baseband\n• Tracking (Doppler, pointing)\n"
    "• Data capture\n• Timing (GPS-disciplined)":
        "• Antenne(s)\n• Tête RF (LNA, PA)\n• Modem / bande de base\n• Poursuite (Doppler, pointage)\n"
        "• Acquisition des données\n• Horloge (asservie au GPS)",
    "Mission control\nsystem (MCS)": "Système de contrôle\nde mission (MCS)",
    "• Telemetry processing\n• Telecommand generation\n• Scheduling\n• Monitoring, limit checks\n"
    "• Anomaly management":
        ("• Traitement de la télémesure\n• Génération des TC\n• Ordonnancement\n"
         "• Surveillance, seuils\n• Gestion des anomalies"),
    "Flight dynamics\nsystem (FDS)": "Dynamique\ndu vol (FDS)",
    "• Orbit determination\n• Orbit prediction\n• Manoeuvre planning\n• Conjunction assessment":
        "• Restitution d'orbite\n• Prédiction d'orbite\n• Calcul des manœuvres\n• Analyse des conjonctions",
    "Data network (LAN / VPN between sites)": "Réseau de données (LAN / VPN entre sites)",
    "Mission planning system": "Planification de mission",
    "• Pass scheduling\n• Resource planning (power, data)\n• Conflict resolution":
        "• Planification des passages\n• Ressources (énergie, données)\n• Résolution des conflits",
    "Data processing and archive": "Traitement et archives",
    "• Level 0–2 processing\n• Archive / catalogue\n• Distribution to users":
        "• Traitement des niveaux 0 à 2\n• Archive / catalogue\n• Diffusion aux utilisateurs",
    "Space segment\n(spacecraft)": "Segment spatial\n(satellite)",
    "RF interface: telecommand up,\ntelemetry and payload data down":
        "Interface RF : télécommande montante,\ntélémesure et données charge utile descendantes",
    "User\nsegment": "Segment\nutilisateur",
    "products": "produits",
},
# ---------------------------------------------------------------- Ch 07
"fig_ground_track": {
    "start (ascending node)": "départ (nœud ascendant)",
    "Ottawa": "Ottawa",
    "Longitude (deg)": "Longitude (°)",
    "Latitude (deg)": "Latitude (°)",
    "Ground track — 600 km Sun-synchronous orbit\n(i = 97.79°), 1.5 revolutions":
        "Trace au sol — orbite héliosynchrone à 600 km\n(i = 97,79°), 1,5 révolution",
},
# ---------------------------------------------------------------- Ch 22
"fig_gsd": {
    "Aperture diameter (cm)": "Diamètre d'ouverture (cm)",
    "GSD vs aperture — diffraction and pixel limits\n(visible band, λ = 550 nm)":
        "GSD selon l'ouverture : limites de diffraction\net de pixel (visible, λ = 550 nm)",
    "diffraction-limited @ 400 km": "limite de diffraction à 400 km",
    "diffraction-limited @ 500 km": "limite de diffraction à 500 km",
    "diffraction-limited @ 700 km": "limite de diffraction à 700 km",
    "diffraction-limited @ 1000 km": "limite de diffraction à 1000 km",
    "pixel-limited @ 500 km (p = 6 µm, f/D = 5)": "limite pixel à 500 km (p = 6 µm, f/D = 5)",
},
# ---------------------------------------------------------------- Ch 07
"fig_hohmann": {
    "ΔV₁ = 2397 m/s (perigee burn)": "ΔV₁ = 2397 m/s (poussée au périgée)",
    "ΔV₂ = 1456 m/s (apogee burn)": "ΔV₂ = 1456 m/s (poussée à l'apogée)",
    "Total ΔV = 3854 m/s\nTransfer time = 5.29 h": "ΔV total = 3854 m/s\nDurée du transfert = 5,29 h",
    "Hohmann transfer — LEO (400 km) → GEO": "Transfert de Hohmann — LEO (400 km) → GEO",
    "Initial circular orbit (400 km altitude)": "Orbite circulaire initiale (altitude 400 km)",
    "Final circular orbit (GEO, 35786 km)": "Orbite circulaire finale (GEO, 35 786 km)",
    "Hohmann transfer ellipse (half)": "Ellipse de transfert de Hohmann (moitié)",
},
# ---------------------------------------------------------------- Ch 22
"fig_j2_nodal": {
    "Inclination (deg)": "Inclinaison (°)",
    "Nodal regression rate $\\dot{\\Omega}$ (°/day)": "Vitesse de régression nodale $\\dot{\\Omega}$ (°/jour)",
    "J₂ nodal regression vs inclination\nSun-synchronous condition shown":
        "Régression nodale due à J₂ selon l'inclinaison\ncondition héliosynchrone",
    "SSO target $\\dot{\\Omega}$ = +0.9856 °/day": "$\\dot{\\Omega}$ visée en SSO = +0,9856 °/jour",
    "i = 98.2° at 700 km": "i = 98,2° à 700 km",
},
"fig_kepler_proof": {
    "ISS (400 km)": "ISS (400 km)",
    "Sentinel-2 (786 km)": "Sentinel-2 (786 km)",
    "GPS (20 184 km)": "GPS (20 184 km)",
    "GEO (35 786 km)": "GEO (35 786 km)",
    "Altitude (km, log)": "Altitude (km, log)",
    "Orbital period (min, log)": "Période orbitale (min, log)",
    "Kepler's third law — circular-orbit\nperiod vs altitude":
        "Troisième loi de Kepler — période d'une\norbite circulaire selon l'altitude",
},
}

PER_FIGURE.update({
# ---------------------------------------------------------------- Ch 02
"fig_licensing_timeline": {
    "critical path": "chemin critique",
    "formal application": "demande formelle",
    "ITU API filing (by ISED)": "dépôt de l'API à l'UIT (par ISDE)",
    "MIFR entry → radio licence": "inscription au MIFR → licence radio",
    "Start spectrum work in Phase A: ITU coordination alone can take\nlonger than the whole development schedule.":
        "Lancez les démarches de spectre dès la phase A : la seule\n"
        "coordination UIT peut durer plus que tout le développement.",
    "Months after project kick-off": "Mois après le lancement du projet",
    "ISED pre-application (2–4 wk)": "Préconsultation ISDE (2–4 sem.)",
    "ISED technical review (3–6 mo)": "Examen technique ISDE (3–6 mois)",
    "ITU coordination (2–7 yr)": "Coordination UIT (2–7 ans)",
    "RSSSA operating licence (EO)": "Licence d'exploitation LSTS (OT)",
    "Export permits (EIPA; ITAR TAA)": "Licences d'exportation (LLEI ; TAA ITAR)",
},
# ---------------------------------------------------------------- Ch 01
"fig_lifecycle": {
    "Concept\nStudies": "Études\nde concept",
    "Pre-Phase A / 0": "Pré-phase A / 0",
    "Concept &\nTech Dev": "Concept et\ndév. techno.",
    "Preliminary\nDesign": "Conception\npréliminaire",
    "Final\nDesign": "Conception\nfinale",
    "Assembly,\nIntegration\n& Test": "Assemblage,\nintégration\net essais",
    "Operations &\nSustainment": "Exploitation\net maintien",
    "Closeout": "Clôture",
    "NASA reviews": "Revues NASA",
    "ECSS reviews": "Revues ECSS",
    "Project lifecycle phases and review gates — NASA vs ECSS":
        "Phases du cycle de vie et jalons de revue — NASA et ECSS",
},
# ---------------------------------------------------------------- Ch 11
"fig_link_budget": {
    "→ EIRP = +4.5 dBW": "→ PIRE = +4,5 dBW",
    "Transmit power (1 W)": "Puissance d'émission (1 W)",
    "Tx antenna gain (patch)": "Gain d'antenne d'émission\n(patch)",
    "Tx line losses": "Pertes de ligne\nà l'émission",
    "Free-space path loss\n(2.25 GHz, 1695 km)": "Affaiblissement en espace\nlibre (2,25 GHz, 1695 km)",
    "Atmospheric loss\n(10° elevation)": "Pertes atmosphériques\n(élévation 10°)",
    "Pointing loss": "Perte de dépointage",
    "Polarisation loss": "Perte de polarisation",
    "Rx antenna gain\n(3 m dish)": "Gain d'antenne en\nréception (parabole 3 m)",
    "System noise\ntemperature (150 K)": "Température de bruit\ndu système (150 K)",
    "Boltzmann constant\n(−10·log k)": "Constante de Boltzmann\n(−10·log k)",
    "Cumulative C/N₀ (dBHz)": "C/N₀ cumulé (dBHz)",
    "S-band downlink budget — waterfall\n(500 km SSO, 10° elevation)":
        "Bilan de liaison descendante en bande S\n(SSO 500 km, élévation 10°)",
    "Received C/N₀ = 80.4 dBHz": "C/N₀ reçu = 80,4 dBHz",
    "Required C/N₀ = 73.0 dBHz (4 Mbit/s)": "C/N₀ requis = 73,0 dBHz (4 Mbit/s)",
    "Link margin\n80.4 − 73.0 = +7.4 dB": "Marge de liaison\n80,4 − 73,0 = +7,4 dB",
},
# ---------------------------------------------------------------- Ch 08
"fig_mass_budget": {
    "Payload — 2.4 kg": "Charge utile — 2,4 kg",
    "Structure — 1.8 kg": "Structure — 1,8 kg",
    "Power (SA + battery) — 1.6 kg": "Énergie (GS + batterie) — 1,6 kg",
    "AOCS — 1.0 kg": "SCAO — 1,0 kg",
    "Comms — 0.6 kg": "Télécom — 0,6 kg",
    "OBC / harness — 0.5 kg": "OBC / harnais — 0,5 kg",
    "Propulsion — 0.4 kg": "Propulsion — 0,4 kg",
    "Thermal — 0.2 kg": "Thermique — 0,2 kg",
    "Dry-mass distribution — 8.5 kg CBE": "Répartition de la masse sèche — CBE 8,5 kg",
    "Phase A\n20%×20%": "Phase A\n20 %×20 %",
    "Phase B\n10%×10%": "Phase B\n10 %×10 %",
    "Phase C\n5%×5%": "Phase C\n5 %×5 %",
    "Phase D\n0%×0%": "Phase D\n0 %×0 %",
    "(equipment maturity × system margin, Table 8.4)": "(maturité des équipements × marge système, tableau 8.4)",
    "Mass (kg)": "Masse (kg)",
    "Margin envelope by phase": "Enveloppe de marges par phase",
    "Dry mass (CBE)": "Masse sèche (CBE)",
    "Margin: equipment + system (compound)": "Marge : équipements + système (cumulées)",
},
# ---------------------------------------------------------------- Ch 18
"fig_mode_state_machine": {
    # mode names are flight-software enums (DNT); descriptions are translated
    "SAFE MODE": "SAFE (mode survie)",
    "magnetorquers only": "magnétocoupleurs seuls",
    "standby,\nSun-pointing, 5.0 W": "veille,\npointage Soleil, 5,0 W",
    "fine pointing, 13.5 W": "pointage fin, 13,5 W",
    "reduced ops, 4.5 W": "activité réduite, 4,5 W",
    "S-band, 10.0 W": "bande S, 10,0 W",
    "survival only, magnetic Sun-pointing, beacon, 4.0 W —\nholds until the ground intervenes":
        "survie seule, pointage solaire magnétique, balise, 4,0 W —\nmaintenu jusqu'à intervention du sol",
    "separation from deployer": "séparation du déployeur",
    "angular rate < threshold": "vitesse angulaire < seuil",
    "schedule, SoC > limit": "planning, SoC > limite",
    "complete": "terminé",
    "station in view,\nlink up": "station en visibilité,\nliaison établie",
    "complete / LOS": "terminé / LOS",
    "Sun not\nin view": "Soleil\nnon visible",
    "Sun in\nview": "Soleil\nvisible",
    "fault": "défaut",
    "ground command only": "télécommande sol seule",
    "rate limit exceeded": "vitesse limite dépassée",
},
# ---------------------------------------------------------------- Ch 04
"fig_moe_mop_tpm": {
    "operational problem stated by the users": "problème opérationnel des utilisateurs",
    "“Timely crop assessments\nfor food security”": "« Évaluer les cultures à\ntemps pour la sécurité\nalimentaire »",
    "MoE · Measure of Effectiveness": "MoE · mesure d'efficacité",
    "how well the system satisfies the need": "degré de satisfaction du besoin",
    "“% of crop assessments\ndelivered within 5 days\nof acquisition”":
        "« % des évaluations de\ncultures livrées dans les\n5 jours après l'acquisition »",
    "users / stakeholders —\nevaluated in Phase E": "utilisateurs / parties\nprenantes — évaluée en phase E",
    "Mission objective": "Objectif de mission",
    "specific, measurable goal": "but précis et mesurable",
    "“Provide 10 m GSD\nmultispectral imagery,\nrevisit ≤ 5 days,\ndata latency ≤ 24 h”":
        "« Fournir une imagerie\nmultispectrale de GSD 10 m,\nrevisite ≤ 5 jours,\nlatence des données ≤ 24 h »",
    "MoP · Measure of Performance": "MoP · mesure de performance",
    "technical performance of the system": "performance technique du système",
    "“GSD ≤ 10 m at nadir”": "« GSD ≤ 10 m au nadir »",
    "systems engineer —\nverified in Phase C/D": "ingénieur système —\nvérifiée en phase C/D",
    "Technical requirement": "Exigence technique",
    "verifiable “shall” statement": "énoncé « doit » vérifiable",
    "“The payload shall achieve\nGSD ≤ 10 m at nadir from\nthe operational orbit”":
        "« La charge utile doit\natteindre une GSD ≤ 10 m\nau nadir depuis l'orbite\nopérationnelle »",
    "TPM · Technical Performance Measure": "TPM · indicateur de perf. technique",
    "design parameter tracked over time": "paramètre suivi dans le temps",
    "“Current best estimate of\nimager mass versus the\n1.5 kg allocation”":
        "« Meilleure estimation de la\nmasse de l'imageur face à\nl'allocation de 1,5 kg »",
    "design team — tracked\nin every phase": "équipe de conception —\nsuivi à chaque phase",
    "Level": "Niveau",
    "Example (agricultural monitoring)\nowner · when evaluated":
        "Exemple (surveillance agricole)\nresponsable · quand évaluée",
},
# ---------------------------------------------------------------- Ch 08
"fig_n2_matrix": {
    "AOCS": "SCAO",
    "Thermal": "Therm.",
    "Payload": "Charge\nutile",
    "Struct.": "Struct.",
    "Prop.": "Prop.",
    "Mechanical (M)": "Mécanique (M)",
    "Electrical (E)": "Électrique (E)",
    "Thermal (T)": "Thermique (T)",
    "Data (D)": "Données (D)",
    "RF (R)": "RF (R)",
    "Optical (O)": "Optique (O)",
    "Software (S)": "Logiciel (S)",
    "Interface type": "Type d'interface",
    "N² interface matrix — 6U CubeSat (illustrative)\nread from row → to column":
        "Matrice N² des interfaces — CubeSat 6U (indicatif)\nlecture de la ligne → vers la colonne",
},
# ---------------------------------------------------------------- Ch 17
"fig_ops_timeline": {
    "Early operations": "Premières opérations",
    "72 h: separation, beacon,\ndeployments, health check": "72 h : séparation, balise,\ndéploiements, bilan de santé",
    "weeks 1–4: subsystem checkout,\nAOCS calibration, payload first light":
        "semaines 1 à 4 : vérification des sous-systèmes,\nétalonnage SCAO, première lumière",
    "to month 3: performance characterisation,\nprocedure refinement":
        "jusqu'au mois 3 : caractérisation des\nperformances, mise au point des procédures",
    "routine science or service; orbit\nmaintenance; automated passes":
        "science ou service de routine ; maintien\nà poste ; passages automatisés",
    "24/7  (3 shifts)": "24 h/24, 7 j/7  (3 quarts)",
    "16/7  (2 shifts)": "16 h/24, 7 j/7  (2 quarts)",
    "8/5  (1 shift, or automated)": "8 h/24, 5 j/7  (1 quart, ou automatisé)",
    "Staffing": "Effectifs",
    "Weeks after launch": "Semaines après le lancement",
    "month 1": "mois 1",
    "month 3": "mois 3",
    "month 6": "mois 6",
    "month 12": "mois 12",
},
# ---------------------------------------------------------------- Ch 03
"fig_orbital_lifetime": {
    "< 5 yr: compliant everywhere": "< 5 ans : conforme partout",
    "5–25 yr: IADC only": "5 à 25 ans : IADC seul",
    "> 25 yr: active\ndeorbit needed": "> 25 ans : désorbitation\nactive requise",
    "Initial circular altitude (km)": "Altitude circulaire initiale (km)",
    "Natural orbital lifetime (years)": "Durée de vie orbitale naturelle (années)",
    "Orbital lifetime vs altitude, B = m/(C$_D$A)\n(mean solar activity)":
        "Durée de vie orbitale selon l'altitude, B = m/(C$_D$A)\n(activité solaire moyenne)",
    "FCC 5-year rule": "Règle FCC des 5 ans",
    "IADC 25-year rule": "Règle IADC des 25 ans",
},
# ---------------------------------------------------------------- Ch 17
"fig_pass_geometry": {
    "minimum elevation mask 5°": "masque d'élévation minimale 5°",
    "≥ 30°: high-rate\ndownlink, 2.9 min": "≥ 30° : liaison descendante\nà haut débit, 2,9 min",
    "Time from AOS (min)": "Temps depuis l'AOS (min)",
    "Elevation (deg)": "Élévation (°)",
    "S-band pass, high-latitude station, 450 km SSO\n(peak 60°, 8.5 min above the 5° mask)":
        "Passage en bande S, station à haute latitude, SSO 450 km\n(culmination 60°, 8,5 min au-dessus du masque de 5°)",
},
# ---------------------------------------------------------------- Ch 10
"fig_pointing_tree": {
    "Star tracker NEA": "NEA du senseur stellaire",
    "Gyro bias residual": "Biais gyrométrique résiduel",
    "Time-tag uncertainty": "Incertitude de datation",
    "RW micro-vibration": "Microvibrations des RW",
    "Gravity-gradient torque": "Couple de gradient de gravité",
    "Drag torque": "Couple de traînée",
    "Thruster minimum impulse": "Impulsion min. des propulseurs",
    "Mounting alignment": "Alignement de montage",
    "Thermal distortion": "Distorsion thermique",
    "Structural flexure": "Flexion structurale",
    "Contribution (1σ, millidegrees)": "Contribution (1σ, millidegrés)",
    "Pointing error budget (m°)\ntotal RSS = 47.9 m°  ·  allocation ≤ 60 m°":
        "Bilan d'erreurs de pointage (m°)\nRSS totale = 47,9 m°  ·  allocation ≤ 60 m°",
    "Allocation 60 m°": "Allocation 60 m°",
    "Total RSS 47.9 m°": "RSS totale 47,9 m°",
    "Knowledge group: RSS = 13.3 m°": "Groupe connaissance : RSS = 13,3 m°",
    "Control group: RSS = 24.3 m°": "Groupe commande : RSS = 24,3 m°",
    "Alignment group: RSS = 39.1 m°": "Groupe alignement : RSS = 39,1 m°",
},
# ---------------------------------------------------------------- Ch 09
"fig_power_modes": {
    "Generation (W)": "Production (W)",
    "Power generation across one orbit": "Production d'énergie sur une orbite",
    "solar-array\ngeneration": "production du\ngénérateur solaire",
    "eclipse": "éclipse",
    "Solar-array generation": "Production du générateur solaire",
    "Eclipse": "Éclipse",
    "Time in orbit (min)": "Temps sur l'orbite (min)",
    "Load (W)": "Charge (W)",
    "Stacked load profile by subsystem (illustrative)": "Profil de charge cumulé par sous-système (indicatif)",
    "Bus / OBC / AOCS": "Plateforme / OBC / SCAO",
    "Thermal heaters": "Réchauffeurs thermiques",
    "Payload imaging (sunlit only)": "Prise de vue (au soleil uniquement)",
    "Comms downlink": "Transmission au sol",
},
# ---------------------------------------------------------------- Ch 12
"fig_propulsion_map": {
    "Cold gas · < 1 W (valve)": "Gaz froid · < 1 W (vanne)",
    "Warm gas / resistojet · 5–15 W": "Gaz chaud / résistojet · 5–15 W",
    "Green\nmonopropellant\n2–10 W (preheat)": "Monergol vert\n2–10 W\n(préchauffage)",
    "Electrospray / FEEP\n20–60 W": "Électronébulisation\n/ FEEP, 20–60 W",
    "Hall effect\n50–300 W": "Effet Hall\n50–300 W",
    "CubeSat power envelope ≈ 20–60 W during firing:\nelectrospray fits; Hall-effect thrusters need ≥ 50 W":
        "Puissance disponible sur CubeSat ≈ 20–60 W en poussée :\n"
        "l'électronébulisation convient ; l'effet Hall exige ≥ 50 W",
    "cold gas: Isp 60 s,\n1.05 kg propellant": "gaz froid : Isp 60 s,\n1,05 kg de gaz",
    "green monoprop.: Isp 235 s,\n0.249 kg propellant": "monergol vert : Isp 235 s,\n0,249 kg d'ergol",
    "electrospray: Isp 1200 s,\n0.048 kg propellant": "électronébulisation :\nIsp 1200 s, 0,048 kg d'ergol",
    "Thrust": "Poussée",
    "Specific impulse $I_{sp}$ (s)": "Impulsion spécifique $I_{sp}$ (s)",
    "§12.2.5 design points\n(ΔV = 112 m/s, 5 kg dry)": "Points de conception du §12.2.5\n(ΔV = 112 m/s, 5 kg à sec)",
    "CubeSat propulsion options:\nspecific impulse versus thrust":
        "Options de propulsion pour CubeSat :\nimpulsion spécifique selon la poussée",
},
# ---------------------------------------------------------------- Ch 15
"fig_rbd_wheels": {
    "A: three wheels in series": "A : trois roues en série",
    "all three must work": "les trois doivent fonctionner",
    "Wheel 1": "Roue 1",
    "Wheel 2": "Roue 2",
    "Wheel 3": "Roue 3",
    "Wheel 4": "Roue 4",
    "one wheel failure ends 3-axis control": "la panne d'une roue met fin au contrôle 3 axes",
    "B: four wheels, 3-of-4 voting": "B : quatre roues, vote 3 sur 4",
    "any three of the four must work (k-of-n)": "3 roues quelconques sur 4 doivent fonctionner",
    "3\nof\n4": "3\nsur\n4",
    "one wheel may fail: any three span all three axes (Chapter 10 §10.3)":
        "une panne tolérée : 3 roues couvrent les 3 axes (chap. 10, §10.3)",
},
# ---------------------------------------------------------------- Ch 02
"fig_regulatory_framework": {
    "Space activity": "Activité spatiale",
    "design · build · launch\noperate · distribute data": "concevoir · fabriquer · lancer\nexploiter · diffuser les données",
    "CSA": "ASC",
    "Canadian Space Agency\nAct: coordination,\npolicy, funding": "Loi sur l'Agence\nspatiale canadienne ;\npolitique, financement",
    "ISED": "ISDE",
    "Radiocommunication\nAct: spectrum and\nradio licences": "Loi sur la\nradiocommunication :\nspectre et licences\nradio",
    "GAC": "AMC",
    "RSSSA: remote-sensing\nlicence; Export and\nImport Permits Act": "LSTS (licence de\ntélédétection) ;\nLLEI (exportation,\nimportation)",
    "PSPC": "SPAC",
    "Controlled Goods\nProgram (Defence\nProduction Act)": "Programme des\nmarchandises\ncontrôlées (Loi sur la\nproduction de défense)",
    "DND / DRDC": "MDN / RDDC",
    "National Defence Act;\ndual-use technology,\nsecurity": "Loi sur la défense\nnationale ; double\nusage, sécurité",
    "Transport Canada": "Transports Canada",
    "launch and re-entry\n(Bill C-28, not yet\nin force)": "lancements et rentrées\n(projet de loi C-28,\npas encore en vigueur)",
    "ITU": "UIT",
    "Radio Regulations,\nMIFR; filed by ISED\nfor Canada": "Règlement des\nradiocommunications,\nMIFR ; dépôts par\nISDE pour le Canada",
    "UN COPUOS": "CUPEEA (ONU)",
    "treaties: registration;\ndebris-mitigation\nguidelines": "traités :\nimmatriculation ;\nlignes directrices\nsur les débris",
    "missile-technology\ncontrols; ECL\nGroup 6, via GAC": "technologies de\nmissiles ; LEC\ngroupe 6, via AMC",
    "Federal regulators and their statutes": "Organismes fédéraux et leurs lois",
    "International bodies": "Organismes internationaux",
},
# ---------------------------------------------------------------- Ch 05
"fig_requirement_hierarchy": {
    "Stakeholder need": "Besoin des parties prenantes",
    "“Monitor crop health across the Canadian\nprairies with weekly updates”":
        "« Surveiller l'état des cultures dans les\nPrairies canadiennes chaque semaine »",
    "Mission level": "Niveau mission",
    "derives": "se traduit par",
    "The system shall provide NDVI-capable imagery with GSD ≤ 10 m\nand revisit ≤ 7 days over 49–54° N, 100–115° W":
        "Le système doit fournir une imagerie permettant le NDVI, GSD ≤ 10 m,\nrevisite ≤ 7 jours sur la zone 49–54° N, 100–115° O",
    "System level": "Niveau système",
    "decomposes into": "se décompose en",
    "The payload shall\nacquire imagery in at\nleast RED (630–690 nm)\nand NIR (760–900 nm)\nbands":
        "La charge utile doit\nacquérir des images\nau moins en ROUGE\n(630–690 nm) et PIR\n(760–900 nm)",
    "The AOCS shall\nprovide pointing\naccuracy ≤ 0.5° (3σ)\nduring imaging":
        "Le SCAO doit assurer\nun pointage ≤ 0,5°\n(3σ) pendant la\nprise de vue",
    "The comms system\nshall downlink\n≥ 2 GB per day to a\nCanadian ground\nstation":
        "Les télécom. doivent\ntransmettre ≥ 2 Go\npar jour vers une\nstation sol\ncanadienne",
    "Subsystem level": "Niveau sous-système",
    "The imager shall\ncarry band-pass\nfilters 630–690 and\n760–900 nm": "L'imageur doit\nporter des filtres\npasse-bande 630–690\net 760–900 nm",
    "The star tracker\nshall provide ≤ 30\narcsec attitude\nknowledge":
        "Le senseur stellaire\ndoit fournir une\nconnaissance\nd'attitude ≤ 30″",
    "The X-band\ntransmitter shall\nprovide ≥ 2 W RF\noutput power":
        "L'émetteur bande X\ndoit fournir une\npuissance RF de\nsortie ≥ 2 W",
    "Components": "Composants",
    "allocates to": "est allouée à",
    "Component level": "Niveau composant",
    "optics, detector,\nbaffle specifications": "spéc. de l'optique,\ndu détecteur et\ndu baffle",
    "star-tracker head,\nIMU, wheel\nspecifications": "spéc. de la tête\nstellaire, de l'IMU\net des roues",
    "transmitter,\nantenna, cable-loss\nspecifications": "spéc. de l'émetteur,\nde l'antenne, pertes\ncâbles",
    "Every requirement traces up to its parent and down to its\nchildren (§5.4.3). SR-PWR-001 (power margin) not shown.":
        "Chaque exigence se trace vers son parent et vers ses\nenfants (§5.4.3). SR-PWR-001 (marge de puissance) non représentée.",
},
# ---------------------------------------------------------------- Ch 15
"fig_risk_matrix": {
    "1\nNegligible": "1\nNégligeable",
    "2\nMinor": "2\nMineure",
    "3\nModerate": "3\nModérée",
    "4\nMajor": "4\nMajeure",
    "5\nCatastrophic": "5\nCatastro-\nphique",
    "1\nVery low": "1\nTrès faible",
    "2\nLow": "2\nFaible",
    "3\nMedium": "3\nMoyenne",
    "4\nHigh": "4\nÉlevée",
    "5\nVery high": "5\nTrès élevée",
    "Consequence (severity)": "Conséquence (gravité)",
    "Likelihood": "Vraisemblance",
    "5×5 risk matrix (this book's scheme)\nwith the risks of §15.2.4": "Matrice des risques 5 × 5 (schéma de cet ouvrage)\navec les risques du §15.2.4",
    "Low 1–4": "Faible 1–4",
    "Medium 5–9": "Moyen 5–9",
    "High 10–15": "Élevé 10–15",
    "Critical 16–25": "Critique 16–25",
    "R1  Deployment mechanism failure\nR2  Communication loss after separation\nR3  ADCS misses pointing specification\nR4  Power budget negative in eclipse\nR5  COTS radiation failure (SEU/SEL)\nR6  Software bug → spurious safe mode\nR7  Thermal exceedance (hot case)\nR8  Launch delay\nR9  Spectrum licensing delay":
        "R1  Défaillance d'un mécanisme de déploiement\nR2  Perte des communications après séparation\nR3  Pointage SCAO hors spécification\nR4  Bilan de puissance négatif en éclipse\nR5  Défaillance COTS due aux radiations\nR6  Bogue → mode survie intempestif\nR7  Dépassement thermique (cas chaud)\nR8  Report du lancement\nR9  Retard de licence de spectre",
},
# ---------------------------------------------------------------- Ch 10
"fig_rw_momentum": {
    "Micro wheel 1 mN m s": "Micro-roue 1 mN m s",
    "Small wheel 10 mN m s": "Petite roue 10 mN m s",
    "Medium wheel 40 mN m s": "Roue moyenne 40 mN m s",
    "Orbits since last desaturation": "Orbites depuis la dernière désaturation",
    "Accumulated momentum (mN m s)": "Moment cinétique accumulé (mN m s)",
    "Momentum accumulation, 3U CubeSat at 500 km": "Moment cinétique accumulé, CubeSat 3U à 500 km",
    "Worst-case accumulation, 1.5 µN m": "Accumulation au pire cas, 1,5 µN m",
    "Dipole uncertainty band (0.5–1.5×)": "Incertitude sur le dipôle (0,5–1,5×)",
    "Residual dipole (0.05 A m²)": "Dipôle résiduel (0,05 A m²)",
    "Drag (solar max)": "Traînée (max. solaire)",
    "Gravity gradient": "Gradient de gravité",
    "Drag (solar min)": "Traînée (min. solaire)",
    "Solar radiation pressure": "Pression de rayonnement solaire",
    "Disturbance torque (µN m)": "Couple perturbateur (µN m)",
    "Disturbance torques, 3U CubeSat at 500 km": "Couples perturbateurs, CubeSat 3U à 500 km",
},
"fig_rw_pyramid": {
    "Four-wheel pyramid,\ncant angle β above the X–Y plane":
        "Pyramide à 4 roues,\ninclinaison β sur le plan X–Y",
    "+Z out\nof page": "+Z sortant\nde la page",
    "View along +Z:\nazimuths 90° apart": "Vue selon +Z :\nazimuts à 90°",
    "Columns of the distribution matrix D (spin axes in the body frame):\n"
    "w1 = (cos β, 0, sin β)      w2 = (0, cos β, sin β)\n"
    "w3 = (−cos β, 0, sin β)      w4 = (0, −cos β, sin β)":
        "Colonnes de la matrice de répartition D (axes des roues, repère satellite) :\n"
        "w1 = (cos β ; 0 ; sin β)      w2 = (0 ; cos β ; sin β)\n"
        "w3 = (−cos β ; 0 ; sin β)      w4 = (0 ; −cos β ; sin β)",
},
# ---------------------------------------------------------------- Ch 01
"fig_seh_processes": {
    "NASA SEH — 17 common technical processes\n(NPR 7123.1)":
        "NASA SEH — les 17 processus techniques communs\n(NPR 7123.1)",
    "SYSTEM DESIGN": "CONCEPTION DU SYSTÈME",
    "1. Stakeholder Expectations Definition": "1. Définition des attentes des parties prenantes",
    "2. Technical Requirements Definition": "2. Définition des exigences techniques",
    "3. Logical Decomposition": "3. Décomposition logique",
    "4. Design Solution Definition": "4. Définition de la solution de conception",
    "PRODUCT REALISATION": "RÉALISATION DU PRODUIT",
    "5. Product Implementation": "5. Mise en œuvre du produit",
    "6. Product Integration": "6. Intégration du produit",
    "7. Product Verification": "7. Vérification du produit",
    "8. Product Validation": "8. Validation du produit",
    "9. Product Transition": "9. Transition du produit",
    "TECHNICAL MANAGEMENT": "MANAGEMENT TECHNIQUE",
    "10. Technical Planning": "10. Planification technique",
    "11. Requirements Management": "11. Gestion des exigences",
    "12. Interface Management": "12. Gestion des interfaces",
    "13. Technical Risk Management": "13. Gestion des risques techniques",
    "14. Configuration Management": "14. Gestion de configuration",
    "15. Technical Data Management": "15. Gestion des données techniques",
    "16. Technical Assessment": "16. Évaluation technique",
    "17. Decision Analysis": "17. Analyse de décision",
},
# ---------------------------------------------------------------- Ch 11
"fig_signal_noise": {
    "BER = 10⁻⁶": "TEB = 10⁻⁶",
    "coding gain 5.5 dB": "gain de codage 5,5 dB",
    "coding gain 7.5 dB": "gain de codage 7,5 dB",
    "Eb/N₀ (dB)": "Eb/N₀ (dB)",
    "Bit error rate": "Taux d'erreur binaire",
    "BER versus Eb/N₀ (theoretical, AWGN channel)": "TEB selon Eb/N₀ (théorique, canal à BBAG)",
    "BPSK / QPSK, uncoded": "BPSK / QPSK, non codé",
    "8-PSK, uncoded": "8-PSK, non codé",
    "Non-coherent FSK": "FSK non cohérente",
    "+ convolutional (K = 7, r = 1/2)": "+ convolutif (K = 7, r = 1/2)",
    "+ conv. + RS(255,223)": "+ conv. + RS(255,223)",
},
# ---------------------------------------------------------------- Ch 09
"fig_solar_array": {
    "Orbit-average load (W)": "Charge moyenne sur l'orbite (W)",
    "Required array power, BOL (W)": "Puissance requise, BOL (W)",
    "Load → BOL power (Steps 2–3)": "Charge → puissance BOL (étapes 2 et 3)",
    "eclipse fraction = 0.00": "fraction d'éclipse = 0,00",
    "eclipse fraction = 0.20": "fraction d'éclipse = 0,20",
    "eclipse fraction = 0.38": "fraction d'éclipse = 0,38",
    "$\\eta_{sun}$ = 0.90, $\\eta_{ecl}$ = 0.79\n$L_d L_T$ = 0.86 (3 yr, 65 °C)": "$\\eta_{sun}$ = 0,90, $\\eta_{ecl}$ = 0,79\n$L_d L_T$ = 0,86 (3 ans, 65 °C)",
    "EOSat-3U: 21.45 W BOL\n→ 0.070 m² at θ = 23°": "EOSat-3U : 21,45 W BOL\n→ 0,070 m² à θ = 23°",
    "Array area A$_{SA}$ (m²)": "Surface A$_{SA}$ (m²)",
    "BOL power → array area (Step 4)": "Puissance BOL → surface du générateur (étape 4)",
    "Sun angle θ = 0°": "Angle solaire θ = 0°",
    "Sun angle θ = 23°": "Angle solaire θ = 23°",
    "Sun angle θ = 45°": "Angle solaire θ = 45°",
    "$\\eta_{cell}$ = 0.295, S = 1361 W/m²\n$f_{pack}$ = 0.85, $f_{cover}$ = 0.97": "$\\eta_{cell}$ = 0,295, S = 1361 W/m²\n$f_{pack}$ = 0,85, $f_{cover}$ = 0,97",
    "Solar-array sizing nomograph\n$A = P_{BOL}\\,/\\,(\\eta_{cell}\\, S \\cos\\theta\\, f_{pack}\\, f_{cover})$":
        "Abaque de dimensionnement du générateur solaire\n$A = P_{BOL}\\,/\\,(\\eta_{cell}\\, S \\cos\\theta\\, f_{pack}\\, f_{cover})$",
},
# ---------------------------------------------------------------- Ch 01
"fig_system_v": {
    "System-V model": "Cycle en V",
    "traceability: each requirement ↔ the activity that verifies it":
        "traçabilité : chaque exigence ↔ l'activité qui la vérifie",
    "Mission needs": "Besoins de la mission",
    "System requirements": "Exigences système",
    "Subsystem specs": "Spéc. sous-systèmes",
    "Component specs": "Spéc. composants",
    "Mission acceptance": "Recette de la mission",
    "System V&V": "V&V système",
    "Subsystem test": "Essais sous-systèmes",
    "Component test": "Essais composants",
    "Implementation": "Réalisation",
    "(build · inspect · unit test)": "(fabrication · inspection · essais)",
    "DECOMPOSITION": "DÉCOMPOSITION",
    "INTEGRATION & VERIFICATION": "INTÉGRATION ET VÉRIFICATION",
    "decompose": "décomposer",
    "integrate": "intégrer",
},
# ---------------------------------------------------------------- Ch 14
"fig_test_flow": {
    "Receive flight hardware": "Réception du matériel de vol",
    "Initial functional test (baseline)": "Essai fonctionnel initial (référence)",
    "Sine vibration, 3 axes": "Vibrations sinusoïdales, 3 axes",
    "Random vibration, 3 axes": "Vibrations aléatoires, 3 axes",
    "Post-vibration functional test": "Essai fonctionnel après vibrations",
    "Anomaly?": "Anomalie ?",
    "Thermal vacuum, 4 cycles\n(functional test at each extreme)": "Vide thermique, 4 cycles\n(essai fonctionnel à chaque extrême)",
    "Post-TVAC functional test": "Essai fonctionnel après TVAC",
    "EMC test (if required)": "Essai CEM (si exigé)",
    "Mass and CG measurement": "Mesure de masse et de CdG",
    "Deployer fit check": "Contrôle d'insertion (déployeur)",
    "Final functional test": "Essai fonctionnel final",
    "Pack and ship to launch site": "Expédition au site de lancement",
    "no": "non",
    "Investigate and\nresolve": "Analyser et\nrésoudre",
    "yes": "oui",
    "re-test": "nouvel essai",
    "Vibration levels": "Niveaux de vibrations",
    "Qualification: MPE + 3 dB, 2 min per axis\nAcceptance: MPE, 1 min per axis\nProto-flight: MPE + 3 dB, 1 min per axis":
        "Qualification : MPE + 3 dB, 2 min par axe\nRecette : MPE, 1 min par axe\nProtovol : MPE + 3 dB, 1 min par axe",
    "Thermal-vacuum levels": "Niveaux de vide thermique",
    "Qualification: predicted ± 15 °C, 8 cycles\nAcceptance: predicted ± 10 °C, 4 cycles\n"
    "Proto-flight: predicted ± 10 °C, 4 cycles\nVacuum < 10⁻⁵ mbar;\n≥ 1 h dwell at each extreme":
        "Qualification : prévision ± 15 °C, 8 cycles\nRecette : prévision ± 10 °C, 4 cycles\n"
        "Protovol : prévision ± 10 °C, 4 cycles\nVide < 10⁻⁵ mbar ;\npalier ≥ 1 h à chaque extrême",
    "Environmental test": "Essai d'environnement",
    "Functional test": "Essai fonctionnel",
    "Measurement / inspection": "Mesure / inspection",
    "MPE = maximum predicted\nenvironment": "MPE = environnement\nmaximal prévu",
},
# ---------------------------------------------------------------- Ch 09
"fig_thermal_balance": {
    "typical electronics\noperating band (−40 … +60 °C)": "plage typique de\nl'électronique (−40 … +60 °C)",
    "White paint (AZ-93)\nα/ε = 0.16": "Peinture blanche (AZ-93)\nα/ε = 0,16",
    "Anodised Al\nα/ε = 0.50": "Al anodisé\nα/ε = 0,50",
    "Black paint (Z306)\nα/ε = 1.05": "Peinture noire (Z306)\nα/ε = 1,05",
    "Alodine on Al\nα/ε = 2.64": "Al alodiné\nα/ε = 2,64",
    "Polished Al\nα/ε = 3.00": "Al poli\nα/ε = 3,00",
    "Gold tape (Kapton + VDA)\nα/ε = 5.87": "Ruban doré (Kapton + VDA)\nα/ε = 5,87",
    "α / ε  (solar absorptance / IR emittance)": "α / ε  (absorptivité solaire / émissivité IR)",
    "Equilibrium temperature (°C)": "Température d'équilibre (°C)",
    "Radiative equilibrium of a flat plate,\nLEO orbit-average":
        "Équilibre radiatif d'une plaque plane,\nmoyenne sur une orbite LEO",
    "Sun + Earth IR (LEO orbit-average)": "Soleil + IR terrestre (moyenne orbitale)",
    "Eclipse only (no Sun): -59 °C": "Éclipse seule (sans Soleil) : −59 °C",
},
"fig_thermal_schematic": {
    "deep space  T ≈ 2.7 K (sink)": "espace profond  T ≈ 2,7 K (puits)",
    "Earth — albedo $\\alpha_E$ ≈ 0.30, IR $q_{IR}$ ≈ 240 W/m²": "Terre — albédo $\\alpha_E$ ≈ 0,30, IR $q_{IR}$ ≈ 240 W/m²",
    "Sun\n$S$ = 1361 W/m²": "Soleil\n$S$ = 1361 W/m²",
    "$Q_{int}$\nelectronics\ndissipation": "$Q_{int}$\ndissipation\nélectronique",
    "zenith face (radiator)": "face zénith (radiateur)",
    "nadir face": "face nadir",
    "Sun-facing\nside, $\\alpha_s$": "face au\nSoleil, $\\alpha_s$",
    "coatings:\n$\\alpha_s/\\varepsilon$": "revêtements :\n$\\alpha_s/\\varepsilon$",
    "direct solar\n$\\alpha_s A_{sun} S$": "solaire direct\n$\\alpha_s A_{sun} S$",
    "albedo\n$\\alpha_s A_{alb} F_{alb}\\, \\alpha_E S$": "albédo\n$\\alpha_s A_{alb} F_{alb}\\, \\alpha_E S$",
    "Earth IR\n$\\varepsilon A_{IR} F_{IR}\\, q_{IR}$": "IR terrestre\n$\\varepsilon A_{IR} F_{IR}\\, q_{IR}$",
    "radiated to space\n$Q_{out} = \\varepsilon \\sigma A_{rad} T^4$": "rayonné vers l'espace\n$Q_{out} = \\varepsilon \\sigma A_{rad} T^4$",
    "Hot case": "Cas chaud",
    "$S$ = 1408 W/m² (perihelion)\nall units on: max $Q_{int}$\nworst Sun angle: max $A_{sun}$\n"
    "EOL coatings: $\\alpha_s$ increased\nalbedo 0.35":
        "$S$ = 1408 W/m² (périhélie)\ntout en marche : $Q_{int}$ max.\npire angle solaire : $A_{sun}$ max.\n"
        "revêtements EOL : $\\alpha_s$ accru\nalbédo 0,35",
    "Cold case": "Cas froid",
    "eclipse: no solar, no albedo\nsafe mode: min $Q_{int}$\nBOL coatings: $\\alpha_s$ lowest\n"
    "Earth IR 200 W/m²\nfull deep-space view":
        "éclipse : ni Soleil ni albédo\nmode survie : $Q_{int}$ min.\nrevêtements BOL : $\\alpha_s$ minimal\n"
        "IR terrestre 200 W/m²\nvue dégagée sur l'espace",
    "steady state: $Q_{in} = Q_{out}$\n$T = [(Q_{abs} + Q_{int})/(\\varepsilon\\sigma A_{rad})]^{1/4}$":
        "régime permanent : $Q_{in} = Q_{out}$\n$T = [(Q_{abs} + Q_{int})/(\\varepsilon\\sigma A_{rad})]^{1/4}$",
},
# ---------------------------------------------------------------- Ch 07
"fig_tid_altitude": {
    "Orbit altitude (km)": "Altitude de l'orbite (km)",
    "Total ionising dose (krad(Si) / year)": "Dose ionisante totale (krad(Si) / an)",
    "Published annual dose in LEO\nby orbit, shielding and model":
        "Dose annuelle publiée en LEO\nselon l'orbite, le blindage et le modèle",
    "same orbit:\n1 mm → 5 mm Al\ncuts dose ≈ 16×":
        "même orbite :\n1 mm → 5 mm Al\ndivise la dose par ≈ 16",
    "500 km × 51°": "500 km × 51°",
    "500 km × 89°": "500 km × 89°",
    "550 km × 6°": "550 km × 6°",
    "800 km × 98°": "800 km × 98°",
    "800 km SSO": "800 km, héliosynchrone",
    "1 mm Al": "1 mm Al",
    "2.5 mm Al": "2,5 mm Al",
    "5 mm Al": "5 mm Al",
    "AP-8/AE-8 (SPENVIS)": "AP-8/AE-8 (SPENVIS)",
    "AP9/AE9, 95 % (IRENE)": "AP9/AE9, 95 % (IRENE)",
},
# ---------------------------------------------------------------- Ch 13
"fig_trl": {
    "Technology readiness level (TRL) ladder": "Échelle des niveaux de maturité technologique (TRL)",
    "Basic principles observed": "Principes de base observés",
    "Technology concept formulated": "Concept technologique formulé",
    "Analytical / experimental proof\nof concept": "Preuve de concept\nanalytique/expérimentale",
    "Component validation in laboratory": "Composant validé en laboratoire",
    "Component validation in\nrelevant environment": "Composant validé en\nenvironnement représentatif",
    "System/subsystem demo in\nrelevant environment": "Démo système/sous-système\nen environnement représentatif",
    "System prototype demo in space": "Prototype du système démontré\ndans l'espace",
    "System qualified through test and demo": "Système qualifié par essais\net démonstration",
    "Flight-proven in successful mission": "Éprouvé en vol lors d'une\nmission réussie",
    "Research and internal\nR&D — not selectable\nfor flight": "Recherche et R&D\ninterne — non\nsélectionnable en vol",
    "Ground evidence;\nCubeSat buses usually\nbuy COTS at TRL ≥ 6": "Preuves au sol ;\nCOTS acheté en\ngénéral à TRL ≥ 6",
    "First in-orbit demo —\nthe costliest gap\n(6 → 7)": "Première démo en\norbite — l'écart le\nplus coûteux (6 → 7)",
    "Operational missions —\nflight heritage\ndrives selection": "En exploitation :\nl'héritage en vol\nguide le choix",
},
# ---------------------------------------------------------------- Ch 12
"fig_tsiolkovsky": {
    "CubeSat deorbit / station-keeping (~100 m/s)": "désorbitation / maintien à poste (~100 m/s)",
    "constellation phasing (~300 m/s)": "phasage de constellation (~300 m/s)",
    "GTO → GEO circularisation (~1.5 km/s)": "circularisation GTO → GEO (~1,5 km/s)",
    "LEO → GEO Hohmann (~3.9 km/s)": "Hohmann LEO → GEO (~3,9 km/s)",
    "Mass ratio $m_0/m_f$": "Rapport de masse $m_0/m_f$",
    "Tsiolkovsky: Δv versus mass ratio": "Tsiolkovski : Δv selon le rapport de masse",
    "Isp = 70 s (cold gas)": "Isp = 70 s (gaz froid)",
    "Isp = 220 s (monopropellant)": "Isp = 220 s (monergol)",
    "Isp = 320 s (bipropellant)": "Isp = 320 s (biergol)",
    "Isp = 1500 s (Hall thruster)": "Isp = 1500 s (effet Hall)",
    "Isp = 2200 s (ion thruster)": "Isp = 2200 s (propulseur ionique)",
},
# ---------------------------------------------------------------- Ch 16
"fig_wbs_tree": {
    # WBS element numbers are identifiers: keep the point
    "1.0": "1.0",
    "2.0": "2.0",
    "3.0": "3.0",
    "4.0": "4.0",
    "5.0": "5.0",
    "6.0": "6.0",
    "7.0": "7.0",
    "8.0": "8.0",
    "9.0": "9.0",
    "10.0": "10.0",
    "5.1": "5.1",
    "5.2": "5.2",
    "5.3": "5.3",
    "5.4": "5.4",
    "5.5": "5.5",
    "5.6": "5.6",
    "5.7": "5.7",
    "5.8": "5.8",
    "Mission Total": "Total mission",
    "Programme Management": "Gestion de programme",
    "Systems Engineering": "Ingénierie système",
    "Mission Assurance": "Assurance mission",
    "Spacecraft Bus Hardware": "Matériel de la plateforme",
    "Integration and Test": "Intégration et essais",
    "Software (flight + ground)": "Logiciel (vol + sol)",
    "Launch Services": "Services de lancement",
    "Ground Segment": "Segment sol",
    "share of total cost": "part du coût total",
    "5.1   Structure and mechanisms": "5.1   Structure et mécanismes",
    "5.2   EPS (array, battery, board)": "5.2   EPS (générateur, batterie, carte)",
    "5.3   AOCS (sensors + actuators)": "5.3   SCAO (capteurs + actionneurs)",
    "5.4   TT&C (radio + antenna)": "5.4   TT&C (radio + antenne)",
    "5.5   OBC and data handling": "5.5   OBC et gestion des données",
    "5.6   Thermal control": "5.6   Contrôle thermique",
    "5.7   Propulsion (if applicable)": "5.7   Propulsion (le cas échéant)",
    "5.8   Harness and cabling": "5.8   Harnais et câblage",
    "5.0 Spacecraft Bus Hardware — Level-2 elements": "5.0 Matériel de la plateforme — éléments de niveau 2",
    "Level 2 of 5.0": "Niveau 2 de 5.0",
    "Management (1–3)": "Management (1–3)",
    "Space segment (4–6)": "Segment spatial (4–6)",
    "Software (7)": "Logiciel (7)",
    "Launch (8)": "Lancement (8)",
    "Ground and operations (9–10)": "Sol et opérations (9–10)",
    "Percentages are a typical starting allocation for a university or\n"
    "small-company CubeSat; 4.0, 6.0 and 7.0 also have Level-2 elements (not shown).":
        "Pourcentages : allocation de départ typique pour un CubeSat universitaire\n"
        "ou de petite entreprise ; 4.0, 6.0 et 7.0 ont aussi un niveau 2 (non représenté).",
},
})

# ---------------------------------------------------------------- Ch 18 (agent O)
PER_FIGURE["fig_fdir_flow"] = {
    "NOMINAL OPERATIONS": "OPÉRATIONS NOMINALES",
    "fault\nisolated?": "panne\nisolée ?",
    "fault detected by on-board\nmonitoring (Levels 2–3)": "panne détectée par la\nsurveillance de bord (niveaux 2–3)",
    "ISOLATE AND RECONFIGURE": "ISOLER ET RECONFIGURER",
    "faulty unit off, backup unit\nor fallback mode (Levels 1–2)": "équipement fautif coupé,\nsecours ou mode dégradé (niv. 1–2)",
    "SAFE MODE (LEVEL 3)": "MODE SURVIE (NIVEAU 3)",
    "loads shed, Sun-pointing,\nbeacon, fault logged": "délestage, pointage Soleil,\nbalise, panne journalisée",
    "yes": "oui",
    "no:\ncannot isolate": "non :\nisolation impossible",
    "recovered?": "rétabli ?",
    "no": "non",
    "GROUND (LEVEL 4)": "SOL (NIVEAU 4)",
    "read the FDIR log, diagnose,\nclear or inhibit the cause": "lire le journal FDIR, diagnostic,\néliminer ou inhiber la cause",
    "wait for the\nnext pass": "attente du\npassage suivant",
    "RETURN TO NOMINAL": "RETOUR AU MODE NOMINAL",
    "ground command\nonly (card CTG-12)": "télécommande sol\nseule (fiche CTG-12)",
}

PER_FIGURE.update({
# ---------------------------------------------------------------- Ch 6 (M1, ruling 24)
"fig_ftree_eo": {
    "Acquire imagery of target area": "Acquérir des images de la zone cible",
    "Point instrument at target": "Pointer l'instrument vers la cible",
    "Capture image data (expose detector / SAR pulse)":
        "Acquérir les données image\n(exposer le détecteur / impulsion SAR)",
    "Store acquired data onboard": "Stocker à bord les données acquises",
    "Downlink data to ground station": "Transmettre les données à la station sol",
},
"fig_ftree_relay": {
    "Relay communications between users": "Relayer les communications entre utilisateurs",
    "Receive uplink signal from user terminal": "Recevoir le signal montant du terminal utilisateur",
    "Process and route data (store-and-forward or bent-pipe)":
        "Traiter et acheminer les données\n(stockage et retransmission ou transparent)",
    "Transmit downlink signal to destination terminal or gateway":
        "Émettre le signal descendant vers le terminal\ndestinataire ou la passerelle",
},
"fig_ftree_ais": {
    "Receive and process signals of interest": "Recevoir et traiter les signaux d'intérêt",
    "Receive AIS/IoT signals (passive — no uplink transmission)":
        "Recevoir les signaux AIS/IoT\n(passif — aucune émission montante)",
    "Decode and validate messages": "Décoder et valider les messages",
    "Store processed data onboard": "Stocker à bord les données traitées",
    "Downlink to ground for distribution": "Transmettre au sol pour diffusion",
},
"fig_ftree_eosat": {
    "Acquire multispectral imagery": "Acquérir des images multispectrales",
    "Point telescope at target area": "Pointer le télescope vers la zone cible",
    "AOCS": "SCAO",
    "Expose detector and capture image frames": "Exposer le détecteur et acquérir\nles trames d'image",
    "Payload": "Charge utile",
    "Compress and store image data": "Compresser et stocker les données image",
    "Downlink stored data to ground station": "Transmettre les données stockées\nà la station sol",
    "Comms + AOCS": "Télécom + SCAO",
    "Generate electrical power": "Produire l'énergie électrique",
    "Convert solar energy to electrical": "Convertir l'énergie solaire\nen énergie électrique",
    "SA": "Générateur solaire",
    "Store energy for eclipse": "Stocker l'énergie pour l'éclipse",
    "Battery": "Batterie",
    "Regulate and distribute power": "Réguler et distribuer la puissance",
    "EPS board": "Carte EPS",
    "Maintain thermal environment": "Maintenir l'environnement thermique",
    "Thermal": "Thermique",
    "Reject waste heat from electronics": "Évacuer la chaleur dissipée par l'électronique",
    "Radiator": "Radiateur",
    "Maintain battery temperature during eclipse": "Maintenir la température de la batterie\npendant l'éclipse",
    "Heater": "Réchauffeur",
    "Survive launch environment": "Résister à l'environnement de lancement",
    "Structure": "Structure",
    "Communicate with ground for TTC": "Communiquer avec le sol pour la TT&C",
    "Comms": "Télécom",
    "Dispose at end of life": "Retirer le satellite du service en fin de vie",
    "Propulsion/Ops": "Propulsion/opérations",
},
# ---------------------------------------------------------------- Ch 13 (M1, ruling 24)
"fig_make_buy_flow": {
    "For each subsystem or component": "Pour chaque sous-système\nou composant",
    "1. Does a COTS product exist\nthat meets the requirements?":
        "1. Existe-t-il un produit COTS\nconforme aux exigences ?",
    "BUY": "BUY (acheter)",
    "lowest risk,\nfastest schedule": "risque le plus faible,\ndélai le plus court",
    "2. Does flight-proven hardware\nfrom a previous mission exist?":
        "2. Existe-t-il un matériel éprouvé\nen vol sur une mission antérieure ?",
    "REUSE": "REUSE (réutiliser)",
    "low risk; may need\ndelta-qualification": "risque faible ;\ndelta-qualification\nparfois nécessaire",
    "3. Can the requirement be met by\nmodifying existing hardware?":
        "3. L'exigence peut-elle être\nsatisfaite en modifiant un\nmatériel existant ?",
    "MODIFY": "MODIFY (modifier)",
    "moderate risk,\nmoderate schedule": "risque modéré,\ndélai modéré",
    "MAKE": "MAKE (développer)",
    "highest risk, longest schedule,\nmost expensive": "risque le plus élevé,\ndélai le plus long,\ncoût le plus élevé",
    "Yes": "Oui",
    "No": "Non",
},
"fig_export_classification": {
    "Component to classify": "Composant à classer",
    "Is the component on the\nUS Munitions List (USML)?": "Le composant figure-t-il sur la\nUS Munitions List (USML) ?",
    "ITAR-controlled": "Soumis à l'ITAR",
    "a DSP-5 licence is needed\nfor export; USML categories:\nIV launch vehicles,\nXI military electronics,\nXV spacecraft systems":
        "licence DSP-5 nécessaire pour\nl'exportation ; catégories USML :\nIV lanceurs,\nXI électronique militaire,\nXV systèmes spatiaux",
    "Check the Commerce Control List\n(CCL): is it classified under an\nECCN, e.g. 9A515 (spacecraft)\nor 5A002 (encryption)?":
        "Consulter la Commerce Control List\n(CCL) : est-il classé sous un ECCN,\npar ex. 9A515 (engins spatiaux)\nou 5A002 (chiffrement) ?",
    "EAR-controlled": "Soumis aux EAR",
    "may need a BIS licence": "une licence du BIS peut\nêtre nécessaire",
    "EAR99 (likely)": "EAR99 (probablement)",
    "no licence required for\nmost destinations": "aucune licence pour la plupart\ndes destinations",
    "Yes": "Oui",
    "No": "Non",
},
})
