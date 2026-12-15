# Chapter 12 — The Launch Campaign

The launch campaign is the stretch of a project between the decision to ship and the moment the integrator closes the dispenser. It is short, a few weeks for a CubeSat on a rideshare, and almost everything in it is irreversible or expensive to repeat: a spacecraft that arrives damaged cannot be rebuilt on site, a battery charged too early cannot be topped up once the dispenser is sealed without an access window and a person to use it, and a remove-before-flight pin left in place at close-out flies. The work is mostly procedure, done by a small team far from its own laboratory, against a schedule set by somebody else's rocket. This chapter lays out EOSAT-1's campaign from packing to hand-over, day by day, and works through the one decision the campaign team is most likely to face alone: whether a slipped launch needs the battery recharged. The verification events that must be complete before the campaign starts are those of Chapter 11; what happens after close-out is Chapter 13.

## Learning objectives

By the end of this chapter you will be able to:

1. Plan a CubeSat launch campaign from shipping to dispenser close-out as a day-by-day schedule with named roles, and place the regulatory deadlines that fall inside it.
2. List the ground support equipment, consumables and documents a CubeSat team takes to the integrator, and specify the shipping container and its monitoring.
3. Write the final integration and close-out procedure, including fit check, final charge, remove-before-flight removal and close-out photography.
4. Predict the battery state of charge at separation from the final-charge date and a storage-drain model, and decide, with its sensitivity, whether a launch slip requires a recharge.
5. Explain how export and dangerous-goods rules shape the shipping plan, and who owns each.

---

## 12.1 Campaign plan and roles

### 12.1.1 What the campaign is for

A launch campaign produces a spacecraft integrated into its dispenser in a known state, a signed record of how it got there, and a hand-over package for the operations team (Chapter 13). The campaign plan is the document that says how the team will produce them. It names the people, the site, the dates, the equipment, the procedures to be run and the record each produces, and the hold points where somebody else's signature is needed. CubeSat 101 places delivery of a CubeSat to its dispenser integrator between four weeks and six months before launch, depending on the mission, and follows it with the integration of the dispenser to the launch vehicle by others [CS101]. Large-launcher user manuals describe the same structure at a larger scale, with the campaign split into phases with stated durations and responsibilities [VEGACUM]. A rideshare multiplies the parties: Spaceflight's account of integrating tens of spacecraft for one SHERPA mission shows how much of the campaign is sequencing other people's hardware through shared facilities with procedures that guarantee each customer cannot harm the others [HADALLER16].

### 12.1.2 Roles

A university team rarely sends more than three or four people. The campaign plan assigns roles to people, and one person may hold several, but every role has exactly one holder at any time. Table 12.1 lists the roles and what each holder signs.

**Table 12.1** — Campaign roles for a small team and what each signs.

| Role | Responsibility | Signs |
|---|---|---|
| Campaign lead | Schedule, interface with the integrator, go/no-go for each step, final close-out sign-off | Campaign log, close-out record |
| Integration engineer | Handling, fit check, mating to the dispenser, remove-before-flight items | Integration procedure steps |
| Power and battery engineer | Battery state, charging, final charge, storage predictions | Charge log, SoC prediction |
| Quality and safety representative | Witnesses hold points, inspects, records non-conformances, owns the hazard controls of Chapter 7 on site | Inspection reports, non-conformance reports |
| Documentation and photography | Photographs every step and every connector, keeps the as-built record | Photo log |

The integrator supplies its own integration lead, cleanroom rules and safety briefing, and the launch provider supplies the range safety rules for any work at the launch site. For a dispenser rideshare the CubeSat team normally does not travel to the launch site at all: its work ends at the integrator's facility, and the dispenser travels on without it [CS101].

### 12.1.3 The EOSAT-1 timeline

EOSAT-1's campaign follows the reference timeline of `[EXTENSION X7]`: ship to the integrator at L-60 days, acceptance and fit check at the integrator from L-55 to L-45, final charge and close-out from L-45 to L-30, dispenser to launch vehicle from L-30 to L-14. Table 12.2 breaks it into tasks with owners and Figure 12.1 draws it.

**Table 12.2** — EOSAT-1 campaign tasks, days relative to launch (L). Derived from X7.

| Task | Start | End | Owner |
|---|---|---|---|
| Pre-ship review and packing | L-67 | L-61 | EOSAT-1 team |
| Ship to integrator (shock-logged) | L-60 | L-57 | EOSAT-1 team, freight forwarder |
| Arrival inspection and functional test | L-56 | L-53 | EOSAT-1 team |
| Fit check, mass properties, acceptance | L-52 | L-45 | EOSAT-1 team with integrator |
| Dispenser integration and switch checks | L-44 | L-38 | EOSAT-1 team with integrator |
| Final charge through the access window, RBF removal, close-out | L-37 | L-30 | EOSAT-1 team with integrator |
| Dispenser to launch-vehicle integration | L-30 | L-14 | Integrator, launch provider |
| Encapsulation, launch readiness, launch | L-13 | L-0 | Launch provider |

*[Source: EOSAT1_EXTENSIONS.md X7; `analysis/ch12_campaign.py` §A]*

![Figure 12.1](figures/out/fig_v2_12_1_campaign_gantt.png)

**Figure 12.1** — EOSAT-1 launch campaign from X7, with the regulatory deadlines that fall inside it. Drawn by `figures/scripts/fig_v2_12_1_campaign_gantt.py` from `analysis/ch12_campaign.py`.

The team is on site for 26 days, from arrival at L-56 to close-out at L-30, and the spacecraft spends 60 days between leaving its own laboratory and launch. Three regulatory deadlines fall inside the campaign and are easy to miss while the team is busy with hardware: registration with the 18th Space Defense Squadron by two months before launch [SXRPUG], the modification of the ISED space station licence from pre-operational to operational at least 60 days before launch [ISEDN2], and the remote sensing launch report at least 45 days before launch [RSSSR]. Chapter 14 explains each. The campaign plan assigns all three to someone who is not in the cleanroom.

### 12.1.4 A slipping schedule

The X7 timeline is a reference, and every date in it moves with the launch. A university team's experience is that schedule slips are the rule: New Mexico State University's first CubeSat took six years from start to launch through ELaNa 20 [RANKIN19], and a secondary payload's date is tied to its primary's [PUIG11]. Slips before shipping cost money and patience. Slips after close-out cost battery charge, and §12.6 deals with them.

---

## 12.2 Shipping

### 12.2.1 The container

The spacecraft travels in a container that protects it from shock, vibration, humidity, contamination and electrostatic discharge, and that records what happened on the way. Exolaunch describes how the EXOpod Nova itself is shipped: in a hard case with a foam shell, inside an ESD bag with desiccant, with shock sensors on the case and the case strapped to a pallet [EXONOVA] 7.3. A CubeSat container follows the same pattern:

- **Hard case and foam.** A rugged case with a foam insert cut to the spacecraft or to a handling fixture, so the spacecraft is never loaded through its solar cells or deployables.
- **Bagging.** An antistatic bag, purged with dry nitrogen where the cleanliness plan asks for it, with desiccant and a humidity indicator card.
- **Monitoring.** A recording shock and vibration logger and a temperature and humidity logger inside the case, started at sealing and read at arrival. Indicator labels on the outside show rough handling at a glance; the recorder gives the time and size of each event.
- **Labelling.** Orientation arrows, fragile and ESD labels, the consignee's contact and, where it applies, the dangerous-goods marking for the battery.

The logger's alarm levels should be set from the spacecraft's own qualification levels, so that an event on the road can be compared with what the spacecraft has already survived in test. A logged shock below the test levels needs a note in the log; one above them needs an inspection plan before the spacecraft is powered.

### 12.2.2 Dangerous goods and the battery

A spacecraft with an installed lithium-ion battery travels as equipment containing lithium-ion batteries. The transport rules require the battery type to have passed the UN 38.3 tests, with the manufacturer's test summary available, and set packaging that protects the battery against short circuit, movement and accidental activation [CFR173185]. EOSAT-1's battery is a GomSpace NanoPower BPX of 100 Wh (`eps.yaml`), exactly on the 100 Wh line below which the rules allow simplified packaging and marking; Chapter 8 explains the line and its consequences. The team obtains the supplier's test summary well before shipping and lets the freight forwarder confirm the classification and the route. Air transport adds state-of-charge and quantity limits for some lithium-ion shipments whose current values this edition has not verified (Chapter 8), so EOSAT-1's shipping plan prefers road freight to an integrator within reach and, for air freight, takes the state-of-charge limit from the forwarder's current rule set before the spacecraft is packed. S3, *Spacecraft Power Systems*, covers the pack.

Iodine is a second class of dangerous goods. EOSAT-1's thruster arrives loaded with 0.378 kg of solid iodine (`prop.yaml`), so the spacecraft ships with it on board and the shipment carries a hazardous-materials declaration for the iodine alongside the battery's: substance, mass, physical state (solid in a porous matrix, no pressure), and the supplier's safety data sheet and transport classification, which the project must obtain from the supplier rather than assume. There is no pressure vessel to ship and no fuelling slot in the campaign. With the former LMP-103S module this volume assumed the tank shipped empty and was fuelled and pressurised at the integrator's facility under the procedure of Chapter 9.

### 12.2.3 Export

Moving a spacecraft across a border is an export, and some spacecraft components (star trackers, propulsion valves, encryption, some radiation-hardened parts) appear on export control lists. A Canadian spacecraft going to an integrator in another country, or launched by a foreign provider, needs its export classification checked component by component, and the permits, if any, in hand before the freight is booked. The launch service agreement normally assigns each party responsibility for its own export licences (Chapter 6). The law belongs to L1, *Space Law, Licensing and Export* (its §8.6 lists the export events of a CubeSat project, and §8.6.1 the case of units bought from vendors in the European Union); the campaign plan's part is the schedule line and the paperwork in the shipping folder. No launch provider's document read for this volume sets a date for export papers: the duty is the developer's own, under its national rules, and the end-user statements given to unit suppliers at purchase (Chapter 6, §6.6.4) should already name the countries the finished spacecraft will travel to. The notice in the front matter applies.

### 12.2.4 What travels with the spacecraft

The ground support equipment (GSE) and consumables go in separate cases and are checked against a packing list at departure and at arrival; Table 12.3 is EOSAT-1's.

**Table 12.3** — EOSAT-1 campaign packing list (GSE, consumables and documents).

| Category | Items |
|---|---|
| Handling | Handling fixture and lifting aid, torque wrenches and drivers with calibration certificates, rail gauges and feeler gauges for the rail measurement, flight fasteners and spares |
| Electrical GSE | Umbilical harness, breakout box, laboratory power supply with current limit, battery charger with its own over-voltage and over-temperature cut-off, multimeters, ESD mats and wrist straps |
| RF GSE | S-band and UHF test antennas or RF couplers with attenuators, a software-defined radio receiver for the beacon, cables |
| Computing | Ground-segment laptop with the mission control and simulator software, flight software images and checksums, a spare laptop |
| Consumables | Cleanroom garments, gloves, isopropyl alcohol and lint-free wipes, Kapton tape, bags, desiccant, humidity cards, labels, spare RBF pins and flags |
| Monitoring | Shock and temperature loggers for the return trip and for storage |
| Documents | Campaign plan, procedures, compliance matrix and verification control document (Chapter 11), safety data package (Chapter 7), ICD (Chapter 5), battery and propellant safety data sheets, transport test summary, export papers, contact list |

---

## 12.3 Arrival, inspection and functional test

The spacecraft is not powered until it has been inspected. The arrival procedure has four steps.

1. **Read the loggers before opening the case.** Record the peak shock, temperature and humidity and compare them with the alarm levels. An exceedance sends the spacecraft to inspection with the quality representative present.
2. **Inspect.** Open the case in the integrator's cleanroom, photograph the spacecraft before it is touched, and inspect every face against the pre-ship photographs: solar cells, deployable restraints, connectors, rail surfaces, remove-before-flight items.
3. **Functional test.** Power the spacecraft through the umbilical with the separation switches held as they will be in the dispenser, and run an abbreviated functional test: boot, housekeeping, a receiver and transmitter check into a coupler or test antenna, and the battery voltage and temperature. The results are compared with the pre-ship baseline taken with the same procedure in the team's laboratory. This is the test that tells the team whether the journey changed anything, so the procedure, the GSE and the pass criteria must be identical at both ends.
4. **Record.** Log the test, file any non-conformance, and obtain the integrator's acknowledgement that the spacecraft has arrived in a known state.

Non-conformances found on site go through the same process as at home (Chapter 11), with one difference: the team cannot repair much on site, so the disposition is often to use as is with a waiver or to return the spacecraft, and either decision should be taken by the review authority the campaign plan names, by telephone if need be, and recorded.

---

## 12.4 Fit check, final charge and integration into the dispenser

### 12.4.1 Fit check

A fit check proves that the spacecraft goes into the dispenser and comes out again. Exolaunch requires a virtual fit check with a simplified CAD model, a measurement of the rail dimensions on the assembled spacecraft, and preferably a physical fit check with a flight-standard deployer or a TestPod, a test container with the flight clamping interface but without springs or actuators [EXONOVA] 2.3.1, 7.2. For EOSAT-1 the rail length is the critical dimension: the bus is 366 mm long (`geometry.yaml`), matched to the 365.9 ± 0.5 mm rails of the 6UXL slot, while a standard 6U slot has 340.5 mm rails and would not take it at all [EXONOVA] Table 1 (Chapter 4). The rail measurement at the integrator closes the dimensional lines of the compliance matrix; the physical fit check closes the insertion, clamping and deployment-switch lines.

### 12.4.2 Mass properties and fuelling

Mass and centre of gravity are measured on site after any fuelling, so that the measured values are the launch values (Chapter 11); EOSAT-1's iodine is loaded by the thruster's supplier, so there is no fuelling at the site. For EOSAT-1 the measured wet mass must confirm the 12.378 kg used throughout this volume (`prop.yaml`), inside the 16.0 kg 6UXL allowance and 0.378 kg over the CDS 6U figure that the waiver of Chapter 11 addresses. The centre of gravity is checked against the dispenser's guideline box of ±45, ±20 and ±70 mm in X, Y and Z [EXONOVA] Table 2. The fuelling and pressurisation themselves, with their hazard controls, belong to Chapter 9; the campaign plan books the slot, the propellant-handling area and the safety representative.

### 12.4.3 Final charge

The final charge sets the battery state the spacecraft separates with, less what storage takes. Extension X5 reads "charged to 90 % at final charge", which is also where the charge controller's constant-voltage taper begins (`eps.yaml cv_taper_start_soc_pct`); the simulator starts LEOP at 90 % (`simulation.yaml`). Chapter 8 showed that both cannot hold once the storage drain is counted, and recommends a final charge of 93 % so that EOSAT-1 separates at 90 % after 60 days (finding V2-DR-09). This chapter plans the campaign on that recommendation and carries the 90 % final charge of X5 as the alternative, so that the author's ruling on V2-DR-09 can be read straight off the tables of §12.6. The charge is done with the campaign charger, whose own protection is independent of the spacecraft's, and the power engineer logs the voltage, current, temperature and end-of-charge state. It is done as late as possible. EXOpod Nova offers no standard charging umbilical once the spacecraft is integrated, but its access windows are provided for, among other things, charging the satellite, by a person at the dispenser [EXONOVA] 4.2.5, 5.4. EOSAT-1 therefore takes its final charge through an access window during close-out, while the team is still present, and in the X7 timeline the storage period runs from close-out at L-30 to separation. X5's wording, "L-14 d or the dispenser close-out, whichever is later", reduces to close-out for a rideshare in which the team leaves at L-30.

### 12.4.4 Integration

Integration into the dispenser follows the integrator's guide, which Exolaunch supplies to each customer [EXONOVA] 7.1. The CubeSat team's procedure wraps around it:

1. Confirm the spacecraft state: switches, RBF pin in, software image and parameter checksum, battery voltage (the battery is charged close to its final value beforehand through the umbilical, so that the close-out top-up is short).
2. Verify the deployment switches with the rail feet depressed, as in the dispenser: the inhibit check of Chapter 10.
3. Hand the spacecraft to the integrator for insertion; photograph every stage.
4. With the spacecraft in the slot, check through the access windows that the switch and RBF state is as expected.
5. Record the integrator's insertion measurements, the slot number and its orientation; the orientation goes into the hand-over package (Chapter 13).

---

## 12.5 Close-out and hand-over to the integrator

### 12.5.1 The close-out

Close-out is the last time the team touches the spacecraft. Exolaunch's deployer has three sets of remove-before-flight items: pins that hold the deployment wagon during integration, pins that secure the spring when it is stowed, and door pins, which are the last items removed before launch [EXONOVA] 4.1.5. The spacecraft's own RBF pin (`[EXTENSION X2]`) is removed through an access window once the spacecraft is clamped and the door closed, because from the moment it is out the spacecraft's battery is held off only by the deployment switches, which in turn are held only by the dispenser. Telemetry togglers that simulate an open door or deployed spring allow the launch vehicle harness to be checked after final integration without opening anything [EXONOVA] 5.2.

Table 12.4 is the close-out checklist for EOSAT-1.

**Table 12.4** — EOSAT-1 close-out checklist.

| # | Item | Evidence |
|---|---|---|
| 1 | Spacecraft RBF pin removed through the access window; flag counted | Photograph of pin and flag; RBF log |
| 2 | Deployment switch state verified as depressed (no bus voltage at the test point) | Measurement, photograph |
| 3 | Final charge through the access window to 93 % (V2-DR-09); voltage, SoC estimate, temperature and date recorded | Charge log |
| 4 | All access-window covers fitted; no tools or tape inside | Photograph of every window |
| 5 | Dispenser door closed and locked; door RBF in place for transport | Photograph |
| 6 | Every connector and fastener photographed against the as-built list | Photo log |
| 7 | Slot number, orientation and serial numbers recorded | Integration record |
| 8 | Open items and waivers listed (Chapter 11) | Close-out record |
| 9 | Integrator's acceptance signature and date | Close-out record |

The photographs are the as-flown configuration. When an anomaly in orbit raises the question of whether a connector was seated or a restraint was fitted, the close-out photographs are the only evidence anyone will ever have.

### 12.5.2 The hand-over

At the signature of item 9 the spacecraft passes to the integrator, and the record, the photographs and the battery state go into the hand-over package that the operations team receives (Chapter 13, Table 13.8). In the X7 timeline this is L-30, and the team goes home.

---

## 12.6 Waiting for launch: slips and recharge decisions

### 12.6.1 The state of charge in storage

Between final charge and separation the battery loses charge to the cells' self-discharge and to the quiescent current of the protection electronics that stay connected to the pack. Chapter 8 models both, with a self-discharge of 1 % of capacity per month and a quiescent current of 20 µA [ASSUMPTIONS A8-1, A8-2, to be replaced with the BPX datasheet values], and finds 2.8 % of state of charge lost in 60 days, inside the 3 % that X5 allows. This chapter uses the same model, read from Chapter 8's results so the two cannot drift apart: 0.0467 % per day, an average of 1.94 mW from the 100 Wh pack, or the equivalent of a steady 68 µA at 28.8 V.

With a linear drain the predicted separation state of charge after $d$ days of storage is

$$\mathrm{SoC}_{sep} = \mathrm{SoC}_{charge} - r\,d$$

with $r$ = 0.0467 %/day. From the 93 % final charge of V2-DR-09, the nominal 30 days from close-out to launch give 91.6 % and the 60-day storage limit of X5 gives 90.2 %. From a 90 % final charge the same periods give 88.6 % and 87.2 %, Chapter 8's figure.

### 12.6.2 The floor

A prediction is only useful against a limit. The limit here comes from the first hours after separation (Chapter 13, §13.6.3): if the spacecraft is in its worst attitude, with no cell in the Sun, the battery must still carry the 9.3 W beacon-mode load from the receiver-on time to the worst-case first usable pass at Iqaluit or Troll without falling below the 45.8 % under-voltage level. That needs 83.3 % at separation, rounded up to a floor of **84 %**. The floor is a planning number. Below it, a separation at the wrong time of day in the worst attitude would see the spacecraft reach its load-shed level before its first contact; above it, it would not.

Table 12.5 gives the storage time to the floor for both final charges and three drain rates.

**Table 12.5** — Days of storage from final charge until the predicted separation SoC reaches the 84 % floor, for the two final charges and three drain rates.

| Drain rate | %/day | From 93 % (V2-DR-09) | From 90 % (X5 as written) |
|---|---|---|---|
| Chapter 8 model (×1) | 0.0467 | 193 | 129 |
| ×2 | 0.0933 | 96 | 64 |
| ×3 | 0.140 | 64 | 43 |

*[Source: `analysis/ch12_campaign.py` §C; drain from `analysis/ch08_battery.py`; floor from `analysis/ch13_separation.py` §F]*

Figure 12.2 plots the predicted separation state of charge against days from final charge.

![Figure 12.2](figures/out/fig_v2_12_2_soc_storage.png)

**Figure 12.2** — Predicted EOSAT-1 state of charge at separation against days from final charge, for final charges of 93 % and 90 % and for the Chapter 8 drain model and two and three times it, with the 84 % floor and the 60-day storage limit of X5. Drawn by `figures/scripts/fig_v2_12_2_soc_storage.py`.

Table 12.5 explains the 60-day storage limit of X5 and adds an argument to V2-DR-09. From a 93 % final charge the floor is reached after 64 days even at three times the modelled drain, so the 60-day limit protects the spacecraft against a drain rate known only to within a factor of three. From a 90 % final charge the same protection holds only to about twice the modelled drain: at three times it the floor arrives after 43 days, thirteen days into a slip. The drain itself has not been measured. The campaign therefore adds one action to finding V2-DR-09: measure the drain on the flight pack during the pre-ship functional test, as a voltage decay over a week with the spacecraft in its launch configuration, and replace assumptions A8-1 and A8-2 with the result. The cell's calendar ageing at high state of charge is the reason not to answer the uncertainty by charging higher still.

### 12.6.3 The recharge decision

When the launch provider announces a slip after close-out, the campaign lead has a decision to make, ideally within a day and on the basis of a rule written in advance. The rule for EOSAT-1:

1. **Compute the new storage time** $d$ from the logged final-charge date to the new launch date.
2. **If $d \le$ 60 days**, no action. Update the hand-over package with the new predicted separation SoC.
3. **If $d >$ 60 days**, compute the predicted separation SoC at twice the drain rate in use (Chapter 8's model, or the measured rate once it exists). If it is at or above 84 %, the storage limit may be waived by the campaign lead with the power engineer's concurrence, and the waiver recorded.
4. **If the prediction at twice the drain is below 84 %, or the slip has no firm end**, request an access-window recharge from the integrator. If no window access is possible, ask the launch provider whether the dispenser can be returned for de-integration, and start the review of whether to fly as is with a LEOP plan on all five stations (Chapter 13, Table 13.7).

Table 12.6 applies the rule to four slips, for both final charges.

**Table 12.6** — Predicted EOSAT-1 separation SoC (%) for four slips after an L-30 close-out, at the Chapter 8 drain and twice it, with the decision.

| Slip (d) | Storage (d) | 93 %: ×1 | 93 %: ×2 | Decision from 93 % | 90 %: ×1 | 90 %: ×2 | Decision from 90 % |
|---|---|---|---|---|---|---|---|
| 14 | 44 | 90.9 | 88.9 | No action | 87.9 | 85.9 | No action |
| 45 | 75 | 89.5 | 86.0 | Waive the 60-day limit | 86.5 | 83.0 | Recharge |
| 75 | 105 | 88.1 | 83.2 | Recharge | 85.1 | 80.2 | Recharge |
| 100 | 130 | 86.9 | 80.9 | Recharge | 83.9 | 77.9 | Recharge; below the floor even at ×1 |

*[Source: `analysis/ch12_campaign.py` §D]*

A recharge from the floor back to 93 % puts back 9.0 Wh, which at 1 A through an access-window connector and the pack's 0.94 charge efficiency takes 0.33 h, about 20 minutes of charging [ASSUMPTION: GSE charge current limited to 1 A]; back to 90 % it is 6.0 Wh and 0.22 h. The time on the charger is trivial. The cost is in the access: a person at the dispenser, the integrator's procedure, possibly a second trip for the team, and the risk that comes with opening any access window after close-out. The decision rule is therefore written down before the campaign, and the access arrangement goes into the launch service agreement (Chapter 6).

---

## 12.7 Worked example: EOSAT-1 campaign and a 45-day slip

**Inputs.**

- Campaign timeline: `[EXTENSION X7]`, with the final charge through an access window at close-out, L-30.
- Final charge: 93 % (V2-DR-09, option 1), with 90 % (`[EXTENSION X5]` as written) as the alternative; battery 100 Wh, 28.8 V nominal, charge efficiency 0.94 (`eps.yaml`).
- Storage drain: Chapter 8's model, 2.8 % in 60 days, 0.0467 %/day [ASSUMPTIONS A8-1, A8-2], carried at ×2 and ×3.
- Separation-SoC floor: 84 %, from the battery-only survival to the worst-case first Iqaluit or Troll pass (Chapter 13, §13.6.3).
- Slip: announced after close-out, 45 days.

**Method.** Linear drain from the final-charge date (§12.6.1); comparison with the floor and the 60-day limit; the decision rule of §12.6.3; recharge time at a 1 A constant current. Computed by `analysis/ch12_campaign.py`.

**Results.**

1. Nominal campaign: the team is on site 26 days; storage from close-out to launch is 30 days; predicted separation SoC 91.6 % from 93 %, 88.6 % from 90 %.
2. With the 45-day slip the storage period is 75 days, beyond the 60-day limit. From 93 % the predicted separation SoC is 89.5 % at the modelled drain and 86.0 % at twice it; the ×2 value is above the 84 % floor, so the campaign lead waives the 60-day limit and records the waiver.
3. From a 90 % final charge the same slip gives 86.5 % and 83.0 %; the ×2 value is below the floor, so the rule calls for an access-window recharge of 6.0 Wh, about 0.22 h at 1 A.
4. The difference between the two outcomes is the 3 % of V2-DR-09: it turns a 45-day slip from a trip back to the integrator into a signature.

**Sanity checks.** The 0.0467 %/day drain over 75 days removes 3.5 Wh of the 100 Wh pack, 3.5 percentage points, which is 93 − 89.5. The days-to-floor figures scale inversely with the drain rate, 193, 96 and 64 days for ×1, ×2 and ×3 from 93 %, as they must. The recharge time, 9.0 Wh/(0.94 × 28.8 V × 1 A) = 0.33 h, has the right order for a pack whose full charge at 1 A would take about 3.7 h.

---

## Summary

A CubeSat launch campaign is a few weeks of procedure at somebody else's facility, organised by a campaign plan that names roles, dates, equipment, procedures and hold points. EOSAT-1's follows the X7 reference: shipped at L-60 in a monitored container, inspected and functionally tested against its pre-ship baseline on arrival, fit-checked, fuelled, weighed, integrated into its 6UXL slot, charged through an access window, closed out and handed to the integrator at L-30, with the registration, licence and remote-sensing deadlines handled in parallel by someone outside the cleanroom. Shipping brings in the dangerous-goods rules for the lithium-ion battery and the export rules for the components, both settled before the freight is booked. After close-out the battery is the campaign's clock. With the 93 % final charge that Chapter 8 recommends, the spacecraft keeps its 84 % separation floor through 60 days of storage even at three times the modelled drain, and a 45-day slip needs only a waiver; with the 90 % of X5 as written, the same slip needs an access-window recharge. Measuring the drain on the flight pack before shipping is the action that turns these predictions into numbers.

---

## Problems

**12.1** **Packing list.** Write the packing list for a two-person team taking a 3U CubeSat without propulsion to a dispenser integrator abroad. Mark the items that need paperwork at the border.

**12.2** **Two-person campaign.** Re-plan Table 12.2 for a team of two who may each work at most ten hours a day and who must both be present for every handling step. Identify the step that sets the campaign length.

**12.3** **A 45-day slip from 90 %.** The launch slips 45 days after EOSAT-1's L-30 close-out, and the final charge was the 90 % of X5 as written. Using Chapter 8's drain model and twice it, compute the predicted separation SoC and decide, with the rule of §12.6.3, whether to recharge. How long does a recharge to 90 % take at 1 A?

**12.4** **Drain as current.** Express Chapter 8's drain model as an equivalent steady current at 28.8 V. If the pack's protection board drew 0.3 mA instead of 20 µA, with the same self-discharge, what would the drain rate be in %/day, and after how many days of storage from a 93 % final charge would the 84 % floor be reached?

**12.5** **Three times the drain.** At three times Chapter 8's drain, how many days after final charge is the floor reached from 93 % and from 90 %, and how long a slip after an L-30 close-out does each allow?

**12.6** **Close-out checklist.** Write the close-out checklist for a spacecraft whose RBF pin is reachable only through the dispenser's top access window, which the launch vehicle harness may block.

**12.7** **RBF order.** A team removes its RBF pin before checking which access windows the launch vehicle harness will leave open, then discovers the pin cannot be re-inserted and the deployment switches cannot be verified. Describe what has gone wrong in the plan and write the step that prevents it.

**12.8** **Logger thresholds.** EOSAT-1's shipping logger records a 25 g half-sine shock of 6 ms. Explain how the team decides whether this needs an inspection before power-on, and what information it needs from the qualification test reports.

### Answers

12.1 Open answer. It should cover handling, electrical, RF and computing GSE, consumables and documents as in Table 12.3, with the battery transport test summary and any export permits marked.
12.2 Open answer. The fit check and mass-properties block, which needs both people and the integrator's equipment, usually sets the length; expect about 30–35 days on site.
12.3 Storage 75 d: 86.5 % at ×1, 83.0 % at ×2; the ×2 value is below 84 %, so recharge. 6.0 Wh at 1 A takes 0.22 h.
12.4 68 µA. With 0.3 mA: 0.24 %/day; the floor is reached 37 days after a 93 % final charge, inside the 60-day limit, so the limit would no longer protect the spacecraft.
12.5 64 days from 93 % (a slip of 34 days); 43 days from 90 % (a slip of 13 days).
12.6 Open answer. It should include confirming window availability with the integrator before integration, a step to verify the switches before the pin is removed, and photographs from the window.
12.7 The plan did not confirm access-window availability against the launch vehicle harness before RBF removal [EXONOVA] 4.2.5. The preventing step is a hold point before RBF removal: confirm with the integrator which windows remain open after harness installation and verify the switch state through them first.
12.8 Compare the logged shock with the qualification or protoflight shock and vibration levels at the same frequency content; below them, log and proceed; above them, inspect before power-on. The team needs the test spectra and the test-to-flight margins from Chapter 11.

---

## References

- [CFR173185] US 49 CFR 173.185, Lithium cells and batteries (as cited in Chapter 8).
- [CS101] NASA CSLI, *CubeSat 101*, 2017.
- [EXONOVA] Exolaunch, *EXOpod Nova User Manual*, Rev. 1.2, June 2024.
- [HADALLER16] Hadaller, A. et al., "Spaceflight's FORMOSAT-5/SHERPA Mission", SmallSat 2016.
- [ISEDN2] ISED Canada, *N2 — Space Station Licences*, 2021 (modified 2026).
- [PUIG11] Puig-Suari, J. et al., "Recent CubeSat Launch Experiences on U.S. Launch Vehicles", SmallSat 2011.
- [RANKIN19] Rankin, K. et al., "How Not to Build a CubeSat", SmallSat 2019.
- [RSSSR] Government of Canada, *Remote Sensing Space Systems Regulations*, SOR/2007-66.
- [SXRPUG] SpaceX, *Rideshare Payload User's Guide*, v11, 2026.
- [VEGACUM] Arianespace, *Vega C User's Manual*, Issue 0 Rev. 0, 2018.
