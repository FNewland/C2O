# The worked example on the tools host

**Written:** 2026-12-04, with the first build of the worked-example pages in `tools/c2o_web`.
**Decision (Franz Newland):** EOSAT-1 is the end-to-end worked example. A separate job runs EOSAT-1
once through every tool as a seeded thread and freezes the result as a read-only package. This
note defines that package and what students do with it.
**Related:** `TOOLS_WEB.md` (the tools host), `workflow/WORKFLOW_AND_NAVIGATION.md` §2 (data
thread), §3.4 (approval record), §6.4 (worked-example space and copy-on-start).

## 1. What a student can do

| Where | What |
|---|---|
| `/missions` | the installed worked examples |
| `/missions/eosat1` | the thread as a lifecycle: phases 0 to F with the steps in each, then every step in run order with what seeded it, what it feeds, its approval and its case files |
| `/<tool>` | a "Worked example" block linking to the two pages below (absent when no package has a step for the tool) |
| `/<tool>/example` | the example's case files for this tool (read only, downloadable), where the step sits in the thread (links to the upstream and downstream tools' examples), the approval record, and the approved run results (checks, NUMBERS rows, charts, figures, full report) |
| `/<tool>/compare` | my case next to the example's: both YAML texts side by side, a field-by-field table of the inputs, and, once my case has run, a table of the key outputs (numbers with units) and the checks |

On both the mission page and a tool's example page, **Load the example into my workspace** copies
the example's case files into the student's own workspace (one tool, or every installed tool of
the thread), under their own file names. If the student already has a case of that name with
other content, nothing is written and the page asks **Replace my cases** or **Keep mine**.
**Clear my cases for this tool** (or for every tool in the thread) opens a confirmation panel that
gives the number of cases and runs to be deleted; only **Delete my cases** deletes them. The
package is never written: loading and clearing touch only the student's workspace, with the same
name rules, quota and retention as the case editor.

The comparison marks each row **Same**, **Same within tolerance**, **Differs**, **Units differ**,
**Only in mine** or **Only in the example**, each as a word and a symbol (`=`, `≈`, `≠`, `?`, `+`,
`−`), with the difference and the relative difference for numbers. Numbers within the package's
tolerance (1 % by default) count as the same. Units are compared as written, not converted.
"Show only the rows that differ" filters both tables. Below 40 rem the two cases stack and each
table row becomes a card with its column names.

Screenshots (light theme, from a demo package built from four real tool runs, not the real
EOSAT-1 thread) are in `worked_example/`: `mission_thread_light_en.png` (and `_fr`, `_en_375`),
`tool_example_thermnet_light_en.png` (and `_375`), `tool_example_testlevels_light_en.png`,
`compare_thermnet_light_en.png` (and `_375`, and `compare_thermnet_only_diff_light_fr.png`),
`load_conflict_light_en.png`, `clear_confirm_light_en.png`, `tool_page_section_light_en.png`,
`missions_light_en.png`.

## 2. The package contract (`c2o.mission/1`)

The thread job writes **`tools/missions/eosat1/`** (inside `tools/` so the Docker image copies it
with the tools; `C2O_WEB_MISSIONS` points elsewhere if needed). The server shows no example while
the folder is absent, and refuses (hides, and names to instructors on `/missions`) a package that
fails any check below. The loader and checks are `c2o_core.mission` (`load`, `check`,
`build_manifest`, `write_manifest`, `content_sha`).

```
tools/missions/eosat1/
  mission.yaml
  cases/<tool>/<name>.yaml                 each step's case files, as approved
  runs/<tool>/<run id>/out/<files>         what c2o-<tool> run --out --plot wrote for each case
  runs/<tool>/<run id>/web_result.json     optional, recommended (checks, scalars, chart series)
  runs/<tool>/<run id>/status.json         optional ({"state": "done", "lang": "en", ...})
  approvals/<APR id>.yaml                  optional: approval records kept as files
```

`mission.yaml`:

```yaml
schema: c2o.mission/1
id: eosat1                     # = the folder name; [a-z0-9][a-z0-9_-]{0,31}
version: 1                     # integer; raise it on every rebuild
title: {en: EOSAT-1 worked example, fr: Exemple traité EOSAT-1}
description: {en: ..., fr: ...}
spacecraft: EOSAT-1            # optional
built: 2026-12-10              # optional
compare: {rel_tol: 0.01, abs_tol: 1.0e-9}    # optional; these are the defaults
thread:                        # in run order, upstream first
  - id: orbenv-density         # unique; [a-z0-9][a-z0-9_-]{0,47}
    tool: orbenv               # the name after c2o-
    stage: environment         # optional: a c2o_web chain.py stage key
    phase: B                   # optional: 0 A B C D E F
    title: {en: ..., fr: ...}  # optional; default is the tool's title
    cases: [cases/orbenv/eosat1_density.yaml]
    seeded_from:               # each entry: an earlier step, or an outside source
      - {source: eosat1, output: "orbit.yaml:altitude_km", value: 513, unit: km, into: altitude}
    approval: {schema: c2o.context.approval/1, ...}   # inline, or approvals/APR-0001.yaml
    runs:
      - {id: 1733338920-9c41e0aa12bf, case: cases/orbenv/eosat1_density.yaml,
         dir: runs/orbenv/1733338920-9c41e0aa12bf, show: [orbenv_result.md, NUMBERS.md]}
  - id: dvbud-budget
    tool: dvbud
    cases: [cases/dvbud/eosat1_budget.yaml]
    seeded_from:
      - {step: orbenv-density, output: rho, value: 6.45e-13, unit: kg/m3, into: drag.rho}
    approval: approvals/APR-0002.yaml
    runs: [...]
manifest:                      # every file except mission.yaml: path -> SHA-256 hex
  cases/orbenv/eosat1_density.yaml: 3b7d...
```

The rules the checks enforce:

1. Every file in the folder except `mission.yaml` is in `manifest` with its SHA-256, and every
   manifest entry exists and matches. No links, no other special files, at most 8 levels deep.
   The server checks the hash again on every file it serves or copies.
2. Paths are relative, POSIX, with no `..`, `.`, `~`, drive letter or leading `/`.
3. Case file names follow the workspace rule
   `[A-Za-z0-9][A-Za-z0-9_-]{0,62}(.[A-Za-z0-9_-]{1,16})?.yaml`, and one tool never has two cases of
   the same file name across steps (they are copied under that name). A case that names a sibling
   file (`network: my_net.yaml`) lists that file in `cases` too.
4. `seeded_from` entries name an **earlier** step (`step:`) or a `source:` of `spacecdf`,
   `eosat1`, `standard` or `author`. `output`, `value`, `unit` and `into` are shown as given.
   The case files themselves may also carry `seeded_from` and `context` (TOOLS_WEB §11); the
   comparison leaves those keys out, and every tool's case loader ignores them, so a downloaded case
   runs on the command line as it is.
5. Every step has an approval following WORKFLOW §3.4: `schema: c2o.context.approval/1`, `id`,
   `decision` (`approved`, `approved_with_changes` with `changes`, or `rejected`), `decided_by`
   (a list with `person` or `role`, and `at`), `rationale`, and `content_sha` equal to
   `c2o_core.mission.content_sha(manifest, step cases)`: the SHA-256 of the lines
   `<path>\0<sha256>\n` of the step's case files sorted by path. `evidence` entries with `run`
   name one of the step's runs. `ci`, `baseline`, `version`, `phase`, `element` are shown when
   present. Prefer `role`/`seat` to personal e-mail addresses: every account can read the package.
   Optional `actions` follow WORKFLOW §3.4 (id unique in the package, `owner`, `due` review gate,
   `text` as a string or `{en, fr}`, optional `assigned`, `merges`). A step may carry `notes`
   (`{en, fr}`): how it was run and platform notes; the pages show both.
6. Each run has an id in the c2o_web form (`<unix time>-<12 hex>`), names one of the step's cases,
   and its `dir` has files under `out/`. `show` (optional) limits the files listed. The page reads
   the run as c2o_web reads its own runs: checks from `web_result.json`, else from the Markdown
   result's `- **pass** name: detail` lines; NUMBERS rows from `out/NUMBERS.md`; figures are the
   PNG and SVG files in `out/`; charts from `web_result.json`'s `view`.

**Simplest way for the thread job to produce the runs:** run each case through c2o_web (or its
worker) and copy the run folder's `out/`, `web_result.json` and `status.json`; then write
`mission.yaml` without `manifest` and call `c2o_core.mission.write_manifest(root)`, which fills the
manifest and every inline approval's `content_sha`, then `c2o_core.mission.load(root)` to check.
For approvals kept as files, compute `content_sha` with `build_manifest` and `content_sha` before
writing them, then call `write_manifest`.

## 3. Hooks left for other work

- **Comparison charts.** If `c2o_web.views` (module or package) exposes
  `compare_charts(tool, mine, example, lang) -> list[chart] | None`, the compare page draws its
  charts (the `views.py` chart format, drawn by `chart.js`) above the field tables. `mine` and
  `example` are `runner.read_run` results. Without it, the page shows each run's own charts side
  by side when both runs have them.
- **Context bar.** The worked-example pages fill the `server.context_bar` slot with the mission,
  "read only" and the phases covered, through `request["context_html"]`. The shared context
  service (WORKFLOW §4.3) can replace this.
- **Mission spaces.** "Load the whole example" is the per-person form of WORKFLOW §6.4's
  copy-on-start. When spaces exist the same package can seed a space, with every item marked
  "inherited, not reviewed".

## 4. Open questions

1. ~~Should "Load the example" also copy the example's approved runs?~~ Decided (Franz Newland):
   a loaded case shows the example's approved result until it is edited. Nothing is copied: the
   load writes `links/<tool>.json` in the student's workspace (case name, mission, run id, SHA-256
   of the text written); while the case text is unchanged the tool page lists the package run as
   "worked example, approved run" and serves it read-only from the package (hash checked), and the
   comparison uses it as "mine". An edit, a replace or a delete ends the link; "Delete" on that run
   forgets the link; clearing a tool removes it. See §5.
2. Units are compared as written (`"513 km"` against `"513000 m"` shows **Units differ**). Convert
   with `c2o_core.units` where both units parse?
3. The thread job's EOSAT-1 approvals: who is named in `decided_by` (the author's role only, as
   proposed here, or a person)?
4. Clearing deletes every case of the tool, including cases the student wrote before loading.
   Keep that, or clear only files that came from the example (they would need a marker)?

## 5. Package version 2 (rebuild of 2026-12-04)

Rebuilt with the current tools and c2o_web so every stored run carries the current graphic view
(`viz` in `web_result.json`): 78 of 80 runs; the other two are the SpaceCDF study and the simulator
configuration check, which are recorded by the thread job, not tool runs. The engineering numbers
are those of version 1 (NUMBERS rows and checks compared run by run); the differences are new data
(se_trace parent links, compliance results now captured), named checks (orbenv, optpay), wall-clock
timings (fsw_sil latencies) and solver noise below the printed digits (fe_bridge rigid-body residuals).

Builder changes: fsw_sil runs in the sandbox with its declared exceptions; the dependability rate
table and the launch_if test-level environment are declared inputs, no longer copied as sibling
cases; fe_bridge still runs outside the sandbox (Gmsh and CalculiX) with the struct case copied
beside it, and says so in the step's `notes` and approval; the review pack keeps the thread's own
budgets, VCD and evidence as siblings (the declared inputs are the repository examples, not the
thread's values). A rebuild keeps the decision times of unchanged approvals and raises `version`.

The example page now draws each stored run's view (verdict tiles and pictures) before its tables.

Screenshots of the real package (light theme, desktop unless marked) are in
`worked_example/eosat1/`: `missions_en.png`; `mission_thread_en.png`, `_fr`, `_en_375`;
`example_<tool>_en.png` for all 25 tools (the approved results of the first run);
`compare_<tool>_en.png` for all 25 tools after loading the whole example (unchanged cases, so the
linked example run is "mine"); `compare_{powerbal,thermnet,sclink}_changed_en.png` after changing one
input and running (powerbal load 22.9 to 26.0 W, thermnet imager 5.5 to 7.0 W, sclink minimum-margin
search from 10 deg) and `compare_thermnet_changed_en_375.png`; `tool_page_loaded_powerbal_en.png`
(the run list of a loaded workspace).

## 6. Package version 3 (rebuild of 2026-12-05)

Rebuilt after the independent check (`worked_example/INDEPENDENT_CHECK.md`); what changed, finding
by finding, is in `worked_example/CORRECTIONS_V3.md`. In short: the mfg, se_trace, launch_if and
review-pack files carry the iodine baseline; five passes that misled now test what they claim and
fail where the design does not meet the requirement (disposal, scrub period, ground sample
distance, LSP timer and RF inhibits, thruster length, wall thickness); one mission-duration
baseline (the 3-year design life, with the 2-year routine phase for drag make-up only); every file a
case names is in the package except two CSV data files the tools supply; approvals carry a second
signature on baseline entries, times after their runs, and 37 actions with owners and due gates;
stored files hold no builder paths. A rebuild keeps the decision time of an unchanged approval only
when it is later than every run the approval cites.

Screenshots in `worked_example/eosat1/` were retaken on version 3.

