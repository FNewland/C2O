"""Approval records of the EOSAT-1 thread (WORKFLOW 3.3, 3.4), by seat, with the open findings kept.

Each entry: decision, the seats that decide, the configuration item and baseline, the rationale and the
actions. Rules applied here (worked example v3, after the independent check):

* An item entering a baseline is signed by its owning seat and by the Team lead or the Systems engineer
  (WORKFLOW 3.3); ``apply`` refuses a table entry that breaks the rule.
* Each action has an owner, a due review gate and a text in English and French. An owner who did not sign
  is marked ``assigned`` (the deciding seats assigned it). Merged actions keep the lowest id and list the
  others in ``merges``; ids are never reused.
* Observations about the tool chain that a student seat cannot close are platform notes (``P-nn``), kept in
  the step's notes, not actions.
* ``apply`` adds to every rationale the checks of the step's runs that did not pass, read from the runs
  themselves, so an approval can never read cleaner than its results. Rationale numbers that a run gives
  are read from the run (``{name}`` fields filled by :func:`_values`).
"""
from __future__ import annotations

import math

from thread import approval

S, INSTRUCTOR = "student", "instructor"
BASELINE_SIGNERS = {"Team lead", "Systems engineer"}


def act(aid, owner, due, en, fr, merges=None):
    a = {"id": aid, "owner": owner, "due": due, "text": {"en": en, "fr": fr}}
    if merges:
        a["merges"] = merges
    return a


# step id: (decision, [seats], ci, baseline, element, rationale, [actions], change)
A = {
    "spacecdf-study": ("approved", ["Systems engineer", "Team lead"], "0000-MISSION-STUDY", "MB-1", "0000",
        "Mission need, four objectives, 11 requirements and the product tree are accepted as the Phase A starting "
        "point. The roll-up does not reproduce the EOSAT-1 baseline and the differences are kept as actions; the "
        "detailed-design tools therefore read sim/configs/eosat1 (the approved configuration) by reference, and this "
        "study supplies the requirements and the Phase A mass budget.",
        [act("A-01", "Systems engineer", "SRR",
             "SpaceCDF dry mass {scdf_cbe:.2f} kg (best estimate from knowledge-base parts) against the 12.0 kg dry "
             "allocation of the configuration: the product tree lacks the imager structure, panels, wings and "
             "secondary structure. Complete the tree and reconcile the two budgets (7.35 kg apart) before SRR; until "
             "then the SpaceCDF export cannot replace the configuration.",
             "Masse sèche SpaceCDF de {scdf_cbe:.2f} kg (meilleure estimation à partir des pièces de la base de "
             "connaissances) face à l'allocation sèche de 12,0 kg de la configuration : l'arborescence produit ne "
             "contient ni la structure de l'imageur, ni les panneaux, ni les ailes, ni la structure secondaire. "
             "Compléter l'arborescence et réconcilier les deux bilans (7,35 kg d'écart) avant la SRR ; d'ici là, "
             "l'export SpaceCDF ne peut pas remplacer la configuration.", merges=["A-08", "A-44"]),
         act("A-02", "Propulsion seat", "SRR",
             "The study's propulsion entry exports 0.1 kg of propellant and the retired keys thrust_bol_n and "
             "isp_bol_s, so the exported prop.yaml fails the simulator loader. Enter the iodine unit (0.378 kg, "
             "1165 s) in the study and keep the configuration's prop.yaml until the export loads.",
             "L'entrée de propulsion de l'étude exporte 0,1 kg d'ergol et les clés retirées thrust_bol_n et "
             "isp_bol_s, de sorte que le prop.yaml exporté échoue au chargeur du simulateur. Saisir l'unité à iode "
             "(0,378 kg, 1165 s) dans l'étude et garder le prop.yaml de la configuration jusqu'à ce que l'export se "
             "charge."),
         act("A-03", "Systems engineer", "SRR",
             "REQ-STD-011 (disposal within 25 years) contradicts REQ-MIS-004 (5 years); keep 5 years.",
             "REQ-STD-011 (retrait en 25 ans) contredit REQ-MIS-004 (5 ans) ; garder 5 ans.")], None),
    "se-requirements": ("approved", ["Systems engineer", "Team lead"], "0000-REQ-SET", "FB-1", "0000",
        "The 11 requirements imported from the SpaceCDF RTM and the {n_req}-requirement system set pass the structure "
        "check: unique identifiers, parents present, no cycles. The system set is D2's X-04 seed set as revised for "
        "iodine, with SSR-PROP-001/002 stated for the iodine unit and nine requirements added behind lines of the D2 "
        "VCD sample. It keeps D2's deliberate defects (one orphan, one requirement without a method) for the review "
        "exercise.",
        [act("A-06", "Systems engineer", "SRR",
             "REQ-MIS-002 asks for 2 GB per day (the SpaceCDF template figure). The routine plan stores about "
             "{gen_mb:.0f} MB per day and the five-station network carries 240 MB per day (the best single station, "
             "Svalbard, 69 MB). Restate the requirement from the mission need before SRR.",
             "REQ-MIS-002 demande 2 Go par jour (valeur du gabarit SpaceCDF). Le plan de routine stocke environ "
             "{gen_mb:.0f} Mo par jour et le réseau de cinq stations écoule 240 Mo par jour (la meilleure station "
             "seule, Svalbard, 69 Mo). Reformuler l'exigence à partir du besoin de mission avant la SRR.",
             merges=["A-25"]),
         act("A-56", "Systems engineer", "SRR",
             "REQ-SYS-006 (SpaceCDF template) allows a 16.0 kg launch mass, while SR-MASS-001 and every mass check "
             "of the thread use 12.00 kg. Align REQ-SYS-006 with the CDS 6U figure or with the mission-specific "
             "allocation of action A-07.",
             "REQ-SYS-006 (gabarit SpaceCDF) admet une masse au lancement de 16,0 kg, alors que SR-MASS-001 et "
             "toutes les vérifications de masse du fil utilisent 12,00 kg. Aligner REQ-SYS-006 sur la valeur du CDS "
             "6U ou sur l'allocation propre à la mission de l'action A-07.")], None),
    "se-mass-budget": ("approved", ["Systems engineer", "Structures seat"], "1000-MASS-BUDGET", "AB-1", "1000",
        "Two budgets are kept side by side. The SpaceCDF roll-up (4.65 kg best estimate, 12 units and harness) "
        "shows +5.34 kg (+44.5 %) against 12.00 kg. The configured spacecraft (thermal-network node masses, 0.82 kg "
        "iodine unit, 1.10 kg unallocated, 0.378 kg iodine) shows a negative margin at every review under the D1 "
        "Table 8.4 policy, -0.39 kg (-3.2 %) at the acceptance review with measured masses.",
        [act("A-07", "Systems engineer", "AR",
             "Launch mass 12.38 kg configured, 12.41 kg with the weighed dry mass, against the CDS 6U 12.00 kg "
             "figure. Obtain the mission-specific allocation of the 6UXL slot (series baseline, mass status); "
             "deviation RFD-001 stays open until it is granted.",
             "Masse au lancement de 12,38 kg configurée, 12,41 kg avec la masse sèche pesée, face aux 12,00 kg du "
             "CDS 6U. Obtenir l'allocation propre à la mission pour l'emplacement 6UXL (référence de la collection, "
             "état de masse) ; la dérogation RFD-001 reste ouverte jusqu'à son octroi.", merges=["A-39"])], None),
    "orbenv-environment": ("approved", ["Mission analysis seat", "Systems engineer"], "0000-ENV-ORBIT", "FB-1", "0000",
        "Density at 513 km is 5.54e-13 kg/m3 for F10.7 = 140 (9.9e-14 and 1.53e-12 for 70 and 200 at 505.8 km). "
        "Natural decay from 513 km takes 9.8 to 11.2 years on the three forecast cycles and 27.8 years at a "
        "sustained F10.7 = 70; constant high activity gives 2.4 to 5.3 years. The 5-year objective is not met on the "
        "forecast, so the disposal manoeuvre is required (sized in the dvbud step). The lifetime case's 25-year line "
        "is the ISO 24113 rule; the thread's requirement is 5 years (A-03). Atomic oxygen over the 3-year design "
        "life erodes {ao_um:.1f} um of Kapton on the ram face, more than the 25 um layer.",
        [act("A-10", "Thermal seat", "CDR",
             "Kapton on the ram face erodes by {ao_um:.1f} um over the 3-year design life at F10.7 = 140, more than "
             "the 25 um layer: choose a thicker or coated outer layer.",
             "Le Kapton de la face au vent s'érode de {ao_um:.1f} µm sur les 3 ans de durée de vie de conception à "
             "F10.7 = 140, plus que la couche de 25 µm : choisir une couche externe plus épaisse ou revêtue.")], None),
    "radenv-environment": ("approved", ["Mission analysis seat", "OBDH seat", "Systems engineer"], "0000-ENV-RAD", "FB-1",
        "0000",
        "Total dose behind 2.5 mm of aluminium over 3 years at 95 % confidence is 6.8 krad, so parts need 13.6 krad "
        "with the design margin of 2. The solar-cell remaining factor from displacement damage is 0.996 after "
        "3 years. The SDRAM upset rate is 10.7 per day with the upper-bound GCR spectrum and 3.7 per day from "
        "trapped protons.",
        [act("A-11", "Power seat", "PDR",
             "eps.yaml carries 2.75 % per year of array degradation (0.9175 after 3 years); the displacement-damage "
             "result is 0.996. Keep the configured value as the sizing case and record what else it covers (UV, "
             "contamination, thermal cycling).",
             "eps.yaml retient une dégradation des panneaux de 2,75 % par an (0,9175 après 3 ans) ; le résultat des "
             "dommages de déplacement est 0,996. Garder la valeur configurée comme cas de dimensionnement et noter "
             "ce qu'elle couvre d'autre (UV, contamination, cyclage thermique).")], None),
    "mmod-environment": ("approved", ["Mission analysis seat", "Structures seat", "Systems engineer"], "0000-ENV-MMOD",
        "FB-1", "0000",
        "Over the 3-year design life the probability of no penetration is {pnp_1mm:.3f} for the 1.0 mm aluminium box "
        "wall of the struct model, below the 0.90 target; a 1.5 mm wall gives {pnp_15mm:.3f}. The particle-in-a-box "
        "check agrees with the debris model within a factor of 1.74.",
        [act("A-54", "Structures seat", "CDR",
             "Probability of no penetration {pnp_1mm:.3f} over 3 years for the 1.0 mm wall against the 0.90 target. "
             "Choose a 1.5 mm wall or local shielding of the critical units, or justify a lower target, and keep the "
             "struct and mmod wall thicknesses equal.",
             "Probabilité de non-perforation de {pnp_1mm:.3f} sur 3 ans pour la paroi de 1,0 mm face à l'objectif de "
             "0,90. Choisir une paroi de 1,5 mm ou un blindage local des équipements critiques, ou justifier un "
             "objectif plus bas, et garder les mêmes épaisseurs de paroi dans struct et mmod.")], None),
    "struct-loads": ("approved", ["Structures seat", "Systems engineer"], "1100-STR-LOADS", "AB-1", "1100",
        "Rail-end margins of safety are positive under the five factor sets at the 12.378 kg wet mass. The first "
        "stowed mode in X is 122.5 Hz, above the 100 Hz goal (case check first_mode_min, S1 E-07). That mode is the "
        "wings' local frequency, entered as 127.97 Hz from S1 and pulled down 4 % by coupling, so the result rests on "
        "that input.",
        [act("A-12", "Structures seat", "CDR",
             "The thruster unit's local frequency (462.5 Hz) and its position are the former module's values (S1 "
             "extension E-10); recompute them for the 1.2 kg iodine unit.",
             "La fréquence locale de l'unité de propulsion (462,5 Hz) et sa position sont celles de l'ancien module "
             "(extension S1 E-10) ; les recalculer pour l'unité à iode de 1,2 kg."),
         act("A-13", "Structures seat", "CDR",
             "The unit is 113 mm long on its thrust axis in a bus 100 mm deep in X, and the CDS fit fails on that "
             "axis: place the thruster in the dispenser's extra volume or request an envelope waiver (iodine note "
             "11.3 item 3).",
             "L'unité mesure 113 mm selon son axe de poussée dans une plate-forme de 100 mm en X, et la vérification "
             "CDS échoue sur cet axe : loger le propulseur dans le volume supplémentaire du distributeur ou demander "
             "une dérogation d'enveloppe (note iode 11.3, point 3).", merges=["A-42"])], None),
    "fe-bridge-frame": ("approved", ["Structures seat", "Systems engineer"], "1100-STR-FE", "AB-1", "1100",
        "The shell model of the stowed frame, with the iodine unit and the 1.10 kg unallocated mass (model mass "
        "{fe_mass:.3f} kg), agrees with the stick model of the struct step within the 3 % tolerance of the "
        "comparison. The case ran outside the tools-host sandbox because it starts Gmsh and CalculiX.", [], None),
    "thermnet-cases": ("approved", ["Thermal seat", "Systems engineer"], "1600-TH-CASES", "AB-1", "1600",
        "Three cases on the live 16-node network with 10 K of uncertainty (uncorrelated model). Hot imaging: battery "
        "17.6 to 23.0 degC, imager 38.9 degC against 40 degC. Cold load shed: battery 5.0 degC on its heater, imager "
        "-28.1 degC against -20 degC. Arc campaign (orbit-average loads): thruster module 47.1 degC against 50 degC.",
        [act("A-15", "Thermal seat", "CDR",
             "Thruster module: the orbit-mean cycle peaks at 47.1 degC and the simulator measures 50.6 degC at the end "
             "of a 20 min arc against the 50 degC limit. Fly 18 min arcs in the hot season or add a second conductive "
             "path (iodine note 11.3 item 2).",
             "Module du propulseur : le cycle moyen sur l'orbite culmine à 47,1 °C et le simulateur mesure 50,6 °C à "
             "la fin d'un arc de 20 min face à la limite de 50 °C. Voler des arcs de 18 min en saison chaude ou "
             "ajouter un second chemin conductif (note iode 11.3, point 2)."),
         act("A-16", "Payload seat", "CDR",
             "Imager at -28.1 degC in the cold load-shed case, below its -20 degC limit (S2 finding): decide on a "
             "survival heater or a wider non-operating limit.",
             "Imageur à -28,1 °C dans le cas froid avec délestage, sous sa limite de -20 °C (constat S2) : décider "
             "d'un réchauffeur de survie ou d'une limite hors fonctionnement plus large."),
         act("A-17", "Thermal seat", "CDR",
             "Imager hot margin is +1.1 K before uncertainty; with 10 K it is -8.9 K. Reduce the uncertainty by "
             "correlation or lower the cooler rejection into the structure.",
             "La marge chaude de l'imageur est de +1,1 K avant incertitude ; avec 10 K elle est de -8,9 K. Réduire "
             "l'incertitude par corrélation ou abaisser le rejet du refroidisseur dans la structure."),
         act("A-55", "Thermal seat", "CDR",
             "Battery cold margin is -5.0 K with the 10 K uncertainty in the cold load-shed case (5.0 degC on its "
             "heater against the 0 degC charge limit): raise the heater set point or power, or reduce the "
             "uncertainty by correlation.",
             "La marge froide de la batterie est de -5,0 K avec l'incertitude de 10 K dans le cas froid avec "
             "délestage (5,0 °C sur son réchauffeur face à la limite de charge de 0 °C) : relever la consigne ou la "
             "puissance du réchauffeur, ou réduire l'incertitude par corrélation.")], None),
    "powerbal-cases": ("approved", ["Power seat", "Propulsion seat", "Systems engineer"], "1300-EPS-BALANCE", "AB-1",
        "1300",
        "Configured wing area is 1.19 times the required area with the arc-campaign load of 39.2 W. Nominal "
        "operations: generation over load at least 1.99, depth of discharge 13.3 %. Arc campaign: ratio 1.165 against "
        "1.10, depth of discharge 22.8 %, minimum bus voltage 31.2 V.",
        [act("A-19", "Power seat", "PDR",
             "The cycle-life check gives 0.59 because the tool applies the campaign depth of discharge to all 3 years. "
             "The campaign lasts about 30 days (460 orbits of about 16 700): redo the count weighted by phase (about "
             "0.70 of life used).",
             "La vérification de durée de vie en cycles donne 0,59 parce que l'outil applique la profondeur de "
             "décharge de la campagne aux 3 années. La campagne dure environ 30 jours (460 orbites sur environ "
             "16 700) : refaire le décompte pondéré par phase (environ 0,70 de la durée de vie consommée).")], None),
    "adcsbud-budgets": ("approved", ["AOCS seat", "Systems engineer"], "1400-AOCS-BUDGETS", "AB-1", "1400",
        "Worst-case disturbance torque is 6.48e-7 N m (RSS) with the configured bounding density 2.0e-12 kg/m3 "
        "(aocs.yaml); with the orbenv track-mean density at F10.7 = 200 it is 6.2e-7 N m, and the orbenv densities "
        "fill the side table only. Wheels need unloading every 5.1 orbits on the RSS bound; a 20 min arc stores "
        "4.8 mN m s of 51.4 mN m s. Fine pointing: APE 122 arcsec against 360 arcsec, AKE 96 arcsec against "
        "180 arcsec.", [], None),
    "gnc-lab-control": ("approved", ["AOCS seat", "OBDH seat", "Systems engineer"], "1400-AOCS-CONTROL", "AB-1", "1400",
        "The controller design passes its 14 checks with the adcsbud disturbance torque, and the exported overlay "
        "equals the values of aocs.yaml for NOMINAL and FINE_POINT (it reads them from aocs.yaml).",
        [act("A-21", "AOCS seat", "CDR",
             "The attitude simulations do not hold the yaw-flipped firing attitude for a 20 min arc with the "
             "4.0 uN m offset torque (iodine note 11.4): add that case before CDR.",
             "Les simulations d'attitude ne tiennent pas l'attitude de poussée retournée en lacet pendant un arc de "
             "20 min avec le couple de décalage de 4,0 µN m (note iode 11.4) : ajouter ce cas avant la CDR.")], None),
    "dvbud-budget": ("approved_with_changes", ["Propulsion seat", "Mission analysis seat", "Systems engineer"],
        "1700-PROP-DV", "AB-1", "1700",
        "Required delta-v with margins is 64.3 m/s in dvbud, which applies the arc losses in its propellant check; "
        "the baseline budget with the arc losses in the lines is 65.76 m/s (iodine note 4, S5, D2). Capability is "
        "354 m/s on the full load. The rocket equation alone uses 69.4 g of iodine and leaves 309 g; with 848 "
        "start-up losses of 12 mg and the simulator's 213 mg per arc in total the mission needs about 200 g with the "
        "19 g residual, and about 178 g remain. The drag line uses the design density of prop.yaml in place of the "
        "seeded F10.7 = 140 value, which keeps the 2-year make-up at 15.1 m/s. Disposal to a 390 km perigee: "
        "{disp_weak:.2f} years on the weak cycle-25/26 forecast and {disp_nom:.2f} years on the nominal one (S5-DR-12: "
        "at or over the 5-year limit), {disp_f70:.2f} years at a sustained F10.7 = 70; the configuration's CIRA-72 "
        "x 0.35 case gives {disp_min:.2f} years and is not the worst case.",
        [act("A-23", "Propulsion seat", "CDR",
             "848 firing cycles against 109 in the published ground qualification: put a 1272-cycle life test "
             "(1.5 x 848) in the verification plan and ask the supplier for life data (iodine note 5).",
             "848 cycles d'allumage face aux 109 de la qualification au sol publiée : inscrire un essai de durée de "
             "vie de 1272 cycles (1,5 x 848) au plan de vérification et demander les données de durée de vie au "
             "fournisseur (note iode 5)."),
         act("A-24", "Operations seat", "ORR",
             "A 0.1 m/s avoidance manoeuvre is a 26 min arc: move the commit point one orbit earlier in the "
             "collision-avoidance procedure (iodine note 11.3 item 5).",
             "Une manœuvre d'évitement de 0,1 m/s est un arc de 26 min : avancer le point de décision d'une orbite "
             "dans la procédure d'évitement de collision (note iode 11.3, point 5)."),
         act("A-51", "Mission analysis seat", "CDR",
             "Residual lifetime after disposal is {disp_weak:.2f} years on the weak cycle-25/26 forecast, over the "
             "5-year limit (S5-DR-12; L2-DR-02: p50 4.60, p90 5.41 years). With the Propulsion seat, lower the "
             "disposal perigee to 385 km and raise the disposal reserve, as S5-DR-12 recommends, and report both the "
             "p50 and the p90 lifetime.",
             "La durée de vie résiduelle après retrait est de {disp_weak:.2f} ans avec la prévision faible des "
             "cycles 25/26, au-delà de la limite de 5 ans (S5-DR-12 ; L2-DR-02 : p50 4,60 ans, p90 5,41 ans). Avec "
             "le poste Propulsion, abaisser le périgée de retrait à 385 km et relever la réserve de retrait, comme "
             "le recommande S5-DR-12, et donner la durée de vie au p50 et au p90.")],
        "rho"),
    "sclink-budget": ("approved", ["Communications seat", "Systems engineer"], "1500-TTC-LINK", "AB-1", "1500",
        "Every rung of the S-band ladder closes with at least 3 dB at 5 degrees at the five stations, and the uplink "
        "closes. Over 48 h the five-station network carries 1.92 Gbit per day (240 MB, overlaps removed); the best "
        "single station, Svalbard, carries 69 MB per day. Requirement REQ-MIS-002 (2 GB per day) is not met by the "
        "link; action A-06 restates the requirement.", [], None),
    "optpay-budget": ("approved", ["Payload seat", "AOCS seat", "Systems engineer"], "1800-PL-BUDGET", "AB-1", "1800",
        "Swath, signal-to-noise at typical radiance, MTF along track and the downlink of the daily volume pass. The "
        "ground sample distance at nadir is {gsd:.1f} m against the 10 m of REQ-MIS-001 (the SpaceCDF template "
        "figure); the system set's SR-PL-001 allows 40 m. At the two acquisitions per day of the routine plan the "
        "imager stores about {gen_mb:.0f} MB per day against a 258 MB downlink. One image is 4 MiB (4.19 MB).",
        [act("A-53", "Systems engineer", "SRR",
             "REQ-MIS-001 asks for a 10 m ground sample distance; the configured imager gives {gsd:.1f} m from 513 km "
             "and SR-PL-001 allows 40 m. Restate REQ-MIS-001 from the ocean-colour need, or change the optics.",
             "REQ-MIS-001 demande une distance d'échantillonnage au sol de 10 m ; l'imageur configuré donne "
             "{gsd:.1f} m depuis 513 km et SR-PL-001 admet 40 m. Reformuler REQ-MIS-001 à partir du besoin en "
             "couleur de l'océan, ou modifier l'optique.")], None),
    "dependability-analysis": ("approved", ["Product assurance seat", "Power seat", "Systems engineer"], "0000-PA-DEPEND",
        "AB-1", "0000",
        "The FMECA worksheet is complete with the two propulsion rows for the reservoir, neutralisers and grids. "
        "Mission reliability meets 0.80 at 3 years. Six of seven part-stress checks pass.",
        [act("A-27", "Power seat", "CDR",
             "INA226-Q1 current monitor: applied bus voltage above its derated limit (D4 Chapter 10); choose the "
             "80 V monitor or a divider.",
             "Moniteur de courant INA226-Q1 : tension de bus appliquée au-dessus de sa limite déclassée (D4, "
             "chapitre 10) ; choisir le moniteur 80 V ou un diviseur.")], None),
    "se-margins": ("approved", ["Systems engineer", "Power seat", "Propulsion seat"], "1000-MARGINS", "AB-1", "1000",
        "Delta-v: both policies pass with the dvbud lines. Power on the arc-campaign load: (45.7 - 39.2) / 45.7 = 14 %, "
        "above the GSFC thresholds at CDR and AR, and negative once ESA's 20 % system margin is added to the load "
        "(51.7 W required against 45.7 W). The snapshots follow the step's phase (CDR, and AR for the review pack); at "
        "PDR the same 14 % would miss the GSFC threshold.",
        [act("A-28", "Systems engineer", "PDR",
             "The arc campaign does not meet the margin policies written for the sizing mode. Either treat it as a "
             "manoeuvre mode with its own rule (ratio at least 1.10, as the power tool applies) or shed the payload "
             "standby load during campaigns; record the choice in the margin policy.",
             "La campagne d'arcs ne respecte pas les règles de marge écrites pour le mode de dimensionnement. La "
             "traiter comme un mode de manœuvre avec sa propre règle (rapport d'au moins 1,10, comme l'applique "
             "l'outil de puissance) ou délester la charge utile en veille pendant les campagnes ; consigner le choix "
             "dans la règle de marge.")], None),
    "pcb-pdm": ("approved", ["Power seat", "Product assurance seat", "Systems engineer"], "1300-PDM-BOARD", "PB-1", "1300",
        "With the 82 W thruster line the power tree gives every line a trip at least 25 % above its steady current, "
        "and the part-stress analysis passes. The input connector does not: all lines on draw 5.95 A, 1.19 of the J1 "
        "rating against the 0.75 limit.",
        [act("A-29", "Power seat", "CDR",
             "PDM input connector J1 over its derated current. Close with a flight rule that excludes imaging and the "
             "high-rate transmitter during arcs, or a larger input connector (iodine note 11.3 item 4).",
             "Connecteur d'entrée J1 du PDM au-dessus de son courant déclassé. Fermer par une règle de vol qui exclut "
             "l'imagerie et l'émetteur à haut débit pendant les arcs, ou par un connecteur d'entrée plus gros (note "
             "iode 11.3, point 4).")], None),
    "harness-pfm": ("approved", ["Power seat", "AIT seat", "Systems engineer"], "1900-HARNESS", "PB-1", "1900",
        "The 82 W line runs on three paralleled 24 AWG pairs and passes its drop and derating checks.",
        [act("A-30", "Power seat", "CDR",
             "The payload and OBC trips are not coordinated with their wires (D4-DR-13): raise the wire gauge or "
             "lower the trips.",
             "Les seuils de déclenchement de la charge utile et de l'OBC ne sont pas coordonnés avec leurs fils "
             "(D4-DR-13) : augmenter la section des fils ou abaisser les seuils."),
         act("A-31", "Communications seat", "CDR",
             "S-band nadir patch feed loss 0.75 dB against the 0.50 dB allocation: shorten the cable or raise the "
             "allocation in the link budget.",
             "Perte de la ligne d'alimentation du patch nadir en bande S de 0,75 dB face à l'allocation de 0,50 dB : "
             "raccourcir le câble ou relever l'allocation dans le bilan de liaison.")], None),
    "fpga-seu": ("approved", ["OBDH seat", "Systems engineer"], "1200-FPGA-SEU", "PB-1", "1200",
        "With the radenv upset rate including trapped protons ({seu_rate:.3g} per bit per day, the case's central "
        "rate) a 60 s scrub period gives an unavailability of {seu_u:.3g} for the SRAM alternative, above the 1e-5 "
        "target. The memory protection meets its target. The flight payload FPGA is flash based and needs no "
        "configuration scrubbing.",
        [act("A-52", "OBDH seat", "CDR",
             "Scrub period: {seu_u:.3g} unavailability at 60 s against the 1e-5 target with the radenv rate. Scrub "
             "every 30 s, or relax the target with a reason, before choosing the SRAM alternative.",
             "Période de rafraîchissement : indisponibilité de {seu_u:.3g} à 60 s face à l'objectif de 1e-5 avec le "
             "taux de radenv. Rafraîchir toutes les 30 s, ou assouplir l'objectif avec une justification, avant de "
             "retenir la variante SRAM.")], None),
    "fsw-kit-checks": ("approved", ["Software seat", "OBDH seat", "Systems engineer"], "1200-FSW-TIMING", "PB-1", "1200",
        "The rate groups are schedulable with the watchdog margin kept, and the PUS service coverage table is "
        "complete.",
        [act("A-32", "Software seat", "CDR",
             "The XTCE export and the telemetry and command catalogues differ; resolve each difference listed in the "
             "dictionary comparison before the database is frozen.",
             "L'export XTCE et les catalogues de télémesure et de télécommande diffèrent ; résoudre chaque écart de "
             "la comparaison des dictionnaires avant le gel de la base de données.")], None),
    "mfg-asbuilt": ("approved", ["AIT seat", "Product assurance seat", "Systems engineer"], "1000-ASBUILT", "ABL-1",
        "1000",
        "The as-designed roll-up is 12.000 kg with the iodine unit (0.82 kg) and 1.10 kg unallocated, and the "
        "as-built record 12.025 kg against the weighed 12.03 kg. The harness in the BOM is the wire list of the "
        "harness-pfm step. The hand-over evidence for SR-MASS-001 fails: 12.03 kg weighed dry against the 11.622 kg "
        "dry limit (12.00 kg less the 0.378 kg iodine load). Serial numbers, lots and measured masses are teaching "
        "data. These files are ahead of V1 and D2, which are not yet revised for the iodine unit.",
        [act("A-33", "AIT seat", "AR",
             "The cost basis of the propulsion lines (EO1-1700, EO1-1710-001) is still the former 1U monopropellant "
             "module's (D2 X-06): replace it with the iodine unit's price and lead time when D2 X-06 is revised.",
             "La base de coût des lignes de propulsion (EO1-1700, EO1-1710-001) reste celle de l'ancien module "
             "monoergol 1U (D2 X-06) : la remplacer par le prix et le délai de l'unité à iode lors de la révision "
             "de D2 X-06.")], None),
    "fsw-sil-tests": ("approved", ["Software seat", "Operations seat", "Systems engineer"], "1200-FSW-SIL", "ABL-1", "1200",
        "PUS compatibility, the EPS housekeeping budget and the COM-001 checkout card pass against the simulated "
        "spacecraft (41 checks). The cases ran in the tools-host sandbox with the loopback and child-process "
        "exceptions fsw_sil declares.", [], None),
    "testlevels-environment": ("approved", ["AIT seat", "Thermal seat", "Structures seat", "Systems engineer"],
        "1000-TEST-LEVELS", "ABL-1", "1000",
        "Protoflight random (8.19 g rms), sine and shock levels follow the launch environment with the GEVS factors; "
        "the 122.5 Hz first mode is one of the response points. The TVAC ranges come from the thermal cases.",
        [act("A-34", "Thermal seat", "QR",
             "Battery, imager and thruster module: the protoflight range (predicted range with the GEVS margins) "
             "leaves the unit limits, so the TVAC plateaus cannot be set until A-55 (battery), A-16 and A-17 (imager) "
             "and A-15 (thruster module) close.",
             "Batterie, imageur et module du propulseur : la plage de protovol (plage prévue avec les marges GEVS) "
             "sort des limites des équipements, de sorte que les paliers de vide thermique ne peuvent pas être fixés "
             "avant la clôture de A-55 (batterie), A-16 et A-17 (imageur) et A-15 (module du propulseur).")], None),
    "ait-kit-eps": ("approved", ["AIT seat", "Power seat", "Systems engineer"], "1300-AIT-EPS", "ABL-1", "1300",
        "Procedure AIT-EPS-001 is generated from operations card COM-001 and passes its 11 checks; the bench report "
        "passes on as-run data marked illustrative.",
        [act("A-35", "AIT seat", "AR",
             "NCR-017 in the TVAC non-conformance log lacks fields its status requires; complete it before the "
             "review.",
             "La NC-017 du registre des non-conformités du vide thermique n'a pas tous les champs que son statut "
             "exige ; la compléter avant la revue."),
         act("A-36", "AIT seat", "AR",
             "Steps 3 to 6 of the procedure need the solar-array simulator and stay open; the report uses synthetic "
             "as-run values. Run them on the bench before the review.",
             "Les étapes 3 à 6 de la procédure demandent le simulateur de panneaux solaires et restent ouvertes ; le "
             "rapport utilise des valeurs d'exécution synthétiques. Les exécuter au banc avant la revue.")], None),
    "se-vcd": ("approved", ["Systems engineer", "AIT seat"], "0000-VCD", "ABL-1", "0000",
        "The 30-line VCD at the acceptance review takes four results from tool evidence: IR-EPS-001 closed by the AIT "
        "bench report, SR-RED-001 closed by the as-built audit, SR-MASS-001 open with a non-conformance (12.03 kg "
        "weighed against the 11.622 kg dry limit of the hand-over), and SR-EOL-001 open with a non-conformance (the "
        "dvbud disposal check on the cycle-25/26 forecast). Every line has a requirement in the thread's system set. "
        "The other lines keep D2's stated status.",
        [act("A-37", "Systems engineer", "AR",
             "AIT requirement R-EPS-BUS was mapped by hand to IR-EPS-001; give the procedure the requirement set's "
             "identifiers.",
             "L'exigence AIT R-EPS-BUS a été associée à la main à IR-EPS-001 ; donner à la procédure les "
             "identifiants du jeu d'exigences.")], None),
    "launch-if-fit": ("approved", ["Launch interface seat", "Systems engineer", "Propulsion seat"], "3100-LAUNCH-IF",
        "ABL-1", "3100",
        "Every fit uses the weighed 12.03 kg plus 0.378 kg of iodine (12.41 kg). CDS 6U: mass -0.41 kg (-3.4 %) and "
        "the 113 mm thruster on the 100 mm axis fail. LSP-REQ-317.01, configured design: propulsion is prohibited, "
        "first RF is at 31.7 min against 45 min and the switch placement gives one independent RF inhibit against "
        "three; this provider's rule set does not fit EOSAT-1 and is shown as a comparison. The iodine inhibit trees "
        "give two inhibits to heating (H-03, critical) and three to firing (H-03a). The spacecraft is declared "
        "without a pressure vessel.",
        [act("A-41", "Communications seat", "AR",
             "One independent RF inhibit against the three CDS 2.3.7 asks for, and first RF at 31.7 min against the "
             "45 min rule (V2 findings): adopt the switch placement of V2-DR-12 and a transmitter-enable timer (X8), "
             "or agree a lower count with the launch provider.",
             "Une seule inhibition RF indépendante face aux trois que demande le CDS 2.3.7, et première émission RF à "
             "31,7 min face à la règle de 45 min (constats V2) : adopter l'emplacement des interrupteurs de V2-DR-12 "
             "et une minuterie d'autorisation d'émission (X8), ou convenir d'un nombre plus bas avec le fournisseur "
             "de lancement.")], None),
    "sim-configuration": ("approved", ["Systems engineer", "Flight director", "Instructor"], "0000-SIM-CONFIG", "OB-1",
        "0000",
        "The configuration flown is sim/configs/eosat1. With one tolerance of 1 %, {agree} of the {compared} values the "
        "tools computed agree with it; {read} more values were read by the tools from the configuration itself and "
        "are not counted. The others are listed with their reasons in the result.",
        [], None),
    "ops-readiness": ("approved", ["Flight director", "Operations seat", "AIT seat", "Systems engineer"],
        "2200-OPS-READINESS", "OB-1", "2200",
        "The system validation test covers the LEOP cards in flight order and the commissioning cards are covered by "
        "the comprehensive performance test, with every step classed as tested on the ground, simulated, or first "
        "done in orbit. The iodine cards are not yet in the tables (action A-45).",
        [act("A-45", "Operations seat", "ORR",
             "The coverage tables were written before the iodine thruster: add the reservoir warm-up, arc execution "
             "and disposal-campaign cards (NOM-013, NOM-004, NOM-014) once O1 is revised.",
             "Les tableaux de couverture ont été écrits avant le propulseur à iode : ajouter les fiches de "
             "préchauffage du réservoir, d'exécution d'arc et de campagne de retrait (NOM-013, NOM-004, NOM-014) "
             "une fois O1 révisé.")], None),
    "review-pack-ar": ("approved", ["Team lead", "Systems engineer", "Instructor"], "0000-REVIEW-AR", "ABL-1", "0000",
        "The data pack is assembled from the thread's VCD, evidence and budgets. Its board outcome is NO GO: "
        "must-pass criterion AR-03 fails on two major NCRs open (the NCR tally is D2 Worked Example 9B teaching data, "
        "not the thread's records), AR-04 is partly met and AR-05 is not assessed. The mass budget is AR-06, a "
        "'should' criterion. RFD-001 (mass) is open, as A-07 asks.",
        [act("A-46", "Team lead", "AR",
             "Close or waive the two major NCRs of criterion AR-03, close the VCD lines due by the AR (AR-04) and "
             "assess AR-05 before the review is held again.",
             "Clore ou faire accepter par dérogation les deux non-conformités majeures du critère AR-03, clore les "
             "lignes du DCV dues à l'AR (AR-04) et évaluer AR-05 avant de tenir de nouveau la revue.")], None),
    "compliance-debris": ("approved", ["Systems engineer", "Mission analysis seat", "Propulsion seat"], "0000-DEBRIS",
        "OB-1", "0000",
        "Lifetime after disposal to 513 x 390 km: the deterministic cases now include the cycle-25/26 forecast, so "
        "the rows judged on the worst case see {cmp_worst:.2f} years against 5 years; ESA's row is judged on the "
        "solar-cycle ensemble p50 of {cmp_p50:.2f} years. L2-DR-02 reports a dated ensemble of p50 4.60 and p90 5.41 "
        "years (74.4 % within five years). The disposal is at or over the limit (action A-51). The casualty case "
        "carries no propellant tank.",
        [act("A-48", "Product assurance seat", "ORR",
             "The probability of successful passivation and disposal is declared (0.92, an L2 extension); derive it "
             "from the dependability analysis (mission reliability 0.830 at 3 years) before ORR.",
             "La probabilité de réussite de la passivation et du retrait est déclarée (0,92, une extension L2) ; la "
             "déduire de l'analyse de sûreté de fonctionnement (fiabilité de mission de 0,830 à 3 ans) avant "
             "l'ORR.")], None),
}

# Observations about the tool chain a student seat cannot close (independent check C-5): kept in the step notes.
PLATFORM = {
    "spacecdf-study": [("P-01", "No orbit-average power in the SpaceCDF roll-up until operating modes and duty cycles "
                                "are entered; the power sizing case takes its loads from eps.yaml instead (was A-04).",
                        "Pas de puissance moyenne sur l'orbite dans la synthèse SpaceCDF tant que les modes et les "
                        "taux d'utilisation ne sont pas saisis ; le cas de dimensionnement de puissance prend ses "
                        "charges dans eps.yaml (ancienne A-04).")],
    "se-requirements": [("P-02", "The tools host runs only the structure check of a requirement file; the trace of "
                                 "thresholds against the configuration runs on the command line (was A-05).",
                         "Le serveur d'outils n'exécute que la vérification de structure d'un fichier d'exigences ; la "
                         "trace des seuils face à la configuration s'exécute en ligne de commande (ancienne A-05).")],
    "thermnet-cases": [("P-03", "thermnet takes one constant load per node, so it cannot show the peak of a 20 min arc; "
                                "a load profile over the orbit is needed for this case (was A-18).",
                        "thermnet prend une charge constante par nœud et ne peut donc pas montrer le pic d'un arc de "
                        "20 min ; il faut un profil de charge sur l'orbite pour ce cas (ancienne A-18).")],
    "powerbal-cases": [("P-04", "The radenv equivalent fluence (5.25e12 per cm2) was entered for Pmax, Voc and Isc alike; "
                                "radenv gives one damage-equivalent value and powerbal expects three (was A-20).",
                        "La fluence équivalente de radenv (5,25e12 par cm2) a été saisie pour Pmax, Voc et Isc ; "
                        "radenv donne une seule valeur équivalente et powerbal en attend trois (ancienne A-20).")],
    "gnc-lab-control": [("P-05", "The export's software-in-the-loop block was left out: it copies the whole "
                                 "configuration and the tools-host sandbox refuses it (was A-22).",
                         "Le bloc logiciel dans la boucle de l'export a été omis : il copie toute la configuration et "
                         "le bac à sable du serveur d'outils le refuse (ancienne A-22).")],
    "optpay-budget": [("P-06", "payload.yaml image_size_mb is in MiB (4 MiB = 4.19 MB); its comment should say so "
                               "(was A-26).",
                       "image_size_mb de payload.yaml est en Mio (4 Mio = 4,19 Mo) ; son commentaire devrait le "
                       "préciser (ancienne A-26).")],
    "se-vcd": [("P-07", "On the tools host a VCD run does not read evidence files (the --evidence option exists only on "
                        "the command line); the statuses were set by the thread job from the evidence results (was "
                        "A-38).",
                "Sur le serveur d'outils, une exécution de DCV ne lit pas les fichiers de preuves (l'option --evidence "
                "n'existe qu'en ligne de commande) ; les statuts ont été fixés par la tâche du fil à partir des "
                "résultats des preuves (ancienne A-38).")],
    "sim-configuration": [("P-08", "No step writes approved tool outputs into the configuration: only gnc_lab produces "
                                   "an overlay in the configuration's file format, and nothing merges or approves "
                                   "overlays (WORKFLOW edge 26; was A-43).",
                           "Aucune étape n'écrit de résultats d'outils approuvés dans la configuration : seul gnc_lab "
                           "produit une surcouche au format de la configuration, et rien ne fusionne ni n'approuve les "
                           "surcouches (WORKFLOW, arête 26 ; ancienne A-43).")],
    "review-pack-ar": [("P-09", "The pack has no results register: the stale-result check needs each run registered "
                                "with its inputs hash, which the tools host does not do (was A-47).",
                        "Le dossier n'a pas de registre des résultats : la vérification des résultats périmés demande "
                        "que chaque exécution soit enregistrée avec l'empreinte de ses entrées, ce que le serveur "
                        "d'outils ne fait pas (ancienne A-47).")],
    "compliance-debris": [("P-10", "Lifetime, flux and reliability are recomputed or entered by hand here; the orbenv, "
                                   "mmod and dependability results are not read (was A-50).",
                           "La durée de vie, le flux et la fiabilité sont recalculés ou saisis à la main ici ; les "
                           "résultats d'orbenv, de mmod et de dependability ne sont pas lus (ancienne A-50).")],
    "dvbud-budget": [("P-11", "The stored result labels the electric thruster's capability \"blow-down quadrature\", a "
                              "name from the tool's monopropellant path.",
                      "Le résultat enregistré nomme la capacité du propulseur électrique « blow-down quadrature », un "
                      "nom issu de la branche monoergol de l'outil.")],
    "sclink-budget": [("P-12", "The tool's volume_bits_per_day_best_station is the best visible station at each time "
                               "step, the five-station network with overlaps removed; its label says \"best station\".",
                       "volume_bits_per_day_best_station de l'outil est la meilleure station visible à chaque pas de "
                       "temps, soit le réseau de cinq stations sans recouvrements ; son libellé dit « meilleure "
                       "station ».")],
}


def _num(fn, default=float("nan")):
    try:
        v = fn()
        return float(v) if v is not None else default
    except Exception:  # noqa: BLE001 - a value missing from a run leaves a visible nan in the text
        return default


def _check_detail(th, step, case, needle):
    for c in th.checks(step, case):
        if needle in str(c.get("name", "")):
            return str(c.get("detail", ""))
    return ""


def _values(th) -> dict:
    """Numbers the rationales and action texts quote, read from the runs."""
    import re
    v = {}
    v["scdf_cbe"] = _num(lambda: th.result("spacecdf-study")["scalars"]["mass_cbe_kg"])
    v["n_req"] = int(_num(lambda: len(__import__("yaml").safe_load(
        (th.pkg / "cases/se_trace/eosat1_requirements.yaml").read_text())["requirements"]), 0))
    v["gen_mb"] = _num(lambda: th.result("optpay-budget", "eosat1_budget.yaml")["result"]["datavol"]
                       ["generated_stored_MB_per_day"])
    v["gsd"] = _num(lambda: th.result("optpay-budget", "eosat1_budget.yaml")["result"]["geometry"]["nadir"]["gsd_m"])
    d = _check_detail(th, "orbenv-environment", "eosat1_ao.yaml", "Kapton")
    m = re.search(r"([0-9.]+)\s*(um|µm)", d)
    v["ao_um"] = float(m.group(1)) if m else float("nan")
    d = _check_detail(th, "mmod-environment", "eosat1_risk.yaml", "P_NP")
    m = re.search(r"([0-9.]+)", d)
    v["pnp_1mm"] = float(m.group(1)) if m else float("nan")
    v["pnp_15mm"] = _num(lambda: th.result("mmod-environment", "eosat1_risk.yaml")["result"]["by_thickness"]["1.5"]["PNP"])
    v["fe_mass"] = _num(lambda: th.result("fe-bridge-frame", "eosat1_frame_fe.yaml")["result"]["mass_python_kg"])
    lt = lambda k: _num(lambda: th.result("dvbud-budget", "eosat1_disposal.yaml")["result"]  # noqa: E731
                        ["propulsive"]["residual_lifetime_yr"][k])
    v.update(disp_weak=lt("cycle_weak"), disp_nom=lt("cycle_nominal"), disp_f70=lt("msis_F70"), disp_min=lt("exp_min"))
    v["seu_rate"] = _num(lambda: th.out("radenv-environment", 'heavy_ion["GCR LIS (upper bound)"].total_per_bit_day',
                                        "eosat1_see_sdram.yaml"))
    d = _check_detail(th, "fpga-seu", "eosat1_seu.yaml", "unavailability")
    m = re.search(r"([0-9.]+e-?[0-9]+)", d.replace("×10", "e").replace("⁻", "-"))
    v["seu_u"] = float(m.group(1)) if m else float("nan")
    sc = _num(lambda: 0)
    try:
        sc = th.result("sim-configuration")["scalars"]
        v.update(agree=sc["values_agree"], compared=sc["values_compared"], read=sc["values_read"])
    except Exception:  # noqa: BLE001
        v.update(agree="?", compared="?", read="?")
    d = _check_detail(th, "compliance-debris", "eosat1_report.yaml", "")
    v["cmp_worst"] = _num(lambda: max(th.result("compliance-debris", "eosat1_lifetime_solar_cycle.yaml")["result"]
                                      ["lifetime_yr"]["disposal"].values()))
    v["cmp_p50"] = _num(lambda: th.result("compliance-debris", "eosat1_lifetime_solar_cycle.yaml")["result"]
                        ["probabilistic"]["disposal"]["p50_yr"])
    return v


def _fmt(text: str, vals: dict) -> str:
    class Safe(dict):
        def __missing__(self, k):
            return "{" + k + "}"
    try:
        return text.format_map(Safe(vals))
    except (ValueError, TypeError):
        return text


def apply(th) -> None:
    proposed = th.state["steps"].get("dvbud-budget", {}).get("_proposed_rho")
    vals = _values(th)
    th.approval_values = vals
    for sid, (decision, seats, ci, baseline, element, why, actions, change) in A.items():
        st = th.state["steps"].get(sid)
        if st is None:
            continue
        if baseline and not BASELINE_SIGNERS & set(seats):
            raise ValueError(f"{sid}: an item entering {baseline} needs the Team lead or the Systems engineer (WORKFLOW 3.3)")
        failed = []
        for r in st["runs"]:
            for name in r.get("failed") or []:
                failed.append(f"{r['case'].rsplit('/', 1)[-1]}: {name}")
        why = _fmt(why, vals)
        if failed:
            why = why.rstrip() + " Checks that did not pass: " + "; ".join(failed) + "."
        changes = None
        if change == "rho" and proposed:
            changes = [{"key": "drag.rho", "proposed": f"{proposed:.4g} kg/m3 (orbenv, 513 km, F10.7 = 140)",
                        "approved": "6.45e-13 kg/m3 (prop.yaml design case, F10.7 about 150)"}]
        acts = []
        for a in actions:
            a = dict(a, text={k: _fmt(t, vals) for k, t in a["text"].items()})
            if a["owner"] not in seats:
                a["assigned"] = True           # the deciding seats assigned it to a seat that did not sign
            acts.append(a)
        by = [(INSTRUCTOR if seat == "Instructor" else S, seat) for seat in seats]
        th.approve(sid, approval(decision, by, why, ci=ci, baseline=baseline, phase=st["phase"], element=element,
                                 actions=acts or None, changes=changes))
        notes = dict(st.get("notes") or {})
        for k, sep in (("en", "Platform notes: "), ("fr", "Notes de plateforme : ")):     # a refreeze starts again
            if notes.get(k) and sep in notes[k]:
                notes[k] = notes[k].split(sep)[0].rstrip()
        notes = {k: v for k, v in notes.items() if v}
        pn = PLATFORM.get(sid) or []
        if pn:
            en = " ".join(f"[{i}] {e}" for i, e, _f in pn)
            fr = " ".join(f"[{i}] {f}" for i, _e, f in pn)
            notes = {"en": ((notes.get("en", "") + " ") if notes.get("en") else "") + "Platform notes: " + en,
                     "fr": ((notes.get("fr", "") + " ") if notes.get("fr") else "") + "Notes de plateforme : " + fr}
            st["notes"] = notes
    th.save()


MERGED = {"A-08": "A-01", "A-44": "A-01", "A-25": "A-06", "A-39": "A-07", "A-42": "A-13"}
REMOVED = {"A-09": "statement moved into the orbenv rationale", "A-40": "statement moved into the launch_if rationale",
           "A-14": "closed by the correction: the fe_bridge case carries the iodine unit",
           "A-26": "deleted: a unit conversion, now platform note P-06",
           "A-49": "closed by the correction: the casualty case carries no propellant tank",
           "A-04": "platform note P-01", "A-05": "platform note P-02", "A-18": "platform note P-03",
           "A-20": "platform note P-04", "A-22": "platform note P-05", "A-38": "platform note P-07",
           "A-43": "platform note P-08", "A-47": "platform note P-09", "A-50": "platform note P-10"}
