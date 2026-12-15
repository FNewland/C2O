# Chapter 8 — Safety and Launch Safety for CubeSats

> **Recommended background.** Chapter 5 (FMECA, severity categories and their safety column) and Chapter 6 (fault trees and failure tolerance). ECSS-Q-ST-40C Rev.1 (safety) and ECSS-Q-ST-40-02C (hazard analysis) are the governing standards; the ECSS Level 2 training on the Q-40 branch summarises them. The CubeSat Design Specification (CDS) Rev. 14.1 is the interface specification most CubeSat dispensers and launch brokers start from. Volume V2, *Launch Interfaces and Procurement*, owns EOSAT-1's launch interface and its waiver of the CDS mass figure; volume S3, *Spacecraft Power Systems*, owns the battery design.

Dependability asks whether the spacecraft will do its job. Safety asks whether it will hurt anyone or anything while trying: the people who build and test it, the launch site, the launch vehicle, the other payloads in the dispenser, and the public. The two use some of the same tools (hazard analysis is a close relative of the FMECA, and failure tolerance is a statement about fault-tree cut sets), but safety has a different authority. The project decides how much dependability it can afford. The launch safety authority decides whether the spacecraft may be integrated at all, and its requirements are not negotiable in the way a reliability target is.

A CubeSat carries two stored energies that a launch safety engineer cares about immediately, a lithium-ion battery and, on many CubeSats, a pressurised propellant tank, plus RF transmitters and spring-loaded deployables that must stay inert until the spacecraft is clear of the launch vehicle. This chapter teaches the safety programme and the hazard analysis of the ECSS Q-40 branch, the failure-tolerance and inhibit rules that follow from them, the battery and pressure-vessel hazards, and the safety data package; it then audits EOSAT-1 against the CDS and finds one function that has fewer inhibits than the specification requires.

## Learning objectives

By the end of this chapter, you will be able to:

1. Run a hazard analysis per ECSS-Q-ST-40-02C and classify hazards by severity.
2. Apply the hazard-control order of precedence: design selection, automatic safety devices, containment, warning devices and procedures.
3. Verify the CubeSat Design Specification safety requirements: three RF inhibits, three deployable inhibits, deployment switch, remove-before-flight pin, battery protection, propulsion inhibits and hazardous materials.
4. Compute the stored energies of a CubeSat battery and pressure vessel and use them in the safety data package.
5. Write the safety data package summary for EOSAT-1 for its launch provider.

---

## 8.1 The ECSS safety programme

ECSS-Q-ST-40C Rev.1 requires a project to run a safety programme from Phase 0 to disposal: a safety organisation with access to project management, a safety programme plan, hazard analyses at each phase, safety requirements derived from them and flowed down, verification of those requirements, and safety reviews at which an approval authority accepts the results [ECSS-Q-ST-40C-R1]. The branch has two companion standards that this book uses: ECSS-Q-ST-40-02C for hazard analysis and ECSS-Q-ST-40-12C for fault tree analysis [ECSS-L2-Q40-2023].

Most of the design work follows from two rules of the standard. The first is the **failure-tolerance** rule. No single system failure or single operator error may have critical or catastrophic consequences, and no combination of two independent failures or operator errors may have catastrophic consequences; common-cause and common-mode failures count as single failures [ECSS-L2-Q40-2023]. A function whose failure is catastrophic must therefore be two-failure tolerant (2-FT) and one whose failure is critical one-failure tolerant (1-FT). The second is the **design for minimum risk** principle, which applies where failure tolerance cannot be achieved by redundancy: structures, pressure vessels, rotating equipment, stored-energy devices, mechanisms, flammable materials and materials compatibility. For these the project shows safety by design margins and controlled processes (structural safety factors under ECSS-E-ST-32-10C, fracture control under ECSS-E-ST-32-01C) [ECSS-L2-Q40-2023].

The ECSS training material also ties safety to function criticality: the highest severity among the hazardous events a function can cause defines its criticality, with criticality I for catastrophic and II for critical. Software that implements or controls such a function inherits a criticality category from it, which is how the safety analysis reaches the software product assurance of Chapter 14 [ECSS-L2-Q40-2023].

*[Source: ECSS-Q-ST-40C Rev.1; ECSS-L2-Q40-2023]*

For a CubeSat on a commercial rideshare, the "safety approval authority" is in practice the launch provider and the range, acting through the dispenser provider or the launch broker. Their requirements arrive as a user's guide, an interface control document and a list of range safety documents, and the CubeSat team answers them with a safety data package. The ECSS programme is still the right way to produce that package, because it makes the team find its hazards before the range asks.

## 8.2 Hazard analysis

### 8.2.1 The steps

The ECSS Q-40 training lists the steps of a hazard analysis in order [ECSS-L2-Q40-2023]: define the system; identify hazards and hazard scenarios; assign a severity to each; identify the functions involved and their criticality; apply hazard reduction (elimination, minimisation, control); identify the causes; identify safety-critical software; identify the controls and corrective actions; identify how each control will be verified; accept the residual risk; and document the result. The analysis is top-down, starting from hazard trees, and is repeated for each project phase: ground processing, launch and ascent, flight and, for spacecraft that return, re-entry.

**Identification** starts from the energy sources and hazardous materials on board, because almost every hazard is an uncontrolled release of one of them. For EOSAT-1 the list is short: electrical energy (the 100 Wh battery and the solar arrays when lit), chemical energy (the battery cells' electrolyte), mechanical energy (deployment springs, spinning reaction wheels), thermal energy (the thruster's 20 W reservoir heater, which holds the iodine at 80 to 110 °C, `prop.yaml`), high voltage (the thruster's grids), RF energy (the S-band transmitter and the UHF beacon) and hazardous materials (0.378 kg of solid iodine, any beryllium or cadmium-plated parts, any materials that outgas excessively). There is no pneumatic energy on the list: the iodine thruster has no pressurant and no pressure vessel. The monopropellant module the series carried until 4 December 2026 added a pressurised tank and a catalyst-bed heater above 180 °C, and §8.5.1 keeps it as a labelled worked example. A checklist of generic hazards, worked through for each phase, catches what the energy list misses: sharp edges, the mass of the spacecraft during handling, electrostatic discharge, contamination of other payloads.

**A hazard scenario** joins a cause to a hazardous event and a consequence: "the battery protection circuit fails closed during ground charging (cause); a cell is overcharged and enters thermal runaway (hazardous event); the cell vents and ignites, injuring the technician and damaging the facility (consequence)". Writing the scenario forces the analyst to name the event that the controls must stop.

### 8.2.2 Severity and the order of precedence

Severity is assigned to the consequence. ECSS-Q-ST-30-02C carries the safety meaning of the top two categories in the same table as the dependability meanings (Chapter 5, Table 5.1): **catastrophic** for loss of life, life-threatening or permanently disabling injury, loss of an interfacing crewed flight system, loss of launch-site facilities, or severe environmental effects; **critical** for temporarily disabling injury, major damage to interfacing flight systems, ground facilities or property, or major environmental effects [ECSS-Q-ST-30-02C]. For a CubeSat in a dispenser, "interfacing flight system" means the launch vehicle and the other payloads.

Hazard reduction follows an order of precedence (Figure 8.1). The preferred means is **design selection**: eliminate the hazard, or minimise it by choosing a design that stores less energy or fails safe, using failure tolerance, design for minimum risk and software criticality categories. If the hazard remains, the next preference is **automatic safety devices** (a protection circuit that opens on overcurrent, a relief valve), then **design to contain** (an enclosure that holds a venting cell), then **warning devices**, then crew escape and safe havens (for crewed systems), and last **special procedures** [ECSS-L2-Q40-2023]. The order matters because each step down relies more on people doing the right thing at the right time. A remove-before-flight pin is a hardware inhibit, but the rule that it is removed only at the right moment is a procedure, and procedures are the weakest control on the list.

![Figure 8.1](figures/out/fig_d4_08_1_precedence.png)

**Figure 8.1** — Hazard-control order of precedence, from the most preferred (design selection) to the least (special procedures).

*[Source: ECSS-L2-Q40-2023 (order of precedence), redrawn; `figures/scripts/fig_d4_08_1_precedence.py`]*

### 8.2.3 Hazard reports and their verification

Each hazard is documented in a **hazard report**. The ECSS training lists its contents [ECSS-L2-Q40-2023]: title; hazard type and manifestation; the hazard scenario with causes, hazardous events and consequences; the severity category; the propagation time from cause to consequence; the applicable safety requirements; the hazard reduction measures; the verification measures; the status (open or closed verifications, nonconformances, waivers); and approval. The propagation time is easy to overlook and often decides the design: a hazard that develops in milliseconds cannot be controlled by a ground operator, while one that develops over hours (a slow overcharge) can be controlled by a monitored procedure.

Verification is tracked to closure in a **safety verification tracking log**. Each control has a verification method (analysis, test, inspection or review of design), a responsible person, a reference to the evidence, and a status; the hazard report closes only when every control is verified. Nonconformances against safety requirements go through the nonconformance system of Chapter 15 with the safety authority on the review board.

## 8.3 Inhibits and fault tolerance

### 8.3.1 Independent inhibits

An **inhibit** is a design feature that physically interrupts the path between an energy source and a hazardous function: an open switch in a power line, a closed valve, a disconnected firing circuit. The failure-tolerance rule becomes an inhibit count. A function whose inadvertent operation is catastrophic needs three independent inhibits, so that two can fail and the third still holds; a critical one needs two. The CubeSat Design Specification applies the rule to the three functions a dispenser provider worries about:

- **RF transmission.** At least three independent RF inhibits to prohibit inadvertent transmission [CDS-R14.1, 2.3.7], and a timer is not counted as an independent inhibit [CDS-R14.1, 2.3.7.2].
- **Deployables.** At least three independent inhibits to prohibit the inadvertent release of any deployable structure [CDS-R14.1, 2.3.8].
- **Propulsion.** At least three inhibits to activation [CDS-R14.1, 2.1.4], with the propulsion system designed, integrated and tested to AFSPCMAN 91-710 Volume 3 [CDS-R14.1, 2.1.3].

*[Source: CDS-R14.1, clauses 2.1.3, 2.1.4, 2.3.7, 2.3.7.2, 2.3.8]*

Independence is the word that does the work. Three switches in series give two-failure tolerance only if no single cause can close all three: if they are driven by one software flag, one relay coil, or one control line, the three inhibits are one. The fault-tree view of Chapter 6 makes this quantitative. With three independent inhibits each failing closed with probability $q$, the probability of inadvertent operation is $q^3$; with a common cause that closes all three with probability $\beta q$, it becomes

$$P \approx \left[(1-\beta) q\right]^3 + \beta q ,$$

and the common term dominates. For an illustrative $q = 10^{-3}$, three independent inhibits give $10^{-9}$ and two give $10^{-6}$; with a common-cause fraction of 0.05, three inhibits give $5.00 \times 10^{-5}$, worse than two independent ones. The numbers are illustrative, since no source in this book gives a closure probability for a CubeSat switch, but the conclusion does not depend on them: an inhibit counts only if the analysis can show it does not share a cause with the others.

### 8.3.2 Deployment switches and the remove-before-flight pin

The CDS builds the inhibit chain from a small set of hardware features. The CubeSat's power system must be off from delivery to the launch vehicle until on-orbit deployment [CDS-R14.1, 2.3.1]. At least one deployment switch, actuated while the CubeSat sits in the dispenser and kept actuated the whole time it is there, cuts the power [CDS-R14.1, 2.3.2, 2.3.2.2]. A remove-before-flight (RBF) pin, inserted during ground handling, cuts all power to the satellite [CDS-R14.1, 2.3.5], and must protrude no more than 6.5 mm from the rail surface [CDS-R14.1, 2.3.5.2]. Two timing rules follow the switches: deployables wait at least 30 minutes after the deployment switches are released [CDS-R14.1, 2.4.4], and the CubeSat may not generate or transmit any signal earlier than 45 minutes after deployment [CDS-R14.1, 2.4.5], although it may power on at once [CDS-R14.1, 2.4.5.1].

The RBF pin and the deployment switches protect different phases. The pin is in place on the ground and is removed before the CubeSat goes into the dispenser, so it contributes nothing in the dispenser. The deployment switches are open (power cut) only while the dispenser holds them down. A CubeSat whose RF chain is inhibited by "RBF pin, deployment switch, software flag" therefore has, inside the dispenser, one hardware inhibit and one software state. The inhibit count has to be made for each phase separately, and the phase that matters to the dispenser provider is the one inside the dispenser.

Where a switch sits in the circuit matters as much as how many there are. The series baseline for EOSAT-1 has three separation switches, all held open by the dispenser: two in series in the positive line and one in the return, the ground leg, with the RBF pin in series with all three [EOSAT1_SERIES_BASELINE]. A switch in the return breaks the circuit for a fault the positive-line switches cannot stop, a short from the positive line to structure downstream of them, and some dispenser providers ask for it explicitly; the requirements for deployment from the International Space Station are understood to call for three independent inhibits with one in the negative leg (to be confirmed against the deployer's interface document; V2, *Launch Interfaces and Procurement*, owns the reading). The positive-line switches must also sit downstream of the point where the solar array joins the battery, or lit cells can power the bus around them (V2-DR-12).

### 8.3.3 Inhibits when the power system is bought

A team that buys its power system does not design the inhibit chain; it selects one. Catalogue power boards fix the architecture and offer variations on an option sheet. Among current products, one board's default is two separation switches, with a third switch and a break in the battery's low side as an ordering option; another provides a kill-switch input and an optional connector that breaks the ground leg. The product assurance consequences are of three kinds.

*The inhibit architecture is an option-sheet choice.* It is made when the board is ordered, often months before the launch provider is known. The order therefore has to be placed against the most demanding dispenser the project may use, or the choice has to be one that can be changed later without a new board. The as-ordered option sheet is a configuration item (D2, Chapter 6), and the incoming inspection of Chapter 15 verifies it by measurement: with the switches released and then actuated, continuity is checked across each one, including the return.

*The count is made on the board as delivered.* The audit of §8.7.2 is repeated on the vendor's schematic or block diagram for the ordered options, phase by phase. An inhibit that the datasheet names counts only if the documents show that it interrupts the path physically and shares no control with the others. Where the vendor will not release enough of the design to show independence, the project records the inhibit as claimed by the vendor and tests it at board level: each switch alone must hold the bus off with the others bypassed.

*The return-leg inhibit interacts with grounding.* A switch in the battery return isolates the battery's negative terminal only if no other path joins that terminal to the bus return. Any tie between a board's 0 V and the structure, through a mounting hole or a connector shell, on the battery side of the switch gives the return current a second path through the structure and defeats the inhibit. The grounding scheme therefore places the single tie between power return and structure on the load side of the return switch, and the isolation test with the switches open (§13.8) is the evidence that no other tie exists.

One rule follows for a stack that uses adapter boards to fit bought units to a common backbone: an adapter carries no inhibit. The switch lines of the chain run by harness, from the switches on the rails to the power board, where they can be inspected and where exchanging a board cannot re-route them.

*[Source: CDS-R14.1 2.3; series baseline (inhibit chain); vendor option sheets and datasheets as surveyed for the GenCube project, December 2026 (two products, not named; to be confirmed against the documents in force); GenCube build brief for the adapter rule]*

## 8.4 Batteries

### 8.4.1 Lithium-ion failure modes and thermal runaway

A lithium-ion cell stores its energy in electrodes separated by a thin porous polymer film soaked in a flammable organic electrolyte. Its dangerous failure is **thermal runaway**: an internal short (from a manufacturing defect, a dendrite grown during abusive charging, or mechanical damage), an external short, overcharge, or overheating raises the cell temperature until exothermic reactions inside it sustain themselves. The cell then vents hot, flammable gas and may ignite. In a pack, the heat of one cell can drive its neighbours into runaway, so the hazard for a pack is propagation.

The causes map onto controls in the order of Figure 8.1. Cell selection and screening (lot acceptance, capacity and impedance matching, inspection) reduce internal shorts. Protection circuits, the automatic safety devices of the list, stop overcharge, overdischarge and overcurrent; the CDS requires protection for charging and discharging that prevents unbalanced cell conditions [CDS-R14.1, 2.3.6]. Thermal design and heater control keep the cells inside their temperature range. Containment and spacing reduce propagation. The FMECA of Chapter 5 (rows EPS-04 and TCS-01) shows EOSAT-1's on-board layer: the battery heater is thermostat-controlled, and FDIR forces it off above 42 °C, powers the payload off above 50 °C, and the cascade model reduces the charge rate above 45 °C (`fdir.yaml`, `fault_propagation.yaml`).

### 8.4.2 Cell screening, protection and the 100 Wh line

EOSAT-1's battery is a 100 Wh pack (`eps.yaml: battery.capacity_wh`) with a nominal voltage of 28.8 V and an open-circuit range of 24.0 to 33.6 V, configured as eight cells in series and one string (8S1P, the configuration named in the `fdir.yaml` threshold comments). From those values:

- stored electrical energy $E = 100\ \mathrm{Wh} \times 3.6\ \mathrm{kJ/Wh} = 360$ kJ;
- capacity $100 / 28.8 = 3.47$ Ah;
- energy per cell $100 / 8 = 12.5$ Wh, at $28.8/8 = 3.60$ V nominal and $33.6/8 = 4.20$ V full charge.

The per-cell values are those of an 18650-format lithium-ion cell, which is a sanity check on the configuration: a 3.47 Ah cell at 3.6 V stores 12.5 Wh. The pack resistance in the simulator's battery model is 0.05 Ω (`eps.yaml: internal_r_ohm`), so a dead short across the full pack at 33.6 V is bounded by $33.6 / 0.05 = 672$ A and $33.6^2/0.05 = 22\,579$ W before wiring resistance and protection act. At that power the full stored energy would be released in 16 s; the bound is an upper limit for sizing the protection, and the real current would be lower, but it makes clear that a pack short must be interrupted within milliseconds, by hardware.

The configured 100 Wh is a rounded figure. S3, *Spacecraft Power Systems*, computes the nameplate energy from the cell data as 3.5 Ah × 3.6 V × 8 cells = 100.8 Wh, and the configuration rounds it down. The 0.8 Wh matters because of where the number 100 appears in the launch documents.

CDS Rev 14.1 mentions 100 Wh only in a note: the maximum capacity allowed for consumer lithium-ion batteries in airline carry-on baggage is 100 Wh per battery [CDS-R14.1, 2.1.5]. Read alone, that is transport guidance. The separate 6U CubeSat Design Specification, however, is understood to state the same figure as a requirement, total stored chemical energy not above 100 Wh, in its clause 3.1.5. EOSAT-1 is a 6U, so whether a limit applies depends on which document the dispenser provider invokes, and if the 6U specification's clause applies, the pack exceeds it by 0.8 Wh on its nameplate. The clause must be read in the specification itself and the position confirmed with the launch provider; this book has not read the 6U specification and does not rule on it. The series keeps the battery as it is and teaches the excess as a finding.

> **Design-review finding D4-DR-19 (battery energy against the 100 Wh figure).** *Finding.* The battery's nameplate energy is 100.8 Wh by S3's arithmetic (100 Wh as configured), 0.8 Wh above the 100 Wh figure that the 6U CubeSat specification is understood to make a requirement and that CDS Rev 14.1 gives as a transport note. *Analysis.* 3.5 Ah × 3.6 V × 8 = 100.8 Wh (S3 Chapter 6); `eps.yaml: capacity_wh` = 100.0. *Options.* (a) Read clause 3.1.5 of the 6U specification and the scope statement of Rev 14.1, and ask the launch provider which applies; (b) if the limit applies, request a deviation for 0.8 Wh, supported by the pack's protection and test evidence; (c) declare the usable energy in the recommended voltage window, which the datasheet gives as lower than the nameplate (S3-DR-03), if the provider accepts that basis; (d) change the pack. *Recommendation.* (a), then (b) or (c). The battery is not changed (owner ruling of 15 December 2026). *Owner.* S3 (series finding), with V2 for the launch provider and D4 for the safety data package.

A second threshold sits below the first. NASA's crewed-spaceflight battery standard, JSC 20793 Rev D, asks for an evaluation of single-cell thermal runaway and its propagation for batteries above 80 Wh built from cells above 80 Wh/kg, and a deployer on the International Space Station applies the same trigger [JSC-20793]. The standard binds on a deployment from the station; for a rideshare launch it is a statement of good practice that a range or a broker may ask a team to follow. Its acceptance tests for every flight battery are open-circuit voltage, mass, capacity, internal resistance, visual inspection, vibration and a vacuum or thermal-vacuum exposure, and for lots of commercial cells it asks for screening of every cell with removal of outliers. EOSAT-1's pack is above 80 Wh, so on a station deployment it would need the propagation evaluation.

The safety data package should state the capacity (configured and nameplate), the cell count, the cell type and lot, the screening performed and the transport classification, and it should carry the test evidence the launch provider's documents ask for. For a bought pack the evaluation dossier (Chapter 15) is where that evidence is collected: the vendor's qualification and acceptance reports, the cell lot and its screening record, the protection thresholds as tested, and the transport test certificate. The battery test standards a particular range calls up are listed in its user's guide and are to be confirmed there.

*[Source: CDS-R14.1 2.1.5 (note); 6U CubeSat Design Specification, clause 3.1.5 (not read for this book; to be confirmed against the specification and with the launch provider); JSC 20793 Rev D, 4.2.3, 5.1.5.1 and 6.4.3.3, as read for the GenCube launch survey of December 2026; S3 Chapter 6]*

## 8.5 Pressure vessels and propellants

### 8.5.1 Stored energy

A gas at pressure $p_0$ in a volume $V$ releases energy as it expands to the ambient pressure $p_a$. Two limits bracket the release. If the expansion is slow enough for the gas to stay at its initial temperature (isothermal), the work done is

$$E_{\mathrm{iso}} = p_0 V \ln\frac{p_0}{p_a} .$$

If it is fast enough that no heat is exchanged (adiabatic), the work is

$$E_{\mathrm{adi}} = \frac{p_0 V}{\gamma - 1}\left[1 - \left(\frac{p_a}{p_0}\right)^{(\gamma-1)/\gamma}\right] ,$$

with $\gamma$ the ratio of specific heats. A rupture is closer to adiabatic, and $E_{\mathrm{adi}} < E_{\mathrm{iso}}$ for every $\gamma > 1$. Both scale with $p_0 V$, which has units of energy and is the quickest order-of-magnitude check.

EOSAT-1's iodine thruster stores no pneumatic energy: its 0.378 kg of iodine is a solid whose vapour pressure is 0.041 kPa at 25 °C and 12.1 kPa even at the 113.7 °C melting point, and there is no pressurant (`prop.yaml`; S5 Chapter 16). The former monopropellant module, which the series carried until 4 December 2026, is the worked example of this section, with its values held as constants in `analysis/ch08_safety.py`. Its blowdown tank had a volume of 560 cm³, held 0.400 kg of LMP-103S (ADN-based) propellant at 1240 kg/m³, and was pressurised to 22.0 bar at the beginning of life. The pressurant is not named in the configuration; this book uses nitrogen, $\gamma = 1.4$ [EXTENSION X7]. The ullage is

$$V_0 = 560\ \mathrm{cm^3} - \frac{400\ \mathrm{g}}{1.240\ \mathrm{g/cm^3}} = 237.4\ \mathrm{cm^3} ,$$

so $p_0 V_0 = 522.3$ J, and the pneumatic energy at the beginning of life lies between 764 J (adiabatic) and 1608 J (isothermal). With helium ($\gamma = 5/3$) the adiabatic value would be 555 J; the isothermal value does not depend on the gas. Over the mission the propellant is expelled and the gas expands. For an isothermal blowdown $pV = p_0V_0$ stays constant, the gas fills the whole 560 cm³ when the tank is empty, and the pressure falls to $22.0 \times 237.4/560 = 9.33$ bar, which reproduces the configured end-of-life pressure (`prop.yaml: tank_pressure_eol_bar` = 9.33) and checks the ullage. Because the amount of gas is fixed, the stored energy falls only through the logarithm: at 9.33 bar it is 1160 J isothermal and 613 J adiabatic (Figure 8.2). Both limits go to zero at ambient pressure, as they must.

![Figure 8.2](figures/out/fig_d4_08_2_tank_energy.png)

**Figure 8.2** — Pneumatic energy that the former EOSAT-1 monopropellant tank (flown in the series until 4 December 2026; the iodine thruster has none) would release on expansion to 1 atm, against tank pressure over an isothermal blowdown from 22.0 bar to 9.33 bar. The shaded band lies between the adiabatic (nitrogen) and isothermal limits.

*[Source: `prop.yaml`; extension X7; values from `analysis/ch08_safety.py`; drawn by `figures/scripts/fig_d4_08_2_tank_energy.py`]*

With the former module the battery's 360 kJ was about 224 times the tank's isothermal 1608 J; with the iodine thruster the battery is the only stored energy of that kind on board. A tank, where a design has one, still needs its own treatment, because its failure mode (fragments and a release of propellant) is different and because pressure systems carry their own requirements: the CDS sends propulsion systems to AFSPCMAN 91-710 Volume 3 for design, integration and test [CDS-R14.1, 2.1.3]. That document, which this book has not yet verified, sets the classification of pressure vessels and their design and test factors; under ECSS, a pressure vessel is a design-for-minimum-risk item whose safety rests on margins, fracture control and proof testing [ECSS-L2-Q40-2023].

### 8.5.2 Iodine and green monopropellant handling

EOSAT-1's iodine is a solid, loaded into the thruster's porous matrix by the supplier before delivery, so the integrator and the launch site do no propellant loading. Iodine vapour is toxic and corrosive, and the unit releases it only when the reservoir is heated (80–110 °C) without a discharge; the hazard report (HZ-04) therefore controls hot tests and storage temperature, and the unit enters the safety data package as a hazardous-material declaration of 0.378 kg of solid iodine (S5 Chapter 16). The paragraphs below describe the former LMP-103S module, kept as the example of a liquid propellant that needs loading at the range.

LMP-103S is an ammonium dinitramide (ADN) blend used in monopropellant thrusters with a heated catalyst bed. Its hazard report treats it as a toxic and energetic liquid: loading is a hazardous operation with its own procedure, protective equipment and controlled area, and the loaded spacecraft is handled under the range's rules for fuelled payloads. On EOSAT-1 the thruster also needs its catalyst bed above 180 °C before firing (`prop.yaml: interlocks.catbed_min_c`), heated by a 12 W heater (`catbed_heater_w`), so the catalyst-bed heater is itself a thermal hazard on the ground and a power load in flight.

The propulsion inhibits are the richest set on the spacecraft, as the inhibit audit of Section 8.7.2 shows: the battery-to-bus chain, the `prop` power line held off by default (`eps.yaml: power_lines.prop: false`), two latching valves in series in the feed (`prop.yaml` publishes `latch_a_state` and `latch_b_state`) and a flow-control valve, and in software a two-step arm with a code (`arm_code: 0xA5C3`) that must be followed by the firing command within a 300 s window (`arm_window_s`), plus an interlock that refuses firing below spacecraft phase 6 (`interlocks.min_phase`). Counting only hardware that physically interrupts the path, the propulsion function has more than the three inhibits the CDS asks for, and the software arm adds protection against operator error. With the iodine thruster the hardware barriers are the battery-to-bus chain, the `prop` line held off by default, the reservoir heater and the power unit's high-voltage enable; S5 has still to show the last two independent of the line switch (S5-DR-14), so Table 8.2 counts three. The description above is the former module's.

## 8.6 Hazardous materials and the range-safety documents

The CDS sends hazardous materials to the same range document as propulsion: CubeSat hazardous materials must conform to AFSPCMAN 91-710 Volume 3 [CDS-R14.1, 2.1.6]. It also sets outgassing limits on materials, total mass loss of no more than 1.0 % and collected volatile condensable material of no more than 0.1 % [CDS-R14.1, 2.1.7], which protect the other payloads in the dispenser from contamination; Chapter 12 covers the materials list and the screening data. Among the operational requirements, every CubeSat component must re-enter with less than 15 J of energy [CDS-R14.1, 2.4.3.1], a ground-casualty rule that volume L2, *Space Sustainability*, treats with the disposal analysis.

The safety data package collects all of this for the launch safety authority. In ECSS terms it is a stand-alone package that keeps every safety datum traceable and is submitted to the launcher safety authority; it contains the system safety analysis, the supporting analyses, the safety risk assessments, the list of hazardous operations and their procedures, the safety-related requests for deviation and waiver, and the safety verification tracking log [ECSS-L2-Q40-2023]. For a rideshare CubeSat the launch broker usually supplies a template, and the ECSS contents map onto it directly.

## 8.7 EOSAT-1: the safety data package

### 8.7.1 Hazard list

Table 8.1 is EOSAT-1's preliminary hazard list for ground processing, launch and the first hour after deployment, the phases in which the spacecraft can harm something other than itself. Severity follows the ECSS safety definitions above; the controls are listed in the order of precedence.

**Table 8.1** — EOSAT-1 preliminary hazard list (ground processing to first hour after deployment).

| ID | Hazard (energy source) | Phase | Worst consequence | Severity | Principal controls |
|---|---|---|---|---|---|
| HZ-01 | Battery thermal runaway (360 kJ electrical, plus chemical) | Ground charging, storage, launch | Injury to personnel; fire in facility or dispenser | Catastrophic | Cell screening; protection circuit (CDS 2.3.6); RBF and deployment switches; charge procedure with monitored limits; containment |
| HZ-02 | Battery external short (bound 672 A) | Integration, harness mating | Burns; damage to spacecraft and GSE | Critical | Fused GSE; RBF in place during mating; insulated tools; connector keying |
| HZ-03 | Tank rupture | — | — | — | Retired 4 December 2026: the iodine thruster has no pressurised tank (iodine vapour ≤ 12.1 kPa at 113.7 °C, S5 Chapter 16). The former module's 764–1608 J tank is kept in §8.5 as a worked example |
| HZ-04 | Iodine release (0.378 kg solid, loaded by the supplier) | Storage, integration, thermal test | Exposure of personnel to iodine vapour; corrosion and contamination of nearby hardware | Critical | Unit sealed and loaded before delivery; reservoir heater off outside test; hazardous-material declaration; ventilation and protective equipment during hot tests |
| HZ-05 | Inadvertent thruster firing | Dispenser, first hour | Damage to launch vehicle or other payloads (0.80 mN, 1100 V grids) | Catastrophic | Battery-to-bus chain; `prop` line off; reservoir heater off; power-unit high-voltage enable; arm code and phase interlock |
| HZ-06 | Inadvertent RF transmission (S-band 2 W; UHF 1 W) | Dispenser, first 45 min | Interference with the launch vehicle or other payloads; regulatory breach | Catastrophic (range classification) | Battery-to-bus chain; `ttc_tx` line off; transmit timers; see D4-DR-07 |
| HZ-07 | Inadvertent deployment (wings, patches, UHF dipole, magnetometer boom) | Dispenser | Jam in dispenser; damage to neighbours | Catastrophic (range classification) | Battery-to-bus chain; burn-wire enable switch (X8); 30-minute wait |
| HZ-08 | Reservoir heater (80–110 °C) and grid high voltage (about 1100 V, assumed) | Ground test | Burns; electric shock; iodine release if over-heated | Critical | `prop` line off by default; test procedure; temperature telemetry |
| HZ-09 | Outgassing and contamination | Dispenser, orbit | Contamination of other payloads' optics | Critical | Materials list against CDS 2.1.7 limits (Chapter 12); bake-out |

*[Source: CDS-R14.1; ECSS-L2-Q40-2023; values from `eps.yaml`, `prop.yaml`, `ttc.yaml` and `analysis/ch08_safety.py`; severity assignments are this book's]*

The RF and deployment hazards are marked as range classifications because the CDS's three-inhibit requirement treats them as catastrophic: three inhibits is the two-failure-tolerance rule of Section 8.1, and that rule is reserved for catastrophic consequences.

### 8.7.2 Inhibit audit

EOSAT-1's configuration models the software side of its inhibits: it starts in the bootloader with all deployables stowed (`mission.yaml: start_in_bootloader: true`), every switchable power line defaults off, including `ttc_tx`, `payload` and `prop` (`eps.yaml: power_lines`), the transmitter and power amplifier switch off automatically 300 s after the last accepted telecommand (`manual/05_ttc.md` §2.2), and the propulsion system needs the arm code. The configuration has no hardware switches. Extension X8 adds the hardware chain the CDS requires, and since 15 December 2026 it is the chain of the series baseline, which V2 defines: the RBF pin and three separation switches between the battery and the bus (SW-A and SW-B in series in the positive line, downstream of the junction of battery and array, and SW-C in the return), and a burn-wire enable switch on the PDM. An earlier issue of X8 had two switches, both in the positive line. Figure 8.3 draws the result, and Table 8.2 counts the independent hardware inhibits that hold in the dispenser for each hazardous function.

![Figure 8.3](figures/out/fig_d4_08_3_inhibits.png)

**Figure 8.3** — EOSAT-1 inhibit schematic: the battery-to-bus chain of extension X8 (RBF pin, separation switches SW-A and SW-B in the positive line and SW-C in the return), the power lines of `eps.yaml` with their defaults, and the loads behind them.

*[Source: `eps.yaml: power_lines`; `ttc.yaml`; `prop.yaml`; extension X8; drawn by `figures/scripts/fig_d4_08_3_inhibits.py`]*

**Table 8.2** — Inhibit audit for EOSAT-1 inside the dispenser (RBF pin removed). Only hardware that physically interrupts the path is counted; timers and software states are listed separately.

| Function | Hardware inhibits in the dispenser | Count | Software states and timers (not counted) | CDS requirement | Result |
|---|---|---|---|---|---|
| S-band transmission | SW-A; SW-B; SW-C (return); `ttc_tx` line switch (default off) | 3 counted (4 listed) | bootloader start; TX auto-off 300 s | 3 (2.3.7) | Meets with the three separation switches; the line switch is a further barrier |
| UHF beacon transmission | SW-A; SW-B; SW-C (return) | 3 | `beacon_tx_on` default true; separation timer | 3 (2.3.7) | Meets by count; no inhibit of a different kind (D4-DR-07) |
| Deployables | SW-A; SW-B; SW-C (return); burn-wire enable switch (X8) | 3 counted (4 listed) | deploy commands not issued before the timer | 3 (2.3.8) | Meets |
| Propulsion | SW-A; SW-B; SW-C (return); `prop` line switch; reservoir heater off; power-unit HV enable | 3 counted (6 listed) | arm code within 300 s; phase ≥ 6 interlock | 3 (2.1.4) | Meets with the three separation switches; the heater and HV enable count only once S5-DR-14 shows them independent of the line switch |

*[Source: CDS-R14.1; `eps.yaml`, `ttc.yaml`, `prop.yaml`, `mission.yaml`; extension X8; audit in `analysis/ch08_safety.py`]*

The beacon row is where the audit has least in hand. The UHF beacon is a separate radio on the non-switchable `ttc_rx` line (`ttc.yaml: beacon.eps_line: ttc_rx`), chosen so that it shares no single point with the S-band chain: no `ttc_tx` switch, no power amplifier line, no deployable patch. That independence is what makes it useful in operations (Chapter 6, Problem 6.6), and it also means that the three separation switches are the only hardware between the battery and the beacon in the dispenser. Its transmit enable is a software state (`beacon_tx_on`, default true in the model), and the separation timer is a timer, which CDS 2.3.7.2 excludes. With the two-switch chain of the earlier X8 the beacon had two inhibits against three required; with the series chain it has three and meets the count. Every other function in Table 8.2 has at least one further barrier of a different kind behind the switches. The beacon has none, so the common cause that V2 identifies in the switches (all three on the −Z rail feet, released together if the spacecraft lifts off the dispenser face, V2-DR-08) bears on the beacon first.

**Design-review finding D4-DR-07 (UHF beacon RF inhibits).** *Finding.* In the dispenser, the UHF beacon transmitter is held off by the three separation switches of the series chain and by nothing else: it meets the count of CDS 2.3.7, with no inhibit of a different kind behind the switches and a transmit enable that defaults to on. As first raised, against the two-switch chain of the earlier X8, the finding was a shortfall of one inhibit; the third switch of the series chain, the first of the options then listed, closed that shortfall. *Analysis.* Inhibit audit of Table 8.2 from `eps.yaml`, `ttc.yaml` and X8; V2-DR-08 for the common cause. *Options.* (a) Accept the three switches and carry the common cause under V2-DR-08; (b) move the beacon's supply to its own switchable line, held off by default and enabled after the 45-minute wait, keeping it separate from `ttc_tx` so that it still shares nothing with the S-band chain; (c) add a hardware transmit-enable on the beacon itself, driven by a circuit independent of the separation switches. Option (b) keeps the beacon's operational independence and adds a barrier where the hazard is. The series baseline records a related finding owned by volumes V1 and V2: EOSAT-1's 30-minute separation timer (`simulation.yaml: phases.separation_timer_s` = 1800 s) is 15 minutes short of the CDS 45-minute rule for the first transmission [CDS-R14.1, 2.4.5], so any change made under D4-DR-07 should also set the beacon's enable time.

### 8.7.3 Stored energy and battery summary

**Table 8.3** — EOSAT-1 stored-energy summary for the safety data package.

| Quantity | Value | Basis |
|---|---|---|
| Battery capacity and configuration | 100 Wh as configured (nameplate 100.8 Wh by S3's arithmetic, D4-DR-19), 8S1P, 28.8 V nominal, 24.0–33.6 V | `eps.yaml`; S3 Chapter 6 |
| Battery stored electrical energy | 360 kJ | 100 Wh × 3.6 kJ/Wh |
| Battery capacity in ampere-hours | 3.47 Ah | 100 Wh / 28.8 V |
| Energy per cell | 12.5 Wh at 3.60 V nominal, 4.20 V full charge | 8 cells in series |
| Short-circuit bound at full charge | 672 A, 22 579 W | 33.6 V, 0.05 Ω model resistance |
| Propulsion pressure system | None: 0.378 kg solid iodine; vapour 6.0 kPa at 100 °C, 10.0 kPa at the 110 °C limit, 12.1 kPa at the 113.7 °C melting point; no pressurant | `prop.yaml`; S5 Chapter 16 |
| Hazardous material declared | 0.378 kg iodine (corrosive, harmful), solid in the thruster's matrix | `prop.yaml`; V2 Chapter 12 |
| *Former module (until 4 December 2026), kept as the worked example of §8.5.1* | *tank 560 cm³, 237.4 cm³ ullage at BOL, 22.0 → 9.33 bar; pneumatic energy 764–1608 J at BOL, 613–1160 J at EOL; battery/tank ratio 224* | *`analysis/ch08_safety.py` (held constants), X7* |

*[Source: `eps.yaml`, `prop.yaml`; extension X7; `analysis/ch08_safety.py` (all computed values); NUMBERS.md H6 for the former module's BOL values; iodine vapour pressures from the design note EOSAT1_IODINE_BASELINE.md §7]*

### 8.7.4 The safety data package summary

The summary that goes to the launch broker for EOSAT-1, in the order of the ECSS contents of Section 8.6:

1. **System description.** 6U Earth-observation CubeSat, 12.378 kg wet (above the CDS 6U figure of 12.00 kg; the series baseline carries it as a waiver, owned by V2, within the 6UXL slot limit), 100 Wh lithium-ion battery, iodine gridded-ion thruster with 0.378 kg of solid iodine (hazardous material; no pressure vessel), S-band transmitter at 2 W RF and UHF beacon at 1 W RF, and four kinds of deployable (solar wings, S-band patches, UHF dipole, magnetometer boom).
2. **Hazard analysis.** Table 8.1 with a hazard report per hazard; severity per ECSS-Q-ST-40-02C.
3. **Inhibits.** Table 8.2 with the circuit diagram of the battery-to-bus chain and each line switch; the independence argument for each inhibit (separate actuators, no shared control signal), including the return-leg switch and the grounding scheme that keeps it effective (§8.3.3); the open items D4-DR-07 and V2-DR-08.
4. **Battery.** Cell type, lot and screening; protection circuit description and its test evidence (overcharge, overdischarge, short-circuit); thermal control and FDIR limits (Chapter 5, EPS-04); the stored energy of Table 8.3, with the nameplate energy and the position on the 100 Wh figure (D4-DR-19); transport classification.
5. **Pressure system and hazardous materials.** EOSAT-1 has no pressure system since the change to the iodine thruster; the package states that, with the vapour-pressure argument, and declares the 0.378 kg of solid iodine and the lithium-ion cells as hazardous materials with their handling precautions. A chemical module would need tank design data, maximum expected operating pressure, proof and leak test results, pressurant and propellant, loading procedure and hazardous-operations list, in compliance with AFSPCMAN 91-710 Volume 3 as the CDS requires.
6. **Hazardous materials.** Propellant safety data; materials list against CDS 2.1.6 and 2.1.7 (Chapter 12).
7. **Timing.** Deployment wait and first-transmission time against CDS 2.4.4 and 2.4.5, with the open V1/V2 finding on the 45-minute rule.
8. **Verification tracking log.** Every control with method, evidence and status; open items, waivers and deviations listed.

## Summary

- The ECSS safety programme finds hazards by energy source and phase, assigns severity to consequences, controls hazards in an order of precedence that prefers design over procedure, and documents each in a hazard report verified to closure.
- No single failure may be critical or catastrophic and no two catastrophic; common causes count as single failures. For CubeSats this becomes three independent inhibits on RF transmission, deployables and propulsion (CDS 2.3.7, 2.3.8, 2.1.4), with timers not counted.
- EOSAT-1 stores 360 kJ in its battery; its iodine thruster stores no pneumatic energy. The former module's tank held 764 to 1608 J at the beginning of life, 224 times less than the battery, and its ullage computation reproduces the 9.33 bar end-of-life pressure.
- The inhibit audit with extension X8 shows that the S-band transmitter, the deployables and the propulsion system meet the CDS counts, and that the UHF beacon, on the non-switchable `ttc_rx` line, meets the count with the three separation switches of the series chain (two in the positive line, one in the return) and has no barrier of another kind behind them (D4-DR-07).
- The battery's nameplate energy, 100.8 Wh, is 0.8 Wh above the 100 Wh figure that the 6U specification is understood to make a requirement; the clause is to be read and the position confirmed with the launch provider (D4-DR-19). Above 80 Wh, JSC 20793 asks for a thermal-runaway propagation evaluation on a station deployment.

## Problems

**8.1** Write a hazard list for EOSAT-1's ground processing from delivery of the flight model to integration in the dispenser, organised by energy source. For each hazard give the phase, the worst consequence and the ECSS severity.

**8.2** Show, using the fault-tree notation of Chapter 6, that three independent inhibits in series give two-failure tolerance against inadvertent transmission. If each inhibit fails closed with probability $10^{-3}$, compute the probability of inadvertent transmission with two and with three independent inhibits, and with three inhibits sharing a common cause of β = 0.05.

**8.3** A 2-litre tank holds helium at 10 bar. Compute its isothermal and adiabatic stored energy for expansion to 1 atm, and compare with the former EOSAT-1 tank of §8.5.1.

**8.4** An 8-cell pack is to fly on a rideshare. One cell can be driven into thermal runaway by an internal short. What test evidence would you offer the launch provider to show that runaway does not propagate to the other cells, and what design features would you show?

**8.5** Write the hazard report for the iodine in EOSAT-1's thruster during integration and launch-site storage (corrosive vapour from a warm reservoir; condensation on cold optics), and, for comparison, for the former module's LMP-103S propellant during loading, with all the fields of Section 8.2.3, including the propagation time.

**8.6** Map each CDS requirement used in this chapter (2.1.3, 2.1.4, 2.1.6, 2.1.7, 2.3.1, 2.3.2, 2.3.5, 2.3.6, 2.3.7, 2.3.8, 2.4.4, 2.4.5) to a verification method (analysis, test, inspection, review of design) and to the evidence you would put in the verification tracking log.

**8.7** Compute EOSAT-1's battery capacity in ampere-hours, the energy per cell and the cell voltages at nominal and full charge, and check that they are consistent with an 18650-format cell.

**8.8** What changes in EOSAT-1's safety case if it is deployed from the International Space Station instead of a free-flyer dispenser? Consider the severity of each hazard in Table 8.1 and the battery requirements of a crewed vehicle.

### Answers

**8.1** Open answer; the list should include at least HZ-01 to HZ-04 and HZ-08 of Table 8.1, plus handling (mass 12.378 kg), iodine vapour from a warm reservoir and electrostatic discharge.

**8.2** Cut set of size three; two independent: $10^{-6}$; three independent: $10^{-9}$; three with β = 0.05: $5.00 \times 10^{-5}$.

**8.3** $pV$ = 2000 J; isothermal 4579 J; adiabatic (helium) 1799 J. About 2.85 times the former EOSAT-1 tank's isothermal 1608 J.

**8.4** Open answer: a propagation test on a representative pack with one cell triggered (heater or nail), temperature records of the neighbours, cell spacing or barriers, venting path, and the protection circuit's response.

**8.5** Open answer.

**8.6** Open answer. Typical: 2.3.7, 2.3.8, 2.1.4 by review of design plus inspection and functional test of each inhibit; 2.3.5 by inspection and test; 2.1.7 by review of the materials list against outgassing data.

**8.7** 3.47 Ah; 12.5 Wh per cell; 3.60 V nominal, 4.20 V full charge; consistent with an 18650-format cell of about 3.5 Ah.

**8.8** Open answer: the crewed vehicle makes damage to it a catastrophic consequence, so more hazards need two-failure tolerance, and the battery must meet the crewed-vehicle battery requirements of the deployer's provider.

## References

1. ECSS, *Space product assurance — Safety*, ECSS-Q-ST-40C Rev.1, 15 February 2017. [ECSS-Q-ST-40C-R1] https://ecss.nl/standard/ecss-q-st-40c-rev-1-safety-15-february-2017/
2. ECSS, *Space product assurance — Hazard analysis*, ECSS-Q-ST-40-02C, 15 November 2008. [ECSS-Q-ST-40-02C] https://ecss.nl/standard/ecss-q-st-40-02c-hazard-analysis/
3. ECSS, *ECSS Training Level 2 — Q40 Safety* (training slides), September 2023. [ECSS-L2-Q40-2023] https://ecss.nl/wp-content/uploads/2023/09/ECSS-Training-L2-Q40_Safety-(2023-09).pdf
4. ECSS, *Space product assurance — Failure modes, effects (and criticality) analysis (FMEA/FMECA)*, ECSS-Q-ST-30-02C, 6 March 2009. [ECSS-Q-ST-30-02C] https://ecss.nl/standard/ecss-q-st-30-02c-failure-modes-effects-and-criticality-analysis-fmeafmeca/
5. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, February 2022. [CDS-R14.1] https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf
6. ECSS, *Space product assurance — Fault tree analysis — Adoption notice ECSS/IEC 61025*, ECSS-Q-ST-40-12C, 31 July 2008. [ECSS-Q-ST-40-12C] https://ecss.nl/standard/ecss-q-st-40-12c-fault-tree-analysis-adoption-notice-ecssiec-61025
7. NASA Johnson Space Center, *Crewed Space Vehicle Battery Safety Requirements*, JSC 20793 Rev D, March 2017. [JSC-20793] https://ntrs.nasa.gov/api/citations/20170009182/downloads/20170009182.pdf (as read for the GenCube launch survey, December 2026; to be re-verified)
8. [EOSAT1_SERIES_BASELINE] Editor's register of series-wide EOSAT-1 decisions, `books/kit/EOSAT1_SERIES_BASELINE.md` (inhibit chain and battery energy lines added 15 December 2026).
