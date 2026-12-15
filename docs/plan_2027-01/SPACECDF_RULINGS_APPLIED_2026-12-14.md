# SpaceCDF: the rulings of 14 December 2026, applied

This note records what was changed in `design/` after the owner's ruling on the three audits of
14 December (`SPACECDF_LOGIC_AUDIT_2026-12-14.md`, `SPACECDF_API_AUDIT_2026-12-14.md`,
`SPACECDF_UI_AUDIT_2026-12-14.md`). The ruling is quoted in `OWNER_RULINGS_2026-12-11.md` under
its date. Paths are relative to `design/` unless they start with another top-level folder; "server"
is `packages/spacecdf-server/src/spacecdf_server/`. Figures for the example mission (Northern Fire
and Ice) come from a fresh S4 seed on a private server on port 8104, with its database and data
folder under `/tmp`. People in tests and walks are invented (`example.org`).

## 1. The rulings, one by one

| Ruling | What was done | Where | Test |
|---|---|---|---|
| Reads between studies stay open | Nothing changed. API audit N1 is closed by the ruling. | | |
| **A.** No sign-in address in an export | The project file replaces every `iap:<address>` id by a placeholder `name:<slug of the name>`, the same one everywhere in the file, empties the address fields of the roster and clears its "verified" mark. A bare sign-in address under `by`, `approved_by` and the like becomes the person's name. The file records this under `privacy`. Gate records now store the person's name (they stored the address). The export context that feeds the review packs, the review report and the logbook exports name people by name. | server `services/project_privacy.py` (new), `services/project_file.py`, `routers/project_io.py`, `routers/gates.py` (`_who`), `services/export_context/__init__.py`, `services/docx/review_report.py`, `logbook/router.py` | `tests/test_api/test_rulings_api.py` (five tests on addresses), `tests/test_api/test_project_file.py` |
| A, import | A file never tells this server an address it did not hold. A placeholder is bound to a person only when exactly one person this server already knows (in a roster of one of its studies, or the person importing) has that name; the id and address then come from this server's own records. An older file with addresses still imports: an address this server already holds for that person is kept, every other sign-in address is removed as an export would remove it, and the answer says how many (`privacy`, and a warning line). | same | `test_import_on_the_same_server_binds_people_it_already_knows`, `test_an_older_file_with_addresses_imports_and_unknown_addresses_are_not_stored` |
| **B.** A failed database write fails the request | `db/element_repo.py`, `db/requirement_repo.py`, `db/study_repo.py` and `seats/store.py` no longer log and return. A failed write raises `PersistenceError`; the application answers 503 with `detail.error = "database_write_failed"`, a message in English and French, `retry: true` and `cache_in_step`. Before raising, the repository puts the touched cache entries back to what the database holds (elements, links, allocations by row; the requirement cache and the team document are dropped and reloaded; the study is re-read). A row it could not re-read is remembered and retried before the next write. A refused value (integrity or data error) keeps its own answer. | server `db/errors.py` (new), the four repositories, `app.py` | `test_a_failed_element_write_answers_503_and_the_cache_stays_in_step`, `test_requirement_study_and_team_writes_fail_visibly`, `test_memory_only_mode_keeps_the_old_behaviour` |
| B, start-up | If the database cannot be opened the server refuses to start and says why, with the three things to check. `SPACECDF_MEMORY_ONLY=1` asks for a server without a database by name (a demo); in that mode a failed write keeps the old behaviour. The test suite did not need the setting. | server `app.py` (`lifespan`) | `test_the_server_refuses_to_start_without_its_database` |
| B, frontend | The shared error helper words the 503 in one sentence in both languages, and the fetch layer shows it as a toast whatever panel sent the write. A `{en, fr}` message from the server is now shown in the UI language. | `frontend/src/workbench/apiError.ts`, `frontend/src/seats/api.ts` | `tests/test_rulings_frontend.py::test_a_failed_write_is_worded_in_plain_language_in_both_languages`; browser walk check 5 |
| **P1** One "mass with margins" | Estimate, maturity margins, harness allowance (5 % of the mass with maturity margins, less the harness and cable units already in the tree, never below zero), then the system margin. The roll-up's `with_system_margin_kg` and `total_dry_kg` are that one number; the gate lines, MP-MASS-01, CDS-MASS, the Budget tab, the review pack and the master budget workbook quote it. PDR-EC-07 keeps its own arithmetic (sum of the allocations with the system margin) and now says "allocations" in its text. | server `services/margin_policy.py`, `services/rollup.py`, `services/gate_evaluator.py`, `services/cds_checks.py`, `services/gate_checks.py`, `routers/rules.py`; `packages/spacecdf-agents/.../docs/study_pack.py`, `master_budget.py`; `frontend/src/workbench/BudgetPanel.tsx` | `tests/test_services/test_rulings_margins.py` (P1 tests) |
| **P2** Ladder or study hold, whichever is larger | `margin_policy.applied_system_margin` is read by the gate lines (mass and power), MP-MASS-01, MP-PWR-01, the Modes energy balance, the Budget tab and the margin-ladder route. A line under a hold says "study hold, ladder 10%". | same, plus `routers/modes.py`, `routers/gates.py`, `routers/elements.py`, `services/key_numbers.py`, `services/sensitivity.py` | `test_pdr_ec_03_uses_the_study_hold_and_says_so`, `test_mp_mass_01_and_the_roll_up_apply_the_hold` |
| **P3** MDR-EC-07 and MDR-EC-08 | MDR-EC-07 passes at a mass margin of zero or more (and power of zero or more). Between -10 % and zero it fails with "The concept does not close yet"; below that it fails with the plain figures. MDR-EC-08 passes at cost up to the target, with no allowance. | server `services/gate_evaluator.py`, `configs/gate_exit_criteria.yaml` (evidence text) | `test_mdr_ec_07_passes_at_zero_margin_or_better`, `test_mdr_ec_08_has_no_allowance_above_the_target` |
| **P4** Simulation energy basis | When the array figure is an orbit average, the simulation's power while sunlit is figure / (1 - eclipse fraction), reduced only in a mode whose pointing is worse than nadir. The run records `sa_power_basis` and `sa_power_sunlit_w`. A sun-pointed figure is read as before (see section 6). | server `services/mission_simulation.py`, `services/conops_executor.py` | `tests/test_services/test_mission_simulation.py`; seed figures in section 3 |
| **P5** Budget › Data | The tab shows the daily closure in MB per day (capacity, housekeeping, science, margin, required margin) from `services/data_budget.py`. The rate table stays below it, named as inputs. `GET /elements/{id}/budget/data` carries `daily_closure` and `rate_view: "inputs"`. | server `routers/elements.py`; `frontend/src/workbench/BudgetPanel.tsx` | `test_budget_data_carries_the_daily_closure_or_says_it_is_not_computed`; browser walk check 3 |
| **P7** Tabs by level and segment | One table on the server, read by the frontend (section 2). | server `services/tab_levels.py` (new), `routers/elements.py`; `frontend/src/workbench/tabLevels.ts` (new), `LevelWorkbench.tsx`, `VVPanel.tsx` | `tests/test_api/test_tab_levels.py` (8 tests); browser walk check 1 |
| **P8** Seat focus text | Replaced with the approved EN/FR text for Payload (which now opens on Blocks), AOCS, Mission analysis, Thermal and Propulsion. | `configs/seats.yaml` | `test_the_seat_focus_text_names_only_what_the_tool_has` |
| **P9** Licensing tasks | `w3.lic.remote`: Team leader, with Payload and Comms. `w4.lic.debris`: Propulsion, with Mission analysis and the Team leader. `w4.lic.launch`: Team leader, with Structures, Systems and Mission analysis. `w4.lic.export`: Team leader, with Systems, Payload, Comms and Propulsion. | `frontend/src/guide/tasks.ts` | `test_licensing_tasks_are_owned_by_roles_the_server_lets_write`, `tests/test_guide_verification.py` |
| **P10** Stack approval | Approval of a layout with failed fit checks is refused (409 `fit_checks_failed`, the failed checks listed, EN/FR) unless the request carries a reason of a sentence or more. The waiver (who, when, why, which checks) is stored on the approved layout, logged in the seat events, shown in the stack builder and printed in the review pack beside the mass budget. The example mission's units have stated dimensions and its column fits (section 3). | server `routers/stack.py`, `services/stack_builder.py`, `services/export_context/sections/rollup.py`; `study_pack.py`; `frontend/src/spacecraft/stack/`; `tests/fixtures/nfi/equipment.yaml`, `seed.py`; `configs/examples/nfi/project.json` (regenerated) | three stack tests in `test_rulings_api.py`; browser walk check 4 |
| **P11** | "The launch mass of the spacecraft shall not exceed [N] kg", method T, offered at segment level; the mission-level mass suggestion is gone; the other suggested mass requirements are method T. A requirement added inside the spacecraft defaults to level "system". | `frontend/src/workbench/suggestedReqs.ts`, `RequirementsPanel.tsx` | `test_suggested_mass_requirement_is_the_spacecraft_launch_mass_by_test` |
| **P13** | "Requirements defined" is met only when every in-scope element at the level has a requirement (server and the browser fallback). | server `services/readiness.py`; `frontend/src/workbench/ReadinessChecklist.tsx` | `test_readiness_items_name_tabs_offered_everywhere_and_p13` |
| **P14** | One constant, 6378.137 km, in `spacecdf_common/physics/constants.py`, used by 8 physics modules and 14 services; the two frontend copies follow. | see the commit | `test_one_earth_radius_everywhere` |
| **P15** | The design-loop card quotes the roll-up once the tree holds equipment and calls its own figures parametric first estimates; the run summary carries `budgets_basis` and `rollup`. | server `routers/design.py`; `frontend/src/workbench/DesignLoopResults.tsx` | type check; seen in the browser |
| **P18** | "Peak" is now "Sum of unit peaks" (column "Unit peak (W)"); the simultaneous peak is the worst mode of the Modes tab, shown beside it (`rollup.power.worst_mode_w`). | server `services/rollup.py`; `BudgetPanel.tsx` | `test_the_roll_up_names_the_worst_mode_as_the_simultaneous_peak`; browser walk check 3 |
| **P19** | An uplink design case no longer writes `source`; `GET …/link-budgets` answers `downlink_source` and `uplink_source` from the cases themselves and corrects the label of an older study on read. Nothing new is stored on the study. | server `routers/link_budgets.py` | `test_each_link_direction_names_its_own_design_case` |
| **P20** | A mode that is not held for a full orbit gets no verdict in its row (`status: not_evaluated`, with `if_held_full_orbit` kept for the reader); the panel shows "Short mode only" in a neutral tone. | server `services/mode_model.py`; `frontend/src/modes/ModesPanel.tsx` | `test_a_short_mode_row_gives_no_verdict` |

### Plain bugs carried over from the UI and API reports

| Bug | What was done | Test |
|---|---|---|
| Logbook footer under the course hold | The API answers `held_until`; the footer reads "kept on the server until the end of the course on …, then deleted on …" (EN/FR), in the panel and in the Markdown and HTML exports. Past the hold the old sentence applies. | `test_the_logbook_footer_under_the_course_hold_says_what_happens` |
| "SoC 0 %" and "Data 0 %" in alarm on a new study | A state of charge simulated on an assumed battery or array, and a data return with nothing generated, show "not computed" in a neutral tone. The run summary says which inputs were assumed. | `test_small_carry_overs` (source level) |
| "Inputs needed" against "stale" | One behaviour: an input that was confirmed and has changed since leaves the last result on screen marked stale; the button reads "Confirm changed inputs". An input never defined by a person still withholds the numbers. | `test_a_changed_input_leaves_the_last_result_on_screen_as_stale` |
| Power "not applicable" reason | Power and delta-v no longer cite the launch capacity (server reason and the panel's level note, EN/FR). | `test_the_power_reason_does_not_cite_the_launch_capacity` |
| `docx/conops.py` French "kind" twice | The scenario table has its own key (`Type`); the mode table keeps `Nature`. | `test_conops_french_labels_keep_type_for_scenarios_and_nature_for_modes` |
| `thermal_network.py` unused `q_rad` | The result was right: the solver uses the linearised form, which reproduces the closed form for a radiating node (checked to 0.5 K). The dead lines are removed. | `test_steady_state_radiator_matches_the_closed_form` |
| `mass.py` unused `dry_margin` | Dead variable removed; no result depended on it. | compile |
| `lastChange.ts` notes a no-op repeat | The server marks a repeat that changed nothing with the header `X-C2O-Unchanged: 1` (one small ASGI layer, `routers/_locking.py`); the observer skips it. | `test_a_repeat_of_what_is_already_so_is_marked_unchanged`, `test_an_unchanged_repeat_is_not_noted_as_a_change` |
| `ExportsPanel` | Not imported anywhere: removed. | `test_small_carry_overs` |
| Typed name in the access log | The browser connects to `/ws/study/{id}?client_id=…` and sends `{"type": "hello", "name": …}`; presence and the contributor list follow the hello. `?name=` is still read from an older client. | `test_the_study_socket_takes_the_name_after_connect` |
| `budgetLevels.ts` (commit ab513d3) | Checked in a browser in both languages (walk check 2: mission and ground segment read "not here" / « sans objet ici » on every block, the spacecraft's blocks are editable, the proposal form offers none of the mission, ground, launch or user blocks). The element list now carries `spacecraft_resources` from the server's rule and the frontend reads it; the mirrored rule is only the fallback for an older server. | `test_budget_data_carries_the_daily_closure…` (the field), walk check 2 and 7 |

## 2. Activity tabs by level and segment (P7)

The table is `services/tab_levels.py` (`TABLE`). `GET /api/studies/{id}/tab-levels?element_id=`
answers every tab with `applicable`; a tab that is not offered comes with its reason in English
and French and with the element where it is offered (`open_at`, with the path for the
breadcrumb). `GET /api/tab-levels` answers the whole table.

| Tab | Mission | Space segment, spacecraft, subsystem, equipment | Ground segment and below | Launch segment and below | User segment | Operations |
|---|---|---|---|---|---|---|
| Blocks | yes | yes | yes | yes | yes | yes |
| Spacecraft | no | yes | no | no | no | no |
| Modes | no | yes | no | no | no | no |
| Budget | yes (cost, data) | yes | yes (cost, data) | yes (cost) | yes (cost, data) | yes (cost, data) |
| Requirements | yes | yes | yes | yes | yes | yes |
| Functions | yes | yes | no | no | no | no |
| Interfaces | yes | yes | yes | yes | yes | yes |
| Electrical | no | yes | no | no | no | no |
| Data | no | yes | no | no | no | no |
| ICD | no | yes | yes | yes | no | no |
| TM/TC | no | yes | no | no | no | no |
| FDIR | no | yes | no | no | no | no |
| AOCS modes | no | yes | no | no | no | no |
| Operations | yes | yes | yes | no | yes | yes |
| Traceability | yes | yes | no | no | yes | yes |
| Decide | yes | yes | yes | yes | no | no |
| Analyses | yes | yes | yes | no | no | no |
| Licensing | yes | yes | yes | yes | no | no |
| Diagrams | yes | yes | yes | no | no | no |

How it behaves:

- A tab that is not offered leaves the tab row. A button "N tabs not offered here" opens a list
  with the reason for each, a button "Open it on <spacecraft>" or "Open it at mission level", and
  "Open it here", which shows the tab on this element for the rest of the visit. Nothing is
  deleted and the server refuses nothing on this table, so whatever a team recorded on an element
  before the rule can still be read there.
- "Show everything" and "Show all" bring back the tabs offered at the place, as before.
- An older tree whose root is the spacecraft itself is in the space row, as for budgets; an unknown
  segment value is read as space, so no study loses a tab over a label.
- Guided tasks: `w2.modes` and `w3.ma.energy` opened Modes at mission level and now open it on the
  spacecraft; `w4.ma.ops` no longer lists Modes on the ground segment. A test runs every task
  against the table.
- Seats: every opening view of `seats.yaml` is a tab offered where the seat opens. The seat's own
  tab list is cut by the table at each place.
- Readiness: each item names its tab (Blocks, Requirements, Interfaces, Budget); all four are offered
  at every place, and a test checks it at mission, ground segment and spacecraft.
- Gates: a Fix button now goes to the element where its tab is offered (FDIR, AOCS modes and TM/TC
  from the mission level went nowhere before).

## 3. Numbers that changed for the example mission

The working below was done by a separate script that reads the fixture's equipment list and
imports no SpaceCDF code.

- With maturity margins: 4.172 kg (estimate 3.871 kg). Harness allowance 5 % = 0.209 kg. Harness
  already modelled, with its maturity margins: power harness 0.084, payload harness 0.060, RF
  cables 0.021, PC/104 connector set 0.016, in all 0.181 kg. Still to add: 0.028 kg. Nominal dry
  mass 4.199 kg.
- MDR, PRR: 4.199 × 1.20 = 5.039 kg of 6.00 kg; margin (6 - 5.039) / 6 = 16.0 %.
- SRR, PDR: ladder 10 %, study hold 20 % through PDR, so 20 %: 5.039 kg. Power 4.562 × 1.20 = 5.47 W.
- CDR: ladder 5 %, past the hold: 4.199 × 1.05 = 4.409 kg; power 4.562 × 1.05 = 4.79 W.
- Period at 590 km with 6378.137 km: 5788.8 s (96.48 min); with 6371 km it was 5779.9 s.
- Simulation, 4.11 W load, nadir: generated 12.2 W × 5788.8 s = 19.62 Wh per orbit, load 6.61 Wh,
  balance +13.01 Wh. Read as power while sunlit it was 12.2 × 0.632 × 1.6055 h - 6.60 = +5.78 Wh.
- Gravity-gradient torque, worst case, 1.5 n² (Imax - Imin) = 1.5 × 1.178e-6 × (0.0350 - 0.0145)
  = 3.62e-8 N·m.

SpaceCDF gives the same figures in each case (5.039 kg, 16 %, 4.409 kg, 5.47 W, 4.79 W, 5788.8 s,
+13.011 Wh, 3.62e-8 N·m).

| Quantity | Old | New | Cause | Quoted in |
|---|---|---|---|---|
| Mass with margins at MDR and PRR (`with_system_margin_kg`) | 5.006 kg (5.01) | 5.039 kg (5.04) | P1 | `tests/fixtures/nfi/NUMBERS.yaml` (2 places) and `budgets.yaml` totals, updated; `requirements.yaml` rationale of the PDR mass requirement and `risks.yaml` line 567, updated; `docs/dev/DESIGN_SCRIPT_V2.md` line 354 and `docs/dev/W0_SEAMS.md` lines 241 and 564, not edited |
| Margin to the 6 kg limit | 0.994 kg | 0.961 kg | P1 | `NUMBERS.yaml`, `budgets.yaml`, `test_w3a_platform.py`, updated |
| MP-MASS-01 and the Budget tab's limit line | 5.26 kg | 5.04 kg | P1 (the allowance was counted on top of modelled harness) | nowhere in fixtures, course pack or storyboards |
| MDR-EC-07 mass margin | 17 % | 16 % | P1 | gate screen only |
| PRR-EC-05 mass line | 4.17 kg + 20 % = 5.01 kg | 4.20 kg + 20 % = 5.04 kg | P1 | gate screen only |
| SRR-EC-06, PDR-EC-03 | 4.59 kg and 5.02 W (10 %) | 5.04 kg and 5.47 W (20 %, study hold) | P1, P2 | gate screen only |
| CDR-EC-10 | 4.38 kg | 4.41 kg | P1 | gate screen only |
| Roll-up at PDR, `total_dry_kg` | 4.818 kg | 5.039 kg | P1, P2 | none |
| Simulation energy balance per orbit | +5.77 Wh | +13.01 Wh | P4 (and 0.04 Wh from P14) | none found in fixtures, course pack, storyboards or books; a comment in `mission_simulation.py` |
| Orbit period at 590 km in Modes and the simulation | 5779.9 s | 5788.8 s | P14 | already 5788.8 s (96.48 min) in `NUMBERS.yaml` and the textbook |
| Modes operational orbit: generated, needed, balance, depth of discharge | 19.32 Wh, 9.09 Wh, +10.23 Wh, 6.39 % | 19.35 Wh, 9.11 Wh, +10.24 Wh, 6.40 % | P14 | none found |
| Usable contact per day | 106.8 min | 106.9 min | P14 | `NUMBERS.yaml`, updated with a note; `hk_sids.yaml` line 565, not edited (a comment value) |
| Daily downlink capacity | 25.26 MB | 25.27 MB | P14 | `NUMBERS.yaml`, `budgets.yaml`, `hk_sids.yaml`, `requirements.yaml` line 7081: left at 25.26, inside the tests' tolerance |
| Stack column | 706.6 mm of 328.5 mm, STACK-HEIGHT fail | 293.6 mm of 328.5 mm, pass | P10 | `docs/dev/RECORDING_NOTES.md` line 136, not edited. `NUMBERS.yaml` already says 295 of 328 mm |
| Failed stack checks | HEIGHT, ENV, PROTR, COLL, COG | ENV, PROTR (waived with a reason) | P10 | `RECORDING_NOTES.md` line 136 |
| Centre of gravity offset along the rails | 11.73 cm (limit 7) | 0.74 cm | P10 | `RECORDING_NOTES.md` line 136 ("11.7 cm") |
| Centre of pressure to centre of gravity | 0.117 m | 0.007 m | P10 | none |
| Inertia Ixx, Iyy | 0.115, 0.124 kg·m² | 0.025, 0.035 kg·m² | P10 | none |
| Gravity-gradient torque | 1.95e-7 N·m | 3.62e-8 N·m | P10 | the logic audit's table only |
| Total disturbance torque | 3.03e-7 N·m | 2.33e-7 N·m | P10 | none |
| Wheel momentum margin | 471 % | 642 % | P10 | none |
| Pointing estimate | 0.0134° | 0.0108° | P10 | none |
| Thermal worst margin, minimum temperature | -27.0 °C, -59.3 °C | unchanged | | The audit tied these to the stack positions; they do not move with them (section 6) |
| Link design case label | `link_case:UL 25 W, spacecraft 600 K` on the downlink values | `link_case:DL Yellowknife 1 W rural (300 K)`; the uplink case under `uplink_source` | P19 | none |

The published textbook sources (`books/D1-…`, `books/O1-…`) were searched for each old value and for
the example's mass and energy figures: nothing there quotes a figure that changed. The course pack
(`docs/orbit_north/winter2027/`) and the storyboards (`video/storyboards/`) quote none of them
either. No narration was edited.

The example's dimensions (in `tests/fixtures/nfi/equipment.yaml`, key `stack`, with the basis of
each): the optical bench is one payload bay of 96 × 96 × 90 mm (team estimate) that houses both
cameras side by side at their knowledge-base envelopes; the A3200 sits in its slot of the P60 dock
(65 × 40 × 7.1 mm, supplier datasheet); the deorbit timer is one PC/104-format board of 15 mm (team
estimate); the payload harness is distributed mass and the custom filter is part of its camera,
as the knowledge-base parts of those kinds are. The stack builder gained two small things to hold
this: an element can state its mount class, and it can say it is housed in another unit. The
supplier parts keep their knowledge-base envelopes, which is why STACK-ENV and STACK-PROTR still
fail on the body panels, the sun sensor and the antenna; the seed approves the stack with a waiver
that says so. `video/c2ovideo/nfi_seed.py` sets no dimensions: it runs the same fixture.

## 4. Storyboards

### Role videos held for the owner's voice (P8)

The sentence that no longer matches is the last sentence of scene `owns` in each. Proposed text:

| Storyboard | Now says | Proposed EN | Proposed FR |
|---|---|---|---|
| `V-SEAT-04` (Payload) | "In SpaceCDF the role opens on the spacecraft view with the analyses: payload sizing, the imager catalogue and the data rate." | "In SpaceCDF the role opens on the spacecraft's blocks, where you enter the payload equipment with its mass, power and data rate. Those numbers feed the design loop." | « Dans SpaceCDF, le rôle s’ouvre sur les blocs du satellite, où vous saisissez les équipements de la charge utile avec leur masse, leur puissance et leur débit. Ces valeurs alimentent la boucle de conception. » |
| `V-SEAT-06` (AOCS) | "…with the analyses: the pointing budget, actuator sizing and the disturbance torques." | "In SpaceCDF the role opens on the spacecraft view with the physics analysis, which gives the disturbance torques, the momentum margin of the wheels and a pointing estimate. Pointing allocations are kept in the Budget tab." | « Dans SpaceCDF, le rôle s’ouvre sur la vue du satellite avec l’analyse physique, qui donne les couples perturbateurs, la marge de moment cinétique des roues et une estimation du pointage. Les allocations de pointage se tiennent dans l’onglet Bilans. » |
| `V-SEAT-06`, scene `pointing` | "You turn those into a pointing budget: each source of error … gets a share of the total, and the sum must stay inside the requirement with margin." | The method is right and the tool has no pointing-budget table. Proposed last sentence: "You record each share as a pointing allocation in the Budget tab, and the physics analysis gives an estimate to compare with the total." | « Vous consignez chaque part comme une allocation de pointage dans l’onglet Bilans, et l’analyse physique donne une estimation à comparer au total. » |
| `V-SEAT-08` (Thermal) | "…with the analyses: the hot case, the cold case, and the radiator proposal." | "In SpaceCDF the role opens on the spacecraft view with the physics analysis and the thermal model, which give the hot case and the cold case, and with the heater and radiator proposals." | « Dans SpaceCDF, le rôle s’ouvre sur la vue du satellite avec l’analyse physique et le modèle thermique, qui donnent le cas chaud et le cas froid, et avec les propositions de réchauffeurs et de radiateur. » |
| `V-SEAT-09` (Structures) | "Structures and configuration owns the mass budget, the envelope … and where each unit sits." | The opening view is unchanged and matches. Two points to weigh: the stack builder now refuses approval while a fit check fails unless a waiver is recorded, which scene `cds` could say in one sentence: "The stack cannot be approved while a fit check fails, unless you record why it is accepted as it is." | « L’agencement ne peut pas être approuvé tant qu’un contrôle d’aménagement échoue, sauf si vous consignez pourquoi il est accepté en l’état. » |
| `V-SEAT-10` (Propulsion) | "In SpaceCDF the role opens on the spacecraft view with the delta-v budget and the propellant." | "In SpaceCDF the role opens on the spacecraft view with the analyses. Delta-v and propellant matter when the mission has a manoeuvre; the disposal device and the debris assessment are in the Licensing tab." | « Dans SpaceCDF, le rôle s’ouvre sur la vue du satellite avec les analyses. Le delta-v et les ergols comptent quand la mission manœuvre ; le dispositif de désorbitation et l’évaluation des débris se trouvent dans l’onglet Licences. » |
| `V-SEAT-10`, scene `budget` | "The delta-v budget lists every manoeuvre with its velocity change …" | The reasoning stands. The tool has no delta-v budget tab: the design loop lists the delta-v figures (Analyses, design loop, "Delta-v and propulsion"). A closing sentence would place it: "In the tool these figures are in the design loop results." | « Dans l’outil, ces valeurs figurent dans les résultats de la boucle de conception. » |

### Other storyboards to check at the next capture

- `V-SCDF-02`, scene `power`: the narration says "the peak power, which sizes the power
  distribution". The screen now reads "Sum of unit peaks" and shows the simultaneous peak of the
  worst mode beside it (P18). The sentence is still true of the worst mode; the on-screen label it
  points at has changed.
- A capture step that clicks a spacecraft tab while the workbench is at mission level will not
  find the tab any more (P7). A scan of the step lists (level tracked from the level tabs, so only
  a pointer) names these: `V-SCDF-02` (Modes), `V-SCDF-05` (ICD), `V-SCDF-13` (TM/TC), `V-SCDF-19`
  (Modes, twice), `V-SCDF-20` (Spacecraft, Electrical, Data, ICD, FDIR, AOCS modes), `V-SCDF-23`
  (ICD), `V-SEAT-02` (Spacecraft), `V-SEAT-03` and `V-SEAT-05` (Modes), `V-SEAT-07` (Data, Modes,
  TM/TC). Each needs a step that opens the spacecraft first, or is already there through its seat.
  `python -m c2ovideo validate` checks the files and does not run a capture, so it does not see this.
- Stack scenes: the Approve button reads "Approve with a waiver…" while a fit check fails.

## 5. Exports searched for addresses

A study was worked on by two invented people signed in through the proxy header (seats claimed, a
decision recorded, a gate review started), then every exporter was fetched and searched.

| Export | Sign-in addresses before | After |
|---|---|---|
| Project file | in the roster, every seat holding, the seat events, pending changes, the decision log and the exporter's logbook entries | none |
| Decision log (PDF, JSON, CSV, Markdown) | none (it prints names) | none |
| Logbook export (Markdown, HTML) | the owner's own address in the "Person" row and the page title | the owner's name |
| Review pack, MDR | none | none |
| Review pack, PDR (EN and FR) | one, in `documents/Previous_review_report.docx` (the gate history's "By") | none; gate records now store the name |
| Gate review report | none in the probe; the same field as above | none |
| Export context | one (gate history) | none |

Two things remain by design. The in-app views of the signed-in class (`/team`, the seat events)
still show who is who by address, since that is how a person is known behind the proxy and reads
stay open by the ruling. And the licensing record holds contact addresses that a team types as
study content (`contact_email`, and the `email` of the operations contact); the example carries
two placeholders at `example.org`. They are mission data, a save and load keeps them, and the
project file therefore still contains them. Searching the example's project file for "@" finds 8:
those two, and 6 stack tile ids of the form `<element id>@<face>`. If the contact addresses
should be left out too, that is one more key list in `project_privacy.py`.

## 6. Not done, and why

- **P6** (cost contingency by phase) is not in the list of approved items of the brief; untouched.
- **P12** ("Allocate the unallocated (+10 %)") offers two remedies, removal or a top-down split.
  Left as it is for the owner to choose.
- **P16** (staleness per analysis) needs each analysis to declare its inputs on the server and a
  hash of that subset; it is a design change with its own test surface, so it is left for a
  separate pass.
- **P4, sun-pointed figures.** The simulation now agrees with Modes when the array figure is an
  orbit average (the example's case, the one the audit found). When the figure is a sun-pointed
  panel power, Modes applies the attitude factor (0.65 at nadir) and the simulation does not. This
  was so before; changing it would move the simulation result of every study sized by the design
  loop, and the audit did not ask for it.
- **Thermal margin of the example** stays at -27.0 °C with a minimum of -59.3 °C after the stack
  was corrected, so the stack positions were not its cause. The physics analysis raises
  THERMAL_OUT_OF_RANGE on eleven nodes. This needs a look at the thermal inputs of the example.
- **The simulation of the example stays in Commissioning** for its 15 orbits (the executor starts
  in the first mode of the list and the example's schedule does not move it). Seen while checking
  P4; not changed.
- **Session socket.** `/ws/session/{id}` of the older session view still takes `display_name` in
  its URL. The study socket, which the workbench uses, is fixed.
- **Ladder-only callers left.** `mode_model.equipment_budgets` and `consistency_engine` take a gate
  and no study, so they still read the ladder step alone.
- **Docs that quote old figures** (`docs/dev/DESIGN_SCRIPT_V2.md`, `W0_SEAMS.md`,
  `RECORDING_NOTES.md`) are records of earlier runs and were left as written; they are listed in
  section 3.
- **Requirement text of the example.** The PDR mass requirement of the fixture defines the margined
  mass without the harness allowance ("plus a 20 % system margin applied to that margined mass").
  Its rationale now quotes 5.04 kg; the requirement sentence itself was left for the owner.

## 7. Verification

- New tests: `tests/test_services/test_rulings_margins.py` (21), `tests/test_api/test_tab_levels.py`
  (8), `tests/test_api/test_rulings_api.py` (17), `tests/test_rulings_frontend.py` (9). Tests that
  encoded the old rules were updated and say why in a comment (`test_wp0_basics.py`,
  `test_w0_seams.py`, `test_margin_ladder.py`, `test_gate_profiles_api.py`,
  `test_guide_verification.py`, `test_mission_definition_frontend.py`, `test_mission_simulation.py`,
  `test_project_file.py`, `test_w3a_platform.py`).
- Browser walk, `tests/e2e_audit/walk_rulings.py`, Chromium at 1366 × 768, English and French:
  60 of 60 checks, no stray server error and no uncaught page error. It covers the tabs at
  mission, space segment, spacecraft, subsystem and ground station; "Open it here" and "Open it on
  the spacecraft"; Blocks and the proposal form; Budget (one mass figure, sum of unit peaks, daily
  data closure); stack approval refused without a waiver and accepted with one; a database whose
  write lock is held by another process (503 after the 30 s wait, the toast in plain words, the
  element unchanged, the next write accepted); the project file searched for "@".
- The final runs of the suites are in the hand-over note of the session that made this change.
