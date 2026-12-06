# Chapter 13 — Thermal testing: thermal balance and thermal vacuum

Analysis predicts; a test shows whether the prediction was right and whether the hardware survives the temperatures it will see. A thermal test campaign does two separate jobs with one chamber. The thermal-balance test measures how the spacecraft's temperatures respond to known heat inputs, so that the thermal mathematical model of Chapters 6 and 11 can be corrected (Chapter 14). The thermal-vacuum test takes the hardware past its expected flight extremes, powered and working, to find workmanship faults and to show that it performs at the corners of its range. This chapter sets out the requirements for both tests, shows how a small chamber stands in for the orbit, works out the test temperatures, stabilisation times and chamber hours for EOSAT-1, and ends with a plan for its protoflight campaign.

## Learning outcomes

After this chapter you should be able to:

1. Distinguish thermal-balance and thermal-vacuum tests by purpose, configuration and success criteria.
2. Set test levels, cycles, plateaus, transition rates and stabilisation criteria from ECSS-E-ST-10-03C and GEVS §2.6, and argue a CubeSat tailoring.
3. Plan a test: chamber, shroud, environment simulation, instrumentation, test heaters and the pre-test prediction.
4. Estimate stabilisation time and total chamber time from the network's time constants.
5. Plan EOSAT-1's protoflight thermal campaign [EXTENSION X7] and recognise where its unit ranges constrain it.

## 13.1 Why test: thermal balance and thermal vacuum

The two tests are often run back to back in the same chamber, and on a CubeSat they are sometimes merged, so it helps to be clear about what each one is for.

A **thermal-balance (TB) test** is a measurement. The spacecraft sits in vacuum facing a cold, black shroud, its faces receive heat that represents a chosen orbital case, its units dissipate their flight powers, and the test waits until every temperature has stopped changing. The data set is a list of steady temperatures and heater powers for each case. Nothing in a balance test needs to be extreme; the cases are chosen so that the model's uncertain parameters (contact conductances, effective emittances, internal radiation) show up clearly in the measured temperatures. GEVS requires balance testing at subsystem and system level using the worst-case hot and cold environments from mission analysis, and states that the balance temperatures and powers are used to correlate the thermal model [GEVS]. ECSS-E-ST-31C makes the same link between the balance test and the model that is used for flight predictions [ECSS-E-ST-31C].

A **thermal-vacuum (TV or TVAC) test** is a stress and performance test. The hardware is cycled between hot and cold plateaus beyond its predicted flight temperatures, operating and monitored, and is switched on at the cold and hot non-operating extremes to show that it starts. The data are pass or fail: the unit worked throughout and its performance stayed inside its specification. Thermal cycling finds what an ambient bench test cannot, such as solder joints that crack under cyclic strain, connectors that open when cold, oscillators that lose lock, and software that misbehaves when a sensor reads near the end of its range. Vacuum adds outgassing, corona and the loss of convective cooling that the bench gives free.

**Table 13.1** — Thermal balance and thermal vacuum compared.

| Aspect | Thermal balance | Thermal vacuum |
|---|---|---|
| Purpose | Measure the thermal design; correlate the model | Find workmanship faults; demonstrate performance at the extremes |
| Temperatures | Flight-like cases (hot, cold, survival); not beyond prediction | Beyond the allowable range by a margin (protoflight 10 °C, GEVS) |
| Environment simulation | Representative: absorbed fluxes per face, flight dissipation | Coarse: shroud and plate drive the hardware to the plateau |
| Duration driver | Stabilisation to < 0.1 °C/h for 4 h | Number of cycles and dwell at each plateau |
| Instrumentation | Dense: every model node, heater powers, environment heat flux | Enough to control and to show every unit reached its level |
| Success criterion | Data quality; model correlates (Chapter 14) | No failure; performance in specification; turn-on demonstrated |
| Model input | Essential | Not needed, except for the pre-test prediction of levels |

*[Source: GEVS §2.6.2.3, §2.6.3, §2.6.4; ECSS-E-ST-10-03C.]*

### 13.1.1 What the tests verify

In the language of ECSS-E-ST-10-02C, test is one of four verification methods, with analysis, review of design and inspection [ECSS-E-ST-10-02C]. Most thermal requirements are verified by analysis, because no ground test can reproduce the orbit. The test does not replace that analysis; it verifies the model the analysis uses (balance) and the hardware's ability to work over the range the analysis predicts (vacuum). A thermal requirement such as "the battery shall stay between 0 and +45 °C while charging in all mission phases" (Chapter 1) is closed by analysis with a correlated model, and the correlation is the test evidence. A requirement such as "the OBC shall operate from −35 to +75 °C at protoflight levels" is closed by test.

### 13.1.2 Where the tests sit in the lifecycle

Thermal testing happens in Phase D. Units are normally tested at unit level by their supplier, then the integrated spacecraft at system level; a small spacecraft may test only at system level. The test readiness review (TRR) before the campaign checks that the article is in its flight configuration, the procedure is approved, the instrumentation is calibrated and the pre-test predictions exist. The campaign's reports go to the qualification or acceptance review (QR/AR), where the correlated model and the test results together close the thermal verification items (Chapter 1, Section 1.3).

## 13.2 Requirements and levels

### 13.2.1 ECSS-E-ST-10-03C

ECSS-E-ST-10-03C Rev.1 is the European testing standard. It defines thermal vacuum and thermal balance tests at equipment and space-segment level for each model type (qualification, acceptance, protoflight), with their margins, tolerances and number of cycles, and its companion handbook ECSS-E-HB-10-03A explains how to design and tailor a test programme [ECSS-E-ST-10-03C; ECSS-E-HB-10-03A]. This book uses the ECSS temperature chain set out in Chapter 1 and recorded in EOSAT1_EXTENSIONS X2: a prediction carries 10 K of uncertainty before correlation and 5 K after; the acceptance range lies 5 K beyond the design range, and the qualification range 5 K beyond acceptance. Read in Chapter 1's way, with the unit allowable range as the design range, an ECSS protoflight test reaches the design range ± 10 K, the same numbers as GEVS's protoflight margin.

ECSS-Q-ST-70-04C covers thermal cycling of materials, processes and mechanical parts, the evidence a supplier offers that a solder process or an adhesive survives cycling before it is built into a unit [ECSS-Q-ST-70-04C].

### 13.2.2 GEVS §2.6 and Appendix B for CubeSats

GEVS, GSFC-STD-7000B, is NASA Goddard's general environmental verification standard and is openly published [GEVS]. Because it states its numerical test parameters in one place, this chapter takes them from there. Its rule book for flight projects, GSFC-STD-1000, carries the same margins as design rules [GSFC-STD-1000]. The values used below were read from GEVS §2.6 and Table 2.6-1 on 1 December 2026.

**Table 13.2** — GEVS thermal test parameters used in this chapter.

| Parameter | Value | GEVS clause |
|---|---|---|
| Thermal-vacuum margin beyond the allowable flight temperature (AFT) range | qualification 15 °C, protoflight 10 °C, acceptance 5 °C | §2.6.1 |
| Test tolerance on temperature | ±2 °C | §1.13, §2.6.1 |
| Cycles before flight | at least 12, at all assembly levels together; preferred split: 8 before system test (at least 4 at subsystem level), the final 4 at system level | §2.6.3.2.2.1, Table 2.6-1 |
| Dwell at operational plateaus | unit ≥ 4 h; subsystem ≥ 12 h; system ≥ 24 h; survival plateaus ≥ 8 h (system) | §2.6.3.2.3, Table 2.6-1 |
| Transition rate | suggested maximum 1.0 °C/min | Table 2.6-1 note 6 |
| Plateau start (TV) | 98 % of sensors within 2 °C of target, or changing less than 0.1 °C/h | §2.6.3.2.3 |
| Thermal-balance stabilisation | < 0.1 °C/h on all sensors for 4 consecutive hours, and decreasing | §2.6.4.2.5 |
| Heater duty stabilisation | duty repeatable within 5 % over three successive cycles | §2.6.4.2.5 |
| Uncertainty margin | AFT range reduced by 5 °C at each end | §2.6.4.1 |
| Heater duty | below 70 % in the worst cold case | §2.6.4.1 |
| Cold margin for fixed-setpoint, redundant heater control | may fall from 10 °C to 5 °C | §2.6.3.2.1.1 |
| Vacuum | below 1.33 × 10⁻³ Pa usually sufficient | §2.6.2.4.4 |
| Guard heaters | zero-Q heaters and paired sensors on test cables | §2.6.2.4.5 |

*[Source: GEVS, GSFC-STD-7000B (2021), §1.13, §2.6.]*

GEVS Appendix B is a companion for CubeSats. It accepts the §2.6 margins and cycles for CubeSats subject to tailoring, and adds four points that matter for EOSAT-1: a system-level bakeout is generally needed to protect the primary payload; system-level thermal balance is how the analysis and the temperature control are confirmed; the 24 h system dwell is not required, and the dwell may instead follow how quickly the internal temperatures stabilise and how long the performance test takes; and failure-free operation over 100 hours hot and 100 hours cold reduces the risk of missing a temperature-dependent fault, a duration a project should weigh before shortening it. It also notes that a CubeSat's survival case may be unpowered and that small spacecraft are more sensitive to heat leaks through cabling and mounting [GEVS App. B §2.6].

### 13.2.3 Unit, subsystem and system level

GEVS spreads its 12 cycles over assembly levels because faults are cheaper to find early. A CubeSat built from bought units usually depends on the suppliers' unit testing, often unknown or not to the project's levels, and then tests only at system level. The consequence is that the system test has to do the unit tests' work, and the narrowest unit range then sets the system test's plateaus (Section 13.7). D1, *Concurrent Spacecraft Design*, tailors a CubeSat system TVAC to 4 cycles. EOSAT1_EXTENSIONS X7 adopts that tailoring and records the GEVS goal of 12 as the deviation to argue.

## 13.3 Simulating the orbital environment in a chamber

### 13.3.1 Shrouds, cold plates and heater plates

The chamber's job is to replace deep space and the orbital heat inputs. Space is a 3 K black sink; a shroud cooled by liquid nitrogen and painted black approximates it. At 100 K a black shroud radiates σT⁴ = 5.67 W/m², 1.4 % of the 401 W/m² a black surface emits at 290 K, so it is a near-perfect sink for a spacecraft at room temperature. The vacuum must be good enough that gas conduction is negligible against radiation; GEVS gives 1.33 × 10⁻³ Pa as usually sufficient [GEVS §2.6.2.4.4].

For thermal vacuum, the spacecraft is usually bolted to a temperature-controlled plate as well, which drives it between plateaus far faster than radiation alone. For thermal balance, the plate becomes a nuisance, because it adds a conductive path that does not exist in flight. The article is then stood on low-conductance feet of titanium or G10 and the plate held near the article's own mounting temperature, or removed. Figure 13.2 shows the arrangement for EOSAT-1.

![Figure 13.2](figures/out/fig_S2_13_2_chamber.png)

**Figure 13.2** — A 6U thermal-balance arrangement: black LN₂ shroud, absorbed-flux heaters on each body face, controlled plate on isolating feet, and a zero-Q guard heater on the harness where it leaves the article. Schematic.

### 13.3.2 Infrared and solar simulation

Three ways of delivering the orbital heat are in use.

1. **Solar simulation.** Xenon-arc lamps with collimating optics reproduce the Sun's spectrum and parallel beam. It is the only method that tests absorptance and shadowing directly, and it is expensive: few facilities have one, and the beam is far larger than a CubeSat needs.
2. **Infrared plates or lamps.** A heated black plate, or a lamp array, faces each surface. The face absorbs the plate's infrared with its emittance ε, whereas in orbit it absorbs sunlight with α, so the plate power is set so the face absorbs the same total heat as it would in orbit.
3. **Absorbed-flux (skin) heaters.** A thin heater bonded to, or laid against, each external face delivers the orbit's absorbed heat directly as electrical power. The face still radiates to the shroud through its real emittance. This is the cheapest method and the usual one for small spacecraft.

Methods 2 and 3 rest on the same quantity: the heat each face absorbs in orbit. For face *i* with orbit-average absorbed heat $\bar Q_i$ (sun, albedo and Earth IR, less the electricity its cells remove; Chapters 2 and 3), the absorbed-flux heater power is simply

$$P_i = \bar Q_i$$

and the equivalent sink temperature, the temperature of a black IR plate filling the face's view that would deliver the same absorbed heat, follows from $\varepsilon_i A_i \sigma T_{sink,i}^4 = \bar Q_i$:

$$T_{sink,i} = \left(\frac{\bar Q_i}{\varepsilon_i A_i \sigma}\right)^{1/4}$$

**Table 13.3** — Orbit-average absorbed heat and equivalent sink temperature per EOSAT-1 body face, for the three balance cases. Hot operational: the simulator's hot set (1414 W/m², 0.35, 261 W/m²), β −31.2°, nadir. Cold operational: its cold set (1322 W/m², 0.25, 218 W/m²), β −20.8°, nadir. Survival: cold set, β −20.8°, tumbling after the AOCS line is shed. The simulator's sets are used throughout Chapters 13–15 so that every prediction can be compared with simulator runs (Chapter 2, §2.5); at body level they differ from the book's TM-based design sets by about 1 K.

| Face | Hot op. Q̄ (W) | Hot op. T_sink (°C) | Cold op. Q̄ (W) | Cold op. T_sink (°C) | Survival Q̄ (W) | Survival T_sink (°C) |
|---|---|---|---|---|---|---|
| +X | 19.80 | −9.1 | 18.34 | −14.1 | 16.25 | −21.9 |
| −X | 19.80 | −9.1 | 18.34 | −14.1 | 16.25 | −21.9 |
| +Y (never sunlit) | 3.20 | −67.6 | 2.56 | −78.6 | 7.60 | −17.9 |
| −Y (sun side) | 13.61 | +22.1 | 9.09 | −6.2 | 7.60 | −17.9 |
| +Z (zenith) | 5.15 | −12.0 | 5.26 | −10.6 | 4.64 | −18.7 |
| −Z (radiator) | 5.60 | −10.2 | 4.60 | −22.8 | 2.91 | −49.9 |
| **Body total** | **67.15** | | **58.19** | | **55.25** | |

*[Source: `analysis/ch13_chamber.py`, using the configured surfaces (`tcs.yaml network.surfaces`), cell areas and loss stack (`eps.yaml`), the simulator's environment sets and the flat-plate Earth view factor of Chapter 4.]*

The table makes two points a test engineer has to act on. The +Y face, which never sees the Sun, wants a plate near −70 °C in the operational cases, while −Y wants one at +22 °C in the hot case; a single shroud cannot provide that spread, so the faces need separate heaters or plates. And the survival case is milder on +Y than the operational cases, because a tumbling spacecraft shares the Sun between all faces; each face has its own cold case (Chapter 11).

The hot-operational body total of 67.15 W sits beside the 62.65 W that Chapter 2 computes for the nominal environment at the same β (NUMBERS H3); the difference is the hot environment's higher solar constant, albedo and OLR.

### 13.3.3 What an orbit-averaged case does not reproduce

A balance test holds each heater constant, but in orbit a panel's absorbed heat swings with the orbit: the −Y face in the hot case receives between 2.18 and 21.49 W. Two errors follow from replacing the swing by its average.

The first is the swing itself. Panels with time constants of a few minutes (Chapter 5) follow the orbit. In flight the −Y panel runs from +10.1 to +35.9 °C in the hot case; in the chamber it sits at +28.2 °C. The balance test cannot show the panel's extremes, so the model's transient behaviour is checked against flight data instead (Section 14.5).

The second is subtler. Radiation goes as T⁴, which is convex, so a node whose temperature swings radiates more on average than a node held at its mean temperature. A spacecraft absorbing the orbit's average heat at constant temperature therefore settles warmer than the orbit-average of the swinging one. Table 13.4 separates this effect from the configuration change (stowed wings, shroud at 100 K).

**Table 13.4** — EOSAT-1 hot case: flight orbit-average from the transient network against the steady thermal-balance case with orbit-average heater powers.

| Node | Flight mean (°C) | Flight min … max (°C) | Steady, flight network, average inputs (°C) | Chamber (stowed wings, 100 K shroud) (°C) | T⁴ effect (K) | Configuration effect (K) |
|---|---|---|---|---|---|---|
| Structure | +27.67 | +20.04 … +33.80 | +28.37 | +29.14 | 0.70 | 0.77 |
| −Y panel | +26.53 | +10.09 … +35.94 | +27.40 | +28.24 | 0.87 | 0.84 |
| −Z panel | +34.47 | +33.08 … +36.39 | +34.72 | +35.54 | 0.25 | 0.82 |
| OBC | +32.19 | +26.29 … +37.48 | +32.89 | +33.66 | 0.69 | 0.77 |
| Battery | +23.13 | +20.32 … +25.73 | +23.93 | +24.54 | 0.79 | 0.62 |
| Imager | +38.00 | +37.09 … +38.91 | +38.26 | +39.08 | 0.25 | 0.82 |
| Propulsion module | +23.54 | +15.00 … +36.84 | +24.24 | +25.04 | 0.70 | 0.80 |

*[Source: `analysis/ch13_chamber.py`, network of `analysis/ch13_netlib.py`.]*

The network calculations of Chapters 13 to 15 use `analysis/ch13_netlib.py`, a compact explicit implementation of the same node equations as the book's main solver of Chapter 6, written separately so that the two can check each other. It agrees with the simulator's own solver to 4 × 10⁻¹² K in steady state and to the 0.03 K level in transient (Worked examples 14.1 and 14.3). Its load convention differs from Chapter 6's in one place: the AOCS line carries the 12 W configured in `simulation.yaml` instead of the 9 W default of the bare test harness, and in the hot case 8.6 W so that the total matches the simulator's measured 41.6 W.

The chamber reads 1.1 to 1.7 K above the flight mean for every node. About half of that comes from holding the heat constant, and half from stowing the wings, whose 1.0 W/K stowed contact (`tcs.yaml stowed_wing_contact_w_per_k`) and missing radiating area change the ±Y panels' balance. None of this is an error in the test. It means the model must be correlated in the test configuration, with the test's heater powers and shroud, and only then flown in the flight configuration (Section 14.4). Comparing balance temperatures directly with flight predictions would mistake 1.5 K of test configuration for model error, almost a third of the GEVS 5 °C post-correlation uncertainty.

The propulsion module shows the first of these errors at its sharpest. On its 1.0 W/K doubler to the −X panel it swings by 21.8 K over the hot orbit, from +15.0 to +36.8 °C, while the balance case holds it at +25.0 °C. Its hot margin is zero before any firing (Chapter 11, S2-DR-19), so its orbital maximum has to be correlated from transient data, either a transient balance phase that steps the −X heater through the orbit or flight data, and its firing peak from a hot-firing or simulated-arc case.

### 13.3.4 Interfaces and zero-Q guard heaters

Every wire and thermocouple that leaves the article is a conductor to the chamber wall. On a 12 kg spacecraft whose OBC is coupled to its structure by 0.6 W/K, a harness carrying 0.05 W/K to a room-temperature feed-through is not negligible; GEVS Appendix B warns about exactly this for CubeSats. The remedy is a zero-Q guard: a heater on the harness just outside the article, controlled so that a thermocouple pair across a short length of the harness reads no gradient. With no gradient there is no conducted heat, and the article sees the flight boundary [GEVS §2.6.2.4.5]. The same idea applies to the mounting feet in a balance test.

## 13.4 Instrumentation and data

A balance test is only as good as its sensors. EOSAT-1's flight thermistors (X5: one per published node, ±0.5 K, read at 60 s) cover ten of its sixteen nodes, too few for correlation, so the test adds thermocouples. The rule followed here is one test sensor on every network node except the wings, an extra sensor on each body face away from the first so that a gradient across the face would show, a pair on each heater so its power and control can be checked, and a pair on each zero-Q guard. For EOSAT-1 that is 14 + 6 + 6 + 2 = 28 thermocouples.

Three practical points decide whether the data can be used:

- **Placement matches the model.** A sensor must sit where the node's temperature is defined. A thermocouple on a hot resistor of the OBC board measures one component, whereas the node is the 315 J/K avionics stack.
- **Heater powers are measured.** The absorbed-flux heaters' voltages and currents are logged; their powers are inputs to the correlation, and a 2 % power error on the −Y heater in the hot case is 0.27 W, which the model will try to absorb into a conductance.
- **Calibration and uncertainty are stated.** Type T thermocouples with a calibrated reference junction reach a few tenths of a kelvin; the correlation chapter uses σ = 0.25 K for each measurement, the X5 accuracy of ±0.5 K read as two standard deviations.

The flight thermistors are recorded too, through the spacecraft's own housekeeping, because comparing them with the test thermocouples in the same place is the calibration of the sensors operations will rely on (Chapter 15).

## 13.5 Test procedure, stabilisation and duration

### 13.5.1 Stabilisation

A balance case is finished when the temperatures have stopped changing. A node that relaxes exponentially towards its steady value $T_\infty$,

$$T(t) - T_\infty = \Delta T_0 \, e^{-t/\tau}$$

changes at the rate

$$\left|\frac{dT}{dt}\right| = \frac{\Delta T_0}{\tau}\, e^{-t/\tau}$$

and meets a rate criterion $r^*$ at

$$t^* = \tau \ln\!\left(\frac{\Delta T_0}{\tau\, r^*}\right)$$

if the initial rate $\Delta T_0/\tau$ exceeds $r^*$ (otherwise immediately). GEVS then asks for the criterion to hold for 4 h. For a multi-node network the slowest eigenmode sets $t^*$, because the faster modes have died away long before the criterion is met.

The time constant that matters is that of the whole spacecraft. A unit's local time constant, its capacitance over its conductances (Chapter 5), describes how fast it follows its mounting. In a balance test the mounting itself is drifting, and the whole spacecraft can only lose or gain energy by radiating to the shroud.

**Worked example 13.1 — Stabilisation time of EOSAT-1 in a balance test**

*Inputs.* The network of `tcs.yaml` in the chamber configuration: wings stowed, body faces radiating to a 100 K shroud, absorbed-flux heaters at the hot-case powers of Table 13.3, hot-case dissipation (41.55 W, the loads that reproduce the simulator's measured 41.6 W; NUMBERS_ch13). Starting offset ΔT₀ = 5 K on every node; criterion r* = 0.1 °C/h (GEVS §2.6.4.2.5).

*Method 1, single node.* The capacitance of all sixteen nodes is 9859 J/K (with the stowed wings, which are now tied to the body). The body faces' εA is 0.2470 m². At the chamber-steady structure temperature of 302.3 K the linearised radiative conductance to the shroud is

$$G_{rad} = 4\sigma\, \varepsilon A\, T^3 = 1.548\ \mathrm{W/K}$$

so τ = 9859 / 1.548 = 6370 s (1.77 h). The initial rate is 5 K / 6370 s = 2.83 °C/h, and

$$t^* = 6370 \ln\!\left(\frac{5}{6370 \times 2.78\times10^{-5}}\right) = 21\,284\ \mathrm{s} = 5.91\ \mathrm{h}$$

*Method 2, network eigenmodes.* Linearising the network about its chamber steady state gives the matrix $\mathbf{C}^{-1}\mathbf{J}$ (Chapter 6). Its slowest time constant is τ₁ = 7909 s (2.20 h), followed by 5386, 3605 and 2143 s. The slowest mode is slower than the single-node estimate because the imager and its −Z radiator form an island on 0.06 W/K of mounts (Chapter 8) that lags the structure; the island also has a mode of its own, the 5386 s one. The 3605 s mode is the iodine reservoir, 200 J/K behind 0.057 W/K (a local time constant of 3509 s). The iodine module body, 600 J/K on 1.4 W/K, follows the structure closely. The former monopropellant module, 1830 J/K on 0.7 W/K, lagged as well and made τ₁ 9014 s. With τ₁, t* = 24 714 s = 6.87 h.

*Method 3, numerical.* Integrating the full nonlinear network from its steady state plus 5 K, the largest rate among 13 sensor nodes falls below 0.1 °C/h after 7.26 h (Figure 13.3).

*Result.* The balance criterion is met about 7.3 h after a 5 K disturbance, and the case lasts about 11.3 h with the 4 h hold.

*Sanity check.* The single-node method is fastest because it ignores the slow islands; the eigenmode estimate is within 6 % of the numerical result, the remainder being the faster modes' contribution early on. Local time constants confirm that no unit on its own is the bottleneck: structure 311 s, OBC 473 s, imager 651 s, battery 1800 s. A battery left to itself would meet the criterion in 2.30 h; it is the spacecraft-wide mode that takes 7.3 h.

*[Source: `analysis/ch13_stabilisation.py`; NUMBERS_ch13.]*

![Figure 13.3](figures/out/fig_S2_13_3_stability.png)

**Figure 13.3** — Approach to the GEVS balance criterion from a 5 K step: the largest rate among the sensor nodes of the full network, and the decay of the slowest eigenmode alone (τ₁ = 2.20 h). The shaded band is the 4 h hold.

Stabilisation time grows with capacitance and falls with the conductance to the sink, and it is the conductance that the test engineer can change. A colder shroud does not help much, because the spacecraft's own emission dominates. What helps is starting each case close to its end state: running the model beforehand to pick the starting temperatures, and overdriving the heaters for the first hour, can halve the wait. GEVS also offers an energy criterion, in which a zone is stable when its stored-energy change is about 3 % of its dissipation [GEVS §2.6.4.2.5]; for thermostat-controlled heaters, the duty must repeat within 5 % over three cycles.

### 13.5.2 The thermal-vacuum cycle

A thermal-vacuum cycle has four parts: a transition to the hot plateau, a hot dwell with functional tests and a hot turn-on, a transition to the cold plateau, and a cold dwell with a cold turn-on. Plateau temperatures are set on a control point, usually the structure or a reference sensor, so that the units reach their own test levels (Section 13.7). Transitions are limited by GEVS's suggested 1 °C/min and, for a radiatively coupled spacecraft, by how fast the plate and shroud can move the hardware. GEVS asks for testing to start and end with a hot soak where possible, so that outgassed material condenses on the shroud rather than on the optics [GEVS §2.6.5].

### 13.5.3 Duration

**Worked example 13.2 — Chamber time for EOSAT-1's thermal campaign**

*Inputs.* System plateaus on the structure from Section 13.7: hot +45.4 °C, cold −12.8 °C. Article modelled as one node, C = 9859 J/K, coupled to a controlled plate through its rails by 1.0 W/K [ASSUMPTION: four hard-anodised rails clamped to the plate] and to a shroud that tracks the plate. The plate is driven 10 K beyond the target until the article is within 2 °C of it (GEVS's plateau tolerance), and the article's rate is capped at 1 °C/min. Dwell, tailored per GEVS Appendix B: time to 0.1 °C/h from the 2 °C end point plus a 2 h functional test [ASSUMPTION]; or the GEVS system default of 24 h. Fixed blocks [ASSUMPTION]: pump-down 8 h, bakeout 24 h, return to ambient 6 h, three balance cases of 11.26 h each (Worked example 13.1).

*Method.* Integrate each transition numerically; time constants at the plateaus are C/(G_plate + 4σεAT³): 0.97 h hot, 1.38 h cold. Add dwells and fixed blocks.

*Result.*

**Table 13.5** — EOSAT-1 thermal campaign duration.

| Option | TVAC (h) | Total chamber (h) | Total (days) | Hot dwell (h) | Cold dwell (h) |
|---|---|---|---|---|---|
| 4 cycles, tailored dwells (X7) | 59.5 | 131.3 | 5.5 | 19.8 | 22.7 |
| 12 cycles, tailored dwells | 177.0 | 248.8 | 10.4 | 59.3 | 68.2 |
| 4 cycles, 24 h dwells | 209.0 | 280.8 | 11.7 | 96.0 | 96.0 |
| 12 cycles, 24 h dwells | 625.5 | 697.2 | 29.1 | 288.0 | 288.0 |

*[Source: `analysis/ch13_stabilisation.py`.]*

One transition up takes 1.76 h and one down 2.30 h; each tailored dwell is 4.94 h hot and 5.68 h cold.

*Sanity check.* A transition of 58 K at the 1 °C/min cap alone would take 58 min; the computed 1.76 h is longer because the rate falls as the article approaches the plate, as a first-order system must. The tailored 4-cycle option lands at 5.5 days, consistent with the one-week CubeSat TVAC slots that university facilities commonly offer.

The table frames the tailoring decision. Twelve cycles with tailored dwells cost five more chamber days than four, and give 59 hot-dwell hours against 20. Neither tailored option reaches the 100 hours hot and cold that GEVS Appendix B associates with a low risk of missing a temperature-dependent fault; 24 h dwells do, at 12 or 29 days. A project that chooses four cycles accepts that risk and should say so in its verification plan, or recover some of it by a long hot burn-in at unit level, which Appendix B offers as an alternative to extra cycles.

Figure 13.1 lays the tailored option out as a timeline.

![Figure 13.1](figures/out/fig_S2_13_1_profiles.png)

**Figure 13.1** — Notional EOSAT-1 protoflight thermal campaign (tailored, four cycles): pump-down, bakeout at an assumed level, the three balance cases at their measured structure temperatures, four TVAC cycles between the system plateaus, return to ambient. The transitions into the balance cases (2 h each) bring the total in the figure to 137.3 h against 131.3 h in Table 13.5.

### 13.5.4 Turn-on, functional tests and failure criteria

Each plateau carries a functional test: the units powered and exercised, their telemetry compared with expected values, and on EOSAT-1 the full housekeeping set recorded through the flight software. GEVS requires units to show turn-on after soaking at their hot and cold non-operational limits, and subsystems and systems to show hot and cold power-up from their minimal states [GEVS §2.6.2.3]. For a CubeSat that powers up only after separation, the cold start from an unpowered soak is a real flight event (Chapter 12 shows how cold the bus gets in a long load shed), so it belongs in the system test.

Failure criteria are written before the test: any unit outside its performance specification, any reset not commanded, any temperature exceeding its test limit. A failure during the test is logged as a non-conformance and dispositioned before the test continues. GEVS also prescribes how many cycles a unit must repeat after rework, depending on where it failed [GEVS §2.6.2.2.2].

## 13.6 Materials and outgassing: bakeout, TML and CVCM

In vacuum, adhesives, potting, cable insulation and paints release volatile material. Some of it condenses on cold surfaces, such as the imager's optics and the FPA (held at −15 °C), and the radiator. The CubeSat Design Specification limits materials to a total mass loss (TML) of at most 1.0 % and collected volatile condensable material (CVCM) of at most 0.1 %, the screening values of the standard outgassing test, and leaves the TVAC bakeout requirements to the launch provider [CDS-14.1 §2.1.7, §3.2]. GEVS adds that contamination must be measured during the test, at minimum with a temperature-controlled quartz crystal microbalance (TQCM) for the accretion rate and a cold finger to identify the contaminants, though Appendix B waives the TQCM when the CubeSat meets the bakeout time-at-temperature requirement [GEVS §2.6.5; App. B §2.6.2].

For EOSAT-1 the bakeout was set by the lowest non-operating maximum among its units, the BPX battery's +60 °C (X1), and by the launch provider's requirement. The iodine thruster lowers that ceiling. Its published range is an operating range of −40 to +50 °C, with no separate non-operating maximum, and its propellant is a solid that sublimes faster as it warms (vapour pressure 0.28 kPa at 50 °C, against 0.03 kPa at 20 °C, in the iodine baseline note's fit). Baking the assembled spacecraft above +50 °C would take the unit outside its published range and lose iodine; V1 records this for its own bake-out levels as V1-DR-19 and recommends baking the bus without the thruster until the supplier gives a non-operating limit. The campaign of Figure 13.1 places a 24 h bakeout before the balance cases. The imager carries its own decontamination heater (`tcs.yaml` parameter 0x0418 `decontamination_active`), used to drive condensed material off the cold FPA in flight; its first use is a commissioning activity (Chapter 15).

## 13.7 EOSAT-1's thermal test campaign

### 13.7.1 Test temperatures per unit

Chapter 1 showed two ways to read an allowable range. In Chapter 1's reading, X1 takes each unit's datasheet range as its AFT and ECSS design range, and the tests go beyond it. In the stricter reading, the datasheet range is what the unit has been qualified to, and every test level must stay inside it. The difference matters for a CubeSat built from bought units, because the second reading is what the supplier's warranty supports.

**Worked example 13.3 — EOSAT-1 test temperatures per unit**

*Inputs.* Datasheet ranges (X1): BPX battery charging 0 … +45 °C, discharging −20 … +60 °C; iOBC-class OBC −25 … +65 °C; TriScape100 imager operating −10 … +50 °C, survivable −25 … +65 °C. Flight predictions: the simulator's 16-node network, periodic steady state per case [Sim] (OBC_THERMAL_ANALYSIS.md §8.1, `network_summary.json`), operating band over the cases with heater lines on (nominal with and without the cooler, long safe mode, load shed and cold-season load shed with heaters, hot); for the imager, only the cases in which it is powered. Margins: X2 (ECSS) and GEVS §2.6.1 and §2.6.4.1. The battery's cold end is held by its thermostat (ON +5 °C), so its cold design value is the ON setpoint less the 0.5 K sensor accuracy.

*Method.* (a) Chapter 1's reading: GEVS protoflight test = AFT ± 10 °C. (b) Strict reading, ECSS: design = prediction ± 10 K, acceptance ± 5 K more, qualification ± 5 K more; check the qualification range lies inside the datasheet range. (c) Strict reading, GEVS: AFT = prediction ± 5 °C (uncertainty margin), protoflight = AFT ± 10 °C, check against the datasheet; the battery's cold protoflight level uses the 5 °C fixed-setpoint heater rule.

*Result.*

**Table 13.6** — EOSAT-1 unit test levels by three readings (°C). Negative margins are shortfalls.

| Unit | Predicted operating band [Sim] | (a) PF test, AFT ± 10 | (b) ECSS qualification from prediction | margin to datasheet (cold / hot, K) | (c) GEVS PF from prediction | margin to datasheet (cold / hot, K) |
|---|---|---|---|---|---|---|
| Battery (charge range 0 … +45) | +5.0 … +26.9 | −10 … +55 | −5.5 … +46.9 | −5.5 / −1.9 | −0.5 … +41.9 | −0.5 / +3.1 |
| OBC (−25 … +65) | −9.2 … +38.0 | −35 … +75 | −29.2 … +58.0 | −4.2 / +7.0 | −24.2 … +53.0 | +0.9 / +12.0 |
| Imager, operating (−10 … +50) | +10.1 … +38.9 | −20 … +60 | −9.9 … +58.9 | +0.1 / −8.9 | −4.9 … +53.9 | +5.1 / −3.9 |

*[Source: `analysis/ch13_test_levels.py`; predictions [Sim] from `docs/plan_2026-11/obc_thermal/network_summary.json`.]*

*Sanity check.* The OBC row reproduces Chapter 1's chain: its reading (a) is the −35 … +75 °C protoflight band of Figure 1.1. Every reading (a) level exceeds the datasheet by exactly 10 K, as it must when the AFT equals the datasheet range.

These results shape the test plan.

First, reading (a) asks for every unit to be tested 10 K beyond its supplier's rating. An iOBC-class board taken to +75 °C, or a lithium-ion battery charged at −10 °C, is outside what its datasheet supports, and a failure there would not count against the hardware. This is the conflict X7 anticipated where "the AFT is unknown": a datasheet range is a supplier's qualification statement, whereas a GEVS allowable flight temperature is set by the project inside it. It is recorded as finding **S2-DR-13** in Section 13.7.4.

Second, read strictly, the OBC passes under GEVS with 0.9 K to spare at the cold end, but not under the ECSS chain before correlation, which wants it 4.2 K colder than its rating. The 10 K pre-correlation uncertainty is what makes the difference. After the balance test and correlation the ECSS uncertainty falls to 5 K and the cold qualification level rises to −24.2 °C, inside the rating. The balance test is what buys this margin.

Third, the imager's hot end fails both strict readings, because its operating prediction includes the hot case of imaging all orbit, which drives it to +38.9 °C. This is finding S2-DR-11. Chapter 15 shows that operations cannot image all orbit in the hot season anyway, because the cooler loses the detector long before that, so the realistic hot prediction is lower; the point here is that the test plan has exposed a case the operations plan must exclude. The battery's charging range is 1.9 K short at the hot end under ECSS and 0.5 K short at the cold end under GEVS: a heater-controlled cold end tested 5 °C below its 4.5 °C control point lands just below 0 °C. The practical answer is to test the battery's cold plateau with charging inhibited, against its −20 °C discharge range, which it meets easily.

### 13.7.2 System plateaus

In a system TVAC every unit moves with the structure. The hot plateau is limited by the unit that runs hottest relative to its rating, the cold plateau by the one that runs coldest. Taking each unit's offset from the structure in the simulator's hot case and cold-season load shed:

**Table 13.7** — Limits on the system TVAC plateaus set by each unit. Hot: offset from the structure in the hot case; cold: offset in the cold-season load shed, with the imager and battery at their non-operating limits.

| Unit | Hot offset (K) | Structure may reach at most (°C) | Cold offset (K) | Structure may fall at least to (°C) |
|---|---|---|---|---|
| Battery | −7.34 | +52.3 | +3.57 | −23.6 |
| OBC | +3.73 | +61.3 | +5.94 | −30.9 |
| Imager | +4.59 | **+45.4** | −12.22 | **−12.8** |

*[Source: `analysis/ch13_test_levels.py`.]*

The imager sets both plateaus. At the hot end the structure can be taken to +45.4 °C, 11.1 K above its hot prediction of +34.3 °C, short of the 20 K an ECSS qualification margin over an uncorrelated prediction would want (+54.3 °C). At the cold end the imager, sitting 12.2 K below the structure on its isolated radiator, reaches its −25 °C survivable limit when the structure is at −12.8 °C, which is 5.8 K *warmer* than the structure's own cold-season minimum of −18.5 °C. The test cannot take the spacecraft to its own predicted cold case without taking the imager below its survival rating. This is the same physics as the imager-survival finding S2-DR-02 (Chapter 8), seen from the test side: the flight prediction already puts the unpowered imager at −30.8 °C in the cold-season load shed, 5.8 K below its rating, and the test plan has no way to cover that case either.

The answer follows the usual practice for a system with one narrow unit: run the system plateaus at +45.4/−12.8 °C on the structure, rely on the imager supplier's unit test for its own range, and cover the rest of the spacecraft's cold case by unit-level tests or by a cold plateau with the imager's island held warmer by a test heater on the −Z face (which a balance case can model). Whichever is chosen, the decision on S2-DR-02 (heater, standby power or operational rule) changes the cold plateau, so it should be taken before the test procedure is frozen.

### 13.7.3 The campaign

The campaign that results, consistent with X7 and with the series model philosophy of a protoflight model plus engineering models for the avionics [EOSAT1_SERIES_BASELINE]:

1. **Pre-test prediction.** The model is run in the chamber configuration (stowed wings, shroud, heater powers of Table 13.3, flight dissipation) for every case and every plateau; predicted temperatures and heater powers go into the test procedure as expected values with tolerances. GEVS asks that any difference between pre-test prediction and test above 3 °C be assessed [GEVS §2.6.4.5].
2. **Bakeout** at the highest level the battery's +60 °C non-operating maximum and the launch provider allow, with a cold finger, before any cold plateau, and with the iodine thruster removed unless its supplier qualifies it above +50 °C (§13.6).
3. **Thermal balance**: hot operational, cold operational and survival (unpowered or minimal, per GEVS Appendix B), each to < 0.1 °C/h for 4 h, about 11 h each. A fourth, designed case is recommended by Chapter 14 to separate poorly identifiable parameters.
4. **Thermal vacuum**: four cycles between +45.4 and −12.8 °C on the structure, tailored dwells with functional tests and hot and cold turn-on, ±2 °C tolerance, ≤ 1 °C/min. The deviation from GEVS's 12 cycles and 100-hour failure-free goal is argued in the verification plan.
5. **Post-test**: correlation (Chapter 14), flight predictions with 5 K uncertainty, and the verification close-out.

Total chamber time for this plan is 131.3 h, about five and a half days.

### 13.7.4 Design-review finding

**S2-DR-13 — The X1 allowable flight temperatures equal the units' datasheet ratings, so the protoflight test levels lie outside those ratings.** With AFT = datasheet range, GEVS's protoflight margin places every unit's test 10 K beyond what its supplier has qualified (Table 13.6, reading (a)): OBC −35/+75 °C against a −25/+65 °C rating; battery charging at −10 °C against 0 °C. *Options:* (1) re-base X1 so that each AFT lies inside the datasheet range by the protoflight margin, and accept the narrower allowables in the margin analysis of Chapter 11 (the OBC's allowable would become −15/+55 °C, the imager's operating range 0/+40 °C, which the hot imaging-all-orbit case would then violate); (2) obtain the suppliers' qualification data and set the AFTs from the demonstrated qualification range; (3) keep X1 for analysis and test at system level only inside the ratings, as in Section 13.7.2, recording the reduced test margin as a deviation. *Recommendation:* option 2 where suppliers can provide data, option 1 otherwise, so that analysis and test use the same allowables. *Analysis:* `analysis/ch13_test_levels.py`.

## Summary

A thermal-balance test measures the temperatures of a spacecraft under known heat inputs so that its model can be corrected; a thermal-vacuum test takes powered hardware past its flight extremes to find faults and show performance. In a chamber, a black LN₂ shroud stands in for space and per-face heaters or plates deliver the orbit-average absorbed heat; for EOSAT-1 these range from 2.56 W on the never-sunlit +Y face to 19.80 W on ±X. Holding the heat constant and stowing the wings make the chamber read about 1.5 K warmer than the flight orbit-average, so the model is correlated in the test configuration. Stabilisation is governed by the spacecraft's slowest eigenmode (2.20 h for EOSAT-1), which makes each balance case about 11 h long. A tailored campaign of three balance cases and four TVAC cycles needs about five and a half chamber days; GEVS's full prescription would need up to 29. The imager, isolated on its radiator, sets both system plateaus at +45.4 and −12.8 °C, and the datasheet-based allowables of X1 put protoflight levels outside the units' ratings (S2-DR-13).

## Problems

**13.1** For the iOBC-class OBC (−25 … +65 °C), give (a) the band its pre-correlation prediction must lie in under Chapter 1's ECSS reading, (b) the ECSS acceptance and qualification ranges, (c) the GEVS protoflight test range and the band its prediction must lie in after the 5 °C uncertainty margin.

**13.2** Treat the whole of EOSAT-1 in the chamber as one node, C = 9859 J/K, radiating εA = 0.2470 m² to a black shroud at 302.3 K mean temperature. How long does it take to meet 0.1 °C/h from a 5 K offset, and how long is the balance case with its 4 h hold?

**13.3** The battery is held by a fixed-setpoint thermostat at ON +5 °C with ±0.5 K sensors. Using GEVS's 5 °C cold margin for fixed-setpoint heaters, what is its cold protoflight test level, and how should the test plan handle the fact that this lies below the 0 °C charge limit?

**13.4** Explain, with EOSAT-1's numbers for the −Y face in the hot case (orbit-average absorbed heat, minimum and maximum, flight panel temperature range, chamber temperature), why skin heaters at the orbit-average power are no substitute for environment simulation when the question is the panel's extreme temperatures.

**13.5** Compute the total chamber time for EOSAT-1's campaign with 4 and with 12 TVAC cycles, with tailored dwells and with GEVS's 24 h system dwells, using the blocks of Worked example 13.2.

**13.6** Propose a thermocouple count and placement for EOSAT-1's balance test and justify each group.

**13.7** An adhesive of 20 g mass has TML 0.8 % and CVCM 0.05 % in the standard outgassing test. What mass does it lose and how much condensable material could it deposit? Does it meet the CDS limits?

**13.8** Compute the equivalent sink temperature of the −Y face in the hot operational, cold operational and survival balance cases. Why is the survival case the coldest for this face but not for +Y?

**13.9** The battery node (540 J/K) is coupled to its mounts by 0.30 W/K. If its mounts were held fixed, how long would it take to meet 0.1 °C/h from a 5 K offset? Why does the full spacecraft take longer?

### Answers

**13.1** (a) −15 … +55 °C; (b) acceptance −30 … +70 °C, qualification −35 … +75 °C; (c) protoflight −35 … +75 °C, prediction within −20 … +60 °C.
**13.2** τ = 1.77 h; t* = 5.91 h; 9.91 h with the hold.
**13.3** −0.5 °C. Test the cold plateau with charging inhibited, against the −20 °C discharge limit; demonstrate charging only at or above 0 °C.
**13.4** Average 13.61 W, range 2.18–21.49 W; flight panel +10.1 … +35.9 °C; chamber +28.2 °C constant. The test cannot show the panel's 26 K orbital swing.
**13.5** 131.3 h (4, tailored), 248.8 h (12, tailored), 280.8 h (4, 24 h dwells), 697.2 h (12, 24 h dwells).
**13.6** One possible answer: 14 on network nodes, 6 extra on faces, 6 on heaters (pairs on three), 2 on harness guards: 28.
**13.7** 0.16 g lost; at most 0.01 g condensable; yes (TML ≤ 1.0 %, CVCM ≤ 0.1 %).
**13.8** +22.1 °C, −6.2 °C, −17.9 °C. Tumbling shares the Sun among all faces, so −Y loses its permanent sunlight while +Y gains some.
**13.9** τ = 1800 s; 2.30 h. In the spacecraft the mounts drift with the slowest whole-body mode (τ₁ = 2.20 h).

## References

- [CDS-14.1] The CubeSat Program, *CubeSat Design Specification (1U–12U)*, CP-CDS-R14.1, Cal Poly, 2022.
- [ECSS-E-HB-10-03A] ECSS, *Testing guidelines*, 31 May 2022.
- [ECSS-E-ST-10-02C] ECSS, *Verification*, Rev.1, 1 February 2018.
- [ECSS-E-ST-10-03C] ECSS, *Testing*, Rev.1, 31 May 2022.
- [ECSS-E-ST-31C] ECSS, *Thermal control general requirements*, 15 November 2008.
- [ECSS-Q-ST-70-04C] ECSS, *Thermal testing for the evaluation of space materials, processes, mechanical parts and assemblies*, 15 November 2008.
- [GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021.
- [GSFC-STD-1000] NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, Rev. I, 2025.
- Series baseline: `books/kit/EOSAT1_SERIES_BASELINE.md`; EOSAT-1 configuration `sim/configs/eosat1/`; `docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md`.
