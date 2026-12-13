# ORBIT NORTH, winter 2027: course design pack (work package 1)

The course design for SYS 5186 / GNG 3100, winter 2027, on the calendar and rules of `docs/plan_2027-01/ARCHITECTURE.md`, from the owner's brief in `docs/plan_2027-01/BRIEF_2026-12-11.md`.

## What is here

| File or folder | What it is | Made by |
|---|---|---|
| `schedule.yaml` | The machine-readable spine: per week the class time, theme, outcomes, release times, videos (with the required set and its minutes, and the optional ones), required reading and optional resources, materials, homework with Brightspace folder and deadline, notice time, and the slots the platform must have running. Also the assessments with weights, rubric rows and what differs for graduate students, the video lengths, what the owner decided, and the list of new videos. | `tools/build_schedule.py` from `tools/course_data.py` |
| `videos_needed.md` | The 28 new videos: purpose, audience, length, key points. | same |
| `RELEASE_CALENDAR.md`, `BRIGHTSPACE_FOLDERS.md`, `course_order_winter2027.yaml` | What opens when; the folders to create; each video in the week it prepares. | same |
| `sessions/week01.md` … `week12.md` | Minute-by-minute plans, 17:30 to 20:30, with the hands-on share, the decisions students make, what "done" looks like and what to cut. | `tools/build_sessions.py` from `tools/sessions_data.py` |
| `notices/weekNN.en.md`, `.fr.md` | The 24 notices sent at 20:45 after each class. | `tools/build_notices.py` |
| `templates/` | Sources of every handout, brief, template and rubric, in English and French, with placeholders for dates, folders, weights and rubric rows. Also the built readiness form (fillable PDF) and the MCR slide template (.pptx). | hand-written; `tools/build_readiness_form.py`, `tools/build_mcr_template.py` |
| `syllabus_winter2027.en.md`, `.fr.md` | The syllabus. Its tables (calendar, weights, required watching, what differs for graduate students) are placeholders filled at build time; its "Did you know?" block quotes become tinted boxes in the PDF. | hand-written; built by `tools/build_templates.py` |
| `build/en`, `build/fr` | Built files: resolved Markdown, .docx and tagged PDF of every template and of the syllabus; the readiness form; the MCR template. | `tools/build_templates.py` |
| `OUTCOMES_MAP_winter2027.en.md`, `.fr.md`, `ASSESSMENT_WEIGHTS.md` | Outcomes and assessments tied to the MSE programme outcomes; the proposed weights beside November's with each change explained. | `tools/build_outcomes.py` |
| `INSTRUCTOR_RUNBOOK.md`, `OPEN_QUESTIONS.md` | What the instructor does and decides. | hand-written |

## Rebuilding

From the repository root, in this order (each script reads `schedule.yaml`):

```bash
W=design/docs/orbit_north/winter2027/tools
python3 $W/build_schedule.py         # schedule.yaml, videos_needed.md, RELEASE_CALENDAR.md, BRIGHTSPACE_FOLDERS.md, course_order_winter2027.yaml
python3 $W/build_sessions.py         # sessions/
python3 $W/build_notices.py          # notices/
python3 $W/fr_typography.py          # French spacing in the hand-written sources
python3 $W/build_readiness_form.py   # templates/readiness_form.{en,fr}.pdf, with field checks
python3 $W/build_mcr_template.py     # templates/mcr_template.{en,fr}.pptx
python3 $W/build_templates.py        # build/{en,fr}: md, docx, pdf (about 30 s)
python3 $W/build_outcomes.py         # outcomes map and weights
python3 $W/check_pack.py             # dates, files, house rules
```

Needs Python 3.11 or later with `pyyaml`, `weasyprint` (tested with version 70, which writes tagged PDF/UA-1 and AcroForm fields), `pypdf`, `python-pptx`, and `pandoc` on the path.

To change a date, a deadline, a weight, a folder name or a video placement, edit `tools/build_schedule.py` and rebuild everything. To change which videos are required, the optional resources, the rubric rows of an assessment or what differs for graduate students, edit `tools/course_data.py`. To change what happens in a session or how it scales with the class size, edit `tools/sessions_data.py`. To change a notice, edit the text in `tools/build_notices.py` (the line "before next class" is made from the next week's required set). Templates are edited directly in `templates/`, in both languages.

After a rebuild, copy the student PDFs for c2o.live and refresh their sizes: `python3 design/docs/sync_course_pack_pdfs.py`, then `(cd sim && python3 -m smo_common.downloads sizes)`.

The owner's rulings of 11 December 2026 are applied through these generators; `OPEN_QUESTIONS.md` lists them and what is still open. Which contingency runs in weeks 10 and 11 is not in this repository, and `tools/check_pack.py` fails if anything in the pack points at it.

## What the other packages need from this one

**WP2, Moodle.**

- One section per week from `schedule.yaml`: `release.opens_at` is the section's opening time; each entry of `materials` has its own `release_at` and, for built files, a `built` path with `{lang}`.
- The videos of a section are `videos.before_class` plus `videos.in_class` (also given as `course_order_winter2027.yaml`). Of these, `videos.required` (and one video of `videos.required_one_of`) with `required_reading` are shown first as required; `videos.optional` and `optional_resources` follow under "Optional resources". `assigned_as_homework` repeats the next week's list.
- Notices: `notices/weekNN.<lang>.md` with YAML front matter (`week`, `lang`, `send_at`, `subject`) and a Markdown body in three numbered parts. The line between `<!-- instructor-edit:start -->` and `<!-- instructor-edit:end -->` is the one the instructor may change before 20:45; please make it editable without touching the rest.
- Assignment pages are instructions only. Each homework entry gives the Brightspace folder, the file name and the deadline; the briefs in `build/<lang>/` carry the full text. `design/moodle/course/assessments.yaml` describes the November assessments (two quizzes, a team MCR, the PDR in week 7) and needs rewriting from the `assessments` block and the briefs here.
- The earlier rule that a video opens when the previous one is finished would hide a week's later videos from someone who skipped one; with dated release, gating by date alone is simpler. Your call.
- The readiness form is a download (`templates/readiness_form.<lang>.pdf`) with a pointer to Brightspace; it must not become a Moodle activity.

**WP3, videos.**

- `videos_needed.md` and the `new_videos` block of `schedule.yaml` (28 videos; data in `tools/new_videos.py`).
- `course_order_winter2027.yaml` is a ready replacement for `video/course_order.yaml`: every one of the 55 storyboards and every new video appears once, in the week whose class it prepares. Each storyboard's `week:` field changes accordingly.
- The dates by which each new video must exist are in `RELEASE_CALENDAR.md`. The first two (`V-CRS-02`, our MCR; `V-SCDF-25`, exporting the decision log) are needed on 11 January at 20:45; `V-CRS-01` (getting set up) on 4 January (priority 2).

**WP4, registry and timetable.**

- `platform.slots` per week: `kind`, `start`, `end`, `team`, `running`, and for `sim` slots `sim.config` (`eosat1`), `sim.breakpoint` and the failure scenarios. Slots marked `proposed: true` wait for the owner (Q6).
- Class id `orbit-north-2027w`; teams `garnet` and `grey`; design roles and operations positions listed at the top of `schedule.yaml` with the identifiers of `design/configs/seats.yaml` and `sim/configs/eosat1/mcs/positions.yaml`.
- The class list needs given name, family name, preferred language and level.
- Role changes happen inside a class: on 18 January everyone is Customer until about 19:20, then the design roles; on 1 March teams and positions are entered beforehand and shown at 18:35. The admin page needs an "apply now" for an assignment prepared in advance.
- Weeks 7 to 11 use the course breakpoints (`crs-…`) and several of them in one slot; the instructor reloads by hand. Each simulator class is followed by two practice slots on the same evening; `sim.start_saved` names the class slot whose end state a practice slot may start from (not imported yet). Weeks 10 and 11 carry no scenario and no failure list.
- Daylight time starts on 14 March; the times in `schedule.yaml` carry their offset.

**WP5, operations.**

- Several operators per position and observers from the other team, as in the architecture. In week 9 a mixed crew flies one card (three positions from Grey, four from Garnet), so the instructor must be able to seat operators from either team in a class slot.
- Observer comments: each with a time, the card and step if known, free text, and one of five tags (P procedure, C communication, D decision, T teamwork, A anomaly). An export of the observer's own comments as a print-ready page is the observation log students submit (`templates/observation_log.*.md` shows the columns).
- Operators export their operations logbook and the console log of the session for the decision log.
- A way to pause the simulator for the break in weeks 10 and 11, and to reload a breakpoint during a slot.

**WP6, SpaceCDF model.**

- The create-mission page offers three choices in week 1 (spacecraft type, orbit type, launch option), each with supporting material, all three revisable later.
- Any number of people per role; everyone as Customer at once (25 or more) in week 2; roles switched during a class.
- Needs: a measure per need and a must-have flag (the session limits each stakeholder group to three).
- Proposals: a role can propose a value to the owning role, and the owner can accept, reject or counter-propose, each with a reason.
- Issues raised at the level being worked on (subsystem in weeks 3 and 4 and at the PDR, mission in week 5).
- Decision-log export per person: a date range ("this week"), the person's name, role and mission in the header, every decision record with its fields, as a print-ready page. Today's export covers the whole logbook, and the store deletes a logbook 48 hours after the last entry; the course needs logs kept to the end of term (or at least until the Thursday deadline), because the portfolio reviews all of them.
- A read-only snapshot of the class mission at the PDR (22 February, 17:30), and the review-package export.

**WP7, SpaceCDF guided use.**

- The ordered task lists should match the session plans: week 2 (needs as Customer; mission and segment blocks, modes, requirements; the orbit trade on a chosen subset of options A to H; the ground-station trade), week 3 (requirements on the subsystem, first sizing with a second option, numbers into the budget), week 4 (every element sized, decided or marked open with an owner and a date: a per-element state would replace the paper checklist), week 5 (a cross-subsystem view of overruns, open proposals and issues; the PDR gate checklist).
- Analyses state their purpose, inputs and outputs, hold a second option, and show nothing before inputs are entered: the week 3 plan depends on this to make sizing a decision.
- Week 6 reflections (Part B) will bring tool feedback from every student; the instructor passes it on.
