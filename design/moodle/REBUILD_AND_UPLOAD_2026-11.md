# ORBIT NORTH: rebuild-and-upload list after the Book 1 final / Book 2 draft / simulator PUS-C baseline (Nov 2026)

Review by agent CR, 29 Nov 2026, at HEAD `54467ce`. Nothing in the course content was edited or committed. Test builds ran in a scratch export (`git archive 54467ce` into `/tmp/cr_build/wt`).

Scope: `design/moodle/` (README, manifest, assessments, decks, banners, plugin), `design/docs/course/` (EN+FR), `design/docs/orbit_north/` (syllabi and the week 3 handouts that Moodle serves), `video/` (course order, storyboards, explainers), and the course-facing parts of `sim/docs` and `sim/configs/eosat1/{procedures,manual}`.

Severity: **M** = must fix before the Winter 2027 term (a student reads or answers something wrong, or a handout contradicts the cards they fly). **S** = should fix (out of date or inconsistent, but not wrong in a way that misleads at the console). **N** = nice to have.

---

## (a) Summary

### Decisions needed first

| # | Decision | Recommendation |
|---|---|---|
| D1 | Book 2 is English only. Moodle needs both languages for every item, and `doc_list_item()` asserts that both PDFs exist. | Put the EN PDF in both language slots. Label the FR slot « *Spacecraft Mission Operations* (version anglaise ; édition française en préparation) ». |
| D2 | The "course textbook with the operations part" (`SpaceCDF_Textbook.pdf` = facilitator book + `orbit_north_week3.md` + back cover) still has old voltages, link margins 7 dB too high, 46/32 counts, "70 procedures", CTG-022/026 as live cards, nine positions and the bad 660.0-G-3 citation (see C-1). | **Take it off the student Moodle for Winter 2027 and point students to Book 2.** Fix it later if you keep it as a legacy text. The alternative, fixing it now (EN+FR, about 1.5 days), is listed as row 14. |

### Items

| # | Item | What is wrong | Action | Sev | Effort |
|---|---|---|---|---|---|
| 1 | `design/moodle/course/manifest.py`: readings | Week 9 / Day 2 cites Book 1 "chapters 18 and 19"; Weeks 10–11 / Days 3–4 cite Book 1 "chapter 19". Ch 19 is now the design-phase rehearsal, and the cards and phases have moved to Book 2. Nothing cites Book 2. | Edit the `oer(...)` readings and add a Book 2 helper (mapping in §(c) A-1). Rebuild the manifest and bundle. | M | 1 h |
| 2 | `manifest.py`: "Textbook, workbook and references" section | Book 2 is not offered. The third entry is still the old course textbook. | Add a Book 2 entry (`design/docs/pdf/Spacecraft_Mission_Operations.pdf`, EN in both slots per D1). Remove or relabel the `TEXTBOOK` entry per D2. Optionally add the Book 2 App A card catalogue as a sim-day handout (14 pp, see §(d)). | M | 1 h |
| 3 | Deck **L12** | Commissioning pass 4 is listed as "COM-011, 012" (calibration, then first light). By ruling 12, COM-012 flies first. The heading says "eleven cards" but the table lists 12, and COM-013 is missing. The leads disagree with the cards: LEOP-002 SPACON → EPS/TCS; LEOP-003 "FDS · FD" → FDYN; LEOP-006 SPACON → FD; LEOP-007 lead → EPS/TCS. | Edit `decks/src/L12.yaml` (l. 19–24, 46, 52), then `python3 render.py L12`. | M | 30 min |
| 4 | Deck **L13** | CTG-019 step: "received signal above −126 dBm" (l. 56). The card and the procedures now say **> −133 dBm**. "The operator restores shed loads; they do not come back by themselves" contradicts Book 2 §17.3 and CTG-001 (lines shed on bus voltage come back on board above 28.9 V). Leads: NOM-001 FD → TT&C; NOM-004 "FDS · AOCS" → FDYN; NOM-007 AOCS → FDYN. "66.9 m/s is the whole budget" disagrees with Book 2 Ch 2 ("about 71 m/s ideal"). | Edit `L13.yaml` (l. 18–22, 56, restore bullet), then `python3 render.py L13`. | M | 30 min |
| 5 | Deck **L11** | "Nine seats" / "Nine people, seven consoles" with nine role rows; "Flight Dynamics console"; voice examples "AOCS, FD — …". Book 2 Ch 4 is canonical: seven consoles, eleven roles mapped onto them, call-signs FD, EPS/TCS, FDYN, TT&C, PAY, SYS, PROP, and "Flight" on the loop (Ch 5 Table 5.2). | Rewrite the two position slides from Book 2 Tables 4.2/4.2a and the voice slide from Ch 5 Table 5.2, then `render.py L11`. | M | 1 h |
| 6 | Handout **Procedure quick-reference** (`orbit_north/week3/student_procedure_quickref.md` + `fr/`) | COM-012 "After COM-011 GO" (l. 77): order inverted. CTG-007 trigger "speed > 6500 rpm" (l. 104): now ±5500 rpm. Every "textbook Part 2, §14.x" pointer goes to the old textbook. Positions are console names, not card call-signs. Front matter says "Summer 2026 / Week 3". | Edit EN+FR, or regenerate from `ops_book/cards/*.yaml` as INVENTORY_AND_PLAN §6 suggests. Then `build_course_books.py --only week3` (EN, FR). | M | 1.5 h (edit) / 0.5 d (generator) |
| 7 | Handout **Student tool reference** (`week3/student_tool_reference.md` + `fr/`) | "46 S12 monitors … 32 S19 rules" (l. 165–166). Config: **41 / 30** (29 enabled). Nine "textbook Part 2 §7.x" pointers. | Edit EN+FR (pointers → Book 2 App C, Ch 6–8), then rebuild week3. | M | 45 min |
| 8 | Handouts **Training day 1 / 2** (`week3/training_day1.md`, `training_day2.md` + `fr/`) | Every reading is "textbook Part 2 §5.x/§8.x/§9.x". If D2 removes that book, the pointers break. | Re-point to Book 2: Ch 2 §2.1 (EOSAT-1), Ch 8 (pass plan), Ch 3 §3.4 (PUS), Ch 5 §5.3–5.5 (callouts, GO/NO-GO), Ch 16 §16.3 (operator calculations), App C. Rebuild week3. | M if D2, else S | 1 h |
| 9 | **Ops workbook** (`course/orbit_north_week3_workbook.md` + `fr/`), which is the source of the in-tool logbook worksheets | Old-curve voltages on 16 lines (bus > 30.9 V, 29.6–34.6 V, restore at 32.1 V, [30.2, 34.0] V). RSSI > −126 dBm on 11 lines (now −133). CTG-007 6500 rpm (l. 1532). A 2a link-margin row (l. 923). All of these are inside `SpaceCDF_Workbook.pdf` on Moodle **and** in the simulator logbook (`configs/eosat1/worksheets/ops_week3.yaml`, generated from this file). | Edit EN+FR, then `cd sim && python3 tools/gen_worksheets.py && python3 tools/gen_worksheets.py --check`. Rebuild the workbook PDFs. | M | 2.5 h |
| 10 | **Syllabus, 12 weeks** (`orbit_north/syllabus_12week_{en,fr}.md`) | Course materials name only *Concurrent Spacecraft Design* (l. 117–120). Book 2 is missing. Still "Draft 1 — 2026-11-08". | Add Book 2 (draft, EN; FR in preparation), and optionally readings per week. Then `python3 orbit_north/build_syllabus_12week.py`. | M | 30 min |
| 11 | Video **V-SCDF-02** (SpaceCDF budgets) | The H5P question marks "15 % at PDR, 10 % at CDR" as correct; Book 1 Table 8.4 and `margin_policy.yaml` now say **10 % at PDR, 5 % at CDR**. The narration and the explanation cite "Table 8.3" (now the interface-requirements table). The screen shows the new policy. | Edit the storyboard (l. 20–21, 40, 47, 61–63), then re-render (SpaceCDF stack) and re-voice. | M | 30 min + render |
| 12 | Video **V-DES-02** + explainer `seprocess.html` | Narration (l. 112–113, FR 118–120) and explainer (l. 53, 72; data `P` l. 110) give 20/15/10/5 %. It should be **20 (0/A) / 10 (B) / 5 (C) / 0 (D)**. The explainer label says "Table 8.3". | Edit both, then re-render and re-voice. | M | 45 min + render |
| 13 | Video **V-DES-06** + explainer `budgets.html` | Question (l. 92–95): "Phase B … 20 % to 15 %"; the answer should use 10 % (4.42 × 1.10 = 4.86 kg, 1.14 kg left, about 19 %). Narration (l. 108–118): "Phase C about sixteen percent, Phase D about five". Book 1 now says about 10 % in C (1.05 × 1.05) and 0 above measured mass in D. Table labels: margin 8.3 → **8.4**, power budget 8.4 → **8.5** (storyboard l. 3–4, 20, 101; `budgets.html` l. 65, 70, 96, 101). | Edit both, then re-render and re-voice. | M | 45 min + render |
| 14 | Video **V-OPS-04** | Narration (l. 146–148, FR 154–156): "bus voltage between twenty-nine point six and thirty-four point six volts". The LEOP-002 card is now **≥ 28.8 V cross-check** (red line < 27.7 / > 34.6 V). | Edit the narration, then re-render and re-voice (sim stack). | M | 15 min + render |
| 15 | Video **V-OPS-08** | Narration already changed to "S9 subtype one twenty-eight" (CHANGES §4). The published video still says the old subtype. | Re-render and re-voice; nothing to edit. | M | render |
| 16 | Other ops videos: V-OPS-01, 02, 03, 05, 06, 07, 09, 10, 11, 12, 13, V-CON-04 | Narration is correct, but the screens show the changed procedures and labels: NOM-001 transponder step removed; LEOP-001 300 s hold; LEOP-007 checklist; CTG-001 / CTG-019 revisions; COM-004 wheel band; COM-012 entry condition; TM(12,12) transitions; "AOCS / FDYN" loop label. `fdir.html` has been updated (V-CON-04). | Fix the simulator residuals in row 22 first, then re-capture: `python -m c2ovideo build-all <ids> --publish`. | S | overnight render |
| 17 | Video **V-DES-07** (`power.html`) | On-screen label "20 % (Table 8.3)" (l. 54, 84) should be Table 8.4. | Edit, then re-render. | S | 10 min + render |
| 18 | Deck **L06** | "total margin ≈ 44 % (A) → 13 % (C/D)" (l. 79). Book 1 §8.4.2: about 10 % in Phase C, 0 above measured mass in D. | Edit, then `render.py L06`. | S | 10 min |
| 19 | All decks (L01–L14) and banners in the term layout | Title-slide "slot" text is the intensive's ("Week 3 · Day 1" on L10, which runs in week 8). L01 shows "Three weeks, one mission arc". L09/L14 say "next week" / "your Week 2 design". The 15 banners are numbered 1.1–3.5. `render.py` and `make_banners.py` have no term switch. | Add a `slot_term:` per deck and a `C2O_COURSE_LAYOUT` switch in `render.py`; add a term version of L01's course-arc slide; give the banners week numbers 1–12. | S (L01 arc: M) | 2 h |
| 20 | Decks L10–L13 and `assessments.yaml` A5–A8 | No Book 2 citations. Plan §6 maps them: L10 → Ch 1–3, 6; L11 → Ch 4, 5, 17; L12 → Ch 12, 14, 15; L13 → Ch 16–18; A6 → Ch 8, 11, 17; A7 → Ch 13; A8 → Ch 1 §1.6. | Add a "Read" line on each close slide and a reading line per assessment. | S | 1 h |
| 21 | Facilitator book, link section (`course/facilitator_book_expanded.md` l. 6776–6818 + `fr/` l. 6826) | Quotes the EOSAT-1 S-band at 13.0 dBW EIRP, worst case 33.0 dB, LOW 45 dB, with an "honest caveat" that the EIRP is about 7 dB optimistic. That correction has now been made (6 dBW; worst case 26.0 dB). Also "nine" positions in the index (l. 11210, 11383) and in `back_cover.md` l. 21. | Only matters if the course textbook stays (D2). Rewrite the paragraph to the corrected values. | S | 30 min |
| 22 | **Simulator residuals** that students see in the MCS or in videos (outside course scope; for the lead) | NOM-001 `procedures/nominal/startup.md:78` GO criterion **RSSI > −126 dBm** (EN + FR l. 78) would call NO-GO on healthy low passes; `no_telemetry_at_pass.md` l. 7 and 194 still say −126. LEOP-007 `sequential_power_on.md:31` "29.6–34.6 V" (EN+FR). `thermal_runaway.md:160` "> 32.1". `adcs_commissioning.md:65` "[30.2, 34.0] V". `docs/OPERATIONS_GUIDE.md` l. 311, 1517, 1520 "30.9 V" (EN+FR). `manual/09_command_reference.md` l. 907, 1213 "46/32". `10_desk_procedures.md` l. 218, 279 cite CTG-026. `first_acquisition.md:44` "~56 dB at 5 deg" (7 dB high). | Fix in `sim/` before re-capturing the ops videos (row 16), and re-run the procedure gates. | M (NOM-001 RSSI) / S | 1 h |
| 23 | Instructor material (`course/instructor_book.md` + `fr/`; `orbit_north/week3/sim_leop_instructor.md` + `fr/`) | Reading "OER ch. 19, §§19.1–19.6" (l. 233). Book 1 Ch 19 is now design-phase; cite **Book 2 Ch 13 §13.4** and Ch 17. CTG-026 as the recovery card (l. 146, 627; LEOP pack l. 121): now merged into **CTG-007**. Bus band "29.6 – 34.6 V" (l. 311). Not on the student Moodle. | Edit, then rebuild the instructor PDFs (`--only instructor`, `--only week3`). Not uploaded to students. | S | 45 min |
| 24 | Course textbook `orbit_north_week3.md` + `fr/` (only if D2 = keep) | Old voltages 32 lines EN / 32 FR; EOSAT-1 link margins and EIRP 14 lines (13.0 dBW; 55–59, 45–48, 46.5, 33.7 dB); "46 S12 / 32 S19" 7 lines; "70 procedures" (l. 6942); CTG-022/026 printed as live cards (l. 8672–8696, 8817–8843 and cross-refs); "nine positions" (9 lines); **CCSDS 660.0-G-3 "PUS green book"** (l. 60, 460, 2130, 2560, 2884, 9650; FR l. 60, 459, 2128, 2558, 2882, 9854); CTG-007 6500 rpm (l. 8235); "Flight Dynamics" console label (l. 136, 811, 2254). | Fix EN+FR, then rebuild the textbook PDFs. Or withdraw (D2). | M if kept | 1.5 d |
| 25 | `design/moodle/README.md` | Section table still lists the "course textbook with the operations part" (l. 16); the rebuild steps do not mention Book 2, the syllabus builder or the worksheet regeneration. | Update after the decisions. | N | 20 min |
| 26 | Video V-OPS-09 / V-OPS-01 wording "Flight Dynamics" | Used for the flight dynamics specialist role, which Book 2 allows in prose. | Optional: match Book 2 Ch 4 wording. | N | — |
| 27 | Leftovers | `course/*.pre-reorient` (two files); `3_WEEK_SYLLABUS*`, `COURSE_PLAN*` and `course_plan_expanded` still say "Summer 2026" (not on Moodle); intensive syllabus `ORBIT_NORTH_Syllabus_{EN,FR}.pdf` has no builder in the repo; textbook build reports 20 missing figure files (pre-existing, see §(d)). | Archive or clean. | N | — |

**Checked and found current:** Book 1 readings for terms weeks 1–8 (Ch 1–18, §2.1–2.4 / 2.5+); every `§` reference in storyboards, explainers and decks exists in Book 1; Book 1 final PDFs EN+FR (the FR has Table 8.4 and the new Ch 19); `video/course_order.yaml` (validates; weeks match the term); deck L10 (PUS table uses only unchanged S1/S3/S5/S8; stations and the 100 Wh battery match Book 2 Ch 2); explainers `fdir.html`, `packets.html`, `tc-life.html`; card IDs in decks, videos and handouts are all three-digit (no two-digit IDs anywhere in course content); retired cards appear only in the old textbook, the instructor material and the simulator manuals listed above; the sim worksheets are in sync with the workbook as committed (`gen_worksheets.py --check`: current). EOSat-3U appears only in design-phase videos and explainers (V-DES-07, 08, 10, 13, 14), where Book 1 uses it: correct.

---

## (b) Rebuild-and-upload sequence

Run steps 1–6 on the Mac (the video stack and voice live there). The paths are relative to the repo root.

**0. Decide D1 and D2.**

**1. Simulator residuals (row 22),** so that every capture and the in-tool worksheets are right:
```bash
# edit sim/configs/eosat1/procedures/{nominal/startup.md, contingency/no_telemetry_at_pass.md,
#   leop/sequential_power_on.md, emergency/thermal_runaway.md, commissioning/adcs_commissioning.md}
#   + i18n/fr twins; sim/docs/OPERATIONS_GUIDE.md (+fr); manual/09_command_reference.md; manual/10_desk_procedures.md
cd sim && PYTHONPATH=$(ls -d packages/*/src | tr '\n' ':') python3 -m pytest -q tests/test_content
```

**2. Course text edits** (rows 1–10, 18, 20, 23, plus 21 and 24 if D2 = keep). Then regenerate the logbook worksheets from the edited workbook:
```bash
cd sim && python3 tools/gen_worksheets.py && python3 tools/gen_worksheets.py --check   # "worksheets current"
```

**3. Slides** (tested: 14 decks × 2 languages in about 15 s):
```bash
cd design/moodle/decks && npm install && python3 render.py          # -> decks/out/L01..L14.{en,fr}.pdf
```

**4. PDFs** (tested: about 1.5 min per language for textbook + workbook + instructor; week3 handouts 5 s):
```bash
cd design/docs
python3 build_course_books.py --lang en --only textbook workbook week3 instructor
python3 build_course_books.py --lang fr --only textbook workbook week3 instructor
python3 orbit_north/build_syllabus_12week.py                         # -> pdf/ORBIT_NORTH_Syllabus_12wk_{EN,FR}.pdf
# Book 2: rebuild only if cards/chapters changed after 54467ce (full build several minutes)
cd ops_book && python3 build_ops.py                                  # -> ../pdf/Spacecraft_Mission_Operations.pdf
python3 build_ops.py --only 20 --out ../pdf/en/Spacecraft_Mission_Operations_AppA_cards.pdf   # optional 14-page card catalogue handout
```
Skip `textbook` if D2 withdraws the old course textbook. The workbook still needs rebuilding, because it carries the ops workbook (row 9).

**5. Videos** (on the Mac, in the video venv):
```bash
cd video && source .venv/bin/activate
python -m c2ovideo validate                                          # must stay all "ok"
python -m c2ovideo build-all --dry-run                               # will list almost everything (sim/configs and design/configs changed)
python -m c2ovideo stack up sim
python -m c2ovideo build-all V-OPS-04 V-OPS-08 --publish             # must: narration changed
python -m c2ovideo build-all V-OPS-01 V-OPS-02 V-OPS-03 V-OPS-05 V-OPS-06 V-OPS-07 V-OPS-09 \
    V-OPS-10 V-OPS-11 V-OPS-12 V-OPS-13 --publish                    # should: screens changed
python -m c2ovideo stack down sim
python -m c2ovideo stack up viz
python -m c2ovideo build-all V-DES-02 V-DES-06 V-DES-07 V-CON-04 --publish
python -m c2ovideo stack down viz
python -m c2ovideo stack up spacecdf && python -m c2ovideo build-all V-SCDF-02 --publish && python -m c2ovideo stack down spacecdf
for v in V-OPS-04 V-OPS-08 V-DES-02 V-DES-06 V-SCDF-02; do python -m c2ovideo check $v --lang fr; done   # French ASR check
python -m c2ovideo repack                                            # H5P editor libraries, or Moodle refuses the packages
python -m c2ovideo catalog
deploy/gcp/c2o videos push                                           # c2o.live video page
```
The other SpaceCDF and design videos are flagged only because `design/configs` changed. Their content is unaffected, so leave them. (One check: V-SCDF-18/20/22/24 say the team "holds 20 % through the PDR"; that is a team choice and still valid under the 10 % ladder.)

**6. Moodle manifest and bundle** (needs `video/out/<id>/<id>.{en,fr}.h5p` for every video; the dry run passes without them, the bundle does not):
```bash
cd design/moodle/course && python3 manifest.py --bundle ~/orbit_north_bundle   # term layout is the default
rsync -av --delete ~/orbit_north_bundle/ <user>@learn.communiversity.studio:orbit_north_bundle/
```

**7. On the Moodle server** (Moodle 5.2 at `/var/www/learn.communiversity.studio`, php8.3 as www-data, ORBIT NORTH category 3):
```bash
sudo -u www-data MOODLE_CONFIG=/var/www/learn.communiversity.studio/config.php \
    php8.3 ~/orbit_north_bundle/build_course.php --category=3 --shortname=ORBIT-NORTH-NEW --nobackup
```
Check the new course: Book 2 entry (EN/FR), week 9–11 readings, handouts, H5P unlock chain, rubrics. Then copy any forum and wiki posts from the old course, hide or delete it, and give the new course the `ORBIT-NORTH` shortname. Reapply the Edwiser card format and the banners: the build creates `format: topics`.

**8. Other places:** Brightspace gets the 12-week syllabus PDFs, Book 1 final and Book 2 draft links, and the re-rendered `.h5p` packages if you also use them there. Nothing in the repo publishes course material to the WordPress side of communiversity.studio; only *Team documents* exports go there, by hand.

**9. Commit** the edited sources together with the regenerated `sim/configs/eosat1/worksheets/ops_week3.yaml` and the PDFs under `design/docs/pdf/`. Deck outputs, `manifest.json` and `video/out` are git-ignored.

---

## (c) Detailed findings

### A. Moodle course (`design/moodle/`)

**A-1 `course/manifest.py`**
- l. 202–206 `OER`/`oer()`: Book 1 only. Add a `B2 = ("Spacecraft Mission Operations (open textbook, draft), ", "Spacecraft Mission Operations (manuel libre, ébauche ; en anglais), ")` helper and give the summaries two reading lines where both books apply.
- l. 318 W8/Day 1 `oer("chapters 17 and 18")`: still valid. Add Book 2 Ch 1–3, 6, 8 and App C.
- l. 330 W9/Day 2 `oer("chapters 18 and 19")`: replace with Book 2 Ch 4, 5, 13, 17 (§17.1–17.3). Book 1 Ch 18 can stay; Book 1 Ch 19 is optional as a design-side bridge.
- l. 341 W10/Day 3 `oer("chapter 19")`: replace with Book 2 Ch 12, 14, 15 (cards LEOP-001…007, COM-001…013; App A).
- l. 353 W11/Day 4 `oer("chapter 19")`: replace with Book 2 Ch 16, 17, 18 (plus §10.5 "Ground or spacecraft?" for CTG-019).
- l. 366 W12/Day 5 `oer("Part IV …")`: add Book 2 Ch 1 §1.6, Ch 11 §11.6–11.7.
- l. 795–812 references section: add Book 2 (D1). Remove or relabel `TEXTBOOK` (D2). The `WORKBOOK` entry stays: it is rebuilt (row 9).
- l. 459–474 `W3DOCS`: optionally add the Book 2 App A card catalogue to `sim`. The plan says the quickref should become a subset of Book 2 quick cards.
- Week mapping against INVENTORY_AND_PLAN §6: decks L10–L13, videos V-OPS-01…13, V-CON-04/05/06, V-PLN-01 and assessments A5–A8 sit in the weeks the plan expects (8–11). Every card ID used matches Book 2. The only gaps are the stale readings and the missing Book 2 item above.

**A-2 `course/assessments.yaml`** (S): no textbook references at all. Add Book 2 readings: A5 Ch 3–7, 14–18; A6 Ch 8, 11, 17; A7 Ch 13 (§13.4 debrief); A8 Ch 1. Header l. 7 cites `syllabus_12week_en.md`, which exists.

**A-3 Decks (`decks/src/`)**
- L10: correct against Book 2 (stations, 100 Wh, PUS table: only S1/S3/S5/S8 numbers quoted, all unchanged). N: "S15 · S13 Storage · large data": EOSAT-1's S13 is now a mission-specific image-transfer protocol (subtypes 128+), not the 70-41C large-packet service.
- L11: l. 16 "Nine seats", l. 23 "Flight dynamics" row, l. 27 "Nine people, seven consoles", l. 30 "Flight Dynamics console", l. 37–40 voice examples "AOCS, FD —" / "FD, AOCS —" (Book 2 voice call sign for the Flight Director is "Flight", attitude console is "AOCS" on the loop and FDYN on cards).
- L12: l. 19, 21, 23, 24 leads (see row 3); l. 46 "eleven cards"; l. 52 "COM-011, 012" order.
- L13: l. 18, 21, 22 leads; l. 21 "66.9 m/s" vs Book 2 "about 71 m/s ideal" (check against `propulsion.yaml`); l. 56 "−126 dBm" → −133; restore bullet in "Load-shed thresholds" (see row 4). The SoC stages 30/20/10 % match the config.
- L06 l. 79 (row 18). L07 l. 39 "22.7 W nominal load": Book 2 Ch 2 says 22.9 W (N).
- All decks: intensive slot labels (row 19).

**A-4 Banners, plugin, build_course.php:** banners are intensive-numbered (row 19). `report_c2ostats` is not affected. `build_course.php` passes `php -l`; it could not be run without a Moodle site.

### B. Handouts served by Moodle (`design/docs/orbit_north/week3/`, built into `design/docs/pdf/{en,fr}/ORBIT_NORTH_W3_*`)
- `student_procedure_quickref.md`: l. 42, 55, 62, 83, 97, 129 old-textbook pointers; l. 77 COM-012 after COM-011; l. 104 6500 rpm; owner positions as console names; front matter "Summer 2026", "v1 — 2026-05-05". FR twin: same lines.
- `student_tool_reference.md`: l. 165–166 46/32 → 41/30; l. 32, 76, 104, 117, 144, 164, 192, 220, 256 old-textbook pointers; l. 66 and 79 "Flight Dynamics" console (OK in prose; FDYN on cards).
- `training_day1.md` l. 55–145 and `training_day2.md` l. 35–115: readings in the old textbook only.
- `peer_review_worksheets.md`: current (front matter "Summer 2026" only).
- Instructor-only: `sim_leop_instructor.md` l. 121 CTG-026 → CTG-007; `sim_commissioning_instructor.md` l. 183 old-textbook pointer; `breakpoint_spec.md` current.
- The committed PDFs date from `300f32c` (23 Nov). Their sources have not changed since, but they need rebuilding after the edits above.

### C. Course books (`design/docs/course/`)
- **C-1 `orbit_north_week3.md`** (inside `SpaceCDF_Textbook.pdf`). Source changed in `54467ce` (PUS renumbered, RSSI to −133) but the PDF was built at `300f32c`: a rebuild grows it from 521 to 540 pages. Residuals by category (EN line numbers; the FR twin has the same counts at nearby lines):
  - voltages: l. 1125–1126, 1641, 3461, 3692, 4336, 4435, 4462, 4918–4975, 5045–5051, 6451, 7042, 7188–7236, 7482, 7521, 7685 and more (32 lines);
  - link: l. 1378 is a false positive (payload SNR); real ones at l. 5443, 5450, 5476, 5881, 6615–6616 (13.0 dBW), 6657, 6667, 6676, 6892, 7389–7390, 9864;
  - counts: l. 1792, 1794, 2086–2087, 2153, 2158, 5555;
  - "70 procedures … 30 contingency": l. 6942 (now 73 entries in six families including EOL; CTG-022/026 pointers);
  - CTG-022 card l. 8672–8696; CTG-026 card l. 8817–8843; cross-refs l. 4102, 9219;
  - 660.0-G-3: l. 60, 460, 2130, 2560, 2884, 9650;
  - nine positions: l. 13, 90, 110, 114, 118, 137, 145, 4204, 9654;
  - 6500 rpm: l. 8235.
  - "328 s" (l. 4797, 5883, 6895) is 262 s plus the planner's allowance. It agrees with ruling 14 and is fine.
- **C-2 `orbit_north_week3_workbook.md`** (inside `SpaceCDF_Workbook.pdf`; source of the sim worksheets). Voltages l. 284, 289, 321, 488, 541, 576, 847, 850, 996, 1025, 1030, 1499, 1593, 1609, 1613, 1661. RSSI −126 l. 286, 289, 318, 321, 483, 545, 921, 922, 925, 927, 1661. 6500 rpm l. 1532. Link l. 923. FR twin: the same lines ±10.
- **C-3 `facilitator_book_expanded.md`** (inside `SpaceCDF_Textbook.pdf`): row 21. l. 5433 "30.9 s" is a false positive (wheel test duration).
- **C-4 `learner_workbook_expanded.md`, `learner/`, `facilitator/`**: margins already 5/10/20 % equipment and 20 % Phase A (worksheet 2.4). No stale ladder found. FR l. 4563, 4786 mention the "manuel du cours", which is fine if the course textbook is kept.
- **C-5 `instructor_book.md`**: row 23. The S9.1 → S9.128 item listed in CHANGES §4 has been fixed.
- **C-6 `back_cover.md`** l. 21 "nine operator positions" (EN; FR l. 22).
- **C-7 `3_WEEK_SYLLABUS*`, `COURSE_PLAN*`, `*_expanded`**: Summer 2026 / SpaceCDF-era, not served by Moodle (N).

### D. Syllabi (`design/docs/orbit_north/`)
- `syllabus_12week_{en,fr}.md`: calendar weeks 8–12 match the manifest and course order. l. 117–120: add Book 2. Front matter "Draft 1".
- `syllabus_{en,fr}.md` (intensive, Summer 2026): only used with `C2O_COURSE_LAYOUT=intensive`. There is no builder in the repo for `ORBIT_NORTH_Syllabus_{EN,FR}.pdf`.

### E. Videos (`video/`)
- Storyboards with wrong content: V-SCDF-02, V-DES-02, V-DES-06, V-OPS-04 (rows 11–14). V-OPS-08 needs re-voicing (row 15).
- Explainers: `seprocess.html` (ladder data and labels), `budgets.html` (table numbers), `power.html` (table number). `fdir.html` is updated and needs only the V-CON-04 re-render.
- V-OPS-10 agrees with CTG-001 (28.4 / 27.8 V on-board stages, auto-restore at 28.9 V). The answer explanation "Restore waits for 29.0 V and 50 % charge" (l. 178) should say SoC > 50 % (bus ≈ 28.8 V) per the card (N).
- V-OPS-11 RSSI values (−118/−119 dBm) are the UHF beacon and are unaffected by the S-band EIRP change.
- CHANGES §1 asks to re-record dumps used in course material: no recorded dump files were found under `design/moodle` or `video/`. Only re-captured videos are affected.
- Hosting: `.h5p` to Moodle (via the manifest bundle) and optionally Brightspace; the published folder to c2o.live with `deploy/gcp/c2o videos push`.

### F. Simulator docs students use (`sim/docs`, `sim/configs/eosat1`): row 22.
`PUS_SERVICE_REFERENCE` hits are deliberate "before the 2026-11 renumbering" notes, which is fine. The "24 h" hits are the real command-loss timer (ea 4003), which is fine. `eol_passivation.md:14` "Chapter 19 §19.4" matches Book 2 §19.4 ("What the rules ask"). OK, but name the book.

---

## (d) Generator test results (scratch export of `54467ce` in `/tmp/cr_build/wt`)

| Generator | Command | Result |
|---|---|---|
| Lecture decks | `cd design/moodle/decks && npm install && python3 render.py` | OK. 28 PDFs (L01–L14 × EN/FR); L10–L13 in 4.6 s. Confirmed the title slides print "WEEK 3 · DAY 1…4" (intensive labels). |
| Course books EN | `python3 build_course_books.py --lang en --only textbook workbook instructor` | OK, 1 min 37 s. Textbook 521 → **540 pp** against the committed PDF (the sources changed after the last build). Workbook 187 → 188 pp. Instructor 23 pp. 298 internal links, 0 unresolved. **20 missing figure files** reported (e.g. `fig_anomaly_decision_tree.svg`, `fig_n2_matrix_example.svg`, `fig_ops_timeline.svg`; only a `.png`/`.py` exists for some). These are pre-existing and come from the facilitator book part. |
| Week 3 handouts EN | `--lang en --only week3` | OK, 5 s, 8 PDFs; page counts unchanged (sources unchanged since `300f32c`). |
| Course books + handouts FR | `--lang fr` | OK, 1 min 49 s. Textbook FR 567 → 590 pp; same 20 missing figures. |
| 12-week syllabus | `python3 orbit_north/build_syllabus_12week.py` | OK, 3 s. Writes into `docs/pdf/` directly. |
| Moodle manifest | `C2O_MANIFEST_DRY=1 python3 manifest.py` (term and `C2O_COURSE_LAYOUT=intensive`) | OK: 16 sections, 148 items, 56 MB of files (videos excluded). The Book 2 PDF is not referenced. `--bundle` fails without built `.h5p` (expected: `video/out/…/v-des-01.en.h5p` missing in this checkout). |
| Moodle build | `php -l build_course.php` | No syntax errors. Not run (needs a Moodle site). |
| Banners | `python3 make_banners.py` | OK, 15 PNGs, intensive numbering. |
| Video validation | `python -m c2ovideo validate` | All 55 storyboards ok. Acronym warnings only (V-SCDF-11, V-SCDF-17), pre-existing. |
| Video tests | `python -m pytest -q video/tests` | 81 passed, 1 skipped. |
| Video rebuild plan | `python -m c2ovideo build-all --dry-run` | "55 to build: never built here" (no `video/out` in this checkout). On the Mac the fingerprints include `sim/configs/eosat1` and `design/configs`, so nearly every ops and SpaceCDF video will be flagged. Use the targeted lists in §(b) step 5. |
| Sim worksheets | `python3 tools/gen_worksheets.py --check` / `--output` | "worksheets current"; regenerated YAML byte-identical to the committed one. It still carries the workbook's old voltages and −126 dBm (row 9). |
| Book 2 partial builds | `build_ops.py --only 14,15,16,18,19,20 --out …` and `--only 20 --out …` | OK. Card chapters: 306 pp, 2.5 MB, 60 s, card report clean (spreads on versos, quick cards fit, NOM-014 "tight steps"). App A card catalogue alone: **14 pp, 0.3 MB, 3 s**, a good sim-day handout. |

Book PDFs referenced for Moodle: Book 1 final `design/docs/pdf/Concurrent_Spacecraft_Design_OER.pdf` (718 pp, 15.1 MB) and `_FR.pdf` (794 pp, 16.0 MB; Ch 19 rehearsal and Table 8.4 present). These are already wired in `manifest.py` l. 801. Book 2 draft `design/docs/pdf/Spacecraft_Mission_Operations.pdf` (832 pp, 12.8 MB, EN only, built at `54467ce`) is **not wired** (rows 1–2).
