# Chapter 12 — Thermal, Structural and Contamination Interfaces

> **Recommended background.** Chapter 4 (depth of focus and thermal defocus), Chapter 5 (dark current and the cooler law), Chapter 7 (image-quality allocations) and Chapter 9 (stray light near clouds); ECSS-E-ST-31C on thermal control [ECSS-E-ST-31] and ECSS-Q-ST-70-01 on cleanliness and contamination control [ECSS-Q-ST-70-01]. The platform side is S1, *Spacecraft Structures*, and S2, *Spacecraft Thermal Control*. Numbers in this chapter come from `analysis/ch12_*.py` and are listed in `analysis/NUMBERS_ch12.md`.

An optical instrument is designed by the payload team and kept alive by everyone else. The thermal engineer decides how warm the lens barrel runs, the structures engineer decides how stiffly it is held, the product-assurance engineer decides how clean its surfaces stay, and the operations team decides when the cooler is switched on. Each of those decisions changes the image. This chapter turns the image-quality and radiometric results of Parts II and III into interface requirements that the platform disciplines can design to and verify: a focal-plane temperature and its stability, a focus budget expressed as a temperature range, a mount stiffness and an alignment stability, a contamination allocation and a baffle geometry. It closes with the payload interface control document (ICD) that collects them.

EOSAT-1's configuration fixes more of these interfaces than any other part of the instrument. The focal-plane cooler, its setpoint, its readiness band and its limits are in `tcs.yaml`, the imager's thermal island and radiator are in the simulator's thermal network, and the mount, mass and envelope come from the configuration and from volume S1, *Spacecraft Structures*. Taking those values at their word, as this book does throughout, exposes one place where the configuration asks the cooler to do work that a physically isolated focal plane would not need. Section 12.1.4 presents it as a design-review finding.

## Learning outcomes

By the end of this chapter you will be able to:

1. Define the thermal interface of a cooled focal plane (setpoint, stability, readiness band, heat lift and rejection path) and compute its effect on dark signal and on cooler authority.
2. Convert a depth of focus into a focus budget and the budget into a temperature range and an athermalisation requirement on the lens barrel.
3. Specify the mechanical interface of a small optical instrument: mount architecture, first natural frequency, design loads and line-of-sight stability.
4. Set molecular and particulate contamination allocations for optical and cold surfaces and plan decontamination.
5. Size an external baffle from the field of view and the Sun and Earth geometry, and say what it cannot do.
6. Assemble a payload ICD whose entries each carry a value, a source and a verification method.

---

## 12.1 Thermal interfaces

### 12.1.1 The EOSAT-1 focal-plane chain

The detector of a visible and near-infrared imager is cooled for three reasons that Chapter 5 develops: dark signal falls roughly by half for every few kelvin of cooling, the dark offset and gain become stable when the temperature is regulated, and the growth of dark current from displacement damage over the mission is held down. EOSAT-1 regulates its focal plane at −15 °C, commandable between −20 and 0 °C, with a cooler that draws 15 W [`tcs.yaml`, `payload.yaml`]. The chain from the regulated node to the silicon has three temperatures, published as three telemetry parameters (Figure 12.1).

![Figure 12.1](figures/out/fig_P1_12_1_fpa_chain.png)

**Figure 12.1** — The EOSAT-1 focal-plane thermal chain as the simulator models it. The cooler regulates the FPA bracket (0x0408); the cold finger (0x0601) sits 0.5 K below it and the die (0x0617) 0.5 K above the finger because of its own dissipation. The imager node is the sink; it is bolted to the −Z radiator panel and isolated from the frame. The cooler's electrical input is dissipated in the structure.

*[Source: `subsystems/tcs.yaml` (`fpa_envelope`, `network.conductors`, `dissipation`); `subsystems/payload.yaml`; `ch12_thermal_interface.json` T4]*

The configuration keeps health and readiness apart, although the two are often confused. Limits answer whether the hardware is healthy; readiness answers whether it can image. The health band of the FPA node runs from −22 to +14 °C at yellow, which brackets every legitimate state from the coldest commandable setpoint to the uncooled equilibrium of about +11.4 °C. Readiness is narrower and moves with the setpoint: the node must have settled within 1 K below and 5 K above the active setpoint and be at or below −3 °C. At the default setpoint the imaging band is −16 to −10 °C, the loop holds the node to 0.5 K (3σ), and the readiness flag carries 60 s of hysteresis [`tcs.yaml fpa_envelope`; manual 06 §3.1]. A payload engineer writing the thermal interface therefore owns four numbers: the setpoint, the readiness band, the regulation stability and the readiness criterion's dwell. Section 12.5 puts them in the ICD.

The −3 °C imaging limit and the readiness band are science limits. They come from the dark-signal and calibration arguments of Chapters 5 and 10: a dark frame taken at one temperature subtracts correctly from a scene taken at another only if the dark signal changes little between them. The size of that change follows from the doubling model of Chapter 5,

$$D(T) = D_{ref}\,2^{(T - T_{ref})/T_d}$$

with $D_{ref}$ = 200 e⁻/s at −15 °C [EXTENSION X-04] and a doubling temperature $T_d$, which this chapter takes as 7 K, the value Chapter 5 adopts. Table 12.1 evaluates it at the configured line period, 4.098 ms [X-07].

**Table 12.1** — Dark signal of one EOSAT-1 pixel in one line period at four focal-plane temperatures, with its shot noise against the 25 e⁻ read noise [X-04]. Doubling temperature 7 K (Chapter 5).

| Temperature | Dark rate (e⁻/s) | Dark per line (e⁻) | Dark shot noise (e⁻) | Shot noise / read noise |
|---|---|---|---|---|
| −15 °C (setpoint) | 200.0 | 0.82 | 0.91 | 0.036 |
| −10 °C (top of readiness band) | 328.1 | 1.34 | 1.16 | 0.046 |
| −3 °C (imaging limit) | 656.3 | 2.69 | 1.64 | 0.066 |
| +11.5 °C (uncooled) | 2758.3 | 11.30 | 3.36 | 0.134 |

*[Source: `ch12_thermal_interface.py` T5; X-04; X-07]*

The table makes a point that surprises students. At a 4.1 ms dwell even the uncooled detector adds only 3.4 e⁻ of dark shot noise, about a seventh of the read noise. Dark noise alone does not justify the cooler at the beginning of life; the stability of the dark offset does. The dark rate changes by 19.8 e⁻/s per kelvin at the setpoint, so a 5 K drift between a dark frame and a scene changes the dark offset by 0.53 e⁻ per line at −15 °C and by 7.24 e⁻ at +11.5 °C, where the slope is 13.8 times steeper. Add the end-of-life growth of dark current from displacement damage (Chapter 5 §5.5) and the hot pixels that come with it, and the case for regulating at a cold, stable setpoint is made. Whether 15 W is the right price is a separate question, taken up in §12.1.4.

### 12.1.2 Cooler authority: what the simulator's law says

The simulator models the cooler as a heat engine running at a fixed fraction $\eta$ of the Carnot coefficient of performance. Its heat lift at a temperature difference $\Delta T$ below a sink at $T_h$ is

$$Q_c = \eta P \frac{T_h - \Delta T}{\Delta T}$$

where $P$ is the electrical input. In steady state the lift must carry the parasitic leak from the sink through a conductance $UA$, plus the detector's own dissipation $Q_L$:

$$Q_c = UA\,\Delta T + Q_L$$

Equating the two gives a quadratic in $\Delta T$,

$$UA\,\Delta T^2 + (Q_L + \eta P)\,\Delta T - \eta P T_h = 0$$

whose positive root is the largest lift the cooler can hold. The floor it can reach is $T_h - \Delta T$, and the margin to the setpoint is the setpoint minus the floor. The configuration supplies every term: $P$ = 15 W, $\eta$ = 0.23, $Q_L$ = 2.0 W while imaging, and $UA = C/\tau$ = 100 J/K ÷ 120 s = 0.833 W/K from the legacy first-order FPA zone [`tcs.yaml`; `tcs_basic._fpa_achievable_lift_k`].

#### Worked Example 12.1 — EOSAT-1 focal-plane chain and cooler margin

**Inputs.** `tcs.yaml`: `fpa_cooler_power_w` 15.0, `fpa_cooler_carnot_fraction` 0.23, `fpa_imaging_load_w` 2.0, FPA zone C = 100 J/K and τ = 120 s, `fpa_cooler_max_lift_k` 40, `fpa_envelope` (setpoint −15 °C, offsets −0.5/+0.5 K, readiness −1/+5 K, imaging maximum −3 °C). Sink temperatures: the +12 °C reference in the configuration comments, +20 °C, and the imager-node temperatures that volume S2, *Spacecraft Thermal Control*, computes for three operating cases with the full thermal network (Chapter 8 of that volume): +10.9 °C nominal with the cooler off, +16.5 °C with the cooler running, +37.9 °C for hot-case imaging.

**Method.** Solve the quadratic for each sink and load; substitute the root back into the two heat-balance expressions as a check; find by bisection the sink temperature at which the floor equals −15 °C.

**Result.** Table 12.2.

**Table 12.2** — Cooler authority from the simulator's law at six operating points.

| Case | Sink (°C) | Load (W) | Lift (K) | Floor (°C) | Margin to −15 °C (K) |
|---|---|---|---|---|---|
| Reference, idle | +12.0 | 0 | 32.35 | −20.35 | +5.35 |
| Reference, imaging | +12.0 | 2 | 31.24 | −19.24 | +4.24 |
| Warm sink, idle | +20.0 | 0 | 32.83 | −12.83 | −2.17 |
| S2 nominal, cooler off, imaging | +10.9 | 2 | 31.18 | −20.28 | +5.28 |
| S2 cooler running, imaging | +16.5 | 2 | 31.51 | −15.01 | +0.01 |
| S2 hot-case imaging | +37.9 | 2 | 32.76 | +5.14 | −20.14 |

*[Source: `ch12_thermal_interface.py` T1; sinks from S2 Ch. 8]*

The −15 °C setpoint just holds at a sink of +17.69 °C idle and +16.51 °C while imaging; the 2 W imaging load costs 1.11 K of lift at the reference sink. The chain at the setpoint reads −15.0 °C at the bracket, −15.5 °C at the cold finger and −15.0 °C at the die.

**Checks.** (1) The heat-balance residual at each root is below 10⁻¹⁴ W. (2) The three reference cases reproduce the values in the `tcs.yaml` comment (32.35, 31.24 and 32.83 K). (3) Physical sense: the floor rises almost one-for-one with the sink, because the lift itself changes little with $T_h$ at these temperatures; Figure 12.2 shows the near-parallel lines.

![Figure 12.2](figures/out/fig_P1_12_2_cooler_authority.png)

**Figure 12.2** — Achievable focal-plane floor against the imager (sink) temperature for the simulator's cooler law, idle and imaging, with the −15 °C setpoint and the −3 °C imaging limit. The three operating points computed by S2 are marked.

*[Source: `fig_P1_12_2_cooler_authority.py`, reusing `ch12_thermal_interface.lift()`]*

The result is also a thermal requirement on the imager. To keep the readiness band at the default setpoint while imaging, the imager node must stay below about +16.5 °C. S2 shows that the running cooler itself pushes the node to that value, and that hot-case imaging drives it far beyond, where the floor of +5.1 °C sits 8 K above the −3 °C imaging limit. Volume S2 owns those cases and their remedies (its findings S2-DR-11 and S2-DR-17); this book takes from them the operating constraint that Chapter 14 hands to planning.

### 12.1.3 What the cooler would have to be

The configured numbers imply a coefficient of performance. Holding −15 °C against a +12 °C sink is a 27 K lift; through 0.833 W/K that is 22.5 W of parasitic heat, pumped on 15 W of input, a COP of 1.50. The Carnot COP at this lift is $T_c/\Delta T$ = 258.15/27 = 9.561, so the configuration asks for 15.69 % of Carnot. A single-stage bismuth-telluride thermoelectric module at its optimum current reaches

$$\mathrm{COP_{max}} = \frac{T_c}{\Delta T}\,\frac{g - T_h/T_c}{g + 1}, \qquad g = \sqrt{1 + ZT}$$

which for the figure of merit $ZT$ = 0.73 quoted in the simulator's code gives 0.870, well short of 1.50. The check on this expression is its limit: as $ZT \to \infty$, $g \to \infty$ and the ratio of $\mathrm{COP_{max}}$ to the Carnot value tends to one (the script evaluates 0.998 at $ZT$ = 10⁶). The simulator's authors therefore reclassified the cooler as a miniature Stirling machine at 23 % of Carnot, a class that small-satellite cryocoolers do reach (the cryogenic-cooling handbook ECSS-E-HB-31-01 Part 14 surveys the classes [ECSS-E-HB-31-01-14]).

*[Source: `ch12_thermal_interface.py` T2; `tcs_basic.py` docstring]*

That reasoning is internally consistent, and it rests entirely on the parasitic conductance. The 0.833 W/K is the ratio of two parameters of a first-order zone chosen to give a realistic cool-down time constant. It was never derived from the hardware that connects a detector to its surroundings, and it is large.

### 12.1.4 A physical cold stage, and a design-review finding

A packaged detector die on a cold finger loses heat to its warm surroundings by three paths: radiation from its exposed surfaces, conduction through its mechanical supports, and conduction along the flexible harness that carries its signals. Each can be estimated with numbers a designer controls.

- **Radiation.** An exposed package and cold-finger area of 2.4 × 10⁻³ m², gold-plated and facing a low-emittance shield, with an effective emittance pair of 0.05, exchanges $\varepsilon\sigma A(T_h^4 - T_c^4)$ = 0.0148 W across 27 K. Linearised about the mean temperature, $4\varepsilon\sigma T_m^3 A$ = 5.5 × 10⁻⁴ W/K gives 0.0147 W, a second route that agrees to within 1 %.
- **Supports.** Three G10 posts of 3 mm diameter and 10 mm length ($k$ = 0.29 W m⁻¹ K⁻¹) conduct 6.1 × 10⁻⁴ W/K.
- **Harness.** Forty copper traces of 100 µm × 35 µm over 50 mm conduct 1.12 × 10⁻³ W/K.

The sum is 2.28 × 10⁻³ W/K. All of these inputs are assumptions of a representative design, stated in the script; none is an EOSAT-1 configuration value. To cover a detector window, a filter assembly mounted on the cold stage, larger harnesses and workmanship, this chapter adopts a design value of 0.05 W/K, 21.9 times the bottom-up sum and the same value that S2 uses for its physical-routing case.

With 0.05 W/K the heat to pump at a 27 K lift while imaging is 0.05 × 27 + 2.0 = 3.35 W. A Stirling machine at 23 % of Carnot needs 1.52 W of input to lift it; a thermoelectric module at its optimum COP of 0.870 needs 3.85 W, or 4.81 W with an 80 % efficient driver. The configured 15 W is 3.1 times the thermoelectric need and nearly ten times the Stirling need, and the configured parasitic conductance is 16.7 times the adopted design value.

*[Source: `ch12_thermal_interface.py` T3]*

> **Design-review finding P1-DR-15 — the cooler allocation rests on a lumped parasitic conductance.**
> *Observation.* The cooler's 15 W input and its reclassification from thermoelectric to Stirling follow from the parasitic conductance $UA$ = 0.833 W/K of the FPA zone, which is a time-constant parameter. A physically isolated cold stage leaks about 2.3 × 10⁻³ W/K (bottom-up) or 0.05 W/K with a factor-of-twenty allowance; with the latter a single-stage thermoelectric cooler holds −15 °C against a +12 °C sink on 4.81 W including its driver.
> *Consequences.* The power budget carries about 10 W more than the physics needs whenever the cooler runs, which is part of what limits the imaging duty cycle to 77 % of an orbit (manual 06 §3.2). The 15 W is dissipated in the structure, warming the bus (S2 Ch. 10 computes about 13 K on the structure node). A Stirling cooler brings exported vibration that a thermoelectric module does not, which matters for the jitter allocation of Chapter 7. The lifted heat is not routed through the network (S2-DR-07), so the imager node's temperature in the simulator does not reflect it.
> *Options.* (a) Keep the configuration as a deliberate teaching abstraction and say so in the payload manual: the operating behaviour (finite, visible margin; struggling cooler under load) is what the training needs. (b) Re-derive the FPA zone with $C$ ≈ 10 J/K and $UA$ ≈ 0.05 W/K, keep the readiness behaviour by retuning the control law, and reduce the cooler allocation to about 5 W; S3 then recomputes the imaging duty cycle and S2 the bus temperatures. (c) Keep 15 W as an end-of-life allocation and state the margin it carries.
> *Recommendation.* (a) for the simulator now, with (b) as the hardware baseline that this book's design follows. The decision belongs to the author; nothing in `sim/` is changed.
> *Status (4 December 2026).* The hardware cooler class of option (b) is adopted: `payload.yaml` specifies `fpa_cooler_type: thermoelectric`, which also closes L1-DR-10 (a US-origin mechanical cryocooler would be USML XV(e)(4)). The 15 W allocation and the simulator's law are unchanged, as option (a) recommends; re-deriving the FPA zone and the allocation stays open.

A second consequence of the chain concerns cool-down. The configuration measures 377 s from the uncooled equilibrium to the readiness flag, including its 60 s hysteresis, and about 10 minutes to settle at the setpoint (manual 06 §3.1); the planner books 480 s of cooler lead time in every imaging activity [`activity_types.yaml imaging_pass`]. A physical cold stage with a heat capacity near 10 J/K would cool faster for the same lift, so the planning lead time is set by the model's 100 J/K. If option (b) were adopted, the 480 s lead would shrink, and with it the cooler energy per image.

### 12.1.5 Lens-barrel temperature and focus

The second thermal interface is the temperature of the optics. A refractive lens held in a barrel focuses at a distance that changes with temperature for two reasons: the barrel expands and carries the detector with it, and the lens's focal length changes because both the glass and its refractive index change with temperature. Write the barrel's expansion coefficient $\alpha_b$ and the lens's thermal focal coefficient $\kappa = (1/f)(\mathrm{d}f/\mathrm{d}T)$. For a single thin element, $\kappa = \alpha_g - (\mathrm{d}n/\mathrm{d}T)/(n-1)$, where $\alpha_g$ is the glass's expansion coefficient. The detector moves by $\alpha_b f\,\Delta T$ and the focus by $\kappa f\,\Delta T$, so the defocus is

$$\Delta z = f\,(\alpha_b - \kappa)\,\Delta T$$

The check is dimensional (millimetres × K⁻¹ × K) and by limiting case: a barrel whose expansion matches the lens's focal coefficient is athermal and the defocus vanishes, which the script confirms. A real multi-element lens has a $\kappa$ that the optical designer computes from the glass catalogue. This chapter uses the singlet of Chapter 4 (Worked Example 4.4: $n$ = 1.517, $\alpha_g$ = 7.1 ppm/K, $\mathrm{d}n/\mathrm{d}T$ = 1.7 ppm/K, all assumed), which gives $\kappa$ = +3.81 ppm/K, and shows the sensitivity to it.

The allowance for $\Delta z$ comes from the depth of focus. Chapter 4 derives the quarter-wave criterion $\pm 2\lambda N^2$, which at N = 2.8 [X-02] is ±6.95 µm at 443 nm, the tightest band, rising to ±13.56 µm at 865 nm [NUMBERS.md H4]. Thermal defocus is one of several contributors.

#### Worked Example 12.2 — Thermal defocus budget against the depth of focus

**Inputs.** f = 84.5 mm [`payload.yaml`]; N = 2.8 [X-02]; depth of focus ±6.95 µm at 443 nm; focus-setting uncertainty equal to the depth of focus divided by a test-uncertainty ratio of 4 (Chapter 13, 1.74 µm); launch shift 2.0 µm, detector flatness and tilt over the 45 mm line 3.0 µm and residual field curvature 2.0 µm (all assumed); imager bulk temperature range +10.9 to +37.9 °C (S2 Ch. 8); barrel materials with typical expansion coefficients (aluminium 6061 23.6 ppm/K, Ti-6Al-4V 8.6 ppm/K, Invar 36 1.3 ppm/K, assumed handbook values); lens focal coefficient κ = +3.81 ppm/K (the Chapter 4 singlet).

**Method.** Combine the non-thermal contributors by root-sum-square; the thermal remainder is what is left of the depth of focus. Set focus at the middle of the predicted range, so the half-swing is 13.5 K, and compare $f|\alpha_b - \kappa| \times 13.5$ K with the remainder. Finally, invert to find the largest residual coefficient $|\alpha_b - \kappa|$ that fits, which does not depend on the assumed κ.

**Result.** The non-thermal items combine to 4.47 µm, leaving a thermal remainder of 5.31 µm. Table 12.3 gives the defocus per material.

**Table 12.3** — Thermal defocus at 443 nm for three barrel materials, κ = +3.81 ppm/K, focus set at +24.4 °C.

| Barrel | Defocus (µm/K) | Defocus at ±13.5 K (µm) | Allowed half-range (K) | Within 5.31 µm? | At κ = 0 / 6 ppm/K (µm) |
|---|---|---|---|---|---|
| Aluminium 6061 | +1.672 | 22.57 | 3.2 | no | 26.92 / 20.08 |
| Ti-6Al-4V | +0.405 | 5.46 | 13.1 | no | 9.81 / 2.97 |
| Invar 36 | −0.212 | 2.87 | 25.0 | yes | 1.48 / 5.36 |

*[Source: `ch12_defocus.py` D1–D3]*

The athermalisation requirement that follows is $|\alpha_b - \kappa| \le$ 4.66 ppm/K across the lens–barrel system.

**Checks.** (1) Recombining the RSS of the fixed items and the remainder gives 6.946 µm, the depth of focus. (2) A matched barrel gives zero defocus. (3) Order of magnitude: 84.5 mm × 20 ppm/K is 1.7 µm/K, so an aluminium barrel on a 27 K swing defocuses by about 46 µm peak to peak, several depths of focus, as the table shows.

Figure 12.3 shows the focus shift across S2's predicted range.

![Figure 12.3](figures/out/fig_P1_12_3_defocus_T.png)

**Figure 12.3** — Focus shift against imager bulk temperature for three barrel materials with the Chapter 4 singlet's focal coefficient of +3.81 ppm/K, focus set at +24.4 °C. The horizontal band is the thermal allocation at 443 nm; the vertical band is the imager range predicted by S2.

*[Source: `fig_P1_12_3_defocus_T.py` from `ch12_defocus.json`]*

The example refines extension X-01, which proposed "titanium or invar-matched barrel for athermal focus", and Chapter 4, which chose titanium. With the Chapter 4 singlet a titanium barrel leaves a residual of 4.79 ppm/K, just above the 4.66 ppm/K allowed, and defocuses by 5.46 µm at the ends of S2's range against a 5.31 µm remainder. Chapter 4 allocated half the depth of focus (3.47 µm) to thermal defocus and so asked S2 to hold the lens within ±8.6 K of the focus-setting temperature; S2's predicted range is ±13.5 K. The two chapters' allocations differ because this chapter budgets the other contributors explicitly, and both lead to the same conclusion.

> **Design-review finding P1-DR-16 — a titanium barrel does not hold focus over the predicted imager temperature range.**
> *Observation.* S2 predicts the imager node between +10.9 and +37.9 °C. A titanium barrel with the Chapter 4 singlet defocuses by 0.405 µm/K, 5.46 µm at ±13.5 K, against a thermal remainder of 5.31 µm (this chapter's budget) or 3.47 µm (Chapter 4's half-depth-of-focus allocation, which allows ±8.6 K).
> *Options.* (a) Require of the lens supplier a lens–barrel residual of at most 4.66 ppm/K (an athermal glass set in titanium, or an Invar-compensated mount), which this chapter recommends. (b) Narrow the imager's temperature range by thermal control of the imager island (a heater for the cold cases, the hot-season imaging limits of S2-DR-11 for the hot case), which S2 would own. (c) Refocus in flight with a focus mechanism, which adds a mechanism and a failure mode and is not recommended for a 6U instrument.
> *Recommendation.* (a), with the requirement verified in thermal vacuum (Chapter 13 §13.3.2). The margin of the result depends on the assumed glass, so the finding is a requirement on the design and does not condemn titanium.

The requirement passed to the optical design is the residual coefficient, 4.66 ppm/K, and the requirement passed to S2 is the bulk range. Axial and radial temperature gradients need their own allocations once a design exists: an axial gradient along the barrel, which defocuses by $f\alpha_b\Delta T_{axial}$ times the fraction of the barrel length involved, and a radial gradient across a lens element, which bends its index profile and adds spherical aberration. Both are small for a lens on a radiator-coupled island with no internal heat sources, but they are the reason ECSS-E-ST-31C asks for the predicted temperature distribution, in addition to a bulk temperature, as the basis of the thermal design [ECSS-E-ST-31].

### 12.1.6 Thermal requirements and their verification

The thermal interface reduces to a short list of requirements, each with a verification method in the sense of ECSS-E-ST-10-02 [ECSS-E-ST-10-02]:

- FPA setpoint −15 °C, commandable −20 to 0 °C; regulation ±0.5 K (3σ) at the bracket. Verified by test in thermal vacuum and confirmed in commissioning (COM-010 Step 7 checks peak-to-peak below 1 K over 10 minutes).
- Readiness: within −1/+5 K of the active setpoint and at or below −3 °C for 60 s. Verified by test and by inspection of the on-board logic.
- Imager node operating range for focus: within the predicted +10.9 to +37.9 °C with focus set at its centre, provided the lens–barrel residual coefficient is at most 4.66 ppm/K. Verified by analysis (thermal model, S2) and by test (focus through temperature in thermal vacuum, Chapter 13 §13.3.2).
- Imager node at or below +16.5 °C during imaging at the default setpoint, for cooler margin. Verified by analysis, with the hot case owned by S2.
- Cooler heat rejection to the structure, 15 W allocated. Verified by analysis and by the power and temperature telemetry of thermal vacuum.

The temperature ladder that turns these predictions into test levels (calculated, predicted, design, acceptance, qualification) is the ECSS-E-ST-31C ladder that Chapter 13 applies with the C2O tool `testlevels`.

## 12.2 Structural interfaces

### 12.2.1 Kinematic and bipod mounts

An optical instrument must be held so that the spacecraft's distortions do not reach the optics. A rigid bolted joint over four feet constrains twelve degrees of freedom where six suffice; when the spacecraft panel bends or expands, the extra constraints force the instrument baseplate to bend with it, and the line of sight moves or the lens decentres. A kinematic mount constrains exactly six degrees of freedom. The common realisation for instruments of a few kilograms is three bipods: each bipod is a pair of flexure blades or struts meeting at a point, stiff along its two legs and compliant in the other directions, so that three of them fix the instrument while letting the baseplate and the panel expand differently without stress. Titanium is the usual flexure material because its expansion coefficient sits between those of aluminium structures and glass and its fatigue strength is high.

A 6U CubeSat imager of 1.1 kg rarely gets a true kinematic mount, for reasons of volume and cost. S1 places it on a machined 6061-T6 bracket at the −Z deck with four M3 A286 fasteners and a first-mode design target of 300 Hz (S1 extension E-13). The thermal network places it on the −Z radiator with 1.5 W/K and isolates it from the frame with 0.02 W/K [`tcs.yaml`]. The two are compatible if the bracket sits on the isolated radiator deck, which the −Z panel's own 0.04 W/K link to the frame implies. What the payload team must ask of that bracket is the subject of the next two subsections: stiffness enough to survive launch with its alignment intact, and thermal stability enough to hold the line of sight between calibrations.

### 12.2.2 First mode and launch loads

The mount must keep the instrument's first natural frequency away from the spacecraft's modes and from the band where the launch environment carries most energy, and it must carry the loads. The random-vibration response of a single-degree-of-freedom system of natural frequency $f_n$ and amplification $Q$ to an input acceleration spectral density $W(f_n)$ is given to good accuracy by Miles' equation,

$$g_{rms} = \sqrt{\frac{\pi}{2}\, f_n\, Q\, W(f_n)}$$

Its check is the exact integral of the SDOF transmissibility over the input spectrum, which the C2O tool `testlevels` (tool T5, `tools/testlevels/`) computes alongside it. The tool also builds the test level from the launch environment, so this book's numbers agree with S1 and V1, which use the same tool.

#### Worked Example 12.3 — First mode and loads for the instrument mount

**Inputs.** Imager mass 1.1 kg [`tcs.yaml` payload node]. Random environment: the SpaceX rideshare dispenser maximum predicted environment (MPE) of 5.57 grms, the series reference launch [EOSAT1_SERIES_BASELINE], as held in `tools/testlevels/examples/eosat1/spx_rpug_v11_environment.yaml`. Protoflight level per GEVS: MPE + 3 dB, enveloped with the GEVS workmanship spectrum [GEVS]. Quasi-static lateral load 17 g (series baseline). Amplification Q = 10 (assumed). Candidate first modes 100, 200 and 300 Hz.

**Method.** `testlevels.random_level(…, "protoflight", "gevs")` for the level; `miles` and `sdof_grms` for the response; 3σ peak and equivalent static load $m g_0 \times 3 g_{rms}$.

**Result.** The protoflight level is 8.19 grms with a 60 s duration per axis, and the workmanship spectrum governs between 59.9 and 667.3 Hz, so the input density is 0.04 g²/Hz at all three candidate modes. Table 12.4 gives the response.

**Table 12.4** — Random response of the 1.1 kg imager at three mount frequencies under the protoflight level, Q = 10.

| f_n (Hz) | Miles (grms) | Exact SDOF (grms) | 3σ (g) | Equivalent static load (N) |
|---|---|---|---|---|
| 100 | 7.93 | 7.84 | 23.8 | 257 |
| 200 | 11.21 | 11.20 | 33.6 | 363 |
| 300 | 13.73 | 13.74 | 41.2 | 444 |

*[Source: `ch12_structure.py` S1–S2, using `tools/testlevels`]*

The quasi-static lateral load is 183 N, so random vibration governs the mount design at every candidate frequency. Raising the mode raises the random load, because the input spectrum is flat there; the reason to raise it anyway is decoupling. A first mode above twice the highest spacecraft mode that couples to it (the octave rule of practice, an assumption here) keeps the instrument from amplifying the spacecraft's response, and S1's 300 Hz target satisfies it for a 6U structure whose modes S1 computes. The payload interface requirement is therefore: first mode at least 300 Hz hard-mounted, designed to 41.2 g (3σ) in each axis at protoflight level, with the mount's alignment verified before and after vibration (Chapter 13 §13.3.1).

**Checks.** (1) The protoflight level reproduces the series baseline's 8.19 grms. (2) Miles and the exact SDOF integral agree within 1.2 % at 100 Hz and to 0.1 % at 200 and 300 Hz; the larger difference at 100 Hz is expected, because the spectrum is not flat there over the bandwidth of the resonance. (3) Dimensional: grms is the square root of Hz × (g²/Hz).

The sine environment adds a second constraint. The rideshare sine MPE runs to 100 Hz at 1.5 g lateral; problem 12.4 shows that keeping the response below 2.0 g at Q = 10 needs a first mode of at least 199.7 Hz, which the 300 Hz target also satisfies.

### 12.2.3 Alignment stability and line of sight

The internal alignment of the lens elements and the focal plane sets image quality and was budgeted in Chapter 4. The external alignment, between the instrument's line of sight and the star trackers that determine attitude, sets geolocation, and it is the subject of this section. Chapter 2 showed that the FINE_POINT pointing error of 0.007° displaces the image by 62.7 m, 1.88 GSD [NUMBERS.md H6]. A static misalignment between imager and star tracker is calibrated out in commissioning with ground control points (Chapter 14 §14.2.4); what cannot be calibrated is the part that varies around the orbit and with the seasons, so the interface requirement is on stability.

Take an allocation of a quarter of an IFOV, 16.27 µrad, for orbital and seasonal thermo-elastic variation of the imager–star-tracker line of sight. If two mount feet 80 mm apart expand differently by $\delta$, the instrument tilts by $\delta/b$; the allowable differential is 16.27 µrad × 80 mm = 1.302 µm. A 20 mm aluminium foot expands 0.472 µm per kelvin, so the two feet may differ by at most 2.8 K; titanium feet at 0.172 µm/K allow 7.6 K. Each kelvin of foot-to-foot difference tilts the line of sight by 5.9 µrad on aluminium and 2.15 µrad on titanium.

*[Source: `ch12_structure.py` S3]*

Those numbers pass two requirements to other volumes. To S2: the temperature difference across the imager's mount, between the hottest and coldest foot, at most 2.8 K for an aluminium bracket (7.6 K for titanium). To S4, *Attitude Determination and Control*: the star trackers' own mounting stability must be budgeted in the same quarter-IFOV, or the allocation split between them. The bracket on the radiator deck helps both: it shares the radiator's temperature, and its gradient is set by the 1.5 W/K coupling and the imager's 5.5 W dissipation, which S2 can compute.

## 12.3 Contamination

### 12.3.1 Particulate and molecular budgets

Contamination reduces the signal and adds scattered light. Molecular contamination (outgassed organics, silicones, plasticisers) condenses as a thin film that absorbs, most strongly in the blue and ultraviolet. Particulate contamination (dust, fibres, flakes) obscures and scatters. ECSS-Q-ST-70-01 requires a cleanliness and contamination control plan in which the end-of-life performance requirement is allocated as contamination budgets to the phases of the programme (manufacture, integration, test, launch, orbit) and the surfaces at risk [ECSS-Q-ST-70-01]. The payload team's contribution is the performance end of that chain: how much transmittance loss the radiometry can tolerate, and on which surfaces.

A thin absorbing film of thickness $t$ and extinction coefficient $k$ transmits

$$T = \exp\left(-\frac{4\pi k t}{\lambda}\right)$$

so for small losses the fractional loss is $4\pi k t/\lambda$, inversely proportional to wavelength. Contaminant extinction coefficients vary with composition and with exposure to ultraviolet, which darkens many organic films; this chapter assumes $k$ = 0.01 across the band and a film density of 1 g/cm³.

#### Worked Example 12.4 — Molecular contamination at 443 nm and the decontamination heater

**Inputs.** $k$ = 0.01 and ρ = 1 g/cm³ (assumed); bands 443/560/665/865 nm [`mission.yaml`]; two sensitive surfaces, the front element's outer face and the cold filter-and-die window, sharing an end-of-life allocation of 2 % transmittance loss at 443 nm (an allocation chosen here); signal at the IOCCG typical radiance at 443 nm, 11 374 e⁻, with 25 e⁻ read noise [NUMBERS.md H3].

**Method.** Invert the film law for a 1 % loss; evaluate it across the bands; compute the SNR at 443 nm with and without the full 2 % loss using the linear camera model of Chapter 5.

**Result.** A 1 % loss at 443 nm needs a film 35.4 nm thick, an areal mass of 3543 ng/cm². The same film costs 0.792 % at 560 nm, 0.667 % at 665 nm and 0.513 % at 865 nm. Splitting 2 % between two surfaces allows 1.005 % each, 35.6 nm per surface. At end of life the 443 nm full-resolution SNR falls from 103.8 to 102.7, a change of −1.06 %.

**Checks.** (1) The first-order expansion gives 0.01005 for the 1 % case, matching $-\ln(0.99)$. (2) The SNR change sits close to the shot-noise limit −1.01 % ($\sqrt{0.98} - 1$), as it should where shot noise dominates. (3) Wavelength scaling: the 865 nm loss is 443/865 = 0.512 of the 443 nm loss.

*[Source: `ch12_contamination.py` K1–K2]*

The SNR consequence is small. The calibration consequence is larger: a 2 % transmittance loss that grows after launch is an absolute-calibration drift of 2 % in the blue, and IOCCG-13's goal for top-of-atmosphere radiance after vicarious adjustment is 0.5 % [IOCCG-13]. A contamination film is therefore one of the degradations the lunar and vicarious trending of Chapters 10 and 14 must track, and its blue-heavy spectral signature, with the loss at 865 nm about half that at 443 nm, is how the trending recognises it.

Particulates act geometrically: the fractional transmittance loss equals the fraction of the surface area covered, so a 1 % loss corresponds to 10 000 ppm of area coverage. A loss that large would mean visible contamination; the more stringent particulate limits come from scatter, because light scattered by particles on the front element reaches the focal plane from bright scenes outside the field (§12.4). ECSS-Q-ST-70-01 is the reference for converting a scatter or obscuration limit into a cleanliness level for the integration area, and V1, *Assembly, Integration and Test*, proposes an ISO class 8 cleanroom with local protection of the imager aperture (V1 extensions).

### 12.3.2 Cold surfaces, outgassing and decontamination heating

The focal plane is the coldest surface inside the instrument. At −15 °C it sits 26 to 53 K below the imager body (+10.9 to +37.9 °C), so any molecular species outgassing from the lens cell adhesives, the harness or the structure that reaches it condenses there in preference to anywhere else. The defences, in order of effectiveness, are:

1. **Material selection.** Every non-metallic material inside the instrument and near the aperture is screened by the thermal-vacuum outgassing test of ECSS-Q-ST-70-02, whose usual acceptance criteria are a recovered mass loss below 1.0 % and collected volatile condensable material below 0.10 % [ECSS-Q-ST-70-02]; selection follows ECSS-Q-ST-70-71 [ECSS-Q-ST-70-71]. Adhesives and potting near the cold stage need the strictest choice.
2. **Bake-out.** Sub-assemblies are baked in vacuum before integration, and the integrated instrument during its thermal-vacuum test, with a cold plate or quartz-crystal microbalance to show that the outgassing rate has fallen.
3. **Venting and geometry.** Vent paths that lead outgassing away from the optics and the cold stage, and a cold stage enclosed so that it sees as little warm organic surface as possible.
4. **Operations.** Keep the focal plane warm while the spacecraft outgasses after launch, and warm it to drive off a deposit if one forms.

EOSAT-1's operations already embody the fourth defence. The cooler stays off through LEOP and the first eight commissioning cards: COM-010, which starts it, follows COM-009 and the whole platform checkout, which O1 plans at two to four weeks (O1 Ch. 12 §12.2.3, Ch. 15). The spacecraft has a decontamination function, `TCS_DECONTAMINATION_START`, which drives the FPA node towards a commanded target, typically +50 °C, with the cooler overridden and parameter 0x0418 set [`tc_catalog.yaml`; `tcs_basic.py`]. The FPA's red-high limit of +17 °C is passed during a bake-out by design; the payload manual tells the operator that a temperature above +17 °C with 0x0418 set is a bake-out, and without it a lost radiator path (manual 06 §6.1). Chapter 14 uses the function in the trending response to a blue-heavy throughput loss.

## 12.4 Stray light and baffles

Stray light is any signal that reaches a pixel from somewhere other than its own ground footprint through the designed optical path. For an ocean-colour imager it is a radiometric error of the first order, because the water-leaving radiance is a small fraction of the top-of-atmosphere signal (Chapter 9) and the nearest bright cloud or coastline can be a hundred times brighter than the ocean pixel beside it. The sources divide by where they are: the Sun and Moon, the Earth outside the field of view, and the scene inside the field (ghosts from lens-surface reflections, scatter from contamination and surface roughness, the adjacency effect that Chapter 9 treats).

An external baffle keeps direct light from sources well outside the field off the front element. Consider a straight cylindrical or conical baffle of length $L$ in front of a front element of diameter $D_f$, with its aperture just large enough to pass the full field of half-angle $\theta_h$, so the aperture radius is $r_a = D_f/2 + L\tan\theta_h$. A parallel beam at angle $\theta_s$ from the axis, entering at the edge of the aperture, travels $L\tan\theta_s$ sideways before reaching the lens plane. No part of the beam touches the front element if $L\tan\theta_s \ge r_a + D_f/2$, which gives

$$L \ge \frac{D_f}{\tan\theta_s - \tan\theta_h}$$

The derivation is two-dimensional, in the plane containing the axis and the source, which is the worst case. Its check, in the script, samples rays across the aperture and confirms that the front element is lit at 0.99 L and dark at 1.01 L for every exclusion angle tested.

The EOSAT-1 front element is larger than the 30.2 mm entrance pupil, because a wide-field lens has its pupil inside: in Chapter 3's paraxial layout the entrance pupil lies 49.0 mm behind the front group, so $D_f$ = 30.2 + 2 × 49.0 × tan 14.93° = 56.3 mm, which is the clear aperture Chapter 3 computes for that group by ray trace (56.3 mm), an independent check. Figure 12.4 and the following list give the required length.

- Sun at 30° from the boresight: L = 181.2 mm, aperture 152.9 mm, wider than the 98.3 mm envelope of the instrument and longer than its whole 176.5 mm length.
- 45°: 76.8 mm, aperture 97.2 mm, just inside the envelope width.
- 52.81° (the limb during a 14.93° roll): 53.6 mm, aperture 84.9 mm.
- 60°: 38.4 mm, aperture 76.8 mm.
- 67.74° (the Earth's limb): 25.9 mm, aperture 70.1 mm.

*[Source: `ch12_baffle.py` B1–B3]*

![Figure 12.4](figures/out/fig_P1_12_4_baffle.png)

**Figure 12.4** — Left: a straight baffle with 45° Sun exclusion on the EOSAT-1 front element; the dashed ray is the limiting one. Right: required length against the exclusion angle, with the instrument envelope and the angular radius of the Earth seen from 513 km.

*[Source: `fig_P1_12_4_baffle.py` from `ch12_baffle.json`]*

The geometry of a nadir-pointing spacecraft settles the requirement. Seen from 513 km the Earth's disc has an angular radius of $\arcsin(R_E/(R_E + h))$ = 67.74° (70.05° to the top of a 100 km atmosphere). While the Sun is above the limb it is at least that far from the nadir boresight, so in nadir pointing a 25.9 mm baffle keeps direct sunlight off the front element. The baffle requirement is then set by the other attitudes the instrument must survive or work in: off-nadir rolls up to the planner's 14.93° (`planner.yaml max_off_nadir_deg`) reduce the Sun's angle by up to that much, to 52.81° if the Sun sits at the limb during a roll, which needs a 53.6 mm baffle; and the inertial attitude of a lunar calibration puts the Sun roughly opposite the Moon, far from the boresight near full Moon (Chapter 10 §10.3.4).

The external baffle cannot exclude the Earth itself. Everything between the edge of the field (14.93°) and the limb (67.74°) is bright Earth, clouds included, and it floods the front element at every instant. That out-of-field light is controlled inside the instrument, by a field stop at an intermediate image if the optical form has one, by black, low-scatter coatings and threaded or vaned barrel walls, by anti-reflection coatings that suppress ghosts, and by the cleanliness of §12.3. The specification that captures it is a stray-light requirement on the instrument as a whole, verified by test with a bright extended source moved outside the field. Chapter 9 sets its value from the adjacency error an ocean pixel near a cloud can tolerate.

## 12.5 The payload ICD

An interface control document records, for each interface between the payload and another subsystem, what each side provides and needs, with a value, its source and its verification. ECSS-E-ST-10 makes the ICD a configuration-controlled product of system engineering [ECSS-E-ST-10]. Table 12.5 is the thermal, structural and contamination part of the EOSAT-1 payload ICD, written from the analysis of this chapter. The electrical and data entries (power modes, telemetry, SpaceWire) come from Chapters 5 and 11, with one exception. The supply rail is listed here as ICD-EL-01, because finding P1-DR-18 of Chapter 1 left it to this ICD to state what the camera needs.

**Table 12.5** — Payload ICD entries: thermal, structural, contamination and stray light, with the supply rail. Method codes per ECSS-E-ST-10-02: A analysis, T test, I inspection, R review of design.

| ID | Interface | Requirement on the other side (or on the payload) | Value | Source | Method |
|---|---|---|---|---|---|
| ICD-TH-01 | Payload–TCS | FPA setpoint and command range | −15 °C; −20…0 °C | `tcs.yaml fpa_envelope` | T |
| ICD-TH-02 | Payload–TCS | FPA regulation stability at the bracket | ±0.5 K (3σ) | `tcs.yaml` | T |
| ICD-TH-03 | Payload–TCS | Readiness criterion | −1/+5 K of setpoint and ≤ −3 °C, 60 s | `tcs.yaml`, manual 06 | T, I |
| ICD-TH-04 | Payload–TCS | Imager node range for focus (focus set at centre) | +10.9 … +37.9 °C | S2 Ch. 8; §12.1.5 | A, T |
| ICD-TH-05 | Payload–TCS | Imager node during imaging, for cooler margin at −15 °C | ≤ +16.5 °C | WE 12.1 | A |
| ICD-TH-06 | Payload–TCS | Foot-to-foot temperature difference across the mount | ≤ 2.8 K (Al) / 7.6 K (Ti) | §12.2.3 | A |
| ICD-TH-07 | Payload–structure | Cooler heat rejection to the frame | 15 W allocated | `tcs.yaml dissipation` | A, T |
| ICD-TH-08 | Payload (internal) | Lens–barrel residual thermal focal coefficient | ≤ 4.66 ppm/K | WE 12.2; P1-DR-16 | A, T |
| ICD-ST-01 | Payload–structure | First natural frequency, hard-mounted | ≥ 300 Hz | S1 E-13; WE 12.3 | A, T |
| ICD-ST-02 | Payload–structure | Design load per axis (protoflight random, 3σ) | 41.2 g | WE 12.3 | A, T |
| ICD-ST-03 | Payload–structure | Conductance imager to frame / to −Z radiator | 0.02 W/K / 1.5 W/K | `tcs.yaml` | A, T |
| ICD-ST-04 | Payload–AOCS | Imager–star-tracker line-of-sight stability (orbital and seasonal) | ≤ 16.27 µrad (0.25 IFOV) | §12.2.3 | A |
| ICD-CC-01 | Payload–PA | End-of-life transmittance loss from contamination at 443 nm | ≤ 2 % over two sensitive surfaces | WE 12.4 | A, I |
| ICD-CC-02 | Payload–PA | Outgassing screening of materials inside the instrument | RML < 1.0 %, CVCM < 0.10 % | ECSS-Q-ST-70-02 | I, T |
| ICD-CC-03 | Payload–operations | Cooler off until platform commissioning complete; decontamination available | COM-010 after COM-009; `TCS_DECONTAMINATION_START` | O1 Ch. 15; `tc_catalog.yaml` | R |
| ICD-SL-01 | Payload–AOCS/operations | Sun exclusion from the boresight in any imaging or calibration attitude, with the baffle length that provides it | ≥ 52.81° with a 53.6 mm baffle (§12.4) | `ch12_baffle.py` | A |
| ICD-SL-02 | Payload–mission | Stray-light requirement for out-of-field Earth | set in Chapter 9 | Ch. 9 | T |
| ICD-EL-01 | Payload–EPS | Supply rail at the camera's power connector | Regulated 5 V ± 250 mV at 1.5 A or more by the sister product's sheet (to be confirmed for the TriScape100); 1.1 A at the 5.5 W imaging load. The configuration defines no payload rail on the 24.0–33.6 V bus | [SIMERA-MS100]; `eps.yaml`; P1-DR-18 | R, T |

*[Source: this chapter's scripts; configuration files as listed]*

The ICD-SL-01 entry pairs an attitude constraint with a baffle length. A shorter baffle saves envelope: 25 mm, for instance, excludes the Sun only beyond 68.3°, which even nadir pointing does not quite guarantee and a rolled capture does not. If the operations side cannot promise 52.81°, the baffle must grow, and the 176.5 mm envelope sets the limit. Writing the entry this way makes the trade visible to both sides.

ICD-EL-01 is an open entry, and it is in the table for that reason. The value in it is what the camera of the reference family asks for; the other side of the interface, the rail that the power system delivers on the switched payload line, has no value in `eps.yaml`, and the converter that would make 5 V from a 24.0 to 33.6 V bus is in no budget (P1-DR-18). The same comparison of a unit's stated input range with the bus has produced two more findings in the series, which the owner ruled on 15 December 2026 are to be taught as design-review findings with no design fix: the reference S-band transceiver is stated for 11 to 28 V and the iodine thruster for 12 to 28 V, and the bus is above 28 V whenever the battery is above 41.7 % state of charge (S8-DR-24, S3-DR-28 and S3-DR-29). An ICD supply row has the same content for every unit: the range the unit accepts, the range the bus delivers over the battery's whole window, and the test that shows the unit working at both ends.

## Summary

The thermal interface of EOSAT-1's focal plane is fully specified by its configuration: a −15 °C setpoint regulated to 0.5 K, a readiness band of −1/+5 K with a −3 °C ceiling, and a cooler whose authority the simulator computes from a Carnot-fraction law. That law, applied to S2's imager temperatures, shows the setpoint holding only while the imager stays below about +16.5 °C during imaging, which becomes an operating constraint. At a 4.1 ms dwell, dark noise alone does not justify cooling; stability and end-of-life dark-current growth do. The configured 15 W and the Stirling classification follow from a lumped parasitic conductance of 0.833 W/K, against about 0.05 W/K for an isolated cold stage, for which a thermoelectric cooler needs under 5 W (finding P1-DR-15).

Focus sets the second thermal requirement. The 443 nm depth of focus of ±6.95 µm leaves 5.31 µm for thermal defocus after setting, launch, flatness and field-curvature allowances; over S2's predicted 27 K range this demands a lens–barrel residual coefficient of 4.66 ppm/K, which an aluminium barrel misses by a factor of four and a titanium barrel with a simple glass misses narrowly (P1-DR-16). The mount needs a first mode of at least 300 Hz, a design load of 41.2 g at protoflight level, and a foot-to-foot temperature difference of at most 2.8 K on aluminium for line-of-sight stability. A 35 nm absorbing film costs 1 % at 443 nm and about half that at 865 nm, a spectral signature trending can recognise. In nadir pointing the Sun never comes closer than 67.74° to the boresight, so a short baffle suffices for the Sun, and stray light from the out-of-field Earth must be controlled inside the instrument. Table 12.5 collects these results as ICD entries.

## Problems

**12.1** **Cooler COP.** Compute the COP a cooler needs to hold a 27 K lift with a 2.0 W detector load, (a) with a physical parasitic conductance of 0.05 W/K and (b) with the configured 0.833 W/K, when its input is 15 W. Express each as a fraction of the Carnot COP.

**12.2** **Baffle for the Sun at 30°.** Size a straight baffle that keeps the Sun 30° off-axis from illuminating EOSAT-1's 56.3 mm front element. Does its aperture fit the 98.3 mm instrument width?

**12.3** **Molecular deposit.** Find the film thickness and areal mass (1 g/cm³) for a 1 % transmittance loss at 443 nm for extinction coefficients of 0.01 and 0.003.

**12.4** **First mode from the sine environment.** The rideshare sine environment runs to 100 Hz at 1.5 g lateral. With Q = 10, what is the lowest first mode that keeps the instrument's sine response at or below 2.0 g?

**12.5** **ICD entries.** Write five ICD entries between the payload and the thermal subsystem that this chapter does not list (for example decontamination target, cool-down time, survival temperature of the unpowered imager, thermistor accuracy, heater authority), each with a value, a source and a verification method.

**12.6** **Uncooled dark signal.** By what factor does the dark rate rise between −15 °C and +11.5 °C for doubling temperatures of 6 K and 8 K (this chapter uses 7 K)? For each, is dark shot noise at 4.1 ms still below a quarter of the 25 e⁻ read noise uncooled?

**12.7** **Launch shift.** Repeat Worked Example 12.2 with a launch focus shift of 4 µm. What thermal remainder is left, and what residual lens–barrel coefficient is then required over the ±13.5 K half-swing?

**12.8** **Mount baseline.** For titanium feet 20 mm high on a 120 mm baseline, what foot-to-foot temperature difference keeps the line-of-sight tilt within a quarter of an IFOV?

### Answers

**12.1** (a) Heat 3.35 W, COP 0.223, 2.34 % of Carnot. (b) Heat 24.5 W, COP 1.633, 17.08 % of Carnot.

**12.2** L = 181.2 mm; aperture 152.9 mm, which does not fit (and the baffle is longer than the instrument).

**12.3** k = 0.01: 35.4 nm, 3543 ng/cm². k = 0.003: 118.1 nm, 11 810 ng/cm².

**12.4** f/f_n ≤ 0.5007, so f_n ≥ 199.7 Hz.

**12.5** Open answer; check each entry has a number, a source document and one of A, T, I, R.

**12.6** Factor 21.4 (6 K) and 9.9 (8 K). Uncooled dark shot noise per 4.1 ms line is 4.18 e⁻ (6 K) and 2.85 e⁻ (8 K), both below a quarter of the read noise (6.25 e⁻).

**12.7** Fixed RSS 5.66 µm, thermal remainder 4.03 µm, residual coefficient ≤ 3.53 ppm/K.

**12.8** 11.4 K.

*[Source: `ch12_problems.py`]*

---

## Sources cited in this chapter

ECSS-E-ST-31, ECSS-Q-ST-70-01, ECSS-E-HB-31-01-14, ECSS-E-ST-10-02, GEVS, IOCCG-13, ECSS-Q-ST-70-02, ECSS-Q-ST-70-71, ECSS-E-ST-10, SIMERA-TS100, SIMERA-MS100 (full entries, with URLs and the dates they were checked, in `SOURCES.md`). The editor's series baseline of shared EOSAT-1 values [EOSAT1_SERIES_BASELINE]. Volumes of this series cited by number: O1, *Spacecraft Mission Operations*; S1, *Spacecraft Structures*; S2, *Spacecraft Thermal Control*; S3, *Spacecraft Power Systems*; S4, *Attitude Determination and Control*; V1, *Assembly, Integration and Test*. EOSAT-1 configuration files and simulator models are cited where used.
