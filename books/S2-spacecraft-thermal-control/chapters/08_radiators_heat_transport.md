# Chapter 8 — Radiators and heat transport

> **Recommended background.** Chapter 2 (orbital loads and the Earth view factor), Chapter 3 (coatings), Chapter 5 (conduction, fins and isolating mounts) and Chapter 6 (the network solver). ECSS-E-HB-31-01 Parts 8 and 9 [HB31-P8, HB31-P9] treat heat pipes and radiators in depth; the NASA small-spacecraft state-of-the-art reports [SOA-2022-TH, SOA-2026] describe the hardware available to CubeSats. The imager island of Section 8.5 returns in Chapter 10 (devices), Chapter 11 (margins) and Chapter 15 (operations).

Every watt dissipated inside a spacecraft leaves by radiation from an external surface. Where that surface is, how much it sees of the Earth and the Sun, how well heat reaches it, and how its properties change over the mission decide the temperature of whatever it serves. On a large spacecraft the radiator is a dedicated panel, often fed by heat pipes and protected from the Sun by the attitude. On a 6U CubeSat it is whatever face the solar cells and the payload aperture leave free, and the heat reaches it through the structure, a bracket or a strap.

This chapter sizes radiators with their environmental back-load and fin efficiency, and shows that the direction a radiator faces matters as much as its coating. It treats the paths that bring heat to a radiator, from metal straps to heat pipes, including the capillary limit that decides how a heat pipe must be tested on the ground. It looks at deployable radiators as a way round the CubeSat's surface-area limit. It ends with EOSAT-1's −Z imager radiator: a thermal island, isolated from the bus, that serves an imager with a cooled focal plane. The analysis reproduces the simulator's imager temperatures, then finds two problems in the baseline: the imager falls below its survival limit in the coldest case, and the cooler model does not put the heat it lifts anywhere.

## Learning outcomes

By the end of this chapter you will be able to:

1. Size a radiator for a given rejected power, sink environment and allowable temperature, including fin efficiency and end-of-life properties.
2. Design conductive paths and straps from source to radiator and compute their temperature drop.
3. Explain the operating limits of a heat pipe (capillary, entrainment, boiling, sonic) and select a heat pipe for a small spacecraft.
4. Evaluate deployable and body-mounted radiators against the CubeSat surface-area limit.
5. Design an isolated instrument radiator and check the instrument's operating and survival limits.

---

## 8.1 Radiator sizing

### 8.1.1 Net rejection with environmental back-load

A radiator of area $A$, emittance ε and absorptance α at temperature $T$ rejects, at steady state, the power it emits minus what it absorbs from the environment:

$$Q_{\mathrm{rej}} = A\left[\varepsilon\sigma T^4 - \alpha S\,a\,F\,\overline{\max(0,\hat r\cdot\hat s)} - \varepsilon\,q_{IR}\,F - \alpha S\,\overline{\cos\theta_s}\right]$$

The terms after the emission are the orbit-average albedo, Earth infrared and direct sunlight on the surface, with $F$ the flat-plate Earth view factor (Chapter 4), $a$ the albedo, $q_{IR}$ the outgoing longwave radiation and $\theta_s$ the Sun angle on the surface. Their sum is the radiator's back-load per square metre, $q_b$, and the required area for a power $Q$ at temperature $T$ is

$$A = \frac{Q}{\varepsilon\sigma T^4 - q_b}$$

The formula has a direct consequence: a radiator is sized as much by where it points as by its coating. A white Z-93 surface (α 0.17, ε 0.92, [RP-1121]) on EOSAT-1 has three candidate orientations in the nominal nadir attitude at β −31.2° (Figure 8.1). Facing nadir, it sees the Earth with a view factor of 0.8565, and its back-load is 202.9 W/m², almost all Earth infrared. Facing the never-sunlit +Y side, it sees the Earth at the side view factor 0.2647 and no direct Sun, and its back-load is 62.7 W/m². Facing zenith, it sees no Earth but takes direct sunlight for part of every orbit, an orbit-average back-load of 63.0 W/m² through the low solar absorptance of the white paint. At +20 °C the gross emission is 385.3 W/m², so the net rejection is 182.3 W/m² facing nadir and 322.5 and 322.3 W/m² for the other two. A nadir-facing radiator needs 1.77 times the area of a +Y or zenith radiator for the same heat at the same temperature.

![Figure 8.1](figures/out/fig_S2_08_1_radiator.png)

**Figure 8.1** — Orbit-average net heat rejected per square metre by a Z-93 white radiator against its temperature, for three orientations on EOSAT-1 (nadir attitude, β −31.2°, nominal environment), with the emission alone for reference. The back-load of each orientation is given in the legend.

*[Source: `analysis/ch08_imager_radiator.py`; figure `figures/scripts/fig_S2_08_1_radiator.py`.]*

The curves also show how fast a radiator's capacity collapses as it gets colder. Facing nadir, net rejection reaches zero at −23.4 °C: a nadir radiator colder than that absorbs more from the Earth than it emits. A radiator serving a cold instrument should therefore face away from the Earth if the attitude allows. EOSAT-1's imager radiator faces nadir because the imager's aperture does, and the imager's own temperature and that of its cooled detector carry the cost (Section 8.5).

For EOSAT-1 the never-sunlit +Y face is the best radiator on the spacecraft, and the battery is mounted there for that reason (`THERMAL_MODEL.md` §3, Chapter 1). That advantage depends on the β angle staying negative all year, as it does for EOSAT-1's 10:00 LTAN orbit (−31.2° to −20.8°, Chapter 2); a spacecraft whose β changes sign has no permanently shaded face and must either flip in yaw or accept a worse radiator.

### 8.1.2 Fin efficiency and EOL margin

A real radiator is not isothermal. Heat enters it at a mounting point, a strap or a heat pipe and spreads through a plate that radiates as it conducts. Chapter 5 gave the fin efficiency η of such a plate; the radiator's effective area is $\eta A$. For a 1 mm aluminium plate fed along one edge with a 113 mm conduction length, η is about 0.9 at room temperature (Chapter 5, WE5.3); for a thinner or longer plate, or one fed at a point, η falls quickly, and a radiator that is twice as large but half as efficient gains nothing. The design moves are to feed the plate along a line rather than a point, to shorten the conduction length by adding feed points, or to thicken the plate where the heat enters.

The radiator's properties change in orbit. White paints and many other coatings darken under ultraviolet and particle radiation, raising α; ε changes little (Chapter 3). The hot case is therefore computed with end-of-life (EOL) absorptance and the cold case with beginning-of-life (BOL) values. For EOSAT-1 the EOL increment of Z-93 is extension X3, still a placeholder of +0.05 until the coating degradation data of [TP-2005-212792] are read for a three-year LEO exposure. The effect on the imager radiator is computed in Problem 8.4 as a sensitivity: per +0.05 on the Z-93 area, the −Z face absorbs 0.15 W more in the hot case and the imager runs 0.68 K warmer. The radiator's small area makes the effect small in absolute terms; on a large radiator facing the Sun, EOL absorptance can decide the size.

A sizing margin follows from both. With fin efficiency η, an EOL back-load $q_{b,\mathrm{EOL}}$ and an allowable radiator temperature $T_a$ set by the hot design limit of the unit it serves (prediction plus uncertainty, Chapter 11),

$$A_{\mathrm{design}} = \frac{Q_{\mathrm{hot}}}{\eta\left(\varepsilon\sigma T_a^4 - q_{b,\mathrm{EOL}}\right)}$$

and the same radiator must then be checked in the cold case with BOL properties, minimum dissipation and the coldest environment, where a radiator that is large enough for the hot case often makes its unit too cold. The difference between the two cases is what heaters (Chapter 9) or variable devices (Chapter 10) must cover.

---

## 8.2 Getting heat to the radiator: conduction paths and straps

Between a unit and its radiator lies a chain of conductances: the unit's case to its baseplate, the joint to a bracket or strap, the strap itself, its joint to the radiator, and the radiator's spreading. Each takes a temperature drop $Q/G$, and the drops add. A unit dissipating 3 W whose chain conducts 1.5 W/K sits 2 K above its radiator; with 0.3 W/K it sits 10 K above. The analysis is the series-parallel arithmetic of Chapter 5; the design question is which element to improve.

A thermal strap is a flexible conductor that joins two parts which must not be rigidly coupled: a unit on isolating mounts, a cryocooler cold tip, a deployable radiator across a hinge, or anything that must tolerate thermal expansion or launch vibration. Straps are made of copper, aluminium or graphite, as stacked foils or braided cables with end blocks [SOA-2022-TH §7.2.3]. For a strap of conductivity $k$, section $A$ and length $L$, $G = kA/L$, so the section needed for a given conductance grows with length:

$$A = \frac{G\,L}{k}$$

Problem 8.2 sizes a strap for 3 W with a 2 K drop ($G$ = 1.5 W/K) over 100 mm: 382 mm² of copper (about 38 × 10 mm, 0.342 kg), 972 mm² of aluminium, or 214 mm² of a pyrolytic-graphite strap with an in-plane conductivity of about 700 W/(m·K), the value one supplier quotes for its graphite-film straps [SOA-2022-TH §7.2.3]. Metal straps of that size are heavy and stiff. Graphite straps, with a far higher conductivity per unit mass, have spread to small spacecraft for that reason, and long paths are given to heat pipes. The joints at each end of a strap are part of the chain and are often its weakest elements; a strap's end blocks need flat, well-torqued interfaces or a filler (Chapter 5).

The ideal $kA/L$ overstates a real strap. A NASA chapter on strap design multiplies it by efficiency factors for the end blocks, 0.3 to 1.0, for the packing of foils or wires in the section, 0.5 to 1.0, and for the shape the strap takes when installed, 0.5 to 0.75 [NASA-STRAPS; to be confirmed against the chapter],

$$G = \eta_{\mathrm{end}}\,\eta_{\mathrm{pack}}\,\eta_{\mathrm{shape}}\,\frac{kA}{L}$$

The same source reports a measured copper foil strap of 25 foils, each 0.127 × 35 mm, 82.55 mm long, at 0.41 W/K. Its ideal value is $401 \times 111.1\times10^{-6}/0.08255 = 0.54$ W/K with the 401 W/(m·K) the source uses for copper, so the measured strap reaches 0.76 of ideal. The source gives 1700 W/(m·K) for pyrolytic graphite sheet; the 700 W/(m·K) used above is a supplier's figure for a finished graphite-film strap. With an overall efficiency of 0.5, the sections of Problem 8.2 double.

---

## 8.3 Heat pipes

### 8.3.1 Operating principle and limits

A heat pipe is a sealed tube containing a working fluid at saturation and a wick along its wall. Heat applied at one end, the evaporator, vaporises liquid; the vapour flows to the cold end, the condenser, and condenses; the wick returns the liquid to the evaporator by capillary action. Because the heat is carried as latent heat and the vapour pressure drop is small, a heat pipe moves tens of watts over tens of centimetres with a temperature drop of a few kelvin: an effective conductance far above any solid of the same size. Ammonia is the common working fluid for spacecraft temperatures; water and methanol cover other ranges.

A heat pipe stops working at one of several limits, each a different physical bottleneck [HB31-P8].

- *Capillary limit.* The wick can sustain a pressure difference $\Delta p_{\mathrm{cap}} = 2\sigma_l/r_{\mathrm{eff}}$, with $\sigma_l$ the liquid's surface tension and $r_{\mathrm{eff}}$ the effective pore or groove radius. The liquid and vapour pressure drops along the pipe, plus any gravitational head, must stay below it. It is the limit that usually governs at spacecraft temperatures.
- *Entrainment limit.* At high vapour velocity the counter-flowing vapour shears liquid out of the wick surface and carries it back to the condenser.
- *Boiling limit.* At high radial heat flux, vapour bubbles form inside the wick at the evaporator and block liquid return.
- *Sonic limit.* At low temperature, when the vapour density is low, the vapour flow chokes at the evaporator exit.
- *Viscous limit.* At very low temperature the vapour pressure is too small to drive the vapour against viscous drag.

For the capillary limit, neglecting the vapour pressure drop (small for most spacecraft pipes) and modelling the wick as a porous path of permeability $K$ and liquid flow area $A_w$, the liquid pressure drop over an effective length $L_{\mathrm{eff}}$ at heat load $Q$ is $\mu_l L_{\mathrm{eff}} Q/(\rho_l h_{fg} K A_w)$. Setting it equal to the capillary pressure minus the gravitational head $\rho_l g h$ gives

$$Q_{\mathrm{cap}} = \frac{\rho_l\,h_{fg}}{\mu_l}\,\frac{K A_w}{L_{\mathrm{eff}}}\left(\frac{2\sigma_l}{r_{\mathrm{eff}}} - \rho_l g h\right)$$

The fluid properties gather into the liquid transport factor (merit number) $N_l = \rho_l\sigma_l h_{fg}/\mu_l$, which ranks working fluids at a given temperature; the wick geometry gathers into $K A_w/r_{\mathrm{eff}}$, which ranks wicks.

**Worked example 8.1a — Capillary limit of a grooved ammonia heat pipe.**

*Inputs.* An axially grooved aluminium–ammonia pipe, 400 mm long with an effective length of 300 mm, with 20 rectangular grooves 0.4 mm wide and 0.8 mm deep. For narrow grooves, $K A_w = N w^3 d/12$ (laminar flow between parallel walls) and $r_{\mathrm{eff}} = w$. Ammonia at 20 °C, with rounded property values that this book has not checked against a primary property database: liquid density 610 kg/m³, surface tension 0.021 N/m, latent heat 1.19 MJ/kg, liquid viscosity 1.4 × 10⁻⁴ Pa·s. They are adequate to show the method and must be replaced from a property database for design use.

*Results.* $N_l$ = 1.09 × 10¹¹ W/m²; $K A_w$ = 8.53 × 10⁻¹⁴ m⁴; capillary pressure 105 Pa. In orbit, with no gravity head, the capillary limit is 155 W, a transport capability $Q L_{\mathrm{eff}}$ of 46.5 W·m. On the ground, the 105 Pa supports a column of liquid ammonia only 17.5 mm high: with the evaporator raised 17.5 mm above the condenser, a tilt of 2.5° over the pipe's length, capillary pumping stops (Figure 8.2).

*Sanity check.* Dimensions: $\rho_l h_{fg}/\mu_l$ has units (kg/m³)(J/kg)/(Pa·s) = W/(m³·Pa); multiplied by $K A_w/L_{\mathrm{eff}}$ in m³ and by a pressure in Pa, it gives W. Limiting case: at $h$ = 0 the ground and orbit limits coincide, and the limit falls linearly to zero with adverse elevation, as the formula requires. A transport capability of tens of watt-metres is the order quoted for small grooved pipes.

![Figure 8.2](figures/out/fig_S2_08_2_hp_limits.png)

**Figure 8.2** — Capillary limit of the 20-groove ammonia heat pipe of Worked example 8.1a against the adverse elevation of its evaporator in a ground test. Fluid properties are rounded assumptions for illustration.

*[Source: `analysis/ch08_imager_radiator.py` (heat pipe section); figure `figures/scripts/fig_S2_08_2_hp_limits.py`.]*

### 8.3.2 Small-spacecraft heat pipes and testing orientation

The example explains the most important practical fact about spacecraft heat pipes: they are designed for zero gravity and barely work against gravity on the ground. Every ground test of a heat pipe, from acceptance of the pipe itself to the spacecraft thermal-balance test, must therefore set the pipe level to within a few millimetres, or with its evaporator slightly below the condenser (reflux), and the test plan must say which. A pipe tested with its evaporator a few millimetres high will appear to fail; a pipe tested in reflux will appear better than in orbit. The ECSS standard for two-phase heat transport equipment governs the qualification of heat pipes and loop heat pipes [ECSS-E-ST-31-02C]; the edition listed in SOURCES.md is dated 2012 and its page states that Rev.1 of 15 March 2015 replaces it, and Rev.1 should be consulted for current requirements. Chapter 13 returns to orientation in the spacecraft thermal-vacuum test.

Heat pipes have flown on small spacecraft for two decades. The NASA small-spacecraft report lists the 92 kg BIRD satellite (2001), which used grooved cylindrical pipes to join satellite segments, and the 50 kg SDS-4 (2012), which carried a flat-plate heat pipe experiment; at CubeSat scale it lists thin flexible two-phase spreaders such as one flown on the 6U TechEdSat-10 in 2020, and flexible oscillating heat pipes with conductances of the order of 1.7 W/K at 50 °C [SOA-2022-TH §7.2.9]. The 2026 edition of the report surveys the same families [SOA-2026 Ch. 7]. For a 6U CubeSat dissipating tens of watts over distances of 10 to 30 cm, a heat pipe is rarely needed: Chapter 5 showed that a few screws and a 1 mm aluminium skin conduct 1.5 W/K. Heat pipes earn their place when a concentrated load must reach a distant or deployable radiator, when a long isothermal surface is needed (an instrument bench, a battery pack), or when the dissipation per unit volume is high.

---

## 8.4 Deployable radiators and surface-area limits

A CubeSat's radiating area is fixed by its envelope: 0.2838 m² for EOSAT-1's six faces, of which most is solar cells. When internal dissipation grows, as it does with high-rate transmitters, electric propulsion or onboard processing, the faces cannot reject it at acceptable temperatures, and the options are to raise the radiator temperature, reduce the dissipation, or add area outside the envelope.

Deployable radiators add area in the same way deployable solar arrays add generating area: a panel stowed against the body for launch and hinged out in orbit, with heat carried across the hinge by a flexible strap or a heat pipe. The NASA report describes a commercial 100 W deployable radiator, a graphite-based design quoted at about 300 W per metre of length at a 100 °C rejection temperature for a 20 cm prototype with 80 % fin efficiency, and a JPL-led design that stows within a 3U CubeSat [SOA-2022-TH §7.2.8]. The costs are mass, a deployment mechanism with its own failure modes, a hinge conductance that limits the heat delivered (EOSAT-1's solar wings are tied to the body through only 0.05 W/K, `tcs.yaml`), and a second surface that must be kept out of the Sun if it is to work as a cold radiator.

The other response to a surface-area limit is architectural: group the units into thermal zones that share radiators and heaters according to their temperature ranges, so that the cold-tolerant units take the worse faces and the narrow-range units get the best. The Lunar IceCube 6U mission organised its thermal design in exactly this way under a surface-area limit [SSC21-P2-20]. EOSAT-1 does the same on a small scale: the battery on the never-sunlit +Y wall, the imager on its own island at −Z, and the electronics on the structure between them.

---

## 8.5 EOSAT-1's −Z imager radiator: an instrument thermal island

### 8.5.1 The island

The imager (a TriScape100-class instrument: 1.1 kg, 2.35 W idle and 5.50 W imaging, operating −10 to +50 °C, survivable −25 to +65 °C [TriScape100], extension X1) looks through the −Z nadir face. Its focal plane array (FPA) is cooled to −15 °C by a 15 W miniature cooler (`tcs.yaml`). The −Z face is the imager's radiator: 85 % Z-93 white and 15 % black aperture and baffle, area-weighted α 0.2795, ε 0.914, 0.0226 m². The imager is bolted to the radiator by 1.5 W/K and isolated from the frame by 0.02 W/K; the radiator is isolated from the frame by 0.04 W/K and by a low-emittance back (0.003 m²) (Figure 8.3). Chapter 5 showed that eight 15 mm titanium standoffs and two G-10 washers give those isolating values.

The reason for the island is in the configuration's own notes: the cooler's lift falls as its sink, the imager, gets warmer, and the bus runs much warmer when the cooler is on. Tying the imager to the frame would put the cooler's sink at bus temperature. With the island, the imager follows its radiator, which follows the Earth it faces.

The FPA is modelled in the simulator as a controlled node: the cooler drives it towards its setpoint, but never below a floor equal to the imager temperature minus the lift the cooler can achieve. The lift law, derived in `tcs_basic._fpa_achievable_lift_k` and re-derived in `analysis/ch08_imager_radiator.py`, treats the FPA as coupled to the imager by a parasitic conductance $UA = C/\tau$ = 100/120 = 0.833 W/K, and the cooler as a machine with a fixed fraction (0.23) of the Carnot coefficient of performance at its 15 W input. Steady state requires the heat pumped, $UA\cdot\mathrm{lift} + q_{\mathrm{load}}$, to equal the cooler's COP times its input, with COP = $0.23\,T_c/\mathrm{lift}$; with $\eta P$ = 0.23 × 15 = 3.45 W and $T_h$ the imager temperature, the lift is the positive root of a quadratic:

$$\mathrm{lift} = \frac{\sqrt{b^2 + 4\,UA\,\eta P\,T_h} - b}{2\,UA}, \qquad b = q_{\mathrm{load}} + \eta P$$

The script reproduces the three lift values recorded in `tcs.yaml` (32.35, 31.24 and 32.83 K for a +12 °C sink idle, +12 °C imaging with the 2 W detector load, and +20 °C idle) to the quoted digits. Chapter 10 discusses the cooler model itself.

![Figure 8.3](figures/out/fig_S2_08_3_island.png)

**Figure 8.3** — The EOSAT-1 imager thermal island. Left: its network, with the isolating couplings in orange. Right: the imager's orbit-average temperature from the island model and from the simulator in three cases, with the FPA cooler's achievable floor against the −15 °C setpoint and the −3 °C imaging limit.

*[Source: `analysis/ch08_imager_radiator.py`; figure `figures/scripts/fig_S2_08_3_island.py`.]*

### 8.5.2 Imager radiator capacity by mode

**Worked example 8.1 — Imager radiator capacity.**

*Inputs.* The island as above. Imager dissipation 2.4 W in standby and 5.5 W imaging (`eps.yaml`); FPA detector load 2 W while imaging (`tcs.yaml fpa_imaging_load_w`). Orbit-average absorbed heat on the −Z face from the Chapter 6 flux model at β −30.44°: 5.04 W in the nominal environment, 5.61 W in the hot one. Structure temperature taken from the simulator's run of each case (`network_summary.json`): +9.9 °C nominal with the cooler off, +23.1 °C with the cooler running (the configuration before 3 November 2026, when standby ran the cooler), +27.7 °C in the hot case imaging all orbit.

*Method.* Steady orbit-average balance of the two island nodes (imager and −Z panel) with the structure prescribed; then the FPA floor from the lift law with the imager as sink. Check against the full transient network of Chapter 6 and the simulator.

*Results.* Table 8.1.

**Table 8.1** — EOSAT-1 imager island by case: island model against the simulator, and the FPA cooler's achievable floor.

| Case | Imager, island (°C) | Imager, simulator (°C) | −Z panel, island / simulator (°C) | FPA floor (°C) | Margin to −15 °C (K) |
|---|---|---|---|---|---|
| Nominal, cooler off (standby, 2.4 W) | +10.9 | +10.9 | +9.3 / +9.3 | −21.4 | +6.4 |
| Cooler running in standby (configuration before 2026-11-03) | +16.5 | +16.4 | +14.8 / +14.7 | −16.1 | +1.1 |
| Hot, imaging all orbit (5.5 W, 2 W detector load) | +38.0 | +37.9 | +34.5 / +34.4 | +5.3 | −20.3 |

*[Source: `analysis/ch08_imager_radiator.py` WE8_1; simulator values `docs/plan_2026-11/obc_thermal/network_summary.json`.]*

*Sanity check.* The two-node island reproduces the simulator within 0.15 K in every case, and agrees with the full Chapter 6 network (hot case imager +38.03 °C in both). The island's sensitivities make physical sense: the imager rises 5.10 K per watt dissipated on the island, because the island's exits are the radiator's linearised radiative conductance, 0.136 W/K at its hot-case temperature, and 0.06 W/K of isolation, and it rises only 0.37 K per kelvin of structure temperature, the isolation doing its job.

*Reading the result.* In nominal operations with the cooler off until imaging, the FPA has 6.4 K of margin to its −15 °C setpoint, and the cooler can bring it to setpoint from the standby equilibrium (the simulator measures 378 s to `fpa_ready`, `OBC_THERMAL_ANALYSIS.md` §8.6). Running the cooler continuously, as standby used to, warms the whole bus by about 13 K (Chapter 6, Problem 6.6) and leaves only 1.1 K of FPA margin. Imaging all orbit in the hot case takes the imager to +38 °C and the FPA floor to +5.3 °C, 8.3 K above the −3 °C imaging limit, so the cooler loses the detector. That case is an operations limit (sustained imaging duty in the hot season, Chapter 15) and a design driver for any future growth of the imager's dissipation. A deployable or larger radiator could buy back some of it, but Problem 8.5 shows how little: 51 cm² of additional nadir-facing radiator, perfectly coupled, lowers the hot imaging case by 5 K and leaves the FPA floor at +0.5 °C, still above the imaging limit.

### 8.5.3 Survival of the uncooled imager

**Worked example 8.2 — The imager in the cold-season load shed.**

*Inputs.* The simulator's coldest case: the load shed in the cold season (1322 W/m², albedo 0.25, OLR 218 W/m²), only the OBC and receiver powered (7.5 W), the AOCS line off so the body drifts, heater lines off, the imager unpowered. TriScape100 survivable range −25 to +65 °C [TriScape100], extension X1. Prediction uncertainty before correlation 10 K (extension X2).

*Method.* The full network of Chapter 6 with the simulator's tumbling averages (as in Chapter 7, WE7.3); the island model with the network's structure temperature as a check; options sized with the island model.

*Results.* The network puts the imager at −29.0 °C orbit average (−30.2 to −27.6 °C) with the structure at −12.0 °C; the island model with that structure temperature gives −29.0 °C. The simulator gives −26.7 °C (−30.8 to −24.0 °C) with its structure at −11.4 °C (`OBC_THERMAL_ANALYSIS.md` §8.1).

*Sanity check.* The island model and the network agree to 0.01 K, which checks the island reduction. The book's network runs the imager 2.3 K colder than the simulator in this case and its structure 0.6 K colder; the difference has the same origin as the end-to-end differences of Chapter 6 (array extraction and attitude averaging under the tumbling model), and both models put the imager below its limit.

*Design-review finding S2-DR-02 — imager below its survival limit in the cold-season load shed.* This is the finding the series baseline assigns to S2 ("imager survival in the cold load-shed case", `books/kit/EOSAT1_SERIES_BASELINE.md`), first raised in Chapter 1 and carried into the margin table of Chapter 11; this section supplies its analysis and options. On the simulator's own numbers, the orbit-average imager temperature is 1.7 K below the −25 °C survivable limit and its orbit minimum 5.8 K below; on the book's network the minimum is 5.2 K below. With the 10 K pre-correlation uncertainty applied, the design must hold the imager at −15 °C in this case, a shortfall of about 12 K on the simulator's mean. The options, sized with the island model at the network's structure temperature:

1. *Survival heater on the imager.* A heater on the imager's body holding −15 °C orbit average needs 1.89 W; holding −25 °C with no uncertainty would need 0.52 W. Under thermostat in the load shed it competes with the battery heater for a small energy budget, but 1.9 W is a quarter of the battery heater's 8 W. This is the conventional fix.
2. *Keep the imager in standby during load shed.* Its own 2.4 W standby dissipation holds it at −11.4 °C (island) or −10.8 °C (full network), comfortably above −15 °C. It needs no new hardware: an FDIR and procedure change that removes the payload from the load-shed list, at the cost of 2.4 W of load in the mode designed to save power. It also keeps the payload electronics powered in the mode where their failure would be hardest to recover.
3. *Couple the imager more strongly to the frame.* A payload-to-structure conductance of 0.64 W/K would hold −15 °C. It would also cool the imager in the hot imaging case from +38.0 to +30.1 °C (FPA floor −2.2 °C), which helps, but it defeats the isolation that protects the cooler when the bus is warm, and it couples the imager to every bus transient.
4. *Variable-emittance radiator.* A −Z surface whose emittance falls when cold (Chapter 10) attacks the cause, the radiator's loss to space, at higher technology risk.
5. *Accept the exceedance with a waiver.* Possible only with the supplier's evidence that the instrument survives −31 °C non-operating, which the datasheet does not provide.

The book recommends option 2 for the baseline, because it costs nothing in hardware and the load-shed power budget can carry 2.4 W (Chapter 9 checks the energy), with option 1 as the design fallback if the power budget cannot. The configuration is not changed by this chapter. The finding also explains a simulator behaviour: the FPA limit monitors are gated off when the payload is unpowered (`OBC_THERMAL_ANALYSIS.md` §8.6), because the uncooled imager at −23 to −27 °C would otherwise raise FPA alarms; gating removes false alarms but also removes the only telemetry warning that the imager is near its survival limit, which option 2 would make unnecessary.

### 8.5.4 Bus heat rejection

**Worked example 8.3 — How much heat can the bus reject?**

*Inputs.* The body's emitting area $\sum\varepsilon A$ = 0.2470 m²; orbit-average absorbed environmental heat on the body at β −30.44° from the Chapter 6 flux model, 62.71 W nominal and 67.23 W hot; internal dissipation 23.65 W (cooler off), 38.46 W (cooler running) and 41.64 W (hot imaging).

*Method.* Single-node equilibrium (Chapter 6); the dissipation that keeps the body at +30 °C in the hot case.

*Results.* The single node sits at +7.1 °C with the cooler off, +18.4 °C with it running, and +23.8 °C in the hot case; the simulator's structure node is 2.9 to 4.8 K warmer (+9.9, +23.1, +27.7 °C), the larger difference occurring when the cooler's 15 W is dumped into the structure node rather than spread. The body can reject 51.1 W of internal dissipation in the hot environment before its single-node temperature reaches +30 °C, 9.4 W more than the hot imaging case.

*Sanity check.* The slope $dT/dP$ is 0.72 K/W at 38.5 W, consistent with the network's 0.85 K/W for heat entering at the structure (Problem 6.6) and the simulator's "about 1 K per watt" between modes.

*Reading the result.* EOSAT-1's body faces are its bus radiator, and they have headroom of roughly 10 W in the hot case before the structure reaches +30 °C; with the structure node running 4 K above the single node, the useful headroom is smaller. Growth in transmitter or processing dissipation beyond that would need a dedicated radiator, most naturally on the +Y face.

### 8.5.5 The cooler's missing heat path

The island analysis exposes a second baseline problem. In the simulator, the FPA node's exchange with the imager is only the change in its own stored energy, $C\,dT/dt$ (`tcs_basic.py`, FPA step). Once the FPA is held at its setpoint, that exchange is zero. The lift law, however, assumes the cooler is pumping $UA\,(T_{\mathrm{imager}} - T_{\mathrm{FPA}})$ through a 0.833 W/K parasitic: 26.2 W when the imager is at +16.5 °C and the FPA at −15 °C. In a real instrument, that heat would leave the imager (cooling it) and be rejected, together with the cooler's 15 W input, at the cooler's hot side. The simulator applies only the 15 W input to the structure.

*Design-review finding S2-DR-07 — FPA cooler heat not routed in the network.* If the 0.833 W/K parasitic is taken as physical and the lifted heat is removed from the imager node, the island settles with the imager at −10.0 °C, the cooler lifting 4.2 W at a COP of 0.28, and 4.2 W more rejected to the structure (about 3 K of bus warming). The imager would then be 26 K colder than the simulator shows in the cooler-running case, and the cooler would be far from its limit, which contradicts the margin the simulator displays. If instead the parasitic is a physically smaller conductance, say 0.05 W/K (an assumption, of the order expected for a detector on a cold finger), the lifted heat is 1.2 W at a COP of 0.08, the imager settles at +9.3 °C, and the cooler's margin would be set by its own capacity rather than by the parasitic. The analysis is in `analysis/ch08_imager_radiator.py` (`finding_cooler`). The options are:

1. *Keep the controlled-node abstraction for operations training*, documenting that the cooler's floor and margin telemetry (0x0424, 0x0425) are a teaching model whose heat does not appear in the network. Lowest cost; the imager temperatures stay as they are.
2. *Route the heat with the configured UA*: remove $UA\,\Delta T + q_{\mathrm{load}}$ from the imager node and add it to the structure. Energy-consistent, but the imager and the cooler margin both change markedly and the FPA envelope derived from the current model (`tcs.yaml fpa_envelope`) would need rederiving.
3. *Replace the parasitic with a physical cold-finger model*: a small parasitic conductance from the supplier's data, the cooler's capacity curve, and the heat routed as in option 2. Most faithful; it needs instrument data that the configuration does not yet have.

The book recommends option 1 for the current simulator, with the limitation stated wherever the FPA margin is taught (Chapters 10 and 15), and option 3 when instrument data are available; P1, *Optical Payloads*, is the natural owner of the cold-finger model. Neither this finding nor S2-DR-02 changes the configuration.

---

## Summary

A radiator's net rejection is its emission minus its environmental back-load, and the back-load depends on where it faces: on EOSAT-1 a white radiator facing nadir carries 202.9 W/m² of back-load and needs 1.77 times the area of one on the never-sunlit +Y face or facing zenith. Fin efficiency reduces the effective area, and end-of-life absorptance raises the hot-case back-load. Heat reaches a radiator through a chain of conductances whose drops add; metal straps are heavy for their conductance, graphite straps lighter, and heat pipes move tens of watts over tens of centimetres, but their capillary pumping is so weak against gravity (17.5 mm of ammonia head in the example) that ground tests must be level or in reflux. Deployable radiators and zoning answer the CubeSat's surface-area limit. EOSAT-1's imager sits on a thermal island on its −Z radiator; a two-node island model reproduces the simulator within 0.15 K, gives the FPA 6.4 K of cooler margin in nominal operations and none in sustained hot-case imaging, and finds two baseline problems: the unpowered imager falls below its −25 °C survival limit in the cold-season load shed (S2-DR-02, recommended fix: keep it in standby, 2.4 W), and the cooler's lifted heat is not routed in the network (S2-DR-07).

---

## Problems

1. **Radiator area.** Size a Z-93 radiator (α 0.17, ε 0.92) to reject 10 W at +20 °C on EOSAT-1 in the nominal nadir attitude at β −31.2°, facing (a) nadir, (b) zenith, (c) the never-sunlit +Y side. Use the back-loads of Section 8.1.1.
2. **Strap.** Size a 100 mm strap to carry 3 W with a 2 K drop, in OFHC copper, 6061 aluminium and a graphite strap of 700 W/(m·K). Give the copper strap's mass. Which would you choose for a unit on isolating mounts, and why? Then repeat the copper sizing with an overall strap efficiency of 0.5 (Section 8.2).
3. **Capillary limit.** For the grooved pipe of Worked example 8.1a, verify the in-orbit capillary limit and find the adverse elevation at which pumping stops. What does the result require of a thermal-vacuum test with the pipe installed?
4. **End-of-life penalty.** If the absorptance of the Z-93 part of the −Z face rises by 0.05 over three years (the extension X3 placeholder), how much more heat does the face absorb in the hot case and how much warmer does the imager run while imaging?
5. **Deployable radiator.** What area of additional nadir-facing Z-93 radiator, perfectly coupled to the −Z panel, would lower the imager by 5 K in the hot imaging case? Would it restore the FPA's ability to reach the −3 °C imaging limit?
6. **Imager survival.** For the cold-season load shed, compare three choices: a survival heater holding −15 °C, keeping the imager in standby, and tolerating the exceedance. Give the heater power, the standby temperature, and the conditions under which you would accept the third choice.
7. **Isolation.** Double the imager-to-structure isolation conductance from 0.02 to 0.04 W/K. Compute the imager temperature in the nominal (cooler off), survival and hot imaging cases, and comment on the direction of each change.

### Answers

1. (a) 0.0548 m² (net 182.3 W/m²); (b) 0.0310 m² (322.3 W/m²); (c) 0.0310 m² (322.5 W/m²). None fits on EOSAT-1's 0.0226 m² −Z face; (a) would need 2.4 times its area.
2. $G$ = 1.5 W/K. Copper 382 mm² (0.342 kg); aluminium 972 mm²; graphite 214 mm². The graphite strap: lightest and most flexible, so it adds conductance without stiffening the isolating mount; its end blocks need good joints. With an overall efficiency of 0.5 the copper strap needs 764 mm² and weighs 0.684 kg.
3. 155 W (transport 46.5 W·m); pumping stops at 17.5 mm of adverse elevation (2.5° over 400 mm). The test set-up must level the pipe to well within that, or deliberately run in reflux and state the correction.
4. +0.15 W absorbed; the imager runs 0.68 K warmer (+38.7 °C).
5. 0.0051 m² (51 cm²). No: the FPA floor falls only to +0.5 °C, still above −3 °C.
6. Heater 1.89 W for −15 °C orbit average (0.52 W for −25 °C); standby holds −11.4 °C (island model). Tolerate only with supplier evidence of non-operating survival below −31 °C and an accepted waiver.
7. Nominal +10.9 → +10.8 °C; survival −29.0 → −26.7 °C; hot imaging +38.0 → +37.1 °C. Stronger coupling pulls the imager towards the structure: warmer when the bus is the warmer of the two (survival), cooler when the imager is hotter (hot imaging); in the nominal case the two are close and little changes.

*[Source: answers from `analysis/ch08_imager_radiator.py`; see `analysis/NUMBERS_ch08.md`.]*
