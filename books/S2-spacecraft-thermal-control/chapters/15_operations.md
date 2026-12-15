# Chapter 15 — Thermal control in operations

The thermal engineer's last product is the set of numbers and rules an operations team flies with: the limits that turn a telemetry value yellow or red, the heater setpoints and their logic, the thermal constraints on planning, the predictions against which flight data are judged, and the reasoning behind the contingency procedures. O1, *Spacecraft Mission Operations*, describes that work from the console. This chapter describes it from the thermal side: how limits are derived from allowables and predictions, how operations change temperatures and how to plan for it, how heater faults show in telemetry and how fast they develop, how to read seasonal trends and degradation, and what goes into the thermal hand-over package. EOSAT-1's configuration is audited against each rule, and six design-review findings come out of the audit.

## Learning outcomes

After this chapter you should be able to:

1. Derive operational limits (yellow, red) and heater settings from allowables and predictions, and check them against the monitoring configuration.
2. Predict the thermal effect of operations (imaging duty, safe mode, load shed, manoeuvre preheat, decontamination) and plan around it.
3. Read thermal telemetry and diagnose heater and coating anomalies.
4. Hand over a thermal design to an operations team.

## 15.1 From allowables to monitoring limits

### 15.1.1 What a limit is for

A monitoring limit is a decision threshold. When a temperature crosses yellow, the console operator is told that something needs attention; when it crosses red, the spacecraft or the ground acts to protect the hardware. Limits sit between two sets of numbers the thermal engineer already owns. On the inside are the flight predictions with their uncertainty (Chapter 11): a healthy spacecraft must never trip a yellow limit in a case the design expects, or the console fills with alarms nobody acts on. On the outside are the allowable flight temperatures (X1): a red limit beyond the allowable range alarms only after the damage it was meant to prevent.

The gap between yellow and red must be large enough that the operator, or the onboard monitor, has time to act between them. That time depends on how fast the temperature can rise and on how quickly a response arrives. Onboard, an S12 monitor checks a parameter at its own interval against values that arrive with the housekeeping; on the ground, a response may wait for the next contact.

### 15.1.2 A rule for placing limits

This book uses a simple rule, consistent with the EOSAT-1 OBC limits adopted in November 2026 (THERMAL_MODEL.md §6, "iOBC class with 5 K margin"):

- red = allowable range inset by 5 K at each end;
- yellow = red inset by a further 5 K, or by the largest credible rise during the response time, whichever is larger;
- check: the flight-predicted range, with its uncertainty, lies inside yellow.

For a thermostat-controlled cold end the rule changes. The heater holds the node at its ON setpoint; a yellow-low just below the ON point tells the operator the heater is not keeping up, and the red-low sits at the allowable, because below it the hardware's own protection (for a lithium-ion battery, the charge inhibit) takes over.

The largest credible rise comes from the fastest physical heating mechanism, which for a heated node is its own heater stuck on. With the node treated as adiabatic, the initial rate is P/C. This bounds the rate from above, since conduction to the mounts only slows it. For the EOSAT-1 heaters (`tcs.yaml`):

**Table 15.1** — Upper-bound heating rate of a stuck-on heater, P/C.

| Heater | P (W) | Node C (J/K) | P/C (K/min) |
|---|---|---|---|
| Battery | 8 | 540 | 0.89 |
| OBC | 4 | 315 | 0.76 |
| Iodine reservoir | 20 | 200 | 6.0 |
| *Former catalyst bed* | *12* | *50* | *14.4* |

*[Source: `analysis/ch15_limits_audit.py`.]*

At 0.89 K/min, the battery rises 1.0 K in the 68 s an onboard monitor needs (60 s housekeeping period plus an 8 s check interval), well inside a 5 K yellow-to-red gap. Over a 90-minute contact gap it could rise 80 K if nothing intervened. A ground response cannot protect against a stuck battery heater; only onboard logic can (Section 15.4).

### 15.1.3 Worked example: auditing EOSAT-1's thermal limits

**Worked example 15.1 — Limits audit**

*Inputs.* Ground limits (`mcs/limits.yaml`), onboard monitors (`monitoring/s12_definitions.yaml`), TCS event thresholds (`tcs.yaml event_thresholds`), the yellow-limit table printed in card CTG-004 Thermal Exceedance (`procedures/contingency/thermal_exceedance.md`), the X1 allowables, and the flight-predicted ranges [Sim] used in Chapter 13.

*Method.* Checks A to E: (A) red inside the allowable; (B) yellow inside red; (C) yellow-to-red gap against the stuck-heater rise in the onboard and ground response times; (D) rate monitor against the stuck-heater rates; (E) agreement between the four places a limit is written.

*Result.*

**Table 15.2** — Audit of the OBC and battery temperature limits (°C).

| Item | OBC (0x0406) | Battery (0x0407; same values on EPS sensor 0x0102) |
|---|---|---|
| Allowable (X1) | −25 … +65 | 0 … +45 (charging) |
| Predicted operating range [Sim] | −9.2 … +38.0 | +5.0 … +26.9 |
| MCS red | −20 … **+70** | 0 … +45 |
| MCS yellow | −10 … +60 | +2 … +40 |
| A: red margin to allowable (cold / hot, K) | +5 / **−5** | 0 / 0 |
| B: yellow inside red | yes | yes |
| C: gap high (K) / rise onboard (K) / rise in 90 min (K) | 10 / 0.86 / 68.6 | 5 / 1.01 / 80.0 |
| Onboard S12 | −20 … +60, ALARM | −10 … +45, WARNING |
| TCS events: warning / alarm | −10 … +50 / −20 … +60 | 0 … +40 / −10 … **+50** |
| CTG-004 card "yellow" | −10 … **+55** | +2 … **+42** |
| Rule of 15.1.2: red / yellow | −20 … +60 / −15 … +55 | (cold end thermostat-held) 0 … +40 / +2 … +35 |

*[Source: `analysis/ch15_limits_audit.py`.]*

Figure 15.1 draws the same bands.

![Figure 15.1](figures/out/fig_S2_15_1_limits.png)

**Figure 15.1** — EOSAT-1 OBC and battery monitoring bands against the allowable range (dotted) and the flight-predicted range [Sim]. Six definitions of "the limit" for each unit, from three configuration files and one procedure.

*Sanity check.* The OBC row reproduces the history in OBC_THERMAL_ANALYSIS.md §8.4: the low limits were moved towards hardware in November 2026 and the high ones left at yellow +60 / red +70 "within the 65–85 °C ratings". The 85 °C rating belongs to the GomSpace A3200; X1 and the low limits are based on the iOBC class [iOBC; A3200].

Four findings come out of the table.

**OBC red-high above the part rating.** The MCS red-high of +70 °C is 5 K above the iOBC's +65 °C maximum, and yellow-high +60 °C sits 5 K inside it. The series baseline lists this as a shared finding owned by S2 [EOSAT1_SERIES_BASELINE]. Applying the rule gives red +60 °C and yellow +55 °C, which happens to be the yellow value the CTG-004 card already prints. The hot case peaks at +38.0 °C, so the change costs nothing in nuisance alarms. It is finding **S2-DR-01** in Appendix F, raised also in Chapters 1 and 12. The author's ruling of 15 December 2026 names `tcs.yaml` as the owner of this limit, with the warning at +50 °C and the limit at +60 °C. The red value matches the rule; the warning is 5 K below the rule's yellow and 12.0 K above the hot-case peak. `mcs/limits.yaml` (yellow +60, red +70 °C) and `fdir.yaml` (safe mode above 65 °C) disagree with the owning file and are unchanged; **S2-DR-21** records the values.

**The same limit written four ways.** The battery's hot end is +40 °C yellow and +45 °C red on the ground, +45 °C WARNING onboard, +40/+50 °C in the TCS events, and +42 °C in CTG-004, where it actually matches the onboard FDIR threshold at which the battery heater is forced off (`subsystems/fdir.yaml`, `tcs.temp_battery > 42`). The TCS event "alarm" at +50 °C lies above the red limit, and its −10 °C cold alarm lies below the battery's 0 °C charging limit. CTG-004 prints FPA yellow limits of −45/−15 °C, which are the readiness band of an older configuration; the derived FPA band in `tcs.yaml fpa_envelope` and `mcs/limits.yaml` is −22/+14 °C. An operator following the card's table would treat a healthy uncooled detector at +12 °C as out of limits. This is **S2-DR-14**.

**The battery's red limits sit on its allowables.** Check A passes with zero margin. For the cold end that is the rule's intent (charge inhibit at 0 °C). For the hot end the rule would place red at +40 °C. The battery's predicted maximum is +26.9 °C, so a red of +40 °C and yellow of +35 °C would still clear the design cases by 8 K, and they would give the operator 5 K of warning before the datasheet limit rather than none. This is a recommendation rather than a finding, because the onboard FDIR acts at +42 °C.

**Unmonitored temperatures.** The six panel temperatures 0x0400–0x0405 carry no limits anywhere. They give the operator context, and a coating failure or an attitude error shows first on a panel. A wide red band (say −60/+80 °C, outside any predicted swing, Chapter 13 Table 13.4) would catch a sensor failure at no cost in false alarms. The catalyst bed 0x0409 is monitored through its mirror 0x0B05.

### 15.1.4 Rate monitoring

`tcs.yaml` defines a thermal-runaway rate threshold of 2.0 °C/min. Table 15.1 shows that a stuck battery heater heats at most 0.89 K/min and a stuck OBC heater 0.76 K/min, even with no conduction at all. The rate monitor can never fire for the two heaters whose runaway matters for the hardware; it fires only for the catalyst bed, whose heater raises it at 14.4 K/min during every normal preheat. As configured, the monitor will raise false alarms on routine preheats and will stay silent during a battery runaway. A rate threshold meant to catch a stuck heater should sit below that heater's P/C with the mount conductance included, for example 0.5 K/min for the battery, and should be gated by the heater's commanded state, so that a commanded preheat is not an alarm. This is **S2-DR-15**.

### 15.1.5 Heater power limit

The total heater power 0x0411 has an onboard S12 high limit of 24.5 W, set when the former catalyst-bed heater made the installed heater power 24 W. The ground limits in `mcs/limits.yaml` are yellow 12.5 W and red 14 W, dating from before the catalyst-bed heater. The iodine reservoir heater is 20 W, so the installed heater power is now 8 + 4 + 20 = 32 W, and a routine reservoir warm-up with the battery heater on draws 8 + 20 = 28 W. That is red on the ground and above the onboard limit as well, so every arc in the cold season would raise an S12 event. With the former bed the same case drew 20 W, red on the ground only. This is **S2-DR-16**.

## 15.2 Thermal constraints in planning

Operations change temperatures, and the planner has to know by how much before scheduling. On EOSAT-1, about 1 K of bus temperature per watt of internal dissipation (Chapter 12) means that every mode change is a thermal event. The constraints that matter most are the FPA's readiness during imaging, the catalyst-bed preheat before a manoeuvre, safe mode and load shed, and decontamination.

### 15.2.1 Imaging duty and FPA readiness

The imager's focal plane is held at −15 °C by a cooler whose heat lift falls as its sink, the imager body, warms (Chapter 10). The cooler model in `tcs_basic` is a Carnot-fraction machine: the heat it lifts is $Q_c = \eta P T_c/\Delta T$, and in steady state this equals the parasitic heat plus the detector load, $U\!A\,\Delta T + Q_{load}$. Eliminating $Q_c$ gives the achievable lift below the sink:

$$U\!A\,\Delta T^2 + (Q_{load} + \eta P)\,\Delta T - \eta P\,T_h = 0$$

with UA = 0.833 W/K (C/τ of the FPA zone), η = 0.23, P = 15 W, $Q_{load}$ = 2 W while imaging and $T_h$ the imager temperature. The floor is $T_h - \Delta T$. Solving for the sink at which the floor equals the setpoint gives the hottest imager temperature at which −15 °C can be held while imaging: +16.5 °C. Readiness, defined in `tcs.yaml fpa_envelope` as within 5 K above the setpoint, holds up to an imager temperature of +21.8 °C.

The imager on its isolated −Z radiator sits at about +11 °C in the nominal case with the cooler off and the imager idle (OBC_THERMAL_ANALYSIS.md §8.1). Imaging warms it, because the imager draws 5.5 W instead of 2.4 W, and the cooler's 15 W, dumped on the structure, warms the whole bus. So the question for planning is how much of each orbit EOSAT-1 can image before the imager passes +16.5 °C.

**Worked example 15.2 — Thermally sustainable imaging duty**

*Inputs.* The network (`analysis/ch13_netlib.py`), nadir, β −31.2°, three environments: the simulator's hot set (1414 W/m², 0.35, 261 W/m²), used so that the result can be checked against simulator runs; Chapter 2's TM-2001-211221 90-minute hot set (1407.6 W/m², 0.321, 244 W/m²), the book's design set for nodes whose time constant is of order an orbit or longer, as the imager island is; and the nominal environment. Base load: OBC 6 W, receiver 1.5 W, AOCS 12 W, imager idle 2.4 W, battery 0.7 W, thermostats active. Imaging: one block per orbit of duty d, centred on orbit noon, adding 3.1 W on the imager and 15 W on the structure, with the cooler started 600 s earlier [ASSUMPTION: rounds up the 579 s cool-down measured in OBC_THERMAL_ANALYSIS.md §8.6]. Cooler model as above.

*Method.* For each d, integrate to the periodic state, take the imager's highest temperature during the imaging block, and compute the cooler floor there. Bisect on d for the largest duty that holds the setpoint, and for the largest that keeps the FPA ready.

*Check case.* With the simulator's hot-case loads applied all orbit (d = 1), the model gives an imager mean of +38.0 °C and an FPA floor reaching +6.1 °C, against the simulator's +37.9 °C and +5.1 °C mean (+6.0 °C maximum) [Sim].

*Result.*

**Table 15.3** — Largest imaging duty per orbit that the cooler supports, β −31.2°.

| Environment | Holds −15 °C setpoint | Keeps FPA ready (≤ −10 °C) |
|---|---|---|
| Simulator hot set | 2.8 % (2.6 min per orbit) | 18.3 % (17.3 min) |
| Chapter 2 TM 90-min hot set | 10.0 % (9.4 min) | 26.9 % (25.4 min) |
| Nominal | 15.5 % (14.7 min) | 33.3 % (31.5 min) |

*[Source: `analysis/ch15_fpa_duty.py`.]*

![Figure 15.2](figures/out/fig_S2_15_2_fpa_duty.png)

**Figure 15.2** — Highest cooler floor reached during the imaging block against imaging duty, β −31.2°, for the simulator's hot set, Chapter 2's TM 90-minute hot set and the nominal environment. The shaded band is the power-sustainable imaging duty from O1's power budget (77.9–83.7 %).

Modelling choices behind these numbers are themselves findings. The simulator routes none of the cooler's pumped heat through the imager (S2-DR-07, Chapter 8); a physical cold finger would change the imager's temperature and so the limits, in a direction that depends on the parasitic conductance. And the simulator removes the cells' full electrical output from the absorbed sunlight (S2-DR-12, Chapter 12); the energy-conserving convention would make the hot case about 1.6 K warmer and the limits shorter still. Neither changes the conclusion that follows.

*Sanity check.* Without imaging, in the hot environment, the imager already sits near +17 °C with the cooler off, just above the +16.5 °C hold limit; the 2.8 % hot-case duty is the time it takes the cooler's own heat to push the sink past the limit. The floor rises steadily with duty, 2 to 3 K per 10 % of orbit, which matches the imager island's slow response (Worked example 13.1: τ₁ = 2.50 h dominated by the island and the propulsion module).

The power budget allows 77.9 % (β −31.2°) to 83.7 % (β −20.8°) imaging duty at a 1.10 margin (O1 NUMBER_LOG). The thermal design supports a small fraction of that: 3 to 18 % in the simulator's hot set, 10 to 27 % in the book's TM-based hot set and 16 to 33 % in the nominal environment. EOSAT-1's imaging runs out of cooler margin long before it runs out of power, and the planner's constraints must say so. That is **S2-DR-17**. Options are to schedule imaging as several short captures spread around the orbit instead of one block (each capture costs about 0.3 K, OBC_THERMAL_ANALYSIS.md §8.1, and the island recovers between them), to accept the readiness band rather than the setpoint for routine imaging, to enlarge the radiator, which the 100 × 226 mm −Z face does not allow (Chapter 8), or to route the cooler's rejection to a radiator outside the bus. The first two are operations rules and cost nothing; they should go into `planning/activity_types.yaml` as an orbit-integrated imaging budget that depends on season.

### 15.2.2 Manoeuvre preheat

The iodine reservoir must reach +80 °C before the thruster can be armed (`prop.yaml` interlock; `tcs.yaml` thruster heater, thermostat 85/95 °C; card NOM-013 in O1). With C = 200 J/K on 0.057 W/K to the propulsion module, the 20 W heater has 351 K of authority and a time constant of 3509 s. From the reservoir's nominal +8 °C the heater would settle at +358.9 °C, and the reservoir reaches +80 °C after

$$t = \tau \ln\frac{T_\infty - T_0}{T_\infty - 80} = 3509 \ln\frac{350.9}{278.9} = 806\ \mathrm{s}$$

13.4 minutes, using 4.5 Wh. From the cold-season temperature of −11.7 °C it takes 17.7 minutes and 5.9 Wh. The warm-up fits inside one contact more often than the former catalyst-bed preheat did (20.0 minutes from +8 °C), but it is still time-tagged, because every arc follows it. The arc is flown in sunlight (`allow_eclipse_burn: false`), and the warm-up, ignition and arc together take about 33 minutes of the 61-minute sunlit arc (S5 Chapter 9); a warm-up that starts in eclipse draws its 4.5–5.9 Wh from the 100 Wh battery on top of the eclipse load, which the power plan must carry. The heater goes off at the end of each arc.

### 15.2.3 Safe mode, load shed and survival

Chapter 12 showed how much colder EOSAT-1 becomes when its loads come off: from the nominal +9.9 °C structure average to +0.6 °C in long safe mode and −11.4 °C in a cold-season load shed with the heater lines off [Sim]. The planning consequences, which the hand-over package states as rules, are:

- Keep the battery heater line (line 5) powered in any load shed. Without it the battery falls to −7 °C in a load shed and −11 °C in the cold season [Sim], below its 0 °C charging limit.
- Expect the OBC heater (ON −10 °C) to cycle in a cold-season load shed; at about 49 % battery-heater duty and some OBC-heater duty, the heater energy is part of the survival power budget.
- Do not expect the FPA monitors to protect the unpowered imager: they are gated off when the payload is unpowered (OBC_THERMAL_ANALYSIS.md §8.6), and the imager falls to −30.8 °C in the cold-season load shed, below its −25 °C survival rating (finding S2-DR-02, sized in Chapter 8). Until that finding is closed, a long load shed in the cold season is a risk to the imager that only the planner can manage, by keeping the payload line on with the imager idle, or by limiting the duration.

### 15.2.4 Decontamination

The imager carries a decontamination mode (`tcs.yaml` parameter 0x0418), used to warm the FPA and drive condensed volatiles off it, typically early in the mission while outgassing is highest (Chapter 13, Section 13.6). Thermally it is the opposite of imaging: it heats the island the cooler is trying to keep cold. A decontamination is followed by a cool-down of at least the 579 s measured for the FPA [Sim], and is not scheduled before an imaging block in the hot season, when the cooler's margin is smallest.

## 15.3 Heaters and thermal FDIR in flight

EOSAT-1's three heaters run under software thermostats with onboard FDIR around them (`subsystems/fdir.yaml`):

- the battery heater is forced off when the battery exceeds +42 °C and handed back to its thermostat when it returns; below +1 °C its thermostat is restored (an earlier version latched it ON manually and never released it, OBC_THERMAL_ANALYSIS.md §3.3);
- at +45 °C the S19 rule 3002 switches the transmitter off, removing its heat;
- at +50 °C FDIR switches the payload off.

This chain handles a thermostat that misbehaves in software. It does not handle a heater whose switch has welded closed or whose relay is stuck: commanding the heater off does nothing, and the only effective action is to remove power from its line, which FDIR does not do (`subsystems/fdir.yaml`: "FDIR does NOT re-power a heater line"; nor does it remove one). That action belongs to card EMG-006 on the ground.

Mechanical thermostats in series with the software-controlled switch are the standard protection against a stuck switch (Chapter 9; SSC19-WP2-25 describes such a mechanical backup loop on a LEO nanosatellite [SSC19-WP2-25]). EOSAT-1 as configured has none.

## 15.4 Anomalies: stuck heaters, cold soak, runaway

### 15.4.1 A stuck-on battery heater

**Worked example 15.3 — Stuck-on battery heater timeline**

*Inputs.* The network, β −31.2°, settled to its periodic state with the thermostats working, in two cases: nominal (cooler off) and hot. At t = 0 the 8 W battery heater is forced on and stays on. Levels: yellow +40 °C, red +45 °C, and +50 °C, the battery hazard level named in EMG-006.

*Method.* Integrate for eight orbits and record the first crossing of each level. Compare with a single-node estimate that holds the battery's mounts at their prior temperatures: τ = C/G = 540/0.30 = 1800 s, $T_\infty = T_0 + P/G$.

*Result.*

**Table 15.4** — Time from the heater sticking on to each level.

| Case | Battery before (°C) | To +40 °C | To +45 °C | To +50 °C | Final orbit mean / max (°C) |
|---|---|---|---|---|---|
| Nominal, network | +9.8 | 114 min | 317 min | not reached | +43.2 / +45.7 |
| Hot, network | +21.7 | 23.9 min | 34.1 min | 85.2 min | +58.6 / +61.1 |
| Hot, single node (mounts fixed) | +21.7 | 34.7 min | 61.8 min | not reached ($T_\infty$ = +48.4) | — |

*[Source: `analysis/ch15_stuck_heater.py`.]*

![Figure 15.3](figures/out/fig_S2_15_3_stuck_heater.png)

**Figure 15.3** — Battery temperature after its 8 W heater sticks on, nominal and hot cases, from the network model.

*Sanity check.* The single-node estimate is slower and stops short of +50 °C, because it holds the +Y panel and the structure where they were. In the network the heater's 8 W also warms the +Y panel through the 0.25 W/K mount, so the battery's sink rises by about 10 K and the battery with it. The orbital ripple of about 5 K follows the +Y panel. The initial rise in the hot case, about 1 K/min in the first minutes, is consistent with the P/C bound of Table 15.1 plus the normal orbital warming at that phase.

In the hot season a stuck battery heater takes the battery past red in about half an hour and past +50 °C in about an hour and a half, roughly one orbit. EOSAT-1's five-station network gives it a contact on most orbits, but not every one, and the operator still has to see the trend, recognise the signature (heater status ON with the temperature above the OFF setpoint) and fly EMG-006 to Step 4, the line shed. The onboard chain switches off the transmitter at +45 °C and the payload at +50 °C, neither of which removes the heat. (In the simulator a duty limit can also stop a stuck heater, which real hardware would not do; finding S2-DR-10, Chapter 9.) This is **S2-DR-18**. Options: (1) add an onboard action that powers off line 5 (`htr_bat`) when the battery exceeds +45 °C with line-5 current flowing, which is the condition EMG-006 Step 4 already tests from the ground; (2) add a mechanical thermostat in series with the battery heater, opening at about +20 °C; (3) both, the usual practice for a lithium-ion battery. In the nominal season the timeline is slow enough (more than five hours to red) for a ground response.

### 15.4.2 The signatures in telemetry

The procedures in O1 encode thermal reasoning that the hand-over package should make explicit:

- **Stuck-on heater (EMG-006).** Heater status ON and the zone above its OFF setpoint: the thermostat should have opened. The card's first action is to command the heater off, because a software fault is the likeliest cause; the second is to move both setpoints to 100 °C so the thermostat can never call for heat; the third is to shed the line. The card verifies the line current (0x011D) rather than the heater status (0x040A), because a stuck-on failure can leave the status word reading 1 after the power is cut, and only the current shows whether heat is being delivered. If the temperature keeps rising with the line dark, the heat is coming from elsewhere: the sun on a face that should be in shade (an attitude problem), or a neighbouring unit dissipating more than it should.
- **Open-circuit heater.** The line is on, the status says ON, and nothing happens: the line current stays at the base value and the zone keeps falling. In the simulator an open-circuit heater "bills but does not heat" (THERMAL_MODEL.md §1), so the EPS current alone would mislead; the temperature trend is the evidence. CTG-004 handles the cold consequence.
- **Cold soak.** A zone falls faster than its environment explains, with its heater on and at 100 % duty, because its mount has gone colder or its insulation has degraded. The heater's authority, P/G (Chapter 9), sets how much of the offset it can win back: 27 K for the battery, 6.7 K for the OBC (conduction only) and 288 K for the catalyst bed. A soak deeper than the authority leaves the zone below its thermostat band at 100 % duty indefinitely, and the response is to reduce the heat loss (attitude, load configuration), because the heater has no authority left.
- **Exceedance with no fault (CTG-004).** All zones drifting together point at the environment or the attitude; a single zone points at that zone. The card's check of the AOCS mode when several zones move at once encodes exactly that.

## 15.5 Seasonal trends and end-of-life

EOSAT-1's β swings between −31.2° and −20.8° over the year and the solar flux between 1322 and 1414 W/m²; both move the temperatures, and neither is a fault. The trending method of Chapter 14 compares telemetry with the correlated model so that the season cancels. It helps to know how large the season is on each node.

**Worked example 15.4 — Seasonal swing and the signature of coating degradation**

*Inputs.* The network, nominal loads, albedo 0.30 and OLR 237 W/m². Two dates: the worst-β and maximum-eclipse days of O1's NUMBER_LOG, days 345 and 95 counted from the TLE epoch of 20 August 2026. They are 31 July 2027 (β −31.2°, S = 1320.4 W/m²) and 23 November 2026 (β −20.8°, S = 1395.7 W/m²), in agreement with Chapter 2's 30 July and 22 November, with $S = 1361\,(1 + 0.0167\cos(2\pi(d-3)/365.25))^2$ for day of year d. Degradation: the solar absorptance of the Z-93 white areas raised by Δα, so each face's α rises by its white fraction times Δα.

*Result.* In Sun-synchronous orbit the two seasonal drivers oppose each other: the largest |β|, which puts more Sun on the −Y face, falls near aphelion, when the Sun is weakest. Between November and July the −Y panel's orbit-average rises by 0.71 K (+9.86 against +9.15 °C), while every other panel cools by 1.0 to 2.2 K and the structure by 1.36 K. Raising the white coatings' α by 0.01 warms the −Z radiator and the imager by 0.20 K and the other panels by 0.11–0.15 K, so a Δα of 0.05 adds 0.69 K to the −Y panel, 0.98 K to the −Z radiator and 0.56 K even to the never-sunlit +Y panel.

*Sanity check.* The −Z radiator is the most sensitive face because 85 % of it is Z-93; the +Y panel responds because it is coupled to a structure that warms with everything else. The battery barely moves (0.07 K between the dates) because its thermostat holds it in its band in both.

*[Source: `analysis/ch15_trends.py`.]*

The two signatures differ in shape. The season moves the −Y panel one way and the other faces the other way, and reverses every half year. Degradation of the white areas grows monotonically through the mission, is largest on −Z and the imager, and shows on every face including +Y. A slow rise on the −Y panel over a year (Problem 15.5) is therefore diagnosed by looking at the other faces: if −Z and +Y rise too, and keep rising when β returns to its November value, the coating is degrading; if the other faces cool while −Y warms, and the pattern reverses with β, it is the season. At 60 s sampling with σ = 0.25 K (X5), a daily orbit-average has a random error of a few hundredths of a kelvin, so the detection limit is set by how well the model follows the season.

End of life brings a separate thermal job. Disposal leaves EOSAT-1 passivated: heaters off, battery disconnected or discharged, transmitter off (L2, *Space Sustainability*). The unpowered spacecraft then follows its environment, and the thermal analysis of the passivated state, which looks like the survival case without heaters, tells the disposal plan whether anything can recover itself (a battery charging below 0 °C, for instance) before re-entry.

## 15.6 The thermal hand-over package

The thermal hand-over package is the part of the operations documentation that the thermal engineer writes. For EOSAT-1 it should contain:

1. **Thermal architecture summary.** The network, the units' allowables, the heater circuits with their lines, setpoints and authorities, and the sensor map (`param_ids` 0x0400–0x0426), with the nodes each sensor stands for.
2. **Limits table with derivation.** Every thermal limit, its basis (allowable, rule, prediction), and the response it triggers onboard and on the ground, in one table that the MCS, the S12 definitions, the TCS events and the cards are generated from. Writing the limit once and deriving every copy, as `tcs.yaml fpa_envelope` already does for the FPA, is how S2-DR-14 is prevented from recurring.
3. **Predictions per mode and season.** Expected orbit-average and range for each published temperature in each operational mode (nominal, imaging, safe, load shed) at the β and solar-flux extremes, from the correlated model, with their uncertainty. These are the expected values trending compares against.
4. **Planning constraints.** Imaging budget per orbit by season (Table 15.3), preheat times and energy (Section 15.2.2), decontamination and cool-down rules, the battery heater line in load shed, and the imager's cold-season survival limit.
5. **Anomaly signatures.** The patterns of Section 15.4.2, mapped to the cards that handle them (CTG-004, EMG-006, and the cold-soak response).
6. **Trending plan.** Which residuals are trended, at what averaging, with what alert thresholds, and the signatures that separate season, degradation and dissipation errors.
7. **Open findings.** The design-review findings that affect operations (Appendix F), with the operational workaround until each is closed.

O1 receives this package as input to its procedures and its flight rules. The thermal engineer stays on call through LEOP and commissioning, when the first flight data arrive and the in-orbit correlation of Chapter 14 is run.

## Summary

Thermal limits sit between the flight predictions and the allowables: red inset from the allowable, yellow inset from red by enough for a response, and predictions inside yellow. EOSAT-1's audit found the OBC red-high 5 K above the iOBC rating (S2-DR-01), the same limit written six different ways across three configuration files and the CTG-004 card (S2-DR-14), a runaway-rate monitor set above any stuck-heater rate that matters (S2-DR-15), and a ground heater-power limit that turns routine preheats red (S2-DR-16). The imager's cooler holds −15 °C for only 2.6 to 9.4 minutes of imaging per orbit in the hot season, depending on the hot set, far below the 78–84 % duty the power budget allows, so imaging is thermally limited and the planner must carry a seasonal budget (S2-DR-17). A stuck-on battery heater in the hot season passes red in 34 minutes and +50 °C in 86, with no onboard action that removes its power (S2-DR-18). Over the seasons the sun-side −Y panel warms by 0.7 K towards the July β extreme while the other faces cool by 1–2 K with the weaker Sun; white-coating degradation instead warms every face, most of all the −Z radiator, which is how the two are told apart. The hand-over package writes all of this down once for operations.

## Problems

**15.1** Set yellow and red limits for the TriScape100 imager (operating −10 … +50 °C) using the rule of Section 15.1.2. Which EOSAT-1 parameter would carry them?

**15.2** Using Table 15.4, how long after a battery heater sticks on in the hot season does the battery reach yellow, red and +50 °C? Given 60 s housekeeping and a contact gap of up to 90 min, can a ground response be relied on?

**15.3** Plan an iodine arc whose reservoir warm-up falls in eclipse. Compute the warm-up time and energy from a reservoir temperature of +8 °C and of −11.7 °C, and state what the power plan must allow.

**15.4** Write the outline of the thermal section of EOSAT-1's hand-over document, naming the source of each item.

**15.5** Over a year, the −Y panel's orbit-average rises slowly. Using Worked example 15.4, describe two telemetry checks that tell seasonal change from coating degradation, and the size of each signal for a white-coating Δα of 0.05.

**15.6** Compare the stuck-heater rates of the three EOSAT-1 heaters with the 2.0 °C/min runaway threshold. Propose a threshold and a gating rule for the battery.

**15.7** A manoeuvre preheat runs with the battery heater on. What total heater power is drawn, and how do the ground and onboard limits on 0x0411 react?

### Answers

**15.1** Red −5 … +45 °C, yellow 0 … +40 °C. No published parameter carries the imager body temperature: 0x0601 and 0x0617 are the cold finger and the die. A new housekeeping parameter for the imager node is needed.
**15.2** 23.9 min to yellow, 34.1 min to red, 85.2 min to +50 °C. No: the hazard level is reached in about one orbit, within a possible contact gap; onboard protection is required (S2-DR-18).
**15.3** From +8 °C: τ = 3509 s, 13.4 min, 4.5 Wh. From −11.7 °C: 17.7 min, 5.9 Wh. Time-tag the warm-up; add 4.5–6 Wh (4.5–6 % of the 100 Wh battery) to the eclipse discharge, and start the arc only in sunlight.
**15.4** See Section 15.6: architecture (`tcs.yaml`), limits with derivation (X1, `mcs/limits.yaml`, S12, cards), predictions by mode and season (correlated model), planning constraints (this chapter), anomaly signatures (O1 cards), trending plan (Chapter 14), open findings (Appendix F).
**15.5** (1) Compare with the β history: between November and July the season warms −Y by 0.71 K while the other panels cool by 1.0–2.2 K, and the pattern reverses with β. (2) Check the −Z and +Y panels: Δα = 0.05 adds 0.69 K on −Y, 0.98 K on −Z and 0.56 K on +Y, rising steadily and independent of β.
**15.6** Battery 0.89, OBC 0.76, iodine reservoir 6.0 K/min (adiabatic bounds; the former catalyst bed 14.4). Only the reservoir exceeds 2.0 °C/min, and only during normal warm-ups. For example, 0.5 K/min on 0x0407, active only when the battery heater is commanded off by the thermostat.
**15.7** 8 + 12 = 20 W: red on the ground (red-high 14 W), normal onboard (S12 limit 24.5 W).

## References

- [A3200] GomSpace, *NanoMind A3200 datasheet*, DS 1006901 rev. 2.0.
- [ECSS-E-ST-31C] ECSS, *Thermal control general requirements*, 2008.
- [GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 2021.
- [iOBC] ISISPACE, *ISIS On-board Computer brochure*.
- [SSC19-WP2-25] Gurumurthy, S. & Malde, C., "Dynamic Active Thermal Control of a LEO Nanosatellite Based on its Mode of Operation", SSC19-WP2-25, 2019.
- O1, *Spacecraft Mission Operations*, cards CTG-004, EMG-006, NOM-013, and `books/O1-spacecraft-mission-operations/NUMBER_LOG.md`.
- EOSAT-1 configuration: `subsystems/tcs.yaml`, `subsystems/fdir.yaml`, `mcs/limits.yaml`, `monitoring/s12_definitions.yaml`, `monitoring/s19_rules.yaml`, `procedures/contingency/thermal_exceedance.md`, `procedures/emergency/thermal_runaway.md`; `docs/plan_2026-11/THERMAL_MODEL.md`, `OBC_THERMAL_ANALYSIS.md`; series baseline `books/kit/EOSAT1_SERIES_BASELINE.md`.
