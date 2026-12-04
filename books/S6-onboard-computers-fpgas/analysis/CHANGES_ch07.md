# S6 Chapter 7 — change log

## 2026-12-01 — First draft
- Wrote `chapters/07_radiation_and_electronics.md` (≈ 5 500 words): environment at 513 km SSO, TID/DD, SEE mechanisms and taxonomy, Weibull and rate integrals, RDM and RHA; 2 worked examples, 4 figures, 8 problems.
- Script `ch07_radiation.py` (PLAN's `07_tid_margin` and `07_seu_rate` merged), `ch07_problems.py`. Environment products read from D3's analysis folder (dose–depth, sector dose, LET spectra, along-track series); D3's SDRAM GCR rate reproduced as the implementation check.
- **Plan deviations.** (1) PLAN's interim 2-yr D1 dose replaced by D3's 3-yr AP-8/AE-8/ESP dose–depth (series baseline: 3-yr sizing case; shielding cases 1/2.5/4 mm). (2) F7.1 drawn from D3's along-track IRBEM series instead of a SPENVIS map; F7.2 from D3's dose–depth. (3) `tools/seu-scrub` does not exist; own rate integral (thin-RPP, as D3) used. (4) Proton SEU rate for the GR712RC not computed (no proton data in [Sturesson-2011]); stated in text.
- **Design-review finding.** S6-DR-26 E4 interim ≥ 12 krad(Si) is below RDM 2 × 6.82 krad(Si) = 13.6 krad(Si); proposed ≥ 14 krad(Si) (EXTENSIONS_ch07.md).
- **Cross-volume note for D3.** D3 reports SEL P(≥1 in 2 yr) = 4.65 % from `sel_rate_per_day_LIS` 6.19e-5/day; that rate × 730.5 days gives 4.42 %. Small inconsistency in D3's output (perhaps a different day count); S6 quotes no 2-yr SEL value in the text. Also: D3's per-bit rates are per data bit (2³¹); S6 scales by 39/32 when comparing with the simulator, which brings the quiet LIS rate to 13.0/day against the simulator's 12.96/day.
