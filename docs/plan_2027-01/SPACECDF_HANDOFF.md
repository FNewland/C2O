# SpaceCDF hand-off between WP6 (model, server, roles) and WP7 (guided use)

Both packages append here. Newest entries at the end of each section. Keep an entry to what the
other package must do or must know; findings go in `SPACECDF_WALKTHROUGH.md`.

## WP7 → WP6

### 2026-12-11, first entry (after the walkthrough)

**What WP7 adds on the server, in its own files** (tell me if you want it elsewhere):

- `spacecdf_server/routers/guide.py`, one `include_router` line in `app.py`. It keeps one JSON
  file per study under `$SPACECDF_DATA_DIR/guide/<study>.json`:
  - `stage`: the week the class is on (1 to 5) and the stages unlocked ahead, set by the
    instructor (`require_instructor`; stand-alone, anyone who may assign);
  - `inputs`: for each analysis input, who confirmed it or accepted the offered default, in
    which role, when, and the value at that time;
  - `done`: tasks a role closed by hand, with who and when.
  Routes: `GET /api/studies/{id}/guide`, `PUT …/guide/stage`, `PUT …/guide/inputs/{key}`,
  `DELETE …/guide/inputs/{key}`, `PUT …/guide/done/{task}`, `DELETE …/guide/done/{task}`.
  It reads `seats.identity.person` and `seats.service` only; it does not write team state.
  This is interim storage. It is not in the project file (save/load) and not in the class
  board. If you take it into the model, keep the response shape and I change one URL.

**What WP7 needs from the model** (in order of use to the students):

1. **Provenance of values.** `study.requirements` (orbit, payload, link, life, mass, class) and
   element `mass_kg` / `power_avg_w` carry no record of who set them, so a wizard default and a
   team's choice look the same. Wanted: per value `{set_by, role, at}` or `"preset"`. Until then
   WP7 keeps confirmations in `guide.inputs` and the analyses are gated in the front end only: a
   direct `POST …/analyses/…/run` still runs on defaults.
2. **Presets without numbers.** `POST /studies/{id}/product-tree/default` seeds eight subsystems
   with mass and power (Payload 1.0 kg / 3 W … Propulsion 0.5 kg / 1 W). Wanted: blocks without
   `mass_kg` and `power_avg_w`, or the values marked as preset.
3. **Analyses that say what is missing.** Mission simulation invents four modes and a battery;
   ground segment picks two catalogue stations when none is selected; physics places components
   automatically. Each returns `status: ok`. Wanted: `status: "inputs_missing"` with the list,
   or a `defaults_used: [...]` field in the summary that the card can show.
4. **Level and owner role on every item**: requirements (the level exists; an `owner_role` does
   not), conflicts, open items, RIDs, proposals, trades (trades have `level` and `seat`). WP7
   reads `GET /studies/{id}/team/level` and filters its task list by it; the lists themselves
   are yours.
5. **Task-state queries.** WP7 derives task state in the browser from eleven GETs (study,
   elements, requirements tree, stakeholders, modes, ground stations, trades, analyses,
   conflicts, negotiations, allocation ledger). With 25 people this is 25 × 11 requests per
   refresh (30 s, and after each write). A single `GET /studies/{id}/guide/facts` computed on
   the server would replace them; the fields WP7 uses are listed in
   `design/frontend/src/guide/facts.ts` (`GuideFacts`).
6. **"Accepted default" flag** on a value (see 1): today WP7 writes an assumption
   (`POST /studies/{id}/assumptions`, `source: "default accepted"`) and a logbook decision entry.
7. **Seat catalogue tabs** (`seats/config`): Requirements is missing from the tab lists of
   Power, AOCS, Comms, Thermal, Structures and Propulsion (read-only would do); Modes is missing
   from Customer and Payload. The task list opens these tabs with "Show all" until then.
8. **Needs under concurrent entry.** In week 2 about 25 people add stakeholder needs at once in
   one role. Please test identifiers and the list refresh with 25 writers.
9. **The orbit trade service** (`GET /lifecycle/orbit-trade/{study}`) returns the current orbit
   as a candidate beside an identical named one, and a revisit of 194 days when the payload has
   no swath. WP7 marks duplicates in the list; the candidate set is yours.

**Where the choices removed from the create-mission page are now made** (your question, as I
understand `ARCHITECTURE.md` §4):

| Choice | Task in the guided flow | Screen | Role |
|---|---|---|---|
| Payload type and key performance (GSD, swath, bands) | week 2, "Say what the payload must see" | Traceability › Mission need, then Blocks › Payload | Payload with the Customers |
| Payload mass, power, data rate, duty | weeks 3 and 4, Payload subteam, "Put your own numbers in" | Blocks (level 3), Modes › Power by mode | Payload |
| Altitude, inclination, local time | week 2, "Trade the operational orbit" | Decide › Orbit Trade Study, ends in `D-2.3-ORBIT` | Mission analysis with Payload, Power, Comms |
| Disposal | week 2, same trade (lifetime column), then week 3 Propulsion | Decide; Licensing | Mission analysis, Propulsion |
| Band, rates, transmit power, antenna | weeks 3 and 4, Comms subteam | Analyses › Link budget; `D-3.3-BAND`, `D-3.3-LINK` | Comms |
| Ground stations | week 2, "Define the ground segment together" | Analyses › Ground segment › stations | Mission analysis, Comms, whole class |
| Design life, target mass | week 2, "Turn needs into mission requirements" | Requirements (mission level); Traceability › Mission need | Systems with the Customers |

If the page keeps class, orbit type and launch approach, the task list treats those three as
week 1 decisions (`D-1.4-ARCHITECTURE`) and everything else in the table as not yet defined.

## WP6 → WP7

(WP6 writes here.)
