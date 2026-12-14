# Capture fixes, 13 December 2026

Ten SpaceCDF videos stopped at a screen-capture step in the render of 12 December (V-SCDF-01, 02,
03, 04, 05, 06, 11, 20, 22, 24). Their storyboards were written for the whole workbench. Since then
SpaceCDF has gained the guided view, seats, the docked logbook and input gating for analyses. No
narration (`say:`) was changed. Only the capture steps, the video seed and the capture stack changed.

## What changed in the pipeline

* `c2ovideo/capture.py`: a new action, `show_everything: {}`. It presses "Show everything (N more
  tabs)" in the tab bar on camera, as a student would. If that button is not there it ticks the
  rail's "Show everything" box. It does nothing when no task hides anything. The choice is kept in
  the browser (`scdf.guide.view`), so one press per video is enough.
* `c2ovideo/nfi_seed.py`: `define_inputs(client, study, analyses)` and `seed(..., inputs="...")`.
  Off camera, the seat that owns each required input confirms it ("this value is ours"), using the
  value the browser reads from the model (a Python port of `gating.ts readInputValues`). The tool
  then shows those inputs as *defined*, not *changed*. An input with nothing in the model is never
  invented: the take stops with a message instead. The study keeps the seed's own values
  (`design/tests/fixtures/nfi/seed.py`, updated 12 December). The gate is not bypassed.
* `c2ovideo/stack.py`: the capture server sets the course's logbook hold,
  `SMO_LOGBOOK_KEEP_UNTIL=2027-05-14` (INSTRUCTOR_RUNBOOK.md), unless it is already set.
* `tests/test_capture_fixes.py`: checks that the test ids, the required-input lists (frontend gate
  and server gate) and the input-value reading match SpaceCDF, and that no storyboard that is not
  held waits for the old "Close the logbook" button.

## Per video: cause and fix

| Video | Cause | Fix |
|---|---|---|
| V-SCDF-01 | The logbook is docked now. The button is "Collapse the logbook to a strip". "Close the logbook" is only a tooltip. | `save` no longer closes it, so the logbook stays on screen while its footer and Worksheets tab are narrated. `stakeholders` collapses it first. |
| V-SCDF-02 | The task "State the mission need" is in work, so only Traceability is shown. | `mass` starts with `show_everything`. |
| V-SCDF-03 | Same hidden tab. Also, the link-budget tool now opens on the study's band preset. The EOSAT-1 seed has no band, so it opened on UHF (1 W, 9.6 kbit/s, +13 dB), not the narrated S-band. | `open` starts with `show_everything`. Setup sets the study's link band to S (`PATCH /mission`), which gives 2 W, 6 dBi, EIRP +7.5 dBW, FSPL 164.2 dB and a margin of +17.4 dB. |
| V-SCDF-04 | Same hidden tab. The flow-down form also no longer has a verification-method field: after Add, the row opens its verification with suggestions. | `tab` starts with `show_everything`. `flowdown` accepts the "Test at subsystem level, qualification" suggestion (EN `Test`, FR `Essai`). |
| V-SCDF-05 | Same hidden tab. | `drill` starts with `show_everything`. |
| V-SCDF-06 | Same hidden tab. FMECA was also waiting for its input "Equipment chosen under the subsystems". | `fmeca` presses `show_everything` after returning to level 0. Setup defines the `fmeca` input. |
| V-SCDF-11 | Analyses showed "Inputs needed" (0 of N), so no "Re-run" buttons and the nth=1..3 indexing broke. | The seed defines the inputs of mission simulation, ground segment and physics. The clicks use `[data-testid=run-…]`, not button order. |
| V-SCDF-20 | The design loop's 5 inputs were not defined, so Run Analysis was disabled. `rerun` had the same nth problem. | The seed defines the inputs of all six analyses. `rerun` runs all six by test id, as the narration says ("the design loop, the mission simulation, … and the FMECA"; "no run is left stale"). |
| V-SCDF-22 | "Close the logbook" (as 01). | `mdr` uses "Collapse the logbook to a strip". |
| V-SCDF-24 | "Close the logbook" (as 01). | `pdr` uses "Collapse the logbook to a strip". |

Intermittent timeouts on the Mac (01 `alternatives`, 04 `threshold`): neither happened here in 4
takes (EN and FR). No change was made for them.

## Verified here (silent takes, `--tts silence`, stills at 35 % and 95 % of every step)

| Video | EN | FR | Stills checked against the narration |
|---|---|---|---|
| V-SCDF-01 | passes | passes | logbook open through `save` (footer, Worksheets); wizard steps 1–3 |
| V-SCDF-02 | passes | passes | Budget › Mass (20 % at MDR), allocation +10 %, Power, power-by-mode, energy per orbit |
| V-SCDF-03 | passes | passes | S-band numbers as narrated; 5 Mbit/s gives +10.4 dB (−7 dB); 29 dBi gives +4.4 dB; uplink 20 W |
| V-SCDF-04 | passes | passes | 1 MR + 3 SR + 2 SS; SMART findings; SR-003 ≤ 12 kg, Inspection; parent MR-001; SR-002.1 with a Test entry |
| V-SCDF-05 | passes | passes | drill-down to EOSAT-1; interfaces; N² (EPS 3, OBC 11); ICD rail_voltage |
| V-SCDF-06 | passes | passes | risk matrix and table; FMECA run (8 single points), top risks, redundancy |
| V-SCDF-11 | passes | passes | the three analyses run; ground segment lists the four stations |
| V-SCDF-20 | passes | passes | design loop converged; all six analyses ok after `rerun` |
| V-SCDF-22 | passes | passes | MDR passed and recorded, PRR, SEMP, debris, ECP-02, SRR |
| V-SCDF-24 | passes | passes | trade score, margin, evidence, conditions, conditional decision, PDR passed and recorded |

Then `python -m c2ovideo validate` (no errors; the existing acronym warnings are unchanged), the
whole of `video/tests` (380 passed) and `design/moodle/tests` (19 passed).

## Videos that passed on the Mac: did they film the right screen?

V-SCDF-09, V-SCDF-13 and V-SCDF-19 were taken silently in English, with stills at every step.
Each one films the screen its narration describes. In all three there is one new transient: when
a step changes seat, SpaceCDF opens that seat's first panel (`configs/seats.yaml`, `sees_first`),
which for a subsystem seat is Analyses. Since the inputs are gated, that list now shows "Inputs
needed" for a few seconds before the storyboard moves on to Blocks or TM/TC. It shows in 09
(`aocs`, `comms`, `thermal`, `disposal`), 13 (`database`) and 19 (`link`). This is what a student
sees after switching seat, and no narration refers to it. None of the three films a wrong screen,
so the other older storyboards were not checked.

## Not verified, and points for the owner

* The voiced takes. Only silent takes were run here, so the step lengths differ from the voiced
  ones. The actions are the same.
* **Product (not patched): the logbook footer under a course hold.** With
  `SMO_LOGBOOK_KEEP_UNTIL=2027-05-14` the footer says "deleted from the server on Mon 17 May, 03:59
  (48 h after your last entry)". The date is the hold plus 48 h, but the wording still describes the
  48-hour rule (`design/frontend/src/logbook/format.ts deletionText`). V-SCDF-01 narrates "kept
  until 14 May 2027". The narration is not false, but the screen wording does not match it.
* **V-SCDF-20 `fdir` (narration vs screen, not changed):** "Flight rule one pauses the transmitter
  for every acquisition". The Operations tab shows the generic rules from
  `design/configs/cdr_rules.yaml`, where FR-01 is "No RF transmission before the separation
  RF-inhibit timer has expired". The NFI rule exists only in the seed's notes and requirements. To
  fix it, either the seed enters the NFI flight rules or the sentence is re-voiced. That is the
  owner's call.
* V-SCDF-03 narrates a margin of "seventeen and a half decibels". The screen shows +17.4 dB, at a
  slant range of 1720 km from 510 km.
* V-SCDF-04 `threshold`: Inspection is ticked in the edit form and the SMART finding clears. The
  row's new verification marker still reads "verification: how?", because the verification
  entries are separate from the method field.
* In French, the breadcrumb shows "Space Segment" untranslated (the block's own name in the seed).
* V-SCDF-08 is held and still clicks "Close the logbook". Rewrite it when its hold is lifted.

## Rerun on the Mac

```bash
cd ~/c2o && git pull
cd video && source .venv/bin/activate
bash scripts/render_campaign.sh
```

The ten videos have no finished marker, and their storyboards are newer than any marker, so the
campaign redoes only these ten: 01 and 02 in both languages, the other eight in English. Nothing
else is needed. `stack up spacecdf` rebuilds the SpaceCDF frontend if it is stale and now sets the
logbook hold itself. Nothing needs to be re-voiced, because no `say:` text changed and the cached
sentences are reused.
