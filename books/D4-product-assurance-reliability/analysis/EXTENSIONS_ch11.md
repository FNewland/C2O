# D4 — EOSAT-1 extensions, Chapter 11 pass

- **X9 (shielding for RHA) — superseded.** The series baseline register (`books/kit/EOSAT1_SERIES_BASELINE.md`, "Radiation shielding for RHA") fixes 2.5 mm Al-equivalent minimum around the avionics (D3 X-1) with sensitivity at 1, 2.5 and 4 mm; it overrides the planning-pass X9 value of 2 mm. Chapter 11 uses 2.5 mm throughout. **Proposed edit for the editor:** change X9 in `EOSAT1_EXTENSIONS.md` to "2.5 mm per series baseline (D3 X-1); D4 sensitivity 1, 2.5, 4 mm" and update PLAN.md Ch. 11 accordingly.
- **Dose bracket (interim, not an extension):** 3-year TID behind 2.5 mm between 5.4 krad(Si) (SpaceCDF screening) and 16.71 krad(Si) (STEINER2025 800 km polar, upper bound), pending D3's dose–depth calculation.
- **Assumptions A11-1 to A11-3** (SEL case, SEC-DED model, SEFI intervals) in NUMBERS_ch11.md; none is a configuration value.
