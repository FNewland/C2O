# Chapter 12 — Energy balance and power budgets through the mission

> **Recommended background.** Chapter 2 (orbit-average generation), Chapter 7 (battery sizing), Chapter 11 (safe mode and the fault-tolerance rules). D1, *Concurrent Spacecraft Design*, chapter 8 (mode budgets and the margin policy of its Table 8.4) [D1]; ECSS-E-ST-20C Rev.2 §5.2 [ECSS-E-ST-20]; GSFC-STD-1000 Rev. I, Table 1.06-1 [GSFC-STD-1000I].

Every design decision in the earlier chapters ends up as a line in one table: the power budget. It says, for each operating mode and each mission phase, how much energy the spacecraft generates in an orbit, how much it uses, and how much is left as margin. It is the document a review board reads first, the one a change request must re-run, and the one operations inherits as the source of its planning constraints. This chapter builds EOSAT-1's budget three ways (a spreadsheet of unit powers and duty cycles, the closed-form generation model of Chapter 2, and the simulator's time-stepped closure tool) and shows that they agree to a few per cent. It then follows the budget through the mission from separation to end of life, derives the sustainable duty of the power-hungry imaging mode, tracks the budget through seasons and ageing, and applies the ECSS failure case.

## Learning objectives

By the end of this chapter you will be able to:

1. Build mode-based power and energy budgets that meet ECSS-E-ST-20 §5.2, and apply phase-dependent margins in the ECSS, GSFC and D1 conventions.
2. Compute the per-orbit energy balance for each mission phase, from LEOP to end of life.
3. Derive the sustainable duty cycle of a power-hungry mode and identify which constraint binds first.
4. Track the budget through β seasons and array ageing, and identify the sizing case.
5. Reconcile a spreadsheet budget, a closed-form model and a time-stepped simulation, and explain their differences.

---

## 12.1 Power and energy budgets

### 12.1.1 Peak and average

A power budget has two halves. The **peak power** half lists the largest simultaneous draw in each mode and checks it against what the bus, the converters, the battery's discharge rate and the distribution can deliver (Chapters 9 and 10). The **energy** half integrates power over an orbit and checks that the battery ends each orbit where it started, with margin. On a spacecraft with a battery-clamped bus and an array sized for orbit average, the energy half sizes the array and the battery; the peak half sizes the hardware between them.

EOSAT-1's peak draw, with every line at its worst-case power at once, is 148.0 W (Chapter 10, Table 10.1; 80.0 W with the former 14 W propulsion line). No mode ever does that: an iodine arc and the imaging chain are never on together, and the cooler is on for 1300 s of an imaging orbit. The energy budget is what governs the design, and this chapter is about it.

### 12.1.2 Mode tables

A mode table lists each unit, its power in each mode, and the fraction of the orbit it spends in that mode. The orbit-average load in a mode is

$$\bar P_{load} = \sum_k P_k\,d_k$$

where $d_k$ is the duty of unit $k$. The duty of a unit is not always a design choice: the transmitter's duty follows from the ground-station passes and the operations concept, and a heater's from the thermal design. A good budget takes those duties from the analyses that own them. An open undergraduate treatment of mode tables for CubeSats, with the same vocabulary, is Zhu's guide [Zhu-CubeSat].

### 12.1.3 Margins and their definitions

Margins are where the standards disagree most, and where reviewers most often talk past each other. Several definitions are in use, and the same spacecraft gives a different number with each.

- **GSFC**: margin = (available − estimated)/available, against end-of-life capability. GSFC-STD-1000I Table 1.06-1 asks for more than 25, 20, 15, 10 and 5 % at pre-Phase A, A, B, C and D [GSFC-STD-1000I].
- **Load-referenced**: margin = (available − estimated)/estimated, which is the form of a system margin added on top of a load estimate. D1's Table 8.4 applies its system margins (20, 10, 5, 0 % by phase) this way to mass, and the same convention is common for power [D1].
- **Ratio**: available/estimated. The simulator's closure tool fails its CI gate below 1.10 (power_budget.py `--min-margin-ratio`), and the mission planner warns when an orbit's imaging would bring the ratio below it (manual 01_eps.md §3.2).

ECSS-E-ST-20C Rev.2 asks for a system margin of at least 5 % at acceptance review, with the budget computed with one solar string lost and one battery cell failed (§5.2.2.2) [ECSS-E-ST-20]. ECSS-E-ST-10 leaves the margin policy to agreement between customer and supplier [ECSS-E-ST-10], so a project must state which definition its numbers use. Problem 12.2 computes EOSAT-1's nominal margin both ways: 49.9 % in the GSFC form and 99.7 % in the load-referenced form. Both are correct.

### 12.1.4 Maturity margins on the load

The margins above are system margins. Below them sits a second layer that D1 applies to mass and that transfers directly to power: each unit's estimate carries a maturity margin that reflects how well its power is known, 5 % for a flown unit used unmodified, 10 % for a minor modification and 20 % for a new design (D1 Table 8.4) [D1]. The current best estimate (CBE) plus the maturity margins gives the maximum expected value (MEV), and the system margin is then taken against the MEV.

For EOSAT-1 the classes might be assigned as follows `[ASSUMPTION, for illustration]`: computer and receivers 5 % (flown COTS units at datasheet power); AOCS suite, payload standby and transmitter 10 % (mode-dependent or duty-dependent estimates); battery heater 20 % (a duty from a thermal model not yet correlated with test). The nominal load then grows from a CBE of 22.87 W to an MEV of 24.82 W, an 8.5 % allowance, and the GSFC margin against 45.67 W falls from 49.9 % to 45.7 %. Adding D1's 20 % Phase A system margin on top gives 29.78 W and a GSFC margin of 34.8 %, still above GSFC's 25 % pre-Phase A threshold (`analysis/ch12_budget.py`). The two layers compound, as D1 shows for mass, and a Phase A budget that closed only before them would not have closed at all.

The heater is the instructive line. Its CBE is small, 0.37 W, because the thermostat rarely operates in the nominal attitude at the worst β; but in the quiescent profile at the same β the simulator bills 0.56 W, and at the longest eclipse 0.64 W (power_budget.py). A 20 % margin on 0.37 W does not cover that spread. Duty-cycled loads whose duty comes from another subsystem's model deserve a margin based on the range of that model's cases.

---

## 12.2 Budgets through the mission

### 12.2.1 Worked example 12.1: the nominal budget

**Inputs.** Unit powers from eps.yaml (computer and PDU housekeeping 6 W, S-band and UHF receivers 1.5 W, payload standby 2.4 W) and aocs.yaml (NOMINAL 9 W). Transmitter orbit average 3.60 W and battery-heater orbit average 0.37 W from the simulator's contact and thermal analysis (power_budget.py, nominal profile, worst β, EOL), as the O1 number log does [NUMBERS H4.3]. The transmitter figure combines a pass duty of 0.332 (passes plus the 300 s auto-transmit hold, from the propagator and the five stations), LOW-tier commanding for 25 % of the time outside passes, and HIGH-tier dumps on passes above 30° elevation.

**Table 12.1** — EOSAT-1 nominal mode budget, spreadsheet route (`analysis/ch12_budget.py`).

| Unit | Power when on (W) | Duty | Orbit average (W) | Source |
|---|---|---|---|---|
| Computer + PDU housekeeping | 6.0 | 1 | 6.00 | eps.yaml `obc_power_w` |
| S-band Rx + UHF beacon Rx | 1.5 | 1 | 1.50 | eps.yaml |
| AOCS suite, NOMINAL | 9.0 | 1 | 9.00 | aocs.yaml |
| Payload standby | 2.4 | 1 | 2.40 | eps.yaml |
| S-band transmitter | 5 / 11 | contact analysis | 3.60 | power_budget.py |
| Battery heater | 8.0 | thermal analysis | 0.37 | power_budget.py (TCS) |
| **Total** | | | **22.87** | simulator: 22.86 W |

*[Source: eps.yaml; aocs.yaml; power_budget.py nominal profile, worst β, EOL (analysis/out/ch12_power_budget_eol.json)]*

Against the EOL orbit-average generation at the worst-generation β, 45.67 W from the closed form [NUMBERS H3.2], the nominal budget has a GSFC margin of 49.9 %, a ratio of 2.00 and a surplus of 35.91 Wh per orbit. The simulator gives 45.07 W, 22.86 W and 34.97 Wh. Every GSFC phase threshold is met with room: the largest load that still meets the Phase D threshold (> 5 %) is 43.39 W, and the pre-Phase A threshold (> 25 %) 34.25 W (`analysis/ch12_budget.py`).

**Sanity check.** The configured manual's mode table still quotes about 29 W for nominal operations (01_eps.md §3), a figure that predates the move of the AOCS to mode-dependent billing and the transmitter to its contact-derived duty; the configuration's own power_budget.py gives 22.9 W, and the O1 number log uses it (finding S3-DR-04, Appendix E). This chapter uses 22.9 W.

### 12.2.2 Launch and LEOP

Between separation and wing deployment EOSAT-1 lives on its battery and five body panels with 0.198 m² of cells. For the first 30 minutes a hardware separation timer holds every switchable line off, so only the computer and receiver draw (7.5 W). After that the AOCS detumbles at 4 W and the transmitter keys up on passes. Until the wings are out, the spacecraft either tumbles or, once COARSE_SUN is available without wheels (LEOP-005), points its +X face at the Sun with the magnetorquers.

**Worked example 12.2: the LEOP battery clock.** **Inputs.** Initial state of charge 90 % (simulation.yaml `eps.initial.soc_pct`); LEOP load 13.16 W (computer 6, receiver 1.5, AOCS DETUMBLE 4 W, transmitter 5 W at the 0.332 pass duty); battery heater idle (the battery starts at 15 °C, above the 5 °C thermostat point); BOL generation, eclipse fraction 0.35756; tumbling generation from the Cauchy mean projection (a quarter of 0.198 m²) and +X Sun-pointing generation from the 0.060 m² +X face. Abort threshold 50 % state of charge (O1 ch. 14, LEOP-002).

**Results** (`analysis/ch12_phases.py`).

- Tumbling, stowed: 9.26 W orbit-average generation against 13.16 W; the battery loses 6.22 Wh per orbit and reaches the 50 % abort threshold after 6.4 orbits, 10.1 h.
- +X Sun-pointing, stowed: 11.23 W; −3.31 Wh per orbit; 12.1 orbits, 19.0 h.
- No generation at all (a spin about an axis that keeps the cells edge-on, or a failed separation-switch circuit holding the arrays off): 3.04 h from 90 to 50 %.
- Wings deployed and Sun-pointing: 56.13 W; +63.16 Wh per orbit. The battery is full again within the first orbit.

O1's LEOP sequence brings the wing deployment and Sun acquisition forward if the state of charge falls below 50 % (O1 ch. 14). The analysis gives that rule its basis: the tumbling clock of about ten hours is long enough for several passes, the no-generation clock of three hours is not, and a spacecraft that has not deployed its wings within the first day has lost a large part of its margin against a further failure.

**Check.** The simulator's tumbling branch uses the same 0.25 projection factor (eps_basic `TUMBLING_PROJECTION_FACTOR`), so the tumbling figure is consistent with what an instructor sees in a LEOP scenario. The per-orbit balance with the charge efficiency (−6.22 Wh) and the simple balance (−6.14 Wh) differ only slightly here, because the sunlit surplus is small.

### 12.2.3 Commissioning

Commissioning switches on and tests each unit, including the imaging chain, at the beginning of life. The simulator's BOL run of the imaging profile (three captures per orbit) gives 49.12 W of generation against 26.47 W of load at the worst β, a per-orbit balance of +32.63 Wh with the charge efficiency (power_budget.py `--bol`). Commissioning is the most comfortable phase in energy terms; its constraints come from thermal and pointing tests. The one power-specific activity is COM-001, the power checkout that establishes the in-orbit baseline against this chapter's predictions (Chapter 15).

### 12.2.4 Routine operations and imaging

**Worked example 12.3: the imaging-orbit budget.** In the simulator's imaging profile, each orbit carries three 120 s capture windows in FINE_POINT, with the payload in its 5.5 W imaging mode, and the FPA cooler runs from 300 to 1600 s of the orbit (power_budget.py). The increments over the nominal budget are:

**Table 12.2** — Orbit-average increments of the imaging and manoeuvre profiles over the nominal budget (`analysis/ch12_budget.py`).

| Increment | Orbit average (W) |
|---|---|
| AOCS FINE_POINT during captures (+6 W × 0.0635 of the orbit) | 0.381 |
| Payload imaging during captures (+3.1 W) | 0.197 |
| FPA cooler, 1300 s per orbit at 15 W | 3.440 |
| Battery heater off (cooler and FINE dissipation keep the battery warm) | −0.370 |
| **Nominal + three captures** | **26.52** (simulator 26.47) |
| Iodine thruster arc, 27.1 Wh per orbit (warm-up, ignition, 20 min at 60 W, standby) | 17.21 |
| Transmitter at 35 % commanding duty | 0.340 |
| Battery heater off | −0.370 |
| **Manoeuvre orbit, one arc** | **40.05** (simulator 39.2, S5 Chapter 10) |
| *Former module: catbed 1200 s at 12 W, valves, 32 s burn* | *manoeuvre orbit 25.83 (simulator 25.82)* |

*[Source: power_budget.py profile timelines; eps.yaml; aocs.yaml; prop.yaml; simulation.yaml; S5 Chapter 10 for the 27.1 Wh arc]*

The cooler dominates the imaging increment: it costs six times as much as the extra pointing and the payload together. Any reduction of the imaging budget would start with the cooler's on-time. With three captures per orbit the GSFC margin is 41.9 % and the surplus 30.16 Wh per orbit.

### 12.2.5 Manoeuvres

**Worked example 12.4: a manoeuvre orbit.** Since 4 December 2026 the propulsion line carries the iodine thruster: 60 W while firing, a 20 W reservoir heater and 2 W of power-unit standby, 82 W in all (`simulation.yaml` `eps.line_power_w.prop`). One 20-minute arc per orbit, with its warm-up and ignition, costs 27.1 Wh (S5 Chapter 10), an orbit average of 27.1 × 3600 / 5669.3 = 17.21 W. Table 12.2 gives the manoeuvre orbit: 40.05 W, 17.18 W above nominal. At EOL and the worst β the generation/load ratio is 1.14, the GSFC margin 12.3 % and the surplus 8.85 Wh per orbit (`analysis/ch12_budget.py`); S5's simulator run gives 39.2 W and 1.15. The disposal campaign flies an arc on every orbit for 30 days, so this is a sustained case, not an occasional one: it is the tightest routine profile in Table 12.3 after continuous imaging, and the operations rule must keep imaging and the cooler off arc orbits (S3-DR-27; D4-DR-16). The former monopropellant module cost 2.96 W above nominal (a 20-minute catalyst-bed preheat and a 32 s burn), and propulsion then constrained only the schedule.

### 12.2.6 Safe mode

Chapter 11 computed the safe-mode balance. In the Sun-pointing survival configuration at EOL the per-orbit balance is +57.85 Wh, and the battery recovers from 10 % to 90 % in under two orbits (Chapter 11, Table 11.3). The budget implication is that safe mode is not a sizing case for EOSAT-1 so long as the wings are deployed and the drive tracks; the tumbling cases are, and they are covered by the survival configuration's lower load.

### 12.2.7 End of life and passivation

At end of life EOSAT-1 lowers its perigee with its propulsion and is then passivated: its energy sources are made safe so that a later failure cannot cause a break-up. For the EPS, passivation means disconnecting the battery from the bus or discharging it to a safe state and preventing the arrays from recharging it, while leaving the receiver powered from the array in sunlight for as long as the ground needs to command the final steps. L2, *Space Sustainability*, owns the requirement; Chapter 15 describes the sequence. The energy cost is small: two passes of commanding with only the computer and receiver on, about 2 h at 7.5 W, is 15 Wh (problem 12.7). The design implication is a switch that can isolate the battery and a path that keeps the receiver alive on array power alone, which the configuration's battery-clamped bus does not have, because with the battery disconnected the bus voltage would follow the array. The main-bus limiter proposed in Chapter 10 would provide the isolation; a small linear or shunt regulator to hold the bus within the receiver's input range on array power would complete it. This is finding S3-DR-22 (Appendix E).

### 12.2.8 The phase table

**Table 12.3** — EOSAT-1 per-orbit energy balance by mission phase (worst-generation β; charge efficiency 0.94 applied to the stored surplus; simple balance $(\bar P_{gen} - \bar P_{load})\,T$ in brackets) (`analysis/ch12_phases.py`).

| Phase | Generation (W) | Load (W) | Balance per orbit (Wh) |
|---|---|---|---|
| LEOP, stowed, tumbling (BOL) | 9.26 | 13.16 | −6.22 (−6.14) |
| LEOP, stowed, +X to Sun (BOL) | 11.23 | 13.16 | −3.31 (−3.05) |
| LEOP, wings deployed, Sun-pointing (BOL) | 56.13 | 13.16 | +63.16 (+67.66) |
| Commissioning, imaging tests (BOL) | 49.12 | 26.47 | +32.63 (+35.66) |
| Routine, nominal (EOL) | 45.07 | 22.86 | +32.10 (+34.97) |
| Routine, three captures (EOL) | 45.07 | 26.47 | +26.63 (+29.28) |
| Manoeuvre orbit, one iodine arc (EOL) | 45.07 | 40.05 (simulator 39.2) | +7.91 |
| Continuous imaging (EOL) | 45.07 | 46.10 | −3.09 (−1.63) |
| Safe, Sun-pointing survival (EOL) | 51.50 | 12.14 | +57.85 (+61.98) |

*[Source: simulator runs for the commissioning and routine rows (ch12_sim_export.py); closed forms for LEOP and safe (ch12_phases.py, ch11_safe_mode.py)]*

![Figure 12.1](figures/out/fig_s3_12_1_load_stack.png)

**Figure 12.1** — EOSAT-1 load by line over one orbit with three captures, built from the simulator's timeline conventions (captures at 900, 1500 and 2100 s; cooler from 300 to 1600 s; one HIGH-tier pass with its 300 s hold; LOW-tier commanding for 25 % of each 600 s block outside the pass). The timeline is referenced to the start of the orbit; eclipse is not marked. The dashed line is the EOL orbit-average generation at the worst β.

![Figure 12.2](figures/out/fig_s3_12_2_phases.png)

**Figure 12.2** — Per-orbit energy balance by mission phase. Only the stowed LEOP phases and the continuous-imaging abuse case are negative.

The charge efficiency matters more than its 6 % suggests. In the nominal row it turns a 34.97 Wh simple surplus into 32.10 Wh, because it acts on the whole sunlit surplus (47.85 Wh), which is much larger than the net. In the continuous-imaging row it nearly doubles the deficit. A budget that ignores the charge efficiency is optimistic by 2.87 Wh per orbit in the nominal case, 8.2 % of the margin.

---

## 12.3 Sustainable duty cycles

A power-hungry mode can be run for part of each orbit. The largest duty $d$ that keeps the budget closed with a margin ratio $r$ follows from

$$\bar P_{gen} = r\,(\bar P_{nom} + d\,\Delta P) \quad\Longrightarrow\quad d = \frac{\bar P_{gen}/r - \bar P_{nom}}{\Delta P}$$

where $\Delta P$ is the mode's increment over the nominal load.

**Worked example 12.5: imaging duty.** **Inputs.** $\bar P_{nom}$ = 22.9 W; $\Delta P$ = 24.1 W bottom up (payload imaging minus standby 3.1 W, cooler 15 W, AOCS FINE minus NOMINAL 6 W), or 23.24 W from the simulator (continuous-imaging minus nominal load, worst β); generation from the closed form at EOL [NUMBERS H3.2, H3.4]; $r$ = 1.0 (break-even) and 1.10 (the planner's design margin).

**Results** (`analysis/ch12_duty_cycle.py`).

**Table 12.4** — Sustainable imaging duty at 3-year EOL.

| Case | Generation (W) | Break-even, bottom-up $\Delta P$ | With $r$ = 1.10, bottom-up | With $r$ = 1.10, simulator's own run |
|---|---|---|---|---|
| Worst-generation β (−30.66°) | 45.67 | 94.5 % | 77.3 % | 77.9 % |
| Longest eclipse β (−20.62°) | 47.71 | 100 % (102.9 % uncapped) | 84.9 % | 83.7 % |

*[Source: analysis/ch12_duty_cycle.py; power_budget.py sustainable_imaging_duty (simulator column)]*

The design figure at the worst β, 77 %, is the number the mission planner uses for its warning (planner configuration `imaging_pass.power_constraints`, quoted in manual 01_eps.md §3.2). The analysis here recovers it independently from the unit powers and the closed-form generation, to within 0.6 percentage points of the simulator.

The power figure is not the binding constraint. Ocean-colour imaging needs daylight, so the duty cannot exceed the sunlit fraction, 64.2 % at the worst β; and the FPA thermal design limits imaging to about 30 minutes per orbit, 32 %, beyond which the focal plane loses regulation in the hot case (manual 01_eps.md §3.2, 03_tcs.md). The order is therefore thermal (32 %), then illumination (64 %), then power (77 %). The power budget's job for imaging is to show that it is not the limit, with margin to spare for ageing, and to tell the planner what happens if the thermal limit is ever relaxed.

![Figure 12.3](figures/out/fig_s3_12_3_duty.png)

**Figure 12.3** — Sustainable imaging duty at a margin ratio of 1.10 against β, for array ages from beginning of life to five years, with the sunlit-fraction and thermal limits. Across EOSAT-1's β range the power limit stays above both other limits even at five years.

---

## 12.4 Seasons and ageing

EOSAT-1's orbit has a 10:00 local time of the ascending node and an inclination of 97.39°; its β angle stays negative all year, between −20.6° and −30.7° [NUMBERS H1.4, H1.5]. Competing effects set the sizing case. A larger $|\beta|$ shortens the eclipse (more sunlit time), but the SADA-tracked wings, whose drive axis is the orbit normal, receive $\cos\beta$ of full illumination, so a larger $|\beta|$ lowers their output. On EOSAT-1 the wing term wins: the worst-generation case is the largest $|\beta|$, −30.7°, with 45.67 W at EOL, while the longest eclipse, at −20.6°, gives 47.71 W [NUMBERS H3.2, H3.4]. The per-orbit EOL surplus at the nominal load is 35.9 Wh at the worst-generation β and 39.1 Wh at the longest eclipse [NUMBERS H6.1, H6.2]. The battery sizing case, by contrast, is the longest eclipse, which sets the eclipse energy (13.3 Wh) and the depth of discharge (13.3 %) [NUMBERS H5.1, H5.2]. A budget must state both cases and say which governs which item.

Ageing lowers generation linearly in EOSAT-1's model: the age factor is $1 - 0.0275\,t$, 0.9175 at three years (eps.yaml; NUMBERS H2.2). At five years the factor would be 0.8625 and the worst-β generation 42.93 W, still a ratio of 1.87 against the nominal load, and the sustainable imaging duty at a 1.10 ratio would be 66.9 %, still above the illumination and thermal limits (Figure 12.3). The budget would close for a five-year extension if the battery's cycle life allowed it, which Chapter 6 assesses.

Over the whole year, using the simulator's own β sweep (5-day steps from the propagated orbit) with the closed-form generation, the EOL surplus at the nominal load runs from 35.70 Wh per orbit on day 345 (β = −31.2°) to 39.08 Wh on day 95 (β = −20.8°) (`analysis/ch12_budget.py`). The year therefore moves the surplus by less than 10 %, and EOSAT-1 has no eclipse-free season and no season in which the budget is tight. A Sun-synchronous orbit with a local time nearer noon would have larger eclipses and a smaller $|\beta|$, and one nearer dawn or dusk would have a large $|\beta|$ that EOSAT-1's drive axis could not follow (problem 12.4); the 10:00 orbit sits in the band where the drive axis choice works well all year.

Figure 12.4 places EOSAT-1's margins for each profile, and for the ECSS failure case of §12.4.1, against the GSFC thresholds.

![Figure 12.4](figures/out/fig_s3_12_4_margins.png)

**Figure 12.4** — EOSAT-1 power margins in the GSFC form, (available − load)/available, at 3-year EOL and the worst β, for the nominal, imaging and manoeuvre profiles and for the nominal profile with one wing string lost, against the GSFC-STD-1000I Table 1.06-1 thresholds by phase.

### 12.4.1 Worked example 12.6: the budget with the ECSS failures

**Inputs.** One string of 18 cells, 0.0543 m² (EXT-S3-02, EXT-S3-03), lost from a wing, which is the worst string to lose because a wing string is lit with $\cos\beta$ for the whole sunlit arc; one battery cell shorted, leaving 87.5 Wh. Nominal and imaging loads from Table 12.2; EOL generation at the worst β.

**Results** (`analysis/ch12_budget.py`).

- The lost string costs $K_{EOL} \times 0.0543 \times \cos\beta \times (1 - f)$ = 8.02 W, leaving 37.65 W.
- Against the nominal 22.87 W the margin is 64.6 % load-referenced and 39.3 % in the GSFC form; with three captures per orbit it is 42.0 % load-referenced. All far exceed the ECSS 5 % at acceptance review.
- With one cell shorted the battery holds 87.5 Wh; the longest eclipse draws 13.34 Wh, a depth of discharge of 15.2 % against 13.3 % healthy. The energy budget closes.

EOSAT-1 meets ECSS-E-ST-20 §5.2.2.2 in energy terms with a large margin. The failure case that matters is the one Chapter 11 found: the protection ladder and the charge voltage are not cell-count aware. The budget alone would not have shown that, which is a reason to compute the failure case in the protection logic as well as in the spreadsheet.

**Sanity check.** The string loss is 17.6 % of the orbit-average generation for a string that is 0.0543/0.438 = 12.4 % of the deployed cell area. The ratio is larger than one because a wing string is lit for the whole sunlit arc at $\cos\beta$ = 0.860, whereas most body faces are lit for only part of it.

---

## 12.5 Three ways to the same answer

A budget that exists in only one form cannot be checked. EOSAT-1's has three, built independently, and each catches errors the others cannot.

**Table 12.5** — EOSAT-1 nominal budget at 3-year EOL by three routes.

| Quantity | Spreadsheet (Table 12.1) | Closed form (Chapter 2) | Time-stepped simulator (power_budget.py) | Closed form − simulator |
|---|---|---|---|---|
| Generation, worst β (W) | — | 45.67 | 45.07 | +1.3 % |
| Generation, longest eclipse (W) | — | 47.71 | 46.99 | +1.5 % |
| Generation, worst β, BOL (W) | — | 49.78 | 49.12 | +1.3 % |
| Nominal load (W) | 22.87 | — | 22.86 | — |
| Imaging-orbit load (W) | 26.52 | — | 26.47 | — |
| Manoeuvre-orbit load (W) | 40.05 | — | 39.2 (S5) | — |
| Surplus per orbit, worst β (Wh) | 35.91 (with closed-form generation) | | 34.97 | +2.7 % |
| Sustainable imaging duty, $r$ = 1.10 | 77.3 % | | 77.9 % | −0.6 points |

*[Source: analysis/ch12_budget.py, ch12_duty_cycle.py, 00_baseline_check.py; analysis/out/ch12_power_budget_eol.json and _bol.json]*

The spreadsheet route reproduces the simulator's loads to within 0.05 W because both use the same unit powers and the same timeline conventions; its value is that every number in it can be traced to a configuration key, so a reviewer can see where a change would land. Its weakness is that the transmitter and heater duties come from analyses it does not contain.

The closed form is 1.3 to 1.6 % above the simulator, consistently. Known causes explain the sign. The closed form uses a cylindrical shadow, which has no penumbra; the simulator's conical shadow loses a few seconds of partial illumination at each terminator and its eclipse fraction range (0.351 to 0.372) is wider than the cylindrical one (0.358 to 0.370) [NUMBERS H1.6]. The simulator's SADA is rate-limited to 1°/s and re-acquires the Sun after each eclipse from wherever it stopped, which costs a little energy at each eclipse exit. And the simulator adds a small zero-mean noise to each panel's power, which leaves the average unbiased and shifts the per-orbit figures by a few tenths of a watt. Chapter 13 quantifies each.

The simulator's value is that it integrates everything together over many orbits, including the thermal network that sets the heater duty and the CV taper that throws away surplus near full charge; its weakness is that it is a large program whose results are only as good as its configuration and code. The agreement of the three routes to within a few per cent is the evidence that none of them contains a gross error, and the consistent sign of the closed-form offset is evidence that the remaining difference has a known cause.

---

## Summary

- EOSAT-1's nominal orbit-average load is 22.87 W bottom up (simulator 22.86 W). Against 45.67 W of EOL generation at the worst β, the GSFC margin is 49.9 % and the surplus 35.9 Wh per orbit; the same budget is a 99.7 % margin in the load-referenced form, so the definition must always be stated.
- An imaging orbit with three captures costs 26.5 W and an orbit with one iodine thruster arc 40.1 W (ratio 1.14 at EOL); the FPA cooler is most of the imaging increment and the 60 W firing most of the manoeuvre increment.
- Before wing deployment the battery loses 3.3 to 6.2 Wh per orbit, reaching the 50 % LEOP abort threshold after 10 to 19 hours, or after 3 hours with no generation; with the wings out the battery refills in one orbit.
- The sustainable imaging duty at a 1.10 margin ratio is 77 % at the worst β and EOL, matching the planner's warning; thermal (32 %) and illumination (64 %) limits bind first.
- The worst-generation β (−30.7°) sizes the array; the longest eclipse (−20.6°) sizes the battery. At five years the budget still closes at a ratio of 1.87.
- With one wing string lost and one cell shorted the energy budget keeps a 39 % GSFC margin, far above the ECSS 5 %; the failure that matters is in the protection logic (Chapter 11).
- The spreadsheet, closed form and simulator agree within 1.6 % on generation and 0.05 W on load; the closed form's consistent positive offset comes from the cylindrical shadow, the SADA's re-acquisition and the simulator's noise model.

---

## Problems

**12.1 Phase A budget.** At Phase A a project adds a 20 % system margin to EOSAT-1's nominal load estimate (D1 Table 8.4 convention). What load does it carry, and does the GSFC Phase A threshold (> 20 %) still hold against 45.67 W of EOL generation?

**12.2 Two margins.** Compute EOSAT-1's nominal margin in the GSFC form and in the load-referenced form. Write one sentence for a review board that cannot be misread.

**12.3 A new payload.** A secondary payload drawing 10 W continuously is proposed. Compute the new GSFC margin and the per-orbit surplus at EOL and the worst β.

**12.4 Dawn–dusk orbit.** Fly the same spacecraft, with its SADA axis along the orbit normal, in a dawn–dusk orbit with β = −75°. Compute the EOL orbit-average generation and the eclipse fraction with the closed form. What does the result say about the SADA axis choice?

**12.5 Imaging at BOL.** Compute the sustainable imaging duty at a 1.10 margin ratio at beginning of life and the worst β, with the bottom-up increment.

**12.6 A frugal AOCS.** The simulator's power-sizing study notes that an integrated 6U-class ADCS unit (AAC Clyde iADCS400) draws 2.0 W in nominal pointing (sim/docs/plan_2026-08b/POWER_SIZING.md §2.5). With 2 W instead of 9 W, what are the nominal load and GSFC margin?

**12.7 Passivation energy.** Estimate the energy needed to command passivation over two passes with only the computer and receiver on (about 2 h).

**12.8 Manoeuvre frequency.** Compare the orbit-average cost of a manoeuvre orbit with the daily-average cost of one manoeuvre per day.

**12.9 Commanding duty.** A training campaign raises the commanding duty outside passes from 25 % to 60 %. With LOW-tier transmission at 5 W and a pass duty of 0.332, how much does the orbit-average load rise?

### Answers

12.1 27.44 W; the GSFC margin is 39.9 %, above 20 %.
12.2 49.9 % (GSFC) and 99.7 % (load-referenced): "At 3-year EOL and the worst β, generation exceeds the nominal load by 22.8 W, which is 49.9 % of the generation."
12.3 28.0 %; 20.2 Wh per orbit.
12.4 27.4 W with no eclipse. The wings, tracking about the orbit normal, see only $\cos 75°$ = 0.26 of the Sun; a dawn–dusk mission would mount the drive axis differently or point the body.
12.5 92.7 %.
12.6 15.87 W; 65.2 %.
12.7 15 Wh.
12.8 17.18 W on a manoeuvre orbit; 1.13 W as a daily average for one arc per day (17.18 / 15.24). (Former module: 2.96 W and 0.19 W.)
12.9 1.17 W.

*[Source: analysis/ch12_problems.py; out/ch12_problems.json]*

---

## References

- [ECSS-E-ST-20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022. https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/
- [ECSS-E-ST-10] ECSS, *Space engineering — System engineering general requirements*, ECSS-E-ST-10C Rev.1, 15 February 2017. https://ecss.nl/list-of-published-ecss-standards-long/
- [GSFC-STD-1000I] NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev. I, 2025. https://standards.nasa.gov/system/files/tmp/GSFC-STD-1000RevI_Approved_0.pdf
- [D1] Newland, F., *Concurrent Spacecraft Design*, open space book series D1, CC BY 4.0, chapter 8.
- [O1] Newland, F., *Spacecraft Mission Operations*, open space book series O1, CC BY 4.0, chapters 14, 17 and 19.
- [Zhu-CubeSat] Zhu, F., *A Guide to CubeSat Mission and Bus Design*, University of Hawaiʻi (Pressbooks), ch. 5, CC BY 4.0.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/eps.yaml`, `aocs.yaml`, `prop.yaml`, `simulation.yaml`, `orbit.yaml`, manual `01_eps.md`; `sim/tools/power_budget.py`; `sim/docs/plan_2026-08b/POWER_SIZING.md`.
