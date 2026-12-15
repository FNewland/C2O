# Appendix F — Design-Review Findings Register

The analysis in this volume exposed thirteen problems in the EOSAT-1 baseline. When the baseline changed on 4 December 2026 from the LMP-103S monopropellant module to an iodine gridded-ion thruster, two of them closed (L2-DR-05 and L2-DR-07) and one was re-scoped (L2-DR-03); their numbers are kept so that references stay valid. Each is presented in its chapter as a design-review finding, with the observation, the analysis behind it, the consequence and the options, and none is "fixed" in the text: the configuration stays as frozen for this edition, and the decisions belong to the author and the owners named. This appendix collects them under their final identifiers, in the form `L2-DR-nn` of the series baseline, so that other volumes can cite them. Chapter 15's trace table (Table 15.1) shows which sustainability requirement each one leaves open. L2-DR-14 was added on 15 December 2026 and records a disagreement with L1 over the status of one compliance line.

## F.1 Numbering

The findings are numbered in the order of the chapters that raise them, with one exception: L2-DR-12 (Chapter 8) follows the findings of Chapters 9 and 11, whose numbers were fixed first. Two findings are each raised from two sides and registered once: L2-DR-02 (the lifetime's dependence on the solar cycle and on the statistical method) appears in Chapters 3 and 5, and L2-DR-03 (the design life and the propellant budget) in Chapters 4 and 15. Table F.1 gives the chapter and section where each finding is stated.

**Table F.1** — Where each finding is stated.

| Finding | Chapter(s) and section |
|---|---|
| L2-DR-01 | 2 (§2.5); also 4 (§4.6), 9 (§9.5.2) |
| L2-DR-02 | 3 (§3.5.1), 5 (§5.5.6) |
| L2-DR-03 | 4 (§4.6), 15 (§15.4.2) |
| L2-DR-04 | 6 (§6.6.1) |
| L2-DR-05 | 6 (§6.6.1) |
| L2-DR-06 | 7 (§7.5.6) |
| L2-DR-07 | 7 (§7.5.6) |
| L2-DR-08 | 7 (§7.5.6) |
| L2-DR-09 | 9 (§9.3.2, §9.6.4) |
| L2-DR-10 | 9 (§9.6.4) |
| L2-DR-11 | 11 (§11.5) |
| L2-DR-12 | 8 (§8.6.4) |
| L2-DR-13 | 13 (§13.6.3) |
| L2-DR-14 | Recorded in this appendix only; concerns 4 (Table 4.2), 5 (Table 5.3), 9 (§9.6.4) |

## F.2 Register

Severity is the editor's assessment for the review: **High**, the baseline does not meet a requirement or a planned operation would break a rule; **Medium**, a requirement is met only under favourable assumptions or a margin is removed; **Low**, an analysis rests on assumptions that do not change the verdict at present.

**Table F.2** — L2 design-review findings.

| ID | Finding | Key analysis | Options (recommended in bold where the chapter recommends one) | Owner | Severity |
|---|---|---|---|---|---|
| L2-DR-01 | ESA's second LEO clearance requirement (cumulative probability of collision with objects > 1 cm, end of life to re-entry, < 10⁻³; ESSB-ST-U-007 5.4.2.3 a.2) is not assessed in the configuration or in O1, and a screening estimate does not show compliance with margin | Disposal orbit, tumbling 0.214 m²: 5.30 × 10⁻⁴ (mean), 1.51 × 10⁻³ (× 0.35); natural decay 3.67 × 10⁻³ and 1.04 × 10⁻²; driven by intact constellation objects; 2.80 × 10⁻⁴ to 3.99 × 10⁻³ for intact areas of 1 to 30 m² (`ch02_population.py`); second route from ESA's 6U curve 1.30 × 10⁻⁴ / 3.71 × 10⁻⁴ (`ch09_collision.py`) | **(a) MASTER/DRAMA assessment before any compliance claim**; (b) agree how manoeuvrable objects are counted; (c) shorter post-mission phase (propellant-limited); (d) record for non-ESA licences | Operator (SDMP), with O3 | Medium |
| L2-DR-02 | The lifetime claim depends on the solar cycle and on the statistical method: the configuration's × 0.35 "solar minimum" (≈ 94.7 sfu) is milder than the cycle-25 minimum the disposal orbit will decay through; natural-decay compliance depends on the density model | Dated ensemble from a 2028 end of mission: disposal p50 4.60 yr, p90 5.41 yr, 74.4 % ≤ 5 yr; weak cycle 26 gives 5.19 yr (`ch03_lifetime.py`); ESA full-cycle: disposal p50 1.63 yr, natural p50 4.83 yr with one model passing and one failing (`ch05_lifetime_compliance.py`) | **Claim compliance for the disposal orbit only, state both the full-cycle and the dated results, and evaluate NOM-014's trim criterion against the dated forecast at disposal**; lower the perigee (Δv does not close); time the end of mission to the cycle; backup drag device; accept and record | Author, with S5 (S5-DR-12) and D3 | Medium |
| L2-DR-03 | The three-year design life (eps.yaml; series baseline) is not supported by the propulsion's demonstrated life, which covers a two-year active phase (re-scoped 2026-12-04) | Iodine: 74.5 m/s required for three years against 354.3 m/s, but about 961 thruster starts against 848 for two years and 109 qualified; a life test at 1.5 × would need about 1440 cycles (`ch04_rules_matrix.py`, `ch15_extend_or_dispose.py`). Former module: 72.8 m/s against 66.9 m/s (−5.9 m/s) | Two-year active phase in the mission requirements; a third year without drag make-up (saves about 97 starts); a life test sized for three years; extension decision at two years with reassessment | Author (system), with S5 (S5-DR-16) | Medium |
| L2-DR-04 | The probability of successful disposal falls below 0.90 about six months after the planned end of mission | Six-unit series model (X-6): 0.920 at 2 years, 0.90 at 2.54 years, 0.883 at 3 years (`ch06_disposal_trade.py`); a one-year extension fails ISED D11 (Chapter 15) | **2.5 years as a hard end-of-mission trigger in the end-of-life review criteria**; replace placeholders with D4 data; parallel drag-sail branch for the successor | D4, with the operator | Medium |
| L2-DR-05 | The Δv budget margin is smaller than a plausible drag make-up overrun (closed 2026-12-04 by the iodine baseline) | Former module: margin 2.8 m/s (mean Isp), 1.7 m/s (blowdown-integrated), against 3.02 m/s for a 20 % overrun over two years. Iodine: Δv margin 288.5 m/s; the overrun costs 39 arcs and starts, owned by S5-DR-16 (`ch06_disposal_trade.py`) | Closed; the reserve rule (40 m/s, 170 h, 500 starts) still forbids spending the disposal reserve on drag make-up | S5 | Closed |
| L2-DR-06 | The transmitters' state after a power-on reset is not defined, and the arrays may re-energise the bus on every sunlit pass after passivation, so EOSAT-1 could resume emissions after EOL-002 | UHF beacon is a bootloader beacon whose power-on state ttc.yaml does not state; simulator EPS model feeds loads from the arrays in sunlight (Chapter 7) | **Both transmitters power up off and stay off until a positive ground command, verified by test on the flight model**; EPS latch-off after a post-passivation low-voltage event; array disconnect for the successor | S8 and S6, with O1 | High |
| L2-DR-07 | The pressurant cannot be vented (closed 2026-12-04 by the iodine baseline) | Former module: 9.33 bar in 560 cm³, up to 1.31 kJ for nitrogen (X-10). Iodine: no pressurant; vapour 0.041 kPa at 25 °C, 12.1 kPa at the melting point (Chapter 7) | Closed | S5 (S5-DR-13, closed), with L1 | Closed |
| L2-DR-08 | The battery cannot be disconnected and sits at the 100 Wh threshold above which ESA's small-spacecraft guidance asks for a structural analysis | 100 Wh, 360 kJ full; charge path opened by EOL-001; bus may be energised after passivation (Chapter 7) | Safe-level case from cell abuse-test data and a tumbling thermal analysis; latching disconnect for the successor; keep any future battery below 100 Wh | S3, with S2 | Medium |
| L2-DR-09 | EOSAT-1 cannot manoeuvre within two days of injection, which ESSB-ST-U-007 5.3.3.3 h asks while natural decay exceeds five years | Propulsion arms only after the nominal-phase declaration, two to four weeks after launch (`min_phase: 6`); natural decay 4.95 / 14.15 yr, full-cycle p50 4.83 yr (Chapter 9) | Non-applicability from the median lifetime; **accelerated propulsion-commissioning card with a Flight Director phase override**; waiver on the low alert rate | O1 and S7 | Medium |
| L2-DR-10 | The collision-probability action threshold is not set, and a bare 10⁻⁴ may remove no risk | Effective density > 1 cm 1.73 × 10⁻⁶ km⁻³, above ESA's 10⁻⁷ km⁻³ trigger; a threshold of 10⁻⁴ removes nothing when σ > 35.4 m for a 0.5 m hard-body radius (`ch09_collision.py`) | Per-event threshold of 0.1 $P_{c,\max}$ with a 10⁻⁵ floor; fixed 10⁻⁵; **better covariance through shared GNSS ephemerides, together with the per-event threshold** | L2, with O1 | Medium |
| L2-DR-11 | Radio-astronomy protection cannot be verified, and the provision for sharing information on request is missing | Unwanted-emission attenuation needed at zenith: 57.8 dB (S-band into 2 690–2 700 MHz) and 63.8 dB (UHF beacon into 406.1–410 MHz); emission levels not in the configuration (`ch11_brightness.py`) | Datasheet spurious specifications confirmed in EMC tests; nominal-phase beacon masking over radio-quiet zones; data-sharing statement in the SDMP | S8 and V1, with O1 and L2 | Medium |
| L2-DR-12 | The demise case rests on assumed masses and materials, and its margin on the flywheels is small | No survivor at nominal heating; at 0.6 × heating the four steel flywheels survive with 43.7 J each, casualty expectation 2.66 × 10⁻⁵ (`ch08_demise_screen.py`) | **Datasheet values for the tank, imager and wheels, and a DRAMA/SARA run before CDR**; aluminium flywheel rims for the successor | S5, P1, S4 | Low |
| L2-DR-13 | ISED's condition of licence asks for a controlled re-entry within five years; EOSAT-1 cannot target its re-entry | Targeting burn from the disposal orbit 99.0 m/s; 133.4 m/s from 513 km. The iodine thruster has the Δv (354.3 m/s) but would need about 1 320 arcs over three months, so it cannot place an impact point (`ch13_obligations.py`, `ch06_disposal_trade.py`) | **Ask ISED to confirm that an uncontrolled re-entry within five years with casualty risk below 10⁻⁴ satisfies the condition, and record the answer in the SDMP**; waiver request; redesign (not feasible) | L1, with the operator | Medium |
| L2-DR-14 | L1's compliance register marks the avoidance procedure of ISED decision D8 as closed (row R20, "Procedure exists in sim (closed)"), while this volume holds it open | Table 4.2 gives "procedure open" and Table 5.3 "procedure and threshold not written"; the action threshold is the subject of L2-DR-10. L1 records the disagreement as L1-DR-22 | Reopen R20 in L1 until the threshold is written into the operations plan; or keep R20 closed for the existence of a procedure and carry the threshold here. Neither volume's text has been changed; the author rules | L2 and L1, with O1 | Low |

*[Sources: the chapters named in Table F.1 and their scripts in `analysis/`; the drafting history of the numbers is in CHANGES.md]*

## F.3 Interactions between findings

The findings are not independent, and a review should take them together.

- **The disposal as a whole (L2-DR-02, L2-DR-03, L2-DR-04, L2-DR-05).** Four findings concern the same manoeuvre from four sides: whether its lifetime claim survives the real solar cycle, whether the propellant to fly it survives the design life, whether the hardware to fly it survives an extension, and whether the budget survives a drag overrun. All four point to the same operational rule: dispose at two years, or at most two and a half, and never spend the reserve on drag make-up. All four will move when S5's drag-area finding (S5-DR-04) is ruled, because a larger drag area shortens the lifetime (good for L2-DR-02) and multiplies the drag make-up (bad for L2-DR-03 and L2-DR-05).
- **Passivation (L2-DR-06, L2-DR-08; L2-DR-07 closed).** Two stores of energy or activity remain after EOL-001 and EOL-002: the battery and the possibility that the bus wakes in sunlight and transmits. The pressurant went with the former module. L2-DR-06 is the most serious, because it could break the cessation-of-emissions obligation after the operator has reported silence; it is also the cheapest to close, by a requirement and a test.
- **Collision avoidance (L2-DR-01, L2-DR-09, L2-DR-10; L2-DR-14).** The post-mission collision probability, the first two days after injection and the action threshold are three gaps in the same requirement family. L2-DR-14 closes with L2-DR-10: once the threshold is written, L1's row R20 and this volume agree. L2-DR-10's recommended remedy, sharing GNSS ephemerides with a covariance, also improves the data-sharing score of Chapter 14.
- **Assumptions (L2-DR-04, L2-DR-12).** Two findings rest on assumed values (unit reliabilities, materials and masses). Each could move either way when real data replace them.
- **Licence and law (L2-DR-13, with L2-DR-09 and L2-DR-01).** L2-DR-13 is a question of wording for the Canadian regulator; L2-DR-01 and L2-DR-09 arise from ESA requirements whose numbers ISED does not impose: ISED's collision limits (D6) run over the operational life, and its D8 and D14 ask for the avoidance procedure and capability without a timing (Chapter 4, Table 4.1). A real operator would settle with its regulator which requirement set the debris mitigation plan answers to (Chapter 13).

## F.4 Findings of other volumes that this volume relies on

The series baseline assigns some findings about EOSAT-1 to other volumes. This volume uses their analysis and does not number them again.

**Table F.3** — Other volumes' findings cited in L2.

| Finding | Subject | Where L2 uses it |
|---|---|---|
| S5-DR-04 | Configured drag area (0.07 m²) below the bus ram face; orbit-mean area with Sun-tracking wings 0.265 m², B 21.3 kg/m² | NUMBERS.md N-1; Chapters 3, 5, 15 (§15.5.1) |
| S5-DR-10 | Thrust-offset momentum exceeded wheel capacity in a 5.72 m/s burn (former module; closed 2026-12-04) | Chapter 15 (§15.3) |
| S5-DR-12 | No margin on the 390 km perigee against the solar-cycle forecast | L2-DR-02; Chapter 15 |
| S5-DR-13 | Blowdown tank could not be passivated as designed (former module; closed 2026-12-04) | L2-DR-07; Chapters 7, 15 |
| S5-DR-15 | The reserve of 500 starts is five short of 1.1 × 459 disposal arcs | Chapter 6 |
| S5-DR-16 | About 848 starts in the mission against 109 in the published qualification; life test to 1272 cycles | L2-DR-03; Chapters 4, 6, 15 |
| Series baseline | S-band PFD against ITU Article 21 limits; UHF beacon band (owners L1 and S8) | Chapter 11 (not re-analysed) |

## F.5 Observations for other owners

The chapters also recorded observations that fall short of design-review findings against EOSAT-1 and should reach the owners of other documents.

**Table F.4** — Observations for other owners.

| Observation | Chapter | For |
|---|---|---|
| prop.yaml's NRLMSIS figures (4.7, 33 and 7.2 years) are not reproduced; three scripts in L2 and S5 agree on 5.45, 29.2 and 6.59 years; the configuration should state its averaging, Ap and stop altitude | 3, 5 | Simulator configuration |
| ESA's 7 Vmag floor makes the brightness target at 513 km 7.0; the bare formula gives 6.92 | 4, 11 | O1, editor |
| O1 §19.6 says the remaining loads empty the battery "within hours"; with the simulator's EPS model (arrays feed loads in sunlight) it takes about 10–26 h | 7 | O1 |
| The iodine thruster's materials and dry mass are not published, so it is not in the demise screen | 8 | S5 |
| GCAT's `satcat.tsv` orbits are registration or injection orbits; current orbits come from `currentcat.tsv` | 2, 9 | O3, editor |
| ISED's Decision D19 places a 2026 launch under the earlier conditions; EOSAT-1 is planned against the updated ones by choice | 4, 13 | L1 |
| Two screening routes for the post-mission collision probability differ by a factor of about four: Chapter 2's catalogue profile with finite-size intact objects (disposal orbit 5.30 × 10⁻⁴ / 1.51 × 10⁻³) and Chapter 9's effective flux from ESA's 6U curve (1.30 × 10⁻⁴ / 3.71 × 10⁻⁴). Chapter 10's whole-life impact counts (3.07 × 10⁻⁴ / 5.48 × 10⁻⁴) include the two operational years and use Chapter 9's flux. The difference is explained in §9.5.2 and §10.4.1 and is part of L2-DR-01 | 2, 9, 10 | O3 (MASTER/DRAMA run) |
