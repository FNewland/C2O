# The lost French H5P content: findings

The owner reported after the November update: "I lost the French H5P content".
WP2 (Moodle) wrote the section below; WP3 (videos) adds the video side.

## Moodle side (WP2, 11 December 2026)

Not confirmed on the live server, which no package can reach. The verify
script now gives the answer there:

```bash
cd /srv/orbit_north/bundle
sudo -u www-data php8.3 verify_course.php --shortname=ORBIT-NORTH
```

Its `videos` block names every French activity that is missing, has an empty
package, a package in the wrong language, or one without its video.

What the code and a test install show:

1. **Moodle handles both languages the same way.** Each video is two
   `mod_h5pactivity` activities, idnumbers `<VIDEO>-EN` and `<VIDEO>-FR`,
   created from `video/out/<slug>/<slug>.{en,fr}.h5p` by the same code path.
   No step of `manifest.py` or `build_course.php` treats French differently.
2. **French packages deploy.** A French package from the current pipeline has
   the same structure as the English one (content.json compared field by
   field; only the strings and `h5p.json` language differ). In a scratch Moodle
   5.2.6+ (PostgreSQL), EN and FR packages of the same videos were created and
   deployed through `core_h5p` without error. Moodle's H5P framework sets no
   file-size or total-size limit, so a longer French video is not refused for
   its size.
3. **Nothing checked a package's content before upload.** The old
   `manifest.py` asserted only that each `.h5p` file existed (and with
   `C2O_MANIFEST_DRY` not even that), the bundle copied files only when their
   size changed, and the old `build_course.php` uploaded whatever it got. An
   empty, truncated or wrong-language French file would have reached Moodle
   unnoticed and shown as an activity with no content.
4. **Where a broken French file comes from.** `c2ovideo/h5p.py` truncated
   `<slug>.<lang>.h5p` before writing it, and French is built after English.
   An interrupted or failed French build (missing poster or video, full disk:
   captured frames take 0.5 to 1 GB per language) left a broken French package
   in place of the good one, and `build-all` counted it as built because only
   the file's existence was checked. Fixed in commit `52237c0` (atomic write,
   content check, rebuild of a package that fails the check).
5. **The old upload made a new course each time** (`--shortname=ORBIT-NORTH-NEW`)
   and asked for the old one to be deleted and renamed by hand, with no check
   afterwards.

Changes on the Moodle side (`design/moodle/`):

- `manifest.py` opens every package and refuses one that is missing, empty,
  in the wrong language (`h5p.json`) or without its video; `--allow-missing`
  lists it and leaves it out. The bundle compares files by content.
- `build_course.php` is idempotent: it finds activities by idnumber and
  replaces a package whose content hash differs from the manifest's. Tested:
  an emptied FR package and an EN package put in an FR slot were both reported
  by `verify_course.php` and repaired by the next build.
- `verify_course.php` checks every video for an EN and an FR activity with a
  non-empty package in the right language that matches the manifest.

Sequence and commands: `design/moodle/REBUILD_AND_UPLOAD_2027-01.md`.

## Video side (WP3, 11 December 2026)

### What was checked

1. **Every storyboard still builds a French package, with French text, captions and
   questions.** All 83 storyboards (the 55 existing and the 28 new ones) were built in both
   languages from the current pipeline with stand-in media: `h5p.json` language and title, the
   start screen, the caption track (`srcLang`), one interaction per question with the French
   question text and French H5P buttons. The only strings equal in both languages are `Pause` and
   `Minutes`, which are the same words in French. Captions come from the French script, sentence
   by sentence, not from speech recognition. The 28 new videos were also built end to end as
   silent drafts in both languages (`python -m c2ovideo draft --all`, see below).
2. **No storyboard is missing French.** No `{en: …}` text lacks its French version anywhere in
   the 83 storyboards (titles, summaries, narration, questions, options, feedback, typed text);
   no French narration or question is a copy of the English. The loader only insisted on some of
   these fields, and `tr()` falls back to English silently for the others, so the check is now a
   test.
3. **The catalogue lists a language only if that language's build is in the folder being
   published.** That is where the video side could lose French, below.

### How French could disappear on the video side

- **A one-language build replaced the published folder.** `publish.publish` deleted
  `sim/workspace/videos/<slug>` and copied `video/out/<slug>` in its place. A build of one
  language (`LANG_ONLY=en bash video/scripts/render_all.sh …`, which the README offered for
  "redo English only", or `python -m c2ovideo build ID --lang en --publish`) on an `out/` folder
  without a good French build therefore removed the French video, captions, H5P package and
  catalogue entry from the published folder, and `c2o videos push` then replaced the VM's whole
  video folder with it. The same build also erased the French half of the narration review page.
  The English voice was changed in November (`voices.yaml`: English-only model after the A/B of
  10 November), which is the kind of change that prompts an English-only re-render.
- **A failed or interrupted French build left a broken package** (WP2's point 4, fixed in
  `52237c0`).
- Not confirmed: which of these happened on the owner's Mac. `python -m c2ovideo langs` there
  answers it (below).

### Changes in `video/` (commit `fdac87b`)

- `publish` keeps every language the new build lacks but the published copy has, and builds the
  catalogue entry from the merged folder, so the catalogue lists both. `build --publish` says
  which language it kept.
- The review page keeps the other language's sentences and audio on a one-language build.
- `python -m c2ovideo langs [ID …]` lists, per video, the languages built in `out/` (package
  checked) and listed in the published catalogue; exit code 1 when one is missing. Held videos
  are listed apart (`--held` counts them). `render_all.sh` runs it at the end.
- `render_all.sh` skips storyboards marked `hold:` (screens waiting on WP5, WP6 or WP7) unless
  `INCLUDE_HELD=1`.
- `python -m c2ovideo draft ID …` builds a silent H5P package per language from the storyboard
  alone (title cards, captions, chapters, questions), marked DRAFT / BROUILLON, into
  `video/out/_drafts/<slug>/`. Neither `manifest.py` nor `publish` reads that folder.
- `tests/test_languages.py`: French everywhere and reading as French; EN and FR H5P content of the
  right language for every storyboard; complete packages for three storyboards in both languages;
  an English-only publish keeps the French video and the catalogue lists both; a broken package
  does not count as built; an English-only build keeps the French review.

### For the owner and WP2

- Before bundling for Moodle: `cd video && python -m c2ovideo langs`. A video shown
  "fr not built" is rebuilt in both languages (`bash scripts/render_all.sh ID`, without
  `LANG_ONLY`). `manifest.py` in strict mode refuses the same gap.
- The 28 new videos have pipeline ids (`video/new_video_ids.yaml`); WP1's `schedule.yaml` still
  names them `NEW-…`, so `manifest.py` reports them as having no storyboard until the schedule
  uses the pipeline ids or the manifest translates through that file.
