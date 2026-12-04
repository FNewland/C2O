# Appendix D — Glossary and symbols

English terms with the chapter where each is introduced or used most. Where ECSS and NASA practice use different words for the same thing, both are given. A French glossary will be added after the author's review, as in the other volumes of the series.

## D.1 Glossary

**AM0 (air mass zero).** The solar spectrum and irradiance outside the atmosphere at 1 AU; 1361 W/m² is the total irradiance used in this volume. Ch. 2, 3.

**Array constant, plane-of-array constant (K).** Power delivered to the bus per square metre of projected cell area: irradiance times cell efficiency times the loss stack. EOSAT-1: 291.2 W/m² at BOL, 267.2 W/m² at three-year EOL. Ch. 2, 13.

**Battery-clamped bus (unregulated bus).** A bus whose voltage follows the battery, here 24.0–33.6 V. Ch. 8.

**Battery charge and discharge regulators (BCR, BDR).** Converters that charge the battery from, and discharge it onto, a regulated bus. Ch. 8.

**Battery management system (BMS).** The circuits that monitor cell voltages and temperatures, balance cells and protect the battery. Ch. 7.

**Beginning of life (BOL), end of life (EOL).** The array and battery states at launch and at the end of the design life (three years for EOSAT-1). Ch. 1, 4.

**β angle.** Angle between the Sun direction and the orbit plane. EOSAT-1: −20.6° to −30.7° over a year. Ch. 2.

**Bypass diode, blocking diode.** A diode across a cell or group of cells that carries the string current when they are shaded; a diode in series with a string that stops reverse current into it. Ch. 5.

**Cauchy projection.** The mean projected area of a convex body over random orientations, one quarter of its surface area; used for a tumbling spacecraft. Ch. 2.

**CC–CV charge.** Constant-current charge to a voltage limit, then constant-voltage charge with a falling current until a termination current. Ch. 9.

**Coulombic efficiency.** Charge out divided by charge in over a cycle. The simulator applies a charge efficiency of 0.94 to power, which mixes coulombic and voltage losses. Ch. 6, 13.

**Cycle life.** The number of charge–discharge cycles at a given depth of discharge before the capacity falls to a stated fraction (usually 80 %) of its initial value. Ch. 6.

**Day-in-the-life test (DITL).** A system test that runs a day of the mission timeline on the flight hardware with a solar-array simulator. Ch. 14.

**Depth of discharge (DoD).** The fraction of the battery's capacity removed in a discharge. Ch. 6, 7.

**Design-review finding.** A problem in the EOSAT-1 baseline found by this volume's analysis and presented with options; numbered S3-DR-01 to S3-DR-26 in Appendix E. Throughout.

**Direct energy transfer (DET).** An architecture in which the array is connected to the bus without a series converter, with a shunt regulator removing surplus power. Ch. 8.

**Displacement damage dose (DDD).** The NRL method of predicting solar-cell degradation from the non-ionising energy deposited by all particles. Ch. 4.

**Eclipse fraction (f).** The fraction of the orbit in Earth's shadow. EOSAT-1: 0.358–0.370 (cylindrical model). Ch. 2.

**Electrical performance test (EPT).** A repeatable functional test of the spacecraft's electrical systems run before and after each environmental test. Ch. 14.

**Electroluminescence imaging.** Imaging the infrared light emitted by solar cells under forward current, which reveals cracks. Ch. 14.

**Energy bucket.** A battery model that tracks only stored energy, with a simple voltage law; the simulator's model. Ch. 13.

**Equivalent 1 MeV electron fluence.** The JPL method of expressing a mixed radiation environment as the fluence of 1 MeV electrons that causes the same damage. Ch. 4.

**Equivalent-circuit model (ECM).** A battery model of an open-circuit-voltage source, a series resistance and one or more RC pairs. Ch. 6, 13.

**Fill factor (FF).** $V_{mp}I_{mp}/(V_{oc}I_{sc})$. 0.868 for EOSAT-1's cell. Ch. 3.

**Flasher (large-area pulsed solar simulator).** A solar simulator that measures a panel's I–V curve during a light pulse of a few milliseconds. Ch. 14.

**GSFC margin.** (available − estimated)/available, against end-of-life capability (GSFC-STD-1000 Table 1.06-1). Compare *system margin*. Ch. 1, 12.

**Inhibit.** An independent break in the power path between the battery and a hazardous function; CubeSats carry several in series. Ch. 7.

**Latching current limiter (LCL).** A solid-state switch that limits a line's current and opens it if the overload persists. Ch. 10.

**Line impedance stabilisation network (LISN).** A network that presents a defined impedance to a unit's power input during conducted-emission measurements. Ch. 10, 14.

**Load shed.** Switching off lines in a set order when the bus voltage falls; EOSAT-1 sheds payload, FPA cooler, transmitter, AOCS and propulsion at 28.4 to 26.1 V. Ch. 11.

**Maximum power point tracking (MPPT).** Operating the array at the voltage that maximises its power, with a converter between array and bus. Ch. 8, 9.

**Open-circuit voltage (OCV).** The battery's voltage at rest, a function of state of charge and temperature. Ch. 6.

**Passivation.** Removing or making safe the stored energy of a spacecraft at end of life. Ch. 12, 15.

**Perturb and observe (P&O).** An MPPT algorithm that steps the operating voltage and keeps the direction that increases power. Ch. 9.

**Point-of-load converter (POL).** A converter inside a unit that produces its low-voltage rails from the bus. Ch. 9, 10.

**Power distribution module or unit (PDM, PDU).** The unit that switches and protects the power lines. In ECSS usage the conditioning and distribution functions together form the power conditioning and distribution unit (PCDU). Ch. 10.

**Protoflight model (PFM), engineering model (EM), qualification model (QM).** Hardware models of the model philosophy; ECSS-E-ST-10-03 and GEVS define their test levels. Ch. 14.

**Remaining factor.** The ratio of a cell parameter after irradiation to its value before. Ch. 4.

**Remove-before-flight pin (RBF).** A pin that holds the power inhibits open until removed before launch. Ch. 7, 14.

**Solar array drive assembly (SADA).** The mechanism that rotates a wing to follow the Sun; EOSAT-1's turns about body Y at up to 1°/s. Ch. 5, 13.

**Solar-array simulator (SAS).** A programmable supply that presents the EPS with the I–V curve of each array channel. Ch. 14.

**Spectral mismatch factor (M).** The correction for the difference between a solar simulator's spectrum and AM0, weighted by the spectral responses of the test and reference cells. Ch. 14.

**State of charge (SoC).** The fraction of the battery's capacity remaining; in the simulator, energy in watt-hours over 100 Wh, in an equivalent circuit, charge in ampere-hours over the capacity. Ch. 6, 13.

**String, section, wing.** Cells in series; strings in parallel on one converter channel or switch; a deployable panel assembly. Ch. 5.

**String yield.** Measured string current as a percentage of what a healthy string would deliver at the present geometry; EOSAT-1 telemetry 0x014C–0x014D. Ch. 11, 15.

**Sustainable duty.** The largest fraction of an orbit a power-hungry mode can run while the budget keeps a stated margin ratio. Ch. 12, 15.

**System margin.** A margin added to a load estimate, (available − estimated)/estimated in this volume's load-referenced form; ECSS-E-ST-20 asks for at least 5 % at acceptance review with one string lost and one cell failed. Ch. 1, 12.

**Test as you fly.** Testing in the flight configuration and sequence wherever possible, and covering every exception by analysis. Ch. 14.

**Under-voltage flag (UV).** The bus voltage at which on-board load shed starts; 28.4 V for EOSAT-1. Ch. 11.

**Verification methods.** ECSS-E-ST-10-02: test (T), analysis (A), review of design (R), inspection (I). NASA practice uses test, analysis, inspection and demonstration; review of design has no direct NASA equivalent, and demonstration is treated in ECSS as a form of test. Ch. 1, 14.

**Verification control document (VCD).** The ECSS document that records, for each requirement, the verification method, level, stage and the evidence that closes it; NASA projects keep the same information in a verification matrix. Ch. 14.

## D.2 Symbols

**Table D.1** — Symbols used in this volume.

| Symbol | Meaning | Unit |
|---|---|---|
| $a$ | orbit radius (semi-major axis) | km |
| $A$, $A_f$, $A_w$ | cell area; of face $f$; of the wing pair | m² |
| $A'(t)$ | illuminated projected cell area | m² |
| β | Sun angle to the orbit plane | deg |
| $C$, $\hat C$ | battery capacity; its estimate | Ah |
| $c_T$ | array power temperature coefficient | 1/K |
| $D$ | converter duty ratio | — |
| $d$ | duty of a mode or unit over an orbit | — |
| DoD | depth of discharge | — |
| $E_m$ | solar-simulator irradiance | W/m² |
| $f$ | eclipse fraction | — |
| $f_{inh}$, $f_T$, $f_{age}$ | inherent, temperature and age factors of K | — |
| $f_s$ | switching frequency | Hz |
| FF | fill factor | — |
| $h$ | orbit altitude | km |
| $I$, $I_L$, $I_0$ | current; photocurrent; diode saturation current | A |
| $I_{sc}$, $I_{mp}$ | short-circuit and maximum-power current | A |
| $K$ | plane-of-array constant | W/m² |
| $L$ | inductance | H |
| $M$ | spectral mismatch factor | — |
| $N$ | cycle life | cycles |
| $n$ | diode ideality factor | — |
| $\bar P$ | orbit-average power | W |
| $Q$ | charge counted | Ah |
| $R_0$, $R_1$ | battery series and polarisation resistances | Ω |
| $R_s$, $R_{sh}$ | cell series and shunt resistances | Ω |
| $R_E$ | Earth radius | km |
| $r$ | margin ratio, available / estimated | — |
| $S$ | solar irradiance | W/m² |
| $s$ | state of charge (fraction); in A.1–A.3, sun fraction | — |
| $T$ | orbit period; temperature | min; °C |
| τ | RC time constant | s |
| $V_{oc}$, $V_{mp}$ | open-circuit and maximum-power voltage | V |
| $V_t$ | thermal voltage $kT/q$ | V |
| $\eta_{cell}$, $\eta_{MPPT}$, $\eta_{harn}$ | cell, tracking-and-conversion and harness efficiencies | — |
| φ, $\varphi_s$ | orbit angle from noon; half-width of the sunlit arc | rad |
| ψ, ρ, α | Sun–Earth angle from the spacecraft; Earth and Sun angular radii | deg |

## D.3 ECSS and NASA term pairs used in this volume

**Table D.2** — ECSS terms and their NASA or US equivalents.

| ECSS | NASA / US practice | Note |
|---|---|---|
| ECSS-E-ST-20 electrical and electronic | GSFC-STD-1000 rules; JSC-20793 battery safety | the volume follows ECSS and gives the NASA equivalent once |
| system margin (load-referenced) | power margin against EOL capability (available-referenced) | same spacecraft, different number (Ch. 12) |
| verification control document | verification matrix | Ch. 14 |
| review of design | (no direct equivalent) | Ch. 1, 14 |
| protoflight model | protoflight | GEVS describes the protoflight approach |
| power conditioning and distribution unit | power system electronics | Ch. 8, 10 |
| latching current limiter | solid-state power controller, current-limited switch | Ch. 10 |
| acceptance review | pre-ship review | the review at which the ECSS 5 % system margin applies |
