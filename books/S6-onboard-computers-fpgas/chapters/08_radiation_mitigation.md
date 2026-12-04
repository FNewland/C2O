# Chapter 8 — Mitigating radiation effects in OBC hardware

Chapter 7 showed that EOSAT-1's SDRAM can expect about thirteen upsets a day in quiet conditions and twenty-three times more during a large solar particle event, that commercial parts on the board can latch up, and that no amount of shielding removes the heavy ions that cause both. The OBC therefore has to be designed to keep working while its bits flip and its parts occasionally misbehave. This chapter develops the hardware measures that do that and sizes them for EOSAT-1: error detection and correction with periodic scrubbing, and the statistics that set the scrub period; triple modular redundancy, its reliability and its limits; latch-up protection by current sensing and power cycling; and the watchdogs, resets and redundancy switching that catch whatever the lower levels miss. The chapter ends where the hardware meets operations: the telemetry an operator sees when each of these mechanisms acts.

The worked examples use the simulator's training upset rate and D3's physics rates side by side, as Chapter 7 set them up, and use the cold-redundant OBC pair, the reboot logic and the fault-management rules of the EOSAT-1 configuration. The analysis produces design-review findings: the OBC's power line cannot be cycled by the EPS, the reboot counter that triggers an emergency never forgets, and a telemetry limit on a cumulative upset counter goes red within days of every boot.

**Learning outcomes.** After this chapter the reader can:

1. Model a memory protected by EDAC and periodic scrubbing, and compute the uncorrectable-error rate as a function of scrub period.
2. Explain triple modular redundancy at register, module and system level, and calculate its reliability including voter failure.
3. Design single-event latch-up protection (current sensing, fast switch-off, power cycling) and size its thresholds.
4. Place watchdogs, resets, power cycling and redundancy switching in a hardware fault-management hierarchy and map each to the telemetry an operator sees.

## 8.1 A hierarchy of protection, from transistor to ground station

Radiation protection works in layers, each catching what the layer below lets through and each slower and more disruptive than the one below. Figure 8.1 shows the layers for EOSAT-1's OBC.

![Figure 8.1](figures/out/fig_S6_08_1_hierarchy.png)

**Figure 8.1** — Protection hierarchy of the EOSAT-1 OBC from device to ground, with typical response times and the telemetry each level produces. Parameter identifiers from `telemetry/parameters.yaml`; drawn by `figures/scripts/fig_S6_08_1_hierarchy.py`.

At the bottom, the choice of parts removes whole classes of effect: the GR712RC is latch-up immune to the highest LET tested and carries EDAC on its internal memories [Sturesson-2011] [GR712RC]. Above it, circuit-level measures (EDAC on every memory read, majority voters, filters on reset and interrupt lines) correct errors in nanoseconds without software knowing. Board-level measures act over milliseconds to minutes: a background scrubber that sweeps memory to remove latent single errors before a second arrives in the same word, and current monitors that switch off a latched-up part. The unit level is the hardware watchdog of Chapter 4, which resets the processor if software stops responding, and the bootloader's image check and fallback. The subsystem level is the redundant OBC-B and the second CAN bus. Above that, the spacecraft's fault detection, isolation and recovery (FDIR) rules move the spacecraft to a safe configuration, and finally the ground team diagnoses, patches and restores.

Each layer should handle its faults completely enough that the layer above is rarely called, because each step up costs availability: a corrected bit costs nothing, a watchdog reset costs 40 s of application outage from the hang (Chapter 4), a unit switch costs a reboot and a re-synchronisation, and an emergency costs the payload until the next pass. And each layer must report what it did, because a protection mechanism that reports nothing also hides a part that is degrading. ECSS-E-HB-20-40A describes the circuit-level techniques for ASICs and FPGAs in detail [ECSS-E-HB-20-40A]; the NASA small-spacecraft survey lists watchdogs, power cycling, ECC and scrubbing as the common system-level mitigations for COTS-based OBCs [NASA-SOA-AVIONICS].

## 8.2 EDAC and scrubbing

### 8.2.1 The Poisson model of word failure

A memory protected word by word with SEC-DED (Chapter 5) fails, in the sense of returning an uncorrectable word, when two upsets accumulate in the same word between two corrections of it. A word is corrected when it is read, through the EDAC, and written back corrected. Without a scrubber, a word that is rarely read can collect upsets for months.

Let the whole memory of $W$ words receive upsets at a total rate $\lambda$, uniformly over the bits, so that each word receives them at $\lambda/W$. If every word is corrected once every $T$ seconds, the number of upsets in a word during one interval is Poisson with mean $x = \lambda T / W$, and the probability that the word holds two or more upsets at the end of the interval is

$$P_{\ge 2} = 1 - e^{-x}(1 + x)$$

The expected number of uncorrectable words per unit time is the number of words times that probability, divided by the interval:

$$\dot N_\mathrm{UE} = \frac{W\,P_{\ge 2}}{T}$$

For small $x$, $P_{\ge 2} \approx x^2/2$, which gives the result engineers remember:

$$\dot N_\mathrm{UE} \approx \frac{\lambda^2 T}{2W}$$

The model assumes that upsets are independent single-bit events, uniform in time and space. Chapter 7 showed that a third of the quiet-time rate arrives in SAA passes and that solar events raise it by a factor of 23, so the analysis is repeated for each environment case; §8.2.3 deals with the independence assumption.

### 8.2.2 Scrub period, bandwidth and the T² law

The approximate form shows how each design parameter acts. The uncorrectable rate rises with the square of the upset rate, falls in proportion to the number of words (more, smaller words dilute the upsets), and rises linearly with the scrub period. Halving the scrub period halves the uncorrectable rate. Over a fixed mission time the expected number of uncorrectable words rises with the mission time and the scrub period together, so a memory never scrubbed, for which $T$ is the whole mission, collects uncorrectable words in proportion to the square of the mission duration; this is the "T² law" of unscrubbed memories.

The scrub costs memory bandwidth. Sweeping 256 MiB every 20 minutes moves 224 kB/s; against a 32-bit SDRAM bus at 80 MHz (320 MB/s peak `[ASSUMPTION: one word per clock]`) that is 0.070 % of the bus. A hardware scrubber in the memory controller runs it in idle cycles; a software scrubber reads memory in a low-priority task and consumes a similar share of CPU time.

**Worked example 8.1. How often should EOSAT-1 scrub?**

*Inputs.* Memory: 256 MiB SDRAM per OBC organised as $W = 2^{26}$ words, modelled with the (39,32) SEC-DED code of Chapter 5 as the conservative case; the GR712RC's flight code for SDRAM, a Reed–Solomon code with 16 check bits per word [EXTENSION E2], is treated after the checks. Upset rates over all 39 bits of every word: the simulator's 12.96 per day (1.5 × 10⁻⁴ s⁻¹, `obdh_basic.py`); D3's physics rates scaled to codeword bits (Chapter 7, Worked example 7.2): 13.0 per day in quiet conditions with the unmodulated GCR spectrum, 6.33 per day with 400 MV modulation, and 303 per day during a worst-week solar particle event. Scrub periods: 20 minutes (the simulator's sweep time, E2) and 24 hours (D3's proposal X-3). Design life 3 years; active phase 2 years.

*Method.* Exact Poisson expression of §8.2.1 for each rate and period; approximate form as a check; Monte Carlo on a scaled memory as a second check. Script `analysis/ch08_mitigation.py`; Figure 8.2. Table 8.1 gives the results.

**Table 8.1** — Uncorrectable SEC-DED words in EOSAT-1's 256 MiB SDRAM.

| Upset environment | Rate (per day) | UE per year, 20-min scrub | UE per year, 24-h scrub | Expected UE over 3 years, no scrub |
|---|---|---|---|---|
| Simulator (training) | 12.96 | 6.35 × 10⁻⁶ | 4.57 × 10⁻⁴ | 1.50 |
| Physics, quiet, unmodulated GCR | 13.0 | 6.39 × 10⁻⁶ | 4.60 × 10⁻⁴ | 1.51 |
| Physics, quiet, 400 MV | 6.33 | 1.51 × 10⁻⁶ | 1.09 × 10⁻⁴ | 0.358 |
| Physics, worst-week SEP (if sustained) | 303 | 3.46 × 10⁻³ | 0.249 | 817 |

*[Source: `analysis/ch08_mitigation.py`; rates from Chapter 7 and D3, *The Space Environment and Its Effects*, Chapter 7.]*

*Result.* With a 20-minute scrub the mean time between uncorrectable words is 1.58 × 10⁵ years at the simulator's rate, the same as the baseline value H3d of the volume's number log. With a 24-hour scrub it is 2 190 years. Without scrubbing, the memory collects 0.67 uncorrectable words over the 2-year active phase and 1.5 over the 3-year design life at the quiet rate. A solar particle event is the case that sizes the scrub. If a worst-week rate lasted a whole year, a 24-hour scrub would give one uncorrectable word every four years; for the one week the event lasts, the expected number of uncorrectable words is 4.8 × 10⁻³ with a 24-hour scrub and 6.6 × 10⁻⁵ with a 20-minute scrub.

*Checks.* The approximate form $\lambda^2 T/(2W)$ agrees with the exact expression to four figures in every entry with $x \ll 1$. A Monte Carlo of 400 trials on 2 × 10⁵ words at $x = 10^{-2}$ gives $P_{\ge 2} = 5.10 \times 10^{-5}$ against the analytic 4.97 × 10⁻⁵ (about 4 000 events, statistical error 1.6 %). Ratios behave as the linear dependence on $T$ requires: the 24-hour and 20-minute results differ by 72, the ratio of the periods. As a published benchmark, the GR712RC radiation paper predicts a multiple-bit error rate of 4 × 10⁻¹³ per device per day for its on-chip memory (SEU rate 5.8 × 10⁻⁷ per device per second, 34 816 words, 0.5 s between accesses) [Sturesson-2011]; the pair term of §8.2.1 gives 2.1 × 10⁻¹³, and the same expression without the factor ½ gives the published 4.2 × 10⁻¹³, so the paper used the simpler bound and the two methods agree in form.

*The flight code.* The GR712RC protects SDRAM with a Reed–Solomon code of 32 data and 16 check bits, read as twelve 4-bit symbols of which any two may be wrong (Chapter 5, Problem 5.3). A word then fails only when three of its twelve symbols are hit between scrubs. Applying the same per-bit rate to the 48 stored bits, a 20-minute scrub gives $8.1 \times 10^{-15}$ uncorrectable words a year at the simulator's rate and $2.0 \times 10^{-12}$ over a worst-week event, and even a 24-hour scrub gives $1.0 \times 10^{-8}$ per worst week (`analysis/ch08_mitigation.py`). The SEC-DED figures of Table 8.1 therefore bound the flight case from above by many orders of magnitude, and they remain the right numbers for the GR712RC's SRAM and PROM, which use a BCH single-error-correcting, double-error-detecting code [GR712RC].

![Figure 8.2](figures/out/fig_S6_08_2_scrub_curve.png)

**Figure 8.2** — Uncorrectable SEC-DED words per year in EOSAT-1's 256 MiB SDRAM against scrub period, for the simulator rate and three physics rates; the simulator and the quiet unmodulated physics rate overlie each other. Exact Poisson model from `analysis/ch08_mitigation.py`; drawn by `figures/scripts/fig_S6_08_2_scrub_curve.py`.

A target sets the period. If the requirement were fewer than 10⁻³ uncorrectable words per year at the quiet rate, any period up to 52.5 hours would meet it; at the worst-week rate the same target would need a period below 5.8 minutes. Applying the annual target to a rate that lasts a week is over-conservative, and the sensible requirement is per event: a 20-minute scrub keeps the expected loss over a worst-week event below 10⁻⁴ words at 0.070 % of bus bandwidth, so this book keeps E2's 20 minutes. D3's 24-hour proposal meets every quiet-time target and gives 4.8 × 10⁻³ uncorrectable words per worst-week event, which is also acceptable if the flight software restarts cleanly after an uncorrectable word; the choice between them is a matter of how cheaply the memory controller can scrub. The editor's reconciliation item is logged in `analysis/CHANGES_ch08.md`.

The simulator models scrubbing as a commanded activity (OBC_MEMORY_SCRUB, S8.1 function 51) that takes about 20 minutes and reduces the error counter by three when it completes, and an event–action rule commands a scrub when the memory-error monitor trips (`monitoring/s19_rules.yaml`, rule 5003). A flight memory controller scrubs continuously in the background, corrects every single error it finds and reports counts; the simulator's version is a training simplification that keeps the operator's view (a counter that rises and a scrub that brings it down) without modelling each word.

### 8.2.3 Multiple-bit upsets and interleaving

The Poisson model assumes that each upset hits one bit. Chapter 7 described multiple-cell upsets, in which one particle flips two or more physically adjacent cells. If adjacent cells belong to the same logical word, a single particle produces an uncorrectable double error immediately, and no scrub period helps. Suppose a fraction $f$ of upsets are two-cell events with both cells in one word. The uncorrectable rate is then

$$\dot N_\mathrm{UE,MBU} = f\,\lambda$$

which at the simulator's rate and $f = 1\,\%$ `[ASSUMPTION: illustrative MBU fraction; real fractions depend on the device and the LET]` is 47 uncorrectable words per year. The random-pair contribution with a 20-minute scrub is 6.3 × 10⁻⁶ per year, seven orders of magnitude smaller.

The remedy is bit interleaving: the memory controller or the device places the bits of one logical word in physically separated cells, so that cells adjacent on the die belong to different words. With an interleaving distance larger than the extent of a multiple-cell upset, each word receives at most one bit of the event, and the event becomes a set of correctable single errors in several words. SDRAM devices interleave internally in ways that the data sheet may not describe, so the way to establish the multiple-bit behaviour of a memory is a heavy-ion test that records the logical pattern of every error, and the design response if same-word doubles appear is either a symbol-oriented code (the Reed–Solomon option of Chapter 5, which corrects bursts inside a symbol) or an address scrambling in the controller.

## 8.3 Triple modular redundancy

### 8.3.1 Voters and their placement

Triple modular redundancy (TMR) replicates a function three times and passes the outputs through a majority voter; a fault in any one copy is outvoted. It is applied at three scales on spacecraft.

- **Register level.** Each flip-flop of a design is triplicated and voted, often with the voted value fed back to all three copies so that an upset copy is refreshed on the next clock. This is the standard protection of user logic in FPGAs and radiation-hardened ASICs [ECSS-E-HB-20-40A], and it costs about three times the flip-flops plus a voter per protected bit.
- **Module level.** Three processors, or three FPGAs, run the same function in lockstep and a voter compares outputs. The voter itself becomes the single point of failure and is made as simple as possible (and is often itself triplicated, with the three voted outputs going to three downstream units).
- **System level.** Three complete computers vote on actuator commands, as in some launcher and crewed-vehicle avionics. Small spacecraft rarely do this: the mass and power of three OBCs buy less reliability than a cold-redundant pair for faults that are mostly permanent and slow, as Chapter 2 showed.

Where the voter goes matters as much as the triplication. Voting only at the outputs of three long chains of logic lets upsets accumulate in all three chains until two disagree with the third at the same time; voting at every register boundary, with feedback, limits the window in which two independent upsets can combine to one clock period. Single-event transients on clock and reset lines bypass register TMR entirely if the three copies share them, so a fully triplicated design also triplicates clock trees and resets or filters them.

### 8.3.2 Reliability of TMR with voter and common-mode failures

For permanent failures with each module surviving to time $t$ with probability $R(t) = e^{-\lambda t}$, a TMR system survives while at least two modules work:

$$R_\mathrm{TMR} = 3R^2 - 2R^3$$

A voter of reliability $R_v$ multiplies this. TMR beats a simplex module only while $R > 0.5$; the crossover is at

$$t_c = \frac{\ln 2}{\lambda}$$

after which TMR is less reliable than one module, because two failures among three modules are then more likely than one failure in one. Common-cause failures, which hit all three copies at once (a shared supply, a design error, a single particle in shared logic), are modelled with a fraction $\beta$ of each module's failure rate that acts on the system as a whole:

$$R_\mathrm{sys} = \left(3R_i^2 - 2R_i^3\right)e^{-\beta\lambda t}, \quad R_i = e^{-(1-\beta)\lambda t}$$

Figure 8.3 and the numbers below use a module failure rate of 2 000 FIT (2 × 10⁻⁶ per hour) `[ASSUMPTION: the same placeholder as Chapter 2's redundancy example, to be replaced by D4's parts-count value]` and a voter of 100 FIT `[ASSUMPTION]`.

![Figure 8.3](figures/out/fig_S6_08_3_tmr_reliability.png)

**Figure 8.3** — Reliability of a simplex module and of TMR with a perfect voter, a 100 FIT voter and 5 % common-cause failure, for a module failure rate of 2 000 FIT. Data from `analysis/ch08_mitigation.py`; drawn by `figures/scripts/fig_S6_08_3_tmr_reliability.py`.

Over EOSAT-1's 3-year design life the simplex module survives with probability 0.949 and the TMR system with 0.992, a reduction of unreliability by a factor of 6.7. The 100 FIT voter lowers TMR to 0.990. A voter failure rate of 1 710 FIT, close to that of a module, would cancel the whole gain at 3 years; voters are kept to a few gates for that reason. Common-cause fractions of 1 %, 5 % and 10 % give 0.992, 0.990 and 0.989; as $\beta$ approaches 1 the system returns to the simplex value. The crossover lies at 39.5 years for this failure rate, far beyond the mission, so TMR of permanent failures never becomes worse than simplex within EOSAT-1's life; for a module ten times less reliable (20 000 FIT) the crossover would be 3.95 years, inside a long mission.

For single-event upsets the statistics change because upsets are repaired. A register triplicated and voted every clock fails only if two of its three copies are upset within one clock period; at an upset rate of 4.15 × 10⁻⁷ per bit per day (Chapter 7's estimate for the GR712RC's on-chip memory, used here as a proxy for a flip-flop `[ASSUMPTION]`) and an 80 MHz clock, the failure rate is $3\lambda^2 T_\mathrm{clk} = 2.7 \times 10^{-23}$ per bit per year, which is zero for engineering purposes. A register written once and never refreshed is different: over 3 years each copy has a 4.5 × 10⁻⁴ chance of being upset, and the triplicated register a $3p^2 - 2p^3 = 6.2 \times 10^{-7}$ chance of losing its majority. Configuration registers that are loaded at boot and never rewritten should therefore be rewritten periodically from a protected copy, the same principle as memory scrubbing. The FPGA chapters (Chapters 10 to 12) apply this to configuration memory, where it is called configuration scrubbing.

## 8.4 Latch-up protection and power cycling

A single-event latch-up turns on a parasitic thyristor inside a CMOS device and connects its supply to ground through a low resistance; the current stays high until the supply is removed. The device is destroyed if the current flows long enough to overheat the junction or melt a metal line, and in a radiation-tolerant design the protection detects the excess current and removes power before that happens [ECSS-E-HB-20-40A]. The circuit is sized by its trip threshold, response time and off time.

The threshold must sit above the highest normal current of the protected circuit, including start-up in-rush, temperature and activity variations and end-of-life increases in leakage from total dose, and below the lowest current a latch-up produces. The response time (detection filter plus switch turn-off) must be shorter than the time the device survives in latch-up, a figure that comes from the heavy-ion test where the test team holds devices in latch-up for controlled times. The off time must be long enough for the supply rail, with its decoupling capacitors, to fall below the voltage at which the thyristor can hold itself on, and for the device to cool.

**Worked example 8.2. Latch-up protection on the OBC.**

*Inputs.* OBC board dissipation 3 W (`subsystems/tcs.yaml default_dissipation_w.obc`; `eps.yaml obc_power_w` 6 W = OBC 3 W plus EPS housekeeping 3 W); the `obc` power line is unswitchable and always on (`eps.yaml` line table; manual 04 §2.1); battery voltage 24.0 to 33.6 V, nominal 28.8 V (O1 number log). Board power tree `[ASSUMPTION: two point-of-load converters, 1.8 V core rail 1.0 W and 3.3 V rail 1.6 W, total converter efficiency 0.87 (2.6 W out for 3.0 W in); a commercial SDRAM on its own switched 3.3 V branch drawing 100 mA nominal, ±30 % with temperature and activity; latch-up adds at least 200 mA; 47 µF of decoupling on the SDRAM branch; soft-start ramp 1 ms; 100 Ω bleed resistor; latch-up holding voltage taken as 0.5 V]`.

*Method.* Check whether a latch-up is detectable at each level of the power tree by comparing the current step with the normal spread; size threshold, blanking, response and off time at the level where it is detectable. Script `analysis/ch08_mitigation.py`; Figure 8.4.

*Result.*

1. **At the OBC's input line.** The board draws 104 mA at 28.8 V, but between 89 mA (33.6 V) and 125 mA (24.0 V) across the battery's range, a spread of 36 mA. A 200 mA latch-up on the 3.3 V rail adds 26 mA at the input. The step is smaller than the normal spread, so an overcurrent trip on the input line cannot detect it without false trips.
2. **On the whole 3.3 V rail.** The rail carries 485 mA nominal and up to 630 mA at +30 %. The lowest current with a latch-up is 70 % of nominal plus 200 mA, 539 mA, which lies below the highest normal current. No single threshold separates the two.
3. **On the SDRAM's own branch.** Normal current lies between 70 and 130 mA; with a latch-up it is at least 270 mA. A threshold of 200 mA sits between them with 70 mA of margin on each side. At switch-on, charging 47 µF to 3.3 V in 1 ms takes 155 mA on top of the load, 255 mA in all, which exceeds the threshold, so detection is blanked for the ramp plus a margin (2 ms), or the ramp is slowed to 3.1 ms, which keeps the in-rush plus the highest load below 90 % of the threshold. Detection by a comparator with a 10 µs filter and a load switch that opens in 5 µs gives a response of 15 µs `[ASSUMPTION: typical of integrated current-limiting load switches; to be checked against the device's latch-up survival time from its test report]`. With the 100 Ω bleed the rail falls to 0.5 V in 8.9 ms; an off time of 20 ms covers it with margin.

*Check.* Limiting cases bracket the result. With no normal-current spread, a whole-rail threshold would work (a 200 mA step on a constant 485 mA). With the ±30 % spread, the window between the highest normal and the lowest latch-up current is −91 mA on the whole rail (the two overlap) and +140 mA on the SDRAM branch, so the window opens as the protected load shrinks relative to the latch-up current. Dimensionally, $I = C\,\mathrm{d}V/\mathrm{d}t$ = 47 µF × 3.3 V / 1 ms = 155 mA.

![Figure 8.4](figures/out/fig_S6_08_4_sel_trace.png)

**Figure 8.4** — Schematic current on the SDRAM supply branch: soft-start in-rush with detection blanked, normal operation within ±30 %, a latch-up detected and switched off, the 20 ms off time and the restart. Values from Worked example 8.2; drawn by `figures/scripts/fig_S6_08_4_sel_trace.py`.

Power-cycling the SDRAM loses its contents, so the protection circuit also resets the processor (or raises a non-maskable interrupt that leads to a controlled reboot), and the OBC comes back through the boot chain of Chapter 4: about 10 s of application outage after the trip, the boot window that follows a watchdog bite. The event should be distinguishable in telemetry from a software crash, so the latch-up circuit sets a flag that the bootloader reads and reports as the reboot cause; EOSAT-1's `last_reboot_cause` (0x0316) has codes for command, watchdog, memory error and switchover but none for a power-protection trip.

The result also exposes a gap in the configuration. Because the `obc` line is unswitchable, the EPS cannot power-cycle the OBC; and because a latch-up is undetectable at the line, an EPS overcurrent trip could not catch one anyway. A latch-up in a part that is not on a protected branch therefore persists until it destroys the part or until the battery is exhausted.

> **S6-DR-13. The OBC needs its own latch-up protection; the EPS cannot provide it.** *Finding:* the `obc` line is unswitchable, and a 200 mA latch-up on a 3.3 V rail changes the line current by 26 mA, inside the 36 mA spread caused by battery voltage alone. *Options:* (a) put every commercial part that is not latch-up immune on its own current-limited, switched branch inside the OBC, with the trip reported as a new reboot cause; (b) add a hardware supervisor on the OBC that power-cycles the whole board after a trip on any rail, accepting that the board's own supervisor must be latch-up immune; (c) make the `obc` line switchable by a timer-based EPS function that cycles it if the OBC stops servicing an EPS heartbeat, a last resort that also covers SEFI lock-ups of the processor. Option (a) with the new reboot-cause code is the baseline; (c) is worth considering as an independent backup and touches S3, *Spacecraft Power Systems*.

## 8.5 Watchdogs, resets and redundancy switching as fault management

Above the circuit and board levels, the faults left are those that make the processor stop doing useful work: a SEFI in the processor or a memory controller, an uncorrectable word in code or a critical data structure, a software error triggered by corrupted data. The hardware's response is a ladder of increasingly drastic actions, each tried before the next.

1. **Watchdog reset.** The hardware watchdog of Chapter 4 resets the processor if software fails to service it within its period, 30 s in the configuration (10 s in manual 04, inconsistency I2). The bootloader starts and runs one 10 s timer, during which the ground can inhibit the boot and the image CRC is checked, then starts the application: 10 s from the bite and 40 s from the hang to a running application (Chapter 4, S6-DR-05). The integrated simulator does not yet perform this automatic boot after a reset in the application (S6-DR-20, Chapter 14).
2. **Hold in the bootloader.** Manual 04 §2.2 keeps the OBC in the bootloader after three consecutive watchdog resets and waits for the ground. Repeated failure of the same image suggests a problem that rebooting will not fix (a corrupted image that passes its CRC, a corrupted configuration table, a hardware fault), and a bootloader hold stops the OBC from cycling forever while keeping the spacecraft commandable.
3. **Spacecraft emergency on the reboot count.** `subsystems/fdir.yaml` declares a spacecraft emergency when `reboot_count` exceeds 4.
4. **Unit switch-over.** OBC_SWITCH_UNIT moves control to OBC-B, cold standby. The configuration commands it from the ground (card CTG-011 in O1); in flight designs it is often also a hardware decision by a small, independent reconfiguration module.
5. **Ground intervention.** Memory checks and dumps, patches, clearing the reboot counter (OBC_CLEAR_REBOOT_CNT), switching the unit or bus.

The two counting mechanisms of steps 2 and 3, inconsistency I3 of the volume's extensions list, are compatible: one counts consecutive resets with no successful run in between, the other counts reboots of any cause since the counter was last cleared. In time order, three consecutive watchdog resets put the OBC in the bootloader hold with `reboot_count` at least 3; a further reboot from any cause (a ground-commanded reboot during recovery, say) would bring the count to 4 or 5, and the fifth trips the emergency.

The problem is that `reboot_count` is a total since deployment that only a ground command clears. Reboots that have nothing to do with each other accumulate over the mission. If isolated reboots (a processor SEFI cleared by the watchdog, a commanded reboot after a software upload) occur at a rate $\rho$ per year, the number in the 3-year design life is Poisson with mean $3\rho$, and the probability of reaching five is

$$P(N \ge 5) = 1 - \sum_{k=0}^{4} \frac{(3\rho)^k e^{-3\rho}}{k!}$$

At one reboot per year, $P = 0.18$; at two per year, 0.71; at four per year, 0.99. A counter that counts five reboots within any 24 hours instead would trip, at two isolated reboots per year, with probability 4 × 10⁻¹⁴ on a given day, and it would still trip in a true reboot loop within minutes.

> **S6-DR-14. The reboot counter that triggers EMERGENCY never forgets.** *Finding:* `fdir.yaml` declares a spacecraft emergency at `reboot_count > 4`, a total since deployment; at two unrelated reboots per year the probability of an emergency from accumulation alone over 3 years is 0.71. The operational mitigation, clearing the counter after each investigated reboot, depends on a ground action that the procedures must enforce. *Options:* (a) count reboots within a sliding window (for example five in 24 hours) for the FDIR rule and keep the total count as telemetry only; (b) keep the total counter and add the clear to the post-reboot procedure (O1 card CTG-010), with a check in the ground system that flags a count that was not cleared; (c) both. Option (a) is a flight-software change for S7; (b) is a procedure change for O1.

The same logic applies to redundancy switching. Switching to OBC-B is the right response to a permanent fault in OBC-A and the wrong response to a transient: OBC-B starts cold, its clock starts at J2000 and must be re-synchronised (Chapter 9), and its own reboot history begins. The hardware should therefore switch units only after the reboot ladder has been exhausted or on ground command, and the ground's switch-back to OBC-A after an investigation must be a planned activity with its own checks.

## 8.6 What the operator sees: EOSAT-1 hardware faults in telemetry

Each protection mechanism of this chapter leaves a trace in telemetry, and an operations team needs a map from the hardware event to the parameters and events it will see, in the order it will see them. The map is also a verification product: Chapter 14 injects each fault on the engineering model or in the simulator and checks that the expected signature appears.

**Worked example 8.3. Fault-to-telemetry map for the EOSAT-1 OBC.**

*Inputs.* The OBDH failure injections of `obdh_basic.py` (`memory_errors`, `memory_corruption`, `memory_segment_fail`, `watchdog_reset`, `obc_crash`, `bus_failure`, `boot_image_corrupt`); parameters from `telemetry/parameters.yaml`; event identifiers emitted by `obdh_basic.py`; limits from `mcs/limits.yaml`; event–action rules from `monitoring/s19_rules.yaml`; FDIR rules from `subsystems/fdir.yaml`.

*Method.* For each injection, trace the model's state changes to the parameters, events, limit checks and autonomous responses they produce.

**Table 8.2** — EOSAT-1 OBC hardware faults and their telemetry signatures.

| Hardware event (injection) | Parameters that change | Events | Limits and autonomous response | What the operator does |
|---|---|---|---|---|
| Single upset corrected by EDAC (nominal; `memory_errors` adds a burst) | `seu_count` 0x0319 +1, `mem_errors` 0x031E +1 | SEU_DETECTED (0x0307) | `seu_count` yellow 10, red 50; S19 rule 5003 commands OBC_MEMORY_SCRUB on the memory-error monitor | watch the rate per orbit; check correlation with SAA passes |
| Scrub pass completes | `scrub_progress` 0x031A 0 → 100 → 0 over 20 min; `mem_errors` −3 | SCRUB_COMPLETE (0x0308) | none | confirm counter falls; a counter that does not fall points to a hard fault |
| Uncorrectable word (`memory_corruption`) | `reboot_count` 0x030A +1, `last_reboot_cause` 0x0316 = 3, `uptime` 0x0308 → 0, `sw_image` 0x0311 = 0 | MEMORY_ERROR (0x0302), OBC_REBOOT (0x0301) | reboot; S19 rule 5001 requests OBC_DIAGNOSTIC | dump error log; check image CRCs (MEM_CHECK); clear counter after review |
| Memory segment failure (`memory_segment_fail`) | segment status; `mmm_used` 0x0303 rises | none | `mmm_used` monitored below 90 % (manual 04 §9) | re-plan storage; avoid the failed segment |
| Watchdog bite (`watchdog_reset`, `obc_crash`) | `reboot_count` +1, `last_reboot_cause` = 2, `uptime` → 0, `boot_state` 0x0A15 0 → 1 → 2 | OBC_REBOOT | `reboot_count` yellow 2, red 5; FDIR emergency at > 4; bootloader hold after 3 consecutive (manual) | card CTG-010; re-sync time; clear counter after review |
| Image fails CRC (`boot_image_corrupt`) | `boot_state` = 3, `sw_image` stays 0 | BOOT_FAILURE (0x0305) | OBC stays in the bootloader, auto-boot inhibited | card CTG-021: check and reload image, boot the other slot |
| CAN bus failure (`bus_failure`) | `bus_a_status` 0x030F or `bus_b_status` 0x0310 = FAILED; `can_bus_status` 0x0A11 = 0 if active bus | BUS_FAILURE_A / _B (0x0304) | FDIR spacecraft emergency on the active bus (finding S6-DR-02) | OBC_SELECT_BUS to the healthy bus (CTG-017) |
| Latch-up trip on a protected branch (proposed, S6-DR-13) | as a watchdog reboot, with a new `last_reboot_cause` code | OBC_REBOOT | reboot after 20 ms off time | correlate with position; trend trip rate per part |

*[Source: `obdh_basic.py` (failure specifications, events), `telemetry/parameters.yaml`, `mcs/limits.yaml`, `monitoring/s19_rules.yaml`, `subsystems/fdir.yaml`, manual 04; O1 Chapter 18 cards.]*

*Result.* Each hardware event has a distinct signature, and the order of evidence matters: a memory corruption and a watchdog bite both reboot the OBC and reset `uptime`, but only `last_reboot_cause` (3 against 2), which is an on-demand parameter, tells them apart, so the post-reboot procedure must request it. A latch-up trip would look like a watchdog bite until a reboot-cause code is added for it.

*Check: a limit that fails by design.* The `seu_count` parameter counts upsets since deployment; the simulator does not reset it on reboot. At the simulator's rate of 12.96 per day it passes the yellow limit of 10 after 18.5 hours and the red limit of 50 after 3.86 days. Once there, the red alarm never clears, so it can no longer warn of a real increase in the upset rate, which is what the operator needs to see during a solar event when the rate rises by a factor of 23. Monitoring a rate (upsets per orbit, 0.85 at the simulator's rate) with limits set on it would serve that purpose.

> **S6-DR-15. The upset-counter limits are set on a cumulative count.** *Finding:* `mcs/limits.yaml` puts yellow 10 and red 50 on `seu_count` (0x0319), which accumulates without reset; the red limit is reached 3.86 days after deployment at the simulator's rate and stays violated. *Options:* (a) add a derived parameter, upsets per orbit or per hour, and move the limits to it (for example yellow at 5 and red at 20 per orbit, against 0.85 per orbit in quiet conditions); (b) reset `seu_count` on each scrub completion and keep the limits; (c) remove the limits and rely on trending. Option (a) gives the operator an early warning of a solar event and keeps the total as a mission statistic.

## Summary

Radiation protection on an OBC is a hierarchy: part selection, EDAC and voters in nanoseconds, scrubbing and latch-up protection over milliseconds to minutes, the watchdog and bootloader over tens of seconds, the redundant unit and bus over minutes, spacecraft FDIR and the ground team over a pass. Each level must handle its faults well enough that the next is rarely needed, and each must report what it did.

A SEC-DED memory scrubbed every $T$ seconds fails at a rate close to $\lambda^2 T/(2W)$. For EOSAT-1's 256 MiB, a 20-minute scrub gives a mean time between uncorrectable words of 1.58 × 10⁵ years at quiet rates and an expected 6.6 × 10⁻⁵ uncorrectable words over a worst-week solar event, at 0.070 % of memory bandwidth; an unscrubbed memory would collect 1.5 uncorrectable words over the 3-year life. Multiple-cell upsets defeat SEC-DED unless the bits of a word are interleaved, and a 1 % same-word double fraction would raise the uncorrectable rate to 47 a year. TMR of permanent failures reduces 3-year unreliability by a factor of 6.7 for a 2 000 FIT module, its voter must be far more reliable than the modules, and register-level TMR with per-clock voting is effectively immune to random upsets while registers that are never refreshed are not.

Latch-up on a commercial part cannot be seen at EOSAT-1's OBC input line or on a shared 3.3 V rail; it can on a per-part branch with a 200 mA threshold, blanking or a slower ramp for in-rush, a 15 µs response and a 20 ms off time, and because the EPS cannot cycle the OBC line this protection has to live on the OBC (finding S6-DR-13). The reboot counter that triggers an emergency counts since deployment, so unrelated reboots accumulate to an emergency with probability 0.71 at two a year (finding S6-DR-14), and the limits on the cumulative upset counter go red in under four days (finding S6-DR-15). The telemetry map of Table 8.2 is what operations use and what Chapter 14 verifies.

## Problems

**8.1** For EOSAT-1's 256 MiB SEC-DED SDRAM ($2^{26}$ words), find the longest scrub period that keeps uncorrectable words below 10⁻³ per year at the simulator's upset rate and at the worst-week rate of 303 per day.
*Answer:* 3 150 min (52.5 h); 5.77 min.

**8.2** One per cent of the simulator's upsets are two-bit upsets that land in one word. Compute the uncorrectable rate with and without interleaving, for a 20-minute scrub.
*Answer:* without interleaving 47.3 per year; with interleaving 6.35 × 10⁻⁶ per year (random pairs only).

**8.3** At what mission time does TMR of 2 000 FIT modules become less reliable than one module? Repeat for 20 000 FIT, and say what that implies for a 5-year mission.
*Answer:* 39.5 years; 3.95 years. For 20 000 FIT modules TMR is worse than simplex for the last year of a 5-year mission, so repair (reconfiguration after the first failure) is needed.

**8.4** What voter failure rate cancels the reliability gain of TMR over simplex at 3 years for 2 000 FIT modules?
*Answer:* 1 710 FIT.

**8.5** The SDRAM branch of Worked example 8.2 has a 200 mA trip, 47 µF of decoupling and a highest normal load of 130 mA. What soft-start ramp time keeps the in-rush plus load below 90 % of the threshold, so that no blanking is needed?
*Answer:* 3.1 ms.

**8.6** Isolated OBC reboots occur at two per year. What is the probability that `reboot_count` exceeds 4 within the 3-year design life if it is never cleared? What is the probability that five reboots occur in any given 24 hours? Explain how the manual's three-consecutive-reset rule and the FDIR five-reboot rule interact in a true reboot loop.
*Answer:* 0.71; 4.1 × 10⁻¹⁴. In a loop the third consecutive watchdog reset holds the OBC in the bootloader first; the FDIR emergency follows only if further reboots of any cause bring the total past 4.

**8.7** An SDRAM SEFI makes a block of addresses read as all ones until the device is re-initialised. Describe the telemetry signature on EOSAT-1 with the current configuration, and the hardware or software change that would make it distinguishable from a burst of upsets.
*Answer:* a burst of corrected and uncorrectable errors (`mem_errors` jump, MEMORY_ERROR, reboot with cause 3); after the reboot re-initialises the device the errors stop. A controller that detects many uncorrectable errors in a contiguous block within a short time and re-initialises the device, reporting a distinct event, would separate the two.

**8.8** When does power cycling clear a SEFI, and when does a processor reset suffice? Give one example of each on the EOSAT-1 OBC.
*Answer:* a reset suffices when the corrupted state is in logic that the reset line initialises (a processor pipeline or controller state machine); power cycling is needed when the state survives reset (a memory device's mode registers held through a processor reset, or a latched test mode). Examples: a GR712RC halt cleared by the watchdog reset; an SDRAM stuck in a wrong mode until its branch is switched off.

---

*Sources cited in this chapter:* [ECSS-E-HB-20-40A], [Hamming-1950] (via Chapter 5), [ECSS-E-ST-10-12C] (via Chapter 7), [NASA-SOA-AVIONICS], [Sturesson-2011], [GR712RC]; D3, *The Space Environment and Its Effects*, Chapter 7 (upset rates); O1, *Spacecraft Mission Operations*, Chapters 17–18 (cards CTG-010, CTG-011, CTG-017, CTG-021). EOSAT-1 files: `obdh_basic.py`, `subsystems/fdir.yaml`, `subsystems/eps.yaml`, `subsystems/tcs.yaml`, `mcs/limits.yaml`, `monitoring/s19_rules.yaml`, `telemetry/parameters.yaml`, `manual/04_obdh.md`. Numbers: `analysis/NUMBERS_ch08.md`.
