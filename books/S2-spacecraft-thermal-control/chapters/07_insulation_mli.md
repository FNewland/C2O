# Chapter 7 — Insulation: MLI and low-emittance finishes

> **Recommended background.** Chapter 3 (surface properties) and Chapter 4 (parallel-plate exchange). The construction guidance comes from NASA's *Multilayer Insulation Material Guidelines* [TP-1999-209263], the design correlation from the Lockheed study NASA-CR-134477 [CR-134477], and the CubeSat cautions from the NASA small-spacecraft state-of-the-art report [SOA-2022-TH]. ECSS-E-HB-31-01 Part 7 [HB31-P7] covers insulations in more depth. The battery case of Section 7.5 uses the network solver of Chapter 6.

Multilayer insulation (MLI) is the gold or silver blanket that wraps most large spacecraft. It is the most effective insulation available in vacuum, and it is easy to use badly. Its performance per square metre in a laboratory calorimeter can be a hundred times better than on a small, penetrated, hand-made blanket on a real spacecraft. On a CubeSat, external MLI is rare, and for a reason that has nothing to do with blanket quality: a small spacecraft with body-mounted solar cells is already in thermal balance near room temperature with its faces bare, and the deployer it rides in is hostile to blankets.

This chapter derives the effective emittance of an ideal stack of radiation shields, then shows why real blankets are worse: conduction through the spacers, which the Lockheed layer-density correlation captures, and seams, holes and edges, which no correlation captures well. It describes how blankets are built, vented and grounded, using the NASA guidelines. It then argues, with EOSAT-1's numbers, why the spacecraft flies no external MLI, and asks whether insulating the battery would help its heater budget, a question that exposes a missing coupling in the configuration.

## Learning outcomes

By the end of this chapter you will be able to:

1. Derive the effective emittance of an ideal N-shield blanket and explain why real blankets perform worse.
2. Use the layer-density correlation of NASA-CR-134477 and an effective-emittance model for design.
3. Describe the construction of an MLI blanket (layers, separators, venting, grounding, seams) following NASA/TP-1999-209263.
4. Explain why most LEO CubeSats fly no external MLI and when internal blankets or low-emittance finishes help.
5. Evaluate an insulated battery or detector against its heater budget.

---

## 7.1 Radiation shields in series

### 7.1.1 Ideal N-layer result

Two large parallel grey plates at $T_1$ and $T_2$ with emittances $\varepsilon_1$ and $\varepsilon_2$ exchange, per unit area (Chapter 4),

$$q = \frac{\sigma\left(T_1^4 - T_2^4\right)}{\dfrac{1}{\varepsilon_1} + \dfrac{1}{\varepsilon_2} - 1}$$

Insert a thin shield between them, of emittance $\varepsilon_s$ on both sides, with no conduction across the gaps. At steady state the same flux $q$ crosses both gaps, so the two gap resistances add. With $N$ shields, there are $N + 1$ gaps in series. If the boundaries and every shield share one emittance $\varepsilon$, each gap has the resistance $2/\varepsilon - 1$ (in units of $1/\sigma$ per square metre) and the stack transmits

$$q = \varepsilon^*\sigma\left(T_1^4 - T_2^4\right), \qquad \varepsilon^* = \frac{1}{(N+1)\left(\dfrac{2}{\varepsilon} - 1\right)}$$

$\varepsilon^*$ is the effective emittance of the blanket: the emittance a single surface would need to leak the same heat to a boundary at the outer temperature. For different boundary emittances $\varepsilon_{\mathrm{in}}$ and $\varepsilon_{\mathrm{out}}$ the first and last gaps change and

$$\frac{1}{\varepsilon^*} = \left(\frac{1}{\varepsilon_{\mathrm{in}}} + \frac{1}{\varepsilon} - 1\right) + (N-1)\left(\frac{2}{\varepsilon} - 1\right) + \left(\frac{1}{\varepsilon} + \frac{1}{\varepsilon_{\mathrm{out}}} - 1\right)$$

With no shield the general form reduces to the parallel-plate result, and with all emittances equal it reduces to the simple form above (`analysis/ch07_mli.py` verifies both to round-off).

**Worked example 7.1 (first part) — the ideal blanket.**

*Inputs.* Twenty shields of vacuum-aluminised film with ε = 0.03 on both sides, boundaries of the same emittance.

*Result.* $\varepsilon^* = 1/(21 \times 65.67) = 7.25\times10^{-4}$. With ε = 0.031, the value measured on the Lockheed specimens [CR-134477], $\varepsilon^* = 7.50\times10^{-4}$. The zero-shield check gives 0.01523, the parallel-plate value for two surfaces of 0.03.

*Interface note.* D1, *Concurrent Spacecraft Design*, §9.4.7 quotes $\varepsilon^* \approx 0.002$ for the same twenty layers; the ideal formula gives 7.25 × 10⁻⁴, and D1's own printed expression gives 7.61 × 10⁻⁴ (NUMBERS H7). The editor has been asked to reconcile the two volumes. As the next section shows, 0.002 is close to what a real blanket of moderate layer density achieves, so D1's number may be a practical value presented as an ideal one.

*[Source: `analysis/ch07_mli.py`; NUMBERS.md H7.]*

The ideal result shows where MLI's performance comes from. A single low-emittance surface ($\varepsilon$ = 0.03) already reduces radiation by a factor of about 30 against a black one; twenty such shields reduce it by another factor of 21. The ideal blanket's effective emittance falls as $1/(N+1)$, so doubling the layer count nearly halves the leak, if nothing else carried heat.

### 7.1.2 Conduction through spacers and the layer-density correlation

Shields touching each other would conduct, so each pair is separated by a spacer: a fine net of polyester (Dacron) or aramid (Nomex), about 0.16 mm thick in the NASA guidelines' examples [TP-1999-209263 Table 3], or a crinkled or dimpled film. The spacer touches the shields at its knots and threads, and heat conducts through those contacts. The tighter the layers are packed, the more contacts per unit area and the more solid conduction. Residual gas adds a third path until the blanket has vented to a pressure below about 10⁻⁵ torr [TP-1999-209263 §3.2].

The Lockheed study for NASA measured the heat flux through flat calorimeter specimens of 20 and 80 shields at three layer densities, with boundary temperatures from about 39 K to 389 K, and fitted correlations of the form solid conduction plus radiation [CR-134477]. For double-aluminised Mylar with preconditioned silk-net spacers, its Eq. (4-14) is

$$q = \frac{C_s\,\bar{N}^{2.56}\,T_m}{N_s + 1}\,(T_H - T_C) + \frac{C_r\,\varepsilon_{TR}}{N_s}\left(T_H^{4.67} - T_C^{4.67}\right)$$

with $q$ in W/m², temperatures in K, layer density $\bar{N}$ in layers per centimetre, $N_s$ the number of shields, $\varepsilon_{TR}$ = 0.031 the room-temperature emittance of the shields, $C_s = 8.95\times10^{-8}$ and $C_r = 5.39\times10^{-10}$. The report states that the equation fits its data to within about ±10 % for most points. The first term is solid conduction, proportional to a high power of layer density; the second is radiation, with an exponent above 4 that reflects the emittance of aluminium rising with temperature. This book takes $T_m$ as the mean of the boundary temperatures, which is the usual reading; the excerpt of the report used here does not define it explicitly. Dividing $q$ by $\sigma(T_H^4 - T_C^4)$ gives an effective emittance that can be compared with the ideal result.

*[Source: CR-134477 §4.1.6.2, Eq. (4-14), p. 4-30.]*

**Worked example 7.1 (second part) — the correlated blanket.**

*Inputs.* Twenty shields, boundaries 290 K and 250 K (a blanket on a room-temperature unit facing a cold enclosure), layer densities of 10, 20, 30 and 60 layers/cm.

*Results.* Table 7.1.

**Table 7.1** — Heat flux and effective emittance of a 20-shield blanket between 290 K and 250 K from the NASA-CR-134477 correlation, against the ideal value.

| Layer density (layers/cm) | $q$ (W/m²) | Solid conduction share | $\varepsilon^*$ |
|---|---|---|---|
| 10 | 0.149 | 11 % | 8.28 × 10⁻⁴ |
| 20 | 0.230 | 43 % | 1.28 × 10⁻³ |
| 30 | 0.410 | 68 % | 2.28 × 10⁻³ |
| 60 (compressed) | 1.77 | 93 % | 9.87 × 10⁻³ |
| Ideal shields, ε = 0.031 | — | 0 | 7.50 × 10⁻⁴ |

*[Source: `analysis/ch07_mli.py` WE7_1.]*

*Sanity check.* The radiation term alone gives $\varepsilon^* = 7.35\times10^{-4}$, within 2 % of the ideal $7.50\times10^{-4}$ for the same shield emittance: the empirical radiation term and the ideal analysis agree where they should, which checks both the coefficients and the units. The solid term rises as $\bar{N}^{2.56}$, so tripling the density from 20 to 60 layers/cm multiplies it by 16.7.

Figure 7.2 plots the effective emittance against the number of shields. The ideal curve falls as $1/(N+1)$. The correlated curves fall more slowly and flatten, because adding shields at a fixed layer density adds thickness and solid contacts as well as gaps; and they sit higher for denser packing. In the laboratory, a good blanket reaches $\varepsilon^*$ of about $10^{-3}$. The shaded band, 0.01 to 0.05, marks the range the EOSAT-1 design note itself suggests for adding an effective-emittance blanket to the model (`THERMAL_MODEL.md` §7). The gap between the two is the subject of the next section.

![Figure 7.2](figures/out/fig_S2_07_2_eps_eff.png)

**Figure 7.2** — Effective emittance of a blanket against the number of reflector layers: ideal radiation-only shields (ε = 0.031) and the NASA-CR-134477 Eq. (4-14) correlation at 10, 20 and 30 layers/cm, boundaries 290 K and 250 K. The shaded band is the 0.01–0.05 range often assumed for small, penetrated blankets.

*[Source: `analysis/ch07_mli.py`; figure `figures/scripts/fig_S2_07_2_eps_eff.py`.]*

---

## 7.2 Real blankets: seams, penetrations, edges, compression

A flight blanket differs from a calorimeter specimen in every way that matters. It has edges, where the layers end and heat can flow around them; seams, where two blankets overlap or butt together; penetrations for cables, brackets and sensors; fasteners, stitching and tape that pierce all the layers; and it is compressed wherever it is pressed against a corner or held by a strap. Each of these is a local path whose effective emittance is close to that of the surfaces it connects, which for bare metal or painted structure is 0.1 to 0.9, against $10^{-3}$ for the blanket. Because the paths act in parallel with the blanket, a small area fraction can dominate the total.

A simple area-weighted model makes the point. A blanket of effective emittance $\varepsilon_b$ with a fraction $f$ of its area occupied by a defect of effective emittance $\varepsilon_d$ behaves as

$$\varepsilon^*_{\mathrm{real}} = (1 - f)\,\varepsilon_b + f\,\varepsilon_d$$

For the 20-layer blanket at 20 layers/cm ($\varepsilon_b = 1.28\times10^{-3}$), a seam occupying 5 % of the area in which two surfaces of emittance 0.8 face each other across a gap ($\varepsilon_d = 1/(2/0.8 - 1) = 0.667$) raises the effective emittance to 0.0346, a factor of 27 (Problem 7.3). A single 10 mm hole through a 0.01 m² blanket, treated as a black aperture, raises it from $1.28\times10^{-3}$ to $9.1\times10^{-3}$ (Problem 7.4). The model is crude, since the heat flowing through a seam also depends on the conduction along the overlapped layers, but it shows the scaling: on a small blanket, the edges and penetrations set the blanket's performance.

The NASA small-spacecraft report makes the same observation qualitatively: blanket efficiency falls as blanket size decreases, because heat flow increases near the edges, and the attachment method strongly affects performance [SOA-2022-TH §7.2.2]. Compression is the other enemy. The same report warns that MLI performance drops drastically when compressed, because compression creates a conductive short. The correlation quantifies it: squeezing the 20-layer blanket from 20 to 60 layers/cm raises its effective emittance from $1.28\times10^{-3}$ to $9.87\times10^{-3}$ (Table 7.1), and a blanket pressed hard against a corner, with its layers in contact, approaches the conductance of the films themselves.

The practical consequence for analysis is that a blanket's effective emittance is an assumption that must be justified for each blanket, and that it carries a large uncertainty until measured. For large spacecraft, values of a few times $10^{-3}$ to $10^{-2}$ are common design inputs for large, carefully made blankets; for small blankets with many penetrations the EOSAT-1 design note's 0.01–0.05 is the more honest range, and the thermal-balance test (Chapter 13) is where the real value is found.

### 7.2.1 Representing a blanket in a thermal model

A thermal model can carry a blanket in three ways, and the choice depends on what the blanket's outer surface sees.

The simplest replaces the insulated surface's emittance by the blanket's effective emittance. If a unit's face radiates to an enclosure through a blanket, the face's radiative coupling $(\varepsilon A)_{\mathrm{eff}}$ becomes $\varepsilon^* A$, and nothing else changes. Section 7.5 applies it to the EOSAT-1 battery. It is valid when the blanket's outer cover sees surroundings at a known temperature and absorbs no external flux, which is the case for an internal blanket.

The second form linearises the leak into a conductance, $G = 4\sigma\varepsilon^* A\,\bar{T}^3$, with $\bar T$ a mean of the two boundary temperatures. For the 0.0307 m² battery at 280 K, a blanket of $\varepsilon^* = 0.02$ gives 0.0031 W/K, against 0.122 W/K for the bare surface with an emittance of 0.8 (Problem 7.5). The linear form is convenient in hand calculations and in heater sizing (Chapter 9), and its error is small when the temperature difference across the blanket is small compared with the absolute temperature.

The third form gives the blanket's outer cover its own node. This is needed for an external blanket, whose outer cover absorbs sunlight, albedo and Earth infrared through its own α and ε and radiates to space, and whose temperature swings over the orbit. The inner face of the outer node couples to the insulated surface through $\varepsilon^* A$ (or through the Lockheed expression, if the temperatures are far apart), and the outer face takes the external fluxes as any other surface would. Because the outer cover's capacitance is tiny, its node has a very short time constant and makes the network stiff (Chapter 6); implicit integration or a quasi-steady treatment of the cover is then the practical choice.

In each form the effective emittance is the uncertain input. A design analysis carries it as a range, with the hot case taking the value that keeps heat in and the cold case the value that lets it out, and the thermal-balance test of Chapter 13 measures the blanket's real performance by including a case in which the insulated unit's heat leak dominates its balance.

---

## 7.3 Construction and handling: materials, venting, grounding, attachment

![Figure 7.1](figures/out/fig_S2_07_1_blanket.png)

**Figure 7.1** — Schematic cross-section of a multilayer insulation blanket (not to scale): inner cover, reflector layers separated by spacer net, outer cover, a stitch or fastener that pierces all layers, and a vent.

*[Source: drawn from the construction described in NASA/TP-1999-209263; figure `figures/scripts/fig_S2_07_1_blanket.py`.]*

A blanket has the structure of Figure 7.1. The NASA guidelines, compiled from blankets flown on Spacelab, the Long Duration Exposure Facility and other missions, give practical rules for each layer and for the blanket as an assembly; their data are presented for information, to guide new designs that account for their own requirements and environment [TP-1999-209263 §1.2]. The points below paraphrase the guidelines.

*Reflectors.* Aluminised or goldised polyimide (Kapton), aluminised polyester (Mylar) and aluminised fluoropolymer films, metallised by vacuum deposition of high-purity metal. For long-term missions in low Earth orbit the guidelines recommend 15 to 20 reflector layers [TP-1999-209263 §4.1.2]. Most designs perforate the reflectors so that gas trapped between the layers can escape during ascent without ballooning the blanket.

*Spacers.* A separator between each pair of reflectors and between the reflectors and the covers, typically polyester or aramid net. Polyester net may shrink or melt above 177 °C, which matters near thrusters and on sunlit high-temperature surfaces [TP-1999-209263 §4.1.3].

*Covers.* The outer cover takes the environment: ultraviolet, atomic oxygen, handling and particulate shedding. Glass-fibre (beta) cloth with a tight weave resists atomic oxygen; covers that transmit ultraviolet need a metallised light-blocking layer beneath them. Polyester is not recommended for the inner cover because of its flammability, and the inner cover is often left unmetallised to reduce the risk of electrical shorts [TP-1999-209263 §§4.1.1, 4.1.4]. Atomic oxygen erodes most organic materials, so stitching, buttons and grounding hardware on exposed surfaces must be shielded or made of resistant materials [TP-1999-209263 §6.1].

*Venting.* Gas trapped between layers must vent within 48 hours of launch, so that high voltage is not applied while gas that could sustain an arc remains, and the vent paths must not admit sunlight, atomic oxygen or spacecraft effluents [TP-1999-209263 §7.3].

*Grounding.* Each metallised layer is a floating conductor that can charge and discharge. Blankets smaller than 1 m² may not need grounding; larger ones need at least two grounds, and more above 4 m². The ground is made with conductive tape folded through the layers and a bolted connection to structure [TP-1999-209263 §7.1].

*Attachment and seams.* Blankets are attached by hook-and-pile fasteners, lacing, adhesive or stitching; seams are stitched with continuous lines at about four to eight stitches per inch, using atomic-oxygen-resistant thread where the seam is exposed, and edges are sealed with transfer tape or ultrasonic welding [TP-1999-209263 §§4.5, 5.1]. Each stitch line is a conduction path through the blanket, which is why the analyst must count seams.

*Handling.* Blankets are cleanroom products, stored and bagged to avoid contamination; fingerprints raise a reflector's emittance, and creases and compression raise its conductance.

---

## 7.4 Insulation on CubeSats: deployer constraints and internal alternatives

MLI stays off the outside of most CubeSats for a mechanical reason and a thermal one. The mechanical reason comes first. A CubeSat rides in a deployer whose rails contact the spacecraft's hard-anodised rails, with a few millimetres of clearance to the deployer walls. The NASA report advises that MLI on the exterior of small satellites in deployers should be used with caution or avoided, notes that it can snag in pusher-spring deployers, and repeats that compression ruins its performance [SOA-2022-TH §7.2.2]. A blanket compressed in a tight deployer for months before launch, then released, is not the blanket that was tested.

The thermal reason applies even where the mechanics would allow a blanket: a small spacecraft covered in solar cells needs its faces bare. Cells must see the Sun, and a cell face is also an effective radiator (ε ≈ 0.85). A 6U CubeSat dissipating a few tens of watts with about 0.25 m² of high-emittance faces settles near room temperature by itself (Chapter 6, Worked example 6.1: +7.1 °C nominal, +23.7 °C hot). Covering most of its area with a blanket would force all the heat through what is left.

Where a CubeSat needs insulation, it usually needs it inside: around a battery, a propellant tank or line, a detector, or between a hot unit and a cold one. Internal options include small internal blankets, which see no ultraviolet or atomic oxygen and need lighter covers; low-emittance tapes or coatings (vacuum-deposited aluminium, aluminium tape, gold) on facing surfaces, which reduce radiation without any blanket at all; and low-conductance mounts (Chapter 5). The EOSAT-1 configuration already uses the second option: the back of the −Z imager radiator carries a low-emittance finish, giving an effective coupling of only 0.003 m² to the structure (`tcs.yaml network.radiative`). Low-emittance finishes deserve more attention on small spacecraft than they usually get. A surface's radiative coupling to its neighbours scales with its effective emittance, and replacing an emittance of 0.8 by 0.05 with aluminium tape cuts the coupling by a factor of about 16 for a few grams of material, with no venting, grounding or snagging to design. The comparison with a blanket is closer than the blanket's laboratory performance suggests: for the EOSAT-1 battery the tape gives 0.0076 W/K and a blanket of $\varepsilon^*$ = 0.02 gives 0.0031 W/K, so the tape achieves 96 % of the blanket's reduction (Problem 7.5). The caveats are that bare metal tapes are easily scratched and contaminated, which raises their emittance, that they are conductive and must not bridge electrical circuits, and that a low-emittance surface which also receives heat (from a hot neighbour, or from the Sun through an aperture) will run hotter. Tailorable-emittance coatings, with solar absorptance around 0.1 and infrared emittance around 0.25, are an external alternative for surfaces that must be neither black nor bare metal [SOA-2022-TH §7.2.1].

---

## 7.5 EOSAT-1: no external MLI; the battery and imager trade

### 7.5.1 Why EOSAT-1 flies no external MLI

**Worked example 7.2 — Blanket everything but the radiator.**

*Inputs.* Suppose every body face except the −Z nadir face were blanketed (0.2612 m²), with a realistic effective emittance of 0.02, and the −Z face (0.0226 m², α 0.2795, ε 0.914, `tcs.yaml`) became the only radiator. Internal dissipation 23.7 W, the nominal case with the cooler off (`OBC_THERMAL_ANALYSIS.md` §8.1). Orbit-average absorbed albedo and Earth infrared on the −Z face at β −31.2°, nominal environment: 222.8 W/m² (from `analysis/ch06_network.py`). Target radiator temperature +20 °C. The blanket's outer surface is assumed to sit at 250 K for the leak estimate.

*Method.* Net rejection per square metre at +20 °C, $\varepsilon\sigma T^4 - q_{\mathrm{abs}}$; blanket leak $\varepsilon^*\sigma(T_{\mathrm{in}}^4 - T_{\mathrm{out}}^4)A$; required radiator area.

*Results.* The −Z face rejects a net 159.9 W/m² at +20 °C, because nearly 60 % of its gross emission is offset by the Earth it faces (Chapter 8 develops this). The blanket leaks 1.03 W, so the radiator must reject 24.7 W and needs 0.155 m², 6.8 times the area of the −Z face. With only the −Z face available, the spacecraft interior would settle near +126 °C.

*Sanity check.* The required area is about half the spacecraft's total face area (0.2838 m²), which is consistent with the bare spacecraft running near room temperature with all its faces radiating, at a mean net rejection lower than the −Z face's because the sunlit faces also absorb sunlight.

*Verdict.* Blanketing a CubeSat with body-mounted cells would remove its power, and if it did not, its thermal balance would need a radiator larger than any of its faces. EOSAT-1's design of bare faces, cells on five of them and white paint on the rest, is the right baseline, and the thermal engineer's levers are coatings (Chapter 3), conduction paths (Chapter 5) and heaters (Chapter 9).

*[Source: `analysis/ch07_mli.py` WE7_2.]*

### 7.5.2 Should the battery be blanketed?

The battery is the unit whose heater power matters most. It sits on the never-sunlit +Y wall, its Li-ion cells must not be charged below 0 °C, and its 8 W heater, thermostat +5/+10 °C, holds it above that in cold conditions (`tcs.yaml heaters`). The worst cold case in the simulator is the cold-season load shed with the heater lines on: 49 % duty (`OBC_THERMAL_ANALYSIS.md` §8.1), inside the GEVS limit of 70 % in the worst cold case adopted in extension X2. Would a blanket reduce that duty?

Reading the configuration first answers part of the question. The battery has two conductive couplings (0.25 W/K to the +Y wall and 0.05 W/K to the frame) and no radiative coupling at all (`tcs.yaml network.radiative` lists none). In the model a blanket would therefore change nothing. The physical battery, though, is a 93 × 86 × 41 mm box (BPX datasheet [BPX]) with 0.0307 m² of surface inside an enclosure at roughly the structure's temperature, and it radiates. The missing coupling is a modelling omission worth quantifying before the blanket question can be answered.

**Worked example 7.3 — Blanketing the battery.**

*Inputs.* Battery surface 0.0307 m² from the BPX dimensions, with an emittance assumed to be 0.80 (the datasheet gives no surface finish; 0.8 is typical of anodised or painted aluminium and of PCB surfaces). The enclosure around it is much larger than the battery, so its effective radiative coupling to the structure is approximately $\varepsilon A$ = 0.0245 m². A blanket over the battery is represented by an effective emittance of 0.02, giving 0.000613 m²; the blanket does not change the conductive mounts. The case is the cold-season load shed with the heater lines on: cold environment (1322 W/m², albedo 0.25, OLR 218 W/m²), β −30.44°, the AOCS line off so that the body drifts (the simulator's tumbling averages: one quarter of the face area sunlit, the orientation-averaged Earth view factor), loads of 3 W on the OBC, 3 W on the structure and 1.5 W on the receiver, battery and OBC heaters under thermostat. The full network of Chapter 6.

*Method.* Three periodic runs of the network: as configured, with the battery's radiative coupling added, and with that coupling blanketed. Check the configured run against the simulator, and the duty against a quasi-steady hand calculation $\sum_k G_k(T_b - T_k)/P$ with orbit-mean temperatures.

*Results.* Figure 7.3. As configured, the book's network gives a battery duty of 53.6 %, battery +7.3 °C, structure −7.9 °C and +Y wall −6.3 °C; the simulator gives 49.0 %, +7.4, −8.0 and −6.6 °C. With the battery's radiation added, its linearised conductance to the structure is 0.123 W/K at the battery's temperature, 41 % of the conductive 0.30 W/K, and the duty rises to 68.9 %. With the radiation blanketed, the duty returns to 52.6 %.

*Sanity check.* The quasi-steady hand calculation on the configured run gives 52.1 %, within 1.5 points of the transient result: the orbit-mean temperatures carry the balance, as they should for a node whose time constant (1800 s) is a third of the orbit. The configured run reproduces the simulator's temperatures within 0.3 K and its duty within 4.6 points, the difference being of the same origin as those in Chapter 6 (array extraction and attitude averaging). Energy closes to round-off in all three runs.

![Figure 7.3](figures/out/fig_S2_07_3_battery_duty.png)

**Figure 7.3** — Battery heater duty in EOSAT-1's cold-season load shed with the heater lines on: as configured (conduction only), with the battery's own radiation to the structure added, and with that radiation blanketed (ε* = 0.02). Right: the battery temperature over one orbit for the three cases, cycling in the +5/+10 °C thermostat band.

*[Source: `analysis/ch07_mli.py` WE7_3; figure `figures/scripts/fig_S2_07_3_battery_duty.py`.]*

*Design-review finding S2-DR-06 — battery radiative coupling missing from the model.* The configuration models the battery's heat loss as conduction only. Adding the radiation a 0.03 m² box with an emittance of about 0.8 must exchange with its enclosure raises the predicted cold-season duty from 54 % to 69 %, one point below the 70 % worst-cold limit of GEVS, with no prediction uncertainty yet applied. The analysis behind the finding is Worked example 7.3. The options are:

1. *Add the coupling to the configuration and accept the margin.* Cheapest, and makes the simulator's battery thermostat cycle harder in cold cases, which is more realistic for training. It leaves almost no margin to the 70 % rule.
2. *Specify a low-emittance finish or tape on the battery's exterior.* An aluminium tape of emittance about 0.05 would cut the radiative coupling to 0.0076 W/K at 280 K (Problem 7.5), recovering nearly all of the margin for a few grams. It must be compatible with the battery's own thermal design and its venting.
3. *Blanket the battery.* Recovers the margin fully (52.6 %), at the cost of a small internal blanket, its attachment and its grounding, and of making the battery hotter in hot cases, when it must dissipate its own charge heat. The hot-case consequence must be checked before choosing this option.
4. *Raise the heater power or lower the thermostat band.* The battery's charge limit is 0 °C and the thermostat already holds +5 °C, so the band cannot fall much; more heater power reduces duty but not energy, and energy is what a load shed lacks.

The book recommends option 2 with the coupling added to the model (option 1) so that the prediction is honest, subject to the battery supplier's agreement on the finish. The finding is also an input to the cold-case margin table of Chapter 11, and the duty with the coupling added is the number Chapter 9's heater sizing should use.

### 7.5.3 The imager

The imager is the other unit an insulation trade might help. Its survival case is the cold-season load shed, in which the unpowered imager on its isolated −Z radiator falls to about −27 °C, below the −25 °C survival limit of its datasheet (Chapter 8, finding S2-DR-02). The imager is already isolated from the frame conductively (0.06 W/K) and radiatively (the low-emittance radiator back, 0.003 m²); its loss is to space, through the −Z radiator that must stay bare for the cooler to work when imaging. An internal blanket round the imager's body would act on a heat path that is already small. The levers for the imager's survival are heat (a survival heater or standby power) or the radiator's emittance itself (a variable-emittance surface, Chapter 10), and Chapter 8 sizes them.

---

## Summary

An ideal stack of $N$ radiation shields has an effective emittance $1/((N+1)(2/\varepsilon - 1))$: 7.25 × 10⁻⁴ for twenty shields of ε = 0.03. Real blankets conduct through their spacers, and the Lockheed correlation of NASA-CR-134477 shows the solid term growing as layer density to the power 2.56, so that a 20-layer blanket between 290 and 250 K reaches 1.28 × 10⁻³ at 20 layers/cm and nearly 10⁻² when compressed. Seams, holes and edges in parallel with the blanket dominate small blankets: a 5 % seam raises the effective emittance by a factor of 27. Blankets are built from metallised films separated by nets, vented within 48 hours of launch, grounded when larger than 1 m², and stitched with environment-resistant thread, following NASA/TP-1999-209263. CubeSats with body-mounted cells rarely fly external MLI: the deployer is hostile to it, and EOSAT-1 would need a radiator 6.8 times its −Z face if its other faces were blanketed. Insulation earns its place inside, on units such as the battery. On EOSAT-1, quantifying a battery blanket exposed a missing radiative coupling whose addition takes the cold-season heater duty to 69 %, against the 70 % rule: finding S2-DR-06, with a low-emittance finish as the recommended remedy.

---

## Problems

1. **Unequal boundaries.** Derive the effective emittance of $N$ shields of emittance ε between an inner boundary $\varepsilon_{\mathrm{in}}$ and an outer boundary $\varepsilon_{\mathrm{out}}$. Evaluate it for ten shields of 0.03 between a black-painted unit (0.85) and an aluminised enclosure (0.05). Show that the formula reduces to the ideal result when all emittances are equal.
2. **Heat leak.** A 0.01 m² blanket separates a unit at 290 K from a 250 K enclosure. Compute the leak for an effective emittance of 0.02 and for the 20-shield, 20 layers/cm blanket of Table 7.1.
3. **A seam.** The blanket of Problem 2 (20 layers/cm) has a seam occupying 5 % of its area in which two surfaces of emittance 0.8 face each other. Estimate the blanket's effective emittance and the factor by which the seam degrades it.
4. **A hole.** *(Replaces the planned venting problem; see the change log.)* A 10 mm diameter hole is cut through the blanket of Problem 2 for a cable. Treating the hole as a black aperture, estimate the new effective emittance.
5. **Tape against blanket.** For the EOSAT-1 battery (0.0307 m², bare emittance 0.80), compare the linearised radiative conductance at 280 K of the bare battery, the battery covered with aluminium tape of emittance 0.05, and the battery under a blanket of effective emittance 0.02. Which would you choose, and what else must you check?
6. **Compression.** Using the Lockheed correlation, estimate how much the solid-conduction term rises when a 20-shield blanket is compressed from 20 to 60 layers/cm, and the resulting effective emittance between 290 and 250 K. Explain physically why compression is so damaging.

### Answers

1. $1/\varepsilon^* = (1/\varepsilon_{\mathrm{in}} + 1/\varepsilon - 1) + (N-1)(2/\varepsilon - 1) + (1/\varepsilon + 1/\varepsilon_{\mathrm{out}} - 1)$; for the case given, $\varepsilon^* = 1.48\times10^{-3}$. With all emittances equal the three terms sum to $(N+1)(2/\varepsilon - 1)$ (verified numerically to $10^{-19}$).
2. 0.0359 W at ε* = 0.02; 0.0023 W for the correlated blanket.
3. 0.0346, a factor of 26.9.
4. $9.1\times10^{-3}$, seven times the intact blanket.
5. 0.122 W/K bare, 0.0076 W/K with tape, 0.0031 W/K blanketed. The tape recovers about 96 % of what the blanket would, for almost no mass or integration effort; check that it is compatible with the battery's venting and its own heaters, and check the hot case, in which the battery must reject its charge heat.
6. The solid term rises by a factor of 16.7; ε* rises from 1.28 × 10⁻³ to 9.87 × 10⁻³. Compression multiplies the number of spacer contacts per unit area and their contact pressure, so solid conduction, which was a minor path in a loose blanket, becomes the dominant one.

*[Source: answers from `analysis/ch07_mli.py`; see `analysis/NUMBERS_ch07.md`.]*
