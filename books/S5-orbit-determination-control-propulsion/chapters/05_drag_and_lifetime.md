# Chapter 5 — Atmospheric drag, solar activity and orbital lifetime

Below about 600 km the atmosphere decides how long a spacecraft stays in orbit, how much propellant it spends holding its altitude, and how quickly its predicted position goes wrong. Drag is the one perturbation in this book whose size the orbit engineer cannot look up: it depends on a density that changes by more than an order of magnitude with the Sun's activity, on a drag coefficient that is never measured on the ground, and on a projected area that changes with attitude and with the pointing of the solar arrays. This chapter turns those uncertainties into numbers for EOSAT-1. It sets out how the Sun drives the thermosphere, which density models an engineer uses and how they differ, how to build the ballistic coefficient from the spacecraft geometry, how to integrate the decay of a circular or eccentric orbit to re-entry, how to put a band around a lifetime prediction, and how a density error becomes an along-track error a day later. Chapter 3 introduced drag as one term in the magnitude ladder; Chapter 10 uses the results here to size drag make-up, and Chapter 15 to verify the disposal.

## Learning outcomes

After this chapter you should be able to:

1. Explain how solar extreme-ultraviolet flux and geomagnetic activity drive thermospheric density, and use the F10.7 and Ap indices as inputs to a density model.
2. Derive the circular-orbit decay rate from the energy equation, integrate it to a natural lifetime, and state the uncertainty band of the result.
3. Estimate the ballistic coefficient of a spacecraft from its geometry and attitude profile, including Sun-tracking solar arrays.
4. Quantify how a density error propagates into along-track prediction error over one to three days.

---

## 5.1 The thermosphere and its drivers

The atmosphere above about 90 km is heated from above. Solar extreme-ultraviolet (EUV) radiation is absorbed between roughly 100 and 300 km, the temperature rises with height to an exospheric value between about 700 K and 1500 K, and the gas above 200 km is close to diffusive equilibrium, each species falling off with its own scale height. Atomic oxygen dominates near EOSAT-1's altitude. The density at a fixed height depends on how hot and how expanded this layer is, and that depends on two inputs that change on very different time scales.

The first is the solar EUV flux, which cannot be measured from the ground. Density models use the 10.7 cm solar radio flux, F10.7, as a proxy: a ground-measured flux in solar flux units (1 sfu = 10⁻²² W m⁻² Hz⁻¹) that tracks the EUV output of the active regions. F10.7 runs from about 65–70 sfu at solar minimum to 200 sfu and above at the maximum of a strong cycle, over the eleven-year cycle, with a 27-day modulation as active regions rotate with the Sun. Models take both a daily value and an 81-day centred mean. The series uses three activity cases, F10.7 = 70, 140 and 200, for every volume that needs one (D3, *Space Environment*, owns the physics and the scenarios; EOSAT1_SERIES_BASELINE).

The second input is geomagnetic activity, which heats the high-latitude thermosphere through currents and particle precipitation during storms. It is indexed by Ap, a daily planetary amplitude derived from magnetometer stations, with values below 10 on quiet days and 100 or more in a storm. A storm acts within hours and lasts a day or two; its effect on density at EOSAT-1's altitude is a step of tens of per cent, far larger at high latitude than near the equator.

The magnitudes at 513 km are worth fixing early. With NRLMSIS 2.1 averaged over the globe, all local times and four seasons (Ap = 12), the density at 513 km is 7.97 × 10⁻¹⁴ kg/m³ at F10.7 = 70, 5.30 × 10⁻¹³ kg/m³ at 140 and 1.35 × 10⁻¹² kg/m³ at 200: a factor of 16.9 between the low and high cases. On a single equinox day at F10.7 = 140 the density at that height ranges from 3.15 × 10⁻¹³ to 1.25 × 10⁻¹² kg/m³ between the night-side and day-side bulge and across latitudes, a factor of 3.97. A storm with Ap = 100 instead of 12 raises the global mean at 513 km by a factor of 1.51. Every lifetime and every along-track prediction in this chapter inherits uncertainty from these three effects: the cycle, the diurnal and latitudinal structure that orbit-averaging smooths out, and the storms that no forecast more than a few days ahead can place.

*[Source: NRLMSIS 2.1 run through pymsis, analysis/ch05_density.py D1, D2, D4; model description in [MSIS-2.0] and [MSIS-2.1]]*

## 5.2 Density models

Three classes of model appear in drag work, and an engineer should know what each is for.

**Exponential models.** The density is written as ρ = ρ₀ exp(−(h − h₀)/H) in altitude bands, with a base density ρ₀ and a scale height H for each band, fitted to a reference atmosphere for one level of solar activity. They are fast and transparent, they integrate in closed form, and they are what a Phase A lifetime estimate uses. They carry no solar-cycle or diurnal dependence unless the analyst scales them. The EOSAT-1 configuration uses exactly this: its decay figures in `prop.yaml` come from a CIRA-72-based exponential table for mean activity, scaled by 0.35 for solar minimum, a scaling chosen to reproduce an earlier analysis at 450 km. At 513 km that table gives 5.68 × 10⁻¹³ kg/m³ with a local scale height of 63.8 km; the configuration's design case for drag make-up multiplies it by 1.136 to 6.45 × 10⁻¹³ kg/m³, described in `prop.yaml` as F10.7 ≈ 150. The book does not reprint the table; the analysis scripts carry it only to reproduce the configuration's numbers.

**Empirical whole-atmosphere models.** NRLMSIS 2.0 and its successor 2.1 fit temperature and species densities to a large body of ground and space measurements as functions of position, local time, day of year, F10.7 (daily and 81-day) and Ap [MSIS-2.0], [MSIS-2.1]. They are the open default for engineering work, and the `pymsis` package gives a Python interface that downloads nothing at run time once installed [PYMSIS]. NRLMSIS 2.1 is the density model of this book. Its source is distributed under NRL terms that permit research and non-commercial use; the C2O tools call it at run time and never vendor it (TOOLS.md).

**Drag-temperature models built for orbit prediction.** JB2008 and the US Air Force's High Accuracy Satellite Drag Model correct the temperature profile with additional solar indices and, operationally, with drag measured on calibration satellites. They give better day-to-day density for catalogue maintenance. This book describes them and does not use them: their drivers are not all openly available in real time, and the comparisons in this chapter do not need them.

Which model a project must use is a contractual matter. In an ECSS project the environment standard sets the neutral-atmosphere models and the solar and geomagnetic inputs for drag and lifetime analysis [ECSS-E-10-04]; read the clause in the edition your contract cites before you choose. NASA's Debris Assessment Software and ESA's DRAMA, the tools that licence applications quote, embed their own atmosphere and solar-activity projections ([DAS]; Chapter 15).

Figure 5.1 compares the models over the altitudes that matter for EOSAT-1. The configuration's exponential model sits between the F10.7 = 140 and 200 curves below 400 km and close to the 140 curve at 513 km, so "mean activity" in the configuration means roughly F10.7 = 140–150. The spread between low and high activity grows with altitude, from a factor of about 4 at 300 km to 22 at 600 km, because a hotter thermosphere has a larger scale height.

A useful check ties the configuration's design density to the open model: inverting the global-mean NRLMSIS 2.1 table at 513 km for the density 6.45 × 10⁻¹³ kg/m³ gives F10.7 = 150.5, which agrees with the "F10.7 ≈ 150" label in `prop.yaml`. The independent pymsis run used for the figure agrees with that tabulation, the spacecdf-common table of global means used in the lifetime scripts, to within 2.8 % at 513 km across the three activity cases.

![Figure 5.1](figures/out/fig_s5_05_1_density.png)

**Figure 5.1** — Global-mean thermospheric density against altitude from NRLMSIS 2.1 for F10.7 = 70, 140 and 200 (Ap = 12, averaged over latitude, local time and four seasons), with the exponential model the EOSAT-1 configuration uses for mean solar activity. The dotted line marks EOSAT-1's 513 km.

*[Source: analysis/ch05_density.py; figures/scripts/fig_s5_05_1_density.py]*

## 5.3 The ballistic coefficient

The drag acceleration on a spacecraft moving at velocity **v**_rel relative to the local atmosphere is

$$\mathbf{a}_D = -\frac{1}{2}\,\rho\,\frac{C_D A}{m}\,v_{rel}\,\mathbf{v}_{rel}$$

where A is the area projected normal to **v**_rel, m the mass and C_D the drag coefficient. The spacecraft enters only through the combination

$$B = \frac{m}{C_D A}$$

the ballistic coefficient in kg/m². This book uses B in that form, as the configuration does; some texts and the SGP4 element set use its inverse, and Chapter 8 converts between them. A large B means a dense, compact spacecraft that decays slowly. EOSAT-1's configured value is B = 77.9 kg/m², stated in `prop.yaml` and the orbit-operations manual.

### 5.3.1 Drag coefficient in free-molecular flow

At 500 km the mean free path of the gas is several kilometres, far larger than the spacecraft, so the flow is free-molecular: molecules strike the surface individually and do not interact with each other near it. The momentum transfer then depends on how molecules leave the surface after impact. If they are re-emitted diffusely after accommodating to the wall temperature, a flat plate facing the flow has a drag coefficient a little above 2, because the incoming momentum is all absorbed and the re-emitted molecules add a small contribution on top. Atomic oxygen adsorbed on spacecraft surfaces in low orbit drives the surface towards diffuse re-emission. For compact shapes the conventional engineering value is C_D = 2.2, which the EOSAT-1 configuration uses in both its orbit and attitude models. Values between about 2.0 and 2.6 are defensible depending on shape, attitude and gas-surface model, and C_D is frequently estimated from tracking data instead of predicted (Chapter 7). The lifetime band of Section 5.5 carries a 10 % (1σ) uncertainty on C_D for this reason.

A practical consequence is that C_D and A cannot be separated by orbit determination: the data constrain only their product, and only together with the density model used. An estimated B is therefore tied to the atmosphere model that produced it. A B fitted with NRLMSIS 2.1 should not be used in a propagator running an exponential model without re-checking it.

### 5.3.2 Projected area against attitude and array pointing

The projected area is a property of the attitude profile, so the ballistic coefficient is too. For a CubeSat with deployable arrays the wings usually dominate it. EOSAT-1's geometry (`geometry.yaml`) has a bus of 0.100 × 0.226 × 0.366 m with +X along the velocity in the nominal attitude, so the ram face is the 0.226 × 0.366 m face, 0.0827 m². Two wings of two 0.209 × 0.342 m panels each are mounted on the ±Y faces, 0.286 m² in all, and a single-axis drive turns them about body Y, which is the orbit normal. With `sada_tracking: true` in `eps.yaml` the drive keeps the wing normal on the Sun's projection into the body X–Z plane, all the way round the orbit, eclipse included.

Take the angle φ of the wing normal from the zenith, measured round the orbit from orbit noon. Tracking makes φ advance uniformly, once per orbit, whatever the β-angle, because the Sun's projection into the orbit plane rotates once per orbit in the local orbital frame. The projected area along the velocity is

$$A(\phi) = A_{body} + A_{wing}\,|\sin\phi|$$

At orbit noon and midnight the wings are edge-on to the flow; near the terminators they face it. The orbit mean is

$$\bar{A} = A_{body} + \frac{2}{\pi}A_{wing}$$

because the mean of |sin φ| over a full turn is 2/π. Figure 5.2 plots A(φ) for EOSAT-1.

![Figure 5.2](figures/out/fig_s5_05_2_area.png)

**Figure 5.2** — EOSAT-1's area normal to the velocity over one orbit with the wings tracking the Sun, against orbit angle from orbit noon. The shaded band is the eclipse on the epoch day (fraction 0.355, centred on orbit midnight). Lines mark the orbit mean, the bus ram face alone and the configured drag area.

*[Source: geometry.yaml, eps.yaml; analysis/ch05_projected_area.py A1–A3]*

**Worked example 5.1 — EOSAT-1's ballistic coefficient from its geometry.**

**Inputs.** Bus ram face 0.226 × 0.366 m = 0.082716 m²; wings 4 × 0.209 × 0.342 m = 0.285912 m² (`geometry.yaml`). Wet mass 12.40 kg, the value before the propulsion change of 4 December 2026; `prop.yaml` now gives 12.378 kg, which would lower each geometry-based ballistic coefficient in Table 5.1 by 0.18 %, and the example and the lifetime analyses built on it keep 12.40 kg. C_D = 2.2 (configuration). Drive about the orbit normal, tracking continuously (`eps.yaml`). Design density 6.45 × 10⁻¹³ kg/m³ and circular speed 7605.4 m/s at R_E + 513 km (`prop.yaml` convention; NUMBERS H3a).

**Method.** Orbit-mean area from the expression above, checked by quadrature of A(φ) over 3600 points. B = m/(C_D Ā). Drag make-up per year Δv = a_D × (1 year) with a_D = ρv²/(2B), the rate at which a tangential burn must replace the energy drag removes from a circular orbit.

**Result.** Table 5.1 sets the geometry-based cases beside the configured value.

**Table 5.1** — EOSAT-1 drag area, ballistic coefficient and design-case drag make-up for four attitude and array cases (wet mass 12.40 kg, the former baseline's; C_D = 2.2, ρ = 6.45 × 10⁻¹³ kg/m³).

| Case | Area (m²) | B (kg/m²) | Drag make-up (m/s per year) | Over 2 years (m/s) |
|---|---|---|---|---|
| Configured (`prop.yaml`, B = 77.9; A = 0.0700 m² at the dry mass) | 0.0700 | 77.9 | 7.56 | 15.11 |
| Wings feathered edge-on, body face only | 0.0827 | 68.14 | 8.64 | 17.28 |
| Wings tracking the Sun, orbit mean | 0.2647 | 21.29 | 27.65 | 55.30 |
| Tracking in sunlight, feathered in eclipse | 0.2138 | 26.36 | 22.33 | 44.67 |

*[Source: analysis/ch05_projected_area.py A3]*

**Check.** The quadrature mean, 0.264733 m², equals the closed form to six figures. The configured 77.9 kg/m² reproduces the configuration's own 7.56 m/s per year (NUMBERS H3a). A limiting case confirms the formula: with A_wing = 0 the mean collapses to the body face, and B to 68.14 kg/m².

**Finding S5-DR-04 (Chapter 10 §10.5.2 carries the budget side of the same finding). The configured drag area is smaller than the spacecraft's own ram face.** The configured B = 77.9 kg/m² implies 0.070 m² at the dry mass. The bus face that leads in the nominal attitude is already 0.0827 m², so even with both wings held edge-on the area is 18 % larger than configured. With the wings tracking the Sun, as the power design requires, the orbit-mean area is 0.265 m², B is 21.3 kg/m², and every drag-driven number in the configuration changes by a factor of 3.66. The attitude model has a third value, 0.06 m², for the aerodynamic torque (`aocs.yaml`). The series baseline gives S5 the ownership of the corrected value and of its Δv consequence (EOSAT1_SERIES_BASELINE, "Drag area"). The consequences found in this chapter and its scripts are these:

- Drag make-up at the design density rises from 7.56 to 27.65 m/s per year, so the two-year make-up line of the Δv budget grows from 15.1 to 55.3 m/s. The former monopropellant budget (64.1 m/s required against 65.8–66.9 m/s capability) would no longer have closed; the iodine budget closes on propellant (112 m/s against 327 m/s) but needs about 1450 thruster starts. Chapter 10 carries the budget consequence.
- Under the NOAA cycle-25 prediction actually expected for 2026–2028 (mean F10.7 108.1 over the two years), holding 513 km for two years costs 23.2 m/s with the geometric B, against 6.3 m/s with the configured B.
- Without drag make-up, the geometric B takes EOSAT-1 from 513 km to 438.9 km after two years and 368.5 km after three (the design life, `eps.yaml`), and to re-entry after 3.30 years, under that same prediction. At the constant design density it would re-enter after 1.19 years, before the end of the two-year mission.
- The natural lifetime then falls below five years in every solar scenario of Section 5.5 from launch, which changes the disposal argument of Chapter 15. If altitude is held to the end of the active phase and then left to decay, the residual lifetime from 513 km starting in August 2028 is 4.82, 5.12 and 5.49 years for strong, nominal and weak cycle-26 scenarios: marginal against the five-year rule.

The options for the design review are four. (a) Keep B = 77.9 kg/m² and define an attitude and array policy that achieves it; no policy can, because the body face alone exceeds the configured area. (b) Re-baseline B at the geometric 21.3 kg/m² and re-plan the Δv budget, for example by giving up altitude maintenance, letting the orbit decay and re-allocating the disposal propellant; the disposal burn from a lower orbit is also cheaper (25.2 m/s from 480 km and 16.9 m/s from 450 km to the same 390 km perigee, against 34.3 m/s from 513 km). (c) Fly an operational drag policy, feathering the wings through eclipse when no power is lost, which saves 28.0 % of the wing drag (Table 5.1, last row) and is not enough on its own. (d) Carry more propellant, which the 1U module cannot hold. The analysis favours (b) together with (c), but the choice belongs to the author and the propulsion, power and operations owners. Until it is ruled, this book uses the configured B = 77.9 kg/m² in its worked examples and shows the geometric value beside it wherever the conclusion changes.

*[Source: analysis/ch05_projected_area.py A3, A4; analysis/ch05_lifetime.py L5]*

## 5.4 Orbit-averaged decay and lifetime

### 5.4.1 Circular orbits

The specific orbital energy of a Keplerian orbit is ε = −μ/(2a). Drag removes energy at the rate at which it does work on the spacecraft, per unit mass

$$\frac{d\varepsilon}{dt} = \mathbf{a}_D\cdot\mathbf{v} = -\frac{\rho v^3}{2B}$$

for a non-rotating atmosphere. Differentiating ε with respect to a gives dε/da = μ/(2a²), so

$$\frac{da}{dt} = \frac{2a^2}{\mu}\frac{d\varepsilon}{dt} = -\frac{\rho v^3 a^2}{\mu B}$$

and with v² = μ/a for a circular orbit

$$\frac{da}{dt} = -\frac{\rho\sqrt{\mu a}}{B}$$

This is the decay law of the configuration's own lifetime analysis (`prop.yaml`). The decay rate is linear in density and in 1/B, so a factor-of-three error in either is a factor-of-three error in lifetime. Because the spacecraft speeds up as it falls (v = √(μ/a)), drag makes it go faster: the along-track consequence of drag is a gain in mean motion, the "drag paradox" that Section 5.6 turns into a prediction error.

The lifetime is the integral of dt = −B da/(ρ√(μa)) from the initial to a final radius. For one exponential band with constant scale height H, ρ = ρ₀ exp[−(a − a₀)/H], so dρ = −(ρ/H) da and dt = (B H/√(μa)) dρ/ρ²; treating √(μa) as constant at its initial value and integrating from ρ₀ to ρ_f,

$$t_L = \frac{BH}{\sqrt{\mu a_0}}\left(\frac{1}{\rho_0}-\frac{1}{\rho_f}\right)\approx\frac{BH}{\rho_0\sqrt{\mu a_0}}$$

when the final density is much larger than the initial one, with ρ₀ the density at the starting altitude. This closed form is a limiting case of the numerical integral and a good check on it. Below 120 km the decay takes days, so integrations stop there; the configuration does the same.

Numerically, the integral is stepped with an adaptive step that limits the altitude change to 0.5 km and the step to one day, using a second-order (midpoint) update. The scripts accept any density function of altitude and time, so the same integrator runs the exponential model, NRLMSIS 2.1 at fixed F10.7, and NRLMSIS 2.1 driven by a solar-cycle forecast.

**Worked example 5.2 — EOSAT-1's natural lifetime from 513 km.**

**Inputs.** Start altitude 513 km with r = R_E + h, R_E = 6378.137 km (`prop.yaml` convention, NUMBERS item 3); B = 77.9 kg/m² (configured); decay stopped at 120 km. Density: (i) the configuration's exponential model for mean activity and 0.35 × that for solar minimum; (ii) NRLMSIS 2.1 global mean at constant F10.7 = 70, 140, 200; (iii) NRLMSIS 2.1 driven by the NOAA cycle-25 prediction and three cycle-26 amplitudes (smoothed sunspot peaks 80, 115, 160), starting on 20 August 2026, the TLE epoch, as tabulated in the open spacecdf-common disposal model.

**Method.** Numerical integration of da/dt = −ρ√(μa)/B as above; scale-height closed form as an independent route for case (i).

**Result.** Table 5.2.

**Table 5.2** — EOSAT-1 natural lifetime from 513 km, B = 77.9 kg/m², by density model; the geometric B = 21.3 kg/m² of Worked example 5.1 is shown for comparison.

| Density model | Lifetime, B = 77.9 (years) | Lifetime, B = 21.3 (years) | Configuration (`prop.yaml`) |
|---|---|---|---|
| Exponential, mean activity | 4.95 | 1.35 | 5.0 |
| Exponential, solar minimum (0.35 × mean) | 14.15 | 3.87 | 14.2 |
| Scale-height closed form, mean / minimum | 5.29 / 15.11 | — | — |
| NRLMSIS 2.1, F10.7 = 200 | 2.41 | — | — |
| NRLMSIS 2.1, F10.7 = 140 | 5.45 | — | 4.7 |
| NRLMSIS 2.1, sustained F10.7 = 70 | 29.23 | 7.99 | 33 |
| NRLMSIS 2.1, NOAA cycle 25 + strong / nominal / weak cycle 26 | 8.50 / 9.60 / 12.17 | 3.30 / 3.30 / 3.30 | — |

*[Source: analysis/ch05_lifetime.py L1–L5]*

**Check.** The configuration's method is reproduced: 4.95 years against 5.0 for mean activity and 14.15 against 14.2 for solar minimum, the small difference coming from the integration step. The same script reproduces the configuration's figures at the retired 450 km altitude (1.67 and 4.76 years, against 1.67 and 4.8 quoted in `prop.yaml`). The scale-height formula gives 5.29 years, 7 % longer than the integration, as expected: the scale height falls with altitude, so the true integral decays faster than a constant-H estimate started at 513 km.

Two NRLMSIS comparisons did not reproduce the configuration's own cross-check. At F10.7 = 140 this book's integration gives 5.45 years where `prop.yaml` quotes 4.7, and at a sustained F10.7 = 70 it gives 29.2 years where `prop.yaml` quotes 33. The densities themselves agree with an independent pymsis run to 3 %, so the difference lies in the configuration's run (its Ap, averaging or stop altitude are not stated). The book uses its own values and records the discrepancy for the editor (CHANGES_ch05).

**Interpretation.** The configuration's two cases, 5.0 and 14.2 years, bracket a much more useful number. A spacecraft launched in August 2026 meets a declining cycle 25 and a solar minimum around 2030–2031; with the expected cycle the natural lifetime is 9.6 years (8.5–12.2 across the cycle-26 scenarios). "Mean activity" held constant for five years overstates the density EOSAT-1 will see in its first five years. The configuration accordingly meets the five-year rule of the Canadian licence conditions [ISED-SMSE-009-26] with a disposal burn (Chapter 15), and natural decay cannot replace it. With the geometric B the answer flips: 3.3 years in every scenario, because the decay is over before the scenarios diverge.

### 5.4.2 Eccentric orbits after a perigee-lowering burn

A disposal burn leaves an eccentric orbit, here 513 km × 390 km (Chapter 15). The decay is then driven by the density near perigee, and drag acting tangentially at perigee lowers the apogee faster than the perigee, so the orbit circularises as it decays. The orbit-averaged Gauss equations for a purely tangential drag acceleration a_t = −ρv²/(2B) are

$$\frac{da}{dt} = \frac{2a^2 v}{\mu}\,a_t$$

$$\frac{de}{dt} = \frac{2\,(e+\cos\nu)}{v}\,a_t$$

averaged over one orbit in mean anomaly. With the eccentric anomaly E as the integration variable, dM = (1 − e cos E) dE, r = a(1 − e cos E), v² = μ(2/r − 1/a) and cos ν = (cos E − e)/(1 − e cos E); the averages are taken by quadrature at 180 points. The rates are stepped forward until the perigee reaches 120 km.

For the 513 × 390 km disposal orbit and B = 77.9 kg/m², the residual lifetime is 1.46 years with the configuration's mean-activity model and 4.17 years for solar minimum, against 1.5 and 4.2 in `prop.yaml`. As a limiting-case check, the same routine started on a circular 513 km orbit returns 4.96 years, matching the circular integration of Table 5.2 to 0.1 %. Chapter 15 extends this to the NRLMSIS scenarios and shows why the sustained-minimum case of 7.2 years in the configuration is a model-uncertainty lesson more than a design case.

*[Source: analysis/ch05_lifetime.py L6]*

Figure 5.3 plots the decay histories for the main cases. In every case most of the lifetime is spent in the first hundred kilometres of descent, and the last 150 km take a few months. The time to re-entry is dominated by the conditions at the start.

![Figure 5.3](figures/out/fig_s5_05_3_decay.png)

**Figure 5.3** — EOSAT-1 altitude against time from 513 km. Blue: B = 77.9 kg/m² with the configuration's exponential model for mean activity (solid) and solar minimum (dashed). Green: B = 77.9 kg/m² with NRLMSIS 2.1 and the NOAA solar-cycle prediction from August 2026. Orange: the geometric B = 21.3 kg/m² with the same NRLMSIS forecast. The legend gives each lifetime.

*[Source: analysis/ch05_lifetime.py; figures/scripts/fig_s5_05_3_decay.py]*

## 5.5 Uncertainty: solar cycle, storms and the lifetime band

A single lifetime number hides three kinds of uncertainty, and a design review should see each.

**Solar activity.** The forecast of a future cycle's amplitude is uncertain by tens of per cent even after the cycle has started, and the timing of its rise matters as much as its peak. The spread across the cycle-26 scenarios in Table 5.2, 8.5 to 12.2 years for the configured B, is the forecast uncertainty alone.

**Model and parameter error.** Even with perfect solar indices, an empirical model's global-mean density at a given height is uncertain by 10–20 %. C_D is uncertain by about 10 %, and the area by as much as the attitude policy allows.

**Storms.** A storm changes the decay over a day or two. Its effect on a multi-year lifetime averages out unless the spacecraft is already low, but its effect on a one-to-three-day prediction is large (Section 5.6).

A Monte Carlo analysis turns these into a distribution. The inputs used here are labelled assumptions: C_D normal with mean 2.2 and 10 % standard deviation; area normal about its nominal value with 10 % standard deviation; a constant density-model factor drawn log-normally with 15 % spread; the cycle-26 scenario drawn from weak, nominal and strong with equal probability; and the whole F10.7 forecast scaled by a factor with 10 % standard deviation. Each of 2000 samples per case is integrated with 0.1-day steps from 513 km to 120 km. With every factor at its nominal value the integrator returns 9.60 years for the configured area, identical to Table 5.2, which checks the vectorised code against the reference integration.

**Table 5.3** — Monte Carlo lifetime of EOSAT-1 from 513 km (2000 samples per case, seed 5).

| Area case | Median (years) | 5th percentile | 95th percentile | P(lifetime > 5 years) | P(lifetime > 25 years) |
|---|---|---|---|---|---|
| Configured, B = 77.9 kg/m² | 9.40 | 7.66 | 19.58 | 1.000 | 0.011 |
| Geometric, 0.265 m² (B ≈ 21 kg/m²) | 3.27 | 1.42 | 6.88 | 0.254 | 0.000 |

*[Source: analysis/ch05_lifetime_band.py]*

![Figure 5.4](figures/out/fig_s5_05_4_band.png)

**Figure 5.4** — Distribution of EOSAT-1's lifetime from 513 km for the configured and the geometric drag area. Dotted lines mark the 5th, 50th and 95th percentiles of each; the solid line marks the five-year rule.

*[Source: analysis/ch05_lifetime_band.py; figures/scripts/fig_s5_05_4_band.py]*

The distributions are skewed: a long tail towards long lifetimes appears because low density compounds itself, a spacecraft that decays slowly early stays high into the next minimum. For the configured B, natural decay never meets the five-year rule (P = 1.000 of exceeding it), and in about one sample in a hundred it exceeds 25 years, the older IADC limit [IADC-2025]. For the geometric B, one sample in four exceeds five years. When compliance is at stake a review should ask for the 95th percentile, and should ask what inputs were sampled, since a band built only on the solar cycle is narrower than the true one.

## 5.6 Drag and prediction error

Drag error matters to the orbit engineer every day, long before re-entry, because it is the largest unmodelled force in EOSAT-1's orbit prediction. Section 5.4 showed that a density error δρ changes the decay rate in proportion. Write the fractional density error as k, so the decay-rate error is δȧ = k ȧ. The mean motion depends on a through n = √(μ/a³), so

$$\delta n = -\frac{3}{2}\frac{n}{a}\,\delta a$$

With δa(t) = δȧ t for a density error that persists over the prediction, the mean-longitude error is the integral of δn,

$$\delta\lambda(t) = -\frac{3}{4}\frac{n}{a}\,\delta\dot{a}\,t^2$$

and the along-track position error is a δλ:

$$s(t) = \frac{3}{4}\,n\,|\delta\dot{a}|\,t^2$$

The error grows with the square of the prediction time, while the radial error grows only linearly (δa = δȧ t). Along-track error is what makes a pass start late, a conjunction screening miss, or an imaging target slip; Chapters 7, 8 and 11 return to it.

**Worked example 5.3 — Along-track error after 24 h from a 20 % density error.**

**Inputs.** EOSAT-1 at R_E + 513 km, design density 6.45 × 10⁻¹³ kg/m³, B = 77.9 kg/m² (configured) and 21.29 kg/m² (geometric); density error k = 0.20 persisting for the whole prediction; n = √(μ/a³).

**Method.** Closed form above. Independent check: numerical two-body plus drag integration (non-rotating atmosphere, constant density) for 24 h from the same initial state with ρ and 1.2ρ; along-track separation from the angle between the two position vectors.

**Result.** With B = 77.9 kg/m² the decay rate is 37.49 m/day (2.47 m per orbit). A 20 % density error gives an along-track error of 536.3 m after 24 h and 4.83 km after 72 h. With the geometric B = 21.29 kg/m² the decay is 137.19 m/day and the errors are 1962 m at 24 h and 17.7 km at 72 h.

**Check.** The numerical integration gives 536.2 m and 1961.9 m at 24 h, agreeing with the closed form to 0.02 %. The quadratic growth also checks dimensionally: n (s⁻¹) × δȧ (m s⁻¹) × t² (s²) gives metres.

*[Source: analysis/ch05_density_error_alongtrack.py E1–E3]*

The consequence for the orbit-determination requirement is direct. The proposed requirement X3 (EOSAT1_EXTENSIONS) asks for a 24 h predicted along-track error below 1 km (1σ). With the configured B, a 20 % density error over the prediction day uses 54 % of it on its own; with the geometric B the density error alone exceeds the requirement by a factor of two. Chapter 7 adds the orbit-determination error to this and shows that, for EOSAT-1, the density forecast and not the tracking sets the prediction accuracy.

A storm makes the point sharper. Two days with density 1.51 times the quiet value (Ap = 100 instead of 12) at the design density lower the orbit by an extra 38.2 m and shift the spacecraft 5.47 km along track by the end of the storm (B = 77.9 kg/m²); with the geometric B the shift is 20.0 km. That is half a second to three seconds of pass timing at Svalbard, and more than the screening volume a conjunction service would draw around a well-tracked object. Operations re-determine the orbit after a storm for this reason (O1, *Spacecraft Mission Operations*, Chapter 9).

*[Source: analysis/ch05_density_error_alongtrack.py E4]*

Differential drag uses the same physics deliberately. Two spacecraft with different B decay at different rates, so their along-track separation grows as (3/4) n Δȧ t²; Planet's constellations phase their satellites this way without propulsion by changing attitude to change area [FOSTER-2015]. Problem 5.6 sizes it for two EOSAT-1-like spacecraft.

## 5.7 Verification of drag and lifetime analyses

A lifetime number is verified by analysis, and the evidence a review should ask for follows from this chapter. First, a reproduction of a reference case with the same tool: here, the configuration's 5.0 and 14.2 years and the earlier 450 km figures. Second, an independent model or route: NRLMSIS against the exponential model, a closed-form estimate against the integration, an eccentric-orbit routine checked in its circular limit. Third, a flight benchmark: Chapter 15 reproduces the CanX-7 drag-sail re-entry ([SST-SOA-13]) as validation of the lifetime tool. Fourth, a comparison with the standard tool the regulator expects, DAS or DRAMA ([DAS], [ESA-SDUP]), whose number goes into the licence application. Fifth, a stated uncertainty band with its sampled inputs. In operations the ballistic coefficient is then estimated from tracking (Chapter 7), and the lifetime prediction is updated with the measured B and the observed solar activity; for EOSAT-1 that estimate will also settle finding S5-DR-04.

## Summary

The thermosphere's density at 513 km changes by a factor of about 17 between low and high solar activity and by a factor of 1.5 in a moderate storm, and NRLMSIS 2.1 driven by F10.7 and Ap is the open model for it. The circular decay rate follows from the energy equation, da/dt = −ρ√(μa)/B, and integrates to a lifetime that is linear in B. EOSAT-1's configured B = 77.9 kg/m² reproduces the configuration's lifetimes of 5.0 years (mean activity) and 14.2 years (solar minimum); with the solar cycle actually forecast for its launch, natural decay takes 9.6 years (8.5–12.2), and a Monte Carlo band puts the 95th percentile near 20 years. The configured drag area is smaller than the bus's own ram face; with Sun-tracking wings the orbit-mean area is 0.265 m², B is 21.3 kg/m², drag make-up rises to 27.65 m/s per year and the lifetime falls to about 3.3 years. That is finding S5-DR-04, whose options are set out in Section 5.3. A density error grows into an along-track error as the square of time: 536 m after one day for a 20 % error with the configured B, about 2 km with the geometric B.

## Problems

**5.1** A 3U CubeSat of 4.0 kg with a mean drag area of 0.03 m² and C_D = 2.2 is released at 450 km. Using the configuration's exponential model for mean activity (density 1.585 × 10⁻¹² kg/m³ and scale height 60.8 km at 450 km), estimate its lifetime with the scale-height formula, then compare with a numerical integration.

**5.2** Show from the decay law that lifetime scales with B, and compute EOSAT-1's lifetime from 513 km with B doubled to 155.8 kg/m² (exponential model, mean activity).

**5.3** A storm holds Ap at 100 for two days at F10.7 = 140, raising the 513 km density by a factor of 1.51 over the quiet value of 5.30 × 10⁻¹³ kg/m³. For EOSAT-1 with B = 77.9 kg/m², find the quiet decay rate, the extra loss of semi-major axis over the storm, and the along-track shift at the end of the storm relative to a quiet-atmosphere prediction.

**5.4** For EOSAT-1 (B = 77.9 kg/m², design density), compute the along-track error after 12 h and after 24 h caused by a 30 % density error. What prediction age keeps the error below 500 m?

**5.5** Keeping the configured area, compute EOSAT-1's lifetime (exponential model, mean activity) for C_D = 2.0 and C_D = 2.6, and express the spread as a percentage of the C_D = 2.2 value.

**5.6** Two EOSAT-1-like spacecraft start together at 513 km. One holds its wings face-on to the flow (area 0.369 m²), the other feathers them (0.0827 m²). At the design density, how long does it take for their along-track separation to reach half an orbit circumference, and how much altitude does the face-on spacecraft lose meanwhile? Comment on why a real constellation would not run this manoeuvre to completion with fixed attitudes ([FOSTER-2015]).

**5.7** Compare EOSAT-1's lifetime from 513 km with the wings feathered (body face only) and tracking the Sun, using NRLMSIS 2.1 and the nominal solar-cycle forecast from August 2026. Which policy would you recommend for the period after the end of the mission, and why?

**5.8** Explain why an NRLMSIS lifetime computed with a sustained F10.7 = 70 is an upper bound and not a design case. Quantify it for EOSAT-1 from the densities of Section 5.1.

## Answers

**5.1** B = 60.6 kg/m²; scale-height estimate 1.41 years; numerical integration 1.30 years (the closed form is longer because H falls with altitude).

**5.2** t_L ∝ B because da/dt ∝ 1/B; 9.90 years, exactly twice 4.95 years.

**5.3** Quiet decay 30.79 m/day; extra loss 31.4 m over two days; along-track shift 4.49 km.

**5.4** 201 m after 12 h and 804 m after 24 h; the error stays below 500 m for predictions shorter than about 19 h (s ∝ t²: 12 h × √(500/201)).

**5.5** C_D = 2.0: B = 85.7 kg/m², 5.45 years; C_D = 2.6: B = 65.9 kg/m², 4.19 years; −15 % to +10 % about 4.95 years.

**5.6** B = 15.29 and 68.14 kg/m²; differential decay 148.2 m/day; 45.2 days to separate by half an orbit; the face-on spacecraft loses 8.6 km. A constellation reverses the attitudes part-way to stop the relative drift at the target spacing, and spreads the altitude loss across its members.

**5.7** Feathered: B = 68.1 kg/m², 9.04 years; tracking: 3.30 years. Tracking (or face-on) after the mission shortens the residual life if attitude control is kept; a passive spacecraft tumbles, and its tumble-averaged area lies between the two.

**5.8** At 513 km the F10.7 = 140 density is 6.64 times the F10.7 = 70 density; lifetimes 29.2 against 5.45 years. A solar minimum lasts two to three years, so holding F10.7 at 70 for the decades of the decay overstates the lifetime.

*[Source: analysis/ch05_problems.py]*

## References

Open sources cited in this chapter (full entries in SOURCES.md):

- [MSIS-2.0] Emmert, J. T. et al., "NRLMSIS 2.0: A whole-atmosphere empirical model of temperature and neutral species densities", *Earth and Space Science* 7, e2020EA001321, 2020.
- [MSIS-2.1] Emmert, J. T. et al., "NRLMSIS 2.1: An empirical model of nitric oxide incorporated into MSIS", *JGR Space Physics* 127, e2022JA030896, 2022.
- [PYMSIS] Lucas, G. et al., *pymsis*, Python interface to NRLMSIS.
- [ECSS-E-10-04] ECSS-E-ST-10-04C Rev.1, *Space environment*, 2020.
- [FOSTER-2015] Foster, C., Hallam, H. and Mason, J., "Orbit Determination and Differential-drag Control of Planet Labs Cubesat Constellations", arXiv:1509.03270, 2015.
- [SST-SOA-13] NASA, *State-of-the-Art of Small Spacecraft Technology*, Chapter 13, Deorbit Systems, 2026.
- [DAS] NASA ODPO, *Debris Assessment Software* 3.2.7, 2026.
- [ESA-SDUP] ESA Space Debris User Portal (DRAMA).
- [IADC-2025] IADC Space Debris Mitigation Guidelines, IADC-02-01 Rev. 4, 2025.
- [ISED-SMSE-009-26] ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation*, SMSE-009-26, 2026.

Further reading (closed, nothing drawn from it): Vallado, *Fundamentals of Astrodynamics and Applications*, for the exponential atmosphere tables and lifetime methods.
