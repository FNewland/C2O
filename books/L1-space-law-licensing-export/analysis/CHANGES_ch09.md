# L1 — Changes, Chapter 9 drafting pass (2026-12-01 to 2026-12-03)

Written: `chapters/09_launch_licensing_national_regimes.md` (≈8 400 words); `analysis/ch09_regimes.py` (+ json); `analysis/NUMBERS_ch09.md`; `analysis/SOURCES_ch09.md` (UK-SIA-IND-25, US-15CFR960, EPRS-EUSPACEACT); figures `fig_L1_09_1_c28_timeline` and `fig_L1_09_2_regime_matrix` (scripts in `figures/scripts/`, PNG 200 dpi in `figures/out/`).

Primary texts re-read on 2026-12-01: 47 CFR §25.122 and §25.283 (eCFR API), 14 CFR §450.43, TC-LAUNCH-REQ v0.4, LOP-C28, UK-CAA-CAP2602, UK-CAA-INS, SIA ss. 3, 12, 34–36, OSA ss. 1, 10, Space Industry (Indemnities) Act 2025, 15 CFR §§960.4, 960.6, EPRS briefing on the EU Space Act.

Plan deviations:
- Figure order swapped from PLAN (9.1 is the Bill C-28 timeline, 9.2 the regime matrix), so the figures appear in text order.
- FR-LOS (French space operations act) not described: not verified. US-FAA-440 replaced by verified key US-14CFR440 (SOURCES_ch10.md). US-51USC not used.
- Added a documented jurisdiction trade (Table 9.3) and a launch-provider evidence package table (Table 9.4).
- The plan's "€60 m baseline" applies under the OSA only; text says so.

Design-review finding (provisional number):
- **L1-DR-09** — With the configured disposal, EOSAT-1's total in-orbit lifetime at solar minimum is 6.23 yr (2-yr active phase) / 7.23 yr (3-yr design life), and its screening casualty expectation is 3.239 × 10⁻⁵ (non-zero): it would not qualify for the FCC streamlined process (§25.122(c)(2), (c)(8)). Meets every rule binding it in Canada. Options: accept and record; lower disposal perigee to 385.3 km (35.65 m/s, Ch 12) for a 4.0-yr residual; design for demise. Recommendation: accept, keep open in the register (C-15).

Open for the editor: the EU Space Act status is as of the EPRS briefing (September 2025); later progress not verified. NOAA tier reasoning for EOSAT-1 (Tier 1) is the book's own, needs named comparators.
