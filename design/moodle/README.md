# ORBIT NORTH open Moodle course

A bilingual (EN/FR) Moodle 5.2 course holding the course videos (H5P), lecture
slides, handouts, the assignment instructions with the program rubrics, the two
open textbooks and a project space shared by all teams. It has **no place to submit
graded work**: it is meant for a site outside the university firewall, so every
assignment page ends with "upload this to Brightspace for grading and feedback".

| Section | Contents |
|---|---|
| General | Welcome, how the videos work, syllabus, announcements |
| Assignments, rubrics and AI use | How to use and declare generative AI (AIG/GIA levels); how the assessments map to the program outcomes; one page per assignment A1–A9: week, who, why, what to produce, the steps, the videos and handouts that help, the CLO rubric rows with the expected levels outlined, the AI declaration and the Brightspace step |
| Weeks 1–12 (12-week term, the default) | Week summary with the lecture and studio and the chapters to read (Book 1 for weeks 1–7 and 12, Book 2 for weeks 8–12); lecture slides (L01–L14); the videos for that week; operations handouts. Introduction weeks 1–2 (the CDF opens in the week 2 studio), design to the PDR in week 7, operations training weeks 8–9, simulations weeks 10–11, review of the whole mission in week 12 |
| or Week 1 · Days 1–2, Week 2 · Days 1–5, Week 3 · Days 1–5 (`C2O_COURSE_LAYOUT=intensive`) | The same items for the three-week summer intensive, day by day |
| Project space | Shared by all teams: how to use it; *Team documents* database (team, kind, made with C2O tool, file, decision or summary, **AI use** — required, status, *ready for the public site*); *Team room* forum; *Showcase drafts* collaborative wiki |
| Textbooks, workbook and references | Book 1 *Concurrent Spacecraft Design* (EN/FR), Book 2 *Spacecraft Mission Operations* (EN/FR; see below), course workbook. The old "course textbook with the operations part" (`SpaceCDF_Textbook.pdf`) is withdrawn (author decision D2, 29 Nov 2026) |

Every name and text is a pair of `<span lang="en|fr" class="multilang">` spans
(longer pages carry two blocks, one shown per language).

## The two textbooks

| Book | English | French |
|---|---|---|
| 1 *Concurrent Spacecraft Design* (final) | `design/docs/pdf/Concurrent_Spacecraft_Design_OER.pdf` | `design/docs/pdf/Concurrent_Spacecraft_Design_OER_FR.pdf` (*Conception concourante d'engins spatiaux*) |
| 2 *Spacecraft Mission Operations* | `design/docs/pdf/Spacecraft_Mission_Operations.pdf` | `design/docs/pdf/Spacecraft_Mission_Operations_FR.pdf` (*Exploitation des missions spatiales*, due January 2027) |

Both books are offered in both languages (author decision D1). Until the French
edition of Book 2 is built, `manifest.py` prints a warning and puts the English PDF
in the French slot with the label « version anglaise ; édition française en
préparation »; it does not fail. The target is both real PDFs: build the French
edition (`cd design/docs/ops_book && python3 build_ops.py --lang fr`) and rebuild
the manifest before the January upload. The week summaries cite Book 1 for the
design weeks and Book 2 for the operations weeks (8–12), and assessments A5–A8
carry a Book 2 reading line (`course/assessments.yaml`, field `reading`).

## Videos, tracking and progressive release

Each video is two tracked H5P activities, English and French (`mod_h5pactivity`,
idnumbers `<VIDEO>-EN` / `<VIDEO>-FR`). Everything is visible from day one, but
each video and the handouts that follow it **open once the previous video is
finished in either language**; a locked item shows what unlocks it.

- *Finished* means the answers were recorded (videos with questions) or the video
  was opened (the walkthroughs V-SCDF-08…24 have no questions and send no score).
- Answers are practice only: the grade items are hidden and the gradebook is off.
  They are kept to unlock the next item and for the anonymous statistics below.
- Completion tracking is on for the course; nothing is required for a grade.

## Instructor statistics (report_c2ostats)

`plugins/report_c2ostats` is a small course report: *Course → Reports → Course
video statistics* (teachers and managers only). Per video and language: students
who opened it, finished it, the mean first-attempt score; finished in either
language; then every question ordered hardest first (share right first time,
first attempts only). **Counts only, no names; any group under 5 shows as "<5"
and no rate is computed from it.** Both tables download as CSV.

Install: copy the folder to `<moodle>/public/report/c2ostats` (Moodle 5.x; to
`<moodle>/report/c2ostats` on 4.5), then `php admin/cli/upgrade.php`. It stores
nothing of its own.

## Team documents to the public site

Entries in *Team documents* marked *Ready for the public site* are the candidates
for the WordPress community site: export them from the database activity
(*Export entries*, CSV with the files) and publish after checking the AI-use field
and the team's consent.

## Restore on the site

Before restoring, as a site admin:

1. **Filters**: enable *Multi-Language Content* and set it to apply to
   *content and headings* (Site administration → Plugins → Filters). Enable *Display
   H5P* too.
2. **Language**: install the French language pack and turn on the language menu.
3. Restore as an admin so the H5P libraries in the packages can deploy.

4. Install `report_c2ostats` (below) if you want the statistics.

Then, from the Moodle directory (5.2 keeps CLI scripts under `admin/cli`, the web
root under `public/`):

```bash
php admin/cli/restore_backup.php --file=/path/to/orbit_north.mbz --categoryid=<id>
```

The web restore works too if the upload limit allows an ~880 MB file.

## Rebuilding

```bash
# 0. the course layout: 12-week term by default; export C2O_COURSE_LAYOUT=intensive for the
#    three-week version. Slides, banners and manifest all read it, so render all three alike.
# 1. slides: design/moodle/decks/src/L01..L14.yaml -> decks/out/*.{en,fr}.pdf
cd design/moodle/decks && npm install && python3 render.py            # --layout term|intensive, --out DIR
# 2. the operations workbook feeds the simulator logbook worksheets: after editing
#    design/docs/course/orbit_north_week3_workbook.md (+ fr/), regenerate them
cd sim && python3 tools/gen_worksheets.py && python3 tools/gen_worksheets.py --check   # "worksheets current"
# 3. fresh PDFs of the workbook and handouts (writes design/docs/pdf/{en,fr}); the old
#    course textbook ("textbook") is no longer on Moodle and need not be rebuilt
cd design/docs && python3 build_course_books.py --lang en --only workbook week3 instructor \
  && python3 build_course_books.py --lang fr --only workbook week3 instructor
# 4. the 12-week syllabus (writes design/docs/pdf/ORBIT_NORTH_Syllabus_12wk_{EN,FR}.pdf)
cd design/docs && python3 orbit_north/build_syllabus_12week.py
# 5. Book 2, both editions (several minutes each); Book 1 final PDFs are already built
cd design/docs/ops_book && python3 build_ops.py && python3 build_ops.py --lang fr
# 6. manifest (needs the built videos in video/out/<id>/<id>.{en,fr}.h5p; a dry run without them:
#    C2O_MANIFEST_DRY=1 python3 manifest.py)
cd design/moodle/course && python3 manifest.py
# 7. build the course on a Moodle and back it up without users
MOODLE_CONFIG=/path/to/moodle/config.php php build_course.php --category=1 --out=orbit_north.mbz
```

### Updating the course on the live site

Step 3 can gather everything the server needs into one folder instead
(`manifest.json`, `build_course.php`, `files/`):

```bash
cd design/moodle/course && python3 manifest.py --bundle ~/orbit_north_bundle
rsync -av --delete ~/orbit_north_bundle/ <server>:orbit_north_bundle/
# on the server
MOODLE_CONFIG=/path/to/moodle/config.php php ~/orbit_north_bundle/build_course.php \
    --category=<id> --shortname=ORBIT-NORTH-NEW --nobackup
```

That builds the new version as a second course next to the old one (`--shortname`
avoids the clash with the existing `ORBIT-NORTH`; `--nobackup` skips the .mbz).
Check it, then hide or delete the old course and give the new one its shortname
back. Deleting the old course deletes its forum posts and wiki pages: copy anything
students wrote first.

The video packages must carry the H5P editor libraries (`python -m c2ovideo repack`)
or Moodle refuses them.

## Section banners (Edwiser card format)

`banners/make_banners.py` draws 15 text-free 1200×675 banners (course, the twelve
week sections, team workspace, references) in the deck palette, so one image serves
both languages. The week sections are numbered 1–12 in the term layout (default)
and 1.1–3.5 with `--layout intensive` (or `C2O_COURSE_LAYOUT=intensive`). Set them
per section in the card format's section settings after restore.

## Slides in two layouts

Each deck's `slot` is the intensive's label ("Week 3 · Day 1") and `slot_term` the
term's ("Week 8 · Operations training 1", from the 12-week syllabus). Text that
depends on the layout is written `{term: {en, fr}, intensive: {en, fr}}`, and a slide
marked `layout: term` (or `intensive`) appears in that layout only (L01's course-arc
table has one of each). `render.py --layout` picks the variant; the default is
`$C2O_COURSE_LAYOUT`, else `term`.
