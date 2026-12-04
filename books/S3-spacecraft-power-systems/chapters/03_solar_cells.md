# Chapter 3 — Solar cells: physics, I–V curves and temperature

> **Recommended background.** Chapter 2 of this book (irradiance and the AM0 spectrum); Rauschenbach's *Solar Cell Array Design Handbook*, chapters on cell characteristics [Rauschenbach1976]; NASA's SoA report, §3.2.1 [SoA2026]; ECSS-E-ST-20-08C Rev.2 [ECSS-E-ST-20-08]. Script: `analysis/ch03_cell.py` produces every number in this chapter.

Chapter 2 collapsed the whole array into a single plane-of-array constant, $K$ = 291.2 W/m² at beginning of life. This chapter opens the first part of that constant: the cell. It explains how a junction turns photons into current, how the current–voltage (I–V) curve arises and how to fit the standard single-diode model to the four numbers on a datasheet, why space cells stack three junctions and what that does to their response to the spectrum, and how temperature moves the curve. It ends with what a cell datasheet guarantees and how cells are qualified and calibrated. The worked examples build the I–V curve of EOSAT-1's cell and check the temperature factor in the configuration.

## Learning objectives

By the end of this chapter you will be able to:

1. Explain photogeneration, the p–n junction and the origin of the open-circuit voltage, short-circuit current and fill factor.
2. Fit a single-diode model to datasheet points and compute the I–V and P–V curves, and judge which fitted parameters carry physical meaning.
3. Explain current matching in multi-junction cells and the effect of the spectrum and of temperature on each junction.
4. Compute cell output at any temperature from temperature coefficients and check the coefficients against each other and against the configuration's power coefficient.
5. Describe what ECSS-E-ST-20-08 requires of cell measurements and what a datasheet does and does not guarantee.

---

## 3.1 How a solar cell works

### 3.1.1 Absorption and bandgap

A semiconductor absorbs a photon only if the photon's energy exceeds the material's bandgap $E_g$, the energy needed to lift an electron from the valence band to the conduction band. The cut-off wavelength is

$$\lambda_c = \frac{hc}{E_g} = \frac{1239.8\ \mathrm{nm\,eV}}{E_g}$$

so the junctions of a triple-junction cell, with nominal bandgaps of 1.86 eV (InGaP), 1.42 eV (GaAs) and 0.67 eV (Ge), absorb below 667 nm, 873 nm and 1851 nm respectively (Figure 2.1). These bandgaps are nominal room-temperature values used here for illustration; a real cell's sub-cells are alloys tuned by the manufacturer, and their exact gaps are not published on most datasheets.

Every absorbed photon creates at most one electron–hole pair, whatever its energy. A blue photon of 3 eV absorbed in a 1.4 eV material creates one pair and the excess 1.6 eV becomes heat within picoseconds as the carriers relax to the band edges. This thermalisation loss, together with the transparency of the material to photons below the gap, sets the fundamental limit on a single-junction cell's efficiency. A stack of junctions with decreasing bandgaps reduces both losses: each junction absorbs the part of the spectrum just above its gap and passes the rest down.

### 3.1.2 The junction and the diode equation

A p–n junction separates the pairs before they recombine. Where n-type and p-type material meet, electrons diffuse from the n side and holes from the p side until the charge left behind sets up an electric field across a thin depletion region. A minority carrier generated within a diffusion length of the junction (an electron on the p side, a hole on the n side) can wander to the depletion region and be swept across by the field. Separated carriers on either side are a current source; connected to a load, the cell drives current through it. Figure 3.1 sketches the band picture.

![Figure 3.1](figures/out/fig_s3_03_1_band.png)

**Figure 3.1** — Schematic band diagram of an illuminated p–n junction (not to scale). A photon with energy above the gap creates an electron–hole pair in the base; the electron diffuses to the depletion region and is swept to the n side; the hole stays in the base. The splitting of the quasi-Fermi levels is the voltage the cell delivers under load.

In the dark, the junction is a diode. Its current under a forward voltage $V$ is the Shockley diode equation:

$$I_D = I_0\left[\exp\left(\frac{qV}{n k T}\right) - 1\right]$$

where $I_0$ is the saturation current, set by how fast minority carriers recombine, and $n$ is the ideality factor, 1 for an ideal junction dominated by diffusion and up to 2 when recombination in the depletion region dominates. Under illumination a photocurrent $I_{ph}$, proportional to the irradiance, flows in the opposite direction. The ideal cell's terminal current is

$$I = I_{ph} - I_0\left[\exp\left(\frac{qV}{nkT}\right) - 1\right]$$

At short circuit (V = 0), $I_{sc} = I_{ph}$. At open circuit (I = 0),

$$V_{oc} = \frac{nkT}{q}\ln\left(\frac{I_{ph}}{I_0} + 1\right)$$

$V_{oc}$ grows only logarithmically with irradiance, so a cell at half sunlight loses about $(nkT/q)\ln 2$, roughly 18 mV per junction at 28 °C with n = 1, while its current halves. It falls strongly with temperature because $I_0$ rises steeply with T (§3.4).

### 3.1.3 Losses: thermalisation, recombination, series and shunt resistance

A real cell loses power in four groups of mechanism.

- **Optical and spectral.** Reflection from the surface and the coverglass, shading by the front contact grid, transmission of sub-gap photons, and thermalisation of above-gap photons.
- **Recombination.** Carriers that recombine before reaching the junction, in the bulk, at surfaces or at defects. This lowers the collected current and raises $I_0$, which lowers $V_{oc}$. Radiation damage acts through this mechanism (Chapter 4).
- **Series resistance** $R_s$: the resistance of the semiconductor layers, the contact grid, the busbars and the interconnects. It drops voltage in proportion to current and so bends the I–V curve near the maximum power point.
- **Shunt resistance** $R_{sh}$: leakage paths across the junction from defects and cell edges. A low shunt resistance steals current at every voltage and matters most at low irradiance.

Adding the two resistances to the ideal cell gives the single-diode model of §3.2.

---

## 3.2 The I–V curve

### 3.2.1 Single-diode model

The single-diode model represents the cell as a current source $I_{ph}$ in parallel with a diode and a shunt resistance, all in series with $R_s$:

$$I = I_{ph} - I_0\left[\exp\left(\frac{V + IR_s}{n V_t}\right) - 1\right] - \frac{V + IR_s}{R_{sh}}$$

with $V_t = kT/q$, 25.95 mV at 28 °C. The equation is implicit in $I$. It is solved either by Newton iteration at each voltage or explicitly with the Lambert W function, $W(x)$, defined by $W e^W = x$:

$$I = \frac{R_{sh}(I_{ph} + I_0) - V}{R_s + R_{sh}} - \frac{nV_t}{R_s}\, W\!\left(\frac{R_s I_0 R_{sh}}{nV_t(R_s+R_{sh})}\exp\left[\frac{R_{sh}(R_s(I_{ph}+I_0)+V)}{nV_t(R_s+R_{sh})}\right]\right)$$

Both routes are coded in `analysis/ch03_cell.py`, and they agree to 2.5 × 10⁻¹⁵ A across the curve for the EOSAT-1 cell, which is the independent check on the solver. pvlib's `singlediode` function implements the same model and is the reference implementation the proposed `eps_sizing` tool will be tested against [pvlib].

For a multi-junction cell the single-diode model is a lumped description. The three junctions are in series and carry the same current, so their voltages add; a single diode with a combined ideality factor and saturation current reproduces the terminal behaviour near the operating point without representing any one junction. §3.2.2 shows what that costs.

### 3.2.2 Fitting to datasheet points

A cell datasheet gives four numbers at standard conditions (AM0, 28 °C): $V_{oc}$, $I_{sc}$, and the voltage and current at the maximum power point, $V_{mp}$ and $I_{mp}$. The model has five unknowns: $I_{ph}$, $I_0$, $n$, $R_s$ and $R_{sh}$. Four conditions follow from the datasheet: the curve passes through (0, $I_{sc}$), ($V_{oc}$, 0) and ($V_{mp}$, $I_{mp}$), and the power has its maximum at the MPP,

$$\left.\frac{dP}{dV}\right|_{mp} = I_{mp} + V_{mp}\left.\frac{dI}{dV}\right|_{mp} = 0$$

The fifth condition has to come from elsewhere: a measured dark I–V curve, a measured shunt resistance, or a temperature coefficient. Without one, a common choice is to fix $R_{sh}$ and solve the other four.

### 3.2.3 Worked example 3.1: the I–V curve of the EOSAT-1 cell

**Inputs.** EOSAT-1's configuration fixes only a cell efficiency of 0.295 (`eps.yaml`). This volume names the cell as the AZUR Space 3G30-Advanced triple junction [EXTENSION EXT-S3-01], whose AM0 parameters at 28 °C are listed in the NASA SoA report: $V_{oc}$ = 2.700 V, $V_{mp}$ = 2.411 V, $J_{sc}$ = 17.2 mA/cm², $J_{mp}$ = 16.71 mA/cm², efficiency 29.5 %, $P_{mp}$ = 403 W/m² [SoA2026]. The cell area is taken as 30.18 cm² [EXTENSION EXT-S3-02, an assumption pending a datasheet]. Shunt resistance is assumed to be 10⁵ Ω cm², 3.31 kΩ for this cell; the sensitivity to this choice is shown below.

*[Source: SoA2026, Table 3-1.]*

**Method.** Currents: $I_{sc}$ = 17.2 × 30.18/1000 = 0.5191 A and $I_{mp}$ = 0.5043 A. With $R_{sh}$ fixed, the Voc and Isc conditions give $I_{ph}$ and $I_0$ for any trial ($n$, $R_s$); the MPP-point condition then fixes $n$ for each $R_s$; and the zero-slope condition fixes $R_s$. The script nests two one-dimensional root searches, which converge more reliably than solving the four equations simultaneously.

**Result.** Table 3.1.

**Table 3.1** — Single-diode parameters of the EOSAT-1 cell at AM0, 28 °C, BOL ($R_{sh}$ assumed 3.31 kΩ). From `analysis/ch03_cell.py`.

| Quantity | Value |
|---|---|
| $I_{ph}$ | 0.5191 A |
| $I_0$ | 8.26 × 10⁻¹⁹ A |
| $n$ (whole stack) | 2.539 (0.846 per junction) |
| $R_s$ | 0.102 Ω (3.07 Ω cm²) |
| $R_{sh}$ (assumed) | 3313 Ω |
| $P_{mp}$ | 1.216 W per cell |
| Fill factor | 0.868 |
| Maximum residual of the four conditions | 4 × 10⁻¹⁶ |

The fitted curve passes through the datasheet points to rounding: $V_{oc}$ 2.700 V, $I_{sc}$ 0.5191 A, $V_{mp}$ 2.411 V, $I_{mp}$ 0.5043 A. Evaluating $nV_t\ln[(I_{ph} - V_{oc}/R_{sh})/I_0 + 1]$ with the fitted values returns 2.700 V, the open-circuit relation of §3.1.2 with the shunt current included.

**Sanity checks.** The areal maximum power is $V_{mp}J_{mp}$ = 2.411 × 16.71 × 10 = 402.9 W/m², against 403 W/m² in the SoA table. Divided by 1361 W/m², it gives an efficiency of 29.6 %; divided by the SoA's own 29.5 %, it gives the reference irradiance of the datasheet, 1366.1 W/m² (Chapter 2, §2.1.2). The configuration's 0.295 × 1361 = 401.5 W/m² is 0.37 % below the datasheet power, on the safe side.

The fit deserves a second look at its ideality factor. Three ideal junctions in series would have n = 3. The fit gives 2.54, less than one per junction, which no single physical junction can have. Table 3.2 shows that the result moves with the assumed shunt resistance, and that even with an effectively infinite shunt the fit returns 2.68.

**Table 3.2** — Effect of the assumed shunt resistance on the fitted ideality factor and series resistance of the EOSAT-1 cell.

| $R_{sh}$ assumed | $n$ (stack) | $n$ per junction | $R_s$ (Ω) |
|---|---|---|---|
| 331 Ω (10⁴ Ω cm²) | 1.321 | 0.44 | 0.286 |
| 500 Ω | 1.771 | 0.59 | 0.214 |
| 3313 Ω (10⁵ Ω cm², used here) | 2.539 | 0.85 | 0.102 |
| 3.3 MΩ (10⁸ Ω cm²) | 2.677 | 0.89 | 0.083 |

The reason is that the datasheet curve is "squarer" than an ideal three-junction diode: its current at the MPP is 97.1 % of $I_{sc}$ where an ideal n = 3 diode would give about 96.9 %, and its MPP voltage is 89.3 % of $V_{oc}$ against 90.0 %. The lumped model can only reproduce that shape by lowering n and adding series resistance. In practice, the fitted parameters of a lumped model are curve-shape parameters. They reproduce the curve near the datasheet points well, and they can be used to interpolate, but they are not physical properties of any junction. Low assumed shunt resistances make this worse, because the shunt current at the MPP must then be made up by an even sharper diode knee. The converter model of Chapter 9 assumes a 500 Ω shunt, which drives n to 0.59 per junction; its I–V curve near the MPP is unaffected, but anything that depends on the diode parameters themselves (temperature translation through $I_0$, behaviour at low irradiance) would inherit the unphysical value, so Chapter 9 uses that model only near the MPP. Chapter 5 uses the same 1 × 10⁵ Ω cm² as this chapter. Where the junctions must be represented separately, for example to study spectral mismatch or a radiation-damaged middle cell, the remedy is a model with one diode per junction, or a two-diode model per junction, fitted to sub-cell data.

### 3.2.4 Fill factor and efficiency

The fill factor measures how square the I–V curve is:

$$FF = \frac{V_{mp}I_{mp}}{V_{oc}I_{sc}}$$

For the 3G30-Advanced, FF = (2.411 × 16.71)/(2.700 × 17.2) = 0.868. The efficiency is then

$$\eta = \frac{FF\, V_{oc}\, J_{sc}}{S}$$

with $S$ the reference irradiance. Fill factors of space triple-junction cells cluster between about 0.83 and 0.87; Figure 3.2 computes them for every cell in the SoA table from its four published parameters.

![Figure 3.2](figures/out/fig_s3_03_2_cells.png)

**Figure 3.2** — Fill factor against BOL efficiency for the cells listed in NASA SoA2026 Table 3-1, computed from their tabulated $V_{oc}$, $V_{mp}$, $J_{sc}$ and $J_{mp}$. The EOSAT-1 cell (3G30-Adv) has the highest fill factor of the set, 0.868. The silicon cell sits at 16.8 % and 0.797. TASC is omitted.

*[Source: SoA2026, Table 3-1; fill factors computed in `analysis/ch03_cell.py`.]*

Dividing each cell's $V_{mp}J_{mp}$ by its listed efficiency gives the reference irradiance behind the listing. For most cells it comes out between 1346 and 1368 W/m²; for two entries (Z4J, about 1301 W/m², and TASC, whose current density is listed per cell rather than per unit area) the numbers do not fit together, and for two others (3G28C and ITJ) the listed $P_{mp}$ of more than 1350 W/m² is evidently an irradiance entered in the power column. A designer copying values into a budget would want to know which number is wrong before using any of them.

### 3.2.5 Sensitivity to the resistances, and reverse bias

The fitted model answers design questions directly. With the parameters of Table 3.1:

- a 10 % drop in shunt resistance lowers $P_{mp}$ by 0.016 %;
- a tenfold drop, to 331 Ω, lowers it by 1.30 %;
- doubling the series resistance, as a cracked busbar or a poor interconnect weld might, lowers it by 2.13 %.

The cell is far more sensitive to series resistance than to shunt resistance at full sunlight, and interconnect resistance is accordingly a lot-acceptance parameter. At low irradiance the balance shifts towards the shunt.

A cell driven into reverse bias, for example when it is shaded in a series string that is forced to carry the current of its lit neighbours, behaves differently from what the single-diode model predicts. The model gives an almost constant current of 0.521 A at −5 V; a real cell eventually breaks down, at a voltage that varies from cell to cell, and dissipates the string's power locally as a hot spot. The single-diode model has no breakdown term. Rauschenbach treats reverse characteristics and the bypass diodes that protect against them [Rauschenbach1976]; Chapter 5 applies them to EOSAT-1's strings.

---

## 3.3 Multi-junction cells

### 3.3.1 Stack and current matching

The triple-junction cell grows an InGaP top cell and a GaAs middle cell epitaxially on a germanium bottom cell, joined by tunnel junctions that let current pass from one to the next with little loss. Because the junctions are in series, the stack's current is set by the junction that generates least. The designer's task is current matching: arranging for the top and middle junctions, which limit the stack, to generate equal currents under the reference spectrum.

How large are these currents? Integrating the AM0 photon flux of Figure 2.1 over each junction's absorption band, assuming every absorbed photon is collected (quantum efficiency 1), gives an upper bound for each junction. The script does this with the spectrum scaled to 1361 W/m². Figure 3.3 shows the result.

![Figure 3.3](figures/out/fig_s3_03_3_matching.png)

**Figure 3.3** — Ideal photocurrent available to each junction of an InGaP/GaAs/Ge stack under AM0 at 1361 W/m², with quantum efficiency 1 within each band. Solid bars: a top cell thick enough to absorb all above-gap light. Hatched: the top cell thinned so that top and middle generate equal currents. Dashed line: the 3G30-Adv short-circuit current density. Data: `analysis/ch03_cell.py`.

A thick InGaP top cell would collect up to 23.8 mA/cm², leaving the GaAs middle cell only the light between 667 and 873 nm, worth 14.6 mA/cm². The stack would then be limited to 14.6 mA/cm², less than the real cell's 17.2 mA/cm². Manufacturers thin the top cell so that it absorbs only part of the blue light and passes the rest to the middle cell. If the top cell absorbs a fraction x of its band, matching requires

$$x J_{top} = (1 - x)J_{top} + J_{mid}$$

which gives x = 0.806 and a matched current of 19.2 mA/cm². The real cell's 17.2 mA/cm² is 89.7 % of this ideal, the gap being reflection, grid shading and quantum efficiency below 1. The germanium bottom cell, with 42.0 mA/cm² available, has a large current excess. It adds voltage to the stack and plays no part in limiting the current.

### 3.3.2 Spectral sensitivity

A current-matched stack has a property that a single junction lacks: its output depends on the shape of the spectrum as well as on its total. If the light below 667 nm falls by 5 % while the rest is unchanged, the top cell's current falls by 5 % and limits the stack: the cell loses 5.0 % of its current. If the blue rises by 5 %, the top cell would generate more, but the middle cell, which gains only the extra light transmitted through the thinned top, now limits; the stack gains 1.2 %. The response is asymmetric because the stack always follows the weaker junction.

For engineering this has consequences. Ground testing under a solar simulator whose spectrum differs from AM0 gives a wrong answer unless the simulator is set with reference cells of the same junction structure (§3.5.2). Darkening of the coverglass or adhesive by ultraviolet light, which removes blue first, hurts a multi-junction cell more than its effect on total transmitted power suggests (Chapter 4). And radiation damage, which degrades the middle (GaAs) junction more than the top, can shift which junction limits the stack over the mission.

### 3.3.3 Why triple-junction GaAs flies

The SoA table lists one silicon cell, at 16.8 % efficiency and 229 W/m², against triple-junction cells at 28–32 % and 380–433 W/m² [SoA2026]. On a 1U face of 0.01 m² with 80 % packing, a silicon array delivers 1.83 W and a 3G30-Advanced array 3.22 W at BOL and 28 °C. For a spacecraft whose array area is limited by its envelope, as every CubeSat's is, efficiency is the dominant figure of merit, and triple-junction cells have displaced silicon on most CubeSats that can afford them. The NASA report notes that size, mass and volume constraints may still drive the choice for very small spacecraft [SoA2026].

---

## 3.4 Temperature

### 3.4.1 Coefficients of Voc, Isc and Pmp

Raising the temperature narrows the bandgap and raises the intrinsic carrier concentration, so $I_0$ increases steeply. The open-circuit voltage falls, approximately linearly over the operating range. The short-circuit current rises slightly, because a narrower gap absorbs a little more of the spectrum. The power, dominated by the voltage, falls.

For a single ideal junction with $I_0 \propto T^{\gamma}\exp(-E_g/kT)$, differentiating the open-circuit relation gives

$$\frac{dV_{oc}}{dT} \approx \frac{V_{oc} - E_g/q - \gamma kT/q}{T}$$

and for a series stack the junction terms add:

$$\frac{dV_{oc}}{dT} \approx \frac{V_{oc} - \sum E_{g,i}/q - \gamma\, m\, kT/q}{T}$$

with m junctions. For the 3G30-Advanced at 28 °C, with the nominal bandgaps of §3.1.1 summing to 3.95 eV, γ = 3 and m = 3, this gives −4.93 mV/K. Neglecting the $T^\gamma$ prefactor gives −4.15 mV/K. Both assume ideal junctions with n = 1.

Measured coefficients for this cell are not in the open record available to this volume. The proposed extensions use −6.2 mV/K for $V_{mp}$ and +0.01 mA/cm²/K for $J_{mp}$ [EXTENSION EXT-S3-02], and the cell model of Chapter 5 adds −6.0 mV/K for $V_{oc}$ and +0.01 mA/cm²/K for $J_{sc}$ (EXT-S3-09). All are assumptions until a manufacturer's datasheet is obtained. The physical estimate is 82 % of the assumed $V_{oc}$ coefficient. A real cell with recombination in the depletion regions and non-ideal junctions is expected to have a larger magnitude than the ideal estimate, so the two are consistent in direction; Chapter 14 makes measuring the coefficients part of cell lot acceptance.

A consistency check links the coefficients to the configuration. To first order, the relative power coefficient is the sum of the relative voltage and current coefficients at the MPP:

$$\frac{1}{P_{mp}}\frac{dP_{mp}}{dT} = \frac{1}{V_{mp}}\frac{dV_{mp}}{dT} + \frac{1}{J_{mp}}\frac{dJ_{mp}}{dT} = \frac{-6.2}{2411} + \frac{0.01}{16.71} = -0.00197\ \mathrm{K^{-1}}$$

against the configuration's −0.0020 /K (`eps.yaml`, `array_losses.temp_coeff_per_c`). The assumed MPP coefficients and the configuration agree to 1.4 %.

### 3.4.2 Worked example 3.2: hot-case derating of the EOSAT-1 cell

**Inputs.** Power coefficient −0.0020 /K, reference temperature 28 °C, sunlit array temperature 65 °C (`eps.yaml`); cell MPP at 28 °C from WE3.1; MPP coefficients EXT-S3-02; $V_{oc}$ coefficient EXT-S3-09; the fitted single-diode model of Table 3.1.

**Method.** Three routes. First, the configuration's linear power factor. Second, linear translation of $V_{mp}$ and $J_{mp}$ with the EXT-S3-02 coefficients. Third, the single-diode model translated in temperature: the photocurrent rises with the current coefficient, $I_0$ is reset at each temperature so that $V_{oc}$ follows its coefficient, and $n$ and the resistances are held. The third route predicts $V_{mp}$ and $P_{mp}$, which were not imposed, and so checks the other two.

**Result.**

- The configuration's factor at 65 °C is 1 − 0.0020 × 37 = 0.926. This is the temperature factor inside K in Chapter 2.
- Linear translation gives $V_{mp}$(65 °C) = 2.411 − 0.0062 × 37 = 2.182 V and $J_{mp}$ = 17.08 mA/cm², a power ratio of 0.925.
- The translated diode model, with $dV_{oc}/dT$ = −6.0 mV/K, gives $V_{oc}$ = 2.478 V, $V_{mp}$ = 2.175 V and $P_{mp}$ = 1.113 W at 65 °C, a power ratio of 0.916 and an effective power coefficient of −0.00228 /K. With the ideal estimate of −4.93 mV/K instead, the model gives −0.00183 /K.

Figure 3.4 shows the I–V and P–V curves at 28 °C, 65 °C and −60 °C, the temperature assumed for the wing at eclipse exit [EXTENSION EXT-S3-07].

![Figure 3.4](figures/out/fig_s3_03_4_iv_temp.png)

**Figure 3.4** — I–V (left) and P–V (right) curves of the EOSAT-1 cell from the fitted single-diode model at 28 °C, 65 °C and −60 °C, with $V_{oc}$ translated at −6.0 mV/K (EXT-S3-09) and $J_{sc}$ at +0.01 mA/cm²/K. MPP marked. Data: `analysis/ch03_cell.py`.

**Sanity check.** The configuration's −0.0020 /K lies between the model's two predictions (−0.00183 and −0.00228 /K), and the model's $V_{mp}$ coefficient with the −6.0 mV/K $V_{oc}$ slope, −6.38 mV/K, is within 3 % of the −6.2 mV/K assumed in EXT-S3-02. The three routes give power factors at 65 °C of 0.926, 0.925 and 0.916: a spread of 1 %, which bounds the uncertainty this part of the loss stack carries until measured coefficients replace the assumptions.

At −60 °C the same model gives $V_{oc}$ = 3.228 V, $V_{mp}$ = 2.985 V and $P_{mp}$ = 1.445 W per cell, 19 % more power than at 28 °C. The cold cell's open-circuit voltage sets the highest voltage a string can present to its converter. Eighteen cells in series, the string length proposed in EXT-S3-03, would reach 58.1 V open circuit at eclipse exit, against 39.3 V at the MPP in the 65 °C steady state. Chapter 5 sizes the strings and Chapter 9 the converter input rating with these numbers.

The power coefficient answers a simple question too: at what temperature does the cell lose 10 % of its 28 °C power? With −0.0020 /K, at 78 °C.

### 3.4.3 Cell operating temperature

The cell temperature is set by the thermal balance of the panel: absorbed sunlight minus the electrical power extracted, balanced by infrared emission from front and back and by conduction into the structure. A deployed wing radiates from both faces and runs cooler than a body panel, which radiates mainly from its front and couples to the spacecraft's interior. Because the electrical power leaves the panel as electricity, a panel at its MPP runs a few degrees cooler than the same panel open-circuited.

EOSAT-1's configuration uses a constant sunlit array temperature of 65 °C for every face until the array is coupled to the thermal network (`eps.yaml`, `array_temp_sunlit_c`). The thermal model already has nodes for the wing panels (`tcs.yaml`). Volume S2, *Spacecraft Thermal Control*, owns the panel thermal design; the temperatures that matter to the EPS are the hot sunlit steady state, which sets the minimum voltage and the power, and the cold eclipse-exit transient, which sets the maximum voltage.

### 3.4.4 Low-temperature effects

The cold end brings its own complications. One is the voltage spike at eclipse exit: for the first minutes after the Sun returns, the cold array delivers more voltage and more power than in steady state, which the MPPT and the battery charge control must absorb (Chapter 9). Another applies to arrays far from the Sun, where irradiance is low and temperature very low together; cells then show anomalies in their I–V curves that the simple coefficients do not predict. EOSAT-1 at 1 AU is not exposed to the second effect.

---

## 3.5 Cell qualification and measurement

### 3.5.1 ECSS-E-ST-20-08

ECSS-E-ST-20-08C Rev.2 sets the requirements for photovoltaic assemblies and their components: bare cells, coverglasses, solar cell assemblies (cell, interconnects and coverglass, with a bypass diode where fitted) and the assembled photovoltaic array [ECSS-E-ST-20-08]. It covers qualification and lot acceptance, including electrical performance measurements of the cell under a calibrated AM0 source, temperature coefficient measurements, and the electron and proton irradiation tests that ECSS-E-ST-20 calls for when predicting end-of-life performance (§5.5.3) [ECSS-E-ST-20]. GSFC-STD-1000 rule 2.24 states the corresponding NASA practice: solar arrays are qualified, and their performance is verified by calibrated I–V testing [GSFC-STD-1000I].

*[Source: SOURCES.md entries for ECSS-E-ST-20-08, ECSS-E-ST-20 and GSFC-STD-1000I.]*

### 3.5.2 Calibration to AM0

A solar simulator on the ground does not reproduce AM0 exactly; its spectrum and its intensity are set using reference cells whose short-circuit current under true AM0 is known. NASA Glenn's high-altitude aircraft calibration programme measured reference cells above most of the atmosphere and corrected the residual to AM0 [Scheiman2002, Myers2018]. For a multi-junction cell, each junction needs its own reference (an isotype cell), because §3.3.2 showed that the stack follows whichever junction is weakest under the simulator's spectrum. A simulator set with a single silicon reference can mis-state a triple-junction panel's output by an amount of the order computed in §3.3.2, with no fault in the panel at all. Chapter 15 describes how EOSAT-1's panels are tested.

### 3.5.3 What to read on a datasheet

A space cell datasheet should be read for the following, and a designer should note which are present.

1. **Reference conditions.** Spectrum (AM0, and which version), irradiance, temperature. Without them an efficiency cannot be converted to watts.
2. **The four I–V points** at BOL: $V_{oc}$, $I_{sc}$ (or $J_{sc}$), $V_{mp}$, $I_{mp}$, and the cell area including or excluding busbars.
3. **Temperature coefficients** of all four, with the temperature range over which they hold.
4. **Remaining factors** after stated 1 MeV electron fluences, for all four parameters (Chapter 4).
5. **Statistical basis.** Whether the figures are averages, minima or typical values, and the lot-to-lot spread. Budgets should use minimum or average-minus-margin values.
6. **Reverse-bias behaviour** and whether an integral bypass diode is fitted. The EnduroSat wing chosen for EOSAT-1 states that its cells have internal bypass diodes [ES-6Uarray].
7. **Qualification standard** to which the cell was qualified.

For EOSAT-1 the open record available to this volume supplies items 1 (by inference, §3.2.3) and 2, from the SoA table; items 3 to 7 are assumptions or extensions until the manufacturer's datasheet is obtained, which is listed as an open item in SOURCES.md §E.

---

## Summary

**Table 3.3** — Chapter 3 in brief.

| Topic | Key points |
|---|---|
| Physics | Photons above $E_g$ create one pair each; excess energy is heat; the junction field separates pairs; $V_{oc} = (nkT/q)\ln(I_{ph}/I_0 + 1)$ |
| Single-diode model | Five parameters, four datasheet conditions plus an assumed $R_{sh}$; Newton and Lambert-W solutions agree to 2.5 × 10⁻¹⁵ A |
| EOSAT-1 cell (WE3.1) | 3G30-Adv: 1.216 W per 30.18 cm² cell, FF 0.868, 402.9 W/m²; datasheet reference irradiance 1366.1 W/m² |
| Lumped parameters | Fitted n = 2.54 (0.85 per junction) and $R_s$ = 0.102 Ω are curve-shape parameters; lower assumed $R_{sh}$ makes n less physical (0.59 per junction at 500 Ω) |
| Sensitivity | $R_s$ × 2: −2.13 % $P_{mp}$; $R_{sh}$ ÷ 10: −1.30 % |
| Current matching | Ideal AM0 currents 23.8 / 14.6 / 42.0 mA/cm² (top/middle/Ge); thinned top matches at 19.2 mA/cm²; real Jsc 17.2 mA/cm²; −5 % blue costs 5.0 %, +5 % gains 1.2 % |
| Temperature (WE3.2) | Config factor 0.926 at 65 °C; linear coefficients 0.925; diode model 0.916; ideal $dV_{oc}/dT$ −4.93 mV/K vs assumed −6.0 mV/K; −60 °C: $V_{oc}$ 3.228 V, 18-cell string 58.1 V |
| Qualification | ECSS-E-ST-20-08 lot acceptance and irradiation; AM0 calibration with isotype reference cells; read a datasheet for conditions, statistics and coefficients |

---

## Problems

1. **Open-circuit voltage from the diode equation.** Using the fitted parameters of Table 3.1, compute $V_{oc}$ from $nV_t\ln(I_{ph}/I_0 + 1)$ and from the version that includes the shunt current. Explain why the difference is so small for this cell, and estimate how much $V_{oc}$ falls at half irradiance.

2. **Shunt resistance.** By how much does the EOSAT-1 cell's $P_{mp}$ change if its shunt resistance falls by 10 %, and by a factor of 10? Why would the answer be larger at low irradiance?

3. **Series resistance.** A cracked busbar doubles the cell's series resistance. Compute the change in $P_{mp}$ and say whether a lot-acceptance test at the MPP would detect it if the acceptance tolerance is ±1 %.

4. **Spectral mismatch.** A solar simulator's spectrum has 5 % less irradiance below 667 nm than AM0, with the rest correct. By how much does it under-state a current-matched triple-junction cell's current? What if it has 5 % more?

5. **Fill factors.** From the SoA table values, compute the fill factor of the 3G30-Advanced, XTJ-Prime and ZTJ cells. Which has the squarest curve, and what does that suggest about its series resistance?

6. **Hot cell.** At what cell temperature does the EOSAT-1 cell lose 10 % of its 28 °C maximum power with the configuration's coefficient? What would the factor in K become if the array ran at 75 °C?

7. **Silicon or triple junction for a 1U face.** A 1U face of 0.01 m² is covered with cells at 80 % packing. Compute the BOL power at 28 °C with the SoA's silicon cell and with the 3G30-Advanced. What other factors would you weigh before choosing?

### Answers

1. 2.7001 V (ideal form) and 2.700 V (with shunt); the shunt current at Voc, 2.7/3313 = 0.8 mA, is 0.16 % of $I_{ph}$, so its logarithmic effect is tiny. At half irradiance $V_{oc}$ falls by $nV_t \ln 2$ = 2.539 × 0.02595 × 0.693 = 0.046 V.
2. −0.016 % and −1.30 %. At low irradiance the photocurrent is smaller while the shunt current at a given voltage is not, so the shunt takes a larger share.
3. −2.13 %: outside ±1 %, so detected if the test measures power at the MPP at a stable, calibrated irradiance.
4. Under-states by 5.0 % (top junction limits); over-states by 1.2 % with 5 % more blue (middle junction limits).
5. 0.868, 0.846, 0.838; the 3G30-Advanced is squarest, suggesting the lowest series-resistance losses of the three (other factors, such as junction quality, also affect FF).
6. 78 °C; at 75 °C the factor would be 1 − 0.0020 × 47 = 0.906.
7. 1.83 W (silicon) and 3.22 W (3G30-Advanced). Also weigh cost, radiation degradation, temperature coefficient, mass and availability.

---

## References

- [Rauschenbach1976] Rauschenbach, H. S., *Solar Cell Array Design Handbook, Vol. 1*, JPL SP 43-38, 1976.
- [SoA2026] Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, 2026, §3.2.1 and Table 3-1.
- [ECSS-E-ST-20-08] ECSS, *Photovoltaic assemblies and components*, ECSS-E-ST-20-08C Rev.2, 2023.
- [ECSS-E-ST-20] ECSS, *Electrical and electronic*, ECSS-E-ST-20C Rev.2, 2022, §5.5.
- [GSFC-STD-1000I] NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev. I, 2025, rule 2.24.
- [Scheiman2002] Scheiman, D. et al., *A Summary of the 2000–2001 NASA Glenn Lear Jet AM0 Solar Cell Calibration Program*, NASA GRC, 2002.
- [Myers2018] Myers, M. G. & Snyder, D., *Calculation Method for Predicting AM0 Isc from High Altitude Aircraft Flight Data*, NASA GRC, 2018.
- [Anspaugh1996] Anspaugh, B. E., *GaAs Solar Cell Radiation Handbook*, JPL Publication 96-9, 1996 (AM0 spectrum, Table 3-1).
- [pvlib] pvlib python contributors, *pvlib python* documentation, v0.16.1.
- [ES-6Uarray] EnduroSat, *6U CubeSat Deployable Solar Array*, product page.
- [ASTM-E490-NREL] NREL, *2000 ASTM Standard Extraterrestrial Spectrum Reference E-490-00* (data page).

Full entries, URLs and verification dates are in the volume's SOURCES.md.
