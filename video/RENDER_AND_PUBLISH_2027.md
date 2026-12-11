# Winter 2027: render and publish the course videos

For the owner, on the Mac. Written 11 December 2026 (work package 3). The pipeline itself is
described in `README.md`; Moodle's side in `design/moodle/REBUILD_AND_UPLOAD_2027-01.md`.

## What is ready, and what waits

The 28 new videos have storyboards in English and French (ids in `new_video_ids.yaml`; WP1's
working ids `NEW-…` map to them). Two kinds:

| Renders now (animated pages, no tool screens) | Held until other packages land (`hold:` in the storyboard) |
|---|---|
| `V-CRS-01` set-up (needed 4 January) | `V-SCDF-25` decision-log export (WP6 landed: check the take once) |
| `V-CRS-02` MCR (needed 11 January) | `V-SEAT-01` to `V-SEAT-11` role introductions (WP6, WP7) |
| `V-CRS-03` PDR (needed 25 January) | `V-SCDF-26` exports for the PDR (WP6) |
| `V-OPS-14` introduction to operations (22 February) | `V-OPS-15` tools tour, `V-OPS-16` teams and observers (WP5) |
| `V-CRS-04` simulation day (15 March) | `V-CNSL-01` to `V-CNSL-07` console videos (WP5) |
| `V-CRS-05` portfolio (5 April) | |

`bash video/scripts/render_all.sh list` shows each video with `[held: …]` where it waits. A held
storyboard has its full script, questions and a capture plan per step (`capture:`); its browser
actions are placeholders until the screens exist. When a package lands, the actions are written
against the real screens, the storyboard is checked with a silent take, and `hold:` is removed
(ask for this; it is a short job per video).

## The first batch: the two videos of 11 January

Needed when the week 2 section opens on Monday 11 January at 20:45: **`V-CRS-02`** (Our Mission
Concept Review) and **`V-SCDF-25`** (Exporting your decision log). Add **`V-CRS-01`** (set-up),
which the week 1 section needs from Monday 4 January.

`V-CRS-02` and `V-CRS-01` render today. `V-SCDF-25` films the decision-log export, which WP6
landed on 11 December (Seats › Decision log › Download PDF, already named for Brightspace); its
script follows that screen, and its browser actions have not been run yet. Before rendering it,
check the take once without a voice (about 3 minutes, needs SpaceCDF, which starts itself):

```bash
python -m c2ovideo build V-SCDF-25 --tts silence --lang en
open out/v-scdf-25/v-scdf-25.en.mp4            # silent: check that each step shows what its capture: line says
```

If a step fails (`out/v-scdf-25/take-en/FAILED_<step>.png` shows where), the setup probably
needs a seeded study with a few decision records: ask for the storyboard to be fixed. When the
silent take is right, delete the `hold:` line in `storyboards/V-SCDF-25.yaml` and continue with
step 2. WP1's decision-log guide still describes the older export (Logbook › Export, print to
PDF) and should be updated to match.

### 1. Once per term: pull and check

```bash
cd ~/c2o && git pull
cd video && source .venv/bin/activate
python -m c2ovideo validate                    # every storyboard, both languages, the term order
python -m pytest -q tests                      # about 15 s; includes the both-languages checks
python -m c2ovideo fetch-h5p                   # only if the H5P libraries are missing
```

### 2. French first

Render the French take alone, watch it, fix, and only then render both languages.

```bash
python -m c2ovideo build V-CRS-02 --lang fr    # MCR, French only: about 10 to 20 minutes the first time
open out/v-crs-02/v-crs-02.fr.mp4              # watch it with its captions
python -m c2ovideo check V-CRS-02 --lang fr    # optional: speech recognition, worst sentences first (needs faster-whisper)
```

A wrong word: fix the French `say:` text in `storyboards/V-CRS-02.yaml`. A mispronounced
identifier or name: add it to `lexicon/fr.yaml` (`design.c2o.live`, `communiversity.studio` and
`ON27` were added for these videos). Run the same `build … --lang fr` again: only the changed
sentences are voiced again (the rest come from `~/.cache/c2o-video/tts/`).

The review page (`/videos/v-crs-02/review` once published) plays each sentence with the text the
voice was given, EN and FR side by side; `python -m c2ovideo reviews` lists open notes.

### 3. Both languages, published

When the French is right:

```bash
bash scripts/render_all.sh V-CRS-02 V-CRS-01   # EN and FR, H5P packages, published to sim/workspace/videos
python -m c2ovideo repack                      # H5P editor libraries Moodle needs (as in WP2's guide)
python -m c2ovideo langs V-CRS-02 V-CRS-01     # both languages built in out/ and listed in the catalogue
```

Do not use `LANG_ONLY=en` for a video whose French has never been built on this Mac: the English
build is published and the French is reported missing by `langs`. (Publishing no longer deletes
a French version that was already published.)

**Time on an M-series Mac** (estimates; the 2-core cloud machine voices about one sentence a
minute, a Mac several times faster): narration is the long part, about 40 sentences per language
for the MCR video and 20 for the export video; the capture runs in real time (5.5 and 2 minutes
per language); assembly and packaging take a minute or two per language. Count about 30 to 45
minutes for `V-CRS-02` in both languages, 15 to 25 for `V-SCDF-25`, 25 to 35 for `V-CRS-01`.
Re-running after a wording change costs only the changed sentences and the capture.

### 4. Publish to c2o.live

```bash
cd ~/c2o
deploy/gcp/c2o up                              # if the ground VM is not running
deploy/gcp/c2o videos push                     # the whole sim/workspace/videos folder replaces the VM's copy
```

The library is then at `https://app.<domain>/videos`. For the public site (no sign-in):

```bash
deploy/gcp/c2o site build --videos             # includes sim/workspace/videos; the audit must pass
deploy/gcp/c2o site push
```

### 5. Publish to Moodle (communiversity.studio)

The Moodle build takes the H5P packages from `video/out/<slug>/<slug>.{en,fr}.h5p`. Follow
`design/moodle/REBUILD_AND_UPLOAD_2027-01.md` sections 3 to 5; in short:

```bash
cd ~/c2o/design/moodle/course
python3 manifest.py --bundle ~/orbit_north_bundle --allow-missing   # lists what is not built yet
rsync -av --delete -e "ssh -i $SSH_KEY" ~/orbit_north_bundle/ "$MOODLE_SSH":/srv/orbit_north/bundle/
ssh -i "$SSH_KEY" "$MOODLE_SSH"
cd /srv/orbit_north/bundle && sudo -u www-data php8.3 build_course.php --dry-run
sudo -u www-data php8.3 build_course.php
sudo -u www-data php8.3 verify_course.php      # every video: an EN and an FR activity with a good package
```

Until WP1's `schedule.yaml` names the new videos by their pipeline ids (or the manifest reads
`video/new_video_ids.yaml`), `manifest.py` lists the new videos as having no storyboard. Check
the `MISSING:` lines for `NEW-MCR` and `NEW-EXPORT-01` before the 11 January upload.

## Later batches

Each batch follows steps 2 to 5, French first.

| Batch | Videos | Section opens (need-by) | Renders when |
|---|---|---|---|
| 2 | `V-SEAT-01` to `V-SEAT-11` | 18 January, 20:45 | WP6 and WP7 have landed and the captures are written |
| 3 | `V-CRS-03` (PDR) | 25 January | now |
| 4 | `V-SCDF-26` | 1 February | WP6 has landed |
| 5 | `V-OPS-14`, `V-OPS-15` | 22 February | `V-OPS-14` now; `V-OPS-15` after WP5 |
| 6 | `V-OPS-16` | 1 March | after WP5 |
| 7 | `V-CNSL-01` to `V-CNSL-07` | 8 March | after WP5 |
| 8 | `V-CRS-04` | 15 March | now |
| 9 | `V-CRS-05` | 5 April | now |

Groups for `render_all.sh`: `course` (V-CRS), `seats`, `consoles`, `batch1`. The videos that
render now can be done in one evening: `bash scripts/render_all.sh course V-OPS-14`.

## Drafts, before the real render

`python -m c2ovideo draft ID …` (or `--all`) writes a silent H5P package per language from the
storyboard alone: a card per step with its title, the narration as written and what the final
take will show, timed as the narrator would read it, with captions, chapters and the questions.
About half a minute per video and language; nothing to start, no voice. The packages go to
`video/out/_drafts/<slug>/` and are titled DRAFT / BROUILLON; Moodle's manifest and `publish`
never read that folder. Use them to check the French script, the questions and the captions in a
test course; do not give them to students.

## Lengths

The narration of the new videos runs 2 to 5 minutes (drafts: `out/_drafts/*/<id>.<lang>.json`,
`duration`); screen actions add to that in the real takes. That is shorter than WP1's estimates
of 3 to 7 minutes, on purpose: one purpose per video.
