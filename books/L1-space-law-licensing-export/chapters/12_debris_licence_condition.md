# Chapter 12 — Debris Mitigation as a Licence Condition

> **Recommended background.** Chapter 5 (the ISED space station licence and its conditions) and Chapter 7 (the RSSSA licence). For the physics: D3, *Space Environment* (atmosphere models and solar activity), and S5, *Orbit Determination, Control and Propulsion* (manoeuvre planning). For the long view of the debris environment: L2, *Space Sustainability*. O1, *Spacecraft Mission Operations*, Chapter 19, flies the disposal and passivation cards this chapter specifies.

For most of the space age, debris mitigation was something an agency asked of itself. The Inter-Agency Space Debris Coordination Committee (IADC) wrote guidelines, the United Nations endorsed a version of them, and national space agencies wrote them into their own project requirements. A small university mission could read them and choose how far to follow them. That is no longer the position in Canada. Since April 2026 the debris conditions attached to an ISED space station licence set a five-year limit on the post-mission lifetime of a satellite in low Earth orbit, a minimum probability of successful disposal, collision-probability limits and a duty to register with a space situational awareness (SSA) service; the Remote Sensing Space Systems Regulations ask for a disposal plan with a casualty estimate. The guideline has become a condition of licence, enforced by the regulator that issued it. This chapter reads those conditions one by one, turns each into a requirement with a verification method, and works the numbers a regulator asks for on EOSAT-1: post-mission lifetime under stated solar-activity assumptions, the disposal manoeuvre, collision probability, disposal reliability and re-entry casualty risk. It ends with the design-review findings the analysis exposes. Every regulatory statement is dated 1 December 2026; none of it is legal advice, and a real licensee works from the text of its own licence.

## Learning outcomes

By the end of this chapter you will be able to:

1. List the debris and space-safety obligations attached to a Canadian space station licence (ISED SMSE-009-26, Decisions D1–D19, and the N2 conditions) and to an RSSSA licence (Schedule 1 item 12 and s. 12(d)), and trace each to its international basis (IADC, ISO 24113, the COPUOS long-term sustainability guidelines).
2. Compute the post-mission lifetime of a LEO satellite and the disposal velocity change, and show compliance with a five-year rule under stated solar-activity assumptions, with an independent check.
3. Prepare the debris section of a licence application: environment assessment, collision probability, disposal reliability and casualty risk, stating the tool and the assumption behind each number.
4. Explain the SSA registration and data-sharing duties and turn them into operations tasks.

---

## 12.1 From guideline to condition

A debris-mitigation obligation reaches an engineer through a chain of instruments, and each link changes its force. Article VI of the Outer Space Treaty makes Canada responsible for national activities in space and requires their "authorization and continuing supervision" [UN-OST]. The treaties say nothing about orbital lifetime. The technical content comes from guidelines written by agencies and adopted by States as good practice, and becomes binding on an operator only when a national authority writes it into a licence.

The international layer has four parts that a small-satellite engineer meets.

- **The IADC guidelines** (IADC-02-01 Revision 4, 16 January 2025) are the technical source most others draw on. For an object passing through the LEO protected region they ask for disposal by re-entry, or an orbit whose residual lifetime is "no more than a maximum of 25 years", with a probability of successful disposal of at least 90 % and a goal of 99 % (§5.3.2). They also ask for passivation: depletion of propellant and pressurant, safe batteries with charging lines deactivated, and momentum wheels powered down (§§3.4.1, 5.2.1) [IADC-R4].
- **The COPUOS long-term sustainability guidelines** (2019) contain no orbital-lifetime number. Their value for the engineer is the set of practices they ask States to build into national frameworks: registration, conjunction assessment during all orbital phases, sharing of orbit data and design for disposal [UN-LTS].
- **ISO 24113:2023**, the fourth edition of the international debris-mitigation requirements standard, is adopted for ESA and ECSS projects by ECSS-U-AS-10C Rev. 2 [ISO-24113; ECSS-U-AS-10C]. It is a closed standard: this book cites its existence and its adoption and draws no content from it.
- **Agency standards** that a launch provider or partner may invoke. NASA-STD-8719.14 sets a re-entry casualty-risk criterion of 1 in 10 000 [NASA-STD-8719.14]; ESA's own requirements (ESSB-ST-U-007) and its compliance-verification guidelines describe how compliance is shown [ESA-SDM-REQ; ESA-SDM-CVG].

*[Source: IADC-02-01 Rev. 4 (16 January 2025), §§3.4.1, 5.2.1, 5.3.2]*

The national layer is where force appears. Table 12.1 places the instruments EOSAT-1 meets in the hierarchy of Chapter 1, with the LEO disposal rule each one states.

**Table 12.1** — Debris-mitigation instruments a Canadian LEO small satellite meets, as of 1 December 2026.

| Instrument | Issuer and date | Binding on a Canadian licensee? | LEO post-mission limit | Disposal probability | Casualty criterion |
|---|---|---|---|---|---|
| Outer Space Treaty Art. VI | UN, 1967 | On Canada; reaches the operator through national licences | None stated | None | None |
| IADC-02-01 Rev. 4 | IADC, Jan 2025 | No (guideline) | 25 years | ≥ 90 %, goal 99 % | (not quoted here) |
| LTS guidelines | COPUOS, 2019 | No (guideline to States) | None stated | None | None |
| ISO 24113:2023 | ISO | Only when a contract or licence invokes it | (closed standard; not quoted) | (not quoted) | (not quoted) |
| SMSE-009-26 and N2 s. 15 | ISED, Apr 2026 | Yes, as conditions of licence, for satellites launched from 2028 (D19) | 5 years after end of operational life | ≥ 90 % (D11) | Not stated in the decision |
| RSSSR Sch. 1 item 12 | Canada, SOR/2007-66 | Yes, as application content | Asks for the method and duration | Asks for reliability | Asks for the probability of loss of life and its method |
| NASA-STD-8719.14 | NASA | Only through a NASA launch or contract | (agency standard) | (agency standard) | 1 in 10 000 |
| FCC 22-74 | FCC, Sep 2022 | No (US licensees) | 5 years after end of mission | — | — |

*[Source: UN-OST Art. VI; IADC-R4 §5.3.2; UN-LTS; ISED-SMSE-009-26 D10, D11, D19; ISED-N2 s. 15 (modified 24 April 2026); CA-RSSSR Sch. 1 item 12; NASA-STD-8719.14; US-FCC-22-74]*

For the rest of the chapter the table matters in two ways. The Canadian five-year limit is five times shorter than the IADC ceiling, so a spacecraft designed to the international guideline will not pass a Canadian licence review. And the Canadian limit binds by launch date, so an engineer must first establish which version of the conditions applies before computing anything (§12.2.4).

---

## 12.2 ISED's 2026 decision, decision by decision

### 12.2.1 What the decision is

ISED published its *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation* in April 2026 as SMSE-009-26, after the consultation SMSE-013-24 of 13 December 2024 [ISED-SMSE-009-26; ISED-SMSE-013-24]. The decision page header says April 2026; its metadata carries 23 June 2026. ISED's own client procedure CPC-2-6-02, Issue 7, cites the same decision as SMSE-005-26 [ISED-CPC-2-6-02]. This book cites SMSE-009-26, the number on the decision itself, and notes the other number wherever it matters, as Chapter 1 §1.3.2 recommends.

The decision does two things. It changes what an applicant must submit (the licensing requirements), and it changes the conditions every licensee must meet (the N2 standard conditions, sections 15 and 16) [ISED-N2]. The distinction decides the verification method: an application requirement is verified by a document that ISED reviews before granting the licence; a condition is verified by conduct and records over the licence term.

### 12.2.2 The decisions as requirements

Table 12.2 restates each decision as an engineering requirement with its verification method and the EOSAT-1 position. The paraphrase is the author's, from the decision text read on 1 December 2026.

**Table 12.2** — SMSE-009-26 decisions D1–D19 as engineering requirements, with EOSAT-1's position.

| Decision | Requirement (paraphrase) | Type | Verification | EOSAT-1 position |
|---|---|---|---|---|
| D1 | Assess planned and operating satellites within 30 km of the proposed orbit (collision risk, coordination, mitigation, effect on adjacent systems); rideshare applicants update it if the final orbit differs | Application | Analysis (report) | Not yet run (§12.5) |
| D2 | ISED accepts analyses from internationally recognised tools (DAS, DRAMA, MASTER named) | Application | Inspection of the tool and version used | Tool to be chosen |
| D3 | File an updated debris plan when orbit or design changes affect the assessment (temporary avoidance and short operations exempt) | Condition | Record | Ops procedure (Ch 13) |
| D4 | Register with, use and maintain an SSA service for the operational life | Condition | Record | Before launch (§12.5.3) |
| D5 | Keep ephemerides and contacts current; respond to alerts; cooperate; name a 24/7 contact | Condition | Record; demonstration | Ops roster |
| D6 | Collision probability per satellite over the operational life below 0.001 for objects over 10 cm and below 0.01 for objects under 10 cm | Application | Analysis | Screening passes (§12.5.1) |
| D7 | Collision assessment per satellite, with assumptions, methods and tools documented (DAS or comparable) | Application | Analysis (report) | To run with a tool |
| D8 | Describe conjunction assessment and avoidance through operations and de-orbit, with thresholds and procedures; limited-manoeuvrability satellites describe alternatives | Application | Inspection of procedures | CAM procedure exists |
| D9 | LEO satellites at least 10 cm in the smallest dimension, deployables excluded | Application | Inspection (drawing) | 10.0 cm, at the limit |
| D10 | De-orbit as soon as practicable and no later than five years after the end of operational life | Condition | Analysis before launch; operations and report at end of life | 4.17 yr at solar minimum (§12.4) |
| D11 | Show at least 90 % probability of successful post-mission disposal per satellite (99 % encouraged) | Application | Analysis (reliability) | Not demonstrated (§12.4.4) |
| D12 | No alternative disposal criteria adopted for now | — | — | — |
| D13 | MEO and HEO keep the 25-year rule | — | — | Not applicable |
| D14 | Satellites deployed above crewed-mission altitudes demonstrate collision-avoidance capability | Application | Analysis; demonstration | Has propulsion |
| D15 | Apogee above 600 km: propulsion for avoidance and de-orbit | Application | Inspection | Apogee 530 km: not required |
| D16 | Redundant propulsion not required | — | — | Single thruster, two neutraliser filaments |
| D17 | Foreign-licensed applicants attest that they have a debris plan | Application | Attestation | Not applicable |
| D18 | New application requirements apply from publication | Application | — | Would apply to a new application |
| D19 | Updated conditions apply to existing and new licences, but only to satellites launched two years after publication | Applicability | — | Not bound (§12.2.4) |

*[Source: ISED-SMSE-009-26, Decisions D1–D19, read 1 December 2026; geometry.yaml `bus.size_m`; prop.yaml]*

The decision has a twentieth item that the table does not carry. D20 says that ISED may consider, case by case, waiving these requirements under section 5.1.9 of CPC-2-6-02 (read on 15 December 2026). A waiver is requested with the application and justified there (Chapter 5 §5.3.2), so D20 creates no requirement of its own.

Three decisions need more than a line.

**D10 and the condition text.** D10 asks licensees to "de-orbit" within five years. The condition of licence that implements it, N2 section 15, says that LEO satellites must undergo "controlled re-entry" as soon as practicable and within five years, with at least a 90 % success rate [ISED-N2 s. 15]. In spacecraft engineering, a controlled re-entry targets an impact zone, usually an ocean area, with a final burn. A 12 kg CubeSat with a 0.33 N thruster cannot target its re-entry; it can only lower its perigee and let drag do the rest. Read literally, the condition would exclude the disposal design of nearly every small satellite in LEO. Read with the decision, it means de-orbit within five years. An engineer cannot resolve the difference; a licensee asks ISED in writing and keeps the answer in the compliance file. O1 Chapter 19 §19.4.1 raised the same point from the operations side, and §12.8 records it as a finding.

**D11 and the meaning of "probability of successful disposal".** The decision asks for a number per satellite. It is the probability that, at the end of operational life, the spacecraft can still carry out its disposal: it must be alive, commandable, powered, attitude-controlled and able to fire its thruster for the whole campaign. It is a reliability number, computed with the methods of D4, *Product Assurance and Reliability*, and §12.4.4 shows why it is harder to demonstrate than the lifetime.

**D16 and how a decision moves from its consultation.** The consultation SMSE-013-24 proposed redundant propulsion for satellites above 400 km [ISED-SMSE-013-24]. The decision dropped it (D16). For EOSAT-1, which has one iodine electric thruster whose only internal redundancy is a pair of neutraliser filaments (prop.yaml), the consultation text would have been a design problem and the decision text is not. Chapter 1 used this pair to show why the decision, never the consultation, is the instrument to cite.

### 12.2.3 The end of operational life

The five-year clock starts at the end of operational life. SMSE-009-26 (paragraph 99) defines it as the point at which a satellite has completed its missions, depleted its fuel, or suffered an unrecoverable anomaly or catastrophic failure [ISED-SMSE-009-26 para. 99]. The definition has a hard consequence for design. A spacecraft that fails early is at its end of operational life on the day it fails, and the five years run from that day. A disposal plan that relies on propulsion therefore says nothing about the early-failure case. For EOSAT-1, natural decay from 513 km takes 14.15 years at solar minimum (§12.4), so a failure in the first year leaves a satellite that does not meet the condition. The condition does not demand the impossible: D11 asks for a 90 % probability, and an early failure is part of the 10 %. It does mean that the reliability number in §12.4.4 must include the probability of reaching the end of the planned mission alive.

### 12.2.4 Which conditions bind EOSAT-1?

D19 applies the updated conditions to existing and new licences from publication, but only to satellites launched two years after publication. Taking the header date (April 2026) the conditions bind satellites launched from 2028-04-01; taking the metadata date, from 2028-06-23 (NUMBERS.md H5). EOSAT-1's T-0 is 2026-08-20 (orbit.yaml), earlier than both. As launched, EOSAT-1 is not bound by the five-year rule, the 90 % disposal probability or the SSA registration condition.

EOSAT-1 plans against them anyway, for three reasons. Its owner ruled in 2026 that the spacecraft would carry a disposal burn (prop.yaml, ruling Q3), and O1 flies it. A real mission planned in 2026 for launch in 2026 is rare; a slip of 19 months (Chapter 5) moves the launch past the header date. And a university that teaches licensing should show the rule its students will meet. The book keeps the distinction visible: in the register (Appendix B, R25) the item reads "not bound; plans to the conditions voluntarily".

*[Source: ISED-SMSE-009-26 D19; NUMBERS.md H5; analysis/ch05_filing.json C5.5]*

### 12.2.5 Where these conditions may sit in future

The decisions of Table 12.2 are conditions of a spectrum licence because Canada has had no other instrument to put them in. ISED's consultation paper of October 2026 on a possible Space Act proposes to move debris mitigation, collision avoidance and end-of-life disposal out of spectrum licences and into the new Act, with existing processes kept until the new ones are set up [ISED-SPB-007-26, paras 40–44, 78]. Comments close on 21 December 2026 and nothing has changed (Chapter 9 §9.1.4). The engineering content of this chapter does not depend on the outcome: the lifetime, reliability, collision and casualty analyses are asked for by every regime compared in §12.7, and a move would change the form on which they are filed.

---

## 12.3 The RSSSA disposal plan

An Earth-observation satellite operated from Canada needs a second licence, under the Remote Sensing Space Systems Act (Chapter 7). Its regulations ask for a disposal plan with more physical content than the ISED decision. Schedule 1, item 12, lists what the application must contain for each satellite [CA-RSSSR Sch. 1 item 12]. Table 12.3 sets each paragraph beside the analysis that answers it and the volume of this series that owns the method.

**Table 12.3** — RSSSR Schedule 1 item 12 (satellite disposal plan) and the evidence that answers each paragraph for EOSAT-1.

| Para. | The application must give | Evidence for EOSAT-1 | Method owner |
|---|---|---|---|
| (a) | Proposed disposal method and its reliability | Perigee-lowering thrust arcs, NOM-014; reliability per §12.4.4 | S5, D4 |
| (b) | Estimated duration of the disposal operation | About 460 arcs over about 30 days, then decay: 1.46 yr (mean), 4.17 yr (solar minimum) | S5, this chapter |
| (c) | Probability of loss of human life and how it was calculated | Casualty expectation (§12.6) | L2 |
| (d) | Debris expected to reach the surface, impact area (m²) and method | Surviving fragments and debris casualty area (§12.6) | L2 |
| (e) | Boundaries of the likely re-entry impact area, confidence level, method | Uncontrolled re-entry: the ground track between ±97.39° latitude limits | L2 |
| (f) | Hazardous materials and dangerous goods on board at end of mission, and the amount reaching the surface | Iodine residue of about 19 g (`prop_min_g` interlock), solid at spacecraft temperature and sublimed during re-entry; lithium-ion cells | S5, S3 |
| (g) | Orbital elements and epochs of the proposed disposal orbits | 513 × 390 km, i = 97.39°, epoch per the disposal plan | S5 |
| (h) | Debris released in normal operations (explosions, intentional break-ups, collisions) and measures to limit it | No release by design; passivation (O1 Table 19.4); collision probability (§12.5) | S5, S3, L2 |

*[Source: CA-RSSSR Schedule 1 item 12 (current to 2026-11-12); prop.yaml; NOM-014; O1 Ch 19 Table 19.4]*

Two conditions of the RSSSA licence then keep the plan alive. Section 12(d) requires the licensee to review the system disposal plan regularly and to apply promptly for an amendment if it must change. Section 12(f) requires notice "without delay" of a decision to stop operating the system [CA-RSSSR s. 12]. Chapter 13 turns both into calendar entries.

Paragraph (e) deserves a remark. For a satellite that cannot control its re-entry, the honest answer is that the impact area is anywhere under the ground track, which for a 97.39° inclination covers the whole Earth below about 82.6° latitude (180° − 97.39°). The regulation asks for the confidence level and the method, so an answer of the form "any point between 82.6° S and 82.6° N, by the geometry of the orbit" is complete. A re-entry prediction with a time window narrows it only days before the event.

---

## 12.4 Orbital lifetime and the five-year rule

### 12.4.1 Decay method and atmosphere models

The lifetime calculation behind every disposal plan rests on one equation. Drag on a satellite of mass $m$, drag coefficient $C_D$ and reference area $A$ moving at speed $v$ through air of density $\rho$ gives a deceleration

$$a_D = \frac{\rho v^2}{2B}, \qquad B = \frac{m}{C_D A},$$

where $B$ is the ballistic coefficient in kg/m². For a circular orbit of radius $a$, the rate of change of orbital energy $E = -\mu/(2a)$ is the drag power per unit mass, $\mathrm{d}E/\mathrm{d}t = -a_D v$. Differentiating $E$ gives $\mathrm{d}E/\mathrm{d}t = (\mu/2a^2)\,\mathrm{d}a/\mathrm{d}t$, and with $v = \sqrt{\mu/a}$,

$$\frac{\mathrm{d}a}{\mathrm{d}t} = -\frac{\rho \sqrt{\mu a}}{B}.$$

A dimensional check: kg/m³ × m²/s ÷ kg/m² = m/s. For an eccentric orbit, the orbit-averaged Gauss equations for $a$ and $e$ under tangential drag are integrated instead, because drag concentrated near perigee lowers the apogee first and circularises the orbit. EOSAT-1's configuration records the method used for its disposal plan: the orbit-averaged Gauss equations, the CIRA-72 exponential atmosphere as tabulated by Vallado for mean solar activity, 0.35 times that density for solar minimum, $B$ = 77.9 kg/m² and integration to a perigee of 120 km (prop.yaml). The CIRA-72 table is in a closed textbook; the book uses it only because it is the configuration's stated method, and its values are typed into `analysis/ch12_debris.py` from the configuration's own reference.

A closed form gives a check on any integrator. Write the density as one exponential, $\rho = \rho_0 \exp[-(a - a_0)/H]$, and treat $\sqrt{\mu a}$ as constant over the decay. Separating variables and integrating from the start radius $a_0$ down to the end,

$$t_L \approx \frac{B H}{\rho_0 \sqrt{\mu a_0}}\left[1 - e^{-(a_0 - a_\mathrm{end})/H}\right] \approx \frac{B H}{\rho_0 \sqrt{\mu a_0}}.$$

The lifetime is the time the satellite would take to fall one scale height at its initial decay rate. At 513 km the CIRA-72 mean density is 5.683 × 10⁻¹³ kg/m³ with a scale height of 63.822 km in that layer, and the formula gives 5.29 years. The integrator gives 4.95 years. The closed form must come out longer, because the scale height shrinks with altitude below 500 km and the satellite falls faster through the lower layers than the single exponential assumes; it does, by 6.8 %. The initial decay rate, $\rho_0\sqrt{\mu a_0}/B$, is 0.033 km per day.

*[Source: prop.yaml (decay method, B = 77.9 kg/m²); analysis/ch12_debris.py D1; NUMBERS_ch12.md]*

### 12.4.2 Solar activity as the dominant uncertainty

The density of the thermosphere at 500 km rises and falls with solar activity, because extreme-ultraviolet heating expands the upper atmosphere; the configuration's own cross-checks put EOSAT-1's natural decay anywhere from 4.7 years (F10.7 held at 140) to 33 years (held at 70). The lifetime scales inversely with density, so the solar-activity assumption decides the answer more than any other input. Figure 12.1 shows the circular-orbit lifetime against altitude for EOSAT-1's ballistic coefficient under the configuration's two cases.

![Figure 12.1](figures/out/fig_L1_12_1_lifetime.png)

**Figure 12.1** — Lifetime from a circular orbit to 120 km against altitude for B = 77.9 kg/m², at mean solar activity (CIRA-72) and at solar minimum (0.35 × CIRA-72), with the five-year and 25-year lines. EOSAT-1's natural decay from 513 km is marked.

*[Source: analysis/ch12_debris.py D2; figures/scripts/fig_L1_12_1_lifetime.py]*

Read across the five-year line: a spacecraft with EOSAT-1's ballistic coefficient meets five years by natural decay only below 513.6 km at mean activity, and only below 452.8 km at solar minimum. EOSAT-1 at 513 km sits on the mean-activity line, which is the worst place to be: the mean case passes by 0.05 years and the solar-minimum case fails by a factor of almost three. The 25-year guideline, by contrast, is met below 547.6 km even at solar minimum. A mission designed to the IADC guideline would see no need for a disposal burn.

The scale factor of 0.35 is a calibration; it does not model the solar cycle. A second, independent model is available in the series' own tools. SpaceCDF's disposal module (`design/packages/spacecdf-common/.../physics/disposal.py`, MIT licence) uses an NRLMSIS 2.1 global-mean density table, the NOAA Space Weather Prediction Center's monthly F10.7 prediction to 2030 and three amplitudes for solar cycle 26 (strong, nominal, weak). It models a circular orbit only. Run for EOSAT-1 (mass 12.0 kg, $C_D$ 2.2, area 0.070 m², the area behind $B$) from the planned end of operations two years after launch, it gives natural-decay lifetimes from 513 km of 6.95, 8.62 and 15.03 years for the strong, nominal and weak cycle. The predicted F10.7 at that date is 87.4, which is why even the strong-cycle case is longer than the CIRA-72 mean case: the end of the active phase falls in the declining half of cycle 25.

For the eccentric disposal orbit, SpaceCDF's circular model can only bracket. It gives 1.70 years from a circular 390 km orbit and 5.38 (nominal) or 5.78 years (weak) from a circular orbit at the disposal orbit's mean altitude, 451.5 km. The CIRA-72 integrator shows that the eccentric orbit lives 0.853 times as long as the circular orbit at the mean altitude; applying that ratio as an estimate gives 4.59 years (nominal cycle 26) and 4.93 years (weak). The configuration also records a cross-check with NRLMSIS 2.1 at a sustained F10.7 of 70: 33 years of natural decay and 7.2 years from the disposal orbit (prop.yaml). Those two values are quoted from the configuration without recomputation, and the configuration itself calls them upper bounds, since no solar minimum lasts decades. Figure 12.2 sets the models side by side.

![Figure 12.2](figures/out/fig_L1_12_2_model_spread.png)

**Figure 12.2** — The same spacecraft, different answers. Natural decay from 513 km (top) and residual lifetime of the 513 × 390 km disposal orbit (bottom) by atmosphere model and solar-activity case. SpaceCDF values start at the planned end of operations (T-0 + 2 years); the disposal-orbit SpaceCDF values are estimates scaled from its circular model; the NRLMSIS sustained-F10.7 values are quoted from prop.yaml.

*[Source: analysis/ch12_debris.py D1, D5; prop.yaml (NRLMSIS 2.1 cross-check); figures/scripts/fig_L1_12_2_model_spread.py]*

What a regulator needs from this spread is a stated assumption. ISED's decision names the tools it accepts (D2, D7) but not the solar-activity case; L2 reads ESA's compliance-verification guidelines as asking for a probabilistic lifetime that covers solar-cycle uncertainty [ESA-SDM-CVG; L2 NUMBERS.md N-2]; this book has not re-read those guidelines for this edition. A Canadian application should therefore state the model, its version, the solar-flux prediction and its date, the case used for compliance and the margin, and should show the result under at least one pessimistic case. A plan that meets the limit at mean activity alone leaves the solar-minimum case unanswered.

### 12.4.3 Disposal manoeuvre sizing

A satellite that cannot meet the limit by natural decay lowers its perigee. The cheapest way is a retrograde burn at one point of the orbit, which becomes the apogee of the new orbit. From vis-viva, the speed on a circular orbit of radius $r_1$ is $\sqrt{\mu/r_1}$, and the speed at apogee $r_1$ of an ellipse with perigee $r_p$ is $\sqrt{\mu(2/r_1 - 2/(r_1 + r_p))}$. The velocity change is the difference:

$$\Delta v = \sqrt{\frac{\mu}{r_1}} - \sqrt{\mu\left(\frac{2}{r_1} - \frac{2}{r_1 + r_p}\right)}.$$

For a small change $\Delta r = r_1 - r_p$, expanding the square root to first order gives

$$\Delta v \approx \frac{v_1 \, \Delta r}{4 r_1},$$

so each metre per second lowers the perigee by about $4r_1/v_1$, which is 3.6 km at 513 km. The linear form is the engineer's first estimate and the check on the exact value.

**Worked example 12.1 — The EOSAT-1 debris plan.**

*Inputs.* Altitude 513 km (orbit.yaml), μ = 398 600.4418 km³/s² and $R_E$ = 6 378.137 km (the values of prop.yaml's derivation); $B$ = 77.9 kg/m², disposal perigee 390 km, iodine 0.378 kg, Isp 1165 s, thrust 0.80 mN in 20-minute arcs of 0.0776 m/s each, one arc per orbit (prop.yaml; S5 Chapter 10); dry mass 12.0 kg; active-phase use 24.64 m/s (S5 Chapter 10); the solar-activity cases of §12.4.1. The planned end of operational life is two years after launch, the active phase of prop.yaml's velocity-change budget and D2's review schedule.

*Method.* (1) Lifetime of the 513 km circular orbit at mean activity and at solar minimum, by the orbit-averaged integrator. (2) Velocity change for 513 × 390 km by vis-viva. (3) Residual lifetime of the disposal orbit, both cases. (4) The arcs and the iodine. A 20-minute arc centred on apogee spreads the thrust over 76.2° of the orbit, so only the fraction $\eta = (1 + \sin\varphi/\varphi)/2$ = 0.964 of its velocity change lowers the perigee, with $\varphi$ the half-angle of the arc (S5 Chapter 10). The arcs fly $\Delta v/\eta$, and the iodine follows from the rocket equation, $m_p = m_0(1 - e^{-\Delta v/(I_{sp} g_0)})$, from $m_0 = 12.378\,e^{-24.64/(1165 \times 9.80665)}$ = 12.351 kg. The simulator's consumption of 213 mg per arc, which includes the start and cool-down losses, gives the upper estimate. (5) The perigee, and its velocity change, that would give exactly 5.0 and 4.0 years at solar minimum, by bisection.

*Results.* Table 12.4.

**Table 12.4** — EOSAT-1 disposal plan numbers (CIRA-72, B = 77.9 kg/m², integration to 120 km).

| Quantity | Value | Configuration value |
|---|---|---|
| Natural decay from 513 km, mean activity | 4.95 yr | 5.0 yr |
| Natural decay from 513 km, solar minimum | 14.15 yr | 14.2 yr |
| Disposal velocity change, 513 km circular → 513 × 390 km | 34.32 m/s | 34.3 m/s |
| Residual lifetime of the disposal orbit, mean activity | 1.46 yr | 1.5 yr |
| Residual lifetime of the disposal orbit, solar minimum | 4.17 yr | 4.2 yr |
| Margin to the five-year limit at solar minimum | 0.83 yr (17 %) | — |
| Perigee sensitivity | 3.58 km per m/s | — |
| Velocity change flown as arcs, 34.32 / 0.964 | 35.60 m/s | — |
| Arcs of 0.0776 m/s, one per orbit | 459.1 arcs, 30.1 days | NOM-014: about 460 arcs |
| Disposal iodine, rocket equation at 1165 s / simulator 213 mg per arc | 38.4 g / 97.8 g | — |
| Reserve policy, 1.1 × Δv flown as arcs | 39.16 m/s | ≥ 40 m/s |
| Perigee and Δv for exactly 5.0 yr at solar minimum | 405.8 km, 29.87 m/s | 405 km, 30.1 m/s |
| Perigee and Δv for 4.0 yr at solar minimum | 386.5 km, 35.31 m/s | — |

*[Source: analysis/00_baseline_check.py H4; analysis/ch12_debris.py D1, D3; prop.yaml; NOM-014]*

*Sanity checks.* (i) The linearised velocity change is 33.94 m/s, 1.1 % below the exact value; a first-order expansion of a concave function must fall below it, and it does. (ii) A third route through angular momentum, $v_a = h/r_a$ with $h = \sqrt{\mu a_2(1 - e_2^2)}$, gives 34.32 m/s. (iii) The ratio of solar-minimum to mean lifetime for natural decay is 2.857. With a density scaled by a constant $k$ the decay equation simply runs $1/k$ times slower, so the ratio must be exactly 1/0.35 = 2.857, and the adaptive Runge–Kutta integrator returns it to four figures. The same check exposed the error of an earlier fixed-step Euler version of the script, which gave 2.836 and lifetimes about 1.3 % long (5.01 years instead of 4.95); the corrected values agree with the quadrature in L2, *Space Sustainability*, to the second decimal. (iv) The eccentric disposal orbit's 1.46 years lies between the circular lifetimes at its perigee (0.54 years) and at its mean altitude (1.71 years), nearer the upper bound because drag at perigee circularises the orbit before it decays. (v) The integrator reproduces every value in prop.yaml to the rounding the configuration gives.

*Reading.* Natural decay meets the IADC guideline but not the five-year rule. One disposal campaign of 34.32 m/s impulsive, flown as 35.60 m/s in 459 arcs over about 30 days, brings the residual lifetime to 4.17 years at solar minimum. It uses about a tenth of the thruster's 354.3 m/s capability (35.60 / 354.3 = 0.10). The margin is 0.83 years, and Figure 12.2 shows it is smaller than the spread between reasonable models; §12.8 records that as finding L1-DR-15. Iodine is plentiful; what the campaign needs to protect is time and thruster starts. The reserve rule of prop.yaml, at least 40 m/s held from mid-mission and not available for drag make-up, is the operational form of the licence condition, and S5 Chapter 10 shows that the starts the thruster has left (finding S5-DR-16) limit the campaign before the iodine does.

![Figure 12.3](figures/out/fig_L1_12_3_disposal_decay.png)

**Figure 12.3** — Apogee and perigee of EOSAT-1's 513 × 390 km disposal orbit as drag lowers it, at mean solar activity and at solar minimum. Drag at perigee lowers the apogee first; the orbit circularises and then falls quickly.

*[Source: analysis/ch12_debris.py D4; figures/scripts/fig_L1_12_3_disposal_decay.py]*

The campaign must also tolerate an early stop. If the arcs end after 30 m/s, about 401 of the 459, the perigee reaches 405.3 km and the residual lifetime at solar minimum is 4.97 years, only 0.03 years inside the limit; stopping two arcs earlier, at 29.85 m/s, would leave it just outside. The disposal plan should state the minimum velocity change that still meets the condition (29.87 m/s under the compliance case) as the success criterion of the campaign, so the operations team knows, after each day of arcs, whether the spacecraft is already compliant.

### 12.4.4 Disposal reliability

D11 asks for at least a 90 % probability of successful disposal, per satellite. The number is the probability that every function the disposal needs works when it is needed. A reliability block diagram makes the structure visible. EOSAT-1's disposal needs: a telecommand path (two receivers, either of which works), the on-board computer and its command chain, enough power for the reservoir warm-up and about 460 arcs, an attitude-control system that holds the thrust attitude within 2° through each arc for a month, the two neutraliser filaments (either of which works) and the single thruster with its power unit and grids. Blocks in series multiply:

$$P_\mathrm{disposal} = \prod_i R_i, \qquad R_\mathrm{parallel} = 1 - (1 - R)^n.$$

EOSAT-1's configuration gives no reliability data. To show the method, Table 12.5 uses illustrative end-of-life reliabilities, labelled as assumptions; they are of the order a small-satellite reliability analysis might start from, and D4 owns the real values.

**Table 12.5** — Illustrative disposal reliability for EOSAT-1 (assumed unit reliabilities at the end of the active phase; not EOSAT-1 data).

| Block | Arrangement | Unit reliability (assumed) | Block reliability |
|---|---|---|---|
| Telecommand uplink | 2 receivers in parallel | 0.95 | 0.9975 |
| On-board computer and command chain | series | 0.97 | 0.97 |
| Power at end of life | series | 0.97 | 0.97 |
| Attitude control (retrograde hold < 2°) | series | 0.95 | 0.95 |
| Neutralisers | 2 filaments in parallel | 0.97 | 0.9991 |
| Thruster, power unit and grids | series | 0.96 | 0.96 |
| **Probability of successful disposal** | | | **0.8552** |

*[Source: analysis/ch12_debris.py D7; block structure from prop.yaml (one thruster, two neutraliser filaments) and ttc.yaml; unit values are assumptions]*

With these values the probability is 0.8552, below the 0.90 the decision asks for. The unit values are the ones this table carried for the former monopropellant module, kept so that the structure can be compared. They need a new basis for the iodine design: the thruster block now has to survive about 460 starts in one campaign, and the attitude and power blocks have to work for 30 days of arcs, where the former plan needed six burns. The other five blocks alone multiply to 0.8908, so no improvement of the thruster alone can reach 0.90; a second thruster in parallel raises the total only to 0.8894. The weak blocks are the series elements that every spacecraft function shares: the computer, the power system and attitude control. A disposal probability is therefore a whole-spacecraft number, and a team that offers the thruster's datasheet reliability as its D11 evidence has not answered the question. In practice D11 is met by combining a reliable bus with a passive fallback: a spacecraft whose natural decay already meets the limit, or that carries a drag device on an independent timer, adds a parallel path around the whole active chain. For EOSAT-1 at 513 km, natural decay does not meet five years at solar minimum, so there is no passive path; §12.8 records the reliability case as finding L1-DR-16.

*Check.* The product computed by summing logarithms gives the same 0.8552. Limiting cases: with every unit at 1.0 the probability is 1.0; with one series block at zero it is zero.

---

## 12.5 Collision probability and SSA registration

### 12.5.1 Collision probability

D6 sets two limits over the operational life: a probability below 0.001 of collision with objects larger than 10 cm, and below 0.01 with objects smaller than 10 cm. For a satellite of cross-section $A$ crossing a flux $F$ of objects (impacts per square metre per year) for a time $t$, the number of impacts is Poisson-distributed with mean $FAt$ and

$$P_c = 1 - e^{-F A t} \approx F A t \quad (FAt \ll 1).$$

The flux comes from an environment model: NASA's ORDEM or ESA's MASTER, through DAS or DRAMA, which is what D2 and D7 expect. The series' SpaceCDF module carries a screening flux for catalogued objects by altitude, from a spatial density near 1.5 × 10⁻⁸ objects per km³ at 500 km and a mean relative speed of 10 km/s, and a 50:1 ratio for objects of 1–10 cm. For EOSAT-1 at 513 km the screening flux is 5.18 × 10⁻⁶ per m² per year. Over a two-year operational life with the 0.070 m² area behind $B$:

- objects over 10 cm: $P_c$ = 7.25 × 10⁻⁷ against a limit of 10⁻³;
- objects under 10 cm: $P_c$ = 3.63 × 10⁻⁵ against a limit of 10⁻².

Even with the tumbling-average cross-section of 0.214 m² that L2 computes for the spacecraft with its wings, the large-object figure is 2.22 × 10⁻⁶. The screening passes by more than two orders of magnitude, which is the usual result for a small satellite at 500 km and the reason the decision's collision limits rarely drive a CubeSat design. The screening value is not evidence for an application: D7 asks for a per-satellite assessment with a recognised tool and documented assumptions, and the register keeps the item open (R19) until that run is done.

*[Source: ISED-SMSE-009-26 D6, D7; analysis/ch12_debris.py D6; SpaceCDF disposal.py screening flux; L2 NUMBERS.md S1a]*

*Check.* The linear form $FAt$ gives the same 7.25 × 10⁻⁷ to three figures, as it must for $FAt$ ≪ 1. Dimensions: m⁻² yr⁻¹ × m² × yr is dimensionless.

### 12.5.2 Conjunction assessment and avoidance (D8)

D8 asks for a description of how the operator will assess conjunctions and carry out avoidance during operations and de-orbit, with action thresholds, coordination and capabilities. EOSAT-1's evidence exists in the configuration. The propulsion budget carries 0.6 m/s for six collision-avoidance manoeuvres (prop.yaml), and the simulator flies a scripted avoidance scenario (O1 Chapter 17). What an application must add is the decision rule: the probability threshold at which a manoeuvre is planned, the lead time needed to plan, arm and fire it (the reservoir needs about 13 minutes to warm up, and a 0.1 m/s manoeuvre is a 26-minute arc at 0.80 mN, so the decision to act has to be taken about an orbit earlier than for a chemical thruster; S5 Chapter 11 and finding S5-DR-19), and what the operator does in the de-orbit phase, when the spacecraft is still manoeuvrable during the burns but not afterwards. After passivation EOSAT-1 cannot avoid anything; D8's alternative-measures clause is the place to say so and to describe the coordination that remains, which is ephemeris sharing and a contact point. NASA's conjunction-assessment handbook is the open reference for thresholds and practice [NASA-CA-HB]; O3, *Space Situational Awareness Analysis*, covers the analysis.

### 12.5.3 SSA registration (D4–D5)

D4 and D5, written into N2 section 16, make SSA registration a continuing condition: register with an SSA service that provides conjunction alerts and accepts operator ephemerides, keep ephemerides and contacts current, respond to alerts, cooperate with other operators and name a 24/7 contact point [ISED-N2 s. 16]. For the operations team these are four tasks: register before launch; upload predicted ephemerides after each orbit determination and after every manoeuvre; staff a contact that answers at any hour; and tell the service when operations end and the spacecraft can no longer manoeuvre (EOL-003 Step 3). V2, *Launch Interfaces and Procurement*, records that the reference rideshare asks for registration with the US Space Force's 18th Space Defense Squadron by two months before launch, which fixes the first of those tasks on the calendar.

A university team should notice the 24/7 condition. A student team that operates only in working hours does not meet it. The usual solution is an escalation contact with a phone that someone answers at night, backed by an agreement about what that person may decide; the condition does not require a manned operations room.

---

## 12.6 Re-entry casualty risk

When EOSAT-1 re-enters, most of it burns up. Aluminium structure, circuit boards and solar cells melt or ablate. Parts made of materials with high melting points, or shielded inside others, can reach the ground: stainless-steel parts of reaction wheels and battery cans, titanium fittings, glass optics. The measure of risk is the casualty expectation

$$E_c = \rho_\mathrm{pop}\sum_i \left(\sqrt{A_h} + \sqrt{A_i}\right)^2,$$

where the sum is the debris casualty area of the surviving fragments, each of area $A_i$, $A_h$ = 0.36 m² is the area attributed to a person, and $\rho_\mathrm{pop}$ is the population density averaged under the ground track. Fragments that arrive with less than 15 J of kinetic energy are not counted. NASA-STD-8719.14 sets a limit of 1 in 10 000 [NASA-STD-8719.14]; the same number appears as Transport Canada's public collective risk limit for launches [TC-LAUNCH-REQ], and RSSSR Schedule 1 item 12(c) asks for the probability of loss of human life and the method.

L2, *Space Sustainability*, owns EOSAT-1's re-entry survivability analysis (EOSAT1_EXTENSIONS E-6). Until it exists, a screening estimate shows the shape of the answer. SpaceCDF's `reentry_casualty()` applies material survival rules to a component list. With an assumed list (four reaction-wheel rotors of 0.13 kg, a 0.50 kg battery pack, a 0.25 kg lens and filter assembly, two 0.05 kg star-tracker optics and 0.15 kg of fasteners), it counts five fragments in two groups (battery cans and the lens assembly) above 15 J, a debris casualty area of 1.92 m² and, at 14 people per km² for a near-polar orbit, $E_c$ = 2.69 × 10⁻⁵, or 1 in 37 224. That is below 1 in 10 000 by a factor of 3.7. The list no longer contains a thruster body: the iodine unit has no titanium chamber or pressurised part, and the former list's 0.10 kg titanium body was the third group. Chapter 10 uses the same estimate for the expected third-party loss. The number depends entirely on the component list, which is an assumption here; the register carries R29 as open until L2's analysis replaces it.

*[Source: analysis/ch12_debris.py D8; SpaceCDF debris.py `reentry_casualty`; NASA-STD-8719.14; analysis/ch10_insurance_mpl.json]*

*Check.* The product of the casualty area and the population density, 1.919 m² × 14 × 10⁻⁶ per m², gives the same 2.69 × 10⁻⁵. Order of magnitude: a single compact fragment contributes about (0.6 + 0.04)² ≈ 0.4 m², so two groups of a few fragments giving 1.9 m² is consistent.

---

## 12.7 International comparison

The United States has the same limit. The US Federal Communications Commission adopted a five-year post-mission disposal rule for satellites below 2 000 km in its Second Report and Order FCC 22-74 (29 September 2022); it applies to satellites under Parts 5, 25 and 97 and to market-access grants, for satellites launched after 29 September 2024 [US-FCC-22-74]. The streamlined small-satellite process of 47 CFR §25.122 adds a collision probability of at most 0.001, a disposal probability of at least 0.9 and a casualty probability of zero, with a ten-centimetre minimum size [US-47CFR25]. Chapter 9 sets these against the UK regime.

Table 12.6 places the Canadian rule beside those of the other regimes compared in this book.

**Table 12.6** — The LEO disposal rule in the regimes L1 compares, as of 1 December 2026.

| Regime | Instrument | Clock starts at | Limit | Disposal probability | Applies from |
|---|---|---|---|---|---|
| Canada (spectrum) | SMSE-009-26 D10, D11; N2 s. 15 | End of operational life (para. 99 definition) | 5 years | ≥ 90 % | Satellites launched from 2028 (D19) |
| United States (spectrum) | FCC 22-74; 47 CFR §§25.283(e), 25.122 | End of mission: loss of collision-avoidance capability | 5 years | ≥ 0.9 (§25.122) | Launched after 29 Sep 2024 |
| IADC (guideline) | IADC-02-01 Rev. 4 §5.3.2 | End of mission | 25 years | ≥ 90 %, goal 99 % | Rev. 4, Jan 2025 |
| ESA projects | ESSB-ST-U-007 via ECSS-U-AS-10C | (see the standard) | (see the standard) | (see the standard) | ESA contracts |

*[Source: ISED-SMSE-009-26; ISED-N2; US-FCC-22-74; US-47CFR25; IADC-R4; ESA-SDM-REQ; ECSS-U-AS-10C. ESA values are not quoted because the documents were not re-read for this edition.]*

The wording of the clock differs. The FCC's codified rule, §25.283(e), counts from the end of the mission, defined as the time the spacecraft can no longer perform collision-avoidance manoeuvres (Chapter 9 gives the text); ISED counts from the end of operational life, whose definition explicitly includes an unrecoverable anomaly. Both make the early-failure case of §12.2.3 a compliance question rather than an accident. A spacecraft licensed in both countries, for example one with a US ground station licensed under Part 25 for market access, meets the stricter reading of each.

---

## 12.8 Design-review findings

The analysis exposes three problems in the EOSAT-1 baseline and one interpretation question. Each is presented as a design-review finding with its options, as the series baseline asks. The identifiers are the volume's final ones; Appendix F holds the full register.

**L1-DR-15 — Five-year margin smaller than the model spread.** *Finding.* The disposal orbit's residual lifetime at solar minimum is 4.17 years under the configuration's method, a margin of 0.83 years. The SpaceCDF model gives an estimated 4.93 years for a weak cycle 26 and the configuration's own NRLMSIS cross-check gives 7.2 years under a sustained F10.7 of 70. *Options.* (1) Lower the target perigee: 386.5 km for 4.0 years costs 35.31 m/s, 0.99 m/s more, which the budget's +2.8 m/s margin can carry only if the active phase uses no more than its allocation; prop.yaml records that a perigee low enough to meet five years under the sustained-F10.7 bound does not close. (2) Keep the design and state a probabilistic lifetime with its solar-flux prediction (the practice L2 attributes to ESA's guidelines), accepting that the regulator may question it. (3) Add a drag device, which would also provide a passive disposal path (L1-DR-16). *Recommendation.* Option 2 for the application, with option 1 as an operational choice at the end-of-life review if the active phase has used less propellant than planned. Owner: S5 (dV), L2 (lifetime method).

**L1-DR-16 — Disposal probability not demonstrated.** *Finding.* With illustrative unit reliabilities the probability of successful disposal is 0.8552, below D11's 0.90; the shared series elements dominate and there is no passive fallback because natural decay does not meet five years at solar minimum. *Options.* (1) Produce real reliability data and a block model (D4) and show 0.90; (2) add an independent passive path (drag sail on its own timer) and compute the parallel probability; (3) lower the operational altitude so that natural decay meets the rule, which changes the mission. *Recommendation.* Option 1 is a precondition for any licence application; option 2 is the design change if option 1 fails. Owner: D4 with S5.

**L1-DR-17 — "Controlled re-entry" in N2 section 15.** *Finding.* The condition text asks for controlled re-entry; D10 and EOSAT-1's design provide de-orbit by perigee lowering. *Options.* Obtain ISED's written interpretation before the application; record it in the register. Owner: compliance engineer. This is an interpretation item; it involves no design change unless ISED reads the condition literally.

**L1-DR-18 — Minimum dimension at the limit.** *Finding.* EOSAT-1's smallest body dimension is 10.0 cm (geometry.yaml), exactly D9's minimum. A 6U structure is 100 mm across by definition, and manufacturing tolerance could put the measured envelope below it. *Option.* State the dimension with its tolerance in the application and confirm that ISED reads D9 against the nominal envelope. Owner: S1. Low risk.

The series baseline also lists the configured drag area of 0.07 m², which is smaller than the body's ram face of 0.0827 m², as a finding owned by S5. A larger area shortens the lifetime, so the configured value is conservative for the five-year rule; L1 keeps B = 77.9 kg/m² for every compliance number, as O1 does, and refers to S5's finding.

---

## 12.9 How you know you are compliant

Table 12.7 lists, for each debris requirement, the verification method, the evidence and the review gate at which it closes.

**Table 12.7** — Verification of EOSAT-1's debris-mitigation requirements.

| Requirement | Method | Evidence | Gate |
|---|---|---|---|
| Residual lifetime ≤ 5 yr after end of operational life (D10) | Analysis, two models, stated solar case | Lifetime report (Table 12.4, Figure 12.2) | CDR; re-done at the end-of-life review |
| Disposal velocity change available | Analysis; telemetry | Δv budget; `prop.dv_remaining` ≥ 40 m/s, with 170 h of firing life and 500 starts held (prop.yaml policy) | CDR; monitored in Phase E |
| Disposal probability ≥ 0.90 (D11) | Analysis (reliability) | Block model with sourced data | CDR |
| Collision probability (D6, D7) | Analysis with a recognised tool | DAS or DRAMA report | CDR |
| Environment assessment within 30 km (D1) | Analysis | Tool report against the catalogue at application | Application |
| Conjunction and avoidance plan (D8) | Inspection | Procedure, thresholds, contacts | ORR |
| SSA registration and 24/7 contact (D4, D5) | Record; demonstration | Registration; contact drill | LRR |
| Minimum dimension (D9) | Inspection | Drawing with tolerance | PDR |
| RSSSA disposal plan (Sch. 1 item 12) | Analysis and inspection | Table 12.3 items with methods | Application |
| Passivation and cessation (IADC §5.2.1; RR No. 22.1) | Test on the ground; operations | AIT inhibit tests; EOL-001, EOL-002 records | AR; end of life |

---

## Summary

| Topic | Key points |
|---|---|
| Chain of instruments | IADC Rev. 4 (25 yr, ≥90 %, passivation) and the LTS guidelines are guidelines; ISED's SMSE-009-26 and N2 ss. 15–16 make them conditions; RSSSR Sch. 1 item 12 asks for a disposal plan with casualty risk |
| ISED decisions | D1–D3 environment assessment; D4–D5 SSA registration and 24/7 contact; D6–D7 collision probability < 0.001 / < 0.01; D8 avoidance plan; D9 ≥ 10 cm; D10 five years; D11 ≥ 90 %; D15 propulsion above 600 km; D19 binds satellites launched from 2028 |
| End of operational life | Includes an unrecoverable anomaly, so the five-year clock can start on the day of an early failure |
| EOSAT-1 lifetime | 4.95 / 14.15 yr natural (mean / solar minimum); 34.32 m/s to 513 × 390 km; 1.46 / 4.17 yr residual; 0.83 yr margin |
| Model spread | SpaceCDF (NRLMSIS 2.1, SWPC prediction) estimates 4.59–4.93 yr for the disposal orbit; NRLMSIS at sustained F10.7 = 70 gives 7.2 yr; state the model and the case |
| Reliability | Illustrative block model gives 0.8552 < 0.90; the shared series blocks dominate |
| Collision and casualty | Screening P_c 7.25 × 10⁻⁷ (> 10 cm) and 3.63 × 10⁻⁵ (< 10 cm); screening E_c 2.69 × 10⁻⁵ (1 in 37 224) on an assumed list; tool runs and L2's analysis still needed |
| Findings | L1-DR-15 margin vs model spread; L1-DR-16 disposal probability; L1-DR-17 "controlled re-entry" wording; L1-DR-18 minimum dimension at the limit |

---

## Problems

1. **Disposal to a 4.0-year residual life.** Using the method of Worked example 12.1, find the perigee and velocity change that give a residual lifetime of 4.0 years at solar minimum. How much more iodine does it use than the 390 km design, how many more arcs does it need, and what limits the option?

2. **Which decisions apply?** EOSAT-1 slips and launches on 15 March 2029. Using D18 and D19, state which of the updated licensing requirements and which conditions now apply, and list the three analyses that must be added to the application compared with a 2026 launch.

3. **SSA operations card.** Write the outline of an operations card that implements D4, D5 and N2 section 16 for EOSAT-1: entry conditions, steps (registration, ephemeris upload after each orbit determination and manoeuvre, alert response with a threshold, end-of-operations notice) and the record each step leaves.

4. **Disposal reliability.** Using Table 12.5, compute the probability of successful disposal if a second thruster is added in parallel. Then find the reliability that the attitude-control block alone would need for the original design to reach 0.90.

5. **Wording.** Compare the clock in FCC 22-74 and §25.283(e) ("end of mission") with ISED's "end of operational life". For a satellite that loses its attitude control permanently six months after launch, state when each clock starts and whether EOSAT-1 would comply in each case.

6. **Closed-form lifetime.** Use the single-scale-height formula of §12.4.1 to estimate the lifetime from a circular 450 km orbit at mean activity (CIRA-72: 1.585 × 10⁻¹² kg/m³ at 450 km, H = 60.828 km). Compare it with the integrated value and explain the sign of the difference.

7. **Collision probability for a tumbling spacecraft.** Repeat the large-object screening of §12.5.1 with L2's tumbling-average cross-section of 0.214 m² over the two-year operational life. By what factor does the area change the answer, and does the conclusion change?

8. **A short campaign.** The disposal campaign ends after 30 m/s, about 401 arcs, because both neutraliser filaments fail. Find the perigee reached and the residual lifetime at solar minimum. Is the satellite compliant, and what does the final debris-mitigation report to ISED say?

## Answers

1. Perigee 386.5 km, Δv 35.31 m/s impulsive, 36.63 m/s as arcs (35.31 / 0.964). That is 472.3 arcs against 459.1, 13 more, and 39.5 g of iodine against 38.4 g by the rocket equation at 1165 s, about 1.1 g more (100.6 g against 97.8 g at the simulator's 213 mg per arc). There is iodine to spare; the limits are the thruster's starts and the extra day of campaign.
2. A launch on 2029-03-15 is after both candidate D19 dates (2028-04-01 and 2028-06-23), so the updated conditions apply, as do the new application requirements (D18). Added analyses: the 30 km environment assessment (D1), the per-satellite collision assessment with a recognised tool (D6–D7) and the disposal-probability demonstration (D11); in addition, SSA registration becomes a condition.
3. Key steps: register before L-60 days; upload ephemerides within one pass of each orbit determination and before and after each day of disposal arcs; respond to any alert above the stated threshold within the planning lead time (reservoir warm-up of about 13 min, then a 26 min arc for 0.1 m/s, plus arming); notify the service at end of operations (EOL-003 Step 3). Records: registration confirmation, upload log, alert log, end notice.
4. 0.8894 with two thrusters (two "thruster, power unit and grids" blocks in parallel). For 0.90 with one thruster, the attitude-control block needs R = 0.90 × 0.95 / 0.8552 = 0.9998, which is not credible for a single string: the design needs a passive path or better shared blocks.
5. FCC: end of mission, the time the spacecraft can no longer perform collision avoidance, which for a satellite without attitude control is the failure; ISED: end of operational life, which by para. 99 includes the unrecoverable anomaly. Both start at the failure, six months after launch. EOSAT-1 then decays naturally: 4.95 years at mean activity and 14.15 at solar minimum, so it does not comply under a solar-minimum assessment in either regime.
6. 1.82 years by the closed form against 1.67 years integrated; the closed form is longer because the scale height decreases below 450 km.
7. 2.22 × 10⁻⁶, about three times the 7.25 × 10⁻⁷ for 0.070 m²; still more than two orders of magnitude below 10⁻³.
8. Perigee 405.3 km after about 401 arcs, residual lifetime 4.97 years at solar minimum: compliant under the compliance case, but by 0.03 years, well inside the spread between models (§12.4.2); compliant at mean activity by a wide margin. The report states the velocity change achieved, the orbit, both lifetimes with the method, the cause of the stop, and that the five-year condition is met under the solar-minimum case with almost no margin.

---

## References

Keys refer to SOURCES.md. Regulatory statements are as of 1 December 2026.

- [ISED-SMSE-009-26] ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation*, SMSE-009-26, April 2026 (cited as SMSE-005-26 in CPC-2-6-02 Issue 7). https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486
- [ISED-SMSE-013-24] ISED, *Consultation on Changes to Licensing Requirements and Conditions of Licence on Space Debris Mitigation*, SMSE-013-24, 13 December 2024. https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2245
- [ISED-N2] ISED, *N2 – Space Station Licences*, modified 24 April 2026, ss. 15, 16, 19.3. https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/1372
- [ISED-CPC-2-6-02] ISED, *CPC-2-6-02*, Issue 7, April 2026.
- [CA-RSSSR] *Remote Sensing Space Systems Regulations*, SOR/2007-66, s. 12 and Schedule 1 item 12 (current to 2026-11-12). https://laws.justice.gc.ca/eng/regulations/SOR-2007-66/FullText.html
- [UN-OST] *Outer Space Treaty*, 1967, Art. VI.
- [UN-LTS] COPUOS, *Guidelines for the Long-term Sustainability of Outer Space Activities*, A/74/20 Annex II, 2019.
- [IADC-R4] IADC, *IADC Space Debris Mitigation Guidelines*, IADC-02-01 Rev. 4, 16 January 2025.
- [ISO-24113] ISO 24113:2023 (closed; further reading only).
- [ECSS-U-AS-10C] ECSS, *Adoption Notice of ISO 24113*, Rev. 2, 9 February 2024.
- [NASA-STD-8719.14] NASA, *Process for Limiting Orbital Debris*, NASA-STD-8719.14C, 5 November 2021.
- [NASA-CA-HB] NASA, *NASA Spacecraft Conjunction Assessment and Collision Avoidance Best Practices Handbook*, Volume 1, Rev. 2 (20205011318/REV2-VOL1), 1 August 2026.
- [ESA-SDM-REQ] ESA, *ESA Space Debris Mitigation Requirements*, ESSB-ST-U-007 Issue 1, 30 October 2023 (Rev. 1, 23 October 2025); [ESA-SDM-CVG] ESA, *ESA Space Debris Mitigation Compliance Verification Guidelines*, ESSB-HB-U-002 Issue 3, 27 June 2025.
- [US-FCC-22-74] FCC, Second Report and Order, FCC 22-74, 2022.
- [US-47CFR25] 47 CFR Part 25, §25.122.
- [TC-LAUNCH-REQ] Transport Canada, application requirements for launch authorisation, draft v0.4.
- Vallado, D. A., *Fundamentals of Astrodynamics and Applications*, exponential atmosphere table (the configuration's density model). Further reading; not open access.
