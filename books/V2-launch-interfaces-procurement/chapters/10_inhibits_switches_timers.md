# Chapter 10 — Inhibits, Switches and Timers

> **Recommended background.** CubeSat Design Specification Rev. 14.1, requirements 2.1.4, 2.3.1–2.3.8, 2.4.4 and 2.4.5 [CDS14]; SpaceX *Rideshare Payload User's Guide* v11, sections 3.3.4, 4.1.7.3, 5.5.7, 6.1.2 and 6.7.7 [SXRPUG]; *CubeSat 101*, section 6.9.1 on day-in-the-life testing [CS101]. Chapter 7 set out hazard severity and the link between fault tolerance and the number of inhibits; Chapter 9 described the propulsion module whose release path this chapter counts. S6, *On-board Computers and FPGAs*, and S7, *Flight Software*, own the timer hardware and the separation sequence software; O1, *Spacecraft Mission Operations*, Chapter 14, flies the sequence from the ground.

Inside a dispenser a CubeSat is a sealed box beside other people's spacecraft, and for the hours or months between close-out and deployment nobody can reach it. The launch provider has to be sure that in that time it will not switch itself on, transmit, unfold anything or release propellant, and that after deployment it will wait long enough before doing any of those things for the other payloads to drift clear. The means are physical: switches held open by the dispenser, a pin removed only at close-out, normally closed valves, and timers that start counting only when the spacecraft is free. This chapter shows how to design those devices and how to prove they work. It defines an inhibit precisely and counts inhibits by the minimal cut sets of each release path; places the separation switches and the remove-before-flight pin; sets the transmitter and deployment timers against the CubeSat Design Specification and the rideshare guide, including the tolerance of the timer itself; designs the logic that copes with switch bounce and with a switch that toggles inside the dispenser; and writes the day-in-the-life test that verifies the whole chain. The EOSAT-1 worked example runs the open simulator from separation, counts the inhibits of the configured architecture, and finds four design-review items, one of them in the simulator itself.

## Learning objectives

By the end of this chapter, you will be able to:

1. Distinguish an inhibit from a control, count the independent inhibits on an RF, deployment or propellant path from its minimal cut sets, and state the path's fault tolerance
2. Place separation switches and a remove-before-flight pin so that every power source, including the solar array, is isolated from the loads while the spacecraft is in the dispenser
3. Set deployment and transmitter timers that meet the CubeSat Design Specification and a rideshare guide with margin for the timer's own tolerance, and design reset logic that survives switch bounce and toggling
4. Write a day-in-the-life test and the inhibit verification during random vibration, with pass criteria the launch provider will accept

---

## 10.1 What an inhibit is, and what it is not

### 10.1.1 Definitions

The CubeSat Design Specification defines an inhibit as a physical device between a power source and a hazard, and states that a timer is not an independent inhibit [CDS14 2.3.7.1–2.3.7.2]. Both halves of the definition carry weight. "Physical device" excludes software flags, configuration values and procedures: a flight-software variable that holds the transmitter off is a control, however carefully it is coded, because a single upset or coding error defeats it. "Between a power source and a hazard" means the device interrupts the energy that would cause the hazard, so a switch in a signal line that commands a transmitter does not count while the transmitter itself is powered.

A **control** is anything else that reduces the chance of a hazardous event: a software timer, a two-step arming code, a procedure that says "do not command the burn wire until after 30 minutes". Controls matter, and a good design uses them, but they are not counted when the launch provider asks how many failures it takes to cause the hazard.

The rideshare guide adds two refinements. Inhibits must be independent and cannot be combined: one electrical command that opens two valves in series counts as a single inhibit [SXRPUG 5.5.7]. And when power inhibits are verified in vibration, the evidence must show that power was held off by the mechanical separation signal itself, "not because of other factors such as software delays" [SXRPUG 6.7.7].

*[Source: CubeSat Design Specification Rev. 14.1, 2.3.7; SpaceX Rideshare Payload User's Guide v11, sections 5.5.7 and 6.7.7]*

### 10.1.2 How many inhibits

The number of inhibits a path needs follows from the severity of its hazard (Chapter 7). A path whose failure could be catastrophic needs dual fault tolerance, which means three independent inhibits; a path whose failure would be critical needs single fault tolerance, two inhibits. The rideshare guide applies this directly to propellant: three inhibits for hypergols or wherever a release could be catastrophic, two for other systems [SXRPUG 5.5.7]. The CubeSat Design Specification sets three for each of its three paths without grading: three to propulsion activation [CDS14 2.1.4], three independent RF inhibits [CDS14 2.3.7] and three to the release of deployables [CDS14 2.3.8]. It notes that some launch providers accept one or two RF inhibits depending on transmitter power, and that three reduces the documentation needed [CDS14 2.3.7.3]. A design that provides three on every path meets both documents and avoids an argument about severity for each.

### 10.1.3 Counting inhibits by minimal cut sets

Counting devices on a drawing is error-prone, because a device that appears twice on a schematic may share a single failure cause and a parallel branch may bypass a device altogether. The reliable count uses the minimal cut sets of the release path.

Let the hazardous event (transmission, deployment, release) be a Boolean function $H$ of a set of basic events $e_1, \dots, e_n$, each of which is the failure of one inhibit to hold: a switch fails closed, a valve seat leaks, a driver turns on, a pin is missing. A **cut set** is a set of basic events whose joint occurrence makes $H$ true. A cut set is **minimal** if removing any one event from it makes $H$ false. If the smallest minimal cut set has $k$ events, then $k$ independent failures are needed to cause the hazard, and the path is $(k-1)$-fault tolerant:

$$\mathrm{FT} = \min_{C \in \mathcal{C}} |C| - 1,$$

where $\mathcal{C}$ is the family of minimal cut sets. For a path that is a series chain of $m$ independent devices, each of which alone stops the hazard, there is one minimal cut set containing all $m$ devices, $k = m$, and the fault tolerance is $m-1$. A parallel pair inside the chain (two latch valves feeding one thruster, for example) contributes two alternative events at that stage, multiplies the number of minimal cut sets by two and leaves $k$ unchanged: the pair counts as one inhibit. A common cause (one command that opens two valves, one switch that feeds two lines) is modelled as a single event that defeats several devices at once, and it reduces $k$.

For the small systems on a CubeSat the family $\mathcal{C}$ can be found exactly by enumerating subsets of events in order of size, which is what `analysis/ch10_inhibits.py` does. The method has the advantage that a reviewer can read the Boolean function of each path as a single line of code and check it against the schematic.

---

## 10.2 Separation switches and RBF pins

### 10.2.1 What the CubeSat Design Specification requires

The specification's power-off requirement is broad: the CubeSat power system, which it defines to include all battery assemblies and solar cells, shall be off from delivery to the launch vehicle until deployment, with powered battery-protection circuits allowed [CDS14 2.3.1]. The means is at least one deployment switch, actuated while the CubeSat is in the dispenser, that in its actuated state electrically disconnects the power system from the powered functions; it must stay actuated throughout integration and should sit at or below the surface that contacts the dispenser or the neighbouring CubeSat [CDS14 2.3.2–2.3.2.3]. A real-time clock may run from its own isolated circuit if it is current-limited below 10 mA and runs below 320 kHz [CDS14 2.3.3]. A remove-before-flight (RBF) pin must cut all power when inserted, protrude no more than 6.5 mm from the rail surface, and sit in the dispenser's access-port locations if the dispenser has them; if it does not, the pin is removed before integration [CDS14 2.3.4–2.3.5].

### 10.2.2 The dispenser side

A rail dispenser actuates the CubeSat's switches through its pusher or its rails, and has switches of its own. Each EXOpod Nova slot carries two redundant magnetic-lock actuators for its door and two normally open reed switches that report the door and deployment-wagon state as telemetry; these belong to the dispenser and are not the CubeSat's inhibits [EXONOVA 5.1]. Its own RBF set secures the doors, the spring and the deployment wagon during handling, and the door RBF is removed last [EXONOVA 4.1.5]. Large access windows on three sides allow RBF removal, charging, software loading and functional checks after the CubeSat is in the slot [EXONOVA 4.2.5]. Because the Nova has access windows, EOSAT-1's RBF pin can stay in until dispenser close-out and come out through a window; the window locations, and whether the launch vehicle harness blocks any of them, go into the ICD (Chapter 5).

*[Source: EXOpod Nova User Manual Rev. 1.2, sections 4.1.5, 4.2.5, 5.1]*

### 10.2.3 Where the switches go: EOSAT-1's architecture and finding V2-DR-12

Extension X2 gives EOSAT-1 three separation switches on the −Z rail feet, actuated by the dispenser: SW-A and SW-B in series in the battery positive line, SW-C in the battery return, with the RBF pin in series with all three [EXTENSION X2]. The transmitters are also gated by the on-board computer's timer, which X2 rightly does not count.

The words "in the battery line" leave a path open. EOSAT-1's body-mounted cells (0.198 m² stowed) feed the bus through the maximum power point tracker. If the switches isolate only the battery, light on the body cells powers the bus with all three switches actuated. In the minimal-cut-set analysis the RF path then has a cut set of order one, {cells illuminated}, once the software-commanded PA switch is assumed on, as the counting rule requires. Inside a closed dispenser in a closed fairing there is no light, but there is light in the clean room during integration and fit check, through an open access window after the slot is loaded, and in a vibration test with the spacecraft out of its container. The specification's definition of the power system includes solar cells for this reason.

The correction is a matter of placement. With SW-A and SW-B in the positive line downstream of the junction of battery and array, and SW-C in the common return, the only minimal cut set for the RF path is {SW-A, SW-B, SW-C}: three inhibits, dual fault tolerant, whether or not light reaches the cells. Table 10.1 shows the counts, and Figure 10.1 the corrected architecture.

**Table 10.1** — Minimal cut sets of EOSAT-1's hazard paths, from `analysis/ch10_inhibits.py`. "Counting rule" treats software-commanded switches as always on, as CDS 2.3.7 requires; "with commanded switch" includes them as basic events for information. The last three rows are the valve paths of the former monopropellant module (§10.5.2), kept because they show a parallel branch and a shared command.

| Path | Architecture | Lowest-order minimal cut set(s) | Order $k$ | Fault tolerance |
|---|---|---|---|---|
| RF (counting rule) | X2 as written: switches in battery line only | {cells illuminated} | 1 | 0 |
| RF (with PA switch) | X2 as written | {cells illuminated, PA switch} | 2 | 1 |
| RF (counting rule) | X2 corrected: switches downstream of the battery–array junction | {SW-A, SW-B, SW-C} | 3 | 2 |
| RF (with PA switch) | X2 corrected | {SW-A, SW-B, SW-C, PA switch} | 4 | 3 |
| Deployables (counting rule) | X2 corrected | {SW-A, SW-B, SW-C} | 3 | 2 |
| Iodine reservoir heating (counting rule) | X2 corrected | {SW-A, SW-B, SW-C} | 3 | 2 |
| Iodine reservoir heating (with commanded switches) | X2 corrected, propulsion line, heater | {SW-A, SW-B, SW-C, prop line, heater command} | 5 | 4 |
| Thruster firing (with commanded switches) | as above, with the two-step arm | {SW-A, SW-B, SW-C, prop line, heater command, arm} | 6 | 5 |
| Former module: propellant, electrical activation | X2 corrected + X4 | {SW-A, SW-B, SW-C, prop line, latch command, FCV command} | 6 | 5 |
| Former module: activation or seat leak | X4 | {latch A seat, FCV seat}; {latch B seat, FCV seat} | 2 | 1 |
| Former module: one command for both valves | variant for comparison | {SW-A, SW-B, SW-C, prop line, single command} | 5 | 4 |

*[Source: analysis/ch10_inhibits.py, cut[*]; `subsystems/prop.yaml`, `subsystems/tcs.yaml` and `subsystems/eps.yaml` for the iodine rows]*

![Figure 10.1](figures/out/fig_v2_10_1_inhibits.png)

**Figure 10.1** — EOSAT-1 inhibit schematic with the switch placement of finding V2-DR-12: SW-A and SW-B in the positive line downstream of the battery and array junction, SW-C in the common return, the RBF pin in series. Software-commanded switches on the load side are shown but not counted. The iodine thruster hangs on the propulsion line behind two of them, the line switch and the reservoir heater command; it has no valve.

*[Source: figures/scripts/fig_v2_10_1_inhibits.py; EOSAT1_EXTENSIONS.md X2; subsystems/eps.yaml power_lines; subsystems/prop.yaml; subsystems/tcs.yaml heaters]*

V2 records the item as **V2-DR-12**: X2 should state that the separation switches isolate every power source, battery and array, from the bus. The fix costs nothing at this stage of design. Late, it would mean rewiring the power distribution, and in the meantime the integration procedure would have to keep the body cells covered whenever the RBF pin is out.

**The series reference.** The corrected chain is the inhibit chain of the whole series: three separation switches, SW-A and SW-B in the positive line downstream of the junction of battery and array and SW-C in the return, with the RBF pin in series. S3, D4 and V1 use the same chain, and where another volume or tool shows a different arrangement, this one governs.

**The return switch and the ground.** A switch in the return leg carries a condition that a switch in the positive line does not. It is an inhibit only while nothing else joins battery negative to the bus return or to the structure. The spacecraft's single-point ground therefore sits on the load side of SW-C, and the pack frame, the solar panel returns, the battery heater return and any umbilical shield reach battery negative only through the switch. A board whose mounting holes are tied to 0 V on the battery side of SW-C, or a pack whose frame is bonded to battery negative and bolted to the structure, closes a path round the switch, and the cut set of Table 10.1 loses a member with no change on the schematic. Catalogue power boards differ in how they wire their inhibits and in what they do at their mounting holes, so the check is made on the boards as delivered (V1 Chapter 8, §8.2.1). The test is one line in the inhibit check of §10.7.1: with all three switches actuated and the RBF pin fitted, battery negative to structure reads at least 1 MΩ. A ground-leg inhibit is also what Nanoracks requires of every CubeSat it deploys from the ISS [NRCSD-IDD 4.1.4, as read for this edition], so a spacecraft built to the series chain meets that rule without rewiring (Chapter 4, §4.4.1).

### 10.2.4 The real-time clock and the quiescent budget: finding V2-DR-13

EOSAT-1's LEOP manual describes the pre-separation state as "all systems off except timer circuit" (`manual/09_leop.md` §3.1). A timer circuit that runs while the switches are actuated is a real-time clock in the specification's terms, and must meet 2.3.3: isolated from the main power system, below 320 kHz, below 10 mA. The 10 mA ceiling is a safety limit set far above what a battery-powered design can afford. EOSAT-1's 100 Wh battery is 3.47 Ah at its 28.8 V nominal voltage; a 10 mA draw for 60 days removes 14.4 Ah, more than four times the capacity, and would flatten the battery in 14.5 days. The X5 storage budget of 3 % of state of charge over 60 days allows an average of 72 µA for everything that draws current through the dispenser period, protection circuits included.

The simulator starts the separation timer at separation, with nothing powered before it (engine phase 0 and 1; extension X9), which needs no clock at all: the timer is a hardware delay that receives power when the switches close. V2 records the difference as **V2-DR-13** and recommends the simulator's arrangement, in which the timer starts at switch release. If a design does keep a live clock in the dispenser, its current must be specified in microamps and measured, and its isolation shown in the inhibit analysis.

*[Source: analysis/ch10_inhibits.py, battery_capacity_Ah, CDS_RTC_10mA_60d_*, I_allowed_3pct_60d; subsystems/eps.yaml battery.capacity_wh]*

---

## 10.3 RF inhibits and transmitter timers

### 10.3.1 The two rules

The CDS and the rideshare guide set different rules for the first transmission. The CubeSat Design Specification forbids any signal earlier than 45 minutes after deployment, while allowing the CubeSat to power on at once [CDS14 2.4.5]. The rideshare guide sets a minimum turn-on delay that depends on the transmitter's EIRP and the separation velocity, tabulated for dedicated rideshare missions, and states that values may be interpolated [SXRPUG 4.1.7.3, Table 4-10]. The guide's table protects the launch vehicle and co-payloads from near-field RF at close range; the CDS rule gives the dispensed CubeSats time to separate from each other and was written for a world of shared P-PODs.

For EOSAT-1 the two rules differ by two orders of magnitude. Interpolating the guide's table (logarithmically in EIRP, linearly in velocity) at the X6 ejection velocity of 1.5 m/s gives the delays in Table 10.2. The longest, 13.5 s for the S-band transmitter at its HIGH power step, is less than a hundredth of the CDS's 2 700 s. The CDS rule is the one that binds, and the series baseline treats it as binding for EOSAT-1.

**Table 10.2** — EOSAT-1 transmitters against the rideshare guide's turn-on delay (Table 4-10, interpolated at 1.5 m/s) and the CDS 45-minute rule.

| Transmitter | RF power | Antenna gain | EIRP | RPUG minimum delay | CDS minimum delay |
|---|---|---|---|---|---|
| UHF beacon, 437.5 MHz | 1.0 W | 0 dBi | 1.0 W | 4.5 s | 2 700 s |
| S-band, LOW step | 1.0 W | 3 dBi | 2.0 W | 7.2 s | 2 700 s |
| S-band, NOMINAL step | 2.0 W | 3 dBi | 3.99 W | 9.9 s | 2 700 s |
| S-band, HIGH step | 5.0 W | 3 dBi | 9.98 W | 13.5 s | 2 700 s |

*[Source: analysis/ch10_inhibits.py, EIRP[*], RPUG_delay[*]; subsystems/ttc.yaml beacon.rf_power_w, pa_low/nominal/max_power_w, sc_gain_dbi; SpaceX Rideshare Payload User's Guide v11, Table 4-10]*

The rideshare guide adds one more condition: transmitters centred in six bands between 2 206.0 and 2 387.5 MHz must stay off until the end of the mission's upper-stage flight, usually at least an hour after the first deployment [SXRPUG 4.1.7.3]. EOSAT-1's S-band downlink at 2 200.0 MHz has an occupied bandwidth of 98.8 kHz at its 128 kbps HIGH rate (QPSK, RS(255,223), roll-off 0.35), so its upper edge is 5.951 MHz below the lowest of those bands. The check takes a line in the compliance matrix, and the transmitter verification webform the guide requires asks for exactly this information [SXRPUG App. G].

RF transmission of any kind is prohibited during integration to launch-vehicle hardware, and open-air RF checkouts during integration are prohibited [SXRPUG 9.5.2]. Functional tests of a transmitter after integration therefore use a cabled connection or are not done; this is one reason the inhibit chain must be verified before close-out (§10.7).

### 10.3.2 Where the timer sits in the RF path

A timer ends the inhibition after separation, although it does not count as an inhibit, and its design decides whether the 45-minute rule is met. The common arrangements are:

- a **hardware delay** (an RC or counter circuit) powered at switch release, which enables the transmitter power line when it expires;
- a **software timer** in the on-board computer, which boots at switch release and enables the transmitter after a configured interval;
- a **hybrid**, in which a hardware delay holds the computer off for most of the interval and software adds the remainder.

The hardware delay is independent of the software and cannot be shortened by a reboot, but its tolerance is wide unless it is crystal-timed. The software timer is precise (EOSAT-1's computer clock drifts 12 ppm per `obdh.yaml`, 0.033 s over 2 760 s), but a reboot during the interval must not restart or shorten it, and the specification's reset rule (§10.6) must still be implemented. EOSAT-1's simulator uses the first arrangement for the 1 800 s separation timer and starts the bootloader, and with it the beacon, when that timer expires (extension X9).

---

## 10.4 Deployment inhibits and burn wires

Deployables are a hazard in the dispenser, where an antenna or panel released against the dispenser wall can jam the spacecraft or damage its neighbour, and just after separation, when a panel swinging out near another payload raises the collision cross-section. The CubeSat Design Specification asks for three independent inhibits to deployment [CDS14 2.3.8] and a wait of at least 30 minutes after the deployment switches are activated during ejection [CDS14 2.4.4]. The rideshare guide sets a shorter wait, 120 s after separation for attitude manoeuvres and for mechanical appendages, and asks for a bounding hard-body radius for any appendage deployed in the first 24 hours [SXRPUG 3.3.4].

EOSAT-1 has three deployables: the UHF beacon dipole and the two solar wings. The dipole is a tape-spring antenna held by a burn wire; the LEOP manual has the computer command the primary burn wire at about 2 A for 5 s at timer expiry, with a redundant circuit fired after a 60 s timeout if the first fails (`manual/09_leop.md` §3.4). Each wing has its own burn-wire release, deployed by ground command during LEOP with a configured deployment time of 30 s (`eps.yaml wing_deploy_time_s`). Every burn-wire driver sits behind the three separation switches, so each deployment path has the minimal cut set {SW-A, SW-B, SW-C} under the counting rule (Table 10.1). The burn-wire field-effect transistors are commanded by software, which is why they are drawn but not counted in Figure 10.1.

Deployment design also reaches into the verification plan. A deployment test changes the spacecraft's configuration, and some launch providers consider such a change to invalidate earlier vibration testing [CDS14 3.5.2.1]. A day-in-the-life test that does not fire the burn wires must also show that they would not fire before the minimum time [CS101 6.9.1]. Both shape the order of events in V1's campaign: deployment tests before the protoflight vibration test, with re-stowing by a controlled procedure, and the DITL with the burn wires replaced by dummy loads.

*[Source: CubeSat Design Specification Rev. 14.1, 2.3.8, 2.4.4, 3.5.2.1; SpaceX Rideshare Payload User's Guide v11, 3.3.4; sim/configs/eosat1/manual/09_leop.md §3.4; subsystems/eps.yaml]*

---

## 10.5 Propellant-release inhibits

### 10.5.1 EOSAT-1's iodine thruster

Since 4 December 2026 EOSAT-1 carries 0.378 kg of solid iodine in the reservoir of a gridded-ion thruster (`prop.yaml`). The configuration gives the unit no pressurised tank and no valve, so its release path differs from that of a liquid system. Iodine leaves the reservoir in quantity only when the reservoir is hot: the configured vapour-pressure fit gives 0.041 kPa at 25 °C and 1.95 kPa at 80 °C, the lower arm interlock. The event to count is inadvertent heating (hazard H-03 of Chapter 7), with inadvertent firing (H-03a) behind it.

The 20 W reservoir heater is fed from the propulsion power line `prop`, which is switchable and off by default (`eps.yaml power_lines`), and the heater is commanded and in manual mode by default (`tcs.yaml`). In the dispenser the minimal cut set for heating is {SW-A, SW-B, SW-C, prop line, heater command}, of order five. Under the counting rule the two commanded switches are taken as on, the three separation switches remain, and the order is three. A firing also needs the two-step arm (`PROP_SET_BURN`, then `PROP_ARM` with code 0xA5C3 within 300 s), which raises the order with commanded switches to six. The arm interlocks on reservoir temperature, attitude error, state of charge and phase are software checks and are not counted.

Chapter 7 claims less than the cut sets allow. Its hazard report counts the propulsion line, with the switches behind it, as one inhibit and the heater command as a second, which gives a fault tolerance of 1 against heating and 2 against firing. That count does not depend on showing that three switches pressed by one dispenser face are independent for this path (§7.7.6). The devices are the same in both counts; the difference lies in what the safety data package has to prove.

After separation the switches have released and only the commanded switches remain: {prop line, heater command} against heating, and the arm in addition against a firing. The heater therefore stays in manual mode and the line stays off until commissioning.

With every driver off there is no device to count, because a cold reservoir is contained by its temperature. At the 69 °C hot boundary that Chapter 9 takes from the rideshare guide, the same fit gives 1.0 kPa, half the pressure at which the thruster is allowed to arm. Whether that matters in a closed dispenser is a question for the thermal analysis of the stowed unit and for the supplier's data on a cold reservoir. The analysis has to meet the unit's +50 °C limit, which S2-DR-19 already examines for the firing case, and hazard report HR-EOSAT-02 keeps the supplier's data as an open item (Table 7.3).

*[Source: analysis/ch10_inhibits.py, cut[IODINE_heating], cut[IODINE_firing], cut[IODINE_heating_CDScount], cut[IODINE_heating_after_separation], cut[IODINE_firing_after_separation], iodine_vapour_kPa[*]; `subsystems/prop.yaml`; `subsystems/tcs.yaml`]*

### 10.5.2 Finding V2-DR-14: two seals or three (the former module)

V2-DR-14 was raised against the monopropellant module that EOSAT-1 carried until 4 December 2026. It is kept as a worked case because most CubeSat propulsion units have valves, and the counting errors it shows are common.

Extension X4 gave that module three inhibits in series: the propulsion power line (`prop`), held off by the separation switches and by software until phase 6; the normally closed latch valves, whose two branches A and B are in parallel and so count as one; and the normally closed flow-control valve [EXTENSION X4]. The two-step arm code was a procedural control and was not counted.

The cut-set analysis separates two questions that X4's single count of three combines. The first is **inadvertent activation**: what has to fail for the valves to be driven open? Every valve driver was powered from the `prop` line behind the three separation switches, and the latch and the flow-control valve had separate commands. The minimal cut set is {SW-A, SW-B, SW-C, prop line, latch command, FCV command}, of order six, well beyond dual fault tolerant against activation in the dispenser. The variant in which one command opens both valves, the case the rideshare guide's independence clause forbids counting twice, has order five; it still exceeds three inhibits only because of the separation switches upstream.

The second question is **release by leakage**: what has to fail for propellant to reach the nozzle with every driver off? Only the valve seats stood between the tank and the thruster, in two stages. A leak in either latch branch defeats the latch stage, so the minimal cut sets are {latch A seat, FCV seat} and {latch B seat, FCV seat}, of order two. Against a seat leak, that propellant path was single fault tolerant.

The rideshare guide asks for two inhibits to release for non-hypergolic systems and three where a failure could be catastrophic [SXRPUG 5.5.7]; the CubeSat Design Specification asks for three inhibits to *activation* [CDS14 2.1.4]. The former module met the CDS clause with margin. Against the guide it met the two-inhibit requirement for leakage, and met the three-inhibit requirement only if the range accepted that release by seat leakage of 0.400 kg of an ADN-class monopropellant is not catastrophic. That judgement belongs to the range safety authority, which makes it on the safety data package of Chapter 7, so the spacecraft team has to make the argument explicitly. V2 recorded it as **V2-DR-14** with four options:

1. **Argue the severity (preferred first step).** Present the hazard report with the quantity, the propellant's toxicity and flammability data from its safety data sheet, the integrated leak test at MEOP after environments, and the fact that a seat leak in the dispenser releases liquid slowly into a closed volume. If the range classes the hazard as critical, two seals suffice.
2. **Add a third seal.** A burst disc in series with the flow path, or a third normally closed valve on an independent command, gives order three against leakage. It adds mass, a component to qualify and, for a burst disc, a one-shot opening event after separation.
3. **Fuel at the launch site after the leak check.** This reduces the time with propellant behind the seats but not the number of seals, so it does not close the finding by itself.
4. **Fly unfuelled.** It removes the hazard and the mission's disposal capability; not acceptable for EOSAT-1.

The iodine thruster closes the finding for EOSAT-1, since it has no valve seat to leak. The severity question remains and has moved to hazard H-03: Chapter 7 grades the release of iodine vapour as critical and asks the launch provider to confirm the grading.

*[Source: analysis/ch10_inhibits.py, cut[PROP_activation], cut[PROP_with_seats], cut[PROP_single_command_variant]; EOSAT1_EXTENSIONS.md X4]*

### 10.5.3 The seven-day rule and the phase gate

The rideshare guide forbids propulsive manoeuvres for seven days after separation, to give time for all co-payloads to be catalogued and spread out [SXRPUG 3.3.4]. EOSAT-1's on-board gate allows arming from phase 6 (`interlocks.min_phase`), and phase 6 is declared at T+48 to 72 h in the LEOP manual. Between the declaration and the end of the seventh day, 96 to 120 hours, the spacecraft would accept a burn that the launch contract forbids. Chapter 2 records this as a compliance finding; the inhibit view adds that the gap is closed by a control, so either option is acceptable as long as it is written down: an operations constraint in the LEOP and commissioning plans and on the manoeuvre card, or an on-board interlock on time since separation (604 800 s) added to the arm interlocks. The second is more reliable and costs one parameter; the first costs nothing but discipline.

---

## 10.6 Switch bounce and timer reset logic

### 10.6.1 The reset rule

The specification requires that if a deployment switch toggles from the actuated state and back, the satellite resets to its pre-launch state, including its transmission and deployment timers [CDS14 2.3.2.4]. The rule covers a real event: a CubeSat that shifts on its rails under vibration can release a switch for milliseconds, and a spacecraft that started its 30-minute count during ascent would deploy its antenna inside the dispenser. Georgia Tech's ARMADILLO is a published case of reset-condition logic whose flaw was found only in orbit; the team recovered the spacecraft after 949 days [MCDONALD22]. Timer and reset logic deserves the same review as the inhibits themselves.

### 10.6.2 Debouncing against the ejection time

A mechanical switch bounces when it opens: its contacts make and break for a few milliseconds before settling. Separation logic must distinguish bounce from a real release and from a toggle. The quantity that sets the design is the time the spacecraft takes to leave the dispenser. For a 6UXL slot with 365.9 mm rails and an exit velocity of 1.5 m/s, the travel takes between $L/v = 0.244$ s (constant velocity, a lower bound) and $2L/v = 0.488$ s (uniform acceleration over the whole rail, an upper bound for a spring that pushes all the way out).

A simple and testable design is a two-condition state machine:

1. **Armed in dispenser.** Switches actuated, timer held at zero. A switch reading "released" starts a debounce window $t_d$.
2. **Release confirmed.** If all switches read released continuously for $t_d$, the timer starts. If any switch returns to actuated within $t_d$, the logic returns to state 1 and the timer stays at zero.
3. **Timing.** If any switch returns to actuated at any time before the timer expires, the logic resets to state 1, clearing the timer. This is the CDS 2.3.2.4 reset.
4. **Expired.** Deployment and transmitter enables are released in sequence.

With contact bounce assumed at no more than 10 ms (a typical figure for miniature snap-action switches; the switch data sheet should replace it), a window $t_d = 50$ ms rejects bounce by a factor of five and is still 4.9 times shorter than the fastest ejection, so the logic confirms release while the spacecraft is still on the rails and has no chance of mistaking a clean release for bounce. State 3 needs care in a design where the switches *open* the circuit that powers the timer: a switch that re-actuates removes the timer's power, which resets it physically, provided the timer has no hold-up capacitance large enough to keep counting through a short re-closure. The DITL of §10.7 tests exactly that.

*[Source: analysis/ch10_inhibits.py, eject_time_*, debounce_*; EXOpod Nova User Manual Rev. 1.2, Table 1 (rail length 365.9 mm); assumption A5 (1.5 m/s), A10 (bounce ≤ 10 ms)]*

### 10.6.3 Timer tolerance: finding V2-DR-15

EOSAT-1's separation timer is set to 1 800 s exactly (`simulation.yaml phases.separation_timer_s`). The antenna burn wire fires at timer expiry, so the nominal deployment time meets CDS 2.4.4 with zero margin. Any timer has a tolerance. A hardware delay that runs 1 % fast deploys at 29.7 min, and one that runs 5 % fast at 28.5 min; both break the rule. The nominal setting that guarantees compliance at the fast limit is

$$t_{nom} \geq \frac{t_{rule}}{1 - \epsilon},$$

where $\epsilon$ is the fractional tolerance of the timer over temperature, supply voltage and life. Table 10.3 gives the values.

**Table 10.3** — Minimum nominal timer settings that keep the fast limit of the timer compliant with the CDS deployment (30 min) and transmission (45 min) rules.

| Timer tolerance $\epsilon$ | Minimum deployment timer | Minimum transmitter timer | Deployment time of a 1 800 s timer at the fast limit |
|---|---|---|---|
| 0.1 % | 1 801.8 s | 2 702.7 s | 29.97 min |
| 1 % | 1 818.2 s | 2 727.3 s | 29.70 min |
| 2 % | 1 836.7 s | 2 755.1 s | 29.40 min |
| 5 % | 1 894.7 s | 2 842.1 s | 28.50 min |

*[Source: analysis/ch10_inhibits.py, min_deploy_timer_nominal[*], min_TX_timer_nominal[*], early_deploy_at_1800[*]]*

The same arithmetic applies to extension X8, which proposes a separate transmitter timer of exactly 2 700 s and so also has zero margin. V2 records **V2-DR-15** and proposes a refinement for the author's ruling alongside X8: a deployment timer of 1 860 s and a transmitter timer of 2 760 s (X8b in `analysis/EXTENSIONS_ch10.md`). These cover a timer tolerance of 3.23 % and 2.17 % respectively, which includes a crystal-less hardware delay specified at ±2 %, and they cost one more minute of silence each. With a software timer on the computer's crystal the margin can be smaller, but it should never be zero, because the DITL measures the timer and a measured 2 699 s fails the test.

---

## 10.7 Verifying inhibits: day-in-the-life and vibration checks

### 10.7.1 Day-in-the-life

The day-in-the-life (DITL) test recreates the separation sequence on the flight unit with the final flight software and records what the spacecraft does. *CubeSat 101* sets the minimum content of its report: the as-run procedure with every step time-stamped, proof that the separation switches function, proof that the timers function, a simulation of flight-like release of the deployables, the time of deployment and the time of first transmission [CS101 6.9.1]. The test is usually run before environmental testing, so that deployment can be demonstrated without invalidating the vibration test, and once it is done no flight code may change without a retest [CS101 6.9.1].

A DITL procedure for EOSAT-1 follows directly from the state machine of §10.6.2 and the rules of §10.3–10.5:

1. **Set-up.** Flight unit on the bench in a test pod or fixture that actuates the separation switches like the dispenser; battery at flight-like state of charge; burn wires replaced by dummy loads instrumented for current; transmitter outputs into calibrated loads with RF detectors; spectrum analyser on the beacon and S-band ports; a data logger on bus voltage, switch states, timer outputs and every load line, time-stamped against a common clock.
2. **Inhibit check.** With switches actuated and RBF out, confirm zero current on every load line and no RF on any port for a period long enough to show that nothing starts (one hour is a common choice). Repeat with the body cells illuminated by a lamp, to verify the V2-DR-12 placement. Measure battery negative to structure with an insulation tester at no more than 50 V and confirm at least 1 MΩ, which shows that nothing bypasses the return switch (§10.2.3).
3. **Bounce and toggle.** Release the switches for 10, 30 and 100 ms and re-actuate: the timer must not start for releases shorter than the debounce window, and must reset to zero for any re-actuation after release is confirmed (CDS 2.3.2.4).
4. **Release.** Release the switches and hold them released. Record the time of each event: bus power, computer boot, burn-wire current on each circuit, first RF on each transmitter.
5. **Redundancy.** Repeat with the primary burn-wire circuit open, to show the redundant circuit fires after its 60 s timeout.
6. **Reboot during timing.** Force a computer reset during the timer interval and show that the deployment and transmitter times are not shortened.
7. **Temperature corners.** If the timer is a hardware delay, repeat step 4 at the cold and hot ends of the acceptance range to measure the tolerance that Table 10.3 needs.

The pass criteria are numerical: no current on any load and no RF on any port before release; at least 1 MΩ from battery negative to structure with every inhibit open; the first burn-wire current no earlier than 30.0 min after release; the first RF no earlier than 45.0 min after release; a reset to zero on every toggle; no shortening on reboot.

### 10.7.2 Inhibits in random vibration

The rideshare guide requires that separation detection circuits be verified before and after dynamic tests, and that RF and deployable systems be shown inhibited during random vibration [SXRPUG 6.1.2]. The power components must be fully integrated and flight-like, the batteries at flight charge state, and every RBF and ground-support inhibit removed, so that the test shows the power was held off by the mechanical separation signal. Evidence may be boot logs or oscilloscope records showing no power-up [SXRPUG 6.7.7]. For EOSAT-1 that means monitoring the bus and at least one load line through each axis of the protoflight random test, with the switches actuated by the test pod, and inspecting the records for any transient. A switch that chatters under vibration shows up here as microsecond pulses on the bus: harmless if the loads have not booted, but a finding to disposition, because it is the event the reset rule exists for.

---

## 10.8 Worked example: EOSAT-1 separation timeline and inhibit count

### 10.8.1 Inputs

Table 10.4 lists the inputs and where each comes from.

**Table 10.4** — Inputs to the EOSAT-1 inhibit and timeline analysis.

| Quantity | Value | Source |
|---|---|---|
| Separation timer | 1 800 s | `simulation.yaml phases.separation_timer_s` |
| Sequence after timer expiry | power stabilise 30 s, antenna deploy 60 s, beacon start 10 s | `manual/09_leop.md` §3.1 |
| Switch and RBF architecture | three switches, RBF in series | extension X2 |
| Propellant path | iodine thruster: prop line (default off), reservoir heater 20 W (commanded), two-step arm within 300 s | `subsystems/prop.yaml`, `tcs.yaml`, `eps.yaml` |
| Former module's path, for comparison | prop line, latch stage (A ∥ B), FCV | extension X4 |
| Transmitters | UHF beacon 1.0 W, 0 dBi; S-band 1/2/5 W, 3 dBi, 2 200.0 MHz | `subsystems/ttc.yaml` |
| Ejection velocity | 1.5 m/s | assumption A5, inside the Nova band [EXONOVA Fig. 15] |
| Rail length | 365.9 mm (6UXL) | [EXONOVA] Table 1 |
| Rules | CDS 2.1.4, 2.3.2.4, 2.3.7, 2.3.8, 2.4.4, 2.4.5; RPUG 3.3.4, 4.1.7.3, 5.5.7 | [CDS14], [SXRPUG] |

### 10.8.2 Method

Three scripts produce the results. `analysis/ch10_inhibits.py` computes the minimal cut sets of each path by enumeration, the timeline against each rule, the timer tolerance table, the interpolated transmitter delays and the debounce and quiescent arithmetic. `analysis/ch10_sim_timeline.py` starts the open simulator in its separation state (`engine.configure_separation_state()`) at `orbit.yaml t0_epoch` and ticks it for 2 400 s in 5 s steps, logging every change of spacecraft phase, beacon state, S-band transmit state and antenna state. Figure 10.2 combines both.

### 10.8.3 Results: timeline

The burn wire fires at **30.0 min**, meeting CDS 2.4.4 with zero margin. The beacon starts at $1800 + 30 + 60 + 10 = 1\,900$ s, **31.67 min** after separation, which is **13.33 min** earlier than CDS 2.4.5 allows. This is design-review finding V2-DR-16, which the series baseline lists against V2 and V1 and which O1 Chapter 14 teaches from the operations side. A single timer of 2 600 s would bring the first transmission to 45.0 min but delay the antenna to 43.3 min; extension X8 instead keeps the 1 800 s deployment timer and adds a transmitter timer of 2 700 s, at the cost of 13.33 more minutes of silence. Against the rideshare guide the design has ample margin: the antenna deploys 1 680 s after the 120 s appendage rule, and the transmitters' interpolated minimum delays are 4.5–13.5 s.

![Figure 10.2](figures/out/fig_v2_10_2_timeline.png)

**Figure 10.2** — EOSAT-1 separation-to-first-RF timeline against the CDS and rideshare rules: the configured sequence of the LEOP manual, the simulator run from `t0_epoch`, the X8 transmitter timer, and the X8b timer pair of finding V2-DR-15 with a ±2 % timer tolerance band.

*[Source: figures/scripts/fig_v2_10_2_timeline.py; analysis/ch10_inhibits.json; analysis/ch10_sim_timeline.json]*

### 10.8.4 Results: the simulator run and finding V2-DR-17

The simulator moved from phase 1 to phase 2 at 1 800 s and to phase 3 (bootloader) at 1 805 s, as configured. It also reported the UHF beacon radiating (`beacon_active`, 0x0527 = 1) from **14.0 min to 27.33 min** after separation, **800 s** in total at the 5 s resolution of the run, while the spacecraft was still in phase 1 with the separation timer running and the antenna stowed. The S-band transmitter stayed off.

The cause is visible in the code. The engine keeps the EPS, TTC and OBDH models ticking in phases 0 and 1 so that power and beacon telemetry stay alive (`engine.py`, the `_ALWAYS_ON` set). The TTC model sets `beacon_active` whenever the beacon is commanded on, a ground station is in view and the link closes; the commanded state `beacon_tx_on` defaults to on from `ttc.yaml beacon.enabled`, and the condition checks neither the spacecraft phase nor `antenna_deployed`. At `t0_epoch` a station comes into view about 14 minutes after the simulated separation, and the beacon "transmits" to it.

In the physical design of X2 this cannot happen, because the switches remove all power until separation and the timer holds everything off for 30 minutes. In the simulator it does, so a student who flies LEOP from phase 1 at the default epoch can receive beacon frames during the separation timer, which contradicts the LEOP manual, O1 Chapter 14 and the rules this chapter teaches. V2 records **V2-DR-17** with three options for the simulator's owner:

1. **Gate the beacon on phase (preferred).** Make `beacon_active` and the beacon's power draw require spacecraft phase ≥ 3 and, once X8 is ruled, the transmitter timer.
2. **Gate on the antenna.** Require `antenna_deployed`, which also ties the beacon to the deployment step; the simulator currently models deployment as the commanded `TTC_DEPLOY_ANTENNA` step (the antenna stayed stowed through the 2 400 s run), so this option needs the automatic burn-wire step of `manual/09_leop.md` §3.4 to be modelled as well.
3. **Document it.** Keep the behaviour as a training simplification and say so in the instructor guide. This is the weakest option, because it teaches the opposite of the rule.

*[Source: analysis/ch10_sim_timeline.py and .json; sim/packages/smo-simulator/src/smo_simulator/engine.py (_tick_spacecraft_phase, _ALWAYS_ON); models/ttc_basic.py (beacon_active)]*

### 10.8.5 Results: inhibit count

With the switch placement of V2-DR-12, EOSAT-1 has three independent inhibits on the RF path and on each deployment path (order-3 minimal cut set {SW-A, SW-B, SW-C}), meeting CDS 2.3.7 and 2.3.8. As X2 is written, with the switches in the battery line only, the RF and deployment paths have an order-1 cut set through the body cells. Heating of the iodine reservoir in the dispenser has order five with the commanded switches included and order three under the counting rule, and a firing has order six, meeting CDS 2.1.4; the hazard report claims the more conservative count of Chapter 7 (§10.5.1). The former module's valve path had order six against electrical activation and order two against seat leakage (V2-DR-14, closed for EOSAT-1 by the change of thruster).

### 10.8.6 Checks

- **Limiting case of the cut-set code.** A pure series chain of $m$ events returns one cut set of order $m$; adding a parallel branch returns twice as many cut sets of the same order; a single command over two valves reduces the order by one. The script reproduces all three (Table 10.1, last three rows).
- **Timeline by hand.** 1 800 + 100 = 1 900 s = 31.67 min; 2 700 − 1 900 = 800 s = 13.33 min.
- **Simulator against configuration.** The phase 1 → 2 transition at 1 800 s in the run matches `separation_timer_s`, so the timer arithmetic and the simulator agree.
- **Interpolation.** At 1.0 m/s and exactly 1 W or 10 W, the interpolation returns the table's own entries (6 s and 18 s); 1.5 m/s lies between the 1.0 and 2.0 m/s rows as expected.

---

## Summary

An inhibit is a physical device between a power source and a hazard; a timer, a software flag or an arming code is a control, useful but not counted. The number of independent inhibits on a path is the order of its smallest minimal cut set, and the fault tolerance is one less. Counting by cut sets catches the two common errors of counting by drawing: a parallel branch counted twice, and a common cause, such as one command for two valves or a power source that bypasses the switches, counted as independent. Separation switches must isolate every source, solar array included; the RBF pin is a ground inhibit; a live clock in the dispenser must be isolated and draw microamps. Transmitter and deployment timers must meet the strictest applicable rule, which for a CubeSat is usually the CDS 45-minute and 30-minute rules, with margin for the timer's own tolerance, and reset logic must reject switch bounce and restart the count on any toggle. The DITL and the inhibit monitoring during random vibration are the evidence.

For EOSAT-1 the analysis finds three inhibits on the RF and deployment paths once the switches are moved downstream of the battery–array junction (V2-DR-12), order five against heating of the iodine reservoir in the dispenser and six against a firing, with the former module's seat-leakage finding (V2-DR-14) closed by the change of thruster, a first transmission 13.33 min early with X8 as the remedy (V2-DR-16) and zero timer margin in both the configured and X8 timers (V2-DR-15, with the 1 860 s / 2 760 s pair proposed), a quiescent-drain constraint on any timer live in the dispenser (V2-DR-13), and a simulator whose UHF beacon radiates during the separation timer for 800 s of the run from `t0_epoch` (V2-DR-17).

---

## Problems

**10.1** A 3U CubeSat has one separation switch in the battery positive line, an RBF pin in series with it, and a transmitter whose power line is switched by a MOSFET driven by the computer's software timer. (a) List the minimal cut sets of the RF path under the counting rule. (b) How many independent RF inhibits does it have? (c) Add the fewest devices that bring it to three.

**10.2** Design a switch-bounce and reset scheme for a 6U in a 340.5 mm rail slot with an ejection velocity of 1.8 m/s and a switch bounce of 5 ms. Give the ejection-time bounds, your debounce window and its ratio to the fastest ejection, and the behaviour required by CDS 2.3.2.4.

**10.3** Explain, with reference to CDS 2.3.7.2 and to RPUG 6.7.7, why EOSAT-1's 1 800 s timer cannot be counted as an RF inhibit even though the beacon cannot transmit while it runs.

**10.4** Write the DITL procedure steps and pass criteria for EOSAT-1 with the X8b timers (1 860 s deployment, 2 760 s transmitter).

**10.5** The ARMADILLO case [MCDONALD22] involved a reset condition found only in orbit. List three conditions under which EOSAT-1's separation logic must reset or must not reset, and the DITL step that tests each.

**10.6** For EOSAT-1, compute the period between the earliest declaration of phase 6 in the LEOP manual and the end of the rideshare guide's seven-day propulsion ban, and propose the on-board interlock that would close it. Give the parameter value in seconds.

**10.7** A hardware timer is specified at ±3 % over temperature. What are the minimum nominal settings for the deployment and transmitter timers? Does X8b cover it?

**10.8** EOSAT-1's S-band transmitter is moved to 2 210.0 MHz. Which rideshare-guide condition does it now meet, and what does that do to the earliest S-band transmission?

### Answers

10.1 (a) Under the counting rule the MOSFET is assumed on, so the minimal cut sets are {switch fails closed} in flight (the RBF pin is removed before flight) and, if the array feeds the bus upstream of the switch, also {cells illuminated}. (b) One. (c) Two further separation switches in series (one in the return), placed downstream of the battery–array junction.
10.2 $L/v$ = 0.189 s, $2L/v$ = 0.378 s; a 25 ms window gives a factor 5 over bounce and is 7.6 times shorter than the fastest ejection; any re-actuation after confirmed release resets both timers to zero and returns to the pre-launch state.
10.3 The timer is not a physical device between the power source and the hazard: the beacon is powered from the bus whenever the switches are released, and a single timing failure would enable it. The guide also requires the inhibit to be shown to act on the mechanical separation signal alone.
10.4 Open answer following §10.7.1, with pass criteria first burn-wire current ≥ 30.0 min and first RF ≥ 45.0 min after release (nominal 31.0 and 46.0 min), reset on toggle, no shortening on reboot.
10.5 Examples: reset on any switch re-actuation after release (step 3); no reset of the timer interval by a computer reboot (step 6); no start on releases shorter than the debounce window (step 3).
10.6 96–120 h (phase 6 at 48–72 h, ban to 168 h). Interlock: time since separation ≥ 604 800 s before arming.
10.7 1 855.7 s and 2 783.5 s. No: X8b (1 860 s, 2 760 s) covers the deployment timer but not the transmitter timer; 2 790 s would.
10.8 Its occupied band falls inside band 1 (2 206.0–2 216.0 MHz) of RPUG 4.1.7.3, so the S-band must stay off until the end of the upper-stage mission, usually at least 3 600 s after the first deployment; the UHF beacon is unaffected.

*[Source: analysis/ch10_inhibits.py; answers 10.2 and 10.7 computed in the same script (P2_*, P7_*)]*

---

## References

- [CDS14] Johnstone, A., *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, Cal Poly SLO, February 2022.
- [NRCSD-IDD] Nanoracks, *NanoRacks CubeSat Deployer (NRCSD) Interface Definition Document*, NR-NRCSD-S0003, 29 May 2018, section 4.1.4.
- [CS101] NASA CubeSat Launch Initiative, *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, October 2017.
- [EXONOVA] Exolaunch GmbH, *EXOpod Nova User Manual*, Rev. 1.2, June 2024.
- [MCDONALD22] McDonald, D., "Recovery of a Lost Satellite: The ARMADILLO Mission", 36th Annual Small Satellite Conference, 2022.
- [SXRPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026.
- EOSAT-1 configuration and simulator: `sim/configs/eosat1/simulation.yaml`, `subsystems/ttc.yaml`, `subsystems/eps.yaml`, `subsystems/prop.yaml`, `manual/09_leop.md`; `sim/packages/smo-simulator/src/smo_simulator/engine.py`, `models/ttc_basic.py`; V2 `EOSAT1_EXTENSIONS.md` (X2, X4, X5, X6, X8, X9).
