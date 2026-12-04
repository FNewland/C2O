# Chapter 15 — Shipping, Launch-Site Operations and Hand-Over

> **Recommended background.** Chapter 6 (handling, safe states, storage and transport) and Chapter 14 (reviews and the as-built record) of this book. The CubeSat Design Specification Rev. 14.1 §2.3–2.4 (deployment switches, RBF pin, inhibits, timers) and the 6U CubeSat Design Specification Rev. 1.0 §3.4.7 and §4.5 (fit checks and dispenser-level testing). The SpaceX Rideshare Payload User's Guide v11, §§4.3, 7.6, 9.5 and 10 (processing environments, electrical access, customer responsibilities, launch-site flow). V2, *Launch Interfaces and Procurement*, owns the launch contract, the interface control document and the safety data package; O1, *Spacecraft Mission Operations*, Chapter 14, takes the spacecraft from separation.

The last weeks of AIT happen far from the integration room, in someone else's building, under someone else's rules, with a fixed date at the end. Everything the team learned in Chapters 4 to 14 is applied once more, in a compressed form and without the option to fix much: the spacecraft is shipped in its safe state, received and checked, charged, configured for flight, inspected for the last time and handed to the dispenser provider, after which nobody touches it again. This chapter walks EOSAT-1 through those weeks. It computes the battery state of charge from the last charge to the first contact, lays out the launch-site timeline with its hold points and hazardous operations, checks the inhibits and timers against the CubeSat rules, and ends with the package that AIT hands to the operations team, which is the reason the whole campaign was run.

## Learning objectives

By the end of this chapter, you will be able to:

1. Plan the shipment of a CubeSat with a lithium-ion battery and a propulsion module, and state what the pre-shipment review must confirm.
2. Compute a battery state-of-charge budget from the last charge to separation and to the LEOP thresholds, and use it to set the latest date of the last charge.
3. Integrate a CubeSat into its dispenser and run the final checks: RBF pin, deployment switches, state of charge, inhibits and timers.
4. Write a launch-site timeline, identify its hazardous operations and hold points, and check each against a procedure and a safe state.
5. Prepare the hand-over package from AIT to operations and close the AIT phase.

---

## 15.1 Pre-shipment review

The pre-shipment review (PSR) decides that the spacecraft may leave the integration site. It sits between the acceptance review of Chapter 14, which authorises delivery of the product, and the launch provider's own campaign review: the SpaceX rideshare guide describes a review before delivery that confirms launch-campaign readiness and the payload schedule, after the interface control document has been signed [SPX-RPUG §1.2]. ECSS-M-ST-10 does not name a separate pre-shipment review; on a small project it is often the last agenda item of the acceptance review. The questions must still be asked, and answered with records, before the container is closed.

**Table 15.1** — Pre-shipment review checklist for EOSAT-1.

| # | Question | Record |
|---|---|---|
| 1 | Is the acceptance review closed, with the certificate of acceptance issued and every open item either closed, waived or transferred with an owner? | AR minutes, open-item list (Chapter 14) |
| 2 | Is the spacecraft in its shipping configuration: RBF pin in, deployment switches held, battery at storage state of charge, propulsion line off and module valves unpowered, covers on? | Signed configuration checklist with photographs (Chapter 6 §6.2) |
| 3 | Is the as-built list current, including every change since the last test? | As-built configuration list (Chapter 14 §14.4) |
| 4 | Are the container, its purge and its logger ready, and was the logger started at packing? | Container certificate; logger start record |
| 5 | Are the dangerous-goods documents for the lithium-ion battery and the propellant complete, and the export documents in place? | Shipping documents (V2, L1) |
| 6 | Is the launch-site support equipment packed and checked: EGSE, charger, break-out box, umbilical harness, handling fixture, spares, consumables? | GSE packing list, calibration certificates |
| 7 | Are the launch-site procedures approved and the hazardous ones submitted to the launch provider? | Procedure list; submission record (72 h notice for each hazardous operation, [SPX-RPUG §9.5.2]) |
| 8 | Is the team booked: who travels, who is qualified for which operation, who holds the authority to stop? | Travel and certification list |
| 9 | Are the hand-over items to operations ready or scheduled (§15.5)? | Hand-over list |

*[Source: SPX-RPUG v11 §1.2 and §9.5; this book, Chapters 6 and 14]*

The PSR is also where the CDS inhibit and timer findings must be closed or carried. EOSAT-1 has two from earlier chapters: the UHF beacon starting about 31 minutes after separation, before the CDS 45-minute rule (V1-DR-02 with V1-X16, owned by V2), and the separation timer equal to the CDS 30-minute minimum for deployables with no margin (V1-DR-07, Chapter 6). This chapter adds a third in §15.4. A spacecraft that ships with an open inhibit finding ships with a launch-provider waiver in its document pack, or it does not ship.

## 15.2 Shipping

Chapter 6 covers transport in detail: the container, its purge and monitoring, the comparison of transport loads with the test levels, and the regulation of lithium-ion batteries as dangerous goods. ECSS-Q-ST-20-08 asks for the transport conditions to be monitored and recorded (temperature, humidity, pressure and shock as applicable) and for the records to travel with the hardware [ECSS-Q-ST-20-08]. For the trip to the launch site the following points are specific.

- **The state of charge travels low.** The battery ships at the storage state of charge of Chapter 6 (50 %, an assumption pending S3), which also suits the air-transport rules for equipment with installed lithium-ion cells, and is charged to its flight value at the launch site. The SoC budget of §15.3.2 decides when.
- **The propulsion module travels as delivered.** Chapter 6 adopts the common practice for green monopropellant CubeSat modules: the module arrives from its supplier loaded with its 0.400 kg of propellant and sealed, with its pressure and leak status certified (`prop.yaml`; Chapter 6 §6.2.3). The spacecraft is shipped with the propulsion power line off and the module's mechanical inhibits in place, and the shipment carries the dangerous-goods classification of the loaded module. If the author's answer to the plan's open question on propellant loading moves loading to the launch site, §15.3.4 becomes a hazardous loading operation with its own procedure and range approval.
- **The logger is read before anything else.** On arrival, the container's temperature, humidity and shock records are downloaded and compared with the limits in the transport specification before the container is opened. A shock above the specification is an anomaly, raised before the spacecraft is unpacked (Chapter 14).

## 15.3 Launch-site operations

### 15.3.1 Receiving inspection and functional check

The SpaceX guide provides an ISO class 8 payload processing facility (PPF) at 15–25 °C and 30–65 % relative humidity for up to 45 days, available for two eight-hour shifts a day, for unpacking, final assembly, non-hazardous preparations and checkouts [SPX-RPUG Table 4-12, §10.3]. EOSAT-1's work there begins with a receiving inspection against the packing record (visual inspection, photographs compared with those taken at packing, the RBF pin and covers in place) and continues with a post-shipment functional test.

The post-shipment test is a limited performance test (LPT) over the umbilical: power up through the EGSE, boot, housekeeping, a short command and telemetry exchange, the deployment-switch states read, the battery voltage and temperature read. Its purpose is to show that the trip did not change anything, so it is the same LPT that ran at the end of the environmental campaign (Chapter 8), and its results are compared step by step with that run. No RF is radiated: open-air RF checkouts are prohibited at the launch site [SPX-RPUG §9.5.2], so the S-band and UHF transmitters are checked into loads through the RF SCOE, or not at all.

### 15.3.2 Battery charge and final configuration

The battery is charged to its flight state of charge in the PPF, by arrangement with the launch provider [SPX-RPUG §9.5.2]. After that, the spacecraft may have no electrical access for weeks: the rideshare guide provides electrical connection to the customer's EGSE during standalone processing only, with no connection during mating, encapsulation, transport and launch-vehicle integration unless an optional service is bought, and all payload systems off during launch except the circuits that sense battery inhibits [SPX-RPUG §7.6, Table 7-4]. The CubeSat rules point the same way: the power system stays off from delivery to the launch vehicle until deployment, and access to the CubeSat is not guaranteed during or after integration into the dispenser [CDS-14.1 §2.3.1, §2.3.5.1]. Whatever charge the battery has when the dispenser door closes is what it has at separation, less the losses of the weeks in between.

**Worked example 15.1: EOSAT-1 state of charge from the last charge to LEOP**

*Inputs.* Battery capacity 100 Wh at 28.8 V nominal, 3.472 Ah (`eps.yaml`; GomSpace NanoPower BPX, 8S-1P). BPX standby current with the enable line inactive 25 µA minimum, 50 µA typical, 120 µA maximum; with the enable line active 3.5, 5.0 and 8.0 mA; self-discharge with the ground breaker disconnected 30 µA [GS-BPX Table 2.2]. Cell self-discharge 2 % per month at 15–25 °C, with 1 % and 3 % as the sensitivity range `[ASSUMPTION; S3 to supply the cell value]`. No spacecraft-side drain behind the actuated deployment switches [CDS-14.1 §2.3.2.1] `[ASSUMPTION: verified by the inhibit test]`. Processing durations from the rideshare guide: PPF up to 45 days, encapsulated in the hangar up to 40 days, on the pad up to 5 days, about 90 days in all [SPX-RPUG Table 4-12]. Up to 3 h from launch to dispenser deployment `[ASSUMPTION]`. After separation the non-switchable loads draw 7.5 W (OBC 6.0 W, receivers 1.5 W, `eps.yaml`), taken as on from separation (EPS manual §2.5; conservative). LEOP thresholds from O1 Chapter 14: LEOP-007 requires more than 60 % to start, LEOP-002 defers activity below 50 %. The simulator starts LEOP at 90 % (`simulation.yaml eps.initial.soc_pct`).

*Method.* State of charge after $t$ days from a charge to 100 %:

$$SoC(t) = 100 - 100\,\frac{I_{s}\,(24\,t)}{C_{Ah}} - r_{sd}\,\frac{t}{30.44}$$

with $I_s$ the standby current in A, $C_{Ah}$ the capacity in Ah and $r_{sd}$ the self-discharge in % per month. After separation, with no generation, the time to a threshold $SoC_{th}$ is $(SoC_{sep} - SoC_{th})\,E/P$ with $E$ = 100 Wh and $P$ = 7.5 W. Script: `analysis/ch15_soc_budget.py`.

*Results.* Table 15.2 gives the state of charge at launch for three campaign lengths. The standby drain is small: at the maximum datasheet current it removes 0.083 % per day, 7.46 % in 90 days. Cell self-discharge, at the assumed 2 % per month, removes 5.91 % in the same 90 days and is the larger term at typical current.

**Table 15.2** — EOSAT-1 state of charge at launch after a charge to 100 %, by days from the last charge, standby current and assumed cell self-discharge.

| Days from last charge | 50 µA, 2 %/month | 120 µA, 1 %/month | 120 µA, 2 %/month | 120 µA, 3 %/month |
|---|---|---|---|---|
| 30 | 97.0 % | 96.5 % | 95.5 % | 94.6 % |
| 60 | 94.0 % | 93.1 % | 91.1 % | 89.1 % |
| 90 (rideshare guide total) | 91.0 % | 89.6 % | 86.6 % | 83.7 % |

*[Source: analysis/ch15_soc_budget.py; GS-BPX Table 2.2; SPX-RPUG Table 4-12]*

If the whole 90 days of the guide's processing allowance came after the last charge, EOSAT-1 would launch at 86.6 % (maximum standby current, 2 % per month), below the 90 % that the simulator and the LEOP plan assume, and reaching 90 % would need a charge to 103.4 %, which is impossible. The budget therefore sets a requirement on the timeline: the last charge must be no more than 67.3 days before launch at 2 % per month, or 55.1 days at 3 % per month, for the spacecraft to separate at 90 % or more. Since the hangar and pad phases together last at most 45 days, a last charge at the end of the PPF stay meets the requirement with margin; a last charge on arrival, followed by a long PPF stay, may not.

From 86.6 % at separation, the non-switchable 7.5 W take the battery to the 60 % LEOP-007 threshold in 3.55 h and to the 50 % LEOP-002 threshold in 4.88 h if nothing is generated; from the simulator's 90 % the 60 % threshold is reached in 4.00 h. The tumbling spacecraft does generate. Its body-mounted cells total 0.198 m² (`eps.yaml solar_panels`); over a random tumble each flat face presents on average a quarter of its area to the Sun, so the mean projected cell area is 0.0495 m², and with the configured beginning-of-life array constant of 291.2 W/m² (the `eps.yaml` loss stack; its comment rounds it to 292 W/m²) and the longest eclipse fraction of the year, 0.372, the orbit-average generation is 9.05 W. That is 1.55 W more than the non-switchable load, so the tumbling spacecraft should hold its charge until the wings deploy. The estimate depends on the tumble being roughly random; a flat spin with a cell-free face to the Sun would generate less, which is why the no-generation hours are the planning numbers and the LEOP plan treats the battery as the clock (O1 Chapter 14 §14.2.1).

*A configuration error.* With the battery's enable line left active, the standby current rises to 5.0 mA typical and 8.0 mA maximum. That is 3.46 to 5.53 % per day: the battery falls from 100 % to the 60 % LEOP threshold in 11.6 days (typical) or 7.2 days (maximum), and is empty in 28.9 or 18.1 days, all inside the 45 days the spacecraft may spend encapsulated and on the pad (Figure 15.1). A spacecraft with this error would reach orbit dead. The enable-line state is therefore a line of the last-look checklist (§15.4), verified by measuring the standby current.

![Figure 15.1](figures/out/fig_v1_15_1_soc.png)

**Figure 15.1** — EOSAT-1 battery state of charge from a last charge to 100 %, for three combinations of BPX standby current and assumed cell self-discharge, and for the configuration error of an enable line left active. The shaded band is the up to 45 days the spacecraft may spend encapsulated and on the pad with no electrical access.

*[Source: analysis/ch15_soc_budget.py; GS-BPX Table 2.2; SPX-RPUG Table 4-12 and Table 7-4]*

*Checks.* The 60-day drain at 120 µA is 0.1728 Ah, or 4.98 Wh at 28.8 V: 4.98 % of capacity by either route. With zero drain and zero self-discharge the state of charge stays at 100 %. The tumbling generation, 9.05 W, is below the 10.97 W that the largest single face would produce held normal to the Sun for the whole sunlit arc, which bounds it from above.

After the charge, the final configuration is set and recorded: the flight software image and its checksum read back and compared with the as-built list; the on-board configuration tables checked; the mission-phase counter returned to its launch value if any test advanced it (Chapter 13 §13.3.2); the separation timer and deployment counters reset; the aperture cover and any other red-tagged ground items listed for removal; and the spacecraft weighed, if the provider's interface requires a final mass, with the reading compared with the mass-properties report of Chapter 12.

### 15.3.3 Dispenser integration

EOSAT-1 flies in a 6UXL slot of an EXOpod Nova-class dispenser on a Transporter-class rideshare (series baseline). Integration into the dispenser is the dispenser provider's operation, done with its procedure and its people, with the EOSAT-1 team present. The 6U CubeSat specification describes the steps around it: a fit check of the flight unit in the dispenser or a test dispenser before the campaign, a final fit check just before integration, a visual inspection and measurement of critical areas against the 6U CubeSat acceptance checklist (CAC, Appendix C of the specification) or the integrator's own list, and, after integration, acceptance testing of the integrated dispenser coordinated by the dispenser integrator, after which the CubeSat is not de-integrated except by joint decision [CDS-6U §3.4.7, §4.4, §4.5.3]. The specification also states that the flight CubeSat is not disassembled or modified after protoflight testing without informing the integrator, who decides on further testing [CDS-6U §4.5.2].

Where the dispenser provider integrates at its own facility and runs the dispenser-level acceptance test there, the steps of this section move from the PPF to that facility, the spacecraft travels already integrated, and the last charge moves earlier. Worked example 15.1 says how much earlier is acceptable: up to 55.1 days before launch at the pessimistic self-discharge assumption. If that cannot be met, the team needs either charging access through a dispenser port, which some dispensers provide [CDS-14.1 §2.3.4], or a launch at a state of charge below 90 % with the LEOP plan rewritten for it.

The deployment switches are actuated by the dispenser rails once the CubeSat is inside, and the RBF pin is either removed before integration (dispenser without access ports) or reached through an access port later [CDS-14.1 §2.3.4–2.3.5]. In either case the moment the switches are actuated and the RBF pin is out, the inhibits of §15.4 are the only things keeping the spacecraft off, and that moment is a hold point signed by the team's quality representative and by the dispenser provider.

### 15.3.4 Propellant and pressurant

With the propulsion module delivered loaded and sealed (§15.2), there is no propellant operation at the launch site. The module's pressure is read through its telemetry during the post-shipment functional test (`prop.tank_pressure`, 0x0B01) and compared with the value recorded before shipment, after correcting for temperature, and the module's mechanical inhibits are inspected in the last look. If loading were moved to the launch site, the rideshare guide offers payload fuelling only as an optional service, treats it as a hazardous operation with its procedures submitted in advance, and applies its pressure-system verification requirements to the loaded module [SPX-RPUG §9.5.3, §6.8]; ECSS-E-ST-35 sets the general requirements for propulsion AIT, including leak testing and loading [ECSS-E-ST-35].

**Worked example 15.2: the EOSAT-1 launch-site timeline**

*Inputs.* Rideshare guide anchors: the encapsulated assembly is mated to the launch vehicle at about L−5 days [SPX-RPUG §10.1]; encapsulated in the hangar up to 40 days and on the pad up to 5 [Table 4-12]; the PPF available two shifts a day [§10.3]; 72 h notice for each hazardous operation [§9.5.2]. Activity durations and the arrival day are planning assumptions `[ASSUMPTION]` listed in the script.

*Method.* Place each activity on a time line relative to launch; flag hazardous operations and hold points; check that the spacecraft activities do not overlap, that every hazardous step has an approved procedure and a defined safe state, that each hazardous step starts at least 72 h after its notice, and that the days from the last charge to launch fit the limit of Worked example 15.1. Script: `analysis/ch15_launch_timeline.py`.

*Result.* Figure 15.2 and Table 15.3. The team's work in the PPF takes 6.0 days, from arrival at L−26 days to hand-over at L−20 days; the last charge ends at L−23 days, so 23.0 days separate it from launch, well inside the 55.1-day limit, and the battery is predicted at 96.6 % at launch (95.8 % at the pessimistic self-discharge). The launch could slip by 32.1 days after the last charge before the 90 % target is lost at the pessimistic assumption. Three operations are hazardous: the battery charge, the inhibit verification with the RBF pin out, and the dispenser integration with its stored spring energy and the switches actuated. At 96.6 % the battery's open-circuit voltage on the linear EOSAT-1 curve is 33.27 V, and the battery-direct bus stays above 30 V for any state of charge above 62.5 %; Chapter 5 shows that this takes EOSAT-1 out of the ECSS-E-ST-20 allowance to omit ESD testing below 30 V (V1-DR-06 there), so the flight state of charge is one more reason that finding must be closed before shipment.

![Figure 15.2](figures/out/fig_v1_15_2_launch_site.png)

**Figure 15.2** — EOSAT-1 launch-site timeline relative to launch. Blue: EOSAT-1 team in the PPF; orange: hazardous operations; grey: launch provider. Diamonds are hold points; the dashed line marks the end of the last battery charge.

*[Source: analysis/ch15_launch_timeline.py; SPX-RPUG v11 §9.5, §10, Table 4-12]*

**Table 15.3** — Hazardous operations in the EOSAT-1 launch campaign, with procedure and safe state.

| Step | Operation | Hazard | Procedure | Safe state |
|---|---|---|---|---|
| A3 | Battery top-up charge to flight SoC | Lithium-ion charging: thermal runaway if over-charged, charged cold or shorted | LS-03, battery charge | EGSE current limit; charge only in the 0–45 °C window [GS-BPX]; RBF in at end; voltage and temperature logged |
| A5 | Inhibit verification and last look | Inhibits removed one at a time; inadvertent power-on or deployment | LS-05, inhibits and last look | Deployment switches held by the test fixture; burn-wire circuits on a dummy load during the check; RBF reinstated or access-port plan followed |
| A6 | Dispenser integration | Stored spring energy; switches actuated; pinch hazards | Dispenser provider's integration procedure | Switches held by the dispenser rails; dispenser door locked; RBF per access-port plan |

*[Source: analysis/ch15_launch_timeline.py]*

*Checks.* No two spacecraft activities overlap. Every hazardous step has a named procedure and safe state. With the notice sent three days before arrival `[ASSUMPTION]`, every hazardous step starts at least 72 h after it. The planned encapsulated period (7.0 days) is inside the 40 days the guide allows, and the team's PPF stay (6.0 days) inside 45.

## 15.4 Inhibits and the last look

The last look is the final inspection of the spacecraft before it disappears into the dispenser, done with the flight configuration in place and every ground item removed. It answers one question line by line: is this spacecraft, as it sits, the spacecraft that every test and every analysis assumed? The checklist is short and every line is answered by a measurement or an observation, never by memory.

- Aperture cover and all red-tagged items removed; count of tags returned equals count issued.
- RBF pin state as the dispenser's access plan requires.
- Deployment switches: each actuates, and each, when actuated, breaks the power path, shown by measurement at the umbilical with the break-out box.
- Battery voltage and temperature; battery enable line inactive, shown by the standby current measured at the umbilical (Worked example 15.1).
- Separation timer and deployment counters at their launch values; mission-phase counter at its launch value.
- Propulsion line off; module mechanical inhibits in place; tank pressure as recorded.
- Solar wing and UHF antenna restraints intact, burn wires as installed after the last ground deployment.
- No foreign objects, no loose fasteners, workmanship photographs taken of every face.

The inhibit verification under vibration was done in the environmental campaign: the launch provider requires evidence during random vibration that the power inhibits work and that isolated systems stay isolated [SPX-RPUG §6.7.7], and GEVS Appendix B notes that vibration in the dispenser typically requires a demonstration of no power-on until release and no RF emission until 30 minutes after it [GEVS App. B §2.4.3]. At the launch site the inhibits are checked again in the flight configuration, statically, because the configuration may have changed since the vibration test (a replaced burn wire, a reflashed radio).

Some inhibit properties can be shown at the site; others rest on analysis and earlier tests. The site can show that each switch breaks its path, that the RBF pin breaks power, that the timer starts on switch release and that its count is right on a stopwatch. It cannot show the switches behaving under the separation shock, the timer behaving after a switch bounce in flight, or the inhibits' independence under a single failure; those rest on the vibration test, on the design analysis and on the CDS rule that a switch toggling must reset the satellite to its pre-launch state, including its timers [CDS-14.1 §2.3.2.4].

**Design-review finding V1-DR-18: the UHF beacon has fewer independent RF inhibits than the S-band chain.** The CubeSat specification requires at least three independent inhibits against inadvertent RF transmission and notes that a timer does not count as an independent inhibit [CDS-14.1 §2.3.7]; LSP-REQ-317.01 asks for the same three [LSP-317 §6.2.11]. EOSAT-1's S-band transmitter is powered from a switchable line (`ttc_tx`, off by default, `eps.yaml power_lines`), so its chain of inhibits can include the deployment switches, the RBF pin and the line switch. The UHF beacon is deliberately powered from the non-switchable receiver line, so that no power-line command can silence it (`ttc.yaml beacon.eps_line: ttc_rx`). Between the battery and the beacon there are therefore only the deployment switches and the RBF pin; its transmitter enable is a software command, and the separation timer is a timer. Unless the deployment switches are several switches in series, each counted as an independent inhibit, the beacon has two inhibits where the rule asks for three. Options: (1) three deployment switches in series in the battery output, each a separate inhibit for all RF and all deployables, which is common practice and also serves CDS §2.3.8 for deployables; (2) a hardware switch in the beacon's supply, held open by a hardware timer of at least 45 minutes, which adds an inhibit and, if its timer is set with margin, also closes the V1-X16 timing deviation; (3) a launch-provider waiver, which CDS §2.3.7.3 allows for providers that ask for fewer inhibits depending on RF power. Recommended: (1), with (2) if V2 resolves V1-X16 by hardware. Owners: S3 (power path) and S8 (beacon), with V2 for the launch-provider position; V1 verifies by the switch-by-switch measurement in the last look and by the inhibit test under vibration.

The timer settings follow from simple arithmetic once a tolerance is known. A timer with fractional tolerance $\delta$ meets a "no earlier than $T$" rule only if it is set to at least $T/(1 - \delta)$: for the 30-minute deployable rule, 1800.2 s with a crystal-controlled timer (10⁻⁴), 1818.2 s with 1 % and 1894.7 s with 5 %; for the 45-minute RF rule, 2700.3 s, 2727.3 s and 2842.1 s. The configured 1800 s therefore meets the deployable rule only with a perfect timer for any deployable released automatically when the timer expires (V1-DR-07, Chapter 6). The EPS manual describes such an automatic antenna release (`manual/01_eps.md` §2.5), while Chapter 12 finds the wings and the S-band antenna deployed only by ground command; the inhibit test must establish which deployables, if any, the timer releases, and the finding applies to those. The beacon start of about 31 minutes falls 14 minutes short of the RF rule (V1-DR-02). Chapter 6's option (c), a single timer of at least 45 minutes for both, costs the battery 7.5 W for 15 minutes more, 1.9 % of capacity, which the budget of Worked example 15.1 absorbs easily.

*[Source: analysis/ch15_soc_budget.py timers; CDS-14.1 §2.3.7, §2.4.4, §2.4.5; ttc.yaml beacon block; eps.yaml power_lines]*

## 15.5 Hand-over to operations

### 15.5.1 The configuration that flies

The operations team receives a spacecraft it will never see again, and everything it knows about that spacecraft comes from what AIT hands over. The first item is the configuration that flies: the as-built list of Chapter 14 at the moment the dispenser door closed, with every unit by serial number, every software and firmware image by version and checksum, every on-board table by version, and every deviation, waiver and open nonconformance. The operations database must match it: telemetry calibrations as measured on the flight units, limits as set for flight (not the AIT limit set of Chapter 7, which must be shown to be unloaded), and the on-board fault-protection configuration that the ground believes is on board (O1 Table 12.4 line 7).

### 15.5.2 Baselines for commissioning

Commissioning (O1 Chapter 15) replaces predictions with measurements. The best predictions it can start from are the ground measurements on the same spacecraft, so AIT hands over baselines, each with the conditions under which it was measured: the power-on current of each line and the total bus current at each step of the sequential power-on (Chapter 8); the unit temperatures at each thermal balance case and the heater duty cycles (Chapter 10); the reaction wheel friction and run-down times (Chapter 8); the measured RF output power, frequency and modulation characteristics, and the receiver threshold measured in the RF compatibility test (Chapter 13); the magnetic dipole (Chapter 11); the mass, centre of mass and inertia and the sensor alignments (Chapter 12). For each, the hand-over records the test, the date, the configuration and the uncertainty, so that a commissioning engineer who sees a different value in orbit can tell an environmental difference from a fault.

The state of charge at the last charge, the date and time of that charge, and the predicted state of charge at separation from Worked example 15.1 belong in the same package. The simulator's 90 % is a planning value; the LEOP plan should be re-run with the predicted value for the actual launch date, and the LEOP team should know which value it is flying against.

### 15.5.3 What the operations team should know about the tests

The last part of the package is the test history read from the operations side: the anomalies, especially those closed as not reproduced (Chapter 14 §14.1.2); the tests run in conditions that differ from orbit and what the difference means; the list of what only orbit can validate, with the first in-orbit check for each (Chapter 13, Table 13.4); and the cards validated on the PFM, the cards validated only on the simulator, and the stimuli used for each step classed S in the system validation test (Chapter 13 §13.3). Figure 15.3 maps the hand-over items to the O1 chapters that use them.

![Figure 15.3](figures/out/fig_v1_15_3_handover.png)

**Figure 15.3** — The AIT-to-operations hand-over package and the chapters of O1, *Spacecraft Mission Operations*, in which each item is used.

*[Source: this book, Chapters 8 to 14; O1 chapter structure]*

The package closes the AIT phase. With the acceptance review closed, the certificate of acceptance issued, the spacecraft in its dispenser and the hand-over package received and signed by the operations manager, AIT's verification work ends; the operational readiness review checks that the operations team is ready to use what it has been given, and the flight and launch readiness reviews of ECSS-M-ST-10 confirm that the flight and ground segments and their supporting systems are ready for launch [ECSS-M-ST-10 §4.4.3.7]. The rest of the verification happens in orbit, in the cards of O1 Chapters 14 and 15, which are the last stage of the verification plan of Chapter 2.

---

## Summary

| Topic | Key points |
|---|---|
| Pre-shipment review | AR closed, shipping configuration signed, as-built current, container and logger, dangerous-goods documents, GSE, procedures submitted, team, hand-over items; open inhibit findings closed or waived |
| Shipping | Battery at storage SoC; propulsion module loaded and sealed by its supplier; logger read before unpacking |
| Launch site | Receiving inspection, post-shipment LPT, no open-air RF, charge in the PPF, final configuration, dispenser integration by the provider |
| SoC budget | 0.083 %/day standby at the BPX maximum; 86.6 % at launch after 90 days; last charge no more than 55.1–67.3 days before launch for 90 % at separation; 3.55 h to 60 % from 86.6 % with no generation; tumbling body cells about 1.55 W positive |
| Configuration error | Enable line left active empties the battery in 18.1–28.9 days, inside the 45 days without access |
| Timeline | PPF work 6.0 days, last charge 23.0 days before launch, SoC 96.6 % at launch, 32.1 days of slip tolerated |
| Inhibits | Static last-look checks at the site; dynamic behaviour from the vibration test and analysis; V1-DR-18 beacon inhibits; timers set to T/(1 − δ) |
| Hand-over | Configuration that flies, baselines with conditions, last-charge record, test history from the operations side, list of what only orbit can validate |

---

## Problems

1. **Sixty days in the dispenser.** EOSAT-1 is charged to 100 % and launched 60 days later. Compute the state of charge at launch at the BPX maximum standby current and at the typical current, with 2 % per month self-discharge. Which term dominates in each case?

2. **Dispenser checklist.** Using the topics of the 6U CubeSat acceptance checklist (CDS-6U Appendix C) and §15.4, write the dispenser integration checklist for EOSAT-1, marking each line as measured, inspected or recorded.

3. **What the site can verify.** List the EOSAT-1 inhibits and timers, and for each state whether it is verified at the launch site, during the environmental tests, or only by analysis. Justify each assignment.

4. **Hand-over list.** Prepare the EOSAT-1 AIT-to-operations hand-over list, with each item mapped to the O1 chapter and card that uses it, and the record that accompanies it.

5. **Closing the RF timing deviation.** Explain how the V1-DR-02 (V1-X16) deviation is closed before shipment under each of its two routes (a modified configuration, or a waiver). If the modified configuration uses a timer of 1 % tolerance, what is the minimum setting?

6. **Enable line left active.** How many days after the last charge does EOSAT-1 fall below the 60 % LEOP threshold if the battery enable line is left active, at the typical and the maximum datasheet current? Which line of the last look catches the error?

7. **Latest charge.** At 3 % per month self-discharge and the maximum standby current, what is the latest last-charge date, in days before launch, that still gives 90 % at launch? How does it change at 2 % per month?

8. **No sunlight.** After separation at 86.6 %, how long can EOSAT-1 run its non-switchable loads with no generation before reaching the LEOP-007 and LEOP-002 thresholds? Estimate the orbit-average generation of the tumbling body cells and say why the no-generation figure is still the one to plan with.

### Answers to numerical problems

1. 91.1 % at 120 µA (standby drain 4.98 %, self-discharge 3.94 %: the drain dominates); 94.0 % at 50 µA (drain 2.07 %, self-discharge 3.94 %: self-discharge dominates).
5. 2727.3 s (45.5 min).
6. 11.6 days at 5.0 mA; 7.2 days at 8.0 mA.
7. 55.1 days at 3 % per month; 67.3 days at 2 % per month.
8. 3.55 h to 60 %, 4.88 h to 50 %; about 9.05 W of generation, 1.55 W above the 7.5 W load.

**Answer outlines for the discussion problems.**

2. Lines include: mass measured and within the slot limit; centre of gravity measured and within the CDS box; envelope and rail dimensions measured; rail surface finish and hard anodising inspected; deployment switches inspected and their actuation measured; RBF pin and access inspected; separation spring and deployables restraint inspected; no protrusions beyond the envelope inspected; battery state of charge recorded; inhibit configuration recorded; red-tag items removed and recorded; cleanliness inspected; photographs recorded.
3. Deployment switches: verified at the launch site (continuity and actuation, last look) and during the environmental tests (inhibit monitoring in vibration). RBF pin: at the launch site. Separation timer: during the environmental and timer tests (Chapter 12) and by analysis of its tolerance; not re-run at the site. RF inhibit (software transmitter enable and any hardware timer): during the timer and inhibit test, with the flight configuration confirmed at the site by checksum. Battery enable line: at the site, by standby-current measurement. Each assignment follows from what can be exercised without opening the spacecraft once it is in the dispenser.
4. Items: the as-built configuration list with software checksums (O1 Chapter 2 and the first-pass checks of Chapter 14); the validated database and card set with validation records (O1 Chapter 7); the telemetry baselines from the CPTs and TVAC plateaus (O1 Chapter 15, commissioning cards COM-001 to COM-013); the open-item and waiver list, including V1-DR findings still open (O1 Chapter 12 ORR line 8); the battery state of charge at last charge and the launch timeline (O1 Chapter 14, LEOP-007); the inhibit and timer test results (O1 Chapter 14, first-pass plan); the anomaly history with NCRs (O1 Chapter 17). Each item is accompanied by the test report or record that produced it.


---

## References

1. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, 9 February 2022, §2.3–2.4. [https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf](https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf)
2. The CubeSat Program, Cal Poly SLO, *6U CubeSat Design Specification*, Rev. 1.0, CP-6UCDS-1.0, 7 June 2018, §3.4.7, §4.4, §4.5 and Appendix C. [https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/6U_CDS_2018-06-07_rev_1.0.pdf](https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/6U_CDS_2018-06-07_rev_1.0.pdf)
3. NASA Launch Services Program, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 30 January 2014, §6.2.11. [https://explorers.larc.nasa.gov/APMIDEX2016/MO/pdf_files/11_LSP-REQ-317_Rev_B_final.pdf](https://explorers.larc.nasa.gov/APMIDEX2016/MO/pdf_files/11_LSP-REQ-317_Rev_B_final.pdf)
4. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026, §§1.2, 4.3, 6.7.7, 6.8, 7.6, 9.5, 10 and Tables 4-12, 7-4. [https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf](https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf)
5. GomSpace, *NanoPower BPX 100 Wh datasheet*, DS 1076870, version 1.1.0, Table 2.2. [https://gomspace.com/wp-content/uploads/2025/09/gs-ds-nanopower-BPX-100-Wh-1076870-1.1.0.pdf](https://gomspace.com/wp-content/uploads/2025/09/gs-ds-nanopower-BPX-100-Wh-1076870-1.1.0.pdf)
6. ECSS, *Space product assurance — Storage, handling and transportation of spacecraft hardware*, ECSS-Q-ST-20-08C, 1 October 2014. [https://ecss.nl/standard/ecss-q-st-20-08c-storage-handling-and-transportation-of-spacecraft-hardware-1-october-2014/](https://ecss.nl/standard/ecss-q-st-20-08c-storage-handling-and-transportation-of-spacecraft-hardware-1-october-2014/)
7. ECSS, *Li-ion battery testing handbook*, ECSS-E-HB-20-02A, 1 October 2015. [https://ecss.nl/hbstms/ecss-e-hb-20-02a-li-ion-battery-testing-handbook-1-october-2015/](https://ecss.nl/hbstms/ecss-e-hb-20-02a-li-ion-battery-testing-handbook-1-october-2015/)
8. ECSS, *Space engineering — Propulsion general requirements*, ECSS-E-ST-35C Rev.1, 6 March 2009. [https://ecss.nl/standard/ecss-e-st-35c-rev-1-propulsion-general-requirements/](https://ecss.nl/standard/ecss-e-st-35c-rev-1-propulsion-general-requirements/)
9. ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, 6 March 2009, §4.4.3.6–4.4.3.7. [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
10. NASA Goddard Space Flight Center, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021, Appendix B §2.4.3. [https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf](https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf)
11. NASA CubeSat Launch Initiative, *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, October 2017. [https://www.nasa.gov/wp-content/uploads/2017/03/nasa_csli_cubesat_101_508.pdf](https://www.nasa.gov/wp-content/uploads/2017/03/nasa_csli_cubesat_101_508.pdf)
12. Newland, F., *Spacecraft Mission Operations*, open textbook (CC BY 4.0), 2027, Chapters 12, 14 and 15.
