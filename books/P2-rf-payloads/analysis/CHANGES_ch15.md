# P2 Chapter 15 — changes log

## 2026-12-03 — first draft (agent P2d)

- Wrote `chapters/15_operating_rf_payloads.md` (≈6400 words): sections 15.1–15.8; WE15.1 day plan (SGP4, five
  stations, HIGH ≥10°), WE15.2 commissioning card in the O1 procedure format, WE15.3 housekeeping list and limits;
  trending, contingency cards, latency, licences and data policy, hand-over; 8 problems with answers.
- Script `ch15_day_plan.py` (+ JSON, NPZ); `NUMBERS_ch15.md`. Figures 15.1 day timeline, 15.2 mode diagram.
- Headline: receive north of 45° N = 25 % duty, 12.0 MB/day, 6.1 % of HIGH (48.9 % with 20 images; 67 % with continuous
  AIS), 1.58 W orbit-average, median latency 1.5 min (p95 43.5, max 81.2 min).
- Plan deviations: `smo_planner` not imported (GPL); its budget tracker reimplemented. Regions of interest simplified to a
  latitude band (no coastline data offline). Proposed SID 13, `RFP_` commands, new line index and limits recorded in
  `EXTENSIONS_ch15.md`.
- No new finding; no new sources.

## 2026-12-03 — volume close-out (agent P2d, last agent of the volume)

- Waited for chapters 1–12; read all CHANGES/NUMBERS/EXTENSIONS files.
- Wrote `chapters/00_front_matter.md` (title page, preface, "Using this book with the C2O tools"),
  `99_back_matter.md` (About, Licence, AI acknowledgement, Colophon, adapted from O1), appendices
  `91_appendix_a_noise_decibels.md`, `92_appendix_b_signal_formats.md`, `93_appendix_c_tools_validation.md`,
  `94_appendix_d_sdr_labs.md`, `95_appendix_e_glossary.md`, and **`96_appendix_f_design_review_findings.md`** (register).
  Script `app_reference_tables.py` for Appendices A–B.
- Plan deviations: Appendix C retitled: `tools/rfpayload` and `tools/geoloc` do not exist and TOOL_MAP assigns the work to
  T14 `sclink` (S8) with a P2 module; Appendix C documents the scripts as reference implementation and lists 29
  validation cases. Appendix F (findings register) added beyond PLAN's A–E. Appendix B adds message 18; AIS field tables
  are summaries checked only for internal bit sums (ITU-M1371 PDF could not be fetched to re-verify field names).
- **Findings renumbered (final IDs).** P2-DR-01…05 unchanged; P2-DR-51 → **P2-DR-06** (Ch. 5), P2-DR-61 → **P2-DR-07**
  (Ch. 6), P2-DR-62 → **P2-DR-08** (Ch. 6); new **P2-DR-09**, **P2-DR-10** (Ch. 14). Chapters 5 and 6 still carry the
  provisional numbers in their text: the editor should replace them (not edited here; files owned by another agent).
- Editor notes: chapter titles of 5–8 are in sentence case, 1–4 and 9–15 in title case; NUMBERS.md H5 HIGH figure and
  assumption A3 to be updated (P2-DR-06; A3 closed by WE14.3); PLAN.md open questions unchanged.
