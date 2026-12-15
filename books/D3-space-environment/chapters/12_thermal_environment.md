# Chapter 12 — The Thermal Environment

> **Recommended background.** D1, *Concurrent Spacecraft Design*, on radiative balance; Chapter 10 of this volume on ultraviolet exposure. The environment values come from the EOSAT-1 configuration (`simulation.yaml` `tcs.environment`) and the simulator's thermal-model note (`docs/plan_2026-11/THERMAL_MODEL.md`); ECSS-E-ST-10-04 is the governing environment standard. This chapter stops at the environment and the first equilibrium check; S2, *Spacecraft Thermal Control*, takes the design from there.

A spacecraft in low Earth orbit sits between a very hot source and a very cold sink. The Sun delivers about 1 361 W/m² at the Earth's mean distance, the Earth reflects a third of the sunlight that falls on it and radiates its own infrared, and everything else in the sky is deep space at about 3 K. Each face of the spacecraft takes its share of these inputs according to its orientation and its surface properties, and radiates heat away according to its temperature and infrared emittance. The thermal environment is the set of those inputs over the orbit and over the year, with the uncertainty that the design must cover.

This chapter derives the three external heat inputs and the geometry that controls them, computes them face by face for EOSAT-1 over an orbit and over the year, sets the hot and cold design cases, and applies the radiative-equilibrium temperature as the first check of a thermal model. It ends by connecting environment uncertainty to the thermal design margins that S2 applies.

## Learning objectives

By the end of this chapter, you will be able to:

1. Compute direct solar, albedo and Earth-infrared fluxes on each face of a spacecraft along an orbit.
2. Choose hot and cold design cases (β angle, solar constant, albedo, outgoing longwave radiation) and justify them.
3. Compute radiative-equilibrium temperatures of a surface and of a whole spacecraft as a first check of a thermal model.
4. Connect environment uncertainty to thermal design margins and state what passes to the thermal-control discipline.

---

## 12.1 Sources: Sun, albedo, Earth IR

### 12.1.1 Direct sunlight

The total solar irradiance at one astronomical unit is 1 361 W/m², the value the EOSAT-1 configuration uses (`simulation.yaml`, citing Kopp and Lean). Over the year it changes by several per cent because the Earth's orbit is eccentric. The flux at Sun distance $r$ is

$$S = S_0\left(\frac{1\ \mathrm{AU}}{r}\right)^2$$

which at perihelion (0.98329 AU, early January) gives 1 407.7 W/m² and at aphelion (1.01671 AU, early July) 1 316.6 W/m², a ratio of 1.069. The configuration scales the solar flux with distance (`scale_solar_with_distance: true`); its comment quotes about 1 414 and 1 322 W/m², which correspond to a solar constant of 1 367 W/m², an older value, while the code's base value is 1 361 W/m². The difference is 0.4 % and only the comment is affected.

The direct solar flux on a flat surface with outward normal $\hat{n}$ is

$$q_{sol} = S\,\max(0, \hat{n}\cdot\hat{s})\,(1 - f_{sh})$$

with $\hat{s}$ the Sun direction and $f_{sh}$ the fraction of the solar disc hidden by the Earth (the conical shadow model of Chapter 9).

### 12.1.2 Albedo

The Earth reflects a fraction $a$ of the sunlight it intercepts, the albedo. The orbit-average value in the EOSAT-1 configuration is 0.30, and the simulator's thermal-model note uses 0.25 for a cold case and 0.35 for a hot case (`simulation.yaml`; `THERMAL_MODEL.md`). The local albedo varies strongly with what lies below: open ocean reflects little, cloud tops and ice sheets reflect a great deal. A polar orbit crosses Antarctica and the Arctic in every revolution, and the same note records that short-term albedo over 16-second windows in high-inclination orbits ranges far more widely than the orbit average, from 0.06 to 0.50, a variation the simulator does not model.

The engineering approximation treats the reflected light as diffuse and proportional to the illumination of the sub-satellite region:

$$q_{alb} = S\,a\,F(\hat{n})\,\max(0, \hat{r}\cdot\hat{s})$$

where $F$ is the view factor from the surface to the Earth and $\hat{r}\cdot\hat{s}$ is the cosine of the solar zenith angle at the sub-satellite point. This is the form the simulator's thermal network uses (`thermal_network.py absorbed_flux`). It overestimates albedo slightly near the terminator, where part of the Earth seen by the spacecraft is dark, and is adequate for orbit-average and design-case work.

### 12.1.3 Earth infrared

The Earth radiates as a body at an effective temperature of about 254 K, the temperature at which a black body emits the mean OLR. Its outgoing longwave radiation (OLR) at the top of the atmosphere averages 237 W/m² in the configuration, with 218 W/m² for a cold case and 261 W/m² for a hot case (`simulation.yaml`). The flux it delivers to a spacecraft surface is

$$q_{IR} = q_{OLR}\,F(\hat{n})$$

independent of the Sun and present in eclipse. Earth infrared lies in the thermal band, so a surface absorbs it with its infrared emittance $\varepsilon$, while albedo, being reflected sunlight, is absorbed with $\alpha_s$.

### 12.1.4 Absorbed power

A surface of area $A$ absorbs

$$Q_{abs} = A\left[\alpha_s\left(q_{sol} + q_{alb}\right) + \varepsilon\,q_{IR}\right]$$

The separation of the solar band ($\alpha_s$) from the infrared band ($\varepsilon$) is what makes thermal control by coatings possible. A white paint such as Z-93 has $\alpha_s$ = 0.17 and $\varepsilon$ = 0.92 (`subsystems/tcs.yaml`): it absorbs little sunlight and radiates well, the property wanted on a radiator. Solar cells, at $\alpha_s$ = 0.91 and $\varepsilon$ = 0.85, absorb most of the sunlight that falls on them; part of that leaves as electricity, delivered at an end-to-end efficiency of 292/1 361 = 0.215 of the incident flux at beginning of life for EOSAT-1's arrays (`subsystems/eps.yaml` loss stack), and the rest is heat.

ECSS-E-ST-10-04 is the standard that defines the solar, albedo and Earth-infrared environment for design [ECSS-E-ST-10-04]; the values above are those the EOSAT-1 configuration has adopted.

---

## 12.2 Geometry: β angle, view factors, eclipses

### 12.2.1 The β angle

The β angle is the angle between the Sun direction and the orbit plane, positive when the Sun is on the side of the orbit's angular momentum vector:

$$\beta = \arcsin\left(\hat{h}\cdot\hat{s}\right)$$

It controls the eclipse duration, the illumination of each face and the albedo geometry. A sun-synchronous orbit's node precesses at the rate the Sun moves in right ascension, so β stays within a band set by the local time of the node and changes only with the seasonal motion of the Sun in declination and with the equation of time.

The script `analysis/ch12_thermal_env.py` propagates one orbit every five days for a year from the TLE epoch with SGP4 and the solar ephemeris of Chapter 9. For EOSAT-1 (LTAN about 10:00) β ranges from −31.2° to −20.8°, matching the −31.2° to −20.8° that `sim/tools/power_budget.py` reports (O1 NUMBER_LOG). β is negative all year, so the Sun is always on the −Y side of the spacecraft in its nominal attitude, where +Y is along the orbit's angular momentum (`geometry.yaml`, `subsystems/tcs.yaml`).

### 12.2.2 Eclipse

For a circular orbit of radius $r$ and a cylindrical shadow, the fraction of the orbit in eclipse is

$$f_e = \frac{1}{\pi}\arccos\!\left(\frac{\sqrt{1 - (R_E/r)^2}}{\cos\beta}\right)$$

for $|\beta|$ below the shadow limit $\beta^* = \arcsin(R_E/r)$, and zero above it. At EOSAT-1's mean orbital radius the shadow limit is 68.1°. The orbit's |β| never exceeds 31.2°, so EOSAT-1 has no eclipse-free season: it passes through the Earth's shadow on every orbit of the year.

The conical-shadow scan gives an eclipse fraction between 0.354 and 0.371, eclipses of 33.4 to 35.1 minutes, with the longest on day 95 of the scan (β = −20.8°, late November) and the shortest on day 340 (β = −31.1°, late July). The cylindrical formula gives 0.370 and 0.357 at the same β values, within 0.003 of the conical result, the difference being the penumbra. The simulator's power-budget tool reports 0.351–0.372 and 33.2–35.2 minutes (O1 NUMBER_LOG); the 0.2-minute differences come from the five-day sampling of this scan and the details of the shadow model.

### 12.2.3 View factors to the Earth

The fraction of the radiation leaving a small flat surface that reaches the Earth, which by reciprocity sets how much Earth radiation the surface receives, is the view factor $F$. It depends on the angle $\theta$ between the surface normal and nadir and on $H = r/R_E$. A surface facing nadir sees the whole Earth disc and $F = 1/H^2$, which is 0.861 at EOSAT-1's mean radius. A surface facing zenith sees none of it. In between, a closed form covers the full-view, partial-view and no-view regions, with the Earth's angular radius $\rho = \arcsin(1/H)$ as the boundary parameter; the simulator uses that closed form (`thermal_network.py plate_earth_view_factor`). The average over all orientations, the value for a randomly oriented plate or per unit area of a sphere, is $(1 - \cos\rho)/2$ = 0.314.

This chapter checks the closed form by a second route. The script integrates $\cos\beta_p\cos\beta_e/(\pi d^2)$ directly over the visible Earth cap on a 600 × 1 200 grid for nine orientations from nadir to zenith. The numerical integration agrees with the closed form to within 5.6 × 10⁻⁶ in view factor, and the simulator's function, run in a separate process, returns the closed-form values exactly.

*[Source: `analysis/ch12_thermal_env.py` section 12b, NUMBERS_ch12 §12b.]*

---

## 12.3 EOSAT-1 face fluxes over an orbit

In the nominal attitude the six body faces keep fixed orientations in the orbital frame: +X near the velocity, −X towards the wake, +Z zenith, −Z nadir, ±Y along the orbit normal. The deployed wings rotate about +Y to track the Sun, so their cell sides face the Sun's projection in the X–Z plane. Figure 12.1 shows the incident flux on each surface over one orbit and Table 12.1 the orbit averages.

![Figure 12.1](figures/out/fig_d3_12_1_face_flux.png)

**Figure 12.1** — Total incident environmental flux (direct solar, albedo and Earth infrared) on each EOSAT-1 surface over one orbit at β = −20.8°, the longest-eclipse case, with the configuration's environment (1 361 W/m² scaled with Sun distance, albedo 0.30, OLR 237 W/m²). The grey band is umbra.

*[Source: computed, `figures/scripts/fig_d3_12_1_face_flux.py` from `analysis/ch12_thermal_env.py`.]*

**Table 12.1** — Orbit-average incident flux on EOSAT-1 surfaces (W/m²) with the configuration's environment.

| Surface | Solar, β = −20.8° | Albedo | Earth IR | Total, β = −20.8° | Total, β = −31.1° |
|---|---|---|---|---|---|
| +X (ram) | 284 | 32 | 64 | 380 | 362 |
| −X (wake) | 282 | 32 | 64 | 378 | 360 |
| +Y | 0 | 32 | 64 | 96 | 94 |
| −Y (Sun side) | 304 | 32 | 64 | 400 | 549 |
| +Z (zenith) | 404 | 0 | 0 | 404 | 371 |
| −Z (nadir) | 33 | 104 | 204 | 341 | 338 |
| Wing front (cells) | 800 | 3.5 | 81 | 885 | 837 |
| Wing back | 0 | 85 | 81 | 166 | 160 |

*[Source: `analysis/ch12_thermal_env.py` section 12c, NUMBERS_ch12 §12c.]*

The table and the figure show the structure of the environment for this orbit.

- The zenith face takes the most direct sunlight of any body face at β = −20.8° and nothing from the Earth. It is the face that sees deep space continuously, which makes it cold in eclipse.
- The nadir face takes the most Earth radiation, 204 W/m² of infrared and 104 W/m² of albedo on orbit average, and little direct sunlight. Its infrared input continues through eclipse. The imager's Z-93 radiator sits there.
- The −Y face carries the β angle: as |β| grows from 20.8° to 31.1° its solar input rises from 304 to 455 W/m².
- The +Y face never sees the Sun and is the coldest body face; the battery is mounted on it (`subsystems/tcs.yaml`).
- The ±X faces alternate between full Sun near the orbit's dawn and dusk points and no Sun near noon and midnight.
- The wing front, tracking the Sun, receives 800 W/m² of direct sunlight on orbit average, 59 % of the solar constant: the cos β loss of a single-axis drive and the 37 % of the orbit spent in eclipse. Its back sees albedo and infrared from the Earth for part of each orbit.

---

## 12.4 Hot and cold cases

### 12.4.1 Building the cases

A thermal design must work at both ends of the environment. The hot case combines everything that raises absorbed power: the highest solar flux, the highest albedo, the highest OLR, the shortest eclipse, the highest internal dissipation, and end-of-life coating properties (which have higher solar absorptance after ultraviolet exposure, Chapter 10). The cold case combines the opposites: lowest solar flux, albedo and OLR, longest eclipse, lowest dissipation and beginning-of-life coatings. Each extreme need not occur together in nature; combining them gives a bounding case that the design must survive, and S2 applies its margins on top. Table 12.2 defines the cases.

**Table 12.2** — EOSAT-1 thermal design cases (environment part).

| Parameter | Cold case | Hot case | Basis |
|---|---|---|---|
| Solar flux (W/m²) | 1 316.6 (aphelion) | 1 407.7 (perihelion) | 1 361 W/m² scaled by $(1\,\mathrm{AU}/r)^2$ |
| Albedo | 0.25 | 0.35 | `THERMAL_MODEL.md` |
| OLR (W/m²) | 218 | 261 | `simulation.yaml` |
| β angle | −20.8° (longest eclipse, 0.371) | −31.1° (shortest eclipse, 0.354) | year scan, §12.2 |
| Orbit-average internal load (W) | 19.9 (quiescent, max-eclipse season) | 26.5 (nominal with imaging, worst-β season) | O1 NUMBER_LOG, `power_budget.py` |
| Coatings | BOL (`tcs.yaml`) | BOL here; EOL from S2 | `tcs.yaml`; Ch. 10 |

The solar extremes fall in January and July, while EOSAT-1's eclipse extremes fall in late November and late July. The bounding combination puts aphelion flux with the longest eclipse and perihelion flux with the shortest; the July date of the shortest eclipse is in fact near aphelion, which shows that the hot case combines conditions that do not occur on the same day. A less conservative project would compute the real calendar combinations; this chapter keeps the bounding pair.

### 12.4.2 How large the environment uncertainty is

Between the cold and hot cases the absorbed power of the whole spacecraft, wings included, changes from 316 to 340 W on orbit average, by 24.5 W. Most of that power falls on the wings. Of the body alone, the absorbed power changes from 68.5 to 78.9 W, by 10.4 W. The OLR range alone is ±9 % about its mean, the solar range ±3.4 %, and the albedo range ±17 %, and each bears on different faces: albedo and OLR on the nadir and side faces, the solar flux on the Sun-facing ones.

### 12.4.3 Time scales: orbit average or instantaneous

Whether a part responds to the orbit average or to the instantaneous environment depends on its thermal time constant, $\tau = C/G$, the ratio of its heat capacity to the conductance through which it exchanges heat with its surroundings. For a surface radiating to space, the linearised radiative conductance is $G = 4\varepsilon\sigma T^3 A$.

- One EOSAT-1 wing, 1.07 kg at 900 J kg⁻¹ K⁻¹ radiating from both sides, has a time constant of about 11 minutes. It follows the orbit: hot in sunlight, cold in eclipse.
- The imager and its −Z radiator form a thermal island on low-conductance mounts (`subsystems/tcs.yaml`): 1.25 kg radiating through 0.0226 m² gives a time constant of about 3.9 hours. The island responds to the orbit average and filters out short albedo excursions such as the 16-second variations recorded in the thermal-model note. An extreme albedo of 0.50 instead of 0.30 adds 66 W/m² to the absorbed flux of the −Z face at the sub-solar point, but for well under one time constant.

The orbit-average environment governs the body and the imager; the instantaneous environment governs the wings, the panels and anything thin and exposed.

---

## 12.5 Equilibrium temperature and its use

### 12.5.1 A single surface

A surface that exchanges heat only by radiation, absorbing $q_{abs}$ per unit area and radiating from one face to deep space, reaches

$$T_{eq} = \left(\frac{q_{abs}}{\varepsilon\,\sigma}\right)^{1/4}$$

For a Z-93 plate facing the Sun at 1 361 W/m², radiating only from its front, $T_{eq}$ = −15.1 °C. If the plate radiates from both sides it reaches −56.1 °C. The equilibrium temperature of an isolated surface bounds what the environment alone can do to it; a real panel also conducts heat to and from the structure behind it. Its use is to show the range the environment alone would drive a surface through, and to catch errors in a thermal model's inputs.

### 12.5.2 The whole body as one node

Treating the spacecraft body as a single isothermal node gives the first check of a thermal model:

$$\varepsilon\sigma A_{rad}\,T^4 = \overline{Q}_{abs} - \overline{P}_{elec} + \overline{P}_{int}$$

where $\overline{Q}_{abs}$ is the orbit-average environmental power absorbed by the body faces, $\overline{P}_{elec}$ the electrical power the body-mounted cells export, and $\overline{P}_{int}$ the orbit-average internal dissipation. The power generated on the wings, which are almost isolated from the body by their hinges (0.05 W/K, `subsystems/tcs.yaml`), reaches the body as electricity and appears in $\overline{P}_{int}$; over an orbit the battery's net change is zero, so the internal dissipation equals the load the power budget reports. Table 12.3 gives the results.

**Table 12.3** — EOSAT-1 body as a single node: orbit-average power balance and equilibrium temperature.

| Case | Absorbed by body faces (W) | Exported by body cells (W) | Internal load (W) | Net (W) | $\sum\varepsilon A$ (m²) | $T_{body}$ (°C) | Without internal load (°C) |
|---|---|---|---|---|---|---|---|
| Cold | 68.5 | 10.4 | 19.9 | 78.0 | 0.247 | 0.0 | −19.4 |
| Nominal, β = −20.8° | 72.7 | 10.8 | 22.9 | 84.8 | 0.247 | 5.8 | −15.3 |
| Hot | 78.9 | 11.6 | 26.5 | 93.8 | 0.247 | 12.9 | −9.9 |

*[Source: `analysis/ch12_thermal_env.py` section 12d, NUMBERS_ch12 §12d.]*

The body node sits between 0 and +13 °C across the design cases, a spread of 12.9 K, of which the environment contributes part and the different internal loads the rest. Without internal dissipation the body would sit 20 K colder. The local slope is 0.82 K per watt of net heat at the nominal point, the quantity a systems engineer uses to estimate what an extra watt of dissipation or a coating change does to the bus temperature.

The simulator's 16-node network gives, for nominal operations, an OBC between +8 and +20 °C with the cooler off and the battery between +16 and +22 °C with the cooler running (`THERMAL_MODEL.md`). The single-node body temperature of +5.8 °C nominal, with no internal resistance between dissipating units and the structure, is 2–16 K below those unit temperatures, which is the order and direction expected: units run warmer than the structure by their dissipation divided by their mounting conductance (for the OBC, 3 W across 0.6 W/K, about 5 K; the 0.6 W/K is the configured value, which has no joint test behind it and is far above published measurements for spacer-mounted board stacks, a design-review finding owned by S2, *Spacecraft Thermal Control*, and recorded in the series baseline). The single-node check passes. Had it given +60 °C or −60 °C, an input to the network (an area, an absorptance, a missing dissipation) would be wrong.

### 12.5.3 Face and wing temperatures

Figure 12.2 shows the radiative-equilibrium temperature band of each face and of a wing.

![Figure 12.2](figures/out/fig_d3_12_2_equilibrium.png)

**Figure 12.2** — Radiative-equilibrium temperature bands for each body face (isolated plate radiating from its outer face) and for a wing (radiating from both sides, with the electrical output removed) in the cold and hot cases, and the single-node body temperature. Bars run from the eclipse minimum to the sunlit peak; dots mark the temperature at the orbit-average absorbed flux.

*[Source: computed, `figures/scripts/fig_d3_12_2_equilibrium.py`.]*

Figure 12.2 also provides checks on the configuration.

The wing, radiating from both sides with its electrical output removed, peaks at 62.6 °C in the cold case and 68.4 °C in the hot case in sunlight. The EPS model uses a fixed sunlit array temperature of 65 °C for the cell temperature loss (`subsystems/eps.yaml array_temp_sunlit_c`), inside that band. The wing's 11-minute time constant means it approaches these values during each sunlit arc, so a fixed sunlit temperature is a reasonable simplification; the configuration notes it is a placeholder until the EPS reads the TCS panel temperatures.

The −Z face, which carries the imager radiator, has an isolated-plate temperature at its orbit-average absorbed flux of −22.7 °C cold and −9.9 °C hot. That is the temperature the imager island would approach with no internal dissipation and no cooler heat. The cooler holds the focal plane at −15 °C by pumping heat into the island (`subsystems/tcs.yaml`), so the island runs warmer than this, and the hot-case environment narrows the cooler's margin; the thermal-model note records the margin falling and being lost when imaging all orbit in the hot case. The imager's cold-case survival with the payload off is one of the series findings that S2 owns.

### 12.5.4 Sensitivity to absorptance change

Chapter 10 found that the −Z face receives about 456 equivalent sun hours over two years and the zenith face about 4 900. If the Z-93 on every face gained 0.05 in solar absorptance, the body would absorb 1.05 W more on orbit average and its single-node temperature would rise by 0.86 K. The −Z isolated plate, whose Z-93 fraction is 85 %, would rise from −16.5 to −14.8 °C at its orbit-average flux, by 1.6 K. The effect is small for EOSAT-1 because white paint covers a small part of the body (cells cover most of ±X, ±Y and +Z) and because the nadir radiator sees little direct sunlight. S2 carries the end-of-life absorptances and the full calculation.

### 12.5.5 What the single node leaves out

The single-node balance answers one question, whether the spacecraft's heat inputs and its radiating area are in proportion, and it answers it well. It is silent on four things that the network model of S2 must handle.

**Gradients.** The body is not isothermal. Faces that see the Sun run tens of kelvin warmer than the +Y face that never does, and the temperature of each unit depends on the conductances that tie it to the structure. The simulator's network carries these with sixteen nodes and conductances calibrated for bolted CubeSat joints (`subsystems/tcs.yaml`). The single node gives the mean around which those gradients sit.

**Transients.** The orbit-average balance hides the swing over each orbit. A unit with a time constant of hours swings by a few kelvin; a panel with a time constant of minutes swings by tens of kelvin between sunlight and eclipse. The −Z face as an isolated plate in the hot case would run from −22.3 °C at the end of eclipse to +12.8 °C at its peak; the imager island behind it, with its 3.9-hour time constant, follows the mean.

**Attitude changes.** Every number in this chapter assumes the nominal nadir attitude with Sun-tracking wings. In safe mode or a Sun-pointing mode the zenith and nadir faces see different fluxes, the wings may be parked, and the radiator may see the Sun. Each operational attitude is a separate thermal case, and the coldest is usually a safe mode with the payload off and the heaters on battery, which is the case behind the S2 imager-survival finding.

**Internal radiation and heater control.** Inside the box, units exchange heat by radiation as well as conduction, and thermostats switch heaters on and off. The network includes both; a single node with a fixed internal load does not.

The single node therefore belongs at the start of a thermal analysis and at every review where a model result looks surprising. If the network's area-weighted mean temperature differs from the single-node value by more than the gradients can explain, an input is wrong.

---

## 12.6 Margins and the interface to thermal control

The environment analysis passes to the thermal-control discipline four things: the hot and cold case definitions of Table 12.2; the face-by-face flux histories for each case (from the same script); the β-angle and eclipse ranges over the year; and the uncertainty statement that goes with them. The thermal engineer then applies the margins of the thermal-control standard: ECSS practice calls for qualification and acceptance temperature margins of several kelvin beyond the predicted extremes, and an uncertainty margin on the model prediction itself, before comparing with each unit's limits. Those margins belong to S2 and are not repeated here.

What the environment analyst owes the thermal engineer is that the cases bound the environment honestly. Three points from this chapter bear on that for EOSAT-1:

1. The β range is narrow, 10.4°, and the eclipse fraction varies by less than 5 % of its value over the year. The design cases are close together for a 10:00 sun-synchronous orbit, and most of the spread between them comes from the solar distance, albedo, OLR and internal load.
2. Short-term albedo over the poles can be much higher than the orbit average. Thin, fast surfaces (wings, panels) see it; the imager island and the body, with time constants of hours, do not.
3. The configuration's fixed 65 °C sunlit array temperature lies inside the computed wing band, and the single-node body temperature is consistent with the simulator's network.

---

## 12.7 Worked example: EOSAT-1 face fluxes over the year and the single-node check

**Purpose.** Establish the orbital thermal environment of EOSAT-1 over a year, define the hot and cold cases, and check the simulator's thermal configuration with a single-node equilibrium.

**Inputs.** Table 12.4 lists them.

**Table 12.4** — Inputs to the EOSAT-1 thermal-environment worked example.

| Input | Value | Source |
|---|---|---|
| Orbit | TLE, one orbit every 5 days for a year, 20 s steps | `orbit.yaml` |
| Solar flux | 1 361 W/m² at 1 AU, scaled by $(1\,\mathrm{AU}/r)^2$ | `simulation.yaml` |
| Albedo | 0.30 (0.25 cold, 0.35 hot) | `simulation.yaml`; `THERMAL_MODEL.md` |
| OLR | 237 W/m² (218 cold, 261 hot) | `simulation.yaml` |
| Attitude | nominal nadir; wings Sun-tracking about +Y | `geometry.yaml`, `subsystems/eps.yaml` |
| Face areas, coatings | ±X 0.0827, ±Y 0.0366, ±Z 0.0226 m²; wings 0.143 m² per side each; $\alpha_s$, $\varepsilon$ by coating fraction | `subsystems/tcs.yaml` `network.surfaces` |
| Cell areas and delivered efficiency | 0.060, 0.030, 0.018 m² body; 292 W/m² at 1 361 W/m² | `subsystems/eps.yaml` |
| Internal loads | 19.9 / 22.9 / 26.5 W orbit average | O1 NUMBER_LOG |

**Method.** SGP4 track; Sun vector and conical shadow; β angle; flat-plate view factor (closed form, checked by numerical integration and against the simulator's function); face fluxes by §12.1; equilibrium by §12.5.

**Results.**

1. β ranges from −31.2° to −20.8°; eclipses last 33.4 to 35.1 minutes (fraction 0.354–0.371); there is no eclipse-free season because |β| stays far below the 68.1° shadow limit.
2. Orbit-average incident flux ranges from 94–96 W/m² on the anti-Sun +Y face to 885 W/m² on the Sun-tracking wing (Table 12.1).
3. Hot and cold cases as in Table 12.2.
4. Body single-node temperature 0.0 °C (cold), +5.8 °C (nominal), +12.9 °C (hot).
5. Wing sunlit equilibrium 62.6–68.4 °C, bracketing the configuration's fixed 65 °C array temperature.

**Checks.**

1. **View factor, two routes.** Numerical integration against the closed form: maximum difference 5.6 × 10⁻⁶. Nadir limit $1/H^2$ = 0.861 reproduced exactly; orientation average 0.314.
2. **Eclipse, two routes.** Conical scan 0.371 against cylindrical closed form 0.370 at β = −20.8°.
3. **Against the simulator's tool.** β range identical to O1 NUMBER_LOG to 0.1°; eclipse fraction within 0.003.
4. **Against the simulator's network.** Body node 2–16 K below the network's unit temperatures, the expected direction and size.
5. **Dimensions.** Each term of the power balance is in watts; $T^4$ has units K⁴ when divided by $\varepsilon\sigma A$ in W K⁻⁴.

**Requirements written from the analysis** (for Appendix D):

- ENV-TH-01: The solar flux shall be 1 361 W/m² at 1 AU, 1 316.6 W/m² (cold) and 1 407.7 W/m² (hot) at the Earth's orbital extremes.
- ENV-TH-02: The Earth albedo shall be 0.30 orbit average, 0.25 cold and 0.35 hot; thin external surfaces with time constants below 10 minutes shall also be checked against a short-term albedo of 0.50 over the polar regions.
- ENV-TH-03: The Earth OLR shall be 237 W/m² orbit average, 218 W/m² cold and 261 W/m² hot.
- ENV-TH-04: The β angle shall be taken over −31.2° to −20.8°, with the eclipse fraction 0.354–0.371 (33.4–35.1 min).

---

## 12.8 Summary

The orbital thermal environment consists of direct sunlight (1 361 W/m² at 1 AU, ±3.4 % over the year), Earth albedo (0.30 average, 0.25–0.35 for design) and Earth infrared (237 W/m², 218–261 for design), distributed over a spacecraft's faces by its attitude, the β angle and the view factor to the Earth. EOSAT-1's 10:00 sun-synchronous orbit keeps β between −31.2° and −20.8°, with an eclipse on every orbit of 33–35 minutes and the Sun always on the −Y side. The zenith face sees only the Sun, the nadir face mostly the Earth, the +Y face neither; the Sun-tracking wings take the largest flux. Combining extremes gives hot and cold cases whose body equilibrium temperatures, from a single-node balance including internal dissipation and electrical export, are +12.9 and 0.0 °C, consistent with the simulator's thermal network; the wing's sunlit equilibrium brackets the configuration's 65 °C array temperature. The cases, flux histories and checks pass to S2, which applies the thermal margins and carries the design.

---

## Problems

**12.1** A Z-93 plate ($\alpha_s$ = 0.17, $\varepsilon$ = 0.92) faces the Sun at 1 361 W/m². Compute its equilibrium temperature if it radiates (a) from the front face only and (b) from both faces.

**12.2** Compute the view factor from a nadir-facing plate to the Earth at EOSAT-1's mean orbital radius (6 871.9 km), and the albedo flux on that plate when the Sun is overhead at the sub-satellite point with albedo 0.30.

**12.3** From Table 12.3, by how much does the orbit-average power absorbed by the EOSAT-1 body faces change between the cold and hot cases, and by how much does the body single-node temperature change? Why is the second not explained by the first alone?

**12.4** Compute the shadow-limit β angle $\beta^*$ for EOSAT-1 and explain why EOSAT-1 has no eclipse-free season.

**12.5** The Z-93 on the −Z face gains 0.05 in solar absorptance after ultraviolet exposure (Chapter 10). Using the face's orbit-average absorbed flux, how much does its isolated-plate temperature rise in the nominal β = −20.8° case? How much does the body single-node temperature rise if all of EOSAT-1's Z-93 changes the same way?

**12.6** Compute the eclipse fraction at β = −20.8° from the cylindrical-shadow formula and compare it with the conical-shadow scan value of 0.371.

**12.7** One EOSAT-1 wing has a mass of 1.07 kg and a specific heat of 900 J kg⁻¹ K⁻¹, and radiates from 0.286 m² of surface (both sides) with a mean emittance of 0.85 at the temperature it reaches at orbit-average flux. Compute its radiative time constant and say whether the wing responds to the orbit average or to the instantaneous environment.

**12.8** In the hot case, the −Z face's peak absorbed flux is that of Figure 12.2. Over Antarctica the short-term albedo reaches 0.50 instead of 0.35. Compute the −Z isolated-plate temperature at its peak with and without the extra albedo, and explain why the imager island behind the face does not follow it.

**Answers.** 12.1 (a) −15.1 °C, (b) −56.1 °C. 12.2 0.861; 352 W/m². 12.3 10.4 W; 12.9 K; the cases also carry different internal loads (19.9 and 26.5 W), which together with the absorbed-power change give 15.8 W of net heat difference. 12.4 68.1°; |β| never exceeds 31.2°, so the orbit always crosses the shadow. 12.5 1.6 K (−16.5 to −14.8 °C); 0.86 K. 12.6 0.370, within 0.002 of the conical value; the difference is the penumbra. 12.7 About 11 minutes; it follows the orbit. 12.8 +12.8 °C and +22.8 °C; the island's 3.9-hour time constant averages out an excursion lasting tens of seconds to minutes.

*[Source: `analysis/ch12_problems.py`, NUMBERS_ch12 rows P12.1–P12.8.]*
