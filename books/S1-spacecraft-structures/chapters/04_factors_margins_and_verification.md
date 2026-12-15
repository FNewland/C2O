# Chapter 4 — Factors of safety, margins and the verification logic

> **Recommended background.** Chapters 1 to 3 of this book; *Concurrent Spacecraft Design* (D1) Chapter 12 §12.1.6 (the margin of safety as first taught), Chapter 8 Table 8.4 (mass margins) and Chapter 14 (verification). Standards used: ECSS-E-ST-32-10C Rev.2 Corr.1 (structural factors of safety), ECSS-E-ST-10-03C Rev.1 (testing), GSFC-STD-7000B (GEVS) and NASA-STD-5001B with Change 3.

A limit load is the largest load the spacecraft is expected to see. Designing exactly to it would leave no room for anything the engineer does not know: the scatter of material strength, the error in the stress analysis, the difference between the model and the hardware, the chance that the environment is worse than predicted. Factors of safety cover those unknowns, and a margin of safety reports how much room is left after they are applied. The two ideas are simple. What makes them hard in practice is that different standards build the factors differently, apply them to different loads, and tie them to different assumptions about testing, so that the same bracket can show a comfortable margin under one standard and a negative one under another.

This chapter sets out the ECSS factor logic for spacecraft structures, compares it with GEVS and NASA-STD-5001B, defines the margin of safety and its reporting conventions for strength, stability, joints and stiffness, ties the factors to the verification approach and the test factors, and extends the idea of margin to mass properties. It closes with EOSAT-1's factor set, which every later chapter uses, and a design-review finding about EOSAT-1's mass margin.

> **Computed for the former module.** The EOSAT-1 results of this chapter were computed before 4 December 2026 with the former monopropellant module (1.15 kg dry and 0.400 kg of propellant at z = +52 mm, 0.77 kg unallocated, 12.40 kg wet). The iodine unit of Table 1.1 is 0.82 kg dry with 0.378 kg of iodine at the same position, 1.10 kg is unallocated and the wet mass is 12.378 kg. The results concerned are WE 4.3 (rail-end bearing, 12.40 kg), WE 4.4 with Table 4.4 (mass budget at CDR), the figures quoted in finding S1-DR-03, and the EOSAT-1 entries of Figure 4.3 that come from them. They have not been rerun for the iodine unit and are to be read as results for the former module (finding S1-DR-14, Appendix E).

## Learning objectives

By the end of this chapter, you will be able to:

1. Apply the ECSS-E-ST-32-10 factor chain (KQ, KP, KM, KLD, FOSY, FOSU) to a limit load for test-verified and analysis-only structure
2. Compare the ECSS chain with GEVS and NASA-STD-5001B and explain the differences in philosophy
3. Compute and report margins of safety for yield, ultimate, buckling, joint gapping and stiffness
4. Tie factors to the verification approach (qualification, acceptance, protoflight) and the test factors
5. Manage the structural mass budget and its margins through the phases

---

## 4.1 Loads, uncertainty and why factors exist

The uncertainties a factor of safety must cover fall into a few groups, and it helps to name them because the ECSS factors are built to cover them one by one.

- **Environment uncertainty.** The limit load is a statistical estimate from flight data and analysis, usually an envelope intended not to be exceeded with high probability. The real flight load could be larger.
- **Model uncertainty.** The loads inside the structure come from a model (a hand calculation or a finite element model) whose stiffness, mass distribution and boundary conditions differ from the hardware. Early in a project, before any test, this uncertainty is large; after a modal survey and correlation it is smaller.
- **Stress-analysis uncertainty.** Even with the right loads, the stress at a hole, fillet or joint is computed with approximations, and joints in particular carry loads in ways a simple model does not capture.
- **Material and manufacturing uncertainty.** Strength varies from one lot to another and with direction; dimensions vary within tolerance; processes such as bonding have their own scatter. Design allowables (Chapter 3, Section 3.6) cover the statistical scatter of the material; the factors cover the rest.
- **Consequence of failure.** A structure whose failure would endanger people (a pressure vessel on the ground, a crewed vehicle) is given larger factors than one whose failure loses only the mission.

The way factors are used depends on where they are applied and on how the design is verified. Factors are applied to loads (or to the stresses they cause), and the margin is reported against an allowable stress or load; the same factor applied at a different point in the chain gives a different design. A structure that will be tested can carry smaller factors, because the test exposes errors in the analysis; a structure verified by analysis alone needs larger ones.

---

## 4.2 The ECSS-E-ST-32-10 logic

### 4.2.1 Limit, design limit, design yield and design ultimate loads

ECSS-E-ST-32-10 builds the design loads in stages [ECSS-E-ST-32-10, Fig. 4-1 and Table 4-1]. Starting from the **limit load** LL (the maximum expected load, for EOSAT-1 the 10 g and 17 g of Chapter 2), it defines:

$$DLL = K_Q \, K_P \, K_M \, LL$$

$$DYL = FOSY \cdot K_{LD} \cdot DLL$$

$$DUL = FOSU \cdot K_{LD} \cdot DLL$$

The **design limit load** DLL carries the qualification test factor $K_Q$, a project factor $K_P$ and a model factor $K_M$. The **design yield load** DYL and **design ultimate load** DUL multiply the DLL by the factors of safety for yield and ultimate, FOSY and FOSU, and by a local design factor $K_{LD}$ where the stress is computed at a joint or discontinuity. For satellites, ECSS-E-ST-32-10 Table 4-1 writes the products as coefficients: $A = K_Q K_P K_M$ multiplies the limit load to give the DLL, $B = FOSY \cdot K_{LD}$ and $C = FOSU \cdot K_{LD}$ multiply the DLL [ECSS-E-ST-32-10, Table 4-1]. Margins are then checked by comparing the stress under DYL with the yield allowable and the stress under DUL with the ultimate allowable, and for stability by comparing DUL with the buckling load.

### 4.2.2 Test factors KQ and KA; project and model factors KP and KM

The qualification factor $K_Q$ is the ratio of the qualification test level to the limit level; ECSS-E-ST-32-10 sets $K_Q = 1.25$ and the acceptance factor $K_A = 1.0$ for satellites [ECSS-E-ST-32-10, Table 4-2]. Putting $K_Q$ inside the DLL means that the structure is designed to the qualification load, and then factored above it. The logic is that the structure must survive its own qualification test with the full factor of safety still in hand, so that the test does not damage the hardware that flies (for a protoflight model) or does not reveal a margin that analysis never had.

The standard applies $K_Q$ at system level only [ECSS-E-ST-32-10, clause 4.2.1d]. A spacecraft built of units that each carried their own $K_Q$ inside a system that carried another would compound the factor at every level of assembly and end up far heavier than necessary, while a unit tested at its own qualification level inside the spacecraft test is already covered by the system's $K_Q$.

The project factor $K_P$ is a programme choice that covers project-specific risks, such as a new launcher whose environment is uncertain; it is 1.0 unless the project decides otherwise, and EOSAT-1 uses 1.0. The model factor $K_M$ covers the uncertainty of the loads model; ECSS-E-ST-32-10 indicates a value of about 1.2 early in a project, falling to 1.0 when the model has been validated by test [ECSS-E-ST-32-10, clause 4.1.4.2].

### 4.2.3 Local design factor KLD for joints and discontinuities

The local design factor $K_{LD}$ covers stress concentrations and load-sharing uncertainties that a global model does not resolve: the load distribution among fasteners in a joint, the stress near an insert in a sandwich panel, the load path through a bonded fitting. ECSS-E-ST-32-10 gives factors for joints in its Table 4-4 and for buckling in Table 4-5, and requires $K_{LD}$ to be justified for each application [ECSS-E-ST-32-10, Tables 4-4 and 4-5]. Chapter 7 applies them to EOSAT-1's bolted joints and inserts. Where a detailed analysis or test resolves the local stress, $K_{LD}$ can be 1.0.

### 4.2.4 Analysis-only verification

When a structure is not tested, $K_Q$ remains in the DLL for a satellite (Coefficient A is $K_Q K_P K_M$ in every case of Table 4-1), and the factors of safety increase: for metallic structure verified by analysis alone, FOSY = 1.25 and FOSU = 2.0, against 1.1 and 1.25 for test-verified structure [ECSS-E-ST-32-10, Table 4-3].

> **Worked example 4.1 — The ECSS factor chain for EOSAT-1**
>
> **Inputs.** $K_Q = 1.25$, $K_A = 1.0$ [ECSS-E-ST-32-10, Table 4-2]; $K_P = 1.0$ (project choice); $K_M = 1.2$ at Phase B and 1.0 after test correlation [clause 4.1.4.2]; metallic FOSY 1.1 and FOSU 1.25 for test-verified structure, 1.25 and 2.0 for analysis-only [Table 4-3]; $K_{LD} = 1.0$ for a part away from joints. Limit load: the imager's 107.9 N axial (Worked example 1.1).
>
> **Method.** Multiply the coefficients of Table 4-1, then apply them to the limit load. The planned series tool `struct` (tool T3 of `tools/TOOL_MAP.md`) will carry this chain; until it is released, `analysis/ch04_factor_chain.py` computes it.
>
> **Result.** Table 4.1, and for the imager Figure 4.1.

**Table 4.1** — ECSS-E-ST-32-10 multipliers on limit load for EOSAT-1's metallic structure ($K_Q$ 1.25, $K_P$ 1.0, $K_{LD}$ 1.0).

| Case | $K_M$ | FOSY / FOSU | DLL / LL | DYL / LL | DUL / LL |
|---|---|---|---|---|---|
| Phase B, test-verified | 1.2 | 1.1 / 1.25 | 1.500 | 1.650 | 1.875 |
| After correlation, test-verified | 1.0 | 1.1 / 1.25 | 1.250 | 1.375 | 1.5625 |
| Analysis-only | 1.2 | 1.25 / 2.0 | 1.500 | 1.875 | 3.000 |

*[Source: ECSS-E-ST-32-10 Tables 4-1 to 4-3, clause 4.1.4.2; analysis/ch04_factor_chain.py; NUMBERS H6.1–H6.4]*

> For the imager, the Phase B chain gives DLL = 161.8 N, DYL = 178.0 N and DUL = 202.3 N on the 107.9 N axial limit load; analysis-only verification raises the DUL to 323.6 N. The qualification test level is $K_Q \times LL$ = 134.8 N.
>
> **Sanity check.** The products reproduce the baseline values of NUMBERS H6.2–H6.4, computed independently. In every case DYL > DLL > test level > LL, so the qualification test stays below the load at which yield is checked, as the logic of Section 4.2.2 requires.
>
> *[Source: analysis/ch04_factor_chain.py; NUMBERS_ch04 N4.1–N4.8]*

![Figure 4.1](figures/out/fig_s1_04_1_factor_ladder.png)

**Figure 4.1** — The ECSS factor chain as a load ladder for the imager's 10 g axial limit load (Phase B, test-verified), with the analysis-only ultimate load for comparison.

The ladder shows how much of the multiplier at Phase B comes from the model factor: of the 1.65 on yield, 1.2 is $K_M$, which disappears once the model is correlated with test. A structure sized at Phase B with $K_M = 1.2$ therefore gains margin at Phase D without any change of design, and the project can use that gain to absorb mass growth or late load increases. The reverse is also true: a project that sizes its structure with $K_M = 1.0$ from the start, on the hope that correlation will be good, has nothing in hand if the test shows the model was wrong.

---

## 4.3 GEVS and NASA-STD-5001B

The two NASA documents take a different route to a similar place. They apply the factors of safety directly to the limit load and keep the test factor out of the design load, as a separate requirement on the test.

GEVS sets, for metallic structure verified by test, a yield factor of 1.25 and an ultimate factor of 1.4 on limit load, and requires the protoflight structural test at 1.25 times limit load [GEVS, Tables 2.2-2 and 2.2-3]. For loads derived from random vibration analysis it sets higher factors on the 3σ peak loads, and for structure verified by analysis alone it requires factors of 2.0 on yield and 2.6 on ultimate [GEVS, Table 2.2-2 note 1]. NASA-STD-5001B gives the same yield and ultimate factors for metallic protoflight structure, 1.25 and 1.4, with a qualification test factor of 1.2 [NASA-STD-5001, Table 1].

> **Worked example 4.2 — One element under three standards**
>
> **Inputs.** A metallic element with a limit load of 100 N. ECSS chain of Table 4.1; GEVS 1.25/1.4 with test factor 1.25; NASA-STD-5001B 1.25/1.4 with test factor 1.2; D1's teaching factors 1.25/1.5 (D1 §12.1.6).
>
> **Method.** Compute the yield and ultimate design loads and the test load under each.
>
> **Result.** Table 4.2 and Figure 4.2.

**Table 4.2** — Design and test loads on a 100 N limit load under each standard (metallic, test-verified unless stated).

| Standard and case | Yield design load (N) | Ultimate design load (N) | Test load (N) | What the factor assumes |
|---|---|---|---|---|
| ECSS, Phase B ($K_M$ 1.2) | 165.0 | 187.5 | 125.0 | Test factor and model uncertainty inside the design load |
| ECSS, correlated ($K_M$ 1.0) | 137.5 | 156.25 | 125.0 | Model validated by test |
| GEVS protoflight | 125.0 | 140.0 | 125.0 | Factors on limit load; test at 1.25 × limit |
| NASA-STD-5001B protoflight | 125.0 | 140.0 | 120.0 | As GEVS, test factor 1.2 |
| D1 teaching values | 125.0 | 150.0 | — | Conservative round values for a first course |

*[Source: ECSS-E-ST-32-10; GEVS; NASA-STD-5001; D1 Chapter 12; analysis/ch04_factor_chain.py]*

> At Phase B the ECSS design loads exceed the GEVS loads by a factor of 1.32 at yield and 1.34 at ultimate. After correlation the ECSS yield load (137.5 N) is still 10 % above GEVS, and the ultimate (156.25 N) 12 % above. Under GEVS the protoflight test load (125 N) equals the yield design load, so a successful test demonstrates directly that the structure does not yield at the load it was designed for; under ECSS the test load is 0.76 of the Phase B yield design load.
>
> **Sanity check.** The ratio 1.32 equals $K_Q K_M \cdot FOSY / 1.25 = 1.25 \times 1.2 \times 1.1/1.25$, as it should.
>
> *[Source: analysis/ch04_factor_chain.py; NUMBERS_ch04 N4.9–N4.14]*

![Figure 4.2](figures/out/fig_s1_04_2_factor_compare.png)

**Figure 4.2** — Yield and ultimate multipliers on limit load under ECSS (Phase B, correlated, analysis-only), GEVS (protoflight, analysis-only), NASA-STD-5001B (protoflight) and the teaching values of D1.

The differences reflect philosophy more than conservatism. The ECSS chain places the test factor inside the design load and keeps an explicit model factor until the model is validated, so that every margin it reports is a margin over the qualification test and over the model's error. GEVS and NASA-STD-5001B apply smaller factors to the limit load and rely on the test at 1.25 (or 1.2) times limit to expose an inadequate design. Their yield factor of 1.25 equals the test factor, so the test is a direct proof of no yield at the test load. Analysis-only verification shows the reverse ordering at ultimate: GEVS's 2.6 is less than ECSS's 3.0 because the ECSS figure still carries $K_Q$ and $K_M$, while at yield GEVS's 2.0 exceeds ECSS's 1.875.

D1 used 1.25 on yield and 1.5 on ultimate as conservative teaching values for EOSat-3U, with a dynamic amplification factor where needed, and noted that the launcher or deployer document sets the binding values. Those values lie between the GEVS and ECSS Phase B figures. This book uses the ECSS chain for EOSAT-1 because the series follows ECSS terminology; a team flying under a NASA programme would use GEVS or NASA-STD-5001B, and the scripts accept either.

---

## 4.4 Margin of safety

### 4.4.1 Definitions and reporting conventions

The margin of safety compares an allowable with the factored applied quantity:

$$MoS = \frac{\sigma_{allow}}{FOS \cdot \sigma_{applied}} - 1$$

where $\sigma_{applied}$ is the stress under limit load and $FOS$ the full multiplier from limit to the relevant design load (for ECSS at Phase B, 1.65 for yield and 1.875 for ultimate on test-verified metallic structure). The same form applies with loads in place of stresses, for example a fastener's allowable tension against its factored applied tension. A margin of zero means the part just meets the requirement; a negative margin means it fails the requirement and must be redesigned, retested or accepted by waiver.

Conventions matter more than the formula, because a margin table is read by reviewers who did not do the analysis. A good margin report states, for each entry, the part and failure mode, the load case, the applied stress or load at limit, the factor used (and the standard and phase it comes from), the allowable and its source (typical, B-basis, A-basis, test), the margin, and the verification method. Margins are reported to two decimal places when they are small and to one decimal place when they are large; values far above any credible need, such as the rail-end margin below, are still reported as computed, because their size carries information (the part is not sized by that case), and a reviewer can see that nothing has been hidden. Figure 4.3 shows the template this book uses.

![Figure 4.3](figures/out/fig_s1_04_3_mos_template.png)

**Figure 4.3** — Margin-of-safety report template with EOSAT-1 entries from this and later chapters. A negative margin (stowed wing panel frequency against the 100 Hz goal) is reported, with the action that closes it.

> **Worked example 4.3 — Rail-end bearing margin**
>
> **Inputs.** Wet mass 12.40 kg (former module); axial limit load 10 g `[EXTENSION E-02]`; four rail ends of the CDS minimum 6.5 × 6.5 mm [CDS-14.1]; rail material 7075-T7351 `[EXTENSION E-09]` with typical yield 435 MPa and ultimate 505 MPa (Chapter 3, Table 3.1; typical values that have not been reduced to design allowables). Phase B chain: 1.65 on yield, 1.875 on ultimate.
>
> **Method.** Bearing stress at limit load $\sigma = F/(4A)$ with equal sharing between rail ends; margins by the formula above.
>
> **Result.** $F = 1\,216.0$ N, 304.0 N per rail end, $\sigma = 7.20$ MPa.
>
> $$MoS_y = \frac{435}{1.65 \times 7.20} - 1 = 35.6$$
>
> $$MoS_u = \frac{505}{1.875 \times 7.20} - 1 = 36.4$$
>
> After correlation ($K_M$ = 1.0) the margins become 43.0 and 43.9; for analysis-only verification they are 31.2 and 22.4. A zero yield margin at Phase B would correspond to a limit bearing stress of 263.6 MPa, 36.6 times the actual value.
>
> **Sanity check.** The baseline script computed the same stress (NUMBERS H6.7) and, with the typical 7075-T6 yield of 503 MPa, a margin of 41; with T7351's lower yield the margin falls in proportion, to 35.6. D1 §12.1.6 reached the same conclusion for a 3U rail: quasi-static rail stress never sizes a CubeSat. Unequal sharing between rail ends would not change the conclusion: if one end carried all the load, the stress would rise fourfold to 28.8 MPa and the yield margin would fall to 8.2.
>
> *[Source: analysis/ch04_factor_chain.py; NUMBERS_ch04 N4.15–N4.22]*

The large margin says nothing against the design. The rail sections are set by the CDS's minimum dimensions, by wear, by the stiffness needed for the frame's first mode and by the need to machine them accurately, and the quasi-static bearing stress plays no part in sizing them. A reviewer seeing a margin of 35.6 learns that this case can be closed and that attention belongs elsewhere: on the frame's stiffness (Chapter 5), the panels' frequencies (Chapter 6) and the joints under random vibration (Chapter 7).

### 4.4.2 Combined stresses and interaction equations

A part loaded in more than one way at once needs a combined check. For ductile metals at a point, an equivalent stress such as von Mises is computed from the stress components and compared with the yield allowable. For members carrying several load types, interaction equations combine the ratios of each applied load to its allowable. If $R_i$ is the ratio of a factored applied load of type $i$ to its allowable, a linear interaction $R_a + R_b \le 1$ applies where the effects add directly, such as axial and bending stress at the same fibre; the margin is

$$MoS = \frac{1}{R_a + R_b} - 1$$

A quadratic interaction $R_s^2 + R_t^2 \le 1$ applies where the effects combine less severely, as for some shear-plus-tension fastener checks; its margin is

$$MoS = \frac{1}{\sqrt{R_s^2 + R_t^2}} - 1$$

For example, $R_a = 0.35$ and $R_b = 0.40$ give a linear margin of 0.33, while $R_s = 0.5$ and $R_t = 0.6$ give a quadratic margin of 0.28. The form of the interaction comes from the standard or the test data for the failure mode, and NASA-STD-5020B and ECSS-E-HB-32-23 give the forms used for fasteners [NASA-STD-5020; ECSS-E-HB-32-23], which Chapter 7 applies.

Load cases must also be combined. EOSAT-1's quasi-static limit loads are applied as separate axial and lateral cases (Chapter 2); where a launcher guide specifies simultaneous factors, each combination is a separate load case and the margin is reported for the worst. Random vibration loads, being statistical, are not added algebraically to quasi-static loads unless a standard prescribes a rule for doing so, and ECSS-E-HB-32-26 discusses the options [ECSS-E-HB-32-26].

### 4.4.3 Buckling and joint margins

Stability failures need their own treatment because the theoretical buckling load of thin structures overestimates the real one, sometimes by a large factor, owing to imperfections. The analysis therefore applies a knock-down factor $\gamma$ to the theoretical buckling load, and the margin compares the knocked-down buckling load with the design ultimate load:

$$MoS_{buck} = \frac{\gamma \, P_{cr}}{DUL} - 1$$

ECSS-E-ST-32-10 Table 4-5 sets the factors for buckling, and NASA SP-8007 gives knock-down factors for thin cylinders [ECSS-E-ST-32-10; NASA-SP-8007]. Chapter 5 applies this to EOSAT-1's frame members and Problem 4 practises it.

Preloaded joints add failure modes that are not stresses at all: gapping (separation of the joint faces under external tension, which changes the load path and can lead to fatigue of the bolt) and slip (relative sliding under shear, which loosens the joint). Their margins compare the factored external load with the minimum preload after all losses, including the thermal loss of Chapter 3, Worked example 3.3. They are computed in Chapter 7.

### 4.4.4 Stiffness and frequency margins

Stiffness requirements have no factor of safety in the same sense. A minimum natural frequency constrains a property of the structure; no applied load is multiplied, and the uncertainty lies in the prediction of the frequency. The margin is reported as

$$MoS_f = \frac{f_{pred}}{f_{req}} - 1$$

and the uncertainty is handled by requiring the predicted frequency to exceed the requirement by a margin that reflects the maturity of the model. With a prediction uncertainty $u$ (a fraction), the predicted frequency must satisfy $f_{pred} \ge f_{req}/(1-u)$; with $u = 0.10$, a 40 Hz requirement needs a prediction of at least 44.4 Hz. After a test, the correlation criteria of ECSS-E-ST-32-11 apply: for the fundamental modes, frequency differences below 3 % and modal assurance criteria above 0.9 [ECSS-E-ST-32-11, Table 5-3]. Chapter 14 uses them.

For EOSAT-1, the unsupported stowed wing panel of NUMBERS H4.5 has a predicted first mode of 47.6 Hz. Its margin against the launcher's 40 Hz is +19 %, positive, but against the 100 Hz stowed-wing requirement of E-07 it is −52 %, which Figure 4.3 reports as a negative margin with the design action (hold-down points, Chapter 6) that will close it.

---

## 4.5 Verification approach and model philosophy

Factors of safety and test factors form one system with the verification approach, and the system has to be chosen as a whole. Table 4.3 sets out how each combination of model and test uses the factors.

**Table 4.3** — Factors and test levels by verification approach (ECSS terms; values for EOSAT-1's metallic structure).

| Approach | Structural test | Test level (static and sine) | Random test | Design factors |
|---|---|---|---|---|
| Qualification model (QM) | On the QM | $K_Q \times$ LL = 1.25 LL | Qualification: MPE + 3 dB, qualification duration | DLL with $K_Q$; FOSY 1.1, FOSU 1.25 |
| Flight model after QM | Acceptance on the FM | $K_A \times$ LL = 1.0 LL | MPE, acceptance duration | As above (designed once) |
| Protoflight model (EOSAT-1) | On the flight unit | $K_Q \times$ LL | MPE + 3 dB, 1 min per axis | As QM |
| Analysis only | None | — | — | FOSY 1.25, FOSU 2.0 (with $K_Q$, $K_M$ in DLL) |

*[Source: ECSS-E-ST-32-10 Tables 4-2 and 4-3; ECSS-E-ST-10-03 Table 6-6]*

ECSS-E-ST-10-03 sets, for a protoflight space segment element, static and sine-burst tests at $K_Q$ times the limit load, random vibration at the maximum predicted environment plus 3 dB for 1 minute per axis, sine at $K_Q$ times limit with a sweep of 4 octaves per minute over 5–100 Hz, and shock by actuation of the spacecraft's own devices without margin [ECSS-E-ST-10-03, Table 6-6]. A dispensed CubeSat typically runs only the random test and signature surveys (Chapter 2), and the quasi-static loads are then covered by analysis with the test-verified factors, on the argument that the random test exercises the primary structure at levels above its quasi-static design loads. That argument must be checked for each spacecraft, because the random test loads the structure dynamically, with a distribution of loads that differs from a static load; Chapter 13 makes the check for EOSAT-1 by comparing the random test's interface forces with the quasi-static design loads.

If a structure meant for test turns out not to be testable (a deployable too delicate for the shaker, a part added after the test), the analysis-only factors apply to it. A team that knows early that a part will not be tested should design it with the analysis-only factors from the start; a margin computed with the test-verified factors on a part that was never tested overstates the margin, because the test that justified the smaller factors never happened.

---

## 4.6 Mass properties and their margins

Mass, centre of gravity and inertia are structural requirements with their own margins. Mass margins follow a two-level policy, which D1 sets out in its Table 8.4 and this series uses throughout. Each equipment item carries a maturity margin according to how well its mass is known (5 % for an off-the-shelf flown item, 10 % for one with minor modification, 20 % for a new design), giving the maximum expected value (MEV); the project carries a system margin on the summed MEV that falls with phase (20 % at Phase A, 10 % at PDR, 5 % at CDR, 0 % in Phase D with measured masses). The predicted mass with both margins must stay within the allocation, which for EOSAT-1 is the dispenser limit.

Centre-of-gravity margins are handled by computing the CG with the MEV masses at their worst-case positions within tolerance, and checking it against the box (Chapter 1, STR-03). Inertia margins matter to the attitude system (S4, *Attitude Determination and Control*) and are reported with the stowed and deployed configurations (Chapter 12).

> **Worked example 4.4 — EOSAT-1 mass budget at CDR**
>
> **Inputs.** Current best estimates (CBE) from the `tcs.yaml` nodes (structure 3.20 kg, body panels 1.49 kg, wings 2.14 kg, imager 1.10 kg, propulsion module dry 1.15 kg (the former module; the iodine unit is 0.82 kg dry by estimate), AOCS 0.90 kg, battery 0.60 kg, OBC 0.35 kg, TT&C 0.30 kg; sum 11.23 kg). Maturity margins per D1 Table 8.4, with the classification an assumption of this example: structure 20 % (new design), body panels and propulsion module 10 % (modified), all others 5 % (off the shelf). System margin 5 % (CDR). Configured dry mass 12.0 kg; propellant 0.400 kg (former module; 0.378 kg of iodine now); allocation 16.0 kg wet (EXOpod Nova 6UXL).
>
> **Method.** MEV = CBE × (1 + maturity margin) per item; predicted dry mass = ΣMEV × 1.05; compare with the configured dry mass and the allocation.
>
> **Result.** Table 4.4.

**Table 4.4** — EOSAT-1 mass budget at CDR with D1 Table 8.4 margins, computed for the former module (S1-DR-14).

| Item | CBE (kg) | Maturity margin | MEV (kg) |
|---|---|---|---|
| Structure (frame, decks, harness, fasteners) | 3.20 | 20 % | 3.840 |
| Body panels | 1.49 | 10 % | 1.639 |
| Solar wings (two) | 2.14 | 5 % | 2.247 |
| Imager | 1.10 | 5 % | 1.155 |
| Propulsion module (dry, former module) | 1.15 | 10 % | 1.265 |
| AOCS suite | 0.90 | 5 % | 0.945 |
| Battery | 0.60 | 5 % | 0.630 |
| OBC stack | 0.35 | 5 % | 0.367 |
| TT&C | 0.30 | 5 % | 0.315 |
| **Sum** | **11.23** | | **12.404** |
| System margin (5 %) | | | 0.620 |
| **Predicted dry mass** | | | **13.024** |
| Propellant (former module) | | | 0.400 |
| **Predicted wet mass** | | | **13.424** |

*[Source: `tcs.yaml`, `prop.yaml`; D1 Table 8.4; analysis/ch04_factor_chain.py; NUMBERS_ch04 N4.23–N4.33]*

> The equipment margins total 1.174 kg and the system margin 0.620 kg, so the margins policy asks for 1.794 kg above the CBE. The configured dry mass of 12.0 kg holds only 0.77 kg above the CBE (the unallocated mass of Chapter 1), so the predicted dry mass with margins, 13.024 kg, exceeds the configured dry mass by 1.024 kg. Against the dispenser allocation, the predicted wet mass of 13.424 kg leaves a margin of 16.1 %, and against the Nova 6U limit (14.0 kg) only 4.1 %. If the imager is at its datasheet mass of 1.26 kg (S1-DR-10), the predicted wet mass becomes 13.600 kg and the margin to the 6UXL allocation 15.0 %.
>
> **Sanity check.** Adding the MEVs by hand gives 12.404 kg; 12.404 × 1.05 = 13.024 kg. The unallocated 0.77 kg covers 43 % of the 1.794 kg the policy requires.
>
> *[Source: analysis/ch04_factor_chain.py]*

The example exposes a mass-accounting problem that the configuration alone does not show. The configured 12.0 kg is a single number with no stated basis: if it is a CBE, the 0.77 kg is unexplained mass; if it is an allocation with margin, it holds less than half the margin a CDR project should carry. The dispenser allocation saves the design, because the 6UXL slot leaves room, but the configured mass is what the simulator, the propulsion budget (S5, *Orbit Determination, Control and Propulsion*) and the power and thermal models all use.

This is recorded as design-review finding **S1-DR-03** (register in Appendix E): *EOSAT-1's configured dry mass (12.0 kg) holds 0.77 kg above the summed thermal-node masses, against 1.794 kg of margin required at CDR by the series mass policy (D1 Table 8.4); the predicted dry mass with margins is 13.024 kg and the predicted wet mass 13.424 kg, 16.1 % below the 16.0 kg dispenser allocation. Options: (a) state in the configuration that 12.0 kg is the CBE plus 0.77 kg unallocated, and carry the margins against the 15.6 kg dry allocation (16.0 kg less propellant), with no change to any simulated value; (b) raise the configured dry mass to the predicted 13.0 kg, which reduces the propulsion module's velocity change and changes the inertia, power and thermal models across volumes; (c) reduce the CBE by design (the 20 % maturity margin on the structure node is the largest single item, 0.640 kg) or by measuring masses earlier. Recommended: (a), with the editor deciding whether the series baseline should state the margin policy against the dispenser allocation.* The finding joins the series baseline's existing "unallocated mass" item and finding S1-DR-10 on the imager mass.

---

## 4.7 EOSAT-1's factor set

Table 4.5 is the factor set used in every later chapter. It belongs with the environment specification of Chapter 2 (Table 2.2) in EOSAT-1's loads specification.

**Table 4.5** — EOSAT-1 structural factor set (ECSS-E-ST-32-10C Rev.2 Corr.1).

| Item | Value | Notes |
|---|---|---|
| Qualification factor $K_Q$ | 1.25 | Applied at system level only |
| Acceptance factor $K_A$ | 1.0 | Not used (protoflight) |
| Project factor $K_P$ | 1.0 | No project-specific uplift |
| Model factor $K_M$ | 1.2 until test correlation; 1.0 after | Chapter 14 records the change |
| FOSY / FOSU, metallic, test-verified | 1.1 / 1.25 | Primary and secondary structure, tested in the protoflight random test |
| FOSY / FOSU, metallic, analysis-only | 1.25 / 2.0 | Any part not exercised by test |
| Local design factor $K_{LD}$ | 1.0 away from joints; per Table 4-4 at joints and inserts | Chapter 7 |
| Buckling | Table 4-5 factors with knock-down factors | Chapter 5 |
| Multipliers on limit load (Phase B, test-verified) | 1.65 yield; 1.875 ultimate | Table 4.1 |
| Frequency requirements | 40 Hz (launcher), 100 Hz goal (stowed spacecraft), 100 Hz (stowed wing), 1 Hz (deployed wing) | E-07; margins as in Section 4.4.4 |
| Random-vibration response | $Q = 10$; 3σ peaks | E-12; Chapter 9 |
| Mass margins | D1 Table 8.4 against the 16.0 kg allocation | S1-DR-03 |

*[Source: ECSS-E-ST-32-10; EOSAT1_EXTENSIONS.md E-07, E-12; NUMBERS H6; this chapter]*

---

## 4.8 Verification statement for this chapter

The factor values are verified by review of design against the clauses and tables of ECSS-E-ST-32-10 named in Table 4.5, at SRR when the loads specification is frozen and again at CDR. The multipliers are verified by analysis, by recomputing them in `analysis/ch04_factor_chain.py` and checking them against the independently computed baseline values (NUMBERS H6). The model factor's reduction to 1.0 is verified by test, through the correlation criteria of ECSS-E-ST-32-11 applied in Chapter 14. The mass budget is verified by analysis until Phase D and by weighing the protoflight model before shipment (STR-01). Finding S1-DR-03 is closed by an editor's ruling on the basis of the configured mass.

---

## Summary

Factors of safety cover the uncertainties of environment, model, stress analysis, material and manufacture. ECSS-E-ST-32-10 builds them in stages: a design limit load $DLL = K_Q K_P K_M LL$ that contains the qualification test factor and the model factor, then design yield and ultimate loads with FOSY and FOSU and a local design factor at joints. For EOSAT-1's test-verified metallic structure at Phase B the multipliers on limit load are 1.65 (yield) and 1.875 (ultimate), falling to 1.375 and 1.5625 after correlation; analysis-only verification raises them to 1.875 and 3.0. GEVS and NASA-STD-5001B apply 1.25 and 1.4 directly to limit load and treat the test factor (1.25 or 1.2) as a test requirement; at Phase B the ECSS loads are 1.32 times the GEVS loads at yield.

The margin of safety compares an allowable with the factored applied stress; it is reported with the load case, factor, allowable and method, and large values are reported as computed because they show which cases do not size the part. EOSAT-1's rail ends have a yield margin of 35.6 at Phase B. Buckling margins use knocked-down critical loads, joint margins use the minimum preload, and frequency margins compare the predicted frequency with the requirement, allowing for prediction uncertainty. Mass margins follow D1 Table 8.4: at CDR, EOSAT-1's predicted dry mass with margins is 13.024 kg against a configured 12.0 kg, which is recorded as S1-DR-03; the 16.0 kg dispenser allocation still leaves a 16.1 % margin.

---

## Problems

1. **Bonded insert.** An insert in a sandwich panel carries a limit pull-out load of 400 N. With $K_Q$ 1.25, $K_P$ 1.0, $K_M$ 1.2 and $K_{LD}$ 1.2, compute the DLL, DYL and DUL for test-verified structure (FOSY 1.1, FOSU 1.25) and for analysis-only structure (FOSY 1.25, FOSU 2.0). For teaching, treat the insert with the metallic factors.
   *Answer: DLL 600 N; test-verified DYL 792 N, DUL 900 N; analysis-only DYL 900 N, DUL 1 440 N.*

2. **$K_Q$ at system level.** Why does ECSS apply $K_Q$ only at system level? What would happen to the mass and the test logic of a spacecraft if every unit and subsystem applied its own $K_Q$ as well?
   *Answer guide: the qualification test of the system already loads each unit at qualification level; compounding factors at each level of assembly would multiply design loads (for example 1.25³ ≈ 1.95 over three levels) without covering any additional uncertainty.*

3. **Analysis-only bracket.** Compare the ECSS analysis-only multipliers (with $K_M$ 1.2) and the GEVS analysis-only factors for a metallic bracket. Which is more conservative at yield, and which at ultimate?
   *Answer: ECSS 1.875 yield, 3.0 ultimate; GEVS 2.0 yield, 2.6 ultimate. GEVS is more conservative at yield, ECSS at ultimate.*

4. **Buckling.** A strut has a limit compressive load of 1 kN. With a knock-down factor of 0.65 and FOSU 1.25, what theoretical buckling load is required (a) with the factor applied directly to the limit load, (b) with the full ECSS Phase B chain ($K_Q$ 1.25, $K_M$ 1.2)?
   *Answer: (a) 1.923 kN; (b) 2.885 kN.*

5. **Margin table.** Write a margin table, in the format of Figure 4.3, for three elements of EOSAT-1 (rail end, imager bracket fasteners, propulsion module mounting) with two load cases each (10 g axial, 17 g lateral). Use the Phase B multipliers and state every allowable's source; where you do not yet have an allowable, write TBD and the chapter that will provide it.
   *Answer guide: rail end MoS_y 35.6 for axial; lateral bearing on rail faces requires the contact model of Chapter 5; fastener allowables from Chapter 7.*

6. **Imager mass.** With the imager at its datasheet mass (S1-DR-10), recompute EOSAT-1's wet mass and its margin to the 6UXL limit, without and with the D1 Table 8.4 margins at CDR.
   *Answer: 12.56 kg and 21.5 % without margins (22.5 % in the baseline); with margins, predicted wet 13.600 kg and 15.0 %.*

7. **Frequency margin.** Explain why a stiffness requirement has no factor of safety in the sense of Section 4.2. State the stowed wing panel's frequency margin against 40 Hz and 100 Hz, and the minimum predicted frequency that would satisfy a 40 Hz requirement with a 10 % prediction uncertainty.
   *Answer: it constrains a property of the structure and multiplies no applied load; the uncertainty is in the prediction. +19 % against 40 Hz, −52 % against 100 Hz; 44.4 Hz.*

8. **Interaction.** A fitting has ratios of factored applied load to allowable of 0.35 in axial load and 0.40 in bending at the same section, and its fasteners have ratios of 0.5 in shear and 0.6 in tension. Compute the margins with a linear interaction for the fitting and a quadratic interaction for the fasteners. What would justify each form?
   *Answer: 0.33 and 0.28; linear where stresses add at the same fibre; quadratic where test data for the fastener's combined loading support it (Chapter 7).*

---

## References

1. ECSS, *Space engineering — Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 1 August 2019. [ECSS-E-ST-32-10]
2. ECSS, *Space engineering — Structural general requirements*, ECSS-E-ST-32C Rev.1, 15 November 2008. [ECSS-E-ST-32]
3. ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. [ECSS-E-ST-10-03]
4. ECSS, *Space engineering — Modal survey assessment*, ECSS-E-ST-32-11C, 31 July 2008. [ECSS-E-ST-32-11]
5. ECSS, *Space engineering — Buckling of structures*, ECSS-E-HB-32-24A, 24 March 2010. [ECSS-E-HB-32-24]
6. ECSS, *Space engineering — Threaded fasteners handbook*, ECSS-E-HB-32-23A Rev.1, 6 February 2023. [ECSS-E-HB-32-23]
7. ECSS, *Space engineering — Spacecraft mechanical loads analysis handbook*, ECSS-E-HB-32-26A, 19 February 2013. [ECSS-E-HB-32-26]
8. NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS)*, GSFC-STD-7000B, 28 April 2021. [GEVS]
9. NASA, *Structural Design and Test Factors of Safety for Spaceflight Hardware*, NASA-STD-5001B w/Change 3, 2014/2022. [NASA-STD-5001]
10. NASA, *Requirements for Threaded Fastening Systems in Spaceflight Hardware*, NASA-STD-5020B, 6 August 2021. [NASA-STD-5020]
11. V. I. Weingarten, P. Seide and J. P. Peterson, *Buckling of Thin-Walled Circular Cylinders*, NASA SP-8007, revised August 1968. [NASA-SP-8007]
12. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 9 February 2022. [CDS-14.1]
13. F. Newland, *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), Chapters 8, 12 and 14. [D1]
