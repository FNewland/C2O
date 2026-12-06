# Appendix F — Register of Design-Review Findings

This appendix collects every design-review finding raised in this book. A finding records a problem that a chapter's analysis exposed in EOSAT-1's baseline: an assumption that does not hold for the mission-success definition, two documents that describe the same function differently, a protection that cannot do its job, a margin below the policy, a requirement that misses the dominant failure mechanism. The book presents each finding with the analysis behind it and the options open to the project, and leaves the EOSAT-1 configuration as it is; the decision belongs to the author, the editor of the series and, where the finding touches another volume, that volume's owner. Identifiers follow the series form `<VOL>-DR-nn` [EOSAT1_SERIES_BASELINE].

Table F.1 is the register. Table F.2 lists findings owned by other volumes that this book cites. Table F.3 maps the provisional identifiers used while the chapters were drafted onto the final ones, so that the drafting records can be read against the book; two pairs of provisional findings described the same problem and are merged.

## F.1 D4 findings

**Table F.1** — Design-review findings of volume D4: identifier, where the book develops it, the finding, the analysis behind it, the options, the recommendation made in the text, and the owner of the decision.

| ID | Where | Finding | Analysis | Options | Recommended in the text | Owner |
|---|---|---|---|---|---|---|
| D4-DR-01 | Ch 3 §3.8.5 | The 1-of-2 solar-wing block holds for survival and nominal operations but not for planned imaging at the project's power margin; the RBD result depends on what "acquire images" means in the mission-success definition | One wing gives 27.67 W worst-β EOL generation; margin ratio 1.208 nominal, 1.045 with planned imaging and 1.071 for manoeuvres, against the 1.10 design margin. Counting wings 2-of-2 gives $R(3\,\mathrm{y})$ = 0.7972 < 0.80; restoring X1 needs per-wing deployment ≥ 0.9918 | (1) Mission-success definition with a degraded-imaging mode, keep 1-of-2; (2) count 2-of-2 and raise deployment reliability; (3) add array margin | (1), with the wing release as a critical item | D4 with S3 and D2 |
| D4-DR-02 | Ch 3 §3.4.3; Ch 5 §5.7.5; Ch 1 §1.5 | The flight manual, the FDIR configuration and the simulator describe the OBC switchover in incompatible ways (FDIR switch after 3 watchdog resets; stay in bootloader awaiting ground; `reboot_count > 4` → emergency without switch; switch by command only), and the reboot counter has no time window | HSIA of OBDH-01; RBD coverage: with $c$ = 0.90–0.99 the OBC pair's 3-year reliability is 0.99538–0.99879 against 0.99917 at $c$ = 1 | (a) Windowed counter with autonomous switch to OBC B; (b) ground switchover with the manual corrected and coverage modelled; (c) keep both descriptions (not acceptable past CDR) | Correct the documents and model coverage now; study the autonomous switch for its false-switch risk (see D4-DR-06) | S6, S7 with D4; O1 for the manual |
| D4-DR-03 | Ch 4 §4.6.3; Ch 16 §16.4.5 | The reliability requirement X1 ($R(3\,\mathrm{y}) \ge 0.80$ by prediction) closes with 0.030 margin on unverified planning rates at an unstated temperature, and does not address the early failures that dominate the field record; no EOSAT-1 requirement asks for functional test time | Field one-year unreliability about nine times the prediction; on Chapter 16's composite measure all EOSAT-1 redundancy buys the same three-year gain as 1 062 h of powered system test at $k$ = 0.5 | (1) Label X1 prediction-basis; (2) add process requirements (functional test hours, screening of critical items, workmanship certification); (3) replace planning rates for the dominant blocks with supplier data and S2 temperatures | All three; Chapter 16 sets the test-time requirement PA-03 at 500 h in flight configuration plus an end-to-end run from bootloader start | D4 (PA plan), D2 (requirement), V1 (test), S2 (temperatures) |
| D4-DR-04 | Ch 5 §5.7.5; Ch 13 §13.7.4 | The non-switchable `obc` and `ttc_rx` lines have overcurrent thresholds in `simulation.yaml` that the EPS model never applies, and nothing defined protects the bus from a short on them (FMECA category 1, propagation) | FMECA row EPS-07; `eps_basic.py` trips switchable lines only | (a) Non-latching current limiter on each non-switchable line; (b) fuse above the limiter; (c) piece-part FMEA showing propagation not credible | (a) | S3 with D4 |
| D4-DR-05 | Ch 5 §5.7.5 | The magnetometer is single string, unmonitored on board, and mounted on a deployed boom that the Chapter 3 RBD omits | Boom adds about 0.02 failure probability at the 0.98 planning value; validity flag seen only on the ground | (a) On-board field-magnitude check against the IGRF prediction; (b) second magnetometer on the body; (c) accept as critical item with screening | No single option chosen in Ch 5; Ch 16 shows a second unit buys little against functional test time | S4 with D4 |
| D4-DR-06 | Ch 6 §6.7.6 | The OBC A/B and PDM A/B switchovers need ground commands that the primary's failure prevents from being executed (OBC) or received (PDM, if the non-switchable lines run through the failed path); the RBD credits both with perfect switching | Command-link fault tree: loss over 3 years rises from 0.00251 to 0.05884 with the switchover coverages at zero; the mission-success $R(3\,\mathrm{y})$ of Chapter 3 falls from 0.830 to 0.783, below X1 | (a) Autonomous OBC switch after resets within a window; (b) hardware-decoded command path; (c) ORing diodes from both PDM paths for the non-switchable lines; (d) accept as SPFs and correct the RBD | (a) and (c) together | S6, S3, S8 with D4 |
| D4-DR-07 | Ch 8 §8.7.2 | The UHF beacon, on the non-switchable `ttc_rx` line with transmit enabled by default, has two hardware RF inhibits in the dispenser against the three of CDS 2.3.7 | Inhibit audit (Table 8.2) from `eps.yaml`, `ttc.yaml` and X8 | (a) Third deployment switch; (b) beacon on its own switchable line, enabled after 45 min; (c) hardware transmit-enable on the beacon | (b) keeps the beacon independent; (a) is the simplest; set the enable time to meet the 45-minute rule | S8, L1, V2 with D4 |
| D4-DR-08 | Ch 10 §10.4.3 | `aocs_safe_v` (26.1 V) and `cascade_v` (25.9 V) are 0.2 V apart, inside the ±0.25 V worst-case error of a realistic bus-voltage telemetry chain | Worst-case analysis of the measurement chain; ±1.065 V with 1 % resistors (Problem 10.3) | (1) Evaluate all bus thresholds on one channel; (2) widen the gap to about 0.5 V; (3) tighter telemetry chain verified in TVAC | (1), with the accuracy written into the EPS requirements | S3 with D4 |
| D4-DR-09 | Ch 11 §11.2.5 | The proposed 20 krad(Si) part qualification level gives RDM 1.197 against the upper-bound dose (16.71 krad(Si) behind 2.5 mm), below ECSS's 1.2 | Dose bracket from the screening model and published points; screening estimate 5.4 krad(Si) gives margin 3.7 | (1) Obtain D3's dose–depth result and keep 20 krad(Si) if the dose is ≤ 10 krad(Si); (2) raise the level to 33.4 krad(Si); (3) spot shielding | (1), with (3) as fallback | D3, D4 |
| D4-DR-10 | Ch 11 §11.3.3; Ch 13 §13.7.6 | Line-level overcurrent protection cannot detect single-event latch-up in commercial parts behind converters | A 0.99 W latch-up adds 0.040 A against 2.309 A of headroom on the payload line | (1) Current limiter with power cycling on rails feeding parts without latch-up data; (2) latch-up-immune parts; (3) lower the line trips | (1) and (2); (3) helps only partly (D4-DR-13) | Unit designers, S6, with D4 |
| D4-DR-11 | Ch 11 §11.3.5 | The rule `obdh.reboot_count > 4` → `spacecraft_emergency` counts lifetime reboots and will trip on ordinary single-event interrupts | P(emergency within 3 years) = 0.984 at one SEFI reboot per 100 days | (1) Sliding-window count; (2) routine counter clearing by operations; (3) on-board reset after nominal operation | (1), verified on the simulator | S7, O1 with D4 |
| D4-DR-12 | Ch 12 §12.6.2 | Two coatings named in the thermal design (radiator white, baffle black) fail the CDS and ECSS mass-loss screens; the black faces the cooled focal plane | GSFC outgassing records: TML 5.82 %, RML 4.09 % and TML 2.42 %, RML 1.32 % | (1) Confirm products and retest; (2) bake and retest; (3) deviation for the radiator; (4) passing black or anodised finish for the baffle | (1) and (2) now; (3) and (4) if retest fails | S2, P1 with D4 |
| D4-DR-13 | Ch 13 §13.7.6 | The payload line's 2.5 A overcurrent trip exceeds the derated current of a 24 AWG conductor in the PDM bundle for either wire rating; the trip-to-load ratios run 1.60–12.73 against the "about 150 %" of the configuration comment | Line currents at worst-case bus; MSFC-STD-3012A bundle derating: 2.35 A (200 °C wire), 1.53 A (150 °C wire) | (a) Lower the trip to about 0.5 A from EM inrush data; (b) 22 AWG for the payload line; (c) accept on a fault-current analysis of the payload supply | (a); requirement PA-06 (Ch 16) | S3 with D4 |
| D4-DR-14 | Ch 14 §14.7.6 | OBCP 2 (safe-mode entry) and S19 propulsion rules 8001–8006 are compensating provisions for category II functions, so ECSS-Q-ST-80C Rev.2 Table D-1 puts them in software category B; X6 puts all OBCPs in C | Category assignment cell by cell against Table D-1 | (a) Raise to B with 100 % statement and decision coverage; (b) show an independent hardware compensating provision; (c) deviation | (a); amendment to X6 proposed | S7 with D4 |
| D4-DR-15 | Ch 14 §14.7.6 | Two S19 rules keep triggers that contradict their descriptions: 1001 (named bus under-voltage, fires on `BATTERY_SOC_CRITICAL`) and 2004 (described as attitude error, triggered by a wheel-bearing event; disabled) | `s19_rules.yaml` header and the content test's known-drift list | (a) Change descriptions to match triggers; (b) re-point triggers; (c) delete 2004 and apply (a) to 1001 | (c) | O1 (Flight Operations), S7 |
| D4-DR-16 | Ch 13 §13.7.6 | The iodine thruster's 82 W `prop` line (3.142 A worst case) exceeds the derated rating of one 24 AWG conductor, its 4.0 A trip is above the wire rating, and with every line on the PDM input is about 5.95 A, 1.19 of the J1 rating at the 0.75 derating | `ch13_harness.py` (3.142 A = 2.06 of the 150 °C rating; 246 mV over 2 × 0.5 m); design note §11 item 4 (three pairs pass; J1 1.19) | Three paralleled pairs; arc flight rule excluding imaging and high-rate transmission; larger input connector | Three pairs and the flight rule | D4 with S3, S5 |

*[Source: the chapters cited; analyses in the chapters' scripts and number logs.]*

## F.2 Findings of other volumes cited in this book

**Table F.2** — Series findings owned by other volumes and cited in this book without being re-raised.

| Finding (owner) | Where cited in D4 | How D4 uses it |
|---|---|---|
| Shorted battery cell shifts every voltage-based protection level (S3) | Ch 5 (row EPS-01) | With one cell shorted (7S) EPS safe mode is reached at 79.8 % state of charge; recorded as an S3 finding |
| OBC red-high limit above the part rating; OBC temperature limits differ between `fdir.yaml`, S12 and the manual (S2) | Ch 5 | Noted against the OBC FMECA rows; S2 owns the limit |
| First transmission before the CDS 45-minute rule; separation timer 30 min (V1, V2) | Ch 8 (D4-DR-07) | Any fix to the beacon inhibits should also set the enable time |
| Watchdog 30 s in the configuration against 10 s in the manual (S6, S7) | Ch 1 | Recorded as the known configuration–manual mismatch |
| Radiation shielding baseline 2.5 mm Al-equivalent (D3) | Ch 11 (D4-DR-09) | Dose bracket evaluated behind 2.5 mm, with sensitivity |

*[Source: EOSAT1_SERIES_BASELINE; the chapters cited.]*

## F.3 Provisional identifiers and their final numbers

**Table F.3** — Mapping of the provisional identifiers used while the chapters were drafted to the final identifiers of Table F.1. All chapters and appendices now use the final identifiers; the table is kept so that the drafting records (the per-chapter change logs) can be read against the book.

| Provisional ID | Chapter | Final ID | Note |
|---|---|---|---|
| D4-DR-01 | 3 | D4-DR-01 | — |
| D4-DR-02 | 3 (and Ch 1 open point) | D4-DR-02 | Merged with provisional D4-DR-51 (same problem) |
| D4-DR-51 | 5 | D4-DR-02 | Merged |
| D4-DR-03 | 4 | D4-DR-03 | Merged with provisional D4-DR-P16A, which quantifies its option 2 |
| D4-DR-P16A | 16 | D4-DR-03 | Merged |
| D4-DR-52 | 5 (and Ch 13) | D4-DR-04 | — |
| D4-DR-53 | 5 | D4-DR-05 | — |
| D4-DR-61 | 6 | D4-DR-06 | Option (a) also resolves D4-DR-02 |
| D4-DR-81 | 8 | D4-DR-07 | — |
| D4-DR-91 | 10 | D4-DR-08 | — |
| D4-DR-92 | 11 | D4-DR-09 | — |
| D4-DR-93 | 11 | D4-DR-10 | Related to D4-DR-13 |
| D4-DR-94 | 11 | D4-DR-11 | Related to D4-DR-02 (same counter) |
| D4-DR-95 | 12 | D4-DR-12 | — |
| D4-DR-P13A | 13 | D4-DR-13 | — |
| D4-DR-P14A | 14 | D4-DR-14 | — |
| D4-DR-P14B | 14 | D4-DR-15 | — |

## References

- [EOSAT1_SERIES_BASELINE] Editor's register of series-wide EOSAT-1 decisions, `books/kit/EOSAT1_SERIES_BASELINE.md`, 1 December 2026.
- ECSS-Q-ST-80C Rev.2, CDS Rev. 14.1, MSFC-STD-3012A and the other standards are cited in full in the chapters where each finding is developed.
