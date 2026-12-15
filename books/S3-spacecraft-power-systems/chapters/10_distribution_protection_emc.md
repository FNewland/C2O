# Chapter 10 — Power distribution, protection, grounding and EMC

> **Recommended background.** Chapter 9 (converters and the bus impedance), Chapter 7 (battery safety and inhibits). ECSS-E-ST-20C Rev.2 §5.8 on distribution and protection [ECSS-E-ST-20], ECSS-E-ST-20-20C on the power-supply interface [ECSS-E-ST-20-20], ECSS-E-ST-20-07C Rev.2 on electromagnetic compatibility [ECSS-E-ST-20-07], and the derating standard ECSS-Q-ST-30-11C Rev.2 [ECSS-Q-ST-30-11].

The power that Chapter 9 conditioned onto the bus has to reach nine loads through switches, protection devices, wires and connectors, and return to the source without upsetting anything on its way. This chapter designs that path for EOSAT-1. It starts with the architecture of a power distribution unit (switched and unswitched lines, redundancy), sets and coordinates over-current protection, sizes the harness, chooses a grounding and bonding scheme, and closes with the electromagnetic side effects of the power system: conducted emission from converters and the magnetic moment of current loops. The worked examples check EOSAT-1's configuration, and two of them end in design-review findings: the configured trip levels do not follow the rule their own comment states, and nothing protects the bus from a fault upstream of the line switches. Two further sections deal with hardware that is bought: the current a board-stack connector carries, and the grounding of boards whose mounting holes the vendor has already tied, or not tied, to the power return.

## Learning objectives

By the end of this chapter you will be able to:

1. Design a power distribution unit with switched and unswitched lines, solid-state switches, latching current limiters and fuses, and explain the role of each.
2. Set over-current trip levels from worst-case load currents and coordinate them so that a load fault does not propagate to the bus.
3. Size harness conductors and connector contacts with derating, and compute voltage drop and power loss line by line.
4. Choose a grounding and bonding scheme for the power return and explain its consequences for EMC.
5. Apply conducted-emission and susceptibility thinking to converters and loads, and estimate the magnetic moment of EPS current loops.

---

## 10.1 Distribution architecture

A power distribution unit (PDU; EOSAT-1's configuration calls it the power distribution module, PDM) takes the bus and divides it into protected outlets. Each outlet, or line, serves one load or one group of loads, and each carries a switch, a protection function and a current measurement. The design questions are which loads may never be switched off, how many lines there should be, and how redundancy is provided.

### 10.1.1 Unswitched lifelines

Some loads must be powered whenever the bus exists. The receiver must be, or the spacecraft cannot be commanded. The computer that runs the fault management usually is, or no autonomous recovery is possible. These lines are called unswitched, or lifelines, though they are rarely unprotected: a short in a receiver would otherwise pull down the whole bus. The protection on a lifeline is therefore a current limiter that limits and retries, because a limiter that tripped off and waited for a command might wait for a command nobody can send.

EOSAT-1 has two unswitched lines: line 0 to the on-board computer and PDU housekeeping (6 W) and line 1 to the S-band receiver and UHF beacon receiver (1.5 W) (eps.yaml `power_lines`; manual 01_eps.md §2.3). They power up automatically after separation, and their status is reported together as `pdm_unsw_status` (0x012A).

### 10.1.2 Switched lines

Every other load sits on a line that the computer can switch, so that it can be powered in sequence, shed when energy runs short, and isolated after a fault. EOSAT-1 has seven switched lines: transmitter, payload, FPA cooler, battery heater, computer heater, the whole AOCS suite, and propulsion. All of them come up off at power-up; LEOP-007 switches them on in dependency order (O1, ch. 14). The configuration deliberately groups the AOCS suite on one line, with the comment that the magnetorquers and all AOCS sensors hang off it (fault_propagation.yaml); this keeps the line count small but means that a fault anywhere in the AOCS removes every attitude sensor and actuator together. Chapter 11 returns to this in the FMECA.

Grouping is a trade. More lines give finer isolation and finer load shedding, at the cost of switches, telemetry channels, harness and PDU board area. A reasonable starting rule, used in this chapter, is one line per unit that can fail short, plus one per independently sheddable function. EOSAT-1's nine lines meet it except for the AOCS grouping.

### 10.1.3 Redundant distribution paths

The PDU itself can fail. EOSAT-1 carries a cold-redundant second path, PDM-B, with the same line topology, normally unpowered and enabled by ground command when PDM-A develops a fault (manual §2.3). Cold redundancy needs two things the designer must check. First, the switchover must not drop the lifelines for longer than the computer can ride through on its input capacitance; problem 10.8 shows that the bus capacitance alone carries the nominal load for only a fraction of a millisecond per volt of droop, so the switchover must be make-before-break on the lifelines or the computer must tolerate a reset (finding S3-DR-14). Second, a failure that shorts PDM-A's input must not also disable PDM-B; the two paths need separate protection at the bus.

---

## 10.2 Protection devices

Protection exists so that a fault in one load stays in that load. The protection device on each line must disconnect the fault fast enough that the bus voltage does not fall to the under-voltage level of Chapter 11 and the other loads do not reset; it must not disconnect a healthy load during its normal transients; and its own failure must not create a new single-point failure.

### 10.2.1 Fuses

A fuse melts when the energy dissipated in its element, roughly proportional to $\int i^2\,dt$, exceeds its melting $I^2t$. Fuses are simple, light and have no standby consumption. They are also irreversible and slow at small overloads: a fuse rated at 2 A may carry 3 A for many seconds. Space fuses are derated, so that a fuse carries its maximum normal current at a stated fraction of its rating (this chapter uses 0.75 `[ASSUMPTION: confirm the fuse row of ECSS-Q-ST-30-11]`), and in critical positions two fuses are placed in parallel so that one open fuse does not open the line. Fuses suit lines whose loads are simple and whose failure is acceptable, such as heater lines, and positions where no electronics can be trusted, such as directly at the battery terminal (§10.2.5).

### 10.2.2 Latching current limiters

A latching current limiter (LCL) is a solid-state switch, usually a MOSFET, with a current sense and a control loop. When the line current exceeds the trip level, the LCL limits the current to that level for a set time; if the overload persists past the trip time it switches off and latches off until commanded. The limiting phase lets the LCL ride through inrush and short transients without tripping, and it holds the bus up during a short in the load, because the LCL never lets more than the limit current flow. The cost is dissipation: during limiting the MOSFET carries the limit current with most of the bus voltage across it, $P = I_{lim}\,(V_{bus} - V_{load})$, which sets the maximum trip time a small device can survive. A retriggerable current limiter (RLCL) on a lifeline tries again after a delay instead of latching, so that a transient fault does not permanently remove the receiver.

ECSS-E-ST-20-20 sets the interface requirements between a power supply and its users, including the protection behaviour the user must tolerate and the inrush the user may draw [ECSS-E-ST-20-20]. EOSAT-1's configuration models an LCL on every line: trip time 50 ms, trip levels in `simulation.yaml eps.overcurrent.thresholds_a`, a trip setting bit `i` of `oc_trip_flags` (0x010D), and the line staying off until `reset_oc_flag` is commanded (eps_basic). The simulator evaluates the current as line power divided by the bus voltage at a 1 Hz tick, so it represents the trip as immediate and cannot represent transients shorter than a second.

### 10.2.3 Trip levels and coordination

A trip level is bounded from below and from above. The lower bound is the highest current the load draws in normal service, at the lowest bus voltage, because a constant-power load draws $I = P/V$. The upper bound is the current the line's switch, wire and connector can carry for the trip time without damage, and the current the bus can supply without its voltage collapsing for the other users. Between the two, the trip should sit close enough to the normal current that a partial fault (a unit drawing three times its normal power, say) is caught, and far enough above it that inrush and normal transients pass. EOSAT-1's own configuration states a rule of 150 % of nominal (eps_basic comment), and this chapter adopts 1.5 times the worst-case current at the minimum bus; values below about 1.3 leave little room for current spikes the average power does not show, such as a reaction wheel's acceleration current, and values above about 4 allow a faulty unit to draw several times its power indefinitely.

Coordination means that each protection level acts before the level upstream of it. A load fault must trip that load's LCL before it trips anything that feeds several loads. On a battery-clamped bus the upstream levels are a main-bus limiter (if fitted) and the battery's own protection (§10.2.5). The main-bus limiter must therefore sit above the sum of the worst-case line currents, so that it never trips in normal service, and below the current that the battery connector and harness can carry.

### 10.2.4 Inrush

A unit with an input capacitance $C_{in}$ connected to the bus through a switch draws a current that, without a limit, is set only by the resistance of the path:

$$i_{peak} \approx \frac{V_{bus}}{R_{path}}$$

which for 33.4 V across 50 mΩ is 668 A (problem 10.2). An LCL limits the current to its trip level and charges the capacitance at constant current, taking

$$t_{inrush} = \frac{C_{in} V_{bus}}{I_{lim} - I_{load}}$$

If $t_{inrush}$ is shorter than the trip time, the line comes up; if longer, the LCL trips during switch-on and the line never comes up. Units should therefore declare their input capacitance and inrush profile in their interface control document, and the PDU designer checks each against the trip time.

### 10.2.5 Worked example 10.1: EOSAT-1's trip levels

**Inputs.** Trip levels and the 50 ms trip time from `simulation.yaml eps.overcurrent`. Worst-case line powers from eps.yaml (computer 6 W, receiver 1.5 W, transmitter 11 W at the HIGH tier, payload 5.5 W imaging, cooler 15 W), simulation.yaml (heaters 8 and 4 W), aocs.yaml (largest mode power 15 W, FINE_POINT) and simulation.yaml `eps.line_power_w.prop` (82 W for the iodine thruster line: 60 W firing, 20 W reservoir heater, 2 W power-unit standby; the former module's line was 14 W). Minimum bus 24.0 V and maximum 33.4 V. Unit input capacitances for the inrush check `[ASSUMPTION, typical COTS CubeSat units]`: computer 100 µF, receiver 22 µF, transmitter 100 µF, payload 47 µF, cooler 220 µF, AOCS 220 µF, propulsion 47 µF, heaters resistive.

**Method.** For each line compute the worst-case current at 24.0 V, the ratio of the trip level to it, the power a faulty load could draw at 33.4 V before the trip acts, and the inrush time at the trip level. Compare the configured trips with the rule in their own comment, "150 % of nominal at 28 V" (eps_basic `OC_THRESHOLDS`), and propose revised levels $I_{trip} = 1.5\,P_{max}/24.0$ V, rounded up to 0.05 A with a floor of 0.10 A.

**Results.**

**Table 10.1** — EOSAT-1 over-current trip levels against worst-case line currents (`analysis/ch10_trip_levels.py`).

| Line | $P_{max}$ (W) | $I_{max}$ at 24 V (A) | Trip (A) | Trip / $I_{max}$ | Fault power before trip at 33.4 V (W) | Proposed trip (A) | Fault power, proposed (W) | Inrush at configured trip (ms) |
|---|---|---|---|---|---|---|---|---|
| 0 obc (unswitched) | 6.0 | 0.250 | 2.00 | 8.00 | 66.8 | 0.40 | 13.4 | 1.67 |
| 1 ttc_rx (unswitched) | 1.5 | 0.062 | 0.30 | 4.80 | 10.0 | 0.10 | 3.3 | 2.45 |
| 2 ttc_tx | 11.0 | 0.458 | 1.00 | 2.18 | 33.4 | 0.70 | 23.4 | 3.34 |
| 3 payload | 5.5 | 0.229 | 2.50 | 10.91 | 83.5 | 0.35 | 11.7 | 0.63 |
| 4 fpa_cooler | 15.0 | 0.625 | 1.00 | 1.60 | 33.4 | 0.95 | 31.7 | 7.35 |
| 5 htr_bat | 8.0 | 0.333 | 0.50 | 1.50 | 16.7 | 0.50 | 16.7 | — |
| 6 htr_obc | 4.0 | 0.167 | 0.30 | 1.80 | 10.0 | 0.25 | 8.3 | — |
| 7 aocs_wheels | 15.0 | 0.625 | 0.80 | 1.28 | 26.7 | 0.95 | 31.7 | 9.19 |
| 8 prop | 82.0 | 3.417 | 4.00 | 1.17 | 133.6 | 5.15 | 172.0 | 0.39 |

*[Source: simulation.yaml eps.overcurrent and eps.line_power_w (prop 82 W since the iodine baseline of 4 December 2026; the former module's line was 14 W with a 0.80 A trip); eps.yaml; aocs.yaml control.modes; prop.yaml; unit capacitances assumed]*

Every trip exceeds the worst-case average current, so no line trips in normal service, and the simulator's worst profile, which holds the AOCS in FINE_POINT and the cooler on for whole orbits, shows no over-current event (power_budget.py, `worst`). The table nevertheless shows a design-review finding with two halves (S3-DR-12).

- **Four trips are far looser than their rule.** The computer (8.0 times its worst-case current), payload (10.9), receiver (4.8) and transmitter (2.2) trips sit well above 1.5. A payload short that draws 2.4 A, 80 W at the top of the bus, would not trip its line; it would take the bus to the under-voltage flag in 46 minutes (WE10.3) and walk it down the protection ladder of Chapter 11, shedding the healthy loads one by one while the faulty one stays on. The comment's own rule, 150 % of nominal at 28 V, gives 0.13 A for the payload at standby power, and the configured 2.5 A is 19.4 times that.
- **Two trips are tight.** The AOCS line trips at 1.28 times its FINE_POINT average and the propulsion line at 1.17 times the iodine thruster's 82 W line (60 W firing, 20 W reservoir heater, 2 W power-unit standby), below the 1.5 rule; the former module's 14 W line tripped at 1.37 times its load. Mode powers are orbit or mode averages. A reaction wheel accelerating at full torque, or the thruster's ignition transient, can exceed the average for tens of milliseconds, which is longer than the trip time. The simulator, sampling once a second, cannot show this; a hardware LCL would.

The proposed column applies a single rule to every line and shrinks the fault power a faulty payload can draw from 83.5 W to 11.7 W, while giving the AOCS and propulsion lines 0.95 and 5.15 A. The inrush check passes for every line at the configured levels (the longest is 9.19 ms on the AOCS line against 50 ms) and at the proposed levels (7.73 ms). The proposed trips for the AOCS and propulsion lines should be confirmed against the wheel and thruster current profiles from S4 and S5, which are the documents that own those transients.

Table 10.1 treats every line as a load that accepts the bus. Two of the units behind it state an input range that ends at 28 V, the iodine thruster on line 8 and the S-band transceiver on line 2, and the bus is above 28 V for every state of charge above 41.7 %. Chapter 8 §8.4.4 works the check and raises findings S3-DR-28 and S3-DR-29; the trip levels and currents of this chapter are computed for the lines as configured and do not depend on how those findings are ruled.

**Sanity check.** The sum of the worst-case line powers is 148.0 W, 6.17 A at 24.0 V; the sum of the configured trips is 12.40 A. With the former 14 W propulsion line the sums were 80.0 W and 3.33 A, and a main-bus limiter had a window between about 3.3 A and the 6 A battery pin rating (problem 10.4). With the 82 W iodine line the worst-case sum is above the pin rating, so that window has closed unless the operations rules keep the thruster from firing while the cooler, transmitter and wheels are all at their maxima (finding S3-DR-27). The inrush times follow $C V/I$: 220 µF × 33.4 V / 0.8 A = 9.19 ms for the AOCS line.

---

## 10.3 Harness

### 10.3.1 Conductor sizing and derating

The harness carries current from the PDU to the units and back. A conductor's resistance per metre follows from its cross-section and the resistivity of copper. For American wire gauge (AWG) $n$ the diameter is

$$d_n = 0.127\,\mathrm{mm} \times 92^{(36-n)/39}$$

and with the annealed-copper resistivity $\rho_{20}$ = 1.7241 × 10⁻⁸ Ω m and a temperature coefficient of 0.00393 /K,

$$R' = \frac{\rho_{20}\,[1 + 0.00393\,(T - 20)]}{\pi d_n^2/4}$$

This gives 212.9, 133.9, 84.2 and 53.0 mΩ/m for AWG 28, 26, 24 and 22 at 20 °C, and 246.4, 155.0, 97.5 and 61.3 mΩ/m at a 60 °C hot-case harness temperature `[ASSUMPTION]` (`analysis/ch10_harness.py`). Stranding and plating add a few per cent.

A wire in vacuum cools only by conduction along itself and by radiation, so the current it may carry is lower than in air, and lower again in a bundle. ECSS-Q-ST-30-11 gives the derated current for each gauge and bundle size [ECSS-Q-ST-30-11]; the designer reads the value from its table and applies it to the worst-case current of each line. On EOSAT-1 eight of the nine line currents are below 0.65 A (Table 10.1), so the derated ampacity will not set the gauge for those lines at AWG 26 or larger; their gauge is set by voltage drop, by mechanical strength during integration, and by the connector contact size. The propulsion line is the exception. Its 3.417 A must be compared with the derated value of the standard for the gauge and bundle chosen `[to be confirmed against ECSS-Q-ST-30-11C Rev.2, wire derating table]`, and §10.3.2 shows that voltage drop already forces it to three paralleled pairs, 1.14 A in each.

### 10.3.2 Voltage drop and power loss

Each line has a dedicated return to the PDU (§10.4), so the round-trip length is twice the one-way length. The drop allocation is a project choice; this chapter allocates 1 % of the minimum bus, 0.24 V, round trip `[ASSUMPTION: ECSS-E-ST-20-20 leaves the allocation to the interface specification]`.

**Worked example 10.2: harness drop and loss.** One-way lengths `[ASSUMPTION]`: computer 0.15 m, receiver and transmitter 0.25 m, payload and cooler 0.35 m, battery heater 0.20 m, computer heater 0.15 m, AOCS 0.30 m, propulsion 0.40 m. Currents at 24.0 V and worst-case power. Results at 60 °C:

**Table 10.2** — Round-trip voltage drop per line at worst-case current, 60 °C harness (`analysis/ch10_harness.py`).

| Line | Length (m) | Current (A) | Drop AWG 28 (mV) | Drop AWG 26 (mV) | Drop AWG 24 (mV) | Loss AWG 26 (mW) |
|---|---|---|---|---|---|---|
| obc | 0.15 | 0.250 | 18.5 | 11.6 | 7.3 | 2.91 |
| ttc_rx | 0.25 | 0.062 | 7.7 | 4.8 | 3.0 | 0.30 |
| ttc_tx | 0.25 | 0.458 | 56.5 | 35.5 | 22.3 | 16.28 |
| payload | 0.35 | 0.229 | 39.5 | 24.9 | 15.6 | 5.70 |
| fpa_cooler | 0.35 | 0.625 | 107.8 | 67.8 | 42.6 | 42.37 |
| htr_bat | 0.20 | 0.333 | 32.9 | 20.7 | 13.0 | 6.89 |
| htr_obc | 0.15 | 0.167 | 12.3 | 7.7 | 4.9 | 1.29 |
| aocs_wheels | 0.30 | 0.625 | 92.4 | 58.1 | 36.5 | 36.32 |
| prop | 0.40 | 3.417 | 673.5 | 423.5 | 266.4 | 1447.10 |

Every line except propulsion meets the 240 mV allocation even in AWG 28. The iodine thruster's 82 W line, at 3.417 A, drops 266.4 mV round trip even in AWG 24, so a single pair cannot meet the allocation; three paralleled AWG 24 pairs drop 266.4 / 3 = 88.8 mV, which is the arrangement the design note proposes (finding S3-DR-27). The former 14 W line used 115.0 mV in AWG 28. With every line at its worst-case current simultaneously, the total distribution loss is 1.559 W in AWG 26 and 2.479 W in AWG 28, of which the propulsion line is 1.447 W in AWG 26; without it the loss would be 0.11 W, under 0.3 % of the remaining 66 W. At the nominal orbit-average load (0.80 A total) the loss is a few milliwatts. Distribution harness loss is negligible in EOSAT-1's budget except on the propulsion line while it fires, where about 1.4 W in AWG 26 (0.30 W in three paralleled AWG 24 pairs: 88.8 mV × 3.417 A) is a term the configuration does not yet carry.

**The array side.** The configuration does carry an array-side harness efficiency of 0.95 (eps.yaml `harness_efficiency`), inside $K$. A bottom-up estimate for one −Y wing string at the hot EOL MPP (0.423 A at 37.31 V, 15.79 W): AWG 26 harness 0.6 m each way, 33.3 mW; a 0.45 V Schottky blocking diode `[ASSUMPTION]`, 190.4 mW; four connector contacts at 5 mΩ `[ASSUMPTION]`, 3.6 mW; the SADA's slip-ring or twist-capsule circuit at 0.10 Ω round trip shared by the wing's two strings `[ASSUMPTION]`, 35.8 mW per string. The total is 1.67 %, an efficiency of 0.9833 against the configured 0.95. The blocking diode dominates. The configured value is therefore conservative by about 3.5 % of generation; it is a reasonable allowance at concept stage and should be replaced by the measured string-to-converter resistance and diode drop once the hardware exists (Chapter 14).

### 10.3.3 Connectors

Connector contacts carry a derated current that depends on the contact size and the number of contacts in the connector body [ECSS-Q-ST-30-11]. Power and return should use more than one contact each where the current approaches the derated value, so that one failed contact does not open the line; supply and return contacts are placed adjacent to keep the current loop small (§10.5.3). The battery connector deserves particular care, because the battery has no fuse of its own (§10.3.4). The BPX datasheet states that its power pins are rated at 6 A after derating to ECSS-Q-ST-30-11 [GS-BPX].

A spacecraft built from bought boards distributes much of its power through the board-stack connector, and the same rule applies there with smaller numbers. The standard for CubeSat interfaces gives each common rail two pins of the 104-pin connector pair [ISO17981, clause 5.1.2, read in the free preview]. The connector maker's test report for the usual socket and header pair gives 6.3 A per contact with two contacts powered, 4.4 A with four, 3.9 A with six, 3.6 A with eight and 2.3 A with all 100 powered, each for a 30 °C rise in room air after a 20 % derating [SAMTEC-TC0838]. Vendor documents are more cautious: one kit manual gives 3 A per bus pin, to be derated for temperature and pin count, and one test-dock datasheet gives an absolute maximum of 2.0 A per pin with 1 A recommended per power channel [PUMPKIN-CSK; GS-TESTDOCK]. Two pins at 2 to 3 A make a rail good for 4 to 6 A at most on the bench. No vacuum derating figure for this connector was found, and without convection the allowable current is lower, so a stack rail that carries more than about 1 A per pin needs either more pins assigned to it by the vendor's option sheet or a wired connection that bypasses the stack `[to be confirmed against the connector maker's vacuum data or a thermal test]`. EOSAT-1's 3.417 A propulsion line could not run through one two-pin stack rail on these figures, which is one more reason it is a dedicated harness.

### 10.3.4 Worked example 10.3: battery-side faults

A PDU's line LCLs protect what is downstream of them. A short on the bus bar, in the PDU input, in an MPPT output stage, or in the harness of an unswitched line is fed directly by the battery. The GomSpace BPX carries no internal over-current protection [GS-BPX], so the question is where EOSAT-1's protection against such a fault sits.

**Inputs.** Battery OCV 33.6 V at full charge and 24.0 V empty (eps.yaml); battery resistance 0.32 Ω `[EXTENSION EXT-S3-05]` or 0.05 Ω (config); battery-to-bus harness 30 mΩ `[ASSUMPTION]`. The simulator's `bus_short` failure, which adds an 80 W load (eps_basic). Nominal load 22.9 W and EOL orbit-average generation 45.7 W at the worst β [NUMBERS H3.2, H4.3]. Maximum normal discharge current from Table 10.1, for the current 82 W propulsion line and, labelled as such, for the former module's 14 W line; maximum charge current 3.4 A `[EXTENSION EXT-S3-04]`.

**Results** (`analysis/ch10_battery_fault.py`).

- **Hard short at the bus.** The fault current is $V_{oc}/(R_{bat} + R_h)$: 96.0 A at full charge with $R_0$ = 0.32 Ω, and 420 A with the configuration's 0.05 Ω. Nearly 3 kW would be dissipated inside the battery in the first case. Nothing in the configured design interrupts this current.
- **Soft short.** The 80 W injection draws, with the nominal load, 3.08 to 4.29 A from 33.4 down to 24.0 V, inside the 6 A pin rating and below any fuse that would survive normal service. The orbit-average balance is −57.2 W. From 90 % state of charge the bus reaches the under-voltage flag in 0.77 h (46 minutes), and after every switchable line has been shed the battery is empty about 1.0 h later. Load shedding cannot clear a fault that is not on a switchable line.
- **Fuse sizing, former module.** With the former 14 W propulsion line the largest normal battery current was the larger of the 3.33 A discharge (every line at worst case at 24.0 V, 80.0 W) and the 3.4 A charge limit. With a 0.75 derating the fuse rating had to be at least 4.53 A; a 5 A fuse was the next standard value, below the 6 A pin rating, and the hard-short current was 19.2 times that rating. The sizing closed.
- **Fuse sizing, 82 W iodine line.** The worst-case discharge is now 6.17 A (148.0 W at 24.0 V). The derated rating must be at least 6.17 / 0.75 = 8.22 A, and the next standard value is 10 A, which is above the 6 A rating of the pins the fuse is there to protect. A 5 A fuse carries 3.75 A after derating, 90 W at 24.0 V; the thruster line alone takes 3.417 A, which leaves 8 W for the other eight lines, whose worst cases add up to 66 W. The pins themselves carry 144 W at 24.0 V, 62 W beside a firing thruster. No fuse value both carries the configured worst case with the 0.75 derating and stays within the pin rating. The sizing can close again by a ruling on finding S3-DR-27: a flight rule that holds the other lines to 62 W or less while the thruster fires, a battery connection with more or larger contacts, or a thruster line that is not billed at its full 82 W at the minimum bus. Until one of them is chosen the fuse value is open. Whatever value is chosen, a hard short is many times the rating (9.6 times for a 10 A fuse), so a fast fuse clears it quickly; the designer confirms the clearing time from the fuse's $I^2t$ curve and checks that the battery's cell protective devices do not act first.

**Finding S3-DR-13.** EOSAT-1 needs protection at the battery terminal: a fuse, or two in parallel for redundancy, in the battery positive lead. Its rating was 5 A for the former module and is open for the iodine line until S3-DR-27 is ruled. That handles the hard short. The soft short, which the fuse cannot see, needs a detection function: the difference between the battery discharge current and the sum of the line currents is the current going nowhere it should. An "unaccounted current" monitor in the fault management, with a threshold above the measurement uncertainty of the current sensors, would detect an 80 W fault within seconds. A main-bus limiter between the battery and the PDU input would let the spacecraft disconnect the bus from the battery while keeping the arrays powering the lifelines in sunlight. For the former module its setting had a window between 3.33 A and 6 A; with the 82 W line the lower edge is 6.17 A and the window is closed (problem 10.4), which is the same open item as the fuse. Chapter 11 carries both items into the FMECA.

**Sanity check.** At 24.0 V the hard-short current falls in proportion to the voltage, to 68.6 A with $R_0$ = 0.32 Ω. The soft-short time to the flag, 44.2 Wh of usable energy above the flag divided by 57.2 W, is 0.77 h. The two fuse cases differ only in the propulsion line: 148.0 − 80.0 = 68 W = 82 − 14 W.

![Figure 10.1](figures/out/fig_s3_10_1_pdm.png)

**Figure 10.1** — EOSAT-1 power distribution: the MPPT channels (a buck per 18-cell string, boost for the short body strings), the battery with the proposed fuse and main-bus limiter (drawn without ratings; those for the 82 W iodine line are worked in §10.3.4 and stay open with S3-DR-27), and the nine PDM lines with their configured trip levels and the ratio of each trip to the worst-case line current at 24.0 V. Lines in orange sit outside the 1.4 to 4 band discussed in §10.2.3.

![Figure 10.2](figures/out/fig_s3_10_2_trip.png)

**Figure 10.2** — Protection characteristics for the FPA cooler line: the LCL limits at its 1.0 A trip level and switches off after 50 ms; an illustrative fast fuse (2 A, melting $I^2t$ of 0.5 A²s) never opens below about 1.5 times its rating; the normal current at 24 V is 0.62 A; and a 220 µF unit input charges in 7.3 ms at the LCL limit, inside the trip time.

---

## 10.4 Grounding and bonding

### 10.4.1 Single-point and distributed returns

The return current of every load has to flow back to the source. If it flows through the structure, the structure carries a mixture of return currents, and the voltage between two points on it depends on what every unit is doing. That voltage appears in series with every signal referenced to the structure. If each load has its own return wire to the PDU, and the return bus is connected to the structure at one point only, the structure carries no return current and its potential is defined. NASA's open handbook on grounding architecture for uncrewed spacecraft sets out these choices and their consequences [NASA-HDBK-4001A]. The handbook's own names differ from the ones used below: its preferred scheme is called a distributed single-point ground, in which each assembly has one path to chassis, and it does not allow the structure as a deliberate return. The hybrid scheme (c) of this section appears to be that preferred scheme under another name `[to be confirmed against NASA-HDBK-4001A Rev A, sections 4.1 and 5.1, and the terms aligned]`.

Figure 10.3 shows the three practical schemes. In a single-point ground (a) every load has a dedicated return and the return bus meets the chassis at one point, usually at the PDU. In a distributed ground (b) loads return through the structure; this saves harness mass and is common on large aluminium spacecraft, where the structure's resistance is very low, but it makes conducted noise in one unit visible to all. In the hybrid scheme (c), proposed here for EOSAT-1, power returns are dedicated wires to the PDU with a single return-to-chassis link, while each unit's case is bonded to the structure for electrostatic and RF reasons through a path that carries no return current.

![Figure 10.3](figures/out/fig_s3_10_3_grounding.png)

**Figure 10.3** — Grounding schemes for the power return: (a) single-point ground with dedicated returns, (b) distributed ground through the structure, (c) the hybrid proposed for EOSAT-1, with dedicated power returns, a single return-to-chassis link at the PDM and case bonds that carry no return current.

### 10.4.2 Chassis isolation

In the hybrid scheme each unit's power input must be isolated from its case, so that the single-point link remains single. Units with isolated DC–DC converters provide this naturally; units with non-isolated POL converters reference their secondary to the primary return, which is then isolated from the case by design. The isolation is verified at unit acceptance by measuring the resistance between the power return and the case (the value is set in the project's grounding plan, typically megohms for a unit the project designs; §10.4.4 shows why a bought board often cannot meet such a value and what replaces it), and again at spacecraft level after integration, when a forgotten connection to structure would show as a second ground point. The array's cells are mounted on a substrate that is bonded to structure; the strings themselves float, connected to the return only at the converter, which also matters for the arcing design rules of Chapter 4.

### 10.4.3 Bonding

Bonding connects conductive parts to the structure so that they share a potential, for electrostatic discharge control, RF shielding and lightning or static protection during ground handling. NASA-STD-4003A defines bonding classes by purpose and gives the resistance each class must achieve [NASA-STD-4003A]. On a CubeSat the structure is a few aluminium panels and rails with anodised or alodined surfaces; bonding means ensuring that each panel, each unit case and each deployable has a measured low-resistance path to the main structure, through bare contact areas, straps or the fasteners. A return current forced through a bond would raise the chassis potential by the product of current and bond resistance, 8 mV for 0.80 A through 10 mΩ (problem 10.6); the hybrid scheme keeps return currents out of the bonds for this reason.

### 10.4.4 Grounding a stack of bought boards

Sections 10.4.1 to 10.4.3 describe a spacecraft whose units the project designs, so that each unit's isolation can be specified. A CubeSat assembled from catalogue boards is in a different position. On the stack connector the power return and the signal reference share the same ground pins, so there is no isolation between primary and secondary to specify, and each vendor has already decided what its mounting holes do. The design question that remains is where, and how many times, the 0 V of the stack meets the structure.

Vendors' public option sheets and interface documents show the practices of Table 10.3 `[values read by text extraction from the documents cited; to be confirmed against each vendor's current option sheet before use]`.

**Table 10.3** — What bought boards and units do at their mounting holes or case, from public vendor documents.

| Practice | Public example | Effect in a stack on conductive spacers |
|---|---|---|
| Hard tie: holes joined to 0 V through 0 Ω | One on-board computer by default, with "not grounded" as an order option [ISIS-IOBC-OS] | A chassis connection at that board. Two such boards make a loop through the structure in parallel with the stack ground pins. |
| Resistor–capacitor tie: capacitors in parallel with a large resistor | One power unit: RF capacitors in parallel with 510 kΩ at each hole, 0 Ω as an option [ISIS-ICEPS2-OS]. One reaction-wheel family: four 10 nF capacitors in parallel with 1 MΩ between chassis and electronics ground, with full isolation or a DC tie on request [RL-RW-ICD] | Bonded at radio frequency, nearly open at DC. No return current of consequence flows in the structure. |
| Floating: holes or housing not connected | One ADCS stack and its wheel housings by default, grounding as an option [CUBESPACE-CFG] | No connection. If every board is ordered this way the structure floats unless a deliberate link is added. |
| RF case: the coaxial shield is both case and 0 V | Transmitters, receivers and antennas | A deliberate multi-point bond at radio frequency, which the grounding handbook accepts for RF circuits [NASA-HDBK-4001A, section 5.2.5 `to be confirmed`]. |

*[Source: vendor documents as cited; several other vendors' documents read in the same survey state nothing about the holes]*

Most often the vendor's documents say nothing, and the hole-to-0 V behaviour of such a board is unknown until it is measured.

The grounding plan of §10.4.1 changes in the following ways.

*One hard tie, chosen by the project.* The single return-to-chassis link sits on the power unit or the PDM, as in scheme (c). Every other board is ordered floating or with a resistor–capacitor tie, and a board that exists only with hard-tied holes is mounted on insulating shoulder washers. ECSS-E-ST-20 asks for the primary power source to be grounded to structure at one reference point [ECSS-E-ST-20, clause 5.8.1 `to be confirmed against Rev.2`], and this is how that requirement is met when the boards are bought.

*Measure at incoming inspection.* For each board and unit, the resistance and the capacitance from the mounting holes to 0 V and from the case to 0 V are measured on receipt and recorded beside the vendor's option sheet. A board whose documents say nothing gets its class from this measurement. The measurement costs minutes, and it is the only evidence there will be for the vendors that publish nothing.

*Set the isolation criterion from the parts fitted.* The megohm criterion of §10.4.2 cannot be met by a stack that contains resistor–capacitor ties, and it should not be asked of one. The expected reading with the chassis link lifted is the parallel combination of the ties that are fitted. As an illustration of the arithmetic, a power unit with 510 kΩ at each of four holes (127.5 kΩ together) and four wheels at 1 MΩ each give 1/(1/127.5 + 4/1000) = 84.4 kΩ, and the wheels' capacitors alone add 4 × 4 × 10 nF = 160 nF, so an ohmmeter reading takes time to settle. In the acceptance test, with the link lifted and no RF cables fitted, the reading agrees with the value computed from the parts list, and a much lower reading means a second hard tie somewhere. With the link fitted, every structural point reaches the reference through a low-resistance bond (§10.4.3). ECSS-E-ST-20 gives a comparison figure for a converter's secondary reference to its unit case, more than 10 kΩ and less than 150 nF per converter [ECSS-E-ST-20, clause 5.7.5 `to be confirmed against Rev.2`]. With RF cables fitted the reading falls again, and the plan records by how much and through which unit.

EOSAT-1's configuration does not define its boards' hole ties, so no class can be assigned to its units from the configuration, and the megohm figure of §10.4.2 stands for it only as long as its units are taken to be project-specified. V1, *Assembly, Integration and Test*, carries the measurement into the integration sequence, and D4, *Product Assurance and Reliability*, the acceptance criterion. The position of the chassis link relative to a battery inhibit in the return lead is a separate constraint, set out in Chapter 7 §7.4.5.

---

## 10.5 EMC of the power system

### 10.5.1 Conducted emissions from converters

A switching converter draws a pulsed current from its input. The input capacitor supplies most of the pulse, but some of the switching current flows back through the power line to the bus, where every other unit sees it as voltage ripple across the bus impedance (Chapter 9 §9.4). ECSS-E-ST-20-07 limits this conducted emission on power lines, measured into a line impedance stabilisation network (LISN) that presents a defined source impedance at the unit's input [ECSS-E-ST-20-07]; the EMC handbook explains the design practice behind the limits [ECSS-E-HB-20-07].

The switch current of a buck is a trapezoidal pulse train of height $I_{out}$, duty $D$ and edge time $t_r$. Its Fourier series has harmonic amplitudes

$$I_n = 2 I_{out} D\,\left|\mathrm{sinc}(nD)\right|\,\left|\mathrm{sinc}(n f_s t_r)\right|$$

with $\mathrm{sinc}\,x = \sin(\pi x)/(\pi x)$. The envelope is flat to the first corner at $f_s/(\pi D)$, falls at 20 dB per decade to the second corner at $1/(\pi t_r)$, and at 40 dB per decade above it. An input filter attenuates the harmonics before they reach the LISN; a second-order LC stage adds 40 dB per decade above its resonance.

**Worked example 10.4: the cooler's POL converter.** A 15 W line feeding a POL buck that makes 5 V inside the unit at 0.88 efficiency `[EXTENSION EXT-S3-08]`, $f_s$ = 300 kHz and 20 ns edges `[ASSUMPTION]`. The output current is 2.64 A and the duty 0.183. The fundamental of the switch current is 0.913 A. With only a 10 µF ceramic input capacitor (10 mΩ ESR) in front of a 50 Ω LISN, the fundamental reaching the LISN is 59.9 dBµA; adding a 4.7 µH / 10 µF stage brings it to 15.7 dBµA, an extra 44.2 dB (`analysis/ch10_emc.py`). The added stage resonates at 23.2 kHz, so it must be damped as in Chapter 9 §9.4.3 to keep the unit stable. Figure 10.4 shows the spectrum against an illustrative limit; the real limit is the one in ECSS-E-ST-20-07 or the project's EMC specification, which the student should read and apply.

![Figure 10.4](figures/out/fig_s3_10_4_ce.png)

**Figure 10.4** — Harmonic input current of the cooler's 15 W POL converter at the bus terminals, with an input capacitor only and with an added LC stage, against an illustrative limit line. The limit is drawn to show the method and is not the limit of ECSS-E-ST-20-07.

### 10.5.2 Susceptibility of users

The other half of EMC is the user's tolerance of what the bus delivers: ripple, transients when a large load switches, the voltage step when the battery changes from charge to discharge at eclipse entry, and the slow sweep from 33.4 V to below 28 V through the orbit and the life. ECSS-E-ST-20-20 lists the interface parameters a power supply specifies and a user must accept [ECSS-E-ST-20-20]. On a battery-clamped bus the slow variation dominates: every unit must operate across 24.0 to 33.6 V, and must not reset when the bus steps by $I R_0$ at eclipse entry, about 0.26 V at the nominal 0.80 A with the 0.32 Ω of EXT-S3-05. The fast transients are small because the battery is stiff (Chapter 9). Susceptibility tests inject ripple and transients at the unit's power input and check that it keeps working (Chapter 14).

### 10.5.3 Magnetic moment of current loops

Any current loop is a magnetic dipole with moment $m = I A$. In the geomagnetic field $B$ it feels a torque $|\tau| = m B \sin\theta$, which adds to the attitude disturbance budget, and its field disturbs a nearby magnetometer. Power currents in a spacecraft are large enough to matter.

**Worked example 10.5: EPS loops on EOSAT-1.** The battery supply and return at the nominal 0.80 A, run 20 mm apart over 150 mm `[ASSUMPTION]`, enclose a loop with $m$ = 2.39 × 10⁻³ A m². A wing string carrying 0.423 A whose return runs along the far edge of a 209 × 342 mm panel (eps.yaml comment) encloses half the panel in the worst case: $m$ = 1.51 × 10⁻² A m². EOSAT-1's AOCS configuration carries a residual dipole of magnitude 0.011 A m² (aocs.yaml `residual_dipole_am2`), so one badly routed string loop would be 1.35 times the whole spacecraft's assumed residual. At $B$ = 30 µT the string loop gives a torque of 4.5 × 10⁻⁷ N m against 3.4 × 10⁻⁷ N m from the residual (`analysis/ch10_emc.py`). The magnetorquers' 1.6 A m² can absorb this, but the attitude budget of S4 would have to carry it. Measurements on two flown nanosatellites put these figures in proportion: 142 and 80 mA m² as delivered, and 4 and 17 mA m² after demagnetisation [INTA-ANSER]. The configured 0.011 A m² is therefore of the order reached after a demagnetisation step and careful routing, and one string loop of 15 mA m² would use all of it.

The cure is routing. Supply and return run as a twisted pair, or adjacent tracks on the panel, so that the enclosed area tends to zero. On a panel, adjacent strings are laid out with opposite current senses so that their moments cancel. The same layout reduces the area available for secondary arcs (Chapter 4).

---

## 10.6 EOSAT-1's PDM

Collecting the chapter's results, Table 10.4 states EOSAT-1's distribution design as the configuration defines it and as this chapter proposes to change it.

**Table 10.4** — EOSAT-1 power distribution: configuration and proposed changes.

| Item | Configuration | This chapter |
|---|---|---|
| Lines | 9: 2 unswitched (computer, receiver), 7 switched | Keep. AOCS grouping noted as an FMECA item (Chapter 11). |
| Switches | LCL per line, 50 ms trip | Keep; RLCL on the two unswitched lines. |
| Trip levels | 0.3 to 2.5 A, ratios 1.28 to 10.9 to worst-case current | Uniform rule $1.5\,P_{max}/24$ V (Table 10.1); confirm AOCS and propulsion against S4/S5 transients. |
| Battery-side protection | None (BPX has no internal over-current protection) | Fuse (redundant pair) in the battery positive lead and a main-bus limiter. Former module: 5 A fuse, limiter between 3.33 and 6 A. Iodine line: worst case 6.17 A is above the 6 A pins, so both values are open until S3-DR-27 is ruled. |
| Soft-short detection | None | Unaccounted-current monitor: battery current minus sum of line currents (Chapter 11). |
| Distribution harness | Not modelled | AWG 26 with dedicated returns for eight lines (worst drop 67.8 mV, 0.11 W in all at worst case); three paralleled AWG 24 pairs for propulsion (88.8 mV, 0.30 W while firing). |
| Unit supply ranges | Every line fed from the 24.0–33.6 V bus | Thruster (12 to 28 V) and S-band transceiver (11 to 28 V) are outside their stated range above 41.7 % state of charge (S3-DR-28, S3-DR-29, Chapter 8 §8.4.4). No change proposed. |
| Array harness efficiency | 0.95 | Bottom-up 0.9833; keep 0.95 until measured. |
| Grounding | Not specified | Hybrid: dedicated returns, single return-to-chassis link at the PDM, case bonds without return current. Hole ties of bought boards measured at incoming inspection; isolation criterion computed from the ties fitted (§10.4.4). |
| Redundant PDM | PDM-B, cold, ground-switched | Make-before-break on lifelines, or accept a computer reset; separate protection at the bus input of each path. |

The configuration is a training simulator's representation, and its simplifications (a 1 Hz trip, no battery-side fault path) are reasonable for training. The findings matter for anyone who uses EOSAT-1 as a design template, and they give an instructor two realistic failures to inject that the current model would handle unrealistically: a payload fault below its trip level, and a short upstream of the line switches.

---

## Summary

- A PDU divides the bus into protected lines; lifelines that must never be off use retriggerable limiters, switched lines use latching limiters that trip after a set time.
- Trip levels sit between the worst-case normal current at the lowest bus voltage and the current the path and the bus can tolerate; about 1.5 times the worst-case current is a common rule. EOSAT-1's configured trips range from 1.28 to 10.9 times; the payload line would let a fault draw 83.5 W before tripping. A uniform rule reduces that to 11.7 W and gives the AOCS and propulsion lines more room for transients.
- The BPX battery has no internal over-current protection, and a hard bus short would draw 96 A (420 A with the configuration's resistance). A fuse at the battery terminal and a main-bus limiter close the gap; a soft short below the fuse rating needs an unaccounted-current monitor. For the former 14 W propulsion line the fuse was 5 A and the limiter sat between 3.33 and 6 A. With the 82 W iodine line the worst-case battery current is 6.17 A, above the 6 A pins, and no fuse value carries it with derating and protects the pins; the values are open until S3-DR-27 is ruled.
- Distribution harness loss on EOSAT-1 is under 0.3 % of load at worst-case currents on eight lines; the propulsion line needs three paralleled AWG 24 pairs to meet the drop allocation and loses about 0.3 W in them while firing. The array side's configured 0.95 harness efficiency is conservative against a bottom-up 0.983, dominated by the blocking diode.
- A hybrid grounding scheme, with dedicated power returns, one return-to-chassis link and current-free case bonds, keeps the structure's potential defined. Bought boards arrive with their mounting holes hard-tied, tied through a resistor and capacitors, floating or undocumented; the plan allows one hard tie, measures every board on receipt and computes its isolation criterion from the ties fitted.
- A stack-connector rail of two pins carries 4 to 6 A at most on the bench by the public figures, and less in vacuum by an amount that was not found.
- A 15 W POL converter needs an input filter of about 44 dB at its switching frequency to keep its fundamental harmonic low on the bus; the filter must be damped.
- A badly routed wing string can have a magnetic moment larger than the spacecraft's whole assumed residual dipole; adjacent supply and return routing removes it.

---

## Problems

**10.1 Fuse or LCL for a heater.** The battery heater draws 8 W. (a) What is its normal current at 24 V? (b) What minimum fuse rating does a 0.75 derating require? (c) Give one reason to prefer an LCL on this line in spite of the fuse's simplicity.

**10.2 Inrush.** A unit has 100 µF of input capacitance. (a) How long does an LCL limiting at 1.0 A take to charge it to 33.4 V? (b) What peak current would flow with no limiting and 50 mΩ of path resistance?

**10.3 Drop budget.** What is the longest one-way run of AWG 28 that keeps a 0.625 A line within a 0.24 V round-trip drop at 60 °C?

**10.4 Main-bus limiter.** Using Table 10.1, find the sum of the worst-case line currents at 24 V and the main-bus limiter setting that 25 % headroom would give. Check it against the 6 A battery pins. Repeat for the former module's 14 W propulsion line, and state how much the other eight lines may draw at 24 V while the thruster fires if the pins are not to be exceeded.

**10.5 Battery loop.** Compute the magnetic moment of the untwisted battery supply/return pair of WE10.5 and compare it with the 0.011 A m² residual dipole. What does twisting do?

**10.6 Bond resistance.** A 0.80 A return current is forced through a 10 mΩ bond between a unit case and the structure. What chassis potential results, and why does the hybrid scheme avoid it?

**10.7 Conducted-emission filter.** From WE10.4, how much attenuation does the added LC stage provide at the 300 kHz fundamental? At what frequency does the stage resonate, and what must be done about it?

**10.8 Redundant PDM switchover.** During a PDM-A to PDM-B switchover the lifelines are fed only by 220 µF of bus capacitance. At the nominal 0.80 A load, (a) how far does the bus droop in 1 ms, and (b) how long does it take to droop 1.0 V? What does this say about the switchover design?

### Answers

10.1 (a) 0.333 A; (b) 0.444 A, so a 0.5 A fuse; (c) the LCL reports the trip and can be reset, and its trip level can be set close to the normal current.
10.2 (a) 3.34 ms; (b) 668 A.
10.3 0.78 m.
10.4 6.17 A; 7.71 A, above the 6 A pins, so no setting satisfies both. Former module: 3.33 A; 4.17 A, below the pins. The pins carry 144 W at 24 V, which leaves 62 W beside the 82 W line against the 66 W the other eight can draw.
10.5 2.39 × 10⁻³ A m², about a fifth of the residual dipole; twisting reduces the enclosed area, and with it the moment, to near zero.
10.6 8 mV; the hybrid scheme keeps return currents out of the bonds.
10.7 44.2 dB; 23.2 kHz; damp it (Chapter 9 §9.4.3).
10.8 (a) 3.61 V; (b) 0.28 ms. A break-before-make switchover would brown out the lifelines; the switchover must be make-before-break or the computer must tolerate the reset.

*[Source: analysis/ch10_problems.py; out/ch10_problems.json]*

---

## References

- [ECSS-E-ST-20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022. https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/
- [ECSS-E-ST-20-20] ECSS, *Space engineering — Electrical design and interface requirements for power supply*, ECSS-E-ST-20-20C, 15 April 2016.
- [ECSS-E-ST-20-07] ECSS, *Space engineering — Electromagnetic compatibility*, ECSS-E-ST-20-07C Rev.2, 3 January 2022. https://ecss.nl/list-of-published-ecss-standards-long/
- [ECSS-E-HB-20-07] ECSS, *Space engineering — Electromagnetic compatibility handbook*, ECSS-E-HB-20-07A, 5 September 2012.
- [ECSS-Q-ST-30-11] ECSS, *Space product assurance — Derating – EEE components*, ECSS-Q-ST-30-11C Rev.2, 23 June 2021.
- [NASA-HDBK-4001A] NASA, *Electrical Grounding Architecture for Uncrewed Spacecraft*, NASA-HDBK-4001A, 2025. https://standards.nasa.gov/standard/nasa/nasa-hdbk-4001a
- [NASA-STD-4003A] NASA, *Electrical Bonding for NASA Launch Vehicles, Spacecraft, Payloads, and Flight Equipment*, NASA-STD-4003A w/Change 1, revalidated 2026.
- [GS-BPX] GomSpace A/S, *NanoPower BPX 100 Wh Datasheet*, DS 1076870 rev. 1.1.0, 2026.
- [ISO17981] ISO 17981:2024, *Space systems — Cube satellite (CubeSat) interface* (clause 5.1.2 read in the free preview).
- [SAMTEC-TC0838] Samtec, current-carrying capacity test report TC0838-1975 rev. 2 (SSQ socket with TSW header). https://suddendocs.samtec.com/testreports/tc0838-1975_reportrev2_pwr.pdf
- [PUMPKIN-CSK] Pumpkin Inc., *CubeSat Kit User Manual*. [GS-TESTDOCK] GomSpace A/S, *NanoUtil TestDock Datasheet*, DS 1014900 rev. 2.3.
- [ISIS-IOBC-OS] ISISPACE, *iOBC Option Sheet*, 03_01. [ISIS-ICEPS2-OS] ISISPACE, *ICEPS2 Option Sheet*, 03_00.
- [RL-RW-ICD] Rocket Lab, *RW-0.01 / RW-0.03 Mechanical and Electrical ICD*, rev. 2.0, 3 August 2021.
- [CUBESPACE-CFG] CubeSpace, *CubeADCS 3-Axis Hardware Configuration Sheet*, v3.17, 28 February 2020.
- [INTA-ANSER] INTA, *Magnetic cleanliness activities in advanced nanosatellites* (ANSER).
- [O1] Newland, F., *Spacecraft Mission Operations*, open space book series O1, CC BY 4.0.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/eps.yaml`, `simulation.yaml` (eps.overcurrent, eps.line_power_w), `subsystems/aocs.yaml`, `subsystems/prop.yaml`, `fdir/fault_propagation.yaml`, manual `01_eps.md`; simulator model `smo_simulator/models/eps_basic.py`.
