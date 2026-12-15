# Chapter 11 — Radiation Hardness Assurance

> **Recommended background.** Chapters 9 and 10 (parts policy, declared components list, derating and worst-case analysis). The radiation environment itself belongs to D3, *The Space Environment and Its Effects*, which owns the EOSAT-1 dose–depth curve and the single-event environment; this chapter uses what D3 provides and states where it must still wait for it. S6, *Onboard Computers and FPGAs*, designs the error detection and correction and the watchdog that this chapter treats as radiation mitigations.

Radiation hardness assurance (RHA) is the part of product assurance that shows every EEE part will keep working in the mission's radiation environment for the mission's duration, with margin. It joins three bodies of knowledge that usually sit with different people: the environment (how many particles, of what energy, behind how much shielding), the part (how a given technology responds to dose and to single ions), and the circuit (what a drift or an upset does to the function). ECSS-Q-ST-60-15C Rev.1 sets out the process for EEE components [ECSS-Q-ST-60-15C-R1], and ECSS-E-ST-10-12C sets out the calculation methods and the margin policy [ECSS-E-ST-10-12C]. This chapter teaches the process on EOSAT-1, a three-year mission at 513 km in a sun-synchronous orbit. The worked examples bracket the total ionising dose with published values and the SpaceCDF screening model, compute radiation design margins for the parts named in Chapter 9, and analyse three single-event mitigations: latch-up protection, memory scrubbing and the watchdog. They produce three design-review findings.

## Learning outcomes

By the end of this chapter you will be able to:

1. Describe total ionising dose, displacement damage and single-event effects, and the part technologies sensitive to each.
2. Follow the RHA process of ECSS-Q-ST-60-15C Rev.1: environment, shielding, part data, radiation design margin.
3. Compute a radiation design margin from a dose–depth estimate and a part's test data.
4. Specify single-event latch-up protection and memory scrubbing, and estimate an uncorrectable error rate.
5. Decide a test or analysis route for a commercial part with no radiation data.

---

## 11.1 Effects and mechanisms

Space radiation affects electronics through total dose, displacement damage and single events, and each needs its own analysis.

**Total ionising dose (TID)** is the energy deposited by ionisation per unit mass of material, quoted for electronics in rad(Si) or gray (1 Gy = 100 rad). Charged particles passing through a device create electron–hole pairs in its oxides; some of the holes are trapped, and the trapped charge and the interface states it creates shift transistor threshold voltages, increase leakage currents and reduce gain. The effect accumulates over the mission and degrades parametric performance until the part fails its specification or stops working. CMOS devices are sensitive through their gate and isolation oxides; bipolar devices through the oxides over their junctions, and some bipolar technologies degrade more at the low dose rates of space than at the high rates of a ground test, which is why ECSS-Q-ST-60-15C Rev.1 requires devices containing bipolar transistors to be tested at less than 360 rad/h [ECSS-Q-ST-60-15C-R1].

**Total non-ionising dose (TNID)**, also called displacement damage, is the fraction of the particle energy that knocks atoms out of their lattice sites. The defects shorten minority-carrier lifetime, which matters for devices that depend on it: solar cells, optocouplers, photodiodes, image sensors and bipolar transistors. The standard lists the device types for which TNID must be assessed, and for many of them only above a fluence threshold expressed as equivalent 50 MeV protons [ECSS-Q-ST-60-15C-R1].

**Single-event effects (SEE)** are caused by one particle, a heavy ion from galactic cosmic rays or a solar event, or a proton through a nuclear reaction in the silicon. The charge it deposits along its track can flip a memory bit (single-event upset, SEU, or several bits, a multiple-cell upset), produce a transient pulse in an analogue or logic circuit (SET), put a complex device into a state that only a reset clears (single-event functional interrupt, SEFI), or trigger a destructive mechanism: latch-up of a parasitic thyristor in CMOS (SEL), burnout of a power transistor (SEB) or rupture of a gate oxide (SEGR). The measure of a particle's ability to deposit charge is its linear energy transfer (LET), in MeV·cm²/mg, and the measure of a device's sensitivity is its cross-section as a function of LET, from a threshold LET to a saturation cross-section.

The three effects scale differently with shielding. TID from trapped electrons and low-energy protons falls steeply with the first few millimetres of aluminium; galactic cosmic rays, which cause most heavy-ion SEE, are barely affected by any shielding a CubeSat can carry. Shielding can therefore solve a dose problem and leave a single-event problem untouched, and the RHA process keeps the two analyses separate.

## 11.2 The RHA process

ECSS-Q-ST-60-15C Rev.1 organises RHA as a sequence of activities across the project phases, with the results collected in an equipment radiation analysis report defined by a document requirements definition in its annexes [ECSS-Q-ST-60-15C-R1]. Figure 11.1 summarises the decision flow for one part.

![Figure 11.1](figures/out/fig_d4_11_1_rha_flow.png)

**Figure 11.1** — RHA decision flow for one EEE part, following ECSS-Q-ST-60-15C Rev.1.

*[Source: ECSS-Q-ST-60-15C-R1 clauses 5.1 and 5.3. Figure drawn for this book.]*

### 11.2.1 Environment and shielding

The environment is specified by the project from ECSS-E-ST-10-04 models and documented in a mission radiation environment specification; for EOSAT-1 that work belongs to D3. What reaches a part depends on the material around it. The standard requires the component received dose (TIDL) to be calculated by three-dimensional Monte Carlo or ray-tracing analysis in conformance with ECSS-E-ST-10-12 [ECSS-Q-ST-60-15C-R1]. The dose–depth curve, computed for a solid or shell sphere of aluminium, is used with a sector or ray-tracing analysis of the actual spacecraft geometry: the sphere around the part is divided into at least 2000 equal solid-angle sectors, or the faces of a box around it are meshed with more than 400 cells each and at least 20 rays per cell, and the shielding thickness along each direction is used to look up the dose. In early phases, before a geometry model exists, a single equivalent shielding thickness is used instead, and it is then a design requirement that the later sector analysis must confirm.

The EOSAT-1 series baseline takes 2.5 mm aluminium-equivalent as the minimum shielding around the avionics, with sensitivity cases at 1, 2.5 and 4 mm (series baseline register, `books/kit/EOSAT1_SERIES_BASELINE.md`). This replaces the 2 mm placeholder that the D4 planning pass proposed (EXTENSION X9); the baseline value overrides it, and this chapter uses 2.5 mm throughout.

A quick check of whether 2.5 mm is plausible comes from the thermal model, which lists the mass and area of each face panel (`tcs.yaml: network.nodes` and `network.surfaces`). The +X face panel has 0.42 kg over 0.0827 m², an areal density of 0.508 g/cm², which is 1.88 mm of aluminium at 2.70 g/cm³. The ±Y and +Z panels give 1.92 mm and 1.97 mm, and the −Z radiator face 2.46 mm (`analysis/ch11_rha.py`). The 2.5 mm baseline corresponds to 0.675 g/cm². The panels alone, which include cells and coatings, supply three-quarters or more of the baseline; the rest must come from the unit enclosures, boards and neighbouring equipment, which is what the sector analysis will count. The check supports the baseline and shows that it is not met by the structure alone.

### 11.2.2 Part data and testing

For TID, the standard requires test data that come from tests to ESCC 22900, MIL-STD-883 method 1019 or MIL-STD-750 method 1019; that test bipolar-containing devices at less than 360 rad/h; that use parts made with technology identical to the flight parts (same process, same diffusion mask, same wafer fabrication facility); and that use bias conditions as severe as the application [ECSS-Q-ST-60-15C-R1]. If acceptable data do not exist, the part is tested. The component tolerance (TIDS) is the dose at which the one-sided tolerance limit, at a probability of survival of at least 90 % with at least 90 % confidence, reaches the part's parametric or functional limits. The limits are those of the detail specification or data sheet, or the largest drift the equipment can accept at the end of its radiation design lifetime. Parts that show "rebound" (degradation that continues for weeks after irradiation) are not used without data justifying them. Acceptable data must be available by the critical design review for equipment of heritage categories C and D.

For SEE, the analysis needed depends on the threshold LET of the device in silicon (Table 5-6 of the standard): above 60 MeV·cm²/mg no analysis is required, because such parts are considered immune in the space environment; between 15 and 60, the heavy-ion environment must be assessed; below 15, protons must be assessed as well, since they can cause SEE through nuclear reactions, and for CMOS at 65 nm and below with a threshold under 1 MeV·cm²/mg, even through direct ionisation [ECSS-Q-ST-60-15C-R1].

### 11.2.3 Radiation design margin

The radiation design margin is the ratio of tolerance to received dose:

$$\mathrm{RDM} = \frac{\mathrm{TIDS}}{\mathrm{TIDL}}$$

and the same ratio of TNIDS to TNIDL for displacement damage [ECSS-Q-ST-60-15C-R1]. ECSS-E-ST-10-12C explains why a margin is needed: the environment models carry uncertainties, the environment can be enhanced stochastically above its average, the shielding calculation has systematic and statistical errors, radiation tests carry systematic errors, and test parts are not identical to flight parts [ECSS-E-ST-10-12C]. It leaves the minimum margin to the customer, to be chosen with the criticality of the part and the type of mission in mind.

ECSS-Q-ST-60-15C Rev.1 fixes the minimum margin for TID and TNID at 1.2 and states that it covers only part-related uncertainties (sample-to-sample variation and test uncertainty), with environmental uncertainties included in the environment specification. Below 1.2 the design must be mitigated. A second threshold governs lot control: if the flight lot differs from the tested lot, a radiation verification test (RVT) on the flight lot is required for every optoelectronic part and for every other part whose RDM is below 2 [ECSS-Q-ST-60-15C-R1]. The two numbers, 1.2 and 2, divide parts into three groups: those that need design action, those that need lot testing, and those that need only their existing data. For any part whose performance degrades under dose, a WCA of the function at end of life is required (Chapter 10).

### 11.2.4 Worked example (a): the EOSAT-1 dose bracket

When this example was first worked, D3 had not yet run its dose–depth calculation for the EOSAT-1 orbit. An RHA often starts in that position, because parts selection cannot wait for the environment analysis, so the example brackets the three-year dose from the sources available and shows how much the conclusions depend on the bracket. D3 has since computed the dose, and §11.2.6 restates the margins on its values; the bracket is kept as the method for a project that does not yet have its dose curve.

**Inputs.**
- Orbit 513 km, 97.39° inclination (`orbit.yaml`); design life 3.0 years (`eps.yaml`).
- The SpaceCDF Phase A screening model, `spacecdf_common.physics.radiation.estimate_radiation`, which fits a trapped-particle dose behind 1 mm aluminium to altitude, scales it up with inclination above 50°, and attenuates it as the inverse of the shielding thickness. Its own documentation describes it as a design-point estimate for parts selection and not a replacement for an environment code.
- ALENA2022, Table 3: a polar orbit at 500 km and 89° accumulates 333 rad(Si) per year behind 5 mm of aluminium (208 rad from trapped particles, 120 rad from solar particle events, 5 rad from cosmic rays), computed with SPENVIS and SHIELDOSE-2 [ALENA2022]. The same report notes that TID values differ by more than 10:1 between 2 mm and 5 mm of shielding.
- STEINER2025: a circular orbit at 800 km and 98° accumulates 5.57 krad(Si) per year behind 2.54 mm (100 mil) of aluminium, computed for a solid aluminium sphere at 95 % confidence and solar maximum [STEINER2025]. EOSAT-1 flies 287 km lower, where the trapped-proton flux is smaller, so this value is an upper bound for EOSAT-1 at 2.5 mm.

**Method.** Scale each published annual dose to 3.0 years; evaluate the screening model at the baseline thickness and the sensitivity thicknesses; compare.

**Result.** The upper bound at 2.5 mm is 5.57 × 3.0 = 16.71 krad(Si). The screening model gives 4.52 krad(Si) per year at 1 mm, 1.81 at 2.5 mm and 1.13 at 4 mm, so 13.6, 5.4 and 3.4 krad(Si) over the mission. At 5 mm it gives 0.90 krad(Si) per year, 2.7 times the ALENA2022 value of 0.333 krad(Si) per year for a similar orbit, so the model is conservative by roughly that factor where the published value exists. The ALENA2022 point scaled to the mission is 1.0 krad(Si) behind 5 mm. Figure 11.2 shows the bracket.

![Figure 11.2](figures/out/fig_d4_11_2_dose_depth.png)

**Figure 11.2** — Three-year dose against aluminium shielding for EOSAT-1: SpaceCDF screening model at 513 km and 97.39°, the published points used to bracket it, and the TID tolerance of three parts on the EOSAT-1 parts lists.

*[Source: SpaceCDF `estimate_radiation`; ALENA2022 Table 3; STEINER2025 (Earth orbit section); part levels from product pages (GR712RC-PAGE, TI-INA901-SP) and D3 proposed extension X-4. Computed by `analysis/ch11_rha.py`.]*

**Sanity check.** The three estimates are mutually consistent in the direction they should be: the 800 km value lies above the screening model at the same thickness, as an orbit inside more of the trapped-proton population should; the screening model lies above the 500 km polar value at 5 mm, as a conservative fit should. The ALENA2022 remark about a factor of more than ten between 2 mm and 5 mm, applied to its own 5 mm value, implies more than 3.3 krad(Si) per year at 2 mm for a 500 km polar orbit, which sits between the screening model and the upper bound. The bracket at 2.5 mm is therefore roughly 5 to 17 krad(Si) over three years, a factor of about three, and the honest statement is that EOSAT-1's three-year dose behind 2.5 mm lies somewhere in that range until D3 computes it.

### 11.2.5 Worked example (b): radiation design margins

**Inputs.** The dose bracket of example (a). Three parts: the GR712RC processor of the OBC, rated by its manufacturer to 300 krad(Si) [GR712RC-PAGE]; the INA901-SP current monitor of the PDM, radiation hardness assured to 50 krad(Si) at low dose rate [TI-INA901-SP]; and a commercial part that just meets D3's proposed qualification level of 20 krad(Si) for EOSAT-1 parts (D3, *The Space Environment and Its Effects*, proposed extension X-4). For this example the manufacturer's rating is taken as TIDS; a flight analysis would derive TIDS from the test data at 90 % survival and 90 % confidence.

**Method.** RDM = TIDS/TIDL at the upper bound and at the screening value; compare with 1.2 and 2.

**Table 11.1** — Radiation design margins of three EOSAT-1 parts at 2.5 mm over 3.0 years.

| Part | TIDS (krad(Si)) | RDM at upper bound (16.71 krad) | RDM at screening model (5.4 krad) | ECSS consequence at the upper bound |
|---|---|---|---|---|
| GR712RC (OBC processor) | 300 | 17.953 | 55.56 | no RVT needed |
| INA901-SP (PDM monitor) | 50 | 2.992 | 9.26 | no RVT needed |
| Commercial part at 20 krad (D3 X-4) | 20 | 1.197 | 3.70 | below MRDM 1.2: mitigation required |

*[Source: tolerances from GR712RC-PAGE, TI-INA901-SP and D3 proposed extension X-4; margins computed by `analysis/ch11_rha.py`; rules from ECSS-Q-ST-60-15C-R1 clauses 5.1r and 5.1y.]*

**Result.** The processor has a margin of 18 even at the upper bound and is not a TID concern. The QML-V current monitor has a margin of 2.99, just above the RVT threshold of 2. A commercial part qualified to 20 krad(Si) has a margin of 1.197 at the upper bound, which is below the ECSS minimum of 1.2, and 3.70 at the screening estimate. To reach a margin of 2 against the upper bound a part would need 33.4 krad(Si); to reach 1.2, 20.1 krad(Si).

**Sanity check.** A margin of 1.197 means a dose 16.4 % below the tolerance; the ratio 20/16.71 confirms it. The D3 extension was set by doubling a bounding estimate of 10 krad(Si) and states that it is a placeholder to be replaced by the computed dose times two; its own logic needs the three-year dose behind the EOSAT-1 shielding to be at most 10.0 krad(Si), or 3.33 krad(Si) per year (`analysis/ch11_rha.py`). The screening model satisfies that condition and the upper bound does not, so the bracket straddles the condition.

> **Design-review finding D4-DR-09 (as raised on the bracket).** *The proposed 20 krad(Si) part qualification level does not give the ECSS minimum margin against the bounding EOSAT-1 dose.* At the upper bound of the dose bracket (16.71 krad(Si) over 3.0 years behind 2.5 mm, from the published 800 km polar value) a part at the D3 X-4 level of 20 krad(Si) has RDM = 1.197, below the 1.2 minimum of ECSS-Q-ST-60-15C Rev.1, and every such part would need radiation verification testing of each flight lot because its RDM is below 2. **Options:** (1) obtain D3's dose–depth calculation for 513 km and 97.39° before the parts are frozen, and keep the 20 krad(Si) level if the computed three-year dose behind 2.5 mm is at most 10 krad(Si); (2) raise the qualification level to 33.4 krad(Si) for parts without lot-specific data, which removes the RVT obligation against the upper bound; (3) add spot shielding to raise the local equivalent thickness for the few sensitive commercial parts (Problem 11.4). **Recommendation:** option 1, with option 3 held as the fallback. **Owners:** D3 (environment) and D4 (parts). §11.2.6 gives the finding's present state.

### 11.2.6 The margins restated on D3's computed dose

D3, *The Space Environment and Its Effects*, has now run the calculation that option 1 asked for (its Chapter 6, Table 6.5). For the EOSAT-1 orbit over 3.0 years, with solar protons at 95 % confidence, it gives three values that matter here: 6.82 krad(Si) at the centre of a solid aluminium sphere of 2.5 mm; 2.91 krad(Si) at the onboard computer by a sector analysis of the configured spacecraft; and 10.6 krad(Si) for a solid sphere of 1.88 mm, the thinnest path its sector analysis found (through the ±X panels). All three lie inside the bracket of example (a), 5.4 to 16.71 krad(Si), and the solid-sphere value at 2.5 mm is 1.26 times the screening estimate.

**Table 11.2** — Radiation design margins of the three parts of Table 11.1 on D3's computed three-year doses.

| Part | TIDS (krad(Si)) | RDM, solid sphere 2.5 mm (6.82 krad) | RDM, sector dose at the OBC (2.91 krad) | RDM, solid sphere at the 1.88 mm minimum (10.6 krad) |
|---|---|---|---|---|
| GR712RC (OBC processor) | 300 | 43.98 | 103.2 | 28.27 |
| INA901-SP (PDM monitor) | 50 | 7.33 | 17.20 | 4.71 |
| Commercial part at 20 krad (D3 X-4) | 20 | 2.93 | 6.88 | 1.88 |

*[Source: doses from D3 Chapter 6, Table 6.5, read from D3's analysis result files by `analysis/ch11_rha.py`; margins computed by the same script.]*

**Reading.** The condition that option 1 set, a three-year dose of at most 10 krad(Si) behind 2.5 mm, is met: 6.82 krad(Si). A commercial part at the 20 krad(Si) level has a margin of 2.93 on that value, above the ECSS minimum of 1.2 and above the threshold of 2 below which a differing flight lot needs verification testing. At the onboard computer's actual location the margin is 6.88. The qualification level of 20 krad(Si) therefore stands.

One part of the finding stays open, and it has moved from the environment to the shielding. The 2.5 mm of the series baseline is not what the configured panels provide: D3 finds 1.88 mm through ±X (D3-DR-02), and a part placed against that wall with nothing else around it would see up to 10.6 krad(Si). The margin of a 20 krad(Si) part against that bound is 1.88: above the minimum of 1.2, and below 2, so a part in such a location needs lot verification testing if its flight lot differs from the tested one, or a local dose from a sector analysis at its own position.

> **Design-review finding D4-DR-09 (restated 15 December 2026).** *The 20 krad(Si) level is confirmed on D3's computed dose at the 2.5 mm baseline; the margin falls below 2 where the shielding is the 1.88 mm minimum.* **Analysis.** Table 11.2. **Options:** (1) keep 20 krad(Si) and require, in the RHA plan, a location-specific dose for any commercial part mounted within the thin directions of D3-DR-02; (2) close D3-DR-02 by one of its own options (an OBC enclosure or thicker ±X walls), after which the baseline value applies everywhere; (3) spot shielding for the few parts concerned. **Recommendation:** (1) now; (2) is D3's and S1's decision. **Owners:** D4 (parts) with D3 and S1 (shielding).

*[Source: D3 Chapter 6 (Table 6.5, finding D3-DR-02); ECSS-Q-ST-60-15C-R1 clauses 5.1r and 5.1y; `analysis/ch11_rha.py`.]*

## 11.3 Single-event effects: rates and mitigation

### 11.3.1 Rate calculation

ECSS-E-ST-10-12C gives the methods for computing an SEE rate. For heavy ions in the rectangular-parallelepiped approach, the device's sensitive volume is taken as a box of the same volume, and the rate is computed from the ion LET spectrum of the environment, the measured cross-section curve (at least the threshold LET and saturation cross-section, or the parameters of a Weibull fit), and the distribution of chord lengths through the box; the standard writes out the Bradford, Pickel and Adams forms of the integral [ECSS-E-ST-10-12C]. Proton rates come from proton test data or, where customer approval is given, from simulations based on heavy-ion data. ECSS-Q-ST-60-15C Rev.1 applies a margin of 10 to proton error rates simulated from heavy-ion data, none to rates from proton test data, and none to heavy-ion rates [ECSS-Q-ST-60-15C-R1]. ECSS-E-ST-10-12C warns that prediction errors of a factor of ten are possible and requires reliability requirements to allow for this uncertainty [ECSS-E-ST-10-12C].

That uncertainty decides how a CubeSat team should use SEE rates. A rate is an input to a design decision (does the memory need scrubbing, and how often; is the latch-up protection fast enough), so the design should work across a range of rates, as the examples below do.

### 11.3.2 Destructive effects

For any part that is not immune to destructive SEE, the probability of occurrence over the radiation design lifetime must be shown to be more than ten times lower than the part's intrinsic failure rate, or the event rate must be included in the equipment reliability calculation [ECSS-Q-ST-60-15C-R1]. Single-event latch-up protection circuits must be designed on accurate characterisation of the device's latch-up current, with flight-representative protection circuitry, and submitted to the customer; the standard notes that a latch-up need not be destructive to harm a part, since the high current itself affects reliability. For power MOSFETs, burnout and gate rupture are assessed either from cross-section curves against equivalent LET or by derating drain-source and gate-source voltages to the single-event safe operating area, which is why the ECSS derating table for FETs limits drain-source voltage to the lower of 80 % and the SEE safe operating area (Chapter 10).

### 11.3.3 Worked example (c): can the PDM see a latch-up?

A latch-up in a commercial CMOS part creates a low-impedance path between its supply and ground. The current is limited only by the supply's source impedance; if nothing removes power, the part overheats and can be destroyed. Two places can detect the extra current: a limiter on the part's own supply rail, or the PDM line overcurrent trip.

**Inputs.** A commercial part on a 3.3 V rail inside the payload, powered through a DC/DC converter of efficiency 0.85 from the 28.8 V bus; a latch-up adds 0.3 A on the 3.3 V rail (assumption A11-1; real values come from the device's latch-up characterisation). Payload line: 5.5 W in imaging mode (`eps.yaml: payload_power_w`), overcurrent trip 2.5 A (`simulation.yaml: eps.overcurrent.thresholds_a.payload`).

**Method.** The extra current on the bus is $\Delta I_{\mathrm{bus}} = V_{\mathrm{rail}}\,\Delta I_{\mathrm{rail}}/(\eta\,V_{\mathrm{bus}})$; compare it with the headroom between normal current and trip.

**Result.** The latch-up dissipates 0.99 W in the part and adds 0.040 A to the bus current. Normal payload current is 0.191 A, so the headroom to the 2.5 A trip is 2.309 A, and the latch-up uses 1.8 % of it. The PDM will never see it. A limiter on the 3.3 V rail, tripping at 1.5 times the maximum normal rail current (0.30 A for a rail that normally draws up to 0.20 A), sees the event directly.

**Sanity check.** A 1 W fault behind a converter appears at the bus as about 1 W divided by 0.85 and by 28.8 V, roughly 40 mA, while the trip is set at more than twelve times the nominal current of the line (Table 10.2). The numbers agree with intuition: a line trip sized to protect the harness against a short is three orders of magnitude too coarse for a part-level fault.

> **Design-review finding D4-DR-10.** *Line-level overcurrent protection cannot detect single-event latch-up in commercial parts behind converters.* On the payload line a 0.99 W latch-up adds 0.040 A against 2.309 A of headroom to the 2.5 A trip. The `obc` and `ttc_rx` trips are similarly far above nominal (8.0 and 4.8 times worst-case current). **Options:** (1) require a current limiter with automatic power cycling on every rail that feeds a commercial CMOS part without latch-up immunity data, characterised on flight-representative hardware as ECSS-Q-ST-60-15C Rev.1 requires; (2) select parts with demonstrated immunity (threshold LET above 60 MeV·cm²/mg) for every function where a limiter is impractical; (3) lower the line trips toward 150 % of nominal, which helps only for faults that draw a large fraction of the line current. **Recommendation:** options 1 and 2 together, with the protection specified in each unit's radiation analysis report; option 3 is a harness and inrush question for Chapter 13 and S3. **Owners:** unit designers (payload, OBC, TT&C), with S6 for the OBC and D4 for the requirement.

### 11.3.4 Worked example (d): memory upsets and scrubbing

Single-bit upsets in memory are corrected by error detection and correction (EDAC) codes; the danger is a second upset in the same word before the first has been corrected, which a single-error-correcting code cannot fix. Periodic scrubbing (reading and rewriting every word) removes accumulated single errors before a second arrives.

**Inputs.** The simulator's upset model, `seu_prob = 0.00015 * dt` in `obdh_basic.py`, gives 12.96 upsets per day over the OBC's 256 MB of RAM (`manual/04_obdh.md`), a per-bit rate of 6.03 × 10⁻⁹ per day. The series baseline treats this rate as a training acceleration and leaves the physical rate to D3. Code: single-error-correcting, double-error-detecting (SEC-DED) over 32-bit data words with 7 check bits (assumption A11-2; the GR712RC uses a stronger Reed–Solomon code on its SDRAM [GR712RC-PAGE], so this is a conservative bound).

**Method.** For $W$ words of $n$ bits, per-bit rate $\lambda_b$ and scrub interval $T_s$, the probability that one word collects two or more upsets in one interval is approximately $(n\lambda_b T_s)^2/2$ when that product is small, and the expected number of uncorrectable words per year is

$$N_u = W\,\frac{(n\lambda_b T_s)^2}{2}\,\frac{365.25}{T_s}$$

which grows linearly with the scrub interval and with the square of the upset rate.

**Result.** At the simulator rate, scrubbing every hour gives 2.8 × 10⁻⁵ uncorrectable words per year, daily scrubbing 6.8 × 10⁻⁴, and monthly scrubbing 0.02 (`analysis/ch11_rha.py`). A scrub period of 1.47 days keeps the rate at 10⁻³ per year. Because $N_u$ scales with $\lambda_b^2$, the same daily scrub gives 6.8 × 10⁻² per year at ten times the simulator rate and 6.8 per year at a hundred times; at a hundred times, SEC-DED would need a scrub period of 0.212 minutes to stay at 10⁻³ per year, which is impractical, and the stronger code would be needed.

**Sanity check.** D3 computed the same quantity counting data bits only ($n$ = 32) and obtained 4.6 × 10⁻⁴ per year for daily scrubbing; with $n$ = 32 this script reproduces 4.6 × 10⁻⁴, and the ratio (39/32)² = 1.49 accounts for the difference from 6.8 × 10⁻⁴. The design conclusion holds over two decades of uncertainty in the rate: a daily scrub with the Reed–Solomon EDAC is sufficient unless the physical rate is more than about ten times the simulator's.

### 11.3.5 Worked example (e): functional interrupts and the reboot counter

A SEFI leaves a complex device (a processor, a memory controller, a converter with a digital interface) in a state from which only a reset recovers. On EOSAT-1 the mitigation is the hardware watchdog: if the application software stops sending its heartbeat within the 30 s watchdog period (`obdh.yaml: watchdog_period_ticks`, the value the series baseline adopts over the manual's 10 s), the watchdog resets the OBC; after a single reset the bootloader attempts the application boot after 10 s, and after three consecutive watchdog resets it stays in the bootloader awaiting the ground (`manual/04_obdh.md` §§2.2, 3.1). The outage per recovered SEFI is therefore at least 40 s plus boot time.

The FDIR adds a second response. The rule `obdh.reboot_count > 4` sends the spacecraft to emergency mode (`fdir.yaml`, level 3, action `spacecraft_emergency`), and `reboot_count` is the total number of OBC reboots since deployment (`manual/04_obdh.md` §6), cleared only by a ground command (`obc_clear_reboot_cnt` in `obdh_basic.py`). The rule therefore counts every reboot since the last ground clear, with no time window.

**Inputs.** Mean time between SEFI-induced reboots of 30, 100 and 365 days (assumption A11-3: no measured value exists for the EOSAT-1 OBC, and these span a plausible range); design life 3.0 years; emergency at the fifth reboot.

**Method.** If reboots arrive as a Poisson process with $\Lambda = T/\bar{t}$ expected events over the life $T$, the probability of at least five is $1 - \sum_{j=0}^{4} e^{-\Lambda}\Lambda^j/j!$.

**Result.** With one SEFI reboot per 30 days, emergency mode is certain within the mission (probability 1.000, the fifth reboot expected after 150 days). With one per 100 days the probability is 0.984 (fifth reboot expected after 500 days). With one per year it is 0.185. Reboots from other causes (commanded reboots in commissioning, software anomalies) add to the count.

**Sanity check.** At one reboot per 100 days the expected number over 1096 days is 11.0, so reaching five is almost certain; at one per year the expectation is 3.0, and a Poisson variable with mean 3.0 reaches five or more with probability 0.185, as computed.

> **Design-review finding D4-DR-11.** *The OBC reboot rule counts lifetime reboots and will drive EOSAT-1 into emergency mode through ordinary single-event interrupts.* `fdir.yaml` triggers `spacecraft_emergency` when `obdh.reboot_count` exceeds 4, and the counter accumulates from deployment until the ground clears it. At one SEFI-induced reboot per 100 days the probability of an emergency-mode entry within the 3.0-year life is 0.984. **Options:** (1) change the rule to count reboots within a sliding window (for example, more than 4 in 24 hours), which preserves its purpose of catching a reboot loop; (2) keep the rule and add a routine operations task to clear the counter after each investigated reboot, with the risk that a missed clearance causes an emergency entry; (3) reset the counter on board after a defined period of nominal operation. **Recommendation:** option 1, with the window and threshold set from the reboot-loop scenario in Chapter 5's hardware–software interaction analysis and verified on the simulator. **Owners:** S7 (flight software) and O1 (operations), with D4. It is recorded as a radiation finding because SEFIs set the background rate of reboots, with software faults adding to it.

## 11.4 Commercial parts with no data

Most commercial parts on a CubeSat have no radiation data from their manufacturer, and EEE-INST-002 requires radiation lot acceptance testing of plastic parts independent of any data for equivalent hermetic devices, because market conditions can drive unannounced process changes that alter the radiation response [EEE-INST-002]. A team facing a part with no data has five routes, and the order in which it considers them matters. A sixth case, the bought board that comes with a single radiation figure from its vendor, is treated after them.

1. **Replace the part** with one that has data: a radiation-hardened or radiation-tolerant equivalent (the INA901-SP in Chapter 9 is an example), or a commercial part from a family with published test results on the same process. This is usually the cheapest route if a candidate exists.
2. **Analyse the mechanism.** Some technologies are known to be insensitive to some effects: passive parts to SEE, many bipolar linear parts to SEL. Such an argument removes an effect from consideration but is not data on the part's tolerance to the effects that remain.
3. **Shield** where TID is the concern. Moving from 2.5 mm to 4 mm reduces the screening-model dose by a factor of 0.63; a spot shield of 1.5 mm aluminium over the six faces of a 5 cm box weighs 60.8 g (Problem 11.4). Shielding does nothing for heavy-ion SEE.
4. **Mitigate at circuit or system level** where SEE is the concern: latch-up limiters with power cycling (§11.3.3), EDAC and scrubbing (§11.3.4), watchdogs and voting. ECSS requires such mitigation to be verified by analysis or test [ECSS-Q-ST-60-15C-R1].
5. **Test.** TID testing of a lot sample at a cobalt-60 facility to ESCC 22900 or MIL-STD-883 method 1019, and heavy-ion and proton testing for SEE, give the data the analysis needs. Testing costs facility time and parts, and its result applies only to the tested lot unless the margin is large.

The standards limit what the team can claim in two ways. Test data apply only if the tested parts share process, mask and fabrication facility with the flight parts, and only to the lot tested if the margin is below 2 [ECSS-Q-ST-60-15C-R1]. And board X-ray inspection deposits dose: ECSS-Q-ST-60-15C Rev.1 requires the dose from X-ray inspection of boards to be recorded and included in the TID margin calculation, and notes that ECSS-Q-ST-70-61 limits it to less than 5 % of the eligible dose of the most sensitive part [ECSS-Q-ST-60-15C-R1]. A low-tolerance commercial part can lose a measurable fraction of its margin on the inspection bench.

The order above puts testing last because a CubeSat budget rarely supports testing many part types, and the first four routes reduce how many need it. The parts that remain, those with no substitute, a sensitive technology and a function that matters, are the ones on which the radiation test budget should be spent.

**The bought board with a vendor statement.** A board bought as a finished unit has no declared components list the project can assess, and its vendor's datasheet typically gives one dose figure for the whole board, with no test conditions. D3 §8.4.5 sets out what such a figure does and does not say and how to use it: it is compared with the local dose at the board's position times the required margin (the part qualification level of X-4 applies to parts the project selects itself), and it carries no information on single events. For product assurance the consequences are a record and a question. The record is a line in the board's evaluation dossier (Appendix D.5) giving the statement, the document and revision it comes from, the local dose and the resulting margin. The question goes to the vendor with the purchase order: what was irradiated, at what dose rate and bias, with what pass criterion, whether any proton or heavy-ion test exists, and whether the delivered lot is the tested one. A board whose statement gives a margin below 2 on the local dose, or whose function is mission-critical and has no single-event evidence, goes on the critical items list with its mitigation (power cycling, a watchdog, or a board-level proton test).

## 11.5 EOSAT-1: RHA of the OBC and the PDM

The results of this chapter can be assembled into the radiation section of the EOSAT-1 PDR data package. ECSS asks for a draft radiation analysis report in the equipment PDR data package for category C or D equipment and a final version at equipment CDR [ECSS-Q-ST-60-15C-R1].

**OBC.** The processor is a GR712RC-class LEON3FT, rated to 300 krad(Si) with latch-up immunity [GR712RC-PAGE]. Its TID margin is 44 on D3's computed dose behind 2.5 mm (at least 18 even against the upper bound of the earlier bracket), so neither TID nor latch-up drives the OBC design through the processor. The SEE concerns are in the memories and the support parts: the 256 MB SDRAM and 2 GB flash (`manual/04_obdh.md`), and any commercial power, clock or interface parts on the board. The SDRAM is protected by the processor's EDAC; a daily scrub keeps uncorrectable errors below 10⁻³ per year unless the physical upset rate exceeds the simulator's by about ten times. Functional interrupts are recovered by the watchdog, but D4-DR-11 must be closed before the reboot rule can be accepted. The cold-redundant OBC-B, which is normally off (`manual/04_obdh.md` §2.1), accumulates dose while unpowered. Its radiation analysis must therefore cover both bias states, since ECSS requires the test bias to be as severe as the application and an unpowered spare spends most of the mission in a different state from the active unit.

**PDM.** The current monitors (INA901-SP) carry margin 7.33 on D3's computed dose behind 2.5 mm (2.99 against the upper bound of the earlier bracket) and are latch-up immune to 75 MeV·cm²/mg [TI-INA901-SP]. The inrush controller, pass transistor and electronic fuses have no radiation data (Chapter 9). For the pass transistor, the derating to the single-event safe operating area is required (Chapter 10; ECSS-Q-ST-60-15C Rev.1 cl. 5.3u). For the commercial integrated circuits, the route is to look for published data on the same process, to test a lot sample for TID if none exists, and to analyse the consequence of a latch-up or functional interrupt in each eFuse: an eFuse that opens drops one switchable line, which the FDIR can see in line-current telemetry; an eFuse that latches up shorts the bus through its supply pin unless something upstream removes power. The second consequence points back to D4-DR-10 and makes the bus-input path of the PDM the place where SEL protection matters most.

**Open items carried to the critical design review.** The shielding finding D3-DR-02 (the configured panels give 1.88 mm through ±X against the 2.5 mm baseline), on which the open part of D4-DR-09 now rests, D3's dose–depth curve having been delivered; a location-specific dose for any commercial part in the thin directions; radiation data or test results for each active part without data on the OBC and PDM declared components lists; the latch-up protection design and its characterisation (D4-DR-10); the reboot rule change (D4-DR-11); and the WCA of each analogue function with TID drifts included (Chapter 10).

## Summary

Radiation hardness assurance shows, part by part, that every EEE part tolerates the mission's total ionising dose, displacement damage and single-event environment with margin. ECSS-Q-ST-60-15C Rev.1 sets the minimum TID and TNID margin at 1.2, requires lot verification testing when the margin is below 2 and the flight lot differs from the tested one, and fixes the SEE analysis needed by threshold LET (none above 60 MeV·cm²/mg). Before D3's calculation the EOSAT-1 three-year dose behind the 2.5 mm baseline was bracketed between about 5.4 krad(Si) (SpaceCDF screening model) and 16.71 krad(Si) (published 800 km polar value), and against the upper bound a commercial part at the proposed 20 krad(Si) level had a margin of only 1.197. D3 now computes 6.82 krad(Si) for a solid sphere of 2.5 mm and 2.91 krad(Si) at the onboard computer by sector analysis. On the solid-sphere value the OBC processor has margin 44, the PDM current monitor 7.33 and the 20 krad(Si) part 2.93, so the level stands; the face panels alone supply 1.88 to 2.46 mm of aluminium-equivalent, and at the 1.88 mm minimum the bound is 10.6 krad(Si) and the margin 1.88, which is the part of D4-DR-09 that stays open with D3-DR-02. A 0.99 W latch-up behind a converter adds 0.040 A to the payload line, 1.8 % of the headroom to its trip (D4-DR-10). A daily scrub keeps uncorrectable memory errors at 6.8 × 10⁻⁴ per year at the simulator's rate. The lifetime reboot counter will put EOSAT-1 into emergency mode with probability 0.984 within three years at one SEFI per 100 days (D4-DR-11).

## Problems

**11.1** Using the SpaceCDF screening doses at 1, 2.5 and 4 mm (13.6, 5.4 and 3.4 krad(Si) over 3.0 years), compute the RDM of the GR712RC (300 krad), the INA901-SP (50 krad) and a 20 krad commercial part at each thickness. At which thicknesses does the commercial part need lot verification testing under ECSS-Q-ST-60-15C Rev.1?

**11.2** At the simulator upset rate (12.96 upsets per day over 256 MB), how often must a SEC-DED-protected memory of 32-bit words with 7 check bits be scrubbed to keep uncorrectable words below 10⁻³ per year? How does the answer change if the true rate is ten times higher?

**11.3** Design a latch-up limiter for a 3.3 V rail that normally draws up to 0.20 A, for a part whose latch-up adds 0.3 A. Choose the trip current and state what the limiter must do after tripping. How much energy goes into the latched structure if power is removed within 10 ms?

**11.4** A commercial ADC with no TID data sits in a 5 cm cubic box in the avionics stack. Compare testing it with adding 1.5 mm of aluminium to all six faces of the box: compute the shield mass and the dose reduction from 2.5 mm to 4 mm on the screening model. What does the shield do for single-event effects?

**11.5** Explain, with numbers from this chapter, why total ionising dose is rarely the design driver for a three-year CubeSat in low Earth orbit while latch-up often is.

**11.6** A proton SEU rate for a memory has been simulated from heavy-ion data as 2 × 10⁻³ upsets per device-day. What rate must the reliability and availability analysis use under ECSS-Q-ST-60-15C Rev.1?

**11.7** Compute the probability that EOSAT-1 enters emergency mode through the reboot rule within its 3.0-year life for mean times between SEFI reboots of 30, 100 and 365 days.

**11.8** For the three parts in Table 11.1, state which ECSS-Q-ST-60-15C Rev.1 action (none, RVT on differing flight lots, mitigation) applies at the upper bound of the dose bracket and at the screening estimate.

### Answers

**11.1** At 1 mm: 22.06, 3.68, 1.47. At 2.5 mm: 55.56, 9.26, 3.70. At 4 mm: 88.24, 14.71, 5.88. The commercial part needs RVT on differing flight lots at 1 mm (RDM between 1.2 and 2); at 2.5 mm and 4 mm it does not.

**11.2** 1.47 days. At ten times the rate the required interval falls by a factor of 100, to about 0.0147 days (21 minutes), which argues for a stronger code.

**11.3** Trip at 0.30 A (1.5 × 0.20 A), above normal current and below normal plus latch-up (0.50 A); after tripping, remove power, hold off long enough for the latched structure to clear, restore, and report the event in telemetry. Energy 9.9 mJ (0.99 W × 10 ms).

**11.4** Shield mass 60.8 g; dose ratio 0.63 (5.4 to 3.4 krad(Si)). The shield does almost nothing for heavy-ion SEE; testing gives TID and SEE data together but applies only to the tested lot.

**11.5** The processor margin is 18 and even a 20 krad commercial part has margin 3.70 on the screening estimate, so dose usually closes with modest shielding; latch-up is caused by single heavy ions that shielding does not stop, can destroy a part on the first event, and cannot be seen by line-level protection (0.040 A against 2.309 A of headroom).

**11.6** 2 × 10⁻² upsets per device-day (RDM 10 on simulated proton rates).

**11.7** 1.000, 0.984 and 0.185.

**11.8** GR712RC: none at both. INA901-SP: none at both (RDM 2.99 and 9.26 are at least 2). Commercial 20 krad part: mitigation at the upper bound (1.197 < 1.2); none at the screening estimate (3.70).
