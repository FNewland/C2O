# Chapter 3 — Orbital Lifetime and Natural Cleansing

> **Recommended background.** D1, *Concurrent Spacecraft Design*, §7.3.3 (a first lifetime estimate); O3, *Space Situational Awareness Analysis*, Chapter 9 (drag and re-entry prediction); D3, *Space Environment*, for the atmosphere models. The derivations here need only the vis-viva equation and Gauss's planetary equations for a tangential force.

Every disposal rule for low Earth orbit is a rule about time: how long a spacecraft may remain in orbit after its mission. The atmosphere is what removes it, and the atmosphere at 500 km is a thin, hot, variable gas whose density changes by a factor of ten over a solar cycle. This chapter derives how drag shrinks an orbit, evaluates the lifetime of EOSAT-1 with the simple exponential atmosphere that its configuration uses and with the empirical NRLMSIS 2.1 model, and then turns the single number into a distribution, because the rules that matter now ask for a percentile. It closes with the long-term cooling of the thermosphere and with how a lifetime claim is verified.

## Learning objectives

By the end of this chapter, you will be able to:

1. Derive the decay equation of a circular orbit under drag and the orbit-averaged equations for semi-major axis and eccentricity of an eccentric orbit, and state their assumptions.
2. Evaluate a lifetime with an exponential atmosphere and with an empirical model, and explain the role of solar and geomagnetic activity.
3. Express a lifetime as a distribution, and choose the percentile a rule asks for.
4. Quantify the sensitivity of EOSAT-1's lifetime to its ballistic coefficient, its attitude and solar activity.
5. Explain how the long-term cooling of the thermosphere changes lifetimes and the cleansing of LEO.

---

## 3.1 Why things come down

### 3.1.1 Drag acceleration and the ballistic coefficient

A spacecraft moving at speed $v$ relative to an atmosphere of density $\rho$ feels a drag acceleration opposite to its velocity:

$$a_D = \frac{1}{2}\,\frac{C_D A}{m}\,\rho\,v^2 = \frac{\rho\,v^2}{2B}$$

where $A$ is the area projected onto the plane normal to the flow, $C_D$ the drag coefficient and $m$ the mass. The *ballistic coefficient* collects the three spacecraft properties:

$$B = \frac{m}{C_D A}$$

in kg/m². (Some texts define its inverse; check the units before using a published value.) For EOSAT-1, $m$ = 12.0 kg dry, $C_D$ = 2.2 (`aocs.yaml` `disturbances.cd`) and $A$ = 0.07 m² give $B$ = 77.9 kg/m², the value in `prop.yaml` and in every compliance number of this book. A drag coefficient of 2.0 to 2.4 is the usual range for a compact body in free-molecular flow; the area is the more uncertain input. The series baseline records that 0.07 m² is smaller than the bus's own ram face of 0.0827 m², and volume S5 owns the corrected value; §3.4.2 shows what each plausible area does to the lifetime.

The speed in the drag formula is relative to the atmosphere, which co-rotates with the Earth. For a near-polar orbit the co-rotation changes the relative speed by a few per cent at most and its effect averages out over an orbit; it is neglected here, as in `prop.yaml`.

### 3.1.2 Decay of a circular orbit

The specific orbital energy of a circular orbit of radius $a$ is $\varepsilon = -\mu/(2a)$. Drag removes energy at the rate $\dot\varepsilon = -a_D v$. Differentiating the energy,

$$\dot\varepsilon = \frac{\mu}{2a^2}\,\dot a$$

and equating the two gives

$$\dot a = -\frac{2a^2}{\mu}\,a_D\,v$$

With $v = \sqrt{\mu/a}$ and $a_D = \rho v^2/(2B)$:

$$\frac{\mathrm{d}a}{\mathrm{d}t} = -\frac{\rho\,\sqrt{\mu a}}{B}$$

This is the circular decay equation used in `prop.yaml`, O1 Chapter 19 and `analysis/00_baseline_check.py`. Several properties follow directly. The rate is proportional to density, so scaling the density by a constant $k$ scales the lifetime by exactly $1/k$. The rate is inversely proportional to $B$, so the lifetime is proportional to $B$. And the speed increases as the orbit decays (the drag paradox): the spacecraft loses energy but drops into a faster orbit.

An equivalent route gives a useful number per orbit. Integrating over one period $T = 2\pi\sqrt{a^3/\mu}$ at constant density,

$$\Delta a_\mathrm{rev} = -\frac{2\pi\rho a^2}{B}$$

At 513 km with the CIRA-72 mean density of 5.68 × 10⁻¹³ kg/m³ and $B$ = 77.9 kg/m², the orbit loses 2.177 m per revolution, or 33.0 m per day, the same as the rate from the differential equation (12.1 km per year). A team can check telemetry against this number within weeks of launch.

The *lifetime* is the time to fall from the initial altitude to an altitude where the remaining time is negligible. `prop.yaml` integrates to 120 km; below about 150 km a spacecraft re-enters within days.

**A closed form.** If the density falls exponentially with a constant scale height $H$, $\rho = \rho_0\,e^{-(h-h_0)/H}$, and the slow change of $\sqrt{\mu a}$ is neglected, separating the variables gives

$$t_L = \frac{H\,B}{\rho_0\sqrt{\mu a_0}}\left(1 - e^{-(h_0 - h_f)/H}\right)$$

The bracket is nearly 1 for any decay of several scale heights, so the lifetime is roughly $HB/(\rho_0\sqrt{\mu a_0})$, the time the orbit would take to fall one scale height at its initial decay rate. With the CIRA-72 layer value $H$ = 63.8 km at 513 km this gives 5.28 years, 6.6 % more than the numerical integration through the layered table (4.95 years). The direction of the error is expected: the real scale height shrinks at lower altitudes, so the density below the start rises faster than the single exponential predicts and the true decay is quicker.

### 3.1.3 Decay of an eccentric orbit: perigee first, then circularisation

A disposal manoeuvre leaves an eccentric orbit: EOSAT-1's NOM-014 burns lower the perigee to 390 km and leave the apogee near 513 km. Drag on an eccentric orbit is concentrated near perigee, where the density is highest. Gauss's equations for a tangential acceleration $a_T$ (negative for drag) give

$$\frac{\mathrm{d}a}{\mathrm{d}t} = \frac{2a^2 v}{\mu}\,a_T$$

$$\frac{\mathrm{d}e}{\mathrm{d}t} = \frac{2\left(e + \cos f\right)}{v}\,a_T$$

where $f$ is the true anomaly. Near perigee ($\cos f \approx 1$) drag reduces both $a$ and $e$; a decrement of velocity at perigee lowers the apogee while leaving the perigee almost unchanged. The orbit therefore circularises: the apogee falls towards the perigee, and only when the orbit is nearly circular does the perigee itself drop fast.

For lifetime work the equations are averaged over one orbit. Using the eccentric anomaly $E$, $r = a(1 - e\cos E)$ and $\mathrm{d}M = (1 - e\cos E)\,\mathrm{d}E$, so the time average of any rate $g$ is

$$\bar g = \frac{1}{2\pi}\int_0^{2\pi} g(E)\,(1 - e\cos E)\,\mathrm{d}E$$

The baseline script evaluates this average on 720 points and integrates the averaged equations. With $e$ = 0 it reproduces the circular result (4.95 years), which is its first check. For the disposal orbit the integration gives 1.46 years at mean activity and 4.17 years at solar minimum (NUMBERS.md H3). The orbit stays measurably eccentric almost to the end: in both cases the eccentricity falls below 0.001 only after 1.45 and 4.14 years, at about 223 km. The bracket check of NUMBERS.md H3 shows where the answer must lie: a circular orbit at the perigee altitude of 390 km decays in 0.54 years and one at the mean altitude of 451.5 km in 1.71 years, and the eccentric result sits between them, nearer the upper bound.

---

## 3.2 The upper atmosphere

### 3.2.1 Exponential models and scale height

Above about 120 km the atmosphere is not well mixed. Each species falls off with its own scale height, temperature rises steeply to a nearly constant exospheric value that depends on solar extreme-ultraviolet heating, and atomic oxygen dominates the mass density between about 200 and 600 km. A piecewise exponential table, with a base density and scale height for each altitude layer, captures the average profile in a form that can be integrated by hand.

EOSAT-1's configuration uses the CIRA-72 piecewise exponential table as tabulated in Vallado's textbook (further reading; the coefficients are physical data) for mean solar activity, and multiplies it by 0.35 to represent solar minimum (`prop.yaml` header). The 0.35 factor is a calibration, chosen in an earlier design brief to reproduce a lifetime computed at a different altitude; it does not model the solar cycle. With these two cases EOSAT-1's natural lifetime from 513 km is 4.95 years at mean activity and 14.15 years at solar minimum, and the ratio 2.857 is exactly 1/0.35 (NUMBERS.md H1).

### 3.2.2 Empirical models: CIRA, NRLMSIS, JB2008

Modern lifetime work uses empirical models that fit decades of satellite drag, mass-spectrometer and remote-sensing data and take the solar and geomagnetic indices as inputs. The NRLMSIS family from the US Naval Research Laboratory is a widely used open model family: NRLMSISE-00 [Picone2002, further reading; model code open] and its successor NRLMSIS 2.0, which extends the model through the whole atmosphere [Emmert2021]. EOSAT-1's configuration quotes a cross-check made with version 2.1 through the open Python package `pymsis`. JB2008, developed for the US Air Force, uses additional solar indices and is used operationally for drag prediction; the ECSS space environment standard specifies which models are acceptable for European projects [ECSSE100004]. D3 compares these models. Every one of them needs the future solar activity as an input, and that input is the dominant uncertainty of any lifetime longer than a year.

### 3.2.3 Solar flux and geomagnetic drivers; the solar cycle

The thermosphere is driven by solar and geomagnetic activity, each measured by an index. The 10.7 cm solar radio flux, F10.7, measured daily in solar flux units (1 sfu = 10⁻²² W m⁻² Hz⁻¹), is a proxy for the extreme-ultraviolet output that heats it; it ranges from about 65 sfu at a deep solar minimum to 200 sfu or more at a strong maximum. The planetary geomagnetic index Ap measures the energy put in by the solar wind through the magnetosphere; storms raise density at all latitudes for a day or two. The series uses F10.7 = 70, 140 and 200 sfu as its low, moderate and high activity cases (series baseline, from D3).

The density at 513 km responds strongly to F10.7. NRLMSIS 2.1, averaged over latitude, longitude, local time and season (method in §3.3), gives 8.2 × 10⁻¹⁴ kg/m³ at F10.7 = 70 and 5.34 × 10⁻¹³ kg/m³ at F10.7 = 140, a factor of 6.5. The CIRA-72 table gives 5.68 × 10⁻¹³ kg/m³ at mean activity and 1.99 × 10⁻¹³ kg/m³ for the 0.35 solar-minimum case. The CIRA "solar minimum" is therefore far less severe than a true deep minimum: §3.3 shows that it corresponds to a constant F10.7 of about 95 sfu.

The solar cycle averages about 11 years. Cycle 25 peaked in 2024–25 and is in decline; the US National Oceanic and Atmospheric Administration (NOAA) publishes a monthly prediction of F10.7 for the following years. The SpaceCDF disposal model in `design/` (MIT licence) carries that prediction to the end of 2030 and continues it with a cycle 26 of three possible amplitudes (weak, nominal and strong, with peak smoothed sunspot numbers of 80, 115 and 160). The three scenarios are plotted with the ensemble of Worked Example 3.4. EOSAT-1's end of mission, two years after the August 2026 epoch, falls in mid-2028, when the predicted F10.7 is 87.4 sfu and falling towards a minimum of about 66 sfu around 2031.

---

## 3.3 Lifetime as a distribution

### 3.3.1 Uncertain inputs: activity, B, attitude

A lifetime depends on three uncertain inputs. The *future solar activity* is the largest: a lifetime that starts at solar maximum can be several times shorter than one that starts at minimum. The *ballistic coefficient* is uncertain through the drag coefficient (±10 % is typical), the area (which depends on attitude and on what the spacecraft does after it stops being controlled) and, for a spacecraft with propellant on board, the mass. And the *initial orbit*, which for a disposal orbit depends on how well the burns were executed.

### 3.3.2 Percentiles and what the rules ask for

When the inputs are uncertain the lifetime is a random variable, and a rule like "less than five years" needs a statement of which value of it is compared with the limit. ESA's requirements say so explicitly. The orbit lifetime shall be assessed probabilistically, including at least the variability obtained by moving the starting epoch through a full solar cycle; other uncertainties, such as the physical characteristics of the object, may be added. The 50th percentile is compared with the limit for an orbit whose eccentricity at end of life is below 0.3, and the 90th percentile for a more eccentric one [ESSBSTU007, 6.2 f–g]. ESA's verification guidelines describe the atmosphere models and solar-activity predictions that can represent the cycle [ESSBHBU002]. ESA's guidance for small spacecraft shows how the same rule applies to a CubeSat [ESACubeSatSDM2025].

ISED's condition is that a LEO satellite be de-orbited as soon as practicable and no later than five years after the end of its operational life [ISEDSMSE00926, D10]; Decision D10 as read for this volume on 15 December 2026 states no percentile and no solar-activity case. The FCC's five-year rule is similarly silent on method in its rule text [FCC2274]. An operator licensed by ISED therefore has to state, and defend, the method it uses. This book's recommendation is to show the distribution, quote the median as ESA does, and report the 90th percentile beside it, so that the reviewer sees how much of the distribution lies beyond the limit.

Distributions built in different ways answer different questions, and both kinds used here are useful. ESA's rule moves the start through a whole solar cycle, so the result does not depend on when the mission happens to end; it is a property of the orbit and the spacecraft. Chapter 5 applies that method to EOSAT-1 for its compliance verification. A design team also wants the distribution *conditional on its own schedule*: given the launch date, the active phase and the predicted cycle, what lifetime should it expect? That is the question Worked Example 3.4 answers.

---

## 3.4 EOSAT-1's natural lifetime

### 3.4.1 Mean and solar-minimum cases

**Worked Example 3.1 — Natural lifetime from 513 km.**

*Inputs.* Initial altitude 513 km (`orbit.yaml` `altitude_km`) above the WGS-84 equatorial radius of 6 378.137 km [ASSUMPTION, as `prop.yaml`'s Δv formula]; $\mu$ = 398 600.4418 km³/s² (`prop.yaml`); $B$ = 77.9 kg/m²; CIRA-72 piecewise exponential density, × 1 (mean activity) and × 0.35 (solar minimum); stop at 120 km.

*Method.* Integrate $\mathrm{d}a/\mathrm{d}t = -\rho\sqrt{\mu a}/B$ with an adaptive Runge–Kutta solver (`scipy.integrate.solve_ivp`, relative tolerance 10⁻⁸) until $a - R_E$ = 120 km. Script `analysis/00_baseline_check.py`, reused by `analysis/ch03_lifetime.py`.

*Result.* 4.95 years at mean activity and 14.15 years at solar minimum. Figure 3.1 shows the altitude against time.

![Figure 3.1](figures/out/fig_l2_3_1_decay.png)

**Figure 3.1** — Left: natural decay of EOSAT-1 from 513 km. Right: the 513 × 390 km disposal orbit, perigee (solid) and apogee (dashed). CIRA-72 mean activity and the × 0.35 solar-minimum case, $B$ = 77.9 kg/m².

*[Source: analysis/ch03_lifetime.py (L2); figures/scripts/fig_l2_3_1_decay.py]*

*Check.* (1) A second method, trapezoidal quadrature of $t = \int B\,\mathrm{d}a/(\rho\sqrt{\mu a})$ on 20 000 points, gives 4.95 years. (2) The ratio of the two cases is 2.857 = 1/0.35, the exact $1/k$ scaling the equation predicts. (3) The single-scale-height closed form gives 5.28 years, 6.6 % high for the reason explained in §3.1.2. (4) `prop.yaml` quotes 5.0 and 14.2 years for the same method; O1 Chapter 19 reproduced 4.95 and 14.15.

*Discussion.* The curves show the characteristic shape of drag decay: most of the lifetime is spent within 50 km of the starting altitude, and the last 200 km take weeks. Johnson's review of small-satellite practice found post-mission lifetime in LEO to be the guideline that small satellites most often failed to meet [Johnson2011], and the shape of these curves explains it. It is also why the starting altitude matters so much more than anything that happens in the final year, and why the lifetime map of Figure 3.2 is nearly a straight line on a logarithmic scale.

![Figure 3.2](figures/out/fig_l2_3_2_lifetime_map.png)

**Figure 3.2** — Circular-orbit lifetime against initial altitude for $B$ = 25.5 (EOSAT-1 tumbling), 77.9 (EOSAT-1 as configured) and 150 kg/m², at mean activity (solid) and solar minimum (dashed), CIRA-72 table. Curves are capped at 300 years.

*[Source: analysis/ch03_lifetime.py (L3); figures/scripts/fig_l2_3_2_lifetime_map.py]*

Read across at five years: with $B$ = 77.9 kg/m² a circular orbit meets five years from 513.6 km or lower at mean activity, but only from 452.8 km or lower at the × 0.35 minimum; it meets 25 years from 613.4 km (mean) or 547.6 km (minimum). EOSAT-1 sits almost exactly on the mean-activity five-year line, which is why its compliance depends on the solar-activity assumption and, with any assumption harsher than the mean, on its disposal burn. For comparison, the same spacecraft would come down in 0.66 years from 400 km and 9.1 years from 550 km at mean activity.

### 3.4.2 Sensitivity to area and attitude

**Worked Example 3.2 — Tumbling against controlled attitude.**

*Inputs.* Dry mass 12.0 kg, $C_D$ = 2.2. Four areas: the configured 0.07 m²; the ram face of the bus alone, 0.226 × 0.366 = 0.0827 m² (`geometry.yaml`, +X along the velocity in NOMINAL); the tumbling mean cross-section of bus and wings, 0.214 m² [EXTENSION X-1], from Cauchy's theorem (a convex body's mean projected area is a quarter of its surface area; a thin plate averages half its one-sided area) and checked by Monte Carlo over 200 000 orientations (NUMBERS.md S1a); and the bus with both wings face-on to the flow, 0.369 m² (NUMBERS.md S1f).

*Method.* $B = m/(C_D A)$; lifetimes with the circular and eccentric integrators.

*Result.* Table 3.1.

**Table 3.1** — EOSAT-1 lifetime sensitivity to the drag area (CIRA-72; dry mass, $C_D$ = 2.2).

| Area case | A (m²) | B (kg/m²) | Natural, mean (yr) | Natural, solar min. (yr) | Disposal orbit, solar min. (yr) |
|---|---|---|---|---|---|
| Configuration value | 0.07 | 77.9 | 4.95 | 14.15 | 4.17 |
| Bus ram face only | 0.0827 | 66.0 | 4.19 | 11.98 | 3.53 |
| Tumbling mean [X-1] | 0.214 | 25.5 | 1.62 | 4.63 | 1.36 |
| Wings face-on | 0.369 | 14.8 | 0.94 | 2.69 | 0.79 |

*[Source: analysis/ch03_lifetime.py (L4)]*

*Check.* Lifetime is proportional to $B$ in the circular case: 14.15 × 25.5/77.9 = 4.63 years, the value the integrator gives.

*Discussion.* If EOSAT-1 tumbles after passivation, its natural lifetime at solar minimum falls to 4.63 years, inside the five-year rule without any burn. This cannot be credited in a compliance case. The attitude of a spacecraft after its control is switched off is not known: it may tumble, it may settle into a gravity-gradient or aerodynamically stable attitude with a small cross-section, or its wings may come to rest edge-on. ESA's verification asks for the area to be based on a justified configuration [ESSBSTU007, 6.2 f, NOTE 4], and an optimistic assumption about tumbling is the kind of claim a review board rejects. The sensitivity does tell the team two useful things: the configured 0.07 m² is the most conservative of the four areas for compliance (it gives the longest lifetime), and correcting it to the bus's ram face, as S5 will, shortens every lifetime by 15.4 %.

---

## 3.5 Cross-check with an empirical model and the solar cycle

**Worked Example 3.3 — NRLMSIS 2.1 cross-check.**

*Inputs.* NRLMSIS 2.1 through `pymsis` 0.13; F10.7 and its 81-day mean held at 70 and at 140 sfu, Ap = 12; $B$ = 77.9 kg/m²; initial orbits 513 km circular and 513 × 390 km.

*Method.* The density profile from 100 to 800 km in 5 km steps is the global mean over latitudes (5° grid, area-weighted), longitudes (15° steps, so all local times at a fixed universal time) and four days at the equinoxes and solstices. Log-density is interpolated in altitude and the same orbit-averaged equations are integrated. Script `analysis/ch03_lifetime.py` (L5).

*Result.* From 513 km: 5.45 years at F10.7 = 140 and 29.24 years at a sustained F10.7 = 70. From the 513 × 390 km disposal orbit: 1.67 years at 140 and 6.59 years at a sustained 70.

*Check.* The global-mean profiles agree to three significant figures with the NRLMSIS 2.1 table that SpaceCDF ships (ratio 1.000 at 400, 513 and 600 km for both flux values), which was generated by a different program from the same model.

*Comparison with the configuration.* `prop.yaml` quotes an NRLMSIS 2.1 cross-check of 4.7 years at F10.7 = 140, 33 years at a sustained 70 and 7.2 years from the disposal orbit at a sustained 70. This book's calculation gives 5.45, 29.24 and 6.59 years, differences of +16.0 %, −11.4 % and −8.5 %. The differences go in both directions, so a single change of the geomagnetic index or of the stop altitude cannot explain them; the configuration does not record the averaging or indices it used. Until the method behind the configuration's figures is known, this book quotes its own values and flags the configuration's as not reproduced (logged in `analysis/CHANGES_ch03.md`). The conclusion O1 draws from the configuration's figures stands with either set: a sustained F10.7 of 70 would carry the disposal orbit beyond five years.

**What the CIRA cases correspond to.** Searching for the constant F10.7 at which the NRLMSIS table gives the same natural lifetime as each CIRA case gives 146.1 sfu for the CIRA mean table and 94.7 sfu for the × 0.35 case. The configuration's "solar minimum" is a moderately low activity level. A deep minimum held for several years is more severe.

### 3.5.1 Lifetime counted from EOSAT-1's own end of mission

**Worked Example 3.4 — Lifetime as a distribution for EOSAT-1's schedule.**

*Inputs.*

- End of mission between 20 August 2028 (two-year active phase, `prop.yaml`) and 20 August 2029 (three-year design life, series baseline), in monthly steps: 13 dates.
- Solar activity: NOAA's monthly F10.7 prediction to December 2030, then cycle 26 with weak, nominal or strong amplitude (SpaceCDF `physics/disposal.py`, MIT): 3 scenarios.
- Ballistic coefficient: $B$ = 77.9 kg/m² × 0.70, 0.85, 1.00, 1.15, 1.30, a ±30 % band covering the drag coefficient, the area cases above except free tumbling, and the propellant mass: 5 values.
- Density: NRLMSIS 2.1 global mean, SpaceCDF table (Ap 12), as F10.7 varies month by month.
- Initial orbits: 513 km circular (no disposal) and 513 × 390 km (after NOM-014).

*Method.* 13 × 3 × 5 = 195 equally weighted members. A vectorised fixed-step integrator (one-day steps, second-order Runge–Kutta, 90-point orbit average) propagates all members together with F10.7 evaluated at each step. Percentiles of the 195 lifetimes. Script `analysis/ch03_lifetime.py` (L7).

*Result.* Table 3.2 and Figure 3.3.

**Table 3.2** — EOSAT-1 lifetime from end of mission, 195-member ensemble (years).

| Orbit | p10 | p50 | p90 | Range | Fraction ≤ 5 yr |
|---|---|---|---|---|---|
| Natural decay from 513 km | 6.14 | 8.26 | 16.6 | 5.32–18.1 | 0 |
| Disposal orbit 513 × 390 km | 3.91 | 4.60 | 5.41 | 3.50–5.95 | 0.744 |

*[Source: analysis/ch03_lifetime.py (L7)]*

![Figure 3.3](figures/out/fig_l2_3_3_ensemble.png)

**Figure 3.3** — Left: F10.7 scenarios, the NOAA prediction to 2030 followed by three cycle-26 amplitudes; EOSAT-1's end of mission falls in the shaded band. Right: the distribution of lifetimes after end of mission for the disposal orbit and for natural decay, with medians (solid) and 90th percentiles (dashed).

*[Source: analysis/ch03_lifetime.py (L7); SpaceCDF physics/disposal.py (NOAA prediction, cycle-26 scenarios); figures/scripts/fig_l2_3_3_ensemble.py]*

For the nominal ballistic coefficient and an end of mission in August 2028, the disposal orbit lasts 5.19, 4.93 and 4.71 years with a weak, nominal and strong cycle 26, and natural decay lasts 15.03, 8.62 and 6.95 years.

*Check.* (1) With F10.7 held constant at 140 sfu the vectorised integrator gives 5.45 years (natural) and 1.67 years (disposal), identical to the adaptive solver of Worked Example 3.3. (2) The distribution is bounded by the constant-flux cases: every member lies between the sustained-140 and sustained-70 lifetimes. (3) The ordering of the cycle-26 scenarios is the expected one (a stronger cycle gives a shorter lifetime).

*Discussion and design-review finding L2-DR-02.* EOSAT-1's end of mission falls in the declining phase of cycle 25, and its disposal orbit decays through the cycle-25 minimum around 2031. The configuration's "solar minimum" case (× 0.35, equivalent to a constant 94.7 sfu) is milder than that real minimum, so the residual lifetime of 4.17 years and its 16.6 % margin to five years (NUMBERS.md H3b) overstate what the schedule supports. Counted from EOSAT-1's own end of mission:

- the median residual lifetime is 4.60 years, 8.0 % inside the five-year limit (Chapter 4 computes the margins);
- the 90th percentile is 5.41 years, outside it;
- for the nominal spacecraft and a 2028 end of mission, the margin is 1.4 % with a nominal cycle 26, and a weak cycle 26 gives 5.19 years, a non-compliance.

The result does not mean that EOSAT-1 fails ESA's rule, which compares the median over a full cycle of start dates: Chapter 5 performs that check and finds a median residual lifetime of 1.63 years for the disposal orbit, comfortably compliant, and 4.83 years for natural decay, borderline and dependent on the density model. The schedule-conditional result shows instead that the claim "4.2 years at solar minimum, 16 % margin" used in O1 and in `prop.yaml` rests on a calibration that is milder than the minimum the spacecraft will actually decay through. For an ISED licence, which names no percentile, the operator would have to argue the method.

The options for the review are: (a) adopt ESA's median method explicitly in the debris mitigation plan and report the 90th percentile beside it; (b) lower the disposal perigee: 360 km needs 42.8 m/s impulsive, about 570 arcs, which the iodine thruster's Δv covers but which adds about 110 starts to a thruster whose start count is already the scarce item (Chapter 6 owns this trade); (c) shift the end of mission so that the disposal orbit decays through the rising phase of cycle 26 (a later end of mission shortens the lifetime, at the cost of more drag make-up and a thinner reserve, see Chapter 4 finding L2-DR-03); (d) carry a drag device as a backup to raise the area after passivation (Chapter 6); or (e) accept the risk and record it. The finding is logged in `analysis/CHANGES_ch03.md`.

Natural decay, by contrast, never meets five years in any member of the ensemble (p10 6.14 years). The conclusion that EOSAT-1 needs its disposal burn therefore holds under every activity assumption tested.

---

## 3.6 A cooling thermosphere

The density of the thermosphere is falling over decades, independently of the solar cycle. Carbon dioxide warms the lower atmosphere but cools the upper atmosphere, because above about 100 km it radiates heat to space more efficiently than it absorbs; a cooler thermosphere contracts and its density at a fixed altitude drops. Brown, Lewis, Kavanagh and Cnossen modelled the effect for future emission scenarios and found that density at LEO altitudes will continue to decrease through this century, lengthening orbital lifetimes and therefore the time that debris stays in orbit and the collision risk it carries [Brown2021].

For design work the effect enters through the density scaling. Lifetime is inversely proportional to a uniform density factor, so a 10 % lower density lengthens EOSAT-1's natural lifetime at mean activity from 4.95 to 5.50 years. On the disposal orbit at the × 0.35 solar minimum, a 10 % reduction moves the residual lifetime from 4.17 to 4.63 years and a 20 % reduction to 5.21 years, past the limit. These percentages illustrate the sensitivity and are not predictions for 2030. A compliance case made today with a climatological density model contains no allowance for a trend that moves every lifetime in the unfavourable direction. A team that claims a margin should know which way the trend runs and roughly how large it is over the years its spacecraft will spend in orbit. Brown and colleagues also note the consequence for capacity: if drag weakens, the natural cleansing of every shell slows, and the source and sink balance of Chapter 2 shifts towards growth.

---

## 3.7 Verifying a lifetime claim

A lifetime is verified by analysis, so the evidence is the analysis itself: its method, inputs and checks. A reviewer looks for the following.

1. **The method and model named**, with version: decay equations used (circular or orbit-averaged eccentric), atmosphere model, solar-activity input and stop altitude.
2. **The inputs traced**: mass (dry or wet, and when), drag coefficient, area and the attitude that justifies it, initial orbit and epoch.
3. **The distribution and its percentile.** The percentile the applicable rule asks for, the method of building the distribution (ESA's cycle-phase method, or a schedule-conditional ensemble as here), and the tail.
4. **An independent check**: a second method (quadrature against ODE, closed form, a second tool such as ESA's DRAMA/OSCAR or NASA's DAS), a limiting case, and comparison with a published value. ESA's verification guideline names DRAMA as the agency's tool [ESSBHBU002].
5. **Sensitivities**: at least the ballistic coefficient and the solar activity, and any assumption that would change the verdict.
6. **Assumptions listed** as assumptions, so they can be revisited when the configuration changes.

In flight the claim is revisited. The decay rate in the first weeks after launch (33.0 m per day predicted at mean activity) gives a fitted ballistic coefficient; the drag make-up manoeuvres of the active phase measure the effective density; and before disposal the end-of-life review recomputes the residual lifetime with the then-current solar prediction (O1 Chapter 19, card EOL-003 asks flight dynamics for both the mean and the solar-minimum figure). The EOSAT-1 simulator propagates its orbit with SGP4 from a fixed element set and does not model drag decay, so ten days of simulated GPS altitude will not reproduce Figure 3.1 (Problem 7).

---

## Summary

| Topic | Main points |
|---|---|
| Circular decay | $\mathrm{d}a/\mathrm{d}t = -\rho\sqrt{\mu a}/B$; lifetime ∝ $B$ and ∝ $1/k$ for density × $k$; 33.0 m/day at 513 km, mean activity |
| Closed form | $t_L \approx HB/(\rho_0\sqrt{\mu a_0})$; 5.28 yr against 4.95 yr numerical for EOSAT-1 |
| Eccentric decay | Orbit-averaged Gauss equations; apogee falls first; 513 × 390 km lasts 1.46 / 4.17 yr (CIRA mean / × 0.35) |
| Models | CIRA-72 table (configuration); NRLMSIS 2.1 via pymsis; the × 0.35 case ≡ constant F10.7 of 94.7 sfu |
| NRLMSIS cross-check | 5.45 yr (F = 140) and 29.24 yr (F = 70 held) from 513 km; 6.59 yr from the disposal orbit; the configuration's 4.7/33/7.2 not reproduced |
| Distribution | ESA: median over a full cycle of start dates (p90 if e > 0.3). EOSAT-1 schedule-conditional: disposal p50 4.60 yr, p90 5.41 yr; natural p50 8.26 yr |
| Finding L2-DR-02 | Disposal margin of 16.6 % rests on a mild solar-minimum calibration; from the actual end-of-mission date the margin is 1.4 % (nominal) to negative (weak cycle 26) |
| Attitude | Tumbling would give 4.63 yr natural at × 0.35 but cannot be credited |
| Cooling thermosphere | Lower density lengthens lifetimes; 20 % lower density takes the disposal orbit to 5.21 yr at × 0.35 |

---

## Problems

1. **Energy method.** Derive $\mathrm{d}a/\mathrm{d}t$ for a circular orbit from the energy lost to drag per orbit, and show that it gives $\Delta a_\mathrm{rev} = -2\pi\rho a^2/B$. Evaluate it for EOSAT-1 at 513 km with ρ = 5.683 × 10⁻¹³ kg/m³. *Answer: 2.177 m per revolution, 33.0 m per day.*

2. **Density scaling.** Show that multiplying the density everywhere by a constant $k$ multiplies the lifetime of a circular orbit by exactly $1/k$. Does the same hold for the eccentric disposal orbit? *Answer: yes, for both, since every rate in the orbit-averaged equations is proportional to ρ; time is rescaled by $1/k$. The baseline ratios 14.15/4.95 and 4.17/1.46 both equal 2.86.*

3. **A 3U CubeSat.** A 3U CubeSat of 4.0 kg with $C_D$ = 2.2 and a mean area of 0.03 m² [ASSUMPTION] is released at 400 km and at 550 km. Using the CIRA-72 table, compute its lifetime at mean activity and at the × 0.35 case, and compare with D1 §7.3.3. *Answer: B = 60.6 kg/m²; 0.51 and 1.47 years from 400 km; 7.08 and 20.23 years from 550 km.*

4. **Brackets for an eccentric orbit.** Explain why the 513 × 390 km disposal orbit lives longer than a circular orbit at 390 km (0.54 years at mean activity) and shorter than a circular orbit at its mean altitude of 451.5 km (1.71 years). Where in the bracket does the eccentric result (1.46 years) lie, and why? *Answer: most drag acts near perigee, where density exceeds that at the mean altitude, so it decays faster than a circular orbit at 451.5 km; but the spacecraft spends most of each orbit well above 390 km, so it decays slower than a circular orbit there. It lies near the upper bound because the orbit first circularises by losing apogee, spending a long time at mean altitudes not far below 451.5 km.*

5. **Uncertainty in B.** If $B$ is log-normally distributed with a standard deviation of 30 % in its logarithm and median 77.9 kg/m², what fraction of outcomes meets five years from 513 km at mean activity (CIRA-72)? *Answer: lifetime ∝ B, so P(L ≤ 5) = Φ(ln(5/4.95)/0.30) = 0.513.*

6. **Cooling and compliance.** Using Brown and colleagues' conclusion qualitatively, argue the direction of the effect on a five-year compliance case made today for a spacecraft that will re-enter around 2050. With the lifetime scaling of Problem 2, what density reduction would take EOSAT-1's disposal orbit from 4.17 to 5.00 years in the × 0.35 case? *Answer: lifetimes lengthen, so the case becomes optimistic; 1 − 4.17/5.00 = 16.6 % lower density (the script gives 4.63 yr at −10 % and 5.21 yr at −20 %).*

7. **Simulator check.** Fly the EOSAT-1 simulator for ten simulated days and record the GPS altitude. Compare the trend with the 33.0 m per day of Problem 1. Explain why the simulator does not show it. *Answer: the simulator propagates a fixed TLE with SGP4, whose drag term (B\*) in the configuration's element set is set to a nominal small value, and refits only after commanded Δv; it is not a drag model, so the altitude oscillates over each orbit (503–530 km) without a decay comparable to 33 m per day.*

8. **Percentile choice.** A disposal orbit with an eccentricity of 0.35 at end of life has a lifetime distribution with p50 = 3.8 years and p90 = 6.1 years. Does it meet ESA's five-year requirement? *Answer: no; for e > 0.3 the 90th percentile is compared with the limit [ESSBSTU007, 6.2 g], and 6.1 > 5.*

---

## References

Keys refer to `SOURCES.md` of this volume.

Brown2021; ECSSE100004; Emmert2021; ESACubeSatSDM2025; ESSBHBU002; ESSBSTU007; FCC2274; ISEDSMSE00926; Johnson2011; Picone2002 (further reading); series volumes D1, D3, O1, O3, S5. The CIRA-72 table is taken from Vallado, *Fundamentals of Astrodynamics and Applications* (closed; further reading), as in `prop.yaml`; the NOAA F10.7 prediction and the cycle-26 scenarios are taken from the SpaceCDF disposal model in `design/packages/spacecdf-common` (MIT licence).
