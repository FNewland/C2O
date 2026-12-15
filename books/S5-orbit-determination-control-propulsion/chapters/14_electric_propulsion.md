# Chapter 14 — Electric propulsion

A chemical thruster carries its energy in the propellant, and the chemistry caps the exhaust velocity at a few kilometres per second. An electric thruster separates the two: the propellant is only reaction mass, and the energy comes from the solar array. Exhaust velocities of 10 to 40 km/s become possible, so a small mass of propellant gives a large velocity change, and the limit moves from propellant to power. A 6U spacecraft with tens of watts to spare can carry hundreds of metres per second of Δv in a 1U unit, provided it can wait weeks for the thrust to deliver it. EOSAT-1 is such a spacecraft: since December 2026 it flies an iodine gridded-ion thruster of the ThrustMe NPT30-I2 class, chosen when its former monopropellant module was found to be a controlled good (Chapter 13, §13.7). This chapter develops the power relation that governs every electric thruster, describes the four families used on small spacecraft (electrothermal, gridded ion, Hall effect and electrospray or field-emission), treats low-thrust operations under eclipse and power limits, and lists the integration issues that do not arise with a chemical system. Section 14.8 then describes EOSAT-1's thruster as a design: its operating point and efficiency, the storage and sublimation of its iodine, its neutraliser and plume, its power and heat in a 20-minute arc, and its life. Section 14.9 compares it with a commercial FEEP unit. Every number is computed by `analysis/ch14_ep_sizing.py` and `analysis/ch14_problems.py` and recorded in `analysis/NUMBERS_ch14.md`.

## Learning outcomes

After working through this chapter you will be able to:

1. Relate thrust, specific impulse, power and efficiency, and size a power-limited electric propulsion system, including the choice of specific impulse for a fixed mission time.
2. Describe the physics of resistojets, gridded ion, Hall-effect and electrospray or FEEP thrusters, and compute their exhaust velocities from first principles.
3. Plan a low-thrust manoeuvre with eclipse and power constraints, and use Edelbaum's result for a spiral between circular orbits.
4. Assess the integration issues of electric propulsion: neutralisation, plume, contamination, EMC, charging and propellant storage.
5. Size an iodine gridded-ion system on a small spacecraft: operating point, reservoir warm-up and vapour pressure, power per firing arc, module heat and cycle life.

---

## 14.1 Power-limited propulsion

The kinetic power carried by an exhaust jet of mass flow $\dot m$ and exhaust velocity $v_e$ is $\tfrac12 \dot m v_e^2$. Since thrust is $F = \dot m v_e$, the jet power is

$$P_{jet} = \frac{1}{2} F\, v_e$$

An electric thruster converts input electrical power $P$ into jet power with a total efficiency $\eta = P_{jet}/P$, which includes the power processing unit, ionisation or heating losses, beam divergence and unionised propellant. The input power needed for a thrust $F$ at exhaust velocity $v_e = I_{sp} g_0$ is therefore

$$P = \frac{F\, v_e}{2\eta} = \frac{F\, I_{sp}\, g_0}{2\eta}$$

and the thrust per unit power is

$$\frac{F}{P} = \frac{2\eta}{I_{sp}\, g_0}$$

At fixed power and efficiency, thrust falls in inverse proportion to specific impulse: doubling $I_{sp}$ halves the propellant for a given Δv and halves the thrust, so the manoeuvre takes twice as long. And the thrust available per kilowatt is small. At 1500 s and an efficiency of 0.6 the relation gives 81.6 mN/kW. NASA's small-spacecraft survey notes that electric thrusters generally deliver less than 75 mN per kilowatt [SST-SOA-4]; at $\eta$ = 0.6 that thrust-to-power corresponds to a specific impulse of 1632 s, so the survey's figure is what the relation predicts for thrusters in the 1500–3000 s class with realistic efficiencies. Figure 14.1 plots the relation.

![Figure 14.1](figures/out/fig_s5_14_1_thrust_power.png)

**Figure 14.1** — Thrust per unit input power against specific impulse for total efficiencies of 0.1 to 0.7, with the 75 mN/kW line of [SST-SOA-4], the ENPULSION NANO R3 datasheet point (350 µN at 45 W, 2500 s) and EOSAT-1's iodine thruster at its design point (0.80 mN at 60 W, 1165 s).

*[Source: `figures/scripts/fig_s5_14_1_thrust_power.py`; datasheet values from [ENPULSION-NANO], [THRUSTME-NPT30], [RAFALSKYI-2021]]*

The NANO R3 point shows what the total efficiency of a small unit can be. Its jet power at 350 µN and 2500 s is 4.29 W, against a datasheet input of 30–50 W [ENPULSION-NANO]; taking 45 W, the total efficiency is 9.5 % and the thrust per kilowatt 7.8 mN/kW, an order of magnitude below the larger thrusters the survey describes. Part of a small thruster's power goes to fixed loads (heaters that keep the propellant liquid, the neutraliser, the control electronics) that do not scale down with thrust, so efficiency falls with size.

EOSAT-1's iodine thruster sits at 13.3 mN/kW: 0.80 mN for a 60 W input. At its design specific impulse of 1165 s the jet power is $\tfrac12 \times 0.80 \times 10^{-3} \times 11\,425 = 4.57$ W, a total efficiency of 7.6 %, in the same range as the NANO R3 (section 14.8.2 explains where the rest goes). For comparison, the monopropellant thruster EOSAT-1 carried until December 2026 produced 0.33 N at 220 s, a jet power of 356 W from chemical energy. No 6U spacecraft could supply that electrically; the chemical thruster's advantage is that its energy comes in the tank.

*[Source: `analysis/ch14_ep_sizing.py`]*

### 14.1.1 The best specific impulse for a fixed mission time

A higher specific impulse saves propellant but needs more power, and power costs mass in arrays, batteries and power electronics. If the power system's mass is proportional to its power, $m_{ps} = \alpha P$ with $\alpha$ the specific mass in kg/W, then for a manoeuvre of duration $t$ at constant thrust $F$ the two masses that depend on $v_e$ are

$$m_{ps} + m_p = \frac{\alpha F v_e}{2\eta} + \frac{F t}{v_e}$$

The first term grows with $v_e$ and the second falls. Setting the derivative to zero gives the exhaust velocity that minimises their sum,

$$v_e^{*} = \sqrt{\frac{2\eta\, t}{\alpha}}$$

at which the two masses are equal. The result is a design guide. It assumes the manoeuvre uses the full power for the full time and that propellant and power-system mass are the only variables. It shows why short missions favour lower specific impulse. With $\alpha$ = 0.05 kg/W and $\eta$ = 0.5 [ASSUMPTION: illustrative values for a small-spacecraft power system and thruster], a 30-day manoeuvre is best served by $v_e^*$ = 7200 m/s, about 734 s, and a 90-day manoeuvre by 1272 s (Problem 14.2). A spacecraft whose power is already sized by its payload, as EOSAT-1's is, pays nothing extra for power that would otherwise be idle, which pushes the choice towards high specific impulse and long firing times.

*[Source: `analysis/ch14_ep_sizing.py`, `analysis/ch14_problems.py`]*

---

## 14.2 Electrothermal thrusters

Electric thrusters differ in how they give the propellant its energy. Figure 14.2 sets the principles side by side before the following sections take each family in turn.

![Figure 14.2](figures/out/fig_s5_14_2_ep_types.png)

**Figure 14.2** — Principles of the four electric thruster families, redrawn from first principles: a resistojet heats the gas and expands it in a nozzle; a gridded ion thruster extracts ions from a plasma and accelerates them across grids at voltage $V$, with a neutraliser; a Hall thruster accelerates ions in an annular channel with an axial electric field and a radial magnetic field that traps electrons in an azimuthal drift; an electrospray or FEEP thruster extracts ions from a liquid meniscus in a strong field, with a neutraliser.

*[Source: schematic; `figures/scripts/fig_s5_14_2_ep_types.py`; physics as described in [EP-GOEBEL] and [MIT-16.522]]*

The simplest electric thruster heats a gas electrically and expands it through a nozzle. In a **resistojet** the gas flows over a resistively heated element; in an **arcjet** an electric arc heats it directly to higher temperature. The ideal exhaust velocity is that of any thermal rocket, set by the stagnation temperature $T_c$ and the molar mass $M$:

$$v_{e,max} = \sqrt{\frac{2\gamma}{\gamma - 1}\,\frac{R_u T_c}{M}}$$

Raising the temperature raises the exhaust velocity as $\sqrt{T_c}$, and the materials of the heater and chamber cap the temperature. A light propellant helps, which is why water, ammonia and hydrogen appear in resistojet studies. Table 14.1 evaluates the ideal velocity for two propellants.

**Table 14.1** — Ideal exhaust velocity of electrothermal thrusters (infinite expansion, frozen $\gamma$).

| Propellant and stagnation temperature | $\gamma$ | $v_{e,max}$ (m/s) | $I_{sp,max}$ (s) |
|---|---|---|---|
| Nitrogen, 300 K (cold gas) | 1.40 | 789 | 80.5 |
| Nitrogen, 1000 K | 1.35 | 1513 | 154 |
| Water vapour, 600 K | 1.33 | 1494 | 152 |
| Water vapour, 1000 K | 1.30 | 2000 | 204 |

*[Source: `analysis/ch14_ep_sizing.py`; $\gamma$ values are representative [ASSUMPTION]]*

The water row at 600 K agrees with the 150 s that Chapter 12 assumed for a water resistojet (Table 12.2), which serves as an independent check on that assumption, and the nitrogen row bounds every cold-gas system of section 13.3. Real thrusters deliver less, because the nozzle does not expand to infinity and heat is lost to the walls. Resistojets are simple, use benign propellants and need modest power for millinewton thrust, which suits them to small spacecraft needing tens of metres per second; their specific impulse stays in the chemical range.

---

## 14.3 Gridded ion thrusters

A gridded ion thruster ionises its propellant in a discharge chamber, extracts the positive ions through a set of closely spaced grids held at a large potential difference, and accelerates them to high speed. Goebel and Katz give the full treatment of the discharge, the grids and the cathodes [EP-GOEBEL]; here the two results an engineer uses first are derived.

**Exhaust velocity.** An ion of charge $q$ and mass $M$ that falls through a net potential difference $V$ gains kinetic energy $qV$, so

$$v = \sqrt{\frac{2 q V}{M}}$$

For singly charged xenon (131.29 u) accelerated through 1 kV this gives 38.3 km/s, a specific impulse of 3909 s. Iodine (126.90 u) gives 39.0 km/s and indium (114.82 u) 41.0 km/s at the same voltage. The specific impulse is set by the voltage the designer chooses, and the heavy, easily ionised propellants are chosen because, at a given beam current (a given number of ions per second), a heavier ion carries more momentum and so more thrust per ampere.

**Thrust density.** The grids can extract only so much current. Between two plane grids a distance $d$ apart, space charge limits the current density to the Child–Langmuir value

$$j = \frac{4\varepsilon_0}{9}\sqrt{\frac{2q}{M}}\;\frac{V^{3/2}}{d^2}$$

and multiplying by the momentum per unit charge, $\sqrt{2MV/q}$, gives the maximum thrust per unit grid area,

$$\frac{F}{A} = \frac{8}{9}\,\varepsilon_0 \left(\frac{V}{d}\right)^2$$

independent of the propellant. At 1000 V across 1 mm the limit is 7.87 N/m², or 0.79 mN per square centimetre of grid before allowing for the grid's transparency to ions and the beam's divergence. Ion thrusters are therefore large for their thrust, and small ones have difficulty reaching a high thrust density.

*[Source: `analysis/ch14_ep_sizing.py`]*

The thruster also needs a **neutraliser**, a cathode that emits electrons into the beam at the same rate as ions leave. Without it, the spacecraft would charge negatively until the ions were pulled back (section 14.7).

**Iodine.** Xenon is stored as a gas at high pressure, which needs a pressure vessel and, on a small spacecraft, a large fraction of the volume. Iodine is a solid at room temperature with a density of 4.933 g/cm³ and a melting point of 113.7 °C [RSC-IODINE], so it stores compactly without pressure and is sublimed by heating. Rafalskyi and colleagues reported the in-orbit demonstration of an iodine gridded-ion system on a 12U satellite launched in November 2020, with firings of 80 to 90 minutes that each raised the orbit by 200 to 400 m [RAFALSKYI-2021]. They also report a propellant mass utilisation of about 60 % for iodine against about 40 % for xenon in the same thruster. Iodine is corrosive to some materials and condenses on cold surfaces, so its feed system and the spacecraft's surfaces near the plume need attention. EOSAT-1's thruster is of this kind (section 14.8).

---

## 14.4 Hall-effect thrusters

A Hall-effect thruster accelerates ions in an annular channel without grids. An anode at the back of the channel and a cathode outside it set up an axial electric field; a radial magnetic field across the channel is strong enough to trap the electrons but too weak to deflect the much heavier ions. The trapped electrons drift azimuthally, in the $\mathbf E \times \mathbf B$ direction, around the annulus (the Hall current that gives the thruster its name), and they ionise the propellant as it flows in from the anode. The ions, unaffected by the magnetic field on the scale of the channel, are accelerated out by the axial field. Because the accelerating region is a quasi-neutral plasma, a Hall thruster is not limited by space charge as a gridded thruster is and reaches higher thrust density at specific impulses typically between about 1000 and 3000 s [EP-GOEBEL].

The same electrostatic relation as for a gridded thruster bounds the exhaust velocity. A xenon ion that fell through the whole discharge voltage of 300 V would leave at 21.0 km/s, a specific impulse of 2141 s. Real ions are created at different points along the accelerating region and so fall through less than the full voltage, and the beam diverges, so the delivered specific impulse at a given discharge voltage is lower; the designer raises the voltage to reach higher specific impulse at the cost of thrust per unit power (section 14.1).

The physics scales poorly to very small sizes. The channel must be long enough for ionisation and the magnetic field strong enough to confine electrons, and both requirements fight a small channel's surface-to-volume ratio, which raises wall losses and erosion. Erosion of the channel walls by the ion flux limits their life and is the main subject of their qualification testing.

---

## 14.5 Electrospray and FEEP thrusters

Electrospray thrusters extract ions, or charged droplets, directly from a liquid by a strong electric field at the tip of a sharp emitter. At a sufficiently high field the liquid surface forms a cone whose tip emits charged particles, which the same field accelerates. With an ionic liquid as propellant the thruster is called an electrospray; with a liquid metal, typically indium or caesium, it is a field-emission electric propulsion (FEEP) thruster. The emitters are small, so many are arrayed to reach useful thrust, and the thrust can be controlled finely by the voltage, which suits these thrusters to precise orbit and attitude control as well as to propulsion.

The ENPULSION NANO R3 is a commercial indium FEEP unit. Its datasheet gives 150–350 µN of thrust, a specific impulse of 2500 s at 350 µN, a total impulse of 5300 N s, an input power of 30–50 W and a dry mass below 1.28 kg [ENPULSION-NANO]. Its total impulse corresponds to 0.216 kg of indium at 2500 s.

The specific impulse can be read back as an equivalent accelerating voltage. If every particle were a singly charged indium ion accelerated through one potential, 2500 s would correspond to 358 V. The datasheet does not give the voltage. Any spread of ion energies, any multiply charged ions or clusters and any charged droplets, which carry more mass per unit charge, need more voltage for the same mean exhaust velocity, so 358 V is a lower bound on the operating voltage and the gap between the two is a measure of the beam's mass efficiency.

*[Source: `analysis/ch14_ep_sizing.py`]*

The liquid metal must be kept molten, which in the case of indium (melting point about 157 °C [ASSUMPTION: handbook value]) needs a heater and a warm-up time before the thruster can fire. That fixed heater load is part of why the small unit's total efficiency is low.

### 14.5.1 Comparing the families

Table 14.2 sets the four families side by side on what sets their exhaust velocity, what limits their life and what they ask of the spacecraft. The velocity figures are this chapter's first-principles values; delivered values are lower.

**Table 14.2** — Electric thruster families compared.

| Family | Exhaust velocity set by | First-principles example | Propellant storage | Main life limiter | Asks of the spacecraft |
|---|---|---|---|---|---|
| Resistojet | gas temperature and molar mass | water at 1000 K: 2.0 km/s | liquid or gas, low pressure | heater element | modest power; propellant volume |
| Gridded ion | accelerating voltage and ion mass | xenon at 1 kV: 38.3 km/s | high-pressure gas (xenon) or solid (iodine) | grid erosion | high voltage, neutraliser, large grid area for its thrust |
| Hall effect | discharge voltage and ion mass | xenon at 300 V: at most 21.0 km/s | high-pressure gas | channel-wall erosion | high power for useful thrust, poor scaling to small sizes (section 14.4), neutralising cathode |
| Electrospray / FEEP | extraction voltage and charge-to-mass ratio of the emitted particles | indium, 2500 s: at least 358 V equivalent | liquid metal or ionic liquid, heated | emitter degradation | heater warm-up, neutraliser, fine thrust control |

*[Source: `analysis/ch14_ep_sizing.py`; qualitative columns from [EP-GOEBEL] and the discussion of sections 14.2–14.5]*

---

## 14.6 Low-thrust operations: duty cycles, eclipse and attitude

A low-thrust manoeuvre is planned differently from an impulsive one. The thrust acts over a large fraction of each orbit, for days or weeks, and power, attitude and orbit geometry shape the plan.

**Power and duty cycle.** The thruster draws its power from the array and battery. The energy available for propulsion per orbit is the orbit-average generation less the orbit-average load of everything else, and the thruster's duty cycle is that surplus divided by its input power. A spacecraft that fires only in sunlight avoids cycling the battery for propulsion, at the cost of firing on only the sunlit fraction of each orbit.

**Arcs and their efficiency.** A thruster that fires for part of each orbit flies arcs, and an arc spread over an angle $2\phi$ of orbit changes the semi-major axis fully (with velocity-tracking thrust) but changes the eccentricity vector by only $\sin\phi/\phi$ of an impulse of the same size, and an apsis radius by $(1 + \sin\phi/\phi)/2$. Chapter 9 (§9.3) derives the law and verifies it by integration; for EOSAT-1's 20-minute arcs of 76°, the factors are 0.928 and 0.964.

**Attitude.** For a change of semi-major axis, the thrust should point along the velocity vector (or against it) throughout. The spacecraft's attitude during thrusting must then be compatible with its array's Sun pointing, its thermal design and its payload. Many small spacecraft cannot hold an along-track attitude and track the Sun at the same time, which adds a further constraint on when thrust can be applied.

**Firing in sunlight only.** The power budget can be checked arc by arc. EOSAT-1's simulator-verified figures (end-of-life orbit-average generation 45.1 W at the worst β angle against a 28.8 W nominal load, `sim/tools/power_budget.py`) imply, at the worst-case eclipse fraction of 0.372, a mean generation of 71.8 W while in sunlight. A 45 W thruster firing in sunlight on top of the nominal load would draw 1.98 W more than the array supplies, so the battery would discharge slowly even in daylight and would still have to carry the eclipse load. Energy per orbit is the binding constraint: with 16.3 W of orbit-average surplus the thruster can fire for 36.2 % of each orbit, which is 58 % of the sunlit arc. A plan that fires for the first part of each sunlit arc and leaves the rest for charging meets the energy balance without using the battery for propulsion, and the 45 % state-of-charge floor that guards EOSAT-1's own arcs (`prop.yaml`) would be the natural guard. EOSAT-1's 60 W iodine thruster is a larger load than this 45 W unit, and section 14.8.5 works its balance on the simulator's manoeuvre profile.

*[Source: `analysis/ch14_ep_sizing.py`]*

**Spirals between circular orbits.** A low, continuous tangential thrust changes the semi-major axis slowly enough that the orbit stays nearly circular. For a near-circular orbit the Gauss equation for the semi-major axis under a tangential acceleration $f$ gives

$$\frac{da}{dt} = \frac{2 a^{3/2}}{\sqrt{\mu}}\, f$$

and since the circular speed is $v_c = \sqrt{\mu/a}$, $dv_c/dt = -f$. Integrating, the velocity change needed to spiral between two circular orbits is just the difference of their circular speeds,

$$\Delta v_{spiral} = \left| v_{c,2} - v_{c,1} \right|$$

which is Edelbaum's result for the coplanar case (Chapter 9 gives the general form with a plane change [EDELBAUM-1961, further reading]). It is larger than the impulsive Hohmann Δv between the same orbits, because the spiral cannot concentrate its thrust at the apsides. The result is also counter-intuitive in one respect: a spacecraft spiralling down by thrusting against its velocity speeds up, by exactly the velocity change it applies.

*[Source: `analysis/ch14_ep_sizing.py`]*

**Worked example 14.1 — Numerical check of the spiral result.**

*Inputs.* Circular orbit of radius $R_E$ + 513 km; constant retrograde tangential acceleration $1 \times 10^{-4}$ m/s² for 10 days [ASSUMPTION: 1.5 times the acceleration of EOSAT-1's iodine thruster and 3.5 times a NANO R3's on EOSAT-1, chosen so that the change is large enough to measure]; two-body gravity.

*Method.* Integrate the Cartesian equations of motion with an eighth-order Runge–Kutta integrator (DOP853, relative tolerance $10^{-11}$), then compute the circular speed of the final orbit from its energy and compare its change with the applied velocity change $f\,t$.

*Result.* Applied velocity change 86.400 m/s; change in circular speed 86.39999663 m/s; relative difference $-3.9 \times 10^{-8}$. The semi-major axis falls by 153.9 km.

*Sanity check.* The agreement to eight significant figures confirms the analytic result, and the sign is right: the circular speed rises as the orbit lowers.

*[Source: `analysis/ch14_ep_sizing.py`]*

---

## 14.7 Integration: plume, contamination, EMC and charging

Electric propulsion brings integration issues that a monopropellant does not. Section 14.8.4 applies them to EOSAT-1.

**Neutralisation and charging.** An ion beam carries positive charge away from the spacecraft. The NANO R3 at 350 µN and 2500 s expels $1.43 \times 10^{-8}$ kg/s of indium; if every particle is a singly charged ion, the beam current is 12.0 mA. Without a neutraliser emitting an equal electron current, a spacecraft with a capacitance of about 100 pF to the surrounding plasma would charge at $1.2 \times 10^8$ V/s, which is to say at once, until the returning ions stopped the thrust (Problem 14.5). The neutraliser is therefore a single point of failure for the thruster, and its failure mode must be in the FMECA (D4, *Product Assurance and Reliability*).

**Plume impingement and contamination.** The beam diverges, and ions and neutral particles from the edge of the plume strike nearby surfaces. They erode coatings and cover glasses, deposit metal (indium, iodine) on optics and solar cells, and push on what they hit, producing a disturbance force and torque. The thruster must be placed so that the arrays, the star tracker and the payload aperture are outside the plume's main cone, which on a 6U with deployed wings is a significant layout constraint.

**Electromagnetic compatibility.** High-voltage power processing and a plasma near the spacecraft produce conducted and radiated emissions. The thruster and its electronics must be tested against the spacecraft's EMC requirements, particularly near the receivers of the communication system (S8, *Spacecraft Communications*) and the GNSS receiver.

**Propellant storage.** Xenon needs a high-pressure tank, which brings the pressure-vessel requirements of Chapter 16; iodine and indium are stored as solids and need heaters, and iodine's corrosiveness and condensation need material and layout care.

**Thermal and power.** A unit that dissipates most of its input as heat, for weeks at a time, is a large thermal load on a 6U. The NANO R3 at 45 W puts 4.3 W into its jet and 40.7 W into the spacecraft, more than the 28.8 W of EOSAT-1's whole nominal load, and its power is nearly three times the orbit-average surplus. S2 and S3 must model the propulsion case explicitly, with the thruster's heat path to a radiator as much a design item as its power.

**Life.** Electric thrusters wear while they fire. Ion bombardment erodes the grids of a gridded thruster and the channel walls of a Hall thruster, and emitter tips degrade in electrospray and FEEP units. Their qualified life is therefore stated in hours of firing, in total impulse and, for a thruster that is switched on and off, in start cycles, and a mission's use must sit inside each with margin. EOSAT-1's budget uses 283 hours of its iodine thruster's roughly 1500 and 848 starts against 109 in the published ground qualification (section 14.8.7); with the NANO R3 it would use about 630 hours (Table 14.4).

**Test.** Electric thrusters need high-vacuum facilities for performance and life tests, because background gas changes the discharge and the thrust measurement. Direct thrust measurement at micronewton levels needs specialised thrust balances. These facilities set the verification approach (Chapter 16).

---

## 14.8 EOSAT-1's iodine ion thruster

### 14.8.1 The unit and why it was chosen

EOSAT-1's thruster is defined as a class, "NPT30-I2-class iodine gridded-ion thruster", anchored on one real unit: the ThrustMe NPT30-I2-1U. Its brochure gives a thrust of 0.3–1.1 mN, a specific impulse of up to 2400 s, a total impulse of up to 5500 N s, a total power of 35–65 W at 12–28 V, a wet mass of 1.2 kg and an envelope of 96 × 96 × 113 mm [THRUSTME-NPT30]; the satsearch listing of the same unit adds an operating range of −40 to +50 °C, more than 20 krad of radiation tolerance and I2C and CAN interfaces [SATSEARCH-NPT30]. Neither source publishes the unit's command set or its CAN framing. Those come in the maker's interface control document, under the maker's terms, and S7's propulsion software is written against that document. Rafalskyi and colleagues describe the flight unit in detail [RAFALSKYI-2021]: an inductively coupled RF discharge, grids with a net accelerating voltage of 800 to 1300 V, two thermionic filament neutralisers rated at 3600 hours each, a nominal point of 0.8 mN at 55 W, a thrust-locked mode (N1) at 0.8 mN with a 60 W ceiling and a reduced mode at 0.35 mN and 50 W, a typical iodine flow of 0.07 mg/s, and 5500 N s corresponding to about 1500 hours of firing. The unit was qualified on the ground for 120 hours over 109 on–off cycles. EOSAT-1 uses the N1 mode throughout (`prop.yaml` thrust_n, firing_power_w).

The unit was chosen when the screening of Chapter 13 (§13.7) found that the former liquid module, its propellant and its tank would be controlled goods if built in Canada. An iodine thruster stores a solid, needs no propellant management device and uses no listed propellant, so the three entries that caught the liquid module do not describe it. Its own status is a separate matter, and it is not confirmed. Registration under the Controlled Goods Program depends on which sub-entries of Export Control List item 5504 the domestic schedule keeps; an export permit depends on the Guide entries 1-9.A.4 to 1-9.A.11 to which that item points; and a French-built unit has an export side under European Union rules that the seller handles `[ASSUMPTION: to be confirmed against the documents named in Chapter 13, §13.7]`. The design note set the unit against a threshold of the United States Munitions List [EOSAT1-IODINE, §2.2]. That is a test for US-origin items, and this book does not rest the Canadian position on it. The notice at the front of the book applies to this paragraph.

### 14.8.2 Operating point, specific impulse and efficiency

The design specific impulse comes from the paper's operating point: $I_{sp} = F/(\dot m\, g_0) = 0.80 \times 10^{-3}/(0.07 \times 10^{-6} \times 9.80665) = 1165$ s, half the brochure's "up to 2400 s". The difference is the propellant that leaves without being accelerated.

**Worked example 14.2 — Where the 60 W goes.**

*Inputs.* $F$ = 0.80 mN, $I_{sp}$ = 1165 s, $P$ = 60 W (`prop.yaml`); grid voltage 1100 V [ASSUMPTION in `prop.yaml`: middle of the published 800–1300 V]; singly charged iodine ions, 126.90 u; ion exhaust speed about 40 km/s [RAFALSKYI-2021].

*Method.* Jet power $\tfrac12 F v_e$ at the design exhaust velocity; ion speed $\sqrt{2qV/M}$; the beam current that would carry all the thrust, $I_b = F q / (M v_{ion})$, its power $I_b V$, and the ion mass flow $I_b M/q$ against the total flow.

*Result.* The effective exhaust velocity is 11 425 m/s and the jet power 4.57 W, a total efficiency of 7.6 % and 13.3 mN/kW. An I⁺ ion falling through 1100 V leaves at 40.9 km/s (4170 s), close to the paper's 40 km/s. Carrying 0.80 mN at that speed needs a beam of 14.9 mA, whose power is 16.4 W, 27 % of the input; the paper's 40 km/s gives 16.0 W. The ion mass flow is then 0.020 mg/s, so 28 % of the 0.07 mg/s leaves as ions and 72 % as neutral vapour that contributes almost no thrust. The remaining 44 W heats the discharge, the RF generator, the power unit and the neutraliser filaments.

*Sanity check.* The ratio of effective to ion exhaust velocity, $11.4/40.9 = 0.28$, equals the mass utilisation, as it must if neutrals add no momentum. At the 60 % utilisation the paper reports for the unit's best point, the effective exhaust velocity would be $0.6 \times 40 = 24$ km/s, about 2450 s, the brochure's figure. The design value therefore assumes the thruster runs well below its best utilisation, which is conservative for propellant, and the simulator's `beam_current_ma` of 12 mA [ASSUMPTION] sits between the two cases once divergence (10–15° [RAFALSKYI-2021]) and doubly charged ions are allowed for.

*[Source: `analysis/ch14_ep_sizing.py`, block E8]*

The neutraliser must emit an electron current equal to the beam's, about 15 mA. Without it the spacecraft charges negatively at the rate of Problem 14.5 and the beam stalls; with two filaments, the failure of one is a reconfiguration (`PROP_NEUT_SELECT`) and the failure of both ends propulsion, disposal included (Chapter 15, §15.5).

### 14.8.3 Iodine storage, sublimation and the reservoir

EOSAT-1 carries 0.378 kg of iodine, the paper's typical flow over the rated 1500 hours ($0.07 \times 10^{-6} \times 5.4 \times 10^6$ s), held solid in a porous ceramic matrix inside the unit [RAFALSKYI-2021]. Its volume at 4.933 g/cm³ is 77 cm³ before porosity. The unit's dry mass, $1.2 - 0.378 = 0.82$ kg, is an estimate, because the maker publishes neither figure [EOSAT1-IODINE, §3.3]. The propellant reaches the discharge as vapour: the reservoir is heated to 80–100 °C, where iodine's saturation pressure of 2–6 kPa drives the flow through an orifice, and when the heater is off the vapour cools and deposits in the orifice, which closes the flow path without a valve [RAFALSKYI-2021].

`prop.yaml` models the vapour pressure with a two-point Clausius–Clapeyron fit, $\ln(P/\mathrm{kPa}) = 21.576 - 7383/T$, through 0.0413 kPa at 25 °C and 12.07 kPa at the 113.7 °C triple point. Table 14.3 evaluates it.

**Table 14.3** — Iodine vapour pressure from the `prop.yaml` fit.

| Reservoir temperature (°C) | 20 | 50 | 80 | 90 | 100 | 110 | 113.7 |
|---|---|---|---|---|---|---|---|
| Vapour pressure (kPa) | 0.027 | 0.28 | 1.95 | 3.47 | 5.99 | 10.0 | 12.07 |

*[Source: `analysis/ch14_ep_sizing.py`, E8; anchors as stated in `prop.yaml`]*

The fit reproduces the paper's 2–6 kPa over 80–100 °C. The arm interlock uses 80 °C (about 2 kPa, enough flow for N1) and the over-temperature limit 110 °C, below the melting point, so that the iodine never liquefies in the matrix (Chapter 9, Table 9.5). The vapour pressure doubles about every 10 K near the operating point, so reservoir temperature is the throttle of the thruster.

**Worked example 14.3 — Reservoir warm-up.**

*Inputs.* Reservoir node: 0.378 kg of iodine at about 145 J/(kg K) plus matrix, tank and heater block, $C$ = 200 J/K, linked to the module at $G$ = 0.057 W/K [ASSUMPTION: design note §7, the values the simulator's thermal network carries]; heater 20 W (`prop.yaml` reservoir_heater_w); start at 15 °C; target 80 °C.

*Method.* The single-node model of Chapter 13 (§13.4.3), $t^* = -\tau \ln(1 - (T^* - T_m)G/P)$, $\tau = C/G$.

*Result.* $\tau$ = 3509 s, and $t^* = -3509 \ln(1 - 65 \times 0.057/20) = 719$ s, 12.0 minutes, inside the paper's 10 minutes of cold-start heating and 10 to 20 minutes from switch-on to thrust. The simulator, whose network adds the module's own heating and losses, measures 800 s from 15 °C to 80 °C. From a −5 °C module the lumped model gives 973 s. Holding 90 °C against a 20 °C module costs $0.057 \times 70 = 4.0$ W, so the reservoir heater hands over to an 85/95 °C thermostat once it reaches 80 °C; left on, its 20 W would drive the node towards 366 °C and through the 110 °C limit within the arc.

*Sanity check.* $C$ is dominated by the matrix and housing: the iodine alone is $0.378 \times 145 = 55$ J/K. During firing the discharge back-heats the reservoir (the simulator puts 5 % of the firing power, 3.0 W, into it), and the simulator's reservoir runs at 90.7 to 96.2 °C through an arc.

*[Source: `analysis/ch14_ep_sizing.py`, E8; `analysis/ch14_problems.py`; simulator values from the design note §11.1]*

A hot reservoir without a discharge loses iodine through the open orifice until it cools. The simulator models that loss as the nominal flow scaled by the vapour pressure and measures 114.6 mg per arc as the reservoir cools, plus 13.7 mg at each start, against 84 mg used for thrust in a 20-minute arc (design note §11.1). Chapter 10 books those losses; the procedures switch the reservoir heater off at the end of every arc to limit them. The real unit should lose less, because its orifice blocks as the vapour deposits [RAFALSKYI-2021], so the simulator's figure is a conservative bound.

### 14.8.4 Plume, contamination, EMC and the neutraliser

The beam leaves along +X from the −X face with a divergence of 10–15° [RAFALSKYI-2021]. A wing panel turned edge-on by the array drive reaches about 55 mm beyond the −X face; there a 15° cone from a grid of about 15 mm radius [ASSUMPTION] has a radius of about 30 mm, against wing inner edges 113 mm from the axis, so the main beam does not strike the wings [EOSAT1-IODINE, §8.1]. Charge-exchange ions and neutral iodine still reach the wings and the −X radiator. Iodine condenses on cold surfaces and attacks silver solar-cell interconnects and bare aluminium, so no cold optical surface may see the exit plane; the −Z imager aperture is 90° away and shadowed by the body. About 12 mg of iodine leaves as neutral vapour at each start [RAFALSKYI-2021]. The RF discharge at a few megahertz and the kilovolt grids are new emitters on the spacecraft, and S8, *Spacecraft Communications*, must check the S-band and UHF receivers against the unit's emission data before the books claim compatibility. The neutraliser is a single point of failure only if both filaments fail; D4, *Product Assurance and Reliability*, carries the FMECA rows.

### 14.8.5 Power during a firing arc

**Worked example 14.4 — Power per arc and the orbit-average balance.**

*Inputs.* Per arc: reservoir warm-up 20 W for 12 min; ignition (neutraliser filament, RF start, grid high voltage) 35 W for 60 s; firing 60 W for 20 min; power-unit housekeeping 2 W while the line is on, 45 min; attitude hold during firing 3 W above NOMINAL (`prop.yaml`; design note §6 [ASSUMPTION for the 3 W and 45 min]). Spacecraft: manoeuvre-profile load without propulsion 22.8 W, end-of-life orbit-average generation at worst β 45.1 W, eclipse fraction 0.356, battery 100 W h, margin rule generation/load ≥ 1.10 (`sim/tools/power_budget.py`, `eps.yaml`); period 5669 s.

*Method.* Energy per arc; orbit-average propulsion load at one arc per orbit; ratio to generation; the longest arc that keeps the ratio at 1.10; the battery's share while firing in sunlight.

*Result.* Per arc: 4.0 + 0.58 + 20.0 + 1.5 + 1.0 = 27.1 W h. At one arc per orbit that is an orbit-average load of $27.1/1.575 = 17.2$ W, a total of 40.0 W against 45.1 W, a ratio of 1.13. The longest arc at the 1.10 limit is 21.5 minutes. In sunlight the array delivers $45.1/0.644 = 70.0$ W while the firing load is $22.8 + 60 + 2 + 3 = 87.8$ W, so the battery supplies 17.8 W for 20 minutes (5.9 W h), and the eclipse then takes 12.8 W h; the worst depth of discharge per orbit is about 19 %. The same arc in eclipse would draw 29 W h from the battery, which is why `allow_eclipse_burn` stays false.

*Sanity check.* The simulator's power-budget tool, with the arc profile added, gives 45.1 W of generation against 39.2 W of load, a ratio of 1.15, and a minimum state of charge of 84.3 % (design note §11.1): close to the hand calculation, which rounds the warm-up and housekeeping up. Warm-up, ignition and arc together take 33 to 34 minutes, inside the 61-minute sunlit arc at worst β.

*[Source: `analysis/ch14_ep_sizing.py`, E8]*

The power budget is what sets the arc length, and with it the arc efficiency of Chapter 9 and the cycle count of section 14.8.7. The `prop` power line now carries up to 82 W (heater and firing together) and trips at 4.0 A, against 14 W for the former module; S3, *Spacecraft Power Systems*, and D4 carry the harness and power-distribution consequences, including the finding that the line needs three paralleled 24 AWG pairs.

**Design-review finding S5-DR-20. The thruster's published supply range ends at 28 V, and the bus that feeds it runs from 24.0 to 33.6 V.**

*Observation.* The brochure of the anchor unit gives its total power as 35–65 W "at 12–28 V" [THRUSTME-NPT30]. EOSAT-1's `prop` line is a switched feed from the battery bus, and the configuration defines no converter on it. The bus is an eight-cell lithium-ion pack: 24.0 V empty, 28.8 V nominal, 33.6 V full (`eps.yaml`).

*Analysis.* The configuration models the pack's open-circuit voltage as a straight line from 24.0 V at 0 % state of charge to 33.6 V at 100 % (`eps.yaml`), so the bus passes 28.0 V at $(28.0 - 24.0)/9.6$ = 41.7 % state of charge. The arm interlock refuses to arm below 45 % (`prop.yaml`), where the open-circuit voltage is $24.0 + 0.45 \times 9.6$ = 28.3 V, and the line is shed when the bus falls to 26.1 V (`simulation.yaml`). The battery's 0.05 Ω internal resistance moves these figures by a few hundredths of a volt at the currents of Worked example 14.4. Every state in which the thruster may be armed therefore has the bus above the top of the published range, by up to 5.6 V at full charge.

*Consequence.* As configured, the unit is operated outside its published supply range for the whole of every arc. Whether that damages it, trips an input protection or is harmless depends on the unit's absolute maximum input voltage, which the brochure does not give. The 2021 brochure is the only open source; the current datasheet is supplied on request.

*Options.* (a) Obtain the current datasheet or interface control document and confirm the operating and absolute maximum input voltages; a wider range closes the finding without a design change. (b) Fit a step-down converter in the `prop` line that holds the unit inside 12–28 V, at the cost of conversion loss that S2 and S3 must carry and of one more unit in the inhibit chain of Chapter 16. (c) Choose a thruster whose input range covers 33.6 V. (d) Change the battery to a lower voltage class, which reopens the power design of S3. *Owner:* S3, *Spacecraft Power Systems*, with S5. The configuration is unchanged; section 14.10 treats the supply class with the other interfaces a purchased thruster brings with it.

### 14.8.6 Heat: the module temperature

Of the 60 W input, about 16 W leaves in the beam and 3 W back-heats the reservoir, so about 41 W stays in the module during an arc. The former thermal network linked the propulsion module to the structure at 0.4 W/K and to the −X panel at 0.3 W/K; at that conductance a 20-minute arc took the simulated module to 56.8 °C, past the unit's +50 °C operating limit. A doubler from the thruster flange to the −X panel raises that link to 1.0 W/K, and the simulator then measures a peak of 50.6 °C in one arc (design note §11.1).

**Design-review finding S5-DR-18. The propulsion module reaches 50.6 °C in a 20-minute arc, at the unit's +50 °C operating limit.**

*Observation.* With the 1.0 W/K doubler, the simulator's module peaks at 50.6 °C [EOSAT1-IODINE, §11.1]; the satsearch listing gives an operating range of −40 to +50 °C [SATSEARCH-NPT30].

*Analysis.* About 41 W of the firing power stays in the module (Worked example 14.2); the temperature rise in one arc scales with that heat and the arc length, so the margin is zero before any uncertainty is added.

*Consequence.* In the hot season a nominal arc reaches the limit; any error in the network's conductances or in the unit's dissipation puts it over.

*Options.* (a) Shorten arcs to 18 minutes in the hot season, which lowers the peak roughly in proportion to the firing heat and raises the cycle count to 942. (b) Add a second conductive path from the unit to the structure. (c) Set a module red limit at 50 °C with an on-board abort, which protects the unit at the cost of aborted arcs. *Owner:* S2, *Spacecraft Thermal Control*, with S5; the S2 network values come from the design note.

### 14.8.7 Life: hours, impulse and starts

Chapter 10 booked EOSAT-1's mission against the ratings: 814 N s of 5500 N s, 283 h of about 1500 h, 283 h of each neutraliser filament's 3600 h, and 848 starts. The first three close with large margins; the starts do not, since the published qualification covered 109. Longer arcs reduce the count: at 21.5 minutes, the power limit, the mission needs 789 starts, and at 24 minutes, with the payload's standby load shed during campaigns, about 707. Chapter 16 (§16.3.2) turns the gap into a verification requirement, a cycle-life test to 1272 starts, and records it as finding S5-DR-16. Grid erosion sets the 1500-hour rating, and flakes from eroded grids can short them; the simulator models a grid short cleared by a restart, and Chapter 16 lists the failure among those the FDIR must handle.

### 14.8.8 Packaging

The unit is 113 mm long along its thrust axis in the brochure (106 mm in the paper's drawing) and EOSAT-1's bus is 100 mm deep in X, so the thruster protrudes from the −X face, as the former module did. It must sit in the dispenser's extra volume or the X envelope needs a waiver; V2, *Launch Interfaces and Procurement*, Chapter 4, owns the finding.

---

## 14.9 Comparison: EOSAT-1 with an FEEP thruster

Electric propulsion is a family, and the choice within it is a trade. This section asks what EOSAT-1 would look like with an indium FEEP unit, the ENPULSION NANO R3 [ENPULSION-NANO], in place of a 1.15 kg propulsion module, with the impulsive Δv budget and the power budget the simulator verifies. It changes nothing in the EOSAT-1 configuration.

**Worked example 14.5 — EOSAT-1 with a NANO R3.**

*Inputs.* NANO R3: 350 µN, 2500 s, 45 W [ASSUMPTION: within the datasheet's 30–50 W], dry mass 1.28 kg (datasheet upper bound), indium for 5300 N s, 0.216 kg [ENPULSION-NANO]. Spacecraft dry mass 12.0 − 1.15 + 1.28 = 12.13 kg. Δv lines from Chapter 10: total requirement 64.14 m/s, disposal 34.32 m/s, drag make-up 7.56 m/s per year at design density. Power: end-of-life orbit-average generation 45.1 W at the worst β angle against a 28.8 W nominal load, as verified by the simulator's `sim/tools/power_budget.py` (`tools/TOOL_MAP.md` §0), a surplus of 16.3 W; orbital period 5669 s.

*Method.* Propellant by the rocket equation, impulse $I = m_p v_e$, firing time $I/F$, energy $P\,t$. Duty cycle from the power surplus, $16.3/45$ = 36.2 %, so that propulsion uses only the energy left after the nominal load [ASSUMPTION: battery charge efficiency and payload campaigns ignored]. Calendar time is firing time divided by duty.

*Result.* Table 14.4.

**Table 14.4** — EOSAT-1 with an ENPULSION NANO R3 in place of its propulsion module (impulsive budget lines).

| Manoeuvre | Δv (m/s) | Indium (g) | Impulse (N s) | Firing time (days) | Energy (kWh) | Calendar time at 36 % duty (days) |
|---|---|---|---|---|---|---|
| Whole budget | 64.14 | 32.3 | 791 | 26.2 | 28.2 | 72.2 |
| Disposal, impulsive-equivalent | 34.32 | 17.3 | 423 | 14.0 | 15.1 | 38.7 |
| Drag make-up, one year | 7.56 | 3.8 | 93 | 3.1 | 3.3 | 8.5 |
| Collision avoidance | 0.0294 | – | 0.36 | 0.012 (17.3 min) | 0.013 | – |

*[Source: `analysis/ch14_ep_sizing.py`]*

The spacecraft's acceleration is $2.83 \times 10^{-5}$ m/s².

*Sanity check.* The whole budget uses 15 % of the unit's rated impulse (791 of 5300 N s), consistent with the trade of Table 13.4. The firing time is the impulse divided by the thrust, 791/350 × 10⁻⁶ = 2.26 × 10⁶ s.

Set beside the iodine thruster, the FEEP unit differs in three ways.

First, both carry several times the impulse the mission needs, so neither is limited by propellant: the NANO R3 has six times the need, and the iodine load is 3.8 times the need on the rocket-equation model and 1.9 times at the simulator's loss rate (Chapter 10).

Second, the iodine thruster is faster and hungrier. At 0.80 mN it delivers 2.3 times the NANO R3's thrust for 60 W against 45 W, so the disposal's impulsive-equivalent 34.32 m/s takes 6.1 days of firing against 14.0; but 60 W cannot be carried continuously, and EOSAT-1 flies it as 20-minute arcs, one per orbit (section 14.8.5), which turns the 35.60 m/s of arc-flown disposal into 30 days of operations. The NANO R3 at a 36 % duty cycle would need 38.7 days for 34.32 m/s.

Third, the disposal geometry is a choice. A low-thrust system that fires continuously spirals down a nearly circular orbit, so its natural target is a circular orbit with the same residual lifetime as the 513 × 390 km ellipse of Chapter 15. With the configuration's lifetime method (Chapter 5) that circular orbit is at 442.8 km with the mean density scaling and 442.7 km with the solar-minimum scaling, and the spiral to it costs 39.1 m/s by Edelbaum's result, 14 % more than the 34.32 m/s impulsive perigee lowering. EOSAT-1's arcs, centred on the apogee, keep the perigee-lowering strategy and pay 3.6 % for arc length instead (Chapter 9, §9.3.2); spiralling to a circular 390 km orbit would cost 68.8 m/s.

*[Source: `analysis/ch14_ep_sizing.py`]*

**Collision avoidance with an electric thruster.** The 29.4 mm/s avoidance manoeuvre of Chapter 11 takes 17.3 minutes of thrust and 13 Wh at 350 µN, during which the spacecraft travels 66° around its orbit; EOSAT-1's iodine thruster takes 7.6 minutes and 29°. Either is too long to treat as an impulse for a radial-effect manoeuvre half an orbit ahead (Chapter 11, Problem 11.7), and short enough for an along-track manoeuvre one orbit or more ahead. The warm-up, about 13 minutes for the iodine reservoir and a datasheet item for the molten indium, becomes part of the commitment-point chain of Chapter 11, as the catalyst-bed preheat was for the former monopropellant.

**What decided EOSAT-1's choice.** Both units store a solid, so neither is described by the entries that caught the liquid module, and the controlled-goods and export status of both is equally unconfirmed (Chapter 13, §13.7). The iodine unit has a real 1U product with a published in-orbit demonstration at the operating point EOSAT-1 uses, higher thrust for short-notice collision avoidance, and two neutralisers; the NANO R3 has a lower power draw and finer thrust control. The author's design note chose the iodine class [EOSAT1-IODINE]. A mission with a tighter power budget, or one that needed fine thrust control for formation flying, would weigh the two the other way.

## 14.10 Propulsion units as purchased items: interface classes

A thruster is chosen on thrust, specific impulse and total impulse, and it is integrated on properties that the performance tables of this chapter and of Chapter 13 leave out: the supply it expects, the data interface it is commanded through, and the hazard it presents on the launcher. Each falls into a small number of classes, and a unit of a different class is a different integration job even when its Δv is the same.

**Supply class.** Public product sheets for CubeSat propulsion fall into groups by supply. Low-power units take regulated 5 V for their electronics and 12 V for valves or heaters, at a few watts to about 12 W. Electric thrusters of the 1U class take an unregulated input of 12 V or 12 to 28 V at 30 to 65 W. Larger electric units take 28 V at about 60 to 120 W. The grouping is this book's reading of the sheets in Table 14.5; no standard defines it. The class has to be set against the spacecraft's bus: a 12 to 28 V unit suits a bus of four to six lithium-ion cells in series and is out of range on EOSAT-1's eight-cell bus (finding S5-DR-20), and a 12 V unit on any battery bus needs a converter rated for the firing power.

**Data interface.** The sheets name I2C, CAN, RS-422 or RS-485, and in one case two discrete lines. The name of the bus settles the electrical layer only. Among the units in Table 14.5 a public command set was found only for the unit commanded by discrete lines. For the others it comes in an interface control document that the maker supplies on request or under a non-disclosure agreement, where the maker's pages say anything at all, and no open driver was found. The consequence for a project is schedule: the propulsion software cannot be written, and the simulator's thruster model cannot be checked against the real unit, until that document is in hand. S6, *Onboard Computers and FPGAs*, Chapter 6, treats the buses, and S7 the software.

**Launch-hazard class.** Units whose propellant is a solid or water at launch, with no pressurised tank, present the launch provider with a materials and inhibit question. Units with a pressurised tank add a pressure-system work package: classification, proof and leak tests, and the range-safety documents of Chapter 16. The class is visible on the product sheet in the propellant and storage pressure lines.

**Table 14.5** — Interface classes of CubeSat propulsion units, with examples from public product sheets. Values are those the makers publish; a blank means the sheet does not say.

| Supply class | Example (propellant) | Supply and power | Data interface | Hazard class at launch | Public command set |
|---|---|---|---|---|---|
| 5 V with 12 V | GomSpace NanoProp CGP3 (butane) | 5 V and 12 V; under 2 W average | CAN, I2C | pressurised, 2 to 5 bar operating | none found |
| 5 V with 12 V | Dawn Aerospace CubeDrive (nitrous oxide and propylene) | 5.0 to 5.2 V and 12 V unregulated | CAN | pressurised, self-pressurising propellants | none found |
| 5 V with 12 V | AAC Hyperion PM200 (nitrous oxide and propene) | 5 V and 12 V; under 12 W firing | I2C or RS-422/RS-485 | pressurised, 45 bar nominal oxidiser | none found |
| – | Aurora ARM-C (water) | 5 W average, 12 W peak; voltage not printed | two discrete lines (preheat, burn) | unpressurised | yes (discrete lines) |
| 12 to 28 V | ThrustMe NPT30-I2 (iodine) | 12 to 28 V; 35 to 65 W | I2C and CAN | unpressurised solid | none found |
| 12 V | ENPULSION NANO R3 (indium), 2026 sheet | 12 V; 30 to 50 W | RS-422/RS-485 | unpressurised solid | none found |
| 28 V | ENPULSION MICRO R3 (indium) | 28 V; 64 to 120 W | RS-422/RS-485 | unpressurised solid | none found |
| 28 V | Busek BIT-3 (iodine) | 28 V; 56 to 75 W | RS-485 | unpressurised solid | none found |

*[Source: makers' product sheets as read for the series in December 2026: [GOMSPACE-NANOPROP], [DAWN-CUBEDRIVE], [AAC-PM200], [AURORA-ARMC], [THRUSTME-NPT30], [ENPULSION-NANO], [ENPULSION-MICRO], [BUSEK-BIT3]; the last column records that no public command set was found, which is not a statement by the maker. The 2024 NANO R3 sheet offered 12 V or 28 V; the 2026 sheet lists 12 V, and the current option is to be confirmed with the maker.]*

**Reading EOSAT-1 with the table.** EOSAT-1's thruster is in the 12 to 28 V class on a 24.0 to 33.6 V bus, which is finding S5-DR-20. Its data interface is I2C and CAN, on a spacecraft whose platform bus is CAN (S6, Chapter 6), with a command set that the book cannot print because the maker has not published it. Its hazard class is the mildest, which Chapter 16 shows in the size of the safety package. The FEEP unit of section 14.9 would change the first two: it takes 12 V, so it needs a converter from any battery bus, and it is commanded over RS-422 or RS-485, a point-to-point link that EOSAT-1 has so far only to its payload. A comparison that stops at Table 14.4 misses both. The controlled-goods and export questions of Chapter 13 (§13.7) are a further property of a purchased unit, separate from these.

---

## Verification note

The power relation is verified dimensionally and against the 75 mN/kW figure of the survey, which it reproduces for realistic efficiencies. The electrostatic exhaust velocities and the Child–Langmuir thrust density are checked by dimensional analysis and by the identity that the latter is independent of ion mass. The electrothermal table reproduces Chapter 12's assumed water-resistojet specific impulse. Edelbaum's coplanar result is verified by numerical integration to eight significant figures. EOSAT-1's iodine figures are checked by independent routes: the design specific impulse against the ion speed and mass utilisation (Worked example 14.2), the lumped reservoir model against the simulator's network (Worked example 14.3), and the hand power balance against `sim/tools/power_budget.py` (Worked example 14.4). What analysis cannot verify (thrust, specific impulse and power at the operating point, warm-up time, start-up loss, thrust-vector accuracy, cycle life) a flight programme verifies by test of the unit in a vacuum facility with a calibrated thrust balance (Chapter 16). The FEEP comparison rests on datasheet values and on a duty-cycle assumption that ignores charge efficiency and payload campaigns.

## Summary

An electric thruster's input power is $F v_e/(2\eta)$, so thrust per unit power falls as specific impulse rises; small units reach about 8 to 13 mN/kW and larger ones up to about 75 mN/kW. For a fixed mission time and power-system specific mass $\alpha$, the best exhaust velocity is $\sqrt{2\eta t/\alpha}$. Resistojets heat a gas and stay in the chemical range of specific impulse; gridded ion thrusters accelerate ions through a voltage, reaching about 39 km/s for xenon or iodine at 1 kV, with a space-charge thrust limit of $(8/9)\varepsilon_0 (V/d)^2$ per unit grid area; Hall thrusters avoid the space-charge limit with a quasi-neutral plasma; electrospray and FEEP thrusters emit ions from a liquid and give fine control at micronewton thrust. A low-thrust spiral between circular orbits costs the difference of the circular speeds. EOSAT-1 flies an NPT30-I2-class iodine gridded-ion thruster at 0.80 mN and 60 W: its design specific impulse of 1165 s implies that 28 % of the iodine leaves as 41 km/s ions, its total efficiency is 7.6 %, its reservoir needs about 13 minutes at 20 W to reach 80 °C and about 2 kPa of iodine vapour, and one 20-minute arc per orbit costs 27 W h and keeps the power ratio at 1.13 to 1.15. Three items remain open: the module reaches 50.6 °C against a +50 °C limit (S5-DR-18), the mission's 848 starts exceed the published qualification (S5-DR-16, Chapter 16), and the unit's published 12–28 V supply range lies below the 28.3 to 33.6 V the bus holds whenever the thruster may be armed (S5-DR-20). A purchased thruster brings a supply class, a data interface with a command set that is rarely public, and a launch-hazard class, and each has to be matched to the spacecraft. An indium FEEP unit would carry the same mission at lower power and thrust, with a disposal spiral of 39.1 m/s over about 44 days.

## Problems

**14.1** *Power for a given thrust.* What input power does a thruster need to produce 1 mN at 1500 s with a total efficiency of 0.4?

**14.2** *Optimum specific impulse.* For a 90-day manoeuvre with $\alpha$ = 0.05 kg/W and $\eta$ = 0.5, find the exhaust velocity and specific impulse that minimise the sum of propellant and power-system mass.

**14.3** *Iodine against xenon.* Compare the storage volumes of 0.200 kg of propellant as solid iodine (4.933 g/cm³ [RSC-IODINE]) and as xenon stored at 1.6 g/cm³ [ASSUMPTION: typical supercritical storage density]. What does the xenon volume not include?

**14.4** *FEEP disposal in daylight only.* EOSAT-1 with a NANO R3 needs 14.0 days of thrust for the impulsive-equivalent disposal. If it can fire only in sunlight, with a worst-case eclipse fraction of 0.372, how many calendar days does that take, assuming enough power in sunlight?

**14.5** *Neutraliser failure.* Compute the ion beam current of a NANO R3 at 350 µN and 2500 s, assuming singly charged indium ions, and the charging rate of a spacecraft with a capacitance of 100 pF if the neutraliser fails.

**14.6** *Hall thruster for a 12U.* A 24 kg 12U needs 300 m/s from a 100 W Hall thruster at 1500 s and 50 % total efficiency. Compute the thrust, the firing time and the propellant mass.

**14.7** *Electric disposal from 513 km.* Using Worked example 14.5, give the circular altitude with the same residual lifetime as EOSAT-1's 513 × 390 km disposal orbit at solar minimum, the spiral Δv, the firing time and the calendar time.

**14.8** *Child–Langmuir limit.* What is the space-charge-limited thrust density of a gridded ion thruster with 1200 V across a 1 mm gap, and what grid area would 10 mN need, ignoring transparency and divergence?

**14.9** *EOSAT-1's beam.* For singly charged iodine ions accelerated through 1100 V, compute the ion speed, the beam current that would carry 0.80 mN, its power, and the fraction of the 0.07 mg/s flow that leaves as ions.

**14.10** *Longest arc.* Using the inputs of Worked example 14.4, find the longest firing arc that keeps the orbit-average generation-to-load ratio at 1.10, and the number of starts the 65.76 m/s mission then needs.

**14.11** *Cold reservoir.* With the lumped reservoir of Worked example 14.3, how long does the warm-up to 80 °C take from a −5 °C module? What does that do to the commitment-point chain of Chapter 11?

## Answers

**14.1** 18.4 W.

**14.2** 12 471 m/s, 1272 s.

**14.3** Iodine 40.6 cm³; xenon 125 cm³. The xenon figure excludes the high-pressure tank wall and its mass, and the regulator; iodine needs a heater and low-pressure feed.

**14.4** 22.3 days.

**14.5** Mass flow 1.43 × 10⁻⁸ kg/s, beam current 12.0 mA; 1.2 × 10⁸ V/s.

**14.6** 6.80 mN; 12.3 days; 0.485 kg.

**14.7** 442.7 km; 39.1 m/s; 16.0 days of thrust; 44.1 calendar days.

**14.8** 11.3 N/m²; 8.8 cm².

**14.9** 40.9 km/s; 14.9 mA; 16.4 W; 28 %.

**14.10** 21.5 min; 789 starts.

**14.11** 973 s (16.2 min) against 719 s from 15 °C; about 4 minutes more in the chain, inside the 600 s reservoir-wait allowance of Worked example 11.4.

*[Source: `analysis/ch14_problems.py`]*

## References

- [AAC-PM200] AAC Clyde Space (Hyperion), *PM200* datasheet, 6 August 2021.
- [AURORA-ARMC] Aurora Propulsion Technologies, *Collision Avoidance Product Document* (ARM-C), APT-SM-DS-008 rev 1.0, 21 March 2022.
- [BUSEK-BIT3] Busek, *BIT-3 RF Ion Thruster* datasheet, v1.0, August 2021.
- [DAWN-CUBEDRIVE] Dawn Aerospace, *CubeDrive* brochure, DA14, 4 March 2024.
- [EDELBAUM-1961] Edelbaum, T. N., "Propulsion Requirements for Controllable Satellites", *ARS Journal*, 1961 (closed; further reading, see Chapter 9).
- [ENPULSION-NANO] ENPULSION, *NANO R3 datasheet*, DAT-00007_1.00, 2026.
- [ENPULSION-MICRO] ENPULSION, *MICRO R3 datasheet*, DAT-00006_2.00, 2026.
- [EP-GOEBEL] Goebel, D. M. and Katz, I., *Fundamentals of Electric Propulsion: Ion and Hall Thrusters*, JPL Space Science and Technology Series, Jet Propulsion Laboratory, March 2008.
- [EOSAT1-IODINE] *EOSAT-1 propulsion baseline: iodine gridded-ion thruster*, design note, `docs/compliance/EOSAT1_IODINE_BASELINE.md`, 4 December 2026, with `eosat1_iodine_sizing.py`.
- [GOMSPACE-NANOPROP] GomSpace, *NanoProp CGP3* flyer.
- [MIT-16.522] Martinez-Sanchez, M. and Lozano, P., *16.522 Space Propulsion*, MIT OpenCourseWare, Spring 2015 (CC BY-NC-SA 4.0), further reading on electrothermal and electrostatic acceleration.
- [RAFALSKYI-2021] Rafalskyi, D., Martínez Martínez, J., Habl, L., Zorzoli Rossi, E., Proynov, P., Boré, A., Baret, T., Poyet, A., Lafleur, T., Dudin, S. and Aanesland, A., "In-orbit demonstration of an iodine electric propulsion system", *Nature* 599, 411–415, 2021, DOI 10.1038/s41586-021-04015-y (open access, CC BY 4.0).
- [RSC-IODINE] Royal Society of Chemistry, *Periodic Table: Iodine*, read 2026-12-04.
- [SATSEARCH-NPT30] satsearch, *ThrustMe NPT30-I2 1U Electric Propulsion System*, product listing, read 2026-12-04.
- [THRUSTME-NPT30] ThrustMe, *NPT30-I2: Smart Iodine Electric Propulsion System*, product brochure, © 2021, read 2026-12-04.
- [SST-SOA-4] NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 4 "In-Space Propulsion", 2026.
- [TUMMALA-2017] Tummala, A. R. and Dutta, A., "An Overview of Cube-Satellite Propulsion Technologies and Trends", *Aerospace* 4(4), 58, 2017.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `tcs.yaml`; power budget `sim/tools/power_budget.py` as summarised in `tools/TOOL_MAP.md`.
