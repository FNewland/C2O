# Chapter 9 — Heaters, thermostats and thermal control software

> **Recommended background.** Chapter 5 (conductance and time constants) and Chapter 6 (the network model and its transient solution). The heater rules quoted here come from GSFC-STD-7000B (GEVS) §2.6 and ECSS-E-ST-31C; the hardware overview follows the electrical-heating part of the ECSS thermal design handbook (ECSS-E-HB-31-01 Part 11) and the NASA small-spacecraft state-of-the-art report. The FDIR material connects to O1, *Spacecraft Mission Operations*, Chapters 17 and 18, and to S7, *Flight Software*.

A passive design sets the temperatures a spacecraft would reach if nothing on board ever switched. Heaters are what the thermal engineer adds when one of those temperatures falls below a unit's allowable range in a credible case. They are cheap, light and easy to verify, and on a CubeSat they are often the only active thermal hardware. They also draw from the same battery they are frequently there to protect, so every watt of heater has to be argued for against the power budget, and every thermostat setting against the unit's limits, the sensor's accuracy and the way the spacecraft will be operated when things go wrong.

This chapter teaches heater design as a practising thermal engineer does it: size from a cold-case balance, express what a heater can and cannot do as its authority and its time constant, choose setpoints and hysteresis, predict the duty cycle and check it against the 70 % rule, then design the software and fault-management behaviour around the heater. EOSAT-1 carries three heaters, on the battery, the onboard computer (OBC) and the catalyst bed of the thruster, and all three are exercised in the worked examples. One of the examples ends in a design-review finding about how EOSAT-1's load-shedding logic treats its battery heater.

## Learning outcomes

By the end of this chapter you will be able to:

1. Size a heater from a cold-case balance, express its authority as P/G and its response time as C/G, and explain why a network can move a heated node further than P/G.
2. Choose thermostat setpoints and hysteresis against the allowable flight temperature (AFT), sensor accuracy, sampling interval and, for a battery, the charge limit.
3. Predict a heater's duty cycle and check it against the 70 % worst-cold rule of GEVS, and budget heater energy through an eclipse.
4. Compare mechanical thermostats with software control loops, and design the fault detection, isolation and recovery (FDIR) and safe-mode behaviour of heaters.
5. Diagnose stuck-on and open-circuit heater failures from housekeeping telemetry.

---

## 9.1 Heater sizing

### 9.1.1 Steady-state balance and authority P/G

Consider a unit of capacitance $C$ joined to its surroundings by a total conductance $G$, conductive plus linearised radiative, with the surroundings at an effective sink temperature $T_s$. With internal dissipation $Q$ and a heater of power $P$, the node equation is

$$C\,\frac{dT}{dt} = Q + P - G\,(T - T_s)$$

and the steady state is

$$T_\infty = T_s + \frac{Q}{G} + \frac{P}{G}.$$

The last term is the heater's **authority**: the temperature rise it can produce at the node, in kelvin, if the sink stays where it is. It depends on the coupling as much as on the power. A 4 W heater on a node bolted down with 0.6 W/K can lift that node by 6.7 K and no more; the same 4 W on a board standing off on 0.1 W/K could lift it by 40 K. Authority is the first number to compute for any heater, because it tells you at once whether the heater can solve the problem it is being bought for.

The required heater power for a target minimum $T_{\min}$ follows from the same balance, evaluated in the cold case with the unit's own dissipation at its lowest credible value:

$$P_{\mathrm{req}} = G\,(T_{\min} - T_s) - Q_{\min}.$$

$T_s$ here is the conductance-weighted temperature of the neighbours the unit is mounted to, taken from the cold-case model with the heater off. Two refinements turn this into an installed rating. First, the heater must not need to run all the time in the worst cold case, so the installed power is the required power divided by the maximum allowed duty, $D_{\max}$:

$$P_{\mathrm{inst}} = \frac{P_{\mathrm{req}}}{D_{\max}}.$$

GEVS sets the operational heater duty in the worst cold case below 70 % [GEVS], which gives $P_{\mathrm{inst}} \ge 1.43\,P_{\mathrm{req}}$. Second, heater power is quoted at a bus voltage. A resistive element dissipates $V^2/R$, so a heater rated at the nominal 28.8 V of EOSAT-1's battery delivers $(24.0/28.8)^2 = 0.69$ of its rating at the 24.0 V empty-battery voltage (`subsystems/eps.yaml soc_0_v`), which is when a heater is most likely to be needed. The installed rating must therefore be checked at the lowest bus voltage the heater will see in service.
*[Source: GEVS §2.6.4.1; ECSS-E-HB-31-01 Part 11 [HB31-P11] for heater rating practice.]*

**The network caveat.** The authority $P/G$ assumes the neighbours do not warm. In a real network they do, because the heater's power has to leave through them. If the neighbour is a light panel with a modest path onward, the heated node rises by more than $P/G$. The rise of node $i$ when its neighbours $j$ also rise by $\Delta T_j$ is

$$\Delta T_i = \frac{P}{G_i} + \frac{\sum_j G_{ij}\,\Delta T_j}{G_i}, \qquad G_i = \sum_j G_{ij},$$

so $P/G$ is a lower bound on the rise and an upper bound on the power needed for a given rise. That makes it the safe quantity to size with, provided the neighbours are not themselves heater-controlled to a fixed temperature.

### 9.1.2 Transient recovery and time constant

The step response of the same node to a heater switching on at $t = 0$ is

$$T(t) = T_0 + \left(T_\infty - T_0\right)\left(1 - e^{-t/\tau}\right), \qquad \tau = \frac{C}{G}.$$

The **time constant** $\tau$ sets how quickly the heater can recover a cold excursion: 63 % of its authority in one $\tau$, 95 % in three. The time to reach a temperature $T_1$ from $T_0$ is

$$t_1 = -\tau\,\ln\!\left(1 - \frac{T_1 - T_0}{T_\infty - T_0}\right),$$

which has a solution only if $T_1 < T_\infty$. In practice this means that a heater whose authority barely exceeds the deficit takes many time constants to get there, so a preheat that must finish before a manoeuvre needs authority well beyond the target. And a node with a long time constant hides a heater failure for a long time: a battery with $\tau$ = 30 min drifts only slowly after its heater opens, which is good for survival and bad for detection.

The initial heating rate, with the node near its sink, is

$$\left.\frac{dT}{dt}\right|_{t=0} = \frac{P - G\,(T_0 - T_s) + Q}{C} \approx \frac{P}{C},$$

the rate a stuck-on heater produces in the first minutes and the quantity the thermostat's sampling interval has to be compared with (§9.2.1).

### 9.1.3 Worked example WE9.1: EOSAT-1 heater authority

**Inputs.** All from `subsystems/tcs.yaml`. Battery: heater 8.0 W; node capacitance 540 J/K (GomSpace BPX 0.5 kg at 900 J/kg·K plus a 0.1 kg aluminium bracket); conductors 0.25 W/K to the +Y panel and 0.05 W/K to the structure. OBC: heater 4.0 W; node 315 J/K (0.35 kg stack); 0.6 W/K to the structure plus an internal radiative coupling (εA)_eff = 0.01 m². Iodine reservoir: heater 20.0 W; 200 J/K; 0.057 W/K to the thruster body (the former catalyst bed, 12.0 W, 50 J/K and 0.0417 W/K, is kept in Table 9.1 for comparison).

**Method.** $G$ is the sum of the node's conductors. For the OBC the radiative coupling is linearised as $4\sigma(\varepsilon A)T^3$ at 288 K. Authority $P/G$ and time constant $C/G$ follow directly. As a second route, the script solves the orbit-average steady state of the whole 16-node network (Chapter 6) in the cold-season load shed with and without each heater, and reports the node rise with every neighbour free to warm. Script `analysis/ch09_heater_duty.py`.

**Results.**

**Table 9.1** — Authority and time constant of EOSAT-1's heaters (calculated; `analysis/ch09_heater_duty.py`).

| Heater | P (W) | G (W/K) | Authority P/G (K) | C (J/K) | τ = C/G (s) | Network rise, cold load shed (K) |
|---|---|---|---|---|---|---|
| Battery | 8.0 | 0.30 | 26.7 | 540 | 1800 | 37.6 |
| OBC | 4.0 | 0.654 (0.600 conduction + 0.054 radiation) | 6.1 (6.7 conduction only) | 315 | 481 | 10.5 |
| Iodine reservoir | 20.0 | 0.057 | 350.9 | 200 | 3509 | not run (reservoir coupled only to the module) |
| *Former catalyst bed* | *12.0* | *0.0417* | *287.8* | *50* | *1199* | *(LMP-103S module, until 4 December 2026)* |

**Sanity checks.** The battery and OBC authorities match NUMBERS H5 of this volume, and `tcs.yaml` quotes 6.7 K for the OBC on conduction alone. In the limiting case where the neighbours are held fixed, the network reproduces $P/G$ exactly (26.7 K for the battery). With the neighbours free, the battery rises 37.6 K because its 8 W leaves mostly through the +Y panel, a 171 J/K plate that warms by 11.6 K in the process; the OBC's 4 W lifts the structure by 4.3 K and the OBC by 10.5 K. Both rises exceed $P/G$, as §9.1.1 predicts.

**Interpretation.** The battery heater has ample authority: 26.7 K is more than the 10–20 K by which the battery would otherwise sit below its thermostat in the cold season (WE9.2). The OBC heater has little. It cannot recover a deep cold soak, and it was never meant to; Chapter 12 tells the story of how the OBC's limits and heater were re-based on hardware once that was understood. The iodine reservoir has the largest authority because it is thermally isolated by design, which lets a 20 W heater warm a 200 J/K reservoir to 80 °C in about 12 minutes (WE9.4).

Figure 9.2 turns the sizing equation into a chart. For each unit it plots the steady heater power needed to hold a target temperature against the cold-season load-shed sink with the heater off, and the installed power that keeps the duty at 70 %.

![Figure 9.2](figures/out/fig_S2_09_2_sizing.png)

**Figure 9.2** — Heater power needed to hold a target temperature for the EOSAT-1 battery (G = 0.30 W/K, conductance-weighted sink −11.6 °C) and OBC (G = 0.65 W/K, sink −11.1 °C) in the cold-season load shed. Solid: steady requirement $G(T - T_s)$; dashed: installed power for a 70 % duty ceiling; dotted: the configured heaters. At the battery's +5 °C ON point the steady need is 4.97 W and the installed requirement 7.10 W, inside the configured 8 W. At the OBC's −10 °C ON point the need is 0.75 W.
*[Source: `analysis/ch09_heater_duty.py`, sinks from the 16-node network with the simulator's electrical convention (§9.5).]*

---

## 9.2 Thermostats and setpoints

### 9.2.1 Hysteresis, sensor error and limit placement

A thermostat switches the heater on when the controlled temperature falls to $T_{\mathrm{on}}$ and off when it rises to $T_{\mathrm{off}}$. The gap $T_{\mathrm{off}} - T_{\mathrm{on}}$ is the hysteresis. It exists to stop the heater chattering: without it, sensor noise and the thermal lag between the heater and the sensor would switch the heater many times a minute, wearing relays and putting current transients on the bus.

Placing the band is a matter of stacking the error sources between the true unit temperature and the allowable limit:

1. **Sensor accuracy** $u_s$. EOSAT-1's thermistors are taken as ±0.5 K over −40 to +60 °C [EXTENSION X5]. A thermostat that intends to switch at +5 °C may switch anywhere between +4.5 and +5.5 °C.
2. **Sampling and actuation delay** $\Delta t_s$. A software thermostat that reads its sensor every $\Delta t_s$ seconds overshoots each threshold by up to $\dot T\,\Delta t_s$, where $\dot T$ is the heating or cooling rate at the threshold.
3. **Sensor-to-unit offset.** The thermistor sits on a bracket or a case, some millimetres from the cells or the die it represents. The offset between them is a modelling result with its own uncertainty and becomes part of the margin.
4. **The limit being protected.** For a Li-ion battery, the binding low limit is charging: the GomSpace BPX is rated for charge between 0 and +45 °C and discharge between −20 and +60 °C [BPX] [EXTENSION X1]. A battery that is charged every orbit has to sit above 0 °C at the start of every sunlit period.

The minimum hysteresis that keeps the band from collapsing under these effects is

$$T_{\mathrm{off}} - T_{\mathrm{on}} \ge 2u_s + \left(\dot T_{\mathrm{heat}} + \dot T_{\mathrm{cool}}\right)\Delta t_s ,$$

and the ON point must sit above the protected limit by at least $u_s + \dot T_{\mathrm{cool}}\,\Delta t_s$ plus the sensor-to-unit offset. GEVS allows the cold margin of a unit whose minimum is set by a fixed-setpoint heater to fall to 5 °C [GEVS]. The thermostat then decides the minimum temperature, and a duty-cycle check (§9.2.2) takes the place of the modelling uncertainty.

EOSAT-1's battery thermostat switches ON at +5 °C and OFF at +10 °C (`tcs.yaml heaters[0]`). The ON point is 5 K above the 0 °C charge limit and 3 K above the +2 °C yellow-low limit in `mcs/limits.yaml`. The 5 K band comfortably exceeds the 2.5 K minimum that the formula gives with ±0.5 K sensors, 60 s sampling and the heating and cooling rates of 0.70 and 0.77 K/min found in WE9.2. That surplus buys long heater cycles and few switchings per orbit.

The OBC thermostat switches ON at −10 °C and OFF at −5 °C. The ON point coincides with the OBC's yellow-low limit and sits 15 K above the iOBC-class −25 °C rating [iOBC]. That placement is deliberate: Chapter 12 shows how an earlier +5/+10 °C setting made every heater cycle a yellow alarm. With the ON point at the yellow limit, a running OBC heater is itself the signal that the spacecraft is cold, and the operators read it that way.

### 9.2.2 Duty cycle and energy

The **duty cycle** $D$ is the fraction of time the heater is on, measured over a window long enough to contain several cycles (EOSAT-1's flight software uses a 600 s sliding window for its duty telemetry, parameters 0x040E and 0x040F). In a periodic steady state the time-average heater power equals the heat the node must be given to stay in its band:

$$D = \frac{\overline{G\,(T - T_s)} - \overline{Q}}{P},$$

with the bars denoting orbit averages. Duty therefore rises as the sink cools and falls as the heater's rating grows. A duty limit in the worst cold case is therefore a sizing rule: a heater at 100 % has stopped controlling, and its node will follow the environment down. GEVS's 70 % ceiling keeps 30 % of the heater's power in reserve for everything the model has not captured [GEVS].

The heater's energy over an eclipse,

$$E_{\mathrm{ecl}} = P \int_{\mathrm{eclipse}} s(t)\,dt,$$

with $s(t)$ the heater state, is a battery load at the time the battery is not being charged, and belongs in the power budget's depth-of-discharge calculation. For a thermostat-controlled heater it has to come from the thermal model, because the heater's on-time is concentrated in eclipse when the spacecraft is coldest.

### 9.2.3 Worked example WE9.2: battery duty in the cold-season load shed

This is the heater's design case. The spacecraft has shed its loads after a power emergency: only the OBC (6 W, half of it in the OBC node and half in the power-distribution electronics on the structure) and the receiver (1.5 W) remain powered, the AOCS line is off so the body tumbles, and the heater lines are left powered under thermostat, which is what the operations manual recommends whenever the power budget allows (`manual/03_tcs.md` §6). The environment is the cold season: 1322 W/m² at aphelion, albedo 0.25, outgoing longwave radiation 218 W/m².

**Inputs.** The full `tcs.yaml network:` block; the cold environment; loads as above (7.7 W with battery losses); thermostat +5/+10 °C, 8 W; β at the simulator's run epoch (−30.4°) for comparison with the simulator, and at −20.8° (the longest eclipse of EOSAT-1's year, the cold-case β of NUMBERS H3).

**Method.** The volume's network harness (`analysis/ch09_harness.py`) builds the network with the simulator's own parser and flux routine and integrates it with an independent solver that includes the thermostats, the duty window, heater failures and cold soaks. The C2O network tool `tools/thermnet` proposed in TOOLS.md is not yet built, so this chapter uses the harness throughout. Tumbling uses the orientation averages the simulator uses when it has no attitude (a quarter of the projected area in the Sun, the sphere-average Earth view factor). The run lasts 16 orbits, and the duty is averaged over the last three. Because the simulator and a strictly energy-conserving model treat the solar array differently (§9.5), the case is run both ways.

**Results.**

**Table 9.2** — Battery heater duty, cold-season load shed with heater lines on (calculated; `analysis/ch09_heater_duty.py`).

| Electrical convention | β = −30.4° (simulator epoch) | β = −20.8° (cold case) | β = −31.2° |
|---|---|---|---|
| Simulator (array at maximum power, surplus discarded) | 52.0 % | 52.3 % | 52.6 % |
| Energy-conserving (array delivers only the load) | 35.8 % | 40.9 % | 35.9 % |
| Simulator engine, same case (OBC_THERMAL_ANALYSIS §8.1) | 49 % | — | — |

The battery's minimum stays at the thermostat's +4.9 to +5.0 °C and its maximum at +10.1 °C in every run. Figure 9.1 shows two orbits of the simulator-convention case at the run epoch.

![Figure 9.1](figures/out/fig_S2_09_1_thermostat.png)

**Figure 9.1** — Battery thermostat cycling over two orbits of the cold-season load shed with heater lines on (simulator electrical convention, β −30.4°). The +Y panel, to which the battery is mounted, swings between −14.8 and +0.8 °C and the structure between −13.7 and −2.1 °C; the heater holds the battery between +5 and +10 °C with three to four cycles per orbit. Grey bands: eclipse.
*[Source: `analysis/ch09_heater_duty.py`, key `fig9_1`.]*

**Sanity checks.** (1) The harness reproduces the simulator engine's 49 % within 3 percentage points at the same epoch, its structure, OBC and battery temperatures in the same case within 0.5 K, and the imager within 1.4 K (Chapter 12, §12.4). (2) The duty can be estimated by hand from the time-averaged balance: the battery sits on average at +7.6 °C against neighbours that average −11.6 °C with the heater off, which requires $0.30 \times 19.2 = 5.75$ W, or 72 %; the network value is lower because the heated battery warms its +Y panel by several kelvin, so the real sink is warmer than the heater-off sink (the caveat of §9.1.1). The fixed-sink estimate is therefore conservative, as it should be. (3) On the energy-conserving convention the longest eclipse (β −20.8°) gives the highest duty, 40.9 % against about 36 %; on the simulator convention the three epochs lie within 0.6 points of each other (52.0 to 52.6 %). β −20.8° therefore stays the cold-case β for the battery, with β −31.2° equal to it within the model's resolution.

**Verdict.** The worst predicted duty, 52.6 % on the conservative convention, is inside GEVS's 70 % ceiling. On the last orbit the heater ran for 6.96 Wh, 3.08 Wh of it during the 33-minute eclipse: 3.1 % of the BPX's 100 Wh capacity, and less than the load-shed spacecraft's own eclipse drain of 7.7 W × 0.556 h = 4.3 Wh.

### 9.2.4 Worked example WE9.3: the BPX integrated heaters against the configured 8 W

The GomSpace BPX datasheet describes four integrated heating elements with their own sensors, 6 W in total, under software control with a manual default [BPX]. EOSAT-1's configuration models one 8 W battery heater. The two are not obviously the same device (open question Q2 in PLAN.md), so the design has to be checked with both.

**Inputs.** As WE9.2 at β −20.8°, heater 6 W or 8 W, thermostat unchanged.

**Results.**

**Table 9.3** — Battery heater options in the cold-season load shed, β −20.8° (calculated; `analysis/ch09_heater_duty.py`).

| Heater | Authority P/G (K) | Duty, simulator convention | Duty, energy-conserving | Battery min (°C) |
|---|---|---|---|---|
| 8 W (configured) | 26.7 | 52.3 % | 40.9 % | +5.0 |
| 6 W (BPX integrated) | 20.0 | 70.2 % | 53.6 % | +4.9 |

**Sanity check.** Duty scales close to $1/P$ when the required average power does not change: 52.3 % × 8/6 = 69.7 %, against 70.2 % computed. The small difference is the network feedback: a heater that runs longer at lower power warms the +Y panel slightly differently.

**Verdict.** With the BPX's own 6 W heaters the battery still holds its band, but the conservative duty reaches the GEVS ceiling (70.2 %), which leaves no reserve for a degraded bus voltage (§9.1.1: 69 % of rating at 24.0 V) or for model error. The configured 8 W is consistent with the 70 % rule; the datasheet's 6 W is not, unless the energy-conserving convention is accepted as the design basis. This is recorded as design-review finding **S2-DR-09** with three options: confirm that the configured 8 W heater exists in addition to, or in place of, the BPX's elements; reduce the heat leak of the battery mount (a lower-conductance bracket, Chapter 5); or accept the energy-conserving case as the design case after the test correlation of Chapter 14 has shown which convention the hardware follows.

---

## 9.3 Software control, redundancy and FDIR

### 9.3.1 Mechanical backup to software loops

A thermostat can be a bimetallic switch bonded next to the heater, or a few lines of flight software reading a thermistor and commanding a power switch. Each has failure modes the other does not.

A **mechanical thermostat** is autonomous and independent of the OBC: it works during boot, after a processor reset and in any software mode. Its setpoints are fixed at manufacture with a tolerance of a few kelvin, it cannot be retuned in flight, and its contacts can weld shut (a stuck-on heater) or fail open. It also tells the ground nothing unless a separate sensor and current monitor are added.

A **software thermostat** can be retuned by telecommand, can change its setpoints with the operating mode, can enforce duty limits and can report its state and duty in housekeeping. It depends on the OBC, the thermistor, the acquisition chain and the power switch, any of which can fail, and it stops controlling when the software that runs it is not running.

Small spacecraft usually fly resistive Kapton heaters switched either by mechanical thermostats or by sensor-based software control [SOA-2026]. A common arrangement uses both in series: the software loop operates the heater within a narrow band, and a mechanical thermostat set a few kelvin lower acts as a backup that closes only if the software fails to heat. Gurumurthy and Malde describe a mode-dependent active control scheme for a LEO nanosatellite with exactly this kind of mechanical-thermostat backup loop [SSC19-WP2-25]. The backup's setpoint must sit below the software band by more than the sum of both tolerances, so that the two never fight, and above the protected limit by enough to cover its own tolerance and the cooling rate during its switching delay.

For EOSAT-1's battery, a mechanical backup would close at about +2 °C and open at about +6 °C: below the software ON point (+5 °C) by more than the combined ±0.5 K sensor and an assumed ±1.5 K bimetal tolerance, and above the 0 °C charge limit by its own tolerance. In normal operation the software loop never lets the battery reach +2 °C, so the backup stays open and invisible; if the software stops, the battery cycles between +2 and +6 °C, still above the charge limit.

### 9.3.2 Heaters in safe mode and load shed

The hardest heater decisions are about what the spacecraft does when power is short. A load-shedding scheme removes loads in stages as the battery's state of charge falls, and every stage has to decide what happens to the heaters. Two principles come from the thermal side:

- **A heater that protects a unit against permanent damage is a survival load.** It is shed only after the units it protects have been switched off or after a deliberate decision that their loss is acceptable.
- **A duty limit has to be compared with the duty the heater needs in the case where the limit applies.** A limit below the required duty is equivalent to a smaller heater, and the node will settle at the temperature that smaller heater can hold.

### 9.3.3 Worked example: EOSAT-1's load-shed heater duty limits

EOSAT-1's flight software implements three heater duty limits through its FDIR configuration (`fdir/fault_propagation.yaml`, wired in `smo_simulator/engine.py`): load-shed stage 1 (state of charge below 30 %) halves the heater duty to 50 %, stage 2 (below 20 %) sets it to 0 %, and stage 3 (below 10 %) sets it to 10 %. The bus-undervoltage cascade, triggered at 25.9 V, limits all heaters to 30 %. Each limit applies to all three circuits, battery included. The rule as implemented forces a heater off whenever its measured duty over the 600 s window reaches the limit.

**Inputs.** As WE9.2 at β −20.8°, simulator convention, with the duty limit applied to the battery and OBC heaters.

**Results.**

**Table 9.4** — Battery temperature in the cold-season load shed under the FDIR duty limits (calculated; `analysis/ch09_heater_duty.py`).

| Duty limit | Where it comes from | Achieved duty | Battery mean (°C) | Battery min (°C) |
|---|---|---|---|---|
| 100 % | no limit | 52.3 % | +7.3 | +5.0 |
| 50 % | stage 1 | 46.0 % | +4.8 | +2.7 |
| 30 % | undervoltage cascade | 31.3 % | −0.7 | −3.5 |
| 10 % | stage 3 | 11.2 % | −8.2 | −11.0 |
| 0 % | stage 2 | 0 % | −12.6 | −15.2 |

**Sanity check.** At 0 % the battery reaches −15.2 °C. The open-circuit run of §9.5.4, in the same case, gives −14.6 °C; the 0.6 K difference is the OBC heater, which the 0 % limit also blocks and the open-circuit run leaves under thermostat. The minimum rises monotonically with the limit.

**Finding S2-DR-08.** Every FDIR heater limit except stage 1 takes the battery below its 0 °C charge limit in the cold season, and stages 2 and 3 take it to −11 to −15 °C. The battery cannot then be charged safely when the Sun returns, which is exactly when a power-emergency spacecraft needs to recharge. The stage ordering is also inconsistent: stage 3, the deeper emergency, restores a 10 % duty that stage 2 had removed. Options for the design review:

1. Exempt the battery heater from the duty limits and limit only the OBC and iodine-reservoir heaters (the reservoir heater is unpowered anyway once stage 3 opens the `prop` line). This is the thermal recommendation.
2. Replace the percentage limits with a lower battery thermostat band in load shed (for example ON +2 °C / OFF +5 °C), which cuts heater energy while keeping the charge limit.
3. Keep the limits and add an operational rule that charging is inhibited below 0 °C, with the recharge strategy that follows from it. This moves the problem to the power subsystem and is the least attractive.

Option 2 can be sized with the same harness before the review: lowering the band by 3 K reduces the required average power by about $0.30 \times 3 = 0.9$ W, roughly 11 percentage points of duty on the 8 W heater.

---

## 9.4 Heater hardware: Kapton foils, thermostats and power lines

Spacecraft heaters are almost always resistive elements: an etched metal-foil track encapsulated in polyimide (Kapton) film, bonded to the unit, its bracket or a doubler plate with a pressure-sensitive or cured adhesive. The ECSS heating handbook treats the element, its attachment and its control as one design [HB31-P11]. The points a CubeSat thermal engineer has to specify are these.

**Watt density and attachment.** The element's power per unit area sets its own temperature above the surface it heats. A poorly bonded heater runs hot, delaminates further and can burn out. Bond lines are inspected (visual, and thermography on a powered heater) and the adhesive must meet the outgassing limits that apply to everything inside the CubeSat (total mass loss ≤ 1.0 %, collected volatile condensable material ≤ 0.1 %) [CDS-14.1].

**Location.** A heater placed on the unit's mounting interface heats both the unit and the structure. One placed on the unit's case heats mostly the unit but couples less evenly into its internals. The controlling sensor should see the heater's effect quickly (to avoid overshoot) but should also represent the part being protected; for a battery that means the cell pack, because a sensor on the heater foil reads mainly the foil.

**Power lines and switching.** EOSAT-1's battery and OBC heaters each have their own switchable power-distribution line (lines 5 and 6, `htr_bat` and `htr_obc` in `subsystems/eps.yaml`), both off at power-on and enabled by telecommand, and the catalyst-bed heater rides on the propulsion line. Separate lines allow the ground to remove power from a failed heater without losing anything else. That is the response to a stuck-on heater whose software switch no longer obeys (§9.5.4).

**Redundancy.** Larger spacecraft fly prime and redundant heater circuits with separate thermostats. A 6U CubeSat usually does not; the BPX's four integrated elements [BPX] give a measure of element redundancy, which is one reason to understand how the configured 8 W heater relates to them (WE9.3).

**Telemetry.** A heater circuit should report its commanded state, its measured duty and, ideally, its current. EOSAT-1 publishes the state of each heater (0x040A, 0x040B, 0x041B), the duty of the battery and OBC heaters (0x040E, 0x040F) and the total heater power (0x0411). It does not publish heater currents. That matters for diagnosing an open circuit (§9.5.4).

---

## 9.5 EOSAT-1's three heaters

### 9.5.1 The design

EOSAT-1 has no external multilayer insulation and cells on five faces (Chapter 1). Its thermal design keeps the bus near room temperature through internal dissipation and coatings, and uses three heaters for three different jobs:

- **Battery heater (8 W, +5/+10 °C).** The battery sits on the +Y wall, the face that never sees the Sun because EOSAT-1's β is negative all year. It therefore runs colder than the electronics, which keeps it well below its +45 °C charge limit in the hot case, and the thermostat keeps it above the charge limit in the cold case. Its duty is 0 % in the hot case, 7–17 % in nominal operations and 37–54 % in the cold-season load shed.
- **OBC survival heater (4 W, −10/−5 °C).** Idle in nominal and safe operations, where the OBC's own 3 W keeps it 4.5 K above the structure; it matters only in a long load shed in the cold season, a cold soak or an anomaly.
- **Iodine reservoir heater (20 W, 85/95 °C hold).** Manual by default; it warms the reservoir for an arc (card NOM-013), holds it in its band while the thruster fires, and is switched off at the end of every arc, because a hot reservoir loses iodine vapour. It draws from the `prop` line. Until 4 December 2026 this was a 12 W catalyst-bed heater holding 190–230 °C for the former monopropellant thruster.

A note on the model behind the numbers. The simulator removes the full maximum-power output of each solar cell face from that face's absorbed heat, whether or not the electrical load uses it (`eps_basic` publishes the array's maximum-power currents and `tcs_basic` subtracts them). In a spacecraft whose battery is full, the unused part stays on board as heat, in the cells or in a shunt regulator. The difference makes the simulator up to 6 K colder than an energy-conserving model in the cases studied here. Chapter 12 (§12.8) records it as finding S2-DR-12. For heater sizing the simulator's convention is the conservative one, and this chapter uses it for every verdict, showing the energy-conserving result alongside.

### 9.5.2 Worked example WE9.4: iodine reservoir warm-up

**Inputs.** `tcs.yaml`: reservoir capacitance 200 J/K (0.378 kg of iodine at 145 J/(kg·K) and the matrix, tank and heater block), conductance to the propulsion module 0.057 W/K, heater 20 W, thermostat 85/95 °C; arm interlock at 80 °C and over-temperature limit 110 °C, below the 113.7 °C melting point (`prop.yaml`). The module (600 J/K) is coupled to the structure by 0.4 W/K and to the −X panel by 1.0 W/K. Start at +15 °C [ASSUMPTION: the start the design note uses; the nominal case of Table 6.1 has the reservoir between +6.0 and +10.6 °C].

**Method.** Closed form with the sink at the starting temperature, from §9.1.2: $\tau = 200/0.057 = 3509$ s, authority 350.9 K, and

$$t_{80} = -3509\,\ln\!\left(1 - \frac{80 - 15}{350.9}\right) = 719\ \mathrm{s}.$$

Second route: a two-node numerical integration in which the module starts at +10 °C and is free to warm through its own conductances (`scipy.integrate.solve_ivp`).

**Results.** The reservoir reaches the 80 °C arm threshold 719 s (12.0 min) after the heater is switched on by the closed form and 729 s by the two-node model, in which the module warms by 1.5 K. Starting from 0 °C the time is 908 s, and from −10 °C it is 1040 s. The warm-up costs 4.0 Wh. Holding the reservoir at 90 °C with the module at +10 °C needs $0.057 \times 80 = 4.6$ W, a 22.8 % duty on the 20 W heater; while firing, the discharge returns about 3 W to the reservoir and the duty falls (S5 Chapter 14). The simulator, with its full network, measured 800 s from 15 °C to 80 °C (design note §11.1).

![Figure 9.3](figures/out/fig_S2_09_3_catbed.png)

**Figure 9.3** — Iodine reservoir warm-up from +15 °C: closed form with the sink at the starting temperature, and the two-node numerical solution with the propulsion module free. The reservoir crosses the 80 °C arm threshold at 12.0 min and approaches the 85–95 °C thermostat band; the iodine melting point, 113.7 °C, lies 18.7 K above the band's top.
*[Source: `analysis/ch09_heater_duty.py`, key `WE9_4`.]*

**Sanity checks.** The two routes agree within 10 s (1.4 %). The early heating rate, $20/200 = 0.10$ K/s, matches the initial slope of Figure 9.3 (6 K per minute). The closed form here is the faster one because its sink stays at +15 °C while the two-node module starts at +10 °C. The simulator's 800 s is 11 % longer than the closed form, as expected for a network in which the module and its −X radiator also absorb heat.

**For operations.** The warm-up step in NOM-013 must allow at least 12 minutes from +15 °C and up to 17 minutes from −10 °C before the arm interlock clears. With the former catalyst bed the same step needed 19.6 minutes to 190 °C and a 69.5 % hold duty (8.3 W), so the iodine reservoir is quicker to arm and cheaper to hold. Its heater must be switched off at the end of each arc: the reservoir's large time constant keeps it above 75 °C for many minutes, and the simulator loses iodine vapour throughout that cool-down (114.6 mg per arc; design note EOSAT1_IODINE_BASELINE.md §11.1).

### 9.5.3 Stuck-on battery heater

A heater whose switch has failed closed delivers its full power regardless of the thermostat. For the battery, the danger is the +45 °C charge limit and the red-high limit at the same value.

**Inputs.** The battery heater forced on from the periodic steady state of two cases: nominal operations with the cooler off (battery starting at +8.0 °C) and the hot case of Chapter 11 (imaging all orbit in the hot environment, battery starting at +19.3 °C). Simulator convention.

**Results.** The initial heating rate is $8/540 \times 60 = 0.89$ K/min. In nominal operations the battery reaches the +40 °C yellow-high limit after 127 min and settles at a mean of +41.2 °C with peaks of +43.7 °C, just below red. In the hot case it reaches +40 °C after 29 min and +45 °C after 43 min, and would settle at a mean of +55.9 °C (peaks +58.5 °C), above the charge limit and close to the +60 °C discharge limit.

**Response.** The FDIR rule `tcs_battery_overtemp` fires at +45 °C, reduces the charge rate and commands an emergency heater-off. A heater that is stuck on does not respond to a software off command, so the effective action is to open power line 5, which removes power from the element whatever its switch is doing; the operations manual specifies that sequence (`manual/03_tcs.md` §3.3). In the hot case the ground has about 14 minutes between the yellow and red limits to recognise the signature and act, or the onboard rule must open the line itself. In the simulator a duty limit of 0 % also stops a stuck-on heater, because the limit is applied after the stuck-on state in `tcs_basic.tick`. Real hardware would not behave that way, since a welded relay ignores software. That is recorded as minor finding S2-DR-10 so that trainees do not learn a recovery that would fail in flight.

### 9.5.4 Open-circuit battery heater

An open-circuit heater is commanded on and draws nothing. In EOSAT-1's simulator, as on many spacecraft, the power system still bills the heater's nominal power, because the heater line's consumption is computed from the commanded state rather than measured.

**Results.** In the cold-season load shed at β −20.8° with the battery heater open, the thermostat commands the heater on continuously (duty 100 %) while the battery falls to a mean of −11.9 °C and a minimum of −14.6 °C.

**Signature in telemetry.** The heater state (0x040A) stays 1 and the duty (0x040E) climbs to 100 %, while the battery temperature (0x0407) keeps falling through the +5 °C ON point with no change in slope. The heater is on, and nothing happens. A stuck-on heater shows the opposite: the state stays 1 while the temperature rises through the OFF point. Without a heater current measurement the open circuit can only be inferred from the thermal response, and the inference takes about one battery time constant (30 min) to become unambiguous. That argues for publishing heater currents if the power-distribution unit can measure them. Card EMG-006 in O1 uses this signature.

### 9.5.5 Summary of the EOSAT-1 heater design

**Table 9.5** — EOSAT-1 heater design summary (sources as listed).

| Item | Battery | OBC | Iodine reservoir |
|---|---|---|---|
| Power, thermostat | 8 W, +5/+10 °C | 4 W, −10/−5 °C | 20 W, 85/95 °C (auto; manual by default) |
| Authority P/G, τ | 26.7 K, 1800 s | 6.1 K, 481 s | 350.9 K, 3509 s |
| Worst-cold duty (conservative) | 52.6 % (cold-season load shed, β −31.2°; 52.3 % at β −20.8°) | 0 % in every design case; cycling under a −20 K soak (Ch. 12) | 22.8 % holding 90 °C with the module at +10 °C (former bed: 69.5 % at 210 °C) |
| 70 % rule | met (WE9.2); at the limit with 6 W (S2-DR-09) | met | not applicable (operational hold) |
| Failure signatures | stuck-on: +45 °C in 43 min (hot case); open: −14.6 °C, duty 100 % | — | — |
| Open findings | S2-DR-08 (FDIR duty limits), S2-DR-09 (6 W vs 8 W) | see Chapter 12 | — |

---

## Summary

A heater is sized from the cold-case balance $P = G(T_{\min} - T_s) - Q$, rated up by the 70 % duty ceiling and down by the lowest bus voltage, and characterised by two numbers: its authority $P/G$, the rise it can produce against a fixed sink, and its time constant $C/G$, the speed at which it does so. In a network the heated node usually rises by more than $P/G$, because the heat warms its neighbours on the way out, so $P/G$ is the conservative basis for sizing. Thermostat bands are built from the protected limit upwards: sensor accuracy, sampling overshoot and the sensor-to-unit offset set the minimum hysteresis and the minimum distance of the ON point from the limit, and for a heater-controlled unit the modelling uncertainty is replaced by a duty check.

On EOSAT-1 the battery heater has 26.7 K of authority and runs at 54 % in the worst case on the conservative model, inside the 70 % rule. The BPX's own 6 W heaters would reach the rule exactly (S2-DR-09). The OBC heater has only 6.1 K of authority and is a survival heater, idle in every design case. The catalyst bed needs 19.6 minutes to preheat from +10 °C. The FDIR's heater duty limits apply to the battery heater too, and in the cold season all but the mildest of them take the battery below its 0 °C charge limit, a finding (S2-DR-08) that the design review should close by exempting the battery heater. Stuck-on and open-circuit heaters have opposite telemetry signatures; the open circuit can only be inferred from the thermal response unless heater currents are measured.

## Problems

1. **Heater for a cold unit.** A unit with 0.2 W/K to a sink at −30 °C and no internal dissipation in the cold case must stay above −10 °C. Find the steady heater power needed and the installed power under the 70 % rule. *Answer: 4.0 W; 5.7 W.*

2. **Hysteresis.** A software thermostat reads a ±0.5 K thermistor every 60 s. At the thresholds the node heats at 0.70 K/min with the heater on and cools at 0.77 K/min with it off (EOSAT-1's battery in WE9.2). Find the minimum hysteresis. *Answer: 2 × 0.5 + (0.70 + 0.77) × 1 = 2.5 K. EOSAT-1's 5 K band is twice that.*

3. **Eclipse energy.** In the cold-season load shed the battery heater was on for 23.1 minutes of the eclipse (WE9.2, last orbit). What energy does it draw from the battery per eclipse, and what share of the 100 Wh capacity is that? *Answer: 3.08 Wh; 3.1 %.*

4. **Stuck-on heater.** Using $dT/dt \approx P/C$, estimate how long the 8 W heater takes to raise the 540 J/K battery from +19.3 °C to +45 °C, and compare with the network result for the hot case. Explain the difference. *Answer: 25.7 K at 0.89 K/min gives 28.9 min; the network gives 43 min because the battery loses an increasing share of the 8 W to the +Y panel and structure as it warms.*

5. **Open circuit.** List the telemetry an operator would see in the first hour after the battery heater goes open-circuit in the cold-season load shed, and give the battery temperature after one time constant if it starts at +5 °C and its heater-off equilibrium is −12 °C. *Answer: 0x040A = 1, 0x040E rising to 100 %, 0x0411 showing 8 W billed, 0x0407 falling through +5 °C without a change of slope; after 30 min, $-12 + 17e^{-1} = -5.7$ °C.*

6. **Mechanical backup.** EOSAT-1's battery software thermostat runs at +5/+10 °C with ±0.5 K sensors. A bimetal thermostat with ±1.5 K tolerance is to be added in series as a backup. Choose its nominal ON and OFF points so that it never closes while the software is working and always keeps the battery above 0 °C. *Answer (one solution): ON +2.5 °C, OFF +6.5 °C; the ON point is 2.5 K below the software ON point (more than 0.5 + 1.5 K) and its worst-case closing temperature, +1.0 °C, remains above 0 °C.*

7. **Load-shed order.** The OBC heater shares the load-shed duty limits with the battery heater (§9.3.3). Using Table 9.1 and the result that the OBC heater's duty is 0 % in every design case, argue whether the OBC heater should be shed before or after the battery heater, and what the duty limit should be for each. *Answer: shed the OBC heater first; it is idle in every design case and only matters in a soak or anomaly, while the battery heater needs 54 % in the worst case. Limit the OBC heater freely; exempt the battery heater or lower its band (option 2 of S2-DR-08).*

8. **Warm-up from cold.** How long does EOSAT-1's iodine reservoir take to reach 80 °C from −10 °C, and what installed power would bring that down to 12 minutes from the same start? *Answer: 1040 s (17.3 min); solving $720 = -3509\ln(1 - 90\,G/P)$ with G = 0.057 W/K gives P = 27.7 W.*
