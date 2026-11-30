# Part II — Subsystem Design

# Chapter 9 — Electrical Power and Thermal Control

> **Recommended background.** SMAD4 §21.2 (power) and §22.2 (thermal); ECSS-E-ST-20C Rev.2 §5 (electrical power); ECSS-E-ST-31C (thermal control); Patel, *Spacecraft Power Systems*, Ch. 3–4; Gilmore, *Spacecraft Thermal Control Handbook*, Vol. 1, Ch. 1–4. This chapter uses the orbit of Chapter 7 (period, eclipse fraction) and the mode-based power budget of Chapter 8 §8.4.3; the sizing equations are derived from first principles in Part V (§V.10–§V.12).

## Learning objectives

By the end of this chapter, you will be able to:

1. Size a solar array from mission power demand, eclipse profile, and degradation
2. Size a battery from eclipse energy demand, depth of discharge, and cycle-life requirements
3. Compute orbit-average power using duty-cycle analysis
4. Explain EPS architecture (DET vs PPT, MPPT, bus regulation) and articulate the physics of each
5. Perform first-order thermal balance analysis (hot case and cold case) with full radiative derivation
6. Select thermal control methods and apply ECSS thermal margins
7. Explain MLI construction, heat-pipe operation, and heater sizing
8. Check a power and thermal design for closure in every operational mode

---

## 9.1 Electrical power system architecture

*[Source: NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.1 and §3.6 (pp. 28 and 50); Rojas, Takashi & Cho (2020) for the DET and PPT topologies; ECSS-E-ST-20C Rev.2. Further reading: SMAD4, §21.2; Patel, Ch. 3.]*

Everything else on the spacecraft runs on what the EPS delivers. Its job is to produce electrical energy from sunlight, store enough of it to carry the loads through each eclipse, and condition and switch it so that every unit receives the voltage it expects in every mode. There is no external supply to fall back on and no technician to replace a part: the array, the battery and the power electronics have to work as a closed, self-managing system from separation to end of mission. Figure 9.1 shows the reference architecture used in this chapter.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 272" style="max-width:540px; font-family: Montserrat, sans-serif;">
  <rect x="6" y="96" width="120" height="64" rx="4" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
  <text x="66.0" y="116" text-anchor="middle" font-size="13" fill="#92400e" font-weight="bold">Solar array</text>
  <text x="66.0" y="132" text-anchor="middle" font-size="12" fill="#92400e">GaAs, η 29.5 %</text>
  <text x="66.0" y="148" text-anchor="middle" font-size="12" fill="#92400e">at 1361 W/m²</text>
  <line x1="126" y1="128" x2="140" y2="128" stroke="#64748b" stroke-width="2"/>
  <path d="M138,123 L148,128 L138,133 Z" fill="#64748b"/>
  <rect x="148" y="96" width="96" height="64" rx="4" fill="#e0e7ff" stroke="#4f46e5" stroke-width="2"/>
  <text x="196.0" y="124" text-anchor="middle" font-size="13" fill="#3730a3" font-weight="bold">MPPT</text>
  <text x="196.0" y="140" text-anchor="middle" font-size="12" fill="#3730a3">regulator</text>
  <line x1="244" y1="128" x2="364" y2="128" stroke="#dc2626" stroke-width="3"/>
  <text x="306" y="102" text-anchor="middle" font-size="12" font-weight="bold" fill="#dc2626">regulated bus</text>
  <text x="306" y="118" text-anchor="middle" font-size="12" fill="#dc2626">3.3 V, 5 V, batt.</text>
  <line x1="298" y1="130" x2="298" y2="200" stroke="#16a34a" stroke-width="2"/>
  <text x="290" y="176" text-anchor="end" font-size="12" fill="#15803d">charge /</text>
  <text x="290" y="191" text-anchor="end" font-size="12" fill="#15803d">discharge</text>
  <rect x="240" y="200" width="116" height="56" rx="4" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
  <text x="298.0" y="224" text-anchor="middle" font-size="13" fill="#166534" font-weight="bold">Battery</text>
  <text x="298.0" y="240" text-anchor="middle" font-size="12" fill="#166534">Li-ion, DoD 30 %</text>
  <line x1="364" y1="57" x2="364" y2="233" stroke="#64748b" stroke-width="1.5"/>
  <text x="534" y="17" text-anchor="end" font-size="12" font-weight="bold" fill="#475569">switched load lines</text>
  <text x="534" y="32" text-anchor="end" font-size="12" fill="#475569">(SW = switchable)</text>
  <line x1="364" y1="57" x2="374" y2="57" stroke="#64748b" stroke-width="1.5"/>
  <rect x="374" y="40" width="160" height="34" rx="4" fill="#dbeafe" stroke="#2563eb"/>
  <text x="454" y="62" text-anchor="middle" font-size="12" fill="#1e40af">Payload (SW)</text>
  <line x1="364" y1="101" x2="374" y2="101" stroke="#64748b" stroke-width="1.5"/>
  <rect x="374" y="84" width="160" height="34" rx="4" fill="#dbeafe" stroke="#2563eb"/>
  <text x="454" y="106" text-anchor="middle" font-size="12" fill="#1e40af">AOCS (SW)</text>
  <line x1="364" y1="145" x2="374" y2="145" stroke="#64748b" stroke-width="1.5"/>
  <rect x="374" y="128" width="160" height="34" rx="4" fill="#dbeafe" stroke="#2563eb"/>
  <text x="454" y="150" text-anchor="middle" font-size="12" fill="#1e40af">Comms TX (SW)</text>
  <line x1="364" y1="189" x2="374" y2="189" stroke="#64748b" stroke-width="1.5"/>
  <rect x="374" y="172" width="160" height="34" rx="4" fill="#dbeafe" stroke="#2563eb"/>
  <text x="454" y="194" text-anchor="middle" font-size="12" fill="#1e40af">OBC (always on)</text>
  <line x1="364" y1="233" x2="374" y2="233" stroke="#64748b" stroke-width="1.5"/>
  <rect x="374" y="216" width="160" height="34" rx="4" fill="#dbeafe" stroke="#2563eb"/>
  <text x="454" y="238" text-anchor="middle" font-size="12" fill="#1e40af">Heaters (thermostat)</text>
</svg>

**Figure 9.1** — Reference CubeSat EPS: solar array, maximum-power-point tracker, regulated bus, battery, and switched load lines.

### 9.1.1 Solar cell physics

A photovoltaic cell converts photon energy into electrical energy via the photovoltaic effect. When a photon with energy $E = h\nu \geq E_g$ (where $E_g$ is the semiconductor bandgap) strikes the cell, it promotes an electron from the valence band to the conduction band, creating an electron–hole pair. The built-in electric field at the p–n junction sweeps carriers to opposite terminals, producing a voltage ($V_{oc}$) and current ($I_{sc}$).

**Single-junction vs multi-junction cells:**

A single-junction cell (e.g., silicon, $E_g = 1.12$ eV) can only absorb photons with $E \geq E_g$. Photons with $E < E_g$ pass through unabsorbed; photons with $E \gg E_g$ lose excess energy as heat (thermalisation loss). The theoretical maximum efficiency for a single-junction cell under AM0 (space) illumination is approximately 31 % (Shockley–Queisser limit).

Multi-junction (MJ) cells stack two or three p–n junctions of different semiconductor materials, each tuned to absorb a different portion of the solar spectrum:

| Cell technology | Structure | Bandgaps (eV) | AM0 efficiency | Temp. coefficient | Flight heritage |
|----------------|-----------|---------------|----------------|------------------|-----------------|
| **Monocrystalline Si** | Single junction | 1.12 | 16–18 % | −0.45 %/°C | Extensive (ISS, many LEO) |
| **GaAs single-junction** | Single junction | 1.42 | 22–24 % | −0.21 %/°C | Moderate |
| **InGaP/GaAs dual-junction** | 2-junction | 1.86 / 1.42 | 26–28 % | −0.20 %/°C | Moderate |
| **InGaP/GaAs/Ge triple-junction** | 3-junction (lattice-matched) | 1.86 / 1.42 / 0.67 | 28–30 % | −0.19 %/°C | Extensive (> 90 % of modern S/C) |
| **InGaP/GaAs/InGaAs IMM** | 3-junction (inverted metamorphic) | 1.86 / 1.42 / 1.0 | 32–33 % | −0.18 %/°C | Growing |

*[Source: vendor space-cell datasheets; NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.2.1 and Table 3-1 (pp. 30–31: multi-junction III–V cells, about 30 % nominal and up to 34 %, against about 20 % for single-junction silicon); Green et al., "Solar Cell Efficiency Tables (version 62)," 2023, for laboratory record efficiencies (mostly terrestrial AM1.5). Vendor products named in this chapter are representative examples, not endorsements.]*

**Why triple-junction GaAs dominates space:** The AM0 solar spectrum (above the atmosphere) is richer in UV and blue photons than the AM1.5 terrestrial spectrum. Triple-junction cells capture this energy across three bandgaps. The top cell (InGaP, $E_g = 1.86$ eV) absorbs blue/UV, the middle cell (GaAs, $E_g = 1.42$ eV) absorbs visible, and the bottom cell (Ge, $E_g = 0.67$ eV) absorbs near-IR. Each junction contributes voltage in series, while current is limited by the lowest-current junction (current-matching constraint).

**Temperature effects:** In orbit, solar cells operate at 40–80 °C depending on mounting and orbit. Cell efficiency decreases with temperature due to increased intrinsic carrier concentration (which reduces $V_{oc}$). The temperature coefficient for triple-junction GaAs is approximately −0.19 %/°C relative, so a cell rated at 29.5 % at 28 °C drops to approximately 28.5 % at 80 °C. This must be included in power budget calculations:

$$\eta_{\text{cell}}(T) = \eta_{\text{ref}} \times [1 + \beta_T (T - T_{\text{ref}})]$$

where $\beta_T \approx -0.0019$ /°C for triple-junction GaAs and $T_{\text{ref}} = 28$ °C (standard test conditions). (The subscript distinguishes this coefficient from the orbit β-angle of Chapter 7.)

*[Source: NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.2.1 (p. 31: radiation, cover-glass and adhesive darkening, contamination, mechanical and electrical failures); Rauschenbach, *Solar Cell Array Design Handbook* (JPL SP 43-38), Vol. 1, 1976 (radiation, ultraviolet and micrometeoroid effects; cover glasses). The annual loss rates are indicative values for this book.]*

**Why arrays lose power.** An array's output falls over the mission for several reasons, and the designer budgets for all of them in a single degradation factor. In most orbits the largest is particle radiation: trapped protons and electrons, and protons from solar events, knock atoms out of place in the cell crystal; the defects shorten the life of the minority carriers, and the current drops. Radiation damage is usually expressed as an equivalent fluence of 1 MeV electrons. As indicative annual losses, take 2–3 % in LEO, 5–8 % in MEO, where the orbit crosses the proton belt, and 1–2 % in GEO. Smaller contributions come from ultraviolet darkening of the cover-glass adhesive, slow pitting of the cover glass by micrometeoroids, surface contamination and, in GEO and polar orbits where differential charging is worst, electrostatic arcs that can permanently damage interconnects.

A ceria-doped borosilicate cover glass, typically 100–150 µm thick, stops much of the low-energy particle flux and filters the ultraviolet. The combined degradation factor is:

$$L_d = (1 - \delta)^n$$

where $\delta = 0.025$ (2.5 %/year for triple-junction GaAs in LEO with standard cover glass) and $n$ = mission lifetime in years.

### 9.1.2 Body-mounted vs deployable solar arrays

**Body-mounted cells** are bonded directly to the spacecraft's external panels. They are the simplest and most reliable option (no deployment mechanism, no hinges, no drive motors) but are severely area-limited.

| Mounting | Advantages | Disadvantages | Typical power |
|----------|-----------|---------------|--------------|
| **Body-mounted** | No mechanism risk, no power for tracking, low mass, low cost | Limited area (satellite surface only), poor illumination geometry for nadir-pointing S/C, high cell temperature | 1U: ~2 W, 3U: ~7 W, 6U: ~12 W |
| **Fixed deployable** | 2–4× more area, better Sun angle, lower cell temperature (radiative cooling from back side) | Deployment mechanism (single point of failure), aerodynamic drag increase, structural dynamics | 3U: ~15–25 W, 6U: ~30–48 W |
| **Tracking deployable** | Optimal Sun incidence ($\cos\theta \approx 1$), maximum power | SADM (Solar Array Drive Mechanism) adds mass/cost/complexity, continuous power for motor | Large S/C: 100+ W |

**Real mission examples:**

- **Planet SuperDove (3U+):** Body-mounted + two fixed deployable wings; an estimated ~25 W BOL (Planet does not publish EPS figures). The deployables are spring-hinged panels that fold against the 3U body during launch and deploy after ejection from the dispenser.
- **ASTERIA (6U, JPL):** Two deployable panels plus cells on the top panel, 48 W BOL, triple-junction cells on commercial deployable arrays.
- **ISS-deployed 1U CubeSats:** Body-mounted only, 2–3 W. Adequate for simple sensor missions with low duty cycles.

### 9.1.3 Architecture types

| Architecture | How it works (physics) | Efficiency | Complexity | Typical use |
|-------------|----------------------|-----------|-----------|------------|
| **DET** (Direct Energy Transfer) | SA connects directly to bus; a shunt regulator diverts excess current to a resistor bank (dissipated as heat) when SA output exceeds load. No series regulator between SA and bus. Voltage varies with illumination. | 80–85 % (shunt losses) | Low | Heritage GEO spacecraft, some CubeSats |
| **PPT / MPPT** (Peak Power Tracking) | A DC–DC converter (typically boost or buck-boost) between SA and bus continuously adjusts its input impedance to operate the SA at its maximum power point (MPP). Uses perturb-and-observe or incremental-conductance algorithm. Extracts 10–15 % more power than DET, especially at off-nominal temperatures and end of life. | 90–95 % | Medium | Most modern CubeSats |
| **Unregulated bus** | Battery connects directly to the power bus through protection FETs only. Bus voltage equals battery voltage (3.0 V at empty to 4.2 V at full per cell, or 6.0–8.4 V for 2S). Subsystems must tolerate voltage variation. | Highest (no regulator losses) | Lowest | Very simple CubeSats, 1U missions |
| **Regulated bus** | DC–DC converters create fixed voltage rails (3.3 V, 5 V, 12 V) from battery/SA input. Subsystems see constant voltage regardless of battery state. Adds ~5–10 % losses in regulators but greatly simplifies subsystem design. | Good (85–90 % overall) | Medium | Most CubeSat COTS EPS boards |

*[Source: DET and PPT topologies and the battery-clamped and regulated buses as defined by Rojas, Takashi & Cho (2020), §1 (open access, CC BY); NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.6 (p. 50: an 8.2 V battery bus with regulated 5.0 V and 3.3 V outputs is the traditional small-spacecraft arrangement). The efficiency and MPP figures in this table and the next paragraph are indicative values for this book.]*

**MPPT physics:** A solar cell's I–V curve has a distinct "knee" where the maximum power ($P = I \times V$) is extracted. At open circuit ($I = 0$), voltage is maximum but power is zero. At short circuit ($V = 0$), current is maximum but power is zero. The MPP sits at approximately 75–80 % of $V_{oc}$ and 90–95 % of $I_{sc}$. Temperature shifts the I–V curve (higher $T$ moves $V_{oc}$ left), so the MPP moves. An MPPT controller dynamically tracks this point, typically updating every 0.1–1 s. Common CubeSat MPPT converters achieve 95–97 % tracking efficiency.

**Battery charge regulation:** The EPS must prevent overcharging (which causes lithium plating, gas generation and thermal runaway in Li-ion cells) and overdischarging (which causes copper dissolution from the negative current collector, permanently damaging the cell). Modern CubeSat EPS boards implement:

- **CC–CV charging:** Constant-current charging until cell voltage reaches 4.2 V, then constant-voltage taper until current drops below C/20
- **Under-voltage lockout:** Bus disconnect when cell voltage falls below 3.0 V (or 2.8 V for emergency)
- **Cell balancing:** For multi-cell series configurations (2S or higher), passive or active balancing circuits keep cells within 50 mV of each other
- **Temperature cut-offs:** Charging inhibited below 0 °C and above 45 °C (Li-ion charging below 0 °C causes lithium plating)

**CubeSat standard:** Most commercial EPS boards use MPPT + regulated bus with 3.3 V and 5 V rails, plus an unregulated battery rail (6.0–8.4 V for 2S Li-ion).

---

## 9.2 Solar array sizing

The sizing chain below is the canonical form used throughout this book; Part V §V.11 derives it from the orbit energy balance and shows its equivalence to the eclipse-fraction form found in some references.

> **Key equations — solar array sizing**
>
> **Step 1: Orbit-average power demand** (Chapter 8 §8.4.4):
> $$P_{\text{avg}} = \sum_{\text{modes}} P_{\text{mode}} \times f_{\text{duty,mode}}$$
>
> **Step 2: Array end-of-life power requirement.** During the sunlit arc ($t_{\text{sun}}$) the array must deliver the sunlit load through the daytime path and, at the same time, put back into the battery the energy the eclipse load ($P_{\text{ecl}}$ over $t_{\text{ecl}}$) took out, through the charge–store–discharge path:
> $$P_{\text{SA,EOL}} = \frac{\dfrac{P_{\text{sun}}\, t_{\text{sun}}}{\eta_{\text{sun}}} + \dfrac{P_{\text{ecl}}\, t_{\text{ecl}}}{\eta_{\text{ecl}}}}{t_{\text{sun}}}$$
> where $P_{\text{sun}}$ is the peak sunlit-mode demand (the array must cover the worst sunlit mode, not the average), $\eta_{\text{sun}}$ is the array-to-load path efficiency in sunlight (regulator only, ≈ 0.90) and $\eta_{\text{ecl}} = \eta_{\text{charge}} \times \eta_{\text{discharge}} \times \eta_{\text{regulator}}$ is the array-to-battery-to-load path efficiency (≈ 0.92 × 0.95 × 0.90 ≈ 0.79 for a typical CubeSat EPS). Using a lumped $\eta_{\text{ecl}} \approx 0.90$ is common in textbooks but slightly optimistic.
>
> **Step 3: Beginning-of-life power, accounting for degradation and temperature:**
> $$P_{\text{SA,BOL}} = \frac{P_{\text{SA,EOL}}}{L_d \times L_T}$$
> where $L_d = (1 - \delta)^n$ is the radiation degradation factor ($\delta = 0.025$/yr for TJ GaAs in LEO) and $L_T = 1 + \beta_T (T_{\text{cell}} - T_{\text{ref}})$ is the temperature derating factor ($\beta_T = -0.0019$/°C, $T_{\text{ref}} = 28$ °C, $T_{\text{cell}}$ typically 60–80 °C in LEO). For a cell operating at 65 °C: $L_T = 1 + (-0.0019)(65 - 28) = 0.930$ (7 % power loss from temperature).
>
> **Step 4: Array area:**
> $$A_{\text{SA}} = \frac{P_{\text{SA,BOL}}}{\eta_{\text{cell}} \times S \times \cos\theta \times f_{\text{pack}} \times f_{\text{cover}}}$$
> where:
> - $\eta_{\text{cell}} = 0.295$ (triple-junction GaAs efficiency at AM0 and 28 °C, the STC rating)
> - $S = 1361$ W/m² (solar constant at 1 AU, Kopp & Lean 2011)
> - $\theta$ = **Sun incidence angle on the array** (angle between the array normal and the Sun vector). It is 0° for a Sun-tracking array. For a body-fixed panel on a nadir-pointed spacecraft it is set by the orbit β-angle of Chapter 7: a panel whose normal is perpendicular to the orbit plane sees a constant $\theta = 90° - |\beta|$, while a panel whose normal lies in the orbit plane (the zenith face) sees $\cos\theta = \cos\beta\cos\nu$ varying through the sunlit arc, so its sunlit-arc average is used. A deployable wing canted toward the Sun on a Sun-synchronous orbit typically achieves an effective orbit-averaged $\theta$ of 20–25°.
> - $f_{\text{pack}} = 0.85$–$0.90$ (cell packing factor: the fraction of panel area covered by cells, after gaps for interconnects, edge clearance and harness routing)
> - $f_{\text{cover}} = 0.97$ (cover-glass transmission loss, typically 2–4 %)
>
> **Step 5: Array mass:**
> $$m_{\text{SA}} = A_{\text{SA}} \times \sigma_{\text{SA}} + m_{\text{mechanism}}$$
> where $\sigma_{\text{SA}}$ is the areal density of the panel: body-mounted (cells on Al substrate) ≈ 2.0–2.5 kg/m²; rigid deployable (Al honeycomb/CFRP) ≈ 1.5–2.0 kg/m²; flexible deployable ≈ 0.8–1.2 kg/m²; $m_{\text{mechanism}}$ (hinge, spring, hold-down) typically 0.1–0.3 kg per panel for CubeSats.

Figure 9.2 shows what the sizing equation is balancing: generation is a near-rectangular pulse over the sunlit arc, while the load is a stack of always-on bus power, heater power, and the short imaging and downlink peaks, some of which fall in eclipse and must be drawn from the battery.

![Power generation and stacked load profile over one orbit.](../assets/figures/fig_power_modes.png)

**Figure 9.2** — Top: solar-array generation across one orbit (sunlit arc and eclipse). Bottom: illustrative stacked load profile by subsystem, with imaging and downlink peaks superimposed on the always-on bus and heater loads. The array must deliver the sunlit load and recharge the eclipse energy within the sunlit arc.

> **Worked example — EOSat-3U solar array**
>
> **Given** (Chapter 7 §7.2 and Chapter 8 Table 8.5): 500 km Sun-synchronous orbit, $T = 94.6$ min, $t_{\text{sun}} = 58.8$ min, $t_{\text{ecl}} = 35.8$ min; peak sunlit demand $P_{\text{sun}} = 13.5$ W (imaging mode), $P_{\text{ecl}} = 4.5$ W; mission lifetime 3 years; cell temperature 65 °C; deployable wings with effective orbit-averaged $\theta = 23°$; $\eta_{\text{sun}} = 0.90$, $\eta_{\text{ecl}} = 0.92 \times 0.95 \times 0.90 = 0.786$.
>
> **Step 2: EOL array power**
> $\dfrac{P_{\text{sun}}}{\eta_{\text{sun}}} = \dfrac{13.5}{0.90} = 15.00$ W $\qquad \dfrac{P_{\text{ecl}}\, t_{\text{ecl}}}{\eta_{\text{ecl}}\, t_{\text{sun}}} = \dfrac{4.5 \times 35.8}{0.786 \times 58.8} = \dfrac{161.1}{46.2} = 3.49$ W
>
> $P_{\text{SA,EOL}} = 15.00 + 3.49 = 18.49$ W
>
> **Step 3: BOL power, 3-year degradation and temperature**
> $L_d = (1 - 0.025)^3 = 0.9269$; $\quad L_T = 1 + (-0.0019)(65 - 28) = 0.930$
>
> $P_{\text{SA,BOL}} = \dfrac{18.49}{0.9269 \times 0.930} = \dfrac{18.49}{0.862} = 21.45$ W
>
> **Step 4: Array area**
> $A_{\text{SA}} = \dfrac{21.45}{0.295 \times 1361 \times \cos 23° \times 0.85 \times 0.97} = \dfrac{21.45}{0.295 \times 1361 \times 0.9205 \times 0.85 \times 0.97} = \dfrac{21.45}{304.7} = 0.0704$ m²
>
> This is approximately 27 cm × 27 cm, slightly more than a single commercial 3U deployable wing provides (up to ~0.06 m² each), so the design needs two wings.
>
> **Step 5: Array mass (deployable, rigid)**
> $m_{\text{SA}} = 0.0704 \times 1.8 + 0.15 = 0.127 + 0.15 = 0.28$ kg (panel + mechanism)
>
> **Comparison with Planet SuperDove:** SuperDove uses body-mounted cells plus two deployable wings, for an estimated ~25 W BOL. The 21 W BOL calculated here is consistent with that figure; SuperDove's few watts of extra power allow imaging and X-band downlink to overlap.
>
> **A caution on the inputs.** The sizing here uses the allocations of Table 8.5 (13.5 W imaging peak, 4.5 W eclipse). Chapter 12 §12.5.3 re-runs it with the datasheet values of the selected equipment: imaging 13.2 W and eclipse 4.4 W give ≈ 21.0 W BOL, inside the 36 W of the two selected wings. The downlink mode (11.2 W) exceeds its 10 W allocation but stays below the imaging peak, so the array is unaffected and the open item is the downlink allocation. In the first iteration, with a 2 W RF transmitter drawing 11 W DC, the same check had asked for ≈ 31 W BOL. This is a typical CDF iteration.

Figure 9.3 generalises the calculation as a nomograph: for given cell efficiency, degradation, Sun angle and path efficiency, the required array area is read directly from the orbit-average load and the eclipse fraction.

![Solar-array sizing nomograph.](../assets/figures/fig_solar_array.png)

**Figure 9.3** — Solar-array sizing nomograph following the §9.2 chain. Left: BOL array power against orbit-average load for three eclipse fractions (Steps 2–3, with $\eta_{\text{sun}} = 0.90$, $\eta_{\text{ecl}} = 0.79$ and $L_d L_T = 0.86$); the eclipse fraction raises the requirement because the eclipse energy must be recharged within the sunlit arc. Right: array area from Step 4, $A = P_{\text{BOL}}/(\eta_{\text{cell}} S \cos\theta f_{\text{pack}} f_{\text{cover}})$, for three Sun angles, with the EOSat-3U point (21.45 W BOL → 0.070 m² at θ = 23°) marked.

### 9.2.1 CubeSat array power reference

| Configuration | 1U | 3U | 6U | 12U |
|--------------|-----|-----|-----|------|
| Body-mounted only | ~2 W | ~7 W | ~12 W | ~20 W |
| Single deployable | ~4 W | ~15 W | ~30 W | ~55 W |
| Dual deployable | — | ~25 W | ~48 W | ~100 W |
| Quad deployable | — | — | ~80 W | ~180 W |

*[Source: vendor datasheets; ASTERIA 48 W BOL from eoPortal; the Dove/SuperDove ~25 W figure is an estimate]*

---

## 9.3 Battery sizing

### 9.3.1 Li-ion cell chemistry and physics

All modern spacecraft batteries use lithium-ion (Li-ion) chemistry. During discharge, lithium ions migrate from the graphite anode (negative electrode) through an organic electrolyte and polymer separator to the lithium metal-oxide cathode (positive electrode), while electrons flow through the external circuit doing work. During charging, the process reverses.

**Common cathode chemistries used in space:**

| Chemistry | Cathode | Nominal voltage | Energy density | Cycle life (30 % DoD) | Thermal stability | Space heritage |
|-----------|---------|----------------|---------------|----------------------|-------------------|----------------|
| **LCO** (LiCoO₂) | Cobalt oxide | 3.7 V | 150–200 Wh/kg | n/a (not in the open dataset) | Moderate | ISS, many CubeSats (18650 cells) |
| **NMC** (LiNiMnCoO₂) | Nickel-manganese-cobalt | 3.7 V | 170–250 Wh/kg | ~5 900 | Moderate | Growing heritage |
| **LFP** (LiFePO₄) | Iron phosphate | 3.2 V | 90–120 Wh/kg | ~25 000 | Excellent | Niche (when cycle life dominates the choice) |
| **NCA** (LiNiCoAlO₂) | Nickel-cobalt-aluminium | 3.6 V | 200–260 Wh/kg | ~3 400 | Lower | Limited space heritage |

*[Source: voltages and energy densities from commercial and space-qualified 18650 cell datasheets and NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.4.1 (pp. 41–43: commercial Li-ion cells at 150–270 Wh/kg and an average 3.6 V; 18650 cells as the CubeSat standard). Cycle life at 30 % DoD from the power-law fit of §9.3.2 to the open Sandia dataset of Preger et al. (2020): commercial 18650 cells at 25 °C, 0.5C charge / 1C discharge, end of life at 80 % capacity. Space cells, other temperatures and other rates differ.]*

**Cell form factors:**

- **18650 cylindrical:** 18 mm diameter, 65 mm long. The workhorse of CubeSat missions, 2500–3350 mAh per cell depending on type; energy 9–12 Wh per cell.
- **Pouch cells:** Custom dimensions, higher energy density (~250 Wh/kg) but require external structural support. Used in some 6U+ missions and all large spacecraft.
- **Prismatic cells:** Rigid case, intermediate between cylindrical and pouch. Used in some mission-specific designs.

**Cell configuration:**

Cells are arranged in series (S) to increase voltage and parallel (P) to increase capacity:

- **1S (single cell):** 3.0–4.2 V bus. Used for very simple 1U CubeSats.
- **2S (two in series):** 6.0–8.4 V bus. Standard for most CubeSats.
- **2S2P (two series, two parallel):** 6.0–8.4 V bus, double capacity (≈ 43 Wh with four 3.0 Ah 18650 cells, e.g. the GomSpace BP4). Used for higher-energy missions.

**Protection circuits:** Every flight battery pack includes:

- **Cell voltage monitoring:** Per-cell voltage measurement to detect over/under-voltage
- **Over-current protection:** Current-sense resistors + MOSFET switches to disconnect at overcurrent (prevents short-circuit thermal runaway)
- **Temperature monitoring:** Thermistors on each cell; inhibit charging below 0 °C and above 45 °C
- **Heater circuit:** Kapton heater on the battery pack, thermostatically controlled, to maintain cells above minimum charging temperature during eclipse

**Capacity fade model:** Li-ion cells lose capacity over time due to solid-electrolyte-interphase (SEI) growth on the anode. A simplified calendar + cycling fade model:

$$C(t, N) = C_0 \times (1 - \alpha \sqrt{t}) \times (1 - \beta_c \cdot N \cdot \text{DoD}^{\gamma})$$

where $C_0$ = initial capacity, $t$ = time (years), $N$ = number of cycles, $\alpha \approx 0.02$ (calendar fade), $\beta_c \approx 3 \times 10^{-6}$, $\gamma \approx 2.1$ (cycling fade). For LEO at 30 % DoD, this gives approximately 5–8 % capacity loss per year, consistent with flight data from ISS battery replacements and CubeSat fleet telemetry.

### 9.3.2 Sizing equations

> **Key equations — battery sizing**
>
> **Required battery energy:**
> $$E_{\text{bat}} = \frac{P_{\text{ecl}} \times t_{\text{ecl}}}{\text{DoD} \times \eta_{\text{dis}}}$$
> where DoD is the maximum depth of discharge, $\eta_{\text{dis}} = 0.95$ (discharge efficiency, accounting for internal-resistance $I^2R$ losses), and $t_{\text{ecl}}$ is in hours.
>
> **Battery mass:**
> $$m_{\text{bat}} = \frac{E_{\text{bat}}}{e_{\text{specific}}}$$
> where $e_{\text{specific}} = 150$–$200$ Wh/kg for packaged Li-ion 18650 cells (cell-level energy density is higher, but packaging adds ~30 % mass).
>
> **Cycle life vs DoD** (commercial 18650 cells, cycles to 80 % capacity at 25 °C; fit $N = A\,\text{DoD}^{-k}$ to the open dataset of Preger et al., 2020):
>
> | DoD | NMC ($A$ = 618, $k$ = 1.88) | NCA ($A$ = 278, $k$ = 2.08) | LFP ($A$ = 6555, $k$ = 1.11) | NMC life in LEO (15 eclipses/day) |
> |-----|------|------|------|------|
> | 100 % (measured) | 430 | 230 | 6 400 | — |
> | 80 % | ~900 | ~400 | ~8 400 | 2 months |
> | 60 % (measured) | 2 750 | 1 070 | 12 000 | 6 months |
> | 30 % | ~5 900 | ~3 400 | ~25 000 | 1.1 years |
> | 20 % (measured) | 10 750 | 7 250 | 39 000 | 2.0 years |
> | 10 % (extrapolated) | ~47 000 | ~33 000 | ~85 000 | 8.5 years |
>
> The measured rows are the dataset's equivalent full cycles divided by the DoD of the 0–100 %, 20–80 % and 40–60 % SOC windows (the LFP values were extrapolated by the authors from linear fade); the other rows are the fit. Laboratory cycling at 25 °C is harsher per cycle than a temperature-controlled LEO battery but gentler than a cold or hot one, so the values serve only as a first-cut screen.
>
> **Design rule of thumb:** For a multi-year LEO mission, start with 10–15 % DoD for NMC/NCA cells (20–30 % for LFP). For a short technology demonstration (< 4 months), 40–50 % DoD is acceptable and significantly reduces battery size, mass and cost.

Figure 9.4 shows the cycle-life curves behind this table for three Li-ion families, with the 1-, 5- and 10-year LEO cycle counts marked.

![Battery cycle life versus depth of discharge.](../assets/figures/fig_battery_dod.png)

**Figure 9.4** — Cycles to 80 % capacity versus depth of discharge for commercial NMC, NCA and LFP 18650 cells: measured points from the open Sandia dataset of Preger et al. (2020, 25 °C, 0.5C/1C) and the power-law fits of the §9.3.2 table. Horizontal lines mark the cycle counts of 1-, 3- and 5-year LEO missions at ~15 eclipses per day; the EOSat-3U design point (22 Wh pack, 13 % DoD) is marked.

> **Worked example — EOSat-3U battery**
>
> **Given:** $P_{\text{ecl}} = 4.5$ W, $t_{\text{ecl}} = 35.8$ min $= 0.597$ h, DoD $= 0.25$ (conservative for a 3-year mission), $\eta_{\text{dis}} = 0.95$.
>
> **Step 1: Required battery energy**
> $E_{\text{bat}} = \dfrac{4.5 \times 0.597}{0.25 \times 0.95} = \dfrac{2.69}{0.2375} = 11.3$ Wh
>
> **Step 2: Apply the Phase A system margin (20 %, Table 8.4)**
> $E_{\text{bat,spec}} \geq 11.3 \times 1.20 = 13.6$ Wh, so **minimum 14 Wh** on energy alone. Step 3 shows that cycle life sizes this battery.
>
> **Step 3: Verify cycle life**
> 3-year mission at $1440/94.6 = 15.2$ orbits/day gives $3 \times 365 \times 15.2 \approx 16\,650$ eclipses. At 25 % DoD the NMC fit of the table above gives only ~8 400 cycles (NCA ~5 000). **Fail.** Solving $N = 16\,650$ gives a permissible DoD of about 17 % (NMC) or 14 % (NCA). Specifying **22 Wh** gives an operating DoD of $2.83/22 = 12.9$ % and ~29 000 cycles (NMC) or ~20 000 (NCA). **Pass, with margin ≥ 19 %.**
>
> Including capacity fade: after 3 years, ~15–20 % capacity loss from calendar + cycling ageing. Effective DoD increases to $0.129/0.82 = 0.157$, still ~20 000 cycles on the NMC fit. **Acceptable with monitoring.**
>
> **Step 4: Battery mass**
> $m_{\text{bat}} = \dfrac{22}{170} = 0.13$ kg (using 170 Wh/kg for packaged 18650 cells)
>
> **Step 5: Battery volume**
> Two 18650 cells in 2S1P: approximately 34 mL, fitting easily within a 3U stack.
>
> **Comparison with Planet SuperDove:** Planet does not publish its battery design; an estimated battery of roughly 20 Wh in a 2S2P configuration (4 cells) would be consistent with this sizing. The operating DoD would then be about 10–15 % per eclipse, giving substantial cycle-life margin for the multi-year constellation replenishment cadence.

**Failure modes to watch for.** Three cell-level failures shape the design of a Li-ion pack (NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.4, p. 41, lists the causes of thermal runaway and the factors that drive ageing):

- **Thermal runaway.** Overcharge, mechanical damage, overheating or an internal short can start heat-releasing reactions inside a cell. Once the cell produces heat faster than it can shed it, its temperature keeps rising by itself, to 600 °C or more, and the flammable electrolyte can vent or burn. The defences are layered: fuses at cell level, voltage monitoring on every cell, and thermal cut-offs.
- **Lithium plating.** Charged below about 0 °C, a cell deposits lithium as metal on the anode surface instead of storing it in the graphite. The capacity lost this way does not come back, and the deposits can grow into an internal short. The usual answer is a thermostat-controlled heater on the pack together with a software inhibit on charging when cold.
- **Cell imbalance.** A series string is only as good as its weakest cell: if the cells age unevenly, one reaches the under-voltage cut-off while the others still hold charge. Cells matched from one production lot, plus balancing circuits, keep the string together.

---

## 9.4 Thermal control system

*[Source: NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §7.1–§7.3 (pp. 198–216); Anderson, Justus & Batts, NASA/TM-2001-211221 (near-Earth thermal environment); ECSS-E-ST-31C. Further reading: Gilmore, Ch. 1–4; SMAD4, §22.2.]*

Figure 9.5 summarises the energy balance this section develops: four heat inputs (direct solar, Earth albedo, Earth infrared and the spacecraft's own electrical dissipation) and a single output, radiation to deep space, with the hot- and cold-case conditions that bound the design.

![Thermal energy-balance schematic of a CubeSat in LEO with solar, albedo, Earth-IR and internal inputs, radiation to space, and hot-case and cold-case annotations.](../assets/figures/fig_thermal_schematic.png)

**Figure 9.5** — Thermal energy balance of a CubeSat in LEO. Direct solar flux, Earth albedo and Earth infrared are absorbed according to the coating properties $\alpha_s$ and $\varepsilon$ and the view factors; internal dissipation adds the electrical power converted to heat; the only outlet is radiation to deep space, $\varepsilon \sigma A_{\text{rad}} T^4$. The hot case combines perihelion Sun, maximum dissipation, end-of-life coatings and maximum albedo; the cold case is eclipse in safe mode with beginning-of-life coatings and minimum Earth infrared (§9.4.5).

### 9.4.1 The physics of spacecraft thermal control

Spacecraft thermal control is fundamentally different from terrestrial thermal engineering because **there is no convection in vacuum**. The only heat transfer mechanisms are:

1. **Conduction:** Heat flow through solid material, governed by Fourier's law: $\dot{Q} = -kA \dfrac{dT}{dx}$. Critical within the spacecraft structure and between components and mounting surfaces.
2. **Radiation:** Heat transfer via electromagnetic radiation, governed by the Stefan–Boltzmann law: $\dot{Q} = \varepsilon \sigma A T^4$. This is the **only** mechanism for rejecting heat to the environment.

Without convection, a component that overheats cannot be cooled by a fan: all waste heat must be conducted to a radiating surface and then radiated to space, and this constraint shapes the whole of spacecraft thermal design.

### 9.4.2 Thermal environment in LEO

A spacecraft in LEO experiences four thermal inputs and one thermal sink:

| Source | Flux | Direction | Variability |
|--------|------|-----------|-------------|
| **Direct solar** | $S = 1361 \pm 1$ W/m² (at 1 AU) | Sun-facing surfaces only | Seasonal (about ±3.4 % due to Earth's orbital eccentricity: $S_{\text{perihelion}} = 1408$ W/m² in early January, $S_{\text{aphelion}} = 1317$ W/m² in early July) |
| **Earth albedo** | $\alpha_E \times S \approx 0.30 \times 1361 \approx 408$ W/m² | Earth-facing surfaces (nadir) | Varies with cloud cover, surface type (0.06 for ocean to 0.80 for fresh snow); orbit-average range 0.25–0.35 |
| **Earth infrared** | $q_{\text{IR}} \approx 240$ W/m² (orbit average) | Earth-facing surfaces (nadir) | Range 200–270 W/m² depending on latitude, season, cloud cover |
| **Internal dissipation** | $Q_{\text{int}} = P_{\text{dissipated}}$ | From electronics waste heat | Varies with operational mode; nearly all electrical power eventually becomes heat |
| **Deep space** (sink) | $T_{\text{space}} \approx 2.7$ K (CMB) | Zenith-facing radiator surfaces | Effectively 0 K for engineering purposes |

*[Source: Anderson, Justus & Batts (2001), §3 (seasonal ±3.4 % solar-flux variation, albedo and outgoing longwave radiation from ERBE data); Kopp & Lean (2011) for S = 1361 W/m². The albedo and Earth-IR ranges are rounded for this book.]*

### 9.4.3 View factors

The fraction of a surface's radiative "view" that sees each thermal source is critical for accurate thermal modelling. For a flat nadir-facing surface in LEO:

$$F_{\text{Earth}} = \frac{1}{1 + (h/R_E)^2 + 2(h/R_E)} = \left(\frac{R_E}{R_E + h}\right)^2$$

where $h$ is the altitude and $R_E = 6378.137$ km. For a 500 km orbit: $F_{\text{Earth}} = (6378.137/6878.137)^2 = 0.860$. The nadir face sees 86 % Earth and 14 % deep space. The zenith face sees 100 % deep space (assuming no self-shadowing). Side faces see a mix.

At higher altitudes $F_{\text{Earth}}$ decreases: at 800 km it is 0.79, and at 35 786 km (GEO) it is only 0.023, so GEO thermal design is dominated by solar flux and internal dissipation rather than by Earth IR and albedo.

### 9.4.4 Thermal balance equation

> **Key equations — thermal equilibrium** (Part V §V.10)
>
> At steady state, the absorbed heat equals the radiated heat:
> $$Q_{\text{in}} = Q_{\text{out}}$$
>
> **Absorbed heat (expanded):**
> $$Q_{\text{in}} = \underbrace{\alpha_s \cdot A_{\text{sun}} \cdot S}_{\text{direct solar}} + \underbrace{\alpha_s \cdot A_{\text{alb}} \cdot F_{\text{alb}} \cdot \alpha_E \cdot S}_{\text{Earth albedo}} + \underbrace{\varepsilon \cdot A_{\text{IR}} \cdot F_{\text{IR}} \cdot q_{\text{IR}}}_{\text{Earth IR}} + \underbrace{Q_{\text{int}}}_{\text{internal dissipation}}$$
>
> **Radiated heat:**
> $$Q_{\text{out}} = \varepsilon \cdot \sigma \cdot A_{\text{rad}} \cdot T^4$$
>
> where:
> - $\alpha_s$ = solar absorptance of surface coating (dimensionless, 0–1)
> - $\varepsilon$ = infrared emittance of surface coating (dimensionless, 0–1)
> - $\sigma = 5.670 \times 10^{-8}$ W/m²/K⁴ (Stefan–Boltzmann constant)
> - $A_{\text{sun}}$, $A_{\text{alb}}$, $A_{\text{IR}}$, $A_{\text{rad}}$ = projected areas for each flux (m²)
> - $F_{\text{alb}}$, $F_{\text{IR}}$ = view factors to Earth for albedo and IR surfaces
> - $T$ = equilibrium temperature (K)
>
> **Note on $\alpha_s$ vs $\varepsilon$:** Solar absorptance ($\alpha_s$) is measured over the solar spectrum (0.2–2.5 µm, peak at 0.5 µm visible). Infrared emittance ($\varepsilon$) is measured over the thermal IR spectrum (3–50 µm, peak at ~10 µm for room-temperature objects). These are **different spectral ranges**, so $\alpha_s \neq \varepsilon$ for most real surfaces. This decoupling is the basis of all passive thermal control: by choosing the $\alpha_s/\varepsilon$ ratio, the designer controls the equilibrium temperature.
>
> **Solving for equilibrium temperature:**
> $$T = \left(\frac{Q_{\text{absorbed}} + Q_{\text{internal}}}{\varepsilon \sigma A_{\text{rad}}}\right)^{1/4}$$
>
> This equation is valid only for a single isothermal node (lumped-parameter model). For multi-node thermal models (needed for any real spacecraft), the heat balance is solved simultaneously for all nodes using numerical thermal-analysis software.

### 9.4.5 Hot case and cold case

| Case | Conditions | Design concern |
|------|-----------|----------------|
| **Hot case** | Maximum solar exposure ($S = 1408$ W/m², perihelion), all subsystems active (max $Q_{\text{int}}$), worst Sun angle (max $A_{\text{sun}}$), EOL coatings ($\alpha_s$ increased by UV darkening), max albedo (0.35) | Components exceed maximum operating temperature |
| **Cold case** | Eclipse (no solar), minimum power dissipation (safe mode, min $Q_{\text{int}}$), BOL coatings ($\alpha_s$ at its lowest), minimum Earth IR (200 W/m²), deep-space view | Components fall below minimum operating temperature |

The thermal engineer designs to keep all components within their qualified temperature range under both worst-case hot and worst-case cold conditions, with ECSS-mandated margins applied.

### 9.4.6 Surface coatings — the passive thermal toolbox

| Coating | $\alpha_s$ (BOL) | $\alpha_s$ (EOL, 5 yr LEO) | $\varepsilon$ | $\alpha_s/\varepsilon$ (BOL) | Use case |
|---------|-----------|---------------------------|--------------|------------------------|----------|
| White paint (AZ-93, S13G-LO) | 0.14–0.20 | 0.25–0.35 | 0.89–0.92 | 0.16–0.22 | Radiator surfaces (stay cool; low solar absorption, high IR emission) |
| Black paint (Aeroglaze Z306) | 0.96 | 0.96 | 0.91 | 1.05 | Internal surfaces (maximise radiative exchange between components) |
| Gold tape (2 mil Kapton + VDA) | 0.22–0.25 | 0.25–0.30 | 0.03–0.05 | 5.0–7.5 | MLI outer layer, thermal isolation |
| Bare aluminium (polished) | 0.10–0.15 | 0.15–0.20 | 0.03–0.05 | 2.5–4.0 | Reflective surfaces, low emissivity |
| Alodine (chromate conversion on Al) | 0.35–0.40 | 0.40–0.50 | 0.12–0.16 | 2.5–3.0 | Moderate thermal control, structural surfaces |
| Anodised aluminium (clear or black) | 0.27–0.50 | 0.35–0.55 | 0.75–0.86 | 0.35–0.65 | CubeSat external structure (standard finish per CDS) |
| MLI blanket (effective) | 0.05–0.15 | 0.10–0.20 | 0.02–0.05 | ~3 | Thermal isolation of sensitive components |
| Solar cells (with cover glass) | 0.75–0.92 | 0.78–0.92 | 0.80–0.85 | ~1.0 | SA surfaces (high absorption is unavoidable; cells get hot) |
| OSR (Optical Solar Reflector) | 0.05–0.08 | 0.08–0.12 | 0.78–0.80 | 0.06–0.10 | High-performance radiators (large S/C, GEO) |

*[Source: NASA RP-1121 (Henninger, 1984, a US government work: Z-93 white 0.17/0.92, Chemglaze Z306 0.96/0.91, clear anodise 0.27–0.35/0.76–0.84, aluminium foil 0.14–0.21/0.03); NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §7.2.1 (pp. 201–203: white and black paints, silvered FEP tape, darkening of coatings in orbit and the need to use EOL properties for hot cases). The other rows are typical values and the EOL columns are indicative. Further reading: Gilmore, *Spacecraft Thermal Control Handbook*, Vol. I.]*

**Choosing the ratio:** A surface with low $\alpha_s/\varepsilon$ (e.g., white paint: 0.2) stays cool because it reflects most solar energy but efficiently radiates thermal IR. A surface with high $\alpha_s/\varepsilon$ (e.g., gold tape: 6.0) stays warm because it absorbs solar energy but barely radiates. White paint is therefore used on radiators, and gold or MLI for insulation. Figure 9.6 plots the equilibrium temperature of a flat plate in LEO against this ratio.

![Radiative thermal equilibrium versus α/ε.](../assets/figures/fig_thermal_balance.png)

**Figure 9.6** — Orbit-average equilibrium temperature of a flat plate in LEO as a function of $\alpha_s/\varepsilon$, with the coatings of the §9.4.6 table marked at their BOL values. White paint sits at the cold edge of the electronics operating band and anodised aluminium and black paint inside it, while the low-emittance metallic finishes and gold tape run far hotter; the dashed line is the eclipse-only (no Sun) temperature.

**Coating degradation:** UV radiation darkens most white paints over time, increasing $\alpha_s$ while leaving $\varepsilon$ nearly unchanged. The ratio $\alpha_s/\varepsilon$ therefore rises, and the surface runs hotter at EOL. The consequence for worst-case analysis is easy to get backwards: BOL white paint has the *lowest* $\alpha_s$, so the **cold case is most conservative with BOL properties**, while the **hot case is most conservative with EOL properties** after $\alpha_s$ has increased. Both cases must be run with the properties that make them worst.

### 9.4.7 MLI (multi-layer insulation) — construction and physics

*[Source: NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §7.2.1 (p. 203: typically 10–20 low-emittance inner layers separated by netting or embossing, a durable outer layer, venting, edge losses and the limits of MLI on dispenser-launched CubeSats). The effective-emittance expression below follows from radiation exchange between parallel reflective shields; the film thicknesses are typical values.]*

Where a surface must neither gain nor lose much heat by radiation, the usual answer is a blanket made of many thin reflective films. Each film sends back most of the infrared that reaches it, the vacuum between films carries no convection, and a light separator keeps neighbouring films from touching, so that conduction through the stack stays small.

**What a typical blanket contains.** From the outside in: a tougher outer cover, often 1 mil (25 µm) Kapton aluminised on one side (VDA, vapour-deposited aluminium), which takes the handling and sets the solar absorptance seen from outside; then 10–20 reflector films of 0.25 mil (6 µm) Mylar aluminised on both sides (DAM), with a coarse Dacron or Nomex net between each pair so that the films never touch; and finally an inner cover of the same 1 mil aluminised Kapton that protects the stack from the inside.

**Effective emissivity:** An ideal MLI blanket with $N$ reflective layers has an effective emissivity of:

$$\varepsilon_{\text{eff}} = \frac{1}{2/\varepsilon_{\text{inner}} + (N-1)(2/\varepsilon_{\text{layer}} - 1)}$$

For 20 layers of DAM ($\varepsilon_{\text{layer}} = 0.03$): $\varepsilon_{\text{eff}} \approx 0.002$. In practice, real MLI achieves $\varepsilon_{\text{eff}} = 0.01$–$0.03$ due to seams, penetrations (harness, mounting) and edge effects. The ratio of actual to theoretical performance is typically 2–5× worse.

**CubeSat MLI challenges:** CubeSats have limited surface area and many penetrations (connectors, antennas, sensors, solar cells), making it difficult to achieve good MLI performance. Most CubeSats in LEO do not use MLI; they rely on the moderate thermal environment (Earth IR provides a "warm floor") and surface coatings. MLI becomes essential for deep-space CubeSats (e.g., MarCO, CAPSTONE) or missions with sensitive payloads (IR detectors, laser systems).

### 9.4.8 Heater sizing

*[Source: NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §7.3.1 (p. 212: Kapton film heaters, often with a pressure-sensitive adhesive, controlled by a thermostat or a temperature sensor; low heater powers suffice on small spacecraft). Masses and powers below are typical values.]*

When passive thermal control cannot prevent a component from falling below its minimum temperature (typically during eclipse or safe mode), electrical heaters are required.

> **Key equations — heater sizing**
>
> **Required heater power** (to maintain minimum temperature during the worst cold case):
> $$P_{\text{heater}} = \varepsilon \sigma A_{\text{rad}} T_{\text{min}}^4 - Q_{\text{environment,cold}} - Q_{\text{internal,cold}}$$
> where $T_{\text{min}}$ is the minimum allowable temperature of the component (in kelvin).
>
> **Heater types for CubeSats:**
> - **Kapton foil heaters:** a resistive foil track sealed between polyimide (Kapton) films and usually backed with a pressure-sensitive adhesive, so that the heater sticks straight onto the part it warms. They are flexible, thin (0.2–0.5 mm) and light (2–10 g each), and are typically rated at 0.5–5 W each.
> - **Cartridge heaters:** Cylindrical, inserted into drilled holes. Higher power density but heavier and less common on CubeSats.
>
> **Thermostat control:** Simple bimetallic thermostats switch heaters on/off at set temperatures (e.g., on at −5 °C, off at +5 °C). Mass ~2 g each. For higher reliability, software-controlled heaters using temperature-sensor feedback and EPS switches are preferred on modern CubeSats, but they need the OBC to be running, which may not be the case in safe mode.

### 9.4.9 Heat pipes and thermal straps

*[Source: NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §7.2.8 (p. 209: heat-pipe operation, grooved and flat-plate variants, small-spacecraft examples) and §7.2.2 (p. 204: thermal straps). The capacities, conductivities and masses in this subsection are indicative values.]*

**Heat pipes** move heat by evaporation and condensation rather than by conduction alone, which lets them carry large heat loads across very small temperature drops. They are routine on larger spacecraft and are starting to appear on 6U and larger CubeSats.

**The operating cycle.** A sealed tube holds a small charge of working fluid (ammonia, methanol or water) and a wick lining its wall, made of sintered metal powder, axial grooves or a mesh screen. At the warm end, the evaporator, the liquid boils and takes up latent heat. The vapour flows along the hollow core to the cool end, the condenser, where it condenses and releases that heat. Capillary forces in the wick then draw the liquid back to the evaporator, and the cycle repeats with no pump, no power and no moving parts. A small pipe typically carries 10–100 W over 20–50 cm with less than 5 °C between its ends.

**Thermal conductance of a heat pipe:** Effective thermal conductivity is 10 000–100 000 W/m/K (compared with copper at 400 W/m/K and aluminium at 237 W/m/K). A 6 mm diameter ammonia heat pipe can transport ~30 W over 30 cm with < 3 °C gradient.

**Thermal straps** are flexible conductive links (braided copper, graphite fibre, or pyrolytic graphite sheet) used to conduct heat between components that cannot be rigidly connected (e.g., across a hinge or between a vibration-isolated payload and the spacecraft bus). Typical conductance: 0.5–5 W/K.

| Heat transport method | Conductance | Mass | Power | Orientation sensitivity | CubeSat use |
|----------------------|-------------|------|-------|------------------------|------------|
| Aluminium conduction | ~0.5–2 W/K per path | Part of structure | 0 W | None | Always (inherent) |
| Copper thermal strap | 1–5 W/K | 10–50 g | 0 W | None | Occasional (6U+) |
| Heat pipe (ammonia) | 5–50 W/K | 20–100 g | 0 W | Gravity-dependent (must test in relevant orientation) | Rare (6U+, some 3U) |
| Pumped fluid loop | 50–500 W/K | 500+ g | 5–20 W | None | Large S/C only |

### 9.4.10 Thermal control methods summary

| Method | Type | Mass impact | Typical use | Key design parameter |
|--------|------|-------------|------------|---------------------|
| **Surface coatings** | Passive | Negligible | Always — select $\alpha_s/\varepsilon$ ratio per face | $\alpha_s/\varepsilon$ ratio |
| **MLI blankets** | Passive | 0.5–2.0 kg/m² | Insulate sensitive components from environment | Number of layers, $\varepsilon_{\text{eff}}$ |
| **Radiators** | Passive | Part of structure | Reject internal waste heat to deep space | Radiator area, $\varepsilon$, view to space |
| **Heaters** | Active | 0.005–0.02 kg each | Maintain minimum temperature during eclipse/safe mode | Power, thermostat set point |
| **Heat pipes** | Passive | 0.02–0.10 kg each | Transport heat from source to radiator | Working fluid, $Q_{\text{max}}$, orientation |
| **Thermal straps** | Passive | 0.01–0.05 kg each | Flexible conductive link across joints/hinges | Conductance (W/K) |
| **Louvres** | Active | 0.1–0.5 kg | Variable-conductance radiators (rare on CubeSats) | Open/close temperature range |

### 9.4.11 ECSS thermal margins

*[Source: this book's teaching convention; the standards are discussed below the table]*

| Level | Hot margin (above predicted max) | Cold margin (below predicted min) |
|-------|----------------------------------|-----------------------------------|
| **Qualification** | Predicted + 15 °C | Predicted − 15 °C |
| **Acceptance** | Predicted + 10 °C | Predicted − 10 °C |
| **Operating** | Predicted + 5 °C | Predicted − 5 °C |

These margins ensure that thermal-model uncertainties (typically ±5–10 °C for simplified models, ±2–5 °C for detailed correlated models) do not cause in-orbit temperature exceedances.

**How this relates to the standards.** ECSS-E-ST-31C does not tabulate these values. Its Figure 3-1 defines the chain from the predicted temperature, through the uncertainty, to the acceptance and qualification temperatures; it leaves the margins to the system authority and notes that uncertainties below 10 K are not normally applied before a thermal-balance test. ECSS-E-ST-10-03C Rev.1 (Tables 5-2 and 5-4) adds an acceptance margin of 5 °C and a qualification margin of 5 °C on top of that range, and GSFC-STD-7000B §2.6 tests a proto-flight unit at the maximum and minimum predicted temperatures ± 10 °C for at least 4 cycles. The proto-flight thermal-vacuum level of Chapter 14 §14.3.4 (predicted ± 10 °C) follows those standards.

> **Worked example — EOSat-3U single-node thermal analysis**
>
> **Hot case (sunlit, peak mode, perihelion, EOL coatings):**
>
> Simplified single-node model. 3U CubeSat, nadir-pointing.
>
> - Sun-facing area (+Z, zenith-facing 3U panel): $A_{\text{sun}} = 0.034$ m²
> - SA surfaces (Sun-facing): $\alpha_s = 0.85$, $\varepsilon = 0.82$ (solar-cell properties)
> - Nadir face (−Z): $A_{\text{nadir}} = 0.034$ m², anodised Al ($\alpha_s = 0.45$ EOL, $\varepsilon = 0.82$)
> - Side faces (4×): $A_{\text{side}} = 4 \times 0.01$ m² $= 0.04$ m², anodised Al
> - Internal dissipation (peak mode, 13.5 W imaging, Table 8.5): $Q_{\text{int}} = 13.5$ W. Essentially all electrical power drawn by the loads ends as heat inside the spacecraft; the RF power actually radiated by the antenna (a watt or two) is the only exception and is conservatively ignored here.
>
> $Q_{\text{solar}} = 0.85 \times 0.034 \times 1408 = 40.7$ W, but the cells convert much of this to electricity, so the net thermal input through the array is $Q_{\text{solar,thermal}} = \alpha_s A S (1 - \eta_{\text{cell}}) = 0.85 \times 0.034 \times 1408 \times 0.705 = 28.7$ W
>
> $Q_{\text{albedo}} = 0.45 \times 0.034 \times 0.35 \times 1408 = 7.5$ W
>
> $Q_{\text{Earth IR}} = 0.82 \times 0.034 \times 270 = 7.5$ W (nadir face, hot-case Earth IR)
>
> Total $Q_{\text{in}} \approx 28.7 + 7.5 + 7.5 + 13.5 = 57.2$ W
>
> Total radiating area (all six faces, less the array area, which is a net absorber, and allowing for partial Earth blockage of the nadir face): $A_{\text{rad}} \approx 0.066$ m²; average emissivity $\varepsilon_{\text{avg}} \approx 0.82$
>
> $T_{\text{hot}} = \left(\dfrac{57.2}{0.82 \times 5.67 \times 10^{-8} \times 0.066}\right)^{1/4} = \left(\dfrac{57.2}{3.07 \times 10^{-9}}\right)^{1/4} = (1.863 \times 10^{10})^{1/4} = 369$ K $= +96$ °C
>
> **This exceeds most component limits.** However, this simplified calculation overestimates the temperature because it treats the satellite as a single isothermal node and lumps the solar-cell absorption on the zenith face into it. In practice:
> - The zenith face (solar cells) runs hotter than the bus
> - Internal components are conductively coupled to all faces, including the cold nadir face
> - A multi-node model typically predicts peak internal temperatures of +40 to +55 °C for this scenario
>
> **Thermal engineer's response:** If the single-node calculation exceeds 60 °C, a detailed multi-node thermal model is required. The simplified calculation is only good enough for screening.
>
> **Cold case (eclipse, safe mode, aphelion, BOL coatings):**
>
> - No solar flux, no albedo
> - Earth IR only: $Q_{\text{Earth IR}} = 0.82 \times 0.034 \times 200 = 5.58$ W (cold case: 200 W/m²)
> - Internal dissipation (safe mode, Table 8.5): $Q_{\text{int}} = 4.0$ W
> - Total $Q_{\text{in}} = 5.58 + 4.0 = 9.58$ W
>
> $T_{\text{cold}} = \left(\dfrac{9.58}{0.82 \times 5.67 \times 10^{-8} \times 0.070}\right)^{1/4} = \left(\dfrac{9.58}{3.25 \times 10^{-9}}\right)^{1/4} = (2.95 \times 10^{9})^{1/4} = 233$ K $= -40$ °C
>
> **This is too cold** for Li-ion batteries (min −20 °C operating, min 0 °C charging) and most COTS electronics (min −40 °C), *if* the spacecraft had time to reach steady state.
>
> **Steady-state heater check.** To hold the whole spacecraft at $T_{\text{min}} = -10$ °C $= 263$ K would require
> $Q_{\text{heater}} = \varepsilon \sigma A_{\text{rad}} T_{\text{min}}^4 - Q_{\text{in}} = 3.25 \times 10^{-9} \times 263^4 - 9.58 = 15.6 - 9.58 = 6.0$ W
>
> A 6 W heater in eclipse would more than double the 4.5 W eclipse load. But this is an isothermal whole-spacecraft calculation: in reality the battery sits inside the bus, partially insulated by the structure and surrounding boards, and a targeted heater of 0.5–1.0 W on the battery pack, with some MLI wrapping, is typically sufficient. More importantly, the eclipse is only 36 minutes long and the structure's thermal mass prevents the satellite from approaching steady state at all.
>
> **Transient check.** In eclipse the net cooling rate is $Q_{\text{out}} - Q_{\text{in}}$. At eclipse entry, $T = 293$ K (+20 °C):
>
> $Q_{\text{out}} = 0.82 \times 5.67 \times 10^{-8} \times 0.070 \times 293^4 = 3.25 \times 10^{-9} \times 7.37 \times 10^{9} = 24.0$ W
>
> $Q_{\text{net cooling}} = 24.0 - 9.58 = 14.4$ W
>
> For a 5 kg spacecraft with aluminium-dominated thermal mass ($c_p \approx 900$ J/kg/K):
> $\Delta T = \dfrac{Q_{\text{net}} \times t}{m \times c_p} = \dfrac{14.4 \times 2150}{5.0 \times 900} = \dfrac{30\,960}{4500} = 6.9$ °C drop in 36 minutes
>
> So from +20 °C, the satellite cools to about +13 °C after one eclipse, well within limits (and the linear estimate is itself conservative, since $Q_{\text{out}}$ falls as $T^4$ as the spacecraft cools). **No heater needed for the bus; a battery heater only if the battery is thermally isolated from the bus.**
>
> **ECSS margin check, payload detector:**
> Predicted maximum temperature of the payload detector = 42 °C.
> - Operating limit = 50 °C. Margin = 50 − 42 = 8 °C > 5 °C. **Pass.**
> - Qualification test: must test at 42 + 15 = 57 °C. If the qualification limit is 60 °C: **Pass.**
>
> Predicted minimum temperature of the battery = −8 °C during the worst eclipse.
> - Operating limit = −10 °C. Margin = −8 − (−10) = 2 °C < 5 °C. **Fail: inadequate margin.**
> - **Action:** Add a 0.5 W survival heater with thermostat set to −5 °C, or add MLI around the battery pack.

---

## 9.5 Worked example: UniSat-1 power and thermal

Returning to UniSat-1, the 1U demonstrator of Chapter 1 §1.7, in the 400 km ISS orbit of Chapter 7 §7.7 (period 92.6 min, 56.5 min sunlight, 36 min eclipse).

**Power sizing: body-mounted only.** UniSat-1 uses body-mounted solar cells on all five Sun-exposed faces (the sixth face carries the deployment-switch interface). With no deployable panels, the power system is simpler, lighter and cheaper, but severely power-limited.

> **Worked example — UniSat-1 solar array**
>
> **Given:** Body-mounted cells on 5 faces of a 1U (100 × 100 mm each). $P_{\text{ecl}} = 0.5$ W (OBC only), $P_{\text{sun}} = 3.1$ W (downlink peak with the AX100 transmitting; science and downlink overlap avoided by scheduling). Mission lifetime 6 months. Cell temperature 55 °C (body-mounted cells run cooler on a 1U owing to good thermal coupling to the bus mass).
>
> **Step 1: Effective illuminated area**
> With passive magnetic attitude (slow tumble ~1°/s), on average only ~1.5 faces are well illuminated at any instant. Effective average area:
> $A_{\text{eff}} \approx 1.5 \times (0.10 \times 0.10) = 0.015$ m²
>
> **Step 2: Array BOL power (with temperature derating)**
> $L_T = 1 + (-0.0019)(55 - 28) = 0.949$
>
> $P_{\text{SA,BOL}} = \eta_{\text{cell}} \times L_T \times S \times A_{\text{eff}} \times f_{\text{pack}} = 0.295 \times 0.949 \times 1361 \times 0.015 \times 0.80 = 4.57$ W (illuminated peak)
>
> **Step 3: Orbit-average power available**
> $P_{\text{avg,avail}} = P_{\text{SA,BOL}} \times \dfrac{t_{\text{sun}}}{T} \times \eta_{\text{EPS}} = 4.57 \times \dfrac{56.5}{92.6} \times 0.85 = 2.37$ W
>
> After 6-month degradation ($(1 - 0.025)^{0.5} = 0.987$): $P_{\text{avg,EOL}} = 2.37 \times 0.987 = 2.34$ W
>
> **Step 4: Power demand (orbit average).** From Chapter 8 §8.5: $P_{\text{avg,demand}} = 0.73$ W.
>
> **Power margin:** $2.34 - 0.73 = 1.61$ W (**69 % margin**). Even with conservative geometry assumptions, the budget closes comfortably.
>
> **Note on body-mounted arrays and tumbling:** The key uncertainty in 1U body-mounted power is the attitude. With passive magnetic stabilisation the satellite aligns roughly with Earth's magnetic field, providing more predictable illumination than a random tumble; however, the effective area varies significantly around the orbit as the field direction changes with latitude. The 1.5-face average is conservative: a Monte Carlo simulation of illumination geometry over many orbits typically yields 1.7–1.9 effective faces.

> **Worked example — UniSat-1 battery**
>
> **Given:** $P_{\text{ecl}} = 0.5$ W, $t_{\text{ecl}} = 36$ min $= 0.60$ h, DoD $= 0.50$ (acceptable for a 6-month mission: ~2 740 cycles), $\eta_{\text{dis}} = 0.95$.
>
> $E_{\text{bat}} = \dfrac{0.5 \times 0.60}{0.50 \times 0.95} = \dfrac{0.30}{0.475} = 0.63$ Wh
>
> With margin: the pair of 2.6 Ah 18650 cells (2S1P) used with the GomSpace P31u gives $2 \times 3.7 \times 2.6 \approx 19$ Wh, the smallest practical COTS option.
>
> **Cycle-count check:** 6 months at 15.5 orbits/day ≈ 2 840 eclipses. At 50 % DoD the NMC fit of §9.3.2 gives only ~2 300 cycles: **50 % DoD would fail**.
>
> **Actual operating DoD:** With a 19 Wh battery and 0.63 Wh per eclipse, actual DoD = 0.63/19 = **3.3 %** per eclipse, far below the shallowest DoD in the dataset; the fit, extrapolated, gives hundreds of thousands of cycles. **Pass.** **Battery degradation is negligible** over the 6-month mission.
>
> The 19 Wh battery holds about 30 times the energy one eclipse needs. This is common in 1U missions, where the smallest COTS battery available provides far more capacity than needed. The excess capacity gives ample margin and allows recovery from anomalies (multiple missed sunlit periods).

**Thermal: passive only.** UniSat-1 uses no heaters, no MLI and no active thermal control. This is justified by three factors:

1. **Low altitude (400 km):** Strong Earth IR flux (~240 W/m²) provides a warm floor, preventing extreme cold cases
2. **Short mission (6 months):** No long-term coating degradation to worry about
3. **Tolerant components:** COTS electronics typically operate from −20 °C to +60 °C; the 400 km LEO thermal environment stays within −10 °C to +45 °C for a 1U with standard aluminium/anodised surfaces

> **Quick thermal check — UniSat-1 cold case (transient)**
>
> Worst eclipse, all subsystems off except OBC (0.5 W internal dissipation):
> - Earth IR absorbed: $\varepsilon \times A_{\text{nadir}} \times q_{\text{IR}} = 0.85 \times 0.01 \times 240 = 2.04$ W
> - Internal dissipation: 0.5 W
> - Total heat in: 2.54 W
>
> Steady-state temperature (if the eclipse were infinite):
> $T_{\text{steady}} = \left(2.54 / (0.85 \times 5.67 \times 10^{-8} \times 0.045)\right)^{1/4} = 195$ K $= -78$ °C
>
> **This looks alarming**, but the eclipse is only 36 minutes, and the thermal mass prevents the satellite from reaching steady state.
>
> **Transient analysis:** Starting at $T_0 = +20$ °C (293 K) at eclipse entry:
>
> $Q_{\text{rad,out}} = 0.85 \times 5.67 \times 10^{-8} \times 0.045 \times 293^4 = 2.17 \times 10^{-9} \times 7.37 \times 10^{9} = 16.0$ W
>
> Net cooling: $16.0 - 2.54 = 13.5$ W
>
> Linear estimate: $\Delta T = \dfrac{Q_{\text{net}} \times t}{m \times c_p} = \dfrac{13.5 \times 36 \times 60}{1.0 \times 900} = \dfrac{29\,160}{900} = 32$ °C
>
> The linear estimate is conservative: as the satellite cools, the radiated power drops as $T^4$, so the actual cooling slows. A more accurate estimate gives $\Delta T \approx 20$–$25$ °C, resulting in a minimum temperature of about −5 to −10 °C.
>
> **Conclusion:** The 1U at 400 km reaches approximately −5 to −10 °C during the worst-case eclipse, starting from a warm sunlit entry. This is within COTS operating limits (−20 °C to +60 °C for most components) and within the battery discharge range. **No heaters needed.** The short eclipse and the strong Earth IR flux at 400 km make passive thermal control viable for a 1U mission.

---

## 9.6 Real mission examples

### 9.6.1 Planet SuperDove EPS

| Parameter | Value | Design rationale |
|-----------|-------|-----------------|
| Form factor | 3U, ~5–6 kg | Flock constellation; dispenser-compatible |
| SA configuration | Body-mounted + two deployable wings | ~25 W BOL (estimate) for imaging + X-band downlink |
| SA cells | Triple-junction GaAs | Standard space-grade, 29.5 % AM0 |
| Battery | Li-ion, ~20 Wh (2S2P 18650) | Supports ~3.5 W eclipse load for 35 min at < 20 % DoD |
| Bus voltage | Unregulated 7.2–8.4 V (2S) + regulated 3.3 V, 5 V | Standard CubeSat EPS architecture |
| Peak demand | ~18 W (imaging mode) | Multispectral imager + star tracker + reaction wheels + OBC |
| Orbit | 475–525 km SSO, ~94–95 min period | Sun-synchronous for consistent lighting |
| Eclipse | ~35 min max, ~3 W demand | OBC + AOCS only during eclipse; no imaging or downlink |
| Thermal | Body-mounted radiator panels + battery heater | Passive thermal control; battery heater for eclipse charging margin |

*[Source: form factor, mass, orbit and downlink band from Planet's PlanetScope documentation, USGS OFR 2021-1030-F and Devaraj et al., SSC 2017. Planet does not publish detailed EPS or thermal data: the solar-array power, battery, bus-voltage, demand, eclipse and thermal rows are illustrative estimates for a 3U Earth-observation CubeSat, not Planet specifications.]*

### 9.6.2 CAPSTONE thermal design

NASA's CAPSTONE (12U, about 25 kg, built on a commercial Tyvak/Terran Orbital 12U bus) operates in a near-rectilinear halo orbit (NRHO) around the Moon, passing roughly 1600 km from the lunar surface at perilune and about 70 000 km at apolune, with a period of about six and a half days. It carries a monopropellant hydrazine propulsion system. Its thermal design problem has little in common with that of LEO:

- Near perilune the spacecraft sees lunar infrared and albedo in addition to sunlight; for most of the orbit it sees only the Sun and deep space, so there is no Earth-infrared "warm floor"
- Shadow passages by the Earth or Moon are rare in the NRHO but, when they occur, can be much longer than a LEO eclipse
- The hydrazine lines and tank must be kept above the propellant freezing point (about 2 °C), which makes propulsion heaters a permanent power load
- MLI and heaters, rather than coatings alone, are therefore the baseline, the opposite of most LEO CubeSats (§9.4.7)

The published mission descriptions do not give CAPSTONE's heater powers or temperature limits, so the points above are design considerations drawn from the orbit rather than mission data.

*[Source: eoPortal, "CAPSTONE"; Advanced Space, "CAPSTONE" mission page]*

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| Solar cell physics | Triple-junction GaAs (InGaP/GaAs/Ge) achieves 28–30 % AM0; multi-junction stacking captures a broader solar spectrum |
| Temperature effects | Cells lose ~0.19 %/°C (relative); operating at 65 °C costs ~7 % power vs STC |
| Degradation | Radiation damage: $(1-\delta)^n$, $\delta \approx 2.5$ %/yr LEO; cover glass mitigates proton/electron damage |
| EPS architecture | MPPT + regulated bus is the CubeSat standard; MPPT extracts 10–15 % more power than DET |
| SA sizing | $P_{\text{SA,EOL}} = (P_{\text{sun}} t_{\text{sun}}/\eta_{\text{sun}} + P_{\text{ecl}} t_{\text{ecl}}/\eta_{\text{ecl}})/t_{\text{sun}}$; derate for degradation $L_d$ and temperature $L_T$ |
| SA area | $A = P_{\text{BOL}} / (\eta_{\text{cell}} \cdot S \cdot \cos\theta \cdot f_{\text{pack}} \cdot f_{\text{cover}})$; θ from the array geometry and the orbit β-angle |
| Battery chemistry | Li-ion (LCO/NMC): 150–200 Wh/kg packaged; 3.0–4.2 V per cell; CC–CV charging |
| Battery sizing | $E = P_{\text{ecl}} \cdot t_{\text{ecl}} / (\text{DoD} \cdot \eta_{\text{dis}})$; DoD 10–15 % (NMC/NCA) for multi-year LEO, set by cycle life |
| Battery failure modes | Thermal runaway (overcharge), lithium plating (cold charge), capacity imbalance (series cells) |
| SA power reference | Body-mounted: 2–20 W; single deployable: 4–55 W; dual deployable: 25–100 W (1U–12U, §9.2.1) |
| Thermal physics | No convection in vacuum; radiation ($\varepsilon \sigma T^4$) is the only mechanism for heat rejection |
| Thermal balance | $Q_{\text{in}} = Q_{\text{out}}$; solve for $T = (Q/\varepsilon\sigma A)^{1/4}$ (single node); multi-node for real design |
| $\alpha_s/\varepsilon$ ratio | Low ratio = cold surface (radiator); high ratio = warm surface (insulation) |
| MLI construction | VDA Kapton outer + 10–20 DAM layers + Dacron spacers; $\varepsilon_{\text{eff}} = 0.01$–$0.03$ |
| Heater sizing | $P_{\text{heater}} = \varepsilon\sigma A T_{\text{min}}^4 - Q_{\text{env}} - Q_{\text{int}}$; Kapton foil heaters, thermostat control |
| Thermal margins | Book convention: ±5 °C operating, ±10 °C acceptance, ±15 °C qualification; proto-flight TVAC at predicted ±10 °C (GSFC-STD-7000B §2.6) |
| Transient effects | Thermal mass ($mc_p$) prevents reaching steady state during short eclipses; a 1U at 400 km cools ~20–25 °C in a 36-min eclipse |

## Problems

1. **Array sizing.** A 3U Earth-observation CubeSat in a 550 km Sun-synchronous orbit (compute $T$, $t_{\text{sun}}$ and $t_{\text{ecl}}$ at β = 0 using Chapter 7) has a peak sunlit demand of 12 W and an eclipse load of 4 W. Size the solar array for a 4-year mission with cells at 70 °C and an effective Sun angle of 25°, showing all five steps. What array area and mass result?

2. **Path efficiency sensitivity.** Repeat the EOSat-3U worked example of §9.2 with the lumped $\eta_{\text{ecl}} = 0.90$ in place of 0.786, and with $\eta_{\text{sun}} = 1$ (no daytime regulator loss). By what percentage does the required BOL power change in each case? Which assumption would you accept at Phase A, and why?

3. **Sun angle and β.** For the EOSat-3U orbit (10:30 LTAN, assume β between 20° and 30° through the year), compare the orbit-averaged $\cos\theta$ of (a) a side-mounted panel whose normal is perpendicular to the orbit plane and (b) the zenith face. Which mounting gives more energy per orbit, and how does the answer change for a dawn–dusk (β ≈ 85°) orbit?

4. **Battery sizing and cycle life.** Size the battery for the spacecraft of Problem 1 at 20 % and 35 % DoD. For each, compute the number of eclipse cycles over 4 years and check against the cycle-life table. Which DoD would you choose, and what battery mass does it imply at 170 Wh/kg?

5. **Orbit-average closure.** Using the mode table of Chapter 8 Table 8.5 and the duty cycles of §8.4.4, confirm the orbit-average demand of 6.01 W. Then compute the orbit-average power the array of §9.2 actually delivers (BOL power × sunlit fraction × $\eta_{\text{sun}}$) and show whether the orbit-energy balance closes at BOL and at EOL.

6. **Hot-case screening.** Repeat the single-node hot-case calculation of §9.4.11 for a spacecraft whose zenith face is white-painted structure ($\alpha_s = 0.30$ EOL, $\varepsilon = 0.90$) instead of solar cells, with the array moved to a deployable wing that is thermally decoupled from the bus. What single-node temperature results, and what does the comparison tell you about where the array should be mounted from a thermal point of view?

7. **Transient cooling.** Integrate the eclipse cool-down of §9.4.11 numerically (time steps of 2 minutes, recomputing $Q_{\text{out}}$ at each step) and compare the result with the 6.9 °C linear estimate. Then repeat for the 1U UniSat-1 case and compare with the 20–25 °C quoted in §9.5.

8. **Heater sizing.** A battery pack of 0.15 kg (effective $c_p = 1000$ J/kg/K) is wrapped in MLI with $\varepsilon_{\text{eff}} = 0.03$ and radiating area 0.01 m², and enters eclipse at +15 °C. Estimate its cool-down over 36 minutes with no heater, and size a thermostat-controlled heater that holds it above 0 °C. What fraction of the eclipse energy budget of §9.3 does the heater consume?

9. **ECSS margins.** The predicted temperature range for a star tracker is −18 °C to +48 °C and its operating limits are −30 °C to +60 °C. Check the operating margin, state the acceptance and qualification test temperatures, and decide whether the design passes. If the qualification limit of the unit is +60 °C, what must change?

10. **UniSat-1 trade.** Suppose UniSat-1 adds a single deployable 1U panel (0.01 m², $\theta$ ≈ 30° average). Recompute the orbit-average power available and the margin. Then list the three new interfaces (Chapter 8 §8.3) and the one new failure mode the panel introduces, and argue whether the extra 1 W is worth it for a magnetometer mission.

## References

1. Wertz, J. R., Everett, D. F. & Puschell, J. J. (eds.), *Space Mission Engineering: The New SMAD*, Microcosm Press, 2011, §21.2 (Power) and §22.2 (Thermal Control). Further reading. [https://search.worldcat.org/oclc/747731146](https://search.worldcat.org/oclc/747731146)
2. ECSS, *Electrical and Electronic* (ECSS-E-ST-20C Rev.2), ESA-ESTEC, 2022. [https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/](https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/)
3. ECSS, *Thermal Control General Requirements* (ECSS-E-ST-31C), ESA-ESTEC, 2008. [https://ecss.nl/standard/ecss-e-st-31c-thermal-control/](https://ecss.nl/standard/ecss-e-st-31c-thermal-control/)
4. Patel, M. R., *Spacecraft Power Systems*, CRC Press, 2004 (©2005), Ch. 3–8. Further reading. [https://doi.org/10.1201/9781420038217](https://doi.org/10.1201/9781420038217)
5. Gilmore, D. G. (ed.), *Spacecraft Thermal Control Handbook, Vol. I: Fundamental Technologies*, 2nd ed., Aerospace Press / AIAA, 2002. Further reading. [https://doi.org/10.2514/4.989117](https://doi.org/10.2514/4.989117)
6. Donabedian, M. (ed.), *Spacecraft Thermal Control Handbook, Vol. II: Cryogenics*, Aerospace Press / AIAA, 2003. Further reading. [https://doi.org/10.2514/4.989148](https://doi.org/10.2514/4.989148)
7. Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology* (NASA/TP−20260003140), NASA Ames Research Center, 2026, Ch. 3 (Power) and Ch. 7 (Thermal Control) (a US government work). [https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf](https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf)
8. Kopp, G. & Lean, J. L., "A new, lower value of total solar irradiance: Evidence and climate significance," *Geophys. Res. Lett.* 38, L01706, 2011. [https://doi.org/10.1029/2010GL045777](https://doi.org/10.1029/2010GL045777)
9. Green, M. A. et al., "Solar cell efficiency tables (version 62)," *Progress in Photovoltaics* 31(7), 651–663, 2023. [https://doi.org/10.1002/pip.3726](https://doi.org/10.1002/pip.3726)
10. USGS, *System Characterization Report on Planet's SuperDove* (Open-File Report 2021-1030-F), U.S. Geological Survey, 2021. [https://doi.org/10.3133/ofr20211030F](https://doi.org/10.3133/ofr20211030F)
11. eoPortal, *CAPSTONE* (satellite mission page), ESA eoPortal. [https://eoportal.org/satellite-missions/capstone](https://eoportal.org/satellite-missions/capstone)
12. ECSS, *Testing* (ECSS-E-ST-10-03C Rev.1), ESA-ESTEC, 2022, Tables 5-2 and 5-4. [https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/](https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/)
13. NASA GSFC, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects* (GSFC-STD-7000B), NASA Goddard Space Flight Center, 2021, §2.6. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000)
14. eoPortal, *ASTERIA* (satellite mission page), ESA eoPortal. [https://www.eoportal.org/satellite-missions/asteria](https://www.eoportal.org/satellite-missions/asteria)
15. Planet, *PlanetScope* (product documentation), Planet Labs PBC. [https://docs.planet.com/data/imagery/planetscope/](https://docs.planet.com/data/imagery/planetscope/)
16. Devaraj, K. et al., "Dove High Speed Downlink System," *Small Satellite Conference*, Utah State University, 2017. [https://digitalcommons.usu.edu/smallsat/2017/TS7AdvTech2/8/](https://digitalcommons.usu.edu/smallsat/2017/TS7AdvTech2/8/)
17. Advanced Space, *CAPSTONE* (mission page), Advanced Space LLC. [https://advancedspace.com/capstone/](https://advancedspace.com/capstone/)
18. Henninger, J. H., *Solar Absorptance and Thermal Emittance of Some Common Spacecraft Thermal-Control Coatings* (NASA RP-1121), NASA Goddard Space Flight Center, 1984 (a US government work). [https://ntrs.nasa.gov/citations/19840015630](https://ntrs.nasa.gov/citations/19840015630)
19. Preger, Y., Barkholtz, H. M., Fresquez, A., Campbell, D. L., Juba, B. W., Romàn-Kustas, J., Ferreira, S. R. & Chalamala, B., "Degradation of Commercial Lithium-Ion Cells as a Function of Chemistry and Cycling Conditions," *J. Electrochem. Soc.* 167, 120532, 2020 (open access; data at batteryarchive.org). [https://doi.org/10.1149/1945-7111/abae37](https://doi.org/10.1149/1945-7111/abae37)
20. GomSpace, *NanoPower BP4* (datasheet DS 1013024, rev. 3.1, 2023) and *NanoPower 18650 Li-ion cell* (gs-ds-nanopower-battery rev. 1.7, 2018), GomSpace A/S (representative examples). [https://gomspace.com/shop/subsystems/power/nanopower-bp4.aspx](https://gomspace.com/shop/subsystems/power/nanopower-bp4.aspx)
21. Rojas, J. J., Takashi, Y. & Cho, M., "A Lean Satellite Electrical Power System with Direct Energy Transfer and Bus Voltage Regulation Based on a Bi-Directional Buck Converter," *Aerospace* 7(7), 94, 2020 (open access, CC BY). [https://doi.org/10.3390/aerospace7070094](https://doi.org/10.3390/aerospace7070094)
22. Rauschenbach, H. S., *Solar Cell Array Design Handbook, Vol. 1* (JPL SP 43-38, NASA-CR-149364), Jet Propulsion Laboratory, 1976. [https://ntrs.nasa.gov/citations/19770007250](https://ntrs.nasa.gov/citations/19770007250)
23. Anderson, B. J., Justus, C. G. & Batts, G. W., *Guidelines for the Selection of Near-Earth Thermal Environment Parameters for Spacecraft Design* (NASA/TM-2001-211221), NASA Marshall Space Flight Center, 2001 (a US government work). [https://ntrs.nasa.gov/citations/20020004360](https://ntrs.nasa.gov/citations/20020004360)
