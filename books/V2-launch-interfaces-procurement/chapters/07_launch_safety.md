# Chapter 7 — Launch Safety and the Safety Data Package

> **Recommended background.** Chapter 5 (the ICD and the deliverables timeline). *Concurrent Spacecraft Design* (D1), the chapter on FMECA and fault protection. ECSS-Q-ST-40C Rev.1 *Safety*; NASA-STD-8719.24 *NASA Payload Safety Requirements*. Chapters 8 (batteries), 9 (pressure systems) and 10 (inhibits) go deeper into the three hazard families introduced here; D4 (*Product Assurance and Reliability*) covers hazard analysis as a method.

Before a launch provider lets a spacecraft near its rocket, it wants to be satisfied that the spacecraft cannot hurt the people who handle it, the launcher that carries it, or the other spacecraft beside it. The customer demonstrates this through a body of evidence called the safety data package: a declaration of the hazardous systems on board, an analysis of each hazard with its causes and the controls that prevent it, and the verification that each control works. The range reviews it, comments on it, and either approves the spacecraft or asks for changes.

For a CubeSat the hazards are few but real: a lithium-ion battery that holds hundreds of kilojoules, a pressure vessel and a toxic propellant if the spacecraft has propulsion, transmitters that could interfere with the launcher or burn a technician at close range, and springs and burn wires that could deploy something inside a closed dispenser. This chapter explains how each is analysed and controlled, how severity sets the number of independent inhibits a control needs, and how the hazard reports are written and assembled. The worked example builds EOSAT-1's hazard list and three hazard reports, computes the fault tolerance of each release path, and finds a common-cause weakness in the separation-switch architecture that the inhibit count alone does not show.

## Learning objectives

By the end of this chapter, you will be able to:

1. Identify the hazards a CubeSat presents to the launcher, the other payloads and the ground crew, and compute the stored energy or power density that characterises each
2. Assign a severity to a hazard and derive the fault tolerance its controls must achieve, distinguishing hazards controlled by inhibits from hazards controlled by design for minimum risk
3. Count the independent inhibits on a release path as the size of its minimum cut set, and recognise common-cause failures that make apparently independent inhibits dependent
4. Write a hazard report with causes, controls, verifications and status
5. Assemble a safety data package and place its parts on the launch provider's schedule

---

## 7.1 Why the launch provider cares

### 7.1.1 Who can be hurt

A spacecraft on a rideshare meets three groups of potential victims. The **ground crew** handle it in the integrator's clean room, at the payload processing facility and on the pad, often within arm's length of a charged battery or a fuelled tank. The **launcher** carries it through ascent; a battery fire, a tank burst or a deployment inside the fairing could damage the vehicle or its avionics. The **other payloads** sit in the same dispenser or on the same plate, and stay close to it for minutes to hours after separation; a spacecraft that transmits too early, fires a thruster or sheds a part can harm them.

The launch provider answers to the range, which in turn answers to the state that licenses the launch. A CubeSat therefore meets range-safety rules even though it never sees the range directly. The SpaceX rideshare guide requires customers to meet the range user's manual (SSCMAN 91-710, formerly AFSPCMAN 91-710) for mechanical, electrical, fluid and pressurant, lifting, ordnance, RF and ground-support-equipment design and operation, with SpaceX acting as the customer's liaison to the range [SXRPUG]. The CubeSat Design Specification flows the same manual down for pyrotechnics, propulsion and hazardous materials [CDS14]. NASA's payload safety standard sets out the same discipline for payloads on expendable launchers, adapted from the US Air Force range requirements [NSTD871924].

*[Source: [SXRPUG] §11.1; [CDS14] §2.1.2, §2.1.3, §2.1.6; [NSTD871924]]*

### 7.1.2 What counts as hazardous

The rideshare guide groups the systems and operations it treats as hazardous: ordnance operations; pressurised systems with a safety factor below 4 to 1; lifting operations; toxic or hazardous materials; high-power RF and laser systems; and batteries [SXRPUG]. Each needs safety approval, and each hazardous operation at the launch site needs a procedure approved by both the provider and the range before it is carried out [SXRPUG].

The list says something about the CubeSat case at once. Every CubeSat has a battery, so every CubeSat has at least one hazardous system to declare. A CubeSat propulsion tank designed to a burst factor of 2.0 (Chapter 9) sits below the 4 to 1 factor, so it is a hazardous pressurised system even if its stored energy is small. A CubeSat transmitter of a few watts falls outside the range's high-power RF class, yet the turn-on rules of the CDS and the guide still apply to it, because the concern there is interference with the launcher and its passengers.

### 7.1.3 Safety and mission success

Safety in this sense is about harm to others. A design that makes the spacecraft safe for the launcher may reduce its own chance of success: a third inhibit in the power path is one more part that can fail open after separation and leave the spacecraft dead. The range does not weigh this trade; it asks for the controls the hazard needs. The spacecraft team weighs it, and the usual answer is to choose control architectures that fail safe for the launcher and are tested well enough to fail rarely for the mission (Chapter 10).

---

## 7.2 Hazard sources on a CubeSat

### 7.2.1 Stored electrical and chemical energy: the battery

A lithium-ion battery stores its energy chemically and releases it as electrical energy through a controlled reaction. Under abuse (overcharge, external short, internal short, crushing, overheating) a cell can enter thermal runaway, in which its own heat drives further exothermic reaction, venting flammable electrolyte and, at worst, igniting it and spreading to neighbouring cells. Chapter 8 covers the failure modes in detail. For the hazard analysis the scale is set by the energy stored:

$$E_{bat}=E_{Wh}\times 3600$$

EOSAT-1's 100 Wh BPX pack holds 360 kJ when full and 324 kJ at the 90 % state of charge it carries at separation [`eps.yaml`; `simulation.yaml`]. Revision 14.1 of the CDS mentions, in a note, the 100 Wh that airline rules allow for a passenger's consumer lithium-ion battery [CDS14]. The 6U specification that preceded it makes the same figure a requirement on total stored chemical energy [CDS6U 3.1.5, as read for this edition], and the threshold recurs in transport regulations. Chapter 8 takes up what that means for EOSAT-1's pack (finding V2-DR-21).

### 7.2.2 Stored mechanical energy: pressure and springs

A gas under pressure stores energy that a burst releases as a blast wave and fragments. For an ideal gas expanding isentropically from pressure $p$ and volume $V$ to atmospheric pressure $p_a$,

$$E=\frac{pV}{\gamma-1}\left[1-\left(\frac{p_a}{p}\right)^{(\gamma-1)/\gamma}\right]$$

Chapter 9 derives this and applies it; for EOSAT-1's nitrogen-pressurised ullage at the 24.86 bar MEOP the result is 863 J (H2d). The battery holds 375 times as much energy at separation as the pressurant does, yet the pressure vessel is treated as at least as serious a hazard, because a burst releases its energy in microseconds as a blast and fragments, while a battery fire releases its energy over seconds to minutes. Severity depends on the mechanism as well as the joules.

Springs that deploy antennas, booms and solar wings store far less energy (tens of millijoules to a few joules), but a deployment inside a closed dispenser can jam the dispenser and stop it releasing the other spacecraft in it.

### 7.2.3 Chemicals: propellants and other hazardous materials

Propellants are hazardous by toxicity, flammability or reactivity, and their handling at the launch site is a hazardous operation in its own right. A green monopropellant of the ammonium dinitramide (ADN) family, which EOSAT-1 carried until 4 December 2026 (0.400 kg), is less toxic than hydrazine but is still toxic and flammable and is loaded under a hazardous procedure (Chapter 9). EOSAT-1 now carries 0.378 kg of solid iodine in its thruster (`prop.yaml`): corrosive and harmful, subliming slowly at room temperature, loaded by the thruster's supplier and declared as a hazardous material rather than handled as a propellant at the launch site. Other hazardous materials on a CubeSat include battery electrolyte, adhesives and some coatings; the CDS requires hazardous materials to conform to the range manual [CDS14], and the rideshare provider's licensing certificate requires the customer to have declared hazardous materials and quantities against the US hazardous materials table [SXRPUG].

### 7.2.4 Radio frequency

A transmitter is hazardous in two ways. At close range its field can heat tissue or ignite ordnance; at any range its emission can interfere with the launcher's own radios and with other spacecraft. The power density at distance $r$ in the far field of an antenna with EIRP $P_{EIRP}$ is

$$S=\frac{P_{EIRP}}{4\pi r^2}$$

For EOSAT-1's S-band chain at its highest commandable level (5.0 W into 3 dBi, an EIRP of 9.98 W), the density at 1 m is 0.794 W/m²; at the nominal 2.0 W it is 0.318 W/m², and for the 1.0 W UHF beacon into a 0 dBi dipole it is 0.08 W/m². These are modest numbers; the range's personnel-exposure limits apply, and the more important control is procedural. The rideshare guide prohibits open-air RF checkouts at the launch site and prohibits RF transmission from mating until after separation [SXRPUG], and the CDS requires three independent RF inhibits and no signal for 45 minutes after deployment [CDS14].

*[Source: `analysis/ch07_safety.py`; `ttc.yaml`; [SXRPUG] §9.5.2, §4.1.7.3; [CDS14] §2.3.7, §2.4.5]*

### 7.2.5 Deployables and detached parts

Deployables are hazardous while integrated (premature deployment inside the dispenser) and just after separation (deployment close to the launcher or another spacecraft). The CDS requires deployables to wait at least 30 minutes after the deployment switch is activated [CDS14]; the rideshare guide asks attitude manoeuvres and appendage deployments to wait at least 120 seconds after separation, and prefers two independent deployment actuators on separate circuits where the launch side commands deployments [SXRPUG]. Detached parts are a debris hazard to other payloads: the CDS requires all parts to remain attached during launch, ejection and operation [CDS14].

### 7.2.6 Propulsive events after separation

A spacecraft that fires its thruster near the upper stage or another payload could collide with it. The rideshare guide forbids payload propulsion within 1 km of co-payloads and asks for secondary deployments and propulsive manoeuvres to wait at least seven days after separation, with any manoeuvre in that period coordinated for collision analysis [SXRPUG]. For EOSAT-1 the propulsion system's arm interlock requires the nominal mission phase (phase 6), which the LEOP manual places at T+48 to 72 hours; the gap to seven days is closed by an operational constraint (Chapter 2 and Chapter 10).

---

## 7.3 Severity, fault tolerance and inhibits

### 7.3.1 Severity

Safety standards rank the consequence of a hazard in a few categories. ECSS-Q-ST-40C Rev.1 defines hazard severity categories from catastrophic (loss of life or a life-threatening or permanently disabling injury, loss of an interfacing flight system or of launch-site facilities, severe environmental damage) through critical (a temporarily disabling injury, major damage to interfacing flight systems, ground facilities or property) to marginal and negligible [Q40]. Loss of the mission alone is a dependability consequence, ranked separately from safety. The categories used by NASA and the US ranges are equivalent in structure [NSTD871924]. The severity attaches to the worst credible consequence of the hazard and is independent of its likelihood; a battery that is very unlikely to catch fire is still a catastrophic hazard if a fire could destroy the launcher.

### 7.3.2 Fault tolerance

For hazards controlled by preventing an undesired action (a transmitter turning on, a valve opening, a deployment releasing), severity sets the number of failures the design must tolerate before the hazard occurs. The rideshare guide states the rule for propellant and pressure systems: any system whose failure could be catastrophic requires dual fault tolerance, which it equates with three independent inhibits, and other pressure or propellant systems require single fault tolerance, two inhibits [SXRPUG]. The same rule underlies the CDS's three inhibits on propulsion activation and three on RF transmission [CDS14].

Written as a rule,

$$n_{inhibits}\ge FT+1,\qquad FT=\begin{cases}2&\mathrm{catastrophic}\\1&\mathrm{critical}\end{cases}$$

where $FT$ is the number of independent failures the design must tolerate.

### 7.3.3 What counts as an inhibit

An inhibit is a physical interruption of the energy path between the source and the hazardous action, which stays in place unless it is deliberately removed or fails. A separation switch that opens the battery line is an inhibit; so is a normally-closed valve in a propellant line and a relay contact in a transmitter power line. A candidate counts only if it passes the following tests.

- **Independence.** No single failure or event may remove two inhibits at once. Two series valves opened by one command count as one inhibit [EXTENSION X4, after SXRPUG 5.5.7].
- **Physical interruption.** The inhibit must break the path. A software flag that tells a powered transmitter not to transmit is a control, but the range will not count it as an inhibit, and the CDS states explicitly that a timer does not count as an independent RF inhibit [CDS14].
- **Verifiability.** The inhibit's state must be verifiable after integration or at least at the last access before close-out, and its function must be verified during the environmental tests. The rideshare guide asks for power inhibits to be tested with the battery in a flight-like charge state during random vibration, with any RBF or GSE inhibits removed [SXRPUG].

### 7.3.4 Inhibits as a cut-set problem

A hazardous release path is a chain of barriers in series: the hazard occurs only if every barrier on some path fails. The number of independent failures the design tolerates is then one less than the size of the smallest set of barriers whose failure completes a path, the minimum cut set:

$$FT=\min_{paths}\left|C\right|-1$$

For a single series path the minimum cut set is the whole path, and the count of independent inhibits is the fault tolerance plus one. Where the path branches (two latch valves in parallel feeding one thruster valve, for example), each branch is a separate path and the minimum cut set is the shortest, so two parallel valves count once. Chapter 10 builds the cut sets of EOSAT-1's paths in detail with `analysis/ch10_inhibits.py`; this chapter uses the count to assign fault tolerance in the hazard reports.

### 7.3.5 Design for minimum risk

Some hazards cannot be controlled by inhibits because there is no action to inhibit. A pressure vessel is pressurised from loading to depletion; a battery holds its energy whatever the switches do; a structure carries its load. These hazards are controlled by design for minimum risk: the design meets defined margins (factors of safety on burst, cell screening and protection circuits, structural factors) and the margins are verified by analysis and test. The rideshare guide's pressure-vessel design factors and its 4 to 1 threshold are of this kind [SXRPUG]. The hazard report for such a hazard lists the design requirements and their verification instead of a count of inhibits.

### 7.3.6 Common cause

Independence fails in a subtle way when two inhibits share a cause. Two switches wired in series are independent electrically, but if both are actuated by the same surface of the dispenser, a single mechanical event (the spacecraft sitting proud of its rail feet, a deformed pusher plate) can release both at once. Two valves powered from separate drivers are independent electrically, but if both drivers are enabled by the same software state, one software fault opens both. A hazard analysis that counts inhibits without asking what could remove several of them at once overstates the fault tolerance. The EOSAT-1 worked example meets exactly this case.

---

## 7.4 Hazard reports

### 7.4.1 Structure

A hazard report records one hazard from description to closure. Its fields, common to the ECSS and NASA approaches [Q40; NSTD871924], are:

- **Title and number**, and the hazard group (battery, pressure, propellant, RF, deployables, materials).
- **Description**: what can happen, to whom, and the severity.
- **Causes**: each credible way the hazard can occur.
- **Controls**: for each cause, the design features or procedures that prevent it, with the inhibit count or the design-for-minimum-risk requirement.
- **Verifications**: for each control, the method (analysis, test, inspection, review of design), the procedure or report reference, and the status.
- **Status**: open, closed with evidence, or closed by waiver.

Figure 7.1 shows the chain from hazard to closure for one EOSAT-1 hazard.

![Figure 7.1](figures/out/fig_v2_07_1_hazard_chain.png)

**Figure 7.1** — The hazard-to-closure chain for EOSAT-1's inadvertent RF emission hazard: causes, the controls that address them, the verifications that show the controls work, and the evidence the range sees.

### 7.4.2 Writing causes

Causes are where most first hazard reports are weak. "Battery failure" names the hazard; its causes are overcharge, over-discharge followed by recharge, external short circuit, internal short circuit from a cell defect, mechanical damage, and overheating from the environment. Each cause has its own control: a charge controller with overvoltage cut-off, an undervoltage disconnect, a fuse or current limit, cell lot screening, a bracket and crush analysis, a thermal analysis of the integrated and launch environment. A report that lists one control against "battery failure" has left the reviewer to guess which causes it addresses.

### 7.4.3 Writing verifications

A verification must name evidence that exists or will exist. "Tested" is not a verification; "inhibit continuity checked before and after random vibration with the battery at flight charge, procedure EOSAT-1-AIT-012, report EOSAT-1-TR-012" is. The rideshare guide asks for separation-detection circuits to be functionally verified before and after dynamic tests [SXRPUG]; the CDS asks for the testing flow to follow the launch provider's levels and philosophy [CDS14]. The verification column of the hazard report is therefore a list of AIT events, and the hazard reports are a direct input to the verification plan (Chapter 11).

---

## 7.5 The safety data package: phases and content

### 7.5.1 Phased delivery

Safety data are delivered in stages that follow the design. At concept, a preliminary hazard list identifies the hazardous systems. By the preliminary design review, hazard reports exist with causes and planned controls. By the critical design review, controls are designed and verification methods fixed. Before shipment, every verification is complete and every report is closed or carries an approved waiver. ECSS-Q-ST-40C Rev.1 frames safety analysis as an activity performed progressively through the project phases with the hazard reports updated at each [Q40].

The launch provider's schedule imposes its own dates on the last two stages. On the SpaceX rideshare flow the customer submits a spacecraft declaration of hazardous systems (SDHS) and a compliance letter against the range user's manual at L-6 months, and its ground operations plan with the hazardous procedures at L-2 months, preferably at least 45 days before the hardware arrives [SXRPUG]. The ground operations plan references each hazardous procedure, and the range must approve them; hazardous operations need 72 hours' notice to range safety [SXRPUG].

### 7.5.2 Content

A CubeSat's safety data package typically contains:

1. The hazardous systems declaration, listing battery, pressure systems, propellants, RF transmitters, deployables and hazardous materials with their key parameters.
2. The compliance letter or matrix against the range user's manual and the provider's safety requirements, clause by clause.
3. The hazard reports.
4. Supporting analyses: battery cell data and test reports, pressure-system documentation (MEOP derivation, piping and instrumentation diagrams, parts list, fluids [SXRPUG]), inhibit schematics, RF turn-on analysis.
5. The ground operations plan and hazardous procedures (battery charging, fuelling, RBF removal).
6. Material lists: the hazardous materials declaration and, for contamination, the vacuum-exposed materials list.

The integrator collects these from each CubeSat customer and presents them to the launch provider, often in its own format. Problem 7.3 builds the index for EOSAT-1.

### 7.5.3 Safety in the ICD and the compliance matrix

Each hazard control that the launch side relies on should appear as a line in the ICD (Chapter 5, Table 5.3: separation switches, RF inhibits, propellant inhibits, MEOP) and as a line in the compliance matrix (Chapter 2). The three documents then agree by construction: the ICD states the value, the compliance matrix states the requirement and the method, and the hazard report states the causes and the evidence.

---

## 7.6 Waivers and range safety reviews

The range reviews the safety data package and returns comments. Most comments ask for missing information (a cause not listed, a verification not referenced); some reject a control. A frequent rejection on CubeSats is the use of a timer or a software state as an inhibit, which the CDS excludes explicitly [CDS14]. The right response is a design change that adds a physical inhibit, or an analysis that shows the hazard's severity is lower than assumed, with the evidence. Arguing that the software is reliable does not answer the comment, because the inhibit rule asks for independence and physical interruption, and a statement of reliability supplies neither.

Where a requirement cannot be met and the risk is judged acceptable, the customer can ask for a waiver. The rideshare guide describes safety waivers as needing considerable coordination and as a last resort rather than standard practice [SXRPUG]. A waiver request should state the requirement, the non-compliance, the hazard and its severity, the compensating controls, the residual risk and who is exposed to it. It goes through the launch provider to the range, which may take weeks; a team that needs a waiver should ask early, before the L-6 month submission.

*[Source: [SXRPUG] §11.3; [CDS14] §2.3.7.2]*

---

## 7.7 Worked example: EOSAT-1 hazard list and hazard reports

### 7.7.1 Inputs

- Battery: GomSpace BPX 100 Wh, 8S1P 18650 Li-ion, 24.0–33.6 V, separation SoC 90 % (`eps.yaml`, `simulation.yaml`).
- Pressure system: none since 4 December 2026. The iodine reservoir is not a pressure vessel: iodine vapour is 0.041 kPa at 25 °C, 10.0 kPa at the 110 °C over-temperature limit and 12.1 kPa at the 113.7 °C melting point (`prop.yaml`; design note EOSAT1_IODINE_BASELINE.md §7). The former module (560 cm³ tank, 22.0 bar, MEOP 24.86 bar, 863 J; H2c, H2d, H2f; X3) is kept as the worked example of Chapter 9.
- Hazardous material: 0.378 kg of solid iodine in the thruster's reservoir, of which 19 g is unusable (`prop.yaml`); reservoir heater 20 W, MANUAL by default (`tcs.yaml`); grid supplies up to 1300 V while firing.
- Transmitters: S-band 1.0/2.0/5.0 W RF into 3 dBi patches at 2200 MHz; UHF beacon 1.0 W into a 0 dBi dipole at 437.5 MHz (`ttc.yaml`).
- Inhibit architecture: three separation switches on the −Z rail feet (SW-A and SW-B in series in the battery positive line, SW-C in the return) and an RBF pin [EXTENSION X2]; propulsion power line held off by the switches and default OFF in software, then the reservoir heater (commanded, MANUAL by default) and the two-step arm within 300 s with the phase-6 interlock for the iodine thruster; for the former module, normally-closed latch valves A and B in parallel, normally-closed flow-control valve [EXTENSION X4].
- Deployables: UHF dipole by burn wire at timer expiry, 1800 s after separation; two solar wings by burn wire on ground command (`simulation.yaml`; `manual/09_leop.md`; `eps.yaml`).

### 7.7.2 Method

The script `analysis/ch07_safety.py` computes the stored energies and RF power densities from the configuration and evaluates the fault tolerance of each release path as the minimum cut set size minus one, with an independent brute-force check that searches all subsets of inhibits for the smallest one that completes a path. Severity is assigned by the categories of §7.3.1, and the required fault tolerance by the rule of §7.3.2.

### 7.7.3 Hazard list

Table 7.1 is EOSAT-1's hazard list for the safety data package.

**Table 7.1** — EOSAT-1 hazard list for the launch safety data package.

| No. | Hazard | Source | Characteristic value | Severity | Control type | Fault tolerance achieved |
|---|---|---|---|---|---|---|
| H-01 | Battery thermal runaway, venting, fire | BPX 100 Wh Li-ion | 360 kJ full, 324 kJ at 90 % SoC | Catastrophic | Design for minimum risk | n/a (cell screening, protection, Ch 8) |
| H-02 | Pressure vessel burst | Retired 4 December 2026: no pressure vessel (iodine vapour ≤ 12.1 kPa) | — | — | — | — (former tank: 863 J at MEOP 24.86 bar, Ch 9) |
| H-03 | Inadvertent iodine heating and vapour release in dispenser | 0.378 kg iodine, 20 W reservoir heater | corrosive vapour, 1.95 kPa at 80 °C | Critical | Inhibits | 1 (X4 counting) |
| H-03a | Inadvertent thruster firing in dispenser | Heater, power unit and grid supplies (to 1300 V) | 0.80 mN; high voltage | Critical | Inhibits | 2 (X4 counting) |
| H-04 | Inadvertent RF emission before 45 min | S-band 9.98 W EIRP max; UHF 1.0 W EIRP | 0.794 W/m² at 1 m (S-band HIGH) | Catastrophic (interference with launcher) | Inhibits | 2 |
| H-05 | Premature deployment in dispenser | UHF dipole, solar wings (burn wires) | dispenser jam | Critical | Inhibits | 2 |
| H-06 | Detached parts / debris | Fasteners, deployables, covers | — | Critical | Design for minimum risk | n/a (CDS 2.1.1 retention) |
| H-07 | Iodine exposure during handling of the loaded unit | 0.378 kg iodine | — | Critical | Procedure | n/a (handling procedure; no fuelling, Ch 12) |

*[Source: `analysis/ch07_safety.py`; `eps.yaml`, `prop.yaml`, `ttc.yaml`; X2, X3, X4; H2]*

Figure 7.2 places each hazard by severity against the fault tolerance or the type of control it achieves.

![Figure 7.2](figures/out/fig_v2_07_2_hazard_matrix.png)

**Figure 7.2** — EOSAT-1 hazards placed by severity against the fault tolerance achieved or the type of control. Red cells are combinations a range will not accept (fewer independent inhibits than the severity requires, or a procedural control alone for a catastrophic hazard); amber marks a combination that needs range approval of the procedure. Data: `analysis/ch07_safety.py`.

### 7.7.4 Fault tolerance of the release paths

**RF emission before 45 minutes (H-04).** Inside the dispenser the battery is isolated from every load by three switches in series (two in the positive line, one in the return). For either transmitter to radiate, all three must fail closed, so the minimum cut set has three members and the fault tolerance is 2, as a catastrophic hazard requires. The software timer that holds the transmitters off after separation does not count [CDS14]. After separation all three switches close by design, and from then until the 45-minute mark only the timer holds the transmitters off; the inhibits have done their job by that point, because their purpose is to protect the launcher and the passengers during integration and ascent.

**Premature deployment (H-05).** The burn wires draw battery current, so the same three switches stand between the battery and every burn wire, and the fault tolerance is 2, one more than a critical hazard requires.

**Iodine heating and thruster firing (H-03, H-03a).** The iodine cannot leave the reservoir in any quantity until the reservoir is hot, and the 20 W heater draws from the propulsion line. Extension X4's counting treats that line (held off by the three switches and default OFF in software) as one inhibit and the commanded heater as a second, so heating needs two failures and has a fault tolerance of 1, as a critical hazard requires. A firing also needs the two-step arm within 300 s, a third inhibit, giving a fault tolerance of 2. The vapour release is graded critical because 0.378 kg of iodine can corrode and contaminate the dispenser and its neighbours but cannot burst or burn; if the launch provider grades it catastrophic, the count must reach two before launch, for instance with a hardware enable on the heater circuit, and the safety data package should ask. For the former module the same paragraph read as follows. **Propellant release (former H-03).** Counted naively, the path from tank to nozzle is blocked by five barriers in series: SW-A, SW-B, SW-C, a latch valve and the flow-control valve, giving a fault tolerance of 4. Extension X4 counts more conservatively. It treats the propulsion power line (held off by the switches and by software) as one inhibit, the two latch valves in parallel as one, and the flow-control valve as one, giving two paths (via latch A or latch B), each with three barriers, a minimum cut set of three and a fault tolerance of 2. The conservative count meets the catastrophic requirement and is the one the hazard report should claim, because it does not depend on arguing that three switches actuated by the same dispenser face are independent of each other for this path (§7.7.6).

The script's brute-force search agrees with the path-length calculation in all six cases.

### 7.7.5 Three hazard reports

Table 7.2 covers the battery, Table 7.3 the iodine thruster, and Table 7.4 RF emission.

**Table 7.2** — Hazard report HR-EOSAT-01, battery (H-01). Severity catastrophic; control by design for minimum risk.

| Cause | Control | Verification | Status |
|---|---|---|---|
| Overcharge | BPX charge control and per-cell overvoltage protection (4.20 V per cell); no charging through the dispenser (X5) | Review of design (datasheet); pack test report; ICD line | Open (datasheet evidence to file) |
| External short circuit | Pack protection (overcurrent cut-off); three separation switches isolate pack from harness; RBF; insulated harness | Inspection; continuity test with RBF in/out | Open |
| Internal cell short | Cell lot screening and acceptance by pack supplier; flight cells from one screened lot | Supplier certificate; test summary (Ch 8) | Open |
| Over-discharge then recharge | Undervoltage cut-off in pack; bus UV ladder 28.4 V (`simulation.yaml`) | Review of design; functional test | Open |
| Overheating in dispenser or on pad | Thermal analysis of integrated and pad environment; battery temperature limits | Analysis (S2) | Open (TBD in ICD) |
| Mechanical damage | Bracket design to 10 g / 17 g quasi-static and protoflight random | Analysis; random vibration test with battery at flight charge | Open |

**Table 7.3** — Hazard report HR-EOSAT-02, iodine thruster (H-03, H-03a, H-07; H-02 retired). Severity critical. The former module's report covered tank burst, over-pressure, leak and valve opening (Chapter 9).

| Cause | Control | Verification | Status |
|---|---|---|---|
| Reservoir heated in the dispenser or on the pad | Propulsion line held off by three switches and default OFF in software; heater MANUAL by default (X4: two inhibits); pad thermal environment below the 80 °C arm threshold | Inhibit test before and after vibration; thermal analysis (S2) | Open |
| Iodine vapour or sublimate escaping a cold reservoir | Iodine held in a porous matrix; vapour 0.041 kPa at 25 °C; unit bagged until integration | Supplier data; inspection | Open |
| Inadvertent firing (high voltage on the grids) | Three inhibits: power line, heater, two-step arm within 300 s (X4); phase-6 interlock not counted | Inhibit test; DITL | Open |
| Exposure of personnel during handling | Handling procedure for the loaded unit; no fuelling at the launch site | Procedure review | Open |
| Propulsive manoeuvre within 7 days or within 1 km of co-payloads | Arm interlock min_phase 6 plus operational constraint until T+7 d | Procedure review; ops card constraint | Open (Ch 10) |

**Table 7.4** — Hazard report HR-EOSAT-03, RF emission (H-04). Severity catastrophic (interference with launcher systems and co-payloads).

| Cause | Control | Verification | Status |
|---|---|---|---|
| Separation switch fails closed | Three switches in series in the power path (X2): two failures tolerated | Switch test before and after vibration; DITL | Open |
| RBF omitted or removed early | RBF in series with switches until close-out; close-out checklist with photograph | Inspection at close-out | Open |
| Switch bounce at separation resets or skips timer | Timer reset to pre-launch state on any switch toggle ([CDS14] 2.3.2.4) | Test (Ch 10) | Open |
| Software enables transmitter early | Transmitter enable after timer (not counted as inhibit) | Software test; DITL | Non-compliant: first RF at 31.67 min (H4b); X8 proposal |
| Open-air RF test at launch site | Procedure: no radiating tests after arrival; RF checks into a load | Ground operations plan | Open |

*[Source: `analysis/ch07_safety.py`; X2–X5, X8; H2, H4; [CDS14]; [SXRPUG] §5.3, §5.5.7, §6.7.7, §9.5.2]*

### 7.7.6 Design-review finding V2-DR-08: common cause in the separation switches

The fault tolerance of 2 claimed for H-04 and H-05 depends on SW-A, SW-B and SW-C being independent. Electrically they are: each is a separate switch, and two are in the positive line and one in the return. Mechanically, extension X2 places all three on the −Z rail feet, where the same face of the dispenser (or the pusher plate of the spacecraft behind) depresses them. A single event that lifts EOSAT-1 off that face (a rail stack-up at the tolerance limit, a deformed pusher plate, the spring relaxing during vibration) could release all three at once inside the dispenser. Under that common cause the fault tolerance of both paths falls from 2 to 0.

The analysis does not say this event is likely; it says the inhibit count does not by itself show the independence the hazard reports claim. The options are:

1. **Distribute the switches.** Place at least one switch on a different rail or a different face, actuated by a different dispenser surface, so that no single mechanical event releases all three. This is the usual design answer and costs only harness routing, but it needs the dispenser's switch-location rules [EXONOVA].
2. **Add an inhibit of a different kind.** Keep the switches together and add an independent barrier that does not depend on mechanical contact, for example a transmitter power relay commanded closed only by a hardware timer that starts at separation, separate from the on-board computer. The hardware timer is still a timer and the CDS would not count it as an independent inhibit [CDS14]; it reduces the consequence of the common cause without restoring the count, so it should be presented as a mitigation in the hazard report.
3. **Demonstrate the switches cannot release together.** Show by tolerance analysis and by inspection at the fit check that the −Z face cannot lose contact with all three switch plungers while the spacecraft is in the dispenser, and record the analysis in the hazard report as the basis for independence.

The recommendation is option 1, which turns the claim of independence into a property of the geometry. The finding feeds Chapter 10's switch design and Chapter 4's fit check.

### 7.7.7 Sanity checks

- **Inverse-square law.** The script's density at 2 m is a quarter of that at 1 m (ratio 0.25), as it must be.
- **Far field.** At 437.5 MHz the wavelength is 0.686 m, and the far-field distance $2D^2/\lambda$ for a dipole of 0.34 m tip-to-tip length [ASSUMPTION: dipole length] is 0.34 m, so the 1 m UHF figure is a far-field value. The S-band patch is a few centimetres across, so 1 m is well into its far field.
- **Energy ratio.** The pressurant energy is 4.3 % of the rideshare guide's 20 000 J stored-energy threshold for pressure vessels (Chapter 9), confirming that the former EOSAT-1 tank was classified by pressure rather than by energy; the iodine thruster has no pressure vessel to classify.

---

## Summary

Table 7.5 collects the chapter's main points.

**Table 7.5** — Chapter 7 in summary.

| Topic | Main points |
|---|---|
| Why it matters | Ground crew, launcher and co-payloads; range rules flow down through the launch provider (SSCMAN 91-710) and the CDS; every CubeSat has at least one hazardous system (its battery) |
| Hazard sources | Battery (EOSAT-1 324 kJ at separation), pressure (none since the iodine thruster; the former tank's 863 J with a burst factor of 2.0 is below 4:1), iodine (corrosive vapour when heated), RF (0.794 W/m² at 1 m at S-band HIGH), deployables, detached parts, propulsion near co-payloads |
| Severity and fault tolerance | Catastrophic needs two-fault tolerance (three independent inhibits), critical one; timers and software flags are not inhibits; pressure vessels and batteries are controlled by design for minimum risk |
| Cut sets | Fault tolerance = minimum cut set size − 1; parallel valves count once; common cause can reduce apparently independent inhibits to one |
| Hazard reports | Causes, controls, verifications and status for each hazard; verifications name AIT evidence |
| Safety data package | Phased with design reviews; SDHS and range compliance letter at L-6 months, ground operations plan and hazardous procedures at L-2 months; waivers are a last resort |
| EOSAT-1 | Seven hazards; RF, deployment and propellant paths at fault tolerance 2; finding V2-DR-08: all three switches on one face form a common cause |

---

## Problems

**7.1** **Deployable boom.** A 3U CubeSat carries a 1 m tape-spring magnetometer boom restrained by a burn wire powered from the battery through one separation switch and a FET commanded by the on-board computer. (a) Assign a severity to premature deployment inside the dispenser. (b) What fault tolerance and how many inhibits are required, and how many does the design have? (c) Write the hazard report causes and controls for the corrected design.

**7.2** **Is a cold-gas system catastrophic?** A cold-gas thruster system holds 0.5 L of nitrogen at 100 bar absolute, loaded at 20 °C, with a maximum predicted temperature of 60 °C. (a) Compute the MEOP in bar absolute and in psid. (b) Compute the isentropic stored energy at MEOP and its upper bound $pV/(\gamma-1)$. (c) Against the rideshare thresholds of 100 psid and 20 000 J (Chapter 9), how is the system classified, and what does that imply for its fault tolerance?

**7.3** **Safety data package index.** Write the index of EOSAT-1's safety data package, with document numbers, owners and the L-x date each is due, using §7.5.2 and Figure 5.2.

**7.4** **ISS route.** List the hazards and controls that would change if EOSAT-1 were deployed from the ISS instead of a rideshare (set aside the mass and orbit problems of Chapter 1). Consider crew proximity, battery rules and the propulsion system.

**7.5** **Range comment.** The range returns a comment on HR-EOSAT-03: "The transmitter timer is not acceptable as an inhibit." Draft the response.

**7.6** **RF power density.** Compute the far-field power density 0.5 m from EOSAT-1's S-band patch at the HIGH level (5.0 W, 3 dBi). By what factor does it exceed the density at 1 m?

**7.7** **Counting inhibits.** A spacecraft's transmitter is powered through two separation switches in series in the battery line and a FET in the transmitter line that the on-board computer turns on after a 45-minute timer. (a) How many independent RF inhibits does it have, and what is its fault tolerance? (b) Does it meet the CDS? (c) If both switches are on the same rail foot, what is the fault tolerance under a common-cause release?

---

### Answers

7.1 (a) Critical (dispenser jam, harm to co-payloads' deployment). (b) Single-fault tolerance, two inhibits; the design has two (switch and FET) if the FET is a physical interruption independent of the switch, but the FET's command depends on software, so a range may count only one; a second separation switch is the more dependable correction. (c) Open answer.
7.2 (a) MEOP 100 × 333.15/293.15 = 113.6 bar absolute, 1634 psid. (b) 10 518 J isentropic; upper bound 14 206 J. (c) A pressure vessel by the 100 psid criterion (energy below 20 000 J); a pressure system whose failure could be catastrophic needs dual fault tolerance on release and design for minimum risk on burst.
7.3 Open answer (SDHS and compliance letter L-6 months; hazard reports with SDHS; ground operations plan and hazardous procedures L-2 months; materials lists with the contamination report).
7.4 Open answer (crewed-vehicle battery rules, more stringent hazard controls near crew, propulsion constraints at ISS altitude).
7.5 Open answer: agree that the timer is not an inhibit; point to the three separation switches as the counted inhibits, with test evidence; address common cause (V2-DR-08).
7.6 3.18 W/m², four times the 0.794 W/m² at 1 m.
7.7 (a) Three (two switches and the FET as a physical interruption), fault tolerance 2, provided the FET is independent of the switches; the timer is not counted. (b) Yes, if the FET is accepted as independent. (c) Under a common-cause release of both switches only the FET remains: fault tolerance 0.

---

## References

Keys refer to `SOURCES.md`.

- [CDS14] Cal Poly CubeSat Program, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, February 2022.
- [CDS6U] The CubeSat Program, Cal Poly SLO, *6U CubeSat Design Specification*, Rev. 1.0, CP-6UCDS-1.0, 7 June 2018, clause 3.1.5.
- [EXONOVA] Exolaunch, *EXOpod Nova User Manual*, Rev. 1.2, June 2024.
- [NSTD871924] NASA, *NASA Payload Safety Requirements*, NASA-STD-8719.24 Rev. A, 30 March 2022.
- [Q40] ECSS, *Space product assurance — Safety*, ECSS-Q-ST-40C Rev.1, 15 February 2017.
- [SXRPUG] SpaceX, *Rideshare Payload User's Guide*, Version 11, August 2026.
- EOSAT-1 configuration: `sim/configs/eosat1/` (`eps.yaml`, `prop.yaml`, `ttc.yaml`, `simulation.yaml`, `manual/09_leop.md`).
