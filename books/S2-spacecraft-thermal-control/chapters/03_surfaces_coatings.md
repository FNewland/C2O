# Chapter 3 — Surfaces: absorptance, emittance and coatings

> **Recommended background.** Chapter 2 (the solar and terrestrial spectra, and the absorbed fluxes on a face). The open sources are Henninger's measured coating properties (NASA RP-1121), Kauder's GSFC coatings handbook (NASA/TP-2005-212792), ECSS-E-HB-31-01 Part 6 on thermal control surfaces, ECSS-Q-ST-70-09C on measuring thermo-optical properties, the solar-cell datasheets of AZUR SPACE and Spectrolab, and the CubeSat Design Specification for outgassing limits.

The outer surface of a spacecraft is its main passive thermal control. Two numbers describe a surface for thermal purposes: how much sunlight it absorbs and how well it emits in the infrared. Because those two numbers are set by different parts of the spectrum, a surface can be chosen to be cold in sunlight (white paint), hot in sunlight (black paint, polished metal) or nearly isolated from the radiation environment (low-emittance metal, the outer layer of insulation). This chapter defines the properties, derives the equilibrium temperature of a surface from them, describes the coatings small spacecraft use, shows how solar cells behave as a thermal surface, explains how the properties change in orbit and how they are measured, and applies all of it to EOSAT-1's faces and deployable wings.

## Learning outcomes

By the end of this chapter you will be able to:

1. Define spectral, hemispherical and normal absorptance and emittance, state Kirchhoff's law and the grey-body approximation, and compute a solar-weighted absorptance from spectral data.
2. Compute a plate's equilibrium temperature from its α/ε and the absorbed environment, and choose coatings for radiators, insulators and structure.
3. Account for the electricity a solar cell removes from the sunlight it absorbs.
4. Explain degradation by ultraviolet light, atomic oxygen and contamination, and choose beginning-of-life or end-of-life properties for each design case.
5. Describe how absorptance and emittance are measured.

---

## 3.1 Radiative properties of real surfaces

### 3.1.1 Spectral and total properties; Kirchhoff's law

A blackbody at temperature $T$ emits the Planck spectrum $E_{b\lambda}(T)$ (Chapter 2), whose integral over wavelength is $\sigma T^4$. A real surface emits less. Its **spectral directional emittance** $\varepsilon_\lambda(\lambda, \theta, T)$ is the ratio of its emitted radiance at wavelength λ in direction θ from the normal to the blackbody's. Averaging over directions (weighting by cos θ over the hemisphere) gives the spectral hemispherical emittance $\varepsilon_\lambda(\lambda, T)$, and averaging that over the blackbody spectrum at the surface's own temperature gives the **total hemispherical emittance**

$$
\varepsilon(T) = \frac{\int_0^\infty \varepsilon_\lambda(\lambda, T)\, E_{b\lambda}(\lambda, T)\, d\lambda}{\sigma T^4}
$$

which is the ε in every radiation term of this book. The **normal emittance** $\varepsilon_n$ is the same average for emission along the normal only; it is what a simple portable emissometer measures, and it differs from the hemispherical value by a few per cent (lower for metals, higher for most paints, because their directional emittance falls at grazing angles).

Absorption is defined the same way, but weighted by the spectrum of the incoming radiation. The **solar absorptance** is

$$
\alpha_s = \frac{\int_0^\infty \alpha_\lambda(\lambda)\, E_{s\lambda}(\lambda)\, d\lambda}{\int_0^\infty E_{s\lambda}(\lambda)\, d\lambda}
$$

with $E_{s\lambda}$ the extraterrestrial solar spectrum (AM0, [NREL-E490]). For an opaque surface the absorptance and reflectance add to one at each wavelength, $\alpha_\lambda = 1 - \rho_\lambda$, so $\alpha_s$ is usually computed from a measured spectral reflectance.

**Kirchhoff's law** links the two properties. A surface in equilibrium inside an isothermal enclosure must absorb and emit equally at each wavelength and direction, or energy would flow spontaneously between surfaces at the same temperature. Hence

$$
\varepsilon_\lambda(\lambda, \theta) = \alpha_\lambda(\lambda, \theta)
$$

for every wavelength and direction. The law holds spectrally and directionally without conditions. It does **not** say that the total emittance equals the total solar absorptance, because the two totals are averages of the same spectral curve over two different spectra: the 5772 K solar spectrum, almost all below 4 µm, and a spacecraft-temperature blackbody, almost all above 4 µm (Chapter 2: 99.02 % and 99.85 % respectively). A surface whose $\alpha_\lambda$ is low in the visible and near infrared and high in the thermal infrared has a low $\alpha_s$ and a high ε; white paints are built this way.

A **grey** surface has a spectral emittance independent of wavelength, so that α = ε for any incoming spectrum. No real coating is grey across both bands, but most are close to grey within each band. The standard spacecraft approximation, used throughout this book, treats every surface as grey and diffuse within the infrared band (property ε, for exchange with other spacecraft surfaces and the Earth) and separately within the solar band (property α, for direct sunlight and albedo). Absorbed albedo therefore uses α, because albedo is reflected sunlight with nearly the solar spectrum; absorbed Earth infrared uses ε. Radiative exchange between two spacecraft surfaces uses ε for both, because both emit at temperatures near 300 K.

### 3.1.2 Solar absorptance and infrared emittance as separate design variables

Figure 3.1 shows idealised step spectra for three surface types, to illustrate how the two band averages come apart. The curves are schematic: real spectra are smooth and have absorption features, and this chapter's problems use measured values.

![Figure 3.1](figures/out/fig_S2_03_1_spectral.png)

**Figure 3.1** — Idealised spectral reflectance of a white paint, polished aluminium and a black paint, against the normalised solar (5772 K) and 290 K blackbody spectra. The step spectra are schematic; the α and ε in the legend are their band averages computed in the figure script (white 0.22/0.92, aluminium 0.09/0.04, black 0.95/0.95).
*[Source: schematic spectra; Planck weighting in `figures/scripts/fig_S2_03_1_spectral.py`.]*

A white paint such as Z-93 (zinc oxide pigment in a potassium silicate binder) reflects strongly between the ultraviolet absorption edge of its pigment near 0.38 µm and about 2.5 µm, and absorbs strongly beyond, where the binder and pigment have lattice absorption bands. It has α ≈ 0.17 and ε ≈ 0.92 [RP-1121]. Polished aluminium reflects strongly everywhere, so both properties are low, with α somewhat higher than ε because metals absorb more at short wavelengths. A black paint absorbs everywhere. The designer can therefore choose α and ε nearly independently from a catalogue of coatings, and Henninger's measured table of common coatings is the open reference for that catalogue [RP-1121].

---

## 3.2 Equilibrium temperature of a surface

### 3.2.1 Flat plate in sun, insulated back

Consider a thin flat plate in sunlight, its front face at angle θ to the Sun, its back perfectly insulated, with no Earth in view. In steady state the absorbed sunlight equals the emission from the front face:

$$
\alpha S A \cos\theta = \varepsilon \sigma A T^4
$$

so

$$
T = \left( \frac{\alpha}{\varepsilon} \frac{S \cos\theta}{\sigma} \right)^{1/4}
$$

The temperature depends on the ratio α/ε only, through its fourth root. Three limiting cases check the expression: as α → 0 the plate absorbs nothing and $T$ → 0; as ε → 0 it cannot emit and $T$ → ∞; and at α/ε = 1 with normal incidence $T = (S/\sigma)^{1/4}$ = 393.6 K, +120.46 °C (`analysis/ch03_face_properties.py`). To hold a Sun-normal plate at +20 °C the ratio must be

$$
\frac{\alpha}{\varepsilon} = \frac{\sigma T^4}{S} = 0.3077
$$

A white paint at α/ε = 0.185 in the same position equilibrates at −15.1 °C; an unloaded solar cell at 0.91/0.85 = 1.071 at +127.2 °C.

A plate facing nadir sees no direct Sun at the sub-solar point but receives albedo and Earth infrared. With the flat-plate Earth view factor $F$ = 0.8565 at 513 km (Chapter 2):

$$
\varepsilon \sigma T^4 = F \left( \alpha S a + \varepsilon q_{IR} \right) \quad\Rightarrow\quad T = \left[ \frac{F}{\sigma}\left( \frac{\alpha}{\varepsilon} S a + q_{IR} \right) \right]^{1/4}
$$

which again depends on α/ε alone. A Z-93 plate at the sub-solar point equilibrates at −11.0 °C; an unloaded cell surface at +44.5 °C. Figure 3.2 plots both cases with EOSAT-1's coatings marked.

![Figure 3.2](figures/out/fig_S2_03_2_alpha_eps.png)

**Figure 3.2** — Equilibrium temperature of a thin plate with an insulated back against α/ε: Sun-normal at 1361 W/m² (upper curve) and nadir-facing at the sub-solar point at 513 km with albedo 0.30 and OLR 237 W/m² (lower curve). Points mark EOSAT-1's coatings, including the effective ratio of cells delivering power.
*[Source: `analysis/ch03_face_properties.py`; coating values from `subsystems/tcs.yaml` and RP-1121.]*

The orbit average matters more than the sub-solar extreme for a radiator. Integrating the albedo, Earth-infrared and the small terminator sunlight terms around EOSAT-1's orbit (Chapter 2's routine), a 1 m² Z-93 plate facing nadir absorbs 209.4 W/m² on average at β = −31.2° and equilibrates at −21.4 °C, insulated at the back. At +20 °C the same plate would emit 175.8 W/m² more than it absorbs: that is its **net rejection capacity** at +20 °C, the number Chapter 8 starts from when sizing a radiator.

### 3.2.2 Two-sided plates and deployable arrays

A plate that radiates from both faces, such as a deployable solar array, has front and back properties $(\alpha_f, \varepsilon_f)$ and $(\alpha_b, \varepsilon_b)$. In steady state with no conduction to the spacecraft,

$$
Q_{abs,f} + Q_{abs,b} = (\varepsilon_f + \varepsilon_b)\, \sigma A T^4
$$

where each side's absorbed heat includes the direct Sun (only on the side that faces it), albedo and Earth infrared through that side's own Earth view factor, minus any electrical power extracted. The back face does not have to see the Sun to matter: a high back emittance doubles the radiating area and lowers the sunlit temperature, and in eclipse both faces radiate and the plate cools fast. With a heat capacity $C$ the transient is

$$
C \frac{dT}{dt} = Q_{abs}(t) - (\varepsilon_f + \varepsilon_b)\sigma A T^4 + G_h (T_{bus} - T)
$$

with $G_h$ the hinge conductance to the bus. In eclipse with no absorbed heat and no hinge, the equation integrates exactly:

$$
\frac{1}{T^3} - \frac{1}{T_0^3} = \frac{3 (\varepsilon_f + \varepsilon_b)\sigma A}{C}\, t
$$

which is the check used in Worked example 3.3. A thin array has a small heat capacity per unit area, so it cools a long way in a 34-minute eclipse; its temperature swing is the largest on the spacecraft, and its cold extreme is usually set by the eclipse and Earth infrared, its hot extreme by the incidence of the Sun and the electrical extraction.

---

## 3.3 Coatings used on small spacecraft

### 3.3.1 White and black paints, anodise, metallised tapes, OSRs

**White paints.** Inorganic whites such as Z-93 (zinc oxide in potassium silicate) and its successors combine low α (0.14 to 0.20) with high ε (about 0.9) and are the classic radiator coating; Henninger's measurements give Z-93 α 0.17 and ε 0.92, and the silicone-based S13G α 0.20 and ε 0.90 [RP-1121]. Organic-binder whites are easier to apply but degrade faster under ultraviolet light (§3.4). EOSAT-1 uses Z-93 on all non-cell areas of its body and on 85 % of the −Z imager radiator (`subsystems/tcs.yaml`).

**Black paints.** Used where an optical instrument needs low stray light, or where a surface should exchange heat strongly by radiation (inside an electronics box, on an internal radiator). EOSAT-1's aperture and baffle area on the −Z face is modelled at α 0.90, ε 0.88, a black paint in the class Henninger measured [RP-1121].

**Anodised aluminium.** Anodising grows an oxide layer whose thickness controls ε (thin layers give 0.1 to 0.3, thick hard anodise 0.7 to 0.9) while α stays moderate for clear anodise or rises towards 0.6 to 0.9 for black anodise. The CubeSat Design Specification requires hard-anodised rails on the dispenser contact surfaces [CDS-14.1 §2.2.13] for wear resistance; thermally, their high ε means they radiate well.

**Metallised tapes and films.** Aluminised or silvered polymer tapes give low ε (0.03 to 0.05 for bare metal) or, when the polymer is on the outside, a second-surface mirror with low α and moderate-to-high ε. Low-ε tapes are used inside a spacecraft to decouple a unit radiatively from its surroundings, as EOSAT-1's model does with the vapour-deposited aluminium on the back of its imager radiator (`tcs.yaml`, internal coupling 0.003 m²; Chapter 4 examines what emittance that value implies).

**Optical solar reflectors (OSRs).** A second-surface mirror of silvered quartz or ceria-doped glass reaches α near 0.06 to 0.1 with ε near 0.8, the lowest α/ε of any practical coating and the most stable in orbit. OSRs are heavy and brittle and are used on large spacecraft radiators more than on CubeSats.

The choice for a face follows from what it must do. A radiator wants low α/ε and high ε, so that it rejects as much as possible per square metre and absorbs little albedo and sunlight. A face that should run warm with little power (a battery wall on a cold side) can use a higher α/ε. A surface that should exchange as little as possible with its surroundings in any direction wants low ε, whatever its α.

### 3.3.2 Solar cells as a thermal surface: cell absorptance and electrical extraction

A triple-junction cell under its coverglass absorbs most of the incident sunlight: the AZUR SPACE 3G30-Advanced datasheet states an absorptance of at most 0.91 with a 100 µm anti-reflection-coated coverglass [AZUR-3G30A], and the Spectrolab ITJ datasheet gives 0.92 absorptance and 0.85 normal emittance with a ceria-doped microsheet cover [SPECTROLAB-ITJ]. The emittance is that of the glass cover, which is a good infrared emitter. EOSAT-1's configuration uses α 0.91 and ε 0.85 for its cells (`tcs.yaml`).

While the cell is delivering power, part of the absorbed sunlight leaves as electricity. The energy balance of a cell area $A_c$ at normal incidence is

$$
\alpha S A_c = P_{el} + Q_{heat}
$$

so the heat that stays in the cell is $(\alpha - P_{el}/(S A_c))\, S A_c$. The cell behaves thermally as a surface of **effective absorptance**

$$
\alpha_{eff} = \alpha - \eta_{el}, \qquad \eta_{el} = \frac{P_{el}}{S A_c}
$$

where $\eta_{el}$ is the operating electrical efficiency at the cell's actual temperature, including packing, mismatch and wiring losses up to the point where the power leaves the panel. The electricity reappears as heat in the loads, inside the body, so the extraction moves heat from the outside of the spacecraft to the inside: a thermal model that subtracts it from the panels must add it to the internal dissipation, which EOSAT-1's model does because its dissipation map is fed by the power the EPS actually delivers (THERMAL_MODEL.md §1).

An open-circuit cell, one whose array is disconnected or whose power the regulator is not drawing, has the full α. A failure of the peak-power tracker, a battery at full charge with the array shunted, or a deliberately disconnected string all raise the panel temperature, which a thermal analysis must cover as a case (Problem 3.4).

### 3.3.3 Area-weighted properties of a mixed face

A body face is rarely one coating. If a face of area $A$ is covered by coatings $k$ in fractions $f_k$, and the face is isothermal, the absorbed solar and albedo heat is $\sum_k \alpha_k f_k A$ times the incident flux and the emission is $\sum_k \varepsilon_k f_k A\, \sigma T^4$. Both are linear in the fractions, so the face behaves exactly as a single surface with

$$
\bar{\alpha} = \sum_k f_k \alpha_k, \qquad \bar{\varepsilon} = \sum_k f_k \varepsilon_k
$$

The weighting is exact only for an isothermal face. If the cells and the white areas sit on separate substrates with poor conduction between them they run at different temperatures, and the face should be two nodes.

### 3.3.4 Worked example 3.1: EOSAT-1's face properties

**Inputs.** Coating fractions and properties per face from `subsystems/tcs.yaml` `network.surfaces`: cells α 0.91, ε 0.85; Z-93 α 0.17, ε 0.92; black α 0.90, ε 0.88; bare PCB (wing back and the non-cell part of the wing front) α 0.75, ε 0.85. Face areas from the 6U envelope.

**Method.** Area weighting, §3.3.3. Compare with the table in the design note (`docs/plan_2026-11/THERMAL_MODEL.md` §3). Script `analysis/ch03_face_properties.py`.

**Result.** Table 3.1.

**Table 3.1** — Area-weighted solar absorptance and infrared emittance of EOSAT-1's external surfaces, with the effective absorptance of the cell faces while delivering power at beginning of life.

| Surface | Area (m²) | Cell share | ᾱ | ε̄ | ᾱ/ε̄ | Design note | ᾱ_eff, loaded | ᾱ_eff/ε̄ |
|---|---|---|---|---|---|---|---|---|
| ±X | 0.0827 | 0.73 | 0.7102 | 0.8689 | 0.817 | 0.71 / 0.87 | 0.554 | 0.638 |
| ±Y | 0.0366 | 0.82 | 0.7768 | 0.8626 | 0.901 | 0.78 / 0.86 | 0.601 | 0.697 |
| +Z | 0.0226 | 0.80 | 0.7620 | 0.8640 | 0.882 | 0.76 / 0.86 | 0.591 | 0.684 |
| −Z radiator | 0.0226 | 0 | 0.2795 | 0.9140 | 0.306 | 0.28 / 0.91 | n/a | n/a |
| Wing front | 0.143 | 0.84 | 0.8844 | 0.8500 | 1.040 | 0.88 / 0.85 | 0.705 | 0.829 |
| Wing back | 0.143 | 0 | 0.7500 | 0.8500 | 0.882 | 0.75 / 0.85 | n/a | n/a |

*[Source: `subsystems/tcs.yaml`; `analysis/ch03_face_properties.py`.]*

**Sanity check.** Every weighted value rounds to the design note's table. The −Z radiator's α/ε of 0.306 is 0.0019 below the 0.3077 that holds a Sun-normal plate at +20 °C, a coincidence that says the radiator would stay near room temperature even if the Sun shone squarely on it, which it does not in the nominal attitude.

### 3.3.5 Worked example 3.2: electrical extraction from the cells

**Inputs.** EOSAT-1's cell efficiency 0.295 and loss stack (`eps.yaml`): inherent degradation 0.85; temperature coefficient −0.0020 per kelvin from a reference of 28 °C at the configured sunlit array temperature of 65 °C; a 0.97 factor; harness efficiency 0.95; annual degradation 2.75 % over a three-year design life.

**Method.** The delivered power per square metre of cell at normal incidence and 1361 W/m² is

$$
K = S\, \eta_{cell}\, k_{inh}\, \left[1 + \gamma (T_{arr} - T_{ref})\right]\, k_{0.97}\, \eta_{harness}
$$

and $\eta_{el} = K/S$. The power leaving the cells themselves, before the 0.97 factor and the harness, is $K/(0.97 \times 0.95)$. Script `analysis/ch03_face_properties.py`.

**Result.** The temperature factor is 0.926 and $K$ = 291.2 W/m² at beginning of life (the comment in `eps.yaml` rounds it to 292 W/m²), 267.2 W/m² at end of life. The effective absorptance drop is $K/S$ = 0.2140 at beginning of life and 0.1963 at end of life, so a loaded cell has α_eff = 0.6960 at beginning and 0.7137 at end of life. Counting the power at the cell terminals instead, 316.0 W/m², the drop is 0.2322 and α_eff = 0.6778. The share of absorbed sunlight that leaves as delivered electricity is 0.2140/0.91 = 0.235, which is the "about a fifth" stated in the EOSAT-1 TCS manual (`manual/03_tcs.md` §2.3). For whole faces the extraction scales with the cell share: the ±X faces drop from ᾱ 0.710 to 0.554 (Table 3.1).

Which value of $K$ belongs in a panel's thermal balance depends on where the losses dissipate. Packing and mismatch losses are heat in the panel; the harness and regulator losses are heat in the body. The simulator subtracts the delivered $K$, which leaves the harness and regulator losses on the panel, a choice that overstates panel heat by 0.0182 in α_eff (0.2322 − 0.2140) and understates body heat by the same amount of power. For EOSAT-1 that is 0.29 W on each ±X face at the orbit average (`analysis/ch03_face_properties.py`), small next to the other uncertainties.

**Sanity check.** $K$ recomputed from the factors equals the loss-stack value (291.2 W/m²) to the digit, and the array's beginning-of-life output, 2 × 0.120 m² × 291.2 W/m² = 69.9 W from the two wings at normal incidence, matches the 70.1 W the `eps.yaml` comment compares with a published 72 W rating for this class of array.

The simulator itself still computes the array's electrical output with a fixed cell temperature of 65 °C (`eps.yaml` `array_temp_sunlit_c`), rather than with the panel and wing temperatures its own thermal network produces. Worked example 3.3 shows that the wings run cooler than that on average, so the power model is slightly pessimistic. S3, *Power Systems*, owns that coupling; this chapter records it as a simulator simplification.

---

## 3.4 Degradation in orbit

### 3.4.1 Mechanisms and data

Surface properties change in orbit, and nearly always in the direction of higher solar absorptance. The infrared emittance of paints and glasses is stable; the solar absorptance rises [HB31-P6]. The main mechanisms are:

- **Ultraviolet radiation.** Solar ultraviolet creates colour centres in pigments and breaks bonds in organic binders, darkening white coatings. Inorganic whites with silicate binders are the most stable; organic whites degrade fastest.
- **Charged particles.** Trapped electrons and protons produce similar damage in pigments and in the cerium-free glasses used on some cells, which is why space-grade coverglass is ceria-doped.
- **Atomic oxygen.** In low Earth orbit the dominant species at 500 km is atomic oxygen, striking ram-facing surfaces at orbital speed. It erodes organic materials (polyimide films, organic binders, adhesives) and can roughen or remove thin films. D3, *Space Environment*, computes EOSAT-1's fluence; the +X face is the ram face in the nominal attitude.
- **Contamination.** Material outgassed from the spacecraft itself, or deposited by thrusters, condenses on cold surfaces and is darkened by ultraviolet into a film that absorbs sunlight. A thin film on a radiator can raise α by several hundredths. Contamination control (§3.5) is the only defence.

The data for each coating come from ground irradiation tests and from flight experiments; Kauder's handbook compiles the GSFC measurements [TP-2005-212792], and ECSS-E-HB-31-01 Part 6 discusses the mechanisms and coating selection [HB31-P6].

### 3.4.2 BOL for cold cases, EOL for hot cases

Because degradation raises absorptance, the beginning-of-life (BOL) properties give the coldest temperatures and the end-of-life (EOL) properties the hottest. The cold design case uses BOL properties and the hot design case EOL properties. Extension X3 records the policy for EOSAT-1: Z-93 areas, including the −Z radiator, degrade by $\Delta\alpha$ over the three-year design life, while ε is unchanged; the cells, under ceria-doped glass, keep their properties [EXTENSION X3]. The value of $\Delta\alpha$ for Z-93 after three years at 513 km is to be taken from Kauder's tables [TP-2005-212792]. That table had not been read when this chapter was drafted, so the worked example brackets the value instead of quoting one.

### 3.4.3 Worked example 3.4: end-of-life sensitivity of the −Z radiator and the body

**Inputs.** The faces of Table 3.1 with every Z-93 α raised by $\Delta\alpha$ = 0.02, 0.05 and 0.10 [ASSUMPTION: bracket pending the TP-2005-212792 value, X3]; nominal environment at β = −31.2°; an isolated −Z radiator carrying the imager's 2.4 W idle dissipation (`eps.yaml` payload idle) with no conduction to the bus, as a simplified island; the single-node body with 23.7 W internal dissipation (NUMBERS H4). Script `analysis/ch03_face_properties.py`.

**Method.** Recompute the orbit-average absorbed heat with the shifted properties, then the steady temperatures $T = ((Q_{env} + P)/(\sigma \bar{\varepsilon} A))^{1/4}$.

**Result.** Table 3.2.

**Table 3.2** — End-of-life sensitivity to the solar absorptance of Z-93 (β = −31.2°, nominal environment).

| Δα of Z-93 | −Z ᾱ | ΔQ −Z (W) | ΔT isolated radiator (K) | ΔQ body (W) | ΔT body (K) |
|---|---|---|---|---|---|
| 0.02 | 0.2965 | 0.0513 | 0.485 | 0.417 | 0.338 |
| 0.05 | 0.3220 | 0.1282 | 1.208 | 1.044 | 0.843 |
| 0.10 | 0.3645 | 0.2563 | 2.402 | 2.087 | 1.678 |

The baseline isolated radiator sits at +9.1 °C and the body at +7.1 °C. *[Source: `analysis/ch03_face_properties.py`.]*

The radiator moves by about 0.24 K per hundredth of $\Delta\alpha$, because its absorbed heat is dominated by Earth infrared, which depends on ε, and only the albedo and terminator-sunlight terms depend on α. The body moves by about 0.17 K per hundredth: most of its α comes from cells, which do not degrade in this model, and only 27 % of the ±X faces and 18 to 20 % of the ±Y and +Z faces are white. The EOL effect on EOSAT-1 is therefore modest, of order 1 K for a plausible $\Delta\alpha$ of 0.05, which is one reason the spacecraft can fly without OSRs. It is not negligible for the imager, whose hot imaging case already has only 2.1 K of margin against its pre-correlation band (Chapter 1); Chapter 11 carries the EOL shift into the hot case.

**Sanity check.** The body shift agrees with the linearised estimate $\Delta T = \Delta Q / (4\sigma \bar{\varepsilon} A T^3)$ to within 1 % (0.339, 0.847 and 1.693 K against 0.338, 0.843 and 1.678 K), the residual growing with $\Delta\alpha$ as the linearisation should. The isolated-radiator temperature of +9.1 °C with the imager idle is close to the simulator's uncooled imager in nominal operations, +10.9 °C (`docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md` §8.1), which includes the island's small conductive coupling to a warmer bus.

---

## 3.5 Measuring α and ε; outgassing and contamination control

### 3.5.1 Measurement

ECSS-Q-ST-70-09C specifies how the thermo-optical properties of thermal control materials are measured for space use [ECSS-Q-ST-70-09C]. The principles are these. Solar absorptance is obtained from the spectral hemispherical reflectance, measured with a spectrophotometer and an integrating sphere over the band that contains nearly all the solar energy (Chapter 2: 96.56 % of a 5772 K blackbody lies below 2.5 µm), and weighted by a standard solar spectrum; for an opaque sample $\alpha_\lambda = 1 - \rho_\lambda$. Infrared emittance is obtained either from the spectral infrared reflectance, weighted by a blackbody spectrum at the use temperature, or with an emissometer that compares the sample's emission with references. Portable instruments measure near-normal properties and are convenient for checking flight hardware on the bench; hemispherical values for analysis come from the laboratory method or from a stated conversion.

On a project, measure the flight batch, or witness samples painted with it, because paint thickness, cure and substrate change the result. Record the measurement uncertainty, typically a few hundredths in α and ε, and carry it into the property uncertainty of Chapter 11. And re-measure after any process that could contaminate or damage the surface: environmental testing, rework, storage.

### 3.5.2 Outgassing and contamination control

Every polymer, adhesive, paint and cable insulation in a spacecraft releases volatile material in vacuum. Some of it condenses on cold surfaces: optics, radiators, solar cells. The standard screening test heats a material sample in vacuum and measures its total mass loss (TML) and the collected volatile condensable material (CVCM) on a cooled plate. The CubeSat Design Specification requires materials with TML ≤ 1.0 % and CVCM ≤ 0.1 % [CDS-14.1 §2.1.7], the same limits large programmes use, and leaves any thermal-vacuum bakeout requirement to the launch provider [CDS-14.1 §3.2]. Chapter 13 plans EOSAT-1's bakeout.

For a thermal engineer contamination control is part of the coating design. A radiator that sits next to an outgassing source, faces a thruster plume or runs colder than its surroundings will collect deposits. The design responses are material selection to the TML/CVCM limits, bakeout of assemblies before integration, venting paths that lead away from optics and radiators, and a decontamination heater where a cold detector would otherwise collect a film. EOSAT-1 has such a function on its FPA (`tcs.yaml` parameter `decontamination_active` 0x0418), which warms the detector above its surroundings so that condensed material leaves it.

---

## 3.6 Worked example 3.3: the deployable wings as two-sided plates

The wings are the most extreme thermal surfaces on EOSAT-1, and they show every idea of this chapter at once: a two-sided plate, a cell face that loses energy as electricity, a back face that sees the Earth, and an eclipse in every orbit.

**Inputs.** Each wing (`geometry.yaml`, `tcs.yaml`): two 209 × 342 mm panels, 0.143 m² per side; front 84 % cells and 16 % PCB, ᾱ_f 0.8844, ε_f 0.85; back bare PCB, α_b 0.75, ε_b 0.85; heat capacity 963 J/K (1.07 kg at 900 J/(kg K)); 0.120 m² of cells per wing; hinge conductance 0.05 W/K to the adjacent body panel, which is held at 0 °C [ASSUMPTION: the panel's own swing is small next to the wing's]. Single-axis Sun tracking about body Y (`eps.yaml` `sada_tracking: true`): the front normal follows the Sun's projection on the orbit plane, so the incidence cosine while lit is cos β. Environments: nominal, and the simulator's hot and cold sets, at β = −31.2° and −20.8°.

**Method.** At orbit phase $u$ the front normal in the nadir frame is $(-\sin u, 0, \cos u)$: it faces zenith at orbit noon and nadir at orbit midnight. Each face receives Earth infrared, and albedo when lit, through its own Earth view factor (Chapter 2); the front receives the direct Sun; the electrical extraction is $K (S/1361) A_{cell} \cos\beta$ while lit. Integrate the transient equation of §3.2.2 over twelve orbits at 3600 steps per orbit and report the last orbit. Script `analysis/ch03_wing_plate.py`.

**Results.** Table 3.3 and Figure 3.3.

**Table 3.3** — EOSAT-1 wing temperatures from the two-sided plate model (°C).

| Environment, β | Orbit-average absorbed (W) | Steady at noon | Steady at midnight | Orbit-average equilibrium | Transient min / mean / max |
|---|---|---|---|---|---|
| Nominal, −31.2° | 104.03 | +62.1 | −67.5 | +20.8 | −45.0 / +15.3 / +55.5 |
| Nominal, −20.8° | 110.24 | +68.6 | −67.5 | +25.0 | −45.5 / +18.6 / +62.2 |
| Hot (1414/0.35/261), −20.8° | 117.41 | +75.2 | −62.4 | +29.7 | −43.1 / +22.9 / +68.8 |
| Cold (1322/0.25/218), −20.8° | 104.53 | +62.8 | −71.7 | +21.2 | −47.6 / +15.1 / +56.6 |

"Steady" columns are the temperatures the wing would reach if the noon or midnight load persisted. *[Source: `analysis/ch03_wing_plate.py`.]*

![Figure 3.3](figures/out/fig_S2_03_3_wing.png)

**Figure 3.3** — Temperature of an EOSAT-1 wing around one orbit (β = −31.2°, nominal environment) from the two-sided plate model, against the range the simulator reports for its wings.
*[Source: `analysis/ch03_wing_plate.py`; simulator range from `docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md` §8.1.]*

The wing never reaches either steady value. Its time constant at 280 K is 764 s, about 13 minutes, so in the 61.0-minute sunlit arc it climbs most of the way towards its noon equilibrium and in the 34-minute eclipse it falls about halfway towards −67 °C. The smaller |β| gives the hotter wing: the incidence cosine cos β rises from 0.855 to 0.935, while the eclipse lengthens by only a minute. Each wing delivers 19.3 W of electricity on average at β = −31.2° (20.7 W at −20.8°), which leaves the wing as power and lowers its sunlit temperature: about a fifth of the absorbed sunlight, as Worked example 3.2 found.

**Comparison with the simulator.** The simulator reports wing swings of −52 to +63 °C (`docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md` §8.1), from runs at β = −30.4° with its own network. The plate model's maximum in the nominal environment, +55.5 to +62.2 °C over the β range, brackets the simulator's +63 °C to within 1 K at the smaller |β|. Its minimum, −45.0 to −47.6 °C, is 4 to 7 K warmer than the simulator's −52 °C. Candidate reasons, to be resolved by the independent network solution of Chapter 6, are the hinge boundary (the model holds the panel at 0 °C, while the simulator's −Y and +Y panels swing between about −20 and +37 °C and the stowed-wing contact of 1.0 W/K is not active after deployment), the Earth view of each face during eclipse (sensitive to the tracking geometry), and the cases over which the simulator's range was collected. A 4.4 to 7.0 K difference on a node with a 108 K swing is a 4.1 to 6.5 % disagreement in amplitude, typical of what two independent models of the same plate show before correlation.

**Sensitivity to the back-face emittance.** Lowering the back emittance raises the whole temperature range, since the wing radiates less from its back in eclipse as well as in sunlight. At β = −20.8° in the nominal environment the minimum is −35.9 °C at ε_b = 0.60, −40.0 °C at 0.70, −45.5 °C at 0.85 and −47.2 °C at 0.90, and the maximum falls from +71.6 to +60.5 °C over the same range. A designer who wanted a warmer cold extreme for the cells and their interconnects could choose a lower-emittance back, at the price of a hotter sunlit cell and a lower cell efficiency (S3).

**Sanity check.** The exact radiative-cooling solution of §3.2.2 for a wing starting at 330 K with no input gives 203.875 K after 2100 s; the integrator gives 203.863 K, a difference of 0.012 K. The transient mean sits 5.2 to 6.8 K below the orbit-average equilibrium over the six cases computed (four are in Table 3.3), as it should for a node whose emission rises steeply in the hot half of the orbit: the $T^4$ law rejects more heat per degree above the mean than it saves per degree below it, so the mean of a swinging node is below the temperature of a node with the same average input held steady.

---

## Summary

Surfaces are described for thermal purposes by a solar absorptance, weighted over the solar spectrum, and an infrared emittance, weighted over a blackbody spectrum near the surface's own temperature. Kirchhoff's law makes them equal wavelength by wavelength, but the two spectra barely overlap, so a coating can have a low α and a high ε. The equilibrium temperature of a plate depends on α/ε; holding a Sun-normal plate at +20 °C needs α/ε = 0.3077, which EOSAT-1's Z-93 radiator (0.306) nearly matches. Mixed faces take area-weighted properties when isothermal. Solar cells absorb about 0.91 of the sunlight on them and, while delivering power, send 0.214 of it out as electricity at beginning of life, so a loaded cell face behaves as a surface of α_eff ≈ 0.70. Degradation raises α in orbit, so cold cases use BOL properties and hot cases EOL properties; the end-of-life value for EOSAT-1's Z-93 is still to be sourced, and a bracket of 0.02 to 0.10 moves the body by 0.3 to 1.7 K and an isolated imager radiator by 0.5 to 2.4 K. The wings swing between about −45 and +62 °C in the plate model, within 1 K of the simulator at the hot end and 4 to 7 K warmer at the cold end, a difference Chapter 6 resolves.

---

## Problems

**3.1** A coating has absorptance 0.1 below 0.7 µm and 0.9 above it. Using the 5772 K blackbody band fractions of Chapter 2 (48.81 % of the energy below 0.7 µm), compute its solar absorptance.

**3.2** Compute the orbit-average equilibrium temperature of a Z-93 plate (α 0.17, ε 0.92) facing nadir at 513 km with an insulated back, at β = −31.2° and −20.8° in the nominal environment.

**3.3** What α/ε holds a Sun-normal plate with an insulated back at +20 °C at 1361 W/m²? Which EOSAT-1 surface comes closest?

**3.4** The +X face's peak-power tracker fails open, so its cells stop delivering power. Compute the orbit-average heat added to the +X panel at β = −31.2°, the panel's local temperature rise using its conductance to the structure (1.5 W/K) plus its linearised internal and external radiation at 283 K, and the body temperature rise if both ±X faces failed.

**3.5** The battery is mounted on the +Y wall, which is never sunlit. Argue whether that wall's outer surface should keep its 82 % cell coverage, be painted white, or be painted black, using α/ε, the Earth view factor 0.2647 and the absorbed heat in Table 2.3.

**3.6** By how much does the net rejection capacity of a Z-93 nadir radiator at +20 °C fall if its α rises from 0.17 to 0.22 at end of life (β = −31.2°, nominal environment)?

**3.7** Using Worked example 3.3, give the wing's minimum temperature at β = −20.8° for back-face emittances of 0.60 and 0.90 and explain the direction of the change.

**3.8** An adhesive has TML 0.8 % and CVCM 0.15 %. Does it meet the CubeSat Design Specification? If it must be used, what can the project do?

### Answers

3.1 α = 0.1 × 0.4881 + 0.9 × 0.5119 = 0.5095 (using 99.02 % below 4 µm and the remainder at 0.9).
3.2 −21.4 °C at β = −31.2° and −21.2 °C at −20.8° (209.4 and 210.4 W/m² absorbed).
3.3 0.3077; the −Z radiator (0.306).
3.4 3.431 W; 2.024 W/K gives 1.70 K local rise; 5.57 K for the body with both faces failed.
3.5 Model answer: the +Y face absorbs only albedo and Earth infrared (2.82 W orbit average, 77 W/m²). Cells (α/ε 0.90) give the warmest wall for a given emittance and also generate a little power from albedo; white paint (0.185) would run the wall colder and raise the battery heater's duty; black (≈1.02) would be warmest but gives up the cells. Keeping the cells is consistent with the design intent of a battery wall that runs cool but not cold.
3.6 From 175.8 to 169.2 W/m², a loss of 3.79 %.
3.7 −35.9 °C at 0.60 and −47.2 °C at 0.90. A lower back emittance reduces the wing's radiating area in eclipse, so it cools less.
3.8 It fails the CVCM limit of 0.1 %. Options: choose a compliant adhesive; bake the part or assembly to reduce its outgassing and re-test; place it where condensate cannot reach optics or radiators and obtain a waiver from the launch provider.
