# Appendix F — Register of Design-Review Findings

Taking EOSAT-1 through the launch interface exposed problems in its configuration and in the volume's own extensions. The chapters present each one where the analysis finds it, as a design-review finding with its options, the analysis behind it and a recommendation, and leave the configuration as it stands for the author's ruling. This appendix collects them under their final identifiers, V2-DR-01 to V2-DR-24, in the order of the chapters up to V2-DR-19 and in the order raised after that, in the form a design review would minute them. Cross-volume references use the full identifier, as the series baseline asks.

Each entry gives the finding in one line, the evidence and where it is worked, the options, the recommendation, and the owner: the volume or party that must act. Where a finding belongs to another volume's subject, V2 records it because it decides something at the launch interface, and names the owning volume.

## F.1 The register

Table F.1 lists the findings.

**Table F.1** — V2 design-review findings. Status of every finding at this edition: open, awaiting the author's ruling.

| ID | Ch | Finding | Evidence | Recommendation | Owner |
|---|---|---|---|---|---|
| V2-DR-01 | 1 | Injection accuracy must be a launch-contract requirement: an inclination correction would spend a fifth of EOSAT-1's budgeted firing cycles, and its altitude-correction allowance cannot absorb a typical injection dispersion | Biasing line 3.0 m/s against 5.52 m/s for a 10 km altitude error and 13.3 m/s (at least 171 arcs of the 848 budgeted) for 0.1° of inclination; LTAN drift 19.2 min/yr per 0.1° | Write injection limits into the launch service agreement (Ch 6) | V2 with S5 |
| V2-DR-02 | 2 | The propulsion phase gate does not enforce the rideshare guide's seven-day rule for propulsive manoeuvres | `prop.yaml interlocks.min_phase` = 6 reached at T+48–72 h, leaving 96–120 h unguarded; compliance line L-06 | Time-since-separation arm interlock in flight software, with a flight rule in the interim | S7, O1 |
| V2-DR-03 | 3 | Bought units with workmanship-only test evidence do not cover the rideshare protoflight level | GEVS workmanship 4.43 dB below MPE + 3 dB at 925 Hz, short below 60 Hz and above 667 Hz | Specify the 8.19 grms envelope in unit procurement; accept existing units by transmissibility analysis or delta test | V1, S1 |
| V2-DR-04 | 4 | EOSAT-1 depends on a dispenser-specific mass and length allowance | 12.378 kg is 0.378 kg (3.2 %) over the CDS 6U limit; the 366 mm bus (the CDS Rev. 14.1 6U length) is 25.5 mm too long for the 340.5 mm rail Exolaunch calls 6U | Fly the EXOpod Nova 6UXL slot (16.0 kg, 365.9 mm) with the allowance in the ICD and waiver W-01 against the CDS (Ch 11) | V2, D2 |
| V2-DR-20 | 4 | The 113 mm iodine thruster on the 100 mm −X face protrudes about 13 mm unless turned | NPT30-I2 envelope 96 × 96 × 113 mm (ThrustMe brochure) against the 100 mm bus depth; raised 2026-12-04 with S1-DR-11 | Turn the unit along Y or Z; check the EXOpod Nova protrusion allowance; shorter unit | V2 with S1 |
| V2-DR-05 | 4 | The stowed-wing protrusion must be confirmed against the dispenser envelope drawing | Stowed wings 14.85 mm outboard of the ±Y rail planes (S1 E-10) against a tabulated 39.5 mm whose face assignment is unconfirmed | Obtain the 6UXL envelope drawing; recess the hinge line only if the allowance on those faces is smaller | V2, S1 |
| V2-DR-06 | 5 | The configuration states two quantities twice: the separation state of charge (90 % and 95 %) and what is powered during the 30-minute timer (all off, or OBC and receiver on) | `simulation.yaml` against `engine.py configure_separation_state()`; simulator against `manual/09_leop.md` (X5, X9) | Rule one value each and change the other source; this volume uses 90 % and all off | Author (simulator), S3, S7 |
| V2-DR-07 | 6 | A readiness date of L-4 months leaves about a one-in-three chance of missing delivery and paying a rebooking | Monte Carlo: P(meet delivery) 0.679 at L-4 M, 0.876 at L-6 M; 180 000 USD paid by shipment | Plan readiness at L-6 months | V2 (programme) |
| V2-DR-08 | 7 | The three separation switches share one face of the dispenser, a common cause that could release all three together | X2 places SW-A, SW-B and SW-C on the −Z rail feet; fault tolerance of the RF and deployment paths would fall from 2 to 0 | Distribute the switches across rails or faces (X2a proposal), or show by tolerance analysis that they cannot release together | V2, S1, D4 |
| V2-DR-09 | 8 | Final charge and separation state of charge cannot both be 90 % once storage drain is counted | 2.8 % drained in 60 days (A8-1, A8-2): a 90 % final charge separates at 87.2 %, a 90 % separation needs 92.8 %; drain unmeasured (Ch 12) | Final charge 93 % with 90 % at separation; compute the separation value at close-out for the actual storage; measure the drain on the flight pack before shipping (Ch 12) | Author (X5), S3 |
| V2-DR-10 | 8, 13 | Stowed EOSAT-1 can be power-negative for hours in a flat spin, and a missed first pass on the two-station LEOP network outlasts the battery's worst-case endurance | Worst X-spin deficit 4.76 W; battery-only endurance 4.75 h after timer expiry; worst-case second Iqaluit/Troll pass needs 98.0 % at separation, five stations need 67.8 % | Plan LEOP on all five stations; plan first contacts on the battery-only bound | O1, ground segment |
| V2-DR-11 | 9 | The former module's tank MEOP rested on a 50 °C hot case not yet bounded by analysis (closed for EOSAT-1 by the iodine thruster, which has no pressure vessel; the 69 °C boundary now bears on the module's +50 °C limit, S2-DR-19) | At the guide's 69 °C hot boundary the tank would reach 26.75 bar, above MEOP (24.86 bar) and the MCS red limit (26.0 bar); proof and burst would rise to 40.1 and 53.5 bar | S2 transient analysis of the tank from loading to deployment; raise MEOP if it exceeds 50 °C | S2, S5 |
| V2-DR-12 | 10 | The separation switches as written isolate only the battery; the body-mounted cells can power the bus in the dispenser | X2 places the switches in the battery line; RF and deployment cut sets of order 1 through the array | Place the switches downstream of the battery and array junction (X2 refinement) | V2, S3 |
| V2-DR-13 | 10 | A timer circuit live before separation, as the LEOP manual describes, needs a real-time clock whose quiescent current the storage budget cannot carry | A 10 mA clock would drain 415 % of capacity in 60 days; X5 allows about 72 µA in total | Start the timer at switch release, as the simulator does | S6, author (manual) |
| V2-DR-14 | 10 | The former module's propellant path was single-fault tolerant against valve-seat leakage; three-inhibit compliance with the rideshare guide rested on a non-catastrophic severity ruling (closed for EOSAT-1 by the iodine thruster, which has no valve; the severity question is now that of hazard H-03, Ch 7) | Former module: minimal cut sets of order 6 against activation, order 2 against seat leakage. Iodine thruster: order 5 against reservoir heating in the dispenser, 6 against firing | For a valved unit, argue the severity in the hazard report (Ch 7) before adding a third seal; for EOSAT-1, ask the provider to confirm the critical grading of iodine vapour release | V2, S5, range |
| V2-DR-15 | 10 | The 1 800 s deployment timer, and X8's 2 700 s transmitter timer, have zero margin against timer tolerance | A timer running 1 % fast deploys at 29.7 min, breaking CDS 2.4.4 | Set nominal timers with tolerance margin, for example 1 860 s and 2 760 s (X8b) | S6, S7 |
| V2-DR-16 | 10 | EOSAT-1 transmits 13.33 minutes before the CDS 45-minute rule allows | First RF at 31.67 min (H4); the series baseline lists the item against V2 and V1; compliance line L-20, VCD line L-12 | Adopt X8 with the tolerance of V2-DR-15; cost a mean 13.4 min wait for first contact and a later pass for 14.9 % of separation times (Ch 13) | Author (simulator), S7 |
| V2-DR-17 | 10 | Simulator: the UHF beacon radiates during the separation timer whenever a station is in view | Run from `t0_epoch`: beacon active 840–1 640 s in phase 1 | Gate the beacon on spacecraft phase ≥ 3 and on the transmitter timer | Author (simulator) |
| V2-DR-18 | 11 | Whether the EXOpod Nova slot counts as fully containerised under the rideshare guide is unresolved, and it decides which random level and which quasi-static test apply | Removable access windows against the guide's 6.35 mm and 10 % criteria | Obtain the answer in writing at mission integration kick-off; the 8.19 grms baseline test covers either outcome | V2, integrator |
| V2-DR-19 | 14 | The debris case at the launch interface needs a reliability figure for the disposal burn that does not exist yet | Residual life 4.2 yr at solar minimum, 7.2 yr under the bounding atmosphere; single thruster; about 460 retrograde arcs over about 30 days against 109 qualified cycles; ISED N2 condition 15 asks for at least 90 % success within 5 years | D4 reliability analysis of the propulsion chain at end of life; L2 to study a drag device as the fallback | D4, S5, L2 |
| V2-DR-21 | 8 | The battery is at, or 0.8 Wh above, the 100 Wh figure that the 6U specification states as a requirement and the transport rules use as a threshold | 100 Wh as configured (`eps.yaml`); 100.8 Wh by S3's arithmetic (3.5 Ah × 28.8 V); CP-6UCDS-1.0 clause 3.1.5 as read; a note only in CDS Rev. 14.1; raised 2026-12-15 with V1-DR-20 | Battery unchanged. Obtain the providers' written position on the specification flowed down and on how energy is stated; waiver if the clause applies; read the clause in the specification and confirm with the launch provider | V2, S3; V1 for the measurement |
| V2-DR-22 | 7, 10 | Chapters 7 and 10 count the inhibits of the iodine heating and firing paths on different bases and give different numbers | Chapter 10 (§10.5.1): cut sets of order five (heating) and six (firing) with the commanded `prop` line, heater command and arm counted, and order three once commanded switches are taken as on, as its counting rule requires. Chapter 7 (Table 7.1 rows H-03 and H-03a, §7.7.4): fault tolerance 1 and 2 under X4, which takes the three separation switches and the line as one inhibit and counts the commanded heater and the arm. Order minus one gives 4 and 5, or 2, by Chapter 10 against 1 and 2 by Chapter 7; raised 2026-12-15 | State one counting basis for both chapters and for hazard report HR-EOSAT-02, and ask the launch provider which elements it accepts as inhibits. Neither chapter has been rewritten | V2; D4 for the counting rule (series inhibit chain) |
| V2-DR-23 | 4, App. A | The wet centre of gravity in the launch ICD predates the iodine unit | Chapter 4 (§4.9, Figure 4.1), Appendix A and the ICD line of NUMBERS carry (0.0, −5.1, +0.4) mm, the value of S1 extension E-10 for the former module (1.15 kg dry and 0.400 kg of propellant). S1 now gives (0.0, −5.2, −1.1) mm wet and (0.0, −5.3, −2.7) mm dry (S1 NUMBERS H1b.1, H1b.2; requirement STR-03). Both lie inside the ±20, ±45, ±70 mm box; raised 2026-12-15 with S1-DR-13 | Refill the ICD line, the CG paragraph and Figure 4.1 from S1's current values when S1 closes its mass and CG (S1-DR-10); the value stays TBC until measured at the integrator. No value has been changed | V2 with S1 |
| V2-DR-24 | 11 | The thruster's non-operating temperature limit is unpublished, so verification line L-16 is open | L-16 of the verification control document (Table 11.2; the compliance matrix of Chapter 2 uses the same number for its venting line) asks that the stowed thruster stay within the supplier's non-operating limit at the guide's 69 °C hot boundary [SXRPUG T4-11]. The published operating range ends at +50 °C (S2-DR-19) and no storage limit is published; at 69 °C the configured fit gives an iodine vapour pressure of 1.0 kPa (§10.5.1). Hazard report HR-EOSAT-02 rests on a reservoir that stays cold; recorded 2026-12-15 | Obtain the supplier's non-operating limit and its data on release from a cold reservoir; bound the unit's temperature in the dispenser with S2's analysis. The line stays open and blocks launch under rule 1 until then | V2, with S5 (supplier data) and S2 (analysis) |

*[Source: Chapters 1–14 of this volume and their scripts in `analysis/`; the provisional numbers quoted in the drafting logs are mapped in Table F.2]*

## F.2 How the findings group

Read by subject, the findings fall into groups, and each group has a single place where it is decided.

**The launch contract** (V2-DR-01, -04, -07, -18, -21, -23). Injection accuracy, the dispenser allowance, the readiness date, the containerised status and the statement of battery energy are each settled by writing something into the launch service agreement or the mission ICD. None of them changes the spacecraft.

**The inhibit and timer architecture** (V2-DR-08, -12, -13, -14, -15, -16, -22). These findings concern the switches, timers and seals that control EOSAT-1's hazards. They interact: the switch placement of V2-DR-12 and the common cause of V2-DR-08 decide the inhibit count that the hazard reports of Chapter 7 claim; the timer tolerance of V2-DR-15 and the transmitter timer of V2-DR-16 should be ruled together, as Chapter 10 proposes with X8b; and the clock question of V2-DR-13 decides what draws current in storage. They are best ruled at one review, before the safety data package is frozen at L-6 months (Appendix B).

**Energy in storage and in the first hours** (V2-DR-06, -09, -10). The duplicate state-of-charge definition, the final-charge value and the LEOP energy bound are one question seen from three chapters: what state of charge EOSAT-1 has at separation and how long that lasts. A single ruling on the final charge (93 %), the separation value (90 %), the drain (measured) and the LEOP station network (five stations) closes all three.

**Pressure and propellant** (V2-DR-11, -14, -19, -24). The hot-case MEOP and the leakage severity were raised on the former module and are closed for EOSAT-1 by the iodine thruster; what they leave is the stowed temperature of the thruster and the grading of iodine vapour release (Chapters 7, 10 and 11). The disposal reliability belongs to the propulsion system and is decided with S5, D4 and L2; at the launch interface it decides whether the provider and ISED accept the debris case.

**Test evidence and the simulator** (V2-DR-02, -03, -05, -17). The seven-day rule needs flight software; the unit test evidence and the protrusion need documents; the beacon during the timer is a simulator change that makes the training tool agree with the rules the book teaches.

## F.3 Map from provisional to final identifiers

The chapters were drafted in parallel, and each drafting pass gave its findings a provisional number. The final identifiers are now used throughout the chapters, the appendices, the analysis scripts and the volume logs; Table F.2 keeps the mapping so that the dated drafting logs in `CHANGES.md`, which quote the provisional numbers, can still be read.

**Table F.2** — Provisional to final finding identifiers.

| Final | Provisional | Chapter file |
|---|---|---|
| V2-DR-01 | V2-DR-02 | 01_getting_to_orbit.md |
| V2-DR-02 | V2-DR-01 | 02_reading_a_users_guide.md |
| V2-DR-03 | V2-DR-04 | 03_launch_environment.md |
| V2-DR-04 | V2-DR-03 | 04_dispensers_separation.md |
| V2-DR-05 | V2-DR-05 | 04_dispensers_separation.md |
| V2-DR-06 | V2-DR-51 | 05_interface_control_documents.md, 08_batteries_for_launch.md |
| V2-DR-07 | V2-DR-61 | 06_procurement_and_contracts.md |
| V2-DR-08 | V2-DR-71 | 07_launch_safety.md |
| V2-DR-09 | V2-DR-81 | 08_batteries_for_launch.md, 12_launch_campaign.md |
| V2-DR-10 | V2-DR-82 | 08_batteries_for_launch.md, 13_separation_first_contact.md |
| V2-DR-11 | V2-DR-31 | 09_pressure_systems_propellants.md, 11_launch_verification_reviews.md |
| V2-DR-12 | V2-DR-33 | 10_inhibits_switches_timers.md, 11_launch_verification_reviews.md |
| V2-DR-13 | V2-DR-36 | 10_inhibits_switches_timers.md |
| V2-DR-14 | V2-DR-32 | 10_inhibits_switches_timers.md |
| V2-DR-15 | V2-DR-34 | 10_inhibits_switches_timers.md, 11_launch_verification_reviews.md |
| V2-DR-16 | unnumbered (H4; "the first-RF finding") | 02, 05, 10, 11, 13 |
| V2-DR-17 | V2-DR-35 | 10_inhibits_switches_timers.md, 13_separation_first_contact.md |
| V2-DR-18 | V2-DR-37 | 11_launch_verification_reviews.md |
| V2-DR-19 | V2-DR-13 (chapter 14 draft) | 14_licensing_registration_insurance.md |

