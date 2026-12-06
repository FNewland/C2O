# Chapter 1 — Space as a Shared Environment

> **Recommended background.** D1, *Concurrent Spacecraft Design*, Chapter 7 (orbit selection and the debris rules) and Chapter 3; O1, *Spacecraft Mission Operations*, Chapter 19 (end of life and disposal). The UN *Guidelines for the Long-term Sustainability of Outer Space Activities* (A/74/20, Annex II) are short and free; read paragraphs 1 to 10 before this chapter.

A spacecraft is built by one team, paid for by one owner and licensed by one State, but the orbit it flies through is used by everyone else at the same time and by everyone who comes after. Its launch puts exhaust into an atmosphere that all of us breathe under, its re-entry drops whatever survives onto ground where people live, and its brightness and radio emissions reach observatories that never agreed to host it. This book is about the engineering of those effects: how a design team sizes them, limits them, proves to others that it has done so, and hands the result to operations.

This first chapter sets out the problem. It defines what "sustainable" means for space activities in the terms that governments and agencies have agreed, splits it into three engineering dimensions, explains why orbital space behaves like a shared resource that is easy to overuse, maps the people and instruments that act on a mission, and introduces EOSAT-1, the 6U Earth-observation CubeSat that every chapter uses as its worked example.

## Learning objectives

By the end of this chapter, you will be able to:

1. Define the long-term sustainability of outer space activities in the terms of the UN guidelines of 2019, and distinguish its three engineering dimensions: the orbital environment, the Earth's environment (launch, re-entry and manufacturing), and the sky and spectrum.
2. Explain why orbital space behaves as a common-pool resource, and state the externality that one mission imposes on others in terms an engineer can compute.
3. Map the actors (operators, agencies, regulators, insurers, astronomers, the public) and the instruments that bind each (guidelines, standards, agency requirements, licence conditions, charters and ratings).
4. List EOSAT-1's sustainability-relevant design facts and find each one in the configuration files.

---

## 1.1 What "sustainable" means for space activities

### 1.1.1 The UN definition and the 2019 guidelines

The word "sustainable" is used loosely in the space sector, so this book starts from the definition that States have agreed. In June 2019 the Committee on the Peaceful Uses of Outer Space (COPUOS) adopted a set of voluntary *Guidelines for the Long-term Sustainability of Outer Space Activities*, published as Annex II of its report to the General Assembly [UNLTS2019]. Paragraph 5 of the annex defines the long-term sustainability of outer space activities as the ability to keep conducting space activities indefinitely, in a way that gives equitable access to the benefits of space for peaceful purposes and meets the needs of present generations while preserving the outer space environment for future ones.

Several features of the definition matter to an engineer. The first is the time horizon: "indefinitely" means that an activity that is safe for its own five-year life but degrades the environment for the next fifty does not qualify. The second is equity. The guidelines say in their opening paragraphs that orbital space is a finite resource used by a growing number of States and private entities, and that developing countries have a particular interest in it. A shell filled by early users is a shell closed to later ones. The third is that the definition speaks of preserving the *environment* of outer space, which goes beyond the safety of one's own spacecraft. Collision avoidance protects your satellite; disposal protects everyone else's.

The annex contains 21 guidelines in four groups. Group A covers the policy and regulatory framework (national regulation, supervision of non-governmental operators, equitable use of the radio spectrum and orbital regions, registration). Group B covers the safety of space operations: sharing contact information and orbital data, improving the accuracy of orbital data, conjunction assessment during all orbital phases of controlled flight, pre-launch conjunction assessment, space weather data and models, design and operation of space objects regardless of their size, the risks of uncontrolled re-entry, and precautions when using lasers. Group C covers international cooperation, capacity-building and awareness. Group D covers research, including guideline D.2 on new measures to manage the debris population in the long term [UNLTS2019].

*[Source: UNLTS2019, A/74/20 Annex II, paragraphs 1–10 and the list of guidelines A.1–D.2]*

The guidelines are addressed to States and international organisations, and they are voluntary. They become engineering requirements by two routes: a State writes them into its licensing law and the conditions of licence it attaches to a spacecraft, or an agency writes them into the requirements it imposes on its own projects. Chapter 4 follows both routes in detail. For now it is enough to see that the 2019 guidelines are the umbrella under which the more specific instruments sit. The earlier UN *Space Debris Mitigation Guidelines* [UNSDMG2010], endorsed by the General Assembly in December 2007, are the debris-specific part of that umbrella, and they in turn draw on the guidelines of the Inter-Agency Space Debris Coordination Committee (IADC), first issued in 2002 [IADC2025].

### 1.1.2 Three dimensions: orbit, Earth, sky and spectrum

For design work it helps to separate three dimensions, because each has different physics, different stakeholders and different instruments (Figure 1.1).

**The orbital environment.** This is the dimension most people mean by "space sustainability": the population of objects in orbit, the collisions and break-ups that add to it, and the measures that limit them. Its physics is that of drag, orbital lifetime, collision rates and fragmentation. Its measures are the familiar debris-mitigation list: do not release objects, prevent break-ups, avoid collisions, dispose of the spacecraft at end of life, make it trackable and share its orbit. Chapters 2 to 10 deal mainly with this dimension.

**The Earth's environment.** A space mission affects the Earth at both ends. Launch puts combustion products, including black carbon and alumina, into the stratosphere; re-entry deposits metal oxides in the upper atmosphere and, when parts survive, puts people and property at risk on the ground. Manufacturing, test and ground operations have the ordinary footprint of any industrial product. The physics here is atmospheric chemistry, aerothermal demise and life-cycle assessment. The instruments are re-entry safety requirements, such as ESA's limit of 10⁻⁴ expected casualties per re-entry [ESSBSTU004], and, more recently, life-cycle assessment practice [ESALCAHB]. Chapters 8 and 12 deal with this dimension.

**The sky and spectrum.** Satellites reflect sunlight and leave streaks on astronomical images; their transmitters, and especially their sidelobes and out-of-band emissions, can blind radio telescopes. A spacecraft that stays bright, or keeps transmitting after its mission, uses up a shared resource (dark sky and quiet spectrum) in the same way that a dead satellite uses up an orbit. ESA now requires its projects to quantify the visual brightness of their designs [ESSBSTU007, 5.6], using the target of the Dark and Quiet Skies recommendations [DQSCRP17]. The Radio Regulations already required that every space station can have its emissions ceased by telecommand (O1 Chapter 19). Chapter 11 deals with this dimension.

![Figure 1.1](figures/out/fig_l2_1_1_dimensions.png)

**Figure 1.1** — The three engineering dimensions of space sustainability under the UN long-term sustainability guidelines, with the pressures on each and the main instruments that act on them. The rating and charter instruments at the bottom span all three.

*[Source: UNLTS2019; IADC2025; ESSBSTU007; ESSBSTU004; DQSCRP17; ESALCAHB]*

The three dimensions interact, and some of the hardest design decisions sit on the boundaries between them. Design for demise reduces the risk to people on the ground by making the spacecraft burn up completely, but complete demise turns more of its mass into aluminium oxide in the upper atmosphere [Ferreira2024]. A low operational orbit cleans itself quickly, which is good for the orbital environment, but needs more propellant for drag make-up and therefore a larger launch share. A low-reflectance coating reduces brightness but changes the thermal balance. None of these trades has a universal answer; each has to be computed for the mission at hand.

### 1.1.3 Sustainability, safety and security: overlaps and differences

Safety, sustainability and security are often used together and should be kept apart.

*Safety* concerns harm to people and to one's own and others' assets in the near term: a collision during the mission, a casualty from re-entering debris. Safety requirements are usually expressed as probabilities over a mission or an event (a casualty expectation per re-entry, a collision probability per conjunction).

*Sustainability* concerns the state of the shared environment over the long term. Its requirements are about what the mission leaves behind: the orbital lifetime after the end of the mission, the passivation of stored energy, the cumulative probability that the dead spacecraft is hit and fragments. A mission can be perfectly safe during its five years of operation and still be unsustainable if it leaves a 25-year derelict in a crowded shell.

*Security* concerns intentional harm: anti-satellite tests, jamming, cyber attack. Security and sustainability overlap where intentional acts create debris; the IADC guidelines ask that intentional destruction that creates long-lived debris should not be planned or conducted [IADC2025, 5.2.3]. Security as such is outside the scope of this book, and so is most of space law; volume L1, *Space Law, Licensing and Export Control*, takes those topics.

The three overlap in practice because the same measures serve more than one. A trackable spacecraft with a shared ephemeris is safer (others can avoid it), more sustainable (conjunction assessment works on it after the mission) and easier to attribute. A spacecraft that can stop its transmitters protects the spectrum and closes a security hole. When a requirement could be justified under more than one heading, this book assigns it to the dimension whose instrument states it, so that verification evidence has one owner.

---

## 1.2 Orbital space as a commons

### 1.2.1 Rivalry without exclusion: why debris is an externality

Economists sort goods by two properties: whether one user's consumption reduces what is available to others (*rivalry*), and whether a user can be prevented from consuming (*excludability*). A good that is rivalrous but non-excludable is a *common-pool resource*. A fishery, groundwater, grazing land and the atmosphere's capacity to absorb carbon dioxide are the classic examples, and low Earth orbit belongs with them.

Orbital space is rivalrous because the collision risk of every object in a shell rises with the number of objects in it. Chapter 2 derives the rate: the expected number of collisions per year of one object of cross-section $\sigma$ moving at relative speed $v_\mathrm{rel}$ through a shell of spatial density $n$ is

$$\lambda = n\,\sigma\,v_\mathrm{rel}$$

and the total collision rate among $N$ similar objects in a shell of volume $V$ grows as $N^2$:

$$C = \frac{1}{2}\frac{N^2}{V}\,\sigma\,v_\mathrm{rel}$$

Adding one object raises the collision rate of each of the $N$ others by $\sigma v_\mathrm{rel}/V$. The new object's own risk is roughly equal to the risk it adds for everyone else combined, $N\sigma v_\mathrm{rel}/V$, but the operator pays only the first and bears the cost of the second only if a collision happens to involve its own spacecraft. That difference between private and social cost is an *externality* in the economist's sense.

Orbital space is non-excludable in practice. The Outer Space Treaty makes the exploration and use of outer space free for all States, as the UN guidelines recall from its Article I, and it excludes national appropriation, so no one can be given ownership of a shell and the right to keep others out. A State licenses its own operators, and the International Telecommunication Union coordinates frequencies and geostationary slots, but there is no owner of the 500 km shell who could set a price for using it. The guidelines recall these principles in their context section [UNLTS2019, paragraphs 7–8]; L1 treats the treaty itself.

The externality has a time dimension that a fishery does not have. A dead spacecraft at 513 km keeps adding to the collision rate until drag removes it, years after its owner has stopped paying any attention. The cost it imposes is therefore proportional to the product of its cross-section and the time it spends in the shell, and the post-mission part of that time is decided entirely at the design stage, by the choice of orbit and the provision for disposal. Chapter 10 builds this into an area-time product and an environmental index. For EOSAT-1 the area-time product falls by a factor of 2.0 at mean solar activity and 2.6 at solar minimum when the planned disposal is carried out (NUMBERS.md H6c). That factor is the size of the externality the disposal design removes.

A second time effect makes the commons fragile. Fragments from one collision are themselves new objects that can collide, so above a certain density the population can grow even if nothing more is launched. Chapter 2 derives this from a one-shell source and sink model and shows how close the shells around EOSAT-1 are to that condition. ESA's annual environment report finds that, in the most crowded LEO regions, the debris population would keep growing from collisions even with no new launches [ESASER2026].

*[Source: UNLTS2019 Annex II, paragraphs 1, 7, 8; ESASER2026; NUMBERS.md H6]*

### 1.2.2 Lessons and limits of the planetary-boundary analogy

Rockström and colleagues proposed in 2009 that the Earth system has a "safe operating space" bounded by thresholds in nine processes, such as climate change and biodiversity loss, beyond which abrupt and possibly irreversible change becomes likely [Rockstrom2009, further reading]. The "doughnut" framing used in sustainable-economics teaching adds a social floor below which human needs are not met, so that a sustainable economy lives in the ring between the floor and the ecological ceiling. Several authors have carried the idea into orbit: a shell has a *capacity*, a number of objects or a rate of activity it can hold without runaway growth, and sustainable use means staying under it [DAmbrosio2023, further reading]. ESA's space environment health index, introduced in 2025, is built on the same intuition, with a threshold value of 1 marking sustainable use and a current value of about 4 [ESAHealthIndex2025].

The analogy teaches three useful things. It frames sustainability as a constraint on the total activity of all users, so that a single mission's compliance is necessary but not sufficient. It forces the question of how the capacity is shared, which is the equity question of the UN definition. And it shows why measures must be taken before the threshold is crossed: a cascade, like a climate tipping point, does not reverse when the cause stops.

The analogy also has limits that an engineer should state when using it.

- **The ceiling is a model output.** Planetary boundaries rest on palaeoclimate records and Earth-system science; orbital capacity rests on evolutionary debris models whose inputs (future launch rates, compliance, break-up statistics) are assumptions. Two credible models can disagree by a large factor. Chapter 2 §2.4.3 and Chapter 10 come back to this.
- **The floor is hard to define.** The social floor of the doughnut is a list of human needs. For orbital space it might be the access of developing countries, the needs of science, or the services that society depends on, such as weather and navigation. None of these is a number a design team can verify.
- **Removal is possible.** Orbital debris below about 600 km is removed by the atmosphere within years to decades, and active removal is technically feasible, so the system is less irreversible than the climate in the lower shells and far more so in the upper ones.

A useful working position for a design team is to treat the capacity argument as the reason for the rules, and the rules themselves (five years, 90 %, 10⁻⁴) as the requirements to verify. Chapter 10 returns to capacity when it computes EOSAT-1's share of it.

---

## 1.3 Who acts and what binds them

### 1.3.1 Voluntary guidelines, standards, licence conditions and agency requirements

A mission meets sustainability requirements because someone with authority over it has made them binding. It helps to map the actors and the instruments before reading any of them in detail.

**The operator** builds or buys the spacecraft and flies it. It writes the space debris mitigation plan, carries out disposal and reports. For EOSAT-1, a university team, the operator is the university; for a commercial constellation it is the company.

**The State** of the operator, as the State responsible under international law, licenses the operator. In Canada the spectrum licence is issued by Innovation, Science and Economic Development Canada (ISED), whose April 2026 decision SMSE-009-26 changed the debris-mitigation conditions of space station licences [ISEDSMSE00926]; an Earth-observation satellite also needs a licence under the Remote Sensing Space Systems Act (O1 Chapter 19). In the United States the Federal Communications Commission (FCC) imposes the debris rules on the satellites it authorises [FCC2274]. The State also registers the object with the UN Secretary-General [RegConv1975].

**Agencies** act twice: as operators of their own missions, bound by their own internal requirements, and as authors of the technical guidance that regulators borrow. ESA's *Space Debris Mitigation Requirements* (ESSB-ST-U-007) bind ESA projects under the agency's 2023 policy [ESSBSTU007; ESAIPOL2023]; NASA's process standard NASA-STD-8719.14C does the same for NASA missions [NASASTD871914C]. Agencies cooperate in the IADC, whose guidelines are the technical consensus behind most of the other instruments [IADC2025].

**Standards bodies** turn the consensus into requirement text that a contract can call up. ISO 24113 is the international standard for debris mitigation; European projects reach it through the ECSS adoption notice ECSS-U-AS-10C [ISO24113, further reading; ECSSUAS10C].

**The launch provider** carries its own obligations (disposal of its upper stage) and imposes interface rules on the spacecraft, for example on what may be released during deployment.

**Insurers and investors** price the risk of a mission and may ask for evidence of debris mitigation as a condition. **Astronomers**, through the International Astronomical Union and national observatories, are the main external stakeholders of the sky and spectrum dimension. **The public** is the stakeholder of re-entry safety and, increasingly, of the atmospheric effects of launch and re-entry.

Each instrument binds in a different way, summarised in Table 1.1.

**Table 1.1** — Kinds of instrument and how each binds a project.

| Kind | Example | Who it binds directly | How it reaches a project | Typical form of requirement |
|---|---|---|---|---|
| International guideline | UN LTS guidelines (2019); UN debris guidelines (2007); IADC Rev. 4 (2025) | States and agencies, voluntarily | Written into national licensing or agency requirements | Qualitative measures; some numbers (25 years, 90 %, 10⁻⁴) |
| Standard | ISO 24113:2023 via ECSS-U-AS-10C Rev. 2 | Nobody, until called up | Contract or agency requirement calls it up | "Shall" statements with verification methods |
| Agency requirement | ESSB-ST-U-007; NASA-STD-8719.14C | The agency's own projects and suppliers | Applicable document in the project's requirements | "Shall" statements; waivers by a board |
| Licence condition | FCC 22-74 (47 CFR §25.283); ISED SMSE-009-26 | The licensee | Condition attached to the licence; enforced by the regulator | Numerical limits; reporting deadlines |
| Charter or rating | Zero Debris Charter; Space Sustainability Rating | Signatories or applicants, voluntarily | Reputation, procurement preferences, insurance | Commitments or scored criteria |

*[Source: UNLTS2019; UNSDMG2010; IADC2025; ECSSUAS10C; ESSBSTU007; ESAIPOL2023; NASASTD871914C; FCC2274; ISEDSMSE00926; ZeroDebrisCharter2024; SSR2021]*

The practical consequence is that one project can be bound by several instruments at once, with different numbers for the same measure. A Canadian university satellite launched on a US rideshare and built to ESA practice may face ISED's five-year disposal limit, the FCC's five-year rule if it uses US-licensed frequencies or ground stations, and the IADC's 25-year ceiling as the international background. Chapter 4 shows how to build the compliance matrix that resolves this, by identifying for each measure the *governing* (most demanding) requirement.

### 1.3.2 Market and reputational instruments: charters and ratings

Charters and ratings, the newer instruments, act through reputation and the market instead of law.

The **Zero Debris Charter** grew out of ESA's zero-debris approach, which the ESA Council endorsed at ministerial level in November 2022 and which ESA turned into a policy in November 2023 [ESAIPOL2023; ESAZeroDebris2023]. The charter was opened for signature at the Space Summit in Seville in November 2023, and the first twelve countries signed it in May 2024 [ZeroDebrisCharter2024]. It is a non-binding statement of shared aims, with the goal of being debris-neutral by 2030; signatories include agencies, companies and research organisations.

The **Space Sustainability Rating** (SSR) scores a mission against published criteria, in six modules covering the mission's environmental index, detectability and identification, collision avoidance, data sharing, the application of standards, and the use of external services, with a weight for each and a factor that rewards verifiable answers [SSR2021]. A rating is awarded by its operator on application; Chapter 14 explains the method and what a self-assessment can and cannot claim.

Ratings and charters matter to an engineer because they often ask for more than the law: the SSR rewards a short post-mission lifetime, a retroreflector or a published ephemeris even where no licence requires them. They also ask for *evidence*, scored by how verifiable it is, which pushes a team to produce the same analyses a regulator would want.

---

## 1.4 EOSAT-1 as the flight example

### 1.4.1 The spacecraft and its orbit

EOSAT-1 is the example spacecraft of the whole series: a 6U Earth-observation CubeSat with a four-band ocean-colour imager (443, 560, 665 and 865 nm), flown in the open simulator in `sim/` and operated with the cards of O1. Its configuration files are the authority for every value in this book; where L2 needs a value they do not define, it is introduced once in `EOSAT1_EXTENSIONS.md` and marked [EXTENSION] where first used.

The orbit is sun-synchronous at a mean geodetic altitude of 513 km and an inclination of 97.39°, with a local time of the ascending node near 10:00 (`orbit.yaml`). The orbit is defined by a two-line element set with epoch 20 August 2026, and the mean altitude of 513 km is what the simulator's propagator gives over an orbit (503 to 530 km). The series baseline notes that a TLE's mean motion corresponds to a different altitude if converted naively, and D3 owns that explanation; L2 uses 513 km throughout, as the configuration does.

The spacecraft has a dry mass of 12.0 kg and carries 0.378 kg of iodine, stored as a solid in an NPT30-I2-class gridded-ion thruster, for 12.378 kg wet (`prop.yaml`). The single thruster gives 0.80 mN at 60 W with a specific impulse of 1165 s, and fires in 20-minute arcs, one per orbit. It replaced a 0.33 N LMP-103S monopropellant module on 4 December 2026, because that module would have been a Canadian controlled good. The propulsion was originally meant only for collision avoidance and some drag make-up, and in October 2026 the owner extended its role to the end-of-life disposal of card NOM-014. That ruling is the reason EOSAT-1 can meet a five-year disposal limit, as this book will show in detail.

The bus measures 0.100 × 0.226 × 0.366 m (`geometry.yaml`). Two deployable wings, each of two panels of 0.209 × 0.342 m, unfold from the ±Y faces and are turned about the Y axis by a solar array drive. With the wings deployed the spacecraft spans 1.062 m. The power system stores 100 Wh in a lithium-ion battery (`eps.yaml`); four reaction wheels with a rotor inertia of 5.2 × 10⁻⁵ kg·m² each run at a bias speed of 1 200 rpm (`aocs.yaml`). The spacecraft transmits in S-band (2 200 MHz downlink, 2 025 MHz uplink) and carries a separate 1 W UHF beacon at 437.5 MHz (`ttc.yaml`).

The ballistic coefficient used for every lifetime in this book is $B = m/(C_D A)$ = 77.9 kg/m², from the dry mass, a drag coefficient of 2.2 and a drag area of 0.07 m². The series baseline records that this area is smaller than the bus's own ram-facing face, 0.226 × 0.366 = 0.0827 m², and that volume S5, *Orbit Determination, Control and Propulsion*, owns the corrected value. L2 keeps 77.9 kg/m² for compliance numbers because it is the configuration value, and shows the sensitivity in Chapter 3. The smaller area gives a longer computed lifetime, so the choice is conservative for disposal compliance.

### 1.4.2 EOSAT-1's sustainability data sheet

**Worked Example 1.1 — EOSAT-1's sustainability data sheet.**

*Purpose.* A regulator, an agency board or a rating body asks first for a short list of facts about the mission: where it flies, how big and heavy it is, how long it will stay up, how it will be disposed of, what energy it stores and what it emits. The data sheet collects these facts in one table, each traced to the file and key it comes from. Appendix A extends it to every value used in the book.

*Inputs.* The EOSAT-1 configuration as on disk on 1 December 2026: `orbit.yaml`, `geometry.yaml`, `subsystems/prop.yaml`, `aocs.yaml`, `eps.yaml` and `ttc.yaml`; the baseline numbers H1 to H4 of NUMBERS.md.

*Method.* The script `analysis/ch01_datasheet.py` reads each value from its file, computes the few derived quantities (period, circular speed, wet mass, propellant fraction, deployed span), and checks them by a second route. The lifetime and disposal values are taken from `analysis/00_baseline_check.py`, which reproduces the configuration's own method; Chapter 3 derives that method.

*Result.* Table 1.2.

**Table 1.2** — EOSAT-1 sustainability data sheet (summary; full version in Appendix A).

| Item | Value | Source (file: key) |
|---|---|---|
| Orbit | Sun-synchronous, 513 km mean geodetic altitude, i = 97.39°, LTAN about 10:00 | orbit.yaml: `altitude_km`, `inclination_deg`, header |
| Orbital period | 94.88 min (Kepler, 513 km above the equatorial radius); 94.49 min from the TLE mean motion | derived; orbit.yaml: `tle_line2` |
| Circular speed | 7 605 m/s | derived |
| Mass | 12.0 kg dry, 0.378 kg iodine, 12.378 kg wet (propellant 3.05 % of wet mass) | prop.yaml: `sc_dry_mass_kg`, `propellant_mass_kg` |
| Envelope | Bus 0.100 × 0.226 × 0.366 m; deployed span 1.062 m | geometry.yaml: `bus.size_m`, `wings` |
| Largest dimension (trackability) | 0.366 m | geometry.yaml |
| Ballistic coefficient | 77.9 kg/m² (C_D 2.2, A 0.07 m²) | prop.yaml header; aocs.yaml: `disturbances.cd` |
| Natural lifetime from 513 km | 4.95 yr (mean activity); 14.15 yr (solar minimum) | NUMBERS.md H1 |
| Disposal | Perigee lowered to 390 km with 34.32 m/s impulsive, 35.60 m/s as 459 arcs over 30.1 days (card NOM-014) | prop.yaml header; NUMBERS.md H2 |
| Residual lifetime after disposal | 1.46 yr (mean activity); 4.17 yr (solar minimum) | NUMBERS.md H3 |
| Disposal share of Δv capability | 10.0 % of 354.3 m/s; reserve of 40 m/s, 170 h and 500 starts kept from mid-mission | NUMBERS.md H4 |
| Propulsion | Iodine gridded-ion thruster, 0.80 mN at 60 W, Isp 1165 s; no pressurant | prop.yaml |
| Stored energy at end of life | Battery 100 Wh with no disconnect; four wheels; solid iodine (no stored energy) | eps.yaml; prop.yaml; aocs.yaml |
| Emissions | S-band 2 200 MHz downlink; UHF beacon 437.5 MHz, 1 W | ttc.yaml |
| End-of-life cards | NOM-014 (disposal burns), EOL-001 (passivation), EOL-002 (transmitters off), EOL-003 (close-out) | procedures/nominal; O1 Ch. 19 |
| Retroreflector | None fitted [EXTENSION X-7] | absence in configuration |

*[Source: analysis/ch01_datasheet.py output; NUMBERS.md H1–H4; EOSAT1_EXTENSIONS.md X-7]*

*Check.* The derived values are checked by a second route. The wet mass is the sum of dry mass and propellant, 12.0 + 0.378 = 12.378 kg, as `prop.yaml` states. The ballistic coefficient recomputed from mass, drag coefficient and area, 12.0/(2.2 × 0.07), gives 77.9 kg/m². The period from Kepler's third law, 94.88 min, differs by 0.40 min from the 94.49 min implied by the TLE's 15.24 revolutions per day; the difference is the one the series baseline assigns to D3 (an SGP4 mean motion is not the osculating period of an orbit at the mean geodetic altitude) and has no effect on any sustainability number. The lifetime and disposal values agree with those of O1 Chapter 19, which rounds them to 5.0, 14.2, 34.3, 1.5 and 4.2.

*Discussion.* A few entries in the table are already enough to see the shape of EOSAT-1's sustainability case. Its natural lifetime at solar minimum, 14.15 years, is inside the 25-year ceiling of the international guidelines but nearly three times the five-year limit that the FCC, ISED and ESA now apply, so the mission depends on its disposal burn. That burn takes about half of the propellant, so the reserve policy and the disposal reliability drive the design from Phase A onwards. And the 100 Wh battery has no disconnect, which makes passivation an operational procedure (card EOL-001) rather than a hardware feature. Chapters 3 to 7 take each of these in turn.

### 1.4.3 Where the decisions are made

Most of the numbers in Table 1.2 were fixed long before launch, and the most consequential ones in the first two phases. Figure 1.2 marks the sustainability decisions on EOSAT-1's life cycle, using the ECSS phase and review names that D1 and O1 use.

![Figure 1.2](figures/out/fig_l2_1_2_lifecycle.png)

**Figure 1.2** — EOSAT-1's life cycle from Phase 0 to Phase F, with ECSS reviews above the bar and sustainability decision points below. Under ESA's policy the debris mitigation plan is approved at the System Requirements Review and the report at the Acceptance Review (or a combined qualification and acceptance review). Not to scale.

*[Source: ESAIPOL2023, section 6.4; O1 Chapter 19; analysis/00_baseline_check.py]*

The choice of orbit in Phase 0 fixes the natural lifetime: once the team chose 513 km with a ballistic coefficient of 77.9 kg/m², a disposal capability became necessary under a five-year rule. The disposal design and the propellant reserve are sized in Phases A and B, and the ESA policy requires a first debris mitigation plan to be approved at the System Requirements Review [ESAIPOL2023, 6.4]. Passivation provisions, demise behaviour and trackability are verified in Phases C and D, and the debris mitigation report is approved at the Acceptance Review. In operations the team keeps the reserve, takes part in collision avoidance and reassesses disposal before any extension. Phase F executes the plan. Chapter 5 sets out what is due at each review.

---

## 1.5 How to use this book with D1, O1, O3 and L1

This book assumes the spacecraft design knowledge of D1, *Concurrent Spacecraft Design*, and takes several topics from neighbouring volumes only to the depth the sustainability work needs.

- **D1** introduces the orbit selection, debris rules and lifetime estimate of a Phase 0/A design (D1 Chapter 7). L2 deepens each into a verifiable analysis.
- **O1**, *Spacecraft Mission Operations*, owns the operation of the end-of-life cards NOM-014 and EOL-001 to EOL-003 (O1 Chapter 19). L2 owns the design behind them and the evidence that they will work.
- **O3**, *Space Situational Awareness Analysis*, owns the debris population and its modelling, conjunction mathematics, drag physics and re-entry prediction, with the open tool Orrery. L2 uses its results and teaches the mathematics only as far as the design and compliance work needs.
- **L1**, *Space Law, Licensing and Export Control*, owns treaty law, licensing procedure and export control. L2 states the technical content of licence conditions and leaves their legal reading to L1.
- **S5**, *Orbit Determination, Control and Propulsion*, owns EOSAT-1's drag area and the Δv consequence of correcting it; **D3**, *Space Environment*, owns the atmosphere models and the solar-activity cases (F10.7 = 70, 140 and 200 sfu).

Where a topic is shared, L2 owns the *requirement and its verification*: what a sustainable design must achieve and how one proves it. Every computed number has a script in `analysis/` and an entry in the volume's number log, and every figure has its own script in `figures/scripts/`, so a reader can rerun and change any result.

---

## Summary

| Topic | Main points |
|---|---|
| Definition | UN LTS guidelines (2019): the ability to conduct space activities indefinitely, with equitable access, preserving the environment for future generations; 21 guidelines in groups A–D |
| Three dimensions | Orbital environment (debris, collisions, disposal); Earth's environment (launch, re-entry, manufacturing); sky and spectrum (brightness, radio emissions) |
| Safety, sustainability, security | Near-term harm; long-term state of the shared environment; intentional harm. Measures often serve more than one |
| Commons | LEO is rivalrous and non-excludable; one object adds as much collision rate to others as it bears; post-mission time is fixed at design |
| Planetary-boundary analogy | Useful for framing capacity and equity; limited because capacity is a model output, the floor is undefined and lower shells clean themselves |
| Instruments | Guidelines, standards, agency requirements, licence conditions, charters and ratings; each binds by a different route |
| EOSAT-1 | 6U, 513 km SSO, 12.0/12.378 kg, B = 77.9 kg/m²; natural lifetime 4.95/14.15 yr; disposal 34.32 m/s to 513 × 390 km; residual 1.46/4.17 yr |

---

## Problems

1. **Classify the activities.** For each of the following, name the dimension (orbit, Earth, sky and spectrum) it affects most, and the kind of instrument (guideline, standard, agency requirement, licence condition, charter or rating) most likely to constrain it: (a) a rideshare launch of 40 CubeSats; (b) a drag sail deployed at end of life; (c) the sidelobes of a synthetic-aperture radar satellite; (d) a destructive anti-satellite test at 800 km; (e) a filing for a 4 000-satellite constellation; (f) a titanium tank that survives re-entry; (g) a CubeSat whose beacon cannot be switched off; (h) a satellite painted black; (i) a dispenser that releases a lens cover; (j) an operator that publishes its ephemerides. *Answer: there is room for argument on (b), (h) and (j); a defensible key is (a) Earth, licence/agency; (b) orbit, agency requirement; (c) spectrum, licence; (d) orbit, guideline (IADC 5.2.3); (e) orbit, licence; (f) Earth, agency requirement (10⁻⁴); (g) spectrum, licence (Radio Regulations); (h) sky, agency requirement (ESSB-ST-U-007 5.6) or rating; (i) orbit, agency requirement (release limits); (j) orbit, guideline (LTS B.2) and rating.*

2. **Externality in numbers.** The 500–525 km shell (volume 1.4917 × 10¹⁰ km³) holds 713.5 residence-weighted objects (Chapter 2). Take an effective collision cross-section of 4 m² for every pair and a mean relative speed of 9.923 km/s. Compute (a) the collision rate of one object per year and (b) the increase in the total collision rate of the shell when one more such object is added. Compare the two. *Answer: (a) λ = (712.5/1.4917 × 10¹⁰ km⁻³)(4 × 10⁻⁶ km²)(9.923 km/s)(3.156 × 10⁷ s) = 5.98 × 10⁻⁵ per year; (b) ΔC = Nσv/V = 5.99 × 10⁻⁵ per year. The two are equal to within one object in 714: every collision the new object takes part in is one it suffers and one it inflicts on someone else.*

3. **The data sheet.** Find in the configuration three values a regulator would ask for that are *not* in Table 1.2, and give the file and key of each. *Answer: examples are the tank pressure limits `interlocks.tank_p_min_bar` (6.0 bar) in prop.yaml; the battery capacity key `battery.capacity_wh` (100 Wh) in eps.yaml; the ground stations in orbit.yaml `ground_stations` (five polar sites); the beacon band `beacon.band_mhz` (435–438 MHz) in ttc.yaml.*

4. **Floor and ceiling.** Write one paragraph that applies the doughnut framing to the 500–525 km shell: what would the ceiling be, what would the floor be, and where does the analogy break? *Answer: the ceiling is a capacity (a population or activity level below which collisions do not outpace drag); the floor might be guaranteed access for new entrants and science; the analogy breaks because the ceiling is a model output, the floor is not measurable, and drag removes objects from this shell within years.*

5. **Who owns the question?** Assign each question to a volume of the series: (a) the probability of collision of a given conjunction; (b) whether EOSAT-1 needs a remote-sensing licence; (c) how long EOSAT-1 stays in orbit after the disposal burns; (d) which operator sends the de-orbit commands and in what order; (e) the corrected drag area of EOSAT-1. *Answer: (a) O3; (b) L1; (c) L2 (requirement and verification), using D3's atmosphere; (d) O1; (e) S5.*

6. **The 0.4-minute difference.** Explain in two sentences why the period computed from 513 km differs from the period implied by the TLE mean motion, and whether it matters to the lifetime numbers. *Answer: an SGP4 mean motion is a Brouwer mean element, which differs from the osculating period at the propagated mean geodetic altitude, so the two differ by a few tenths of a minute; lifetime is computed from altitude and density, so the difference does not enter it.*

7. **Commons with a clock.** EOSAT-1 has a flight drag area of 0.07 m². Using the natural and disposal lifetimes of Table 1.2 and a 2-year active phase, compute the area-time product with and without disposal at mean activity and at solar minimum, and the ratio. *Answer: without disposal 0.07 × 6.95 = 0.487 and 0.07 × 16.15 = 1.130 m²·yr; with disposal 0.07 × 3.46 = 0.242 and 0.07 × 6.17 = 0.432 m²·yr; ratios 2.0 and 2.6 (NUMBERS.md H6).*

---

## References

Keys refer to `SOURCES.md` of this volume, where each entry gives the full citation, URL and date checked.

DAmbrosio2023 (further reading); DQSCRP17; ECSSUAS10C; ESAHealthIndex2025; ESAIPOL2023; ESALCAHB; ESASER2026; ESAZeroDebris2023; ESSBSTU004; ESSBSTU007; FCC2274; Ferreira2024; IADC2025; ISEDSMSE00926; ISO24113 (further reading); NASASTD871914C; RegConv1975; Rockstrom2009 (further reading); SSR2021; UNLTS2019; UNSDMG2010; ZeroDebrisCharter2024; series volumes D1, O1, O3.
