# Chapter 15 — End of life: disposal rules, propulsive disposal and drag sails

Part V brings the spacecraft to the end of its life and the propulsion system to the end of its verification. Every satellite in low Earth orbit will re-enter in the end; the questions a licensing authority asks are how soon, how reliably, and in what state the spacecraft is left until then. The answers are engineering products: a disposal manoeuvre and its Δv, a residual-lifetime analysis across the range of solar activity, a reliability estimate for the disposal, and a passivation plan for everything on board that stores energy. This chapter states the rules that set the targets, compares the ways of meeting them in low orbit, designs EOSAT-1's perigee-lowering disposal and tests it against five density scenarios, sizes a drag sail as the passive alternative, checks the lifetime model against the flight of CanX-7, and plans the passivation of the propulsion system. O1 Chapter 19 holds the disposal cards that fly the result (NOM-014); this chapter is the engineering behind them. Two design-review findings emerge: the 390 km disposal perigee has no margin against the solar-cycle forecast, and the blowdown tank cannot be passivated as designed. Every number is computed by `analysis/ch15_disposal.py`, `analysis/ch15_disposal_scan.py`, `analysis/ch15_sail_sizing.py` and `analysis/ch15_problems.py` and recorded in `analysis/NUMBERS_ch15.md`.

## Learning outcomes

After working through this chapter you will be able to:

1. State the LEO disposal requirements of the IADC guidelines, ISO 24113 as adopted by ECSS, the FCC and ISED, and their definitions of end of mission.
2. Design a perigee-lowering disposal and verify its residual lifetime across solar-activity scenarios and density models.
3. Size a drag sail for a lifetime target and compare it with a propulsive disposal.
4. Plan the passivation of a propulsion and pressurant system.
5. Prepare the disposal analysis for a licence application, including the disposal success probability.

---

## 15.1 The rules

Several sets of rules apply to a Canadian-licensed small satellite in low orbit like EOSAT-1, and another to US civil missions.

**IADC.** The Inter-Agency Space Debris Coordination Committee's guidelines, revised in January 2025, ask that a spacecraft in the LEO protected region be removed at the end of its mission with an orbital lifetime "as short as practicable", and in any case no longer than 25 years, and that the probability of successful disposal be at least 90 %, with 99 % as a goal [IADC-2025, §5.3.2]. They also require the passivation of stored energy at the end of the mission, naming propellants and pressurised systems among the sources to be depleted or made safe [IADC-2025, §5.2.1].

**ISO 24113 and ECSS.** ECSS adopts ISO 24113, the international debris-mitigation standard, through the adoption notice ECSS-U-AS-10C Rev.2 [ECSS-U-AS-10]. A European project applies the disposal and passivation requirements of ISO 24113 with the ECSS modifications listed in that notice.

**FCC.** The US Federal Communications Commission's Second Report and Order of September 2022 shortened the post-mission disposal period for LEO space stations it authorises to five years, for satellites launched after 29 September 2024, in 47 CFR §25.283(e) [FCC-22-74]. The order ties the end of the mission to the point at which the operator can no longer perform collision avoidance, so a spacecraft that keeps its propellant for avoidance has not ended its mission while it can still use it.

**ISED.** Innovation, Science and Economic Development Canada's decision of April 2026 adopts the same five-year limit for LEO: a spacecraft must de-orbit no later than five years after the end of its operational life (Decision D10), while 25 years remains the limit for MEO and HEO (D13) [ISED-SMSE-009-26]. EOSAT-1 is the Canadian-licensed case, so five years from the end of operations is its target.

**NASA.** NASA-STD-8719.14C sets the process for US civil missions: disposal, passivation, casualty risk from re-entering debris, and the analysis that NASA's Debris Assessment Software implements [NASA-STD-8719.14; DAS].

The rules agree on structure and differ in numbers. The five-year limit of the FCC and ISED is the binding one for EOSAT-1, and the IADC's 90 % success probability is the reliability requirement. ESA's Zero Debris Charter sets a direction beyond them, towards leaving no debris in orbit by 2030 [ESA-ZDC]. The context is set out in ESA's annual environment report: around 550 km, the altitude band where EOSAT-1 flies, the number of debris objects able to cause a catastrophic collision is now comparable to the number of active satellites [ESA-SER-2025]. Section 15.7 places EOSAT-1's own timeline against them.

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

For a small change, the linearised form $\Delta v \approx v\,\Delta r/(4a)$ gives a hand check. Several burns at the same orbital position add, because each lowers the perigee further while the apogee stays at the burn point. Chapter 9 treated the burns as finite arcs and found the gravity losses negligible, and noted that the line of apsides drifts at −3.60°/day, so each burn must be retimed to the current apogee.

### 15.3.2 Residual lifetime of an eccentric orbit

After the burn, drag acts mainly near perigee. It lowers the apogee orbit by orbit while the perigee falls more slowly, so the orbit circularises as it decays. The orbit-averaged Gauss equations for a tangential drag acceleration $a_t = -\rho v^2/(2B)$ are

$$\frac{da}{dt} = \left\langle \frac{2a^2 v}{\mu}\,a_t \right\rangle, \qquad \frac{de}{dt} = \left\langle \frac{2(e + \cos\nu)}{v}\,a_t \right\rangle$$

averaged over the mean anomaly, and integrating them until the perigee reaches 120 km gives the residual lifetime. The average must be taken over mean anomaly, which is uniform in time, by weighting each point by $(1 - e\cos E)$ when sampling in eccentric anomaly. Chapter 5 derived these and the density models; this chapter uses the same integrator, extended to densities that vary with time.

The density model is the dominant uncertainty, as Chapter 5 showed. This chapter carries five scenarios side by side:

1. the configuration's exponential (CIRA-72-based) atmosphere at mean activity, which `prop.yaml` used to size the disposal;
2. the same at 0.35 times mean density, the configuration's solar-minimum case;
3. NRLMSIS 2.1 global-mean density [MSIS-2.1] at a constant F10.7 of 140;
4. NRLMSIS 2.1 at a sustained F10.7 of 70, an upper bound on lifetime since a solar minimum does not last for decades;
5. NRLMSIS 2.1 driven by the NOAA cycle-25 prediction and a cycle 26 of nominal or weak amplitude, from the end of the active phase.

Scenarios 3 to 5 use the NRLMSIS 2.1 global-mean tabulation and the solar-cycle model of the MIT-licensed `spacecdf-common` disposal module, the same functions Chapter 5 used.

**Worked example 15.1 — EOSAT-1's disposal and its residual lifetime.**

*Inputs.* $r_1 = R_E$ + 513 km, target perigee 390 km (`prop.yaml`, with its altitude convention, Chapter 1); B = 77.9 kg/m² (`prop.yaml`); end of the active phase 2028.63, two years after the `orbit.yaml` epoch of 2026-08-20; stop altitude 120 km; the five scenarios above.

*Method.* Δv by vis-viva and by the linearised form; residual lifetime by the orbit-averaged Gauss equations with a step that limits the change in $a$ to 400 m and is at most two days.

*Result.* The disposal Δv is 34.32 m/s, six burns of 5.720 m/s; the linearised form gives 33.94 m/s. Table 15.1 gives the residual lifetime of the 513 × 390 km orbit, and the natural lifetime from 513 km for comparison.

**Table 15.1** — EOSAT-1 residual lifetime after disposal to 513 × 390 km, and natural lifetime from 513 km, B = 77.9 kg/m².

| Scenario | 513 × 390 km (years) | 513 km circular (years) | Within 5 years after disposal |
|---|---|---|---|
| Exponential, mean activity | 1.46 | 4.96 | yes |
| Exponential, 0.35 × mean (configuration's solar minimum) | 4.18 | 14.16 | yes |
| NRLMSIS 2.1, F10.7 = 140 | 1.68 | 5.45 | yes |
| NRLMSIS 2.1, cycle 25 + nominal cycle 26, from 2028.63 | 4.94 | 8.62 | yes, by 0.06 years |
| NRLMSIS 2.1, cycle 25 + weak cycle 26, from 2028.63 | 5.20 | 15.04 | no |
| NRLMSIS 2.1, F10.7 = 70 sustained (bound) | 6.59 | 29.25 | no |

*[Source: `analysis/ch15_disposal.py`]*

*Sanity check.* The configuration's method reproduces `prop.yaml`'s residual lifetimes of 1.5 and 4.2 years and Chapter 5's 1.46 and 4.17 years. Setting the target perigee to 513 km in the eccentric integrator returns the circular lifetimes of Chapter 5 (4.96 against 4.95 years, 14.16 against 14.15 years), a limiting-case check on the averaging. The linearised Δv is 1.1 % low, as NUMBERS H4a records. `prop.yaml` quotes 7.2 years for the sustained F10.7 = 70 case; this book obtains 6.59 years, consistent with the discrepancy Chapter 5 found in the configuration's NRLMSIS cross-check, whose averaging and Ap are not stated.

Figure 15.1 extends the table to other target perigees.

![Figure 15.1](figures/out/fig_s5_15_1_disposal.png)

**Figure 15.1** — Left: disposal Δv from a 513 km circular orbit against target perigee. Right: residual lifetime of the resulting orbit (apogee 513 km) for five density scenarios, with the five-year limit.

*[Source: `figures/scripts/fig_s5_15_1_disposal.py`; data from `analysis/ch15_disposal_scan.py`]*

Table 15.2 inverts the problem: the perigee each scenario needs for five years, and its Δv.

**Table 15.2** — Target perigee for a five-year residual lifetime, and the disposal Δv, by scenario.

| Scenario | Perigee for 5 years (km) | Δv (m/s) |
|---|---|---|
| Exponential, mean | none needed (natural 4.96 years) | 0 |
| Exponential, 0.35 × mean | 405.7 | 29.90 |
| NRLMSIS 2.1, F10.7 = 140 | 502.4 | 2.93 |
| NRLMSIS 2.1, cycle 25 + nominal 26 | 392.1 | 33.74 |
| NRLMSIS 2.1, cycle 25 + weak 26 | 385.2 | 35.68 |
| NRLMSIS 2.1, F10.7 = 70 sustained | 371.6 | 39.51 |

*[Source: `analysis/ch15_disposal.py`]*

`prop.yaml` states that 405 km and 30.1 m/s meet five years at solar minimum and that 390 km gives about 20 % margin, both with the configuration's scaling, which this book reproduces (405.7 km, 29.90 m/s). With NRLMSIS driven by the solar-cycle forecast, the margin disappears.

**Design-review finding S5-DR-12. The 390 km disposal perigee has no margin against the solar-cycle forecast.**

*Observation.* The disposal was sized with the configuration's exponential atmosphere scaled to 0.35 times mean density as "solar minimum", which gives 4.18 years and a 20 % margin.

*Analysis.* Worked example 15.1: with NRLMSIS 2.1 and the NOAA cycle-25 prediction, the residual lifetime from the end of the active phase is 4.94 years for a nominal cycle 26 and 5.20 years for a weak one. A disposal in late 2028 decays through the cycle-25/26 minimum, so the weak-cycle case is credible. Meeting five years in that case needs a 385.2 km perigee and 35.68 m/s, 1.36 m/s more than budgeted.

*Consequence.* The extra 1.36 m/s, carried through the budget's 5 % margin and 10 % reserve, is 1.57 m/s against the +1.6 m/s blowdown margin of Chapter 10, which it consumes; with the unusable 5 g of finding S5-DR-08 it does not close. The reserve policy of `prop.yaml` (keep 38 m/s for disposal from mid-mission) would rise to 39.3 m/s.

*Options.* (a) Lower the target perigee to 385 km and raise the reserve to 39.3 m/s, accepting a shorter active phase if drag make-up runs above the design case. (b) Keep 390 km and declare the scenario and model in the licence application, with a commitment to re-run the analysis at the end of the active phase against the current forecast and lower the perigee if propellant allows. (c) Time the end of the active phase so that the disposal orbit decays through solar maximum, which is an operations constraint the mission may not accept. Note also that if the geometric drag area of finding S5-DR-04 is confirmed, every lifetime here shortens by a factor of about 3.7, which removes this finding and changes the disposal design altogether (section 15.7). *Owner:* S5, with L1 for the licence and O1 for NOM-014.

### 15.3.3 Reliability: disposal success probability of at least 90 %

The IADC guidelines ask for a disposal success probability of at least 90 % [IADC-2025, §5.3.2], and the ISED decision applies a similar test. For a propulsive disposal, success needs the spacecraft to be alive and commandable at the end of its mission, and every burn of the disposal to be executed. If the platform's reliability to the end of the mission is $R_p$ and each of $n$ burns succeeds independently with probability $p_b$, then

$$P_{disposal} = R_p\, p_b^{\,n}$$

so each burn must succeed with probability at least $(0.90/R_p)^{1/n}$. Splitting the disposal into more burns makes each one smaller and safer for the attitude system, but multiplies the chances of failure.

**Worked example 15.2 — Partial disposal and the success probability.**

*Inputs.* Six burns of 5.720 m/s at the apogee (Worked example 15.1); platform reliability at end of mission 1.0, 0.98, 0.95 and 0.92 [ASSUMPTION: values for illustration; D4 owns the reliability analysis]; per-burn success 0.995 for one case [ASSUMPTION].

*Method.* The perigee after $k$ burns from vis-viva; the residual lifetime of each partial orbit with the integrator of Worked example 15.1; the required per-burn success from the formula above.

*Result.* Table 15.3 shows what each completed burn buys. With a platform reliability of 0.95, each burn must succeed with probability 0.9910 or better; with 0.92, 0.9963. With 0.95 and 0.995 per burn, the disposal succeeds with probability 0.922.

**Table 15.3** — Perigee and residual lifetime after $k$ of the six disposal burns.

| Burns completed | Perigee (km) | Exponential, mean (years) | Exponential, 0.35 × mean (years) | NRLMSIS, nominal cycle (years) |
|---|---|---|---|---|
| 0 | 513.0 | 4.96 | 14.16 | 8.62 |
| 1 | 492.3 | 4.15 | 11.84 | 7.75 |
| 2 | 471.7 | 3.44 | 9.82 | 7.10 |
| 3 | 451.2 | 2.82 | 8.06 | 6.55 |
| 4 | 430.7 | 2.30 | 6.55 | 6.04 |
| 5 | 410.3 | 1.84 | 5.26 | 5.52 |
| 6 | 390.0 | 1.46 | 4.18 | 4.94 |

*[Source: `analysis/ch15_disposal.py`]*

*Sanity check.* The per-burn requirement for $R_p$ = 1 is $0.9^{1/6}$ = 0.98259, the case in which only the burns can fail. The six-burn perigee reproduces 390.0 km.

Table 15.3 shows that the disposal has no graceful degradation in the scenarios that matter: five of six burns leave a lifetime above five years in both the solar-minimum and the forecast cases. A disposal plan should therefore fly the burns as early as the mission allows once the decision is made, keep a reserve for a repeat of a failed burn, and include the momentum management that finding S5-DR-10 shows each burn needs, because a burn aborted by a saturated wheel counts as a failed burn and a second abort latches the propulsion inhibit.

---

## 15.4 Drag sails and passive devices

A drag sail raises the area-to-mass ratio without propellant. NASA's small-spacecraft survey lists the drag sails flown to date, with their areas, masses and outcomes: CanX-7, a 3.6 kg 3U with about 4 m² of sail deployed in May 2017 from about 700 km, re-entered in April 2022; InflateSail, 3.2 kg with about 10 m², re-entered within 72 days; and others including NanoSail-D2, Icarus, ARTICA, dragNET and Exo-Brake [SST-SOA-13]. The survey's table is the reference for mass, area and maturity in a trade.

A sail's lifetime is harder to predict than a burn's, for reasons of attitude, deployment and cross-section.

- **Effective area.** A sail held broadside to the flow presents its full area. A sail that tumbles presents, on average, about half of it (the mean projected area of a randomly tumbling flat plate is half its area), and a sail that settles edge-on presents little. A sail without attitude control tumbles or flutters, and the `spacecdf-common` model calibrates an effective-area factor of 0.38 of the deployed area on its re-entry.
- **Deployment reliability.** The sail must deploy after years of storage in a stowed state, often as the last act of a spacecraft that may already be failing. Its deployment mechanism counts in the disposal success probability just as burns do.
- **Collision cross-section.** A large sail increases the area exposed to collision during the decay, which a debris assessment must weigh against the shorter time in orbit.

**Worked example 15.3 — A what-if drag sail on EOSAT-1.**

*Inputs.* A sail of 2.0 m² in 0.3U at 0.25 kg, an ARTICA-class unit [EXTENSION X7, from SST-SOA-13]; EOSAT-1 at end of mission, 12.0 kg dry plus the sail, 12.25 kg; body area 0.070 m² (`prop.yaml`, B = 77.9 kg/m²); $C_D$ = 2.2; effective sail area 0.38, 0.5 or 1.0 times the deployed area; deployment at 513 km at the end of the active phase; circular decay to 150 km with the scenarios of section 15.3.2.

*Method.* Circular decay $da/dt = -\rho\sqrt{\mu a}/B$ with $B = m/(C_D A_{eff})$; bisection on sail area for a five-year lifetime.

*Result.* Table 15.4. With the tumbling factor of 0.5 the sail brings EOSAT-1 down in 0.33 to 1.95 years across the scenarios, inside five years in all of them including the sustained F10.7 = 70 bound. The sail area needed for five years with the tumbling factor is 0.26 m² at the configuration's solar minimum, 0.50 m² in the weak-cycle forecast and 0.70 m² in the sustained-minimum bound.

**Table 15.4** — EOSAT-1 lifetime from 513 km with a 2.0 m² sail, by effective-area factor and scenario (years).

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

The comparison with the propulsive disposal is in Table 15.5. The sail is less sensitive to the density model, since even a quarter of its area meets five years at the configuration's solar minimum, and it needs no attitude control or propellant reserve. It loses on accommodation: EOSAT-1's 6U layout has no free 0.3U, so the sail would replace something, and on collision cross-section during the decay. The burn keeps the spacecraft's options open until late in life, since the same propellant serves collision avoidance until the disposal begins.

**Table 15.5** — Propulsive disposal and drag sail for EOSAT-1.

| Criterion | Propulsive, 513 × 390 km | Drag sail, 2 m² (what-if) |
|---|---|---|
| Resource | 34.32 m/s, 0.211 kg of propellant (Chapter 10) | 0.25 kg, 0.3U (not available in the layout) |
| Residual lifetime, configuration's solar minimum | 4.18 years | 0.94 years (factor 0.5) |
| Residual lifetime, weak-cycle forecast | 5.20 years | 1.44 years |
| Needs at end of life | working AOCS, wheels and momentum dumping (S5-DR-10), power, commanding for six burns | one deployment command or timer |
| Failure modes | any burn fails or aborts; platform fails first | sail fails to deploy or tears |
| Collision cross-section during decay | unchanged | about 15 times larger |
| Other uses | collision avoidance and drag make-up until disposal | none |

*[Source: `analysis/ch15_disposal.py`, `analysis/ch15_sail_sizing.py`, `analysis/ch10_budget.py`]*

---

## 15.5 Passivation of propulsion and pressurant systems

Passivation removes the stored energy that could break a spacecraft up after its mission: residual propellant and pressurant, charged batteries, spinning wheels. The IADC guidelines require it at the end of the mission, naming propellant and pressurised systems [IADC-2025, §5.2.1], and ISO 24113 carries the same requirement into ECSS projects [ECSS-U-AS-10]. For a propulsion system the steps are:

1. **Deplete the propellant** by firing to depletion, usually as the last disposal burns, so that the propellant contributes to the disposal.
2. **Vent the pressurant** to a low residual pressure, through a dedicated vent valve or through the thruster once the liquid has gone.
3. **Leave the valves open or vented** so that no volume stays sealed at pressure, and make sure that heating in sunlight cannot re-pressurise a closed volume.
4. **Inhibit further commanding** of the propulsion system, so that a software fault cannot re-arm it.

O1's NOM-014 card for EOSAT-1 depletes the propellant and latches the propulsion inhibit after the disposal burns, then spins down the wheels, switches off the battery charge regulator and silences the transmitters (`sim/docs/PROPULSION_GUIDE.md`). The simulator lists pressurant venting as out of scope (`prop.yaml`).

The pressurant is the difficulty. Section 13.6.1 showed that in an isothermal blowdown the gas's stored energy is constant: at depletion the nitrogen holds 1306 J at 9.33 bar (0.933 MPa) in 560 cm³, the same energy as at loading. ECSS-E-ST-32-02C classifies pressurised hardware as a pressure vessel if it stores 19 310 J or more, or if its pressure is at least 0.69 MPa [ECSS-E-32-02, §3.2.36]. EOSAT-1's tank is below the energy threshold and above the pressure threshold, so at the end of its life it is still a pressure vessel in the standard's sense, and it stays at 9.33 bar for as long as the spacecraft is in orbit.

**Design-review finding S5-DR-13. The blowdown tank cannot be passivated as designed.**

*Observation.* EOSAT-1's module has no gas-side vent. With the diaphragm assumed in Chapter 13 [EXTENSION X8], the diaphragm seals the gas from the outlet once the liquid is gone, so firing to depletion leaves the full pressurant charge in the tank.

*Analysis.* At depletion the gas is at 9.33 bar in 560 cm³ and stores 1306 J; its pressure is above the 0.69 MPa pressure-vessel threshold of ECSS-E-ST-32-02C (`analysis/ch15_disposal.py`). The tank would also warm and cool with each orbit for the years of residual life.

*Consequence.* The disposal plan does not meet the passivation requirement of [IADC-2025, §5.2.1] for the pressurant system, and the licence application would have to justify the residual pressure.

*Options.* (a) Add a gas-side vent valve with its own inhibit, operated as the last step of NOM-014; this adds a component and a leak path. (b) Use a surface-tension propellant management device instead of a diaphragm, so that once the liquid is gone the gas follows it through the open valves and thruster, which vents the tank by the normal flow path; this changes the tank design and its slosh behaviour. (c) Keep the design and justify the residual: low stored energy (6.8 % of the energy threshold), a leak-before-burst tank qualified for the residual-life temperature cycles, with the justification agreed with the licensing authority. Option (b) is the cleanest for a new design and (a) for a design already built. *Owner:* S5, with L2, *Space Sustainability*, and L1 for the licence.

---

## 15.6 Compliance tools

A licence application quotes a lifetime from a recognised tool. NASA's Debris Assessment Software (DAS 3.2.7) implements the NASA-STD-8719.14C checks, including the post-mission orbital lifetime, and is available under a usage agreement [DAS]. ESA's DRAMA suite, available through the Space Debris User Portal after registration, provides lifetime and compliance analysis for ESA projects [ESA-SDUP]. Both should be run with the same inputs as the design team's own analysis, and differences explained.

This book's lifetime analysis uses its own scripts and the `spacecdf-common` disposal module, standing in for `tools/lifetime`, which TOOLS.md proposes as the shared C2O tool for S5, D3 and L2 and which does not exist yet. Section 15.6.1 records the benchmark that tool will carry, and Appendix C lists it with the others. The spread across density models in Table 15.1 (1.46 to 6.59 years for the same orbit) is larger than any difference between well-implemented tools, which is why the scenario and model must be stated with every lifetime.

### 15.6.1 Benchmark: CanX-7

**Worked example 15.4 — CanX-7 lifetime as a validation case.**

*Inputs.* CanX-7: 3.6 kg, sail about 4 m², deployment in May 2017 from about 700 km in a Sun-synchronous orbit, re-entry in April 2022 [SST-SOA-13], an observed lifetime of 4.92 years; bus area 0.05 m²; $C_D$ = 2.2; NRLMSIS 2.1 global-mean density with the cycle-24/25 F10.7 of the `spacecdf-common` model (82 at deployment, falling to 66 at the minimum of late 2019); start altitude 690, 700 and 710 km to cover "about 700 km"; effective-area factors 0.38 and 0.5.

*Method.* Circular decay to 150 km with `spacecdf-common`'s `decay_lifetime_years`.

*Result.* With the factor 0.38 the predicted lifetimes are 4.76, 4.91 and 5.04 years from 690, 700 and 710 km, against 4.92 years observed. With the tumbling factor 0.5 they are 4.39, 4.57 and 4.73 years.

*Sanity check, and what it does not show.* The 0.38 factor was calibrated on this same re-entry (with 3.75 kg in the module's docstring against the survey's 3.6 kg), so its agreement reproduces the calibration case and does not test the model. The independent result is the tumbling factor's prediction, which falls 4 to 11 % short of the observation, a reasonable agreement for a single flight with an uncertain start altitude and attitude history. A proper validation set for `tools/lifetime` needs several re-entries with independent attitude data; the survey's table lists candidates.

*[Source: `analysis/ch15_sail_sizing.py`]*

---

## 15.7 EOSAT-1's disposal

EOSAT-1's disposal, as designed, is a perigee-lowering to 390 km with 34.32 m/s in six retrograde burns of 5.720 m/s at the same orbital position, flown after the two-year active phase, followed by depletion and passivation (NOM-014, O1 Chapter 19). Its residual lifetime is 1.5 years at mean activity and 4.2 years at the configuration's solar minimum, inside the five-year limit of ISED Decision D10 and the FCC rule. The analysis of this chapter adds qualifications that a licence application and the disposal card must carry.

1. **Model and scenario.** With NRLMSIS 2.1 and the solar-cycle forecast the residual lifetime is 4.94 to 5.20 years, at or over the limit (S5-DR-12). The analysis must be re-run at the end of the active phase.
2. **Executability.** Each 5.72 m/s burn puts 9.5 times the wheels' storable momentum into them (S5-DR-10), so the burns must be segmented with momentum dumps, or the thrust offset reduced, before the plan can be flown. Each segment adds to the number of operations in the success probability.
3. **Passivation.** The pressurant cannot be vented as designed (S5-DR-13).
4. **Drag area.** If the geometric drag area of finding S5-DR-04 (Chapters 5 and 10) is right, B is 21.3 kg/m² and EOSAT-1's natural lifetime from 513 km at launch is 1.35 years at mean activity, 3.87 years at the configuration's solar minimum and 3.30 years in the cycle forecast, and 7.99 years only in the sustained-minimum bound (Chapter 5). The two-year mission cannot then hold 513 km on its propellant (Chapter 10), and if altitude were held to the end of the active phase and the spacecraft then left to decay, its residual lifetime from August 2028 would be 4.82 to 5.49 years across the cycle-26 scenarios (Chapter 5), marginal against the rule. Either way the disposal becomes a small burn from a lower orbit, or none, and the drag make-up line dominates the budget. The disposal design therefore depends on the ruling on that finding as much as on anything in this chapter.

The FCC's definition of end of mission adds a timing point for EOSAT-1. The spacecraft keeps collision-avoidance capability until its propellant is depleted, so its mission in the FCC's sense ends with the last disposal burn, about 2028.63 in the plan, and the five-year period runs to about 2033.63 (Problem 15.3).

![Figure 15.3](figures/out/fig_s5_15_3_rules.png)

**Figure 15.3** — EOSAT-1's disposal timeline against the five-year rule of the FCC and ISED and the IADC's 25-year upper bound, with the residual lifetime of the 513 × 390 km disposal orbit in three density scenarios (Table 15.1).

*[Source: `figures/scripts/fig_s5_15_3_rules.py`; values from `analysis/ch15_disposal.py`]*

---

## Verification note

The disposal Δv is verified by two routes (vis-viva and its linearisation) and by the integration of the post-burn orbit in Chapter 1's baseline check (NUMBERS H4a). The residual-lifetime integrator is verified by reproducing the configuration's figures and Chapter 5's, and by its circular limit. The NRLMSIS results inherit the verification of Chapter 5 against an independent pymsis run. The drag-sail model is a reproduction of one flight with a calibrated factor; its independent check is the tumbling-plate factor, which agrees with CanX-7 to within 11 %. A licence application adds a run of DAS or DRAMA with the same inputs. The success-probability figures rest on assumed platform and burn reliabilities that D4's reliability analysis replaces. Passivation is verified by design review of the venting path and, at the end of the mission, by telemetry showing the tank pressure falling after the vent (Chapter 16).

## Summary

The IADC guidelines limit LEO post-mission lifetime to 25 years and ask for a 90 % disposal success probability; the FCC and ISED limit it to five years after the end of the mission, and the FCC ties that end to the loss of collision-avoidance capability. EOSAT-1's disposal lowers the perigee from 513 to 390 km with 34.32 m/s in six burns, leaving a residual lifetime of 1.46 to 4.18 years with the configuration's exponential atmosphere, but 4.94 to 5.20 years with NRLMSIS 2.1 and the solar-cycle forecast from the end of the active phase, so the five-year margin depends on the model (S5-DR-12). With a platform reliability of 0.95, each of the six burns must succeed with probability 0.991, and five of six burns do not meet five years in the scenarios that matter. A 2 m² drag sail would bring EOSAT-1 down in 0.33 to 1.95 years in every scenario, but needs a 0.3U that the layout does not have. The CanX-7 re-entry is reproduced to within 11 % by a tumbling-plate sail model. EOSAT-1's tank keeps 9.33 bar and 1306 J of pressurant after depletion with no way to vent it (S5-DR-13). If the geometric drag area is confirmed, the altitude cannot be held for two years, natural decay comes close to the five-year limit on its own, and the disposal design changes.

## Problems

**15.1** *Disposal Δv.* Compute the perigee-lowering Δv from a 513 km circular orbit to perigees of 350, 390 and 420 km.

**15.2** *Lifetime band.* From Table 15.1, give the range of EOSAT-1's residual lifetime after disposal across the six scenarios, and say which scenario you would quote in a licence application and why.

**15.3** *End of mission.* Using the FCC's definition, when does EOSAT-1's mission end, and by when must it re-enter if the last disposal burn is at 2028.63?

**15.4** *Sail sizing.* A 4.0 kg 3U at 600 km, with a body area of 0.03 m², must re-enter within five years of 2030.0 in the weak-cycle forecast. What deployed sail area does it need with a tumbling factor of 0.5? What is its natural lifetime?

**15.5** *Disposal reliability.* With a platform reliability of 0.95 and a per-burn success of 0.99, compare the disposal success probability of a three-burn and a six-burn disposal against the 90 % requirement.

**15.6** *Passivation.* List the passivation steps for EOSAT-1's propulsion module and state the energy and pressure left in the tank if the pressurant is not vented.

**15.7** *Model spread.* By what factor does the sustained F10.7 = 70 NRLMSIS case exceed the configuration's solar-minimum case for the 513 × 390 km orbit? What does that say about quoting one lifetime?

**15.8** *Sail or burn for a 3U.* A 4.0 kg 3U at 550 km could either lower its perigee to 390 km or carry a sail. Compute the Δv of the burn and the sail area for five years in the weak-cycle forecast from 2030.0 (factor 0.5, body 0.03 m²).

**15.9** *The reserve policy.* `prop.yaml` keeps 38 m/s for disposal from mid-mission, the disposal Δv plus 10 %. Check the figure, and compute the policy value if the disposal were redesigned for the weak-cycle forecast of Table 15.2.

## Answers

**15.1** 45.65, 34.32 and 25.88 m/s.

**15.2** 1.46 to 6.59 years. A licence application should quote the forecast-driven NRLMSIS case (4.94 to 5.20 years) as the design case, with the configuration's cases and the sustained-minimum bound shown as sensitivity, and state the model and solar scenario.

**15.3** The mission ends with the last disposal burn, when collision-avoidance capability is lost with the propellant: about 2028.63. Re-entry by about 2033.63.

**15.4** 0.56 m²; natural lifetime 46 years.

**15.5** Three burns 0.922; six burns 0.894, below 0.90.

**15.6** Deplete propellant by firing; vent pressurant; leave valves open; latch the propulsion inhibit. Unvented: 1306 J at 9.33 bar.

**15.7** 1.58. A single lifetime without its model and solar scenario is not a meaningful compliance statement.

**15.8** 44.43 m/s; 0.21 m².

**15.9** 34.32 × 1.1 = 37.75 m/s (prop.yaml rounds to 38); weak-cycle design 35.68 × 1.1 = 39.25 m/s.

*[Source: `analysis/ch15_problems.py`]*

## References

- [DAS] NASA Orbital Debris Program Office, *Debris Assessment Software* 3.2.7, 2026.
- [ECSS-E-32-02] ECSS, *Structural design and verification of pressurized hardware*, ECSS-E-ST-32-02C Rev.2, 15 October 2025.
- [ECSS-U-AS-10] ECSS, *Adoption Notice of ISO 24113: Space systems — Space debris mitigation requirements*, ECSS-U-AS-10C Rev.2, 9 February 2024.
- [ESA-SDUP] ESA, *Space Debris User Portal* (DRAMA, MASTER, DISCOSweb).
- [ESA-SER-2025] ESA Space Debris Office, *ESA Space Environment Report 2025*, 1 April 2025.
- [ESA-ZDC] ESA, *The Zero Debris Charter*, 1 November 2023.
- [FCC-22-74] FCC, *Space Innovation; Mitigation of Orbital Debris in the New Space Age*, Second Report and Order, FCC 22-74, 29 September 2022.
- [IADC-2025] IADC, *IADC Space Debris Mitigation Guidelines*, IADC-02-01 Rev. 4, January 2025 (UN A/AC.105/C.1/2025/CRP.9).
- [ISED-SMSE-009-26] ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation*, SMSE-009-26, April 2026.
- [MSIS-2.1] Emmert, J. T. et al., "NRLMSIS 2.1: An empirical model of nitric oxide incorporated into MSIS", *J. Geophys. Res.: Space Physics* 127, e2022JA030896, 2022.
- [NASA-STD-8719.14] NASA, *Process for Limiting Orbital Debris*, NASA-STD-8719.14C, 5 November 2021.
- [SST-SOA-13] NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 13 "Deorbit Systems", 2026.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `orbit.yaml`; `sim/docs/PROPULSION_GUIDE.md`; `design/packages/spacecdf-common/src/spacecdf_common/physics/disposal.py` (MIT).
