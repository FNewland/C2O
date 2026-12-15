# Chapter 11 — Conjunction assessment and collision-avoidance manoeuvres

A screening service warns that a catalogued object will pass close to EOSAT-1 in two days. The operations team (O1, *Spacecraft Mission Operations*, Chapter 9) must decide whether to manoeuvre, and the decision needs three engineering answers: how likely a collision is, how big and how early a burn has to be to make it acceptably unlikely, and whether EOSAT-1 can fly that burn in time. This chapter provides the methods behind those answers. It reads the Conjunction Data Message (CDM), derives the short-encounter probability of collision (Pc) from the geometry and the covariance, sizes along-track and radial avoidance burns with the Clohessy–Wiltshire equations, and works out EOSAT-1's commitment point from the timing constraints of its propulsion and ground segment. The population view (how many objects, how many conjunctions per year, what the catalogue's own orbit determination is worth) belongs to O3, *Space Situational Awareness Analysis*; this chapter takes the operator's side. Every number is computed by `analysis/ch11_cam_sizing.py`, `analysis/ch11_pc.py`, `analysis/ch11_commitment_point.py` and `analysis/ch11_problems.py`, and recorded in `analysis/NUMBERS_ch11.md`. The conjunction example uses a synthetic CDM written for teaching; it describes no real object.

## Learning outcomes

After working through this chapter you will be able to:

1. Read a CDM and identify the quantities that drive the collision risk.
2. Compute the short-encounter probability of collision from the encounter-plane geometry and the combined covariance, and check it by an independent method.
3. Design an along-track or radial-effect avoidance manoeuvre that meets a target Pc reduction, flown as an impulse or a low-thrust arc, and compute the lead time it needs.
4. Explain covariance realism and how a covariance that is too small or too large changes the decision.
5. Specify what EOSAT-1 must share with the screening service, and when.

---

## 11.1 The conjunction problem

The low Earth orbit environment is crowded and getting more so. ESA's 2025 environment report counts about 40 000 tracked objects, and notes that near 550 km the number of debris objects capable of disabling a satellite is now comparable to the number of active satellites [ESA-SER-2025]. EOSAT-1 at 513 km sits in the same shell. A collision with a centimetre-class fragment at a relative speed of more than 10 km/s would end the mission and create a debris cloud that threatens every other spacecraft at that altitude, which is why both regulators and operators treat collision avoidance as an obligation of any spacecraft that can manoeuvre.

The operator does not search for conjunctions. A screening service propagates the operator's ephemeris against the catalogue and issues a CDM when another object is predicted to enter a screening volume around the spacecraft. In the United States the 18th and 19th Space Defense Squadrons provide this service to operators through space-track.org, and their handbook defines the process, the ephemeris formats and the criteria for an emergency-reportable event in low Earth orbit: time of closest approach (TCA) within three days, miss distance within 1 km and Pc of at least $10^{-4}$ [18SDS-SFS]. The civil Traffic Coordination System for Space (TraCSS) of the US Office of Space Commerce is taking over civil screening and distributes mean elements in the CCSDS Orbit Mean-Elements Message (OMM); its specification recommends against using these mean elements to assess physical or electromagnetic interference between spacecraft [TraCSS-OMM], so screening is done on precise ephemerides with covariance.

---

## 11.2 The Conjunction Data Message

The CDM is defined by CCSDS 508.0-B-1 [CCSDS-CDM]. It is a key-value (or XML) message with a header, a relative-metadata section, and one data block for each of the two objects. In this book's words, the content that drives the risk assessment is:

- **Time of closest approach** and the **miss distance** at TCA, with the relative position and velocity of the secondary object with respect to the primary expressed in the primary's radial, transverse and normal (RTN) frame. The RTN frame of the CDM is the RSW frame of Chapter 9 under another name.
- **The relative speed**, which sets the encounter geometry and, at LEO speeds of several kilometres per second or more, justifies the short-encounter assumption of section 11.3.
- **A covariance for each object** at TCA, in that object's own RTN frame. The CDM carries the full 6 × 6 position-velocity covariance in lower-triangular form; for the short-encounter Pc only the 3 × 3 position block is used.
- **The collision probability** and the method used to compute it, as the screening service calculated it.
- **Orbit-determination metadata** for each object: the time span and number of observations used, the force model, the ballistic coefficient and solar-radiation-pressure coefficient, the weighted residual, and whether the object can manoeuvre.

The metadata is easy to skip and should not be. A covariance from a fit to a few observations over a short span, or from an object whose ballistic coefficient is poorly known, is less trustworthy than its numbers suggest; section 11.3.3 shows why that matters.

Table 11.1 gives the synthetic CDM used in this chapter's examples, reduced to the quantities the calculation uses.

**Table 11.1** — Synthetic CDM for EOSAT-1 (invented for teaching; no real object).

| Quantity | Value | Note |
|---|---|---|
| TCA | about 1 day after the message | |
| Encounter geometry | both objects near-circular at 513 km, crossing angle 140° | |
| Relative speed | 14.31 km/s | from the crossing angle at 7.61 km/s each |
| Miss vector at TCA | 5 m radial, 20 m horizontal (in the encounter plane); 20.6 m total | secondary relative to EOSAT-1 |
| EOSAT-1 covariance, 1σ (R, T, N) | 10 m, 200 m, 5 m | consistent with a fresh GPS orbit and a 1-day prediction (X3 requires below 1 km along-track at 24 h) |
| Secondary covariance, 1σ (R, T, N) | 20 m, 150 m, 15 m | in the secondary's own RTN frame |
| Combined hard-body radius | 1.0 m | EOSAT-1 0.6 m [EXTENSION X5] plus 0.4 m assumed for the secondary |

*[Source: `analysis/ch11_pc.py`]*

EOSAT-1's own hard-body radius is the radius of a sphere that encloses the deployed spacecraft. With the wings deployed the tip-to-tip span is 1.062 m, and the half-diagonal of the box that encloses the bus and wings is 0.564 m, which X5 rounds up to 0.6 m (`geometry.yaml`). The method of combining the two objects' radii by addition follows NASA's handbook [NASA-CA-HB]; the secondary's 0.4 m is an assumption for the example.

---

## 11.3 Probability of collision

### 11.3.1 Encounter frame and the short-encounter assumption

At 14 km/s relative speed the two objects pass through the region where they could collide in a fraction of a millisecond per metre of hard-body radius. During that time their relative motion is a straight line, their covariances do not change, and the probability of collision reduces to a two-dimensional problem. Define the **encounter frame** at TCA with one axis along the relative velocity and the other two spanning the **encounter plane** perpendicular to it. The relative position at TCA lies in the encounter plane (that is what closest approach means), and a collision happens if the true relative position, projected onto the plane, falls inside a disc of radius equal to the combined hard-body radius (HBR). Errors along the relative velocity only shift the time of closest approach.

For two near-circular orbits at the same altitude, both velocities are horizontal and so is their difference. The radial direction is therefore always in the encounter plane, and the second in-plane axis is the horizontal direction perpendicular to the relative velocity. If the crossing angle between the velocity vectors is $\varphi$ and the speeds are equal, the relative velocity is perpendicular to the sum of the two velocities, and the primary's along-track direction makes an angle with the in-plane horizontal axis whose cosine is $\cos(\varphi/2)$. Along-track errors and along-track manoeuvres are seen in the encounter plane reduced by this factor. For the synthetic CDM, $\varphi$ = 140° and $\cos 70° = 0.342$: 500 m of along-track displacement moves the miss point by only 171 m. In a head-on encounter ($\varphi \to 180°$) along-track motion disappears from the encounter plane entirely, and only radial and cross-track displacements change the risk.

### 11.3.2 The two-dimensional Pc and its evaluation

Let $\mathbf{C}_1$ and $\mathbf{C}_2$ be the two objects' 3 × 3 position covariances at TCA, rotated into a common frame. Because the two objects' errors are independent, the covariance of the relative position is their sum, $\mathbf{C} = \mathbf{C}_1 + \mathbf{C}_2$. Projecting onto the encounter plane with the 2 × 3 matrix $\mathbf{E}$ whose rows are the two in-plane unit vectors gives the 2 × 2 covariance $\mathbf{P} = \mathbf{E}\,\mathbf{C}\,\mathbf{E}^T$, and the miss vector $\mathbf{m}$ in the same plane. The probability of collision is the integral of the bivariate Gaussian over the hard-body disc:

$$P_c = \frac{1}{2\pi\sqrt{\det \mathbf{P}}} \iint_{|\boldsymbol\rho| \le R_{HB}} \exp\left[ -\frac{1}{2} (\boldsymbol\rho - \mathbf{m})^T \mathbf{P}^{-1} (\boldsymbol\rho - \mathbf{m}) \right] dA.$$

Appendix B derives it from the three-dimensional problem. When the hard-body radius is small compared with the covariance, the integrand is nearly constant over the disc and

$$P_c \approx \frac{\pi R_{HB}^2}{2\pi\sqrt{\det \mathbf{P}}} \exp\left( -\frac{1}{2} \mathbf{m}^T \mathbf{P}^{-1} \mathbf{m} \right).$$

For an isotropic covariance with standard deviation $\sigma$ per axis and miss distance $d$, the exact integral is a noncentral chi-square probability (the Rice distribution of the distance), which can be summed as a series and used as a benchmark. In the same case the small-HBR form becomes $(R_{HB}^2 / 2\sigma^2)\exp(-d^2/2\sigma^2)$, and maximising over $\sigma$ shows that the largest possible Pc for a given miss distance occurs at $\sigma = d/\sqrt{2}$ and equals $R_{HB}^2 / (e\, d^2)$.

NASA's Conjunction Assessment Risk Analysis team publishes reference implementations of these and more general Pc methods, with their theory documents and test cases, as open-source MATLAB tools [CARA-SDK]. They are the benchmark this book's scripts are meant to be checked against; running the CARA test cases is listed as a validation item in Appendix C, and was not done in this drafting pass.

**Worked example 11.1 — Pc for the synthetic CDM.**

*Inputs.* Table 11.1.

*Method.* Build the encounter frame from the two velocities; rotate the secondary's RTN covariance into EOSAT-1's RTN frame; sum, project, and integrate over the 1.0 m disc on a polar grid of 400 × 720 cells. Check with the small-HBR form and with a Monte Carlo of four million samples of the relative position. Check the integrator separately on an isotropic case ($d$ = 200 m, $\sigma$ = 150 m) against the exact series.

*Result.* The encounter-plane covariance has standard deviations of 86.8 m (horizontal) and 22.4 m (radial). The probability of collision is $2.45 \times 10^{-4}$: above the $10^{-4}$ threshold that both NASA and ESA use as the trigger for mitigation [NASA-CA-HB; ESA-AEOLUS], and above the 18 SDS emergency-reportable value.

*Sanity check.* The small-HBR form gives $2.45 \times 10^{-4}$ (agreeing to 0.03 %), and the Monte Carlo $2.46 \times 10^{-4}$ with a standard error of $0.08 \times 10^{-4}$. On the isotropic test case the polar-grid integrator and the series agree to ten significant figures ($9.1358 \times 10^{-6}$).

*[Source: `analysis/ch11_pc.py`]*

![Figure 11.1](figures/out/fig_s5_11_1_encounter.png)

**Figure 11.1** — Encounter-plane geometry of the synthetic conjunction: 1σ, 2σ and 3σ ellipses of the combined covariance, the miss vector from EOSAT-1 (the origin) to the secondary, the hard-body disc (enlarged five times), and the effect of a 120 m along-track shift of EOSAT-1, which moves the miss point by only 41 m because of the 140° crossing angle.

*[Source: `figures/scripts/fig_s5_11_1_encounter.py`, data from `analysis/ch11_pc.py`]*

Figure 11.2 maps the probability for the isotropic case over miss distance and covariance size. When the covariance is small compared with the miss distance (lower right), the risk is negligible and the data are trustworthy. When the covariance is large compared with the miss distance (upper left), the Pc is low because the probability is spread over a large area, even when the objects may in truth be very close. This is called **probability dilution**: a poor orbit makes a dangerous conjunction look safe.

![Figure 11.2](figures/out/fig_s5_11_2_pc_map.png)

**Figure 11.2** — Probability of collision against miss distance and combined covariance size (isotropic, 1σ per axis), HBR 1.0 m. The dashed line is $\sigma = d/\sqrt{2}$, where the Pc is largest for a given miss; above it lies the dilution region.

*[Source: `figures/scripts/fig_s5_11_2_pc_map.py`, exact noncentral chi-square evaluation checked against the series of `analysis/ch11_pc.py`]*

### 11.3.3 Hard-body radius and covariance realism

In the small-HBR limit Pc scales with the square of the hard-body radius. Doubling the combined radius from 1 m to 2 m multiplies the Pc by four (Problem 11.3), so an operator who uses a generous enclosing sphere for an irregular spacecraft with long wings is being conservative by a large factor. EOSAT-1's wings make its enclosing sphere's cross-section 0.6² π = 1.13 m², about five times the 0.214 m² average projected area that its tumbling geometry gives (Chapter 10, §10.5.2); NASA's handbook discusses both the conservative sphere and more realistic projected-area approaches [NASA-CA-HB].

The covariance matters more. The Pc formula takes the covariance at face value, and covariances from orbit determination are often too small, because the force model is better at fitting the past than at predicting the future and the process noise does not capture everything (Chapter 7, §7.4). Atmospheric drag is the largest unmodelled error at 513 km, and a geomagnetic storm can change the density by tens of per cent within a day (Chapter 5). An unrealistic covariance moves the Pc in a direction that depends on where the event sits in Figure 11.2.

For the synthetic CDM, scaling both covariances by a common factor (standard deviations multiplied by $s$) gives:

**Table 11.2** — Sensitivity of the synthetic CDM's Pc to covariance scale.

| Scale on σ | Pc | Decision at a $10^{-4}$ threshold |
|---|---|---|
| 0.23 (most dangerous scaling) | $1.84 \times 10^{-3}$ | manoeuvre |
| 0.5 | $8.39 \times 10^{-4}$ | manoeuvre |
| 1.0 (as received) | $2.45 \times 10^{-4}$ | manoeuvre |
| 1.5 | $1.12 \times 10^{-4}$ | manoeuvre, marginally |
| 2.0 | $6.36 \times 10^{-5}$ | monitor |

*[Source: `analysis/ch11_pc.py` (dilution scan), `analysis/ch11_problems.py`]*

This event is on the dilution side: the covariance is larger than the scale that maximises the Pc, so if the true errors were smaller than reported, the risk would be higher, up to $1.8 \times 10^{-3}$. If the covariances were inflated by a factor of two for safety, the event would fall below the threshold and the team would not manoeuvre. Inflating a covariance is conservative only on the other side of the ridge. The operator's contribution to realism is the primary's covariance: EOSAT-1's orbit determination must produce a covariance that is consistent with its actual errors (Chapter 7's NEES test is the check), and its predicted ephemeris must carry that covariance forward honestly to TCA. X3's 24-hour requirement of 1 km along-track (1σ) is a ceiling on the prediction error; the covariance that goes into a CDM must describe the actual error, whatever its size.

---

## 11.4 Designing an avoidance manoeuvre

### 11.4.1 Along-track displacement from a small burn

A small burn changes the spacecraft's position at TCA relative to where it would have been. For a near-circular orbit the Clohessy–Wiltshire (Hill) equations describe this relative motion to first order (Appendix B derives them). With $x$ radial and $y$ along-track, a tangential impulse $\Delta v$ at time zero gives, after time $t$,

$$x(t) = \frac{2 \Delta v}{n} \left( 1 - \cos nt \right),$$

$$y(t) = \frac{\Delta v}{n} \left( 4 \sin nt - 3 n t \right).$$

The along-track term has a secular part $-3\Delta v\, t$ and an oscillating part; at whole orbits the oscillation vanishes and the displacement is exactly $3\Delta v\, t$ (behind the unmanoeuvred position for a prograde burn, because the raised orbit has a longer period). The radial term oscillates between zero and $4\Delta v/n$, reaching its maximum half an orbit after the burn. The secular along-track drift follows from the semi-major-axis change of Chapter 9: $\Delta a = 2\Delta v/n$, and a semi-major-axis offset drifts the along-track position at $\tfrac{3}{2} n\, \Delta a = 3 \Delta v$.

**Worked example 11.2 — 500 m of along-track separation one orbit ahead.**

*Inputs.* EOSAT-1 period $T$ = 5669.3 s from the TLE mean motion (`orbit.yaml`); target separation 500 m at TCA; iodine thruster 0.80 mN on 12.378 kg (`prop.yaml`).

*Method.* $\Delta v = d / (3T)$ for a one-orbit lead. Checked by integrating the burned and unburned orbits numerically, first with two-body gravity and then with J₂ added (DOP853, relative tolerance $10^{-12}$).

*Result.* $\Delta v$ = 29.4 mm/s (NUMBERS H6a). Two orbits ahead it is 14.7 mm/s, three orbits ahead 9.8 mm/s. At $6.46 \times 10^{-5}$ m/s² the manoeuvre is a firing of $12.378 \times 0.0294/0.0008 = 455$ s, 7.6 minutes, which sweeps 28.9° of orbit and uses 0.03 g of iodine. The lead time is counted from the centre of the arc. The former 0.33 N thruster flew the same manoeuvre in 1.10 s at beginning of life.

*Sanity check.* The two-body integration gives 500.008 m after one orbit, agreeing with the CW result to 0.002 %. With J₂ the separation is 498.17 m, 0.37 % less, and after 15 orbits (one day) 7472.5 m against the CW 7500.0 m, the same 0.37 %. Half an orbit after the burn the integration gives a radial offset of 106.10 m against the CW $4\Delta v / n$ = 106.10 m. O1 Chapter 9 quotes 29, 15 and 10 mm/s for one, two and three orbits, which these values round to.

*[Source: `analysis/ch11_cam_sizing.py`]*

The J₂ correction is a systematic reduction of 0.37 %. It is far below the uncertainty in the conjunction itself and can be ignored in sizing; the screening of the post-burn ephemeris (section 11.4.3) uses a full force model in any case.

![Figure 11.3](figures/out/fig_s5_11_3_separation.png)

**Figure 11.3** — Displacement of EOSAT-1 at TCA from its unmanoeuvred position, against lead time, for tangential burns of 10, 29.4 and 100 mm/s (CW, solid), with the radial component dotted and numerical two-body + J₂ checks for 29.4 mm/s at one orbit and one day.

*[Source: `figures/scripts/fig_s5_11_3_separation.py`, data from `analysis/ch11_cam_sizing.py`]*

### 11.4.2 Radial and normal options, and why timing matters

O1's rule of thumb, 500 m of along-track separation, is a sound first estimate for the burn size. A miss distance says nothing by itself about risk, however, and the encounter geometry decides what a given displacement buys. A radial impulse $\Delta v_R$ gives

$$x(t) = \frac{\Delta v_R}{n} \sin nt,$$

$$y(t) = \frac{2 \Delta v_R}{n} \left( \cos nt - 1 \right),$$

a bounded oscillation with no secular drift. A normal impulse moves the spacecraft out of plane by $(\Delta v_N / n) \sin nt$. For EOSAT-1 both need attitude changes that the configuration does not support for firing arcs (Chapter 9, §9.6.1), and radial thrust is in any case inefficient: 29 mm/s radial gives at most 18 m of radial displacement (Problem 11.4). What EOSAT-1 can exploit is the radial displacement of a tangential burn, $4\Delta v/n$ at half an orbit, which is four times larger than a radial burn of the same size achieves. Near a head-on encounter, where along-track displacement hardly appears in the encounter plane, a tangential burn placed half an orbit (or one and a half orbits) before TCA works through its radial effect. ESA's Aeolus avoidance in September 2019 followed this pattern: with a predicted Pc near $10^{-3}$ against a $10^{-4}$ threshold, the spacecraft raised its orbit by about 350 m with burns half an orbit before the close approach [ESA-AEOLUS]. For EOSAT-1, 350 m of radial displacement at half an orbit needs 97.0 mm/s as an impulse. Flown by the iodine thruster that is a 25-minute arc spanning 95°, which delivers only $\sin\phi/\phi = 0.889$ of the impulse's radial effect, so the arc must grow to 114.5 mm/s and 29.5 minutes (Problem 11.7). A low-thrust spacecraft pays for radial-effect avoidance in arc length as well as in Δv.

**Worked example 11.3 — Avoidance burn for the synthetic CDM.**

*Inputs.* Table 11.1; Pc before the burn $2.45 \times 10^{-4}$; target Pc $3 \times 10^{-6}$, which is NASA's recommended reduction of at least 1.5 orders of magnitude below a $10^{-4}$ threshold [NASA-CA-HB]; tangential burns of either sign at lead times from half an orbit to one day.

*Method.* For each lead time, apply the CW displacement of EOSAT-1 at TCA, project the change of relative position onto the encounter plane, recompute Pc with the covariance unchanged, and find by bisection the smallest Δv (of the better sign) that reaches the target.

*Result.* Table 11.3.

**Table 11.3** — Smallest tangential burn that brings the synthetic CDM's Pc to $3 \times 10^{-6}$, and the Pc a 29.4 mm/s burn achieves.

| Lead time (orbits) | Burn for $3 \times 10^{-6}$ (mm/s) | Sign | Pc after a 29.4 mm/s burn |
|---|---|---|---|
| 0.5 | 17.0 | retrograde | $8.5 \times 10^{-10}$ |
| 1 | 41.0 | prograde | $2.2 \times 10^{-5}$ |
| 2 | 20.5 | prograde | $4.2 \times 10^{-8}$ |
| 3 | 13.7 | prograde | $1.6 \times 10^{-12}$ |
| 6 | 6.8 | prograde | negligible |
| 15 (one day) | 2.7 | prograde | negligible |

*[Source: `analysis/ch11_pc.py`]*

*Sanity check.* Beyond one orbit the required burn falls in inverse proportion to the lead time (41.0, 20.5, 13.7, 6.8, 2.7 mm/s at 1, 2, 3, 6 and 15 orbits), as the secular term $3\Delta v\,t$ predicts. The half-orbit value is smaller than the one-orbit value because at half an orbit the burn's radial displacement acts along the covariance's narrow (22 m) axis, while at whole orbits only the along-track displacement acts, reduced by $\cos 70°$ and along the wide (87 m) axis.

The example shows what the 500 m rule hides. The rule's 29.4 mm/s one orbit ahead reduces this event's Pc by a factor of 11, about one order of magnitude, short of the 1.5 orders recommended; 41.0 mm/s is needed at that lead time, a 10.6-minute arc of 40°. A manoeuvre half an orbit ahead, retrograde, needs only 17.0 mm/s, because it moves EOSAT-1 down and away from a secondary that passes 5 m above it; it is a 4.4-minute arc of 17°, whose radial effect is 0.996 of an impulse's. A retrograde arc needs the 180° yaw of Chapter 9 before it, so the cheaper manoeuvre is also the slower one to prepare. Figure 11.4 maps the whole trade: lead time buys Δv, and the radial minima at half-orbit intervals are where a tangential burn's radial component does the work.

![Figure 11.4](figures/out/fig_s5_11_4_cam_trade.png)

**Figure 11.4** — Pc of the synthetic conjunction after a tangential burn of the better sign, against burn size and lead time. The black contour is the $10^{-4}$ threshold, the orange contour the $3 \times 10^{-6}$ target; the dashed line is the 29.4 mm/s burn of Worked example 11.2.

*[Source: `figures/scripts/fig_s5_11_4_cam_trade.py`, data from `analysis/ch11_pc.py`]*

The covariance is held fixed in this analysis. In reality a manoeuvre adds its own execution error to EOSAT-1's covariance (Chapter 9, §9.5): for a 41 mm/s arc calibrated to 0.39 % the magnitude error is 0.16 mm/s, which after one orbit adds 2.7 m of along-track uncertainty, negligible against the 200 m prediction error. An uncalibrated 5 % error would add 35 m, still small. Calibration matters more for the restoring manoeuvre that returns EOSAT-1 to its station after the event; the CAM line of the budget (0.6 m/s for six events, Chapter 10) allows 100 mm/s per event for the avoidance manoeuvre and its return, and 100 mm/s in one arc is 25.8 minutes of firing.

### 11.4.3 Screening the manoeuvre and the new orbit

A manoeuvre that removes one conjunction can create another. NASA's handbook recommends that a planned mitigation manoeuvre be screened against the catalogue before it is executed, and that operators share predicted ephemerides, including planned manoeuvres, with the screening service [NASA-CA-HB]. The 18 SDS handbook describes how operators submit manoeuvre ephemerides for screening [18SDS-SFS]. The burn changes the orbit by more than people expect: after the 41.0 mm/s burn of Table 11.3, EOSAT-1 is 10.4 km along-track from its old ephemeris one day later (Problem 11.8), so every prediction made from the old ephemeris (pass times at the stations, the screening service's own predictions, the imaging plan) is wrong by more than a kilometre within hours. The post-burn sequence is therefore: execute; determine the new orbit from GPS (Chapter 7, §7.7.3); generate a new predicted ephemeris with covariance (Chapter 8, §8.5, writes it as a CCSDS OEM); deliver it to the screening service; and update the station predictions.

---

## 11.5 Thresholds and decisions

The threshold is a policy set by the operator's management; the engineer computes the Pc against it. Public practice gives a reference. NASA's handbook recommends pursuing mitigation when Pc exceeds $10^{-4}$, notes that some operators choose a more conservative threshold, and recommends that the mitigation reduce Pc by at least 1.5 orders of magnitude [NASA-CA-HB]. ESA used $10^{-4}$ in the Aeolus case [ESA-AEOLUS]. The 18 SDS uses $10^{-4}$, together with TCA within three days and miss distance within 1 km, as its emergency-reportable criterion for LEO [18SDS-SFS].

What the engineering adds is the **commitment point**: the latest time at which a decision to manoeuvre can still be turned into an effective burn. Before it, the team can wait for better data (each new CDM from a fresh orbit determination usually shrinks the covariance and moves the Pc decisively up or down); after it, the choice is gone. The process the operations team follows, with its triage, decision authority and coordination with the other operator, is O1's Chapter 9; the hand-off from this chapter to that one is the commitment point and the burn options at each lead time.

**Worked example 11.4 — EOSAT-1's commitment point.**

*Inputs.* From the configuration and O1's NUMBER_LOG: longest gap between contacts with the five stations 79.3 min, median 33 min; mean pass 7.5 min; `orbit_manoeuvre` activity lead time to arming 1080 s, with the reservoir wait able to add up to its 600 s timeout in the worst case, then 60 s of ignition; firing times from Worked example 11.2 and Table 11.3; the arc must be in daylight (longest eclipse 35.2 min) and the activity in contact (`requires_contact: true`); period 94.49 min. Screening of the planned manoeuvre by the service: one hour [ASSUMPTION: turnaround to be agreed with the service].

*Method.* Add the chain from a go decision to the centre of the arc: wait for a pass, upload and verify during it, run the activity through warm-up and ignition, fire for half the arc, and wait if needed for a window that is both sunlit and in contact (the two waits overlap, so the worst case is the longer, 79.3 min). Add the screening turnaround and the lead time from the arc centre to TCA (half an orbit for the radial-effect manoeuvre, one orbit for the along-track manoeuvre).

*Result.* For the 41.0 mm/s arc one orbit ahead the worst-case chain takes 200.4 min (79.3 + 7.5 + 34.3 + 79.3), 260.4 min with screening, so the decision must be taken 5.9 h before TCA; for the 17.0 mm/s retrograde arc half an orbit ahead it is 5.1 h. In the typical case (33 min to the next pass, no wait for the window, nominal warm-up) the commitment points are 3.6 h and 2.8 h before TCA. For a manoeuvre that spends the whole 100 mm/s budgeted per event in one 25.8-minute arc, the worst case is 6.0 h.

*Sanity check.* The former monopropellant chain, with a 1230 s lead to the burn, a catalyst-bed wait of up to 600 s and a burn of about a second, gave 196.6 min in the worst case and 5.85 h for the one-orbit burn. The iodine chain is longer by half the firing time plus the ignition less the shorter lead: 0.7 min for the 17 mm/s arc, 3.8 min for the 41 mm/s arc and 11.4 min for the 100 mm/s arc. O1's manoeuvre-planning card states that a lead time of less than one orbit makes an avoidance manoeuvre ineffective for EOSAT-1; the chain above shows that even a one-orbit lead requires the decision several hours ahead, so the card's one-orbit rule bounds the time from manoeuvre to TCA, and the decision has to come hours earlier. Table 11.3 adds a second point: for the synthetic geometry a retrograde arc half an orbit ahead is the cheapest effective option, which the card's one-orbit minimum would exclude. This is recorded as finding S5-DR-09 for O1: the minimum lead time should be stated as half an orbit for manoeuvres designed on their radial effect, with the 180° yaw included in the preparation time.

*[Source: `analysis/ch11_commitment_point.py`, `analysis/ch11_cam_sizing.py`; `planning/activity_types.yaml`; O1 `NUMBER_LOG.md`]*

The ground segment drives the worst case: two waits for contact account for 159 of the 200 minutes, and the manoeuvre activity itself, warm-up and half the arc included, for 34. A manoeuvre uploaded as a time-tagged command and flown out of contact would remove the second wait, at the cost of the execution card's practice of watching the firing live; with arcs of 4 to 26 minutes and passes of 7.5 minutes, the card can watch only the start of an arc in any case. With a one-day lead the manoeuvre is a few millimetres per second (Table 11.3), a few minutes of firing, and the commitment point is set by when the team trusts the CDM enough to act, which in practice means reading conjunction messages every day, weekends included (O1 Chapter 9).

The design note of the propulsion change estimates that the commitment point moves about one orbit earlier than for the former few-second burn [EOSAT1-IODINE], against the 1 to 11 minutes of this chain. The two estimates rest on different scheduling rules. This chain lets the arc start in any window that is sunlit and in contact within the worst-case 79.3 min wait; a planner that also demands that the whole arc, from arming to cut-off, falls inside one sunlit window after the upload pass can be pushed to the next orbit when the go decision comes late in the sunlit arc, which is the note's case. Until the operations plan fixes the rule, O1's card should use the note's conservative figure.

**Design-review finding S5-DR-19. The collision-avoidance commitment point for low-thrust arcs is not settled.**

*Observation.* The design note estimates that the commitment point moves about one orbit earlier than for the former few-second burn; the chain of Worked example 11.4 moves it by 0.7 to 11.4 minutes.

*Analysis.* The difference is the scheduling rule. A planner that may start the arc in any window that is sunlit and in contact gives this chapter's figures; one that demands that arming, ignition and the whole arc fall inside the first sunlit window after the upload pass is pushed to the next orbit whenever the go decision comes late in the sunlit arc, because the arc and its 13-minute warm-up need up to 40 of the 59 sunlit minutes.

*Consequence.* O1's NOM-004 and the L1 text on collision-avoidance capability quote a lead time that depends on a rule nobody has fixed.

*Options.* (a) Adopt the conservative rule and state the commitment point as one orbit earlier than the chain gives, about 7.5 h before TCA in the worst case. (b) Simulate the chain pass by pass over a year of the simulator's contact and eclipse windows and quote the distribution. (c) Allow the reservoir warm-up to start before the upload is verified, which removes part of the chain. *Owner:* O1, with S5 and L1.

### 11.5.1 What the licence asks of conjunction assessment

A Canadian spectrum licence now carries conjunction assessment as application content and as conditions. ISED's decision of April 2026 [ISED-SMSE-009-26] bears on the work in this chapter at the points listed here, in the paraphrase of L1, *Space Law, Licensing and Export Control* (Chapter 12, Table 12.2); the notice at the front of the book applies, and the decision text is the authority.

- **An orbital environment assessment (D1).** The applicant assesses the planned and operating satellites within 30 km of the proposed orbit: collision risk, coordination and mitigation. A rideshare applicant assesses the expected orbit and updates the assessment if the final orbit differs.
- **A collision probability for each satellite (D6, D7).** Over the operational life it stays below 0.001 for objects larger than 10 cm and below 0.01 for smaller debris, with the assumptions, methods and tools documented; NASA's Debris Assessment Software is among the tools ISED accepts (D2). This is a probability accumulated over the mission from the debris flux, a different quantity from the Pc of a single conjunction in section 11.3, and O3, *Space Situational Awareness Analysis*, treats its computation.
- **Procedures and thresholds (D8).** The application describes conjunction assessment and avoidance through the operational life and the de-orbit, with the action thresholds; a satellite with limited manoeuvrability describes what it does instead. The threshold, the commitment point of Worked example 11.4 and the burn options of Table 11.3 are that description for EOSAT-1, and finding S5-DR-19 has to be closed before it can be written.
- **A service and a contact (D4, D5).** The licensee registers with a space situational awareness service and keeps using it, keeps its ephemerides and contacts current, responds to alerts and names a contact reachable at all hours. Chapter 8's orbit products are what the service receives.

The assessment, the probability and the procedures are application requirements, in force for new applications since the decision was published; the service and the contact are a condition of licence, binding on satellites launched from 2028 (D18, D19). L1 Chapter 12 holds the compliance case and L2, *Space Sustainability*, the wider practice.

---

## 11.6 EOSAT-1's avoidance capability

Table 11.4 summarises what EOSAT-1 can do against a conjunction, and what it must provide to the screening service.

**Table 11.4** — EOSAT-1's collision-avoidance capability and obligations.

| Item | Value | Source |
|---|---|---|
| Typical avoidance manoeuvre | 10–41 mm/s at 1–3 orbits lead; 17 mm/s retrograde at half an orbit for the synthetic CDM | Worked examples 11.2, 11.3 |
| Firing time | 4.4 min (17 mm/s) to 10.6 min (41 mm/s); 25.8 min for the 100 mm/s budgeted per event | `analysis/ch11_cam_sizing.py` |
| Warm-up and ignition before the arc | about 13 min of reservoir warm-up (800 s in the simulator) and 60 s of ignition | Chapter 9, §9.6.2 |
| Resolution | cut-off to one 1 s sub-step, 0.065 mm/s | Chapter 9, Table 9.4 |
| Budget | 0.6 m/s for 6 events, 100 mm/s per event | `prop.yaml` |
| Iodine per 29.4 mm/s manoeuvre | 0.03 g for thrust, plus about 0.2 g of start-up and cool-down loss | `analysis/ch11_cam_sizing.py`; Chapter 10 |
| Decision lead before TCA | 2.8–6.0 h (typical to worst, including 1 h screening); see S5-DR-19 | Worked example 11.4 |
| Hard-body radius | 0.6 m | [EXTENSION X5] |
| Ephemeris to share | predicted OEM with covariance, at least daily and after every burn, including planned burns | [NASA-CA-HB], [18SDS-SFS], Chapter 8 |
| Covariance requirement | realistic (consistency-tested), with 24 h along-track prediction below 1 km (1σ) | [EXTENSION X3], Chapter 7 |

*[Source: as listed]*

Propellant is not the constraint: 0.6 m/s is 0.9 % of the budget, and a single manoeuvre uses a fraction of a gram. The constraints are time, attitude, daylight and ground contact. The arm interlocks of Chapter 9 apply to an avoidance arc as to any other, so a conjunction during an eclipse-heavy part of the orbit, at low battery charge, with a cold reservoir or in safe mode cannot be answered at short notice, and a 26-minute arc must fit inside the 59-minute sunlit part of the orbit. A spacecraft in safe mode is, for collision avoidance, a non-manoeuvrable spacecraft.

For a spacecraft that cannot manoeuvre at all, such as most CubeSats without propulsion, the obligations are different. It cannot reduce its own risk, so it must make the other operator's decision as good as possible: share an accurate ephemeris with a realistic covariance, keep its contact details current with the screening service, answer quickly when an active operator asks, and accept that the manoeuvrable party will usually act. NASA's handbook sets out these expectations [NASA-CA-HB], and Problem 11.9 asks you to write them as an operations rule. Differential drag (Chapter 10) gives some CubeSats a slow, weak form of avoidance by changing attitude, useful only with days of warning.

---

## Verification note

The Pc computation is verified by three independent routes for the synthetic CDM (polar-grid quadrature, small-HBR closed form, Monte Carlo) and by agreement with the exact series for an isotropic case. The CW sizing is verified by numerical integration with two-body and J₂ gravity. A further validation, planned for Appendix C, is to run the CARA test cases [CARA-SDK] through the same Pc code; O3's Orrery Pc implementation, which TOOLS.md proposes to reuse, is not on disk in this checkout and was not used. The commitment-point chain is verified by inspection of the configuration values it uses and, operationally, by rehearsal: the simulator can run a scripted conjunction scenario (CAM is a scenario input in `prop.yaml`, with no real screening), and timing a team through the chain from CDM to burn is the test of Worked example 11.4. In flight, every avoidance burn is followed by orbit determination and a new screening, which verifies both the burn and the absence of new conjunctions.

## Summary

A CDM gives the time of closest approach, the miss vector and the two objects' covariances; the short-encounter Pc is the integral of the combined covariance, projected on the plane perpendicular to the relative velocity, over a disc of the combined hard-body radius. For EOSAT-1's synthetic CDM it is $2.45 \times 10^{-4}$, above the common $10^{-4}$ threshold, and three methods agree. Pc scales with the square of the hard-body radius and depends on the covariance in a way that can mislead: in the dilution region, a poorer orbit gives a lower Pc, so covariance realism is the operator's first duty. A tangential burn displaces the spacecraft along track by $3\Delta v\,t$ at whole orbits and radially by up to $4\Delta v/n$ at half orbits; 29.4 mm/s gives 500 m one orbit ahead, checked to 0.002 % by integration. The encounter geometry decides what that displacement buys: for a 140° crossing only 34 % of along-track motion appears in the encounter plane, and the synthetic event needs 41.0 mm/s one orbit ahead or 17.0 mm/s retrograde half an orbit ahead to reach $3 \times 10^{-6}$. EOSAT-1's iodine thruster flies these manoeuvres as arcs of 4 to 11 minutes, and 100 mm/s, the budget per event, as a 26-minute arc. Propellant is plentiful and time is short: with worst-case contact gaps, reservoir warm-up, half the arc, daylight and an hour for screening, EOSAT-1 must commit 5.9 hours before TCA for a one-orbit manoeuvre, and earlier if the planner demands that the whole arc fit one sunlit window (finding S5-DR-19).

## Problems

**11.1** *Reading a CDM.* A CDM gives the secondary's position relative to EOSAT-1 at TCA as 30 m radial, −150 m transverse and 80 m normal. Compute the miss distance. Which of the components would you expect to appear in the encounter plane for a near head-on encounter?

**11.2** *2D Pc by hand.* For an isotropic combined covariance of 50 m (1σ per axis), a miss distance of 100 m and a combined hard-body radius of 1.0 m, compute Pc with the small-HBR formula. How close is it to the exact value?

**11.3** *Hard-body radius.* Repeat Problem 11.2 with a combined radius of 2.0 m. By what factor does Pc change, and why?

**11.4** *Along-track versus radial.* A 20 mm/s burn is available one orbit before TCA. Compute the along-track displacement at TCA for a tangential burn and the largest radial displacement for a radial burn of the same size.

**11.5** *Lead-time minimum.* Using Worked example 11.4, state the latest decision time before TCA for a one-orbit along-track burn in the worst case, and identify the two largest contributions.

**11.6** *Pc dilution.* For a miss distance of 200 m and HBR 1.0 m with an isotropic covariance, find the covariance size that maximises Pc and the maximum Pc. What does a reported Pc of $10^{-7}$ with a 2 km covariance tell you?

**11.7** *The Aeolus case.* Compute the tangential impulse EOSAT-1 would need to be displaced 350 m radially half an orbit after the manoeuvre. Then compute the firing time of that Δv at 0.80 mN, the arc it spans, the fraction $\sin\phi/\phi$ of the radial effect it keeps, and the Δv and firing time of an arc that does deliver 350 m.

**11.8** *Screening the post-burn orbit.* After the 41.0 mm/s burn of Table 11.3, how far along track is EOSAT-1 from its pre-burn ephemeris one day (15 orbits) later? What must the team do with that information?

**11.9** *A non-manoeuvrable CubeSat.* Write, as three to five operations rules, what a 3U CubeSat without propulsion must do to meet its collision-avoidance obligations when it receives a CDM with Pc $5 \times 10^{-4}$ against an active, manoeuvrable spacecraft.

## Answers

**11.1** 172.6 m. Radial and normal (cross-track) components; the transverse component lies almost along the relative velocity.

**11.2** $2.707 \times 10^{-5}$; the exact value is $2.707 \times 10^{-5}$ (0.01 % higher).

**11.3** $1.083 \times 10^{-4}$ (exact $1.083 \times 10^{-4}$); four times, because the integrand is nearly constant over the disc and the disc area scales with $R_{HB}^2$.

**11.4** 340.2 m along-track; 18.0 m radial at most.

**11.5** 5.91 h before TCA for the 41.0 mm/s arc; the two waits for contact (79.3 min each).

**11.6** $\sigma$ = 141.4 m; Pc$_{max}$ = $9.20 \times 10^{-6}$. With a 2 km covariance the event is deep in the dilution region: the low Pc reflects poor knowledge, and better tracking may raise it.

**11.7** 97.0 mm/s as an impulse; 1500 s of firing, an arc of 95.3°, $\sin\phi/\phi$ = 0.889; the arc that delivers 350 m needs 114.5 mm/s and 1772 s (29.5 min). The former 0.33 N thruster needed 3.6 s.

**11.8** 10.4 km. Generate and share a new ephemeris with covariance, have it screened, and update station and imaging predictions.

**11.9** Qualitative: share an accurate ephemeris with realistic covariance; keep contact details current with the screening service; respond promptly to the other operator; do not change attitude or operations in a way that changes the predicted trajectory without telling them; record the event.

*[Source: `analysis/ch11_problems.py`]*

## References

- [EOSAT1-IODINE] *EOSAT-1 propulsion baseline: iodine gridded-ion thruster*, design note, `docs/compliance/EOSAT1_IODINE_BASELINE.md`, 4 December 2026.
- [18SDS-SFS] 18th and 19th Space Defense Squadrons, *Spaceflight Safety Handbook for Satellite Operators*, Version 1.7, April 2023.
- [CARA-SDK] NASA CARA team, *CARA Analysis Tools*, repository nasa/CARA_Analysis_Tools.
- [CCSDS-CDM] CCSDS, *Conjunction Data Message*, CCSDS 508.0-B-1, June 2013, with Technical Corrigendum 2, October 2021.
- [ESA-AEOLUS] ESA, "ESA spacecraft dodges large constellation", 3 September 2019.
- [ESA-SER-2025] ESA Space Debris Office, *ESA Space Environment Report 2025*, 1 April 2025.
- [ISED-SMSE-009-26] ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation*, SMSE-009-26, April 2026.
- [NASA-CA-HB] Krage, F. J., *NASA Spacecraft Conjunction Assessment and Collision Avoidance Best Practices Handbook*, Volume 1, NASA/SP-20205011318/REV2-VOL1, August 2026.
- [TraCSS-OMM] NOAA Office of Space Commerce, *Specifications on Orbit Mean-Elements Message Data Format for TraCSS*, TraCSS-Spec-004, Release 1.2, 8 October 2025.
- L1, *Space Law, Licensing and Export Control*, Chapter 12 (Table 12.2).
- EOSAT-1 configuration: `sim/configs/eosat1/orbit.yaml`, `subsystems/prop.yaml`, `geometry.yaml`, `planning/activity_types.yaml`; O1 `NUMBER_LOG.md`.
