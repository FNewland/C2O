# CHANGES — Chapter 16 (Lessons from Documented Failures)

## 2026-12-01 — first draft (agent D2d)
- Wrote `chapters/16_lessons_failures.md` (about 5 200 words): §16.1–16.8 per PLAN; MCO, MPIAT, Genesis, Columbia, Hitomi, MarCO; worked example 16A (cause→process→check, 14 causes × 7 processes) with two checks run on the EOSAT-1 configuration; Table 16.2 reads D2's own findings against the six cases; 8 problems with answers.
- Script `analysis/ch16_lessons.py` (cause matrix; unit audit of subsystems/*.yaml; telecommand criticality audit); results `ch16_results.json`, `NUMBERS_ch16.md`.
- Figure `fig_d2_16_1_causes`.
- Finding **D2-DR-19** (final; provisional D2-DR-17): 57 of 458 non-identifier numeric keys without machine-readable unit. The telecommand audit reproduces D2-DR-18 (Chapter 14).
- Unresolved: the MarCO paper's full text could not be retrieved (WebFetch and direct download refused); the chapter cites only the title and authors and leaves the lessons to Problem 16.5. Next pass: read the PDF and summarise two lessons.
- Causes are paraphrased from the reports as listed in SOURCES.md; the unit-audit heuristic is approximate and says so.
