# Chapter 14 — Licensing, Registration and Insurance at the Launch Interface

A launch provider will not integrate a spacecraft that has no right to transmit, no right to image the Earth if it carries a camera, and no State standing behind it. The documents that grant those rights are legal instruments, and the law behind them belongs to L1, *Space Law, Licensing and Export*. What belongs here is the interface: which authorisations the launch provider asks to see and when, which deadlines fall in the launch campaign, what data the registration needs and how to compute it from the orbit, how liability and insurance are divided in a launch contract, and how the debris rules become launch conditions. EOSAT-1 is treated as a Canadian spacecraft, licensed by Canada and registered by Canada, launched by a foreign provider from foreign territory (`[EXTENSION X10]`). The chapter builds its licensing schedule against the launch timeline of Chapter 12, computes its registration data from the TLE, and checks its disposal design against the five-year rule as a launch condition.

This chapter describes regulatory requirements as an engineer meets them at the launch interface. The series notice applies to all of it:

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

## Learning objectives

By the end of this chapter you will be able to:

1. List the authorisations a launch provider asks to see before integration for a CubeSat with radios and an imager, and place each on the launch timeline with its regulatory lead time.
2. Explain the terms launching State and State of registry, and compute the registration data of Article IV of the Registration Convention from an element set, including the nodal period.
3. Distinguish pre-launch, launch, in-orbit and third-party liability insurance, and explain how the cross-waivers of a launch contract divide the risks among the parties.
4. Show how a debris-mitigation rule becomes a launch condition, and check a disposal design against it.
5. Prepare the licensing schedule for a Canadian Earth-observation CubeSat on a foreign launch and identify the items to hand to L1.

---

## 14.1 Why the launch provider asks for your licences

### 14.1.1 The State behind the spacecraft

Under the Outer Space Treaty, States bear international responsibility for national activities in space, including those of non-governmental entities, and must authorise and continually supervise them; a State that launches or procures the launch of an object is internationally liable for damage it causes [OST]. The Liability Convention makes that liability absolute for damage on the surface of the Earth or to aircraft in flight (Article II) and fault-based for damage elsewhere, for example to another spacecraft (Article III) [LIAB]. A State that carries this liability wants to know what is launched in its name, and national licensing is how it finds out. That is the chain that ends at the launch provider's desk: the provider's own licence, from its own State, requires it to fly only payloads that are authorised, and its contract passes that requirement to the customer.

### 14.1.2 What the launch provider asks to see

For a CubeSat like EOSAT-1 the provider's requests at the interface fall into these groups:

- **Spectrum.** Evidence that every transmitter on board is authorised: the national licence for the space station and the status of the international frequency filing.
- **Activity licences.** For an Earth-observation spacecraft, the remote sensing licence where the operator's State requires one.
- **Debris mitigation.** An orbital debris assessment, typically in the form NASA-STD-8719.14 defines for American missions, showing the disposal plan and the casualty risk [NSTD871914].
- **Registration and tracking.** The satellite's registration with the catalogue operator before launch, and the name of the State that will register it.

Braun and colleagues, writing about rideshare payloads on American government launches, describe the same set as a policy compliance roadmap that the payload must complete before the launch can proceed: imaging, frequency coordination and debris mitigation, each with its own approval [BRAUN16]. CubeSat 101 gives the corresponding American timelines for NASA-sponsored CubeSats, in which the frequency and remote sensing licences are started long before the launch itself [CS101].

*[Source: Braun et al., "Navigating the Policy Compliance Roadmap for Small Satellites", SmallSat 2016]*

---

## 14.2 Spectrum authorisation and frequency notification

### 14.2.1 What must be authorised

EOSAT-1 has three radio functions: an S-band uplink at 2 025.0 MHz and downlink at 2 200.0 MHz for telemetry, telecommand and payload data, and a UHF beacon at 437.5 MHz and 1.0 W (`ttc.yaml`). Each emission needs a national authorisation from the State that licenses the operator, and the national administration files the system with the International Telecommunication Union for coordination with other administrations and notification in the Master International Frequency Register, under the Radio Regulations [ITURR]. Two of EOSAT-1's frequency choices are design-review findings owned by other volumes of the series: the S-band power flux-density at nominal transmitter power against the Article 21 limits, and the use of the UHF band for the beacon (L1 and S8, listed in the series baseline). At the launch interface the consequence is simple: the licence the provider asks to see can only be issued for a design that the spectrum regulator accepts, so those findings have to be closed before the licence application is filed.

### 14.2.2 The Canadian space station licence

In Canada, space station licences are issued by Innovation, Science and Economic Development Canada (ISED) under conditions published in its document N2 [ISEDN2]. Several of the standard conditions touch the launch interface directly:

- The licensee must comply with the ITU Radio Regulations and supply the information the ITU requires for coordination and notification; the system is expected to be coordinated and notified before launch (conditions 3, 10 and 19.2).
- At least 60 calendar days before the anticipated launch, the licensee asks ISED to modify the licence from pre-operational to operational (condition 9).
- The earth stations that communicate with the satellite must themselves be licensed before they operate, unless exempt (condition 18).
- The licensee must register with, use and maintain a space situational awareness service for the whole operational life, supplying ephemerides and a contact available at all times (condition 16).
- In low Earth orbit, a non-geostationary satellite must re-enter as soon as practicable and no later than five years after the end of its operational life, with a probability of success of at least 90 % for each satellite (condition 15).

*[Source: ISED, N2 — Space Station Licences, conditions 3, 9, 10, 15, 16, 18, 19.2]*

The 60-day modification falls at L-60, the day EOSAT-1 ships in the X7 timeline (Chapter 12), and it is the latest of the spectrum steps. The earliest is the application itself, which has to leave time for the national and international coordination. No condition in N2 fixes that lead time, and this volume assumes a year [ASSUMPTION: ISED application filed 12 months before launch]. L1 derives the date where this volume assumes it: its §1.6 builds two plans, one from ISED's 126-day service standard, which puts the latest application 186 days before launch, and one from the ITU's preferred date for advance publication, 547 days before launch. A real schedule uses L1's plans; the year assumed here lies between them and is kept so that this volume's tables stay as computed. EOSAT-1's ground network adds a complication of its own. Of its five stations two are in Canada (Iqaluit and Inuvik), one in Norway's Svalbard, one in Norway's Antarctic territory (Troll) and one on the Antarctic Peninsula (O'Higgins) (`orbit.yaml`), and each station's operation is licensed by the administration where it stands; the ground segment's contracts must show that each is authorised to transmit to EOSAT-1 on its frequencies.

---

## 14.3 Remote sensing and other activity licences

### 14.3.1 The Remote Sensing Space Systems Act

A Canadian operator of a remote sensing space system needs a licence under the Remote Sensing Space Systems Act [RSSSA]. EOSAT-1's payload is a four-band multispectral imager at 443, 560, 665 and 865 nm for ocean colour (`mission.yaml`), and the licensing analysis of this volume treats it as within the Act (`[EXTENSION X10]`); L1 owns the question of scope.

The Regulations specify what an application contains and set several reporting deadlines [RSSSR]. The ones that touch the launch interface:

- Schedule 1 asks for the proposed launch date, vehicle and site (item 10), the nominal orbit with tolerances, period and, for a Sun-synchronous orbit, the equator crossing time (item 11), the debris mitigation and disposal strategy, including disposal method, reliability and duration (item 12), and the propulsion capability with the propellant reserved for disposal (item 13(e)), as well as command and data protection plans (items 14 to 30).
- The Minister is to respond within 180 days of receiving a complete application for a new licence, or notify the applicant of the issues to be resolved (section 7).
- A licensee reports the preliminary and critical design reviews within 45 days of each (section 20).
- At least 45 days before the planned launch, the licensee reports the launch window, site, vehicle, trajectory and debris areas (section 22).
- Within 21 days of the satellite becoming operational, the licensee reports the launch details, the orbital parameters and any differences in performance (section 23).

*[Source: Remote Sensing Space Systems Regulations, SOR/2007-66, ss. 7, 20, 22, 23 and Schedule 1]*

The deadlines combine into a lead time. The launch report of section 22 is a licensee's obligation, so EOSAT-1 must hold its licence by L-45; with the 180-day response period of section 7, the complete application must be in by **L-225 days**, about 7.4 months before launch. That is a latest date with no margin for an application found incomplete. The launch service agreement, signed about fifteen months before launch in Chapter 6's payment schedule, fixes the vehicle and site of item 10, but the launch date stays provisional until much later. The application therefore has to be filed with the best launch information available and amended as it firms up, which section 5(2) of the Regulations anticipates by requiring changes to be reported without delay.

### 14.3.2 Why the launch provider cares about the imager

A launch provider has no interest in ocean colour. It asks for the remote sensing licence because its own licence and its contract require it to carry only authorised payloads, and because an unlicensed imaging payload is a reason for its regulator to stop the launch. For a rideshare provider with dozens of customers, one customer's missing licence threatens everybody's launch, so the provider sets a document deadline well before integration. This volume assumes the provider wants to see all licences by L-90 [ASSUMPTION: provider document deadline L-90 d], before the spacecraft ships.

---

## 14.4 Launching State, registration and the catalogue

### 14.4.1 Launching State and State of registry

The Liability Convention defines a launching State as a State that launches or procures the launching of a space object, or a State from whose territory or facility it is launched [LIAB]. For EOSAT-1 on an American rideshare from American territory, procured by a Canadian operator, both the United States and Canada are launching States. The Registration Convention requires a launching State to register the object in a national registry and to furnish its data to the United Nations Secretary-General; where there are two or more launching States, they determine jointly which one registers it [REGCONV]. This volume takes Canada as EOSAT-1's State of registry (`[EXTENSION X10]`). The State of registry retains jurisdiction and control over the object [OST], which is what makes Canada's licences and conditions the ones that govern EOSAT-1 in orbit.

### 14.4.2 The registration data

Article IV of the Registration Convention lists what the State of registry furnishes: the name of the launching State or States; an appropriate designator or registration number; the date and territory or location of launch; the basic orbital parameters, namely the nodal period, inclination, apogee and perigee; and the general function of the object [REGCONV]. All but the orbital parameters are administrative. The orbital parameters must be computed, and two of them hide traps.

**Nodal period.** The nodal period is the time between successive ascending-node crossings. For an Earth-orbiting satellite it differs from the period computed from the mean motion of an element set, because the Earth's oblateness moves the argument of perigee and changes the rate of the mean anomaly. To first order in $J_2$ the draconitic mean motion is

$$n_d = n\left[1 + \frac{3}{4}J_2\left(\frac{R_E}{p}\right)^2\left\{(5\cos^2 i - 1) + \sqrt{1 - e^2}\,(3\cos^2 i - 1)\right\}\right]$$

where $n$ is the unperturbed mean motion, $p = a(1 - e^2)$ the semi-latus rectum and $R_E$ the equatorial radius. For a Sun-synchronous orbit with $i$ near 97.4°, $\cos^2 i$ is small and both bracketed terms are close to −1, so the nodal period is longer than the unperturbed period by about $\frac{3}{2}J_2(R_E/a)^2$, roughly 0.13 %. An element set's mean motion is not the unperturbed $n$ of this formula, however: the SGP4 mean motion of a TLE already contains part of the $J_2$ effect. The defensible way to obtain the nodal period from a TLE is to propagate it with SGP4 and measure the interval between ascending-node crossings.

**Apogee and perigee.** Heights above what? The convention in registration submissions is a height above a reference radius, and the submission should say which. And from which elements? The mean elements of a TLE give smooth values; the osculating orbit oscillates around them with the $J_2$ short-period terms.

### 14.4.3 EOSAT-1's registration data

Table 14.1 gives EOSAT-1's orbital parameters for registration computed three ways from the configured TLE (`orbit.yaml`).

**Table 14.1** — EOSAT-1 registration orbital data from the configured TLE (mean motion 15.24 rev/day, eccentricity 0.00012, inclination 97.39°). Heights above the 6 378.137 km equatorial radius.

| Parameter | From the mean motion (Kepler) | SGP4, measured over one day | Check |
|---|---|---|---|
| Period (min) | 94.49 (1 440/n) | Nodal 94.55 | SGP4 secular rates: 2π/(Ṁ + ω̇) = 94.55 |
| Inclination (°) | 97.39 | 97.39 | — |
| Apogee height (km) | 494.6 (a(1+e) − R_E) | 502.0 (osculating maximum) | — |
| Perigee height (km) | 493.0 (a(1−e) − R_E) | 485.5 (osculating minimum) | — |
| Mean geodetic altitude (km) | — | 505.8 (WGS-84, one-day mean) | Series baseline: 505.8 |

*[Source: `analysis/ch14_registration.py` §A]*

The nodal period is 94.55 minutes, 3.6 s longer than the 94.49 minutes obtained by dividing a day by the mean motion. Two independent routes agree: the measured interval between node crossings over a day of SGP4 propagation, which includes the periodic terms, and the period computed from SGP4's own secular rates, which excludes them. Applying the first-order formula above with the TLE mean motion taken as unperturbed gives 94.61 min, which shows the size of the error the trap causes: about 4 s per orbit in the wrong direction.

The apogee and perigee depend on the elements used. The mean-element values, 494.6 and 493.0 km, describe the orbit the way the catalogue does and can be reproduced by anyone with the element set. The osculating extremes, 502.0 and 485.5 km, span the $J_2$ short-period oscillation and describe where the spacecraft actually goes in a day. Neither is the 513 km of the configuration, which is a mean geodetic altitude computed with a spherical Earth of radius 6 371 km; on the WGS-84 ellipsoid the one-day mean geodetic altitude is 505.8 km, as the series baseline records, and D3, *Space Environment*, owns the explanation. EOSAT-1's registration submission should give the mean-element values from the first catalogue element set after launch, state the reference radius and the source, and use the SGP4-measured nodal period. The general function is Earth observation (ocean colour), and the date, territory and designator are filled in once the launch has happened.

### 14.4.4 The catalogue

Registration with the United Nations happens after launch. Registration with the catalogue operator happens before. The Spaceflight Safety Handbook describes how an operator registers a satellite with the 18th and 19th Space Defense Squadrons before launch, supplying the information that lets them screen the launch and early orbit and assign catalogue numbers, and how operator ephemerides are submitted afterwards [SDSHB]. The SpaceX rideshare guide makes registration by two months before launch a customer obligation [SXRPUG], which puts it at L-60 in EOSAT-1's campaign. The ISED condition on space situational awareness (condition 16 of N2) then continues the relationship for the whole mission [ISEDN2].

---

## 14.5 Liability and insurance basics

### 14.5.1 The parties and their exposures

Several kinds of loss can arise at the launch interface. The spacecraft can be damaged before launch, during transport, integration or at the launch site. It can be lost in the launch, between lift-off and separation. It can fail in orbit. And it, or the launch, can damage somebody else: a co-passenger, the launch vehicle, a third party on the ground or another space object. Figure 14.1 maps who carries each exposure and which kind of insurance answers it.

![Figure 14.1](figures/out/fig_v2_14_1_liability.png)

**Figure 14.1** — Who is liable for what at the launch interface, and which insurance answers each exposure. Drawn by `figures/scripts/fig_v2_14_1_liability.py`.

### 14.5.2 Insurance types

The space insurance market sells cover matched to these exposures. The names used here are the generic ones; their terms are contract-specific, and no open source verified for this volume gives premiums, so none are quoted.

- **Pre-launch insurance** covers physical loss of or damage to the spacecraft from the end of manufacture through transport, integration and the launch campaign until the launch. It is property insurance with space-specific exclusions.
- **Launch insurance** covers the loss of the spacecraft in the launch and, usually, an initial period of operations after separation, defined in the policy.
- **In-orbit (life) insurance** covers failure or degradation over a stated period in orbit.
- **Third-party liability insurance** covers the insured's liability for damage to others: on the ground, in the air, or to other space objects.

A university CubeSat team may decide that its own spacecraft is its own risk, and buy only the cover its contract or its licence requires. That is a project decision with the institution's risk office, and Problem 4 asks you to make it for EOSAT-1.

### 14.5.3 Cross-waivers in the launch contract

A rideshare launch puts many parties' property and people in one place. If each could sue every other for damage, every launch would be a litigation risk out of all proportion to its price. Launch contracts therefore contain reciprocal waivers of liability: each party, including the launch provider, its contractors and the other customers through their own contracts, agrees not to claim against the others for damage to its own property or people arising from the launch activities, and to bear its own loss (Chapter 6, §6.3.3). The effect is that EOSAT-1's team cannot recover from the launch provider if the launch fails, cannot be pursued by a co-passenger whose spacecraft EOSAT-1 damages during the campaign, and must flow the same waiver down to its own contractors and suppliers. The cross-waiver is one reason the launch provider is willing to carry dozens of customers at a published price per kilogram, and it is the reason a customer who wants protection against launch failure has to insure it.

### 14.5.4 Third-party liability and the State

Damage to third parties is the exposure the State cares about, because under the Liability Convention it falls on the launching States [LIAB]. Some national regimes require the licensee to insure that exposure and to indemnify the government up to a limit. The United Kingdom's Space Industry Act 2018 is one: its sections on liability, indemnity and insurance make cover a condition that a licence can carry, and Part 13 of the Space Industry Regulations 2021 sets out the mechanics of the liabilities and indemnities [UKSIA] [UKSIR]. For a launch from American territory the launch provider carries the launch's third-party cover under its own licence, and the cross-waivers settle claims among the participants. Whether a Canadian licence condition requires EOSAT-1's operator to carry third-party insurance for the in-orbit phase is a question L1 answers; the launch interface's part is to know that the provider may ask, and to have the answer before the contract is signed.

---

## 14.6 Debris rules as launch conditions

### 14.6.1 How a debris rule reaches the launch

A debris-mitigation rule becomes a launch condition in two ways. The licensing State makes compliance a licence condition, and the launch provider asks for the debris assessment as a deliverable, because its own licence or its customer agreement requires it. NASA-STD-8719.14 defines the assessment for American missions [NSTD871914]; the United States Federal Communications Commission's Second Report and Order of 2022 requires spacecraft it authorises that end their missions in low Earth orbit to dispose of themselves within five years of mission end [FCC2274]; and for EOSAT-1, as a Canadian-licensed spacecraft, the binding rule is condition 15 of ISED's N2, which requires re-entry no later than five years after the end of operational life with at least 90 % probability of success [ISEDN2]. The remote sensing application separately asks for the disposal method, its reliability and duration, and the propellant reserved for it [RSSSR] Schedule 1, items 12 and 13(e).

### 14.6.2 EOSAT-1's disposal design

EOSAT-1 does not decay fast enough by itself. The propulsion configuration records a natural decay from 513 km of 5.0 years at mean solar activity and 14.2 years at solar minimum, the second well outside a five-year rule (`prop.yaml`). The design therefore reserves an end-of-life burn that lowers the perigee from 513 km to 390 km, which the configuration sizes at 34.3 m/s with the vis-viva relation

$$\Delta v = \sqrt{\frac{\mu}{r_1}} - \sqrt{\mu\left(\frac{2}{r_1} - \frac{2}{r_1 + r_p}\right)}$$

with $r_1$ and $r_p$ the radii of the initial circular orbit and the new perigee. Recomputed by this volume's script, the formula gives 34.3 m/s with the 6 378.137 km equatorial radius and 34.4 m/s with a 6 371 km radius, so the configuration used the equatorial radius. A second route, the small-burn approximation $\Delta v \approx (v/4)(r_a - r_p)/a$, gives 34.0 m/s. The residual lifetime from the 513 × 390 km orbit is 1.5 years at mean activity and 4.2 years at solar minimum by the configuration's CIRA-72-based method, and 7.2 years under an NRLMSIS 2.1 bound that holds the solar flux at its minimum for the whole decay (`prop.yaml`).

*[Source: `subsystems/prop.yaml` disposal and Δv budget comments; `analysis/ch14_registration.py` §B]*

### 14.6.3 Finding V2-DR-19: the disposal case at the launch interface

The debris assessment that goes to the launch provider and the licence application that goes to ISED must both show that EOSAT-1 will re-enter within five years of the end of its mission with a probability of at least 90 %. Three facts from the configuration make that case harder to sign than its headline suggests:

1. The residual lifetime after the burn, 4.2 years at solar minimum, meets the rule with 0.8 years to spare under one atmosphere model and misses it, at 7.2 years, under a bounding one.
2. The burn depends on a single thruster and on the propulsion system working after about two years in orbit; the 90 % success requirement is a reliability requirement on that chain, and the configuration states no reliability figure for it.
3. Propellant no longer limits the disposal (326.9 m/s usable against a 65.76 m/s budget, `prop.yaml`). Firing life does: the disposal takes about 460 retrograde arcs over about 30 days on a unit whose published ground qualification covers 109 cycles, so the reserve policy of keeping at least 40 m/s, 170 h of firing life and 500 cycles from mid-mission is what protects the case (`prop.yaml`).

This is design-review finding **V2-DR-19**, owned at the launch interface by this volume because it decides whether the launch provider accepts the debris assessment; the propulsion design belongs to S5, *Orbit Determination, Control and Propulsion*, the disposal analysis to L2, *Space Sustainability*, and the reliability figure to D4, *Product Assurance and Reliability*. Its options are:

- **(a) Show the reliability.** A D4 reliability analysis of the propulsion chain at end of life, with the disposal reserve policy, that supports at least 0.9 probability of completing the burn.
- **(b) Add a passive backup.** A drag device deployed at end of life, which removes the dependence on the thruster; L2 has the sizing method.
- **(c) Lower the target perigee.** The configuration notes that 360 km (42.8 m/s) would meet five years even under the bounding atmosphere but does not close the Δv budget, so this option needs propellant or Δv found elsewhere.
- **(d) Dispose earlier.** End the mission while the propellant margin is intact and the solar cycle favourable.

The recommended disposition is (a) as the evidence for the assessment, with (b) studied in L2 as the fallback if (a) cannot reach 0.9.

---

## 14.7 The licensing schedule and the hand-over to L1

### 14.7.1 The schedule

Table 14.2 gathers the authorisation steps for EOSAT-1 against the launch date, with the source of each lead time. Steps set by a regulation or a guide are marked; the others are this volume's assumptions and should be replaced with the regulator's and the provider's actual dates.

**Table 14.2** — EOSAT-1 licensing and registration schedule, days relative to launch (L).

| Step | Latest day | Basis |
|---|---|---|
| ISED space station licence application filed | L-365 | Assumption: time for national and ITU coordination (N2 cl. 10, 19.2) |
| RSSSA licence application complete | L-225 | RSSSR s. 7 (180 d response) before the s. 22 report at L-45 |
| RSSSA design-review reports (PDR, CDR) | within 45 d of each review | RSSSR s. 20(3) |
| Launch service agreement signed | L-15 months (about L-456) | Chapter 6 payment schedule |
| Debris assessment to the launch provider | L-180 | Assumption; format of NASA-STD-8719.14 |
| Licences shown to the launch provider | L-90 | Assumption: provider's document deadline |
| 18 SDS satellite registration | L-60 | SXRPUG: by L-2 months |
| ISED licence modified to operational | L-60 | N2 cl. 9: at least 60 d before launch |
| RSSSA launch report | L-45 | RSSSR s. 22(1) |
| RSSSA operational report | operational + 21 d | RSSSR s. 23(1) |
| UN registration through the State of registry | after launch | Assumption: once the international designator exists |

*[Source: `analysis/ch14_registration.py` §C; [ISEDN2]; [RSSSR]; [SXRPUG]]*

Figure 14.2 sets EOSAT-1's authorisations against the launch milestones and the campaign.

![Figure 14.2](figures/out/fig_v2_14_2_authorisation_timeline.png)

**Figure 14.2** — EOSAT-1 authorisation timeline against launch, with the X7 campaign shaded. Filled markers are set by a regulation or a guide, open markers are assumed. Drawn by `figures/scripts/fig_v2_14_2_authorisation_timeline.py`.

The schedule holds two lessons for a university team. The early steps, from fifteen months to seven and a half months before launch, come before the launch date is firm, so the licences are applied for with provisional launch information and amended later. And three regulatory steps fall within fifteen days of each other at L-60 to L-45, in the middle of the campaign, which is why Chapter 12 assigns them to someone outside the cleanroom.

### 14.7.2 What V2 hands to L1

The launch interface identifies the documents and dates; L1 decides what the law requires. The items handed over for EOSAT-1:

1. The jurisdiction assumption of X10 (Canadian operator, Canada as State of registry, the United States as a second launching State) and the joint determination it implies.
2. The scope of the RSSSA for a four-band ocean-colour imager and the content of the command and data protection plans.
3. Whether any Canadian licence condition requires third-party liability insurance for EOSAT-1.
4. The export classification of the spacecraft and its components for shipment to the integrator (Chapter 12).
5. The spectrum findings (S-band power flux-density, UHF beacon band) that must be closed before the ISED application.
6. The disposal finding V2-DR-19 as it bears on condition 15 of N2.

---

## 14.8 Worked example: the EOSAT-1 licensing schedule and registration data

**Inputs.**

- Jurisdiction: `[EXTENSION X10]`; launch from American territory on a SpaceX rideshare (`[EXTENSION X1]`).
- Radios: S-band 2 025.0/2 200.0 MHz, UHF beacon 437.5 MHz at 1.0 W (`ttc.yaml`). Imager: four bands, 443–865 nm (`mission.yaml`).
- Orbit: the configured TLE (`orbit.yaml`).
- Disposal: 34.3 m/s perigee lowering to 390 km; residual lifetimes 4.2 years (solar minimum) and 7.2 years (bound) (`prop.yaml`).
- Rules: ISED N2 conditions 9, 15, 16; RSSSR sections 7, 20, 22, 23 and Schedule 1; SpaceX registration clause.

**Method.** Lead times added back from the launch date (§14.7); registration data by SGP4 propagation of the TLE with node-crossing detection, checked against SGP4's secular rates and the WGS-84 mean altitude of the series baseline (§14.4); disposal Δv by vis-viva, checked by the small-burn approximation (§14.6). Computed by `analysis/ch14_registration.py`.

**Results.**

1. The RSSSA application must be complete by L-225 days (7.4 months); the ISED operational modification and the 18 SDS registration fall at L-60 and the RSSSA launch report at L-45, inside the campaign.
2. Registration data: nodal period 94.55 min; inclination 97.39°; apogee 494.6 km and perigee 493.0 km above the equatorial radius from the mean elements (osculating extremes 502.0 and 485.5 km); general function Earth observation.
3. The disposal Δv of 34.3 m/s is reproduced; the five-year case at the launch interface depends on a reliability figure that does not exist yet, finding V2-DR-19.

**Sanity checks.** The nodal period exceeds 1 440/n by 3.6 s, about 0.06 %, the right sign and order for a near-polar orbit where $J_2$ lengthens the draconitic period. The one-day mean geodetic altitude, 505.8 km, reproduces the series baseline value exactly. The disposal Δv by two methods agrees within 0.3 m/s.

---

## Summary

A launch provider asks to see a customer's licences because the States behind the launch carry international responsibility and liability for what it carries. For EOSAT-1 as a Canadian spacecraft the licences are an ISED space station licence, with a modification to operational status at least 60 days before launch, and a remote sensing licence, whose 180-day response period and 45-day pre-launch report put the complete application at least 225 days before launch; registration with the catalogue operator falls at L-60. The United States and Canada are both launching States, and Canada as State of registry furnishes the Article IV data: a nodal period of 94.55 minutes measured with SGP4, 3.6 s longer than the 94.49 minutes given by the mean motion, an inclination of 97.39°, and apogee and perigee of 494.6 and 493.0 km from the mean elements, with the reference radius stated. Liability on the ground is absolute and falls on the launching States; cross-waivers in the launch contract leave each party to bear its own losses, and insurance is the way to transfer them. Debris rules arrive as launch conditions through the licence and the provider's deliverables, and EOSAT-1's disposal burn meets the five-year rule under one atmosphere model but needs a reliability case to meet the 90 % success condition, finding V2-DR-19. The law behind every step goes to L1.

---

## Problems

**14.1** **Registration data.** A CubeSat deployed near the ISS has the TLE line 2 `2 99002  51.6400 200.0000 0005000  30.0000 330.0000 15.50000000 00010` (epoch 2026 day 232.5). Compute the registration orbital parameters: period from the mean motion, SGP4 nodal period, inclination, and apogee and perigee from the mean elements and as osculating extremes over a day.

**14.2** **A US university on an Indian launch.** Draw up the authorisation schedule for a US university 3U with a UHF radio and a camera launched on an Indian vehicle from Indian territory. Identify the launching States, the likely State of registry, and the two American authorisations that correspond to ISED's licence and the RSSSA.

**14.3** **Why the imager licence.** Explain, in a paragraph addressed to a student team, why a launch provider that does not care about Earth images will not integrate their spacecraft without a remote sensing licence.

**14.4** **Which insurance.** EOSAT-1's institution asks which insurance to buy. Using Figure 14.1, recommend a minimum set, justify each element, and state which decisions depend on the launch contract and the licence conditions.

**14.5** **The five-year rule.** Map EOSAT-1's disposal design onto the five-year rule: natural decay, decay after the burn under the two atmosphere models, and the margin in each case.

**14.6** **Disposal Δv.** Verify the 34.3 m/s perigee-lowering Δv from 513 km to 390 km with the equatorial radius, and compare it with the small-burn approximation.

**14.7** **Latest filing.** The launch is set for 1 September 2027. Give the latest date for a complete RSSSA application and the dates of the ISED operational modification and the RSSSA launch report.

**14.8** **Nodal period trap.** Explain why dividing 1 440 minutes by a TLE's mean motion does not give the nodal period required by Article IV, and by how much it differs for EOSAT-1.

### Answers

14.1 Period from the mean motion 92.90 min; SGP4 nodal period 92.84 min; inclination 51.64°; mean-element apogee 420.1 km and perigee 413.3 km; osculating extremes 424.1 km and 407.4 km.
14.2 Open answer. India is a launching State by territory, the United States by procurement; the United States would normally register. The FCC (spectrum, including its five-year disposal rule [FCC2274]) and NOAA (commercial remote sensing) are the American authorities named by CubeSat 101 [CS101].
14.3 Open answer: the provider's own licence and contract allow only authorised payloads, and one customer's missing licence can stop a shared launch.
14.4 Open answer: the minimum is whatever the launch contract and licence conditions require (often third-party liability for the in-orbit phase where a regime asks for it); pre-launch, launch and in-orbit cover of the spacecraft itself are optional and usually not bought for a low-value university spacecraft.
14.5 Natural decay 14.2 yr at solar minimum (fails by 9.2 yr); after the burn 4.2 yr at solar minimum (meets by 0.8 yr); 7.2 yr under the sustained-minimum bound (fails by 2.2 yr). The 90 % success condition adds a reliability requirement.
14.6 34.3 m/s (34.4 m/s with a 6 371 km radius); the small-burn approximation gives 34.0 m/s.
14.7 Complete application by 19 January 2027 (L-225); ISED modification by 3 July 2027 (L-60); RSSSA launch report by 18 July 2027 (L-45).
14.8 A TLE's mean motion is SGP4's mean motion, which is not the node-to-node rate; for EOSAT-1 the SGP4 nodal period is 94.55 min, 3.6 s longer than 1 440/15.24 = 94.49 min.

---

## References

- [BRAUN16] Braun, B. et al., "Navigating the Policy Compliance Roadmap for Small Satellites", SmallSat 2016.
- [CS101] NASA CSLI, *CubeSat 101*, 2017.
- [FCC2274] FCC, *Space Innovation; Mitigation of Orbital Debris in the New Space Age*, FCC 22-74, 2022.
- [ISEDN2] ISED Canada, *N2 — Space Station Licences*, issued 2021, modified 2026.
- [ITURR] ITU, *Radio Regulations*, 2024 edition.
- [LIAB] UNOOSA, *Convention on International Liability for Damage Caused by Space Objects*, 1971.
- [NSTD871914] NASA, *Process for Limiting Orbital Debris*, NASA-STD-8719.14C, 2021.
- [OST] UNOOSA, *Outer Space Treaty* (introduction page).
- [REGCONV] UNOOSA, *Convention on Registration of Objects Launched into Outer Space*, 1974.
- [RSSSA] Government of Canada, *Remote Sensing Space Systems Act*, S.C. 2005, c. 45.
- [RSSSR] Government of Canada, *Remote Sensing Space Systems Regulations*, SOR/2007-66.
- [SDSHB] 18th and 19th SDS, *Spaceflight Safety Handbook for Satellite Operators*, v1.7, 2023.
- [SXRPUG] SpaceX, *Rideshare Payload User's Guide*, v11, 2026.
- [UKSIA] UK, *Space Industry Act 2018*.
- [UKSIR] UK, *The Space Industry Regulations 2021*, SI 2021/792.
