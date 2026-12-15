# Chapter 5 — Solar array design and sizing

> **Recommended background.** Chapter 2 (sunlight, β angle, eclipse and orbit-average generation), Chapter 3 (the single-diode cell model and its temperature behaviour) and Chapter 4 (the beginning-of-life to end-of-life factor). The sizing chain of *Concurrent Spacecraft Design* (D1) §9.2 is used here in a form adapted to a spacecraft with body panels and tracked wings. Standards: ECSS-E-ST-20C Rev.2 §5.2 and §5.5 [ECSS-E-ST-20]; ECSS-E-ST-20-08C Rev.2 [ECSS-E-ST-20-08].

Chapter 3 described one cell; this chapter builds an array out of many. The work has four parts. Cells are wired into strings whose voltage must suit the power conditioning at the hottest and coldest moments of the mission. Diodes are added so that a shaded or broken cell costs one cell's worth of power rather than a whole string. The strings are mounted on body panels and on deployable wings, with a drive to point the wings, and each mechanical choice brings its own failure cases. Finally the area of cells is sized from the energy the mission needs, and the result is checked against the configuration the spacecraft actually flies.

EOSAT-1 is the example throughout. Its configuration already exists (`sim/configs/eosat1/subsystems/eps.yaml`), so the chapter works partly in reverse: it asks what string design the configured array implies, whether the configured area follows from the mission's energy demand, and what happens to the energy balance when the failure cases that ECSS-E-ST-20 asks a designer to tolerate actually occur. Two of the answers are design-review findings, and they are reported as such.

## Learning objectives

By the end of this chapter you will be able to:

1. Lay out cells into strings and sections that meet a converter's voltage window over the full temperature and ageing range, and state the fault-tolerance rule the layout must satisfy.
2. Size bypass and blocking diodes and predict the I–V and P–V curves of a string with a shaded cell.
3. Size an array from the mission's energy demand with the D1 chain and check the result by the forward route.
4. Trade body-mounted, fixed deployable and tracked deployable arrays, including the failure modes of a solar array drive.
5. Compute array mass and specific power and compare them with flight products.

---

## 5.1 From cell to array

### 5.1.1 Strings, sections and wings

A cell gives about 2.4 V at its maximum power point and half an ampere (Chapter 3). Every useful bus voltage is ten or more times higher, so cells are connected in series into a **string**; the string voltage is the sum of the cell voltages and the string current is the current of its weakest cell. Strings are connected in parallel to build current. A group of parallel strings that feeds one input of the power conditioning is called a **section**; the assembly of sections on one deployable structure is a **wing** or **panel**, and all wings and body panels together are the **array**, which ECSS calls the photovoltaic assembly (PVA) and whose building block, a cell with its coverglass and interconnects, it calls a solar cell assembly (SCA) [ECSS-E-ST-20-08].

The hierarchy matters because each level fails differently. A cell can crack or short; a string can open at an interconnect or a solder joint; a section can lose its harness wire or its converter channel; a wing can fail to deploy or its drive can seize. The design rules that follow are mostly about making each failure cost as little as possible: one cell rather than one string, one string rather than one section, and one section rather than the spacecraft.

### 5.1.2 Interconnects and substrates

Cells on small spacecraft are bonded to a printed-circuit or aluminium-honeycomb substrate with a space-grade silicone adhesive, covered with a ceria-doped coverglass, and connected by welded or soldered silver-plated interconnects that carry a stress-relief loop. The loop absorbs the thermal expansion mismatch between the germanium cell, the glass and the substrate as the panel swings between its eclipse and sunlit temperatures some 5 500 times a year; interconnect fatigue under that cycling is one of the wear-out mechanisms qualified under ECSS-E-ST-20-08 and treated in Chapter 4. The EnduroSat 6U deployable array that EOSAT-1 takes as its reference part uses triple-junction cells with an internal bypass diode and a solar cell assembly 280–300 µm thick [ES-6Uarray].

### 5.1.3 Packing factor

Not all of a panel can carry cells. Edges are kept clear for mounting and for the hold-down points, gaps between cells leave room for interconnects and for thermal expansion, and harness routing takes a strip along one side. The **packing factor** is the fraction of the panel area covered by cells. For EOSAT-1 the configuration states cell areas rather than panel areas, together with the packing factor assumed for each face: 73 % on the 366 × 226 mm ±X faces, 82 % on the 366 × 100 mm ±Y faces, 80 % on the +Z face, and about 84 % on the wings, whose two folding panels of 209 × 342 mm give 0.143 m² of geometry and 0.120 m² of cells per wing (eps.yaml `solar_panels`). Packing factors near 85 % are typical of D1's guidance for flat panels (D1 §9.2, Step 4), while the lower figure on the ±X faces reflects the bolt pattern and the deployment switches a CubeSat face also has to carry.

---

## 5.2 Electrical layout

### 5.2.1 String voltage and the bus window

The number of cells in series is set by the voltage the power conditioning needs, at the extremes of temperature and life, and by the current the strings must carry.

The **minimum operating voltage** is the hot, end-of-life maximum-power voltage. The cell voltage falls with temperature at about 6 mV per kelvin per cell (EXT-S3-02), and radiation lowers it further (Chapter 4). A series-buck maximum power point tracker (MPPT), the architecture Chapter 8 selects for EOSAT-1, can only step voltage down, so the string's maximum-power voltage must stay above the highest battery voltage plus the drops in the path, divided by the converter's maximum duty cycle:

$$N\,V_{mp}(T_{hot},\mathrm{EOL}) \geq \frac{V_{bus,max}}{D_{max}} + V_{block} + V_{harn}$$

where $N$ is the number of cells, $V_{bus,max}$ the highest bus voltage, $D_{max}$ the largest duty cycle the converter can hold, $V_{block}$ the forward drop of the string's blocking diode and $V_{harn}$ the drop in the wing harness and the drive's slip ring.

The **maximum voltage** is the cold, beginning-of-life open-circuit voltage. A wing coming out of eclipse may be at −50 °C or colder, and before the tracker has loaded it the string sits at open circuit. Every component on the converter's input must withstand

$$V_{oc,str} = N\,\left[V_{oc,ref} + \frac{dV_{oc}}{dT}\,(T_{cold} - T_{ref})\right]$$

with its voltage derated by the factor the project's parts policy prescribes (ECSS-Q-ST-30-11 for European projects [ECSS-Q-ST-30-11]).

The **current** is fixed by the cell area and by the number of strings in parallel; it sets conductor sizes, diode ratings and the converter's current rating, and it is the quantity that falls first with radiation damage (Chapter 4).

### 5.2.2 Bypass diodes and shading

When one cell in a string receives less light than the others, it can no longer pass the string current. The other cells drive it into reverse bias until its reverse voltage either lets the current through by avalanche breakdown or forces the whole string current down to what the shaded cell can generate. Either outcome is bad. In the first, the shaded cell dissipates the product of the string current and its reverse voltage, which is several watts on a 30 cm² cell, and the local hot spot can damage the cell, its adhesive and its interconnects. In the second, one shadow costs a whole string. Rauschenbach's handbook treats the reverse characteristics and the protection against them at length [Rauschenbach1976].

A **bypass diode** across each cell, or across a small group of cells, limits the reverse voltage to the diode's forward drop, about 0.6–0.7 V for a silicon junction at the cell's maximum-power current. The shaded cell then simply drops out of the string, which loses one cell's voltage and keeps its current. Triple-junction cells for space are commonly supplied with an integral bypass diode on each cell for this reason, and the EOSAT-1 reference wing has one [ES-6Uarray].

Bypass diodes change the shape of the string curve. With one cell shaded, the P–V curve has two maxima: one at low current with every cell conducting, and one at the full current of the lit cells with the shaded cell bypassed. A tracker that searches only locally can settle on the wrong one; ECSS-E-ST-20C Rev.2 asks that the power conditioning handle the multiple maxima that partial illumination produces (§5.2.2.2f) [ECSS-E-ST-20], and Chapter 9 shows how tracking algorithms meet that requirement.

### 5.2.3 Blocking diodes and string isolation

A **blocking diode** in series with each string, or each section, prevents current from flowing backward into the string. Without it, a string that is shaded, open-circuited at night, or shorted to structure would draw current from the battery or from the healthy strings in parallel with it. The diode costs its forward drop times the string current in every sunlit second; a Schottky diode at 0.5 A drops about 0.45 V `[ASSUMPTION]`, so on a 37 V string it costs about 1.2 % of the power. With one MPPT channel per string, the converter's own rectifier can provide the isolation, but a separate diode keeps a converter short from loading the string and is common practice. The diode's reverse rating must exceed the cold open-circuit voltage of §5.2.1.

### 5.2.4 Cold-array over-voltage

The cold open-circuit voltage at eclipse exit is the largest voltage the array produces in normal operation. It lasts only until the converter starts tracking and the wing warms, but it appears every orbit. Every component on the input can be rated for the full cold value, or the input can be clamped by a shunt element during start-up. Small spacecraft usually take the first route because it adds no part that can fail short. The temperature that sets it should come from the thermal analysis of the wing (S2, *Spacecraft Thermal Control*); until that exists the book uses −60 °C (EXT-S3-07), and §5.5.1 compares it with the wing temperature EOSAT-1's simulator thermal network predicts.

---

## 5.3 Mechanical configurations

### 5.3.1 Body-mounted arrays

Cells bonded directly to the spacecraft faces need no mechanism and cannot fail to deploy. Their limitations are area, which a 6U CubeSat caps at the face areas of its 100 × 226 × 366 mm envelope, and pointing, because each face sees the Sun only through its own cosine and only for part of the orbit. Chapter 2 derived the orbit-average projection of each EOSAT-1 face in its nominal nadir attitude; the five body faces together deliver 10.2 W orbit-average at end of life and the worst β, 22 % of the spacecraft's total (§5.5.4). Body cells also run warmer, because the panel is coupled to the spacecraft, and they share their face with antennas, sensors, deployment switches and the access ports needed during integration.

### 5.3.2 Deployable wings and hold-down and release

A deployable wing adds area at the cost of a hinge, a spring or motor to deploy it, a hold-down and release mechanism (HDRM) to restrain it during launch, and a harness across the hinge. On CubeSats the HDRM is usually a burn wire: a resistor melts a polymer line that holds the folded panels. EOSAT-1 deploys each wing in about 30 s with a burn-wire release commanded by `EPS_DEPLOY_WING`, and its manual requires the battery above 50 % state of charge before deployment because the burn wire draws about 2 A for 30 s (manual 01_eps.md §2.1.1). A wing that fails to deploy leaves the spacecraft with body-mounted power only, which Chapter 7 shows cannot carry the post-separation loads once detumbling starts (§7.1.4); deployment is therefore a mission-critical event with a retry and, in O1's procedures, a dedicated LEOP step.

### 5.3.3 Solar array drives

A **solar array drive assembly** (SADA) rotates the wings about one axis so that the cells follow the Sun. With the drive axis along the orbit normal, as on EOSAT-1, the wing normal can be kept in the plane containing the axis and the Sun, and the illumination of the wing becomes $\cos\beta$ throughout the sunlit arc (Chapter 2). EOSAT-1's configuration gives the gain directly: a tracked wing collects 1.56 times what the same area fixed to the side of the spacecraft would collect (eps.yaml comment on `sada_tracking`).

The drive needs one revolution per orbit, 0.064 °/s, which its 1.0 °/s rate limit covers with a factor of about 15 (eps.yaml `sada_max_rate_deg_s`; manual 01_eps.md §2.1). Power and signals cross the rotating joint through a slip ring or a cable wrap; a slip ring adds a small resistive drop and a wear-out mechanism, while a cable wrap requires the drive to unwind once per orbit. Both are single points of failure for the wing power unless duplicated. A drive can fail in two ways the operator can tell apart, and §5.5.4 works the more serious one.

1. **Drive unpowered.** The wings stop contributing to the bus because their power path runs through the drive electronics, but the body panels keep producing. The EOSAT-1 simulator models this case so that generation falls to the body-panel value rather than to zero (manual 01_eps.md §2.1).
2. **Drive seized.** The shaft freezes at whatever angle it had, and the Sun walks away from the frozen wing normal once per orbit. The orbit-average loss depends strongly on the seize angle.

### 5.3.4 Bought panels and their interfaces

A panel bought from a catalogue has an electrical and a mechanical interface that its vendor fixed, and the properties listed below have to match the rest of the power system `[values read by text extraction from the datasheets cited; to be confirmed against each vendor's current datasheet before use]`.

- **String voltage against the input window of the power unit.** Catalogue power units publish the window of their array inputs: 3.5 to 7.5 V on one unit of the 2S class, 3.5 to 13 V on its 4S versions, 2 to 13 V at up to 3 A on a modular unit, and up to 45 V at 3 A on one 6U-class unit [ISIS-ICEPS2-DS; ISIS-IMEPS2-DS; ES-EPS]. With a hot end-of-life maximum-power voltage of 2.06 V per cell (§5.5.1), those windows hold strings of two or three cells, up to six, and up to twenty-one; if the cold open-circuit voltage of 3.23 V per cell must also stay inside the window, the last figure falls to thirteen. A panel is therefore sold for a family of power units, and the number of cells in series is the first thing to read on its datasheet.
- **Sensors on the panel.** Some panels carry a temperature sensor and a photodiode used as a coarse sun sensor, wired through the same connector as the string [ISIS-ICEPS2-DS]. The attitude subsystem may be counting on them (S4, *Attitude Determination and Control*, Chapter 5).
- **Connector family.** Panel connectors differ between vendors: a nano-circular family on one vendor's panels and a small wire-to-board family on another's. A panel from one vendor on a power unit from another needs an adapter harness, which is one more set of contacts in the array path of Chapter 10.
- **Mounting pattern.** No vendor in the survey publishes its panel-to-structure hole pattern as coordinates; S1, *Spacecraft Structures*, treats the pattern as specific to the structure vendor.

EOSAT-1's 18-cell wing strings stand outside this market. Their hot end-of-life maximum-power voltage of 37.0 V fits only the 45 V window, and their cold maximum-power voltage of 53.7 V and open-circuit voltage of 58.1 V (§5.5.1; finding S3-DR-16) exceed it. The array and its converters are a matched pair designed for this bus, which is consistent with the 100 V-class converter input that S3-DR-16 asks for.

---

## 5.4 Sizing

### 5.4.1 The sizing chain

D1 §9.2 gives the canonical sizing chain: orbit-average demand (Step 1), the end-of-life array power needed in sunlight to carry the sunlit load and recharge the battery (Step 2), the beginning-of-life power after degradation and temperature (Step 3), the array area (Step 4) and the array mass (Step 5). Step 2 is the heart of it:

$$P_{SA,sun} = P_{sun} + \frac{P_{ecl}\,t_{ecl}}{\eta_{ecl}\,t_{sun}}$$

where $P_{sun}$ and $P_{ecl}$ are the loads in sunlight and eclipse, $t_{sun}$ and $t_{ecl}$ the durations, and $\eta_{ecl}$ the efficiency of the path from array to battery to load. D1 writes the sunlit term over a path efficiency $\eta_{sun}$ as well; for EOSAT-1 that efficiency is already inside the plane-of-array constant $K$, which multiplies the solar constant and cell efficiency by the inherent, temperature, MPPT, harness and age factors of eps.yaml `array_losses` (Chapter 2 and NUMBERS H2.1). With $K$ defined that way, $\eta_{sun} = 1$ and $\eta_{ecl}$ is the battery's coulombic efficiency, 0.94 on charge and 1.0 on discharge (eps.yaml `battery`).

For a spacecraft whose body faces generate part of the power, the wing area follows from subtracting the sunlit-arc average of the body faces, $\bar{P}_{body,sun}$, and dividing by the wing illumination:

$$A_{wing} = \frac{P_{SA,sun} - \bar{P}_{body,sun}}{K_{EOL}\cos\beta}$$

The body-face term is the Chapter 2 orbit average divided by the sunlit fraction $1-f$, where $f$ is the eclipse fraction.

### 5.4.2 Worst-case selection

The sizing case is the combination of conditions that makes $A_{wing}$ largest. For a tracked wing whose illumination follows $\cos\beta$, the largest |β| of the year is the worst for generation, even though its eclipse is the shortest; the longest eclipse, at the smallest |β|, maximises the recharge term. Both cases must be computed, because which one governs depends on the size of the load against the body-face contribution. Ageing is taken at end of life, three years for EOSAT-1 (eps.yaml `design_life_years`), and temperature at the hot sunlit value, 65 °C (`array_temp_sunlit_c`). Ageing and temperature both enter through $K_{EOL}$ = 267.2 W/m² (NUMBERS H2.3).

### 5.4.3 String-loss allowance

ECSS-E-ST-20C Rev.2 asks that the power budget keep a system margin of at least 5 % at acceptance review with one array string lost and one battery cell failed (§5.2.2.2e) [ECSS-E-ST-20]. The rule ties the electrical layout to the sizing: the smaller the string, the less one loss costs. A wing with two strings loses half its power when one opens; a wing of four strings would lose a quarter. The designer therefore checks the budget with the largest single string removed, and if the margin falls short, either adds area or divides the array into more, shorter strings, which needs a lower bus voltage or a step-up converter. Chapter 11 combines this case with the one-cell-failed case of Chapter 7.

---

## 5.5 EOSAT-1's array

### 5.5.1 Faces, wings and strings

**Worked example 5.1: string design for EOSAT-1.**

*Inputs.* Cell: AZUR Space 3G30-Advanced, 2.700 V open-circuit, 2.411 V and 16.71 mA/cm² at maximum power, 17.2 mA/cm² short-circuit, AM0, 28 °C, beginning of life [SoA2026] (EXT-S3-01); area 30.18 cm² `[ASSUMPTION, EXT-S3-02]`, so $I_{sc}$ = 0.5191 A and $I_{mp}$ = 0.5043 A. Temperature coefficients per cell: $dV_{mp}/dT$ = −6.2 mV/K and $dJ_{mp}/dT$ = +0.010 mA/cm²/K (EXT-S3-02), $dV_{oc}/dT$ = −6.0 mV/K and $dJ_{sc}/dT$ = +0.010 mA/cm²/K (EXT-S3-09, `[ASSUMPTION]`, pending a public datasheet). End-of-life voltage factor 0.95 `[ASSUMPTION, EXT-S3-03]`, with the current factor 0.9658 that makes the end-of-life power factor equal the configuration's 0.9175. Bus maximum 33.6 V (eps.yaml `soc_100_v`). Buck maximum duty 0.95, blocking diode 0.45 V, harness and slip ring 0.30 V, all `[ASSUMPTION]`. Hot wing 65 °C (eps.yaml), cold wing −60 °C (EXT-S3-07). Converter voltage derating factor 0.80 `[ASSUMPTION]`.

*Method.* The single-diode model of Chapter 3 is fitted to the four datasheet points with a shunt resistance of 10⁵ Ω cm², giving an ideality of 2.54 for the whole stack and a series resistance of 0.102 Ω. The curve at other temperatures keeps the ideality and resistances, follows the short-circuit current with temperature and sets the saturation current so that the open-circuit voltage matches the coefficient; end of life applies the voltage and current factors. The maximum power point is found numerically on each curve (`analysis/ch05_cell_model.py`, `analysis/ch05_string_design.py`).

*Result.* The cell's maximum-power voltage is 2.175 V at 65 °C and 2.057 V at 65 °C end of life. The model's hot voltage differs from the linear EXT-S3-02 value of 2.182 V by 0.3 %. The buck converter needs at least

$$\frac{33.6}{0.95} + 0.45 + 0.30 = 36.12\ \mathrm{V}$$

at its string input. Seventeen cells give 34.97 V hot at end of life and fail; eighteen give 37.02 V and pass with 0.91 V of headroom. Table 5.1 gives the string voltages at the design corners.

**Table 5.1** — Voltages of one 18-cell EOSAT-1 string at the design corners (cell model of `analysis/ch05_cell_model.py`).

| Corner | Cell voltage (V) | String voltage (V) | Requirement it sets |
|---|---|---|---|
| Open circuit, 28 °C, BOL | 2.700 | 48.6 | datasheet reference |
| Maximum power, 28 °C, BOL | 2.411 | 43.4 | datasheet reference |
| Maximum power, 65 °C, BOL | 2.175 | 39.15 | hot sunlit operation |
| Maximum power, 65 °C, EOL | 2.057 | 37.02 | must exceed 36.12 V (buck headroom) |
| Open circuit, −60 °C, BOL | 3.228 | 58.1 | input rating ≥ 58.1/0.80 = 72.6 V |

*[Source: cell parameters SoA2026 Table 3-1 (EXT-S3-01); coefficients EXT-S3-02/09; computation analysis/ch05_string_design.py]*

The converter's input switches, capacitors and the blocking diode therefore need a voltage rating of at least 72.6 V after derating, which in practice means 100 V class parts (finding S3-DR-16). The cold value depends on the wing temperature at eclipse exit. EOSAT-1's simulator thermal network gives a wing minimum of −49.3 °C on the worst-generation day (`analysis/ch08_det_vs_mppt.py`, wing_py node), which yields 56.95 V; the −60 °C assumption covers it with 1.2 V to spare and remains the design value until S2 provides the qualified wing temperature range.

*Sanity check.* The 18-cell string at 28 °C gives 43.4 V, the figure EXT-S3-03 derived by hand from the datasheet. The hot-to-reference power ratio of the model is 0.9155, close to the configuration's power coefficient (1 − 0.0020 × 37 = 0.926); the 1.1 % gap is the difference between a diode model and a linear coefficient that Chapter 3 discusses (its model gives −0.00228 /K against the configuration's −0.0020 /K). The headroom is small: with the linear Vmp coefficient, an 18-cell end-of-life string reaches the 36.12 V limit at a wing temperature of 76.2 °C. The wing must therefore be shown by thermal analysis to stay below about 76 °C in the hot case, a requirement this chapter passes to S2 (finding S3-DR-15). *[Source: analysis/out/ch05_string_design.log]*

**Cells per wing and per face.** A wing's 0.120 m² holds 39 cells of 30.18 cm²; two strings of 18 use 36 of them and leave three positions for the hold-down cut-outs and harness exit, and 0.1086 m² of active cells. The body faces do not divide so neatly (Table 5.2). Each ±X face holds 19 cells and can carry one 18-cell string onto a buck channel. Each ±Y face holds 9 cells, and the +Z face 5. Strings that short cannot reach the bus through a buck converter: 9 cells give 18.51 V hot at end of life and 5 cells 10.28 V, well below the 24.0 V minimum bus. These faces need a step-up (boost) channel, the arrangement many CubeSat power units use for their body-panel inputs, and their cold open-circuit voltages (29.05 V and 16.14 V) set the boost converters' input ratings. The layout is proposed as EXT-S3-10 and drawn in Figure 5.1.

**Table 5.2** — EOSAT-1 array layout proposed in this chapter (EXT-S3-03 and EXT-S3-10).

| Element | Cell area (m²) | Cells that fit | String layout | Channel | Hot EOL Vmp (V) |
|---|---|---|---|---|---|
| Wing +Y, wing −Y (each) | 0.120 | 39 | 2 × 18 | buck MPPT, one per string | 37.02 |
| Body ±X (each) | 0.060 | 19 | 1 × 18 | buck MPPT | 37.02 |
| Body ±Y (each) | 0.030 | 9 | 1 × 9 | boost MPPT | 18.51 |
| Body +Z | 0.018 | 5 | 1 × 5 | boost MPPT | 10.28 |
| Body −Z | 0 | 0 | imager aperture and radiator | — | — |

*[Source: areas eps.yaml solar_panels; computation analysis/ch05_string_design.py]*

![Figure 5.1](figures/out/fig_s3_05_1_layout.png)

**Figure 5.1** — EOSAT-1 array hierarchy proposed in this chapter: cell, 18-cell string, wing of two strings, and the body faces with their string lengths and converter types. The simulator's "string A" and "string B" are telemetry groupings of faces (A: +X, +Y, +Z and the +Y wing; B: the opposite faces and the −Y wing); the electrical strings are those of Table 5.2.

*[Source: EXT-S3-03, EXT-S3-10; eps_basic.py string mapping]*

**Consistency with the configured generation.** The book's generation figures use the configured areas and $K$ (NUMBERS H3), so the string layout leaves them unchanged; it can still be cross-checked against them. Thirty-six cells at 65 °C deliver 40.07 W at their maximum power points; after the 0.97 MPPT and 0.95 harness factors, 36.93 W. The configuration bills one wing at normal incidence at 0.120 m² × 291.2 W/m² = 34.95 W, which implies that the mismatch and assembly part of the inherent factor 0.85 is 0.946 for this layout, with the rest of the 0.85 being packing. A mismatch and assembly loss of about 5 % is plausible for a string of sorted cells with interconnect resistance, so the two descriptions agree.

### 5.5.2 Bypass diodes and shading on EOSAT-1

Shading on EOSAT-1 comes from three sources: the wings shading the ±Y body faces at some drive angles, the S-band and UHF antennas on the body, and the edge of one wing panel on the other while a wing is deploying. The effect of one shaded cell can be computed with the string model.

![Figure 5.2](figures/out/fig_s3_05_2_shading.png)

**Figure 5.2** — I–V (left) and P–V (right) curves of one 18-cell EOSAT-1 string at 65 °C, beginning of life, with all cells lit, with one cell at 50 % illumination and a bypass diode on every cell, and with the same cell shaded and no bypass diodes. The cell's reverse breakdown at −10 V is illustrative.

*[Source: analysis/ch05_string_design.py; reverse characteristic after Rauschenbach1976, illustrative parameters]*

With every cell lit, the string delivers 20.04 W at 39.20 V. With one cell at half illumination and bypass diodes, the maximum is 18.59 W at 36.37 V, a loss of 7.2 %, little more than the one cell's share of 5.6 %, the rest being the bypass diode's drop. The P–V curve then has two maxima, 11.28 W at 42.7 V and 18.59 W at 36.4 V; a tracker sitting on the high-voltage hump would lose 44 % of the string's power. With no bypass diodes, the best operating point is 13.98 W at 27.64 V, a loss of 30.2 %, and at that point the shaded cell is held at −9.71 V and carries the string current. If the string is shorted, as happens in some fault cases and during ground tests, the shaded cell dissipates 5.15 W, a hot spot that would damage a 30 cm² cell within minutes in vacuum.

The bypass diode itself carries the full string current when its cell is shaded, dropping 0.67 V and dissipating 0.34 W at 65 °C for the silicon diode model used here (`IS` = 10⁻⁸ A, ideality 1.3). That dissipation sets the diode's thermal design, and the diode must also withstand, in reverse, the cell's open-circuit voltage at the cold extreme, 3.23 V. *[Source: analysis/out/ch05_string_design.log]*

One feature of Figure 5.2 matters for the converter: the second maximum lies near 36.4 V, close to the 36.12 V the buck needs at end of life. A string with one bypassed cell late in life will sit below the buck's minimum, and the converter will deliver less than its maximum power. Losing one cell to a shadow or a short is therefore a slightly larger penalty for EOSAT-1's 18-cell strings than for a design with headroom, a second argument, after the hot-case margin, for confirming the wing temperature range early.

### 5.5.3 Sizing the wings from the mission

**Worked example 5.2: inverse sizing of EOSAT-1's wings.**

*Inputs.* Orbit-average loads at end of life from the simulator's closure tool: 22.9 W nominal and 26.5 W nominal with imaging (`sim/tools/power_budget.py`, worst-generation day; run for this chapter and stored in `analysis/out/ch05_power_budget_all.json`). The load is held through eclipse, which is conservative (NUMBERS note N3). Eclipse fraction and β for the two sizing days from Chapter 2: β = −30.66°, f = 0.3576 (worst generation) and β = −20.62°, f = 0.3698 (longest eclipse); orbit period 94.49 min. $K_{EOL}$ = 267.2 W/m². Coulombic efficiency 0.94. Body-face geometry as Chapter 2.

*Method.* Equations of §5.4.1 with $P_{sun} = P_{ecl}$ = the orbit-average load (`analysis/ch05_inverse_sizing.py`).

*Result.* Table 5.3 gives the required wing area for both loads and both days.

**Table 5.3** — Required tracked-wing area (both wings together) for EOSAT-1 at 3-year end of life.

| Case | $P_{SA,sun}$ (W) | Body faces, sunlit average (W) | Required wing area (m²) | Configured / required |
|---|---|---|---|---|
| Nominal 22.9 W, worst β | 36.46 | 15.93 | 0.0893 | 2.69 |
| Imaging 26.5 W, worst β | 42.19 | 15.93 | 0.1143 | 2.10 |
| Nominal 22.9 W, longest eclipse | 37.20 | 15.69 | 0.0860 | 2.79 |
| Imaging 26.5 W, longest eclipse | 43.04 | 15.69 | 0.1094 | 2.19 |

*[Source: analysis/ch05_inverse_sizing.py; loads power_budget.py EOL run 2026-12-01]*

The governing case is imaging at the worst β, which needs 0.114 m² of wing; EOSAT-1 carries 0.240 m², 2.1 times as much. Turned around, the configured wings at the worst β and end of life support an orbit-average load of 44.65 W with nothing to spare (46.61 W on the longest-eclipse day). The configured area was chosen from a named flight product rather than from the energy budget (eps.yaml comment, sized off the EnduroSat double-deployable wing), and the analysis shows the margin that choice carries.

*Sanity check.* Two independent routes confirm the numbers. The forward route puts the computed area back into the Chapter 2 closed form and recovers the load plus the eclipse recharge loss to within 4 × 10⁻¹⁵ W in all four cases. The simulator gives an independent route to the 44.65 W limit: its `imaging_continuous` profile draws 46.10 W orbit-average against 45.07 W generated on the worst-β day and runs a deficit of 1.04 W, which is what the book's limit predicts for a load slightly above 44.65 W. A limiting case bounds the problem from above: wings at normal incidence with no help from the body need 0.161 m² for the imaging load on the longest-eclipse day, still well below 0.240 m².

Figure 5.3 turns the calculation into a nomograph for 6U spacecraft with EOSAT-1's body faces: required wing area against orbit-average load for five values of |β|, at beginning and end of life. The lines for |β| between 0° and 31° lie close together because the shorter eclipse at larger |β| almost compensates for the $\cos\beta$ loss of a tracked wing. At 60°, which a dawn–dusk orbit would reach, the $\cos\beta$ term dominates and the required area rises by a third.

![Figure 5.3](figures/out/fig_s3_05_3_nomograph.png)

**Figure 5.3** — Sizing nomograph for tracked wings on a 6U spacecraft with EOSAT-1's body faces: required wing area (both wings) against orbit-average load, by |β| (eclipse fraction from the cylindrical shadow model), end of life (solid) and beginning of life (dashed). EOSAT-1's nominal and imaging loads at the worst β are marked; the horizontal line is the configured 0.240 m².

*[Source: analysis/ch05_inverse_sizing.py]*

### 5.5.4 One string lost and a stuck drive

**Worked example 5.3: the ECSS string-loss case and a seized SADA.**

*Inputs.* Worst-generation day, end of life, nominal load 22.9 W; string layout of Table 5.2; drive axis along body Y (eps.yaml `sada_axis`); simulator failure injections `solar_array_partial` and `sada_stuck` (eps_basic.py).

*Method.* Quadrature of the illumination of every face over the orbit (`analysis/ch05_orbit_power.py`), with selected areas removed, and with the wing law replaced by a frozen wing normal. For a shaft seized at angle θ, with the wing normal $\mathbf{n} = (\cos\theta, 0, \sin\theta)$ in the body frame (θ = 90° faces zenith) and the Sun vector $\mathbf{s} = (\cos\beta\sin\phi, \sin\beta, \cos\beta\cos\phi)$ of Chapter 2, the illumination of a wing with cells on one face is

$$\mathbf{n}\cdot\mathbf{s} = \cos\beta\,\sin(\phi + \theta)$$

taken as zero when negative and integrated over the sunlit arc $|\phi| < \pi(1-f)$. The same cases are also run through the production simulator (`sim/tools/power_budget.py`, nominal profile, four orbits, with the failures injected; `analysis/ch05_string_loss_sada.py`).

*Result: one string lost.* ECSS's one-string case for EOSAT-1 is the loss of one 18-cell wing string, half of one wing. Orbit-average generation falls from 45.67 W to 36.81 W, a loss of 8.86 W, and the ratio of generation to the 22.9 W load is 1.61. Losing a whole ±X face string costs less (42.53 W remain). The ECSS rule is met with a large margin. The simulator's own "string A" failure is a different and much larger event, the loss of half the array (+X, +Y, +Z and the +Y wing). It leaves 23.49 W by the book's quadrature and 23.26 W in the simulator, a ratio of 1.03 against the nominal load, below the 5 % margin ECSS asks for at acceptance even though the simulator shows no load shed over four orbits (minimum state of charge 82.7 %). Instructors who inject it should know that it represents a failure of a whole section of the power conditioning rather than a string.

*Result: a seized drive.* Figure 5.4 shows generation over one orbit with the wings tracking and with the shaft seized at three angles, and the orbit average as a function of the seize angle. Seized with its normal anywhere between 65° and 115° (pointing within 25° of zenith), the wing's cells face the Sun around orbit noon and the spacecraft generates 27.79 W, a loss of 39 %. Seized facing nadir (θ = −90°), the cells are lit only near the terminators and generation falls to 11.95 W, 74 % below nominal and barely above the 10.23 W the body faces give alone. Averaged over all seize angles, generation is 21.5 W, and for 51 % of the possible seize angles it is below the 22.9 W nominal load.

![Figure 5.4](figures/out/fig_s3_05_4_sada.png)

**Figure 5.4** — Left: generation over one orbit at the worst β and end of life, with the SADA tracking and seized at three shaft angles (wing cells on one face). Right: orbit-average generation against the seize angle, with the tracking value, the nominal load and the body-only value.

*[Source: analysis/ch05_string_loss_sada.py; analysis/out/ch05_string_loss_sada.json]*

*Sanity check.* The simulator runs reproduce the book's quadrature of the simulator's own law to 1 %: 20.97 W against 20.74 W for a shaft stopped at 0°, and 22.84 W against 22.81 W at 90°; with no failure the simulator gives 45.18 W against the closed form's 45.67 W. Limiting cases bound the physical model: the best seize angle cannot beat tracking (27.79 W < 45.67 W), and the worst cannot fall below body-only generation (11.95 W > 10.23 W).

**Design-review finding S3-DR-08: the stuck-drive case.** The analysis exposes three problems with EOSAT-1's baseline that a design review would record.

1. *The simulator's frozen-wing law does not match its drive axis.* When tracking, eps_basic rotates the wing normal about body Y, as eps.yaml specifies. When the drive is stuck or tracking is disabled, the code uses a normal rotated about body Z, $(-\sin\theta, \cos\theta, 0)$, with cells on both faces of each wing. The result is a law that gives 20.7–22.8 W for the angles tested, a loss of 50–55 %, whatever the actual seize angle; the physical range is 39–74 %. The manual's description of the case as "roughly a 36 % orbit-average generation loss" (manual 01_eps.md §2.1) matches neither the simulator's output nor the physics. Appendix E carries the problems below together as S3-DR-08.
2. *A stuck drive can make the energy balance negative in nominal operations.* For half of the possible seize angles, generation in the nadir attitude is below the nominal load; the spacecraft would then lose charge every orbit until the load-shed ladder of Chapter 11 acted. The O1 contingency response must include an attitude change.
3. *The mitigation is attitude, which costs the mission.* Because the frozen wing still has a fixed normal in the body frame, the spacecraft can rotate about its Y axis to put that normal on the Sun. The wings then deliver 41.2 W orbit-average at normal incidence on their own, more than the nominal load, but the imager no longer points at nadir except during a slew. A design team has three options: accept the case and write the attitude response into the contingency cards; add a park function (a spring or a redundant motor winding that drives the shaft to a Sun-facing angle when the drive is unpowered); or show by analysis that the drive's failure rate is low enough to accept. The first option costs nothing in hardware and is the one recommended for EOSAT-1, with the park function noted for a next spacecraft.

### 5.5.5 Mass and specific power

**Worked example 5.4: wing mass and specific power.**

*Inputs.* Wing assembly 1.07 kg each, including hinges and HDRM (eps.yaml comment; manual 01_eps.md §2.1.1); 0.120 m² of cells and 0.143 m² of panel per wing; $K_{BOL}$ = 291.2 W/m², $K_{EOL}$ = 267.2 W/m². EnduroSat double-deployable wing 1.065 kg, with 19.2 W per 0.0715 m² panel quoted "in LEO" (product data recorded in `sim/docs/plan_2026-08b/POWER_SIZING.md`). D1 Step 5 areal densities: 1.5–2.0 kg/m² for rigid deployable panels and 0.1–0.3 kg of mechanism per panel.

*Method.* `analysis/ch05_mass.py`.

*Result.* The two wings deliver 69.89 W at normal incidence at beginning of life and 64.12 W at end of life, for 2.14 kg: 32.7 W/kg and 30.0 W/kg. Orbit-averaged at the worst β and end of life, they deliver 35.44 W, or 16.6 W/kg. The assembly's areal density is 7.48 kg/m² of panel.

*Sanity check.* The EnduroSat product, 38.4 W per double wing for 1.065 kg, gives 36.1 W/kg; EOSAT-1's end-of-life figure at normal incidence is 0.835 of the product's "in LEO" rating, consistent with an end-of-life, hot-case loss stack against an unstated rating condition. D1's Step 5 gives 0.41–0.89 kg for a wing of this area, below the 1.07 kg of the flight product. The difference is the mechanism and structure that a 6U double-deployable needs, at 8.7 mm thick and with two hinge lines, against D1's single-panel rule; it is a reminder that areal-density rules of thumb undercount mechanism mass on very small arrays.

---

## Summary

**Table 5.4** — Chapter 5 in brief.

| Topic | Main points |
|---|---|
| Strings | Series cells set the voltage; the hot end-of-life Vmp must exceed the converter's minimum and the cold Voc sets its input rating |
| EOSAT-1 strings | 18 cells: 43.4 V at 28 °C, 37.02 V hot EOL against a 36.12 V buck minimum (0.91 V headroom, lost above about 76 °C); 58.1 V cold, so 100 V class input parts |
| Body faces | ±X faces take one 18-cell string each; ±Y (9 cells) and +Z (5 cells) need boost channels |
| Diodes | Bypass diodes turn a 30 % shading loss into 7 % and prevent a 5 W hot spot; they create a second P–V maximum the tracker must handle; blocking diodes isolate strings |
| Sizing | D1 chain with $K$ carrying the path losses: 0.114 m² of wing needed for imaging at the worst β against 0.240 m² configured; the configured wings carry 44.65 W orbit-average |
| Failures | One wing string lost: 36.81 W (ratio 1.61, ECSS met). Seized drive: 11.95–27.79 W depending on angle; below the nominal load for half the angles; attitude is the remedy; the simulator's frozen-wing law and the manual's 36 % figure need correction |
| Mass | 1.07 kg per wing, 32.7 W/kg BOL at normal incidence, 16.6 W/kg orbit-average EOL |

---

## Problems

1. **Strings for a 14.4 V bus.** A 3U spacecraft uses a 4S Li-ion battery (12.0–16.8 V) and a buck MPPT with the same duty limit and drops as EOSAT-1. Using the cell of Worked example 5.1, find the minimum number of cells per string and the cold open-circuit voltage at −60 °C. *Answer:* (16.8/0.95 + 0.75)/2.057 = 18.43/2.057 → 9 cells; 9 × 3.228 = 29.1 V.

2. **Bypass-diode dissipation.** A string of the EOSAT-1 wing operates at 0.511 A. One cell is permanently shaded by an antenna for 20 minutes of each sunlit arc. With the diode of §5.5.2 (0.67 V), find the energy the diode dissipates per orbit. *Answer:* 0.67 × 0.511 × 1/3 h = 0.114 Wh.

3. **Hot-spot temperature.** A shaded cell without a bypass diode dissipates 5.15 W. The cell (30.18 cm²) radiates from both faces with an emissivity of 0.85 and receives no other heat. Estimate its equilibrium temperature. Then add the sunlight it still absorbs (absorptance 0.91, half illumination, 1361 W/m², less the electrical output, which is zero in reverse bias) and repeat. *Answer:* (5.15/(2 × 0.85 × 5.67 × 10⁻⁸ × 0.003018))^(1/4) = 365 K (92 °C) from the dissipation alone; with 1.87 W of absorbed sunlight, 394 K (121 °C), against 65 °C for its neighbours.

4. **Body-only power.** EOSAT-1's wings fail to deploy and the spacecraft holds its nominal nadir attitude. From §5.5.4, what is the orbit-average generation at the worst β and end of life, and what fraction of the 22.9 W nominal load does it cover? *Answer:* 10.23 W, 45 %.

5. **SADA rate requirement.** A spacecraft in a 400 km orbit (period 92.6 min) tracks the Sun with a single-axis drive. Find the tracking rate, and the time a 1.0 °/s drive needs to unwind 360° of cable wrap once per orbit. *Answer:* 360/(92.6 × 60) = 0.0648 °/s; 360 s.

6. **Wing count for a payload.** A 6U variant of EOSAT-1 adds a 50 W payload operated 20 % of each orbit, on top of the 22.9 W nominal load. Using Table 5.3's method at the worst β, find the required wing area, and decide whether two EOSAT-1 wings suffice. *Answer:* orbit-average load 32.9 W; $P_{SA,sun}$ = 32.9 (1 + 0.3576/(0.94 × 0.6424)) = 52.38 W; $A$ = (52.38 − 15.93)/(267.2 × 0.8602) = 0.159 m² < 0.240 m², two wings suffice.

7. **Flexible against rigid.** A flexible wing of the same cell area has an areal density of 1.0 kg/m² plus 0.3 kg of mechanism per wing. Compare its mass and specific power (EOL, normal incidence) with EOSAT-1's 1.07 kg wing, assuming the same 84 % packing. *Answer:* 0.143 × 1.0 + 0.3 = 0.443 kg; 32.06 W/0.443 kg = 72 W/kg against 30.0 W/kg.

8. **Wing shadow on the body.** With the SADA tracking near orbit noon, the −Y wing can shade part of the −Y body face. If the shadow removes the −Y face for the half of the sunlit arc around noon, estimate the orbit-average loss at the worst β and end of life. *Answer:* the −Y face gives $K A |\sin\beta| (1-f)$ = 267.2 × 0.030 × 0.510 × 0.6424 = 2.63 W orbit-average; half of it is 1.31 W.

---

## References

- [ECSS-E-ST-20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, ESA-ESTEC, 8 April 2022. https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/
- [ECSS-E-ST-20-08] ECSS, *Space engineering — Photovoltaic assemblies and components*, ECSS-E-ST-20-08C Rev.2, 20 April 2023. https://ecss.nl/standard/ecss-e-st-20-08c-rev-2-photovoltaic-assemblies-and-components-20-april-2023/
- [ECSS-Q-ST-30-11] ECSS, *Space product assurance — Derating – EEE components*, ECSS-Q-ST-30-11C Rev.2, 23 June 2021. https://ecss.nl/list-of-published-ecss-standards-long/
- [Rauschenbach1976] Rauschenbach, H. S., *Solar Cell Array Design Handbook, Vol. 1*, JPL SP 43-38 (NASA-CR-149364), Jet Propulsion Laboratory, October 1976. https://ntrs.nasa.gov/citations/19770007250
- [SoA2026] Yost, B. D., Kempa, B. C., Burkhard, C. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, NASA Ames Research Center, 2026, Ch. 3 "Power". https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf
- [ISIS-ICEPS2-DS] ISISPACE, *ICEPS2 Datasheet*, ISIS-ICEPS2-DSH-0001, 01_02. [ISIS-IMEPS2-DS] ISISPACE, *IMEPS2 Datasheet*, ISIS-IMEPS2-DSH-0001, 02_00. [ES-EPS] EnduroSat, EPS product page.
- [ES-6Uarray] EnduroSat, *6U CubeSat Deployable Solar Array* (product page). https://www.endurosat.com/products/6u-deployable-solar-array/
- [GSFC-STD-1000I] NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev. I, 2025. https://standards.nasa.gov/system/files/tmp/GSFC-STD-1000RevI_Approved_0.pdf
- [MIT-16.851] MIT OpenCourseWare, *16.851 Satellite Engineering*, Fall 2003, lecture 3 "Spacecraft Power Systems". https://ocw.mit.edu/courses/16-851-satellite-engineering-fall-2003/
- [D1] Newland, F., *Concurrent Spacecraft Design*, open space book series D1, CC BY 4.0, §9.2.
- [O1] Newland, F., *Spacecraft Mission Operations*, open space book series O1, CC BY 4.0.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/eps.yaml`, `simulation.yaml`, `manual/01_eps.md`; simulator model `sim/packages/smo-simulator/src/smo_simulator/models/eps_basic.py`; closure tool `sim/tools/power_budget.py`.
