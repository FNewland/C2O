# Chapter 6 — Design for Disposal

A spacecraft in low Earth orbit leaves it in one of four ways: the atmosphere brings it down unaided, its own propulsion lowers it, a device it carries increases its drag, or another spacecraft removes it. The first costs nothing and is the slowest. The other three cost mass, volume, power, reliability analysis and operations time, and they have to be paid for at the design stage, years before the disposal happens.

This chapter sizes those options for a real design. It derives the velocity change needed to lower a perigee, solves the inverse problem of finding the perigee that gives a target lifetime, sizes a drag sail, and builds the reliability argument that a regulator now asks for: the probability that the disposal will actually happen. EOSAT-1 runs through all of it. Its propulsive disposal of 34.32 m/s takes just over half of its velocity-change capability, and the chapter shows why that share, the 38 m/s reserve behind it and the reliability of the chain that delivers it shape the whole mission and not only its last week.

Chapter 3 supplies the lifetime physics and Chapter 5 the compliance method. O1, *Spacecraft Mission Operations*, Chapter 19, flies the disposal; this chapter explains the design behind the card.

## Learning objectives

After this chapter you should be able to:

1. Size a propulsive disposal (perigee lowering or direct re-entry) and derive the velocity change and propellant for a target lifetime.
2. Size a passive disposal device (drag sail, tether) and compare it with propulsion in a trade study.
3. Allocate and verify the probability of successful disposal, including reserves and the failure modes that remove the capability.
4. Explain how the disposal reserve shapes the mission's velocity-change budget and operations.
5. Specify design-for-removal features and judge when they are justified for a small mission.

---

## 6.1 Disposal options

### 6.1.1 Natural decay

Natural decay is the baseline against which every other option is judged. It needs no hardware and cannot fail, which is why the requirements accept it when it is fast enough: ESA's order of preference for clearing the LEO protected region lists immediate re-entry first and natural decay meeting the lifetime limit second [ESSBSTU007, 5.4.2.1]. Whether it is fast enough depends on the altitude, the ballistic coefficient and the solar cycle (Chapter 3). For EOSAT-1 at 513 km with B = 77.9 kg/m² it is not: 4.95 years at mean activity, 14.15 years at solar minimum, and a full-cycle median of 4.83 years that passes or fails depending on the density model (Chapter 5, Worked Example 5.2).

Most small satellites launched in recent years sit in orbits from which natural decay meets a 25-year rule; ESA's environment report finds that 86–99 % of payloads under 1 000 kg launched since 2020 were placed in such orbits [ESASER2026]. The move from 25 to five years in ESA's requirements, in the FCC rule and in ISED's 2026 decision changes that picture [ESSBSTU007; FCC2274; ISEDSMSE00926]. An orbit that was comfortably compliant under a 25-year rule may need a disposal device under a five-year one. Chapter 3's lifetime map shows the boundary: with EOSAT-1's ballistic coefficient, five years at solar minimum is reached from about 453 km, and 25 years from about 548 km.

### 6.1.2 Propulsive perigee lowering and direct re-entry

A spacecraft with a thruster can lower its perigee until drag finishes the job within the limit, or it can lower it far enough to re-enter within an orbit or two. The two differ by more than degree.

- **Perigee lowering** leaves the re-entry uncontrolled: where and when the spacecraft comes down is set by the atmosphere, months or years later. The velocity change is modest, and the remaining lifetime has to be computed with the same uncertainty as natural decay.
- **Direct re-entry** places the perigee low enough, typically below about 50 km, that the spacecraft enters on the next pass. If the burn is timed, the impact footprint can be placed over an empty ocean, which is a controlled re-entry in ESA's sense: surviving debris confined to a designated area no longer than one revolution's ground track [ESSBSTU007, 3.2.9]. It needs a much larger velocity change, delivered quickly, which needs thrust that small spacecraft do not have.

For EOSAT-1 the gap is decisive. Lowering the perigee from 513 km to 390 km costs 34.32 m/s; lowering it to 50 km would cost 133.4 m/s, twice the spacecraft's whole capability of 66.9 m/s. And the 0.14 to 0.33 N thruster would need many orbits of burns to deliver it, which removes any control over where the re-entry happens. EOSAT-1 can lower its orbit; it cannot target its re-entry.

### 6.1.3 Drag augmentation and electrodynamic tethers

A drag device increases the area-to-mass ratio after the mission, so the atmosphere removes the spacecraft faster. Three families have flown on small spacecraft [SSTSOA2026]:

- **Drag sails**: thin membranes deployed on booms. NASA's state-of-the-art survey lists devices of about 0.25 kg giving about 1 m² and about 0.29 kg giving about 2.2 m², sized for CubeSats.
- **Inflatable or rigid drag structures** that add area without a membrane.
- **Electrodynamic tethers**: a conducting tape whose current, driven by the motion through the geomagnetic field, produces a drag force; the survey lists a tape device of 0.083 kg.

A drag device needs no propellant and no working attitude control at the end of life, and it can be triggered by a timer that survives the loss of the spacecraft's main computer. Its weaknesses are a single deployment event that must work after years in orbit, a larger cross-section during the decay (other spacecraft must avoid it), and less control: once deployed it cannot be stowed again for a collision avoidance manoeuvre.

### 6.1.4 Removal by a servicer

The fourth option is removal by another spacecraft. No small satellite relies on it today, but ESA's Clean Space programme publishes an interface requirements document for design-for-removal features: markers for relative navigation, a mechanical capture interface, and attitude and passive detumbling requirements that make a dead spacecraft easier to approach [ESAD4R2026]. The document targets large LEO and GEO missions, where a failed disposal would leave several tonnes in orbit for decades. Section 6.5 asks when such features make sense for a spacecraft the size of EOSAT-1.

---

## 6.2 Sizing a propulsive disposal

### 6.2.1 Velocity change for a target perigee

Start from a circular orbit of radius $r_1$ and apply a retrograde impulse $\Delta v$. The burn point becomes the apogee of an ellipse whose perigee radius $r_p$ follows from the vis-viva equation. The speed at the apogee of an ellipse with apogee $r_1$ and perigee $r_p$ is

$$v_a = \sqrt{\mu\left(\frac{2}{r_1} - \frac{2}{r_1 + r_p}\right)}$$

so the velocity change is the difference between the circular speed and that apogee speed:

$$\Delta v = \sqrt{\frac{\mu}{r_1}} - \sqrt{\mu\left(\frac{2}{r_1} - \frac{2}{r_1 + r_p}\right)}$$

This is the formula in prop.yaml. For small changes it has a useful linear form. Write $r_p = r_1 - \delta$ with $\delta \ll r_1$; expanding the square root to first order in $\delta/r_1$ gives

$$\Delta v \approx \frac{v_c\,\delta}{4 r_1}$$

where $v_c = \sqrt{\mu/r_1}$. The perigee drops by about $4 r_1 / v_c$ for each m/s of retrograde velocity change. For EOSAT-1 that is 3.62 km per m/s at 513 km. The same factor appears in O1's disposal card as "about 3.6 km per m/s", which is what the operations team uses to re-plan after a partial burn.

**Worked Example 6.1 — EOSAT-1's disposal Δv.**

*Inputs.* Altitude 513 km (orbit.yaml), perigee 390 km (prop.yaml and NOM-014), altitudes above the WGS-84 equatorial radius 6 378.137 km as prop.yaml's formula does, μ = 398 600.4418 km³/s² (prop.yaml).

*Method.* The exact formula above.

*Result.* $v_c$ = 7 605.4 m/s; Δv = **34.32 m/s**.

*Checks.* The linear approximation gives 33.94 m/s, 1.1 % low, as a first-order expansion that neglects the curvature of the square root should be. The average sensitivity over the whole change, 123 km / 34.32 m/s = 3.58 km per m/s, is slightly below the local value at 513 km (3.62), because the sensitivity falls as the orbit becomes more eccentric. The result matches prop.yaml's 34.3 m/s and NUMBERS.md H2.

*[Source: analysis/ch06_disposal_trade.py, WE 6.1; prop.yaml]*

### 6.2.2 Target perigee for a target lifetime

The design question usually runs the other way: given a lifetime limit, what perigee, and hence what Δv, is needed? There is no closed form, because the lifetime of an eccentric orbit depends on how drag at perigee first circularises the orbit and then brings it down (Chapter 3 §3.1.3). The practical method is to compute the lifetime on a grid of perigees, then bisect.

Figure 6.1 shows both halves of the problem for EOSAT-1: the velocity change grows linearly as the perigee drops, while the residual lifetime falls almost exponentially, with roughly the atmospheric scale height as its e-folding length.

![Figure 6.1](figures/out/fig_l2_6_1_dv_perigee.png)

**Figure 6.1** — EOSAT-1's disposal velocity change (left) and residual lifetime (right) against the target perigee, apogee 513 km, B = 77.9 kg/m², CIRA-72 exponential atmosphere at mean activity and at the solar-minimum scaling.

**Worked Example 6.2 — residual lifetime and the inverse problem.**

*Inputs.* As WE 6.1; B = 77.9 kg/m²; CIRA-72 exponential table at mean activity and ×0.35 for solar minimum (prop.yaml); orbit-averaged Gauss equations for $a$ and $e$, integrated to a perigee of 120 km (the integrator of NUMBERS.md H1–H3).

*Method.* Lifetime on a 10 km grid of perigees from 200 to 513 km; Brent bisection for the perigee at which the solar-minimum lifetime is five years.

*Result.* From the 513 × 390 km orbit the residual lifetime is **1.46 years** at mean activity and **4.17 years** at solar minimum, a 16.6 % margin to five years in the solar-minimum case. Five years at solar minimum is reached with a perigee of **405.8 km**, for **29.87 m/s**.

*Checks.* The eccentric lifetime must lie between that of a circular orbit at the perigee altitude, which is shorter (0.54 years at 390 km, mean activity), and that of a circular orbit at the mean altitude of 451.5 km, which is longer (1.71 years); 1.46 years lies between, nearer the upper bound, as expected (NUMBERS.md H3). Scaling the density by 0.35 scales the lifetime by 1/0.35: 4.17/1.46 = 2.86. The configuration quotes 405 km and 30.1 m/s for the five-year perigee; at 405 km the formula gives 30.1 m/s, so the two agree once the perigee is rounded.

*[Source: analysis/ch06_disposal_trade.py, WE 6.2]*

Why did EOSAT-1's designers choose 390 km and not 405.8 km? Because the solar-minimum scaling is one model among several, and Chapter 5 showed that the spread between models is larger than a few kilometres of perigee. The 15.8 km of extra lowering costs 4.45 m/s and buys a 16.6 % margin on the configuration's own model. Whether that margin is enough is the question Chapter 5's design-review finding L2-DR-02 raises: on the dated forecast for EOSAT-1's actual end of mission, near the coming solar minimum, the disposal orbit's median is 4.6 years and its 90th percentile above five.

### 6.2.3 Burn splitting and operational constraints

A 34.32 m/s burn with a 0.14 to 0.33 N thruster takes a long time. The thrust of EOSAT-1's blowdown system falls with tank pressure, from 0.33 N at 22 bar to about 0.14 N at the 9.33 bar end state. At the start of disposal the spacecraft weighs 12.255 kg (12.40 kg wet less the 0.145 kg used in the active phase, prop.yaml). The whole disposal as one burn would take over half an hour at end-of-life thrust, during which the velocity vector turns through more than a full radian. Three constraints set the split.

- **Burn duration.** The flight software caps a single commanded Δv at 20 m/s, and the default burn watchdog is 300 s. NOM-014 raises the watchdog to 600 s and splits the disposal into six burns of 5.72 m/s. Each lasts 319 s at 0.22 N, 467 s at 0.15 N and 501 s at the end-of-life 0.14 N, inside the 600 s watchdog in every case.
- **Arc loss.** The burn is flown from an inertial attitude held at the mid-point direction. During a burn of duration $t_b$ the velocity vector turns through $2\pi t_b/T$, where $T$ = 94.9 min is the orbital period. If the attitude is held fixed, the useful component of the thrust averages $\sin x / x$ with $x = \pi t_b / T$. A 480 s burn sweeps 30.4° of arc and loses 1.17 % of its Δv; a 319 s burn sweeps 20.2° and loses 0.52 %. The 10 % dispersion reserve covers this comfortably, which is why NOM-014 notes "about 1 %".
- **Interlocks.** Each burn needs daylight (the arm interlock refuses eclipse burns), an attitude error below 2°, a catalyst bed above 180 °C and a battery state of charge above 45 % (prop.yaml interlocks). Six burns on consecutive orbits fit these constraints; one long burn would not.

All six burns are flown at the same point of the orbit. Each retrograde impulse lowers the opposite side of the orbit and leaves the burn point as the apogee, so the next burn at the same point lowers the same perigee again. Figure 6.2 shows the perigee after each burn, computed from vis-viva with the apogee held at 513 km.

![Figure 6.2](figures/out/fig_l2_6_2_burns.png)

**Figure 6.2** — EOSAT-1's perigee after each of the six NOM-014 disposal burns of 5.72 m/s and after the depletion burn of NOM-014 Step 8 (Chapter 7), apogee held at 513 km.

The computed sequence is 513, 492.3, 471.7, 451.2, 430.7, 410.3 and 390.0 km; NOM-014 Step 1 lists 513, 492, 471, 451, 431, 410 and 390 km, which agrees to rounding. The burns are additive: six impulses of 5.72 m/s at the apogee give the same 390.0 km as one impulse of 34.32 m/s.

*[Source: analysis/ch06_disposal_trade.py (burns); prop.yaml; procedures/nominal/eol_disposal.md]*

### 6.2.4 Worked Example 6.3: the disposal's share of the budget

*Inputs.* Dry mass 12.0 kg, propellant 0.400 kg, specific impulse 220 s at beginning of life and 196 s at end of life (prop.yaml); disposal 34.32 m/s; required budget 64.1 m/s (prop.yaml Δv budget); active-phase propellant 0.145 kg.

*Method.* Rocket equation at mean specific impulse for the capability; disposal propellant from the mass at the start of disposal at 205 s and 196 s, which bracket the specific impulse over the disposal burns.

*Result.*

- Capability: $\Delta v = \bar I_{sp} g_0 \ln(m_\mathrm{wet}/m_\mathrm{dry})$ = 208 × 9.80665 × ln(12.40/12.0) = **66.9 m/s**.
- Disposal share: 34.32/66.9 = **51.3 %** of capability; 34.32/64.1 = **53.5 %** of the required budget.
- Disposal propellant: **0.207–0.217 kg**, bracketing prop.yaml's blowdown-integrated 0.211 kg.
- Reserve: 1.1 × 34.32 = **37.8 m/s**, rounded up to the 38 m/s policy.

*Check.* The propellant brackets the configuration's value from a blowdown integration (NUMBERS.md H4c); the reserve reproduces the NOM-014 precondition.

*[Source: analysis/ch06_disposal_trade.py, WE 6.3]*

More than half of EOSAT-1's propellant exists to remove it from orbit. The rest pays for two years of drag make-up (15.1 m/s at the design-case density), orbit biasing, collision avoidance, commissioning and margins. The budget closes with 2.8 m/s to spare at mean specific impulse and 1.7 m/s on the blowdown-integrated capability, and that thin margin shapes the operations.

**The reserve is a mission constraint from mid-mission onwards.** prop.yaml sets the rule: keep `prop.dv_remaining` at or above 38 m/s from mid-mission, and do not use that reserve for drag make-up. If the solar activity is higher than the design case, the drag make-up costs more, and the operations team lets the orbit decay rather than spend the reserve. The disposal requirement therefore limits the payload's orbit control in the second half of the mission.

**The margin is smaller than the uncertainty in drag make-up.** A 20 % overrun in drag make-up over two years costs 3.02 m/s, which exceeds the 2.8 m/s margin by 0.22 m/s. The design-case density is itself a choice (F10.7 ≈ 150), and a year near solar maximum can exceed it. The budget closes on paper and is fragile in flight, a point Chapter 15 returns to with the extend-or-dispose decision.

---

## 6.3 Sizing a drag device

### 6.3.1 Area for a target lifetime

For a circular orbit the decay rate is inversely proportional to the ballistic coefficient, and so, for a fixed density profile, the lifetime is directly proportional to it:

$$t_\mathrm{life} = \int_{r_\mathrm{stop}}^{r_0} \frac{B\, \mathrm{d}a}{\rho(a)\sqrt{\mu a}} = B \cdot I(r_0), \qquad B = \frac{m}{C_D A}$$

where $I(r_0)$ depends only on the atmosphere and the start altitude. This scaling makes drag-device sizing a one-line calculation once one lifetime is known. To bring EOSAT-1's natural solar-minimum lifetime of 14.15 years down to five, B must fall by the factor 14.15/5 = 2.83, to 27.5 kg/m², and the total effective area must rise accordingly.

The difficulty lies in the word "effective". A sail of deployed area $S$ presents its full area only if it is held face-on to the flow. A sail on a spacecraft with no attitude control tumbles, and the mean projected area of a randomly oriented flat plate is half its one-sided area. Some sails are designed to be aerodynamically stable, which helps, but flutter, oscillation and wrinkling reduce the area again. The SpaceCDF design tool, used in D1, uses an effective area of 0.38 times the deployed area, a calibration it records against the re-entry of the CanX-7 nanosatellite. That calibration's primary source was not re-checked for this volume, so it is used here as a design value with that caveat. This chapter writes the effective area as $A_\mathrm{eff} = A_\mathrm{bus} + f S$, with $A_\mathrm{bus}$ = 0.07 m², the area behind EOSAT-1's configured B, and $f$ = 1.0 (face-on, an upper bound), 0.5 (random tumbling) or 0.38 (calibration).

**Worked Example 6.4 — drag sail against propulsion.**

*Inputs.* EOSAT-1 dry mass 12.0 kg plus the sail; C_D = 2.2 (aocs.yaml); two device classes from NASA's survey, about 1.0 m² for 0.25 kg and about 2.2 m² for 0.285 kg [SSTSOA2026] (device classes from the survey; the individual product datasheets were not checked for this edition); deployment at end of mission at 513 km; CIRA-72 at mean activity and ×0.35.

*Method.* B from the effective area; circular lifetime from 513 km; area needed for five years at solar minimum from the proportionality above.

*Result.* Table 6.1 and Figure 6.3.

**Table 6.1** — Lifetime of EOSAT-1 from 513 km with a drag sail deployed at end of mission.

| Sail class | f | B (kg/m²) | Lifetime, mean (yr) | Lifetime, solar minimum (yr) |
|---|---|---|---|---|
| None (configuration) | — | 77.9 | 4.95 | 14.15 |
| 1.0 m², 0.25 kg | 1.0 | 5.20 | 0.331 | 0.945 |
| | 0.5 | 9.77 | 0.621 | 1.774 |
| | 0.38 | 12.37 | 0.786 | 2.247 |
| 2.2 m², 0.285 kg | 1.0 | 2.46 | 0.156 | 0.447 |
| | 0.5 | 4.77 | 0.303 | 0.867 |
| | 0.38 | 6.16 | 0.392 | 1.119 |

*[Source: analysis/ch06_disposal_trade.py, WE 6.4]*

The deployed area needed for five years at solar minimum is 0.132 m² face-on, 0.264 m² tumbling and 0.348 m² with the 0.38 calibration. Even the smaller device class meets the rule with a large margin under every assumption.

![Figure 6.3](figures/out/fig_l2_6_3_sail.png)

**Figure 6.3** — EOSAT-1's lifetime from 513 km against deployed sail area for a randomly tumbling sail (f = 0.5), with the two device classes at f = 1.0 and f = 0.38.

*Checks.* The lifetime is proportional to B: 14.15 × 9.77/77.9 = 1.77 years, as the table gives for the 1.0 m² sail at f = 0.5. At zero sail area the curve returns to the natural lifetime.

### 6.3.2 What a sail does not reduce

A drag sail shortens the lifetime, but does it reduce the spacecraft's use of the orbital environment? A simple measure of that use is the area-time product: the cross-section exposed to collisions multiplied by the time in orbit (Chapter 10 develops it). For a circular decay the proportionality above gives a direct answer:

$$A_\mathrm{eff}\, t_\mathrm{life} = A_\mathrm{eff} \cdot \frac{m}{C_D A_\mathrm{eff}} \cdot I(r_0) = \frac{m}{C_D}\, I(r_0)$$

The area cancels. Enlarging the area by any factor shortens the lifetime by the same factor, and the area-time product of the decay is unchanged, apart from the small increase in mass the sail adds. The script confirms it: the post-mission area-time product at solar minimum is 0.99 m²·yr for natural decay and 1.011 and 1.014 m²·yr with the two sails. Propulsive disposal, by contrast, keeps the small area and lowers the orbit, and its post-mission product is 0.292 m²·yr, about a third.

Two qualifications keep this result honest. First, the area-time product treats every square metre alike, but a thin membrane struck by a centimetre-size fragment is perforated rather than broken up; ESA's guidance for cumulative collision probability tells analysts to exclude foils and wire antennas from the collision area unless debris generation on impact is shown [ESACubeSatSDM2025]. A sail's collision consequence is far smaller than the bus's. Second, the large tracked cross-section of a sail is seen by every other operator's conjunction screening, and the sailing spacecraft cannot move out of the way. The sail does its job, the job is clearing the protected region quickly, and the price is a period of higher conjunction rates for others. Chapter 9 counts that price.

### 6.3.3 Deployment reliability and attitude

A drag device converts the disposal from a chain of working subsystems at end of life into a single deployment event. That event has its own failure modes: a boom that jams after years of thermal cycling, a membrane that tears, a release mechanism whose spring has relaxed, a deployment command that never arrives because the computer has failed. Designs address the last by a separate timer or a dead-man circuit that deploys the sail if the spacecraft stops receiving commands.

ESA's guidance treats a deployment like any other function in the disposal chain: if its probability of success is below 0.9, check whether the deployment is needed for the lifetime result, simplify the chain (a dedicated board with automatic timed deployment is the example given), and test the mechanism enough to support the claim [ESACubeSatSDM2025]. For a sail stowed for a two-year mission, a credible claim needs a deployment test after thermal cycling and ageing representative of the stowed period. That test belongs in the verification plan of the SDMP (Chapter 5, item 6).

---

## 6.4 Probability of successful disposal

### 6.4.1 The disposal chain as a reliability block diagram

The disposal requirement does not stop at a lifetime. Every instrument EOSAT-1 answers to asks for a probability that the disposal will be carried out: at least 90 % (IADC guidelines, ESA requirements, ISED Decision D11), with 99 % as the IADC goal and 0.95 for large constellations or for LEO spacecraft whose natural decay exceeds 25 years [IADC2025; ESSBSTU007, 5.4.1.1; ISEDSMSE00926]. ESA's requirement includes the chance that a debris or meteoroid impact disables the disposal, and counts the reliability only of the subsystems needed for it.

The recommended method is the classical one: list the equipment the disposal needs and every item whose failure would block it, draw a reliability block diagram, define the timeline, and apply failure rates. ESA's workshop gives the data sources in order of preference, from physics-of-failure methods such as FIDES and reliability handbooks to in-flight data and similarity with scaling, and names the difficulties for small spacecraft: missing reliability data, commercial parts and limited redundancy [ESACubeSatSDM2025]. D4, *Product Assurance and Reliability*, owns the reliability method for the series; this chapter uses it in its simplest form.

For a series system of independent units with constant failure rates $\lambda_i$, the probability that all work at time $t$ is

$$P(t) = \prod_i R_i(t) = \exp\left(-t \sum_i \lambda_i\right)$$

A redundant pair (two transponders, two computers) is drawn as one block whose reliability already includes the redundancy.

**Worked Example 6.5 — EOSAT-1's probability of successful disposal.**

*Inputs.* The NOM-014 chain needs the propulsion (latch valves, thruster, catalyst-bed heater, valve drivers), the AOCS for the inertial hold (star tracker, gyro, three of the four wheels), the EPS (battery, regulation, the propulsion power line), the OBC (a cold-redundant pair) and TT&C commanding (two transponders); and it needs the spacecraft not to have been disabled by an impact. [ASSUMPTION: unit reliabilities at the end of the two-year mission are 0.960, 0.980, 0.990, 0.995, 0.995 and 0.998 respectively; placeholders pending D4, chosen to be plausible for a commercial 6U platform and to reproduce extension X-6.] GPS is not in the chain: a disposal can be planned on ground-radar orbit data if the receiver fails.

*Method.* Series product at two years; constant failure rates $\lambda_i = -\ln R_i / 2$ yr for other times.

*Result.* Figure 6.4.

![Figure 6.4](figures/out/fig_l2_6_4_rbd.png)

**Figure 6.4** — EOSAT-1's disposal chain as a series reliability block diagram, with the assumed unit reliabilities at the end of the two-year mission.

$P$ = **0.920** at two years. With the same failure rates, $P$ = 0.959 at mid-mission (one year), 0.901 at 2.5 years and **0.883** at three years. The chain reaches the 0.90 floor at **2.54 years**.

*Checks.* The product computed as the exponential of the sum of logarithms gives the same 0.920. The scaling $P(t) = P(2)^{t/2}$ for constant rates gives 0.920^{1.5} = 0.883 at three years, as the unit-by-unit calculation does.

*[Source: analysis/ch06_disposal_trade.py, WE 6.5; EOSAT1_EXTENSIONS.md X-6]*

The example shows more than arithmetic.

**The propulsion dominates.** Its assumed 0.960 contributes half of the total unreliability. A team that wants a better figure looks there first: a second thruster behind the existing latch-valve branches, better heritage data for the thruster and catalyst bed, or a test campaign on the flight valves. To hold 0.90 at three years with everything else unchanged, the propulsion would need a three-year reliability of 0.9589, equivalent to 0.9724 at two years.

**The figure is a design-time estimate that ages.** At mid-mission, ESA asks for it to be reassessed (clause 5.4.1.2 f). By then the team has flight data: the valves have cycled, the catalyst bed has fired for collision avoidance and orbit trim, and the AOCS has held inertial attitude many times. Flight evidence of this kind is the strongest reliability data a small mission will ever have, and it can raise or lower the figure. The SDMR update at mid-mission is where it is used.

### 6.4.2 Reserves, end-of-life triggers and mission extensions

The probability of successful disposal falls with time, the propellant falls with use, and both are needed at the end. A disposal design therefore needs triggers that end the mission before either falls below what disposal requires. EOSAT-1 has three, of which two are explicit:

- **Propellant trigger.** When `prop.dv_remaining` approaches the 38 m/s reserve, the mission is at its end (prop.yaml; O1 §19.3).
- **Reliability trigger.** When the reassessed probability of successful disposal approaches 0.90, the mission is at its end. With the assumed failure rates this happens at 2.54 years, before the three-year design life of the power system.
- **Health trigger.** A failure in the disposal chain (a valve, a catalyst-bed heater, the star tracker) brings the end-of-life review forward. CTG-028, the propulsion anomaly card, is a disposal card as much as a propulsion card.

The extension question of Chapter 5 is the reliability trigger in practice. A one-year extension takes EOSAT-1 to 0.883, below the floor, and to a Δv margin of −5.93 m/s. Three responses are open to the end-of-life review: decline the extension; dispose first and fly the extension in the disposal orbit, where the payload still works but drag make-up stops; or produce flight evidence that raises the unit reliabilities enough to keep 0.90 at three years. The third option needs the propulsion's three-year reliability to reach 0.9589.

---

## 6.5 Design for removal

ESA's design-for-removal interface document sets requirements for spacecraft that a servicer might one day capture: visual and laser markers for relative navigation, a capture interface that tolerates the loads of docking, a known and stable attitude after loss of control, and information that lets a removal mission plan its approach [ESAD4R2026]. The document notes that it targets large missions in LEO and GEO.

For a 12 kg CubeSat, three arguments weigh against carrying removal features. First, the mass and volume are a large share of a 6U. Second, EOSAT-1's natural decay, even at solar minimum, is 14 years; a servicer mission to remove it would cost far more than the risk it removes. Third, a dedicated capture interface adds a structural feature whose demise behaviour has to be checked (Chapter 8). The argument for carrying them is weaker but not empty: passive features such as retroreflectors also help tracking and identification (Chapter 9), and an SSR assessment credits them (Chapter 14).

The reasonable position for EOSAT-1 is the one the series takes: no capture interface, no markers, and a note in the SDMR (Annex B item 6 asks for "design for removal") that explains why. A constellation of a hundred such spacecraft would change the calculation, because the expected number of failed disposals would be ten, and a single servicer could visit several.

---

## 6.6 EOSAT-1's disposal design and trade

The preceding sections give all the pieces for the trade between disposal options. A trade study needs a gate and a scored matrix: options that fail a must-meet requirement are excluded before scoring, and the remaining ones are compared on weighted criteria. Table 6.2 is the matrix for EOSAT-1.

**Table 6.2** — EOSAT-1 disposal trade. Scores 1 (poor) to 5 (good); weights sum to 1.00. The gate is a residual lifetime below five years at the configured solar-minimum scaling.

| Criterion | Weight | Propulsive (baseline) | Drag sail 2.2 m² | Propulsive + sail backup | Natural decay only |
|---|---|---|---|---|---|
| Gate: < 5 yr at solar minimum | — | pass (4.17 yr) | pass (0.87 yr at f = 0.5) | pass | **fail (14.15 yr)** |
| Meets 5 yr with margin | 0.25 | 4 | 4 | 5 | 1 |
| Probability of successful disposal | 0.20 | 3 | 3 | 5 | 5 |
| Collision cross-section × time after mission | 0.15 | 5 | 2 | 3 | 1 |
| Mass and volume on a full 6U | 0.15 | 5 | 3 | 2 | 5 |
| Independence from a working bus at end of life | 0.10 | 2 | 4 | 4 | 5 |
| Re-use of existing hardware and cards | 0.10 | 5 | 2 | 3 | 5 |
| Flight heritage of the device class | 0.05 | 4 | 4 | 4 | 5 |
| **Weighted score** | 1.00 | **4.00** | **3.15** | **3.90** | 3.40 (excluded by gate) |

*[Source: analysis/ch06_disposal_trade.py (decision_matrix); scores are engineering judgement documented in the script and open to challenge]*

The scores are judgement, and the reader should test them. The main ones rest on the following reasoning.

- The propulsive baseline scores 5 on re-use because the thruster is on board for collision avoidance and drag make-up in any case; its disposal role costs propellant and operations and adds no hardware.
- The sail scores 2 on cross-section × time because its post-mission area-time product (1.01 m²·yr) is three times the propulsive one (0.29 m²·yr), even though most of that area is a membrane whose collisions are less consequential (section 6.3.2).
- Propulsion with a sail as backup scores best on probability: the sail covers the branch in which the propulsion fails, so the two chains act in parallel. If each alone were 0.92, the pair would give $1 - 0.08^2 \approx 0.994$ before common-cause failures. It scores worst on mass and volume, because a 6U with a 1U propulsion module and a sail has little room left.

The baseline wins by a small margin over the dual option. The margin is within the uncertainty of the scores, and the decision would reverse if the probability criterion were weighted at 0.30 instead of 0.20 or if the propulsion reliability turned out lower than assumed. The trade is therefore decisive in excluding natural decay and finely balanced between the two propulsive options. A review board should see both the scores and the sensitivity before it accepts the baseline.

EOSAT-1 flies the baseline. Its design for disposal therefore consists of: the 38 m/s reserve and the rule that protects it; the six-burn NOM-014 plan and its interlocks; the depletion burn that removes the propellant and lowers the perigee further, to about 368 km (Chapter 7); the end-of-life triggers of section 6.4.2; and the contingency path through CTG-028 to EOL-001 when the propulsion has failed, which leaves the spacecraft to natural decay with the non-compliance reported.

### 6.6.1 Design-review findings

**L2-DR-04: the probability of successful disposal falls below 0.90 about six months after the planned end of mission.**

*Finding.* With the assumed unit reliabilities (X-6), P_disposal is 0.920 at two years and crosses 0.90 at 2.54 years; a one-year extension gives 0.883.

*Options.* (1) Treat 2.5 years as a hard end-of-mission trigger and write it into the end-of-life review criteria. (2) Replace the placeholders with D4 unit data and flight evidence at mid-mission; the result may be higher or lower. (3) Add a drag sail as a parallel disposal branch for the successor spacecraft.

*Analysis behind it.* analysis/ch06_disposal_trade.py, WE 6.5.

**L2-DR-05: the Δv budget margin is smaller than a plausible drag make-up overrun.**

*Finding.* The margin of 2.8 m/s at mean specific impulse (1.7 m/s blowdown-integrated) is exceeded by a 20 % overrun in drag make-up over two years (3.02 m/s). The configured drag area, which is smaller than the ram face (NUMBERS.md N-1), makes the design-case make-up optimistic.

*Options.* (1) Accept, and rely on the operational rule that the 38 m/s reserve is never spent on drag make-up: the orbit decays instead, which is benign for disposal. (2) Lower the active-phase drag make-up allocation and accept a decaying orbit in the second year. (3) Wait for S5's corrected drag area and re-derive the budget.

*Analysis behind it.* analysis/ch06_disposal_trade.py, WE 6.3; NUMBERS.md H5.

---

## Summary

| Topic | Key points |
|---|---|
| Options | Natural decay; propulsive perigee lowering or direct re-entry; drag sails and tethers; removal by a servicer |
| Perigee lowering | $\Delta v = \sqrt{\mu/r_1} - \sqrt{\mu(2/r_1 - 2/(r_1+r_p))}$; linear form $\Delta v \approx v_c\delta/(4r_1)$, 3.6 km per m/s at 513 km |
| EOSAT-1 | 34.32 m/s to 513 × 390 km; residual 1.46 yr (mean), 4.17 yr (solar minimum); five years at solar minimum needs 405.8 km and 29.87 m/s; direct re-entry would need 133.4 m/s |
| Budget | Disposal is 51.3 % of the 66.9 m/s capability; 0.207–0.217 kg; 38 m/s reserve from mid-mission; margin 2.8 m/s, smaller than a 20 % drag overrun |
| Burns | Six burns of 5.72 m/s at one apsis; 319–501 s each; arc loss 0.5–1.2 % |
| Drag sail | Lifetime ∝ B; 0.26 m² of tumbling sail meets 5 yr at solar minimum; area-time product of the decay is unchanged by a sail; propulsion cuts it to about a third |
| Reliability | Series RBD; P = 0.920 at 2 yr, 0.883 at 3 yr, 0.90 reached at 2.54 yr; propulsion dominates |
| Removal | ESA's design-for-removal features target large missions; for a 6U, record the reason for not carrying them |

---

## Problems

1. **A deeper disposal.** Compute the Δv to lower EOSAT-1's perigee from 513 km to 200 km, and the residual lifetime at mean activity and at solar minimum. Compare the Δv with the capability and the reserve.

2. **The five-year perigee.** Using the lifetime-versus-perigee results of Figure 6.1, find the perigee that gives five years at solar minimum and the corresponding Δv. Compare with prop.yaml's 405 km and 30.1 m/s and explain the difference.

3. **Sail sizing.** Size a drag sail that gives five years at solar minimum from 513 km for a 12 kg spacecraft with B = 77.9 kg/m² before deployment, assuming a tumbling sail (f = 0.5) of negligible mass. Then repeat with f = 0.38.

4. **Failure modes.** List five failure modes that would leave EOSAT-1 unable to dispose of itself, the card that responds to each, and the residual lifetime the SDMR must then report.

5. **Drag overrun.** Over the two-year active phase the drag make-up is 20 % above the design case of 7.56 m/s per year. How much of the budget margin does this consume? What does the operations team do, under the reserve rule, if the overrun continues?

6. **Extension.** A one-year extension is proposed at end of mission. Recompute the probability of successful disposal and the Δv margin, and state the propulsion reliability needed to keep P ≥ 0.90.

7. **Design for removal.** Should a 6U carry design-for-removal markers? Argue for and against in one paragraph each, using ESAD4R2026's scope.

8. **Simulator exercise.** Run the simulator's `prop_underperformance` scenario. With the reduced thrust and specific impulse it imposes, re-plan the disposal: how many burns, how long each, and what perigee can be reached with the propellant remaining?

9. **Arc loss.** Show that a burn of duration $t_b$ held at the mid-point inertial direction delivers $\sin x / x$ of its Δv along the velocity, with $x = \pi t_b/T$. Evaluate it for one 34.32 m/s burn at 0.14 N from 12.255 kg.

### Answers

1. 88.89 m/s; 0.067 yr (mean), 0.191 yr (solar minimum). It exceeds the 38 m/s reserve by more than 50 m/s and uses 133 % of the 66.9 m/s capability, so it is not feasible.
2. 405.8 km and 29.87 m/s. The configuration rounds the perigee to 405 km, for which the formula gives 30.1 m/s.
3. B must fall to 77.9 × 5/14.15 = 27.5 kg/m², so $A_\mathrm{eff}$ = 12.0/(2.2 × 27.5) = 0.198 m² and the sail adds 0.128 m² of effective area: 0.26 m² deployed at f = 0.5, 0.34 m² at f = 0.38. (The script, which includes a 0.25 kg sail mass, gives 0.264 and 0.348 m².)
4. For example: thruster or latch valve failure (CTG-028), catalyst-bed heater failure (CTG-028), star tracker or gyro loss preventing the inertial hold (AOCS contingency cards), loss of commanding (EMG-004), battery failure (CTG battery card). In each case the residual lifetime is that of natural decay from the current orbit, 4.95 yr (mean) and 14.15 yr (solar minimum) from 513 km, with the passivation still flown (EOL-001).
5. 3.02 m/s against a 2.8 m/s margin: 0.22 m/s short. Under the reserve rule the team stops drag make-up once `prop.dv_remaining` reaches 38 m/s and lets the orbit decay.
6. P = 0.883; margin −5.93 m/s at mean specific impulse. Propulsion reliability at three years 0.9589 (0.9724 at two years).
7. Open answer.
8. Open answer; expect more, longer burns and a higher perigee, reported against the five-year limit.
9. Integrate the thrust component $\cos\theta$ over $\theta \in [-x, x]$; mean $\sin x/x$. A single burn of 34.32 m/s at 0.14 N lasts 12.255 × 34.32/0.14 = 3 005 s, which sweeps 190° of arc: $x$ = 1.66 rad and $\sin x/x$ = 0.601, a 40 % loss, which is why the disposal is split into six burns.
