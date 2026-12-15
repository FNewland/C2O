# Appendix F — Register of Design-Review Findings

Every chapter of this book analyses the EOSAT-1 baseline as it stands, and where the analysis exposes a problem the chapter presents it as a design-review finding: what was found, the analysis behind it, the options and a recommendation. This register collects the twenty findings of the volume under their final identifiers, V1-DR-01 to V1-DR-20, in the order in which the book first raises them. Where two chapters develop the same finding it carries one identifier, and the register says which chapters develop it. Owners are named by volume; a finding that another volume owns stays open in V1 until that volume's answer is reflected in the EOSAT-1 configuration or the series baseline.

The register follows the series rule for identifiers (`<VOL>-DR-nn`, EOSAT-1 series baseline). Findings that the series baseline already lists as shared across volumes are marked *series*; V1 teaches them and verifies the answer, and does not settle them alone.

## F.1 Summary

**Table F.1** — V1 design-review findings.

| ID | Finding | Chapters | Owner | Affects (Appendix B) |
|---|---|---|---|---|
| V1-DR-01 | Unallocated dry mass: 10.90 kg identified against 12.0 kg; 1.10 kg (9.2 % of dry, 8.9 % of wet mass) to be located by measurement and reconciled; wet 12.378 kg above the CDS 6U typical 12.00 kg (*series*) | 1, 12 | S1 with V1 mass properties; V2 for the dispenser waiver | R01, R03 |
| V1-DR-02 | First RF transmission (UHF beacon) at about 31 min, 14 min before the CDS 45 min rule (*series*, V1-X16) | 2, 6, 12, 15 | V2 with V1 verification | R18 |
| V1-DR-03 | LSP 70 °C bake-out 25 K above the battery red-high limit and 10 K above the BPX discharge maximum | 2, 5 | V1 (Ch. 5), launch provider acceptance | R25 |
| V1-DR-04 | Thermal-vacuum temperatures omit the uncertainty allowance on uncorrelated predictions; GEVS route ±15 °C capped at the allowable range; OBC cold target −25 °C, 2.6 K short of GEVS | 3, 10 | V1 with S2 | R23 |
| V1-DR-05 | Battery-out 70 °C bake exceeds the imager's 65 °C survival rating by 5 K and PA and gyro alarm limits by 5 K and 10 K | 5, 10 | V1 (Ch. 5); P1, S6, S8 for non-operating ratings | R25 |
| V1-DR-06 | Battery-direct bus above 30 V for SoC above 62.5 %, outside the ECSS-E-ST-20 allowance to omit ESD testing; 33.27 V at the planned launch SoC | 5, 15 | S3 | – |
| V1-DR-07 | Separation timer of 1800 s equals the CDS 30 min deployable minimum with zero margin, for any deployable released automatically at timer expiry | 6, 15 | V1, S7 for the flight software | R17 |
| V1-DR-08 | COM-001 step 6 reads `eps.eclipse_flag` (0x0108) as "total load power" instead of `eps.power_cons` (0x0106); the static procedure audit cannot detect it | 7 | O1 and the simulator procedure set | R29 |
| V1-DR-09 | Half of COM-001's verifications (7 of 14) cannot be converted into telemetry checks; operations cards need a constrained verification form to serve as AIT procedures | 7 | Simulator owner, O1 | R29 |
| V1-DR-10 | AOCS suite line yellow-high (0.7 A) leaves 12 % above the FINE_POINT average at 24.0 V and 29 % at 27.7 V; transients not covered | 8 | S4, S3 | – |
| V1-DR-11 | Planned campaign accumulates 336 powered hours against the GEVS 1000 h baseline, 350 h failure-free and 200 h in vacuum; no tailoring recorded | 8 | D4, project product assurance | – |
| V1-DR-12 | Sine test returns to the baseline: S1's stowed first-mode goal of 100 Hz is below the 150 Hz GEVS threshold, and the dispenser is rail-style | 9 | V1 with S1 | R22 |
| V1-DR-13 | A single-zone chamber cannot test the bus to its targets because the imager governs both plateaus (OBC 14.8 K and 14.9 K short); a second zone at the −Z face is required; TT&C, AOCS and tank limits missing | 10 | V1 with S2, S5, S8 | R23 |
| V1-DR-14 | Four system thermal-vacuum cycles meet a third of the GEVS 12-cycle goal when supplier cycles are undocumented | 10, 14 | V1, D4 | R23 |
| V1-DR-15 | The FPA cooler cannot regulate at the hot cycling plateau (extrapolated floor about +15.4 °C); set-point criteria moved to the hot balance case | 10 | P1, S2 | R11 |
| V1-DR-16 | Four uplink baselines (manual, S8, planning file, simulator constant) spread over 35.5 dB; no receiver noise temperature in `ttc.yaml` | 11, 13 | S8, simulator owner | R09 |
| V1-DR-17 | The AIT red-low for the OBC (−25 °C, V1-X15, Ch. 7) equals the Ch. 10 cold plateau target: zero margin against the chamber's control tolerance | 7, 10, 14 | V1 | R23 |
| V1-DR-18 | The UHF beacon, powered from the non-switchable receiver line, has two physical RF inhibits (deployment switch, RBF pin) where CDS and LSP-317 ask for three | 15 | S3, S8; V2 for the launch-provider position | R27 |
| V1-DR-19 | The iodine thruster in bake-out and TVAC: the 70 °C and 60 °C bakes are 20 K and 10 K above the unit's listed +50 °C operating maximum, and a heated reservoir with an open feed path can release up to 0.24 g of iodine over the 60 °C bake (upper bound) | 5, 10 | S5 with the supplier; V1 for the bake and TVAC procedures | R30 |
| V1-DR-20 | Battery energy against the 100 Wh figure of the 6U specification: R04 is a floor at 100 Wh, clause 3.1.5 of the 6U specification is a ceiling at 100 Wh, and S3 computes 100.8 Wh for the pack | 2, 8, 12 | S3 for the energy statement; V2 for the launch provider's position; V1 for the measurement | R04 |

*[Source: Chapters 1–15 of this book; analysis/NUMBERS_ch*.md]*

## F.2 The findings

### V1-DR-01 Unallocated dry mass (*series*)

*Found.* The thermal-network node masses and named units sum to 10.90 kg against the 12.0 kg dry mass; 1.10 kg is unallocated (harness, fasteners, brackets, second units of redundant pairs, the UHF beacon, and the 0.33 kg that the iodine thruster saves against the former 1.15 kg monopropellant module, which `prop.yaml` holds as margin). At an unknown position it is worth up to 4.0 mm of centre-of-gravity uncertainty along CDS X. The wet mass of 12.378 kg is 0.378 kg above the CDS 6U typical figure, inside the 6UXL slot limit. *Options.* Allocate the 1.10 kg item by item from datasheets; carry it as an explicit line; re-baseline after weighing. *Recommendation.* Weigh every unit and harness segment as it is integrated, build the as-built mass list, and reconcile it with the measured mass properties and S1's model before the centre of gravity and inertia are used for separation analysis or control gains. *Developed in* Chapter 1 (identification) and Chapter 12 (measurement).

### V1-DR-02 First transmission before the 45-minute rule (*series*)

*Found.* The beacon starts when the separation timer expires and the boot loader runs, about 31 minutes after separation, against the CDS and LSP-317 rule of no transmission before 45 minutes (V1-X16; O1 Ch. 14). *Options.* A transmitter inhibit timer of at least 45 minutes; a launch-provider waiver; a longer separation timer. *Recommendation.* The inhibit timer, verified by the timer and inhibit test of Chapter 12 on the flight configuration, with the waiver as fallback. A 45-minute timer costs 1.9 % of battery capacity at the 7.5 W boot-loader load (Ch. 15). *Developed in* Chapters 2 and 12; carried in Chapters 6 and 15.

### V1-DR-03 Bake-out against the battery limits

*Found.* The LSP-317 bake at 70 °C for at least 3 h is 25 K above the battery's 45 °C red-high limit and 10 K above the BPX discharge maximum of 60 °C; the LSP alternative of 60 °C is still 15 K above the red-high limit. *Options.* Battery-out system bake plus a separate battery bake with a TQCM end criterion (V1-X08); reduced temperature for longer with the provider's agreement; waiver with outgassing data. *Recommendation.* The battery-out bake, with the temperature set by V1-DR-05. *Developed in* Chapter 2; the bake-out plan is in Chapter 5.

### V1-DR-04 Thermal-vacuum temperatures and the uncertainty allowance

*Found.* V1-X06 applied ±10 °C to uncorrelated simulator predictions. GEVS defines the system protoflight condition as at least 10 °C beyond margined predictions that already include a 5 °C uncertainty allowance (±15 °C); ECSS gives ±20 K. *Options.* Keep ±10 °C; adopt ±15 °C capped at the allowable range; run thermal balance first, correlate and then set the plateaus. *Recommendation.* ±15 °C capped at the allowable range (OBC −25.0 to +48.0 °C, 2.6 K short of GEVS at the cold end, recorded for waiver or unit evidence), with the balance cases first in the chamber run so that a gross model error can still move the plateaus. *Developed in* Chapter 3 (first pass) and Chapter 10 (analysis and targets).

### V1-DR-05 Bake-out against the imager and other ratings

*Found.* With the battery out, the 70 °C bake still exceeds the TriScape100-class imager's 65 °C survival rating by 5 K and the S-band PA and gyro alarm limits by 5 K and 10 K. *Options.* Battery-out at 60 °C for at least 6 h; 70 °C with the imager removed and baked by its supplier; a lower temperature with a TQCM criterion by agreement. *Recommendation.* 60 °C for at least 6 h, battery out, with a TQCM as second criterion; non-operating ratings to be supplied by P1, S6 and S8. *Developed in* Chapter 5; noted in Chapter 10.

### V1-DR-06 Bus voltage and ESD testing

*Found.* The battery-direct bus exceeds 30 V above 62.5 % state of charge (32.64 V at the simulator's 90 % separation SoC, 33.27 V at the 96.6 % predicted launch SoC of Chapter 15), so the ECSS-E-ST-20 condition for omitting the ESD test is not met by the bus voltage alone. *Options.* ESD or secondary-arc test on representative hardware; justification from the array string design and spacing; a regulated bus below 30 V. *Recommendation.* The justification, owned by S3, with the test as fallback. *Developed in* Chapter 5; launch SoC from Chapter 15.

### V1-DR-07 Separation timer margin

*Found.* The 1800 s timer equals the CDS 30-minute minimum for deployables. A timer of tolerance δ must be set to 1800/(1 − δ) s to be sure: 1818.2 s at 1 %. The EPS manual describes an automatic antenna release at timer expiry, while Chapter 12 finds the wings and S-band antenna ground-commanded; the finding applies to whatever the timer releases. *Options.* Lengthen to 31 minutes; demonstrate and accept zero margin; one timer of at least 45 minutes for deployables and transmitters, which also closes V1-DR-02. *Recommendation.* The single 45-minute timer if the power budget allows (Chapter 15 shows it does, at 1.9 % of capacity), otherwise 31 minutes plus a separate transmitter inhibit. *Developed in* Chapter 6; timer arithmetic in Chapter 15 and Appendix D.

### V1-DR-08 Mislabelled parameter in COM-001

*Found.* Step 6 of the power-system commissioning card requests 0x0108 (`eps.eclipse_flag`, a boolean) as "total load power"; the intended parameter is 0x0106 (`eps.power_cons`). The procedure audit passes it because the parameter exists. *Options.* Correct the card; add an audit rule comparing a request's comment or units with the catalogue; both. *Recommendation.* Both. *Developed in* Chapter 7.

### V1-DR-09 Verification lines that cannot be machine-converted

*Found.* Seven of COM-001's fourteen verifications are written in a form that cannot be turned into telemetry checks, and the Markdown adapter converts none, so AIT procedures derived from operations cards need a manual conversion step. *Options.* A constrained verification form (parameter, operator, value, tolerance, timeout) with adapter support; separate AIT procedures; manual conversion with review. *Recommendation.* The constrained form for new and revised cards, manual conversion with review meanwhile. *Developed in* Chapter 7.

### V1-DR-10 AOCS suite line current limit

*Found.* The 0.7 A yellow-high limit on the AOCS suite line leaves 12 % above the FINE_POINT average current at 24.0 V and 29 % at the 27.7 V EPS-safe level; wheel spin-up transients are not covered by the average. *Options.* Measure on the FlatSat and set the limit from the measured peak; add a persistence filter; accept transient alarms in AIT. *Recommendation.* Measure, with the filter if the transients justify it. *Developed in* Chapter 8.

### V1-DR-11 Operating hours

*Found.* The planned campaign gives 337 powered hours, 130 in vacuum, against the GEVS baseline of 1000 hours, the 350-hour failure-free window and 200 hours in vacuum, with no tailoring recorded. *Options.* Record a class D tailoring with a final 100 h failure-free requirement; add a 500 h burn-in; extend the TVAC dwell. *Recommendation.* The tailoring with the failure-free requirement, plus burn-in for the category C units; decision by product assurance at the environmental TRR. *Developed in* Chapter 8.

### V1-DR-12 Sine test

*Found.* V1-X04 deleted the full-level sine test on condition that the first mode in the dispenser exceeds 150 Hz; S1 sets a 100 Hz goal (40 Hz hard), and the rail-style dispenser is a reason in GEVS Appendix B to consider sine testing regardless. *Options.* Keep the sine test; delete it on S1's analysis; decide at the test from the first low-level signature. *Recommendation.* Keep it in the baseline, cancellable only if the signature shows the first mode at or above 150 Hz in every axis. *Developed in* Chapter 9.

### V1-DR-13 Chamber zones and governing units

*Found.* In a single-zone chamber the imager reaches its +50 °C and −25 °C limits first and leaves the OBC 14.8 K and 14.9 K short of its targets; the TT&C and AOCS units reach +50.7 °C and +52.5 °C with no allowable range yet, and the propellant tank has no limit band. *Options.* A second controlled zone at the −Z face with charging inhibited at the cold plateau; test at imager-limited settings and waive the bus shortfalls. *Recommendation.* The two-zone chamber, with the missing allowable ranges and tank limit supplied before the TRR. *Developed in* Chapter 10.

### V1-DR-14 Thermal-cycle count

*Found.* Four system cycles reach a third of the GEVS 12-cycle workmanship goal when the units' supplier cycles are not documented. *Options.* Four cycles plus supplier evidence; twelve system cycles (13.2 days of chamber time); four cycles plus a high-temperature burn-in. *Recommendation.* Supplier evidence where it can be obtained, burn-in where it cannot. Chapter 14 shows the cost of a rework under each option. *Developed in* Chapter 10; retest cost in Chapter 14.

### V1-DR-15 FPA cooler at the hot plateau

*Found.* With the imager body at +50 °C, the configured cooler lift extrapolates to a focal-plane floor of about +15.4 °C, far above the −15 °C set point. *Options and recommendation.* Define the FPA criterion at each plateau as agreement of the achievable floor with the model, and demonstrate the set points in the hot balance case; P1 and S2 to confirm the cooler model. *Developed in* Chapter 10.

### V1-DR-16 Uplink baselines

*Found.* `ttc.yaml` holds no receiver noise temperature or ground EIRP. At 5° elevation the manual's values (53 dBW, 800 K) give an Eb/N0 of 49.3 dB, S8's noise temperature 50.2 dB, the planning file's 200 W transmitter on a 7.3 m dish 60.5 dB, and the simulator models a fixed 25.0 dB: a spread of 35.5 dB. *Options.* One uplink budget set by S8 and carried into the configuration and the simulator; a measured receiver threshold from the RF compatibility test; both. *Recommendation.* Both. *Developed in* Chapter 13; the Chapter 11 desensitisation criterion inherits the same uncertainty.

### V1-DR-17 AIT limit and cold plateau

*Found.* Chapter 7 derived the AIT red-low for the OBC as −25 °C (V1-X15), its rating, which gave 2.4 K of margin against the V1-X06 plateau of −22.6 °C. Chapter 10's recommended cold target is −25.0 °C, so the margin is zero, below any chamber's control tolerance. *Options.* Raise the cold plateau target by at least the demonstrated control tolerance (and record the larger shortfall against GEVS under V1-DR-04); keep the target and treat the AIT red-low as a stop rule at the rating. *Recommendation.* Raise the target by the demonstrated tolerance, decided at the TVAC TRR with S2 and S6. *Developed in* Chapter 14 (TRR check of Worked example 14.2), from Chapters 7 and 10.

### V1-DR-18 RF inhibits for the UHF beacon

*Found.* The CDS and LSP-317 require three independent RF inhibits, and a timer does not count. The S-band transmitter is on a switchable line; the beacon is deliberately on the non-switchable receiver line, so between the battery and the beacon there are only the deployment switch(es) and the RBF pin. *Options.* Three deployment switches, each an independent inhibit, two in the positive line and one in the return as in the series inhibit chain (V2 Chapter 10); a hardware switch in the beacon supply held by a hardware timer of at least 45 minutes; a launch-provider waiver. *Recommendation.* The three switches of the series chain, with the hardware-timed switch if V2 resolves V1-DR-02 in hardware. *Developed in* Chapter 15.

### V1-DR-19 Iodine thruster in bake-out and TVAC

*Found.* The satsearch listing of the NPT30-I2-1U gives an operating range of −40 to +50 °C and no storage limit; the LSP bake of 70 °C for 3 h and its 60 °C, 6 h alternative are 20 K and 10 K above the operating maximum. Iodine sublimes: 0.56 kPa at 60 °C and 0.16 kPa at the +42.0 °C the reservoir reaches at the two-zone hot plateau (`prop.yaml` vapour fit). With the feed path open to vacuum, the simulator's open-orifice law gives up to 0.24 g over the 60 °C bake and 11 mg/h at the hot plateau; the published unit re-solidifies iodine in its feed path when unheated, so these are upper bounds (C5.22–C5.24). Iodine deposits on the coldest surface in view and corrodes silver interconnects. *Options.* (a) Supplier statement of the non-operating range and of iodine retention when unheated, then bake and test with an exit-plane cover; (b) bake the bus without the thruster, have the supplier bake the unit within its own limit, and fit it through the −X face after the system bake; (c) bake the whole spacecraft at 45 °C for the Arrhenius-equivalent 18.4 h, which by the same upper-bound law releases 0.26 g. *Recommendation.* (b) until the supplier data of (a) arrive; in TVAC the reservoir heater stays off and inhibited, and a witness plate in view of the exit plane is analysed for iodine after the run. *Developed in* Chapter 5 (bake-out), carried in Chapters 6 and 10.

### V1-DR-20 Battery energy against the 100 Wh figure

*Found.* R04 requires at least 100 Wh at beginning of life, read from `eps.yaml`. The 6U CubeSat Design Specification, clause 3.1.5 as read for this edition, requires no more than 100 Wh of stored chemical energy; Revision 14.1 of the general specification carries the figure only as a note. S3 computes 3.5 Ah × 28.8 V = 100.8 Wh, 0.8 Wh above the figure (C8.22). A floor and a ceiling at the same value leave no pass band, and the acceptance capacity test returns a measured value on one side or the other. The battery is not changed. *Options.* A written position from the launch provider on which specification it flows down and how energy is stated; a waiver for the excess; a charge ceiling at launch (99.2 % stores 100 Wh, C8.23) if the provider accepts stored energy at launch as the measure. *Recommendation.* The provider's position before the acceptance review, then R04 reworded as a band. The clause is to be read in the specification and confirmed with the launch provider. *Developed in* Chapter 8 (§8.1.4), noted in Chapters 2 and 12.

## F.3 Identifiers

Each finding keeps its identifier wherever it appears in the book, in the chapters, in Appendix B and in this register. Where two chapters develop the same finding, the later chapter uses the same identifier and names the chapter that opened it.

## F.4 Cross-volume findings in the series baseline

The series baseline lists findings that several volumes teach. Those that V1 touches are: the unallocated mass and the wet mass against the CDS figure (V1-DR-01), the first transmission before the CDS 45-minute rule (V1-DR-02), the drag area (S5), the shorted-cell case and string voltage (S3, linked to V1-DR-06), the OBC red-high limit above the part rating (S2), the imager survival in the cold load-shed case (S2), and the S-band power flux density and UHF band questions (L1, S8). V1 verifies the answers to these on the protoflight model when the owning volumes have given them.
