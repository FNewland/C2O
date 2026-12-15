# Chapter 9 — Pressure Systems and Propellants

> **Recommended background.** SpaceX *Rideshare Payload User's Guide* v11, sections 4.1.9–4.1.11, 4.3, 5.5, 6.8 and 11.2 [SXRPUG]; CubeSat Design Specification Rev. 14.1, requirements 2.1.3, 2.1.4 and 2.1.6 [CDS14]; ECSS-E-ST-32-02C (pressurised hardware) [E3202] and NASA-STD-5001 [NSTD5001] for the ECSS and NASA treatment of the same hardware. Chapter 7 introduced hazard reports and fault tolerance; Chapter 10 counts the inhibits on the propellant path; S5, *Orbit Determination, Control and Propulsion*, owns the design of EOSAT-1's propulsion module, and S2, *Spacecraft Thermal Control*, owns the temperatures this chapter uses.

A propulsion system is the one part of a CubeSat that is dangerous while it sits on the ground. A battery can be inhibited and a transmitter switched off, but a tank pressurised at the developer's facility stays pressurised through shipping, integration, encapsulation and the climb to orbit, beside people and beside other customers' spacecraft. The launch provider therefore wants to know three things about it before anything else: how high the pressure can go, how much energy is stored behind the tank wall, and what evidence shows that the wall will hold. This chapter teaches how to answer those questions for a blowdown monopropellant system. It derives the maximum expected operating pressure (MEOP) of a tank whose ullage is compressed by expanding liquid as it warms, computes the stored energy of the pressurant by three routes, classifies the system against the rideshare thresholds, applies the design and test factors, and plans the leak tests and the fuelling at the launch site. The EOSAT-1 worked example takes the 560 cm³ tank of `prop.yaml` from loading to separation and finds that the extension temperature on which its MEOP rests is lower than the hot boundary the launch provider publishes, a design-review finding the chapter carries through to its options.

> **EOSAT-1's propulsion since 4 December 2026.** EOSAT-1 now carries an iodine gridded-ion thruster whose 0.378 kg of iodine is a solid; its vapour pressure is 12.1 kPa even at the 113.7 °C melting point, so EOSAT-1 has no pressure vessel and no pressure system to declare, and its safety data package declares the iodine as a hazardous material instead (S5 Chapter 16). This chapter keeps the former LMP-103S blowdown module (560 cm³, 22.0 bar, 0.400 kg) as its worked example, with the values held as constants in `analysis/_former_prop.py`, because a CubeSat with chemical propulsion meets every step of it.

## Learning objectives

By the end of this chapter, you will be able to:

1. Derive the MEOP of a blowdown tank from its load conditions, including the ullage compression caused by thermal expansion of the liquid, and state which temperature case sets it
2. Compute the stored energy of a pressurant by isentropic expansion and bound it by the isothermal and expansion-to-vacuum cases
3. Classify a pressurised item as a pressure vessel, a pressure system or other pressurised equipment against a launch provider's thresholds, and identify which criterion decides
4. Apply the design and test factors of a launch provider to a vessel, its valves and its lines, and list the qualification and acceptance evidence that goes with them
5. Plan the leak tests and the launch-site fuelling of a green monopropellant system, including the leak budget a test criterion implies

---

## 9.1 Pressure as stored energy

### 9.1.1 What the launch provider is protecting

A pressurised system on a rideshare can hurt its surroundings in four ways. The vessel can burst, releasing the pressurant's energy as a blast and throwing fragments. A line, fitting or valve can fail and release gas or propellant into the fairing or the processing hall. Propellant can be released by an inadvertent valve opening. And a system that is fully intact can still leak slowly, contaminating optics on a neighbouring payload or changing the pressure the customer's own analysis relied on. The first two are structural failures, which design factors and proof testing address. The third is a control failure, which inhibits address (Chapter 10). The fourth is a workmanship failure, which leak testing addresses. The launch provider's requirements fall into those groups, and a customer's pressure-system file should follow the same structure, because the reviewer reading it will.

The rideshare guide puts the boundary of its concern at the time the payload is delivered and keeps it there until deployment. The pressurisation state of a vessel must not change between mating to launch-vehicle hardware and deployment, and any change from the as-loaded condition caused by the thermal environment must be included in the MEOP analysis [SXRPUG 5.5.2.2]. A customer cannot vent, top up or regulate the tank once it is on the launcher. Every pressure the tank will see between loading and separation therefore has to be predicted from the loading conditions and the temperature history, which is the subject of §9.2.

*[Source: SpaceX Rideshare Payload User's Guide v11, section 5.5.2.2]*

### 9.1.2 The energy in a compressed gas

The energy released when a gas-filled vessel bursts depends on how fast the gas expands compared with how fast it exchanges heat. A burst is fast, so the standard estimate takes the expansion as adiabatic and reversible (isentropic) from the vessel pressure $p$ down to ambient pressure $p_a$. For an ideal gas with ratio of specific heats $\gamma$, the work done on the surroundings by a gas of initial volume $V$ is

$$W = \int_{V}^{V_a} p\,dV, \qquad p V^{\gamma} = \mathrm{const}.$$

Integrating between the two states gives $W = (pV - p_a V_a)/(\gamma - 1)$, and substituting $V_a = V (p/p_a)^{1/\gamma}$ gives the isentropic stored energy

$$E_s = \frac{pV}{\gamma - 1}\left[1 - \left(\frac{p_a}{p}\right)^{(\gamma-1)/\gamma}\right].$$

Limiting cases bound it from above. If the gas expanded slowly enough to stay at its initial temperature, the work would be the isothermal value

$$E_T = pV \ln\frac{p}{p_a},$$

which is always larger than $E_s$, because heat flowing in from the surroundings keeps the pressure up through the expansion. If instead the gas expanded isentropically into a vacuum, the bracket in $E_s$ becomes one:

$$E_v = \frac{pV}{\gamma - 1}.$$

$E_v$ is the internal energy of the gas above absolute zero; it overstates the blast in air but is the right limit for a vessel that fails on orbit. The three formulas share the product $pV$, so the stored energy of a small CubeSat tank is set by the ullage volume as much as by the pressure. A tank that is mostly liquid stores little pneumatic energy even at high pressure, because liquids are nearly incompressible and give back almost nothing when the wall fails.

The choice of pressurant enters through $\gamma$. Helium ($\gamma = 1.66$) stores less energy than nitrogen ($\gamma = 1.40$) at the same $p$ and $V$, by about a quarter at EOSAT-1's conditions (§9.7). Nitrogen is therefore the conservative assumption when a design has not yet fixed its pressurant, and EOSAT-1's extension X3 adopts it for that reason [EXTENSION X3].

The rideshare guide counts chemical energy as well as pneumatic energy when it applies its 20 000 J threshold [SXRPUG 5.5.2]. For a tank of monopropellant the chemical term dwarfs the pneumatic one. A lower bound for EOSAT-1 needs nothing beyond the configuration: the exhaust kinetic energy of the whole load at the mean specific impulse of `prop.yaml` (208 s) is $\tfrac{1}{2} m_p (g_0 I_{sp})^2 = 0.832$ MJ, which is 42 times the threshold, and the chemical energy released by decomposition is larger still because the nozzle does not convert all of it into jet power. Section 9.3 returns to what this means for classification.

*[Source: analysis/ch09_pressure.py, E_chem_lower_bound; former module values held in analysis/_former_prop.py (prop.yaml before 4 December 2026: isp_bol_s 220, isp_eol_s 196, propellant_mass_kg 0.400)]*

---

## 9.2 MEOP for a blowdown tank

### 9.2.1 Definition

The maximum expected operating pressure is the highest pressure the pressurised item is expected to reach in the conditions it will meet, including the effects of temperature, without any failure of the system. The rideshare guide asks for the MEOP of every pressurised component for both the flight and the ground cases, together with valve set points and relief sizing [SXRPUG 6.8.1]. Every factor in §9.4 multiplies MEOP, so an MEOP that is set too low reduces every margin in the file without anyone noticing. An MEOP set too high costs tank mass and makes proof testing harder. The work of this section is to find the right temperature and the right model.

### 9.2.2 Ullage compression in a warming tank

The former EOSAT-1 tank is a blowdown tank: the propellant and its pressurant gas share one vessel, with a diaphragm or propellant management device between them, and no regulator. When the tank warms, two things raise the pressure. The gas in the ullage warms, and the liquid expands into the ullage and compresses the gas. The first effect is Charles' law; the second needs the liquid's volumetric expansion coefficient $\beta$.

Let the tank of volume $V_t$ be loaded at temperature $T_0$ with propellant of mass $m_p$ and density $\rho$ (at $T_0$), and pressurised to $p_0$. The ullage volume at temperature $T$ is

$$V_u(T) = V_t - \frac{m_p}{\rho}\left[1 + \beta (T - T_0)\right].$$

The gas mass is fixed, so the ideal-gas law gives the ullage pressure

$$p(T) = p_0 \,\frac{V_u(T_0)}{V_u(T)}\,\frac{T}{T_0}.$$

The tank wall also expands with temperature and with pressure, which lowers $p(T)$ slightly; neglecting it is conservative. The vapour pressure of the propellant adds a small partial pressure that depends on the propellant; for a propellant whose vapour pressure is significant at the hot case it must be added, and the propellant data sheet is the source.

Differentiating $\ln p$ with respect to $T$ shows how fast the pressure climbs:

$$\frac{1}{p}\frac{dp}{dT} = \frac{1}{T} + \frac{m_p \beta / \rho}{V_u(T)}.$$

The first term is the gas alone. The second is the liquid's contribution, and it grows as the ullage shrinks: a tank loaded nearly full becomes much stiffer, and in the limit of no ullage the pressure rise is set by the bulk modulus of the liquid and the compliance of the tank, which is the hydraulic-lock case every loading procedure must avoid. For EOSAT-1 the liquid term adds about 30 % to the gas-only slope at 50 °C (0.098 bar/K against 0.075 bar/K), which is enough to move MEOP by 0.61 bar.

*[Source: analysis/ch09_pressure.py, dp_dT_at_50C and dp_dT_gas_only]*

![Figure 9.1](figures/out/fig_v2_09_1_meop.png)

**Figure 9.1** — Former EOSAT-1 tank pressure against tank temperature for four propellant loads, all pressurised to 22.0 bar at 20 °C. The heavy line is the former module's 0.400 kg load. Vertical lines mark the maximum ground processing temperature, the X3 hot case and the hot conductive boundary temperature of the rideshare guide; horizontal lines mark the propulsion arm interlock and the MCS red limit on parameter 0x0B01.

*[Source: analysis/ch09_pressure.py; figures/scripts/fig_v2_09_1_meop.py; analysis/_former_prop.py (former prop.yaml); mcs/limits.yaml]*

Figure 9.1 shows two features of the model that a design team should know before it argues about a degree or two of hot case. The curves for different loads cross at the loading point and diverge slowly: between 0.30 kg and 0.45 kg the MEOP at 50 °C moves by less than half a bar, because at these fill fractions the gas term dominates. And the curves are close to straight over the range that matters, at roughly 0.1 bar per kelvin, so each degree of uncertainty in the hot case costs about 0.1 bar of MEOP. The second feature matters more than the first.

### 9.2.3 Which temperature sets MEOP

MEOP is set by the hottest tank temperature between loading and separation. Finding that temperature is a thermal analysis that S2 owns; the launch interface supplies its boundary conditions. The rideshare guide gives four of them.

- **Ground processing.** Spacecraft processing, transport and the encapsulated period are held at 15–25 °C under facility control, with transport and the pad allowed to reach 30 °C, for a total of about 90 days [SXRPUG Table 4-12]. Conditioned air is disconnected for 30–60 minutes during moves.
- **Ascent inside the fairing.** The fairing's radiative temperature seen by the payload follows a published maximum profile, with fairing emissivity about 0.9 [SXRPUG 4.1.9].
- **Fairing separation.** Free molecular heating peaks below 3 500 W/m² at fairing separation and becomes negligible within a few minutes [SXRPUG 4.1.10].
- **Conductive boundary.** From liftoff to deployment the hot boundary temperature at the payload's mechanical interface rises from 40 °C at liftoff to 55 °C at 2 000 s and 69 °C from 3 000 s to 7 200 s, with conductance up to 7.7 W/°C; the guide states that these values are not to be taken as enveloping the payload's own temperatures [SXRPUG 4.1.11, Table 4-11].

For a CubeSat the mechanical interface is the dispenser's mount, and the tank sits inside the spacecraft, inside the dispenser. Its temperature lags the boundary by a time constant set by the dispenser's conductance, the spacecraft's thermal mass and the radiative coupling between them, and it depends on when in the deployment sequence the spacecraft leaves. A spacecraft deployed 20 minutes after liftoff and one deployed after 90 minutes see different boundary histories. None of this can be resolved by the launch-interface engineer alone: the deployment time comes from the mission integration analysis and the transfer through the dispenser from S2's model with the dispenser provider's data. What the launch-interface engineer can do is ask the right question early, state the boundary that bounds the answer, and make sure the MEOP in the file is argued from a temperature that someone has checked.

*[Source: SpaceX Rideshare Payload User's Guide v11, Tables 4-11 and 4-12, sections 4.1.9–4.1.11]*

---

## 9.3 Classification: pressure vessels, pressure systems, other pressurised equipment

Launch providers classify pressurised items because the evidence they demand rises with the hazard. The rideshare guide uses three classes [SXRPUG 5.5.2–5.5.4]:

- a **pressure vessel** is any system holding more than 20 000 J of stored energy, pneumatic and chemical, *or* with an MEOP above 100 psid (6.9 bar differential). The two criteria are joined by OR, so meeting either one makes the item a vessel. Large sealed containers at atmospheric pressure on the ground become vessels if the 1 atm differential they see on orbit takes them past the energy threshold;
- a **pressure system** is anything intended to be pressurised that does not meet the vessel definition, including the valves, fittings and lines downstream of a vessel that can see pressure between delivery and deployment;
- **other pressurised equipment and sealed containers** covers items that may become pressurised without being intended as pressure hardware, for example batteries, cryostats and sealed boxes that see 1 atm differential on orbit. If such a container cannot be pressurised in test, a vacuum test is required.

The 100 psid line is low. It corresponds to 7.91 bar absolute at sea level, a pressure most propulsion tanks exceed at loading. The energy line is high by comparison: the former EOSAT-1 tank's 231.6 cm³ ullage would need about 421 bar of nitrogen to hold 20 000 J of pneumatic energy, as Figure 9.2 shows. For a small blowdown tank, then, the pressure criterion decides the classification and the energy criterion never comes into play. The guide's inclusion of chemical energy in the 20 000 J test would decide it a second time for any tank carrying propellant, since the lower bound of §9.1.2 is 42 times the threshold. Either way, EOSAT-1's tank is a pressure vessel, and a customer gains nothing by negotiating the classification.

![Figure 9.2](figures/out/fig_v2_09_2_energy.png)

**Figure 9.2** — Stored pneumatic energy of EOSAT-1's ullage (231.6 cm³, at 50 °C) against pressure: isentropic expansion to 1 atm for nitrogen and helium, the isothermal upper bound and expansion to vacuum, with the 20 000 J and 100 psid thresholds of the rideshare guide. The point is EOSAT-1 at its X3 MEOP.

*[Source: analysis/ch09_pressure.py; figures/scripts/fig_v2_09_2_energy.py; SpaceX Rideshare Payload User's Guide v11, section 5.5.2]*

The guide sorts vessels further into five construction types: all-metallic (Type 1), metallic liner with composite hoop overwrap (Type 2), metallic liner with full composite overwrap (Type 3), non-metallic liner with full overwrap (Type 4) and all-composite (Type 5). Types 1–3 are preferred and Types 4 and 5 discouraged, each type is designed to its own AIAA standard, and hypergols and oxidisers are prohibited in Types 4 and 5 [SXRPUG Table 5-7, 5.5.5]. For non-DOT vessels, which every CubeSat propulsion tank is, the guide adds a list of prohibitions and conditions: no Type 2–5 tank in which non-pressure loads exceed 15 % of the maximum combined flight stress (the 15 % rule), no tank that needs pressure to carry structural load, no bimetallic welded joints, no additively manufactured tanks without specific approval, and a contingency relief valve set 10 % above MEOP on any vessel that has a means of exceeding MEOP from ground operations to deployment [SXRPUG 5.5.2.2].

The relief-valve clause deserves a careful reading. A blowdown tank has no pressurant source on board after loading, so its only route above MEOP is a temperature above the MEOP case. If the MEOP analysis bounds the temperature, the tank has no means of exceeding MEOP and needs no relief valve. If the analysis does not bound it, the relief valve becomes a requirement, and a relief valve on a propellant tank is a release path of its own that must be counted in Chapter 10's inhibit analysis. The temperature argument of §9.2.3 therefore decides a hardware question as well as a margin.

ECSS treats the same hardware in ECSS-E-ST-32-02C, whose Rev. 2 of October 2025 supersedes the 2008 issue; its scope covers pressure vessels, pressurised structures and pressure components such as valves, lines and fittings [E3202]. NASA's factors for structures and pressurised hardware are in NASA-STD-5001 [NSTD5001]. A CubeSat team flying on a commercial rideshare designs to the factors in its launch contract, which for EOSAT-1 are those of the rideshare guide; the ECSS and NASA documents are where the reasoning behind such factors is written down.

*[Source: SpaceX Rideshare Payload User's Guide v11, Table 5-7 and sections 5.5.2–5.5.5; ECSS-E-ST-32-02C landing page]*

---

## 9.4 Design and test factors

A factor of safety separates the load a part is expected to see from the load it is designed to carry; a test factor separates the expected load from the load the part is shown to carry in test. For pressure hardware both are written as multiples of MEOP. Table 9.1 re-tabulates the factors of the rideshare guide for the items in EOSAT-1's propulsion module and applies them to its MEOP.

**Table 9.1** — Design and test factors for EOSAT-1's pressure hardware under the SpaceX rideshare guide, applied to the X3 MEOP of 24.86 bar. "Burst" for a vessel is a qualification test on a dedicated unit; "proof" is an acceptance test on the flight unit before integration.

| Item | Design factors (× MEOP) | Qualification test | Acceptance test | EOSAT-1 values (bar) |
|---|---|---|---|---|
| Tank (non-DOT pressure vessel) | yield 1.5, ultimate 2.0 | burst 2.0 × MEOP | proof 1.5 × MEOP | proof 37.3, burst 49.7 |
| Latch valves, flow-control valve, filter, transducer | yield 1.5, ultimate 2.5 | burst 2.5 × MEOP, proof 1.5 × MEOP | none | burst 62.1 |
| Lines and fittings below 1.5 in diameter | yield 1.5, ultimate 4.0 | not required | proof 1.5 × MEOP | ultimate 99.4, proof 37.3 |
| Relief valve set point, if required | 1.1 × MEOP | none | none | 27.3 |
| Integrated leak test | at MEOP, +5 %/−0 % | none | none | 24.86–26.10 |

*[Source: SpaceX Rideshare Payload User's Guide v11, Table 5-6, sections 5.5.2.2 and 6.8.4, Table 6-10; analysis/ch09_pressure.py]*

The small lines carry the highest factor, 4.0 on ultimate, because they are the parts most exposed to damage in handling and least likely to be individually tested to burst; a thin-walled 1/8 in titanium line rated for hundreds of bar meets 99.4 bar easily, and the requirement is met by specification rather than by design effort. The tank's factor of 2.0 on burst, by contrast, drives its wall thickness, and it is the number a tank vendor's qualification report must show.

The rideshare guide also states that ranges usually treat as hazardous any pressurised system operating below a 4-to-1 safety factor [SXRPUG 11.2]. The former EOSAT-1 tank, designed to 2.0, falls on the hazardous side of that line, which means its loading and any operation with it pressurised are hazardous operations needing approved procedures (§9.6). A team that hopes to avoid hazardous-operations status by choosing a heavier tank would need a burst capability of 99.4 bar at the X3 MEOP, twice that of the tank as specified.

The evidence a non-DOT vessel needs depends on whether it meets the 15 % rule [SXRPUG 6.8.3, Table 6-8]. A vessel that meets it needs a combined structural loading analysis showing that pressure provides at least 85 % of its maximum combined flight stress; qualification by proof, vibration, pressure cycling, leak, burst and inspection; and acceptance by proof, leak and inspection. A vessel that does not meet it must also be vibration-qualified while pressurised to 1.25 × MEOP in a flight-like mounting, or analysed with MEOP replaced by its qualified burst capability. A small titanium propellant tank bolted to a CubeSat structure through a compliant bracket meets the 15 % rule easily, because launch accelerations on a few hundred grams of liquid and metal produce small stresses beside a 25 bar hoop stress. The analysis still has to be written, with the quasi-static design loads of 10 g axial and 17 g lateral for a CubeSat dispenser (Chapter 3).

*[Source: SpaceX Rideshare Payload User's Guide v11, sections 6.8.3 and 11.2, Table 6-8]*

---

## 9.5 Propellants on a rideshare: toxicity, compatibility, loading

### 9.5.1 What the propellant choice changes at the launch site

EOSAT-1 carries 0.400 kg of an ammonium dinitramide (ADN) based monopropellant of the LMP-103S class (`prop.yaml propellant`), decomposed on a catalyst bed preheated to at least 180 °C before arming is allowed (`interlocks.catbed_min_c`). Propellants of this family were developed to replace hydrazine with a lower handling hazard and higher density-specific impulse. For the launch interface, the propellant decides four things: whether the range treats loading as a toxic operation needing protective equipment and a cleared area, which materials may touch it, how it is shipped, and how it behaves in the tank during the up-to-90-day processing period of Table 4-12 in the rideshare guide. The propellant vendor's safety data sheet and compatibility data are the sources for all four; the launch provider applies its own restrictions on top.

The rideshare guide's restrictions are short [SXRPUG 5.5.5]. It accepts material compatibility shown against two industry guidebooks, prohibits hypergolic propellants and all oxidisers in Type 4 and 5 vessels, prohibits titanium in contact with nitrogen tetroxide, prohibits bimetallic welded joints, and prohibits cryogenic propellants that need loading after encapsulation. None of these bars EOSAT-1's choice of a non-hypergolic monopropellant in an all-metal titanium tank (X3), provided the compatibility of every wetted material is shown. Where the guide becomes specific is hydrogen peroxide (HTP), which self-pressurises as it decomposes: an HTP tank's MEOP must envelope the pressure after 90 days of decomposition at the storage temperature profile, it must have a liquid-side relief set no more than 10 % above MEOP, and its pressure must be monitored for 72 hours after fuelling at least every 12 hours [SXRPUG 5.5.6, 6.8.2]. The HTP rules are a useful model of what a launch provider asks when a propellant's state changes in storage. A team using any propellant should ask the same question of its own: does anything in the tank produce gas, absorb gas or change volume over 90 days at 15–30 °C, and is that change inside the MEOP analysis?

*[Source: subsystems/prop.yaml; SpaceX Rideshare Payload User's Guide v11, sections 5.5.5, 5.5.6 and 6.8.2]*

### 9.5.2 Fuelled at home or fuelled at the launch site

A CubeSat team has two places to load its propellant: its own facility (or a propulsion vendor's) before shipping, or the launch site after arrival. The rideshare guide offers launch-site fuelling as an optional service with one extra day of processing, makes the customer responsible for bringing its own propellant, pressurant and consumables, for providing hazardous procedures and a ground operations plan for the range safety authority to approve, for disposing of hazardous waste and for decontaminating its own ground equipment [SXRPUG 9.5.3, App. I].

Fuelling before shipping moves the hazard from the launch site to the road and the air. A fuelled, pressurised spacecraft is shipped as dangerous goods under rules that depend on the propellant's transport classification, and arrives ready to integrate. Launch-site fuelling keeps the spacecraft inert in transit at the cost of shipping propellant and loading equipment separately, training a fuelling crew and fitting a hazardous operation into a campaign measured in days. Most CubeSat propulsion vendors deliver their modules fuelled and sealed, which turns the question into one about the vendor's transport approvals and the module's sealing. Either way the pressurisation state is fixed once the spacecraft is mated to launch-vehicle hardware, and the MEOP analysis starts from the loading conditions wherever the loading happened.

---

## 9.6 Leak testing and the launch-site fuelling sequence

### 9.6.1 Leak tests the provider requires

The rideshare guide requires two kinds of leak test [SXRPUG 6.8.3, 6.8.4]. A pressure vessel on its own must be shown bubble-tight, by submersion in water with continuous video of the surface and each fitting for at least an hour, or in a vacuum chamber with helium at the required pressure, where the reading must stay below 1 × 10⁻⁴ standard cubic centimetres per second (sccs) of helium. The test gas is helium if the flight gas is helium; otherwise nitrogen is allowed for a liquid or a heavier gas. The fully integrated propulsion system must be leak-tested again after the environmental tests of the integrated payload, by a snoop test of every fitting, by the vacuum-chamber method, or (for inert pressurants only) by a helium sniffer. All of these run at MEOP with a tolerance of +5 %/−0 %, which for the former EOSAT-1 tank was 24.86–26.10 bar. The iodine thruster has no pressure vessel, and none of these tests applies to it.

### 9.6.2 What a leak criterion means for the mission

A leak criterion is a pass mark, and it is worth asking what a tank that only just passed would do to the mission. The former EOSAT-1 tank's ullage held 0.2143 mol of gas at loading, which is 6.0 g of nitrogen. A leak of 1 × 10⁻⁴ sccs sustained for the 90-day processing period passes 778 scc of gas at standard conditions. If nitrogen escaped at the helium test rate, that would be 16.2 % of the pressurant. Through a leak small enough to be in molecular flow, nitrogen escapes more slowly than helium in proportion to the square root of the molecular mass ratio, a factor of 0.378, which gives 6.1 % of the pressurant or a pressure drop of 1.35 bar at 20 °C over 90 days.

*[Source: analysis/ch09_pressure.py, leak_90d_*; SpaceX Rideshare Payload User's Guide v11, Tables 4-12, 6-9 and 6-10]*

Neither number is a prediction: a leak at the criterion is the worst tank the test lets through, and leak rates depend on pressure, temperature and the leak's geometry. The calculation shows that a tank at the pass mark could arrive in orbit more than a bar soft. For the former module that mattered in two places. Its blowdown budget (the `prop.yaml` values kept in `analysis/_former_prop.py`) assumed 22.0 bar at loading and 9.33 bar at depletion, and its arm interlock refused to arm below 6.0 bar; a tank that started low would have reached that floor earlier and delivered less of its 65.8 m/s capability. And the operations team would have used the first tank-pressure reading after separation as a leak check (§9.8), which works only if the team knows what a sound tank should read. A team that wants margin specifies a leak rate tighter than the launch provider's, measures the actual rate at acceptance, and carries the measured value into the operations handbook.

### 9.6.3 A fuelling sequence and its controls

Whether at a vendor or at the launch site, the loading of a monopropellant blowdown tank follows the same logical sequence. The list below is generic; the approved hazardous procedure for a specific system, written to the range's format and reviewed by the range safety authority [SXRPUG 9.5.3, 11.2], is the controlling document. EOSAT-1's iodine thruster arrives loaded by its supplier and needs none of these steps (Chapter 12); the sequence applies to a liquid system such as the former module.

1. **Pre-conditions.** Area cleared and controlled; protective equipment and spill kit present; tank, lines and valves leak-tested and dry; all electrical inhibits in place and the propulsion line unpowered; propellant temperature and lot recorded.
2. **Evacuate.** Pull vacuum on the propellant side through the fill valve to remove air and moisture, and hold to confirm tightness.
3. **Load propellant.** Transfer the propellant by mass, weighing the spacecraft or the supply vessel before and after. The loaded mass is a configuration item: it sets the ullage and hence MEOP (Figure 9.1 shows the sensitivity, about 0.08 bar per 20 g).
4. **Close and cap the fill valve.** Torque, secondary seal or cap, and lock wire per the drawing; photograph.
5. **Pressurise.** Bring the gas side to the loading pressure with the specified pressurant at a recorded temperature. Here, the pair (pressure, temperature) is the starting point of every later MEOP calculation, and it must be measured with calibrated instruments and written into the log.
6. **Close and cap the gas fill valve.** As step 4.
7. **Leak check** the fill and drain valves and every fitting disturbed since the last integrated leak test.
8. **Record** final mass, loading pressure and temperature, fill-valve configuration and photographs in the data package that goes to the launch provider and to the operations team.

The controls in this sequence map to the hazard reports of Chapter 7: the area control and protective equipment address toxicity, the inhibited propulsion line addresses inadvertent valve operation, the mass and pressure records address MEOP, and the leak check addresses release.

---

## 9.7 Worked example: the former EOSAT-1 tank from loading to separation

### 9.7.1 Inputs

Table 9.2 lists the inputs and where each comes from.

**Table 9.2** — Inputs to the pressure-system analysis of the former EOSAT-1 module.

| Quantity | Value | Source |
|---|---|---|
| Tank volume | 560 cm³ | `subsystems/prop.yaml` tank_volume_cm3 |
| Propellant | LMP-103S/ADN class, 0.400 kg, 1 240 kg/m³ | `prop.yaml` propellant, propellant_mass_kg, propellant_density_kg_m3 |
| Loading pressure | 22.0 bar abs | `prop.yaml` tank_pressure_bol_bar |
| Loading temperature | 20 °C | assumption A2 (clean-room loading) |
| Liquid expansion coefficient | 6 × 10⁻⁴ K⁻¹ | assumption A3 (typical of aqueous salt/alcohol blends; replace with the propellant data sheet) |
| Pressurant | nitrogen, $\gamma$ = 1.40 (helium, 1.66, as alternative) | extension X3 |
| Maximum predicted tank temperature | 50 °C | extension X3 (S2 to confirm) |
| Launch-provider rules | Table 5-6 factors; 20 000 J / 100 psid; hot boundary 69 °C | [SXRPUG] |
| Operating limits on tank pressure | arm interlock 24.0 bar max; MCS yellow 24.0, red 26.0 bar | `prop.yaml interlocks.tank_p_max_bar`; `mcs/limits.yaml` 0x0B01 |

### 9.7.2 Method

The analysis is `analysis/ch09_pressure.py`, which reads the configuration files directly. It computes the liquid and ullage volumes at loading; evaluates $p(T)$ with the ullage-compression model of §9.2.2; computes stored energy by the isentropic formula with the two bounds; applies the classification thresholds and the factors of Table 9.1; and repeats the pressure calculation for the sensitivity cases.

### 9.7.3 Results

The 0.400 kg load occupies 322.6 cm³, leaving an ullage of 237.4 cm³ (fill fraction 0.576). At loading, the ullage holds 0.2143 mol of gas: 6.0 g of nitrogen or 0.86 g of helium.

At the X3 hot case of 50 °C, the liquid expands by 5.8 cm³ and the ullage shrinks to 231.6 cm³. The gas-only pressure would be $22.0 \times 323.15/293.15 = 24.25$ bar; with the liquid expansion it is **24.86 bar absolute**, 23.85 bar differential, or 346 psid. This is the proposed MEOP of extension X3.

The pneumatic stored energy at MEOP, by isentropic expansion to one atmosphere, is **863 J** for nitrogen and 628 J for helium. The isothermal bound is 1 843 J and the expansion-to-vacuum bound for nitrogen 1 439 J. All are far below 20 000 J, but the MEOP of 346 psid is 3.5 times the 100 psid criterion, so the tank is a **pressure vessel**, decided by pressure. The chemical-energy reading of the threshold decides the same way.

The tank must be proof-tested to **37.3 bar** at acceptance and its design qualified by a burst test to **49.7 bar**; valves must be qualified to 62.1 bar burst and small lines designed to 99.4 bar ultimate. The integrated leak test runs at 24.86–26.10 bar.

Table 9.3 gives the tank pressure at the temperatures that matter at the launch interface.

**Table 9.3** — Former EOSAT-1 tank pressure at the temperatures that matter to the launch interface (0.400 kg load, 22.0 bar at 20 °C).

| Tank temperature | Pressure (bar abs) | What sets this temperature |
|---|---|---|
| 15 °C | 21.54 | lower bound of facility control [SXRPUG Table 4-12] |
| 20 °C | 22.00 | loading (A2) |
| 30 °C | 22.94 | transport and pad maximum [SXRPUG Table 4-12] |
| 41.1 °C | 24.00 | arm interlock and MCS yellow limit reached |
| 50 °C | 24.86 | X3 hot case: proposed MEOP |
| 61 °C | 25.94 | upper end of the minimum thermal acceptance range [SXRPUG Table 6-2] |
| 61.6 °C | 26.00 | MCS red limit reached |
| 69 °C | 26.75 | hot conductive boundary, liftoff + 3 000 s to 7 200 s [SXRPUG Table 4-11] |

*[Source: analysis/ch09_pressure.py, p_tank[*], T_at[*]]*

### 9.7.4 Checks

- **Limiting case.** With $\beta = 0$ the model returns the gas-only 24.25 bar, which is Charles' law by hand.
- **Second method for the slope.** The analytic derivative of §9.2.2 at 50 °C gives $24.86 \times (1/323.15 + 1.94 \times 10^{-7}/2.316 \times 10^{-4}) = 0.098$ bar/K, matching the script's central difference.
- **Ordering of the energy estimates.** Isentropic (863 J) < vacuum (1 439 J) < isothermal (1 843 J), as the theory requires at this pressure ratio, and the helium value is lower than nitrogen.
- **Configuration check.** Isothermal blowdown of the loaded ullage to an empty tank gives $22.0 \times 237.4/560 = 9.33$ bar, which is the `tank_pressure_eol_bar` the configuration states.
- **Dimensional check.** $pV$ in Pa·m³ is joules; 24.86 × 10⁵ Pa × 2.316 × 10⁻⁴ m³ = 576 J, and the isentropic bracket and $1/(\gamma-1)$ scale it to 863 J.
- **Sensitivity.** Doubling the assumed $\beta$ raises MEOP to 25.50 bar; setting it to zero lowers MEOP to 24.25 bar. A3 moves MEOP by about ±0.6 bar, about the effect of 6 K of hot-case uncertainty.

### 9.7.5 Design-review finding V2-DR-11: the hot case is not yet bounded

The X3 hot case of 50 °C is an editorial extension awaiting S2's confirmation. The rideshare guide publishes a hot conductive boundary that reaches 69 °C from 3 000 s after liftoff. If the tank reached that boundary temperature, the pressure would be 26.75 bar: 1.9 bar above the X3 MEOP, above the MCS red limit of 26.0 bar, and above the 25.94 bar the tank would reach at the 61 °C top of the minimum thermal acceptance range. The tank sits inside the spacecraft inside a dispenser, so it will lag the boundary and probably stay well below 69 °C, but no analysis yet shows by how much. As configured, EOSAT-1's MEOP rests on an unverified temperature, and the clause of §9.3 on relief valves turns that gap into a possible hardware requirement.

The analysis offers four ways to close the finding:

1. **Analyse the hot case (preferred).** S2 runs the transient from loading through the deployment time in the mission integration analysis, with the guide's boundary through the dispenser's conductance, and either confirms a tank temperature at or below 50 °C or sets a higher one. The analysis is cheap and is needed for the MEOP report in any case.
2. **Raise MEOP to the boundary.** Adopt 26.75 bar as MEOP. Proof becomes 40.1 bar and burst 53.5 bar. Whether the tank as specified carries that is a question for its vendor; the MCS red limit of 26.0 bar would then sit below MEOP and should be raised to keep ground monitoring consistent with the qualified envelope.
3. **Load cooler or lower.** Loading at a lower pressure trades MEOP against blowdown performance. Loading at 22.0 bar but at a higher temperature lowers the gas mass and the pressure at every later temperature; it needs the loading temperature to be controlled and recorded, and it shortens the blowdown budget.
4. **Add a relief valve.** Set at 1.1 × MEOP, a relief valve protects the tank whatever the temperature, but it is a new release path that Chapter 10 must count, and its own leakage becomes a contamination question.

V2 records the finding against X3 and recommends option 1, with option 2 as the fallback if the analysis shows the tank exceeds 50 °C.

*[Source: analysis/ch09_pressure.py, MEOP_69C_case, burst_69C_case, proof_69C_case; SpaceX Rideshare Payload User's Guide v11, Table 4-11 and section 5.5.2.2]*

### 9.7.6 Two consequences of the numbers for other teams

The propulsion arm interlock (`tank_p_max_bar` = 24.0) is reached at a tank temperature of 41.1 °C, below the X3 hot case. A tank that is hot at separation would refuse to arm until it cooled. That is harmless: arming is gated to phase 6 by `interlocks.min_phase` and, under the rideshare guide's seven-day rule, no manoeuvre is allowed in the first week anyway (Chapter 10). It is worth knowing, because an operator who sees the tank-pressure-high bit set in `prop.arm_inhibit_mask` during commissioning should look at the tank temperature before suspecting the transducer.

The thermal acceptance range of the rideshare guide extends to at least 61 °C [SXRPUG Table 6-2]. A fuelled and pressurised tank taken to 61 °C in thermal vacuum would reach 25.94 bar, above MEOP. The thermal test of the flight unit should therefore be run with the tank unfuelled and either vented or pressurised with inert gas to a pressure chosen so that its value at the hot plateau stays at or below MEOP. V1, *Assembly, Integration and Test*, plans the test; the pressure state of the tank in it is a launch-interface constraint.

---

## 9.8 Verification, and what operations inherits

The pressure-system file the launch provider receives contains: the MEOP derivation for ground and flight cases, a P&ID with a tabulated parts list, the materials list for everything wetted or pressurised, the working, processing and by-product fluids, qualification and acceptance evidence for every component and for the system, and the list of test-like-you-fly exceptions [SXRPUG 6.8.1]. Chapter 11 places such items in a verification control document. For the former EOSAT-1 tank, V2-DR-11 kept the MEOP-derivation line open until S2's analysis was in; that line, VC-16 of Table 11.2, now holds the stowed temperature of the iodine thruster.

Operations inherits three numbers from this chapter. The first is the loading record: mass, pressure and temperature at loading, without which no later pressure reading can be interpreted. The second is the pressure–temperature relation of Figure 9.1, which turns the first tank-pressure reading in orbit into a leak check: with the configured load, a sound tank reads $p(T)$ for its measured tank temperature, and each kelvin of temperature error moves the expected value by about 0.1 bar, so a discrepancy of a bar after correcting for temperature is a finding to investigate before the propulsion system is armed. The third is the leak rate measured at acceptance, which tells the propulsion engineer how much pressure loss to expect over the processing period and the first months in orbit. O1, *Spacecraft Mission Operations*, describes the commissioning card in which these numbers are used.

---

## Summary

A blowdown propulsion system is a stored-energy hazard from loading to separation, and the launch provider's requirements address its four failure modes: burst, structural release, inadvertent release and leakage. MEOP is the pressure on which every factor rests; for a blowdown tank it follows from the loading conditions and the hottest tank temperature, with the ullage compressed by the liquid's thermal expansion as well as by the gas's own warming. The stored pneumatic energy is estimated by isentropic expansion and bounded by the isothermal and expansion-to-vacuum cases; for a small tank it is far below the rideshare guide's 20 000 J threshold, but the 100 psid pressure criterion classifies the tank as a pressure vessel anyway, as does the chemical energy of its propellant. The design and test factors then set proof and burst pressures for the tank and its components, and leak tests at MEOP close the file.

For the former EOSAT-1 module the tank held 0.400 kg of ADN-class monopropellant with a 237.4 cm³ ullage at 22.0 bar. At the X3 hot case of 50 °C the MEOP is 24.86 bar, the nitrogen stored energy 863 J, and the required proof and burst 37.3 and 49.7 bar. The X3 temperature is not yet bounded by analysis against the guide's 69 °C hot boundary, at which the pressure would be 26.75 bar; finding V2-DR-11 asked S2 to close it, with a higher MEOP as the fallback; with the iodine thruster the same 69 °C boundary is a question for the iodine reservoir and the module's +50 °C limit instead (S2-DR-19). The same numbers tell the AIT team to keep the tank below MEOP in thermal testing and tell the operations team how to read the first tank pressure in orbit as a leak check.

---

## Problems

**9.1** A cold-gas thruster tank of 0.50 L holds only nitrogen, loaded to 50 bar absolute at 20 °C. (a) What is its MEOP for a maximum predicted temperature of 60 °C? (b) Is it a pressure vessel under the rideshare guide's criteria? (c) What proof and burst pressures apply?

**9.2** A 1.0 L tank holds nitrogen at 200 bar absolute. Compute its stored energy by isentropic expansion to 1 atm and by the isothermal bound, and say which classification criterion it meets.

**9.3** A 300 bar helium bottle (MEOP 300 bar) feeds a regulator through a 1/8 in line. Give the burst qualification pressure of the bottle (as a non-DOT vessel) and of the regulator, and the ultimate design pressure of the line.

**9.4** Write the hazard controls for steps 3–5 of the fuelling sequence of §9.6.3 for LMP-103S-class propellant, linking each to a hazard (toxicity, overpressure, inadvertent release) and to the verification that shows it is in place.

**9.5** A launch provider limits MEOP to 100 psid for all secondary payloads. (a) To what pressure at 20 °C would the former EOSAT-1 tank have had to be loaded to meet it at the X3 hot case, keeping the 0.400 kg load? (b) What would the blowdown end pressure and the beginning-of-life thrust have been? (c) Compare (b) with the former module's arm interlock `tank_p_min_bar` (6.0 bar) and say what the design change would have cost the mission.

**9.6** The former EOSAT-1 module's propellant load is increased to 0.450 kg with the same 22.0 bar loading pressure at 20 °C. Compute the new ullage and the MEOP at 50 °C, and explain why the change in MEOP is small.

**9.7** Using Table 9.3, at what tank temperature would the former EOSAT-1 module reach its arm interlock, and why does this not matter during LEOP? What would the operator see in telemetry?

**9.8** A tank passes its acceptance leak test at exactly 1 × 10⁻⁴ sccs of helium. Estimate the nitrogen pressure loss over 90 days of processing for EOSAT-1's ullage, assuming molecular flow, and state two reasons why the estimate may be pessimistic or optimistic.

### Answers

9.1 (a) 56.82 bar abs (all gas, Charles' law). (b) Yes, MEOP ≫ 100 psid. (c) Proof 85.2 bar, burst 113.6 bar.
9.2 39.0 kJ isentropic, 105.7 kJ isothermal; both exceed 20 000 J and the pressure exceeds 100 psid, so it is a vessel on both criteria.
9.3 Bottle burst 600 bar; regulator burst 750 bar (2.5 × MEOP); line ultimate 1 200 bar (4.0 × MEOP).
9.4 Open answer; it should name area control and protective equipment against toxicity, the weighed load and logged pressure and temperature against overpressure, and the unpowered propulsion line and closed valves against inadvertent release, each with its record.
9.5 (a) 7.00 bar abs. (b) 2.97 bar at depletion; 0.105 N at beginning of life. (c) The tank would start only 1.0 bar above the 6.0 bar arm floor and fall below it early in the mission, so most of the propellant could not have been used without changing the interlock; the change would not have been worth making. (The iodine thruster, with no pressure vessel, meets such a limit as it stands.)
9.6 Ullage 197.1 cm³; MEOP 25.08 bar. The gas term dominates the pressure rise, and the extra liquid adds only about 0.2 bar at 50 °C.
9.7 41.1 °C. Arming is gated to phase 6 and forbidden for seven days after separation, so a hot tank cannot block a needed burn; the operator would see the tank-pressure-high bit set in `prop.arm_inhibit_mask` (0x0B15) with 0x0B01 above 24.0 bar.
9.8 About 1.35 bar (6.1 % of the pressurant). Pessimistic because the leak rate at 20 °C and lower pressure is lower than at the MEOP test condition and a real tank is usually far below the criterion; optimistic if the leak is in viscous rather than molecular flow, where the helium-to-nitrogen scaling is weaker.

*[Source: analysis/ch09_pressure.py, P1_*, P2_*, P3_*, P6_*, load_p_for_100psid, eol_p_100psid_design, thrust_bol_100psid_design, leak_90d_*]*

---

## References

- [CDS14] Johnstone, A., *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, Cal Poly SLO, February 2022.
- [E3202] ECSS, *Space engineering — Structural design and verification of pressurized hardware*, ECSS-E-ST-32-02C (Rev. 2, 15 October 2025, supersedes Rev. 1 of 2008).
- [NSTD5001] NASA, *Structural Design and Test Factors of Safety for Spaceflight Hardware*, NASA-STD-5001B with Change 3.
- [SXRPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `mcs/limits.yaml`; V2 `EOSAT1_EXTENSIONS.md` (X3) and `NUMBERS.md` (A2, A3, H2).
