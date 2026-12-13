# EOSAT-1 iodine baseline: passage index

Generated 2026-12-04 by a grep over `git ls-files` (tracked files only; tools/gnc_lab is untracked and listed in the design note instead). Companion to `EOSAT1_IODINE_BASELINE.md` §10. Tags: **B** = line carries an EOSAT-1 baseline number or a retired item (0.33 N, 22 bar, 0.400 kg, 64.1 m/s, catbed, blowdown, latch valve, 0x0B01/05/06/07/08, HEATER_THRUSTER); **E** = a propulsion term on a line that names EOSAT-1 or prop.yaml; **T** = a propulsion term in general teaching (check in context; usually may stay). Search terms: LMP-103S, ADN, monoprop(ellant), monoergol, blowdown, hydrazine, catbed/catalyst bed, 0.33 N, thruster/propulseur, plus the numbers above. Generated output (`*_out.json`, PDFs) is excluded: rebuild it after the sources change.

## books/D1-concurrent-spacecraft-design (30 files; B 14, E 1, T 106)

### `books/D1-concurrent-spacecraft-design/FIGURE_TODO.md`

- T L19: \| 11 \| `12_structures_propulsion_obdh.md` (line 260) \| §12.2.3 CubeSat propulsion technologies \| `fig_propulsion_map.png` \| Log–log Isp (40–5000 s) ve

### `books/D1-concurrent-spacecraft-design/chapters/01_concurrent_design.md`

- T L353: \| **Propulsion Engineer** \| Δv budget, thruster selection, propellant mass \| Isp, propellant mass, total impulse, thrust vector \| Mission Analyst, AOC

### `books/D1-concurrent-spacecraft-design/chapters/03_international_standards.md`

- T L30: > **Industry practice.** The loss of the Mars Climate Orbiter (1999) is the canonical example of an interface-control failure. A ground software file 
- T L357: \| **Propulsive deorbit** \| LEO \| Thrusters lower perigee to ~200 km \| Days \|

### `books/D1-concurrent-spacecraft-design/chapters/06_functional_decomposition.md`

- T L224: Functions that are only active for short periods are the easiest to leave uncovered. "Maintain attitude during a trajectory-correction manoeuvre" is a
- T L226: The published reports do not describe CAPSTONE's requirement set, so the following is illustrative only. A function tree that lists "maintain attitude

### `books/D1-concurrent-spacecraft-design/chapters/09_power_and_thermal.md`

- T L684: NASA's CAPSTONE (12U, about 25 kg, built on a commercial Tyvak/Terran Orbital 12U bus) operates in a near-rectilinear halo orbit (NRHO) around the Moo
- T L688: - The hydrazine lines and tank must be kept above the propellant freezing point (about 2 °C), which makes propulsion heaters a permanent power load

### `books/D1-concurrent-spacecraft-design/chapters/10_aocs.md`

- T L29: \| **Attitude control** (AC) \| Change or maintain the spacecraft's orientation \| Actuators: reaction wheels, magnetorquers, thrusters, control moment g
- T L182: \| **CAPSTONE** (12U, cislunar nav) \| 12U \| ~0.05° \| RW + ST + sun sensors + IMU; thrusters for momentum unloading \| ~1.0 kg \| Star tracker + IMU \|

### `books/D1-concurrent-spacecraft-design/chapters/12_structures_propulsion_obdh.md`

- T L216: *[Source: NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §4.5–§4.6 (pp. 65–101: chemical, electric and propellant-less technologies, inc
- T L251: > - $I_{sp}$ = specific impulse (s), the "fuel efficiency" of the thruster. Physically: how many seconds a thruster can produce 1 N of thrust from 1 k
- T L266: ![Log–log map of specific impulse versus thrust with labelled regions for cold gas, warm gas, green monopropellant, electrospray and Hall-effect thrus
- T L268: **Figure 12.3** — Specific impulse versus thrust for CubeSat propulsion options. Each shaded region spans an indicative $I_{sp}$ and thrust range for 
- T L296: #### Green monopropellant
- B L298: **Physics:** A liquid propellant is injected into a catalyst bed where it decomposes exothermically, producing hot gases that expand through a nozzle.
- T L302: \| **Hydrazine** (N$_2$H$_4$) \| Monopropellant, Shell 405 catalyst \| 220–230 \| 1010 \| **Extremely toxic** (carcinogen) \| 9 \| 50+ years, thousands of mi
- B L304: \| **LMP-103S** \| ADN-based ionic liquid \| 225–235 \| 1240 \| Low toxicity \| 8 \| PRISMA demonstration (2010, SSC), SkySat \|
- T L309: **Advantages:** high thrust (0.1–1 N for CubeSat systems), good $I_{sp}$ (220+ s), proven technology (heritage from hydrazine systems).
- B L311: **Disadvantages:** requires catalyst preheating (2–10 W, 10–30 min warm-up), higher system mass (tank + catalyst bed + valves + feed system), propella
- B L313: **Products (representative):** Aerojet Rocketdyne (now L3Harris) MPS-130 (AF-M315E/ASCENT, four 0.25–1 N thrusters, 1.7–2.8 kg wet in the 1U–2U versio
- T L319: **An indium FEEP thruster in operation.** The indium is launched as a solid and is melted on orbit by heating it just past 157 °C. Capillary forces th
- T L329: **Missions using FEEP/electrospray:** LISA Pathfinder (ESA; NASA's colloid electrospray thrusters provided drag-free control), Enpulsion IFM Nano (fir
- T L331: #### Electric propulsion — Hall-effect thruster
- T L333: **Physics:** A Hall-effect thruster uses crossed electric and magnetic fields to ionise a neutral propellant gas (xenon, krypton or iodine) and accele
- T L345: **Iodine propulsion:** Iodine (I$_2$) is emerging as an alternative to xenon for Hall thrusters and gridded ion engines. Iodine is solid at room tempe
- B L370: \| Green monopropellant (ASCENT/AF-M315E, LMP-103S, ADN blends) \| 0.05–1 N per thruster in CubeSat units \| 190–225 in CubeSat units \| 1.7–47 firing (≤ 
- T L375: Electric propulsion rarely delivers more than about 75 mN of thrust per kilowatt, so a CubeSat that can spare 40 W for its thruster should expect abou
- T L381: \| Cold gas — GomSpace NanoProp 6U (butane) \| 0.1–10 mN per thruster (4) \| 60–110 \| 80 \| 0.90 kg; 2 × 10 × 20 cm \| < 2 \| 1.05–0.55 \| 620–590 \| — \| **Fa
- T L383: \| Green monopropellant — Busek BGT-X5 (ASCENT) \| 0.5 N \| 220–225 \| 570 \| 1.5 kg; 1U \| 20 \| 0.27–0.26 \| 575 \| ≈ 19 min \| **Marginal:** about 1 % short 
- T L387: *[Source: unit data from NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §4.6: Table 4-1 (surveyed thrust and $I_{sp}$ ranges, p. 66), Ta
- T L400: > **Green monopropellant** ($I_{sp} = 235$ s, $v_e = 2305$ m/s):
- T L410: > **Trade-off summary:** The electrospray system is the lightest overall because the high $I_{sp}$ minimises propellant mass and the dry mass is moder
- B L717: \| Green monopropellant \| $I_{sp}$ 225–250 s; high thrust (0.1–1 N); heavy feed system; AF-M315E and LMP-103S flight-proven \|
- T L719: \| Hall thruster \| $I_{sp}$ 800–3000 s; moderate thrust (1–50 mN); 50–300 W; iodine emerging as a xenon alternative \|
- T L737: 3. **Rocket equation.** A 3U CubeSat with a 5.2 kg dry mass must provide 25 m/s of collision-avoidance ΔV over its life plus the 112 m/s deorbit burn 
- T L739: 4. **Burn time and power.** For the FEEP option of §12.2.5 (0.35 mN, 40 W), compute the total burn time for the 112 m/s deorbit of a 5 kg spacecraft a
- T L765: 9. Goebel, D. M. & Katz, I., *Fundamentals of Electric Propulsion: Ion and Hall Thrusters* (JPL Space Science and Technology Series), Jet Propulsion L
- T L767: 11. Anflo, K. & Crowe, B., "In-Space Demonstration of an ADN-based Propulsion System" (AIAA 2011-5832), 47th AIAA/ASME/SAE/ASEE Joint Propulsion Confe

### `books/D1-concurrent-spacecraft-design/chapters/13_equipment_and_bom.md`

- T L107: - R-236fa cold-gas thrusters (VACCO)

### `books/D1-concurrent-spacecraft-design/chapters/15_risk_interfaces_fmeca.md`

- T L241: 3. When wheel momentum reached its limit, safe mode switched to thrusters, but a thruster-control parameter set uploaded weeks earlier contained sign 
- T L246: An FMECA has to consider cascading and common-cause failures as well as single-component failures. Software errors are failure modes too, and so are i

### `books/D1-concurrent-spacecraft-design/chapters/21_position_reference.md`

- T L244: 3. **Actuator suite**: magnetorquer / reaction wheel / thruster.
- T L376: 2. **Propellant choice**: cold gas / monopropellant / bipropellant / electric (Hall, ion, PPT, FEEP).
- T L377: 3. **Thruster sizing**: thrust vs Isp vs power.
- T L385: - **Available power**: drives electric-propulsion feasibility (a CubeSat with 20 W cannot run a 200 W Hall thruster).
- T L390: - **Worked numbers**: the deorbit case of Chapter 12 §12.2.5 (112 m/s from 600 km to a 200 km perigee), with the propellant mass for cold gas, monopro
- T L403: 3. Goebel, D. M. & Katz, I., *Fundamentals of Electric Propulsion: Ion and Hall Thrusters* (JPL Space Science and Technology Series), Wiley, 2008; fre

### `books/D1-concurrent-spacecraft-design/fr/chapters/.i18n/12_structures_propulsion_obdh.md.json`

- T L91: "id": "chapter-12-structures-propulsion-and-on-board-data-handling/12-2-propulsion-system-design/12-2-3-cubesat-propulsion-technologies-physics-and-co
- T L101: "id": "chapter-12-structures-propulsion-and-on-board-data-handling/12-2-propulsion-system-design/12-2-3-cubesat-propulsion-technologies-physics-and-co

### `books/D1-concurrent-spacecraft-design/fr/chapters/01_concurrent_design.md`

- T L353: \| **Ingénieur propulsion** \| Bilan de Δv, choix des propulseurs, masse d'ergols \| Isp, masse d'ergols, impulsion totale, vecteur de poussée \| Analyste

### `books/D1-concurrent-spacecraft-design/fr/chapters/03_international_standards.md`

- T L30: > **Pratique industrielle.** La perte de Mars Climate Orbiter (1999) est l'exemple canonique d'une défaillance de la maîtrise des interfaces. Un fichi
- T L361: \| **Désorbitation propulsive** \| LEO \| Les propulseurs abaissent le périgée à env. 200 km \| Quelques jours \|

### `books/D1-concurrent-spacecraft-design/fr/chapters/06_functional_decomposition.md`

- T L224: Les fonctions actives seulement pendant de courtes périodes sont les plus faciles à laisser sans couverture. « Maintenir l'attitude pendant une manœuv
- T L226: Les comptes rendus publiés ne décrivent pas le jeu d'exigences de CAPSTONE ; ce qui suit est donc purement illustratif. Un arbre fonctionnel qui fait 

### `books/D1-concurrent-spacecraft-design/fr/chapters/09_power_and_thermal.md`

- T L684: CAPSTONE, de la NASA (12U, environ 25 kg, construit sur une plateforme 12U commerciale de Tyvak/Terran Orbital), évolue sur une orbite de halo quasi r
- T L688: - les lignes et le réservoir d'hydrazine doivent être maintenus au-dessus du point de congélation de l'ergol (environ 2 °C), ce qui fait des réchauffe

### `books/D1-concurrent-spacecraft-design/fr/chapters/10_aocs.md`

- T L29: \| **Contrôle d'attitude** (AC) \| Modifier ou maintenir l'orientation de l'engin spatial \| Actionneurs : roues de réaction, magnétocoupleurs, propulseu
- T L182: \| **CAPSTONE** (12U, navigation cislunaire) \| 12U \| ~0,05° \| RW + ST + senseurs solaires + centrale inertielle ; propulseurs pour la désaturation \| ~1

### `books/D1-concurrent-spacecraft-design/fr/chapters/12_structures_propulsion_obdh.md`

- T L216: *[Source : NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §4.5–§4.6 (p. 65–101 : technologies chimiques, électriques et sans ergol, dont
- T L251: > - $I_{sp}$ = impulsion spécifique (s), le « rendement en carburant » du propulseur. Physiquement : le nombre de secondes pendant lesquelles un propu
- T L266: ![Carte log–log de l'impulsion spécifique en fonction de la poussée, avec les domaines étiquetés du gaz froid, du gaz chaud, du monergol vert, de l'él
- T L268: **Figure 12.3** — Impulsion spécifique en fonction de la poussée pour les options de propulsion de CubeSat. Chaque domaine grisé couvre une plage indi
- B L298: **Physique :** un ergol liquide est injecté dans un lit catalytique où il se décompose de façon exothermique, produisant des gaz chauds qui se détende
- T L302: \| **Hydrazine** (N$_2$H$_4$) \| Monergol, catalyseur Shell 405 \| 220–230 \| 1010 \| **Extrêmement toxique** (cancérogène) \| 9 \| Plus de 50 ans, des milli
- B L304: \| **LMP-103S** \| Liquide ionique à base d'ADN \| 225–235 \| 1240 \| Faible toxicité \| 8 \| Démonstration PRISMA (2010, SSC), SkySat \|
- T L309: **Avantages :** poussée élevée (0,1–1 N pour les systèmes de CubeSat), bonne $I_{sp}$ (220 s et plus), technologie éprouvée (héritage des systèmes à h
- B L311: **Inconvénients :** préchauffage du catalyseur nécessaire (2–10 W, 10–30 min de mise en température), masse du système plus élevée (réservoir + lit ca
- B L313: **Produits (exemples représentatifs) :** MPS-130 d'Aerojet Rocketdyne (aujourd'hui L3Harris) (AF-M315E/ASCENT, quatre propulseurs de 0,25–1 N, 1,7–2,8
- T L319: **Un propulseur FEEP à indium en fonctionnement.** L'indium est lancé à l'état solide et fondu en orbite en le chauffant juste au-delà de 157 °C. Les 
- T L329: **Missions utilisant la FEEP ou l'électronébulisation :** LISA Pathfinder (ESA ; les propulseurs colloïdaux à électronébulisation de la NASA ont assur
- T L331: #### Propulsion électrique — propulseur à effet Hall
- T L333: **Physique :** un propulseur à effet Hall utilise des champs électrique et magnétique croisés pour ioniser un gaz propulsif neutre (xénon, krypton ou 
- T L345: **Propulsion à l'iode :** l'iode (I$_2$) s'impose peu à peu comme alternative au xénon pour les propulseurs à effet Hall et les moteurs ioniques à gri
- B L370: \| Monergol vert (ASCENT/AF-M315E, LMP-103S, mélanges à base d'ADN) \| 0,05–1 N par propulseur dans les unités pour CubeSat \| 190–225 dans les unités po
- T L375: La propulsion électrique dépasse rarement 75 mN de poussée par kilowatt : un CubeSat qui peut consacrer 40 W à son propulseur doit donc s'attendre à 3
- T L381: \| Gaz froid — GomSpace NanoProp 6U (butane) \| 0,1–10 mN par propulseur (4) \| 60–110 \| 80 \| 0,90 kg ; 2 × 10 × 20 cm \| < 2 \| 1,05–0,55 \| 620–590 \| — \| 
- B L717: \| Monergol vert \| $I_{sp}$ de 225–250 s ; poussée élevée (0,1–1 N) ; système d'alimentation lourd ; AF-M315E et LMP-103S éprouvés en vol \|
- T L719: \| Propulseur à effet Hall \| $I_{sp}$ de 800–3000 s ; poussée modérée (1–50 mN) ; 50–300 W ; l'iode s'impose comme alternative au xénon \|
- T L737: 3. **Équation de Tsiolkovski.** Un CubeSat 3U de 5,2 kg de masse sèche doit fournir 25 m/s de ΔV d'évitement de collision sur sa durée de vie, en plus
- T L739: 4. **Durée de poussée et puissance.** Pour l'option FEEP du §12.2.5 (0,35 mN, 40 W), calculez la durée totale de poussée nécessaire à la désorbitation
- T L765: 9. Goebel, D. M. & Katz, I., *Fundamentals of Electric Propulsion: Ion and Hall Thrusters* (JPL Space Science and Technology Series), Jet Propulsion L
- T L767: 11. Anflo, K. & Crowe, B., « In-Space Demonstration of an ADN-based Propulsion System » (AIAA 2011-5832), 47th AIAA/ASME/SAE/ASEE Joint Propulsion Con

### `books/D1-concurrent-spacecraft-design/fr/chapters/13_equipment_and_bom.md`

- T L107: - des propulseurs à gaz froid au R-236fa (VACCO).

### `books/D1-concurrent-spacecraft-design/fr/chapters/15_risk_interfaces_fmeca.md`

- T L241: 3. lorsque le moment des roues a atteint sa limite, le mode survie est passé sur les propulseurs, mais un jeu de paramètres de commande des propulseur
- T L246: Une AMDEC doit prendre en compte les défaillances en cascade et de cause commune en plus des défaillances d'un composant isolé. Les erreurs logicielle

### `books/D1-concurrent-spacecraft-design/fr/chapters/21_position_reference.md`

- T L244: 3. **Jeu d'actionneurs** : magnétocoupleur / roue de réaction / propulseur.
- T L377: 3. **Dimensionnement du propulseur** : poussée, Isp et puissance.
- T L385: - **La puissance disponible** : elle conditionne la faisabilité de la propulsion électrique (un CubeSat de 20 W ne peut pas alimenter un propulseur à 
- T L403: 3. Goebel, D. M. et Katz, I., *Fundamentals of Electric Propulsion : Ion and Hall Thrusters* (JPL Space Science and Technology Series), Wiley, 2008 ; 

### `books/D1-concurrent-spacecraft-design/review/prose_2026-11/03_international_standards.md.log.md`

- T L26: - BEFORE: A ground software file supplied by the spacecraft contractor reported thruster impulse in pound-force seconds, whereas the interface specifi
- T L27: - AFTER: A ground software file supplied by the spacecraft contractor reported thruster impulse in pound-force seconds, whereas the interface specific

### `books/D1-concurrent-spacecraft-design/review/prose_2026-11/12_structures_propulsion_obdh.md.log.md`

- T L66: - BEFORE: - $I_{sp}$ = specific impulse (s) — the "fuel efficiency" of the thruster.
- T L67: - AFTER: - $I_{sp}$ = specific impulse (s), the "fuel efficiency" of the thruster.
- T L93: ### Electric propulsion — Hall-effect thruster

### `books/D1-concurrent-spacecraft-design/review/prose_2026-11/15_risk_interfaces_fmeca.md.log.md`

- T L62: - BEFORE: When wheel momentum reached its limit, safe mode switched to thrusters — but a thruster-control parameter set uploaded weeks earlier contain
- T L63: - AFTER: When wheel momentum reached its limit, safe mode switched to thrusters, but a thruster-control parameter set uploaded weeks earlier contained
- T L66: - BEFORE: *Lesson: FMECA must consider cascading failures and common-cause failures, not just single-component failures. Software errors are failure m
- T L67: - AFTER: An FMECA has to consider cascading and common-cause failures as well as single-component failures. Software errors are failure modes too, and

### `books/D1-concurrent-spacecraft-design/review/prose_2026-11/21_position_reference.md.log.md`

- T L162: - BEFORE: **Actuator suite** — magnetorquer / reaction wheel / thruster.
- T L163: - AFTER: **Actuator suite**: magnetorquer / reaction wheel / thruster.
- T L290: - BEFORE: **Propellant choice** — cold gas / monopropellant / bipropellant / electric (Hall, ion, PPT, FEEP).
- T L291: - AFTER: **Propellant choice**: cold gas / monopropellant / bipropellant / electric (Hall, ion, PPT, FEEP).
- T L294: - BEFORE: **Thruster sizing** — thrust vs Isp vs power.
- T L295: - AFTER: **Thruster sizing**: thrust vs Isp vs power.
- T L310: - BEFORE: - **Available power** — drives electric-propulsion feasibility (a CubeSat with 20 W cannot run a 200 W Hall thruster).
- T L311: - AFTER: - **Available power**: drives electric-propulsion feasibility (a CubeSat with 20 W cannot run a 200 W Hall thruster).
- T L318: - BEFORE: - **Worked numbers** — the deorbit case of Chapter 12 §12.2.5: 112 m/s from 600 km to a 200 km perigee, with the propellant mass for cold ga
- T L319: - AFTER: - **Worked numbers**: the deorbit case of Chapter 12 §12.2.5 (112 m/s from 600 km to a 200 km perigee), with the propellant mass for cold gas

### `books/D1-concurrent-spacecraft-design/review/prose_2026-11/F1b.md`

- T L67: `typo.py` puts an NBSP before « : » inside English titles of cited works (*Space Mission Engineering: The New SMAD*, *Antenna Theory: Analysis and Des

### `books/D1-concurrent-spacecraft-design/review_2026-11/AUTHOR_QUESTIONS.md`

- T L22: 6. Reaction-wheel values come from a listing site because the Rocket Lab datasheet page could not be fetched; FEEP thruster and ISIS 1U frame masses u

### `books/D1-concurrent-spacecraft-design/review_2026-11/FIG-B.md`

- T L16: \| propulsion_map \| annotations overlapped the warm-gas and green-monoprop regions; 5.5 pt text \| propellant masses recomputed: 1.05 / 0.249 / 0.048 kg
- E L69: - Fig 10.3 keeps a "thruster minimum impulse" term although EOSat-3U has no propulsion (the caption says generic small satellite).

### `books/D1-concurrent-spacecraft-design/review_2026-11/P4.md`

- T L47: Surveyed ranges: SoA Table 4-1, p. 66. The 75 mN/kW ceiling: §4.5, p. 65. Green-monopropellant figures for CubeSat units (0.05–1 N, 190–225 s, 1.7–47 

### `books/D1-concurrent-spacecraft-design/review_2026-11/REF-2.md`

- T L30: \| 22 \| Ch 9 ref 11 + §9.6.2 \| **Made-up reference** "Advanced Space, CAPSTONE design overview, SSC 2022". Specific numbers (10-layer MLI, AZ-93, 5 W b
- T L40: \| 32 \| Ch 10 mission table \| Astrocast, SuperDove and CAPSTONE AOCS hardware, pointing and mass entries cannot be checked (CAPSTONE: wheels confirmed 

### `books/D1-concurrent-spacecraft-design/review_2026-11/REF-3.md`

- T L17: \| 7 \| Ch 15 §15.4.7 Hitomi \| The sequence and root cause were wrong. It did not start from a star-tracker parameter, it was not a "unit conversion", a
- T L25: \| 15 \| Ch 12 §12.2.3 warm gas \| Busek BGT-X5 and NanoAvionics EPSS were listed as **butane** resistojets. Both are green monopropellant systems (ASCEN
- T L27: \| 17 \| Ch 12 Hall list \| "Enpulsion MICRO (Hall thruster, iodine)" is wrong: it is an indium FEEP. "Busek BIT-3 (iodine Hall thruster)" is wrong: it i
- B L28: \| 18 \| Ch 12 product specs \| Wrong vendor numbers: ExoMG-nano 40 mN (actually ~1.5–2 mN, ≤ 50 W); NANO R3 Isp 1000–5000 s and 0.9 kg (actually ~2500 s
- B L40: \| 30 \| Ch 12 l.307 in-text source \| "Masse et al., GPIM…, AIAA 2019" and "Anflo et al., Flight Demonstration of LMP-103S" have the wrong title, year a

## books/D2-space-systems-engineering (59 files; B 152, E 11, T 34)

### `books/D2-space-systems-engineering/CHANGES.md`

- B L115: (ESA SRE-PA). Option 2 (ESA rule) needs 0.4436 kg propellant (+44 g, 358 of 560 cm³, end-of-blowdown 7.95 bar, wet 12.44

### `books/D2-space-systems-engineering/EOSAT1_EXTENSIONS.md`

- B L33: thruster and catalyst bed, fasteners, balance mass" of 0.77 kg, maturity category D, so the budget sums to the
- E L66: \| prop (dry) \| 1.15 \| C \| B \| 1U green-monopropellant module (prop.yaml), modified mounting \|
- B L89: \| SR-DV-001 \| ΔV capability with disposal reserve \| ≥ 64.1 m/s required; reserve ≥ 38 m/s from mid-mission \| prop.yaml \| A \|
- T L109: \| Propulsion module (green monoprop, 1U) \| 6 \| 6 \| 7 \| catalogue class with flight history; mounting and thermal changes \|
- B L267: Watch levels: power threshold + 5 points; ΔV 5 % of the 64.1 m/s requirement (3.2 m/s); link threshold + 3 dB;
- B L332: \| SR-PROP-001 \| Propulsion arm interlocks \| prop.yaml interlocks (min_phase 6, att_err ≤ 2°, SoC ≥ 45 %, catbed ≥ 180 °C) \| T, D \|

### `books/D2-space-systems-engineering/NUMBERS.md`

- B L47: \| 3.3 \| Required, EOSAT-1 rule (+5 % Phase C, +10 % operations reserve) \| 64.1 \| m/s \| C \| prop.yaml \| equals prop.yaml TOTAL REQUIRED 64.1 m/s \|
- B L111: \| 1.14 \| Propellant for 64.1 m/s at 208 s, 12.0 kg dry \| 0.383 \| kg \| C \| rocket equation inverted \| < 0.400 kg loaded; ch02_dv_trace.py gives 0.3831 
- B L148: \| 2.22 \| Propellant for exactly 64.1 m/s \| 0.3831 \| kg \| C \| inverted rocket equation \| lies between 0.380 (fail) and 0.400 (pass) \|
- B L177: \| 3.8 \| Option 2 ullage; end-of-blowdown pressure \| 202 cm³; 7.95 bar (now 9.33; floor 6.0) \| — \| C \| isothermal P·V = const, 22 bar BOL \| now: 22 × 2
- B L196: \| 4.2 \| Model dry mass; wet mass \| 12.00; 12.40 \| kg \| C \| part masses + 0.400 kg \| node sum 11.23 + unallocated 0.77 = 12.0 (tcs.yaml, prop.yaml); la
- B L246: \| P5.6 \| Impulse 0.33 N × 32 s; as lbf·s; error; Δv true/modelled \| 10.56 N·s; 2.374; 8.19 N·s; 852 / 191 mm/s \| — \| C \| prop.yaml thrust; 32 s burn \|
- B L272: \| 6.14 \| Propellant split active / disposal / left \| 0.145 / 0.211 / 0.044 \| kg \| K \| prop.yaml blowdown comment \| sums to 0.400 kg (asserted) \|
- B L307: \| 7.16 \| ΔV capability mean / BOL / EOL / blowdown \| 66.9 / 70.7 / 63.0 / 65.8 \| m/s \| C/K \| prop.yaml \| BOL = O1 log 70.7 \|
- B L309: \| 7.18 \| Required EOSAT rule; margin; margin vs blowdown \| 64.1; +2.8 (+4.3 %); +1.7 \| m/s \| C \| ×1.05×1.10 \| prop.yaml TOTAL 64.1 \|
- B L312: \| 7.21 \| Propellant for 64.1 m/s \| 0.383 \| kg \| C \| rocket equation \| < 0.400 \|
- B L465: \| 12.6 \| Propulsion total impulse (mean Isp) \| 816 (0.82 kN s) \| N s \| C \| 0.400 kg × 208 s × g0 \| BOL Isp 220 s gives 863 N s (+5.8 %), consistent wi
- B L521: \| 14.9 \| Capability mean Isp / blowdown-integrated \| 66.9 / 65.8 \| m/s \| C / K \| prop.yaml \| Chapter 13 series check \|
- B L524: \| 14.12 \| Remaining at ELR mean / blowdown; margin over 38 m/s \| 45.7 / 44.6; 7.7 \| m/s \| C \| — \| 66.9 − 21.2 by hand \|
- B L525: \| 14.13 \| Remaining after disposal mean / blowdown \| 11.4 / 10.3 \| m/s \| C \| — \| — \|
- B L527: \| 14.15 \| Drag multiplier where reserve is just met, mean / blowdown \| 1.51 / 1.44 \| — \| C \| — \| 1 + (45.7 − 38)/15.1 by hand \|
- B L529: \| 14.17 \| Propellant left after all deterministic lines, mean-Isp rocket equation \| 67 \| g \| C \| — \| prop.yaml blowdown figure 44 g (lower Isp late in

### `books/D2-space-systems-engineering/PLAN.md`

- B L171: the trace fail (ΔV capability 63.6 m/s by rocket equation at 208 s, below 64.1 m/s required). **2D** Volatility metric on
- T L552: 1U green-monoprop module with SST-SOA as evidence base.

### `books/D2-space-systems-engineering/REVIEW.md`

- B L70: \| Propellant for 64.1 m/s \| 0.383 kg \| bisection on the quadrature \| 0.3831 \|

### `books/D2-space-systems-engineering/analysis/CHANGES_ch03.md`

- B L17: (ESA SRE-PA). Option 2 (ESA rule) needs 0.4436 kg propellant (+44 g, 358 of 560 cm³, end-of-blowdown 7.95 bar, wet 12.44

### `books/D2-space-systems-engineering/analysis/EXTENSIONS_ch08.md`

- B L15: Watch levels: power threshold + 5 points; ΔV 5 % of the 64.1 m/s requirement (3.2 m/s); link threshold + 3 dB;

### `books/D2-space-systems-engineering/analysis/EXTENSIONS_ch13.md`

- B L19: \| SR-PROP-001 \| Propulsion arm interlocks \| prop.yaml interlocks (min_phase 6, att_err ≤ 2°, SoC ≥ 45 %, catbed ≥ 180 °C) \| T, D \|

### `books/D2-space-systems-engineering/analysis/NUMBERS_ch01.md`

- B L22: \| 1.14 \| Propellant for 64.1 m/s at 208 s, 12.0 kg dry \| 0.383 \| kg \| C \| rocket equation inverted \| < 0.400 kg loaded; ch02_dv_trace.py gives 0.3831 

### `books/D2-space-systems-engineering/analysis/NUMBERS_ch02.md`

- B L32: \| 2.22 \| Propellant for exactly 64.1 m/s \| 0.3831 \| kg \| C \| inverted rocket equation \| lies between 0.380 (fail) and 0.400 (pass) \|

### `books/D2-space-systems-engineering/analysis/NUMBERS_ch03.md`

- B L17: \| 3.8 \| Option 2 ullage; end-of-blowdown pressure \| 202 cm³; 7.95 bar (now 9.33; floor 6.0) \| — \| C \| isothermal P·V = const, 22 bar BOL \| now: 22 × 2

### `books/D2-space-systems-engineering/analysis/NUMBERS_ch04.md`

- B L13: \| 4.2 \| Model dry mass; wet mass \| 12.00; 12.40 \| kg \| C \| part masses + 0.400 kg \| node sum 11.23 + unallocated 0.77 = 12.0 (tcs.yaml, prop.yaml); la

### `books/D2-space-systems-engineering/analysis/NUMBERS_ch05.md`

- B L35: \| P5.6 \| Impulse 0.33 N × 32 s; as lbf·s; error; Δv true/modelled \| 10.56 N·s; 2.374; 8.19 N·s; 852 / 191 mm/s \| — \| C \| prop.yaml thrust; 32 s burn \|

### `books/D2-space-systems-engineering/analysis/NUMBERS_ch06.md`

- B L23: \| 6.14 \| Propellant split active / disposal / left \| 0.145 / 0.211 / 0.044 \| kg \| K \| prop.yaml blowdown comment \| sums to 0.400 kg (asserted) \|

### `books/D2-space-systems-engineering/analysis/NUMBERS_ch07.md`

- B L24: \| 7.16 \| ΔV capability mean / BOL / EOL / blowdown \| 66.9 / 70.7 / 63.0 / 65.8 \| m/s \| C/K \| prop.yaml \| BOL = O1 log 70.7 \|
- B L26: \| 7.18 \| Required EOSAT rule; margin; margin vs blowdown \| 64.1; +2.8 (+4.3 %); +1.7 \| m/s \| C \| ×1.05×1.10 \| prop.yaml TOTAL 64.1 \|
- B L29: \| 7.21 \| Propellant for 64.1 m/s \| 0.383 \| kg \| C \| rocket equation \| < 0.400 \|

### `books/D2-space-systems-engineering/analysis/NUMBERS_ch12.md`

- B L12: \| 12.6 \| Propulsion total impulse (mean Isp) \| 816 (0.82 kN s) \| N s \| C \| 0.400 kg × 208 s × g0 \| BOL Isp 220 s gives 863 N s (+5.8 %), consistent wi

### `books/D2-space-systems-engineering/analysis/NUMBERS_ch14.md`

- B L15: \| 14.9 \| Capability mean Isp / blowdown-integrated \| 66.9 / 65.8 \| m/s \| C / K \| prop.yaml \| Chapter 13 series check \|
- B L18: \| 14.12 \| Remaining at ELR mean / blowdown; margin over 38 m/s \| 45.7 / 44.6; 7.7 \| m/s \| C \| — \| 66.9 − 21.2 by hand \|
- B L19: \| 14.13 \| Remaining after disposal mean / blowdown \| 11.4 / 10.3 \| m/s \| C \| — \| — \|
- B L21: \| 14.15 \| Drag multiplier where reserve is just met, mean / blowdown \| 1.51 / 1.44 \| — \| C \| — \| 1 + (45.7 − 38)/15.1 by hand \|
- B L23: \| 14.17 \| Propellant left after all deterministic lines, mean-Isp rocket equation \| 67 \| g \| C \| — \| prop.yaml blowdown figure 44 g (lower Isp late in

### `books/D2-space-systems-engineering/analysis/appA_tables.md`

- B L31: \| IF-EPS-PROP-01 \| EPS \| PROP \| E \| prop line: catbed 12 W, valves 2 W \| prop.yaml \|
- B L45: \| IF-TCS-PROP-01 \| TCS \| PROP \| T \| catbed >= 180 C before arm \| prop.yaml interlocks \|
- E L48: \| IF-STR-PROP-01 \| STR \| PROP \| M \| thruster on -X, thrust +X body \| prop.yaml \|
- B L76: \| ΔV capability (mean Isp 208 s) \| 66.9 m/s \|

### `books/D2-space-systems-engineering/analysis/ch02_dv_trace.py`

- B L4: SR-DV-001 (delta-V capability >= 64.1 m/s at mean Isp) traces to prop.yaml masses and Isp.
- B L8: 64.1 m/s from the rocket equation, inverted.
- B L57: # independent route: propellant that just meets 64.1 m/s

### `books/D2-space-systems-engineering/analysis/ch02_requirements_metrics.py`

- B L91: text: "The propulsion system shall provide a delta-V capability of at least 64.1 m/s at the mean specific impulse.",
- B L144: text: "The propulsion module shall be loaded with no less than 0.400 kg of propellant.",
- T L147: text: "The thruster specific impulse shall be no less than 196 s at end-of-life tank pressure.",

### `books/D2-space-systems-engineering/analysis/ch03_tailoring.py`

- B L192: print(f"           ullage {ull:.0f} cm3 -> end-of-blowdown pressure {prop['tank_pressure_bol_bar'] * ull / tank:.2f} bar"

### `books/D2-space-systems-engineering/analysis/ch05_interfaces.py`

- B L201: ("IF-EPS-PROP-01", "EPS", "PROP", "E", "prop line: catbed 12 W, valves 2 W", "prop.yaml"),
- B L215: ("IF-TCS-PROP-01", "TCS", "PROP", "T", "catbed >= 180 C before arm", "prop.yaml interlocks"),
- E L218: ("IF-STR-PROP-01", "STR", "PROP", "M", "thruster on -X, thrust +X body", "prop.yaml"),

### `books/D2-space-systems-engineering/analysis/ch05_results.json`

- B L169: "prop line: catbed 12 W, valves 2 W",
- B L281: "catbed >= 180 C before arm",
- T L305: "thruster on -X, thrust +X body",

### `books/D2-space-systems-engineering/analysis/ch06_change_impact.py`

- B L155: print(f"  check: S5 reproduces NUMBERS H3 (64.1 m/s req, +2.8 m/s) and H2 (41.2 %)")
- B L175: print(f"  propellant (prop.yaml blowdown model): active {pr['active']} + disposal {pr['disposal']}"

### `books/D2-space-systems-engineering/analysis/ch07_margins.py`

- B L177: cap_blow = 65.8                                 # prop.yaml: blowdown-integrated capability
- B L184: print(f"  capability: mean Isp {cap:.1f} m/s (BOL {cap_bol:.1f}, EOL {cap_eol:.1f}, blowdown {cap_blow})")
- B L187: f" blowdown {cap_blow-req_e:+.1f}")
- B L194: # propellant needed for 64.1 m/s

### `books/D2-space-systems-engineering/analysis/ch08_disposal_trade.py`

- T L59: "1600 Thermal control (tcs.yaml)": ["1610 Heaters (battery, OBC, thruster)", "1620 Radiator and coatings",
- B L61: "1700 Propulsion (prop.yaml)": ["1710 Tank and propellant", "1720 Thruster and catalyst bed",
- B L171: # delta-V view: propulsive option consumes 34.3 m/s of 66.9 m/s capability

### `books/D2-space-systems-engineering/analysis/ch08_results.json`

- T L37: "1610 Heaters (battery, OBC, thruster)",
- B L43: "1720 Thruster and catalyst bed",

### `books/D2-space-systems-engineering/analysis/ch12_readiness.py`

- E L9: 12B  TRA of the 1U green-monopropellant module: required total impulse from prop.yaml and
- T L10: comparison with the integrated monopropellant systems listed in NASA SST-SOA 2026
- T L41: "Propulsion module (1U green monoprop)": (6, 6, 7),
- T L87: # NASA SST-SOA 2026 Table 4-3, integrated monopropellant systems in about 1U (as listed; '>' = lower bound)
- T L90: ("Moog monoprop module", "green or hydrazine", 0.5, "=", 1.0, "1U", "D"),

### `books/D2-space-systems-engineering/analysis/ch12_results.json`

- T L10: "Propulsion module (1U green monoprop)": {
- T L50: "unit": "Propulsion module (1U green monoprop)",
- T L104: "name": "Moog monoprop module",
- T L105: "prop": "green or hydrazine",

### `books/D2-space-systems-engineering/analysis/ch13_verification.py`

- B L69: ("SR-DV-001",   "S",  "A",   "CDR", "closed",    "rocket equation, capability 66.9 vs 64.1 m/s"),

### `books/D2-space-systems-engineering/analysis/ch14_operations_eol.py`

- B L8: blowdown-integrated 65.8 m/s that prop.yaml quotes), consumption by the deterministic
- B L14: prop.yaml blowdown figure.
- B L98: cap_blowdown = 65.8                          # prop.yaml: integrated Isp(P) curve
- B L118: remaining_bd = cap_blowdown - used
- B L120: at_elr_bd = cap_blowdown - active
- B L136: return {"cap_mean": cap, "cap_blowdown": cap_blowdown, "active_lines": active, "drag": drag,
- B L138: "remaining_at_ELR_blowdown": at_elr_bd, "after_disposal": after_disp,
- B L139: "after_disposal_blowdown": at_elr_bd - disp,
- B L140: "reserve_margin_at_ELR": at_elr - reserve_rule, "k_break": k_break, "k_break_blowdown": k_break_bd,
- B L158: "prop_left_yaml_blowdown_kg": 0.044, "life_margin_pct": 100 * (5 - life_min) / 5,
- B L185: print(f"14B cap mean {d['cap_mean']:.1f}, blowdown {d['cap_blowdown']}; active lines {d['active_lines']:.1f}; "
- B L186: f"remaining at ELR {d['remaining_at_ELR']:.1f} (bd {d['remaining_at_ELR_blowdown']:.1f}); "
- B L187: f"reserve margin {d['reserve_margin_at_ELR']:.1f}; after disposal {d['after_disposal']:.1f} (bd {d['after_disposal_blowdown']:.1f})")
- B L189: f"k_break {d['k_break']:.2f} (bd {d['k_break_blowdown']:.2f}); reserve over disposal {d['reserve_over_disposal_pct']:.1f} %")
- B L193: f"vs prop.yaml blowdown {p['prop_left_yaml_blowdown_kg']*1000:.0f} g; lifetime margin {p['life_margin_pct']:.0f} %; "

### `books/D2-space-systems-engineering/analysis/ch14_results.json`

- B L59: "cap_blowdown": 65.8,
- B L65: "remaining_at_ELR_blowdown": 44.599999999999994,
- B L67: "after_disposal_blowdown": 10.299999999999997,
- B L70: "k_break_blowdown": 1.4370860927152314,
- B L820: "prop_left_yaml_blowdown_kg": 0.044,

### `books/D2-space-systems-engineering/analysis/ch16_lessons.py`

- T L35: ("MCO", "Ground software produced thruster impulse in lbf s; the interface specification required N s", "direct", ["Interfaces", "Verification"]),
- T L46: ("Hitomi", "Thruster control parameters uploaded after a configuration change were wrong and not checked on a simulator", "direct", ["Ops change", "Co

### `books/D2-space-systems-engineering/analysis/ch16_results.json`

- T L6: "Ground software produced thruster impulse in lbf s; the interface specification required N s",
- T L101: "Thruster control parameters uploaded after a configuration change were wrong and not checked on a simulator",

### `books/D2-space-systems-engineering/analysis/d2_extensions.yaml`

- T L20: - {name: propulsion module dry (1U green monoprop),            node: prop,       cat: [C, B]}
- T L23: # (UHF beacon and antenna, GPS receiver, magnetometer, thruster bed, fasteners, balance mass),
- B L49: isp_mean_s: 208.0      # prop.yaml comment: mean of 220 -> 196 s blowdown
- T L79: propulsion: [200, lognormal,  0.30, "1U green-monoprop module, no D1 analogue"]

### `books/D2-space-systems-engineering/analysis/review_independent_checks.py`

- B L17: # 2 propellant for 64.1 m/s by bisection
- B L21: rec("propellant for 64.1 m/s (kg)", mp, 0.383, 0.0006)

### `books/D2-space-systems-engineering/chapters/00_front_matter.md`

- E L50: One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg and a wet mass of 12.40 kg, flying a Sun-synchro

### `books/D2-space-systems-engineering/chapters/01_lifecycle.md`

- B L211: > *Inputs.* Stecklein cost factors (above). The effort to add the disposal requirement and close it at SRR: 3 person-weeks of mission analysis, propul
- B L215: > *Result.* At SRR the change costs 3 person-weeks. Found in design (Phase B or C) it costs 9 to 24 person-weeks; in build 21 to 48; in integration an
- B L217: > *Sanity check.* The difference between the two margins, 42.4 − 2.8 = 39.6 m/s, equals the disposal line multiplied by the margin factors, 34.3 × 1.0

### `books/D2-space-systems-engineering/chapters/02_requirements_traceability.md`

- B L230: > *Inputs.* SR-DV-001: the propulsion system shall provide a ΔV capability of at least 64.1 m/s at the mean specific impulse (the total required by pr
- B L238: > *Result.* Live configuration: ΔV = 208 × 9.80665 × ln(12.400/12.0) = 66.9 m/s, PASS, margin +2.8 m/s. Perturbed copy: 63.6 m/s, FAIL, margin −0.5 m/
- B L240: > *Sanity checks.* Inverting the rocket equation, the propellant that gives exactly 64.1 m/s is 0.3831 kg; 0.380 kg lies below it and 0.400 kg above, 
- B L323: \| SR-DV-001 \| ΔV ≥ 64.1 m/s at mean Isp \| A \| rocket equation (prop.yaml) \| 66.9 m/s \| PASS \|
- B L381: **2.6** Open answer. A complete set includes MR-004 (re-entry within 5 years), SR-DV-001 (≥ 64.1 m/s capability, analysis), SR-EOL-001 (< 5 years resi

### `books/D2-space-systems-engineering/chapters/03_standards_tailoring_plans.md`

- B L319: > *Finding.* The ΔV capability is 66.9 m/s (208 s mean Isp, 0.400 kg propellant, 12.0 kg dry). Under EOSAT-1's rule, 5 % Phase C margin then 10 % oper
- B L321: > *Options and analysis.* (1) Adopt EOSAT-1's rule in the SEP, and justify the smaller margin on orbit maintenance by the drag model: the maintenance 

### `books/D2-space-systems-engineering/chapters/04_mbse_open_tools.md`

- B L157: *[Source: masses from subsystems/tcs.yaml network nodes (battery and propulsion dry mass from their capacitances, as NUMBERS.md 1.2); powers from sim/
- B L326: **4.2** Write a SysML v2 requirement definition for SR-DV-001 (ΔV capability ≥ 64.1 m/s) whose subject is a propulsion part with attributes for dry ma

### `books/D2-space-systems-engineering/chapters/05_interface_management.md`

- T L166: Mars Climate Orbiter is the standard case of an interface that passed the first kind of verification by default and never received the second. NASA's 
- T L176: **Figure 5.3** — The Mars Climate Orbiter interface chain, redrawn from the facts in the Phase I report of the Mishap Investigation Board: thruster de
- B L286: **Inputs.** Dry mass 12.0 kg and propellant 0.400 kg (`prop.yaml`), so a wet mass of 12.40 kg; CDS Rev 14.1 Table 1, 6U typical maximum 12.00 kg [CDS-
- B L326: **5.6** Write an MCO-style unit check for EOSAT-1's propulsion interface. A burn at the BOL thrust of 0.33 N lasts 32 s. Compute the impulse, the numb

### `books/D2-space-systems-engineering/chapters/06_configuration_management.md`

- T L167: The sequence, as the report gives it, began with an attitude determination problem: after a manoeuvre, the star tracker's data were rejected and the i
- T L169: Read as configuration management, the report describes a CI (the safe-hold thruster parameters) that was changed:
- B L200: **Inputs.** From `prop.yaml`: dry mass 12.0 kg, propellant 0.400 kg, mean specific impulse 208 s; ΔV lines (disposal 34.3, SMA/LTAN biasing 3.0, colli
- B L235: - **ECR-005** restored compliance with SR-EOL-001 (4.2 years at solar minimum after the burn) at the cost of 39.6 m/s of required ΔV, leaving +2.8 m/s
- B L237: **Sanity check.** State S5 reproduces the baseline numbers computed independently by `00_baseline_check.py` (ΔV required 64.1 m/s, margin +2.8 m/s; po
- B L243: **Inputs.** `prop.yaml` and `aocs.yaml` give the dry mass as 12.0 kg. `tcs.yaml` splits it into thermal nodes and states in a comment that the structu
- B L249: **Sanity check.** The recovered propulsion dry mass (1.150 kg) agrees with the 1.15 kg quoted in the comment of `prop.yaml`, and the recovered battery
- B L324: **6.3** The minute records the ΔV required rising from 24.5 to 64.1 m/s, the margin falling from +42.4 to +2.8 m/s, the lifetime at solar minimum fall

### `books/D2-space-systems-engineering/chapters/07_budgets_margins.md`

- B L77: \| Propellant residual \| 2 % \| n/a \| Within the blowdown model \|
- B L100: **Inputs.** The current best estimates are the thermal-node masses of `tcs.yaml` (structure 3.20, body panels 1.49, wings 2.14, OBC 0.35, battery 0.60
- B L203: **Inputs.** From `prop.yaml`: dry mass 12.0 kg, propellant 0.400 kg, specific impulse 220 s at BOL falling to 196 s at EOL in blowdown (208 s mean); t
- B L211: **Result.** The capability is **66.9 m/s** at 208 s (70.7 m/s at the BOL specific impulse, 63.0 m/s at EOL). The EOSAT-1 rule requires **64.1 m/s**, a
- B L215: **Figure 7.3** — EOSAT-1 ΔV requirement stack under the EOSAT-1 rule (+5 % then +10 % on the total) and under ESA SRE-PA/2011.097 (+5 % on calculated 
- B L219: **Sanity check.** The EOSAT-1 requirement equals the "TOTAL REQUIRED 64.1 m/s" printed in `prop.yaml`; the BOL capability, 70.7 m/s, equals O1's numbe
- B L230: > **Design-review finding D2-DR-02.** *ΔV budget closes under the project's own rule only.* Margin +2.8 m/s (+4.3 %) under the EOSAT-1 rule; −7.2 m/s 

### `books/D2-space-systems-engineering/chapters/08_design_definition_tpm.md`

- E L35: **Inputs.** One branch per subsystem configuration file in `sim/configs/eosat1/subsystems/` (EPS, OBDH, AOCS, TT&C, TCS, propulsion, payload) plus the
- B L47: **Sanity check.** Every level-3 item that carries mass in Chapter 7's budget maps to a branch: the thermal-node masses sum by branch to the budget lin
- B L104: **Inputs.** From `prop.yaml`: natural decay from 513 km, 5.0 years at mean solar activity and 14.2 years at solar minimum, with ballistic coefficient 
- B L122: \| ΔV and propellant impact \| 0.15 \| 1 \| 5 \| 5 \| Consumes 34.3 of 66.9 m/s (51 %) and leaves +2.8 m/s vs none \|
- T L123: \| Dependence on spacecraft health at EOL \| 0.15 \| 2 \| 4 \| 5 \| Needs AOCS (180° yaw, error ≤ 2°), SoC ≥ 45 %, catalyst-bed heater, six burns vs one dep

### `books/D2-space-systems-engineering/chapters/09_technical_reviews.md`

- B L260: - *Margins* from Chapter 7 (NUMBERS H1–H3): wet mass at Phase B margins 14.95 kg against the SRR requirement SR-MASS-001 of 12.00 kg (the CDS Rev 14.1

### `books/D2-space-systems-engineering/chapters/10_risk_management.md`

- B L148: **Margins as risk buffers.** The technical margins of Chapter 7 are reserves of the same kind, held in physical units. R-02 is a threat to the ΔV marg
- B L261: **10.2** **A trigger for R-02.** Using the EOSAT-1 rule (factor 1.155 on the deterministic budget), capability 66.9 m/s and the design drag make-up of

### `books/D2-space-systems-engineering/chapters/12_readiness.md`

- T L180: \| Propulsion module (1U green monopropellant) \| 6 \| 6 \| 7 \| Catalogue class with flight history; mounting and thermal changes \|
- T L224: X-05 rates the 1U green-monopropellant module TRL 6 at SRR and PDR and TRL 7 at CDR, on the basis of a catalogue class with flight history and mountin
- B L228: **Step 2: critical technology.** The module's critical function is to deliver the mission's total impulse, at the thrust levels the burns need, from a
- E L232: The module's wet mass is 1.55 kg (1.15 kg dry plus propellant), so it must deliver 526 N s per kilogram of wet mass. The application is new in two res
- T L236: The open evidence for the class is the integrated-propulsion survey of NASA's 2026 *State-of-the-Art of Small Spacecraft Technology* report, which lis
- E L238: **Table 12.7** — Integrated monopropellant systems of about 1U in NASA SST-SOA 2026 Table 4-3 (values as listed there; ">" denotes a lower bound) comp
- T L242: \| NanoAvionics EPSS C1K \| ADN-based blend \| > 0.4 \| 1.2 \| 1.3U \| F \| 2.04 \|
- T L244: \| Moog monopropellant module \| green or hydrazine \| 0.5 \| 1.0 \| 1U \| D \| 1.63 \|
- B L246: \| EOSAT-1 module (requirement) \| LMP-103S/ADN class \| 0.82 \| 1.55 \| 1U \| — \| 1 \|
- E L256: - **TRL 6 is defensible at PDR** if the supplier's qualification of the unit demonstrates a propellant throughput and total impulse at least equal to 
- B L261: **Sanity check.** The total impulse is the rocket equation's own input: 0.400 kg at 208 s gives 816 N s, and the same propellant at beginning-of-life 

### `books/D2-space-systems-engineering/chapters/13_verification.md`

- B L128: \| SR-DV-001 \| S \| A \| CDR \| closed \| rocket equation: 66.9 against 64.1 m/s \|
- B L247: The ΔV closure shows how short such a check can be. With dry mass $m_d$ = 12.0 kg, propellant $m_p$ = 0.400 kg and mean specific impulse $I_{sp}$ = 20
- B L251: gives 66.9 m/s against the 64.1 m/s required, a margin of 2.8 m/s (4.3 % of the requirement). The script checks the logarithm against its series expan
- B L352: **13.1** Write the verification plan section for EOSAT-1's propulsion module: verification levels, stages and methods for (a) the ΔV capability, (b) t

### `books/D2-space-systems-engineering/chapters/14_operations_eol.md`

- T L146: This is the pattern of the Hitomi loss. JAXA's X-ray astronomy satellite was launched on 17 February 2016 and lost on 26 March 2016. Its investigation
- B L196: **Inputs.** From `prop.yaml`: dry mass 12.0 kg, propellant 0.400 kg, mean specific impulse 208 s, blowdown-integrated capability 65.8 m/s; the active-
- B L215: \| Capability, mean-Isp rocket equation / blowdown-integrated \| 66.9 / 65.8 m/s \|
- B L218: \| Remaining at the ELR, mean-Isp / blowdown capability \| 45.7 / 44.6 m/s \|
- B L220: \| Remaining after the disposal burn, mean-Isp / blowdown \| 11.4 / 10.3 m/s \|
- B L222: \| Drag multiplier at which the reserve rule is just met, mean-Isp / blowdown \| 1.51 / 1.44 \|
- B L224: \| Propellant left after every deterministic line, mean Isp (prop.yaml blowdown figure) \| 67 g (44 g) \|
- B L230: **Figure 14.2** — EOSAT-1's ΔV remaining over the two-year active phase against the 38 m/s disposal reserve, for the design drag case with the mean-Is
- B L238: First, the margin over the reserve is consumed by drag above the design case. This break point differs from the one Chapter 7 reports for the ΔV budge
- B L244: - **Finding.** The 38 m/s disposal reserve is met at the ELR only while the two-year average drag stays below 1.51 times the design case (1.44 times w
- B L299: - At the ELR, EOSAT-1 holds 45.7 m/s at design drag, 7.7 m/s over its 38 m/s reserve; the reserve is just met at 1.51 times design drag, 1.44 with the
- B L310: **14.3** At month 18, flight dynamics reports that EOSAT-1 has used 23.0 m/s since launch and expects to use 6.0 m/s more before the ELR. With the mea

### `books/D2-space-systems-engineering/chapters/15_tailoring_cubesats.md`

- B L217: - **Rationale in the requirement record.** The requirements justification file of ECSS-E-ST-10C Annex O (Chapter 2) is the record a new student reads 

### `books/D2-space-systems-engineering/chapters/16_lessons_failures.md`

- T L37: Mars Climate Orbiter was lost on 23 September 1999 during its Mars orbit insertion. The NASA Mishap Investigation Board found that the spacecraft's tr
- T L105: JAXA's Hitomi X-ray astronomy satellite was launched on 17 February 2016 and lost on 26 March 2016, five weeks later. JAXA's report traces a chain: th
- E L232: **16.6** A lessons-learned database entry reads: "Ensure all thruster data are in SI units." Rewrite it as a check that runs on a configuration reposi

### `books/D2-space-systems-engineering/chapters/91_appendix_a_data_pack.md`

- B L39: \| IF-EPS-PROP-01 \| EPS \| PROP \| E \| prop line: catbed 12 W, valves 2 W \| prop.yaml \|
- B L53: \| IF-TCS-PROP-01 \| TCS \| PROP \| T \| catbed >= 180 C before arm \| prop.yaml interlocks \|
- E L56: \| IF-STR-PROP-01 \| STR \| PROP \| M \| thruster on -X, thrust +X body \| prop.yaml \|
- B L86: \| ΔV capability (mean Isp 208 s) \| 66.9 m/s \|

### `books/D2-space-systems-engineering/chapters/92_appendix_b_se_trace.md`

- B L22: at least 64.1 m/s, of which at least 38 m/s shall remain reserved for disposal
- B L93: \| B-2 ΔV trace passes \| SR-DV-001; prop.yaml as configured \| capability 66.9 m/s ≥ 64.1 m/s: pass \| `analysis/ch13_verification.py` (13E); Chapter 2 \|
- B L94: \| B-3 ΔV trace fails on drift \| SR-DV-001; temporary copy with `propellant_mass_kg` = 0.38 kg \| capability 63.6 m/s < 64.1 m/s: fail, non-zero exit \| 

### `books/D2-space-systems-engineering/chapters/93_appendix_c_margins.md`

- B L73: \| C-7 EOSAT-1 ΔV, EOSAT-1 rule \| capability 66.9 m/s; 38.9 m/s calculated, 16.6 m/s maintenance \| required 64.1 m/s; margin +2.8 m/s \| `analysis/00_ba
- B L85: The tracker computes what its inputs and its policy imply. It does not decide the maturity category of an item (Chapter 7 and X-03 argue those), it do

### `books/D2-space-systems-engineering/chapters/97_appendix_g_findings.md`

- B L14: \| D2-DR-02 \| Ch 3 §3.5.3; Ch 7 §7.5.2, §7.8; Ch 14 \| The ΔV budget closes under EOSAT-1's own margin rule and fails under ESA's assessment-study rule;
- B L28: \| D2-DR-16 \| Ch 14 §14.5.2; Ch 16 \| The 38 m/s disposal reserve is met at the ELR only while two-year average drag stays below 1.51 × design (1.44 × w

### `books/D2-space-systems-engineering/figures/scripts/fig_d2_04_1_sysml.py`

- B L34: ax.text(2.6, 1.55, f"dryMass = sum of parts = {dry:.2f} kg\nwetMass = dryMass + 0.400 kg = {dry + 0.4:.2f} kg\n"

### `books/D2-space-systems-engineering/figures/scripts/fig_d2_07_3_dv.py`

- B L55: ax.axhline(d["cap_blow"], color=C["ink"], ls=":", lw=1); ax.text(2.55, d["cap_blow"] - 3.2, f"blowdown-integrated {d['cap_blow']} m/s", ha="right", fo

### `books/D2-space-systems-engineering/figures/scripts/fig_d2_14_2_dv_reserve.py`

- B L19: ax.plot(t, rbd, color="#0072B2", lw=1.0, ls="--", label=f"design drag, blowdown capability {d['cap_blowdown']:.1f} m/s")

## books/D3-space-environment (4 files; B 2, E 2, T 0)

### `books/D3-space-environment/chapters/00_front_matter.md`

- E L50: One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg (12.40 kg wet), carrying an ocean-colour imager 

### `books/D3-space-environment/chapters/06_total_ionising_dose.md`

- E L171: - **Internal units**: homogeneous boxes with the masses of `tcs.yaml` and `prop.yaml` at positions chosen to be consistent with `geometry.yaml` (image

### `books/D3-space-environment/chapters/13_geomagnetic_field_attitude.md`

- B L227: Every current loop on the spacecraft is a magnetic dipole: solar-array strings, battery cells and their wiring, harness loops, the reaction-wheel moto

### `books/D3-space-environment/chapters/14_drag_lifetime.md`

- B L289: At sustained F10.7 = 70, a five-year residual lifetime needs a perigee of 374.5 km and 38.71 m/s, 4.4 m/s more than planned. To meet four years (a 20 

## books/D4-product-assurance-reliability (20 files; B 43, E 4, T 16)

### `books/D4-product-assurance-reliability/EOSAT1_EXTENSIONS.md`

- B L62: - **Reasoning.** `prop.yaml` defines a 560 cm³ blowdown tank at 22.0 bar BOL with LMP-103S/ADN propellant but does not name the pressurant. Nitrogen i
- B L64: - **Consistency check.** Isothermal blowdown with the computed ullage reproduces `tank_pressure_eol_bar: 9.33`.

### `books/D4-product-assurance-reliability/NUMBERS.md`

- B L18: \| Propellant tank \| 560 cm³; 22.0 bar BOL; 9.33 bar EOL; 0.400 kg at 1240 kg/m³ \| `prop.yaml` \| config \|
- B L96: **Independent check.** Isothermal blowdown of the computed ullage to an empty tank, 22.0 × 237.4/560 = 9.33 bar, reproduces `prop.yaml: tank_pressure_
- B L356: \| Ullage BOL \| 237.4 \| cm³ \| [C] \| 560 − 400/1.24 \| EOL check 9.33 bar = `prop.yaml` \|
- B L359: \| Pneumatic EOL iso / adi \| 1160 / 613 \| J \| [C] \| isothermal blowdown to 9.33 bar \| both → 0 at 1 atm (limit computed 0.0) \|

### `books/D4-product-assurance-reliability/PLAN.md`

- T L409: - 8.5.2 Green monopropellant handling
- B L414: - (a) Stored energy: battery 100 Wh = 360 kJ (`eps.yaml: battery.capacity_wh`); pressurant ullage 237.4 cm³ (`prop.yaml`: 560 cm³ tank − 0.400 kg / 12
- B L421: - Fig 8.3 Stored-energy bracket for the propellant tank against pressure over the blowdown — `fig_d4_08_3_tank_energy.py`, inputs from `prop.yaml`.
- B L423: **Analysis scripts.** `analysis/08_stored_energy.py` (extends H6 over the blowdown curve; check: energy → 0 at ambient pressure, dimensional check).
- E L425: **Problems.** (1) Hazard list for EOSAT-1 ground processing. (2) Show that three inhibits in series give two-fault tolerance to inadvertent transmissi
- E L637: **Problems.** (1) Categorise five EOSAT-1 software items. (2) Write the verification matrix for the safe-mode software. (3) Design the upload-verifica
- B L762: 6. **Pressurant and propellant.** `prop.yaml` names LMP-103S/ADN but no pressurant; adopt nitrogen (X7)?

### `books/D4-product-assurance-reliability/REVIEW.md`

- B L64: - **EOSAT-1 values.** Orbit (513 km, 97.39°), masses (12.0 / 12.40 kg), battery (100 Wh, 24.0–33.6 V), bus protection levels (28.4, 26.1, 25.9, 34.0 V

### `books/D4-product-assurance-reliability/analysis/00_baseline_check.py`

- B L24: pressurant (22 bar BOL, ullage from tank volume and propellant mass).
- T L115: OUTSIDE = [("UHF beacon", "transceiver"), ("GPS receiver", "gnss"), ("propulsion module", "thruster")]

### `books/D4-product-assurance-reliability/analysis/NUMBERS_ch08.md`

- B L11: \| Ullage BOL \| 237.4 \| cm³ \| [C] \| 560 − 400/1.24 \| EOL check 9.33 bar = `prop.yaml` \|
- B L14: \| Pneumatic EOL iso / adi \| 1160 / 613 \| J \| [C] \| isothermal blowdown to 9.33 bar \| both → 0 at 1 atm (limit computed 0.0) \|

### `books/D4-product-assurance-reliability/analysis/ch01_pa_plan.py`

- T L7: erroneous thruster-parameter upload (28 Feb 2016) to the loss (26 Mar 2016); wheel momentum

### `books/D4-product-assurance-reliability/analysis/ch05_fmeca.py`

- B L211: dict(id="PROP-01", item="Propellant feed (latch valves)", mode="External leak", cause="Seat or seal degradation",
- T L213: sev=3, prob=("fit", FIT["thruster"], 0.25),
- B L214: det=[("s12", 0x0B01)],
- B L215: comp="Series latch valves A and B", spf=False),
- B L219: det=[("s12", 0x0B01)],

### `books/D4-product-assurance-reliability/analysis/ch08_safety.py`

- B L6: isothermal blowdown to the configured EOL pressure (extends NUMBERS.md H6)
- B L92: "Propulsion": dict(hw=["dep switch 1", "dep switch 2", "prop line default OFF", "latch valve A", "latch valve B"],

### `books/D4-product-assurance-reliability/chapters/00_front_matter.md`

- E L56: One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg and a wet mass of 12.40 kg, flying a Sun-synchro

### `books/D4-product-assurance-reliability/chapters/01_what_pa_is_for.md`

- T L37: The report describes the loss as a chain of mechanisms. First, the star tracker repeatedly dropped from tracking into acquisition mode; after a filter
- T L45: - **Parameter control.** The thruster parameters were changed outside the approved operational plan, by oral instruction, and neither the support comp
- T L185: 2. **Four-eye release.** No procedure, parameter table or software image is released for flight use without a second signature from someone outside it
- B L226: \| Propulsion \| 560 cm³ blowdown tank, LMP-103S/ADN 0.400 kg at 22.0 bar BOL; catalyst-bed thruster; latch valves \| Single; outside the mission-success
- T L274: **1.3** For Hitomi, list which PA activity in Chapters 5, 14 and 15 of this book would have caught each of the four mechanisms described in the JAXA r
- T L292: **1.3** Mechanism 1 (attitude estimate): FMECA and HSIA of the attitude chain (Chapter 5). Mechanism 2 (no sun-based safe-hold trigger, unloading fail

### `books/D4-product-assurance-reliability/chapters/02_reliability_functions.md`

- T L269: \| thruster \| 2000 \| 500 000 \| 57.0 \| 0.9488 \| none \| 0.9488 \|

### `books/D4-product-assurance-reliability/chapters/05_fmeca.md`

- B L252: \| PROP-01 \| Latch valves: external leak \| 3 \| 1.31e-2 \| 3 \| 2 \| 6 \| C \| \|

### `books/D4-product-assurance-reliability/chapters/08_safety.md`

- E L39: **Identification** starts from the energy sources and hazardous materials on board, because almost every hazard is an uncontrolled release of one of t
- B L119: EOSAT-1's blowdown tank has a volume of 560 cm³, holds 0.400 kg of LMP-103S (ADN-based) propellant at 1240 kg/m³, and is pressurised to 22.0 bar at th
- B L123: so $p_0 V_0 = 522.3$ J, and the pneumatic energy at the beginning of life lies between 764 J (adiabatic) and 1608 J (isothermal). With helium ($\gamma
- B L127: **Figure 8.2** — Pneumatic energy that EOSAT-1's tank would release on expansion to 1 atm, against tank pressure over an isothermal blowdown from 22.0
- T L133: ### 8.5.2 Green monopropellant handling
- B L135: LMP-103S is an ammonium dinitramide (ADN) blend used in monopropellant thrusters with a heated catalyst bed. Its hazard report treats it as a toxic an
- B L158: \| HZ-04 \| Propellant leak (LMP-103S) \| Loading, storage \| Exposure of personnel; contamination \| Critical \| Series latch valves; leak test; protective
- B L159: \| HZ-05 \| Inadvertent thruster firing \| Dispenser, first hour \| Damage to launch vehicle or other payloads \| Catastrophic \| Battery-to-bus chain; `pro
- T L162: \| HZ-08 \| Catalyst-bed heater (>180 °C) \| Ground test \| Burns; ignition of nearby material \| Critical \| `prop` line off by default; test procedure; te
- B L186: \| Propulsion \| deployment switch 1; deployment switch 2; `prop` line switch; latch valve A; latch valve B \| 5 \| arm code within 300 s; phase ≥ 6 inter
- B L205: \| Tank volume, ullage, pressure \| 560 cm³; 237.4 cm³ at BOL; 22.0 bar BOL, 9.33 bar EOL \| `prop.yaml`; ullage computed \|
- B L207: \| Pneumatic energy at EOL \| 613 J (adiabatic) to 1160 J (isothermal) \| isothermal blowdown \|
- B L216: 1. **System description.** 6U Earth-observation CubeSat, 12.40 kg wet (above the CDS 6U figure of 12.00 kg; the series baseline carries it as a waiver
- B L229: - EOSAT-1 stores 360 kJ in its battery and 764 to 1608 J in its tank at the beginning of life; the battery dominates by a factor of 224. The ullage co
- B L242: **8.5** Write the hazard report for EOSAT-1's LMP-103S propellant during loading, with all the fields of Section 8.2.3, including the propagation time

### `books/D4-product-assurance-reliability/chapters/13_workmanship.md`

- B L275: \| Propulsion line \| 14.0 W (catbed 12 W + valves 2 W) \| `simulation.yaml: eps.line_power_w.prop` \|

### `books/D4-product-assurance-reliability/chapters/14_software_pa.md`

- T L15: 5. Treat on-board parameter tables, FDIR thresholds and procedures as configurable software, and design an upload verification chain that would have s
- T L42: The loss of the Japanese X-ray observatory Hitomi (ASTRO-H) in March 2016 is the standard case. JAXA's investigation describes three anomaly mechanism
- T L44: The parameter story is the one for this chapter. After the extensible optical bench was deployed, the thruster control parameters had to be changed to
- T L229: - **S19 propulsion rules 8001–8006.** They abort a burn on attitude error, tank pressure, catalyst-bed over-temperature or low state of charge, isolat

### `books/D4-product-assurance-reliability/chapters/15_nonconformances_records.md`

- B L277: \| PROP-01 \| Latch valves: external leak \| CN ≥ 6 \| Leak test (with S5) \| QR \|

### `books/D4-product-assurance-reliability/chapters/92_appendix_b_fmeca_cil.md`

- B L49: \| PROP-01 \| Propellant feed (latch valves) \| External leak \| 3 \| 1.31e-02 \| 3 \| 6 \| Y \| — \| S12 0x0B01 \| Series latch valves A and B \|
- B L50: \| PROP-02 \| Propellant tank \| Rupture \| 1 \| 1.00e-06 \| 1 \| 4 \| Y \| — \| S12 0x0B01 \| Design for minimum risk; proof test \|
- B L79: \| PROP-01 \| Propellant feed (latch valves) \| CN >= 6 \| leak test (with S5) \| QR \|

### `books/D4-product-assurance-reliability/figures/scripts/fig_d4_08_2_tank_energy.py`

- B L2: """Figure 8.2 -- pneumatic stored energy of the EOSAT-1 tank over the blowdown."""
- B L38: for p, lab in ((22.0, "BOL 22.0 bar"), (9.33, "EOL 9.33 bar")):
- B L40: ax.set_xlabel("Tank pressure (bar), isothermal blowdown"); ax.set_ylabel("Energy released to 1 atm (J)")

### `books/D4-product-assurance-reliability/figures/scripts/fig_d4_08_3_inhibits.py`

- B L50: (1.4, "prop (default OFF)", "line switch", "latch valve A, latch valve B,\narm code within 300 s")]

## books/L1-space-law-licensing-export (27 files; B 30, E 22, T 49)

### `books/L1-space-law-licensing-export/CHANGES.md`

- E L119: Results: EOSAT-1 would be ECCN 9A515.a.5 if US-origin (aperture 16.7× below 0.50 m, 11.7× below 0.35 m; VNIR, 4 bands; geolocation ≥35.8 m CE90 vs 5 m
- E L159: - **L1-DR-13** — The EOSAT-1 baseline contains no casualty expectation, required by RSSSA Schedule 1 item 12 and ISED's debris decision; the screening

### `books/L1-space-law-licensing-export/NUMBERS.md`

- T L107: \| ECCN 9A515.h thruster limit \| ≤667.23 N (150 lbf) vacuum thrust \| US-EAR \| eCFR 22 Oct 2026 \|
- B L301: \| Thrust ratio 2 022; total impulse 816 N·s; impulse ratio 1 031 \| — \| C \| 0.33 N; 0.4 kg × 208 s × g0 \| 667.23 N = 150.00 lbf (unit check) \|
- B L302: \| Acceleration 0.0266 m/s² = 0.00271 g; ratio to 0.1 g = 37 \| — \| C \| 0.33 N / 12.40 kg \| — \|
- T L351: \| Counted fragments (pieces) \| 6 \| – \| C \| battery cans 4, lens 1, Ti thruster body 1; wheels, star-tracker optics, fasteners < 15 J \| per-fragment en
- B L395: Script: `analysis/ch12_debris.py` (run 2026-12-01; output `analysis/ch12_debris.json`). It reproduces NUMBERS.md H4 (asserts agreement to 0.011) befor
- B L411: \| Propellant 390 km at Isp 205 / 196 s \| 0.207 / 0.217 \| kg \| C \| rocket eq. from 12.255 kg \| prop.yaml 0.211 kg blowdown-integrated lies between \|
- T L428: \| Product of the five non-thruster blocks \| 0.8908 \| — \| C \| — \| < 0.90 so thruster alone cannot reach 0.90 \|
- T L429: \| P_disposal with two thrusters \| 0.8894 \| — \| C \| parallel 0.96 \| — \|

### `books/L1-space-law-licensing-export/PLAN.md`

- B L568: 1. *Classifying EOSAT-1.* Inputs: `mission.yaml` bands 443–865 nm (VNIR only); E-1 aperture 30 mm; `prop.yaml` thrust 0.33 N; reference parts and thei
- T L575: 1. Classify five components (GNSS receiver, star tracker, rad-hard FPGA, S-band transceiver, cold-gas thruster) under ECL and CCL with reasons.
- B L716: **EOSAT-1 worked example.** *The debris plan.* Inputs: `prop.yaml` (B = 77.9 kg/m², 0.400 kg propellant, Isp 220–196 s), altitude 513 km, disposal per
- T L724: 4. Assess disposal reliability for a single-thruster system from a given component reliability.
- T L803: \| S5 *Orbit Determination, Control and Propulsion* \| Disposal Δv and lifetime methods \| Five-year rule and D15 (propulsion above 600 km) as design inp

### `books/L1-space-law-licensing-export/REVIEW.md`

- B L75: - **EOSAT-1 values** checked against `sim/configs/eosat1/` (orbit, ttc, payload, prop) and the series baseline: 513 km, 97.39°, TLE n = 15.24 rev/day,

### `books/L1-space-law-licensing-export/SOURCES.md`

- T L69: 43. **US-EAR** — US Department of Commerce, BIS, *Export Administration Regulations*, 15 CFR Parts 730–774 (eCFR, current to 22 October 2026). https:/

### `books/L1-space-law-licensing-export/analysis/CHANGES_ch08.md`

- E L7: Results: EOSAT-1 would be ECCN 9A515.a.5 if US-origin (aperture 16.7× below 0.50 m, 11.7× below 0.35 m; VNIR, 4 bands; geolocation ≥35.8 m CE90 vs 5 m

### `books/L1-space-law-licensing-export/analysis/CHANGES_ch10.md`

- E L13: - **L1-DR-10** — The EOSAT-1 baseline contains no casualty expectation, required by RSSSA Schedule 1 item 12 and ISED's debris decision; the screening

### `books/L1-space-law-licensing-export/analysis/NUMBERS_ch08.md`

- B L13: \| Thrust ratio 2 022; total impulse 816 N·s; impulse ratio 1 031 \| — \| C \| 0.33 N; 0.4 kg × 208 s × g0 \| 667.23 N = 150.00 lbf (unit check) \|
- B L14: \| Acceleration 0.0266 m/s² = 0.00271 g; ratio to 0.1 g = 37 \| — \| C \| 0.33 N / 12.40 kg \| — \|

### `books/L1-space-law-licensing-export/analysis/NUMBERS_ch10.md`

- T L7: \| Counted fragments (pieces) \| 6 \| – \| C \| battery cans 4, lens 1, Ti thruster body 1; wheels, star-tracker optics, fasteners < 15 J \| per-fragment en

### `books/L1-space-law-licensing-export/analysis/NUMBERS_ch12.md`

- B L3: Script: `analysis/ch12_debris.py` (run 2026-12-01; output `analysis/ch12_debris.json`). It reproduces NUMBERS.md H4 (asserts agreement to 0.011) befor
- B L19: \| Propellant 390 km at Isp 205 / 196 s \| 0.207 / 0.217 \| kg \| C \| rocket eq. from 12.255 kg \| prop.yaml 0.211 kg blowdown-integrated lies between \|
- T L36: \| Product of the five non-thruster blocks \| 0.8908 \| — \| C \| — \| < 0.90 so thruster alone cannot reach 0.90 \|
- T L37: \| P_disposal with two thrusters \| 0.8894 \| — \| C \| parallel 0.96 \| — \|

### `books/L1-space-law-licensing-export/analysis/ch08_export.py`

- T L13: C8.4  Thruster and propulsion against XV(e)(12) / 9A515.h (667.23 N), the MT total-impulse
- T L107: # ------------------------------------------------------------- C8.4 thruster

### `books/L1-space-law-licensing-export/analysis/ch10_insurance_mpl.json`

- T L26: "name": "titanium thruster and valve body",
- T L91: "component": "titanium thruster and valve body",

### `books/L1-space-law-licensing-export/analysis/ch12_debris.json`

- B L826: "block": "Thruster, flow-control valve and catalyst bed",
- T L836: "thruster_R_needed_for_0p90": 1.0103,
- T L839: "P_disposal_two_thrusters": 0.8894,
- T L865: "name": "titanium thruster and valve body",

### `books/L1-space-law-licensing-export/analysis/ch12_debris.py`

- B L311: "Thruster, flow-control valve and catalyst bed": ("series", 0.96, 1),
- T L320: # what single-string thruster reliability brings P to 0.90, others fixed
- T L323: d7["thruster_R_needed_for_0p90"] = round(0.90 / others, 4)   # > 1 means unreachable by the thruster alone
- T L324: # sensitivity: same blocks, AOCS and thruster at 0.90
- T L327: # redundant thruster branch (two thrusters in parallel)
- T L328: d7["P_disposal_two_thrusters"] = round(rel / 0.96 * (1 - 0.04 ** 2), 4)
- T L342: {"name": "titanium thruster and valve body", "mass_kg": 0.10, "quantity": 1},

### `books/L1-space-law-licensing-export/analysis/review_independent_checks.py`

- T L205: # 17  Thruster threshold and total impulse

### `books/L1-space-law-licensing-export/chapters/00_front_matter.md`

- E L50: One spacecraft carries the book, as it carries every volume of the series. EOSAT-1 is a 6U Earth-observation CubeSat of 12.0 kg dry and 12.40 kg wet, 

### `books/L1-space-law-licensing-export/chapters/01_regulation_engineering_input.md`

- E L126: \| Propulsion \| Active propulsion, with redundancy, for all spacecraft at and above 400 km \| Propulsion capable of collision avoidance and de-orbit onl
- T L364: **1.3** 474 days (header date) or 557 days (metadata date). For a 6U at 550 km without propulsion: propulsion (proposed for all satellites at and abov

### `books/L1-space-law-licensing-export/chapters/05_filing_licensing_space_station.md`

- B L285: \| 5.1.6 Technical plan \| Orbit (Table 5.2); 6U, smallest dimension above 10 cm; collision-avoidance capability (thruster, 0.33 N); collision probabili

### `books/L1-space-law-licensing-export/chapters/08_export_control.md`

- T L25: A modern small Earth-observation satellite contains, in miniature, the functions of a reconnaissance satellite: an imager, a pointing system, a propul
- T L88: 4. most of ECL Group 6 (s. 5). The items kept include propellant substances, with no quantity or performance condition: hydrazine above 70 % (6-4.C.2.
- E L90: The reading of 5504.2.a.ii is the key point for a satellite team. A spacecraft, bus, payload or ground station is not a controlled good by virtue of 5
- T L122: A note to paragraph (a) states that spacecraft not identified there are subject to the EAR under ECCNs 9A004 and 9A515. Paragraph (b) covers ground co
- T L136: - **9A515.h** spacecraft thrusters using mono- or bipropellants with vacuum thrust of 667.23 N (150 lbf) or less.
- B L190: - Propulsion: one iodine electric thruster, its propellant stored as a solid and fed as a vapour, with no liquid feed system (S5, `prop.yaml`). This b
- T L215: \| Electric thruster thrust and specific impulse \| [PROP-BASELINE: thrust, Isp] \| > 300 mN **and** > 1 500 s (XV(e)(11)(iv)) \| [PROP-BASELINE: thrust r
- T L216: \| Electric thruster input power \| [PROP-BASELINE: power] \| > 15 kW (XV(e)(11)(iv)) \| [PROP-BASELINE: power ratio] \| Not XV(e)(11) \|
- T L222: *[Source: `analysis/ch08_export.py` (C8.1–C8.4); thresholds from US-ITAR §121.1 (Category XV(e)(4), (e)(11)(iv)) and Supp. No. 1 to Part 126, US-EAR E
- E L224: **Classification, US-origin view.** EOSAT-1 has none of the XV(a) capabilities, so it is not an ITAR spacecraft. Its imager's aperture and spectral ra
- E L226: **Classification, Canadian export view.** EOSAT-1 is a "spacecraft" under 1-9.A.4.b and therefore also 5504.2.a.ii. Its on-board computer and attitude
- B L228: **The earlier monopropellant design: how a design crosses the line.** Until 4 December 2026 the series baselined a 0.33 N monopropellant thruster fed 
- T L231: - the propellant is ADN-based, 6-4.C.4.b.2, which s. 5 keeps; the Group 6 note on CAS numbers says a mixture containing a listed chemical may carry an
- T L234: A laboratory that built or held the module would therefore have needed CGP registration on the plain reading, and every student, visitor and partner w
- T L236: *[Source: CA-DPA-SCHED ss. 4(2)(a), 5; GAC-ECL-GUIDE-26 items 1-9.A.5, 1-9.A.6.f, 6-3.A.8, 6-4.C.2, 6-4.C.4 and the Group 6 note on CAS numbers; `anal
- E L238: **Sanity check.** The result is what one would expect from the structure of the lists: the ITAR keeps the high-end capabilities (large apertures, fine
- B L246: **L1-DR-21: the monopropellant module would have been a controlled good.** *Finding (4 December 2026).* EOSAT-1's earlier propulsion, LMP-103S in a bl
- T L310: Export controls require authorisation for transfers of listed goods and technology across borders and to foreign persons, by any means. Canada impleme
- E L314: EOSAT-1, with a 30 mm aperture, four VNIR bands, geolocation no better than 35.8 m CE90 and an iodine electric thruster, would be 9A515.a.5 if it were
- T L320: **8.1** Classify five components under the ECL and, if US-origin, under the USML or CCL, giving the entry and the deciding parameter: (a) a spaceborne
- E L328: **8.5** Design the classification record for a project bill of materials: list the fields, explain why each is needed, and fill one row for EOSAT-1's 
- T L338: **8.1** (a) ECL 1-7.A.5 does not apply (no government decryption, no adaptive antenna); as a component specially designed for a spacecraft on-board sy
- B L346: **8.5** Fields: item, part number and revision, maker, country of origin, specification reference and date, candidate entries checked, parameters comp

### `books/L1-space-law-licensing-export/chapters/09_launch_licensing_national_regimes.md`

- B L262: \| Payload description \| Name, function, dimensions (0.100 × 0.226 × 0.366 m), wet mass 12.40 kg, composition, hazardous materials (LMP-103S/ADN propel
- B L284: - wet mass 12.40 kg (`prop.yaml`: 12.0 kg dry plus 0.400 kg propellant);
- B L285: - altitude 513 km (`mission.yaml`), single-thruster propulsion with 66.9 m/s capability (`prop.yaml`);

### `books/L1-space-law-licensing-export/chapters/10_liability_insurance.md`

- E L155: - **Fragment list.** L2 owns EOSAT-1's survivability analysis and has not yet published it (E-6). This example uses the screening component list of Ch
- T L172: \| Thruster and valve body \| titanium \| 1 \| 0.100 \| 0.000799 \| 100.3 \| yes \| 0.3947 \|
- E L214: **Finding.** EOSAT-1's baseline contains no casualty expectation. RSSSA Schedule 1 item 12 asks for the probability of casualty in the disposal plan [
- E L216: **Options.** (1) Wait for L2's analysis (E-6), keeping the screening value as a placeholder marked "estimate" in every filing draft. (2) Run NASA's DA

### `books/L1-space-law-licensing-export/chapters/11_university_compliance.md`

- E L78: EOSAT-1, on Chapter 8's reasoning, contains no USML item: its spacecraft would be ECCN 9A515.a.5 if it were US-origin, and its iodine electric thruste
- E L84: The Controlled Goods Program, run by Public Services and Procurement Canada, requires anyone who examines, possesses or transfers controlled goods in 
- E L300: **11.2** Screen three drafts against the General Technology Note: (a) a conference paper describing EOSAT-1's attitude-control algorithm, derived enti

### `books/L1-space-law-licensing-export/chapters/12_debris_licence_condition.md`

- T L83: \| D16 \| Redundant propulsion not required \| — \| — \| Single thruster, two feed branches \|
- B L92: **D10 and the condition text.** D10 asks licensees to "de-orbit" within five years. The condition of licence that implements it, N2 section 15, says t
- T L94: **D11 and the meaning of "probability of successful disposal".** The decision asks for a number per satellite. It is the probability that, at the end 
- E L96: **D16 and how a decision moves from its consultation.** The consultation SMSE-013-24 proposed redundant propulsion for satellites above 400 km [ISED-S
- B L125: \| (f) \| Hazardous materials and dangerous goods on board at end of mission, and the amount reaching the surface \| Propellant residue below 5 g (NOM-01
- B L197: *Inputs.* Altitude 513 km (orbit.yaml), μ = 398 600.4418 km³/s² and $R_E$ = 6 378.137 km (the values of prop.yaml's derivation); $B$ = 77.9 kg/m², dis
- B L215: \| Disposal propellant at Isp 205 / 196 s \| 0.207 / 0.217 kg \| 0.211 kg (blowdown-integrated) \|
- B L224: *Reading.* Natural decay meets the IADC guideline but not the five-year rule. One disposal campaign of 34.32 m/s, a little over half of the 66.9 m/s c
- B L236: D11 asks for at least a 90 % probability of successful disposal, per satellite. The number is the probability that every function the disposal needs w
- B L251: \| Thruster, valve, catalyst bed \| series \| 0.96 \| 0.96 \|
- E L254: *[Source: analysis/ch12_debris.py D7; block structure from prop.yaml (two latch-valve branches, one thruster) and ttc.yaml; unit values are assumption
- E L256: With these values the probability is 0.8552, below the 0.90 the decision asks for. The other five blocks alone multiply to 0.8908, so no improvement o
- B L283: D8 asks for a description of how the operator will assess conjunctions and carry out avoidance during operations and de-orbit, with action thresholds,
- E L301: L2, *Space Sustainability*, owns EOSAT-1's re-entry survivability analysis (EOSAT1_EXTENSIONS E-6). Until it exists, a screening estimate shows the sh
- T L390: 4. **Disposal reliability.** Using Table 12.5, compute the probability of successful disposal if a second thruster is added in parallel. Then find the
- T L398: 8. **A short campaign.** The disposal campaign ends after 30 m/s because the catalyst-bed heater fails. Find the perigee reached and the residual life
- T L404: 3. Key steps: register before L-60 days; upload ephemerides within one pass of each orbit determination and before and after each burn; respond to any
- T L405: 4. 0.8894 with two thrusters. For 0.90 with one thruster, the attitude-control block needs R = 0.90 × 0.95 / 0.8552 = 0.9998, which is not credible fo

### `books/L1-space-law-licensing-export/chapters/14_eosat1_compliance_case.md`

- T L174: \| Design change (blocks an authorisation; no operational fix) \| L1-DR-03 Article 21 PFD; L1-DR-05 beacon service; L1-DR-06 beacon on at boot; L1-DR-07

### `books/L1-space-law-licensing-export/chapters/93_appendix_c_computation_reference.md`

- T L21: \| `ch08_export.py` \| Imager, thruster and parts against the USML, CCL and ECL thresholds \| 8 \| `ch08_export.json` \|

### `books/L1-space-law-licensing-export/chapters/96_appendix_f_design_review_findings.md`

- B L29: \| L1-DR-21 \| The earlier monopropellant module (LMP-103S, diaphragm tank) would have been a controlled good (Ch 8) \| DPA schedule s. 4(2)(a): ECL 1-9.

### `books/L1-space-law-licensing-export/figures/scripts/fig_L1_08_2_classification_tree.py`

- T L88: box(ax, 2.6, 2.9, 4.4, 1.0, "Parts: USML XV(e) thresholds first (optics > 0.50 m,\nFPA peak > 900 nm, mechanical cryocooler, geolocation\n<= 5 m CE90,

## books/L2-space-sustainability (55 files; B 176, E 2, T 10)

### `books/L2-space-sustainability/CHANGES.md`

- B L31: 1.46/4.17 yr, capability 66.9 m/s, disposal propellant 0.207–0.217 kg, drag make-up
- B L129: of design-case drag make-up (7.56 m/s, H5) and prop.yaml's own 5 % + 10 % margins: 72.8 m/s required vs 66.9 m/s
- B L130: capability (−5.9 m/s; −7.0 m/s against the 65.8 m/s blowdown-integrated value). Closes only if the third year's
- B L160: - Script `analysis/ch07_passivation.py` (new). Checks: EOL pressure from isothermal blowdown; pV invariance; dimensional; sensitivity route for the de
- B L163: - Design-review findings: **L2-DR-71 (provisional)** transmitters' power-on state after reset undefined while arrays may re-energise the bus every sun
- B L175: - Design-review finding **L2-DR-81 (provisional)**: demise case rests on assumed masses/materials (X-3 to X-5, X-ch8-1 to X-ch8-3); flywheels survive 

### `books/L2-space-sustainability/EOSAT1_EXTENSIONS.md`

- B L42: - **Proposed value.** Aluminium-alloy tank of 560 cm³ (prop.yaml `tank_volume_cm3`), about
- B L48: - **Source.** To be replaced by the published datasheet of a real 1U ADN/LMP-103S module
- B L51: - **Consistency.** Volume and pressure from prop.yaml (22 bar BOL); mass inside the stated
- B L125: residual pressurant 9.33 bar, battery 100 Wh with no disconnect, active phase 2 years, the

### `books/L2-space-sustainability/NUMBERS.md`

- B L20: \| Propellant at BOL \| 0.400 kg \| [C] \| prop.yaml `propellant_mass_kg` \|
- B L46: \| H4c \| Disposal propellant \| **0.207–0.217** \| kg \| `H4.disposal_propellant_kg_isp205/196` \| Rocket equation from 12.255 kg (after 0.145 kg active-ph
- B L272: \| Masses \| 12.0 kg dry, 0.400 kg propellant, 0.145 kg active-phase use \| [C] \| prop.yaml \|
- B L274: \| Thrust \| 0.33 N at 22 bar, ∝ p; 0.14 N at 9.33 bar; 0.15–0.22 N during disposal \| [C] \| prop.yaml; NOM-014 \|
- B L302: \| 6-18 \| One-year extension cost incl. 5 % + 10 % margins; margin after \| 8.73; −5.93 (mean Isp), −7.03 (blowdown) \| m/s \| `extension_*`, `margin_afte
- B L324: \| Tank volume; BOL pressure; EOL pressure \| 560 cm³; 22.0 bar; 9.33 bar \| [C] \| prop.yaml \|
- B L325: \| Propellant load; density \| 0.400 kg; 1 240 kg/m³ (ullage 237.4 cm³) \| [C] \| prop.yaml \|
- B L344: \| pV at BOL / EOL \| 522.3 / 522.5 \| J \| `pressurant.*.pV_J` \| invariance of isothermal blowdown; dimensional: bar·cm³ = 0.1 J \|
- B L347: \| EOL pressure check \| 9.33 \| bar \| `check_isothermal_blowdown_p_eol_bar` \| = prop.yaml \|
- B L389: \| Tank \| Al, 0.18 kg, 560 cm³ sphere \| [A]/[C] \| X-3; prop.yaml \|
- B L442: \| Catbed preheat \| 20 min \| [C] \| prop.yaml \|
- B L776: \| Three-year budget; shortfall; years that close \| 72.8 m/s; 5.9 m/s; 2.32 yr \| design_life_check \| 2-yr case reproduces prop.yaml's 64.1 m/s; Chapter

### `books/L2-space-sustainability/PLAN.md`

- B L136: `inclination_deg` 97.39; prop.yaml masses 12.0/0.400 kg, Isp 220/196 s; geometry.yaml bus
- B L341: - WE 4.2 *EOSAT-1 compliance matrix.* Inputs: H1, H3, X-6, residual pressurant 9.33 bar
- B L467: - WE 6.3 *Disposal share of the budget.* Inputs: prop.yaml Isp, masses, 64.1 m/s required.
- B L533: - WE 7.1 *EOSAT-1 stored energy.* Inputs: residual pressurant 9.33 bar in 560 cm³
- B L537: battery energy. Check: compare each with the energy of the LMP-103S residue.
- B L551: 1. Compute the stored energy of the pressurant at BOL (22 bar) and at depletion (9.33 bar).
- B L657: 0.33 N, mass 12.4 kg; contact gaps from `pass_gap_analysis.py` (median 33 min, max 79 min,
- B L846: 6. Discuss LMP-103S vs hydrazine in an LCA (handling, toxicity categories) without numbers you
- B L1023: \| S5 *Orbit Determination, Control and Propulsion* \| Δv budget, blowdown model, burn planning \| Disposal-sizing method and T1 (shared); passivation of
- T L1050: real 1U ADN propulsion module and wheel whose public datasheets give the materials?

### `books/L2-space-sustainability/REVIEW.md`

- B L90: (orbit.yaml, mission.yaml), dry mass 12.0 kg, blowdown 22.0 → 9.33 bar and 0.33 → 0.14 N (prop.yaml),

### `books/L2-space-sustainability/SOURCES.md`

- B L518: public datasheets of a 1U ADN/LMP-103S propulsion module and of the drag sails in SSTSOA2026;

### `books/L2-space-sustainability/TOOLS.md`

- B L16: \| Blowdown propulsion model: thrust, Isp(P), `dv_remaining`, arm interlocks, burn aborts \| `sim/packages/smo-simulator/src/smo_simulator/models/prop_b

### `books/L2-space-sustainability/analysis/00_baseline_check.out.json`

- B L63: "config_values": "66.9 m/s capability; 0.211 kg disposal propellant; 38 m/s reserve"

### `books/L2-space-sustainability/analysis/00_baseline_check.out.txt`

- B L43: config_values: 66.9 m/s capability; 0.211 kg disposal propellant; 38 m/s reserve

### `books/L2-space-sustainability/analysis/00_baseline_check.py`

- B L227: "config_values": "66.9 m/s capability; 0.211 kg disposal propellant; 38 m/s reserve",

### `books/L2-space-sustainability/analysis/CHANGES_ch04.md`

- B L22: of design-case drag make-up (7.56 m/s, H5) and prop.yaml's own 5 % + 10 % margins: 72.8 m/s required vs 66.9 m/s
- B L23: capability (−5.9 m/s; −7.0 m/s against the 65.8 m/s blowdown-integrated value). Closes only if the third year's

### `books/L2-space-sustainability/analysis/CHANGES_ch07.md`

- B L5: - Script `analysis/ch07_passivation.py` (new). Checks: EOL pressure from isothermal blowdown; pV invariance; dimensional; sensitivity route for the de
- B L8: - Design-review findings: **L2-DR-71 (provisional)** transmitters' power-on state after reset undefined while arrays may re-energise the bus every sun

### `books/L2-space-sustainability/analysis/CHANGES_ch08.md`

- B L9: - Design-review finding **L2-DR-81 (provisional)**: demise case rests on assumed masses/materials (X-3 to X-5, X-ch8-1 to X-ch8-3); flywheels survive 

### `books/L2-space-sustainability/analysis/NUMBERS_ch06.md`

- B L12: \| Masses \| 12.0 kg dry, 0.400 kg propellant, 0.145 kg active-phase use \| [C] \| prop.yaml \|
- B L14: \| Thrust \| 0.33 N at 22 bar, ∝ p; 0.14 N at 9.33 bar; 0.15–0.22 N during disposal \| [C] \| prop.yaml; NOM-014 \|
- B L42: \| 6-18 \| One-year extension cost incl. 5 % + 10 % margins; margin after \| 8.73; −5.93 (mean Isp), −7.03 (blowdown) \| m/s \| `extension_*`, `margin_afte

### `books/L2-space-sustainability/analysis/NUMBERS_ch07.md`

- B L9: \| Tank volume; BOL pressure; EOL pressure \| 560 cm³; 22.0 bar; 9.33 bar \| [C] \| prop.yaml \|
- B L10: \| Propellant load; density \| 0.400 kg; 1 240 kg/m³ (ullage 237.4 cm³) \| [C] \| prop.yaml \|
- B L29: \| pV at BOL / EOL \| 522.3 / 522.5 \| J \| `pressurant.*.pV_J` \| invariance of isothermal blowdown; dimensional: bar·cm³ = 0.1 J \|
- B L32: \| EOL pressure check \| 9.33 \| bar \| `check_isothermal_blowdown_p_eol_bar` \| = prop.yaml \|

### `books/L2-space-sustainability/analysis/NUMBERS_ch08.md`

- B L18: \| Tank \| Al, 0.18 kg, 560 cm³ sphere \| [A]/[C] \| X-3; prop.yaml \|

### `books/L2-space-sustainability/analysis/NUMBERS_ch09.md`

- B L17: \| Catbed preheat \| 20 min \| [C] \| prop.yaml \|

### `books/L2-space-sustainability/analysis/NUMBERS_ch15.md`

- B L30: \| Three-year budget; shortfall; years that close \| 72.8 m/s; 5.9 m/s; 2.32 yr \| design_life_check \| 2-yr case reproduces prop.yaml's 64.1 m/s; Chapter

### `books/L2-space-sustainability/analysis/appA_datasheet.out.json`

- B L51: "value": "LMP-103S/ADN",
- B L104: "quantity": "Tank pressure at end of blowdown",

### `books/L2-space-sustainability/analysis/appA_datasheet.out.md`

- B L10: \| Propulsion \| Propellant \| LMP-103S/ADN \| — \| `subsystems/prop.yaml` \| `propellant` \| 7, 12 \|
- B L16: \| Propulsion \| Tank pressure at end of blowdown \| 9.33 \| bar \| `subsystems/prop.yaml` \| `tank_pressure_eol_bar` \| 4, 7 \|

### `books/L2-space-sustainability/analysis/appA_datasheet.py`

- B L49: ("Propulsion", "Tank pressure at end of blowdown", "subsystems/prop.yaml", "tank_pressure_eol_bar", "bar", "4, 7"),

### `books/L2-space-sustainability/analysis/ch01_datasheet.out.json`

- B L40: "propellant": "LMP-103S/ADN",
- B L88: "config_values": "66.9 m/s capability; 0.211 kg disposal propellant; 38 m/s reserve"

### `books/L2-space-sustainability/analysis/ch01_datasheet.out.txt`

- B L40: "propellant": "LMP-103S/ADN",
- B L88: "config_values": "66.9 m/s capability; 0.211 kg disposal propellant; 38 m/s reserve"

### `books/L2-space-sustainability/analysis/ch04_rules_matrix.out.json`

- B L72: "capability_blowdown_integrated": 65.8,
- B L73: "margin_3yr_blowdown_m_s": -7.0,

### `books/L2-space-sustainability/analysis/ch04_rules_matrix.out.txt`

- B L72: "capability_blowdown_integrated": 65.8,
- B L73: "margin_3yr_blowdown_m_s": -7.0,

### `books/L2-space-sustainability/analysis/ch04_rules_matrix.py`

- B L113: "capability_blowdown_integrated": 65.8,
- B L114: "margin_3yr_blowdown_m_s": round(65.8 - total(det3), 1)}

### `books/L2-space-sustainability/analysis/ch06_disposal_trade.out.json`

- B L258: "budget_margin_blowdown_m_s": 1.7,
- B L262: "margin_after_1yr_extension_blowdown_m_s": -7.03,
- B L517: "Propulsion (latch valves, thruster, catbed heater, drivers)": 0.96,

### `books/L2-space-sustainability/analysis/ch06_disposal_trade.out.txt`

- B L42: budget_margin_blowdown_m_s: 1.7
- B L46: margin_after_1yr_extension_blowdown_m_s: -7.03
- B L100: Propulsion (latch valves, thruster, catbed heater, drivers): 0.96

### `books/L2-space-sustainability/analysis/ch06_disposal_trade.py`

- B L136: "budget_margin_mean_isp_m_s": 2.8, "budget_margin_blowdown_m_s": 1.7,
- B L140: "margin_after_1yr_extension_blowdown_m_s": round(1.7 - dm_yr * 1.05 * 1.10, 2),
- B L216: units = {"Propulsion (latch valves, thruster, catbed heater, drivers)": 0.960,

### `books/L2-space-sustainability/analysis/ch07_passivation.out.json`

- B L19: "check_isothermal_blowdown_p_eol_bar": 9.33,

### `books/L2-space-sustainability/analysis/ch07_passivation.out.txt`

- B L16: check_isothermal_blowdown_p_eol_bar: 9.33

### `books/L2-space-sustainability/analysis/ch07_passivation.py`

- B L44: "check_isothermal_blowdown_p_eol_bar": round(p_bol * V_ull_bol / V_tank / 1e5, 2),

### `books/L2-space-sustainability/analysis/ch09_collision.py`

- B L53: F_BOL = float(prop["thrust_bol_n"])             # 0.33 N [C]
- B L55: F_EOL = F_BOL * P_EOL / P_BOL                   # blowdown F = F0 P/P0 (prop.yaml) -> 0.14 N
- B L63: PREHEAT_MIN = 20.0                              # prop.yaml catbed preheat ~20 min [C]

### `books/L2-space-sustainability/analysis/ch15_extend_or_dispose.json`

- B L93: "capability_blowdown_m_s": 65.8,

### `books/L2-space-sustainability/analysis/ch15_extend_or_dispose.py`

- B L152: "capability_blowdown_m_s": cap_blow, "shortfall_3yr_m_s": round(req3 - cap_mean, 1),

### `books/L2-space-sustainability/chapters/00_front_matter.md`

- B L36: One spacecraft carries the book, as it carries every volume of the series. EOSAT-1 is a 6U Earth-observation CubeSat with an ocean-colour imager, a dr
- B L58: **The simulator.** EOSAT-1's simulator, in `sim/` and published under GPL-3.0, already implements much of what the sustainability chapters need to see

### `books/L2-space-sustainability/chapters/01_shared_environment.md`

- B L160: The spacecraft has a dry mass of 12.0 kg and carries 0.400 kg of LMP-103S green monopropellant in a 560 cm³ blowdown tank, for 12.40 kg wet (`prop.yam
- B L185: \| Mass \| 12.0 kg dry, 0.400 kg propellant, 12.40 kg wet (propellant 3.23 % of wet mass) \| prop.yaml: `sc_dry_mass_kg`, `propellant_mass_kg` \|
- B L192: \| Disposal share of Δv capability \| 51.3 % of 66.9 m/s; reserve of 38 m/s kept from mid-mission \| NUMBERS.md H4 \|
- B L193: \| Propulsion \| LMP-103S, 560 cm³ blowdown tank, 22.0 → 9.33 bar; Isp 220 → 196 s \| prop.yaml \|
- B L194: \| Stored energy at end of life \| Battery 100 Wh with no disconnect; residual pressurant 9.33 bar; four wheels \| eps.yaml; prop.yaml; aocs.yaml \|

### `books/L2-space-sustainability/chapters/04_mitigation_rules.md`

- B L196: *Inputs.* The six instruments of §4.2; EOSAT-1's values from the baseline (NUMBERS.md H1–H6), Chapter 2 (`analysis/ch02_population.py`) and Chapter 3 
- B L224: \| Passivation \| P ≥ 0.90 (ESA 5.3.2.2) \| EOL-001: propellant depleted, wheels stopped, charge path opened; residual pressurant 9.33 bar, no vent; batt
- T L225: \| Collision avoidance \| Manoeuvre within 2 days, Pc < 10⁻⁴ (ESA 5.3.3.3) \| Thruster; CAM allocation 0.6 m/s; five ground stations \| Analysis \| Open \| 
- B L244: **Design-review finding L2-DR-03: the Δv budget does not close for a three-year mission.** The series baseline sets EOSAT-1's design life at three yea
- B L246: Options for the review: (a) define the active phase as two years in the mission requirements and treat the third year of the design life as a margin o
- B L279: 4. **Passivation rows.** Draft the rows of EOSAT-1's compliance matrix for passivation: one per store of energy, with requirement, design provision, r
- B L287: 8. **Three-year budget.** Recompute the three-year Δv budget of finding L2-DR-03 with the deterministic subtotal of `prop.yaml` (55.5 m/s) plus one ye

### `books/L2-space-sustainability/chapters/05_sdmp_compliance.md`

- B L54: The point of this section is selection. A reviewer does not need the full design description; they need the features that decide the debris outcome. F
- E L185: 1. **Define the orbit at the reference epoch.** ESA counts the orbit lifetime from injection for a spacecraft without recurrent manoeuvre capability a
- B L299: \| System description \| 12.0 kg dry, 12.40 kg wet; B = 77.9 kg/m² with the drag-area discrepancy stated (N-1); single LMP-103S-class thruster \| ROD \| p
- B L306: \| 7 Passivation \| Propellant to below 5 g; pressurant 9.33 bar not ventable; wheels stopped; charge path opened; battery stays connected \| ROD, T \| NO
- B L308: \| 9 Hazardous materials \| LMP-103S residue below 5 g; lithium-ion cells \| ROD \| Material list \| C \| CDR \|
- B L375: 3. Reassess the probability of successful disposal, the lifetime with the new end-of-mission epoch, the Δv budget, passivation readiness and the casua

### `books/L2-space-sustainability/chapters/06_design_for_disposal.md`

- T L31: A spacecraft with a thruster can lower its perigee until drag finishes the job within the limit, or it can lower it far enough to re-enter within an o
- B L36: For EOSAT-1 the gap is decisive. Lowering the perigee from 513 km to 390 km costs 34.32 m/s; lowering it to 50 km would cost 133.4 m/s, twice the spac
- B L110: A 34.32 m/s burn with a 0.14 to 0.33 N thruster takes a long time. The thrust of EOSAT-1's blowdown system falls with tank pressure, from 0.33 N at 22
- B L114: - **Interlocks.** Each burn needs daylight (the arm interlock refuses eclipse burns), an attitude error below 2°, a catalyst bed above 180 °C and a ba
- B L128: *Inputs.* Dry mass 12.0 kg, propellant 0.400 kg, specific impulse 220 s at beginning of life and 196 s at end of life (prop.yaml); disposal 34.32 m/s;
- B L134: - Capability: $\Delta v = \bar I_{sp} g_0 \ln(m_\mathrm{wet}/m_\mathrm{dry})$ = 208 × 9.80665 × ln(12.40/12.0) = **66.9 m/s**.
- B L136: - Disposal propellant: **0.207–0.217 kg**, bracketing prop.yaml's blowdown-integrated 0.211 kg.
- B L139: *Check.* The propellant brackets the configuration's value from a blowdown integration (NUMBERS.md H4c); the reserve reproduces the NOM-014 preconditi
- B L143: More than half of EOSAT-1's propellant exists to remove it from orbit. The rest pays for two years of drag make-up (15.1 m/s at the design-case densit
- B L227: *Inputs.* The NOM-014 chain needs the propulsion (latch valves, thruster, catalyst-bed heater, valve drivers), the AOCS for the inertial hold (star tr
- B L245: **The propulsion dominates.** Its assumed 0.960 contributes half of the total unreliability. A team that wants a better figure looks there first: a se
- B L247: **The figure is a design-time estimate that ages.** At mid-mission, ESA asks for it to be reassessed (clause 5.4.1.2 f). By then the team has flight d
- T L255: - **Health trigger.** A failure in the disposal chain (a valve, a catalyst-bed heater, the star tracker) brings the end-of-life review forward. CTG-02
- T L293: - The propulsive baseline scores 5 on re-use because the thruster is on board for collision avoidance and drag make-up in any case; its disposal role 
- B L313: *Finding.* The margin of 2.8 m/s at mean specific impulse (1.7 m/s blowdown-integrated) is exceeded by a 20 % overrun in drag make-up over two years (
- B L328: \| Budget \| Disposal is 51.3 % of the 66.9 m/s capability; 0.207–0.217 kg; 38 m/s reserve from mid-mission; margin 2.8 m/s, smaller than a 20 % drag ov
- B L358: 1. 88.89 m/s; 0.067 yr (mean), 0.191 yr (solar minimum). It exceeds the 38 m/s reserve by more than 50 m/s and uses 133 % of the 66.9 m/s capability, 
- B L361: 4. For example: thruster or latch valve failure (CTG-028), catalyst-bed heater failure (CTG-028), star tracker or gyro loss preventing the inertial ho

### `books/L2-space-sustainability/chapters/07_passivation.md`

- T L25: - **Chemical energy** in propellant: a hypergolic pair that mixes through a failed valve, a monopropellant that decomposes when it reaches a hot catal
- B L42: **Pressurant.** EOSAT-1's propulsion is a blowdown system: the propellant is pushed out by a gas cushion in the same tank, and the pressure falls as t
- B L56: A property of blowdown systems follows directly. Because $pV$ is constant during an isothermal blowdown, the isentropic energy bound of the pressurant
- B L58: **Propellant.** The chemical energy of LMP-103S is not given in the configuration, and the volume does not quote a value it cannot source. A lower bou
- B L86: Residual heat matters on one unit: the catalyst bed of the thruster, which is preheated to above 180 °C before each burn. NOM-014 switches its heater 
- E L98: **Pressurant: venting.** Removing the pressure energy needs a path from the gas to space: a vent valve, or a thruster valve left open once the propell
- T L112: The propulsion has its own inhibit. NOM-014 Step 9 disarms the system, turns off the catalyst-bed heater, latches a ground inhibit (`PROP_INHIBIT_SET`
- B L163: - Tank 560 cm³, 22.0 bar at beginning of life with 237.4 cm³ of ullage, 9.33 bar at depletion, propellant density 1 240 kg/m³ (prop.yaml). [EXTENSION 
- B L180: \| Propellant \| full 0.400 kg load (for comparison) \| ≥ 931 kJ \| jet energy at 220 s \|
- B L181: \| Pressurant \| 9.33 bar in 560 cm³ \| 1.31 kJ (N₂), 0.78 kJ (He) \| $pV/(\gamma-1)$ \|
- B L182: \| Pressurant \| 9.33 bar, isothermal to 1 bar \| 1.17 kJ \| $pV\ln(p/p_0)$ \|
- B L183: \| Pressurant \| 22.0 bar in 237.4 cm³ (beginning of life) \| 1.31 kJ (N₂); 1.62 kJ isothermal to 1 bar \| \|
- B L195: - *Consistency with the configuration.* Isothermal blowdown from 22.0 bar in 237.4 cm³ to 560 cm³ gives 9.33 bar, the configured end pressure.
- B L265: > **Residues after passivation.** Propellant: depleted by a retrograde burn to below 5 g, the minimum the arming interlock accepts; that residue, at l
- B L279: *Finding.* About 9.33 bar remains in the 560 cm³ tank, up to 1.31 kJ for nitrogen. The IADC guidelines ask for pressure vessels to be vented [IADC2025
- B L281: *Options.* (1) Accept with a safe-level argument: the energy is three orders of magnitude below the battery's, the vessel operates at less than half i
- B L300: \| Pressurant \| Vacuum energy bound $pV/(\gamma-1)$; constant during isothermal blowdown (522 J for EOSAT-1, 1.31 kJ with nitrogen); only venting remov
- B L311: 1. **Pressurant energy.** Compute the isentropic vacuum energy bound and the isothermal work to 1 bar of EOSAT-1's pressurant at beginning of life (22
- B L329: 1. Beginning of life: $pV$ = 522.3 J; vacuum bound 1.31 kJ; isothermal to 1 bar 1.62 kJ. Depletion: $pV$ = 522.5 J; vacuum bound 1.31 kJ; isothermal 1

### `books/L2-space-sustainability/chapters/08_reentry_casualty.md`

- B L43: A controlled re-entry removes that uncertainty. ESA defines it as one in which the impact of surviving debris is confined to a designated area no long
- B L214: - Propellant tank: aluminium alloy, 560 cm³ (prop.yaml), 0.18 kg (X-3, an assumption), modelled as a thin spherical shell of radius 51.1 mm and wall 2
- B L251: **What the screen does not cover.** Parts not listed (the star tracker's optics, the S-band patch, fasteners, the thruster's catalyst bed and nozzle, 
- B L255: *Inputs.* The same 560 cm³ spherical tank in Ti-6Al-4V. [ASSUMPTION: 1.0 mm wall, as a manufacturing minimum gauge, giving 0.146 kg; a 2.0 mm wall, 0.
- B L326: 3. Tank (aluminium, demises at 74.2 km; would survive if titanium), flywheels (steel, demise at 68.7 km nominally, survive at 0.6 × heating), optics (

### `books/L2-space-sustainability/chapters/09_collision_avoidance.md`

- B L137: **Inputs.** EOSAT-1 flies at 513 km [C, orbit.yaml], with a period of 5 693 s (94.9 min) and a mean motion of 1.1037 × 10⁻³ rad/s. Its propulsion budg
- B L144: - The 0.1 m/s allocated per event takes 3.76 s of thrust at beginning of life and 8.76 s at end-of-blowdown thrust from 12.255 kg. Applied a day befor
- B L147: **Check.** At whole orbits the exact and linear displacements are identical, and the O1 values are reproduced. A dimensional check on the burn time: (
- B L149: **Verification against ESSB-ST-U-007.** Propellant is not the constraint: the whole avoidance allocation is less than 1 % of the 66.9 m/s capability (
- T L173: \| 5.3.3.2 c \| Recurrent manoeuvre capability if natural decay > 5 yr or cumulative Pc (> 1 cm) > 10⁻³ \| 1U monopropellant module, 0.6 m/s allocated to
- T L249: A 1 cm aluminium sphere has a mass of 1.41 g; at 10 km/s its kinetic energy is 70.7 kJ, which no CubeSat panel can stop. Shielding on a small spacecra

### `books/L2-space-sustainability/chapters/10_capacity_footprint.md`

- B L123: The same spacecraft abandoned at 800 km has 2 065 times EOSAT-1's natural-decay index; with disposal at $P_d$ = 0.92 it has 359 times EOSAT-1's baseli
- B L158: 3. **Perigee 300 km.** A deeper burn of 59.93 m/s, 25.61 m/s more than NOM-014. The propellant budget closes with only 2.8 m/s of margin (64.1 m/s req

### `books/L2-space-sustainability/chapters/12_lifecycle_impacts.md`

- B L90: - **On-board propellant.** A green monopropellant such as EOSAT-1's LMP-103S avoids the handling hazards and toxicity of hydrazine on the ground; the 
- B L209: 5. **Greenwashing.** Rewrite the claim "EOSAT-1 is a green satellite because it uses green propellant and burns up completely" as one or more verifiab
- B L211: 6. **LMP-103S and hydrazine.** Discuss, without numbers you cannot source, how an LCA would compare LMP-103S with hydrazine for EOSAT-1: which life-cy

### `books/L2-space-sustainability/chapters/13_responsible_space_governance.md`

- B L43: The first is that the licence is what binds the operator. A Canadian operator cannot be in breach of the Outer Space Treaty; Canada can. What the oper
- B L152: **What the rules cost a small mission.** EOSAT-1's disposal takes 34.32 m/s, 51.3 % of its 66.9 m/s capability, and between 0.207 and 0.217 kg of prop
- B L208: **Finding L2-DR-13.** ISED's standard condition of licence for LEO satellites requires a controlled re-entry as soon as practicable and within five ye
- B L232: > 3. **Passivation.** We will deplete the propellant, safe the propulsion, disable on-board autonomy, stop the wheels and open the battery charge path
- B L241: **Sanity check.** Every number in the statement appears in a chapter's number log: 34.32 m/s, 1.46 and 4.17 years, 38 m/s and the area-time products (

### `books/L2-space-sustainability/chapters/14_rating_reporting.md`

- B L256: 1. (a) 0.462; (b) 0.466: the lower perigee raises $S_i$ more (residual lifetime 1.28 years). Δv 59.93 m/s from 513 km, against the 38 m/s reserve kept

### `books/L2-space-sustainability/chapters/15_sustainability_case.md`

- B L48: \| DISP-03 \| Keep ≥ 38 m/s from mid-mission; no extension into it \| Derived from DISP-01 (34.32 × 1.1) \| Propellant budget 64.1 against 66.9 m/s (H4); 
- B L50: \| PASS-02 \| Vent or make safe the pressurant \| IADC2025 §5.2.1; ESSBSTU007 5.3.2 \| No vent: 9.33 bar, up to 1 306 J remain (Ch 7) \| A: safe-level argu
- B L84: **NOM-014, the disposal burns.** Six retrograde burns of 5.72 m/s each lower the perigee from 513 km through 492.3, 471.7, 451.2, 430.7 and 410.3 km t
- T L133: Option E2 is more interesting. If the team stops drag make-up, the orbit decays by 15.4 km in a year at the design density. Disposal from 497.6 km to 
- B L145: **Finding L2-DR-03, confirmed (raised in Chapter 4).** The series baseline gives EOSAT-1 a design life of three years (eps.yaml, `design_life_years`),
- B L147: **Analysis.** `analysis/ch15_extend_or_dispose.py` (design_life_check), using the prop.yaml budget structure: deterministic Δv $= 7.55\,t + 6.1 + 34.3
- B L163: \| 3. Gas-side vent valve or a propellant management device that lets the pressurant vent through the thruster \| PASS-02 open (9.33 bar residual) \| Pre
- B L177: For the sustainability case the corrected area cuts both ways. A natural lifetime of 3.87 years at solar minimum would meet the five-year rule without

### `books/L2-space-sustainability/chapters/91_appendix_a_datasheet.md`

- B L18: \| Propulsion \| Propellant \| LMP-103S/ADN \| — \| `subsystems/prop.yaml` \| `propellant` \| 7, 12 \|
- B L24: \| Propulsion \| Tank pressure at end of blowdown \| 9.33 \| bar \| `subsystems/prop.yaml` \| `tank_pressure_eol_bar` \| 4, 7 \|

### `books/L2-space-sustainability/chapters/92_appendix_b_sdmp.md`

- B L33: \| Propulsion \| 1U LMP-103S blowdown module, 0.400 kg, 560 cm³ tank at 22.0 bar falling to 9.33 bar, one 0.33 N thruster; 66.9 m/s capability \| prop.ya
- B L59: **Design.** Four stores (Chapter 7): propellant (0.400 kg at launch, below 5 g after depletion), pressurant (22.0 bar at launch, 9.33 bar at end of bl
- B L103: \| Pressurant \| None possible: no vent path \| — \| 9.33 bar, up to 1 306 J \|
- B L123: **Design.** LMP-103S residue below 5 g after depletion; lithium-ion cells; no radioactive or beryllium parts in the configuration. Re-entry deposits a

### `books/L2-space-sustainability/chapters/96_appendix_f_findings_register.md`

- B L37: \| L2-DR-03 \| The three-year design life (eps.yaml; series baseline) is not supported by the propellant budget, which covers a two-year active phase \| 
- B L39: \| L2-DR-05 \| The Δv budget margin is smaller than a plausible drag make-up overrun \| Margin 2.8 m/s (mean Isp), 1.7 m/s (blowdown-integrated), against
- B L41: \| L2-DR-07 \| The pressurant cannot be vented \| 9.33 bar in 560 cm³, up to 1.31 kJ for nitrogen (X-10); IADC asks for pressure vessels to be vented (Ch
- B L47: \| L2-DR-13 \| ISED's condition of licence asks for a controlled re-entry within five years; EOSAT-1 cannot target its re-entry \| Targeting burn from th
- B L72: \| S5-DR-13 \| Blowdown tank cannot be passivated as designed \| L2-DR-07; Chapters 7, 15 \|
- B L86: \| The catalyst bed and nozzle materials were not screened for demise \| 8 \| S5 \|

### `books/L2-space-sustainability/figures/scripts/fig_l2_15_1_case.py`

- B L13: ("Design", "1U LMP-103S module, 38 m/s reserve · 390 km disposal perigee · demisable parts · "

### `books/L2-space-sustainability/figures/scripts/fig_l2_6_1_dv_perigee.py`

- B L61: a1.text(505, d["WE6_3"]["capability_mean_isp_m_s"] + 2, "total capability 66.9 m/s", fontsize=7, color=C["grey"])

### `books/L2-space-sustainability/figures/scripts/fig_l2_7_1_energy.py`

- B L57: ("Pressurant 9.33 bar, 560 cm$^3$\n(isentropic bound, N$_2$)", d["pressurant"]["EOL"]["E_isentropic_vacuum_N2_J"], C["green"]),

### `books/L2-space-sustainability/figures/scripts/fig_l2_7_3_sequence.py`

- B L68: res = [(0.1, 1.85, "Residue: < 5 g propellant"), (1.85, 1.35, "Residue: 9.33 bar pressurant, no vent path"),

## books/O1-spacecraft-mission-operations (61 files; B 116, E 16, T 65)

### `books/O1-spacecraft-mission-operations/NUMBER_LOG.md`

- T L106: \| Heater: thruster \| 12 \| W \| subsystems/tcs.yaml \| `heaters[2].power_w` \| thermostat on 190.0 / off 230.0 degC \|
- B L195: \| prop.tank_pressure (Tank/feed pressure (blowdown 22.00 -> 9.33 bar)) \| yellow 6.0..24.0; red 4.0..26.0 \| bar \| mcs/limits.yaml \| `limits[param prop.

### `books/O1-spacecraft-mission-operations/cards/COM-002.yaml`

- T L303: heater circuit: declares three circuits only — 0 battery, 1 obc, 2 thruster. Consider an attitude adjustment

### `books/O1-spacecraft-mission-operations/cards/CTG-004.yaml`

- T L217: command; author to confirm. Source expects 3–7 W per heater circuit; tcs.yaml gives 8 W (battery), 4 W (OBC), 12 W (thruster).
- T L224: command; author to confirm. Source expects 3–7 W per heater circuit; tcs.yaml gives 8 W (battery), 4 W (OBC), 12 W (thruster).

### `books/O1-spacecraft-mission-operations/cards/CTG-009.yaml`

- B L210: name: HEATER_THRUSTER

### `books/O1-spacecraft-mission-operations/cards/CTG-028.yaml`

- T L79: CAM capability remains and keep it safe, rather than to fix the thruster.
- T L82: de savoir exactement quelle capacité de CAM subsiste et de la préserver, plutôt que de réparer le propulseur.
- B L110: State, pressure, propellant, catbed, latches, leak rate, abort reason recorded; SYS checks which on-board rule fired
- B L112: État, pression, propergol, lit catalytique, vannes, fuite, cause d'abandon consignés ; SYS vérifie quelle règle de
- B L180: (tank_pressure, propellant_mass, catbed_temp, thrust_est, dv_remaining → CTG-028). PROP_GET_STATUS added to step 1 to
- B L215: en: 'PROP_ISO_CLOSE(branch=2): both latch valves shut.'

### `books/O1-spacecraft-mission-operations/cards/EMG-001.yaml`

- B L174: name: HEATER_THRUSTER
- T L328: and thruster-heater commands are left to NOM-013. Step 7 of the source is the HOLD row "6"; the recovery-timeline table
- T L336: and thruster-heater commands are left to NOM-013. Step 7 of the source is the HOLD row "6"; the recovery-timeline table

### `books/O1-spacecraft-mission-operations/cards/EMG-002.yaml`

- B L153: name: HEATER_THRUSTER
- T L353: en: 'Within 60 s: payload, OBC and thruster heaters off; battery heater on thermostat; OBC EMERGENCY.'
- T L355: En 60 s : charge utile, réchauffeurs OBC et propulseur coupés ; réchauffeur batterie sur thermostat ; OBC EMERGENCY.

### `books/O1-spacecraft-mission-operations/cards/EMG-005.yaml`

- T L241: EMG-002's 10 % entry. Eclipse "~36 min" → NUMBER_LOG max 35.2 min. "Stuck thruster" in the off-nominal list removed
- E L242: (EOSAT-1 has no attitude thrusters).
- T L249: EMG-002's 10 % entry. Eclipse "~36 min" → NUMBER_LOG max 35.2 min. "Stuck thruster" in the off-nominal list removed
- T L250: (the single thruster fires only in a commanded burn; propulsion is disarmed on safe-mode entry, S19 ea 8005).

### `books/O1-spacecraft-mission-operations/cards/EMG-006.yaml`

- T L86: Written for the battery heater (line 5, circuit 0). OBC heater: line 6, circuit 1. Thruster heater: circuit 2.
- T L88: Rédigée pour le réchauffeur batterie (ligne 5, circuit 0). Réchauffeur OBC : ligne 6, circuit 1. Propulseur : circuit
- T L248: C2 (2026-11-29). Source step 6 "bus > 32.1 V" is the old battery curve (28.4 V used). The source says the thruster heater
- B L250: and calls HEATER_THRUSTER refused while that line is dark — author to resolve; the card gives no line for the thruster
- T L256: C2 (2026-11-29). Source step 6 "bus > 32.1 V" is the old battery curve (28.4 V used). The source says the thruster heater
- B L258: and calls HEATER_THRUSTER refused while that line is dark — author to resolve; the card gives no line for the thruster

### `books/O1-spacecraft-mission-operations/cards/EOL-001.yaml`

- T L307: entry, catalyst-bed and leak aborts) only switch things off or disarm.

### `books/O1-spacecraft-mission-operations/cards/LEOP-004.yaml`

- B L285: on the thruster catbed heater: it is already OFF in LEOP (manual by default), so `HEATER_THRUSTER(on=0)` saves

### `books/O1-spacecraft-mission-operations/cards/NOM-004.yaml`

- B L96: en: cold catbed, no burn loaded only
- B L105: en: 'Propulsion health not nominal (latch valve fault, pressure out of band): defer; go to CTG-028.'
- B L154: en: 'Latch valve fault or pressure out of band: CTG-028'
- B L175: args: HEATER_THRUSTER on=1 at T−25 min
- B L176: args_fr: HEATER_THRUSTER on=1 à T−25 min
- E L219: health; the Flight Director authorises execution. EOSAT-1's propulsion is a minimal 1U green-monopropellant
- B L220: module sized for debris avoidance, limited orbit maintenance and the end-of-life disposal burn (66.9 m/s total).

### `books/O1-spacecraft-mission-operations/cards/NOM-013.yaml`

- T L51: - parameter: tcs.temp_thruster
- B L53: en: Catbed temperature
- B L54: fr: Température du lit catalytique
- B L106: Attitude error > 1° and growing, thrust < 60 % of prediction, pressure falling faster than blowdown, or any
- B L140: name: HEATER_THRUSTER
- T L144: args: tcs.temp_thruster
- B L146: - en: '`eps.pl_prop` = 1; catbed rising (≈ 18–20 min, 4 Wh to 180 °C)'
- B L191: - en: Catbed ≥ 180 °C; `prop.arm_inhibit_mask` = 0
- B L234: name: HEATER_THRUSTER

### `books/O1-spacecraft-mission-operations/cards/NOM-014.yaml`

- B L150: name: HEATER_THRUSTER
- B L157: - en: '`eps.pl_prop` = 1; latch valves open; catbed ≥ 180 °C ≤ 25 min'
- B L246: name: HEATER_THRUSTER
- T L301: eps_tcs: Propulsion line and thruster heater

### `books/O1-spacecraft-mission-operations/chapters/01_design_to_operations.md`

- B L230: \| Propulsion \| None; natural decay in about five years \| Green monopropellant module, 0.33 N; about 71 m/s ideal velocity change at beginning of life 

### `books/O1-spacecraft-mission-operations/chapters/02_flight_example.md`

- B L36: \| Propulsion \| Green monopropellant, 0.33 N; about 71 m/s ideal velocity change at beginning of life \|
- B L219: A 1U green-monopropellant module (an ammonium dinitramide blend) holds 0.4 kg of propellant in a 560 cm³ blowdown tank, whose pressure falls from 22 b
- T L225: The propulsion operator watches tank pressure (yellow band 6–24 bar, red 4–26 bar), propellant remaining, catalyst-bed and tank temperatures, valve st
- B L227: A burn is deliberately hard to start. The catalyst bed must first be heated to at least 180 °C, which takes many minutes on the 12 W heater. The burn 
- E L229: This is two-step commanding as the operability standard intends it: no single command, sent at the wrong time, can fire the thruster. Loading a burn a
- B L235: Propulsion anomalies (low pressure, a leak, a hot catalyst bed, an aborted burn) are handled by CTG-028. The spacecraft responds on board first: an ou
- B L251: \| Thruster catalyst bed \| 12 W \| 190 °C / 230 °C \| Pre-heat before a burn \|
- B L545: \| Propulsion \| 0.33 N green monopropellant, about 71 m/s ideal; heat, load, arm and execute, with interlocks and on-board aborts; at least 38 m/s rese
- B L563: 4. **Burn interlocks.** An operator heats the catalyst bed and loads a burn, and is interrupted by a voice-loop call. Seven minutes later they send th

### `books/O1-spacecraft-mission-operations/chapters/03_packets_services.md`

- E L420: EOSAT-1's OBCPs are deliberately limited: a procedure is a linear, timed sequence with no conditions, no loops and no "wait until". The orbit-manoeuvr

### `books/O1-spacecraft-mission-operations/chapters/04_operations_centre.md`

- T L159: \| **Flight Dynamics (AOCS)** \| AOCS engineer; flight dynamics specialist (support duty) \| Attitude determination and control: modes, pointing, wheels 
- T L162: \| **Propulsion** \| Propulsion engineer \| The propulsion module: tank pressure, propellant, valves, catalyst-bed heater, arming and burn execution; the
- E L242: Every console in the EOSAT-1 configuration sees more than it may command. The attitude console sees propulsion; the propulsion console sees thermal (t
- T L412: - **Computing and executing a manoeuvre.** The manoeuvre vector should be checked by someone other than the person who arms and fires the thruster.

### `books/O1-spacecraft-mission-operations/chapters/05_voice_loops.md`

- T L71: \| EPS / TCS \| Power (electrical power subsystem, EPS) and thermal (thermal control subsystem, TCS) discipline loop \| Power & Thermal, Flight Director,
- B L79: In Table 5.1 the FD may talk on every loop, but opens the panel talking only on the FD loop, so that the FD's voice does not land on a discipline loop

### `books/O1-spacecraft-mission-operations/chapters/06_mission_control_system.md`

- T L466: **On board**, the propulsion system itself demands two steps. A burn must first be loaded with `PROP_SET_BURN`, which publishes the predicted burn dur
- B L476: <!-- FIG: Sequence diagram, lanes: Propulsion console, Flight Director (voice), MCS, Spacecraft. 1) Prop requests GO; FD polls (Flight Dynamics (AOCS)

### `books/O1-spacecraft-mission-operations/chapters/08_planning.md`

- T L104: \| Orbit manoeuvre \| 2100 s (1500–3000 s) \| Yes \| Yes, for the burn \| Catalyst-bed preheat of 1200 s before the burn; no burn in eclipse \| Imaging, dum
- E L154: Propellant enters at the long-term horizon. EOSAT-1 carries 0.4 kg of green monopropellant, enough for about 67 m/s of velocity change over the missio

### `books/O1-spacecraft-mission-operations/chapters/09_flight_dynamics.md`

- B L144: EOSAT-1 carries a small green-monopropellant module: 0.4 kg of an ADN-based propellant, a single thruster of 0.33 N at beginning of life, and a specif
- B L162: 1. **Design (Flight Dynamics).** Compute the velocity change, direction and burn epoch, the predicted burn duration, and the predicted orbit and pass 
- B L163: 2. **Health check (Propulsion).** Tank pressure, propellant mass, latch valves, inhibit status and remaining velocity change. Any fault stops the chai
- B L166: 5. **Execution (NOM-013).** The catalyst bed is preheated for about 20 minutes to at least 180 °C; the attitude control is placed in a burn-capable mo
- B L171: A spacecraft that can change its own orbit protects itself against doing so wrongly. EOSAT-1's propulsion will not arm unless all of the following hol
- E L250: For a small spacecraft with a weak thruster, the most efficient avoidance is usually a small along-track change made several orbits ahead. A small pro
- E L255: The velocity changes are tiny compared with the propellant budget. The binding constraint is time. Before the burn EOSAT-1 needs a catalyst-bed prehea

### `books/O1-spacecraft-mission-operations/chapters/11_archives_trending.md`

- T L137: \| Tank pressure and propellant estimate \| After each burn \| Leaks; thruster performance \|

### `books/O1-spacecraft-mission-operations/chapters/13_preparing_the_team.md`

- T L110: \| 5 \| Explain to the Flight Director, in one sentence, the power cost of a request from another position (a payload capture, a dump at the high rate, 

### `books/O1-spacecraft-mission-operations/chapters/16_routine_operations.md`

- B L164: \| Lead time \| $\Delta v$ \| Thrust time at 0.33 N (12.4 kg) \|
- T L376: The card's main protection is a floor. The remaining velocity budget must exceed the planned burn plus a reserve kept for collision avoidance, and the
- B L444: The execution half of a manoeuvre turns the authorised plan into a burn. It powers the propulsion line and preheats the catalyst bed (about 20 minutes
- T L446: The arming interlocks of Chapter 9 §9.5.3 are the spacecraft's own checklist: catalyst-bed temperature, tank pressure, propellant, attitude mode and e

### `books/O1-spacecraft-mission-operations/chapters/17_handling_anomalies.md`

- T L216: \| Propulsion \| Attitude error, tank pressure or catalyst-bed temperature out of limits during a burn; battery critical \| Abort the burn \|
- T L340: \| Orbit or pass predictions disagree with observed acquisition \| Stale or wrong orbit product \| Unplanned velocity change: thruster leak, unplanned fi
- T L457: JAXA's X-ray observatory Hitomi was lost on 26 March 2016. *Concurrent Spacecraft Design* Chapter 15 §15.4.7 tells the story from the design side; JAX

### `books/O1-spacecraft-mission-operations/chapters/18_contingency_cards.md`

- E L204: **CTG-028** handles a propulsion anomaly: low thrust, a valve fault, a leak or a tank pressure out of band. Its recovery objective is to isolate the p

### `books/O1-spacecraft-mission-operations/chapters/19_emergencies_eol.md`

- E L110: Two points need care. The condition of licence (section 15) says that a LEO satellite "must undergo controlled re-entry as soon as practicable", withi
- T L212: \| Propulsion arming \| Disarmed; catalyst-bed heater off; ground inhibit latched; propulsion line off \| NOM-014 Step 7 \| Propulsion state safe; inhibit
- B L265: - **NOM-014, End-of-Life Disposal Burns**, is the simulator's disposal procedure. It is a nominal card, because it is planned from the first day of th
- T L270: The split between NOM-014 and the EOL cards follows the kind of work. The burns are flown by propulsion and flight dynamics over a day or more and nee
- T L292: **ERS-2, 2011: a disposal done well.** ESA ended the operations of its ERS-2 Earth-observation satellite on 5 September 2011, with a final command at 

### `books/O1-spacecraft-mission-operations/chapters/23_appendix_d_glossary.md`

- T L169: \| interlock \| verrouillage \| A condition that must be met before a command is accepted, such as before arming the thruster \|
- T L176: \| manoeuvre \| manœuvre \| A planned thruster firing that changes the orbit \|
- T L179: \| momentum desaturation \| désaturation des roues \| Removing stored angular momentum from the reaction wheels with magnetorquers or thrusters \|

### `books/O1-spacecraft-mission-operations/figures/fig_b2_02_1_eosat1_axes.py`

- T L101: # thruster on -X, thrust along +X

### `books/O1-spacecraft-mission-operations/figures/fig_b2_06_7_burn_two_step.py`

- B L4: code; interlocks catbed >= 180 C, tank pressure band, propellant, AOCS mode and
- B L59: act(3, "interlocks: catalyst bed ≥ 180 °C, tank pressure band, propellant,\n"

### `books/O1-spacecraft-mission-operations/figures/i18n_fr_b2.py`

- B L391: "interlocks: catalyst bed ≥ 180 °C, tank pressure band, propellant,\nAOCS mode and attitude error, SoC, mission phase, eclipse, valves":
- B L392: "verrouillages : lit catalytique ≥ 180 °C, plage de pression, ergol,\nmode SCAO et erreur d'attitude, SoC, phase de mission, éclipse, vannes",

### `books/O1-spacecraft-mission-operations/fr/chapters/02_flight_example.md`

- B L225: L'opérateur propulsion surveille la pression du réservoir (bande jaune 6–24 bar, rouge 4–26 bar), les ergols restants, les températures du lit catalyt
- B L227: Une poussée est délibérément difficile à lancer. Le lit catalytique doit d'abord être chauffé à au moins 180 °C, ce qui prend de nombreuses minutes av
- E L229: C'est la commande en deux temps telle que la norme d'opérabilité l'entend : aucune commande isolée, envoyée au mauvais moment, ne peut faire fonctionn
- B L235: Les anomalies de propulsion (pression basse, fuite, lit catalytique trop chaud, poussée abandonnée) sont traitées par CTG-028. Le satellite réagit d'a
- B L251: \| Lit catalytique du propulseur \| 12 W \| 190 °C / 230 °C \| Préchauffage avant une poussée \|
- B L563: 4. **Verrouillages de poussée.** Un opérateur chauffe le lit catalytique et charge une poussée, puis il est interrompu par un appel sur la boucle voca

### `books/O1-spacecraft-mission-operations/fr/chapters/03_packets_services.md`

- B L420: Les OBCP d'EOSAT-1 sont délibérément limitées : une procédure est une séquence linéaire et temporisée, sans conditions, sans boucles et sans « attendr

### `books/O1-spacecraft-mission-operations/fr/chapters/04_operations_centre.md`

- T L159: \| **Dynamique du vol (SCAO)** \| Ingénieur SCAO ; spécialiste de dynamique du vol (fonction d'appui) \| Détermination et contrôle d'attitude : modes, po
- B L162: \| **Propulsion** \| Ingénieur propulsion \| Le module de propulsion : pression du réservoir, ergols, vannes, réchauffeur du lit catalytique, armement et
- B L242: Chaque console de la configuration d'EOSAT-1 voit plus qu'elle ne peut commander. La console d'attitude voit la propulsion ; la console propulsion voi
- T L412: - **Calculer et exécuter une manœuvre.** Le vecteur de manœuvre doit être vérifié par une autre personne que celle qui arme et met à feu le propulseur

### `books/O1-spacecraft-mission-operations/fr/chapters/05_voice_loops.md`

- B L71: \| EPS / TCS \| Boucle de discipline puissance (sous-système d'alimentation électrique, EPS) et thermique (sous-système de contrôle thermique, TCS) \| Pu
- B L79: Dans le tableau 5.1, le DV peut parler sur toutes les boucles, mais n'ouvre le panneau en parole que sur la boucle DV, afin que sa voix n'arrive pas p

### `books/O1-spacecraft-mission-operations/fr/chapters/06_mission_control_system.md`

- B L466: **À bord**, le système de propulsion exige lui-même deux temps. Une poussée doit d'abord être chargée avec `PROP_SET_BURN`, qui publie la durée de pou
- B L476: <!-- FIG: Sequence diagram, lanes: Propulsion console, Flight Director (voice), MCS, Spacecraft. 1) Prop requests GO; FD polls (Flight Dynamics (AOCS)

### `books/O1-spacecraft-mission-operations/fr/chapters/08_planning.md`

- B L104: \| Manœuvre orbitale \| 2100 s (1500–3000 s) \| Oui \| Oui, pour la poussée \| Préchauffage du lit catalytique de 1200 s avant la poussée ; pas de poussée 

### `books/O1-spacecraft-mission-operations/fr/chapters/09_flight_dynamics.md`

- E L144: EOSAT-1 porte un petit module à monergol vert : 0,4 kg d'un ergol à base d'ADN, un propulseur unique de 0,33 N en début de vie, et une impulsion spéci
- E L162: 1. **Conception (Dynamique du vol).** Calculer l'incrément de vitesse, la direction et la date de la poussée, la durée de poussée prédite, ainsi que l
- B L166: 5. **Exécution (NOM-013).** Le lit catalytique est préchauffé pendant environ 20 minutes jusqu'à au moins 180 °C ; le contrôle d'attitude est placé da
- B L171: Un satellite capable de modifier sa propre orbite se protège contre une modification erronée. La propulsion d'EOSAT-1 ne s'arme que si toutes les cond
- E L250: Pour un petit satellite doté d'un propulseur faible, l'évitement le plus efficace est en général une petite modification le long de la trace effectuée
- B L255: Ces incréments de vitesse sont infimes au regard du bilan d'ergol. La contrainte déterminante est le temps. Avant la poussée, EOSAT-1 a besoin d'un pr

### `books/O1-spacecraft-mission-operations/fr/chapters/11_archives_trending.md`

- T L137: \| Pression du réservoir et estimation de l'ergol \| Après chaque poussée \| Fuites ; performance du propulseur \|

### `books/O1-spacecraft-mission-operations/fr/chapters/13_preparing_the_team.md`

- B L110: \| 5 \| Expliquer au directeur de vol, en une phrase, le coût en puissance d'une demande d'un autre poste (une prise de vue, un vidage à haut débit, un 

### `books/O1-spacecraft-mission-operations/fr/chapters/16_routine_operations.md`

- B L376: La protection principale de la fiche est un plancher. Le budget d'incrément de vitesse restant doit dépasser la poussée prévue plus une réserve gardée
- B L444: La moitié exécution d'une manœuvre transforme le plan autorisé en poussée. Elle alimente la ligne de propulsion et préchauffe le lit catalytique (envi
- B L446: Les verrouillages d'armement du chapitre 9, §9.5.3, sont la liste de contrôle du satellite lui-même : température du lit catalytique, pression du rése

### `books/O1-spacecraft-mission-operations/fr/chapters/17_handling_anomalies.md`

- B L216: \| Propulsion \| Erreur d'attitude, pression du réservoir ou température du lit catalytique hors limites pendant une poussée ; batterie critique \| Inter
- T L340: \| Les prévisions d'orbite ou de passage ne concordent pas avec l'acquisition observée \| Produit d'orbite périmé ou faux \| Incrément de vitesse imprévu
- T L457: L'observatoire en rayons X Hitomi de la JAXA a été perdu le 26 mars 2016. Le chapitre 15 de *Conception concourante d'engins spatiaux*, §15.4.7, racon

### `books/O1-spacecraft-mission-operations/fr/chapters/18_contingency_cards.md`

- E L204: **CTG-028** traite une anomalie de propulsion : poussée faible, défaut de vanne, fuite ou pression du réservoir hors bande. Son objectif de reprise es

### `books/O1-spacecraft-mission-operations/fr/chapters/19_emergencies_eol.md`

- E L110: Deux points demandent de la prudence. La condition de licence (section 15) dispose que les satellites non géostationnaires en orbite terrestre basse «
- B L212: \| Armement de la propulsion \| Désarmée ; réchauffeur du lit catalytique éteint ; inhibition sol verrouillée ; ligne de propulsion coupée \| NOM-014, ét
- B L265: - **NOM-014, Poussées de retrait en fin de vie**, est la procédure de retrait du simulateur. C'est une fiche nominale, car elle est planifiée dès le p
- T L270: La séparation entre NOM-014 et les fiches EOL suit la nature du travail. Les poussées sont exécutées par la propulsion et la dynamique du vol sur un j
- T L292: **ERS-2, 2011 : un retrait bien mené.** L'ESA a mis fin à l'exploitation de son satellite d'observation de la Terre ERS-2 le 5 septembre 2011, par une

### `books/O1-spacecraft-mission-operations/fr/chapters/23_appendix_d_glossary.md`

- T L155: \| désaturation des roues \| momentum desaturation \| L'évacuation du moment cinétique stocké dans les roues de réaction au moyen des magnéto-coupleurs o
- T L174: \| manœuvre \| manoeuvre \| Une mise à feu planifiée du propulseur qui modifie l'orbite \|
- T L210: \| verrouillage \| interlock \| Une condition à remplir avant qu'une commande soit acceptée, par exemple avant l'armement du propulseur \|

### `books/O1-spacecraft-mission-operations/numbers.json`

- T L588: "name": "Heater: thruster",
- B L1164: "name": "prop.tank_pressure (Tank/feed pressure (blowdown 22.00 -> 9.33 bar))",

### `books/O1-spacecraft-mission-operations/online/appendix_b_tm_fdir.md`

- B L64: \| eps.pl_prop \| — \| Power line Propulsion (catbed heater + valve drivers; LAST in the shed order) \| — \| — \| EPS \| — \|
- B L257: \| tcs.htr_duty_thruster \| % \| Thruster catalyst-bed heater duty cycle (real 12 W catbed heater) \| — \| — \| On request \| — \|
- T L259: \| tcs.htr_thruster \| — \| Thruster catalyst-bed heater state (12 W, EPS prop line) \| — \| — \| On request \| — \|
- T L281: \| tcs.temp_thruster \| °C \| Thruster catalyst-bed temperature (propulsion arm interlock >= 180 C) \| — \| — \| On request \| — \|
- B L434: \| prop.arm_inhibit_mask \| — \| Bitmask of interlocks blocking arm: b0 catbed, b1 tank P, b2 propellant, b3 AOCS mode, b4 att err, b5 SoC, b6 phase, b7 
- B L441: \| prop.catbed_temp \| °C \| Catalyst-bed temperature (mirror of tcs.temp_thruster) \| −20 to 300 \| −30 to 350 \| PROP \| CTG-028 \|
- B L446: \| prop.latch_a_state \| — \| Latch valve branch A: 0=closed, 1=open, 2=fault \| — \| — \| PROP \| — \|
- B L447: \| prop.latch_b_state \| — \| Latch valve branch B: 0=closed, 1=open, 2=fault \| — \| — \| PROP \| — \|
- B L448: \| prop.power_draw \| W \| Live propulsion power draw (valves while armed/firing + catbed heater) — the EPS prop line bills this \| — \| — \| On request \| —
- B L453: \| prop.tank_pressure \| bar \| Tank/feed pressure (blowdown 22.00 -> 9.33 bar) \| 6 to 24 \| 4 to 26 \| PROP \| CTG-028 \|
- T L456: \| prop.total_on_time \| s \| Cumulative thruster on-time \| — \| — \| PROP \| — \|
- B L498: \| prop.catbed_ready_eta \| s \| Time until catbed temperature reaches interlocks.catbed_min_c at the current archive heat-up slope \| — \| — \|
- B L681: \| PROP_CATBED_UNDERTEMP \| PROP \| Medium \| Catalyst bed below minimum while armed/firing \| — \|
- B L682: \| PROP_CATBED_OVERTEMP \| PROP \| High \| Catalyst bed over temperature limit \| — \|
- B L683: \| PROP_VALVE_FAULT \| PROP \| High \| Latch valve fault (stuck) — CTG-028: isolate and bound remaining dv \| — \|
- B L685: \| PROP_UNDERPERFORMANCE \| PROP \| Medium \| Thrust below prediction (catbed poisoning / feed restriction) \| — \|
- B L741: \| 37 \| PROP Catbed Temperature Band \| prop.catbed_temp \| Absolute \| −20 \| 300 \| °C \| Warning \| — \| — \| CTG-028 \|
- B L742: \| 38 \| PROP Catbed Overtemp \| prop.catbed_temp \| Absolute \| −30 \| 350 \| °C \| Alarm \| — \| — \| CTG-028 \|
- B L781: \| 8003 \| Catalyst bed over temperature → abort the burn \| Event PROP_CATBED_OVERTEMP \| — \| PROP_ABORT \| TC[8,1] \| Yes \| — \|

### `books/O1-spacecraft-mission-operations/online/appendix_b_tm_fdir_fr.md`

- B L64: \| eps.pl_prop \| — \| Ligne d'alimentation propulsion (réchauffeur du lit catalytique + commandes de vannes ; DERNIÈRE dans l'ordre de délestage) \| — \| 
- B L257: \| tcs.htr_duty_thruster \| % \| Rapport cyclique du réchauffeur du lit catalytique du propulseur (Phase D : vrai réchauffeur de lit catalytique de 12 W)
- B L259: \| tcs.htr_thruster \| — \| État du réchauffeur du lit catalytique du propulseur (12 W, ligne prop. de l'EPS) \| — \| — \| Sur demande \| — \|
- B L281: \| tcs.temp_thruster \| °C \| Température du lit catalytique du propulseur (verrouillage d'armement de la propulsion >= 180 C) \| — \| — \| Sur demande \| — 
- B L434: \| prop.arm_inhibit_mask \| — \| Masque des verrouillages bloquant l'armement : b0 lit catalytique, b1 pression réservoir, b2 ergol, b3 mode AOCS, b4 err
- B L441: \| prop.catbed_temp \| °C \| Température du lit catalytique (copie de tcs.temp_thruster) \| −20 à 300 \| −30 à 350 \| PROP \| CTG-028 \|
- B L448: \| prop.power_draw \| W \| Consommation instantanée de la propulsion (vannes en armé/tir + réchauffeur du lit catalytique) — la ligne prop. de l'EPS l'im
- B L453: \| prop.tank_pressure \| bar \| Pression réservoir/alimentation (mode blowdown 22.00 -> 9,33 bar) \| 6 à 24 \| 4 à 26 \| PROP \| CTG-028 \|
- T L456: \| prop.total_on_time \| s \| Temps de fonctionnement cumulé du propulseur \| — \| — \| PROP \| — \|
- B L498: \| prop.catbed_ready_eta \| s \| Temps avant que la température du lit catalytique atteigne interlocks.catbed_min_c à la pente de chauffe archivée actuel
- B L681: \| PROP_CATBED_UNDERTEMP \| PROP \| Moyenne \| Lit catalytique sous le minimum en armé/tir \| — \|
- B L682: \| PROP_CATBED_OVERTEMP \| PROP \| Élevée \| Lit catalytique au-delà de la limite de température \| — \|
- B L685: \| PROP_UNDERPERFORMANCE \| PROP \| Moyenne \| Poussée inférieure à la prévision (empoisonnement du lit catalytique / restriction d'alimentation) \| — \|
- B L741: \| 37 \| PROP bande de température du lit catalytique \| prop.catbed_temp \| Absolu \| −20 \| 300 \| °C \| Avertissement \| — \| — \| CTG-028 \|
- B L742: \| 38 \| PROP surchauffe du lit catalytique \| prop.catbed_temp \| Absolu \| −30 \| 350 \| °C \| Alarme \| — \| — \| CTG-028 \|
- B L781: \| 8003 \| Surchauffe du lit catalytique → abandonner la poussée \| Événement PROP_CATBED_OVERTEMP \| — \| PROP_ABORT \| TC[8,1] \| Oui \| — \|

### `books/O1-spacecraft-mission-operations/review/AP.md`

- B L37: \| F1 \| `monitoring/s19_rules.yaml` \| The generator flags 5 rules whose action contradicts their description. 1002 "→ FPA cooler off" runs AOCS_CHECK_M

### `books/O1-spacecraft-mission-operations/review/C1.md`

- B L58: \| NOM-004 \| spread \| Y \| 2 \| **Number fixed.** Recomputed along-track drift Δx = 3·Δv·t (Clohessy–Wiltshire, whole orbits), T = 94.49 min: 500 m needs
- B L97: \| Arm interlocks \| catbed 180 °C, SoC 45 %, attitude error 2°, modes 4/5/9 \| prop.yaml \|
- B L98: \| Burn-time check \| 12.4 kg × 0.85 m/s / 0.33 N = 32 s \| prop.yaml \|

### `books/O1-spacecraft-mission-operations/review/C2.md`

- T L107: \| EMG-005 \| spread \| Y \| 56–57 \| COARSE_SUN commanded only if still in DETUMBLE \| Shed "≥ 15 W" (max 9.5 W). 6000 rpm. Source commands COARSE_SUN agai
- T L108: \| EMG-006 \| spread \| Y \| 58–59 \| Battery variant; OBC and thruster substitutions \| 32.1 V. Thruster heater "no switchable line" vs EMG-001 (prop line 
- T L156: \| Q8 \| **Thruster heater:** is it switched by the prop line (8), as EMG-001 says, or does it have no switchable line, as EMG-006 says? \|

### `books/O1-spacecraft-mission-operations/review/D1.md`

- B L33: \| F6 \| **Course text (week3) stale numbers and references**, not carried forward: CCSDS "660.0-G-3 PUS green book" and "520.0-G-4 Mission Operations R
- B L62: \| Thrust 0.33 N; Isp 220/196 s; ΔV 70.7 / 63 m/s ideal \| subsystems/prop.yaml; derived (log) \| 1, 2 \| yes \|
- B L63: \| Tank 560 cm³; blowdown 22 → 9.33 bar; thrust axis +X; LMP-103S/ADN \| subsystems/prop.yaml \| 2 \| not in log \|
- B L64: \| Arming interlocks: catbed ≥ 180 °C, tank 6–24 bar, ≥ 5 g, AOCS 4/5/9, att err ≤ 2°, SoC ≥ 45 %, phase ≥ 6, no eclipse burn; arm within 300 s of load

### `books/O1-spacecraft-mission-operations/review/D2.md`

- B L87: \| PROP_ARM: arm code required (value deliberately not printed); interlocks incl. catbed ≥ 180 °C \| Ch 6 §6.8.4 \| `tc_catalog.yaml` PROP_ARM descriptio

### `books/O1-spacecraft-mission-operations/review/D3.md`

- B L64: \| Prop: 0.4 kg LMP-103S/ADN, 12.0 kg dry, 0.33 N, Isp 220/196 s, 22 → 9.33 bar; arm window 300 s \| subsystems/prop.yaml \| 9 \|
- B L66: \| Interlocks: catbed ≥ 180 °C, 6–24 bar, ≥ 5 g, modes 4/5/9, att err ≤ 2°, SoC ≥ 45 %, phase ≥ 6, no eclipse burn; aborts 2°, 4 bar, 350 °C, 300 s \| p

### `books/O1-spacecraft-mission-operations/review/D4.md`

- B L47: \| 500 m along-track: 29.4 / 14.7 / **9.8 mm/s** at 1/2/3 orbits; 1.1 / 0.55 / 0.37 s thrust; 38 s per m/s \| D4_calc §D; prop.yaml thrust 0.33 N; wet 1

### `books/O1-spacecraft-mission-operations/review/D5.md`

- T L148: \| F1 \| **Four S19 rules dispatch a function that contradicts their description.** 1002 and 1003 trigger on event 0x0100 (EPS_MODE_CHANGE) and dispatch

### `books/O1-spacecraft-mission-operations/staging/ch19_phases_cards_en.md`

- T L697: 5. **A propulsion contingency card.** Write a contingency card, in full, for a 6U mission with cold-gas propulsion whose thruster fails to produce the

### `books/O1-spacecraft-mission-operations/staging/ch19_rehearsal_v1_en.md`

- T L390: 3. **Write a scenario.** Add a tenth scenario to the library of §19.5 for a mission with cold-gas propulsion — a thruster that fails to produce the co

### `books/O1-spacecraft-mission-operations/staging/fr/ch19_phases_cards_fr.md`

- T L697: 5. **Une fiche de contingence pour la propulsion.** Rédigez en entier une fiche de contingence pour une mission 6U dotée d'une propulsion à gaz froid 

### `books/O1-spacecraft-mission-operations/staging/fr/ch19_rehearsal_v1_fr.md`

- T L390: 3. **Rédiger un scénario.** Ajoutez un dixième scénario à la bibliothèque du §19.5 pour une mission à propulsion à gaz froid — un propulseur qui ne fo

## books/O3-space-situational-awareness-analysis (1 files; B 0, E 0, T 4)

### `books/O3-space-situational-awareness-analysis/chapters/07b-separation.tex`

- T L124: $3000/(3\times0.05)=\SI{20000}{s}$, about 5.6~h. A Hall thruster giving
- T L126: cubesat's differential drag or micro-thruster at $a_t=\SI{2e-6}{m/s^2}$ needs about 9~h.
- T L229: A Starlink-class satellite and a university cubesat with a micro-thruster each face an
- T L234: weekend, a missed pass or a slower thruster puts it out of time.

## books/P2-rf-payloads (2 files; B 0, E 1, T 1)

### `books/P2-rf-payloads/chapters/01_rf_payloads_small_satellites.md`

- T L114: \| −X \| 0.0827 \| Body-mounted cells (0.060 m²); UHF beacon dipole root; thruster \|

### `books/P2-rf-payloads/chapters/09_microwave_radiometry.md`

- E L284: A cross-track scanner spins its reflector about the velocity vector. On EOSAT-1 the velocity direction is body +X (the thruster on the −X face fires a

## books/S1-spacecraft-structures (29 files; B 60, E 12, T 22)

### `books/S1-spacecraft-structures/CHANGES.md`

- T L233: covers the thruster and UHF dipole until deployment (O1, S8).
- B L453: - **S1-DR-07** [S1-DR-12] 560 cm³ tank does not fit a conventional PV in the 1U module (sphere 102.3 mm; largest sphere /

### `books/S1-spacecraft-structures/EOSAT1_EXTENSIONS.md`

- E L181: \| Propulsion module, dry + propellant \| 1.15 + 0.40 \| `prop.yaml`, `tcs.yaml` \| (0, 0, +0.052) \| 1U module above the imager; nozzle at its lower edge 
- T L189: **Reasoning.** The layout respects every position the configs fix (imager on −Z centreline, thruster at the centre of
- T L288: \| S1-X5-02 \| Propulsion-module mount \| 6061-T6 mounting plate on four tubular struts, 8 mm OD × 1.0 mm wall, 30 mm long, on a 70 mm square; module cen
- B L364: **Reasoning.** The tank is a blowdown tank with no regulator (`prop.yaml`), so its highest pressure is the loaded tank at
- B L367: alarm band on `prop.tank_pressure` (0x0B01) is 4–26 bar (`monitoring/s12_definitions.yaml`), so the operators already treat

### `books/S1-spacecraft-structures/NUMBERS.md`

- E L28: \| H1b.1 \| CG, wet, body frame (origin at geometric centre) \| (0.0, −5.1, +0.4) \| mm \| C, X (E-10) \| Layout table in E-10; masses from `tcs.yaml`, `pro
- E L31: \| H1b.4 \| CG offset from the thrust line (thruster on −X at y = z = 0, thrust +X) \| 5.2 \| mm \| C \| As H1b.1 \| `prop.yaml` `thrust_offset_mm` = 5.0 mm;
- B L455: \| N8.42 \| P8.6 propellant spent: modes 1–5; Σ m_eff \| 122.5, 128.0, 271.2, 339.5, 554.5; 10.865 \| Hz; kg \| C \| 8F \| Σ drops by 0.400 kg \|
- B L785: \| 12.1 \| Liquid volume / ullage at loading \| 322.6 / 237.4 \| cm³ \| C \| `prop.yaml` 0.400 kg, 1240 kg/m³, 560 cm³ \| `prop.yaml` comment states 323 cm³ 
- B L788: \| 12.4 \| MDP adopted \| 26.0 \| bar \| X (E-C12-1) \| `monitoring/s12_definitions.yaml` 0x0B01 alarm high 26.0 bar \| Envelopes 12.3 by 5 % \|
- B L793: \| 12.9 \| Sphere of 560 cm³: radius / diameter \| 51.13 / 102.3 \| mm \| C \| — \| (4/3)π(0.05113)³ = 560 cm³ \|
- B L795: \| 12.11 \| Cylinder (r = 40 mm) cylindrical length / overall \| 58.1 / 138.1 \| mm \| C \| — \| Volume recomputed: π r² L + (4/3) π r³ = 560 cm³ \|
- E L823: \| 12.30 \| Thrust-line offset wet / half / dry \| 5.16 / 5.24 / 5.47 \| mm \| C \| thruster (−50, 0, 0) mm \| H1b.4 5.2 mm; `prop.yaml` 5.0 mm \|
- B L826: \| 12.33 \| Torque BOL / EOL \| (0, −0.136, −1.697) / (0, +0.183, −0.743) \| mN·m \| C \| r × F \| `prop.yaml` 1.65 mN·m at 5.0 mm, 0.33 N: 0.33 × 5.14 = 1.7
- B L832: \| 12.39 \| Torque and 300 s momentum per mm offset at 0.33 N \| 0.33 / 0.099 \| mN·m / N·m·s \| C \| — \| — \|

### `books/S1-spacecraft-structures/PLAN.md`

- E L405: - WE 5.1 Thruster-support strut (prop module mount) under 10 g axial with 1.55 kg (`prop.yaml` dry 1.15 + 0.40).
- B L787: **Opening.** The structural questions that come from the units themselves: a 22 bar tank, a thruster that must point
- B L810: - WE 12.1 Tank: MEOP 22.0 bar, 560 cm³ (`prop.yaml`); proof and burst pressures with ECSS-E-ST-32-02 factors (read at
- B L814: - WE 12.3 Thrust-line offset 5.2 mm vs `prop.yaml` 5.0 mm (H1b.4); disturbance torque 0.33 N × 5.2 mm; what a 1 mm CG

### `books/S1-spacecraft-structures/SOURCES.md`

- B L18: \| ECSS-E-ST-32-02 \| ECSS, *Space engineering — Structural design and verification of pressurized hardware*, ECSS-E-ST-32-02C Rev.2, 15 October 2025. \|
- E L76: \| CARDIN-2021 \| J. Cardin, J. Hsu and J. Sorathia, "Proto-Flight Testing of a Green Monopropellant Integrated Propulsion System", AIAA/USU Conference 

### `books/S1-spacecraft-structures/analysis/00_baseline_check.py`

- T L108: # prop module 1.15 kg dry (+0.4 kg propellant, not dry); thruster node 50 J/K
- T L152: thr = np.array(geom["thrusters"][0]["position_m"])

### `books/S1-spacecraft-structures/analysis/CHANGES_ch06.md`

- T L20: covers the thruster and UHF dipole until deployment (O1, S8).

### `books/S1-spacecraft-structures/analysis/CHANGES_ch12.md`

- B L21: - **S1-DR-07** [S1-DR-12] 560 cm³ tank does not fit a conventional PV in the 1U module (sphere 102.3 mm; largest sphere /

### `books/S1-spacecraft-structures/analysis/EXTENSIONS_ch05.md`

- T L9: \| S1-X5-02 \| Propulsion-module mount \| 6061-T6 mounting plate on four tubular struts, 8 mm OD × 1.0 mm wall, 30 mm long, on a 70 mm square; module cen

### `books/S1-spacecraft-structures/analysis/EXTENSIONS_ch12.md`

- B L14: **Reasoning.** The tank is a blowdown tank with no regulator (`prop.yaml`), so its highest pressure is the loaded tank at
- B L17: alarm band on `prop.tank_pressure` (0x0B01) is 4–26 bar (`monitoring/s12_definitions.yaml`), so the operators already treat

### `books/S1-spacecraft-structures/analysis/NUMBERS_ch08.md`

- B L35: \| N8.42 \| P8.6 propellant spent: modes 1–5; Σ m_eff \| 122.5, 128.0, 271.2, 339.5, 554.5; 10.865 \| Hz; kg \| C \| 8F \| Σ drops by 0.400 kg \|

### `books/S1-spacecraft-structures/analysis/NUMBERS_ch12.md`

- B L11: \| 12.1 \| Liquid volume / ullage at loading \| 322.6 / 237.4 \| cm³ \| C \| `prop.yaml` 0.400 kg, 1240 kg/m³, 560 cm³ \| `prop.yaml` comment states 323 cm³ 
- B L14: \| 12.4 \| MDP adopted \| 26.0 \| bar \| X (E-C12-1) \| `monitoring/s12_definitions.yaml` 0x0B01 alarm high 26.0 bar \| Envelopes 12.3 by 5 % \|
- B L19: \| 12.9 \| Sphere of 560 cm³: radius / diameter \| 51.13 / 102.3 \| mm \| C \| — \| (4/3)π(0.05113)³ = 560 cm³ \|
- B L21: \| 12.11 \| Cylinder (r = 40 mm) cylindrical length / overall \| 58.1 / 138.1 \| mm \| C \| — \| Volume recomputed: π r² L + (4/3) π r³ = 560 cm³ \|
- E L49: \| 12.30 \| Thrust-line offset wet / half / dry \| 5.16 / 5.24 / 5.47 \| mm \| C \| thruster (−50, 0, 0) mm \| H1b.4 5.2 mm; `prop.yaml` 5.0 mm \|
- B L52: \| 12.33 \| Torque BOL / EOL \| (0, −0.136, −1.697) / (0, +0.183, −0.743) \| mN·m \| C \| r × F \| `prop.yaml` 1.65 mN·m at 5.0 mm, 0.33 N: 0.33 × 5.14 = 1.7
- B L58: \| 12.39 \| Torque and 300 s momentum per mm offset at 0.33 N \| 0.33 / 0.099 \| mN·m / N·m·s \| C \| — \| — \|

### `books/S1-spacecraft-structures/analysis/ch05_common.py`

- B L43: M_PROP = float(PROP["propellant_mass_kg"])     # 0.400 kg

### `books/S1-spacecraft-structures/analysis/ch12_mass_properties.py`

- T L8: authority), geometry.yaml (envelope, thruster position, wing panels), tcs.yaml (node masses).
- T L111: thr = np.array(geom["thrusters"][0]["position_m"])

### `books/S1-spacecraft-structures/analysis/ch12_tank.py`

- B L5: mass and density), monitoring/s12_definitions.yaml (0x0B01 alarm band), ECSS-E-ST-32-02C
- B L62: alarm_hi = max(d["high_limit"] for d in s12["s12_definitions"] if isinstance(d, dict) and d.get("param_id") == 0x0B01
- B L65: # ---- MDP: blowdown, no regulator -> highest pressure is the loaded tank at its hottest

### `books/S1-spacecraft-structures/analysis/review_independent_checks.py`

- B L135: # 11. Tank: sphere of 560 cm3 and the cylinder margin (WE 12.1)
- T L142: # thruster at (-50, 0, 0) mm pushing +X; dry CG (0, -5.31, -1.31) mm; tau = r x F, Z component = -(y_T - y_G) F

### `books/S1-spacecraft-structures/chapters/00_front_matter.md`

- T L14: It is volume S1 of the open space book series. It assumes the content of D1, *Concurrent Spacecraft Design*, in particular its treatment of the CubeSa
- B L32: One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat of 100 × 226 × 366 mm, with a dry mass of 12.0 kg and 0.400 kg of green mon
- T L36: The configuration fixes the masses, the envelope, the orbit, the unit list and the positions of the imager, thruster and star trackers. It does not fi

### `books/S1-spacecraft-structures/chapters/01_structures_in_the_life_of_a_spacecraft.md`

- E L25: The first job of a spacecraft structure is to carry every load the spacecraft meets without breaking, yielding or losing a unit. For EOSAT-1 the loads
- E L29: The third job is to hold geometry. EOSAT-1's imager must point within the attitude system's error budget, its star trackers must stay aligned with the
- B L54: EOSAT-1 is a 6U CubeSat with a body of 100 × 226 × 366 mm in its X, Y and Z axes (`geometry.yaml`). The deployment axis, along which the rails run and
- E L58: The configuration fixes some positions and leaves others free. The imager sits on the −Z centreline (`geometry.yaml` payload position at z = −0.183 m,
- B L331: 8. **Thrust-line offset.** The thrust offset of 5.0 mm in `prop.yaml` gives a disturbance torque of 1.65 mN·m at 0.33 N. What offset would double the 
- T L332: *Answer: 10.0 mm; thruster mounting position, propulsion-module bracket position, and unit mass and position errors that move the centre of gravity.*

### `books/S1-spacecraft-structures/chapters/02_launch_and_deployer_environments.md`

- B L62: > **Inputs.** Wet mass 12.40 kg (`prop.yaml`: 12.0 kg dry + 0.400 kg propellant). Limit load factors 10 g axial and 17 g lateral `[EXTENSION E-02]`, f

### `books/S1-spacecraft-structures/chapters/04_factors_margins_and_verification.md`

- B L240: > **Inputs.** Current best estimates (CBE) from the `tcs.yaml` nodes (structure 3.20 kg, body panels 1.49 kg, wings 2.14 kg, imager 1.10 kg, propulsio

### `books/S1-spacecraft-structures/chapters/05_beams_columns_frames.md`

- B L157: EOSAT-1's propulsion module is a 1U green-monopropellant unit of 1.15 kg dry plus 0.400 kg of propellant (`prop.yaml`), placed above the imager with i

### `books/S1-spacecraft-structures/chapters/06_plates_panels_sandwich.md`

- T L208: 2. *Coverage of the −X face.* The thruster is at the centre of the −X face and the UHF tape-spring dipole is on −X near $z = +0.15$ m (`geometry.yaml`

### `books/S1-spacecraft-structures/chapters/08_structural_dynamics.md`

- B L309: **8.6** How do the modes of WE 8.1 (X) change when the propellant is spent (0.400 kg removed from the propulsion module)?
- B L310: *Answer:* the wing modes stay at 122.5 and 128.0 Hz; the coupled imager and module modes rise from 268.8 and 327.3 Hz to 271.2 and 339.5 Hz; the box m

### `books/S1-spacecraft-structures/chapters/11_mechanisms_deployables.md`

- T L73: The arrangement has consequences for the mechanisms. The −Y wing's stack covers the −X face, which carries the thruster and the UHF tape-spring dipole

### `books/S1-spacecraft-structures/chapters/12_accommodation.md`

- B L5: Chapters 5 to 11 sized members, panels, joints and mechanisms against loads that come from outside: the launcher, the dispenser and the release of the
- B L51: ### 12.1.2 The maximum design pressure of a blowdown tank
- B L53: EOSAT-1's propulsion module is a blowdown system: the tank is loaded with 0.400 kg of an ADN-based green monopropellant and pressurised to 22.0 bar, a
- B L59: The configured tank holds 560 cm³; the propellant at 1240 kg/m³ occupies 322.6 cm³, leaving 237.4 cm³ of ullage, which matches the configuration comme
- B L65: The ullage gas at 22 bar stores 764 J if it expands isentropically to one atmosphere (nitrogen pressurant assumed, γ = 1.4), and 914 J at MDP. That is
- B L69: *Inputs.* MDP 26.0 bar (E-C12-1). Factors from Table 12.1: vessel 1.25 / 1.5; lines under 38 mm 1.5 / 4.0; other components 1.5 / 2.5. Tank volume 560
- B L75: **Figure 12.1** — EOSAT-1 tank pressure ladder: end-of-life blowdown pressure, loading pressure, the calculated 50 °C case, the adopted MDP, tank proo
- B L83: A 560 cm³ sphere has radius 51.13 mm, and the burst-critical wall is 0.105 mm. The diameter, 102.3 mm, is larger than the whole spacecraft in body X (
- B L85: *Cylinder with hemispherical heads.* A cylinder of radius $r$ carries a hoop stress $pr/t$, twice the sphere's, and an axial stress $pr/2t$; the heads
- B L93: *Packaging.* The configuration calls the propulsion system a 1U module (`prop.yaml`). The E-10 layout places it above the imager, so the tank, thruste
- B L107: **Design-review finding S1-DR-07 (register in Appendix E).** *The configured 560 cm³ tank does not fit a conventional metallic pressure vessel inside 
- B L155: **Figure 12.2** — EOSAT-1 CG, wet and dry, inside the CDS 6U CG box mapped to body axes. Left: Y–Z plane; right: X–Y plane. The two CGs differ by the 
- B L171: The propellant is the only mass that moves, and it moves from z = +52 mm (the module's centroid in E-10) to nowhere. As a fraction $\phi$ of the 0.400
- T L197: A thruster of force $\mathbf{F}$ applied at $\mathbf{r}_T$ produces a torque about the CG
- B L201: EOSAT-1's single thruster sits at the centre of the −X face, at (−50, 0, 0) mm, and pushes along +X (`geometry.yaml`, `prop.yaml`). Only the CG's y an
- B L211: *Inputs.* CG from WE 12.2; thruster at (−50, 0, 0) mm; thrust 0.33 N at 22.0 bar falling with tank pressure to 0.140 N at 9.33 bar (`prop.yaml`, $F = 
- T L233: **Design-review finding S1-DR-09.** *The configured 5.0 mm CG offset from the thrust line accumulates 6–8 times the wheels' Z momentum authority over 
- E L237: Whatever the outcome of S1-DR-09, the thrust-line offset is budgeted like any alignment: a list of independent contributors, each with its source and 
- B L335: \| Fit in 1U module \| Largest sphere 268 cm³, largest cylinder 318 cm³ against 560 cm³ \| S1-DR-07 \|
- T L343: **Verification statement.** The tank's strength is verified by the supplier's qualification (proof, cycling and design burst on dedicated articles) an
- B L348: - EOSAT-1's blowdown tank reaches 24.76 bar in an assumed 50 °C case; the book adopts the operations alarm limit, 26.0 bar, as MDP. Its proof and burs
- B L349: - Pressure does not size a small titanium tank: a cylindrical wall need only be 0.16 mm thick at burst and is set at 0.8 mm by manufacture. Packaging 
- B L363: 4. **Half tank.** Find the CG offset from the thrust line with half the propellant remaining, and the beginning-of-life torque it would produce if the
- E L367: 6. **Nozzle misalignment.** The nozzle of EOSAT-1's thruster is misaligned by 0.3° in the X–Y plane. Find the offset this adds to the thrust line at t
- T L382: - [CARDIN-2021] J. Cardin, J. Hsu and J. Sorathia, "Proto-Flight Testing of a Green Monopropellant Integrated Propulsion System", AIAA/USU Conference 

### `books/S1-spacecraft-structures/chapters/95_appendix_e_design_review_register.md`

- T L36: *Consequences.* The stowed stacks shade the ±X body cells until deployment (S3, O1); the −Y wing's stack covers the thruster and the UHF dipole on −X,
- B L94: *Finding.* The configured 560 cm³ tank (`prop.yaml`) does not fit a conventional metallic pressure vessel inside the configured 1U propulsion module.
- B L96: *Analysis.* A sphere of 560 cm³ is 102.3 mm in diameter, wider than the 100 mm spacecraft; in a clear envelope of about 90 × 90 × 80 mm the largest sp
- T L118: *Options.* (a) Segment each burn below the saturation time, with momentum dumps between segments; (b) rebalance the layout so the wet and dry CGs brac

### `books/S1-spacecraft-structures/figures/scripts/fig_s1_11_1_wing_mechanism.py`

- T L41: ax.text(-X / 2 - 14, 0, "−Y wing stack\n(covers the\n−X thruster)", fontsize=7, color=C[1], va="center", ha="right")

### `books/S1-spacecraft-structures/figures/scripts/fig_s1_12_1_pressure_ladder.py`

- B L14: rows = [("EOL blowdown", 9.33, "#bdbdbd"), ("BOL loaded, 20 °C", r["inputs"]["p_bol_bar"], "#6e6e6e"),

### `books/S1-spacecraft-structures/figures/scripts/fig_s1_12_3_cg_migration.py`

- B L23: ax.set_xlabel("propellant remaining (% of 0.400 kg)"); ax.set_ylabel("mm"); ax.legend(frameon=False, fontsize=8)

## books/S2-spacecraft-thermal-control (52 files; B 69, E 4, T 90)

### `books/S2-spacecraft-thermal-control/CHANGES.md`

- B L263: - Figures: `fig_S2_09_1_thermostat`, `fig_S2_09_2_sizing`, `fig_S2_09_3_catbed` (scripts in `figures/scripts/`).
- T L283: control element", contradicting §3.1's own note on the OBC and catalyst-bed heaters.
- B L467: (0.76 K/min) and is exceeded by every catbed preheat (14.4 K/min).

### `books/S2-spacecraft-thermal-control/EOSAT1_EXTENSIONS.md`

- B L27: \| Catalyst bed (`thruster`) \| per `tcs.yaml` hold 190 … 230 \| — \| configuration \|

### `books/S2-spacecraft-thermal-control/NUMBERS.md`

- T L429: \| T3 \| τ thruster, battery, prop \| 1199, 1800, 2467 s \| battery 540/0.30 = 1800 exact; OBC 315/(0.6 + 0.0543) = 481 \|
- B L616: \| Catbed authority, τ \| 287.8; 1199 \| K; s \| 12 W, 0.0417 W/K, 50 J/K \| tcs.yaml "~288 K" \|
- B L637: \| Catbed: t to 190 °C from +10 closed / two-node \| 1178 (19.6 min) / 1170 \| s \| τ ln form; solve_ivp, module free \| agree 0.7 % \|
- B L638: \| Catbed from 0 °C / −10 °C \| 1294 / 1424 \| s \| closed form \| — \|
- B L639: \| Catbed: module rise at 190; hold duty at 210 °C; energy to 190 \| 2.4 K; 69.5 %; 3.93 Wh \| — \| — \| initial slope 0.24 K/s \|
- B L949: \| Stuck-heater rate P/C: battery / OBC / catbed \| 0.89 / 0.76 / 14.4 K/min \| adiabatic upper bound \|
- B L957: \| Rate monitor 2.0 °C/min fires for: \| catbed only \| \|
- B L958: \| Heater power: MCS yellow/red high; S12 high; installed; battery+catbed \| 12.5 / 14 W; 24.5 W; 24 W; 20 W \| \|
- B L959: \| Unmonitored temperatures \| 0x0400–0x0405 (0x0409 mirrored at 0x0B05) \| \|
- B L985: #### Catbed preheat (`ch15_problems.py`)

### `books/S2-spacecraft-thermal-control/PLAN.md`

- T L396: thruster node and what it means for preheat time. (7) Series/parallel reduction of a three-path mount.
- T L434: - WE6.2 *Explicit stability.* Inputs: smallest node τ (thruster 50 J/K on 0.0417 W/K; FPA; panel_pz 108 J/K). Method:
- B L576: - WE9.4 *Catbed preheat.* Inputs: thruster C 50 J/K, G 0.0417 W/K, 12 W, hold 190/230 °C (`tcs.yaml`). Method:
- B L582: - Fig 9.3 Catbed preheat curve (`fig_S2_09_3_catbed.py`).
- B L860: a manoeuvre with catbed preheat in eclipse. (4) Write the thermal section of a handover document. (5) Diagnose a slow
- B L897: \| S5 *Orbit Determination, Control and Propulsion* \| Catbed heater and propellant limits \| Preheat times, propellant temperature predictions \|

### `books/S2-spacecraft-thermal-control/REVIEW.md`

- T L79: thruster 50), conductors, couplings and coatings, β range (−31.2 to −20.8° everywhere it is quoted), eclipse

### `books/S2-spacecraft-thermal-control/TOOLS.md`

- B L12: \| `sim/packages/smo-simulator/src/smo_simulator/models/tcs_basic.py` \| Heaters and thermostats (battery, OBC, catbed), heater duty telemetry, dissipat

### `books/S2-spacecraft-thermal-control/analysis/CHANGES_ch09.md`

- B L10: - Figures: `fig_S2_09_1_thermostat`, `fig_S2_09_2_sizing`, `fig_S2_09_3_catbed` (scripts in `figures/scripts/`).
- T L30: control element", contradicting §3.1's own note on the OBC and catalyst-bed heaters.

### `books/S2-spacecraft-thermal-control/analysis/CHANGES_ch15.md`

- B L21: (0.76 K/min) and is exceeded by every catbed preheat (14.4 K/min).

### `books/S2-spacecraft-thermal-control/analysis/NUMBERS_ch05.md`

- T L67: \| T3 \| τ thruster, battery, prop \| 1199, 1800, 2467 s \| battery 540/0.30 = 1800 exact; OBC 315/(0.6 + 0.0543) = 481 \|

### `books/S2-spacecraft-thermal-control/analysis/NUMBERS_ch09.md`

- B L33: \| Catbed authority, τ \| 287.8; 1199 \| K; s \| 12 W, 0.0417 W/K, 50 J/K \| tcs.yaml "~288 K" \|
- B L54: \| Catbed: t to 190 °C from +10 closed / two-node \| 1178 (19.6 min) / 1170 \| s \| τ ln form; solve_ivp, module free \| agree 0.7 % \|
- B L55: \| Catbed from 0 °C / −10 °C \| 1294 / 1424 \| s \| closed form \| — \|
- B L56: \| Catbed: module rise at 190; hold duty at 210 °C; energy to 190 \| 2.4 K; 69.5 %; 3.93 Wh \| — \| — \| initial slope 0.24 K/s \|

### `books/S2-spacecraft-thermal-control/analysis/NUMBERS_ch15.md`

- B L10: \| Stuck-heater rate P/C: battery / OBC / catbed \| 0.89 / 0.76 / 14.4 K/min \| adiabatic upper bound \|
- B L18: \| Rate monitor 2.0 °C/min fires for: \| catbed only \| \|
- B L19: \| Heater power: MCS yellow/red high; S12 high; installed; battery+catbed \| 12.5 / 14 W; 24.5 W; 24 W; 20 W \| \|
- B L20: \| Unmonitored temperatures \| 0x0400–0x0405 (0x0409 mirrored at 0x0B05) \| \|
- B L46: ## Catbed preheat (`ch15_problems.py`)

### `books/S2-spacecraft-thermal-control/analysis/appD_model_tables.json`

- T L6: "authority_thruster": 287.76978417266184

### `books/S2-spacecraft-thermal-control/analysis/appD_model_tables.md`

- T L20: \| thruster \| — \| — \| 50 \| 5 \| 0x0409 \|
- T L62: \| prop – panel_mx \| 0.3 \| thruster on -X \|
- T L63: \| thruster – prop \| 0.0417 \|  \|
- T L101: \| thruster \| thruster \| 12.0 \| 190.0 \| 230.0 \| 0.0417 \| 287.8 \| 0x041B / — \|

### `books/S2-spacecraft-thermal-control/analysis/appD_model_tables.py`

- T L23: "panel_mz": "0x0405", "obc": "0x0406", "battery": "0x0407", "thruster": "0x0409"}
- T L71: stat = {"battery": "0x040A / 0x040E", "obc": "0x040B / 0x040F", "thruster": "0x041B / —"}

### `books/S2-spacecraft-thermal-control/analysis/ch01_aft_bands.json`

- T L335: "thruster_node_mass": "not given (C = 50 J/K only); excluded",

### `books/S2-spacecraft-thermal-control/analysis/ch01_aft_bands.py`

- T L171: "thruster_node_mass": "not given (C = 50 J/K only); excluded",

### `books/S2-spacecraft-thermal-control/analysis/ch02_environment_cases.json`

- T L366: "thruster": {

### `books/S2-spacecraft-thermal-control/analysis/ch05_conductance.json`

- T L237: "thruster": {
- T L271: "P5_6_thruster_tau_s": 1199.0407673860911,

### `books/S2-spacecraft-thermal-control/analysis/ch05_conductance.py`

- T L246: p["P5_6_thruster_tau_s"] = tau_thr

### `books/S2-spacecraft-thermal-control/analysis/ch06_network.json`

- T L18: "thruster"
- T L36: "thruster": 50.0
- T L54: "thruster": 0.0
- T L11612: "thruster": [
- T L23166: "thruster": [
- T L24710: "thruster": {
- T L24732: "thruster": 9.880559019581824
- T L24799: "thruster": {
- T L24819: "thruster": 0.7502129417596102
- T L24897: "thruster": {
- T L24923: "thruster": 0.018526275616409293
- T L25026: "thruster": {
- T L25048: "thruster": 25.796154993633934
- T L25115: "thruster": {
- T L25135: "thruster": 0.06999631241941273

### `books/S2-spacecraft-thermal-control/analysis/ch06_stiffness.json`

- T L19: "thruster": 1199.0407673860911

### `books/S2-spacecraft-thermal-control/analysis/ch09_harness.json`

- T L9: "thruster": 0.0
- T L68: "thruster": 0.0
- T L127: "thruster": 0.0
- T L186: "thruster": 0.0
- T L245: "thruster": 0.0
- T L304: "thruster": 0.0
- T L363: "thruster": 0.0
- T L424: "thruster": 0.0
- T L483: "thruster": 0.0
- T L542: "thruster": 0.0
- T L601: "thruster": 0.0
- T L660: "thruster": 0.0
- T L719: "thruster": 0.0
- T L778: "thruster": 0.0

### `books/S2-spacecraft-thermal-control/analysis/ch09_heater_duty.json`

- T L20: "thruster": {

### `books/S2-spacecraft-thermal-control/analysis/ch09_heater_duty.py`

- B L4: WE9.1  heater authority P/G and recovery time constant C/G (battery, OBC, catbed),
- T L10: WE9.4  catalyst-bed preheat from +10 C to the 190 C hold: closed form and numerical.
- T L35: G_thr = h.node_g_sum("thruster")
- T L44: "thruster": {"P": P["thruster"], "G": G_thr, "authority_K": P["thruster"] / G_thr,
- T L45: "C": C["thruster"], "tau_s": C["thruster"] / G_thr},
- B L156: # ─── WE9.4 catbed preheat ─────────────────────────────────────────────────
- T L157: Cth, Gth, Pth = C["thruster"], G_thr, P["thruster"]
- T L161: # numerical: thruster + prop module (prop node free, coupled to structure held at +10 C)

### `books/S2-spacecraft-thermal-control/analysis/ch11_cases.json`

- T L15: "thruster": 0.0
- T L85: "thruster": 0.0
- T L155: "thruster": 0.0
- T L224: "thruster": 0.0
- T L293: "thruster": 0.0
- T L362: "thruster": 0.0

### `books/S2-spacecraft-thermal-control/analysis/ch13_chamber.json`

- T L270: "thruster": {

### `books/S2-spacecraft-thermal-control/analysis/ch13_stabilisation.json`

- T L18: "thruster": 26.652902767823093

### `books/S2-spacecraft-thermal-control/analysis/ch14_correlation.json`

- T L18: "thruster"
- T L65: "thruster": 26.652902767823093
- T L81: "thruster": 5.920738251789658
- T L97: "thruster": -7.390286932264075

### `books/S2-spacecraft-thermal-control/analysis/ch14_correlation.py`

- T L38: "battery", "ttc", "payload", "aocs", "prop", "thruster"]

### `books/S2-spacecraft-thermal-control/analysis/ch15_limits_audit.json`

- T L116: "thruster": {
- B L202: "battery_plus_catbed_W": 20.0

### `books/S2-spacecraft-thermal-control/analysis/ch15_limits_audit.py`

- B L90: "battery_plus_catbed_W": HEAT["battery"] + HEAT["thruster"]},
- B L93: [f"0x{p:04X}" for p in (0x0409,) if p not in lim and 0x0B05 not in lim]

### `books/S2-spacecraft-thermal-control/analysis/ch15_problems.json`

- T L63: "thruster": {
- B L77: "battery_plus_catbed_W": 20.0

### `books/S2-spacecraft-thermal-control/analysis/ch15_problems.py`

- B L14: # P15.3 catbed preheat from the prop-module temperature (nominal, +8 C) to 190 C

### `books/S2-spacecraft-thermal-control/analysis/review_independent_checks.json`

- B L46: "catbed": 14.399999999999999

### `books/S2-spacecraft-thermal-control/analysis/review_independent_checks.py`

- B L115: out["stuck_rate_K_per_min"] = {"battery": 8/540*60, "obc": 4/315*60, "catbed": 12/50*60}

### `books/S2-spacecraft-thermal-control/chapters/00_front_matter.md`

- B L30: One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg, flying a Sun-synchronous orbit at a mean altitu
- B L50: **The simulator.** The simulator in `sim/` flies EOSAT-1 with the same network the book analyses and publishes the temperatures an operator would see:

### `books/S2-spacecraft-thermal-control/chapters/01_thermal_control_lifecycle.md`

- B L30: **Mechanisms, propellants and structures.** Lubricants thicken in the cold; a monopropellant freezes or a catalyst bed must be preheated before firing
- T L192: - **Three heaters.** An 8 W battery heater with thermostat ON +5 °C / OFF +10 °C, a 4 W OBC survival heater at ON −10 °C / OFF −5 °C, and a 12 W catal
- E L198: The EOSAT-1 configuration holds monitoring limits (`mcs/limits.yaml`) but no allowable ranges, because limits are an operations product derived from a
- B L234: The open simulator in `sim/` flies EOSAT-1 with the same 16-node network that this book analyses. Its thermal telemetry, parameters 0x0400 to 0x0409 (

### `books/S2-spacecraft-thermal-control/chapters/02_orbital_thermal_environment.md`

- B L136: \| Thruster (catalyst bed) \| 50 \| 1199 \| 20.0 \| 896 s \|

### `books/S2-spacecraft-thermal-control/chapters/03_surfaces_coatings.md`

- T L225: - **Contamination.** Material outgassed from the spacecraft itself, or deposited by thrusters, condenses on cold surfaces and is darkened by ultraviol
- E L269: For a thermal engineer contamination control is part of the coating design. A radiator that sits next to an outgassing source, faces a thruster plume 

### `books/S2-spacecraft-thermal-control/chapters/05_conduction_contact.md`

- B L159: A node's thermal capacitance is $C = \sum m_i c_{p,i}$ in J/K. For EOSAT-1 the configuration builds every capacitance from a mass and a specific heat:
- B L173: *Results.* Figure 5.3. The panels respond in one to three minutes: −Z panel 81 s, +Y 110 s, −Y 131 s, +Z 142 s, −X 161 s, +X 184 s. The structure and 
- B L247: Each configured conductance now has a hardware reading that a reviewer can inspect: screw counts and pitches for the panels, standoff materials and co
- B L264: 6. **Catalyst bed.** The catalyst bed has $C$ = 50 J/K and a single conductor of 0.0417 W/K to the propulsion module (`tcs.yaml`). Compute its time co

### `books/S2-spacecraft-thermal-control/chapters/06_thermal_models.md`

- B L54: EOSAT-1's network has 16 nodes plus the controlled focal-plane node: the structure, six body panels, two wings, the OBC stack, the battery, the transp

### `books/S2-spacecraft-thermal-control/chapters/07_insulation_mli.md`

- T L133: *Spacers.* A separator between each pair of reflectors and between the reflectors and the covers, typically polyester or aramid net. Polyester net may

### `books/S2-spacecraft-thermal-control/chapters/09_heaters_thermostats.md`

- B L7: This chapter teaches heater design as a practising thermal engineer does it: size from a cold-case balance, express what a heater can and cannot do as
- B L72: **Inputs.** All from `subsystems/tcs.yaml`. Battery: heater 8.0 W; node capacitance 540 J/K (GomSpace BPX 0.5 kg at 900 J/kg·K plus a 0.1 kg aluminium
- B L84: \| Catalyst bed \| 12.0 \| 0.0417 \| 287.8 \| 50 \| 1199 \| not run (bed coupled only to the module) \|
- B L88: **Interpretation.** The battery heater has ample authority: 26.7 K is more than the 10–20 K by which the battery would otherwise sit below its thermos
- B L229: 1. Exempt the battery heater from the duty limits and limit only the OBC and catalyst-bed heaters (the catalyst bed is unpowered anyway once stage 3 o
- E L245: **Power lines and switching.** EOSAT-1's battery and OBC heaters each have their own switchable power-distribution line (lines 5 and 6, `htr_bat` and 
- T L261: - **Catalyst-bed heater (12 W, 190/230 °C hold).** Manual by default; it preheats the thruster for a manoeuvre (card NOM-013) and then holds the bed i
- T L265: ### 9.5.2 Worked example WE9.4: catalyst-bed preheat
- B L277: ![Figure 9.3](figures/out/fig_S2_09_3_catbed.png)
- T L279: **Figure 9.3** — Catalyst-bed preheat from +10 °C: closed form with the propulsion module held at +10 °C, and the two-node numerical solution with the
- B L308: \| Item \| Battery \| OBC \| Catalyst bed \|
- B L323: On EOSAT-1 the battery heater has 26.7 K of authority and runs at 54 % in the worst case on the conservative model, inside the 70 % rule. The BPX's ow
- B L341: 8. **Preheat from cold.** How long does EOSAT-1's catalyst bed take to reach 190 °C from −10 °C, and what installed power would bring that down to 15 

### `books/S2-spacecraft-thermal-control/chapters/12_obc_thermal_case.md`

- B L128: The author's ruling after the study was short: move the limits towards hardware, make the simulator cool down when less power is used, and if possible

### `books/S2-spacecraft-thermal-control/chapters/14_correlation.md`

- B L85: *Measurements.* Steady temperatures at 14 thermocouple nodes (six panels, structure, OBC, battery, transceiver, imager, AOCS, propulsion module, catal

### `books/S2-spacecraft-thermal-control/chapters/15_operations.md`

- B L40: \| Catalyst bed \| 12 \| 50 \| 14.4 \|
- B L90: **Unmonitored temperatures.** The six panel temperatures 0x0400–0x0405 carry no limits anywhere. They give the operator context, and a coating failure
- B L94: `tcs.yaml` defines a thermal-runaway rate threshold of 2.0 °C/min. Table 15.1 shows that a stuck battery heater heats at most 0.89 K/min and a stuck O
- T L98: The total heater power 0x0411 has an onboard S12 high limit of 24.5 W, set when the catalyst-bed heater made the installed heater power 24 W. The grou
- E L102: Operations change temperatures, and the planner has to know by how much before scheduling. On EOSAT-1, about 1 K of bus temperature per watt of intern
- B L146: The catalyst bed must reach +190 °C before a firing (`tcs.yaml` thruster heater hold 190/230 °C; card NOM-013 in O1). With C = 50 J/K on 0.0417 W/K to
- B L212: - **Cold soak.** A zone falls faster than its environment explains, with its heater on and at 100 % duty, because its mount has gone colder or its ins
- T L257: **15.3** Plan a manoeuvre with catalyst-bed preheat that falls in eclipse. Compute the preheat time and energy from a module temperature of +8 °C and 
- B L274: **15.6** Battery 0.89, OBC 0.76, catalyst bed 14.4 K/min (adiabatic bounds). Only the catalyst bed exceeds 2.0 °C/min, and only during normal preheats

### `books/S2-spacecraft-thermal-control/chapters/91_appendix_a_constants.md`

- T L72: \| Green monopropellant (ADN/HAN class) \| — \| 2000 \| `tcs.yaml` \|
- B L85: \| Catalyst bed \| hold +190 … +230 \| \| `tcs.yaml` \|

### `books/S2-spacecraft-thermal-control/chapters/94_appendix_d_eosat1_model.md`

- T L32: \| thruster \| — \| — \| 50 \| 5 \| 0x0409 \|
- T L74: \| prop – panel_mx \| 0.3 \| thruster on -X \|
- T L75: \| thruster – prop \| 0.0417 \|  \|
- T L113: \| thruster \| thruster \| 12.0 \| 190.0 \| 230.0 \| 0.0417 \| 287.8 \| 0x041B / — \|
- B L130: The TCS housekeeping structure (SID 3, every 60 s, `telemetry/hk_structures.yaml`) carries the six panel temperatures 0x0400–0x0405, the OBC 0x0406, t

### `books/S2-spacecraft-thermal-control/chapters/96_appendix_f_design_review_register.md`

- T L29: \| **S2-DR-15** \| The thermal-runaway rate threshold (2.0 °C/min) exceeds the largest physical rate of a stuck battery heater (0.89 K/min) and OBC heat
- T L30: \| **S2-DR-16** \| The ground limits on total heater power 0x0411 (yellow 12.5 W, red 14 W) predate the 12 W catalyst-bed heater: a routine preheat with

### `books/S2-spacecraft-thermal-control/figures/scripts/fig_S2_01_3_architecture.py`

- T L32: layout = {"panel_my": (0, 0, X, Z, "-Y\nSun\nside"), "panel_mx": (X, 0, Y, Z, "-X (thruster)"),
- B L78: box(7.4, 2.9, 2.4, 1.0, "thruster 50 J/K\ncatbed 12 W")

### `books/S2-spacecraft-thermal-control/figures/scripts/fig_S2_05_1_network_graph.py`

- T L43: "payload": (0.9, -2.1), "aocs": (-0.8, -1.45), "prop": (1.5, -0.9), "thruster": (3.0, -1.6)}

### `books/S2-spacecraft-thermal-control/figures/scripts/fig_S2_09_3_catbed.py`

- T L2: """Fig 9.3: catalyst-bed preheat from +10 C, closed form and two-node numerical
- B L22: ax.set_xlabel("Time after HEATER_THRUSTER on (min)"); ax.set_ylabel("Catalyst bed (°C)")
- B L26: fig.savefig(ROOT / "figures/out/fig_S2_09_3_catbed.png", dpi=200, facecolor="white")

## books/S3-spacecraft-power-systems (11 files; B 9, E 5, T 8)

### `books/S3-spacecraft-power-systems/PLAN.md`

- B L648: - WE12.4 *Manoeuvre.* Inputs: prop.yaml catbed 12 W, valves 2 W, 20 min preheat, 32 s burn. Result: per-orbit cost
- B L854: \| S5 *Orbit Determination, Control and Propulsion* \| Orbit (note N1 on altitude vs mean motion), manoeuvre power profile (catbed 12 W, valves 2 W) \| M

### `books/S3-spacecraft-power-systems/analysis/ch10_trip_levels.py`

- B L62: "prop": (prop["catbed_heater_w"] + prop["valve_power_w"], prop["catbed_heater_w"] + prop["valve_power_w"],
- B L63: "prop.yaml catbed 12 + valves 2 W"),

### `books/S3-spacecraft-power-systems/analysis/ch12_budget.py`

- B L10: prop.yaml (catbed 12, valves 2), simulation.yaml (heaters 8 / 4).
- B L13: orbit; manoeuvre: 1200 s catbed preheat with valve electronics, then a 32 s
- B L71: "Catbed heater 1200 s (12 W)": 12.0 * PREHEAT_S / T,

### `books/S3-spacecraft-power-systems/analysis/data/jacklin2019_appendixA.txt`

- T L366: microthrusters could not be
- T L518: in 2015 using RCS thrusters
- T L1026: failure of ion thrusters.

### `books/S3-spacecraft-power-systems/analysis/out/ch10_trips.json`

- B L151: "source": "prop.yaml catbed 12 + valves 2 W",

### `books/S3-spacecraft-power-systems/analysis/out/ch12_budget.json`

- B L11: "Catbed heater 1200 s (12 W)": 2.54000508001016,

### `books/S3-spacecraft-power-systems/chapters/07_battery_design_safety.md`

- E L269: 7. **Inhibits for a propulsive CubeSat.** EOSAT-1's propulsion line carries a catalyst-bed heater and valve drivers (prop.yaml). Using the logic of §7

### `books/S3-spacecraft-power-systems/chapters/10_distribution_protection_emc.md`

- E L75: **Inputs.** Trip levels and the 50 ms trip time from `simulation.yaml eps.overcurrent`. Worst-case line powers from eps.yaml (computer 6 W, receiver 1
- T L100: - **Two trips are tight.** The AOCS line trips at 1.28 times its FINE_POINT average and the propulsion line at 1.37 times the catalyst-bed heater plus

### `books/S3-spacecraft-power-systems/chapters/12_energy_budgets.md`

- E L25: EOSAT-1's peak draw, with every line at its worst-case power at once, is 80.0 W (Chapter 10, Table 10.1). No mode ever does that: the propulsion catal
- T L113: \| Catalyst-bed heater, 1200 s at 12 W \| 2.540 \|
- E L126: **Worked example 12.4: a drag make-up manoeuvre.** The propulsion line carries the catalyst-bed heater (12 W) and the valve electronics (2 W) (prop.ya
- T L257: - An imaging orbit with three captures costs 26.5 W and a manoeuvre orbit 25.8 W; the FPA cooler is most of the imaging increment and the catalyst-bed

### `books/S3-spacecraft-power-systems/chapters/13_modelling_simulation.md`

- T L120: Loads are billed line by line from the configuration and from the live state of the other models: the AOCS publishes its mode power, the TCS its heate

### `books/S3-spacecraft-power-systems/chapters/15_design_to_operations.md`

- T L198: - **manoeuvre scheduling**: no catalyst-bed preheat in the same orbit as the FPA cooler, which would raise that orbit's load to 29.5 W (Chapter 12);
- E L246: EOSAT-1's disposal is by perigee lowering with its own propulsion, flown as six burns before passivation (Chapter 12, §12.2.5; prop.yaml). For the EPS

## books/S4-attitude-determination-control (18 files; B 13, E 8, T 16)

### `books/S4-attitude-determination-control/CHANGES.md`

- B L78: - **S4-DR-04 (provisional).** The simulator's aerodynamic centre-of-pressure offset is along +X (the flow), so the aerodynamic torque in NOMINAL is < 
- T L113: - Plan deviations: WE6.2 (three-of-four) is a section with Table 6.2 rather than a numbered worked example; the plan's `06_slew_sizing.py` and `sim_be
- T L160: - Wrote `chapters/09_magnetic_control.md` (about 7 150 words): B-dot law and energy proof, what B-dot cannot damp (field-aligned rate), closed-form an

### `books/S4-attitude-determination-control/NUMBERS.md`

- B L371: \| One wing failed: torque about Z at BOL \| 9.47 mN m \| 0.33 N × 28.7 mm \| — \|
- T L543: ### Friction, thruster and problems

### `books/S4-attitude-determination-control/PLAN.md`

- E L268: 6. Thrust-misalignment torque for EOSAT-1's thruster (`prop.yaml`) with a 1 mm offset: can the wheels hold attitude during a burn?
- T L366: - 6.4 Thrusters for attitude: a short note
- T L529: - 9.5 Thruster unloading: a short note

### `books/S4-attitude-determination-control/analysis/CHANGES_ch04.md`

- B L9: - **S4-DR-04 (provisional).** The simulator's aerodynamic centre-of-pressure offset is along +X (the flow), so the aerodynamic torque in NOMINAL is < 

### `books/S4-attitude-determination-control/analysis/CHANGES_ch06.md`

- T L7: - Plan deviations: WE6.2 (three-of-four) is a section with Table 6.2 rather than a numbered worked example; the plan's `06_slew_sizing.py` and `sim_be

### `books/S4-attitude-determination-control/analysis/CHANGES_ch09.md`

- T L5: - Wrote `chapters/09_magnetic_control.md` (about 7 150 words): B-dot law and energy proof, what B-dot cannot damp (field-aligned rate), closed-form an

### `books/S4-attitude-determination-control/analysis/NUMBERS_ch04.md`

- B L95: \| One wing failed: torque about Z at BOL \| 9.47 mN m \| 0.33 N × 28.7 mm \| — \|

### `books/S4-attitude-determination-control/analysis/NUMBERS_ch06.md`

- T L70: ## Friction, thruster and problems

### `books/S4-attitude-determination-control/analysis/ch06_actuators.py`

- E L277: # Thruster misalignment (prop.yaml: 5.72 m/s burns, 0.33 -> 0.14 N). Mass at the start of

### `books/S4-attitude-determination-control/analysis/ch13_sim_burn.py`

- B L6: one 5.72 m/s burn [ASSUMPTION: constant thrust during the burn, no blowdown]:
- B L7: beginning of life 0.33 N x 5 mm = 1.65 mN m and end of life 0.14 N x 5 mm =

### `books/S4-attitude-determination-control/analysis/review_independent_checks.py`

- B L124: show("8b time to fill 73.4 mN m s at 0.33 N x 5 mm (s)", 73.4e-3 / (0.33 * 0.005), 44.5, "s")

### `books/S4-attitude-determination-control/chapters/01_aocs_requirements_architecture.md`

- T L5: A spacecraft that carries an imager, an antenna or a solar array has to point it. The attitude and orbit control subsystem (AOCS) is the part of the s
- E L221: **Figure 1.3** — EOSAT-1 in its body frame with the wings deployed at drive angle 0°. The star-tracker boresights (ST1 on +Z, ST2 canted 45° towards +
- T L225: Several features of the layout matter later in the book. Both trackers sit on the zenith face so that neither sees the Earth in the nominal attitude; 

### `books/S4-attitude-determination-control/chapters/04_environment_disturbances.md`

- E L5: The AOCS exists to hold an attitude against torques it did not choose. In low Earth orbit four environmental torques act on every spacecraft: the grav
- B L194: Internal torques arise inside the spacecraft or from its own emissions. Propellant slosh, mechanism motion (the solar-array drive, a filter wheel), ou
- B L198: EOSAT-1's single thruster on the −X face fires along +X body, and `prop.yaml` sets its line of thrust 5 mm from the centre of mass, the configuration 
- E L206: The constraint can be stated as a requirement on the offset or on the burn. To keep one 5.72 m s⁻¹ burn within 70 % of the Y envelope, the offset must
- B L296: \| Aerodynamic \| 0.229 µN m (configured ρ) \| < 0.33 nN m \| 0.229 µN m about Y \| secular about pitch when offset across the flow \|

### `books/S4-attitude-determination-control/chapters/06_actuators.md`

- E L5: An AOCS can only point a spacecraft by exchanging angular momentum: between the body and a set of spinning wheels inside it, or between the spacecraft
- T L189: ## 6.4 Thrusters for attitude: a short note
- B L191: Small spacecraft rarely use thrusters for attitude control, but most that carry propulsion meet thrusters as an attitude **disturbance**. A thruster w
- T L254: **S4-DR-05 — Thrust-axis alignment for disposal burns (continued from Section 4.6.1).** *Finding.* Each 5.72 m/s burn delivers 70.1 mN m s of angular 
- E L262: A reaction wheel stores momentum up to $I_w\omega_{\max}$ and exerts torque through its motor; EOSAT-1's 30 mN m s wheels in a 30° pyramid give 73.4 m

### `books/S4-attitude-determination-control/chapters/09_magnetic_control.md`

- T L269: ## 9.5 Thruster unloading: a short note
- E L271: Spacecraft with reaction-control thrusters can unload momentum with a pair of thruster pulses, at a cost in propellant and a small orbit perturbation.

### `books/S4-attitude-determination-control/chapters/13_software_simulation_vv.md`

- B L215: **Inputs.** Thrust-misalignment torque about body Y as the propulsion model publishes it (telemetry 0x0B17, $F d$): 1.65 mN m at the beginning-of-life
- T L225: **Design-review finding S4-DR-25 — the attitude control law cannot hold a burn attitude.** *Observation:* with the configured thrust offset, NOMINAL a

### `books/S4-attitude-determination-control/chapters/96_appendix_design_review_register.md`

- B L20: \| S4-DR-04 \| 4 (§4.3.3) \| The simulator's aerodynamic centre-of-pressure offset lies along the flow, so the model has no secular drag torque \| Aerodyn

### `books/S4-attitude-determination-control/figures/scripts/fig_S4_01_3_unit_layout.py`

- T L66: th = g["thrusters"][0]
- T L67: arr(th["position_m"], [-1, 0, 0], C["a4"], "thruster plume (−X)")

## books/S5-orbit-determination-control-propulsion (82 files; B 562, E 37, T 137)

### `books/S5-orbit-determination-control-propulsion/CHANGES.md`

- B L37: an independent check (SGP4 node drift, blowdown integration, numerical drag and two-body integrations,
- B L41: drag make-up to ≈ 27.6 m/s per year; EOSAT-1's thruster matches no catalogue LMP-103S unit; MEOP is
- B L75: requirement with margins, which removes the +1.6 m/s blowdown margin. Options in §1.4.1; to be closed in Ch 5/10.
- B L291: - Scripts: `ch09_common.py` (shared constants, config reader, blowdown model; also used by Ch 10–12),
- B L319: 110.6 m/s against 65.8 m/s. Options quantified (Table 10.3): keep configured value (needs an attitude/array justification);
- B L321: blowdown, power roughly halves — S3 to confirm); one-year maintenance then passive decay (E, closes). Break-even B is
- B L322: 67.3/71.2/74.3 kg/m² (mean/blowdown/floor capability). Natural lifetime with tracking wings scales to 1.37 yr (mean) —
- B L324: - **S5-DR-32 — Unusable propellant.** The capability (65.8 m/s) counts the 5 g that the `prop_min_g` interlock refuses to
- B L325: burn; removing it costs 0.80 m/s and halves the blowdown margin to +0.84 m/s. Remedy: unusable-propellant line, or a
- B L358: the blowdown), two worked examples (capability and total impulse; what the datasheet implies about the chamber),
- B L361: - Plan deviation: worked example (b) (ideal Isp of LMP-103S products) could not use published chamber temperature and molar
- T L366: longest firing; Busek BGT-X5: ASCENT "45 % greater density" and "10 % higher Isp" than hydrazine. SOURCES.md entries
- B L369: verify against an open property database (e.g. NIST WebBook) before the final edition. Blowdown integrated total impulse
- B L376: (blowdown isothermal/adiabatic; preheat time and energy; thrust-offset momentum; tank pressure against temperature; trade for
- B L377: 64.1 m/s), Tables 13.1–13.4, Figures 13.1–13.3, verification note, summary, 9 problems with answers.
- B L378: - Scripts: `ch13_blowdown.py`, `ch13_interfaces.py` (preheat, momentum, trade), `ch13_problems.py`; NUMBERS_ch13.md.
- B L379: Figures: `fig_s5_13_1_schematic`, `fig_s5_13_2_blowdown`, `fig_s5_13_3_momentum` (PLAN's 13.3 trade figure replaced by
- B L381: - Plan deviations: PLAN script names `13_blowdown.py`, `13_trade.py`, `13_preheat_energy.py` → `ch13_blowdown.py` and
- T L383: of the flat 12 W × 20 min only. Trade uses the ENPULSION NANO R3 instead of ECAPS 1N alone (ECAPS 1N is a thruster, not a module).
- B L390: - **S5-DR-11** MEOP undefined: with 22.0 bar at 20 °C [A], 24 bar arm interlock reached at 41.9 °C, 24.76 bar at 50 °C.
- B L428: - **S5-DR-13** Pressurant cannot be passivated: diaphragm [X8] traps 9.33 bar/1306 J after depletion (above 0.69 MPa PV
- B L443: - **S5-DR-14** The two latch valves are parallel branches (one inhibit), and latch A is open at power-on in `prop_basic`; hardware
- B L448: - `91_appendix_a_constants.md`, `92_appendix_b_derivations.md` (Gauss, J₂ rates, CW and 3Δv·t, 2D Pc, blowdown, spiral,

### `books/S5-orbit-determination-control-propulsion/EOSAT1_EXTENSIONS.md`

- B L12: \| X4 \| Thruster model identity, minimum impulse bit, misalignment \| "scaled LMP-103S thruster" (generic), minimum on-time 0.10 s, impulse bit ≥ 0.033 
- T L60: ## X4 — Thruster identity, minimum impulse bit, misalignment
- B L62: - **Proposed value.** Describe EOSAT-1's thruster as a generic LMP-103S thruster scaled to 0.33 N at
- B L63: 22 bar (keeping `prop.yaml` exactly), with the Bradford ECAPS 1N HPGP named as the nearest real unit for
- B L66: - **Reasoning.** No catalogue thruster matches 0.33 → 0.14 N over 22 → 9.33 bar ([ECAPS-1N]: 0.25–1 N over
- B L67: 4.5–22 bar; [ECAPS-100mN]: 30–100 mN over 2.3–4.5 bar). The book must not imply a real product with
- T L71: monopropellant valves and integration tolerances, to be checked against a public valve datasheet.
- B L86: - **Proposed value.** MEOP = 22.0 bar (the BOL pressure of `prop.yaml`, at the qualification hot
- B L89: before use. Three inhibits to activation per [CDS-14.1] §2.1.4 (latch valve A, latch valve B and the
- B L93: - **Consistency.** The interlock list in `prop.yaml` (catbed ≥ 180 °C, tank 6–24 bar, …) is operational and
- E L116: No new EOSAT-1 extension is defined by Chapters 1–4. Chapter 1 uses X3 (OD accuracy) and X4 (thruster identity) and
- B L162: \| X-ch12-1 \| Thruster nozzle area ratio \| 100 \| As the nearest real LMP-103S unit, [ECAPS-1N] \| estimate, consistent with X4 \|
- B L163: \| X-ch12-2 \| Chamber pressure at BOL \| 15 bar \| ~70 % of 22 bar inlet after feed/injector losses \| `[ASSUMPTION]`; gives throat 0.38 mm, exit 3.8 mm \|
- B L171: \| X8 \| Propellant management device of the EOSAT-1 tank \| Elastomeric diaphragm, positive expulsion, no gas-side vent \| `prop.yaml` defines tank volum
- B L172: \| X6 (update) \| Pressure verification levels \| Factors read from ECSS-E-ST-32-02C Rev.2 Table 4-1: tank (PV) proof 1.25 × MDP, burst 1.5 × MDP; lines 
- B L173: \| X-ch13-1 \| Tank loading temperature for the 22.0 bar BOL pressure \| 20 °C \| Needed to relate pressure to temperature (MEOP, Ch 13 WE 13.4); not in t
- B L174: \| X-ch13-2 \| LMP-103S volumetric thermal expansion \| 5 × 10⁻⁴ K⁻¹ \| Between water and methanol; adds 0.5 bar at 50 °C \| `[ASSUMPTION]`, supplier data 

### `books/S5-orbit-determination-control-propulsion/NUMBERS.md`

- B L21: \| H2a \| Δv capability, rocket equation at mean Isp 208 s \| 66.9 \| m/s \| C \| `prop.yaml` m_dry 12.0, m_p 0.400, Isp 220/196 s \| prop.yaml quotes 66.9 m
- B L22: \| H2b \| Δv capability, blowdown integrated \| 65.8 \| m/s \| C \| tank 560 cm³, 22.0 → 9.33 bar isothermal, F ∝ P, Isp linear in P \| prop.yaml quotes 65.8
- B L23: \| H2c \| Total impulse (mean Isp) / total firing time \| 816 / 4055 \| N s / s \| C \| as H2b \| 0.400 kg × 208 s × g₀ = 816 N s; mean thrust ≈ 816/4055 = 0
- B L26: \| H5a \| Δv required, 2-year mission + disposal \| 64.14 \| m/s \| C \| lines of prop.yaml: drag 2 × H3a, SMA/LTAN 3.0, CAM 0.6, commissioning 1.0, e-contr
- B L27: \| H6a \| Along-track Δv for 500 m separation one orbit after the burn \| 29.4 \| mm/s \| C \| T = 5669 s from the TLE; \|Δy\| = 3 Δv t \| numerical two-body i
- B L62: 4. **Thruster against real hardware.** EOSAT-1's 0.33 N at 22 bar falling to 0.14 N at 9.33 bar matches no
- B L63: catalogue LMP-103S thruster: the ECAPS 1N HPGP gives 0.25–1 N over 4.5–22 bar inlet, the 100 mN unit
- B L102: \| Δv capability, blowdown integrated \| 65.79 \| m/s \| C \| 00_baseline_check h2 \| prop.yaml 65.8; lies inside the bounds \|
- B L105: \| End pressure \| 9.33 \| bar \| C \| isothermal blowdown \| prop.yaml 9.33 \|
- B L262: \| Plane change bought by 66.9 m/s \| 0.503 \| deg \| ch04_injection \| — \|
- B L407: \| OPM: duration at 0.33 N; Δm at 220 s \| 31.9 s; 4.88 g \| – \| C \| P8.6 \| – \|
- B L433: \| 9-5 \| Burn time 1 km, BOL, constant thrust \| 20.7 \| s \| C \| `ch09_impulsive.py` → `burn_time_1km/t_bol_const_s` \| 12.40 kg, 0.33 N \| blowdown integr
- B L435: \| 9-7 \| Planner 0.85 m/s burn duration, BOL blowdown \| 32.2 \| s \| C \| `ch09_impulsive.py` → `planner_085/t_bol_blowdown_s` \| activity_types.yaml 0.85 
- B L438: \| 9-10 \| Fraction of 66.9 m/s capability \| 0.099 \| – \| C \| `ch09_impulsive.py` → `inc_005/fraction_of_66p9` \| H2a \| — \|
- B L446: \| 9-18 \| Loss in a, 32.2 s burn, inertial, integrated \| 0.0053 \| % \| C \| `ch09_finite_burn.py` → `arc_table/0/loss_a_inertial_num_pct` \| 0.33 N, 220 s
- B L449: \| 9-21 \| Disposal burn 6 duration \| 449.5 \| s \| C \| `ch09_finite_burn.py` → `disposal_burns/5/t_s` \| blowdown \| prop.yaml 320–480 s \|
- B L450: \| 9-22 \| Propellant left after disposal \| 0.0436 \| kg \| C \| `ch09_finite_burn.py` → `disposal_burns/5/m_p_after_kg` \| blowdown \| prop.yaml 0.044 kg; c
- B L456: \| 9-28 \| Offset torque BOL \| 1.65 \| mN m \| C \| `ch09_execution_error.py` → `offset_torque_mNm` \| 5 mm, 0.33 N \| prop.yaml 1.65 \|
- B L478: \| 10-6 \| Capability, blowdown \| 65.79 \| m/s \| C \| `ch10_budget.py` → `cap_blowdown` \| integrated \| H2b 65.8 \|
- B L479: \| 10-7 \| Capability, blowdown to 5 g floor \| 64.99 \| m/s \| C \| `ch10_budget.py` → `cap_blowdown_5g_floor` \| prop_min_g 5 \| hand check 196 g0 ln(12.005
- B L480: \| 10-8 \| Margin, mean / blowdown / floor \| 2.74 \| m/s \| C \| `ch10_budget.py` → `margin_mean` \| — \| see also margin_bd 1.64, margin_floor 0.84 \|
- B L491: \| 10-19 \| Break-even drag, blowdown \| 8.27 \| m/s/yr \| C \| `ch10_sensitivity.py` → `breakeven_blowdown/drag_per_yr_max` \| other lines held \| k_max 1.09
- B L498: \| 10-26 \| Option D margin, blowdown \| -0.86 \| m/s \| C \| `ch10_sensitivity.py` → `options_margin_bd/D_body_only_feathered_with_disposal` \| B 68.1 \| — \|
- B L519: \| 11-3 \| Burn time 29.4 mm/s BOL \| 1.10 \| s \| C \| `ch11_cam_sizing.py` → `burn_time_bol_s` \| 12.4 kg, 0.33 N \| — \|
- B L553: \| 12-4 \| Total impulse, mean Isp \| 816 \| N s \| C \| `ch12_rocket_eq.py` → `I_total_mean_Ns` \| 0.400 kg \| H2c \|
- B L554: \| 12-5 \| Total impulse, blowdown integrated \| 803 \| N s \| C \| `ch12_rocket_eq.py` → `I_total_blowdown_Ns` \| blowdown \| mass-averaged Isp 204.6 s expla
- B L555: \| 12-6 \| Firing time, blowdown \| 4055 \| s \| C \| `ch12_rocket_eq.py` → `t_fire_blowdown_s` \| — \| H2c 4055 \|
- B L559: \| 12-10 \| ρIsp LMP-103S (N s/L, low end) \| 2480 \| N s/L \| C \| `ch12_rocket_eq.py` → `rho_isp_lmp_Ns_per_L/low` \| 1240 kg/m³ \| ECAPS-1N 2480–2815 N s/L
- B L584: \| 13-1 \| Propellant volume / initial ullage \| 322.6 / 237.4 \| cm³ \| C \| `ch13_blowdown.py` → B1 \| prop.yaml \| 560 − 322.6 \|
- B L585: \| 13-2 \| Blowdown ratio; end pressure (isothermal) \| 2.36; 9.33 \| –; bar \| C \| B1 \| prop.yaml \| prop.yaml 9.33; NUMBERS H2b \|
- B L588: \| 13-5 \| Gas stored energy PV/(γ−1), BOL and EOL \| 1306 \| J \| C \| B2 \| — \| PV constant in isothermal blowdown (identical by construction; App. B.5) \|
- B L589: \| 13-6 \| Capability, total impulse, firing time (blowdown) \| 65.79; 803; 4055 \| m/s; N s; s \| C \| B3 \| 0.05 s steps \| H2b/H2c; ch12 803 N s \|
- B L612: Assumptions: `[ASSUMPTION: 22.0 bar set at 20 °C]`, `[ASSUMPTION: LMP-103S volumetric expansion 5e-4 /K]`, `[ASSUMPTION: module
- B L626: \| 14-3 \| Jet power of EOSAT-1 chemical thruster at BOL \| 356 \| W \| C \| E1 \| 0.33 N, 220 s \| — \|
- B L693: \| 16-5 \| Proof at 22 bar vs hot-case pressure \| 11 % above 24.76 bar \| — \| C \| 27.5/24.76 \| — \|

### `books/S5-orbit-determination-control-propulsion/PLAN.md`

- B L18: a zenith GPS receiver and a 1U LMP-103S blowdown module with one 0.33 N thruster, 0.400 kg of propellant,
- B L19: 66.9 m/s of capability against 64.1 m/s required (H2, H5). Every worked example uses the frozen
- B L75: - Worked examples added beyond the plan: Ch 4 (third-body inclination drift, frozen eccentricity, coverage), Ch 7 (station count, burn calibration), C
- T L80: **Status of the open questions below:** Q1 (drag area) open, now finding S5-DR-04, with S5-DR-01 and S5-DR-06 on the same drag model; Q2 (tools) open,
- B L113: (b) Read `prop.yaml`: m_dry 12.0 kg, m_p 0.400 kg, Isp 220/196 s → capability bounds 63.0–70.7 m/s and
- B L114: mean 66.9 m/s (H2a).
- T L384: - 7.7.3 After a burn: re-estimating the orbit and calibrating the thruster
- T L465: - 9.6.1 One thruster along +X and the 180° yaw for retrograde burns
- E L466: - 9.6.2 Catalyst-bed preheat, daylight, SoC and attitude interlocks (`prop.yaml` interlocks)
- B L472: (≈ 6.6 m/s) against the 66.9 m/s capability.
- B L499: - 10.1.2 Capability: rocket equation, blowdown, residuals
- B L507: 1.0, e-control 1.5, disposal 34.32; subtotal 55.5; +5 %; +10 % → 64.1 m/s against 66.9/65.8 m/s (H2, H3, H5).
- B L585: 70.7 m/s, H2a) and total impulse 816 N s (H2c). (b) Ideal Isp of LMP-103S decomposition products from a
- B L596: comparison of LMP-103S, ASCENT, butane, R134a, water; impulse bit; total impulse of the datasheet units;
- B L606: **Learning outcomes.** (1) Design a blowdown or regulated feed system and size tank, ullage and pressurant;
- B L607: (2) predict thrust and Isp through a blowdown; (3) compare cold gas, warm gas, monopropellant and green
- T L608: propellants for a mission; (4) define thermal, power and interlock interfaces of a monopropellant module;
- T L612: - 13.1 System architecture: tank, pressurant, valves, filters, thrusters
- B L614: - 13.2.1 Blowdown: isothermal and adiabatic, blowdown ratio
- T L618: - 13.4 Monopropellants
- T L619: - 13.4.1 Hydrazine and its catalyst
- B L620: - 13.4.2 Green propellants: LMP-103S (ADN) and ASCENT (HAN) ([SPORES-2014], [MASSE-2015], [GPIM])
- T L621: - 13.4.3 Catalyst-bed preheat, thermal and power interfaces
- B L623: - 13.6 EOSAT-1's blowdown module
- B L624: - 13.6.1 Tank, ullage and the 2.36 blowdown ratio
- B L626: - 13.6.3 Interfaces: 12 W catbed heater, 2 W valves, interlocks, thrust offset torque
- B L628: **Worked examples.** (a) EOSAT-1 blowdown: 560 cm³ tank, 0.400 kg at 1240 kg/m³ (323 cm³), ullage 237 cm³,
- B L629: 22.0 → 9.33 bar; F 0.33 → 0.14 N; Isp 220 → 196 s; integrated capability 65.8 m/s and 4055 s total firing
- B L630: (H2b, H2c), checked against the simulator's `prop_basic`. (b) Trade for EOSAT-1's 64.1 m/s requirement:
- B L634: **Figures.** 13.1 EOSAT-1 propulsion schematic with latch valves A/B, FCV, filter, pressure transducer,
- B L635: catbed heater and inhibits (`fig_s5_13_1_schematic.py`, data: `prop.yaml`). 13.2 Pressure, thrust and Isp
- B L636: against propellant used (`fig_s5_13_2_blowdown.py`, data: `prop.yaml`). 13.3 Trade radar or table figure
- B L639: **Analysis scripts.** `analysis/13_blowdown.py`, `analysis/13_trade.py`, `analysis/13_preheat_energy.py`.
- B L641: **Problems (9).** Size a tank for a given blowdown ratio; adiabatic versus isothermal blowdown; cold-gas
- T L642: system mass for 64 m/s; green versus hydrazine handling; preheat energy budget; three-inhibit schematic;
- T L655: system; (2) describe the physics of resistojets, gridded ion, Hall and electrospray/FEEP thrusters;
- T L661: - 14.2 Electrothermal thrusters
- T L662: - 14.3 Gridded ion thrusters ([EP-GOEBEL]); iodine ([RAFALSKYI-2021])
- T L663: - 14.4 Hall-effect thrusters
- E L667: - 14.8 What-if: EOSAT-1 with an FEEP thruster
- B L670: the 64.1 m/s budget and for the 34.3 m/s disposal, against the power budget (NUMBER_LOG: 100 Wh battery,
- T L675: 14.2 Schematics of the four thruster types (schematic, redrawn from first principles).
- T L680: storage; FEEP firing time with eclipse; neutraliser failure consequence; Hall thruster for a 12U; EP
- B L733: component and system tests (valve cycling, catbed hot fire, flow, functional) and acceptance; (4) apply
- B L741: - 16.3.2 Thruster hot-fire and catbed life
- B L753: aborts, capability) with method per line. (b) Proof and burst pressures for MEOP 22 bar using the factors
- B L773: - **B. Derivations** (Gauss equations, J₂ rates, CW equations and the 3Δv·t rule, 2D Pc integral, blowdown
- B L799: \| S2 *Spacecraft Thermal Control* \| Catbed heater and tank thermal environment, propellant freezing limits \| Heater duty (12 W, 20 min per burn), tank
- B L820: year, which breaks the 64.1 m/s budget. Rule: keep 77.9 (and state an attitude/array policy that
- B L824: 3. **Thruster identity.** Keep EOSAT-1's 0.33 N thruster as a generic scaled LMP-103S unit (X4), or
- B L825: re-anchor `prop.yaml` on the Bradford ECAPS 1N HPGP (1 N at 22 bar inlet), which would change burn
- B L827: 4. **MEOP.** Is MEOP 22 bar (BOL) or 24 bar (the arm-interlock ceiling in `prop.yaml`)? It sets the proof

### `books/S5-orbit-determination-control-propulsion/REVIEW.md`

- B L59: \| Ch 10 Table 10.4, S5-DR-04 row \| "two-year budget fails by 44 m/s" \| 43.7 m/s (mean Isp) to 44.8 m/s (blowdown) \| script: 110.56 m/s against 66.9 / 
- B L76: \| 2b_dv_blowdown_time_domain \| time-domain ODE of the blowdown burn (book: mass-domain quadrature) \| 65.7872 \| 65.8 \| -0.019 % \|
- T L120: paragraph and caption written from the figure. Figure 14.2 (thruster families) was drawn but never used: inserted at the
- T L197: - Summary closers: Ch 14 "This is why ion thrusters are large …"; Ch 8 "which is why the operator shares …".
- B L234: Table 12.1; isothermal and adiabatic blowdown (6.62 bar, −65 °C); slosh frequency 0.16 Hz; preheat first-order model
- B L251: LMP-103S thermal expansion, R134a and butane densities, water-resistojet and butane Isp, iodine density, indium melting
- B L269: first match in another output, confirmed by hand against the right one (for example 4.50 km is `ch01_baseline.json:mean_r_minus_a_brouwer_km`; −2.47 m
- B L274: \| 00:40 \| 34.3 \| baseline_out.json:H4_disposal.dv_disposal_m_s \| …he 64.1 m/s requirement, the 5.0-year natural lifetime, the 34.3 m/s dispo… \|
- B L275: \| 00:32 \| 64.1 \| baseline_out.json:H5_budget.with_5pc_margin_and_10pc_reserve_m_s \| …thruster on the −X face, for 66.9 m/s of capability against 64.1 
- B L279: \| 01:91 \| 9.33 \| baseline_out.json:H2_capability.p_end_bar \| …opellant` \| \| Tank volume, pressure BOL/EOL \| 560 cm³, 22.0/9.33 bar (blow… \|
- B L332: \| 12:197 \| 9.33 \| baseline_out.json:H2_capability.p_end_bar \| …eir public datasheets, with EOSAT-1's blowdown range (22 to 9.33 bar). Box… \|
- B L334: \| 12:54 \| 70.7 \| baseline_out.json:H2_capability.dv_bol_isp_m_s \| …ass flow through the blowdown.  *Result.* The capability is 70.7 m/s at th… \|
- B L335: \| 12:197 \| 9.33 \| baseline_out.json:H2_capability.p_end_bar \| …eir public datasheets, with EOSAT-1's blowdown range (22 to 9.33 bar). Box… \|
- B L338: \| 13:154 \| 0.400 \| ch12_rocket_eq_out.json:mp † \| …matters for passivation in Chapter 15.    `prop.yaml` loads 0.400 kg of LMP… \|
- B L339: \| 13:164 \| 560.0 \| ch13_blowdown_out.json:B1.tank_from_ratio_cm3 \| …9.33 bar \| 22.0 / 2.36 \| \| Tank volume from $V_p B/(B-1)$ \| 560.0 cm³ \| che… \|
- B L351: \| 16:54 \| 22.0 \| ch16_pressure_levels_out.json:P2.MDP_cases.22.0 bar (BOL, config) \| …es for EOSAT-1's module.**  *Inputs.* Three candidate MDPs: 22.0
- B L354: \| 16:192 \| 14.74 \| ch09_finite_burn_out.json:disposal_burns[0].P_bar † \| …OL (22.0 bar, 237.4 cm³ ullage) and after the active phase (14.74 bar, 0.25…

### `books/S5-orbit-determination-control-propulsion/SOURCES.md`

- T L24: Supports: monopropellant and electric propulsion design, test and verification requirements (Ch 13, 14, 16).
- T L161: Supports: flight demonstration of a non-toxic monopropellant system (Ch 13).
- T L183: **[EP-GOEBEL]** Goebel, D. M. and Katz, I., *Fundamentals of Electric Propulsion: Ion and Hall Thrusters*, JPL Space Science and Technology Series, Je
- T L215: Supports: AF-M315E (ASCENT) small-satellite thrusters and system design (Ch 13).
- T L219: Supports: green monopropellant feed system, catalyst preheat, qualification (Ch 13, 16).
- T L227: Supports: further reading on nozzle flow, microthrusters, electrothermal/electrostatic acceleration (Ch 12, 14). NC licence: cite and point to it; do 
- B L245: **[ECAPS-1N]** Bradford ECAPS, *1N HPGP Thruster* (product page): LMP-103S, 0.25–1 N, Isp 204–231 s (2000–2270 N s/kg), inlet 4.5–22 bar, preheat 8–10
- B L247: Supports: real LMP-103S thruster for comparison with EOSAT-1's module (Ch 13; X4).
- B L249: **[ECAPS-100mN]** Bradford ECAPS, *100mN HPGP Thruster* (product page): LMP-103S, 30–100 mN, Isp 196–209 s, inlet 2.3–4.5 bar, preheat 6.3–8 W, 0.040 
- T L253: **[BUSEK-BGTX5]** Busek, *BGT-X5 Monoprop* (product page): ASCENT, 0.5 N, Isp 220–225 s, 565 N s, 1.5 kg BOL, 20 W, 1U.
- E L255: Supports: 1U green-monopropellant module comparable in size to EOSAT-1's (Ch 13).
- B L295: (Ch 16 assumes MDP = MEOP at the hot-case temperature); the volumetric thermal expansion of LMP-103S (Ch 13 assumes

### `books/S5-orbit-determination-control-propulsion/TOOLS.md`

- B L16: \| Propulsion model: isothermal blowdown, Isp(P), F(P), two-step arming, interlocks, aborts, attitude coupling, thrust-offset torque \| `smo-simulator/s
- E L22: Limits the book states rather than hides (from `prop.yaml` "OUT OF SCOPE"): single thruster, no plane
- B L62: - **Purpose.** Δv budgets with ECSS-style margin lines, rocket-equation and blowdown propellant use burn by
- B L66: - **Method.** Closed-form manoeuvre Δv; isothermal blowdown integration as `prop_basic`; margin roll-up in
- B L68: - **Validation benchmarks (open).** (a) Reproduces prop.yaml's 66.9/65.8 m/s capability and 64.1 m/s

### `books/S5-orbit-determination-control-propulsion/analysis/00_baseline_check.py`

- B L10: integrating the isothermal blowdown model of prop.yaml burn by burn.
- B L105: def blowdown_state(prop, m_p):
- B L128: p, isp, f = blowdown_state(prop, m_p)
- B L134: p_end, _, _ = blowdown_state(prop, 0.0)
- B L140: "dv_blowdown_integrated_m_s": dv,
- B L280: cap_b = out["H2_capability"]["dv_blowdown_integrated_m_s"]
- B L284: "margin_vs_blowdown_m_s": cap_b - total,

### `books/S5-orbit-determination-control-propulsion/analysis/CHANGES_ch01.md`

- B L23: requirement with margins, which removes the +1.6 m/s blowdown margin. Options in §1.4.1; to be closed in Ch 5/10.

### `books/S5-orbit-determination-control-propulsion/analysis/CHANGES_ch09.md`

- B L6: - Scripts: `ch09_common.py` (shared constants, config reader, blowdown model; also used by Ch 10–12),

### `books/S5-orbit-determination-control-propulsion/analysis/CHANGES_ch10.md`

- B L14: 110.6 m/s against 65.8 m/s. Options quantified (Table 10.3): keep configured value (needs an attitude/array justification);
- B L16: blowdown, power roughly halves — S3 to confirm); one-year maintenance then passive decay (E, closes). Break-even B is
- B L17: 67.3/71.2/74.3 kg/m² (mean/blowdown/floor capability). Natural lifetime with tracking wings scales to 1.37 yr (mean) —
- B L19: - **S5-DR-32 — Unusable propellant.** The capability (65.8 m/s) counts the 5 g that the `prop_min_g` interlock refuses to
- B L20: burn; removing it costs 0.80 m/s and halves the blowdown margin to +0.84 m/s. Remedy: unusable-propellant line, or a

### `books/S5-orbit-determination-control-propulsion/analysis/CHANGES_ch12.md`

- B L4: the blowdown), two worked examples (capability and total impulse; what the datasheet implies about the chamber),
- B L7: - Plan deviation: worked example (b) (ideal Isp of LMP-103S products) could not use published chamber temperature and molar
- T L12: longest firing; Busek BGT-X5: ASCENT "45 % greater density" and "10 % higher Isp" than hydrazine. SOURCES.md entries
- B L15: verify against an open property database (e.g. NIST WebBook) before the final edition. Blowdown integrated total impulse

### `books/S5-orbit-determination-control-propulsion/analysis/CHANGES_ch13.md`

- B L4: (blowdown isothermal/adiabatic; preheat time and energy; thrust-offset momentum; tank pressure against temperature; trade for
- B L5: 64.1 m/s), Tables 13.1–13.4, Figures 13.1–13.3, verification note, summary, 9 problems with answers.
- B L6: - Scripts: `ch13_blowdown.py`, `ch13_interfaces.py` (preheat, momentum, trade), `ch13_problems.py`; NUMBERS_ch13.md.
- B L7: Figures: `fig_s5_13_1_schematic`, `fig_s5_13_2_blowdown`, `fig_s5_13_3_momentum` (PLAN's 13.3 trade figure replaced by
- B L9: - Plan deviations: PLAN script names `13_blowdown.py`, `13_trade.py`, `13_preheat_energy.py` → `ch13_blowdown.py` and
- T L11: of the flat 12 W × 20 min only. Trade uses the ENPULSION NANO R3 instead of ECAPS 1N alone (ECAPS 1N is a thruster, not a module).
- B L18: - **S5-DR-11** MEOP undefined: with 22.0 bar at 20 °C [A], 24 bar arm interlock reached at 41.9 °C, 24.76 bar at 50 °C.

### `books/S5-orbit-determination-control-propulsion/analysis/CHANGES_ch15.md`

- B L20: - **S5-DR-13** Pressurant cannot be passivated: diaphragm [X8] traps 9.33 bar/1306 J after depletion (above 0.69 MPa PV

### `books/S5-orbit-determination-control-propulsion/analysis/CHANGES_ch16.md`

- B L12: - **S5-DR-14** The two latch valves are parallel branches (one inhibit), and latch A is open at power-on in `prop_basic`; hardware
- B L17: - `91_appendix_a_constants.md`, `92_appendix_b_derivations.md` (Gauss, J₂ rates, CW and 3Δv·t, 2D Pc, blowdown, spiral,

### `books/S5-orbit-determination-control-propulsion/analysis/EXTENSIONS_ch04.md`

- E L3: No new EOSAT-1 extension is defined by Chapters 1–4. Chapter 1 uses X3 (OD accuracy) and X4 (thruster identity) and

### `books/S5-orbit-determination-control-propulsion/analysis/EXTENSIONS_ch12.md`

- B L7: \| X-ch12-1 \| Thruster nozzle area ratio \| 100 \| As the nearest real LMP-103S unit, [ECAPS-1N] \| estimate, consistent with X4 \|
- B L8: \| X-ch12-2 \| Chamber pressure at BOL \| 15 bar \| ~70 % of 22 bar inlet after feed/injector losses \| `[ASSUMPTION]`; gives throat 0.38 mm, exit 3.8 mm \|

### `books/S5-orbit-determination-control-propulsion/analysis/EXTENSIONS_ch13.md`

- B L5: \| X8 \| Propellant management device of the EOSAT-1 tank \| Elastomeric diaphragm, positive expulsion, no gas-side vent \| `prop.yaml` defines tank volum
- B L6: \| X6 (update) \| Pressure verification levels \| Factors read from ECSS-E-ST-32-02C Rev.2 Table 4-1: tank (PV) proof 1.25 × MDP, burst 1.5 × MDP; lines 
- B L7: \| X-ch13-1 \| Tank loading temperature for the 22.0 bar BOL pressure \| 20 °C \| Needed to relate pressure to temperature (MEOP, Ch 13 WE 13.4); not in t
- B L8: \| X-ch13-2 \| LMP-103S volumetric thermal expansion \| 5 × 10⁻⁴ K⁻¹ \| Between water and methanol; adds 0.5 bar at 50 °C \| `[ASSUMPTION]`, supplier data 

### `books/S5-orbit-determination-control-propulsion/analysis/NUMBERS_ch01.md`

- B L23: \| Δv capability, blowdown integrated \| 65.79 \| m/s \| C \| 00_baseline_check h2 \| prop.yaml 65.8; lies inside the bounds \|
- B L26: \| End pressure \| 9.33 \| bar \| C \| isothermal blowdown \| prop.yaml 9.33 \|

### `books/S5-orbit-determination-control-propulsion/analysis/NUMBERS_ch04.md`

- B L52: \| Plane change bought by 66.9 m/s \| 0.503 \| deg \| ch04_injection \| — \|

### `books/S5-orbit-determination-control-propulsion/analysis/NUMBERS_ch08.md`

- B L23: \| OPM: duration at 0.33 N; Δm at 220 s \| 31.9 s; 4.88 g \| – \| C \| P8.6 \| – \|

### `books/S5-orbit-determination-control-propulsion/analysis/NUMBERS_ch09.md`

- B L15: \| 9-5 \| Burn time 1 km, BOL, constant thrust \| 20.7 \| s \| C \| `ch09_impulsive.py` → `burn_time_1km/t_bol_const_s` \| 12.40 kg, 0.33 N \| blowdown integr
- B L17: \| 9-7 \| Planner 0.85 m/s burn duration, BOL blowdown \| 32.2 \| s \| C \| `ch09_impulsive.py` → `planner_085/t_bol_blowdown_s` \| activity_types.yaml 0.85 
- B L20: \| 9-10 \| Fraction of 66.9 m/s capability \| 0.099 \| – \| C \| `ch09_impulsive.py` → `inc_005/fraction_of_66p9` \| H2a \| — \|
- B L28: \| 9-18 \| Loss in a, 32.2 s burn, inertial, integrated \| 0.0053 \| % \| C \| `ch09_finite_burn.py` → `arc_table/0/loss_a_inertial_num_pct` \| 0.33 N, 220 s
- B L31: \| 9-21 \| Disposal burn 6 duration \| 449.5 \| s \| C \| `ch09_finite_burn.py` → `disposal_burns/5/t_s` \| blowdown \| prop.yaml 320–480 s \|
- B L32: \| 9-22 \| Propellant left after disposal \| 0.0436 \| kg \| C \| `ch09_finite_burn.py` → `disposal_burns/5/m_p_after_kg` \| blowdown \| prop.yaml 0.044 kg; c
- B L38: \| 9-28 \| Offset torque BOL \| 1.65 \| mN m \| C \| `ch09_execution_error.py` → `offset_torque_mNm` \| 5 mm, 0.33 N \| prop.yaml 1.65 \|

### `books/S5-orbit-determination-control-propulsion/analysis/NUMBERS_ch10.md`

- B L16: \| 10-6 \| Capability, blowdown \| 65.79 \| m/s \| C \| `ch10_budget.py` → `cap_blowdown` \| integrated \| H2b 65.8 \|
- B L17: \| 10-7 \| Capability, blowdown to 5 g floor \| 64.99 \| m/s \| C \| `ch10_budget.py` → `cap_blowdown_5g_floor` \| prop_min_g 5 \| hand check 196 g0 ln(12.005
- B L18: \| 10-8 \| Margin, mean / blowdown / floor \| 2.74 \| m/s \| C \| `ch10_budget.py` → `margin_mean` \| — \| see also margin_bd 1.64, margin_floor 0.84 \|
- B L29: \| 10-19 \| Break-even drag, blowdown \| 8.27 \| m/s/yr \| C \| `ch10_sensitivity.py` → `breakeven_blowdown/drag_per_yr_max` \| other lines held \| k_max 1.09
- B L36: \| 10-26 \| Option D margin, blowdown \| -0.86 \| m/s \| C \| `ch10_sensitivity.py` → `options_margin_bd/D_body_only_feathered_with_disposal` \| B 68.1 \| — \|

### `books/S5-orbit-determination-control-propulsion/analysis/NUMBERS_ch11.md`

- B L13: \| 11-3 \| Burn time 29.4 mm/s BOL \| 1.10 \| s \| C \| `ch11_cam_sizing.py` → `burn_time_bol_s` \| 12.4 kg, 0.33 N \| — \|

### `books/S5-orbit-determination-control-propulsion/analysis/NUMBERS_ch12.md`

- B L14: \| 12-4 \| Total impulse, mean Isp \| 816 \| N s \| C \| `ch12_rocket_eq.py` → `I_total_mean_Ns` \| 0.400 kg \| H2c \|
- B L15: \| 12-5 \| Total impulse, blowdown integrated \| 803 \| N s \| C \| `ch12_rocket_eq.py` → `I_total_blowdown_Ns` \| blowdown \| mass-averaged Isp 204.6 s expla
- B L16: \| 12-6 \| Firing time, blowdown \| 4055 \| s \| C \| `ch12_rocket_eq.py` → `t_fire_blowdown_s` \| — \| H2c 4055 \|
- B L20: \| 12-10 \| ρIsp LMP-103S (N s/L, low end) \| 2480 \| N s/L \| C \| `ch12_rocket_eq.py` → `rho_isp_lmp_Ns_per_L/low` \| 1240 kg/m³ \| ECAPS-1N 2480–2815 N s/L

### `books/S5-orbit-determination-control-propulsion/analysis/NUMBERS_ch13.md`

- B L10: \| 13-1 \| Propellant volume / initial ullage \| 322.6 / 237.4 \| cm³ \| C \| `ch13_blowdown.py` → B1 \| prop.yaml \| 560 − 322.6 \|
- B L11: \| 13-2 \| Blowdown ratio; end pressure (isothermal) \| 2.36; 9.33 \| –; bar \| C \| B1 \| prop.yaml \| prop.yaml 9.33; NUMBERS H2b \|
- B L14: \| 13-5 \| Gas stored energy PV/(γ−1), BOL and EOL \| 1306 \| J \| C \| B2 \| — \| PV constant in isothermal blowdown (identical by construction; App. B.5) \|
- B L15: \| 13-6 \| Capability, total impulse, firing time (blowdown) \| 65.79; 803; 4055 \| m/s; N s; s \| C \| B3 \| 0.05 s steps \| H2b/H2c; ch12 803 N s \|
- B L38: Assumptions: `[ASSUMPTION: 22.0 bar set at 20 °C]`, `[ASSUMPTION: LMP-103S volumetric expansion 5e-4 /K]`, `[ASSUMPTION: module

### `books/S5-orbit-determination-control-propulsion/analysis/NUMBERS_ch14.md`

- B L10: \| 14-3 \| Jet power of EOSAT-1 chemical thruster at BOL \| 356 \| W \| C \| E1 \| 0.33 N, 220 s \| — \|

### `books/S5-orbit-determination-control-propulsion/analysis/NUMBERS_ch16.md`

- B L13: \| 16-5 \| Proof at 22 bar vs hot-case pressure \| 11 % above 24.76 bar \| — \| C \| 27.5/24.76 \| — \|

### `books/S5-orbit-determination-control-propulsion/analysis/SOURCES_ch16.md`

- B L18: for a regulator-less blowdown system); an open source for the thermal expansion coefficient of LMP-103S (Ch 13 assumes

### `books/S5-orbit-determination-control-propulsion/analysis/ch01_baseline.json`

- B L40: "dv_blowdown_m_s": 65.78668229222572,

### `books/S5-orbit-determination-control-propulsion/analysis/ch01_baseline.py`

- B L10: equation bounds bracket the blowdown-integrated capability (00_baseline_check).
- B L84: "dv_mean_m_s": cap["dv_mean_isp_m_s"], "dv_blowdown_m_s": cap["dv_blowdown_integrated_m_s"],

### `books/S5-orbit-determination-control-propulsion/analysis/ch01_problems.py`

- B L24: # P1.8: burn time for 1 m/s at BOL (0.33 N, 12.40 kg) and EOL (0.14 N, ~12.0 kg)

### `books/S5-orbit-determination-control-propulsion/analysis/ch04_injection.py`

- B L53: # capability comparison: plane change the whole 66.9 m/s would buy

### `books/S5-orbit-determination-control-propulsion/analysis/ch09_common.py`

- B L56: def blowdown_state(prop, m_p):
- B L57: """Isothermal blowdown of prop.yaml: returns (P bar, Isp s, F N) at propellant mass m_p."""
- B L71: """Burn dv [m/s] from propellant state m_p with the blowdown model; return (m_p_after, t_burn)."""
- B L75: p, isp, f = blowdown_state(prop, m_p)

### `books/S5-orbit-determination-control-propulsion/analysis/ch09_execution_error.py`

- B L19: from ch09_common import MU, prop_cfg, r_prop, blowdown_state, dump
- B L51: _, _, f_eol = blowdown_state(prop, 0.0)

### `books/S5-orbit-determination-control-propulsion/analysis/ch09_finite_burn.py`

- B L24: from ch09_common import MU, G0, prop_cfg, r_prop, spend, blowdown_state, dump
- B L93: p, isp_k, f_k = blowdown_state(prop, m_p)

### `books/S5-orbit-determination-control-propulsion/analysis/ch09_impulsive.py`

- B L6: (constant thrust, checked by the blowdown model); the 0.05 deg inclination change and its LTAN
- B L17: blowdown_state, spend, dump)
- B L45: # check by blowdown model: BOL state, and near-empty state (5 g left)
- B L50: "t_bol_blowdown_s": t_bol_bd, "t_eol_blowdown_10g_s": t_eol_bd}
- B L54: out["planner_085"] = {"t_bol_blowdown_s": t085, "t_const_s": m_wet * 0.85 / f_bol,
- B L121: "preheat_Wh": prop["catbed_heater_w"] * 1200 / 3600,

### `books/S5-orbit-determination-control-propulsion/analysis/ch10_budget.py`

- B L6: rocket equation and by the integrated blowdown (H2). Propellant check burn by burn in mission order with
- B L7: the blowdown model. Effect of the arm interlock prop_min_g (5 g floor) on usable capability.
- B L16: from ch09_common import MU, RE, G0, YEAR_S, prop_cfg, r_prop, blowdown_state, spend, dump
- B L35: # blowdown capability
- B L38: p, isp, f = blowdown_state(prop, m_p)
- B L46: p, isp, f = blowdown_state(prop, m_p)
- B L52: "total": total, "cap_mean_isp": cap_mean, "cap_blowdown": cap_bd,
- B L53: "cap_blowdown_5g_floor": cap_floor, "floor_loss_m_s": cap_bd - cap_floor,
- B L62: p_a, _, _ = blowdown_state(prop, m_a)
- B L64: p_d, _, _ = blowdown_state(prop, m_d)

### `books/S5-orbit-determination-control-propulsion/analysis/ch10_problems.py`

- B L30: a["P5_available_active_m_s"] = b["cap_blowdown"] - 38.0

### `books/S5-orbit-determination-control-propulsion/analysis/ch10_sensitivity.py`

- B L27: cap_m, cap_b, cap_f = b["cap_mean_isp"], b["cap_blowdown"], b["cap_blowdown_5g_floor"]
- B L52: for name, cap in (("mean", cap_m), ("blowdown", cap_b), ("floor", cap_f)):

### `books/S5-orbit-determination-control-propulsion/analysis/ch11_commitment_point.py`

- B L8: the catbed wait_for can add up to 600 s more in the worst case)
- B L34: catbed_extra_min = 600 / 60
- B L35: chain_worst = {"pass_wait": 79.3, "upload": 7.5, "activity_to_burn": lead_min + catbed_extra_min,

### `books/S5-orbit-determination-control-propulsion/analysis/ch12_nozzle.py`

- B L2: """S5 Ch 12: ideal nozzle performance and what the LMP-103S datasheet numbers imply.
- B L8: throat size and throat Reynolds number for EOSAT-1's 0.33 N at an assumed chamber pressure.
- B L76: pc = 15e5      # Pa [ASSUMPTION: chamber pressure about 70 % of the 22 bar inlet]
- B L89: # thrust-pressure scaling read from the ECAPS 1N range endpoints (0.25 N at 4.5 bar, 1 N at 22 bar),

### `books/S5-orbit-determination-control-propulsion/analysis/ch12_problems.py`

- B L7: from ch09_common import G0, prop_cfg, blowdown_state, dump
- B L24: _, _, f_eol = blowdown_state(prop, 0.0)
- B L33: a["text_isp_massavg_s"] = re_["I_total_blowdown_Ns"] / (prop["propellant_mass_kg"] * G0)
- B L37: a["text_rho_isp_ratio_lmp_r134a"] = re_["rho_isp"]["LMP-103S"]["rho_isp_s_g_cm3"] / re_["rho_isp"]["R134a (cold gas)"]["rho_isp_s_g_cm3"]
- B L39: a["text_fire_hours"] = re_["t_fire_blowdown_s"] / 3600
- B L40: a["text_ecaps_fire_hours_ratio"] = 25 / (re_["t_fire_blowdown_s"] / 3600)
- B L44: a["text_volume_ratio_lmp_r134a"] = re_["rho_isp"]["LMP-103S"]["volume_for_816Ns_L"] / re_["rho_isp"]["R134a (cold gas)"]["volume_for_816Ns_L"]

### `books/S5-orbit-determination-control-propulsion/analysis/ch12_rocket_eq.py`

- B L4: Capability at BOL, mean and EOL Isp (H2a); total impulse and firing time (H2c, blowdown); small-dv
- B L7: density-specific impulse (LMP-103S density from prop.yaml, checked against the ECAPS density-impulse).
- B L16: from ch09_common import G0, prop_cfg, blowdown_state, dump
- B L27: # blowdown firing time and total impulse
- B L30: p, isp, f = blowdown_state(prop, m_p)
- B L34: out["t_fire_blowdown_s"] = t
- B L35: out["I_total_blowdown_Ns"] = I
- B L59: dens = {"LMP-103S": (rho, 220.0), "Water (resistojet, illustrative Isp)": (998.0, 150.0),
- B L64: p, isp_b, f_b = blowdown_state(prop, mp)
- B L65: p, isp_e, f_e = blowdown_state(prop, 0.0)

### `books/S5-orbit-determination-control-propulsion/analysis/ch13_blowdown.py`

- B L2: """S5 Ch 13 -- EOSAT-1 blowdown feed system.
- B L4: B1  Tank sizing: propellant volume, ullage, blowdown ratio, end pressure (prop.yaml).
- B L6: B3  Isothermal blowdown integrated through the whole load: capability, total impulse,
- B L7: firing time (reproduces prop.yaml 65.8 m/s, NUMBERS H2b/H2c).
- B L8: B4  Adiabatic limit of the blowdown (gamma = 1.40, N2): end pressure and gas temperature
- B L13: Run: python3 -I ch13_blowdown.py
- B L28: T_LOAD_C = 20.0           # [ASSUMPTION] loading temperature at which 22.0 bar is set
- B L29: BETA_LIQ = 5.0e-4         # [ASSUMPTION] volumetric expansion coefficient of LMP-103S, 1/K
- B L43: out = {"B1": {"v_prop_cm3": v_prop, "v_ull_cm3": v_ull, "blowdown_ratio": br,
- B L55: # B3 integrated blowdown (reuse ch09 spend, 0.05 s steps)
- B L60: P, isp, F = C.blowdown_state(p, mp)
- B L66: out["B3"] = {"dv_blowdown": dv, "I_total_Ns": imp, "t_fire_s": t,
- B L124: C.dump("ch13_blowdown", out)

### `books/S5-orbit-determination-control-propulsion/analysis/ch13_interfaces.py`

- T L4: I1  Catalyst-bed preheat from the tcs.yaml network: C = 50 J/K, G = 0.0417 W/K to the module,
- B L13: I5  Trade of propulsion options for the 64.1 m/s requirement (datasheet values).
- T L45: Cb = nodes["thruster"]["capacitance_j_per_k"]
- T L46: G = [c for c in tcs["network"]["conductors"] if c["a"] == "thruster"][0]["g_w_per_k"]
- B L48: P = p["catbed_heater_w"]
- B L104: "EOSAT-1 baseline (LMP-103S blowdown)": {"I": 802.8, "isp": 204.6, "F": 0.33, "P_W": 12.0, "src": "prop.yaml"},

### `books/S5-orbit-determination-control-propulsion/analysis/ch13_problems.py`

- B L11: # P1 tank for 0.5 kg at blowdown ratio 3
- B L14: # P2 from ch13_blowdown
- B L15: b = json.loads((HERE.parent / "ch13_blowdown_out.json").read_text())

### `books/S5-orbit-determination-control-propulsion/analysis/ch14_ep_sizing.py`

- B L10: the 64.1 m/s budget and for the 34.32 m/s disposal; power-limited duty from the EOL

### `books/S5-orbit-determination-control-propulsion/analysis/ch16_pressure_levels.py`

- B L8: for three MDP choices: 22.0 bar (BOL config), 24.0 bar (arm-interlock ceiling) and the
- B L9: 50 C hot-case pressure from ch13_blowdown (B5).
- B L44: hot = json.loads((HERE.parent / "ch13_blowdown_out.json").read_text())["B5"]["rows"]
- B L46: mdps = {"22.0 bar (BOL, config)": 22.0, "24.0 bar (arm-interlock ceiling)": 24.0,

### `books/S5-orbit-determination-control-propulsion/analysis/ch16_verification_matrix.py`

- B L26: ("PR-01", f"Deliver at least 64.1 m/s with {p['propellant_mass_kg']} kg of propellant", "capability", "A, T", "M",
- B L27: "rocket equation through the blowdown (Ch 12-13); Isp(P) from hot-fire at 3+ inlet pressures"),
- B L38: ("PR-07", f"Catalyst bed reaches {il['catbed_min_c']} C with {p['catbed_heater_w']} W in <= 20 min", "catbed_min_c", "T, A", "M",
- B L42: ("PR-09", f"Burn aborts at attitude error > {ab['att_err_max_deg']} deg, P < {ab['p_min_bar']} bar, catbed > {ab['catbed_max_c']} C, t > {ab['t_burn_m

### `books/S5-orbit-determination-control-propulsion/analysis/review_independent_checks.py`

- B L56: # ---- 2. Rocket-equation capability at mean Isp (book H2a 66.9) and blowdown capability (H2b 65.8)
- B L89: rec("2b_dv_blowdown_time_domain", s2.y[1, -1], 65.8, 1e-3, "time-domain ODE of the blowdown burn (book: mass-domain quadrature)")

### `books/S5-orbit-determination-control-propulsion/analysis/review_tools/sample.md`

- B L4: \| 00:40 \| 34.3 \| baseline_out.json:H4_disposal.dv_disposal_m_s \| …he 64.1 m/s requirement, the 5.0-year natural lifetime, the 34.3 m/s dispo… \|
- B L5: \| 00:32 \| 64.1 \| baseline_out.json:H5_budget.with_5pc_margin_and_10pc_reserve_m_s \| …thruster on the −X face, for 66.9 m/s of capability against 64.1 
- B L9: \| 01:91 \| 9.33 \| baseline_out.json:H2_capability.p_end_bar \| …opellant` \| \| Tank volume, pressure BOL/EOL \| 560 cm³, 22.0/9.33 bar (blow… \|
- B L62: \| 12:197 \| 9.33 \| baseline_out.json:H2_capability.p_end_bar \| …eir public datasheets, with EOSAT-1's blowdown range (22 to 9.33 bar). Box… \|
- B L64: \| 12:54 \| 70.7 \| baseline_out.json:H2_capability.dv_bol_isp_m_s \| …ass flow through the blowdown.  *Result.* The capability is 70.7 m/s at th… \|
- B L65: \| 12:197 \| 9.33 \| baseline_out.json:H2_capability.p_end_bar \| …eir public datasheets, with EOSAT-1's blowdown range (22 to 9.33 bar). Box… \|
- B L68: \| 13:154 \| 0.400 \| ch12_rocket_eq_out.json:mp \| …matters for passivation in Chapter 15.    `prop.yaml` loads 0.400 kg of LMP… \|
- B L69: \| 13:164 \| 560.0 \| ch13_blowdown_out.json:B1.tank_from_ratio_cm3 \| …9.33 bar \| 22.0 / 2.36 \| \| Tank volume from $V_p B/(B-1)$ \| 560.0 cm³ \| che… \|
- B L81: \| 16:54 \| 22.0 \| ch16_pressure_levels_out.json:P2.MDP_cases.22.0 bar (BOL, config) \| …es for EOSAT-1's module.**  *Inputs.* Three candidate MDPs: 22.0
- B L84: \| 16:192 \| 14.74 \| ch09_finite_burn_out.json:disposal_burns[0].P_bar \| …OL (22.0 bar, 237.4 cm³ ullage) and after the active phase (14.74 bar, 0.25… \|

### `books/S5-orbit-determination-control-propulsion/analysis/review_tools/summary_numbers.md`

- B L5: \| 01:3 \| 65.8 \| baseline_out.json:H2_capability.dv_blowdown_integrated_m_s \| …63.0 to 70.7 m/s depending on the specific impulse assumed, 65.8 m/s fro
- B L6: \| 01:3 \| 64.1 \| baseline_out.json:H5_budget.with_5pc_margin_and_10pc_reserve_m_s \| … m/s from the integrated blowdown, against a requirement of 64.1 m
- B L21: \| 04:3 \| −20.8 \| ch09_impulsive_out.json:burn_time_1km.t_bol_blowdown_s \| …ator shows it (S5-DR-02). The β-angle ranges from −31.2° to −20.8° and EOSA
- B L23: \| 04:3 \| 34.8 \| ch13_blowdown_out.json:B4.burn1_used_g \| …nges from −31.2° to −20.8° and EOSAT-1 is eclipsed for 33.5–34.8 min on ev… \|
- B L44: \| 10:3 \| 66.9 \| baseline_out.json:H2_capability.dv_mean_isp_m_s \| …ies 5 % and then 10 %, a factor of 1.155. Its capability is 66.9 m/s at me… \|
- B L45: \| 10:3 \| 65.8 \| baseline_out.json:H2_capability.dv_blowdown_integrated_m_s \| …1.155. Its capability is 66.9 m/s at mean specific impulse, 65.8 m/s int
- B L46: \| 10:3 \| 65.0 \| ch10_budget_out.json:cap_blowdown_5g_floor \| …specific impulse, 65.8 m/s integrated over the blowdown and 65.0 m/s once … \|
- B L49: \| 10:3 \| 64.1 \| baseline_out.json:H5_budget.with_5pc_margin_and_10pc_reserve_m_s \| …rections in two years for the same Δv. The budget closes at 64.1 m
- E L55: \| 12:3 \| 0.153 \| ch12_rocket_eq_out.json:mdot_bol_g_s \| …y divided by $g_0$; EOSAT-1's thruster delivers 2157 m/s at 0.153 g/s at BO… \|
- B L58: \| 12:3 \| 66.9 \| baseline_out.json:H2_capability.dv_mean_isp_m_s \| …ves EOSAT-1 63.0 to 70.7 m/s depending on specific impulse, 66.9 m/s at th… \|
- B L59: \| 12:3 \| 1.13 \| ch11_problems_out.json:text_sphere_area_m2 \| …otal impulse; integrated through the blowdown, 803 N s over 1.13 hours of … \|
- B L62: \| 12:3 \| 0.305 \| ch12_rocket_eq_out.json:rho_isp.LMP-103S.volume_for_816Ns_L \| …manoeuvre EOSAT-1 needs. LMP-103S fits EOSAT-1's 816 N s in 0.305 L, l
- B L64: \| 13:3 \| 22.0 \| ch16_pressure_levels_out.json:P2.MDP_cases.22.0 bar (BOL, config) \| …ust and specific impulse fall; EOSAT-1's 2.36 takes it from 22.0 
- B L65: \| 13:3 \| 9.33 \| baseline_out.json:H2_capability.p_end_bar \| …specific impulse fall; EOSAT-1's 2.36 takes it from 22.0 to 9.33 bar and d… \|
- B L66: \| 13:3 \| 65.8 \| baseline_out.json:H2_capability.dv_blowdown_integrated_m_s \| … EOSAT-1's 2.36 takes it from 22.0 to 9.33 bar and delivers 65.8 m/s, 80
- B L67: \| 13:3 \| 15.5 \| ch13_interfaces_out.json:I1.Tmod_25.t_min \| …aft at the price of a hot catalyst bed: EOSAT-1's bed needs 15.5–21.6 minu… \|
- B L68: \| 13:3 \| 21.6 \| ch13_interfaces_out.json:I1.Tmod_-10.t_min \| …t the price of a hot catalyst bed: EOSAT-1's bed needs 15.5–21.6 minutes a… \|
- B L78: \| 15:3 \| 9.33 \| baseline_out.json:H2_capability.p_end_bar \| …n 11 % by a tumbling-plate sail model. EOSAT-1's tank keeps 9.33 bar and 1… \|

### `books/S5-orbit-determination-control-propulsion/chapters/00_front_matter.md`

- E L22: **Part IV, Propulsion (Chapters 12–14)** derives the thrust and rocket equations and the nozzle theory behind specific impulse (Chapter 12), designs c
- B L32: One spacecraft carries the book, as it carries every volume of the series. EOSAT-1 is a 6U Earth-observation CubeSat with an ocean-colour imager, a dr
- E L34: EOSAT-1 is flown on an open-source simulator and mission control system written by the author. Its configuration files, under `sim/configs/eosat1/`, a
- B L40: Every computed number in the book is produced by a script in the volume's `analysis/` folder, run against the frozen configuration, and recorded with 
- E L44: Every reference was looked up and confirmed against its source, and the volume cites open material: ECSS and CCSDS standards, NASA and ESA reports and
- B L54: **The simulator.** EOSAT-1's simulator, in `sim/` and published under GPL-3.0, already implements much of what an orbit and propulsion engineer needs 

### `books/S5-orbit-determination-control-propulsion/chapters/01_orbit_engineers_job.md`

- B L24: Each of those steps produces a derived requirement that belongs to the orbit discipline and that someone else will verify against. A useful habit from
- B L60: Phase C turns ranges into values. The orbit is specified to the precision the launch provider needs for the interface control document; the frozen-ecc
- B L89: \| Dry mass, propellant, wet mass \| 12.0 kg, 0.400 kg, 12.40 kg \| `prop.yaml` \|
- B L90: \| Propellant \| LMP-103S (ADN-based) monopropellant \| `prop.yaml` `propellant` \|
- B L91: \| Tank volume, pressure BOL/EOL \| 560 cm³, 22.0/9.33 bar (blowdown) \| `prop.yaml` \|
- B L92: \| Thrust BOL, Isp BOL/EOL \| 0.33 N, 220/196 s \| `prop.yaml` \|
- B L132: EOSAT-1 carries a 1U green-monopropellant blowdown module with one thruster on the −X face, thrusting along +X. In the nominal attitude +X points clos
- B L135: *Inputs.* Dry mass $m_d$ = 12.0 kg (whole spacecraft, including 1.15 kg of propulsion hardware), propellant $m_p$ = 0.400 kg, $I_{sp}$ = 220 s at the 
- B L141: with the mass ratio 12.40/12.0 = 1.0333 and $\ln(1.0333)$ = 0.03279, evaluated at the two ends of the $I_{sp}$ range and at their mean, 208 s. The spe
- B L143: *Result.* 63.0 m/s at 196 s, 70.7 m/s at 220 s, 66.9 m/s at 208 s. Total impulse at the mean specific impulse is $m_p I_{sp} g_0$ = 816 N s.
- B L145: *Check.* Integrating the blowdown burn by burn, with thrust proportional to tank pressure and $I_{sp}$ linear in pressure (the model of `prop_basic`),
- B L165: \| Capability, mean $I_{sp}$ / blowdown-integrated \| 66.9 / 65.8 \| 13 \|
- B L172: The simulator propagates the orbit with SGP4 from the TLE, applies each burn as a single impulse at the burn mid-point by re-fitting the TLE (a six-pa
- B L174: It also leaves things out, and `prop.yaml` lists them: a single thruster with no thrust-vector control, no plane changes, no closed-loop orbit control
- B L213: *Consequence.* The blowdown-integrated margin is +1.6 m/s and the mean-$I_{sp}$ margin +2.7 m/s (Table 1.2). The convention alone removes the first an
- B L243: The values in this chapter are verified by analysis: the scripts read the configuration and reproduce each configured value by an independent route (K
- B L247: The orbit engineer turns a measurement need into an orbit, an orbit-knowledge requirement, a Δv budget and a propulsion system, and then supports all 
- T L261: **1.6** For each question, name the volume of the series that answers it: (a) the probability that a given conjunction leads to a collision; (b) the o
- B L265: **1.8** How long does a 1 m/s burn take at the start of the blowdown (0.33 N, 12.40 kg) and at the end (0.140 N, 12.0 kg)?
- B L273: **1.3** Commanded Δv and burn time (telecommand); spacecraft dry mass and propellant remaining (`prop.yaml`, `prop.propellant_mass` telemetry); tank v
- T L277: **1.5** GPS PVT telemetry (receiver) → orbit determination (Flight Dynamics) → predicted orbit and decay trend (Flight Dynamics) → manoeuvre plan: Δv,
- B L283: **1.8** 37.6 s at the start of the blowdown, 85.7 s at the end.

### `books/S5-orbit-determination-control-propulsion/chapters/04_orbit_design_eo.md`

- E L280: What can EOSAT-1 correct? Its single thruster points along +X, which in the nominal attitude is close to the velocity; it changes $a$ and $e$ efficien
- T L286: The alternative is indirect: change the altitude so that the node rate matches the Sun at the inclination actually delivered. Since $\partial\dot\Omeg
- B L365: **4.7** What Δv would correct a 0.05° inclination error by a plane change, and what fraction of EOSAT-1's 66.9 m/s capability is that? Why can EOSAT-1
- E L383: **4.7** 6.65 m/s, 9.9 % of the capability. The thruster is fixed along +X; a plane change needs thrust along the orbit normal at a node, and the confi

### `books/S5-orbit-determination-control-propulsion/chapters/05_drag_and_lifetime.md`

- B L111: - Drag make-up at the design density rises from 7.56 to 27.65 m/s per year, so the two-year make-up line of the Δv budget grows from 15.1 to 55.3 m/s 

### `books/S5-orbit-determination-control-propulsion/chapters/07_estimation.md`

- T L273: ### 7.7.3 After a burn: re-estimating the orbit and calibrating the thruster

### `books/S5-orbit-determination-control-propulsion/chapters/08_orbit_products.md`

- B L142: A burn announcement for EOSAT-1's 0.85 m/s manoeuvre in an OPM carries the ignition epoch, a duration of 31.9 s at the beginning-of-life thrust of 0.3
- B L232: **8.6** Write the manoeuvre section of an OPM for EOSAT-1's 0.85 m/s prograde burn at beginning of life: duration at 0.33 N, mass change at 220 s, Δv 

### `books/S5-orbit-determination-control-propulsion/chapters/09_manoeuvre_design.md`

- B L3: Part III of this book moves the spacecraft. Chapters 6 to 8 established where EOSAT-1 is and how well that is known; this chapter turns a required cha
- T L19: An impulsive manoeuvre changes the velocity instantaneously and leaves the position unchanged. No real thruster does that, but when the burn lasts a s
- B L47: *Inputs.* $r = 6891.137$ km (`orbit.yaml` altitude_km 513 with $R_E$ from Appendix A); $\mu = 398\,600.4418\ \mathrm{km^3/s^2}$; wet mass 12.40 kg; BO
- B L49: *Method.* Linear Gauss form $\Delta v = v\,\Delta a/(2a)$; exact vis-viva Hohmann transfer between circular orbits 1 km apart; burn time $t = m\,\Delt
- B L51: *Result.* The linear estimate is 0.5518 m/s. The exact Hohmann transfer needs 0.27589 m/s and 0.27588 m/s, a total of 0.5518 m/s, and a single tangent
- B L57: The planner's default manoeuvre in `planning/activity_types.yaml` is a 0.85 m/s prograde burn. At BOL it lasts 32.2 s in the blowdown model and raises
- B L71: Plane changes are expensive because the whole orbital speed has to be rotated. One degree of inclination at 513 km costs 132.7 m/s, 1.98 times EOSAT-1
- B L75: *Inputs.* $v = 7605.4$ m/s; $\Delta i = 0.05°$; capability 66.9 m/s at mean Isp 208 s (NUMBERS H2a); $i = 97.39°$ (`orbit.yaml`); Sun rate 0.98565 °/d
- B L79: *Result.* $\Delta v = 6.64$ m/s, 9.9 % of the 66.9 m/s capability, and 40.3 g of the 400 g propellant load. A 0.05° inclination error changes the node
- E L85: EOSAT-1 cannot make this burn in any case. Its thruster points along +X, which is the velocity direction in the nominal nadir attitude; a normal burn 
- E L115: **Figure 9.1** — Burn directions in the RSW frame and the elements each one changes. EOSAT-1's thruster acts along body +X, which is the S direction i
- B L160: *Inputs.* BOL thrust 0.33 N, Isp 220 s, wet mass 12.40 kg (`prop.yaml`); the circular reference orbit of section 9.1.
- B L170: **Table 9.2** — Finite-burn losses at BOL thrust (0.33 N) on EOSAT-1's orbit. "Inertial" holds the thrust fixed along the mid-point velocity; "trackin
- B L195: Table 9.3 lists the six burns as the blowdown model predicts them, starting from the propellant left after the active phase (0.145 kg used, `prop.yaml
- B L197: **Table 9.3** — EOSAT-1's six disposal burns of 5.72 m/s in the blowdown model, in mission order.
- B L208: *[Source: `analysis/ch09_finite_burn.py`, blowdown model of `prop.yaml`]*
- B L214: Second, the longest burn sweeps 28.4° of orbit. Flown with a tracking attitude after the 180° yaw, its perigee-lowering loss is 0.51 % by the closed f
- B L244: A what-if makes the scale concrete. Suppose EOSAT-1 carried an indium FEEP thruster of the ENPULSION NANO R3 class (350 µN at a specific impulse of 25
- E L254: **Magnitude.** Thrust and specific impulse differ from their nominal values because of manufacturing scatter, catalyst-bed temperature, tank pressure 
- T L272: For a disposal burn none of this matters much: a thousandth of a degree of inclination changes nothing about the re-entry. For routine burns the out-o
- B L274: **Calibration.** The commissioning line of the Δv budget (1.0 m/s in `prop.yaml`) pays for calibration burns. The method is to fly a burn of known com
- B L276: **Impulse bit.** The smallest velocity change the thruster can deliver sets a floor on fine corrections and on collision-avoidance burns. With a minim
- T L298: ### 9.6.1 One thruster along +X and the 180° yaw
- E L300: EOSAT-1 has one thruster, mounted on the −X face and thrusting along +X (`geometry.yaml` thrusters; `prop.yaml` thrust_axis). In the nominal nadir-poi
- B L312: \| Catalyst-bed temperature \| ≥ 180 °C (`tcs.temp_thruster`) \| cold start of the catalyst bed, which degrades it and gives poor ignition \|
- T L317: \| Battery state of charge \| ≥ 45 % \| catalyst-bed heater and valve power drawing the battery below a safe level \|
- B L323: The catalyst bed of an LMP-103S thruster must be preheated before firing. EOSAT-1's preheat is 12 W for about 20 minutes on the TCS thruster heater ci
- B L327: The simulator's planner models a burn as the `orbit_manoeuvre` activity of `planning/activity_types.yaml` (Figure 9.3). Its command sequence switches 
- E L331: **Figure 9.3** — EOSAT-1 `orbit_manoeuvre` activity timeline. The burn starts 1230 s after the activity starts (`timing.lead_time_s`); daylight and gr
- T L341: The velocity changes of this chapter are verified by analysis with two independent routes for each: the linear Gauss forms against exact vis-viva, and
- E L345: A tangential impulse of 1 m/s changes EOSAT-1's semi-major axis by 1812 m and its eccentricity by $2.6 \times 10^{-4}$; raising the orbit by 1 km cost
- B L349: **9.1** *Tangential burn.* EOSAT-1 fires 0.20 m/s prograde at BOL. Compute the change of semi-major axis and the burn duration at 0.33 N and 12.40 kg.
- T L355: **9.4** *Edelbaum transfer.* A 12.0 kg 6U with a 350 µN, 2500 s FEEP thruster is released at 450 km and must climb to a circular 513 km orbit. Compute
- B L363: **9.8** *Six disposal burns.* Using the blowdown model of `prop.yaml` and starting from 0.255 kg of propellant, compute the duration of each of the si
- T L391: - [ECAPS-1N] Bradford ECAPS, *1N HPGP Thruster*, product page, checked 2026-12-01.

### `books/S5-orbit-determination-control-propulsion/chapters/10_dv_budgets_station_keeping.md`

- B L9: 1. Build a Δv budget with deterministic lines, margins and reserves, and close it against the capability of a real propulsion system, including blowdo
- B L30: ### 10.1.2 Capability: rocket equation, blowdown and residuals
- B L36: With EOSAT-1's 12.0 kg dry mass and 0.400 kg of LMP-103S, and the arithmetic mean of the BOL and EOL specific impulses (220 s and 196 s, mean 208 s), 
- B L42: *Inputs.* Dry mass 12.0 kg, propellant 0.400 kg, tank 560 cm³, 22.0 bar at BOL, isothermal blowdown, $F \propto P$, $I_{sp}$ linear in $P$ from 220 s 
- B L44: *Method.* Integrate $d(\Delta v) = I_{sp}(P)\, g_0\, dm / m$ from 0.400 kg down to 0 kg and down to 0.005 kg.
- B L46: *Result.* To zero propellant the blowdown capability is 65.79 m/s; to the 5 g floor it is 64.99 m/s. The floor costs 0.80 m/s.
- B L52: `prop.yaml` quotes the blowdown capability without the floor. Section 10.6 shows what the floor does to the margin, and §10.5.3 records it as finding 
- T L122: The example shows the price of ground-track control: the Δv is the same as for altitude control, but the operations load is five to eight times higher
- B L132: *Inputs.* Decay rate 37.5 m/day at design density, $B$ = 77.9 kg/m² (section 10.2); $v$ = 7605.4 m/s; BOL thrust 0.33 N, wet mass 12.40 kg.
- E L148: Choosing the band is a trade between operations load and orbit stability, and Table 10.1 sets it out for EOSAT-1. Each correction costs two `orbit_man
- B L179: \| Blowdown \| 65.79 \| 8.27 \| 1.094 \| 71.2 \|
- B L180: \| Blowdown with 5 g floor \| 64.99 \| 7.92 \| 1.048 \| 74.3 \|
- B L184: The margin is thin. On the conservative capability the budget tolerates drag 4.8 % above the design case. At 1.5 times the design density the requirem
- B L202: \| Option \| $B$ (kg/m²) \| Drag make-up (m/s per year) \| Disposal burn \| Total required (m/s) \| Margin, mean Isp (m/s) \| Margin, blowdown (m/s) \|
- B L212: Option A is the configuration as it stands, and it rests on an area the geometry contradicts. Option B is the configuration corrected and fails by mor
- B L218: `prop.yaml`'s capability of 65.8 m/s (blowdown) counts every gram of the 0.400 kg load, while its own arm interlock refuses to burn the last 5 g. Taki
- B L224: \| S5-DR-04 \| Configured drag area (0.070 m²) is below the bus ram face (0.0827 m²) and far below the orbit-mean area with Sun-tracking wings (0.265 m²
- B L248: \| Capability, blowdown \| 65.79 \| integrated \|
- B L249: \| Capability, blowdown, 5 g floor \| 64.99 \| Worked example 10.1 \|
- B L250: \| Margin (mean / blowdown / floor) \| +2.74 / +1.64 / +0.84 \| +4.3 % / +2.6 % / +1.3 % of the requirement \|
- B L262: Closing the Δv budget is the first test. The second is that the propellant must also last when the burns are flown in mission order, because a blowdow
- B L268: *Method.* Burn the blowdown model forward: active phase, then the six disposal burns, then the disposal share of margins.
- B L272: *Sanity check.* `prop.yaml` quotes 0.145 kg, 14.7 bar, 0.211 kg, 0.044 kg and 0.011 kg; all are reproduced. The 0.400 kg load occupies 323 cm³ of the 
- B L276: The policy of keeping 38 m/s for disposal can be read against these figures. Of the 65.8 m/s blowdown capability, 27.8 m/s is available for the active
- B L282: The budget is verified by analysis: each line is recomputed from its inputs and the roll-up reproduced (Table 10.5), and the capability is computed by
- B L286: A Δv budget has deterministic lines, a margin for model immaturity and a reserve for operations; EOSAT-1 applies 5 % and then 10 %, a factor of 1.155.
- B L298: **10.5** *The 38 m/s policy.* With the blowdown capability, how much Δv is available for the active phase if 38 m/s is reserved for disposal? Compare 

### `books/S5-orbit-determination-control-propulsion/chapters/11_conjunction_assessment.md`

- B L143: *Inputs.* EOSAT-1 period $T$ = 5669.3 s from the TLE mean motion (`orbit.yaml`); target separation 500 m at TCA; BOL thrust 0.33 N, wet mass 12.40 kg,
- T L218: *Inputs.* From the configuration and O1's NUMBER_LOG: longest gap between contacts with the five stations 79.3 min, median 33 min; mean pass 7.5 min; 

### `books/S5-orbit-determination-control-propulsion/chapters/12_propulsion_fundamentals.md`

- B L3: Part IV turns from the orbit to the machine that changes it. Chapters 9 to 11 treated the propulsion system as a source of velocity change with a thru
- T L26: with $g_0$ = 9.80665 m/s² by definition. A specific impulse of one second means one newton of thrust for one newton of propellant weight per second at
- B L28: For EOSAT-1 at BOL, $c$ = 220 × 9.80665 = 2157 m/s, and the mass flow that produces 0.33 N is
- B L32: At the end of the blowdown, with 0.140 N and 196 s ($c$ = 1922 m/s), the mass flow is 0.073 g/s. The **total impulse** of a propulsion system is the i
- B L50: *Inputs.* $m_{dry}$ = 12.0 kg, $m_p$ = 0.400 kg, $I_{sp}$ 220 s (BOL) and 196 s (EOL); isothermal blowdown from 22.0 bar in a 560 cm³ tank, $F \propto
- B L52: *Method.* Rocket equation at the BOL, mean and EOL specific impulses; total impulse at mean specific impulse, $m_p I_{sp} g_0$; independent route by i
- B L54: *Result.* The capability is 70.7 m/s at the BOL specific impulse, 66.9 m/s at the 208 s mean and 63.0 m/s at the EOL value (NUMBERS H2a). The total im
- B L56: *Sanity check.* The mean thrust lies between 0.33 and 0.14 N. The integrated total impulse corresponds to a mass-averaged specific impulse of 803/(0.4
- E L60: Figure 12.1 places EOSAT-1 among the propulsion technologies a CubeSat might carry. At 3.2 % propellant fraction, a cold-gas system at 40 s would give
- B L64: **Figure 12.1** — Velocity change against propellant mass fraction for specific impulses from 40 s to 3000 s, with EOSAT-1 marked and its 64.1 m/s req
- B L68: A propulsion engineer also needs the rocket equation the other way round, as a propellant budget. The propellant loaded is the sum of the propellant t
- B L70: The propellant cost of EOSAT-1's individual manoeuvres, taken from a full tank at mean specific impulse, sets the scale for the operations team: a 29.
- T L96: The ECAPS 1 N thruster has an area ratio of 100 [ECAPS-1N]. Table 12.1 gives the ideal vacuum performance of such a nozzle for two values of $\gamma$ 
- T L107: At an area ratio of 100 the nozzle recovers 87 % of the infinite-expansion thrust coefficient (for $\gamma$ = 1.20). Larger area ratios add little thr
- B L109: **Worked example 12.2 — What the LMP-103S datasheet implies about the chamber.**
- B L111: An ideal specific impulse for LMP-103S needs its chamber temperature and the molar mass of its products. No open source verified for this edition give
- B L119: *Sanity check.* The effective $c^*$ derived from delivered performance is lower than the ideal value of any plausible chamber because it absorbs every
- B L137: **Low Reynolds number.** The throat Reynolds number, $Re_t = 4\dot m / (\pi d_t \mu)$, measures the importance of viscosity in the throat. For EOSAT-1
- B L141: ### 12.4.1 Thrust and specific impulse through the blowdown
- B L143: The decomposition of section 12.3 explains the shape of `prop.yaml`'s blowdown model. Thrust is $F = C_F\, p_c A_t$. The throat area is fixed and the 
- B L145: The ECAPS 1 N datasheet allows a rough check. Reading its two ranges as corresponding endpoints, 0.25 N at 4.5 bar and 1 N at 22 bar [ECAPS-1N], gives
- B L147: Specific impulse falls by 10.9 % over EOSAT-1's blowdown in the configured model, from 220 s to 196 s. The mechanisms of this section account for a fa
- T L155: Small thrusters are often fired in pulses, both for attitude control on spacecraft that use their thrusters for it and for fine orbit corrections. Pul
- B L157: The **impulse bit** is the impulse delivered by the shortest pulse the valve and controller can produce. EOSAT-1's minimum valve on-time is taken as 0
- T L159: The **pulse-mode efficiency** describes how specific impulse in short pulses compares with steady state. During a short pulse the valve opening and cl
- B L161: The **duty cycle** is the fraction of time the valve is open in a pulse train. It matters thermally: the catalyst bed is kept hot by the reaction, and
- E L163: Life is measured in pulses and in accumulated firing time. ECAPS reports for its 1 N unit 60 000 pulses, 25 hours of accumulated firing and a longest 
- B L169: A CubeSat propulsion module is limited by volume at least as much as by mass. The figure of merit for volume is the **density-specific impulse**, the 
- B L177: \| LMP-103S (ADN monopropellant) \| EOSAT-1, ECAPS HPGP \| 1240 (`prop.yaml`, [ECAPS-1N]) \| 220 (EOSAT-1 BOL) \| 272.8 \| 0.305 \|
- B L184: LMP-103S needs less than a fifth of the volume of a cold-gas system for the same total impulse (density-specific impulse 5.6 times that of R134a). The
- T L188: - **Storability.** The propellant must remain stable in the tank for years at the temperatures the spacecraft sees. Each green monopropellant has a st
- B L190: - **Power.** Monopropellant catalyst beds need preheat (12 W for 20 minutes on EOSAT-1, 8–10 W regulated for the ECAPS 1 N unit [ECAPS-1N]); cold gas 
- B L193: Figure 12.2 maps the units cited in this chapter by thrust and specific impulse, with EOSAT-1's blowdown range as a line.
- B L197: **Figure 12.2** — Specific impulse against thrust for CubeSat propulsion units, from their public datasheets, with EOSAT-1's blowdown range (22 to 9.3
- B L201: The ECAPS 100 mN unit runs at 30–100 mN over an inlet range of 2.3–4.5 bar, and the 1 N unit at 0.25–1 N over 4.5–22 bar [ECAPS-100mN; ECAPS-1N]. EOSA
- B L211: \| Quantity \| BOL \| EOL (blowdown end) \| Basis \|
- B L213: \| Tank pressure \| 22.0 bar \| 9.33 bar \| `prop.yaml`; isothermal $PV$ = constant with 237 cm³ initial ullage in 560 cm³ \|
- B L214: \| Thrust \| 0.33 N \| 0.140 N \| `prop.yaml`, $F \propto P$ \|
- B L222: \| Total impulse \| 816 N s (mean Isp); 803 N s (blowdown) \| \| Worked example 12.1 \|
- B L223: \| Firing time \| 4055 s (1.13 h) \| \| blowdown integration \|
- B L224: \| Capability \| 66.9 m/s (mean Isp); 65.8 m/s (blowdown); 65.0 m/s (5 g floor) \| \| Chapter 10 \|
- B L228: The tank-pressure row can be checked by hand: the 0.400 kg load occupies 0.400/1240 = 323 cm³, leaving 237 cm³ of ullage, and when the liquid is gone 
- B L234: The rocket-equation results are verified by two routes (closed form at fixed specific impulse, and integration through the blowdown) and the mass-aver
- B L238: Thrust is the momentum flux plus the pressure thrust at the nozzle exit, and specific impulse is the effective exhaust velocity divided by $g_0$; EOSA
- B L244: **12.2** *Specific impulse from thrust and flow.* A thruster produces 0.33 N at a mass flow of 0.153 g/s. Compute its specific impulse.
- B L250: **12.5** *Impulse bit.* If the valve's minimum on-time were reduced to 0.05 s, what impulse bit and velocity increment would EOSAT-1 have at the end o
- E L256: **12.8** *Micro-nozzle Reynolds number.* A thruster with one tenth of EOSAT-1's BOL thrust runs at the same chamber pressure, specific impulse and gas
- B L266: **12.4** LMP-103S 0.305 L, water 0.556 L, R134a 1.72 L, butane 2.05 L. Only the first two fit in a 1U module with room for tank structure, ullage, val
- T L280: - [BUSEK-BGTX5] Busek, *BGT-X5 Monoprop*, product page, checked 2026-12-01.
- T L282: - [ECAPS-1N] Bradford ECAPS, *1N HPGP Thruster*, product page, checked 2026-12-01.
- T L283: - [ECAPS-100mN] Bradford ECAPS, *100mN HPGP Thruster*, product page, checked 2026-12-01.

### `books/S5-orbit-determination-control-propulsion/chapters/13_chemical_propulsion_systems.md`

- B L3: Chapter 12 derived thrust, specific impulse and the rocket equation for a thruster in isolation. A thruster on its own moves nothing. It needs a tank 
- B L9: 1. Design a blowdown or regulated feed system and size its tank, ullage and pressurant.
- B L10: 2. Predict thrust and specific impulse through a blowdown, and bound the error of the isothermal model.
- T L11: 3. Compare cold gas, warm gas, monopropellant and green propellants for a stated mission.
- T L12: 4. Define the thermal, power, attitude and interlock interfaces of a monopropellant module and check them against the spacecraft's resources.
- T L17: ## 13.1 System architecture: tank, pressurant, valves, filters, thrusters
- B L22: - **Pressurisation.** A gas (nitrogen or helium for liquids; the propellant's own vapour for liquefied cold gases such as R134a or butane) supplies th
- B L24: - **Isolation.** Latch valves, which hold their last position without power, separate the tank from the thruster during launch and between burns. They
- T L26: - **Metering.** A flow-control valve (FCV, also called the thruster valve) opens for the burn. Its opening time sets the impulse, and its minimum reli
- T L27: - **Conversion.** The thruster turns the propellant's stored energy into a jet: by expansion alone in a cold-gas thruster, by electrical heating in a 
- B L32: The chain is the same for every option; what changes is which functions are needed and how much each costs in mass and volume. A cold-gas system needs
- B L38: ### 13.2.1 Blowdown: isothermal and adiabatic, and the blowdown ratio
- B L40: In a blowdown system the pressurant shares the tank with the propellant, separated from it by a diaphragm or a surface-tension device. The tank is loa
- B L48: When the tank is empty the gas fills it, and the end pressure is $P_{end} = P_0 V_{u,0}/V_t$. The ratio $B = V_t/V_{u,0} = P_0/P_{end}$ is the **blowd
- B L50: Sizing the tank goes the other way round. Given the propellant volume and a chosen blowdown ratio,
- B L64: A regulated system stores the pressurant separately at high pressure (typically 100–300 bar for helium) and admits it to the propellant tank through a
- B L70: A blowdown tank for a liquid must deliver gas-free liquid whatever the direction of the acceleration and whether there is any at all. Diaphragms, bell
- T L84: A cold-gas thruster expands a stored gas through a nozzle without adding energy. Its exhaust velocity is bounded by the gas's stagnation enthalpy, $v_
- B L86: Cold-gas systems are simple, cheap, safe to handle and tolerant of contamination, and their impulse bit can be very small. Their weakness is volume. T
- T L88: **Warm-gas and resistojet** systems heat the gas electrically before the nozzle. Since $v_e$ grows with $\sqrt{T_c}$, raising the stagnation temperatu
- T L92: ## 13.4 Monopropellants
- T L94: A monopropellant is a single liquid that releases energy when it decomposes over a catalyst, so it needs one tank, one set of valves and no mixture-ra
- T L96: ### 13.4.1 Hydrazine and its catalyst
- B L98: Hydrazine has been the standard spacecraft monopropellant for decades. It decomposes exothermically over a catalyst bed into a hot mixture of nitrogen
- B L100: ### 13.4.2 Green monopropellants: LMP-103S and ASCENT
- T L102: Two families of lower-toxicity monopropellant are in service on small spacecraft.
- B L104: **LMP-103S** is a blend based on ammonium dinitramide (ADN), developed in Sweden and flown in Bradford ECAPS' high-performance green propulsion (HPGP)
- T L106: **ASCENT** (formerly AF-M315E) is based on hydroxylammonium nitrate (HAN). It was developed by the US Air Force Research Laboratory and flown on NASA'
- T L108: Both green propellants are classified for transport and handling as less hazardous than hydrazine, which is what makes them practical for rideshare Cu
- T L110: ### 13.4.3 Catalyst-bed preheat: thermal and power interfaces
- T L112: A green monopropellant thruster will not fire reliably, and its catalyst degrades quickly, unless the bed is hot before propellant arrives. Preheat is
- T L130: A propulsion schematic shows every fluid component in order from tank to nozzle, with each valve's normal state (normally open, NO; normally closed, N
- B L140: ## 13.6 EOSAT-1's blowdown module
- B L142: EOSAT-1 carries a 1U green-monopropellant blowdown module with a single thruster on the −X face, thrusting along +X. Its configuration is in `prop.yam
- B L146: **Figure 13.1** — EOSAT-1 propulsion schematic: 560 cm³ tank with nitrogen ullage, fill/drain port and pressure transducer, filter, two latch-valve br
- B L150: The configuration does not say how the propellant is kept at the outlet. This book assumes an elastomeric diaphragm, the common choice for small blowd
- B L152: ### 13.6.1 Tank, ullage and the 2.36 blowdown ratio
- B L154: `prop.yaml` loads 0.400 kg of LMP-103S at 1240 kg/m³ into a 560 cm³ tank pressurised to 22.0 bar. Table 13.1 collects the derived values.
- B L160: \| Propellant volume \| 322.6 cm³ \| 0.400 kg / 1240 kg/m³ \|
- B L162: \| Blowdown ratio \| 2.36 \| 560 / 237.4 \|
- B L163: \| End pressure, isothermal \| 9.33 bar \| 22.0 / 2.36 \|
- B L165: \| Nitrogen pressurant mass \| 6.00 g \| ideal gas at 22.0 bar and 20 °C [ASSUMPTION: loading temperature] \|
- B L168: *[Source: `analysis/ch13_blowdown.py`]*
- B L170: The last row holds a point that returns in Chapter 15. In an isothermal blowdown the product $PV$ of the gas is constant, so the energy the pressurant
- B L174: The thruster model follows Chapter 12: thrust proportional to tank pressure, $F = F_0 P/P_0$ with $F_0$ = 0.33 N, and specific impulse linear in press
- B L176: ![Figure 13.2](figures/out/fig_s5_13_2_blowdown.png)
- B L178: **Figure 13.2** — EOSAT-1 tank pressure, thrust and specific impulse against propellant used. Solid: isothermal blowdown as configured. Dashed: adiaba
- B L180: *[Source: `figures/scripts/fig_s5_13_2_blowdown.py`; data from `prop.yaml`]*
- B L182: **Worked example 13.1 — EOSAT-1's blowdown, isothermal and adiabatic.**
- B L184: *Inputs.* `prop.yaml`: tank 560 cm³, propellant 0.400 kg at 1240 kg/m³, 22.0 bar BOL, thrust 0.33 N at BOL proportional to pressure, specific impulse 
- B L186: *Method.* Integrate the isothermal blowdown in 0.05 s steps, accumulating velocity change $F/m\,dt$, impulse $F\,dt$ and propellant $F/(I_{sp} g_0)\,d
- B L188: *Result.* Isothermally, the full load delivers 65.79 m/s and 803 N s in 4055 s of firing, at a mean thrust of 0.198 N and a mass-averaged specific imp
- B L190: *Sanity check.* The integrated capability, total impulse and firing time reproduce `prop.yaml`'s 65.8 m/s and NUMBERS H2b/H2c exactly, and the mean-Is
- B L192: *[Source: `analysis/ch13_blowdown.py`]*
- T L196: ### 13.6.3 Interfaces: catalyst-bed heater, valves, interlocks and the thrust offset
- T L198: The module touches four other subsystems: thermal control for the catalyst-bed heater and the tank temperature, power for the heater and valve drivers
- B L200: **Thermal and power.** The catalyst-bed heater is 12 W on TCS circuit 2, commanded by `HEATER_THRUSTER` and billed on the EPS `prop` line (`tcs.yaml`,
- T L202: **Worked example 13.2 — Catalyst-bed preheat time and energy.**
- T L214: A preheat from a cold module takes more than the configured 20 minutes, so a timeline that allows exactly 20 minutes (the planner's `orbit_manoeuvre` 
- B L216: **Attitude.** The thruster's axis passes 5 mm from the centre of mass (`prop.yaml` thrust_offset_mm), so every burn applies a torque $\tau = d F$ to t
- T L220: which depends only on the offset, the mass and the velocity change and is independent of the thrust level and the burn duration. A weaker thruster tak
- B L224: *Inputs.* Offset $d$ = 5.0 mm, BOL thrust 0.33 N (`prop.yaml`); four RW-0.03-class wheels of 30 mN m s each in a pyramid at 30° elevation, giving 36.7
- B L242: At BOL the wheels about X or Y saturate after 22 s of firing and at the end of the blowdown after 53 s. The magnetorquers cannot help during a burn, b
- T L260: *Options.* (a) Specify and verify a smaller offset: 0.53 mm lets a 5.72 m/s burn fit within the X/Y authority without pre-bias, which needs a measured
- B L262: **Software.** Arming is a two-step sequence: `PROP_SET_BURN` loads the burn, and `PROP_ARM` with the code 0xA5C3 within 300 s arms it (`prop.yaml` arm
- B L268: *Inputs.* 22.0 bar set at 20 °C [ASSUMPTION: loading temperature]; 322.6 cm³ of liquid and 237.4 cm³ of ullage at that temperature; volumetric expansi
- B L281: *[Source: `analysis/ch13_blowdown.py`]*
- B L285: **Design-review finding S5-DR-11. MEOP is not defined, and a credible hot case exceeds both 22 bar and the 24 bar arm interlock.**
- B L287: *Observation.* `prop.yaml` gives 22.0 bar at BOL and an arm interlock at 24 bar, with no temperature for either; EOSAT1_EXTENSIONS X6 proposed MEOP = 
- B L291: *Consequence.* Two effects. Operationally, a hot module would block every burn through the tank-pressure interlock until it cooled. For verification, 
- B L295: ### 13.6.4 Trade: what else could fly EOSAT-1's 64.1 m/s?
- B L297: A propulsion choice is made by trade study, against the requirement and the spacecraft's resources. EOSAT-1's requirement is 64.1 m/s within a 1U modu
- B L307: **Table 13.4** — Propulsion options for EOSAT-1's 64.1 m/s requirement, from public datasheets.
- B L309: \| Option \| Δv from rated total impulse (m/s) \| Meets 64.1 m/s \| Units needed \| Time for 5.72 m/s (s) \| Power (W) \|
- B L311: \| EOSAT-1 baseline, LMP-103S blowdown \| 65.8 \| yes, +1.6 m/s \| 0.98 \| 211 at BOL thrust \| 12 (preheat) \|
- B L326: The blowdown results are verified by analysis and by reproduction: the integrated capability, impulse and firing time reproduce the configuration's fi
- B L330: A small chemical propulsion module chains storage, pressurisation, propellant management, isolation, conditioning, metering and conversion. In a blowd
- B L334: **13.1** *Tank sizing.* Size a blowdown tank for 0.500 kg of LMP-103S at a blowdown ratio of 3. Give the tank volume and the initial ullage.
- B L336: **13.2** *Adiabatic against isothermal.* Compute EOSAT-1's end-of-blowdown pressure if the whole load were expelled adiabatically, and the gas tempera
- B L344: **13.6** *Slosh frequency.* Estimate the first slosh frequency of EOSAT-1's propellant under BOL thrust with the pendulum model, taking the pendulum l
- B L350: **13.9** *Loading more propellant.* If EOSAT-1's tank were loaded so that its end-of-blowdown pressure equalled the 6 bar arm interlock, what propella
- B L356: **13.2** Adiabatic 6.62 bar and −65 °C, against 9.33 bar isothermal.
- T L376: - [BUSEK-BGTX5] Busek, *BGT-X5 Monoprop*, product page, checked 2026-12-01.
- T L378: - [ECAPS-1N] Bradford ECAPS, *1N HPGP Thruster*, product page, checked 2026-12-01.
- T L379: - [ECAPS-100mN] Bradford ECAPS, *100mN HPGP Thruster*, product page, checked 2026-12-01.

### `books/S5-orbit-determination-control-propulsion/chapters/14_electric_propulsion.md`

- E L3: A chemical thruster carries its energy in the propellant, and the chemistry caps the exhaust velocity at a few kilometres per second. An electric thru
- T L10: 2. Describe the physics of resistojets, gridded ion, Hall-effect and electrospray or FEEP thrusters, and compute their exhaust velocities from first p
- T L22: An electric thruster converts input electrical power $P$ into jet power with a total efficiency $\eta = P_{jet}/P$, which includes the power processin
- T L30: At fixed power and efficiency, thrust falls in inverse proportion to specific impulse: doubling $I_{sp}$ halves the propellant for a given Δv and halv
- T L38: The NANO R3 point shows what the total efficiency of a small unit can be. Its jet power at 350 µN and 2500 s is 4.29 W, against a datasheet input of 3
- B L40: For comparison, EOSAT-1's monopropellant thruster at BOL produces 0.33 N at 220 s, a jet power of 356 W from chemical energy. No 6U spacecraft could s
- E L54: at which the two masses are equal. The result is a design guide. It assumes the manoeuvre uses the full power for the full time and that propellant an
- T L60: ## 14.2 Electrothermal thrusters
- T L62: Electric thrusters differ in how they give the propellant its energy. Figure 14.2 sets the principles side by side before the following sections take 
- T L66: **Figure 14.2** — Principles of the four electric thruster families, redrawn from first principles: a resistojet heats the gas and expands it in a noz
- T L70: The simplest electric thruster heats a gas electrically and expands it through a nozzle. In a **resistojet** the gas flows over a resistively heated e
- T L76: **Table 14.1** — Ideal exhaust velocity of electrothermal thrusters (infinite expansion, frozen $\gamma$).
- T L87: The water row at 600 K agrees with the 150 s that Chapter 12 assumed for a water resistojet (Table 12.2), which serves as an independent check on that
- T L91: ## 14.3 Gridded ion thrusters
- T L93: A gridded ion thruster ionises its propellant in a discharge chamber, extracts the positive ions through a set of closely spaced grids held at a large
- T L109: independent of the propellant. At 1000 V across 1 mm the limit is 7.87 N/m², or 0.79 mN per square centimetre of grid before allowing for the grid's t
- T L113: The thruster also needs a **neutraliser**, a cathode that emits electrons into the beam at the same rate as ions leave. Without it, the spacecraft wou
- T L119: ## 14.4 Hall-effect thrusters
- T L121: A Hall-effect thruster accelerates ions in an annular channel without grids. An anode at the back of the channel and a cathode outside it set up an ax
- T L123: The same electrostatic relation as for a gridded thruster bounds the exhaust velocity. A xenon ion that fell through the whole discharge voltage of 30
- T L129: ## 14.5 Electrospray and FEEP thrusters
- T L131: Electrospray thrusters extract ions, or charged droplets, directly from a liquid by a strong electric field at the tip of a sharp emitter. At a suffic
- T L139: The liquid metal must be kept molten, which in the case of indium (melting point about 157 °C [ASSUMPTION: handbook value]) needs a heater and a warm-
- T L145: **Table 14.2** — Electric thruster families compared.
- T L162: **Power and duty cycle.** The thruster draws its power from the array and battery. The energy available for propulsion per orbit is the orbit-average 
- E L166: **Firing in sunlight only.** The power budget can be checked arc by arc. EOSAT-1's simulator-verified figures (end-of-life orbit-average generation 45
- T L198: Electric propulsion brings integration issues that a monopropellant does not.
- T L200: **Neutralisation and charging.** An ion beam carries positive charge away from the spacecraft. The NANO R3 at 350 µN and 2500 s expels $1.43 \times 10
- T L202: **Plume impingement and contamination.** The beam diverges, and ions and neutral particles from the edge of the plume strike nearby surfaces. They ero
- T L204: **Electromagnetic compatibility.** High-voltage power processing and a plasma near the spacecraft produce conducted and radiated emissions. The thrust
- E L208: **Thermal and power.** A unit that dissipates most of its input as heat, for weeks at a time, is a large thermal load on a 6U. The NANO R3 at 45 W put
- E L210: **Life.** Electric thrusters wear while they fire. Ion bombardment erodes the grids of a gridded thruster and the channel walls of a Hall thruster, an
- T L212: **Test.** Electric thrusters need high-vacuum facilities for performance and life tests, because background gas changes the discharge and the thrust m
- E L216: ## 14.8 What-if: EOSAT-1 with an FEEP thruster
- B L218: EOSAT-1 carries a 1.15 kg (dry) monopropellant module with 0.400 kg of LMP-103S (`prop.yaml`). Suppose instead it carried an ENPULSION NANO R3 [ENPULS
- E L228: **Table 14.3** — EOSAT-1 with an ENPULSION NANO R3 in place of its monopropellant module.
- T L253: **Collision avoidance with an electric thruster.** The 29.4 mm/s avoidance burn of Chapter 11 takes 17.3 minutes of thrust and 13 Wh at 350 µN, during
- E L255: **What else changes.** The thruster's plume must clear the deployed wings and the imager aperture, the neutraliser becomes a single point of failure f
- E L261: The power relation is verified dimensionally and against the 75 mN/kW figure of the survey, which it reproduces for realistic efficiencies. The electr
- E L265: An electric thruster's input power is $F v_e/(2\eta)$, so thrust per unit power falls as specific impulse rises; small units reach about 8 mN/kW (the 
- T L269: **14.1** *Power for a given thrust.* What input power does a thruster need to produce 1 mN at 1500 s with a total efficiency of 0.4?
- T L279: **14.6** *Hall thruster for a 12U.* A 24 kg 12U needs 300 m/s from a 100 W Hall thruster at 1500 s and 50 % total efficiency. Compute the thrust, the 
- T L283: **14.8** *Child–Langmuir limit.* What is the space-charge-limited thrust density of a gridded ion thruster with 1200 V across a 1 mm gap, and what gri
- T L309: - [EP-GOEBEL] Goebel, D. M. and Katz, I., *Fundamentals of Electric Propulsion: Ion and Hall Thrusters*, JPL Space Science and Technology Series, Jet 

### `books/S5-orbit-determination-control-propulsion/chapters/15_end_of_life_disposal.md`

- B L3: Part V brings the spacecraft to the end of its life and the propulsion system to the end of its verification. Every satellite in low Earth orbit will 
- B L129: *Consequence.* The extra 1.36 m/s, carried through the budget's 5 % margin and 10 % reserve, is 1.57 m/s against the +1.6 m/s blowdown margin of Chapt
- T L231: 2. **Vent the pressurant** to a low residual pressure, through a dedicated vent valve or through the thruster once the liquid has gone.
- B L237: The pressurant is the difficulty. Section 13.6.1 showed that in an isothermal blowdown the gas's stored energy is constant: at depletion the nitrogen 
- B L239: **Design-review finding S5-DR-13. The blowdown tank cannot be passivated as designed.**
- B L243: *Analysis.* At depletion the gas is at 9.33 bar in 560 cm³ and stores 1306 J; its pressure is above the 0.69 MPa pressure-vessel threshold of ECSS-E-S
- T L247: *Options.* (a) Add a gas-side vent valve with its own inhibit, operated as the last step of NOM-014; this adds a component and a leak path. (b) Use a 
- B L298: The IADC guidelines limit LEO post-mission lifetime to 25 years and ask for a 90 % disposal success probability; the FCC and ISED limit it to five yea
- B L332: **15.6** Deplete propellant by firing; vent pressurant; leave valves open; latch the propulsion inhibit. Unvented: 1306 J at 9.33 bar.

### `books/S5-orbit-determination-control-propulsion/chapters/16_propulsion_verification_safety.md`

- B L3: A propulsion module is the one subsystem on a small spacecraft that can hurt people on the ground and destroy the spacecraft next to it on the launche
- E L21: The **model philosophy** decides which physical models are built and what each is used for. The series baseline for EOSAT-1 is a protoflight model, wi
- E L23: - **The thruster** is a supplier's qualified product (or, for EOSAT-1, the generic scaled unit of extension X4 with the ECAPS 1 N HPGP as its referenc
- B L44: **Design pressures.** Proof pressure is the product of the maximum design pressure (MDP) and the proof factor, and design burst pressure the product o
- B L54: *Inputs.* Three candidate MDPs: 22.0 bar (the configured BOL pressure, extension X6's original proposal), 24.0 bar (the arm-interlock ceiling) and 24.
- B L62: \| Item (factors) \| MDP 22.0 bar: proof / burst \| MDP 24.0 bar: proof / burst \| MDP 24.76 bar: proof / burst \|
- B L72: The choice of MDP moves every level by up to 12.5 %. Taking 22.0 bar, as extension X6 first proposed, would proof-test the tank at 27.5 bar while it c
- B L78: *Inputs.* Pressurant 6.00 g of nitrogen (Table 13.1); propellant 0.400 kg; design life 3 years (series baseline); an allowance of 1 % of each over the
- B L104: **Valves.** Each latch valve and the flow-control valve is tested for internal leakage across the seat, external leakage, response time (opening and c
- B L106: **Pressure transducer.** The transducer is calibrated across its range and temperature, because it is the only measurement of propellant remaining in 
- T L108: **Filter.** The filter's rating is checked against the smallest passage downstream (the thruster's injector and throat, a third of a millimetre across
- T L110: ### 16.3.2 Thruster hot fire and catalyst-bed life
- B L112: Hot-fire testing in a vacuum chamber measures what Chapter 12 showed cannot be computed reliably: thrust and specific impulse against inlet pressure, 
- E L114: Life is qualified on separate units. ECAPS reports for its 1 N HPGP thruster 60 000 pulses, 25 hours of accumulated firing and a longest single firing
- T L122: A flow test with a simulant measures the system's pressure drop from tank to thruster inlet at flight flow rates, which confirms the assumption of Cha
- B L126: The module is vibration-tested and shock-tested loaded, because the liquid's mass and slosh change the dynamic response. Loading real propellant for a
- T L138: - the EPS `prop` power line, a switched output that is off by default and is the last line in the load-shed order (`eps.yaml`), which powers the valve
- B L143: **Design-review finding S5-DR-14. The two latch valves are parallel branches, so they count as one inhibit, and branch A is open at power-on.**
- B L145: *Observation.* Extension X6 maps the CubeSat specification's three inhibits to latch valve A, latch valve B and the FCV. In the configuration and the 
- B L151: *Options.* (a) Integrate and launch with both latch valves closed (latching valves hold their position without power), so that the latch pair is one i
- T L167: The green monopropellants were developed to reduce the handling burden of hydrazine (Chapter 13), and they do. They remain energetic liquids. Loading 
- B L180: - **Burn aborts.** Attitude error above 2°, tank pressure below 4 bar, catalyst bed above 350 °C, burn time above 300 s, latch valves closed, propella
- T L181: - **Monitoring.** S12 monitors the tank pressure band and its rate of change (the leak detector), the catalyst-bed temperature, propellant remaining a
- B L184: The leak detector's sensitivity is set by the transducer. In a blowdown tank a liquid leak $\dot m_L$ enlarges the ullage at $\dot m_L/\rho$, so the p
- B L192: *Inputs.* The simulator's default injected leak, 2 mg/s (`prop_basic` failure specification); transducer noise 0.05 bar (1σ) [ASSUMPTION: to be replac
- B L196: *Result.* At BOL the pressure falls at 0.54 bar/h; the leak is detected after 16.7 min, having lost 2.0 g, and would empty the tank in 2.3 days. After
- B L202: The example supports the design choice of an on-board isolation rule. EOSAT-1 is in contact with a ground station for a small fraction of each orbit, 
- B L214: \| Performance model \| Measured $F(P)$ and $I_{sp}(P)$ from acceptance hot fire, replacing the linear model of `prop.yaml`; blowdown law with the tank'
- B L216: \| Limits \| Tank pressure band (6–24 bar arm interlock, 4 bar abort), catalyst bed (180 °C arm, 350 °C abort), propellant floor 5 g, attitude error 2°,
- B L246: \| PR-01 \| Deliver at least 64.1 m/s with 0.400 kg of propellant \| A, T \| M \| rocket equation through the blowdown (Ch 12–13); Isp(P) from hot fire at 
- B L247: \| PR-02 \| Thrust 0.33 N at 22.0 bar, proportional to pressure \| T \| C \| hot-fire thrust-stand test at 22, 15 and 9.3 bar \|
- B L249: \| PR-04 \| 560 cm³ tank holds the load with ullage at 22.0 bar \| I, A \| C \| volume by weighing a water fill; ullage by analysis \|
- B L252: \| PR-07 \| Catalyst bed reaches 180 °C with 12 W in at most 20 min \| T, A \| M \| thermal-vacuum preheat test; RC model correlation (Ch 13) \|
- B L254: \| PR-09 \| Burn aborts at attitude error > 2°, P < 4 bar, catbed > 350 °C, t > 300 s \| T \| S \| fault-injection tests in the software validation facilit
- E L277: Propulsion verification shows both that the module performs and that it cannot fire unless commanded. With a protoflight approach, life and burst evid
- B L291: **16.6** *Stuck-open valve.* A latch valve sticks open with a seeping FCV at the simulator's default 20 mg/s, after the active phase (0.255 kg remaini
- T L316: - [ECAPS-1N] Bradford ECAPS, *1N HPGP Thruster*, product page, checked 2026-12-01.

### `books/S5-orbit-determination-control-propulsion/chapters/91_appendix_a_constants.md`

- B L44: \| LMP-103S density \| 1240 kg/m³ \| `prop.yaml`; confirmed by [ECAPS-1N] density impulse \|
- B L45: \| LMP-103S volumetric expansion \| 5 × 10⁻⁴ K⁻¹ \| [ASSUMPTION] Chapter 13 \|
- T L91: \| $\eta$ \| electric thruster total efficiency \| – \|

### `books/S5-orbit-determination-control-propulsion/chapters/92_appendix_b_derivations.md`

- B L81: ## B.5 Blowdown relations
- B L87: For a reversible adiabatic gas, $P V_u^\gamma$ and $T V_u^{\gamma - 1}$ are constant. The tank volume for a propellant volume $V_p$ and blowdown ratio
- B L91: The work the gas can do expanding isentropically to vacuum is its internal energy, $U = PV/(\gamma - 1)$. In an isothermal blowdown $PV$ is constant, 
- B L95: *Check.* EOSAT-1: $V_p$ = 322.6 cm³, $B$ = 2.36 gives $V_t$ = 560.0 cm³; $P_{end}$ = 22.0/2.36 = 9.33 bar; the adiabatic end pressure $22.0 \times 0.4
- T L107: ## B.7 Catalyst-bed preheat as a first-order system

### `books/S5-orbit-determination-control-propulsion/chapters/93_appendix_c_tool_validation.md`

- B L43: Stand-in: `analysis/ch09_common.py` (configuration reader and blowdown model) with `ch09_*`, `ch10_budget.py`, `ch12_rocket_eq.py`, `ch13_blowdown.py`
- B L49: \| (a) `prop.yaml` capability 66.9 / 65.8 m/s and requirement 64.1 m/s \| rounding \| 66.88 / 65.79 m/s; 64.14 m/s; margins +2.74 / +1.64 m/s against the
- B L52: \| Blowdown end pressure 9.33 bar and firing time 4055 s \| – \| reproduced \| Ch 13, Worked example 13.1 \| met \|

### `books/S5-orbit-determination-control-propulsion/chapters/94_appendix_d_datasheet.md`

- B L73: \| Propellant \| LMP-103S (ADN-class), 0.400 kg, 1240 kg/m³ (322.6 cm³) \| CFG `prop.yaml` \|
- B L74: \| Tank \| 560 cm³, 237.4 cm³ initial ullage, nitrogen \| CFG; NUMBERS_ch13 \|
- B L76: \| Pressure, BOL / EOL \| 22.0 / 9.33 bar (blowdown ratio 2.36, isothermal) \| CFG; NUMBERS_ch13 \|
- B L82: \| Thruster identity \| generic LMP-103S thruster scaled to 0.33 N; nearest real unit ECAPS 1 N HPGP \| X4 \|
- B L87: \| Capability, mean Isp / blowdown / 5 g floor \| 66.9 / 65.8 / 65.0 m/s \| H2a, H2b; NUMBERS_ch10; finding S5-DR-08 \|
- B L88: \| Total impulse, mean Isp / blowdown \| 816 / 803 N s \| H2c; NUMBERS_ch12, ch13 \|
- E L90: \| Catalyst-bed heater \| 12 W; preheat to 180 °C in 15.5–21.6 min (3.1–4.3 Wh) for module at 25 to −10 °C; 20 min nominal (4.0 Wh) \| CFG `prop.yaml`, `
- T L91: \| Catalyst-bed thermal model \| 50 J/K, 0.0417 W/K to module, τ 1199 s; thermostat 190–230 °C \| CFG `tcs.yaml` \|
- B L94: \| Arm interlocks \| catbed ≥ 180 °C; tank 6–24 bar; propellant ≥ 5 g; AOCS mode 4, 5 or 9; attitude error < 2°; SoC ≥ 45 %; phase ≥ 6; no eclipse burn;
- B L95: \| Burn aborts \| attitude error > 2°; P < 4 bar; catbed > 350 °C; burn > 300 s (raised by `PROP_SET_LIMITS`) \| CFG \|
- B L119: \| Margin against mean-Isp / blowdown capability \| +2.74 / +1.64 \| NUMBERS_ch10 \|
- B L133: \| Pressurant after depletion \| 9.33 bar, 1306 J \| NUMBERS_ch13, ch15; finding S5-DR-13 \|

### `books/S5-orbit-determination-control-propulsion/chapters/95_appendix_e_glossary.md`

- T L5: **Abort (burn abort).** On-board termination of a burn when a protection threshold is crossed (attitude error, low pressure, catalyst-bed over-tempera
- B L7: **Adiabatic blowdown.** Expansion of the pressurant with no heat exchange, so the gas cools and its pressure falls faster than in an isothermal blowdo
- B L21: **Blowdown.** Feed system in which the pressurant shares the propellant tank and pressure falls as propellant is used. Ch 13.
- B L23: **Blowdown ratio.** Ratio of tank volume to initial ullage, equal to the ratio of initial to final pressure in an isothermal blowdown. Ch 13.
- B L29: **Catalyst bed.** The heated bed in a monopropellant thruster on which the propellant decomposes. Ch 13.
- T L63: **Electrospray, FEEP.** Electric thrusters that emit ions from a liquid surface in a strong field; FEEP uses a liquid metal. Ch 14.
- T L69: **Flow-control valve (FCV).** The valve that opens the propellant flow to the thruster for a burn. Ch 13.
- T L77: **Gridded ion thruster.** Electric thruster that accelerates ions from a plasma through charged grids. Ch 14.
- T L79: **Hall-effect thruster.** Electric thruster that accelerates ions in a quasi-neutral plasma with crossed axial electric and radial magnetic fields. Ch
- T L83: **Impulse bit.** The smallest impulse a thruster can deliver reliably. Ch 12.
- B L89: **Isothermal blowdown.** Expansion of the pressurant at constant temperature ($PV$ constant); the configured model. Ch 13.
- B L91: **Latch valve.** A valve that holds its last position without power, used for isolation. Ch 13.
- T L101: **Monopropellant.** A single propellant that releases energy by catalytic decomposition. Ch 13.
- T L105: **Neutraliser.** Electron source that balances the ion beam of an electric thruster. Ch 14.
- T L133: **Resistojet.** Electrothermal thruster that heats a gas electrically. Ch 14.

### `books/S5-orbit-determination-control-propulsion/chapters/96_appendix_f_findings_register.md`

- B L36: \| S5-DR-01 \| The design density 6.45 × 10⁻¹³ kg/m³ is quoted at 513 km, the simulator-convention altitude; the WGS 84 mean altitude is 505.8 km \| Dens
- B L39: \| S5-DR-04 \| The configured drag area 0.070 m² (B 77.9 kg/m²) is below the bus ram face (0.0827 m²); with Sun-tracking wings the orbit-mean area is 0.
- B L43: \| S5-DR-08 \| The capability counts the 5 g below the arm-interlock floor \| Capability 65.0 instead of 65.8 m/s; blowdown margin +0.84 instead of +1.64
- T L45: \| S5-DR-10 \| The 5 mm thrust offset puts more momentum into the wheels than they can store in any burn above about 0.6 m/s \| $H = d\,m\,\Delta v$: 52.
- B L46: \| S5-DR-11 \| MEOP is not defined; with 22.0 bar set at 20 °C, the tank reaches the 24 bar arm interlock at 41.9 °C and 24.76 bar at 50 °C \| Gas law wi
- B L48: \| S5-DR-13 \| The blowdown tank cannot be passivated as designed: no gas-side vent, and the (assumed) diaphragm traps the pressurant at 9.33 bar and 13
- B L49: \| S5-DR-14 \| The two latch valves are parallel branches, so they count as one inhibit; branch A is open at power-on in the simulator, leaving two hard
- B L58: - **Budget margin (S5-DR-01, S5-DR-08, S5-DR-12).** Each of these alone consumes most or all of the +1.6 m/s blowdown margin; together they leave the 

### `books/S5-orbit-determination-control-propulsion/figures/scripts/fig_s5_09_3_timeline.py`

- B L18: # re-assert mode 10 s, set/arm/execute, burn dwell 120 s, catbed wait up to 600 s (worst)
- B L19: segs = [("prop line on, NOMINAL mode, latch valves open", 0, 20, COLORS["grey"]),
- T L20: ("catalyst-bed preheat 12 W", 20, 1220, COLORS["accent_2"]),
- B L24: ("margin to 2100 s (catbed wait up to 600 s)", 1360, 2100, COLORS["band"])]

### `books/S5-orbit-determination-control-propulsion/figures/scripts/fig_s5_10_1_waterfall.py`

- B L28: for cap, lab, ls in ((b["cap_mean_isp"], "capability, mean Isp", "-"), (b["cap_blowdown"], "capability, blowdown", "--"),
- B L29: (b["cap_blowdown_5g_floor"], "blowdown with 5 g floor", ":")):

### `books/S5-orbit-determination-control-propulsion/figures/scripts/fig_s5_10_2_sensitivity.py`

- B L22: for cap, lab, ls in ((b["cap_mean_isp"], "mean-Isp capability", "-"), (b["cap_blowdown"], "blowdown capability", "--"),
- B L23: (b["cap_blowdown_5g_floor"], "blowdown, 5 g floor", ":")):

### `books/S5-orbit-determination-control-propulsion/figures/scripts/fig_s5_12_1_rocket_eq.py`

- B L20: for isp, lab in ((40, "40 s cold gas (R134a)"), (70, "70 s butane"), (208, "208 s LMP-103S (EOSAT-1 mean)"),
- B L26: ax.axhline(64.14, color=COLORS["grey"], ls="--", lw=0.8); ax.text(6, 40, "EOSAT-1 required 64.1 m/s", fontsize=8, color=COLORS["grey"])

### `books/S5-orbit-determination-control-propulsion/figures/scripts/fig_s5_12_2_isp_thrust.py`

- B L2: (SOURCES section E), with EOSAT-1 blowdown range. Data typed in from the cited pages, checked 2026-12-01."""
- B L23: ("EOSAT-1 (prop.yaml, 22→9.33 bar)", 0.14, 0.33, 196, 220, "prop.yaml", (0.6, 120))]

### `books/S5-orbit-determination-control-propulsion/figures/scripts/fig_s5_13_1_schematic.py`

- B L1: """Figure 13.1: EOSAT-1 propulsion schematic (prop.yaml): tank, pressure transducer, filter, latch valves A/B in parallel, flow-control valve, catalys
- B L25: ax.text(1.0, 3.3, "N$_2$ ullage 237 cm$^3$, 22.0 bar", ha="center", fontsize=7)
- B L26: ax.text(1.0, 1.62, "LMP-103S\n0.400 kg\n323 cm$^3$", ha="center", fontsize=7)
- B L27: ax.text(1.0, 1.38, "560 cm$^3$ tank, diaphragm (assumed)", ha="center", va="top", fontsize=7, color=COLORS["grey"])
- B L35: line([7.1, 7.45], [2.2, 2.2]); box(7.75, 2.2, 0.6, 0.6, "catbed\n12 W\nheater")
- B L40: "Latch A is open at power-on in the simulator (prop_basic). Valves shaded orange; PT = pressure transducer (0x0B01); catbed T = 0x0409", ha="center", 

### `books/S5-orbit-determination-control-propulsion/figures/scripts/fig_s5_13_2_blowdown.py`

- B L1: """Figure 13.2: tank pressure, thrust and Isp against propellant used, isothermal (prop.yaml) and adiabatic limit (analysis/ch13_blowdown.py)."""
- B L34: save(fig, "fig_s5_13_2_blowdown", OUT, strict=False)

### `books/S5-orbit-determination-control-propulsion/figures/scripts/fig_s5_14_2_ep_types.py`

- T L1: """Figure 14.2: principle of the four electric thruster families (resistojet, gridded ion, Hall, electrospray/FEEP), redrawn from first principles. Sc

### `books/S5-orbit-determination-control-propulsion/figures/scripts/fig_s5_16_2_test_sequence.py`

- T L17: rows = [("Components", ["tank: proof, leak,\nNDT (every unit)", "valves: cycling,\nleak, response", "thruster: hot fire,\nIsp(P), F(P), pulses", "PT, 

## books/S7-flight-software (10 files; B 28, E 0, T 6)

### `books/S7-flight-software/NUMBERS.md`

- B L293: \| 8-11 \| Multi-monitor bindings \| 3001 (0x0408: 14 / 17.5 °C), 8002 (0x0B01: 3 monitors) \| — \| C \| \| S7-DR-20 \|

### `books/S7-flight-software/analysis/NUMBERS_ch08.md`

- B L18: \| 8-11 \| Multi-monitor bindings \| 3001 (0x0408: 14 / 17.5 °C), 8002 (0x0B01: 3 monitors) \| — \| C \| \| S7-DR-82 \|

### `books/S7-flight-software/analysis/ch06_pus_core.json`

- B L462: "0x0B01": "Arm refused: catalyst bed below minimum temperature",
- B L466: "0x0B05": "Arm refused: attitude error above the arm limit",
- B L467: "0x0B06": "Arm refused: battery SoC below the arm limit",
- B L468: "0x0B07": "Arm refused: spacecraft not in NOMINAL phase",
- B L469: "0x0B08": "Arm refused: burn not permitted in eclipse",
- B L479: "0x0B12": "Valve command refused: latch valve(s) stuck",

### `books/S7-flight-software/analysis/ch08_autonomy.json`

- B L13: "name": "HEATER_THRUSTER",
- B L43: "name": "HEATER_THRUSTER",
- B L380: "param": "0x0B01",

### `books/S7-flight-software/chapters/06_pus_core.md`

- B L105: Failure codes are where the operator learns why. EOSAT-1 shares 50 codes between the dispatcher and the ground (`smo_common.protocol.pus_services.FAIL
- T L205: The governing rule is a single source. When the flight tables and the ground database are maintained separately, they drift, and the drift is found in

### `books/S7-flight-software/chapters/08_autonomy.md`

- B L49: EOSAT-1 implements limit checks (`check_type: 0`, absolute) and delta checks (`check_type: 1`). Its 41 definitions cover all subsystems, from battery 
- B L127: - **Rule 8002** (abort the burn on low tank pressure), armed on any limit of 0x0B01. Three definitions monitor 0x0B01: a warning band of 6 to 24 bar, 
- T L163: **Inputs.** `obcp/04_orbit_manoeuvre.yaml`: eight steps with delays 0, 2, 1200, 10, 10, 120, 5 and 2 s (prop line on; catalyst-bed heater on; PROP_SET
- T L175: This is finding S7-DR-19. The options are, from least to most work: (a) return the `DispatchResult` of each step to the interpreter and treat a refusa
- B L189: 3. **Interlock runs**, one per refusal the procedure's steps can meet (each propulsion arm code from 0x0B01 to 0x0B0B for OBCP 4), checking that the p
- B L266: **8.4** 8001 (attitude error 0x0217), 8002 (tank pressure 0x0B01, any monitor and either side), 8003 (catalyst-bed overtemperature event 0x0809), 8006
- B L270: **8.6** (i) It acts on a condition that can be caused by the action of another rule or by its own action (a loop or a cascade): e.g. a hypothetical ru

### `books/S7-flight-software/chapters/11_maintenance.md`

- B L284: - **6.** The change removes an interlock that protects the catalyst bed, so it is a safety-relevant change to a category B procedure: impact analysis,

### `books/S7-flight-software/chapters/14_fault_tolerance.md`

- T L135: On 19 October 2016 the ExoMars Schiaparelli lander rotated at unexpectedly high rates shortly after parachute deployment, about three minutes after at
- T L141: Mars Climate Orbiter was lost on arrival at Mars in September 1999. The investigation board found that a ground software file used in trajectory model

### `books/S7-flight-software/chapters/16_security.md`

- T L22: The consequences of an unprotected uplink range from nuisance to loss: an attacker can switch off the transmitter, command an attitude that points the

### `books/S7-flight-software/chapters/91_appendix_a_pus.md`

- B L210: \| 42 \| `HEATER_THRUSTER` \| `on` uint8 \| — \|
- B L283: \| 115 \| `PROP_SET_LIMITS` \| `att_err_max_deg` float32, `p_min_bar` float32, `catbed_max_c` float32, `t_burn_max_s` float32 \| — \|
- B L325: \| `0x0B01` \| Arm refused: catalyst bed below minimum temperature \|
- B L329: \| `0x0B05` \| Arm refused: attitude error above the arm limit \|
- B L330: \| `0x0B06` \| Arm refused: battery SoC below the arm limit \|
- B L331: \| `0x0B07` \| Arm refused: spacecraft not in NOMINAL phase \|
- B L332: \| `0x0B08` \| Arm refused: burn not permitted in eclipse \|
- B L342: \| `0x0B12` \| Valve command refused: latch valve(s) stuck \|
- B L407: \| `0x0809` \| `PROP_CATBED_OVERTEMP` \| Catalyst bed over temperature limit \|
- B L408: \| `0x080A` \| `PROP_VALVE_FAULT` \| Latch valve fault (stuck) — CTG-028: isolate and bound remaining dv \|

## books/S8-spacecraft-communications (1 files; B 0, E 0, T 2)

### `books/S8-spacecraft-communications/figures/scripts/fig_s8_11_4_layout.py`

- T L2: arms along +-Y [X9-1], star trackers, imager, thruster, wings at drive 0 deg with the
- T L17: a1.plot(0, 0, 'k+', ms=8); a1.text(0.01, -0.02, 'thruster (−X face)', fontsize=6.5)

## books/V1-assembly-integration-test (30 files; B 64, E 3, T 13)

### `books/V1-assembly-integration-test/CHANGES.md`

- B L32: - **Deviation from PLAN.md.** The plan's worked example quoted the 0.71 kg / 11.29 kg roll-up of NUMBERS H6.3 (which adds a 0.056 kg catbed estimate).
- B L279: 0.06 kg catbed estimate); deployed inertia derived from the stowed tensor within 7 % of S4 E1; pendulum period ratio

### `books/V1-assembly-integration-test/EOSAT1_EXTENSIONS.md`

- E L38: \| Green monopropellant module (`prop.yaml`) \| C \| pressurised system; leak and proof re-verified \|

### `books/V1-assembly-integration-test/NUMBERS.md`

- B L13: - EOSAT-1 values read by the script: `subsystems/prop.yaml` (dry 12.0 kg, propellant 0.400 kg), `subsystems/aocs.yaml`
- B L83: \| H6.3 \| Dry mass rolled up from the thermal network \| 11.29 \| kg \| `tcs.yaml` node masses + 0.6 kg battery + 1.15 kg prop dry + ~0.06 kg catbed \| 0.7
- B L105: \| C1.5 \| Unallocated dry mass (V1-DR-01) \| 0.77 (6.4 %) \| kg \| C1.4 − C1.3 \| series baseline 0.77 kg; with 0.056 kg catbed estimate 0.71 kg (NUMBERS H
- B L106: \| C1.6 \| Route A with catbed estimate \| 11.29 \| kg \| C1.3 + 50 J/K ÷ 900 J/(kg K) \| NUMBERS H6.3 \| calculated (estimate) \|
- T L511: \| C.T_thruster \| +27.7 / +42.6 / -21.4 / -36.5 \| C \| 0x0409: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone \|  \| calculated \|
- B L545: \| P.prop_propellant_C_JK \| 800 \| J/K \| 0.400 kg x 2000 J/(kg K) (tcs.yaml comment) \| of the module's 1830 J/K \| calculated \|
- B L646: \| W.catbed_est_kg \| 0.06 \| kg \| 50 J/K / 900 J/(kg K) \| explains H6.3 11.29 vs 11.23 \| estimated \|
- B L655: \| G.prop_shift_x_mm \| -1.29 \| mm \| 0.400 kg moved 40 mm towards -X \| CDS Y limit +/-20 mm \| calculated \|

### `books/V1-assembly-integration-test/PLAN.md`

- B L79: which adds a 0.06 kg catbed estimate); V1-DR-01.
- B L140: `prop.yaml` (1.15 kg dry, 0.400 kg propellant), `tcs.yaml` network masses. Method: tabulate unit, supplier
- E L146: - Fig. 1.2 EOSAT-1 exploded block view with unit callouts. `fig_v1_01_2_eosat1_units.py`, data from `geometry.yaml` (bus, panels, wings, antennas, sta
- B L740: 1. Compute the CG shift if the propellant (0.400 kg) sits at the thruster end of the module.
- T L962: 5. **Propellant.** Is the green monopropellant loaded before environmental testing (fuelled tests) or at the launch

### `books/V1-assembly-integration-test/REVIEW.md`

- B L82: where Ch. 1 and Ch. 12 explain the catbed difference. `00_baseline_check.py` passes.

### `books/V1-assembly-integration-test/analysis/00_baseline_check.py`

- T L347: m += 50.0 / 900.0       # thruster node capacitance 50 J/K, ~0.06 kg [estimate]

### `books/V1-assembly-integration-test/analysis/CHANGES_ch01.md`

- B L8: - **Deviation from PLAN.md.** The plan's worked example quoted the 0.71 kg / 11.29 kg roll-up of NUMBERS H6.3 (which adds a 0.056 kg catbed estimate).

### `books/V1-assembly-integration-test/analysis/CHANGES_ch12.md`

- B L10: 0.06 kg catbed estimate); deployed inertia derived from the stowed tensor within 7 % of S4 E1; pendulum period ratio

### `books/V1-assembly-integration-test/analysis/NUMBERS_ch01.md`

- B L12: \| C1.5 \| Unallocated dry mass (V1-DR-01) \| 0.77 (6.4 %) \| kg \| C1.4 − C1.3 \| series baseline 0.77 kg; with 0.056 kg catbed estimate 0.71 kg (NUMBERS H
- B L13: \| C1.6 \| Route A with catbed estimate \| 11.29 \| kg \| C1.3 + 50 J/K ÷ 900 J/(kg K) \| NUMBERS H6.3 \| calculated (estimate) \|

### `books/V1-assembly-integration-test/analysis/NUMBERS_ch10.md`

- T L60: \| C.T_thruster \| +27.7 / +42.6 / -21.4 / -36.5 \| C \| 0x0409: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone \|  \| calculated \|
- B L94: \| P.prop_propellant_C_JK \| 800 \| J/K \| 0.400 kg x 2000 J/(kg K) (tcs.yaml comment) \| of the module's 1830 J/K \| calculated \|

### `books/V1-assembly-integration-test/analysis/NUMBERS_ch12.md`

- B L13: \| W.catbed_est_kg \| 0.06 \| kg \| 50 J/K / 900 J/(kg K) \| explains H6.3 11.29 vs 11.23 \| estimated \|
- B L22: \| G.prop_shift_x_mm \| -1.29 \| mm \| 0.400 kg moved 40 mm towards -X \| CDS Y limit +/-20 mm \| calculated \|

### `books/V1-assembly-integration-test/analysis/ch01_equipment_inventory.py`

- B L50: THRUSTER_EST_KG = 50.0 / 900.0  # catbed node 50 J/K, at ~900 J/(kg K) [estimate]
- B L78: ("Green monopropellant module (dry)", "LMP-103S/ADN class 1U module", "prop.yaml; tcs.yaml prop",
- B L99: print(f"  with catbed estimate {THRUSTER_EST_KG:.3f} kg  -> route A {route_a+THRUSTER_EST_KG:.2f} kg,"
- T L100: f" unallocated {dry_prop-route_a-THRUSTER_EST_KG:.2f} kg")

### `books/V1-assembly-integration-test/analysis/ch10_tvac.json`

- T L426: "C.T_thruster": {
- B L701: "inputs": "0.400 kg x 2000 J/(kg K) (tcs.yaml comment)",

### `books/V1-assembly-integration-test/analysis/ch10_tvac.py`

- T L256: ("payload", "0x0603 imager body"), ("thruster", "0x0409")]
- B L370: rec("P.prop_propellant_C_JK", 0.4 * 2000.0, "J/K", "0.400 kg x 2000 J/(kg K) (tcs.yaml comment)", "of the module's 1830 J/K", fmt="{:.0f}")

### `books/V1-assembly-integration-test/analysis/ch10_tvac_table.json`

- T L77: "thruster",

### `books/V1-assembly-integration-test/analysis/ch12_mass_deploy_align.json`

- B L50: "W.catbed_est_kg": {
- B L125: "inputs": "0.400 kg moved 40 mm towards -X",

### `books/V1-assembly-integration-test/analysis/ch12_mass_deploy_align.py`

- B L63: rec("W.catbed_est_kg", 50.0 / 900.0, "kg", "50 J/K / 900 J/(kg K)", "explains H6.3 11.29 vs 11.23", label="estimated", fmt="{:.2f}")
- T L91: # propellant moved to the thruster end (problem 1): from module centroid (0,0,0.052) to (-0.04,0,0.052)
- B L93: rec("G.prop_shift_x_mm", 1e3 * shift, "mm", "0.400 kg moved 40 mm towards -X", "CDS Y limit +/-20 mm", fmt="{:.2f}")

### `books/V1-assembly-integration-test/analysis/ch92_vcd_status.json`

- B L331: "text": "Propellant 0.400 kg loaded, module leak-tight",

### `books/V1-assembly-integration-test/analysis/out_v1b/procedure_audit/procedure_audit.json`

- B L2189: "0x0B01",
- B L2191: "0x0B01",
- B L2194: "0x0B05",
- B L2196: "0x0B06",
- B L2197: "0x0B07",
- B L2292: "HEATER_THRUSTER",
- B L2732: "HEATER_THRUSTER",
- B L2752: "HEATER_THRUSTER",
- B L3108: "HEATER_THRUSTER",
- B L3887: "HEATER_THRUSTER",
- B L3901: "HEATER_THRUSTER",
- B L3911: "0x0B01",
- B L3916: "0x0B06",
- B L4235: "HEATER_THRUSTER",
- B L4244: "HEATER_THRUSTER",
- B L4315: "0x0B01",
- B L4319: "0x0B01",

### `books/V1-assembly-integration-test/chapters/00_front_matter.md`

- B L34: One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg and a wet mass of 12.40 kg, flying a Sun-synchro

### `books/V1-assembly-integration-test/chapters/01_ait_life_cycle.md`

- B L147: EOSAT-1 is the 6U Earth-observation CubeSat used throughout this series. It flies a four-band ocean-colour imager (443, 560, 665 and 865 nm) in a sun-
- E L157: **Figure 1.3** — EOSAT-1 in its stowed launch configuration, viewed along body X and body Y, with the star trackers, antennas, imager aperture and thr
- B L187: \| Green monopropellant module (dry) \| LMP-103S/ADN class 1U module \| `prop.yaml` \| 1.15 \| C \| S3 payload and propulsion \|
- B L197: The difference is **0.77 kg, 6.4 % of the dry mass**, which no line of the inventory accounts for. Adding an estimate for the catalyst bed and thruste

### `books/V1-assembly-integration-test/chapters/02_verification_planning.md`

- B L224: \| R30 \| Propellant 0.400 kg loaded, module leak-tight \| T, I \| System \| Pre-L \| V14 \|  \|

### `books/V1-assembly-integration-test/chapters/05_cleanliness_contamination_esd.md`

- T L244: **The propulsion module.** The tank temperature telemetry (`prop.tank_temp`, 0x0B04) has no limit band in `mcs/limits.yaml`; S5 owns the value. A gree

### `books/V1-assembly-integration-test/chapters/06_handling_storage_transport.md`

- B L59: \| Spacecraft wet mass \| 12.40 kg \| `prop.yaml`: 12.0 kg dry + 0.400 kg propellant \|
- B L131: EOSAT-1 carries a green monopropellant module with 0.400 kg of propellant (`prop.yaml`). A loaded and pressurised propulsion system changes every hand
- B L133: Whether the module is loaded before environmental testing (so that vibration and TVAC are done on a flight-loaded spacecraft) or at the launch site is

### `books/V1-assembly-integration-test/chapters/10_thermal_vacuum.md`

- B L122: \| 0x0409 \| Catalyst bed (unpowered) \| +27.7 \| +42.6 \| −21.4 \| −36.5 \|
- B L221: The time constants of §10.3.3 drive the facility choices. A spacecraft coupled only by radiation takes more than 8 hours to meet a 0.1 °C/h criterion 

### `books/V1-assembly-integration-test/chapters/11_emc_magnetics.md`

- B L147: \| Propulsion preheat and burn \| Catbed heater 12 W, valve drivers 2 W \| Heater switching; valve solenoids \|

### `books/V1-assembly-integration-test/chapters/12_deployments_mass_alignment.md`

- B L154: *Inputs.* Dry mass 12.0 kg and propellant 0.400 kg (`prop.yaml`); CDS 6U typical maximum 12.00 kg; the thermal network's node masses (`tcs.yaml`) and 
- B L179: *Checks.* The S1 layout sums to 12.00 kg dry and reproduces S1's published CG to 0.1 mm. The roll-up of 11.23 kg agrees with the series baseline; NUMB
- B L281: 1. **Propellant position.** Compute the CG shift of EOSAT-1 if the 0.400 kg of propellant sits 40 mm from the module centroid towards the thruster (−X

### `books/V1-assembly-integration-test/chapters/15_shipping_launch_site_handover.md`

- B L46: - **The propulsion module travels as delivered.** Chapter 6 adopts the common practice for green monopropellant CubeSat modules: the module arrives fr
- B L109: With the propulsion module delivered loaded and sealed (§15.2), there is no propellant operation at the launch site. The module's pressure is read thr

### `books/V1-assembly-integration-test/chapters/92_appendix_b_vcd.md`

- B L71: \| R30 \| Propellant 0.400 kg loaded, module leak-tight \| T, I \| System \| Pre-launch \| V14 \| Open, launch site \| Ground events complete except launch-si

### `books/V1-assembly-integration-test/figures/scripts/fig_v1_01_3_eosat1_units.py`

- T L42: for t in geo["thrusters"]:
- T L43: items.append(("Thruster (thrust +X)", t["position_m"]))
- T L46: 0: {"sband patch zenith": (-0.12, 0.215), "uhf dipole": (-0.12, 0.15), "Thruster (thrust +X)": (-0.12, 0.0),

## books/V2-launch-interfaces-procurement (37 files; B 118, E 6, T 13)

### `books/V2-launch-interfaces-procurement/EOSAT1_EXTENSIONS.md`

- B L11: \| X3 \| Propulsion tank MEOP and construction \| MEOP **24.9 bar abs** (hot case 50 °C pad-to-separation, liquid expansion included; H2c). All-metallic 
- B L12: \| X4 \| Propellant-release inhibits \| Three independent inhibits in series on the flow path: (1) propulsion power line `prop` held off by the separatio

### `books/V2-launch-interfaces-procurement/NUMBERS.md`

- B L14: \| A3 \| Volumetric thermal expansion of LMP-103S \| 6 × 10⁻⁴ K⁻¹ \| Typical of aqueous ammonium-salt/methanol blends; replace with propellant datasheet v
- B L27: \| H2a \| Ullage at BOL \| 237.4 \| cm³ \| C \| prop.yaml tank_volume_cm3 = 560, propellant 0.400 kg at 1240 kg/m³ \| prop.yaml comment quotes 237 cm³. \|
- B L76: \| prop.capability_blowdown \| 65.8 \| m/s \| prop.yaml comment \|
- B L78: \| prop.margin_blowdown \| 1.7 \| m/s \| prop.yaml comment \|
- B L435: - `mcs/limits.yaml` 0x0B01: yellow_high 24.0, red_high 26.0 (asserted by the script).
- B L444: - Configuration check: blowdown end 9.33 bar = prop.yaml tank_pressure_eol_bar.
- B L450: \| `liquid_volume_20C` \| 322.6 \| cm3 \| `ch09_pressure.py` \| 0.400 kg / 1240 kg/m3 \|
- B L453: \| `pressurant_moles` \| 0.2143 \| mol \| `ch09_pressure.py` \| ideal gas at 22.0 bar, 20 degC \|
- B L482: \| `MEOP_load[0.380kg]` \| 24.79 \| bar abs \| `ch09_pressure.py` \| fill sensitivity, same 22.0 bar load \|
- B L483: \| `MEOP_load[0.400kg]` \| 24.86 \| bar abs \| `ch09_pressure.py` \| fill sensitivity, same 22.0 bar load \|
- B L484: \| `MEOP_load[0.420kg]` \| 24.94 \| bar abs \| `ch09_pressure.py` \| fill sensitivity, same 22.0 bar load \|
- B L485: \| `MEOP_load[0.450kg]` \| 25.08 \| bar abs \| `ch09_pressure.py` \| fill sensitivity, same 22.0 bar load \|
- B L512: \| `eol_p_100psid_design` \| 2.97 \| bar \| `ch09_pressure.py` \| blowdown end \|
- B L958: \| pressure \| Blowdown end pressure reproduces prop.yaml 9.33 bar \| 9.33 \| 9.33 \| 0.005 bar \| True \|

### `books/V2-launch-interfaces-procurement/PLAN.md`

- B L127: Sections: 9.1 Pressure as stored energy; 9.2 MEOP for a blowdown tank; 9.3 Classification: pressure vessels, pressure systems, other pressurised equip

### `books/V2-launch-interfaces-procurement/SOURCES.md`

- T L96: \| MASSE15 \| Masse, R. K., Spores, R. A., Allen, M., Kimbrel, S. (Aerojet Rocketdyne), McLean, C. (Ball Aerospace), "Enabling High Performance Green Pr

### `books/V2-launch-interfaces-procurement/TOOLS.md`

- B L17: \| Propulsion model, interlocks, arm code, blowdown \| `smo_simulator/models/prop_basic.py`, `subsystems/prop.yaml` \| Inhibit and interlock chain (X4); 
- B L31: \| `pressure` \| Classify a pressurised system and give required proof/burst \| Volume, liquid load, pressure, load and hot temperatures, gas, propellant

### `books/V2-launch-interfaces-procurement/analysis/00_baseline_check.py`

- B L93: # expansion coefficient of LMP-103S taken as 6e-4 /K, typical of aqueous
- B L99: rec("H2.ullage_volume_bol", round(V_ull * 1e6, 1), "cm^3", "tank 560 cm3 - 0.400 kg / 1240 kg/m3")
- B L100: rec("H2.MEOP_gas_only", round(p_hot_gas / 1e5, 2), "bar abs", "22.0 bar x T_hot/T_load")
- B L122: "isothermal blowdown to empty tank; prop.yaml quotes 9.33 bar")

### `books/V2-launch-interfaces-procurement/analysis/NUMBERS_appendices.md`

- B L36: \| pressure \| Blowdown end pressure reproduces prop.yaml 9.33 bar \| 9.33 \| 9.33 \| 0.005 bar \| True \|

### `books/V2-launch-interfaces-procurement/analysis/NUMBERS_ch01.md`

- B L17: \| prop.capability_blowdown \| 65.8 \| m/s \| prop.yaml comment \|
- B L19: \| prop.margin_blowdown \| 1.7 \| m/s \| prop.yaml comment \|

### `books/V2-launch-interfaces-procurement/analysis/NUMBERS_ch09.md`

- B L7: - `mcs/limits.yaml` 0x0B01: yellow_high 24.0, red_high 26.0 (asserted by the script).
- B L16: - Configuration check: blowdown end 9.33 bar = prop.yaml tank_pressure_eol_bar.
- B L22: \| `liquid_volume_20C` \| 322.6 \| cm3 \| `ch09_pressure.py` \| 0.400 kg / 1240 kg/m3 \|
- B L25: \| `pressurant_moles` \| 0.2143 \| mol \| `ch09_pressure.py` \| ideal gas at 22.0 bar, 20 degC \|
- B L54: \| `MEOP_load[0.380kg]` \| 24.79 \| bar abs \| `ch09_pressure.py` \| fill sensitivity, same 22.0 bar load \|
- B L55: \| `MEOP_load[0.400kg]` \| 24.86 \| bar abs \| `ch09_pressure.py` \| fill sensitivity, same 22.0 bar load \|
- B L56: \| `MEOP_load[0.420kg]` \| 24.94 \| bar abs \| `ch09_pressure.py` \| fill sensitivity, same 22.0 bar load \|
- B L57: \| `MEOP_load[0.450kg]` \| 25.08 \| bar abs \| `ch09_pressure.py` \| fill sensitivity, same 22.0 bar load \|
- B L84: \| `eol_p_100psid_design` \| 2.97 \| bar \| `ch09_pressure.py` \| blowdown end \|

### `books/V2-launch-interfaces-procurement/analysis/appA_icd.md`

- B L26: \| Propulsion \| Propellant / load \| LMP-103S, 0.400 \| kg \| prop.yaml \| EOSAT-1 propulsion \| value \|

### `books/V2-launch-interfaces-procurement/analysis/appD_results.json`

- B L60: "case": "Blowdown end pressure reproduces prop.yaml 9.33 bar",

### `books/V2-launch-interfaces-procurement/analysis/appD_validation.py`

- B L60: case("pressure", "Blowdown end pressure reproduces prop.yaml 9.33 bar", "prop.yaml tank_pressure_eol_bar",

### `books/V2-launch-interfaces-procurement/analysis/baseline_results.json`

- B L44: "note": "tank 560 cm3 - 0.400 kg / 1240 kg/m3"
- B L49: "note": "22.0 bar x T_hot/T_load"
- B L94: "note": "isothermal blowdown to empty tank; prop.yaml quotes 9.33 bar"

### `books/V2-launch-interfaces-procurement/analysis/ch01_launch_trade.py`

- B L72: rec("prop.capability_blowdown", cap_blow, "m/s", "prop.yaml comment")
- B L74: rec("prop.margin_blowdown", round(cap_blow - need, 1), "m/s", "prop.yaml comment")

### `books/V2-launch-interfaces-procurement/analysis/ch01_results.json`

- B L37: "prop.capability_blowdown": {
- B L47: "prop.margin_blowdown": {

### `books/V2-launch-interfaces-procurement/analysis/ch05_icd.py`

- B L86: ("Propulsion", "Propellant / load", f"LMP-103S, {prop['propellant_mass_kg']:.3f}", "kg", "prop.yaml", "EOSAT-1 propulsion", "value"),

### `books/V2-launch-interfaces-procurement/analysis/ch05_icd_table.md`

- B L24: \| Propulsion \| Propellant / load \| LMP-103S, 0.400 \| kg \| prop.yaml \| EOSAT-1 propulsion \| value \|

### `books/V2-launch-interfaces-procurement/analysis/ch07_safety.py`

- T L83: # latch branches A\|\|B count once (LV), thruster FCV.

### `books/V2-launch-interfaces-procurement/analysis/ch09_pressure.json`

- B L5: "note": "0.400 kg / 1240 kg/m3"
- B L20: "note": "ideal gas at 22.0 bar, 20 degC"
- B L165: "note": "fill sensitivity, same 22.0 bar load"
- B L170: "note": "fill sensitivity, same 22.0 bar load"
- B L175: "note": "fill sensitivity, same 22.0 bar load"
- B L180: "note": "fill sensitivity, same 22.0 bar load"
- B L315: "note": "blowdown end"

### `books/V2-launch-interfaces-procurement/analysis/ch09_pressure.py`

- B L13: mcs/limits.yaml       0x0B01 yellow_high 24.0, red_high 26.0 (typed below,
- B L59: if isinstance(x, dict) and x.get("param_id") == 0x0B01] if isinstance(limits, dict) else []
- B L92: rec("liquid_volume_20C", round(VL0 * 1e6, 1), "cm3", "0.400 kg / 1240 kg/m3")
- B L96: rec("pressurant_moles", round(n_gas, 4), "mol", "ideal gas at 22.0 bar, 20 degC")
- B L131: rec(f"MEOP_load[{m:.3f}kg]", round(p_tank(T_X3, m=m) / 1e5, 2), "bar abs", "fill sensitivity, same 22.0 bar load")
- B L176: # ------------------------------------------------------------- blowdown check and 100 psid redesign
- B L182: rec("eol_p_100psid_design", round(p_load_100 * VU0 / V_T / 1e5, 2), "bar", "blowdown end")
- B L198: # P9.6 load 0.450 kg, same 22.0 bar -> MEOP (already above); ullage

### `books/V2-launch-interfaces-procurement/chapters/00_front_matter.md`

- B L48: One spacecraft carries the book, as it carries the rest of the series. EOSAT-1 is a 6U Earth-observation CubeSat with a four-band ocean-colour imager,

### `books/V2-launch-interfaces-procurement/chapters/01_getting_to_orbit.md`

- E L44: **Behaviour after separation that does not harm others.** Rideshare providers restrict what a spacecraft may do in its first minutes and days: when it
- B L106: From a 400 km ISS release to EOSAT-1's 513 km, $\Delta v_H$ = 63.1 m/s (51.8 m/s from 420 km, 74.5 m/s from 380 km). The linear approximation $\Delta 
- B L185: EOSAT-1 carries 0.400 kg of LMP-103S-class monopropellant, giving 65.8 m/s of capability when the blowdown specific impulse is integrated; its Δv budg
- B L251: \| Wet mass \| 12.40 kg (12.0 kg dry + 0.400 kg propellant) \| `prop.yaml` \|
- B L253: \| Propulsion capability and margin \| 65.8 m/s; 1.7 m/s margin after a 64.1 m/s budget including 34.3 m/s disposal \| `prop.yaml` \|
- B L254: \| Hazardous systems \| 100 Wh 8S Li-ion battery; blowdown tank at 22.0 bar with green monopropellant \| `eps.yaml`, `prop.yaml` \|
- B L261: **Gates.** The ISS route fails both. Its orbit is 45.79° of inclination away from EOSAT-1's, a 5 918 m/s plane change against 65.8 m/s of capability; 
- T L269: \| SSO rideshare, 6UXL dispenser \| 4: SSO near 500–550 km; LTAN set by the provider for the manifest \| 5: 16.0 kg allowance, 366 mm rail class [EXONOVA
- B L307: **1.1** A 6U CubeSat is released from the ISS at 400 km, 51.6°. (a) Compute the Hohmann Δv to raise it to a circular 513 km orbit. (b) Compute the Δv 
- T L326: *Answer: (a) 19.2 min per year, 57.7 min over three years; (b) 13.3 m/s, eight times the 1.7 m/s propulsion margin and four times the 3.0 m/s biasing 

### `books/V2-launch-interfaces-procurement/chapters/02_reading_a_users_guide.md`

- E L203: **Design-review finding V2-DR-02: the propulsion phase gate does not enforce the seven-day rule.** The guide forbids propulsive manoeuvres for seven d

### `books/V2-launch-interfaces-procurement/chapters/04_dispensers_separation.md`

- B L176: \| Wet mass \| 12.40 kg (12.0 kg dry + 0.400 kg propellant) \| `prop.yaml` \|

### `books/V2-launch-interfaces-procurement/chapters/05_interface_control_documents.md`

- B L282: \| Propulsion \| Propellant / load \| LMP-103S, 0.400 \| kg \| prop.yaml \| EOSAT-1 propulsion \| value \|

### `books/V2-launch-interfaces-procurement/chapters/07_launch_safety.md`

- T L25: A spacecraft on a rideshare meets three groups of potential victims. The **ground crew** handle it in the integrator's clean room, at the payload proc
- B L65: Propellants are hazardous by toxicity, flammability or reactivity, and their handling at the launch site is a hazardous operation in its own right. A 
- E L83: A spacecraft that fires its thruster near the upper stage or another payload could collide with it. The rideshare guide forbids payload propulsion wit
- B L117: For a single series path the minimum cut set is the whole path, and the count of independent inhibits is the fault tolerance plus one. Where the path 
- B L200: - Pressure system: 560 cm³ tank, 22.0 bar at 20 °C load, nitrogen pressurant, MEOP 24.86 bar at 50 °C, isentropic stored energy 863 J, burst 49.7 bar 
- B L201: - Propellant: 0.400 kg LMP-103S, ADN-based green monopropellant (`prop.yaml`).
- B L203: - Inhibit architecture: three separation switches on the −Z rail feet (SW-A and SW-B in series in the battery positive line, SW-C in the return) and a
- B L220: \| H-03 \| Inadvertent propellant release in dispenser \| LMP-103S, 0.400 kg \| toxic, flammable \| Catastrophic \| Inhibits \| 2 (X4 counting) \|
- B L224: \| H-07 \| Toxic propellant exposure during fuelling \| LMP-103S \| — \| Critical \| Procedure \| n/a (hazardous procedure, Ch 9) \|
- B L240: **Propellant release (H-03).** Counted naively, the path from tank to nozzle is blocked by five barriers in series: SW-A, SW-B, SW-C, a latch valve an
- B L266: \| Inadvertent valve opening \| Three inhibits: power line, latch valves (A ∥ B counted once), flow-control valve (X4); arm code and phase-6 interlock n
- T L323: **7.2** **Is a cold-gas system catastrophic?** A cold-gas thruster system holds 0.5 L of nitrogen at 100 bar absolute, loaded at 20 °C, with a maximum

### `books/V2-launch-interfaces-procurement/chapters/09_pressure_systems_propellants.md`

- B L5: A propulsion system is the one part of a CubeSat that is dangerous while it sits on the ground. A battery can be inhibited and a transmitter switched 
- B L11: 1. Derive the MEOP of a blowdown tank from its load conditions, including the ullage compression caused by thermal expansion of the liquid, and state 
- T L15: 5. Plan the leak tests and the launch-site fuelling of a green monopropellant system, including the leak budget a test criterion implies
- E L51: The rideshare guide counts chemical energy as well as pneumatic energy when it applies its 20 000 J threshold [SXRPUG 5.5.2]. For a tank of monopropel
- B L57: ## 9.2 MEOP for a blowdown tank
- B L65: EOSAT-1's tank is a blowdown tank: the propellant and its pressurant gas share one vessel, with a diaphragm or propellant management device between th
- B L87: **Figure 9.1** — EOSAT-1 tank pressure against tank temperature for four propellant loads, all pressurised to 22.0 bar at 20 °C. The heavy line is the
- B L116: The 100 psid line is low. It corresponds to 7.91 bar absolute at sea level, a pressure most propulsion tanks exceed at loading. The energy line is hig
- B L126: The relief-valve clause deserves a careful reading. A blowdown tank has no pressurant source on board after loading, so its only route above MEOP is a
- B L143: \| Latch valves, flow-control valve, filter, transducer \| yield 1.5, ultimate 2.5 \| burst 2.5 × MEOP, proof 1.5 × MEOP \| none \| burst 62.1 \|
- B L164: EOSAT-1 carries 0.400 kg of an ammonium dinitramide (ADN) based monopropellant of the LMP-103S class (`prop.yaml propellant`), decomposed on a catalys
- E L166: The rideshare guide's restrictions are short [SXRPUG 5.5.5]. It accepts material compatibility shown against two industry guidebooks, prohibits hyperg
- B L190: Neither number is a prediction: a leak at the criterion is the worst tank the test lets through, and leak rates depend on pressure, temperature and th
- B L194: Whether at a vendor or at the launch site, the loading of a monopropellant blowdown tank follows the same logical sequence. The list below is generic;
- B L219: \| Tank volume \| 560 cm³ \| `subsystems/prop.yaml` tank_volume_cm3 \|
- B L220: \| Propellant \| LMP-103S/ADN class, 0.400 kg, 1 240 kg/m³ \| `prop.yaml` propellant, propellant_mass_kg, propellant_density_kg_m3 \|
- B L221: \| Loading pressure \| 22.0 bar abs \| `prop.yaml` tank_pressure_bol_bar \|
- B L227: \| Operating limits on tank pressure \| arm interlock 24.0 bar max; MCS yellow 24.0, red 26.0 bar \| `prop.yaml interlocks.tank_p_max_bar`; `mcs/limits.y
- B L235: The 0.400 kg load occupies 322.6 cm³, leaving an ullage of 237.4 cm³ (fill fraction 0.576). At loading, the ullage holds 0.2143 mol of gas: 6.0 g of n
- B L245: **Table 9.3** — Tank pressure at the temperatures that matter to EOSAT-1's launch interface (0.400 kg load, 22.0 bar at 20 °C).
- B L265: - **Configuration check.** Isothermal blowdown of the loaded ullage to an empty tank gives $22.0 \times 237.4/560 = 9.33$ bar, which is the `tank_pres
- B L277: 3. **Load cooler or lower.** Loading at a lower pressure trades MEOP against blowdown performance. Loading at 22.0 bar but at a higher temperature low
- B L302: A blowdown propulsion system is a stored-energy hazard from loading to separation, and the launch provider's requirements address its four failure mod
- B L304: For EOSAT-1 the tank holds 0.400 kg of ADN-class monopropellant with a 237.4 cm³ ullage at 22.0 bar. At the X3 hot case of 50 °C the MEOP is 24.86 bar
- T L310: **9.1** A cold-gas thruster tank of 0.50 L holds only nitrogen, loaded to 50 bar absolute at 20 °C. (a) What is its MEOP for a maximum predicted tempe
- B L316: **9.4** Write the hazard controls for steps 3–5 of the fuelling sequence of §9.6.3 for LMP-103S-class propellant, linking each to a hazard (toxicity, 
- B L318: **9.5** A launch provider limits MEOP to 100 psid for all secondary payloads. (a) To what pressure at 20 °C would EOSAT-1 have to be loaded to meet it
- B L320: **9.6** EOSAT-1's propellant load is increased to 0.450 kg with the same 22.0 bar loading pressure at 20 °C. Compute the new ullage and the MEOP at 50
- B L334: 9.7 41.1 °C. Arming is gated to phase 6 and forbidden for seven days after separation, so a hot tank cannot block a needed burn; the operator would se

### `books/V2-launch-interfaces-procurement/chapters/10_inhibits_switches_timers.md`

- B L42: where $\mathcal{C}$ is the family of minimal cut sets. For a path that is a series chain of $m$ independent devices, each of which alone stops the haz
- B L152: Extension X4 gives EOSAT-1's propellant path three inhibits in series: the propulsion power line (`prop`), held off by the separation switches and by 
- T L156: The second question is **release by leakage**: what has to fail for propellant to reach the nozzle with every driver off? Only the valve seats stand b
- B L160: The rideshare guide asks for two inhibits to release for non-hypergolic systems and three where a failure could be catastrophic [SXRPUG 5.5.7]; the Cu

### `books/V2-launch-interfaces-procurement/chapters/11_launch_verification_reviews.md`

- B L263: - *Actual condition.* Wet mass 12.40 kg (dry 12.0 kg plus 0.400 kg propellant), measured with a tolerance of ±0.124 kg; the excess is 0.40 kg (3.3 %),
- B L264: - *Cause.* The propulsion module and its disposal propellant (34.3 m/s of the 64.1 m/s budget in `prop.yaml`) were added after the mass baseline; remo

### `books/V2-launch-interfaces-procurement/chapters/12_launch_campaign.md`

- B L87: A loaded pressure system is a second class of dangerous goods. EOSAT-1's tank holds 0.400 kg of LMP-103S at 22.0 bar (`prop.yaml`); this volume assume

### `books/V2-launch-interfaces-procurement/chapters/14_licensing_registration_insurance.md`

- T L182: 2. The burn depends on a single thruster and on the propulsion system working after about two years in orbit; the 90 % success requirement is a reliab
- B L183: 3. The Δv budget closes with a margin of 1.7 m/s, 2.6 %, on the blowdown-integrated capability, and drag make-up above the design case erodes that mar
- T L188: - **(b) Add a passive backup.** A drag device deployed at end of life, which removes the dependence on the thruster; L2 has the sizing method.

### `books/V2-launch-interfaces-procurement/chapters/91_appendix_a_launch_icd.md`

- B L51: \| Propulsion \| Propellant / load \| LMP-103S, 0.400 \| kg \| prop.yaml \| EOSAT-1 propulsion \| value \|

### `books/V2-launch-interfaces-procurement/chapters/94_appendix_d_launchkit_validation.md`

- B L20: \| pressure \| Blowdown end pressure \| `prop.yaml` 9.33 bar \| 9.33 bar \| 9.33 bar \| 0.005 bar \| `00_baseline_check` \|
- B L42: **pressure.** The blowdown case checks the ideal-gas model against an independent number already in the configuration. The two bound cases check the s

### `books/V2-launch-interfaces-procurement/chapters/96_appendix_f_design_review_register.md`

- T L33: \| V2-DR-19 \| 14 \| The debris case at the launch interface needs a reliability figure for the disposal burn that does not exist yet \| Residual life 4.2

### `books/V2-launch-interfaces-procurement/figures/scripts/fig_v2_02_2_clause_to_line.py`

- E L27: ("2  Spacecraft requirement", "EOSAT-1 shall not fire its thruster\nbefore T+168 h"),

### `books/V2-launch-interfaces-procurement/figures/scripts/fig_v2_09_1_meop.py`

- B L3: loads (all pressurised to 22.0 bar at 20 degC), with the X3 hot case, the SpaceX

### `books/V2-launch-interfaces-procurement/figures/scripts/fig_v2_10_1_inhibits.py`

- B L71: box(80, 46, 17, 10, "Tank 560 cm$^3$\nN$_2$ 22.0 bar\nLMP-103S 0.400 kg", fc=COLORS["band_2"], fs=7.5)
- T L83: ax.text(92, 8.2, "thruster", fontsize=7.5)

## design/configs (13 files; B 3, E 0, T 27)

### `design/configs/cdr_rules.yaml`

- T L361: - {name: PROP_FIRE, subsystem: prop, role: prop_fire, needs: [propulsion], criticality: critical, arm_execute: true, args: [{name: duration_s, type: u
- T L531: - {rule_id: FR-06, text: {en: "No thruster firing in eclipse or below 45 % state of charge.", fr: "Aucune poussée en éclipse ni sous 45 % d’état de ch

### `design/configs/cds_rules.yaml`

- T L102: # element-name keywords (lower case) that mark a transmitter, a deployable, a thruster
- T L105: propulsion_keywords: [thruster, propulsion, tank]

### `design/configs/electrical_rules.yaml`

- T L50: star_tracker, magnetorquer, magnetometer, sun_sensor, gnss, thruster]
- T L121: thruster: 0x58

### `design/configs/examples/nfi/project.json`

- B L1: {"format":"spacecdf-project","version":2,"exported_at":"2026-11-11T01:34:28.099164+00:00","generator":{"app":"SpaceCDF","version":"2.0.0"},"study":{"i

### `design/configs/failure_modes.yaml`

- T L190: thruster:
- T L191: kb_categories: [thruster]
- T L192: keywords: [thruster, propulsion, tank, valve]
- B L200: mitigation: {en: "Latch valves, pressure telemetry, ≥ 3 inhibits (CDS 2.1.4)", fr: "Vannes à verrouillage, télémesure de pression, ≥ 3 inhibitions (CD

### `design/configs/interface_rules.yaml`

- T L97: thruster: [12.0, 28.0, 5.0]
- T L217: thruster:
- T L218: label: {en: Thruster / propulsion unit, fr: Propulseur}
- T L219: kb_categories: [thruster]
- T L220: names: ['thruster', 'propulsion', '\bppu\b']
- B L224: needs_heater: true      # C2O default: catalyst bed / valves / lines need heating
- T L768: to: {roles: [thruster]}
- T L771: en: The tank feeds propellant to the thrusters through the feed lines.
- T L772: fr: Le réservoir alimente les propulseurs en ergol par les lignes d'alimentation.

### `design/configs/mode_rules.yaml`

- T L243: - {class: propulsion, kb: [thruster], keywords: [thruster, propulsion, tank]}
- T L270: thruster:       {param: tank_pressure_bar, check: limit, low: 6, high: 24, action: ABORT_MANOEUVRE, level: 2}

### `design/configs/reliability_rates.yaml`

- T L37: thruster:       {fit: 2000}

### `design/configs/stack_rules.yaml`

- T L44: thruster: propulsion

### `design/configs/templates/100kg_smallsat_eo.yaml`

- T L83: - category: thrusters
- T L84: rationale: "Cold gas or hydrazine for orbit maintenance + deorbit Δv"

### `design/configs/templates/ladee.yaml`

- T L115: - category: thrusters
- T L116: rationale: "Bipropellant main engine for LOI + 4x monoprop RCS for attitude"

### `design/configs/templates/lunar_orbiter.yaml`

- T L90: - category: thrusters

### `design/configs/worksheets/learner_workbook.yaml`

- T L1051: - {en: 'System dry mass (thruster + tank + feed):', fr: 'Masse sèche du système (propulseur + réservoir

## design/docs (38 files; B 144, E 5, T 136)

### `design/docs/STACK_BUILDER.md`

- T L120: array_drive, payload, star_trackers, antennas, thrusters) from the layout, plus three

### `design/docs/assets/figures/fig_aocs_loop.py`

- T L61: block(2.37, yF, 1.29, h, "Actuators", "wheels,\nmagnetorquers,\nthrusters", COLORS["accent"])

### `design/docs/assets/figures/fig_pointing_tree.py`

- T L19: ("Thruster minimum impulse",          10.0, "control"),

### `design/docs/assets/figures/fig_propulsion_map.py`

- T L4: 40–75 s / 10–100 mN; warm gas 80–100 s / 5–50 mN; green monopropellant
- T L24: ("Green monopropellant", (0.1, 1.0), (230, 250), COLORS["accent_3"], "2–10 W (preheat)"),
- T L37: "Green monopropellant": (0.32, 470, "Green\nmonopropellant\n2–10 W (preheat)", "center"),
- T L49: "electrospray fits; Hall-effect thrusters need ≥ 50 W",
- T L57: (1.0, 235, "green monoprop.: Isp 235 s,\n0.249 kg propellant", (1.0, 205), "right", "top"),

### `design/docs/assets/figures/fig_tsiolkovsky.py`

- T L12: isps = [(70, "cold gas"), (220, "monopropellant"), (320, "bipropellant"),
- T L13: (1500, "Hall thruster"), (2200, "ion thruster")]

### `design/docs/assets/figures/i18n_fr_strings.py`

- T L60: "wheels,\nmagnetorquers,\nthrusters": "roues,\nmagnétocoupleurs,\npropulseurs",
- T L643: "Thruster minimum impulse": "Impulsion min. des propulseurs",
- T L676: "Green\nmonopropellant\n2–10 W (preheat)": "Monergol vert\n2–10 W\n(préchauffage)",
- T L679: "CubeSat power envelope ≈ 20–60 W during firing:\nelectrospray fits; Hall-effect thrusters need ≥ 50 W":
- T L683: "green monoprop.: Isp 235 s,\n0.249 kg propellant": "monergol vert : Isp 235 s,\n0,249 kg d'ergol",
- T L1011: "Isp = 220 s (monopropellant)": "Isp = 220 s (monergol)",
- T L1013: "Isp = 1500 s (Hall thruster)": "Isp = 1500 s (effet Hall)",
- T L1014: "Isp = 2200 s (ion thruster)": "Isp = 2200 s (propulseur ionique)",

### `design/docs/course/COURSE_PLAN.md`

- T L279: - Thruster selection and performance

### `design/docs/course/course_plan_expanded.md`

- T L536: \| Propulsion Engineer \| Δv budget, thruster sizing, propellant mass \| 3.2 (when needed) \|

### `design/docs/course/facilitator/role_background.md`

- T L359: monopropellant / cold-gas.
- T L524: 2. **Propellant choice** — cold gas / monoprop / bipropellant /
- T L526: 3. **Thruster sizing** — thrust vs Isp vs power.
- T L536: cannot run a 200 W Hall thruster).

### `design/docs/course/facilitator/session_1_1.md`

- T L467: \| **Propulsion Engineer** \| Delta-V budget, thruster selection, propellant mass \| Isp, propellant mass, total impulse, thrust vector \| Mission Analyst

### `design/docs/course/facilitator/session_1_3.md`

- T L42: > **Industry Practice:** The loss of the Mars Climate Orbiter (1999) is the canonical example of what happens without rigorous interface standards. Lo
- T L365: \| **Propulsive deorbit** \| LEO \| Thrusters lower perigee to ~200 km \| Days \|

### `design/docs/course/facilitator/session_3_2.md`

- T L46: \| **Attitude Control** (AC) \| Change or maintain the spacecraft's orientation \| Actuators: reaction wheels, magnetorquers, thrusters, control moment g

### `design/docs/course/facilitator/session_3_4.md`

- T L17: - [Enpulsion, *NANO R3 Thruster Datasheet*, 2023](https://www.enpulsion.com/nano)
- T L258: > - $I_{sp}$ = specific impulse (s) -- the "fuel efficiency" of the thruster. Physically: how many seconds a thruster can produce 1 N of thrust from 1
- T L277: **Products:** VACCO MiPS (R-236fa, $I_{sp} = 40$ s, 4 thrusters, 0.3 kg dry), VACCO ArgoMoon (Xe cold gas), Bradford ECAPS cold gas.
- T L293: #### Green Monopropellant
- B L295: **Physics:** A liquid propellant is injected into a catalyst bed where it decomposes exothermically, producing hot gases that expand through a nozzle.
- T L299: \| **Hydrazine** (N$_2$H$_4$) \| Monopropellant, Shell 405 catalyst \| 220--230 \| 1010 \| **Extremely toxic** (carcinogen) \| 9 \| 50+ years, thousands of m
- B L301: \| **LMP-103S** \| ADN-based ionic liquid \| 225--235 \| 1240 \| Low toxicity \| 8 \| PRISMA demo (2010, SSC), SkySat \|
- B L304: *[Source: Masse et al., "GPIM AF-M315E Propulsion System," AIAA 2019; Anflo et al., "Flight Demonstration of LMP-103S," AIAA 2011]*
- T L306: **Advantages:** High thrust (0.1--1 N for CubeSat systems), good $I_{sp}$ (220+ s), proven technology (heritage from hydrazine systems).
- B L308: **Disadvantages:** Requires catalyst preheating (2--10 W, 10--30 min warmup), higher system mass (tank + catalyst bed + valves + feed system), propell
- B L310: **Products:** Aerojet MPS-130 (AF-M315E, 1 N thrust, $I_{sp} = 235$ s, 3 kg system mass), Bradford HPGP (LMP-103S, 1 N, $I_{sp} = 230$ s).
- T L332: **Missions using FEEP/electrospray:** LISA Pathfinder (ESA, precision formation flying, used colloid thrusters), SSTL NovaSAR-1 (Enpulsion NANO for or
- T L334: #### Electric Propulsion -- Hall Effect Thruster
- T L336: **Physics:** A Hall effect thruster uses crossed electric and magnetic fields to ionise a neutral propellant gas (xenon, krypton, or iodine) and accel
- T L351: **Products:** Exotrail ExoMG-nano (40 mN, $I_{sp} = 800$ s, 1.5 kg, 60 W), Busek BHT-200 (13 mN, $I_{sp} = 1370$ s, 1.0 kg, 200 W), Enpulsion MICRO (H
- T L353: **Iodine propulsion:** Iodine (I$_2$) is emerging as an alternative to xenon for Hall thrusters and gridded ion engines. Iodine is solid at room tempe
- T L369: \| Parameter \| Cold Gas (N$_2$) \| Warm Gas (Butane) \| Green Monoprop (AF-M315E) \| Electrospray (FEEP) \| Hall Effect (Xe) \|
- T L391: > **Green monopropellant** ($I_{sp} = 235$ s, $v_e = 2305$ m/s):
- T L401: > **Trade-off summary:** The electrospray system is the lightest overall because the high $I_{sp}$ minimises propellant mass, and the dry mass is mode
- B L683: \| Green monoprop \| $I_{sp}$ 225--250 s; high thrust (0.1--1 N); heavy feed system; AF-M315E and LMP-103S flight-proven \|
- T L685: \| Hall thruster \| $I_{sp}$ 800--3000 s; moderate thrust (1--50 mN); 50--300 W; iodine emerging as Xe alternative \|

### `design/docs/course/facilitator/session_4_3.md`

- T L300: 3. Thrusters fired to "correct" the (phantom) attitude error, causing rapid spin

### `design/docs/course/facilitator_book_expanded.md`

- T L639: \| **Propulsion Engineer** \| Delta-V budget, thruster selection, propellant mass \| Isp, propellant mass, total impulse, thrust vector \| Mission Analyst
- T L1219: > **Industry Practice:** The loss of the Mars Climate Orbiter (1999) is the canonical example of what happens without rigorous interface standards. Lo
- T L1574: \| **Propulsive deorbit** \| LEO \| Thrusters lower perigee to ~200 km \| Days \|
- T L4718: \| 8 \| `prop` \| 2 W armed/firing + 12 W catalyst-bed heater \| Yes, default OFF; last in the load-shed order \|
- T L4814: \| Thruster catalyst-bed heater \| 12.0 W \| MANUAL by default; AUTO holds 190/230 degC \| `tcs.htr_thruster` 0x041B \|
- B L4820: cycles rather than sitting permanently on or permanently off. The catalyst bed
- T L5036: \| **Attitude Control** (AC) \| Change or maintain the spacecraft's orientation \| Actuators: reaction wheels, magnetorquers, thrusters, control moment g
- T L5774: > - $I_{sp}$ = specific impulse (s) -- the "fuel efficiency" of the thruster. Physically: how many seconds a thruster can produce 1 N of thrust from 1
- T L5793: **Products:** VACCO MiPS (R-236fa, $I_{sp} = 40$ s, 4 thrusters, 0.3 kg dry), VACCO ArgoMoon (Xe cold gas), Bradford ECAPS cold gas.
- T L5809: #### Green Monopropellant
- B L5811: **Physics:** A liquid propellant is injected into a catalyst bed where it decomposes exothermically, producing hot gases that expand through a nozzle.
- T L5813: Table 3.2.15 — Green and legacy monopropellants compared on specific impulse, density, toxicity, TRL, and heritage.
- T L5817: \| **Hydrazine** (N$_2$H$_4$) \| Monopropellant, Shell 405 catalyst \| 220--230 \| 1010 \| **Extremely toxic** (carcinogen) \| 9 \| 50+ years, thousands of m
- B L5819: \| **LMP-103S** \| ADN-based ionic liquid \| 225--235 \| 1240 \| Low toxicity \| 8 \| PRISMA demo (2010, SSC), SkySat \|
- B L5822: *[Source: Masse et al., "GPIM AF-M315E Propulsion System," AIAA 2019; Anflo et al., "Flight Demonstration of LMP-103S," AIAA 2011]*
- T L5824: **Advantages:** High thrust (0.1--1 N for CubeSat systems), good $I_{sp}$ (220+ s), proven technology (heritage from hydrazine systems).
- B L5826: **Disadvantages:** Requires catalyst preheating (2--10 W, 10--30 min warmup), higher system mass (tank + catalyst bed + valves + feed system), propell
- B L5828: **Products:** Aerojet MPS-130 (AF-M315E, 1 N thrust, $I_{sp} = 235$ s, 3 kg system mass), Bradford HPGP (LMP-103S, 1 N, $I_{sp} = 230$ s).
- T L5850: **Missions using FEEP/electrospray:** LISA Pathfinder (ESA, precision formation flying, used colloid thrusters), SSTL NovaSAR-1 (Enpulsion NANO for or
- T L5852: #### Electric Propulsion -- Hall Effect Thruster
- T L5854: **Physics:** A Hall effect thruster uses crossed electric and magnetic fields to ionise a neutral propellant gas (xenon, krypton, or iodine) and accel
- T L5869: **Products:** Exotrail ExoMG-nano (40 mN, $I_{sp} = 800$ s, 1.5 kg, 60 W), Busek BHT-200 (13 mN, $I_{sp} = 1370$ s, 1.0 kg, 200 W), Enpulsion MICRO (H
- T L5871: **Iodine propulsion:** Iodine (I$_2$) is emerging as an alternative to xenon for Hall thrusters and gridded ion engines. Iodine is solid at room tempe
- T L5891: \| Parameter \| Cold Gas (N$_2$) \| Warm Gas (Butane) \| Green Monoprop (AF-M315E) \| Electrospray (FEEP) \| Hall Effect (Xe) \|
- T L5914: > **Green monopropellant** ($I_{sp} = 235$ s, $v_e = 2305$ m/s):
- T L5924: > **Trade-off summary:** The electrospray system is the lightest overall because the high $I_{sp}$ minimises propellant mass, and the dry mass is mode
- B L5932: EOSAT-1 carries a **1U green-monopropellant blowdown module**, and it is worth
- B L5959: > close: it does not fit in the 66.9 m/s tank on top of the active-phase budget. Neither model is "the"
- B L5974: \| Propellant \| LMP-103S / ADN-class green monopropellant, 0.400 kg \|
- B L5975: \| Tank \| 560 cm$^3$, isothermal blowdown 22.0 $\to$ 9.33 bar (2.36:1) \|
- B L5976: \| Thrust \| 0.33 N at BOL falling to 0.14 N at depletion \|
- B L5978: \| **Total $\Delta V$** \| **66.9 m/s** \|
- T L5980: \| Preheat \| 12 W catalyst-bed heater for ~20 min (4.0 Wh) before arming is permitted \|
- T L5981: \| Thruster axis \| $+X$ body, mounted on the $-X$ face \|
- B L5993: operations and dispersion reserve (5.8) = **64.1 m/s required against 66.9 m/s
- B L5994: available, +4.4 %** (+2.6 % against the 65.8 m/s obtained by integrating the
- B L5995: blowdown $I_{sp}$ curve). That is a real, closing propulsion budget, and a thin
- T L5999: **The AOCS coupling is deliberate, not an oversight.** The single thruster
- B L6003: INERTIAL with attitude error under 2 deg, catalyst bed above 180 degC, and tank
- B L6084: \| Green monoprop \| $I_{sp}$ 230--250 s; high thrust (0.1--1 N); heavy feed system; AF-M315E and LMP-103S flight-proven \|
- T L6086: \| Hall thruster \| $I_{sp}$ 800--3000 s; moderate thrust (1--50 mN); 50--300 W; iodine emerging as Xe alternative \|
- B L6088: \| When to skip propulsion \| Disposal only: below 500 km (natural deorbit); tech demo; differential drag constellation. Debris avoidance and orbit main
- T L6959: - [Enpulsion, *NANO R3 Thruster Datasheet*, 2023](https://www.enpulsion.com/nano)
- B L7883: > \| Propulsion \| 1U green monopropellant blowdown module (LMP-103S/ADN class), single thruster on -X, 0.33 -> 0.14 N, Isp 220 -> 196 s \| 1.15 (dry) \| 
- B L7887: > \| Propellant \| Green monoprop, 0.400 kg -> 66.9 m/s total $\Delta V$ \| 0.40 \| -- \| -- \| -- \| -- \|
- B L7911: > - Propellant: 0.400 kg
- T L8697: 3. Thrusters fired to "correct" the (phantom) attitude error, but an incorrectly uploaded thruster-control parameter set made them accelerate the spin
- T L8700: **Root cause:** Attitude-determination error (IRU bias mis-estimated) + incorrectly uploaded thruster-control parameters + inadequate FDIR logic + no 
- T L9644: monopropellant / cold-gas.
- T L9809: 2. **Propellant choice** — cold gas / monoprop / bipropellant /
- T L9811: 3. **Thruster sizing** — thrust vs Isp vs power.
- T L9821: cannot run a 200 W Hall thruster).
- E L10442: burn execution on EOSAT-1's 1U green-monopropellant module: 0.400
- B L10443: kg of propellant for 66.9 m/s total, sized for debris-avoidance
- B L10445: (64.1 m/s needed in all). Natural decay from 513 km does **not**
- B L10453: **Watches and owns.** Tank pressure through the blowdown (22.0 bar
- B L10454: BOL falling to 9.33 bar at depletion), remaining propellant, thrust
- B L10456: versus commanded Δv, and the catalyst-bed temperature — the catbed
- T L10459: authority for the propulsion function set plus the thruster heater,
- T L11250: <li>Electric propulsion (Hall thruster) · <a class="idx-page" href="#electric-propulsion-hall-effect-thruster"></a></li>
- T L11287: <li>Green monopropellant · <a class="idx-page" href="#green-monopropellant"></a></li>
- T L11299: <li>Hall-effect thruster · <a class="idx-page" href="#electric-propulsion-hall-effect-thruster"></a></li>

### `design/docs/course/fr/.i18n/facilitator_book_expanded.md.json`

- T L1631: "id": "chapter-3-2-attitude-orbit-control-aocs-and-propulsion/6-propulsion-system-design/cubesat-propulsion-technologies-physics-and-comparison/green-
- T L1641: "id": "chapter-3-2-attitude-orbit-control-aocs-and-propulsion/6-propulsion-system-design/cubesat-propulsion-technologies-physics-and-comparison/electr

### `design/docs/course/fr/COURSE_PLAN.md`

- T L280: - Choix et performances des propulseurs

### `design/docs/course/fr/course_plan_expanded.md`

- T L582: \| Ingénieur propulsion \| Bilan de Δv, dimensionnement des propulseurs, masse d'ergols \| 3.2 (si nécessaire) \|

### `design/docs/course/fr/facilitator_book_expanded.md`

- T L650: \| **Ingénieur propulsion** \| Bilan de delta-V, choix des propulseurs, masse d'ergols \| Isp, masse d'ergols, impulsion totale, vecteur de poussée \| Ana
- T L1230: > **Pratique industrielle :** la perte de Mars Climate Orbiter (1999) est l'exemple canonique de ce qui arrive en l'absence de normes d'interface rigo
- T L1585: \| **Désorbitation propulsive** \| LEO \| Les propulseurs abaissent le périgée à env. 200 km \| Quelques jours \|
- B L4729: \| 8 \| `prop` \| 2 W armé/en poussée + 12 W de réchauffeur du lit catalytique \| Oui, OFF par défaut ; dernière dans l'ordre de délestage \|
- B L4826: \| Réchauffeur du lit catalytique du propulseur \| 12,0 W \| MANUAL par défaut ; AUTO maintient 190/230 °C \| `tcs.htr_thruster` 0x041B \|
- B L4832: des cycles au lieu de rester en permanence en marche ou à l'arrêt. Le lit catalytique
- T L5048: \| **Contrôle d'attitude** (AC) \| Modifier ou maintenir l'orientation de l'engin spatial \| Actionneurs : roues de réaction, magnétocoupleurs, propulseu
- T L5786: > - $I_{sp}$ = impulsion spécifique (s), le « rendement en carburant » du propulseur. Physiquement : le nombre de secondes pendant lesquelles un propu
- T L5805: **Produits :** VACCO MiPS (R-236fa, $I_{sp} = 40$ s, 4 propulseurs, 0,3 kg à sec), VACCO ArgoMoon (gaz froid au Xe), gaz froid Bradford ECAPS.
- B L5823: **Physique :** un ergol liquide est injecté dans un lit catalytique où il se décompose de façon exothermique, produisant des gaz chauds qui se détende
- T L5829: \| **Hydrazine** (N$_2$H$_4$) \| Monergol, catalyseur Shell 405 \| 220--230 \| 1010 \| **Extrêmement toxique** (cancérogène) \| 9 \| Plus de 50 ans, des mill
- B L5831: \| **LMP-103S** \| Liquide ionique à base d'ADN \| 225--235 \| 1240 \| Faible toxicité \| 8 \| Démonstration PRISMA (2010, SSC), SkySat \|
- B L5834: *[Source : Masse et al., « GPIM AF-M315E Propulsion System », AIAA 2019 ; Anflo et al., « Flight Demonstration of LMP-103S », AIAA 2011]*
- T L5836: **Avantages :** poussée élevée (0,1--1 N pour les systèmes de CubeSat), bonne $I_{sp}$ (220 s et plus), technologie éprouvée (héritage des systèmes à 
- B L5838: **Inconvénients :** préchauffage du catalyseur nécessaire (2--10 W, 10--30 min de mise en température), masse du système plus élevée (réservoir + lit 
- B L5840: **Produits :** Aerojet MPS-130 (AF-M315E, poussée de 1 N, $I_{sp} = 235$ s, masse du système 3 kg), Bradford HPGP (LMP-103S, 1 N, $I_{sp} = 230$ s).
- T L5862: **Missions utilisant la FEEP ou l'électronébulisation :** LISA Pathfinder (ESA, vol en formation de précision, propulseurs colloïdaux), SSTL NovaSAR-1
- T L5864: #### Propulsion électrique : propulseur à effet Hall
- T L5866: **Physique :** un propulseur à effet Hall utilise des champs électrique et magnétique croisés pour ioniser un gaz propulsif neutre (xénon, krypton ou 
- T L5881: **Produits :** Exotrail ExoMG-nano (40 mN, $I_{sp} = 800$ s, 1,5 kg, 60 W), Busek BHT-200 (13 mN, $I_{sp} = 1370$ s, 1,0 kg, 200 W), Enpulsion MICRO (
- T L5883: **Propulsion à l'iode :** l'iode (I$_2$) s'impose peu à peu comme alternative au xénon pour les propulseurs à effet Hall et les moteurs ioniques à gri
- B L5944: EOSAT-1 emporte un **module 1U à monergol vert fonctionnant en mode blowdown** (pression décroissante), et il vaut la peine
- B L5986: \| Ergol \| LMP-103S / monergol vert de classe ADN, 0,400 kg \|
- B L5987: \| Réservoir \| 560 cm$^3$, blowdown isotherme 22,0 $\to$ 9,33 bar (2,36:1) \|
- B L5992: \| Préchauffage \| Réchauffeur du lit catalytique de 12 W pendant ~20 min (4,0 Wh) avant que l'armement soit autorisé \|
- T L5993: \| Axe du propulseur \| $+X$ du repère satellite, monté sur la face $-X$ \|
- B L6006: (+2,6 % par rapport aux 65,8 m/s obtenus en intégrant la courbe d'$I_{sp}$ du blowdown). C'est un
- T L6011: **Le couplage avec le SCAO est délibéré, et non un oubli.** L'unique propulseur
- B L6015: INERTIAL, avec une erreur d'attitude inférieure à 2°, un lit catalytique au-dessus de 180 °C et une pression
- B L6096: \| Monergol vert \| $I_{sp}$ de 230--250 s ; poussée élevée (0,1--1 N) ; système d'alimentation lourd ; AF-M315E et LMP-103S éprouvés en vol \|
- T L6098: \| Propulseur à effet Hall \| $I_{sp}$ de 800--3000 s ; poussée modérée (1--50 mN) ; 50--300 W ; l'iode s'impose comme alternative au Xe \|
- T L6971: - [Enpulsion, *NANO R3 Thruster Datasheet*, 2023](https://www.enpulsion.com/nano)
- B L7895: > \| Propulsion \| Module 1U à monergol vert en mode *blowdown* (classe LMP-103S/ADN), propulseur unique sur -X, 0,33 -> 0,14 N, Isp 220 -> 196 s \| 1,15
- T L8708: 3. les propulseurs ont été allumés pour « corriger » l'erreur d'attitude (fictive), mais un jeu de paramètres de commande des propulseurs téléchargé p
- T L8711: **Cause première :** erreur de détermination d'attitude (biais IRU mal estimé) + paramètres de commande des propulseurs téléchargés par erreur + logiq
- T L9858: 3. **Dimensionnement du propulseur** — poussée, Isp et puissance.
- T L9869: alimenter un propulseur à effet Hall de 200 W).
- B L10556: détente en mode blowdown (22,0 bar en BOL, descendant à 9,33 bar à
- B L10559: commandé, et la température du lit catalytique — le lit catalytique
- T L10563: que sur le réchauffeur du propulseur, avec le GO du FD. La ligne
- T L11393: <li>Propulsion électrique (propulseur à effet Hall) · <a class="idx-page" href="#electric-propulsion-hall-effect-thruster"></a></li>
- T L11430: <li>Monergol vert · <a class="idx-page" href="#green-monopropellant"></a></li>
- T L11442: <li>Propulseur à effet Hall · <a class="idx-page" href="#electric-propulsion-hall-effect-thruster"></a></li>

### `design/docs/course/fr/instructor_book.md`

- B L180: \| `prop_valve_stuck_open.yaml` \| Difficile \| continu \| Vanne d'isolement bloquée ouverte \| CTG-028 \| jour 4 \|

### `design/docs/course/fr/learner_workbook_expanded.md`

- T L1978: \| **Propulseurs** \| Éjectent de la masse (gaz froid, ions) pour produire un couple par une force excentrée \| Variable \| ~0,1--1° \| Selon le système \| 
- T L2871: **Masse sèche du système (propulseur + réservoir + alimentation) :** _____ kg

### `design/docs/course/fr/orbit_north_week3.md`

- B L351: rapport à la valeur intégrée en mode « blowdown » de 65,8 m/s). À partir de la
- B L1209: - `HEATER_BATTERY` / `HEATER_OBC` / `HEATER_THRUSTER` (S8 func_id
- B L2339: \| 42 \| `HEATER_THRUSTER(on=0/1)` \| Marche/arrêt du réchauffeur du propulseur (lit catalytique) \|
- B L2458: \| 115 \| `PROP_SET_LIMITS(att_err_max_deg, p_min_bar, catbed_max_c, t_burn_max_s)` \| Régler les limites des verrous d'armement \|
- B L2463: Chaque verrou d'armement possède son propre code d'échec (0x0B01–0x0B13),
- B L2485: \| `TCS_HEATER_ENABLE` / `TCS_HEATER_DISABLE` \| Commandes par circuit `HEATER_BATTERY` / `HEATER_OBC` / `HEATER_THRUSTER` (40/41/42) avec `on=0/1` \|
- B L7462: \| 3 \| Thermique : exercer le réchauffeur de l'OBC avec sa ligne alimentée \| `EPS_POWER_ON(line_index=6)` ; `HEATER_OBC(on=1)` / `(on=0)` (S8 func_id 4
- B L7966: - Défaut d'une vanne à verrouillage (`prop.latch_a_state` / `prop.latch_b_state`, 0x0B06 / 0x0B07 = 2) ou pression hors plage → reporter ; CTG-028 Ano
- B L7972: \| 2 \| Propulsion : activer les données de servitude PROP et contrôler la santé \| `HK_ENABLE(sid=9)` (S3.5) \| □ \| `prop.state` (0x0B00) = 0 (SAFED) ; `
- B L8114: - Armement refusé → vérifier `prop.arm_inhibit_mask` (0x0B15), la température du lit catalytique, et **`eps.spacecraft_phase` (0x0129) = 6** : `prop.y
- B L8121: \| 1 \| Propulsion : alimenter la ligne de propulsion et préchauffer le lit catalytique (T−25 min) \| `EPS_POWER_ON(line_index=8)` (func_id 19) ; `HEATER
- T L8124: \| 4 \| Propulsion : armer \| `PROP_ARM(arm_code=0xA5C3)` (S8 func_id 108) \| □ \| `tcs.temp_thruster` ≥ 180 °C ; `prop.state` (0x0B00) = 1 (ARMED) ; événe
- B L8128: \| 8 \| Propulsion : mise en sécurité et clôture \| `PROP_DISARM` (func_id 109) ; `HEATER_THRUSTER(on=0)` (func_id 42) ; `EPS_POWER_OFF(line_index=8)` (f
- B L8153: \| 2 \| Propulsion : contrôle de santé \| `HK_ENABLE(sid=9)` (S3.5) \| □ \| `prop.state` = 0 ; `prop.tank_pressure` (0x0B01) 6,0–24,0 bar ; `prop.dv_remain
- B L8154: \| 3 \| Propulsion : relever le chien de garde de poussée \| `PROP_SET_LIMITS(att_err_max_deg=2.0, p_min_bar=4.0, catbed_max_c=350.0, t_burn_max_s=600.0)
- B L8155: \| 4 \| Propulsion : alimentation, préchauffage et ouverture des vannes (T−25 min) \| `EPS_POWER_ON(line_index=8)` (S8 func_id 19) ; `HEATER_THRUSTER(on=
- B L8160: \| 9 \| Propulsion : mise en sécurité et inhibition \| `PROP_DISARM` ; `HEATER_THRUSTER(on=0)` ; `PROP_INHIBIT_SET(on=1)` (S8 func_id 116) ; `EPS_POWER_O
- T L8391: \| 5 \| Thermique : en l'absence d'amélioration, régler à nouveau le thermostat \| `HEATER_SET_SETPOINT(circuit=…, on_temp=…, off_temp=…)` (S8 func_id 44
- B L8529: \| 6 \| EPS : délester si nécessaire pour respecter le bilan dégradé \| `PAYLOAD_SET_MODE(mode=1)` puis `(mode=0)` ; `HEATER_THRUSTER(on=0)` (func_id 42)
- B L9095: **Point d'entrée :** alarme S12 sur `prop.tank_pressure` (0x0B01) — plage absolue, ou surveillance de vitesse de variation/DELTA qui détecte une fuite
- E L9097: **Objectif :** isoler l'ergol, **borner** le ΔV utilisable restant et protéger la réserve d'évitement de collision. Le monoergol vert 1U d'EOSAT-1 (66
- B L9109: \| 2 \| Propulsion : lire l'état, la tendance de pression, la masse, les températures, les vannes, le débit de fuite \| (lire SID 9) \| □ \| 0x0B00, 0x0B01
- B L9110: \| 3 \| Propulsion : fermer les deux branches de vannes à verrouillage \| `PROP_ISO_CLOSE(branch=2)` (S8 func_id 114) \| □ \| `prop.latch_a_state` 0x0B06 e
- B L9164: **Ce que rapporte le simulateur.** Chaque refus porte un code d'échec sur 16 bits et un texte de motif. Le code est mémorisé dans `obdh.last_tc_error_
- B L9212: \| 4 \| Thermique : réchauffeurs OBC et propulseur OFF \| `HEATER_OBC(on=0)` (41) ; `HEATER_THRUSTER(on=0)` (42) \| □ \| Le réchauffeur batterie reste sous
- B L9240: \| 2 \| EPS : délestage immédiat, en moins de 60 s \| `PAYLOAD_SET_MODE(mode=0)` (26) ; `HEATER_OBC(on=0)` (41) ; `HEATER_THRUSTER(on=0)` (42) \| □ \| `eps
- B L9271: \| 4 \| OBDH : commander le redémarrage \| `OBC_REBOOT` (S8 func_id 52) \| □ \| La fonction 42 est `HEATER_THRUSTER` — commander 42 ici basculerait le réch
- T L9351: *(Il s'agit de l'une des huit fiches exécutables par la machine. Sa branche exécutable est celle du circuit **batterie** — circuit 0, ligne EPS 5 — ca
- T L9362: \| 1 \| Thermique : identifier la zone concernée et confirmer la tendance à la hausse \| `HK_REQUEST(sid=3)` (S3.27) \| □ \| `tcs.temp_battery` 0x0407 / `t
- B L9363: \| 2 \| Thermique : commander l'arrêt (OFF) du réchauffeur en cause \| `HEATER_BATTERY(on=0)` (40) / `HEATER_OBC(on=0)` (41) / `HEATER_THRUSTER(on=0)` (4
- T L9364: \| 3 \| Thermique : si l'état ne s'est pas annulé, forcer la plage du thermostat vers le froid \| `HEATER_SET_SETPOINT(circuit=…, on_temp=…, off_temp=…)`
- B L9556: \| `prop.tank_pressure` \| 0x0B01 \| Fonctionnement en blowdown 22,00 → 9,33 bar ; le moniteur de variation sur ce paramètre détecte une fuite avant l'es
- B L9578: \| PROP \| 8 \| `prop.tank_pressure` 0x0B01 : plage, hors plage et **taux de variation** (c'est le contrôle de variation qui détecte une fuite) ; `prop.c
- B L9610: \| `prop_abort_on_low_tank_pressure` \| `kind: param`, moniteur S12 sur `prop.tank_pressure` 0x0B01 \| interrompre la poussée \|
- B L9751: \| `HEATER_THRUSTER` \| Allumer / éteindre le réchauffeur du propulseur \|

### `design/docs/course/fr/orbit_north_week3_workbook.md`

- B L204: - **Pression du réservoir (`prop.tank_pressure` 0x0B01, bar) :** ______
- B L207: **Bits levés** (b0 lit catalytique, b1 pression réservoir, b2 ergol, b3 mode SCAO,
- B L874: \| 5 \| Circuit du réchauffeur OBC, ligne d'abord : consigner `eps.pl_htr_obc` (0x0116) ; `EPS_POWER_ON(line_index=6)` ; `HEATER_OBC(on=1)`, puis `HEATE
- B L1590: \| 5 \| Délester : `PAYLOAD_SET_MODE(mode=1)` (S8.1 func **26**, STANDBY) ; toujours insuffisant : `PAYLOAD_SET_MODE(mode=0)` et, si aucune manœuvre n'e

### `design/docs/course/instructor_book.md`

- B L184: **EOSAT-1 flies propulsion.** A 1U green monoprop, 66.9 m/s total,
- B L265: \| **Flight Dynamics (FD-nav)** \| Monitors orbit; plans and calls the manoeuvres (EOSAT-1 has a 1U green monoprop, 66.9 m/s) \| Orbit parameters, PROP t
- B L452: - Current budget status: power margin (nominal orbit-average load ≈ 22.7 W against ≈ 45.1 W generation at the worst-generation beta, β = −31.2°), data

### `design/docs/course/learner/worksheet_3_2.md`

- T L46: \| **Thrusters** \| Expel mass (cold gas, ions) to produce torque via offset force \| Variable \| ~0.1--1 deg \| System-dependent \| High \| Large slews; orb

### `design/docs/course/learner/worksheet_3_4.md`

- T L94: \| **Green monoprop** \| Catalytic decomposition of non-toxic propellant \| 200--250 \| 0.1--1 N \| 0.21 kg \| 1.0 kg \| **1.21 kg** \| Seconds \| ~60 kEUR \|
- T L98: - **High $I_{sp}$ (electric propulsion):** Uses very little propellant but has very low thrust, so manoeuvres take weeks or months. The thruster hardw
- T L255: **System dry mass (thruster + tank + feed):** _____ kg

### `design/docs/course/learner_workbook_expanded.md`

- T L1977: \| **Thrusters** \| Expel mass (cold gas, ions) to produce torque via offset force \| Variable \| ~0.1--1 deg \| System-dependent \| High \| Large slews; orb
- T L2709: \| **Green monoprop** \| Catalytic decomposition of non-toxic propellant \| 200--250 \| 0.1--1 N \| 0.21 kg \| 1.0 kg \| **1.21 kg** \| Seconds \| ~60 kEUR \|
- T L2713: - **High $I_{sp}$ (electric propulsion):** Uses very little propellant but has very low thrust, so manoeuvres take weeks or months. The thruster hardw
- T L2870: **System dry mass (thruster + tank + feed):** _____ kg

### `design/docs/course/orbit_north_week3.md`

- B L143: > monopropellant module (66.9 m/s total), and `propulsion` is the
- T L338: Orbit control is a **1U green monopropellant module**, 400 g of
- B L339: propellant, 66.9 m/s total delta-V, flown for debris avoidance,
- B L348: (`prop.yaml`) needs 64.1 m/s — 15.1 m/s of drag make-up over two
- B L350: 34.3 m/s disposal and 8.6 m/s of margin — against 66.9 m/s
- B L351: available (+4.4 %; +2.6 % against the integrated blowdown figure of
- B L352: 65.8 m/s). From mid-mission at least 38 m/s stays reserved for
- B L1209: - `HEATER_BATTERY` / `HEATER_OBC` / `HEATER_THRUSTER` (S8 func_id
- T L1892: position (the 1U green monoprop is flown hardware).
- B L2341: \| 42 \| `HEATER_THRUSTER(on=0/1)` \| Thruster (catalyst-bed) heater on/off \|
- B L2447: monopropellant module with **66.9 m/s** total delta-V, used for
- B L2460: \| 115 \| `PROP_SET_LIMITS(att_err_max_deg, p_min_bar, catbed_max_c, t_burn_max_s)` \| Set arm interlock limits \|
- B L2465: Arm interlocks each have their own failure code (0x0B01–0x0B13),
- B L2487: \| `TCS_HEATER_ENABLE` / `TCS_HEATER_DISABLE` \| Per-circuit `HEATER_BATTERY` / `HEATER_OBC` / `HEATER_THRUSTER` (40/41/42) with `on=0/1` \|
- B L7261: \| 3 \| Thermal: exercise the OBC heater with its line powered \| `EPS_POWER_ON(line_index=6)`; `HEATER_OBC(on=1)` / `(on=0)` (S8 func_id 41); `HEATER_AU
- B L7764: - Latch-valve fault (`prop.latch_a_state` / `prop.latch_b_state`, 0x0B06 / 0x0B07 = 2) or pressure out of band → defer; CTG-028 Propulsion Anomaly
- B L7769: \| 1 \| FDS: design the manoeuvre \| (FDS tool) \| □ \| Total budget is 66.9 m/s from the 1U green monoprop — debris avoidance and limited orbit maintenanc
- B L7770: \| 2 \| Propulsion: enable PROP housekeeping and check health \| `HK_ENABLE(sid=9)` (S3.5) \| □ \| `prop.state` (0x0B00) = 0 (SAFED); `prop.tank_pressure` 
- B L7912: - Arm refused → check `prop.arm_inhibit_mask` (0x0B15), the catbed temperature, and **`eps.spacecraft_phase` (0x0129) = 6**: `prop.yaml` declares `min
- B L7919: \| 1 \| Propulsion: energise the prop line and preheat the catbed (T−25 min) \| `EPS_POWER_ON(line_index=8)` (func_id 19); `HEATER_THRUSTER(on=1)` (func_
- T L7922: \| 4 \| Propulsion: arm \| `PROP_ARM(arm_code=0xA5C3)` (S8 func_id 108) \| □ \| `tcs.temp_thruster` ≥ 180 °C; `prop.state` (0x0B00) = 1 (ARMED); event `0x0
- B L7926: \| 8 \| Propulsion: safe and close out \| `PROP_DISARM` (func_id 109); `HEATER_THRUSTER(on=0)` (func_id 42); `EPS_POWER_OFF(line_index=8)` (func_id 20) \|
- B L7951: \| 2 \| Propulsion: health check \| `HK_ENABLE(sid=9)` (S3.5) \| □ \| `prop.state` = 0; `prop.tank_pressure` (0x0B01) 6.0–24.0 bar; `prop.dv_remaining` ≥ 3
- B L7952: \| 3 \| Propulsion: raise the burn watchdog \| `PROP_SET_LIMITS(att_err_max_deg=2.0, p_min_bar=4.0, catbed_max_c=350.0, t_burn_max_s=600.0)` (S8 func_id 
- B L7953: \| 4 \| Propulsion: power, preheat and open the valves (T−25 min) \| `EPS_POWER_ON(line_index=8)` (S8 func_id 19); `HEATER_THRUSTER(on=1)` (S8 func_id 42
- B L7958: \| 9 \| Propulsion: safe and inhibit \| `PROP_DISARM`; `HEATER_THRUSTER(on=0)`; `PROP_INHIBIT_SET(on=1)` (S8 func_id 116); `EPS_POWER_OFF(line_index=8)` 
- T L8189: \| 5 \| Thermal: if no improvement, retune the thermostat \| `HEATER_SET_SETPOINT(circuit=…, on_temp=…, off_temp=…)` (S8 func_id 44) \| □ \| Circuits 0 bat
- B L8327: \| 6 \| EPS: shed to match the degraded budget if needed \| `PAYLOAD_SET_MODE(mode=1)` then `(mode=0)`; `HEATER_THRUSTER(on=0)` (func_id 42) \| □ \| Target
- B L8893: **Entry point:** S12 alarm on `prop.tank_pressure` (0x0B01) — absolute band or the rate/DELTA monitor that catches a slow leak; or event PROP_VALVE_FA
- B L8895: **Goal:** Isolate the propellant, **bound** the remaining usable ΔV and protect the collision-avoidance reserve. EOSAT-1's 1U green monoprop (66.9 m/s
- B L8900: - Pressure still falling after isolation → the leak is upstream of the latch valves; it cannot be isolated, only bounded
- B L8907: \| 2 \| Propulsion: read state, pressure trend, mass, temps, valves, leak rate \| (read SID 9) \| □ \| 0x0B00, 0x0B01, 0x0B02, 0x0B04/0x0B05, 0x0B06–0x0B08
- B L8908: \| 3 \| Propulsion: close both latch-valve branches \| `PROP_ISO_CLOSE(branch=2)` (S8 func_id 114) \| □ \| `prop.latch_a_state` 0x0B06 and `latch_b_state` 
- B L8962: **What the simulator reports.** Every refusal carries a 16-bit failure code and a reason text. The code is latched in `obdh.last_tc_error_code` (0x031
- B L9010: \| 4 \| Thermal: OBC and thruster heaters off \| `HEATER_OBC(on=0)` (41); `HEATER_THRUSTER(on=0)` (42) \| □ \| Battery heater stays under thermostat contro
- B L9038: \| 2 \| EPS: immediate shed, within 60 s \| `PAYLOAD_SET_MODE(mode=0)` (26); `HEATER_OBC(on=0)` (41); `HEATER_THRUSTER(on=0)` (42) \| □ \| `eps.power_cons`
- B L9069: \| 4 \| OBDH: command the reboot \| `OBC_REBOOT` (S8 func_id 52) \| □ \| Func 42 is `HEATER_THRUSTER` — commanding 42 here would toggle the catbed heater a
- T L9149: *(This is one of the eight machine-runnable cards. Its executable arm is the **battery** circuit — circuit 0, EPS line 5 — because a lithium cell abov
- T L9160: \| 1 \| Thermal: identify the affected zone and confirm the hot trend \| `HK_REQUEST(sid=3)` (S3.27) \| □ \| `tcs.temp_battery` 0x0407 / `temp_obc` 0x0406 
- B L9161: \| 2 \| Thermal: command the offending heater OFF \| `HEATER_BATTERY(on=0)` (40) / `HEATER_OBC(on=0)` (41) / `HEATER_THRUSTER(on=0)` (42) \| □ \| Status 0x
- T L9162: \| 3 \| Thermal: if the status did not clear, force the thermostat band cold \| `HEATER_SET_SETPOINT(circuit=…, on_temp=…, off_temp=…)` (S8 func_id 44) \|
- B L9352: \| `prop.tank_pressure` \| 0x0B01 \| Blowdown 22.00 → 9.33 bar; the delta monitor on this parameter sees a leak before the leak-rate estimate does \|
- B L9353: \| `prop.dv_remaining` \| 0x0B0C \| Remaining delta-V on live propellant, out of the 66.9 m/s total \|
- B L9374: \| PROP \| 8 \| `prop.tank_pressure` 0x0B01 band, out-of-band and **rate-of-change** (the delta check is what catches a leak); `prop.catbed_temp` 0x0B05 
- B L9406: \| `prop_abort_on_low_tank_pressure` \| `kind: param`, S12 monitor on `prop.tank_pressure` 0x0B01 \| abort the burn \|
- B L9547: \| `HEATER_THRUSTER` \| Thruster heater on/off \|
- B L9614: EOSAT-1 carries a 1U green monopropellant module with 66.9 m/s of
- B L9625: \| `PROP_DISARM` \| ARMED → SAFED; closes the flow-control valve, leaves latch valves as they are \|
- B L9920: 66.9 m/s, and moves every pass and eclipse in the plan while

### `design/docs/course/orbit_north_week3_workbook.md`

- B L205: - **Tank pressure (`prop.tank_pressure` 0x0B01, bar):** ______
- B L208: **Bits set** (b0 catbed, b1 tank P, b2 propellant, b3 AOCS mode,
- B L869: \| 5 \| OBC heater circuit, line first: record `eps.pl_htr_obc` (0x0116); `EPS_POWER_ON(line_index=6)`; `HEATER_OBC(on=1)`, then `HEATER_OBC(on=0)` (fun
- B L1580: \| 5 \| Shed: `PAYLOAD_SET_MODE(mode=1)` (S8.1 func **26**, STANDBY); still short: `PAYLOAD_SET_MODE(mode=0)` and, if no manoeuvre is planned, `HEATER_T

### `design/docs/i18n/ENGLISH_ERRATA.md`

- B L267: - **Evidence:** tc_catalog.yaml: OBC_BOOT_APP = 55; func 42 = HEATER_THRUSTER (also refused in the bootloader).
- B L547: - **Says:** LEOP-004 off-nominal: 'disable non-essential heaters via `HEATER_THRUSTER(on=0)`'.
- B L548: - **Should say:** Name the intended circuit; the catbed heater is already OFF/manual in LEOP, so the realistic load cut is HEATER_OBC/payload lines — 
- T L549: - **Evidence:** tcs.yaml: thruster heater MANUAL by default (preheat is a NOM-013 step); func 42 is not in the LEOP load set.
- T L907: - **Says:** §12.2.5 table: propellant for 100 m/s on 5 kg: cold gas 0.87, butane 0.44, green monoprop 0.18 kg; worked example (L392) uses 5.0 kg as DR
- B L1058: - **Should say:** EOSAT-1 carries a green-monopropellant system (PROP_* funcs 108–118, catbed heater, prop interlock at phase 6).
- E L1059: - **Evidence:** subsystems/prop.yaml; tc_catalog.yaml funcs 108–118; parameters 0x0409 temp_thruster; 00 §6.0 and 01 PDM line 8 already describe it.
- E L1065: - **Says:** 03 §3.1 note: 'EOSAT-1 does not carry OBC or thruster heater' circuits (L64–68).
- B L1066: - **Should say:** Both exist. OBC heater: HEATER_OBC (func 41), tcs.htr_obc 0x040B (listed in the same chapter, L139), thermostat 5/10 °C, PDM line 6;
- T L1380: - **Should say:** JAXA: attitude-determination error (IRU bias estimated wrongly after a star-tracker dropout) followed by an incorrectly uploaded thr

### `design/docs/i18n/HARMONISATION.md`

- B L257: \| latch valve \| vanne à verrouillage \| vanne à verrou (D1a), vanne d'isolement (Y1) \| 1 + 12 overlay \|

### `design/docs/i18n/RULINGS.md`

- T L70: \| 3 \| **Disposal by an end-of-life perigee-lowering burn** with the existing thrusters, sized for re-entry within 5 years even at solar minimum. It is

### `design/docs/i18n/errata_reports/ERRATA_EA.md`

- T L31: E1-3.43 \| FIXED. Verified (Spaceflight Now / JAXA): the IRU bias was mis-estimated, then wrongly uploaded thruster parameters accelerated the spin \| f
- T L36: E1-3.81 \| FIXED. LDPC gain changed to 6.5–8.5 dB and the green monoprop summary to 230–250 s, both matching the tables \| fb

### `design/docs/i18n/errata_reports/ERRATA_EC.md`

- B L10: E1-1.28 \| FIXED. OBC_BOOT_APP is S8 func_id 55 (func 42 is HEATER_THRUSTER) \| cdf week3/student_procedure_quickref.md (+fr)

### `design/docs/i18n/errata_reports/ERRATA_EE.md`

- B L31: E1-3.03 \| FIXED. Propulsion described in 02 §1, 07 §5 and §6 (1U LMP-103S blowdown, 0.400 kg, ~67 m/s, funcs 108–118; CAM + limited drag make-up, not 
- B L32: E1-3.04 \| FIXED. The 03 note now describes HEATER_OBC (func 41, 0x040B, 4 W, line 6, 5/10 °C) and HEATER_THRUSTER (func 42, 0x041B, 12 W) \| 03_tcs.md

### `design/docs/i18n/errata_reports/ERRATA_EF.md`

- B L34: E1-1.63 \| FIXED (thruster catbed heater is already OFF and manual in LEOP, so HEATER_THRUSTER(on=0) saves nothing; the ineffective command was dropped

### `design/docs/orbit_north/week3/training_day1.md`

- B L45: green-monopropellant module (66.9 m/s) covers debris avoidance,

### `design/docs/review_ai_tells_hits_2026-11.md`

- E L52: - Book 2 `18_contingency_cards.md`:204 — w thrust, a valve fault, a leak or a tank pressure out of band. Its recovery objective is not to fix the thru

## design/frontend (3 files; B 0, E 0, T 7)

### `design/frontend/src/i18n/locales/fr.c1.json`

- T L115: "Delta-V drives cold gas vs monoprop vs electric — run propulsion trade": "Le delta-V dicte gaz froid, monergol ou électrique — lancer le compromis pr
- T L151: "Green monopropellant": "Monergol vert",

### `design/frontend/src/i18n/locales/fr.c2.json`

- T L367: "Thrusters": "Propulseurs",
- T L408: "green monoprop": "monergol vert",
- T L409: "hydrazine": "hydrazine",

### `design/frontend/src/viz/attitude3d.js`

- T L492: // thrusters: nozzle cone opening opposite the thrust axis
- T L493: for (const th of geo.thrusters \|\| []) {

## design/moodle (3 files; B 3, E 0, T 1)

### `design/moodle/MD_CHANGES_2026-11.md`

- B L23: \| `decks/src/L13.yaml` \| NOM leads: NOM-001 TT&C, NOM-002 PAY, NOM-004 FDYN, NOM-007 FDYN, NOM-012 FD/DV. NOM-004 line: "keep ≥ 38 m/s after it (dispo

### `design/moodle/REBUILD_AND_UPLOAD_2026-11.md`

- B L27: \| 4 \| Deck **L13** \| CTG-019 step: "received signal above −126 dBm" (l. 56). The card and the procedures now say **> −133 dBm**. "The operator restore
- B L153: - L13: l. 18, 21, 22 leads; l. 21 "66.9 m/s" vs Book 2 "about 71 m/s ideal" (check against `propulsion.yaml`); l. 56 "−126 dBm" → −133; restore bullet

### `design/moodle/decks/src/L11.yaml`

- T L26: - [{en: "Propulsion", fr: "Propulsion"}, "PROP", {en: "“Prop”", fr: "« Prop »"}, {en: "Arms and fires the thruster; the delta-V budget and the disposa

## design/packages (29 files; B 4, E 1, T 136)

### `design/packages/spacecdf-agents/src/spacecdf_agents/exporters/capella/mapping.py`

- T L104: ("propulsion", ("prop", "thruster")),

### `design/packages/spacecdf-agents/src/spacecdf_agents/exporters/docs/agent_extras.py`

- T L31: "propulsion.thruster"          dict {"name": str, "thrust_n": float, "type": str,

### `design/packages/spacecdf-agents/src/spacecdf_agents/exporters/fsw/generator.py`

- T L68: "thrusters": [
- T L188: return "thrusters"

### `design/packages/spacecdf-agents/src/spacecdf_agents/tier1/propulsion.py`

- T L24: "propulsion.thruster.equipment_id",
- T L98: # --- KB override: thruster datasheet values (SPINE_SPEC §8) ---
- T L99: kb_thruster = self._resolve_from_kb(state, "thrusters", "propulsion.thruster.equipment_id")
- T L100: if kb_thruster:
- T L101: prop.isp_s = kb_thruster.get("isp_sec", prop.isp_s)
- T L102: thruster_mass = kb_thruster.get("mass_kg", 0)
- T L103: thruster_cost = kb_thruster.get("cost_keur", 0)
- T L104: if thruster_mass:
- T L105: prop.total_propulsion_mass_kg = thruster_mass + prop.propellant_mass_kg
- T L106: if thruster_cost:
- T L107: prop.propulsion_cost_keur = thruster_cost
- T L114: prop.total_propulsion_mass_kg = (thruster_mass or (prop.total_propulsion_mass_kg - prop.propellant_mass_kg)) + prop.propellant_mass_kg
- T L115: result.log(f"KB thruster: Isp={prop.isp_s:.0f} s, mass={thruster_mass:.2f} kg")
- T L155: f"thruster with Isp={prop.isp_s:.0f} s (Tsiolkovsky mass ratio "
- T L157: f"{prop.total_propulsion_mass_kg:.2f} kg including thruster and tank, "
- T L162: "Thruster type selected by Isp/power/ΔV trade against electric/chemical KB entries.",
- T L175: result.extras["propulsion.thruster"] = {
- T L176: "name": kb_thruster.get("name") if kb_thruster else f"{prop.propulsion_type} (generic)",
- T L177: "thrust_n": kb_thruster.get("thrust_n") if kb_thruster else None,
- T L180: "power_w": kb_thruster.get("power_w") if kb_thruster else available_power * 0.1,

### `design/packages/spacecdf-agents/src/spacecdf_agents/tier2/reliability.py`

- T L28: "propulsion": 4.0,    # Propulsion (valves, thrusters)

### `design/packages/spacecdf-agents/src/spacecdf_agents/tier2/trl.py`

- T L63: "baseline": "Monoprop hydrazine",
- T L73: "baseline": "Hall-effect thruster",
- T L75: "innovation": "Electrospray (ionic liquid) thruster",

### `design/packages/spacecdf-common/src/spacecdf_common/models/architecture.py`

- T L584: description="Simplest active propulsion. Stored gas (N2 or R-236FA) expelled through thrusters.",
- T L596: {"id": "thr", "name": "Thrusters (x4-8)", "type": "actuator"},
- T L608: description="High-Isp electric propulsion. Electrospray or miniature Hall-effect thruster.",
- T L615: {"id": "SSR-PROP-001", "level": "subsystem", "text": "The thruster shall provide >=500s specific impulse"},
- T L620: {"id": "thr", "name": "Electric Thruster", "type": "actuator"},

### `design/packages/spacecdf-common/src/spacecdf_common/models/interfaces.py`

- B L128: {"a": "thermal", "b": "propulsion", "types": ["thermal"], "desc": "Propellant tank heating; catalyst bed temperature"},
- T L133: {"a": "propulsion", "b": "aocs", "types": ["mechanical"], "desc": "Thruster alignment; plume impingement on SA/sensors"},
- T L141: {"title": "Thruster plume impingement on solar array",
- T L142: "desc": "RCS thruster exhaust may deposit contaminants on SA cells or cause thermal loads",

### `design/packages/spacecdf-common/src/spacecdf_common/physics/propulsion.py`

- T L3: Computes propellant mass, thruster selection, and propulsion system sizing
- T L20: thruster_mass_kg: float = 0.0
- T L40: "monoprop_hydrazine": {"isp_s": 220, "thrust_range_n": (0.5, 22.0), "tank_fraction": 0.12, "cost_factor": 1.0},
- T L41: "monoprop_green": {"isp_s": 240, "thrust_range_n": (0.1, 22.0), "tank_fraction": 0.12, "cost_factor": 1.2},
- T L71: - dV < 100 m/s, small sat: monoprop (green preferred for innovation)
- T L72: - dV < 500 m/s: monoprop or electric (if time allows)
- T L86: return "monoprop_green"
- T L90: return "monoprop_hydrazine"
- T L139: # Thruster mass: small thrusters (CubeSat EP) are ~0.1 kg; biprop engines
- T L143: result.thruster_mass_kg = 0.1 + result.thrust_n * 2.0  # EP thrusters are light but include PPU
- T L145: result.thruster_mass_kg = min(3.0, 0.5 + result.thrust_n * 0.0001)  # Biprop engines are compact
- T L147: result.thruster_mass_kg = min(2.0, 0.3 + result.thrust_n * 0.005)
- T L153: + result.thruster_mass_kg

### `design/packages/spacecdf-kb/src/spacecdf_kb/data/components/thrusters.yaml`

- T L1: # Thruster Knowledge Base
- T L10: category: thruster
- T L28: category: thruster
- T L41: notes: Four-thruster butane cold gas system for CubeSats
- T L46: category: thruster
- T L59: notes: SmallSat cold-gas thruster
- T L61: # --- Monopropellant ---
- T L65: category: thruster
- T L66: type: monopropellant
- T L79: propellant: hydrazine
- T L80: notes: Deep-space heritage thruster, 1 N class
- T L85: category: thruster
- T L86: type: monopropellant
- T L98: propellant: hydrazine
- T L99: notes: Widely used 4 N class monoprop thruster
- T L101: - id: thr-nammo-lmp103s-1n
- T L104: category: thruster
- T L105: type: monopropellant
- B L117: propellant: LMP-103S (ADN-based)
- T L118: notes: Green monopropellant, higher Isp than hydrazine, non-toxic
- T L123: category: thruster
- T L124: type: monopropellant
- T L136: propellant: hydrazine
- T L137: notes: Standard 22 N monoprop for orbit maintenance
- T L143: category: thruster
- T L162: category: thruster
- T L175: notes: SmallSat Hall-effect thruster designed for constellation deployment
- T L180: category: thruster
- T L194: notes: Small Hall-effect thruster with USAF heritage
- T L198: name: T5 Ion Thruster
- T L200: category: thruster
- T L214: notes: European gridded ion thruster for drag compensation
- T L219: category: thruster
- T L235: notes: FEEP ion thruster, 0.5U form factor, no moving parts, solid propellant
- T L240: category: thruster
- T L261: category: thruster
- T L280: name: EPSS Green Monopropellant
- T L282: category: thruster
- T L283: type: monoprop_green
- T L298: notes: ADN-based green monoprop, 6% higher Isp than hydrazine, non-toxic
- T L300: # --- CubeSat Deep Space Thrusters ---
- T L329: notes: CubeSat-class Hall thruster. Ambipolar design eliminates cathode. Suitable for orbit raising, station-keeping on 6U-16U platforms.

### `design/packages/spacecdf-kb/src/spacecdf_kb/data/cost_models/parametric.yaml`

- T L92: monopropellant:
- T L105: single_thruster: 1.0
- T L107: multi_thruster_array: 1.6

### `design/packages/spacecdf-kb/src/spacecdf_kb/data/mechanical_defaults.yaml`

- T L64: thruster:          {mount_class: u_module, envelope_mm: [96, 90, 90], face: mx, boresight: [-1, 0, 0]}

### `design/packages/spacecdf-kb/src/spacecdf_kb/data/positions/positions.yaml`

- T L350: thrusters) to meet payload pointing requirements.
- T L393: Magnetorquers for LEO desaturation, thrusters for higher orbits.
- T L444: typical_range: ">0 C for batteries, >+10 C for hydrazine"
- T L606: deorbit, and any orbit transfer needs. Selects thruster type and
- T L621: question: Which thruster type is selected (chemical / electric / cold-gas)?
- T L625: - propulsion.thruster_type
- T L628: Chemical (monopropellant) for moderate delta-V and fast manoeuvres.
- T L640: thruster, feed system, and plumbing dry mass.
- T L648: - propulsion.thruster_type
- T L650: Check contamination (hydrazine plume), thermal (thruster heat),

### `design/packages/spacecdf-kb/src/spacecdf_kb/data/validation_missions.yaml`

- T L118: actuators: [reaction_wheels, thrusters]
- T L121: type: hydrazine_mono
- T L123: thrusters: 8

### `design/packages/spacecdf-kb/src/spacecdf_kb/mechanical.py`

- T L107: # decision Nov 2026): place it like a deorbit device, not like a thruster.

### `design/packages/spacecdf-server/src/spacecdf_server/agents/kb_bindings.py`

- T L28: ("thrusters", "propulsion.thruster.equipment_id", "thrust_n", "isp_sec", "mass_kg", "cost_keur"),

### `design/packages/spacecdf-server/src/spacecdf_server/routers/exports/deorbit.py`

- T L36: r"thruster\|propellant\|tank\|engine\|resistojet\|cold gas", str(e.get("name") or ""), re.I):

### `design/packages/spacecdf-server/src/spacecdf_server/routers/exports/fsw.py`

- T L206: "propulsion": {"fault": "thruster_fault", "action": "inhibit_propulsion",
- T L207: "description": "Thruster valve anomaly — close isolation valve, enter safe mode"},

### `design/packages/spacecdf-server/src/spacecdf_server/routers/lifecycle.py`

- T L103: "thrusters": "propulsion", "propulsion": "propulsion",

### `design/packages/spacecdf-server/src/spacecdf_server/services/bom_generator.py`

- T L318: "transponders", "antennas", "thrusters", "cubesat_structures",

### `design/packages/spacecdf-server/src/spacecdf_server/services/equipment.py`

- T L26: "propulsion": ["thrusters", "deorbit_devices"],
- T L61: ("thrusters", "propulsion.isp_s", "performance.isp_s", "s"),

### `design/packages/spacecdf-server/src/spacecdf_server/services/equipment_logic.py`

- T L117: needs.append(EquipmentNeed("thrusters", "Orbit maintenance / deorbit", 1,
- T L120: needs.append(EquipmentNeed("thrusters", "May need propulsion for 25-year deorbit rule", 1,
- T L132: alternatives=["thrusters"]))

### `design/packages/spacecdf-server/src/spacecdf_server/services/fmeca_closure.py`

- T L89: (("thruster", "tank", "valve", "propul"), ("Propulsion leak / valve stuck", "Seal degradation, contamination",
- B L91: "Latch valve redundancy, pressure telemetry")),

### `design/packages/spacecdf-server/src/spacecdf_server/services/ground_configurator.py`

- T L237: "Propulsion commissioning (if applicable) — thruster firing test",

### `design/packages/spacecdf-server/src/spacecdf_server/services/interconnection_data.py`

- T L121: {"source": "cg_offset", "target": "thruster_misalignment_torque", "budget": "deltav", "rel": "increases", "sens": 0.0, "desc": "CG offset -> Thruster 
- T L129: {"source": "thruster_type", "target": "power_demand", "budget": "power", "rel": "constrains", "sens": 0.0, "desc": "Thruster type -> Power demand: Che
- T L130: {"source": "thruster_type", "target": "tank_volume", "budget": "volume", "rel": "constrains", "sens": 0.0, "desc": "Thruster type -> Tank volume: Chem
- T L131: {"source": "electric_propulsion", "target": "sa_sizing", "budget": "power", "rel": "increases", "sens": 50.0, "desc": "Electric propulsion -> SA sizin
- T L133: {"source": "plume_impingement", "target": "sa_degradation", "budget": "power", "rel": "constrains", "sens": 0.0, "desc": "Plume impingement -> SA degr
- T L135: {"source": "thruster_thrust_level", "target": "aocs_disturbance", "budget": "deltav", "rel": "increases", "sens": 0.0, "desc": "Thruster thrust level 

### `design/packages/spacecdf-server/src/spacecdf_server/services/licensing.py`

- T L816: re.search(r"thruster\|propulsion\|engine", str(e.get("name")), re.I)) for e in _space(elements))

### `design/packages/spacecdf-server/src/spacecdf_server/services/sim_export/builder.py`

- T L71: SIM_HEATER_OF_CLASS = {"battery": "battery", "obc": "obc", "propulsion": "thruster"}
- B L339: if "prop" in names or "thruster" in names or "catbed" in names:
- T L969: f"heats a {cls or 'unit'}: the simulator has battery, OBC and thruster heater circuits only", rel, "heaters")
- T L988: for name in ("obc", "thruster"):
- E L1180: "the design has no propulsion; the simulator's propulsion model stays (EOSAT-1 ADN thruster), its line off", rel, "")

### `design/packages/spacecdf-server/src/spacecdf_server/services/stack_builder.py`

- T L1273: "thrusters": thr,

### `design/packages/spacecdf-server/tests/test_mission_design.py`

- T L350: borderline micro-class components (optical terminals, hall thrusters)
- T L388: "propulsion": ["thrusters", "deorbit_devices"],
- T L422: "propulsion": ["thrusters", "deorbit_devices"],
- T L439: "antennas", "obcs", "cubesat_structures", "thrusters",

## design/tests (5 files; B 0, E 0, T 7)

### `design/tests/fixtures/nfi/test_w1_platform.py`

- T L129: # a bare sail element in the propulsion domain is placed like a deorbit device, not a thruster
- T L131: assert mechanical_of(None, domain="propulsion", name="Cold-gas thruster")["face"] == "mx"

### `design/tests/test_api/test_cdr_api.py`

- T L72: assert "PROP_ARM" not in cmds            # no thruster in this design

### `design/tests/test_api/test_kb_new_categories_api.py`

- T L113: if "thrusters" in needs:  # listed only when the mission needs delta-V
- T L114: assert needs["thrusters"]["satisfied_by"] == "deorbit_devices"

### `design/tests/test_four_missions.py`

- T L406: {"name": "Propulsion (green monoprop)", "domain": "propulsion", "mass": 4.0, "power": 0, "cost": 200},

### `design/tests/test_services/test_rule_engines.py`

- T L107: els = [_el("t", "Thruster", mass_kg=0.5)]

## docs (11 files; B 21, E 1, T 38)

### `docs/plan_2026-11/COURSE_VIDEOS.md`

- T L92: heater ON / OFF thresholds", but those ids are `tcs.htr_duty_thruster` and

### `docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md`

- T L226: authority) and the thruster (288 K) can keep −25 °C;
- B L320: lines OFF; lines ON after 4 h (thruster: auto mode for the catbed hold); soak cleared after 10 h.
- T L326: \| Thruster (−25 K) \| +8.2 \| −18.3 / −20.4 \| +211 (190…230 hold) \| auto hold \| +211 (hold continues) \|
- B L335: * Battery and thruster keep −25 K: the 8 W battery heater recovers its thermostat band from −26 °C; the catbed
- T L336: heater's 288 K of authority makes the thruster soak irrelevant once auto mode runs.

### `docs/plan_2026-11/THERMAL_MODEL.md`

- B L74: \| thruster \| 50 \| catalyst bed + blanket (Phase D value, unchanged) \| 0x0409 \|
- T L98: thruster–prop 0.0417. **Internal radiation** ((εA)_eff, m²): ±X panels 0.03, ±Y 0.015, +Z 0.01, −Z 0.003,
- B L104: → aocs; `prop` → prop (the catbed heater's 12 W → thruster).
- B L169: \| thruster \| 0.0417 \| 12 W → 288 K \| −25 K \| unchanged: the catbed heater wins anything \|

### `docs/plan_2026-11/WORKSHEET_SCREEN_AUDIT_OPS.md`

- B L264: \| q50 \| Tank pressure (prop.tank_pressure 0x0B01, bar) \| n/a \| MCS › PRP › prop.tank_pressure (0x0B01) \|  \|  \|
- B L267: \| q53 \| Bits set (b0 catbed, b1 tank P, b2 propellant, b3 AOCS mode, b4 att err, b5 SoC, b6 phase, b7 eclipse, b8 v… \| screen \| MCS › PRP › Arm interl

### `docs/plan_2026-11/design_sim/SIM_EXPORT.md`

- T L97: \| TCS \| heater power and set-points (heater rows → battery / OBC / thruster circuits); battery and OBC warning limits (operating range) and alarm limi

### `docs/plan_2026-11/design_sim/sim_design_inventory.md`

- E L45: \| Validation reference \| `design/configs/validation/eosat_6u_reference.yaml`, `configs/templates/6u_eo_cubesat.yaml` \| — \| Stale vs sim: 450 km (sim 5
- B L125: \| TC-1 \| Philosophy: passive coatings + Z-93 radiator on −Z; 3 heater circuits (battery, OBC, catbed); FPA cooler \| `tcs.yaml` \| TCS \| TCS architectur
- T L126: \| TC-2 \| 16-node network: structure 3.2 kg; panels ±X 0.42, ±Y 0.19, +Z 0.12, −Z 0.15 kg; wings 1.07 kg; obc 0.35; battery 540 J/K; ttc 0.30; payload 
- T L128: \| TC-4 \| 18 conductive links G (e.g. payload–panel_mz 1.5, battery–panel_py 0.25, hinge 0.05, thruster–prop 0.0417 W/K) \| `network.conductors` \| TCS/S
- B L131: \| TC-7 \| Heaters: battery 8 W on 5/off 10 °C; OBC 4 W −10/−5 °C; catbed 12 W 190/230 °C \| `heaters` (code fallback battery 6 W) \| TCS \| Heater sizing,
- T L134: \| TC-10 \| Cold-soak conductances/offsets (battery 0.30, obc 0.6, thruster 0.0417 W/K) \| `cold_soak` \| TCS \| TMM (failure cases) \| CDR \| D \| M \| — \|
- B L196: \| PR-1 \| Need + type: 1 × green monoprop ADN (LMP-103S) thruster for drag make-up \| `prop.yaml` \| PROP/MA \| Propulsion architecture \| SRR \| T \| C \| `p
- B L197: \| PR-2 \| Propellant 0.400 kg, ρ 1240 kg/m³, tank 560 cm³ \| `prop.yaml` \| PROP \| Propellant budget, tank sizing \| PDR \| T \| P \| `propulsion.propellant_
- B L198: \| PR-3 \| Blow-down 22 → 9.33 bar \| `tank_pressure_bol/eol_bar` \| PROP \| Pressure schedule \| PDR \| D \| P \| fluid interface `pressure_bar` \|
- B L199: \| PR-4 \| Thrust 0.33 N BOL; Isp 220 → 196 s \| `thrust_bol_n`, `isp_*` \| PROP \| Performance model \| PDR \| T \| C \| `propulsion.isp_s`; KB `thrust_n/isp_
- T L201: \| PR-6 \| Thrust axis +X, offset 5 mm → 1.65 mN·m \| `thrust_axis`, `thrust_offset_mm`; `geometry.yaml thrusters` \| PROP/AOCS/CFG \| Configuration, distu
- B L202: \| PR-7 \| Valve drivers 2 W, catbed heater 12 W, catbed ≥ 180 °C \| `valve_power_w`, `catbed_heater_w` \| PROP/TCS \| Power budget \| PDR \| D \| P \| element
- B L204: \| PR-9 \| Burn interlocks: catbed ≥ 180 °C, 6–24 bar, ≥ 5 g, AOCS mode ∈ {4,5,9}, att err ≤ 2°, SoC ≥ 45 %, phase ≥ NOMINAL, no eclipse burn \| `prop.ya
- B L205: \| PR-10 \| Abort limits: att err 2°, p < 4 bar, catbed > 350 °C, t_burn > 300 s \| `prop.yaml abort` \| PROP/FDIR \| FDIR \| CDR \| D \| M \| — \|
- T L214: \| ST-4 \| Unit placement (payload −Z 0.183 m, ST positions, thruster −X, antennas) \| `geometry.yaml position_m` \| CFG \| Configuration drawing \| PDR \| D
- B L432: \| `tank_pressure_bol_bar, tank_pressure_eol_bar` \| float \| bar \| **NEW** blow-down; fluid interface \|
- T L433: \| `thrust_bol_n, isp_bol_s, isp_eol_s` \| float \| N, s \| KB thruster (+ EOL **NEW**) \|
- T L434: \| `thrust_axis[3], thrust_offset_mm` \| float[3], float \| —, mm \| **NEW** thruster mounting (element position + axis) \|
- B L435: \| `valve_power_w, catbed_heater_w` \| float \| W \| element power \|
- T L439: Already emitted by `designAdapter.designGeometry`; needs designed (not heuristic) inputs: per-face cell areas, wing face/panel count/size, SADA axis a
- B L475: 15. **Propulsion safety/ops table missing**: arm code/window, burn interlocks (catbed, pressure, AOCS mode, attitude error, SoC, phase, eclipse), abor

### `docs/plan_2026-11/design_sim/spacecdf_design_rules.md`

- T L119: \| fluid/propellant \| "The {tank} shall feed the {thruster} at {p} bar through {fitting}." \| KB thrusters \|
- T L161: \| EB-11 \| ΔV \| Thruster + orbit \| ΔV budget with 5/100/100 % (`margin_policy.delta_v`) vs total impulse/Isp of the KB thruster \| Insufficient impulse 
- T L175: \| EI-09 \| Propellant \| Thruster with tank \| `unit-propellant` \| — \| — \| **E** \|
- T L271: \| Heaters + thermostats \| power, line, on/off set-points, auto/manual \| **new** `Heater {element_id, line_id, power_w, on_c, off_c, mode: auto/manual}
- T L390: \| thrusters \| 17 \| **0** \| none \| 4 \| 4 \| 17 \| dims, nozzle face, tank volume \|

### `docs/plan_2026-11/obc_thermal/network_summary.json`

- T L43: "thruster": {
- T L133: "thruster": {
- T L223: "thruster": {
- T L312: "thruster": {
- T L401: "thruster": {
- T L490: "thruster": {
- T L576: "thruster": {
- T L665: "thruster": {
- T L896: "soak_thruster": {
- T L899: "thruster": {
- T L921: "thruster": {
- T L943: "thruster": {
- T L965: "thruster": {

### `docs/plan_2026-11/obc_thermal/thermal_network_runs.py`

- T L25: soak_<zone> instructor cold_soak on battery / obc / thruster at its default
- T L65: "prop", "thruster", "panel_px", "panel_mz", "panel_py", "panel_my",
- T L302: if zone == "thruster":
- T L312: if zone == "thruster":
- T L403: for ax, zone in zip(axes, ("obc", "battery", "thruster")):
- T L478: soaks = ("soak_obc", "soak_battery", "soak_thruster")

### `docs/plan_2026-12/workflow/mockups/navigator.html`

- B L174: <h2 id="h-tree" class="lbl">Product tree</h2><ul class="tree" role="tree" aria-label="Product tree"><li role="treeitem" aria-level="1" aria-selected="

### `docs/plan_2026-12/workflow/mockups/tool_thermnet.html`

- B L174: <aside class="nav" aria-labelledby="h-tree"><h2 id="h-tree" class="lbl">Product tree · space segment</h2><ul class="tree" role="tree" aria-label="Prod

## shared (1 files; B 0, E 0, T 2)

### `shared/ui-viz/attitude3d.js`

- T L492: // thrusters: nozzle cone opening opposite the thrust axis
- T L493: for (const th of geo.thrusters \|\| []) {

## sim/configs/eosat1 (70 files; B 392, E 6, T 136)

### `sim/configs/eosat1/commands/tc_catalog.yaml`

- B L814: # Debris-avoidance + drag-make-up propulsion; catbed preheat reuses
- B L815: # HEATER_THRUSTER (func 42, TCS circuit 2).
- B L856: description: "Arm the propulsion system (two-step: requires PROP_SET_BURN within 300 s and the arm code). Runs all interlocks — catbed >= 180 C, tank 
- B L866: description: "ARMED -> SAFED; closes the flow-control valve, leaves latch valves"
- B L892: readback: { param_id: 0x0B06, description: "prop.latch_a_state" }
- B L913: readback: { param_id: 0x0B06, description: "prop.latch_a_state" }
- B L937: - { name: catbed_max_c,    type: float32, offset: 9,  unit: "degC", range: { min: 200.0, max: 500.0 }, default: 350.0, description: "Abort above this 
- B L976: description: "On-demand propulsion status report -> TM(8,2): state, tank pressure, propellant, catbed, dv remaining, inhibit mask, abort reason"
- B L1580: - name: HEATER_THRUSTER
- T L1584: description: "Thruster heater on/off"
- T L1600: - { name: circuit, type: uint8, description: "0=battery, 1=obc, 2=thruster" }
- T L1609: - { name: circuit, type: uint8, description: "0=battery, 1=obc, 2=thruster" }
- T L1616: - { name: circuit, type: uint8, description: "0=battery, 1=obc, 2=thruster" }
- B L2497: # 2026-08c item 3: line 8 (propulsion — catbed heater + valve drivers) was
- B L2581: # perturbs the orbit. The catbed must be >= 180 C before ARM passes its
- B L2584: - { group: "PROPULSION", label: "Catbed Preheat ON",  command: HEATER_THRUSTER, name: PROP_CATBED_ON,  args: { "on": 1 } }
- B L2585: - { group: "PROPULSION", label: "Catbed Preheat OFF", command: HEATER_THRUSTER, name: PROP_CATBED_OFF, args: { "on": 0 } }

### `sim/configs/eosat1/events/event_catalog.yaml`

- B L172: - { id: 0x0808, name: PROP_CATBED_UNDERTEMP, severity: MEDIUM, subsystem: prop, description: "Catalyst bed below minimum while armed/firing" }
- B L173: - { id: 0x0809, name: PROP_CATBED_OVERTEMP, severity: HIGH, subsystem: prop, description: "Catalyst bed over temperature limit" }
- B L174: - { id: 0x080A, name: PROP_VALVE_FAULT, severity: HIGH, subsystem: prop, description: "Latch valve fault (stuck) — CTG-028: isolate and bound remainin
- B L176: - { id: 0x080C, name: PROP_UNDERPERFORMANCE, severity: MEDIUM, subsystem: prop, description: "Thrust below prediction (catbed poisoning / feed restric

### `sim/configs/eosat1/geometry.yaml`

- E L101: # Propulsion (subsystems/prop.yaml): one thruster on the -X face thrusting
- T L103: thrusters:

### `sim/configs/eosat1/i18n/en/failure_catalog.yaml`

- B L147: - {value: "8", label: "8 — Propulsion (catbed htr + valves)"}
- B L305: label: "Latch valve stuck open"
- B L306: effect: "Selected latch valve reads FAULT and cannot be closed; with a seeping FCV the module loses propellant. Emits PROP_VALVE_FAULT (0x080A)."
- B L309: label: "Latch valve"
- B L317: effect: "Continuous propellant loss: tank mass (0x0B02) falls and blowdown pressure (0x0B01) decays faster than the burn plan predicts."
- B L323: effect: "Pressurant thermal runaway: tank pressure (0x0B01) is forced to 24 bar + 4 bar x magnitude, over the red limit."
- T L328: label: "Thruster underperformance"
- B L329: effect: "Scales delivered thrust (catalyst bed degradation): the burn under-delivers dv. Emits PROP_UNDERPERFORMANCE (0x080C)."
- B L363: - {value: "thruster", label: "Thruster catbed heater"}
- B L373: - {value: "thruster", label: "Thruster catbed heater"}
- B L383: - {value: "thruster", label: "Thruster catbed heater"}

### `sim/configs/eosat1/i18n/fr/db.yaml`

- B L265: en: "Power line Propulsion (catbed heater + valve drivers; LAST in the shed order)"
- B L267: fr: "Ligne d'alimentation propulsion (réchauffeur du lit catalytique + commandes de vannes ; DERNIÈRE dans l'ordre de délestage)"
- T L909: - key: "tm:tcs.temp_thruster:description"
- T L910: en: "Thruster catalyst-bed temperature (propulsion arm interlock >= 180 C)"
- B L912: fr: "Température du lit catalytique du propulseur (verrouillage d'armement de la propulsion >= 180 C)"
- T L913: - key: "tm:tcs.htr_thruster:description"
- T L914: en: "Thruster catalyst-bed heater state (12 W, EPS prop line, S8 func 42)"
- B L916: fr: "État du réchauffeur du lit catalytique du propulseur (12 W, ligne prop. de l'EPS, S8 func 42)"
- T L925: - key: "tm:tcs.htr_duty_thruster:description"
- B L926: en: "Thruster catalyst-bed heater duty cycle (Phase D: real 12 W catbed heater)"
- B L928: fr: "Rapport cyclique du réchauffeur du lit catalytique du propulseur (Phase D : vrai réchauffeur de lit catalytique de 12 W)"
- B L986: en: "Tank/feed pressure (blowdown 22.00 -> 9.33 bar)"
- B L988: fr: "Pression réservoir/alimentation (mode blowdown 22.00 -> 9.33 bar)"
- B L1001: - key: "tm:prop.catbed_temp:description"
- T L1002: en: "Catalyst-bed temperature (mirror of tcs.temp_thruster 0x0409)"
- B L1004: fr: "Température du lit catalytique (copie de tcs.temp_thruster 0x0409)"
- B L1006: en: "Latch valve branch A: 0=closed, 1=open, 2=fault"
- B L1010: en: "Latch valve branch B: 0=closed, 1=open, 2=fault"
- T L1058: en: "Cumulative thruster on-time"
- T L1060: fr: "Temps de fonctionnement cumulé du propulseur"
- B L1066: en: "Bitmask of interlocks blocking arm: b0 catbed, b1 tank P, b2 propellant, b3 AOCS mode, b4 att err, b5 SoC, b6 phase, b7 eclipse, b8 valves, b9 in
- B L1068: fr: "Masque des verrouillages bloquant l'armement : b0 lit catalytique, b1 pression réservoir, b2 ergol, b3 mode AOCS, b4 erreur d'attitude, b5 SoC, b
- B L1070: en: "Propellant leak rate (0 nominal; the 0x0B01 delta monitor sees a leak first)"
- B L1072: fr: "Débit de fuite d'ergol (0 en nominal ; la surveillance de variation 0x0B01 détecte une fuite en premier)"
- B L1090: en: "Live propulsion power draw (valves while armed/firing + catbed heater) — the EPS prop line bills this"
- B L1092: fr: "Consommation instantanée de la propulsion (vannes en armé/tir + réchauffeur du lit catalytique) — la ligne prop. de l'EPS l'impute"
- B L1705: - key: "tm:prop.catbed_ready_eta:description"
- B L1706: en: "Time until catbed temperature reaches interlocks.catbed_min_c (subsystems/prop.yaml) at the current archive heat-up slope — PR3"
- B L1708: fr: "Temps avant que la température du lit catalytique atteigne interlocks.catbed_min_c (subsystems/prop.yaml) à la pente de chauffe archivée actuelle
- B L2070: en: "Arm the propulsion system (two-step: requires PROP_SET_BURN within 300 s and the arm code). Runs all interlocks — catbed >= 180 C, tank pressure 
- B L2072: fr: "Armer le système propulsif (en deux temps : exige PROP_SET_BURN dans les 300 s et le code d'armement). Exécute tous les verrouillages — lit catal
- B L2074: en: "ARMED -> SAFED; closes the flow-control valve, leaves latch valves"
- B L2106: en: "On-demand propulsion status report -> TM(8,2): state, tank pressure, propellant, catbed, dv remaining, inhibit mask, abort reason"
- B L2108: fr: "Rapport d'état de la propulsion à la demande -> TM(8,2) : état, pression réservoir, ergol, lit catalytique, dv restant, masque d'inhibition, rais
- B L2233: - key: "tc:HEATER_THRUSTER:description"
- T L2234: en: "Thruster heater on/off"
- T L2236: fr: "Réchauffeur du propulseur marche/arrêt"
- B L3233: - key: "tcarg:PROP_SET_LIMITS.catbed_max_c:description"
- B L3234: en: "Abort above this catbed temperature (default 350)"
- B L3236: fr: "Abandon au-dessus de cette température du lit catalytique (défaut 350)"
- B L3385: - key: "tcarg:HEATER_THRUSTER.on:description"
- T L3394: en: "0=battery, 1=obc, 2=thruster"
- T L3396: fr: "0=batterie, 1=OBC, 2=propulseur"
- T L3406: en: "0=battery, 1=obc, 2=thruster"
- T L3408: fr: "0=batterie, 1=OBC, 2=propulseur"
- T L3410: en: "0=battery, 1=obc, 2=thruster"
- T L3412: fr: "0=batterie, 1=OBC, 2=propulseur"
- B L4201: - key: "qc:PROP_CATBED_ON:label"
- B L4202: en: "Catbed Preheat ON"
- B L4205: - key: "qc:PROP_CATBED_OFF:label"
- B L4206: en: "Catbed Preheat OFF"
- B L4901: - key: "evt:PROP_CATBED_UNDERTEMP:description"
- B L4902: en: "Catalyst bed below minimum while armed/firing"
- B L4904: fr: "Lit catalytique sous le minimum en armé/tir"
- B L4905: - key: "evt:PROP_CATBED_OVERTEMP:description"
- B L4906: en: "Catalyst bed over temperature limit"
- B L4908: fr: "Lit catalytique au-delà de la limite de température"
- B L4910: en: "Latch valve fault (stuck) — CTG-028: isolate and bound remaining dv"
- B L4918: en: "Thrust below prediction (catbed poisoning / feed restriction)"
- B L4920: fr: "Poussée inférieure à la prévision (empoisonnement du lit catalytique / restriction d'alimentation)"
- B L5286: en: "PROP Catbed Temperature Band"
- B L5288: fr: "PROP bande de température du lit catalytique"
- B L5290: en: "Catalyst bed outside -20..300 C"
- B L5292: fr: "Lit catalytique hors de -20..300 C"
- B L5294: en: "PROP Catbed Overtemp"
- B L5296: fr: "PROP surchauffe du lit catalytique"
- B L5298: en: "Catalyst bed critically out of band (abort threshold)"
- B L5300: fr: "Lit catalytique hors bande de façon critique (seuil d'abandon)"
- B L5429: - key: "s19:prop_abort_on_catbed_overtemp:description"
- B L5430: en: "Catalyst bed over temperature -> abort the burn"
- B L5432: fr: "Surchauffe du lit catalytique -> abandonner la poussée"
- B L6082: en: "Prop line on, catbed preheat, set burn, arm, execute, disarm, power down"
- B L6084: fr: "Ligne prop. en marche, préchauffage du lit catalytique, chargement de la poussée, armement, exécution, désarmement, mise hors tension"
- B L8038: en: "Catbed Temp (arm interlock >= 180 C)"
- T L8102: en: "Cumulative Thruster On-Time"
- T L8104: fr: "Temps de fonctionnement cumulé du propulseur"
- B L8514: en: "HEATER_THRUSTER_ON"
- B L8516: fr: "HEATER_THRUSTER_ON"
- B L8558: en: "HEATER_THRUSTER_OFF"
- B L8560: fr: "HEATER_THRUSTER_OFF"
- B L8906: en: "A conjunction warning forces a debris-avoidance burn on a pass that runs\ninto eclipse entry, on a battery already degraded by a partial array\nf
- B L8908: fr: "Une alerte de conjonction impose une poussée d'évitement de débris lors d'un passage qui\ndéborde sur l'entrée en éclipse, avec une batterie déjà
- B L8914: en: "A micrometeoroid strike on a feed line causes a very slow propellant leak\n(2 mg/s) with a gradual onset over 10 minutes from T+600s. Nothing cro
- B L8916: fr: "L'impact d'un micrométéoroïde sur une ligne d'alimentation provoque une fuite d'ergol très lente\n(2 mg/s) qui s'installe progressivement sur 10 
- T L8918: en: "Propulsion Thruster Underperformance"
- T L8920: fr: "Sous-performance du propulseur"
- B L8922: en: "Catalyst-bed poisoning has degraded thrust to 55% of prediction. The\ndegradation is injected before the planned drag make-up burn, so the burn\n
- B L8924: fr: "L'empoisonnement du lit catalytique a réduit la poussée à 55 % de la prévision. La\ndégradation est injectée avant la poussée planifiée de compen
- B L8926: en: "Propulsion Latch Valve Stuck Open"
- B L8930: en: "During routine post-pass housekeeping, latch valve branch A fails stuck\nopen at T+300s and the flow-control valve seat begins to seep — a slow\n
- B L8932: fr: "Pendant la HK de routine après passage, la branche A des vannes à verrouillage se bloque\nouverte à T+300s et le siège de la vanne de régulation 
- B L9446: en: "Detect the slow pressure/mass downtrend across passes (0x0B01/0x0B02 trending; delta monitor + PROP_LEAK_DETECTED)"
- B L9448: fr: "Détecter la lente baisse de pression/masse d'un passage à l'autre (tendance de 0x0B01/0x0B02 ; surveillance delta + PROP_LEAK_DETECTED)"
- B L9466: en: "Re-plan a trim burn under NOM-004 with the measured performance factor; ticket catbed degradation"
- B L9468: fr: "Replanifier une poussée de correction selon NOM-004 avec le facteur de performance mesuré ; ouvrir une fiche pour la dégradation du lit catalytiq
- B L9470: en: "Detect the 0x0B01 pressure-rate (delta) alarm and PROP_VALVE_FAULT / PROP_LEAK_DETECTED events"
- B L9472: fr: "Détecter l'alarme de vitesse de variation de pression (delta) 0x0B01 et les événements PROP_VALVE_FAULT / PROP_LEAK_DETECTED"
- B L10014: en: "Re-opens a latch valve on a leaking system"
- B L10350: en: "Latch valve stuck open"
- B L10354: en: "Selected latch valve reads FAULT and cannot be closed; with a seeping FCV the module loses propellant. Emits PROP_VALVE_FAULT (0x080A)."
- B L10362: en: "Continuous propellant loss: tank mass (0x0B02) falls and blowdown pressure (0x0B01) decays faster than the burn plan predicts."
- B L10364: fr: "Perte continue d'ergol : la masse du réservoir (0x0B02) baisse et la pression en mode blowdown (0x0B01) décroît plus vite que ne le prévoit le pl
- B L10370: en: "Pressurant thermal runaway: tank pressure (0x0B01) is forced to 24 bar + 4 bar x magnitude, over the red limit."
- B L10372: fr: "Emballement thermique du pressurisant : la pression du réservoir (0x0B01) est forcée à 24 bar + 4 bar x amplitude, au-dessus de la limite rouge."
- T L10374: en: "Thruster underperformance"
- T L10376: fr: "Sous-performance du propulseur"
- B L10378: en: "Scales delivered thrust (catalyst bed degradation): the burn under-delivers dv. Emits PROP_UNDERPERFORMANCE (0x080C)."
- B L10380: fr: "Réduit la poussée fournie (dégradation du lit catalytique) : la poussée délivre moins de dv que prévu. Émet PROP_UNDERPERFORMANCE (0x080C)."
- B L10734: en: "Latch valve"
- B L11078: en: "8 — Propulsion (catbed htr + valves)"
- B L11080: fr: "8 — propulsion (réch. lit catalytique + vannes)"
- T L11161: - key: "failval:tcs.heater_failure.circuit.thruster:label"
- B L11162: en: "Thruster catbed heater"
- B L11164: fr: "Réchauffeur du lit catalytique du propulseur"
- T L11173: - key: "failval:tcs.heater_open_circuit.circuit.thruster:label"
- B L11174: en: "Thruster catbed heater"
- B L11176: fr: "Réchauffeur du lit catalytique du propulseur"
- T L11185: - key: "failval:tcs.heater_stuck_on.circuit.thruster:label"
- B L11186: en: "Thruster catbed heater"
- B L11188: fr: "Réchauffeur du lit catalytique du propulseur"

### `sim/configs/eosat1/i18n/fr/manual/01_eps.md`

- B L147: \| 8   \| `prop`         \| Propulsion (réchauffeur du lit catalytique + pilotes de vannes) \| Oui \| OFF \| `eps.pl_prop` 0x014A \| `eps.line_current_8` 0x0
- B L248: \| Propulsion         \| 12 W lit catalytique + 2 W vannes, lorsqu'elle est armée \| Ligne à OFF en dehors de la préparation des manœuvres \|

### `sim/configs/eosat1/i18n/fr/manual/03_tcs.md`

- B L16: (4 W) et lit catalytique du propulseur (12 W). La température de chaque équipement suit la puissance qu'il
- E L72: **Remarque :** EOSAT-1 comporte également un réchauffeur d'OBC et un réchauffeur de propulseur. Le réchauffeur d'OBC
- B L76: saison froide. Il dispose d'environ 7 K d'autorité (4 W sur le support de 0,6 W/K de la pile électronique). Le réchauffeur du lit catalytique du propu
- T L77: état 0x041B ; 12 W sur la ligne `prop`) préchauffe le propulseur avant une manœuvre.
- T L158: \| 0x0409   \| temp_thruster   \| °C     \| Température de la vanne du propulseur \|

### `sim/configs/eosat1/i18n/fr/manual/07_orbit_ops.md`

- B L197: EOSAT-1 embarque un module de propulsion 1U à monergol vert en mode blowdown (0,400 kg de LMP-103S, delta-V total d'environ 67 m/s ;
- T L219: 1. **Capacité de correction d'orbite limitée :** un propulseur unique permet de compenser la traînée et d'effectuer la

### `sim/configs/eosat1/i18n/fr/manual/commissioning_walkthrough_changelog.md`

- T L15: - ~~Références aux propulseurs sur l'écran TCS~~ — supprimées de `index.html`, `displays.yaml`, `tcs.yaml` et `hk_structures.yaml`

### `sim/configs/eosat1/i18n/fr/procedures/commissioning/tcs_verification.md`

- B L10: « batterie », func 42 HEATER_THRUSTER étiquetée « OBC ») ; les fonctions correspondent désormais aux
- B L83: **TC:** `HEATER_OBC(on=1)` (Service 8, Subtype 1, func_id 41) — le circuit OBC (func 41, et non 42 — 42 est le réchauffeur du lit catalytique du PROPU
- T L97: **Note:** Révision 2.2 (2026-11-06) : cette étape lisait 0x0410 et 0x0411, qui sont `tcs.htr_duty_thruster` et `tcs.htr_total_power`, et non des seuil
- T L117: circuits — 0 batterie, 1 obc, 2 propulseur. Envisager un ajustement d'attitude pour

### `sim/configs/eosat1/i18n/fr/procedures/contingency/propulsion_anomaly.md`

- T L13: pas de « réparer le propulseur », mais de « savoir exactement quelle capacité de CAM subsiste
- B L23: - alarme S12 sur `prop.tank_pressure` (0x0B01) — plage absolue ou surveillance DELTA
- B L35: `prop.tank_pressure` (0x0B01) + tendance, `prop.propellant_mass` (0x0B02),
- B L36: `prop.tank_temp` (0x0B04), `prop.catbed_temp` (0x0B05), états des vannes
- B L37: (0x0B06/0x0B07/0x0B08), `prop.abort_reason` (0x0B14). Il n'y a pas de capteur
- B L39: réservoir, donc comparer 0x0B01 aux valeurs consignées lors des passages précédents,
- B L47: **Verify:** `prop.latch_a_state` (0x0B06) = 0 et `prop.latch_b_state`
- B L48: (0x0B07) = 0. Une branche qui indique 2 (défaut) ne s'est PAS fermée — elle est bloquée :
- B L51: **Verify:** la tendance de la pression réservoir 0x0B01 sur ce passage et les suivants
- B L72: dV borné. Une sous-performance (0x080C) avec une pression nominale indique une dégradation du lit catalytique

### `sim/configs/eosat1/i18n/fr/procedures/contingency/solar_array_degradation.md`

- B L78: **Note:** Le réchauffeur du lit catalytique du propulseur est `HEATER_THRUSTER` (func 42, argument
- B L82: **TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1, func_id 42) — réchauffeur du lit catalytique sur OFF

### `sim/configs/eosat1/i18n/fr/procedures/contingency/tc_rejection.md`

- B L31: \| S1.8 \| exécution \| 0x0005 invalide dans le mode courant, 0x0007 non autorisée dans l'état courant, et les familles par sous-système : 0x0021-0x0028 

### `sim/configs/eosat1/i18n/fr/procedures/contingency/thermal_exceedance.md`

- B L59: **Verify:** `eps.power_cons` (0x0106) augmente de la consommation attendue du réchauffeur (8 / 4 / 12 W : batterie / OBC / lit catalytique du propulse
- T L105: **TC:** `HEATER_SET_SETPOINT(circuit=<0 battery \| 1 obc \| 2 thruster>, on_temp=<current +5 C>, off_temp=<on_temp +5 C>)` (Service 8, Subtype 1, func_i
- T L138: 1 OBC, 2 propulseur. Les octets de codage du circuit batterie sont `2D 00`.

### `sim/configs/eosat1/i18n/fr/procedures/emergency/.i18n/emergency_safe_mode.md.json`

- T L86: "id": "emg-001-emergency-safe-mode/orbit-by-orbit-recovery-timeline/recovery-orbit-r-3-restore-thruster-heater-and-full-thermal-soc-50-required",

### `sim/configs/eosat1/i18n/fr/procedures/emergency/emergency_safe_mode.md`

- B L63: **TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1, func_id 42) --- réchauffeur du propulseur OFF.
- T L168: ### Orbite de rétablissement R+3 --- Rétablir le réchauffeur du propulseur et le contrôle thermique complet (SoC > 50 % requis)
- B L170: **Note:** Le réchauffeur du lit catalytique (propulseur) est sur OFF en opérations nominales, et sa
- B L174: **TC:** `EPS_POWER_ON(line_index=8)` (Service 8, Subtype 1, func_id 19) --- d'abord la ligne `prop` ; HEATER_THRUSTER est refusé tant qu'elle est hors
- B L176: **TC:** `HEATER_THRUSTER(on=1)` (Service 8, Subtype 1, func_id 42) --- rétablir le réchauffeur du propulseur.
- T L206: \| Thermique complet \| R+3 rétablissement \| > 50 % \| ~9,5 h \| Réchauffeur du propulseur ON (seulement si une manœuvre est prévue) \|

### `sim/configs/eosat1/i18n/fr/procedures/emergency/loss_of_attitude.md`

- T L102: - Si l'attitude oscille en COARSE_SUN : rechercher un propulseur bloqué ou une roue déséquilibrée. Revenir en DETUMBLE, analyser les données des capte

### `sim/configs/eosat1/i18n/fr/procedures/emergency/obc_reboot.md`

- B L68: **Note:** Était `FUNC_PERFORM func_id=42`. La fonction S8 42 est `HEATER_THRUSTER` — l'étape
- B L69: « redémarrer l'OBC » de la fiche d'urgence OBC REBOOT aurait basculé le réchauffeur du lit catalytique
- T L70: du propulseur et laissé l'OBC en fonctionnement.

### `sim/configs/eosat1/i18n/fr/procedures/emergency/thermal_runaway.md`

- T L26: \| tcs.temp_thruster \| 0x0409 \| À surveiller si le réchauffeur du propulseur est en cause \|
- T L29: \| tcs.htr_thruster \| 0x041B \| État du réchauffeur \|
- B L45: \| HEATER_THRUSTER \| 8 \| 1 \| 42 \| Réchauffeur du propulseur marche/arrêt \|
- T L57: circuit 1) et propulseur (circuit 2) sont données en remarques à côté de chaque
- T L69: - `tcs.temp_thruster` (0x0409) — si elle monte avec `tcs.htr_thruster` (0x041B) = 1
- B L76: (8 W), OBC ON -10 °C / OFF -5 °C (4 W), lit catalytique du propulseur ON +190 °C / OFF +230 °C
- B L91: Réchauffeur du propulseur : `HEATER_THRUSTER(on=0)` (func_id 42).
- T L105: **Note:** OBC = circuit 1, propulseur = circuit 2.
- T L115: **Note:** Le réchauffeur OBC est sur la ligne 6. Le réchauffeur du propulseur n'a pas de ligne commutable
- T L116: dédiée ; si c'est la zone du propulseur qui est concernée, cette étape n'est pas disponible et
- T L140: - température du propulseur : doit se stabiliser puis baisser
- T L150: OBC < 50 °C, propulseur dans les limites —, évaluer si le réchauffeur peut être rétabli.
- T L182: - Propulseur : > limite de conception — risque de problèmes d'ergol s'il y en a.

### `sim/configs/eosat1/i18n/fr/procedures/emergency/total_power_failure.md`

- B L63: **TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1, func_id 42) --- réchauffeur du propulseur OFF.
- T L152: \| 40--60 % \| Rétablir l'AOCS en mode complet, activer le réchauffeur du propulseur \| T+14 à T+20 heures \|

### `sim/configs/eosat1/i18n/fr/procedures/leop/solar_array_verification.md`

- B L97: - Si `eps.bat_soc` chute rapidement (> 2 % par minute) : réduire la charge du satellite. Ne pas compter sur le réchauffeur du lit catalytique du propu

### `sim/configs/eosat1/i18n/fr/procedures/nominal/.i18n/orbit_manoeuvre_execution.md.json`

- B L31: "id": "nom-013-orbit-maintenance-manoeuvre-execution/procedure-steps/step-1-power-and-catbed-preheat-t-25-min",

### `sim/configs/eosat1/i18n/fr/procedures/nominal/eol_disposal.md`

- E L9: Abaisser le périgée avec le propulseur existant afin qu'EOSAT-1 rentre dans l'atmosphère en moins de
- B L27: \| Propergol \| ~0,21 kg sur les 0,400 kg chargés \|
- B L42: verrouillée, pression du réservoir 6,0-24,0 bar (`prop.tank_pressure` 0x0B01)
- B L65: **Verify:** `prop.tank_pressure` (0x0B01) dans l'intervalle [6.0, 24.0] sous 20s
- B L73: **TC:** `PROP_SET_LIMITS(att_err_max_deg=2.0, p_min_bar=4.0, catbed_max_c=350.0, t_burn_max_s=600.0)` (Service 8, Subtype 1, func_id 115) --- le chien
- B L75: de poussée change ; les limites d'interruption sur l'attitude, la pression et le lit catalytique gardent leurs
- B L80: **TC:** `HEATER_THRUSTER(on=1)` (Service 8, Subtype 1) func_id = 42 --- préchauffage du lit catalytique, 12 W
- B L83: **Verify:** `prop.latch_a_state` (0x0B06) = 1 sous 10s
- T L84: **TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (à la demande : aucun SID HK ne le transporte)
- T L85: **Verify:** `tcs.temp_thruster` (0x0409) >= 180 sous 1500s
- B L86: **GO/NO-GO:** Lit catalytique chaud et circuit de propergol ouvert
- T L93: **Note:** Le lacet de 180 deg retourne la face -X du propulseur afin que l'axe de poussée +X
- B L110: **Note:** Laisser le réchauffeur du lit catalytique allumé entre des poussées sur des orbites consécutives. Après
- B L137: **TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- réchauffeur du lit catalytique coupé

### `sim/configs/eosat1/i18n/fr/procedures/nominal/orbit_manoeuvre_execution.md`

- B L10: NOM-004) : préchauffage du lit catalytique, armement, poussée, surveillance en direct avec critères d'interruption,
- B L31: ### Étape 1 --- Alimentation et préchauffage du lit catalytique (T-25 min)
- B L34: **TC:** `HEATER_THRUSTER(on=1)` (Service 8, Subtype 1) func_id = 42 --- préchauffage du lit catalytique, 12 W
- T L35: **TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (à la demande : aucun SID HK ne le transporte)
- T L36: **TC:** `GET_PARAM(param_id=0x041B)` (Service 20, Subtype 1) — `tcs.htr_thruster` (à la demande : aucun SID HK ne le transporte)
- T L37: **Verify:** `tcs.htr_thruster` (0x041B) = 1 ; `tcs.temp_thruster` (0x0409)
- T L56: **TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (à la demande : aucun SID HK ne le transporte)
- T L57: **Verify:** `tcs.temp_thruster` (0x0409) >= 180 ; `prop.arm_inhibit_mask`
- B L78: de la prévision ; pression du réservoir chutant plus vite qu'en régime de détente (blowdown) ; toute rétrogradation de mode AOCS.
- T L95: de plus de 5 % signale un propulseur sous-performant : replanifier une poussée de correction selon NOM-004 et
- B L96: ouvrir une fiche (dégradation possible du lit catalytique — voir CTG-028).
- B L100: **TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- réchauffeur du lit catalytique coupé

### `sim/configs/eosat1/i18n/fr/procedures/nominal/orbit_manoeuvre_planning.md`

- B L26: - [ ] Pression du réservoir dans la plage : `prop.tank_pressure` (0x0B01) 6.0-24.0 bar
- B L31: - [ ] SoC de la batterie > 55 % : `eps.bat_soc` (0x0101) — le préchauffage du lit catalytique coûte
- B L49: **Verify:** `prop.state` (0x0B00) = 0, `prop.tank_pressure` (0x0B01) dans la plage,
- B L52: conforme au motif attendu (lit catalytique froid + aucune poussée chargée est normal à ce stade).
- B L53: **GO/NO-GO:** Toute panne de vanne à verrouillage (0x0B06/0x0B07 = 2) ou pression
- B L70: et après la fin du préchauffage du lit catalytique — programmer HEATER_THRUSTER ON à

### `sim/configs/eosat1/instructor/expected_symptoms.yaml`

- B L221: - {s12: 0x0B01}

### `sim/configs/eosat1/manual/01_eps.md`

- B L147: \| 8   \| `prop`         \| Propulsion (catbed heater + valve drivers) \| Yes    \| OFF              \| `eps.pl_prop` 0x014A \| `eps.line_current_8` 0x014B \|
- B L248: \| Propulsion         \| 12 W catbed + 2 W valves, when armed \| Line OFF outside manoeuvre preparation \|

### `sim/configs/eosat1/manual/02_aocs.md`

- T L17: green-monopropellant propulsion module (S8 funcs 108–118), with the AOCS holding the burn attitude.

### `sim/configs/eosat1/manual/03_tcs.md`

- B L16: (4 W) and thruster catalyst bed (12 W). Every unit's temperature follows the power it
- E L72: **Note:** EOSAT-1 also carries an OBC heater and a thruster heater. The OBC heater
- B L76: survival. It has about 7 K of authority (4 W across the stack's 0.6 W/K mount). The thruster catalyst-bed heater (`HEATER_THRUSTER`, S8 func 42;
- T L77: status 0x041B; 12 W from the `prop` line) preheats the thruster before a manoeuvre.
- T L158: \| 0x0409   \| temp_thruster   \| deg C  \| Thruster valve temperature           \|

### `sim/configs/eosat1/manual/07_orbit_ops.md`

- B L197: EOSAT-1 carries a 1U green-monopropellant blowdown module (0.400 kg LMP-103S, ~67 m/s total delta-V;
- B L214: of the delta-V budget (64.1 m/s required against 66.9 m/s), so at least 38 m/s must stay in
- T L219: 1. **Limited Orbit Correction Capability:** A single thruster supports drag make-up and the

### `sim/configs/eosat1/manual/09_command_reference.md`

- B L131: \| `HEATER_THRUSTER` \| S8.1 \| 42 (0x2A) \| 2 \| on \| nominal \|
- B L204: \| `PROP_SET_LIMITS` \| S8.1 \| 115 (0x73) \| 17 \| att_err_max_deg, p_min_bar, catbed_max_c, t_burn_max_s \| nominal \|
- B L1151: #### HEATER_THRUSTER
- T L1155: Thruster heater on/off
- T L1191: - `circuit` — 0=battery, 1=obc, 2=thruster
- T L1207: - `circuit` — 0=battery, 1=obc, 2=thruster
- T L1222: - `circuit` — 0=battery, 1=obc, 2=thruster
- B L1863: Arm the propulsion system (two-step: requires PROP_SET_BURN within 300 s and the arm code). Runs all interlocks — catbed >= 180 C, tank pressure band,
- B L1877: ARMED -> SAFED; closes the flow-control valve, leaves latch valves
- B L1939: **S8.1** · func_id **113** (0x71) · 2 data byte(s) · position `propulsion` · readback prop.latch_a_state (0x0B06)
- B L1961: **S8.1** · func_id **114** (0x72) · 2 data byte(s) · position `propulsion` · readback prop.latch_a_state (0x0B06)
- B L1991: \| `catbed_max_c` \| float32 \| 9 \| degC \| raw = eng \| 200.0 … 500.0 \| 350.0 \|
- B L1996: - `catbed_max_c` — Abort above this catbed temperature (default 350)
- B L1999: Example: `73 40 00 00 00 40 80 00 00 43 AF 00 00 43 96 00 00`  (att_err_max_deg=2.0, p_min_bar=4.0, catbed_max_c=350.0, t_burn_max_s=300.0)
- B L2040: On-demand propulsion status report -> TM(8,2): state, tank pressure, propellant, catbed, dv remaining, inhibit mask, abort reason
- B L3670: \| PROPULSION \| Catbed Preheat ON \| `HEATER_THRUSTER` \| on=1 \| `2A 01` \|
- B L3671: \| PROPULSION \| Catbed Preheat OFF \| `HEATER_THRUSTER` \| on=0 \| `2A 00` \|

### `sim/configs/eosat1/manual/commissioning_walkthrough_changelog.md`

- T L15: - ~~Thruster references on TCS screen~~ — removed from `index.html`, `displays.yaml`, `tcs.yaml`, and `hk_structures.yaml`

### `sim/configs/eosat1/mcs/alarm_procedures.yaml`

- B L89: 0x0B01: CTG-028   # tank_pressure    → Propulsion Anomaly
- B L91: 0x0B05: CTG-028

### `sim/configs/eosat1/mcs/displays.yaml`

- B L666: limits_ref: "0x0B01"
- B L677: parameter: prop.catbed_temp
- B L678: label: "Catbed Temp (arm interlock >= 180 C)"
- B L681: limits_ref: "0x0B05"
- T L745: label: "Cumulative Thruster On-Time"

### `sim/configs/eosat1/mcs/limits.yaml`

- B L154: - { param_id: 0x0B01, yellow_low: 6.0, yellow_high: 24.0, red_low: 4.0, red_high: 26.0, check_interval_s: 4 }
- B L156: - { param_id: 0x0B05, yellow_low: -20.0, yellow_high: 300.0, red_low: -30.0, red_high: 350.0, check_interval_s: 8 }

### `sim/configs/eosat1/mcs/positions.yaml`

- B L130: # Prop funcs 108-118 + HEATER_THRUSTER 42 (catbed preheat)
- B L137: # visible too because the catbed heater (func 42) is a TCS circuit and the

### `sim/configs/eosat1/mcs/role_analysis/eps_tcs_role.md`

- B L71: \| HEATER_THRUSTER \| 32 \| Thruster heater on/off \|
- T L119: \| tcs.temp_thruster \| 0x0409 \| C \| Thruster temperature \|
- T L125: \| tcs.htr_duty_thruster \| 0x0410 \| % \| Thruster heater duty cycle \|

### `sim/configs/eosat1/mcs/role_analysis/propulsion_role.md`

- T L6: **Allowed Subsystems:** prop, tcs (the catalyst-bed heater is TCS circuit 2)
- B L8: **Allowed func_ids:** 42 (HEATER_THRUSTER), 108-118 (PROP_*)
- B L19: EOSAT-1 carries a 1U green-monopropellant blowdown module (LMP-103S/ADN): one thruster on
- B L20: the -X face thrusting along +X body, 0.400 kg of propellant, 22.0 -> 9.33 bar blowdown,
- B L21: 0.33 -> 0.14 N, Isp 220 -> 196 s, about 66.9 m/s of total delta-V.
- B L35: \| **Required vs capability** \| **64.1 vs 66.9** \| +4.4 % (+2.6 % against the 65.8 m/s blowdown-integrated capability) \|
- B L87: \| PROP_SET_LIMITS \| 115 \| Reconfigure on-board burn-abort thresholds \| att_err_max_deg, p_min_bar, catbed_max_c, t_burn_max_s \|
- B L96: \| HEATER_THRUSTER \| 42 \| Catalyst-bed preheat, 12 W, about 20 min before arming (TCS circuit 2) \|
- B L116: \| Catalyst bed `tcs.temp_thruster` (0x0409) \| >= 180 C \|
- T L125: The thruster fires along +X body, which is prograde in the nominal nadir attitude. A
- B L134: \| prop.tank_pressure \| 0x0B01 \| bar \|
- B L138: \| prop.catbed_temp \| 0x0B05 \| C \|
- B L139: \| prop.latch_a_state / latch_b_state \| 0x0B06 / 0x0B07 \| Latch valves \|
- B L140: \| prop.fcv_state \| 0x0B08 \| Flow-control valve \|
- B L161: \| prop.catbed_temp \| -20.0 -- 300.0 C \| -30.0 -- 350.0 C \|
- B L169: **Tank & Valves:** tank pressure, propellant, tank and catbed temperatures, thrust and Isp
- T L173: **dV Budget:** lifetime dV used and remaining (CAM reserve), burn count, thruster on-time,
- B L181: \| Manoeuvre execution (NOM-013) \| aocs, eps_tcs, flight_director \| aocs holds the burn attitude (yaw for retrograde); eps_tcs confirms SoC >= 45 % and
- B L183: \| Propulsion anomaly (CTG-028) \| fdir_systems, flight_director \| Isolate the latch valves, bound the remaining dV, raise the ticket \|
- B L191: \| prop_abort_on_low_tank_pressure (8002) \| `prop.tank_pressure` (0x0B01) out of band \| PROP_ABORT \|
- B L192: \| prop_abort_on_catbed_overtemp (8003) \| event 0x0809 PROP_CATBED_OVERTEMP \| PROP_ABORT \|
- B L201: - **Arming:** catbed >= 180 C, tank pressure in band, `prop.arm_inhibit_mask` (0x0B15) clear,
- B L206: system back to SAFED, catbed heater off.

### `sim/configs/eosat1/mcs/runner_step_map.yaml`

- B L90: - s4      # 7  HEATER_THRUSTER_ON (catbed preheat)
- B L100: - s4      # 17 wait prop.catbed_temp >= 180
- B L111: - s5      # 28 HEATER_THRUSTER_OFF
- T L117: en: "Runner: waited for the burn to end, then disarmed, closed the isolation valves and switched the thruster heater off (NOM-013 territory)."
- T L118: fr: "Exécuteur : attente de la fin de la poussée, puis désarmement, fermeture des vannes d'isolement et arrêt du réchauffeur du propulseur (relève de 

### `sim/configs/eosat1/monitoring/s12_definitions.yaml`

- T L270: # battery 8 + OBC 4 (no thruster heater then); Phase D adds the real 12 W
- B L271: # thruster catbed heater, so installed heater power is 24 W -> 24.5 limit.
- B L371: - param_id: 0x0B01  # prop.tank_pressure
- B L379: - param_id: 0x0B01  # prop.tank_pressure (alarm band)
- B L389: - param_id: 0x0B01  # prop.tank_pressure (rate)
- B L397: - param_id: 0x0B05  # prop.catbed_temp
- B L398: name: "PROP Catbed Temperature Band"
- B L403: description: "Catalyst bed outside -20..300 C"
- B L405: - param_id: 0x0B05  # prop.catbed_temp (alarm)
- B L406: name: "PROP Catbed Overtemp"
- B L411: description: "Catalyst bed critically out of band (abort threshold)"

### `sim/configs/eosat1/monitoring/s19_rules.yaml`

- B L216: action_func_id: 61   # S8 func 61: OBC_DIAGNOSTIC — a health report, no state change (2026-11-28; was 42 = HEATER_THRUSTER, misrouted). Allowed in the
- B L351: kind: param          # S12 monitors on 0x0B01 prop.tank_pressure
- B L352: id: 0x0B01
- B L357: - name: prop_abort_on_catbed_overtemp
- B L360: kind: event          # 0x0809 PROP_CATBED_OVERTEMP
- B L363: description: "Catalyst bed over temperature -> abort the burn"

### `sim/configs/eosat1/obcp/04_orbit_manoeuvre.yaml`

- B L4: # catbed (12 W for 20 min), load a 0.85 m/s prograde drag-make-up burn,
- B L10: # If any interlock fails (catbed cold, attitude, SoC, eclipse) PROP_ARM is
- T L12: # on-board sequence never fires an unarmed thruster.
- B L16: description: "Prop line on, catbed preheat, set burn, arm, execute, disarm, power down"
- B L23: - delay_s: 2          # HEATER_THRUSTER ON (catbed preheat)
- B L48: - delay_s: 5          # HEATER_THRUSTER OFF

### `sim/configs/eosat1/planning/activity_types.yaml`

- B L787: # dominated by the catbed preheat (12 W x ~20 min via HEATER_THRUSTER 42);
- B L794: # 1200 s of preheat + a 600 s catbed `wait_for` + a 120 s burn dwell is
- B L796: # SimulationEngine: 2620 s with the equality-comparison catbed wait,
- B L798: duration_s: 2100          # 1200 s catbed preheat + settle + burn + margin
- B L801: power_w: 14               # 12 W catbed heater + 2 W valve drivers
- B L816: #  (a) NO LATCH VALVE. PROP_ARM refuses with INH_VALVES (0x0B09) unless
- B L826: #  (c) EQUALITY ON A TEMPERATURE. `wait_for prop.catbed_temp == 180` on
- B L858: params: [1]            # HEATER_THRUSTER ON — catbed preheat
- B L859: description: "HEATER_THRUSTER_ON"
- B L860: # 1200 s of catbed preheat, watched with PROP_GET_STATUS (func 118 ->
- B L861: # TM(8,2): state, tank P, propellant, catbed, dv remaining and the ARM
- B L887: parameter: prop.catbed_temp
- B L948: description: "HEATER_THRUSTER_OFF"
- B L949: # 5+10+5+1200+120 = 1340 s of explicit dwell, and the catbed `wait_for`
- B L956: catbed_preheat_s: 1200
- B L959: # ARM interlock refuses in eclipse (INH_ECLIPSE 0x0B08) and the AOCS
- T L964: # instead of discovering as an S1.8 at the thruster.

### `sim/configs/eosat1/procedures/commissioning/tcs_verification.md`

- B L10: "battery", func 42 HEATER_THRUSTER labelled "OBC"); the funcs now match the
- B L84: **TC:** `HEATER_OBC(on=1)` (Service 8, Subtype 1, func_id 41) — the OBC circuit (func 41, not 42 — 42 is the THRUSTER catbed heater and stays untouche
- T L98: **Note:** Revision 2.2 (2026-11-06): this step used to read 0x0410 and 0x0411, which are `tcs.htr_duty_thruster` and `tcs.htr_total_power`, not thresh
- T L118: circuits only — 0 battery, 1 obc, 2 thruster. Consider an attitude adjustment to

### `sim/configs/eosat1/procedures/contingency/propulsion_anomaly.md`

- T L13: not "fix the thruster", it is "know exactly how much CAM capability remains
- B L23: - S12 alarm on `prop.tank_pressure` (0x0B01) — absolute band or the DELTA
- B L35: `prop.tank_pressure` (0x0B01) + trend, `prop.propellant_mass` (0x0B02),
- B L36: `prop.tank_temp` (0x0B04), `prop.catbed_temp` (0x0B05), valve states
- B L37: (0x0B06/0x0B07/0x0B08), `prop.abort_reason` (0x0B14). There is no leak-rate
- B L38: sensor on board: a leak is seen as a tank-pressure trend, so compare 0x0B01
- B L47: **Verify:** `prop.latch_a_state` (0x0B06) = 0 and `prop.latch_b_state`
- B L48: (0x0B07) = 0. A branch reporting 2 (fault) did NOT close — it is stuck:
- B L51: **Verify:** the 0x0B01 tank-pressure trend over this pass and the next ones
- B L52: after isolation, at a comparable tank temperature (0x0B04) — a continuing fall means the leak is upstream of the latch valves (tank side):
- B L71: bounded dV. Underperformance (0x080C) with nominal pressure indicates catbed

### `sim/configs/eosat1/procedures/contingency/solar_array_degradation.md`

- B L78: **Note:** The thruster catbed heater is `HEATER_THRUSTER` (func 42, argument
- B L82: **TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1, func_id 42) — catbed heater off

### `sim/configs/eosat1/procedures/contingency/tc_rejection.md`

- B L31: \| S1.8 \| execution \| 0x0005 invalid in the current mode, 0x0007 not permitted in the current state, and the subsystem families: 0x0021-0x0028 payload,

### `sim/configs/eosat1/procedures/contingency/thermal_exceedance.md`

- B L59: **Verify:** `eps.power_cons` (0x0106) increases by expected heater draw (8 / 4 / 12 W: battery / OBC / thruster catbed)
- T L104: **TC:** `HEATER_SET_SETPOINT(circuit=<0 battery \| 1 obc \| 2 thruster>, on_temp=<current +5 C>, off_temp=<on_temp +5 C>)` (Service 8, Subtype 1, func_i
- T L137: 1 obc, 2 thruster. Wire bytes for the battery circuit are `2D 00`.

### `sim/configs/eosat1/procedures/emergency/emergency_safe_mode.md`

- B L63: **TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1, func_id 42) --- thruster heater OFF.
- T L168: ### Recovery Orbit R+3 --- Restore Thruster Heater and Full Thermal (SoC > 50% Required)
- T L170: **Note:** The catalyst-bed (thruster) heater is OFF in nominal operations and
- B L174: **TC:** `EPS_POWER_ON(line_index=8)` (Service 8, Subtype 1, func_id 19) --- the `prop` line first; HEATER_THRUSTER is refused while it is dark
- B L176: **TC:** `HEATER_THRUSTER(on=1)` (Service 8, Subtype 1, func_id 42) --- restore thruster heater.
- T L206: \| Full thermal \| R+3 recovery \| > 50% \| ~9.5h \| Thruster heater ON (only if a manoeuvre is planned) \|

### `sim/configs/eosat1/procedures/emergency/loss_of_attitude.md`

- T L102: - If attitude oscillating in COARSE_SUN: check for stuck thruster or unbalanced wheel. Revert to DETUMBLE, investigate sensor data.

### `sim/configs/eosat1/procedures/emergency/obc_reboot.md`

- B L68: **Note:** Was `FUNC_PERFORM func_id=42`. S8 func 42 is `HEATER_THRUSTER` — the
- B L70: thruster catbed heater and left the OBC running.

### `sim/configs/eosat1/procedures/emergency/thermal_runaway.md`

- T L26: \| tcs.temp_thruster \| 0x0409 \| Monitor if thruster heater affected \|
- T L29: \| tcs.htr_thruster \| 0x041B \| Heater status \|
- B L45: \| HEATER_THRUSTER \| 8 \| 1 \| 42 \| Thruster heater on/off \|
- T L57: circuit 1) and thruster (circuit 2) variants are given as notes beside each
- T L69: - `tcs.temp_thruster` (0x0409) — if rising with `tcs.htr_thruster` (0x041B) = 1
- B L76: (8 W), OBC ON -10 C / OFF -5 C (4 W), thruster catbed ON +190 C / OFF +230 C
- B L91: Thruster heater: `HEATER_THRUSTER(on=0)` (func_id 42).
- T L105: **Note:** OBC = circuit 1, thruster = circuit 2.
- T L115: **Note:** OBC heater is line 6. The thruster heater has no dedicated switchable
- T L116: line; if the thruster zone is the affected one, this step is not available and
- T L140: - Thruster temperature: Should stabilize and then decrease
- T L151: OBC < 50 C, thruster within limits — assess whether the heater can be restored.
- T L183: - Thruster: > design limit — risk of propellant issues if present.

### `sim/configs/eosat1/procedures/emergency/total_power_failure.md`

- B L63: **TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1, func_id 42) --- thruster heater OFF.
- T L152: \| 40--60% \| Restore AOCS to full mode, enable thruster heater \| T+14 to T+20 hours \|

### `sim/configs/eosat1/procedures/leop/solar_array_verification.md`

- B L97: - If `eps.bat_soc` dropping rapidly (> 2% per minute): Reduce spacecraft load. Do not count on the thruster catbed heater: it is already OFF in LEOP (

### `sim/configs/eosat1/procedures/nominal/eol_disposal.md`

- E L9: Lower the perigee with the existing thruster so that EOSAT-1 re-enters within
- B L27: \| Propellant \| ~0.21 kg of the 0.400 kg load \|
- B L42: inhibit, tank pressure 6.0-24.0 bar (`prop.tank_pressure` 0x0B01)
- B L65: **Verify:** `prop.tank_pressure` (0x0B01) in range [6.0, 24.0] within 20s
- B L73: **TC:** `PROP_SET_LIMITS(att_err_max_deg=2.0, p_min_bar=4.0, catbed_max_c=350.0, t_burn_max_s=600.0)` (Service 8, Subtype 1, func_id 115) --- default 
- B L75: watchdog changes; the attitude, pressure and catbed abort limits keep their
- B L80: **TC:** `HEATER_THRUSTER(on=1)` (Service 8, Subtype 1) func_id = 42 --- catbed preheat, 12 W
- B L83: **Verify:** `prop.latch_a_state` (0x0B06) = 1 within 10s
- T L84: **TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (on-demand: no HK SID carries it)
- T L85: **Verify:** `tcs.temp_thruster` (0x0409) >= 180 within 1500s
- B L86: **GO/NO-GO:** Catbed hot and propellant path open
- T L93: **Note:** The 180 deg yaw turns the -X thruster face so that the +X thrust
- B L110: **Note:** Keep the catbed heater on between burns on consecutive orbits. After
- B L137: **TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- catbed heater off

### `sim/configs/eosat1/procedures/nominal/orbit_manoeuvre_execution.md`

- B L10: NOM-004): catbed preheat, arming, burn, live monitoring with abort criteria,
- B L31: ### Step 1 --- Power and Catbed Preheat (T-25 min)
- B L34: **TC:** `HEATER_THRUSTER(on=1)` (Service 8, Subtype 1) func_id = 42 --- catbed preheat, 12 W
- T L35: **TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (on-demand: no HK SID carries it)
- T L36: **TC:** `GET_PARAM(param_id=0x041B)` (Service 20, Subtype 1) — `tcs.htr_thruster` (on-demand: no HK SID carries it)
- T L37: **Verify:** `tcs.htr_thruster` (0x041B) = 1; `tcs.temp_thruster` (0x0409)
- T L56: **TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (on-demand: no HK SID carries it)
- T L57: **Verify:** `tcs.temp_thruster` (0x0409) >= 180; `prop.arm_inhibit_mask`
- B L78: of prediction; tank pressure falling faster than blowdown; any AOCS mode drop.
- T L95: by > 5 % = underperforming thruster: re-plan a trim burn under NOM-004 and
- B L96: raise a ticket (possible catbed degradation — see CTG-028).
- B L100: **TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- catbed heater off

### `sim/configs/eosat1/procedures/nominal/orbit_manoeuvre_planning.md`

- E L15: EOSAT-1's propulsion is a minimal 1U green-monopropellant module sized for
- B L27: - [ ] Tank pressure in band: `prop.tank_pressure` (0x0B01) 6.0-24.0 bar
- B L32: - [ ] Battery SoC > 55 %: `eps.bat_soc` (0x0101) — the catbed preheat costs
- B L50: **Verify:** `prop.state` (0x0B00) = 0, `prop.tank_pressure` (0x0B01) in band,
- B L53: expected pattern (catbed cold + no burn loaded is normal at this point).
- B L54: **GO/NO-GO:** Any latch-valve fault (0x0B06/0x0B07 = 2) or pressure
- B L71: and after the catbed preheat completes — schedule HEATER_THRUSTER ON at

### `sim/configs/eosat1/scenarios/prop_burn_eclipse_power.yaml`

- B L7: fault. A manoeuvre is a POWER activity: the catbed preheat is 12 W for 20

### `sim/configs/eosat1/scenarios/prop_slow_leak.yaml`

- B L10: The exercise rewards the operator who plots 0x0B01 and 0x0B02 across
- B L29: description: "Detect the slow pressure/mass downtrend across passes (0x0B01/0x0B02 trending; delta monitor + PROP_LEAK_DETECTED)"

### `sim/configs/eosat1/scenarios/prop_underperformance.yaml`

- T L1: name: "Propulsion Thruster Underperformance"
- T L5: Catalyst-bed poisoning has degraded thrust to 55% of prediction. The
- B L10: live thrust estimate (0x0B09) sitting far below the blowdown prediction
- B L33: description: "Re-plan a trim burn under NOM-004 with the measured performance factor; ticket catbed degradation"

### `sim/configs/eosat1/scenarios/prop_valve_stuck_open.yaml`

- B L1: name: "Propulsion Latch Valve Stuck Open"
- B L5: During routine post-pass housekeeping, latch valve branch A fails stuck
- B L9: prop.tank_pressure (0x0B01) is what makes the loss visible. The crew must
- B L26: description: "Detect the 0x0B01 pressure-rate (delta) alarm and PROP_VALVE_FAULT / PROP_LEAK_DETECTED events"
- B L42: reason: "Re-opens a latch valve on a leaking system"

### `sim/configs/eosat1/simulation.yaml`

- B L115: # Phase D: fallback rating for the propulsion line (catbed 12 + valves 2).
- B L117: # 0x0B1B (0 W quiescent, 2 W armed/firing, +12 W while the catbed heater

### `sim/configs/eosat1/subsystems/eps.yaml`

- B L175: # (catbed heater + valve drivers), powered for manoeuvre

### `sim/configs/eosat1/subsystems/prop.yaml`

- B L1: # EOSAT-1 Propulsion — 1U green-monopropellant blowdown module (Phase D)
- B L38: # Hardware sheet: LMP-103S/ADN-class monoprop, single thruster on the -X
- B L41: # is intentional). Blowdown 22.0 -> 9.33 bar (2.36:1), thrust 0.33 -> 0.14 N,
- B L42: # Isp 220 -> 196 s (208 s mean), 0.400 kg propellant = 66.9 m/s total dV
- B L43: # (mean-Isp rocket equation; integrating the blowdown Isp(P) curve gives
- B L44: # 65.8 m/s, quoted below as the conservative capability).
- B L45: # The catalyst bed preheats at 12 W for ~20 min via HEATER_THRUSTER (S8
- B L59: #   TOTAL REQUIRED                                                 64.1 m/s
- B L60: #   capability 66.9 m/s (mean Isp): margin +2.8 m/s (+4.4 %)
- B L61: #   capability 65.8 m/s (blowdown-integrated): margin +1.7 m/s (+2.6 %)
- B L62: # Propellant check (blowdown model, burns in mission order): the active-phase
- B L65: # after the disposal share of the margins). Tank: 560 cm3 holds the 0.400 kg
- B L66: # load (323 cm3) with 237 cm3 ullage at 22 bar — no change to tank or load.
- T L77: # OUT OF SCOPE (model limitations, taught not simulated): multi-thruster /
- B L81: # scenario input); combustion/feed transients; non-isothermal blowdown;
- T L84: # redundant thruster (two latch-valve BRANCHES, one thruster behind them).
- B L87: propellant: "LMP-103S/ADN"
- B L95: # Tank / blowdown (isothermal, P*V_ull = const): 560 cm3 tank, 237 cm3
- B L96: # initial ullage, 22.0 bar BOL -> 22*237.4/560 = 9.33 bar at depletion.
- B L101: # Thruster: F = F0 * P/P0 (blowdown), Isp linear in P between BOL and EOL.
- B L109: # `prop` line from actual state); the 12 W catbed heater is the TCS thruster
- B L110: # circuit (HEATER_THRUSTER func 42) on the same line.
- B L112: catbed_heater_w: 12.0
- B L122: catbed_min_c: 180.0            # tcs.temp_thruster (0x0409)
- B L136: catbed_max_c: 350.0
- B L141: tank_pressure: 0x0B01
- B L145: catbed_temp: 0x0B05
- B L146: latch_a_state: 0x0B06
- B L147: latch_b_state: 0x0B07
- B L148: fcv_state: 0x0B08

### `sim/configs/eosat1/subsystems/tcs.yaml`

- T L7: # the old panel / battery / thruster zone entries were removed with the
- B L33: # Catbed heater (Phase D): HEATER_THRUSTER (S8 func 42) makes this circuit
- T L38: - name: thruster
- T L144: # which the OBC, battery and thruster relaxed towards a configured +10/+12 C
- T L208: # (ADN/HAN green monoprop blends ~2 kJ/kg/K) = 1830 J/K.
- B L210: # Catalyst bed + heater blanket (Phase D): C 50 J/K; its 0.0417 W/K link
- T L212: - {name: thruster, capacitance_j_per_k: 50, initial_c: 5}
- T L280: - {a: prop, b: panel_mx, g_w_per_k: 0.3, note: "thruster on -X"}
- T L281: - {a: thruster, b: prop, g_w_per_k: 0.0417}
- B L294: # open-circuit heater bills but does not heat. The catbed heater share of
- T L295: # the prop line is likewise applied to `thruster` by TCS.
- B L303: prop: {prop: 1.0}                 # valve drivers (catbed heater -> thruster)
- T L307: heater_nodes: {battery: battery, obc: obc, thruster: thruster}
- T L325: conductance_w_per_k: {battery: 0.30, obc: 0.6, thruster: 0.0417}
- T L332: # thruster keep -25 K: their heaters (27 K and 288 K of authority) win it
- T L334: default_offset_c: {battery: -25.0, obc: -20.0, thruster: -25.0}
- B L367: temp_thruster: 0x0409   # catalyst bed — the propulsion arm interlock reads this
- T L371: htr_thruster: 0x041B    # Phase D: NOT 0x040D (that id is ttc.pa_backup_temp)

### `sim/configs/eosat1/telemetry/derived.yaml`

- B L34: - { id: 0x0808, name: prop.catbed_ready_eta, source: ground, units: s, description: "Time until catbed temperature reaches interlocks.catbed_min_c (su

### `sim/configs/eosat1/telemetry/hk_structures.yaml`

- B L468: - { param_id: 0x0B01, pack_format: H, scale: 100 }    # tank P (bar)
- B L472: - { param_id: 0x0B05, pack_format: h, scale: 10 }     # catbed temp
- B L473: - { param_id: 0x0B06, pack_format: B, scale: 1 }      # latch A
- B L474: - { param_id: 0x0B07, pack_format: B, scale: 1 }      # latch B
- B L475: - { param_id: 0x0B08, pack_format: B, scale: 1 }      # FCV

### `sim/configs/eosat1/telemetry/parameters.yaml`

- B L86: - { id: 0x014A, name: eps.pl_prop, subsystem: eps, description: "Power line Propulsion (catbed heater + valve drivers; LAST in the shed order)" }
- T L340: # Phase D: catalyst-bed temperature — the propulsion arm interlock
- B L341: # (>= 180 C) and the 0x0B05 mirror read this.
- T L342: - { id: 0x0409, name: tcs.temp_thruster, subsystem: tcs, units: C, description: "Thruster catalyst-bed temperature (propulsion arm interlock >= 180 C)
- B L346: # Phase D: thruster (catbed) heater state. NOT 0x040D — that id belongs to
- T L348: - { id: 0x041B, name: tcs.htr_thruster, subsystem: tcs, description: "Thruster catalyst-bed heater state (12 W, EPS prop line, S8 func 42)", on_demand
- B L353: - { id: 0x0410, name: tcs.htr_duty_thruster, subsystem: tcs, units: "%", description: "Thruster catalyst-bed heater duty cycle (Phase D: real 12 W cat
- B L378: # 1U green-monoprop blowdown module: debris avoidance, drag make-up and the
- B L381: - { id: 0x0B01, name: prop.tank_pressure, subsystem: prop, units: bar, description: "Tank/feed pressure (blowdown 22.00 -> 9.33 bar)" }
- B L385: - { id: 0x0B05, name: prop.catbed_temp, subsystem: prop, units: C, description: "Catalyst-bed temperature (mirror of tcs.temp_thruster 0x0409)" }
- B L386: - { id: 0x0B06, name: prop.latch_a_state, subsystem: prop, description: "Latch valve branch A: 0=closed, 1=open, 2=fault" }
- B L387: - { id: 0x0B07, name: prop.latch_b_state, subsystem: prop, description: "Latch valve branch B: 0=closed, 1=open, 2=fault" }
- B L388: - { id: 0x0B08, name: prop.fcv_state, subsystem: prop, description: "Flow-control (firing) valve: 0=closed, 1=open" }
- T L399: - { id: 0x0B13, name: prop.total_on_time, subsystem: prop, units: s, description: "Cumulative thruster on-time" }
- B L401: - { id: 0x0B15, name: prop.arm_inhibit_mask, subsystem: prop, description: "Bitmask of interlocks blocking arm: b0 catbed, b1 tank P, b2 propellant, b
- B L402: - { id: 0x0B16, name: prop.leak_rate, subsystem: prop, units: mg/s, description: "Propellant leak rate (0 nominal; the 0x0B01 delta monitor sees a lea
- B L407: - { id: 0x0B1B, name: prop.power_draw, subsystem: prop, units: W, description: "Live propulsion power draw (valves while armed/firing + catbed heater)

### `sim/configs/eosat1/voice/voice_loops.yaml`

- B L77: propulsion: TALK          # catbed heater is a TCS circuit

### `sim/configs/eosat1/worksheets/ops_week3.yaml`

- B L1211: en: Tank pressure (prop.tank_pressure 0x0B01, bar)
- B L1212: fr: Pression du réservoir (prop.tank_pressure 0x0B01, bar)
- B L1219: param: '0x0B01'
- B L1221: en: MCS › PRP › prop.tank_pressure (0x0B01)
- B L1222: fr: MCS › PRP › prop.tank_pressure (0x0B01)
- B L1256: en: Bits set (b0 catbed, b1 tank P, b2 propellant, b3 AOCS mode, b4 att err, b5 SoC, b6 phase, b7
- B L1258: fr: Bits levés (b0 lit catalytique, b1 pression réservoir, b2 ergol, b3 mode SCAO, b4 erreur d'attitude,
- B L5046: HEATER_OBC(on=1), then HEATER_OBC(on=0) (func 41 — not 42, the thruster catbed heater); HEATER_AUTO_MODE(circuit=1)'
- B L5048: ; HEATER_OBC(on=1), puis HEATER_OBC(on=0) (func 41 — et non 42, le réchauffeur du lit catalytique
- T L5049: du propulseur) ; HEATER_AUTO_MODE(circuit=1)'
- B L8936: and, if no manoeuvre is planned, HEATER_THRUSTER(on=0) (func 42)'
- B L8938: et, si aucune manœuvre n''est prévue, HEATER_THRUSTER(on=0) (func 42)'

## sim/defects (15 files; B 4, E 6, T 39)

### `sim/defects/106-parameter-id-space-not-a-bijection.md`

- T L32: written by `tcs_basic.py:546` as `htr_thruster`. A thermal display showed a
- T L43: Phase D found the same for `tcs.temp_thruster`, published every tick to
- T L62: * `payload.scene_id` and `tcs.temp_thruster` declared;

### `sim/defects/11-heater-control-broken-and-unreachable.md`

- T L8: 42→thruster to `tcs.handle_command({"command":"heater","circuit":...,"on":...})`
- T L9: (`_route_tcs_cmd`, `circuits = {40:"battery",41:"obc",42:"thruster"}`).
- T L25: its EPS gate is honoured; the thruster heater func 42 is intentionally forced

### `sim/defects/31-tcs-advanced-thermal-commands-inert.md`

- T L24: 3. **OBC/thruster setpoint & auto-mode commands are no-ops.**
- T L26: site). So `set_setpoint` (func 44) for OBC/thruster stores setpoints nothing
- T L28: mechanism; thruster is forced off at `:413`), and `auto_mode` (func 45) for

### `sim/defects/67-command-builder-no-byte-counts.md`

- B L24: operator from the structured builder**: 42 `HEATER_THRUSTER`,

### `sim/defects/reviews/aocs.md`

- T L266: ### 4.1 Orbit-Control Features (Thrusters / Orbit Maneuvers)
- T L267: - **Status:** No thruster model, orbit maneuver functions, or inclination/altitude change commands exist.

### `sim/defects/reviews/aocs_verify.md`

- T L23: - Defect #5 (aocs.md): Thruster integration - FIXED. All orbit-maintenance and thruster references removed; pure reaction-wheel attitude control.
- T L27: - Thruster, RCS, OMS, delta-V, burn, maneuver
- T L88: AOCS is the **largest and most complex subsystem (1715 lines)**, providing comprehensive attitude determination and control. All five previous defects

### `sim/defects/reviews/eps_verify.md`

- T L25: - PASS: No thruster, orbital maneuvering, or propulsion references found in eps_basic.py.

### `sim/defects/reviews/flight_director.md`

- T L18: - **No thrusters:** Attitude control via 4-wheel reaction wheel system only
- T L41: **Key Limitation:** No thrusters modeled; orbit maintenance activity in planning tool is aspirational (cannot execute).
- T L66: **Key Limitation:** Activity types reference orbit maintenance/station-keeping (both impossible without thrusters); planner does not feed plans back t
- T L433: ### 6.1 Orbit Maintenance Activity Type (No Thrusters)
- E L436: **Problem:** EOSAT-1 has no thrusters. Orbit maintenance (delta-V for station-keeping or re-boost) is impossible.
- T L440: - Simulator accepts a hypothetical `aocs_slew_mode` command but does not model thruster control.
- T L441: - MCS allows operator to schedule/command orbit maintenance, but executing the procedure would fail silently (no thruster model, no delta-V calculatio
- T L446: - **Note:** If future cubesat variants have propulsion, re-add with thruster model.
- T L450: ### 6.2 Station-Keeping Activity Type (No Thrusters)
- T L479: - **`orbit_maintenance`** and **`station-keeping`** reference procedures (NOM-003, NOM-004) that describe thruster-based maneuvers, but simulator has 
- T L705: ### Defect 3: "Activity types include impossible procedures (orbit maintenance without thrusters)"
- E L709: **Description:** EOSAT-1 has no thrusters; `orbit_maintenance` and `station_keeping` activity types reference procedures NOM-003, NOM-004 which assume

### `sim/defects/reviews/flight_director_verify.md`

- T L30: - No RCS, OMS, or thruster firing sequences

### `sim/defects/reviews/obdh_verify.md`

- T L25: - PASS: No thruster, orbit-maintenance, or fuel cell telemetry references found.

### `sim/defects/reviews/payload_verify.md`

- T L26: - PASS: No thruster, orbit-maintenance, or fuel system references found in payload_basic.py.

### `sim/defects/reviews/tcs_verify.md`

- T L25: - PASS: No thruster, orbital maneuvering, or fuel cell references found in tcs_basic.py.

### `sim/defects/reviews/thermal.md`

- T L21: - **Thermal zones:** 6 solar panels (PX, MX, PY, MY, PZ, MZ), battery, OBC, FPA, thruster
- E L23: - **No thrusters on EOSAT-1:** Thruster zone is passive, heater always OFF
- T L47: - OBC/battery/FPA/thruster: 0x0406-0x0409
- E L55: - htr_thruster (0x040D): 1-byte boolean, always OFF for EOSAT-1
- T L60: - htr_duty_thruster (0x0410): duty cycle %
- T L198: - No heating power assigned to individual zones (only 3 heater circuits: battery, OBC, thruster)
- T L258: ### Thruster Heater Circuit
- E L259: **Status:** Fully implemented, but EOSAT-1 has no thrusters
- T L261: - **Code:** htr_thruster state, thermostat, power calculations all present
- E L262: - **Reality:** tcs_basic.py line 405: `s.htr_thruster = False  # Always off — no thrusters on EOSAT-1`
- T L344: - HEATER_SET_SETPOINT command (func_id 44) takes `circuit` (0=bat, 1=obc, 2=thrusters)
- T L506: \| Thruster Temp \| 0x0409 \| tcs.temp_thruster \| tcs \| YES \| YES \| Propellant line temp (unused) \| SID 3, always cold (no thrusters) \|
- T L512: \| Heater Duty Thrust \| 0x0410 \| tcs.htr_duty_thruster \| tcs \| YES \| YES \| Thruster heater duty % \| SID 3, Phase 4, always 0 \|
- B L542: \| HEATER_THRUSTER \| 42 \| S8.1 \| on (bool) \| YES \| Never (no thrusters) \| Always OFF for EOSAT-1 \|

### `sim/defects/reviews/thermal_fixed.md`

- B L40: - Lines 43-47: Updated table — func_ids 30-32 → 40-42 (HEATER_BATTERY, HEATER_OBC, HEATER_THRUSTER)
- B L45: - Line 70: Changed func_id 32 → 42 (HEATER_THRUSTER)

### `sim/defects/reviews/ttc_verify.md`

- T L24: - PASS: No thruster, orbit-maintenance, or burn references found in ttc_basic.py.

## sim/docs (50 files; B 135, E 9, T 132)

### `sim/docs/CHANGELOG.md`

- B L138: 1U green monopropellant (LMP-103S/ADN), blowdown, single thruster on −X
- B L140: Thrust 0.33 N BOL → 0.14 N EOL, Isp 220 → 196 s, 0.400 kg propellant,
- B L141: **total ΔV 66.9 m/s**. Funcs 108–118, TM block 0x0B00, events 0x0800, new S12
- T L143: `htr_thruster` made real in TCS.

### `sim/docs/DETERMINISM.md`

- T L128: While the thruster is FIRING the engine clamps `speed` to ≤ ×10 and raises

### `sim/docs/INSTRUCTOR_GUIDE.md`

- T L198: \| `inject_failure` \| Inject a subsystem failure at T+offset \| Battery cell failure, thruster jam \|
- T L402: \| AOCS \| rw_bearing, gyro_bias, stuck_thruster \|

### `sim/docs/PARAMETER_MAP.md`

- B L413: \| `0x0B01` \| prop.tank_pressure \| bar \| 9 \|  \| 6…24 / 4…26 \| PROP Tank Pressure Band (6.0…24.0, WARNING)<br>PROP Tank Pressure Out-of-Band (4.0…26.0, 
- B L417: \| `0x0B05` \| prop.catbed_temp \| C \| 9 \|  \| -20…300 / -30…350 \| PROP Catbed Temperature Band (-20.0…300.0, WARNING)<br>PROP Catbed Overtemp (-30.0…350.
- B L418: \| `0x0B06` \| prop.latch_a_state \|  \| 9 \|  \|  \|  \|  \|
- B L419: \| `0x0B07` \| prop.latch_b_state \|  \| 9 \|  \|  \|  \|  \|
- B L420: \| `0x0B08` \| prop.fcv_state \|  \| 9 \|  \|  \|  \|  \|
- T L479: \| `0x0409` \| tcs.temp_thruster \| C \|  \| yes \|  \|  \|  \|
- T L485: \| `0x0410` \| tcs.htr_duty_thruster \| % \|  \| yes \|  \|  \|  \|
- T L496: \| `0x041B` \| tcs.htr_thruster \|  \|  \| yes \|  \|  \|  \|
- B L568: \| prop.catbed_ready_eta \| s \| Time until catbed temperature reaches interlocks.catbed_min_c (subsystems/prop.yaml) at the current archive heat-up slop

### `sim/docs/PROPULSION_GUIDE.md`

- T L8: > perigee-lowering burn with the existing thruster, sized for re-entry within
- B L30: 1U green-monopropellant (LMP-103S/ADN-class) blowdown module, single
- T L31: thruster on the −X face thrusting along **+X body** — prograde in the
- B L37: \| Thrust \| 0.33 N (22 bar BOL) → 0.14 N (9.33 bar EOL), F ∝ P \|
- B L39: \| Propellant \| 0.400 kg, ρ = 1240 kg/m³, 560 cm³ tank, N₂ blowdown 2.36:1 \|
- B L40: \| Catalyst bed \| preheat ≥ 180 °C, 12 W × ~20 min (4 Wh) via `HEATER_THRUSTER` (S8 func 42) \|
- B L42: \| **Total ΔV** \| **66.9 m/s** \|
- B L48: 10 % (5.8) = **64.1 m/s required** vs 66.9 capability (**+4.4 %**; +2.6 %
- B L49: against the 65.8 m/s obtained by integrating the blowdown Isp curve). The
- B L51: 0.400 kg load. The remaining envelope (`prop.dv_remaining`, 0x0B0C) is a
- B L66: (catbed ≥ 180 °C, tank 6–24 bar, propellant > 5 g, AOCS mode ∈ {4,5,9},
- B L71: On-board burn aborts (att_error > 2°, feed < 4 bar, catbed > 350 °C,
- B L73: 8001–8006 (abort on 0x0217 S12 violation, tank pressure, catbed overtemp,
- B L97: catbed heater runs. The catbed is the TCS `thruster` circuit
- T L98: (`tcs.temp_thruster` 0x0409, heater state 0x041B): manual via func 42,
- B L115: monitor** (the leak detector), catbed, propellant, low thrust, ΔV
- T L130: One thruster, one axis — no TVC, no thruster desaturation (NOM-007 stays
- B L136: non-isothermal blowdown, slosh/CG migration, or inertia-tensor coupling
- T L137: (mass is telemetry only). Two latch-valve *branches*, one thruster. Drag

### `sim/docs/PUS_SERVICE_REFERENCE.md`

- B L493: \| 42 \| HEATER_THRUSTER \| on (0/1) \| Thruster heater on/off \|
- B L1054: \| 8002 \| Tank pressure out of band (param 0x0B01) \| Abort the burn (`PROP_ABORT`) \| Propulsion safety \|
- B L1055: \| 8003 \| Catalyst bed overtemp (event 0x0809) \| Abort the burn (`PROP_ABORT`) \| Propulsion safety \|

### `sim/docs/archive/2026-04/INSTRUCTOR_AUDIT_SUMMARY.txt`

- T L49: - Per-zone temperatures (6 panel faces, OBC, battery, FPA, thruster)

### `sim/docs/archive/2026-04/SEPARATION_SCENARIO.md`

- T L42: \| \| All zones: ~20°C ambient \| Panel, OBC, battery, FPA, thruster \|

### `sim/docs/design_2026-08/POSITION_NEEDS.md`

- B L127: \| PT9 \| If I authorise the catbed heater / decon heating, does the power budget still close? \| L3 \| `tcs.htr_total_power` 0x0411 + PT2 \| SERVED POORLY
- B L299: \| PR1 \| State machine: SAFED/ARMED/FIRING/INHIBIT — now? \| L1 \| `prop.state` 0x0B00, latch valves 0x0B06/7, FCV 0x0B08 \| SERVED (PROP page since 2026-
- B L300: \| PR2 \| Why can't I arm? \| L2 \| `prop.arm_inhibit_mask` 0x0B15 — 11 documented bits (catbed, tank P, propellant, AOCS mode, att err, SoC, phase, eclip
- B L301: \| PR3 \| Is the catbed warm enough, and how long until it is? \| L2/L3 \| `prop.catbed_temp` 0x0B05 (= `tcs.temp_thruster` 0x0409; TCS tab visible for ex
- B L307: **Commands** (funcs 42, 108–118; S1/3/5/8/11/17/20): catbed heater 42 (TCS circuit),
- B L313: **Cadence.** Pre-pass: burn plan review with aocs/FDS, catbed preheat lead time,
- B L470: \| G1 **[S]** \| **Derived-parameter block v2** — extend `derived.yaml` beyond the three contact params: `eps.soc_at_eclipse_exit_pred`, `eps.time_to_so
- B L550: at eclipse exit, momentum to desat threshold, buffer to full, data to fit, catbed to

### `sim/docs/design_2026-08/POSITION_NEEDS_DELIVERY.md`

- B L64: time-to-70%-momentum, time-to-buffer-full, pass data capacity, catbed-ready

### `sim/docs/fr/INSTRUCTOR_GUIDE.md`

- T L200: \| `inject_failure` \| Injecter une panne de sous-système à T+décalage \| Défaillance d'un élément de batterie, propulseur bloqué \|
- T L407: \| AOCS \| rw_bearing, gyro_bias, stuck_thruster \|

### `sim/docs/fr/PROPULSION_GUIDE.md`

- T L8: > d'abaissement du périgée en fin de vie avec le propulseur existant, dimensionnée pour une rentrée en moins de
- B L30: Module à monergol vert (classe LMP-103S/ADN) de 1U en mode blowdown (pressurisation non régulée), avec un
- T L31: propulseur unique sur la face −X poussant selon **+X satellite** — dans le sens du mouvement en
- B L39: \| Ergol \| 0,400 kg, ρ = 1240 kg/m³, réservoir de 560 cm³, blowdown N₂ 2,36:1 \|
- B L40: \| Lit catalytique \| préchauffage ≥ 180 °C, 12 W × ~20 min (4 Wh) via `HEATER_THRUSTER` (fonction S8 42) \|
- B L49: par rapport aux 65,8 m/s obtenus en intégrant la courbe d'Isp en blowdown). Le
- B L66: (lit catalytique ≥ 180 °C, réservoir 6–24 bar, ergol > 5 g, mode AOCS ∈ {4,5,9},
- B L71: Interruptions de poussée à bord (att_error > 2°, alimentation < 4 bar, lit catalytique > 350 °C,
- B L73: 8001–8006 (interruption sur violation S12 de 0x0217, pression réservoir, surchauffe du lit catalytique,
- B L97: réchauffeur du lit catalytique fonctionne. Le lit catalytique correspond au circuit TCS `thruster`
- T L98: (`tcs.temp_thruster` 0x0409, état du réchauffeur 0x041B) : commande manuelle via la fonction 42,
- B L115: et de taux** (le détecteur de fuite), lit catalytique, ergol, poussée faible, enveloppe de
- T L130: Un propulseur, un axe — pas d'orientation de la poussée (TVC), pas de désaturation par propulseurs (NOM-007 reste
- B L136: de blowdown non isotherme, de ballottement ou de migration du centre de gravité, ni de couplage avec le tenseur d'inertie
- T L137: (la masse n'est qu'une télémesure). Deux *branches* de vannes à verrou, un propulseur. Le déclin dû

### `sim/docs/fr/PUS_SERVICE_REFERENCE.md`

- B L494: \| 42 \| HEATER_THRUSTER \| on (0/1) \| Marche/arrêt du réchauffeur du propulseur \|
- B L1057: \| 8002 \| Pression réservoir hors plage (paramètre 0x0B01) \| Interruption de la poussée (`PROP_ABORT`) \| Sécurité propulsion \|
- B L1058: \| 8003 \| Surchauffe du lit catalytique (événement 0x0809) \| Interruption de la poussée (`PROP_ABORT`) \| Sécurité propulsion \|

### `sim/docs/gap_analysis/AUDIT_SUMMARY.md`

- T L88: - ✓ Internal temperature trend chart (Battery, OBC, FPA, Thruster)
- T L228: \| temp_thruster \| 0x0409 \| ✓ \| ✓ \| ✓ \| ✓ \| ✓ \|

### `sim/docs/gap_analysis/README.md`

- T L298: - OBC, Battery, FPA, Thruster
- T L317: - HTR THRUSTER (ON/OFF)
- T L327: - Thruster (magenta) -15 to +30°C

### `sim/docs/gap_analysis/VERIFICATION_REPORT.txt`

- T L135: │ Thruster Temp    │ 0x0409 │ ✓    │ ✓   │ ✓   │ ✓   │ ✓    │ CONNECTED │
- B L177: │ HEATER_THRUSTER  │ 8/0x2A  │ ✓     │ ✓       │ TCSSubsy │ CONNECTED      │

### `sim/docs/gap_analysis/config_gaps.md`

- T L234: \| tcs.htr_thruster \| 0x040D \| In tcs.yaml but not in param_ids section -- it is in the zones definition \|
- T L237: \| tcs.htr_duty_thruster \| 0x0410 \| Not in tcs.yaml param_ids \|
- T L244: htr_thruster: 0x040D
- T L247: htr_duty_thruster: 0x0410
- T L253: **GAP-TCS-002:** `tcs.yaml` defines 6 panel zones but lacks explicit definitions for the 4 internal component zones (OBC, battery, FPA, thruster). The
- T L270: - name: thruster
- T L293: ### 4.4 Missing Thruster Heater Power Line Mapping
- T L295: **GAP-TCS-004:** The EPS/TCS research document (REQ-TH-001) notes that the thruster heater (8 W) does not have a dedicated EPS power line. The thruste
- T L297: **CHANGE NEEDED:** Either add a dedicated EPS power line for the thruster heater or document that the thruster heater draws from a shared bus and is n
- E L569: **GAP-AOCS-009:** The AOCS research document (Sec 5.4.2) notes that EOSAT-1 has no propulsion system. However, `procedure_index.yaml` lists NOM-004 "O
- T L577: command_services: [3, 20]  # Remove S8/S11 thruster commands
- E L925: \| NOM-004 \| References orbit maneuver/thruster commands that EOSAT-1 does not have \| AOCS research Sec 5.4.2 \|
- T L1037: \| displays.yaml references stale param names \| displays.yaml \| **Open** -- `eps.pl_current_*`, `tcs.htr_thruster`, `ttc.data_rate_bps`, `ttc.elevation

### `sim/docs/gap_analysis/mcs_planner_gaps.md`

- T L188: \| 67 \| Stale parameter references in displays.yaml \| Known Issue \| Low \| S \| `tcs.temp_thruster` used as a status_indicator parameter but the thruster

### `sim/docs/gap_analysis/simulator_gaps.md`

- T L570: **Current state in code**: Three thermostat-controlled heaters exist (battery: 6W, OBC: 4W, thruster: 8W). All three have identical control logic via 
- T L574: **What is missing (removal/simplification)**: Remove OBC and thruster heaters from active control; make OBC and thruster temperature equations purely 
- T L617: **What remains**: After TCS-G1 (battery-heater-only), scope stuck-on to battery only (remove OBC/thruster stuck-on state fields). Add overtemperature 
- T L655: **Current state in code**: Internal zones (OBC, battery, FPA, thruster) use a fixed `env_int` value (10.0 degC in eclipse, 12.0 degC in sunlight). The
- T L659: **What is missing**: `_compute_internal_environment()` method that computes area-weighted average of 6 panel temperatures; per-zone offset (e.g., thru

### `sim/docs/gap_analysis/subsystem_gap_analysis.md`

- T L76: - **No thruster control** — no delta-V, RCS, or backup desaturation

### `sim/docs/gap_analysis/tcs_ui_audit.md`

- T L35: \| Thruster Temp \| 0x0409 \| `tcs.temp_thruster` \| ✓ \| ✓ \| ✓ TCSSubsystem \| ✓ \| **CONNECTED** \|
- B L43: \| HEATER_THRUSTER \| 8 \| 1 \| 0x2A (42) \| Thruster heater on/off \| ✓ \| ✓ S8 handler \| **CONNECTED** \|
- T L96: ├─ Internal equipment temps (OBC, Battery, FPA, Thruster)
- T L113: ├─ Shows "Temperature Trends" chart for battery/obc/fpa/thruster
- T L163: - **HEATER THRUSTER**: ON \| OFF \| AUTO

### `sim/docs/i18n/ENGLISH_ERRATA.md`

- B L267: - **Evidence:** tc_catalog.yaml: OBC_BOOT_APP = 55; func 42 = HEATER_THRUSTER (also refused in the bootloader).
- B L547: - **Says:** LEOP-004 off-nominal: 'disable non-essential heaters via `HEATER_THRUSTER(on=0)`'.
- B L548: - **Should say:** Name the intended circuit; the catbed heater is already OFF/manual in LEOP, so the realistic load cut is HEATER_OBC/payload lines — 
- T L549: - **Evidence:** tcs.yaml: thruster heater MANUAL by default (preheat is a NOM-013 step); func 42 is not in the LEOP load set.
- T L907: - **Says:** §12.2.5 table: propellant for 100 m/s on 5 kg: cold gas 0.87, butane 0.44, green monoprop 0.18 kg; worked example (L392) uses 5.0 kg as DR
- B L1058: - **Should say:** EOSAT-1 carries a green-monopropellant system (PROP_* funcs 108–118, catbed heater, prop interlock at phase 6).
- E L1059: - **Evidence:** subsystems/prop.yaml; tc_catalog.yaml funcs 108–118; parameters 0x0409 temp_thruster; 00 §6.0 and 01 PDM line 8 already describe it.
- E L1065: - **Says:** 03 §3.1 note: 'EOSAT-1 does not carry OBC or thruster heater' circuits (L64–68).
- B L1066: - **Should say:** Both exist. OBC heater: HEATER_OBC (func 41), tcs.htr_obc 0x040B (listed in the same chapter, L139), thermostat 5/10 °C, PDM line 6;
- T L1380: - **Should say:** JAXA: attitude-determination error (IRU bias estimated wrongly after a star-tracker dropout) followed by an incorrectly uploaded thr

### `sim/docs/i18n/HARMONISATION.md`

- B L257: \| latch valve \| vanne à verrouillage \| vanne à verrou (D1a), vanne d'isolement (Y1) \| 1 + 12 overlay \|

### `sim/docs/i18n/RULINGS.md`

- T L70: \| 3 \| **Disposal by an end-of-life perigee-lowering burn** with the existing thrusters, sized for re-entry within 5 years even at solar minimum. It is

### `sim/docs/i18n/errata_reports/ERRATA_EA.md`

- T L31: E1-3.43 \| FIXED. Verified (Spaceflight Now / JAXA): the IRU bias was mis-estimated, then wrongly uploaded thruster parameters accelerated the spin \| f
- T L36: E1-3.81 \| FIXED. LDPC gain changed to 6.5–8.5 dB and the green monoprop summary to 230–250 s, both matching the tables \| fb

### `sim/docs/i18n/errata_reports/ERRATA_EC.md`

- B L10: E1-1.28 \| FIXED. OBC_BOOT_APP is S8 func_id 55 (func 42 is HEATER_THRUSTER) \| cdf week3/student_procedure_quickref.md (+fr)

### `sim/docs/i18n/errata_reports/ERRATA_EE.md`

- B L31: E1-3.03 \| FIXED. Propulsion described in 02 §1, 07 §5 and §6 (1U LMP-103S blowdown, 0.400 kg, ~67 m/s, funcs 108–118; CAM + limited drag make-up, not 
- B L32: E1-3.04 \| FIXED. The 03 note now describes HEATER_OBC (func 41, 0x040B, 4 W, line 6, 5/10 °C) and HEATER_THRUSTER (func 42, 0x041B, 12 W) \| 03_tcs.md

### `sim/docs/i18n/errata_reports/ERRATA_EF.md`

- B L34: E1-1.63 \| FIXED (thruster catbed heater is already OFF and manual in LEOP, so HEATER_THRUSTER(on=0) saves nothing; the ineffective command was dropped

### `sim/docs/ops_research/eps_tcs_requirements.md`

- T L81: \| Thruster Heater \| 8 W thermostat-controlled, setpoint ON at 2 degC / OFF at 8 degC \| htr_thruster, htr_duty_thruster \|
- T L85: \| Temperature Sensors \| 10 zones: 6 panels, OBC, battery, FPA, thruster \| 0x0400-0x0409 \|
- T L89: radiators, surface coatings, spacecraft orientation). The OBC and thruster heaters
- B L129: \| HEATER_THRUSTER \| 32 \| on (bool) \| Thruster heater manual on/off (overrides thermostat) \|
- T L183: \| 0x0409 \| tcs.temp_thruster \| degC \| Thruster valve temperature \| h, /100 \|
- T L189: \| 0x0410 \| tcs.htr_duty_thruster \| % \| Thruster heater duty cycle \| H, /100 \|
- T L401: - Thruster temperature
- T L406: - Thruster heater: status LED, duty cycle bar, manual/auto indicator, ON/OFF buttons
- T L436: - Component temps: battery, OBC, FPA, thruster
- T L542: - Three thermostat-controlled heaters (battery, OBC, thruster) with configurable ON/OFF setpoints
- T L693: - **Thruster heater** (8 W): Keeps propulsion valve above freezing for operational readiness.
- T L705: - The thruster heater (8 W in TCS) is referenced in TCS but does not have a dedicated EPS power line. This is a model gap.
- T L721: - Thruster: ON at 2 degC, OFF at 8 degC
- T L724: ON 5 degC / OFF 10 degC; OBC: ON 10 degC / OFF 15 degC; thruster: ON 5 degC / OFF
- T L917: 3. **displays.yaml** references stale parameter names including `tcs.htr_thruster`.
- T L918: The thruster heater status parameter (0x040D) exists in TCS telemetry but may not

### `sim/docs/ops_research/flight_director_requirements.md`

- T L92: \| Thruster Heater \| temp_thruster, htr_thruster_duty \| 0x0409, 0x0410 \|

### `sim/docs/ops_research/obdh_fdir_requirements.md`

- T L730: 3. **displays.yaml** references stale parameter names: `eps.pl_current_*`, `tcs.htr_thruster`, `ttc.data_rate_bps`, `ttc.elevation_deg` -- none of whi

### `sim/docs/plan_2026-08/DECISIONS.md`

- B L9: **The tension.** Franz asked for orbit control. The propulsion audit designed it (1U green monoprop, 66.9 m/s ΔV, briefs 03). The *textbook* audit, wo
- B L13: **The case for building it.** The courseware ships NOM-004, NOM-005, CTG-006, `PROP_ARM`, `PROP_ISO_CLOSE`, `htr_prop`, `HEATER_THRUSTER` and §16.8 ag

### `sim/docs/plan_2026-08/PLAN.md`

- B L120: **Recommended hardware, from the trade in brief 03:** a **1U green-monopropellant module** (LMP-103S/ADN, ρ 1240 kg/m³), blowdown-pressurised, single 
- T L122: **The critical integration question** is not the thruster, it is that a ΔV must propagate to passes, eclipse, power and imaging opportunities or the f
- T L126: Interface: S8 funcs **85–95**, TM block **0x0B00**, events **0x0800**, new S12 monitors and S19 rules at `ea_id` 8001+, a new EPS `prop` power line pl

### `sim/docs/plan_2026-08/TEXTBOOK_CHANGES.md`

- B L32: \| T-7 \| `MOMENTUM_DUMP_INITIATE` (S8 func_id 42) — §14.3 NOM-007, §14.2 COM-013 \| **Func 42 is `HEATER_THRUSTER`.** Correct: `AOCS_DESATURATE` (1) \| B
- B L104: \| T-40 \| The book is self-contradictory: §5.7 omits propulsion; §14.3 NOM-004/-005, §14.4 CTG-006 and §16.8 assume thrusters; `HEATER_THRUSTER` (42) i
- T L105: \| T-41 \| (nothing) \| The thruster fires on **−X along +X body**, so a retrograde burn requires a deliberate **180° yaw**. The engine clamps `speed` to

### `sim/docs/plan_2026-08/briefs/03_propulsion_orbit_control.md`

- B L3: **Abstract.** The EOSAT-1 courseware teaches propulsion in depth and ships operational procedures (NOM-004, NOM-005, CTG-006), commands (`PROP_ARM`, `
- B L18: \| Command \| **`HEATER_THRUSTER` (S8 func 42)** \| `orbit_north_week3.md:1021, 1850, 7073`; **exists already** at `configs/eosat1/commands/tc_catalog.ya
- E L19: \| Console position \| **Propulsion Engineer** \| `facilitator_book_expanded.md:9191–9250`, `:639` \| Owns ΔV budget, propellant choice, thruster sizing, 
- T L44: **Power is the binding constraint.** A budget that swings ±20 Wh per 93.6-min orbit ⇒ ~±13 W of orbit-average headroom, and P2/P3 profiles are already
- T L52: \| Warm gas / butane resistojet (Busek BGT-X5-class, NanoAvionics EPSS-butane) \| 80–100 \| 5–50 mN \| **5–15 W for the whole burn** \| 0.47 kg (Isp 90) \| 
- B L53: \| **Green monoprop, ADN/LMP-103S class (NanoAvionics EPSS C1, Bradford HPGP)** \| **213 (blowdown-avg)** \| **0.33 → 0.14 N** \| **12 W preheat ×20 min, 
- B L54: \| Hydrazine \| 220–230 \| 0.5–1 N \| 8–20 W catbed \| 0.39 kg \| 2–3 kg \| 20 s \| ✗ toxic; CubeSat-deployer rule "no toxic propellants" (`facilitator_book_e
- B L63: ### Selected: 1U green-monopropellant module, blowdown-pressurised
- B L67: \| Propellant \| LMP-103S / ADN blend, ρ = 1240 kg/m³ \| `facilitator_book_expanded.md:5520` table \|
- T L68: \| Thrusters \| **1 ×**, mounted on −X, thrust along **+X body** (= prograde in nominal nadir attitude). Retrograde burns require a 180° yaw. \| delibera
- B L69: \| Thrust \| **0.33 N (22 bar BOL) → 0.14 N (9.3 bar EOL)**, F ∝ P_feed \| blowdown \|
- B L71: \| Propellant load \| **0.400 kg** (323 cm³) \| \|
- B L72: \| Tank \| **560 cm³**, ullage 237 cm³, N₂ blowdown **22.0 → 9.33 bar (2.36 : 1)**, isothermal P·V_ull = const \| 22 × 237/560 = 9.33 bar \|
- B L73: \| Catalyst bed \| preheat to ≥ 200 °C, **12 W for 20 min = 4.0 Wh**; arm refused below min bed temperature \| reuses `HEATER_THRUSTER` func 42 \|
- B L76: \| **Total ΔV capability** \| **v_e ln(m₀/m_f) = 2040 × ln(12.40/12.00) = 66.9 m/s** \| Isp_avg 208 s → v_e 2040 m/s \|
- B L113: \| \| BOL (0.33 N, 12.40 kg, a = 26.6 mm/s²) \| EOL (0.14 N, 12.02 kg, a = 11.6 mm/s²) \|
- T L192: \| Catalyst-bed temperature \| `tcs.temp_thruster` (0x0409) ≥ 180 °C \| reuses the existing thruster thermal zone \|
- B L205: \| Feed pressure (blowdown, isothermal) \| `P = P₀ · V_ull0 / (V_tank − m_p/ρ)` \|
- B L214: \| Catbed thermal \| `dT/dt = (P_htr·η + Q_combustion − (T−T_env)/R)/C`; unfired zone reverts to the existing passive law at `tcs_basic.py:497` \|
- B L231: \| **EPS** \| new power line `prop` (catbed heater 12 W + valve 2 W). Add to `eps.yaml:51 power_lines`, `simulation.yaml:89 line_power_w`, and the load-
- T L232: \| **TCS** \| make `htr_thruster` real: delete `s.htr_thruster = False` at `tcs_basic.py:496`, remove `"thruster"` from `_NO_HEATER_CIRCUITS` (`:114`), 
- B L240: 1. `state["subsystems"]["prop"]` — comes free from the existing loop at `:35–39` (`model.get_state()`), provided `prop_basic` implements `get_state`/`
- B L270: \| **86** \| `PROP_DISARM` \| — \| **1** \| ARMED → SAFED; closes FCV, leaves latch valves \|
- B L274: \| **90** \| `PROP_ISO_OPEN` \| `branch : uint8` (0=A, 1=B, 2=both) \| 1+1 = **2** \| Latch valve open \|
- B L276: \| **92** \| `PROP_SET_LIMITS` \| `att_err_max_deg : float32`, `p_min_bar : float32`, `catbed_min_c : float32`, `t_burn_max_s : float32` \| 1+16 = **17** 
- B L280: \| *(existing)* **42** \| `HEATER_THRUSTER` \| `on : uint8` \| 2 \| Becomes load-bearing (catbed preheat) \|
- B L297: \| 0x0B01 \| `prop.tank_pressure` \| bar \| H / 100 \| 22.00 → 9.33 \|
- B L301: \| 0x0B05 \| `prop.catbed_temp` \| °C \| h / 10 \| ties to `tcs.temp_thruster` 0x0409 \|
- B L302: \| 0x0B06 \| `prop.latch_a_state` \| — \| B / 1 \| 0=closed,1=open,2=fault \|
- B L303: \| 0x0B07 \| `prop.latch_b_state` \| — \| B / 1 \| \|
- B L304: \| 0x0B08 \| `prop.fcv_state` \| — \| B / 1 \| flow control valve (the firing valve) \|
- B L342: \| 0x0808 \| `PROP_CATBED_UNDERTEMP` \| MEDIUM \|
- B L343: \| 0x0809 \| `PROP_CATBED_OVERTEMP` \| HIGH \|
- B L358: \| 0x0B01 tank_pressure \| 0 abs \| 6.0 \| 24.0 \| WARNING \| operating band \|
- B L359: \| 0x0B01 tank_pressure \| 0 abs \| 4.0 \| 26.0 \| ALARM \| CTG-006 "tank pressure out-of-band" \|
- B L360: \| 0x0B01 tank_pressure \| **1 delta** \| −0.20 \| +0.20 bar/8 s \| ALARM \| **leak / burst-disc detection — the delta check is what makes a slow leak visib
- B L361: \| 0x0B05 catbed_temp \| 0 abs \| −20 \| 300 \| WARNING \| \|
- B L362: \| 0x0B05 catbed_temp \| 0 abs \| −30 \| 350 \| ALARM \| over-temperature \|
- B L377: \| 8002 \| `prop_abort_on_low_tank_pressure` \| `{kind: param, id: 0x0B01}` \| 89 \| Tank pressure below the ALARM floor → abort \|
- B L378: \| 8003 \| `prop_abort_on_catbed_overtemp` \| `{kind: event, id: 0x0809}` \| 89 \| Over-temperature → abort \|
- B L388: - {delay_s:    0, service: 8, subtype: 1, func_id: 42, data_hex: "01"}  # catbed heater ON
- B L402: duration_s: 1500          # 1200 s catbed preheat + 120 s burn + margin
- B L405: power_w: 14               # 12 W catbed + 2 W valves
- B L414: - {service: 8, subtype: 1, func_id: 0x2A, params: [1], description: "HEATER_THRUSTER_ON"}
- B L416: - {wait_for: {parameter: prop.catbed_temp, value: 180, timeout_s: 600}}
- B L434: - `mcs/displays.yaml`: new `propulsion` display — pages **"Tank & Valves"** (gauges 0x0B01 P, 0x0B03 %, 0x0B04/0x0B05 temps; status indicators 0x0B06/
- B L448: \| **WP2** \| **`models/prop_basic.py`** — state machine, blowdown, depletion, finite-burn sub-stepping, AOCS coupling \| new `packages/smo-simulator/src
- B L452: \| **WP6** \| **TCS: make the thruster heater real** \| `models/tcs_basic.py:114` (`_NO_HEATER_CIRCUITS`), `:496–497`, `_thermostat_control` call site `:
- B L471: - **NOM-004** — FDS ΔV plan (`tools/orbit_tools.py manoeuvre`), FD authorisation, **S11 time-tagged upload** of `PROP_SET_BURN`+`PROP_ARM`+`PROP_EXECU
- B L472: - **NOM-013** — arming (catbed preheat T−20 min, verify 0x0B05 ≥ 180 °C; `PROP_ARM` 0xA5C3; verify 0x0B00 = 1 **and** 0x0B15 = 0), execution (`PROP_EX
- B L480: \| `prop_valve_stuck_open.yaml` \| ADVANCED \| `prop.latch_stuck_open` at T+300, magnitude 1.0 \| Continuous propellant loss; must recognise from the 0x0B
- B L482: \| `prop_underperformance.yaml` \| INTERMEDIATE \| `prop.thrust_degraded` 0.55 (catbed poisoning) \| Burn completes but achieved ΔV (0x0B0F) is 55 % of pl
- B L483: \| `prop_burn_eclipse_power.yaml` \| ADVANCED \| initial `eps.bat_soc = 48`, burn scheduled into eclipse entry \| Catbed preheat (12 W × 20 min = 4 Wh) pl
- T L494: 1. **Multi-thruster / thrust-vector control.** One thruster, one axis (+X body). No 4-thruster attitude-control-by-thruster, no torque authority, no t
- B L501: 8. **Non-isothermal blowdown.** Adiabatic pressurant cooling and tank thermal state are not modelled; P·V_ull = const with a fixed tank temperature.
- B L505: 12. **Redundant thruster branch.** Two *latch valve* branches (A/B) exist because CTG-006 requires isolating "both branches"; there is only one thrust

### `sim/docs/plan_2026-08/briefs/05_thermal_fpa_heaters.md`

- T L151: 10. **[MAJOR] Param-ID collision: 0x040D.** `tcs_basic.py:546` writes `htr_thruster` (boolean) to 0x040D; `parameters.yaml:407` declares 0x040D as `tt
- T L163: 16. **[MINOR] S12 heater-power threshold is unreachable and disagrees with `limits.yaml`.** `s12_definitions.yaml:217-223` trips 0x0411 above **50 W**
- T L203: \| **WP-7** \| Repair thermal telemetry gaps \| `models/payload_basic.py:229,670`, `models/tcs_basic.py:546`, `parameters.yaml:315,405-409`, `displays.ya

### `sim/docs/plan_2026-08/briefs/07_textbook_reconciliation.md`

- T L51: \| **NOM-005 "Orbit Maintenance Manoeuvre Execution"** — step 2 *"Propulsion: arm thrusters per plan \| `PROP_ARM` \| Arm flag set"*; step 3 S11 burn; st
- B L54: \| `HEATER_THRUSTER` (func 42) taught as a live operator command \| week3 · §6.5, §7.7 Table 7.6d, §15.5 \|
- T L56: \| Part 1 design content (legitimately design-side): ΔV need table (station-keeping 1–10 m/s/yr, deorbit 50–150 m/s), Tsiolkovsky, 5-technology propell
- B L112: \| A6 \| `MOMENTUM_DUMP_INITIATE` \| §14.3 NOM-007 step 2: *"(S8 func_id 42)"*; §14.2 COM-013 step 3 \| **func 42 = `HEATER_THRUSTER`**. Correct is `AOCS_
- B L114: \| A8 \| `OBC_BOOT_APP` func id \| `docs/orbit_north/week3/student_procedure_quickref.md` LEOP-001 card: *"(S8 func_id 42)"* \| func 55. 42 = `HEATER_THRU
- B L169: \| D5 \| Does EOSAT-1 have propulsion? \| Book is self-contradictory: §5.7's 600-word spacecraft description omits propulsion; §14.3/§14.4 give it thrust
- E L193: \| F5 \| Heater circuits \| §6.5 and §7.7 teach three circuits (battery/OBC/thruster); Table 6.3 has `tcs.temp_payload` and `htr_payload` \| `tcs.yaml hea
- B L273: Everything is in D1–D5. To state the size precisely: the book ships **two full nominal procedure cards (NOM-004, NOM-005), one contingency card (CTG-0
- B L275: The sim's *residue* of propulsion (`HEATER_THRUSTER` func 42, circuit code `2=thruster`, `tcs.temp_thruster` 0x0409, `thruster_heater ~8 W` in `emerge
- B L368: 1. **Does EOSAT-1 have propulsion?** (D5) Sim manuals say no in three places; Part 2 ships NOM-004, NOM-005, CTG-006, `PROP_ARM`, `PROP_ISO_CLOSE`, `h

### `sim/docs/plan_2026-08/briefs/scripts/thermal/panel.py`

- T L3: "obc":900,"battery":1200,"fpa":120,"thruster":400}
- T L5: "obc":800,"battery":2000,"fpa":100,"thruster":500}

### `sim/docs/plan_2026-08b/DISPLAY_REQUESTS_EPS.md`

- B L114: \| prop \| 0x014A / 0x014B \| catbed 12 W + valves 2 W, armed only \|

### `sim/docs/plan_2026-08b/GROUND_TRUTH_2026-08-13.md`

- B L28: 1U green monoprop, 66.9 m/s, for debris avoidance and limited orbit
- B L124: 1U green monoprop, 66.9 m/s total. S8 funcs 108-118. Telemetry base 0x0B00.

### `sim/docs/plan_2026-08c/FIELD_BATCH_0819.md`

- B L139: - **orbit_manoeuvre** never opened the latch valve, and waited on
- B L140: `catbed == 180` — float equality, so it always timed out. Now opens the

### `sim/docs/plan_2026-08c/FIELD_REPORT_FIXES.md`

- B L90: \| `prop.tank_overpressure` \| wrote the pressure; the blowdown relation recomputed it from propellant load on the next tick. **Zero divergence at any m

### `sim/docs/plan_2026-08c/TELEMETRY_REALISM_AUDIT.md`

- T L48: \| PROP \| 28 \| 5 \| 3 \| Injected leak rate and thruster degradation telemetered \|
- B L112: \| **0x0B16** \| `prop.leak_rate` \| `prop_basic.py:823` sets it from the injection; `:562` publishes it verbatim. No spacecraft has a leak-rate sensor. 
- T L137: \| **0x0320-6** \| `tcs.htr_duty_z1..z6` + total \| Six heater circuits that **do not exist** — `tcs.yaml` defines three (battery, OBC, thruster). Nothin
- T L241: - **`tcs.temp_thruster` (0x0409)** and `htr_thruster` (0x041B) are the propulsion arm

### `sim/docs/review_2026-07/REVIEW_2026-07.md`

- T L654: **Next (this year — capability and coverage).** Decide propulsion (recommendation: **build the minimal ΔV/thruster model** rather than delete NOM-004/

### `sim/docs/review_2026-07/UPGRADE_ROADMAP.md`

- B L253: \| **The divergence** \| The book teaches propulsion **in depth**: ΔV budgeting and the rocket equation (pp. 122–123, App C.3 p. 530), four technology f
- T L254: \| **The two options** \| **(a) Build a minimal propulsion model** — an S8 function block (arm/disarm, set burn parameters, execute, abort), a propellan
- E L256: \| **Scope sketch** \| New `models/prop_basic.py` (tank mass/pressure/temp, valve and catalyst-bed state, arm interlock, thrust ×  Isp → ΔV, propellant 

### `sim/docs/review_2026-07/mcs_displays_audit.md`

- B L527: - `index.html:3322-3365` — `FUNC_CATALOG`, a hardcoded list of **79** S8 functions. The catalogue defines **91**. Missing from the dropdown: **42** `H

### `sim/docs/review_2026-07/scenario_config_inventory.md`

- T L137: \| Heater powers/thermostats/τ/capacitance class defaults (battery 6 W (5,1 °C), obc 4 W (10,5), thruster 8 W) \| lines 110-122 \| already YAML-overridab

### `sim/docs/review_2026-07/textbook_inventory.md`

- B L22: \| **Propulsion — chemical (mono/bi, warm gas)** \| Ch 3.2 §6 (pp. 193–197); Ch 3.4 refs (Sutton) \| F, W \| Hydrazine Isp 220–230 s; AF-M315E 235–250 s; 
- B L26: \| **Propulsion — operations** \| Ch 14 NOM-004/NOM-005 cards (pp. 447–449); CTG-006 propulsion contingency; HEATER_THRUSTER S8 func 42 (p. 343); App A 
- E L42: \| **Thermal — operations** \| Ch 6.5 (pp. 326–327); Ch 7.7 (p. 343); COM-002, COM-010, CTG-004 cards \| S \| EOSAT-1 zones: battery 0–25 °C, payload −5…+
- T L133: \| Thermal \| 3 heater circuits (battery, OBC, **thruster**), FPA Peltier cooler, decontamination heating mode, zone monitoring; battery zone 0–25 °C no
- T L134: \| Propulsion \| Not listed in §5.7; but ops procedures assume station-keeping capability: NOM-004/005 orbit-maintenance manoeuvre (FDS ΔV plan, `PROP_A
- E L160: 10. **Propulsion:** taught fully in Part 1; in Part 2 EOSAT-1 has orbit-maintenance procedures (NOM-004/005, `PROP_ARM`, CTG-006) and a thruster heate

### `sim/docs/review_2026-07/textbook_vs_sim.md`

- B L13: 1. **Propulsion — taught in depth, absent from the sim entirely.** Part 1 teaches propulsion across four technology families with worked sizing (pp. 1
- B L52: \| **Propulsion operations** (NOM-004/005, `PROP_ARM`, CTG-006, post-burn state vector) \| 447–449, 343, 518 \| **Abs** \| Zero `PROP_ARM` hits repo-wide;
- T L62: \| Thermal zones, 3 heater circuits (battery/OBC/thruster), setpoints, duty, decontamination, thermal map (funcs 40–49) \| 326–327, 343 \| **Impl** \| All

### `sim/docs/sim_fidelity/tcs_fidelity.md`

- T L28: \| Thruster \| `temp_thruster` \| 500 \| 400 s \| 5.0 degC \|
- T L35: - Thruster heater: 8 W, ON at 2.0 degC, OFF at 8.0 degC
- T L97: The model writes 18 shared parameters (0x0400 through 0x0411). The `htr_thruster` parameter (0x040D) is written to `shared_params` in the model but is
- T L114: **Current**: All three heaters (battery, OBC, thruster) have active thermostat control with identical control logic.
- T L116: **Target**: Only the battery heater should have flight-style active thermostat control. The OBC and thruster zones should be passively controlled (no 
- T L119: - The thruster (if propulsive system is even present) relies on passive insulation or is an operational concern handled by ground procedures, not auto
- T L138: **Current**: `heater_stuck_on` exists but applies identically to all three heater circuits. When the model changes to battery-heater-only, the stuck-o
- T L163: **Current**: No concept of passive thermal control exists. All internal zones (OBC, battery, FPA, thruster) use a simple `env_int` environment value.
- T L184: - Remove `htr_thruster`, `htr_thruster_failed`, `htr_thruster_stuck_on`, `htr_thruster_manual`, `htr_duty_thruster` from `TCSState`
- T L185: - Remove `"obc"` and `"thruster"` entries from `_HEATER_POWER`, `_THERMOSTAT`
- T L186: - Remove `_htr_on_accum` entries for `"obc"` and `"thruster"`
- T L189: - Remove `_thermostat_control("obc", ...)` and `_thermostat_control("thruster", ...)` calls
- T L191: - Thruster temperature equation becomes purely passive: `T += ((env_int_thruster - T)/tau) * dt + noise`
- T L196: - `heater` command should only accept `circuit="battery"`; reject `"obc"` and `"thruster"` with `{"success": False, "message": "No heater on this circ
- T L206: Remove the OBC and thruster heater definitions:
- T L213: # OBC and thruster: passive thermal control only (no heater circuits)
- T L220: - Remove or deprecate `tcs.htr_duty_thruster` (0x0410)
- T L221: - Fix the existing gap: `tcs.htr_thruster` (0x040D) was already missing from `parameters.yaml` -- this becomes a non-issue once the thruster heater is
- T L463: 1. Remove stuck-on state fields for OBC and thruster
- T L573: Internal zones (OBC, battery, FPA, thruster) should derive their ambient environment temperature from the surrounding panel temperatures rather than f
- T L622: # Thruster temp (passive, slightly colder location in spacecraft)
- T L623: env_thruster = env_int - 3.0  # offset for thruster location (typically on a boom or face)
- T L624: s.temp_thruster += ((env_thruster - s.temp_thruster) / self._TAU["thruster"]) * dt + random.gauss(0, 0.03)
- T L645: thruster: -3.0
- T L674: \| 0x040D \| `tcs.htr_thruster` \| Thruster heater removed (was already missing from parameters.yaml) \|
- T L676: \| 0x0410 \| `tcs.htr_duty_thruster` \| Thruster heater removed \|
- T L681: - Remove OBC and thruster heater definitions
- T L747: test_thruster_heater_command_rejected
- T L749: When: operator sends heater command with circuit="thruster"
- T L758: test_thruster_passive_thermal
- T L759: Given: thruster zone with no heater
- T L761: Then: thruster temp tracks internal ambient minus offset
- T L762: And: no heater telemetry is generated for thruster
- T L969: \| Heater stuck-on re-scoping \| 3 \| Small (remove OBC/thruster variants) \| Gap 1 \|
- T L987: 3. **Battery heater is the only controllable thermal actuator**: Attempting to command OBC or thruster heaters returns a clear "no heater" response, m

## sim/packages (22 files; B 186, E 1, T 92)

### `sim/packages/smo-common/src/smo_common/config/geometry.py`

- T L5: imager, star trackers, antennas, thrusters) that the 3D attitude view draws
- T L36: "antennas", "thrusters",
- T L180: _check_items(geo, "thrusters", {

### `sim/packages/smo-common/src/smo_common/config/schemas.py`

- B L709: """subsystems/prop.yaml — 1U green-monoprop blowdown module (Phase D).
- B L717: propellant: str = "LMP-103S/ADN"
- B L730: catbed_heater_w: float = 12.0       # billed via TCS thruster circuit
- B L1496: #   (dump_dwell_s, catbed_preheat_s, daylight_required_at_offset_s,

### `sim/packages/smo-common/src/smo_common/protocol/pus_services.py`

- B L85: 0x0B01: "Arm refused: catalyst bed below minimum temperature",
- B L89: 0x0B05: "Arm refused: attitude error above the arm limit",
- B L90: 0x0B06: "Arm refused: battery SoC below the arm limit",
- B L91: 0x0B07: "Arm refused: spacecraft not in NOMINAL phase",
- B L92: 0x0B08: "Arm refused: burn not permitted in eclipse",
- B L103: 0x0B12: "Valve command refused: latch valve(s) stuck",

### `sim/packages/smo-common/src/smo_common/ui/i18n/fr.db.json`

- B L71: "activitystep:orbit_manoeuvre.28:description": "HEATER_THRUSTER_OFF",
- B L74: "activitystep:orbit_manoeuvre.7:description": "HEATER_THRUSTER_ON",
- T L276: "dispwidget:positions.propulsion.3.3:label": "Temps de fonctionnement cumulé du propulseur",
- B L407: "evt:PROP_CATBED_OVERTEMP:description": "Lit catalytique au-delà de la limite de température",
- B L408: "evt:PROP_CATBED_UNDERTEMP:description": "Lit catalytique sous le minimum en armé/tir",
- B L419: "evt:PROP_UNDERPERFORMANCE:description": "Poussée inférieure à la prévision (empoisonnement du lit catalytique / restriction d'alimentation)",
- B L531: "fail:prop.leak:effect": "Perte continue d'ergol : la masse du réservoir (0x0B02) baisse et la pression en mode blowdown (0x0B01) décroît plus vite qu
- B L533: "fail:prop.tank_overpressure:effect": "Emballement thermique du pressurisant : la pression du réservoir (0x0B01) est forcée à 24 bar + 4 bar x amplitu
- B L535: "fail:prop.thrust_degraded:effect": "Réduit la poussée fournie (dégradation du lit catalytique) : la poussée délivre moins de dv que prévu. Émet PROP_
- T L536: "fail:prop.thrust_degraded:label": "Sous-performance du propulseur",
- B L718: "failval:eps.overcurrent.line_index.8:label": "8 — propulsion (réch. lit catalytique + vannes)",
- B L739: "failval:tcs.heater_failure.circuit.thruster:label": "Réchauffeur du lit catalytique du propulseur",
- B L742: "failval:tcs.heater_open_circuit.circuit.thruster:label": "Réchauffeur du lit catalytique du propulseur",
- B L745: "failval:tcs.heater_stuck_on.circuit.thruster:label": "Réchauffeur du lit catalytique du propulseur",
- B L938: "obcp:orbit_manoeuvre:description": "Ligne prop. en marche, préchauffage du lit catalytique, chargement de la poussée, armement, exécution, désarmemen
- B L1353: "qc:PROP_CATBED_OFF:label": "Préchauffage lit cata. OFF",
- B L1354: "qc:PROP_CATBED_ON:label": "Préchauffage lit cata. ON",
- B L1502: "s12:2821.36:description": "Lit catalytique hors de -20..300 C",
- B L1503: "s12:2821.36:name": "PROP bande de température du lit catalytique",
- B L1504: "s12:2821.37:description": "Lit catalytique hors bande de façon critique (seuil d'abandon)",
- B L1505: "s12:2821.37:name": "PROP surchauffe du lit catalytique",
- B L1562: "s19:prop_abort_on_catbed_overtemp:description": "Surchauffe du lit catalytique -> abandonner la poussée",
- B L1626: "scn:prop_burn_eclipse_power:briefing": "Une alerte de conjonction impose une poussée d'évitement de débris lors d'un passage qui\ndéborde sur l'entré
- B L1628: "scn:prop_slow_leak:briefing": "L'impact d'un micrométéoroïde sur une ligne d'alimentation provoque une fuite d'ergol très lente\n(2 mg/s) qui s'insta
- B L1630: "scn:prop_underperformance:briefing": "L'empoisonnement du lit catalytique a réduit la poussée à 55 % de la prévision. La\ndégradation est injectée av
- T L1631: "scn:prop_underperformance:name": "Sous-performance du propulseur",
- B L1632: "scn:prop_valve_stuck_open:briefing": "Pendant la HK de routine après passage, la branche A des vannes à verrouillage se bloque\nouverte à T+300s et l
- B L1788: "scnresp:prop_slow_leak.0:description": "Détecter la lente baisse de pression/masse d'un passage à l'autre (tendance de 0x0B01/0x0B02 ; surveillance d
- B L1793: "scnresp:prop_underperformance.2:description": "Replanifier une poussée de correction selon NOM-004 avec le facteur de performance mesuré ; ouvrir une
- B L1794: "scnresp:prop_valve_stuck_open.0:description": "Détecter l'alarme de vitesse de variation de pression (delta) 0x0B01 et les événements PROP_VALVE_FAUL
- B L1924: "tc:HEATER_THRUSTER:description": "Réchauffeur du propulseur marche/arrêt",
- B L1980: "tc:PROP_ARM:description": "Armer le système propulsif (en deux temps : exige PROP_SET_BURN dans les 300 s et le code d'armement). Exécute tous les ve
- B L1983: "tc:PROP_GET_STATUS:description": "Rapport d'état de la propulsion à la demande -> TM(8,2) : état, pression réservoir, ergol, lit catalytique, dv rest
- T L2144: "tcarg:HEATER_AUTO_MODE.circuit:description": "0=batterie, 1=OBC, 2=propulseur",
- T L2147: "tcarg:HEATER_SET_SETPOINT.circuit:description": "0=batterie, 1=OBC, 2=propulseur",
- B L2150: "tcarg:HEATER_THRUSTER.on:description": "0=arrêt, 1=marche",
- B L2204: "tcarg:PROP_SET_LIMITS.catbed_max_c:description": "Abandon au-dessus de cette température du lit catalytique (défaut 350)",
- T L2320: "tcarg:TCS_SET_HEATER_DUTY_LIMIT.circuit:description": "0=batterie, 1=OBC, 2=propulseur",
- B L2569: "tm:eps.pl_prop:description": "Ligne d'alimentation propulsion (réchauffeur du lit catalytique + commandes de vannes ; DERNIÈRE dans l'ordre de délest
- B L2705: "tm:prop.arm_inhibit_mask:description": "Masque des verrouillages bloquant l'armement : b0 lit catalytique, b1 pression réservoir, b2 ergol, b3 mode A
- B L2712: "tm:prop.catbed_ready_eta:description": "Temps avant que la température du lit catalytique atteigne interlocks.catbed_min_c (subsystems/prop.yaml) à l
- B L2713: "tm:prop.catbed_temp:description": "Température du lit catalytique (copie de tcs.temp_thruster 0x0409)",
- B L2720: "tm:prop.leak_rate:description": "Débit de fuite d'ergol (0 en nominal ; la surveillance de variation 0x0B01 détecte une fuite en premier)",
- B L2722: "tm:prop.power_draw:description": "Consommation instantanée de la propulsion (vannes en armé/tir + réchauffeur du lit catalytique) — la ligne prop. de
- B L2728: "tm:prop.tank_pressure:description": "Pression réservoir/alimentation (mode blowdown 22.00 -> 9.33 bar)",
- T L2732: "tm:prop.total_on_time:description": "Temps de fonctionnement cumulé du propulseur",
- B L2741: "tm:tcs.htr_duty_thruster:description": "Rapport cyclique du réchauffeur du lit catalytique du propulseur (Phase D : vrai réchauffeur de lit catalytiq
- B L2749: "tm:tcs.htr_thruster:description": "État du réchauffeur du lit catalytique du propulseur (12 W, ligne prop. de l'EPS, S8 func 42)",
- B L2762: "tm:tcs.temp_thruster:description": "Température du lit catalytique du propulseur (verrouillage d'armement de la propulsion >= 180 C)",

### `sim/packages/smo-common/src/smo_common/ui/viz/attitude3d.js`

- T L492: // thrusters: nozzle cone opening opposite the thrust axis
- T L493: for (const th of geo.thrusters \|\| []) {

### `sim/packages/smo-mcs/src/smo_mcs/derived_params.py`

- B L7: full, data to fit, catbed to ready — was mental arithmetic over data the
- B L47: "prop.catbed_ready_eta": 0x0808,
- B L241: out.update(self._prop_catbed_eta(prop, state))
- B L401: def _prop_catbed_eta(self, prop: dict, state: dict) -> dict:
- B L402: name = "prop.catbed_ready_eta"
- B L403: # prop.catbed_temp (0x0B05) mirrors tcs.temp_thruster (0x0409).
- B L404: temp = prop.get("catbed_temp")
- T L406: temp = (state.get("tcs") or {}).get("temp_thruster")
- B L409: name, "s", reason="no catbed temperature telemetry received")}
- B L410: threshold = self._catbed_min_c
- B L414: reason="catbed ready threshold not configured")}
- B L415: slope, why = self._slope_per_s("prop.catbed_temp")
- T L417: slope, why = self._slope_per_s("tcs.temp_thruster")
- B L427: _catbed_min_c: Optional[float] = None
- B L429: def set_catbed_threshold(self, value: Optional[float]) -> None:
- B L430: self._catbed_min_c = None if value is None else float(value)

### `sim/packages/smo-mcs/src/smo_mcs/server.py`

- B L639: self._derived_engine.set_catbed_threshold(
- B L640: (_prop_cfg.get("interlocks") or {}).get("catbed_min_c"))
- B L642: logger.debug("prop.yaml catbed threshold unavailable: %s", e)

### `sim/packages/smo-mcs/src/smo_mcs/static/index.html`

- B L2366: <!-- Thruster / catalyst bed -->
- T L2367: <rect id="prop-svg-thruster" x="582" y="50" width="96" height="50" rx="4" class="svg-eq-box off"/>
- T L2368: <text x="630" y="68" class="svg-label" style="font-size:8px;font-weight:700;fill:#F0B429;">THRUSTER</text>
- B L2369: <text x="630" y="81" class="svg-label-sm" id="prop-svg-catbed">-- C</text>
- B L2439: ARM runs every interlock in 0x0B15; the catbed must reach 180 &deg;C first.
- B L6947: html += `<tr title="catbed heater 12 W + valve drivers 2 W, armed only; on-demand parameters">`
- B L6949: + `<div style="color:var(--text-tertiary);font-size:9px;">catbed 12 W + valves 2 W, armed only — on-demand (0x014A/0x014B)</div></td>`
- B L7092: 'prop-tank-p': 0x0B01, 'prop-tank-mass': 0x0B02, 'prop-catbed': 0x0B05,
- B L9171: 0: 'none', 1: 'attitude error', 2: 'low feed pressure', 3: 'catbed overtemp',
- B L9183: {bit: 0,  label: 'CATBED',      hint: 'Catalyst bed below 180 °C — run the catbed preheat (TCS func 42) and wait'},
- B L9184: {bit: 1,  label: 'TANK P',      hint: 'Tank/feed pressure outside the operating band (0x0B01)'},
- B L9191: {bit: 8,  label: 'VALVES',      hint: 'Latch valves not in the required configuration (PROP_ISO_OPEN)'},
- B L9319: ['Tank pressure', 0x0B01, 2, 'bar', 'prop-tank-p'],
- B L9322: ['Catbed temperature', 0x0B05, 1, '°C', 'prop-catbed'],
- B L9326: ['Latch A', 0x0B06, null, null, null],
- B L9327: ['Latch B', 0x0B07, null, null, null],
- B L9328: ['Flow-control valve', 0x0B08, null, null, null],
- B L9404: pushChartData('prop-chart-tank', t, [param(0x0B01) \|\| 0, param(0x0B03) \|\| 0]);
- B L9412: const p1 = param(0x0B01), mass = param(0x0B02), catbed = param(0x0B05);
- B L9415: setText('prop-svg-catbed', catbed != null ? catbed.toFixed(0) + ' C' : '-- C');
- B L9425: const la = param(0x0B06), lb = param(0x0B07), fcv = param(0x0B08);
- B L9441: if (catbed != null) {
- B L9442: if (catbed > 350) thrCls = 'alarm';
- B L9443: else if (catbed >= 180) thrCls = firing ? 'nominal' : 'warning';
- T L9445: setSvgBoxClass('prop-svg-thruster', thrCls);

### `sim/packages/smo-mcs/src/smo_mcs/static/modern/i18n/fr.json`

- B L391: "Catbed ready ETA": "Lit catalytique prêt (ETA)",
- T L566: "THRUSTER": "PROPULSEUR",
- B L597: "CATBED": "LIT CATA.",
- B L988: "no catbed temperature telemetry received": "aucune télémesure de température du lit catalytique reçue",
- B L989: "catbed ready threshold not configured": "seuil de disponibilité du lit catalytique non configuré",

### `sim/packages/smo-mcs/src/smo_mcs/static/modern/mcs.js`

- B L1252: "0x0503", "0x0406", "0x0407", "0x0408", "0x0601", "0x0604", "0x0B01", "0x0302", "0x0312"];
- B L1613: // 0x0B01 pressure trend (S12 delta monitor).
- B L1614: key: ["0x0B01", "0x0B03", "0x0B04", "0x0B05", "0x0B0C", "0x0B02"],
- B L1621: equipment: [["TANK", "0x0B01", "bar"], ["LATCH A", "0x0B06", ""], ["LATCH B", "0x0B07", ""],
- B L1622: ["FCV", "0x0B08", ""], ["CATBED", "0x0B05", "°C"], ["INHIBIT", "0x0B15", ""]] },
- B L1955: prp: ["prop.catbed_ready_eta"],
- B L1966: "prop.catbed_ready_eta": "Catbed ready ETA",
- B L5892: "pass capacity is zero", "no catbed temperature telemetry received",
- B L5893: "catbed ready threshold not configured",

### `sim/packages/smo-mcs/src/smo_mcs/static/modern/pictorial.js`

- B L31: tcs: ["0x0406", "0x0407"], ttc: ["0x0502"], payload: ["0x0601", "0x0604"], prop: ["0x0B01"] };
- B L132: row(t("tank"), U(s.get("0x0B01"), "bar"), 1, "0x0B01"), row(t("ΔV left"), U(s.get("0x0B0C"), "m/s"), 1, "0x0B0C")] },

### `sim/packages/smo-planner/src/smo_planner/activity_scheduler.py`

- B L73: # dump dwell, the catbed preheat, the desat itself);
- B L213: # catbed preheat, the desaturation itself) plus a round-trip allowance per

### `sim/packages/smo-simulator/src/smo_simulator/engine.py`

- T L1268: for circuit in (0, 1, 2):   # battery, obc, thruster
- T L4676: s.htr_thruster = False
- T L4688: s.temp_thruster = ambient
- B L5038: 'tank_pressure_bar': round(p.get(0x0B01, 0), 2),
- B L5040: 'catbed_temp_C': round(p.get(0x0B05, 0), 1),

### `sim/packages/smo-simulator/src/smo_simulator/instructor/divergence.py`

- B L212: ("fpa", 0x0408, "FPA"), ("thruster", 0x0409, "Catalyst bed"),

### `sim/packages/smo-simulator/src/smo_simulator/instructor/static/modern/i18n/fr.json`

- B L553: "Catalyst bed temperature": "Température du lit catalytique",
- B L619: "Catalyst bed": "Lit catalytique",

### `sim/packages/smo-simulator/src/smo_simulator/instructor/static/modern/views.js`

- B L33: "FPA temperature", "Catalyst bed temperature", "Battery state of charge", "Bus voltage", "Power generated",
- T L204: thruster: [70, 336], panel_mz: [390, 330], fpa: [710, 336],
- B L210: ttc: "TT&C", aocs: "AOCS", prop: "Propulsion", thruster: "Catalyst bed", panel_mz: "−Z radiator",
- T L213: const TH_LIM = { obc: [-20, -10, 50, 60], battery: [0, 5, 35, 40], thruster: [-5, 5, 120, 150] };

### `sim/packages/smo-simulator/src/smo_simulator/instructor/truth.py`

- T L96: for h in ("battery", "obc", "thruster"):
- B L383: tile("prop", "Propulsion", "power", "Tank", p.get(0x0B01), "bar", 2, "ok"),

### `sim/packages/smo-simulator/src/smo_simulator/models/aocs_basic.py`

- E L43: # thruster still burns prograde (prop.yaml). +Y = +orbit normal (h = r x v),
- T L3203: # thruster genuinely pushes the attitude and loads the wheels — the

### `sim/packages/smo-simulator/src/smo_simulator/models/eps_basic.py`

- B L52: # Phase D: propulsion line (catbed heater 12 W via the TCS thruster
- B L56: ("prop", True, False, "Propulsion (catbed htr + valves)"),
- B L983: # at 0x0B1B (valve drivers while ARMED/FIRING + the 12 W catbed heater
- T L984: # when the TCS thruster circuit 0x041B is energised) — Phase B

### `sim/packages/smo-simulator/src/smo_simulator/models/prop_basic.py`

- B L3: 1U green-monopropellant (LMP-103S/ADN-class) blowdown module, single
- T L4: thruster on -X firing along +X body. Deliberately minimal: the system exists
- B L10: Physics (isothermal blowdown):
- T L28: docs/PROPULSION_GUIDE.md): multi-thruster TVC, pressurant venting, plane
- B L30: transients, non-isothermal blowdown, slosh/CG migration, inertia coupling.
- B L55: INH_CATBED = 1 << 0
- B L69: INH_CATBED: (0x0B01, "catalyst bed below minimum temperature"),
- B L73: INH_ATT_ERR: (0x0B05, "attitude error above the arm limit"),
- B L74: INH_SOC: (0x0B06, "battery SoC below the arm limit"),
- B L75: INH_PHASE: (0x0B07, "spacecraft not in NOMINAL phase"),
- B L76: INH_ECLIPSE: (0x0B08, "burn not permitted in eclipse"),
- B L83: _P_CATBED = 0x0409       # tcs.temp_thruster (catalyst bed)
- B L90: # Valve state enum (0x0B06/07/08)
- B L99: # Injected overpressure floor [bar], 0 = no injection. The blowdown
- B L106: catbed_temp_c: float = 5.0     # mirror of 0x0409 for status/telemetry
- B L139: lim_catbed_max_c: float = 350.0
- B L151: _prev_catbed_under: bool = False
- B L152: _prev_catbed_over: bool = False
- B L159: """Minimal blowdown monoprop model (debris avoidance + drag make-up)."""
- B L179: self._catbed_heater_w = 12.0
- B L185: "catbed_min_c": 180.0,
- B L215: self._catbed_heater_w = float(g("catbed_heater_w", self._catbed_heater_w))
- B L226: s.lim_catbed_max_c = float(ab.get("catbed_max_c", s.lim_catbed_max_c))
- B L242: # ── Blowdown physics helpers ─────────────────────────────────────
- B L245: """Isothermal blowdown: P = P0 * V_ull0 / (V_tank - m_p/rho)."""
- B L282: if s.catbed_temp_c < float(self._ilk["catbed_min_c"]):
- B L283: mask \|= INH_CATBED
- B L323: s.catbed_temp_c = float(shared_params.get(_P_CATBED, s.catbed_temp_c))
- B L345: # seep. Visible only through the 0x0B01 delta monitor + 0x0B16.
- B L354: # Blowdown pressure follows the propellant load, unless an injected
- B L380: if s.catbed_temp_c > s.lim_catbed_max_c:
- B L382: f"catbed {s.catbed_temp_c:.0f} C over limit",
- B L390: self._abort(AB_VALVE, "latch valves closed mid-burn", orbit_state)
- B L516: ("_prev_catbed_under",
- B L518: and s.catbed_temp_c < float(self._ilk["catbed_min_c"]),
- B L520: f"PROP_CATBED_UNDERTEMP: {s.catbed_temp_c:.0f} C"),
- B L521: ("_prev_catbed_over", s.catbed_temp_c > s.lim_catbed_max_c,
- B L522: 0x0809, "HIGH", f"PROP_CATBED_OVERTEMP: {s.catbed_temp_c:.0f} C"),
- B L539: # only non-zero while FIRING (0x0B08 fcv_state = 1).
- B L542: sp[0x0B01] = s.tank_p_bar + p_noise
- B L546: sp[0x0B05] = s.catbed_temp_c
- B L547: sp[0x0B06] = float(s.latch_a)
- B L548: sp[0x0B07] = float(s.latch_b)
- B L549: sp[0x0B08] = 1.0 if s.fcv_open else 0.0
- T L566: # Non-zero only while the thruster actually fires.
- B L578: # load while ARMED/FIRING + the catbed heater when the TCS thruster
- B L582: draw += self._catbed_heater_w
- B L713: s.lim_catbed_max_c = float(cmd.get("catbed_max_c",
- B L714: s.lim_catbed_max_c))
- B L746: "catbed_c": round(s.catbed_temp_c, 1),
- B L779: "blowdown pressure (0x0B01) decays faster than the burn "
- B L786: name="latch_stuck_open", label="Latch valve stuck open",
- B L787: effect="Selected latch valve reads FAULT and cannot be closed; "
- B L792: enum("branch", "Latch valve", [0, 1],
- T L800: name="thrust_degraded", label="Thruster underperformance",
- B L801: effect="Scales delivered thrust (catalyst bed degradation): the "
- B L812: effect="Pressurant thermal runaway: tank pressure (0x0B01) is "
- B L866: return {0x0B00: float(s.state), 0x0B01: s.tank_p_bar,

### `sim/packages/smo-simulator/src/smo_simulator/models/tcs_basic.py`

- B L10: - Thruster (catalyst-bed) heater: REAL as of Phase D — 12 W catbed preheat
- B L11: for the green-monoprop module, commanded via HEATER_THRUSTER (S8 func 42,
- T L49: temp_fpa: float = -5.0; temp_thruster: float = 5.0
- T L51: htr_thruster: bool = False
- T L65: htr_thruster_failed: bool = False; cooler_failed: bool = False
- B L73: # Thruster (catbed) heater defaults to MANUAL: preheat is an explicit
- B L74: # NOM-013 step via HEATER_THRUSTER func 42, not an automatic thermostat.
- T L76: htr_thruster_manual: bool = True
- T L80: # heated zone (battery / obc / thruster), in degC (negative = colder).
- T L87: htr_thruster_stuck_on: bool = False
- T L91: htr_thruster_open_circuit: bool = False
- T L95: htr_duty_thruster: float = 0.0  # Thruster heater duty cycle (0-100%)
- T L99: "battery": 0.0, "obc": 0.0, "thruster": 0.0
- B L111: # Phase D: catbed hold band (auto mode) — thermostat on below 190 C,
- T L113: htr_thruster_setpoint_on_c: float = 190.0
- T L114: htr_thruster_setpoint_off_c: float = 230.0
- T L117: htr_thruster_duty_limit_pct: float = 100.0
- T L125: _prev_htr_thruster_on: bool = False
- T L131: _prev_htr_thruster_failed: bool = False
- T L134: _prev_htr_thruster_stuck_on: bool = False
- T L165: _HEATER_POWER = {"battery": 8.0, "obc": 4.0, "thruster": 12.0}
- T L167: "thruster": (230.0, 190.0)}
- T L168: # Phase D retires the last leg of defect #31: the thruster circuit now
- T L169: # drives the REAL green-monoprop catalyst-bed heater (12 W, EPS `prop`
- T L177: "panel_pz":800,"panel_mz":800,"obc":900,"battery":1200,"fpa":120,"thruster":1200}
- T L179: "panel_pz":3000,"panel_mz":3000,"obc":800,"battery":2000,"fpa":100,"thruster":50}
- T L327: "temp_thruster":0x0409,"htr_battery":0x040A,"htr_obc":0x040B,
- T L328: "cooler_fpa":0x040C,"htr_thruster":0x041B,
- T L413: "panel_pz", "panel_mz", "obc", "battery", "thruster")
- T L467: "battery": "battery", "obc": "obc", "thruster": "thruster"}))
- T L653: if line == "prop" and self._state.htr_thruster:
- B L654: # The catbed heater rides on the prop line; its heat is
- T L655: # applied to the thruster node below.
- T L656: w = max(0.0, w - self._HEATER_POWER["thruster"])
- B L898: # Thruster catbed (Phase D): gated on the EPS `prop` line (0x014A);
- T L903: s.htr_thruster = False   # no power -> heater off
- T L904: elif not s.htr_thruster_manual:
- T L905: self._thermostat_control("thruster", s.temp_thruster)
- T L906: if s.htr_thruster_stuck_on:
- T L907: s.htr_thruster = True
- T L913: for circuit in ("battery", "obc", "thruster"):
- T L921: s.htr_battery = s.htr_obc = s.htr_thruster = False
- T L923: for circuit in ("battery", "obc", "thruster"):
- B L943: # Catbed decomposition heat while FIRING (prop.state 0x0B00 == 2).
- T L944: if "thruster" in idx and int(shared_params.get(0x0B00, 0)) == 2:
- T L945: power[idx["thruster"]] += 30.0
- T L1004: for circuit in ("battery", "obc", "thruster"):
- T L1019: if s.htr_thruster:
- T L1020: s.htr_total_power_w += self._HEATER_POWER["thruster"]
- T L1033: "fpa", "thruster")}
- T L1046: shared_params[p.get("temp_thruster",0x0409)] = s.temp_thruster + drift.get("thruster", 0.0)
- T L1052: # Phase D: htr_thruster publishes at 0x041B (0x040D belongs to
- T L1055: shared_params[p.get("htr_thruster", 0x041B)] = 1 if s.htr_thruster else 0
- T L1073: shared_params[0x0410] = s.htr_duty_thruster
- T L1145: "thruster": 0x014A}.get(circuit)
- T L1148: line_no = {"battery": 5, "obc": 6, "thruster": 8}[circuit]
- T L1160: circuits = ["battery", "obc", "thruster"]
- T L1186: circuits = ["battery", "obc", "thruster"]
- T L1253: circuits = ["battery", "obc", "thruster"]
- T L1281: "temp_thruster": self._state.temp_thruster,
- T L1293: _HEATER_CIRCUITS = ["battery", "obc", "thruster"]
- B L1294: _HEATER_LABELS = ["Battery heater", "OBC heater", "Thruster catbed heater"]
- T L1296: _ZONES = ["battery", "obc", "fpa", "thruster",
- T L1363: enum("zone", "Heated zone", ["battery", "obc", "thruster"],
- T L1364: labels=["BATTERY", "OBC", "THRUSTER"], default="battery"),
- T L1413: if zone in ("battery", "obc", "thruster"):

### `sim/packages/smo-simulator/src/smo_simulator/service_dispatch.py`

- B L972: "att_err_max_deg, p_min_bar, catbed_max_c, t_burn_max_s "
- B L978: "catbed_max_c": cb_max, "t_burn_max_s": t_max})
- B L997: float(st.get("catbed_c", 0.0)),
- T L1825: circuits = {40: "battery", 41: "obc", 42: "thruster"}
- B L1828: 42: "HEATER_THRUSTER"}
- T L1848: "circuit(u8, 0=battery 1=obc 2=thruster) + on_temp(f32) "
- T L1862: "0=battery, 1=obc, 2=thruster")
- T L1871: "circuit(u8, 0=battery 1=obc 2=thruster) + "
- T L1915: "temp_obc", "temp_battery", "temp_fpa", "temp_thruster",

## sim/tests (20 files; B 57, E 1, T 18)

### `sim/tests/slow_tests.txt`

- B L160: tests/test_simulator/test_prop_engine.py::TestEPSBilling::test_catbed_preheat_reaches_arm_interlock_in_20_min  # 11s

### `sim/tests/test_common/test_ui_viz_geometry.py`

- T L81: def test_thruster_axis_matches_prop_yaml(geo):
- T L83: assert geo["thrusters"][0]["thrust_axis"] == pytest.approx(prop["thrust_axis"])
- T L113: (lambda g: g["thrusters"][0].pop("thrust_axis"), "missing thrust_axis"),

### `sim/tests/test_content/test_power_line_before_command.py`

- B L40: (re.compile(r"^HEATER_THRUSTER$"), r"on=1", 8),

### `sim/tests/test_content/test_s19_rules_content.py`

- B L83: 8003: "prop",     # -> abort burn on catbed overtemp

### `sim/tests/test_e2e_browser/inventory_checklist.md`

- B L108: \| PROP status / interlocks 0x0B15 / feed SVG / tank table / burn / dV budget / charts / events \| PRP L2 (`sch-prp`, key params incl. 0x0B01, AND table

### `sim/tests/test_mcs/test_derived_params.py`

- B L39: eng.set_catbed_threshold(180.0)
- B L157: def test_catbed_eta(self, engine, archive):
- B L158: _feed(archive, "prop.catbed_temp",
- B L160: out = engine.compute({"prop": {"catbed_temp": 120.0}})
- B L161: ent = out["prop.catbed_ready_eta"]
- B L166: def test_catbed_already_ready_is_zero(self, engine, archive):
- B L167: _feed(archive, "prop.catbed_temp",
- B L169: out = engine.compute({"prop": {"catbed_temp": 250.0}})
- B L170: assert out["prop.catbed_ready_eta"]["value"] == 0.0
- B L171: assert out["prop.catbed_ready_eta"]["valid"] is True

### `sim/tests/test_mcs/test_modern_page_behaviour.py`

- B L920: assert out["inhib"][0]["label"] == "catbed"

### `sim/tests/test_mcs/test_prop_display.py`

- B L47: # catbed cold (interlock bit 0) and no burn loaded (bit 10).
- B L54: '0x0B00': 0, '0x0B15': 0x0401, '0x0B01': 21.4, '0x0B02': 398.0,
- B L55: '0x0B03': 99.5, '0x0B04': 18.0, '0x0B05': 12.0, '0x0B06': 0,
- B L56: '0x0B07': 0, '0x0B08': 0, '0x0B09': 330.0, '0x0B0A': 220.0,
- B L112: for expected in ("CATBED", "TANK P", "PROPELLANT", "AOCS MODE",
- B L136: assert "CATBED" in out["verdict"] and "NO BURN LOADED" in out["verdict"]
- B L209: state.params['0x0B06'] = 1; state.params['0x0B07'] = 2;
- B L225: assert "0x0B01" in out["tank"] and "21.40 bar" in out["tank"]
- B L261: # The catbed must reach 180 C before ARM passes its interlocks, so the
- B L263: assert "HEATER_THRUSTER" in by_cmd

### `sim/tests/test_mcs/test_staleness_cadence.py`

- B L372: """0x0B01 (prop tank pressure) with SID 9 off and no value ever seen."""
- B L377: const d = paramFreshnessDetail(0x0B01);
- B L379: cell: paramCell(0x0B01, '--') };

### `sim/tests/test_mcs/test_vr_requests.py`

- T L81: await desk.on_text(c, json.dumps({"type": "request", "request": "fire_thrusters"}))

### `sim/tests/test_planner/test_activity_funcids.py`

- B L101: # Phase D: prop-line on (19), burn-capable AOCS mode (0), latch valves
- B L102: # open (113 — its absence made PROP_ARM refuse 0x0B09), catbed preheat

### `sim/tests/test_planner/test_fly_a_plan.py`

- B L19: * ``orbit_manoeuvre`` never opened a latch valve (PROP_ARM refused 0x0B09),
- B L21: continuously-varying catbed temperature for EQUALITY, and booked 1500 s for
- B L741: # The latch valve was opened (its absence made PROP_ARM refuse
- B L744: assert float(flight.p("prop.catbed_temp")) >= 180.0
- B L758: # Restoration: safed, valves shut, catbed heater off.

### `sim/tests/test_remediation_phase01.py`

- T L311: def test_setpoint_rejected_for_heaterless_thruster_circuit(engine):
- T L320: # thruster (idx 2) gained a real heater circuit in the propulsion build,

### `sim/tests/test_simulator/test_body_frame_convention.py`

- T L5: the GPS antenna. +X stays along-track (the -X thruster still burns prograde)

### `sim/tests/test_simulator/test_breakpoint_round_trip.py`

- B L109: # (loaded burn, partial dv integrated, valves open, catbed hot). Set
- B L124: ps.catbed_temp_c = 214.0

### `sim/tests/test_simulator/test_failure_injection_effect.py`

- B L14: * ``prop.tank_overpressure`` wrote ``tank_p_bar``, which the blowdown relation

### `sim/tests/test_simulator/test_missing_argument_refusal.py`

- T L67: eng.params[0x014A] = 1                          # thruster heater line
- B L116: (42, "HEATER_THRUSTER", "on", "True (thruster heater ON)"),

### `sim/tests/test_simulator/test_prop_basic.py`

- B L4: machine + every arm interlock (distinct rejection codes), blowdown physics
- B L35: 0x0409: 200.0,   # catbed temp
- B L156: ("cold_catbed", {0x0409: 100.0}, 0x0B01),
- B L158: ("att_error", {0x0217: 3.5}, 0x0B05),
- B L159: ("low_soc", {0x0101: 30.0}, 0x0B06),
- B L160: ("phase", {0x0129: 4}, 0x0B07),
- B L182: assert not r["success"] and r["error_code"] == 0x0B08
- B L205: def test_cold_catbed_named_in_mask(self):
- B L209: "catbed bit must be set in 0x0B15 while the bed is cold"
- B L234: def test_blowdown_curve_monotonic_to_eol(self):
- B L235: """P follows the isothermal blowdown from 22.0 to 9.33 bar as the
- B L347: assert sp[0x0B06] == 2.0   # fault

### `sim/tests/test_simulator/test_prop_engine.py`

- T L44: eng.subsystems["tcs"]._state.temp_thruster = max(
- T L45: eng.subsystems["tcs"]._state.temp_thruster, 200.0)
- T L205: tcs._state.temp_thruster = 200.0
- B L231: """Quiescent 0 W; catbed heater 12 W; +2 W valves when armed
- B L238: # Catbed heater on (func 42 manual)
- T L240: r = tcs.handle_command({"command": "heater", "circuit": "thruster",
- T L260: {"command": "heater", "circuit": "thruster", "on": True})
- B L264: def test_catbed_preheat_reaches_arm_interlock_in_20_min(self):
- B L265: """12 W into the C=50 J/K, tau=1200 s catbed node reaches 180 C in
- B L269: # plain ticks — settle()/hold_attitude would pin the catbed hot
- T L272: assert tcs._state.temp_thruster < 100.0
- T L273: assert tcs.handle_command({"command": "heater", "circuit": "thruster",
- T L276: while tcs._state.temp_thruster < 180.0 and t < 2400.0:
- B L279: assert tcs._state.temp_thruster >= 180.0, "catbed never reached 180 C"

### `sim/tests/test_simulator/test_subsystem_enhancements.py`

- T L409: def test_thruster_heater_always_off(self):
- E L410: """EOSAT-1 has no thrusters — thruster heater should always be OFF."""
- T L415: assert model._state.htr_thruster is False

## sim/tools (2 files; B 4, E 0, T 2)

### `sim/tools/power_budget.py`

- T L239: # the 12 W catalyst-bed heater while the TCS thruster circuit is energised.
- B L242: PROP_CATBED_W = 12.0
- B L244: #: catbed preheat (NOM-013) then a 32 s burn.
- B L415: # Propulsion: 20 min of catbed preheat then a 32 s burn, once per
- B L418: params[0x0B1B] = ((PROP_CATBED_W if preheat_now else 0.0)

### `sim/tools/procedure_audit.py`

- T L102: #: ever notice `tcs.htr_thruster` (0x040D) when 0x040D is `ttc.pa_backup_temp`.

## sim/workspace (1 files; B 17, E 0, T 0)

### `sim/workspace/audit/procedure_audit.json`

- B L2233: "0x0B01",
- B L2235: "0x0B01",
- B L2238: "0x0B05",
- B L2240: "0x0B06",
- B L2241: "0x0B07",
- B L2333: "HEATER_THRUSTER",
- B L2757: "HEATER_THRUSTER",
- B L2771: "HEATER_THRUSTER",
- B L3102: "HEATER_THRUSTER",
- B L3850: "HEATER_THRUSTER",
- B L3864: "HEATER_THRUSTER",
- B L3881: "0x0B01",
- B L3886: "0x0B06",
- B L4131: "HEATER_THRUSTER",
- B L4140: "HEATER_THRUSTER",
- B L4211: "0x0B01",
- B L4215: "0x0B01",

## tools/TOOL_MAP.md (1 files; B 4, E 0, T 2)

### `tools/TOOL_MAP.md`

- T L134: cfg.geometry -> Geometry(bus_size_m, panels, wings, antennas, thrusters, payload, trackers)
- T L420: sensor selection, pointing error budgets, control performance); S5 (thruster offsets); P1
- B L452: - **Purpose.** A manoeuvre-by-manoeuvre ΔV budget with propellant, tank and pressure blow-down,
- B L454: - **Inputs.** `prop.yaml` (LMP-103S/ADN, 0.400 kg, BOL/EOL Isp 220/196 s, 0.33 N, blow-down
- B L455: 22 → 9.33 bar), mass from loader, manoeuvre list (case YAML), orbit; drag area cases.
- B L456: - **Outputs.** ΔV per manoeuvre and total with margin, propellant per manoeuvre with blow-down

## tools/adcsbud (1 files; B 0, E 0, T 1)

### `tools/adcsbud/README.md`

- T L4: (*Attitude Determination and Control*), also used by S5 (thruster offsets) and P1 (pointing

## tools/c2o_core (4 files; B 2, E 0, T 4)

### `tools/c2o_core/VALIDATION.md`

- B L37: \| 6 \| EOSAT-1 loader \| 513.0 km, 97.39°, dry mass 12.0 kg (`prop.yaml` and `aocs.yaml`), propellant 0.400 kg, wet 12.40 kg; provenance file/key; blob 

### `tools/c2o_core/src/c2o_core/eosat1.py`

- T L394: thrusters: tuple[dict, ...]
- T L770: thrusters=tuple(g.get("thrusters", [])), payload=dict(g.get("payload", {})),

### `tools/c2o_core/tests/test_c2o_core_eosat1_additions.py`

- T L89: assert net.heaters == {"battery": "battery", "obc": "obc", "thruster": "thruster"}  # unchanged
- T L93: assert hs["obc"].on_k == pytest.approx(263.15) and hs["thruster"].off_k == pytest.approx(503.15)

### `tools/c2o_core/tests/test_units.py`

- B L13: assert u.parse("22 bar", "pressure") == 22e5

## tools/compliance (3 files; B 3, E 0, T 0)

### `tools/compliance/VALIDATION.md`

- B L12: \| EOSAT-1 titanium tank variant: 560 cm3 sphere, 1.0 mm Ti-6Al-4V wall, survives with 20.6 J (books/L2 WE 8.3) \| consistency \| 0.477 \| 0.476971 \| ±0.0

### `tools/compliance/benchmarks/casualty_l2_ti_tank.yaml`

- B L3: title: "EOSAT-1 titanium tank variant: 560 cm3 sphere, 1.0 mm Ti-6Al-4V wall, survives with 20.6 J (books/L2 WE 8.3)"

### `tools/compliance/examples/eosat1/eosat1_report.yaml`

- B L19: collision_avoidance_capability: {value: true, source: "prop.yaml monopropellant thruster (LMP-103S/ADN class); CAM allocation 0.6 m/s"}

## tools/dependability (1 files; B 4, E 0, T 1)

### `tools/dependability/examples/eosat1/eosat1_fmeca.yaml`

- B L279: item: Propellant feed (latch valves)
- T L285: probability: {unit: thruster, fraction: 0.25}
- B L286: detection: [{s12: 0x0B01}]
- B L287: compensation: Series latch valves A and B
- B L296: detection: [{s12: 0x0B01}]

## tools/dvbud (22 files; B 184, E 0, T 0)

### `tools/dvbud/README.md`

- B L3: Tool T9 of `tools/TOOL_MAP.md`: delta-v and propellant budgets, blow-down propulsion, finite-burn
- B L30: \| Blow-down \| `BlowdownSystem` (`state`, `burn`, `sequence`, `capability`, `total_impulse`, `firing_time`, `summary`) \| P V_u^n = const; F proportiona
- B L38: open benchmark (TOOL_MAP principle 6). The blow-down model reproduces the EOSAT-1
- B L71: c2o-dvbud blowdown --input examples/eosat1/eosat1_blowdown.yaml
- B L74: c2o-dvbud rocket   --m0 "12.4 kg" --isp 208 --dv "34.32 m/s" --thrust "0.33 N"
- B L92: \| `c2o.dvbud.blowdown/1` \| `propulsion`, `polytropic_n`, `propellant_floor_g`, `sequence {start_propellant, burns [{dv, repeat}]}`, `burn_times [{name
- B L100: \| `eosat1_blowdown.yaml` \| Ch 9, 12, 13: tank volumes, 9.33 bar, 803 N s, 4055 s, disposal burns 329.1 to 449.5 s, 0.0436 kg left, adiabatic 6.62 bar 
- B L111: from c2o_dvbud import BlowdownSystem, perigee_lowering, lifetime_eccentric, Exponential, YEAR
- B L115: system, prov = BlowdownSystem.from_eosat1(eosat1.load())
- B L121: S5 Ch 9, 10, 12, 13 and 15 scripts (`ch09_common.py` blow-down helpers, `ch10_budget.py`,
- B L122: `ch12_rocket_eq.py`, `ch13_blowdown.py` B1-B4, `ch15_disposal.py`, `ch15_sail_sizing.py`) can be
- B L136: * A published open benchmark for the blow-down Isp(P)/F(P) model and for CAM sizing (both are

### `tools/dvbud/VALIDATION.md`

- B L8: Method status (TOOL_MAP principle 6): rocket equation, Hohmann/apsis change, plane changes, drag make-up, finite-burn closed forms and the decay integ
- B L21: \| EOSAT-1 adiabatic blow-down end pressure, N2 gamma 1.40 \| 6.62 \| 6.61732 \| ±0.005 \| pass \| consistency with books/S5 NUMBERS 13-8 (6.62 bar; hand 22
- B L23: \| EOSAT-1 sixth 5.72 m/s disposal burn duration (blow-down) \| 449.5 s \| 449.521 s \| ±0.05 s \| pass \| consistency with prop.yaml (320-480 s) and books/
- B L24: \| EOSAT-1 dv capability, rocket equation at mean Isp 208 s \| 66.88 m/s \| 66.8841 m/s \| ±0.005 m/s \| pass \| consistency with prop.yaml (66.9 m/s) and b
- B L25: \| EOSAT-1 dv capability, isothermal blow-down integrated \| 65.79 m/s \| 65.7861 m/s \| ±0.005 m/s \| pass \| consistency with prop.yaml (65.8 m/s) and boo
- B L28: \| EOSAT-1 dv required, 2 years + disposal, +5 % then +10 % \| 64.14 m/s \| 64.1419 m/s \| ±0.005 m/s \| pass \| consistency with prop.yaml (64.1 m/s) and b
- B L53: \| Finite-burn loss \| Cowell integration with thrust and mass flow (inertial and tracking laws, perigee lowering) against the sinc closed forms \| rel. 
- B L54: \| Blow-down \| quadrature against a fine explicit time-stepping of dm/dt = -F/(Isp g0), dv/dt = F/m; isothermal end pressure against Boyle; n = 1 with 
- B L55: \| Blow-down, book routine \| books/S5 ch09_common.blowdown_state and spend (imported read-only) against the tool \| rel. 1e-3 \| `test_dvbud_eosat1_book.
- B L69: \| H2b / 10-6 \| dv capability, blow-down integrated \| 65.79 \| 65.7861 \| ±0.005 \| m/s \| `eosat1_budget.yaml` \| pass \|
- B L76: \| 10-8 \| margin, blow-down \| 1.64 \| 1.64419 \| ±0.005 \| m/s \| `eosat1_budget.yaml` \| pass \|
- B L77: \| 10-8 \| margin, blow-down to the floor \| 0.84 \| 0.843241 \| ±0.005 \| m/s \| `eosat1_budget.yaml` \| pass \|
- B L81: \| 13-1 \| propellant volume \| 322.6 \| 322.581 \| ±0.05 \| cm3 \| `eosat1_blowdown.yaml` \| pass \|
- B L82: \| 13-1 \| initial ullage \| 237.4 \| 237.419 \| ±0.05 \| cm3 \| `eosat1_blowdown.yaml` \| pass \|
- B L83: \| 13-2 \| blow-down ratio \| 2.36 \| 2.3587 \| ±0.005 \| - \| `eosat1_blowdown.yaml` \| pass \|
- B L84: \| 13-2 \| end pressure, isothermal \| 9.33 \| 9.32719 \| ±0.005 \| bar \| `eosat1_blowdown.yaml` \| pass \|
- B L85: \| 12-1 \| capability, BOL Isp \| 70.7 \| 70.7428 \| ±0.05 \| m/s \| `eosat1_blowdown.yaml` \| pass \|
- B L86: \| 12-3 \| capability, EOL Isp \| 63 \| 63.0254 \| ±0.05 \| m/s \| `eosat1_blowdown.yaml` \| pass \|
- B L87: \| 12-4 / H2c \| total impulse, mean Isp \| 816 \| 815.913 \| ±0.5 \| N s \| `eosat1_blowdown.yaml` \| pass \|
- B L88: \| 12-5 \| total impulse, blow-down \| 803 \| 802.758 \| ±0.5 \| N s \| `eosat1_blowdown.yaml` \| pass \|
- B L89: \| 12-6 / H2c \| firing time, blow-down \| 4055 \| 4055.15 \| ±0.5 \| s \| `eosat1_blowdown.yaml` \| pass \|
- B L90: \| 13-7 \| mean thrust \| 0.198 \| 0.19796 \| ±0.0005 \| N \| `eosat1_blowdown.yaml` \| pass \|
- B L91: \| 13-7 \| mass-averaged Isp \| 204.6 \| 204.646 \| ±0.05 \| s \| `eosat1_blowdown.yaml` \| pass \|
- B L92: \| 12-9 \| mass flow at BOL \| 0.000153 \| 0.000152957 \| ±5e-07 \| kg/s \| `eosat1_blowdown.yaml` \| pass \|
- B L93: \| 9-20 \| disposal burn 1 duration \| 329.1 \| 329.104 \| ±0.05 \| s \| `eosat1_blowdown.yaml` \| pass \|
- B L94: \| 9-21 \| disposal burn 6 duration \| 449.5 \| 449.521 \| ±0.05 \| s \| `eosat1_blowdown.yaml` \| pass \|
- B L95: \| 9-22 \| propellant left after disposal \| 0.0436 \| 0.0435856 \| ±5e-05 \| kg \| `eosat1_blowdown.yaml` \| pass \|
- B L96: \| 13-9 \| first disposal burn propellant \| 0.0348 \| 0.0347856 \| ±5e-05 \| kg \| `eosat1_blowdown.yaml` \| pass \|
- B L97: \| 9-5 \| a + 1 km burn, BOL, constant thrust \| 20.7 \| 20.7305 \| ±0.05 \| s \| `eosat1_blowdown.yaml` \| pass \|
- B L98: \| 9-5 \| a + 1 km burn, BOL, blow-down \| 20.8 \| 20.8396 \| ±0.05 \| s \| `eosat1_blowdown.yaml` \| pass \|
- B L99: \| 9-7 \| planner 0.85 m/s burn, blow-down \| 32.2 \| 32.1983 \| ±0.05 \| s \| `eosat1_blowdown.yaml` \| pass \|
- B L100: \| 11-3 \| CAM 29.4 mm/s burn, BOL \| 1.1 \| 1.10473 \| ±0.005 \| s \| `eosat1_blowdown.yaml` \| pass \|
- B L101: \| 13-4 \| N2 pressurant mass \| 6 \| 6.00317 \| ±0.005 \| g \| `eosat1_blowdown.yaml` \| pass \|
- B L102: \| 13-5 \| stored gas energy \| 1306 \| 1305.81 \| ±0.5 \| J \| `eosat1_blowdown.yaml` \| pass \|
- B L103: \| 13-8 \| adiabatic end pressure \| 6.62 \| 6.61732 \| ±0.005 \| bar \| `eosat1_blowdown.yaml` \| pass \|
- B L104: \| 13-8 \| adiabatic end gas temperature \| -65.2 \| -65.1702 \| ±0.05 \| degC \| `eosat1_blowdown.yaml` \| pass \|
- B L105: \| 13-8 \| adiabatic end thrust \| 0.099 \| 0.0992598 \| ±0.0005 \| N \| `eosat1_blowdown.yaml` \| pass \|

### `tools/dvbud/benchmarks/eosat1_10_7_capability_floor.yaml`

- B L5: inputs: {case: eosat1_budget.yaml, path: "capability/blowdown_floor/capability_m_s"}

### `tools/dvbud/benchmarks/eosat1_13_8_adiabatic_end_pressure.yaml`

- B L3: title: "EOSAT-1 adiabatic blow-down end pressure, N2 gamma 1.40"
- B L5: inputs: {case: eosat1_blowdown.yaml, path: "gas/p_end_adiabatic_bar"}

### `tools/dvbud/benchmarks/eosat1_9_21_disposal_burn6.yaml`

- B L3: title: "EOSAT-1 sixth 5.72 m/s disposal burn duration (blow-down)"
- B L5: inputs: {case: eosat1_blowdown.yaml, path: "sequence/5/t"}

### `tools/dvbud/benchmarks/eosat1_h2a_capability_mean_isp.yaml`

- B L9: citation: "consistency with prop.yaml (66.9 m/s) and books/S5 NUMBERS H2a / 10-5 (66.88 m/s)"

### `tools/dvbud/benchmarks/eosat1_h2b_capability_blowdown.yaml`

- B L2: id: eosat1_h2b_capability_blowdown
- B L3: title: "EOSAT-1 dv capability, isothermal blow-down integrated"
- B L5: inputs: {case: eosat1_budget.yaml, path: "capability/blowdown/capability_m_s"}
- B L9: citation: "consistency with prop.yaml (65.8 m/s) and books/S5 NUMBERS H2b / 10-6 (65.79 m/s)"

### `tools/dvbud/benchmarks/eosat1_h5a_total_required.yaml`

- B L9: citation: "consistency with prop.yaml (64.1 m/s) and books/S5 NUMBERS H5a / 10-4 (64.14 m/s)"

### `tools/dvbud/examples/eosat1/eosat1_blowdown.yaml`

- B L1: schema: c2o.dvbud.blowdown/1
- B L2: title: EOSAT-1 blow-down module, disposal burn sequence and burn durations (books/S5 Ch 9, 12, 13)
- B L7: start_propellant: "0.255 kg"                      # 0.400 kg - 0.145 kg active phase (prop.yaml)

### `tools/dvbud/examples/eosat1/eosat1_budget.yaml`

- B L27: basis: blowdown

### `tools/dvbud/src/c2o_dvbud/__init__.py`

- B L5: blowdown     blow-down tank: P(m_p), Isp(P), F(P); burns by quadrature, capability, impulse
- B L24: from .blowdown import BlowdownSystem, BurnResult  # noqa: E402
- B L32: __all__ = ["BlowdownSystem", "BurnResult", "perigee_lowering_loss_fraction", "sma_loss_fraction",

### `tools/dvbud/src/c2o_dvbud/benchfns.py`

- B L112: """A number from an EOSAT-1 example result, ``path`` like "capability/blowdown/capability_m_s"."""

### `tools/dvbud/src/c2o_dvbud/blowdown.py`

- B L1: """Blow-down monopropellant system: tank pressure, Isp(P), F(P), burn by burn.
- B L62: class BlowdownSystem:
- B L63: """A blow-down tank and thruster on a spacecraft. All quantities SI."""
- B L79: def from_prop_yaml(cls, d: dict, polytropic_n: float = 1.0) -> "BlowdownSystem":
- B L91: def from_eosat1(cls, cfg, polytropic_n: float = 1.0) -> tuple["BlowdownSystem", dict]:
- B L118: def blowdown_ratio(self) -> float:
- B L214: "ullage_fraction": self.v_ullage0 / self.v_tank, "blowdown_ratio": self.blowdown_ratio,
- B L220: "dv_blowdown": self.capability(),
- B L221: "dv_blowdown_floor": self.capability(floor), "floor_kg": floor,
- B L223: "total_impulse_blowdown_Ns": imp, "firing_time_s": t,
- B L230: def tank_volume_for(v_prop: float, blowdown_ratio: float) -> float:
- B L231: """Tank volume that gives a blow-down ratio B with a propellant volume V_p: V_p B/(B - 1)."""
- B L232: return v_prop * blowdown_ratio / (blowdown_ratio - 1.0)
- B L253: __all__ = ["BlowdownSystem", "BurnResult", "tank_volume_for", "isothermal_end_pressure",

### `tools/dvbud/src/c2o_dvbud/budget.py`

- B L7: Propellant check: the lines are burned in mission order with the blow-down model. A line with
- B L16: from .blowdown import BlowdownSystem
- B L79: def capability(self, system: BlowdownSystem, floor: float = 0.0) -> dict:
- B L82: "blowdown": system.capability(),
- B L83: "blowdown_floor": system.capability(floor)}
- B L87: def propellant_check(self, system: BlowdownSystem, floor: float = 0.0, n: float \| None = None) -> dict:
- B L136: def remaining_capability(system: BlowdownSystem, m_p: float, floor: float = 0.0) -> float:

### `tools/dvbud/src/c2o_dvbud/cases.py`

- B L6: * ``c2o.dvbud.blowdown/1``  blow-down system summary, burn sequence, burn durations
- B L14: ``propulsion: eosat1`` reads the blow-down system from ``subsystems/prop.yaml`` through
- B L28: from .blowdown import BlowdownSystem, adiabatic_end_temperature, gas_energy
- B L44: "cam": "engineering estimate", "given": "input", "blowdown": "engineering estimate",
- B L175: def _system(doc: dict, cfg, polytropic_n: float = 1.0) -> tuple[BlowdownSystem, dict]:
- B L180: return BlowdownSystem.from_eosat1(cfg, polytropic_n)
- B L182: return BlowdownSystem.from_prop_yaml(p, polytropic_n), {"propulsion": "case file"}
- B L360: "mean-Isp rocket equation" if k == "mean_isp" else "blow-down quadrature",
- B L362: basis="" if k == "mean_isp" else "engineering estimate: blow-down model checked against prop.yaml only")
- B L366: basis = chk.get("basis", "blowdown")
- B L375: res.notes.append("dvbud.note.blowdown_estimate")
- B L381: # ------------------------------------------------------------------ blowdown
- B L382: BLOWDOWN_KEYS = {"propulsion", "polytropic_n", "propellant_floor_g", "sequence", "burn_times",
- B L386: def run_blowdown(path, eosat1_root=None) -> CaseResult:
- B L387: case, cfg = _load(path, "c2o.dvbud.blowdown/1", BLOWDOWN_KEYS, eosat1_root)
- B L392: res = CaseResult("blowdown", case.get("title") or M_("title.blowdown"), {})
- B L401: ("dv_blowdown", "m/s", "dv capability, blow-down integrated", "between the EOL and BOL bounds"),
- B L402: ("dv_blowdown_floor", "m/s", "dv capability to the propellant floor", "hand: Isp_EOL g0 ln((m_d+floor)/m_d) below"),
- B L403: ("total_impulse_blowdown_Ns", "N s", "total impulse, blow-down", "mass-averaged Isp x m_p g0"),
- B L404: ("firing_time_s", "s", "total firing time, blow-down", "I / mean thrust"),
- B L409: else "engineering estimate: blow-down Isp(P), F(P) law from prop.yaml, no open benchmark")
- B L411: [M_("row.blowdown_ratio"), f"{s['blowdown_ratio']:.3f}"],
- B L414: [M_("row.dv_blowdown"), f"{s['dv_blowdown']:.2f}"],
- B L415: [M_("row.dv_floor", floor=f"{floor * 1e3:g}"), f"{s['dv_blowdown_floor']:.2f}"],
- B L416: [M_("row.impulse"), f"{s['total_impulse_mean_isp_Ns']:.0f} / {s['total_impulse_blowdown_Ns']:.0f}"],
- B L438: _row(res.rows, f"sequence burn {k + 1} duration", b.t, "s", {"m0": m0, "dvs": dvs}, "blow-down quadrature",
- B L439: kind="estimated", basis="engineering estimate: blow-down model")
- B L441: {"m0": m0, "dvs": dvs}, "blow-down quadrature", kind="estimated",
- B L442: basis="engineering estimate: blow-down model")
- B L462: "t_rocket_s": burn_time(m, dv, f, isp), "t_blowdown_s": r.t,
- B L466: "t_constant_thrust_s", "t_blowdown_s", "propellant_g"],
- B L468: f"{o['t_constant_mass_s']:.2f}", f"{o['t_rocket_s']:.2f}", f"{o['t_blowdown_s']:.2f}",
- B L478: ad = BlowdownSystem(**{**system.__dict__, "polytropic_n": gamma})
- B L493: res.notes.append("dvbud.note.blowdown_estimate")
- B L655: RUNNERS = {"budget": run_budget, "blowdown": run_blowdown, "disposal": run_disposal}
- B L667: __all__ = ["run_case", "run_budget", "run_blowdown", "run_disposal", "CaseResult", "CaseError",

### `tools/dvbud/src/c2o_dvbud/cli.py`

- B L4: c2o-dvbud blowdown --input case.yaml
- B L7: c2o-dvbud rocket   --m0 "12.4 kg" --isp 208 (--dv "5 m/s" \| --mp "0.1 kg") [--thrust "0.33 N"]
- B L29: from .cases import CaseResult, run_blowdown, run_budget, run_case, run_disposal
- B L102: elif res.kind == "blowdown":
- B L144: for name in ("budget", "blowdown", "disposal", "run"):
- B L152: sr.add_argument("--thrust", default=None, help='e.g. "0.33 N" (adds the burn time)')
- B L181: if a.cmd in ("budget", "blowdown", "disposal", "run"):
- B L182: fn = {"budget": run_budget, "blowdown": run_blowdown, "disposal": run_disposal, "run": run_case}[a.cmd]

### `tools/dvbud/src/c2o_dvbud/i18n/en.yaml`

- B L8: dvbud.note.blowdown_estimate: "Blow-down results (Isp(P), F(P), capability, burn durations) are an engineering estimate: the model reproduces the EOSA
- B L11: dvbud.title.blowdown: Blow-down propulsion system
- B L43: dvbud.col.t_blowdown_s: "t, blow-down (s)"
- B L58: dvbud.row.capability_blowdown: Capability, blow-down integrated
- B L59: dvbud.row.capability_blowdown_floor: Capability, blow-down to the propellant floor
- B L62: dvbud.row.blowdown_ratio: Blow-down ratio
- B L66: dvbud.row.dv_blowdown: dv, blow-down integrated (m/s)
- B L67: dvbud.row.dv_floor: "dv, blow-down to the {floor} g floor (m/s)"
- B L68: dvbud.row.impulse: Total impulse, mean Isp / blow-down (N s)

### `tools/dvbud/src/c2o_dvbud/i18n/fr.yaml`

- B L8: dvbud.note.blowdown_estimate: "Les résultats du modèle de détente (Isp(P), F(P), capacité, durées de poussée) sont une estimation d'ingénierie : le mo
- B L11: dvbud.title.blowdown: Système de propulsion à détente
- B L43: dvbud.col.t_blowdown_s: "t, détente (s)"
- B L58: dvbud.row.capability_blowdown: Capacité, détente intégrée
- B L59: dvbud.row.capability_blowdown_floor: Capacité, détente jusqu'au plancher d'ergols
- B L62: dvbud.row.blowdown_ratio: Rapport de détente
- B L66: dvbud.row.dv_blowdown: Δv, détente intégrée (m/s)

### `tools/dvbud/src/c2o_dvbud/validation.py`

- B L30: B, BD, D, N = "eosat1_budget.yaml", "eosat1_blowdown.yaml", "eosat1_disposal.yaml", "eosat1_natural_decay.yaml"
- B L35: ("H2b / 10-6", "dv capability, blow-down integrated", 65.79, "m/s", B, _p("capability/blowdown/capability_m_s"), 0.005),
- B L36: ("10-7", "dv capability to the 5 g floor", 64.99, "m/s", B, _p("capability/blowdown_floor/capability_m_s"), 0.005),
- B L42: ("10-8", "margin, blow-down", 1.64, "m/s", B, _p("capability/blowdown/margin_m_s"), 0.005),
- B L43: ("10-8", "margin, blow-down to the floor", 0.84, "m/s", B, _p("capability/blowdown_floor/margin_m_s"), 0.005),
- B L51: ("13-2", "blow-down ratio", 2.36, "-", BD, _p("system/blowdown_ratio"), 0.005),
- B L56: ("12-5", "total impulse, blow-down", 803, "N s", BD, _p("system/total_impulse_blowdown_Ns"), 0.5),
- B L57: ("12-6 / H2c", "firing time, blow-down", 4055, "s", BD, _p("system/firing_time_s"), 0.5),
- B L66: ("9-5", "a + 1 km burn, BOL, blow-down", 20.8, "s", BD, _p("burn_times/0/t_blowdown_s"), 0.05),
- B L67: ("9-7", "planner 0.85 m/s burn, blow-down", 32.2, "s", BD, _p("burn_times/1/t_blowdown_s"), 0.05),
- B L119: ("Finite-burn loss", "Cowell integration with thrust and mass flow (inertial and tracking laws, perigee lowering) against the sinc closed forms", "rel
- B L120: ("Blow-down", "quadrature against a fine explicit time-stepping of dm/dt = -F/(Isp g0), dv/dt = F/m; isothermal end pressure against Boyle; n = 1 with
- B L121: ("Blow-down, book routine", "books/S5 ch09_common.blowdown_state and spend (imported read-only) against the tool", "rel. 1e-3", "test_dvbud_eosat1_boo
- B L183: "make-up, finite-burn closed forms and the decay integrators have passing open benchmarks. The blow-down "

### `tools/dvbud/tests/test_dvbud_blowdown_finite.py`

- B L1: """Blow-down model and finite-burn losses against independent numerical routes."""
- B L9: from c2o_dvbud.blowdown import (BlowdownSystem, adiabatic_end_pressure, isothermal_end_pressure,
- B L17: "isp_bol_s": 220.0, "isp_eol_s": 196.0, "thrust_bol_n": 0.33, "propellant": "LMP-103S/ADN"}
- B L22: return BlowdownSystem.from_prop_yaml(PROP)
- B L44: def test_blowdown_quadrature_against_time_stepping(system):
- B L55: assert tank_volume_for(system.v_prop0, system.blowdown_ratio) == pytest.approx(system.v_tank)
- B L56: ad = BlowdownSystem.from_prop_yaml(PROP, polytropic_n=1.4)
- B L61: flat = BlowdownSystem.from_prop_yaml({**PROP, "isp_eol_s": 208.0, "isp_bol_s": 208.0})
- B L67: def test_blowdown_eosat1_numbers(system):
- B L68: """S5 H2b, H2c, 10-7, 12-5, 13-7 (prop.yaml 65.8 m/s, 9.33 bar)."""
- B L96: BlowdownSystem.from_prop_yaml({**PROP, "tank_volume_cm3": 300.0}).v_ullage0
- B L132: s, prov = BlowdownSystem.from_eosat1(cfg)
- B L134: assert s == BlowdownSystem.from_prop_yaml(raw)

### `tools/dvbud/tests/test_dvbud_cases_cli.py`

- B L68: assert cli.main(["rocket", "--m0", "12.4 kg", "--isp", "208", "--dv", "34.32 m/s", "--thrust", "0.33 N",

### `tools/dvbud/tests/test_dvbud_eosat1_book.py`

- B L13: from c2o_dvbud.blowdown import BlowdownSystem
- B L28: for name in ("eosat1_budget.yaml", "eosat1_blowdown.yaml", "eosat1_disposal.yaml",
- B L41: def test_book_blowdown_routines_agree(repo):
- B L42: """books/S5 ch09_common.blowdown_state / spend (time-stepped) against the tool."""
- B L49: s = BlowdownSystem.from_prop_yaml(prop)
- B L51: p, isp, f = c.blowdown_state(prop, m_p)
- B L130: assert {p.name for p in EXAMPLES.glob("*.yaml")} >= {"eosat1_budget.yaml", "eosat1_blowdown.yaml",

## tools/harness (2 files; B 0, E 0, T 3)

### `tools/harness/examples/eosat1/eosat1_harness.yaml`

- T L6: antennas and thruster come from geometry.yaml. Everything else (positions of the avionics,

### `tools/harness/src/c2o_harness/model.py`

- T L179: thrusters."""
- T L183: for sec in ("star_trackers", "antennas", "thrusters"):

## tools/launch_if (2 files; B 2, E 0, T 0)

### `tools/launch_if/examples/eosat1/eosat1_icd.yaml`

- B L31: - {section: Propulsion, parameter: Propellant / load, value: 'LMP-103S, 0.400', unit: kg, source: prop.yaml, owner: EOSAT-1 propulsion, status: value}

### `tools/launch_if/examples/eosat1/eosat1_procurement.yaml`

- B L56: name: 1U green-monopropellant blowdown module, LMP-103S (prop.yaml), dry

## tools/mfg (3 files; B 4, E 0, T 3)

### `tools/mfg/examples/eosat1/eosat1_bom_pfm.yaml`

- B L10: source: "CDS Rev 14.1 Table 1 6U typical maximum (D2 X-02, SR-MASS-001); dry BOM only, the 0.400 kg of propellant is added at the launch site"

### `tools/mfg/examples/eosat1/eosat1_handover_pfm.yaml`

- B L27: document: "PFM weighing 2026-04-08; dry mass against 12.00 kg allocation less 0.400 kg propellant"

### `tools/mfg/examples/eosat1/eosat1_parts.yaml`

- T L196: - {pn: EO1-1610-001, name: "Polyimide film heater (battery, OBC, thruster)", kind: buy, rev: A, supplier: "[ASSUMPTION] commercial", lead: {dist: pert
- T L206: source: "D2 X-06 'propulsion' (1U green-monopropellant module, no D1 analogue)"
- B L208: name: 1U green-monopropellant module (LMP-103S/ADN class), dry, modified mounting
- B L218: source: tcs.yaml prop node comment (1.15 kg dry); prop.yaml; propellant 0.400 kg is loaded at the launch site and is not in the dry BOM
- T L239: name: Unallocated dry mass (UHF beacon and antenna, GPS, magnetometer, thruster bed, fasteners, balance mass)

## tools/se_trace (13 files; B 28, E 0, T 1)

### `tools/se_trace/README.md`

- B L51: * **Units.** SI inside. Thresholds and budget values carry units as strings (`"64.1 m/s"`,
- B L133: res = evaluate_requirements(reqs, eosat1.load())      # SR-DV-001 66.9 m/s PASS, SR-MASS-001 FAIL

### `tools/se_trace/VALIDATION.md`

- B L17: \| SR-DV-001 configuration trace, mean-Isp delta-V capability from prop.yaml (D2 case B-2) \| 66.9 \| 66.8841 \| ±0.05 \| pass \| consistency with books/D2 
- B L27: \| EOSAT-1 required delta-V under its own rule (+5 % Phase C, +10 % operations) (D2 case C-7) \| 64.1 \| 64.1025 \| ±0.05 \| pass \| consistency with books/
- B L87: \| B-2 \| 66.9 m/s >= 64.1 m/s, pass \| 66.884 m/s, +2.78 m/s \| seed set, SR-DV-001 \|
- B L88: \| B-3 \| 63.6 m/s < 64.1 m/s with 0.380 kg, exit 1 \| 63.6 m/s, -0.5 m/s, exit 1 \| temporary copy in the test \|
- B L97: \| C-7, C-8 \| 64.1 m/s, +2.8; 74.0 m/s, -7.2 \| 64.10, +2.78; 74.05, -7.16 \| `budgets/eosat1_dv.yaml` \|
- B L108: rewriting in that form; the result is the same (66.9 m/s).

### `tools/se_trace/benchmarks/d2_b2_dv_trace.yaml`

- B L9: citation: "consistency with books/D2 NUMBERS.md 3.1 and analysis/NUMBERS_ch02.md 2.20 (66.9 m/s)"

### `tools/se_trace/benchmarks/d2_c7_dv_eosat_rule.yaml`

- B L9: citation: "consistency with books/D2 NUMBERS.md 3.3 and prop.yaml TOTAL REQUIRED (64.1 m/s)"

### `tools/se_trace/benchmarks/validation_notes.md`

- B L55: \| B-2 \| 66.9 m/s >= 64.1 m/s, pass \| 66.884 m/s, +2.78 m/s \| seed set, SR-DV-001 \|
- B L56: \| B-3 \| 63.6 m/s < 64.1 m/s with 0.380 kg, exit 1 \| 63.6 m/s, -0.5 m/s, exit 1 \| temporary copy in the test \|
- B L65: \| C-7, C-8 \| 64.1 m/s, +2.8; 74.0 m/s, -7.2 \| 64.10, +2.78; 74.05, -7.16 \| `budgets/eosat1_dv.yaml` \|
- B L76: rewriting in that form; the result is the same (66.9 m/s).

### `tools/se_trace/examples/eosat1/budgets/eosat1_dv.yaml`

- B L14: d2_extensions.yaml dv_lines copies them. The capability is the mean-Isp value (66.9 m/s);
- B L15: prop.yaml quotes 65.8 m/s from the blowdown-integrated Isp(P) curve as the conservative value.

### `tools/se_trace/examples/eosat1/evidence/eosat1_evidence.yaml`

- B L19: document: "rocket equation, capability 66.9 vs 64.1 m/s", result: pass}

### `tools/se_trace/examples/eosat1/requirements/eosat1_seed_set.yaml`

- B L195: The propulsion system shall provide a delta-V capability of at least 64.1 m/s at the mean specific impulse.
- B L203: threshold: "64.1 m/s"
- B L393: The propulsion module shall be loaded with no less than 0.400 kg of propellant.
- T L405: The thruster specific impulse shall be no less than 196 s at end-of-life tank pressure.

### `tools/se_trace/examples/eosat1/vcd/eosat1_vcd_ar_sample.yaml`

- B L29: evidence: "rocket equation, capability 66.9 vs 64.1 m/s"}

### `tools/se_trace/src/c2o_se_trace/trace.py`

- B L11: * A threshold written with a unit (``"64.1 m/s"``, ``"1800 s"``, ``"-15 degC"``) is parsed by

### `tools/se_trace/tests/test_book.py`

- B L75: """Worked example 2C: 66.9 m/s pass on the live configuration, 63.6 m/s fail on the copy."""
- B L83: m = re.search(r"propellant for exactly 64.1 m/s = ([\d.]+) kg", p.stdout)
- B L171: for s in ("capability 66.9 m/s ≥ 64.1 m/s", "capability 63.6 m/s < 64.1 m/s", "1800 s and 86 400 s",
- B L176: "required 64.1 m/s; margin +2.8 m/s", "required 74.0 m/s; margin −7.2 m/s",

### `tools/se_trace/tests/test_budgets.py`

- B L47: "propellant": {"value": "0.400 kg"},

### `tools/se_trace/tests/test_model_graph.py`

- B L99: assert t.threshold == "64.1 m/s"

## tools/specs (1 files; B 0, E 0, T 2)

### `tools/specs/T22_harness.md`

- T L25: trackers, antennas, thruster positions). The line-to-key map is data
- T L141: \| H-01 \| Unit placement: battery, PDM, OBC, transceiver stacked at y = −0.06 m, z = 0.03-0.12 m; ADCS and GPS at y = +0.06 m; wing roots at the ±Y fac

## tools/thermnet (3 files; B 1, E 0, T 2)

### `tools/thermnet/README.md`

- B L103: \| H5 heater authority, time constants \| battery 26.7 K, 1800 s; OBC 6.1 K (6.7 conduction only), 481 s; catbed 287.8 K, 1199 s \| same \| `test_heaters.

### `tools/thermnet/examples/eosat1/eosat1_h4_single_node.yaml`

- T L11: payload, aocs, prop, thruster]

### `tools/thermnet/tests/test_heaters.py`

- T L19: c = authority(net, "thruster", 12.0, radiation=False)

## video (2 files; B 0, E 0, T 6)

### `video/explainers/structure.html`

- T L51: p1: "Cold gas, Isp 60 s", p2: "Green monopropellant, Isp 235 s", p3: "Electrospray, Isp 1200 s",

### `video/storyboards/V-DES-14.yaml`

- T L80: A cold-gas system needs about a kilogram of propellant. A green monopropellant needs a
- T L82: thruster gives the lowest total mass, but the manoeuvre takes several months. Complete
- T L91: kilogrammes. Un propulseur à électronébulisation donne la masse totale la plus faible,
- T L105: why: {en: "Green monopropellant: 0.25 kg of propellant, but about 3 kg of system.", fr: "Monergol vert : 0,25 kg d’ergols, mais environ 3 kg de systèm
- T L106: - text: {en: "Higher specific impulse always means a heavier thruster.", fr: "Une impulsion spécifique plus élevée signifie toujours un propulseur plu

