# Chapter 13 — Workmanship: Soldering, Crimping and Harness

> **Recommended background.** Chapter 9 (EEE parts and the declared components list), Chapter 10 (derating), Chapter 12 (materials and processes, the declared process list). ECSS-Q-ST-70-61C (high-reliability assembly), ECSS-Q-ST-70-26C Rev.1 (crimping), NASA-STD-8739.4A (crimping, cables, harnesses and wiring) and NASA-STD-8739.1 (polymeric application) are the standards this chapter teaches from; all are free to read.

A spacecraft's electronics can be designed with derated parts, analysed for worst-case drift and screened for radiation, and still fail because a joint was made badly. Workmanship is the set of controlled manual and machine processes that turn a parts kit, a bare board and a reel of wire into flight hardware: soldering, crimping, harness building, conformal coating, staking and the handling rules that keep electrostatic discharge away from sensitive parts. This chapter treats those processes the way a product assurance engineer has to: as processes that are qualified, carried out by certified people with controlled tools, inspected against written criteria and recorded. It ends with the harness of EOSAT-1's power distribution module (PDM), where the line currents, the wire derating and the overcurrent trip settings are put side by side, and where one of them turns out not to agree with the other two.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain why workmanship defects dominate the early failures of small spacecraft, and where in the product assurance system they are caught.
2. State the main requirements of ECSS-Q-ST-70-61C for surface-mount and through-hole soldering, including the facility, the inspection magnification and the operator certification, and name the defects an inspector looks for.
3. Specify a crimp process with tool control, sample pull tests and acceptance values per ECSS-Q-ST-70-26C Rev.1, and compute what a small sample of pull tests can and cannot demonstrate.
4. Size a harness conductor by bundle derating and check that each line's overcurrent protection is coordinated with the wire it protects.
5. Apply the rules for polymeric materials (conformal coating, staking, bonding) and for electrostatic discharge (ESD) control in a university cleanroom.
6. Set up operator training and certification for a small team and write an inspection checklist for an EOSAT-1 harness.

---

## 13.1 Workmanship as a reliability driver

### 13.1.1 What the record says

The open census studies of CubeSat missions point at assembly and integration more often than at parts. Swartwout's study of the first hundred CubeSats found that a third of the failed missions were never contacted after launch, and that almost half of all failures were configuration or interface failures between the communications hardware (27 %), the power subsystem (14 %) and the flight processor (6 %), with examples such as batteries or solar panels not connected properly to the power bus [SWARTWOUT-2013]. He classed these as failures of functional integration and argued that a large fraction of the no-contact failures belong in the same class. The NASA Small Satellite Reliability Initiative knowledge base reaches a similar conclusion from mission case studies and lists workmanship as a frequent root cause of small-mission failures [SSRI-KB].

*[Source: SWARTWOUT-2013, §2.5 and Figure 9.]*

These failures do not appear in a parts-count reliability prediction. Chapter 4 showed that EOSAT-1's prediction gives $R(1\,\mathrm{y}) = 0.930$ with planning failure rates, while the published Weibull fit to launched CubeSats gives a first-year survival of 0.251 [KAMINSKIY-GSFC-2015]. A constant-rate model has no term for a cold solder joint on the battery connector or a crimp that pulls out of its contact during launch vibration. Those defects are present at delivery, they are not random in time, and they are removed by process control and inspection, by test that exercises the joint, or not at all.

### 13.1.2 Where workmanship sits in the PA system

ECSS places workmanship under materials, mechanical parts and processes (ECSS-Q-ST-70C Rev.2), with a family of process standards beneath it [ECSS-Q-ST-70C-R2]. Each process a supplier uses for flight hardware appears on the declared process list (DPL) of Chapter 12, and each is either a standard process the customer has accepted or a process the supplier has qualified for the project. The process standard then sets four kinds of requirement:

- the **facility** (temperature, humidity, cleanliness, lighting, ESD protection);
- the **people** (training, certification, recertification and records);
- the **tools and materials** (calibration, sealed settings, solder alloys, fluxes, wire);
- the **acceptance criteria** (what a good joint looks like, what defects reject it, how it is inspected and what is recorded).

A product assurance engineer audits all four. A perfect joint made by an uncertified operator with an uncalibrated tool is still a nonconformance, because nobody can show that the next joint will be as good. The nonconformance process of Chapter 15 handles the results.

NASA groups the same material in its workmanship standards: NASA-STD-8739.4A for crimping, interconnecting cables, harnesses and wiring, and NASA-STD-8739.1 for polymeric application on electronic assemblies [NASA-STD-8739.4A] [NASA-STD-8739.1]. The industry standard IPC J-STD-001 with its space addendum covers soldering in commercial and many US programmes; it is not openly available and is mentioned here only as the equivalent of ECSS-Q-ST-70-61C.

### 13.1.3 Defects at delivery and how they are found

A workmanship defect has three possible fates. It is caught by inspection before the assembly leaves the bench; it is stressed into a failure by a test (thermal cycling, vibration, thermal vacuum) and caught there; or it flies. The first route is cheapest and most certain for visible defects: insufficient fillets, solder bridges, lifted leads, damaged insulation, an unseated contact. The second route catches defects that look acceptable but are weak, such as a joint with poor wetting under a good-looking fillet or a crimp made at the wrong tool setting. It is also the route by which latent defects of the kind Swartwout describes are found, which is why Chapter 7 argued for functional test hours at system level and Chapter 16 returns to the trade between test time and redundancy. The third route is what the first two exist to prevent.

The inspection and test points have to be planned together. An inspection of a crimp after it has been inserted in a connector and the connector back-shell closed cannot see the crimp barrel. The inspection point is therefore placed before insertion, and the record shows it was passed. These "mandatory inspection points" are written into the manufacturing flow and the inspector's stamp on the traveller is the evidence.

---

## 13.2 Soldering

### 13.2.1 Scope and the facility

ECSS-Q-ST-70-61C covers high-reliability assembly of surface-mount and through-hole connections and the associated harness and wire interconnection. It applies to assemblies that operate within −55 °C to +85 °C at the solder joint, and it does not cover lead-free soldering, so a project that uses lead-free parts or boards needs a separate qualified process [ECSS-Q-ST-70-61C]. The facility requirements are concrete: room temperature held at (22 ± 3) °C and relative humidity at (55 ± 10) %, an ESD control programme to EN 61340-5-1, and assembly of ESD-sensitive devices only inside an ESD protected area (EPA).

*[Source: ECSS-Q-ST-70-61C, clauses 1, 5.2 and 5.4.]*

The temperature range matters for EOSAT-1. The thermal limits in `tcs.yaml` set an alarm band of −20 °C to +60 °C for the OBC and −10 °C to +50 °C for the battery, both inside the standard's range, so the standard applies without a reduced-range verification programme. A unit mounted on an external panel or a deployable wing would have to be checked against −55 °C separately.

### 13.2.2 Materials: solder alloys and gold

The standard lists the permitted spacecraft solders by composition. The tin–lead eutectic family (Sn63, Sn62 with 2 % silver, and Sn60) is permitted for both through-hole and surface-mount work, with tight limits on impurities; other alloys are restricted to particular uses [ECSS-Q-ST-70-61C]. Lead content is deliberate: it suppresses tin whiskers, the conductive filaments that grow from pure-tin finishes and can short adjacent conductors. Dugan's guidance for small missions repeats the caution about pure-tin finishes and points to re-tinning with tin–lead where a part has no alternative finish [DUGAN-NEPP].

Gold is the second hazard. The standard states plainly that soldering to gold using tin–lead alloy can cause failure, because gold dissolves into the joint and forms brittle gold–tin intermetallics. Gold-plated leads and terminations are therefore degolded and pretinned before assembly, by solder bath or by iron, under the controlled conditions the standard sets out.

*[Source: ECSS-Q-ST-70-61C, clause 6 (Table 6-1) and clause 7.6.]*

### 13.2.3 Joint design and process qualification

The joint is designed before it is made. The board designer chooses pad sizes, thermal relief, spacing for inspection and rework, and component mounting that keeps stress off the joint: stress-relief bends on axial leads, no rigid mounting of a heavy part by its leads alone, and staking where vibration loads demand it (§13.4). The standard's design principles include that substrates are designed for easy inspection, rework and repair, and that component integrity survives every process the assembly sees, from baking and fluxing to cleaning, depanelisation and electrical test.

A supplier who uses a process outside the standard's defined configurations, or who mounts a package type the standard does not cover (an area-array package with a new pitch, for example), qualifies it with a verification programme: test boards built with the flight process, thermally cycled and vibrated, then examined by microsection. The verification programme and its report are deliverables to the customer and appear on the DPL.

### 13.2.4 Inspection and defects

Every joint is inspected. ECSS-Q-ST-70-61C sets a two-step visual inspection: a general inspection aided by 4× to 10× magnification depending on the size of the connections, then a detailed inspection at a minimum of 20×, with higher magnification up to 40× to resolve suspected defects [ECSS-Q-ST-70-61C]. Figure 13.1 shows the features an inspector checks on a surface-mount chip joint and a plated through-hole joint.

![Figure 13.1](figures/out/fig_d4_13_1_joints.png)

**Figure 13.1** — Features inspected on a surface-mount chip joint (left) and a plated through-hole joint (right): fillet height and wetting angle, toe and side overhang, solder clear of the component body, barrel fill, component-side wetting and lead protrusion. Schematic drawn for this book; acceptance dimensions are in the standard.

*[Source: features listed from ECSS-Q-ST-70-61C, clauses 8–10; drawing original.]*

The defects that reject a joint fall into a few groups.

- **Wetting defects.** Non-wetting (solder balls up on the surface), de-wetting (solder retreats and leaves a thin film), a convex fillet with a high contact angle. Their causes are contamination, oxidised surfaces, insufficient heat or the wrong flux.
- **Quantity defects.** Insufficient solder (incomplete fillet, unfilled barrel) or excess solder (solder on the component body, bridging to an adjacent conductor).
- **Thermal and mechanical damage.** Cracked ceramic chip capacitors, measled or delaminated laminate, lifted pads, burnt insulation, a disturbed joint that moved while solidifying.
- **Contamination.** Flux residues, solder balls and splashes, fibres. The standard requires cleanliness testing of finished assemblies, including the sodium chloride equivalent test for ionic contamination.

The cracked ceramic capacitor deserves a note because it is the classic hand-soldering failure. A multilayer ceramic capacitor is brittle and has a thermal expansion very different from the board. Touching an iron to one termination heats it locally and the thermal gradient cracks the dielectric, often invisibly. The crack may pass inspection and test and later grow into a short across the capacitor, which on an unregulated bus such as EOSAT-1's is a short across the power line. Dugan lists base-metal-electrode (BME) capacitors among the parts that need caution in small missions [DUGAN-NEPP]. The process controls are preheating, temperature-controlled irons with the right tip, reflow rather than hand soldering for chip parts where possible, and a ban on touching the ceramic body. Problem 13.5 asks for a root-cause analysis of such a failure.

### 13.2.5 Rework and repair

A rejected joint may be reworked, which restores it to the drawing, or repaired, which makes it usable by a method that departs from the drawing. The distinction is the one Chapter 15 uses for nonconformance dispositions. Rework of a joint is normally allowed a limited number of times because each reheat grows intermetallics and stresses the pad. A repair (a jumper wire, a replaced pad) needs an approved repair procedure and, under ECSS-Q-ST-10-09C Rev.1, a nonconformance review board disposition [ECSS-Q-ST-10-09C-R1]. The PA engineer's job is to make sure the rework count is recorded per joint, so that a board with three reworks on one pad is not reworked a fourth time without a decision.

---

## 13.3 Crimping and harness manufacture

### 13.3.1 What a crimp is, and why it is controlled

A crimp joins a wire to a contact, lug, splice or ferrule by deforming the barrel around the strands until metal flows into a gas-tight joint. Done correctly, it is stronger and more repeatable than a solder joint on a wire, and it does not wick solder up the strands to make a stiff point that breaks under vibration. Done incorrectly, it looks almost the same. An under-crimped barrel holds the wire loosely and its resistance rises as oxide forms between the strands; an over-crimped barrel cuts strands. Neither is visible from outside with certainty, so crimp quality is controlled through the tool and verified by destructive tests on samples.

ECSS-Q-ST-70-26C Rev.1 sets the requirements for high-reliability crimped connections [ECSS-Q-ST-70-26C-R1C1]. Its core controls are:

- **Tools.** Crimping tools have an integral ratchet so that a cycle, once started, cannot be released before it completes; tools with variable settings are sealed at one setting; each tool is individually labelled and calibrated; a tool whose seal is found broken is withdrawn.
- **Wire.** High-strength copper alloy wire is used for 24, 26 and 28 AWG crimped joints, because pure copper at these sizes is too weak in tension.
- **Setting.** Before production, the tool setting for each crimp combination (wire plus contact) is found by pulling samples at a series of settings and choosing the middle of the flat top of the strength curve.
- **Samples at the start of a run.** Four samples of each configuration are made at the chosen setting; three are pull-tested and the fourth is kept as a traceability witness, with all results in the project logbook.
- **Tools in use.** Each shift starts with a cleanliness check and go/no-go gauge check; a tool used for fewer than 500 crimps a week is revalidated after every 500 crimps or every two months, whichever comes first.
- **People.** Operators and inspectors are trained and certified at a school the customer authorises, certification is based on objective evidence of crimp quality, and it is valid for two years.

*[Source: ECSS-Q-ST-70-26C Rev.1, clauses 5.1.2, 5.2, 5.5.2, 5.5.5 and 5.5.6.]*

### 13.3.2 The pull test

The pull test is destructive and simple. The crimped wire is loaded axially until it fails, and the force at failure is recorded together with the failure mode: pull-out from the barrel, break in the crimp, or break in the wire. The requirement for a contact crimp is that the assembly holds at least 75 % of the intrinsic strength of the wire, where the intrinsic strength is measured on at least ten samples of the same wire batch, stripped and pulled at 20–50 mm/min [ECSS-Q-ST-70-26C-R1C1]. The standard's informative Table B-1 gives typical minimum values for ESCC-qualified wires; Figure 13.2 plots them.

![Figure 13.2](figures/out/fig_d4_13_2_crimp.png)

**Figure 13.2** — Typical minimum axial strength of a crimped joint against wire size for ESCC-qualified wires (bars with values), and the intrinsic wire strength it implies (75 % rule). Sizes 28–24 AWG are silver-plated copper alloy; larger sizes silver-plated pure copper.

*[Source: values from ECSS-Q-ST-70-26C Rev.1, Table B-1 and clause 5.4.3.2, redrawn; `analysis/ch13_harness.py`.]*

A sanity check on one value shows how the numbers hang together. For 24 AWG the typical minimum is 60 N. The intrinsic wire strength must then be at least $60/0.75 = 80$ N. The conductor cross-section is 0.22 mm², so the wire's ultimate tensile strength is at least

$$\sigma_u \ge \frac{80\ \mathrm{N}}{0.22\ \mathrm{mm^2}} = 364\ \mathrm{MPa},$$

which is well above annealed copper and in the range of the high-strength copper alloys the standard requires at this size. The same check for 26 AWG gives 400 MPa (Problem 13.6).

### 13.3.3 What three samples can show

A pull test on three samples at the start of a run looks like a small statistical test, and it is worth being precise about what it demonstrates. If each crimp independently passes with probability $R$, three passes in three trials happen with probability $R^3$. The zero-failure (success-run) bound of Chapter 7 gives the reliability demonstrated at confidence $C$ by $n$ passes:

$$R_{\mathrm{demo}} = (1 - C)^{1/n}.$$

For $n = 3$ and $C = 0.90$, $R_{\mathrm{demo}} = 0.464$. Demonstrating $R = 0.99$ at 90 % confidence by sampling alone would need $n = \lceil \ln 0.10 / \ln 0.99 \rceil = 230$ passing pulls, more crimps than EOSAT-1's whole power harness contains.

The sample test therefore verifies the **setting**: it shows the tool, wire, contact and operator combination produces a strong crimp at that moment. The population is protected by the process controls that keep the setting fixed (sealed tool, shift checks, revalidation every 500 crimps) and by 100 % visual inspection of every crimp before insertion. A PA engineer who reads "three samples passed" as evidence that every crimp in the harness is good has misread the test. Table 13.1 shows the arithmetic for a 40-crimp harness.

**Table 13.1** — Probability that a harness of 40 crimps contains at least one defective crimp, for two per-crimp defect rates, and the success-run demonstration available from small samples.

| Quantity | Value |
|---|---|
| $P(\ge 1$ defect in 40$)$ at $q = 10^{-3}$ | 0.0392 |
| $P(\ge 1$ defect in 40$)$ at $q = 10^{-2}$ | 0.331 |
| $R$ demonstrated by 3 passes at 90 % confidence | 0.464 |
| Passes needed to demonstrate $R = 0.99$ at 90 % confidence | 230 |

*[Source: `analysis/ch13_harness.py`; binomial and success-run formulas of Chapter 7.]*

### 13.3.4 Harness manufacture

A harness is built on a full-scale formboard from a harness drawing that fixes every wire's route, length, identification, bundle and breakout. The controls NASA-STD-8739.4A and ECSS-Q-ST-70-26C Rev.1 share are:

- wire stripping without nicking or cutting strands, with calibrated thermal or mechanical strippers checked on samples during the run;
- insulation clearance at the barrel within the limits for the wire size;
- minimum bend radii at breakouts and connector back-shells;
- tie spacing and lacing that hold the bundle without crushing insulation;
- separation of power, signal and RF bundles where electromagnetic compatibility requires it;
- identification of every wire and connector so that the harness can be checked against its wiring list;
- protection of the harness where it passes edges, with grommets or sleeving.

The finished harness is tested for continuity and isolation against the wiring list, and for insulation resistance and dielectric withstanding voltage at levels the harness specification sets. MSFC-STD-3012A states that a wire's dielectric withstanding voltage rating must be at least twice the highest application voltage [MSFC-STD-3012A]; for EOSAT-1's bus, whose highest configured value is the 34.0 V over-voltage flag, that is 68 V, far below the rating of any flight wire.

Dugan's guidance for small missions recommends 24 AWG as the general harness wire, bake-out of connectors and potting before use, and caution with parts and materials not intended for vacuum [DUGAN-NEPP]. The bake-out connects workmanship to the outgassing limits of Chapter 12: CDS Rev. 14.1 requires total mass loss no more than 1.0 % and collected volatile condensable material no more than 0.1 % [CDS-R14.1].

### 13.3.5 Wire derating and bundles

A wire carrying current heats until its losses balance what it can conduct and radiate away. In vacuum there is no convection, and a wire in the middle of a bundle sees warm neighbours rather than cold walls. Derating rules therefore set a single-wire current for vacuum and reduce it for bundles. MSFC-STD-3012A gives the vacuum single-wire current for 200 °C rated wire at 94 °C ambient, with a maximum wire temperature of 147 °C, and a bundle rule [MSFC-STD-3012A]:

$$I_{\mathrm{bw}} = I_{\mathrm{sw}}\,\frac{29 - N}{28}\quad (N < 15),\qquad I_{\mathrm{bw}} = 0.5\,I_{\mathrm{sw}}\quad (N \ge 15),$$

where $N$ is the number of wires in the bundle. For wire rated below 200 °C the vacuum value is reduced further: to 65 % for 150 °C wire and 45 % for 135 °C wire, and wire rated at 105 °C is not used in vacuum. Table 13.2 lists the values used in this chapter.

**Table 13.2** — Vacuum single-wire currents and the derated current of one conductor in an 18-wire bundle, for three wire sizes and two temperature ratings.

| Wire size | $I_{\mathrm{sw}}$, vacuum, 200 °C wire (A) | In 18-wire bundle, 200 °C wire (A) | In 18-wire bundle, 150 °C wire (A) |
|---|---|---|---|
| 26 AWG | 3.4 | 1.70 | 1.11 |
| 24 AWG | 4.7 | 2.35 | 1.53 |
| 22 AWG | 6.5 | 3.25 | 2.11 |

*[Source: $I_{\mathrm{sw}}$ and factors from MSFC-STD-3012A, Appendix A "Wire and Cable"; products by `analysis/ch13_harness.py`.]*

ECSS-Q-ST-30-11C Rev.2 has its own wire and connector derating rules [ECSS-Q-ST-30-11C-R2]; a project chooses one set and applies it consistently. The connector rule in MSFC-STD-3012A ties the two together: a contact's current is derated to the wire's derated value or the contact rating, whichever is less.

---

## 13.4 Polymerics: coating, staking and bonding

### 13.4.1 Conformal coating

A conformal coating is a thin polymer film over a populated board. It protects against condensation during ground handling and thermal vacuum test, against conductive debris floating in orbit, and against tin whiskers bridging conductors. It also adds mass, traps contamination beneath it if the board was not cleaned first, and makes rework harder. NASA-STD-8739.1 sets the workmanship requirements for polymeric application, and ECSS-Q-ST-70-61C has clauses on adhesives, potting, underfill and conformal coatings [NASA-STD-8739.1] [ECSS-Q-ST-70-61C].

The process steps are: clean the assembly and verify cleanliness; mask connectors, test points and areas that must stay uncoated; apply the coating by spray, dip or brush to the specified thickness; cure under controlled temperature and time; inspect under ultraviolet light if the coating carries a fluorescent tracer; measure thickness on witness coupons. Each step has a failure mode, and Problem 13.8 asks for a process FMECA row for one of them.

The coating material itself appears on the declared materials list of Chapter 12 and must meet the outgassing limits. Its glass transition temperature matters for the thermal range: a coating that stiffens sharply in the cold can load solder joints of large chip parts during thermal cycling.

### 13.4.2 Staking and bonding

Staking is the application of adhesive to hold a component to the board so that vibration loads pass through the adhesive and not through the leads. Large capacitors, inductors, crystals and tall connectors are typical candidates. The adhesive is placed so that it bonds the body to the board without bridging leads in a way that would load them in thermal expansion, and without filling the gap under a component where it would trap contamination. Wire bundles are tied down and spot-bonded at intervals for the same reason.

Bonding of structural parts (inserts, brackets, labels) uses qualified adhesives with process controls on surface preparation, mixing ratio, pot life and cure. Each adhesive used is a declared material and its process a declared process.

---

## 13.5 Electrostatic discharge control

Many semiconductor parts can be damaged by discharges well below the threshold a person can feel. The damage may be immediate, or it may be latent: a weakened gate oxide that passes test and fails in orbit. ESD control is the set of measures that keep charge from building up on people, tools and materials near sensitive parts, and that provide a controlled path to ground for any charge that does build up.

ECSS-Q-ST-70-61C requires an ESD control programme in accordance with EN 61340-5-1, an ESD coordinator, ESD sensitivity considered when new components are selected, assembly of sensitive devices inside an EPA, control of relative humidity in the EPA, ionisation where fields cannot otherwise be kept within limits, and ESD-protective packaging marked as such for any movement of sensitive items between protected areas [ECSS-Q-ST-70-61C]. Its table of limit values sets resistance-to-ground limits for worksurfaces, flooring, seating and wrist-strap systems.

For a university team, the practical ESD plan has six parts:

1. A marked EPA with grounded dissipative worksurface, wrist-strap points and a common ground point, checked against the limit values at set-up and at intervals.
2. Wrist straps worn and tested at the start of each session, with the test logged.
3. Sensitive parts and boards kept in shielding bags or conductive containers outside the EPA, never in ordinary plastic.
4. No insulating materials (polystyrene cups, plastic folders, ordinary tape) in the EPA; paperwork in dissipative sleeves.
5. Humidity monitored, with work on the most sensitive parts stopped when it falls below the facility's limit.
6. Training for everyone who enters the EPA, including visitors and reviewers, with a record.

Problem 13.7 asks for such a plan for a teaching laboratory that is also used for other classes.

---

## 13.6 Training, certification and the small team

### 13.6.1 What the standards require

Both process standards require trained and certified people and records of their status. ECSS-Q-ST-70-61C requires operators, inspectors and instructors to be certified at an ESA-approved school in compliance with ESA STR-258, or by in-house training authorised by the approval authority, and allows recertification at the school or by an authorised in-house instructor; the supplier is responsible for checking visual acuity to maintain certification [ECSS-Q-ST-70-61C]. ECSS-Q-ST-70-26C Rev.1 requires a skill matrix, certification based on objective evidence of crimp quality, recertification after repeated unacceptable quality or a change in technique, and sets certification validity at two years [ECSS-Q-ST-70-26C-R1C1].

### 13.6.2 Making it work at a university

A student team rarely has an ESA-certified operator. The workable route is a tailored arrangement agreed with the customer or, for a self-funded mission, recorded in the PA plan (Chapter 1) and the tailoring matrix (Chapter 16):

- one or two staff members or experienced students hold an external certification and act as instructors and inspectors;
- students are trained by them on the project's own processes, build test coupons and sample crimps, and are certified in-house for the processes they will use, with the coupons inspected and the samples pull-tested as objective evidence;
- the certification matrix lists who may do what, and expires with a fixed period (two years matches the crimp standard and fits a degree programme);
- the inspector for any flight joint is never the operator who made it;
- every flight board and harness carries a traveller with operator and inspector identities for each step.

The independence of inspection is the same principle as the independence of the PA function in Chapter 1. On a team of six people, the person who built the harness can inspect another person's board, but not their own harness. Chapter 1's organisation chart for a ten-person team shows how to separate the roles when the people cannot be separated.

### 13.6.3 Engineering model first

EOSAT-1's model philosophy is a protoflight model with an engineering model for the avionics [EOSAT1_SERIES_BASELINE]. The engineering model is where students learn the processes. Its boards and harness are built with the flight processes, inspected with the flight criteria and recorded with the flight paperwork, so that by the time the protoflight harness is built the process has been run, the inspection checklist has been tried, and the first nonconformances have already been written and closed.

---

## 13.7 EOSAT-1: the PDM harness and its inspection

### 13.7.1 The harness

EOSAT-1's power distribution module switches nine lines from the battery-fed bus, listed in `eps.yaml: power_lines`: `obc` and `ttc_rx` (non-switchable, always on), and `ttc_tx`, `payload`, `fpa_cooler`, `htr_bat`, `htr_obc`, `aocs_wheels` and `prop` (switchable, off by default). The bus is unregulated and follows the battery: a GomSpace NanoPower BPX 8S-1P pack whose open-circuit voltage runs from 24.0 V empty to 33.6 V full, 28.8 V nominal (`eps.yaml: battery`). Each line has an overcurrent protection that trips in 50 ms, with thresholds in `simulation.yaml: eps.overcurrent.thresholds_a` described in the file as about 150 % of nominal at 28 V. The switchable lines are also shed one by one as the bus falls, each at its own level in `simulation.yaml: eps.load_shed.levels_v` (payload 28.4 V, FPA cooler 27.8 V, transmitter 27.2 V, AOCS 26.5 V, propulsion 26.1 V), so a shed line never sees a bus voltage below its level.

This worked example takes the harness from the PDM to the units as one helical bundle carrying each line as a supply and return pair, so $N = 18$ conductors, in 24 AWG wire following Dugan's guidance [DUGAN-NEPP]. That layout, and a one-way run of 0.5 m, are assumptions of this example; the harness drawing does not exist in the configuration.

### 13.7.2 Inputs

**Table 13.3** — Inputs to the harness worked example and their sources.

| Input | Value | Source |
|---|---|---|
| Bus voltage range | 24.0–33.6 V, 28.8 V nominal | `eps.yaml: battery.soc_0_v, soc_100_v, voltage_nom` |
| OBC line | 6.0 W | `eps.yaml: obc_power_w` |
| Receive chain (`ttc_rx`) | 1.5 W | `eps.yaml: transponder_rx_power_w` |
| Transmitter, HIGH tier (`ttc_tx`) | 11.0 W | `eps.yaml: transponder_hi_power_w` |
| Payload, imaging | 5.5 W | `eps.yaml: payload_power_w` |
| FPA cooler | 15.0 W | `eps.yaml: fpa_cooler_power_w` |
| Battery heater, OBC heater | 8.0 W, 4.0 W | `simulation.yaml: eps.line_power_w` |
| AOCS line | 12.0 W | `simulation.yaml: eps.line_power_w.aocs_wheels` |
| Propulsion line | 82.0 W (iodine thruster: 60 W firing + 20 W reservoir heater + 2 W PPU; former module 14.0 W) | `simulation.yaml: eps.line_power_w.prop` |
| Overcurrent thresholds | 0.3–4.0 A per line (prop 4.0 A) | `simulation.yaml: eps.overcurrent.thresholds_a` |
| Load-shed levels; over-voltage flag | 28.4, 27.8, 27.2, 26.5, 26.1 V; 34.0 V | `simulation.yaml: eps.load_shed.levels_v; eps.bus_protection.ov_v` |
| Wire derating | Table 13.2 | MSFC-STD-3012A |
| Bundle, wire, run | $N = 18$, 24 AWG, 0.5 m one way | assumption of this example |

### 13.7.3 Method

The worst-case convention is the one Chapter 10 uses for the same lines, so that the two chapters quote the same currents. Electronic loads with their own DC/DC converters draw roughly constant power, so their current is highest at the lowest bus voltage they can see: their load-shed level, or 24.0 V for the two lines that are never shed, $I = P/V_{\min}$. The propulsion line is treated the same way at its 26.1 V shed level. Heaters are resistors: taking the rated power at 28.8 V, $R = V_{\mathrm{nom}}^2/P$, and the current $V/R$ is highest at the top of the range, taken as the 34.0 V over-voltage flag. The ratio of each trip to the load uses the 28 V reference of the configuration comment. Each worst-case current is compared with the derated bundle current of Table 13.2, and each overcurrent threshold is compared both with the line current it is meant to watch and with the wire it is meant to protect. An overcurrent trip protects the harness only if it opens before the wire exceeds its rating, so the trip must sit below the derated wire current; it avoids nuisance trips only if it sits comfortably above the load, including inrush.

### 13.7.4 Results

**Table 13.4** — EOSAT-1 PDM line currents at the worst-case bus voltage and at the 28 V reference, the configured trip threshold, and the ratio of the trip to each current.

| Line | Power (W) | Worst-case bus (V) | $I_{\mathrm{worst}}$ (A) | $I$ at 28 V (A) | Trip (A) | Trip / $I_{28}$ | Trip / $I_{\mathrm{worst}}$ |
|---|---|---|---|---|---|---|---|
| obc | 6.0 | 24.0 | 0.250 | 0.214 | 2.00 | 9.33 | 8.00 |
| ttc_rx | 1.5 | 24.0 | 0.062 | 0.054 | 0.30 | 5.60 | 4.80 |
| ttc_tx | 11.0 | 27.2 | 0.404 | 0.393 | 1.00 | 2.55 | 2.47 |
| payload | 5.5 | 28.4 | 0.194 | 0.196 | 2.50 | 12.73 | 12.91 |
| fpa_cooler | 15.0 | 27.8 | 0.540 | 0.536 | 1.00 | 1.87 | 1.85 |
| htr_bat | 8.0 | 34.0 | 0.328 | 0.286 | 0.50 | 1.75 | 1.52 |
| htr_obc | 4.0 | 34.0 | 0.164 | 0.143 | 0.30 | 2.10 | 1.83 |
| aocs_wheels | 12.0 | 26.5 | 0.453 | 0.429 | 0.80 | 1.87 | 1.77 |
| prop | 82.0 | 26.1 | 3.142 | 2.929 | 4.00 | 1.37 | 1.27 |

*[Source: `analysis/ch13_harness.py`; inputs Table 13.3. The `prop` line is the iodine thruster's 82 W since 4 December 2026 (`simulation.yaml` `eps.line_power_w.prop`, trip 4.0 A); the former module's line was 14 W with a 0.80 A trip, 0.536 A worst case.]*

Reading the table against the wire derating gives the following.

**Load against wire.** The largest current is now the propulsion line's, 3.142 A at its 26.1 V shed level, 2.06 times the 1.53 A derated rating of a 24 AWG conductor of 150 °C wire in the bundle and 1.34 times the 2.35 A rating for 200 °C wire; one 24 AWG pair cannot carry it, and over 2 × 0.5 m it drops 246 mV. Three paralleled pairs carry 1.05 A each, inside both ratings (finding D4-DR-16). Of the other lines the largest is the FPA cooler's, 0.540 A at its 27.8 V shed level, 0.35 of the 150 °C rating; those fit 24 AWG with a wide margin. The voltage drop sanity check agrees: 24 AWG copper has a resistance of 78.4 mΩ/m, so the cooler loses 42 mV over a 2 × 0.5 m loop, 0.15 % of the bus voltage at its shed level.

**Trip against load.** The ratio of trip to the 28 V current spans 1.37 to 12.73, against the 1.5 the configuration comment states. The heater, cooler, AOCS and transmitter lines sit between 1.75 and 2.55, a setting with room for inrush. The propulsion line now sits at 1.37, and only 1.27 times its worst-case current, below the configuration's own 1.5 (S3 finding S3-DR-27). The `ttc_rx`, `obc` and `payload` lines sit at 5.60, 9.33 and 12.73 times their 28 V current.

**Trip against wire.** Figure 13.3 shows the consequence. The payload trip of 2.5 A is above the derated bundle current of 24 AWG wire even for 200 °C wire (2.35 A). The OBC trip of 2.0 A is above the rating for 150 °C wire (1.53 A). A partial short on either line, drawing a current between the derated rating and the trip, would be allowed to persist indefinitely and would overheat the conductor inside the bundle, where it can damage the insulation of the neighbouring wires. The OBC line is worse placed than the table suggests: `obc` and `ttc_rx` are non-switchable, and the simulator's EPS model (`eps_basic.py`) applies the overcurrent trip only to switchable lines, so their configured thresholds are never enforced. Chapter 5 records that gap as a separate finding (D4-DR-04, no fault protection on the non-switchable lines); this chapter takes the payload line. Chapter 11 adds a second reason to look at the payload trip: with 2.3 A of headroom between load and trip, a single-event latch-up in a part behind the payload's converter cannot be seen at line level (D4-DR-10).

![Figure 13.3](figures/out/fig_d4_13_3_trip_coordination.png)

**Figure 13.3** — EOSAT-1 PDM line currents at the worst bus voltage (bars), configured overcurrent trip levels (triangles), and the derated current of one 24 AWG conductor in the 18-wire bundle for 200 °C wire (dashed) and 150 °C wire (dotted).

*[Source: `simulation.yaml: eps.overcurrent`; `eps.yaml`; MSFC-STD-3012A; `analysis/ch13_harness.py`.]*

### 13.7.5 Sanity checks

- **Limiting case.** At 28.8 V the resistive model returns the rated power by construction (8 W / 28.8 V = 0.278 A for the battery heater), and at 34.0 V it gives 0.328 A, the value Chapter 10's script computes independently for the same heater.
- **Second implementation.** Every worst-case current and trip ratio in Table 13.4 agrees with `analysis/ch10_derating.py`, written separately for Chapter 10.
- **Second route.** The 150 °C bundle value is $4.7 \times 0.65 \times 0.5 = 1.53$ A by hand, as the script gives.
- **Dimensional check.** $\rho/A = 1.724 \times 10^{-8}\ \Omega\,\mathrm{m} / 0.22 \times 10^{-6}\ \mathrm{m^2} = 0.0784\ \Omega/\mathrm{m}$.
- **Bound.** All nine lines on at once, with no shedding, at 24.0 V would draw 6.04 A in total (3.21 A with the former 14 W propulsion line), which is the current the battery feed into the PDM must carry; that feed is a separate conductor (or pair of conductors) sized on its own and kept out of the 18-wire bundle.

A side result is worth recording for the power budget. A resistive heater rated at 8 W at 28.8 V dissipates 11.15 W at 34.0 V, so near the top of the battery range the battery heater draws about 40 % more than the constant 8 W billed in `simulation.yaml`. In practice the heater runs when the battery is cold, which tends to be in eclipse and at lower state of charge, so the effect on the budget is small; S3, *Spacecraft Power Systems*, owns that question.

### 13.7.6 Design-review finding

**D4-DR-16 — The iodine thruster's 82 W line exceeds one 24 AWG pair and loads the PDM input connector beyond its derating (4 December 2026).** The propulsion line's worst-case current of 3.142 A is above the derated bundle rating of a 24 AWG conductor for 150 °C and 200 °C wire, and its configured 4.0 A trip is above both as well, so a partial short between the rating and the trip would persist. Three paralleled 24 AWG pairs carry 1.05 A each and pass; the PFM harness case of the series' harness tool runs that arrangement (design note §11, item 4). With every line on, the PDM input carries about 5.95 A, 1.19 times the J1 connector rating at the 0.75 derating limit (design note, from the series' PCB tool). Options: (a) three paralleled pairs for the `prop` line and a trip coordinated with them; (b) a flight rule that excludes imaging and the high-rate transmitter during arcs, which brings the input inside the J1 derating; (c) a larger input connector. Owner: D4 with S3 (S3-DR-27) and S5.

**D4-DR-13 — The payload line's overcurrent trip is not coordinated with the harness.** The configured payload trip of 2.5 A is 12.73 times the line current at 28 V and exceeds the derated current of a 24 AWG conductor in the PDM bundle for either wire rating (2.35 A for 200 °C wire, 1.53 A for 150 °C wire). A fault current between the wire rating and the trip would not be cleared. The OBC line's 2.0 A threshold would exceed the 150 °C rating as well, but it is not enforced at all (D4-DR-04, Chapter 5). The configuration comment ("about 150 % of nominal") describes, approximately, only the heater, cooler, AOCS and propulsion lines.

*Options.* (a) Lower the payload trip to about twice the worst-case current plus measured inrush, of the order of 0.5 A, set from inrush measurements on the engineering model, and give the OBC line the same treatment when D4-DR-04 is resolved. (b) Keep the trip and use 22 AWG for the payload line (3.25 A for 200 °C wire, 2.11 A for 150 °C wire in the bundle), which covers the 2.5 A trip only for 200 °C wire. (c) Keep it and accept the condition on a written analysis that the payload's own supply limits its fault current below the wire rating.

*Recommendation in this book.* Option (a), with the trip verified on the engineering model by inrush measurement and by an injected fault at a current just above the new setting. A trip near 0.5 A also cuts the headroom that hides a latch-up current on the payload line from about 2.3 A to about 0.3 A, which helps with D4-DR-10 without solving it. The decision belongs to S3, *Spacecraft Power Systems*, which owns the PDM; the harness derating rule belongs to this volume. The finding is listed in Appendix F.

### 13.7.7 The inspection checklist

The checklist of Table 13.5 is written for the EOSAT-1 protoflight PDM harness and is used at the mandatory inspection points of the harness traveller. It is a working document: the first harness built on the engineering model will show which items need rewording.

**Table 13.5** — Inspection checklist for the EOSAT-1 PDM harness.

| Step | Inspection point | Criterion | Evidence |
|---|---|---|---|
| 1 | Materials receipt | Wire type, size and batch match the wiring list and the DML; connectors and contacts match the DCL; certificates of conformity present | Receipt record, CoC |
| 2 | Tool readiness | Crimp tool identity, seal intact, calibration in date, go/no-go check passed this shift | Tool logbook |
| 3 | Set-up samples | Four samples per crimp configuration; three pulled, each ≥ 75 % of intrinsic wire strength (24 AWG typical 60 N); fourth retained | Project logbook, retained sample |
| 4 | Stripping | No nicked, cut or scraped strands; insulation clearance within limits for the size | Visual at 4–10×; traveller stamp |
| 5 | Each crimp, before insertion | Wire visible in inspection hole; no strands outside barrel; barrel not cracked; insulation clearance correct | Visual; traveller stamp (inspector ≠ operator) |
| 6 | Contact insertion | Contact seated and retained (retention test with the specified tool); correct cavity per wiring list | Traveller stamp |
| 7 | Bundle | Route and length per formboard drawing; bend radii; tie spacing; no insulation damage; identification legible | Visual; traveller stamp |
| 8 | Electrical test | Continuity of every line pair; isolation between lines and to structure; insulation resistance and dielectric withstanding voltage at the specification's levels | Test report |
| 9 | Cleanliness and bake-out | Harness cleaned; connectors and potting baked out per the DPL | Process record |
| 10 | Final | Harness matches the as-built list; all nonconformances dispositioned; traveller complete | EIDP entry (Chapter 15) |

*[Source: steps assembled from ECSS-Q-ST-70-26C Rev.1, NASA-STD-8739.4A and DUGAN-NEPP; the format is this book's.]*

---

## 13.8 Grounding and bonding as product assurance

The design of the grounding scheme belongs to S3, *Spacecraft Power Systems*, and the electromagnetic compatibility tests to V1, *Assembly, Integration and Test*. Product assurance has a narrower task: to see that the scheme exists as a controlled document, that what is built matches it, and that the measurements proving so are on record. On a spacecraft assembled from bought boards that task is larger than it sounds, because each board arrives with its own answer to the question of how its 0 V meets the structure.

### 13.8.1 The scheme as a controlled drawing

The grounding scheme is one drawing, under configuration control, showing every tie between electronics 0 V and structure and every bond between structural parts. For EOSAT-1 the series position is a single reference point: the power return is tied to structure at one place, at the power distribution module, on the load side of the return-leg separation switch (§8.3.3), and the structure carries no return current by design [EOSAT1_SERIES_BASELINE]. Radio-frequency units are the standing exception, since a coaxial shield joins case and 0 V wherever it lands; the drawing shows each such bond as deliberate.

Every bought board is given a **grounding class** from its option sheet and from the measurement at incoming inspection (§15.5.1): mounting holes tied directly to 0 V; tied through a capacitor in parallel with a high-value resistor; open; or tied through a coaxial shield. Vendors differ. Published option sheets show boards whose holes are tied directly by default, boards tied through capacitors with 510 kΩ or 1 MΩ, and boards whose default is no connection, and several vendors' documents do not say. A board of the first kind, mounted on conductive spacers, makes a second hard tie that the scheme did not intend; a stack of the last kind has no tie at all unless the scheme supplies it. The class of each board is entered on the drawing, and a board whose class is unknown is not integrated until it has been measured.

### 13.8.2 Measurements at integration

Two kinds of measurement verify the scheme, and both are mandatory inspection points.

**Bonding.** Each structural joint and each unit-to-structure bond that the drawing calls out is measured with a four-wire milliohm meter. The limit depends on what the bond is for. NASA-STD-4003A gives 2.5 mΩ or less for a radio-frequency bond, 0.1 Ω or less for a bond that must carry fault current, and 1.0 Ω or less for a bond that only drains static charge [NASA-STD-4003A]; the ECSS electromagnetic compatibility standard is understood to ask for less than 5 mΩ from an equipment bonding stud to structure and less than 20 mΩ from any structure point to the reference (values from a 2021 review draft of ECSS-E-ST-20-07C Rev.2, to be confirmed against the issued standard). The drawing states which limit applies to each bond. Surface finish decides whether a limit can be met: a hard-anodised surface is an insulator, so the rail faces that touch the dispenser, which the CubeSat Design Specification requires to be hard anodised, cannot be bond paths, and faying surfaces inside the structure need a conductive finish.

**Isolation.** With the single reference tie opened and no coaxial cables fitted, the resistance from 0 V to structure is measured. On a spacecraft with one hard tie and nothing else the reading would be an open circuit, and the classical pass criterion is a high minimum resistance. Bought boards change the criterion. Each board tied through a resistor and capacitor adds its resistor in parallel, so the expected reading is the parallel combination of the declared ties, and the test passes when the measurement agrees with that prediction. A reading far below it means an undeclared tie: a board of the direct-tie kind, a connector shell, a mounting screw through a ground pour. The measurement is repeated with the tie closed, and with the separation switches open to show that the battery return has no path around the return-leg inhibit. As each board is added to the stack the reading is taken again, so that an unexpected tie is found at the board that causes it.

### 13.8.3 The record

The results are kept as one table per spacecraft in the end item data package (§15.6.2): for each bond, its limit, the measured value, the instrument and the date; for each board, its grounding class as ordered and as measured; and the isolation readings at each integration step against their predicted values. The table is reviewed at the test readiness review before any electromagnetic compatibility or charging-related test, and again after any rework that opens a bonded joint. D3, *The Space Environment and Its Effects*, sets the charging requirements the bonds serve (its DES-CHG-02 and §9.4.3).

*[Source: NASA-STD-4003A with Change 1 (bonding classes); ECSS-E-ST-20-07C Rev.2 review draft, February 2021 (bonding values, to be confirmed against the issued standard); CDS-R14.1 2.2 (rail finish); vendor option sheets as surveyed for the GenCube project, December 2026 (hole-tie defaults; vendors not named); series baseline (grounding position)]*

## Summary

Workmanship processes are qualified, run by certified people with controlled tools, inspected against written criteria and recorded. The open census of CubeSat failures attributes a large share to assembly and integration, which no constant-rate prediction can represent, so process control and inspection carry much of the reliability of a small spacecraft. ECSS-Q-ST-70-61C sets the facility, materials, inspection magnification and certification for soldering; ECSS-Q-ST-70-26C Rev.1 sets tool control, sample pull tests at 75 % of intrinsic wire strength and two-year certification for crimping. A three-sample pull test verifies the tool setting; for the population, three passes show only $R \ge 0.464$ at 90 % confidence, so the population rests on the process controls and on inspection of every crimp. Harness wires are derated for vacuum and for bundling, and every overcurrent trip must sit below the derated current of the wire it protects. On EOSAT-1 the load currents fit 24 AWG with wide margin (worst line 0.35 of the 150 °C rating), but the payload trip is set above the wire rating for either wire temperature class, which this chapter records as finding D4-DR-13; the OBC line's threshold is not enforced at all, which Chapter 5 records. Grounding and bonding are verified as workmanship is: against a controlled drawing, by measured bond resistances with a stated limit for each bond, by an isolation reading compared with the value the declared ties predict, and by a grounding class for each bought board set at incoming inspection, all kept in one table of the end item data package.

---

## Problems

**13.1** Compute the worst-case current drawn by each EOSAT-1 PDM line, treating electronic loads as constant power at their load-shed level (24.0 V if never shed) and heaters as resistors rated at 28.8 V operating at the 34.0 V over-voltage flag. Which lines draw their highest current at the top of the battery range, and why?

**13.2** A harness contains 40 crimps. (a) If the per-crimp defect rate is $10^{-3}$, what is the probability that at least one crimp is defective? (b) Repeat for $10^{-2}$. (c) How many consecutive passing pull tests would demonstrate a per-crimp reliability of 0.99 at 90 % confidence? Use your answers to write a one-paragraph inspection plan.

**13.3** Using the MSFC-STD-3012A rule, find the derated current of one 24 AWG conductor of 200 °C wire in a bundle of 10 wires.

**13.4** For the 18-wire PDM bundle, what is the derated current of a 22 AWG conductor of 200 °C wire and of 150 °C wire? With 22 AWG on the payload line, is the configured 2.5 A trip covered by the wire rating in each case?

**13.5** A ceramic chip capacitor on the EPS board is found shorted after protoflight thermal cycling. It was replaced by hand soldering during an earlier rework. List the likely cause, the evidence you would collect (including destructive physical analysis), the immediate and corrective actions, and the process control that prevents recurrence.

**13.6** For 26 AWG wire, the typical minimum crimp strength is 45 N and the conductor cross-section 0.15 mm². Compute the implied intrinsic wire strength and the minimum ultimate tensile strength of the conductor.

**13.7** Write an ESD control plan for a teaching laboratory that is used for flight-model assembly two days a week and for other classes the rest of the time.

**13.8** Write a process FMECA row (process step, failure mode, cause, effect, detection, severity, control) for the masking step of conformal coating, and a second row for the cure step.

**13.9** Compute the voltage drop on the FPA cooler line at its 27.8 V shed level for a 0.5 m one-way run of 24 AWG copper, and express it as a percentage of the bus voltage.

**13.10** The battery heater is a resistor rated at 8 W at 28.8 V. What power does it dissipate at the 34.0 V over-voltage flag? Explain why the effect on EOSAT-1's orbit-average power budget is likely to be small.

### Answers

**13.1** obc 0.250; ttc_rx 0.062; ttc_tx 0.404; payload 0.194; fpa_cooler 0.540; htr_bat 0.328; htr_obc 0.164; aocs_wheels 0.453; prop 0.536 A. The two heater lines peak at the top of the range because a resistor's current rises with voltage; constant-power loads draw less as the voltage rises.

**13.2** (a) 0.0392. (b) 0.331. (c) 230. The plan rests on 100 % visual inspection of every crimp before insertion and on tool control, with three-sample pull tests verifying the setting at the start of the run.

**13.3** Factor $(29 - 10)/28 = 0.679$; $4.7 \times 0.679 = 3.19$ A.

**13.4** 3.25 A (200 °C) and 2.11 A (150 °C). The 2.5 A trip is covered for 200 °C wire and not for 150 °C wire.

**13.5** Thermal shock from local iron heating cracked the dielectric (see §13.2.4). Evidence: rework records and operator, iron temperature log, microsection of the failed part by destructive physical analysis showing a crack originating at a termination. Actions: NCR, replace by reflow or with preheat, inspect other hand-reworked chip capacitors on the board; corrective action to ban direct iron contact on chip ceramics and require preheat in the process.

**13.6** 60 N; 400 MPa.

**13.7** Open answer; it should contain the six elements of §13.5 and add a set-up and verification step each time the room is converted for flight work.

**13.8** Open answer. Masking: failure mode "coating enters connector", cause "mask lifted or missing", effect "intermittent contact or no mating", detection "UV inspection before cure", control "masking checklist and inspection". Cure: failure mode "under-cure", cause "oven temperature or time out of range", effect "soft coating, outgassing above limit", detection "oven record and hardness check on witness coupon", control "calibrated oven with recorded profile".

**13.9** 42 mV; 0.15 %.

**13.10** 11.15 W. The heater runs mainly when the battery is cold, typically in eclipse and at reduced state of charge, so the bus is rarely near the top of its range when the heater is on.

---

## References

- [CDS-R14.1] The CubeSat Program, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, Cal Poly SLO, February 2022.
- [DUGAN-NEPP] Dugan, M. P., *EEE Parts Selection for Small Spacecraft Missions*, NASA GSFC, NEPP EEE parts for small missions workshop.
- [ECSS-Q-ST-10-09C-R1] ECSS, *Nonconformance control system*, ECSS-Q-ST-10-09C Rev.1, 1 March 2018.
- [ECSS-Q-ST-30-11C-R2] ECSS, *Derating — EEE components*, ECSS-Q-ST-30-11C Rev.2, 23 June 2021.
- [ECSS-Q-ST-70C-R2] ECSS, *Materials, Mechanical Parts and Processes*, ECSS-Q-ST-70C Rev.2, 15 October 2019.
- [ECSS-Q-ST-70-26C-R1C1] ECSS, *Crimping of high-reliability electrical connections*, ECSS-Q-ST-70-26C Rev.1, 15 March 2017, Corrigendum 1, 1 June 2017.
- [ECSS-Q-ST-70-61C] ECSS, *High reliability assembly for surface mount and through hole connections*, ECSS-Q-ST-70-61C, 8 April 2022.
- [EOSAT1_SERIES_BASELINE] Editor's register of series-wide EOSAT-1 decisions, `books/kit/EOSAT1_SERIES_BASELINE.md`, 1 December 2026 (grounding and inhibit lines added 15 December 2026).
- [KAMINSKIY-GSFC-2015] Kaminskiy, M., *CubeSat Data Analysis*, NASA GSFC Code 371, November 2015.
- [MSFC-STD-3012A] NASA MSFC, *EEE Parts Management and Control Requirements for MSFC Space Flight Hardware*, MSFC-STD-3012 Rev. A, 14 February 2012.
- [NASA-STD-4003A] NASA, *Electrical Bonding for NASA Launch Vehicles, Spacecraft, Payloads, and Flight Equipment*, NASA-STD-4003A with Change 1 (as read for the GenCube survey, December 2026; to be re-verified).
- [NASA-STD-8739.1] NASA, *Workmanship Standard for Polymeric Application on Electronic Assemblies*, NASA-STD-8739.1.
- [NASA-STD-8739.4A] NASA, *Workmanship Standard for Crimping, Interconnecting Cables, Harnesses, and Wiring*, NASA-STD-8739.4A, Change 4, 13 April 2022.
- [SSRI-KB] NASA Small Spacecraft Systems Virtual Institute, *Small Satellite Reliability Initiative Knowledge Base*.
- [SWARTWOUT-2013] Swartwout, M., "The First One Hundred CubeSats: A Statistical Look", *Journal of Small Satellites* 2(2), 213–233, 2013.

Further reading (closed): IPC J-STD-001 and its space addendum.
