# Chapter 1 — Thermal control in the spacecraft lifecycle

> **Recommended background.** D1, *Concurrent Spacecraft Design*, Chapter 9 (the single-node thermal balance and the first look at margins) and Chapter 14 (the thermal-vacuum test). The standards used here are ECSS-E-ST-31C (thermal control), ECSS-E-ST-10-02C (verification), ECSS-E-ST-10-03C (testing) and NASA's GSFC-STD-7000B (GEVS), all free to read. This chapter sets the vocabulary for the rest of the book; Chapters 11, 13 and 15 return to every definition introduced here and put numbers on it.

Every unit on a spacecraft has a temperature range inside which it works and a wider range inside which it survives. The thermal engineer's job is to show, before launch and with evidence a reviewer will accept, that each unit stays inside its range in every phase and mode the mission will fly, and then to hand the operations team the limits and heater settings that keep it there. This chapter explains why units have limits, how a datasheet range becomes a set of design, test and monitoring numbers, how a thermal requirement is written so that it can be verified, and where each piece of thermal work falls in the project lifecycle. It closes by introducing EOSAT-1, the 6U CubeSat whose thermal design the book develops, and the tools used with it.

## Learning outcomes

By the end of this chapter you will be able to:

1. State the function of a thermal control subsystem (TCS) and derive, from a unit's allowable range, the chain of temperatures that ECSS-E-ST-31C defines (calculated, predicted, design, acceptance, qualification), and map it to the allowable flight temperature (AFT) terms of GEVS.
2. Write verifiable TCS requirements for a CubeSat unit and assign each a verification method (analysis, test, review of design, inspection) as ECSS-E-ST-10-02C uses them.
3. Place each thermal activity (environment, model, design, test, correlation, operations hand-over) in the ECSS project phases 0 to F and against the review gates.
4. Describe EOSAT-1's thermal architecture and the allowable ranges of its principal units.

---

## 1.1 What thermal control is for

### 1.1.1 Temperature limits and why units have them

A unit's temperature limits come from the physics and chemistry of what is inside it, and the mechanisms differ from one kind of unit to the next. Understanding the mechanism tells the engineer which end of the range is soft (performance degrades) and which is hard (damage).

**Batteries.** A lithium-ion cell charged too cold plates metallic lithium on the anode, because lithium ions arrive faster than they can intercalate into the graphite. Plating is permanent capacity loss and, in the worst case, grows dendrites that short the cell. At the hot end the electrolyte and the solid-electrolyte interphase degrade faster as temperature rises, so capacity fade accelerates. The GomSpace NanoPower BPX pack chosen for EOSAT-1 states a charge range of 0 to +45 °C and a discharge range of −20 to +60 °C [BPX]. The asymmetry is the plating mechanism at work: discharging cold is slow and inefficient but harmless, charging cold is damaging. For a spacecraft that charges in every sunlit arc, the charge range is the one that governs.

**Electronics.** Semiconductor parts are rated over a junction-temperature range. At the hot end, leakage currents rise and wear-out mechanisms (electromigration, time-dependent dielectric breakdown) accelerate; at the cold end, some parts fail to start, oscillators shift and solder joints suffer from expansion mismatch over many cycles. A board-level rating such as the ISIS iOBC's −25 to +65 °C operating range [iOBC] already includes the supplier's allowance between the board temperature and the hottest junction on it. Product assurance (D4, *Product Assurance and Reliability*) adds a derating rule that keeps junctions further below their maximum still.

**Optical instruments.** A detector's dark current rises steeply with temperature, so image noise sets a soft hot limit well below any damage threshold; optics shift focus as the structure that holds them expands. The Simera Sense TriScape100 imager gives an operating range of −10 to +50 °C and a survivable range of −25 to +65 °C [TriScape100]. The operating range is where the instrument meets its image-quality specification; the survivable range is where it can sit unpowered and still work when brought back into the operating range.

**Mechanisms, propellants and structures.** Lubricants thicken in the cold; a monopropellant freezes or a catalyst bed must be preheated before firing; a composite structure distorts with temperature gradients. EOSAT-1's catalyst bed is held at 190 to 230 °C by its own heater before a manoeuvre (`subsystems/tcs.yaml` heaters), a range set by the chemistry of the propellant and catalyst rather than by survival.

The engineer therefore needs two ranges for most units: an **operating** range, inside which the unit meets its performance specification, and a **non-operating** range, inside which it may be stored or switched off without damage. GEVS defines both and notes that the non-operating range is usually much broader [GEVS §2.6.1].

### 1.1.2 No convection: radiation and conduction only

In orbit there is no air to carry heat away. A unit loses heat by conduction into whatever it is bolted to and by radiation to everything it can see. The spacecraft as a whole loses heat only by radiation to space. The energy balance of a single isothermal spacecraft in orbit is

$$
C \frac{dT}{dt} = Q_{sun} + Q_{alb} + Q_{IR} + P_{int} - \sigma \sum_k \varepsilon_k A_k T^4
$$

where $C$ is the heat capacity, $Q_{sun}$, $Q_{alb}$ and $Q_{IR}$ the absorbed direct sunlight, reflected sunlight (albedo) and Earth infrared, $P_{int}$ the electrical power dissipated inside, and the last term the radiation to space from the outer surfaces of emittance $\varepsilon_k$ and area $A_k$. Chapter 2 computes the environmental terms for EOSAT-1, Chapter 3 the surface properties, Chapter 6 the many-node version of this equation.

With no convection, the only lever on the overall temperature that does not cost power is the surface finish: the ratio of solar absorptance $\alpha$ to infrared emittance $\varepsilon$ decides how warm a sunlit surface runs, and the total $\sum \varepsilon A$ decides how much the spacecraft can reject. Radiation also goes as $T^4$, so the spacecraft sits where absorbed plus dissipated power balances emission, and a change of internal power moves the temperature by roughly $T/(4(Q+P))$ kelvin per watt. For EOSAT-1 in its nominal state that slope is 0.8 K/W (NUMBERS H4), which is why switching the payload off makes the whole spacecraft colder. Chapter 12 builds a full study on that observation.

On the ground, before launch and in the test chamber, convection returns and must be removed or accounted for: a thermal test is run in vacuum precisely so that the heat paths are the flight paths (Chapter 13).

### 1.1.3 The thermal engineer's products

A thermal engineer on a small project produces the following, more or less in this order:

- a statement of the **thermal requirements**: unit allowable ranges, gradients, stability, heater power and energy allocations, and the margin policy that converts them into design targets;
- a definition of the **thermal environments**: solar flux, albedo, Earth infrared, β angle and eclipse, chosen for hot and cold design cases (Chapter 2);
- a **thermal mathematical model** (TMM), usually a lumped-parameter network, and for larger projects a geometrical model (GMM) from which radiative couplings and absorbed fluxes are computed (Chapters 4 to 6);
- the **thermal design** itself: coatings, insulation, radiators, conductive paths, heaters and their control (Chapters 7 to 10);
- **analysis reports** with predictions for each case, uncertainties and margins against the allowable ranges (Chapter 11);
- **test specifications, predictions and procedures** for the thermal-balance and thermal-vacuum tests, and the **correlation report** that adjusts the model to the test (Chapters 13 and 14);
- the **operations hand-over**: monitoring limits, heater settings, flight predictions by mode and season, and the reasoning behind the thermal steps of the contingency procedures (Chapter 15, and O1, *Spacecraft Mission Operations*).

ECSS-E-ST-31C sets requirements on each of these [ECSS-E-ST-31C]; the volume follows its terminology. On a CubeSat the same products exist, smaller and less formal, and producing each of them in a few pages is good preparation for the larger versions.

---

## 1.2 Requirements and temperature definitions

### 1.2.1 The ECSS-E-ST-31C chain from prediction to qualification

The central idea of thermal verification is that a prediction is uncertain, a test is a stress, and both must be referred to the unit's allowable range by stated margins. ECSS-E-ST-31C defines a nested set of temperature ranges for each unit [ECSS-E-ST-31C], with the margins between them set in ECSS-E-ST-10-03C [ECSS-E-ST-10-03C]:

1. The **calculated** temperature range is what the thermal model gives for the design cases.
2. The **predicted** range is the calculated range widened by the **uncertainty**, which accounts for everything the model does not know: property scatter, contact conductances, dissipation estimates, node size. Before the model has been correlated against a thermal-balance test, an uncertainty of 10 K is applied; uncertainties below that are not normally accepted before a test (X2, as read in D1 §9.4.11).
3. The **design** range is the range the TCS is designed to hold the unit within. The predicted range must lie inside it. For a unit bought with a datasheet range, the design range is set equal to the unit's allowable operating range [EXTENSION X1].
4. The **acceptance** range is the design range widened by the **acceptance margin**, 5 K, and is the range to which flight hardware is tested.
5. The **qualification** range is the acceptance range widened by a further 5 K **qualification margin**, the range to which a qualification model is tested to show that the design has margin [ECSS-E-ST-10-03C; X2].

Read from the inside out, the chain is a chain of design obligations: the TCS must keep calculated temperatures 10 K inside the unit's design range before correlation, and the unit must have been shown to work 5 K (acceptance) or 10 K (qualification) beyond it. Read from the outside in, starting from a unit whose qualified range is known, the chain says how much of that range is left for the thermal designer. The two readings give different answers for the same datasheet, as the worked example below shows.

### 1.2.2 GEVS: allowable flight temperature and test margins

NASA Goddard's General Environmental Verification Standard (GEVS, GSFC-STD-7000B) builds the same structure around one quantity, the **allowable flight temperature** (AFT), "the specific temperature range where a unit can operate and meet performance requirements over the mission lifetime" [GEVS §2.6.1]. GEVS adds test margins outside the AFT: 5 °C for acceptance testing, 10 °C for protoflight testing and 15 °C for qualification testing [GEVS §2.6.1]. It applies a thermal design (uncertainty) margin on the inside by reducing the AFT by 5 °C at each end to form an analytical prediction range that must contain all worst-case predictions [GEVS §2.6.4.1]. Test margins are not normally applied to non-operating ranges, because those are hardware survival limits and exceeding them may cause damage [GEVS §2.6.1].

ECSS and GEVS map onto each other as follows: the ECSS design range corresponds to the GEVS AFT; the ECSS uncertainty corresponds to the GEVS design margin (10 K before correlation in the ECSS reading used here, 5 °C in GEVS, whose number is meant for a correlated model); and the ECSS qualification range, 10 K beyond design, coincides with the GEVS protoflight range, 10 °C beyond the AFT. A protoflight CubeSat such as EOSAT-1 tests its flight model once to protoflight levels (EOSAT-1 series baseline, model philosophy), so both standards ask for the same test temperatures. This is the convention the book uses: ECSS terminology and margins throughout, with GEVS given where its rules differ.

GEVS adds three rules that a small spacecraft meets in practice. For units with redundant, fixed-setpoint heater control, the cold test margin may be reduced from 10 °C to 5 °C, provided the heater duty cycle requirement is met [GEVS §2.6.3.2.1.1]. That requirement is an operational heater duty cycle below 70 % in the worst cold case, at the minimum bus voltage [GEVS §2.6.4.1]. And at subsystem and system level, where units without heater control cannot each be driven to their own unit limits, the protoflight condition is a minimum of 15 °C outside the predicted mission temperatures, which is the 10 °C test margin added to the 5 °C design margin [GEVS §2.6.3.2.1.1].

![Figure 1.1](figures/out/fig_S2_01_1_temperature_chain.png)

**Figure 1.1** — The temperature-definition chain for the EOSAT-1 on-board computer (iOBC-class allowable range −25 to +65 °C), as ECSS-E-ST-31C defines it (left, 10 K pre-correlation uncertainty, 5 K acceptance and 5 K qualification margins) and as GEVS defines it (right, 5 °C design margin, acceptance, protoflight and qualification test margins). The ECSS qualification range and the GEVS protoflight range coincide at −35 to +75 °C.
*[Source: ECSS-E-ST-31C; GEVS §2.6.1, §2.6.4.1; values computed in `analysis/ch01_aft_bands.py`.]*

### 1.2.3 Writing a thermal requirement

A thermal requirement states what temperature a unit must be kept at, under which conditions, and how compliance will be shown. The standard form of a requirement (D2, *Space Systems Engineering*) is "[subject] shall [condition] [measurable criterion] [qualifier]". Four faults recur in student and professional thermal specifications.

- **Naming a solution.** "The battery shall be fitted with an 8 W heater" is a design decision. The requirement is the temperature; the heater is how the design meets it, and a later trade may choose a different heater or none.
- **Leaving the condition open.** "The OBC shall stay below +65 °C" does not say in which mode, season, attitude or mission phase. A requirement without its condition cannot be verified, because the verifier does not know which case to analyse or test.
- **Mixing ranges.** "The battery shall be kept between −20 and +45 °C" combines the discharge low with the charge high; the unit is never safe across that whole range while charging.
- **Unverifiable wording.** "The TCS shall keep all units at comfortable temperatures" has no criterion.

Each requirement gets a **verification method**. ECSS-E-ST-10-02C uses four: test (T), analysis (A, including similarity), review of design (R) and inspection (I) [ECSS-E-ST-10-02C]. Thermal requirements are almost always verified by analysis supported by test: no test can reproduce every orbit, season and mode, so the correlated model carries the verification across the cases the test did not cover, and the test demonstrates that the model can be trusted. Inspection verifies what can be seen (a coating applied, a heater wired to the correct line); review of design verifies what is on drawings and in software (a thermostat setpoint, a load-shed order).

### 1.2.4 Worked example 1.1: allowable ranges and design bands for EOSAT-1

**Inputs.** The allowable ranges of the three EOSAT-1 units whose datasheets publish one [EXTENSION X1]: battery charge 0 to +45 °C and discharge −20 to +60 °C [BPX]; OBC operating −25 to +65 °C [iOBC]; imager operating −10 to +50 °C and survivable −25 to +65 °C [TriScape100]. Margin policy [EXTENSION X2]: 10 K uncertainty before correlation, 5 K after; ECSS acceptance margin 5 K and qualification margin 5 K; GEVS margins as above. The simulator's measured extremes for the same units come from the network runs of the author's OBC thermal study (`docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md` §8.1), labelled [Sim].

**Method.** Treat each datasheet range as the design range (AFT), shrink it by the uncertainty to get the band the calculated temperature must stay inside, and widen it by the margins to get the test ranges. As a sensitivity, apply the stricter reading in which the datasheet range is the unit's own qualification range, so that 10 K of acceptance and qualification margin come off it before the uncertainty does. The script is `analysis/ch01_aft_bands.py`.

**Result.** Table 1.1 gives the bands.

**Table 1.1** — Bands derived from the allowable ranges of EOSAT-1 units (°C). "Calc. band" is the range the calculated temperature must stay inside.

| Unit and range | Allowable (AFT) | Calc. band, 10 K | Calc. band, 5 K | ECSS acceptance | ECSS qualification = GEVS protoflight | Strict reading, calc. band |
|---|---|---|---|---|---|---|
| Battery, charge | 0 … +45 | +10 … +35 | +5 … +40 | −5 … +50 | −10 … +55 | +20 … +25 |
| Battery, discharge | −20 … +60 | −10 … +50 | −15 … +55 | −25 … +65 | −30 … +70 | 0 … +40 |
| OBC, operating | −25 … +65 | −15 … +55 | −20 … +60 | −30 … +70 | −35 … +75 | −5 … +45 |
| Imager, operating | −10 … +50 | 0 … +40 | −5 … +45 | −15 … +55 | −20 … +60 | +10 … +30 |
| Imager, non-operating | −25 … +65 | −15 … +55 | −20 … +60 | (no test margin on survival limits) | n/a | −5 … +45 |

*[Source: X1 (datasheets BPX, iOBC, TriScape100); X2; `analysis/ch01_aft_bands.py`.]*

The strict reading leaves a 5 K wide band (+20 to +25 °C) for a charging battery before correlation, which no passive design on a LEO CubeSat could meet without a heater controlling it within a few kelvin. That is a sign the reading is wrong for this kind of part: a CubeSat battery datasheet range is the range the supplier states the unit will operate in, which is the AFT in the GEVS sense, and the supplier's own test levels lie outside it. The book uses the AFT reading of X1 and asks for each supplier's test levels when they are available.

**Comparison with the simulator.** The measured extremes of the simulator's network runs can now be read against the bands.

- *OBC.* The hot case (1414 W/m², albedo 0.35, OLR 261 W/m², imaging all orbit) peaks at +38.0 °C [Sim], 17.0 K inside the +55 °C upper band edge. The coldest case, a load shed in the cold season with heater lines off, reaches −12.6 °C [Sim], 2.4 K inside the −15 °C lower band edge. The OBC is cold-critical, which Chapter 12 explores.
- *Imager.* Imaging continuously in the hot case drives the imager to +37.9 °C mean [Sim], 2.1 K inside the +40 °C upper edge of its pre-correlation band. Unpowered in the cold-season load shed it averages −26.7 °C [Sim], 1.7 K below the −25 °C survivable limit itself, and 11.7 K below the band the calculated temperature should stay inside. This is a margin violation before any uncertainty is applied.
- *Battery.* Its hot case maximum, +26.9 °C [Sim], is 8.1 K inside the +35 °C charge band. At the cold end the battery is heater-controlled: the thermostat switches on at +5 °C (`subsystems/tcs.yaml` heaters), 5.0 K above the 0 °C charge limit. Under the GEVS rule for fixed-setpoint heater control, a 5 °C cold margin is acceptable provided the duty cycle stays below 70 % in the worst cold case; the simulator measures 49 % in the cold-season load shed with heater lines on (X2). The model uncertainty matters less for a heater-controlled minimum, because the thermostat sets the floor and the model's error does not move it; the thermostat's accuracy and the heater's authority govern instead (Chapter 9).

**Sanity check.** Two independent checks are built into the script: with zero uncertainty the calculated band returns the AFT, and the ECSS qualification range computed from design + 5 + 5 K equals the GEVS protoflight range computed from AFT + 10 °C for every operating range in the table, as the mapping in §1.2.2 says it must.

### 1.2.5 Two design-review findings from Table 1.1

Two items from this example go on the book's design-review list. Both are recorded in the EOSAT-1 series baseline as S2 findings; the analysis below is the evidence.

**S2-DR-01: OBC monitoring limits above the part rating.** The ground monitoring limits for the OBC temperature (`mcs/limits.yaml`, parameter 0x0406) are yellow −10/+60 °C and red −20/+70 °C. The red-high limit sits 5.0 K **above** the iOBC's +65 °C allowable maximum, and the yellow-high limit sits 5.0 K below it, which is inside the analytical prediction range of a correlated model. The OBC thermal study justified the high limits against "65 to 85 °C ratings", which combines the iOBC (+65 °C) with the GomSpace NanoMind A3200 (+85 °C) [A3200]; EOSAT-1's limits are based on the iOBC class. The cold-side limits are consistent: red-low −20 °C is 5.0 K inside the −25 °C AFT, as the study intended. Options: (a) lower red-high to +65 °C and yellow-high to +55 or +60 °C, which costs nothing because the hottest simulated case peaks at +38 °C; (b) name an OBC whose rating supports +70 °C and change X1; (c) keep the limits and accept that an operator would see a red alarm only after the unit has left its rated range. Option (a) follows from the chain in §1.2.1 and is the book's recommendation; Chapter 15 derives the full limit set. On 15 December 2026 the author ruled that `tcs.yaml` owns the OBC hot limit, at +50 °C warning and +60 °C limit; `mcs/limits.yaml` and the 65 °C safe-mode rule of `fdir.yaml` disagree with it and have not yet been changed (S2-DR-21).

**S2-DR-02: imager survival in the cold load-shed case.** The unpowered imager falls 1.7 K below its survivable limit in the simulator's own cold-season load shed. Options: (a) a survival heater on the imager, sized in Chapter 8 against the 0.04 + 0.02 W/K isolation of the imager island; (b) a design change that raises the island's minimum (a low-emittance state for the radiator, Chapter 10, or more conductance to the bus at the cost of FPA cooler margin); (c) an operational rule that the imager must not stay unpowered through a cold-season load shed longer than a stated time. None of these is free, and the trade is carried in Chapters 8, 10 and 12.

---

## 1.3 Thermal work across the lifecycle

ECSS divides a space project into phases 0 (mission analysis and needs identification), A (feasibility), B (preliminary definition), C (detailed definition), D (qualification and production), E (utilisation) and F (disposal), separated by reviews [ECSS-M-ST-10C]. The phase and review names have NASA equivalents (Pre-Phase A to Phase F; MCR, SRR, PDR, CDR, and so on), and D2, *Space Systems Engineering*, sets them side by side. Figure 1.2 places the thermal activities against the ECSS phases.

![Figure 1.2](figures/out/fig_S2_01_2_lifecycle.png)

**Figure 1.2** — Thermal activities against the ECSS project phases and reviews (schematic, durations not to scale). MDR mission definition review, PRR preliminary requirements review, SRR system requirements review, PDR preliminary design review, CDR critical design review, QR qualification review, AR acceptance review, FRR flight readiness review, ELR end-of-life review.
*[Source: phases and reviews after ECSS-M-ST-10C; activity placement is the book's convention for a protoflight CubeSat.]*

### 1.3.1 Phase A and B: environment, single node and budget

In Phase A the thermal question is whether the mission is feasible: can the spacecraft be kept within its units' ranges with the area, mass and power available? The tools are the environment definition (Chapter 2), a single-node balance like the equation of §1.1.2, and rough heater and radiator budgets. D1 teaches this level with SpaceCDF. The outputs are the hot and cold design cases, an estimate of the orbit-average body temperature in each, the radiator area or coating ratio needed, and an allocation of heater power and energy to the power budget (S3, *Power Systems*).

In Phase B the requirements are written and baselined at the system requirements review, the architecture is fixed (which units sit on which walls, whether there is a dedicated radiator, which units have heaters), and a first network model of ten to fifty nodes replaces the single node. At the preliminary design review the thermal engineer presents the design concept, the first network predictions for the hot and cold cases with the 10 K uncertainty, the margin table, and the verification approach: which requirements will be verified by test, which by analysis, at which level of assembly.

### 1.3.2 Phase C: the detailed model and the design

Phase C completes the design and the model in step. The network grows to resolve the units and paths that the margin table shows to be close to their limits, and is checked by the methods of Chapter 6 (energy closure, limiting cases, a second solver). Coatings, heaters, thermostats, straps and isolators are specified to the level of a drawing or a purchase order. Unit-level thermal tests start, so the units' own test temperatures must be fixed by now. At the critical design review the thermal design is frozen: predictions for every design case, margins, heater duty cycles, test predictions and the test plan.

### 1.3.3 Phase D: test and correlation

Phase D builds and tests. For a thermal engineer this means unit-level thermal cycling, then the spacecraft-level thermal-balance test (to correlate the model) and thermal-vacuum test (to stress the hardware and screen workmanship). Chapter 13 plans the tests and Chapter 14 correlates the model. After correlation the uncertainty falls from 10 K to 5 K (X2), the flight predictions are reissued, and the margins are re-checked. Any unit that now falls outside its band triggers a design change late in the project, which is why the Phase C margins matter.

### 1.3.4 Phase E: flight predictions, limits and trending

From launch, telemetry replaces prediction. The thermal team's products are the monitoring limits and heater settings in the operations database, the predictions for each mode and season against which telemetry is compared, and the trending that detects coating degradation, heater failures or a slowly changing environment (Chapter 15). In-orbit data allow a final correlation of the model (Chapter 14), which then supports decisions late in the mission: a new operations mode, a failure workaround, end-of-life passivation (L2, *Space Sustainability*).

---

## 1.4 EOSAT-1: the spacecraft this book designs

### 1.4.1 Orbit, attitude and the never-sunlit +Y face

EOSAT-1 is a 6U Earth-observation CubeSat in a 513 km Sun-synchronous orbit at 97.39° inclination with a local time of the ascending node near 10:00 (`orbit.yaml`). Its body frame is fixed in the nominal attitude: +X roughly along the velocity, +Y along the orbit normal, +Z towards zenith and −Z towards nadir, where the imager looks (`geometry.yaml`). The β angle (the angle between the Sun direction and the orbit plane) stays between −31.2° and −20.8° all year (NUMBERS H1), so the Sun is always on the −Y side and the +Y face is never sunlit in the nominal attitude. The eclipse lasts about 33 to 35 minutes in every orbit of the year (Chapter 2 computes it to the second). For the thermal designer that combination simplifies the design: there is no eclipse-free season to overheat in and no long-eclipse season to freeze in, and one face is permanently cold.

### 1.4.2 Thermal architecture

The thermal design is passive, with three heaters and an actively cooled detector, and is modelled in the simulator as a 16-node lumped-parameter network (`subsystems/tcs.yaml` `network:`; design note `docs/plan_2026-11/THERMAL_MODEL.md`). Figure 1.3 shows it.

![Figure 1.3](figures/out/fig_S2_01_3_architecture.png)

**Figure 1.3** — EOSAT-1 thermal architecture. Left: the six body faces unfolded to scale with their coating shares (triple-junction cells, Z-93 white paint, black aperture) and area-weighted α and ε. Right: the internal nodes with their heat capacities, the conductances to the structure in W/K, the three heaters and the isolated imager island on the −Z face.
*[Source: `subsystems/tcs.yaml`, `geometry.yaml`; drawn by `figures/scripts/fig_S2_01_3_architecture.py`.]*

Its thermal architecture rests on the following choices.

- **No external multilayer insulation.** The outer surfaces are solar cells (on ±X, ±Y and +Z) and Z-93 white paint on the rest. The body radiates from all six faces. Chapter 7 shows why blanketing a 6U body would leave too little radiating area to reject its own dissipation.
- **Cells on five faces and on two deployable wings.** The cells cover 73 % of the ±X faces, 82 % of ±Y and 80 % of +Z, and 84 % of the front of each Sun-tracking wing (`eps.yaml`, `tcs.yaml`). A cell absorbs about 91 % of the sunlight that reaches it and turns about a fifth of it into electricity, which leaves the face as power rather than heat (Chapter 3).
- **The imager island.** The imager is bolted to the −Z face, which serves as its radiator (85 % Z-93, 15 % black aperture and baffle), and the pair is isolated from the frame by 0.04 W/K for the panel and 0.02 W/K for the imager, with a low-emittance back on the radiator. The cooler's 15 W and the bus electronics therefore do not raise the detector's heat sink (Chapters 8 and 10).
- **The battery on the cold wall.** The battery sits on standoffs on the +Y wall, coupled 0.25 W/K to that panel and 0.05 W/K to the frame, so it runs colder than the electronics and its thermostat cycles in cold cases.
- **Three heaters.** An 8 W battery heater with thermostat ON +5 °C / OFF +10 °C, a 4 W OBC survival heater at ON −10 °C / OFF −5 °C, and a 20 W iodine-reservoir heater with thermostat ON +85 °C / OFF +95 °C for the thruster's arcs (`tcs.yaml` heaters; a 12 W catalyst-bed heater before 4 December 2026). The FPA cooler is a separate controlled device holding the detector at a commandable setpoint, nominally −15 °C.

**Mass accounting.** The masses of the network nodes add up to 11.23 kg against the 12.0 kg dry mass of the spacecraft (`analysis/ch01_aft_bands.py`, computed with the former monopropellant module of 1.15 kg dry and excluding its 0.4 kg of propellant, which belonged to the wet mass of 12.40 kg). Since 4 December 2026 the iodine unit, 0.82 kg dry with 0.378 kg of iodine and a wet mass of 12.378 kg, makes the node sum 10.90 kg and the difference 1.10 kg, 9.17 % of the dry mass, of which `prop.yaml` holds 0.33 kg as unallocated margin (S1 Table 1.1). The figures that follow are those of the former module; with the iodine unit the missing mass as aluminium would add 985.6 J/K, 12.4 % of the 7933 J/K of the body nodes. The 0.77 kg difference, 6.42 % of the dry mass, is harness, fasteners, brackets and margin that the thermal model does not carry; the EOSAT-1 series baseline records it as a shared mass-accounting finding. Thermally it matters through the heat capacity: if the missing mass were aluminium it would add 689.9 J/K, 7.65 % of the 9013 J/K of the body nodes, and slow every transient by about that fraction. It does not change any orbit-average temperature. A thermal engineer should nevertheless know where every kilogram of the mass budget sits in the model, because a structure node that is 20 % too light gives eclipse swings that are 20 % too large.

### 1.4.3 Unit allowable ranges

The EOSAT-1 configuration holds monitoring limits (`mcs/limits.yaml`) but no allowable ranges, because limits are an operations product derived from allowables and the allowables live in the units' datasheets. The book records them as extension X1, with sources: the three in Table 1.1, the catalyst-bed hold range from the configuration, and the units still to be sourced (the S-band transceiver, the AOCS units and the deployable wings, for which the supplier's product page publishes no range [ENDURO-6U-DSA]). For the AOCS units and for S-band transmitters, Table A.7 in Appendix A gives the ranges that published datasheets of representative products state, by unit type, as a first check until EOSAT-1's own units are sourced. Each missing range is a gap that a real project would close at the system requirements review, and the problems at the end of later chapters ask the reader to estimate them.

### 1.4.4 Worked example 1.2: a requirement and verification matrix for the battery

**Inputs.** The BPX charge range 0 to +45 °C [BPX]; the battery monitoring limits yellow +2/+40 °C and red 0/+45 °C (`mcs/limits.yaml`, 0x0407); the battery heater, 8 W with thermostat ON +5 °C / OFF +10 °C (`tcs.yaml` heaters); the heater's authority $P/G$ = 8 W / 0.30 W/K = 26.7 K (NUMBERS H5); the GEVS duty-cycle rule (X2).

**Method.** Write the top-level battery thermal requirement, decompose it into the requirements a design and a verification plan can act on, and assign each a method and the chapter that produces the evidence.

**Result.** Table 1.2.

**Table 1.2** — Battery thermal requirements and verification matrix for EOSAT-1. Methods: A analysis, T test, R review of design, I inspection.

| ID | Requirement | Method | Evidence | Chapter |
|---|---|---|---|---|
| TCS-BAT-01 | The TCS shall maintain the battery between 0 °C and +45 °C whenever it is charging, in every mission phase from separation to end of life, in the hot and cold design cases. | A, T | Correlated network predictions with uncertainty; thermal-balance test cases | 11, 13, 14 |
| TCS-BAT-02 | The TCS shall maintain the battery between −20 °C and +60 °C at all times, including survival modes with the heater line unpowered. | A | Survival-case predictions | 11, 12 |
| TCS-BAT-03 | The battery heater shall have an authority of at least 15 K above the battery's passive temperature at the minimum bus voltage. | A, T | $P/G$ analysis; heater-on step in the thermal-balance test | 9, 13 |
| TCS-BAT-04 | The battery heater duty cycle shall not exceed 70 % in the worst cold operational case at the minimum bus voltage. | A, T | Network transient with thermostat; thermal-balance cold case | 9, 11, 13 |
| TCS-BAT-05 | The battery heater thermostat shall switch on at no less than +5 °C, so that it keeps at least 5 K between the switch-on temperature and the 0 °C charge limit, including sensor error. | R, T | Software and configuration review; functional test | 9, 15 |
| TCS-BAT-06 | The battery temperature sensor shall be accurate to ±0.5 K or better over −40 to +60 °C. | R, T | Datasheet review; calibration | 14 [EXTENSION X5] |
| TCS-BAT-07 | The battery heater shall be installed and wired to the power line given in the harness drawing. | I | Inspection record | 13 |

*[Source: BPX; GEVS §2.6.3.2.1.1, §2.6.4.1; `tcs.yaml`; `mcs/limits.yaml`; NUMBERS H5.]*

In the matrix, TCS-BAT-01 and TCS-BAT-02 separate the charge and discharge ranges, so that neither is weakened by the other. TCS-BAT-03 asks for 15 K of authority; the 8 W heater on 0.30 W/K of mount conductance gives 26.7 K, a margin of 11.7 K before voltage and line losses, which Chapter 9 accounts for. And TCS-BAT-05 states the cold margin in the form GEVS allows for fixed-setpoint heaters, which is the form the configured thermostat already meets: ON +5 °C is exactly 5 K above the 0 °C charge limit, so the requirement leaves no room for sensor error and Chapter 9 asks whether the setpoint should move up by the sensor accuracy.

**Sanity check.** Every requirement in the table traces to one of the two datasheet ranges or to a GEVS rule, and each has at least one method that produces a number. The monitoring limits are derived from these requirements for operations, and the red limits at 0 and +45 °C coincide exactly with the charge range, as a limit set derived from it should (difference 0.0 K at both ends, `analysis/ch01_aft_bands.py`).

---

## 1.5 How to use this book with the C2O tools and the simulator

Every number in this book that comes from a calculation is produced by a script in the volume's `analysis/` folder, named after its chapter (`ch01_aft_bands.py`, `ch02_eclipse_models.py`, and so on), and recorded with its inputs and an independent check in the chapter's number log. A reader can rerun any script with Python 3, NumPy, SciPy, Matplotlib and PyYAML; the scripts read the EOSAT-1 configuration in `sim/configs/eosat1/` directly, so a change to the configuration propagates to the book's numbers when the scripts are run again. Figures are drawn by one script each in `figures/scripts/` from the analysis outputs.

The C2O tools are small open-source Python packages in `tools/`. The shared core, `tools/c2o_core`, already provides constants, the EOSAT-1 configuration reader, orbit geometry (β angle, eclipse fraction for cylindrical and conical shadows, the flat-plate Earth view factor) and the book figure style, and the scripts of Chapters 2 to 4 use it. Two thermal tools are planned for this volume (TOOLS.md): `tools/thermnet`, a lumped-parameter network solver with orbit heat loads, heater sizing and test-model correlation, and `tools/viewfactor`, for configuration factors and radiative couplings. Neither exists yet; until they do, the chapters compute with their own scripts and say so.

The open simulator in `sim/` flies EOSAT-1 with the same 16-node network that this book analyses. Its thermal telemetry, parameters 0x0400 to 0x0409 (six panels, OBC, battery, FPA, catalyst bed) and the heater states and duty cycles that follow them, is what an operator would see in flight. Many problems in the book ask the reader to set up a case in the simulator, predict the result with a script, and compare. Where the book finds a limitation of the simulator's model (the wings do not exchange radiation with the body; the internal radiative couplings are set by hand; the power model uses a fixed cell temperature), it quantifies the effect and reports it as a finding rather than changing the simulator.

---

## Summary

A thermal control subsystem keeps every unit inside its allowable range in every phase and mode of the mission, using radiation and conduction only. The allowable range, read from the unit's datasheet as an allowable flight temperature, is the root of a chain: the calculated temperature must stay inside it by the model uncertainty (10 K before correlation, 5 K after), and the hardware is tested beyond it by the acceptance, qualification or protoflight margins. ECSS-E-ST-31C and GEVS express the same chain with different names, and for a protoflight unit both ask for test temperatures 10 K beyond the allowable range. Thermal requirements state a temperature, a condition and a criterion, and are verified mostly by analysis supported by test. Each thermal activity has a place in the ECSS phases, from environment and single-node estimates in Phase A to trending in Phase E.

For EOSAT-1 the bands of Table 1.1 already expose two findings: the OBC's red-high monitoring limit lies 5 K above the iOBC rating (S2-DR-01), and the unpowered imager falls 1.7 K below its survivable limit in a cold-season load shed (S2-DR-02). The battery's thermostat meets the GEVS rule for heater-controlled units with exactly the 5 K it allows.

---

## Problems

**1.1** Derive the calculated-temperature band for the TriScape100 imager's operating range with 10 K and with 5 K of uncertainty, and the same for its survivable range. Which band applies to the imager while it is switched off in a load shed?

**1.2** Rewrite each of these as a verifiable requirement: (a) "The OBC shall be kept cool." (b) "A heater shall keep the battery warm in eclipse." (c) "The imager shall operate between −25 and +65 °C."

**1.3** Assign a verification method (A, T, R, I) to each of the following and justify: (a) the −Z radiator shall be coated with Z-93 over at least 80 % of its area; (b) the OBC heater thermostat shall switch on at −10 °C; (c) the battery shall stay above 0 °C while charging in the cold design case; (d) the battery heater duty cycle shall stay below 70 % in the worst cold case; (e) the imager shall survive a 24 h load shed; (f) the heater power line shall be fused.

**1.4** Using Table 1.1 and `mcs/limits.yaml`, state by how many kelvin the OBC red-high and yellow-high limits sit above or below the iOBC's maximum allowable temperature, and propose a corrected pair consistent with the chain of §1.2.1.

**1.5** For the battery's charge range, list the ECSS acceptance and qualification ranges and the GEVS acceptance, protoflight and qualification ranges. Then apply the GEVS reduction of the cold test margin for fixed-setpoint heater control and give the protoflight cold test temperature.

**1.6** List the thermal deliverables you would bring to EOSAT-1's PDR and to its CDR, with one sentence each on what the reviewers will check.

**1.7** The thermal network carries 11.23 kg of the 12.0 kg dry mass. What share of the dry mass is unmodelled, and by what percentage would the body's heat capacity rise if that mass were added to the structure node as aluminium (c_p = 896 J/(kg K))?

**1.8** At system level, GEVS defines the protoflight condition for units without heater control as at least 15 °C beyond the predicted mission temperatures. Using the simulator's OBC extremes (+38.0 °C hot, −12.6 °C cold), give the system-level protoflight temperatures and compare them with the unit-level protoflight range.

### Answers

1.1 Operating: 0 to +40 °C (10 K), −5 to +45 °C (5 K). Survivable: −15 to +55 °C (10 K), −20 to +60 °C (5 K). The survivable band applies while the imager is unpowered.
1.2 Model answers: (a) "The TCS shall maintain the OBC between −25 and +65 °C in all operational modes and in the hot and cold design cases." (b) "The TCS shall maintain the battery above 0 °C whenever it is charging and above −20 °C at all times, in all phases from separation to end of life." (c) The range quoted is the survivable range: "The imager shall meet its performance specification between −10 and +50 °C and shall survive unpowered between −25 and +65 °C."
1.3 (a) I; (b) R (configuration and software) and T (functional test); (c) A supported by T (thermal balance); (d) A and T; (e) A (survival-case transient), possibly supported by a T cold soak; (f) I or R.
1.4 Red-high +70 °C is 5.0 K above +65 °C; yellow-high +60 °C is 5.0 K below it. A consistent pair is red-high +65 °C (the AFT) and yellow-high +60 °C (the post-correlation band edge) or +55 °C (the pre-correlation edge).
1.5 ECSS acceptance −5 to +50 °C; ECSS qualification −10 to +55 °C; GEVS acceptance −5 to +50 °C; GEVS protoflight −10 to +55 °C; GEVS qualification −15 to +60 °C. With the heater-controlled cold margin of 5 °C, the protoflight cold test temperature is −5 °C.
1.6 PDR: environment and design cases, requirements and margin policy, architecture and coating choices, first network predictions with 10 K uncertainty and the margin table, heater power allocation, verification approach. CDR: final design drawings and specifications, full predictions per case, heater duty cycles and energy, test predictions, test specification, updated margin table, open findings.
1.7 0.77 kg, 6.42 % of the dry mass; 689.9 J/K, 7.65 % of the 9013 J/K body capacity (former module). With the iodine unit: 1.10 kg, 9.17 %; 985.6 J/K, 12.4 % of 7933 J/K.
1.8 −27.6 °C and +53.0 °C, inside the unit-level protoflight range of −35 to +75 °C, so the system test does not drive the OBC to its unit protoflight extremes.
