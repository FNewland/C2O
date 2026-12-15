# Chapter 7 — Battery design, sizing and safety

> **Recommended background.** Chapter 6 (the Li-ion cell, its OCV curve, resistance and cycle life), Chapter 2 (eclipse duration) and Chapter 5 (body-only generation before wing deployment). *Concurrent Spacecraft Design* (D1) §9.3.2 gives the first-cut battery sizing equation used here. Standards and requirements: ECSS-E-ST-20C Rev.2 §5.6 [ECSS-E-ST-20]; JSC-20793 Rev. D [JSC-20793D]; the CubeSat Design Specification Rev. 14.1 [CDS14.1]; NASA LSP-REQ-317.01 [LSP-REQ-317]; Aerospace Report TR-RS-2021-00017 [Ang2021].

A battery is cells, plus everything needed to make them safe and useful together: the series and parallel arrangement that gives the bus its voltage, the monitoring and balancing that keep the cells alike, the protections that stop a fault in one cell or one load from becoming a fire, the heater that keeps the cells warm enough to charge, and the procedures that look after the battery from the day it is accepted until the day the spacecraft leaves the launcher. This chapter treats each of these on EOSAT-1, whose battery is the GomSpace NanoPower BPX in its 8S-1P configuration: eight 3500 mAh 18650 cells in series, 24.0–33.6 V, 100 Wh nameplate, about 500 g, with an integral 6 W heater and no internal over-current protection [GS-BPX].

The chapter asks whether 100 Wh is the right size and which requirement sets it, what happens to the bus when one of the eight cells fails, and how much heater power the battery needs and how often the heater runs. The second question exposes a weakness in EOSAT-1's baseline that ECSS asks a designer to remove, and the chapter reports it as a design-review finding with its options.

## Learning objectives

By the end of this chapter you will be able to:

1. Size a battery from the eclipse energy, the depth-of-discharge limit, cycle life, safe-mode endurance and the launch and early-orbit phase, and identify the governing case.
2. Choose a series and parallel configuration from the bus voltage and the fault-tolerance rule, and analyse open-circuit and short-circuit cell failures against the bus protection.
3. Apply the battery safety requirements of JSC-20793, the CubeSat Design Specification and the launch provider (inhibits, protection, venting, thermal-runaway propagation).
4. Specify battery thermal control and the heater power it needs.
5. Plan battery handling, storage and the battery logbook from acceptance to launch.

---

## 7.1 Battery sizing

### 7.1.1 Eclipse energy and depth of discharge

The first-cut equation is D1's (§9.3.2):

$$E_{bat} = \frac{P_{ecl}\,t_{ecl}}{\mathrm{DoD}_{max}\,\eta_{dis}}$$

where $P_{ecl}$ is the load in eclipse, $t_{ecl}$ the longest eclipse, $\mathrm{DoD}_{max}$ the largest depth of discharge allowed, and $\eta_{dis}$ the discharge efficiency. EOSAT-1's configuration sets $\eta_{dis}$ = 1.0 and carries the round-trip loss as a charge efficiency of 0.94 (eps.yaml `battery`), so the denominator is the DoD alone. The eclipse energy is 13.34 Wh: the full nominal orbit-average load of 22.9 W held for the longest eclipse of 34.94 min (NUMBERS H5.1). Keeping the transmitter's orbit-average share in eclipse is conservative, since passes over the stations happen in sunlight as often as in shadow; without the transmitter the eclipse energy is 11.0 Wh (NUMBERS note N3).

The DoD limit comes from the mission's operations rules and from cycle life. EOSAT-1's manual allows 35 % in nominal operations (manual 01_eps.md §2.2), which on its own would need only 38.1 Wh.

### 7.1.2 Cycle life

A LEO battery cycles once per orbit. Chapter 6 showed that the DoD allowed for a three-year life (16 699 cycles) on the NMC fit to Preger et al.'s data is 17.3 %, and that capacity fade must be added on top. The battery energy needed for cycle life is the eclipse energy divided by that DoD, and divided again by the end-of-life capacity fraction if the battery must still meet the DoD at end of life:

$$E_{bat,life} = \frac{E_{ecl}}{\mathrm{DoD}_{life}\,(1 - \delta_{EOL})}$$

with $\delta_{EOL}$ the fade allowed at end of life, here 20 % `[ASSUMPTION, the conventional end of life]`.

### 7.1.3 Survival and safe mode

In safe mode the spacecraft sheds every load it can and points its arrays at the Sun. EOSAT-1's safe load is the computer (6 W), the receiver (1.5 W) and the attitude system in COARSE_SUN (4 W), 11.5 W in total (eps.yaml; aocs.yaml `control.modes`); with the battery heater on for the whole eclipse it becomes 19.5 W. The manual's mode table quotes about 20 W for SAFE, which matches the cold case (manual 01_eps.md §3; finding S3-DR-04). The battery must carry the safe load through the longest eclipse within its DoD limit, and it must also carry the spacecraft through any period with no generation that the fault-management design allows before it acts. One orbit at 11.5 W with no generation (the arrays lost, a CTG-024 class event in O1's cards) costs 18.1 Wh; at 19.5 W, 30.7 Wh.

### 7.1.4 Launch and early orbit before wing deployment

Between separation and wing deployment the spacecraft tumbles with only its body panels exposed. The mean projected area of a flat panel over random orientations is a quarter of its area, a result due to Cauchy that Chapter 2 derives, so the five body faces with 0.198 m² of cells collect on average 0.0495 m² of projected area. At beginning of life and the longest eclipse that gives

$$\bar{P}_{tumble} = \frac{A_{body}}{4}\,K_{BOL}\,(1 - f) = 9.08\ \mathrm{W}$$

with $K_{BOL}$ = 291.2 W/m² and $f$ = 0.370. The EOSAT-1 simulator multiplies the same expression by $\cos\beta$ (eps_basic `TUMBLING_PROJECTION_FACTOR` branch), which gives 8.50 W; a randomly tumbling body's mean projection does not depend on β, so the factor makes the simulator slightly conservative (finding S3-DR-09; Table 7.1 note).

The load in this phase depends on the sequence. During the 30-minute separation timer only the unswitchable computer and receiver lines are on, 7.5 W (manual 01_eps.md §2.5), and the spacecraft gains charge. Once the timer expires, the attitude system detumbles at 4 W, and the battery heater may cycle. The time the battery can carry this phase is set by O1's LEOP abort rule, which stops the sequence if SoC falls below 50 %, and by the simulator's initial SoC of 90 % (simulation.yaml `initial.soc_pct`).

### 7.1.5 The four cases for EOSAT-1

**Worked example 7.1: is 100 Wh the right battery?**

*Inputs.* As §7.1.1–7.1.4: eclipse energy 13.34 Wh, longest eclipse 34.94 min, DoD limit 35 %, DoD for a three-year life 17.32 % (Chapter 6), end-of-life fade 20 % `[ASSUMPTION]`, safe loads 11.5 W and 19.5 W, tumbling generation 9.08 W (BOL, longest eclipse), LEOP loads 7.5 W, 11.5 W (with detumble) and 15.5 W (with the heater at 50 % duty `[ASSUMPTION]`), 40 Wh available between 90 % and 50 % SoC.

*Method.* Each case gives a minimum nameplate energy (`analysis/ch07_battery_sizing.py`).

*Results.*

**Table 7.1** — EOSAT-1 battery sizing cases.

| Case | Calculation | Minimum nameplate |
|---|---|---|
| A. Nominal eclipse within the 35 % DoD limit | 13.34 Wh / 0.35 | 38.1 Wh |
| B. Three-year cycle life, NMC fit | 13.34 Wh / 0.1732 | 77.0 Wh |
| B′. Three-year cycle life with 20 % fade | 77.0 Wh / 0.80 | 96.3 Wh |
| C. Safe-mode eclipse, heater on, 35 % DoD | 19.5 W × 34.94 min / 0.35 | 32.5 Wh |
| D. LEOP: 24 h tumbling at 11.5 W, 90 % → 50 % SoC | (11.5 − 9.08) W × 24 h / 0.40 | 145 Wh |

*[Source: analysis/ch07_battery_sizing.py; tumbling generation without the simulator's cos β factor]*

![Figure 7.1](figures/out/fig_s3_07_1_sizing.png)

**Figure 7.1** — Minimum nameplate battery energy for each EOSAT-1 sizing case, against the 100 Wh BPX and its 87 Wh recommended window.

*[Source: analysis/out/ch07_battery_sizing.json]*

Cycle life with end-of-life fade governs: 96.3 Wh against 100 Wh fitted, a margin of 4 % (finding S3-DR-17). The 35 % DoD limit and the safe-mode case need less than half the battery. The LEOP case sets a time limit on the deployment sequence. With detumble running, tumbling generation falls short of the load by 2.42 W, and the 40 Wh between 90 % and 50 % lasts 16.6 h. If the heater also runs at half duty the deficit becomes 6.42 W and the time 6.2 h. With only the unswitchable lines on, the tumbling spacecraft gains 1.58 W and could wait indefinitely. A team that wanted to delay wing deployment by a full day with detumble running would need 145 Wh. The design response is operational: deploy the wings within the first few passes, as O1's LEOP sequence does, and keep the heater and detumble off until the wings are out if the first passes are lost.

*Sanity check.* Case B reproduces D1's EOSat-3U method (D1 §9.3.2, Step 3), where cycle life also governs. The GomSpace window case gives a DoD of 15.3 % (NUMBERS H5.3), which Chapter 6 showed reduces the cycle-life ratio to 1.26 before fade. The 100 Wh nameplate is also a figure in the CubeSat specifications, which is one reason so many CubeSat packs stop there. Revision 14.1 of the CubeSat Design Specification carries it as a note about the transport limit for consumer batteries [CDS14.1, §2.1.5]. The separate 6U specification, as read for this edition, makes it a requirement: total stored chemical energy of no more than 100 Wh [CDS-6U, §3.1.5].

**Finding S3-DR-30: 100.8 Wh against the 100 Wh figure.** EOSAT-1 is a 6U spacecraft, and its pack is eight cells of 3.5 Ah at a nominal 3.6 V: 8 × 3.5 Ah × 3.6 V = 100.8 Wh (Chapter 6 §6.2.4), which the configuration and the pack's product name round to 100 Wh. By nameplate arithmetic the pack is 0.8 Wh, 0.8 %, above the figure. Whether that matters depends on questions this book cannot settle: which specification and revision the dispenser provider invokes for the slot, how that provider wants stored energy to be computed (nameplate capacity times nominal voltage, the supplier's rated energy, or a measured value), and whether the figure is applied as a requirement or as a note. The clause must be read in the specification itself and the reading confirmed with the launch provider before the battery is declared compliant. *Status.* Taught as found; the battery stays as configured, and every budget in this volume keeps the configured 100 Wh. V1, *Assembly, Integration and Test*, carries the same conflict from the test side as V1-DR-20, where the acceptance requirement is a floor at the same value. Problem 8 asks what would change if the answer went against the pack.

---

## 7.2 Pack configuration

### 7.2.1 Series, parallel and the voltage window

The number of cells in series fixes the bus window of a battery-clamped bus (Chapter 8): eight NMC cells between 3.0 and 4.2 V give 24.0–33.6 V and a 28.8 V nominal (NUMBERS H7.1). The number of strings in parallel sets the capacity and the current per cell. A configuration is written $n$S-$m$P. EOSAT-1's 8S-1P gives the highest voltage and the fewest cells for its energy, and it puts every cell in the only current path.

Alternatives built from the same eight cells show the trade. A 4S-2P pack gives 12.0–16.8 V and two strings, so an open cell costs half the capacity instead of all of it, but the bus current doubles for the same power, and every load and converter designed for a 28 V-class bus would change. A 9S-1P pack, or 8S-1P plus a ninth cell switched in when a cell fails, keeps the voltage window but needs a cell bypass device. Problem 1 compares them.

### 7.2.2 Cell matching

Cells in series carry the same current, so any difference in capacity or self-discharge between them grows over many cycles into a difference in SoC. The weakest cell then reaches its lower limit first on discharge and its upper limit first on charge, and the usable capacity of the string becomes that of its weakest cell. Flight batteries are therefore built from cells screened and matched by capacity, impedance and self-discharge rate from a single manufacturing lot [McKissock2009; Ang2021]. The GomSpace cell datasheet cites lot acceptance tests to JSC 66548 for its cells [GS-cell]. Chapter 14 gives acceptance criteria.

### 7.2.3 A single cell failure: open, short, bypass

A cell fails electrically either open or short. An **open circuit**, from a CID that has tripped or a broken tab weld, interrupts its string. In a 1P battery the whole battery is lost; in an $m$P battery the capacity falls by $1/m$. An **internal short** collapses the cell's voltage and can heat it into thermal runaway; if the cell survives as a low-resistance short, the string continues at the voltage of one cell fewer. A **bypass device** across each cell (a diode, a shorting switch or a fuse-and-diode combination) turns an open cell into a short of controlled resistance, so that the string survives with one cell fewer. ECSS-E-ST-20C Rev.2 asks that the battery tolerate one cell failure and that the power budget close with one cell failed (§5.6.2e and §5.2.2.2e) [ECSS-E-ST-20].

**Worked example 7.2: one failed cell in EOSAT-1's 8S-1P pack.**

*Inputs.* Linear pack OCV 24.0–33.6 V, so 3.0–4.2 V per cell (eps.yaml); the datasheet-anchored cell curve of Chapter 6 as a second route; GomSpace recommended end-of-charge voltage 4.0 V per cell [GS-cell]; bus protection levels 28.4 V (under-voltage flag, load shed begins), 27.7 V (EPS safe mode), 26.1 V (AOCS safe), 25.9 V (cascade) (simulation.yaml `eps.bus_protection`); nominal eclipse DoD 13.34 %; simulator injection `bat_cell`, modelled as a fixed −3.7 V (eps_basic).

*Method.* For a shorted cell the pack becomes 7S with the same per-cell law; each protection level is converted into the SoC at which a 7S pack reaches it (`analysis/ch07_cell_failure.py`).

*Results.* With one cell shorted, the fully charged pack sits at 7 × 4.2 = 29.4 V, only 1.0 V above the under-voltage flag, and at 28.0 V if charged to the recommended 4.0 V per cell, which is below it (NUMBERS H7.2–H7.3). Table 7.2 gives the SoC at which each level is reached.

**Table 7.2** — EOSAT-1's protection levels as states of charge, healthy 8S pack and 7S pack with one cell shorted.

| Level | Voltage (V) | 8S, linear | 7S, linear | 7S, datasheet-anchored |
|---|---|---|---|---|
| Under-voltage flag | 28.4 | 45.8 % | 88.1 % | 86.0 % |
| EPS safe mode | 27.7 | 38.5 % | 79.8 % | 76.3 % |
| AOCS safe | 26.1 | 21.9 % | 60.7 % | 55.0 % |
| Cascade | 25.9 | 19.8 % | 58.3 % | 52.5 % |

*[Source: analysis/ch07_cell_failure.py]*

A nominal orbit removes 13.34 % in eclipse. Starting from full charge, the 7S pack ends the eclipse at 28.28 V on the linear curve (28.45 V on the anchored one), at or below the under-voltage flag; starting from the 90 % at which the simulator's charge taper begins, it ends at 27.44 V, below the EPS safe-mode level (Figure 7.2). With one shorted cell, EOSAT-1 would therefore shed its payload in every eclipse and drop into EPS safe mode in most of them, although the battery still holds seven eighths of its energy. An open cell is worse: the single string is broken and the battery delivers nothing, so the bus collapses at the first eclipse.

![Figure 7.2](figures/out/fig_s3_07_2_cell_failure.png)

**Figure 7.2** — Pack open-circuit voltage against SoC for EOSAT-1's healthy 8S pack and for the 7S pack left by one shorted cell, on the linear and datasheet-anchored curves, against the bus-protection ladder. The shaded band is the range a nominal orbit covers.

*[Source: analysis/out/ch07_cell_failure.json; simulation.yaml eps.bus_protection]*

*Check by a second route.* The simulator's own injection subtracts 3.7 V from the 8S voltage. At full charge it gives 29.9 V against 29.4 V for a true 7S pack; at 90 % SoC, 28.94 V against 28.56 V; at 50 %, 25.10 V against 25.20 V. The fixed offset is within 0.5 V of the true behaviour across the range and slightly optimistic near full charge, where the 7S pack's cells are at 4.2 V rather than the 3.7 V the offset implies. Both routes agree that the ladder trips in nominal operations.

**Design-review finding (S3-DR-01, open question 3).** EOSAT-1's protection ladder is fixed in volts for eight series cells, and its battery has no cell bypass. Together they make a single cell failure a mission-threatening event, against ECSS-E-ST-20C Rev.2's one-cell-failure tolerance. Three options remove the problem, at different costs.

1. **A cell-count-aware ladder** (software only). When the EPS detects a shorted cell, from a step of about one cell's voltage (3.6 V at mid charge) in the pack voltage at constant current, or from cell-level telemetry if the BMS provides it, it scales every level by 7/8: 24.85, 24.24, 22.84 and 22.66 V. The per-cell thresholds and the SoC rungs are then unchanged. This handles a shorted cell, but not an open one.
2. **A cell bypass device** (hardware). A bypass on each cell converts an open cell into a short, after which option 1 applies. It adds eight devices and their failure modes, and the BPX does not offer it as standard.
3. **A 4S-2P configuration** (architecture). Two parallel strings halve the loss from an open cell and leave the bus voltage unchanged by a shorted one in the other string, but they halve the bus voltage and change every user.

Option 1 is recommended for EOSAT-1 because it costs no mass and can be uploaded; option 2 is recommended for a successor. Chapter 11 develops the ladder and its detection logic, and the finding is carried there (Worked example 11.2).

---

## 7.3 Battery management

### 7.3.1 Monitoring

A battery management system (BMS) measures the pack voltage and current, at least one temperature, and preferably each cell's voltage. Pack voltage and current let the EPS estimate SoC by coulomb counting, corrected against the OCV after rests; cell voltages let it detect imbalance, a failing cell and the step of a cell short. EOSAT-1's housekeeping carries battery voltage, current, SoC, temperature and remaining capacity (manual 01_eps.md §4, parameters 0x0100–0x010A), but not cell voltages, so cell-level faults must be inferred from the pack.

### 7.3.2 Balancing

Balancing equalises cell SoC. Passive balancing bleeds charge from the highest cells through resistors near the top of charge; active balancing moves charge between cells with small converters. For a battery cycling at 13 % DoD with matched cells, the imbalance that accumulates per cycle is tiny, and passive balancing at a few tens of milliamps is enough. EOSAT-1's manual states that the BMS balances autonomously (manual 01_eps.md §7). The balancing current needed follows from the mismatch in self-discharge rate between cells: Problem 3 works it.

### 7.3.3 Protection functions and where they live

A Li-ion battery needs protection against over-charge (cell voltage above its limit), over-discharge (below its limit), over-current and short circuit, and charging outside its temperature window. These functions can sit in the cell (the CID and the vent), in the battery (a protection circuit board with a disconnect switch), in the EPS (the charge controller and the bus protection) or in software. The GomSpace BPX has no internal over-current protection [GS-BPX], so EOSAT-1's protection against a short on the battery side of the power distribution must sit in the EPS between the battery and the bus. Chapter 10 locates it and sizes its trip level against the BPX connector rating.

---

## 7.4 Safety

### 7.4.1 Hazards

A Li-ion battery stores its energy chemically and in a flammable electrolyte, and it can release that energy as heat and gas if a cell is overcharged, over-discharged and recharged, shorted internally or externally, crushed or overheated. The chain that matters most is **thermal runaway**: an internal reaction heats the cell faster than it can lose heat, the separator melts, the electrodes short, and the cell vents hot gas and may eject its contents. In a pack, one cell in runaway heats its neighbours and can propagate through the whole battery. Hazard analysis to ECSS-Q-ST-40 [ECSS-Q-ST-40] or the launch provider's equivalent identifies each cause, the controls against it, and how each control is verified.

### 7.4.2 JSC-20793

NASA's *Crewed Space Vehicle Battery Safety Requirements*, JSC-20793 Rev. D [JSC-20793D], apply to batteries flown on or near crewed vehicles, which includes CubeSats deployed from the International Space Station, and many launch providers use them as a reference for uncrewed rideshares. They require screened cells, protection against the hazards of §7.4.1, venting provisions, and an assessment of resistance to thermal-runaway propagation. The document sets a size above which that assessment is required: a battery of more than 80 Wh built from cells of more than 80 Wh/kg needs an evaluation of single-cell thermal runaway and its propagation [JSC-20793D, clause 5.1.5.1 `to be confirmed against Rev. D`]. EOSAT-1's pack is above both figures (100 Wh; 18650 cells of 12.6 Wh are well above 80 Wh/kg at a cell mass near 50 g `[ASSUMPTION: typical 18650 mass]`), so on a space station route it would need that evaluation, from the supplier's test evidence or from a test. The overview by Jeevarajan and Darcy traces the intent of the document [Jeevarajan2014]. NASA's work on high-power 18650 packs showed that cell spacing, conductive heat-spreading interstitials and venting paths that keep hot ejecta away from neighbouring cells can stop a single-cell runaway from propagating [Darcy2018].

### 7.4.3 CubeSat inhibits and remove-before-flight

The CubeSat Design Specification requires that the spacecraft be fully powered off during integration in the dispenser and launch. Deployment switches, held depressed by the dispenser rails, break the power path between the battery and every load, and a remove-before-flight (RBF) pin or switch provides the same isolation on the ground; the specification also requires that the battery be protected and that RF transmission be prevented by independent inhibits until after deployment [CDS14.1, §2.3]. NASA's launch services requirements for dispensers and CubeSats set similar inhibit and battery requirements for NASA-launched spacecraft [LSP-REQ-317]. Figure 7.3 shows the scheme of the series baseline, which V2, *Launch Interfaces and Procurement*, defines in its extension X2 and analyses in its Chapter 10: three separation switches actuated by the dispenser, SW-A and SW-B in series in the positive line and SW-C in the battery return, with the RBF pin in series with all three. The switchable lines stay off for 30 minutes after separation under the hardware timer, and the transmitter path is gated in addition by the on-board computer's timer, which is software and is not counted as an inhibit (manual 01_eps.md §2.5; V2 Chapter 10).

![Figure 7.3](figures/out/fig_s3_07_3_inhibits.png)

**Figure 7.3** — EOSAT-1's inhibit scheme from battery to loads, as the series baseline defines it: the remove-before-flight pin in series with three separation switches, SW-A and SW-B in the positive line and SW-C in the battery return, with the single return-to-chassis link on the load side of SW-C; the 30-minute separation timer on the switchable lines. Schematic.

*[Source: CDS14.1 §2.3; V2 extension X2 and Chapter 10; manual 01_eps.md §2.3 and §2.5]*

Where the two positive-line switches sit matters. If they isolate only the battery, light on the body-mounted cells can power the bus through the tracker with every switch open; V2 raises this as its finding V2-DR-12 and places SW-A and SW-B downstream of the point where battery and array meet, so that the three switches cut both sources. With that placement the arrays cannot charge the battery in the dispenser either. A battery stored in the dispenser for months therefore self-discharges without any top-up, which sets the state of charge at which it must be delivered (§7.6).

### 7.4.4 Thermal-runaway propagation

For an 18650 pack the propagation question is whether one cell driven into runaway, by a heater or a nail in a test, ignites the others. Small packs such as the BPX place cells close together for volume; propagation resistance then depends on the cell holder material, the spacing, and where the vents point. The test evidence for a commercial pack comes from the supplier, and the spacecraft team's job is to make sure that the battery's mounting and its surroundings do not defeat the design, for instance by blocking the vents or by placing a hot unit against the pack. NASA's design factors for safe high-power batteries list the measures that worked in its tests [Darcy2018].

### 7.4.5 High side against ground leg

An inhibit can open the positive lead of the battery (the high side) or its return (the ground leg). The CubeSat Design Specification asks for at least one deployment switch that disconnects the power system from its loads and says nothing about which lead [CDS14.1, §2.3]. The interface document of one International Space Station deployer asks for more: at least three independent inhibits driven by deployment switches, one of which must open the lead between battery negative and ground, with a software or electrical control not counted as an inhibit [NR-NRCSD-S0003, clauses 4.1.4 and 4.2.1 `to be confirmed against the current issue of the deployer's interface document`]. The reason for the ground-leg switch is fault tolerance. Two switches in the positive lead are both defeated by a single short from battery positive to a powered conductor downstream; a third switch in the return leaves the circuit open whatever happens on the positive side.

Bought power units and packs implement this in different ways, and their public documents show which `[values read by text extraction from the documents cited; to be confirmed against each vendor's current documents]`.

**Table 7.3** — How bought power units and battery packs place their inhibits, from public vendor documents.

| Product family | Inhibit arrangement as published |
|---|---|
| One 1U-to-3U power unit | Back-to-back transistor switches on the battery high side; an optional third deployment switch adds a low-side switch, and the high side can close only after the low side [ISIS-ICEPS2-DS; ISIS-ICEPS2-OS] |
| One 1U-to-3U power board | A kill-switch input, with an optional separate connector that breaks the battery ground [GS-P31U] |
| The pack EOSAT-1 carries, and its smaller relative | Pack ground made common with system ground through a "ground breaker" that is fitted last [GS-BPX-MAN] |
| One early 1.5U power unit | Pull pin and separation switch both on positive lines [CLYDE-EPS] |
| One kit structure | Mechanical switches that the user wires either to lift the ground or to interrupt the power [PUMPKIN-CSK] |

*[Source: vendor documents as cited]*

The ground-leg inhibit constrains the grounding plan of Chapter 10. The single link between the power return and the structure has to sit on the load side of that switch. If battery negative reached the structure by any other route, through the pack frame, a solar-panel return, a heater return or the shield of an umbilical, the route would bypass the switch and the inhibit would not be an inhibit. The pack frame is therefore bonded to the structure and isolated from battery negative, and the inhibit is verified by a resistance measurement as well as by a function test: with all inhibits open, battery negative to structure reads open circuit, above 1 MΩ as a working criterion `[project value, to be set in the grounding plan]`.

EOSAT-1's SW-C is a ground-leg inhibit of this kind, and its pack is delivered with the ground breaker that makes it possible. The three-inhibit rule with one in the ground leg is a requirement on the space station route and is good practice on any other; a team that designs to it from the start can accept a launch on either.

---

## 7.5 Thermal design of the battery

### 7.5.1 Heat balance

The battery is a small thermal mass coupled to the spacecraft structure. EOSAT-1's thermal network models it as one node of 540 J/K (0.5 kg of cells at 900 J/kg/K plus a 0.1 kg aluminium bracket) coupled with 0.25 W/K to the +Y wall and 0.05 W/K to the internal structure (tcs.yaml). The +Y wall faces away from the Sun all year at EOSAT-1's negative β, so it is the coldest wall, and the battery placed on it runs colder than the electronics. The node's heat balance is

$$C\,\frac{dT}{dt} = G_1\,(T_{+Y} - T) + G_2\,(T_{str} - T) + Q_{int} + Q_{htr}$$

with $C$ = 540 J/K, $G_1$ = 0.25 W/K, $G_2$ = 0.05 W/K, $Q_{int}$ the battery's own heat (Chapter 6) and $Q_{htr}$ the heater. The time constant is $C/(G_1 + G_2)$ = 30 min, a third of an orbit, so the battery follows the wall with a lag and a reduced swing.

### 7.5.2 Heater sizing and thermostat

A thermostat heater holds the battery inside its charge window. Its authority, the steady temperature rise it can produce over the sink with no other heat, is

$$\Delta T_{max} = \frac{P_{htr}}{G_1 + G_2}$$

EOSAT-1's configured heater of 8 W ON at 5 °C and OFF at 10 °C (tcs.yaml) gives 26.7 K. It can therefore hold the battery at its 5 °C ON point down to a sink temperature of −21.7 °C. The BPX's integral 6 W heater [GS-BPX] gives 20 K and holds 5 °C down to −15 °C. The configuration uses 8 W and the datasheet says 6 W (finding S3-DR-05); the difference matters only in a cold case colder than −15 °C.

**Worked example 7.3: battery heater duty.**

*Inputs.* Node and heater as above. Boundary temperatures (+Y wall and structure) and battery current, recorded tick by tick from a 12-orbit run of the production simulator in its nominal profile at end of life, on the worst-generation and longest-eclipse days (`sim/tools/power_budget.py`, read-only, through a subclass of the thermal model that logs its nodes). Internal heat $I^2R + (1-\eta_c)P_{charge}$ with $R$ = 0.05 Ω (configuration) and 0.32 Ω (EXT-S3-05). Cold case: both boundaries 10 K colder `[ASSUMPTION, pending the S2 cold case]`.

*Method.* The node equation is integrated with an explicit Euler step of 10 s and the thermostat logic (`analysis/ch07_heater.py`). The simulator's own battery temperature and heater state over the last two orbits are the check.

*Results.* On the worst-generation day, the +Y wall averages 4.4 °C and swings between −4.1 °C after eclipse and 9.6 °C in sunlight, and the structure averages 10.1 °C. The battery cycles between 5.0 °C and 10.1 °C. The book's lumped model runs the heater 6.8 % of the time over the last two orbits, 0.54 W orbit-average, and the simulator 7.0 %, 0.56 W; the r.m.s. difference between the two battery temperature traces over the 12 orbits is 0.57 K, most of it in the first orbit while both settle from different initial states (0.04 K on the longest-eclipse day). The simulator's 12-orbit line averages, 0.37 W and 0.46 W for the two days, are lower because they include the first orbits, when the battery starts warm at 10 °C. In the cold case the heater duty rises to 3.14 W orbit-average with the configuration's resistance and 2.98 W with EXT-S3-05's 0.32 Ω, whose larger internal heat saves 0.16 W; the battery still never falls below 4.9 °C, because the 8 W heater's authority is far larger than the 10 K shift.

![Figure 7.4](figures/out/fig_s3_07_4_heater.png)

**Figure 7.4** — Battery temperature over the last three orbits of a 12-orbit nominal run at the worst β and end of life: EOSAT-1's simulator thermal network, the lumped node of this chapter driven by the same boundaries, and the lumped node in a cold case with both boundaries 10 K colder. The +Y wall temperature is the main boundary.

*[Source: analysis/ch07_heater.py; tcs.yaml battery node and heater]*

*Sanity check.* In the cold case the orbit-average heater power can be estimated from a steady balance: the heater must replace $(G_1 + G_2)$ times the extra 10 K, 3.0 W, less what the battery already received in the nominal case. The integration gives 2.98–3.14 W, consistent with that estimate. The heater energy enters the budgets of Chapter 12 as an orbit-average term (0.37–0.64 W in the simulator's nominal and quiescent profiles, NUMBERS and `analysis/out/ch05_power_budget_all.json`) and as the full 8 W in the safe-mode eclipse case of Table 7.1.

---

## 7.6 From acceptance to launch: storage, charge state and logbook

A flight battery spends months on the ground, and much of its calendar ageing can happen there. NASA's guidelines and the Aerospace Corporation's standard recommend storing Li-ion cells and batteries cool and at a partial state of charge, recording every charge, discharge, test and storage period, and limiting the time at full charge [McKissock2009; Ang2021]. A practical sequence for EOSAT-1 has five stages.

1. **Acceptance.** On receipt, inspect the battery, measure open-circuit voltage, capacity at a reference rate and temperature, and DC resistance, and record them as the battery's baseline (Chapter 14 defines the criteria).
2. **Storage.** Store at about 40–60 % SoC in a cool, dry, monitored store, with the voltage checked at regular intervals. The pack's self-discharge is small, but the BMS draws a quiescent current that must be known.
3. **Integration.** Install the battery late, with the RBF pin fitted, and charge it only through the ground support equipment and only within its temperature window. Every charge and discharge enters the battery logbook, which travels with the spacecraft.
4. **Launch preparation.** Bring the battery to the SoC agreed with the launch provider before integration into the dispenser. EOSAT-1's simulator starts the mission at 90 % (simulation.yaml `initial.soc_pct`), which allows for the self-discharge and BMS drain during the weeks between final charge and separation, during which the deployment switches prevent any charging (§7.4.3).
5. **Shipping.** Batteries shipped separately follow the dangerous-goods rules for lithium batteries; the 100 Wh threshold noted in the CDS [CDS14.1, §2.1.5] affects how they may travel, and the pack's 100.8 Wh by nameplate arithmetic is on the wrong side of it unless the shipper accepts the supplier's rated 100 Wh (S3-DR-30; V2 owns the transport rules). The series notice in the front matter applies to this item and to the launch-safety requirements of §7.4.

The logbook is the evidence that the battery that flies is the battery that was accepted. It records, for each event, the date, operator, temperature, voltages, current, charge in or out and the equipment used, and it closes with the state of charge at dispenser integration, which is the initial condition of every LEOP power analysis.

---

## Summary

**Table 7.4** — Chapter 7 in brief.

| Topic | Main points |
|---|---|
| Sizing | Eclipse 13.34 Wh; cases: 38.1 Wh (35 % DoD), 77.0 Wh (cycle life), 96.3 Wh (cycle life with 20 % fade, governing), 32.5 Wh (safe eclipse, cold); 100 Wh fitted, 4 % margin |
| LEOP | Tumbling body generation 9.08 W BOL; deficit 2.42 W with detumble, 6.42 W with heater: 16.6 h or 6.2 h from 90 % to 50 % SoC; deploy the wings early |
| Configuration | 8S-1P: one open cell loses the battery; one shorted cell leaves 29.4 V at full charge, 1.0 V above the UV flag |
| Finding S3-DR-01 | With a shorted cell the ladder trips every eclipse; options: cell-count-aware ladder (recommended), cell bypass, 4S-2P |
| BMS | Pack voltage, current, temperature; no cell voltages on EOSAT-1; passive balancing suffices at 13 % DoD; BPX has no internal over-current protection |
| Safety | JSC-20793 (propagation evaluation above 80 Wh), CDS inhibits; series baseline of three separation switches with one in the battery return plus the RBF pin; chassis link on the load side of the return switch; propagation resistance by spacing, interstitials and venting |
| 100 Wh figure | Note in CDS Rev 14.1, requirement in the 6U specification as read; pack is 100.8 Wh by nameplate arithmetic (S3-DR-30); read the clause and confirm with the launch provider |
| Thermal | 540 J/K, 0.30 W/K, τ = 30 min; 8 W heater authority 26.7 K; duty 6.8 % (0.54 W) nominal, about 3 W in a −10 K cold case |
| Ground | Store cool and part-charged; keep a logbook; deliver at the agreed SoC (simulator: 90 %) |

---

## Problems

1. **4S-2P against 8S-1P.** For the same eight cells, compare the two configurations: bus window, nominal bus current at 22.9 W, capacity left after one open cell, and the consequence of one shorted cell. *Answer:* 4S-2P: 12.0–16.8 V, 1.59 A at the 14.4 V nominal, 50 Wh left after an open cell; a shorted cell puts a 3S string (12.6 V at full charge) in parallel with a 4S string (16.8 V), which drives a large circulating current unless each string has its own protection. 8S-1P: 24.0–33.6 V, 0.795 A, nothing left after an open cell, 29.4 V at full charge after a short.

2. **Cell bypass trade.** A bypass diode across each cell of the 8S pack has a forward drop of 0.7 V when conducting. If one cell opens, what bus voltage remains at full charge, and how much power does the diode dissipate at the nominal eclipse current? *Answer:* 7 × 4.2 − 0.7 = 28.7 V; 0.7 × 0.795 = 0.56 W.

3. **Balancing current.** Two cells in the pack differ in self-discharge by 0.5 % of capacity per month. Find the average balancing current needed to cancel the drift, and the bleed time per orbit at a 50 mA balancing current. *Answer:* 0.005 × 3.5 Ah / 730 h = 24 µA; 24 µA × 94.49 min / 50 mA = 2.7 s per orbit.

4. **Venting path.** A cell vents 2 L of gas at 1 atm and 300 K into the 1.5 L of free volume of a sealed 6U structure. Estimate the pressure rise if the gas stays at 300 K, and state the design conclusion. *Answer:* about 1.3 atm (2/1.5); the structure needs vent paths away from the other units, or the gas must be allowed to escape through the CubeSat's own venting.

5. **Heater with lower coupling.** If the battery's coupling to the +Y wall is 30 % lower than configured (0.175 W/K), find the new heater authority and the lowest sink temperature at which the 8 W heater holds 5 °C. *Answer:* 8/(0.175 + 0.05) = 35.6 K; −30.6 °C.

6. **Storage on the shelf.** The battery is stored for six months at 50 % SoC with a self-discharge of 2 % per month and a BMS quiescent drain of 50 µA. Find the SoC at the end of storage. *Answer:* self-discharge 12 points; BMS 50 µA × 4380 h = 0.22 Ah = 6.3 % of 3.5 Ah; about 31.7 %.

7. **Inhibits for a propulsive CubeSat.** EOSAT-1's propulsion line feeds an iodine thruster: a 20 W reservoir heater, a power-processing unit and the neutraliser and grid supplies, up to 82 W (prop.yaml, simulation.yaml). Using the logic of §7.4.3, list the inhibits you would place between the battery and an inadvertent thruster firing on the launcher, and justify the count. *Answer:* the RBF pin and the three separation switches on the power path (two in the positive line, one in the return), plus at least one arm inhibit in the power-processing unit that only the flight software can close after separation (the two-step arm of prop.yaml). There is no pressure vessel or valve, and the iodine cannot flow until the reservoir is above 80 °C, so a firing needs both the heater and the high-voltage supplies; the same three-inhibit logic the CDS applies to RF transmission still gives at least three independent inhibits between the battery and the thruster's supplies, subject to the launch provider's safety rules.

8. **Does the 100 Wh figure matter?** EOSAT-1's battery is at the 100 Wh figure of the CubeSat specifications by its product name and 0.8 Wh above it by nameplate arithmetic (S3-DR-30). (a) Compute the nameplate energy from the cell data. (b) If the cycle-life case of Table 7.1 had required 110 Wh, list two consequences beyond mass. *Answer:* (a) 8 × 3.5 Ah × 3.6 V = 100.8 Wh. (b) Shipping as a larger lithium battery under stricter transport rules, and a launch provider safety review that may ask for more evidence; a 9S-1P or larger pack would also change the bus window.

---

## References

- [ECSS-E-ST-20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, ESA-ESTEC, 8 April 2022. https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/
- [ECSS-Q-ST-40] ECSS, *Space product assurance — Safety*, ECSS-Q-ST-40C Rev.1, 15 February 2017. https://ecss.nl/list-of-published-ecss-standards-long/
- [JSC-20793D] Russell, S. (NASA JSC), *Crewed Space Vehicle Battery Safety Requirements*, JSC-20793 Revision D, NASA Johnson Space Center, March 2017. https://ntrs.nasa.gov/citations/20170009182
- [Jeevarajan2014] Jeevarajan, J. A. & Darcy, E. C., *Crewed Space Vehicle Battery Safety Requirements* (JSC-20793 Rev. C overview), NASA JSC, 2014. https://ntrs.nasa.gov/citations/20160003504
- [Darcy2018] Darcy, E., Darst, J., Walker, W., Finegan, D. et al., *Driving Design Factors for Safe, High Power Batteries for Space Applications*, NASA JSC, 2018. https://ntrs.nasa.gov/citations/20180004170
- [McKissock2009] McKissock, B., Loyselle, P. & Vogel, E., *Guidelines on Lithium-ion Battery Use in Space Applications*, NASA/TM-2009-215751, May 2009. https://ntrs.nasa.gov/citations/20090023862
- [Ang2021] Ang, V. J. & Zimmerman, A. H., *Lithium-ion Battery Standard for Spacecraft Applications*, Aerospace Report TR-RS-2021-00017, The Aerospace Corporation, 28 February 2021. https://aerospace.org/sites/default/files/2025-04/TR-RS-2021-00017%20-%20Lithium-ion%20Battery%20Standard%20for%20Spacecraft%20Applications.pdf
- [CDS-6U] The CubeSat Program, Cal Poly SLO, *6U CubeSat Design Specification*, Rev. 1.0, CP-6UCDS-1.0, 7 June 2018. https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/6U_CDS_2018-06-07_rev_1.0.pdf
- [NR-NRCSD-S0003] Nanoracks, *NanoRacks CubeSat Deployer (NRCSD) Interface Definition Document*, NR-NRCSD-S0003, initial release, 29 May 2018. https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/Nanoracks-CubeSat-Deployer-NRCSD-IDD.pdf
- [ISIS-ICEPS2-DS] ISISPACE, *ICEPS2 Datasheet*, ISIS-ICEPS2-DSH-0001, 01_02. [ISIS-ICEPS2-OS] ISISPACE, *ICEPS2 Option Sheet*, 03_00.
- [GS-P31U] GomSpace NanoPower P31u, connector description as reproduced in a third-party hardware note. [GS-BPX-MAN] GomSpace A/S, NanoPower BPX manual.
- [CLYDE-EPS] Clyde Space, *1.5U EPS User Manual*, 2012. [PUMPKIN-CSK] Pumpkin Inc., *CubeSat Kit User Manual*.
- [V2] Newland, F., *Launch Interfaces and Procurement*, open space book series V2, Chapter 10 and extension X2.
- [CDS14.1] The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, 9 February 2022. https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf
- [LSP-REQ-317] NASA Launch Services Program, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 30 January 2014. https://explorers.larc.nasa.gov/APMIDEX2016/MO/pdf_files/11_LSP-REQ-317_Rev_B_final.pdf
- [GS-BPX] GomSpace A/S, *NanoPower BPX 100 Wh Datasheet*, DS 1076870, rev. 1.1.0, 21 April 2026. https://gomspace.com/wp-content/uploads/2025/09/gs-ds-nanopower-BPX-100-Wh-1076870-1.1.0.pdf
- [GS-cell] GomSpace A/S, *NanoPower Battery 3500 mAh Datasheet*, DS 1076871, rev. 1.0.0, 16 January 2026. https://gomspace.com/wp-content/uploads/2026/01/gs-ds-nanopower-battery-3500m-Ah-DS-1076871-1-1.0-1.pdf
- [D1] Newland, F., *Concurrent Spacecraft Design*, open space book series D1, CC BY 4.0, §9.3.
- [O1] Newland, F., *Spacecraft Mission Operations*, open space book series O1, CC BY 4.0, Chapter 14 (LEOP abort rules).
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/eps.yaml`, `tcs.yaml`, `aocs.yaml`, `simulation.yaml`, `manual/01_eps.md`.
