# The parameter register

**Written:** 2026-12-16, with the first build (branch `parameter-register`).
**Decisions (Franz Newland, 16 December 2026):** the register lives in SpaceCDF, which is the design
authority, and the tools site reads from it. A change to a registered value: the owning seat agrees,
the systems engineer decides, the instructor can override. Anyone on the team can raise a request for
change. The register is built before any AI coaching.
**Related:** `TOOLS_WEB.md` §11 (case metadata and seeding), `workflow/WORKFLOW_AND_NAVIGATION.md` §2.3
(how a seed works) and §3.3 (who may approve), `design/docs/` (seats, proposals, gates).

A French summary is at the end.

## 1. The problem

A team typed the same value in many places: the whole-spacecraft mass in about ten engineering tools,
the orbit altitude in seven, the drag area in four, the mission life in three. SpaceCDF, the tools site
(one YAML case per tool per person) and the simulator configuration are separate stores. Four things
were asked for: each parameter set once; a master list showing who may change each; a log of requests
for change; and the history of each parameter as the design matures, so that mass and power can be
plotted against time.

## 2. What already existed, and what was reused

| Existing | Used for |
|---|---|
| The roll-up (`services/rollup.py`), the key numbers (`services/key_numbers.py`), the analysis context (`services/analysis_context.py`), the mass properties and the stack envelope | The values. The register reads them where they are; it keeps no copy. |
| The mission definition (`study.requirements`, `services/mission_definition.py`) | Orbit, lifetime, mass target, link rates and frequencies. A change from the register is written with `apply_mission_patch`, the code of the mission definition editor. |
| Seats and ownership (`configs/seats.yaml`, `seats/config.py`, `seats/service.py`) | The owning seat of each parameter, and which seat carries it in a small team (`resolve_in_study`). |
| Pending changes and proposals (`pending_changes`, `seats/proposals.py`, `seats/store.py`) | A request for change is a `pending_changes` row of kind `register`. It appears in the team's Proposals list like any other proposal. |
| The decision log (`decision_log`) and the seat events (`seat_events`) | Each request and each decision is written to both, as proposals already are. |
| Gate baselines (`gate_baselines`) | The status "baselined", the markers on the plots, and the back-fill. |
| The project file (`services/project_file.py`) | The new table has a `study_id`, so it is exported and imported with the study without any change there. |
| Seeds and case metadata on the tools side (`c2o_core.seed`, `seeded_from`, `c2o_web.runner`) | The provenance of a value a case takes from the register is a `seeded_from` row with `tool: spacecdf`. |

Confirmed from the code before anything was designed: within a study most of the machinery existed. The
three gaps were the ones expected: no single view, no value history that can be plotted, and no bridge
to the tools site. One further gap appeared: the existing proposal rule ("the owning role, or Systems, or
the instructor accepts") is one step, where the decision of 16 December asks for two (owner, then Systems).

## 3. What was added

### 3.1 The list: `design/configs/parameter_register.yaml`

44 parameters, as data. Each has a key, a name in English and French, a unit, a quantity kind, a
discipline, a default owning seat, where its value comes from, and the tools that read it.

| Where the value comes from | Count | Parameters |
|---|---|---|
| Computed by SpaceCDF (read only) | 21 | dry mass (best estimate, with maturity margins, with system margin), mass limit, form factor, envelope sides X, Y and Z, orbit period, eclipse fraction, inertia Ixx, Iyy and Izz, sum of unit loads, orbit-average load (with and without margins), peak load, solar array power at end of life, battery capacity, data to downlink per day, downlink capacity per day |
| Mission definition (changed by request) | 12 | mass target, orbit type, altitude, inclination, eccentricity, local time of the ascending node, design life, duration of operations, downlink and uplink data rate, downlink and uplink frequency |
| Typed in the register (changed by request) | 11 | propellant mass, drag area, drag coefficient, bus voltage, lowest and highest operating temperature, lowest and highest survival temperature, axial and lateral quasi-static load factor, lowest natural frequency required by the launcher |

So 33 of 44 are fed without typing in the register, and 11 are typed there because nothing else in
SpaceCDF holds them.

A value SpaceCDF cannot give yet is reported as unknown (`null`), never as zero. A study with no
equipment has an unknown mass; a structure with no powered unit has a known power of 0 W.

### 3.2 One table: `register_samples`

`db/models_register.py`. Append-only. One row each time a registered value changes, with the value, the
time, the per-parameter version, the cause (`initial`, `recompute`, `direct`, `request`, `override`,
`backfill`, `seed`), who and which seat, and the request it came from. One marker row per parameter
each time a baseline is saved. The current value of a typed parameter is its latest row, so the same
table is both the store of the typed values and the history of all of them. No other table was added.

### 3.3 The service and the routes

`services/parameter_register.py`, `routers/register.py` (under `/api`):

| Route | What |
|---|---|
| `GET /studies/{id}/register` | the master list: value, unit, source, status, owning seat, who may change it, last change, open requests, tools that read it |
| `GET /studies/{id}/register/parameters/{key}` | one parameter: every value it has had, its baselines, its requests (rejected ones included), its history |
| `GET /studies/{id}/register/history?keys=a,b` | time series of one or more parameters (value, time, who, cause, request, the baseline it came after), with the gate and baseline markers |
| `GET /studies/{id}/register/requests` | the log of requests for change |
| `GET /studies/{id}/register/export` | "mission values" for the tools site (JSON or YAML) |
| `POST /studies/{id}/team/register/requests` | raise a request `{key, value, reason}` |
| `POST …/requests/{rid}/agree` | the owning seat agrees or objects |
| `POST …/requests/{rid}/decide` | Systems approves or rejects; the instructor overrides |
| `POST …/requests/{rid}/withdraw` | the author withdraws |
| `PUT /studies/{id}/team/register/parameters/{key}` | set a value without a request (instructor, or a study without seats) |
| `POST /studies/{id}/team/register/sample` | record the current values now |
| `POST /instructor/register-example` | create the EOSAT-1 example study (instructor) |

### 3.4 The page

`design/frontend/src/register/`. Opened with **Parameter register** in the app bar of a study. One
page: the list with filters (discipline, owning seat, status, text, open requests only); a plot that
overlays the history of the parameters ticked in the list, with gate and baseline markers (parameters
of different units get separate charts, so no axis is shared by two units); the log of requests; and,
for the selected parameter, who may change it, the request form, its open requests with the buttons the
person may use, its history chart and its value log. English and French.

## 4. The rule for a change

| Step | Who | Notes |
|---|---|---|
| Raise a request | anyone holding a seat in the study, and the instructor | not an observer; not while the study is frozen; a reason is required; a second open request for the same value is refused |
| Agree or object | the owning seat (the seat that carries it in this team), or the instructor | an objection needs a reason; the answer can change until the decision |
| Approve | the systems engineer, once the owning seat has agreed | when Systems is itself the owning seat one step is enough |
| Reject | the systems engineer, at any time | a reason is required |
| Override | the instructor | approves or rejects at any time, and may set a value without a request; logged as `override` |
| Set without a request | nobody on the team, the systems engineer included | in a study without seats (a laptop) anyone sets a value, as everywhere else in SpaceCDF |

An approved request sets the value where it lives and records it under the request. A value that
moves with it (the Sun-synchronous inclination that SpaceCDF recomputes when the altitude changes) is
recorded as computed, with a reference to the same request.

**Direct edits (owner decision, 16 December 2026; built 17 December).** Until a study has a saved gate
baseline, the mission definition editor, the orbit trade's Apply and the link budget's Apply write a
registered value directly, as before: the first weeks are exploration. From the first saved baseline,
such an edit is refused (`409`, code `register_request_required`, nothing changed) and the page offers to
raise the request in its place, with the values the edit asked for. The instructor still writes
directly, and so does anyone in a study without seats. A field of the mission definition that is not in
the register, and a registered field sent with its present value, are not affected.
(`services/parameter_register.py` `direct_edit_block`, `routers/studies.py` `update_mission`,
`frontend/src/register/RegisterGate.tsx`; tests `tests/test_api/test_register_direct_edit.py`.)

Computed parameters take no request: the request belongs to what they are computed from. The older
routes cannot be used to go round the rule: the pending-change inbox refuses a register request, and
the proposals route applies the register's rule.

## 5. History and sampling

- **From now on.** Every change is recorded: a request, an override, a direct set. Computed values are
  sampled two seconds after any design change (a hook in the study broadcast, `note_mutation`; one
  sample per burst of edits; switched off with `SPACECDF_REGISTER_AUTOSAMPLE=0`). Reading the list and
  taking the export also record whatever moved. The two data-budget values need the contact
  prediction; they are sampled by **Record the values now** and by the export, not after every edit.
- **Baselines.** When a gate baseline is saved, every parameter with a value gets a marker. A parameter
  is "baselined" while its value is the one of the last baseline, "working" otherwise.
- **Back-fill.** The first sample of a study that already has saved baselines fills its log from them:
  each baseline snapshot holds the mission definition and the element list of its date, so the mission
  values and the mass roll-up of that date are recorded with a marker. Not back-filled: values between
  baselines; power, data, inertia and typed values (no stored row holds them at a past time; the edit
  trail records single fields, not the whole state a roll-up needs); the design-loop snapshots
  (`design_states`, `parameter_edits`), which hold the agents' figures, not the element roll-up.

## 6. The bridge to the tools site

### 6.1 Route chosen: export and import

SpaceCDF exports; the person downloads the file from the register page and loads it on the tools site
(**Mission values from SpaceCDF** on every tool page). It is kept in their own workspace
(`ws/<h>/register.json`), private to them, and purged with the workspace. The tools server never calls
SpaceCDF. In a study with seats the export is given only to its team (a person who holds a seat or is on
its roster) and to the instructor.

### 6.2 The export format: `c2o.register.mission_values/1`

```yaml
schema: c2o.register.mission_values/1
study: {id: 1ab34d0b, name: "EOSAT-1"}
exported_at: "2026-12-16T15:07:27+00:00"
version: 57                 # count of values recorded so far: rises with every change
parameters:
  orbit.altitude_km:
    value: 513.0            # null when SpaceCDF has no value yet
    unit: km
    status: baselined       # working | baselined | unknown
    baseline: pdr
    version: 1              # the n-th value this parameter has had
    changed_at: "2026-09-14T15:00:00+00:00"
    name: {en: "Orbit altitude", fr: "Altitude de l'orbite"}
    kind: length
    source: mission
    owner: mission_analyst
```

### 6.3 A case that takes its value from the register

A case writes a reference in place of the typed number, as it writes `{eosat1: …}` for a configuration
value:

```yaml
orbit:
  altitude: {register: orbit.altitude_km}
```

Before a run, the tools site replaces each reference by the register value in the copy the tool reads
(`"513 km"`; a pure number for a value without unit) and records what the run used in its
`status.json`, with a `seeded_from` row (`tool: spacecdf`). The saved case keeps the reference, so the
next run takes the value the register has then. No tool was changed: each still reads a typed
quantity. A run is refused, with the reason, when no mission values are loaded or a referenced value is
unknown. On the command line: `c2o-core register resolve case.yaml --register mission_values.json`.

The reference is resolved by the site and not by each tool because most tools test for `{eosat1: …}`
with their own code; a new form read by `c2o_core.casefile` alone would have reached only some of them.

### 6.4 The two flags

- **A typed value differs from the register.** `c2o_core.register.BINDINGS` names, per case schema, the
  fields known to hold a register parameter (25 case schemas of 13 tools, 52 fields, each checked against the
  EOSAT-1 worked example's cases). For such a field holding a typed value, the section shows the two
  values and whether they differ (units are converted first), with **Use the register value**, which
  replaces the number by the reference.
- **The register has moved since the case last ran.** Each run records the register values it took. The
  section compares them with the values loaded now and names each one that changed.

### 6.5 Proposal: a direct link

The two services run as separate containers behind one sign-in (`sim/docker/compose.yaml`). A direct
link would let the tools site fetch `GET /api/studies/{id}/register/export` from `http://spacecdf:8000`
when a case is opened or run, so nothing is downloaded and loaded by hand. It was not built, for three
reasons that need a ruling or more work:

1. SpaceCDF trusts the `X-Goog-Authenticated-User-Email` header as it arrives (the firewall admits only
   the load balancer). A call from the tools container would have to carry that header for the person,
   so the tools container, which runs people's case files in child processes, would hold the means to
   speak as anyone. Today nothing in it calls SpaceCDF.
2. The tools container is on the ground profile and SpaceCDF on the design profile; they do not always
   run together, and the tools site would need a setting for where SpaceCDF is and what to do without it.
3. A person can be on several studies: the link needs a study chooser and a membership check on every
   call.

A sound version: SpaceCDF verifies the signed IAP assertion (`X-Goog-IAP-JWT-Assertion`, as
`c2o_web.auth` already does) on the export route and the tools site forwards the person's own assertion,
so the tools container never mints an identity; or SpaceCDF issues a short-lived, study-scoped,
read-only token on the register page that the person pastes once. Either keeps a study closed to
people outside its team.

## 7. The worked example

`design/configs/examples/eosat1_register.yaml` enters the worked example's SpaceCDF study (the same
template and product tree as `tools/missions/eosat1/cases/spacecdf/eosat1_study.yaml`; a test compares
the two) in stages, one subsystem at a time, and `services/register_example.py` replays it through the
ordinary routes, sampling the register after each stage at the stage's date. The history is therefore
computed: 4.648 kg best estimate at the end, in six steps; the mass limit falling from the template's
16 kg to the 6U limit of 12 kg when the structure is chosen; an approved request (mass target 16 to 12
kg) and a rejected one (altitude 513 to 550 km); three review markers. What is typed is listed at the
head of the YAML with its source: the dates (a teaching timeline), the seat names, and three figures of
the worked example (drag coefficient, drag area, propellant mass).

`python design/scripts/seed_register_example.py` with the server stopped, or
`POST /api/instructor/register-example` on a running server.

### 7.1 The worked example's cases against its register (17 December 2026)

`design/configs/examples/eosat1_mission_values.json` is the register export of this example (a test
rebuilds the example and compares). Set beside the worked example's tool cases, field by field
(57 bound fields in 29 cases):

| Register parameter | Register value | What the cases hold | Same? |
|---|---|---|---|
| Altitude | 513 km | 513 km in 15 fields (typed, or from `orbit.yaml`); 505.8 km in the two `mmod` cases (the mean altitude over the life) | yes, except `mmod` by intent |
| Inclination | 97.39 deg | 97.39 deg (from `orbit.yaml`) in 5 fields | yes |
| Design lifetime | 3 yr | 3 yr in 6 fields | yes |
| Drag coefficient | 2.2 | 2.2 in 3 fields | yes |
| Drag area | 0.07235 m2 | 0.07235 m2 in `orbenv`; 0.06 m2 in the two `adcsbud` cases (from `aocs.disturbances`) | no, in `adcsbud` |
| Propellant mass | 0.378 kg | 0.378 kg in 4 fields | yes |
| Envelope y, z | 226.3 mm, 366 mm | 226 mm, 366 mm (from `geometry.yaml`) | yes, to the millimetre |
| Envelope x | 100 mm | 113 mm (`launch_if` fit, with protrusions) | no, by intent |
| Orbit period | 5,693 s (94.88 min) | 94.488 min (`adcsbud` actuators) | no: 0.4 % apart |
| Dry mass with system margin | 6.219 kg | 12 kg, 12.03 kg or 12.378 kg in 9 fields (the simulator's spacecraft) | **no: a factor of two** |
| Launch load factors | not set | from the launch study `s1.e02` (3 fields), 10 and 17 g typed (`testlevels`) | register has no value |
| Downlink rate | not set | 128 kbit/s (from `ttc.yaml`) | register has no value |

The mass is the finding. The SpaceCDF study of the worked example carries the equipment its story enters
(4.648 kg best estimate, 6.219 kg with margins); the simulator's EOSAT-1, which the tools and the books
use, weighs about 12 kg. The two are the same mission in name and not the same spacecraft in mass.

**The cases were not moved to `{register: …}` references**, for two reasons. First, the mass above: moving
the nine mass fields would change results printed in the books. Second, a reference is resolved by the
tools site before a run; a tool run directly on a case file (the command line, and every tool's own test
suite) does not resolve it, so a case holding one would no longer run there. Both need a decision
(section 9, item 6) before the package, its checksums and the tools' tests are touched.

## 8. What is not done

- **Before the first baseline, direct edits stay free** (section 4). The register records such a change
  (cause `recompute`, with the person).
- **Tools without a bound field.** 52 fields of 13 tools are bound. `thermnet` and `sclink` take their
  values from the simulator configuration as a whole (`orbit.from: eosat1`, `from_eosat1:`), and the rest
  hold per-unit values, so they have no field that is one register parameter. `powerbal`'s orbit-average
  load was left unbound: the worked example runs it for several modes, and only one of them is the
  register's figure. Any case can still write `{register: key}` by hand.
- **The worked example's cases still read the simulator configuration** (section 7.1).
- **The case form editor** shows a reference as a small group with one text field; it has no picker of
  register keys.
- **The simulator configuration** is not fed from the register (nothing under `sim/` was changed), and
  the worked example's cases still read `sim/configs/eosat1` by `{eosat1: …}`. Whether the SpaceCDF
  simulator export and the register always give the same figures was not checked.
- **Inertia** is three scalars; the tools take a matrix, so no inertia field is bound.
- **Launch load factors, temperature limits and bus voltage** are typed: SpaceCDF holds per-unit
  temperature ranges and electrical rails, and a later step could derive these from them.
- **No direct link** between the two services (§6.5).
- **No AI coaching** (out of scope by decision).
- **Not verified:** the page on a phone; the register under two people deciding the same request at the
  same moment beyond the study lock the proposals already use; a full run of a real tool on the hosted
  tools site (the substitution was checked with `c2o-adcsbud` on the command line, same 13 NUMBERS rows
  as the typed case, and with the test tool through the site).

## 9. Decisions for the owner

1. **Direct edits.** Decided 16 December 2026 and built: free before the first saved baseline, a request
   after it (section 4).
2. **Requests against computed values.** Refused today, with the reason. An alternative is to accept
   them as requests without a value (a call to act on the equipment list).
3. **Who gets the export.** Today: the team and the instructor. Should observers and the customer seat
   get it?
4. **The direct link** (§6.5): which of the two sound versions, if either.
5. **Which mass the tools take.** The bindings point the whole-spacecraft mass at "dry mass with system
   margin". Some analyses want the best estimate, others the limit.
6. **The worked example's cases.** The bindings for the remaining tools are in. Moving the cases to
   `{register: …}` waits on two choices (section 7.1): which mass is the worked example's (the SpaceCDF
   study's 6.2 kg or the simulator's 12 kg; the other one has to change, or the nine mass fields stay as
   they are), and whether the tools should resolve a register reference when run directly on a file.

## 10. Files

```
design/configs/parameter_register.yaml                     the list
design/configs/examples/eosat1_register.yaml               the worked example's history, as stages
design/packages/spacecdf-server/src/spacecdf_server/
  db/models_register.py                                    register_samples
  services/parameter_register.py                           values, log, rule, export, back-fill
  services/register_example.py                             the EOSAT-1 example
  routers/register.py                                      the routes
  routers/ws.py, db/gate_baseline_repo.py                  hooks: sample after a change, mark a baseline
  seats/proposals.py, proposals_router.py, router.py       the older routes follow the register's rule
design/scripts/seed_register_example.py
design/frontend/src/register/                              the page (api.ts, RegisterPage.tsx, RegisterChart.tsx)
design/frontend/src/i18n/locales/fr.u_reg.json             its French
design/tests/test_api/test_parameter_register.py, test_register_example.py
tools/c2o_core/src/c2o_core/register.py                    the export reader, references, flags, bindings
tools/c2o_core/src/c2o_core/cli.py                         c2o-core register resolve | check
tools/c2o_web/src/c2o_web/mission_values.py                load, resolve for a run, flags
tools/c2o_web/src/c2o_web/static/register.js               the section on each tool page
tools/c2o_core/tests/test_c2o_core_register.py, tools/c2o_web/tests/test_c2o_web_register.py
```

---

## Résumé en français

**Le problème.** Une équipe saisissait la même valeur à de nombreux endroits : la masse du satellite dans
une dizaine d'outils, l'altitude dans sept, la surface de traînée dans quatre. SpaceCDF, le site des
outils et la configuration du simulateur étaient trois dépôts séparés.

**Ce qui existait et a été réutilisé.** Le cumul des masses et des puissances, les chiffres clés, la
définition de mission, les postes et la propriété des paramètres, les propositions (`pending_changes`), le
journal des décisions, les référentiels de jalon et le fichier de projet. Le registre lit les valeurs là où
elles se trouvent et n'en garde pas de copie.

**Ce qui a été ajouté.**

- La liste des 44 paramètres (`design/configs/parameter_register.yaml`), en anglais et en français : 21
  calculés par SpaceCDF, 12 tenus par la définition de mission, 11 saisis dans le registre. Une valeur
  inconnue reste inconnue ; elle n'est jamais remplacée par zéro.
- Une seule table, `register_samples` : une ligne à chaque changement de valeur (valeur, date, auteur,
  poste, demande d'origine) et un repère à chaque référentiel enregistré.
- Les routes `/api/studies/{id}/register…` et la page **Registre des paramètres** : la liste et ses
  filtres, le tracé de l'historique de plusieurs paramètres avec les jalons, le journal des demandes, et
  pour chaque paramètre son responsable, le formulaire de demande et son historique.
- La règle de modification : tout membre de l'équipe dépose une demande, le poste responsable donne son
  accord, l'ingénieur système décide, l'instructeur peut passer outre. Personne dans l'équipe ne fixe une
  valeur sans demande.
- L'échantillonnage : chaque modification est enregistrée, et les valeurs calculées sont relevées deux
  secondes après toute modification de la conception. Les études qui ont déjà des référentiels voient leur
  historique reconstitué à partir de ceux-ci (définition de mission et cumul de masse seulement).
- Le pont vers le site des outils, par export puis chargement : SpaceCDF exporte les « valeurs de mission »
  (`c2o.register.mission_values/1`), la personne charge le fichier sur le site des outils. Un cas écrit
  `{register: orbit.altitude_km}` à la place du nombre ; le site remplace la référence avant l'exécution.
  Le site signale une valeur saisie qui diffère du registre et un registre qui a changé depuis la dernière
  exécution. Aucun outil n'a été modifié. Le lien direct entre les deux services est décrit comme une
  proposition (§6.5) et n'a pas été réalisé.
- L'exemple EOSAT-1 : l'étude de l'exemple est saisie par étapes et le registre est relevé à chaque étape,
  de sorte que l'historique affiché est calculé et reproductible.

**Ce qui n'est pas fait.** L'éditeur de définition de mission modifie encore directement une valeur du
registre (le registre l'enregistre, sans imposer de demande). Seuls 33 champs de 9 outils sont rattachés
au registre. La configuration du simulateur n'est pas alimentée par le registre. Pas de lien direct entre
les deux services. Pas d'accompagnement par IA.

**Décisions attendues.** Voir §9 : les modifications directes, les demandes sur les valeurs calculées, les
destinataires de l'export, le lien direct, la masse que prennent les outils, et le rattachement des outils
restants.
