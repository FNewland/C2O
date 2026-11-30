# Book 2: decisions for the author (first full draft, 29 Nov 2026)

Each item has a recommendation. Reply with the numbers you want changed; anything you do not mention goes ahead as recommended. Agent reports in `review/` hold the detail (D1–D5, C1, C2, T1).

## A. Simulator changes before the baseline freezes

These affect the simulator, the cards and the course together. The book currently describes the simulator as it is.

1. **PUS subtype numbering.** EOSAT-1 differs from ECSS-E-ST-70-41C in services 9, 11, 12, 13, 15, 18, 19 and 20. TC[11,11] is the dangerous one: on EOSAT-1 it deletes the whole on-board schedule; in the standard it requests a report. (D1)
   *Recommend:* keep EOSAT-1's numbering for this edition and teach it as mission tailoring (Ch 3 Table 3.2). Renumber in the simulator later, in one planned change with the course.
2. **First RF transmission.** The first beacon comes about 31 min after separation. The CubeSat Design Specification requires at least 45 min. (D1, C1, D4)
   *Recommend:* raise the simulator's separation timer to 2700 s, so the book can say EOSAT-1 complies. This is a one-line config change, plus LEOP card times.
3. **Fix the simulator's own procedures and manuals to match its configuration.** Examples: battery thresholds on the old curve; EMG-002 entering at 29.6 V; the desk manual escalating at 28.4 V; wheel index off by one in CTG-007 and CTG-026; a "24 h safe-mode timer" that does not exist; 120 Wh vs 100 Wh; 15 min vs 300 s transmitter hold; stale counts in OPERATIONS_GUIDE and PUS_SERVICE_REFERENCE; the FDIR manual's state-of-charge (SoC) ladder 50/35/25/15 % vs config 30/20/10 %. (C1, C2, D1–D5)
   *Recommend:* yes. One agent backports the corrected card content and fixes the manuals. The book cards are already correct.
4. **Four misrouted S19 event-action rules** (1002, 1003, 5001, 5002) dispatch functions that contradict their descriptions. (D5)
   *Recommend:* fix in the simulator.
5. **S-band EIRP** is about 7 dB optimistic, an open item in `ttc.yaml`. (D4)
   *Recommend:* correct the config before freezing, then print the margins. The conclusions hold either way.
6. **On-board clock restarts at 1 Jan 2000 after a reboot.** (D1)
   *Recommend:* keep it, stated as a training simplification.
7. **"FD" label.** The simulator labels the attitude console "Flight Dynamics" / "AOCS / FD", while FD means Flight Director everywhere else. (D2)
   *Recommend:* rename the simulator label to FDYN.

## B. Operations rules adopted on the cards

8. **Battery GO rule.** SoC decides GO. Bus voltage is a cross-check at the matching value (28.8 V ≈ 50 %, 29.8 V ≈ 60 %).
   **Power ladder:** < 28.4 V shed (CTG-001); < 27.7 V EPS safe (CTG-005); EMG-002 only at SoC < 10 % or bus < 26.1 V. (C1, C2)
   *Recommend:* accept.
9. **Severity colours** (the simulator has none): EMG cards Red; CTG cards Orange if they need action this pass, Yellow if the spacecraft is only degraded. (C2)
   *Recommend:* accept.
10. **Steps added that are not in the simulator procedures.** EPS back to NOMINAL at the end of CTG-005; warm estimator reset in CTG-027; propulsion status read in CTG-028; clock re-set after reboots; mission phase 6 re-declared after reboots; leads changed on CTG-004 (EPS/TCS), CTG-016 (PAY) and NOM-013 (PROP). (C1, C2)
    *Recommend:* accept.
11. **Duplicates.** CTG-017 and CTG-022 are near-duplicates; CTG-026 overlaps CTG-007. (C2)
    *Recommend:* retire CTG-022 (pointer card) and merge CTG-026 into CTG-007.
12. **Commissioning order.** COM-012 (first light) flies before COM-011 in the cards and the LEOP manual, but after it in the procedure index. (D4)
    *Recommend:* COM-012 first; fix the index.
13. **Disposal.** NOM-014 is three pages, with 25 commands for six burns. (C1, D5)
    *Recommend:* end NOM-014 at step 9 with next card EOL-001; print the disposal burns in Ch 19 beside EOL-001…003.
14. **Image dump time.** 262 s (number log) vs 328 s (card source). (C1)
    *Recommend:* 262 s, the config value.
15. **Clock synchronisation.** NOM-008's 0.1 s residual cannot be met with a whole-second time set. (C1)
    *Recommend:* make the check ≤ 1 s, and say why.

## C. Book content and style

16. **Length.** The draft is about 141 k words against a 450-page target. Chapters run 15–25 % over. The first build is 768 pages with no figures yet (42 figure slots).
    *Recommend:* a copy-edit pass that cuts to about 115 k words, using the cuts each agent listed; App B goes online as ruled.
17. **Position names.** Ch 4 console names in prose; card call-signs (FD, EPS/TCS, FDYN, TT&C, PAY, SYS, PROP) on cards and in tables; Ch 5 voice call signs ("Flight") on the loops. (D2, D4)
    *Recommend:* accept, with one mapping table in Ch 4.
18. **Team sizes.** Ch 4 maps teams of 3, 5 and 7 people (the plan said 9).
    *Recommend:* 3/5/7, matching the seven consoles.
19. **SPACON** (spacecraft controller) sits at the FDIR/Systems console. (D2)
    *Recommend:* confirm.
20. **ECSS-E-ST-70-11C.** Cite Rev.1 (2025), as Book 1 does, but give clause numbers only where checked in Rev.1.
    *Recommend:* yes.
21. **Paywalled standards** (ISA-101, ISA-18.2) as "further reading" with no content drawn from them.
    *Recommend:* yes.
22. **The simulator's development history** as examples in Ch 1/6/7 (e.g. the April 2026 user manual drifting out of date, the ~27 LEOP findings when you flew LEOP). (D1–D3)
    *Recommend:* yes, as your own experience. Please confirm the ~27 figure.
23. **Real cases.** Hubble 2021, Hitomi 2016, STEREO-B and Mars Climate Orbiter in Ch 17; ERS-2 and Envisat in Ch 19.
    *Recommend:* accept.
24. **ISED wording.** D10 says "de-orbit"; the licence condition says "controlled re-entry"; D19 applies only to satellites launched from about April 2028.
    *Recommend:* quote both terms and give the applicability date.
25. **Book 1 in reference lists**, or by title only?
    *Recommend:* title in the text plus one reference-list entry per chapter that uses it.
26. **"Return to the interrupted card"** is printed as "NOM-009, then the interrupted card".
    *Recommend:* add a schema value that prints "RETURN → interrupted card".
27. **French spreads.** 11 French spreads overflow, mostly by the console-notes block.
    *Recommend:* the build drops console-notes lines when a brief is long; the French text is not shortened.
28. **Blank pages before spreads** now print as ruled NOTES pages (about 30 in the book).
    *Recommend:* keep.
29. **Back cover, credits and subtitles** for the sibling volumes were drafted by the tooling agent.
    *Recommend:* you review them in the next PDF.

## D. Publishing

30. **ISBNs.** Book 2 needs four (EN/FR × print/ebook). The title on the ISBN record: *Spacecraft Mission Operations: An Open Textbook on Flying a Small Satellite* / *Exploitation des missions spatiales*.
31. **Course.** Winter 2027. Part II and the cards are ready in draft; the French follows after the cuts.

---

## Author rulings (28 Nov 2026, 22:20)

| # | Ruling |
|---|---|
| 1 | **Renumber the simulator to ECSS-E-ST-70-41C now**, before the baseline freezes. The command catalogue, code, tests, procedures, cards and Ch 3 all follow. Ch 3 drops the tailoring table; a short note on mission tailoring stays as general teaching. |
| 2 | **Keep the 31 min first transmission; the book states the deviation from CDS Rev 14.1 openly** (Ch 2, Ch 14, LEOP-001). |
| 3 | **Fix everything in the simulator before freezing:** backport card corrections to procedures and manuals, fix the 4 misrouted S19 rules, correct the S-band EIRP, rename the attitude console label FD → FDYN. |
| 4 | Keep the clock reset as a stated training simplification. |
| 8 | Accept the battery rule, the power ladder and the severity colours. |
| 9 | Accepted (severity colours, as in 8). |
| 10 | Accept the added steps. |
| 11 | Retire CTG-022 (pointer to CTG-017); merge CTG-026 into CTG-007 (IDs kept as pointers). |
| 12 | COM-012 flies before COM-011; fix the procedure index. |
| 13 | Split NOM-014 at step 9, next card EOL-001; the disposal burns go in Ch 19 with EOL-001…003, and are also added to the simulator. |
| 14–15 | Image dump 262 s; NOM-008 clock check ≤ 1 s. |
| 16 | **Keep about 141 k words**: a light tidy only, no structural cuts. |
| 17–21, 23–25 | Accepted as recommended. |
| 22 | **Leave out examples from the simulator's development history** (no April 2026 manual example, no LEOP-findings count). Use generic or public examples instead. |
| 26 | Add a RETURN next-card value. |
| 27–28 | French spreads drop the console-notes lines when the brief is long; NOTES pages stay. |
| 30 | ISBN titles: *Spacecraft Mission Operations: An Open Textbook on Flying a Small Satellite* / *Exploitation des missions spatiales*. |
