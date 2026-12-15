# Chapter 8 — Orbit products: TLEs, SGP4 and ephemeris exchange

An orbit determination produces a state and a covariance inside one team's software. Everyone else needs it in a form they can use: a station needs pointing angles, the planner needs pass and eclipse times, a screening service needs a predicted ephemeris with a realistic covariance, the spacecraft needs a state it can propagate on board, and the public catalogue distributes its own orbit for every object in a compact element set. This chapter is about those products. It starts with SGP4 and the two-line element set, because the EOSAT-1 simulator, like most of the small-satellite world, runs on them: what the theory includes, what its drag term B* absorbs, and how fast its predictions part company with a numerical orbit. It then fits mean elements to a state by differential correction, as the simulator does after every burn, and sets out the CCSDS orbit data messages that have replaced ad hoc formats for exchanging orbits. It ends with the two deliveries an operator must get right: the ephemeris for the screening service and the state vector uploaded to the spacecraft. Two of EOSAT-1's configuration values turn out to disagree with the rest of the baseline along the way, and both are reported as design-review findings.

## Learning outcomes

After this chapter you should be able to:

1. Explain SGP4's theory, its mean elements and its accuracy limits, and decode the drag term B*.
2. Fit a TLE to a state vector or an ephemeris by differential correction, and judge the fit.
3. Produce and read CCSDS OPM, OMM, OEM and OCM messages and choose the right one for a purpose.
4. Specify the ephemeris and covariance an operator must share with a screening service.

---

## 8.1 SGP4 and the general-perturbations catalogue

### 8.1.1 Theory and the TEME frame

SGP4 is an analytical propagator: given a set of mean elements at an epoch, it computes the position and velocity at any other time from closed-form expressions, without stepping through the orbit. It descends from Brouwer's solution for the zonal geopotential and a power-law atmosphere for drag, and includes secular and long-period effects of J₂, J₃ and J₄, the short-period effects of J₂, and a secular drag decay driven by a single coefficient. For periods longer than 225 minutes a deep-space branch (SDP4) adds lunar and solar terms and resonances; EOSAT-1 never uses it. Vallado, Crawford, Hujsak and Kelso's 2006 revision is the public reference description and code, with verification cases that every implementation should reproduce [VALLADO-2006]. The `sgp4` Python package used by the EOSAT-1 simulator and by this book's scripts wraps that code [SGP4-PY].

Three properties of SGP4 shape how its products may be used.

- **Mean elements belong to the theory.** The elements in a TLE are not osculating elements. They are the values that, inserted into SGP4's equations, best reproduce the observations they were fitted to. Converted to a state and propagated with another model, or compared with a GPS fix as if they were osculating, they give the wrong answer. EOSAT-1's TLE mean motion of 15.24 rev/day gives a Kepler semi-major axis of 6871.93 km, SGP4's own Brouwer mean semi-major axis is 6868.88 km, and the osculating semi-major axis computed from SGP4's state over one orbit swings between 6859.45 and 6878.35 km with a mean of 6868.94 km (Problem 8.3; Chapter 2 treats the distinction).
- **The frame is TEME.** SGP4 outputs position and velocity in the true-equator, mean-equinox frame of the epoch, a frame defined by the theory's history and not used anywhere else. Converting to GCRF or to an Earth-fixed frame needs the specific rotation described in Chapter 2. The EOSAT-1 simulator rotates TEME to Earth-fixed axes with Greenwich mean sidereal time alone.
- **The constants are WGS-72.** SGP4 uses μ = 398 600.8 km³/s² and the WGS-72 Earth radius and zonal coefficients. Fitting SGP4 data with a WGS-84 force model introduces a metre-level discrepancy before any physics differs (Chapter 7, Worked example 7.1).

### 8.1.2 B* and what it absorbs

SGP4 models drag with one coefficient, B*, in units of inverse Earth radii, defined through a reference density ρ₀ = 0.15696615 kg/m²/ER in the reference code:

$$B^* = \frac{\rho_0}{2}\,\frac{C_D A}{m}\qquad\Longleftrightarrow\qquad B = \frac{m}{C_D A} = \frac{\rho_0}{2B^*}$$

with B the ballistic coefficient of Chapter 5. In a catalogue element set B* is fitted to the observed decay over the fit span, and its value absorbs everything the theory's fixed atmosphere does not represent: the actual solar activity, attitude changes, mis-modelled area, even small manoeuvres. A fitted B* therefore describes the element set more than the spacecraft, and it can be negative. It is still informative: a B* that implies a physically impossible ballistic coefficient is a warning about the element set or about a model somewhere else.

**Worked example 8.1 — What EOSAT-1's TLE says about drag.**

**Inputs.** `orbit.yaml` TLE: line 1 carries ndot/2 = 0.00000100 rev/day² and B* = 1.0 × 10⁻⁵ ER⁻¹. Configured B = 77.9 kg/m² and design density 6.45 × 10⁻¹³ kg/m³ (`prop.yaml`), giving a decay of 37.49 m/day at 513 km (Worked example 5.3). Wet mass 12.40 kg, C_D = 2.2.

**Method.** (i) B from B* with the relation above. (ii) The decay SGP4 actually produces: propagate the TLE for 30 days and fit a line to SGP4's internal mean semi-major axis (the `am` attribute of the reference code). (iii) The decay implied by the ndot/2 field, da/dt = −(2/3) a ṅ/n. (iv) The B* that makes SGP4 decay at the configuration's rate, found by scaling (the SGP4 decay is linear in B* for small B*) and checked by running it. (v) The along-track difference between SGP4 with the two B* values.

**Result.** The TLE's B* corresponds to C_D A/m = 1.274 × 10⁻⁴ m²/kg, a ballistic coefficient of 7848 kg/m², or a drag area of 7.2 cm² at 12.378 kg and C_D = 2.2: about the size of a postage stamp. SGP4 with this element set decays at 1.453 m/day; the ndot/2 field, which SGP4 does not use, implies 0.601 m/day. The configuration's drag decays the orbit at 37.49 m/day, 25.8 times faster than the simulator's SGP4 orbit. A B* of 2.5803 × 10⁻⁴ ER⁻¹ makes SGP4 decay at 37.69 m/day (it corresponds to B = 304.2 kg/m² because SGP4's built-in atmosphere is denser at this height than the design density). The two SGP4 orbits differ along track by 2.59 km after one day, 23.3 km after three days and 127.0 km after seven.

**Check.** The two decay routes for the TLE agree in order of magnitude (1.45 and 0.60 m/day), and both are more than an order of magnitude below the configured rate. The batch orbit determination of Chapter 7 found the same thing independently: fitting simulated GPS fixes of the SGP4 orbit with the configured drag model, the drag scale factor came out at 0.032 ± 0.008, a drag about 31 times smaller than configured. The seven-day along-track difference also agrees with Chapter 5's quadratic law, (3/4) n Δȧ t², which gives 126.8 km for the 36.04 m/day difference in decay rate.

*[Source: analysis/ch08_bstar.py S1–S6; analysis/ch07_batch_gps.py B3; analysis/ch08_problems.py]*

**Finding S5-DR-06. The simulator's orbit carries almost no drag.** The orbit that the simulator, the planner and the control system propagate is SGP4 of the `orbit.yaml` TLE, whose B* = 1.0 × 10⁻⁵ is equivalent to a ballistic coefficient of 7848 kg/m², a hundred times the configured 77.9 kg/m². The simulated EOSAT-1 therefore loses altitude at about 1.5 m per day where its own propulsion budget assumes 37.5 m per day at the design density, and over a two-year mission the simulator would show 1.06 km of decay where the budget pays for 27.4 km. Drag make-up burns flown on the simulator would raise an orbit that is not falling, and orbit-determination exercises on simulator data will recover a drag parameter that contradicts the configuration. The options are: (a) set B* in the TLE to 2.58 × 10⁻⁴, which makes SGP4 decay at the configured design rate (but SGP4's fixed atmosphere then ignores the solar cycle, so the decay is right only on average); (b) give the simulator a drag-decay term outside SGP4 that applies the configured B and a density model to the mean elements between burns, re-fitting the element set as it already does after a burn; (c) keep the TLE and state the limitation in the instructor material, accepting that drag make-up and lifetime cannot be exercised on the simulator. If finding S5-DR-04 (Chapter 5) re-baselines B at 21.3 kg/m², the B* of option (a) becomes about 3.66 times larger again. The finding changes no flight value; it concerns the training system's fidelity, and belongs to the author, the simulator owner and O1.

### 8.1.3 Accuracy and how it degrades with age

The accuracy of an SGP4 prediction has two parts: how well the element set represents the orbit at its epoch, which depends on the observations behind it, and how fast the theory's simplifications and the unmodelled forces pull the prediction away, which grows with time from the epoch. The second part can be measured against a numerical propagator.

**Worked example 8.2 — SGP4 against a numerical propagator over seven days.**

**Inputs.** SGP4 of the `orbit.yaml` TLE, sampled every 5 min. Numerical model: two-body plus J₂–J₄ (Chapter 7's model, WGS-84 constants), first without drag, since the TLE's own drag is negligible (Worked example 8.1), then with the configured drag (B = 77.9 kg/m², design density).

**Method.** Fit the numerical initial state to the SGP4 positions over the first day by batch least squares (289 positions, noise-free, six parameters). Propagate both seven days and express SGP4 minus numerical in RIC.

**Result.** The day-1 fit leaves RMS residuals of 4.2, 6.39 and 6.79 m per axis, with a largest residual of 18.9 m. Without drag, SGP4 and the numerical orbit differ by 18 m along track at day 1, 644 m at day 3 and 4.40 km at day 7; the radial difference never exceeds 10 m and the cross-track 49 m. With the configured drag in the numerical model, the along-track difference reaches 2.75 km at day 1, 24.1 km at day 3 and 130.6 km at day 7, with radial differences up to 1.66 km.

**Check.** The drag case is dominated by the drag difference of Worked example 8.1; Chapter 5's quadratic law predicts 126.8 km at day 7, within 3.0 % of the 130.6 km found. The no-drag case isolates SGP4's theory error relative to a J₂–J₄ numerical model: metres over a day, kilometres over a week, nearly all along track, which is how a small error in the mean motion implied by the theory shows itself.

*[Source: analysis/ch08_sgp4_vs_numerical.py N1–N3]*

![Figure 8.1](figures/out/fig_s5_08_1_sgp4_error.png)

**Figure 8.1** — SGP4 minus numerical position of EOSAT-1 in RIC over seven days, the numerical orbit fitted to SGP4 over day 1 (shaded). Upper: numerical model without drag. Lower: numerical model with the configured drag; the scale is about thirty times larger.

*[Source: analysis/ch08_sgp4_vs_numerical.py; figures/scripts/fig_s5_08_1_sgp4_error.py]*

For operations, an SGP4 element set is a convenient, self-consistent description of the simulator's orbit, and the simulator's planner and control system agree with each other because they all use it; it is not a description of where the real spacecraft would be after a week in the real atmosphere. The theory error alone, a few kilometres along track after a week, is larger than any screening service would accept for a manoeuvrable spacecraft's own ephemeris, so the operator shares an ephemeris from its own orbit determination (Section 8.5) in place of its element set.

## 8.2 The TLE format and its end

The two-line format packs an element set into two 69-character lines. Table 8.1 decodes EOSAT-1's.

**Table 8.1** — Fields of the EOSAT-1 TLE in `orbit.yaml`.

| Line, columns | Field | EOSAT-1 value | Meaning |
|---|---|---|---|
| 1, 3–7 | Catalogue number | 99001 | NORAD catalogue number (five digits) |
| 1, 10–17 | International designator | 26001A | Launch year, launch number, piece |
| 1, 19–32 | Epoch | 26232.50000000 | Year 2026, day 232.5 = 20 August 2026, 12:00 UTC |
| 1, 34–43 | ndot/2 | .00000100 | Half the first derivative of mean motion, rev/day²; not used by SGP4 |
| 1, 54–61 | B* | 10000-4 | Mantissa with assumed leading decimal point and exponent: 0.10000 × 10⁻⁴ = 1.0 × 10⁻⁵ ER⁻¹ |
| 2, 9–16 | Inclination | 97.3900° | Sun-synchronous value for this mean motion (Chapter 4) |
| 2, 18–25 | RAAN | 120.0000° | Gives LTAN ≈ 10:00 at the epoch |
| 2, 27–33 | Eccentricity | 0001200 | 0.00012 (leading decimal point implied) |
| 2, 35–42 | Argument of perigee | 90.0000° | |
| 2, 44–51 | Mean anomaly | 270.0000° | |
| 2, 53–63 | Mean motion | 15.24000000 | rev/day; period 94.49 min |

*[Source: orbit.yaml; field layout per [KELSO-GP] and [VALLADO-2006]]*

The format has run out of room. Its five-digit catalogue number cannot hold the objects now being catalogued, and its two-digit year is ambiguous. CelesTrak has distributed the same general-perturbations data as CCSDS Orbit Mean-Elements Messages since 2020 and recommends that users move to them [KELSO-GP]. As a stopgap for software that cannot change, catalogue numbers from 100 000 to 339 999 are written in the TLE's five characters in the Alpha-5 scheme, which replaces the leading two digits with a capital letter, A for 10 through Z for 33, skipping I and O to avoid confusion with 1 and 0 [TraCSS-OMM]. So E1234 is object 141 234 and Z9999 is 339 999 (Problem 8.7). The US Traffic Coordination System for Space specifies its OMM content in a public document that cites CCSDS 502.0-B-3, restricts the centre to Earth and the time system to UTC, gives SGP4 as the mean-element theory and TEME as the frame, and describes the messages as suited to pointing antennas and planning contacts, recommending against their use to assess interference between spacecraft or to start a numerical integration [TraCSS-OMM].

## 8.3 Fitting mean elements: differential correction

Producing an element set is itself an orbit determination, with SGP4 as the dynamics. Given observations or an ephemeris, the mean elements **q** = (n, e, i, Ω, ω, M), and optionally B*, are adjusted by Gauss–Newton iteration to minimise the residuals between SGP4's predictions and the data:

$$\mathbf{q}_{j+1} = \mathbf{q}_j + (J^TWJ)^{-1}J^TW\left[\mathbf{z} - \mathbf{h}_{SGP4}(\mathbf{q}_j)\right]$$

with J the Jacobian of the SGP4 output with respect to the elements, usually taken by finite differences because SGP4 is not easily differentiated by hand. Two practical points matter. For a near-circular orbit the classical (e, ω, M) triplet is nearly singular; fitting the non-singular combinations e cos ω, e sin ω and the mean argument of latitude ω + M avoids it (Chapter 2). And the result depends on the fit span: an element set fitted to one state at one instant reproduces that state exactly but represents the theory's short-period terms only at that point, while one fitted over a day of ephemeris averages them and predicts better.

### 8.3.1 The simulator's burn re-fit

The EOSAT-1 simulator applies every burn as a single impulse at the burn mid-point and then re-fits the TLE (`smo_common.orbit.propagator`: `apply_delta_v`, `_fit_satrec`). The method is the single-point case: take SGP4's state at the burn epoch from the current elset, add the Δv to the velocity, and solve for the six mean elements (in the non-singular form above) that make SGP4 reproduce the new state at that epoch, with a finite-difference Jacobian and convergence to 1 mm and 10⁻⁹ km/s. The new elset takes the burn epoch as its own, inherits B* and the identity fields of the old one, and must pass guards: a position residual under 1 m, a change of semi-major axis under 50 km and an eccentricity under 0.02. The orbit's `epoch_version` is incremented so that the planner and control system discard their cached predictions.

**Worked example 8.3 — Re-fitting the TLE after a 0.85 m/s burn.**

**Inputs.** `orbit.yaml` TLE; the simulator's own `OrbitPropagator.apply_delta_v`; a 0.85 m/s prograde burn (the `orbit_manoeuvre` default of the former monopropellant baseline; the iodine thruster delivers the same Δv as eleven 20-minute arcs, which the simulator applies in 300 s segments) at 18:00 UTC, six hours after the epoch, applied as one impulse.

**Method.** Call `apply_delta_v` and read its report and the new elset. Check Δa against the circular-orbit Gauss result 2aΔv/v with the WGS-72 μ. Compare the new elset with a numerical (J₂–J₄) propagation of the exact post-burn state at +1 orbit, +6 h and +24 h, and repeat the comparison for the old elset and an unburned numerical propagation, to separate the fit from SGP4's own behaviour. Measure the along-track offset between old and new elsets after 24 h.

**Result.** The fit converges with a residual of 0.050 mm in position and 0.0001 mm/s in velocity, well inside the 1 m guard. The mean semi-major axis rises from 6871.9289 km to 6873.4553 km, Δa = 1526.4 m. The new element set is

```
1 99001U 26001A   26232.75000000  .00000100  00000-0  10000-4 0  9991
2 99001  97.3900 120.2464 0001189 312.4142 338.3061 15.23492379    14
```

with the burn epoch, 2026-08-20 18:00 UTC, as its epoch and B* unchanged. Not re-fitting would be expensive: after 24 h the old and new elsets differ by 216.0 km along track, 28.4 s of timing.

**Check.** The Gauss expression gives Δa = 1533.9 m, 0.49 % above the fitted mean value; the difference is the osculating state at one point of the orbit against a mean element. The 24 h offset matches the linear rule of 3πΔa per orbit (219.2 km), and O1's operational rule of about 34 s per m/s per day (O1, Chapter 9), scaled to 0.85 m/s, gives 28.9 s against 28.4 s here. Propagated against the numerical truth, the new elset is 81.8 m behind after one orbit, 336 m after 6 h and 1137 m after 24 h; the old elset against an unburned numerical orbit from its own SGP4 state shows a similar pattern, 127 m after one orbit and 1796 m after 24 h.

*[Source: analysis/ch08_tle_fit.py F1–F4; analysis/ch08_problems.py]*

The last comparison deserves a second look, because it catches out many first attempts at mixing SGP4 and numerical propagation. Both elsets drift from their numerical counterparts by more than a kilometre a day, but they do so because the numerical orbit was started from a single SGP4 state. That state contains SGP4's short-period terms at one point; taken as osculating initial conditions by a different force model, it implies a slightly different mean motion and the two drift apart along track. The fitted comparison of Worked example 8.2, where the numerical orbit was fitted to a day of SGP4 positions, differs by only 18 m after a day. Conversions between theories should therefore be fitted over an arc. The simulator's single-point fit is the opposite case and is correct for its purpose: the simulator's truth is SGP4, so the new elset must reproduce SGP4's post-burn state exactly at the burn, and it does.

## 8.4 CCSDS orbit data messages

The CCSDS Orbit Data Messages standard, CCSDS 502.0-B-3, defines four messages, each in keyword-value text (KVN) or XML [CCSDS-ODM], with the XML schemas common to all navigation data messages in CCSDS 505.0-B-2 [CCSDS-NDMXML]. Volume O1 introduces them for operations (O1, Chapter 9, Table 9.2); this section is about using them as an engineer.

- **Orbit Parameter Message (OPM).** One state vector at an epoch, optionally with Keplerian elements, spacecraft parameters (mass, drag and radiation-pressure areas and coefficients), a 6 × 6 covariance and any number of manoeuvres, each with ignition epoch, duration, mass change, reference frame and Δv components. The natural message for handing over a state, for a launch provider's injection vector, and for announcing a single planned burn.
- **Orbit Mean-Elements Message (OMM).** Mean elements for a named theory (SGP4 for the catalogue), with the TLE-related parameters (B*, ndot, element-set number) in their own block. The modern carrier of catalogue data, and the right message for distributing EOSAT-1's own element set to stations whose antenna controllers run SGP4.
- **Orbit Ephemeris Message (OEM).** A time series of states with an interpolation method and degree, optionally with covariance blocks at chosen epochs. The message for a predicted ephemeris, and what screening services expect from an operator.
- **Orbit Comprehensive Message (OCM).** A flexible combination of state histories, covariance histories, manoeuvre plans and physical properties, intended for detailed exchange between operators and space-traffic services; it can replace the other three where both sides support it.

Each message carries a header (version, creation date, originator), metadata (object name and international designator, centre, reference frame, time system and, for an OEM, the start, stop and usable times and the interpolation), and data. The metadata are where most exchange errors live: a reference frame or time system that the receiver assumes instead of reads, an ephemeris interpolated past its usable stop time, or a covariance in a frame different from the states.

A manoeuvre announcement for one of EOSAT-1's planner arcs in an OPM carries the ignition epoch, a duration of 1207 s at 0.80 mN, a mass change of −0.084 g at 1165 s specific impulse, and the Δv as (0, 0.078, 0) m/s in an RSW-type local frame (Problem 8.6). A 20-minute arc spans 76° of orbit, so the screening service's propagator must model it as a finite thrust, with its thrust spread over the arc. The former 0.33 N thruster flew a 0.85 m/s burn in 31.9 s with a mass change of −4.88 g.

## 8.5 Ephemerides for screening and for the ground segment

A screening service compares each operator's predicted ephemeris with the catalogue and with other operators' ephemerides and issues conjunction data messages for close approaches (Chapter 11). The US screening service's handbook for operators sets out what it accepts and how to deliver it [18SDS-SFS]. The engineering content of the delivery is the same everywhere: an ephemeris long enough to cover the screening window, with any planned manoeuvres included, in a stated frame and time system, with a covariance that is realistic. NASA's conjunction best-practices handbook stresses the last point: a screening service can only compute a meaningful probability of collision from covariances that represent the actual uncertainty [NASA-CA-HB].

**Worked example 8.4 — EOSAT-1's 72-hour OEM with covariance.**

**Inputs.** State and covariance: the six-hour GPS batch solution of Worked example 7.1 at the epoch (seven parameters including the drag scale factor). Three changes for delivery, each stated in the script header: the drag scale factor is reset to the configured value (k = 1, B = 77.9 kg/m²), because the ephemeris must predict the spacecraft's physics and the SGP4 orbit's drag is unrealistic (finding S5-DR-06); its variance is set to (0.20 k)², a 20 % (1σ) density forecast error, with its correlations removed; and a 7 m position floor is added at the epoch in the along-track and cross-track directions, the actual error of Worked example 7.1. Propagation: Chapter 7's force model and state-transition matrix, 60 s steps for 72 h. Proposed requirement X3: along-track 1σ below 1 km at 24 h and 5 km at 72 h `[EXTENSION]`.

**Method.** Propagate state and covariance; express the covariance in RIC at +24 h and +72 h; write the OEM in KVN with a covariance block every hour.

**Result.** The along-track 1σ is 553 m at 24 h and 4959 m at 72 h; the radial 1σ is 10 m and 25 m, the cross-track 1 m and 3 m. With the geometric B = 21.3 kg/m² of finding S5-DR-04, the along-track 1σ becomes 2025 m at 24 h and 18.2 km at 72 h. The message has 4321 ephemeris lines and 73 covariance blocks; its header and first lines are:

```
CCSDS_OEM_VERS = 3.0
CREATION_DATE = 2026-08-20T12:30:00
ORIGINATOR = EOSAT-1 FLIGHT DYNAMICS

META_START
OBJECT_NAME = EOSAT-1
OBJECT_ID = 2026-001A
CENTER_NAME = EARTH
REF_FRAME = TEME
TIME_SYSTEM = UTC
START_TIME = 2026-08-20T12:00:00.000
USEABLE_START_TIME = 2026-08-20T12:00:00.000
USEABLE_STOP_TIME = 2026-08-23T12:00:00.000
STOP_TIME = 2026-08-23T12:00:00.000
INTERPOLATION = HERMITE
INTERPOLATION_DEGREE = 7
META_STOP

2026-08-20T12:00:00.000 -3439.349796 5952.881130 -16.362746 0.843203 0.497396 7.552974
...
COVARIANCE_START
EPOCH = 2026-08-20T12:00:00.000
COV_REF_FRAME = TEME
...
COVARIANCE_STOP
```

(The state line shown is the SGP4 epoch state; the script writes the batch solution's propagated states.)

**Check.** At 24 h the along-track sigma is close to Chapter 5's closed-form along-track error for a 20 % density error (536 m), plus the small orbit-determination contribution: the density forecast dominates, as the covariance analysis of Chapter 7 predicted. With the configured B both X3 limits are met, the 72 h one with less than 1 % to spare; with the geometric B neither is.

*[Source: analysis/ch08_write_oem.py O1–O3]*

The example carries a covariance-realism lesson worth stating in numbers. Inflating the epoch covariance by adding the same 7 m floor in the radial direction too, uncorrelated with velocity, looks harmless and conservative; it raises the 24 h along-track sigma from 553 m to 2072 m. A radial error with no matching velocity error implies a semi-major-axis error of about twice its size, and the propagation turns that into along-track drift. The actual errors of Chapter 7 were large in the radial direction but correlated with velocity in a way that left the energy almost untouched, which is why the predictions were good. Covariance inflation must respect the structure of the errors; a scale factor or floor applied without thought makes the covariance wrong in a different way.

*[Source: analysis/ch08_write_oem.py O4]*

For the screening service the frame needs one more step. This example writes TEME because the simulator's states are TEME; a screening service normally expects an inertial frame such as GCRF or EME2000, and the conversion of Chapter 2 is applied before delivery, with the covariance rotated by the same matrix. For the ground segment, the same propagated orbit feeds the pass and eclipse predictions (O1, Chapter 9), and either an OEM or an OMM goes to stations whose antenna controllers accept it. Figure 8.2 shows the flows.

![Figure 8.2](figures/out/fig_s5_08_2_message_flow.png)

**Figure 8.2** — Orbit-product flows between EOSAT-1 flight dynamics, the screening service, the public catalogue, the ground stations and the spacecraft, with the message used on each.

*[Source: [CCSDS-ODM] message roles; [18SDS-SFS] screening process; figures/scripts/fig_s5_08_2_message_flow.py]*

## 8.6 Uplinking an orbit to the spacecraft

When the on-board orbit must be reset, after a receiver outage, a computer reboot or a burn, the ground uplinks a state. The simulator's orbit tool converts a TLE or a state vector into telecommands (`sim/tools/orbit_tools.py`): six PUS service 20 parameter-set commands, one per component, writing the Earth-fixed position and velocity into the same parameters the GPS receiver fills (0x0231–0x0236), each value packed as an IEEE-754 single-precision float.

Two engineering properties of that design need attention, and Problem 8.8 asks you to quantify them. Single precision has a 24-bit significand, so at an Earth-fixed coordinate of about 6900 km the representable spacing is 0.500 m and at a velocity component of about 7.6 km/s it is 0.488 mm/s. Rounding EOSAT-1's epoch state gives errors of 0.160 m and 0.114 mm/s; a velocity error at the half-spacing bound would drift the on-board orbit by up to 63 m along track per day, acceptable for pointing and time tagging but not for anything more. More seriously, the six commands carry no epoch. A state is meaningless without its time; if the on-board software applies it at the time of execution, every second between the epoch the ground computed and the moment of execution puts the on-board orbit about 7.6 km along track from the truth. A sound design either uplinks the epoch with the state and lets the on-board propagator bring the state forward, or time-tags the commands for execution at the state's epoch through the on-board time-based schedule, with the residual execution jitter checked against the accuracy the on-board users need.

**Finding S5-DR-07. The orbit uplink has no epoch and single-precision values.** As the orbit tool stands, an uplinked state can be wrong by kilometres through timing alone, and by tens of metres per day through rounding. Options: (a) add an epoch parameter (CUC on-board time, as used elsewhere in EOSAT-1's time architecture; S6 and S7) and double-precision values; (b) uplink mean elements and let the on-board software run SGP4, which is compact and self-consistent with the ground; (c) keep the present commands but execute them time-tagged at the state epoch. The finding concerns the tool and the on-board software interface; the flight software owner (S7, *Flight Software*) decides.

*[Source: sim/tools/orbit_tools.py; analysis/ch08_problems.py]*

## 8.7 Verifying orbit products

Each product has its own verification. An SGP4 implementation is verified against the published verification cases of the reference code [VALLADO-2006]; the planned tools/orbitdyn lists that as a benchmark (TOOLS.md). An element-set fit is verified by its residuals and by predicting forward against an independent orbit, as in Worked examples 8.2 and 8.3. An OEM is verified by reading it back with an independent parser, by checking that its interpolated states reproduce the source orbit at points between the nodes, and by confirming that its covariance at a later epoch agrees with the next orbit determination, the overlap test of Chapter 7. Before the first exchange with a screening service, operators run test deliveries that the service checks for format and frame [18SDS-SFS]. An orbit uplink is verified on the simulator end to end: uplink, on-board propagation, comparison with the ground prediction over a day, with the time tag and the rounding both exercised.

## Summary

SGP4 propagates mean elements analytically with J₂–J₄ and a one-parameter drag model in the TEME frame with WGS-72 constants; its elements are defined only through the theory. EOSAT-1's TLE B* of 1.0 × 10⁻⁵ corresponds to a ballistic coefficient of 7848 kg/m² and a decay of 1.45 m/day, 25.8 times less than the configured drag, so the simulator's orbit hardly decays (finding S5-DR-06); a B* of 2.58 × 10⁻⁴ would match the configuration. Fitted over a day to SGP4, a numerical J₂–J₄ orbit stays within 18 m after one day and 4.4 km after seven. The simulator re-fits its TLE after each burn by single-point differential correction to a residual of 0.05 mm, raising the mean semi-major axis by 1526.4 m for 0.85 m/s, and not re-fitting would leave the prediction 216 km and 28.4 s wrong after a day. Conversions between theories must be fitted over an arc. The CCSDS OPM, OMM, OEM and OCM carry states, mean elements, ephemerides and comprehensive data; for screening, EOSAT-1 sends a 72-hour OEM whose along-track sigma, 553 m at 24 h, is set by the density forecast and meets the proposed requirement only with the configured ballistic coefficient. Covariance inflation must respect error structure, and an uplinked state needs an epoch (finding S5-DR-07).

## Problems

**8.1** Decode the post-burn element set of Worked example 8.3: epoch as a calendar date and time, Kepler semi-major axis (WGS-84 μ) and period.

**8.2** What B* corresponds to EOSAT-1's configured B = 77.9 kg/m²? What ballistic coefficient does B* = 2.5803 × 10⁻⁴ ER⁻¹ correspond to, and why is it not 77.9 kg/m² even though it reproduces the configured decay rate?

**8.3** For EOSAT-1's TLE, compare the Kepler semi-major axis from the mean motion, SGP4's Brouwer mean semi-major axis, and the range and mean of the osculating semi-major axis over one orbit. Which would you use to compute a Hohmann transfer, and which to compare with a GPS fix?

**8.4** Using Worked example 8.2, estimate the along-track error of an SGP4 prediction of EOSAT-1 that is 1, 3 and 7 days old, from theory error alone and with the configured drag unmodelled. Which dominates, and what does that imply for the maximum age of element sets used for pass predictions?

**8.5** List the OMM keywords that carry each field of the TLE in Table 8.1, and the metadata an OMM adds that a TLE lacks.

**8.6** Write the manoeuvre section of an OPM for one of EOSAT-1's 0.078 m/s prograde planner arcs: duration at 0.80 mN on 12.378 kg, mass change at 1165 s, Δv components and frame. What else must the OPM contain for the screening service to use it?

**8.7** Decode the Alpha-5 catalogue numbers E1234 and J0042, and encode 270 000 and 339 999.

**8.8** EOSAT-1's orbit is uplinked as six single-precision Earth-fixed values. Compute the representable spacing at a position component of 6900 km and a velocity component of 7.6 km/s, the resulting along-track drift bound per day, and the along-track error if the commands execute 2 s after the state's epoch.

## Answers

**8.1** 20 August 2026, 18:00 UTC; a = 6873.45 km; T = 94.520 min.

**8.2** B* = 1.0075 × 10⁻³ ER⁻¹; B = 304.2 kg/m². SGP4's built-in atmosphere is denser at 513 km than the design density, so a smaller drag parameter gives the same decay.

**8.3** Kepler 6871.93 km; Brouwer 6868.88 km (orbit.yaml quotes 6868.9); osculating 6859.45 to 6878.35 km, mean 6868.94 km. Use a consistent mean value for manoeuvre design and the osculating value computed from SGP4's state vector against a GPS fix.

**8.4** Theory error 18 m, 644 m and 4.40 km; with the configured drag unmodelled 2.75 km, 24.1 km and 130.6 km. Drag dominates for the real spacecraft; pass predictions should use element sets less than a day old or the team's own ephemeris (O1's cards require predictions under 4 to 6 hours old).

**8.5** Open answer (MEAN_MOTION, ECCENTRICITY, INCLINATION, RA_OF_ASC_NODE, ARG_OF_PERICENTER, MEAN_ANOMALY, EPOCH, BSTAR, MEAN_MOTION_DOT, NORAD_CAT_ID, OBJECT_ID; added: MEAN_ELEMENT_THEORY, REF_FRAME, TIME_SYSTEM, CENTER_NAME, full-precision epoch).

**8.6** Duration 1207 s, mass change −0.084 g, Δv (0, 0.078, 0) m/s in an RSW-type frame; plus the pre-manoeuvre state, its epoch, frame and time system, the spacecraft mass, a covariance, and a statement that the manoeuvre is a finite arc (the former 0.85 m/s burn: 31.9 s, −4.88 g).

**8.7** E1234 → 141 234; J0042 → 180 042; 270 000 → T0000; 339 999 → Z9999.

**8.8** 0.500 m and 0.488 mm/s; up to 63 m per day; 2 s × 7.6 km/s ≈ 15 km.

*[Source: analysis/ch08_problems.py; analysis/ch08_sgp4_vs_numerical.py; analysis/ch08_tle_fit.py]*

## References

Open sources cited in this chapter (full entries in SOURCES.md):

- [VALLADO-2006] Vallado, D. A., Crawford, P., Hujsak, R. and Kelso, T. S., "Revisiting Spacetrack Report #3", AIAA 2006-6753, 2006.
- [SGP4-PY] Rhodes, B., *sgp4* Python package, version 2.27, 2026.
- [KELSO-GP] Kelso, T. S., "A New Way to Obtain GP Data (aka TLEs)", CelesTrak, 2020, updated 2025.
- [TraCSS-OMM] NOAA Office of Space Commerce, TraCSS-Spec-004, Release 1.2, 2025 (read for this chapter: Alpha-5, OMM fields, intended use).
- [CCSDS-ODM] CCSDS 502.0-B-3, *Orbit Data Messages*, Blue Book, Issue 3, 2023.
- [CCSDS-NDMXML] CCSDS 505.0-B-2, *XML Specification for Navigation Data Messages*, 2021.
- [18SDS-SFS] 18th and 19th Space Defense Squadrons, *Spaceflight Safety Handbook for Satellite Operators*, v1.7, 2023.
- [NASA-CA-HB] NASA, *Spacecraft Conjunction Assessment and Collision Avoidance Best Practices Handbook*, Rev. 2, Vol. 1, 2026.

Further reading (closed): Vallado, *Fundamentals of Astrodynamics and Applications*.
