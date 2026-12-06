# Appendix E — Design-review findings

The analyses of this volume were run on EOSAT-1 as configured in `sim/configs/eosat1/`, without changing the configuration. Where an analysis exposed a problem in the baseline, the chapter presented it as a design-review finding, with its evidence, its options and a recommendation, and kept using the configured value until the author rules. This appendix lists every finding once, under a single register number, S3-DR-01 to S3-DR-26.

**Numbering.** The register numbers S3-DR-01 to S3-DR-26 are the identifiers used throughout the chapters; another volume cites a finding in the same full form. The drafting logs gave provisional labels (F1 to F11 in chapters 1–12, and C9-*n* to C12-*n* or chapter-local numbers later), some of which collided; the "Raised as" column gives each provisional label so that the drafting logs in `analysis/` can be read against the register. The failure modes of the Chapter 11 FMECA are numbered F01 to F17 and are a different list.

**Kinds.** *Design*: the spacecraft or its protection logic should change. *Model*: the simulator or a configuration model differs from the physics; the spacecraft may be fine. *Document*: a manual, comment or operations card disagrees with the configuration or the analysis. **Severity** is the volume's judgement of the consequence if the finding were left open at launch: high (loss of the battery or the mission is credible), medium (a requirement or margin is affected, or a failure would be harder to handle), low (accuracy, training realism or documentation).

## E.1 Register

**Table E.1** — EOSAT-1 EPS design-review findings.

| ID | Raised as | Finding | Kind | Severity | Chapters |
|---|---|---|---|---|---|
| S3-DR-01 | F1; C11-1 | One shorted cell leaves the 8S bus in load shed; the charger would overcharge the remaining seven cells | Design | High | 1, 7, 8, 11, 12, 14, 15 |
| S3-DR-02 | F2 | Configured battery resistance 0.05 Ω is 1/6 to 1/16 of the plausible 0.32–0.82 Ω | Model | Medium | 6, 13, 14 |
| S3-DR-03 | F3 | 100 Wh nameplate against 87 Wh in the datasheet window; no OCV curve reproduces all datasheet figures | Model | Medium | 6, 7, 13, 14, 15 |
| S3-DR-04 | F4 | Manual mode table (about 29 W nominal, about 20 W safe) stale against the 22.9 W budget | Document | Low | 1, 7, 12 |
| S3-DR-05 | F5 | Battery heater 8 W in tcs.yaml against 6 W in the datasheet | Document | Low | 7 |
| S3-DR-06 | F6 | Simulator string voltage 32.4 V straddles the bus; "DET" comment with an MPPT efficiency | Model | Low | 1, 8, 9, 13 |
| S3-DR-07 | F7 | TLE mean motion implies 494 km above the equatorial radius, against 513 km in orbit.yaml | Document | Low | NUMBERS N1, 13 |
| S3-DR-08 | F8, F8b | Simulator stuck-drive law uses the wrong axis and two-sided cells; a stuck drive leaves generation below load for 51 % of seize angles | Model and design | Medium | 5, 13 |
| S3-DR-09 | F9; ch07 F10 | Simulator tumbling generation multiplied by cos β (7–14 % low) | Model | Low | 2, 7, 13 |
| S3-DR-10 | F10 | 2.75 %/yr array degradation not supported by the trapped-radiation environment (≤ 1.3 % in 3 years) | Design basis | Medium | 4, 13, 15 |
| S3-DR-11 | F11 | Simulator generation uses 65 °C while its thermal network gives a 31.6 °C sunlit wing mean | Model | Low | 8, 13 |
| S3-DR-12 | ch01 F8; C10-1 | Over-current trips are not 150 % of nominal; ratios 1.28 to 10.9; a payload fault can draw 83.5 W | Design | Medium | 1, 10, 14, 15 |
| S3-DR-13 | C10-2 | No protection upstream of the line limiters; hard short 96 A; soft short drains the battery in about 1.8 h | Design | High | 10, 11 |
| S3-DR-14 | C10-4 | PDM-B switchover droops the bus 3.6 V per ms at nominal load | Design | Medium | 10, 14 |
| S3-DR-15 | ch05; C9-2 | Buck headroom of the 18-cell string at hot EOL only 0.91–2.15 V; vanishes above 76 °C | Design | Medium | 5, 9, 14 |
| S3-DR-16 | C9-3 | Cold string Voc 58.1 V needs a 100 V-class switch unless the wing stays above −42.8 °C | Design | Medium | 5, 9, 13, 14 |
| S3-DR-17 | ch06 F9; ch07 | Cycle life governs the battery: 96.3 Wh needed against 100 Wh fitted; 0.83 of need with the 87 Wh window and 20 % fade | Design | Medium | 6, 7, 14 |
| S3-DR-18 | C11-2 | Simulator cell failure modelled as a fixed −3.7 V, exact only at 58.3 % SoC | Model | Low | 11, 13 |
| S3-DR-19 | C11-3 | AOCS line shed at 26.5 V, before AOCS safe mode at 26.1 V | Design | High | 11 |
| S3-DR-20 | C11-4 | Heater duty can reach zero while a cold battery is charged at up to 68 W of surplus; no temperature charge inhibit | Design | Medium | 9, 11, 14 |
| S3-DR-21 | C11-5 | No on-board monitor for a cell failure or a soft short | Design | Medium | 11, 15 |
| S3-DR-22 | C12-3; ch15 | Passivation needs a battery-isolation switch, a non-volatile charge inhibit and a bus supply for the receiver on array power | Design | Medium | 12, 15 |
| S3-DR-23 | ch13 | Simulator drive parks through eclipse and reacquires at 1°/s: 0.62–0.78 W per orbit | Model and flight software | Low | 12, 13, 15 |
| S3-DR-24 | ch02 observation; ch15 | No Sun-distance factor in the simulator: 6.9 % seasonal swing missing; worst β near aphelion | Model | Low | 2, 13, 15 |
| S3-DR-25 | ch14, ch15 | COM-001 expects about 74 W Sun-pointed at EOL; configuration gives 80.2 W | Document | Low | 14, 15 |
| S3-DR-26 | ch15 | COM-001's 50 % end-of-eclipse SoC criterion is 4.2 points above the UV flag; derived planning floor 62 % | Document and operations | Medium | 15 |
| S3-DR-27 | ch10 (iodine baseline, 2026-12-04) | The 82 W iodine propulsion line: trip at 1.17 × its 3.417 A worst-case current (rule 1.5); a single AWG 24 pair drops 266.4 mV against the 240 mV allocation (three paralleled pairs: 88.8 mV); worst-case sum of line currents 6.17 A at 24 V exceeds the 6 A battery pin rating | Design | Medium | 10 |

*[Source: Chapters 1–15; analysis/CHANGES_ch01–ch15.md; EOSAT1_EXTENSIONS.md and analysis/EXTENSIONS_chNN.md]*

## E.2 Findings

**S3-DR-01 One shorted battery cell.** EOSAT-1's battery is eight cells in series with no bypass device, and the protection ladder of `simulation.yaml` is fixed in volts for eight cells. A shorted cell leaves a seven-cell pack of 29.4 V at full charge, only 1.0 V above the 28.4 V under-voltage flag; the flag is then reached at 88.1 % state of charge, above the nominal eclipse minimum, so the payload is shed every orbit, and at the datasheet's recommended 4.0 V per cell the pack never rises above the flag (Chapter 7). A charger still regulating 33.6 V would push the seven remaining cells to 4.80 V each, well above their 4.2 V limit (Chapter 11). The energy budget alone closes with the failure (Chapter 12), so only the protection analysis shows the problem. ECSS-E-ST-20 asks for tolerance of one cell failure [ECSS-E-ST-20]. *Options:* a cell-count-aware ladder and end-of-charge voltage, rescaled by 7/8 when a cell failure is detected; a cell bypass device; a 4S-2P battery. *Recommendation:* the cell-count-aware ladder and charge voltage, a per-cell over-voltage cut-off in the battery management, and a monitor for the voltage step (S3-DR-21); a bypass device for a successor. EPS-R6 stays open until then.

**S3-DR-02 Battery resistance.** `internal_r_ohm: 0.05` is the whole-pack value the simulator uses; eight cells at the datasheet's 40 mΩ (1 kHz, ohmic only) give 0.32 Ω, and the NASA PCoE cell's charge-transfer resistance suggests up to 0.82 Ω at DC (Chapter 6). The book uses 0.32 Ω for sag and heat. *Recommendation:* measure the 10 s DC resistance of the flight cells at acceptance (Chapter 14) and set the configuration from it.

**S3-DR-03 Battery capacity and OCV curve.** The configuration's 100 Wh is the nameplate; the datasheet quotes 87 Wh in its recommended 23.6–32.0 V window. An OCV curve that meets the datasheet's 3.6 V nominal voltage and both of its capacity points holds only 69.4–71.0 Wh in that window, so one of the datasheet's figures is defined differently or optimistic (Chapter 6). Chapter 13 shows that the curve's shape moves the time to the under-voltage flag by hours. *Recommendation:* a C/20 OCV measurement on lot samples (Chapter 14); keep 100 Wh in budgets with 87 Wh as the sensitivity case until then.

**S3-DR-04 Stale manual load figures.** The manual's mode table (about 29 W nominal, 33 W imaging) and an `eps.yaml` comment (28.8 W) predate the move to mode-dependent AOCS billing and contact-derived transmitter duty; the configuration's own budget tool gives 22.9 W and 26.5 W, which the book and O1 use. The manual's safe-mode figure of about 20 W matches a bottom-up 19.5 W only with the battery heater on (Chapters 1, 7, 12). *Recommendation:* regenerate the manual table from the budget tool.

**S3-DR-05 Battery heater power.** `tcs.yaml` gives the battery heater 8 W; the BPX datasheet's integral heater is 6 W. The difference matters only for sinks colder than −15 °C (Chapter 7). *Recommendation:* confirm which heater is flown and align the configuration.

**S3-DR-06 Simulator string voltage and architecture label.** The simulator publishes a constant string voltage of 32.4 V, equivalent to about 15 cells, which straddles the 24.0–33.6 V bus and could only be tracked by a buck-boost converter, while a code comment calls the bus "direct energy transfer" and the model applies an MPPT efficiency (Chapters 1, 8). Chapter 8 proposes a series buck MPPT with 18-cell strings. *Recommendation:* publish 18 × Vmp(T) as the string voltage and correct the comment; rule on the architecture (PLAN open question 1).

**S3-DR-07 Orbit altitude convention.** The TLE mean motion of 15.24 rev/day gives a semi-major axis 494 km above the equatorial radius, against the 513 km of `orbit.yaml`; the eclipse fraction moves by about 0.002 across that range, which changes no S3 conclusion (NUMBERS note N1). *Recommendation:* passed to O1 and S5, which own the orbit.

**S3-DR-08 Stuck solar-array drive.** The simulator's non-tracking branch rotates the wing normal about body Z with cells on both faces, although the drive axis is Y, so a stuck drive gives 20.7–22.8 W whatever the seize angle; the physical range with one-sided cells is 11.95–27.79 W, and the manual's "about 36 %" loss matches neither (Chapter 5). For 51 % of seize angles a stuck drive leaves generation below the 22.9 W nominal load. *Recommendation:* use the tracking branch's normal and one-sided cells in the stuck branch; correct the manual; give O1's contingency card the attitude response (rotate about Y to put the frozen wing normal on the Sun, 41.2 W).

**S3-DR-09 Tumbling generation.** The simulator's fallback for a spacecraft without a Sun vector multiplies the Cauchy mean projection by cos β, which understates tumbling generation by 7–14 % (Chapters 2, 7). The error is conservative. *Recommendation:* remove the factor or document it as a planar-tumble assumption.

**S3-DR-10 Array degradation rate.** Three years of AE8/AP8 trapped radiation behind 100 µm coverglass give at most 1.3 % loss of maximum power; the configuration's 2.75 % per year would need about 93 times the trapped-particle fluence (Chapter 4). The rate is kept as a conservative allowance for solar protons, UV, contamination and cycling, none of which has been quantified. *Recommendation:* build the end-of-life factor from D3's solar-proton fluence and explicit allowances in Phase C; confirm with the first year's trend (Chapter 15, which shows a year of telemetry fixes the rate to about 0.05 %/yr).

**S3-DR-11 Array temperature.** The simulator's generation uses a constant 65 °C while its thermal network computes a sunlit wing mean of 31.6 °C on the worst-generation day, so generation is underestimated by 7.2 % on the wings on average and by about 20 % just after eclipse (Chapters 8, 13). *Recommendation:* keep 65 °C for sizing until S2 supplies a correlated hot case; couple the network temperature to generation in the simulator for operations training.

**S3-DR-12 Over-current trip levels.** The configuration's comment says each trip is 150 % of the line's nominal current at 28 V; the ratios of trip to worst-case current at 24 V actually range from 1.28 (AOCS) to 10.9 (payload), so a payload fault could dissipate 83.5 W before tripping and the computer line 57.6 W (Chapters 1, 10). *Recommendation:* set each trip at 1.5 times the worst-case line power at 24.0 V (Chapter 10, Table 10.1), with the AOCS and propulsion trips checked against their transient current profiles from S4 and S5.

**S3-DR-13 Faults upstream of the line limiters.** The BPX has no internal over-current protection; a hard short on the battery side of the distribution would draw 96 A (420 A with the configured 0.05 Ω), and a soft short such as the simulator's 80 W `bus_short` drains the battery in about 1.8 h even after full load shed (Chapter 10). *Recommendation:* a fuse pair at the battery terminal (5 A), a main-bus current limiter between 3.33 and 6 A, and an unaccounted-current monitor (S3-DR-21).

**S3-DR-14 PDM-B switchover.** With 220 µF of bus capacitance, the bus falls 3.6 V per millisecond at nominal load while the cold-redundant PDM-B is switched in (Chapter 10). *Recommendation:* make-before-break switching for the unswitched lines, or a computer that tolerates the reset and a procedure that expects it; verify with the switchover test of Chapter 14.

**S3-DR-15 Buck headroom at hot end of life.** An 18-cell string at 65 °C and end of life gives a maximum-power voltage only 0.91 V above the 36.12 V a buck converter needs to charge to 33.6 V (Chapter 5), or 2.15 V against the 33.4 V bus cap (Chapter 9); the headroom vanishes for a wing above about 76 °C and depends on the assumed 5 % end-of-life voltage loss. *Recommendation:* pass the 76 °C limit to S2 as a requirement; confirm the cell temperature coefficients at lot acceptance (Chapter 14); consider 19-cell strings if S2's hot case is close.

**S3-DR-16 Converter voltage rating.** The cold 18-cell string at eclipse exit reaches 58.1 V at −60 °C, which needs a 100 V-class switch at 0.75 derating unless S2 shows the wing stays above −42.8 °C (Chapters 5, 9). The simulator's constant-temperature generation model never sees the cold case (Chapter 13). *Recommendation:* specify a 100 V-class converter input until S2's cold case is known; include the cold Voc in the SAS rating for system tests (Chapter 14).

**S3-DR-17 Battery cycle life governs.** With the D1 fit to Preger's NMC data, the cycle life at the nominal 13.3 % depth of discharge is 1.63 times the three-year need on the nameplate, but 0.83 times with the 87 Wh datasheet window and 20 % end-of-life fade together (Chapter 6). The governing sizing case needs 96.3 Wh against 100 Wh fitted, a 4 % margin (Chapter 7). *Recommendation:* no downsizing; screen cells to the capacity and matching limits of Chapter 14; trend capacity in orbit (Chapter 15).

**S3-DR-18 Simulator cell-failure model.** A failed cell is modelled as a fixed −3.7 V on the battery voltage, which equals a true seven-cell pack only at 58.3 % state of charge; at the nominal eclipse minimum it leaves the bus 0.24 V higher, and the simulator shows no load shed where real hardware would shed every orbit (Chapter 11). *Recommendation:* model the failed cell as a 7/8 scaling of the pack voltage.

**S3-DR-19 AOCS line shed before AOCS safe mode.** The AOCS line, which carries the wheels, magnetorquers and all AOCS sensors, is shed at 26.5 V, before AOCS safe mode is commanded at 26.1 V, so safe mode would start without sensors or actuators on hardware (Chapter 11). *Recommendation:* split the AOCS line so that the safe-mode sensors and magnetorquers stay powered, or reorder the ladder.

**S3-DR-20 Charging a cold battery.** FDIR state-of-charge stage 2 sets the battery heater duty to zero at 20 % and stage 3 restores only to 10 %; a cold battery could then be charged at up to 68 W of surplus in sunlight (Chapter 11), outside the 0–45 °C charge window (EXT-S3-04). *Recommendation:* a temperature charge inhibit in the charge controller, independent of the FDIR stages; test it in thermal vacuum (Chapter 14).

**S3-DR-21 Missing monitors.** A cell failure and a soft short both have operations cards (CTG-013; CTG-001 and CTG-023) but no on-board detection (Chapter 11). *Recommendation:* two software monitors, a battery-voltage step of about one-eighth of the pack voltage that no load change explains, and the battery current minus the sum of the line currents; both can be trended on the ground as well (Chapter 15).

**S3-DR-22 Passivation.** Passivation needs the battery to be isolated permanently and the receiver to stay powered long enough for the final commands. The battery-clamped bus as configured has neither a battery-isolation switch nor a way to hold the bus on array power (Chapter 12), and EOSAT-1's passivation card opens the charge path through the charge regulator, whose state, if volatile, would return to charging after the computer browns out (Chapter 15). *Recommendation:* a latching or fused charge inhibit that survives a power cycle, the main-bus limiter of S3-DR-13 as the isolation element, and a small regulator holding the bus within the receiver's input range on array power; L2 owns the requirement.

**S3-DR-23 Drive parked in eclipse.** In the simulator the solar-array drive stops when the Sun vector disappears at eclipse entry and turns back at 1°/s after eclipse exit, through about 128°, losing 0.62–0.78 W of orbit-average generation (1.4–1.7 %), which is the whole of the closed-form–simulator difference noted in Chapter 12 (Chapter 13). A flight controller that behaved the same way would lose the same power. *Recommendation:* the flight software (S7) keeps the drive turning at orbital rate through eclipse or pre-positions it for the predicted exit bearing; the simulator does the same, after which the closed form and the simulator agree within −0.30 to +0.22 %.

**S3-DR-24 Sun distance.** The simulator holds the solar irradiance at 1361 W/m² all year. The real irradiance varies by 6.9 % peak to peak; EOSAT-1's worst-generation β falls three weeks after aphelion, where the EOL generation is 44.2 W instead of 45.7 W (Chapter 2), and a degradation trend normalised without the distance factor is meaningless for windows shorter than several years (Chapter 15). *Recommendation:* add the inverse-square distance factor to the simulator's irradiance and to every budget that claims a worst case.

**S3-DR-25 COM-001 end-of-life power.** COM-001 step 3 states that about 74 W is expected with the spacecraft Sun-pointed at end of life; with both wings tracking and +X on the Sun, the configuration gives 80.2 W (0.300 m² × 267.2 W/m²), and the whole-spacecraft peak at end of life is 80.8 W (Chapters 14, 15). *Recommendation:* correct the card to about 80 W, so that a real 7.7 % shortfall in year three is not accepted as normal.

**S3-DR-26 End-of-eclipse state-of-charge floor.** COM-001 step 6 requires an end-of-eclipse state of charge above 50 %, which is 4.2 points above the open-circuit under-voltage flag and inside the 6-point uncertainty of the OCV curve. A planning floor derived from the protection ladder, the battery's resistance, the OCV uncertainty and one further eclipse at survival load is 62 % (63.4 % with 20 % fade) (Chapter 15). *Recommendation:* the mission planner uses 62 %; COM-001 cites the same derivation; the floor is recomputed when the flight cells' OCV curve is measured.

**S3-DR-27 The iodine thruster's power line.** Since 4 December 2026 the `prop` line carries 82 W (60 W firing, 20 W reservoir heater, 2 W power-unit standby; `simulation.yaml` `eps.line_power_w.prop`), 3.417 A at 24 V. Its 4.0 A trip is 1.17 times that current, below the 1.5 rule of S3-DR-12, and the inrush and ignition transients are not yet known (S5). Over the 0.40 m line a single AWG 24 pair drops 266.4 mV round trip against the 240 mV allocation; three paralleled AWG 24 pairs drop 88.8 mV, the arrangement the design note proposes, and D4 owns the connector side (PDM J1). The sum of all worst-case line currents rises from 3.33 A to 6.17 A at 24 V, above the 6 A battery pin rating, so either the operations rules forbid firing with the cooler, high-power transmitter and wheels all at their maxima, or the pin rating is revisited. Options: (a) adopt the three-pair harness and a 5.15 A trip; (b) add a flight rule tying arcs to the cooler and transmitter states; (c) confirm the thruster's current profile with the supplier. Owner: S3 with S5 and D4.

## E.3 Notes that are not findings

The drafting logs also record observations that need no design change but that a reviewer will want to see:

- The analysed tracking-and-conversion efficiency, 0.981, is 1.1 % above the simulator's constant 0.97, and the bottom-up array harness efficiency, 0.983, is 3.5 % above the configured 0.95; both configured values are conservative (Chapters 9, 10).
- The configured wings are 2.1 times the area the imaging budget needs at the worst β (Chapter 5).
- The energy budget closes with one wing string lost and one cell shorted at a 39.3 % GSFC margin, far above the ECSS 5 % (Chapter 12).
- The imaging power limit, 77 % at a 1.10 ratio, is recovered bottom up to within 0.6 points of the simulator; thermal (32 %) and illumination (64 %) limits bind first (Chapter 12).
- The simulator's state of charge is energy-based and a battery-management unit counts charge; the two differ by about 1.5 points per eclipse swing near full charge (Chapters 9, 13).
- The four-point single-diode fit is sensitive to the assumed shunt resistance; chapters 3 and 5 use 1 × 10⁵ Ω cm², chapter 9 a different effective fit with the same maximum-power point; MPP-region results are unaffected (Chapter 3).
- The open-circuit voltage temperature coefficient EXT-S3-09 was defined as −6.0 mV/K in chapter 5 and −6.2 mV/K in an early chapter 9 script; the scripts now agree on −6.0 mV/K (Chapters 3, 5, 9).
- Some entries of the NASA state-of-the-art cell table mix irradiance and power columns; noted where the table is used (Chapter 3).

## E.4 Reference

- [ECSS-E-ST-20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022. https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/
