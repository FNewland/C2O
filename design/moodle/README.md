# ORBIT NORTH open Moodle course

A bilingual (EN/FR) Moodle 5.2 course holding the course videos (H5P), lecture
slides, handouts, the assignment instructions with the program rubrics, the two
open textbooks and a project space shared by all teams. It has **no place to submit
graded work**: it is meant for a site outside the university firewall, so every
assignment page ends with "upload this to Brightspace for grading and feedback".

For winter 2027 the course is built from WP1's schedule
(`design/docs/orbit_north/winter2027/schedule.yaml`): see
`REBUILD_AND_UPLOAD_2027-01.md` for the build, upload, notices, verification and
rollback, and for why the French videos went missing in November.

| Section | Contents |
|---|---|
| General | Welcome, course calendar (generated from the schedule), how the videos work, Announcements (the after-class notices) |
| Assignments, rubrics and AI use | How to declare AI use; assessments and weights; one page per assignment (readiness form, MCR, decision logs, PDR, week 6 reflection, first-pass log, observation logs, simulation, observer critique, mission review, portfolio GNG 3100 and SYS 5186): why, what to produce, steps, templates and videos, the program rubric rows, and a closing table with the Brightspace folder, file name and deadline (`course/assessments.yaml`) |
| Weeks 1–12 | Class date and theme, videos to watch before class, homework with deadlines; the week's handouts and templates (WP1) and its videos. Each section opens at 20:45 on the previous class day (week 1 on 4 January); reading week and Easter have none |
| Project space | Shared by all teams: how to use it; *Team documents* database (team, kind, made with C2O tool, file, decision or summary, **AI use**, status, *ready for the public site*); *Team room* forum; *Project wiki* |
| Textbooks, workbook and references | Book 1 *Concurrent Spacecraft Design* (EN/FR), Book 2 *Spacecraft Mission Operations* (EN/FR), course workbook |

`C2O_COURSE_LAYOUT=intensive` still builds the three-week summer course from the
older day-by-day plan in `manifest.py`.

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
carry a Book 2 reading line (`course/assessments_intensive_2026.yaml`, field `reading`; the three-week layout only).

## Videos and tracking

Each video is two tracked H5P activities, English and French (`mod_h5pactivity`,
idnumbers `<VIDEO>-EN` / `<VIDEO>-FR`), placed in the week the schedule lists it
and opening with that week's section.

- The activities have no grade item. Attempts and answers are recorded for the
  anonymous statistics below; a video counts as complete once opened.
- `manifest.py` refuses a package that is missing, empty, in the wrong language
  or without its video (`--allow-missing` lists it and leaves it out), and
  `verify_course.php` checks the same on the server.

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

## Building and updating the course on the site

`REBUILD_AND_UPLOAD_2027-01.md` has the full sequence. In short: on the Mac,
`python3 -m pytest -q tests` and `python3 course/manifest.py --bundle ~/orbit_north_bundle`;
rsync the bundle to the server; there, as `www-data` with `php8.3`,
`build_course.php` (idempotent; `--dry-run`, `--backup`), `notices.php --sync`
and `verify_course.php`. Site prerequisites (restrict access, completion, timed
forum posts, multilang filter on content and headings, French language pack)
are listed there and checked by the verify script.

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
