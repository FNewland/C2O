# SpaceCDF design-logic audit, 14 December 2026

This audit covers the engineering logic of `design/` (budgets, margins, roll-ups, analyses, gates, requirement
checks, interface rules, seats and guided tasks), read against ECSS-E-ST-10 practice, the ESA
margin philosophy and the course ladder (20 % at MDR and PRR, 10 % at SRR and PDR, 5 % at CDR).
The browser walk and the API sweep are separate reports. Numbers quoted for the teaching mission
come from a fresh S4 seed of `tests/fixtures/nfi` on a private server.

## Summary

- Mass, power and volume budgets now start at the space segment. The mission level keeps cost
  and the end-to-end data view. Values already stored at mission level are kept and shown as
  "set aside" with a Move and a Remove button; nothing is deleted without a click (section 1).
- The faults that gave a wrong number or a wrong verdict are corrected, each with a test
  (section 2). A student would have met these first: the Modes energy balance showed the
  teaching mission failing by 1.16 Wh per orbit when it closes with 10.2 Wh to spare, a
  deployer placed under the launch segment added its 2 kg to the spacecraft mass, and the
  gates quoted 5.00 W for a power figure that the Budget tab and the textbook give as 5.47 W.
- The items in section 4 need your ruling before any code changes. Those that affect
  assessment are these: the MDR feasibility line passes a design 49 % over its mass limit (P3), the
  gate ignores a study's own margin hold (P2), three different "mass with margins" figures
  are in use (P1), and a stack can be approved with failed fit checks, which the seeded
  example does (P10).
- Commit `41d7db6` carried uncommitted hunks of the API agent in `routers/elements.py` that
  import `routers/_locking.py`. That file was committed later the same day, so the branch head
  is consistent; `41d7db6` on its own does not import.

## 1. Budget levels (approved change, implemented)

A budget is a resource that one authority shares out among the parts below it. The rule, held on
the server in `services/budget_levels.py` and sent to the panel as `applicable_kinds`:

| Budget kind | Mission | Space segment, spacecraft, subsystem, equipment | Ground segment and below | Launch | User | Operations |
|---|---|---|---|---|---|---|
| Mass | no | yes | no | no | no | no |
| Power (average, peak) | no | yes | no | no | no | no |
| Volume, delta-v | no | yes | no | no | no | no |
| Data | yes, end to end | yes | yes | no | yes | yes |
| Cost | yes | yes | yes | yes | yes | yes |

- Launch mass is a limit on the space segment. The Budget tab shows it on the space segment and
  the spacecraft as a line of its own ("Mass limit 6.00 kg (CubeSat Design Specification, 3U)")
  beside the dry mass with maturity, harness and system margins; nothing shares it out.
- At mission level the data total is the data produced on board. The ground, user and
  operations segments carry the same data onward, so their lines are shown and left out of the
  total (`counts_in_total: false`).
- A ground station's mass and power are properties of a facility; they take no share of a
  spacecraft resource, so those kinds are not offered there.
- Older studies whose root is the spacecraft itself (no mission element) keep their mass budget.
  Where the spacecraft hangs straight off the mission with no segment between, the budgets start
  on the spacecraft.

On the server, `GET /api/elements/{id}/budget/{kind}` answers `applicable: false` with the
reason in English and French and the element where the kind is held; `POST …/allocations` answers
422 `budget_not_applicable` there, and 422 for a negative or non-finite value or an unknown kind.

Existing values are kept. An allocation stored at a level where its kind no longer applies
stays in the database and in the project file. `GET /studies/{id}/allocations` lists it with
`applicable: false`; the budget view returns it as `set_aside` and compares it with nothing; the
panel shows it with "Move it to Space Segment" (`POST …/allocations/{kind}/move`, refused with 409
when the target already holds one) and "Remove it" (`DELETE …/allocations/{kind}`).

Changed with it, the Systems seat opens its budget on the spacecraft (`configs/seats.yaml`);
the level-0 guidance text no longer says "Set top-level budgets (mass, power, cost)"; the logbook's
budget prefill quotes the space segment; three tests that allocated mass on the mission now
allocate it on the space segment. The escalation banner needs no change: a level without a budget
returns no allocation, so it raises nothing. No guided task opened the Budget tab at mission
level. No seed allocated mass or power at mission level.

The change is in `services/budget_levels.py`, `services/element_budget.py` (new), `routers/elements.py`,
`db/element_repo.py`, `logbook/prefill.py`, `frontend/src/workbench/BudgetPanel.tsx`,
`frontend/src/workbench/GuidancePanel.tsx` (two strings), `frontend/src/i18n/locales/fr.audit_logic.json`,
`tests/test_api/test_budget_levels_api.py`.

## 2. Faults corrected

### Wrong result a student would act on

**F1. Modes energy balance discounted an orbit-average array figure twice.**
`services/mode_model.py`. When the solar array parts carry `orbit_average_eol_w` (the Power role's
end-of-life generation over the whole orbit), the balance multiplied it again by the sunlit
fraction and by the nadir factor 0.65. Teaching mission: 12.2 W was read as 7.94 Wh per orbit
against 9.09 Wh needed, status "fail", where the baseline gives 12.2 W against 5.47 W (ratio 2.23).
After the fix: 19.32 Wh generated, balance +10.23 Wh, status "pass". The basis of the figure
(`orbit_average` or `sun_pointed`) is now reported in `inputs.sa_power_basis`.

**F2. Launch-segment hardware entered the spacecraft mass and power.**
`services/rule_inputs.py`. The list of segments left out of the spacecraft roll-up held ground,
operations and user. A 2 kg deployer added under the launch segment moved the dry mass from
3.871 kg to 5.871 kg (measured on the seeded study). The launch segment is now on the list, which
also keeps such parts out of the FMECA, the stack and the thermal model.

**F3. The gates left the maturity margins out of the power line.**
`services/gate_evaluator.py`. MDR-EC-07, PRR-EC-05, SRR-EC-06, PDR-EC-03 and CDR-EC-10 put the
system margin on the bare orbit average (4.17 W × 1.2 = 5.00 W). The roll-up, the Budget tab and
NUMBERS.yaml add it to the figure with maturity margins (4.56 W × 1.2 = 5.47 W). The gate text now
reads "orbit-average power 4.56 W (5.47 W with 20% margin)", the same construction as its mass
half.

**F4. Quantities in the Budget roll-up.**
`services/element_budget.py`, `services/margin_policy.py`. A spacecraft of quantity 3 appeared on
the space segment's budget with the mass of one spacecraft as its total and a third of that as
"each". A subsystem of quantity 2 was counted once, in the Budget tab and in the study roll-up
that the gates read. A subsystem's allocation inside a constellation was read per spacecraft in
its parent's view and divided by the constellation in its own. Now one instance of an element is
the sum of (one instance of each child × its quantity); a line shows one and all; an allocation is
the total for the element's own quantity. The study roll-up stays per spacecraft.

**F5. A subsystem estimate vanished when an empty block was added below it.**
The Budget tab counted leaves only, so a 1.0 kg EPS estimate fell to 0 kg as soon as a battery
without a mass was added. The study roll-up already used "the most detailed level that carries a
value"; the Budget tab now uses the same rule and the two agree.

**F6. Ground equipment was held to spacecraft interface rules.**
`services/interface_proposer.py`. The rules read each element's own `segment` column, which
defaults to `space`. A radio added under a ground station was told it needed a power link to an
EPS, a mount on the structure and a thermal path, so "Interfaces defined" could not pass inside a
ground station. The rules now use the segment inherited from the tree.

**F7. Drag make-up delta-v about 100 times too low.**
`physics/orbit.py`, `delta_v_station_keeping`. The density table jumped by a factor of 7 at 300 km
and gave 6.6e-15 kg/m³ at 500 km (about 5e-13 at mean solar activity). At 500 km with 0.01 m²/kg
the function returned 0.13 m/s per year; by hand it is about 10 m/s per year. It now reads the
band table of the lifetime model, so the two cannot disagree.

**F8. Thermal transient gave no eclipse to low-inclination orbits.**
`services/thermal_transient.py` took the beta angle as |90° − inclination| and returned zero
eclipse below about 22° inclination. It now uses the longest eclipse (Sun in the orbit plane).

### Misleading

**F9. The margin sentence in the Budget tab's decision record quoted an old ladder** ("25 % at
MDR, 20 % at PRR, SRR and PDR, 10 % at CDR"). It now quotes the gate and percentage the server
sends. The caution colour of the top bar used a fixed 20 %; it follows the same percentage.

**F10. Budget › Power used the mass maturity category.** With the power category the tab gives
20.37 W with maturity margins for the teaching mission, the roll-up's figure (it showed 20.15 W).

**F11. Modes were budget lines.** The spacecraft budget listed nine modes as rows of zeros with a
20 % margin ("18 elements"). Modes, logical and software elements are no longer lines.

**F12. Duty cycle shown where it was not applied.** The power table printed the Payload block's
5 % duty beside 9.5 W, a sum of ON powers to which no duty had been applied. A line that sums
units below it now shows no duty.

**F13. Data lines carried a hardware maturity margin weighted by mass**, and volume per orbit
assumed a 95-minute orbit. Data now carries no maturity margin; the period comes from the study
altitude (96.5 min for the teaching mission), with the 95-minute fallback named in the answer.

**F14. SRR-EC-10 named a seat that cannot close it.** `configs/gate_exit_criteria.yaml`. The debris
assessment is run in the Licensing tab by Propulsion, the Team leader or Comms and accepted by
Propulsion, the Team leader or Systems. The item was owned by Mission analysis (refused with 403)
and its Fix button opened Analyses. Owner is now Propulsion, target Licensing.

**F15. Requirement checks reported established terms as errors.** `configs/requirement_rules.yaml`,
`services/requirement_quality.py`. "low Earth orbit", "normal mode" and "high rate tier" were
vague-term errors and "kbit/s" an oblique between words. The vague-word rule takes an `except`
list (English and French); the oblique rule skips units and TM/TC.

**F16. Physics slips with no visible effect today.** The eclipse fraction at a non-zero beta
angle used the wrong no-eclipse test and the wrong root (every caller passes beta 0; the seasonal
service has its own correct formula). The legacy casualty expectation divided by the Earth's
surface twice, about 500 times too small (the Licensing assessment uses a separate, correct
function). 0.3 to 3 GHz was all named "S" and a workaround lived in one caller; bands are now VHF,
UHF, L, S.

### Cosmetic

**F17.** Budget units came back as `w` and `keur`; they are `W` and `kEUR`.

## 3. Checked by independent calculation

A short script with no SpaceCDF import (`/tmp/audit_logic_calc/indep.py`, not committed) against
the seeded teaching mission:

| Quantity | By hand | SpaceCDF | Note |
|---|---|---|---|
| Kepler period at 590 km | 5788.8 s (96.48 min) | 5779.9 s in Modes energy | see P14 (Earth radius) |
| Sun-synchronous inclination | 97.748° | 97.75° | agrees |
| Eclipse at beta 16.3° and 26.3° | 34.9 and 33.9 min | 34.99 and 33.98 min | agrees |
| Slant range at 10° elevation | 1909.2 km | 1909.2 km | agrees |
| Free-space loss, 401.5 and 450 MHz | 150.14 and 151.13 dB | 150.14 and 151.13 dB | agrees |
| Downlink Eb/N0 and margin, 1 W, 700 K | 8.36 dB, +0.36 dB | 8.36 dB, +0.36 dB | agrees |
| Downlink Eb/N0 and margin, 1 W, 300 K | 12.04 dB, +4.04 dB | 12.04 dB, +4.04 dB | agrees |
| Ground G/T at 300 K and 700 K | −12.07 and −15.75 dB/K | −12.07 and −15.75 dB/K | agrees |
| Dry mass: estimate, maturity, harness 5 %, system 20 % | 3.871, 4.172, 5.257 kg | 3.871, 4.172, 5.256 kg | agrees |
| Orbit-average load from the mode mix | 4.168 W | 4.168 W | 0.85 × 2.87 + 0.05 × 15.68 + 0.09 × 9.17 + 0.01 × 11.88 |
| With maturity and 20 % system margin | 5.47 W | 5.474 W | agrees; the gates said 5.00 W before F3 |
| Energy generated per orbit from 12.2 W orbit average | 19.6 Wh (all nadir) | 19.32 Wh after F1 | 15 % of the orbit is target or station pointing; 7.94 Wh before |
| Gravity-gradient torque, worst case | 1.95e-7 N·m | 1.95e-7 N·m | agrees |
| Usable contact and daily capacity | 106.8 min, 25.25 MB | 106.8 min, 25.26 MB | agrees |
| Drag make-up at 500 km, 0.01 m²/kg | about 10 m/s per year | 0.13 before F7 | corrected |

The uplink cases agree with NUMBERS.yaml (14.24 dB at 600 K); my first hand value was 2 dB higher
because I used the 15 dBic of the preset where the case holds 13 dBic.

## 4. Proposals for the owner

Each changes what students see or how a gate judges them, so none is in the code.

**P1. One definition of "mass with margins".** The same spacecraft at the same gate is quoted
at 5.01 kg in the gate lines (maturity, then system margin), 5.26 kg in MP-MASS-01
and the Budget tab's limit line (maturity, 5 % harness allowance, then system margin), 5.32 kg in
PDR-EC-07 (ledger allocations × system margin). The harness allowance is also added on top of
harness already in the tree (0.15 kg of harness and cable equipment in the teaching mission, plus
0.209 kg of allowance). I recommend one figure everywhere, estimate + maturity + harness
allowance + system margin, with the allowance reduced by the harness mass already modelled.

**P2. A study's margin hold is ignored by the gate budget lines.** The teaching mission holds
20 % through PDR. PDR-EC-07 and the roll-up apply 20 %; PDR-EC-03 applies the ladder's 10 %.
I recommend that every gate line use the larger of the ladder and the hold, and names which.

**P3. MDR-EC-07 passes with a mass margin down to −50 %, MDR-EC-08 with cost up to 120 % of
target.** The criterion text says "positive mass and power margins". A concept 49 % over its mass
limit passes a must-pass feasibility line. I recommend a pass at a margin of zero or above;
between −10 % and zero, fail with "does not close yet" and keep the item open; drop the cost
allowance or state it in the criterion.

**P4. Mission simulation reads the array figure as power while sunlit.** With an orbit-average
figure it generates 12.2 W in sunlight where the equivalent is 19.3 W, so it reports +5.77 Wh per
orbit against +10.2 Wh in Modes after F1. The direction is conservative. I recommend applying the
same basis as F1; the numbers in recorded material that show the simulation card would change.

**P5. Budget › Data is a second data budget.** It adds rate × duty from the blocks (teaching
mission: 0.913 Mbit/s, about 9.9 GB per day) beside the daily data budget (25.26 MB per day
capacity, 16.28 MB allocated) and the Modes data chain (imaging at 40 Mbit/s). I recommend that the
Data tab show the daily closure in MB per day (capacity, housekeeping, science, margin) from
`services/data_budget.py`, with the rate view kept only as an input list.

**P6. Cost lines carry the mass maturity margin** (5, 10 or 20 % by hardware category).
I recommend a cost contingency by phase in `cost_pricing.yaml`, shown as such.

**P7. Tabs by level and segment.** Every tab is offered on every element. Spacecraft, Modes,
Electrical, Data, TM/TC, FDIR and AOCS modes show the spacecraft's content when the element in
view is a ground station, the launch segment or the mission. Seats and guided tasks hide most of
this; "Show everything" brings it back. I recommend a table of the same shape as the budget rule.

| Element in view | Tabs |
|---|---|
| Mission | Blocks, Budget (cost, data), Requirements, Functions, Interfaces, Operations, Traceability, Decide, Analyses, Licensing, Diagrams |
| Space segment, spacecraft and below | all |
| Ground segment and below | Blocks, Budget (cost, data), Requirements, Interfaces, ICD, Operations, Decide, Analyses, Licensing, Diagrams |
| Launch segment | Blocks, Budget (cost), Requirements, Interfaces, ICD, Decide, Licensing |
| User segment, operations | Blocks, Budget (cost, data), Requirements, Interfaces, Operations, Traceability |

**P8. Seat descriptions that name things the tool does not have** (`configs/seats.yaml`, `focus`).
The Analyses tab holds the design loop, mission simulation, ground segment, physics, verification
closure and FMECA.

| Seat | Says | Proposed (EN / FR) |
|---|---|---|
| Payload | "Payload sizing, imager catalogue, data rate" | "Payload equipment and its mass, power and data rate; design loop inputs" / « Équipements de la charge utile, leur masse, puissance et débit ; entrées de la boucle de conception » (and open on Blocks) |
| AOCS | "Pointing budget, actuator sizing, disturbance torques" | "Physics analysis: disturbance torques, wheel momentum margin, pointing estimate; pointing allocations in Budget" / « Analyse physique : couples perturbateurs, marge de moment cinétique des roues, estimation du pointage ; allocations de pointage dans Bilan » |
| Mission analysis & ops | "Orbit trade, eclipse and visibility, ConOps, debris" | "Orbit trade, eclipse over the year (Modes), station visibility (ground segment analysis), ConOps" / « Compromis d’orbite, éclipses sur l’année (Modes), visibilité des stations (analyse du segment sol), ConOps » (debris belongs to Propulsion) |
| Comms & OBDH | "Link budget, data budget, RF band, licensing" | keep; the link budget is the "Link budget, term by term" section of Analyses |
| Thermal | "Hot and cold cases, radiator proposal" | "Hot and cold cases (physics analysis and thermal model), heater and radiator proposals" / « Cas chaud et cas froid (analyse physique et modèle thermique), propositions de réchauffeurs et de radiateur » |
| Propulsion | "ΔV budget, propellant" | "ΔV and propellant when the mission has a manoeuvre; disposal device and debris assessment (Licensing)" / « ΔV et ergols si la mission manœuvre ; dispositif de désorbitation et évaluation des débris (Licences) » |
| Cost & risk | "Cost model, FMECA" | keep |

**P9. Guided licensing tasks list roles the server refuses.** The licensing record is written by
the Team leader and Comms (Propulsion for the disposal part). `w3.lic.remote` lists Payload,
`w4.lic.debris` Mission analysis, `w4.lic.launch` Structures, `w4.lic.export` Systems; each meets a
read-only tab and a 403. I recommend moving those roles to `with` (they contribute, the Team
leader writes), or give each the part it answers for, as Propulsion has.

**P10. A stack can be approved with failed fit checks, and the example is.** The seeded study's
approved stack fails STACK-HEIGHT (706.6 mm used of 328.5 mm) and STACK-ENV, mostly from default
unit envelopes. The physics analysis then reads positions from −0.29 m to +0.28 m in a 0.34 m
envelope, raises AOCS_CG_OFFSET_HIGH, and reports a worst thermal margin of −27 °C with a minimum
of −59 °C. I recommend refusing approval while a fit check fails (or requiring a recorded waiver),
and giving the example's units their real dimensions so the teaching mission shows a stack that fits.

**P11. Suggested mission requirement "The total mission mass shall not exceed [N] kg", method I.**
A mission has no mass, and mass is verified by test (weighing). I recommend offering "The launch
mass of the spacecraft shall not exceed [N] kg", method T, at space-segment level. Related: a
requirement added while inside the spacecraft defaults to level "subsystem"; "system" is the right
default for the spacecraft's own requirements.

**P12. "Allocate the unallocated (+10 %)"** sets each allocation to the current estimate plus
10 %, bottom-up, without regard to the parent's limit. I recommend removing it, or having it
propose a top-down split of the parent's allocation in proportion to the estimates.

**P13. Readiness "Requirements defined" passes when one element has a requirement** while its
detail lists the others as missing. I recommend a pass only when every in-scope element at the level
has one.

**P14. The Earth radius differs between modules.** `physics/orbit.py` uses 6371 km, the seasonal and thermal services
6378.137 km. The period at 590 km is 5779.9 s in Modes energy and 5788.8 s in NUMBERS.yaml and the textbook
(96.48 min). I recommend 6378.137 km throughout, with altitude measured above the equatorial radius.

**P15. The design loop's own budget summary disagrees with the roll-up** (mass 2.08 kg "green",
power "exceeded" on the seeded study, against 3.87 kg and a power budget that closes).
I recommend that, once equipment exists, the design-loop card quote the roll-up and mark its
parametric figures as first estimates.

**P16. Staleness is all or nothing.** Changing one camera's mass marks the ground segment and FMECA
runs stale. It is safe, and it trains people to ignore the flag. I recommend hashing the inputs
each analysis declares in `guide/gating.ts`.

**P17. Any seat can set any allocation** through `POST /elements/{id}/allocations` (no ownership
check; the ledger has one). For the API agent's list.

**P18. "Peak" power is the sum of every unit's peak.** I recommend labelling it "sum of unit
peaks" and taking the simultaneous peak from the worst mode in Modes.

**P19. The link design case is labelled with the wrong case.** `GET …/link-budgets` returns the
downlink design values with `source: "link_case:UL 25 W, spacecraft 600 K"`.

**P20. Short modes show "fail" in the per-mode energy rows** (imaging −17.3 Wh if held a full
orbit) while the duty check passes them. I recommend giving no verdict on a row that is not held for
a full orbit; the sustainable-duty line carries it.

## 5. Tests and commits

The new tests are `tests/test_api/test_budget_levels_api.py` (14 functions) and
`tests/test_physics_logic_audit.py` (19 cases), with one each in `tests/test_services/test_mode_model.py` and `test_rule_engines.py`. Frontend type
check (`npx tsc --noEmit -p .`): clean.

Full `design/tests` run (1228 tests, three workers, on a machine shared with two other test
runs): 1215 passed, 6 skipped, 7 failed. Two of the seven were mine and are corrected and pass
(`test_w1_08_prr_budget_quotes_the_orbit_average` expected the old 5.00 W; the logbook prefill
returned nothing for a tree without segments). Three in `tests/test_level_workbench.py` share
state inside a class and fail only when the workers split the class; the file passes when run
on its own (27 of 27). `test_name_gate_over_the_repository` is the known failure on the word
"flare". `test_seed_builds_s4_quickly_without_errors_or_403` failed on its CPU-time limit
(37 s against 30 s) with the machine at a load of 7 on two cores; under a profiler the code
added by this audit takes about 0.3 s of the seed, so the limit should be checked again on a
quiet machine.

The commits are on `oer-book-design` and are not pushed: `41d7db6` budget levels and roll-up; `ac3d8ab` physics
and the energy basis; `f2fb03f` gate power line, debris item, Systems seat view; `acbb100`
requirement checks; `54bfce2` interface rules by inherited segment; `5de94ff` budget caution
threshold; `21ab9db` and `074acd0` test corrections and older trees without segments; plus the
commits that add and amend this file.

## 6. Not covered

These were read only in passing, with no independent check: the verification matrix and test plan builder,
the CDR rule content (`cdr_rules.yaml`: TM/TC, FDIR, AOCS modes, operations), the cost engine and
reliability model, propulsion sizing, the thermal network's conductances, the licensing documents
and the exporters, the decision log, the weighting and sensitivity arithmetic of Decide, the
electrical and data-bus rules, and the interface rule matrix rule by rule. The textbook was
compared only on the margin ladder and the teaching mission's numbers. The Budget panel change was
type-checked and not looked at in a browser.
