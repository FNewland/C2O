# Chapter 7 — Passivation and Break-up Prevention

A dead spacecraft that stays in one piece is a single tracked object that will one day re-enter. A dead spacecraft that breaks up is a cloud of fragments, most of them too small to track, each on its own orbit, some of them long-lived. ESA's statistics count more than 660 fragmentation events in orbit since the start of the space age [DISCOS2026]. Some were collisions or deliberate destructions, but many were accidental break-ups of spacecraft and rocket bodies that were simply left with energy on board: propellant that later ignited, pressure vessels that failed, batteries that went into thermal runaway years after anyone was watching.

Passivation is the removal of that energy. The UN debris mitigation guidelines ask that stored energy be depleted or made safe once it is no longer needed [UNSDMG2010], and the IADC guidelines list what this means for a spacecraft: deplete residual propellant and pressurant, vent pressure vessels, design batteries against break-up and deactivate their charging lines, and stop momentum wheels [IADC2025]. ESA turns the guideline into a requirement with a probability attached [ESSBSTU007].

This chapter does the engineering. It inventories EOSAT-1's stored energy, computes each store, explains how each could break the spacecraft, and designs and verifies the passivation, including the parts that cannot be passivated fully. The analysis shows that EOSAT-1's iodine thruster stores no pressure and no chemical energy, so the battery is the largest store at the start of passivation, and EOSAT-1 has no way to disconnect it. A chemical propulsion module, which EOSAT-1 carried until December 2026 and which this chapter keeps as its worked example, adds two stores that the battery argument does not cover. And after passivation, the arrays may keep switching the electronics back on every orbit, which turns the design of the transmitters' power-on state into a passivation question.

## Learning objectives

After this chapter you should be able to:

1. Inventory the stored energy of a spacecraft (chemical, pressure, electrical, kinetic) and compute each.
2. Explain the break-up mechanism of each store.
3. Design passivation provisions and their verification, including the "safe level" alternative for small batteries.
4. Plan the passivation sequence so that on-board autonomy cannot undo it.
5. Report the residues that cannot be removed.

---

## 7.1 Why spacecraft break up

An accidental break-up needs a store of energy and a way for it to be released faster than the structure can contain. The stores on a spacecraft fall into four groups.

- **Chemical energy** in propellant: a hypergolic pair that mixes through a failed valve, a monopropellant that decomposes when it reaches a hot catalyst or is heated by the Sun after the thermal control has stopped.
- **Pressure energy** in tanks and lines: a vessel that weakens with thermal cycling, is struck by a small fragment, or is overpressurised when a heater fails on.
- **Electrochemical energy** in batteries: a cell that overcharges, develops an internal short or is heated past its stability limit, venting and igniting its electrolyte and possibly its neighbours.
- **Kinetic energy** in rotating parts: a flywheel whose bearing seizes or whose rotor fails at speed.

The requirement that addresses them is a probability requirement. ESA asks for passivation capability on every spacecraft in Earth orbit, for the spacecraft to be passivated before end of life unless it makes a controlled re-entry, and for a probability of successful passivation of at least 0.90, or 0.95 in the LEO protected region when natural decay would take more than 25 years. The probability covers every function and unit needed to passivate every store that could cause a break-up [ESSBSTU007, 5.3.2.2 a–c].

ESA also states an order of preference for how to passivate. First, deplete the energy permanently and irreversibly and prevent it from being reloaded. Second, if that is not possible, show that what remains is at a safe level [ESSBSTU007, 5.3.2.2 d]. ESA's guidance for small-spacecraft developers adds that a safe-level demonstration does not remove the need for a passivation capability; it may replace complete depletion where depletion is impossible, and the attempt to deplete is still required [ESACubeSatSDM2025].

The ordering matters because the two routes have different kinds of evidence. Depletion is verified by telemetry: the charge current is zero, or for a chemical module the propellant mass is below its residue limit. A safe level is verified by an argument, built from cell test data, protection devices and thermal analysis, that a residue cannot cause a break-up over the decades it may remain in orbit. Arguments of that kind are harder to review and easier to get wrong.

---

## 7.2 Stores of energy

### 7.2.1 Propellant and pressurant

**EOSAT-1's iodine store.** EOSAT-1's thruster stores its 0.378 kg of iodine as a solid in a porous matrix, and heats it to 80–110 °C only when it is about to fire (prop.yaml). Iodine does not burn or decompose on its own, so the propellant holds no chemical energy that could fragment the spacecraft. The reservoir holds iodine vapour at the saturation pressure of the solid, which the configuration fits as $\ln(P/\mathrm{kPa}) = 21.576 - 7383/T$. At 25 °C that is 0.041 kPa; at 50 °C, warmer than the unit's operating limit, 0.28 kPa; at the 110 °C interlock limit 10.0 kPa; and at the 113.7 °C melting point 12.1 kPa. Even the last is 1.8 % of the 0.69 MPa at which ECSS-E-ST-32-02C starts to call hardware a pressure vessel (S5 Chapter 16). There is no pressurant. The stores that the rest of this section derives, pressurant and propellant chemical energy, belong to the former monopropellant module, a 1U blowdown system whose values the analysis holds as constants (`analysis/_prop_baselines.py`). It remains the clearest example of propulsion stores that a passivation has to remove.

**Pressurant (former module).** The former propulsion was a blowdown system: the propellant is pushed out by a gas cushion in the same tank, and the pressure falls as the propellant is used. The configuration models the expansion as isothermal, with $pV$ constant: the tank of 560 cm³ starts at 22.0 bar with 237.4 cm³ of ullage, and when the propellant is gone the gas fills the whole tank at 22.0 × 237.4/560 = 9.33 bar (prop.yaml).

How much energy does a gas at pressure $p$ in a volume $V$ hold? The answer depends on how it is released, so it is worth deriving the two common measures.

If the gas expands slowly and isothermally to an ambient pressure $p_0$, the work it does is

$$W_\mathrm{iso} = \int_V^{V_0} p\, \mathrm{d}V = pV \ln\frac{p}{p_0}$$

which grows without limit as $p_0 \to 0$, because an isothermal expansion draws unlimited heat from its surroundings. A burst in vacuum is fast, so the isentropic expansion is the better model. The work done by an ideal gas expanding isentropically from $(p, V)$ to $p_0$ is

$$W_\mathrm{isen} = \frac{pV}{\gamma - 1}\left[1 - \left(\frac{p_0}{p}\right)^{(\gamma-1)/\gamma}\right]$$

and for expansion to vacuum the bracket goes to 1, so the upper bound is simply the internal energy, $pV/(\gamma-1)$. That bound is finite and does not need an ambient pressure, which makes it the natural measure in orbit.

A property of blowdown systems follows directly. Because $pV$ is constant during an isothermal blowdown, the isentropic energy bound of the pressurant is the same at the beginning and at the end of the mission. At beginning of life, 22.0 bar in 237.4 cm³ gives $pV$ = 522.3 J; at depletion, 9.33 bar in 560 cm³ gives 522.5 J. Using the propellant does not reduce the pressure energy; it only spreads it over a larger volume at lower pressure. Only venting removes it.

**Propellant (former module).** The chemical energy of LMP-103S was not given in the configuration, and the volume does not quote a value it cannot source. A lower bound comes from the thruster's own performance. The kinetic energy of the exhaust per kilogram is

$$e_\mathrm{jet} = \tfrac{1}{2}\,(I_{sp}\, g_0)^2$$

and the chemical energy released must be at least that, since no engine converts all of it into directed motion. At the end-of-life specific impulse of 196 s, $e_\mathrm{jet}$ = 1.847 MJ/kg; at 220 s it is 2.327 MJ/kg.

### 7.2.2 Batteries

EOSAT-1's battery is an 8S-1P pack of 18650 lithium-ion cells, 100 Wh, 28.8 V nominal (eps.yaml). Fully charged it holds 360 kJ, or 45 kJ per cell. A lithium-ion cell stores this energy as chemical potential between its electrodes. The failure that matters for break-up is thermal runaway: an internal short, overcharge or overheating raises the cell temperature until its electrolyte and electrodes react exothermically, the cell vents hot gas and, in a pack, the heat can propagate to the neighbouring cells. The energy released in runaway includes the stored electrical energy and the chemical energy of the materials themselves, so the stored figure is a lower bound on what a runaway can release.

What drives a dead battery towards runaway? The two main paths are charging and temperature. A battery whose charge regulator stays connected to the arrays is recharged every orbit for as long as the cells and the regulator survive, by electronics nobody can command any more. A spacecraft that tumbles without thermal control may see cell temperatures outside the qualified range. The IADC guidelines therefore ask for the charging lines to be deactivated at the end of operations [IADC2025], and why ESA's checklist for a battery safe-level case includes the worst-case post-mission cell temperature [ESACubeSatSDM2025].

### 7.2.3 Momentum wheels and other rotating parts

A reaction wheel of rotor inertia $I_w$ spinning at $\omega$ stores $\tfrac{1}{2} I_w \omega^2$. EOSAT-1's wheels have $I_w$ = 5.2 × 10⁻⁵ kg·m², fly at a bias of 1 200 rpm and can reach 5 500 rpm (aocs.yaml). The energies are small: 0.411 J per wheel at the bias speed and 8.62 J at the maximum.

The reason the IADC guidelines still ask for wheels to be stopped is not their energy as a burst hazard. A wheel left spinning and powered keeps its bearings and motor running for years, and a wheel controller that is still powered may respond to sensor noise or to a dead attitude loop by spinning up. Stopping and unpowering the wheels also removes their momentum from the dead spacecraft, which affects the tumbling it will settle into.

If a wheel loses power at speed, friction stops it. With the friction model in aocs.yaml (Coulomb torque $c$ = 2.0 × 10⁻⁶ N·m and viscous coefficient $b$ = 1.0 × 10⁻⁸ N·m·s), the equation $I_w \dot\omega = -(c + b\omega)$ integrates to a coast-down time

$$t_\mathrm{stop} = \frac{I_w}{b}\ln\left(1 + \frac{b\,\omega_0}{c}\right)$$

which from 1 200 rpm is 2 535 s, about 42 minutes. With Coulomb friction alone the time would be $I_w\omega_0/c$ = 3 267 s; the viscous term shortens it, as it must.

### 7.2.4 Pyrotechnics and residual heat

EOSAT-1 carries no pyrotechnic devices: its deployables use other release mechanisms, and its propulsion has no pyrotechnic valves. A spacecraft that does carry them must show that unfired devices cannot fire inadvertently after end of life, either by firing them before passivation or by removing their firing energy.

Residual heat matters on one unit: the iodine reservoir, which is heated to 80–110 °C before each arc. NOM-014 switches its heater off at Step 9. A cold reservoir holds its iodine as a solid, and iodine deposits in the orifice when the unit is off, which closes the flow path [RAFALSKYI2021]. The former module's equivalent was the catalyst bed, preheated to above 180 °C; a hot bed in contact with residual propellant was a decomposition path, which was one reason that card depleted the propellant before it turned the heater off.

---

## 7.3 Designing for passivation

### 7.3.1 Venting, depletion, disconnects

Each store has a preferred passivation action and a fallback.

**Propellant: depletion by burning.** For a chemical propellant the preferred action is to burn the remainder, retrograde, which also lowers the orbit. Every propulsion system has an unusable residue below which the feed system cannot deliver propellant reliably; the former module's arm interlock refused below 5 g, and that residue stayed on board. An alternative some designs use is venting the propellant through a dedicated valve, which removes it without combustion but needs extra hardware. EOSAT-1's iodine needs neither. It stores no energy, so the passivation leaves it in place: at least the 19 g that the arm interlock keeps as an unusable residual (prop.yaml `interlocks.prop_min_g`), and in practice between 178 g and 297 g, depending on whether the simulator's rate or the rocket equation describes the mission's use (`analysis/ch07_passivation.py`). Burning it to the residual would take about 750 more arcs, two months of firing, and would add starts that the thruster has not been qualified for (S5 finding S5-DR-16).

**Pressurant: venting.** Removing the pressure energy needs a path from the gas to space: a vent valve, or a thruster valve left open once the propellant is gone. The former module had neither, and its disposal card recorded that the residual tank pressure of about 9–10 bar could not be vented with the existing commands. Section 7.5 keeps that as a closed design-review finding. EOSAT-1's iodine unit has no pressurant to vent.

**Battery: disconnect, or stop the charge.** The cleanest passivation is a switch that disconnects the battery from both the arrays and the loads, irreversibly. A pack without one can at least be stopped from charging: EOSAT-1's charge regulator (device 0x010F) can be switched off by telecommand (EOL-001 Step 5), after which the arrays cannot charge the battery and it discharges through the loads that remain.

**Wheels: ramp down, then remove power.** EOL-001 Step 4 commands all wheels to zero speed, turns off momentum management, puts the AOCS in its off mode and switches the wheel power line off.

### 7.3.2 Inhibits and autonomy

A store made safe by telecommand stays safe only if nothing on board makes it unsafe again. This is the most important design principle of passivation and the easiest to overlook, because the autonomy that could undo it was designed to protect the spacecraft.

EOSAT-1 has three kinds of on-board automation: a time-tagged schedule (PUS service 11), on-board control procedures (service 18) and event-action rules triggered by on-board monitoring (services 12 and 19). Two event-action rules matter at end of life. One raises the transmitter power when the uplink lock drops and returns; the other switches to the other transponder after 24 hours without an accepted telecommand, a condition that becomes permanent after the last command of the mission (O1 §19.6). A load switched off from the ground would be switched back on by these rules.

EOL-001 therefore disables automation first: Step 1 empties the schedule and stops every on-board procedure, Step 2 disables the two event-actions and the whole monitoring service, and only then do Steps 3 to 5 switch off the payload, the wheels and the charge path. The design requirement behind this order belongs to S6 and S7 (*On-board Computers and FPGAs*, *Flight Software*): every autonomous function must be disableable by telecommand, verifiably, and its disabled state must survive the resets the spacecraft will undergo after end of life.

The propulsion has its own inhibit. NOM-014 Step 9 disarms the system, turns off the reservoir heater, latches a ground inhibit (`PROP_INHIBIT_SET`, arm-inhibit bit 9) and switches off the propulsion power line. Two independent inhibits, a latched software flag and a removed power line, protect against a single command or a single fault re-enabling the thruster.

### 7.3.3 The safe-level argument for small cells

When a battery cannot be disconnected, ESA accepts a demonstration that its residue is at a safe level. The guidance lists what the demonstration must consider [ESACubeSatSDM2025]:

- the cells' characteristics, supplier reputation and flight heritage, including any known anomalies;
- qualification, lot-acceptance and abuse test data (overcharge, short circuit, crush, thermal);
- protection devices: current-interrupt devices, positive-temperature-coefficient elements, breakers, vent valves, leak-before-burst behaviour;
- whether the passivated state holds over the whole orbital life in the thermal and radiation environment;
- the worst-case residual energy, with the note that a few cells on a small spacecraft at low altitude may not be a critical hazard;
- the worst-case post-mission cell temperature against the thermal-runaway onset;
- the battery's location in the spacecraft and the disposal altitude.

The checklist also sets a threshold: a battery whose capacity exceeds 100 Wh needs a structural analysis of what happens if a cell fails. EOSAT-1's battery is 100 Wh exactly. It sits on the threshold without exceeding it, and a reviewer will reasonably ask whether a datasheet tolerance or a later battery change would take it over.

EOSAT-1's design helps the argument in two respects. Its cells are small commercial 18650 cells, whose behaviour in abuse tests is widely characterised and which commonly include internal current-interrupt and pressure-relief devices; the supplier's data for the actual cells must confirm it. And its altitude is low: whatever happens to the battery, the fragments of a break-up at 368 to 513 km decay within years. One feature hurts it: the pack stays connected to the bus, and section 7.5 shows that the bus may not stay dead.

---

## 7.4 Verifying and reporting passivation

### 7.4.1 Probability of successful passivation

ESA's 0.90 requirement applies to the passivation chain as a whole. For EOSAT-1 that chain is short: commanding (TT&C, two transponders), the computer that executes the commands (a cold-redundant pair) and the EPS switching that opens the charge path. With the same assumed unit reliabilities as Chapter 6 for these units (0.995, 0.995 and 0.990 at two years), the probability of successful passivation is 0.980 at two years and 0.970 at three. The propulsion is not in this chain: if it has failed, its passivation consists of safing what can be safed and reporting the residue, and the battery and wheels can still be passivated.

*[Source: analysis/ch07_passivation.py (P_passivation)]*

The passivation chain is therefore more reliable than the disposal chain, which is the right way round. A spacecraft that cannot dispose of itself should still be able to passivate, so that the natural decay that follows is decay of an inert object.

### 7.4.2 Verification statements

Each passivation function needs a verification statement in the SDMP (Chapter 5, item 7) that a reviewer can check. A statement names the function, the method, the level and the acceptance criterion. Two examples for EOSAT-1:

- **Battery charge path opened.** "The battery charge regulator can be switched off by the telecommand used in EOL-001 Step 5, after which the battery charge current is zero in sunlight. Verified by test at system level on the flight model during the end-to-end functional test: with the arrays illuminated by the solar simulator and the regulator commanded off, `eps.actual_charge_current_a` (0x0143) reads 0 A within 60 s and the state of charge falls. Verified again in flight by the same telemetry at EOL-001."
- **Propulsion permanently inhibited.** "The propulsion cannot be armed after NOM-014 Step 9. Verified by test on the flight model: after `PROP_INHIBIT_SET(on=1)`, `PROP_ARM` is refused and arm-inhibit bit 9 remains set after a computer reset. Verified by review of the flight-software specification that no on-board function clears the latch."

The second statement includes a reset, and that detail is deliberate. A passivated spacecraft will reset many times in its remaining years, as its battery and arrays degrade. A passivated state that a reset could clear has to be counted as unpassivated in the report.

### 7.4.3 Reporting residues

Every passivation leaves something behind, and the report must say what. ESA's DRD for the debris mitigation report asks, for each energy-storing component, for the design and operational measures, the residual energy and the remaining risk [ESSBSTU007, Annex B item 7]. ISED's final report within 60 days of decommissioning asks for the passivation state of the battery, wheels and pressurant (O1, EOL-003 Step 4). Section 7.5 gives EOSAT-1's.

---

## 7.5 EOSAT-1's passivation

### 7.5.1 Worked Example 7.1: EOSAT-1's stored energy at end of life

**Inputs.**

- Iodine: 0.378 kg loaded, 19 g unusable residual, vapour-pressure fit $\ln(P/\mathrm{kPa}) = 21.576 - 7383/T$ (prop.yaml); no pressurant.
- Former module, for comparison (held constants): tank 560 cm³, 22.0 bar at beginning of life with 237.4 cm³ of ullage, 9.33 bar at depletion, propellant density 1 240 kg/m³. [EXTENSION X-10, an assumption: pressurant is nitrogen, γ = 1.4; helium, γ = 5/3, shown as an alternative. The configuration does not name the gas.]
- Former module: propellant residue below 5 g; 0.044 kg left after the disposal burns; specific impulse 196–220 s.
- Battery 100 Wh (eps.yaml); state of charge at least 70 % at the start of EOL-001 (card precondition).
- Four wheels, $I_w$ = 5.2 × 10⁻⁵ kg·m², 1 200 rpm bias, 5 500 rpm maximum (aocs.yaml).

**Method.** Iodine: vapour pressure at the reservoir temperature. Pressurant: $pV \ln(p/p_0)$ with $p_0$ = 1 bar for comparison with ground practice, and $pV/(\gamma-1)$ as the vacuum bound. Propellant: jet-energy lower bound. Battery: capacity × state of charge. Wheels: $\tfrac{1}{2} I_w \omega^2$.

**Result.** Table 7.1 and Figure 7.1.

**Table 7.1** — EOSAT-1's stored energy at the start of passivation, with the former monopropellant module's stores for comparison.

| Store | State | Energy | Basis |
|---|---|---|---|
| Battery | 100 % state of charge | 360 kJ | 100 Wh |
| Battery | 70 %, EOL-001 precondition | 252 kJ | |
| Iodine | 178–297 g solid, heater off | no chemical or pressure energy; vapour 0.041 kPa at 25 °C | prop.yaml fit |
| Pressurant | none | 0 | |
| Former module: propellant | 44 g after the disposal burns | ≥ 81.3 kJ | jet energy at 196 s |
| Former module: propellant | 5 g residue after depletion | ≥ 9.24 kJ | jet energy at 196 s |
| Former module: propellant | full 0.400 kg load | ≥ 931 kJ | jet energy at 220 s |
| Former module: pressurant | 9.33 bar in 560 cm³ | 1.31 kJ (N₂), 0.78 kJ (He) | $pV/(\gamma-1)$ |
| Former module: pressurant | 9.33 bar, isothermal to 1 bar | 1.17 kJ | $pV\ln(p/p_0)$ |
| Former module: pressurant | 22.0 bar in 237.4 cm³ (beginning of life) | 1.31 kJ (N₂); 1.62 kJ isothermal to 1 bar | |
| Wheels | four at 5 500 rpm | 34.5 J | |
| Wheels | four at 1 200 rpm | 1.64 J | |

*[Source: analysis/ch07_passivation.py; output ch07_passivation.out.json]*

![Figure 7.1](figures/out/fig_l2_7_1_energy.png)

**Figure 7.1** — EOSAT-1's stored energy by source at the start of passivation, on a logarithmic scale, with the former monopropellant module's stores for comparison (the iodine unit adds none).

**Checks.**

- *Iodine vapour.* At 25 °C, $T$ = 298.15 K: 21.576 − 7383/298.15 = −3.187, and e^(−3.187) = 0.041 kPa. The fit reproduces the 2–6 kPa that the paper gives at 80–100 °C (3.47 kPa at 90 °C, prop.yaml).
- *Former module, consistency.* Isothermal blowdown from 22.0 bar in 237.4 cm³ to 560 cm³ gives 9.33 bar, the former configured end pressure.
- *Invariance.* $pV$ is 522.3 J at beginning of life and 522.5 J at depletion, equal within rounding, so the vacuum bound is the same, as derived in §7.2.1.
- *Ordering of the two pressure measures.* At beginning of life the isothermal work to 1 bar (1.62 kJ) exceeds the isentropic bound (1.31 kJ for nitrogen); at depletion it is smaller (1.17 kJ). Both are expected: the isothermal figure grows with $\ln(p/p_0)$ and includes heat drawn from outside, while the isentropic bound depends only on $pV$.
- *Dimensions.* bar × cm³ = 10⁵ Pa × 10⁻⁶ m³ = 0.1 J; 9.33 × 560 × 0.1 = 522.5 J.

**What the inventory says.** With the iodine thruster, the battery and the wheels are EOSAT-1's only stores, and the battery at 70 % holds more than 7 000 times the wheels' energy at maximum speed. Expressed as a TNT equivalent, which is a crude but familiar scale, the full battery corresponds to 86 g. With the former module the battery held 3.1 times the lower-bound energy of the propellant left after the disposal burns (the propellant's true chemical energy is higher, but not known from open data) and nearly 200 times the pressurant's, 0.31 g of TNT. The order of passivation priorities follows: the battery first, then the wheels; for a chemical module, the propellant and the pressure vessel come between them. The order of the passivation *sequence* is different, for the reasons of §7.3.2.

### 7.5.2 The depletion burn

EOSAT-1's iodine is left in place, for the reasons of §7.3.1, so NOM-014 no longer flies a depletion burn. The former module's card did, and the arithmetic shows how a depletion burn doubles as a disposal measure. Its Step 8 burned the propellant left after the six disposal burns, retrograde, until the arm interlock refuses at 5 g. With 0.044 kg on board and a dry mass of 12.0 kg, the rocket equation at 196 s gives

$$\Delta v = I_{sp}\, g_0 \ln\frac{12.044}{12.005} = 6.23\ \mathrm{m/s}$$

Flown at the apogee of the 513 × 390 km orbit, it lowers the perigee to **368.0 km**; the 3.58 km per m/s sensitivity of Chapter 6 gives 367.7 km as a check. The residual lifetime falls from 1.46 to **1.12 years** at mean activity and from 4.17 to **3.19 years** at solar minimum. Depleting the propellant was therefore a disposal measure as well as a passivation measure: it more than doubled the solar-minimum margin to the five-year limit, from 0.83 to 1.81 years. The iodine design gives up that extra margin; the iodine left over could buy it back only with about 750 more arcs.

*[Source: analysis/ch07_passivation.py (propellant, former module; iodine)]*

### 7.5.3 Worked Example 7.2: battery discharge after the charge path opens

**Inputs.**

- Battery 100 Wh at 70 % when EOL-001 Step 5 opens the charge path (eps.yaml; EOL-001 precondition).
- Loads that remain after EOL-002: the computer line at 6 W (3 W computer and 3 W EPS housekeeping, eps.yaml) and the S-band receiver at 1.5 W, which is not switchable. Before EOL-002, the S-band transmitter adds 5 W while keyed. The battery heater (8 W) and computer heater (4 W) are thermostat-controlled (tcs.yaml) and add up to 12 W when cold.
- The charge regulator gate in the simulator's EPS model clamps the net battery power to zero or below when the regulator is off: the arrays can no longer charge the battery but still carry the loads in sunlight, so the battery discharges only in eclipse.
- Eclipse fraction at 513 km for the year's beta angles of 20.8° to 31.2°.

**Method.** Eclipse fraction from a cylindrical shadow,

$$f_\mathrm{ecl} = \frac{1}{\pi}\arccos\left(\frac{\sqrt{h^2 + 2R_E h}}{(R_E + h)\cos\beta}\right)$$

then the time to empty the battery from 70 %, continuous and eclipse-only, by hand and by a one-minute time-stepped simulation over the 94.9-minute orbit.

**Result.** The eclipse fraction is 0.354 at β = 31.2° and 0.367 at β = 20.8°, against 0.351–0.372 from the simulator's power-budget tool, which uses a conical shadow with penumbra; the middle value 0.361 is used. Table 7.2 and Figure 7.2 give the discharge times.

**Table 7.2** — Time for EOSAT-1's battery to discharge from 70 % after the charge path opens.

| Loads | Power | Continuous discharge | Eclipse-only discharge (hand) | Eclipse-only (time-stepped) |
|---|---|---|---|---|
| Computer + receiver | 7.5 W | 9.3 h | 25.9 h | 25.5 h |
| + both heaters on | 19.5 W | 3.6 h | 10.0 h | 9.7 h |
| + S-band transmitter (before EOL-002) | 12.5 W | 5.6 h | 15.5 h | — |

*[Source: analysis/ch07_passivation.py (discharge, discharge_series)]*

![Figure 7.2](figures/out/fig_l2_7_2_discharge.png)

**Figure 7.2** — EOSAT-1's battery state of charge after EOL-001 opens the charge path, for two load cases, with the arrays carrying the loads in sunlight (solid, steps) and without (dashed).

**Checks.** The time-stepped and hand results differ by 1.5–3 %, because the simulation ends partway through an orbit while the hand result treats the eclipse as a uniform fraction. The eclipse fraction agrees with the simulator's tool within the difference between cylindrical and conical shadow models.

**What the result means.** O1 Chapter 19 says the remaining loads "empty it within hours". With the arrays carrying the loads in sunlight, the battery takes about a day to reach zero with the heaters off and about ten hours with them on. EOL-002, which needs a state of charge above 40 % for the transmitters, must therefore follow within the same pass or the next, as the card says: at 12.5 W with the transmitter on, the battery falls from 70 % to 40 % in about 2.4 hours of continuous discharge, or about 6.65 hours when it discharges only in eclipse. The card's "this pass or the next" is consistent with both.

### 7.5.4 After the battery is empty

The analysis of Worked Example 7.2 ends when the state of charge reaches zero. The spacecraft does not end there. In sunlight, an EPS of EOSAT-1's architecture still delivers array power to the bus, so the computer and the receiver may switch on each time the spacecraft leaves eclipse and off each time it enters, every 95 minutes, for as long as the arrays and electronics survive, with consequences for both the battery and the transmitters.

**The battery never becomes passive.** It sits at the bottom of its range, connected to a bus that is energised half of every orbit. Lithium-ion cells held at very low states of charge can degrade in ways that raise the risk of internal shorts later. The safe-level case of §7.3.3 has to consider this regime explicitly, and the thermal case with it, since an unpowered battery heater cannot hold the cells above their minimum temperature during the eclipses of a tumbling spacecraft.

**The transmitters may come back.** Each power-on is a reset. Whether a transmitter radiates after a reset depends on its default state. EOSAT-1's UHF beacon is a bootloader beacon (ttc.yaml): it is the radio the bootloader uses to show that the computer is alive, and the beacon packet is the only telemetry the bootloader produces. The configuration does not state whether the beacon's power amplifier comes up on or off after a reset. If it comes up on, a passivated EOSAT-1 would transmit on 437.5 MHz on every sunlit pass, against the radio regulations' cessation requirement and the amateur-satellite community's guidance that a power reset must not re-enable a transmitter (O1 §19.4.2, §19.7). EOL-002's listening passes would hear it; nothing in the cards could stop it.

### 7.5.5 EOSAT-1's passivation report

Figure 7.3 shows the passivation sequence as flown by the cards, with the residue each step leaves.

![Figure 7.3](figures/out/fig_l2_7_3_sequence.png)

**Figure 7.3** — EOSAT-1's passivation sequence from NOM-014 Step 8 to EOL-002, distinguishing energy stores, on-board autonomy and emissions, with the residue left by each step.

The residue section of EOSAT-1's final debris mitigation report then reads as follows.

> **Residues after passivation.** Propellant: [mass] g of solid iodine, not less than the 19 g unusable residual, left in the thruster's porous matrix with the reservoir heater off; iodine stores no chemical energy, and its vapour pressure at spacecraft temperature is below 0.3 kPa. Pressurant: none; the propulsion has no pressurised part. Wheels: stopped and unpowered. Battery: charge regulator off since [date]; the battery discharged through the computer and receiver loads and cannot be disconnected; it remains connected to a bus that the solar arrays energise in sunlight. Propulsion: disarmed, reservoir heater off, power unit off, ground inhibit latched, power line off. Autonomy: schedule emptied, on-board procedures stopped, on-board monitoring and radio event-actions disabled. Transmitters: S-band amplifier and transmitter and UHF beacon off; no carrier heard at the two listening passes.

### 7.5.6 Design-review findings

**L2-DR-06: the transmitters' state after a power-on reset is not defined, and the bus may be re-energised every orbit after passivation.**

*Finding.* With the charge path open and the battery empty, the arrays can still power the bus in sunlight (simulator EPS model). The UHF beacon is a bootloader beacon whose power-on state is not stated in ttc.yaml. If it powers up transmitting, EOSAT-1 would resume emissions on every sunlit pass after EOL-002.

*Options.* (1) Specify that both transmitters power up off after any reset and stay off until a positive ground command (the amateur-satellite guidance), and verify it by test on the flight model. (2) Add an EPS function that latches the bus off once the battery has passed a low-voltage threshold after passivation. (3) Add a hardware disconnect that removes the arrays from the bus at end of life.

*Recommendation.* Option 1 as a requirement on S8 and S6, verified by test; option 2 considered for the successor.

**L2-DR-07: pressurant cannot be vented (closed 4 December 2026; kept as a worked finding).**

*Finding (former module).* About 9.33 bar remained in the 560 cm³ tank after depletion, up to 1.31 kJ for nitrogen. The IADC guidelines ask for pressure vessels to be vented [IADC2025]; ESA prefers permanent depletion and accepts a safe-level demonstration [ESSBSTU007].

*Options.* (1) Accept with a safe-level argument: the energy is three orders of magnitude below the battery's, the vessel operates at less than half its qualified pressure, and its failure would release gas rather than fragments if it is designed leak-before-burst. (2) Add a vent valve or a commandable path through the thruster valve with the catalyst bed cold, at a cost in mass, a new failure mode (an inadvertent vent during the mission) and verification. (3) For the successor, a system whose pressurant can be expelled through the thruster at end of life.

*Recommendation (as raised).* Option 1 for EOSAT-1, with the tank's leak-before-burst behaviour confirmed by S5; option 3 for the successor.

*Closure.* The change to an iodine thruster removed the pressurant. S5 closed its matching finding S5-DR-13 on the same date.

**L2-DR-08: the battery cannot be disconnected and sits at the 100 Wh safe-level threshold.**

*Finding.* EOSAT-1 can only stop the battery charging. ESA's checklist requires a structural analysis above 100 Wh; EOSAT-1 is at 100 Wh. The bus may be energised every sunlit pass after passivation (L2-DR-06).

*Options.* (1) Build the safe-level case with the cell supplier's abuse-test data, the pack's protection devices and a post-mission thermal analysis of the tumbling spacecraft (S2 and S3). (2) Add a latching battery disconnect for the successor, with two inhibits against inadvertent operation. (3) Keep the capacity strictly below 100 Wh in any future battery change.

*Recommendation.* Option 1 for EOSAT-1; option 2 for the successor, raised with S3.

---

## Summary

| Topic | Key points |
|---|---|
| Requirement | Passivation capability on every spacecraft; probability ≥ 0.90 (0.95 if natural decay > 25 yr); deplete permanently first, safe level second |
| Iodine | No chemical or pressure energy; vapour 0.041 kPa at 25 °C, 12.1 kPa at the melting point; passivated by switching the heater, power unit and line off and latching the inhibit; 178–297 g left in place |
| Pressurant (former module) | Vacuum energy bound $pV/(\gamma-1)$; constant during isothermal blowdown (522 J, 1.31 kJ with nitrogen); only venting removes it; the former module could not vent (L2-DR-07, closed) |
| Propellant (former module) | Lower bound $\tfrac{1}{2}(I_{sp}g_0)^2$ per kg; 44 g after disposal ≥ 81.3 kJ; depletion burn of 6.23 m/s lowered the perigee to 368.0 km |
| Battery | 360 kJ full, 252 kJ at 70 %: the largest store; charge path opened; empties in about 26 h (7.5 W) or 10 h (with heaters) when discharging in eclipse only |
| Wheels | 1.64 J at bias; stopped and unpowered; coast down in about 42 min if unpowered at speed |
| Autonomy | Disable schedule, procedures, monitoring and event-actions before switching loads; inhibits must survive resets |
| EOSAT-1 findings | Transmitter state after reset undefined (L2-DR-06); no vent path (L2-DR-07); battery not disconnectable at the 100 Wh threshold (L2-DR-08) |

---

## Problems

1. **Pressurant energy.** Compute the isentropic vacuum energy bound and the isothermal work to 1 bar of the former EOSAT-1 module's pressurant at beginning of life (22 bar, 237.4 cm³) and at depletion (9.33 bar, 560 cm³), for nitrogen. Explain why one measure is the same at both points and the other is not.

2. **The missing vent.** Why did the former EOSAT-1 module have no venting path, and what would one cost in mass, in risk during the mission, and in verification? Give one argument for and one against adding it to a successor.

3. **Verification statement.** Write the verification statement for "battery charge path opened", including method, level, test set-up and acceptance criterion.

4. **Wheels before autonomy.** A colleague proposes stopping the wheels before disabling the on-board autonomy in EOL-001, "because the wheels are the AOCS team's job and they are ready first". What could go wrong?

5. **Self-discharge.** After EOL-002 the battery reaches 20 % and then the computer stops drawing power (assume the bus is never re-energised). With a self-discharge of 2 % of capacity per month, how long until the battery reaches 0 %? What does this tell you about relying on self-discharge for passivation?

6. **Residue paragraph.** Draft the residue paragraph of EOSAT-1's disposal report for the case in which the former monopropellant module failed before disposal, with 0.21 kg of propellant left in the tank. Then redraft it for the iodine thruster failing before disposal with 0.30 kg of iodine on board.

7. **Depletion burn.** Using the rocket equation, compute the Δv of the former module's depletion burn from 44 g to 5 g at 196 s and the perigee it reaches from the 513 × 390 km orbit. Check with the 3.58 km per m/s sensitivity.

8. **Wheel coast-down.** Derive the coast-down time of a wheel with Coulomb and viscous friction and evaluate it for EOSAT-1's wheels from 5 500 rpm.

### Answers

1. Beginning of life: $pV$ = 522.3 J; vacuum bound 1.31 kJ; isothermal to 1 bar 1.62 kJ. Depletion: $pV$ = 522.5 J; vacuum bound 1.31 kJ; isothermal 1.17 kJ. The vacuum bound depends only on $pV$, which is constant in an isothermal blowdown; the isothermal work also depends on $\ln(p/p_0)$, which falls as the pressure falls.
2. Open answer. A vent valve adds mass and a single-fault path to losing the propellant during the mission; it must be inhibited during the mission and proven to work after years of disuse.
3. See §7.4.2.
4. With autonomy still active, momentum management or a safe-mode event-action could re-enable the wheels or the AOCS, or an event-action could react to the attitude loss; the operations team would see wheels spinning up after they were stopped and could not tell whether a command or a rule did it.
5. 20 %/(2 % per month) = 10 months. Self-discharge is slow and its rate falls at low state of charge, so it cannot be relied on as the passivation; it is a background effect in the safe-level case.
6. Open answer: propellant 0.21 kg not depleted (at least 0.388 MJ chemical energy by the jet-energy bound at 196 s); pressurant at the pressure reached at the time of the failure; plus the battery, wheels and autonomy as in §7.5.5; natural decay lifetime stated. For the iodine case: 0.30 kg of solid iodine, no chemical or pressure energy, reservoir heater, power unit and line off, inhibit latched; the residual lifetime is that of natural decay from the orbit at the time of the failure.
7. 6.23 m/s; 368.0 km (367.7 km by the sensitivity).
8. $t = (I_w/b)\ln(1 + b\omega_0/c)$; from 5 500 rpm ($\omega_0$ = 576.0 rad/s): $b\omega_0/c$ = 2.88, $t$ = 5 200 × ln(3.88) = 7 050 s, about 1.96 h.
