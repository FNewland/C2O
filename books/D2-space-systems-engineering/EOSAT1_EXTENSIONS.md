# EOSAT-1 extensions proposed by D2

D2 carries EOSAT-1 from its system requirements (the end of D1's Phase 0/A) to its end-of-life review. The
simulator configuration describes the spacecraft as built and flown; it holds no requirement baseline, no
margin history, no cost, schedule, risk or configuration-item records. The values below fill those gaps. Each is
marked `[EXTENSION]` where first used in the text, is machine-readable in `analysis/d2_extensions.yaml` where it
is numeric, and is checked against the configuration (`sim/configs/eosat1/`, O1 number log commit 2373ae0).
Status of every item: **proposed 2026-12-01**, for the editor to reconcile with D4, V1, V2 and S1–S8.

| ID | Extension | Kind |
|---|---|---|
| X-01 | Unallocated dry mass line, 1.10 kg (0.77 kg before the iodine thruster) | config finding + proposal |
| X-02 | Launch mass allocation history | proposal, owner V2 |
| X-03 | Equipment maturity categories by phase | proposal |
| X-04 | Requirement baseline (seed set, ~200 requirements) | proposal |
| X-05 | TRL and heritage of each unit at SRR, PDR, CDR | proposal |
| X-06 | Cost baseline (bottom-up, kCAD 2025) | assumption set |
| X-07 | Review schedule and model philosophy | assumption set |
| X-08 | Design life: 2-year active phase, 3-year EPS sizing case | reconciliation |
| X-09 | Risk register seed | proposal |
| X-10 | Configuration baselines and change history (from real config rulings) | proposal |
| X-11 | EVM status data set at month 15 | teaching data |

---

## X-01 Unallocated dry mass line — 1.10 kg

**Finding.** `subsystems/tcs.yaml` splits the 12.0 kg dry mass (`prop.yaml sc_dry_mass_kg`, equal to
`aocs.yaml mass_properties.mass_kg`) into thermal nodes and says the structure node (3.2 kg) is "the 12 kg budget
minus every unit below". The nodes sum to 10.90 kg (battery dry mass recovered from its stated capacitance, 0.60 kg;
propulsion unit 0.822 kg, the NPT30-I2-1U brochure wet mass of 1.2 kg less 0.378 kg of iodine, checked against the
tcs.yaml `prop` and `thruster` capacitances, 0.832 kg). 1.10 kg, 9.1 % of dry mass, is not assigned to any node:
the 0.77 kg gap the nodes had with the former 1.150 kg LMP-103S module (until 2026-12-04), plus the 0.33 kg the
iodine unit saves, which prop.yaml holds as unallocated margin (series baseline).
**Proposal.** D2's mass budget carries a line "unallocated: UHF beacon and antenna, GPS receiver, magnetometer,
fasteners, balance mass, propulsion saving" of 1.10 kg, maturity category D, so the budget sums to the
configured 12.0 kg. **Reasoning.** A mass budget whose items do not sum to its total is the kind of discrepancy
a configuration audit catches; it becomes the Chapter 6 status-accounting example. **Consistency.** No config
value changes; thermal capacitances are untouched. The editor may prefer to move the mass into the structure node
(raising it to 4.30 kg; 3.97 kg before the iodine thruster) — **open question Q2**.

## X-02 Launch mass allocation — CDS 12.00 kg, then a mission-specific allocation

**Finding.** EOSAT-1's wet mass is 12.378 kg (12.0 dry + 0.378 iodine; 12.40 kg with the former 0.400 kg monopropellant load). The CubeSat Design Specification
Rev 14.1, Table 1, gives 12.00 kg as the "typical maximum" for 6U and allows larger masses to be evaluated
mission by mission (§2.2.10.1). **Proposal.** The SRR baseline carries the CDS value (12.00 kg) as
requirement SR-MASS-001. Mass growth in Phase B (the propulsion module and the custom imager) breaks it; at PDR
the project raises a request for deviation and the launch-service agreement sets a mission-specific allocation.
The value of that allocation must come from a public dispenser user guide and belongs to V2 (*Launch Interfaces
and Procurement*). For the worked examples D2 needs an allocation of at least **14.96 kg** for zero margin at PDR
under D1 Table 8.4 (NUMBERS.md 1.10). **Reasoning.** The case teaches allocation, waiver and the coupling between
a launcher ICD and the system budget with numbers that come from the configuration. **Consistency.** No config
change; 12.378 kg is the flown mass. **Open question Q1**: which dispenser and value.

## X-03 Equipment maturity categories by phase

ESA SRE-PA/2011.097 categories (A/B 5 %, C 10 %, D 20 %) assigned per unit, D2 proposal:

| Unit (tcs.yaml node) | CBE kg | Phase A/B | Phase C | Basis |
|---|---|---|---|---|
| structure | 3.20 | C | C | 6U frame with mission-specific decks and brackets |
| panels (6) | 1.49 | C | C | custom PCB panels carrying cells |
| wings (2) | 2.14 | A | A | catalogue 6U double-deployable wing (eps.yaml / tcs.yaml name the class) |
| obc | 0.35 | B | A | catalogue board, cold-redundant pair |
| battery | 0.60 | A | A | catalogue battery pack (BPX class per tcs.yaml) |
| ttc | 0.30 | A | A | catalogue S-band transceiver (reference part named in eps.yaml) |
| payload | 1.10 | D | C | custom wide-field pushbroom (payload.yaml), TriScape100 mass analogue only |
| aocs | 0.90 | C | B | catalogue units integrated as a new suite |
| prop (dry) | 0.82 | C | B | NPT30-I2-class iodine thruster (prop.yaml since 2026-12-04; 1.15 kg 1U green-monopropellant module before), modified mounting and thermal path |
| unallocated (X-01) | 1.10 | D | D | not yet itemised |

Result: equipment allowance 10.4 % over CBE at Phase A/B (10.1 % with the former module). **Consistency.** CBE values are the config values;
only the categories are new.

## X-04 Requirement baseline (seed set)

D2 writes EOSAT-1's requirement set as YAML (`tools/reqtrace` input, see TOOLS.md): about 10 mission, 50
system, 100 subsystem, 25 interface and 20 operations requirements, each with parent, rationale, verification
method (A/T/I/R, with D as NASA's separate method), verification level and phase, and a `config:` trace that
names the configuration key that shows compliance. Seed examples (values are the configuration's; the
requirement wording is D2's):

| ID | Requirement (abridged) | Threshold | Config trace | Method |
|---|---|---|---|---|
| MR-001 | Ocean-colour imagery in four bands | 443, 560, 665, 865 nm | mission.yaml `payload.bands` | T + D |
| MR-002 | Operate from a mid-morning sun-synchronous orbit | 513 km, 97.39°, LTAN ≈ 10:00 | mission.yaml `orbit`, orbit.yaml | A |
| SR-MASS-001 | Wet mass within launch allocation | ≤ 12.00 kg (X-02) | prop.yaml masses | I |
| SR-PWR-001 | Positive EOL power in nominal imaging, worst beta | margin ≥ GSFC phase value | eps.yaml, tools/power_budget.py | A, then T |
| SR-PWR-002 | Continuous imaging duty limited by operating rule | ≤ 77.9 % at worst beta | O1 number log | A + R |
| SR-LNK-001 | Downlink margin at 5° elevation, HIGH rung | ≥ 3 dB (achieved 26 dB) | ttc.yaml, link_budget_ladder.py | A + T |
| SR-DAT-001 | Dump one image per good pass | 4 MB in ≤ 262 s at 128 kbit/s | payload.yaml, ttc.yaml | A + D |
| SR-DV-001 | ΔV capability with disposal reserve | ≥ 64.1 m/s required; reserve ≥ 38 m/s from mid-mission | prop.yaml | A |
| SR-EOL-001 | Residual lifetime after disposal | < 5 yr at solar minimum (achieved 4.2 yr) | prop.yaml | A |
| SR-RED-001 | Cold-redundant OBC, transponder and power path | present | O1 Ch 2, obdh/ttc/eps.yaml | R |
| IR-EPS-001 | Unregulated bus range at every user | 24.0–33.6 V (battery OCV 0–100 %) | eps.yaml `battery` | T |
| IR-PL-001 | Imager supply | 5.0 V rail, 5.5 W imaging / 2.4 W standby | eps.yaml payload block | T |
| IR-TTC-001 | S-band frequencies | 2025.0 MHz up / 2200.0 MHz down | ttc.yaml | T |
| IR-GS-001 | Ground stations G/T | 18.5–22.0 dB/K (five stations) | planning/ground_stations.yaml | A |
| OR-001 | Quiet period after separation | 1800 s | simulation.yaml `phases.separation_timer_s` | T + D |
| OR-002 | Autonomous transponder switch after command loss | 24 h | ttc.yaml `cmd_loss_switch_timeout_s` | T |
| OR-003 | Every operations card validated on the simulator before ORR | 73 procedures | procedures/procedure_index.yaml | D |

**Reasoning.** D1 stops at a requirement method; D2 needs a baseline to trace, allocate, change and verify.
**Consistency.** Every threshold above is a configuration value or derived from one by a script already in the
repository; a test in `tools/reqtrace` will fail if a config value drifts from its requirement.

## X-05 TRL and heritage per unit

| Unit | SRR | PDR | CDR | Basis |
|---|---|---|---|---|
| Imager (custom pushbroom, cooled FPA) | 4 | 5 | 6 | new optics and detector integration; engineering-model test planned before CDR |
| Propulsion module (green monoprop, 1U; iodine ion thruster after ECR-006) | 6 | 6 | 7 | catalogue class with flight history; mounting and thermal changes (Chapter 12 challenges this row for both units, D2-DR-14) |
| AOCS suite | 7 | 8 | 8 | catalogue units, new combination |
| EPS (wings, SADA, battery) | 8 | 8 | 9 | catalogue with flight history |
| OBC, S-band, UHF beacon | 8 | 9 | 9 | catalogue with flight history |

`[ASSUMPTION]` until checked against the 2026 NASA SST-SOA chapters for each class and against the S-volumes.
**Consistency.** Matches the maturity categories of X-03 (D ↔ TRL ≤ 5, C ↔ 6–7, A/B ↔ 8–9). **Review note (2026-12-01).** Chapter 12 keeps these values as the project's own ratings and challenges the propulsion row in finding D2-DR-14 (proposed TRL 5–6 at PDR, 6 at CDR); the editor should decide whether to change the row or keep it as the taught finding.

## X-06 Cost baseline (kCAD 2025)

Bottom-up lines scaled from D1's EOSat-3U bottom-up (§16.1.6), with D1's factors for I&T (12 %), software
(8 %), PM/SE/MA (13 %) and ground (5 %): hardware 944, total with launch (615), ground (47) and operations
(190, 1.5 FTE for the 2-year active phase plus disposal) **2 108 kCAD**. Monte Carlo with D1's distributions:
P50 2 126, P80 2 261 kCAD. Lines and bases in `analysis/d2_extensions.yaml`. **All [ASSUMPTION]**: no vendor
quote was checked in this pass. **Consistency.** Independent of the configs; uses D1's currency basis (Bank of
Canada 2025 averages). **Open question Q3**: accept the scaled baseline or supply real quotes.

## X-07 Review schedule and model philosophy

Back-planned from T0 = `orbit.yaml t0_epoch` 2026-08-20: Phase B kick-off 2024-01-08, SRR 2024-03-18,
PDR 2024-07-15, CDR 2025-03-17, QR 2026-01-19, AR 2026-05-11, ORR 2026-06-22, FRR 2026-07-27, LRR 2026-08-18,
CRR 2026-09-17, ELR 2028-08-21, MCR 2028-10-16 (31.4 months from Phase B kick-off to launch). Model
philosophy (aligned with the series baseline in the integrating review of 2026-12-01; the plan had an imager qualification model): engineering models for the avionics and the imager, no separate qualification model, spacecraft protoflight; FlatSat from PDR + 3
months; the open simulator as the operations-validation facility. `[ASSUMPTION]`. **Consistency.** CRR at
T0 + 4 weeks fits O1 Table 12.2 (LEOP 1–3 days, commissioning 2–4 weeks); ELR at 2 years matches the active
phase of prop.yaml's ΔV budget; ECSS placement of reviews per ECSS-M-ST-10C §4.4.3.

## X-08 Design life — reconciliation

prop.yaml sizes ΔV for a **2-year active phase plus disposal**; eps.yaml sizes the array for **3 years**
(`design_life_years: 3.0`). D2 states the mission requirement as 2 years of routine operations followed by
disposal, and treats the third EPS year as a design-life margin (MR-003). **Consistency.** No config change.

## X-09 Risk register seed (5 × 5, D1 §15.2 scales)

| ID | Risk | L | C | Score | Source in config |
|---|---|---|---|---|---|
| R-01 | Wet mass exceeds launch allocation | 5 | 4 | 20 | X-02 |
| R-02 | ΔV reserve eroded by drag above design case | 3 | 4 | 12 | prop.yaml ("closes, but thinly") |
| R-03 | Disposal lifetime > 5 yr under low solar activity | 3 | 3 | 9 | prop.yaml NRLMSIS 7.2 yr case |
| R-04 | Imager TRL 5 at PDR delays CDR | 3 | 4 | 12 | X-05 |
| R-05 | Single-string magnetometer, gyros and propulsion | 2 | 4 | 8 | O1 Ch 2 |
| R-06 | Continuous imaging drains battery (operator error) | 2 | 3 | 6 | NUMBERS.md 2.6 |
| R-07 | Unverified on-board parameter change (Hitomi pattern) | 2 | 5 | 10 | HITOMI, OBCP/parameter tables |

## X-10 Configuration baselines and change history

Baselines: functional (SRR), allocated (PDR), design/product (CDR), as-built (AR), operational (ORR). The
configuration files record real design changes with dates and rulings that D2 turns into engineering change
requests: (a) the declared orbit moved from 450 km to the TLE-true 513 km (mission.yaml, prop.yaml); (b) the
"no deorbit capability" ruling reversed on 2026-10-30, adding the 34.3 m/s disposal burn (prop.yaml); (c) the
OBC line rebalanced from 15 W to 6 W (eps.yaml); (d) the FPA cooler restored from 10 W to 15 W after eps.yaml
drifted from payload.yaml and tcs.yaml (eps.yaml); (e) the imager re-ruled to an 8192-pixel pushbroom with
33.4 m GSD (payload.yaml); (f) on 2026-12-04 the LMP-103S monopropellant module replaced by an NPT30-I2-class
iodine gridded-ion thruster (prop.yaml, tcs.yaml; docs/compliance/EOSAT1_IODINE_BASELINE.md). D2 dates them inside the X-07 schedule as Phase B–E changes. **Consistency.** The
end state of every change is the current configuration.

## X-11 EVM status data (teaching)

BAC 1 256 kCAD (development lines of X-06), 31-month plan, status at month 15: PV 55 %, EV 48 %, AC 56 % of
BAC → CPI 0.857, SPI 0.873, EAC 1 465 kCAD. `[ASSUMPTION]`, chosen to fall between CDR and QR and to make the
schedule slip visible against T0.

---

# Extensions proposed in the chapters (merged 2026-12-01)

Chapter-level extensions (E-nn and X-nnx identifiers) proposed while drafting, merged here by chapter; the files remain in `analysis/`. Status of every item: proposed, for the editor to reconcile across volumes. Where a chapter extension differs from X-01…X-11 above, the chapter and the series baseline take precedence (for example, Chapter 12 follows the series model philosophy with no imager QM, and proposes TRL 5–6 at PDR for the propulsion module in place of X-05).

<!-- merged from analysis/EXTENSIONS_ch02.md -->

## EOSAT-1 extensions proposed in Chapter 2

Status: proposed 2026-12-01, for the editor to reconcile. No configuration value changes.

### E2-1 Phase of each X-10 change (for the volatility metric)

Chapter 2 counts requirement change events per phase. It uses the dating of Chapter 6 (EXTENSIONS_ch06.md, ECR-001 to
ECR-006) and assigns each change to the ECSS phase in which its CCB decision falls under X-07:

| X-10 | Change | Ch 6 ID, CCB date | Phase | Requirements touched (seed set) |
|---|---|---|---|---|
| (e) | Imager re-ruled: 8192-px pushbroom, 33.4 m GSD | ECR-001, 2024-05-06 | B | SR-PL-001, SSR-PL-001 modified; SR-PL-002 added |
| (a) | Orbit 450 → 513 km | ECR-002, 2024-06-24 | B | MR-002, SR-DV-001, SR-EOL-001 modified |
| (c) | OBC power line 15 → 6 W | ECR-003, 2024-09-09 | C | SSR-OBC-001 modified |
| (d) | FPA cooler line restored 10 → 15 W | DCR-004, 2025-02-24 | C | SSR-PL-003 modified |
| (b) | Disposal burn added, 34.3 m/s | ECR-005, 2025-04-28 | D | MR-004, SR-DV-001, SR-EOL-001 modified; OR-004 added |
| (f) | Iodine thruster replaces the monopropellant module | ECR-006, 2025-06-23 | D | SR-DV-001 modified (64.1 → 65.76 m/s); SSR-PROP-001/002 left unchanged (D2-DR-20) |

Consistency: same order and phases as Chapter 6; the as-flown ruling dates of (b) (2026-10-30) and (f) (2026-12-04), both after T0, are stated in Ch 1, 2 and 6
as the real configuration history.

### E2-2 Seed requirement set (extends X-04)

47 requirements (6 MR, 15 SR, 16 SSR, 6 IR, 4 OR), held in `analysis/ch02_requirements_metrics.py` (SEED). Thresholds are
configuration values or derived from them, except: SR-PL-001 GSD ≤ 40 m, SR-DAT-001 ≤ 300 s, SR-DAT-002 ≥ 1000 images,
SR-AOCS-001 0.10° (3σ), SR-PL-003 SNR ≥ 200 / 5 % (TBD), MR-005 24 h (TBC), IR-AOCS-001 4 Hz (TBC), which are D2
proposals with the basis given in Chapter 2. Deliberate defects are kept in the set for teaching (one orphan, one
requirement without a method, two forbidden terms, compound statements). TBD/TBC closure reviews per item are
assumptions. The set is the input format proposed for tool T1 `se_trace` (TOOL_MAP; `reqtrace` in TOOLS.md).

<!-- merged from analysis/EXTENSIONS_ch05.md -->

## EOSAT-1 extensions proposed in Chapter 5 (for the editor to merge into EOSAT1_EXTENSIONS.md)

Status: proposed 2026-12-01.

### X-05a Interface register and identifier scheme
- Identifier `IF-<from>-<to>-nn` (direction encoded); internal register of 30 interfaces over 22 of 28 subsystem
  pairs (D 11, E 7, M 6, T 5, R 1) and 7 external interfaces (dispenser 3, ground 4), each derived from a
  configuration key (list `REG`/`EXT` in `analysis/ch05_interfaces.py`). **Consistency:** no config value changes.
- Reconcile with the `IR-xxx` interface requirement identifiers of X-04 (Chapter 2): an `IF-` item is the
  interface; `IR-` items are requirements on it.

### X-05b Point-of-load converter efficiency for the imager rail
- η = 0.85 [ASSUMPTION], used only to bound the bus-side input current (193–270 mA). S3 owns the converter;
  replace with its datasheet value.

### X-05c ICD TBD items
- TBD-01 imager rail tolerance (closure CDR, EPS lead); TBD-02 imager inrush (closure CDR, payload lead).

<!-- merged from analysis/EXTENSIONS_ch06.md -->

## EOSAT-1 extensions proposed in Chapter 6 (dating of the X-10 changes)

Status: proposed 2026-12-01. The end state of every change is the current configuration; only the dates and IDs
are new. The as-flown history in the configuration comments dates the disposal reversal 2026-10-30 (after T0);
D2 re-dates it inside Phase C/D for the CM narrative and says so in the text.

| ID | Change | Raised | CCB | Basis in config |
|---|---|---|---|---|
| ECR-001 | Imager re-ruled: 8192 px, 5.5 µm, 84.5 mm (240 km swath at 450 km); image 800 MB → 4 MiB | 2024-04-22 | 2024-05-06 | payload.yaml ruling notes, defect #82 |
| ECR-002 | Declared orbit 450 → 513 km | 2024-06-03 | 2024-06-24 | mission.yaml, prop.yaml |
| ECR-003 | OBC line 15 → 6 W | 2024-07-15 (PDR RID) | 2024-09-09 | eps.yaml |
| DCR-004 | FPA cooler line in eps.yaml restored 10 → 15 W (documentation correction via NCR) | 2025-02-17 | 2025-02-24 | eps.yaml |
| ECR-005 | Disposal burn added (34.3 m/s) | 2025-03-17 (CDR RID) | 2025-04-28 | prop.yaml (as-flown ruling 2026-10-30) |
| ECR-006 | LMP-103S module replaced by an NPT30-I2-class iodine thruster | 2025-05-19 (export-control review) | 2025-06-23 | prop.yaml, tcs.yaml (as-flown ruling 2026-12-04) |

Reconstructed SRR state (S0): 450 km, drag make-up 42.6 m/s/2 yr (prop.yaml "was" value), no disposal,
OBC 15 W, cooler billed 10 W, imager 5000 px × 20 µrad (9.0 m GSD, 45 km swath at 450 km), image 800 MB.
Assumption: the non-drag ΔV lines (6.1 m/s) are the same at 450 km.

Review assignment used in Chapters 7–8: SRR = S0, PDR = S2, CDR = S4, QR = AR = S6 (S5 before ECR-006 was added).
Baseline tags proposed: `eosat1-SRR`, `eosat1-PDR`, `eosat1-CDR`, `eosat1-AR`, `eosat1-ORR`.

<!-- merged from analysis/EXTENSIONS_ch08.md -->

## EOSAT-1 extensions proposed in Chapter 8

Status: proposed 2026-12-01.

### X-08a Product tree and CI numbering
1000 system; 1100 structure and mechanisms, 1200 EPS, 1300 OBDH, 1400 AOCS, 1500 TT&C, 1600 TCS, 1700 propulsion,
1800 payload; 31 level-3 items (list in `analysis/ch08_disposal_trade.py`). CI identifier = node number + model
(e.g. `1230-PFM`). Chapter 11's WBS should reuse the numbers.

### X-08b Ground sample distance design-to value (under SR-PL-001)
GSD at nadir ≤ 35 m as a TPM design-to value [EXTENSION], inside SR-PL-001's 40 m (Chapter 2). Reviewer note 2026-12-01: originally proposed as a separate requirement SR-IMG-002, merged into SR-PL-001 for consistency with Chapters 2 and 13. Needed because a TPM needs a threshold; the configuration leaves the FOV/GSD as an
owner decision after the 513 km ruling (payload.yaml). Current value 33.4 m (headroom 1.6 m). Owner P1.

### X-08c TPM alarm policy
Watch levels: power threshold + 5 points; ΔV 5 % of the 64.1 m/s requirement (3.2 m/s); link threshold + 3 dB;
GSD threshold − 2 m. [ASSUMPTION]

### X-08d Drag-sail candidate for the disposal trade
Deployed area 4.0 m² (CanX-7 class), effective fraction 0.38 (SpaceCDF disposal.py calibration), module mass
0.80 kg, 0.5U volume. [ASSUMPTION] Replace with a real module datasheet if the accommodation study (D2-DR-07)
finds the volume.

<!-- merged from analysis/EXTENSIONS_ch09.md -->

## EOSAT-1 extensions used in Chapter 9 (proposed 2026-12-01; all [ASSUMPTION], teaching data)

| ID | Value | Basis / reasoning | Consistency |
|---|---|---|---|
| E9-1 | Requirement status at PDR: 205 requirements (X-04 sizes 10/50/100/25/20); 6 SR unallocated (payload, thermal); 9 without method; 11 TBD, 7 TBC | Sized so that the PDR pack shows partial passes on D1 criteria 1 and 6 | Chapter 2's reqtrace seed set (ch02_requirements_metrics.py) is smaller and carries its own TBD burn-down; the editor should align the PDR counts with Chapter 2 when the full X-04 set exists |
| E9-2 | PDR RIDs: 64 raised, 5 withdrawn, 4 rejected, 55 valid (8 major, 47 minor), 21 closed at collocation, 34 with action, 3 to the board; closure means 6 wk (minor), 14 wk (major) | Typical small-project proportions; means chosen so that 90 % close in about 4–5 months | used only in Chapter 9 |
| E9-3 | PFM campaign NCR log: 27 NCRs (5 major); open at QR 11 (3 major); open at AR 6 (2 major) | Chosen so the AR open NCRs match the six open-NCR requirements in Chapter 13's VCD sample | consistent with ch13_results.json |
| E9-4 | PDR data pack 820 pages; reading 6 min/page; 6 reviewers; 15 working days | Order of magnitude of a 6U PDR pack (SEP, specs, ICDs, budgets, DDF/DJF, plans) | — |
| E9-5 | Review event offsets (days from kick-off): prerequisite −7, coordination 22, collocation 35, close-out 37, authority 44 | Figure 9.1 only | — |

<!-- merged from analysis/EXTENSIONS_ch10.md -->

## EOSAT-1 extensions used in Chapter 10 (proposed 2026-12-01; all [ASSUMPTION])

| ID | Value | Basis / reasoning | Consistency |
|---|---|---|---|
| E10-1 | CDR scores: R-01 2×3, R-04 2×3, others as X-09. Cost impacts: R-01 92.2 kCAD (15 % of the 615 kCAD launch line, slot change); R-04 EM re-spin 60 kCAD + 3-month slip at 40.5 kCAD/month; R-04 mitigation (EM TVAC before PDR) 45 kCAD | Teaching values; launch premium not taken from any price list | burn rate from X-06/X-11 BAC 1 256 / 31 |
| E10-2 | Waterfall steps and dates for R-01 and R-04 (Table 10.3) | Dated inside X-07; R-01 allocation agreed 2025-02-03 | consistent with Chapter 9 action 1 |
| E10-3 | Drag device mass 0.30 kg (RIDM alternative A2) | No product named; order of magnitude only | Chapter 8 (ch08_disposal_trade.py) sizes a sail differently (A_eff 1.59 m²); the two sizings answer different questions (equal-lifetime vs fastest decay) and should be cross-referenced by the editor |

<!-- merged from analysis/EXTENSIONS_ch11.md -->

## EOSAT-1 extensions used in Chapter 11 (proposed 2026-12-01; all [ASSUMPTION])

| ID | Value | Basis / reasoning | Consistency |
|---|---|---|---|
| E11-1 | Phase B–D activity network (Table 11.2: activities A–S with durations and logic) | Durations chosen so the CPM early dates reproduce X-07 SRR/PDR/CDR/QR/AR exactly; PFM-only model philosophy per series baseline | script asserts nothing about X-07 but prints the comparison (all equal) |
| E11-2 | Required delivery to the launch provider 2026-07-06 (T0 − 45 d), week 130.0 | Rideshare integration lead time, order of magnitude; V2 owns the real value | gives 8.0 weeks schedule margin after AR |

<!-- merged from analysis/EXTENSIONS_ch12.md -->

## EOSAT-1 extensions used in Chapter 12 (2026-12-01)

No new values. Chapter 12 proposes a **correction** to X-05 (see Appendix G, D2-DR-14): propulsion module TRL 5–6 at PDR and 6 at CDR (not 6 and 7) until supplier qualification data covering ≥ 0.82 kN s total impulse are assessed. It also follows the series baseline (PFM + EMs, no separate QM) where X-07 mentions an imager QM.

<!-- merged from analysis/EXTENSIONS_ch13.md -->

## EOSAT-1 extensions proposed in Chapter 13 (for the editor to merge into EOSAT1_EXTENSIONS.md)

### X-04 addendum: further requirement IDs used in the Chapter 13 VCD

The VCD sample also uses Chapter 2's SR-AOCS-001 (pointing 0.10° 3σ) and SR-PL-001 (GSD ≤ 40 m; 33.4 m achieved), MR-003 and SR-THM-001 with Chapter 2's wording. The following are new.

Each threshold is a configuration value or a series-baseline value; only the IDs and wording are D2's.

| ID | Requirement (abridged) | Threshold / basis | Method |
|---|---|---|---|
| SR-LCH-001 | Survive the launch environment | protoflight random 8.19 grms (series baseline) | T |
| SR-RAD-001 | TID with shielding | 2.5 mm Al-equivalent (series baseline, D3) | A |
| SR-WDG-001 | OBC watchdog period | 30 s (obdh.yaml; manual says 10 s) | I, T |
| SR-CLK-001 | OBC clock drift | 12 ppm (obdh.yaml; manual says < 1 ms/day) | A, T |
| SR-FDIR-001 | Protection rules armed per phase | 17 rules (fdir.yaml) | T, D |
| SR-ITU-001 | S-band PFD within ITU RR Article 21 | L1/S8 finding | A |
| SR-CDS-001 | No RF transmission for 45 min after deployment | CDS Rev 14.1; V2/V1 finding | I, T |
| SR-DRAG-001 | Drag area used in lifetime and drag analyses consistent with geometry | 0.0827 m² ram face vs 0.07 m² configured; S5 finding | A |
| SR-PROP-001 | Propulsion arm interlocks | prop.yaml interlocks (min_phase 6, att_err ≤ 2°, SoC ≥ 45 %, catbed ≥ 180 °C) | T, D |

### X-07 addendum: verification closure stage per requirement

Planned closure stage (CDR, QR, AR, ORR, in orbit at CRR) per VCD line as listed in `ch13_verification.py` `VCD`. [ASSUMPTION]

<!-- merged from analysis/EXTENSIONS_ch14.md -->

## EOSAT-1 extensions proposed in Chapter 14

| Item | Value | Basis | Status |
|---|---|---|---|
| Decommissioning (last emission) date | ELR + 35 days = 2028-09-25 (ELR + 28 days = 2028-09-18 with the former module) | about 459 iodine arcs over 30.1 days (NOM-014) and passivation (EOL-001/002) within five weeks | [ASSUMPTION] |
| Timing of active-phase ΔV use | calibration month 1, SMA/LTAN biasing month 2, drag make-up and eccentricity control linear over 24 months, six CAM events evenly spread | used only for Figure 14.2 and the month-12 value; end values do not depend on it | [ASSUMPTION] |
| End-of-life review split (finding option) | ELR by early March 2028 (decide and notify ISED) + disposal readiness review August 2028 | NASA DR/DRR pattern (NPR 7123.1D); D2 recommendation, pending the editor | proposal |
| Reserve trigger (finding option) | stop drag make-up when dv_remaining − remaining planned use < 38 m/s | prop.yaml reserve policy made quantitative | proposal |

<!-- merged from analysis/EXTENSIONS_ch15.md -->

## EOSAT-1 extensions proposed in Chapter 15 (university re-plan; does not change the professional baseline)

| Item | Value | Basis | Status |
|---|---|---|---|
| University team model | 12 members average, 8 h/week, 40 weeks/year | typical part-time student team | [ASSUMPTION] |
| Membership duration | 24 months on staggered starts | typical student involvement | [ASSUMPTION], not sourced in this pass |
| SE share of labour | 10–15 % | editorial planning range; brackets X-06's 13 % PM/SE/MA factor (D1) | [ASSUMPTION, to be sourced] |
| Tailored document set | 12 documents (Table 15.2) | ch15_tailoring.py | proposal |
| Tailored reviews | B1 SRR/PDR, B2 CDR, B3 AR/ORR, B4 FRR; polls P1 launch, P2 commissioning, P3 end of life | ch15_tailoring.py | proposal |
