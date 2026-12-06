# EOSAT-1 worked example: independent check

**Checked:** `tools/missions/eosat1/` package version 2 at commit 414b6c4 (frozen 2026-12-04 22:06 −05:00), on
branch `oer-book-design`, 5 December 2026 03:00 to 04:00 UTC. The checker did not build the package and changed
nothing except this file. Working files of the check were kept in `/tmp/chk` and are not in the repository.

## 1. Verdict

**Fit to publish as the reference example: yes, with the listed corrections. Version 2 should not go to
students as it stands.**

What holds:

- The package loads clean, every one of the 494 manifest hashes matches, all 31 approval `content_sha` values
  match, and every `seeded_from` entry that names a step points at an earlier step and at a value that the
  upstream run produced (one record is wrong, finding C-1).
- All 74 tool runs of 27 steps that were rerun through the tools' command lines reproduce the stored results
  to the last printed digit (section 4).
- Eleven headline results recomputed by hand agree with the stored values (section 5).
- The eleven open findings the package claims are real results of the stored runs (section 7).

What must change before publication (section 2, severity A and B): several stored steps still describe the
former monopropellant spacecraft; five results pass for a reason a student should not copy; several approval
rationales and actions state something the runs do not support. All are corrections to case selection,
approvals text and a rebuild; none needs a tool change to fix the numbers.

Not rerun: `spacecdf-study` and `sim-configuration` (recorded by the thread job, no tool CLI), `fe-bridge-frame`
(Gmsh and CalculiX, kept off the shared machine) and `fsw-sil-tests` (starts the simulator). Their stored
files were read and hash-checked only.

## 2. Findings, ranked

Severity: **A** a wrong number or statement is taught; **B** a pass that misleads; **C** inconsistency or a
flaw in the record; **D** cosmetic. Paths are relative to `tools/missions/eosat1/` unless they start with
`books/`, `sim/`, `docs/` or `tools/`.

### A. Wrong number or statement taught

**A-1. Four steps still carry the former monopropellant spacecraft.**
Evidence:

- `runs/mfg/1796438220-197fc5ab4d54/out/bom_result.md:15-16,53`: propulsion subsystem 1.150 kg, unallocated
  0.770 kg, and the check sentence "dry BOM only, the 0.400 kg of propellant is added at the launch site".
  The iodine baseline has a 0.82 kg dry module, 1.10 kg unallocated and 0.378 kg of solid iodine
  (`docs/compliance/EOSAT1_IODINE_BASELINE.md` §1, §3.3). `se-mass-budget` and `struct-loads` in the same thread
  use 0.82 and 1.10.
- `cases/mfg/eosat1_handover_pfm.yaml:30-31` and `runs/mfg/1796438222-5a6d123d402d/out/handover_result.md:61`:
  "measured 12.030 kg vs max 11.600 kg", where 11.60 = 12.00 − 0.400. With iodine the dry limit is 11.622 kg.
  The VCD line SR-MASS-001 and approval APR-0026 repeat 11.60 kg.
- `cases/se_trace/eosat1_requirements.yaml:223,441,453`: "delta-V capability of at least 64.1 m/s at the mean
  specific impulse", "loaded with no less than 0.400 kg of propellant", "no less than 196 s at end-of-life tank
  pressure". `cases/se_trace/eosat1_vcd_ar.yaml:86` (and `cases/review_pack/vcd_ar.yaml:88`) close SR-DV-001 on
  "rocket equation, capability 66.9 vs 64.1 m/s". The thread's own dvbud run gives 354.3 against 64.28 m/s.
- `cases/launch_if/eosat1_inhibits.yaml:5,85-124`: the propulsion inhibit trees are built on latch valves, a
  flow-control valve and their seats (`prop_activation` 6, `prop_with_seats` 2, `prop_single_command` 5). The
  iodine unit has none of these (`EOSAT1_IODINE_BASELINE.md` §9.1 retires 0x0B06 to 0x0B08). The stored run
  reports "pass 6 vs 3" for hardware that no longer exists.
- `cases/launch_if/eosat1_fit_cds_6u.yaml:3`: note "12.40 kg is 0.40 kg over the CDS 6U limit"; the run gives
  12.38 kg and −0.378 kg.
- `cases/fe_bridge/eosat1_frame_fe.yaml:133,315` (1.15 kg module, 12.40 kg model mass) and
  `cases/compliance/eosat1_casualty.yaml:22` (aluminium propellant tank fragment) are the same kind of residue;
  these two are declared in actions A-14 and A-49. `cases/radenv/eosat1_sector_obc.yaml:20` carries a 1.55 kg
  "propulsion + propellant" block (former wet module) and has no run.

Cause: the package was frozen at 22:06; `books/D2` was revised to the iodine baseline at 22:10 (commit ac60da8,
"D2: revised … se_trace and review_pack on live keys"), followed by S3, S4, D4, V2 and S1 commits to 22:21.
`tools/se_trace/examples/eosat1/requirements/eosat1_seed_set.yaml:195` now reads 65.76 m/s and
`tools/se_trace/examples/eosat1/vcd/eosat1_vcd_ar_sample.yaml:28-29` reads "354.3 vs 65.76 m/s". V1 and V2 are
only partly revised (`books/V2-launch-interfaces-procurement/CHANGES.md`, "partial revision";
`books/V1-assembly-integration-test/CHANGES.md` has no iodine entry), so the mfg and inhibit cases may have no
revised source yet.
Correction: rebuild the se_trace, review_pack, mfg and launch_if steps from the current tool examples; where no
revised example exists (mfg parts and BOM, inhibit trees), edit the thread's own case to the iodine values
(module 0.82 kg, unallocated 1.10 kg, iodine 0.378 kg loaded by the maker, dry limit 11.622 kg, inhibit tree on
the `prop` line switch, PPU enable and arm command) and say in the approval that the case is ahead of V1/V2.
Action A-33 covers only the cost basis in `eosat1_parts.yaml`; widen it.

**A-2. "The best station carries 240 MB per day" is false.**
`runs/sclink/1796438207-fdfcd6562d86/out/volume_result.md:5-9` gives per-station volumes of 38.8, 58.7, 68.9,
48.8 and 36.3 MB/day. The 240 MB/day figure is `volume_bits_per_day_best_station`, which
`tools/sclink/src/c2o_sclink/contacts.py:170` computes as the best visible station at each time step, that is
the five-station network with overlaps removed. The best single station (Svalbard) carries 68.9 MB/day.
Wrong in three places: approval APR-0014 rationale, action A-25 ("0.24 GB per day at the best station") and
the stored view sentence "Data the best single station can bring down in a day" beside a bar chart whose
tallest bar is 68.87 (`web_result.json` of the same run).
Correction: say "the five-station network carries 240 MB/day; the best single station, Svalbard, 69 MB/day".
The tool label and `viz.sl` sentence need the same wording (owner of `tools/sclink` and `c2o_web`).

**A-3. Action A-46 names the wrong cause of the NO GO, and the pack contradicts two other steps.**
`runs/review_pack/1796438247-4bf8558e8649/out/pack.md:34-41`: the failed must-pass criterion is AR-03, "2 major
NCR open (tally at the AR)". The mass budget is AR-06, priority "should". A-46 says "Close the failing must-pass
criterion (the mass budget, A-07)". The two open NCRs come from `cases/review_pack/items_ar.yaml:10` (D2
Worked Example 9B teaching counts), while the thread's own records show none open
(`runs/mfg/…/handover_result.md:13` "2 NCRs (0 open)"; `runs/ait_kit/…/NUMBERS.md` "NCRs open / closed / major
= 0 / 1 / 1"). The same file holds RFD-001, "Wet mass above 12.00 kg; mission-specific allocation agreed",
status closed, while actions A-07 and A-39 ask for that allocation to be requested.
Correction: reword A-46 to AR-03; either feed the pack the thread's NCR logs or state in the approval that the
NCR tally is D2 teaching data; make RFD-001 and A-07 agree (open in both, or closed in both).

**A-4. Action A-09 and the orbenv rationale misstate the natural decay.**
A-09: "Natural decay exceeds the 5-year objective in every case". Stored results that are under five years:
`runs/orbenv/1796437658-d2bc5221d622/out/NUMBERS.md` F10.7 = 200 from 513 km 2.35 yr, F10.7 = 140 from 505.8 km
4.70 yr; `runs/dvbud/1796437903-64d723cac2cf/out/NUMBERS.md` exp_mean 4.95 yr; compliance natural p50 4.83 yr,
on which `report_result.md` marks ESA-5.3.3.3h (avoidance capability when natural decay exceeds 5 years) "not
applicable". The rationale's "9.2 to 11.2 years on the three forecast cycles" takes the low end from the
505.8 km start (9.17) and the high end from 513 km (11.15); from 513 km the range is 9.8 to 11.2 years.
Correction: "Natural decay from 513 km takes 9.8 to 11.2 years on the three forecast cycles and 27.8 years at a
sustained F10.7 = 70; constant high activity gives 2.4 to 5.3 years. The 5-year objective is not met on the
forecast, so the disposal manoeuvre is required." A-09 is a statement, not an action; move it into the
rationale.

**A-5. Action A-26 and one "agreeing" row of the simulator comparison are a unit conversion.**
`cases/optpay/eosat1_instrument.yaml:66-68` sets `image_size: "4 MiB"` from `payload.yaml image_size_mb: 4.0`.
The "4.19 MB computed" of A-26 is 4 MiB written in decimal megabytes (`budget_result.md:448`,
`image_MB: 4.194304`). Nothing was computed, and nothing needs aligning. The `sim-configuration` step then
counts 4.194 against 4.0 as agreeing, with a tolerance of 5 % given to that row alone (B-5).
Correction: delete A-26 or replace it with "state the unit of `image_size_mb` (MiB) in payload.yaml"; drop the
row from the comparison.

**A-6. The dvbud approval understates the iodine use and differs from the baseline budget without saying so.**
APR-0013: "Required delta-v with margins is 64.3 m/s … 309 g of iodine remain against the 19 g floor". The
baseline, S5 and revised D2 give 65.76 m/s (`EOSAT1_IODINE_BASELINE.md` §4; `books/S5…/NUMBERS.md` H5a, I13).
The 309 g is the rocket equation alone (69.4 g used; my recomputation 69.44 g). The baseline adds 848 × 12 mg
of start-up loss and, from the simulator, 213 mg per arc in total, so the mission needs about 200 g and about
178 g remain (§11.2; S5 NUMBERS I14, I15). The step still passes on either figure. The difference in the total
is recorded only in the `sim-configuration` table. The stored result also labels an electric thruster's
capability "blow-down quadrature" (`budget_result.md:33`, NUMBERS rows "dv capability (blowdown)").
Action A-23 quotes a "1270-cycle" life test; the note's §12 corrects this to 1272.
Correction: add the 65.76 m/s reading and the iodine use with start-up and cool-down losses to the rationale
(or carry them as lines in the case), and change 1270 to 1272.

**A-7. The adcsbud rationale credits the wrong density.**
APR-0011: "Worst-case disturbance torque is 6.48e-7 N m (RSS) with the orbenv densities". The RSS uses an
aerodynamic torque of 2.29e-7 N m (`disturbances_result.md`), which is the configured bound
`aocs.disturbances.rho_kgm3` = 2.0e-12 kg/m³ (2.29e-7 / 1.1453e5). The orbenv densities fill a side table
(8.7e-9, 5.4e-8, 1.28e-7 N m). With the orbenv F10.7 = 200 density the RSS is 6.20e-7 N m. The seed passed to
gnc_lab (6.48e-7) is therefore the configuration's value.
Correction: "RSS 6.48e-7 N m with the configured bounding density 2.0e-12 kg/m³; with the orbenv track-mean
density at F10.7 = 200 it is 6.2e-7 N m."

### B. Passes that mislead

**B-1. The disposal is shown as compliant; the revised books and the thread's own run say it is at or over the
limit.**
- `cases/dvbud/eosat1_disposal.yaml` `checks.model: exp_min` selects the configuration's CIRA-72 × 0.35 case,
  4.17 yr. The same run gives 6.58 yr (NRLMSIS, F10.7 = 70), 5.19 yr (weak cycle) and 4.93 yr (nominal cycle),
  and its stored view draws "Propulsive, perigee 390 km (460 burns): 6.58 yr, fail" (`web_result.json`, panel
  `dv-options`).
- `runs/compliance/1796438394-1541fdea301a/out/report_result.md`: ISED-D10, IADC and FCC rows quote 4.17 yr as
  "worst case (solar minimum)"; ESA quotes the full-cycle p50 of 1.63 yr.
- `books/S5…/chapters/15_end_of_life_disposal.md:285` and finding S5-DR-12 (appendix F line 57): "4.94 to 5.20
  years, at or over the limit", recommended option 385 km. `books/L2…/chapters/96_appendix_f_findings_register.md:36`
  (L2-DR-02): dated ensemble p50 4.60 yr, p90 5.41 yr, 74.4 % within five years.
- Approvals APR-0013 and APR-0031 mention neither, and none of the 50 actions covers it. APR-0031 says "No line
  … fails".
- orbenv gives 27.8 yr and dvbud 29.2 yr for natural decay at F10.7 = 70, compliance 14.15 yr for "solar
  minimum": a factor of two between steps under one name.
Correction: add an action owned by the Propulsion and Mission analysis seats (lower the perigee to 385 km and
raise the reserve, per S5-DR-12), state both statistics in the rationale as L2-DR-02 asks, and stop calling
4.17 yr the worst case.

**B-2. The scrub-period check passes on a rate other than the seeded one.**
`cases/fpga_flow/eosat1_seu.yaml` has `central: D1_high` (1.25e-9 per bit per day). The radenv seed
(3.2549e-9) is only one row of the rate table. APR-0020 says "With the radenv per-bit upset rate … a 60 s scrub
period keeps the unavailability below 1e-5". With the seeded rate, U = N_c f_e λ T/2 = 1.13e-5, above the limit.
Rerun with `central: ch7_sdram`: "FAIL simplex unavailability within the limit: 1.13e-05 / 1e-05" (exit 1).
The seed also leaves out the trapped-proton term (1.71e-9 per bit per day in the same radenv run); the sum is
4.97e-9 and U = 1.72e-5.
Correction: set `central: ch7_sdram` (or the sum), let the check fail, and carry an action (scrub at 30 s, or
relax the target with a reason).

**B-3. The payload step passes while REQ-MIS-001 is missed by a factor of 3.3.**
`runs/spacecdf/…/out/rtm.csv`: REQ-MIS-001 "Ground sample distance <= 10 m at nadir, SNR >= 100 at 443 nm".
`runs/optpay/1796438208-36982d5395c0/out/NUMBERS.md`: GSD at nadir 33.39 m; SNR at full resolution 103.8. The
case is titled "(all four budgets, passing checks only)" and has no GSD check; the step's seed line calls
REQ-MIS-001 "the requirement the checks answer". APR-0015 says "The four payload budgets pass" and raises
nothing on GSD. The thread treats the other template figure, 2 GB per day, as a finding (A-06, A-25).
The "46.8 MB per day stored" that A-06 and A-25 use to say the requirement should change comes from
`frames_per_day: 1` in the case (a tool-example default); six frames a day (281 MB) would exceed the 258 MB/day
downlink.
Correction: add the GSD comparison to the rationale and an action to restate REQ-MIS-001 (same owner and form
as A-06); state the one-frame-per-day assumption wherever 47 MB/day is quoted.

**B-4. Launch-interface lines that pass on something other than the configured spacecraft.**
- `runs/launch_if/1796438245-f039886017f4/out/fit_result.md:7-8`: LI-03 "first RF 45.00 min, pass" and LI-04
  "3 independent RF inhibits, pass" use `design: X8` and `path: rf_corrected` (`cases/launch_if/eosat1_fit_lsp.yaml:21,24`).
  The same step's own runs give 31.67 min and 1 inhibit for the configured design. The table carries no note.
- `runs/launch_if/1796438245-d54dd2d12809/out/fit_result.md:6-8`: the envelope lines pass on the bus size
  (100.0 mm against 100.0 mm) while the thruster is 113 mm long on that axis. Actions A-13 and A-42 record
  this; the verdict in the table is still "pass".
- LI-01 uses 12.0 + 0.378 = 12.378 kg from `prop.yaml`. The seed and APR-0027 say the weighed 12.03 kg is
  used. Only `eosat1_massprops.yaml` uses it. With the weighed mass the launch mass is 12.408 kg and the
  shortfall 0.408 kg (−3.4 %).
Correction: run the LSP fit on the configured design and let both lines fail, or title the case "with
corrections X8 and three inhibits"; put the weighed mass in the fit; mark the envelope line open.

**B-5. "15 of 21 values agree with the simulator configuration" depends on per-row tolerances and on values read
from that configuration.**
`tools/missions/_build/steps_launch_ops_review.py:83-113` gives each row its own tolerance: 5 % for image size
(difference 4.85 %), 2 % for generation and for the ratio (1.33 % and 1.30 %), 0.5 % for the weighed mass
(0.25 %). With the package's own `compare.rel_tol` of 1 % three rows fall out and the count is 12 of 21.
Ten of the fifteen are values the tool read from the configuration it is compared with: six AOCS mode values
(`cases/gnc_lab/eosat1_control.yaml:12`, `modes_from_eosat1: true`), wheel capacity, battery capacity, line
power and line trip (seeded from `simulation.yaml` in the first place). The weighed mass is teaching data from
the former build. The comparisons that test something are the six disagreeing rows and delta-v capability,
generation and ratio.
Correction: state one tolerance, separate "read from the configuration" from "computed and compared", and
report the count for the second group only.

**B-6. Smaller cases of the same kind.**
- `mmod-environment`: the 0.90 target is checked at a 1.5 mm wall (`cases/mmod/eosat1_risk.yaml:48-51`); the
  struct stick model uses a 1.0 mm box wall (`cases/struct/eosat1_modal_x.yaml:17`), for which the same run
  gives 0.831. The case also carries `pnp_target: 0.99` (3.11 mm). Exposure is 2 years against a 3-year
  requirement (REQ-MIS-003); at 3 years the 1.5 mm value is 0.908.
- `thermnet-cases`: "battery within limits with 10 K uncertainty" fails in the cold case (−5.0 K) and no action
  covers it. A-34 says "The same three units carry actions A-15 to A-17"; those cover the thruster and the
  imager only.
- `struct-loads`: the 122.5 Hz first mode is the wing's local frequency, entered as 127.97 Hz from S1, pulled
  down by coupling. The case has no ">= 100 Hz" check; the rationale and the view supply the comparison.
- `orbenv-environment`: the stored view marks "Longest lifetime 27.8 years, fail" against 25 years; the run
  exits 0 and the thread's requirement is 5 years (A-03).
- `se-requirements`: REQ-SYS-006 allows a 16.0 kg launch mass (SpaceCDF `target_mass_kg: 16.0`) while every
  mass check uses 12.00 kg. No action.

### C. Inconsistencies and flaws in the record

**C-1. One seed record names a value that is not in the case.** `se-margins`: "powerbal year_table[0].gen_W =
45.714 W into items[0].value" (in `mission.yaml` and in `cases/se_trace/eosat1_power_arc.yaml`). `items[0].value`
is 39.2 W, the arc-campaign load from the iodine note. Remove the record or point it at the load's real source.
The dvbud case's own `seeded_from` still says 5.536e-13 went into `drag.rho`, which holds 6.45e-13; the approval
records the change, the case-level record does not.

**C-2. The package is not self-contained, and rule 3 of the contract is not enforced.**
`cases/compliance/eosat1_collision.yaml:31-53` names `eosat1_lifetime.yaml`; `cases/mfg/eosat1_bom_pfm.yaml:125,135`
names `eosat1_switch_board_kicad_bom.csv` and `eosat1_harness.yaml`. None is in the package; `c2o_core.mission.load`
passes. On the tools host the runner supplies the tool's repository examples
(`tools/c2o_web/src/c2o_web/runner.py:268-292`), so the stored BOM was computed from the repository's harness
example, not from the thread's `harness-pfm` step, and the collision exposure from the repository's lifetime
example. Data files named by orbenv (`eosat1_msis_track.csv`) and radenv (`eosat1_gcr_let_obc.csv`) are also
outside the package. Separately, a downloaded case does not run on the command line: `c2o-powerbal run` stops
with "unknown keys ['context', 'seeded_from']" until those keys are removed.

**C-3. Every approval is dated before the runs it cites.** Approvals are stamped 01:49:51Z (APR-0001) and
02:02:36Z (the other thirty, to the second); the evidence runs have ids from 02:27:31Z to 02:51:49Z, 25 to 49
minutes later (WORKED_EXAMPLE.md §5: a rebuild keeps decision times). Stored provenance cites `prop.yaml` blob
d95e702732; the file is now 1790206b02 after the comment-only commit 1c9ed61 (values unchanged).

**C-4. Nine VCD lines have no requirement.** `cases/se_trace/eosat1_vcd_ar.yaml` ids SR-CDS-001, SR-CLK-001,
SR-DRAG-001, SR-FDIR-001, SR-ITU-001, SR-LCH-001, SR-PROP-001, SR-RAD-001 and SR-WDG-001 are not in the
47-requirement set, although the step is seeded "requirement ids of the system set".

**C-5. Approvals as a teaching record.**
- Signatures: WORKFLOW §3.3 asks for the owning seat plus Team lead or Systems seat when an item enters a
  baseline. Nineteen of the 31 approvals name a baseline (FB-1, AB-1, PB-1, ABL-1, OB-1) without either; five
  have one signature (struct-loads, fe-bridge-frame, adcsbud-budgets, sclink-budget, fpga-seu).
- `actions` is not a field of the §3.4 record, and "approved with actions" is not one of its three decisions.
  Thirty steps read `decision: approved`, among them a mass budget negative at all four reviews and a thermal
  step with four failed checks. Approving these with actions is defensible at Phase B. At the acceptance review
  the mass is still over and the deviation is both "closed" (RFD-001) and "to be requested" (A-07), which is not.
- No action has a due milestone or closure criterion except A-01, A-06 (before SRR) and A-35 (before the
  review). Eleven actions are owned by a seat that did not sign the approval (A-02, A-04, A-06, A-10, A-11, A-16,
  A-24, A-31, A-41, A-42, A-48).
- Ten actions describe a limit of the tool chain that a student seat cannot close (A-04, A-05, A-18, A-20,
  A-22, A-38, A-43, A-44, A-47, A-50); A-09 and A-40 are statements. These belong in the step `notes` or in a
  developer issue list.
- Duplicates: A-07 and A-39 (mass deviation); A-13 and A-42 (thruster length); A-06 and A-25 (REQ-MIS-002, with
  two owners); A-01, A-08 and A-44 (SpaceCDF mass against the configuration); A-02 and A-44; A-12 and A-14;
  A-15 to A-17 and A-34. Most cross-reference each other; A-06/A-25 should have one owner.
- Contradictions: A-46 against the pack (A-3); A-07 against RFD-001; A-09 against dvbud and compliance (A-4);
  A-26 against the simulator comparison (A-5).
- No action is missing an owner. `decided_by` gives the seat "Instructor" the role "student" (APR-0028, APR-0030).
- Four steps have no action: mmod (B-6), adcsbud (A-7), fpga-seu (B-2), fsw-sil-tests.

**C-6. Mission duration.** REQ-MIS-003 and REQ-SYS-005 ask for 3 years; radenv, powerbal and dependability
use 3 years; orbenv atomic oxygen, mmod and the drag make-up line use the 2-year active phase. Kapton erosion
of 23.2 µm in 2 years is 34.9 µm in 3 years, more than the 25 µm layer.

**C-7. Two dvbud cases use the same model names for different epochs.** `eosat1_disposal.yaml` starts at 2028.63
and `eosat1_natural_decay.yaml` at 2026.63, so "cycle_nominal" is 8.61 yr in one and 9.60 yr in the other, and
the second prints a "residual lifetime after disposal" for a disposal at the 2026 epoch.

### D. Cosmetic

- 83 stored files contain the builder's paths (`/home/claude/c2o_thread_work2/web-data/ws/…`), in
  `web_result.json` `stderr` and in the provenance blocks of five result files.
- `built: 2026-12-04` while run ids and approvals are 5 December UTC.
- The fit view renders 12.378 kg as "12.4 kg … margin −0.378 kg", which reads like the former 12.40 kg.
- mmod and several adcsbud verdict tiles have no value and no sentence.
- `cases/se_trace/eosat1_mass.yaml:16` note still says "the 0.77 kg the nodes do not account for"; the run
  computes 1.10 kg. The se_trace mass NUMBERS rows carry an inputs hash that differs on every rerun.
- `se-margins` and the review pack quote a "PDR" power snapshot at the acceptance review.

## 3. Integrity (item 1)

| Check | How | Result |
|---|---|---|
| Loader | `c2o_core.mission.check(root)` and `load(root)` | no problems; `Mission` returned |
| Manifest | SHA-256 of every file under the folder except `mission.yaml`, computed with `hashlib` | 494 files, 494 entries, none unlisted, none missing, none different; no links |
| Approval `content_sha` | SHA-256 of `<path>\0<sha>\n` over each step's sorted cases | 31 of 31 match |
| Evidence | every `evidence.run` is a run of the step; every run is cited | 31 of 31 |
| Actions | ids, owners, text present in the rationale | A-01 to A-50, unique, all owned, all quoted in the rationale |
| Seeds, order and source | each `step:` is earlier; each `source:` is one of the four allowed | all pass |
| Seeds, upstream value | each seeded value searched in the upstream run's files, then confirmed against the rerun of that upstream case (section 4) | all found and reproduced; examples: 5.25426e12 (radenv), 7.623e-14 / 4.689e-13 / 1.114e-12 (orbenv track means), 6.48193e-7 (adcsbud), 3.25489e-9 (radenv), 122.478 Hz (struct), 4.952 / 22.97 / −8.08 / 37.36 / −28.09 / 38.91 / −14.97 / 47.08 °C (thermnet), 0.029950 N m s (adcsbud) |
| Seeds, value at `into` | each `into` path resolved in the case file | all match except `se-margins` items[0].value (C-1) and dvbud `drag.rho` (approved with changes) |

## 4. Reproducibility (item 2)

Method: each step's case files were copied to a scratch folder, the `context` and `seeded_from` keys removed
(the tools reject them), and each run repeated one at a time with
`c2o-<tool> run --input <case> --out <dir> --plot --format md --lang en`. `NUMBERS.md` and the result files
were compared line by line after masking dates and absolute paths.

| Step | Cases rerun | Numbers that differ | Notes |
|---|---|---|---|
| se-requirements | 2 | none | |
| se-mass-budget | 2 | none | inputs-hash column of `eosat1_mass` NUMBERS differs |
| orbenv-environment | 3 | none | needs `eosat1_msis_track.csv` from `tools/orbenv/examples` |
| radenv-environment | 3 | none | needs `eosat1_gcr_let_obc.csv` from `tools/radenv/examples` |
| mmod-environment | 2 | none | |
| struct-loads | 4 | none | |
| thermnet-cases | 3 | none | exit 1 as stored |
| powerbal-cases | 5 | none | arc campaign exit 1 as stored |
| adcsbud-budgets | 4 | none | |
| gnc-lab-control | 2 | none | overlay files identical |
| dvbud-budget | 3 | none | disposal case takes 273 s; `prop.yaml` blob id differs (C-3) |
| sclink-budget | 3 | none | |
| optpay-budget | 2 | none | |
| dependability-analysis | 3 | none | needs `design/configs/reliability_rates.yaml` |
| se-margins | 2 | none | |
| pcb-pdm | 2 | none | |
| harness-pfm | 1 | none | seven output files identical |
| fpga-seu | 2 | none | |
| fsw-kit-checks | 3 | none | |
| mfg-asbuilt | 3 | none | needs the repository's `eosat1_harness.yaml` and KiCad CSV (C-2) |
| testlevels-environment | 4 | none | |
| ait-kit-eps | 3 | none | |
| se-vcd | 1 | none | |
| launch-if-fit | 5 | none | provenance text wraps differently; `prop.yaml` blob id differs |
| ops-readiness | 2 | none | |
| review-pack-ar | 1 | none | `pack.json`, `pack.md`, `rid_sheet.csv` identical |
| compliance-debris | 4 | none | report and collision need the repository's `eosat1_lifetime.yaml` (C-2) |

Total: 27 steps, 74 runs, no differing number. Exit codes equal the stored ones in every run.

## 5. Physical sanity (item 3)

Own arithmetic, a few lines of Python with μ = 3.986004418e14 m³/s², R = 6371 km, g₀ = 9.80665 m/s².

| # | Quantity | Stored | Recomputed | Agreement |
|---|---|---|---|---|
| 1 | Delta-v of the full iodine load, 12.378 → 12.0 kg at 1165 s | 354.328 m/s | vₑ ln(m₀/m_dry) = 11 424.7 × 0.031014 = 354.33 m/s | yes |
| 1 | Capability above the 19 g floor | 336.253 m/s | 336.25 m/s | yes |
| 1 | Iodine for the 64.28 m/s budget; left | 69.4 g; 308.6 g | 69.44 g; 308.56 g | yes (losses not included, A-6) |
| 1 | Delta-v of one 20 min arc; arcs for 65.76 m/s; firing time | 0.0776 m/s; 848; 283 h (note) | 0.07756 m/s; 847.9; 282.6 h | yes; the thread's 64.28 m/s gives 829 arcs |
| 2 | Period | 94.488 min (powerbal, TLE mean motion); 5684.2 s (optpay, R + 513 km) | 94.488 min for n = 15.24 rev/day; 94.737 min for a = 6884 km | yes for each convention; the two differ by 0.26 % |
| 2 | Eclipse fraction and longest eclipse | 0.3576 at β = −30.66°, 0.3698 at −20.62°; 34.94 min | cylindrical shadow, TLE a: 0.3565 and 0.3689; 34.85 min | yes, within 0.3 % |
| 3 | Generation over load, arc campaign | 1.165; GSFC 14.2 %; ESA required 51.74 W | 45.669/39.2 = 1.165; 14.16 %; 39.2 × 1.2 × 1.1 = 51.74 W | yes |
| 3 | Depth of discharge, nominal and campaign | 13.3 %; 22.8 % | 22.9 W × 34.94 min = 13.34 Wh; 39.2 W × 34.94 min = 22.83 Wh of 100 Wh | yes |
| 3 | Firing orbit, battery share | 19.21 Wh | 17.8 W × 20 min + 22.8 W × 34.94 min = 5.93 + 13.28 = 19.21 Wh | yes |
| 3 | Orbit-average propulsion load | 39.2 W [SIM], 40.0 W (note §6) | (4.0 + 0.58 + 20 + 1.5 + 1.0) Wh / 1.575 h = 17.2 W; + 22.8 = 40.0 W | yes with the note; the simulator figure is 2 % lower |
| 4 | Link margin, Troll, HIGH, 5° | 25.97 dB | slant 2110.84 km; FSPL 165.79 dB; C/N₀ 80.64 dB-Hz; Eb/N₀ 29.57 dB; less 3.6 dB = 25.97 dB | yes |
| 5 | Total dose, 2.5 mm Al, 3 years | 6.82 krad | 2.27 krad per year; a 500 to 600 km sun-synchronous orbit behind 2 to 3 mm of aluminium is usually quoted at 1 to 3 krad per year with solar protons at 95 % | plausible, upper half of the range (CSDA electrons are an upper bound, as the run says) |
| 6 | First natural frequency | 122.5 Hz | global bending of the stowed box by beam theory: EI ≈ 1.1e5 N m², 30.6 kg/m, 0.366 m gives 250 Hz (cantilever) to 1600 Hz (fixed-fixed); the first mode is the wing's local 127.97 Hz input, lowered 4 % by coupling | order of magnitude consistent; the value is set by an input (B-6) |
| 7 | Drag make-up at 513 km, design density | 7.557 m/s per year | ρv²/(2B) = 2.397e-7 m/s², × 1 year = 7.56 m/s | yes |
| 7 | Natural lifetime, scale-height estimate H B / (ρ √(μa)) | 4.95 yr (CIRA mean), 14.15 yr (× 0.35), 27.8 yr (NRLMSIS F70), 5.28 yr (F140) | 5.29, 15.1, 30.1, 5.63 yr | yes, 7 % high as expected of the closed form |
| 7 | Disposal burn 513 → 390 km perigee | 34.32 m/s | vis-viva 34.37 m/s | yes (0.15 %) |
| 7 | Arc efficiency for a 20 min arc | 0.964 and 0.928 | half-angle 38.10°: (1 + sin φ/φ)/2 = 0.9640; sin φ/φ = 0.9279 | yes |
| 8 | Thruster module node, campaign mean | 33.85 °C; reservoir 89.46 °C | loads 9.59 + 3.17 W through 1.4 W/K from neighbours at 24.73 °C: 33.85 °C; reservoir 3.17 W / 0.057 W/K above that: 89.5 °C | yes |
| 8 | Module rise during one 20 min arc | 47.1 °C orbit-mean cycle (thermnet); 50.6 °C (simulator, quoted) | 40.8 W into 600 J/K with 1.4 W/K: 27.4 K rise in 1200 s from about 25 °C gives about 52 °C | agrees with the simulator figure; thermnet cannot show it (A-18) |
| 9 | Voltage drop, 82 W line, three 24 AWG pairs, 0.286 m | 58.4 mV | 3.142 A / 3 × 97.4 mΩ/m × 0.572 m = 58.4 mV | yes; one pair would drop 175 mV at this length, under the 240 mV allocation (the note's 265 mV is for a longer run) |
| 9 | PDM input, all lines on, 24 V | 5.948 A; 1.19 of the 5 A rating | 142.76 W / 24 V = 5.948 A; 1.190 | yes |
| 10 | Mass roll-up | dry 12.000 kg; unallocated 1.10 kg; acceptance total 12.386 kg | nodes 9.48 + battery 0.60 + module 0.82 = 10.90; remainder 1.10; 12.000 + 0.378 × 1.02 = 12.386 kg | yes |
| – | Battery cycle life, weighted by phase | tool ratio 0.59 (campaign depth for 3 years) | Miner sum 848/9932 + 16 699/27 285 = 0.70 of life used | the 0.59 is an artefact of the tool, as A-19 says |
| – | First RF | 31.67 min | (1800 + 100) s = 31.67 min | yes |

## 6. Consistency across the thread (item 4)

"Config" is `sim/configs/eosat1`; "note" is `docs/compliance/EOSAT1_IODINE_BASELINE.md`.

| Quantity | Values found | Where | Agree? |
|---|---|---|---|
| Wet mass | 12.378 kg | config; orbenv, adcsbud, struct, dvbud, launch_if fit; S5 NUMBERS I1; L1; D2 CHANGES | yes |
| | 12.386 kg | se-mass-budget acceptance total (2 % on the iodine) | explained |
| | 12.408 kg | launch_if massprops (weighed 12.03 + 0.378) | **no** against the fit (B-4) |
| | 12.40 kg | fe_bridge model; note in `eosat1_fit_cds_6u.yaml`; `books/S5…/NUMBERS.md:37` "Wet mass BOL 12.40 CFG" | **no**, former baseline |
| Mass over the 12.00 kg limit | 0.386 kg (budget), 0.378 kg (fit), 0.408 kg (with the weighed mass) | se-mass-budget, launch_if, derived | three values for one finding |
| Launch mass requirement | 12.00 kg; 16.0 kg | SR-MASS-001 and CDS; REQ-SYS-006 | **no** |
| Dry mass | 12.0 kg; 12.03 kg weighed; 4.648 kg | config; mfg; SpaceCDF | 4.648 is a declared finding (A-01) |
| Dry mass limit at hand-over | 11.60 kg; 11.622 kg | mfg, VCD; 12.00 − 0.378 | **no** (A-1) |
| Iodine load | 0.378 kg; 0.400 kg; 0.1 kg | config and most steps; mfg BOM text, requirement, fe_bridge; SpaceCDF export | **no** for 0.400 (A-1); 0.1 declared (A-02) |
| Module dry mass, unallocated mass | 0.82 and 1.10 kg; 1.15 and 0.77 kg | se-mass-budget, struct; mfg BOM, fe_bridge | **no** (A-1) |
| Orbit altitude, inclination | 513 km, 97.39° | every step and config | yes |
| Orbit period | 94.49 min; 94.74 min | powerbal, adcsbud, thermnet (TLE); optpay (R + 513 km) | convention, documented in S5 |
| Mission duration | 2 yr; 3 yr | AO, mmod, drag line; radenv, powerbal, dependability, REQ-MIS-003 | **no** (C-6) |
| Design density at 513 km | 6.45e-13 (dvbud, config, S5); 5.536e-13 (orbenv F140, seed replaced); 2.0e-12 (adcsbud, config bound); 1.11e-12 (orbenv F200 track mean) | | explained in APR-0013 and the simulator table; not in APR-0011 (A-7) |
| NRLMSIS density, 513 km, F10.7 70/140/200 | 8.69e-14 / 5.54e-13 / 1.39e-12; 7.97e-14 / 5.30e-13 / 1.35e-12 | orbenv; S5 NUMBERS line 333 | 3 to 9 % apart (orbenv's own table shows 1.03 to 1.06 against SpaceCDF) |
| Delta-v required | 64.28 m/s; 64.27 m/s; 65.76 m/s; 64.1 m/s | dvbud; se-margins; note, S5, D2; requirement and VCD | **no** (A-1, A-6) |
| Delta-v capability | 354.3 m/s; 336.25 m/s above the floor; 66.9 m/s | dvbud, se-margins, S5 H2a; dvbud, S5 H2b (336.3); VCD | **no** for 66.9 (A-1) |
| Arcs | 848 (A-23, note); 736 lines in the dvbud case; 460 disposal (case) and 459 (note, S5 I7) | | 848 includes margins; 460/459 rounding |
| Life-test cycles | 1270; 1272 | A-23; note §12, S5 I40 | **no** (A-6) |
| Residual lifetime after disposal | 4.17 yr; 1.63 yr p50; 6.58, 5.19, 4.93 yr; 4.60 / 5.41 yr | dvbud check, compliance; compliance ESA; dvbud other models; L2-DR-02 | **no**, B-1 |
| Natural lifetime, solar minimum | 27.8 yr; 29.2 yr; 14.15 yr | orbenv; dvbud msis_F70; dvbud exp_min, compliance | model difference, not stated (B-1) |
| Bus voltage | 28.8 V nominal; 24 / 28.8 / 34 V corners; 31.2 V minimum, check at 28.4 V; 26.1 V; 34 V | config; pcb; powerbal; harness current model; dependability | corners differ by purpose; 24 V (pcb) against 28.4 V (powerbal) for the minimum is unexplained |
| 82 W line current | 3.142 A; 3.181 A | harness (26.1 V), note; pcb (25.78 V) | 1 % apart |
| Line power and trip | 82 W, 4.0 A | config, pcb, harness | yes |
| Loads | 22.9 W nominal; 22.8 W base; 26.5 W imaging; 39.2 W campaign; 40.0 W | powerbal; note §6 and the battery case; powerbal; powerbal and se-margins [SIM]; note §6 | 22.9 against 22.8 not explained; 39.2 against 40.0 stated in the note |
| End-of-life generation, worst day | 45.67 W; 45.1 W | powerbal, se-margins; note and simulator | 1.3 % apart, shown in the simulator table |
| Campaign depth of discharge | 22.8 %; 19.2 %; 15.7 % | powerbal balance; powerbal battery profile, note, S5 I31; simulator minimum SoC 84.3 % | three methods; the rationale quotes only 22.8 % |
| Data rates | 1 / 16 / 128 kbit/s | config, sclink, optpay, requirement | yes |
| Downlink per day | 240 MB (network); 68.9 MB (best station); 258 MB (optpay, 5.6 h) | sclink; sclink table; optpay | 240 mislabelled (A-2); 258 against 240 is 7 % |
| Data generated per day | 46.8 MB at one frame per day | optpay | assumption (B-3) |
| Image size | 4.0 (config, MiB); 4.194 MB | payload.yaml; optpay | same value (A-5) |
| Arc length | 20 min | every step, note, S5 | yes |
| Temperature limits | battery 0 to 45 °C, OBC −25 to 85 °C, imager −20 to 40 °C, thruster −40 to 50 °C | thermnet and testlevels | yes |
| Thruster module peak | 47.1 °C; 50.6 °C | thermnet; simulator (note §11.1) | shown in the simulator table and A-15 |
| Random vibration level | 8.19 g rms | struct and testlevels | yes |
| First mode | 122.5 Hz; 123.5 Hz | struct, testlevels, launch_if; fe_bridge | 0.9 % apart, inside the 3 % tolerance |
| Wall thickness | 1.0 mm; 1.5 mm; 2.5 mm aluminium-equivalent | struct box; mmod check; radenv shielding | **no** between struct and mmod (B-6) |
| Requirement ids | 47 in the set; 30 VCD lines, 9 not in the set | se-requirements, se-vcd | **no** (C-4) |
| Disposal probability | 0.92 declared; 0.830 mission reliability at 3 years | compliance; dependability | not wired, declared in A-48 |
| NCRs open at the review | 2 major; 0 | review pack; mfg and ait_kit | **no** (A-3) |

Against the fully revised books: S5, L1 and L2 agree with the configuration on mass, iodine load, thrust,
specific impulse and arc numbers. The package differs from them on the delta-v total (A-6), the disposal
lifetime reading (B-1), the life-test count (A-6) and the former-baseline residue (A-1). D2 was revised after
the freeze (commit ac60da8); V1 and V2 are partly revised, S1 and S2 partly (`CHANGES.md` of each: "partial
revision", "finding only"), so the fe_bridge and mfg residue may also reflect books that have not caught up.

## 7. The claimed open findings (item 5)

| Claim | Evidence | Real? | Correctly stated? |
|---|---|---|---|
| Mass over by 0.39 kg; CubeSat fit failing | `margins_result.md`: acceptance total 12.386 kg, −0.386 kg; `fit_result.md` LI-01 −0.38 kg FAIL | yes | 0.386 in the budget, 0.378 in the fit, 0.408 with the weighed mass (B-4) |
| Thruster module 50.6 °C against 50 °C | note §11.1 [SIM]; thermnet gives 47.1 °C and fails only with 10 K uncertainty (−7.1 K) | yes, as a quoted simulator figure | yes (A-15 says where it comes from); no thread run produces 50.6 |
| Imager −28.1 °C | `orbit_result.md` cold case, payload minimum −28.09 °C against −20 °C | yes | yes |
| 848 firings against 109 qualified | note §5; dvbud does not compute cycles | yes, from the note | life test should read 1272 |
| Battery cycle-life ratio 0.59 | `balance_result.md`: 9932 / 16 699 | yes, as a tool output | yes; A-19 explains the artefact; weighted use is 0.70 of life |
| PDM J1 at 1.19 of rating | `powertree_result.md:50`: 1.190 against 0.75 | yes | yes |
| 2 GB/day required, 0.24 GB/day carried | `volume_result.md` | yes for the five-station network | no: "best station" (A-2) |
| One RF inhibit against three | `inhibits_result.md:16` | yes | yes; the LSP fit shows 3 (B-4) |
| First RF at 31.7 min against 45 min | `timeline_result.md:20` | yes | yes; the LSP fit shows 45.00 (B-4) |
| Acceptance review NO GO | `pack.md:39` | yes | cause misstated in A-46 (A-3) |
| 15 of 21 values agree with the configuration | `simconfig_result.md` | yes as counted | misleading (B-5) |

Passing results that should fail or be open: B-1 (disposal), B-2 (scrub period), B-3 (GSD), B-4 (RF delay,
RF inhibits, envelope), B-6 (wall thickness, battery cold margin). No requirement was found set equal to a
result. One tolerance was set just above a difference (image size, B-5).

Rationales against runs: the numbers quoted in the 31 rationales were compared with the stored results. They
match except where listed in A-2, A-3, A-4, A-6, A-7, B-2 and B-4 (weighed mass).

## 8. Stored views (item 7)

The view sentences were rendered from `web_result.json` (`viz.verdicts`, `viz.panels`) with the templates of
`tools/c2o_web/src/c2o_web/i18n/en_viz.yaml` and the number format of `static/viz/viz.js`.

| Run | Sentence | Result data | Equal? |
|---|---|---|---|
| powerbal, arc campaign | "Worst day 343: 45.7 W generated for a 39.2 W load"; "Depth of discharge 22.8 %, limit 35 %"; "lasts 0.59 times the cycles"; "Lowest voltage 31.2 V, limit 28.4 V" | 45.669 W, day 343, 39.2 W; 22.83 %; 0.59; 31.22 V | yes |
| thermnet, arc campaign | "prop: cold margin 55.4 K, hot margin −7.08 K, after a 10 K uncertainty" | 55.35 K, −7.08 K | yes |
| dvbud, budget | "The propulsion can give 354 m/s; the budget needs 64.3 m/s"; "69.4 g used" | 354.33, 64.28, 69.44 g | yes |
| sclink, ladder | "26 dB at Troll, HIGH, 5.00 deg; the policy asks for at least 3 dB" | 25.97 dB | yes |
| sclink, data volume | "Downlink volume, best station 240 MB/d: data the best single station can bring down in a day" | 239.97 MB/day is the network figure; best single station 68.87 MB/day in the bar chart of the same view | **number equal, sentence wrong** (A-2) |
| radenv, dose | "At the design depth the dose is 6821 rad; with an RDM of 2 a part must be rated for 13642 rad" | 6821.0, 13 642 | yes |
| struct, modal | "122 Hz against a minimum of 100 Hz" | 122.48 Hz | yes; the 100 Hz limit is not in the case checks |
| pcb, power tree | "146 W in for 145 W delivered"; "J1 runs at 119 % of its current rating" | 145.98 W, 144.88 W; 1.190 | yes |
| harness | "BW_PY drops 80.9 mV of its 240 mV allocation"; "146 of 226 contacts on 22 connectors"; "22 m of wire", 158 g | 80.94 mV; 22 connectors; 21.996 m; 0.15798 kg | yes |
| testlevels, TVAC | "4 cycles between −38.1 °C and 57.1 °C plateaus", 4.5 days | −38.1, +57.1; 108.7 h | yes |
| launch_if, CDS fit | "12.4 kg against the cds-14.1 limit of 12 kg, margin −0.378 kg (−3.15 %)" | 12.378 kg, −0.378 kg | yes; "12.4" is a rounding that misreads (D) |
| compliance, report | "14 met, 0 not met, 1 open, 2 not applicable" | 14 pass, 1 open, 2 not applicable of 17 | yes |
| compliance, lifetime | "4.17 years against a limit of 5 years, margin 0.831 years" | 4.169 yr | yes; called "worst case" (B-1) |
| dvbud, disposal | "Longest natural decay 29.2 years … NRLMSIS 2.1 global mean, F10.7 = 70"; bar "Propulsive, perigee 390 km: 6.58, fail" | 29.23 yr; 6.58 yr | yes; contradicts the run's passing check (B-1) |
| fpga_flow, SEU | "4.34×10⁻⁶ against a limit of 1.00×10⁻⁵, 43.4 % of the limit" | 4.34e-6 | yes; for the D1_high rate (B-2) |
| review_pack | "AR has 5 must criteria, 1 open and 1 failed"; "Outcome NO GO … 1 failed, 1 partly met and 1 open" | AR-03 fail, AR-04 partial, AR-05 open | yes |

Sixteen views read; every number equals the result data. One sentence describes its number wrongly (sclink
data volume).

## 9. Corrections, in order

1. Rebuild the se_trace, review_pack, launch_if and mfg steps on the iodine baseline (A-1), and list the sibling
   files the cases name (C-2).
2. Disposal: add the S5-DR-12 / L2-DR-02 action and both statistics; stop calling 4.17 yr the worst case (B-1).
3. fpga-seu: make the seeded rate the central case and carry the failed check as an action (B-2).
4. optpay: record the GSD miss against REQ-MIS-001 and the one-frame-per-day assumption (B-3).
5. launch_if: fit the configured design and the weighed mass (B-4).
6. Reword APR-0014 and A-25 (A-2), A-46 (A-3), A-09 and APR-0004 (A-4), APR-0013 and A-23 (A-6), APR-0011 (A-7);
   delete A-26 (A-5).
7. Simulator comparison: one tolerance, and separate values read from the configuration (B-5).
8. Fix the `se-margins` seed record (C-1); add the battery action and correct A-34 (B-6).
9. Approval record: second signature on baseline entries, due milestones on actions, tool-chain observations
   moved to notes, approval times after the runs (C-3, C-5).
10. Strip builder paths from stored results (D).
