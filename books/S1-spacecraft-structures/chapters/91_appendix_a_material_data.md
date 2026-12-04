# Appendix A — Material data for small-spacecraft structures

This appendix gathers in one place the material properties the book uses, the rules for using them, and the screening data a materials list needs. Its tables are written by `analysis/chApp_A_material_table.py`, which reads the property dictionaries of the Chapter 3 and Chapter 5 scripts without executing them, so the appendix and the chapters cannot disagree.

## A.1 Typical values and design allowables

Every property in Tables A.1 and A.2 is a typical room-temperature value of the kind a supplier or a handbook quotes for the alloy, temper or product form. They are used in this book to teach methods and to size EOSAT-1's structure to the depth a textbook can, and they are labelled as assumptions in the number logs. They are not design allowables.

A design allowable is a strength value with a stated statistical basis, measured on a specified product form, thickness range and grain direction. The A-basis value is the one that at least 99 % of the population is expected to exceed, with 95 % confidence; the B-basis value is the one that 90 % is expected to exceed, with 95 % confidence. ECSS-E-ST-32-08 requires flight structure to be analysed with allowables from a controlled source, characterised for the actual product form and environment, and sets out how materials are characterised when no such source exists [ECSS-E-ST-32-08]. The historical open source of metallic allowables is MIL-HDBK-5J, now superseded by the MMPDS series [MIL-HDBK-5J]; ECSS-E-HB-32-20 gives material data and design methods for metals, composites and sandwich [ECSS-E-HB-32-20]. Chapter 3 §3.6 explains how the statistics work and why a typical value overstates the strength a designer may rely on, by a margin that is small for wrought aluminium plate and larger for castings, additively manufactured parts and composites, whose scatter is wider.

A flight analysis of EOSAT-1 would therefore replace each row of Table A.1 by the allowable for the plate thickness and grain direction of the part, and the margins of Chapters 4 to 14 would fall in proportion. With margins as large as those of the rails (Table 14.4) that changes nothing; with the joint margins of Chapter 7 it can.

## A.2 Metals and laminates

**Table A.1** — Typical room-temperature properties of the materials used in this book. ρ density, E Young's modulus, ν Poisson's ratio, σ_y 0.2 % proof stress, σ_u ultimate tensile strength, α coefficient of thermal expansion, k thermal conductivity.

| Material | ρ (kg/m³) | E (GPa) | ν | σ_y (MPa) | σ_u (MPa) | α (10⁻⁶/K) | k (W/m/K) | E/ρ (MJ/kg) | EOSAT-1 use |
|---|---|---|---|---|---|---|---|---|---|
| Al 7075-T7351 | 2810 | 72.0 | 0.33 | 435 | 505 | 23.4 | 155.0 | 25.6 | frame and rails (E-09) |
| Al 7075-T6 | 2810 | 71.7 | 0.33 | 503 | 572 | 23.4 | 130.0 | 25.5 | rejected for rails (SCC, Ch. 3) |
| Al 6061-T6 | 2700 | 68.9 | 0.33 | 276 | 310 | 23.6 | 167.0 | 25.5 | decks, brackets, imager mount (E-09, E-13) |
| Al 6082-T6 | 2700 | 70.0 | 0.33 | 260 | 310 | 23.4 | 170.0 | 25.9 | CDS-listed alternative |
| Al 5052-H32 | 2680 | 70.3 | 0.33 | 193 | 228 | 23.8 | 138.0 | 26.2 | honeycomb foil alloy |
| Ti-6Al-4V | 4430 | 114.0 | 0.34 | 880 | 950 | 8.6 | 6.7 | 25.7 | tank shell (Ch. 12) |
| A286 | 7940 | 201.0 | 0.30 | 827 | 1103 | 16.5 | 12.7 | 25.3 | fasteners M2.5/M3 (E-09) |
| SS 304 | 8000 | 193.0 | 0.29 | 215 | 505 | 17.3 | 16.2 | 24.1 | inserts (helical coil, E-09) |
| FR-4 | 1850 | 20.0 | 0.13 | — | 310 | 14.0 | 0.3 | 10.8 | wing and body-panel substrates (E-06) |

*[Source: `analysis/chApp_A_material_table.py`, from `analysis/ch03_materials.py` and `analysis/ch05_common.py`; typical values, [ASSUMPTION] in NUMBERS_ch03 N3.1; Poisson's ratios typical, FR-4 from E-06.]*

The specific stiffness column shows why the choice between the aluminium alloys, titanium and A286 is never made on stiffness: all of them lie within 6 % of 25 MJ/kg. FR-4's 10.8 MJ/kg is the reason a stowed FR-4 wing panel needs many hold-down points (Chapter 6). The choice between the aluminium alloys is made on strength, stress-corrosion resistance, machinability and cost (Chapter 3, WE 3.4), and between aluminium and titanium on strength, thermal expansion and conductivity.

**Table A.2** — Composite, core and fastener-class data used in the worked examples.

| Material | Property | Value | Used in |
|---|---|---|---|
| CFRP unidirectional ply (T300-class/epoxy, V_f ≈ 0.6) | E₁ / E₂ / G₁₂ / ν₁₂ / ρ | 135 GPa / 10 GPa / 5 GPa / 0.30 / 1600 kg/m³ | Ch. 3 WE 3.2 |
| Al 5052 hexagonal honeycomb, 3.2 mm cell | ρ / G_c (weak direction) / τ_allow / E_c (through thickness) | 50 kg/m³ / 150 MPa / 0.90 MPa / 600 MPa | Ch. 6 WE 6.4 |
| A286, 1100 MPa fastener class | σ_y / σ_u | 880 / 1100 MPa | Ch. 7 joint analysis |

*[Source: as Table A.1; honeycomb values [ASSUMPTION] in NUMBERS_ch06.]*

Two A286 entries appear because the chapters use two. Chapter 3 compares alloys with a generic A286 bar; Chapter 7 analyses fasteners of the 1100 MPa strength class, whose minimum properties come from the fastener procurement specification. A flight analysis uses the procurement specification's values for every fastener.

## A.3 Stress-corrosion cracking classes

ECSS-Q-ST-70-36 classifies alloys and tempers by their resistance to stress-corrosion cracking and requires a justification for any low-resistance material used under sustained tensile stress [ECSS-Q-ST-70-36]. For EOSAT-1 the consequences are those of Chapter 3: 7075 is used only in a T73-type temper (T7351 for plate) wherever it carries a sustained stress, 6061-T6 and the 5xxx alloys are in the high-resistance class, and A286 fasteners are not susceptible [NASA-RP-1228]. 7075-T6 appears in Table A.1 only because the rail trade of Chapter 3 rejects it on this criterion before scoring.

## A.4 Outgassing data

The CubeSat Design Specification requires every non-metallic material to have a total mass loss (TML) of at most 1.0 % and collected volatile condensable material (CVCM) of at most 0.1 %, measured by the ASTM E595 test or its ECSS counterpart ECSS-Q-ST-70-02 [CDS-14.1, 2.1.7; ECSS-Q-ST-70-02]. NASA Goddard maintains the open database of such measurements [NASA-OUTGAS].

The database is searchable only interactively, so this edition could not retrieve its entries by script, and the book prints no TML or CVCM values. The record each entry needs is the template of Chapter 3, Table 3.2: the material's trade name and supplier exactly as listed, its cure or processing condition (outgassing depends strongly on cure), the database's TML, CVCM and water vapour regained, the date the entry was retrieved, and the pass/fail decision against the limits. A material that fails, or that has no entry, is either baked out, tested, or replaced, and the decision is recorded in the declared materials list (ECSS-Q-ST-70-71) [ECSS-Q-ST-70-71]. EOSAT-1's non-metallic inventory (Chapter 3, WE 3.2) is about 1.6 kg, dominated by the FR-4 of the wing and body-panel substrates; at the CDS limits it could release at most 16 g of mass and 1.6 g of condensables in orbit.

## A.5 Galvanic compatibility

Chapter 3, Figure 3.3, ranks the metal pairs on EOSAT-1 by their separation in the galvanic series of NASA RP-1228 [NASA-RP-1228]. The pairs that need attention are aluminium against stainless steel and A286 (the fasteners and inserts in the frame), aluminium against titanium (the propulsion module's tank and fittings, Chapter 12) and aluminium against carbon fibre (if a composite panel is chosen for the wings, Chapter 6). The usual measures are a conversion coating or anodise on the aluminium, wet installation of fasteners with a primer where humidity exposure is long, and a larger anodic area than cathodic area. Chapter 7 adds one structural consequence: conversion coatings lower the friction coefficient allowed for slip analysis, which is why the wing hinge brackets meet bare.

## A.6 Using the data in a new design

Before a property from Table A.1 or A.2 is used in a margin that will be reported at a review:

1. replace it by the allowable for the product form, thickness and direction of the part, with the source stated;
2. correct it for the temperature range of Chapter 12 and S2 where the material is used near its limits (polymers, adhesives and the FR-4 substrate lose stiffness well below 100 °C);
3. for joints and inserts, use the procurement or qualification values of the hardware actually bought;
4. record the source and the correction in the number log, as this book records its assumptions.

## References

- [CDS-14.1] The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 9 February 2022, clause 2.1.7. https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf
- [ECSS-E-HB-32-20] ECSS, *Space engineering — Structural materials handbook*, ECSS-E-HB-32-20 Parts 1A–8A, 20 March 2011. https://ecss.nl/wp-content/uploads/handbooks/ecss-e-hb/ECSS-E-HB-32-20_Part1A.pdf
- [ECSS-E-ST-32-08] ECSS, *Space engineering — Materials*, ECSS-E-ST-32-08C Rev.1, 15 October 2014. https://ecss.nl/wp-content/uploads/2014/10/ECSS-E-ST-32-08C-Rev.1(15October2014).pdf
- [ECSS-Q-ST-70-02] ECSS, *Space product assurance — Thermal vacuum outgassing test for the screening of space materials*, ECSS-Q-ST-70-02C, 15 November 2008. https://ecss.nl/standard/ecss-q-st-70-02c-thermal-vacuum-outgassing-test-for-the-screening-of-space-materials/
- [ECSS-Q-ST-70-36] ECSS, *Space product assurance — Material selection for controlling stress-corrosion cracking*, ECSS-Q-ST-70-36C, 6 March 2009. https://ecss.nl/standards/active-standards/
- [ECSS-Q-ST-70-71] ECSS, *Space product assurance — Materials, processes and their data selection*, ECSS-Q-ST-70-71C Rev.1, 15 October 2019. https://ecss.nl/standards/active-standards/
- [MIL-HDBK-5J] US Department of Defense, *Metallic Materials and Elements for Aerospace Vehicle Structures*, MIL-HDBK-5J, 31 January 2003 (superseded by MMPDS). https://everyspec.com/MIL-HDBK/MIL-HDBK-0001-0099/MIL_HDBK_5J_139/
- [NASA-OUTGAS] NASA Goddard, *Outgassing Database*. https://outgassing.nasa.gov/
- [NASA-RP-1228] R. T. Barrett, *Fastener Design Manual*, NASA RP-1228, 1990. https://ntrs.nasa.gov/citations/19900009424
