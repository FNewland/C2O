# Chapter 15 — End of life: disposal rules, propulsive disposal and drag sails

Part V brings the spacecraft to the end of its life and the propulsion system to the end of its verification. Every satellite in low Earth orbit will re-enter in the end; the questions a licensing authority asks are how soon, how reliably, and in what state the spacecraft is left until then. The answers are engineering products: a disposal manoeuvre and its Δv, a residual-lifetime analysis across the range of solar activity, a reliability estimate for the disposal, and a passivation plan for everything on board that stores energy. This chapter states the rules that set the targets, compares the ways of meeting them in low orbit, designs EOSAT-1's perigee-lowering disposal, flown since December 2026 as a month-long campaign of low-thrust arcs, and tests it against five density scenarios, sizes a drag sail as the passive alternative, checks the lifetime model against the flight of CanX-7, and plans the passivation of an electric propulsion system, with the pressurised monopropellant module EOSAT-1 carried before as the contrasting case. O1 Chapter 19 holds the disposal cards that fly the result (NOM-014); this chapter is the engineering behind them. The 390 km disposal perigee has no margin against the solar-cycle forecast (finding S5-DR-12), which the iodine thruster can now buy back cheaply; the former module's tank could not have been passivated (S5-DR-13), a finding the change of propulsion closed. Every number is computed by `analysis/ch15_disposal.py`, `analysis/ch15_disposal_scan.py`, `analysis/ch15_sail_sizing.py` and `analysis/ch15_problems.py` and recorded in `analysis/NUMBERS_ch15.md`.

## Learning outcomes

After working through this chapter you will be able to:

1. State the LEO disposal requirements of the IADC guidelines, ISO 24113 as adopted by ECSS, the FCC and ISED, and their definitions of end of mission.
2. Design a perigee-lowering disposal and verify its residual lifetime across solar-activity scenarios and density models.
3. Size a drag sail for a lifetime target and compare it with a propulsive disposal.
4. Plan the passivation of a propulsion system, pressurised chemical or solid-propellant electric.
5. Prepare the disposal analysis for a licence application, including the disposal success probability.

---

## 15.1 The rules

Several sets of rules apply to a Canadian-licensed small satellite in low orbit like EOSAT-1, and another to US civil missions. This section paraphrases regulators' texts, and the notice at the front of the book applies to it: the texts themselves are the authority, and a licensee confirms its reading with the regulator.

**IADC.** The Inter-Agency Space Debris Coordination Committee's guidelines, revised in January 2025, ask that a spacecraft in the LEO protected region be removed at the end of its mission with an orbital lifetime "as short as practicable", and in any case no longer than 25 years, and that the probability of successful disposal be at least 90 %, with 99 % as a goal [IADC-2025, §5.3.2]. They also require the passivation of stored energy at the end of the mission, naming propellants and pressurised systems among the sources to be depleted or made safe [IADC-2025, §5.2.1].

**ISO 24113 and ECSS.** ECSS adopts ISO 24113, the international debris-mitigation standard, through the adoption notice ECSS-U-AS-10C Rev.2 [ECSS-U-AS-10]. A European project applies the disposal and passivation requirements of ISO 24113 with the ECSS modifications listed in that notice.

**FCC.** The US Federal Communications Commission's Second Report and Order of September 2022 shortened the post-mission disposal period for LEO space stations it authorises to five years, for satellites launched after 29 September 2024, in 47 CFR §25.283(e) [FCC-22-74]. The order ties the end of the mission to the point at which the operator can no longer perform collision avoidance, so a spacecraft that keeps its propellant for avoidance has not ended its mission while it can still use it.

**ISED.** Innovation, Science and Economic Development Canada's decision of April 2026 adopts the same five-year limit for LEO: a spacecraft must de-orbit no later than five years after the end of its operational life (Decision D10), while 25 years remains the limit for MEO and HEO (D13) [ISED-SMSE-009-26]. EOSAT-1 is the Canadian-licensed case, so five years from the end of operations is its target. The decision reaches further into the orbit and propulsion design than its disposal limit. Table 15.1 lists the decisions that do, following the table of L1, *Space Law, Licensing and Export Control* (Chapter 12, Table 12.2), which restates every decision as a requirement with its verification method.

**Table 15.1** — Decisions of SMSE-009-26 that touch the orbit and propulsion design (the author's paraphrase, after L1 Table 12.2).

| Decision | What it asks (paraphrase) | Design quantity it touches | EOSAT-1 |
|---|---|---|---|
| D1 | An assessment of planned and operating satellites within 30 km of the proposed orbit; a rideshare applicant updates it if the final orbit differs | Altitude and its neighbours (Chapters 4 and 11) | Not yet run (L1 §12.5) |
| D4, D5 | Registration with a space situational awareness service for the operational life; current ephemerides and contacts; a contact reachable at all hours | Orbit products (Chapter 8) and conjunction operations (Chapter 11) | Before launch; operations roster |
| D6, D7 | Collision probability for each satellite over its operational life below 0.001 for objects larger than 10 cm and below 0.01 for smaller ones, with assumptions, methods and tools documented | Cross-section, altitude and time in orbit | Screening passes (L1 §12.5.1); tool run outstanding |
| D8 | Conjunction assessment and avoidance described through operations and de-orbit, with thresholds; a satellite with limited manoeuvrability describes its alternatives | Thresholds and commitment point (Chapter 11, §11.5) | Procedure exists; finding S5-DR-19 open |
| D9 | A LEO satellite measures at least 10 cm in its smallest dimension, deployables excluded | Bus envelope | 10.0 cm, at the limit |
| D10 | De-orbit as soon as practicable and no later than five years after the end of operational life | Disposal orbit and reserve (§15.3) | 513 × 390 km; margin depends on the density model (S5-DR-12) |
| D11 | At least 90 % probability of successful disposal for each satellite; 99 % encouraged | Reliability of the platform and thruster to the end of the campaign (§15.3.3) | Not demonstrated (L1 §12.4.4) |
| D13 | MEO and HEO keep the 25-year limit | – | Not applicable |
| D14 | A satellite deployed above the altitudes of crewed missions demonstrates a collision-avoidance capability | Thrust and warm-up time (Chapter 11, §11.6) | Has propulsion |
| D15 | A satellite whose apogee is above 600 km carries propulsion able to perform collision avoidance and de-orbit `[ASSUMPTION: paraphrase as read for L1 on 1 December 2026; the threshold and the words "active propulsion" are to be confirmed against the decision text]` | Choice of altitude, or of a thruster | Below 600 km (L1 takes the apogee as 530 km): not required |
| D16 | Redundant propulsion is not required | Thruster count | One thruster, two neutraliser filaments |
| D18, D19 | New application requirements apply from publication; the updated conditions of licence bind only satellites launched two years or more after publication, so from 2028 (L1 §12.2.4 discusses the date) | Launch date | Would apply to a new application |

*[Source: [ISED-SMSE-009-26], Decisions D1–D19, through L1 Table 12.2 (decision text read for L1 on 1 December 2026); EOSAT-1 positions from L1 Chapter 12 and this volume's findings]*

D15 is the decision an orbit designer meets first, because it turns 600 km into a design boundary. Below it a Canadian-licensed satellite may fly without a thruster and must then show D10 and D11 by natural decay or a passive device; above it the licence asks for a thruster, and the choice of altitude and the choice of propulsion can no longer be made separately. Section 15.4 takes up what that means for a drag sail. A project also reads the condition of licence that implements D10, whose wording on re-entry differs from the decision's (L1 §12.2.2), and asks ISED in writing where the two leave a doubt.

**NASA.** NASA-STD-8719.14C sets the process for US civil missions: disposal, passivation, casualty risk from re-entering debris, and the analysis that NASA's Debris Assessment Software implements [NASA-STD-8719.14; DAS].

The rules agree on structure and differ in numbers. The five-year limit of the FCC and ISED is the binding one for EOSAT-1. Its reliability requirement is ISED's Decision D11, a probability of successful disposal of at least 90 % for each satellite with 99 % encouraged, which takes its figure from the IADC guidelines. ESA's Zero Debris Charter sets a direction beyond them, towards leaving no debris in orbit by 2030 [ESA-ZDC]. The context is set out in ESA's annual environment report: around 550 km, the altitude band where EOSAT-1 flies, the number of debris objects able to cause a catastrophic collision is now comparable to the number of active satellites [ESA-SER-2025]. Section 15.7 places EOSAT-1's own timeline against them.

---

## 15.2 Disposal options in low orbit

A spacecraft in low orbit can dispose of itself by direct re-entry, by a decay orbit or by drag augmentation.

- **Direct re-entry.** A large burn lowers the perigee into the dense atmosphere (below about 100 km), and the spacecraft re-enters within an orbit or two over a chosen ocean area. This controls where debris lands, which matters for large spacecraft whose components survive re-entry. From EOSAT-1's 513 km, lowering the perigee to 50 km takes 133.4 m/s, delivered in a short burn so that the re-entry point is controlled, which is beyond a CubeSat's propulsion.
- **Decay orbit.** A smaller burn lowers the perigee so that drag removes the spacecraft within the required lifetime. This is EOSAT-1's choice. Its Δv depends on the target lifetime and on the density model that predicts it.
- **Drag augmentation.** A sail or inflatable structure deployed at end of mission raises the area-to-mass ratio and shortens the natural decay. It needs no propellant and no working attitude control, but it must deploy reliably after years in orbit, and it increases the collision cross-section while it decays.

A spacecraft whose natural lifetime is already inside the limit needs none of them, provided the lifetime analysis is credible. Chapter 5 showed that EOSAT-1's natural lifetime from 513 km is 5.0 years at mean solar activity and 14.2 years at solar minimum with the configuration's method, and the five-year rule is broken in the second case.

---

## 15.3 Propulsive disposal design

### 15.3.1 Perigee lowering and its Δv

A single retrograde burn at radius $r_1$ on a circular orbit leaves the burn point as the apogee of an ellipse whose perigee radius $r_p$ is set by the burn. From vis-viva, the speed at apogee of the new orbit is $\sqrt{\mu (2/r_1 - 2/(r_1 + r_p))}$, so the burn is

$$\Delta v = \sqrt{\frac{\mu}{r_1}} - \sqrt{\mu\left(\frac{2}{r_1} - \frac{2}{r_1 + r_p}\right)}$$

For a small change, the linearised form $\Delta v \approx v\,\Delta r/(4a)$ gives a hand check. Several burns at the same orbital position add, because each lowers the perigee further while the apogee stays at the burn point. EOSAT-1's iodine thruster flies the disposal as 20-minute arcs centred on the point that becomes the apogee. Chapter 9 (§9.3) showed that such an arc lowers the far-side radius by 0.964 of an impulse of the same size, so the 34.32 m/s of the impulsive design becomes 35.60 m/s and 459 arcs, one per orbit for 30.1 days, and that the line of apsides turns at −3.49 to −3.60°/day during the campaign, so the arc centre must follow the current apogee.

### 15.3.2 Residual lifetime of an eccentric orbit

After the burn, drag acts mainly near perigee. It lowers the apogee orbit by orbit while the perigee falls more slowly, so the orbit circularises as it decays. The orbit-averaged Gauss equations for a tangential drag acceleration $a_t = -\rho v^2/(2B)$ are

$$\frac{da}{dt} = \left\langle \frac{2a^2 v}{\mu}\,a_t \right\rangle, \qquad \frac{de}{dt} = \left\langle \frac{2(e + \cos\nu)}{v}\,a_t \right\rangle$$

averaged over the mean anomaly, and integrating them until the perigee reaches 120 km gives the residual lifetime. The average must be taken over mean anomaly, which is uniform in time, by weighting each point by $(1 - e\cos E)$ when sampling in eccentric anomaly. Chapter 5 derived these and the density models; this chapter uses the same integrator, extended to densities that vary with time.

The density model is the dominant uncertainty, as Chapter 5 showed. This chapter carries five scenarios side by side:

1. the configuration's exponential (CIRA-72-based) atmosphere at mean activity, which `prop.yaml` uses to size the disposal;
2. the same at 0.35 times mean density, the configuration's solar-minimum case;
3. NRLMSIS 2.1 global-mean density [MSIS-2.1] at a constant F10.7 of 140;
4. NRLMSIS 2.1 at a sustained F10.7 of 70, an upper bound on lifetime since a solar minimum does not last for decades;
5. NRLMSIS 2.1 driven by the NOAA cycle-25 prediction and a cycle 26 of nominal or weak amplitude, from the end of the active phase.

Scenarios 3 to 5 use the NRLMSIS 2.1 global-mean tabulation and the solar-cycle model of the MIT-licensed `spacecdf-common` disposal module, the same functions Chapter 5 used.

**Worked example 15.1 — EOSAT-1's disposal and its residual lifetime.**

*Inputs.* $r_1 = R_E$ + 513 km, target perigee 390 km (`prop.yaml`, with its altitude convention, Chapter 1); B = 77.9 kg/m² (`prop.yaml`); end of the active phase 2028.63, two years after the `orbit.yaml` epoch of 2026-08-20; stop altitude 120 km; the five scenarios above.

*Method.* Δv by vis-viva and by the linearised form; residual lifetime by the orbit-averaged Gauss equations with a step that limits the change in $a$ to 400 m and is at most two days.

*Result.* The disposal Δv is 34.32 m/s impulsive, 35.60 m/s flown as 459 arcs over 30.1 days; the linearised form gives 33.94 m/s. Table 15.2 gives the residual lifetime of the 513 × 390 km orbit, and the natural lifetime from 513 km for comparison.

**Table 15.2** — EOSAT-1 residual lifetime after disposal to 513 × 390 km, and natural lifetime from 513 km, B = 77.9 kg/m².

| Scenario | 513 × 390 km (years) | 513 km circular (years) | Within 5 years after disposal |
|---|---|---|---|
| Exponential, mean activity | 1.46 | 4.96 | yes |
| Exponential, 0.35 × mean (configuration's solar minimum) | 4.18 | 14.16 | yes |
| NRLMSIS 2.1, F10.7 = 140 | 1.68 | 5.45 | yes |
| NRLMSIS 2.1, cycle 25 + nominal cycle 26, from 2028.63 | 4.94 | 8.62 | yes, by 0.06 years |
| NRLMSIS 2.1, cycle 25 + weak cycle 26, from 2028.63 | 5.20 | 15.04 | no |
| NRLMSIS 2.1, F10.7 = 70 sustained (bound) | 6.59 | 29.25 | no |

*[Source: `analysis/ch15_disposal.py`]*

*Sanity check.* The configuration's method reproduces the residual lifetimes of 1.5 and 4.2 years that `prop.yaml` quoted before December 2026 and that the design note of the propulsion change keeps [EOSAT1-IODINE, §4], and Chapter 5's 1.46 and 4.17 years. Setting the target perigee to 513 km in the eccentric integrator returns the circular lifetimes of Chapter 5 (4.96 against 4.95 years, 14.16 against 14.15 years), a limiting-case check on the averaging. The linearised Δv is 1.1 % low, as NUMBERS H4a records. The former `prop.yaml` quoted 7.2 years for the sustained F10.7 = 70 case; this book obtains 6.59 years, consistent with the discrepancy Chapter 5 found in the configuration's NRLMSIS cross-check, whose averaging and Ap are not stated.

Figure 15.1 extends the table to other target perigees.

![Figure 15.1](figures/out/fig_s5_15_1_disposal.png)

**Figure 15.1** — Left: disposal Δv from a 513 km circular orbit against target perigee. Right: residual lifetime of the resulting orbit (apogee 513 km) for five density scenarios, with the five-year limit.

*[Source: `figures/scripts/fig_s5_15_1_disposal.py`; data from `analysis/ch15_disposal_scan.py`]*

The integrations start the 513 × 390 km orbit at the end of the active phase, 2028.63. The 30-day campaign reaches that orbit about 0.08 years later, after lowering the perigee progressively; both effects are small against the spread between the scenarios, and this book does not model them.

Table 15.3 inverts the problem: the perigee each scenario needs for five years, and its Δv.

**Table 15.3** — Target perigee for a five-year residual lifetime, and the disposal Δv, by scenario.

| Scenario | Perigee for 5 years (km) | Δv, impulsive (m/s) | Δv as 20-min arcs (m/s) | Arcs |
|---|---|---|---|---|
| Exponential, mean | none needed (natural 4.96 years) | 0 | 0 | 0 |
| Exponential, 0.35 × mean | 405.7 | 29.90 | 31.02 | 400 |
| NRLMSIS 2.1, F10.7 = 140 | 502.4 | 2.93 | 3.04 | 39 |
| NRLMSIS 2.1, cycle 25 + nominal 26 | 392.1 | 33.74 | 35.00 | 451 |
| NRLMSIS 2.1, cycle 25 + weak 26 | 385.2 | 35.68 | 37.02 | 477 |
| NRLMSIS 2.1, F10.7 = 70 sustained | 371.6 | 39.51 | 40.99 | 529 |

*[Source: `analysis/ch15_disposal.py`]*

The former `prop.yaml` stated that 405 km and 30.1 m/s meet five years at solar minimum and that 390 km gives about 20 % margin, both with the configuration's scaling, which this book reproduces (405.7 km, 29.90 m/s). With NRLMSIS driven by the solar-cycle forecast, the margin disappears.

**Design-review finding S5-DR-12. The 390 km disposal perigee has no margin against the solar-cycle forecast.**

*Observation.* The disposal was sized with the configuration's exponential atmosphere scaled to 0.35 times mean density as "solar minimum", which gives 4.18 years and a 20 % margin.

*Analysis.* Worked example 15.1: with NRLMSIS 2.1 and the NOAA cycle-25 prediction, the residual lifetime from the end of the active phase is 4.94 years for a nominal cycle 26 and 5.20 years for a weak one. A disposal in late 2028 decays through the cycle-25/26 minimum, so the weak-cycle case is credible. Meeting five years in that case needs a 385.2 km perigee and 35.68 m/s, 1.36 m/s more than budgeted.

*Consequence.* On the former monopropellant budget the extra 1.36 m/s, carried through the 5 % margin and 10 % reserve, was 1.57 m/s against a +1.6 m/s blowdown margin, which it consumed. On the iodine baseline the weak-cycle case needs 37.02 m/s as arcs, 1.41 m/s and 18 arcs (about 1.2 days) more than the 390 km design; propellant covers it many times over (Chapter 10), and the cost falls on the cycle count (+18, +2 %) and the campaign length. The reserve policy of `prop.yaml` (40 m/s from mid-mission) would rise to 40.7 m/s, and its cycle reserve to 525 arcs.

*Options.* (a) Lower the target perigee to 385 km and raise the reserve to 40.7 m/s and 525 arcs; with iodine this is the recommended option. A 360 km perigee, which the former module could not reach, meets five years even under the sustained F10.7 = 70 bound and costs 44.41 m/s as arcs, about 113 more arcs and 7.5 more days than the 390 km campaign, with 2.90 years of residual life at the configuration's solar minimum [EOSAT1-IODINE, §4]; the design note keeps 390 km so that the L1 and L2 compliance texts stand, and the author may rule otherwise. (b) Keep 390 km and declare the scenario and model in the licence application, with a commitment to re-run the analysis at the end of the active phase against the current forecast and lower the perigee if propellant allows. (c) Time the end of the active phase so that the disposal orbit decays through solar maximum, which is an operations constraint the mission may not accept. Note also that if the geometric drag area of finding S5-DR-04 is confirmed, every lifetime here shortens by a factor of about 3.7, which removes this finding and changes the disposal design altogether (section 15.7). *Owner:* S5, with L1 for the licence and O1 for NOM-014.

### 15.3.3 Reliability: disposal success probability of at least 90 %

ISED's Decision D11 asks an applicant to show a probability of successful disposal of at least 90 % for each satellite and encourages 99 % [ISED-SMSE-009-26]; the figure is that of the IADC guidelines [IADC-2025, §5.3.2]. L1 (Chapter 12, §12.4.4) builds the reliability block model that an application needs. For a propulsive disposal, success needs the spacecraft to be alive and commandable at the end of its mission, and the disposal to be completed. How the second factor is modelled depends on the propulsion.

A disposal of a few large burns, as the former monopropellant module would have flown, fails if any burn fails: with platform reliability $R_p$ to the end of the mission and $n$ independent burns of success probability $p_b$,

$$P_{disposal} = R_p\, p_b^{\,n},$$

so each burn must succeed with probability at least $(0.90/R_p)^{1/n}$. A campaign of hundreds of short arcs fails differently. A single aborted arc costs one orbit and is flown again; what ends the disposal is a permanent failure of the propulsion system (both neutraliser filaments, a grid short that a restart cannot clear, the power unit) or of the platform during the campaign. If the propulsion system must survive the campaign of duration $T_c$ with reliability $R_{prop}$, then

$$P_{disposal} = R_p\, R_{prop}(T_c), \qquad R_{prop} \geq \frac{0.90}{R_p},$$

and for a constant failure rate $\lambda$, $R_{prop} = e^{-\lambda T_c}$.

**Worked example 15.2 — Partial disposal and the success probability.**

*Inputs.* The 459-arc campaign of Worked example 15.1, 30.1 days (723 hours); platform reliability at end of mission 1.0, 0.98, 0.95 and 0.92 [ASSUMPTION: values for illustration; D4 owns the reliability analysis]. For the former baseline, six burns of 5.720 m/s and a per-burn success of 0.995 for one case [ASSUMPTION].

*Method.* The perigee after each sixth of the campaign (76.5 arcs, about 5 days; the same perigees as after each of the former six burns) from vis-viva; the residual lifetime of each partial orbit with the integrator of Worked example 15.1; the required reliabilities from the formulae above.

*Result.* With a platform reliability of 0.95, the propulsion system must survive the 723-hour campaign with probability 0.947 or better, a failure rate below $7.5 \times 10^{-5}$ per hour of campaign; with 0.92 it must reach 0.978 ($3.0 \times 10^{-5}$ per hour). For the former six-burn plan, the same platform reliabilities needed 0.9910 and 0.9963 per burn, and 0.995 per burn with 0.95 gave 0.922. Table 15.4 shows what each completed sixth of the campaign buys.

**Table 15.4** — Perigee and residual lifetime after $k$ sixths of the disposal campaign (76.5 arcs and about 5 days each; equivalently, $k$ of the former six burns).

| Sixths completed | Perigee (km) | Exponential, mean (years) | Exponential, 0.35 × mean (years) | NRLMSIS, nominal cycle (years) |
|---|---|---|---|---|
| 0 | 513.0 | 4.96 | 14.16 | 8.62 |
| 1 | 492.3 | 4.15 | 11.84 | 7.75 |
| 2 | 471.7 | 3.44 | 9.82 | 7.10 |
| 3 | 451.2 | 2.82 | 8.06 | 6.55 |
| 4 | 430.7 | 2.30 | 6.55 | 6.04 |
| 5 | 410.3 | 1.84 | 5.26 | 5.52 |
| 6 | 390.0 | 1.46 | 4.18 | 4.94 |

*[Source: `analysis/ch15_disposal.py`]*

*Sanity check.* For $R_p$ = 1 the propulsion requirement is 0.90 and $\lambda \leq -\ln 0.9/723\ \mathrm{h} = 1.46 \times 10^{-4}$ per hour. The six-sixths perigee reproduces 390.0 km.

The disposal has no graceful degradation in the scenarios that matter: five sixths of the campaign leave a lifetime above five years in both the solar-minimum and the forecast cases. The iodine campaign changes the remedy, though. An interrupted campaign can be resumed from wherever it stopped, as long as one neutraliser and the power unit work, and the iodine left after the disposal (about 180 g at the simulator's loss rate, Chapter 10) allows a lower perigee than planned. A disposal plan should therefore start the campaign as early as the mission allows once the decision is made, hold the reserves of firing hours and cycles that Chapter 10 sets, and treat the second neutraliser filament as the disposal's redundancy: if one filament fails during the active phase, the operations rule should start the disposal at once (Chapter 16).

---

## 15.4 Drag sails and passive devices

A drag sail raises the area-to-mass ratio without propellant. NASA's small-spacecraft survey lists the drag sails flown to date, with their areas, masses and outcomes: CanX-7, a 3.6 kg 3U with about 4 m² of sail deployed in May 2017 from about 700 km, re-entered in April 2022; InflateSail, 3.2 kg with about 10 m², re-entered within 72 days; and others including NanoSail-D2, Icarus, ARTICA, dragNET and Exo-Brake [SST-SOA-13]. The survey's table is the reference for mass, area and maturity in a trade.

A sail's lifetime is harder to predict than a burn's, for reasons of attitude, deployment and cross-section.

- **Effective area.** A sail held broadside to the flow presents its full area. A sail that tumbles presents, on average, about half of it (the mean projected area of a randomly tumbling flat plate is half its area), and a sail that settles edge-on presents little. A sail without attitude control tumbles or flutters, and the `spacecdf-common` model calibrates an effective-area factor of 0.38 of the deployed area on its re-entry.
- **Deployment reliability.** The sail must deploy after years of storage in a stowed state, often as the last act of a spacecraft that may already be failing. Its deployment mechanism counts in the disposal success probability just as burns do.
- **Collision cross-section.** A large sail increases the area exposed to collision during the decay, which a debris assessment must weigh against the shorter time in orbit.

**A sail alone under the 2026 ISED decision.** Decision D15 ties propulsion to altitude: a satellite whose apogee is above 600 km carries propulsion able to perform collision avoidance and de-orbit (Table 15.1; the wording is marked there as to be confirmed against the decision text). On that reading a drag sail alone can meet the Canadian rule only where the apogee is at or below 600 km. There the applicant still has to show D10's five years and D11's 90 % with the sail in the argument: its deployment reliability after years in storage, its effective area while tumbling, and the larger cross-section it presents to D6's collision-probability limit during the decay. Above 600 km a sail can shorten the decay, but it does not supply the thruster that D15 asks for. CanX-7, which deployed its sails from about 700 km, is the benchmark for the sail model in section 15.6.1; a satellite proposed today for that orbit under a Canadian licence would need propulsion as well, or a waiver agreed with ISED `[ASSUMPTION: the research for this edition records case-by-case waivers as Decision D20; L1 Table 12.2 stops at D19, so the waiver route is to be confirmed against the decision text]`. The updated conditions bind satellites launched from 2028 (D19), so an earlier satellite is held to the conditions of its own licence. EOSAT-1 flies below the boundary. Its thruster is a design choice that the licence does not require, and the sail of Worked example 15.3 would be admissible on altitude grounds. Whether a particular device counts as propulsion for D15 is a question for ISED, to be put in writing.

**Worked example 15.3 — A what-if drag sail on EOSAT-1.**

*Inputs.* A sail of 2.0 m² in 0.3U at 0.25 kg, an ARTICA-class unit [EXTENSION X7, from SST-SOA-13]; EOSAT-1 at end of mission, 12.0 kg dry plus the sail, 12.25 kg; body area 0.070 m² (`prop.yaml`, B = 77.9 kg/m²); $C_D$ = 2.2; effective sail area 0.38, 0.5 or 1.0 times the deployed area; deployment at 513 km at the end of the active phase; circular decay to 150 km with the scenarios of section 15.3.2.

*Method.* Circular decay $da/dt = -\rho\sqrt{\mu a}/B$ with $B = m/(C_D A_{eff})$; bisection on sail area for a five-year lifetime.

*Result.* Table 15.5. With the tumbling factor of 0.5 the sail brings EOSAT-1 down in 0.33 to 1.95 years across the scenarios, inside five years in all of them including the sustained F10.7 = 70 bound. The sail area needed for five years with the tumbling factor is 0.26 m² at the configuration's solar minimum, 0.50 m² in the weak-cycle forecast and 0.70 m² in the sustained-minimum bound.

**Table 15.5** — EOSAT-1 lifetime from 513 km with a 2.0 m² sail, by effective-area factor and scenario (years).

| Effective area | B (kg/m²) | Exponential, mean | Exponential, 0.35 × mean | NRLMSIS, cycle forecast | NRLMSIS, F10.7 = 70 |
|---|---|---|---|---|---|
| No sail, 0.070 m² | 79.5 | 5.06 | 14.44 | 8.76 (nominal), 15.42 (weak) | – |
| 0.38 × 2.0 + 0.070 = 0.83 m² | 6.71 | 0.43 | 1.22 | 1.95 | 2.52 |
| 0.5 × 2.0 + 0.070 = 1.07 m² | 5.20 | 0.33 | 0.94 | 1.44 | 1.95 |
| 1.0 × 2.0 + 0.070 = 2.07 m² | 2.69 | 0.17 | 0.49 | 0.67 | 1.01 |

*[Source: `analysis/ch15_sail_sizing.py`]*

*Sanity check.* Lifetime scales roughly with B at fixed density history: from no sail to the 0.5 factor, B falls by a factor of 15.3 and the exponential-mean lifetime by 15.3. With a sail the weak- and nominal-cycle cases give the same lifetime, because the decay is complete before the two forecasts diverge in 2030.9.

Figure 15.2 plots lifetime against sail area.

![Figure 15.2](figures/out/fig_s5_15_2_sail.png)

**Figure 15.2** — EOSAT-1 lifetime from 513 km against deployed sail area, with the effective area taken as half the sail plus the 0.070 m² body, for four density scenarios.

*[Source: `figures/scripts/fig_s5_15_2_sail.py`; data from `analysis/ch15_sail_sizing.py`]*

The comparison with the propulsive disposal is in Table 15.6. The sail is less sensitive to the density model, since even a quarter of its area meets five years at the configuration's solar minimum, and it needs no attitude control or propellant reserve. It loses on accommodation: EOSAT-1's 6U layout has no free 0.3U, so the sail would replace something, and on collision cross-section during the decay. The propulsive disposal keeps the spacecraft's options open until late in life, since the same propellant serves collision avoidance until the disposal begins and, with iodine, during and after it.

**Table 15.6** — Propulsive disposal and drag sail for EOSAT-1.

| Criterion | Propulsive, 513 × 390 km | Drag sail, 2 m² (what-if) |
|---|---|---|
| Resource | 35.60 m/s as 459 arcs over 30 days; 38.5 g of iodine for thrust, about 98 g with start and cool-down losses (Chapter 10) | 0.25 kg, 0.3U (not available in the layout) |
| Residual lifetime, configuration's solar minimum | 4.18 years | 0.94 years (factor 0.5) |
| Residual lifetime, weak-cycle forecast | 5.20 years | 1.44 years |
| Needs at end of life | working AOCS in the yawed attitude for a month, power for 60 W arcs, one neutraliser, daily commanding | one deployment command or timer |
| Failure modes | permanent propulsion failure (both neutralisers, grid short, power unit) or platform failure during the campaign | sail fails to deploy or tears |
| Collision cross-section during decay | unchanged | about 15 times larger |
| Other uses | collision avoidance and drag make-up until disposal | none |

*[Source: `analysis/ch15_disposal.py`, `analysis/ch15_sail_sizing.py`, `analysis/ch10_budget.py`]*

---

## 15.5 Passivation of propulsion systems

Passivation removes the stored energy that could break a spacecraft up after its mission: residual propellant and pressurant, charged batteries, spinning wheels. The IADC guidelines require it at the end of the mission, naming propellant and pressurised systems [IADC-2025, §5.2.1], and ISO 24113 carries the same requirement into ECSS projects [ECSS-U-AS-10]. For a pressurised chemical system the steps are:

1. **Deplete the propellant** by firing to depletion, usually as the last disposal burns, so that the propellant contributes to the disposal.
2. **Vent the pressurant** to a low residual pressure, through a dedicated vent valve or through the thruster once the liquid has gone.
3. **Leave the valves open or vented** so that no volume stays sealed at pressure, and make sure that heating in sunlight cannot re-pressurise a closed volume.
4. **Inhibit further commanding** of the propulsion system, so that a software fault cannot re-arm it.

EOSAT-1's iodine thruster stores no pressure and no chemical energy that could fragment the spacecraft. Its passivation is a matter of switching it off and keeping it off: the reservoir heater off, so that the iodine cools and the orifice closes with deposited iodine [RAFALSKYI-2021]; the power unit and the EPS `prop` line off; and the ground inhibit latched, so that no command or software fault can restart the warm-up. The residual iodine, 19 g by design and more if the campaign ends with propellant left, stays solid in the porous matrix. At 50 °C, warmer than the unit's operating limit allows, its vapour pressure is 0.28 kPa from the `prop.yaml` fit (Chapter 14, Table 14.3), against the 0.69 MPa at which ECSS-E-ST-32-02C starts to call hardware a pressure vessel [ECSS-E-32-02, §3.2.36]. Depletion would not help: iodine burnt in arcs below 390 km lowers the perigee further, which helps the disposal, but the residual in the matrix cannot be fired. O1's NOM-014 card switches off the reservoir heater and the line, latches the propulsion inhibit, then spins down the wheels, switches off the battery charge regulator and silences the transmitters (`sim/docs/PROPULSION_GUIDE.md`). The battery and the wheels remain the stored-energy items that the passivation has to address.

The former monopropellant module shows why the change mattered here. Section 13.6.1 showed that in an isothermal blowdown the gas's stored energy is constant: at depletion the nitrogen would have held 1306 J at 9.33 bar (0.933 MPa) in 560 cm³, the same energy as at loading. ECSS-E-ST-32-02C classifies pressurised hardware as a pressure vessel if it stores 19 310 J or more, or if its pressure is at least 0.69 MPa [ECSS-E-32-02, §3.2.36]. That tank was below the energy threshold and above the pressure threshold, so at the end of its life it would still have been a pressure vessel in the standard's sense, at 9.33 bar for as long as the spacecraft stayed in orbit.

**Design-review finding S5-DR-13 (closed with the change of baseline; kept as a worked finding). The former blowdown tank could not be passivated as designed.**

*Observation.* The former module had no gas-side vent. With the diaphragm assumed in Chapter 13 [EXTENSION X8], the diaphragm sealed the gas from the outlet once the liquid was gone, so firing to depletion left the full pressurant charge in the tank.

*Analysis.* At depletion the gas would be at 9.33 bar in 560 cm³ and store 1306 J; its pressure is above the 0.69 MPa pressure-vessel threshold of ECSS-E-ST-32-02C (`analysis/ch15_disposal.py`, key `former`). The tank would also warm and cool with each orbit for the years of residual life.

*Consequence.* The disposal plan did not meet the passivation requirement of [IADC-2025, §5.2.1] for the pressurant system, and the licence application would have had to justify the residual pressure.

*Options.* (a) Add a gas-side vent valve with its own inhibit, operated as the last step of NOM-014; this adds a component and a leak path. (b) Use a surface-tension propellant management device instead of a diaphragm, so that once the liquid is gone the gas follows it through the open valves and thruster; Chapter 13 (§13.7) notes that this does not avoid the controlled-goods entry. (c) Keep the design and justify the residual: low stored energy (6.8 % of the energy threshold), a leak-before-burst tank qualified for the residual-life temperature cycles. *Owner:* S5, with L2, *Space Sustainability*, and L1 for the licence. *Status:* closed on 4 December 2026; the iodine unit has no pressure vessel or pressurant.

---

## 15.6 Compliance tools

A licence application quotes a lifetime from a recognised tool. NASA's Debris Assessment Software (DAS 3.2.7) implements the NASA-STD-8719.14C checks, including the post-mission orbital lifetime, and is available under a usage agreement [DAS]. ESA's DRAMA suite, available through the Space Debris User Portal after registration, provides lifetime and compliance analysis for ESA projects [ESA-SDUP]. Both should be run with the same inputs as the design team's own analysis, and differences explained.

This book's lifetime analysis uses its own scripts and the `spacecdf-common` disposal module, standing in for `tools/lifetime`, which TOOLS.md proposes as the shared C2O tool for S5, D3 and L2 and which does not exist yet. Section 15.6.1 records the benchmark that tool will carry, and Appendix C lists it with the others. The spread across density models in Table 15.2 (1.46 to 6.59 years for the same orbit) is larger than any difference between well-implemented tools, which is why the scenario and model must be stated with every lifetime.

### 15.6.1 Benchmark: CanX-7

**Worked example 15.4 — CanX-7 lifetime as a validation case.**

*Inputs.* CanX-7: 3.6 kg, sail about 4 m², deployment in May 2017 from about 700 km in a Sun-synchronous orbit, re-entry in April 2022 [SST-SOA-13], an observed lifetime of 4.92 years; bus area 0.05 m²; $C_D$ = 2.2; NRLMSIS 2.1 global-mean density with the cycle-24/25 F10.7 of the `spacecdf-common` model (82 at deployment, falling to 66 at the minimum of late 2019); start altitude 690, 700 and 710 km to cover "about 700 km"; effective-area factors 0.38 and 0.5.

*Method.* Circular decay to 150 km with `spacecdf-common`'s `decay_lifetime_years`.

*Result.* With the factor 0.38 the predicted lifetimes are 4.76, 4.91 and 5.04 years from 690, 700 and 710 km, against 4.92 years observed. With the tumbling factor 0.5 they are 4.39, 4.57 and 4.73 years.

*Sanity check, and what it does not show.* The 0.38 factor was calibrated on this same re-entry (with 3.75 kg in the module's docstring against the survey's 3.6 kg), so its agreement reproduces the calibration case and does not test the model. The independent result is the tumbling factor's prediction, which falls 4 to 11 % short of the observation, a reasonable agreement for a single flight with an uncertain start altitude and attitude history. A proper validation set for `tools/lifetime` needs several re-entries with independent attitude data; the survey's table lists candidates.

*[Source: `analysis/ch15_sail_sizing.py`]*

---

## 15.7 EOSAT-1's disposal

EOSAT-1's disposal, as designed, is a perigee-lowering to 390 km: 34.32 m/s impulsive, flown as 459 retrograde arcs of 20 minutes over 30.1 days with the arc centre following the apogee, 35.60 m/s in all, after the two-year active phase, followed by passivation (NOM-014, O1 Chapter 19). Its residual lifetime is 1.5 years at mean activity and 4.2 years at the configuration's solar minimum, inside the five-year limit of ISED Decision D10 and the FCC rule. The analysis of this chapter adds qualifications that a licence application and the disposal card must carry.

1. **Model and scenario.** With NRLMSIS 2.1 and the solar-cycle forecast the residual lifetime is 4.94 to 5.20 years, at or over the limit (S5-DR-12). The iodine thruster can buy the margin back for about 18 arcs (385 km) or 113 arcs (360 km); the analysis must be re-run at the end of the active phase in any case.
2. **Executability.** The campaign needs a month of daily operations, the yawed attitude held for each arc (finding S5-DR-17, Chapter 9), and 459 thruster starts after the 389 of the active phase, inside the 1272-cycle life the verification plan requires (S5-DR-16, Chapter 16). The momentum problem of the former six-burn plan (S5-DR-10) does not arise: each arc stores 4.8 mN m s in the wheels.
3. **Passivation.** No pressure vessel or pressurant; heater, power unit and line off, inhibit latched; residual iodine solid. The battery and wheels remain to be passivated.
4. **Drag area.** If the geometric drag area of finding S5-DR-04 (Chapters 5 and 10) is right, B is 21.3 kg/m² and EOSAT-1's natural lifetime from 513 km at launch is 1.35 years at mean activity, 3.87 years at the configuration's solar minimum and 3.30 years in the cycle forecast, and 7.99 years only in the sustained-minimum bound (Chapter 5). With iodine the two-year mission can hold 513 km on its propellant (Chapter 10, option B), at the cost of about 1450 starts; if altitude were held to the end of the active phase and the spacecraft then left to decay, its residual lifetime from August 2028 would be 4.82 to 5.49 years across the cycle-26 scenarios (Chapter 5), marginal against the rule, so a shorter disposal campaign would still be needed. The disposal design depends on the ruling on that finding as much as on anything in this chapter.

The FCC's definition of end of mission adds a timing point for EOSAT-1. The spacecraft keeps collision-avoidance capability throughout the campaign and, with iodine left over, after it; its mission in the FCC's sense ends when it is passivated at the end of the campaign, about 2028.72 in the plan, and the five-year period runs to about 2033.72 (Problem 15.3).

![Figure 15.3](figures/out/fig_s5_15_3_rules.png)

**Figure 15.3** — EOSAT-1's disposal timeline against the five-year rule of the FCC and ISED and the IADC's 25-year upper bound, with the residual lifetime of the 513 × 390 km disposal orbit in three density scenarios (Table 15.2).

*[Source: `figures/scripts/fig_s5_15_3_rules.py`; values from `analysis/ch15_disposal.py`]*

---

## Verification note

The disposal Δv is verified by two routes (vis-viva and its linearisation) and by the integration of the post-burn orbit in Chapter 1's baseline check (NUMBERS H4a); the arc efficiency that turns it into 35.60 m/s is verified by integration in Chapter 9. The residual-lifetime integrator is verified by reproducing the configuration's figures and Chapter 5's, and by its circular limit. The NRLMSIS results inherit the verification of Chapter 5 against an independent pymsis run. The drag-sail model is a reproduction of one flight with a calibrated factor; its independent check is the tumbling-plate factor, which agrees with CanX-7 to within 11 %. A licence application adds a run of DAS or DRAMA with the same inputs. The success-probability figures rest on assumed platform and propulsion reliabilities that D4's reliability analysis replaces. Passivation of the iodine unit is verified by design review of the switch-off sequence and, at the end of the mission, by telemetry showing the reservoir temperature (0x0B04) falling to the module temperature and the line off (Chapter 16).

## Summary

The IADC guidelines limit LEO post-mission lifetime to 25 years and ask for a 90 % disposal success probability; the FCC and ISED limit it to five years after the end of the mission, ISED's Decision D11 makes the 90 % a Canadian application requirement for each satellite, and the FCC ties the end of the mission to the loss of collision-avoidance capability. EOSAT-1's disposal lowers the perigee from 513 to 390 km, 34.32 m/s impulsive, flown by its iodine thruster as 459 arcs of 20 minutes over 30 days (35.60 m/s), leaving a residual lifetime of 1.46 to 4.18 years with the configuration's exponential atmosphere, but 4.94 to 5.20 years with NRLMSIS 2.1 and the solar-cycle forecast from the end of the active phase, so the five-year margin depends on the model (S5-DR-12); 18 more arcs to 385 km buy it back. With a platform reliability of 0.95 the propulsion system must survive the 723-hour campaign with probability 0.947, and five sixths of the campaign do not meet five years in the scenarios that matter, so an interrupted campaign has to be resumed. A 2 m² drag sail would bring EOSAT-1 down in 0.33 to 1.95 years in every scenario, but needs a 0.3U that the layout does not have. Under ISED's Decision D15, as read for this edition and still to be confirmed against the decision text, a sail alone is a disposal means only for an apogee at or below 600 km, because above it the licence asks for propulsion. The CanX-7 re-entry is reproduced to within 11 % by a tumbling-plate sail model. The iodine unit is passivated by switching off its heater, power unit and line and latching the inhibit; its residual iodine stays solid at a vapour pressure of a fraction of a kilopascal. The former monopropellant tank would have kept 9.33 bar and 1306 J of pressurant with no way to vent it (S5-DR-13, closed). If the geometric drag area is confirmed, natural decay comes close to the five-year limit on its own, and the disposal design changes.

## Problems

**15.1** *Disposal Δv.* Compute the perigee-lowering Δv from a 513 km circular orbit to perigees of 350, 390 and 420 km.

**15.2** *Lifetime band.* From Table 15.2, give the range of EOSAT-1's residual lifetime after disposal across the six scenarios, and say which scenario you would quote in a licence application and why.

**15.3** *End of mission.* Using the FCC's definition, when does EOSAT-1's mission end, and by when must it re-enter, if the 30.1-day disposal campaign starts at 2028.63 and passivation follows it?

**15.4** *Sail sizing.* A 4.0 kg 3U at 600 km, with a body area of 0.03 m², must re-enter within five years of 2030.0 in the weak-cycle forecast. What deployed sail area does it need with a tumbling factor of 0.5? What is its natural lifetime?

**15.5** *Disposal reliability.* (a) Former baseline: with a platform reliability of 0.95 and a per-burn success of 0.99, compare the disposal success probability of a three-burn and a six-burn disposal against the 90 % requirement. (b) Iodine baseline: with the same platform reliability, what reliability must the propulsion system have over the 723-hour campaign, and what constant failure rate does that allow?

**15.6** *Passivation.* List the passivation steps for EOSAT-1's iodine thruster and state the residual iodine and its vapour pressure at 50 °C. For the former module, state the energy and pressure left in the tank if the pressurant was not vented.

**15.7** *Model spread.* By what factor does the sustained F10.7 = 70 NRLMSIS case exceed the configuration's solar-minimum case for the 513 × 390 km orbit? What does that say about quoting one lifetime?

**15.8** *Sail or burn for a 3U.* A 4.0 kg 3U at 550 km could either lower its perigee to 390 km or carry a sail. Compute the Δv of the burn and the sail area for five years in the weak-cycle forecast from 2030.0 (factor 0.5, body 0.03 m²).

**15.9** *The reserve policy.* `prop.yaml` keeps 40 m/s for disposal from mid-mission, the arc-flown disposal Δv plus 10 % rounded up. Check the figure, and compute the policy value, in m/s and in arcs, if the disposal were redesigned for the weak-cycle forecast of Table 15.3. What did the former policy of 38 m/s rest on?

## Answers

**15.1** 45.65, 34.32 and 25.88 m/s.

**15.2** 1.46 to 6.59 years. A licence application should quote the forecast-driven NRLMSIS case (4.94 to 5.20 years) as the design case, with the configuration's cases and the sustained-minimum bound shown as sensitivity, and state the model and solar scenario.

**15.3** The mission ends with passivation at the end of the campaign, when collision-avoidance capability is given up: about 2028.63 + 30.1/365.25 = 2028.72. Re-entry by about 2033.72.

**15.4** 0.56 m²; natural lifetime 46 years.

**15.5** (a) Three burns 0.922; six burns 0.894, below 0.90. (b) 0.947; $\lambda \leq 7.5 \times 10^{-5}$ per hour.

**15.6** Reservoir heater off; power unit and `prop` line off; propulsion inhibit latched; wheels and battery passivated as for any spacecraft. Residual 19 g of solid iodine at 0.28 kPa. Former module: unvented 1306 J at 9.33 bar.

**15.7** 1.58. A single lifetime without its model and solar scenario is not a meaningful compliance statement.

**15.8** 44.43 m/s; 0.21 m².

**15.9** 35.60 × 1.1 = 39.16 m/s, rounded up to 40; weak-cycle design 37.02 × 1.1 = 40.72 m/s and 525 arcs. The former 38 m/s was the impulsive 34.32 m/s plus 10 % (37.75 m/s), rounded up.

*[Source: `analysis/ch15_problems.py`]*

## References

- [DAS] NASA Orbital Debris Program Office, *Debris Assessment Software* 3.2.7, 2026.
- [EOSAT1-IODINE] *EOSAT-1 propulsion baseline: iodine gridded-ion thruster*, design note, `docs/compliance/EOSAT1_IODINE_BASELINE.md`, 4 December 2026.
- [ECSS-E-32-02] ECSS, *Structural design and verification of pressurized hardware*, ECSS-E-ST-32-02C Rev.2, 15 October 2025.
- [ECSS-U-AS-10] ECSS, *Adoption Notice of ISO 24113: Space systems — Space debris mitigation requirements*, ECSS-U-AS-10C Rev.2, 9 February 2024.
- [ESA-SDUP] ESA, *Space Debris User Portal* (DRAMA, MASTER, DISCOSweb).
- [ESA-SER-2025] ESA Space Debris Office, *ESA Space Environment Report 2025*, 1 April 2025.
- [ESA-ZDC] ESA, *The Zero Debris Charter*, 1 November 2023.
- [FCC-22-74] FCC, *Space Innovation; Mitigation of Orbital Debris in the New Space Age*, Second Report and Order, FCC 22-74, 29 September 2022.
- [RAFALSKYI-2021] Rafalskyi, D. et al., "In-orbit demonstration of an iodine electric propulsion system", *Nature* 599, 411–415, 2021, DOI 10.1038/s41586-021-04015-y (open access).
- [IADC-2025] IADC, *IADC Space Debris Mitigation Guidelines*, IADC-02-01 Rev. 4, January 2025 (UN A/AC.105/C.1/2025/CRP.9).
- [ISED-SMSE-009-26] ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation*, SMSE-009-26, April 2026.
- [MSIS-2.1] Emmert, J. T. et al., "NRLMSIS 2.1: An empirical model of nitric oxide incorporated into MSIS", *J. Geophys. Res.: Space Physics* 127, e2022JA030896, 2022.
- [NASA-STD-8719.14] NASA, *Process for Limiting Orbital Debris*, NASA-STD-8719.14C, 5 November 2021.
- [SST-SOA-13] NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 13 "Deorbit Systems", 2026.
- L1, *Space Law, Licensing and Export Control*, Chapter 12 (Table 12.2, the decisions of SMSE-009-26 as requirements).
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `orbit.yaml`; `sim/docs/PROPULSION_GUIDE.md`; `design/packages/spacecdf-common/src/spacecdf_common/physics/disposal.py` (MIT).
