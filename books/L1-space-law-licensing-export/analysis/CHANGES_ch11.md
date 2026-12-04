# L1 — Changes, Chapter 11 drafting pass (2026-12-01 to 2026-12-03)

Written: `chapters/11_university_compliance.md` (≈6 600 words); `analysis/ch11_compliance.py` (+ `ch11_compliance.json`, `ch11_register.csv`); `analysis/NUMBERS_ch11.md`; `analysis/EXTENSIONS_ch11.md` (X11-1 team composition, proposed); figures `fig_L1_11_1_raci`, `fig_L1_11_2_release_review`.

Primary texts read 2026-12-01: ECL Guide (January 2026) General Technology Note, General Software Note and the definitions of "in the public domain" and "basic scientific research" (PDF downloaded); EAR §§734.7, 734.8, 734.13, 762.6; ITAR §§120.34, 126.5 (eCFR API).

Plan deviations:
- `tools/compliance` does not exist in `tools/` (checked); `ch11_compliance.py` stands in for `c2o-compliance register` and says so.
- UNI-EXPORT and SSC-PAPERS (T) not cited; the chapter describes the university offices generically. Controlled Goods Regulations not verified; the chapter says so and treats CGP registration as a written determination (C-04).
- The 26-item register is the university-process subset; gates aligned with Chapter 14's 44-item register (API at PDR, operational licence at ORR).
- Retention dates use Chapter 8's shipment date (2026-07-06) and Chapter 13's re-entry date (2032-11-25).

Design-review finding (provisional number):
- **L1-DR-11** — The simulator repository has no recorded export review: no written decision that EOSAT-1's configurations contain no unpublished controlled technology, no rule for what may be merged into the public repository. Options: one-time ECO review plus release review per configuration merge; private-by-default configurations; rely on the publication release only. Recommendation: option 1 (PLAN Q7). Register item C-08.
