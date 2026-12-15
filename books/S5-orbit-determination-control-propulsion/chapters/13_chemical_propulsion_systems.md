# Chapter 13 — Chemical propulsion systems for small spacecraft

Chapter 12 derived thrust, specific impulse and the rocket equation for a thruster in isolation. A thruster on its own moves nothing. It needs a tank that holds the propellant for years, a gas that pushes the propellant out, valves that keep it in until a burn is wanted, a filter that keeps particles out of a throat a third of a millimetre across, sensors that tell the ground what is happening, heaters, harness and software. This chapter designs that system. It starts with the architecture common to every small chemical propulsion module, develops the blowdown feed system and the regulated alternative, and compares cold gas, warm gas and monopropellants, including the two green monopropellants that have displaced hydrazine on small spacecraft. It then defines the interfaces a monopropellant module places on the rest of the spacecraft (power, heat, attitude and software) and draws the schematic with its inhibits. Section 13.6 takes apart the 1U LMP-103S blowdown module that EOSAT-1 carried until December 2026 and puts it back together as a complete worked design; two design-review findings came out of that exercise, on the thrust-offset momentum and on the tank pressure in a hot case. Section 13.7 explains why EOSAT-1 then gave the module up: built in Canada, the module, its ADN propellant and its tank would be controlled goods, and the spacecraft now flies an iodine electric thruster (Chapter 14). Chemical propulsion stays in this book because most small missions that need a few tens of metres per second in minutes still choose it, and because the engineering of tanks, valves, catalyst beds and inhibits is the background against which any alternative is judged. Every number is computed by `analysis/ch13_blowdown.py`, `analysis/ch13_interfaces.py` and `analysis/ch13_problems.py` and recorded in `analysis/NUMBERS_ch13.md`; the former module's values are held explicitly in `analysis/ch09_common.py`.

## Learning outcomes

After working through this chapter you will be able to:

1. Design a blowdown or regulated feed system and size its tank, ullage and pressurant.
2. Predict thrust and specific impulse through a blowdown, and bound the error of the isothermal model.
3. Compare cold gas, warm gas, monopropellant and green propellants for a stated mission.
4. Define the thermal, power, attitude and interlock interfaces of a monopropellant module and check them against the spacecraft's resources.
5. Draw a propulsion schematic with its inhibits and say which valves are in series and which in parallel.

---

## 13.1 System architecture: tank, pressurant, valves, filters, thrusters

Every stored-propellant system on a small spacecraft has the same chain of functions, whatever the propellant. The chain runs from storage, through isolation and conditioning, to metering and conversion into thrust.

- **Storage.** A tank holds the propellant and, in a pressure-fed system, the gas that expels it. On a CubeSat the tank is usually titanium or aluminium, machined or additively manufactured to fill the module's envelope, because a sphere wastes the corners of a rectangular volume.
- **Pressurisation.** A gas (nitrogen or helium for liquids; the propellant's own vapour for liquefied cold gases such as R134a or butane) supplies the pressure that drives the flow. It either shares the tank with the propellant (blowdown) or is stored separately at high pressure and admitted through a regulator.
- **Propellant management.** In weightlessness a liquid does not settle at the tank outlet. A diaphragm, bladder, piston or surface-tension device keeps gas-free liquid at the outlet whatever the acceleration.
- **Isolation.** Latch valves, which hold their last position without power, separate the tank from the thruster during launch and between burns. They are the main mechanical barrier against an inadvertent firing and against leakage.
- **Conditioning.** A filter removes particles that would block the injector or erode a valve seat. A pressure transducer, and often a temperature sensor on the tank, tell the ground and the on-board software how much propellant remains.
- **Metering.** A flow-control valve (FCV, also called the thruster valve) opens for the burn. Its opening time sets the impulse, and its minimum reliable opening time sets the impulse bit (Chapter 12).
- **Conversion.** The thruster turns the propellant's stored energy into a jet: by expansion alone in a cold-gas thruster, by electrical heating in a warm-gas or resistojet thruster, by catalytic decomposition in a monopropellant thruster.
- **Fill, drain and test.** Service valves allow loading at the launch site, draining if the launch is delayed, and pressure and leak testing in between. They are capped for flight.

ECSS-E-ST-35C sets general requirements for a propulsion system across this chain, and ECSS-E-ST-35-01C the detailed requirements for liquid and electric systems: design, materials compatibility, cleanliness, test and the data to be delivered [ECSS-E-35; ECSS-E-35-01]. The structural requirements for the tank, lines and other pressurised components are in ECSS-E-ST-32-02C, which Chapter 16 applies [ECSS-E-32-02].

The chain is the same for every option; what changes is which functions are needed and how much each costs in mass and volume. A cold-gas system needs no conversion beyond a nozzle and often no pressurant, but it needs several times the propellant volume. A monopropellant system adds a heated catalyst bed and a pressurant. A bipropellant system adds a second tank, a second set of valves and a mixture-ratio problem, which is why bipropellants are rare below about 100 kg and this chapter does not treat them.

---

## 13.2 Feed systems

### 13.2.1 Blowdown: isothermal and adiabatic, and the blowdown ratio

In a blowdown system the pressurant shares the tank with the propellant, separated from it by a diaphragm or a surface-tension device. The tank is loaded with propellant volume $V_p$ and pressurised to $P_0$, leaving an ullage volume $V_{u,0} = V_t - V_p$. As propellant leaves, the gas expands into the volume it vacates and its pressure falls. If the gas stays at constant temperature, which is a good model when heat from the tank wall and the liquid keeps pace with the expansion,

$$P\,V_u = P_0\,V_{u,0}$$

so that, with $m_p$ the propellant remaining and $\rho$ its density,

$$P(m_p) = \frac{P_0\,V_{u,0}}{V_t - m_p/\rho}$$

When the tank is empty the gas fills it, and the end pressure is $P_{end} = P_0 V_{u,0}/V_t$. The ratio $B = V_t/V_{u,0} = P_0/P_{end}$ is the **blowdown ratio**. It is the single number that describes a blowdown design. A large ratio packs more propellant into the tank but lets the pressure, and with it thrust and specific impulse, fall further; a small ratio keeps performance nearly constant at the price of a larger tank. Ratios between about 2 and 4 are usual for monopropellant systems, where the lower limit of the thruster's qualified inlet range sets the end pressure.

Sizing the tank goes the other way round. Given the propellant volume and a chosen blowdown ratio,

$$V_t = V_p\,\frac{B}{B - 1}$$

and the pressurant mass at loading temperature $T_0$ follows from the ideal-gas law, $m_g = P_0 V_{u,0} M_g / (R_u T_0)$, with $M_g$ the gas's molar mass.

If the expansion is too fast for heat to reach the gas, the gas cools as it expands and follows the adiabatic law $P V_u^{\gamma} = $ constant, with $\gamma$ = 1.40 for nitrogen. Its pressure then falls further than the isothermal law predicts:

$$P_{ad} = P_1 \left( \frac{V_{u,1}}{V_{u,2}} \right)^{\gamma}, \qquad T_{ad} = T_1 \left( \frac{V_{u,1}}{V_{u,2}} \right)^{\gamma - 1}$$

The real process lies between the two limits. Over a long series of short burns separated by hours, heat flows back into the gas between burns and the isothermal law is close; within a single long burn, the gas loses temperature and the pressure dips below the isothermal value, recovering afterwards. The time constant of that heat exchange decides which limit applies. In weightlessness there is no natural convection in the ullage, so heat reaches the gas mainly by conduction from the tank wall and the diaphragm. A rough estimate for a tank the size of EOSAT-1's former 560 cm³ tank, treating the ullage as a conducting gas layer a few times thicker than its mean depth, gives a time constant of about 110 s [ASSUMPTION: conduction-limited film coefficient; order of magnitude only]. That is the same order as one of the former module's disposal burns of 330–450 s (Chapter 9, Worked example 9.4), so neither limit holds exactly during the longest burns, and Worked example 13.1 computes both.

### 13.2.2 Regulated and pump-fed systems

A regulated system stores the pressurant separately at high pressure (typically 100–300 bar for helium) and admits it to the propellant tank through a pressure regulator, which holds the tank, and so the thruster inlet, at a constant pressure. Thrust and specific impulse stay at their design values until the pressurant runs out. The price is a second pressure vessel, a regulator (a precision component with its own failure modes, the worst of which is failing open and letting the full pressurant pressure into a propellant tank not designed for it) and more valves. A blowdown system has no single component whose failure raises the pressure above its loading value, which is one reason it dominates on small spacecraft, together with its simplicity and volume efficiency. Some missions use a hybrid: blowdown for most of the mission, with a small pressurant bottle that can be opened once to repressurise the tank late in life.

Pump-fed systems, which raise propellant pressure with a turbopump or an electric pump and allow light, low-pressure tanks, belong to launch vehicles and large spacecraft. Electric pumps have been proposed for small spacecraft, but a pump adds power, mass and a moving part to a system whose volume is already dominated by the tank.

### 13.2.3 Propellant management: diaphragms, PMDs and slosh

A blowdown tank for a liquid must deliver gas-free liquid whatever the direction of the acceleration and whether there is any at all. Diaphragms, bellows and surface-tension devices do this.

- **Elastomeric diaphragms and bladders.** A flexible membrane separates gas from liquid and is pushed towards the outlet as liquid leaves. Diaphragms give positive expulsion in any orientation and suppress slosh. The membrane material must be compatible with the propellant over years of storage, and the membrane must be qualified for the number of reversal cycles that test and loading impose.
- **Metal bellows and pistons.** These give positive expulsion without elastomer compatibility issues but are heavier and suit small tanks with simple shapes.
- **Surface-tension propellant management devices (PMDs).** Vanes, sponges and screens use the liquid's surface tension to hold liquid over the outlet. They have no moving parts and can be built into an additively manufactured tank, but their design depends on the propellant's wetting properties and on keeping the accelerations during a burn below what the device can hold against.

Liquid in a partly filled tank sloshes when the spacecraft accelerates or rotates. The lowest slosh mode behaves like a pendulum of length $L$ in the effective gravity field $a$ of the burn, with frequency $f = (1/2\pi)\sqrt{a/L}$. Under thrust the acceleration is tiny, so the frequency is low and can fall inside the attitude controller's bandwidth. With the former EOSAT-1 module's BOL acceleration of 0.0266 m/s² and a pendulum length of half the radius of a sphere of the tank's volume, the estimate is 0.16 Hz (Problem 13.6) [ASSUMPTION: pendulum length 0.5 × equivalent tank radius; diaphragm stiffness ignored]. A diaphragm tank damps and stiffens the motion. A solid propellant does not slosh, so EOSAT-1's iodine thruster removes slosh from the attitude-control design.

*[Source: `analysis/ch13_problems.py`]*

---

## 13.3 Cold and warm gas systems

A cold-gas thruster expands a stored gas through a nozzle without adding energy. Its exhaust velocity is bounded by the gas's stagnation enthalpy, $v_{e,max} = \sqrt{2\gamma R_u T_c / ((\gamma - 1) M)}$, so a light, warm gas gives the highest performance: nitrogen at room temperature reaches at most about 80 s (Chapter 14, Table 14.1), and practical units deliver less. CubeSat cold-gas systems store their propellant as a liquid at its own vapour pressure (R134a, butane, propane), which avoids a high-pressure tank and its safety burden, and draw vapour from the liquid through a plenum. The VACCO MiPS family, for example, uses R134a and delivers 10 mN at 40 s with total impulses of 44–250 N s in 0.3U–1U [VACCO-MIPS].

Cold-gas systems are simple, cheap, safe to handle and tolerant of contamination, and their impulse bit can be very small. Their weakness is volume. Table 12.2 showed that the former EOSAT-1 module's 816 N s would need about 1.7 L of R134a against 0.3 L of LMP-103S, and its full requirement of 64.1 m/s on a 12.0 kg dry spacecraft would need 2.13 kg of propellant at 40 s (Problem 13.3). A cold-gas system suits attitude control, formation flying and missions needing a few metres per second.

**Warm-gas and resistojet** systems heat the gas electrically before the nozzle. Since $v_e$ grows with $\sqrt{T_c}$, raising the stagnation temperature from 300 K to 1000 K raises the ideal exhaust velocity by $\sqrt{10/3}$, a factor of 1.83, at the cost of heater power. Chapter 14 treats the resistojet as the simplest electric thruster.

---

## 13.4 Monopropellants

A monopropellant is a single liquid that releases energy when it decomposes over a catalyst, so it needs one tank, one set of valves and no mixture-ratio control, and it reaches specific impulses of about 200–235 s.

### 13.4.1 Hydrazine and its catalyst

Hydrazine has been the standard spacecraft monopropellant for decades. It decomposes exothermically over a catalyst bed into a hot mixture of nitrogen, hydrogen and ammonia. Its disadvantages are hazard and cost. Hydrazine is toxic and carcinogenic, so loading needs protective suits, dedicated facilities and trained staff, and a rideshare launch provider must accept a hydrazine-loaded spacecraft among many others. Those handling costs, more than performance, drove the development of the green alternatives below. Hydrazine also freezes at about 2 °C, so its tank and lines need heaters in cold cases.

### 13.4.2 Green monopropellants: LMP-103S and ASCENT

Two families of lower-toxicity monopropellant are in service on small spacecraft.

**LMP-103S** is a blend based on ammonium dinitramide (ADN), developed in Sweden and flown in Bradford ECAPS' high-performance green propulsion (HPGP) thrusters. ECAPS publishes, for its 1 N thruster, a specific impulse of 204–231 s over an inlet range of 4.5–22 bar and a density impulse of 2480–2815 N s/L, which implies a density of 1.24 kg/L [ECAPS-1N]. Its decomposition needs a preheated catalyst bed (8–10 W for the 1 N unit, 6.3–8 W for the 100 mN unit [ECAPS-1N; ECAPS-100mN]). EOSAT-1's former module used LMP-103S. A liquid module of this kind, with its tank and propellant management device, its ADN or hydrazine propellant and a tank specially designed for that propellant, would each be a controlled good in Canada if built or held there [CGP-REVIEW, §3.2], which is why EOSAT-1 now flies iodine (section 13.7).

**ASCENT** (formerly AF-M315E) is based on hydroxylammonium nitrate (HAN). It was developed by the US Air Force Research Laboratory and flown on NASA's Green Propellant Infusion Mission, launched on 25 June 2019 [GPIM]. The GPIM propulsion system and its qualification are described by Spores and colleagues [SPORES-2014], and small-satellite thrusters for it by Masse and colleagues [MASSE-2015]. Busek's 1U BGT-X5 module uses ASCENT and delivers 0.5 N at 220–225 s with 565 N s of total impulse, 1.5 kg at BOL and 20 W [BUSEK-BGTX5]; Busek states that ASCENT is 45 % denser than hydrazine with 10 % higher specific impulse.

Both green propellants are classified for transport and handling as less hazardous than hydrazine, which is what makes them practical for rideshare CubeSats, though they remain energetic liquids that need controlled loading (Chapter 16). Both need higher catalyst-bed temperatures than hydrazine, so the preheat power and time are a design driver on a small spacecraft. The NASA small-spacecraft survey lists flown green-propellant units and their maturity [SST-SOA-4], and Tummala and Dutta review the CubeSat propulsion families more broadly [TUMMALA-2017].

### 13.4.3 Catalyst-bed preheat: thermal and power interfaces

A green monopropellant thruster will not fire reliably, and its catalyst degrades quickly, unless the bed is hot before propellant arrives. Preheat is therefore a thermal and a power interface, and it is the first item on the burn timeline.

The bed can be modelled as a single thermal node of heat capacity $C_b$, coupled to the module by a conductance $G$ and heated by a heater of power $P_h$. Its temperature, starting at the module temperature $T_m$, rises as

$$T(t) = T_m + \frac{P_h}{G}\left(1 - e^{-t/\tau}\right), \qquad \tau = \frac{C_b}{G}$$

The bed reaches the arming temperature $T^*$ after

$$t^* = -\tau \ln\left(1 - \frac{(T^* - T_m)\,G}{P_h}\right)$$

and the energy drawn is $E = P_h\, t^*$. The steady-state temperature $T_m + P_h/G$ must exceed $T^*$ with margin, or the bed never arms, and must stay below the bed's upper limit, or a forgotten heater damages it. Once the bed is hot, a thermostat can hold it in a band at a fraction of the heater power until the burn.

The node model is crude: a real bed has temperature gradients, the heater has a thermal lag, and radiation losses grow with temperature. It is still the right first model, because its two parameters can be fitted to a thermal-vacuum preheat test and then predict the preheat time in any other case.

---

## 13.5 Valves, inhibits and the propulsion schematic

A propulsion schematic shows every fluid component in order from tank to nozzle, with each valve's normal state (normally open, NO; normally closed, NC; latching), every sensor and every service port. It is the drawing on which the safety review works, because the question it answers is simple: what has to fail, or be commanded, for propellant to reach the thruster?

Each barrier between the stored propellant and an unwanted firing is an **inhibit**. A valve that is closed and needs power and a command to open is one inhibit. An electrical switch that removes power from that valve's driver is another, provided it is independent of the first. The CubeSat Design Specification requires at least three inhibits to propulsion system activation [CDS-14.1, §2.1.4], and treats propellants and pressurised systems as hazards requiring range-safety review [CDS-14.1, §§2.1.3, 2.1.6]. Chapter 16 works through the requirement for EOSAT-1.

The rule for counting is that inhibits must be in **series**: each one alone must prevent the firing. Two valves in parallel are a redundancy for opening, which improves reliability of a commanded burn, and they count as one inhibit at most, because either one opening lets propellant through. A schematic that draws redundant branches for reliability must be read with this in mind, because the same pair of valves cannot be both a redundant flow path and two independent barriers.

Software can provide inhibits too (an arming code, a two-step arm-and-fire sequence, a check of interlocks before arming), but launch providers generally count hardware inhibits for the launch phase, when the spacecraft is unpowered or its software has not started. The arming sequence is still essential in flight, where it protects against an erroneous telecommand or a software fault.

---

## 13.6 Worked design: EOSAT-1's former blowdown module

Until 4 December 2026 EOSAT-1 carried a 1U green-monopropellant blowdown module with a single thruster on the −X face, thrusting along +X. Its configuration was in `prop.yaml`, and the simulator model `prop_basic` implemented the isothermal blowdown, the arming sequence, the interlocks and the aborts; both now describe the iodine thruster of Chapter 14. This section keeps the former module as a complete worked design of a small chemical system, labelled as the former baseline throughout, with its values held in `analysis/ch09_common.py` (FORMER_MONOPROP) and its catalyst-bed node values from the thermal network of the same date. Figure 13.1 draws the schematic as the former configuration and model defined it.

![Figure 13.1](figures/out/fig_s5_13_1_schematic.png)

**Figure 13.1** — Former EOSAT-1 propulsion schematic (baseline until December 2026): 560 cm³ tank with nitrogen ullage, fill/drain port and pressure transducer, filter, two latch-valve branches in parallel (A open at power-on, B normally closed), flow-control valve, catalyst bed with 12 W heater, and thruster on the −X face. The diaphragm is an assumption of this book [EXTENSION X8].

*[Source: `figures/scripts/fig_s5_13_1_schematic.py`; data from the former `prop.yaml` and `prop_basic.py` (commit 300f32c)]*

The configuration did not say how the propellant was kept at the outlet. This book assumes an elastomeric diaphragm, the common choice for small blowdown tanks, and records it as an extension [EXTENSION X8]; the assumption mattered for passivation (Chapter 15) and, as section 13.7 shows, for export control.

### 13.6.1 Tank, ullage and the 2.36 blowdown ratio

The former configuration loaded 0.400 kg of LMP-103S at 1240 kg/m³ into a 560 cm³ tank pressurised to 22.0 bar. Table 13.1 collects the derived values.

**Table 13.1** — Former EOSAT-1 module: tank and pressurant.

| Quantity | Value | Basis |
|---|---|---|
| Propellant volume | 322.6 cm³ | 0.400 kg / 1240 kg/m³ |
| Initial ullage | 237.4 cm³ (42.4 % of the tank) | 560 − 322.6 |
| Blowdown ratio | 2.36 | 560 / 237.4 |
| End pressure, isothermal | 9.33 bar | 22.0 / 2.36 |
| Tank volume from $V_p B/(B-1)$ | 560.0 cm³ | check of the sizing formula |
| Nitrogen pressurant mass | 6.00 g | ideal gas at 22.0 bar and 20 °C [ASSUMPTION: loading temperature] |
| Gas stored energy $PV/(\gamma - 1)$ | 1306 J | at BOL and, unchanged, at depletion |

*[Source: `analysis/ch13_blowdown.py`]*

The last row holds a point that returns in Chapter 15. In an isothermal blowdown the product $PV$ of the gas is constant, so the energy the pressurant could release if the tank failed does not fall as propellant is used; at depletion the gas holds the same 1306 J at 9.33 bar in 560 cm³ as it did at 22.0 bar in 237 cm³.

### 13.6.2 Thrust and specific impulse through life

The thruster model follows Chapter 12: thrust proportional to tank pressure, $F = F_0 P/P_0$ with $F_0$ = 0.33 N, and specific impulse linear in pressure from 220 s at 22.0 bar to 196 s at 9.33 bar. Figure 13.2 plots both against propellant used, with the adiabatic limit for comparison.

![Figure 13.2](figures/out/fig_s5_13_2_blowdown.png)

**Figure 13.2** — Former EOSAT-1 module: tank pressure, thrust and specific impulse against propellant used. Solid: isothermal blowdown as configured. Dashed: adiabatic limit with no heat reaching the gas.

*[Source: `figures/scripts/fig_s5_13_2_blowdown.py`; data from `analysis/ch09_common.py` (FORMER_MONOPROP)]*

**Worked example 13.1 — The former module's blowdown, isothermal and adiabatic.**

*Inputs.* Former configuration: tank 560 cm³, propellant 0.400 kg at 1240 kg/m³, 22.0 bar BOL, thrust 0.33 N at BOL proportional to pressure, specific impulse 220 s to 196 s linear in pressure, dry mass 12.0 kg. Nitrogen, $\gamma$ = 1.40. Loading at 20 °C [ASSUMPTION]. For the single-burn case, the state left after the active-phase lines of the former budget, 0.255 kg at 14.74 bar (`analysis/ch10_budget.py`, former propellant check).

*Method.* Integrate the isothermal blowdown in 0.05 s steps, accumulating velocity change $F/m\,dt$, impulse $F\,dt$ and propellant $F/(I_{sp} g_0)\,dt$ until the tank is empty. For the adiabatic limit, apply $PV^\gamma$ = constant over the whole load and over one 5.72 m/s disposal burn.

*Result.* Isothermally, the full load delivers 65.79 m/s and 803 N s in 4055 s of firing, at a mean thrust of 0.198 N and a mass-averaged specific impulse of 204.6 s. If no heat reached the gas over the whole load, the end pressure would be 6.62 bar instead of 9.33 bar, the gas would cool to −65 °C, and the end thrust would be 0.099 N instead of 0.140 N. For the first disposal burn, which uses 34.8 g of propellant in 329 s, the isothermal end pressure is 13.65 bar and the adiabatic 13.24 bar, with the gas cooling to 11 °C; the thrust at the end of the burn is up to 3.0 % below the isothermal value.

*Sanity check.* The integrated capability, total impulse and firing time reproduce the former configuration's 65.8 m/s and NUMBERS H2b/H2c exactly, and the mean-Isp rocket equation gives 66.88 m/s, above the integrated value by the amount Chapter 12 explained (mass-averaged specific impulse below the mean of the endpoints). The adiabatic end pressure satisfies $6.62 = 22.0 \times 0.424^{1.4}$, a hand check.

*[Source: `analysis/ch13_blowdown.py`]*

The example bounds the error of the configured model. Over a mission of separate burns, the isothermal law holds because the gas re-equilibrates between burns. Within a long disposal burn the thrust can sag by a few per cent, which lengthens the burn slightly and leaves the velocity change unchanged, because the capability depends on specific impulse alone. The former simulator model predicted burn times with the isothermal law, so the six disposal burns could run a few per cent longer than predicted, which added to the case for raising the 300 s burn watchdog with `PROP_SET_LIMITS` before each of them (Chapter 9, Worked example 9.4).

### 13.6.3 Interfaces: catalyst-bed heater, valves, interlocks and the thrust offset

The module touched four other subsystems: thermal control for the catalyst-bed heater and the tank temperature, power for the heater and valve drivers, attitude control for the burn attitude and the disturbance torque, and the on-board software for arming, interlocks and aborts.

**Thermal and power.** The catalyst-bed heater was 12 W on TCS circuit 2, commanded by `HEATER_THRUSTER` and billed on the EPS `prop` line; the same circuit and command now drive the iodine reservoir heater. The former thermal network gave the bed a heat capacity of 50 J/K and a conductance of 0.0417 W/K to the propulsion module, which is the single-node model of section 13.4.3 with $\tau$ = 1199 s. Arming required the bed at 180 °C or more, and a burn aborted above 350 °C.

**Worked example 13.2 — Catalyst-bed preheat time and energy.**

*Inputs.* $C_b$ = 50 J/K, $G$ = 0.0417 W/K (former `tcs.yaml` network), $P_h$ = 12 W, $T^*$ = 180 °C (former `prop.yaml`); module temperatures −10, 10 and 25 °C [ASSUMPTION: cold, nominal and warm module cases, to be replaced by S2's predictions]; battery 100 Wh (`eps.yaml`).

*Method.* Closed form for $t^*$ above; independently, explicit time-stepping of the same node at 0.1 s.

*Result.* From a 10 °C module the bed arms after 17.9 min and 3.57 Wh; from −10 °C after 21.6 min and 4.31 Wh; from 25 °C after 15.5 min and 3.09 Wh. The steady-state bed temperature with the heater left on is 298 °C from a 10 °C module, below the 350 °C abort limit. Holding the bed at the middle of the 190–230 °C thermostat band (former `tcs.yaml` heater on/off temperatures) takes 8.3 W on average, a 70 % duty. The configured 20-minute preheat uses 4.0 Wh, 4 % of the battery; the valve drivers add 0.25 Wh in a 450 s burn.

*Sanity check.* The time-stepped solution agrees with the closed form to 0.1 s in all three cases. The 20 minutes quoted in the former `prop.yaml` sits between the nominal and cold cases, which is what a sizing figure should do. The same node method sizes the iodine reservoir's warm-up in Chapter 14.

*[Source: `analysis/ch13_interfaces.py`]*

A preheat from a cold module took more than the configured 20 minutes, so a timeline that allowed exactly 20 minutes could reach the arm step with the bed below 180 °C and have the arm refused with the catalyst-bed interlock bit set in `prop.arm_inhibit_mask`. The procedure had to hold the arm step until the bed read 180 °C; the iodine procedure keeps the lesson and waits on the reservoir temperature with a threshold (Chapter 9, §9.6.3). The energy is small against the battery, and six disposal burns at 4 Wh each are 24 Wh, so the spacing of burns after eclipse is set by the 45 % state-of-charge interlock, which the preheat energy alone would never reach.

**Attitude.** The thruster's axis passed 5 mm from the centre of mass (`prop.yaml` thrust_offset_mm, unchanged for the iodine thruster), so every burn applied a torque $\tau = d F$ to the spacecraft: 1.65 mN m at BOL thrust and 0.70 mN m at the end of the blowdown. The reaction wheels must hold the burn attitude against it, and the momentum they absorb over a burn is

$$H = d \int F\,dt = d\, m\, \Delta v$$

which depends only on the offset, the mass and the velocity change and is independent of the thrust level and the burn duration. A weaker thruster takes longer but puts the same momentum into the wheels.

**Worked example 13.3 — Thrust-offset momentum against wheel storage.**

*Inputs.* Offset $d$ = 5.0 mm, BOL thrust 0.33 N (former `prop.yaml`); four RW-0.03-class wheels of 30 mN m s each in a pyramid at 30° elevation, giving 36.7 mN m s about the X and Y body axes and 60 mN m s about Z, and 2 mN m peak torque per wheel (`aocs.yaml`); magnetorquer torque about 4.8 × 10⁻⁵ N m (`aocs.yaml`). Burns: the 29.4 mm/s collision-avoidance burn (Chapter 11), the 0.55 m/s raise of 1 km (Chapter 9), the former planner default of 0.85 m/s, one 5.72 m/s disposal burn, and the whole 34.32 m/s disposal.

*Method.* $H = d\,m\,\Delta v$ with the spacecraft mass at the time of each burn; compare with the axis authority. The axis of the torque depends on the direction of the offset, which the configuration does not give, so both the X/Y and the Z authorities are shown.

*Result.* Table 13.2.

**Table 13.2** — Former module: momentum from the 5 mm thrust offset, against the wheel array's authority (36.7 mN m s about X or Y, 60 mN m s about Z).

| Burn | Δv (m/s) | Mass (kg) | Momentum (mN m s) | Fraction of X/Y authority | Fraction of Z authority |
|---|---|---|---|---|---|
| Collision avoidance | 0.0294 | 12.40 | 1.8 | 0.05 | 0.03 |
| Raise of 1 km | 0.55 | 12.40 | 34.1 | 0.93 | 0.57 |
| Planner default | 0.85 | 12.40 | 52.7 | 1.43 | 0.88 |
| One disposal burn | 5.72 | 12.21 | 349 | 9.5 | 5.8 |
| Whole disposal | 34.32 | 12.13 | 2082 | 57 | 35 |

*[Source: `analysis/ch13_interfaces.py`]*

At BOL the wheels about X or Y saturate after 22 s of firing and at the end of the blowdown after 53 s. The magnetorquers cannot help during a burn, because the offset torque is 34 times the magnetorquer's torque. The largest burn the wheels can absorb starting from zero momentum is 0.59 m/s about X or Y and 0.97 m/s about Z; pre-biasing the wheels to their full momentum in the opposite direction before the burn doubles the X/Y figure to 1.19 m/s.

*Sanity check.* Dimensions: m × kg × m/s = N m s. The torque check is satisfied (1.65 mN m is below one wheel's 2 mN m peak), which is why the problem is easy to miss: the torque is within capacity and the stored momentum is not. Figure 13.3 shows the same comparison against burn size. The momentum formula also explains why the problem vanished with the change of thruster. The momentum per burn is $d\,m\,\Delta v$ whatever the thrust, but the iodine thruster splits every manoeuvre into 20-minute arcs of 0.0776 m/s, each storing $0.005 \times 12.378 \times 0.0776 = 4.8$ mN m s, 13 % of the X/Y authority, which the magnetorquers dump in the 74 minutes between arcs; the 2.2 N m s of the whole disposal is spread over 459 arcs.

![Figure 13.3](figures/out/fig_s5_13_3_momentum.png)

**Figure 13.3** — Momentum the reaction wheels must absorb against burn size, for thrust offsets of 5, 1 and 0.5 mm, with the wheel array's authority about X or Y (solid) and with pre-biasing (dashed). The former module's burns are marked.

*[Source: `figures/scripts/fig_s5_13_3_momentum.py`]*

**Design-review finding S5-DR-10 (closed with the change of baseline; kept as a worked finding). The thrust offset put more momentum into the wheels than they could store in any burn above about 0.6 m/s.**

*Observation.* The former `prop.yaml` set a 5 mm offset between the thrust line and the centre of mass, giving a 1.65 mN m disturbance torque that the configuration treats as within the wheels' 2 mN m capability.

*Analysis.* Worked example 13.3: the momentum per burn, $d\,m\,\Delta v$, exceeds the 36.7 mN m s X/Y authority for any burn above 0.59 m/s, including the former planner default 0.85 m/s activity (1.43 times the authority) and each 5.72 m/s disposal burn (9.5 times). Once the wheels saturate, the attitude error grows until it reaches the 2° abort threshold and the burn stops; a second abort latches the propulsion inhibit (`prop_basic`). The whole disposal needs 2.08 N m s of momentum management, 57 times the axis authority.

*Consequence.* As configured, EOSAT-1 can fly its collision-avoidance burns and small trim burns, and it cannot fly a 5.72 m/s disposal burn in one piece. Chapter 9's six-burn disposal plan is not executable without changes, and with it the 34.3 m/s disposal on which the licensing case of Chapter 15 rests.

*Options.* (a) Specify and verify a smaller offset: 0.53 mm lets a 5.72 m/s burn fit within the X/Y authority without pre-bias, which needs a measured centre of mass and a thruster alignment shim (Chapter 16), and must hold as the propellant's centre of mass moves. (b) Split each disposal burn into segments of at most about 1.2 m/s with pre-biased wheels and a magnetorquer dump between segments; about 29 segments for the whole disposal, each followed by an estimated 2.9 h of dumping [ESTIMATE: scaled from the dump rate measured in `aocs.yaml`], so the disposal takes several days of operations instead of six burns. (c) Larger wheels, or a thruster gimbal or second thruster for torque balance, which are design changes beyond this module. Option (a) is the engineering fix and (b) the operational fallback; they combine, since even 1 mm of offset leaves a 5.72 m/s burn at twice the authority. *Owner:* S5 with S4, *Attitude Determination and Control*, which owns the wheel sizing; O1 for the disposal card. *Status:* closed on 4 December 2026 by the change to the iodine thruster, whose arcs store 4.8 mN m s each; S4's companion finding S4-DR-05 closes with it.

**Software.** Arming was a two-step sequence, kept unchanged for the iodine thruster: `PROP_SET_BURN` loads the burn, and `PROP_ARM` with the code 0xA5C3 within 300 s arms it (`prop.yaml` arm_code, arm_window_s). The former module refused to arm unless nine interlocks held, each with its own failure code and bit in `prop.arm_inhibit_mask` (0x0B15): catalyst bed at or above 180 °C, tank pressure between 6 and 24 bar, at least 5 g of propellant, AOCS mode NOMINAL, FINE_POINT or INERTIAL, attitude error below 2°, battery state of charge at least 45 %, spacecraft phase NOMINAL or later, not in eclipse, and a latch branch open. During a burn, the on-board software aborted on attitude error above 2°, tank pressure below 4 bar, catalyst bed above 350 °C or burn time above 300 s, and the S19 event-action rules closed both latch branches if a leak was detected (`prop_isolate_on_leak`, now retired). Two aborts latch an inhibit that only the ground can clear. Chapter 9, Table 9.5, gives the iodine thruster's interlocks; S7, *Flight Software*, implements the logic and Chapter 16 verifies it.

**Tank pressure and temperature.** The former configuration's pressures were given at one temperature, which it did not state. Gas pressure rises with temperature, and the liquid expands into the ullage as it warms, which raises the pressure further.

**Worked example 13.4 — Tank pressure in hot and cold cases.**

*Inputs.* 22.0 bar set at 20 °C [ASSUMPTION: loading temperature]; 322.6 cm³ of liquid and 237.4 cm³ of ullage at that temperature; volumetric expansion coefficient of LMP-103S 5 × 10⁻⁴ K⁻¹ [ASSUMPTION: no open source found; between water and methanol, which bound the blend]; tank temperatures from −10 to 60 °C.

*Method.* $P(T) = P_0 (V_{u,0}/V_u(T))(T/T_0)$, with $V_u(T) = V_t - V_p[1 + \beta (T - T_0)]$.

*Result.* Table 13.3. The pressure reaches the 24 bar arm interlock at 41.9 °C and is 24.76 bar at 50 °C.

**Table 13.3** — Former module: tank pressure at BOL against tank temperature.

| Tank temperature (°C) | −10 | 0 | 10 | 20 | 30 | 40 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| Gas only (bar) | 19.75 | 20.50 | 21.25 | 22.00 | 22.75 | 23.50 | 24.25 | 25.00 |
| With liquid expansion (bar) | 19.35 | 20.22 | 21.11 | 22.00 | 22.91 | 23.82 | 24.76 | 25.70 |

*[Source: `analysis/ch13_blowdown.py`]*

*Sanity check.* The gas-only row is Charles's law, 22.0 × 323.15/293.15 = 24.25 bar at 50 °C. The liquid term adds 0.5 bar at 50 °C, about a fifth of the thermal rise, because the liquid occupies 58 % of the tank at BOL; it shrinks as the tank empties.

**Design-review finding S5-DR-11 (closed with the change of baseline; kept as a worked finding). MEOP was not defined, and a credible hot case exceeded both 22 bar and the 24 bar arm interlock.**

*Observation.* The former `prop.yaml` gave 22.0 bar at BOL and an arm interlock at 24 bar, with no temperature for either; EOSAT1_EXTENSIONS X6 proposed MEOP = 22.0 bar and noted that it might need to be 24 bar (PLAN open question 4).

*Analysis.* Worked example 13.4: if the tank is loaded at 20 °C and reaches 42 °C in orbit, the arm interlock refuses to arm; at 50 °C the pressure is 24.8 bar. The maximum tank temperature is S2's to predict, and the thermal network's propulsion node starts at 10 °C (`tcs.yaml`), so the hot case is not yet known.

*Consequence.* Two effects. Operationally, a hot module would block every burn through the tank-pressure interlock until it cooled. For verification, MEOP sets the proof and burst pressures of Chapter 16; taking 22 bar would set the proof and burst pressures 11 % below what the hot case requires.

*Options.* (a) Define MEOP as the pressure at the maximum predicted tank temperature (with S2's uncertainty margin), here 24.8 bar for a 50 °C case, and raise the arm interlock above it. (b) Load at a lower pressure, so that the hot case stays below 24 bar: loading to 21.3 bar at 20 °C keeps 50 °C at 24 bar, at the cost of about 3 % less thrust throughout. (c) Hold the tank below 40 °C by thermal design. *Owner:* S5 with S2, *Spacecraft Thermal Control*. *Status:* closed on 4 December 2026: the iodine thruster has no pressure vessel, and its reservoir holds iodine vapour at 2 to 6 kPa when heated [RAFALSKYI-2021]. The method stays the right one for any liquid or gas tank, and Chapter 16 keeps its verification consequence as a worked example.

### 13.6.4 Trade: what else could have flown EOSAT-1's 64.1 m/s?

A propulsion choice is made by trade study, against the requirement and the spacecraft's resources. When EOSAT-1's baseline was set, its requirement was 64.1 m/s (impulsive) within a 1U module, with the power of a 6U and no hydrazine. Export control was not among the criteria.

**Worked example 13.5 — Propulsion trade for EOSAT-1.**

*Inputs.* Requirement 64.14 m/s on a 12.40 kg spacecraft (the former budget of Chapter 10). Options from public datasheets: the former baseline (803 N s at 204.6 s mass-averaged, Worked example 13.1); VACCO MiPS, the largest standard unit, 250 N s at 40 s and 10 mN [VACCO-MIPS]; Busek BGT-X5, 565 N s at 222.5 s, 0.5 N, 20 W [BUSEK-BGTX5]; ENPULSION NANO R3, 5300 N s at 2500 s, 350 µN, 45 W [ENPULSION-NANO]; ThrustMe NPT30-I2-1U, up to 5500 N s, 0.8 mN at 60 W in its thrust-locked mode, taken at EOSAT-1's design specific impulse of 1165 s [THRUSTME-NPT30; RAFALSKYI-2021].

*Method.* Velocity change from each unit's total impulse by the rocket equation on 12.40 kg; impulse needed for 64.14 m/s, $I = m_0 c (1 - e^{-\Delta v/c})$; time for one 5.72 m/s burn at rated thrust.

*Result.* Table 13.4. The last two columns add the criteria that section 13.7 introduced, as a screening.

**Table 13.4** — Propulsion options for EOSAT-1's 64.1 m/s requirement, from public datasheets.

| Option | Δv from rated total impulse (m/s) | Meets 64.1 m/s | Units needed | Time for 5.72 m/s (s) | Power (W) | Controlled Goods registration in Canada if built (screening) | Export permit (screening) |
|---|---|---|---|---|---|---|---|
| Former baseline, LMP-103S blowdown | 65.8 | yes, +1.6 m/s | 0.98 | 211 at BOL thrust | 12 (preheat) | yes on the screening's reading: module, ADN and tank | listed entries (§13.7); permit position not confirmed |
| VACCO MiPS, R134a | 20.7 | no | 2.9 | 6978 | not stated | uncertain (liquid storage) | not confirmed; a US-origin unit also carries US re-export rules |
| Busek BGT-X5, ASCENT | 46.0 | no | 1.39 | 140 | 20 | yes on the screening's reading: module and propellant management | not confirmed; a US-origin unit also carries US re-export rules |
| ENPULSION NANO R3, indium FEEP | 431 | yes | 0.15 | 199 383 (2.3 days) | 45 | not confirmed | not confirmed (Canada); EU rules for an Austrian unit, handled by the seller |
| ThrustMe NPT30-I2-1U, iodine ion | 452 | yes | 0.14 | 87 230 (24.2 h) | 60 | not confirmed | not confirmed (Canada); EU rules for a French unit, handled by the seller |

*[Source: `analysis/ch13_interfaces.py`; datasheet values from [VACCO-MIPS], [BUSEK-BGTX5], [ENPULSION-NANO] as checked on 2026-12-01 and [THRUSTME-NPT30] as read on 2026-12-04; the liquid options' entries in the last two columns from [CGP-REVIEW] §3.2; every "not confirmed" entry is to be confirmed against the documents named in section 13.7]*

*Sanity check.* The Δv values agree with Chapter 12's Problem 12.6, computed by the same rocket equation independently, and the former baseline agrees with Worked example 13.1.

On volume and thrust the table supported the monopropellant. Cold gas cannot reach the requirement in 1U. A single BGT-X5 delivers 72 % of it; ASCENT's higher density would close the gap in a custom tank of EOSAT-1's size, so the choice between the two green propellants rested on heritage, preheat power and supplier. The two electric units carry six to seven times the needed impulse but turn each 5.72 m/s into a day or more of thrust and need 45 to 60 W while firing. The last two columns change the ranking. On the screening's reading every liquid option with propellant management would be a controlled good. The two solid-propellant electric thrusters are not described by the entries that catch the liquid modules, and their own status under the schedule and the export list is not confirmed (section 13.7). Chapter 14 shows what EOSAT-1 looks like with the iodine unit. A trade study for a flight decision would add mass, volume, cost, schedule, heritage and supplier data and weight them; Problem 13.3 and Chapter 14 extend it.

---

## 13.7 Why EOSAT-1 changed its propulsion: controlled goods

This section states an engineering reading of Canadian controlled-goods and export rules. The notice at the front of the book applies to it: the reading is not legal advice, and a project confirms it with the Controlled Goods Program and its institution's export control office before acting.

A screening of the whole C2O platform against Canada's controlled-goods regime, made in December 2026, found one design choice that would cross the line if anyone built to it: EOSAT-1's monopropellant module [CGP-REVIEW]. L1, *Space Law, Licensing and Export Control*, Chapter 8, sets out the law and classifies EOSAT-1; this section gives the propulsion engineer's part of the argument.

The Controlled Goods Program applies to the goods listed in the schedule to the *Defence Production Act*, which brings in parts of Canada's Export Control List. On the screening's plain reading, three items of the former module would be controlled goods [CGP-REVIEW, §§1, 3.2]:

1. **The propulsion system.** Export Control List item 1-9.A.5 covers liquid rocket propulsion systems containing any of the components of 1-9.A.6, and 1-9.A.6.f covers propellant storage using capillary containment or positive expulsion. The entry has no size or thrust threshold. A blowdown tank with a diaphragm (EXTENSION X8) meets it, and a surface-tension device, the alternative of finding S5-DR-13, falls under the same entry.
2. **The propellant.** ADN is listed in Group 6 (6-4.C.4.b.2) and is kept in the schedule; LMP-103S is a blend containing it, and the cautious reading treats the blend as covered. Hydrazine, MMH and MON, which appear in this book as comparison options, are in the same position.
3. **The tank.** A tank specially designed for those propellants is caught by 6-3.A.8 as the schedule modifies it.

Nothing physical existed, so there was no breach, but a textbook that presents such a module as its reference design invites a university laboratory or capstone team to build one without registering. The author chose to move EOSAT-1 away from the three entries. The candidates were the two solid-propellant electric thrusters of Table 13.4, or a drag device with no thruster. An electric thruster that stores a solid has no liquid propulsion system, no propellant management device and no listed propellant, so none of the three entries describes it. The iodine gridded-ion thruster of the NPT30-I2 class was chosen, and the design note of the change lists every value that moved [EOSAT1-IODINE, §1]. HAN-based propellants such as ASCENT are excluded from the Group 6 control, but their tanks still need propellant management and fall under 1-9.A.6.f, so a BGT-X5-class module would not have avoided the problem.

Leaving those three entries does not show that an electric thruster is free of control, and questions about it remain open under separate authorities.

- **Registration under the Controlled Goods Program.** The schedule takes in item 5504 of Group 5 of the Export Control List in a form modified for domestic use. Which sub-entries of that item the domestic list keeps is set out in the program's schedule guidance [PSPC-5504], whose tables were not read for this edition.
- **An export permit.** Item 5504 points to the entries 1-9.A.4 to 1-9.A.11 of *A Guide to Canada's Export Control List* [GAC-ECL-GUIDE] for propulsion and space-related equipment, with their software and technology, for every destination other than the United States. Whether a millinewton-class electric thruster falls within those entries needs their full text. A unit bought from a French or an Austrian maker also has an export side under the European Union's dual-use regulation, which the seller handles and the buyer documents with an end-use statement.

Until those texts are read and the answers confirmed, this book records the status of both electric thrusters as not confirmed `[ASSUMPTION: to be confirmed against A Guide to Canada's Export Control List, current edition, entries 1-9.A.4 to 1-9.A.11, and the Controlled Goods Program's schedule guidance for item 5504 of Group 5]`. The design note compared the iodine unit with a threshold of the United States Munitions List [EOSAT1-IODINE, §2.2]. That list governs items and technical data of US origin; it is not the Canadian test for a French unit, and this book does not rest EOSAT-1's position on it. A team that plans to buy a thruster should treat it as permit-controlled until shown otherwise, and should put the question to the seller and to its own export control office at the first trade.

The screening is an engineering reading that the regulators have yet to confirm, and its questions to the Controlled Goods Program and the university's export control office remain open [CGP-REVIEW, §6]. On the screening's reading the published text of this book, including the worked design of section 13.6, is technology in the public domain, which the General Technology Note of the Guide releases from export control. The Controlled Goods Program's pages, as read for this edition, state no such exclusion, so whether the release carries over to the domestic schedule is not confirmed, and the university's export control office has not reviewed the reading `[ASSUMPTION: to be confirmed with the Controlled Goods Program and the university's export control office]`. An export and controlled-goods screen belongs in a propulsion trade from the first iteration, as the last two columns of Table 13.4.

---

## Verification note

The blowdown results are verified by analysis and by reproduction: the integrated capability, impulse and firing time reproduce the former configuration's figures, the tank sizing formula returns the configured tank volume, and the adiabatic limit is checked by hand. The preheat model is verified numerically (closed form against time-stepping); for a flight module it would be correlated with a thermal-vacuum preheat test, because its two parameters were estimates in the thermal network. The momentum finding is verified dimensionally and against the wheel data in `aocs.yaml`, and the same formula shows why it closes for the iodine thruster. The tank-pressure table depends on two assumptions, the loading temperature and the liquid expansion coefficient, which a propellant supplier's data and a loading procedure would replace. Delivered thrust against inlet pressure, impulse bit and catalyst-bed life are verified by hot-fire test (Chapter 16). The controlled-goods reading of section 13.7 is a screening, verified only when the Controlled Goods Program and the university's export control office answer its questions; the status of the electric thrusters is recorded as not confirmed until the Guide entries and the schedule guidance are read.

## Summary

A small chemical propulsion module chains storage, pressurisation, propellant management, isolation, conditioning, metering and conversion. In a blowdown system the pressurant shares the tank, and the blowdown ratio fixes how far pressure, thrust and specific impulse fall; EOSAT-1's former module, with a ratio of 2.36, went from 22.0 to 9.33 bar and delivered 65.8 m/s, 803 N s and 4055 s of firing. The isothermal law holds over a mission of separate burns; within a long burn the gas cools and thrust can sag by about 3 %, bounded by the adiabatic limit. Regulated systems hold pressure constant at the cost of a high-pressure bottle and a regulator whose failure is a hazard. Cold gas is simple and safe but R134a needs 5.6 times the volume of LMP-103S for the same impulse. The green monopropellants LMP-103S and ASCENT replace hydrazine on small spacecraft at the price of a hot catalyst bed: the former module's bed needed 15.5–21.6 minutes and 3.1–4.3 Wh to arm, depending on the module temperature. Inhibits must be counted in series, and parallel valve branches count as one. The worked design produced two findings, a thrust offset that put 9.5 times the wheels' storage into a single disposal burn (S5-DR-10) and an undefined MEOP that let a 42 °C tank reach the 24 bar arm interlock (S5-DR-11); both closed when EOSAT-1 moved to an iodine electric thruster, because on the screening's reading a liquid module with propellant management, its ADN propellant and its tank would be controlled goods in Canada. The electric thruster's own controlled-goods and export status is not confirmed.

## Problems

**13.1** *Tank sizing.* Size a blowdown tank for 0.500 kg of LMP-103S at a blowdown ratio of 3. Give the tank volume and the initial ullage.

**13.2** *Adiabatic against isothermal.* Compute the former EOSAT-1 module's end-of-blowdown pressure if the whole load were expelled adiabatically, and the gas temperature at the end, starting from 22.0 bar and 20 °C. Compare with the isothermal value.

**13.3** *Cold-gas system mass.* What mass and volume of R134a (40 s, 1210 kg/m³) would give EOSAT-1, at 12.0 kg dry, the former 64.14 m/s requirement? What total impulse is that?

**13.4** *Preheat energy budget (former module).* Six disposal burns each need a 20-minute preheat at 12 W. What energy is that, as a fraction of the 100 Wh battery? How long does one preheat take if the module is at −10 °C?

**13.5** *MEOP.* Using the method of Worked example 13.4, compute the BOL tank pressure at 45 °C, with and without liquid expansion.

**13.6** *Slosh frequency.* Estimate the first slosh frequency of the former module's propellant under BOL thrust with the pendulum model, taking the pendulum length as half the radius of a sphere of 560 cm³.

**13.7** *Allowed thrust offset.* What thrust offset would have let the former planner's 0.85 m/s default burn fit within the 36.7 mN m s X/Y wheel authority at 12.40 kg, without pre-biasing?

**13.8** *Pressurant choice.* How much pressurant mass would helium save over nitrogen in the former module's tank at the same pressure, volume and temperature? Why might a designer still choose nitrogen?

**13.9** *Loading more propellant.* If the former module's tank were loaded so that its end-of-blowdown pressure equalled the 6 bar arm interlock, what propellant mass would it hold and what capability would that give at 208 s mean specific impulse? What would that do to the mass status of the series baseline?

## Answers

**13.1** Propellant 403.2 cm³; tank 604.8 cm³; ullage 201.6 cm³.

**13.2** Adiabatic 6.62 bar and −65 °C, against 9.33 bar isothermal.

**13.3** 2.13 kg, 1.76 L, 836 N s.

**13.4** 24 Wh, 24 % of the battery; 21.6 min from a −10 °C module.

**13.5** 23.88 bar gas only; 24.29 bar with liquid expansion.

**13.6** Acceleration 0.0266 m/s², pendulum length 25.6 mm, 0.16 Hz (period 6.2 s).

**13.7** 3.49 mm.

**13.8** Nitrogen 6.00 g, helium 0.86 g; saving 5.1 g. Nitrogen leaks and permeates less through seals and diaphragms than helium, which matters over a multi-year mission.

**13.9** 0.505 kg; 84.1 m/s, a gain of 17.2 m/s; wet mass 12.51 kg, further above the 12.00 kg CDS 6U figure (series baseline mass status).

*[Source: `analysis/ch13_problems.py`]*

## References

- [BUSEK-BGTX5] Busek, *BGT-X5 Monoprop*, product page, checked 2026-12-01.
- [CDS-14.1] Cal Poly CubeSat Program, *CubeSat Design Specification (1U–12U)*, CP-CDS-R14.1, February 2022.
- [ECAPS-1N] Bradford ECAPS, *1N HPGP Thruster*, product page, checked 2026-12-01.
- [ECAPS-100mN] Bradford ECAPS, *100mN HPGP Thruster*, product page, checked 2026-12-01.
- [CGP-REVIEW] *Controlled goods and export control screening of C2O*, `docs/compliance/CGP_EXPORT_REVIEW.md`, 4 December 2026 (an engineering screening, not a legal determination).
- [EOSAT1-IODINE] *EOSAT-1 propulsion baseline: iodine gridded-ion thruster*, design note, `docs/compliance/EOSAT1_IODINE_BASELINE.md`, 4 December 2026.
- [ECSS-E-35] ECSS, *Propulsion general requirements*, ECSS-E-ST-35C Rev.1, 6 March 2009.
- [ECSS-E-35-01] ECSS, *Liquid and electric propulsion for spacecraft*, ECSS-E-ST-35-01C, 15 November 2008.
- [ECSS-E-32-02] ECSS, *Structural design and verification of pressurized hardware*, ECSS-E-ST-32-02C Rev.2, 15 October 2025.
- [ENPULSION-NANO] ENPULSION, *NANO R3 datasheet*, DAT-00007_1.00, 2026.
- [GAC-ECL-GUIDE] Global Affairs Canada, *A Guide to Canada's Export Control List*; the entries 1-9.A.4 to 1-9.A.11 are to be read in the edition in force.
- [GPIM] NASA, *Green Propellant Infusion Mission (GPIM)*, mission page.
- [MASSE-2015] Masse, R. K., Spores, R. A., Allen, M., Kimbrel, S. and McLean, C., "Enabling High Performance Green Propulsion for SmallSats", 29th Annual AIAA/USU Conference on Small Satellites, 2015.
- [PSPC-5504] Public Services and Procurement Canada, Controlled Goods Program, *Item 5504 of Group 5: schedule guidance* (page modified 26 November 2026; guidance tables not read for this edition).
- [RAFALSKYI-2021] Rafalskyi, D. et al., "In-orbit demonstration of an iodine electric propulsion system", *Nature* 599, 411–415, 2021, DOI 10.1038/s41586-021-04015-y (open access).
- [SPORES-2014] Spores, R. A., Masse, R., Kimbrel, S. and McLean, C., "GPIM AF-M315E Propulsion System", AIAA/ASME/SAE/ASEE Joint Propulsion Conference, 2014.
- [SST-SOA-4] NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 4 "In-Space Propulsion", 2026.
- [THRUSTME-NPT30] ThrustMe, *NPT30-I2: Smart Iodine Electric Propulsion System*, product brochure, © 2021, read 2026-12-04.
- [TUMMALA-2017] Tummala, A. R. and Dutta, A., "An Overview of Cube-Satellite Propulsion Technologies and Trends", *Aerospace* 4(4), 58, 2017.
- [VACCO-MIPS] VACCO Industries, *Standard Micro-Propulsion System (MiPS)*.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `tcs.yaml`, `aocs.yaml`, `eps.yaml`, `monitoring/s19_rules.yaml` and simulator model `prop_basic.py`, as of commit 300f32c for the former module (values in `analysis/ch09_common.py`) and as of 4 December 2026 for the iodine thruster.
- L1, *Space Law, Licensing and Export Control*, Chapter 8.
