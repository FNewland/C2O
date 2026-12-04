# S7 — Integrating review

Reviewer and integrating editor, 2026-12-03. The reviewer drafted none of the chapters. Helper scripts written for this review are in `_review/` (inside the volume): `runall.sh` (clean-shell rerun), `numcheck.py` (number sampling), `indep.py` (independent recomputations), `xref.py` and `secref.py` (figure, table, section and equation references), `srccheck.py` (citation keys against SOURCES.md), `style.py` (house-style scan). Rerun any of them with `python3 _review/<name>.py` (`-v` lists the hits).

## 1. Scripts rerun

All 83 scripts (34 in `analysis/`, 49 figure scripts in `figures/scripts/`) were run by `_review/runall.sh` from a clean environment (`env -i`, only `HOME`, `PATH`, `MPLBACKEND=Agg`). **83 pass, 0 fail** (log `_review/runlog.txt`; slowest `ch13_wd_formal.py`, 48 s). Every JSON output in `analysis/` was byte-identical to the drafted version, so no number moved.

Scripts that wrote outside the volume, now fixed:

| Script | Was | Now |
|---|---|---|
| `analysis/ch06_pus_core.py` | `SMO_DUMP_DIR=/tmp/s7_ch06_dumps` | `analysis/_dumps/ch06` |
| `analysis/ch08_autonomy.py` | `SMO_DUMP_DIR=/tmp/s7_ch08_dumps` | `analysis/_dumps/ch08` |
| `analysis/ch12_reference_check.py` | two `tempfile.TemporaryDirectory()` in `/tmp` for the GHDL runs | `TemporaryDirectory(dir=analysis/_ghdl_work)` |

No script writes to `sim/`, `tools/`, `books/kit/` or another volume (checked by listing files newer than the run under the repository).

## 2. Numbers

**Scripted sample.** `numcheck.py` takes every numeric token in the value column of the 16 `NUMBERS_chNN.md` logs (583 tokens) and checks that it appears in the chapter text and in that chapter's JSON output (tolerance of the last printed digit). Results: all headline values present in both. The tokens flagged were formatting differences (thin-space thousands, scientific notation in JSON, `%` against fractions) or numbers logged for problems and checks and not printed in the text (for example the seed-by-seed test counts of Ch. 13); each flag was looked at by hand and none was a real mismatch.

**Headline results across chapters** (grep over all chapters for each value and its variants): H1a 1755.4 bit/s, H1b 847.7 bit/s, H1c 2021.8 bit/s (2028.1 with ASM), LOW duty 12.64 %, SAFE 202.2 %, H2 2.17 h, drift 1.037 / 2.074 / 43.2 s/day, CUC 15.259 µs and roll-over 2136-02-07, 1024 MEM_LOADs, 626-octet CLTU, 1282 s image upload, watchdog 30 s, SEU 12.96/day, 94.49 min period, 80 MHz, 256 MB, 220 TCs in 14 TC services (15 PUS services with S1), 120 S8 functions. All consistent with each other, with `NUMBERS.md` and with `sim/configs/eosat1/` (service counts and HK packet sizes re-read from `tc_catalog.yaml` and `hk_structures.yaml` by the reviewer).

**Mismatches fixed.**

1. Ch. 1 §1.4.3 and Ch. 4 problem 4.5 gave the image upload as 2.49 passes of a 514 s pass (the `ttc.yaml` comment value). Ch. 10, 11 and 16 compute the longest pass with the propagator, 570 s. Ch. 1 and Ch. 4 now say 2.25 passes of 570 s; NUMBERS H4c, the H4c assumption note and `NUMBERS_ch01.md` updated.
2. NUMBERS H2 inputs quoted 2.3083 packet/s; the sum of 1/interval over the 11 SIDs is 2.3000 exactly (the endurance 2.17 h was already computed with 2.3). Corrected.
3. NUMBERS H1b said no further SID fits the SAFE rung; S7-DR-09 shows SID 3 does (boot set plus SID 3 at 98.7 % of the rung, recomputed). H1b and H1c notes corrected (H1c omits the ASM; 2028.1 bit/s with it).

## 3. Independent recomputations

`_review/indep.py`, each by a route different from the author's script:

| # | Result | Author | Reviewer route | Reviewer value |
|---|---|---|---|---|
| 1 | H1a HK generation | 1755.4 bit/s | `struct.calcsize` of each structure's concatenated pack format + 19 octets | 1755.4 |
| 2 | H1b boot set | 847.7 bit/s | same, SIDs 1 and 11 | 847.7 |
| 3 | H1c channel rate | 2021.8 bit/s | frames per second × (1115 + 32 × 1115/223) octets, instead of the ratio | 2021.8 |
| 4 | LOW / SAFE duty | 12.64 % / 202.2 % | from 3 | 12.64 / 202.2 |
| 5 | H2 store endurance | 2.17 h | 18 000 / Σ(1/interval) | 2.174 |
| 6 | Drift nominal / +3σ / failed | 1.037 / 2.074 / 43.2 s/day | ppm × 86 400 | same |
| 7 | CUC roll-over | 2136-02-07 | `datetime` arithmetic from 2000-01-01T12:00 + 2³² s | 2136-02-07 |
| 8 | MEM_LOAD CLTU, image upload | 626 octets, 1282 s | codeblock count of a 535-octet frame | 626, 1282.0 s |
| 9 | RTA of E-3 set | 70 / 190 / 490 ms | 1 ms discrete-event simulation over the hyperperiod | 70 / 190 / 490 |
| 10 | Uncorrectable EDAC words/year (1/day, 20 min) | 7.56 × 10⁻⁸ | exact Poisson with `expm1` | 7.559 × 10⁻⁸ |
| 11 | Coupon-collector tests for 126 bins, p = 0.5/126 | 1365 | Monte Carlo, 400 runs | 1339 (±16 s.e.; within 1.7 s.e.) |
| 12 | False triggers/day, p = 0.02, R = 1 / 5 | 1690 / 2.71 × 10⁻⁴ | 86 400 p^R (1−p) | 1693 / 2.71 × 10⁻⁴ |
| 13 | CADU time at HIGH | 79.94 ms | 10 232 bit / 128 kbit/s | 79.94 |
| 14 | Liu–Layland n = 2 and limit | 0.828, 0.6931 | 2(√2−1), ln 2 | 0.8284, 0.6931 |

Also checked by hand: the two-task RM bound derivation of §3.3.2 (both cases, derivative, minimum); P14.3 correlated N-version formula (exchangeable chain rule, 2.0 × 10⁻⁴); the EDAC scrub-period inversion (1470 h) and the √N scaling of P10.5; the TMR no-refresh value of P13.4; the CCSDS short randomiser recurrence against Listing 12.3; the SDLS CLTU of P16.5 (58 octets, 9.6 s/day). No error found.

## 4. Consistency and cross-references

- Figures: 49, every file referenced exists, every PNG in `figures/out/` is used, all captions in the `**Figure N.M** — ` form.
- Tables: 95. Added in-text first references for 26 figures and tables that were never cited in prose (Figures 1.1, 5.3, 6.1, 6.2, 8.3, 9.2, 9.3, 14.1, 15.2; Tables 1.1, 1.7, 5.5, 6.3, 7.3, 8.4, 13.1, 13.3, 14.1, 14.2, 14.3, 15.1, 15.2, 15.4, 16.1, 16.2, 16.4). Fixed order of first reference in Ch. 1 (Table 1.3 cited in §1.1 now points to §1.3.3) and Ch. 5 (early citations of Tables 5.5 and 5.6 now point to §5.6.4 and §5.7). `xref.py` now reports no numbering, order or dangling-reference error in Chapters 1–16. Appendix tables are reference tables and are not cited one by one.
- Section references (`§N.M`) all resolve; an ambiguous `(§3.2.3)` in Ch. 13 now names CCSDS 231.0-B-4. The book uses no numbered equations.
- Headings harmonised: "Learning objectives" → "Learning outcomes" (8 chapters); "### Answers…" → "## Answers" (8 chapters); Ch. 5–8 titles put in title case like the others.
- Extensions: Ch. 5's provisional X-ch05-1/2 numbered E-10 and E-11 in the text and in `EOSAT1_EXTENSIONS.md`.

## 5. Findings

Table F.2's mapping applied to Chapters 5–12 (26 provisional numbers, for example S7-DR-31 → S7-DR-22, S7-DR-33 → S7-DR-03, S7-DR-51 and -38 → S7-DR-05). Chapters 1–4, 13, 14, 16, front matter and appendices B, C already used final numbers. "(provisional number(s))" removed from 8 finding boxes and table captions. No duplicate mention after merging. Register check: all 31 findings in Table F.1 appear in a chapter and every ID in a chapter is in F.1; evidence columns extended for S7-DR-04 (Ch. 11), -06 (Ch. 6), -13 (Ch. 8), -16 (Ch. 14), -21 (Ch. 9), -27 (Ch. 16).

## 6. Merges and plan

Appended under a marked "merged" heading, by chapter: 16 `NUMBERS_ch*.md` → `NUMBERS.md`; `SOURCES_ch07.md` → `SOURCES.md`; 5 `EXTENSIONS_ch*.md` → `EOSAT1_EXTENSIONS.md`; 16 `CHANGES_ch*.md` → `CHANGES.md` (finding IDs in final form). Per-chapter files left in place. `PLAN.md` gains an "As written" section (file, title, words, figures, tables, scripts, findings per chapter; sections as written; nine deviations), Appendix F in the structure table and appendix list, and an updated status line.

## 7. Sources

66 keys cited, all present in `SOURCES.md`. Twelve cited entries were status R (carried from other volumes, not re-fetched):

- Fetched and confirmed (ecss.nl pages): ECSS-PUS, ECSS-E-70-11, ECSS-E-70-31 (date 31 July 2008 added), ECSS-E-10-02.
- Confirmed by web search (direct fetch of ccsds.org PDFs was blocked by the permission system, so not retried): CCSDS-232.1, CCSDS-732 (URL updated to the 2025/10 upload path found), GOLD, NASA-FM-HB, MCO, OPSSAT, SOHO. Marked "S" in SOURCES.md with what was seen.
- **Replaced:** CCSDS-660 (CCSDS 660.0-B-2, XTCE) could not be confirmed by two searches. Replaced in Ch. 2, Ch. 6 and the glossary by XTCE-OMG, the OMG XTCE 1.2 specification (confirmed by search; no year given because none was confirmed).

No content is drawn from closed sources: LL73 and DO-178C/MISRA appear only as further reading or context.

## 8. House style

`style.py` over Chapters 0–99 (100 751 words outside headings, captions, tables and code):

- Em dashes: 22, 0.22 per 1 000 words (target ≈ 1).
- Announced counts: 14 hits, 11 rewritten (Ch. 1, 2, 9 ×2, 9 §9.8, 10, 11 ×2, 12 ×2, 15); 3 kept as plain facts ("Five rules are now armed…", "Two rules qualify…", a problem statement).
- Reversal frames ", not …": 3 in the draft, 2 introduced in review answers; all 5 rewritten. No "not … but" or "is not … it is" frame found.
- Summary closer: 1 ("This is how…", Ch. 10) rewritten. No label-colon reveals.
- Stock words: 2 kept, both deliberate (a quoted bad requirement in Problem 1.2; "silently" in its literal sense for Verilog width mismatch).
- UK spelling: one "serialized" corrected (Appendix A); "utilization" occurs only in the ECSS title.
- Figure and table caption format: no deviation found.

## 9. Technical corrections and subject review

- **Answers added** where problems had none or only "Open answer.": Ch. 9 problems 1, 5, 6, 10; Ch. 10 4, 6; Ch. 11 3, 4, 6; Ch. 12 2, 3, 6, 7; 14.6, 15.4, 16.3, 16.4 (17 answers or outlines). Front matter now says "problems with answers or answer outlines".
- Pass length and H1b/H2 corrections of §2 above.
- Derivations read as an examiner: RM bound (§3.3.2), RTA, EDAC double-upset (§10.6.3, WE10.4), N-version voting (P14.3), TMR (P13.4), randomiser (Listing 12.3), SDLS overheads (Ch. 16). Steps are complete and correct; worked examples state inputs, method, result and check.
- Front matter (title page, How to Use This Book, Using This Book with the C2O Tools, conventions), back matter (About, Licence, AI statement, Colophon) and Appendices A–F exist and agree with the chapters (six labs, six appendices, tools not built, simulator GPL-3.0).

## 10. Open items for the author

1. CCSDS-232.1 and CCSDS-732 were confirmed only through search results; open the PDFs once to re-read issue and date. GOLD Rev. I approval date (19 August 2025) was not re-read.
2. Decide whether to cite CCSDS 660.0-B-2 again if it can be confirmed, or keep OMG XTCE 1.2.
3. Worked-example headings use three styles (blockquote "Worked example N.M." in Ch. 1–4; "### … Worked example WEN.M" in Ch. 5–9, 14; bold paragraph in Ch. 10). Choose one for typesetting.
4. The extensions E-10 and E-11 (TC link layer, CLCW in every frame) are new and need series-editor reconciliation with S8 and O2.
5. Figures were regenerated and checked to exist, not inspected visually in this review.
6. Answer outlines added for open design problems are the reviewer's; check that they match the intended teaching point.
