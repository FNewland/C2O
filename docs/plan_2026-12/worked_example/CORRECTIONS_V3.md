# EOSAT-1 worked example: corrections in package version 3

**Package:** `tools/missions/eosat1/`, version 3, built 2026-12-05 (UTC) by `tools/missions/_build/`
(31 steps, 80 runs, 495 files; `c2o_core.mission.load` clean). **Answers:** `INDEPENDENT_CHECK.md`
(version 2, verdict "yes, with listed corrections"). Each finding below gives what was done and the
evidence as old value and new value. Unless noted, "old" is version 2 and "new" is version 3.

The spacecraft was not changed to make checks pass. Seven checks that passed in version 2 now fail, and
two lines of the LSP fit and one of the CDS fit fail that passed (B-1 to B-6). The step's own notes
say where a file is ahead of a book that is not yet revised.

## Commits

| Commit | What |
|---|---|
| `9610bb3` | Tools: case loaders ignore `context` and `seeded_from` (c2o_core and eight tools, one test each) |
| `a733f17` | c2o_core.mission: step `notes`; approval `actions` checked |
| `44c8866`, `20e7851` | c2o_web: notes and actions on the pages; nine display defects |
| (this commit) | builder, package version 3, documents |

## A. Wrong number or statement taught

| Finding | What was done | Evidence: old → new |
|---|---|---|
| A-1 mfg | The thread's parts, BOM, as-built and hand-over files carry the iodine unit; no revised V1/D2 source exists, so the values come from the iodine note §1, §3.3 (the step notes say so) | propulsion 1.150 → 0.820 kg; unallocated 0.770 → 1.100 kg; "0.400 kg of propellant added at the launch site" → "0.378 kg of solid iodine loaded by the maker, booked outside the dry BOM"; SR-MASS-001 dry limit 11.60 → 11.622 kg (12.030 kg weighed, still fails); module weighed 1.163 → 0.829 kg (teaching data scaled) |
| A-1 requirements | Built on the revised D2 seed set; SSR-PROP-001/002, which D2 keeps in the former wording on purpose (D2-DR-20), restated for the iodine unit | SR-DV-001 64.1 → 65.76 m/s (revised source); SSR-PROP-001 "0.400 kg of propellant" → "0.378 kg of solid iodine"; SSR-PROP-002 "196 s at end-of-life tank pressure" → "1165 s at the N1 point" |
| A-1 VCD | Built on the revised D2 VCD sample | SR-DV-001 "66.9 vs 64.1 m/s" → "354.3 vs 65.76 m/s" |
| A-1 inhibits | Thread's own trees from V2 Ch. 7 as revised (H-03, H-03a) and the configuration (V2 Ch. 10 still counts valves): `iodine_heating` {prop line, heater command}, `thruster_firing` {prop line, PPU enable, arm} | latch/FCV paths "pass 6 vs 3" → firing 3 vs 3 pass, heating 2 inhibits (fault tolerance 1, critical) |
| A-1 CDS fit note | Note rewritten | "12.40 kg is 0.40 kg over" → mass 12.41 kg weighed, −0.41 kg, and the 113 mm unit |
| A-1 fe_bridge (was A-14) | Thread's `fe_s1_extensions.yaml` and frame case carry the iodine unit and 1.10 kg unallocated | model mass 12.400 → 12.378 kg; first mode 123.5 → 123.6 Hz; A-14 closed |
| A-1 casualty (was A-49) | Propellant tank removed from the SpaceCDF component list; iodine unit (0.82 kg) added | A-49 closed |
| A-1 radenv sector file | 1.55 kg "propulsion + propellant" → 1.20 kg iodine unit (file not run, as before) | |
| A-2 | APR-0014, A-06 (which absorbs A-25) and the sclink view sentence name the network; platform note P-12 for the tool's own label | "best station carries 240 MB/day" → "five-station network 240 MB/day; best single station, Svalbard, 69 MB/day"; c2o_web `viz.sl.volume` "Downlink volume, best station" → "Downlink volume, five-station network" |
| A-3 | A-46 reworded to AR-03; the NCR tally is stated as D2 9B teaching data in the approval and the step notes; RFD-001 set open in the thread's `items_ar.yaml`, agreeing with A-07 | A-46 "the mass budget" → "the two major NCRs of AR-03, AR-04, AR-05"; RFD-001 closed → open (outcome still NO GO on AR-03) |
| A-4 | Rationale rewritten as the check proposes; A-09 removed (a statement) | "9.2 to 11.2 years" → "9.8 to 11.2 years from 513 km; 2.4 to 5.3 at constant high activity" |
| A-5 | A-26 deleted; unit note kept as platform note P-06; the image-size row removed from the simulator comparison | row "4.194 vs 4.0 MB, agrees (5 %)" → no row |
| A-6 | APR-0013 gives 65.76 m/s, iodine with losses and the 1272-cycle test | "309 g remain" → "about 200 g needed with start-up and cool-down losses and the 19 g residual, about 178 g remain"; A-23 1270 → 1272 cycles |
| A-7 | APR-0011 credits the configured bounding density | "with the orbenv densities" → "2.0e-12 kg/m3 configured; 6.2e-7 N m with the orbenv F10.7 = 200 density" |

## B. Passes that misled

| Finding | What was done | Evidence: old → new |
|---|---|---|
| B-1 disposal | dvbud disposal check on `cycle_weak` (S5-DR-12); compliance lifetime case adds the dated cycle-25/26 forecast (SpaceCDF model, from 2028.63); VCD SR-EOL-001 set from the dvbud check; action A-51 (Mission analysis with Propulsion: 385 km perigee, larger reserve, p50 and p90) | dvbud 4.17 yr pass → 5.19 yr FAIL; compliance ISED-D10 and FCC-25.283e 4.17 yr "worst case" pass → 5.19 yr FAIL (ESA p50 1.63 yr unchanged, IADC rule passes); SR-EOL-001 closed → open-ncr |
| B-2 fpga-seu | `central` is the seeded radenv rate with trapped protons; action A-52 | 1.25e-9 /bit/day, U 4.34e-6 pass → 4.97e-9, U 1.74e-5 FAIL |
| B-3 optpay | GSD check seeded from REQ-MIS-001 (10 m); frames per day from the routine plan (`standard_plans.yaml`, two acquisitions); action A-53 | no GSD check → 33.39 m against 10 m FAIL; 1 frame, 46.8 MB/day → 2 frames, 93.6 MB/day |
| B-4 launch_if | LSP fit on the configured timer and switch placement; CDS fit envelope carries the 113 mm unit; every fit uses the weighed 12.03 kg plus iodine | LI-03 45.00 min pass → 31.67 min FAIL; LI-04 3 pass → 1 FAIL; envelope 100 mm pass → 113 mm against 100 mm FAIL; LI-01 12.38 kg, −0.38 kg → 12.41 kg, −0.41 kg |
| B-5 simulator comparison | One tolerance (1 %); rows grouped as computed, read from the configuration (not counted) and teaching data (not counted) | "15 of 21 agree" (per-row tolerances 0.5 to 5 %) → "1 of 9 computed values agree; 10 read from the configuration" |
| B-6 mmod | Wall of the struct model (1.0 mm) and the 3-year design life; action A-54 | 1.5 mm, 2 yr, 0.938 pass → 1.0 mm, 3 yr, 0.758 FAIL (1.5 mm at 3 yr: 0.908) |
| B-6 battery | Action A-55 for the −5.0 K cold margin; A-34 corrected to name A-55, A-16, A-17, A-15 | no action → A-55 |
| B-6 struct | Not changed: the case does carry `first_mode_min` (S1 E-07, 100 Hz) and its check passes; the rationale now says the 122.5 Hz mode is the wings' 127.97 Hz input pulled down by coupling | |
| B-6 orbenv 25 yr | The rationale says the 25-year line is the ISO rule and the thread's requirement is 5 years | |
| B-6 REQ-SYS-006 | Action A-56 (16.0 kg against the 12.00 kg checks) | no action → A-56 |
| C-6 duration | One baseline: the 3-year design life for every exposure case; the drag make-up line keeps the 2-year routine phase (MR-003), stated in the dvbud notes | AO 2 → 3 yr: Kapton 23.2 µm pass → 34.9 µm against 25 µm FAIL (A-10); mmod 2 → 3 yr |

## C. Record

| Finding | What was done | Evidence |
|---|---|---|
| C-1 | `se-margins` load seeded from its real source (iodine note §11.1 [SIM]); the dvbud case's own `seeded_from` row carries `approved: 6.45e-13 …`; the struct, fe_bridge, compliance and mmod seeds that wrote a value into an unrelated key were replaced by outside rows | "powerbal year_table[0].gen_W = 45.714 into items[0].value" → "EOSAT1_IODINE_BASELINE 11.1 = 39.2 W" |
| C-2 files | The BOM imports the thread's harness (`eosat1_harness_wirelist.yaml`, written from the harness-pfm wiring list: 74 wires, 22 connectors, 146 crimps) and a YAML parts file from the switch board's KiCad CSV; the collision case's `eosat1_lifetime.yaml` is in the package; the builder lists names a case uses outside its step | not corrected: `eosat1_msis_track.csv` (orbenv) and `eosat1_gcr_let_obc.csv` (radenv), because package cases must be YAML (contract rule 3) and the tools host supplies both with the tool; `reliability_rates.yaml` and the launch environment remain declared inputs of their tools. Rule 3 is checked by the builder at freeze, not by `c2o_core.mission`, because declared inputs would fail a loader check |
| C-2 CLI | Every tool's loader ignores `context` and `seeded_from` (commit `9610bb3`) | `c2o-powerbal run` on a downloaded case: "unknown keys" → runs; checked on the 74 stored cases of version 2 |
| C-3 times | Approvals are stamped at freeze; the builder refuses a decision time earlier than its newest run and keeps an old time only when it is later | APR-0001 01:49:51Z before runs from 02:27Z → every approval after its runs (checked for 31 of 31) |
| C-3 blob | Not applicable: the stored provenance now cites the current `prop.yaml` | |
| C-4 | Nine requirements added to the thread's set from the VCD evidence and series findings | 47 → 56 requirements; 9 → 0 VCD lines without a requirement |
| C-5 signatures | Team lead or Systems engineer on every baseline entry (the builder refuses otherwise) | 19 approvals without, 5 with one signature → 0 |
| C-5 schema | `actions` in WORKFLOW §3.4 and WORKED_EXAMPLE rule 5; checked by `c2o_core.mission` (owner, due gate, bilingual text, unique id) | |
| C-5 actions | Due gate and EN/FR text on every action; owners who did not sign marked `assigned`; merges A-07←A-39, A-13←A-42, A-06←A-25, A-01←A-08, A-44; removed A-09, A-40 (statements), A-14, A-49 (closed by corrections), A-26 (now P-06); ten tool-chain observations moved to platform notes P-01 to P-10 (A-04, A-05, A-18, A-20, A-22, A-38, A-43, A-47, A-50; A-44 merged), plus P-11 (dvbud label), P-12 (sclink label) | 50 actions → 37 (A-01, 02, 03, 06, 07, 10, 11, 12, 13, 15, 16, 17, 19, 21, 23, 24, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 41, 45, 46, 48, 51, 52, 53, 54, 55, 56) |
| C-5 Instructor | role `instructor` | APR-0028, APR-0030 |
| C-7 | Natural-decay case: model names carry `_from_2026`, no disposal block; dvbud notes give both epochs | the "residual lifetime after disposal" at the 2026 epoch is gone |

## D. Cosmetic

| Finding | What was done |
|---|---|
| Builder paths | `thread.py` rewrites the run folder, scratch folder and repository paths in every stored text file; 83 files → 0 |
| Dates | `built: 2026-12-05`; the review pack's baseline and date follow it |
| Fit rounding | c2o_web gives launch_if and mfg masses to the gram (12.408 kg, 12.025 kg) |
| mmod, adcsbud tiles | not changed: tiles come from the tools' checks; mmod's now has a value (P_NP 0.758) |
| se_trace mass note | the revised template's note gives 1.10 kg; the NUMBERS inputs hash still changes on every run (a property of se_trace, not corrected) |
| "PDR" snapshot at AR | the power budget's snapshots are CDR and AR; at CDR the 14 % margin passes GSFC and fails ESA (at PDR it would also miss GSFC; the rationale says so) |
| Step notes | shown on the mission and example pages |

## Display defects of c2o_web (screenshots before and after viewed)

fe_bridge model-mass label once per run of rows; launch_if CoG labels stacked with a leader; pcb power
tree narrows its boxes and scrolls with a hint and an edge shadow instead of being cut; fsw_sil check
details read as words; mfg mass ticks and values with enough digits (12.005 … 12.03); radenv "Rating
needed 13,642 rad" inside the plot; thermnet layout stacked below 680 px (compare at half width);
`/missions` names each tool once and the thread job's steps by name (SpaceCDF concept study, Simulator
configuration); breadcrumbs wrap as whole items at 375 px.

## Not corrected, with the reason

- Two CSV data files outside the package (C-2 above).
- CG rows of the launch_if fits still use V2's S1 E-10 positions of the former module; no revised
  source gives the iodine unit's CG (stated in the step notes).
- A-12 (thruster local frequency and position, S1 E-10) and A-33 (cost basis) stay open: no revised
  S1 or D2 X-06 source.
- The SpaceCDF study was not rerun: the build used the cached study export. A commit by another agent
  after the build (`93b2a97`, SpaceCDF export on the iodine schema) may close A-02 on the next rebuild.
- `tests/test_launch_if_book.py::test_h1_mass_margins` fails before and after the loader change: the V2
  book's `baseline_results.json` now reads 12.378 kg while the V2 example still pins 12.40 kg (V2
  revision in progress by another agent).
