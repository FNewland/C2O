# Chapter 6 — Lithium-ion cells

> **Recommended background.** *Concurrent Spacecraft Design* (D1) §9.3 (battery sizing and the cycle-life fit to the Sandia dataset), Chapter 1 of this book (the battery's place in the EPS) and Chapter 2 (eclipse duration). Standards and guidelines: NASA/TM-2009-215751 [McKissock2009]; Aerospace Report TR-RS-2021-00017 [Ang2021]; ECSS-E-HB-20-02A, the ECSS Li-ion battery testing handbook [ECSS-E-HB-20-02].

Every small spacecraft launched in the last fifteen years has carried lithium-ion cells, and most of them carry commercial 18650 cells, the 18 mm by 65 mm cylinder made by the hundred million for laptops, tools and cars [SoA2026]. The battery engineer's job begins with the cell: what voltage it gives at each state of charge, how that voltage sags under load and recovers afterwards, how much heat it makes, how its capacity and resistance change with time and with use, and how far any of that can be predicted from a datasheet and a few open measurements. Chapter 7 then builds the cells into a battery and sizes it.

The chapter uses two kinds of data and keeps them apart. EOSAT-1's own cell is the GomSpace NanoPower 3500 mAh 18650 [GS-cell], built into the BPX 8S-1P pack the configuration names [GS-BPX]; its datasheet gives capacities, voltage limits and an upper bound on impedance, but no voltage curves. NASA's Prognostics Center of Excellence published full voltage and impedance records of a different set of commercial 18650 cells, rated 2 Ah and cycled to failure in 2008 [PCoE-battery]. The worked examples fit a model to the open measurements, try to transfer it to the EOSAT-1 cell, and show where the transfer works and where it fails.

## Learning objectives

By the end of this chapter you will be able to:

1. Explain how a Li-ion cell stores energy, name the cathode chemistries used in space, and describe the relation between open-circuit voltage (OCV) and state of charge (SoC).
2. Build and parameterise an equivalent-circuit model (a series resistance plus one or more RC pairs) and predict a cell's voltage under a load profile.
3. Explain capacity fade and resistance growth from calendar and cycle ageing, and their dependence on depth of discharge (DoD), temperature, current and end-of-charge voltage.
4. Estimate cycle life from open test data and judge how far laboratory data transfer to a battery in orbit.

---

## 6.1 How a Li-ion cell works

### 6.1.1 Electrodes, electrolyte and separator

A Li-ion cell stores energy as lithium held in two host materials at different chemical potentials (Figure 6.1). The negative electrode is usually graphite, coated on copper foil, into whose layers lithium inserts up to the composition LiC₆. The positive electrode is a lithium metal oxide or phosphate coated on aluminium foil. Between them a porous polymer separator, soaked in a liquid electrolyte of a lithium salt (typically LiPF₆) in organic carbonates, lets lithium ions pass and blocks electrons. On discharge, lithium leaves the graphite as ions that cross the electrolyte and insert into the cathode, while the electrons travel through the external circuit and do work; on charge both flows reverse. The cell voltage is the difference in the lithium potential of the two electrodes, which depends on how full each one is.

![Figure 6.1](figures/out/fig_s3_06_1_cell.png)

**Figure 6.1** — Schematic cross-section of a Li-ion cell during discharge (not to scale). Lithium ions cross the separator through the electrolyte while electrons flow through the external load; the solid–electrolyte interphase (SEI) on the graphite and lithium plating are the ageing mechanisms of §6.4 and §6.3.3.

*[Source: schematic drawn for this book; cell safety features from GS-cell]*

The first charge of a new cell reduces some electrolyte on the graphite surface and forms the **solid–electrolyte interphase** (SEI), a thin film that conducts lithium ions but not electrons. A stable SEI is what lets graphite work at a potential where the electrolyte would otherwise decompose. It also keeps growing slowly for the whole life of the cell, consuming lithium that can no longer be cycled, which is the main mechanism of calendar ageing (§6.4.1).

### 6.1.2 Chemistries for space

The cathode sets most of the cell's character. The families that appear on spacecraft are these.

- **NMC** (lithium nickel manganese cobalt oxide) and **NCA** (lithium nickel cobalt aluminium oxide) are the high-energy layered oxides of modern 18650 cells, with a nominal voltage of 3.6–3.7 V and an upper charge voltage of 4.2 V. Most CubeSat batteries use them.
- **LCO** (lithium cobalt oxide), the original commercial chemistry, has a similar voltage and lower cycle life at high charge voltages; it appears in older cells.
- **LFP** (lithium iron phosphate) has a lower nominal voltage, 3.2–3.3 V, a very flat OCV curve, a lower specific energy and a much longer cycle life and higher thermal stability. Preger et al. compared the three commercial families under identical test conditions, and D1 §9.3.1 tabulates their voltages, energy densities and cycle lives [Preger2020; D1].

NASA's state-of-the-art survey describes commercial 18650 cells as the CubeSat standard, with specific energies of 150–270 Wh/kg at the cell level and an average voltage of 3.6 V [SoA2026].

### 6.1.3 Form factors

Cylindrical 18650 and larger 21700 cells are wound spirals in steel cans; each has a current-interrupt device (CID) that opens on over-pressure and a vent in the cap. The EOSAT-1 cell has both [GS-cell]. Pouch and prismatic cells give better packing but swell and need mechanical restraint in vacuum. The 18650's advantages for a small spacecraft are the large manufacturing base, which allows lot screening of thousands of cells, and the can, which tolerates vacuum without restraint and contains the cell's contents up to the venting pressure. The disadvantage is that every cell is a separate thermal-runaway source, so a pack needs spacing or barriers between cells (Chapter 7, §7.4.4).

---

## 6.2 Electrical behaviour

### 6.2.1 Open-circuit voltage and hysteresis

At rest, after enough time for internal gradients to relax, the terminal voltage of a cell is its **open-circuit voltage**, a function of SoC fixed by the electrode materials. For NMC on graphite, OCV rises from about 3.0 V near empty to 4.2 V at full charge, with a steep drop below about 10 % SoC and a gentle slope elsewhere. LFP has a much flatter curve, about 3.3 V over most of its range, which makes voltage a poor gauge of its state of charge. A small difference between the OCV measured after charge and after discharge, called **hysteresis**, is largest in LFP and in silicon-containing anodes; for NMC it is a few millivolts and is usually neglected.

The OCV curve matters to the power system in three places: it converts the protection ladder's voltage thresholds into states of charge (Chapter 11), it gives the energy content of the battery as the integral of OCV over charge, and it sets the bus voltage of a battery-clamped bus (Chapter 8). The EOSAT-1 simulator represents it by a straight line from 24.0 V at 0 % to 33.6 V at 100 % for the 8-cell pack (eps.yaml `soc_0_v`, `soc_100_v`), whose mid-point is the datasheet's 28.8 V nominal; Worked example 6.2 tests that simplification.

### 6.2.2 Internal resistance and polarisation

When current flows, the terminal voltage departs from the OCV. Part of the departure appears at once: the ohmic drop of electrolyte, separator, current collectors and tabs, plus the charge-transfer resistance at the electrode surfaces, which settles in milliseconds to a second. A slower part builds up over tens to hundreds of seconds as concentration gradients develop in the electrolyte and in the electrode particles (diffusion polarisation). When the current stops, the same parts relax in the same order. A datasheet's "impedance at 1 kHz" measures only the fastest, ohmic part; the voltage sag over an eclipse depends on all of them.

### 6.2.3 Equivalent-circuit models

An equivalent-circuit model (ECM) represents the cell as an OCV source in series with a resistance $R_0$ and one or more parallel RC pairs. With one RC pair, the terminal voltage under a discharge current $I$ (positive on discharge) is

$$V(t) = V_{oc}(SoC) - I R_0 - V_1$$

$$\frac{dV_1}{dt} = \frac{I}{C_1} - \frac{V_1}{R_1 C_1}$$

and the state of charge follows by coulomb counting,

$$\frac{d\,SoC}{dt} = -\frac{I}{3600\,Q}$$

with $Q$ the capacity in ampere-hours. After a current step from rest to $I$, the RC voltage rises as $V_1 = I R_1 (1 - e^{-t/\tau})$ with $\tau = R_1 C_1$; after a step back to zero it decays as $V_1(0)\,e^{-t/\tau}$. The model has three parameters beyond the OCV curve, each with a direct physical meaning, and it is the standard tool for EPS analysis because it predicts bus voltage, battery heat and the voltage seen by the protection ladder with a few lines of code. More RC pairs fit wider time ranges. Physics-based models such as the single-particle and Doyle–Fuller–Newman models implemented in PyBaMM [PyBaMM] predict the internal states that drive ageing and plating, at much higher cost.

### 6.2.4 Capacity, energy and rate

A cell's **capacity** is the charge it delivers between full charge and a cut-off voltage at a specified current and temperature. It depends on the cut-off and the rate: the EOSAT-1 cell delivers 3500 mAh to 2.5 V and 3100 mAh to 2.95 V at the datasheet's discharge current [GS-cell]. The energy is the integral of terminal voltage over charge, close to capacity times the mean voltage, 3.5 Ah × 3.6 V = 12.6 Wh per cell and 100.8 Wh for the eight cells in series of the BPX pack, which the configuration rounds to 100 Wh (eps.yaml `capacity_wh`; EXT-S3-04). The 0.8 Wh matters in one place: the 6U CubeSat specification sets a 100 Wh figure for stored chemical energy, and Chapter 7 raises the difference as finding S3-DR-30. Currents are expressed as a **C-rate**, the current divided by the capacity in ampere-hours: 1C on the EOSAT-1 cell is 3.5 A. EOSAT-1's nominal eclipse current is 0.795 A (22.9 W at 28.8 V), 0.23C, a gentle rate at which resistance losses are small.

The GomSpace datasheet recommends operating the BPX between 23.6 V and 32.0 V, which gives 87 Wh of usable energy, and keeping each cell between 2.95 V and 4.0 V rather than the absolute limits of 2.5–4.2 V [GS-BPX; GS-cell]. The lower recommended end-of-charge voltage trades about a fifth of the capacity for a longer life (§6.4.2).

---

## 6.3 Thermal behaviour

### 6.3.1 Heat generation

A cell's heat comes from three terms: the resistive loss $I^2 R$ in all the polarisation resistances, the entropic (reversible) heat $I T\,\partial V_{oc}/\partial T$, which changes sign between charge and discharge and is small at low rates, and side reactions, which are negligible in a healthy cell. For a power system analysis the first term dominates. EOSAT-1's thermal model takes battery heat as $I^2 R$ plus the coulombic inefficiency of charge, $(1 - \eta_c)$ times the charging power, with $R$ = 0.05 Ω and $\eta_c$ = 0.94 from the EPS configuration (tcs.yaml `battery_heat`). §6.5 shows that the resistance the configuration uses is low against the datasheet; the heat at the nominal eclipse current ranges from 0.03 W with 0.05 Ω to 0.52 W with a pack resistance of 0.82 Ω, small against the battery heater's 8 W either way.

### 6.3.2 Operating windows

The datasheet windows for the EOSAT-1 pack are 0–45 °C for charge and −20 to 60 °C for discharge [GS-BPX]. The upper limits protect against accelerated ageing and, at the extreme, the exothermic decomposition reactions that lead to thermal runaway. The charge window's lower limit protects against lithium plating. EOSAT-1's operations limits follow the charge window: the mission control system turns the battery temperature red below 0 °C and above 45 °C, and the on-board logic inhibits charging above 45 °C (manual 01_eps.md §5). The battery is held in its window by a thermostat heater, which Chapter 7 sizes.

### 6.3.3 Low-temperature charging and lithium plating

Graphite accepts lithium by intercalation, which slows as temperature falls. At low temperature and high charge current, lithium ions arrive at the graphite surface faster than they can enter it, and the anode potential falls below that of lithium metal. Metallic lithium then deposits on the surface. Plated lithium is partly lost to further SEI growth, which costs capacity, and it can grow into dendrites that pierce the separator and short the cell. Plating is the reason every Li-ion datasheet forbids charging below about 0 °C and many reduce the allowed current between 0 and 10–15 °C [McKissock2009; Ang2021]. In orbit the risk arises after a cold soak, for instance after a long load shed with the heater off, when the arrays come back into sunlight and the charge controller pushes full current into a cold battery. The charge controller must therefore read the battery temperature before it charges, and the heater must bring the cells into the window first. Chapter 9 treats the controller.

---

## 6.4 Ageing

### 6.4.1 SEI growth and calendar fade

A cell loses capacity even when it is not used. SEI growth consumes cyclable lithium at a rate that rises with temperature, roughly doubling for every 10–15 K, and with state of charge, because a fully charged graphite electrode sits at the lowest potential and drives the electrolyte reduction hardest. Calendar fade is usually modelled as proportional to the square root of time, the signature of a growth rate limited by diffusion through the existing film. The practical consequences for a spacecraft are to store cells cool and part-charged before launch (Chapter 7, §7.6) and to avoid holding the battery at 100 % SoC for long periods in orbit, which is exactly what a battery-clamped bus with a large array surplus tends to do.

### 6.4.2 Cycle fade

Each charge and discharge cycle expands and contracts the electrode particles, cracking them and exposing fresh surface on which new SEI grows, and it can dissolve transition metals from the cathode. Cycle fade depends mainly on four variables.

1. **Depth of discharge.** Damage per cycle rises faster than linearly with DoD, so many shallow cycles cost less than a few deep ones delivering the same total charge. A LEO battery survives about 16 700 cycles in three years only because each of its 15 daily cycles is shallow.
2. **Temperature.** Cycling hot accelerates SEI growth; cycling cold, especially charging cold, risks plating. A narrow window around 10–25 °C is kindest.
3. **Rate.** Higher currents bring more heating and larger concentration gradients.
4. **End-of-charge voltage.** Charging to 4.2 V instead of 4.0 V raises the cathode's state of delithiation and the anode's reactivity; the GomSpace recommendation of 4.0 V per cell (32.0 V for the pack) is a life-extension choice [GS-cell; GS-BPX].

### 6.4.3 Models and their limits

The simplest life model, and the one D1 uses for screening, is a power law in DoD fitted to measured cycles-to-end-of-life:

$$N = A\,\mathrm{DoD}^{-k}$$

where $N$ is the number of cycles to 80 % of the initial capacity. Fitting Preger et al.'s open dataset of commercial 18650 cells at 25 °C, 0.5C charge and 1C discharge, D1 obtained $A$ = 618 and $k$ = 1.88 for NMC, $A$ = 278 and $k$ = 2.08 for NCA, and $A$ = 6555 and $k$ = 1.11 for LFP (D1 §9.3.2) [Preger2020]. Its measured points for NMC are 430 cycles at 100 % DoD, 2750 at 60 % and 10 750 at 20 %.

The power law has known limits, and a battery engineer should state them alongside any number it produces.

- **Scatter.** Three points determine the NMC fit. The fit predicts 1.44 times the measured life at 100 % DoD, 0.59 times at 60 % and 1.18 times at 20 % (`analysis/ch06_cycle_life.py`), so any single prediction is uncertain by a factor of order 1.7.
- **Window position.** The dataset's partial-DoD tests cycle between fixed SoC windows (20–80 % and 40–60 %), centred on mid-charge. A spacecraft battery cycling between, say, 87 % and 100 % sits at high SoC, which ages faster per cycle than the same DoD at mid-charge.
- **Extrapolation.** EOSAT-1's 13 % DoD lies below the shallowest measured point. A power law extrapolated beyond its data gives a screening value only.
- **Conditions.** The tests ran at 25 °C and at rates a LEO battery rarely sees. Real qualification relies on cycling the actual flight cells under a mission-representative profile [Ang2021].

Combined models add a calendar term in the square root of time to a cycle term and accumulate damage with Miner's rule over a counted cycle spectrum (rainflow counting of an irregular profile). Physics-based ageing models in PyBaMM go further, at the cost of parameters that few small-spacecraft teams can measure [PyBaMM].

### 6.4.4 Open datasets

Open sources let a student check models against measurements. NASA's PCoE battery dataset gives charge, discharge and impedance records of 18650 cells cycled at room and other temperatures to a 30 % capacity fade [PCoE-battery]. Sandia's dataset, published with Preger et al. and hosted on batteryarchive.org, covers NMC, NCA and LFP cells at three temperatures, several DoD windows and several rates [Preger2020]. The GomSpace cell datasheet states the lot and acceptance tests behind its cells and a lifetime projection based on 5500 cycles per year in LEO, which can be compared with EOSAT-1's 5566 cycles per year (NUMBERS H5.4) [GS-cell].

---

## 6.5 The EOSAT-1 cell

### 6.5.1 A cell model from open data

**Worked example 6.1: equivalent-circuit parameters from open measurements, and their transfer to the EOSAT-1 cell.**

*Inputs.* NASA PCoE cell B0005: first discharge at 2.0126 A from full charge to 2.7 V at 24 °C ambient, 18–20 s sampling, and the first impedance record (electrolyte resistance $R_e$ and charge-transfer resistance $R_{ct}$) [PCoE-battery]. EOSAT-1 cell: 3500 mAh to 2.5 V and 3100 mAh to 2.95 V at the datasheet's 1.5 A discharge, 3.6 V nominal, 4.2 V maximum, impedance below 40 mΩ at 1 kHz [GS-cell].

*Method.* The script `analysis/ch06_cell_fit.py` reads the dataset (downloaded from the PCoE repository; the path is a command-line option) and performs four steps.

1. *Relaxation after cut-off.* When the discharge stops at 2.7 V, the voltage recovers over several minutes. A least-squares fit of $V(t) = V_\infty - V_1 e^{-t/\tau}$ to the rest period gives the slow time constant and, extrapolated to the instant of cut-off, the instantaneous and slow resistances at the end of discharge.
2. *Start of discharge.* The step from rest to 2 A at full charge is compared with the impedance record: the model drops by $I(R_e + R_{ct})$ within the first sample and then follows the OCV slope, which is the only parameter fitted.
3. *Pseudo-OCV curve.* Adding $I(R_e + R_{ct})$ back to the measured discharge curve and counting charge gives an approximate OCV against SoC.
4. *Transfer.* The B0005 pseudo-OCV curve, shifted to end at 4.20 V, is combined with two estimates of the EOSAT-1 cell's DC resistance (the 40 mΩ 1 kHz bound, and 40 mΩ scaled by B0005's ratio $(R_e + R_{ct})/R_e$), and the capacity to 2.95 V is predicted at 1.5 A.

*Results.* The cell delivered 1.857 Ah to 2.7 V. The relaxation is fitted with a time constant of 85.8 s, an instantaneous resistance of 0.162 Ω and a slow resistance of 0.167 Ω at the end of discharge, with an r.m.s. residual of 5.4 mV (Figure 6.2, right). At full charge, the impedance record gives $R_e$ = 0.0447 Ω and $R_{ct}$ = 0.0695 Ω, a total of 0.114 Ω; the measured voltage step over the first 18.9 s sample corresponds to 0.107 Ω, within 6 % of the impedance value, and the model with only the OCV slope fitted follows the first ten samples with an r.m.s. error of 8.7 mV (Figure 6.2, left). A slow RC resistance cannot be resolved at full charge with this sampling: fitted freely, it comes out slightly negative, so it is set to zero there. The resistances at the end of discharge are about three times those at full charge, the usual behaviour of a cell near empty.

![Figure 6.2](figures/out/fig_s3_06_2_ecm.png)

**Figure 6.2** — Measured voltage of NASA PCoE cell B0005 against the equivalent circuit. Left: the start of a 2 A discharge from full charge, with the step $I(R_e + R_{ct})$ from the impedance record and a fitted OCV slope. Right: relaxation after the discharge cut-off at 2.7 V, with the fitted series resistance and RC pair.

*[Source: data PCoE-battery (cell B0005, cycle 1); fit analysis/ch06_cell_fit.py]*

*Check by a second route.* The OCV slope fitted to the start of discharge, −5.48 × 10⁻⁴ V/s, can be compared with the slope of the pseudo-OCV curve between 90 % and 100 % SoC multiplied by the discharge rate, −4.71 × 10⁻⁴ V/s. The two agree to 16 %, which is reasonable for a slope estimated from ten samples. The model is therefore self-consistent on its own cell.

*Result of the transfer.* The transfer to the EOSAT-1 cell fails the datasheet check. With the B0005 curve, 99.3 % (40 mΩ) or 98.7 % (102 mΩ) of the capacity lies above 2.95 V at 1.5 A, against the datasheet's 88.6 % (3100 of 3500 mAh). The mean OCV of the borrowed curve is 3.78 V, against the EOSAT-1 cell's nominal 3.6 V. The B0005 cell has a steep knee near empty and little capacity below it; the EOSAT-1 cell, a high-capacity 3500 mAh design, keeps more than a tenth of its charge between 2.95 V and 2.5 V. An OCV curve is a property of the electrode materials, and a curve measured on one cell type should not be used to predict the low-voltage behaviour of another. Worked example 6.2 therefore builds the EOSAT-1 curve from the cell's own datasheet.

For the resistance, the transfer gives a range rather than a value. The pack DC resistance lies between 0.32 Ω (eight cells at the 1 kHz bound, which measures only the ohmic part; EXT-S3-05) and 0.82 Ω (the B0005 ratio of total to ohmic resistance applied to the bound). Both are well above the configuration's 0.05 Ω (finding S3-DR-02). At the nominal eclipse current of 0.795 A the voltage sag is 0.04 V with the configuration value, 0.25 V with 0.32 Ω and 0.65 V with 0.82 Ω, and the battery heat is 0.03, 0.20 and 0.52 W. The book uses 0.32 Ω (EXT-S3-05) for sag and heat, with 0.82 Ω as the sensitivity case; neither moves the end-of-eclipse bus voltage below the 28.4 V under-voltage flag (Worked example 6.2). A measured DC resistance at 10 s and 20 °C on flight cells (Chapter 14) would replace both.

*[Source: analysis/out/ch06_cell_fit.log]*

### 6.5.2 The simulator's linear OCV

**Worked example 6.2: how wrong is a straight-line OCV?**

*Inputs.* Simulator pack OCV: 24.0 V at 0 %, 33.6 V at 100 %, linear (eps.yaml). EOSAT-1 cell datasheet facts at 1.5 A: 2.5 V at the end of 3500 mAh, 2.95 V after 3100 mAh, nominal 3.6 V, maximum 4.2 V [GS-cell]. Cell DC resistance 40 mΩ (EXT-S3-05). Protection levels: under-voltage flag 28.4 V, EPS safe 27.7 V, AOCS safe 26.1 V, cascade 25.9 V (simulation.yaml `eps.bus_protection`).

*Method.* A three-parameter OCV curve,

$$V_{oc}(s) = 4.2 - a\,(1 - s) - b\left[e^{-s/\sigma} - e^{-1/\sigma}\right]$$

is chosen for its shape (a linear slope plus an exponential knee near empty) `[ASSUMPTION: functional form]`. Its three parameters are solved from three datasheet facts: the mean OCV over 0–100 % equals 3.6 V; the loaded voltage $V_{oc}(0) - 1.5 \times 0.040$ equals 2.5 V; and the loaded voltage at $s$ = 400/3500 equals 2.95 V (`analysis/ch06_ocv_compare.py`). The linear model's SoC error is the SoC it infers from the true pack OCV minus the true SoC.

*Results.* The solution is $a$ = 1.013 V, $b$ = 0.628 V and $\sigma$ = 0.150, with residuals below 10⁻¹⁵ V and a monotonic curve. The pack OCV of this "datasheet-anchored" curve is 20.48 V at 0 % and 33.6 V at 100 %, with a mean of exactly 28.8 V. Between 20 % and 100 % SoC, the linear model reads the state of charge at most 6.0 points high (at a true SoC of 46.7 %) and at most 1.3 points low (at 20 %). Below 20 % the two models part company, because the real cell has charge left below the 24.0 V the linear model calls empty.

Table 6.1 converts the protection ladder into SoC on the three curves of Figure 6.3.

**Table 6.1** — EOSAT-1's bus-protection levels as states of charge on three OCV models of the 8S pack.

| Level | Voltage (V) | Linear (simulator) | Datasheet-anchored | PCoE B0005 shape |
|---|---|---|---|---|
| Under-voltage flag, load shed begins | 28.4 | 45.8 % | 40.1 % | 9.2 % |
| EPS safe mode | 27.7 | 38.5 % | 33.7 % | 6.0 % |
| AOCS safe | 26.1 | 21.9 % | 21.9 % | 2.6 % |
| Cascade | 25.9 | 19.8 % | 20.6 % | 2.4 % |

*[Source: analysis/ch06_ocv_compare.py; levels simulation.yaml eps.bus_protection]*

![Figure 6.3](figures/out/fig_s3_06_3_ocv.png)

**Figure 6.3** — Pack OCV against SoC for EOSAT-1's 8S battery: the simulator's linear model, the curve anchored on the GomSpace cell datasheet, and the NASA PCoE B0005 pseudo-OCV curve scaled to eight cells, with the first three protection levels.

*[Source: analysis/ch06_ocv_compare.py, analysis/ch06_cell_fit.py]*

*Interpretation.* On the datasheet-anchored curve, the under-voltage flag arrives at 40.1 % SoC instead of 45.8 %, so the ladder leaves about 6 points less reserve below the flag than the simulator suggests; the lower rungs agree within one point. The PCoE shape would place the whole ladder in the last 10 % of charge, a warning against using a borrowed curve to set protection levels. For nominal operations the difference is small: an eclipse starting at 90 % SoC and removing 13.34 % ends at 31.68 V on the anchored curve and 31.36 V on the linear one, both more than 3 V above the flag. A sag of 0.25 V (0.32 Ω) or 0.65 V (0.82 Ω) leaves both above it.

*Check against a datasheet fact not used in the fit.* The GomSpace datasheet gives 87 Wh between 23.6 V and 32.0 V, that is between 2.95 V and 4.0 V per cell [GS-BPX]. The anchored curve reaches 4.0 V at 80.5 % SoC and holds 69.4 Wh between that point and the 2.95 V point at 1.5 A (71.0 Wh if the bottom of the window is taken as an open-circuit 2.95 V). The check fails by about a fifth. An energy balance shows what the datasheet figure implies: of the 100.8 Wh nameplate, the anchored curve puts 9.0 Wh below the window, so 87 Wh in the window leaves under 5 Wh above 4.0 V, and the cell would have to reach 4.0 V only at about 96 % SoC (`analysis/ch06_ocv_compare.py`, with a mean of 4.1 V per cell assumed above 4.0 V). For an NMC cell that is a steep top; either the datasheet's window energy and its 3500 mAh are measured under different conditions, or the real curve is flatter in the middle and steeper at the top than the three-parameter form allows.

The upper third of the anchored curve is therefore the least certain part, and a fourth parameter cannot be solved for with this functional form while keeping the other three facts. The mid-range, where the protection ladder sits, is constrained by the mean voltage and both capacity points and is less affected, but a measured OCV curve of the flight cells at C/20 (Chapter 14) is needed before the ladder is set in SoC terms. The inconsistency is added to finding S3-DR-03 (Appendix E). For nominal energy budgets the book keeps the configuration's 100 Wh, as O1 does, and uses 87 Wh as the sensitivity case.

### 6.5.3 Cycle life

**Worked example 6.3: does the EOSAT-1 battery last three years?**

*Inputs.* Eclipse energy 13.34 Wh at the longest eclipse with the full nominal load (NUMBERS H5.1); nameplate DoD 13.34 % (H5.2); 15.24 orbits per day, so 5566 cycles per year and 16 699 for the three-year design life (H5.4; eps.yaml `design_life_years`); D1's fits to Preger et al. (§6.4.3).

*Method.* Evaluate the power law at the operating DoD and compare with the requirement; then repeat for four variations of the DoD: the GomSpace 87 Wh recommended window, 20 % capacity fade at end of life `[ASSUMPTION: the conventional 80 % end-of-life capacity]`, both together, and an eclipse load without the transmitter (18.9 W fixed loads, 11.0 Wh, NUMBERS note N3). The script is `analysis/ch06_cycle_life.py`.

*Results.* At 13.34 % DoD the NMC fit gives 27 285 cycles, 1.63 times the requirement, in agreement with NUMBERS H5.5. NCA cells would give 18 364 (ratio 1.10) and LFP cells 61 346 (ratio 3.67). The variations, all on the NMC fit, are in Table 6.2.

**Table 6.2** — EOSAT-1 cycle-life screen: NMC fit $N = 618\,\mathrm{DoD}^{-1.88}$ against 16 699 cycles for three years.

| Case | DoD | Predicted cycles | Ratio to 3-year requirement |
|---|---|---|---|
| Nameplate 100 Wh | 13.34 % | 27 285 | 1.63 |
| Recommended window 87 Wh | 15.33 % | 21 000 | 1.26 |
| Nameplate, 20 % fade at EOL | 16.67 % | 17 936 | 1.07 |
| Window and 20 % fade | 19.16 % | 13 805 | 0.83 |
| Eclipse load without TX (11.0 Wh), nameplate | 11.00 % | 39 190 | 2.35 |

*[Source: analysis/ch06_cycle_life.py; fit D1 §9.3.2 to Preger2020]*

![Figure 6.4](figures/out/fig_s3_06_4_cycle_life.png)

**Figure 6.4** — Cycles to 80 % capacity against DoD for commercial 18650 cells: measured NMC points from Preger et al. (2020), the power-law fits for NMC, NCA and LFP, the NASA PCoE B0005 point at 100 % DoD, the 3- and 5-year LEO requirements, and EOSAT-1's operating point.

*[Source: Preger2020 via D1 §9.3.2; PCoE-battery; analysis/ch06_cycle_life.py]*

*Check by a second route.* The PCoE cell B0005, cycled at 100 % DoD and 2 A at room temperature, fell below 80 % of its first capacity after 101 cycles and ended at 71 % after 168 (`analysis/ch06_cell_fit.py`). The NMC fit predicts 618 cycles at 100 % DoD, and the measured Preger point is 430. The PCoE cell, an older design cycled at 1C to 2.7 V, lasted 0.16 times the fit's prediction, which illustrates the cell-to-cell and design-to-design spread that a power law hides.

*Interpretation and design-review note.* The screen passes for the nameplate case, with a ratio of 1.63, and becomes marginal or fails once capacity fade and the recommended window are both included (0.83). The result does not prove that the battery will fail. The fit's partial-DoD data are centred on mid-charge, and a spacecraft that charges to the recommended 4.0 V per cell instead of 4.2 V ages more slowly than the fit's 0–100 % basis assumes. The 20 % fade is the conventional definition of end of life, and no fade prediction stands behind it. It does show that the EOSAT-1 battery has no large life margin once realistic effects are combined, and that the battery cannot be resized downward. Chapter 7 uses this case as the governing one for battery energy (finding S3-DR-17), and Chapter 15 sets out the in-orbit capacity trending that would detect faster fade early.

---

## Summary

**Table 6.3** — Chapter 6 in brief.

| Topic | Main points |
|---|---|
| Cell | Graphite anode, layered-oxide or phosphate cathode, liquid electrolyte; SEI enables and ages the cell |
| Chemistries | NMC/NCA 3.6–3.7 V, 4.2 V maximum, highest energy; LFP 3.2–3.3 V, flat OCV, longest life |
| OCV | Sets energy, bus voltage and the SoC meaning of protection levels; the simulator's linear 24.0–33.6 V model over-reads SoC by up to 6 points between 20 % and 100 % |
| ECM | $R_0$ plus RC pairs; PCoE B0005: $R_e + R_{ct}$ = 0.114 Ω at full charge, 0.162 + 0.167 Ω with τ = 86 s near empty |
| EOSAT-1 resistance | Pack DC resistance 0.32–0.82 Ω against 0.05 Ω in the configuration; sag 0.25–0.65 V at the nominal eclipse current |
| Transfer | A borrowed OCV curve failed the datasheet check (98.7–99.3 % against 88.6 % above 2.95 V); build each cell's curve from its own data |
| Thermal | $I^2R$ dominates at low rate; charge 0–45 °C, discharge −20 to 60 °C; no charging below 0 °C (plating) |
| Life | NMC fit: 27 285 cycles at 13.34 % DoD (1.63 × the 3-year need); 0.83 with the 87 Wh window and 20 % fade; scatter factor about 1.7 |

---

## Problems

1. **Energy from the curve.** Using the datasheet-anchored OCV of Worked example 6.2, compute the energy of one EOSAT-1 cell between 100 % and 0 % SoC at rest, and between the SoC at 4.0 V and 0 %. *Answer:* 3.5 Ah × 3.6 V = 12.6 Wh; 9.80 Wh between 80.5 % and 0 % (mean OCV over that range 3.48 V).

2. **R₀ from a pulse.** A cell at rest at 3.95 V drops to 3.83 V within 1 ms of a 1.5 A discharge step and to 3.79 V after 60 s. Find $R_0$, and $R_1$ assuming the RC pair has a 30 s time constant. *Answer:* $R_0$ = 0.12/1.5 = 80 mΩ; $R_1$ = 0.04/(1.5 × (1 − e⁻²)) = 30.8 mΩ.

3. **Heat at 1C.** Find the heat generated by one EOSAT-1 cell discharging at 1C with the two DC resistances of Worked example 6.1, and the pack total. *Answer:* 3.5² × 0.040 = 0.49 W and 3.5² × 0.102 = 1.25 W per cell; 3.9 W and 10.0 W for eight cells.

4. **Charge limit at 0 °C.** A charge controller allows 0.5C between 10 °C and 45 °C and 0.1C between 0 °C and 10 °C. EOSAT-1 exits a cold soak with the battery at 3 °C and 30 % SoC. How long does it take to reach 50 % SoC if the heater does not bring the battery above 10 °C? *Answer:* 0.1C = 0.35 A; 20 % of 3.5 Ah = 0.70 Ah; 2.0 h, about 1.3 orbits of sunlight.

5. **Calendar against cycle fade.** A cell loses capacity by calendar fade as $\Delta C/C = \alpha \sqrt{t}$ with α = 0.02 per √year `[given]`. Compare the calendar fade after three years with the 20 % end-of-life fade, and say what share of the end-of-life budget remains for cycling. *Answer:* 0.02 × √3 = 3.5 %; 16.5 points remain.

6. **DoD for a five-year mission.** Using the NMC fit, find the largest DoD that gives a five-year life on EOSAT-1's orbit, and the battery energy that implies for the 13.34 Wh eclipse. *Answer:* 27 832 cycles → DoD 13.2 %; 101 Wh nameplate, before any fade allowance.

7. **4.0 V or 4.2 V.** With the anchored curve, the cell reaches 4.0 V at 80.5 % SoC. If EOSAT-1 charges to 32.0 V instead of 33.6 V, what DoD does its 13.34 Wh eclipse become, measured against the energy then stored above empty, and what does the NMC fit predict? *Answer:* stored energy 78.4 Wh, DoD 17.0 %; 17 250 cycles on the 0–100 % fit (ratio 1.03), an estimate the fit's basis makes pessimistic because the battery no longer sits at 4.2 V.

8. **LFP for EOSAT-1.** An LFP pack of the same 28.8 V nominal uses 3.2 V cells. How many in series, and what cycle life does the LFP fit give at 13.34 % DoD? If LFP cells of the 18650 size hold 1.5 Ah, how many parallel strings are needed for 100 Wh, and how many cells in total? *Answer:* 9 in series; 61 346 cycles; 100/(9 × 3.2 × 1.5) = 2.3, so 3 parallel strings and 27 cells (130 Wh), against 8 cells for the NMC pack.

---

## References

- [McKissock2009] McKissock, B., Loyselle, P. & Vogel, E., *Guidelines on Lithium-ion Battery Use in Space Applications*, NASA/TM-2009-215751, NASA, May 2009. https://ntrs.nasa.gov/citations/20090023862
- [Ang2021] Ang, V. J. & Zimmerman, A. H., *Lithium-ion Battery Standard for Spacecraft Applications*, Aerospace Report TR-RS-2021-00017, The Aerospace Corporation, 28 February 2021. https://aerospace.org/sites/default/files/2025-04/TR-RS-2021-00017%20-%20Lithium-ion%20Battery%20Standard%20for%20Spacecraft%20Applications.pdf
- [ECSS-E-HB-20-02] ECSS, *Space engineering — Li-ion battery testing handbook*, ECSS-E-HB-20-02A, 1 October 2015. https://ecss.nl/
- [Preger2020] Preger, Y., Barkholtz, H. M., Fresquez, A., Campbell, D. L., Juba, B. W., Romàn-Kustas, J., Ferreira, S. R. & Chalamala, B., "Degradation of Commercial Lithium-Ion Cells as a Function of Chemistry and Cycling Conditions", *J. Electrochem. Soc.* 167, 120532, 2020. doi:10.1149/1945-7111/abae37
- [PCoE-battery] Saha, B. & Goebel, K., "Battery Data Set", NASA Prognostics Data Repository, NASA Ames Research Center, 2007. https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/
- [PyBaMM] Sulzer, V., Marquis, S. G., Timms, R., Robinson, M. & Chapman, S. J., "Python Battery Mathematical Modelling (PyBaMM)", *J. Open Research Software* 9(1), 2021. doi:10.5334/jors.309
- [GS-cell] GomSpace A/S, *NanoPower Battery 3500 mAh Datasheet*, DS 1076871, rev. 1.0.0, 16 January 2026. https://gomspace.com/wp-content/uploads/2026/01/gs-ds-nanopower-battery-3500m-Ah-DS-1076871-1-1.0-1.pdf
- [GS-BPX] GomSpace A/S, *NanoPower BPX 100 Wh Datasheet*, DS 1076870, rev. 1.1.0, 21 April 2026. https://gomspace.com/wp-content/uploads/2025/09/gs-ds-nanopower-BPX-100-Wh-1076870-1.1.0.pdf
- [SoA2026] Yost, B. D., Kempa, B. C., Burkhard, C. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, NASA Ames Research Center, 2026, Ch. 3. https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf
- [D1] Newland, F., *Concurrent Spacecraft Design*, open space book series D1, CC BY 4.0, §9.3.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/eps.yaml`, `tcs.yaml`, `simulation.yaml`, `manual/01_eps.md`.
