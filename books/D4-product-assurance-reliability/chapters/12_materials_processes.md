# Chapter 12 — Materials, Mechanical Parts and Processes

> **Recommended background.** Chapter 9 (declared components list and the parts control board, whose materials counterpart this chapter builds). D3, *The Space Environment and Its Effects*, owns atomic oxygen, ultraviolet and charging; P1, *Optical Payloads*, owns the contamination sensitivity of the EOSAT-1 imager; S1, *Spacecraft Structures*, owns fasteners, inserts and fracture control. Chapter 13 continues with the processes of electronic assembly.

The EEE parts of Chapter 9 are a few hundred grams of a CubeSat. The rest is materials: aluminium and titanium, glass-fibre laminates, adhesives, potting compounds, conformal coatings, paints, tapes, wire insulation, polymers machined into standoffs and backshells. Each of them can fail in space in ways it never fails on the ground. Polymers lose mass in vacuum, and some of what they lose condenses on the coldest surface it can reach, which on EOSAT-1 is the cooled focal plane of the imager. Metals in contact corrode if their electrochemical potentials differ and moisture is present during ground life. High-strength alloys crack under sustained stress in a humid environment. Materials and processes (M&P) assurance is the discipline that selects materials and processes with known behaviour, records them in declared lists, and controls the deviations. This chapter teaches it on the EOSAT-1 payload compartment. The worked example screens fifteen candidate materials, with outgassing values taken from the open NASA Goddard database, against the CubeSat Design Specification and ECSS limits. The two limits disagree on two of the materials, and two coatings that the thermal design already names fail both.

## Learning outcomes

By the end of this chapter you will be able to:

1. Apply ECSS-Q-ST-70C Rev.2 to select materials and maintain a declared materials list and a declared processes list.
2. Explain outgassing (TML, CVCM, RML) and its screening test, and screen materials against the CubeSat Design Specification and ECSS limits using the NASA Goddard outgassing database.
3. Identify contamination-sensitive surfaces (cooled detector, optics, radiator) and rank the condensable inventory that threatens them.
4. Recognise galvanic, stress-corrosion and fastener issues in material selection.
5. Build the declared materials list for EOSAT-1's payload compartment.

---

## 12.1 The materials and processes programme

ECSS-Q-ST-70C Rev.2 is the parent standard for materials, mechanical parts and processes (MMPP) on European space projects [ECSS-Q-ST-70C-R2]. It asks the supplier to run an M&P programme that selects materials and processes against the mission requirements, analyses their criticality, evaluates the critical ones by test, and obtains the customer's approval through declared lists and requests for approval. Its approval table summarises the logic in three words: materials are *validated*, mechanical parts are *qualified*, processes are *verified*. The steps differ by item type. For a material, critical items are evaluated by test (for example outgassing, stress-corrosion cracking, flammability) and then validated; for a mechanical part, evaluation by test (vibration, thermal analysis, offgassing, life test) leads to qualification; for a process, evaluation on technology samples (electrical interconnection, painting, adhesive bonding, welding) is followed by verification tests defined in the ECSS standards. Approval is always through the request-for-approval form and the declared lists. The same table notes that operators of special processes are trained, certified and monitored, and that outside test laboratories are certified by audit.

The criticality analysis asks, for every material on the preliminary lists, whether more data are needed to show it meets the mission requirements. A material that does not meet the project requirements goes to the customer as a request for deviation; a critical material goes as a request for approval [ECSS-Q-ST-70C-R2]. The general requirements against which materials are judged cover outgassing, offgassing and toxicity (for crewed vehicles), flammability (for payloads powered during launch on crewed vehicles, and for crewed vehicles), radiation resistance, including combined particle and ultraviolet effects, electrical charging, corrosion, stress corrosion, fluid compatibility, galvanic compatibility, atomic oxygen, micrometeoroid and debris impact, and moisture absorption. Several of them apply to EOSAT-1 directly.

- **Atomic oxygen.** All materials on external surfaces of spacecraft in low Earth orbit between 200 km and 700 km are to be evaluated for resistance to atomic oxygen, including the effect on thermo-optical properties [ECSS-Q-ST-70C-R2]. EOSAT-1 at 513 km is inside that band; D3 computes the fluence and proposes that no unprotected atomic-oxygen-sensitive polymer is used on exposed surfaces.
- **Charging.** External surfaces are to be conductive, interconnected and grounded to the structure to avoid differential charging [ECSS-Q-ST-70C-R2]. A radiator coating may therefore be specified in a dissipative variant.
- **Corrosion.** All mechanical parts, assemblies and equipment, including spares, fasteners and inserts, are to be finished to protect them from corrosion [ECSS-Q-ST-70C-R2].
- **Moisture.** Absorption of moisture by hygroscopic materials is to be prevented during manufacture and storage.

For a CubeSat, the programme is smaller but the questions are the same. The CubeSat Design Specification imposes two materials requirements of its own: outgassing limits (§12.3) and the use of hazardous materials only in conformance with the range-safety document it names [CDS-R14.1]. The launch provider will ask for the declared materials list as part of the deliverables, and an unscreened adhesive in the payload bay is a common reason for a CubeSat to be held at integration.

## 12.2 Declared lists: materials, mechanical parts, processes

ECSS-Q-ST-70C Rev.2 defines three declared lists, each with a document requirements definition in its annexes: the declared materials list (DML, Annex A), the declared mechanical parts list (DMPL, Annex B) and the declared processes list (DPL, Annex C) [ECSS-Q-ST-70C-R2]. The DML records every material: its commercial identification and manufacturer, its use, its size or mass, the environment it sees, and the data that support it (outgassing, flammability, corrosion and stress-corrosion values), with a cross-reference to the DMPL where a material forms a mechanical part. The DMPL records fasteners, inserts, bearings, springs and other mechanical parts, with critical parts identified and carried to the critical-item list. The DPL records every process used to make, assemble or finish the hardware: bonding, potting, coating, painting, soldering, crimping, welding, plating, cleaning.

Each list moves through the project in step with the reviews: a preliminary list at preliminary design review, a reviewed and approved list at critical design review, and an as-built list at acceptance. The standard's progress steps put review of the preliminary lists and then review and approval of the declared lists among the M&P activities that the reviews check [ECSS-Q-ST-70C-R2].

Three habits make the lists useful on a small team.

1. **One entry per material per use.** The same epoxy used to bond a bracket near the telescope and to stake a connector on a board outside the payload bay needs two entries, because its criticality differs with its location.
2. **A data reference on every line.** An outgassing value without a record identifier or test report cannot be checked. The worked example keeps the database record number with every value.
3. **Masses, even rough ones.** Contamination is a question of how much condensable material there is and where it sits, so a DML without masses cannot answer the question it exists for.

A board bought from a catalogue does not fit these habits, because the vendor does not release its materials list. Its DML entry is a single line for the board as an item: the vendor's outgassing statement, with the test standard and the limits it claims and the document and revision that carries it; the type of conformal coating; the board's mass; and the highest bake temperature the vendor permits. The line states plainly that the content is the vendor's declaration and that the project has not screened the materials itself. Where the board sits near a cold or optical surface, or where the vendor gives no statement, the project either bakes the board at the vendor's limit with a witness plate (§12.4) or enters the gap in the critical items list.

## 12.3 Outgassing

### 12.3.1 The test

A polymer in vacuum loses mass: absorbed water, residual solvents, unreacted monomers and low-molecular-weight fractions of the polymer itself. Some of the lost species are volatile at any temperature a spacecraft reaches and leave; others condense on surfaces colder than their source. The screening test measures both. ECSS-Q-ST-70-02C specifies a thermal vacuum outgassing test in which a conditioned sample is held at 125 °C for 24 hours at a pressure no higher than 10⁻³ Pa, facing a collector plate held at 25 °C [ECSS-Q-ST-70-02C]. The sample is weighed before and after, and the collector after. The equivalent US method is ASTM E595, a closed standard that the NASA Goddard database cites for its data and that this book names as further reading only.

The test reports the following quantities.

- **Total mass loss (TML)**: the mass lost by the sample, as a percentage of its initial mass.
- **Collected volatile condensable material (CVCM)**: the mass condensed on the 25 °C collector, as a percentage of the sample's initial mass.
- **Water vapour regained (WVR)**: the mass the sample takes back after re-exposure to a controlled humid atmosphere, as a percentage.

ECSS defines a fourth, the **recovered mass loss** (RML), as the part of TML that is not water:

$$\mathrm{RML} = \mathrm{TML} - \mathrm{WVR}$$

The standard introduces it because water is not always considered a critical contaminant [ECSS-Q-ST-70-02C].

The standard is explicit about what the test can and cannot do. The contamination potential it measures may be used only comparatively, and strictly only for collectors at 25 °C with similar sticking coefficients; its data are not to be used for contamination predictions; and modelling of outgassing must be based on dynamic tests [ECSS-Q-ST-70-02C]. Materials that will see more than 125 °C for hours or more than 50 °C for weeks need dedicated tests at representative temperatures. Screening data rank materials without telling the designer how much will land on the detector.

### 12.3.2 Screening limits and the GSFC database

The CubeSat Design Specification requires that all materials have a TML of at most 1.0 % (§2.1.7.1) and a CVCM of at most 0.1 % (§2.1.7.2) [CDS-R14.1]. ECSS-Q-ST-70-02C sets, as the minimum acceptance limits for selecting a material, an RML below 1.0 % and a CVCM below 0.10 %, and allows the customer to make them more stringent for materials in critical areas and near optics [ECSS-Q-ST-70-02C]. The two sets of limits differ in one important respect: the CDS limits total mass loss including water, while ECSS limits recovered mass loss without it. ECSS states that the customer should accept materials with TML above 1.0 % and RML below 1.0 % when no equipment below −100 °C is involved, water desorbs quickly, no high-voltage equipment is involved and dry-gas purging controls reabsorption up to launch. It notes that polyamides, polyimides and polyurethanes often exceed 1.0 % TML through absorbed water alone [ECSS-Q-ST-70-02C]. A material can therefore pass ECSS and fail the CDS.

The NASA Goddard Engineering and Technology Directorate maintains an open outgassing database of ASTM E595 results, searchable by material name, manufacturer, application and value ranges, giving TML, CVCM and WVR with a data reference for each test [GSFC-OUTGASSING-DB]. The database is the starting point for every CubeSat DML. Four cautions apply to its use.

1. **Match the record to the material.** Formulations, cure schedules, mix ratios and lots change the result. Scotch-Weld 2216 alone has records from TML 0.66 % to above 2 % depending on variant, mix and filler. The DML should cite the record whose material, cure and mix match the process the team will use.
2. **Read the date.** A 1970s record for a product reformulated since then describes a different material.
3. **Respect the rounding.** A CVCM reported as 0.00 % may be anything up to 0.005 %; for a large mass that bound is not negligible.
4. **Remember what the test measured.** The values are for 24 hours at 125 °C; a material that runs hot for weeks in flight needs its own test.

## 12.4 Contamination control for cold and optical surfaces

Condensation depends on the temperature difference between source and receiver. A species that outgasses from an adhesive at room temperature may not stick to a 25 °C surface but will stick to a −15 °C one. The cooled focal plane of EOSAT-1 is regulated at −15 °C by default, with a commandable range from −20 °C to 0 °C (`tcs.yaml: fpa_envelope`), so in normal operation it sits 40 K below the 25 °C collector of the screening test. It is the coldest surface in the spacecraft that faces the inside of the payload, and a contaminant film on a detector window or filter reduces its transmission and shifts the radiometric calibration of an ocean-colour imager. P1 owns the optical sensitivity; the PA task here is to keep condensable material away from it and to provide a way to remove what arrives.

ECSS-Q-ST-70C Rev.2 requires a contamination and cleanliness control programme, with a chemical and particle requirement specification and a cleanliness control plan for cleanliness-critical applications [ECSS-Q-ST-70C-R2]; the detailed requirements are in ECSS-Q-ST-70-01, which it references. For EOSAT-1 the elements are:

1. **Material selection** to the screening limits, made stricter for anything with a line of sight to the focal plane or the optics.
2. **Inventory control**: knowing which materials hold the condensable mass and where they are (§12.6).
3. **Bake-out** of contamination-critical assemblies. ECSS notes that it is becoming standard practice to bake critical hardware (structural parts, harness, electronic boxes, thermal blankets) at the highest permissible temperature for a few days to remove residual, process and handling contaminants, and that testing materials after such a bake is of interest [ECSS-Q-ST-70-02C]. Goddard's small-mission guidance asks for a bake-out of potted magnetics and plastic connector housings whose materials do not meet the outgassing requirements [DUGAN-NEPP].
4. **Clean handling, dry purge and covers** during integration and ground storage, which control both particles and the moisture that would otherwise be reabsorbed.
5. **Venting paths** that lead outgassed species away from the optics and out of the spacecraft rather than past the cold surface.
6. **On-orbit decontamination**: warming the cold surface to drive off what has condensed.

EOSAT-1 already has the last element. The command `TCS_DECONTAMINATION_START` (S8.1, function 47) warms the focal plane to a target temperature, typically +50 °C according to the command reference (`manual/09_command_reference.md`), and the simulator defaults to 50 °C (`tcs_basic.py`); the parameter `decontamination_active` (0x0418) reports it. The manual notes that the bake deliberately breaches the focal-plane red-high limit of +17.5 °C (`manual/03_tcs.md`), by 32.5 K. For product assurance this means, first, that every material near the focal plane must be rated for +50 °C, and a bake that lasts weeks would put the nearby materials into the ECSS category that needs dedicated outgassing tests at the higher temperature. It also means that the species driven off the focal plane must have somewhere to go other than the next-coldest optical surface, which is a venting and baffle design question for P1.

## 12.5 Corrosion, galvanic couples and fasteners

### 12.5.1 Galvanic couples

When two different metals touch in the presence of an electrolyte (condensed moisture during ground storage is enough), the more anodic one corrodes. ECSS-Q-ST-70C Rev.2 requires that the pair of metals in any bimetallic contact, including contacts between metals and conductive fibre-reinforced materials, be agreed with the customer and selected according to its Table 5-1 of compatible couples, and that couples not in the table be evaluated in a flight-simulated configuration with an accelerated environment agreed with the customer [ECSS-Q-ST-70C-R2]. The table codes each couple from 0 (usable without restriction) through 1 (usable in a non-controlled environment such as a general assembly area) and 2 (usable in a clean room only) to 3 (specific measures needed to avoid galvanic corrosion). Figure 12.1 extracts the couples that a 6U CubeSat is likely to contain.

![Figure 12.1](figures/out/fig_d4_12_1_galvanic.png)

**Figure 12.1** — Galvanic compatibility codes for metal couples likely in a 6U CubeSat, a subset of ECSS-Q-ST-70C Rev.2 Table 5-1. Al-Cu alloys are the 2000-series family; "Al pure / Al-Zn" includes the 7000-series family.

*[Source: ECSS-Q-ST-70C-R2 Table 5-1 (subset). Codes transcribed into `analysis/data/ch12_galvanic_subset.json` by `analysis/ch12_materials.py`.]*

Several design rules can be read from the figure. Titanium and 300-series stainless steel are compatible without restriction (code 0), as are gold and either of them. An aluminium-copper alloy structure with stainless steel or titanium fasteners is code 2: acceptable in a clean room, so the ground-handling plan must keep the hardware there or the joint must be protected. Pure aluminium and the aluminium-zinc family against stainless steel, titanium, nickel or gold is code 3, so a 7000-series panel with stainless fasteners or a gold-plated connector shell needs specific measures (a conversion coating and wet installation of fasteners, an insulating washer, or a different alloy). Gold against tin-lead is code 3, which matters where gold-plated contacts meet solder. The table groups alloys by family; an alloy not covered, such as an aluminium-magnesium-silicon alloy, falls under the requirement for evaluation by test, or the team can show it belongs to a listed family. The EOSAT-1 configuration does not name the structural alloy, so this choice belongs to S1 and must be entered in the DML with its finish.

### 12.5.2 Stress corrosion

Some high-strength alloys crack under sustained tensile stress in a mildly corrosive environment, at stresses far below their yield strength, and the crack can appear months after assembly. ECSS-Q-ST-70C Rev.2 requires materials for structural and load-bearing applications to be selected according to the stress-corrosion clauses of ECSS-Q-ST-70-36, and any material not covered to be tested according to ECSS-Q-ST-70-37 [ECSS-Q-ST-70C-R2]. The practical consequence for a CubeSat is to prefer alloys and tempers with high resistance to stress-corrosion cracking for any part that carries sustained preload (brackets, hinge fittings, the propulsion tank mounts) and to record the alloy, temper and finish of each in the DML so the check can be made.

### 12.5.3 Fasteners and inserts

Fasteners are mechanical parts on the DMPL, and their materials appear in the DML. Corrosion protection applies to fasteners and inserts as it does to any part [ECSS-Q-ST-70C-R2]. Galvanic compatibility applies to the fastener, the insert and the panel together, and the worst couple decides. Threaded joints in aluminium need inserts for repeated assembly, and the insert material is part of the couple. Locking features (thread-locking compounds, locking inserts) are materials and processes too: a thread-locking adhesive is a polymer that outgasses and must appear on the DML with its data. S1 owns the preload and joint analysis.

### 12.5.4 Materials a launch provider prohibits

Beyond the outgassing limits, launch providers exclude some materials outright, and the declared lists are checked against the provider's own list before the design is frozen. The rideshare user's guide of the baseline launch is understood to exclude four, listed here with the reason usually given and the place each tends to turn up on a CubeSat. Each is to be confirmed against the guide's materials clause in the revision the launch contract names.

- **Cadmium plating** sublimes in vacuum and redeposits; it is found on commercial connectors and fasteners.
- **Zinc plating** sublimes in vacuum and grows whiskers; it is found on commercial fasteners, brackets and some connector shells.
- **Mercury** is toxic and attacks aluminium; it is found in some switches and lamps of ground equipment that travels with the spacecraft.
- **Pure tin finish** grows whiskers that can short adjacent conductors (Chapter 9); it is found on the leads and terminations of commercial parts and on connector contacts.

*[Source: SpaceX Rideshare Payload User's Guide, clause 5.3, as read for the GenCube launch survey of December 2026; to be confirmed against the guide in force. Reasons from ECSS-Q-ST-70C Rev.2 and Chapter 9 of this book]*

A deployment from the International Space Station adds flammability, offgassing and restricted-materials rules of its own. For a bought board the project cannot inspect every finish, so the dossier of Appendix D.5 asks the vendor for a finish and plating declaration covering these four.

## 12.6 EOSAT-1: declared materials list and the cooled focal plane

### 12.6.1 Worked example: screening the payload DML

**Inputs.**
- Fifteen candidate materials for the payload compartment and its harness, from boards and coatings to adhesives, paints, polymers and three items proposed by a student team (`analysis/data/ch12_eosat1_dml.yaml`). Their TML, CVCM and WVR values were transcribed from the NASA Goddard outgassing database on 2026-12-01, each with its record identifier [GSFC-OUTGASSING-DB].
- Masses: order-of-magnitude allocations for a 6U payload bay (assumption A12-1; no configuration defines them).
- Limits: CDS TML ≤ 1.0 % and CVCM ≤ 0.1 % [CDS-R14.1]; ECSS RML < 1.0 % and CVCM < 0.10 % [ECSS-Q-ST-70-02C].

**Method.** For each material, compute RML = TML − WVR; test it against both sets of limits; compute the condensable inventory as mass × CVCM; rank the inventory and separate the part that sits near the focal plane.

**Table 12.1** — EOSAT-1 payload DML candidates screened against the CDS and ECSS outgassing limits. Values from the GSFC database record shown; P = pass, F = fail.

| ID | Material | Use | Record | TML % | CVCM % | WVR % | RML % | CDS | ECSS | Mass (g) | Condensable (mg) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M01 | FR-4 laminate | payload boards | GSFC21073 | 0.13 | 0.01 | 0.06 | 0.07 | P | P | 150 | 15.0 |
| M02 | Arathane 5750 (2023) | conformal coat | GFC37328 | 0.48 | 0.05 | 0.04 | 0.44 | P | P | 10 | 5.0 |
| M03 | Scotch-Weld 2216 gray | telescope brackets | GSFC35727 | 0.99 | 0.02 | 0.21 | 0.78 | P | P | 8 | 1.6 |
| M04 | Stycast 2850 FT / Cat 9 | detector flex potting | GSFC35499 | 0.39 | 0.00 | 0.07 | 0.32 | P | P | 15 | 0.0 |
| M05 | DC 93-500 silicone | lens and filter bonds | GSFC15633 | 0.05 | 0.01 | 0.00 | 0.05 | P | P | 2 | 0.2 |
| M06 | RTV 566 silicone | staking | GSFC30883 | 0.10 | 0.02 | 0.03 | 0.07 | P | P | 5 | 1.0 |
| M07 | Aeroglaze Z306 / 9924 | baffle black | GSFC33016 | 2.42 | 0.01 | 1.10 | 1.32 | F | F | 6 | 0.6 |
| M08 | Z93C55 white | external radiator | GSFC32464 | 5.82 | 0.00 | 1.73 | 4.09 | F | F | 12 | 0.0 |
| M09 | Tefzel wire insulation | harness | GSFC16712 | 0.21 | 0.01 | 0.02 | 0.19 | P | P | 40 | 4.0 |
| M10 | Kapton tape, acrylic PSA | harness wrap | GSFC36516 | 1.61 | 0.14 | 0.42 | 1.19 | F | F | 1 | 1.4 |
| M11 | Vespel SP-1 | FPA standoffs | GSFC31030 | 1.04 | 0.00 | 0.19 | 0.85 | F | P | 10 | 0.0 |
| M12 | Ultem 1000 | connector backshells | GSFC29566 | 0.69 | 0.00 | 0.27 | 0.42 | P | P | 12 | 0.0 |
| M13 | PEEK sheet | isolators | GSFC33550 | 0.31 | 0.01 | 0.25 | 0.06 | P | P | 8 | 0.8 |
| M14 | Velcro nylon hook/loop | tie-down | GSFC26797 | 1.85 | 0.09 | 1.02 | 0.83 | F | P | 3 | 2.7 |
| M15 | RTV 108 silicone | sealant | GSFC09365 | 4.32 | 1.10 | 0.02 | 4.30 | F | F | 0 | 0.0 |

*[Source: GSFC-OUTGASSING-DB records as listed, queried 2026-12-01; limits CDS-R14.1 §2.1.7 and ECSS-Q-ST-70-02C cl. 5.5.3.1; computed by `analysis/ch12_materials.py`; masses are assumption A12-1.]*

![Figure 12.2](figures/out/fig_d4_12_2_outgassing.png)

**Figure 12.2** — TML against CVCM for the EOSAT-1 payload DML candidates, with the CDS limits. Open markers show RML (TML − WVR) for materials with significant water uptake; a material whose open marker falls inside the TML limit passes the ECSS mass-loss criterion.

*[Source: as Table 12.1. Plotted by `figures/scripts/fig_d4_12_2_outgassing.py`.]*

**Result.** Nine of the fifteen materials pass both sets of limits. Two pass ECSS and fail the CDS: Vespel SP-1 (TML 1.04 %, RML 0.85 %) and the nylon hook-and-loop fastener (TML 1.85 %, RML 0.83 %). Both lose mostly water, as ECSS expects of polyimides and polyamides. None passes the CDS and fails ECSS. Four fail both: the baffle black paint system (RML 1.32 %), the dissipative white radiator paint (RML 4.09 %), the Kapton tape with acrylic adhesive (CVCM 0.14 %) and the one-component silicone sealant (CVCM 1.10 %).

The two materials that fail on CVCM (M10 and M15) are replaced, since a condensable fraction above the limit is the property that threatens the optics. The remaining thirteen hold 30.9 mg of condensable material by the screening measure. The FR-4 boards hold 15.0 mg of it, a share of 0.485, because their large mass outweighs their low CVCM; the conformal coating (5.0 mg) and the wire insulation (4.0 mg) come next. The materials near the focal plane hold 2.4 mg. The entries reported as CVCM 0.00 % could together hold up to 2.45 mg at the rounding limit of 0.005 %, as much as everything near the focal plane, which is a reason to test the potting compound and standoffs near the detector rather than trust a rounded zero.

**Sanity check.** The FR-4 entry gives 150 g × 0.01 % = 0.015 g = 15.0 mg, and the inventory total is the sum of the condensable column without M10 and M15 (1.4 mg and 0.0 mg): 15.0 + 5.0 + 1.6 + 0.0 + 0.2 + 1.0 + 0.6 + 0.0 + 4.0 + 0.0 + 0.0 + 0.8 + 2.7 = 30.9 mg. The ranking, which puts a benign-looking laminate first, is the useful result. It is a ranking only: ECSS-Q-ST-70-02C forbids using screening data to predict deposits, and the inventory does not say how much reaches the detector.

### 12.6.2 What the review does with the result

**The CDS-only failures** (M11, M14) depend on which criterion the launch provider applies, and that is to be confirmed against the provider's documents. The CubeSat Design Specification states its limit on total mass loss. The rideshare user's guide of the baseline launch is understood to state its limit on recovered mass loss (RML at most 1.0 %, CVCM at most 0.1 %, by ASTM E595), and on that criterion M11 and M14 pass without a waiver. If the provider applies the CDS limit as written, the two materials need a waiver, supported by the ECSS argument that the excess mass loss is water: the WVR values are 0.19 % and 1.02 %, the RML values pass, and EOSAT-1 has no equipment below −100 °C and no high voltage, which are two of the ECSS conditions for accepting such materials. The other two conditions (fast desorption, dry purge until launch) become requirements on the integration plan. The Vespel standoffs sit next to the focal plane, so the payload team may prefer to bake them and test after baking, as ECSS suggests, rather than rely on the waiver.

**The coatings** are a design matter, because the thermal design already names them. The thermal model gives the −Z radiator a white coating of solar absorptance 0.17 and emittance 0.92, described as Z-93 (`tcs.yaml: network.surfaces`), and the aperture and baffle an absorptance of 0.90. The closest database records found are a dissipative silicate variant for the white and an Aeroglaze black over epoxy primer for the black.

> **Design-review finding D4-DR-12.** *Two coatings named in the EOSAT-1 thermal design fail both outgassing screens on mass loss.* The database record for the dissipative white silicate paint (GSFC32464) gives TML 5.82 % and RML 4.09 % with CVCM 0.00 %; the record for the black urethane over epoxy primer (GSFC33016) gives TML 2.42 %, RML 1.32 % and CVCM 0.01 %. Both fail the CDS TML limit and the ECSS RML limit, and the black sits on the baffle in the field of view of the cooled focal plane. **Options:** (1) confirm the exact products, primers and cure schedules and find or commission matching outgassing tests, since the records may not represent the flight process; (2) bake the painted parts to the highest permissible temperature for several days and retest after baking, as ECSS-Q-ST-70-02C notes is becoming standard; (3) for the radiator, argue the ECSS relaxations for high-outgassing materials (outgassing species not critical, location away from sensitive items, low CVCM) through a request for deviation, and obtain a CDS waiver; (4) for the baffle, choose a black with passing data or an anodised black finish. **Recommendation:** options 1 and 2 for both coatings now; option 3 for the external radiator if retest still fails; option 4 for the baffle if retest fails, because its line of sight to the focal plane removes the location argument. **Owners:** S2 (thermal coatings) and P1 (baffle), with D4 (M&P).

**The inventory ranking** sets the priority for bake-out. The payload electronics boards, with their coating and harness, hold most of the condensable inventory, so a bake of the populated, coated boards (at the highest temperature their parts allow) and of the harness before they are integrated near the telescope removes more condensable mass than any change of adhesive near the detector could. A witness plate or quartz crystal microbalance during the bake shows when the outgassing rate has fallen.

### 12.6.3 Decontamination as a design requirement

The decontamination heater turns the cold focal plane from a permanent trap into a temporary one, and the PA requirements that follow can be written for the EOSAT-1 DML:

1. Every material within line of sight of the focal plane is screened to the ECSS limits with no waiver, has a non-rounded CVCM from a test of the flight process, and is rated for the +50 °C decontamination temperature with margin.
2. Decontamination bakes are planned to last hours to days, so that the nearby materials stay inside the screening-test regime; any longer bake triggers the ECSS requirement for a dedicated test at temperature.
3. The baffle and venting design ensure that species released from the focal plane during a bake leave the payload bay without passing a colder optical surface.
4. The first decontamination is planned during commissioning, when outgassing from the whole spacecraft is highest, and its effect on the detector response is measured, which gives O1 the evidence to schedule later bakes.

The simulator models the bake's thermal effect but not contamination, so the first and last of these are verified by test and by in-orbit measurement, and the simulator cannot stand in for either.

### 12.6.4 The declared processes list

The processes that make the payload compartment also go on the DPL: bonding with the epoxy of M03 (surface preparation, mix ratio, cure schedule, witness coupons), potting with M04, conformal coating with M02, painting with the coatings of D4-DR-12, staking with M06, and the soldering and crimping of Chapter 13. A DPL entry for a process names the material and its DML entry, the procedure and its revision, the critical parameters and their limits, the inspection, the operator qualification and the verification evidence. For conformal coating, NASA's polymeric application standard NASA-STD-8739.1 is the workmanship reference on the US side [NASA-STD-8739.1]; Problem 12.5 asks for the entry. The match between DML and DPL matters because the outgassing record is valid only for the mix ratio and cure in the record, and the DPL is where the team commits to that mix and cure.

## Summary

Materials and processes assurance validates materials, qualifies mechanical parts and verifies processes, and records them in three declared lists that the reviews approve. Outgassing is screened by a 24-hour, 125 °C vacuum test that gives TML, CVCM and WVR; the CDS limits TML to 1.0 % and CVCM to 0.1 %, while ECSS limits RML (TML − WVR) to below 1.0 % and CVCM to below 0.10 %, so materials that lose mostly water can pass ECSS and fail the CDS. Screening data rank materials and must not be used to predict deposits. Of fifteen candidates for the EOSAT-1 payload compartment, taken from the open GSFC database, nine pass both screens, two (Vespel SP-1, nylon hook-and-loop) pass only ECSS, and four fail both, including the radiator white and baffle black that the thermal design names (D4-DR-12). After replacing the two CVCM failures, the condensable inventory is 30.9 mg, of which the FR-4 boards hold 0.485, so the bake-out priority is the electronics and harness. The cooled focal plane at −15 °C sits 40 K below the screening collector, and the +50 °C decontamination bake breaches its red-high limit by 32.5 K, which makes material ratings and bake duration requirements. Galvanic couples follow ECSS-Q-ST-70C Table 5-1, in which titanium and 300-series stainless steel are compatible without restriction and 7000-series aluminium with stainless steel needs specific measures.

## Problems

**12.1** Screen the fifteen materials of Table 12.1 against both sets of limits yourself, starting from TML, CVCM and WVR. List the materials that pass both, pass only one, and fail both.

**12.2** A potted magnetic component for the payload power supply uses a potting compound whose database record shows CVCM 0.12 %. Write a bake-out plan: what limits the temperature, how long, and how you will show it worked.

**12.3** Explain why a detector at −15 °C needs a decontamination heater even when every material passes the CVCM limit. Give the temperature difference to the screening collector.

**12.4** Choose a fastener and insert combination for an aluminium-copper alloy panel, using the codes of Figure 12.1. What does a code 2 couple require of the integration plan, and what would change for a 7000-series panel?

**12.5** Write the declared process list entry for conformal coating the payload boards with the material M02.

**12.6** The payload team doubles the conformal-coating mass to 20 g. What is the new condensable inventory, and the new share held by the FR-4 boards?

**12.7** Compute the RML of Vespel SP-1 (record GSFC31030) and state which outgassing limits it meets.

**12.8** Several DML entries report CVCM 0.00 %. Compute the largest condensable mass they could hold together if each true value were 0.005 %, and compare it with the condensable mass near the focal plane.

### Answers

**12.1** Pass both: M01, M02, M03, M04, M05, M06, M09, M12, M13. Pass ECSS only: M11, M14. Pass CDS only: none. Fail both: M07, M08, M10, M15.

**12.2** The temperature is limited by the lowest rating of any part or material in the component (often a commercial part at 85 °C, or the potting's own glass transition); bake for several days at that temperature in vacuum, monitor the outgassing rate with a quartz crystal microbalance or witness plate until it falls to an agreed level, and retest a coupon baked with the part to show the CVCM after baking is below 0.10 %. A CVCM of 0.12 % fails both limits, so without the bake the material needs a request for deviation.

**12.3** Screening measures condensation on a 25 °C collector; species that do not stick at 25 °C can condense at −15 °C, 40 K colder, so passing the CVCM limit does not guarantee a clean detector. Some condensation over the mission is expected, and the heater (+50 °C) is the means to remove it.

**12.4** Titanium or 300-series stainless steel fasteners with stainless steel inserts in an Al-Cu panel: fastener–insert code 0, panel–insert code 2. Code 2 requires the hardware to be kept in a clean-room environment, or the joint protected (conversion coating, wet installation) for any storage outside it. For a 7000-series panel the panel–insert couple becomes code 3, which requires specific measures in all cases.

**12.5** Process: conformal coating of payload printed boards; material M02 (Arathane 5750 A/B, record GFC37328, TML 0.48 %, CVCM 0.05 %); procedure and revision; surface cleaning and cleanliness check; masking of connectors and test points; mix ratio and pot life as in the qualified record; application method and thickness range; cure schedule as in the record; inspection (coverage under UV, thickness, voids, bubbles); operator certification; verification by witness coupons and, if required, outgassing retest after cure; reference workmanship standard NASA-STD-8739.1 or the ECSS equivalent.

**12.6** Coating condensable 10.0 mg; inventory 35.9 mg; FR-4 share 15.0/35.9 = 0.418.

**12.7** RML = 1.04 − 0.19 = 0.85 %. Meets ECSS (RML < 1.0 %, CVCM 0.00 % < 0.10 %); fails the CDS TML limit (1.04 % > 1.0 %).

**12.8** 2.45 mg, about the same as the 2.4 mg of condensable material near the focal plane.
