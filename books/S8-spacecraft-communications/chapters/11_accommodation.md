# Chapter 11 — Accommodation: Antennas on the Spacecraft Body

> **Recommended background.** Chapters 8–10 of this book. JPL's *Spaceborne Antennas for Planetary Exploration* [DESCANSO8] discusses low-gain antenna coverage on spacecraft bodies; the openEMS [OPENEMS] and NEC [NEC4] tools are the full-wave checks of the patterns this chapter builds analytically. S4, *Attitude Determination and Control*, supplies the attitude modes whose coverage is computed here.

An antenna's data sheet describes it alone on a ground plane. On a spacecraft it shares the sky with a second antenna, a body, solar wings, star-tracker baffles and a payload aperture, and what the link sees is the combination. The combination decides coverage: in which directions, and therefore in which attitudes, the link closes. For a small spacecraft with a fixed low-gain antenna pair, coverage is the antenna requirement that matters most, because the spacecraft will spend part of its life tumbling, sun-pointing or in some attitude nobody planned, and the radio must still be heard. This chapter builds the combined pattern of two antennas on a body, shows why switching between them beats splitting power to both, estimates blockage and coupling from the rest of the spacecraft, computes coverage statistics for the attitudes EOSAT-1 flies, and closes with the layout and feed decision a design review needs.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Predict the combined pattern of two or more antennas on a body, including the interference where their patterns overlap.
2. Compute coverage statistics and attitude-dependent margin for nominal, safe-mode and tumbling attitudes.
3. Identify blockage, scattering and coupling from solar arrays, booms and payload apertures, and estimate them to the accuracy a layout decision needs.
4. Choose an antenna layout and feed scheme (switch or splitter) from a coverage requirement, and write that requirement so it can be verified.

---

## 11.1 Why accommodation decides coverage

A single hemispherical antenna covers, at best, half the sky; Chapter 8 showed that no antenna can exceed 3.01 dBi uniformly over a hemisphere, and a real patch exceeds the 3.0 dBi of EOSAT-1's budget only within about 59° of its boresight. To cover the whole sphere the spacecraft needs at least two antennas facing opposite ways, and the region between them, the belt where each sees the other's back, is where coverage is decided.

Each antenna's gain in that belt is low, because it is looking along or behind its own ground plane. Both antennas may radiate at once, depending on the feed, and their fields interfere. And the rest of the spacecraft (wings, booms, baffles) sits in exactly those directions, because spacecraft put their appendages on the sides. The belt is narrow on a drawing and wide in operations: a spacecraft whose antennas face zenith and nadir and which tumbles about any axis in the belt spends a large fraction of each rotation there.

The engineering questions follow. How should two antennas be fed, so that the belt is as benign as possible? How much does the body reshape each pattern? What fraction of attitudes closes each link? Which attitudes need a different antenna, and who decides when to switch? Sections 11.2 to 11.5 answer them in turn, and Section 11.6 does so for EOSAT-1.

---

## 11.2 Superposition of antennas on a body

### 11.2.1 Adding fields

When two antennas are fed from one transmitter, their far fields add as complex vectors. For antennas at positions $\mathbf{r}_1$ and $\mathbf{r}_2$ with far-field patterns $\mathbf{E}_1(\hat{\mathbf{r}})$ and $\mathbf{E}_2(\hat{\mathbf{r}})$, each defined about its own phase centre, the field in direction $\hat{\mathbf{r}}$ is

$$\mathbf{E}(\hat{\mathbf{r}}) = a_1\mathbf{E}_1(\hat{\mathbf{r}})\,e^{jk\hat{\mathbf{r}}\cdot\mathbf{r}_1} + a_2\mathbf{E}_2(\hat{\mathbf{r}})\,e^{jk\hat{\mathbf{r}}\cdot\mathbf{r}_2}$$

with $a_1$, $a_2$ the complex excitations set by the feed network. The phase term $k\hat{\mathbf{r}}\cdot(\mathbf{r}_1 - \mathbf{r}_2)$ is the path difference between the two antennas, in radians. Where it changes by $2\pi$, the two fields go from adding to cancelling and back, so the combined pattern ripples with an angular period of about $\lambda/d$ radians for a separation $d$ perpendicular to the viewing direction. On a 6U with antennas at opposite ends, $d$ is a few wavelengths at S-band, and the ripple is a few tens of degrees wide.

### 11.2.2 Polarisation adds a second phase

For circularly polarised antennas the phase of the co-polar component carries information about rotation, which makes the combination subtler than a scalar sum. A circularly polarised wave rotated by an angle $\chi$ about its direction of travel acquires a phase $\chi$; two right-hand circular antennas pointing in opposite directions, seen from a direction in the belt between them, present fields that are rotated relative to each other by an amount that depends on the azimuth of the viewing direction. Going once round the belt adds two cycles of relative phase on top of the path difference. The practical consequence is extra nulls in the overlap region that a scalar model would miss. The model used here handles this by computing each antenna's field as a vector in its own frame, rotating it into the body frame, and extracting the right-hand and left-hand components in the body's spherical basis:

$$E_R = \frac{E_\theta + jE_\phi}{\sqrt{2}}, \qquad E_L = \frac{E_\theta - jE_\phi}{\sqrt{2}}$$

with the convention fixed so that a patch's own boresight radiation is pure $E_R$. A circular ground antenna of the same sense receives $|E_R|^2$.

### 11.2.3 The element model

The patch pattern is extension E2: 6.5 dBic at boresight, falling as $\cos^{q}\theta'$ with $q$ = 1.23 off boresight, floored at −10 dBi near the horizon and −10 dBi behind the ground plane. In each patch's own frame its field is

$$\mathbf{E}' = \sqrt{G(\theta')}\,\frac{\hat{\boldsymbol{\theta}}' - j\hat{\boldsymbol{\phi}}'}{\sqrt{2}}\,e^{-j\phi'}$$

which is right-hand circular about its boresight everywhere and smooth through the boresight; the factor $e^{-j\phi'}$ removes the coordinate singularity at $\theta' = 0$. The floor is treated as co-polar, which is the worst case for interference, because a co-polar floor interferes fully with the other patch's main lobe while a cross-polar floor would not. The model's weak points are stated with its result: E2 integrates to 1.051 times the isotropic power, so it radiates 0.22 dB more than it is fed, and it ignores the scattering from the body that Chapter 9 computed for the UHF dipole. At S-band the body is 2.7 wavelengths long, and the face panels act as finite ground planes whose edges diffract; a full-wave model of the patch on the panel (openEMS, Section 11.4) is the check.

The model is `analysis/ch11_two_patch.py`; its fields are evaluated on a 0.25° grid over the sphere.

---

## 11.3 Switch or splitter

### 11.3.1 Two ways to feed two antennas

There are two simple feeds for a pair of antennas.

- **Switch.** An RF switch connects the transmitter and receiver to one antenna at a time. The selected antenna receives the full power; the other is idle. Someone must decide which antenna to select: the on-board software from attitude knowledge, the ground by telecommand, or a fixed schedule.
- **Splitter.** A power divider feeds both antennas at once, each with half the power, 3.01 dB less than the full power. No decision is needed, but both antennas radiate in the overlap region and their fields interfere.

Extension E3 takes the switch and folds its 0.5 dB insertion loss into the 2.0 dB implementation loss of `ttc.yaml`; the splitter is the alternative this section evaluates.

### 11.3.2 What each feed does to the pattern

With the switch selecting the better antenna in every direction, the combined gain is the larger of the two patterns. With a splitter it is

$$G_{split}(\hat{\mathbf{r}}) = \frac{1}{2}\left|E_{R,1}e^{jk\hat{\mathbf{r}}\cdot\mathbf{r}_1} + E_{R,2}e^{jk\hat{\mathbf{r}}\cdot\mathbf{r}_2}\right|^2$$

which at boresight of either patch is 3.01 dB below the switched value, modulated by the other patch's floor, and in the belt swings from twice the floor (constructive addition) to zero (cancellation). Energy is conserved: averaged over the sphere the splitter's gain equals the mean of the two element gains. The model satisfies this to 0.1 %; interference moves power around the sphere and creates none.

Figures 11.1 and 11.2 show the two maps for EOSAT-1 and Table 11.1 summarises them.

![Figure 11.1](figures/out/fig_s8_11_1_gain_map_switch.png)

**Figure 11.1** — Right-hand circular gain of EOSAT-1's two patches over the body sphere with an ideal switch selecting the better patch (Mollweide projection; latitude is elevation above the body X–Y plane, +Z up; longitude is azimuth from +X). Orange contour: 3.0 dBi, the budget value. The −23 dBi contour, below which the HIGH rung would fail at Troll at 5°, does not appear: the switched pair never falls below −10 dBi.

*[Source: `analysis/ch11_two_patch.py`, `figures/scripts/fig_s8_11_1_gain_map_switch.py`]*

![Figure 11.2](figures/out/fig_s8_11_2_gain_map_splitter.png)

**Figure 11.2** — The same pair fed by an equal splitter. Both caps lose 3 dB and show ripple from the other patch's floor; the belt breaks into interference lobes with nulls below −23 dBi (white contours).

*[Source: `analysis/ch11_two_patch.py`, `figures/scripts/fig_s8_11_2_gain_map_splitter.py`]*

**Table 11.1** — EOSAT-1 two-patch pair at 2200 MHz, switch against splitter (E2 element model, positions from `geometry.yaml`).

| Quantity | Switch | Splitter |
|---|---|---|
| Gain at either boresight | 6.50 dBic | 2.08 to 4.70 dBic (ripple from the other patch's floor) |
| Maximum gain | 6.50 dBic | 4.70 dBic |
| Gain in the belt within ±10° of the X–Y plane | −10.0 dBi minimum | −87.8 to −2.8 dBi |
| Sphere with gain ≥ 3.0 dBi | 47.9 % | 12.4 % |
| Sphere with gain ≥ 0 dBi | 70.1 % | 49.1 % |
| Sphere with gain ≥ −10 dBi | 100 % | 93.0 % |
| Sphere with gain ≥ −23 dBi | 100 % | 99.0 % |
| Mean gain over the sphere (linear) | 2.00 | 1.05 |

*[Source: `analysis/ch11_two_patch.py`]*

The switch is better on every line. It gives 3 dB more where either patch can see the station, and in the belt it never falls below the floor, while the splitter cuts four deep nulls into the belt (Section 11.5.2). The splitter's one advantage, needing no decision, is weaker than it looks: on EOSAT-1 the decision is easy (Section 11.6.3), and the splitter's nulls are exactly in the attitudes where the decision would be hard.

### 11.3.3 Where the switch goes, and its failure modes

The switch adds a unit to the RF chain and a single point of failure to both directions of the link. A latching electromechanical switch holds its position without power and survives a power cycle; a solid-state switch is smaller, faster and has no moving parts, but returns to a default state when unpowered. Two failure cases need a design answer. A switch stuck on one antenna halves the coverage: the spacecraft must then be oriented to point that antenna at the stations, which in the worst case means operations planning an attitude for every contact. A switch that fails open loses both antennas. The usual mitigation is to make the switch's unpowered or default state select the antenna most useful in the spacecraft's safe attitude, and to give both the on-board software and the ground the ability to command it. Chapter 12 treats the switch as a feed component, and the volume's FMEA inputs (D4, *Product Assurance and Reliability*) carry these cases.

---

## 11.4 Blockage, scattering and coupling

### 11.4.1 Geometric blockage

The first-order question about any appendage is whether it sits in an antenna's line of sight. Treat each antenna as a point at its phase centre and each appendage as a flat plate; a ray from the antenna that intersects the plate before leaving the spacecraft is blocked. Weighting the blocked directions by the antenna's gain gives the fraction of radiated power the plate intercepts. This is geometrical optics, valid when the plate is several wavelengths across; at S-band the EOSAT-1 wings (0.418 × 0.342 m, 3.1 × 2.5 wavelengths) are on the edge of that regime, and the method should be read as an estimate.

For EOSAT-1, with the wing roots assumed at the centres of the ±Y faces (as in Chapter 9), `analysis/ch11_coverage_stats.py` finds that the wings never intersect either patch's forward hemisphere at any drive angle from 0° to 90°. The patches sit at z = ±0.183 m, beyond the wings' ±0.171 m extent along the body, and a plate that passes through the body's mid-plane can only be reached by rays that leave a patch at more than 90° from its boresight. The wings intercept at most 1.1 % of a patch's power, all of it from the −10 dBi floor behind the ground plane.

### 11.4.2 Scattering and diffraction

An appendage outside the line of sight still affects the pattern. A metal plate near an antenna, even outside its line of sight, scatters the field that reaches it and diffracts at its edges. At S-band the dominant effects on a 6U are the face panel's own edges, which shape each patch's pattern near the horizon (the reason E2 has a −10 dBi floor behind the ground plane instead of a null), and reflections from the wings back into the forward hemisphere, which add a ripple of a decibel or so where a wing is strongly illuminated. Neither can be computed with the analytic model of this chapter. They are computed by a full-wave model of the patch on its panel with the wings present (openEMS's finite-difference time-domain solver, or a method-of-moments model with a surface mesh) and measured on a mock-up (Chapter 14). At UHF the body and wings are comparable to a wavelength and the effect is large, as Chapter 9 showed with a moment-method model: the dipole's gain towards nadir differed by 19 dB between the stowed configuration and the wings deployed at 90°.

### 11.4.3 Payload apertures and star trackers

The nadir face carries the imager aperture and radiator; the zenith face carries two star trackers. RF accommodation must respect both. A patch's near field can heat or disturb nothing at 2 W, but its mounting position competes with them for face area, and its connector and cable route behind the panel compete with the radiator's thermal path. EOSAT-1's nadir patch is offset 70 mm along +Y from the imager boresight at the face centre, and the zenith patch sits 50 mm along −X from the star trackers' row. If the trackers' baffles project above the zenith face, they shadow directions close to the face plane on the +X side of the zenith patch; those directions are in the belt, where the patch's own gain is at its floor and where, in the nominal attitude, the switch has already handed over to the nadir patch.

### 11.4.4 Coupling between antennas

Two antennas on one spacecraft couple. The power one receives from the other is, in the far field of both, given by the Friis equation,

$$\frac{P_r}{P_t} = G_t G_r\left(\frac{\lambda}{4\pi d}\right)^2$$

with $G_t$ and $G_r$ the gains of each antenna towards the other. On a small spacecraft the antennas are usually in each other's near field and the Friis estimate is only indicative, but it shows the order of magnitude and which antenna gains matter. The case that matters on EOSAT-1 is the UHF beacon's fifth harmonic at 2187.5 MHz reaching the S-band receiver through the zenith patch. The dipole's centre is 52 mm from the zenith patch, at 130° from the patch's boresight, behind its ground plane where E2 gives −10 dBi. With 0 dBi from the dipole at the harmonic, the Friis coupling is −23.5 dB (Problem 11.6). Chapter 13 assumed 30 dB of isolation for this path in its fifth-harmonic budget; the Friis estimate says the real figure may be about 6 dB worse, which moves Chapter 13's harmonic-suppression requirement by the same amount and makes the measurement Chapter 13 calls for more important.

---

## 11.5 Coverage statistics

### 11.5.1 Gain exceedance

A coverage requirement needs a statistic. The natural one for a spacecraft whose attitude is not under control is the fraction of the body sphere over which the gain exceeds a threshold $g$:

$$P(G \ge g) = \frac{1}{4\pi}\oint \mathbb{1}\left[G(\hat{\mathbf{r}}) \ge g\right]\,d\Omega$$

For a uniformly random attitude, the station's direction is uniformly distributed over the body sphere and $P(G \ge g)$ is the probability that the link sees at least that gain. Plotted against $g$ it is a gain-exceedance curve (Figure 11.3). Its use in design is direct: the link closes at a given elevation if the gain exceeds the budget value minus the margin, so reading the curve at that threshold gives the probability of closure for a tumbling spacecraft.

![Figure 11.3](figures/out/fig_s8_11_3_exceedance.png)

**Figure 11.3** — Gain exceedance over the body sphere for one patch, the switched pair and the split pair. Vertical lines: the 3.0 dBi budget value and the thresholds below which HIGH and LOW fail at Troll at 5° (−23.0 dBi and −33.5 dBi).

*[Source: `analysis/ch11_two_patch.py`, `figures/scripts/fig_s8_11_3_exceedance.py`]*

### 11.5.2 The interference ripple

The splitter's belt is striped. Along the X–Y equator of the body sphere, the patches' separation projected on that plane is 74 mm, so the path difference sweeps through ±0.54 wavelengths and produces about two nulls; the two oppositely facing circular polarisations add two more. `analysis/ch11_coverage_stats.py` counts four nulls deeper than −20 dBi round the equator, against 4.2 expected from these two terms, with the deepest at −93 dBi, a true cancellation. Along a meridian through the separation vector the 0.366 m axial separation gives lobes about $\lambda/d$ = 21.3° apart, and the model finds three minima within ±30° of the equator, as expected. A coverage map shows the stripes clearly (Figure 11.2); a single cut through it can hit a lobe or a null and mislead.

### 11.5.3 Attitude modes

Random attitude is one case. EOSAT-1 flies at least three attitude regimes, each with its own coverage geometry:

- **Nadir pointing** (NOMINAL): −Z to nadir, +X along velocity. A station at elevation $e$ appears at an off-nadir angle $\eta$ with $\sin\eta = R_E\cos e/(R_E + h)$, which is at most 67.2° at the 5° mask.
- **Coarse Sun pointing** (COARSE_SUN, entered from detumble and in safe mode): +X to the Sun, rotating slowly about the Sun line (`aocs.yaml`). The station's direction relative to +X depends on the Sun–spacecraft–station geometry; as the spacecraft rotates, the station's direction sweeps a cone about +X.
- **Tumbling** (after separation, before detumble completes, or after a failure of attitude control): effectively random.

Section 11.6 computes each.

---

## 11.6 EOSAT-1's two patches

### 11.6.1 The layout

`geometry.yaml` places the zenith patch at (−0.025, 0.000, +0.183) m and the nadir patch at (0.000, +0.070, −0.183) m, with boresights ±Z; their phase centres are 0.373 m apart, 2.74 wavelengths at 2200 MHz. The UHF dipole sits on the −X face near the top, arms along ±Y `[EXTENSION]` X9-1. The star trackers share the zenith face; the imager has the nadir face centre. The wings deploy from the ±Y faces. Figure 11.4 draws the arrangement.

![Figure 11.4](figures/out/fig_s8_11_4_layout.png)

**Figure 11.4** — Antenna layout on EOSAT-1 from `geometry.yaml`: the two S-band patches on ±Z, the UHF dipole on −X with arms along ±Y (X9-1), the star trackers on +Z and the deployed wings at array drive angle 0° (root assumed at the face centres).

*[Source: `sim/configs/eosat1/geometry.yaml`; `figures/scripts/fig_s8_11_4_layout.py`]*

### 11.6.2 Worked example 11.1: coverage map and gain exceedance

**Inputs.** E2 element model (6.5 dBic, $q$ = 1.233, −10 dBi floor); positions and boresights from `geometry.yaml` (`antennas[sband_patch_zenith]`, `antennas[sband_patch_nadir]`); 2200 MHz; ideal switch (E3) and equal splitter; HIGH-rung margin at Troll at 5° of 26.0 dB with 3.0 dBi (NUMBERS N2), so HIGH closes wherever $G \ge 3.0 - 26.0 = -23.0$ dBi; LOW (36.5 dB) and SAFE (48.5 dB) close above −33.5 dBi and −45.5 dBi.

**Method.** Vector superposition of Section 11.2 on a 0.25° grid; exceedance by solid-angle-weighted counting; tumble probability as the exceedance at each rung's threshold.

**Result.** Table 11.1 and Figures 11.1 to 11.3. With the switch the pair covers 47.9 % of the sphere at or above the 3.0 dBi budget value, 70.1 % above 0 dBi and all of it above −10 dBi. The equatorial belt is at the −10 dBi floor, 13 dB above the HIGH threshold, so a tumbling EOSAT-1 with the switch closes HIGH at Troll at 5° in every attitude, and LOW and SAFE with even more to spare. With the splitter, HIGH closes in 99.0 % of attitudes, LOW in 99.75 % and SAFE in 99.94 %; the shortfall is the interference nulls.

**Sanity check.** A single patch covers 24.0 % of the sphere above 3.0 dBi; two non-overlapping patches would cover twice that, 48 %, which is the switched pair's 47.9 % (the caps overlap only below 3 dBi). The splitter's mean gain equals the mean of the two elements to 0.1 %, as energy conservation requires.

**Verification.** By analysis with this model, cross-checked by a full-wave model of the patches on the body with the wings; by a reduced pattern measurement on a mock-up through the belt, where the two feeds differ most (Chapter 14).

### 11.6.3 Worked example 11.2: which patch sees the station in nadir pointing

**Inputs.** Nadir attitude; orbit radius from `orbit.yaml` (513 km, $R_E$ = 6371 km); downlink budget of NUMBERS N2 rebuilt in `analysis/ch11_pass_switching.py` (it returns 25.97 dB for HIGH at Troll at 5° with 3.0 dBi, the published 26.0 dB); patch gains from Worked example 11.1, worst case over azimuth on the off-nadir cone; an overhead pass and a pass with 10° maximum elevation, spherical Earth, Earth rotation neglected.

**Method.** Off-nadir angle from elevation; gain of each patch and of the splitter on each cone; margin with the model gain in place of 3.0 dBi; the same along two pass profiles.

**Result.** In nadir pointing the station is never more than 67.2° from the nadir patch's boresight, so the zenith patch sees it only through its −10 dBi floor and the switch stays on the nadir patch for every pass. The nadir patch gives 1.42 dBi at the 5° mask, rising to 3.0 dBi at 22.7° elevation (58.6° off boresight) and 6.5 dBic overhead. The budget's 3.0 dBi is therefore 1.6 dB optimistic at the mask and pessimistic above 22.7°. Table 11.2 gives the HIGH margin at Troll.

**Table 11.2** — HIGH-rung margin at Troll (dB) in nadir pointing: budget with 3.0 dBi, switched pair and splitter (worst over azimuth).

| Elevation | Off-nadir angle | Nadir patch gain | Budget | Switch | Splitter |
|---|---|---|---|---|---|
| 5° | 67.2° | 1.42 dBi | 26.0 | 24.4 | 18.7 |
| 10° | 65.7° | 1.74 dBi | 30.1 | 28.9 | 23.3 |
| 22.7° | 58.6° | 3.00 dBi | 34.7 | 34.7 | 29.5 |
| 30° | 53.3° | 3.75 dBi | 37.0 | 37.7 | 32.7 |
| 60° | 27.6° | 5.85 dBi | 41.0 | 43.8 | 39.3 |
| 90° | 0° | 6.50 dBic | 42.1 | 45.6 | 41.2 |

*[Source: `analysis/ch11_pass_switching.py`]*

Along an overhead pass (560 s above 5° on a non-rotating Earth) the minimum HIGH margin is 24.5 dB with the switch and 19.9 dB with the splitter; along a pass that peaks at 10° (336 s) it is 24.4 dB and 18.8 dB. The splitter's ripple is 4.3 dB peak to peak over the overhead pass.

**Sanity check.** The 3.0 dBi crossing at 22.7° elevation follows from the E2 cone angle of 58.6° (NUMBERS N6) through the off-nadir relation; the overhead pass length agrees with the closed form: the Earth-central half-angle of the visibility circle at 5° is 17.8°, and 35.6° of a 94.7-minute orbit is 562 s, against 560 s from the 1 s sampled profile. The switch loses nothing against the budget above 22.7° and at most 1.6 dB below it, so the 26 dB worst case of the budget becomes 24.4 dB.

**Verification.** By analysis. The attitude logic that selects the nadir patch in nominal attitude is a flight-software requirement (S7, *Flight Software*), verified by test on the integrated spacecraft with simulated attitude inputs.

The switching rule for nominal operations is therefore trivial: select the nadir patch whenever the attitude is nadir-pointed. A general rule for any attitude selects the patch whose boresight is closer to the station direction, which the spacecraft can compute from its attitude estimate and an on-board station list; or, more simply and without needing station positions on board, the patch whose boresight is closer to the Earth's centre, since every station lies within 67.2° of nadir at the mask. A few degrees of hysteresis about the switching boundary stop the switch from chattering when the Earth's centre lies near the belt.

### 11.6.4 Worked example 11.3: coverage in coarse-Sun safe mode

**Inputs.** Coarse-Sun attitude, +X towards the Sun and rotating about it (`aocs.yaml` COARSE_SUN); station direction at angle $\psi$ from +X; patch model and HIGH threshold as above.

**Method.** For each $\psi$, the station direction sweeps a cone about +X as the spacecraft rotates; compute the gain round the cone with the switch and the splitter, its minimum, its mean and the fraction of the rotation above thresholds.

**Result.** With the station along the Sun line ($\psi$ = 0°) the station sits in the belt of both patches and sees −10 dBi throughout the rotation. As $\psi$ grows the cone sweeps across the patch caps: at $\psi$ = 90° the switched gain averages 4.2 dBi over a rotation and exceeds 3.0 dBi for 65 % of it. With the switch, HIGH at Troll at 5° closes for the whole rotation at every $\psi$; with the splitter it drops out for up to 2.2 % of the rotation at $\psi$ = 15° and about 1 % at larger angles, when the cone crosses an interference null.

**Sanity check.** The worst case, the station along +X, is the belt of both patches, so −10 dBi is expected from the element model; the 13 dB of margin that remains over the HIGH threshold is the same as in the tumbling case.

**Verification.** By analysis, and in the simulator. The configuration's safe-mode rung is LOW (`ttc.yaml` `safe_tier`), which closes in every attitude with either feed for practical purposes.

### 11.6.5 Worked example 11.4: tumbling after separation

**Inputs.** Uniform random attitude; thresholds from Worked example 11.1; the configured ladder, which defaults to LOW in safe mode and makes HIGH unavailable until the antenna-deployed flag and DOWNLINK mode are set (`ttc.yaml` `tm_rate_tiers`).

**Method.** Exceedance at each rung's threshold.

**Result.** With the switch, every rung closes in every attitude at Troll at 5°: the belt's −10 dBi floor is 13 dB above the HIGH threshold and 23.5 dB above the LOW threshold. With a splitter, HIGH would close in 99.0 % of attitudes, LOW in 99.75 % and SAFE in 99.94 %. LOW and SAFE close regardless of the feed for practical purposes, which is the property the configuration claims when it calls the pair quasi-omnidirectional; HIGH closes everywhere only with the switch.

**Sanity check.** This result rests on the −10 dBi floor of E2, which is an assumption about the back radiation of a patch on a finite panel. If the floor were −20 dBi, the switched pair's belt would still clear the HIGH threshold by 3 dB, and the splitter's null fraction would grow.

**Verification.** The floor is the number to measure. Pattern measurements behind the ground plane, on a mock-up with the face panels and wings, close this result (Chapter 14).

### 11.6.6 What the configuration's "quasi-omni" claim means

`ttc.yaml` justifies a single attitude-independent gain of 3.0 dBi by calling the two hemispherical patches quasi-omnidirectional. The analysis supports a narrower statement. The switched pair gives at least 3.0 dBi over 47.9 % of the sphere and at least −10 dBi everywhere; the budget value holds inside a 58.6° cone around each boresight. In nadir pointing, the attitude in which nearly every contact is made, the budget is 1.6 dB optimistic below 22.7° elevation and pessimistic above. In any attitude, every rung closes at the 5° mask with at least 13 dB to spare at Troll if the patches are switched. The configured margins are therefore safe as a statement about closure and inexact as a statement about gain, and the accommodation work turns "attitude-independent" into a computed coverage statistic that can be verified.

### 11.6.7 Design-review findings

**S8-DR-14 — specify the feed as a switch, with a defined default state.** The splitter costs 3 dB at boresight, opens interference nulls deeper than −23 dBi over 1 % of the sphere, and reduces the HIGH margin in nadir pointing from 24.4 dB to 18.7 dB at the mask. The switch closes every rung in every attitude. Options: (a) a latching SPDT switch selecting the nadir patch by default and in safe mode, commanded by attitude logic and by telecommand (recommended; matches E3); (b) a splitter, with `eirp_dbw` reduced by 3.0 dB in `ttc.yaml` and the null fraction recorded as a coverage limitation (author question Q2); (c) two independent transmitter outputs, one per patch, which removes the switch as a single point of failure at the cost of a second PA.

**S8-DR-15 — replace "attitude-independent 3.0 dBi" by a coverage requirement.** The configured gain is the uniform-hemisphere bound and a patch meets it only inside a 58.6° cone. Options: (a) keep 3.0 dBi in the budget and add a verifiable coverage requirement, for example "the S-band antenna subsystem shall provide a right-hand circular gain of at least 3.0 dBi over at least 45 % of the sphere and at least −10 dBi over 100 % of the sphere, with the spacecraft in flight configuration" (recommended); (b) budget with the computed nadir-pointing gain against elevation (Table 11.2), which is more accurate and attitude-specific.

**S8-DR-16 — beacon-to-patch coupling at the beacon's fifth harmonic.** The Friis estimate of the UHF dipole to zenith-patch coupling at 2187.5 MHz is −23.5 dB, 6.5 dB less isolation than the 30 dB Chapter 13 assumed. Options: (a) keep Chapter 13's diplexer receive-arm rejection of 40 dB at 2187.5 MHz as the controlling requirement, which covers either figure (recommended); (b) measure the coupling on the mock-up and update Chapter 13's budget; (c) move the dipole away from the zenith face, which the beacon-pattern finding S8-DR-12 also suggests.

### 11.6.8 How coverage is verified

Coverage is a system property and cannot be verified on the antenna alone. The sequence is: element pattern by test on an isolated patch with a representative ground plane (Chapter 10); combined pattern by analysis with the element patterns and the full-wave body model; a reduced set of measured cuts on a mock-up with the wings, through the belt and the predicted nulls or overlap; and the switching logic by test with the flight software. The coverage requirement of S8-DR-15 is then closed by analysis using measured inputs, which is how a requirement that cannot be tested directly is closed under ECSS verification practice [ECSS_E10_02] (Chapter 14).

---

## Summary

Two antennas on a body combine by adding their complex fields; their path difference makes the combined pattern ripple with a period of about $\lambda/d$, and two circular antennas facing opposite ways add two more cycles of phase round the belt between them. Switching between them gives the larger of the two patterns everywhere; splitting gives 3 dB less at boresight and nulls in the belt. For EOSAT-1, with the E2 patch model at the configured positions, the switched pair gives at least 3.0 dBi over 47.9 % of the sphere and never less than −10 dBi, so every rung, HIGH included, closes in every attitude at Troll at 5°; a splitter would leave HIGH failing in 1 % of attitudes and lose 5.7 dB of margin at the mask in nadir pointing. In the nominal attitude the zenith patch never sees a station, the switch stays on the nadir patch, and the budget's 3.0 dBi is 1.6 dB optimistic at the mask and pessimistic above 22.7° elevation. The wings never block a patch's forward hemisphere if their roots are at the face centres, though they scatter; the beacon dipole couples to the zenith patch more strongly than Chapter 13 assumed. The findings ask the project to specify the switch and its default state, turn "attitude-independent 3.0 dBi" into a verifiable coverage requirement, and measure the dipole-to-patch coupling.

---

## Problems

**11.1** Two patches 0.366 m apart along the body Z axis radiate at 2200 MHz through a splitter. Estimate the angular spacing of the interference lobes in a meridian plane near the equator. Repeat for patches 0.10 m apart and comment on which layout gives a coverage map that is easier to verify with a few measured cuts.

**11.2** A third patch is added on the +X face of EOSAT-1 and the three are switched. Using the E2 model and ideal selection, estimate the fraction of the sphere with gain of at least 3.0 dBi and at least −3 dBi, and compare with the two-patch values. Is the third patch worth its switch, cable and face area?

**11.3** With the wing roots at the centres of the ±Y faces, show geometrically that a deployed wing cannot block the forward hemisphere of either EOSAT-1 patch at any drive angle. What fraction of a patch's power does a wing intercept in the worst case, and where does that power come from? What would change if the hinge were at the edge of the face nearest the nadir patch?

**11.4** In coarse-Sun safe mode a station lies 90° from the Sun line. Using the switched pair, find the mean gain over one rotation and the fraction of the rotation with gain of at least 3.0 dBi. Repeat for a station along the Sun line, and explain the difference from the antenna geometry.

**11.5** Write the switching logic for EOSAT-1's two patches as a flight-software requirement, using only the attitude estimate and the spacecraft's position. Include the hysteresis, the default state, the safe-mode behaviour and the ground override. In nadir pointing, how often does the logic switch?

**11.6** Estimate the coupling between the UHF dipole (centre at (−0.065, 0, 0.15) m, gain 0 dBi at the harmonic assumed) and the zenith patch at 2187.5 MHz with the Friis equation, using the E2 gain of the patch towards the dipole. State why the estimate is only indicative, and how the coupling should be determined.

**11.7** Rewrite the configuration's statement "two hemispherical patches give an attitude-independent 3.0 dBi" as two verifiable requirements, and assign a verification method to each.

### Answers

11.1 About 21.3° for 0.366 m and 78.1° for 0.10 m. The close pair has fewer, broader lobes, which a few cuts can sample; the far pair needs a denser measurement grid.

11.2 Three switched patches: 64.4 % at ≥ 3.0 dBi and 90.5 % at ≥ −3 dBi, against 47.9 % and 82.9 % for two. Every rung already closes everywhere with two, so for EOSAT-1 the third patch adds margin in attitudes that do not need it; it would be justified only if a higher rung or a pointed safe mode needed it.

11.3 The patches are at |z| = 0.183 m, beyond the wings' |z| ≤ 0.171 m extent, and a wing plane through the body's mid-line can only be reached by rays leaving a patch more than 90° from boresight. Worst intercepted power: 1.1 %, all from the −10 dBi floor behind the ground plane. A hinge at the nadir edge would put the wing in the nadir patch's plane, and at some drive angles in its forward hemisphere; the blockage must then be recomputed.

11.4 4.2 dBi mean; 65 % of the rotation at ≥ 3.0 dBi. Along the Sun line: −10 dBi throughout, because +X lies in the belt of both patches.

11.5 For example: "The OBC shall select the S-band patch whose boresight makes the smaller angle with the direction to the Earth's centre, computed from the attitude estimate, with 5° of hysteresis; on entry to safe mode and on loss of attitude knowledge it shall select the nadir patch; the selection shall be overridable by telecommand." In nadir pointing it never switches.

11.6 Distance 52 mm, 130° from the patch boresight, patch gain −10 dBi; path term 13.5 dB; coupling about −23.5 dB. The antennas are in each other's reactive and radiating near fields and the dipole is 2.5 wavelengths long at the harmonic, so the Friis equation does not strictly apply; measure the coupling on a mock-up or compute it with a full-wave model.

11.7 For example: (1) "The S-band antenna subsystem shall provide at least 3.0 dBic RHCP gain over at least 45 % of the sphere in flight configuration" (analysis using measured element patterns, with measured cuts on a mock-up); (2) "… and at least −10 dBi over 100 % of the sphere" (same method, with measurements behind the ground planes).

*[Source: `analysis/ch11_problems.py`, `analysis/ch11_two_patch.py`, `analysis/ch11_pass_switching.py`, `analysis/ch11_coverage_stats.py`]*

## References

- [DESCANSO8] Imbriale, W. A. (ed.), *Spaceborne Antennas for Planetary Exploration*, JPL DESCANSO Series Vol. 8.
- [ECSS_E10_02] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018.
- [NEC4] 4nec2, "NEC2/4 based antenna modeler, analyzer and optimizer".
- [OPENEMS] Liebig, T., *openEMS documentation* (FDTD field solver; Python and Octave interfaces; patch and wire antenna tutorials), version 0.37.0.
