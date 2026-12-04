# S4 Chapter 7 — Changes log

## 2026-12-01 — First drafting pass (agent, chapters 5–8 batch)

- Wrote `chapters/07_deterministic_determination.md` (about 5 300 words): TRIAD with its covariance derived and checked by Monte Carlo, Wahba's problem (q-method, QUEST, SVD), loss as a chi-square consistency test, Fisher-information covariance, three worked examples (coarse path in COARSE_SUN, gate rejections over a day, dual-tracker fusion), relative alignment of two trackers, cant trade, a line-by-line reading of the coarse path; 3 figures, 5 tables, 6 problems with answers.
- Script `analysis/ch07_vector_methods.py` implements TRIAD (via smo_common), q-method, QUEST and SVD itself (the planned T3 tool does not exist yet; TOOL_MAP has no attitude-estimation package); figures `fig_S4_07_{1,2,3}_*.py`. Numbers in `analysis/NUMBERS_ch07.md`.
- Finding for the text (no DR): the simulator's TRIAD gate (|s×B| > 0.17) never trips in EOSAT-1's 10:00 orbit (min separation 19.1°); it would trip 4.44 % of sunlit time at 12:00 LTAN. The estimator uses only the selected tracker; optimal fusion of both would cut the worst-axis NEA error from 40″ to 10.4″ (design option, recorded for Chapter 12/13).
- Plan deviation: chapter shorter than the plan's 6 500 words but inside the 5 000–9 000 range of the task.
