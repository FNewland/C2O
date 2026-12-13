# SpaceCDF verification planning: requirements, matrix and test plan

Written 2026-12-11 for SYS 5186 / GNG 3100, winter 2027. The owner's request, 11 December:

> For verification/validation, we need to add that to the requirements tables in the tool - when a
> requirement is written, we need to define all the places it will be tested and how (design
> inspection, unit test, integration test, systems test, ...) and we could do with a way to build the
> test plan which will integrate requirements into logical groupings and draft out a test plan.

An assessment review found that programme rubric row 1.3, Integration & verification (PLO2), is no
longer assessed anywhere in the course (`design/docs/orbit_north/winter2027/ASSESSMENT_WEIGHTS.md`:
A8 lost it). This feature brings it back into the design weeks: needs and mission requirements in week
2, subsystem requirements in weeks 3 and 4, the test plan in week 5, all of it in the PDR of week 6.

Screenshots of the walk (English and French, 1366 and 1024 px wide), the exported draft test plan and
matrix, and the axe-core results: `spacecdf_verification/`.

## Try it

```
cd design
uvicorn spacecdf_server.app:app --port 8000          # SPACECDF_GUIDED=1 as for the guided weeks
cd frontend && npm install && npm run dev            # http://localhost:5173
```

1. Requirements tab. Add a requirement: the form no longer asks for a method. The row opens its
   verification with a starting suggestion. Press Accept on one line (the choice is logged in the team
   decision log), then Edit entry and write what will be done, the success criterion and the role.
   Press "+ Add a verification entry" for a second check at another level (for example a test in
   orbit). Every row carries a chip: "verification: how?", "Checks: 2", or "not verifiable as written".
2. SMART Check now lists "verifiable: how?" for a requirement nobody has said how to check.
3. V&V (the fifth level in the app bar) opens on **Verification matrix**: filter by level, role,
   method, stage, or "only requirements with gaps"; "Edit its verification" opens the row's editor;
   download CSV, PDF or the files for se_trace.
4. **Test plan**: record the model philosophy with its reason, press "Propose groupings", read the
   campaigns, rename, move entries, split, merge, reorder, set the owner role and dependencies, write
   the plan text; each role in a shared campaign agrees. Download the draft test plan (PDF or
   Markdown) and the files for ait_kit and mfg.
5. The scripted walk does all of it and asserts what a student should see:
   `python3 design/tests/e2e/walk_verification.py --base http://localhost:5173 --api http://localhost:8000 --out /tmp/shots --axe <axe.min.js>`.

## What the V&V tab did before, and what it does now

Before, the V&V view (level 4) had eight sections: Budget Rollup, Requirements (traceability and SMART
status), Review Gates, FMECA, Traceability, Risk Register, BOM, Maturity. Verification lived in two
places:

- the **V&V closure analysis** (Analyses › V&V, and V&V › Traceability, `components/VVPlanPanel.tsx`,
  `services/vv_closure.py`): one generated row per requirement in `verification_items`, its method
  inferred from the requirement's single `verification_method` field or from rules (a threshold gave
  Analysis), closed automatically when an analysis run met the threshold;
- the **AIT panel** (`workbench/AitPanel.tsx`, `services/ait.py`): a default protoflight model
  philosophy and twelve standard tests, matched to requirement codes by keywords, and the verification
  plan document (`services/docx/vp.py`).

The requirement form chose the method in advance (Analysis by default) and a derived requirement
copied its parent's. Nothing distinguished a method a person chose from one the tool filled in.

Now:

- Two sections come first in the V&V view: **Verification matrix** and **Test plan**; the view opens on
  the matrix. The eight older sections are unchanged.
- `verification_items` holds **several entries per requirement**. A person's entry has
  `origin = "person"`; the closure analysis' rows are `generated` (pre-2027 rows have no origin and count
  as generated). Only a person's entries count. The generator never writes over a person's entry, and a
  requirement with one gets no generated row; generated rows still close by analysis as before.
- The **campaigns** of the test plan are rows of `ait_tests`, the same table the AIT panel and the VP
  document read, with five new columns. The AIT panel's proposal (`POST /ait/propose`) still works; its
  tests appear as campaigns that entries can be moved into.
- The requirement's own method fields follow the decided entries (methods, highest level, latest
  close-out review) after every write, and are cleared when no entry is left. The gate checklist
  (SRR-EC-02 and the PDR verification items), the VP document and the older VCD therefore read what
  people decided.

## The model

One **verification entry** (`db/models.py` `VerificationItemRow`; rules in
`services/verification_entries.py`):

| Field | Values |
|---|---|
| method | T test, A analysis, R review of design, I inspection (D is accepted and stored as T, as ECSS counts demonstration as a test) |
| test_kind | for a test, optional: unit test, integration test, system test (the owner's split for software) |
| level | unit, subsystem, spacecraft, system / segment, in orbit |
| stage | development, qualification, acceptance, pre-launch, in-orbit commissioning |
| activity | what will be done, one sentence |
| acceptance_criterion | the success criterion; the editor shows the requirement's measure beside it |
| role | the responsible role (defaults to the writer's active role) |
| item_model | the model or item: design files, BB, EM, flat-sat, QM, PFM, FM, flight |
| facility | facilities or tools |
| status | planned, defined (method, level, stage, what, criterion and role written; set by the server), in progress, done (needs evidence), failed, waived (needs a reason) |
| evidence_ref, waiver_reason | the report, record or run; the reason for the waiver |
| decided_by, decided_at, origin | who wrote or accepted it, when; person or generated |
| campaign_id, phase | the campaign it belongs to; the review it closes at (derived from the stage) |

Vocabulary after ECSS-E-ST-10-02C as D2 §13.2 and V1 §2.1 give it.

**Offers.** A requirement with no entry is offered a starting suggestion from its type and level
(`offers()`): a need gets a check in commissioning and a review of the flow-down; a performance
requirement an analysis on the design and a test on hardware; a regulatory one a review of design and
an inspection of the documents; software unit, integration and system tests; an interface a review
against the ICD and an integration test. If the record already names a method (an import, or the
older form), that is offered instead. An offer is never stored and never counts. Accepting it, changing
it, or discarding it is logged in the team decision log (new kind "verification").

**Complete** means at least one entry or a recorded reason. "It cannot be verified as written" records
a waived entry with no method and the reason: the requirement counts as complete, and the matrix and
the SMART check flag it as a requirement problem to rewrite.

**Gaps** (`gaps()`), each with a severity:

| Gap | Severity | Rule |
|---|---|---|
| no verification yet | stops the PDR line | no entry and no recorded reason |
| not verifiable as written | stops the PDR line | the only record says it cannot be checked |
| must-have with no path | stops the PDR line | a need or mission requirement with priority 1 whose own entries and those of every requirement under it never reach acceptance or in-orbit (owner ruling, 11 December) |
| test with no success criterion | caution | a test without its criterion |
| verified only below its level | caution | every active entry sits below the requirement's level (a spacecraft requirement checked only at unit level) |
| done without evidence, waived without a reason, entry with no role | caution | as named |
| suggestion waiting | information | an offer nobody has answered |

**Roll-up** (`rollup()`): for each requirement, its children with their methods, levels and stages,
how many have verification, and the levels and stages reached anywhere below it. The editor shows it
under the entries ("Requirements under it: 1 of 1 have verification; below it the checks reach:
subsystem, in orbit").

**SMART check.** `validate_smart` gains a "verifiable" line when the caller says what is known:
it fails when nothing says how the requirement will be checked, or when it is recorded as not
verifiable. The requirements screen's SMART Check passes that knowledge (an entry, else a method in the
record).

## The test plan builder

Campaigns (`services/campaigns.py`, database side `services/test_plan_store.py`). **Grouping rules**:

1. Tests, analyses, reviews of design and inspections never share a campaign.
2. A test's kind is read from what will be done, the facility, the model and the criterion: vibration
   and shock; thermal vacuum; RF compatibility and EMC; end-to-end with the ground segment; deployment;
   mass properties and fit check; flat-sat software integration (also any unit or integration test of
   software); calibration; in-orbit commissioning (stage or level in orbit); otherwise a functional test.
3. Same level, same stage, same model: an EM thermal-vacuum test and a PFM one are two campaigns;
   qualification and acceptance are two campaigns until the team merges them.
4. Analyses and reviews are grouped by level and by the review at which they close; inspections by
   level and stage. Waived entries and the "not verifiable" records are left out.

Each proposal says why it was formed ("2 tests at spacecraft level, stage qualification, on the PFM;
2 roles must agree").

**Order**: development work first; then hardware from unit up to system, with qualification before
acceptance before pre-launch on each level; in orbit last. Inside one level and stage, the sequence of
V1 §4.2: functional baseline, flat-sat software, mass properties, deployment, vibration, thermal vacuum,
RF and EMC, end-to-end. **Proposed dependencies**: each test needs the previous test on the same model;
the first test of a model in a stage needs the last test of the stage before; inspections come after
the tests of their stage; analyses and reviews run beside. Once the team sets its own order, new
proposals are appended.

**The team decides**: move entries, split a campaign (the new one depends on the old), merge, rename
(EN and FR names), reorder, owner role, stage, dependencies, objectives, set-up, success criteria,
risks, duration. Any change clears the campaign's agreements. A campaign is **agreed** when every role
with an entry in it, and its owner role, has agreed after its last change; each agreement is logged.
The tool reports order problems (acceptance before qualification on one level, in-orbit before ground
work, a higher level before a lower one) and fixes none. Re-proposing keeps every campaign the team
edited or agreed, and adds new entries to a campaign of the same key.

**Model philosophy** (protoflight, prototype, hybrid) is recorded with its reason as a team decision
(`verification_plans` table, decision log), and quoted in the draft.

**Draft test plan** (EN and FR; PDF and Markdown), marked on every page as a draft for the team to
review, after V1 §2.4: 1 purpose and scope; 2 model philosophy (or "not decided yet"); 3 test flow
(diagram in the team's order, coloured and labelled by stage; order problems listed); 4 one section per
campaign (objectives, requirements it closes, stage and level, model, set-up, success criteria,
responsible role, facilities, risks, what it needs first, agreed by, not yet agreed by; empty parts say
"[TO BE WRITTEN BY THE TEAM]"); 5 requirements-to-test cross-reference; 6 open verification gaps and
entries in no campaign.

## API

Under `/api` (`routers/verification.py`):

```
GET    /requirements/{rid}/verification              entries, offers, roll-up, gaps of one requirement
POST   /requirements/{rid}/verification              {method, test_kind, level, stage, activity, acceptance_criterion,
                                                     role, item_model, facility, status, evidence_ref, waiver_reason,
                                                     notes, offer?}  (offer: the suggestion it started from; logged)
POST   /requirements/{rid}/verification/none         {reason}   cannot be verified as written
POST   /requirements/{rid}/verification/decline      the generated offer discarded (logged)
PATCH  /verification-entries/{id}                    edit (clears the agreements of its campaign)
DELETE /verification-entries/{id}
GET    /studies/{sid}/verification/matrix            ?level=&role=&method=&stage=&gaps=1
GET    /studies/{sid}/verification/summary           counts, per element, per role, complete and alarm ids
GET    /studies/{sid}/verification/export            ?fmt=csv|pdf|se_trace&lang=en|fr
GET    /studies/{sid}/test-plan                      campaigns, entries in none, philosophy, order problems
POST   /studies/{sid}/test-plan/propose
POST   /studies/{sid}/test-plan/campaigns            PATCH|DELETE /test-plan/campaigns/{cid}
POST   /test-plan/campaigns/{cid}/entries            {add, remove}
POST   /test-plan/campaigns/{cid}/split              {entry_ids, name}
POST   /studies/{sid}/test-plan/merge                {ids, name}
POST   /test-plan/campaigns/{cid}/agree              {role} (solo study); the caller's role with roles on
PUT    /studies/{sid}/test-plan/order                {ids}
PUT    /studies/{sid}/test-plan/philosophy           {philosophy, rationale}
GET    /studies/{sid}/test-plan/draft                ?fmt=md|pdf&lang=en|fr
GET    /studies/{sid}/test-plan/handoff              ?tool=ait_kit|mfg
```

Writes: in a study with roles, a person holding a role or the instructor. The seat guard's rule for the
Customer (needs and mission requirements only) applies to verification entries too. A role agrees only
to a campaign it is involved in.

## Exports and hand-offs to the tools

| Output | Format | Read by | Tested |
|---|---|---|---|
| Verification matrix | CSV and PDF (EN, FR), one line per entry, gaps per requirement | people; the PDR pack | API test |
| `se_trace/requirements.yaml` | `c2o.se_trace.requirements/1`: id, text, level (stakeholder and mission → mission, segment → system), parent, method (counted, unwaived), type, verification_level, closes_at (latest stage: CDR or PDR, QR, AR, FRR, IOV), owner, acceptance, verification_model, status (draft, open, open-iov, open-ncr, closed, closed-rfw), note with the gaps | `tools/se_trace` | `load_requirements` and `structure` accept it, parents resolve |
| `se_trace/vcd.yaml` | `c2o.se_trace.vcd/1`: one line per requirement with entries | `tools/se_trace` | `load_vcd` and `rollup` accept it |
| Procedure skeletons | one `c2o.ait_kit.procedure/1` header per test campaign (purpose, requirements with criteria, item under test, set-up, facility, participants, open issues for missing criteria); `card` left for the team | `tools/ait_kit` | the case loader accepts schema and keys |
| AIT schedule | `c2o.mfg.schedule/1`: one activity per campaign in the team's order, predecessors from the dependencies, the team's duration or a typical one marked as an assumption | `tools/mfg` | `run_schedule` passes |
| PDR pack | `documents/Verification_matrix.pdf`, `data/verification_matrix.csv`, `documents/Test_plan_DRAFT.pdf`, `documents/Test_plan_DRAFT.md` (`pack_catalog.py`, products `vcd` and `aiv_plan`, from the PDR) | the PDR report annex | API test |

No tool was edited. The ait_kit procedure needs an operations card to build its step table; the design
weeks write none, so the skeleton names it as the team's next step.

## Where it sits in the course flow

Guided tasks (`frontend/src/guide/tasks.ts`, help in `content.ts`, both languages, Northern Fire and
Ice examples, D1 sections plus the D2, V1 and L1 sections in a new "Also in the series" line):

| Week | Task | Roles | Done when |
|---|---|---|---|
| 2 | Say how each need will be checked | Customer, Systems, Team leader | every need and mission requirement complete (progress from the summary) |
| 3 | Define verification for your requirements | each subsystem role | every requirement of the role's subsystems complete |
| 3 | Spectrum licence and ISED | Comms (with Team leader, Mission analysis) | closed by hand, decision D-1.2-SPECTRUM |
| 3 | Remote sensing licence (RSSSA) | Payload, Team leader | closed by hand, D-1.2-RSSSA |
| 4 | Debris mitigation and the 5-year rule | Propulsion, Mission analysis | closed by hand, D-2.3-DEBRIS |
| 4 | Launch and registration | Team leader, Structures | closed by hand |
| 4 | Controlled goods and export screening | Team leader, Systems (with Payload, Comms, Propulsion) | closed by hand, D-4.1-EXPORT |
| 4 | Give each regulatory requirement its verification | Team leader, Comms, Payload, Propulsion | every requirement of type regulatory complete |
| 5 | Build the test plan and close the gaps | Systems, Team leader, Structures, Thermal, Comms (with every subsystem role) | philosophy recorded, every entry in a campaign, every campaign agreed; D-4.2-TESTS |
| 5 | Close the verification gaps before the PDR | every design role | no requirement with a gap that stops the PDR line; D-4.2-WAIVERS |

Help covers what each method, level and stage means, a micro-example per task (pointing: analysis at
subsystem level, closed-loop test on the flat-sat, check against stars in orbit; ISED earth station
licence: review of the filing plan, inspection of the licences; disposal: lifetime analysis, sail
deployment test), the common mistakes ("tested by analysis", a criterion written after the result,
accepting every suggestion unread, verifying a spacecraft requirement only at unit level), and videos
V-SCDF-27 (new, below), V-DES-12, V-SCDF-21, V-CRS-03.

**Video V-SCDF-27**, "Saying how each requirement will be checked" / « Dire comment chaque exigence
sera vérifiée » (owner ruling, 11 December): storyboard `video/storyboards/V-SCDF-27.yaml`, week 2, 5
minutes, six steps (the chip, the suggestion accepted and completed, several levels and the roll-up,
the matrix and its gaps, the test plan built together, the draft for the PDR), two questions. It
passes `python -m c2ovideo validate`; it is held until a silent take checks the capture, and not
rendered. It is listed in week 2 of `video/course_order.yaml` and under `added:` in
`video/new_video_ids.yaml` (not a WP1 working id). The course pack must add V-SCDF-27 to week 2 of
`course_order_winter2027.yaml`: until then `video/tests/test_order.py::test_course_order_matches_the_winter_2027_schedule` fails on that one id.

The week-4 coverage list ("Look at every part of your subsystem") shows, per element, "Verification
defined: c of n requirements", and per subsystem the requirements with verification defined.

**Regulation (item 5).** The Licensing tab, `licensing_docs.py`, `regulatory.py` and `cgp.py` were not
changed. They already derive the frequency assignments, the disposal analysis, the RSSSA sections, the
debris plan, UN registration and the controlled-goods screening; the Team leader and Comms seats edit
the tab, the Propulsion seat its disposal part. The new tasks send each role there and then to the
Requirements tab to write each obligation as a requirement of type regulatory with its verification
(review of design, analysis, inspection of documents), which the offers suggest.

## Rubric row 1.3 and what a team should have by the PDR

Row 1.3, Integration & verification (PLO2; proposed addition to the SYS 5186 label), is the course's
only row on the right-hand side of the V. With this feature the design weeks produce evidence for it:

| Level of the row | What the tool shows |
|---|---|
| 1 | Methods named on some requirements; no levels or stages; no plan |
| 2 | Every requirement has an entry; tests lack criteria; checks sit only at one level; no campaigns |
| 3 (GNG 3100 target, SYS 5186 baseline) | Every requirement complete; criteria from the measures; roll-up reaches each requirement's level; must-have needs reach acceptance or orbit; campaigns proposed, edited and agreed; model philosophy recorded with a reason |
| 4 | The plan argues its choices: analyses with their validating tests, protoflight risks named, regulatory requirements closed at the right stage, waivers with risk, order problems resolved, the draft corrected by the team |

By the PDR (Monday 22 February) a team should have, in the tool and in its PDR pack:

- every need, mission and subsystem requirement with at least one verification entry or a recorded
  reason, and no line in the matrix that stops the PDR (PDR checklist line PDR-EC-09, must pass);
- the model philosophy recorded with its reason (PDR-EC-10, must pass);
- the campaigns named, ordered and agreed by the roles in each;
- the draft test plan read and corrected by the team (it goes in the report annex);
- each regulatory requirement with its verification.

## What the course pack must add (for the next course-pack revision)

Not applied here: `design/docs/orbit_north/winter2027` belongs to the course pack.

1. **Session plans.**
   - Week 2 (after "Turn needs into mission requirements"): 15 minutes hands-on, "Say how each need
     will be checked": every Customer opens their needs' verification and accepts, changes or discards
     the suggestion, writing the criterion from the measure. Decision: D-4.2-METHODS.
   - Week 3 (after the first sizing): 20 minutes, "Define verification for your requirements", per
     subteam; Systems watches the roll-up of the system requirements. Regulation: the Comms and Payload
     subteams take their licensing task (15 minutes) with the Team leader.
   - Week 4: the coverage review includes the verification column; the Propulsion subteam and Mission
     analysis take the debris task; the Team leader takes launch, registration and export; 10 minutes
     on regulatory requirements and their verification.
   - Week 5 (before "PDR preparation"): 30 minutes, "Build the test plan and close the gaps": Systems
     proposes groupings on the room screen; the class records the model philosophy; each shared
     campaign is read by its roles and agreed; the gaps-only matrix is assigned out. The PDR export
     then carries the matrix and the draft test plan.
2. **PDR brief** (`templates/pdr_brief.*.md`): in the top-level part of the presentation, "the model
   philosophy, the test flow and the verification gaps still open"; in the report, a section "1.x
   Verification: the matrix, the model philosophy and the draft test plan as corrected by the team" and
   in each subsystem section "2.x How each requirement will be verified, and the campaigns the subteam
   is part of"; annex: the matrix (CSV or PDF) and the corrected test plan.
3. **Rubric** (owner ruling, 11 December: row 1.3 sits inside the PDR assessment, A4, with the
   weights recomputed within it; the course-pack revision applies it): add row 1.3 Integration &
   verification (PLO2) to A4's rows
   (`{{rubric:1.2,1.3,3.1,3.2,3.4,2.4,4.4}}` in the PDR brief; `orbit_north_outcomes.yaml` A4 `rubrics`),
   with the level descriptors above. The share per programme outcome then moves some weight from the
   other A4 rows to PLO2; ASSESSMENT_WEIGHTS.md and the outcomes map need recomputing.
4. **OPEN_QUESTIONS Q9 (regulation)**: the new week 3 and 4 tasks give LO 3 a place in the hands-on
   time; the PDR top level already names the licences.

## Tests and measurements

| Test | What | Result |
|---|---|---|
| `design/tests/test_api/test_verification_api.py` | offers logged, several entries and roll-up, must-have path, not verifiable and SMART, status rules, generated rows never replace a person, grouping/order/agreement, edit/split/merge/reorder/philosophy, matrix filters and exports, draft EN/FR, roles, PDR pack, record sync | 12 passed |
| `design/tests/test_verification_logic.py` | offers, gap rules (must-have mission requirements too), filters, grouping rules, order and dependencies, agreement, order problems, se_trace/ait_kit/mfg acceptance, draft model | 14 passed |
| `design/tests/test_guide_verification.py` | tasks per role and week, progress from the summary, help with other volumes, facts | 6 passed |
| `design/tests/test_guide_logic.py` (WP7, unchanged) | still passes with the new tasks and help (writing rules, both languages, book sections, videos) | 23 passed |
| Existing V&V tests (`test_analyses_vv_api.py`, `test_vv_closure.py`, `test_verification_repo.py`, `test_scdf170_verification_fixes.py`, `test_requirements_persistence.py`) | | pass |
| i18n gate (`python -m tools.i18n check`) | 189 new French strings in `fr.u_vv.json` | 0 errors |
| `design/tests/e2e/walk_verification.py` | writing a requirement with two entries; SMART line; the matrix with its gaps and filters; the test plan from 24 entries; philosophy; a shared campaign agreed role by role; the exported draft (PDF pages rendered); guided tasks of weeks 2 and 5 | 14 steps, EN and FR, 1366 and 1024 px |
| axe-core 4 (WCAG 2.0, 2.1, 2.2 A and AA rules) on the requirement editor, the matrix and the test plan builder | | 0 violations |
| `design/scripts/load_verification.py` (load_roles.py's class plus 40 people writing entries, 90 s, 2 CPUs) | class alone: GET team p95 48 ms, pending 97 ms, CPU mean 12 %; with verification: GET team p95 45 ms, pending 103 ms, entry POST p95 406 ms, matrix p95 325 ms, summary p95 196 ms, CPU mean 24 %, max 50 %, no errors on entry writes | no degradation of the class routes |

## Decisions made here, for the owner

- An offer is never stored. Accepting it creates a person's entry and a decision log line; so does
  changing it. The tool never fills a method.
- Campaigns reuse `ait_tests` so the AIT panel and the VP document see them.
- The requirement record's method fields follow the decided entries; the older `rules/verification-defaults/apply`
  route (no screen calls it) would write record methods that the new model shows only as offers.
- "Not verifiable as written" counts as a recorded reason (the requirement is complete) and as a
  requirement problem (SMART fails, the matrix stops the PDR line) until it is rewritten.
- The Customer writes verification on needs and mission requirements only, as for the requirements.
- The V&V view opens on the matrix.

## Owner rulings, 11 December (docs/plan_2027-01/OWNER_RULINGS_2026-12-11.md)

1. **Must-have mission requirements** also need a path to acceptance or in-orbit verification, as
   stakeholder needs do. Applied: `MUST_HAVE_LEVELS` in `services/verification_entries.py`, the gap
   text and its French, the week 2 and week 5 help; test `test_a_must_have_mission_requirement_needs_a_path_too`.
2. **PDR gate checklist**: two must-pass lines, applied in `configs/gate_exit_criteria.yaml` and
   `services/gate_evaluator.py` (evidence from `routers/verification.gate_evidence`):
   - PDR-EC-09 "Does every requirement say how it will be verified, with no gap that stops the PDR?"
     (Fix: the verification matrix);
   - PDR-EC-10 "Is the model philosophy recorded as a team decision?" (Fix: the test plan).
   Questions, evidence texts and Fix labels in English and French; tests
   `test_the_pdr_checklist_reads_the_matrix_and_the_philosophy` and the gate evaluator's own.
3. **Subsystem verification starts in week 3**, as built.
4. **A short video** on the verification screens: V-SCDF-27, above.
5. **Rubric row 1.3 sits inside the PDR assessment (A4)**, with the weights recomputed within it. The
   course-pack revision applies it (section above); this document changes no course-pack file.
