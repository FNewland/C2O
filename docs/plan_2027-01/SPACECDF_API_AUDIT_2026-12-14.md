# SpaceCDF server API audit, 14 December 2026

Scope: `design/packages/` (routers, service plumbing, persistence, websockets) for a class of
10 to 40 students on the tool at once from 11 January 2027, several people per role, EN and FR.
The engineering formulas, gate thresholds and budget-level rules belong to the logic audit
(`SPACECDF_LOGIC_AUDIT_2026-12-14.md`) and the browser walk owns `design/frontend/`; doubts in
those areas are listed at the end for their owners.

Everything marked *run* below was reproduced by a test or a probe in this session; *read* means
inferred from the code without a run.

## How the API was exercised

The app's own route table gives 649 HTTP routes and 2 websockets (FastAPI 0.165 nests included
routers, so the table is walked through `_IncludedRouter.original_router`). Tests drive the app
in-process (`httpx.ASGITransport`, a throw-away SQLite file per test, `tests/test_api/conftest.py`).
A server was also started on port 8103 with its own database and data directory under `/tmp`,
with `SPACECDF_GUIDED=1`, an instructor list and an unreachable `SPACECDF_REGISTRY_URL`.

New tests, all under `design/tests/test_api/`:

| File | What it holds |
|---|---|
| `test_api_audit_no_5xx.py` | every route, one test per router module: real ids with an empty body, unknown ids, a list body, a body of wrong types, a body that is not JSON; fails on any 5xx (501/503 from services switched off by configuration excepted). Also wrong types in free-form bodies (422) and the partial bulk edit. |
| `test_api_audit_locking.py` | the locking rule on elements, interfaces, functions, exchange items, CDR rows, licensing and trades; two same-version edits at once |
| `test_api_audit_guard.py` | rows named by their own id in another study, Observer, frozen study, review snapshot, decision records |
| `test_api_audit_concurrency.py` | 30 people on one study (`AUDIT_CLASS=40` for 40), parallel analysis runs, restart reload |
| `test_api_audit_websocket.py` | what a second browser hears, nothing across studies, session socket, a dead connection |

Before this audit 494 of the 649 HTTP routes were named by at least one test; the no-5xx test now
calls all of them. The route table at the end has one row per route.

## The locking rule now in force

Written once in `routers/_locking.py` and used by every write that takes a version:

* `version` is optional. A write without it applies to the object as it is (last writer wins).
* A stale write that asks for what is already so (a second click on Accept, two people accepting
  the same suggestion) answers 200 with the current object and changes nothing.
* A stale write that would change something answers 409 with
  `{"error": "version_conflict", "code": "version_conflict", "message": {"en", "fr"}, "your_version", "current_version", "current_state"}`,
  plus `last_change` on elements. Trades keep `code: "stale"` and `current` for their older readers;
  their `error` is `version_conflict` like the rest.
* The check and the change run under one lock per object, so two requests with one version cannot
  both pass the check while the first is still awaiting its save.

Routes under the rule: `PATCH /api/elements/{id}`, `PATCH /api/interfaces/{id}`,
`PATCH /api/studies/{sid}/interfaces/{id}`, `PATCH /api/functions/{id}`,
`PATCH /api/functional-exchanges/{id}`, `PATCH /api/exchange-items/{id}`,
`PATCH /api/studies/{sid}/cdr/{kind}/{row}`, `PATCH /api/studies/{sid}/electrical/{kind}/{row}`,
`PUT /api/lifecycle/licensing/{sid}`, `PUT /api/studies/{sid}/stack/proposal` (`base_version`),
`PUT /api/studies/{sid}/trades/{tid}`. Elements and functions required a version before; they now
accept a write without one, as the other nine always did. No other write route takes a version:
requirements, modes, allocations, the ledger, schedule, cost, AIT, MOEs, assumptions, thermal model
and the rest are last-writer-wins (requirements refuse a duplicate code with 409).

## Faults

Severity: **A** data lost or wrong; **B** a student is blocked or sees a raw error; **C** untidy.

| # | Fault | Sev | Reproduction | State |
|---|---|---|---|---|
| 1 | Two edits of one element with the same version both succeeded; the second overwrote the first with no conflict. The version check ran, then the route awaited the seat decision, then applied. CDR and electrical rows have the same shape (*read*). | A | `asyncio.gather` two `PATCH /api/elements/{id}` with `version: 1`: both 200 (*run*, with the lock switched off) | fixed, 5f1a195 |
| 2 | A stale repeat of what is already so answered 409 everywhere except interfaces (elements, functions, exchange items, CDR, electrical, licensing, trades). | B | `PATCH /api/elements/{id}` twice with `{"version": 1, "name": "Power"}` | fixed, 5f1a195 |
| 3 | Five conflict shapes: `detail.error` (elements, interfaces, CDR, electrical, functions), `detail.code` only (licensing, stack), a bare string (functional exchanges, exchange items), `code: "stale"` (trades). The block diagram reads `detail.code`, which elements never sent, so its "someone changed this block" notice never showed. | B | `BlocksPanel.tsx` line 228 against `routers/elements.py` | fixed, 5f1a195 |
| 4 | An interface patch with a good name and bad `properties` changed the cached name, then answered 400: cache and database disagreed until the next restart. A name sent as an object was taken by the cache and refused by the database, whose error `db_update_interface` swallows: 200, wrong data in memory. | A | `PATCH /api/interfaces/{id}` `{"name": "renamed", "properties": "oops"}` | fixed, 5f1a195 |
| 5 | The seat guard could not see the study of writes that name a row by its own id: functions, function ports, functional exchanges, realizations, exchange items, relations, options, conflicts, verification items and entries, test campaigns, the licensing record. A person with no seat, an Observer, a frozen study or a review snapshot let them through: a student of team A could rename or delete team B's functions. | A | `PATCH /api/functions/{B's id}` as a student seated in A only: 200 (*run*) | fixed, 7d75f70 |
| 6 | In the guard `?study_id=` won over the element, link or requirement in the path. The element route's own ownership check still refused (*run*); links and requirements have no such second check (*read*). | A | `PATCH /api/elements/{B's id}?study_id=A` | fixed, 7d75f70 |
| 7 | Decision records (`/team/decisions`, edit, import from the logbook) were accepted on a read-only review snapshot, in a frozen study and from an Observer: the team routes sit outside the guard and these checked only that a seat was held. | A | `POST /api/studies/{snapshot}/team/decisions` as a seated student: 201 | fixed, 027fe9e |
| 8 | 500 with no reason for bad input on routes that read a free-form `dict` body: 16 cases in the first pass (regulatory templates, DSN link, cost items, allocation ledger, test campaigns, thermal nodes, interfaces with `version: "abc"`), 251 cases over 26 routes in a type-confusion pass (requirements, MOEs, validation, assumptions, licensing, lifecycle calculators ...). They now answer 422 `bad_input` with the reason; schema routes keep 500 for our own errors and a locked database is never turned into 422. | B | `POST /api/studies/{sid}/cost/items` `{"name": {"x": 1}}` | fixed, 8bde7c4 |
| 9 | Two people pressing Run at once: both runs created the parameter definitions, the loser hit `UNIQUE constraint failed: parameter_definitions.name` and dropped those parameters from its results (logged, 200). | A | six `POST /api/studies/{sid}/analyses/vv/run` at once (*run*, fails before the fix) | fixed, b05bc6b |
| 10 | SQLite waited 5 s for another writer. One class run in asyncio debug mode, on a machine shared with two other test runs, logged `database is locked`; element, interface and allocation writes log such an error and answer 200 with the change in memory only, so it is lost at the next restart. Not reproduced in four later runs. | A | `test_api_audit_concurrency.py` under load | wait raised to 30 s, b05bc6b; swallowing not changed (see N3) |
| 11 | A study broadcast went to each connection in turn and the write that triggered it awaited it: one stalled browser held every writer of the study; a closed connection stayed in the list and failed on every later broadcast. | B | `_broadcast_study` with a stuck and a closed socket (*run*) | fixed, 0dd418a |
| 12 | The session websocket's `element_create` / `element_update` / `element_delete` changed the element cache only: never the database, no guard, no version check, the client chose the study. No browser sends them (*read*, frontend grep). | A | send `element_create` on `/ws/session/{id}` | refused, 0dd418a |
| 13 | Personal data in the server log: study websocket connect and disconnect lines named each person and their sign-in address; the session join line named the person; the bad-input warning quoted database errors that carry the row the request sent. | C | start a study socket behind IAP and read the log | fixed, 0dd418a, d6841a4 |
| 14 | The study cache at start-up was keyed by the id inside the stored document; a row whose document lacks it (the session write queue stores `{}`) loaded as study `""`, and every such row collided there. | A | a `StudyRow` with `meta_json={}`, then `init_study_cache` | fixed, ee3d075 |
| 15 | A requirement bulk edit saves row by row; a failure midway left the earlier rows changed, not announced to the other browsers and not reported. The answer now lists the rows saved and those that failed, and broadcasts the saved ones. | A | monkeypatch one row's save to fail | fixed, 3888bd4 |

### Reported by the browser walk and the logic audit, fixed in 457cf43

| # | Fault | Sev | State |
|---|---|---|---|
| 16 | `GET /studies/{sid}/data-budget` answered 500 on a study with TM/TC rows (Propose from design, Accept) and no modes: `mode_keys(None)`. With no mode the SID's own period applies. | B | fixed |
| 17 | Capella, ECSS-E-TM-10-25 and SysML v2 exports and the Capella import answered 500 without `capellambse` (a declared dependency, missing in some installs). They answer 501 `{"error": "exporter_unavailable", "code": "exporter_unavailable", "missing": "capellambse", "exporter": ...}`; the frontend words it. | B | fixed |
| 18 | `GET /studies/{sid}/gate-baselines/diff?gate=` answered 404 in the normal state before a second gate is baselined, a console error on every V&V visit. It answers 200 `{"a": null, "b": null, "changes": null, "reason": "no_baseline_pair"}`; `GateReviewRecord.tsx` already shows "no baseline pair yet" when `changes` is empty. | C | fixed |
| 19 | A proposal dry run (`{"dry_run": true}` on interfaces, electrical and CDR propose) was refused 403 `no_seat` for a person without a seat. It writes nothing and reads are open, so the guard lets it through; a real run still needs a seat. | B | fixed |
| 20 | `POST /elements/{id}/allocations` (and delete, move) had no seat check (logic audit P17): any seat set any allocation. The element's owner seat, the Team leader, Systems and the instructor may; anyone else gets 409 `owned_by_other_seat` naming the owner. | A | fixed |
| 21 | Gate evidence counts did not agree with their noun ("1 stakeholders", "1 parties prenantes"), and French evidence texts and the conflict message had an ordinary space before colons and semicolons. Counts now agree (French singular for 0 and 1); French takes U+00A0 before a colon and U+202F before a semicolon. Other server French strings with the same spacing remain (for example the allocation move message in `routers/elements.py`). | C | fixed in `services/se_deliverables.py` and `routers/_locking.py` |

Commit 41d7db6 (logic audit, budgets) committed `routers/elements.py` whole while my locking
changes to it were still in the working tree; `routers/_locking.py` followed in 5f1a195. Between
those two commits an element or interface PATCH would have failed with an import error.

### Not fixed

| # | Item | Sev | Why it stays |
|---|---|---|---|
| N1 | Reads are open: anyone who reaches the server reads every study (`GET` routes, the study list, `/ws/study/{id}` needs no seat). The guard covers writes only. | A for privacy between teams | An owner decision with frontend consequences (class board, study list, instructor views). |
| N2 | Writes to a study that does not exist create rows: `product-tree/default` (17 elements), `cdr/propose` (201 rows), modes, AIT, schedule, cost, test-plan order; `POST /api/requirements/` with no `study_id` stores a requirement in study `""`. | C | A guard-level 404 for unknown studies is the fix; not attempted in this pass. |
| N3 | `db/element_repo.py` logs and swallows every write error for elements, interfaces and allocations; requirements keep an in-memory write when the database is locked or read-only. A 200 can be lost at the next restart (see fault 10). | A | Changes the behaviour of every element write; the file was being changed by the logic audit today. Recommended next: raise, and answer 503. |
| N4 | When the database cannot start, the server logs a warning and runs in memory only. | A | For the hosted class a refusal to start would be safer; owner decision. |
| N5 | Start-up validates `margin_policy`, `cds_rules`, `requirement_rules`, `failure_modes`, the interface rules and the SE protocol. A broken `mode_rules.yaml` starts silently and the mode routes then answer 500 `mode_rules_invalid` with the parser's reason (*run*); `cdr_rules`, `electrical_rules`, `stack_rules`, `gate_profiles` and `seats.yaml` are in the same position (*read*). `seats.yaml` is read from the package tree and ignores `SPACECDF_RULES_DIR`. | C | Clear error at use; a start-up check of every file is a small follow-up. |
| N7 | Writes that announce nothing on the study socket (*read*, heuristic): allocations (set, delete, move), the allocation ledger, AIT models and tests, schedule and cost, MOEs, validation, assumptions, thermal model, reliability and FMEA rows, guide state, licensing evidence. A second browser sees them on its next refetch. | C | Passed to the browser walk to check which panels refetch. |
| N8 | The study socket relays any `element_created/updated/deleted` a browser sends to the others of the study, unchecked. | C | Contained to one study; the REST routes already broadcast these. |
| N9 | Under a burst the framework dominates: route matching over 649 routes costs about 4 ms a request (FastAPI 0.165) and two `BaseHTTPMiddleware` layers wrap every call. | C | No single application step above about 0.5 s was found. |
| N10 | The project file exports `study_teams` whole, so a saved study carries the roster with sign-in addresses. | C | Privacy note for the owner. |
| N11 | `services/session_manager.py` creates two tasks without keeping a reference (ruff RUF006); 21 unused locals and 104 unused imports across the packages; no undefined names. | C | Cosmetic. |

## Concurrency results

`test_api_audit_concurrency.py`, 30 fixture people, in-process, single event loop as in the
hosted single-worker uvicorn. Numbers from three runs (the machine was shared with two other
test runs, so latencies vary):

| Phase | Result |
|---|---|
| 60 blocks created at once | 60 rows, 60 distinct ids, cache and database equal |
| 30 edits of one block with the version each read | 1 applied, 29 conflicts (409), 0 lost; before the fix two such edits both applied |
| 30 requirements with distinct ids | 30 rows |
| one code claimed by 30 people | 1 created, 29 refused with 409 |
| accept-all on 50 suggested links by 30 people (1,500 PATCH) | all 200, each link one version step |
| allocations, logbook entries, analysis runs interleaved (65 requests) | no 5xx; 4.4 to 4.8 s for the burst; one allocation row per element and kind |
| 30 seat claims, then 15 releases | 30 claimed, 15 released, 15 held, nobody twice |
| six analysis runs at once | every parameter published (before the fix the losers dropped theirs) |
| caches dropped and reloaded | 77 elements, 31 requirements, links, allocations, team and study identical |
| all requests | 1,760; status 200 / 201 / 409 only; median 2.7 to 5.4 s, p95 3.4 to 6.5 s, max 4.4 to 7.2 s |
| longest event-loop stall | 0.35 to 0.42 s while creating blocks, 1.6 to 4.2 s during the 1,500-request accept-all burst |

The latencies are those of 1,500 requests queued on one loop at the same instant; the Interfaces
panel sends one change at a time per person since 4ce26f5, so 40 people give about 40 in flight.
Profiling the burst found the time in request handling of the framework (route matching, middleware,
request objects) and none above about 0.5 s in application code. With `AUDIT_CLASS=40` in asyncio
debug mode the test passed twice.

## Persistence

* Restart: elements, requirements, links, allocations, the seat team and the study list read
  back identical after the caches are dropped and reloaded (*run*). Empty descriptions come back
  as `""` where the cache held `None`; the test treats them as equal.
* Project file, format 3: `tests/test_api/test_project_file.py` already checks that every table is
  exported or classified, an exact round trip, two imports being independent, version 2 and the
  version 1 browser save file, licensing, decide records, verification entries, the allocation
  ledger and the wave 3 tables. It passed. All study-owned tables are exported (no exclusions),
  seats and decision log included.
* Snapshots: an import of the export, frozen and marked `snapshot_of`; the guard refuses every
  guarded write with 423, now including rows named by their own id, and decision records refuse
  too (fault 7). Team routes other than decisions and proposals (seat claims, subscriptions,
  wanted values) are still accepted on a snapshot (*read*).

## Websockets

`test_api_audit_websocket.py` (*run*): a block created and edited, a link created and accepted and
a requirement created in study A each reach a browser on A, with the new version on elements and
links; a browser on study B hears none of them. Other writes that announce nothing are N7.

## Start-up and configuration

The server starts cleanly with the course settings (*run*). With a broken interface rules file
and a broken `margin_policy.yaml` it still starts and logs each file with the parser's line and
column; `/api/rules/catalogue` returns the error. An unreachable registry answers 502
`registry_error` in 0.1 s; with `SPACECDF_GUIDED=1` an analysis run with missing inputs answers 409
`inputs_missing` naming them. Personal data no longer appears in application log lines; uvicorn's
access log still records the study socket URL, which carries the typed name (`?name=`).

## For the browser walk (frontend, not changed)

* `BlocksPanel.tsx` line 228 now gets `detail.code == "version_conflict"`, so the "changed a moment
  ago" notice will appear: check its wording in both languages.
* `BlocksPanel.tsx` around line 710: on a 409 the block panel takes the server version and sends its
  own edit again on top, which overrides the other person's change by design. Owner decision.
* `guide/lastChange.ts` records a change for every successful write; a stale repeat now answers 200
  with nothing changed, so a no-op can be noted as a change.
* `components/ExportsPanel.tsx` is not mounted anywhere; it posts `/api/exports/docs/srr` (read as
  study `srr`) and sends unknown keys to the regulatory generators (now 422).
* The study socket URL carries the typed name in the query, which lands in access logs.
* Trades: `detail.code` stays `stale`, `detail.error` is `version_conflict`. Elements and functions
  accept a write without a version.

## For the logic audit (engineering, not changed)

* `tests/test_logbook/test_decisions.py::test_prefill_reads_the_study` fails since 41d7db6: the
  prefill now quotes the space segment's budget and the test's tree has none (`KeyError: 'evidence'`).
* `services/thermal_network.py` line 237 computes `q_rad` and never uses it (the linearised form
  below handles radiation; worth a look). `spacecdf_agents/tier1/mass.py` line 110: `dry_margin`
  unused.
* `services/docx/conops.py` lines 334 and 338: the French label dict sets `"kind"` twice (`Type`,
  then `Nature`), so the scenario table says *Nature*.

## What was not covered

Read restrictions between studies (N1) beyond listing them; a test across studies for every
`/studies/{sid}/.../{row}` route (17 routes were checked with a row of study B under study A and all
refused; 55 had no rows to try after seeding); semantic checks of each route beyond "no 5xx and a
structured error"; PostgreSQL; a load test over real sockets against a running uvicorn; a live
class registry; the frontend.

## Test results

Whole `design/tests` suite at 457cf43 on a quiet machine, two workers: 1,339 passed, 2 skipped,
2 failed in 44 minutes.

* `tests/fixtures/nfi/test_w3_close.py::test_name_gate_over_the_repository`: the known repository
  name gate on the word "flare".
* `tests/fixtures/nfi/test_seed.py::test_seed_builds_s4_quickly_without_errors_or_403`: 0 refused
  calls out of 1,311 and no errors; it fails on its CPU-time limit (34.7 s in the suite, 31.3 s run
  alone, limit 30 s). Profiling the run alone puts this audit's additions (guard row lookups,
  object locks, broadcasts) at under 0.1 s of it.

`tests/test_level_workbench.py` passed in this run.

## Route table

L: the locking rule above. "Named test": a test other than the no-5xx sweep names the route.
Every HTTP route is called by `test_api_audit_no_5xx.py`.

| Route | Write | Version | Named test |
|---|---|---|---|
| `GET /api/agents/` |  |  |  |
| `POST /api/ai/ask` | yes |  | yes |
| `GET /api/ai/budget/{session_id}` |  |  |  |
| `POST /api/ai/budget/{session_id}/reset` | yes |  |  |
| `GET /api/ai/capabilities` |  |  |  |
| `POST /api/ai/critique-need` | yes |  | yes |
| `POST /api/ai/review-design` | yes |  | yes |
| `GET /api/ai/status` |  |  | yes |
| `POST /api/ai/write-requirements` | yes |  | yes |
| `GET /api/analyses/runs/{run_id}/series` |  |  | yes |
| `GET /api/cdr/export-map` |  |  | yes |
| `GET /api/compliance/{study_id}` |  |  |  |
| `GET /api/compliance/{study_id}/tailoring` |  |  |  |
| `GET /api/compliance/{study_id}/verification` |  |  |  |
| `POST /api/conflicts/{conflict_id}/resolve` | yes |  | yes |
| `POST /api/conops/simulate` | yes |  |  |
| `POST /api/design/quick-design` | yes |  |  |
| `POST /api/design/{study_id}/run` | yes |  | yes |
| `GET /api/ecss/compliance/by-study/{study_id}` |  |  |  |
| `GET /api/ecss/compliance/{phase_id}` |  |  |  |
| `GET /api/ecss/dids` |  |  |  |
| `POST /api/ecss/dids/{did_type}/generate` | yes |  | yes |
| `GET /api/ecss/gate-evaluate/{study_id}/{phase_id}` |  |  | yes |
| `POST /api/ecss/gate-evaluate/{study_id}/{phase_id}` | yes |  | yes |
| `GET /api/ecss/gates` |  |  | yes |
| `GET /api/ecss/margins/{study_id}` |  |  |  |
| `GET /api/ecss/phases` |  |  |  |
| `POST /api/elements/` | yes |  | yes |
| `DELETE /api/elements/{element_id}` | yes |  | yes |
| `GET /api/elements/{element_id}` |  |  | yes |
| `PATCH /api/elements/{element_id}` | yes | `version` (L) | yes |
| `POST /api/elements/{element_id}/allocations` | yes |  | yes |
| `DELETE /api/elements/{element_id}/allocations/{budget_type}` | yes |  | yes |
| `POST /api/elements/{element_id}/allocations/{budget_type}/move` | yes |  | yes |
| `GET /api/elements/{element_id}/budget/{budget_type}` |  |  | yes |
| `GET /api/elements/{element_id}/functions` |  |  |  |
| `GET /api/elements/{element_id}/interfaces` |  |  |  |
| `POST /api/elements/{element_id}/kb-refresh` | yes |  |  |
| `GET /api/elements/{element_id}/parameters` |  |  | yes |
| `DELETE /api/elements/{element_id}/parameters/{name}` | yes |  | yes |
| `PUT /api/elements/{element_id}/parameters/{name}` | yes |  | yes |
| `PATCH /api/elements/{element_id}/position` | yes |  | yes |
| `GET /api/elements/{element_id}/subtree` |  |  |  |
| `POST /api/elements/{mode_id}/activate` | yes |  |  |
| `GET /api/elements/{mode_id}/mode-profile` |  |  |  |
| `GET /api/engineering/analysis/eol-curves` |  |  |  |
| `POST /api/engineering/analysis/sensitivity` | yes |  |  |
| `POST /api/engineering/analysis/trade-study` | yes |  |  |
| `GET /api/engineering/cost` |  |  |  |
| `POST /api/engineering/equipment/budget-impact` | yes |  |  |
| `POST /api/engineering/equipment/check-compatibility` | yes |  |  |
| `GET /api/engineering/equipment/needs/{study_id}` |  |  | yes |
| `GET /api/engineering/equipment/{domain}/search` |  |  | yes |
| `POST /api/engineering/impact-preview` | yes |  |  |
| `GET /api/engineering/verification` |  |  |  |
| `POST /api/exchange-items/` | yes |  | yes |
| `DELETE /api/exchange-items/{item_id}` | yes |  | yes |
| `GET /api/exchange-items/{item_id}` |  |  | yes |
| `PATCH /api/exchange-items/{item_id}` | yes | `version` (L) | yes |
| `POST /api/exports/deorbit/{study_id}` | yes |  | yes |
| `POST /api/exports/docs/{study_id}` | yes |  | yes |
| `POST /api/exports/docx/{doc_type}` | yes |  | yes |
| `POST /api/exports/fsw/{study_id}` | yes |  | yes |
| `POST /api/exports/launch-icd/{study_id}` | yes |  | yes |
| `POST /api/exports/mbse/{study_id}` | yes |  | yes |
| `POST /api/exports/regulatory/{kind}/{study_id}` | yes |  | yes |
| `POST /api/exports/rsssa/{study_id}` | yes |  | yes |
| `POST /api/exports/smo/{study_id}` | yes |  | yes |
| `GET /api/exports/smo/{study_id}/validate` |  |  | yes |
| `POST /api/exports/test-plan/{study_id}` | yes |  | yes |
| `POST /api/exports/thermal-report/{study_id}` | yes |  | yes |
| `POST /api/exports/worksheet/{template_id}` | yes |  | yes |
| `POST /api/fmeca/analyze` | yes |  |  |
| `DELETE /api/function-ports/{port_id}` | yes |  |  |
| `PATCH /api/function-ports/{port_id}` | yes |  |  |
| `POST /api/functional-exchanges/` | yes |  | yes |
| `DELETE /api/functional-exchanges/{exchange_id}` | yes |  | yes |
| `GET /api/functional-exchanges/{exchange_id}` |  |  | yes |
| `PATCH /api/functional-exchanges/{exchange_id}` | yes | `version` (L) | yes |
| `POST /api/functions/` | yes |  | yes |
| `DELETE /api/functions/{function_id}` | yes |  | yes |
| `GET /api/functions/{function_id}` |  |  | yes |
| `PATCH /api/functions/{function_id}` | yes | `version` (L) | yes |
| `POST /api/functions/{function_id}/allocate` | yes |  |  |
| `POST /api/functions/{function_id}/allocate/also` | yes |  |  |
| `DELETE /api/functions/{function_id}/allocate/also/{element_id}` | yes |  |  |
| `DELETE /api/functions/{function_id}/allocate/{layer}` | yes |  |  |
| `GET /api/functions/{function_id}/allocations` |  |  |  |
| `GET /api/functions/{function_id}/ports` |  |  |  |
| `POST /api/functions/{function_id}/ports` | yes |  |  |
| `GET /api/gate-profiles` |  |  | yes |
| `POST /api/ground/schedule` | yes |  | yes |
| `GET /api/guide/{study_id}` |  |  | yes |
| `DELETE /api/guide/{study_id}/done/{task}` | yes |  | yes |
| `PUT /api/guide/{study_id}/done/{task}` | yes |  | yes |
| `DELETE /api/guide/{study_id}/inputs/{key}` | yes |  | yes |
| `PUT /api/guide/{study_id}/inputs/{key}` | yes |  | yes |
| `DELETE /api/guide/{study_id}/parts/{element_id}` | yes |  | yes |
| `PUT /api/guide/{study_id}/parts/{element_id}` | yes |  | yes |
| `PUT /api/guide/{study_id}/stage` | yes |  | yes |
| `GET /api/health` |  |  |  |
| `GET /api/instructor/board` |  |  | yes |
| `POST /api/instructor/broadcast` | yes |  | yes |
| `POST /api/instructor/studies/{study_id}/freeze` | yes |  | yes |
| `GET /api/instructor/studies/{study_id}/gate-items` |  |  | yes |
| `POST /api/instructor/studies/{study_id}/hands/clear` | yes |  |  |
| `POST /api/instructor/studies/{study_id}/inject` | yes |  | yes |
| `POST /api/instructor/studies/{study_id}/message` | yes |  | yes |
| `POST /api/instructor/studies/{study_id}/signoff` | yes |  | yes |
| `POST /api/instructor/studies/{study_id}/timer` | yes |  | yes |
| `GET /api/instructor/timeline` |  |  | yes |
| `POST /api/instructor/timer` | yes |  |  |
| `POST /api/interfaces/` | yes |  | yes |
| `DELETE /api/interfaces/{interface_id}` | yes |  | yes |
| `PATCH /api/interfaces/{interface_id}` | yes | `version` (L) | yes |
| `GET /api/interfaces/{interface_id}/exchange-items` |  |  | yes |
| `PATCH /api/interfaces/{interface_id}/exchange-items` | yes |  | yes |
| `GET /api/kb/categories` |  |  |  |
| `GET /api/kb/components/{category}` |  |  |  |
| `GET /api/kb/ground-stations` |  |  |  |
| `GET /api/kb/launch-vehicles` |  |  |  |
| `GET /api/lifecycle/architecture/options/{subsystem}` |  |  |  |
| `POST /api/lifecycle/architecture/select` | yes |  |  |
| `GET /api/lifecycle/architecture/subsystems` |  |  |  |
| `POST /api/lifecycle/beyond-leo/dsn-link` | yes |  |  |
| `GET /api/lifecycle/beyond-leo/orbits` |  |  |  |
| `POST /api/lifecycle/beyond-leo/transfer` | yes |  |  |
| `POST /api/lifecycle/bom` | yes |  |  |
| `GET /api/lifecycle/bom/{study_id}` |  |  | yes |
| `GET /api/lifecycle/budgets/{study_id}` |  |  |  |
| `POST /api/lifecycle/class-advisor` | yes |  |  |
| `GET /api/lifecycle/class-advisor/{study_id}` |  |  |  |
| `GET /api/lifecycle/consistency/{study_id}` |  |  | yes |
| `POST /api/lifecycle/constellation/design` | yes |  | yes |
| `POST /api/lifecycle/constraints/analyze` | yes |  |  |
| `POST /api/lifecycle/constraints/circular-deps` | yes |  |  |
| `GET /api/lifecycle/constraints/interconnections` |  |  |  |
| `GET /api/lifecycle/currencies` |  |  |  |
| `GET /api/lifecycle/currency/convert` |  |  |  |
| `POST /api/lifecycle/duty-cycles` | yes |  |  |
| `POST /api/lifecycle/equipment/import` | yes |  |  |
| `GET /api/lifecycle/example-missions` |  |  | yes |
| `GET /api/lifecycle/example-missions/{mission_id}` |  |  | yes |
| `POST /api/lifecycle/example-missions/{mission_id}/load` | yes |  | yes |
| `GET /api/lifecycle/ground/mcs/{study_id}` |  |  |  |
| `GET /api/lifecycle/ground/passes/{study_id}` |  |  | yes |
| `GET /api/lifecycle/ground/timeline/{study_id}` |  |  |  |
| `GET /api/lifecycle/ground/trade/{study_id}` |  |  | yes |
| `POST /api/lifecycle/harness` | yes |  |  |
| `GET /api/lifecycle/launch/campaign/{study_id}` |  |  |  |
| `GET /api/lifecycle/launch/compatibility/{study_id}` |  |  |  |
| `GET /api/lifecycle/launch/regulatory/{study_id}` |  |  |  |
| `GET /api/lifecycle/licensing/{study_id}` |  |  | yes |
| `PUT /api/lifecycle/licensing/{study_id}` | yes | `version` (L) | yes |
| `POST /api/lifecycle/licensing/{study_id}/evidence` | yes |  | yes |
| `POST /api/lifecycle/mission-trade` | yes |  | yes |
| `POST /api/lifecycle/orbit-trade` | yes |  | yes |
| `GET /api/lifecycle/orbit-trade/{study_id}` |  |  | yes |
| `GET /api/lifecycle/parametric-data` |  |  |  |
| `GET /api/lifecycle/payload-geometry/{study_id}` |  |  | yes |
| `POST /api/lifecycle/regulatory/copuos-registration` | yes |  |  |
| `POST /api/lifecycle/regulatory/eol-report` | yes |  |  |
| `POST /api/lifecycle/regulatory/export-assessment` | yes |  | yes |
| `POST /api/lifecycle/regulatory/itu-api-filing` | yes |  |  |
| `POST /api/lifecycle/regulatory/rsssa` | yes |  |  |
| `POST /api/lifecycle/requirements/check-compliance` | yes |  |  |
| `POST /api/lifecycle/requirements/generate` | yes |  |  |
| `GET /api/lifecycle/requirements/generate/{study_id}` |  |  |  |
| `POST /api/lifecycle/requirements/split` | yes |  |  |
| `POST /api/lifecycle/requirements/validate` | yes |  | yes |
| `GET /api/lifecycle/session-guidance/{study_id}` |  |  |  |
| `GET /api/lifecycle/spectrum/bands` |  |  | yes |
| `POST /api/lifecycle/spectrum/iaru-template` | yes |  |  |
| `POST /api/lifecycle/spectrum/itu-api-template` | yes |  | yes |
| `GET /api/lifecycle/test/environmental/{study_id}` |  |  |  |
| `GET /api/lifecycle/test/procedures/{study_id}` |  |  |  |
| `GET /api/lifecycle/traceability/{study_id}/{budget_name}` |  |  | yes |
| `POST /api/lifecycle/trade-study` | yes |  |  |
| `GET /api/lifecycle/trade-templates` |  |  |  |
| `GET /api/link-budgets/presets` |  |  | yes |
| `DELETE /api/logbook` | yes |  | yes |
| `GET /api/logbook` |  |  | yes |
| `GET /api/logbook/decisions` |  |  | yes |
| `GET /api/logbook/decisions/{decision_id}/prefill` |  |  | yes |
| `POST /api/logbook/entries` | yes |  | yes |
| `DELETE /api/logbook/entries/{entry_id}` | yes |  | yes |
| `PATCH /api/logbook/entries/{entry_id}` | yes |  | yes |
| `GET /api/logbook/export` |  |  | yes |
| `GET /api/logbook/worksheets` |  |  | yes |
| `GET /api/mission-choices` |  |  | yes |
| `GET /api/optimize/config` |  |  |  |
| `GET /api/optimize/runs` |  |  |  |
| `GET /api/optimize/runs/{run_id}` |  |  |  |
| `POST /api/optimize/sensitivity/{session_id}` | yes |  |  |
| `POST /api/optimize/sessions/{session_id}` | yes |  |  |
| `DELETE /api/options/{option_id}` | yes |  | yes |
| `GET /api/options/{option_id}` |  |  | yes |
| `PATCH /api/options/{option_id}` | yes |  | yes |
| `POST /api/options/{option_id}/branch` | yes |  |  |
| `GET /api/parameters/definitions` |  |  | yes |
| `POST /api/parameters/definitions/seed` | yes |  | yes |
| `GET /api/positions/` |  |  |  |
| `GET /api/positions/answers` |  |  | yes |
| `POST /api/positions/answers` | yes |  | yes |
| `GET /api/positions/{position_id}` |  |  | yes |
| `GET /api/positions/{position_id}/guidance` |  |  |  |
| `GET /api/product-tree/levels` |  |  |  |
| `POST /api/realizations/` | yes |  | yes |
| `GET /api/realizations/for/{kind}/{entity_id}` |  |  | yes |
| `DELETE /api/realizations/{realization_id}` | yes |  | yes |
| `POST /api/relations/` | yes |  | yes |
| `GET /api/relations/for/{entity_kind}/{entity_id}` |  |  | yes |
| `DELETE /api/relations/{relation_id}` | yes |  | yes |
| `GET /api/relations/{relation_id}` |  |  | yes |
| `POST /api/requirements/` | yes |  | yes |
| `PATCH /api/requirements/bulk` | yes |  | yes |
| `GET /api/requirements/tree` |  |  | yes |
| `GET /api/requirements/verify` |  |  | yes |
| `DELETE /api/requirements/{req_id}` | yes |  | yes |
| `GET /api/requirements/{req_id}` |  |  | yes |
| `PATCH /api/requirements/{req_id}` | yes |  | yes |
| `POST /api/requirements/{req_id}/derive` | yes |  | yes |
| `POST /api/requirements/{requirement_id}/allocation-sync` | yes |  |  |
| `PUT /api/requirements/{requirement_id}/binding` | yes |  | yes |
| `PUT /api/requirements/{requirement_id}/functions` | yes |  | yes |
| `GET /api/requirements/{requirement_id}/trace` |  |  | yes |
| `GET /api/requirements/{rid}/verification` |  |  | yes |
| `POST /api/requirements/{rid}/verification` | yes |  | yes |
| `POST /api/requirements/{rid}/verification/decline` | yes |  |  |
| `POST /api/requirements/{rid}/verification/none` | yes |  | yes |
| `GET /api/rules/catalogue` |  |  | yes |
| `POST /api/rules/requirement-quality` | yes |  | yes |
| `GET /api/se-protocol` |  |  | yes |
| `GET /api/seats/catalogue` |  |  |  |
| `POST /api/seats/instructor/claim` | yes |  | yes |
| `POST /api/seats/instructor/release` | yes |  |  |
| `GET /api/seats/me` |  |  | yes |
| `GET /api/sessions/` |  |  | yes |
| `POST /api/sessions/` | yes |  | yes |
| `GET /api/sessions/{session_id}` |  |  |  |
| `GET /api/sessions/{session_id}/history` |  |  |  |
| `POST /api/sessions/{session_id}/resume` | yes |  |  |
| `GET /api/sessions/{session_id}/state` |  |  |  |
| `GET /api/snapshots/diff` |  |  |  |
| `GET /api/snapshots/sessions/{session_id}` |  |  |  |
| `POST /api/snapshots/sessions/{session_id}` | yes |  |  |
| `GET /api/snapshots/{snapshot_id}` |  |  |  |
| `GET /api/studies/` |  |  | yes |
| `POST /api/studies/` | yes |  | yes |
| `POST /api/studies/import` | yes |  | yes |
| `DELETE /api/studies/{study_id}` | yes |  | yes |
| `GET /api/studies/{study_id}` |  |  | yes |
| `GET /api/studies/{study_id}/ait` |  |  | yes |
| `POST /api/studies/{study_id}/ait/import` | yes |  | yes |
| `POST /api/studies/{study_id}/ait/models` | yes |  |  |
| `DELETE /api/studies/{study_id}/ait/models/{model_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/ait/models/{model_id}` | yes |  | yes |
| `POST /api/studies/{study_id}/ait/propose` | yes |  | yes |
| `POST /api/studies/{study_id}/ait/tests` | yes |  | yes |
| `DELETE /api/studies/{study_id}/ait/tests/{test_id}` | yes |  |  |
| `PATCH /api/studies/{study_id}/ait/tests/{test_id}` | yes |  |  |
| `GET /api/studies/{study_id}/ait/verification-plan` |  |  | yes |
| `GET /api/studies/{study_id}/allocation-ledger` |  |  | yes |
| `POST /api/studies/{study_id}/allocation-ledger` | yes |  | yes |
| `POST /api/studies/{study_id}/allocation-ledger/import` | yes |  | yes |
| `POST /api/studies/{study_id}/allocation-ledger/propose` | yes |  | yes |
| `GET /api/studies/{study_id}/allocation-ledger/status` |  |  | yes |
| `DELETE /api/studies/{study_id}/allocation-ledger/{line_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/allocation-ledger/{line_id}` | yes |  | yes |
| `POST /api/studies/{study_id}/allocation-ledger/{line_id}/agree` | yes |  |  |
| `POST /api/studies/{study_id}/allocation-ledger/{line_id}/dispute` | yes |  |  |
| `GET /api/studies/{study_id}/allocations` |  |  | yes |
| `GET /api/studies/{study_id}/analyses` |  |  | yes |
| `GET /api/studies/{study_id}/analyses/fmeca` |  |  | yes |
| `POST /api/studies/{study_id}/analyses/fmeca/run` | yes |  | yes |
| `GET /api/studies/{study_id}/analyses/ground_segment` |  |  | yes |
| `POST /api/studies/{study_id}/analyses/ground_segment/run` | yes |  | yes |
| `GET /api/studies/{study_id}/analyses/mission_simulation` |  |  | yes |
| `POST /api/studies/{study_id}/analyses/mission_simulation/run` | yes |  | yes |
| `GET /api/studies/{study_id}/analyses/physics` |  |  | yes |
| `GET /api/studies/{study_id}/analyses/physics/placement` |  |  | yes |
| `POST /api/studies/{study_id}/analyses/physics/run` | yes |  | yes |
| `GET /api/studies/{study_id}/analyses/vv` |  |  | yes |
| `POST /api/studies/{study_id}/analyses/vv/run` | yes |  | yes |
| `GET /api/studies/{study_id}/analyses/{analysis}` |  |  | yes |
| `GET /api/studies/{study_id}/assumptions` |  |  | yes |
| `POST /api/studies/{study_id}/assumptions` | yes |  | yes |
| `POST /api/studies/{study_id}/assumptions/import` | yes |  | yes |
| `PATCH /api/studies/{study_id}/assumptions/{assumption_id}` | yes |  | yes |
| `GET /api/studies/{study_id}/budgets/equipment` |  |  | yes |
| `GET /api/studies/{study_id}/cdr` |  |  | yes |
| `POST /api/studies/{study_id}/cdr/accept-all` | yes |  | yes |
| `GET /api/studies/{study_id}/cdr/checks` |  |  | yes |
| `GET /api/studies/{study_id}/cdr/export/sim` |  |  | yes |
| `GET /api/studies/{study_id}/cdr/export/tmtc.{fmt}` |  |  |  |
| `DELETE /api/studies/{study_id}/cdr/import` | yes |  | yes |
| `POST /api/studies/{study_id}/cdr/import/eosat1` | yes |  | yes |
| `POST /api/studies/{study_id}/cdr/propose` | yes |  | yes |
| `POST /api/studies/{study_id}/cdr/{kind}` | yes |  | yes |
| `DELETE /api/studies/{study_id}/cdr/{kind}/{row_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/cdr/{kind}/{row_id}` | yes | `version` (L) | yes |
| `GET /api/studies/{study_id}/changes` |  |  | yes |
| `POST /api/studies/{study_id}/changes` | yes |  | yes |
| `POST /api/studies/{study_id}/changes/from-trade/{trade_id}` | yes |  | yes |
| `POST /api/studies/{study_id}/changes/import` | yes |  | yes |
| `PATCH /api/studies/{study_id}/changes/{change_id}` | yes |  | yes |
| `GET /api/studies/{study_id}/changes/{change_id}/control` |  |  | yes |
| `POST /api/studies/{study_id}/changes/{change_id}/control/agree` | yes |  | yes |
| `POST /api/studies/{study_id}/changes/{change_id}/control/decide` | yes |  | yes |
| `POST /api/studies/{study_id}/changes/{change_id}/control/start` | yes |  | yes |
| `POST /api/studies/{study_id}/changes/{change_id}/preview` | yes |  | yes |
| `GET /api/studies/{study_id}/conflicts` |  |  | yes |
| `GET /api/studies/{study_id}/conops` |  |  | yes |
| `POST /api/studies/{study_id}/conops/document` | yes |  | yes |
| `GET /api/studies/{study_id}/conops/phases` |  |  | yes |
| `PUT /api/studies/{study_id}/conops/phases` | yes |  | yes |
| `GET /api/studies/{study_id}/conops/scenarios` |  |  | yes |
| `PUT /api/studies/{study_id}/conops/scenarios` | yes |  | yes |
| `POST /api/studies/{study_id}/conops/scenarios/import` | yes |  | yes |
| `GET /api/studies/{study_id}/contacts` |  |  | yes |
| `GET /api/studies/{study_id}/cost` |  |  | yes |
| `GET /api/studies/{study_id}/cost/items` |  |  |  |
| `POST /api/studies/{study_id}/cost/items` | yes |  |  |
| `DELETE /api/studies/{study_id}/cost/items/{item_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/cost/items/{item_id}` | yes |  | yes |
| `POST /api/studies/{study_id}/cost/price` | yes |  | yes |
| `GET /api/studies/{study_id}/data-budget` |  |  | yes |
| `POST /api/studies/{study_id}/data-budget/scenario` | yes |  | yes |
| `GET /api/studies/{study_id}/debris-assessment` |  |  | yes |
| `POST /api/studies/{study_id}/debris-assessment/accept` | yes |  | yes |
| `POST /api/studies/{study_id}/debris-assessment/run` | yes |  | yes |
| `GET /api/studies/{study_id}/debris-assessment/sweep` |  |  | yes |
| `GET /api/studies/{study_id}/design-rules/proposals` |  |  | yes |
| `POST /api/studies/{study_id}/design-rules/proposals/{pid}/{action}` | yes |  |  |
| `POST /api/studies/{study_id}/design-rules/run` | yes |  | yes |
| `GET /api/studies/{study_id}/diagrams` |  |  | yes |
| `GET /api/studies/{study_id}/diagrams-document.docx` |  |  | yes |
| `GET /api/studies/{study_id}/diagrams/{kind}` |  |  | yes |
| `GET /api/studies/{study_id}/diagrams/{kind}/png` |  |  | yes |
| `GET /api/studies/{study_id}/diagrams/{kind}/svg` |  |  | yes |
| `GET /api/studies/{study_id}/electrical` |  |  | yes |
| `GET /api/studies/{study_id}/electrical/checks` |  |  | yes |
| `POST /api/studies/{study_id}/electrical/propose` | yes |  | yes |
| `POST /api/studies/{study_id}/electrical/{kind}` | yes |  | yes |
| `DELETE /api/studies/{study_id}/electrical/{kind}/{row_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/electrical/{kind}/{row_id}` | yes | `version` (L) | yes |
| `GET /api/studies/{study_id}/elements` |  |  | yes |
| `GET /api/studies/{study_id}/elements/tree` |  |  | yes |
| `GET /api/studies/{study_id}/exchange-items` |  |  | yes |
| `GET /api/studies/{study_id}/export` |  |  | yes |
| `GET /api/studies/{study_id}/export-context` |  |  | yes |
| `GET /api/studies/{study_id}/export/bom.xlsx` |  |  | yes |
| `GET /api/studies/{study_id}/export/capella.zip` |  |  | yes |
| `GET /api/studies/{study_id}/export/capella/summary` |  |  |  |
| `GET /api/studies/{study_id}/export/ecss-10-25.zip` |  |  |  |
| `GET /api/studies/{study_id}/export/mbse-legacy.json` |  |  |  |
| `GET /api/studies/{study_id}/export/model.sysml` |  |  | yes |
| `GET /api/studies/{study_id}/export/requirements.reqif` |  |  | yes |
| `GET /api/studies/{study_id}/export/rtm.csv` |  |  | yes |
| `GET /api/studies/{study_id}/export/sim-config` |  |  | yes |
| `GET /api/studies/{study_id}/export/sim-config.zip` |  |  | yes |
| `GET /api/studies/{study_id}/export/vcd.docx` |  |  | yes |
| `GET /api/studies/{study_id}/export/vv.xlsx` |  |  | yes |
| `GET /api/studies/{study_id}/fmea` |  |  | yes |
| `POST /api/studies/{study_id}/fmea` | yes |  | yes |
| `POST /api/studies/{study_id}/fmea/propose` | yes |  | yes |
| `DELETE /api/studies/{study_id}/fmea/{row_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/fmea/{row_id}` | yes |  | yes |
| `GET /api/studies/{study_id}/functional-exchanges` |  |  | yes |
| `GET /api/studies/{study_id}/functions` |  |  | yes |
| `POST /api/studies/{study_id}/functions/import` | yes |  | yes |
| `POST /api/studies/{study_id}/functions/migrate-legacy` | yes |  | yes |
| `GET /api/studies/{study_id}/functions/tree` |  |  | yes |
| `GET /api/studies/{study_id}/gate-baselines/diff` |  |  | yes |
| `GET /api/studies/{study_id}/gate-enforcement` |  |  | yes |
| `PUT /api/studies/{study_id}/gate-enforcement` | yes |  | yes |
| `GET /api/studies/{study_id}/gate-evidence` |  |  | yes |
| `PUT /api/studies/{study_id}/gate-profile` | yes |  | yes |
| `GET /api/studies/{study_id}/gates` |  |  | yes |
| `GET /api/studies/{study_id}/gates/baselines/{baseline_id}` |  |  | yes |
| `GET /api/studies/{study_id}/gates/{gate}/inventory` |  |  | yes |
| `PUT /api/studies/{study_id}/gates/{gate}/record` | yes |  | yes |
| `POST /api/studies/{study_id}/gates/{gate}/report` | yes |  | yes |
| `POST /api/studies/{study_id}/gates/{gate}/review` | yes |  | yes |
| `POST /api/studies/{study_id}/gates/{gate}/rids` | yes |  | yes |
| `GET /api/studies/{study_id}/ground-stations` |  |  | yes |
| `POST /api/studies/{study_id}/ground-stations` | yes |  | yes |
| `DELETE /api/studies/{study_id}/ground-stations/{element_id}` | yes |  |  |
| `GET /api/studies/{study_id}/heaters` |  |  | yes |
| `GET /api/studies/{study_id}/icd` |  |  | yes |
| `GET /api/studies/{study_id}/icd.csv` |  |  | yes |
| `GET /api/studies/{study_id}/icds` |  |  | yes |
| `POST /api/studies/{study_id}/icds/inventory` | yes |  | yes |
| `GET /api/studies/{study_id}/icds/{icd_ref}/history` |  |  | yes |
| `POST /api/studies/{study_id}/icds/{icd_ref}/issue` | yes |  | yes |
| `POST /api/studies/{study_id}/icds/{icd_ref}/signoff` | yes |  | yes |
| `POST /api/studies/{study_id}/impact/preview` | yes |  | yes |
| `POST /api/studies/{study_id}/import/capella` | yes |  | yes |
| `POST /api/studies/{study_id}/import/reqif` | yes |  | yes |
| `GET /api/studies/{study_id}/interface-requirements` |  |  | yes |
| `POST /api/studies/{study_id}/interface-requirements` | yes |  | yes |
| `POST /api/studies/{study_id}/interface-requirements/link` | yes |  | yes |
| `POST /api/studies/{study_id}/interface-requirements/sync` | yes |  | yes |
| `POST /api/studies/{study_id}/interface-requirements/{rid}/accept-update` | yes |  |  |
| `POST /api/studies/{study_id}/interface-requirements/{rid}/dismiss-update` | yes |  |  |
| `GET /api/studies/{study_id}/interfaces` |  |  | yes |
| `POST /api/studies/{study_id}/interfaces/propose` | yes |  | yes |
| `GET /api/studies/{study_id}/interfaces/rules` |  |  | yes |
| `GET /api/studies/{study_id}/interfaces/types` |  |  | yes |
| `POST /api/studies/{study_id}/interfaces/{iid}/agreement` | yes |  |  |
| `GET /api/studies/{study_id}/interfaces/{iid}/requirements` |  |  |  |
| `DELETE /api/studies/{study_id}/interfaces/{interface_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/interfaces/{interface_id}` | yes | `version` (L) | yes |
| `GET /api/studies/{study_id}/ird-dataset` |  |  | yes |
| `GET /api/studies/{study_id}/kb-staleness` |  |  | yes |
| `POST /api/studies/{study_id}/kb-staleness/mark` | yes |  | yes |
| `GET /api/studies/{study_id}/key-numbers` |  |  | yes |
| `GET /api/studies/{study_id}/link-budgets` |  |  | yes |
| `POST /api/studies/{study_id}/link-budgets` | yes |  | yes |
| `POST /api/studies/{study_id}/link-budgets/compute` | yes |  |  |
| `POST /api/studies/{study_id}/link-budgets/licensing-sync` | yes |  | yes |
| `DELETE /api/studies/{study_id}/link-budgets/{case_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/link-budgets/{case_id}` | yes |  | yes |
| `POST /api/studies/{study_id}/link-budgets/{case_id}/apply` | yes |  |  |
| `GET /api/studies/{study_id}/margin-policy` |  |  | yes |
| `PUT /api/studies/{study_id}/margin-policy` | yes |  | yes |
| `PATCH /api/studies/{study_id}/mission` | yes |  | yes |
| `POST /api/studies/{study_id}/mission/choice` | yes |  | yes |
| `GET /api/studies/{study_id}/mission/choices` |  |  | yes |
| `POST /api/studies/{study_id}/mode-transitions` | yes |  | yes |
| `DELETE /api/studies/{study_id}/mode-transitions/{tid}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/mode-transitions/{tid}` | yes |  | yes |
| `GET /api/studies/{study_id}/modes` |  |  | yes |
| `POST /api/studies/{study_id}/modes` | yes |  | yes |
| `GET /api/studies/{study_id}/modes/data-chain` |  |  | yes |
| `GET /api/studies/{study_id}/modes/dissipation` |  |  | yes |
| `GET /api/studies/{study_id}/modes/energy` |  |  | yes |
| `POST /api/studies/{study_id}/modes/members/accept-all` | yes |  | yes |
| `POST /api/studies/{study_id}/modes/propose` | yes |  | yes |
| `GET /api/studies/{study_id}/modes/share-proposals` |  |  | yes |
| `POST /api/studies/{study_id}/modes/share-proposals/accept` | yes |  | yes |
| `POST /api/studies/{study_id}/modes/template` | yes |  | yes |
| `DELETE /api/studies/{study_id}/modes/{mode_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/modes/{mode_id}` | yes |  | yes |
| `PUT /api/studies/{study_id}/modes/{mode_id}/members/{element_id}` | yes |  |  |
| `GET /api/studies/{study_id}/moes` |  |  | yes |
| `POST /api/studies/{study_id}/moes` | yes |  | yes |
| `DELETE /api/studies/{study_id}/moes/{moe_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/moes/{moe_id}` | yes |  | yes |
| `GET /api/studies/{study_id}/negotiations` |  |  | yes |
| `POST /api/studies/{study_id}/negotiations` | yes |  | yes |
| `DELETE /api/studies/{study_id}/negotiations/{record_id}` | yes |  | yes |
| `GET /api/studies/{study_id}/negotiations/{record_id}` |  |  | yes |
| `PATCH /api/studies/{study_id}/negotiations/{record_id}` | yes |  | yes |
| `POST /api/studies/{study_id}/negotiations/{record_id}/reopen` | yes |  | yes |
| `POST /api/studies/{study_id}/negotiations/{record_id}/signoff` | yes |  | yes |
| `GET /api/studies/{study_id}/open-items` |  |  | yes |
| `POST /api/studies/{study_id}/open-items` | yes |  | yes |
| `POST /api/studies/{study_id}/open-items/import` | yes |  | yes |
| `PATCH /api/studies/{study_id}/open-items/{item_id}` | yes |  | yes |
| `POST /api/studies/{study_id}/open-items/{item_id}/raise` | yes |  |  |
| `GET /api/studies/{study_id}/options` |  |  | yes |
| `POST /api/studies/{study_id}/options` | yes |  | yes |
| `GET /api/studies/{study_id}/options/compare` |  |  | yes |
| `GET /api/studies/{study_id}/options/{option_id}/overrides` |  |  |  |
| `GET /api/studies/{study_id}/parameters` |  |  | yes |
| `GET /api/studies/{study_id}/parameters/graph` |  |  | yes |
| `POST /api/studies/{study_id}/parameters/recompute` | yes |  | yes |
| `GET /api/studies/{study_id}/phase` |  |  | yes |
| `GET /api/studies/{study_id}/phase/deliverables` |  |  | yes |
| `POST /api/studies/{study_id}/populate-subsystems` | yes |  | yes |
| `GET /api/studies/{study_id}/product-tree/check` |  |  | yes |
| `POST /api/studies/{study_id}/product-tree/default` | yes |  | yes |
| `POST /api/studies/{study_id}/product-tree/migrate` | yes |  | yes |
| `POST /api/studies/{study_id}/push/comet` | yes |  | yes |
| `GET /api/studies/{study_id}/readiness` |  |  | yes |
| `GET /api/studies/{study_id}/realizations` |  |  | yes |
| `GET /api/studies/{study_id}/relations` |  |  | yes |
| `GET /api/studies/{study_id}/reliability` |  |  | yes |
| `PATCH /api/studies/{study_id}/reliability/blocks/{block_id}` | yes |  |  |
| `GET /api/studies/{study_id}/reliability/evidence` |  |  | yes |
| `PUT /api/studies/{study_id}/reliability/horizon` | yes |  | yes |
| `POST /api/studies/{study_id}/reliability/run` | yes |  | yes |
| `GET /api/studies/{study_id}/requirements/allocation-sync` |  |  | yes |
| `POST /api/studies/{study_id}/requirements/allocation-sync` | yes |  | yes |
| `GET /api/studies/{study_id}/requirements/bindings` |  |  | yes |
| `POST /api/studies/{study_id}/requirements/bindings/accept` | yes |  | yes |
| `GET /api/studies/{study_id}/requirements/counts` |  |  | yes |
| `GET /api/studies/{study_id}/requirements/coverage` |  |  | yes |
| `GET /api/studies/{study_id}/requirements/function-coverage` |  |  | yes |
| `GET /api/studies/{study_id}/requirements/function-links` |  |  | yes |
| `POST /api/studies/{study_id}/requirements/import` | yes |  | yes |
| `GET /api/studies/{study_id}/requirements/ts-rows` |  |  | yes |
| `GET /api/studies/{study_id}/review-packs` |  |  | yes |
| `GET /api/studies/{study_id}/rids` |  |  | yes |
| `DELETE /api/studies/{study_id}/rids/{rid_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/rids/{rid_id}` | yes |  | yes |
| `GET /api/studies/{study_id}/risks` |  |  | yes |
| `POST /api/studies/{study_id}/risks` | yes |  | yes |
| `POST /api/studies/{study_id}/risks/bulk-update` | yes |  | yes |
| `POST /api/studies/{study_id}/risks/import` | yes |  | yes |
| `DELETE /api/studies/{study_id}/risks/{risk_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/risks/{risk_id}` | yes |  | yes |
| `GET /api/studies/{study_id}/rollup` |  |  | yes |
| `GET /api/studies/{study_id}/rules/cds` |  |  | yes |
| `GET /api/studies/{study_id}/rules/fmeca-skeleton` |  |  | yes |
| `GET /api/studies/{study_id}/rules/gates/{gate}` |  |  | yes |
| `GET /api/studies/{study_id}/rules/margin-ladder` |  |  | yes |
| `GET /api/studies/{study_id}/rules/margins` |  |  | yes |
| `GET /api/studies/{study_id}/rules/requirements-quality` |  |  | yes |
| `GET /api/studies/{study_id}/rules/summary` |  |  | yes |
| `GET /api/studies/{study_id}/rules/verification-defaults` |  |  | yes |
| `POST /api/studies/{study_id}/rules/verification-defaults/apply` | yes |  | yes |
| `GET /api/studies/{study_id}/schedule` |  |  | yes |
| `POST /api/studies/{study_id}/schedule/propose` | yes |  | yes |
| `PUT /api/studies/{study_id}/schedule/settings` | yes |  | yes |
| `POST /api/studies/{study_id}/schedule/{kind}` | yes |  | yes |
| `DELETE /api/studies/{study_id}/schedule/{kind}/{row_id}` | yes |  |  |
| `PATCH /api/studies/{study_id}/schedule/{kind}/{row_id}` | yes |  |  |
| `POST /api/studies/{study_id}/seed-elements` | yes |  | yes |
| `GET /api/studies/{study_id}/semp/issue` |  |  | yes |
| `POST /api/studies/{study_id}/semp/issue` | yes |  | yes |
| `GET /api/studies/{study_id}/sensitivity` |  |  | yes |
| `GET /api/studies/{study_id}/sensitivity/altitude` |  |  | yes |
| `POST /api/studies/{study_id}/spacecraft` | yes |  | yes |
| `GET /api/studies/{study_id}/stack` |  |  | yes |
| `POST /api/studies/{study_id}/stack/approve` | yes |  | yes |
| `POST /api/studies/{study_id}/stack/auto-place` | yes |  | yes |
| `GET /api/studies/{study_id}/stack/geometry` |  |  | yes |
| `POST /api/studies/{study_id}/stack/preview` | yes |  | yes |
| `PUT /api/studies/{study_id}/stack/proposal` | yes | `base_version` (L) | yes |
| `POST /api/studies/{study_id}/stack/reject` | yes |  | yes |
| `GET /api/studies/{study_id}/stakeholders` |  |  | yes |
| `POST /api/studies/{study_id}/stakeholders/import` | yes |  | yes |
| `PUT /api/studies/{study_id}/stakeholders/{stakeholder_id}` | yes |  | yes |
| `GET /api/studies/{study_id}/team` |  |  | yes |
| `POST /api/studies/{study_id}/team/active` | yes |  | yes |
| `POST /api/studies/{study_id}/team/answer` | yes |  | yes |
| `POST /api/studies/{study_id}/team/claim` | yes |  | yes |
| `GET /api/studies/{study_id}/team/decisions` |  |  | yes |
| `POST /api/studies/{study_id}/team/decisions` | yes |  | yes |
| `GET /api/studies/{study_id}/team/decisions/export` |  |  | yes |
| `POST /api/studies/{study_id}/team/decisions/import-logbook` | yes |  | yes |
| `PATCH /api/studies/{study_id}/team/decisions/{entry_id}` | yes |  | yes |
| `GET /api/studies/{study_id}/team/events` |  |  | yes |
| `POST /api/studies/{study_id}/team/hand` | yes |  | yes |
| `POST /api/studies/{study_id}/team/heartbeat` | yes |  |  |
| `GET /api/studies/{study_id}/team/ledger` |  |  | yes |
| `GET /api/studies/{study_id}/team/level` |  |  | yes |
| `PUT /api/studies/{study_id}/team/level` | yes |  | yes |
| `POST /api/studies/{study_id}/team/lock` | yes |  | yes |
| `GET /api/studies/{study_id}/team/next` |  |  | yes |
| `GET /api/studies/{study_id}/team/ownership` |  |  | yes |
| `GET /api/studies/{study_id}/team/pending` |  |  | yes |
| `POST /api/studies/{study_id}/team/pending/{pc_id}/accept` | yes |  |  |
| `POST /api/studies/{study_id}/team/pending/{pc_id}/reject` | yes |  |  |
| `POST /api/studies/{study_id}/team/pending/{pc_id}/withdraw` | yes |  |  |
| `GET /api/studies/{study_id}/team/people` |  |  |  |
| `POST /api/studies/{study_id}/team/preset` | yes |  | yes |
| `GET /api/studies/{study_id}/team/proposals` |  |  | yes |
| `POST /api/studies/{study_id}/team/proposals` | yes |  | yes |
| `POST /api/studies/{study_id}/team/proposals/{pc_id}/comments` | yes |  |  |
| `POST /api/studies/{study_id}/team/proposals/{pc_id}/decide` | yes |  | yes |
| `POST /api/studies/{study_id}/team/proposals/{pc_id}/withdraw` | yes |  |  |
| `POST /api/studies/{study_id}/team/reassign` | yes |  | yes |
| `POST /api/studies/{study_id}/team/release` | yes |  | yes |
| `POST /api/studies/{study_id}/team/request` | yes |  | yes |
| `POST /api/studies/{study_id}/team/role/active` | yes |  | yes |
| `GET /api/studies/{study_id}/team/roles` |  |  |  |
| `POST /api/studies/{study_id}/team/roles/assign` | yes |  | yes |
| `POST /api/studies/{study_id}/team/roles/assign-all` | yes |  | yes |
| `GET /api/studies/{study_id}/team/roles/plans` |  |  | yes |
| `POST /api/studies/{study_id}/team/roles/plans` | yes |  | yes |
| `DELETE /api/studies/{study_id}/team/roles/plans/{plan_id}` | yes |  |  |
| `POST /api/studies/{study_id}/team/roles/plans/{plan_id}/apply` | yes |  |  |
| `POST /api/studies/{study_id}/team/roles/sync` | yes |  | yes |
| `POST /api/studies/{study_id}/team/roster` | yes |  | yes |
| `DELETE /api/studies/{study_id}/team/roster/{person_id:path}` | yes |  |  |
| `GET /api/studies/{study_id}/team/scope` |  |  | yes |
| `POST /api/studies/{study_id}/team/settings` | yes |  | yes |
| `GET /api/studies/{study_id}/team/snapshots` |  |  | yes |
| `POST /api/studies/{study_id}/team/snapshots` | yes |  | yes |
| `DELETE /api/studies/{study_id}/team/subscriptions` | yes |  | yes |
| `GET /api/studies/{study_id}/team/subscriptions` |  |  | yes |
| `POST /api/studies/{study_id}/team/subscriptions` | yes |  | yes |
| `POST /api/studies/{study_id}/team/subscriptions/seen` | yes |  | yes |
| `DELETE /api/studies/{study_id}/team/wanted` | yes |  | yes |
| `POST /api/studies/{study_id}/team/wanted` | yes |  | yes |
| `POST /api/studies/{study_id}/team/wanted/provide` | yes |  |  |
| `GET /api/studies/{study_id}/test-plan` |  |  | yes |
| `POST /api/studies/{study_id}/test-plan/campaigns` | yes |  |  |
| `GET /api/studies/{study_id}/test-plan/draft` |  |  | yes |
| `GET /api/studies/{study_id}/test-plan/handoff` |  |  |  |
| `POST /api/studies/{study_id}/test-plan/merge` | yes |  | yes |
| `PUT /api/studies/{study_id}/test-plan/order` | yes |  | yes |
| `PUT /api/studies/{study_id}/test-plan/philosophy` | yes |  | yes |
| `POST /api/studies/{study_id}/test-plan/propose` | yes |  | yes |
| `GET /api/studies/{study_id}/thermal-model` |  |  | yes |
| `PATCH /api/studies/{study_id}/thermal-model/cases/{case_id}` | yes |  |  |
| `PATCH /api/studies/{study_id}/thermal-model/couplings/{coupling_id}` | yes |  |  |
| `GET /api/studies/{study_id}/thermal-model/evidence` |  |  | yes |
| `POST /api/studies/{study_id}/thermal-model/heaters/accept` | yes |  | yes |
| `POST /api/studies/{study_id}/thermal-model/nodes` | yes |  | yes |
| `PATCH /api/studies/{study_id}/thermal-model/nodes/{node_id}` | yes |  |  |
| `POST /api/studies/{study_id}/thermal-model/propose` | yes |  | yes |
| `POST /api/studies/{study_id}/thermal-model/run` | yes |  | yes |
| `GET /api/studies/{study_id}/traceability/tree` |  |  | yes |
| `GET /api/studies/{study_id}/trades` |  |  | yes |
| `POST /api/studies/{study_id}/trades` | yes |  | yes |
| `POST /api/studies/{study_id}/trades/from-tool` | yes |  | yes |
| `POST /api/studies/{study_id}/trades/import` | yes |  | yes |
| `POST /api/studies/{study_id}/trades/report` | yes |  | yes |
| `GET /api/studies/{study_id}/trades/summary` |  |  | yes |
| `DELETE /api/studies/{study_id}/trades/{trade_id}` | yes |  | yes |
| `GET /api/studies/{study_id}/trades/{trade_id}` |  |  | yes |
| `PUT /api/studies/{study_id}/trades/{trade_id}` | yes | `version` (L) | yes |
| `PUT /api/studies/{study_id}/trades/{trade_id}/condition` | yes |  | yes |
| `POST /api/studies/{study_id}/trades/{trade_id}/decision` | yes |  | yes |
| `GET /api/studies/{study_id}/validation/activities` |  |  | yes |
| `POST /api/studies/{study_id}/validation/activities` | yes |  | yes |
| `DELETE /api/studies/{study_id}/validation/activities/{activity_id}` | yes |  | yes |
| `PATCH /api/studies/{study_id}/validation/activities/{activity_id}` | yes |  | yes |
| `GET /api/studies/{study_id}/validation/coverage` |  |  | yes |
| `POST /api/studies/{study_id}/validation/import` | yes |  | yes |
| `GET /api/studies/{study_id}/validation/need-validation` |  |  | yes |
| `POST /api/studies/{study_id}/validation/propose` | yes |  | yes |
| `GET /api/studies/{study_id}/verification-items` |  |  | yes |
| `GET /api/studies/{study_id}/verification/export` |  |  | yes |
| `GET /api/studies/{study_id}/verification/matrix` |  |  | yes |
| `GET /api/studies/{study_id}/verification/summary` |  |  | yes |
| `GET /api/templates/` |  |  |  |
| `GET /api/templates/{template_id}` |  |  |  |
| `POST /api/templates/{template_id}/instantiate` | yes |  | yes |
| `DELETE /api/test-plan/campaigns/{cid}` | yes |  | yes |
| `PATCH /api/test-plan/campaigns/{cid}` | yes |  | yes |
| `POST /api/test-plan/campaigns/{cid}/agree` | yes |  |  |
| `POST /api/test-plan/campaigns/{cid}/entries` | yes |  | yes |
| `POST /api/test-plan/campaigns/{cid}/split` | yes |  |  |
| `POST /api/thermal/analyze` | yes |  |  |
| `GET /api/thermal/studies/{study_id}/cases` |  |  | yes |
| `GET /api/thermal/studies/{study_id}/orbit-season` |  |  | yes |
| `POST /api/thermal/transient` | yes |  |  |
| `DELETE /api/verification-entries/{eid}` | yes |  | yes |
| `PATCH /api/verification-entries/{eid}` | yes |  | yes |
| `GET /api/verification-items/{item_id}` |  |  | yes |
| `PATCH /api/verification-items/{item_id}` | yes |  | yes |
| `POST /api/verification-items/{item_id}/evidence` | yes |  |  |
| `GET /api/whoami` |  |  |  |
| `WS /ws/session/{session_id}` | socket |  |  |
| `WS /ws/study/{study_id}` | socket |  |  |
| `GET /ws/study/{study_id}/contributors` |  |  |  |
