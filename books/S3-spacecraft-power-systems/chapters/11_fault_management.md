# Chapter 11 — Fault management: under-voltage, load shed and safe mode

> **Recommended background.** Chapter 7 (battery configuration and single-cell failure), Chapter 9 (charge control), Chapter 10 (protection devices). ECSS-E-ST-20C Rev.2 §5.2.2.2, §5.6.2 and §5.7.4 [ECSS-E-ST-20]; ECSS-Q-ST-30C Rev.1 on dependability [ECSS-Q-ST-30]; O1, *Spacecraft Mission Operations*, chapters 17 and 18 for the operator's side of the same protections [O1].

An EPS fails in a small number of ways, and almost all of them end the same way if nothing intervenes: the battery runs down, the bus voltage falls, the computer resets, and the spacecraft goes silent. Fault management is the set of design decisions that stop that chain at an early link. This chapter builds the chain for EOSAT-1 from the hardware up: a failure modes, effects and criticality analysis (FMECA) of the EPS, the protection ladder that turns a falling bus voltage into an ordered withdrawal of loads, the energy balance of the safe mode that is the ladder's last rung, the fault-tolerance rules of ECSS-E-ST-20 against which the design is judged, and the operations cards that back up each protection from the ground. The analysis uses the configuration as it stands. It finds that the ladder separates nominal operations from failures by a wide margin with a healthy battery, and that with one battery cell shorted it no longer does.

## Learning objectives

By the end of this chapter you will be able to:

1. Perform an FMECA of a CubeSat EPS, rank failure modes by criticality, and identify single-point failures.
2. Design a protection ladder triggered by bus voltage or state of charge, and check that it separates nominal operation from failure cases with margin.
3. Compute the safe-mode energy balance and the time to recover after a deep discharge, in several attitudes.
4. Trace each EPS protection to the operations card that responds to it.
5. Evaluate a design against the ECSS one-string-lost and one-cell-failed rules.

---

## 11.1 What can go wrong

### 11.1.1 EPS FMECA

An FMECA lists, for every item, each way it can fail, the local and end effect of that failure, how it is detected, what the spacecraft does about it, and how severe and how probable it is. ECSS-Q-ST-30 places the FMECA among the dependability analyses a project performs and feeds its results into the critical-items list [ECSS-Q-ST-30]. D4, *Product Assurance and Reliability*, owns the method; this section applies it to EOSAT-1's EPS.

The worksheet ranks each mode on two four-level scales `[ASSUMPTION: engineering judgement, for teaching]`. Severity runs from 1 (negligible) through 2 (degraded mission) and 3 (loss of a mission objective) to 4 (loss of the spacecraft, or a hazard to people or other spacecraft). Probability runs from 1 (extremely remote over the three-year life) to 4 (probable). The criticality number is $CN = S \times P$, and any mode with $CN \ge 6$ or $S = 4$ goes on the critical-items list `[ASSUMPTION: project rule, set in the dependability plan]`.

**Table 11.1** — EOSAT-1 EPS FMECA, abridged (`analysis/ch11_fmeca.py`; full worksheet in `out/ch11_fmeca.json`).

| ID | Item, failure mode | End effect | Detection (telemetry) | On-board response | Card | S | P | CN | After change |
|---|---|---|---|---|---|---|---|---|---|
| F01 | Solar string, open | Generation less one string | String yield 0x014C/D < 70 % | Report only | CTG-009 | 2 | 3 | 6 | 6, retained |
| F02 | Cell shaded or shorted, bypass diode on | String power falls, local maximum | String current, yield | Report only | CTG-009 | 1 | 3 | 3 | 3 |
| F03 | Wings fail to deploy | Orbit-average generation falls to about 10 W | `wing_status` 0x0144 | LEOP abort rules | LEOP-004, CTG-024 | 3 | 2 | 6 | 6, retained |
| F04 | SADA stuck | Wings on fixed-wing duty, about −36 % | Drive angle 0x0133 flat | None | CTG-009 | 2 | 2 | 4 | 4 |
| F05 | MPPT channel fails off | One string lost (8 W for a wing string) | String current zero in sunlight | None | CTG-009 | 2 | 2 | 4 | 4 |
| F07 | Battery cell internal short | Pack becomes 7S; ladder trips every eclipse; charger at 33.6 V puts 4.8 V on each remaining cell | Battery voltage step | UV ladder | CTG-013 | 4 | 2 | 8 | 4 (cell-aware EOCV and ladder) |
| F08 | Battery cell open (CID) | 8S-1P string open, battery lost | Battery current zero | None | EMG-002 | 4 | 1 | 4 | 4, retained |
| F09 | Battery thermal runaway | Loss of spacecraft | Battery temperature 0x0102 | Charge inhibit, heater off above 42 °C | CTG-004, EMG-006 | 4 | 1 | 4 | 4, retained |
| F10 | Battery heater stuck on | Battery over-temperature | Battery temperature rising | FDIR heater off above 42 °C | EMG-006 | 3 | 2 | 6 | 6, retained |
| F11 | Load short downstream of an LCL | Line trips | `oc_trip_flags` 0x010D | LCL, 50 ms | CTG-012 | 2 | 2 | 4 | 4 |
| F12 | Hard short upstream of the LCLs | Battery short circuit, 96 A | Bus collapse | None | EMG-002 | 4 | 1 | 4 | 3 (battery fuse) |
| F13 | Soft short on the bus (80 W) | Battery drained in about 1 h after full shed | Battery current minus line currents | Ladder sheds, cannot clear | CTG-023, EMG-002 | 4 | 1 | 4 | 3 (monitor + limiter) |
| F14 | PDM switch fails open | One load lost | Line status against command | None | CTG-012 | 2 | 2 | 4 | 4 |
| F15 | PDM switch fails closed | Load cannot be shed | Line status against command | Next shed level | CTG-001 | 2 | 2 | 4 | 4 |
| F16 | Bus voltage sensor reads high | Ladder acts late | Bus and battery voltages disagree | SoC stages back up | CTG-023 | 3 | 2 | 6 | 3 (cross-check) |

*[Source: worksheet in analysis/ch11_fmeca.py; effects from Chapters 5, 7, 10 and this chapter; detection and responses from eps.yaml, simulation.yaml, fdir.yaml, monitoring/s12_definitions.yaml; cards from O1 ch. 18. F06 (MPPT short, CN 2) and F17 (separation switch chatter, CN 2) are in the full worksheet.]*

Nine of the seventeen modes are critical items in the baseline; five remain after the changes this volume recommends. Figure 11.1 shows the shift. Two of the five that remain are severity-4 modes with probability 1 that cannot be designed out on a single-string pack (open cell, thermal runaway); a third, the heater stuck on, is mitigated by the 42 °C FDIR rule; and the last two, a lost string and undeployed wings, are retained because the budget closes without the string (Chapter 12) and the LEOP abort rules protect the battery until the wings are resolved.

![Figure 11.1](figures/out/fig_s3_11_1_fmeca.png)

**Figure 11.1** — Criticality matrix of the EOSAT-1 EPS FMECA, (a) baseline and (b) with the changes recommended in Chapters 10 and 11. Shaded cells are critical items ($CN \ge 6$ or severity 4).

### 11.1.2 Failure propagation

A useful way to read the FMECA is by where each failure ends up. Almost every EPS failure mode eventually reduces one of two things: the energy entering the battery per orbit, or the energy the battery can hold. A lost string, a stuck drive, a failed converter and an undeployed wing all reduce the energy in. A failed cell, a capacity fade and a cold battery reduce the energy held. A soft short or a load that fails to switch off raises the energy out. Each of these moves the bus voltage at the end of eclipse downwards, and the protection ladder acts on that voltage. A few failures bypass the ladder: a hard short upstream of the line switches collapses the bus faster than any software can react, an open battery cell disconnects the battery entirely, and a thermal runaway is a hazard on a time scale of seconds. These are the modes the hardware must handle, because fault management software cannot.

### 11.1.3 Detection: what telemetry sees

The FMECA's detection column is a requirement on the telemetry. EOSAT-1 measures the bus and battery voltages, battery current and temperature, string currents for groups A and B, each line's current and status, the over-current trip flags, the solar array drive angle, the wing currents, and on demand the string yields (manual 01_eps.md §4). Two failure modes in Table 11.1 have no dedicated detection in the configuration. A shorted battery cell is visible only as a 3.7 V step in the battery voltage (in the simulator) or a 12.5 % step (physically), with no monitor looking for it. A soft short is visible only as the difference between the battery current and the sum of the line currents, which no monitor computes. Together these gaps are finding S3-DR-21. Both monitors are cheap to add in software, and the recommended changes in Table 11.1 include them.

---

## 11.2 Protection ladders

### 11.2.1 Voltage or state of charge as the trigger

A protection ladder is a set of thresholds, each with an action, ordered so that as the energy left in the battery falls the response broadens. The trigger can be the bus voltage or an estimate of the state of charge. Each has a weakness.

The bus voltage is measured directly and cannot drift with a software estimate. On a battery-clamped bus it follows the battery's open-circuit voltage, so it carries state-of-charge information, but it also carries the $I R$ drop of the battery current and the temperature dependence of the cell resistance, and it is offset if the number of working cells changes. A state-of-charge estimate from coulomb counting corrected by voltage at rest is independent of load and temperature once calibrated, but it can drift, and it depends on knowing the capacity, which fades. Well-protected designs use both: voltage rungs for fast, unambiguous protection, and state-of-charge rungs as a slower backstop, cross-checked so that one failed sensor cannot defeat the ladder (F16 in Table 11.1). EOSAT-1 does exactly this.

### 11.2.2 EOSAT-1's ladder

EOSAT-1's ladder is owned by one block of the configuration, `simulation.yaml eps.bus_protection` and `eps.load_shed`, with literal copies in the FDIR and monitoring files checked against it at start-up (O1 ch. 17 Table 17.6). Its voltage rungs are 28.4 V (under-voltage flag, payload shed), 27.8 V (cooler shed), 27.7 V (EPS safe mode), 27.2 V (transmitter shed), 26.5 V (AOCS line shed), 26.1 V (AOCS safe mode and propulsion shed) and 25.9 V (under-voltage cascade). Its state-of-charge rungs are 30, 20 and 10 % (load-shed stages 1, 2 and 3), plus FDIR rules at 20 % (payload off) and 15 % (EPS safe). Shed lines are restored, one per tick, in reverse order once the bus exceeds 28.9 V (the flag plus a 0.5 V hysteresis).

### 11.2.3 Worked example 11.1: the ladder in state-of-charge terms

**Inputs.** The rungs above; the linear OCV 24.0 + 9.6 SoC V of the 8S pack (eps.yaml); battery resistance 0.05 Ω (config) and 0.32 Ω `[EXTENSION EXT-S3-05]`; the nominal orbit-average load 22.9 W and the continuous-imaging load 46.5 W (power_budget.py `worst` profile); the per-orbit minimum state of charge in nominal operations, 86.86 % at the worst-generation β and 85.25 % at the longest eclipse (power_budget.py, nominal profile, EOL).

**Method.** Invert the OCV line for each rung; repeat for the loaded bus, $V_{bus} = V_{oc} - I R$ with $I = P/V_{oc}$, by bisection (`analysis/ch11_ladder.py`).

**Results.**

**Table 11.2** — EOSAT-1's voltage rungs as states of charge: open circuit and under load (healthy 8S pack).

| Rung | Bus voltage (V) | SoC, open circuit (%) | SoC, 22.9 W, 0.05 Ω | SoC, 22.9 W, 0.32 Ω | SoC, 46.5 W, 0.32 Ω |
|---|---|---|---|---|---|
| UV flag, payload shed | 28.4 | 45.8 | 46.3 | 48.5 | 51.2 |
| Cooler shed | 27.8 | 39.6 | 40.0 | 42.3 | 45.1 |
| EPS safe | 27.7 | 38.5 | 39.0 | 41.3 | 44.0 |
| Transmitter shed | 27.2 | 33.3 | 33.8 | 36.1 | 38.9 |
| AOCS line shed | 26.5 | 26.0 | 26.5 | 28.9 | 31.8 |
| AOCS safe, propulsion shed | 26.1 | 21.9 | 22.3 | 24.8 | 27.7 |
| Under-voltage cascade | 25.9 | 19.8 | 20.3 | 22.7 | 25.6 |
| Auto-restore (flag + 0.5 V) | 28.9 | 51.0 | — | — | — |

*[Source: simulation.yaml eps.bus_protection and eps.load_shed; eps.yaml battery; EXT-S3-05]*

The nominal eclipse minimum, 86.86 % at the worst β, corresponds to an open-circuit bus of 32.34 V, 3.94 V and 41.0 points of state of charge above the under-voltage flag. At the longest eclipse the minimum is 85.25 %, 3.78 V and 39.4 points above. Nominal operations never approach the ladder, which is what the configuration intends: the simulator's nominal profiles show no shed event in twelve orbits (power_budget.py), and its continuous-imaging abuse profile, which drains 1.6 % of the battery per orbit, reaches the flag and sheds as designed (12 shed events in 12 orbits at the worst β).

The load correction matters at the scale of a few points. With the 0.32 Ω of EXT-S3-05 the flag arrives at 48.5 % at nominal load and 51.2 % at the imaging load, against 45.8 % on the open-circuit line. O1 already warns operators of this direction: under load the voltage rungs arrive earlier than the open-circuit table suggests (O1 ch. 17). A cold battery doubles the effect (problem 11.3).

Figure 11.2 draws the ladder against state of charge, with the nominal eclipse band, and adds the two lines that §11.4.2 needs: the 7S pack with one cell shorted, and the simulator's representation of a failed cell.

![Figure 11.2](figures/out/fig_s3_11_2_ladder.png)

**Figure 11.2** — EOSAT-1's bus-voltage protection ladder against state of charge. Healthy 8S pack on the open-circuit line and under a 22.9 W load with $R_0$ = 0.32 Ω; the same pack with one cell shorted (7S); and the simulator's cell-failure model (a fixed −3.7 V offset). The shaded band is the nominal per-orbit range of state of charge.

**Sanity check.** At the flag, $28.4 = 24.0 + 9.6 \times SoC$ gives 45.8 %, the value quoted in the configuration's own comment. Under load the bus must reach each rung at a higher state of charge than on the open-circuit line, and it does for every rung.

### 11.2.4 Shed order and levels

The shed order expresses the mission's priorities in reverse. EOSAT-1 sheds the payload first (the mission can wait), then the cooler (useless without the payload), then the transmitter (the UHF beacon on the unswitched receiver line still reports), then the AOCS line, and propulsion last, because removing the propulsion line in the middle of a burn triggers the on-board burn abort (simulation.yaml comment; manual §2.3). Until a 2026 change, every line shed at one threshold, and because shedding slows the discharge without lifting the voltage, every line went within seconds. The per-line levels now spread the withdrawal over 2.3 V, which is 24 points of state of charge on the open-circuit line, so that each shed has time to show its effect before the next.

One feature of the order is a design-review finding (S3-DR-19). The AOCS line carries the magnetorquers and every attitude sensor as well as the wheels (fault_propagation.yaml comment). Shedding it at 26.5 V, before the AOCS safe-mode rung at 26.1 V, leaves the spacecraft without attitude control, so the safe-mode rung that follows commands a mode that cannot run. In the simulator the AOCS power draw is billed from the mode, so the effect does not appear in the energy balance; on hardware it would leave the arrays at whatever angle they had when the line was shed. The ordering should either keep the AOCS line on until after AOCS safe mode, with only the wheels switched off inside the AOCS, or split the line so that the coarse Sun-pointing sensors and magnetorquers stay powered. Problem 11.1 asks you to propose an order.

### 11.2.5 Hysteresis and restore

A rung that restores its loads at the same voltage at which it shed them would chatter: shedding a load lifts the bus by the $I R$ drop of that load's current, which may be enough to cross back. EOSAT-1 restores every line only when the bus exceeds 28.9 V, the flag plus 0.5 V. On the open-circuit line 0.5 V is 5.2 points of state of charge (problem 11.2), and the restore point, 51.0 %, can be reached only by charging, which is the intended behaviour: loads come back in sunlight, one per tick, in reverse shed order. The ground restores lines commanded off by a shed command or by EPS safe mode; the in-model shed restores only what it shed itself (eps_basic).

---

## 11.3 Safe mode and survival

### 11.3.1 The safe-mode energy balance

The last rungs of the ladder put the spacecraft in a configuration whose only aim is to survive until the ground can act. On EOSAT-1 that is the stage-3 survival configuration at 10 % state of charge: the computer, the receiver, the battery heater at minimal duty and the AOCS in coarse Sun pointing (COARSE_SUN), with the payload, cooler and propulsion lines off and the transmitter at minimal power (fault_propagation.yaml). EPS safe mode at 27.7 V or 15 % is gentler: it sheds the payload and cooler lines and leaves the rest (eps_basic, two lines shed on entry to mode 1).

Whether the spacecraft recovers depends on one inequality: the energy stored in sunlight must exceed the energy drawn in eclipse. Per orbit,

$$\Delta E = \eta_c\,(P_{sun} - P_{load})\,t_{sun} - P_{load}\,t_{ecl}$$

when the sunlit generation $P_{sun}$ exceeds the load, with $\eta_c$ the coulombic efficiency (0.94, eps.yaml). If $P_{sun} < P_{load}$ the battery discharges in sunlight as well, and the balance is negative whatever the eclipse.

### 11.3.2 Worked example 11.2: safe-mode survival and recovery

**Inputs.** Period 94.488 min and eclipse fraction 0.35756 at the worst-generation β [NUMBERS H1.1, H1.6]; $K_{EOL}$ = 267.2 W/m², $K_{BOL}$ = 291.2 W/m² [NUMBERS H2.1, H2.3]; cell areas from eps.yaml. Attitudes: COARSE_SUN points +X at the Sun (aocs.yaml `coarse_sun_mag` comment), so with the SADA tracking the wings face the Sun and the lit area is the two wings plus the +X face, 0.300 m²; tumbling gives a quarter of the one-sided cell area (the Cauchy mean projection, eps_basic `TUMBLING_PROJECTION_FACTOR` 0.25). Loads: survival 6 + 1.5 + 4 W plus the battery heater, either the simulator's orbit-average 0.64 W (warm) or 50 % of 8 W (cold) `[ASSUMPTION, as O1 problem 17.3]`, giving 12.14 W and 15.50 W; EPS safe in the nominal attitude 22.9 − 2.4 = 20.5 W.

**Method.** Per-orbit balance as above; orbits and hours to recover from 10 % (the EMG-002 entry) to 30 % (EMG-002's floor for restoring loads), to 51.0 % (auto-restore) and to 90 % (`analysis/ch11_safe_mode.py`).

**Results.**

**Table 11.3** — Safe-mode and survival energy balance per orbit, and recovery time from 10 % state of charge.

| Attitude, array state | Sunlit generation (W) | Load | $\Delta E$ per orbit (Wh) | 10 → 30 % | 10 → 51 % | 10 → 90 % |
|---|---|---|---|---|---|---|
| Sun-pointing, wings tracking, EOL | 80.16 | survival, warm 12.14 W | +57.85 | 0.35 orbit | 0.71 orbit | 1.38 orbits (2.18 h) |
| Sun-pointing, wings tracking, EOL | 80.16 | survival, cold 15.50 W | +52.76 | 0.38 | 0.78 | 1.52 (2.39 h) |
| Nominal attitude, EOL | 71.09 | EPS safe 20.5 W | +36.57 | 0.55 | 1.12 | 2.19 (3.45 h) |
| Tumbling, wings deployed, EOL | 29.26 | survival, warm | +9.44 | 2.12 | 4.35 | 8.47 (13.3 h) |
| Tumbling, wings deployed, EOL | 29.26 | survival, cold | +4.35 | 4.59 | 9.42 | 18.4 (28.9 h) |
| Tumbling, wings deployed, EOL | 29.26 | EPS safe 20.5 W | −3.22 | from 45.8 % to 10 % in 17.5 h | | |
| Sun-pointing, wings stowed, BOL | 17.47 | survival, warm | −1.76 | from 45.8 % to 10 % in 32.0 h | | |
| Tumbling, wings stowed, BOL | 14.41 | survival, warm | −4.67 | from 45.8 % to 10 % in 12.1 h | | |

*[Source: analysis/ch11_safe_mode.py; out/ch11_safe_mode.json]*

The results separate cleanly into three groups.

- **A Sun-pointing spacecraft with working wings recovers within one to two orbits** from the emergency threshold, even in the cold case. Sun pointing generates more than the nominal nadir attitude (80.16 W against 71.09 W sunlit), because the +X face is fully lit and the wings stay normal to the Sun.
- **A tumbling spacecraft with wings deployed recovers in survival configuration, slowly,** and loses ground if it stays in the gentler EPS safe configuration. With a cold battery needing its heater, recovery from 10 % to 51 % takes 9.4 orbits, about 15 hours, and the margin per orbit is 4.35 Wh: a cold-case heater duty a little higher than assumed, or a transmitter left on, would turn it negative. Tumbling is the case that justifies a deep survival configuration.
- **A spacecraft with stowed wings cannot sustain even the survival load,** whether it tumbles or points +X at the Sun. The LEOP sequence therefore deploys the wings early and sets abort rules on state of charge (O1 ch. 14; Chapter 12, WE12.2).

**Check against the simulator.** The production EPS and TCS models, driven from 12 % state of charge in the survival configuration with the AOCS billed at 4 W (`analysis/ch11_sim_failure_runs.py`), reach 30 % after 0.20 orbits, 45.8 % after 0.38 and 51 % after 0.43, at a mean load of 12.96 W. The harness can only use the nominal-attitude sun vector, so its generation is the 71.09 W sunlit case, and it starts in sunlight, so it recovers faster than the per-orbit average: the instantaneous charge rate in sunlight, 0.94 × (71.1 − 13.0) W = 54.6 W, adds 20 points in 0.37 h. The closed form for the same attitude and load gives 0.41 orbits from 10 to 30 % when averaged over whole orbits. Figure 11.3a shows the trace.

![Figure 11.3](figures/out/fig_s3_11_3_recovery.png)

**Figure 11.3** — (a) Simulated recovery of EOSAT-1 from 12 % state of charge in the survival configuration (production EPS and TCS models, EOL, worst β, nominal-attitude generation), with the EMG-002 thresholds and the restore level. (b) The nominal profile with string group A lost: the battery settles into a lower but steady daily cycle.

### 11.3.3 Recovery from deep discharge

The time to recover sets two operational rules. EMG-002, O1's total power failure card, restores no load until the state of charge exceeds 30 % (O1 ch. 19); Table 11.3 shows that a Sun-pointing spacecraft crosses 30 % in under half an orbit, so the rule costs little time and protects against restoring loads into a battery that is still recovering from a temporary condition such as a cold soak. The auto-restore at 28.9 V brings shed loads back at about 51 %, about three-quarters of an orbit after a deep discharge in Sun pointing.

Recovery has one hazard that the energy balance does not show. Stage 2 of the SoC-driven shed, at 20 %, sets the heater duty to zero, and stage 3 at 10 % restores only a 10 % duty (fault_propagation.yaml). A battery that cools in eclipse with its heater off and is then charged at the full array surplus when the Sun returns, up to 68 W in Sun pointing, is being charged with its temperature unknown to the charge controller unless the controller reads it. If the battery has fallen below 0 °C, that charge risks lithium plating (Chapter 6). This is finding S3-DR-20. Either the battery heater must keep its thermostat in stages 2 and 3, or the charge controller must inhibit charge below 0 °C independently of the FDIR stage. The second gives wider protection, because it protects against every path to a cold battery.

### 11.3.4 Negative energy balance in sunlight

When generation in sunlight falls below the load, the battery discharges continuously and the ladder runs to the bottom. On EOSAT-1 this happens with the wings stowed (any attitude), with total array loss, and with a soft short (Chapter 10). The time available is the energy above the threshold divided by the net drain. With all arrays lost and the survival load, the battery falls from the under-voltage flag (45.8 %) to the EMG-002 threshold (10 %) in 2.95 h warm and 2.31 h cold (problem 11.8). EOSAT-1's five stations give 3.38 passes per orbit on average (power_budget.py contact analysis), so a total array loss would normally be seen at a pass long before the emergency threshold; the longest gaps between passes, which this chapter has not computed, set the worst case.

---

## 11.4 Fault-tolerance rules

ECSS-E-ST-20C Rev.2 asks that the power budget close with a system margin of at least 5 % at acceptance review when computed with one solar string lost and one battery cell failed (§5.2.2.2), and that the battery tolerate a single cell failure (§5.6.2) [ECSS-E-ST-20]. These two rules test different things: the first tests the energy balance, the second tests whether the protections still separate normal operation from failure when the battery has changed.

### 11.4.1 One string lost

**Worked example 11.3a: the string-loss case.** Chapter 12 computes the budget with one 18-cell wing string lost (0.0543 m², the largest single-string contribution because a wing string is lit for the whole sunlit arc): generation falls by 8.02 W to 37.65 W, and the nominal margin stays above the 5 % rule by a wide margin (Chapter 12, WE12.6).

The simulator's failure injection removes much more: `solar_array_partial` on string group A removes the +X, +Y and +Z faces and the whole +Y wing, half the array. The production models with that injection (`analysis/ch11_sim_failure_runs.py`) give an orbit-average generation of 23.20 W against a nominal load of 20.72 W (without the commanding duty), and the battery settles into a steady daily cycle with per-orbit minima between 84.1 and 85.2 % over 16 orbits, with no shed event and a minimum bus of 32.03 V (Figure 11.3b). EOSAT-1 survives the loss of half its array in nominal operations, with the payload in standby. The margin is thin: the full nominal profile, with its commanding duty and HIGH-tier dumps, bills 22.86 W, 2.14 W more than this run, and imaging would not be sustainable.

The string-yield monitors are the detection for this case. Each reports the yield of its string group against the yield expected for its illumination, and a yield below 70 % raises an event but takes no action (monitoring/s12_definitions.yaml; O1 ch. 18). Losing one wing string from group B leaves 65.9 % of the group's orbit-average output (problem 11.6), so the 70 % threshold catches the loss of a single wing string. It would not catch a body-face string, whose share of its group's output is smaller.

### 11.4.2 One cell failed

Here EOSAT-1's design, as configured, falls short of the rule.

**Worked example 11.3b: one cell shorted.** **Inputs.** The ladder of Table 11.2; the 8S-1P pack with a linear OCV of 3.0 to 4.2 V per cell (eps.yaml 24.0 to 33.6 V); a shorted cell leaves seven cells in series, each at the same state of charge, so the pack OCV becomes seven-eighths of the healthy value; the simulator's model subtracts a fixed 3.7 V instead (eps_basic). Nominal per-orbit minimum 86.86 % (worst β) and 85.25 % (longest eclipse).

**Results** (`analysis/ch11_ladder.py`).

**Table 11.4** — The ladder with one cell shorted: state of charge at each rung, physical (7S) and as simulated.

| Rung | Bus (V) | Healthy 8S (%) | 7S, one cell shorted (%) | Simulator model, −3.7 V (%) | Cell-count-aware rung for 7S (V) |
|---|---|---|---|---|---|
| UV flag, payload shed | 28.4 | 45.8 | 88.1 | 84.4 | 24.85 |
| Cooler shed | 27.8 | 39.6 | 81.0 | 78.1 | 24.32 |
| EPS safe | 27.7 | 38.5 | 79.8 | 77.1 | 24.24 |
| Transmitter shed | 27.2 | 33.3 | 73.8 | 71.9 | 23.80 |
| AOCS line shed | 26.5 | 26.0 | 65.5 | 64.6 | 23.19 |
| AOCS safe, propulsion shed | 26.1 | 21.9 | 60.7 | 60.4 | 22.84 |
| Under-voltage cascade | 25.9 | 19.8 | 58.3 | 58.3 | 22.66 |

*[Source: analysis/ch11_ladder.py; simulation.yaml eps.bus_protection; eps.yaml battery]*

Three consequences follow. Items 1 and 3 make up finding S3-DR-01 and item 2 is finding S3-DR-18 (Appendix E).

1. **The ladder fires every orbit.** With seven cells the under-voltage flag sits at 88.1 % state of charge. The nominal eclipse ends at 86.86 % (worst β), where the 7S bus reads 28.30 V, below the 28.4 V flag. The payload is shed in every eclipse and restored in every sunlit arc, about fifteen times a day. At the longest eclipse the bus reaches 28.16 V. With the recommended 4.0 V per cell end of charge, a full 7S pack reads only 28.0 V, below the flag even at full charge (NUMBERS H7.3).
2. **The simulator understates the effect.** Its fixed 3.7 V offset puts the flag at 84.4 % instead of 88.1 %, so at the nominal minimum its bus reads 28.64 V, 0.24 V above the flag. Driven with the cell-failure injection from 90 % (`analysis/ch11_sim_failure_runs.py`, nominal profile without the commanding duty), the production models show no under-voltage event in four orbits and a minimum bus of 28.77 V. A student who injects `bat_cell` in the simulator will see a battery that is merely closer to the flag, while a real 7S pack would cycle the payload every orbit. The offset is correct only at one state of charge, the one where seven-eighths of the OCV is 3.7 V less than the whole: $V_{oc}/8 = 3.7$ V, which is 29.6 V or 58.3 % on the linear line; above that state of charge, where the pack spends its whole nominal life, the offset is too small.
3. **The charger overcharges the remaining cells.** If the charge controller holds the pack at 33.6 V with seven working cells, each cell is driven to 4.80 V, well above the 4.2 V safe maximum of the cell datasheet [GS-cell]. At the recommended 32.0 V it is 4.57 V. Overcharge of a lithium-ion cell is a thermal-runaway initiator (Chapter 7). The cell datasheet lists a current interrupt device and a vent [GS-cell]; whether the BPX's electronics cut charge on a single cell's over-voltage is not established by this volume's sources, so the requirement must be placed explicitly on the battery and its BMS.

ECSS-E-ST-20 asks for one-cell-failure tolerance (§5.6.2e, NUMBERS H7.3) [ECSS-E-ST-20]. EOSAT-1 tolerates a shorted cell in its energy budget (Chapter 12: 87.5 Wh is still more than six times the eclipse energy) but not in its protection logic or its charge control. The options below can be combined.

- **A cell-count-aware ladder and end-of-charge voltage.** The BMS detects the shorted cell (its voltage collapses while the others hold) and the fault management scales every voltage rung and the EOCV by 7/8 (Table 11.4, last column; the flag becomes 24.85 V and the EOCV 29.4 V). This keeps the ladder in state-of-charge terms where it was designed. It needs per-cell voltage telemetry, which the 8S pack's BMS has for balancing (manual §7), and a software change.
- **State-of-charge triggers for the upper rungs.** Moving the under-voltage flag and the first shed levels to state-of-charge rungs, keeping only the lowest voltage rungs as hardware backstops, makes the ladder insensitive to cell count. It depends on a capacity estimate that the BMS must update after the failure.
- **A cell bypass device.** A bypass across each cell (or each cell pair) converts an open-circuit failure into a controlled short; it handles the open cell (F08), but not the overcharge problem of the shorted cell, which still needs a cell-count-aware EOCV.
- **A 4S-2P pack.** Chapter 7 traded this: two strings in parallel at half the voltage would survive an open cell and halve the effect of a shorted one on the string, but a 14.4 V bus is incompatible with EOSAT-1's 28 V units.

The recommended change is the first, with the per-cell over-voltage cut-off in the BMS as an independent hardware layer. Open question 3 of PLAN.md asks the author to rule.

### 11.4.3 Over-consumption of a load

The third fault-tolerance case is a load that draws more than its allocation without tripping its protection: a payload short below its 2.5 A trip, a heater stuck on, a unit that fails to switch to standby. The energy balance absorbs it if the margin is large enough, and the ladder sheds it if not. EOSAT-1's nominal margin of 22.2 W per orbit average at EOL (simulator, worst β) absorbs any single unit drawing its full rating continuously except the cooler and the AOCS in fine pointing, each of which adds up to 15 W. The ladder handles the rest, provided the faulty load is on a switchable line that comes early in the shed order. A fault on the propulsion line would be shed last, and a fault upstream of the line switches would not be shed at all (Chapter 10, WE10.3).

---

## 11.5 EOSAT-1's ladder and its cards

Every on-board protection has an operations card that responds to it or backs it up. The card does three things the spacecraft cannot: it confirms what happened from more telemetry than the trigger used, it decides when to restore loads, and it decides whether the trigger was a symptom of something the spacecraft does not monitor.

**Worked example 11.4: the card trace.**

**Table 11.5** — EOSAT-1's power protections and the O1 cards behind them.

| On-board protection | Trigger | O1 card | What the card adds | Design value behind the threshold |
|---|---|---|---|---|
| UV flag, per-line shed | Bus 28.4, 27.8, 27.2, 26.5, 26.1 V | CTG-001 Under-voltage load shed | Branch rows at the same levels, so the ground can shed one level ahead; points the arrays at the Sun | 41 points of state of charge above the nominal eclipse minimum (Table 11.2) |
| EPS safe mode | Bus 27.7 V or SoC 15 % | CTG-005 EPS safe mode | Restores loads only after recovery; checks for array or battery cause | Below the per-line sheds, above the SoC stages |
| SoC stages 1 to 3 | SoC 30, 20, 10 % | CTG-023 Progressive load shed | Handles a slow discharge that does not cross a voltage rung quickly | Backstop to the voltage ladder (sensor cross-check, F16) |
| String-yield monitors | Yield < 70 %, report only | CTG-009 Solar array degradation | Decides whether a weak string matters this season | One wing string lost gives 65.9 % on group B (problem 11.6) |
| LCL trip | Line current above trip, 50 ms | CTG-012 Overcurrent response | Leaves the line off until the cause is known; resets the flag | Trip levels of Chapter 10, Table 10.1 |
| None (no dedicated monitor) | Battery voltage step | CTG-013 Battery cell failure | Recognises the step, re-plans with a smaller battery | 7S ladder of Table 11.4; cell-aware changes recommended |
| Panel current zero in sunlight | Current, 60 s | CTG-024 Solar panel loss response | Re-budgets with the lost face | −Y body panel loss costs 2.63 W (problem 11.5) |
| SoC stage 3, critical event | SoC 10 % | EMG-002 Total power failure | Survival configuration within 60 s; no restore below 30 % | Recovery times of Table 11.3 |

*[Source: O1 ch. 17 Table 17.6, ch. 18 §18.3, ch. 19 §19.2; simulation.yaml; fdir.yaml; monitoring/s12_definitions.yaml]*

![Figure 11.4](figures/out/fig_s3_11_4_cards.png)

**Figure 11.4** — Each EOSAT-1 power protection and the O1 card that responds to it or backs it up. The cell failure has a card but no on-board monitor.

The trace exposes gaps. The cell failure has a card but no on-board detection, so CTG-013 relies on an operator noticing a voltage step in a pass. And the soft short of Chapter 10 has neither a monitor nor a dedicated card; it would reach the operator as CTG-001 and CTG-023 in sequence, with the cause invisible unless someone compares the battery current with the sum of the line currents. Both gaps are closed by the two monitors recommended in §11.1.3, and the corresponding card triggers would be added to CTG-013 and to a new step in CTG-023.

---

## Summary

- The EOSAT-1 EPS FMECA has seventeen failure modes; nine are critical items in the baseline and five after the recommended changes. The modes that bypass the protection ladder (hard short upstream of the switches, open battery cell, thermal runaway) need hardware protection.
- The voltage ladder sits 41 points of state of charge below the nominal eclipse minimum with a healthy pack. Under load the rungs arrive 2.7 points earlier with $R_0$ = 0.32 Ω at nominal load and 5.4 points earlier at the imaging load.
- Shedding the AOCS line before AOCS safe mode removes the sensors and actuators that safe mode needs; the order or the line grouping should change.
- A Sun-pointing spacecraft with working wings recovers from 10 % to 51 % state of charge within an orbit; tumbling with a cold battery takes about 15 hours; with stowed wings no attitude sustains the survival load.
- Stage 2 of the SoC shed turns the battery heater off; the charge controller must inhibit charge on temperature independently, or a cold battery will be charged at up to 68 W of surplus.
- With one cell shorted, the 7S pack puts the under-voltage flag at 88.1 % state of charge, above the nominal eclipse minimum, so the payload is shed every orbit, and a charger held at 33.6 V drives the seven remaining cells to 4.80 V each. The simulator's fixed −3.7 V model places the flag at 84.4 % and shows no shed. A cell-count-aware ladder and end-of-charge voltage, with a per-cell over-voltage cut-off in the BMS, is the recommended fix.
- Each on-board protection has an O1 card; the cell failure and the soft short need on-board monitors to complete the chain.

---

## Problems

**11.1 Shed order.** Propose a shed order for EOSAT-1 that keeps attitude control until after AOCS safe mode, assuming the AOCS line can be split into a wheels line and a sensors-and-magnetorquers line. Give a level for each line and check that the levels are monotonic in state of charge.

**11.2 Hysteresis.** How many points of state of charge does EOSAT-1's 0.5 V restore hysteresis represent on the open-circuit line?

**11.3 Cold battery.** At 0 °C the pack resistance is assumed to double to 0.64 Ω `[ASSUMPTION]`. At what state of charge does the loaded bus reach the 28.4 V flag at the nominal 22.9 W? Compare with 0.32 Ω.

**11.4 Soft-short detection time.** An 80 W soft short appears at 90 % state of charge. Using Chapter 10's WE10.3, how long before the under-voltage flag? How much sooner would an unaccounted-current monitor with a 0.2 A threshold detect it?

**11.5 Lost body panel.** CTG-024 responds to the loss of a body panel. Compute the orbit-average generation lost if the −Y body panel fails (EOL, worst β) and the margin that remains against the 22.9 W nominal load.

**11.6 String-yield threshold.** Compute the orbit-average output of string group B (−Y wing, −Y face, −X face; EOL, worst β) and its yield after one 18-cell wing string is lost. Does the 70 % monitor catch it?

**11.7 Ladder for 7S operation.** Scale the four named bus-protection levels (28.4, 27.7, 26.1, 25.9 V) for operation with one shorted cell, so that they fall at the same states of charge as on the healthy pack.

**11.8 Time to EMG-002 with arrays lost.** With all arrays lost and the survival load (12.14 W warm, 15.50 W cold), how long does the battery take to fall from the under-voltage flag (45.8 %) to 10 %?

### Answers

11.1 Open: one consistent answer is payload 28.4, cooler 27.8, transmitter 27.2, wheels 26.5, AOCS safe 26.1 (sensors and magnetorquers kept), propulsion 26.1, with the sensors line never shed by voltage.
11.2 5.2 points.
11.3 51.1 % at 0.64 Ω, against 48.5 % at 0.32 Ω.
11.4 46 minutes to the flag; the monitor sees 2.4 A or more of unaccounted current at once, so detection takes as long as the monitor's filtering time, a few seconds, against 46 minutes for the ladder.
11.5 2.63 W; 20.1 W of margin remains.
11.6 23.5 W; 65.9 %, so yes.
11.7 24.85, 24.24, 22.84 and 22.66 V.
11.8 2.95 h warm, 2.31 h cold.

*[Source: analysis/ch11_problems.py; out/ch11_problems.json]*

---

## References

- [ECSS-E-ST-20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022. https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/
- [ECSS-Q-ST-30] ECSS, *Space product assurance — Dependability*, ECSS-Q-ST-30C Rev.1, 15 February 2017. https://ecss.nl/list-of-published-ecss-standards-long/
- [Jacklin2019] Jacklin, S. A., *Small-Satellite Mission Failure Rates*, NASA/TM-2018-220034, 2019. https://ntrs.nasa.gov/citations/20190002705
- [Langer2016] Langer, M. & Bouwmeester, J., "Reliability of CubeSats — Statistical Data, Developers' Beliefs and the Way Forward", Small Satellite Conference, 2016. https://digitalcommons.usu.edu/smallsat/2016/TS10AdvTech2/4
- [GS-cell] GomSpace A/S, *NanoPower Battery 3500 mAh Datasheet*, DS 1076871 rev. 1.0.0, 2026.
- [O1] Newland, F., *Spacecraft Mission Operations*, open space book series O1, CC BY 4.0.
- EOSAT-1 configuration: `sim/configs/eosat1/simulation.yaml` (eps.bus_protection, eps.load_shed), `subsystems/fdir.yaml`, `fdir/fault_propagation.yaml`, `monitoring/s12_definitions.yaml`, `subsystems/aocs.yaml`, manual `01_eps.md`; simulator `smo_simulator/models/eps_basic.py`, `sim/tools/power_budget.py`.
