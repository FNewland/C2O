# L1 Chapter 5 — Changes

Pass of 2026-12-01 to 2026-12-03 (drafting agent for Chapters 5–8). Read: DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 Ch 10 and Ch 19, configs (mission, orbit, ttc, payload, prop, aocs, eps, simulation, planning/ground_stations, tc_catalog, EOL procedures, separation scenario), sim/docs/LINK_BUDGET_AND_RATES.md §9. Skills loaded: systems-engineering, aerospace-phd-space-uk, aerospace-finalyear-space-uk (requirements-eng reference read). No tools/compliance package exists; all numbers come from the chapter scripts. No new EOSAT-1 extensions: E-1, E-2, E-3, E-5 used as proposed; no EXTENSIONS_chNN file was needed. No files outside the volume edited; no commits.

Written: `chapters/05_filing_licensing_space_station.md` (≈7 860 words); `analysis/ch05_filing.py` (+ json); `NUMBERS_ch05.md`; `SOURCES_ch05.md`; figures `fig_L1_05_1_itu_flow`, `fig_L1_05_2_calendar` (scripts in figures/scripts, PNG 200 dpi in figures/out).

Findings:
- **L1-DR-51 (provisional)** — `ttc.yaml` comment quotes a "5.00 MHz per-mission allocation" that exists in no instrument; EOSAT-1's widest emission is 99.5 kHz (1.99 % of 5 MHz). Recommend filing 100 kHz (Doppler ±51.5 kHz at 5° to be resolved by S8) and correcting the comment.
- Article 21 excess (Ch 4 finding, E-5) shown to block the API and ISED application as configured.
- Coupling of RR No. 9.1's "preferably 2 years" with CPC-2-6-02's 6-month window: filing the API on 2024-08-20 forces the ISED application by 2025-02-19, 361 days early; plan uses API in Aug 2025 (1.01-yr lead).
- Res. 32 numerically eligible but design life sits at the 3-year limit; standard API route recommended.
Plan deviations: none in structure; Appendix E specimen referenced, not written (other agent's scope).
Unverified and therefore not cited: ISED fee order SMSE-001-23 (no fee computed); current ITU cost-recovery schedule (UNOOSA handout figures quoted as stale); Radiocommunication Regulations text (cited through CPC-2-6-02).
