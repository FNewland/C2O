# Storyboard audit before the re-render, December 2026

For Franz, before the English voice redo (`VOICE_REDO_EN.md`) and the winter 2027 renders. Written
11 December 2026 on branch `oer-book-design`; second pass the same day (explainer pages corrected, holds lifted, course pack rebuilt). All 84 storyboards were read against the simulator
(`sim/configs/eosat1`: telecommand and telemetry catalogues, procedures, the iodine thruster in
`subsystems/prop.yaml`, S12 monitors and ground limits), SpaceCDF as built (`design/frontend/src` and its
French catalogues, `design/configs`), mission control as built (WP5 crew code and its static UI), the course
pack (`schedule.yaml`, `OPEN_QUESTIONS.md`, the templates and briefs), D1 *Concurrent Spacecraft Design*
(Table 8.4 for margins) and `docs/plan_2027-01` (STATUS, rulings, SIM_SESSIONS, SPACECDF_GUIDED,
SPACECDF_VERIFICATION). Narration, on-screen steps, captures and questions were checked in both
languages. French was changed only where it was wrong or where the English change required it.

Checks that found nothing to change: no storyboard names a telecommand, parameter or procedure card that
is missing from the simulator catalogues (every `UPPER_CASE` identifier, `subsystem.name` parameter,
`0x….` parameter id in a selector and `LEOP/COM/NOM/CTG/EMG/EOL-nnn` id was looked up); no monopropellant,
tank pressure, isolation or latch valve, or `PROP_ISO_*` command in any EOSAT-1 storyboard (the cold-gas
and green-monopropellant comparison in `V-DES-14` is the generic trade of D1 §12.2, not EOSAT-1); no
storyboard states the counts of monitors, limits or parameters; no « carnet de bord », no Moodle
submission, no documentation page on c2o.live, no "SpaceCDF textbook"; worksheet and decision ties all
resolve (`validate`); every English UI string a capture names exists in the tool's code, and every
selector id or `data-testid` exists (static check). The writing rules were applied to every sentence
touched, in both languages; a scan of the changed sentences finds no stock word, em dash, "not A but B"
frame or lone É.

## (a) Every storyboard

"Both languages changed" means the French render must be redone too. No storyboard needed an English-only
change: every correction was a fact, and the French said the same wrong thing. Older = rendered before
(55); new = written for winter 2027 (29), which are rendered in both languages in any case.

| Totals | |
|---|---|
| Unchanged | 45 (44 older, 1 new) |
| Both languages changed, ready to render | 15 (10 older, 5 new); the seven explainer pages these film were corrected on 11 December (second pass) |
| Held (`hold:` with its reason) | 24 (1 older, 23 new); 13 of them also have corrected text |

| Week | Storyboard | | Status | Why |
|---|---|---|---|---|
| 1 | `V-DES-01` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 1 | `V-DES-02` | older | Both languages changed | margins: 20 % early, 10 % in Phase B (PDR), 5 % at CDR, none in production; seprocess.html bars, note and Table 8.4 corrected |
| 1 | `V-CRS-01` | new | Both languages changed | sign-in: open c2o.live and choose Sign in; the logbook stays open beside the work (no 'open the logbook') |
| 2 | `V-CRS-02` | new | Both languages changed | 'Thirty people…' (class size unknown, 10 to 40) replaced by 'Each of you will describe it a little differently' |
| 2 | `V-DES-03` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 2 | `V-SCDF-01` | older | Both languages changed | logbook retention (kept to 14 May 2027, private to you); capture selector fixed: D-1.4-PROBLEM shows 'Worksheet 1.1', not 1.4 |
| 2 | `V-SCDF-25` | new | Held (unchanged) | script matches Seats › Decision log › Download PDF, the AI-use field and the Now box as built; actions not yet run |
| 2 | `V-SCDF-14` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 2 | `V-SCDF-08` | older | Held, both languages changed | step 4 rewritten for the create-mission page as built (three choices, roles in the room); seats narration: several people per role, proposals; mission definition (orbit, LTAN, payloads, UHF link, drag sail) moved to Traceability with its actions. Silent take needed |
| 2 | `V-SCDF-10` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 2 | `V-DES-05` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 2 | `V-SCDF-11` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 2 | `V-SCDF-27` | new | Held (unchanged) | labels checked in the frontend (verification: how?, Nothing is decided until…, gaps that stop the PDR, Propose groupings, draft banner); silent take still needed |
| 3 | `V-SEAT-01` | new | Held (unchanged) | checked against the guided task list (task ids exist); actions are placeholders |
| 3 | `V-SEAT-02` | new | Held (unchanged) | checked against the guided task list (task ids exist); actions are placeholders |
| 3 | `V-SEAT-03` | new | Held (unchanged) | checked against the guided task list (task ids exist); actions are placeholders |
| 3 | `V-SEAT-04` | new | Held, both languages changed | week 3 task 2: the block starts with no mass and no power (was 'replacing the starting values') |
| 3 | `V-SEAT-05` | new | Held, both languages changed | week 3 task 2: the block starts with no mass and no power (was 'replacing the starting values') |
| 3 | `V-SEAT-06` | new | Held, both languages changed | as the other subsystem roles; capture names the tool's mode COARSE_SUN (not SUN_POINT) |
| 3 | `V-SEAT-07` | new | Held, both languages changed | week 3 task 2: the block starts with no mass and no power (was 'replacing the starting values') |
| 3 | `V-SEAT-08` | new | Held, both languages changed | week 3 task 2: the block starts with no mass and no power (was 'replacing the starting values') |
| 3 | `V-SEAT-09` | new | Held, both languages changed | week 3 task 2: the block starts with no mass and no power (was 'replacing the starting values') |
| 3 | `V-SEAT-10` | new | Held, both languages changed | week 3 task 2: the block starts with no mass and no power (was 'replacing the starting values') |
| 3 | `V-SEAT-11` | new | Held (unchanged) | checked against the guided task list (task ids exist); actions are placeholders |
| 3 | `V-SCDF-17` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 3 | `V-DES-04` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 3 | `V-SCDF-04` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 4 | `V-DES-06` | older | Both languages changed | question Phase B 20 to 10 % (4.42 x 1.10 = 4.86 kg, 19 %), Table 8.4; compound margins about 10 % in Phase C, Phase D margin to the allocation only; budgets.html compound scene and table references corrected |
| 4 | `V-SCDF-12` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 4 | `V-SCDF-02` | older | Both languages changed | Table 8.4 of Concurrent Spacecraft Design (was 'Table 8.3 of the textbook'); question: 10 % at PDR, 5 % at CDR, 0 % in Phase D |
| 4 | `V-SCDF-18` | older | Both languages changed | margin ladder 20 / 10 at PDR / 5 at CDR (was 20/15/10); N7 option 'the ten percent of the ladder' (the tool computes 10 %) |
| 4 | `V-DES-07` | older | Both languages changed (page only) | narration correct; power.html label now cites Table 8.4 for the Phase A margin, so both language takes change |
| 4 | `V-CON-02` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 4 | `V-DES-08` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 4 | `V-CRS-03` | new | Both languages changed | PDR conditions, report sections and annex now include verification (2.5, matrix, test plan); 'six rows' of the rubric replaced (row 1.3 added); pdr.html updated to match (verification box, report rows, row 1.3); length_min 6 to 4 |
| 5 | `V-DES-09` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 5 | `V-DES-10` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 5 | `V-SCDF-03` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 5 | `V-DES-14` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 5 | `V-SCDF-09` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 5 | `V-SCDF-13` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 5 | `V-SCDF-19` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 5 | `V-SCDF-26` | new | Held, both languages changed | report sections fixed (2.5 is verification, 2.6 open points and risks; annex with matrix and test plan); 'not after it' frame removed; hold reason updated (WP6 landed) |
| 5 | `V-SCDF-05` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 5 | `V-SCDF-20` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 6 | `V-SCDF-06` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 6 | `V-DES-11` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 6 | `V-DES-12` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 6 | `V-DES-13` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 6 | `V-SCDF-22` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 6 | `V-SCDF-23` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 6 | `V-SCDF-15` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 6 | `V-SCDF-24` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 6 | `V-SCDF-07` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 6 | `V-SCDF-21` | older | Unchanged | narration checked; capture not run since the guided SpaceCDF (11 Dec): silent take first |
| 7 | `V-OPS-14` | new | Both languages changed | five ground stations (O'Higgins added), a contact lasts 8 to 17 min, weeks 10 and 11 fly a routine day, every pass flown is real, 'welcome page you see when you sign in'; opsintro.html updated to match (five stations, routine day, welcome page); length_min 6 to 4 |
| 7 | `V-OPS-15` | new | Held, both languages changed | 'welcome page you see when you sign in' (the next slot is shown at app.c2o.live, not on the public site); hold reason updated (WP5 landed) |
| 7 | `V-CON-05` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 7 | `V-CON-06` | older | Both languages changed | DETUMBLE is refused without the magnetometer, so the example becomes 'the magnetometer drops out after the command', in the narration and on tc-life.html |
| 7 | `V-OPS-01` | older | Both languages changed | logbook: kept until 14 May 2027 for the course (was 'deleted 48 h after the last entry') |
| 8 | `V-OPS-16` | new | Held, both languages changed | several operators: the command key (only its holder sends; the others prepare, acknowledge, answer polls, ask for the key); capture rings the crew bar; hold reason updated |
| 8 | `V-OPS-02` | older | Unchanged | narration checked against the cards; selectors and names checked statically |
| 8 | `V-OPS-03` | older | Unchanged | narration checked against the cards; selectors and names checked statically |
| 8 | `V-PLN-01` | older | Unchanged | narration checked against the cards; selectors and names checked statically |
| 8 | `V-CON-04` | older | Unchanged | explainer; narration checked against D1 / the simulator |
| 9 | `V-CNSL-01` | new | Held, both languages changed | 'a contact of eight to seventeen minutes' (was a pass of 8 to 10); hold reason updated |
| 9 | `V-CNSL-02` | new | Held (text unchanged) | checked; hold reason updated (WP5 landed: write the actions with a class registry) |
| 9 | `V-CNSL-03` | new | Held (text unchanged) | checked; hold reason updated (WP5 landed: write the actions with a class registry) |
| 9 | `V-CNSL-04` | new | Held (text unchanged) | checked; hold reason updated (WP5 landed: write the actions with a class registry) |
| 9 | `V-CNSL-05` | new | Held (text unchanged) | checked; hold reason updated (WP5 landed: write the actions with a class registry) |
| 9 | `V-CNSL-06` | new | Held (text unchanged) | checked; hold reason updated (WP5 landed: write the actions with a class registry) |
| 9 | `V-CNSL-07` | new | Held, both languages changed | the thruster also keeps the orbit against drag (the routine day flies an orbit-maintenance arc); hold reason updated |
| 9 | `V-OPS-04` | older | Both languages changed | LEOP-002 step 1 bus voltage band 28.4 to 34.6 V (narration said 29.6) |
| 9 | `V-OPS-05` | older | Unchanged | narration checked against the cards; selectors and names checked statically |
| 9 | `V-OPS-06` | older | Both languages changed (question only) | question q4: DETUMBLE without the magnetometer is now refused by the spacecraft; narration unchanged |
| 9 | `V-OPS-07` | older | Unchanged | narration checked against the cards; selectors and names checked statically |
| 9 | `V-OPS-08` | older | Unchanged | narration checked against the cards; selectors and names checked statically |
| 9 | `V-OPS-09` | older | Unchanged | narration checked against the cards; selectors and names checked statically |
| 9 | `V-OPS-10` | older | Unchanged | narration checked against the cards; selectors and names checked statically |
| 9 | `V-OPS-11` | older | Unchanged | narration checked against the cards; selectors and names checked statically |
| 10 | `V-OPS-12` | older | Unchanged | narration checked against the cards; selectors and names checked statically |
| 10 | `V-OPS-13` | older | Unchanged | narration checked against the cards; selectors and names checked statically |
| 10 | `V-CRS-04` | new | Both languages changed | revised (Q27): the same routine day for both teams, real passes (8 to 17 min contacts, x10 between passes), a contingency each evening, different on the two evenings and never named, handover note, practice slots to 23:00; title and summary; simday.html updated to match; length_min 5 to 4 |
| 12 | `V-CRS-05` | new | Unchanged (new: both languages) | checked against the portfolio briefs; length_min 5 to 3 (narration 2.8 / 3.1 min) |

## (b) The render list, in week order

Run from `~/C2O/video` with the video environment active, after `python -m c2ovideo validate` and
`python -m pytest -q tests`. The new English voice is installed first (`VOICE_REDO_EN.md` §3); the
French audio cache is kept, so a French re-render voices only the sentences that changed.

### 1. SpaceCDF: a silent take first

The SpaceCDF captures of the older videos were written before the guided SpaceCDF landed on
11 December (task list, docked logbook, roles panel) and have not been run since. One selector was
already wrong (`V-SCDF-01`, fixed). A silent English take of each shows a failing step in
`out/<id>/take-en/FAILED_<step>.png` in a few minutes, without the voice:

```bash
for id in V-SCDF-14 V-SCDF-10 V-SCDF-11 V-SCDF-01 V-SCDF-17 V-SCDF-04 V-SCDF-12 V-SCDF-02 V-SCDF-18 \
          V-SCDF-03 V-SCDF-09 V-SCDF-13 V-SCDF-19 V-SCDF-05 V-SCDF-20 \
          V-SCDF-06 V-SCDF-22 V-SCDF-23 V-SCDF-15 V-SCDF-24 V-SCDF-07 V-SCDF-21; do
  python -m c2ovideo build $id --tts silence --lang en >/dev/null 2>&1 && echo "ok $id" || echo "FAILED $id"
done
```

The Northern Fire and Ice videos (`V-SCDF-09` to `V-SCDF-24`) seed their study from
`design/tests/fixtures/nfi/`, which another package was changing on 11 December: run their silent takes
after that work is committed.

### 2. English only (French unchanged): 44 older videos

```bash
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh V-DES-01                                            # week 1
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh V-DES-03 V-SCDF-14 V-SCDF-10 V-DES-05 V-SCDF-11    # week 2
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh V-SCDF-17 V-DES-04 V-SCDF-04                       # week 3
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh V-SCDF-12 V-CON-02 V-DES-08                        # week 4
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh V-DES-09 V-DES-10 V-SCDF-03 V-DES-14 V-SCDF-09 V-SCDF-13 V-SCDF-19 V-SCDF-05 V-SCDF-20   # week 5
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh V-SCDF-06 V-DES-11 V-DES-12 V-DES-13 V-SCDF-22 V-SCDF-23 V-SCDF-15 V-SCDF-24 V-SCDF-07 V-SCDF-21   # week 6
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh V-CON-05                                            # week 7
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh V-OPS-02 V-OPS-03 V-PLN-01 V-CON-04                # week 8
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh V-OPS-05 V-OPS-07 V-OPS-08 V-OPS-09 V-OPS-10 V-OPS-11   # week 9
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh V-OPS-12 V-OPS-13                                  # week 10
```

`LANG_ONLY=en` assumes the French of these videos was built on the Mac before; `python -m c2ovideo langs`
afterwards lists any video that lacks one.

### 3. Both languages: corrected or new, ready now (16)

French first for the new ones, as `RENDER_AND_PUBLISH_2027.md` §2 says. `V-DES-02` (needed 4 January)
and `V-CON-06` first.

```bash
FORCE=1 bash scripts/render_all.sh V-DES-02 V-CON-06                         # first
FORCE=1 bash scripts/render_all.sh V-CRS-01                                  # week 1 (needed 4 January)
FORCE=1 bash scripts/render_all.sh V-CRS-02 V-SCDF-01                        # week 2
FORCE=1 bash scripts/render_all.sh V-DES-06 V-SCDF-02 V-SCDF-18 V-DES-07 V-CRS-03   # week 4
FORCE=1 bash scripts/render_all.sh V-OPS-14 V-OPS-01                         # week 7
FORCE=1 bash scripts/render_all.sh V-OPS-04 V-OPS-06                         # week 9
FORCE=1 bash scripts/render_all.sh V-CRS-04                                  # week 10
FORCE=1 bash scripts/render_all.sh V-CRS-05                                  # week 12
```

`V-OPS-06` changed only in a question and `V-DES-07` only on its explainer page, so their French audio
comes from the cache; the builds are still needed for the French videos and H5P packages.

The seven explainer pages (`video/explainers/`) were corrected in both languages and each changed scene
was screenshotted at 1920 × 1080 in English and French: `seprocess.html` (margin bars 20/20/10/5/0 %,
note, Table 8.4), `budgets.html` (compound scene about 10 % in Phase C and "≥ 0 %" in Phase D, Table
8.4, the foot's table numbers 8.1, 8.4, 8.5), `power.html` (Table 8.4), `tc-life.html` (the magnetometer
"has dropped out"), `pdr.html` (a fifth condition, verification; report rows with verification and the
annex's matrix and test plan; rubric row 1.3), `opsintro.html` (five ground stations with O'Higgins, the
routine day in week 10, the welcome page after sign-in), `simday.html` (the routine day on real passes, a
different contingency each evening, two practice slots to 23:00). Two lines that overflowed at the first
look (a note in `budgets.html`, a box in `pdr.html`) were shortened.

### 4. Held (24): what to check before removing `hold:`

| Videos | Week | Check first |
|---|---|---|
| `V-SCDF-08` | 2 | silent take of the rewritten step 4 (three choices, roles) and of the mission definition in Traceability (the first payload is now added there with `nth: 0`) |
| `V-SCDF-25`, `V-SCDF-27` | 2 (required) | silent take; `V-SCDF-25` needs a seeded study with three or four decision records |
| `V-SEAT-01` to `V-SEAT-11` | 3 | actions are placeholders: write them against the guided task list and roles panel, then a silent take |
| `V-SCDF-26` | 5 (required) | actions are placeholders: Export › Design Reviews › PDR review data pack and the decision-log export |
| `V-OPS-15`, `V-OPS-16`, `V-CNSL-01` to `V-CNSL-07` | 7 to 9 | actions are placeholders: mission control with a class registry (crew bar, command key, observer view, outside-slot page) |

When a hold is removed, render both languages: `FORCE=1 bash scripts/render_all.sh <ids>`.

### The course pack

Rebuilt on 11 December after these changes: `tools/build_schedule.py` (schedule.yaml, release calendar,
course order), `build_sessions.py`, `build_notices.py` and `build_templates.py`; `check_pack.py` passes.
The storyboard lengths moved: `length_min` of `V-CRS-03` 6 to 4, `V-CRS-04` 5 to 4, `V-CRS-05` 5 to 3,
`V-OPS-14` 6 to 4 (from the silent drafts, 3.1 to 4.3 minutes in French; these four film only an
explainer page, so the draft length is the video length), and the word-count estimates of `V-DES-06`
(5 to 6) and `V-SCDF-08` (9 to 11). Required watching is now about 21 minutes in week 4, 23 in week 7,
4 in week 10 and 3 in week 12; the week 3, 6, 9 and 11 notices and the session plans carry the new
figures. The `length_min` of the held tool videos (V-SEAT, V-CNSL, V-OPS-15/16, V-SCDF-25 to 27) were left:
their narration runs 2 to 3.3 minutes, and the screen actions, not yet written, add to it.

## (c) What could not be verified here

* Silent French takes of `V-DES-02` and `V-CON-06` (explainer pages) were run here and a frame of each
  corrected scene checked; no other capture was run against a live tool. Captures were checked statically (selectors, ids, `data-testid`,
  UI strings in code and catalogues); a step can still time out on a hidden tab or a docked panel. Section
  (b) 1 is the check for SpaceCDF; the mission control videos (`V-OPS-*`, `V-PLN-01`) run without a class
  registry, where WP5 leaves mission control as it was, but they were not run either.
* The older storyboards were all read; those checked line by line against their source (cards, D1, the
  configs) are the design and concept explainers, `V-OPS-01` to `V-OPS-11`, `V-PLN-01`, `V-CON-05/06`
  and `V-SCDF-01/02/04/05/06/08/15/18/21`. `V-OPS-12`, `V-OPS-13`, `V-CON-02`, `V-CON-04` and the other
  Northern Fire and Ice walkthroughs (`V-SCDF-03/07/09/10/11/12/13/14/17/19/20/22/23/24`) were searched for
  the known changes (propulsion, margins, counts, logbook, seats and roles, passes, course facts) and
  their identifiers checked, but their numbers were not recomputed.
* `V-DES-01`: "In 2024 the sector generated about five billion dollars and more than twenty-eight thousand
  jobs" and "a Canadian Space Launch Act was introduced in April 2026 and is still before Parliament" are
  dated facts that this audit could not check.
* **Erratum candidate for the O1 revision:** the book card LEOP-002 (*Spacecraft Mission Operations*) gives
  the bus voltage as "≥ 28.8 V (cross-check)", the simulator procedure `leop/initial_health_check.md`
  shown in `V-OPS-04` as 28.4 to 34.6 V. The published book is unchanged; the video follows the procedure
  on screen. One of the two should be aligned at the next O1 revision.
* The NFI fixture's logbook (`design/tests/fixtures/nfi/logbook.yaml`, outside this audit) still quotes
  "15 % at SRR/PDR, 10 % at CDR"; it appears on screen only if a video opens that entry.

## Open questions, with the default used

1. **Older SpaceCDF captures**: not held; checked with silent takes before the English render
   (section (b) 1). Holding all 22 would have kept them out of `render_all.sh` with no failure seen yet.
2. **Logbook retention in narration**: "kept until 14 May 2027" (ruling O1). The local video stack has
   no course hold, so the logbook on screen may show a date 48 hours ahead.
