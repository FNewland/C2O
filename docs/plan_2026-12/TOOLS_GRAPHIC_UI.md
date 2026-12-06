# Graphic interfaces for the engineering tools

**Written:** 2026-12-04, for Franz Newland, with the first build of the shared chart library.
**Scope:** how each C2O engineering tool on `tools.<domain>` shows its inputs and its results as
pictures a student can read: the page layout every tool shares, the chart and diagram library
(`tools/c2o_web/src/c2o_web/static/viz/`), the adapters that turn a tool's result into chart
data (`tools/c2o_web/src/c2o_web/adapters/`), and, per tool, the one to three visuals chosen for
its engineering meaning.
**Related:** `TOOLS_WEB.md` (the site), `workflow/WORKFLOW_AND_NAVIGATION.md` §5 and §8 (context
bar, flow strip, results with margins drawn against limits), `WORKED_EXAMPLE.md` (the EOSAT-1
example and the comparison view, written in parallel), `portal_redesign/` (the welcome page the
tools should look like).

---

## 1. Principles

1. **The verdict comes first, in words.** Each result opens with a row of verdict tiles: the
   few numbers that decide the case, each with its unit, its requirement and a sentence ("Margin
   26.0 dB, requirement ≥ 3 dB"). Pass and fail are an icon and a word; colour is a third cue.
2. **Limits and margins are drawn.** Every chart that has a requirement draws it as a labelled
   line or band, and every margin is drawn as a distance from that line. A student should see
   at a glance which item is closest to its limit.
3. **One picture per question.** A visual answers one engineering question ("does the battery
   survive the longest eclipse?"); a tool gets one to three, chosen per case kind. The tool's
   own Markdown, tables, figures and NUMBERS rows stay below the pictures.
4. **Every chart has a twin table**, a text description (`role="img"` with title and
   description), a legend for two or more series, direct labels where they fit, a tooltip on
   hover and on keyboard focus, and works at 375 px.
5. **Same picture for mine and for the example.** An adapter produces one view spec per run; the
   comparison view draws the user's spec beside, or over, the EOSAT-1 example's spec with
   `C2OViz.compare`. The user's series take the first categorical colour; the example's are
   drawn in the de-emphasis grey with a dashed line, and both are named in the legend.
6. **Inputs are drawn too** where a drawing helps the student check the case before running
   it: the orbit from altitude and inclination, a PCB stack-up, the thermal node layout. The
   form stays grouped and labelled with units; YAML stays available as the advanced view.

## 2. Page layout (every tool)

Top to bottom, matching the welcome page (`sim/tools/portal.py`): the same tokens, the same
3 px radius, IBM Plex with system fallbacks, light by default and dark with the system setting.

| Block | Content |
|---|---|
| Context bar | the shared slot (`server.context_bar`), filled later by the mission-context design |
| Title row | breadcrumb, tool name, `c2o-<tool> <version>` |
| What it does | one sentence (from `chain.py`), then "What you get": the visuals this tool draws, in words |
| Where it sits | the lifecycle strip: the seven stages as on the welcome page with this tool's stage marked (`aria-current="step"`), and the flow strip "Fed by → this tool → Feeds" |
| Start | case types with their EOSAT-1 examples (Run, Edit a copy, New) |
| My cases | unchanged |
| Editor | form grouped by section, units and help; an input preview drawn beside the form for the tools that have one; YAML tab as "Advanced" |
| Results | verdict tiles; the visuals; then checks table, figures, NUMBERS, full Markdown, files |

Status words: **Passed**, **Did not pass**, **Error**, **For information** (a number with no
requirement). Icons: ✓, ✗, !, i.

## 3. The shared library (`static/viz/`)

Plain SVG, HTML and JavaScript, no dependency, no network: `viz.css` (tokens and marks),
`viz.js` (the drawing functions). All text goes in with `textContent`.

| Component | Use | Encodings |
|---|---|---|
| `tiles` | verdict row | value (proportional figures), unit, requirement, status icon + word, plain sentence |
| `line` | time histories, spectra, decay curves | linear or log axes, eclipse or phase bands (hatched, listed), limit lines (`hlines`/`vlines`, labelled), shaded allowed zone, crosshair tooltip with every series, direct end labels with leader lines when ends collide |
| `bars` | margin per item, budget by contributor | horizontal bars on one baseline, requirement tick per row, value at the tip, status icon per row when a requirement exists |
| `waterfall` | link budget, Δv budget, pointing error, mass budget | running total, gains up and losses down, the requirement line, the final margin labelled |
| `stack` | part-to-whole against a whole (power use against generation) | one segmented bar per case with 2 px gaps, the available total as a line |
| `ranges` | predicted range against allowed range (thermal, TVAC levels) | allowed range as a track, predicted as a bar, uncertainty as end caps, margin text per row |
| `matrix` | status grids (verification matrix, PUS coverage) | cells with a letter or icon plus colour; row and column headers |
| `gantt` | AIT flow, task schedules, test sequences | lanes, bars with status icon, dependencies, "today" marker |
| `network` | thermal nodes | fixed layout; nodes coloured on a two-arm temperature scale with a scale legend, value printed on each node; the case's conductive (solid, width by conductance) and radiative (dashed) links behind the nodes, listed in a second table |
| `cubenet` | per-face quantities of a cuboid spacecraft (MMOD, face fluxes) | unfolded 6U net, sequential ramp, value per face |
| `orbit` | input preview | sketch of the Earth, the orbit from the altitude, the shadow and the eclipse arc from beta |
| `graph` | fault tree, power tree, wiring diagram, requirements trace | layered node-link diagram (down or right), gate symbols with their word (AND, OR, k of n), status by outline and icon, a table of each node with what feeds it and a table of the links; scrolls sideways when wider than the page |
| `sequence` | SIL test steps | two lifelines, one row per step: the telecommand as an arrow out, verification and telemetry as an arrow back, the verdict as icon and word |
| `plan` | CoG against its allowed box, ground footprint and swath | equal scales on both axes; allowed box dashed, outline filled, measured point with status |
| `stackup` | PCB layer stack | layer cross-section to scale with thickness labels |
| `compare(mine, example)` | worked-example comparison | paired or overlaid panels, the user's series in slot 1, the example in grey dashes |

**Palette.** The C2O UI palette (`--c1..--c8`) fails the categorical checks (chroma below 0.10,
adjacent CVD ΔE 2.5), so chart series use the validated reference palette of the data-viz method,
on C2O's own surfaces (results in §6). Status keeps C2O's status tokens with icons. Temperature
uses a two-arm scale, blue for cold, grey at the comfortable middle, red for hot, with a scale
legend and the value printed on every node.

## 4. Data path

```
tool CaseResult --worker--> adapters.normalise() --> adapters/<tool>.adapt() --> web_result.json "viz"
                                                                                 |
                                         page: C2OViz.render(viz)  <-- /api/tools/<t>/runs/<id>
                                         comparison: C2OViz.compare(viz_mine, viz_example)
```

The adapter runs in the sandboxed worker after the tool returns, so it sees the tool's private
plot traces (`_plot`) without the server ever importing a tool. The older `views.py` charts stay
for tools without an adapter. Adapters are tested against captured EOSAT-1 results
(`tests/viz_fixtures/`, refreshed with `scripts/capture_viz_fixtures.py <tool>`).

## 5. Per tool

Legend: **R** results visual, **I** input preview. "Say" is the sentence the verdict tile reads.

### Subsystem analysis

**powerbal** (power balance)
- R battery: state of charge through the profile with eclipse bands, the DoD limit drawn as a
  floor (say: "Lowest charge 76.7 %, DoD 13.3 %, limit 35 %").
- R balance: orbit-average generation over the year against the load line, the worst day
  marked; state of charge after each day's longest eclipse against the DoD floor.
- R sizing: generation against load as bars per case (worst β, longest eclipse) with the
  configured/required ratio; battery energy needed per sizing rule against the installed 100 Wh.
- R array: generation by face and wings, stacked per case (BOL/EOL × worst β/longest eclipse).
- R radiation: remaining factor per cell parameter as bars against 1.0.
- I: orbit sketch from altitude and β.

**thermnet** (thermal network)
- R orbit: node temperatures over one orbit with eclipse bands; node ranges against their
  limits (`ranges`), cold and hot margin per node with the uncertainty; the node layout
  (`network`) coloured by mean temperature with hot / cold / nominal case named in the title.
- R viewfactor: factor per pair as bars.
- I: node layout drawn from the case (panels around the body, internal units inside, wings).

**sclink** (spacecraft link)
- R budget: design-control table as a waterfall from EIRP to margin, the required Eb/N0 and
  policy margin drawn; margin against elevation per station and rate (lines with the policy
  floor).
- R stats: margin distribution summary (design, mean, mean − nσ, worst case) as bars against 0 dB.
- R volume: volume per station per day (bars) and passes per station.
- R antenna: directivity per antenna (bars) with beamwidth in the table.

**adcsbud** (attitude budgets)
- R pointing: error budget per index (APE, AKE…) as bars against the requirement; contributors
  as a variance-share bar.
- R momentum: wheel momentum by disturbance source over the run, the dump threshold drawn.
- R disturbances: torque per source as bars with the dominant one named.
- (gnc_lab carries the detumble decay and Bode plots.)

**dvbud** (Δv and propellant)
- R budget: Δv by manoeuvre as a waterfall up to the total against capability, the margin
  labelled; propellant (iodine) used against loaded.
- R decay / disposal: altitude against time to re-entry with the 25-year (or 5-year) rule drawn.

**struct** (structure)
- R loads/margins: margin of safety per element as bars against 0, sorted, failing items first.
- R modal: modal frequencies against the launcher's minimum frequency (vertical lines).
- R random/sine: response ASD with the input level.
- I: 6U frame drawing with rails and panels.

**optpay** (optical payload)
- R: ground footprint and swath on a flat strip; MTF and SNR against spatial frequency /
  radiance, requirement drawn.

**gnc_lab** (GNC lab)
- R: detumble body rate decay with the target rate; Bode magnitude and phase as two stacked
  charts sharing the frequency axis, gain and phase margin marked; attitude error over time.

**fe_bridge** (finite elements)
- R: first modes as bars against the requirement; margin of safety bars from the FE stresses;
  6U frame drawing with mode shape arrows.

### Space environment

**orbenv**: density against altitude (log) with the case altitude marked; altitude decay to
re-entry with the rule limit; atomic-oxygen fluence and erosion per material as bars.
**radenv**: dose against shield depth (log-log) with the design thickness and the part's
tolerance (with RDM) drawn; SEE rates per part as bars; spectra on log-log axes.
**mmod**: impact probability per face on the cube net; flux against particle size (log-log);
probability of no penetration against the requirement as a tile.

### Requirements, margins and reviews

**se_trace**: verification status matrix (requirement × method with status letters); budget
margins against policy as bars; requirements trace graph (requirement → design → evidence) as a
layered `network`.
**dependability**: fault tree (`tree`) with gate symbols and probabilities; reliability over
time against the target; FMECA criticality matrix (severity × probability, `matrix`).
**review_pack**: gate criteria status (`matrix`), margins against policy (bars), risk matrix.

### Electronics and software

**pcb**: stack-up cross-section (`stackup`) with impedance per layer; power tree (`network`)
with load and efficiency per rail; trace current against the IPC limit as bars.
**harness**: wiring diagram (`network`) between units; connector pin map (`matrix`, pin
function letters); wire derating as bars.
**fpga_flow**: resource utilisation (LUT, FF, BRAM, DSP) as bars against 100 % and the policy
ceiling; timing slack per clock (bars around 0); SEU and scrub budget tiles.
**fsw_kit**: task timeline per rate group over one major frame (`gantt`) with utilisation and the
schedulability bound; PUS service × subtype coverage map (`matrix`).
**fsw_sil**: test steps as a sequence (`gantt` with pass/fail per step), attitude error over time.

### Manufacture, launch interface, test, compliance

**mfg**: build steps and inspection status (`gantt`), nonconformance count per category (bars).
**launch_if**: envelope check, mass and centre-of-mass inside the dispenser box (a plan view with
the allowed box and the measured point), inhibits listed with status.
**testlevels**: random-vibration ASD on log-log axes with MPE, acceptance, protoflight and
qualification levels and their g_rms in the legend; sine levels against frequency; shock SRS;
TVAC ranges against limits (`ranges`).
**ait_kit**: AIT flow as a Gantt with test status; step coverage per procedure (bars).
**compliance**: one tile per debris-mitigation rule (lifetime, casualty risk, passivation) and
the decay curve against the rule.

## 6. Palette validation

Run with the method's validator (`validate_palette.js`), on C2O's chart surfaces:

| Palette | Mode, surface | Result |
|---|---|---|
| C2O UI `--c1..--c8` | light `#FFFFFF` | FAIL: chroma floor (7 of 8 slots), adjacent CVD ΔE 2.5, normal-vision ΔE 5.6 |
| C2O UI `--c1..--c8` | dark `#14171C` | FAIL: lightness band, chroma floor, CVD ΔE 3.6, normal-vision ΔE 7.6 |
| Reference 8 slots | light `#FFFFFF` | PASS; CVD worst adjacent 11.8, normal-vision 20.5; contrast WARN on slots 2–5 (relief: direct labels and table view, both shipped) |
| Reference 8 slots | dark `#14171C` | PASS; CVD worst adjacent 10.1, normal-vision 21.1; contrast all ≥ 3:1 |
| Reference slots 1–3, all pairs | light / dark | PASS (CVD 12.6 / 12.8) |
| Temperature arms (cold, hot) | ordinal checks | see the test log in the library header (`viz.css`) |

The token values are copied into `static/viz/viz.css`; the site works offline.

## 7. Requests to tool owners (extra output data)

Done in the second pass (2026-12-05), each additive (no existing key or number changed) with a test in
the tool, run alone:

| Tool | Added to the result | Test |
|---|---|---|
| thermnet | `data.links` (nodes, conductive and radiative pairs with G or εA), `data.limits_c` (limits, cold and hot margins, uncertainty) | `test_thermnet_web_data.py` |
| gnc_lab | `data.loops.<mode>.bode.<axis>` (ω, gain dB, unwrapped phase with the loop delay); `control.open_loop_response` | `test_gnc_lab_web_data.py` (crossover and phase margin agree with the reported ones) |
| dvbud | `natural.history`, `propulsive.history` per density model ([yr, perigee km, apogee km]) from the same integration | `test_dvbud_web_data.py` |
| orbenv | `lifetimes.<case>.history` ([yr, km]) | `test_orbenv_web_data.py` |
| compliance | `history.<orbit>.<activity>` from `lifetime.decay_history` (orbit-averaged, coarser grid; within 2 % of the lifetime) | `test_compliance_web_data.py` |
| se_trace | `links` (id, level, parents, method) in the check result | `test_web_data.py` |
| dependability | RBD: `r_of_t` (system, single string, top-level blocks, 0 to 1.5 × the last time), `requirement`; FTA: `tree` (top, gates with type, inputs, k) | `test_dependability_web_data.py` |
| pcb | power tree: `topology` (source, elements with type, from, to) | `test_pcb_web_data.py` |

Read without a tool change: sclink `data.design_table` (already numbers; the waterfall now uses
them), radenv `data.tid` (rating needed = dose × RDM, and the part rating when the case gives one),
optpay MTF curves (`bands.<b>.curve`); the optpay SNR curve is drawn from the tool's own noise terms
(shot, dark, read, quantisation) and passes through the tool's SNR at the typical radiance (tested).
Check names and table titles that are catalogue keys (orbenv, optpay `Check(key, ...)`,
`Table(key, ...)`) are now translated by c2o_web through the shared `c2o_core.i18n` catalogue.

Still open:

- **powerbal**: load by subsystem. The case carries one orbit-average load (22.9 W from the
  simulator's `power_budget.py` nominal profile); a breakdown needs an input the case does not have.
- **fe_bridge**: a frame drawing needs the frame geometry in `data` (deck positions, rail and wall
  sizes); today only mode tables and margins. The site cannot run fe_bridge cases: they start
  CalculiX or other external programs, which the sandbox refuses (only declared `python -m`
  children are allowed).
- **review_pack**: `ar/pack_ar.yaml` names a results manifest that points into `books/` relative to
  the tool; it still fails on the site. `pdr/pack_pdr.yaml` and the other cases run.
- **Form metadata**: no tool defines `FIELDS` or `<tool>.field.*` help texts yet (§10).
- **adcsbud** `eosat1_actuators.yaml`, **se_trace** `budgets/eosat1_dv*.yaml`, **testlevels**
  `spx_rpug_v11_environment.yaml`, **optpay** `eosat1_instrument.yaml` and the `*_extensions.yaml`
  files: as in the first pass.

## 8. Status (2026-12-05, second pass)

| Tool | View | Pictures |
|---|---|---|
| powerbal | own | SoC with discharge spans; generation and DoD over the year; sizing bars; generation by face; radiation factors |
| thermnet | own | node temperatures over the orbit; ranges against limits (numbers from `limits_c`); node layout with the real conductive and radiative links; absorbed heat on the cube net; view factors |
| sclink | own | link budget waterfall from the numbers; margin against elevation per rate; pattern margin; volume; statistics; antennas |
| adcsbud, testlevels, struct, mmod | own | as in the first pass |
| dvbud | own | Δv waterfall; propellant; lifetimes against the rule; **perigee against time** (natural and lowered) with the rule line |
| orbenv | own | density; **altitude against time** per run with the rule line; lifetimes; AO |
| radenv | own | dose against depth with the design depth, **the rating needed (dose × RDM)** and the part rating; sector, SEE, DDD, spectra |
| se_trace | own | VCD matrix; close-out; margins; **requirements trace graph** (one column per level, orphans and widows marked); coverage |
| gnc_lab | own + generic | detumble; phase margin per mode; **Bode gain and phase** (worst mode and NOMINAL, crossover and margin marked); simulator gains (export) |
| dependability | own | **fault tree** with gate symbols and event probabilities; Fussell-Vesely share; **R(t) against the target** with the single-string curve; block unreliability; **FMECA criticality matrix** (severity × PN, critical cells marked); criticality numbers; derating stress against allowed; Tj tiles; FIT per part |
| fpga_flow | own | **resource use against the device** (from nextpnr's available counts); **timing slack per design**; TMR cost ratios; formal proofs; **scrub period against unavailability**; days between interrupts against mission life; EDAC uncorrectable words; TMR reliability and partitioning; campaign sizing |
| fsw_sil | own | **SIL steps as a message sequence** (TC out, S1 reports, telemetry checks and events back, verdict); TM[1,7] latency; comparison with the simulator's model; PUS vectors and findings; HK budget against the tier; monitors and ownership |
| fsw_kit | own | **task timeline over the major frame** (fixed-priority schedule from a common release); response time against deadline; priority-inversion timelines per protocol; **PUS service coverage matrix**; share of standard TC types; dictionary differences |
| ait_kit | own | test-report steps in order with status; telemetry margin per check; requirements verified; card coverage by class (G, S, O); procedure classes and automatic checks; NCR status |
| harness | own | **wiring diagram** (outward from the unit with most nets, net count per link); **voltage drop against allocation**; **wire current against derated rating**; contacts per connector; **pin map**; per-line drop and trip ratio |
| pcb | own | stack-up; **power tree** with current against rating; current against rating per element; trip ratio; **trace temperature rise against the allowed rise**; width against the width needed; drop; Tj per part; derating |
| mfg | own | **AIT schedule Gantt** with the critical path and the review line; procurement float; traveller steps with results; mass and cost by assembly; cost variance share and percentiles; EIDP and evidence status; as-built mass and discrepancies |
| launch_if | own | **envelope and CoG against the allowed box** (plan view to scale); mass against each dispenser; rule matrix; CoG use per axis; ICD status; inhibits against required; deployment and first-RF timers against the 30 and 45 min rules; procurement float |
| compliance | own | **rule matrix** by rule set; **perigee against time to re-entry** with the rule line; lifetime spread over the solar cycle; fragment impact energy; collision probability per phase |
| optpay | own | **ground footprint and swath to scale** with the required swath; GSD against altitude; **MTF against frequency** with the Nyquist minimum; **SNR against radiance**; data volume against downlink (tile) |
| fe_bridge | own | **first mode per axis and support against the launcher minimum**; effective mass per mode; margins of safety from FE stresses; beam element error against closed form |
| review_pack | own | **gate criteria matrix**; **margins against policy**; **risk matrix** (likelihood × consequence); **RID closure curves** with t90; **EVM** (PV model curve, EV and AC at the status month, BAC); RID disposition; stale results |

Every captured EOSAT-1 result now has a view (test `test_no_captured_result_is_left_without_a_view`);
130 fixtures in `tests/viz_fixtures/` (review_pack captured for the first time through its `run_*`
functions; fe_bridge cantilever and the two frame cases).

Remaining: the 6U frame drawing (fe_bridge, needs geometry), power by subsystem (powerbal, needs an
input), the forms' ranges and help texts (no tool provides them yet), and a screen-reader pass with
NVDA or VoiceOver (axe and a keyboard walk only, §11).

## 9. Screenshots

`tools_graphic/<tool>_<example>_<light|dark>_<desktop|375>.png` show the result section (heading,
verdict tiles, pictures) for 28 examples of all 25 tools (second pass, 2026-12-05): the 14 of the
first pass re-shot, and dependability (FTA and RBD), fpga_flow, fsw_sil, fsw_kit (PUS and rate
groups), ait_kit, harness, pcb (power tree and stack-up), mfg, launch_if, compliance, optpay,
fe_bridge (cantilever), review_pack (PDR pack), gnc_lab. `compare_*` show the overlay of a changed
case on the example (powerbal, thermnet, sclink). The first pass's `_fr`, `page_*` files are kept.
Made with `tools/c2o_web/scripts/screenshot_tools.py`.

## 10. Sandbox changes (second pass)

`tools/c2o_web/src/c2o_web/worker.py`, `registry.py`, `runner.py`. A tool asks for exceptions in its
own `pyproject.toml` under `[tool.c2o_web]` (read by `registry.web_options`, which keeps only the known
keys and plain repository-relative paths):

| Key | Effect | Used by |
|---|---|---|
| `loopback = true` | `socket.connect/bind/sendto/sendmsg` only to 127.0.0.0/8 and ::1 (IPv4 and IPv6 sockets; no Unix sockets); `getaddrinfo` only for `localhost` or loopback literals | fsw_sil |
| `child_modules = [...]` | `python -m <module>` for those modules only; the worker rewrites the command to `python -B -c CHILD_BOOT ...`, which installs the same audit hook (same read and write roots, same network rule, no further children) before the module runs; the run may signal only the children it started | fsw_sil (`smo_simulator.server`, `c2o_fsw_sil.runtime`) |
| `read = [...]` | extra repository folders, read only | fsw_sil (`sim/packages`) |
| `inputs = [{path, key?}]` | the repository file is copied beside the case in the run folder; lines of the case naming it (`key:` value, list item or flow list) are pointed at the copy; the same rewrite is applied when a student copies the example or loads the worked example | dependability (rate table), launch_if (testlevels environment), review_pack (se_trace budgets, VCD, evidence) |

For every tool, name lookups (`gethostbyname`, `gethostbyaddr`, `getnameinfo`) and `sethostname`
are now refused, and every refused event is recorded in `denied`. Tests
(`tests/test_c2o_web_confinement.py`): the default sandbox refuses connect, bind, lookups and Unix
sockets; a loopback tool reaches loopback and nothing else (192.0.2.1, 10.0.0.1, IPv4-mapped 8.8.8.8,
0.0.0.0, Unix socket, DNS refused); a declared child cannot read `/etc`, write outside the run, connect
out or start a process, but reaches loopback; an undeclared module and any other command are refused;
a declared input is copied and found, and is not reachable without the declaration;
`web_options` drops unknown keys, `..` and absolute paths, bad module names. The fsw_sil SIL examples
(15 to 20 s each) and the dependability, launch_if and review_pack PDR examples now run on the site.

## 11. Forms, previews, comparison, accessibility (second pass)

**Forms.** `static/form.js` offers a unit list for quantities whose unit is in a known family (length,
mass, power, time, angle, temperature, frequency, rate, voltage, current, energy, area, dB), and shows
help text and the allowed range, with a range check, when the tool provides them: `FIELDS` in
`<tool>.cases` (`{"loads.orbit_average": {"unit": "W", "min": 0}}`) and catalogue keys
`<tool>.field.<key path>` in the tool's own English and French catalogues, read by the worker's
describe run and put in the page as `case-fields`. No tool provides them yet, so today's forms show
units and grouping only. YAML stays as the advanced view.

**Input previews** beside the form: orbit (as before); pcb stack-up to scale; thermnet node limits
(the tracks the results will fill); sclink slant range against elevation with the case's elevations;
harness connectors per unit with family and net classes.

**Comparison.** `C2OViz.compare` checked in Chromium on real runs (a changed case against the example)
for powerbal, thermnet and sclink: line panels overlay at most three pairs matched by series name (the
user's in colour, the example's in grey dashes), end labels widened; bars carry the example as a
dashed tick; other panels pair side by side. The compare page itself could not be opened: the
`tools/missions/eosat1` package being built is refused by the loader while its manifest is incomplete.

**Known defects fixed.** At phone width the bar value now sits on the name line, right-aligned, clear of
the requirement tick (and long names are shortened to make room); on desktop a value next to a tick is
placed past it. The eclipse swatch in the orbit legend is drawn in the text colour.

**Accessibility.** axe-core 4 (installed with npm outside the repository, injected by Playwright,
nothing bundled into the site) on all 25 tool pages with an EOSAT-1 result shown, in light and dark,
and on the editor with its input preview: first run 2 rule types (`landmark-unique`: every Markdown
result table was a region named "Result table"; `empty-table-header`: orbenv and optpay check names
were empty in the run's own checks table). Both fixed (regions named "Result table n, <heading>";
check names translated from the tool's catalogue key); second run: **0 violations** on 25 × 3 pages. Keyboard: every bar, node, step and point is a focusable
item in drawing order with its tooltip on focus; line charts take arrow keys; each table twin is a
`<details>` reached by Tab; `prefers-reduced-motion` removes the resize debounce and any transition.
