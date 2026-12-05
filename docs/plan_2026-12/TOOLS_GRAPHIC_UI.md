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
| `network` | thermal nodes (harness and power tree later) | fixed layout; nodes coloured on a two-arm temperature scale with a scale legend, value printed on each node |
| `cubenet` | per-face quantities of a cuboid spacecraft (MMOD, face fluxes) | unfolded 6U net, sequential ramp, value per face |
| `orbit` | input preview | sketch of the Earth, the orbit from the altitude, the shadow and the eclipse arc from beta |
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

- **thermnet**: the conductor list (node pairs and conductance) in `data`, so the node diagram
  can draw the real network instead of a fixed layout; node limits in `data` (today only in the
  `nodes` table text).
- **powerbal**: the load by subsystem (or by mode) in `data`, for the budget bar by subsystem
  against generation; eclipse flags along the battery trace.
- **sclink**: the design-control table as numbers (`data.design_table`), so the waterfall does
  not read table text.
- **gnc_lab**: the open-loop frequency response (frequency, gain, phase) per mode in `data` or
  `series`, for the Bode plot with the margins marked. Today only the margins are given.
- **dvbud, orbenv, compliance**: the altitude history of each decay run (time, altitude), for
  the decay curve against the disposal rule. Today only the lifetimes are given.
- **radenv**: the part tolerance and required RDM beside the dose-depth curve, so the curve can
  carry the tolerance line.
- **se_trace**: parent and child links of each requirement in `data`, for the trace graph.
- **optpay**: check names and table headers come out as catalogue keys (`optpay.table.mtf`) when
  the result is read outside the tool's own renderer; the MTF and SNR curves as `series`.
- **dependability**: reliability at a list of times per block (for R(t) curves) and the tree
  structure of a fault tree (gates and events) in `data`.
- **orbenv, optpay**: several checks have an empty `name`.
- **struct**: `run_case` runs other examples through the method-status benchmarks; c2o_web now
  keeps the result of the run's own case, but the extra runs cost time.
- **adcsbud** `eosat1_actuators.yaml`, **se_trace** `budgets/eosat1_dv*.yaml`: fail on the
  propulsion change (`thrust_bol_n`, `isp_bol_s` no longer in `prop.yaml`).
- **testlevels** `spx_rpug_v11_environment.yaml`, **optpay** `eosat1_instrument.yaml`, and the
  `*_extensions.yaml` files sit in `examples/eosat1/` with schemas the runners do not accept;
  the page lists them as cases that cannot run.
- **c2o_web sandbox**: `fsw_sil` SIL cases need a loopback socket and `dependability` reads
  `design/configs/reliability_rates.yaml` relative to the repository; both fail inside the run
  sandbox today. `fe_bridge` and `review_pack` could not be captured here (external programs;
  no `run_case`).

## 8. Status (2026-12-05)

| Tool | View | Pictures |
|---|---|---|
| powerbal | own adapter | SoC with discharge spans; generation and DoD over the year with limits; sizing bars; generation by face (stack); radiation factors |
| thermnet | own adapter | node temperatures over the orbit with eclipse; ranges against limits with margins; node layout by temperature; absorbed heat on the cube net; view factors |
| sclink | own adapter | link budget waterfall with the policy line; margin against elevation per rate; pattern margin; volume per station; statistics; antennas |
| adcsbud | own adapter | pointing indices against requirements; variance share; momentum by source; torque by source |
| dvbud | own adapter | Δv waterfall against capability; propellant used against loaded; lifetimes against the rule |
| testlevels | own adapter | random ASD (log-log); sine levels; SRS; TVAC ranges against limits |
| struct | own adapter | margins of safety, smallest first; modes against the minimum; plate modes; responses |
| radenv | own adapter | dose against depth (log-log) with the design depth; sector dose by method; shielding per face; upset rates; DDD factors; spectra |
| orbenv | own adapter | density against altitude; lifetimes against the rule; AO erosion and fluence |
| se_trace | own adapter | VCD method matrix; close-out status; margins per review; coverage |
| mmod | own adapter + generic | penetrations per face on the cube net; flux against size |
| gnc_lab | own adapter + generic | detumble decay; phase margin per mode and axis |
| fsw_kit | own adapter + generic | response time against deadline; utilisation tile |
| pcb | own adapter + generic | stack-up cross-section |
| dependability, fpga_flow, fsw_sil, ait_kit, harness, mfg, launch_if, compliance, optpay, fe_bridge, review_pack | generic view | verdict tiles from the design checks; share of each limit used; step sequence (fsw_sil); the tool's tables as bars |

Still to build, in this order: fault tree and reliability curves (dependability); fpga_flow
utilisation and timing slack; fsw_kit PUS coverage matrix and task timeline; ait_kit and mfg
Gantt; harness wiring diagram and pin map; pcb power tree; launch_if envelope plan view; optpay
footprint, MTF and SNR curves; fe_bridge frame drawing; review_pack gate matrix; Bode plots and
decay curves once the tools give the data (section 7). Input previews exist for the orbit only;
the stack-up and thermal node previews in the editor are not built. Forms are still generated
from the case structure: units, ranges and help text need the per-tool `cases.SCHEMAS` proposed
in TOOLS_WEB.md §13. An axe and screen-reader pass on the new charts is still to do.

## 9. Screenshots

`tools_graphic/<tool>_<example>_<light|dark>_<desktop|375>.png` show the result section (heading,
verdict tiles, pictures) of the EOSAT-1 example for powerbal, thermnet, sclink, adcsbud, dvbud,
testlevels, struct, radenv, orbenv, se_trace, mmod, gnc_lab, fsw_kit and pcb; `_fr` files are the
French page (thermnet, sclink); `page_thermnet_header_*` is the top of a tool page (lifecycle
strip, flow strip, what you get) and `page_thermnet_editor_preview_*` the editor with the orbit
preview. Made with `tools/c2o_web/scripts/screenshot_tools.py`.
