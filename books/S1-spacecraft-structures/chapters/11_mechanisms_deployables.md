# Chapter 11 — Mechanisms and deployables

> **Recommended background.** Chapter 4 (factors of safety), Chapter 6 (the stowed wing panel, its twelve hold-down points and findings S1-DR-01 and S1-DR-04), Chapter 8 (the deployed-wing frequency of WE 8.4) and Chapter 9 (the random loads at the hold-down points, WE 9.2). ECSS-E-ST-33-01C Rev.2 for mechanisms, clauses 4.7.5 and 4.8; NASA's *State-of-the-Art of Small Spacecraft Technology*, Chapter 6, for the mechanism types flown on CubeSats. O1, *Spacecraft Mission Operations*, Chapter 14, for the LEOP card that deploys the wings.

EOSAT-1 has two solar wings, each of two panels folded against the body for launch, and a deployable UHF dipole. All three must survive the vibration test and the launch folded, wait in the dispenser and through the separation timer, and then open once, in orbit, without anyone able to help. If a wing stays folded the spacecraft loses most of its power; if both stay folded it cannot sustain itself (Section 11.8). A mechanism is therefore the part of a small spacecraft where a structural designer's assumptions are tested in the most unforgiving way: a single event, after months of storage, at a temperature and in a vacuum that the ground tests only approximate.

This chapter designs EOSAT-1's wing mechanisms with the method of ECSS-E-ST-33-01: hinges and springs sized with the standard's motorisation rule and its uncertainty factors, a hold-down and release built from a tie line and a nichrome burn wire, a deployment predicted from the panels' dynamics, and a verification campaign that tests the mechanism the way it will be used. It ends where the structure meets operations, with the telemetry an operator sees when a deployment works and when it does not.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the hinges, springs, latches, hold-downs and releases used on small spacecraft and their failure modes
2. Size a deployment spring with the ECSS-E-ST-33-01 motorisation rule and its uncertainty factors, and check its wire stress
3. Size a tie-line hold-down and a burn-wire release (preload, wire current and burn time) and state their verification
4. Predict deployment time and end-of-travel energy with a multibody model, and check it by an energy balance
5. Plan the verification of a deployable: functional, thermal-vacuum and post-vibration deployment tests
6. Link mechanism failures to their telemetry signatures and to the operations cards of O1

---

## 11.1 Mechanisms on small spacecraft

NASA's survey of small-spacecraft technology groups the mechanisms flown on CubeSats into a few families: hinges and springs for deployable panels and booms, hold-down and release mechanisms (HDRMs), drive mechanisms such as solar array drives and reaction wheels, and deployable antennas, often tape springs held by a line and released by cutting it [NASA-SOA-6]. They differ from the mechanisms of large spacecraft in scale and in use. They are small, so friction, harness stiffness and adhesion are a large share of the torques that drive them. And they are usually one-shot devices that cannot be tested in flight configuration after the last ground test without being reset.

The common release for small deployables is the burn wire: a polymer tie line, often ultra-high-molecular-weight polyethylene, holds the deployable against its stops, and a resistively heated wire, usually nichrome, melts through it on command. It is cheap, light and produces no shock of its own. Its weaknesses are the line, which creeps and can loosen in vibration (NASA's CubeSat 101 warns of exactly this), and the heater, which must reach the line's melting temperature in vacuum, where nothing carries heat away except conduction to the wire's terminals and radiation [NASA-CUBESAT101]. Dual-deployable CubeSat panels built this way have been designed and tested to a 10 g rms random requirement [LISY-2023]. Alternatives include shape-memory-alloy pin pullers and separation nuts and, for larger wings, preloaded cup-and-cone interfaces released by a single device; the SmallSat paper by Florio describes such a low-cost HDRM for a two-segment wing, verified by analysis, thermal deployment tests and vibration with negligible frequency shift [FLORIO-2024].

Mechanism failures are a recognised share of small-satellite failures. The decade review by Perumal and co-authors includes deployment failures among the causes of early-life loss [PERUMAL-2021], and the verification of Section 11.6 is correspondingly the heaviest part of this chapter.

*[Source: NASA-SOA-6 Chapter 6, mechanism types and reliability considerations.]*

---

## 11.2 Requirements and ECSS-E-ST-33-01

ECSS-E-ST-33-01 applies to every mechanism on a spacecraft, including a burn-wire release on a CubeSat, and its requirements of most use here fall into four groups [ECSS-E-ST-33-01]:

- **Motorisation.** The actuator (here, a spring) must provide the required torque throughout its operational life and over its full range of travel, with resistive torques evaluated under worst-case conditions of temperature, vacuum and zero gravity (clause 4.7.5.3.1). Section 11.3 applies the sizing rule.
- **Redundancy.** Release actuators should be redundant; where they are not, the system is duplicated up to and including the heating elements and their power supply (clause 4.7.5.4.12). Spring actuators are redundant unless the customer agrees otherwise on the basis of analysis and test (clause 4.7.5.3.2).
- **End stops and latches.** End stops withstand the largest shock without damage, and contact with a stop must not leave the mechanism in an unrecoverable state; latch and lock shock loads are derived by analysis or test (clauses 4.7.5.4.3 and 4.7.5.4.4).
- **Verification.** Elements that are cut must be verified by test, debris must be contained, and mechanisms are tested for release and end shocks (clauses 4.7.5.4.12 and 4.8.3.3.5).

EOSAT-1's mechanism requirements, derived from these and from the system requirements of Chapter 1, are collected in Table 11.1. MEC-05 and MEC-06 restate STR-11 and STR-12 of Chapter 1 (Table 1.3), which Chapter 14's verification matrix closes.

**Table 11.1** — EOSAT-1 wing and antenna mechanism requirements.

| ID | Requirement | Source | Verification |
|---|---|---|---|
| MEC-01 | Each wing hinge line shall provide at least the ECSS minimum actuation torque over its full travel at the worst-case temperature | ECSS-E-ST-33-01 4.7.5.3 | A (WE 11.1), T (torque measurement on EM) |
| MEC-02 | The stowed wing shall have its first mode at or above 100 Hz on its hold-down points | E-07; Chapter 6 | A (Chapter 6), T (survey) |
| MEC-03 | The hold-down shall keep every hold-down point in contact under the design loads | Chapters 7, 9 | A (WE 11.2), T (post-vibration inspection) |
| MEC-04 | Each release shall have two independent heaters with independent drivers | ECSS-E-ST-33-01 4.7.5.4.12 | R, T |
| MEC-05 | Deployables shall stay stowed until 1800 s after separation (STR-11) | CDS; `simulation.yaml` | R, T |
| MEC-06 | Each wing shall deploy and latch within 30 s of the command (STR-12) | `eps.yaml` `wing_deploy_time_s` | A (WE 11.3), T (deployment tests) |
| MEC-07 | The deployed wing shall have its first mode at or above 1 Hz on its latched hinges | E-07; Chapter 8 | A, T |
| MEC-08 | The stowed stack shall stay within the dispenser's protrusion envelope | EXOpod Nova Table 1 | I |
| MEC-09 | Cut-line fragments shall be retained | ECSS-E-ST-33-01 4.7.5.4.12e | I, T |

*[Source: ECSS-E-ST-33-01C Rev.2 clauses as cited; EOSAT1_EXTENSIONS.md E-07, E-11; Chapter 14, Table 14.5, STR-11 and STR-12.]*

---

## 11.3 Hinges, springs and latches

### 11.3.1 Where EOSAT-1's wings fold

The baseline extension E-11 gives each wing two torsion-spring hinges on each fold line and one burn-wire release `[EXTENSION E-11]`. Chapter 1 found that the stowed wings cannot lie against the ±Y faces, which are 100 mm wide, because each panel is 209 mm wide; they fold over the ±X faces, which are 226 mm wide, hinged at the edge where an X face meets a Y face (finding S1-DR-01, option (a), adopted by this volume). Figure 11.1 shows both arrangements, looking down the body Z axis.

![Figure 11.1](figures/out/fig_s1_11_1_wing_mechanism.png)

**Figure 11.1** — EOSAT-1 wing mechanism seen along body −Z (schematic, to scale from `geometry.yaml`): (a) the E-10 baseline with the root on a ±Y face, which cannot stow a 209 mm panel on a 100 mm face; (b) the arrangement adopted after S1-DR-01, with each two-panel stack folded over a ±X face and the root hinge at the X–Y edge.

The arrangement has consequences for the mechanisms. The −Y wing's stack covers the −X face, which carries the thruster and the UHF tape-spring dipole (`geometry.yaml`), so the dipole cannot be released before the wing (Section 11.8.2). The hold-down points bear on the ±X walls, which must have solid lands there (Chapter 6). And the stack, 10 mm thick in the EnduroSat product the configuration follows [ENDUROSAT-6UDSA], must stay inside the dispenser's protrusion envelope. The EXOpod Nova manual allows 39.5 mm of protrusion from the rails in its X direction and lists 25.0 mm in its Y direction, the column placement of the second value being unclear in the text available [EXOPOD-NOVA, Table 1]. A second reading of the same table takes the two values as size classes, 25.0 mm for 1U to 4U and 39.5 mm for 6U and larger, which would give EOSAT-1 39.5 mm on every face [to be confirmed against Table 1 of the Nova manual, Revision 1.2]. Taking the smaller value for the face that carries the stacks, the 10 mm stack uses 40 % of the allowance, so MEC-08 is met by inspection of the drawing, with the dispenser ICD confirming which value applies. That holds while nothing protrudes beneath the stack. Option (b) of finding S1-DR-11 would pass the iodine thruster 13 mm through the −X face under the −Y wing's stack, and §12.7 sets out what that does to this check.

Each wing folds in a Z-fold. The inner panel rotates about the root hinge line from lying over the X face to standing out along ±Y, a travel taken here as 90°; the outer panel unfolds about the hinge line between the panels from lying back on the inner panel to continuing it, 180° [ASSUMPTION: representative Z-fold travels; the deployment time of Section 11.5 scales with the square root of inertia over stiffness and changes little with the exact angles].

### 11.3.2 Torsion springs and the motorisation factor

A spring-driven hinge is motorised when the spring's torque exceeds the resistive torques by a margin large enough to cover what the designer does not know. ECSS-E-ST-33-01 writes the minimum actuation torque as

$$T_{min} = 2\left(1.1\,I + 1.2\,S + 1.5\,H_M + 3\,F_R + 3\,H_Y + 3\,H_A + 3\,H_D\right) + 1.25\,T_D + T_L$$

where $I$ is the resistive inertial torque from acceleration in an inertial frame, $S$ a spring torque that opposes the motion, $H_M$ magnetic effects, $F_R$ friction, $H_Y$ hysteresis, $H_A$ harness and other resistances, $H_D$ adhesion, $T_D$ the inertial resistance from the customer's worst-case acceleration at mechanism level, and $T_L$ a deliverable output torque where one is specified [ECSS-E-ST-33-01, clause 4.7.5.3.1d and Table 4-2]. The coefficients are the standard's minimum uncertainty factors for theoretical values; measured values under an approved procedure lower them to 1.1 for inertia, springs and magnetic effects and to 1.5 for friction, hysteresis and harness, while adhesion stays at 3. The overall factor of 2 is the motorisation factor.

The rule is written for the minimum available torque over the travel and the life. A torsion spring's torque falls linearly as it unwinds, so its minimum is at the end of travel, where latch springs and harness bending also tend to be largest.

A helical torsion spring of wire diameter $d$, mean coil diameter $D$ and $N$ active coils has a rate per radian

$$k = \frac{E d^4}{64 D N}$$

and its largest bending stress, at the inner fibre of the coil, is

$$\sigma = K_i \frac{32\,T}{\pi d^3}, \qquad K_i = \frac{4C^2 - C - 1}{4C(C-1)}, \quad C = D/d$$

### 11.3.3 Friction, harness and adhesion torques

The resistive torques of a small hinge are small numbers, hard to predict and easy to underestimate, and the standard multiplies them by 3. Friction comes from the pin in its bush, loaded by the spring's reaction and the harness. Harness torque comes from the wires that carry the panel's power across the fold: a bundle of a dozen fine conductors bends over a few millimetres and resists with a torque that depends on temperature, since cold insulation is stiffer. Adhesion appears at the start of travel, where the stowed panels have been pressed against their snubbers for months, and is the term most often forgotten. A latch that snaps into place at the end of travel adds a spring torque over the last few degrees.

### 11.3.4 Worked example 11.1: sizing the wing hinge springs

**Inputs** (per hinge line of two hinges) [ASSUMPTIONS, to be replaced by measurements on the engineering model]:

- Friction: pin radius 1.5 mm, friction coefficient 0.2 (dry-film lubricated pin in a bush, as Chapter 3 recommends against cold welding), radial load 5 N per hinge: $F_R$ = 2 × 0.2 × 5 × 0.0015 = 3.0 mN·m.
- Harness: 5.0 mN·m at the root hinge, which carries both panels' leads; 3.0 mN·m at the fold between the panels.
- Adhesion: 2.0 mN·m over the first 5° of travel.
- Latch plunger: 8.0 mN·m opposing motion over the last 5° (an opposing spring, factor 1.2).
- $T_D$: the centrifugal moment on a panel in the separation tumble, taken at 14 °/s (the simulator's value, `aocs.yaml`), 1.07 mN·m.
- Springs: two per hinge line, 302 stainless spring wire, $E$ = 193 GPa, ultimate strength 1900 MPa, allowable bending stress 75 % of ultimate [ASSUMPTION: wire data to be taken from the supplier's certificate]. Root: $d$ = 1.0 mm, $D$ = 8 mm, $N$ = 8, preloaded 50° beyond the deployed position. Fold: $d$ = 1.0 mm, $D$ = 8 mm, $N$ = 16, preloaded 80°.

**Method.** $T_{min}$ over the travel with the theoretical factors; spring torque over the travel; motorisation margin $T/T_{min} - 1$; wire stress at the largest wind-up (`analysis/ch11_spring_sizing.py`).

**Results.** Table 11.2 gives the motorisation margins and wire stresses, and Figure 11.2 plots the torques over the travel.

**Table 11.2** — WE 11.1: motorisation of the EOSAT-1 wing hinge lines.

| Quantity | Root hinge line (90°) | Fold hinge line (180°) |
|---|---|---|
| $T_{min}$ at start of travel | 61.3 mN·m | 49.3 mN·m |
| $T_{min}$ at end of travel (largest) | 68.5 mN·m | 56.5 mN·m |
| Unfactored resistive torque at end | 17.1 mN·m | 15.1 mN·m |
| Spring rate, per spring | 47.1 mN·m/rad | 23.6 mN·m/rad |
| Spring torque, two springs, start / end | 230.3 / 82.2 mN·m | 213.8 / 65.8 mN·m |
| Minimum motorisation margin (at end of travel) | +0.20 | +0.16 |
| Spring torque over unfactored resistance at end | 4.82 | 4.36 |
| Largest wire stress / allowable | 1293 / 1425 MPa (MoS +0.10) | 1201 / 1425 MPa (MoS +0.19) |
| $T_{min}$ at end with measured factors | 42.9 mN·m | 36.9 mN·m |

*[Source: `analysis/ch11_spring_sizing.py`; NUMBERS_ch11 M11.1–M11.18.]*

![Figure 11.2](figures/out/fig_s1_11_2_torque_margin.png)

**Figure 11.2** — WE 11.1: spring torque against the ECSS minimum actuation torque over the travel of each hinge line. The margin is smallest at the end of travel, where the spring has unwound and the latch plunger resists.

**Sanity check.** At the end of the root travel, $T_{min} = 2(1.2 \times 8.0 + 3 \times 3.0 + 3 \times 5.0) + 1.25 \times 1.07$ = 2 × 33.6 + 1.34 = 68.5 mN·m, as tabulated. The spring torque at the end is $2k\theta_{pre}$ = 2 × 47.1 × 0.873 = 82.2 mN·m. The spring index $C$ = 8 sits in the range where torsion springs are easily wound, and $K_i$ = 1.10 is the usual inner-fibre correction for that index.

**Interpretation.** The ECSS rule asks for a spring that delivers 4.8 times the best estimate of the resistance at the worst point of its travel, and a designer who sized to the unfactored torques would choose a spring a fifth as strong. The factors are there because friction and harness torques measured on hardware can exceed early estimates several times over, especially cold, and the cost of a stronger spring is a harder latch impact (Section 11.5). The wire stress margins are small, +0.10 at the root, because the preload angle and the 90° travel together wind the spring through 140°; a longer spring body (more coils, lower rate, larger preload) would lower the stress at constant end torque and is the first change to make if the measured resistances raise $T_{min}$. With measured factors, if the engineering-model torques confirm the estimates, the root margin rises from +0.20 to +0.92 (Problem 11.1).

### 11.3.5 Latching and end-of-travel loads

At the end of travel the panel arrives with the kinetic energy its spring gave it, less what friction took. A latch holds the deployed position and sets the deployed stiffness about the hinge, which Chapter 8 needs for the deployed wing's first mode (MEC-07; Chapter 8 assumed a latched hinge-line stiffness of 5 N·m/rad). If the latch and its stop are elastic with rotational stiffness $k_L$ and absorb an energy $\Delta E$, the peak torque and the overtravel are

$$T_{peak} = \sqrt{2\,\Delta E\,k_L}, \qquad \theta_{over} = \sqrt{2\,\Delta E / k_L}$$

Section 11.5 computes $\Delta E$ from the deployment dynamics.

---

## 11.4 Hold-down and release

### 11.4.1 Tie-line and burn-wire releases

In a tie-line release a polymer line, threaded through the stowed panels and anchored to the body, is tensioned so that it presses the stack onto its hold-down points. A heater element, a short length of nichrome wire carrying a current, sits in contact with the line. On command the wire heats, the line softens and parts under its own tension, and the springs open the wing. Two independent heater wires on the same line, each with its own driver and power path, satisfy the redundancy requirement of ECSS-E-ST-33-01 clause 4.7.5.4.12 at small cost (MEC-04).

### 11.4.2 Preload, snubbers and stowed stiffness

The hold-down points do two jobs. They support the stowed panels so that their first mode is high enough (Chapter 6 needed twelve points on the FR-4 panel to pass 100 Hz, finding S1-DR-04), and they carry the launch loads into the ±X walls. A point carries load in compression only, through a snubber pressed by the tie line, so it stays effective only while the line's clamp force exceeds the dynamic force trying to lift the panel off it. If a point gaps, the panel's stiffness drops, its frequency falls, it rattles on the snubber, and the line sees impact loads; the post-vibration signature sweep then shows the panel's mode shifted down (Chapter 13).

The line also creeps. Polyethylene lines lose preload with time under load and with vibration, which is the failure NASA's CubeSat 101 describes [NASA-CUBESAT101]. A design therefore sets the preload with margin above the requirement, measures it after the line has been tensioned and allowed to settle, and checks it again after vibration.

### 11.4.3 Worked example 11.2: tie-line preload and burn-wire heating

**Inputs, part A (preload).**

- Stowed wing: 1.07 kg, two panels, on the 3 × 4 grid of twelve hold-down points of Chapter 6; two of the points are hinges and ten are snubbers pressed by the laced tie line [ASSUMPTION: lacing, equal tension at each snubber].
- Quasi-static: 17 g lateral limit `[EXTENSION E-02]`, shared equally by the twelve points.
- Random: the largest 3σ point force of WE 9.2, 28.9 N per panel (45.7 N at Q = 25), with the two panels taken in phase.
- Factors: the Phase B design factor $K_Q K_P K_M$ = 1.5 (NUMBERS H6.1) and a separation factor of 1.2 [ASSUMPTION: Chapter 7 gives the project's value].
- Line: braided UHMWPE, breaking load 450 N, used with a factor of 2 on breaking load to cover knots, creep and temperature [ASSUMPTIONS: take the line supplier's data and the project's factor].

**Inputs, part B (burn wire)** [ASSUMPTIONS unless stated]: Ni80Cr20 wire 0.25 mm diameter, 10 mm heated length between terminals; resistivity 1.10 μΩ·m at 20 °C with a mean temperature coefficient of 8 × 10⁻⁵ K⁻¹; density 8400 kg/m³, specific heat 450 J/(kg·K), conductivity 11.3 W/(m·K), emissivity 0.7; terminals held at 20 °C; constant-current driver at 1.5 A; the line taken as cut when the wire's mid-length reaches 250 °C. Bus voltage 24.0–33.6 V, 28.8 V nominal (`eps.yaml`).

**Method.** Part A: the clamp force needed at the most loaded point. Part B: (1) a lumped energy balance of the heated length with radiation and no conduction, which bounds the heating rate from above; (2) a one-dimensional transient finite-difference model along the wire with both ends at terminal temperature (`analysis/ch11_burnwire.py`).

**Results, part A.** The quasi-static share is 1.07 × 17 × 9.80665 / 12 = 14.9 N per point. The random 3σ load of the two panels together at the most loaded point is 57.7 N, so random vibration governs by a factor of 3.9. The required clamp force is

$$P = 1.5 \times 1.2 \times 57.7 = 103.9\ \mathrm{N}$$

and 164.6 N if the panels' damping turns out to be Q = 25. Ten laced snubbers at that tension press the stack with 1039 N in total. The line's margin against its breaking load with the factor of 2 is +1.17 (+0.37 at Q = 25).

**Results, part B.** The heated length has a resistance of 0.224 Ω at 20 °C and dissipates 0.504 W at 1.5 A. The lumped model reaches 250 °C in 0.85 s; the 1-D model, which loses heat to the terminals, reaches it at mid-length in 0.87 s. At 1.0 A the time is 2.25 s and at 2.0 A 0.48 s (Figure 11.3). The energy per firing at 1.5 A is 0.44 J.

![Figure 11.3](figures/out/fig_s1_11_3_burnwire.png)

**Figure 11.3** — WE 11.2: mid-length temperature of the nichrome wire for three driver currents (1-D transient model, terminals at 20 °C), with the assumed cutting temperature of 250 °C.

**Sanity check.** At 20 °C the heating rate of the lumped model is $P/(mc)$ = 0.504/(4.12 × 10⁻⁶ × 450) = 272 K/s, so the 230 K rise would take 0.85 s if resistance and losses stayed constant, which they nearly do over this range: the lumped result is that number. The 1-D result is longer by 2 %, because conduction to the terminals cools the ends but has not yet reached the middle of a 10 mm wire in under a second (the thermal diffusion time over 5 mm is about 8 s). The steady-state mid-length temperature with conduction alone would be 1156 °C at 1.5 A, so the wire passes the cutting temperature early in its transient and the firing duration is set by the driver's timer rather than by an equilibrium.

**Interpretation.** Part A shows that the hold-down is sized by random vibration, and by the damping assumption, which raises the required clamp by 59 % between Q = 10 and Q = 25. The line itself has margin; the snubbers and the ±X wall lands must carry 104 N each in compression plus the dynamic load, and the panels must not be crushed by a kilonewton of total clamp. Part B shows why a burn wire cannot be connected to the bus through a switch. Across 0.224 Ω, the bus would drive 107–150 A depending on the battery's state of charge. A linear current limiter dropping the bus to the wire would dissipate 42.7 W in itself. The heater needs its own regulated, current-limited driver, typically a switch-mode stage or a low-voltage rail with a current limit, and with constant current the burn time does not depend on the battery's charge. The firing pulse is set to several times the predicted cut time, for example 5 s against 0.87 s, so that a colder wire, a stiffer line or a lower current still cuts.

### 11.4.4 Alternatives

A shape-memory-alloy pin puller or a separation nut replaces the line with a preloaded bolt or pin and gives a much stiffer, creep-free hold-down at the cost of mass, price and, for separation nuts, some shock. A cup-and-cone interface preloaded by a single bolt through the stack, released by one device, is the arrangement Florio describes for a two-segment wing; it carries shear through the cones and gives a high stowed frequency with few points [FLORIO-2024]. For EOSAT-1 the burn-wire line is kept, as E-11 proposes, because the stack is light, the configuration's simulator models a burn-wire release (`eps_basic.py`), and the twelve-point grid already gives the stowed frequency. Chapter 6's alternative, a honeycomb substrate on six points, would halve the number of snubbers the line must lace.

---

## 11.5 Deployment dynamics

### 11.5.1 A two-panel model

Once the line parts, each wing is a chain of two rigid panels driven by springs: the inner panel rotates about the root hinge, and the outer panel about the hinge between them. With the body held fixed, the kinetic energy of the chain gives the mass matrix, in terms of the inner angle $q_1$ and the relative fold angle $\psi$:

$$M_{11} = I_{1h} + m a^2 + I_{2c} + m b^2 + 2 m a b\cos\psi, \quad M_{12} = I_{2c} + m b^2 + m a b \cos\psi, \quad M_{22} = I_{2c} + m b^2$$

where each panel has mass $m$ and length $a$ in the direction of travel, $b = a/2$ is the distance from the fold hinge to the outer panel's centre, $I_{1h} = ma^2/3$ and $I_{2c} = ma^2/12$. The equations of motion are

$$M_{11}\ddot q_1 + M_{12}\ddot\psi - h\,(2\dot q_1\dot\psi + \dot\psi^2) = T_1, \qquad M_{12}\ddot q_1 + M_{22}\ddot\psi + h\,\dot q_1^2 = T_2$$

with $h = m a b \sin\psi$ and $T_1$, $T_2$ the spring torques less friction and harness. When a hinge reaches its stop the latch locks it. If the fold locks while the root is still moving, the chain becomes one rigid body and its angular momentum about the root hinge is conserved; if the root locks first, the outer panel keeps its angular momentum about the fold hinge. The energy lost at each latch is the kinetic energy before less the kinetic energy after.

Holding the body fixed is an approximation. The wings are 2.14 kg of a 12.40 kg spacecraft (12.378 kg with the iodine unit), and the body recoils as they open; the recoil reduces the relative speed slightly, so the fixed-body model gives a conservative end-of-travel energy and a slightly short deployment time.

### 11.5.2 Worked example 11.3: deployment time and latch energy

**Inputs.** Panels 0.535 kg, 0.209 m in the direction of travel (NUMBERS H4); travels 90° (root) and 180° (fold); the springs of WE 11.1; friction and harness of WE 11.1 as Coulomb torques; latch stiffness 5 N·m/rad, Chapter 8's assumption, with 50 N·m/rad as sensitivity [ASSUMPTION].

**Method.** Integrate the equations with `scipy.integrate.solve_ivp`, with events at each stop and the momentum rules of Section 11.5.1; repeat without friction; check with an energy balance and with a single-degree-of-freedom closed form (`analysis/ch11_deploy_dynamics.py`).

**Results.** Table 11.3 summarises the deployment, and Figure 11.4 shows the hinge angles against time.

**Table 11.3** — WE 11.3: deployment of one wing.

| Quantity | With friction and harness | No friction |
|---|---|---|
| Fold latches at | 0.464 s | 0.457 s |
| Root latches at (wing deployed) | 0.688 s | 0.672 s |
| Relative speed of the fold at its latch | 25.6 rad/s | 26.2 rad/s |
| Speed of the root at its latch | 1.75 rad/s | 1.80 rad/s |
| Energy absorbed at the fold latch | 0.558 J | 0.584 J |
| Energy absorbed at the root latch | 0.095 J | 0.101 J |
| Fold latch, peak torque / overtravel ($k_L$ = 5 N·m/rad) | 2.36 N·m / 27.1° | 2.42 N·m / 27.7° |
| Fold latch, peak torque / overtravel ($k_L$ = 50 N·m/rad) | 7.47 N·m / 8.6° | 7.64 N·m / 8.8° |

*[Source: `analysis/ch11_deploy_dynamics.py`; NUMBERS_ch11 M11.19–M11.34.]*

![Figure 11.4](figures/out/fig_s1_11_4_deploy_time.png)

**Figure 11.4** — WE 11.3: angle travelled by the root and fold hinges after release, with and without friction and harness torque. The fold opens first and fastest; its latch takes most of the springs' energy.

**Checks.** The springs release 0.685 J over the two travels; friction and harness take 0.031 J; the latches absorb 0.653 J. The balance closes to 1.2 × 10⁻⁶ J, the residue of the smoothed friction law. For a single rigid body (both panels folded together, root spring only, no friction) the closed form for a linear spring, $\theta(t) = \theta_0(1 - \cos\omega t)$ with $\omega = \sqrt{2k/I}$, reaches 90° at 0.4902 s with 5.613 rad/s, and the integrator reproduces both to ten digits.

**Interpretation.** A wing opens in about 0.7 s. The configured 30 s (`eps.yaml` `wing_deploy_time_s`) is the simulator's timer from the deploy command to the deployed status: it covers the burn time of WE 11.2 (0.87 s at 1.5 A, with a firing pulse of several seconds), the deployment, the latch settling and margin. MEC-06 is met with a factor of more than 30 on the motion itself, and the simulator's figure is a reasonable operational timeout.

The more important result is where the energy goes. The fold hinge, driven by a spring sized to the ECSS rule and with only the outer panel to move, reaches 25.6 rad/s and slams into its latch with 0.56 J, about six times the root latch's energy. On the 5 N·m/rad latch that Chapter 8 assumed for the deployed stiffness, the outer panel would swing 27° past its stop before the latch stopped it; on a stiffer stop it would see 7.5 N·m, which at a latch radius of 5 mm is a 1.5 kN contact force on a small part (Problem 11.5). Neither is acceptable without design work, and ECSS requires the latch shock to be derived and the stops to survive it (clauses 4.7.5.4.3i and 4.7.5.4.4c). The options are to lower the fold spring's energy (a spring with the same end torque and a smaller preload stores less), to add a damper (a viscous or eddy-current damper at the fold, as larger wings carry), to sequence the release so that the outer panel opens against the slower inner panel, or to design a latch with a compliant stop and a positive lock that tolerates the overtravel. This is recorded as design-review finding **S1-DR-06** (register in Appendix E): *with springs sized to the ECSS motorisation rule, the outer fold latches at 25.6 rad/s and absorbs 0.56 J; with the 5 N·m/rad latched stiffness assumed in Chapter 8 the overtravel is 27°, and with a 50 N·m/rad stop the peak latch torque is 7.5 N·m. Options: (a) reduce the fold spring's stored energy at constant end torque; (b) add a damper at the fold; (c) a compliant stop with positive lock, qualified by test; (d) release sequencing. Recommended: (a) and (c), verified by the latch shock measurement that ECSS-E-ST-33-01 clause 4.8.3.3.5 requires.*

---

## 11.6 Verification of mechanisms

### 11.6.1 Deployment tests on the ground: gravity offload

On the ground a wing must deploy against gravity or be supported. The gravity moment of one panel about a horizontal hinge is $m g a/2$ = 0.535 × 9.80665 × 0.1045 = 0.548 N·m, 6.7 times the root spring's end torque of 82 mN·m, so the wing cannot open in a horizontal plane unaided (Problem 11.8). Two arrangements are used. With the hinge axes vertical, gravity acts along the hinges and the panels swing in a horizontal plane, supported by low-friction air bearings or by threads to a trolley on an overhead rail; this is the standard arrangement for a wing like EOSAT-1's. The offload adds its own friction and inertia (a trolley of a few hundred grams changes the moment of inertia noticeably), so the test measures deployment time and latch behaviour against a prediction that includes the rig, and the flight prediction is obtained by removing the rig's contribution from the model.

The functional test also measures the resistive torques that WE 11.1 assumed, by driving each hinge slowly with a torque gauge with the springs disconnected, at ambient and at the temperature extremes. These measurements are what allow the standard's measured factors to replace the theoretical ones.

### 11.6.2 Thermal-vacuum deployment

Friction, harness stiffness, line strength and the burn wire's heat loss all change with temperature and vacuum. ECSS asks for the resistive torques to be taken at the worst case for all mission phases, including vacuum, temperature and zero gravity [ECSS-E-ST-33-01, clause 4.7.5.3.1b]. The thermal-vacuum test therefore fires a release and deploys a wing at the cold extreme, where harness is stiffest and the burn wire loses most heat, and at the hot extreme, where the line is weakest and friction coatings behave differently. Burn wires that cut reliably in air sometimes fail in vacuum, because convection that helped cool the line in air is absent and so is the convective heating of the line by the wire; the cutting temperature and the firing duration of WE 11.2 are confirmed in vacuum, with the line under its flight tension (Problem 11.4).

### 11.6.3 Deployment after vibration

The vibration test is the mechanism's hardest environment before flight. The sequence for each wing is: measure the line tension and the stowed frequency; vibrate; measure the stowed frequency again in the post-test signature sweep; inspect the line, snubbers and terminals; measure the line tension; and deploy. A drop in the stowed mode, or a loss of tension, shows a point that has gapped or a line that has crept; deployment after vibration shows that nothing has jammed. For a protoflight model the final deployment of the flight wing is followed by restowing with a new line, which must then be checked by inspection and tension measurement without another vibration test, a well-known weakness of one-shot devices that the procedure must control. Table 11.4 sets out the verification campaign for the wing mechanisms.

**Table 11.4** — Verification of EOSAT-1's wing mechanisms.

| Test | Model | Measures | Requirement |
|---|---|---|---|
| Resistive torque survey, ambient and extremes | EM | $F_R$, $H_A$, $H_D$, latch torque | MEC-01 |
| Gravity-offloaded deployment, ambient | EM, PFM | Time, latch behaviour, latch shock | MEC-06, S1-DR-06 |
| Burn-wire firing in vacuum, cold and hot, line at flight tension | EM line samples | Cut time, redundancy of each heater | MEC-04 |
| Thermal-vacuum deployment | EM | Deployment at extremes | MEC-01, MEC-06 |
| Stowed modal survey on a wall fixture | EM | Stowed frequency, effect of preload | MEC-02 |
| Line tension before and after vibration | PFM | Creep and settling | MEC-03 |
| Deployment after vibration | PFM | Function after environment | MEC-01, MEC-06 |
| Deployed stiffness on latches | EM | Deployed frequency | MEC-07 |
| Envelope and retention inspection | PFM | Stack height, fragment capture | MEC-08, MEC-09 |

*[Source: ECSS-E-ST-33-01C Rev.2 clauses 4.7.5 and 4.8; NASA-CUBESAT101; Chapter 13 for the vibration campaign.]*

---

## 11.7 Mechanism failures and their signatures in telemetry

A deployment can fail in several ways, and each leaves a different trace in housekeeping. The release can fail to cut (a heater open circuit, a driver fault, a line that does not part in vacuum), leaving the wing stowed. The line can cut but the wing can jam partway, against a snagged harness or a deformed snubber. The wing can deploy fully but deliver no power, because a connector or the harness across the hinge has broken during the motion. And a deployment-status switch can be wrong in either direction.

The simulator models the outcomes an operator can see. Its EPS model (`eps_basic.py`) runs a deployment timer for each wing after the deploy command and sets a status bit per wing when the timer expires; it reports each wing's current separately from the body panels. Its TT&C model (`ttc_basic.py`) gives the antenna a deployment sensor with four states (unknown, stowed, deployed, partial or jammed) and a failure in which the burn wire fails and the antenna stays stowed or jammed. O1's LEOP card for the wings is built on these signals: it confirms deployment from the status bits, the current from each wing, the total generation against the prediction for the current Sun angle, and the symmetry between the two wings, and it investigates a wing that reports deployed but generates nothing before anything else is switched on (O1, Chapter 14).

The reason for that layered check is structural. A status switch confirms that a hinge reached its latch, or at least that a switch closed; it says nothing about the harness that carries the power across the same hinge. Current confirms the electrical path and, with the Sun-angle prediction, the orientation. Symmetry between the wings catches a wing that is partly deployed or shadowed. None of the three alone separates the failure modes listed above.

### 11.7.1 Worked example 11.4: a wing that reports deployed but produces nothing

**Inputs.** The production EPS model of the simulator, driven as the repository's power-budget tool drives it (nominal nadir hold, Sun vector from the canonical TLE); both deploy commands sent in sunlight; in the failure case, the −Y face (wing and body cells) set to deliver nothing from the moment its deploy command is sent, which represents a harness broken during the deployment (`analysis/ch11_deploy_tm.py`). For the power consequence, the repository's closure tool `sim/tools/power_budget.py` (EOL sizing case, worst β over a year) run on temporary copies of the configuration with one or both wing areas set to zero (`analysis/ch11_wing_loss.py`). Nothing in `sim/` is modified.

**Results.** Figure 11.5 shows the two telemetry records. In both, the wing status reaches 3 (both bits set) about 2 minutes into the sequence. In sunlight 23 minutes into the run, the nominal case shows 0.947 A and 0.944 A on the two wings and 80.3 W of generation (beginning of life); in the failure case the +Y wing shows 0.966 A, the −Y wing 0.000 A and the generation 45.9 W, with the status still reporting both wings deployed. Table 11.5 gives the power consequence at end of life.

![Figure 11.5](figures/out/fig_s1_11_5_deploy_tm.png)

**Figure 11.5** — WE 11.4: wing currents and the wing status word after the deploy commands, for a nominal deployment and for a −Y wing that latches but delivers nothing; production EPS model of the simulator. Grey: eclipse.

**Table 11.5** — WE 11.4: orbit-average power at end of life, worst β (day 345, β = −31.2°), from `sim/tools/power_budget.py`.

| Wings delivering | Profile | Generation (W) | Load (W) | Margin (W) | Ratio | Load-shed events |
|---|---|---|---|---|---|---|
| Both | Nominal | 45.1 | 22.9 | +22.2 | 1.97 | 0 |
| Both | Nominal with imaging | 45.1 | 26.5 | +18.6 | 1.70 | 0 |
| One | Nominal | 27.7 | 22.9 | +4.8 | 1.21 | 0 |
| One | Nominal with imaging | 27.7 | 26.5 | +1.2 | 1.05 | 0 |
| None | Nominal | 10.3 | 15.7 | −5.5 | 0.65 | 13 |

*[Source: `analysis/ch11_wing_loss.py` running `sim/tools/power_budget.py`; `analysis/ch11_deploy_tm.py`; NUMBERS_ch11 M11.40–M11.55.]*

**Sanity check.** The wing that works carries almost the same current in both runs (0.966 A against 0.947 A, the difference coming from the bus operating point with half the array missing). Losing one wing removes 17.4 W of the 45.1 W orbit-average generation at EOL, 39 %, which matches the share of cell area it carries: each wing has 0.120 m² of cells, against 0.198 m² on the body faces, of which only the faces towards the Sun contribute at any time. With no wings the tool reports a negative margin and 13 load-shed events in twelve orbits, and the load it reports is lower because the shedding removes loads.

**Interpretation.** One wing keeps EOSAT-1 power-positive at end of life in nominal operations, with a ratio of 1.21, and barely so with imaging (1.05); two failed wings end the mission. The mechanism is therefore mission-critical in the strict sense, and its verification (Table 11.4) is sized accordingly. For operations, the signature that separates the failure modes is the one Figure 11.5 shows: a set status bit with no current means a harness or connector failure at or after latching, which recommanding the release cannot cure; a clear status bit with no current means the release has not worked, and the second heater is the next step. O1 routes both cases through the off-nominal handling of LEOP-004 and the solar-panel-loss card CTG-024, which re-plans the energy budget once the cause is known (O1, Chapters 14 and 18). The simulator's scenario `eps_solar_panel_loss.yaml` injects a 50 % loss on +X and a total loss on +Y during sunlit operations and asks the operator to identify the faces from the per-panel currents and re-plan the power budget (Problem 11.6).

---

## 11.8 EOSAT-1's wing and antenna mechanisms

### 11.8.1 Separation tip-off and the start of LEOP

The mechanisms start working only after the spacecraft has left the dispenser, so the separation sets their initial conditions. The EXOpod Nova manual expects tip-off rates below 10 °/s in all axes, with a separation half-cone angle of ±7.5° [EXOPOD-NOVA, §2.5]. The rate comes from small asymmetries in the dispenser's push and in the friction along the rails, and has been examined experimentally for canisterised dispensers [TULLINO-2021]. The simulator starts its detumble analysis from 14 °/s (`aocs.yaml`, recorded as E-16), which is conservative.

### 11.8.2 Worked example 11.5: tip-off and detumble time

**Inputs.** Stowed inertia diag(0.180, 0.150, 0.060) kg·m² (`aocs.yaml`; Chapter 12 shows it is the stowed tensor, S1-DR-08); magnetorquer dipole 1.6 A·m² (`aocs.yaml`); field magnitude 30 μT (the value in the `aocs.yaml` B-dot comment); B-dot gain 5 × 10⁵ A·m²/(T/s); configured result: 4322 s from 14 °/s to the 0.5 °/s exit guard (`aocs.yaml` comment and `detumble_exit_rate_dps`); orbit period 5693 s for 513 km.

**Method.** Angular momentum about each principal axis at 10 and 14 °/s; a lower bound on the detumble time from the largest torque the rods can apply, $t \ge H/(m_{max}|B|)$; an effective exponential time constant from the configured sweep, $\tau = 4322/\ln(14/0.5)$, scaled to 10 °/s; and the idealised B-dot time constant $I/(k|B|^2)$ for comparison (`analysis/ch11_tipoff.py`).

**Results.** At 10 °/s about X the angular momentum is 0.0314 N·m·s; the rods cannot remove it in less than 654 s. The configured sweep implies $\tau$ = 1297 s, so detumbling from 10 °/s takes 3886 s (0.68 orbit) against 4322 s (0.76 orbit) from 14 °/s, a saving of 436 s. The idealised constant, 400 s, would predict 1198 s from 10 °/s.

**Sanity check.** The configured result, 4322 s, exceeds the 916 s lower bound at 14 °/s, as it must. The idealised constant is 3.2 times shorter than the effective one, which is expected: B-dot damps only the rate components perpendicular to the field, the field direction rotates with the orbit, and the rods saturate early in the detumble, all of which the simple constant ignores.

**Interpretation.** For the mechanisms the tip-off matters in two ways. The tumble loads the panels as they deploy, through the $T_D$ term of WE 11.1, which at 14 °/s is about 1 mN·m and small beside the factored friction. And the deployment adds inertia: once the wings are out, the spacecraft's inertia about X and Z grows by factors of about 2.5 and 5 (Chapter 12), so the rate falls by the same factors if the wings open during the tumble, which is the reason O1's LEOP order deploys the wings before the attitude control is enabled.

### 11.8.3 The UHF dipole

The UHF beacon's tape-spring dipole, 0.17 m long, sits on the −X face near $z$ = +0.15 m (`geometry.yaml`) and is released by a burn wire (`ttc.yaml`). After S1-DR-01 the −Y wing's stack covers the −X face, so the dipole cannot deploy until the wing has. The operations sequence of O1 already respects this: the wings deploy in LEOP (LEOP-004) and the antenna in commissioning (COM-006, the link verification card). The order should be made a constraint in the flight software as well as in the procedures, so that an autonomous or mistaken antenna command before wing deployment is refused. Two related points belong to other volumes. The beacon transmits from about 31 minutes after separation with its dipole still stowed, so its link budget in LEOP is that of a folded tape spring (S8). And the configuration describes the antenna release both as the UHF dipole (`geometry.yaml`) and as the gate for the S-band high rung (`ttc.yaml` comment), an inconsistency for the simulator's owners to resolve.

### 11.8.4 Summary of EOSAT-1's mechanism design

Table 11.6 brings the design decisions of this chapter together.

**Table 11.6** — EOSAT-1 wing mechanism design summary.

| Element | Design | Basis |
|---|---|---|
| Stowage | Two-panel Z-fold over each ±X face, root hinge at the X–Y edge | S1-DR-01 |
| Hold-down | 3 × 4 grid: 2 hinges and 10 snubbers per wing; laced UHMWPE line | S1-DR-04, Chapter 6 |
| Clamp per snubber | ≥ 103.9 N (164.6 N if Q = 25) | WE 11.2 |
| Release | One line per wing, two independent nichrome heaters, constant-current drivers at 1.5 A | MEC-04, WE 11.2 |
| Cut time | 0.87 s predicted; firing pulse several times longer | WE 11.2 |
| Springs | Two per hinge line; root 8 coils, fold 16 coils, 1.0 mm 302 wire | WE 11.1 |
| Motorisation margins | +0.20 root, +0.16 fold (theoretical factors) | WE 11.1 |
| Deployment time | 0.69 s from release to latched | WE 11.3 |
| Latch | Fold latch energy 0.56 J; design open | S1-DR-06 |
| Envelope | 10 mm stack against a protrusion allowance of at least 25.0 mm; 23 mm if the stack is raised over a protruding thruster (S1-DR-11) | MEC-08 |

**Verification.** The designs of this chapter are verified by analysis now: motorisation by the ECSS rule (WE 11.1), the hold-down by the loads of Chapter 9 (WE 11.2), deployment by a multibody model checked by an energy balance and a closed form (WE 11.3), and the system consequence by the repository's own power-budget tool (WE 11.4). They are verified by test on the engineering model and the protoflight model with the campaign of Table 11.4, and the measured resistive torques, burn times and latch shocks replace the assumptions marked in the worked examples before CDR. Finding S1-DR-06 is closed by a latch design whose shock is measured.

---

## Summary

Table 11.7 summarises the chapter.

**Table 11.7** — Summary of Chapter 11.

| Topic | Key results |
|---|---|
| Mechanism types | Hinges and springs, burn-wire HDRMs, drives, tape-spring antennas; one-shot devices dominated by small, uncertain resistances |
| ECSS-E-ST-33-01 | $T_{min} = 2(1.1I + 1.2S + 1.5H_M + 3F_R + 3H_Y + 3H_A + 3H_D) + 1.25T_D + T_L$; measured values lower the factors; redundant releases; latch shocks derived and tested |
| WE 11.1 springs | $T_{min}$ 68.5 and 56.5 mN·m at end of travel; springs give 82.2 and 65.8 mN·m; margins +0.20 and +0.16; wire stress MoS +0.10 and +0.19 |
| WE 11.2 hold-down | Random load governs: 57.7 N at the worst point for two panels; clamp ≥ 103.9 N per snubber; line MoS +1.17 |
| WE 11.2 burn wire | 0.224 Ω, 1.5 A, 0.50 W; 250 °C in 0.87 s; needs a current-limited driver, the bus would drive over 100 A |
| WE 11.3 dynamics | Deployed in 0.69 s; fold latch absorbs 0.56 J; 27° overtravel at 5 N·m/rad; finding S1-DR-06 |
| Verification | Torque survey, offloaded and thermal-vacuum deployments, burn tests in vacuum, tension and deployment after vibration |
| WE 11.4 signatures | Status set with no current means a harness failure after latching; one wing leaves an EOL margin ratio of 1.21 (1.05 imaging); losing both wings ends the mission |
| WE 11.5 tip-off | Detumble 3886 s from 10 °/s, 4322 s from 14 °/s; lower bound 654 s |

---

## Problems

1. **Measured factors.** The engineering-model survey confirms the WE 11.1 friction, harness and latch torques. Recompute $T_{min}$ at the end of the root travel with the measured uncertainty factors of ECSS-E-ST-33-01 Table 4-2 and the new motorisation margin of the selected springs. Which term keeps its factor, and why?
   *Answer:* $T_{min}$ = 42.9 mN·m (from 68.5); margin +0.92. Adhesion keeps its factor of 3 because it is hard to reproduce in a test.

2. **A slow deployment.** A reviewer asks for the root hinge to deploy the folded stack through 90° in 5 s, to reduce latch shock. Treating the stack as one rigid body of both panels about the root hinge under a constant net torque, find the net torque and the spring torque needed with the WE 11.1 friction and harness. Compare with $T_{min}$ and propose another way to slow the deployment.
   *Answer:* $I$ = 0.0156 kg·m²; net torque 1.96 mN·m; spring 9.96 mN·m against $T_{min}$ = 68.5 mN·m, so the request violates the motorisation rule; slow the motion with a damper instead of a weaker spring.

3. **Tie-line strength.** With the clamp force of WE 11.2 and a factor of 2 on breaking load, what breaking load must the line have? What would change if the panels' damping were Q = 25?
   *Answer:* 208 N for 103.9 N; at Q = 25 the clamp is 164.6 N and the breaking load needed 329 N, still within the assumed 450 N line.

4. **A burn wire that does not cut.** In thermal vacuum one of the two heaters fails to cut the line within its 5 s pulse. List the causes you would investigate, in order, and the measurement that would separate them.
   *Answer guide:* driver current (measure at the wire), wire resistance and continuity (four-wire measurement), contact between wire and line (inspection; line tension pulls it away?), cutting temperature in vacuum higher than assumed (firing tests on line samples at tension in vacuum with a thermocouple), terminal heat sinking at cold (repeat at the cold extreme), line creep reducing tension (tension measurement).

5. **Latch load.** Using WE 11.3, compute the peak latch torque and contact force at a 5 mm latch radius for the fold hinge with the 5 N·m/rad latch, and state which ECSS clauses apply.
   *Answer:* 0.558 J absorbed; 2.36 N·m; 472 N at 5 mm (1.5 kN with a 50 N·m/rad stop). Clauses 4.7.5.4.3i and 4.7.5.4.4c (derive the latch shock; stops survive it) and 4.8.3.3.5 (test).

6. **Simulator exercise.** Fly scenario `eps_solar_panel_loss.yaml` in the simulator. At what times are the two faults injected and on which faces? Describe how the per-panel currents identify each, and whether EOSAT-1 remains power-positive with the face losses, using Table 11.5 for comparison.
   *Answer guide:* 50 % loss on +X at T+120 s and total loss on +Y at T+600 s; per-panel currents 0x012B–0x0130 isolate the faces; compare with the one-wing case of Table 11.5 to judge the margin.

7. **Detumble.** Using the effective time constant of WE 11.5, compute the detumble time from 10 °/s and the lower bound set by the magnetorquers, and the saving against the simulator's 14 °/s.
   *Answer:* 3886 s (0.68 orbit); lower bound 654 s; saving 436 s.

8. **Gravity offload.** Compute the gravity moment of one panel, and of the whole wing at full extension, about a horizontal root hinge, and compare with the root spring's end torque. Sketch an offload rig for the wing and list the rig effects that the deployment prediction must include.
   *Answer:* 0.548 N·m for one panel (6.7 times 82.2 mN·m); 2.19 N·m for both panels at full extension. Deploy with hinge axes vertical, panels on air bearings or a trolley; include trolley mass and inertia, rail friction and thread angle.

---

## References

1. ECSS, *Space engineering — Mechanisms*, ECSS-E-ST-33-01C Rev.2, 1 March 2019, clauses 4.7.5.3, 4.7.5.4 and 4.8.3.3.5, Table 4-2. [ECSS-E-ST-33-01]
2. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 6 "Structures, Materials, and Mechanisms", 2026 web edition. [NASA-SOA-6]
3. NASA CubeSat Launch Initiative, *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, October 2017. [NASA-CUBESAT101]
4. A. Florio, "Low-Cost Hold-Down and Release Mechanism for Small Satellite Deployable Solar Wings", AIAA/USU Conference on Small Satellites, 2024. [FLORIO-2024]
5. C. Lisy et al., "The Design, Analysis and Testing of Low Cost Dual Deployable Solar Panels for Small Satellite Missions", AIAA/USU Conference on Small Satellites, SSC23-WP1-16, 2023. [LISY-2023]
6. R. P. Perumal et al., "Small Satellite Reliability: A Decade in Review", AIAA/USU Conference on Small Satellites, SSC21-WKIII-02, 2021. [PERUMAL-2021]
7. Exolaunch GmbH, *EXOpod Nova User Manual*, Revision 1.2, June 2024, §2.3 Table 1 and §2.5. [EXOPOD-NOVA]
8. EnduroSat, *6U Deployable Solar Array*, product page and datasheet (accessed 1 December 2026). [ENDUROSAT-6UDSA]
9. S. K. Tullino, E. D. Swenson and J. L. M. Tullino, "Validating Deployment Dynamics of the Canisterized Satellite Dispenser (CSD)", AIAA/USU Conference on Small Satellites, 2021. [TULLINO-2021]

*Further reading (closed source, no content drawn):* T. P. Sarafin (ed.), *Spacecraft Structures and Mechanisms: From Concept to Launch*, chapter "Developing Mechanisms". [SARAFIN-SSM]
