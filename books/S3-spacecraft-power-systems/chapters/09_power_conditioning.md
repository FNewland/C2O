# Chapter 9 — Power conditioning and charge control

> **Recommended background.** Chapter 3 (the cell I–V curve and its temperature dependence), Chapter 6 (the lithium-ion cell and its equivalent circuit) and Chapter 8 (architectures, and the choice of a series buck MPPT onto a battery-clamped bus for EOSAT-1). ECSS-E-ST-20C Rev.2 §5.7 [ECSS-E-ST-20] and ECSS-E-ST-20-20C on the power-supply interface [ECSS-E-ST-20-20], with its guidelines handbook [ECSS-E-HB-20-20].

Chapter 8 chose the shape of EOSAT-1's power path: series maximum power point trackers (MPPTs), one buck channel per 18-cell string and boost channels for the short body strings, feeding an unregulated bus whose voltage is set by the battery. This chapter fills in what sits inside the boxes of that block diagram. It analyses the switching converter that moves power from an array string at 37 to 53 V onto a bus at 24 to 33.4 V, the algorithm that keeps the string at its maximum power point while its temperature swings by 125 K in each orbit, the charge controller that decides how much of the surplus the battery may take, and the small-signal stability of a bus whose loads draw constant power. Each topic ends in a number for EOSAT-1, and each number is checked against the simulator's own representation of the same hardware, which compresses all of it into a single constant: an MPPT efficiency of 0.97.

## Learning objectives

By the end of this chapter you will be able to:

1. Analyse buck, boost and buck-boost converters in continuous conduction, size the inductor and capacitors, and compute efficiency from a breakdown of conduction, switching, gate-drive and fixed losses.
2. Explain the perturb-and-observe and incremental-conductance MPPT algorithms, simulate one through an orbit, and quantify the energy lost to tracking, including the effect of fast irradiance change and of multiple maxima under partial shading.
3. Design constant-current, constant-voltage (CC–CV) charge control with current, voltage and temperature limits, and compare it with the simulator's state-of-charge taper.
4. Check a battery-clamped bus against constant-power-load instability, specify an output-impedance mask, and design an input filter that does not destabilise the converter behind it.

---

## 9.1 Switching converters

Every power conversion on a small spacecraft, from the array to the bus and from the bus to a 3.3 V logic rail, is done by a switching converter. A linear regulator would dissipate the whole voltage difference times the current; a switching converter chops the input with a transistor at tens or hundreds of kilohertz and filters the result with an inductor and a capacitor, so that ideally no power is lost. Real converters lose part of their throughput (between 1.65 % and 12 % in this chapter's EOSAT-1 examples), and the designer has to know where.

### 9.1.1 The buck converter

The buck converter steps a voltage down. A high-side switch connects the input to a switch node for a fraction $D$ of each period $T_s = 1/f_s$; for the rest of the period a low-side switch (a synchronous rectifier, or a diode in older designs) clamps the switch node to the return. An inductor $L$ carries the current from the switch node to the output, where a capacitor $C_o$ holds the voltage.

In steady state the inductor current must return to the same value at the end of each period, so the volt-seconds across the inductor sum to zero. During the on-time the inductor sees $V_{in} - V_{out}$; during the off-time it sees $-V_{out}$. Setting the average to zero gives the conversion ratio of an ideal buck in continuous conduction:

$$D = \frac{V_{out}}{V_{in}}$$

The same balance gives the peak-to-peak inductor ripple current, the quantity that sizes the inductor:

$$\Delta I_L = \frac{(V_{in} - V_{out})\,D}{L\,f_s}$$

The average inductor current equals the output current $I_{out}$, and the input current is a train of pulses of height close to $I_{out}$ and width $D T_s$, so the average input current is $D\,I_{out}$. Input power equals output power plus losses, which is a useful check on any calculation. The input capacitor supplies the pulsating part of the input current; its root-mean-square (RMS) ripple current is

$$I_{C_{in},rms} = I_{out}\sqrt{D(1-D)}$$

which peaks at $D = 0.5$. The output capacitor sees only the triangular inductor ripple. Without a battery on the output, the output voltage ripple for a capacitor with negligible equivalent series resistance (ESR) is

$$\Delta V_{out} = \frac{\Delta I_L}{8\,f_s\,C_o}$$

On EOSAT-1 the battery sits directly on the converter output and absorbs almost all of the ripple; the output capacitor is sized for the case where the battery is disconnected or its impedance has risen, and for the high-frequency current the battery's inductance blocks (§9.4).

### 9.1.2 The boost and buck-boost converters

The boost converter places the inductor at the input and the switch to the return, so that energy stored in the inductor during the on-time is released at a higher voltage during the off-time. The volt-second balance gives

$$\frac{V_{out}}{V_{in}} = \frac{1}{1-D}$$

and the input current is continuous (the inductor current) while the output current is pulsed. A boost MPPT lets a short string (seven cells, about 15 V at the hot maximum power point) charge a 33.6 V battery. The non-inverting buck-boost combines a buck stage and a boost stage around one inductor and can operate with the string voltage either above or below the bus, which is attractive when the string voltage crosses the bus voltage during the orbit; it pays with four switches in the power path and a higher loss. Chapter 8 traded the three topologies for EOSAT-1 and chose the buck with 18-cell strings, because the hot end-of-life (EOL) string voltage stays above the top of the bus. This chapter checks that the margin is real.

### 9.1.3 Losses and efficiency

A synchronous buck has six loss mechanisms worth computing separately, because they scale differently with load and frequency.

1. **Conduction loss** in the two switches, $D\,I_{L,rms}^2 R_{ds,on}$ in the high-side switch and $(1-D)\,I_{L,rms}^2 R_{ds,on}$ in the low-side switch, where $I_{L,rms}^2 = I_{out}^2 + \Delta I_L^2/12$. It grows with the square of current.
2. **Switching loss** in the high-side switch. During each transition the switch carries current and blocks voltage at the same time. With a linear transition of duration $t_{tr}$ at each edge, the energy lost per edge is about $\tfrac{1}{2}V_{in}I_{out}t_{tr}$, and there are two edges per period,

$$P_{sw} \approx \tfrac{1}{2}\,V_{in}\,I_{out}\,t_{tr}\,f_s \times 2$$

counting turn-on and turn-off. It grows linearly with current, input voltage and frequency.
3. **Gate-drive loss**, $2\,Q_g\,V_{drv}\,f_s$ for two switches. Independent of load.
4. **Dead-time loss.** Both switches are held off for a short dead time $t_d$ at each edge to avoid shoot-through; the low-side body diode conducts, losing $2\,V_F\,I_{out}\,t_d\,f_s$.
5. **Inductor loss**: copper loss $I_{L,rms}^2 R_{DCR}$ and core loss, the latter depending on ripple amplitude and frequency more than on load.
6. **Fixed overhead**: the controller, current and voltage sensing, the microcontroller running the MPPT algorithm, and housekeeping telemetry.

The fixed and gate-drive terms dominate at light load, the conduction term at heavy load, and the switching term at high input voltage and high frequency. Raising $f_s$ shrinks the inductor (Equation for $\Delta I_L$) and raises the switching and gate losses; the efficiency optimum is a balance that problem 9.2 asks you to locate.

### 9.1.4 Point-of-load converters

Units on a battery-clamped bus see 24.0 to 33.6 V and need 3.3, 5 or 12 V internally. Each unit therefore contains its own point-of-load (POL) converter, usually a buck. EOSAT-1's configuration quotes every unit power at the 28 V line (eps.yaml), so the POL losses are already in the budget; what the POL efficiency changes is where the heat appears. With a POL efficiency of 0.88 `[EXTENSION EXT-S3-08]`, the imager's 5.5 W imaging draw becomes 4.84 W at its 5 V rail and 0.66 W of heat in its converter (problem 9.7). The POL converter also matters to the bus as a load: it regulates its output, so it draws constant power from the bus whatever the bus voltage. Section 9.4 shows why that matters.

### 9.1.5 Worked example 9.1: EOSAT-1's MPPT buck converter

**Inputs.**

- Channel layout. One buck channel per 18-cell string: two per wing and one per ±X face, six in all; the short ±Y and +Z body strings use boost channels (Chapter 5 Table 5.2; Chapter 8 §8.4; `[EXTENSION EXT-S3-10]`). The channel designed here serves one wing string. Its share of the configured wing area (eps.yaml, 0.120 m² of cells per wing) is 0.060 m²; a ±X face string has the same area.
- Converter input power. The simulator's plane-of-array constant $K_{BOL} = 291.2$ W/m² [NUMBERS H2.1] includes the 0.97 MPPT factor; dividing it out gives the power at the converter input, $K_{in} = K/0.97$. The temperature factor in $K$ is that of the 65 °C sunlit array (0.926); at −60 °C the factor is 1.176 (eps.yaml power coefficient −0.0020 /K about 28 °C).
- String voltages from the single-diode fit to the AZUR 3G30-Advanced cell `[EXTENSION EXT-S3-01]`: area 30.18 cm², $dV_{mp}/dT$ = −6.2 mV/K `[EXTENSION EXT-S3-02]`, $dV_{oc}/dT$ = −6.0 mV/K `[EXTENSION EXT-S3-09]`, 18 cells per string `[EXTENSION EXT-S3-03]`, 5 % voltage loss at EOL. The fit reproduces the four datasheet points to the printed precision; its parameters (an effective ideality of 1.77 and series resistance of 0.21 Ω per cell at 28 °C) describe the curve shape and should not be read as junction physics.
- Bus. 24.0 to 33.6 V on the open-circuit line, capped at 33.4 V by the simulator (eps_basic `BUS_CAP_V`).
- Design choices `[ASSUMPTION]`, typical of a small 100 V-class synchronous buck: $f_s$ = 150 kHz; $R_{ds,on}$ = 50 mΩ at 25 °C, 75 mΩ hot; transition time 20 ns per edge (turn-on and turn-off each); gate charge 6 nC at 10 V; dead time 30 ns per edge with a 0.8 V body diode; inductor DCR 0.15 Ω; core loss 0.04 W; channel control and sensing 0.08 W (the MPPT microcontroller is shared by all channels and not charged to this one); maximum duty 0.95; inductor ripple 30 % of output current at the design point.

**Method.** Find the largest power the channel delivers (the wing string at the smallest $|\beta|$ of the year, −20.6°, where the tracked wing sees $\cos\beta$ = 0.936), set the design point at that power with the hot beginning-of-life (BOL) string voltage and a mid-range bus of 30.0 V, size the inductor there, then compute losses at four operating points by iterating output power until input power matches the array power.

**Results.** Table 9.1 lists the string voltages that bound the converter's input.

**Table 9.1** — EOSAT-1 18-cell string voltages from the single-diode fit (`analysis/ch09_cell_model.py`).

| Case | $V_{mp}$ (V) | $V_{oc}$ (V) |
|---|---|---|
| BOL, 28 °C (datasheet reference) | 43.40 | 48.60 |
| BOL, 65 °C (sunlit design temperature) | 39.27 | 44.60 |
| EOL, 65 °C | 37.30 | 42.37 |
| BOL, −60 °C (eclipse exit) `[EXT-S3-07]` | 53.22 | 58.10 |

*[Source: cell parameters SoA2026 Table 3-1 via EXT-S3-01; temperature coefficients EXT-S3-02/09; string length EXT-S3-03]*

The table settles the following design checks, which agree with Chapter 5's string design.

- **Headroom at the top of the bus.** To hold 33.4 V at a maximum duty of 0.95 the input must be at least 35.16 V. The hot EOL string gives 37.30 V, a headroom of 2.15 V. The 18-cell string is therefore just long enough; a 17-cell string (35.23 V hot EOL) would sit on the limit, and any voltage loss larger than the assumed 5 % would remove the margin. Chapter 4's radiation analysis sets that loss, so this headroom is a number to re-run whenever Chapter 4's result changes (finding S3-DR-15).
- **Switch voltage rating.** The cold open-circuit voltage is 58.10 V. With a voltage derating factor of 0.75 `[ASSUMPTION: confirm against the MOSFET rows of ECSS-Q-ST-30-11]` the switch needs a rating of at least 77.5 V, so a 100 V device. A 75 V device would be acceptable only if the wing stays warmer than −42.8 °C at eclipse exit (problem 9.8), which S2's wing thermal model must confirm before anyone relies on it (finding S3-DR-16).
- **Peak input power.** The peak projected area of a wing string is 0.0562 m². At 65 °C BOL that is 16.86 W into the converter; the cold array at eclipse exit raises it to 21.41 W for the first minutes of each sunlit arc. The converter's current ratings are set by the cold case.

The inductor sized at the design point is 291.7 µH, large because the channel current is small; problem 9.1 shows the effect of doubling the frequency. Table 9.2 gives the losses at four operating points.

**Table 9.2** — Loss breakdown and efficiency of one EOSAT-1 wing-string MPPT channel (`analysis/ch09_buck_design.py`).

| Operating point | $V_{in}$ (V) | $V_{out}$ (V) | $P_{in}$ (W) | $D$ | $\Delta I_L$ (A) | Conduction (W) | Switching (W) | Gate + dead time (W) | Inductor (W) | Fixed (W) | Efficiency |
|---|---|---|---|---|---|---|---|---|---|---|---|
| OP1 BOL 65 °C, peak | 39.27 | 30.00 | 16.86 | 0.767 | 0.162 | 0.023 | 0.065 | 0.022 | 0.086 | 0.08 | 0.9836 |
| OP2 EOL 65 °C, bus at cap | 37.30 | 33.40 | 15.47 | 0.898 | 0.080 | 0.016 | 0.051 | 0.021 | 0.071 | 0.08 | 0.9845 |
| OP3 −60 °C eclipse exit | 53.22 | 31.40 | 21.41 | 0.593 | 0.294 | 0.034 | 0.107 | 0.023 | 0.109 | 0.08 | 0.9835 |
| OP4 BOL 65 °C, quarter power | 39.27 | 30.00 | 4.21 | 0.765 | 0.162 | 0.002 | 0.016 | 0.019 | 0.043 | 0.08 | 0.9622 |

*Inductor = DCR + 0.04 W core loss. Duty includes the resistive drop.*

The efficiency is flat near 98 % from a quarter of full power upwards and falls at light load, where the fixed 0.08 W and the gate and core losses do not scale down. Switching loss is the largest variable term at all points, and it is largest at the cold eclipse exit, where the input voltage is highest. Weighting the loss by the power actually delivered over an EOL orbit at the worst-generation β, for the four wing-string channels and the two ±X channels together, gives an orbit-weighted converter efficiency of 0.9828.

At OP3 the inductor ripple reaches 0.294 A peak to peak; an output capacitor of 4.9 µF would hold the ripple to 50 mV with the battery disconnected. The input capacitor must carry 0.329 A RMS at the cold point. Figure 9.1 shows the waveforms at OP1.

![Figure 9.1](figures/out/fig_s3_09_1_buck.png)

**Figure 9.1** — Synchronous buck waveforms of the wing-string channel at the design point OP1: switch-node voltage against the 30.0 V output, inductor current with its 0.162 A ripple about the 0.553 A output current, and the pulsed input current with its 0.429 A mean.

**Sanity checks.** Input power equals output power plus the listed losses at every point (the script iterates to that balance). Input current times input voltage at OP1, 0.429 A × 39.27 V, returns 16.86 W. The duty at OP1, 0.767, sits just above the ideal $V_{out}/V_{in}$ = 0.764 because of the resistive drops, as it should. As a limiting case, setting every loss parameter to zero in the script returns an efficiency of exactly 1 and a duty of exactly $V_{out}/V_{in}$; and the light-load point OP4 loses 0.159 W, of which 0.098 W is fixed or gate-drive loss, so its lower efficiency comes from the terms that do not scale with power, as the loss model says it should. Rojas et al. describe an open lean-satellite EPS built around a bidirectional buck and are a useful companion to this example [Rojas2020].

**What the simulator assumes.** eps_basic multiplies the array power by a single constant, `mppt_efficiency` = 0.97 (NUMBERS note N2), and publishes a string voltage of 32.4 V (`_SA_MPP_V`). The analysis here gives a converter efficiency of 0.983 over the orbit; §9.2 adds the tracking efficiency. The constant is therefore slightly conservative, which is the right direction for a budget. The 32.4 V string voltage is a different matter: a buck converter cannot charge a 33.4 V bus from 32.4 V, and Chapter 8 records that as a design-review finding (finding S3-DR-06, Appendix E). This chapter uses the 18-cell string of EXT-S3-03 throughout.

---

## 9.2 Maximum power point tracking

The array's maximum power point (MPP) moves. Temperature moves it most: the string MPP voltage on EOSAT-1 runs from 53.2 V at eclipse exit to 39.3 V once the wing has warmed (Table 9.1). Irradiance on the body faces moves it in current and slightly in voltage. Ageing lowers it over years. A tracker must follow all three while the converter's output is held by the battery.

### 9.2.1 Perturb and observe

Perturb and observe (P&O) is the simplest tracking algorithm and the one most CubeSat EPSs fly. At each update the controller moves the string voltage reference by a step $\Delta V$, measures the power, and keeps the direction if the power rose or reverses it if the power fell. On a smooth single-peaked P–V curve the operating point climbs to the peak and then oscillates about it across three levels: the MPP and one step either side.

Its behaviour is set by the step and the update rate. The step $\Delta V$ sets the steady-state loss: near the peak the P–V curve is close to a parabola, so the average power lost in a three-level oscillation grows with the square of the step. The update rate times the step sets the slew rate, which must exceed the rate at which the MPP moves, or the tracker falls behind. A third effect is less obvious. P&O assumes that any change in power is caused by its own perturbation. When irradiance rises quickly, power rises at every step whatever the direction, and the algorithm keeps going the same way, which may be away from the MPP. On EOSAT-1 this happens at every eclipse exit, when the Sun's disc emerges from behind the Earth's limb over about ten seconds.

### 9.2.2 Incremental conductance

Incremental conductance uses the derivative condition at the MPP directly. Since $P = VI$,

$$\frac{dP}{dV} = I + V\frac{dI}{dV} = 0 \quad\Longleftrightarrow\quad \frac{dI}{dV} = -\frac{I}{V}$$

The controller compares the measured incremental conductance $\Delta I/\Delta V$ with the instantaneous conductance $-I/V$: if the former is larger the operating point is left of the MPP, if smaller it is right, and if equal it stops. In principle it does not oscillate and it distinguishes an irradiance change (current changes at constant voltage) from a move along the curve. In practice the measurement noise on $\Delta I$ and $\Delta V$ forces a dead band, inside which it behaves much like P&O with a small step. Its advantage is real on spacecraft whose irradiance changes quickly, such as a spinning spacecraft or one with body-mounted arrays rolling through the Sun.

A third family, the fractional open-circuit voltage method, opens the converter periodically, measures $V_{oc}$, and operates at a fixed fraction $k V_{oc}$, with $k$ taken from the I–V curve (for EOSAT-1's hot EOL string, $k$ = 37.30/42.25 = 0.883). It needs no search and cannot be fooled by irradiance ramps, but it loses all output during each measurement and relies on $k$ staying constant with temperature and ageing.

### 9.2.3 Multiple maxima under partial illumination

ECSS-E-ST-20C Rev.2 asks the designer to consider the array's behaviour when part of it is shadowed (§5.2.2.2f) [ECSS-E-ST-20]. When some cells in a string receive less light, they cannot carry the string current. Without protection they would be driven into reverse bias and heat; with a bypass diode across each cell (the EnduroSat wing integrates one [ES-6Uarray]) the shaded cells are bypassed once the string current exceeds what they can generate. The string P–V curve then has two maxima: one at high voltage, where all cells conduct and the string current is limited by the shaded cells, and one at lower voltage, where the shaded cells are bypassed and the lit cells deliver their full current. A hill-climbing algorithm that starts from open circuit finds the first maximum it meets, which is the high-voltage one.

On EOSAT-1, partial shading of a wing string can come from the spacecraft's own appendages: an antenna, the hinge line, or the other wing during an attitude manoeuvre. The cure is a periodic global sweep: every few minutes the tracker scans the full voltage range, records the global maximum, and restarts P&O from there. The sweep costs a fraction of a second of reduced power and removes the trap.

### 9.2.4 Worked example 9.2: P&O tracking through one sunlit arc

**Inputs.** One wing-string channel of EOSAT-1 at 3-year EOL and the worst-generation β (−30.66°, eclipse fraction 0.35756) [NUMBERS H1.4, H1.6]; with the drive tracking, the string sees $\cos\beta$ = 0.860 of full irradiance through the whole sunlit arc. The string model of WE9.1, with the current scaled so that full irradiance corresponds to the converter-input power of the string's 0.060 m² at 65 °C. Wing temperature at eclipse exit −60 °C `[EXTENSION EXT-S3-07]`, warming to 65 °C with a time constant of 400 s `[ASSUMPTION: pending S2's wing thermal model]`. Penumbra crossing time from the Sun's angular diameter (0.533°) and the orbital rate, divided by $\cos\beta$: 9.8 s. P&O at 10 Hz `[ASSUMPTION]` with steps of 0.1, 0.3 and 1.0 V of string voltage, starting from open circuit. For comparison: the ideal tracker (the MPP evaluated every second), a fixed-voltage tracker set at the hot EOL $V_{mp}$ of 37.30 V, and the fractional-$V_{oc}$ tracker with $k$ = 37.30/42.37 = 0.880 and $V_{oc}$ sampled every 5 s.

**Method.** Time simulation at 0.1 s over the 60.7-minute sunlit arc (`analysis/ch09_mppt_sim.py`), integrating the delivered power of each tracker and comparing it with the ideal.

**Results.**

**Table 9.3** — Energy delivered through one sunlit arc by a wing-string channel (EOL, worst β), against an ideal tracker delivering 14.829 Wh at the converter input.

| Tracker | Energy (Wh) | Tracking efficiency | Loss per orbit (Wh) | Efficiency in the first 10 min |
|---|---|---|---|---|
| P&O, 0.1 V step | 14.826 | 99.98 % | 0.002 | 99.95 % |
| P&O, 0.3 V step | 14.804 | 99.84 % | 0.024 | 99.48 % |
| P&O, 1.0 V step | 14.696 | 99.11 % | 0.132 | 99.21 % |
| Fixed voltage 37.30 V | 14.382 | 96.99 % | 0.447 | 86.34 % |
| Fractional $V_{oc}$, $k$ = 0.880 | 14.770 | 99.60 % | 0.059 | 98.63 % |

*[Source: analysis/ch09_mppt_sim.py; out/ch09_mppt.json]*

Figure 9.2a shows the first two minutes of the 0.3 V run on the P–V curves. During the penumbra the power rises at every step, and the tracker walks from 54.9 V at open circuit down to 29.1 V at 10 s, far below the cold MPP near 50 V. Once the irradiance stops rising, the first falling-power reading reverses it, and by 18 s it has climbed back to the MPP. The loss is visible in the first-ten-minute efficiency of 99.48 % against 99.84 % for the whole arc. It is small on EOSAT-1 because the penumbra lasts only about 10 s, while the arc lasts an hour.

![Figure 9.2](figures/out/fig_s3_09_2_po.png)

**Figure 9.2** — (a) P–V curves of a wing string as the wing warms after eclipse exit (EOL, worst β), with the P&O trajectory: during the 9.8 s penumbra the rising irradiance drives the tracker away from the maximum, and it recovers by 18 s. (b) One string at 65 °C with four of its 18 cells shaded to 30 %: two maxima, with P&O from the open-circuit side settling on the local one.

The fixed-voltage tracker shows why a tracker is worth having on a spacecraft with large temperature swings. It is set for the hot array, so for the first minutes after eclipse, when the cold string's MPP sits 15.91 V higher, it operates far down the current-source side of the curve and delivers 86 % of the available energy. Over the arc it loses 0.447 Wh per channel, 3.0 % of the energy. The fractional-$V_{oc}$ tracker does better than that but worse than P&O, because the ratio $V_{mp}/V_{oc}$ of the cold string (0.916) differs from the hot value it was set for.

**Partial shading.** In Figure 9.2b four cells of an 18-cell string are shaded to 30 % of full irradiance. The global maximum, 14.51 W at 28.20 V, has the shaded cells bypassed. The local maximum, 6.56 W at 42.52 V, keeps all cells in circuit at the shaded cells' current. P&O started from open circuit settles at 42.51 V and 6.56 W, 45 % of the power available. A periodic sweep would recover the difference.

**Sanity checks.** The P&O loss grows roughly with the square of the step, as the parabolic approximation predicts: a tenfold larger step raises the loss by a factor of 54 (0.002 to 0.132 Wh), against 100 for a pure square law; the larger step also recovers faster from the penumbra excursion, which offsets part of its steady-state loss. The ideal energy is consistent with WE9.1: 14.83 Wh over the 60.7-minute arc is 14.66 W average at the converter input, below the channel's EOL peak of 15.47 W (Table 9.2, OP2), because the cold early part of the arc lies above that figure and the string spends the rest of the arc slightly below it at the worst β's $\cos\beta$.

**Combined efficiency.** The product of the orbit-weighted converter efficiency and the tracking efficiency of the 0.3 V P&O is 0.9828 × 0.9984 = 0.9812, against the simulator's 0.97. The simulator's constant carries about 1.1 percentage points of margin for effects the model above omits: sensing errors that bias the tracker off the MPP, the global sweeps, converter ageing and temperature, and the boost channels of the short body strings, whose efficiency is lower.

---

## 9.3 Charge control

The battery on a battery-clamped bus is charged by whatever array power the loads do not use. The charge controller's job is to stop that power from charging the battery too fast, too far, or at the wrong temperature. On EOSAT-1 it is the same MPPT converter: when the battery must not take more current, the converter moves its string voltage away from the MPP towards open circuit and the array delivers only what the loads and the permitted charge current need.

### 9.3.1 CC–CV

Lithium-ion cells are charged by the CC–CV method. In the constant-current (CC) phase the charger delivers a current up to a limit (the cell's maximum charge rate, or the array surplus if that is smaller) until the cell's terminal voltage reaches the end-of-charge voltage (EOCV). In the constant-voltage (CV) phase it holds the terminal at the EOCV; as the cell's open-circuit voltage rises towards the EOCV, the current needed to hold it falls, and charge ends when the current drops below a cut-off (C/20 in this chapter's model `[ASSUMPTION]`). Open guidance on lithium-ion charge management for spacecraft is collected in [McKissock2009] and [Ang2021].

The CV phase exists because of the cell's internal resistance. With a series resistance $R_0$ and an RC polarisation $v_{RC}$, the terminal voltage during charge is

$$V_t = V_{oc}(SoC) + v_{RC} + I R_0$$

so the terminal reaches the EOCV while the open-circuit voltage is still below it. Holding $V_t$ at the EOCV gives the current

$$I_{CV} = \frac{V_{EOCV} - V_{oc}(SoC) - v_{RC}}{R_0}$$

which decays as $V_{oc}$ rises. A pack is charged to a pack EOCV equal to the cell EOCV times the series count, and the battery management system (BMS) must also stop charge if any single cell exceeds its own limit, because cells drift apart in state of charge. The GomSpace cell datasheet gives 4.2 V as the safe maximum and 4.0 V as the top of the recommended window [GS-cell]; the BPX pack datasheet quotes its usable energy in the 23.6 to 32.0 V window, a 3.4 A maximum charge current and a charge temperature window of 0 to 45 °C [GS-BPX] `[EXTENSION EXT-S3-04]`.

### 9.3.2 Temperature compensation and inhibits

Charging a lithium-ion cell below about 0 °C risks lithium plating on the anode, which permanently removes capacity and can grow dendrites (Chapter 6). The charge controller therefore needs a temperature input and three rules: no charge below the lower limit of the charge window, a reduced current limit in a band above it, and no charge above the upper limit. EOSAT-1's configuration implements the upper limit as an MCS red limit at 45 °C and the manual's charge inhibit (01_eps.md §5.1); the lower limit is protected by the battery heater's thermostat (ON at +5 °C, OFF at +10 °C, tcs.yaml) and the FDIR rule that returns the heater to thermostat control below +1 °C (fdir.yaml). A heater that keeps the battery above 5 °C keeps it out of the plating region, provided the heater stays on. On EOSAT-1 the battery heater is not in the in-model shed order (simulation.yaml `load_shed.order`), which is right for this reason. The SoC-driven stage 2, however, sets the heater duty to zero at 20 % state of charge (fdir/fault_propagation.yaml), and stage 3 restores only a 10 % duty; a battery that cools below 0 °C in that state and then sees the Sun will be charged cold unless the charge controller itself inhibits charge on temperature. Chapter 11 carries this as finding S3-DR-20.

Some charge controllers also lower the EOCV with temperature, because a hot cell ages faster at high state of charge. The gain is in life; on a three-year LEO mission with the battery held at 5 to 15 °C it buys little.

### 9.3.3 End-of-charge voltage and life

The EOCV is the main life lever the operator controls. Calendar ageing of NMC and NCA cells accelerates at high state of charge and high temperature, so a pack charged to 4.0 V per cell rather than 4.2 V spends its life at a lower average state of charge and loses capacity more slowly, at the cost of about 15 % of its nameplate energy (Chapter 6 quantifies the trade with the open Preger et al. data [Preger2020]). The BPX datasheet's 87 Wh usable window between 23.6 and 32.0 V expresses the same choice [GS-BPX]. EOSAT-1's configuration charges to 33.6 V (4.2 V per cell) with a taper above 90 % state of charge; WE9.3 shows what the 32.0 V alternative does to the bus.

### 9.3.4 Worked example 9.3: the charge after an eclipse

**Inputs.** Periodic orbit at 3-year EOL and the worst-generation β. Instantaneous generation from the closed-form face model of `00_baseline_check.py` ($K_{EOL}$ = 267.2 W/m²), whose orbit average is 45.66 W and sunlit average 71.09 W. Constant load 22.9 W kept through eclipse [NUMBERS H4.3, note N3]. Battery: linear OCV 24.0 + 9.6 SoC V and 100 Wh (eps.yaml), coulombic efficiency 0.94. Two models:

- **A, the simulator's law** (eps_basic): the net array surplus is stored at 94 % efficiency; above 90 % state of charge the charge power is multiplied by $(100 - SoC)/10$.
- **B, CC–CV on an equivalent circuit**: $R_0$ = 0.32 Ω `[EXTENSION EXT-S3-05]`, one RC pair of 0.08 Ω and 300 s `[ASSUMPTION: placeholder for Chapter 6's fit]`, current limited to the smaller of the array surplus, 3.4 A and the CV current; cut-off at C/20 = 0.175 A; re-armed when the terminal falls 0.2 V below the EOCV. EOCV 33.6 V (config) or 32.0 V (datasheet recommendation).

**Method.** Integrate each model at 1 s for six orbits from 80 % and report the last, steady orbit (`analysis/ch09_cccv.py`).

**Results.**

**Table 9.4** — Charge after the longest-generation-deficit eclipse: simulator taper against CC–CV (EOL, worst β, last of six orbits).

| Quantity | A: simulator law | B: CC–CV to 33.6 V | B: CC–CV to 32.0 V |
|---|---|---|---|
| SoC at eclipse exit (%) | 86.97 | 87.79 | 70.53 |
| SoC at eclipse entry (%) | 99.86 | 99.15 | 82.48 |
| CV phase starts after eclipse exit (min) | taper from 90 % at 3.93 | 9.22 | 9.20 |
| Charge ends (min) | 99 % reached at 35.05 | 29.13 | 29.62 |
| Peak charge current (A) | — | 1.507 | 1.582 |

*[Source: analysis/ch09_cccv.py; out/ch09_cccv.json. Model A's state of charge is energy-based (Wh/100 Wh); model B's is charge-based (Ah/3.472 Ah).]*

![Figure 9.3](figures/out/fig_s3_09_3_cccv.png)

**Figure 9.3** — State of charge through one steady EOL orbit at the worst β for the simulator's taper law and for CC–CV on the equivalent circuit at two end-of-charge voltages, with the CC–CV charge current below. The shaded band is the eclipse.

Four results stand out.

1. **The array surplus sets the charge current.** The sunlit surplus is 48.2 W on average, about 1.55 A at 31 V, well below the 3.4 A limit. The CC phase is an array-limited phase, and the 3.4 A limit never acts in nominal operations. It would act after a deep discharge with the spacecraft Sun-pointing and its loads shed, when the sunlit surplus reaches 68.02 W (Chapter 11, WE11.2), about 2.2 A at the bottom of the bus.
2. **Both models refill the battery within about half an hour.** The CC–CV battery reaches its cut-off 29.1 minutes after eclipse exit and then idles for the remaining 31.6 minutes of sunlight. The simulator's taper reaches 99 % at 35 minutes. The battery is full well before eclipse entry, which is the condition that keeps the per-orbit minimum state of charge steady from orbit to orbit.
3. **The models disagree slightly on state of charge because they count different things.** The simulator divides watt-hours by 100 Wh; a real BMS counts ampere-hours. The 12.89 Wh drawn in an eclipse is 0.397 Ah at the 32.5 V mean voltage of the top of the curve, so model B's state of charge swings by 11.36 points where model A's swings by 12.89. Model A's eclipse-exit 86.97 % agrees with the simulator's own nominal run at the worst β (86.86 %, power_budget.py) to 0.11 percentage points, which is an independent check of model A against the production code.
4. **A 32.0 V EOCV costs 17 points of state of charge and leaves the ladder untouched.** On the linear OCV a 32.0 V ceiling is 83.3 % state of charge; the steady orbit then runs between 82.5 and 70.5 %, and the eclipse-exit OCV of 30.77 V stays 2.37 V above the 28.4 V under-voltage flag (problem 9.5). The life benefit of the lower EOCV is available to EOSAT-1 without touching the protection ladder in nominal operations; Chapter 11 shows that it does change the single-cell-failure case.

**Sanity check.** Energy balance of model A over the steady orbit: the sunlit surplus offers 48.19 W × 60.70 min × 0.94 = 45.83 Wh to the battery, against an eclipse draw of 22.9 W × 33.79 min = 12.89 Wh. Once the battery is near full the taper discards the difference, and the state of charge levels off at 99.86 %.

---

## 9.4 Bus stability and impedance

A battery-clamped bus looks like the stiffest possible source: a battery has an internal resistance of a fraction of an ohm. The loads, however, are converters that regulate their outputs, and a regulated converter draws constant power. If the bus voltage rises, a constant-power load draws less current; if it falls, the load draws more. Its small-signal input resistance is negative:

$$R_{in} = \frac{dV}{dI} = -\frac{V^2}{P}$$

A source with impedance $Z_s(f)$ feeding a load with input impedance $Z_{in}(f)$ forms a feedback loop with loop gain $Z_s/Z_{in}$. The interaction is stable, with margin, if the magnitude of the source impedance stays well below the magnitude of the load's input impedance at every frequency up to the load converter's control bandwidth. ECSS-E-ST-20-20 expresses the source side of this as an output-impedance requirement on the power-supply interface, and its handbook gives the rationale and the design guidance [ECSS-E-ST-20-20; ECSS-E-HB-20-20].

### 9.4.1 The negative incremental resistance of the EOSAT-1 bus

The worst case is the lowest bus voltage with the highest load. At 24.0 V with the 26.5 W imaging-orbit load, the bus loads present $-V^2/P$ = −21.74 Ω in aggregate. The largest single unit, a 15 W line (the FPA cooler, or the AOCS in fine pointing), presents −38.4 Ω on its own. This chapter adopts a 6 dB margin, so that the mask on the bus output impedance is half the load magnitude: 10.87 Ω for the whole bus and 19.2 Ω at the input of the 15 W unit.

### 9.4.2 Output impedance and the bus mask

The bus impedance is the battery branch in parallel with the bus capacitance. The MPPT converters, controlled as current sources at their outputs, add little: a current source has high output impedance. With $R_0$ = 0.32 Ω, a 30 mΩ harness and a 0.5 µH loop `[ASSUMPTION]`, and 220 µF of bus capacitance with 50 mΩ ESR `[ASSUMPTION]`, the computed bus impedance is 0.350 Ω from DC to about 1 kHz, falling to the capacitor's ESR above 10 kHz (Figure 9.4). The margin to the bus mask is 35.9 dB, a factor of 62. With the configuration's 0.05 Ω the margin is 48.7 dB. Either way, a battery-clamped bus of this size is stable by a wide margin against its aggregate load, which is one of the reasons the architecture suits a small spacecraft.

The same impedance sets the ripple voltage. At 150 kHz the bus impedance is 0.048 Ω, so every ampere peak to peak of switching current that reaches the bus produces 48 mV peak to peak. One MPPT channel's 0.294 A of inductor ripple at the cold eclipse exit would produce 14.1 mV if its output capacitor did not absorb most of it locally; the ripples of six unsynchronised channels add as the root of the sum of their squares.

### 9.4.3 Input filters

The stability problem returns inside each unit. A POL converter needs an input filter to keep its switching current off the bus (Chapter 10 §10.5), and an undamped LC filter has an output impedance that peaks at its resonance, at a magnitude of about $\sqrt{L/C}$ times its quality factor. If that peak reaches the converter's negative input resistance, the converter oscillates. Damping the filter, here with a 0.5 Ω resistor in series with a 47 µF capacitor across the filter capacitor `[ASSUMPTION]`, flattens the peak.

**Worked example 9.4: the 15 W unit's input filter.** Filter 10 µH and 22 µF `[ASSUMPTION]`, characteristic impedance 0.674 Ω, undamped resonance 10.73 kHz. Fed from the bus impedance above and damped as described, the impedance seen by the converter peaks at 0.676 Ω at 8.2 kHz. Against the unit's 38.4 Ω input resistance magnitude that is a margin of 35.1 dB (`analysis/ch09_stability.py`). The filter is safe. Problem 9.6 sizes a filter for 40 dB of attenuation at 150 kHz and checks it the same way.

![Figure 9.4](figures/out/fig_s3_09_4_impedance.png)

**Figure 9.4** — EOSAT-1 bus output impedance with the battery resistance of EXT-S3-05 and of the configuration, and the impedance seen by the 15 W unit behind its damped input filter, against the stability masks derived in §9.4.1.

**Sanity check.** At low frequency the bus impedance must equal the battery branch resistance, 0.32 + 0.03 = 0.35 Ω, which the computed curve does. At high frequency it must tend to the capacitor ESR, 0.050 Ω, which it does above 30 kHz.

---

## Summary

- Each of EOSAT-1's six buck MPPT channels must accept 37.3 V (hot EOL) to 58.1 V (cold open circuit) and deliver 24.0 to 33.4 V. The 18-cell string leaves 2.15 V of headroom at the top of the bus with a 0.95 maximum duty, and the cold open-circuit voltage calls for a 100 V-class switch unless the wing stays above −42.8 °C.
- With the stated part assumptions, a wing-string channel (16.9 W peak at 65 °C, 21.4 W cold) converts at 98 % from a quarter of full power upwards and 96 % at a quarter; the orbit-weighted efficiency of the six buck channels is 0.983. Switching loss is the largest variable term, and is largest at the cold eclipse exit.
- P&O with a 0.3 V step at 10 Hz tracks to 99.84 % over a sunlit arc. The penumbra drives it more than 20 V below the maximum for a few seconds at each eclipse exit. A fixed-voltage tracker loses 3.0 %. Four shaded cells in one string can trap P&O on a local maximum at 45 % of the available power, which a periodic sweep prevents.
- Converter and tracker together reach 0.981, against the simulator's 0.97: the simulator's constant is mildly conservative.
- The battery's charge current after eclipse is limited by the array surplus (about 1.55 A), which stays below the 3.4 A cell limit. CC–CV and the simulator's taper both refill the battery within about 30 minutes; they differ by about one percentage point of state of charge because one counts watt-hours and the other ampere-hours.
- A 32.0 V end-of-charge voltage lowers the operating band to 70.5 to 82.5 % and still leaves 2.37 V above the under-voltage flag at eclipse exit.
- The battery-clamped bus has an output impedance of 0.35 Ω, 36 dB below the magnitude of its constant-power loads' negative resistance at 24 V; a damped 10 µH/22 µF input filter leaves 35 dB at the largest unit.

---

## Problems

**9.1 Inductor ripple.** For the EOSAT-1 wing-string MPPT at OP1 (39.27 V in, 30.0 V out), compute the peak-to-peak inductor ripple with the ideal duty for (a) the 291.7 µH inductor at 150 kHz and (b) 150 µH at 300 kHz. Which design has the smaller inductor, and what does it cost in losses?

**9.2 Where switching equals conduction.** At OP1 ($I_{out}$ = 0.553 A, $V_{in}$ = 39.27 V), with $R_{ds,on}$ = 75 mΩ per switch (hot) and 20 ns per edge, find the switching frequency at which the switching loss equals the total conduction loss of the two switches (ignore ripple). Comment on EOSAT-1's choice of 150 kHz.

**9.3 Step size.** Using Table 9.3, estimate the energy lost per year by the four wing-string channels together with a 1.0 V P&O step instead of 0.1 V. Express it as a fraction of a day's nominal load energy.

**9.4 Cold charge.** Suppose the charge controller limits current to C/5 below 10 °C `[ASSUMPTION]`. For the 3.5 Ah BPX, what is the limit, and how long does it take to restore one longest-eclipse discharge (13.34 Wh) at 31.5 V and 94 % coulombic efficiency? Compare with the 60.7-minute sunlit arc.

**9.5 Lower end-of-charge voltage.** With a pack EOCV of 32.0 V, (a) what state of charge does the linear OCV give at full charge? (b) Using WE9.3, what is the OCV at eclipse exit, and (c) how far is it above the under-voltage flag?

**9.6 Input filter.** Design a second-order LC input filter for a POL converter that attenuates its 150 kHz switching current by 40 dB, using a 22 µF filter capacitor. Give the resonance frequency, the inductance and the characteristic impedance, and check the result against the 15 W unit's 38.4 Ω input resistance.

**9.7 Point-of-load heat.** With POL converters of efficiency 0.88 `[EXTENSION EXT-S3-08]`, (a) how much heat does the imager's converter dissipate while imaging (5.5 W at the line)? (b) How much heat do the POL converters of the fixed nominal loads (18.9 W) dissipate together? Where should the thermal model put it?

**9.8 Switch rating and the cold wing.** With a 75 V switch derated to 0.75, at what wing temperature does the 18-cell string's open-circuit voltage reach the derated limit? Use −6.0 mV/K per cell about 28 °C (EXT-S3-09).

### Answers

9.1 (a) 0.162 A; (b) 0.157 A. The 300 kHz design halves the inductance for about the same ripple and roughly doubles the switching and gate losses (switching 0.130 W instead of 0.065 W at OP1).
9.2 52.8 kHz. At 150 kHz the switching loss is 2.82 times the conduction loss; EOSAT-1's frequency was chosen for a smaller inductor and accepts the higher switching loss.
9.3 2887 Wh per year, 5.25 days of nominal load energy.
9.4 0.70 A; 38.6 minutes, within the sunlit arc but leaving 22.1 minutes for the CV phase.
9.5 (a) 83.3 %; (b) 30.77 V; (c) 2.37 V.
9.6 15 kHz; 5.12 µH; 0.48 Ω, 38.0 dB below 38.4 Ω before damping is considered.
9.7 (a) 0.66 W; (b) 2.27 W, in the units' own thermal nodes, which tcs.yaml already does by putting each line's whole power into its unit.
9.8 −42.8 °C.

*[Source: analysis/ch09_problems.py; out/ch09_problems.json]*

---

## References

- [ECSS-E-ST-20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022. https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/
- [ECSS-E-ST-20-20] ECSS, *Space engineering — Electrical design and interface requirements for power supply*, ECSS-E-ST-20-20C, 15 April 2016. https://ecss.nl/standard/ecss-e-st-20-20c-space-engineering-electrical-design-and-interface-requirements-for-power-supply-15-april-2016-2/
- [ECSS-E-HB-20-20] ECSS, *Space engineering — Guidelines for electrical design and interface requirements for power supply*, ECSS-E-HB-20-20A, 15 April 2016. https://ecss.nl/home/ecss-e-hb-20-20a-space-engineering-guidelines-for-electrical-design-and-interface-requirements-for-power-supply-15-april-2016
- [ECSS-Q-ST-30-11] ECSS, *Space product assurance — Derating – EEE components*, ECSS-Q-ST-30-11C Rev.2, 23 June 2021. https://ecss.nl/list-of-published-ecss-standards-long/
- [Rojas2020] Rojas, J. J., Takashi, Y. & Cho, M., "A Lean Satellite Electrical Power System with Direct Energy Transfer and Bus Voltage Regulation Based on a Bi-Directional Buck Converter", *Aerospace* 7(7), 94, 2020. doi:10.3390/aerospace7070094
- [McKissock2009] McKissock, B., Loyselle, P. & Vogel, E., *Guidelines on Lithium-ion Battery Use in Space Applications*, NASA/TM-2009-215751, 2009. https://ntrs.nasa.gov/citations/20090023862
- [Ang2021] Ang, V. J. & Zimmerman, A. H., *Lithium-ion Battery Standard for Spacecraft Applications*, Aerospace Report TR-RS-2021-00017, 2021.
- [Preger2020] Preger, Y. et al., "Degradation of Commercial Lithium-Ion Cells as a Function of Chemistry and Cycling Conditions", *J. Electrochem. Soc.* 167, 120532, 2020. doi:10.1149/1945-7111/abae37
- [GS-BPX] GomSpace A/S, *NanoPower BPX 100 Wh Datasheet*, DS 1076870 rev. 1.1.0, 2026.
- [SoA2026] Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, 2026, ch. 3.
- [ES-6Uarray] EnduroSat, *6U CubeSat Deployable Solar Array*, product page. https://www.endurosat.com/products/6u-deployable-solar-array/
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/eps.yaml`, `simulation.yaml` (eps), `subsystems/tcs.yaml`, `subsystems/fdir.yaml`; simulator model `smo_simulator/models/eps_basic.py`.
- Further reading (closed): Patel, M. R., *Spacecraft Power Systems*, CRC Press, 2005 [Patel2005].
