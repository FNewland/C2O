# Chapter 12 — Propulsion fundamentals

Part IV turns from the orbit to the machine that changes it. Chapters 9 to 11 treated the propulsion system as a source of velocity change with a thrust, a specific impulse and a propellant mass, all read from `prop.yaml`. This chapter opens those numbers up. It derives the thrust equation and the rocket equation from momentum conservation, follows the flow through a nozzle to find where specific impulse comes from and why real thrusters fall short of the ideal, and works through pulsed operation and propellant choice. EOSAT-1 is the running example: a 1U module with 0.400 kg of LMP-103S, an ammonium dinitramide (ADN) based monopropellant, feeding one thruster that delivers 0.33 N and 220 s at 22 bar and 0.14 N and 196 s at the end of its blowdown. Chapter 13 designs the feed system and tank around these fundamentals, and Chapter 14 covers electric propulsion. Every number is computed by `analysis/ch12_rocket_eq.py`, `analysis/ch12_nozzle.py` and `analysis/ch12_problems.py`, and recorded in `analysis/NUMBERS_ch12.md`. EOSAT-1's thruster matches no catalogue product; this book describes it as a generic LMP-103S thruster scaled to 0.33 N [EXTENSION X4] and compares it with the Bradford ECAPS 1 N HPGP thruster, the nearest real unit [ECAPS-1N].

## Learning outcomes

After working through this chapter you will be able to:

1. Derive the rocket equation and the thrust equation, and relate specific impulse, characteristic velocity and thrust coefficient.
2. Compute ideal nozzle performance from isentropic flow, and correct it for divergence, boundary layers and low Reynolds number.
3. Compute total impulse, impulse bit and propellant mass for a set of manoeuvres.
4. Compare propellants on specific impulse, density-specific impulse, storability and hazard.

---

## 12.1 Momentum, thrust and specific impulse

Draw a control volume around a rocket engine, cut by the nozzle exit plane. Propellant enters at negligible momentum; exhaust leaves through the exit area $A_e$ at velocity $u_e$ and pressure $p_e$, into surroundings at pressure $p_a$. The momentum balance on the control volume, with the thrust $F$ as the reaction the engine exerts on its mounting, gives the **thrust equation**

$$F = \dot m\, u_e + \left( p_e - p_a \right) A_e.$$

The first term is the momentum thrust, the second the pressure thrust. In space $p_a = 0$, so the pressure thrust is always positive, and a nozzle designed for vacuum expands the gas to a low but non-zero exit pressure. Folding both terms into an **effective exhaust velocity** $c = F / \dot m$ gives the single number that describes how well an engine uses its propellant. The **specific impulse** is the same quantity expressed in seconds,

$$I_{sp} = \frac{F}{\dot m\, g_0} = \frac{c}{g_0},$$

with $g_0$ = 9.80665 m/s² by definition. A specific impulse of one second means one newton of thrust for one newton of propellant weight per second at standard gravity; the unit is a convention that survived because it is the same in SI and imperial units. ECAPS quotes its thrusters' performance in N s/kg, which is $c$ directly: 2000–2270 N s/kg for the 1 N HPGP unit, equal to 204–231 s [ECAPS-1N].

For EOSAT-1 at BOL, $c$ = 220 × 9.80665 = 2157 m/s, and the mass flow that produces 0.33 N is

$$\dot m = \frac{F}{I_{sp} g_0} = 0.153\ \mathrm{g/s}.$$

At the end of the blowdown, with 0.140 N and 196 s ($c$ = 1922 m/s), the mass flow is 0.073 g/s. The **total impulse** of a propulsion system is the integral of thrust over its life, $I = \int F\, dt = \int c\, dm$; it is the figure of merit that datasheets quote for complete modules, because it does not depend on the spacecraft it is fitted to.

---

## 12.2 The rocket equation and its small-Δv forms

A spacecraft of mass $m$ expels propellant mass $dm$ at effective exhaust velocity $c$ relative to itself. Momentum conservation over the instant gives $m\, dv = -c\, dm$, and integrating from the initial mass $m_0$ to the final mass $m_f$ gives the **rocket equation**

$$\Delta v = c \ln \frac{m_0}{m_f} = I_{sp} g_0 \ln \frac{m_0}{m_f}.$$

The result holds for any thrust history, provided $c$ is constant and no external forces act along the thrust direction during the burn; Chapter 9 dealt with the gravitational part of that proviso. Inverted, it gives the propellant for a velocity change,

$$m_p = m_0 \left[ 1 - \exp\left( -\frac{\Delta v}{c} \right) \right].$$

For small spacecraft manoeuvres the mass ratio is close to one (EOSAT-1's is 12.40/12.00 = 1.033, a propellant fraction of 3.23 %), and two linear forms are tempting. Dividing the impulse by the dry mass, $\Delta v \approx c\, m_p / m_{dry}$, overestimates EOSAT-1's capability by 1.66 %. Dividing by the mean mass, $\Delta v \approx c\, m_p / (m_{dry} + m_p/2)$, is accurate to 0.009 %, because it is the second-order expansion of the logarithm about the midpoint. The mean-mass form is the one to use for quick work.

**Worked example 12.1 — EOSAT-1's capability and total impulse.**

*Inputs.* $m_{dry}$ = 12.0 kg, $m_p$ = 0.400 kg, $I_{sp}$ 220 s (BOL) and 196 s (EOL); isothermal blowdown from 22.0 bar in a 560 cm³ tank, $F \propto P$, $I_{sp}$ linear in $P$ (`prop.yaml`).

*Method.* Rocket equation at the BOL, mean and EOL specific impulses; total impulse at mean specific impulse, $m_p I_{sp} g_0$; independent route by integrating thrust and mass flow through the blowdown.

*Result.* The capability is 70.7 m/s at the BOL specific impulse, 66.9 m/s at the 208 s mean and 63.0 m/s at the EOL value (NUMBERS H2a). The total impulse at mean specific impulse is 816 N s (H2c). Integrated through the blowdown, the propellant delivers 803 N s over 4055 s of firing (1.13 hours), a mean thrust of 0.198 N.

*Sanity check.* The mean thrust lies between 0.33 and 0.14 N. The integrated total impulse corresponds to a mass-averaged specific impulse of 803/(0.400 × 9.80665) = 204.6 s, lower than the 208 s arithmetic mean of the endpoints because the tank spends more of its propellant at low pressure, where the mass flow per unit time is low but the time spent is long. That 1.6 % shortfall in specific impulse is why the blowdown capability of Chapter 10 (65.8 m/s) sits below the mean-Isp figure (66.9 m/s).

*[Source: `analysis/ch12_rocket_eq.py`]*

Figure 12.1 places EOSAT-1 among the propulsion technologies a CubeSat might carry. At 3.2 % propellant fraction, a cold-gas system at 40 s would give 12.9 m/s and an electric thruster at 2500 s more than 800 m/s; the chemical monopropellant sits where a modest Δv requirement can be met in a small volume without the power an electric system needs.

![Figure 12.1](figures/out/fig_s5_12_1_rocket_eq.png)

**Figure 12.1** — Velocity change against propellant mass fraction for specific impulses from 40 s to 3000 s, with EOSAT-1 marked and its 64.1 m/s requirement shown.

*[Source: `figures/scripts/fig_s5_12_1_rocket_eq.py`]*

A propulsion engineer also needs the rocket equation the other way round, as a propellant budget. The propellant loaded is the sum of the propellant the Δv budget needs, the unusable propellant (trapped in lines and valves, below the arm-interlock floor, or lost to loading uncertainty), and any allowance for leakage over the mission. Each item is a mass, and only the first enters the rocket equation. On EOSAT-1 the configuration loads 0.400 kg and counts all of it as usable; Chapter 10 shows that its own 5 g interlock floor removes 0.80 m/s from the capability and records the omission as finding S5-DR-08. Propellant density then sets the volume, and the tank must also hold the pressurant: in a blowdown system the initial ullage fixes the end pressure, so the ratio of propellant to tank volume is a performance choice as much as a packaging one (Chapter 13 sizes it).

The propellant cost of EOSAT-1's individual manoeuvres, taken from a full tank at mean specific impulse, sets the scale for the operations team: a 29.4 mm/s collision-avoidance burn uses 0.18 g, a 1 km altitude raise 3.35 g, a 0.05° inclination change (which EOSAT-1 cannot fly) 40.3 g, and the 34.32 m/s disposal 207 g. Flown at the end of the blowdown, where the specific impulse is lower, the disposal uses 211 g (Chapter 10, Worked example 10.4).

*[Source: `analysis/ch12_rocket_eq.py`]*

---

## 12.3 Nozzle theory: isentropic flow, area ratio, $C_F$ and $c^*$

The decomposition or combustion chamber produces hot gas at pressure $p_c$ and temperature $T_c$ with mean molar mass $M$ and ratio of specific heats $\gamma$. The nozzle converts its enthalpy into directed kinetic energy. For steady, adiabatic, frictionless (isentropic), one-dimensional flow of a perfect gas, the Mach number $\mathcal{M}$ at any section is fixed by the ratio of that section's area to the throat area $A_t$,

$$\frac{A}{A_t} = \frac{1}{\mathcal{M}} \left[ \frac{2}{\gamma + 1} \left( 1 + \frac{\gamma - 1}{2} \mathcal{M}^2 \right) \right]^{\frac{\gamma + 1}{2(\gamma - 1)}},$$

and pressure and temperature follow the isentropic relations $T_c/T = 1 + \tfrac{\gamma-1}{2}\mathcal{M}^2$ and $p_c/p = (T_c/T)^{\gamma/(\gamma-1)}$. The flow is sonic at the throat, which sets the mass flow:

$$\dot m = \frac{p_c A_t}{c^*}, \qquad c^* = \frac{1}{\Gamma}\sqrt{\frac{R_u T_c}{M}}, \qquad \Gamma = \sqrt{\gamma} \left( \frac{2}{\gamma + 1} \right)^{\frac{\gamma + 1}{2(\gamma - 1)}}.$$

The **characteristic velocity** $c^*$ depends only on the chamber gas: it measures how much mass flow a given chamber pressure and throat can pass, and it is the figure of merit of the propellant and the chamber. The **thrust coefficient** $C_F = F/(p_c A_t)$ measures what the nozzle does with that flow. For isentropic expansion to exit pressure $p_e$ in vacuum,

$$C_F = \sqrt{ \frac{2\gamma^2}{\gamma - 1} \left( \frac{2}{\gamma + 1} \right)^{\frac{\gamma + 1}{\gamma - 1}} \left[ 1 - \left( \frac{p_e}{p_c} \right)^{\frac{\gamma - 1}{\gamma}} \right] } + \frac{p_e}{p_c} \frac{A_e}{A_t}.$$

Multiplying the two definitions gives the decomposition that organises everything in this section:

$$c = c^* C_F, \qquad I_{sp} = \frac{c^* C_F}{g_0}.$$

The propellant and chamber set $c^*$; the nozzle's area ratio $\varepsilon = A_e/A_t$ and the gas's $\gamma$ set $C_F$. As $\varepsilon \to \infty$ the exit pressure goes to zero and $C_F$ approaches its maximum, the square root of the first factor alone.

The ECAPS 1 N thruster has an area ratio of 100 [ECAPS-1N]. Table 12.1 gives the ideal vacuum performance of such a nozzle for two values of $\gamma$ that bracket hot decomposition and combustion products [ASSUMPTION: γ between 1.20 and 1.25].

**Table 12.1** — Ideal vacuum nozzle performance at area ratio 100.

| $\gamma$ | Exit Mach number | $p_e/p_c$ | $C_F$, ideal | $C_F$, $\varepsilon \to \infty$ | $C_F$ with 15° cone divergence |
|---|---|---|---|---|---|
| 1.20 | 4.89 | $6.57 \times 10^{-4}$ | 1.952 | 2.247 | 1.920 |
| 1.25 | 5.32 | $5.19 \times 10^{-4}$ | 1.889 | 2.081 | 1.858 |

*[Source: `analysis/ch12_nozzle.py`]*

At an area ratio of 100 the nozzle recovers 87 % of the infinite-expansion thrust coefficient (for $\gamma$ = 1.20). Larger area ratios add little thrust but much length and mass, which is why small thrusters stop near 100.

**Worked example 12.2 — What the LMP-103S datasheet implies about the chamber.**

An ideal specific impulse for LMP-103S needs its chamber temperature and the molar mass of its products. No open source verified for this edition gives those two values, so the example runs the calculation backwards from the datasheet and then shows a forward calculation with stated assumptions.

*Inputs.* Delivered vacuum specific impulse 204–231 s and area ratio 100 [ECAPS-1N]; $\gamma$ = 1.20 or 1.25 [ASSUMPTION]; conical nozzle of 15° half-angle [ASSUMPTION]. For the forward calculation: $T_c$ = 1900 K, $M$ = 21.5 g/mol, $\gamma$ = 1.22 [ASSUMPTION: round values for illustration only, with no source].

*Method.* Backward: $c^* = I_{sp} g_0 / C_F$ with the divergence-corrected $C_F$ of Table 12.1, then $T_c/M = (\Gamma c^*)^2/R_u$. Forward: $c^*$ from $T_c$, $M$ and $\gamma$; $I_{sp} = c^* C_F / g_0$. The thrust coefficient is computed twice, by the closed form above and by the momentum-plus-pressure route ($\dot m u_e + p_e A_e$ normalised by $p_c A_t$), which agree to machine precision.

*Result.* Backward, the datasheet range implies an effective $c^*$ of 1042–1180 m/s for $\gamma$ = 1.20 and 1077–1219 m/s for $\gamma$ = 1.25, and an effective $T_c/M$ of 54 900 to 77 400 K mol/kg. Forward, the illustrative chamber gives $c^*$ = 1314 m/s, $C_F$ = 1.926 and an ideal specific impulse of 258 s (254 s with divergence). EOSAT-1's 220 s at BOL is 85 % of that ideal.

*Sanity check.* The effective $c^*$ derived from delivered performance is lower than the ideal value of any plausible chamber because it absorbs every loss (incomplete decomposition, heat loss to the walls, boundary layers, divergence) into one number. Section 12.4 explains why the shortfall is larger for small thrusters, so a ratio of 0.85 at EOSAT-1's scale is plausible. The forward result must not be read as a property of LMP-103S until its inputs are replaced by published values; Chapter 13 and the SOURCES list carry that as an open item.

*[Source: `analysis/ch12_nozzle.py`]*

---

## 12.4 Real effects: divergence, boundary layers and low Reynolds number

The ideal nozzle delivers all of its momentum along the axis, with a uniform exit profile and no friction. Real nozzles lose performance to divergence, boundary layers and low Reynolds number.

**Divergence.** A conical nozzle of half-angle $\alpha$ sends the exhaust out in a spread of directions, and only the axial component produces thrust. Averaged over the exit area, the momentum thrust is reduced by the factor

$$\lambda = \frac{1 + \cos \alpha}{2},$$

which is 0.983 for a 15° cone, a 1.7 % loss of momentum thrust. Contoured (bell) nozzles turn the flow axial at the exit and recover most of this, at the cost of manufacturing complexity that is rarely worthwhile at millinewton thrust levels.

**Boundary layers and heat loss.** Near the walls the gas slows and loses heat, which reduces both the momentum and the effective area of the nozzle. The loss scales with the ratio of boundary-layer thickness to nozzle diameter, which grows as the nozzle gets smaller.

**Low Reynolds number.** The throat Reynolds number, $Re_t = 4\dot m / (\pi d_t \mu)$, measures the importance of viscosity in the throat. For EOSAT-1 the throat can be estimated from the thrust coefficient: with an assumed BOL chamber pressure of 15 bar (about 70 % of the 22 bar inlet, allowing for feed and injector losses) and $\gamma$ = 1.22, $C_F$ = 1.926 gives a throat area of 0.114 mm², a throat diameter of 0.38 mm and an exit diameter of 3.8 mm at area ratio 100. With the BOL mass flow of 0.153 g/s and an assumed gas viscosity of $6 \times 10^{-5}$ Pa s near the throat, $Re_t \approx 8500$ [ASSUMPTION: chamber pressure and viscosity]. At this Reynolds number the boundary layer occupies a noticeable fraction of the nozzle, and specific impulse efficiency falls as thrust falls. At the end of the blowdown the same throat runs at a chamber pressure 2.36 times lower (6.4 bar on the same assumptions) and half the mass flow, so the Reynolds number halves too. MIT's open course treats micro-nozzle flow in depth [MIT-16.522].

These effects compound, and their sum is the gap between Worked example 12.2's ideal 258 s and EOSAT-1's delivered 220 s. A design team does not compute that gap from first principles; it measures it in hot-fire tests across the inlet-pressure range and fits $I_{sp}(P)$, which is what `prop.yaml`'s linear model represents (Chapter 16 covers the tests).

### 12.4.1 Thrust and specific impulse through the blowdown

The decomposition of section 12.3 explains the shape of `prop.yaml`'s blowdown model. Thrust is $F = C_F\, p_c A_t$. The throat area is fixed and the thrust coefficient depends only on the area ratio and $\gamma$, so thrust is proportional to chamber pressure. In a blowdown system with no regulator the chamber pressure follows the tank pressure, less the pressure drops across the latch valves, filter, flow-control valve and injector. Those drops grow with the square of the flow rate, which itself falls with pressure, so to a first approximation the chamber pressure is a fixed fraction of the tank pressure and $F \propto P$, which is the model `prop.yaml` uses.

The ECAPS 1 N datasheet allows a rough check. Reading its two ranges as corresponding endpoints, 0.25 N at 4.5 bar and 1 N at 22 bar [ECAPS-1N], gives $F \propto P^{0.87}$ [ASSUMPTION: the datasheet gives only ranges, so the pairing of endpoints is an interpretation]. Applied to EOSAT-1, that exponent would give 0.156 N at the end of the blowdown against the configured 0.140 N. The difference would shorten the end-of-life burns of Chapter 9 by about a tenth and leave the capability unchanged, because capability depends on specific impulse alone.

Specific impulse falls by 10.9 % over EOSAT-1's blowdown in the configured model, from 220 s to 196 s. The mechanisms of this section account for a fall of this kind. As the chamber pressure drops, the throat Reynolds number falls with the mass flow and the boundary-layer losses grow; and a lower flow rate through a catalyst bed of fixed size changes the residence time and the heat balance of the decomposition, which shifts the effective $c^*$. Neither mechanism is linear in pressure, and the linear $I_{sp}(P)$ of `prop.yaml` is a fit to be replaced by hot-fire data across the inlet range. The mass-averaged specific impulse of Worked example 12.1 is sensitive to the shape of that curve at the low-pressure end, where most of the firing time is spent; a test campaign should therefore place more test points near the end-of-life pressure than near the start.

*[Source: `analysis/ch12_nozzle.py`]*

---

## 12.5 Pulsed operation, impulse bit and duty cycle

Small thrusters are often fired in pulses, both for attitude control on spacecraft that use their thrusters for it and for fine orbit corrections. Pulsed operation is described by the impulse bit, the pulse-mode efficiency and the duty cycle.

The **impulse bit** is the impulse delivered by the shortest pulse the valve and controller can produce. EOSAT-1's minimum valve on-time is taken as 0.10 s [EXTENSION X4], giving 0.033 N s at BOL (2.66 mm/s on the 12.40 kg spacecraft) and 0.014 N s at the end of the blowdown (1.17 mm/s on 12.0 kg). The ECAPS 1 N thruster specifies a minimum impulse bit of at most 70 mN s [ECAPS-1N]. The impulse bit sets the resolution of a velocity change: the 29.4 mm/s collision-avoidance burn of Chapter 11 is 11 impulse bits at BOL.

The **pulse-mode efficiency** describes how specific impulse in short pulses compares with steady state. During a short pulse the valve opening and closing transients, the time for the chamber to reach pressure and the propellant that dribbles out after shut-off all reduce the useful impulse per unit of propellant, so specific impulse in pulse mode is lower than the steady-state figure. The size of the loss depends on the thruster and must come from test.

The **duty cycle** is the fraction of time the valve is open in a pulse train. It matters thermally: the catalyst bed is kept hot by the reaction, and long gaps between pulses let it cool towards the preheat temperature, while a high duty cycle can overheat it. EOSAT-1 has an on-board abort at a catalyst-bed temperature of 350 °C (`prop.yaml` abort.catbed_max_c), and the preheat must bring the bed to at least 180 °C before arming. S2, *Spacecraft Thermal Control*, models the bed and tank temperatures.

Life is measured in pulses and in accumulated firing time. ECAPS reports for its 1 N unit 60 000 pulses, 25 hours of accumulated firing and a longest continuous firing of 1.5 hours [ECAPS-1N]. EOSAT-1's whole mission fires for 1.13 hours in total (Worked example 12.1), and its longest single burn is the 450 s sixth disposal burn (Chapter 9): the reference thruster's demonstrated accumulated firing is 22 times EOSAT-1's need, which is the kind of margin a qualification programme looks for (Chapter 16).

---

## 12.6 Propellant selection and density-specific impulse

A CubeSat propulsion module is limited by volume at least as much as by mass. The figure of merit for volume is the **density-specific impulse**, the product of propellant density and specific impulse, which is proportional to the total impulse that fits in a litre of tank. ECAPS quotes it directly for the 1 N HPGP thruster as 2480–2815 N s/L [ECAPS-1N]; dividing by the specific impulse range of 2000–2270 N s/kg gives a propellant density of 1.24 kg/L, equal to the 1240 kg/m³ that `prop.yaml` uses for LMP-103S.

Table 12.2 compares the propellants a small mission might consider. Specific impulses are those of the cited units; the densities of R134a and butane, and the water resistojet's specific impulse, are representative values used for comparison only [ASSUMPTION: to be confirmed against an open property database before the final edition].

**Table 12.2** — Propellant comparison for a 816 N s system (EOSAT-1's total impulse at mean specific impulse).

| Propellant | Example unit | Density (kg/m³) | $I_{sp}$ (s) | $\rho I_{sp}$ (s g/cm³) | Propellant volume for 816 N s (L) |
|---|---|---|---|---|---|
| LMP-103S (ADN monopropellant) | EOSAT-1, ECAPS HPGP | 1240 (`prop.yaml`, [ECAPS-1N]) | 220 (EOSAT-1 BOL) | 272.8 | 0.305 |
| Water (resistojet) | illustrative | 998 | 150 [ASSUMPTION] | 149.7 | 0.556 |
| R134a (cold gas) | VACCO MiPS | 1210 [ASSUMPTION] | 40 [VACCO-MIPS] | 48.4 | 1.72 |
| Butane (cold or warm gas) | illustrative | 580 [ASSUMPTION] | 70 [ASSUMPTION] | 40.6 | 2.05 |

*[Source: `analysis/ch12_rocket_eq.py`]*

LMP-103S needs less than a fifth of the volume of a cold-gas system for the same total impulse (density-specific impulse 5.6 times that of R134a). The green monopropellant ASCENT (AF-M315E), flown on NASA's Green Propellant Infusion Mission in 2019 [GPIM; SPORES-2014], is used in Busek's 1U BGT-X5 module, which delivers 565 N s at 220–225 s; Busek states that ASCENT is 45 % denser than hydrazine and has 10 % higher specific impulse [BUSEK-BGTX5]. Hydrazine, the traditional monopropellant, is the reference against which both green propellants are marketed. It is toxic and requires protective handling during loading, which is the main reason small missions and rideshare launches favour the green alternatives.

Specific impulse and density are only part of the selection. The selection also weighs storability, hazard, power and heritage.

- **Storability.** The propellant must remain stable in the tank for years at the temperatures the spacecraft sees. Each green monopropellant has a storage-temperature range that S2 must respect in the cold cases.
- **Hazard and handling.** Toxicity, sensitivity and flammability set the cost of loading and the launch provider's safety requirements. The CubeSat Design Specification requires at least three inhibits to propulsion activation and treats propellants as hazardous materials [CDS-14.1]; Chapter 16 works this through for EOSAT-1.
- **Power.** Monopropellant catalyst beds need preheat (12 W for 20 minutes on EOSAT-1, 8–10 W regulated for the ECAPS 1 N unit [ECAPS-1N]); cold gas needs almost none; electric propulsion needs tens of watts continuously (Chapter 14).
- **Heritage.** The survey of small-spacecraft propulsion by NASA's Small Spacecraft Systems Virtual Institute [SST-SOA-4] and the review by Tummala and Dutta [TUMMALA-2017] list flown units and their maturity; a team should check both before choosing.

Figure 12.2 maps the units cited in this chapter by thrust and specific impulse, with EOSAT-1's blowdown range as a line.

![Figure 12.2](figures/out/fig_s5_12_2_isp_thrust.png)

**Figure 12.2** — Specific impulse against thrust for CubeSat propulsion units, from their public datasheets, with EOSAT-1's blowdown range (22 to 9.33 bar). Boxes show the published ranges; the source key is given with each unit.

*[Source: `figures/scripts/fig_s5_12_2_isp_thrust.py`; data from [ECAPS-1N], [ECAPS-100mN], [BUSEK-BGTX5], [VACCO-MIPS], [ENPULSION-NANO] and `prop.yaml`, typed in from the pages checked on 2026-12-01]*

The ECAPS 100 mN unit runs at 30–100 mN over an inlet range of 2.3–4.5 bar, and the 1 N unit at 0.25–1 N over 4.5–22 bar [ECAPS-100mN; ECAPS-1N]. EOSAT-1's 0.33–0.14 N over 22–9.33 bar fits neither, which is why X4 describes it as a generic scaled unit; PLAN.md's open question 3 asks whether to re-anchor `prop.yaml` on the 1 N unit, which would shorten every burn time in Chapters 9 to 11 by roughly the thrust ratio without changing the capability.

---

## 12.7 EOSAT-1's numbers from first principles

Table 12.3 collects EOSAT-1's propulsion numbers and shows where each comes from. It is the data sheet the rest of the volume uses.

**Table 12.3** — EOSAT-1 propulsion from first principles.

| Quantity | BOL | EOL (blowdown end) | Basis |
|---|---|---|---|
| Tank pressure | 22.0 bar | 9.33 bar | `prop.yaml`; isothermal $PV$ = constant with 237 cm³ initial ullage in 560 cm³ |
| Thrust | 0.33 N | 0.140 N | `prop.yaml`, $F \propto P$ |
| Specific impulse | 220 s | 196 s | `prop.yaml`, linear in $P$ |
| Effective exhaust velocity | 2157 m/s | 1922 m/s | $I_{sp} g_0$ |
| Mass flow | 0.153 g/s | 0.073 g/s | $F/(I_{sp} g_0)$ |
| Spacecraft mass | 12.40 kg | 12.00 kg | `prop.yaml` |
| Impulse bit (0.10 s) | 0.033 N s, 2.66 mm/s | 0.014 N s, 1.17 mm/s | [EXTENSION X4] |
| Throat diameter, estimated | 0.38 mm | same | $C_F$ = 1.926, $p_c$ = 15 bar [ASSUMPTION] |
| Throat Reynolds number, estimated | about 8500 | about half | [ASSUMPTION] viscosity |
| Total impulse | 816 N s (mean Isp); 803 N s (blowdown) | | Worked example 12.1 |
| Firing time | 4055 s (1.13 h) | | blowdown integration |
| Capability | 66.9 m/s (mean Isp); 65.8 m/s (blowdown); 65.0 m/s (5 g floor) | | Chapter 10 |

*[Source: `analysis/ch12_rocket_eq.py`, `analysis/ch12_nozzle.py`, `analysis/ch10_budget.py`]*

The tank-pressure row can be checked by hand: the 0.400 kg load occupies 0.400/1240 = 323 cm³, leaving 237 cm³ of ullage, and when the liquid is gone the gas fills 560 cm³ at 22.0 × 237.4/560 = 9.33 bar.

---

## Verification note

The rocket-equation results are verified by two routes (closed form at fixed specific impulse, and integration through the blowdown) and the mass-averaged specific impulse explains their difference. The nozzle thrust coefficient is computed by two algebraically independent forms that agree to machine precision, and its limit as the area ratio grows reproduces the closed-form maximum. The density of LMP-103S in `prop.yaml` is confirmed by the ratio of ECAPS's density impulse to its specific impulse. What cannot be verified by analysis is delivered performance: specific impulse, thrust against inlet pressure, impulse bit and pulse-mode efficiency are verified by hot-fire test of the thruster, at acceptance for each flight unit and at qualification for the design, and the results replace the linear $I_{sp}(P)$ and $F(P)$ of `prop.yaml` (Chapter 16). The assumptions of Worked example 12.2 and section 12.4 (γ, chamber temperature and molar mass, chamber pressure, viscosity) and the densities and specific impulses marked as assumptions in Table 12.2 are open items to be replaced by published values.

## Summary

Thrust is the momentum flux plus the pressure thrust at the nozzle exit, and specific impulse is the effective exhaust velocity divided by $g_0$; EOSAT-1's thruster delivers 2157 m/s at 0.153 g/s at BOL. The rocket equation gives EOSAT-1 63.0 to 70.7 m/s depending on specific impulse, 66.9 m/s at the 208 s mean, from 816 N s of total impulse; integrated through the blowdown, 803 N s over 1.13 hours of firing, because the mass-averaged specific impulse is 204.6 s. Specific impulse is the product of the characteristic velocity, a property of propellant and chamber, and the thrust coefficient, a property of the nozzle; at area ratio 100 an ideal nozzle reaches 87 % of the infinite-expansion thrust coefficient. Delivered specific impulse falls short of the ideal by divergence (1.7 % for a 15° cone), boundary layers and heat loss, which grow at EOSAT-1's throat Reynolds number of about 8500. The impulse bit, 2.66 mm/s at BOL, resolves the smallest manoeuvre EOSAT-1 needs. LMP-103S fits EOSAT-1's 816 N s in 0.305 L, less than a fifth of the volume cold gas would need, at the cost of a 12 W, 20-minute preheat and the hazards of a liquid monopropellant.

## Problems

**12.1** *The rocket equation.* Derive the rocket equation from momentum conservation. What mass ratio does a 100 m/s velocity change need at 208 s?

**12.2** *Specific impulse from thrust and flow.* A thruster produces 0.33 N at a mass flow of 0.153 g/s. Compute its specific impulse.

**12.3** *Thrust coefficient.* Compute the exit Mach number, exit pressure ratio and ideal vacuum thrust coefficient of a nozzle of area ratio 50 with $\gamma$ = 1.20, and compare with Table 12.1.

**12.4** *Density-specific impulse.* Using Table 12.2, compute the propellant volume needed for 816 N s with each propellant, and comment on what fits in EOSAT-1's 1U module.

**12.5** *Impulse bit.* If the valve's minimum on-time were reduced to 0.05 s, what impulse bit and velocity increment would EOSAT-1 have at the end of the blowdown?

**12.6** *Total impulse of datasheet units.* For a 12.4 kg spacecraft, compute the velocity change from the full total impulse of the VACCO MiPS (250 N s at 40 s), the Busek BGT-X5 (565 N s at 222.5 s) and the ENPULSION NANO R3 (5300 N s at 2500 s), each at its own specific impulse.

**12.7** *The wet/dry mass trap.* A student computes EOSAT-1's capability with the wet mass 12.4 kg as the "dry" mass and 12.8 kg as the initial mass. What capability does that give, and what is the error?

**12.8** *Micro-nozzle Reynolds number.* A thruster with one tenth of EOSAT-1's BOL thrust runs at the same chamber pressure, specific impulse and gas properties. By how much do its throat diameter and throat Reynolds number change?

## Answers

**12.1** $m_0/m_f$ = 1.0502.

**12.2** 220 s.

**12.3** Exit Mach 4.40, $p_e/p_c = 1.57 \times 10^{-3}$, $C_F$ = 1.902, against 1.952 at area ratio 100.

**12.4** LMP-103S 0.305 L, water 0.556 L, R134a 1.72 L, butane 2.05 L. Only the first two fit in a 1U module with room for tank structure, ullage, valves and thruster.

**12.5** 7.0 mN s; 0.58 mm/s.

**12.6** MiPS 20.7 m/s; BGT-X5 46.0 m/s; NANO R3 431 m/s.

**12.7** 64.76 m/s, 3.2 % low.

**12.8** Throat diameter falls by $\sqrt{10}$ to 0.12 mm; Reynolds number falls by $\sqrt{10}$ to about 2700.

*[Source: `analysis/ch12_problems.py`]*

## References

- [BUSEK-BGTX5] Busek, *BGT-X5 Monoprop*, product page, checked 2026-12-01.
- [CDS-14.1] Cal Poly CubeSat Program, *CubeSat Design Specification (1U–12U)*, CP-CDS-R14.1, February 2022.
- [ECAPS-1N] Bradford ECAPS, *1N HPGP Thruster*, product page, checked 2026-12-01.
- [ECAPS-100mN] Bradford ECAPS, *100mN HPGP Thruster*, product page, checked 2026-12-01.
- [ENPULSION-NANO] ENPULSION, *NANO R3 datasheet*, DAT-00007_1.00, 2026.
- [GPIM] NASA, *Green Propellant Infusion Mission (GPIM)*, mission page.
- [MIT-16.522] Martinez-Sanchez, M. and Lozano, P., *16.522 Space Propulsion*, MIT OpenCourseWare, Spring 2015 (CC BY-NC-SA 4.0).
- [SPORES-2014] Spores, R. A., Masse, R., Kimbrel, S. and McLean, C., "GPIM AF-M315E Propulsion System", AIAA/ASME/SAE/ASEE Joint Propulsion Conference, 2014.
- [SST-SOA-4] NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 4 "In-Space Propulsion", 2026.
- [TUMMALA-2017] Tummala, A. R. and Dutta, A., "An Overview of Cube-Satellite Propulsion Technologies and Trends", *Aerospace* 4(4), 58, 2017.
- [VACCO-MIPS] VACCO Industries, *Standard Micro-Propulsion System (MiPS)*.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`.
