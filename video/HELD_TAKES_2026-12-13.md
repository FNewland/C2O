# Held videos: silent takes, 13 December 2026

For Franz. Twenty-four storyboards carried a `hold:` line (STORYBOARD_AUDIT_2026-12.md section (b) 4):
V-SCDF-08, 25, 26, 27, V-SEAT-01 to 11, V-OPS-15, 16 and V-CNSL-01 to 07. Each one was either written
against the tools as built and taken silently in English and French (`--tts silence`), with stills at
35 % and 95 % of every step checked against that step's narration, or left held with a reason that
says what is missing. The voiced takes were not made here: the cloned voice stays on the Mac.

**Lifted (silent takes pass in English and French, stills checked):** V-SCDF-25, V-SCDF-08, V-SCDF-27,
V-SEAT-01, V-SEAT-02, V-SEAT-03, V-SEAT-05, V-SEAT-07, V-SEAT-11 and V-SCDF-26. They are in
`scripts/render_campaign.sh` and render in both languages with your usual command.

**Still held, with the reason in their `hold:` line:** V-SEAT-04, 06, 08, 09 and 10 (their narration
names screens SpaceCDF does not have, or the screens were not checked), and the nine mission-control
videos V-OPS-15, V-OPS-16 and V-CNSL-01 to 07 (the capture pipeline cannot yet film mission control
with a class registry). Nothing in `design/` or `sim/` was changed.

## How the held videos are now filmed

* **A class room for the role videos** (`c2ovideo/room_seed.py`). The Northern Fire and Ice study is
  seeded as for the walkthrough (`nfi_seed.seed`, 9-role room with Propulsion and Cost & risk), but
  nobody is placed by the seed. The room is filled with the invented people of the WP6 walk-through
  (Ana, Bram, Chloe … Testperson; laptop identities, no address): the filmed person, Ana Testperson,
  shares her role with a classmate, every other role has one person, and the Customer two. The week
  the class is on is set by the capture server's invented instructor (see below). Helpers in the same
  file post three class-1 decision records to the filmed browser's own logbook (`records_b64`),
  change a mass as a classmate would from their browser (`change_mass`), and send a pending proposal
  from one role to another (`propose`). Everything happens off camera, before or between steps.
* **The capture server has an instructor list** (`c2ovideo/stack.py`): `SPACECDF_INSTRUCTORS` is now
  `instructor.demo@c2o.live`, the invented instructor of `sim/tests/test_e2e_browser/ops_seats_walk.py`,
  instead of empty. Nothing changes for the filmed browser (it is never instructor and cannot become
  one); the room seed uses that identity, through the IAP header, to set the week, as the course
  instructor does. Before, no one could set the week on the capture server.
* **The verification study** (`c2ovideo/vv_seed.py`) reads the requirements and the 24 entries of
  `design/tests/e2e/walk_verification.py` from that file, and adds the pointing requirement the walk
  writes on camera (SYS-PNT-02, under MIS-SCI-10, no verification yet) with one verified requirement
  under it, so that its roll-up line shows. Solo study, week 2.
* **Documents a headless browser cannot open** (`c2ovideo/doc_seed.py`). The capture browser downloads
  a ZIP or a PDF without showing it. The helper reads the real file off camera (the PDR review data
  pack the study exports, or a course template) and the document panel (`__vdoc`) shows its own lines,
  with the file's name as the title. Nothing in the panel is written by hand.
* Tests: `tests/test_held_takes.py` (the room plan is invented and complete, the week is set by the
  server's instructor, the class-1 records name catalogue decisions in both languages, the
  verification seed reads the walk, the template sections exist in both languages, every test id and
  catalogue string the lifted storyboards rely on exists in SpaceCDF, the seeded proposal names real
  roles, and no storyboard outside a hold keeps a placeholder step).

## Per video

| Video | EN | FR | What the take does now | Narration |
|---|---|---|---|---|
| V-SCDF-25 | passes | passes | Customer role, week 2, three class-1 records in the browser's logbook (Entries). Seats › Decision log: Whose decisions (Mine), From and To (this Monday to today), Download PDF. The first record's AI box gets "none" / « aucun » and Save; the logbook's Now box is ringed. A card shows the file name from the real export (ON27_W01_DL_Testperson_Ana.pdf), the folder "W01 Decision log" and the Thursday 23:59 deadline. | unchanged |
| V-SCDF-08 | passes | passes | Step `seats` rewritten for the Roles panel: Join this role for the eleven roles, Customer and Observer ringed, Close, active seat Team leader. "Close the logbook" became "Collapse the logbook to a strip" (four places). In `missiondef` the first "+ Add payload" click was removed: the wizard's starting payload is the first row, and the old sequence saved a fourth payload, "Payload 4" (1 kg, 10 W), from the defaults. | unchanged |
| V-SCDF-27 | passes | passes | The verification walk's study (`vv_seed.py`). Chips "verification: how?" on SN-05 and SYS-PNT-02; the starting suggestion accepted, its entry written (pointing budget, ≤ 1.0 deg 3 sigma, AOCS); a second entry, a test in orbit on the flight model; the roll-up line. V&V › Verification matrix with the PDR gap line and "Only requirements with gaps" (SN-05). Test plan: Propose groupings, Protoflight recorded with its reason, the thermal-vacuum campaign agreed by Thermal and not yet by Power. Draft test plan (PDF) pressed, then the same draft shown from its Markdown download. | unchanged (see the decisions below) |
| V-SCDF-26 | passes | passes | Systems at the end of week 5 (stage S4). Export › PDR review data pack (ZIP); the pack's INDEX.md in the document panel (documents, then open items); the rows of the budget workbook, the requirements table, the diagram set and the trade-off report; the pack's decision records (docs/pdr.md); Seats › Decision log with the person's own records; the report template's sections 2.2 to 2.7, 11 and 12 from `templates/pdr_brief.<lang>.md`. | one sentence (item 5) |
| V-SEAT-01 | passes | passes | Team leader, stage S3, Thermal's heater proposal to Power pending. V&V › Review Gates (items with their owners), Seats › Proposals with the level filter unticked (the proposal 0.3 → 2.3 W), the PDR gate, the tasks Plan who decides what, Remote sensing licence (RSSSA), Answer what other roles sent you, then the room's Systems and Cost & risk. | step `tasks` (item 2) |
| V-SEAT-02 | passes | passes | Systems, stage S3 with the allocation ledger agreed. Budget (mass, power), Requirements and Spacecraft (the link review); Detail table with the maturity margins and the system-margin note; the Power classmate raises the battery to 0.5 kg off camera and the Space Segment line and the EPS ledger line move, against the 6 kg limit; tasks Flow down, Share out the limits, Answer; the room's Payload, Power and Structures. | unchanged |
| V-SEAT-03 | passes | passes | Mission analysis, stage S2. Decide › Orbit Trade Study evaluated; four candidates ticked, which the tool letters A to D; Compare these in a trade; Modes › Data chain (union of the passes per day, daily closure); the orbit table's period, eclipse, revisit and lifetime columns; the task Fly the modes through a day; the room. | step `orbit` and its question (item 3) |
| V-SEAT-05 | passes | passes | Power, stage S2. Budget › Power, Modes › Power by mode, Energy per orbit (the DoD column and its 30 % limit), Analyses › Mission simulation with its inputs, owners and states, Compare options, the three week-3 tasks each opened, the room. | step `tasks` (item 1) |
| V-SEAT-07 | passes | passes | Comms & OBDH, stage S2 (the subsystem blocks still have no mass of their own). Analyses (Link budget), Budget › Data, Licensing; the link cases with their margin at 10° elevation (the calculator's elevation field is ringed); the Licensing progress; Modes › Data chain; the TM/TC database with its Parameters and Housekeeping tabs still empty and its checks; the three week-3 tasks; the room. | step `tasks` (item 1) |
| V-SEAT-11 | passes | passes | Cost & risk, stage S3. Budget › Cost (P50 / P90), Analyses › FMECA; V&V › Risk Register, + Add Risk with the narrated example as the description, likelihood 3, consequence 4, mitigation and owner, the matrix; the cost estimate again for the PDR; the tasks; the room's Team leader. | step `tasks` (item 4) |
| V-SEAT-04 | held | held | Not filmed. Narration names an analysis SpaceCDF does not have (payload sizing). | step `tasks` (item 1) |
| V-SEAT-06 | held | held | Not filmed. Narration names a pointing budget and actuator sizing among the analyses; the AOCS modes tab calls the imaging mode NOMINAL. | step `tasks` (item 1) |
| V-SEAT-08 | held | held | Not filmed; hot and cold cases, the radiator proposal and the unit limits in Blocks not checked against SpaceCDF. | step `tasks` (item 1) |
| V-SEAT-09 | held | held | Not filmed; the CDS compliance matrix, the centre-of-gravity move and the give-back proposal not checked. | step `tasks` (item 1) |
| V-SEAT-10 | held | held | Not filmed; the example study has no thruster (drag sail), so the manoeuvre-mode step has no screen. | step `tasks` (item 1) |
| V-OPS-15, V-OPS-16, V-CNSL-01 to 07 | held | held | Not filmed. The capture gives every take one anonymous browser; the crew bar, the command key and the observer view need each browser to carry an invented person's IAP e-mail (`SMO_SEATS=iap`), and `stack up sim` starts the MCS without `SMO_REGISTRY_FIXTURE` and `SMO_REGISTRY_NOW`. The voice loops need a LiveKit server; V-OPS-15's outside-slot page is served by the class registry. | unchanged |

`new_video_ids.yaml` and the storyboards' `waits_on` are now empty for the lifted videos (a video is
held exactly when it waits on a package, `tests/test_order.py`). The header comment of each lifted
storyboard says how it is filmed.

## Narration changed (both languages)

Each change makes a sentence match SpaceCDF as built. Text is quoted as it now reads; the storyboard's
line breaks are not shown.

1. **V-SEAT-04, 05, 06, 07, 08, 09, 10, step `tasks`.** The task "Put your own numbers in" opens Blocks
   at spacecraft level ("In Blocks at spacecraft level, click "no mass" and "no power" on your
   subsystem…"), not the budget.
   * EN was "Second, put your own numbers in: in the budget, your subsystem's mass and average power,
     since your block starts with none." Now "Second, put your own numbers in: in Blocks at spacecraft
     level, your subsystem's mass and average power, since your block starts with none."
   * FR was « Ensuite, saisissez vos propres valeurs : dans le bilan, la masse et la puissance moyenne
     de votre sous-système, car votre bloc démarre sans aucune des deux. » Now « Ensuite, saisissez vos
     propres valeurs : dans Blocs au niveau satellite, la masse et la puissance moyenne de votre
     sous-système, car votre bloc démarre sans aucune des deux. » (« Blocs » and « niveau satellite »
     are the tool's own words.)
2. **V-SEAT-01, step `tasks`.** "Walk the tables and record the top risks" is a step of the first task,
   not a task of its own; the Team leader's second task in week 3 is the remote sensing licence.
   * EN was "First, plan who decides what, and by when: open the decision list by review and by role,
     and mark the decisions that need several roles in the room. Second, walk the tables and record the
     top risks, each with the role that owns it. Third, answer what other roles sent you: …" Now
     "First, plan who decides what, and by when: open the decision list by review and by role, mark the
     decisions that need several roles in the room, then walk the tables and record the top risks, each
     with the role that owns it. Second, with Payload, prepare the remote sensing licence the mission
     needs. Third, answer what other roles sent you: …"
   * FR was « … et marquez celles qui demandent plusieurs rôles dans la salle. Ensuite, faites le tour
     des tables et consignez les principaux risques, chacun avec le rôle qui en est responsable. Enfin,
     répondez … » Now « … marquez celles qui demandent plusieurs rôles dans la salle, puis faites le tour
     des tables et consignez les principaux risques, chacun avec le rôle qui en est responsable.
     Ensuite, avec la charge utile, préparez la licence de télédétection dont la mission a besoin.
     Enfin, répondez … »
3. **V-SEAT-03, step `orbit` and its question.** The orbit tool ranks a list of candidate orbits (13 in
   the example study); the team ticks the ones it compares and the tool letters those A, B, C in
   table order (`guide/tradeOptions.ts`). There is no fixed set A to H.
   * EN was "The orbit tool offers eight candidate orbits, labelled A to H. You do not have to compare
     all eight. Choose the ones the need makes plausible, usually three to five, and record why the
     others are out: … Then compare the remaining ones on …" Now "The orbit tool ranks a list of
     candidate orbits. You do not have to compare them all. Tick the ones the need makes plausible,
     usually three to five: the tool letters them A, B, C in that order. Record why the others are out:
     … Then compare the ticked ones on …"
   * FR was « L’outil d’orbite propose huit orbites candidates, notées de A à H. Il n’est pas
     nécessaire de comparer les huit. Retenez celles que le besoin rend plausibles, en général trois à
     cinq, et consignez pourquoi les autres sont écartées : … Comparez ensuite les candidates restantes
     … » Now « L’outil d’orbite classe une liste d’orbites candidates. Il n’est pas nécessaire de toutes
     les comparer. Cochez celles que le besoin rend plausibles, en général trois à cinq : l’outil les
     nomme A, B, C dans cet ordre. Consignez pourquoi les autres sont écartées : … Comparez ensuite les
     candidates cochées … »
   * Question, EN "The orbit tool offers orbits A to H. What should your trade compare?" is now "The
     orbit tool ranks many candidate orbits. What should your trade compare?"; FR « L’outil d’orbite
     propose les orbites A à H. Que doit comparer votre compromis ? » is now « L’outil d’orbite classe
     de nombreuses orbites candidates. Que doit comparer votre compromis ? ». Wrong option EN "All
     eight, always, to be complete." is now "All of them, always, to be complete."; FR « Les huit,
     toujours, pour être complet. » is now « Toutes, toujours, pour être exhaustif. »
4. **V-SEAT-11, step `tasks`.** The Cost and risk role's week-3 tasks are: estimate the cost and its
   confidence, answer what other roles sent you, check and download your decision log. Entering the
   subteams' risks is not a task in its list.
   * EN was "… Second, walk the tables with the team leader and enter each subteam's top risks with its
     owner. Third, answer what other roles sent you." Now "… Second, answer what other roles sent you.
     Third, check and download your decision log. Alongside them, walk the tables with the team leader
     and enter each subteam's top risks with its owner."
   * FR was « … Ensuite, faites le tour des tables avec le chef d’équipe et saisissez les principaux
     risques de chaque sous-équipe avec leur responsable. Enfin, répondez à ce que les autres rôles vous
     ont envoyé. » Now « … Ensuite, répondez à ce que les autres rôles vous ont envoyé. Enfin, vérifiez
     et téléchargez votre journal des décisions. En parallèle, faites le tour des tables avec le chef
     d’équipe et saisissez les principaux risques de chaque sous-équipe avec leur responsable. »
5. **V-SCDF-26, step `decisions`.** The pack's decision records are one table (ID, decision, rationale,
   status), not grouped by review or by role.
   * EN was "The pack lists the team's records by review and by role." Now "The pack lists the team's
     records, each with its reason."
   * FR was « Le dossier énumère les fiches de l’équipe par revue et par rôle. » Now « Le dossier
     énumère les fiches de l’équipe, chacune avec sa raison. »

The writing rules were applied to every new sentence in both languages. Titles, summaries and the
other questions are unchanged.

## For you to decide

1. **V-SCDF-27, step `draft`:** "It is marked as a draft on every page." A headless browser cannot show
   a PDF, so the take presses Draft test plan (PDF) and then shows the same draft from its Markdown
   download, with its banner and the set-up and risks left "[TO BE WRITTEN BY THE TEAM]". Pages are
   not visible. Keep the sentence, or drop "on every page".
2. **V-SCDF-25:** Brightspace is not filmed; the card shows the export's real file name, the folder
   and the deadline. Before 11 January the export names the file W01 (the first submission); a render
   after that date shows the week of the render.
3. **Invented people on screen.** The role videos show laptop identities ("Ana Testperson" and her
   classmates, each tagged "unverified"), as a class sees them without the course sign-in. Say if you
   would rather film with registry names (the capture would need the same identity support as the
   mission-control videos).
4. **V-SEAT-04, 06, 08, 09, 10:** choose the wording where the narration names a screen SpaceCDF
   does not have (their `hold:` lines). The `tasks` sentence of all five is already corrected.
5. **SpaceCDF, not patched (product):**
   * the review pack's `docs/pdr.md`, section "Trade-offs and decisions", prints a Python dictionary
     in the Decision column (`{'selected': …, 'rationale': …}`); V-SCDF-26 shows the decision records
     table under it, which is clean;
   * the orbit candidates keep English names in the French UI ("Current mission orbit", "Polar
     non-SSO"), seen in V-SEAT-03 FR;
   * the French takes show dates as mm/dd/yyyy in the date fields (V-SCDF-25 FR, Decision log):
     the headless browser's own format, not the page's;
   * `configs/seats.yaml` `sees_first.focus` names analyses that do not exist (payload sizing,
     pointing budget, actuator sizing, radiator proposal, delta-v budget); the role videos were
     written from these texts;
   * the logbook footer under the course hold still describes the 48-hour rule (already in
     CAPTURE_FIXES_2026-12-13.md).

## Rendering on the Mac

```bash
cd ~/C2O/video && bash scripts/render_campaign.sh
```

The lifted videos were added to the campaign's both-languages list in week order (V-SCDF-25 next to
the other videos of the first weeks, as it is in the batch of 11 January). They have no `.done-en` or
`.done-fr` marker, so they are rendered in both languages; everything the campaign has already done
keeps its markers and is skipped. `bash scripts/render_campaign.sh status` counts them under "Both
languages", and its "Held" line counts the storyboards that still carry `hold:`. The capture stack
sets the instructor list itself; a running `stack up spacecdf` from before this change must be
stopped and started again (`python -m c2ovideo stack down spacecdf`) so that the room seed can set
the week.

## Not verified here

* The voiced takes. Step lengths in the silent takes come from the silence estimate, so the voiced
  takes will pace differently; the actions are the same.
* The Mac's own timing. Nothing in these takes waited on a slow step, but the Mac has timed out on
  SpaceCDF steps before (CAPTURE_FIXES_2026-12-13.md).
* V-CNSL-01 to 07, V-OPS-15 and 16, and the SEAT videos still held: not filmed.
