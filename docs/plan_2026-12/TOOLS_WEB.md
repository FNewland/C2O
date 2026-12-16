# The engineering tools on c2o.live

**Written:** 2026-12-04, with the first build of `tools/c2o_web`.
**Scope:** how the C2O engineering tools (`tools/`, MIT) appear on c2o.live: one host with a page
per tool, who may use it, where cases live, how a case runs, how a new tool appears, the tool
chain, languages, accessibility, cost, and what each tool's page shows.
**Related:** `tools/TOOL_MAP.md` (the tools themselves), `deploy/gcp/README.md` section
"Engineering tools (tools.c2o.live)" (the runbook), `docs/plan_2026-11/LOGBOOK_SPEC.md` (the
privacy and retention model this follows).

---

## 1. Summary

- One host, **`tools.c2o.live`**, behind IAP for students and instructors, served by
  `tools/c2o_web` (aiohttp, MIT) on port **8100** of the ground VM.
- `/` lists every installed tool along the design-to-operations chain. `/<tool>` is one tool's page:
  its case types, its EOSAT-1 examples, my saved cases, a case editor (a form generated from the
  case schema, and the YAML), my runs and their results (pass/fail checks in words, a chart for
  the tools that have one, the tool's figures, the NUMBERS rows, the full Markdown result, and a
  ZIP download).
- Each person has a private **workspace** keyed by their IAP identity. Examples are read-only;
  "Edit a copy" puts a copy in the workspace.
- Every run is a **child process** with time, memory and file limits and a sandbox that refuses
  file access outside its folder, starting processes and network sockets. The browser never sends
  a path, a command or a shell string.
- A tool appears **automatically** when it is installed with a `c2o-<name>` command; the Docker
  image installs every `tools/*/`.
- Interface in **English and French** (complete catalogues, tested); **WCAG 2.2 AA** by design.
- Cost: no new VM, no new load-balancer rule billed by the hour; one more backend, health check and
  certificate name. Capacity: 2 runs at once on the e2-standard-2 ground VM.

## 2. Addresses and who reaches them

| Path | What | Identity |
|---|---|---|
| `/` | Tool index along the chain | signed in |
| `/<tool>` | One tool. `<tool>` is the name after `c2o-` (`thermnet`, `se_trace`, `ait_kit`, …). `/<tool>/` and `/<tool-with-hyphens>` redirect to it | signed in |
| `/missions`, `/<tool>/example`, `/<tool>/compare` | The worked example: the thread, each tool's step, my case against the example's (`WORKED_EXAMPLE.md`) | signed in |
| `/admin` | Instructors: usage counts, queue, limits | instructors |
| `/healthz` | Load-balancer health check | none |
| `/static/<file>` | The pages' CSS and JavaScript (four files, allowlisted) | none |
| `/api/...` | JSON for the pages (tools, examples, cases, runs, files, YAML parse/dump, me, admin) | signed in |

IAP admits the `c2o-students` and `c2o-instructors` groups (`who=all` in the `TOOLS` table of
`deploy/gcp/common.sh`). The welcome page links to `https://tools.<domain>/` and
`https://tools.<domain>/<tool>`.

## 3. User model

**Identity.** On c2o.live the server verifies IAP's signed header (`X-Goog-IAP-JWT-Assertion`,
ES256, Google's public keys, issuer `https://cloud.google.com/iap`) with the **tools backend only**
as audience (`C2O_WEB_IAP_AUDIENCES`, from setup.sh's metadata `c2o-iap-audience-tools`). The
person is the `email` claim. A token minted for another screen is refused; the MCS's own audience
list is not widened. On a laptop (`C2O_WEB_AUTH=local`) the person is "this browser": a random id in
the same `c2o_lb` cookie the logbook uses. `iap-header` (trust the plain e-mail header) exists as an
escape hatch only.

**Workspace.** `data/ws/<sha256 of the person id>/` holds `cases/<tool>/<name>.yaml` and
`runs/<tool>/<run id>/`. The folder name does not reveal the person. Case names match
`[A-Za-z0-9][A-Za-z0-9_-]*(.[A-Za-z0-9_-]+)?.yaml` (at most 64 characters, no `..`); run ids are
`<unix time>-<12 hex>`; tool keys are installed tool names. Every path is built on the server from
these; nothing the browser sends becomes a path. Limits: 256 kB per case, 200 cases per tool,
50 MB per person (`C2O_WEB_USER_QUOTA_MB`), the newest 20 runs per tool.

**Examples** are the YAML files in `tools/<name>/examples/eosat1/` (subfolders allowed). They are
listed and run read-only. "Edit a copy" opens the example in the editor under a new name; saving
puts the copy in the workspace.

**Privacy and retention** (as for the participant logbooks):

| Rule | Default | Setting |
|---|---|---|
| A whole workspace is deleted this long after its owner's last change | 7 days | `C2O_WEB_RETENTION_H=168` |
| A run's results are deleted this long after the run | 48 h | `C2O_WEB_RUN_RETENTION_H=48` |
| Any case or run older than this is deleted even while the owner is active | 30 days | `C2O_WEB_MAX_AGE_H=720` |

The purge runs at start-up and hourly and is idempotent. Seven days rather than the logbook's 48 h
because a case is work in progress between the classes of a week; results are cheap to recompute.
Only the owner reads a workspace. Instructors see counts (workspaces, active people, cases, runs,
disk, queue), never names or case text; students hand in the ZIP download. A person can delete
their whole workspace (`DELETE /api/me`).

## 4. How a case runs

1. The server copies the tool's examples (and their CSV/JSON data files) into a fresh
   `runs/<tool>/<id>/input/`; for a saved case it adds the person's own cases of that tool, so a
   case can name a sibling file (`network: my_net.yaml`).
2. It refuses a case before running if it does not parse, has no `schema:` line, or names a path
   that leaves the case's folder (absolute, `~`, a drive letter, any `..` segment).
3. It writes `spec.json` and starts `python -I -B -c <bootstrap> spec.json` (no shell). The child
   gets a scrubbed environment (`PATH`, `HOME` and `TMPDIR` in the run folder, one maths thread),
   a new session, and `setrlimit` limits: address space `C2O_WEB_RUN_MEM_MB` (2048; 1536 in the
   cloud template), CPU seconds, largest file `C2O_WEB_RUN_FILE_MB` (64), 256 open files, no core
   dump. The server kills the whole process group after `C2O_WEB_RUN_TIMEOUT_S` (120 s).
4. Before any tool code runs, the child installs a Python **audit hook** (`worker.py`): reads only
   in the run folder, the Python installation, the tools' own folders, the EOSAT-1 configuration,
   O1's `numbers.json`, the book fonts and `/usr/share`; writes, renames and deletes only in the run
   folder and the shared matplotlib cache; no `subprocess`, `os.system`, `exec`, `fork` or socket.
   The tests prove that a tool that builds `../../..` itself cannot read another person's case or a
   system file, cannot write outside its run, and cannot start a process.
5. The child calls the tool's own CLI entry point in-process:
   `<tool>.cli.main(["run", "--input", case, "--out", out, "--plot", "--format", "md", "--lang", lang])`,
   and captures the `CaseResult` that `run_case` returns (checks, scalars, result data, figure
   series) into `web_result.json`. A tool whose CLI does not expose `run_case` still works: its
   checks are read back from the Markdown ("- **pass** name: detail").
6. Queue: `C2O_WEB_CONCURRENCY` (2) runs at once, `C2O_WEB_QUEUE` (20) waiting, one per person.
   The page polls the run and announces the outcome in a live region.

Exit status 0 and 1 are both a finished run (1 = a check did not pass). Anything else, or an
exception, is an error shown with its message (a `CaseError` is the person's to fix).

## 5. How a new tool appears

A tool is found by **entry point**, never by a list in c2o_web:

- its `pyproject.toml` declares `c2o-<name> = "c2o_<name>.cli:main"` (TOOL_MAP principle 2), or it
  registers in the entry-point group `c2o.tools` (`<name> = "<package>.cli:main"`);
- its CLI has a `run` sub-command taking `--input --out --plot --format md --lang` (all tools do);
- its examples are in `tools/<name>/examples/eosat1/` with a `schema: c2o.<name>.<kind>/<n>` line.

Optional, for a better page: `cases.RUNNERS` (the case kinds), `*_KEYS` sets in `cases.py` (the
keys the editor offers), `run_case` in the CLI module (structured checks), an entry in
`c2o_web/chain.py` (its stage, bilingual title and what it feeds) and a function in
`c2o_web/views.py` (its chart). The kinds and key sets come from a `describe` run of the child
(sandboxed, cached per tool version), so the server never imports a tool.

The image (`tools/c2o_web/Dockerfile`) runs `pip install -e` on every `tools/*/` with a
`pyproject.toml`; a tool that fails to install is named on the index page and does not stop the
build. So on c2o.live a new tool appears after `c2o update`.

## 6. What a tool's page shows

**Every tool:** title, stage and one line (bilingual from `chain.py`, else the package summary),
"its results feed" and "it uses results from" links; case types with their schema and examples
(Run, Edit a copy, New blank case); my cases (Edit, Run, Download, Delete); the editor; my runs
(when, case, outcome in words, Show, ZIP); the result:

- a summary box: **Passed / Did not pass / Error** as a word and an icon, then "3 of 7 checks did
  not pass", the error message, the run time;
- the checks table (check, Pass/Fail in words, detail);
- the tool's chart where one exists (below), with a legend, a text description and a data table;
- the figures the tool drew (`--plot`), with alternative text pointing to the text equivalents;
- the NUMBERS rows (value, unit, tool version, inputs hash, independent check);
- the full Markdown result, rendered on the server with everything escaped;
- other files (ESATAN listing, procedures, NCR forms) as downloads, and the ZIP (case + results).

**The editor** is generated from the case: `"513 km"` quantities become a number field and a unit
field, `{eosat1: key}` references show the key (with "use my own value"), mappings are fieldsets,
lists have Add and Remove; "Add a field" offers the keys the case type accepts but the case does
not use (from the tool's `*_KEYS`). Check runs the server's checks (YAML, schema, unknown keys,
paths). The YAML view keeps comments; saving from the form rewrites the YAML.

**Custom views built now** (`views.py`):

| Tool | Case kind | Chart |
|---|---|---|
| thermnet | orbit | node temperatures over one orbit, eclipse spans hatched and listed |
| testlevels | random / shock | ASD (log-log) of MPE and each test level / SRS |
| powerbal | battery | state of charge over the profile |
| powerbal | balance | state of charge after each day's longest eclipse; generation over the year with the load line |
| adcsbud | momentum | wheel momentum by disturbance source over the run |

**Views proposed for the tools being built** (each a small function in `views.py` once the tool's
result data is known): se_trace margins (margin per budget item against policy, bars),
struct (margins of safety per element; modal frequencies against requirements), dvbud (ΔV
budget waterfall), orbenv (altitude decay to re-entry), radenv (dose-depth curve), mmod (flux
against size), sclink (link margin against elevation), optpay (SNR and MTF against frequency),
dependability (FMECA criticality matrix as a table), ait_kit (step coverage), fsw_kit
(schedulability per rate group), gnc_lab and fsw_sil (attitude error over time). The others
(review_pack, fe_bridge, launch_if, compliance, pcb, harness, mfg, fpga_flow) are document
producers: the generic page (checks, files, ZIP) is the right view.

## 7. The tool chain

The index shows the stages in order, each tool with what its results feed (TOOL_MAP §4, plus the
2026-12 tools, marked *proposed* below where the map does not yet say):

```mermaid
graph LR
  scdf[SpaceCDF concept design] --> se_trace & orbenv & struct & thermnet & powerbal & adcsbud
  dependability --> se_trace
  se_trace --> review_pack & ait_kit
  orbenv --> adcsbud & dvbud & compliance
  radenv --> powerbal & fpga_flow
  mmod --> compliance
  struct --> testlevels & fe_bridge & launch_if
  thermnet --> testlevels
  powerbal --> se_trace
  adcsbud --> optpay & gnc_lab
  sclink --> optpay
  dvbud --> compliance
  gnc_lab --> fsw_sil
  pcb --> harness --> mfg --> ait_kit
  fsw_kit --> fsw_sil --> ait_kit
  testlevels --> ait_kit & launch_if
  ait_kit --> ops[mission control: ops, plan, sim]
  compliance --> ops
```

Proposed (not in TOOL_MAP): powerbal → se_trace (power margin), adcsbud → gnc_lab, gnc_lab →
fsw_sil, pcb → harness → mfg → ait_kit, fsw_kit → fsw_sil → ait_kit, dvbud → compliance. The
stages: concept design; requirements, margins and reviews; space environment; subsystem analysis;
electronics and software; manufacture and launch interface; test and AIT; compliance, then
operations. A tool not in `chain.py` goes to "other tools". Today the chain is shown, not
executed: a downstream case is written by hand from upstream numbers (see section 11).

## 8. Two languages

- Every interface string is in `c2o_web/i18n/en.yaml` and `fr.yaml`; the tests fail if a French
  key is missing, empty, or has different placeholders, or if code uses a key not in the
  catalogue.
- Language: `?lang=fr` (remembered in a cookie), else the browser's `Accept-Language`. The switch
  link names the other language in that language and carries `lang` and `hreflang`.
- A run is made in the page's language (`--lang fr`), so the tool's own checks and Markdown come in
  French where the tool's catalogue has them. Text that exists only in English (a package summary,
  an example's title) is marked `lang="en"` so screen readers pronounce it correctly.
- YAML keys, schema names and CLI names stay English: they are the file format.

## 9. Accessibility (WCAG 2.2 AA)

| Need | How |
|---|---|
| Keyboard | Native buttons, links and inputs only; the editor's Form/YAML tabs follow the tab pattern (arrow keys, Home, End); focus moves to the editor and result headings when they open, and back to "My cases" when the editor closes; after Add/Remove the focus lands on the new item or the Add button |
| Skip and structure | Skip link to `main`; one `h1` per page; `h2` sections, `h3`/`h4` below; breadcrumb `nav` with `aria-current` |
| Labels | Every input has a visible `label`; unit fields have their own label; hints and errors are tied with `aria-describedby`; invalid numbers get `aria-invalid` and a text message |
| Status | A polite live region announces run started / finished with the outcome |
| Not colour alone | Pass/fail is a word and an icon (✓ / ✗ / !) before any colour; chart series differ by line pattern and carry a direct label; eclipse spans are hatched and listed in the legend |
| Contrast | The C2O palette: text ≥ 4.5:1 (light) and ≥ 7:1 (dark) on its surface, focus ring and lines ≥ 3:1; light by default, dark with the system setting |
| Focus visible, not hidden | 3 px focus ring with offset; no sticky header or overlay that can hide it (2.4.11) |
| Target size | Buttons at least 32 × 32 px (2.5.8) |
| Charts | SVG `role="img"` with title and a description (series, axis ranges), and a data table under each |
| Tables | `caption` or label, `th scope`, scrollable wrapper that can take focus |
| Reflow | Single column below 40 rem; tables scroll inside their own region |
| Motion | None; `prefers-reduced-motion` honoured anyway |

To do before a class: an axe and a screen-reader pass (NVDA + Firefox, VoiceOver + Safari) on the
index, a tool page with the editor open, and a result with a chart, in both languages.

## 10. Cost and capacity on the ground VM

**Cost.** The service runs on the existing ground VM. New Google resources: one backend service,
one health check, one host rule, one more name on the tool certificate, one DNS record. None is
billed by the hour beyond what the load balancer already costs (backend services and health checks
are not billed separately **[verify]**; the forwarding rules are unchanged). Data processing grows with page
and figure traffic: a result with a 140 kB figure for 40 students is a few MB per class, well under
CAD 0.01. Disk: the image is estimated at about 1 GB (Python, numpy, scipy, matplotlib, the tools) **[verify]**; workspaces
are small (cases are kB, a run with a figure about 200 kB; 40 students × 20 runs × 5 tools ≈ 0.8 GB
at worst, held for 48 h).

**Capacity.** Measured on this build machine: an example run takes 1-3 s for the simple cases
(single node, battery discharge, PSD), about 2.5 s for a momentum run and about 14 s for the
16-node thermnet orbit case; a run's resident memory is about 80-150 MB. The e2-standard-2 ground
VM (2 vCPU, 8 GB) also runs the MCS, planner, GSG and SpaceCDF. Two concurrent runs
(`C2O_WEB_CONCURRENCY=2`, `nice` 5) keep at least the equivalent of one core for the ground
segment; with 40 students each starting a 14 s run in the same minute, the last waits about
40 × 14 / 2 ≈ 4.7 minutes; the queue limit (20) then asks people to retry. The compose service is
capped at 4 GB and 256 processes. If classes queue, raise the VM to e2-standard-4 (about CAD 0.20
more per class hour) and `C2O_WEB_CONCURRENCY` to 3, or move the service to its own small VM; check
`docker stats` in a real class first **[verify]**.

## 11. Hooks for the coming mission context

A separate design study is defining a shared mission context for every C2O screen (mission phase
0/A-F with its review gate, a product-tree breadcrumb system > subsystem > unit, the baseline
version) and an approve-baseline pattern in which upstream tool outputs seed downstream cases.
c2o_web is ready for it without building it:

1. **Context bar slot.** Every page has one empty, hidden
   `<div id="context-bar" data-slot="mission-context">` above `main`, produced by one function
   (`server.context_bar`), never per page. The coming design fills it there.
2. **Case metadata.** A case may carry
   `context: {phase, element, baseline}` and
   `seeded_from: [{tool, case, output, value}]`. They are saved in the person's case file, accepted
   by the editor's checks, recorded with each run and shown above its result with the note "not yet
   checked against an approved baseline". They are removed from the copy the tool runs (tools refuse
   unknown keys). Nothing enforces them yet: no phase gate, no baseline lock, no automatic seeding.

The chain in section 7 is the natural route for seeding: a downstream tool's "New case from
upstream result" would write `seeded_from` rows from an approved upstream run's NUMBERS rows.

**Mission values (16 December 2026).** One kind of seeding is now built: the values several tools
share (mass, orbit, mission life …) come from the SpaceCDF parameter register. The person loads the
register export on any tool page (**Mission values from SpaceCDF**), a case takes a value with
`{register: <key>}` in place of the typed number, the runner writes the value into the copy the tool
reads and adds a `seeded_from` row with `tool: spacecdf`, and the section flags a typed value that
differs from the register and a register that has moved since the case last ran. See
`PARAMETER_REGISTER.md` §6 (`c2o_core.register`, `c2o_web.mission_values`).

## 12. Licences

`tools/c2o_web` is MIT (`tools/LICENSE`). It imports nothing from `sim/` (GPL) and copies none of
its JavaScript or CSS (a deploy test checks the imports). The design-token file
`shared/ui-tokens/c2o.tokens.json` states no licence (`LICENSE.md` does not list `shared/`), so
c2o_web does not read or ship it: its CSS is written for it and uses the same colour values. The
EOSAT-1 configuration is copied into the image as read-only input data, as the tools read it on a
laptop.

## 13. Not done, and open questions

- Accessibility audit with real assistive technology (section 9).
- The Docker image has not been built yet: the 2026-12-04 build attempt was refused by Docker Hub's
  rate limit (HTTP 429). `docker compose config` validates the service; the server, worker and
  sandbox were run and tested outside Docker. Image build, first boot on the VM and IAP
  verification against the real backend are **[verify]** items.
- `c2o data clean` has no `--tools` option; the server's own purge covers retention, and the
  runbook gives the manual volume removal.
- A per-tool "describe" in the tools themselves (a JSON schema per case type) would make the form
  exact rather than inferred from the examples and `*_KEYS` sets. **Decision for the author:** ask
  the tool builders to add `cases.SCHEMAS` (key → type, unit, help text in en/fr)?
- Should instructors be able to open a student's run when the student shares a link? Today no:
  students hand in the ZIP, as for logbooks.
- Retention of 7 days for cases: confirm, or keep cases for the term and purge only results.
