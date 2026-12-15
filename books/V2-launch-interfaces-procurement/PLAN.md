# V2 — Launch: Interfaces and Procurement — Plan

Plan date 2026-12-01; **updated 2026-12-03 by the independent reviewer to match the chapters as written, and on 2026-12-15 for the iodine thruster and the 12.378 kg wet mass** (14 chapters, appendices A–F, front and back matter, about 105 000 words). Sources are keyed to `SOURCES.md`, numbers to `NUMBERS.md` (headline H1–H6, then each chapter's log), extensions to `EOSAT1_EXTENSIONS.md` (X1–X10 and the chapter amendments), findings to Appendix F (V2-DR-01 to V2-DR-21), tools to `TOOLS.md`. The review log is `REVIEW.md`.

## Purpose and audience

V2 teaches how a small spacecraft gets from a finished flight model to a commissioned spacecraft in orbit through
the launch interface: choosing and buying a launch, meeting a dispenser's and a launch provider's requirements,
proving the spacecraft is safe to fly beside other payloads, running the launch campaign, and handing the
spacecraft to the operations team at separation. Readers are final-year undergraduates, graduate students and
early-career engineers who know D1 and are about to take a CubeSat through launch integration, and the
systems engineer or project manager who signs the launch contract.

## Headline findings as written

Every chapter works an EOSAT-1 example with configured or extension values. The headline results, with their final finding numbers:

- 12.378 kg wet mass is 0.378 kg over the CDS 6U limit and 25.5 mm too long for a 340.5 mm rail; it fits the EXOpod Nova 6UXL slot (16.0 kg, 365.9 mm) with 3.622 kg margin (H1, X1; V2-DR-04).
- EOSAT-1 has no pressure vessel since the iodine thruster of 4 December 2026 (0.378 kg of solid iodine, vapour at most 12.1 kPa at the melting point). The former module's tank is kept as the worked example of Chapter 9: a pressure vessel by the 100 psid criterion, MEOP 24.86 bar at the 50 °C hot case, nitrogen stored energy 863 J, proof 37.3 bar and burst 49.7 bar (H2, X3). V2-DR-11 (hot case against the guide's 69 °C boundary) is closed for EOSAT-1 and the boundary now bears on the stowed thruster (Chapter 11, line L-16).
- The stowed, uniformly tumbling spacecraft is power-neutral in beacon mode (−0.25 W, or −0.44 W with charge efficiency), with 4.75 h of battery-only endurance to the load-shed level; a major-axis flat spin can reach −4.76 W (H3; V2-DR-10).
- First RF at 31.67 min is 13.33 min earlier than CDS Rev 14.1 allows (H4, X8; V2-DR-16); both timers have zero tolerance margin (V2-DR-15, X8b).
- EOSAT-1 is 4–5 km from its upper stage when its antenna deploys at 30 min (H5).
- The protoflight random test is the series-baseline envelope of MPE + 3 dB and GEVS workmanship, 8.19 grms; GEVS workmanship alone falls 4.43 dB short of MPE + 3 dB at 925 Hz (H6; V2-DR-03).

## Chapters as written

Conventions in every chapter: learning objectives; numbered sections; a worked example on EOSAT-1 with inputs, method, result and independent check; figures drawn by `figures/scripts/fig_v2_<ch>_<n>_<slug>.py` into `figures/out/`; a summary; problems with answers; a reference list keyed to `SOURCES.md`.

### Chapter 1 — Getting a Small Spacecraft to Orbit

*File `chapters/01_getting_to_orbit.md`, about 6 700 words; 8 problems with answers.*

Sections: 1.1 The launch problem for a small spacecraft; 1.2 Rideshare on a large launcher; 1.3 Dedicated small launchers; 1.4 Deployment from the ISS and from visiting vehicles; 1.5 Orbital transfer vehicles and kick stages; 1.6 Brokers and integrators: who you buy from; 1.7 The orbit a route delivers, and what it costs to correct; 1.8 Choosing a route: the launch trade; 1.9 Worked example: launch-route trade for EOSAT-1; 1.10 The launch questions for a first call.

Figures: Figure 1.1 Routes to orbit as a decision tree; Figure 1.2 Orbits delivered by each route on an altitude–inclination map; Figure 1.3 Launch-route trade for EOSAT-1.

Scripts: `analysis/ch01_launch_trade.py`.

Findings: V2-DR-01.

### Chapter 2 — Reading a Launch Vehicle User's Guide

*File `chapters/02_reading_a_users_guide.md`, about 5 700 words; 8 problems with answers.*

Sections: 2.1 What a user's guide is for, and what it does not promise; 2.2 Performance and orbits; 2.3 The payload adapter and the fairing or rideshare volume; 2.4 Environments; 2.5 Safety requirements; 2.6 Mission integration: documents, reviews and milestones; 2.7 From the guide to the mission ICD; 2.8 Building a compliance matrix; 2.9 Worked example: the first twenty lines of EOSAT-1's launch compliance matrix.

Figures: Figure 2.1 Anatomy of a user's guide; Figure 2.2 From a guide clause to a compliance line, using the seven-day propulsion rule and EOSAT-1's phase-gated propulsion interlock as the example.

Scripts: `analysis/ch02_users_guide.py`.

Findings: V2-DR-01, V2-DR-02, V2-DR-16.

### Chapter 3 — The Launch Environment as an Interface

*File `chapters/03_launch_environment.md`, about 6 400 words; 8 problems with answers.*

Sections: 3.1 Environments and where they come from; 3.2 Maximum predicted environment, acceptance, protoflight and qualification; 3.3 Quasi-static loads and the dispenser; 3.4 Random vibration: ASD, grms, enveloping; 3.5 Shock at separation; 3.6 Pressure decay, venting, acoustics and thermal on the pad; 3.7 What the launch provider accepts as evidence; 3.8 Worked example: random-vibration levels and quasi-static check for EOSAT-1.

Figures: Figure 3.1 Shock response spectra at Q = 10: the launch-vehicle and co-payload maximum predicted environment and the maximum a separation system may impose, re-tabulated from [SXRPUG Table 4-5] and redrawn, with lines of constant pseudo-velocity; Figure 3.2 The SpaceX rideshare random MPE, MPE + 3 dB, the GEVS workmanship spectrum and EOSAT-1's protoflight envelope (shaded); Figure 3.3 Level difference relative to MPE + 3 dB.

Findings: V2-DR-03.

### Chapter 4 — Dispensers and Separation Systems

*File `chapters/04_dispensers_separation.md`, about 5 700 words; 8 problems with answers.*

Sections: 4.1 From P-POD to canisterized dispensers; 4.2 Rail-type dispensers; 4.3 Tab-type canisterized dispensers; 4.4 ISS deployers; 4.5 Envelope, mass and centre of gravity; 4.6 Ejection velocity and tip-off; 4.7 Switches, access ports and RBF; 4.8 Fit checks; 4.9 Worked example: dispenser fit for EOSAT-1.

Figures: Figure 4.1 The CG box of CDS Rev; Figure 4.2 EOSAT-1's 226 × 366 mm body (grey) in an EXOpod Nova 6U slot (left, 340; Figure 4.3 Detumble time against initial body rate from the independent B-dot model (mean and range over eight rate directions), with the simulator's own sweep from 14°/s recorded in `aocs.

Scripts: `analysis/ch04_detumble.py`, `analysis/ch04_dispenser_fit.py`.

Findings: V2-DR-04, V2-DR-05.

### Chapter 5 — Interface Control Documents and the Launch Documentation Set

*File `chapters/05_interface_control_documents.md`, about 6 800 words; 7 problems with answers.*

Sections: 5.1 Interfaces as contracts; 5.2 Interface management in ECSS and NASA; 5.3 The launch ICD, section by section; 5.4 The documentation set and its milestones; 5.5 Configuration control and waivers; 5.6 The ICD as the operations team's first input; 5.7 Worked example: the EOSAT-1 launch ICD generated from the configuration.

Figures: Figure 5.1 The launch documentation set as a tree; Figure 5.2 EOSAT-1 launch deliverables against months before launch.

Scripts: `analysis/00_baseline_check.py`, `analysis/ch05_icd.py`.

Findings: V2-DR-06, V2-DR-16.

### Chapter 6 — Procurement and Contracts

*File `chapters/06_procurement_and_contracts.md`, about 5 800 words; 8 problems with answers.*

Sections: 6.1 Ways to buy a launch; 6.2 Sponsored launch programmes; 6.3 The launch service agreement; 6.4 Schedule: from contract to launch; 6.5 Cost of launch and its uncertainty; 6.6 Procurement for a university team; 6.7 Worked example: EOSAT-1 launch procurement plan.

Figures: Figure 6.1 Procurement routes and the main risks each leaves with the customer; Figure 6.2 EOSAT-1 launch milestone payments and cumulative amount paid, at the central assumed slot price; Figure 6.3 Cumulative distribution of EOSAT-1's launch delay from the booked date, for readiness planned at L-4 months and at L-6 months.

Scripts: `analysis/ch06_procurement.py`.

Findings: V2-DR-07.

### Chapter 7 — Launch Safety and the Safety Data Package

*File `chapters/07_launch_safety.md`, about 6 300 words; 7 problems with answers.*

Sections: 7.1 Why the launch provider cares; 7.2 Hazard sources on a CubeSat; 7.3 Severity, fault tolerance and inhibits; 7.4 Hazard reports; 7.5 The safety data package: phases and content; 7.6 Waivers and range safety reviews; 7.7 Worked example: EOSAT-1 hazard list and hazard reports.

Figures: Figure 7.1 The hazard-to-closure chain for EOSAT-1's inadvertent RF emission hazard: causes, the controls that address them, the verifications that show the controls work, and the evidence the range sees; Figure 7.2 EOSAT-1 hazards placed by severity against the fault tolerance achieved or the type of control.

Scripts: `analysis/ch07_safety.py`, `analysis/ch10_inhibits.py`.

Findings: V2-DR-08.

### Chapter 8 — Batteries for Launch

*File `chapters/08_batteries_for_launch.md`, about 6 500 words; 8 problems with answers.*

Sections: 8.1 The lithium-ion cell as a hazard; 8.2 Protection circuits and cell balancing; 8.3 Test evidence; 8.4 State of charge at launch and dormancy; 8.5 Shipping and handling; 8.6 The battery after separation: the LEOP energy clock; 8.7 Worked example: the EOSAT-1 battery from final charge to six hours after separation.

Figures: Figure 8.1 EOSAT-1 battery state of charge; Figure 8.2 Spin-averaged sunlit cell area of stowed EOSAT-1 against the angle between the spin axis and the Sun, for flat spin about each body axis, with the uniform-tumble value and the break-even area for the 9.

Scripts: `analysis/ch08_battery.py`.

Findings: V2-DR-06, V2-DR-09, V2-DR-10.

### Chapter 9 — Pressure Systems and Propellants

*File `chapters/09_pressure_systems_propellants.md`, about 7 400 words; 8 problems with answers.*

Sections: 9.1 Pressure as stored energy; 9.2 MEOP for a blowdown tank; 9.3 Classification: pressure vessels, pressure systems, other pressurised equipment; 9.4 Design and test factors; 9.5 Propellants on a rideshare: toxicity, compatibility, loading; 9.6 Leak testing and the launch-site fuelling sequence; 9.7 Worked example: the former EOSAT-1 tank from loading to separation; 9.8 Verification, and what operations inherits.

Figures: Figure 9.1 Former EOSAT-1 tank pressure against tank temperature for four propellant loads, all pressurised to 22; Figure 9.2 Stored pneumatic energy of the former EOSAT-1 tank's ullage (231.

Scripts: `analysis/ch09_pressure.py`.

Findings: V2-DR-11.

### Chapter 10 — Inhibits, Switches and Timers

*File `chapters/10_inhibits_switches_timers.md`, about 7 600 words; 8 problems with answers.*

Sections: 10.1 What an inhibit is, and what it is not; 10.2 Separation switches and RBF pins; 10.3 RF inhibits and transmitter timers; 10.4 Deployment inhibits and burn wires; 10.5 Propellant-release inhibits; 10.6 Switch bounce and timer reset logic; 10.7 Verifying inhibits: day-in-the-life and vibration checks; 10.8 Worked example: EOSAT-1 separation timeline and inhibit count.

Figures: Figure 10.1 EOSAT-1 inhibit schematic with the switch placement of finding V2-DR-12: SW-A and SW-B in the positive line downstream of the battery and array junction, SW-C in the common return, the RBF pin in series; Figure 10.2 EOSAT-1 separation-to-first-RF timeline against the CDS and rideshare rules: the configured sequence of the LEOP manual, the simulator run from `t0_epoch`, the X8 transmitter timer, and the X8b timer pair of finding V2-DR-15 with a ±2 % timer tolerance band.

Scripts: `analysis/ch10_inhibits.py`, `analysis/ch10_sim_timeline.py`.

Findings: V2-DR-12, V2-DR-13, V2-DR-14, V2-DR-15, V2-DR-16, V2-DR-17.

### Chapter 11 — Verification for Launch and the Readiness Reviews

*File `chapters/11_launch_verification_reviews.md`, about 7 100 words; 6 problems with answers.*

Sections: 11.1 From compliance matrix to verification control document; 11.2 Required evidence and who witnesses it; 11.3 Mass properties measurement; 11.4 The mission readiness review and the flight readiness review; 11.5 The launch readiness poll; 11.6 Waivers, deviations and open items at launch; 11.7 Worked example: the EOSAT-1 launch verification control document.

Figures: Figure 11.1 Verification flow for launch; Figure 11.2 Top: the SpaceX rideshare random MPE for CubeSat dispensers, the MPE + 3 dB level, and the GEVS workmanship spectrum.

Scripts: `analysis/ch11_vcd.py`.

Findings: V2-DR-11, V2-DR-12, V2-DR-15, V2-DR-16, V2-DR-18.

### Chapter 12 — The Launch Campaign

*File `chapters/12_launch_campaign.md`, about 5 600 words; 8 problems with answers.*

Sections: 12.1 Campaign plan and roles; 12.2 Shipping; 12.3 Arrival, inspection and functional test; 12.4 Fit check, final charge and integration into the dispenser; 12.5 Close-out and hand-over to the integrator; 12.6 Waiting for launch: slips and recharge decisions; 12.7 Worked example: EOSAT-1 campaign and a 45-day slip.

Figures: Figure 12.1 EOSAT-1 launch campaign from X7, with the regulatory deadlines that fall inside it; Figure 12.2 Predicted EOSAT-1 state of charge at separation against days from final charge, for final charges of 93 % and 90 % and for the Chapter 8 drain model and two and three times it, with the 84 % floor and the 60-day storage limit of X5.

Scripts: `analysis/ch08_battery.py`, `analysis/ch12_campaign.py`, `analysis/ch13_separation.py`.

Findings: V2-DR-09.

### Chapter 13 — Separation, First Contact and Hand-over to Operations

*File `chapters/13_separation_first_contact.md`, about 7 400 words; 10 problems with answers.*

Sections: 13.1 The separation event; 13.2 Relative motion: Clohessy–Wiltshire; 13.3 State vectors from the launcher and their formats; 13.4 Who is who: identification among many objects; 13.5 First contact strategy; 13.6 Energy and attitude in the first hours; 13.7 Hand-over to operations; 13.8 Worked example: EOSAT-1 from separation to first contact.

Figures: Figure 13.1 EOSAT-1 relative to its upper stage for 1; Figure 13.2 (a) Station passes in the first 12 h after a separation at 2026-08-20 12:00 UTC, with the silent period to the first RF (configured, solid) and the X8 first RF (dashed); Figure 13.3 Hand-over sequence from the EOSAT-1 launch team through the integrator and the launch provider to the operations team.

Scripts: `analysis/ch13_separation.py`.

Findings: V2-DR-06, V2-DR-10, V2-DR-16, V2-DR-17.

### Chapter 14 — Licensing, Registration and Insurance at the Launch Interface

*File `chapters/14_licensing_registration_insurance.md`, about 5 800 words; 8 problems with answers.*

Sections: 14.1 Why the launch provider asks for your licences; 14.2 Spectrum authorisation and frequency notification; 14.3 Remote sensing and other activity licences; 14.4 Launching State, registration and the catalogue; 14.5 Liability and insurance basics; 14.6 Debris rules as launch conditions; 14.7 The licensing schedule and the hand-over to L1; 14.8 Worked example: the EOSAT-1 licensing schedule and registration data.

Figures: Figure 14.1 Who is liable for what at the launch interface, and which insurance answers each exposure; Figure 14.2 EOSAT-1 authorisation timeline against launch, with the X7 campaign shaded.

Scripts: `analysis/ch14_registration.py`.

Findings: V2-DR-19.

## Front matter, appendices and back matter

- `00_front_matter.md`: title page, How to Use This Book (series position, parts, EOSAT-1 and the headline findings, numbers, C2O tools, conventions).
- Appendix A (`91_…`) EOSAT-1 launch ICD (36 lines) and the first twenty compliance-matrix lines, generated by `analysis/appA_icd.py`.
- Appendix B (`92_…`) launch deliverables against L-x, merged from the provider, integrator and regulators.
- Appendix C (`93_…`) derivations (Clohessy–Wiltshire; stored energy of a gas; grms of a log–log spectrum; mean projected area of a convex body), checked by `analysis/appC_checks.py`.
- Appendix D (`94_…`) launchkit validation cases (20/20 pass with `analysis/appD_validation.py`).
- Appendix E (`95_…`) glossary (English; French to follow).
- Appendix F (`96_…`) register of design-review findings V2-DR-01 to V2-DR-21, with the map from the drafting numbers.
- `99_back_matter.md`: About This Book, Licence, Acknowledgement of Generative AI, Colophon.

## Deviations from the 2026-12-01 research plan

- Script names follow `chNN_<topic>.py` (plan: `01_launch_trade.py` … `08_tumble_power.py`); `00_baseline_check.py` keeps H1–H6. `launchkit` is not built; Appendix D runs its validation cases through the analysis scripts, and random-vibration arithmetic uses V1's `tools/testlevels`.
- Protoflight random level 8.19 grms (series baseline) instead of the plan's 7.87 grms (MPE + 3 dB alone); H6d worst shortfall at 925 Hz (plan: 924 Hz).
- Registration data use the SGP4 nodal period, 94.55 min (plan: 94.49 min, which is 1 440/n).
- Chapter 1 adds sections on injection accuracy (1.7) and broker questions (1.10); Chapter 3 adds venting under the pressure-decay rate, acoustics and shock pseudo-velocity; Chapter 6 adds a third figure (slip CDF); Chapter 8 redefines Fig 8.2 as an analytic spin-average plot with a Monte Carlo check; Chapter 13 adds a one-day separation-time sweep to Fig 13.2 and moves the registration computation to `ch14_registration.py`.
- Chapter 4 uses an independent B-dot model (`ch04_detumble.py`) instead of running `aocs_basic`, checked against the simulator's 4 322 s sweep value; Chapter 10 runs the open simulator from separation (`ch10_sim_timeline.py`) and Chapter 13 compares pass predictions with `smo_common` in a separate process.
- The CDS deployables-inhibit clause is 2.3.8 (plan: 2.4.4, which is the 30-minute wait).
- Appendix F (finding register) added; appendix files numbered 91–96.
- Figure numbering follows the order of first appearance; the reviewer renumbered Figures 3.1–3.3, 4.1–4.2 and 14.1–14.2 and renamed their scripts and files to match.

## Interfaces with other volumes

| Volume | V2 takes | V2 gives |
|---|---|---|
| D1 Concurrent Spacecraft Design | CDS compliance basics, launch loads table and GEVS workmanship (ch. 12), launch as WBS 8.0 and review gates (ch. 16) | The full launch interface behind D1's one-paragraph treatment; updated CDS mass discussion for 6U |
| D2 Space Systems Engineering | Interface management and requirements process; review chain | Launch ICD and compliance-matrix examples |
| D3 Space Environment | Pre-launch and launch thermal/pressure environment context | — |
| D4 Product Assurance and Reliability | Hazard analysis method, FMECA, PA sign-off for the safety data package | Launch-safety hazard reports and inhibit fault-tolerance cases |
| S1 Spacecraft Structures | Rail allowables, first frequencies, stowed geometry, shock response | Launch environments (MPE, QSL, shock limits) as structural inputs; H6 test levels |
| S2 Spacecraft Thermal Control | Maximum predicted thruster (iodine reservoir) and battery temperatures on the pad and in the dispenser (X5; X3 for the former tank) | Pad and dispenser thermal boundary conditions |
| S3 Spacecraft Power Systems | BPX pack data, protection, self-discharge | Launch SoC and dormancy, beacon-mode balance (H3) |
| S4 Attitude Determination and Control | Detumble performance from tip-off rates | Tip-off envelope from dispensers (X6) |
| S5 Orbit Determination, Control and Propulsion | Iodine thruster design and limits, propellant data, disposal Δv (tank and valve design for the former module) | Hazard classification and heating inhibits of the iodine thruster (Chapters 7 and 10); MEOP, classification and propellant inhibits for the former module (H2, X3, X4); 7-day rule constraint |
| S6 On-board Computers and FPGAs | Hardware timers and switch-sensing circuits | Timer and reset requirements (CDS 2.3.2.4) |
| S7 Flight Software | Separation sequence software, phase gating | Timer rules and the X8 proposal |
| S8 Spacecraft Communications | Transmitter EIRPs and bands | Transmitter turn-on rules and RF inhibits |
| P1 Optical Payloads | Imager contamination sensitivity | Dispenser cleanliness and outgassing limits (CDS 2.1.7) |
| P2 RF Payloads | — | RF inhibit rules apply to RF payloads |
| V1 Assembly, Integration and Test | Test facilities, protoflight campaign, mass-properties method, DITL | Launch-provider test levels (H6), evidence list, inhibit test requirements |
| O1 Spacecraft Mission Operations | Separation-to-first-contact operations, LEOP cards, FRR/LRR operations content | Separation state, state-vector formats, identification, hand-over package; resolves O1's 31-min deviation discussion with X8 |
| O2 Signals from Orbit | Doppler-based identification, first-pass acquisition | Launcher state-vector accuracy for pass predictions |
| O3 Space Situational Awareness Analysis | Catalogue and early-orbit screening | Registration with 18 SDS, CW separation geometry |
| L1 Space Law, Licensing and Export | All legal content (licensing, export control, liability) | The launch provider's documentary demands and their timing (Ch 14) |
| L2 Space Sustainability | Debris mitigation rules, disposal assessment | Launch-condition use of the debris assessment (NASA-STD-8719.14, FCC 22-74) |

## Open questions for the author

The original eight questions stand (below). The findings of Appendix F add rulings on the final-charge value (V2-DR-09), the switch placement (V2-DR-08, V2-DR-12), the timer pair X8/X8b (V2-DR-15, V2-DR-16), the LEOP station network (V2-DR-10) and the simulator beacon gate (V2-DR-17).

1. **Reference launch.** Adopt X1 (SSO rideshare, EXOpod Nova 6UXL) as EOSAT-1's launch for the whole series?
2. **Mass.** EOSAT-1 at 12.378 kg is 0.378 kg over CDS Rev 14.1's 6U limit. Teach it as a dispenser-specific allowance with a waiver, or trim the configured mass?
3. **RF timer.** First RF at 31.67 min breaks CDS 2.4.5 (45 min). Change the simulator (X8: 2700 s TX timer or 2600 s separation timer) or keep the deviation as a taught waiver case, as O1 does?
4. **Separation sequence.** The simulator keeps everything off for the 30-min timer; `manual/09_leop.md` powers the OBC and receiver at separation. Which is the reference (X9)?
5. **Pressure system.** Settled by the iodine thruster of 4 December 2026: EOSAT-1 has no pressure system. The question stood for the former module (pressurant, all-metal tank and the 50 °C hot case for MEOP, X3). What remains is the stowed temperature limit of the thruster, with S2 and S5.
6. **Launch SoC.** `simulation.yaml` starts at 90 %, `engine.configure_separation_state()` at 95 %. Which value is the separation state (X5)?
7. **Jurisdiction.** Treat EOSAT-1 as Canadian-licensed and Canadian-registered for the licensing worked examples (X10)?
8. **Prices and insurance.** Use only published price points (SOA26) and leave contract prices and premiums as labelled assumptions in problems, given that no open source on insurance rates has been verified yet?
