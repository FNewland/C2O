# Prose rewrite change log: 09_power_and_thermal.md

Agent P1b, 2026-11-29. 51 changes, in document order. Each BEFORE/AFTER gives the full sentence(s) affected.

### 9.1.1 Solar cell physics
- BEFORE: The temperature coefficient for triple-junction GaAs is approximately −0.19 %/°C relative — meaning a cell rated at 29.5 % at 28 °C drops to approximately 28.5 % at 80 °C.
- AFTER: The temperature coefficient for triple-junction GaAs is approximately −0.19 %/°C relative, so a cell rated at 29.5 % at 28 °C drops to approximately 28.5 % at 80 °C.

### 9.1.1 Solar cell physics
- BEFORE: Smaller contributions come from ultraviolet darkening of the cover-glass adhesive, slow pitting of the cover glass by micrometeoroids, surface contamination and — in GEO and polar orbits, where differential charging is worst — electrostatic arcs that can permanently damage interconnects.
- AFTER: Smaller contributions come from ultraviolet darkening of the cover-glass adhesive, slow pitting of the cover glass by micrometeoroids, surface contamination and, in GEO and polar orbits where differential charging is worst, electrostatic arcs that can permanently damage interconnects.

### 9.2 Solar array sizing
- BEFORE: (triple-junction GaAs efficiency at AM0, 28 °C — STC rating)
- AFTER: (triple-junction GaAs efficiency at AM0 and 28 °C, the STC rating)

### 9.2 Solar array sizing
- BEFORE: (cell packing factor — fraction of panel area covered by cells; gaps for interconnects, edge clearance and harness routing)
- AFTER: (cell packing factor: the fraction of panel area covered by cells, after gaps for interconnects, edge clearance and harness routing)

### 9.2 Solar array sizing
- BEFORE: while the load is a stack of always-on bus power, heater power, and the short imaging and downlink peaks — some of which fall in eclipse and must be drawn from the battery.
- AFTER: while the load is a stack of always-on bus power, heater power, and the short imaging and downlink peaks, some of which fall in eclipse and must be drawn from the battery.

### 9.2 Solar array sizing
- BEFORE: **Step 2 — EOL array power:**
- AFTER: **Step 2: EOL array power**

### 9.2 Solar array sizing
- BEFORE: **Step 3 — BOL power, 3-year degradation and temperature:**
- AFTER: **Step 3: BOL power, 3-year degradation and temperature**

### 9.2 Solar array sizing
- BEFORE: **Step 4 — Array area:**
- AFTER: **Step 4: Array area**

### 9.2 Solar array sizing
- BEFORE: This is approximately 27 cm × 27 cm — slightly more than a single commercial 3U deployable wing provides (up to ~0.06 m² each), so the design needs two wings.
- AFTER: This is approximately 27 cm × 27 cm, slightly more than a single commercial 3U deployable wing provides (up to ~0.06 m² each), so the design needs two wings.

### 9.2 Solar array sizing
- BEFORE: **Step 5 — Array mass (deployable, rigid):**
- AFTER: **Step 5: Array mass (deployable, rigid)**

### 9.2 Solar array sizing
- BEFORE: The 21 W BOL calculated here is consistent — SuperDove's few watts of extra power allow imaging and X-band downlink to overlap.
- AFTER: The 21 W BOL calculated here is consistent with that figure; SuperDove's few watts of extra power allow imaging and X-band downlink to overlap.

### 9.2 Solar array sizing
- BEFORE: The downlink mode (11.2 W) exceeds its 10 W allocation but stays below the imaging peak, so the array is unaffected: the open item is the allocation, not the array.
- AFTER: The downlink mode (11.2 W) exceeds its 10 W allocation but stays below the imaging peak, so the array is unaffected and the open item is the downlink allocation.

### 9.3.1 Li-ion cell chemistry and physics
- BEFORE: | Niche (when cycle life is paramount) |
- AFTER: | Niche (when cycle life dominates the choice) |

### 9.3.1 Li-ion cell chemistry and physics
- BEFORE: For LEO at 30 % DoD, this gives approximately 5–8 % capacity loss per year — consistent with flight data from ISS battery replacements and CubeSat fleet telemetry.
- AFTER: For LEO at 30 % DoD, this gives approximately 5–8 % capacity loss per year, consistent with flight data from ISS battery replacements and CubeSat fleet telemetry.

### 9.3.2 Sizing equations
- BEFORE: Laboratory cycling at 25 °C is harsher per cycle than a temperature-controlled LEO battery but gentler than a cold or hot one, so treat the values as a first-cut screen, not a qualification.
- AFTER: Laboratory cycling at 25 °C is harsher per cycle than a temperature-controlled LEO battery but gentler than a cold or hot one, so the values serve only as a first-cut screen.

### 9.3.2 Sizing equations
- BEFORE: **Step 1 — Required battery energy:**
- AFTER: **Step 1: Required battery energy**

### 9.3.2 Sizing equations
- BEFORE: **Step 2 — Apply the Phase A system margin (20 %, Table 8.4):**
- AFTER: **Step 2: Apply the Phase A system margin (20 %, Table 8.4)**

### 9.3.2 Sizing equations
- BEFORE: Step 3 shows that cycle life, not energy, sizes this battery.
- AFTER: Step 3 shows that cycle life sizes this battery.

### 9.3.2 Sizing equations
- BEFORE: **Step 3 — Verify cycle life:**
- AFTER: **Step 3: Verify cycle life**

### 9.3.2 Sizing equations
- BEFORE: **Step 4 — Battery mass:**
- AFTER: **Step 4: Battery mass**

### 9.3.2 Sizing equations
- BEFORE: **Step 5 — Battery volume:**
- AFTER: **Step 5: Battery volume**

### 9.3.2 Sizing equations
- BEFORE: **Comparison with Planet SuperDove:** a battery of roughly 20 Wh in a 2S2P configuration (4 cells) — an estimate, since Planet does not publish its battery design — would be consistent with this sizing.
- AFTER: **Comparison with Planet SuperDove:** Planet does not publish its battery design; an estimated battery of roughly 20 Wh in a 2S2P configuration (4 cells) would be consistent with this sizing.

### 9.3.2 Sizing equations
- BEFORE: Once the cell produces heat faster than it can shed it, its temperature keeps rising by itself — to 600 °C or more — and the flammable electrolyte can vent or burn.
- AFTER: Once the cell produces heat faster than it can shed it, its temperature keeps rising by itself, to 600 °C or more, and the flammable electrolyte can vent or burn.

### 9.4.1 The physics of spacecraft thermal control
- BEFORE: There is no convective cooling. A component that overheats cannot be cooled by a fan. All waste heat must be conducted to a radiating surface and then radiated to space. This is the central constraint of spacecraft thermal design.
- AFTER: Without convection, a component that overheats cannot be cooled by a fan: all waste heat must be conducted to a radiating surface and then radiated to space, and this constraint shapes the whole of spacecraft thermal design.

### 9.4.3 View factors
- BEFORE: At higher altitudes $F_{\text{Earth}}$ decreases: at 800 km it is 0.79, at 35 786 km (GEO) it is only 0.023 — which is why GEO thermal design is dominated by solar flux and internal dissipation, not Earth IR and albedo.
- AFTER: At higher altitudes $F_{\text{Earth}}$ decreases: at 800 km it is 0.79, and at 35 786 km (GEO) it is only 0.023, so GEO thermal design is dominated by solar flux and internal dissipation rather than by Earth IR and albedo.

### 9.4.5 Hot case and cold case
- BEFORE: **Design philosophy:** The thermal engineer designs to keep all components within their qualified temperature range under both worst-case hot and worst-case cold conditions, with ECSS-mandated margins applied.
- AFTER: The thermal engineer designs to keep all components within their qualified temperature range under both worst-case hot and worst-case cold conditions, with ECSS-mandated margins applied.

### 9.4.6 Surface coatings — the passive thermal toolbox
- BEFORE: **Key design insight:** A surface with low $\alpha_s/\varepsilon$ (e.g., white paint: 0.2) stays cool because it reflects most solar energy but efficiently radiates thermal IR. A surface with high $\alpha_s/\varepsilon$ (e.g., gold tape: 6.0) stays warm because it absorbs solar energy but barely radiates. This is why white paint is used on radiators and gold or MLI for insulation.
- AFTER: **Choosing the ratio:** A surface with low $\alpha_s/\varepsilon$ (e.g., white paint: 0.2) stays cool because it reflects most solar energy but efficiently radiates thermal IR. A surface with high $\alpha_s/\varepsilon$ (e.g., gold tape: 6.0) stays warm because it absorbs solar energy but barely radiates. White paint is therefore used on radiators, and gold or MLI for insulation.

### 9.4.7 MLI (multi-layer insulation) — construction and physics
- BEFORE: Most CubeSats in LEO do not use MLI — they rely on the moderate thermal environment (Earth IR provides a "warm floor") and surface coatings.
- AFTER: Most CubeSats in LEO do not use MLI; they rely on the moderate thermal environment (Earth IR provides a "warm floor") and surface coatings.

### 9.4.8 Heater sizing
- BEFORE: For higher reliability, software-controlled heaters using temperature-sensor feedback and EPS switches are preferred on modern CubeSats — but this requires the OBC to be running, which may not be the case in safe mode.
- AFTER: For higher reliability, software-controlled heaters using temperature-sensor feedback and EPS switches are preferred on modern CubeSats, but they need the OBC to be running, which may not be the case in safe mode.

### 9.4.9 Heat pipes and thermal straps
- BEFORE: A sealed tube holds a small charge of working fluid (ammonia, methanol or water) and a wick lining its wall — sintered metal powder, axial grooves or a mesh screen.
- AFTER: A sealed tube holds a small charge of working fluid (ammonia, methanol or water) and a wick lining its wall, made of sintered metal powder, axial grooves or a mesh screen.

### 9.4.11 ECSS thermal margins
- BEFORE: - Internal dissipation (peak mode, 13.5 W imaging — Table 8.5):
- AFTER: - Internal dissipation (peak mode, 13.5 W imaging, Table 8.5):

### 9.4.11 ECSS thermal margins
- BEFORE: = 40.7$ W — but much of this is converted to electricity by the cells, so the net thermal input
- AFTER: = 40.7$ W, but the cells convert much of this to electricity, so the net thermal input

### 9.4.11 ECSS thermal margins
- BEFORE: **This exceeds most component limits!** However, this simplified calculation
- AFTER: **This exceeds most component limits.** However, this simplified calculation

### 9.4.11 ECSS thermal margins
- BEFORE: **Thermal engineer's response:** If the single-node calculation exceeds 60 °C, a detailed multi-node thermal model is required. The simplified calculation is a screening tool, not a design tool.
- AFTER: **Thermal engineer's response:** If the single-node calculation exceeds 60 °C, a detailed multi-node thermal model is required. The simplified calculation is only good enough for screening.

### 9.4.11 ECSS thermal margins
- BEFORE: and most COTS electronics (min −40 °C) — *if* the spacecraft had time to reach steady state.
- AFTER: and most COTS electronics (min −40 °C), *if* the spacecraft had time to reach steady state.

### 9.4.11 ECSS thermal margins
- BEFORE: So from +20 °C, the satellite cools to about +13 °C after one eclipse — well within limits
- AFTER: So from +20 °C, the satellite cools to about +13 °C after one eclipse, well within limits

### 9.4.11 ECSS thermal margins
- BEFORE: **ECSS margin check — payload detector:**
- AFTER: **ECSS margin check, payload detector:**

### 9.4.11 ECSS thermal margins
- BEFORE: **Fail — inadequate margin.**
- AFTER: **Fail: inadequate margin.**

### 9.5 Worked example: UniSat-1 power and thermal
- BEFORE: With no deployable panels, the power system is simpler, lighter and cheaper — but severely power-limited.
- AFTER: With no deployable panels, the power system is simpler, lighter and cheaper, but severely power-limited.

### 9.5 Worked example: UniSat-1 power and thermal
- BEFORE: **Step 1 — Effective illuminated area:**
- AFTER: **Step 1: Effective illuminated area**

### 9.5 Worked example: UniSat-1 power and thermal
- BEFORE: **Step 2 — Array BOL power (with temperature derating):**
- AFTER: **Step 2: Array BOL power (with temperature derating)**

### 9.5 Worked example: UniSat-1 power and thermal
- BEFORE: **Step 3 — Orbit-average power available:**
- AFTER: **Step 3: Orbit-average power available**

### 9.5 Worked example: UniSat-1 power and thermal
- BEFORE: **Step 4 — Power demand (orbit average):** From Chapter 8 §8.5:
- AFTER: **Step 4: Power demand (orbit average).** From Chapter 8 §8.5:

### 9.5 Worked example: UniSat-1 power and thermal
- BEFORE: The 1.5-face average is conservative — a Monte Carlo simulation of illumination geometry over many orbits typically yields a more optimistic 1.7–1.9 effective-face average.
- AFTER: The 1.5-face average is conservative: a Monte Carlo simulation of illumination geometry over many orbits typically yields 1.7–1.9 effective faces.

### 9.5 Worked example: UniSat-1 power and thermal
- BEFORE: \approx 19$ Wh — the smallest practical COTS option.
- AFTER: \approx 19$ Wh, the smallest practical COTS option.

### 9.5 Worked example: UniSat-1 power and thermal
- BEFORE: **Key insight:** The 19 Wh battery is massively oversized for the actual eclipse demand. This is common in 1U missions — the minimum COTS battery available provides far more capacity than needed. The excess capacity provides excellent margin and enables recovery from anomalies (multiple missed sunlit periods).
- AFTER: The 19 Wh battery holds about 30 times the energy one eclipse needs. This is common in 1U missions, where the smallest COTS battery available provides far more capacity than needed. The excess capacity gives ample margin and allows recovery from anomalies (multiple missed sunlit periods).

### 9.5 Worked example: UniSat-1 power and thermal
- BEFORE: **This looks alarming** — but the eclipse is only 36 minutes, and the thermal mass prevents the satellite from reaching steady state.
- AFTER: **This looks alarming**, but the eclipse is only 36 minutes, and the thermal mass prevents the satellite from reaching steady state.

### 9.5 Worked example: UniSat-1 power and thermal
- BEFORE: The linear estimate is conservative — as the satellite cools, the radiated power drops as $T^4$, so the actual cooling slows.
- AFTER: The linear estimate is conservative: as the satellite cools, the radiated power drops as $T^4$, so the actual cooling slows.

### 9.6.2 CAPSTONE thermal design
- BEFORE: The thermal design problem differs from LEO in kind rather than degree:
- AFTER: Its thermal design problem has little in common with that of LEO:

### 9.6.2 CAPSTONE thermal design
- BEFORE: - MLI and heaters, rather than coatings alone, are therefore the baseline — the opposite of most LEO CubeSats (§9.4.7)
- AFTER: - MLI and heaters, rather than coatings alone, are therefore the baseline, the opposite of most LEO CubeSats (§9.4.7)

### 9.6.2 CAPSTONE thermal design
- BEFORE: The published mission descriptions do not give CAPSTONE's heater powers or temperature limits; treat the points above as design considerations, not mission data.
- AFTER: The published mission descriptions do not give CAPSTONE's heater powers or temperature limits, so the points above are design considerations drawn from the orbit rather than mission data.
