# Chapter 14 — Electric propulsion

A chemical thruster carries its energy in the propellant, and the chemistry caps the exhaust velocity at a few kilometres per second. An electric thruster separates the two: the propellant is only reaction mass, and the energy comes from the solar array. Exhaust velocities of 10 to 40 km/s become possible, so a small mass of propellant gives a large velocity change, and the limit moves from propellant to power. A 6U spacecraft with tens of watts to spare can carry hundreds of metres per second of Δv in a unit smaller than EOSAT-1's tank, provided it can wait weeks for the thrust to deliver it. This chapter develops the power relation that governs every electric thruster, describes the four families used on small spacecraft (electrothermal, gridded ion, Hall effect and electrospray or field-emission), treats low-thrust operations under eclipse and power limits, and lists the integration issues that do not arise with a chemical system. EOSAT-1 has no electric propulsion; the last section asks what it would look like with a commercial FEEP unit in place of its monopropellant module, using the same Δv budget and the power budget the simulator verifies. Every number is computed by `analysis/ch14_ep_sizing.py` and `analysis/ch14_problems.py` and recorded in `analysis/NUMBERS_ch14.md`.

## Learning outcomes

After working through this chapter you will be able to:

1. Relate thrust, specific impulse, power and efficiency, and size a power-limited electric propulsion system, including the choice of specific impulse for a fixed mission time.
2. Describe the physics of resistojets, gridded ion, Hall-effect and electrospray or FEEP thrusters, and compute their exhaust velocities from first principles.
3. Plan a low-thrust manoeuvre with eclipse and power constraints, and use Edelbaum's result for a spiral between circular orbits.
4. Assess the integration issues of electric propulsion: neutralisation, plume, contamination, EMC, charging and propellant storage.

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

**Figure 14.1** — Thrust per unit input power against specific impulse for total efficiencies of 0.1 to 0.7, with the 75 mN/kW line of [SST-SOA-4] and the ENPULSION NANO R3 datasheet point (350 µN at 45 W, 2500 s).

*[Source: `figures/scripts/fig_s5_14_1_thrust_power.py`; datasheet values from [ENPULSION-NANO]]*

The NANO R3 point shows what the total efficiency of a small unit can be. Its jet power at 350 µN and 2500 s is 4.29 W, against a datasheet input of 30–50 W [ENPULSION-NANO]; taking 45 W, the total efficiency is 9.5 % and the thrust per kilowatt 7.8 mN/kW, an order of magnitude below the larger thrusters the survey describes. Part of a small thruster's power goes to fixed loads (heaters that keep the propellant liquid, the neutraliser, the control electronics) that do not scale down with thrust, so efficiency falls with size.

For comparison, EOSAT-1's monopropellant thruster at BOL produces 0.33 N at 220 s, a jet power of 356 W from chemical energy. No 6U spacecraft could supply that electrically; the chemical thruster's advantage is that its energy comes in the tank.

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

**Iodine.** Xenon is stored as a gas at high pressure, which needs a pressure vessel and, on a small spacecraft, a large fraction of the volume. Iodine is a solid at room temperature with a density of about 4.9 g/cm³ [ASSUMPTION: handbook value], so it stores compactly at low pressure and is sublimed by heating. Rafalskyi and colleagues reported the in-orbit demonstration of an iodine electric propulsion system on a small satellite, including the orbit changes it produced [RAFALSKYI-2021]. Iodine is corrosive to some materials and condenses on cold surfaces, so its feed system and the spacecraft's surfaces near the plume need attention.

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

**Attitude.** For a change of semi-major axis, the thrust should point along the velocity vector (or against it) throughout. The spacecraft's attitude during thrusting must then be compatible with its array's Sun pointing, its thermal design and its payload. Many small spacecraft cannot hold an along-track attitude and track the Sun at the same time, which adds a further constraint on when thrust can be applied.

**Firing in sunlight only.** The power budget can be checked arc by arc. EOSAT-1's simulator-verified figures (end-of-life orbit-average generation 45.1 W at the worst β angle against a 28.8 W nominal load, `sim/tools/power_budget.py`) imply, at the worst-case eclipse fraction of 0.372, a mean generation of 71.8 W while in sunlight. A 45 W thruster firing in sunlight on top of the nominal load would draw 1.98 W more than the array supplies, so the battery would discharge slowly even in daylight and would still have to carry the eclipse load. Energy per orbit is the binding constraint: with 16.3 W of orbit-average surplus the thruster can fire for 36.2 % of each orbit, which is 58 % of the sunlit arc. A plan that fires for the first part of each sunlit arc and leaves the rest for charging meets the energy balance without using the battery for propulsion, and the 45 % state-of-charge floor that guards EOSAT-1's chemical burns (`prop.yaml`) would be the natural guard for an electric one.

*[Source: `analysis/ch14_ep_sizing.py`]*

**Spirals between circular orbits.** A low, continuous tangential thrust changes the semi-major axis slowly enough that the orbit stays nearly circular. For a near-circular orbit the Gauss equation for the semi-major axis under a tangential acceleration $f$ gives

$$\frac{da}{dt} = \frac{2 a^{3/2}}{\sqrt{\mu}}\, f$$

and since the circular speed is $v_c = \sqrt{\mu/a}$, $dv_c/dt = -f$. Integrating, the velocity change needed to spiral between two circular orbits is just the difference of their circular speeds,

$$\Delta v_{spiral} = \left| v_{c,2} - v_{c,1} \right|$$

which is Edelbaum's result for the coplanar case (Chapter 9 gives the general form with a plane change [EDELBAUM-1961, further reading]). It is larger than the impulsive Hohmann Δv between the same orbits, because the spiral cannot concentrate its thrust at the apsides. The result is also counter-intuitive in one respect: a spacecraft spiralling down by thrusting against its velocity speeds up, by exactly the velocity change it applies.

*[Source: `analysis/ch14_ep_sizing.py`]*

**Worked example 14.1 — Numerical check of the spiral result.**

*Inputs.* Circular orbit of radius $R_E$ + 513 km; constant retrograde tangential acceleration $1 \times 10^{-4}$ m/s² for 10 days [ASSUMPTION: an acceleration 3.5 times the NANO R3's on EOSAT-1, chosen so that the change is large enough to measure]; two-body gravity.

*Method.* Integrate the Cartesian equations of motion with an eighth-order Runge–Kutta integrator (DOP853, relative tolerance $10^{-11}$), then compute the circular speed of the final orbit from its energy and compare its change with the applied velocity change $f\,t$.

*Result.* Applied velocity change 86.400 m/s; change in circular speed 86.39999663 m/s; relative difference $-3.9 \times 10^{-8}$. The semi-major axis falls by 153.9 km.

*Sanity check.* The agreement to eight significant figures confirms the analytic result, and the sign is right: the circular speed rises as the orbit lowers.

*[Source: `analysis/ch14_ep_sizing.py`]*

---

## 14.7 Integration: plume, contamination, EMC and charging

Electric propulsion brings integration issues that a monopropellant does not.

**Neutralisation and charging.** An ion beam carries positive charge away from the spacecraft. The NANO R3 at 350 µN and 2500 s expels $1.43 \times 10^{-8}$ kg/s of indium; if every particle is a singly charged ion, the beam current is 12.0 mA. Without a neutraliser emitting an equal electron current, a spacecraft with a capacitance of about 100 pF to the surrounding plasma would charge at $1.2 \times 10^8$ V/s, which is to say at once, until the returning ions stopped the thrust (Problem 14.5). The neutraliser is therefore a single point of failure for the thruster, and its failure mode must be in the FMECA (D4, *Product Assurance and Reliability*).

**Plume impingement and contamination.** The beam diverges, and ions and neutral particles from the edge of the plume strike nearby surfaces. They erode coatings and cover glasses, deposit metal (indium, iodine) on optics and solar cells, and push on what they hit, producing a disturbance force and torque. The thruster must be placed so that the arrays, the star tracker and the payload aperture are outside the plume's main cone, which on a 6U with deployed wings is a significant layout constraint.

**Electromagnetic compatibility.** High-voltage power processing and a plasma near the spacecraft produce conducted and radiated emissions. The thruster and its electronics must be tested against the spacecraft's EMC requirements, particularly near the receivers of the communication system (S8, *Spacecraft Communications*) and the GNSS receiver.

**Propellant storage.** Xenon needs a high-pressure tank, which brings the pressure-vessel requirements of Chapter 16; iodine and indium are stored as solids and need heaters, and iodine's corrosiveness and condensation need material and layout care.

**Thermal and power.** A unit that dissipates most of its input as heat, for weeks at a time, is a large thermal load on a 6U. The NANO R3 at 45 W puts 4.3 W into its jet and 40.7 W into the spacecraft, more than the 28.8 W of EOSAT-1's whole nominal load, and its power is nearly three times the orbit-average surplus. S2 and S3 must model the propulsion case explicitly, with the thruster's heat path to a radiator as much a design item as its power.

**Life.** Electric thrusters wear while they fire. Ion bombardment erodes the grids of a gridded thruster and the channel walls of a Hall thruster, and emitter tips degrade in electrospray and FEEP units. Their qualified life is therefore stated in hours of firing or in total impulse, and a mission's firing time must sit inside it with margin. EOSAT-1's whole budget would use 26 days, about 630 hours, of firing (Table 14.3), and 15 % of the NANO R3's rated impulse.

**Test.** Electric thrusters need high-vacuum facilities for performance and life tests, because background gas changes the discharge and the thrust measurement. Direct thrust measurement at micronewton levels needs specialised thrust balances. These facilities set the verification approach (Chapter 16).

---

## 14.8 What-if: EOSAT-1 with an FEEP thruster

EOSAT-1 carries a 1.15 kg (dry) monopropellant module with 0.400 kg of LMP-103S (`prop.yaml`). Suppose instead it carried an ENPULSION NANO R3 [ENPULSION-NANO], with the same Δv budget and the power budget the simulator verifies. This is a teaching comparison; it changes nothing in the EOSAT-1 configuration.

**Worked example 14.2 — EOSAT-1 with a NANO R3.**

*Inputs.* NANO R3: 350 µN, 2500 s, 45 W [ASSUMPTION: within the datasheet's 30–50 W], dry mass 1.28 kg (datasheet upper bound), indium for 5300 N s, 0.216 kg [ENPULSION-NANO]. Spacecraft dry mass 12.0 − 1.15 + 1.28 = 12.13 kg. Δv lines from Chapter 10: total requirement 64.14 m/s, disposal 34.32 m/s, drag make-up 7.56 m/s per year at design density. Power: end-of-life orbit-average generation 45.1 W at the worst β angle against a 28.8 W nominal load, as verified by the simulator's `sim/tools/power_budget.py` (`tools/TOOL_MAP.md` §0), a surplus of 16.3 W; orbital period 5669 s.

*Method.* Propellant by the rocket equation, impulse $I = m_p v_e$, firing time $I/F$, energy $P\,t$. Duty cycle from the power surplus, $16.3/45$ = 36.2 %, so that propulsion uses only the energy left after the nominal load [ASSUMPTION: battery charge efficiency and payload campaigns ignored]. Calendar time is firing time divided by duty.

*Result.* Table 14.3.

**Table 14.3** — EOSAT-1 with an ENPULSION NANO R3 in place of its monopropellant module.

| Manoeuvre | Δv (m/s) | Indium (g) | Impulse (N s) | Firing time (days) | Energy (kWh) | Calendar time at 36 % duty (days) |
|---|---|---|---|---|---|---|
| Whole budget | 64.14 | 32.3 | 791 | 26.2 | 28.2 | 72.2 |
| Disposal, impulsive-equivalent | 34.32 | 17.3 | 423 | 14.0 | 15.1 | 38.7 |
| Drag make-up, one year | 7.56 | 3.8 | 93 | 3.1 | 3.3 | 8.5 |
| Collision avoidance | 0.0294 | – | 0.36 | 0.012 (17.3 min) | 0.013 | – |

*[Source: `analysis/ch14_ep_sizing.py`]*

The spacecraft's acceleration is $2.83 \times 10^{-5}$ m/s².

*Sanity check.* The whole budget uses 15 % of the unit's rated impulse (791 of 5300 N s), consistent with the trade of Table 13.4. The firing time is the impulse divided by the thrust, 791/350 × 10⁻⁶ = 2.26 × 10⁶ s.

The table changes the picture.

First, propellant is no longer the constraint. The NANO R3 carries six times the impulse the mission needs, so a longer mission, a lower altitude with more drag make-up, or a larger budget margin all become affordable in propellant.

Second, time and power become the constraint. The whole budget needs 26 days of thrust and 28 kWh, spread over about 72 days if propulsion uses only the surplus power. Drag make-up of a week or so per year is easy to schedule. Disposal is not.

Third, the disposal itself changes. A low-thrust system cannot lower only the perigee. With continuous tangential thrust it spirals down a nearly circular orbit, so the target is a circular orbit with the same residual lifetime as the 513 × 390 km ellipse of Chapter 15. With the configuration's lifetime method (Chapter 5), that circular orbit is at 442.8 km with the mean density scaling and 442.7 km with the solar-minimum scaling, and the spiral to it costs 39.1 m/s by Edelbaum's result, 14 % more than the 34.32 m/s impulsive burn. It takes 15.9 days of thrust and about 44 days of calendar time. Spiralling to a circular 390 km orbit would cost 68.8 m/s. The 64.14 m/s budget would have to carry the extra 4.8 m/s of disposal and its margins, which the propellant allows easily.

*[Source: `analysis/ch14_ep_sizing.py`]*

**Collision avoidance with an electric thruster.** The 29.4 mm/s avoidance burn of Chapter 11 takes 17.3 minutes of thrust and 13 Wh at 350 µN, during which the spacecraft travels 66° around its orbit. That is too long to treat as an impulse in the separation calculation of Chapter 11, but short enough to plan one orbit or more ahead, provided the indium is already molten. The thruster's warm-up time, which the datasheet treats separately, then becomes part of the commitment-point chain of Chapter 11, as the catalyst-bed preheat is for the monopropellant.

**What else changes.** The thruster's plume must clear the deployed wings and the imager aperture, the neutraliser becomes a single point of failure for every manoeuvre including disposal, and the power and thermal subsystems must carry a 45 W load for days at a time. For EOSAT-1 the monopropellant module is the better fit, because the mission needs short-notice collision avoidance and a disposal that can be completed within a single week of operations, and because its Δv requirement is small enough for chemical propulsion to meet in 1U. A mission at lower altitude, with a larger drag make-up line or a constellation phasing requirement, would tip the trade the other way.

---

## Verification note

The power relation is verified dimensionally and against the 75 mN/kW figure of the survey, which it reproduces for realistic efficiencies. The electrostatic exhaust velocities and the Child–Langmuir thrust density are checked by dimensional analysis and by the identity that the latter is independent of ion mass. The electrothermal table reproduces Chapter 12's assumed water-resistojet specific impulse. Edelbaum's coplanar result is verified by numerical integration to eight significant figures. The EOSAT-1 what-if rests on datasheet values (thrust, specific impulse, power, mass) that a flight programme would verify by acceptance test of the unit in a vacuum facility with a calibrated thrust balance, and on the power surplus verified by `sim/tools/power_budget.py`; the duty-cycle assumption ignores charge efficiency and payload campaigns, which a power-budget run with the thruster as a load would replace.

## Summary

An electric thruster's input power is $F v_e/(2\eta)$, so thrust per unit power falls as specific impulse rises; small units reach about 8 mN/kW (the NANO R3, at 9.5 % total efficiency) and larger ones up to about 75 mN/kW. For a fixed mission time and power-system specific mass $\alpha$, the best exhaust velocity is $\sqrt{2\eta t/\alpha}$. Resistojets heat a gas and stay in the chemical range of specific impulse; gridded ion thrusters accelerate ions through a voltage, reaching about 39 km/s for xenon at 1 kV, with a space-charge thrust limit of $(8/9)\varepsilon_0 (V/d)^2$ per unit grid area; Hall thrusters avoid the space-charge limit with a quasi-neutral plasma; electrospray and FEEP thrusters emit ions from a liquid and give fine control at micronewton thrust. A low-thrust spiral between circular orbits costs the difference of the circular speeds. EOSAT-1 with a NANO R3 would carry six times its required impulse but need 26 days of thrust and about 72 days of calendar time for its budget, and its disposal would become a 39.1 m/s spiral to 442.8 km taking about 44 days. The integration issues (neutralisation, plume, contamination, EMC, power and thermal loads, vacuum test facilities) are as much a part of the choice as the propellant mass.

## Problems

**14.1** *Power for a given thrust.* What input power does a thruster need to produce 1 mN at 1500 s with a total efficiency of 0.4?

**14.2** *Optimum specific impulse.* For a 90-day manoeuvre with $\alpha$ = 0.05 kg/W and $\eta$ = 0.5, find the exhaust velocity and specific impulse that minimise the sum of propellant and power-system mass.

**14.3** *Iodine against xenon.* Compare the storage volumes of 0.200 kg of propellant as solid iodine (4.93 g/cm³) and as xenon stored at 1.6 g/cm³ [ASSUMPTION: typical supercritical storage density]. What does the xenon volume not include?

**14.4** *FEEP disposal in daylight only.* EOSAT-1 with a NANO R3 needs 14.0 days of thrust for the impulsive-equivalent disposal. If it can fire only in sunlight, with a worst-case eclipse fraction of 0.372, how many calendar days does that take, assuming enough power in sunlight?

**14.5** *Neutraliser failure.* Compute the ion beam current of a NANO R3 at 350 µN and 2500 s, assuming singly charged indium ions, and the charging rate of a spacecraft with a capacitance of 100 pF if the neutraliser fails.

**14.6** *Hall thruster for a 12U.* A 24 kg 12U needs 300 m/s from a 100 W Hall thruster at 1500 s and 50 % total efficiency. Compute the thrust, the firing time and the propellant mass.

**14.7** *Electric disposal from 513 km.* Using Worked example 14.2, give the circular altitude with the same residual lifetime as EOSAT-1's 513 × 390 km disposal orbit at solar minimum, the spiral Δv, the firing time and the calendar time.

**14.8** *Child–Langmuir limit.* What is the space-charge-limited thrust density of a gridded ion thruster with 1200 V across a 1 mm gap, and what grid area would 10 mN need, ignoring transparency and divergence?

## Answers

**14.1** 18.4 W.

**14.2** 12 471 m/s, 1272 s.

**14.3** Iodine 40.6 cm³; xenon 125 cm³. The xenon figure excludes the high-pressure tank wall and its mass, and the regulator; iodine needs a heater and low-pressure feed.

**14.4** 22.3 days.

**14.5** Mass flow 1.43 × 10⁻⁸ kg/s, beam current 12.0 mA; 1.2 × 10⁸ V/s.

**14.6** 6.80 mN; 12.3 days; 0.485 kg.

**14.7** 442.7 km; 39.1 m/s; 16.0 days of thrust; 44.1 calendar days.

**14.8** 11.3 N/m²; 8.8 cm².

*[Source: `analysis/ch14_problems.py`]*

## References

- [EDELBAUM-1961] Edelbaum, T. N., "Propulsion Requirements for Controllable Satellites", *ARS Journal*, 1961 (closed; further reading, see Chapter 9).
- [ENPULSION-NANO] ENPULSION, *NANO R3 datasheet*, DAT-00007_1.00, 2026.
- [EP-GOEBEL] Goebel, D. M. and Katz, I., *Fundamentals of Electric Propulsion: Ion and Hall Thrusters*, JPL Space Science and Technology Series, Jet Propulsion Laboratory, March 2008.
- [MIT-16.522] Martinez-Sanchez, M. and Lozano, P., *16.522 Space Propulsion*, MIT OpenCourseWare, Spring 2015 (CC BY-NC-SA 4.0), further reading on electrothermal and electrostatic acceleration.
- [RAFALSKYI-2021] Rafalskyi, D. et al., "In-orbit demonstration of an iodine electric propulsion system", *Nature* 599, 411–415, 2021.
- [SST-SOA-4] NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 4 "In-Space Propulsion", 2026.
- [TUMMALA-2017] Tummala, A. R. and Dutta, A., "An Overview of Cube-Satellite Propulsion Technologies and Trends", *Aerospace* 4(4), 58, 2017.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`; power budget `sim/tools/power_budget.py` as summarised in `tools/TOOL_MAP.md`.
