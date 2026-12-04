# V2 — Independent review and integration log

Reviewer: independent review agent (wrote none of the drafts), 2026-12-03. Scope: `books/V2-launch-interfaces-procurement/` only. Nothing outside the volume was edited; no git operations. Reviewer's own check scripts were kept outside the volume (session scratch folder, not the shared `/tmp/figgen`); everything they found is recorded here.

## 1. Scripts rerun

All 53 scripts were rerun from a clean shell (`env -i` with only `PATH` and `HOME`, `PYTHONDONTWRITEBYTECODE=1`, Agg backend), in dependency order (baseline, ch01–ch11, ch13 before ch12, ch14, appendices, then every figure script), three times during the review.

| Group | Scripts | Result |
|---|---|---|
| `analysis/` | 20 (00_baseline_check, ch01…ch14, appA, appC, appD) | 20 pass |
| `figures/scripts/` | 33 | 33 pass |

Outputs are deterministic: the JSON files were byte-identical between runs except where a fix below changed them on purpose.

Fixes made:

- `analysis/ch10_sim_timeline.py` wrote the simulator's dump files to a `tempfile.mkdtemp()` folder in `/tmp`, outside the volume. It now writes to `analysis/_smo_dump/` (the folder stays empty for this run; the simulator writes nothing there unless it dumps).
- `analysis/00_baseline_check.py`: the H6d search grid (2 000 log-spaced points) missed the 925 Hz break point and reported 924 Hz. The grid now includes the break points of both spectra; H6d reads −4.43 dB at 925 Hz, in agreement with Chapters 3 and 11.
- `analysis/ch05_icd.py`: the ICD row for protoflight random vibration was hard-coded at 7.87 grms (H6c, MPE + 3 dB alone). It now reads the series-baseline envelope, 8.19 grms, from `ch03_results.json`. Its first-RF status placeholder "non-compliant (V2-DR)" now carries V2-DR-16.
- `analysis/appA_icd.py`: the 7.87 → 8.19 override and an ID-patching line are no longer needed and were removed; table cells are now printed with typographic symbols (×, ±, °C, cm³, ≤, en dash) so that Appendix A matches the chapter tables.
- `analysis/ch02_users_guide.py`: compliance line L-20 labelled the first-RF non-compliance with the injection-accuracy finding number; it now cites V2-DR-16.
- `analysis/ch12_campaign.py`, `figures/scripts/fig_v2_12_2_soc_storage.py`, `appA_icd.py`: result keys and notes tagged "DR81" (provisional) renamed "DR09".
- Seven figure scripts renamed with their outputs to follow the new figure numbers (section 3).

## 2. Numbers

**Scripted comparison.** A reviewer script parsed every keyed row of `analysis/NUMBERS_ch*.md` and `NUMBERS_appendices.md` (547 values), compared each with the rerun JSON output (0 mismatches), and searched each chapter for the value in all its printed forms (decimal places, thin-space thousands). 492 of the 547 values appear verbatim in their chapter. The other 38 are intermediate or problem-support values (for example the 7 605.4 m/s circular speed, the 0.0977 bar/K analytic slope, ISO dates in Chapter 14); a sample of them was read in context and all agree with the text where the text uses them in another form (for example 415 % stated as "more than four times the capacity").

**Headline results.** Checked by hand in every chapter summary, the front matter, Appendix A and Appendix F: H1 (12.40 kg; −0.40 kg CDS; +3.60 kg 6UXL; 25.5 mm length), H2 (24.86 bar; 863 J; 37.3 / 49.7 bar), H3 (9.05 W; 9.3 W; −0.25 / −0.44 W; 4.75 h), H4 (30.0 / 31.67 / 13.33 min), H5 (4 962 / 4 015 / 1 234 m; 25.5 km; 2.23 s), H6 (5.57 / 6.78 / 8.19 grms; −4.43 dB at 925 Hz), and the chapter results 92.8 % / 93 % final charge, 84 % floor, 94.55 min nodal period, 0.679 / 0.876 delivery probability, 98.0 % / 67.8 % missed-pass SoC.

**Mismatches found and fixed.**

| Where | Was | Now | Cause |
|---|---|---|---|
| Ch 5, Table 5.3 (generated) | 7.87 grms protoflight | 8.19 grms (series baseline) | script hard-coded H6c |
| Ch 5, Table 5.3 | non-compliant (V2-DR) | non-compliant (V2-DR-16) | placeholder |
| `NUMBERS.md` H6c / H6d | "protoflight 7.87"; 924 Hz | 7.87 labelled as the MPE + 3 dB component, protoflight 8.19; 925 Hz | baseline grid; plan value superseded |
| Ch 3 | note explaining 924 vs 925 Hz | note removed | no longer needed |
| `NUMBERS_ch11.md`, `NUMBERS_appendices.md` | 924 Hz note; 7.87 change line | updated | as above |
| Appendix A §A.2 | "change six of them", 7.87 bullet | "five", bullet removed | Chapter 5 now carries 8.19 |
| `NUMBERS.md` H3e | −0.25 W only | notes Chapter 8's −0.44 W and −4.76 W | later chapter refinement |

No script was found to be wrong in its physics; no dependent number had to change.

## 3. Independent recomputations

Reviewer script, different routes from the authors' (31 checks; all agree after the two noted reconciliations).

| Quantity | Book | Reviewer | Route |
|---|---|---|---|
| MPE grms | 5.57 | 5.568 | 400 001-point linear-grid trapezoid (authors: closed-form log-log) |
| GEVS workmanship grms | 6.78 | 6.784 | same |
| Protoflight envelope | 8.19 | 8.189 | numerical max(2·MPE, GEVS) |
| Worst shortfall | −4.43 dB, 925 Hz | −4.433 dB at 925.0 Hz | dense linear grid |
| MEOP | 24.86 bar | 24.86 | direct gas/liquid volume balance |
| N₂ stored energy | 863 J | 862.5 J | numerical ∫p dV along the isentrope (see note) |
| Proof / burst | 37.3 / 49.7 bar | 37.29 / 49.72 | factors |
| SMA | 6 871.9 km | 6 872.0 | Kepler from n |
| Ranges at 30 min, 1.5 m/s | 4 962 / 4 015 / 1 234 m | 4 961 / 4 015 / 1 234 | nonlinear two-body, own fixed-step RK4 (authors: CW and scipy) |
| Drift per orbit; period change | 25.5 km; 2.23 s/(m/s) | 25.51; 2.233 | 6πΔv/n; 3T/v |
| Hohmann 400→513 km; plane change | 63.1; 5 918 m/s | 63.13; 5 918 | vis-viva |
| 10 km altitude correction | 5.52 m/s | 5.524 | vis-viva |
| J2 node rate at 513 km | 0.9776 °/day | 0.9776 | secular formula |
| UV level; endurance | 45.8 %; 4.75 h | 45.83 %; 4.749 h | voltage interpolation; energy |
| 60-day drain; final charge | 2.8 %; 92.8 % | 2.80 %; 92.80 % | month = 30.44 d |
| 10 mA clock over 60 d | 415 % | 414.7 % | charge |
| Mean projected cell area | 0.0495 m² | 0.04946 m² | Monte Carlo, 400 000 directions |
| Array constant K; tumbling generation | 291.2 W/m²; 9.05 W | 291.2; 9.045 | product of losses; K·A/4·(1−0.372) |
| Nodal period | 94.55 min | 94.55 | Brouwer n₀″ (un-Kozai) plus first-order J2 secular rates (authors: SGP4 node crossings) |
| First RF; shortfall | 31.67; 13.33 min | 31.67; 13.33 | timeline sum |

Notes. (a) Stored energy: the book's 863 J is the conventional isentropic-expansion energy $pV/(\gamma-1)[1-(p_a/p)^{(\gamma-1)/\gamma}]$, the gross work of the expanding gas. The work net of the atmosphere pushed aside is 655 J. The book's choice is the standard range-safety definition and is conservative; no change. (b) Nodal period: first-order J2 rates applied to the TLE (Kozai) mean motion give 94.61 min; converting to Brouwer's mean motion first, as SGP4 does, gives 94.55 min, confirming Chapter 14.

## 4. Consistency

- **Configuration values** checked against `sim/configs/eosat1/`: masses and tank (`prop.yaml`), battery 100 Wh, 28.8 V, 24.0–33.6 V, charge efficiency 0.94, UV 28.4 V (`eps.yaml`, `simulation.yaml`), S-band 2 025 / 2 200 MHz, EIRP 3 dBW at 2 W plus 3 dBi, beacon 1.0 W at 1.8 W DC (`ttc.yaml`), timer 1 800 s, 90 % SoC (`simulation.yaml`), B-dot sweep 4 322 s (`aocs.yaml`), orbit 513 km, 97.39°, TLE (`orbit.yaml`, `mission.yaml`), envelope 100 × 226 × 366 mm (`geometry.yaml`). Series baseline: 5.57 / 8.19 grms, 10 g / 17 g, EXOpod Nova 6UXL, 3-year life, 505.8 km WGS-84 mean altitude (Ch 14). All agree.
- **Figure numbering.** Chapters 3, 4 and 14 numbered figures out of order of appearance. Renumbered and files/scripts renamed: Ch 3 shock 3.3→3.1, ASD 3.1→3.2, margin 3.2→3.3; Ch 4 CG box 4.2→4.1, envelope 4.1→4.2; Ch 14 liability 14.2→14.1, timeline 14.1→14.2. No other file referred to the old numbers.
- **References to figures and tables.** 47 figures and tables were never referred to in the text or first referred to well after they appear; a reference was added to each (one sentence or clause, before the item). Remaining: Figure 9.1 is first referred to four lines after its caption (accepted). Every figure file exists and every file in `figures/out/` is used (33).
- **Captions.** Every figure is `![Figure N.M](figures/out/…)` followed by `**Figure N.M** — …`; every table has a `**Table N.M** — …` caption directly before it. Captions added to the summary tables of Chapters 5–8 (Tables 5.4, 6.3, 7.5, 8.3) and to the glossary (Table E.1).
- **Section references.** All internal § and "section" references resolve; the 38 unresolved hits are clause numbers of external documents.
- **Chapter form made uniform.** Chapters 1–4 titles in title case like Chapters 5–14; "N.x Summary" made "Summary" as in Chapters 5–14; reference lists added to Chapters 1–4 (generated from `SOURCES.md`; every chapter's list now matches its citations exactly, NEWMAN22 listed as further reading in Ch 13); problems in Chapters 5–8 and 12–14 renumbered from "1." to "**N.1**" with answers "N.1" as in the other chapters.
- **Assumption and extension IDs**: A2, A3, A5, A6-x, A8-x, X1–X10 and the chapter amendments are used consistently; merged into `EOSAT1_EXTENSIONS.md`.

## 5. Findings

- Applied the final identifiers of Appendix F (Table F.2) simultaneously across Chapters 1–11, the per-chapter NUMBERS/EXTENSIONS files, scripts and figure scripts (the mapping is a permutation, e.g. 01↔02, 03↔04, so it was applied in one pass). The table in F.3 already covered 31–37, 51, 61, 71, 81 and 82; nothing was missing from it. "(provisional number)" tags removed.
- The first-RF non-compliance (V2-DR-16) was unnumbered in Chapters 10 and 11 and mislabelled in the Chapter 2 script; it is now numbered in Chapters 2, 5, 10, 11 and 13 and the appendices.
- Text and register now agree in both directions: every V2-DR-nn in the chapters is in Table F.1 and every register entry (01–19) appears in its stated chapter(s). No duplicate findings remain (the earlier Ch 12 drain finding and the Ch 13 missed-pass finding were already folded into V2-DR-09 and V2-DR-10).
- `CHANGES.md` keeps the dated drafting logs with their provisional numbers, each annotated with its final number in brackets; F.3 text updated to say so.

## 6. Merges and plan

- `NUMBERS.md`: headline table updated (H3e, H6c, H6d), then all 15 per-chapter logs appended by chapter, headings demoted.
- `SOURCES.md`: section I adds CFR173185 and the Chapter 8 and Chapter 14 clause notes; section J records this review.
- `EOSAT1_EXTENSIONS.md`: chapter amendments (X2 refinement, X2a, X4 note, X5a, X5 clarification, X8b, A8-x, X12-x, X13-x) appended.
- `CHANGES.md`: all chapter and appendix logs appended; this review's entry added.
- `PLAN.md` rewritten to the chapters as written (titles, sections, figures, scripts, findings per chapter, appendices A–F, deviations), keeping purpose, interfaces and open questions. `TOOLS.md` given a status note (launchkit not built, `levels` superseded by `testlevels`, script names).
- Per-chapter files left in place.

## 7. Sources

- Script match of every bracketed key in the chapters against `SOURCES.md`: 49 keys cited, all present and verified by the drafters' WebFetch of 2026-12-01; none from the pending list. MASSE15 is listed but not cited (marked).
- Re-verified by the reviewer (WebFetch, 2026-12-03): **E3202** (Rev.1 page: superseded by Rev.2 of 15 October 2025; scope text read) and **NEWMAN22** (title, author, session, date).
- **Removed content:** Chapter 9 attributed leak-before-burst and safe-life fracture-control content to E3202; the scope text does not show it, so the sentence now cites only the scope.
- **Could not re-verify:** CFR173185 (eCFR) and SXRPUG (PDF): the reviewer's fetches were blocked by the session's permission prompt. Both rest on the drafters' checks; no citation was removed.
- Chapter 7's paraphrase of the ECSS-Q-ST-40C severity categories (flagged by its drafter as written from memory) was corrected: "loss of mission" removed from the safety "critical" category, where it does not belong (it is a dependability consequence), and the catastrophic/critical lists brought into line with the standard's structure. The wording has not been checked against the standard's text in this session.

## 8. House style

Scripted scan of all chapters (prose lines, excluding headings, captions, tables, source lines and display maths).

| Check | Hits | Fixed |
|---|---|---|
| Announced counts ("Two features…", "Three kinds of date…", "Four cases bound…") | 10 | 10 (Ch 2, 3, 8, 9 ×2, 10 ×3, App B, App C) |
| Reversal frames | 7 | 2 rewritten (Ch 7 high-power RF, Ch 10 timer); 5 judged concessive or literal ("compliant, not compliant"), kept |
| Summary closers | 1 | 1 (Ch 12 "That is why…") |
| Label-colon reveals | 0 | — |
| Stock words | 1 ("journey", literal shipping) | kept |
| Em dashes in prose | 7 in 82 700 words (0.08 per 1 000) | below target |
| UK spelling | "containerized" ×9 outside quotes; "Canisterised" in the glossary | "containerised" (guide's term kept inside quotation marks); "Canisterized" (product-class name) |

Also removed: three colon lead-ins to tables ("For EOSAT-1:", "Its contents for EOSAT-1:", "The close-out checklist for EOSAT-1:") in favour of table references.

## 9. Technical review

Read as an examiner: the random-vibration arithmetic (Table 3.2 re-integrated segment by segment; transmissibility in Miles' equation; notching argument), the CW solution and its stated features (ellipse proportions, secular drift, half-period plane crossing), the MEOP model and its sensitivity derivative, the stored-energy bounds, the flat-spin areas and break-even area (Chapter 8), the clock-drain and recharge arithmetic (Chapters 10 and 12), the tip-off bound (Chapter 4, checked against a rectangular-box inertia), the price arithmetic (Chapter 1) and the nodal-period argument (Chapter 14). Corrections made: the ECSS safety severity paraphrase (Ch 7) and the E3202 content claim (Ch 9). No error was found in the derivations or worked examples. Every chapter has problems with answers (8–10 each). Front matter, back matter (About, Licence, AI statement, Colophon) and Appendices A–F exist and agree with the chapters; the AI statement now mentions the independent review.

## 10. Open items for the author

1. Rule on the 19 findings of Appendix F and the eight open questions in `PLAN.md` (reference launch, mass waiver, RF timer X8/X8b, separation sequence X9, pressurant and hot case X3, launch SoC 90 % vs 95 %, jurisdiction, prices).
2. Re-open SXRPUG v11 and the eCFR §173.185 page before publication (reviewer's fetches blocked); check Chapter 7's ECSS-Q-ST-40C severity wording against the standard's table.
3. Air-transport state-of-charge limits for lithium-ion shipments remain unverified (Chapters 8 and 12 say so).
4. Within Chapter 4, V2-DR-05 appears before V2-DR-04; renumbering them would also change Appendices B and F. Left as is.
5. Answers are inline (italic) in Chapters 1–4 and in an Answers subsection in Chapters 5–14; both work, the author may prefer one.
6. Chapter 1 uses r = R_E + 513 km for its Hohmann and node-rate examples while Chapter 13 uses the TLE semi-major axis (6 871.9 km, 493.8 km above the equatorial radius). Both follow the series baseline (513 km as configured; D3 owns the explanation), but a sentence in Chapter 1 pointing to Chapter 14's 505.8 km discussion would help a careful reader.
7. `TOOLS.md` section 3 still lists the planned script names (status note added).
