# Chapter 8 — Power architectures: DET, MPPT and the bus

> **Recommended background.** Chapter 5 (string voltages over temperature and life), Chapter 6 (the battery's OCV, which sets a battery-clamped bus) and Chapter 3 (the cell's I–V curve). *Concurrent Spacecraft Design* (D1) §9.1.3 introduces the architecture types this chapter analyses. Standards: ECSS-E-ST-20C Rev.2 §5.7 [ECSS-E-ST-20]; ECSS-E-ST-20-20C and its handbook ECSS-E-HB-20-20A [ECSS-E-ST-20-20; ECSS-E-HB-20-20]. Open design reference: Rojas, Takashi and Cho (2020) [Rojas2020].

The array produces power at a voltage set by its I–V curve, the battery accepts and returns it at a voltage set by its state of charge, and the loads want something stable. The **power architecture** decides how these three are joined: whether the array is connected directly to the battery or through a converter that tracks its maximum power point, whether the bus voltage follows the battery or is regulated, and where the remaining regulation happens. The choice fixes the string length of Chapter 5, the converter design of Chapter 9, the protection scheme of Chapter 10 and the way every user unit is designed.

This chapter compares the two ways of moving array power to the bus over a whole EOSAT-1 orbit, with temperatures and bus voltages from the simulator, reviews the bus types, and runs a weighted trade among five architectures. It ends by stating what EOSAT-1 is. That last step is needed because the baseline is not consistent: the manual describes a maximum power point tracker feeding an unregulated battery bus, while the simulator's code comments call the bus "direct-energy transfer", apply a tracker efficiency, and publish a string voltage that lies inside the battery window, where neither a step-down nor a step-up tracker can follow it across the whole range (finding S3-DR-06 for the editor; open question 1 of the volume plan).

## Learning objectives

By the end of this chapter you will be able to:

1. Describe direct-energy-transfer (shunt-regulated) and peak-power-tracking architectures and derive the power each delivers over an orbit.
2. Compare regulated, sun-regulated and battery-clamped buses for efficiency, mass, user design and fault behaviour.
3. Run a weighted trade study for a CubeSat EPS architecture with an explicit evaluation matrix and a sensitivity analysis on the weights.
4. Identify EOSAT-1's architecture and state the consequences of its choices.

---

## 8.1 Getting array power to the bus

### 8.1.1 Direct energy transfer and shunt regulation

In a **direct-energy-transfer** (DET) system the array strings connect to the bus through blocking diodes only, with no converter in series (Figure 8.1a). The array therefore operates at whatever voltage the bus imposes. When the array produces more than the loads and the battery can take, a **shunt regulator** across the array or the bus diverts the surplus, either by short-circuiting whole strings (sequential switching shunt regulators switch strings one at a time) or by dissipating it in a linear element. Because nothing sits in series, DET has the highest efficiency when the array's maximum power point happens to lie at the bus voltage, the fewest parts, and no converter whose failure can cut off the array. Its weakness is that the operating point is wherever the bus puts it, which is rarely the maximum power point.

Shunt regulators come in three main forms. A **linear shunt** drives a transistor in its linear region across the bus and turns the surplus into heat in the transistor and a resistor; it is simple and quiet but concentrates the heat. A **switched shunt** short-circuits whole array sections through a transistor, so that each section is either delivering its full current to the bus or shorted; when shorted, the section dissipates almost nothing, because its voltage is near zero, and the heat stays on the array, which is designed to dissipate the full absorbed sunlight anyway. The **sequential switching shunt regulator** (S3R) used on many European spacecraft switches sections one at a time, so that all but one are either fully on or fully off and only one section switches at any instant, which keeps the ripple small. On a battery-clamped CubeSat bus the shunt mostly acts at the top of charge, when the battery has reached its end-of-charge voltage and the loads take less than the array delivers; the shunt must then hold the bus at the charge voltage, which makes it the battery's charge controller in a DET design.

The power one string delivers to the bus is

$$P_{DET} = V_{bus}\; I_{str}\!\left(V_{bus} + V_{block} + V_{harn}\right)$$

where $I_{str}(V)$ is the string's I–V curve at the present temperature, illumination and age, and the drops $V_{block}$ and $V_{harn}$ are those of Chapter 5. On a battery-clamped bus $V_{bus}$ moves with the battery's state of charge (Chapter 6), so the operating point slides along the curve through every orbit.

### 8.1.2 Series MPPT

In a **peak-power-tracking** system a DC–DC converter sits between each array section and the bus (Figure 8.1b). The converter adjusts its input voltage to hold the array at its maximum power point and delivers that power, less its own losses, at the bus voltage:

$$P_{MPPT} = \eta_{conv}\left[P_{mp} - I_{mp}\left(V_{block} + V_{harn}\right)\right]$$

where $P_{mp}$ and $I_{mp}$ are the string's maximum power and current and $\eta_{conv}$ the converter's efficiency, which EOSAT-1's simulator sets at 0.97 (eps_basic `mppt_efficiency`; NUMBERS note N2). The converter must be able to map the string's maximum power voltage onto the bus voltage over the whole range of both. A step-down (buck) converter needs the string voltage always above the bus; a step-up (boost) converter needs it always below; a buck-boost converter (four-switch or SEPIC) accepts either, with more parts and somewhat lower efficiency. Chapter 9 designs the converter and its tracking algorithm.

![Figure 8.1](figures/out/fig_s3_08_1_blocks.png)

**Figure 8.1** — Three ways to join array, battery and loads: (a) direct energy transfer with a shunt regulator on a battery-clamped bus; (b) series MPPT onto a battery-clamped bus; (c) a regulated bus with battery charge and discharge regulators.

*[Source: drawn for this book after the architecture descriptions of D1 §9.1.3, Rojas2020 and SoA2026 Ch. 3]*

### 8.1.3 Where DET loses and where MPPT loses

DET loses whenever the bus voltage is away from the array's maximum power voltage. That happens in three situations: when the array is cold, at eclipse exit, and its maximum power voltage is well above the bus; when the battery is at low state of charge and drags the bus down; and over life, as radiation lowers the array voltage. DET designs choose the string length so that the hot end-of-life maximum power voltage sits near the bus voltage the battery spends most of its time at, and accept the losses at the other corners.

MPPT loses its conversion efficiency all the time, typically 3–5 % for a well-designed converter at moderate load, plus a small tracking loss when the operating point dithers about the maximum (Chapter 9). It wins when the array is cold or the battery low, and over life. Which architecture delivers more energy therefore depends on how much of each orbit the array spends away from the bus voltage, and that depends on the array temperature profile and on the battery's SoC profile. Rojas, Takashi and Cho compare the two on a lean-satellite design and describe a DET system whose bus is regulated by a bidirectional buck converter between bus and battery [Rojas2020]. Worked example 8.1 makes the comparison on EOSAT-1.

**Worked example 8.1: DET against MPPT over one EOSAT-1 orbit.**

*Inputs.* One wing string, tracked, at the worst-generation β (−30.66°, illumination 0.860), at three-year end of life and at beginning of life; the cell model of Chapter 5 (EXT-S3-01/02/09). Wing temperature and bus voltage over the orbit are taken from the production simulator: a nominal-profile run of `sim/tools/power_budget.py` on the worst-β day, recording the thermal network's wing nodes and the EPS bus voltage tick by tick (read-only; `analysis/ch08_det_vs_mppt.py`). Blocking diode 0.45 V and harness 0.30 V `[ASSUMPTION]` as Chapter 5; buck efficiency 0.97 (eps_basic). DET string lengths from 12 to 18 cells are scanned and compared per cell, so that the comparison is made for the same cell area.

*Results: the inputs.* Over the settled orbit, the simulator's wing temperature runs from −49.3 °C at eclipse exit to a maximum of 57.0 °C, with a sunlit mean of 31.6 °C; the bus voltage runs from 32.37 V to 33.43 V, with a sunlit mean of 33.26 V, because at a nominal 13 % DoD the battery spends most of the sunlit arc near full charge and on the simulator's 33.4 V cap. The configuration's array temperature of 65 °C (eps.yaml `array_temp_sunlit_c`) is therefore conservative against the simulator's own thermal network, which nonetheless feeds only the thermal model and not the generation; Chapter 13 discusses the gap.

*Results: the energies.* Per string and per orbit at end of life, MPPT delivers 16.32 Wh. DET with the same 18 cells delivers 14.46 Wh, 12.8 % less; with 16 cells, the length that maximises DET energy per cell at end of life, it delivers 14.16 Wh, and MPPT's advantage for equal cell area shrinks to 2.4 %. At beginning of life the figures are 19.5 % against 18 cells and 2.3 % against the best DET length (15 cells). Figure 8.2 shows the P–V curves behind these numbers, and Figure 8.3 the delivered power through the orbit.

![Figure 8.2](figures/out/fig_s3_08_2_det_point.png)

**Figure 8.2** — P–V curves of one wing string at end of life, tracked at the worst β, at four temperatures: 16 cells (left) and 18 cells (right). Dots mark the maximum power points; the shaded band is the battery-clamped bus window plus the 0.75 V of diode and harness drops, where a DET string must operate.

*[Source: analysis/ch05_cell_model.py]*

![Figure 8.3](figures/out/fig_s3_08_3_det_vs_mppt.png)

**Figure 8.3** — Power delivered to the bus by one wing string over an orbit at the worst β and end of life: buck MPPT with 18 cells, DET with 18 cells, and DET with 16 cells scaled to the same cell area. The grey line is the wing temperature from the simulator's thermal network.

*[Source: analysis/ch08_det_vs_mppt.py]*

The orbit has two phases. At eclipse exit the wing is cold and its maximum power voltage is far above the bus: the tracker delivers 19.05 W, 43 % more than the 18-cell DET string (13.28 W) and 28 % more than the 16-cell string scaled to the same area (14.93 W). As the wing warms, the 16-cell string's maximum power voltage comes down into the bus window; 21 minutes after eclipse exit, with the wing at 33.6 °C, DET overtakes the tracker and stays slightly ahead for the rest of the sunlit arc, because it operates close to the maximum without conversion loss (`analysis/ch08_problems.py`).

*Sensitivity.* The comparison changes with the bus voltage and the array temperature (Table 8.1).

**Table 8.1** — MPPT advantage over DET for equal cell area, per wing string, end of life, worst β.

| Condition | MPPT 18 cells (Wh/orbit) | DET 16 cells (Wh/orbit) | MPPT advantage per cell | Best DET length |
|---|---|---|---|---|
| Simulator bus (32.4–33.4 V), simulator wing temperature | 16.32 | 14.16 | 2.4 % | 16 |
| Bus held at 28.8 V (half charge) | 16.32 | 12.53 | 15.7 % | 14 |
| Bus held at 26.0 V (deep-discharge recovery) | 16.32 | 11.32 | 28.2 % | 14 |
| Simulator bus, wing at a constant 65 °C | 15.02 | 13.37 | −0.1 % | 16 |

*[Source: analysis/ch08_det_vs_mppt.py]*

On a battery that stays near full charge with a warm wing, a well-chosen DET string matches MPPT; on a battery recovering from a deep discharge, MPPT delivers 28 % more from the same cells, at exactly the time the spacecraft needs it. A DET string sized for the full battery (16 cells) also loses most of its power if the bus is held low for long, because its operating point falls far below the knee. That case is the one fault management depends on (Chapter 11).

*Check.* A limiting case checks the two formulas against each other: if the bus sits exactly at the string's maximum power voltage less the drops, DET and MPPT operate at the same point and their ratio must be $1/\eta_{conv}$. The script gives 1.031, equal to 1/0.97. As a second check, the MPPT energy at a constant 65 °C (15.02 Wh) is 8 % below the energy with the simulator's wing temperatures (16.32 Wh), consistent with a power temperature coefficient of about −0.2 % per kelvin over the 34 K difference between 65 °C and the sunlit mean of 31.6 °C.

*Further costs of DET.* A DET array must shed its surplus. At beginning of life with a full battery, the four wing strings of 16 cells would deliver 59.35 W at 33.4 V; with a sunlit load of 22.9 W, a shunt must absorb up to 36.45 W, and that heat must go somewhere on a 6U spacecraft (an upper bound, since the body faces also contribute and the battery may still accept some charge). A tracker sheds surplus by moving its operating point away from the maximum, which dissipates nothing. The cold-string open-circuit voltage at eclipse exit also appears directly on a DET bus unless the shunt clamps it: 51.65 V for a 16-cell string at −60 °C, far above any user's 33.6 V rating. DET systems therefore always include a shunt or clamp sized for the cold case.

---

## 8.2 Bus types

### 8.2.1 Fully regulated

A **regulated bus** holds the bus at a fixed voltage, typically 28 V or 50 V on large spacecraft, within a narrow tolerance in sunlight and in eclipse (Figure 8.1c). In sunlight a shunt regulator or MPPT stage sets it; a battery charge regulator (BCR) controls charging; in eclipse a battery discharge regulator (BDR) boosts the battery to the bus voltage. Users see a clean, stable supply and can use simple point-of-load converters. The price is two more converters in the battery path, each with its own losses and failure modes, and more mass. ECSS-E-ST-20C Rev.2 §5.7 and ECSS-E-ST-20-20 define the bus classes and the interface requirements a regulated bus must meet: voltage tolerance, ripple, transient response and output impedance [ECSS-E-ST-20; ECSS-E-ST-20-20]. The handbook ECSS-E-HB-20-20 gives the reasoning behind the limits [ECSS-E-HB-20-20].

### 8.2.2 Sun-regulated

A **sun-regulated** bus is regulated in sunlight by the array regulator and follows the battery in eclipse, without a BDR. It removes one converter from the regulated design and gives the users a bus that is tight in sunlight and wide in eclipse.

### 8.2.3 Battery-clamped

A **battery-clamped** (unregulated) bus connects the battery directly to the bus, so the bus voltage is the battery voltage: 24.0–33.6 V for EOSAT-1's 8S pack, plus or minus the drop across the battery's internal resistance. The array path, DET or MPPT, feeds the bus and therefore charges the battery. This is the simplest and lightest bus for a small spacecraft, and the one most CubeSat power units use. It moves the regulation burden to whatever is connected to the battery rail: each such unit must accept the full battery window at its input, which in practice means a wide-input DC–DC converter in every unit that takes the rail directly (§8.2.5 shows that in a bought stack most boards do not). It also makes the battery the bus's energy store and filter, so the battery's impedance becomes the bus impedance (Chapter 9), and any battery fault is a bus fault (Chapter 7).

The choice of battery size and bus voltage go together on a battery-clamped bus. A higher voltage lowers the current for a given power, so harness, connectors and converter switches carry less current and lose less in $I^2R$; a lower voltage reduces the number of cells in series and the voltage stress on every part. A 3U spacecraft drawing 5 W can work with a 2S or 4S battery and a bus between 6 and 17 V. EOSAT-1's orbit-average loads, from 22.9 W nominal to 46.10 W with continuous imaging (the simulator run of Chapter 5), are served at 0.80–1.60 A at the 28.8 V nominal of its 8S bus, where a 4S bus would need twice the current. The bus window also sets the input range every user's converter must accept, and a ratio of maximum to minimum of 1.4 (33.6/24.0) is easy for commercial wide-input converters.

### 8.2.4 Distributed point-of-load rails

Whatever the main bus, the electronics need low voltages: 5 V, 3.3 V, 1.8 V and below. Centralised rails generate them in the power unit and distribute them; distributed point-of-load converters generate them in each unit from the main bus. Centralised rails save converters but distribute low voltages at high currents through harness and connectors, which costs voltage drop and makes one rail's fault everyone's fault. Distributed converters cost a converter per unit but isolate faults and keep currents low in the harness. EOSAT-1's configuration bills every load at the main bus (eps.yaml line powers), which implies distributed point-of-load conversion inside each unit; Chapter 9 uses an efficiency of 0.88 for those converters (EXT-S3-08).

### 8.2.5 Battery voltage classes of bought power systems

A team that buys its power unit does not choose a bus voltage freely. It chooses a product, and the product fixes the battery rail. The public datasheets of catalogue CubeSat power units sort by the number of lithium-ion cells in series `[values read by text extraction from the datasheets cited; to be confirmed against each vendor's current datasheet before use]`.

**Table 8.5** — Battery voltage classes of catalogue CubeSat power units, from public datasheets.

| Class | Battery rail (V) | Public examples | Regulated rails offered beside it |
|---|---|---|---|
| 2S | about 6.4 to 8.4 | A 1U-to-3U unit with a 2S1P, 7.2 V, 28.8 Wh pack [ISIS-ICEPS2-DS]; a unit with a maximum battery voltage of 8.2 V [AAC-STARBUCK]; a 6U unit at 6.4 to 8.4 V [NA-M6P] | 3.3 V and 5 V; some add 12 V or a settable rail |
| 4S | about 12.8 to 17.5 | The same 1U-to-3U family with a 4S1P, 14.4 V pack [ISIS-ICEPS2-DS]; a modular unit with a 12.8 to 16 V rail [ISIS-IMEPS2-DS]; a dock for 16 V packs [GS-P60]; a 6U-class unit with a 14.7 to 17.5 V system bus [ES-EPS] | 3.3 V and 5 V; some add 12 V, a settable rail or a 28 V output |
| 8S | 24.0 to 33.6 | A dock with a 32 V pack option [GS-P60], with the pack EOSAT-1 carries [GS-BPX] | 3.3 V and 5 V from the dock |

*[Source: vendor datasheets as cited; survey of December 2026 for the series' design tools]*

Most catalogue boards do not run from the battery rail at all. On a board stack the power unit supplies regulated 3.3 V and 5 V on fixed pins of the stack connector, and computers, radios and sensors are designed for those rails; the battery rail is taken only by the units that need power the regulated rails cannot supply, such as transmitters, wheels and thrusters. That is centralised conversion in the terms of §8.2.4, and it is the common arrangement in bought stacks. EOSAT-1 is the other arrangement: its configuration bills every load at the 24.0–33.6 V bus, so each unit carries its own converter.

A unit described as taking "the battery voltage" sees a different supply in each class. A radio that accepts 6.5 to 20 V works on a 2S or a 4S rail and not on an 8S one [ISIS-TRXVU]; a unit designed for a 28 V-class supply may have a stated maximum below the 33.6 V of a full 8S pack. The match between each unit's stated input range and the battery rail has to be checked unit by unit, and §8.4.4 does this for EOSAT-1. A second, buildable example built with GenCube is planned, on a 2S rail.

---

## 8.3 Architecture trade

### 8.3.1 Criteria

A trade study compares workable alternatives against criteria derived from the requirements, with weights fixed before scoring and a sensitivity analysis afterwards (D1, and the trade-study method of the series' systems engineering volume D2). For a CubeSat EPS architecture, six criteria capture the requirements of Chapter 1.

1. **Delivered energy** per cell per orbit, at end of life, averaged between the nominal bus and a deep-discharge recovery bus at 26.0 V (weight 0.25). It traces to the energy-balance requirement and to recovery after a fault.
2. **Mass** of the power conditioning (0.15), from the number and size of converters.
3. **Part count and complexity** (0.15), as a proxy for cost, reliability and the effort to verify.
4. **Fault tolerance** (0.20): whether a single failure in the conditioning loses a whole section, and whether the architecture survives the cell and string failures of Chapters 5 and 7.
5. **User rail complexity** (0.15): how wide a voltage range each user must accept.
6. **EMC** (0.10): the number and power of switching converters.

The weights total 1.0 and were set from the requirement priorities before any option was scored.

### 8.3.2 Evaluation matrix

**Worked example 8.2: EOSAT-1 architecture trade.**

*Options.* Five architectures, each with the string length its converter needs on EOSAT-1's array.

- **A. DET with shunt, battery-clamped bus, 16-cell strings** (hot end-of-life Vmp 32.91 V, inside the bus window; cold Voc 51.65 V clamped by the shunt).
- **B. Buck MPPT, battery-clamped bus, 18-cell strings** (hot end-of-life Vmp 37.02 V, above the 36.12 V buck minimum; cold Voc 58.1 V; Chapter 5).
- **C. Boost MPPT, battery-clamped bus, 7-cell strings.** A boost converter needs its input below its output at all times, so even the cold open-circuit voltage must be below the 24.0 V bus minimum: 7 cells give 22.6 V at −60 °C and 14.4 V at the hot end-of-life maximum power point. A wing then carries five strings of seven, with 2.5 times the current of an 18-cell string for the same power.
- **D. Buck-boost MPPT, battery-clamped bus, 15-cell strings.** The simulator's published string voltage of 32.4 V (eps_basic `_SA_MPP_V`) corresponds to 14.9 cells at 65 °C beginning of life, or 13.4 cells at 28 °C. A 15-cell string's maximum power voltage runs from 30.85 V (hot, end of life) to 44.78 V (cold), straddling the 24.0–33.6 V bus window, so neither buck nor boost alone can track it; it needs a buck-boost converter.
- **E. Regulated 28 V bus**: MPPT on the array, BCR and BDR on the battery.

*Energy scores.* Energy per cell per orbit (`analysis/ch08_trade.py`) uses the Worked example 8.1 results with converter efficiencies of 0.97 (buck, simulator), 0.95 (boost) and 0.94 (buck-boost), and 0.95 each for the BCR and BDR on the 37 % share of load energy that passes through the battery `[ASSUMPTION: typical CubeSat-class efficiencies, to replace with datasheet values]`. The values are 0.796 Wh (A), 0.907 Wh (B), 0.888 Wh (C), 0.878 Wh (D) and 0.874 Wh (E), scaled linearly to scores from 1 (lowest) to 5 (highest).

*Other scores.* Engineering judgements on a 1–5 scale, with the reason for each in Table 8.2.

**Table 8.2** — Evaluation matrix for the EOSAT-1 EPS architecture (weights in the header; scores 1–5, higher is better).

| Option | Energy (0.25) | Mass (0.15) | Parts (0.15) | Fault tolerance (0.20) | User rails (0.15) | EMC (0.10) | Weighted total |
|---|---|---|---|---|---|---|---|
| A. DET + shunt, 16 cells | 1.00 | 5 | 5 | 3 | 2 | 4 | 3.05 |
| B. Buck MPPT, 18 cells | 5.00 | 4 | 4 | 4 | 2 | 3 | **3.85** |
| C. Boost MPPT, 7 cells | 4.32 | 3 | 3 | 3 | 2 | 3 | 3.18 |
| D. Buck-boost MPPT, 15 cells | 3.98 | 3 | 2 | 3 | 2 | 2 | 2.85 |
| E. Regulated 28 V bus | 3.81 | 2 | 1 | 3 | 5 | 2 | 2.95 |

*[Source: analysis/ch08_trade.py]*

*Reasons for the judgement scores.* Mass and parts: DET has only a shunt and diodes (5); buck MPPT adds one small converter per string (4); boost needs more strings and higher-current inductors (3); buck-boost adds switches per channel (3 for mass, 2 for parts); the regulated bus adds BCR and BDR to an MPPT stage (2 and 1). Fault tolerance: buck MPPT with one channel per string loses one string per converter failure and survives a stuck channel, and its strings tolerate one bypassed cell late in life only marginally (Chapter 5), so 4; DET's shunt is a single element whose short-circuit failure removes the array and whose open failure over-charges the battery (3); boost and buck-boost have more parts per channel (3); the regulated bus protects users from battery faults but its BDR is a single point in eclipse unless duplicated (3). User rails: every battery-clamped option gives the users 24.0–33.6 V (2); the regulated bus gives 28 V ± a few per cent (5). EMC: DET switches strings at low frequency (4); every MPPT switches continuously (3), more so for the four-switch buck-boost (2); the regulated bus adds two more switching stages (2).

![Figure 8.4](figures/out/fig_s3_08_4_trade.png)

**Figure 8.4** — Weighted scores of the five architecture options, with each bar divided into the contributions of the six criteria (weights in brackets).

*[Source: analysis/out/ch08_trade.json]*

*Result.* Buck MPPT onto the battery-clamped bus scores 3.85, ahead of boost MPPT (3.18) by 0.67, with DET (3.05), the regulated bus (2.95) and buck-boost (2.85) behind.

### 8.3.3 Sensitivity

The result was tested for its dependence on the weights. Changing each weight by ±20 % in turn, and renormalising, never changes the winner. Drawing 20 000 weight sets with every weight perturbed uniformly by up to ±20 %, buck MPPT wins in all of them. The regulated bus would win only if the weight on user rail complexity rose to 0.35 or more, more than any other criterion, which would reflect a programme that buys many units off the shelf designed for a regulated 28 V bus and cannot accept a wide input range. The energy criterion dominates the gap between A and B: with the bus near full charge DET loses only 2.4 % per cell, and A's rank depends on how much weight the recovery case receives. A team confident that its battery never leaves the top of its charge could reasonably choose DET; EOSAT-1's fault management (Chapter 11) depends on recovering from a deep discharge, so it cannot.

---

## 8.4 EOSAT-1's architecture

### 8.4.1 Series MPPT onto a 24.0–33.6 V battery bus

The manual describes the arrays as "wired straight to the MPPT" and the bus as an unregulated battery bus at 28.8 V nominal (manual 01_eps.md §2.1, §2.2). The trade of §8.3 selects the same architecture, with a buck converter per wing string and per ±X face string, and boost channels for the short ±Y and +Z body strings (Chapter 5, Table 5.2). This book therefore treats EOSAT-1 as a series-buck MPPT system feeding a battery-clamped bus, and answers open question 1 that way, subject to the author's ruling.

The choice has five consequences that later chapters work out.

1. **Strings of 18 cells** with 0.91 V of headroom at the hot end of life, which sets a wing temperature limit of about 76 °C for S2 to verify (Chapter 5).
2. **Converter inputs rated for 58.1 V** at the cold extreme, 72.6 V after derating, so 100 V class parts (Chapter 5; Chapter 9 designs the converter).
3. **Users designed for 24.0–33.6 V**, each with its own point-of-load converters (Chapter 9, EXT-S3-08). Two of EOSAT-1's bought units are not: §8.4.4 checks every user and raises findings S3-DR-28 and S3-DR-29.
4. **The battery is the bus.** Its internal resistance sets the bus impedance and its voltage carries the protection ladder, which must therefore account for a failed cell (Chapter 7, finding S3-DR-01; Chapter 11).
5. **Charge control lives in the MPPT converters**, which must leave the maximum power point and regulate the battery voltage once it reaches its end-of-charge value (the constant-voltage phase, Chapter 9).

### 8.4.2 String voltage and converter topology

Table 8.3 brings together the string voltages that tie string length to converter topology.

**Table 8.3** — String voltages by length and the converter each length requires on EOSAT-1's 24.0–33.6 V bus (cell model of Chapter 5).

| Cells | Vmp hot EOL (V) | Vmp hot BOL (V) | Vmp cold (V) | Voc cold (V) | Converter that can track over the whole range |
|---|---|---|---|---|---|
| 7 | 14.40 | 15.23 | 20.90 | 22.60 | boost |
| 15 | 30.85 | 32.63 | 44.78 | 48.42 | buck-boost (straddles the window) |
| 16 | 32.91 | 34.80 | 47.76 | 51.65 | DET near full charge; neither buck nor boost |
| 18 | 37.02 | 39.15 | 53.73 | 58.10 | buck |

*[Source: analysis/ch08_trade.py; hot 65 °C, cold −60 °C (EXT-S3-07)]*

### 8.4.3 What the simulator models

The EOSAT-1 simulator does not model string voltages or converter physics. It multiplies the cell efficiency by a loss stack that includes a fixed MPPT efficiency of 0.97 (NUMBERS note N2) and reports a constant string voltage of 32.4 V whenever a string carries current; its currents are referenced to the bus voltage (eps_basic). The bus voltage follows the loaded battery up to a cap of 33.4 V. That model is consistent with a tracker on a battery-clamped bus as far as energy is concerned. The published 32.4 V corresponds to a string of about 15 cells, which on this bus would need a buck-boost converter, and the code comment calling the bus "direct-energy transfer" describes neither the manual nor the code's own efficiency term. The book recommends two changes for the author's decision (finding S3-DR-06, Appendix E): publish a string voltage computed from an 18-cell string's maximum power voltage at the array temperature, and correct the comment. Neither changes any generation figure. The simulator's array temperature, a constant 65 °C, is a second simplification: its own thermal network puts the sunlit wing mean at 31.6 °C on the worst-generation day, so generation is underestimated by several per cent, a conservative error that Chapter 13 quantifies (finding S3-DR-11).

### 8.4.4 Checking every user against the bus

Consequence 3 of §8.4.1 is a requirement on other people's hardware, and requirement EPS-R5 (Chapter 1, Table 1.2) states it: every user performs across 24.0–33.6 V. For a unit the project designs, the requirement goes into the unit's specification. For a unit that is bought, the input range is already printed on its datasheet, and the check is a comparison. The engineer lists every unit that takes the bus, writes its published input range beside it, and compares both ends of the range with both ends of the bus, including the charge cap and the lowest level at which the unit's line is still powered.

**Worked example 8.3: EOSAT-1's rail users.** *Inputs.* The bus window 24.0–33.6 V and the linear open-circuit voltage 24.0 + 9.6 SoC V (eps.yaml; Chapter 9); the 33.4 V bus cap of the simulator; the load-shed levels of `simulation.yaml` (`ttc_tx` 27.2 V, `prop` 26.1 V, under-voltage flag 28.4 V); the published input ranges of the two units the configuration names as reference parts, and of representative catalogue units of the classes EOSAT-1 carries. *Method.* `analysis/ch08_rail_users.py` compares each range with the window and, where the range ends inside the window, computes the state of charge at which the open-circuit bus crosses it.

**Table 8.6** — EOSAT-1's bus against the published input ranges of its reference parts and of representative units of its other classes.

| Unit | Published input range (V) | Against 24.0–33.6 V | Source |
|---|---|---|---|
| Iodine thruster (reference part of `prop.yaml`) | 12 to 28 | Exceeded above 28.0 V: every state of charge above 41.7 % | [THRUSTME-NPT30], as cited in S5 |
| S-band transceiver (reference part named in `eps.yaml`) | 11 to 28 | Exceeded above 28.0 V: every state of charge above 41.7 % | `eps.yaml` comment; [ES-SBAND] |
| Reaction wheel of the configured 30 mN m s class | 3.5 to 6.0 (absolute maximum 7) | Below the bus: needs a converter in the AOCS line | [RL-RW-ICD] |
| Star tracker, a catalogue unit in its wide-input build | 9 to 34 | Inside | [RL-ST16-ICD] |
| GNSS receiver, a catalogue board | 3.3 ± 5 % | Below the bus: needs a converter | [NOVATEL-OEM719] |

*[Source: analysis/ch08_rail_users.py; out/ch08_rail_users.json; input ranges read by text extraction from the documents cited, to be confirmed against the current datasheet of the unit selected]*

*Result.* Three rows need a converter between the bus and the unit, which EXT-S3-08 already assumes inside each unit or its line; they are a reminder that the converter has to exist in somebody's parts list. One row is inside the window. Two rows fail at the top. The open-circuit bus is 28.0 V at (28.0 − 24.0)/9.6 = 41.7 % state of charge, and the under-voltage flag, the first rung of the protection ladder, is at 28.4 V, 45.8 %. In normal operation the battery cycles between full charge and about 86.7 % (the 13.3 % depth of discharge of Chapter 7), which is 32.3 to 33.4 V. The bus is therefore above both units' stated maximum whenever the spacecraft is healthy, by 4.3 to 5.4 V, and by 5.6 V (20 % of the maximum) at the 33.6 V top of the window. The thruster's line is powered and inside its stated range only between its shed level of 26.1 V and 28.0 V, 21.9 to 41.7 % state of charge; the transmitter's only between 27.2 and 28.0 V, 33.3 to 41.7 %. Both bands lie below the under-voltage flag.

*Sanity check.* On discharge the terminal voltage is below the open-circuit value by $I R_0$, 0.25 V at the nominal 0.80 A with EXT-S3-05, which moves the 28.0 V crossing to 44.3 % and changes nothing in the conclusion. A sagging bus helps a unit with a low maximum only in a state the protection ladder exists to leave.

**Finding S3-DR-28: the thruster's input range.** The iodine thruster on which `prop.yaml` is anchored is published with an input range of 12 to 28 V. EOSAT-1's `prop` line feeds it from the 24.0–33.6 V bus. As written, EPS-R5 is not met on that line: the unit is not stated to perform at 33.6 V, and the test of Chapter 14 (the unit on a bench supply at 24.0 V and 33.6 V) would take it above its stated maximum. *Evidence.* Table 8.6. *What a review would ask.* Whether the 28 V is an operating limit or an absolute maximum; what the unit does above it (regulate, shut down, or be damaged); whether the supplier offers another input build; and whether the line was meant to have a regulator that the configuration does not show. *Status.* Taught as found. The configuration is not changed and this volume proposes no design fix; the answers come from the supplier's interface control document, which is the primary document for the range `[to be confirmed against the supplier's current datasheet or ICD]`. S5, *Orbit Determination, Orbit Control and Propulsion*, owns the unit.

**Finding S3-DR-29: the S-band transceiver's input range.** The transceiver named as the reference part in `eps.yaml` is published with an input range of 11 to 28 V, and the `ttc_tx` line feeds it from the same bus. The case is the same as S3-DR-28 with a narrower in-range band, 27.2 to 28.0 V. *Status.* Taught as found, with no design fix proposed `[to be confirmed against the supplier's current datasheet or ICD]`. S8, *Spacecraft Communications*, owns the unit.

The findings say something about method. Chapter 1 wrote EPS-R5 from the battery outwards, and nothing in the power system's own analysis could have found the mismatch, because the configuration bills a load as a number of watts. It was found by reading two datasheets against one line of the requirements table. A power engineer keeps a rail-user list of this kind from the first day a unit is named and reruns the comparison whenever a unit or the cell count changes.

---

## Summary

**Table 8.4** — Chapter 8 in brief.

| Topic | Main points |
|---|---|
| DET | Array on the bus through diodes; no conversion loss, few parts; loses when the bus is away from Vmp (cold array, low battery, end of life); needs a shunt for surplus (up to 36.45 W on EOSAT-1 at BOL) and a clamp for the cold Voc |
| MPPT | Converter holds the array at Vmp; costs about 3 % all the time; buck needs string Vmp > bus, boost < bus, buck-boost either |
| EOSAT-1 orbit | MPPT 16.32 Wh/orbit per string (EOL); DET 18 cells −12.8 %; DET 16 cells −2.4 % per cell near full charge, −28.2 % at a 26.0 V recovery bus |
| Buses | Regulated (BCR + BDR, users simple), sun-regulated, battery-clamped (lightest; users take 24.0–33.6 V), point-of-load rails distributed in units |
| Bought power units | Battery rail fixed by the product: about 6.4–8.4 V (2S), 12.8–17.5 V (4S) or 24.0–33.6 V (8S); most stack boards run from regulated 3.3 V and 5 V |
| Rail users | Every unit's published input range compared with the bus; EOSAT-1's thruster (12–28 V) and S-band transceiver (11–28 V) are exceeded above 41.7 % state of charge (S3-DR-28, S3-DR-29) |
| Trade | Buck MPPT 3.85, boost 3.18, DET 3.05, regulated 2.95, buck-boost 2.85; unchanged by ±20 % weight changes; regulated wins only if user rails weigh ≥ 0.35 |
| EOSAT-1 | Series buck MPPT on a battery-clamped 24.0–33.6 V bus; 18-cell strings; simulator's 32.4 V string voltage and "DET" comment to be corrected (S3-DR-06) |

---

## Problems

1. **Shunt dissipation at BOL.** At beginning of life, EOSAT-1's four wing strings (16 cells, DET) deliver 59.35 W at 33.4 V. If the body faces deliver another 10 W into the bus at that moment and the battery is full, how much must the shunt dissipate with a 22.9 W load, and what fraction of the incident wing power is that? Take the incident power on the wings as 0.240 m² × 1361 W/m² × 0.860. *Answer:* 59.35 + 10 − 22.9 = 46.45 W; incident 280.9 W; 16.5 %.

2. **MPPT gain at cold eclipse exit.** At eclipse exit the wing is at −49 °C (end of life, tracked at the worst β) and the battery at 32.4 V. With the cell model of Chapter 5, find the power an 18-cell DET string delivers with its terminals at 33.15 V (bus plus drops), the power the tracker delivers, and the ratio. *Answer:* DET 0.411 A × 32.4 V = 13.33 W; MPPT 0.97 × (20.05 W − 0.75 V × Imp) = 19.15 W; ratio 1.44, in line with the first sample of Figure 8.3.

3. **Bus regulation for a user.** A unit's point-of-load converter accepts 18–36 V. Is it compatible with EOSAT-1's bus, including a 0.65 V battery sag (Chapter 6) at the lowest protection level of 25.9 V? *Answer:* yes; the lowest bus is 25.9 − 0.65 = 25.25 V > 18 V and the highest is the 33.4 V cap < 36 V.

4. **Battery-clamped bus at 4S.** If EOSAT-1 used a 4S pack (12.0–16.8 V), find the minimum buck string length with the Chapter 5 drops and duty limit, and the boost string length whose cold Voc stays below 12.0 V. *Answer:* (16.8/0.95 + 0.75)/2.057 → 9 cells for buck; 12.0/3.228 = 3.7 → 3 cells for boost.

5. **Boost against buck losses.** A boost string of 7 cells carries the same power as an 18-cell buck string at 2.57 times the current. If both converters have the same switch and inductor resistance totalling 0.5 Ω referred to the input, compare the conduction losses at 18 W. *Answer:* buck input current 18/37.02 = 0.486 A, loss 0.118 W; boost 18/14.40 = 1.25 A, loss 0.781 W, 6.6 times more.

6. **DET with a short string.** A DET string of 14 cells, the best length at a low bus, operates on EOSAT-1's simulator bus near 33.3 V. What happens to its power, and why? *Answer:* 14 cells give a hot end-of-life Vmp of 28.8 V and an open-circuit voltage of 33.6 V at 57 °C; with its terminals near 34 V the warm string is at or beyond open circuit and delivers almost nothing, so its orbit energy is 5.21 Wh against 14.16 Wh for 16 cells.

7. **Sensitivity to weights.** In Table 8.2, raise the weight on energy to 0.35 and lower mass and parts to 0.10 each (others unchanged). Recompute the totals for A and B. *Answer:* A: 0.35 × 1 + 0.10 × 5 + 0.10 × 5 + 0.20 × 3 + 0.15 × 2 + 0.10 × 4 = 2.65; B: 0.35 × 5 + 0.10 × 4 + 0.10 × 4 + 0.20 × 4 + 0.15 × 2 + 0.10 × 3 = 3.95. B's lead grows.

8. **Rail users on another bus.** A team keeps EOSAT-1's thruster (12 to 28 V) and S-band transceiver (11 to 28 V) and moves to a bought power unit of the 4S class with a 12.8 to 16.8 V battery rail and the same linear voltage model. (a) Are the two units inside their stated ranges across the whole rail? (b) What current does the 82 W thruster line draw at the bottom of the rail, and how does it compare with the 3.417 A of the 8S bus? (c) Name one consequence for Chapter 10. *Answer:* (a) yes, 12.8 > 12 and 16.8 < 28, with 0.8 V of room at the bottom before any harness drop or battery sag; (b) 82/12.8 = 6.41 A, 1.9 times; (c) the harness, the connector contacts and the trip level of that line are all sized for nearly twice the current, and the thruster's 12 V minimum is reached after 0.8 V of drop and sag.

---

## References

- [ECSS-E-ST-20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, ESA-ESTEC, 8 April 2022. https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/
- [ECSS-E-ST-20-20] ECSS, *Space engineering — Electrical design and interface requirements for power supply*, ECSS-E-ST-20-20C, 15 April 2016. https://ecss.nl/standard/ecss-e-st-20-20c-space-engineering-electrical-design-and-interface-requirements-for-power-supply-15-april-2016-2/
- [ECSS-E-HB-20-20] ECSS, *Space engineering — Guidelines for electrical design and interface requirements for power supply*, ECSS-E-HB-20-20A, 15 April 2016. https://ecss.nl/home/ecss-e-hb-20-20a-space-engineering-guidelines-for-electrical-design-and-interface-requirements-for-power-supply-15-april-2016
- [Rojas2020] Rojas, J. J., Takashi, Y. & Cho, M., "A Lean Satellite Electrical Power System with Direct Energy Transfer and Bus Voltage Regulation Based on a Bi-Directional Buck Converter", *Aerospace* 7(7), 94, 2020. doi:10.3390/aerospace7070094
- [SoA2026] Yost, B. D., Kempa, B. C., Burkhard, C. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, NASA Ames Research Center, 2026, Ch. 3. https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf
- [Rauschenbach1976] Rauschenbach, H. S., *Solar Cell Array Design Handbook, Vol. 1*, JPL SP 43-38, Jet Propulsion Laboratory, October 1976. https://ntrs.nasa.gov/citations/19770007250
- [D1] Newland, F., *Concurrent Spacecraft Design*, open space book series D1, CC BY 4.0, §9.1.3.
- [ISIS-ICEPS2-DS] ISISPACE, *ICEPS2 Datasheet*, ISIS-ICEPS2-DSH-0001, 01_02. [ISIS-IMEPS2-DS] ISISPACE, *IMEPS2 Datasheet*, ISIS-IMEPS2-DSH-0001, 02_00. [ISIS-TRXVU] ISISPACE, TRXVU transceiver product data.
- [AAC-STARBUCK] AAC Clyde Space, *Starbuck Nano* datasheet. [NA-M6P] NanoAvionics, M6P platform summary, rev. 8. [ES-EPS] EnduroSat, EPS product page.
- [GS-P60] GomSpace A/S, *NanoPower P60 Dock Datasheet*, rev. 3.1. [GS-BPX] GomSpace A/S, *NanoPower BPX 100 Wh Datasheet*, DS 1076870 rev. 1.1.0, 2026.
- [THRUSTME-NPT30] ThrustMe, *NPT30-I2* brochure (as cited in S5, Chapter 14). [ES-SBAND] EnduroSat, S-band transceiver product page.
- [RL-RW-ICD] Rocket Lab, *RW-0.01 / RW-0.03 Mechanical and Electrical ICD*, rev. 2.0, 3 August 2021. [RL-ST16-ICD] Rocket Lab, *ST-16RT2 ICD*, rev. 1.32, 22 August 2021. [NOVATEL-OEM719] NovAtel, *OEM7 Installation and Operation*, OEM719 electrical specifications.
- EOSAT-1 configuration and simulator: `sim/configs/eosat1/subsystems/eps.yaml`, `manual/01_eps.md`; `sim/packages/smo-simulator/src/smo_simulator/models/eps_basic.py`; `sim/tools/power_budget.py`.
