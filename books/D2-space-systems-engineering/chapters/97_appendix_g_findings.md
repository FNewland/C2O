# Appendix G — Register of Design-Review Findings

This appendix collects every design-review finding raised in this book. A finding records a problem that the analysis of a chapter exposed in EOSAT-1's baseline: a margin that does not close under one policy, a trace that passes on a weak basis, a check that tests something other than its requirement, a schedule that puts a commitment before the decision it depends on. The book presents each finding with the analysis behind it and the options open to the project, and leaves the EOSAT-1 configuration as it is; the decision belongs to the author, the editor of the series and, where the finding touches another volume, that volume's owner. Identifiers follow the series form `<VOL>-DR-nn` [EOSAT1_SERIES_BASELINE].

Table G.1 is the register. Table G.2 lists the findings of other volumes that this book cites without owning. Table G.3 records the provisional identifiers used during drafting and the final ones that replaced them, so that the drafting logs (CHANGES.md) can be read against the chapters.

## G.1 D2 findings

**Table G.1** — Design-review findings of volume D2: identifier, where the book develops it, the finding, the analysis that supports it, the options, the recommendation made in the text, and the owner of the decision.

| ID | Where | Finding | Analysis | Options | Recommended in the text | Owner |
|---|---|---|---|---|---|---|
| D2-DR-01 | Ch 2 §2.5.3; Ch 5 §5.6.2; Ch 4, 7, 8 | The 4 MiB image size behind SR-DAT-001, MR-005 and the payload data ICD does not follow from the payload design: the focal plane gives a 100.7 MB raw frame, 25.2 times larger (`payload.yaml` records the 4 MiB as a deliberate training abstraction) | At HIGH (128 kbit/s) the raw frame needs 6291 s (14.0 mean passes); at compression 4, 1573 s (3.5 passes); 24.7 % of a frame fits one pass | (a) Define a region-of-interest or binned product as a payload requirement; (b) raise downlink capacity; (c) keep the abstraction and mark the trace as resting on an assumption | (a) | P1 with O2 |
| D2-DR-02 | Ch 3 §3.5.3; Ch 7 §7.5.2, §7.8; Ch 14 | The ΔV budget closes under EOSAT-1's own margin rule and fails under ESA's assessment-study rule; the SEP's choice of rule decides closure | Capability 66.9 m/s; required 64.1 m/s (EOSAT-1 rule, +2.8 m/s) against 74.0 m/s (ESA rule, −7.2 m/s); margin under the EOSAT-1 rule vanishes at 1.16 × design drag; ESA rule needs 0.4436 kg propellant | (1) Keep the EOSAT-1 rule with an R-02 drag trigger; (2) adopt the ESA rule and load 44 g more propellant; (3) lower the disposal target (405 km perigee), still −2.8 m/s under ESA | (1) | System engineer with S5 and O3 |
| D2-DR-03 | Ch 5 §5.6.2 | The imager's line rate and readout (244 Hz, 95.9 Mbit/s) were not re-derived when the orbit moved to 513 km | The matched values at 513 km are 210.8 Hz and 82.9 Mbit/s: 15.7 % over-sampling along track | (a) Re-derive the line rate at 513 km and update `payload.yaml`, the ICD and the readout timing; (b) keep 244 Hz as an accepted deviation (28.8 m along track against 33.4 m across); (c) re-derive the field of view to restore the 240 km swath | (a), if the imager is still in Phase C | P1 |
| D2-DR-04 | Ch 5 §5.6.4; Ch 7 §7.3.2; Ch 6 Worked Example 6C; Ch 13 | The launch mass line is controlled against the CDS 6U typical maximum of 12.00 kg, which EOSAT-1 exceeds; the mass margin is negative at every review | Wet mass 12.40 kg (0.40 kg over); margin −35.6 / −24.6 / −17.2 / −3.4 % at SRR / PDR / CDR / AR under D1 Table 8.4; allocation needed at PDR 14.95 kg | Request for deviation and a mission-specific allocation in the 6UXL dispenser slot (series baseline); mass reduction | Deviation at PDR with the dispenser allocation; Ch 13 closes SR-MASS-001 against the deviated requirement | V2, with the system engineer |
| D2-DR-05 | Ch 6 §6.6.1; Ch 7 | The impact analysis of ECR-002 (orbit 450 → 513 km) missed the disposal analysis and the imager line rate | Natural lifetime at solar minimum went from 4.8 to 14.2 years, so SR-EOL-001 was lost for nine months before the disposal change | Add the trace from orbit altitude to every requirement and analysis it feeds; re-run the impact sets of past ECRs | Impact sets generated from the trace | System engineer |
| D2-DR-06 | Ch 6 §6.6.2 | The mass items of the configuration sum to 11.23 kg against the configured 12.0 kg dry mass | 0.77 kg (6.4 %) is not assigned to any thermal node (X-01) | Carry an explicit unallocated line in category D; move the mass into the structure node (3.97 kg) | Explicit unallocated line until the editor rules | System engineer with S1 and S2 |
| D2-DR-07 | Ch 8 §8.3.4 | The disposal approach (propulsive burn) was adopted without a recorded trade, and a scored trade prefers a drag sail | Weighted scores 3.60 (sail) against 3.05 (burn); the ranking flips if the launch-mass weight exceeds 0.297, if the sail cannot be accommodated, or if the area-time product is counted (0.29 against 1.06 m²·yr) | Record the trade and keep the burn with its rationale; adopt a sail; carry both | Record the trade with its sensitivity | System engineer with S5 and L2 |
| D2-DR-08 | Ch 8 §8.4.3 | The ground-sample-distance TPM has sat in its watch band since PDR | 33.4 m against D2's proposed 35 m design-to value; the requirement SR-PL-001 (Ch 2) sets 40 m and is met | Confirm the design-to value; accept the watch status | Owner decision on the threshold | P1 |
| D2-DR-09 | Ch 1 §1.6; Ch 9 §9.8.3; Ch 14 | The CRR, fixed at T0 + 28 d, precedes the worst-case end of LEOP and commissioning | O1's planning range ends at 31 d, 3 d after the CRR date | Schedule the CRR on the closure of COM-013 plus 7 d for the report, with T0 + 28 d as a planning date; move the planning date to T0 + 38 d | The first | System engineer with O1 |
| D2-DR-10 | Ch 10 §10.4 | At PDR the expected cost of the two cost-bearing discrete risks exceeds the estimating reserve | Expected cost of R-01 and R-04: 146.6 kCAD, 108 % of the P80 − P50 reserve (135.4 kCAD) | Hold reserve = P80 + discrete expected cost (2 408 kCAD) and release it as risks retire; fund mitigations that cut the expected cost; accept P80 and document the exposure | The first | Project manager |
| D2-DR-11 | Ch 10 §10.4, §10.6.1; Ch 3; Ch 14 | With the drag area at the body ram-face value (series finding owned by S5) the ΔV margin under EOSAT-1's own rule becomes negative | Margin −0.38 m/s (design area: +2.78 m/s); at 1.5 × design drag −5.94 m/s | Raise R-02 to likelihood 4 until S5 rules; trigger at measured drag make-up above 8.75 m/s per year | As stated | System engineer, pending S5 |
| D2-DR-12 | Ch 11 §11.5.4 | At month 15 the earned-value forecast slip exceeds the schedule margin to the launch delivery date | Slip 3.1 months by earned schedule and 4.5 by T/SPI against 1.8 months of margin; TCPI 1.182, 38 % above the CPI achieved | Add effort on the imager and integration critical path from reserve; compress testing (not recommended); re-manifest to a later launch (about 92 kCAD); descope | The first | Project manager |
| D2-DR-13 | Ch 12 §12.6.1 | The imager is at TRL 5 at PDR, below the TRL 6 expected for Phase C entry | Holding PDR for the engineering-model test costs 17 weeks against 8 weeks of margin | Delta-PDR for the imager at week 44 (2024-11-11) with a pre-agreed off-ramp to a catalogue imager; hold PDR; accept the risk | Delta-PDR with off-ramp | System engineer with P1 |
| D2-DR-14 | Ch 12 §12.6.2 | The propulsion module's TRL ratings in X-05 (6 at PDR, 7 at CDR) are not supported | Heritage category C (modified); 0.82 kN·s needed in 1U, 2.04 times the lower bound of the only flight-demonstrated 1U-class product in SST-SOA 2026; no QM | Correct X-05 to TRL 5–6 at PDR and 6 at CDR until supplier qualification data covering ≥ 0.82 kN·s are assessed; add a delta qualification of the mounting and thermal interface | As stated | System engineer with S5 |
| D2-DR-15 | Ch 13 §13.4.2; Ch 16 | The power-budget CI gate tests the `nominal` profile while SR-PWR-001 is written for nominal operations with imaging | Gate passes (worst nominal ratio 1.97); the requirement's case also passes (1.70), but a change to the imager load would leave the gate green | (a) Extend the gate to every profile a requirement names; (b) reword SR-PWR-001; (c) add a CI job next to the requirement that reads the tool's output | (a) | System engineer with S3 |
| D2-DR-16 | Ch 14 §14.5.2; Ch 16 | The 38 m/s disposal reserve is met at the ELR only while two-year average drag stays below 1.51 × design (1.44 × with the blowdown capability) | 45.7 m/s at ELR at design drag, 7.7 m/s over the reserve; 38.1 m/s at 1.5 × design drag | (a) Make the reserve a monitored trigger that stops drag make-up; (b) end drag make-up earlier; (c) lower the disposal target ΔV; (d) accept as R-02 with the trigger of (a) | (a) | System engineer, with L2 and S5 |
| D2-DR-17 | Ch 14 §14.5.5; Ch 15 §15.4.1; Ch 16 | The six-month ISED notice of decommissioning falls 156 days before the scheduled ELR | Decommissioning 2028-09-18 (ELR + 28 d, assumed); latest notice 2028-03-18; final report due 2028-11-17 | (a) Split the ELR into a decision review by early March 2028 and a disposal readiness review in August; (b) send the notice as a planned intent; (c) move the ELR to March and shorten the active phase | (a) | System engineer with O1 and L1 |
| D2-DR-18 | Ch 14 §14.4.2; Ch 16 §16.8.3 | Telecommands that write on-board parameters or memory carry no criticality class | Of 220 commands, 5 are critical and 15 caution; `MEM_LOAD`, `SET_PARAM` and the four `AOCS_SET_TORQUE_GAIN_*` commands have no class; Hitomi pattern (R-07) | (a) Class them critical with a parameter-change card; (b) class them caution and rely on the change procedure; (c) accept with rationale | (a) with the nine-step procedure of Table 14.3 | S7 and O1 |
| D2-DR-19 | Ch 16 §16.8.2 | 57 numeric keys of the EOSAT-1 subsystem configuration carry no machine-readable unit | 458 non-identifier numeric keys: 300 (65.5 %) with a unit in the name, 101 dimensionless by name, 57 (12.4 %) unknown, 17 of them fault-protection thresholds | (a) Extend the naming convention; (b) add a unit schema checked by the consistency gates; (c) resolve threshold units through the telemetry database | (b) with (c) | Configuration owner |

*[Source: the chapters and sections named in the table, and their analysis scripts and number logs]*

Several findings share a root and should be decided together. D2-DR-02, D2-DR-11 and D2-DR-16 are three views of the same thin ΔV budget (the total margin under each rule, the effect of the drag area, and the hard reserve at the ELR), and all three depend on S5's ruling on the drag area. D2-DR-03 and D2-DR-05 both come from the orbit change of ECR-002. D2-DR-07 and D2-DR-17 both bear on how EOSAT-1 ends its mission. D2-DR-15, D2-DR-18 and D2-DR-19 are failures of an automated check to cover what it should, and are cheap to fix.

## G.2 Findings of other volumes cited in this book

**Table G.2** — Findings owned by other volumes of the series that this book cites, with where it cites them. The owner volume assigns the identifier.

| Finding (series baseline wording) | Owner | Cited in |
|---|---|---|
| Configured drag area 0.07 m² below the body ram face 0.0827 m² | S5 (L2, D3 cite) | Ch 3, 7, 10, 13 (SR-DRAG-001), 14 |
| First transmission before the CDS 45-minute rule | V2, V1 | Ch 13 (SR-CDS-001, OR-001), 14, 15 |
| S-band PFD exceeding ITU Article 21 limits at nominal power | L1, S8 | Ch 13 (SR-ITU-001), 15 |
| OBC red-high limit above the part rating; imager survival in the cold load-shed case | S2 | Ch 13 (SR-THM-001) |
| Watchdog 30 s in the configuration against 10 s in the manual | S6, S7 | Ch 13 (SR-WDG-001), 16 |
| Clock drift 12 ppm in the configuration against "< 1 ms/day" in the manual | S6, S7 | Ch 13 (SR-CLK-001), 16 |
| Wet mass 12.40 kg above the CDS 6U figure; within the 6UXL slot | V2 (D2-DR-04 is D2's side) | Ch 5, 6, 7, 13, 15 |
| Unallocated 0.77 kg | D2 (D2-DR-06), with S1, S2 | Ch 4, 6 |

*[Source: EOSAT1_SERIES_BASELINE.md; chapters as listed]*

## G.3 Provisional identifiers used during drafting

The chapters were drafted in parallel with provisional numbers. The integrating review of 1 December 2026 replaced every provisional number in Chapters 2 to 12 with its final identifier, merged the three pairs of duplicates shown, and corrected two requirement identifiers that Chapter 9 had taken from an earlier draft of the Chapter 13 VCD. The provisional numbers survive only in the per-chapter drafting logs.

**Table G.3** — Provisional identifiers and their final form.

| Provisional | Chapter(s) | Final |
|---|---|---|
| D2-DR-21, D2-DR-52 | 2, 4, 5 | D2-DR-01 |
| D2-DR-22, D2-DR-72 | 3, 7 | D2-DR-02 |
| D2-DR-51 | 5, 6 | D2-DR-03 |
| D2-DR-53, D2-DR-71 | 5, 7 | D2-DR-04 |
| D2-DR-61 | 6, 7 | D2-DR-05 |
| D2-DR-62 | 6 | D2-DR-06 |
| D2-DR-81 | 8 | D2-DR-07 |
| D2-DR-82 | 8 | D2-DR-08 |
| D2-DR-31 | 1, 9 | D2-DR-09 |
| D2-DR-32 | 10 | D2-DR-10 |
| D2-DR-33 | 3, 10 | D2-DR-11 |
| D2-DR-34 | 11 | D2-DR-12 |
| D2-DR-35 | 12 | D2-DR-13 |
| D2-DR-36 | 12 | D2-DR-14 |
| D2-DR-13 (Ch 13 draft) | 13 | D2-DR-15 |
| D2-DR-14, D2-DR-15, D2-DR-16 (Ch 14 draft) | 14 | D2-DR-16, D2-DR-17, D2-DR-18 |
| D2-DR-17 (Ch 16 draft) | 16 | D2-DR-19 |
| SR-PNT-001, SR-GSD-001 (requirement IDs) | 9 §9.8.2 | SR-AOCS-001, SR-PL-001 (Chapter 2's identifiers) |

*[Source: CHANGES.md (per-chapter drafting logs, merged)]*
