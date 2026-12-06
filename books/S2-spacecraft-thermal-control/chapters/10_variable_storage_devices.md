# Chapter 10 — Variable and storage devices for small spacecraft

> **Recommended background.** Chapter 8 (radiators and the EOSAT-1 imager island) and Chapter 9 (heater authority and duty). Device data come from the ECSS thermal design handbook parts on phase-change capacitors and louvres (ECSS-E-HB-31-01 Parts 10 and 12), the NASA small-spacecraft state-of-the-art report (2022 thermal chapter and the 2026 edition), and three open Small Satellite Conference papers. P1, *Optical Payloads*, takes up the detector side of the FPA cooler.

Everything in the previous chapters has been fixed: a coating, a conductance, a radiator area, chosen once and flown. A fixed design has to satisfy the hot case and the cold case with the same hardware, and Chapter 8 showed where that breaks for EOSAT-1. The −Z radiator that keeps the imager cool enough for its cooler while it is imaging lets the unpowered imager fall below its survivable temperature in a long cold load shed. Heaters (Chapter 9) answer the cold side by spending power. This chapter covers the other tools: devices that store heat through a pulse, devices that change a radiator's emittance or a joint's conductance with temperature, and machines that pump heat uphill. Each has a niche on small spacecraft, and each brings mass, power, qualification cost and failure modes that a heater does not.

The chapter derives the sizing equation for each device class, works the numbers on EOSAT-1's imager and its focal-plane cooler, and ends with a weighted trade for the imager's survival problem. The trade's answer is a small survival heater, which is the commonest outcome of such trades on CubeSats; the analysis shows the margins that put it there, and shows how the ranking moves when the weights move.

## Learning outcomes

By the end of this chapter you will be able to:

1. Size a phase-change capacitor for a duty-cycled load, including the conductivity enhancer and housing, and judge whether a unit's own capacitance already does the job.
2. Explain louvres, variable-emittance surfaces and thermal switches, compute the emittance or conductance ratio a given temperature band requires, and judge the devices for CubeSats.
3. Compute the coefficient of performance (COP) a cooler needs for a given lift, compare it with the Carnot limit and with the thermoelectric limit, and predict the cooler's achievable temperature as its heat sink warms.
4. Select a variable device from a weighted trade of thermal benefit, mass, power, technology readiness and verification cost, and test the selection's sensitivity to the weights.

---

## 10.1 Phase-change thermal storage

### 10.1.1 Energy balance and melt fraction

A phase-change material (PCM) absorbs heat at nearly constant temperature while it melts and returns it while it freezes. Mounted on a unit that dissipates in bursts, it can hold the unit near the melt temperature through each burst and release the heat during the quiet part of the orbit, so the radiator is sized for the average load instead of the peak. Paraffins (straight-chain alkanes) are the usual choice near room temperature: they are chemically stable, do not supercool much and melt sharply. Smay, Hose and Spangler cycled octadecane and eicosane heat sinks more than 10 000 times and argue this case for duty-cycled small-satellite loads such as high-power amplifiers [SSC21-P2-06]. They give melt temperatures of 28 °C for octadecane and 37 °C for eicosane, and quote published latent heats of 244 and 246 kJ/kg; their own measurements of fresh material gave higher values (329 and 288 kJ/kg) and changes of a few per cent over the cycling. This chapter uses the published values, which are the conservative ones.
*[Source: SSC21-P2-06, Smay et al. 2021, results tables.]*

The design equation is an energy balance over the pulse. If the unit dissipates $P_{\mathrm{pk}}$ for $t_p$ seconds and the radiator or sink can remove $Q_{\mathrm{rej}}$ at the melt temperature, the latent energy to be stored is

$$E = \int_0^{t_p}\left(P_{\mathrm{pk}} - Q_{\mathrm{rej}}\right)dt ,$$

and the PCM mass is

$$m_{\mathrm{PCM}} = \frac{E}{L}\,\frac{1}{f_{\mathrm{use}}},$$

where $L$ is the latent heat and $f_{\mathrm{use}} \le 1$ the fraction of the PCM that actually melts in the available time (a design margin for incomplete melting near cold walls). The **melt fraction** at time $t$ is

$$\phi(t) = \frac{1}{m_{\mathrm{PCM}} L}\int_0^{t}\left(P - Q_{\mathrm{rej}}\right)dt ,$$

while the unit sits at the melt temperature. When $\phi$ reaches 1 the plateau ends and the unit warms at its sensible rate; between pulses, $\phi$ must return to 0 or the device will be partly melted at the start of the next pulse and will have less capacity. The freezing half of the cycle is therefore a second design condition: the quiet period must be long enough, and the sink cold enough, to remove $m_{\mathrm{PCM}}L$ before the next pulse.

Two checks belong at the start of any PCM design:

1. **Does the unit's own capacitance already absorb the pulse?** The temperature rise of a unit of capacitance $C$ over a pulse, ignoring rejection, is $\Delta T = E/C$. If that is a few kelvin, a PCM buys nothing.
2. **Is the melt temperature in the right place?** A PCM only works if the unit's temperature crosses its melt point during the pulse. A material that melts above the unit's hottest operating temperature is dead mass; one that melts below its coldest temperature is permanently liquid.

### 10.1.2 Conductivity enhancement and cycling life

Paraffins conduct heat poorly (of order 0.2 W/m·K in the solid), so a block of PCM melts from the heated face inwards and much of it may never melt during a short pulse. Practical devices fill an aluminium housing with a conductivity-enhancing structure (fins, foam or a lattice) that surrounds the encapsulated PCM [SSC21-P2-06]. The housing and enhancer typically weigh as much as the PCM, so this chapter takes the device mass as twice the PCM mass [ASSUMPTION: 50 % PCM mass fraction, stated for the worked example]. The housing must also accommodate the volume change on melting and must be leak-tight for the mission; the PCM handbook part of ECSS treats both [HB31-P10]. Cycling life is the other qualification item: a LEO spacecraft can cycle a PCM on every orbit, which for EOSAT-1 (15.24 orbits a day) is about 16 700 cycles in its three-year life, which is why the 10 000-cycle data of [SSC21-P2-06] matter. NASA's 2026 small-spacecraft survey lists PCM thermal storage units among the technologies flown on small spacecraft [SOA-2026].

### 10.1.3 Worked example WE10.2: does EOSAT-1's imager need a PCM?

**Inputs.** Simera TriScape100 dissipation 2.4 W idle and 5.5 W imaging [TriScape100] (`subsystems/eps.yaml`); a short capture lasts 120 s (OBC_THERMAL_ANALYSIS §8.1). The imager island is the payload node (990 J/K) and its −Z radiator (135 J/K), 1125 J/K in all (`tcs.yaml`). PCM: eicosane, 246 kJ/kg at 37 °C, or octadecane, 244 kJ/kg at 28 °C [SSC21-P2-06].

**Method.** First, the pulse against the island's own capacitance. Second, the island's effective conductance to its surroundings, from the 16-node network: the orbit-average steady state in the hot case with 2.4 W and then 5.5 W on the payload node gives $G_{\mathrm{eff}} = \Delta P/\Delta T$, and the island's time constant follows as $C/G_{\mathrm{eff}}$. Third, a lumped transient of the island in continuous hot-case imaging with and without a 30 g eicosane capacitor (enthalpy method, 2 W/K between the PCM housing and the imager [ASSUMPTION: a bolted aluminium housing]). Script `analysis/ch10_pcm.py`.

**Results.** The imaging pulse adds $3.1\ \mathrm{W} \times 120\ \mathrm{s} = 372$ J, which raises the island by 0.33 K, the figure the OBC study quoted for a short capture. Absorbing it in eicosane would take 1.5 g. A 10-minute imaging pass adds 1860 J, a 1.65 K adiabatic rise, or 7.6 g of eicosane (15 g of device).

The network gives the island an effective conductance of 0.181 W/K in the hot case: the island sits at +21.2 °C idle and would settle at +38.3 °C imaging continuously. Its time constant is therefore $1125/0.181 = 6220$ s, 1.73 h. Allowing for rejection, a 120 s capture raises it by 0.33 K and a 10-minute pass by 1.58 K, almost exactly the adiabatic values, because both are short against 1.73 h.

![Figure 10.2](figures/out/fig_S2_10_2_pcm.png)

**Figure 10.2** — The EOSAT-1 imager island in continuous imaging in the hot case, starting from the idle equilibrium of +21.2 °C, with and without a 30 g eicosane capacitor. Without PCM the island reaches 37 °C after 4.4 h and settles at +38.3 °C. With PCM it holds at 37 °C and has melted 79 % of the PCM after 12 h.
*[Source: `analysis/ch10_pcm.py`, key `fig10_2`; island conductance from the 16-node network.]*

**Sanity checks.** The first-order rise over 120 s, $\Delta P/G_{\mathrm{eff}}\,(1 - e^{-120/6220}) = 0.33$ K, equals the adiabatic estimate to two figures, as it must for $t \ll \tau$. The PCM plateau is long because the heat reaching the PCM at 37 °C is only the small excess of the imaging equilibrium over the melt point: $0.181 \times (38.3 - 37) \approx 0.24$ W at most against 7.4 kJ of latent capacity.

**Verdict.** EOSAT-1's imager does not need a PCM. Its own 1125 J/K, behind a 1.73 h time constant, already behaves as a thermal capacitor for every capture and pass the mission flies, and its hottest operating case (continuous imaging, which is an abuse case) stays below its +50 °C operating limit without one. Neither published alkane would help in nominal operations anyway: the imager runs at +11 to +16 °C (OBC_THERMAL_ANALYSIS §8.1), below both melt points, so the PCM would never melt. The only problem a PCM could address is the cooler's sink temperature in long hot-case imaging (§10.4.2), and it addresses it only by delaying the rise; the equilibrium temperature is unchanged.

---

## 10.2 Louvres and variable-emittance radiators

A **louvre** is a set of blades over a high-emittance radiator, opened and closed by bimetallic springs that sense the radiator's temperature. Closed, the blades block most of the radiator's view of space and the assembly's effective emittance is low; open, the radiator sees space almost fully. The ECSS handbook has a full part on louvre design [HB31-P12]. A miniaturised passive bimetallic louvre flew on NASA Goddard's Dellingr CubeSat in 2017, which the 2022 NASA state-of-the-art thermal chapter cites as the CubeSat example [SOA-2022-TH]. Louvres add mechanism mass and thickness and need clear space above the radiator, both scarce on a 6U whose faces are mostly covered in cells.

A **variable-emittance surface** changes its infrared emittance with temperature or applied voltage without moving parts. Carvey, Ferguson, Thibault and Haddad, a University of Manitoba, Magellan Aerospace and MPB Communications team, tested a passive "smart radiator" device on a CubeSat panel in thermal vacuum; its emittance switches near 25 °C [SSC19-Carvey]. Devices of this kind can be applied as tiles or coatings over an existing radiator.

**Sizing the emittance range.** A radiator of area $A$ rejecting $Q$ to a cold sink at temperature $T$ needs $\varepsilon A = Q/(\sigma T^4)$ when environmental back-loading is negligible. If the radiator must reject $Q_h$ at no more than $T_h$ in the hot case and no more than $Q_c$ at no less than $T_c$ in the cold case, the required ratio of open to closed emittance is

$$\frac{\varepsilon_{\mathrm{open}}}{\varepsilon_{\mathrm{closed}}} = \frac{Q_h}{Q_c}\left(\frac{T_c}{T_h}\right)^4 .$$

The fourth power works against the designer: holding a band of only 20 K near room temperature with a 2:1 load swing already needs a ratio of 1.5 (problem 4). With environmental loads the closed state must also reject the radiator's absorbed albedo and Earth infrared, which raises the minimum closed emittance further.

### 10.2.1 Worked example WE10.3: a variable-emittance −Z radiator for imager survival

**Inputs.** EOSAT-1's −Z radiator: 0.0226 m², 85 % Z-93 white (α 0.17, ε 0.92) and 15 % black aperture and baffle (α 0.90, ε 0.88), area-weighted ε 0.914 (`tcs.yaml`). The Z-93 part is given a lower emittance $\varepsilon_w$ to represent a variable-emittance coating or a louvre in its closed state, with its solar absorptance unchanged [ASSUMPTION: a device whose α equals that of Z-93]. Cases: the cold-season load shed with heater lines off at β −20.8° (imager unpowered); nominal operations with the cooler off (the imager is the cooler's sink when it next images); the hot case of Chapter 11 (imaging continuously). The TriScape100 survivable limit is −25 °C [TriScape100] [EXTENSION X1].

**Method.** The 16-node network (`analysis/ch09_harness.py`) with the −Z emittance replaced; the cooler floor from the cooler model of §10.4. Script `analysis/ch10_vardevice.py`.

**Results.**

**Table 10.1** — Imager temperatures with the white part of the −Z radiator at reduced emittance (calculated; `analysis/ch10_vardevice.py`).

| ε of white area | −Z face ε | Cold load shed: imager min (°C) | Nominal: imager mean (°C) | Nominal: FPA floor when imaging (°C) | Hot imaging: imager mean (°C) |
|---|---|---|---|---|---|
| 0.92 (Z-93, baseline) | 0.914 | −30.5 | +11.3 | −19.9 | +38.7 |
| 0.70 | 0.727 | −25.9 | +15.5 | −15.9 | +45.1 |
| 0.50 | 0.557 | −20.8 | +20.5 | −11.3 | +52.6 |
| 0.30 | 0.387 | −14.4 | +26.9 | −5.2 | +62.5 |
| 0.15 | 0.260 | −8.4 | +33.3 | +0.8 | +72.6 |

**Sanity check.** Each step in emittance moves the cold minimum by roughly the amount a single-node radiator would predict: halving the face emittance from 0.914 to about 0.46 should raise a radiatively dominated node at 243 K by about $243 \times (2^{1/4} - 1) = 46$ K if it had no other paths; the network gives 13.4 K because the island also gains heat from the structure through its 0.06 W/K of mounts and absorbs Earth infrared in proportion to the same emittance. The direction and the order of magnitude agree, and the gap is explained by those two paths.

**Verdict.** A closed state with the white area at ε ≈ 0.5 would lift the imager's cold minimum to −20.8 °C, 4 K above its survivable limit. The same closed state in nominal operations would put the imager at +20.5 °C, where the cooler can no longer reach its −15 °C setpoint (floor −11.3 °C). A device that switches near 25 °C, like the one tested by Carvey et al., would be closed throughout nominal operations, because the imager never reaches 25 °C in them, and would cost EOSAT-1 its detector temperature on every pass. A variable radiator for this imager would need to be fully open above about +5 °C and closed only below about −15 °C. That is a demanding specification for a passive device and a reason the trade in §10.5 scores this option low on readiness.

---

## 10.3 Thermal switches

A thermal switch is a joint whose conductance changes with temperature or command: high when the unit needs to reject heat, low when it needs to keep it. Passive switches use differential thermal expansion, a paraffin actuator or a gas gap to close the joint as the temperature rises; active versions use a small motor or a heater. NASA's 2026 small-spacecraft survey lists thermal switches with the other small-spacecraft thermal technologies [SOA-2026].

The design figure is the switching ratio. For a unit with dissipation $Q$ that must stay below $T_{\mathrm{hi}}$ when its sink is at $T_{s,\mathrm{hot}}$, and above $T_{\mathrm{lo}}$ when its sink is at $T_{s,\mathrm{cold}}$, without a heater,

$$G_{\mathrm{on}} \ge \frac{Q}{T_{\mathrm{hi}} - T_{s,\mathrm{hot}}}, \qquad G_{\mathrm{off}} \le \frac{Q}{T_{\mathrm{lo}} - T_{s,\mathrm{cold}}},$$

and the switch needs $G_{\mathrm{on}}/G_{\mathrm{off}}$ at least equal to the ratio of the two right-hand sides. A switch is attractive when $Q$ is large enough to keep the unit warm through a well-isolated mount in the cold case. A battery that dissipates 1 W on average, with sinks of +30 °C and −15 °C and a band of +5 to +40 °C, needs only a 2:1 switch (problem 5). The same battery dissipating a few tenths of a watt in a load shed could not be kept warm by any switch; EOSAT-1's battery has a heater instead.

---

## 10.4 Active cooling: thermoelectric coolers and miniature cryocoolers

### 10.4.1 COP, Carnot fraction and rejection

A cooler moves heat $Q_c$ from a cold node at $T_c$ to a warmer sink at $T_h$ using electrical power $P$. Its coefficient of performance is

$$\mathrm{COP} = \frac{Q_c}{P},$$

bounded by the Carnot value

$$\mathrm{COP}_{\mathrm{Carnot}} = \frac{T_c}{T_h - T_c}.$$

Real machines reach a fraction $\eta$ of Carnot. Whatever the machine, it rejects $Q_c + P$ into its sink, so a cooler always makes its sink warmer. Its own input power becomes a heat load on the spacecraft.

The **steady lift** a cooler can hold follows from equating its pumping capacity to the heat arriving at the cold node. If the cold node leaks heat from the sink through a parasitic conductance $UA$ and carries an internal load $Q_L$ (a detector's own dissipation), the steady state requires

$$\eta P\,\frac{T_h - \Delta T}{\Delta T} = UA\,\Delta T + Q_L, \qquad \Delta T = T_h - T_c ,$$

a quadratic in the lift $\Delta T$:

$$UA\,\Delta T^2 + \left(Q_L + \eta P\right)\Delta T - \eta P\,T_h = 0 .$$

Its positive root is the achievable lift; the achievable cold temperature, the **floor**, is $T_h - \Delta T$. Because $T_h$ appears in the last term, the floor rises almost one for one with the sink temperature.

A **thermoelectric cooler** (TEC, Peltier device) has no moving parts and is easy to qualify, but its efficiency is limited by its material's figure of merit $ZT$. At the current that maximises the COP, for constant material properties, a single-stage TEC reaches

$$\mathrm{COP}_{\max} = \frac{T_c}{T_h - T_c}\;\frac{\gamma - T_h/T_c}{\gamma + 1}, \qquad \gamma = \sqrt{1 + ZT_m},$$

with $T_m$ the mean of the hot and cold temperatures. This is the standard optimum-current result that the EOSAT-1 simulator's cooler derivation uses (`smo_simulator/models/tcs_basic.py`, `_fpa_achievable_lift_k`). Commercial bismuth telluride has $ZT$ of about 0.7 near room temperature. Miniature **Stirling and pulse-tube cryocoolers** reach a larger fraction of Carnot at the cost of a mechanism, vibration and a drive electronics unit. NASA's small-spacecraft surveys list both TECs and cryocoolers among the cooling technologies flown or in development for small spacecraft [SOA-2026].

### 10.4.2 Worked example WE10.1: EOSAT-1's FPA cooler

**Inputs.** `tcs.yaml`: FPA zone 100 J/K with a 120 s time constant, so the parasitic conductance is $UA = C/\tau = 0.833$ W/K; cooler input 15 W; setpoint −15 °C; detector load while imaging 2 W; the simulator's cooler runs at 23 % of Carnot (`fpa_cooler_carnot_fraction`), with an absolute ceiling of 40 K of lift. The cooler's sink is the imager (payload node), whose temperature comes from the network: +16.4 °C in nominal standby with the cooler running and +37.9 °C in the hot case imaging all orbit (simulator engine, OBC_THERMAL_ANALYSIS §8.1), and +12 °C in the historical fixed-sink model the configuration's derivation used.

**Method.** (1) The required COP at the historical sink, as derived in `tcs.yaml`. (2) The TEC limit at the same lift. (3) The achievable floor from the quadratic of §10.4.1 at each sink, checked by bracketed root-finding of the original balance. (4) The sink temperature at which −15 °C can just be held. Script `analysis/ch10_cooler.py`.

**Results at the historical sink.** Holding −15 °C (258.15 K) against +12 °C is a 27 K lift. The parasitic load is $0.833 \times 27 = 22.5$ W, so 15 W of input requires COP = 1.50. The Carnot COP at this lift is $258.15/27 = 9.56$, so the cooler must reach 15.7 % of Carnot. A single-stage TEC with $ZT$ = 0.73 reaches COP 0.87 at this lift (0.83 with $ZT$ = 0.70), little more than half of what is required. The configuration quotes 0.88 for the same case; the 0.01 difference comes from the choice of mean temperature in $ZT_m$. A Peltier device cannot do this job, and the simulator models a miniature Stirling-class machine.

**Results against the real sink.**

**Table 10.2** — EOSAT-1 FPA cooler floor against its sink (calculated; `analysis/ch10_cooler.py`).

| Case | Sink (imager) | Detector load | Lift (K) | Floor | Margin to −15 °C | COP needed for −15 °C (fraction of Carnot) |
|---|---|---|---|---|---|---|
| Historical fixed sink | +12.0 °C | 0 W | 32.4 | −20.4 °C | +5.4 K | 1.50 (15.7 %) |
| Nominal standby, cooler on (engine) | +16.4 °C | 0 W | 32.6 | −16.2 °C | +1.2 K | 1.74 (21.2 %) |
| Hot case, imaging all orbit (engine) | +37.9 °C | 2 W | 32.8 | +5.1 °C | −20.1 K | 3.07 (63.0 %) |

The −15 °C setpoint can be held only while the imager stays below +17.7 °C (cooler idle) or +16.5 °C (imaging). A single-stage TEC with $ZT$ = 0.73 and the same 15 W could hold it only while the imager stayed below +6.6 °C.

![Figure 10.1](figures/out/fig_S2_10_1_cooler.png)

**Figure 10.1** — Achievable FPA temperature against the cooler's sink (the imager node) for EOSAT-1's cooler model at 23 % of Carnot (idle and imaging), for a machine at 15.7 % of Carnot, and for a single-stage TEC with ZT 0.73 at the same 15 W input. The nominal and hot-case imager temperatures from the simulator are marked.
*[Source: `analysis/ch10_cooler.py`, key `fig10_1`.]*

**Sanity checks.** (1) The quadratic and the bracketed root agree to machine precision in every case. (2) Limiting case: with $\eta$ = 1, no load and no ceiling, the lift is 63.2 K at a +12 °C sink, and substituting it back gives zero residual in $P\,T_c/\Delta T = UA\,\Delta T$. (3) The floor moves 0.99 K per kelvin of sink between the nominal and hot cases (21.5 K of sink, 21.3 K of floor), as the near-linear dependence in §10.4.1 predicts.

**Verdict.** The cooler is adequate in nominal operations with only 1.2 K of margin at the simulator's run epoch; the OBC study measured about 2 K in the engine, the difference being the transient approach of the FPA node in the engine against the steady floor computed here. The cooler loses the detector in the hot case by 20 K, because its sink, the imager, sits on a 0.0226 m² radiator that is too small to hold it below +17 °C while 5.5 W of imager dissipation and the hot environment arrive. Chapter 11 carries this into the margin table as finding S2-DR-11, and Chapter 12 (§12.7) turns it into an operating constraint on imaging duty in hot seasons. No cooler change fixes it: even a machine at 63 % of Carnot, beyond any miniature cryocooler, would be needed to hold −15 °C against +37.9 °C.

### 10.4.3 Where the cooler's heat goes

A cooler's input power and the heat it lifts both end up in its sink, and on a small spacecraft that sink is usually the bus. EOSAT-1's cooler rejects its 15 W of input through a strap to the frame (`tcs.yaml network.dissipation`: the `fpa_cooler` line is dissipated on the structure). The simulator engine shows what that costs: with the cooler running in nominal standby the structure averages +23.1 °C and the OBC +27.6 °C; with it off, +9.9 °C and +14.4 °C (OBC_THERMAL_ANALYSIS §8.1). Fifteen watts raise the whole bus by 13.2 K, 0.88 K per watt, the same slope Chapter 12 derives for any internal load.

The imager, which is the cooler's real sink, rose by only 5.5 K between the same two runs (+10.9 °C to +16.4 °C), because it and its −Z radiator sit on 0.04 W/K and 0.02 W/K of titanium and glass-fibre mounts, with a low-emittance back on the radiator, instead of being bolted to the frame. The design note behind the network calls this the imager's thermal island, and gives the reason for it: if the imager followed the structure, the cooler's sink would rise with the cooler's own rejected heat and the setpoint would be lost (THERMAL_MODEL.md §3). Table 10.2 puts a number on that argument. Had the imager risen with the structure by 13.2 K instead of 5.5 K, it would have reached about +24 °C in nominal standby, beyond the +17.7 °C at which the cooler can still hold −15 °C. The island is therefore part of the cooler design, and any change to the imager's mounts, such as the survival heater of §10.5, has to be checked against the cooler's sink as well as against the imager's own limits.

For a small-spacecraft cooler this means routing the rejected heat to a node that is not the cold node's own sink, and isolating the cold assembly from it, and, when sizing the cooler, iterating once, because the cooler's own rejection raises the sink it is sized against.

---

## 10.5 Trade: devices for EOSAT-1's imager

### 10.5.1 The problem

Chapters 8 and 11 establish two imager problems: the unpowered imager falls below its −25 °C survivable limit in the cold-season load shed (minimum −30.5 °C at β −20.8° in the network), and the FPA cooler cannot hold its setpoint in long hot-case imaging. The second is an operating constraint more than a device problem (§10.4.2). The trade therefore asks what to fit, if anything, so that the imager survives the cold case without losing the hot case.

### 10.5.2 The candidates

1. **Operational rule only.** No hardware. The imager's survival limit is managed by never letting a load shed last long enough in the cold season, or by restoring the payload line early. The cold minimum is reached only after many hours, given the island's 1.7 h time constant, so a rule is credible, but it relies on the ground and on the power state.
2. **Payload survival heater.** A Kapton heater on the imager's baseplate under its own thermostat, on a heater line that stays powered in load shed. The network gives the size: the imager's minimum rises 7.5 K per watt; 0.69 W brings it to −25 °C, and 1.35 W to −20 °C, 5 K above the limit (Table 10.3). A 1.5 W heater with a −22/−18 °C thermostat is the candidate.
3. **Variable-emittance −Z radiator.** WE10.3: possible only with a switching temperature far below what tested passive devices offer.
4. **PCM capacitor.** WE10.2: the alkanes available melt far above the imager's survival range, so a PCM does nothing for the cold case.
5. **Deployable radiator.** More radiator area helps the hot case and hurts the cold case unless it can be stowed or switched; on a 6U in a dispenser it also competes with the deployable wings.

**Table 10.3** — Payload survival heater sizing, cold-season load shed with heater lines off, β −20.8° (calculated; `analysis/ch10_vardevice.py`).

| Heater power (W) | 0 | 0.5 | 1.0 | 1.5 | 2.0 | 3.0 |
|---|---|---|---|---|---|---|
| Imager minimum (°C) | −30.5 | −26.5 | −22.6 | −18.8 | −15.1 | −8.0 |
| Imager mean (°C) | −29.2 | −25.2 | −21.4 | −17.6 | −13.9 | −6.7 |

The slope, 7.5 K/W, is larger than the 5.5 K/W ($1/G_{\mathrm{eff}}$) of the hot-case island of WE10.2. That is consistent: at −30 °C the radiator's linearised conductance $4\varepsilon A\sigma T^3$ is about half its value at +38 °C ($(243/311)^3 = 0.48$), so the cold island is more weakly coupled and each watt moves it further.

### 10.5.3 The weighted trade

The criteria and weights reflect EOSAT-1's situation: the survival margin is the reason for the trade (weight 0.30); the hot FPA margin must not get worse (0.20); orbit-average power is tight in a load shed, which is exactly when the device would work (0.15); readiness matters for a CubeSat schedule (0.15); mass and verification cost complete the set (0.10 each). Scores run from 1 (poor) to 5 (good) and are the author's engineering judgement [ASSUMPTION], argued as follows. The survival heater scores 5 on cold survival (it can be sized for any margin), 3 on power (1.5 W in the case where power is scarcest) and 5 on readiness (Kapton heaters are standard [SOA-2026]). The variable-emittance radiator scores 4 on survival (WE10.3 shows it can reach the limit), 2 on hot FPA margin (any residual low-emittance state raises the cooler's sink), and 2 on readiness and verification cost (a switching temperature well below published devices, needing its own thermal-vacuum qualification). The PCM scores 1 on survival because it does nothing for the cold case. The deployable radiator scores 4 on hot margin, 1 on survival and 2 on mass and verification.

![Figure 10.3](figures/out/fig_S2_10_3_trade.png)

**Figure 10.3** — Weighted trade for the EOSAT-1 imager's cold-survival problem. Scores 1–5, weights in the column headings. The last column repeats the totals with the weights of cold survival (0.30) and orbit-average power (0.15) exchanged. The highlighted row is the selection under the baseline weights.
*[Source: `analysis/ch10_vardevice.py`, key `trade`; scores are the author's engineering judgement, stated in §10.5.3.]*

**Result.** Under the baseline weights the survival heater wins (4.10), ahead of the operational rule (3.70), the variable-emittance radiator (3.25), the PCM (2.95) and the deployable radiator (2.70). Exchanging the weights of survival and power reverses the top two: the operational rule scores 4.15 and the heater 3.80.

**Sensitivity.** The selection depends on how much the project values cold survival against load-shed power, and that weighting belongs to the programme. The thermal engineer's job is to make the dependence visible, as the last column does, and to state what each option costs in the units the decision-makers use: 1.5 W in load shed and a few tens of grams for the heater, thermostat and harness; a rule in the operations manual and the risk that it is not followed for the operational option. The finding is carried forward as S2-DR-02 (Chapter 11), with these two options at the top.

---

## Summary

Variable and storage devices extend a fixed thermal design in four directions: phase-change capacitors absorb pulses at constant temperature, louvres and variable-emittance surfaces change a radiator's emittance, thermal switches change a joint's conductance, and coolers pump heat uphill. Each has a short sizing equation. PCM mass is the pulse energy over the latent heat, with a usable fraction and a housing; emittance and conductance ratios come from writing the hot and cold balances side by side; a cooler's achievable lift is the positive root of a quadratic in which the sink temperature appears directly, so the floor follows the sink almost kelvin for kelvin.

On EOSAT-1, the imager's own 1125 J/K and 1.7 h time constant already absorb every imaging pass, so a PCM adds nothing, and the alkanes that have the cycling data melt above the imager's operating range anyway. The FPA cooler must run at 15.7–21 % of Carnot, beyond any single-stage TEC, and it holds −15 °C only while the imager stays below about +17 °C: 1.2 K of margin in nominal operations and a 20 K shortfall in continuous hot-case imaging. A variable-emittance radiator could rescue the imager's survival but would need to switch far below the 25 °C of tested devices, or it would cost the cooler its margin on every pass. The weighted trade selects a 1.5 W payload survival heater, with the operational rule close behind and ahead if load-shed power is weighted above survival margin.

## Problems

1. **PCM for a transmitter.** A transmitter dissipates an extra 20 W for 10 minutes per orbit, and its radiator is sized for the average. What mass of eicosane and of octadecane absorbs the pulse, taking the published latent heats? *Answer: 12 kJ; 48.8 g of eicosane or 49.2 g of octadecane (about 100 g of device each at a 50 % PCM fraction).*

2. **TEC limit.** Compute the optimum-current COP of a single-stage Bi₂Te₃ TEC with ZT = 0.7 holding 258.15 K against 285.15 K, and compare it with the COP EOSAT-1's cooler needs at that lift. *Answer: 0.83 against 1.50 required.*

3. **Cooler margin in the hot case.** The imager reaches +37.9 °C while imaging continuously in the hot case. With EOSAT-1's cooler model (23 % of Carnot, 15 W, UA 0.833 W/K, 2 W detector load), find the achievable FPA temperature and the margin to the −15 °C setpoint. *Answer: floor +5.1 °C; margin −20.1 K.*

4. **Louvre range.** A radiator must reject 10 W at no more than +30 °C in the hot case and no more than 5 W at no less than +10 °C in the cold case, sink negligible. Find εA in each state and the emittance ratio, and the closed emittance if the open state is ε = 0.8. *Answer: εA 0.0209 m² open and 0.0137 m² closed; ratio 1.52; area 0.0261 m², closed ε 0.53.*

5. **Thermal switch for a battery.** A battery dissipates 1.0 W on average. Its sink is at +30 °C in the hot case, where it must stay below +40 °C, and at −15 °C in the cold case, where it must stay above +5 °C without a heater. Find the minimum on-conductance, the maximum off-conductance and the switching ratio. *Answer: 0.10 W/K, 0.05 W/K, 2:1.*

6. **Weighted trade.** Using the scores of Figure 10.3, find the weight on cold survival at which the survival heater and the operational rule tie, if any weight removed from cold survival is added to orbit-average power (the other four weights fixed). *Answer: with survival weight $w$ and power weight $0.45 - w$, the heater totals $3.50 + 2w$ and the rule $4.60 - 3w$; they tie at $w = 0.22$, where both score 3.94.*
