# Chapter 8 — Displacement Damage, Solar Cells and Radiation Hardness Assurance

> **Recommended background.** ECSS-E-ST-10-12C clause 8 (displacement damage); ECSS-E-HB-10-12A section 7, whose NIEL tables this chapter uses; ECSS-Q-ST-60-15C Rev.1, *Radiation hardness assurance*. This chapter uses the NIEL definition of Chapter 5 (§5.4.4), the spectra and shield distribution of Chapter 6 and the single-event results of Chapter 7. It hands the solar-array end-of-life factor to S3, *Spacecraft Power Systems*, the detector damage to P1, *Optical Payloads*, and the hardness-assurance process to D4, *Product Assurance and Reliability*.

Ionising dose and single events come from the energy a particle gives to electrons. A much smaller share of its energy goes into knocking atoms out of their places in a crystal, and that share does a different kind of harm. The displaced atoms and the vacancies they leave combine into stable defects that trap and release charge carriers, shortening the lifetime of minority carriers in solar cells and bipolar transistors, raising the dark current of image sensors and degrading the charge-transfer efficiency of CCDs. Displacement damage is cumulative like ionising dose, but it is measured and tested differently, and on a small Earth-observation spacecraft it governs two items in the budget: how much power the solar array still delivers at end of life, and how noisy the imager's detector becomes.

This chapter computes both for EOSAT-1 and then steps back to the process that ties Chapters 5 to 8 together: radiation hardness assurance, the activity that ensures every electronic part on board tolerates the environment it will see, with documented margins. The solar-array example tests a number in the configuration: the 2.75 per cent per year degradation that `subsystems/eps.yaml` assumes. The analysis shows radiation alone accounts for a small fraction of it, and the chapter presents that as a design-review finding.

## Learning objectives

By the end of this chapter, you will be able to:

1. Compute a displacement damage dose from proton and electron spectra using tabulated NIEL, and convert it to an equivalent fluence of a reference particle
2. Estimate solar-cell power loss by the displacement-damage-dose and equivalent-fluence methods, using manufacturer degradation data, and compare it with a configured degradation rate
3. Assess displacement damage in an imager detector and express it as the equivalent 10 MeV proton fluence a test programme needs
4. Run a radiation hardness assurance flow per ECSS-Q-ST-60-15: assess part families, plan tests, calculate margins and report
5. Explain how commercial parts enter the hardness-assurance process of a CubeSat, and what evidence each route provides

---

## 8.1 Displacement damage and NIEL

### 8.1.1 From collision to defect

When a proton, electron or neutron transfers more than a threshold energy (about 21 eV in silicon) to a lattice atom, the atom is driven from its site and becomes a **primary knock-on atom**. If its recoil energy is large, it displaces further atoms in a cascade; the Kinchin–Pease model, the first reference of ECSS-E-ST-10-12 Annex A, estimates the number of displacements from the energy available. Most vacancies and interstitials recombine within picoseconds. The survivors migrate and react with each other and with impurities (oxygen, phosphorus, carbon) to form stable defects whose energy levels lie inside the band gap.

ECSS-E-ST-10-12 clause 8.1 summarises the consequence: defects change minority-carrier lifetimes and increase light absorption in crystalline optical materials. Levels near mid-gap act as generation centres (raising leakage and dark current), as recombination centres (lowering gain in bipolar transistors, photocurrent in photodiodes and short-circuit current in solar cells) and as traps (removing charge in transit, which degrades the charge-transfer efficiency of a CCD). Table 8.1 lists the technologies concerned.

**Table 8.1** — Displacement damage effects by technology (after ECSS-E-ST-10-12 Tables 8-1 and 8-2).

| Technology | Effects |
|---|---|
| Bipolar transistors and ICs | Gain ($h_{FE}$) loss at low current; PNP more sensitive than NPN |
| Diodes | Increased leakage, increased forward voltage |
| CCDs | Charge-transfer efficiency loss, dark current, hot pixels, bright columns, random telegraph signals |
| Active-pixel sensors | Dark current, hot pixels, random telegraph signals, reduced responsivity |
| Photodiodes, phototransistors | Reduced photocurrent and responsivity, increased dark current |
| LEDs, laser diodes, optocouplers | Reduced light output, raised threshold current, reduced current-transfer ratio |
| Solar cells (Si, GaAs, multijunction) | Reduced short-circuit current, open-circuit voltage and maximum power |
| Optical materials | Reduced transmission (colouration) |

*[Source: ECSS-E-ST-10-12 cl. 8.1, Tables 8-1 and 8-2]*

### 8.1.2 NIEL and the NIEL hypothesis

The rate at which a particle loses energy to displacements, per unit areal density, is its **non-ionising energy loss** (Chapter 5 §5.4.4). The **NIEL hypothesis** holds that the damage a particle causes in a given material is proportional to the energy it deposits in displacements, whatever the particle and its energy. If it holds, any spectrum can be reduced to a single **displacement damage dose** (DDD, or total non-ionising dose, TNID) in MeV/g,

$$D_d = \int \frac{d\Phi}{dE}(E)\,\mathrm{NIEL}(E)\,dE$$

and damage measured with one particle at one energy can be transferred to any other. ECSS-E-ST-10-12 clause 8.5.2 builds its method on this: the TNID is calculated by integrating NIEL times fluence for each particle species, and the **displacement damage equivalent fluence** (DDEF) of a reference particle is the TNID divided by that particle's NIEL. Typical references are 10 MeV protons for electronic and optoelectronic parts and 1 MeV electrons for solar cells. Clause 8.5.2.2c adds a rule that is easy to forget: the same NIEL function must be used to convert the test fluence and the environment, otherwise the comparison is meaningless.

The hypothesis is an approximation. ECSS-E-HB-10-12 section 7.7 notes that NIEL values from different Monte Carlo calculations differ by about 10 per cent for neutrons and up to about 50 per cent for high-energy protons, and that a larger uncertainty lies in the hypothesis itself, because NIEL counts energy in the first interaction, while the stable defects formed depend on the cascade's structure. The handbook's comparison of optoelectronic devices shows some following only the elastic part of NIEL. For a GaAs solar cell, where electrons and protons produce different defect structures, the equivalence between proton and electron damage through their NIEL ratio is the least certain step, and Section 8.2 treats it with a bounding sensitivity.

### 8.1.3 The NIEL tables

ECSS-E-HB-10-12 section 7.6 tabulates NIEL for electrons, protons and neutrons in silicon and for electrons and protons in gallium arsenide, recommending the worst-case columns of its Tables 8 to 10 for most applications. With those columns, the handbook applies no additional margin for NIEL uncertainty. Figure 8.1 plots them.

![Figure 8.1](figures/out/fig_d3_08_1_niel.png)

**Figure 8.1** — NIEL in silicon and gallium arsenide for protons (1–220 MeV) and electrons (0.2–200 MeV), worst-case columns of ECSS-E-HB-10-12A Tables 8–10. The GaAs proton value at 40 MeV is printed in the handbook as 0.0422 MeV cm²/g, a misprint for 0.00422 (both source columns give about 0.004); the corrected value is plotted and used.

*[Source: ECSS-E-HB-10-12 Tables 8–10; `figures/scripts/fig_d3_08_1_niel.py`]*

The curves drive the calculations that follow in several ways. Proton NIEL falls steeply with energy up to tens of MeV: a 1 MeV proton deposits 6.6 times the displacement energy per gram of a 10 MeV proton in silicon, so low-energy protons dominate the damage in thinly shielded parts. Electron NIEL rises with energy from a threshold near 0.2 MeV and is two to three orders of magnitude below proton NIEL: in GaAs a 10 MeV proton has 275 times the NIEL of a 1 MeV electron. And above about 50 MeV, proton NIEL in GaAs flattens near 0.004 MeV cm²/g while in silicon it keeps falling, so the relative damage of high-energy protons is material-dependent.

## 8.2 Solar cells

### 8.2.1 How a solar cell degrades

A solar cell converts photons into electron–hole pairs and collects them across its junction. Minority carriers generated away from the junction must diffuse to it before they recombine; their diffusion length sets how much of the absorbed light becomes current. Displacement defects shorten the minority-carrier lifetime and so the diffusion length, which lowers the short-circuit current; recombination centres in the depletion region raise the dark current and lower the open-circuit voltage (ECSS-E-ST-10-12 Table 8-2). Maximum power falls with both. In a triple-junction InGaP/GaAs/Ge cell, the subcells are connected in series and the current-limiting subcell (usually the GaAs middle cell after irradiation) determines the loss.

Cells are protected from the low-energy end of the spectrum by a **coverglass**, typically 75 to 150 µm of ceria-doped borosilicate bonded over the cell, which stops low-energy protons that would otherwise deposit their damage in the junction region near the surface. The rear is protected by the panel substrate, which on a deployable wing is thin.

### 8.2.2 The equivalent-fluence method

Manufacturers characterise cell degradation by irradiating with 1 MeV electrons and reporting the remaining fraction of each electrical parameter at several fluences. The data sheet of the AZUR SPACE 3G30-Advanced assembly, the cell named for EOSAT-1 in `subsystems/tcs.yaml`, gives Voc, Isc, Vmp and Imp at fluences of 5 × 10¹³, 2.5 × 10¹⁴, 5 × 10¹⁴, 10¹⁵ and 10¹⁶ e/cm² for the coverglass-interconnect-cell assembly with a 100 µm AR-coated coverglass [AZUR-3G30]. Table 8.2 gives the remaining maximum power, computed as the ratio of Vmp × Imp to its beginning-of-life value.

**Table 8.2** — Remaining maximum power of the AZUR 3G30-Advanced CIC after 1 MeV electron irradiation (data sheet values; AM0, 28 °C).

| 1 MeV e⁻ fluence (cm⁻²) | 0 | 5 × 10¹³ | 2.5 × 10¹⁴ | 5 × 10¹⁴ | 10¹⁵ | 10¹⁶ |
|---|---|---|---|---|---|---|
| Vmp (mV) | 2400 | 2326 | 2287 | 2251 | 2220 | 2117 |
| Imp (mA) | 1170 | 1163 | 1161 | 1157 | 1124 | 835 |
| Pmp / Pmp,BOL | 1.000 | 0.963 | 0.946 | 0.928 | 0.889 | 0.630 |

*[Source: AZUR-3G30 data sheet DB 00010893-02; ratios computed in `analysis/ch08_ddd_solar.py`]*

The degradation is steep at first, 3.7 per cent by 5 × 10¹³ e/cm², and then slows. A common fit is $P/P_0 = 1 - C\log_{10}(1 + \Phi/\Phi_x)$; for these data the least-squares values are $C = 0.308$ and $\Phi_x = 6.8\times10^{14}$ e/cm², with a maximum residual of 0.027 at low fluence, where the fit underestimates the initial drop. The worked example therefore interpolates the data directly (linearly in fluence from zero to 5 × 10¹³ e/cm², then linearly in log fluence) and reports the fit only as a comparison.

To use these curves, the mission's mixed proton and electron environment must be converted to an equivalent 1 MeV electron fluence. The **equivalent-fluence method**, developed at JPL for silicon and GaAs cells, does this with relative damage coefficients measured for each particle and energy, folded with the shielded spectrum. The JPL handbooks that tabulate those coefficients are not among this volume's verified open sources, so this chapter uses the NIEL route of ECSS-E-ST-10-12, which the next section describes and which leads to the same kind of number.

### 8.2.3 The displacement-damage-dose method

The **displacement-damage-dose method** computes the DDD in the cell's active material from the shielded spectra and NIEL, and converts it to an equivalent 1 MeV electron fluence by dividing by the NIEL of 1 MeV electrons:

$$\Phi_{1\,MeV,eq} = \frac{D_d}{\mathrm{NIEL}_e(1\ \mathrm{MeV})}$$

which is ECSS-E-ST-10-12 clause 8.5.2.1a.1 with 1 MeV electrons as the reference. For GaAs, $\mathrm{NIEL}_e(1\ \mathrm{MeV}) = 2.40\times10^{-5}$ MeV cm²/g (ECSS-E-HB-10-12 Table 8).

A cell on a deployable wing is irradiated from both sides. With the semi-infinite slab geometry of Chapter 6 applied to each side separately, a particle arriving at $\mu = \cos\theta$ crosses $t/\mu$ of shield, and

$$D_d = \sum_{\mathrm{sides}}\frac{1}{2}\int\frac{d\Phi}{dE}(E)\int_0^1 \mathrm{NIEL}\big(E'(E, t_{side}/\mu)\big)\,d\mu\,dE$$

with the residual energy $E'$ from the range–energy method in the coverglass (front) or the substrate (rear). Protons stopping inside the cell are counted with the NIEL at the lowest tabulated energy (1 MeV) if their residual energy exceeds 0.1 MeV. That treatment underestimates their damage, since NIEL keeps rising below 1 MeV, but those protons also stop within micrometres and deposit much of their damage below the junction; it is stated as a limitation.

Linear NIEL scaling between protons and electrons is the weakest link. Equating a proton DDD to an electron fluence through the NIEL ratio at 1 MeV assumes both particles create damage in proportion to their displacement energy, which ECSS-E-HB-10-12 section 7.7 identifies as the largest uncertainty of the method; if electron damage grows faster than linearly with electron NIEL, the conversion underrates the protons. The bounding approach used here multiplies the proton DDD by a weight of 1, 3, 10 or 30 before conversion and reports the range of remaining factors.

### 8.2.4 The effect of the coverglass

As a radiation shield the coverglass costs no extra mass, since it is already there, and it sits directly over the sensitive volume. For EOSAT-1's spectrum, the front-side DDD from trapped protons with no coverglass would be 1.86 × 10⁹ MeV/g; with 100 µm it is 1.52 × 10⁷ MeV/g, 122 times less, because the trapped spectrum contains many low-energy protons whose NIEL is high (Table 6.1: 106 protons cm⁻² s⁻¹ above 1 MeV against 25.1 above 10 MeV). Thickening the glass beyond 100 µm continues to help, but slowly: the total front-side DDD falls from 1.14 × 10⁸ MeV/g at 100 µm to 5.8 × 10⁷ at 300 µm and 2.4 × 10⁷ at 1000 µm, and the thickness that halves it is 307 µm (Problem 8.2). As with total dose (Chapter 6 §6.5), the first fraction of a millimetre removes the soft part of the spectrum and further thickness buys little.

## 8.3 Detectors and optoelectronics

### 8.3.1 Image sensors

EOSAT-1's imager uses a linear CCD array of 8192 pixels at 5.5 µm pitch, cooled to −15 °C by a thermoelectric cooler (`subsystems/payload.yaml`, `manual/06_payload.md`). Displacement damage affects it in the ways ECSS-E-ST-10-12 Table 8-2 lists. The average **dark current** rises because defect levels near mid-gap generate carriers thermally; because a single proton can create a cluster of defects in one pixel, a tail of **hot pixels** appears whose dark current is far above the mean. **Random telegraph signals**, pixels that switch between discrete dark-current levels, follow from metastable defects; at low temperature they switch slowly, over minutes to hours. **Charge-transfer efficiency** falls because defects in the buried channel capture electrons from a charge packet and release them later, smearing signal into trailing pixels; a linear array transfers each packet through many stages, so the effect accumulates along the readout register.

Cooling suppresses dark current and hot pixels strongly, which is one reason the EOSAT-1 focal plane runs at −15 °C. It also slows trap emission and changes how CTE loss appears, so the operating temperature and readout timing both enter the damage assessment that P1 carries out with the payload's own test data.

The environment side of that assessment is the displacement damage equivalent fluence at the detector, expressed, as ECSS-E-ST-10-12 clause 8.5.2.1 suggests, as 10 MeV protons in silicon. It depends on the detector's shielding, which the configuration does not define: the imager sits at the −Z end behind its own optics, housing and the −Z panel. Table 8.3 gives the 10 MeV equivalent fluence for a range of solid-sphere aluminium thicknesses that brackets plausible designs.

**Table 8.3** — EOSAT-1 imager detector: total non-ionising dose in silicon and 10 MeV proton displacement-damage-equivalent fluence (solid sphere, AP-8 MIN, AE-8 MAX, ESP 95 %, NIEL from ECSS-E-HB-10-12 Tables 8 and 9).

| Al equivalent around detector | TNID, 2 yr (MeV/g) | DDEF 10 MeV p, 2 yr (cm⁻²) | DDEF 10 MeV p, 3 yr (cm⁻²) |
|---|---|---|---|
| 2.5 mm | 3.60 × 10⁷ | 3.74 × 10⁹ | 4.63 × 10⁹ |
| 5 mm | 1.87 × 10⁷ | 1.94 × 10⁹ | 2.43 × 10⁹ |
| 10 mm | 9.72 × 10⁶ | 1.01 × 10⁹ | 1.30 × 10⁹ |

*[Source: `analysis/ch08_ddd_solar.py`, NUMBERS_ch08 8-16, 8-17]*

A proton test of the CCD to a fluence of a few times 10⁹ cm⁻² at 10 MeV equivalent, with the RDM of §8.4 applied, therefore covers the mission. The SAA concentration of the trapped protons (Chapter 6) also causes a transient effect in the detector: proton hits during SAA passes produce bright spots and streaks in the image data, which the image-processing chain treats as background (ECSS-E-ST-10-12 clause 10); these hits leave no lasting damage.

### 8.3.2 Optocouplers and other optoelectronics

Optocouplers deserve a special mention because they are common in spacecraft power and interface circuits and are among the most displacement-sensitive parts on board: the LED's light output and the phototransistor's gain both fall, and the product, the current-transfer ratio, falls faster than either. ECSS-Q-ST-60-15 lists optocouplers, LEDs, laser diodes, photodiodes and phototransistors among the families to be assessed for TNID at any level (Table 5-2). For linear bipolar ICs, bipolar transistors, voltage-reference Zener diodes and thyristors, the same table requires assessment only if the TNID level exceeds the equivalent of 2 × 10¹¹ protons/cm² at 50 MeV. Behind 2.5 mm of aluminium, EOSAT-1's three-year TNID in silicon corresponds to 1.15 × 10¹⁰ protons/cm² at 50 MeV, a factor 17 below that level, so EOSAT-1's bipolar electronics need TNID assessment only if their location is much less shielded.

## 8.4 Radiation hardness assurance

### 8.4.1 The process

**Radiation hardness assurance (RHA)** consists, in the words of ECSS-Q-ST-60-15 clause 4.1, of all the activities undertaken to ensure that a space system's electronics perform to specification after exposure to the space radiation environment. Its core is the choice of parts with enough tolerance for their application, but it also reaches into system requirements, circuit design, spacecraft layout and operations. The flow of Figure 8.2 summarises it for EOSAT-1.

![Figure 8.2](figures/out/fig_d3_08_2_rha.png)

**Figure 8.2** — Radiation hardness assurance flow for EOSAT-1: from the environment specification through dose–depth and sector analysis to local TID, TNID and SEE levels per part, review of part data, the margin check, mitigation and the RHA report.

*[Source: after ECSS-Q-ST-60-15 Figure 4-1; `figures/scripts/fig_d3_08_2_rha.py`]*

ECSS-Q-ST-60-15 Rev.1 sets out the steps as requirements for each effect. For TID (clause 5.1):

1. The mission environment is defined per ECSS-E-ST-10-04 in a Mission Radiation Environment Specification (requirement 5.1a), in draft at the start of Phase A and final at SRR (5.1b). Appendix D of this book is EOSAT-1's.
2. Each EEE part belonging to the families of Table 5-1 is assessed for TID (5.1f). For integrated circuits, bipolar and MOS transistors, image sensors, optoelectronics and active hybrids, assessment is required at any dose; for some diodes and compound-semiconductor parts only above 100 or 300 krad(Si).
3. Test data are acceptable only if obtained per ESCC 22900 or MIL-STD-883 method 1019, on parts of identical technology (same process, mask and fab), with bias as severe as the application, and, for any device containing bipolar transistors, at a dose rate below 360 rad/h (5.1g). This last rule addresses ELDRS (Chapter 6 §6.1.2).
4. The component's TID sensitivity (TIDS) is the dose at which the one-sided tolerance limit for 90 per cent probability of survival at 90 per cent confidence exceeds the parameter limits (5.1m); the tolerance factor depends on the number of samples tested (2.065 for ten samples, 4.259 for three, Table 3-1).
5. The TID level each part receives (TIDL) is calculated by three-dimensional Monte Carlo or ray tracing per ECSS-E-ST-10-12 (5.1o); the solid-sphere curve with the slant technique, used in Chapter 6, is the method the standard's note describes.
6. The margin TIDS/TIDL must be at least 1.2 (5.1r), a margin that covers part uncertainties only, because the environment uncertainties are inside the environment specification.
7. Parts that fail are mitigated by shielding, redesign or replacement, and the result is documented in the equipment radiation analysis report, in draft at PDR and final at CDR for category C and D equipment.

TNID follows the same pattern (clause 5.2): Table 5-2 families, ESCC 22500 or MIL-STD-883 method 1017 tests, the 90/90 statistical sensitivity, ray tracing with at least 2000 sectors (5.2p), and a minimum margin of 1.2 (5.2q). TID and TNID drifts are combined in the worst-case circuit analysis (5.2s). For SEE (clause 5.3), the part families of Table 5-3 (all integrated circuits, MMICs, power diodes and transistors, among others) are assessed, destructive effects are excluded or mitigated, and rates of non-destructive effects enter the FMECA (clause 4.3). Equipment radiation control boards review the analysis after equipment PDR and again before test readiness (clause 4.5).

### 8.4.2 Categorising EOSAT-1's parts

Table 8.4 applies the Table 5-1 to 5-3 families of ECSS-Q-ST-60-15 to a representative EOSAT-1 parts list. The named processor is the GR712RC `[EXTENSION X-2]`; the other parts are generic types, since the configuration does not name them.

**Table 8.4** — RHA categorisation of representative EOSAT-1 parts (ECSS-Q-ST-60-15 Rev.1 Tables 5-1 to 5-3), with the local levels from Chapters 6–8 and the evidence route.

| Part | TID assessment | TNID assessment | SEE concerns | EOSAT-1 level and evidence route |
|---|---|---|---|---|
| OBC processor, GR712RC | Required (IC); rated 300 krad(Si) | Not listed (CMOS) | SEU (internal EDAC), SEFI; SEL immunity claimed | RDM 103 on TID; vendor data [GR712RC] |
| SDRAM, commercial | Required (IC) | Not listed | SEU, MBU, SEFI, SEL | Chapter 7 rates; lot test or published report; SEL protection unless threshold ≥ 60 MeV cm²/mg |
| NAND flash, 2 GB, commercial | Required (IC) | Not listed | SEFI, SEL, upsets in page buffers | Published test data; EDAC on stored data; SEL protection |
| Point-of-load and linear regulators (bipolar) | Required (IC); ELDRS: test below 360 rad/h | Only above 2 × 10¹¹ p/cm² at 50 MeV eq: not triggered | SET on outputs | Low-dose-rate data or margin; output filtering |
| Power MOSFETs in EPS switches | Required (transistor) | Not listed | SEB, SEGR | Voltage derating per test data |
| Optocouplers in EPS interfaces | Required | Required at any level | SET | Test or avoid; prefer magnetic or capacitive isolators |
| CCD detector (imager) | Required (image sensor) | Required at any level | Transient background in SAA | Proton test to the Table 8.3 fluence with margin (P1) |
| S-band transceiver (commercial module) | Required for its ICs | As its parts | SEU, SEFI, SEL | Board-level heritage or test; watchdog and power cycling |
| Solar cells | Outside the EEE tables; degradation per the cell qualification (ECSS-E-ST-20-08) | Displacement damage drives EOL power | — | Section 8.5 |

*[Source: ECSS-Q-ST-60-15 Rev.1 cl. 5.1–5.3 and Tables 5-1 to 5-3; local levels from Chapters 6–8]*

### 8.4.3 Lot acceptance, test methods and data sources

The standard distinguishes test data that characterise a part type from a **radiation verification test (RVT)**, also called a radiation lot acceptance test, on samples from the same diffusion lot as the flight parts (definition 3.2.9). Lot-to-lot variation in commercial processes can be large, so for parts with small margins an RVT on the flight lot is the only way to know the margin that is actually flown. RVT results that do not conform to the as-designed analysis are reported as nonconformances (5.1aa).

Test methods are those cited above: ESCC 22900 or MIL-STD-883 method 1019 for TID, ESCC 22500 or method 1017 for displacement damage, and ESCC 25100 or JEDEC JESD57 for single events (cited in ECSS-E-HB-10-12 section 8.4.1). Each specifies source, dose rate or beam, bias, sample size, measurements and annealing. Open data on previously tested parts are available from the NASA GSFC Radiation Effects and Analysis Group's database [GSFC-REAG], from ESA's radiation databases, and from conference data-workshop papers; a datum is usable only if the part, date code and test conditions match closely enough to argue identical technology (ECSS-Q-ST-60-15 5.1g.3).

### 8.4.4 Commercial parts in a CubeSat RHA

Small spacecraft use commercial parts because rad-hard equivalents cost far more, have older performance and are often unavailable in the needed functions. Sinclair and Dyer's survey of radiation practice in small satellites [SINCLAIR2013] and the NASA state-of-the-art report [NASA-SOA-AV] describe a common pattern: commercial parts for most functions, a radiation-tolerant or rad-hard supervisor or processor for the functions whose failure would end the mission, and system-level mitigation (EDAC, watchdogs, latch-up protection, power cycling) for single events. EOSAT-1 follows the pattern: a rad-hard GR712RC processor with commercial memory, flash, power conversion and radio.

Such programmes usually depart from ECSS-Q-ST-60-15 in two places, which must both be visible in the RHA plan. First, the statistical 90/90 tolerance requires enough samples from the flight lot, which a CubeSat seldom tests. The project substitutes a larger margin on a published or heritage rating; EOSAT-1's proposed X-4 level of 20 krad(Si) with MRDM 2 is an example, and Chapter 6 showed it gives an RDM of 6.9 at the onboard computer. Second, single-event latch-up in commercial CMOS is handled by protection circuits where immune parts are not used; ECSS-Q-ST-60-15 clause 4.2 warns that latch-up can damage a microcircuit and reduce its reliability even when protection prevents outright failure, so latch-up events need logging and the protected parts derating in the reliability analysis of D4.

### 8.4.5 A bought board with a radiation statement

Much of a CubeSat's electronics arrives as finished boards, and the project never sees a parts list for them. What the vendor offers on radiation is usually one line in a datasheet. Statements read for this series from current catalogue documents include "10 krad" for a power-system card and "24 krad" for a family of attitude-control units, each given as a single number for the whole board, with no test method, dose rate, bias condition, lot or pass criterion beside it.

A single figure of this kind says less than a part rating does. It does not say whether the board was irradiated as a whole or whether the number is the lowest rating among its parts. It does not say whether the dose rate was high enough to hide the low-dose-rate sensitivity of bipolar linear parts (§8.4.2). It gives no information on single events: a board that survives 24 krad(Si) of gamma dose may still latch up under protons, and the statement is silent on it. And it describes the lot that was tested, which may not be the lot delivered.

The project can still use the statement, with care about which requirement it is set against. The requirement that applies to a bought board is the local one: the dose at the board's location multiplied by the margin. At the onboard-computer location that is 5.8 krad(Si) (2.91 krad(Si) with an MRDM of 2, §6.6). Against it the two statements above give margins on the bare dose of 10/2.91 = 3.4 and 24/2.91 = 8.2, and both pass. The 20 krad(Si) level of X-4 is a different kind of number. It is the qualification level the project sets for parts it selects itself, where it controls the choice and can ask for test data, and it was chosen with enough margin to cover any location in the spacecraft. Applied to bought boards it would reject the first of the two, which the local analysis accepts. The RHA plan should therefore say which rule applies to which class of item: X-4 for parts the project selects, and the local dose with its margin for bought boards, with the location stated.

A weak statement is also a reason to ask the vendor for more, in the purchase order where possible. The useful questions are what was irradiated (board or parts), with what source and at what dose rate, under what bias, what was measured and what counted as failure, whether any proton or heavy-ion test was done and what happened, and whether the delivered lot is the tested one. Where the vendor has no single-event data and the board performs a function whose loss would end the mission, a board-level proton test at an open facility is the usual remedy; where the function can be power-cycled, the system-level protections of §8.4.4 carry the argument. The statement, its source document and revision, and the vendor's answers are filed in the board's evaluation dossier (D4, *Product Assurance and Reliability*, §11.4 and Appendix D).

*[Source: vendor datasheet statements as surveyed for the GenCube project, December 2026 (two examples; vendors not named here, and each figure to be confirmed against the datasheet in force); local requirement from §6.6; ECSS-Q-ST-60-15 Rev.1 for the terms]*

## 8.5 Worked example: EOSAT-1 solar-array end-of-life check

**Problem.** `subsystems/eps.yaml` degrades EOSAT-1's array by 2.75 per cent per year, a remaining factor of 0.9175 at the three-year design life. Compute the displacement-damage remaining factor of the AZUR 3G30A cells on the deployable wings, and decide whether the configured rate is conservative for radiation.

**Inputs.** Table 8.5 lists them.

**Table 8.5** — Inputs to the EOSAT-1 solar-array end-of-life worked example.

| Input | Value | Source |
|---|---|---|
| Cells | AZUR 3G30-Advanced CIC, 100 µm AR-coated coverglass | `subsystems/tcs.yaml`; AZUR-3G30 data sheet |
| Degradation data | Table 8.2 (Pmp at 1 MeV e⁻ fluences) | AZUR-3G30 |
| Coverglass areal density | 0.0223 g/cm² (100 µm, transported as NIST "Glass, Pyrex", 2.23 g/cm³) | [ASSUMPTION: borosilicate approximated by Pyrex] |
| Wing rear shielding | 0.625 g/cm² Al-equivalent (wing 1.07 kg over 0.143 m², less 0.123 g/cm² of CIC); sensitivity 0.15 g/cm² | `eps.yaml`, `tcs.yaml`, data sheet; [ASSUMPTION] |
| Spectra | AP-8 MIN, AE-8 MAX, ESP 95 % with geomagnetic transmission, 3 years (2.36 active years) | Chapter 6 |
| NIEL | GaAs, ECSS-E-HB-10-12 Tables 8 and 10 (worst case) | ECSS-E-HB-10-12 |
| Configured degradation | 2.75 %/yr; 0.9175 at 3 years | `eps.yaml` |

**Method.** (1) Transport each spectrum through the coverglass (front) and the substrate (rear) in semi-infinite slab geometry. (2) Integrate NIEL in GaAs over the residual spectra for each side and particle. (3) Convert the DDD to an equivalent 1 MeV electron fluence. (4) Read the remaining factor from the data sheet (Table 8.2). (5) Repeat for the bounding sensitivities.

**Results.** Table 8.6 collects them. Table 8.7 bounds the proton weighting, and Figure 8.3 shows the remaining factor against time.

**Table 8.6** — Displacement-damage results for the EOSAT-1 wings.

| Quantity | Value |
|---|---|
| DDD in GaAs, 3 years | 1.26 × 10⁸ MeV/g |
| Shares: trapped protons / solar protons / electrons | 14.6 % / 78.2 % / 7.2 % |
| Equivalent 1 MeV electron fluence | 5.26 × 10¹² cm⁻² |
| **Remaining factor, 3 years (data-sheet interpolation)** | **0.9961** |
| Remaining factor, 2 years | 0.9968 |
| Remaining factor, thin rear (0.15 g/cm²), 3 years | 0.9954 |
| Remaining factor, ESP 90 %, 3 years | 0.9970 |
| Configured (eps.yaml), 3 years / 2 years | 0.9175 / 0.945 |

**Table 8.7** — Sensitivity of the three-year remaining factor to the proton weighting used in the conversion to 1 MeV electron equivalence (bounding the departure of GaAs cells from linear NIEL scaling).

| Proton weight | 1 | 3 | 10 | 30 |
|---|---|---|---|---|
| Equivalent 1 MeV e⁻ fluence (cm⁻²) | 5.3 × 10¹² | 1.5 × 10¹³ | 4.9 × 10¹³ | 1.5 × 10¹⁴ |
| Remaining factor, 3 years | 0.996 | 0.989 | 0.964 | 0.951 |

*[Source: `analysis/ch08_ddd_solar.py`, NUMBERS_ch08 8-4 to 8-11]*

![Figure 8.3](figures/out/fig_d3_08_3_eol.png)

**Figure 8.3** — EOSAT-1 array remaining power factor against time from the displacement-damage-dose method with AZUR 3G30A data, for proton weights of 1, 10 and 30, against the linear 2.75 per cent per year of `eps.yaml`. The DDD curves scale the three-year fluence linearly with time for display.

*[Source: `analysis/ch08_ddd_solar.py`; `figures/scripts/fig_d3_08_3_eol.py`]*

**Sanity checks.** The front-side trapped-proton DDD at normal incidence only, 2.77 × 10⁷ MeV/g, exceeds the angle-averaged value of 1.52 × 10⁷ MeV/g, as it must, since oblique protons cross more glass. The solar protons dominate the DDD (78 per cent) for the same reason they dominate the high-energy fluence in Table 6.1: a polar orbit receives a quarter of the interplanetary solar flux. The equivalent fluence, about 5 × 10¹³ e/cm² over three years at a weighting of 10, sits where the data sheet shows a loss of a few per cent, so the result is consistent with the measured curve it was read from.

**Reading the result.** Radiation reduces EOSAT-1's array power by 0.4 per cent over three years with linear NIEL scaling and by 3.6 per cent if proton damage is weighted ten times higher. The configured 8.25 per cent over three years is more than twice the larger figure.

### 8.5.1 Design-review finding D3-DR-05: the array degradation rate is not a radiation number

**Finding.** The configured array degradation of 2.75 per cent per year (0.9175 at three years) exceeds the radiation-induced degradation computed for the AZUR 3G30A cells in EOSAT-1's orbit (0.9961 with linear NIEL, 0.964 with a proton weight of 10) by a factor of between 2.3 and 21 in power lost. The configuration records no basis for the value beyond "TJ GaAs in LEO".

**Analysis.** Section 8.5, NUMBERS_ch08 8-1 to 8-11. The radiation result depends most on the solar-proton confidence level and on the proton weighting; neither brings it near 2.75 per cent per year.

**Options.** Table 8.8 compares them.

**Table 8.8** — Options for closing finding D3-DR-05.

| Option | Effect | Comment |
|---|---|---|
| A. Keep 2.75 %/yr and document it as a total ageing allowance (radiation, UV darkening of coverglass adhesive, contamination, thermal cycling, micrometeoroid damage, interconnect failures) | No change to the power budget | Honest only if the other contributors are listed; S3 owns the breakdown |
| B. Replace it with a radiation term from this analysis plus explicit allowances for the other mechanisms | EOL power rises; margin visible | Needs S3's allowances and AZUR proton data |
| C. Request AZUR's proton degradation data (offered "on request" in the data sheet) and recompute with measured proton damage | Removes the proton-weight uncertainty | Recommended before CDR in any case |

**Recommendation.** Option A now, with the breakdown added to `eps.yaml`'s comment, and option C before the power budget is closed at CDR. Because the power budget already closes with margin at the configured rate (EOL orbit-average generation 45.1 W against a 28.8 W load at the worst β, `eps.yaml`), the finding carries no risk; it removes an unexplained number. The finding also closes EOSAT1_EXTENSIONS X-10: the coverglass is 100 µm, from the data sheet.

## 8.6 Verification

The displacement-damage results are verified by analysis, with three classes of check:

- **Inputs.** The NIEL values come from the open ECSS handbook tables, with the one misprint identified and corrected; the cell degradation data come from the manufacturer's current data sheet, whose fluence-to-parameter values were transcribed and turned into power ratios in the script.
- **Calculation.** The normal-incidence route bounds the angle-averaged DDD from above; the coverglass sensitivity is monotonic and reproduces the large effect expected for a soft trapped spectrum; the equivalent-fluence conversion is a single division by a tabulated constant that a reviewer can repeat by hand.
- **External benchmarks (to complete).** OMERE's solar-cell module, which implements both the JPL equivalent-fluence method and the NRL displacement-damage-dose method [OMERE], should be run for the same orbit, coverglass and cell, and reported in Appendix C; SPENVIS offers the same capability.

At part level, the CCD and any optocoupler are verified by proton test to the fluences of Table 8.3 multiplied by the TNID margin (1.2 per ECSS-Q-ST-60-15 5.2q, larger if the part is tested on a different lot), and the array by the manufacturer's qualification under ECSS-E-ST-20-08 plus the on-orbit trend of array current against the model, which O1 tracks as part of routine power trending.

## 8.7 Summary

Displacement damage comes from the small share of a particle's energy that moves atoms out of their lattice sites; the resulting defects shorten minority-carrier lifetimes and raise leakage, degrading solar cells, bipolar parts and optoelectronics. The NIEL hypothesis reduces any spectrum to a displacement damage dose in MeV/g, convertible to an equivalent fluence of 10 MeV protons or 1 MeV electrons, with the ECSS-E-HB-10-12 worst-case tables as the open data source and the hypothesis itself as the largest uncertainty.

EOSAT-1's AZUR 3G30A cells behind 100 µm of coverglass receive 1.26 × 10⁸ MeV/g in three years, 78 per cent from solar protons, equivalent to 5.26 × 10¹² 1 MeV electrons per cm². The data-sheet remaining factor is 0.996, or 0.964 with a tenfold proton weighting, against the configured 0.9175 (finding D3-DR-05); the configured rate must be read as a total ageing allowance and documented as such. The imager's CCD needs proton testing to a 10 MeV equivalent fluence of a few times 10⁹ cm⁻², depending on its shielding. Radiation hardness assurance per ECSS-Q-ST-60-15 turns all of Part II into a per-part process: assess the listed families, obtain acceptable test data, compute local levels by ray tracing, show margins of at least 1.2 on statistical tolerances, mitigate what fails, and report at PDR and CDR. A CubeSat using commercial parts adapts the process with larger margins on non-statistical data, flight-lot tests where margins are thin, and system-level single-event mitigation, and must say so in its RHA plan.

## Problems

**8.1** Compute the displacement damage dose in silicon and in gallium arsenide from 10¹¹ protons/cm² at 10 MeV, using the worst-case NIEL values of ECSS-E-HB-10-12. Express each as an equivalent 1 MeV electron fluence in the same material.

**8.2** Using the front-side DDD values of NUMBERS_ch08 8-15, plot DDD against coverglass thickness and find the thickness that halves the value at 100 µm. What does the shape of the curve say about the value of thicker coverglass for EOSAT-1?

**8.3** EOSAT-1's imager detector sits behind the equivalent of 5 mm of aluminium. Find its 10 MeV proton displacement-damage-equivalent fluence for the two-year active phase, and the test fluence needed with the ECSS-Q-ST-60-15 TNID margin of 1.2.

**8.4** Categorise five EOSAT-1 parts (a commercial SDRAM, a bipolar low-dropout regulator, a power MOSFET, an optocoupler and the CCD) for TID, TNID and SEE assessment under ECSS-Q-ST-60-15 Rev.1, and state the test method you would require for each assessment.

**8.5** Is the configured 2.75 per cent per year conservative for radiation at 513 km? Give the remaining factor at three years for proton weights of 1 and 10, and state what else the configured value could legitimately cover.

**8.6** Using the GaAs NIEL tables, how many 1 MeV electrons are equivalent in displacement damage to one 10 MeV proton? Why might the true ratio for a GaAs solar cell be larger?

**8.7** Compute the factor by which 100 µm of coverglass reduces the front-side trapped-proton DDD of an EOSAT-1 cell, and explain why the factor is so large.

**8.8** Draft the outline of an RHA plan for a CubeSat like EOSAT-1, naming for each section the ECSS-Q-ST-60-15 requirement or the chapter of this book it draws on, and stating where the CubeSat departs from the standard.

## Answers

**8.1** Si: 10¹¹ × 0.00962 = 9.62 × 10⁸ MeV/g; ÷ 3.21 × 10⁻⁵ = 3.0 × 10¹³ e/cm². GaAs: 10¹¹ × 0.00659 = 6.59 × 10⁸ MeV/g; ÷ 2.40 × 10⁻⁵ = 2.7 × 10¹³ e/cm².

**8.2** About 307 µm. The curve falls steeply at first and then slowly (1.14 × 10⁸ MeV/g at 100 µm, 5.8 × 10⁷ at 300 µm, 2.4 × 10⁷ at 1000 µm): the first 100 µm removes the soft trapped protons; further glass buys little against solar protons that already dominate.

**8.3** 1.94 × 10⁹ cm⁻² (2 years, 5 mm); test to at least 1.2 × 1.94 × 10⁹ = 2.3 × 10⁹ cm⁻² at 10 MeV equivalent (more if the lot differs or for the 3-year design life: 1.2 × 2.43 × 10⁹ = 2.9 × 10⁹).

**8.4** SDRAM: TID yes (ESCC 22900 / MIL-STD-883 TM 1019), TNID no, SEE yes (heavy ion and proton, ESCC 25100 / JESD57; SEL). LDO: TID yes at < 360 rad/h (ELDRS), TNID only above 2 × 10¹¹ p/cm² at 50 MeV eq (not triggered), SEE for SET. Power MOSFET: TID yes, TNID no, SEE for SEB/SEGR with voltage derating. Optocoupler: TID yes, TNID yes at any level (ESCC 22500 / TM 1017), SET. CCD: TID yes, TNID yes at any level (proton test), SEE as transient background.

**8.5** Yes. 0.996 (weight 1) and 0.964 (weight 10) against 0.9175. The configured value can cover UV darkening of adhesives and coverglass, contamination, thermal-cycling and interconnect failures, and micrometeoroid damage, if those are listed.

**8.6** 0.00659 / 2.40 × 10⁻⁵ = 275. The NIEL hypothesis is least certain between particle types: if electron damage in the cell grows faster than linearly with electron NIEL, matching on NIEL at 1 MeV underrates protons relative to electrons.

**8.7** 1.86 × 10⁹ / 1.52 × 10⁷ = 122. The trapped spectrum is soft (106 p cm⁻² s⁻¹ above 1 MeV against 25.1 above 10 MeV) and low-energy protons have high NIEL; 100 µm of glass stops protons below a few MeV.

**8.8** Outline: (1) scope and parts list; (2) mission radiation environment specification (Q-ST-60-15 5.1a; Appendix D); (3) local levels by ray tracing (5.1o, 5.2n–p; Chapters 6, 8); (4) part assessment against Tables 5-1 to 5-3 with data sources (Chapter 8 §8.4.2–8.4.3); (5) TID and TNID margins (5.1r, 5.2q; CubeSat departure: margin 2 on non-statistical data, X-4); (6) SEE analysis and mitigation (5.3; Chapter 7; departure: latch-up protection on commercial parts); (7) tests and RVTs (5.1g–h, 5.2h–i; departure: limited lot testing); (8) reviews and reports (4.5; PDR/CDR).
