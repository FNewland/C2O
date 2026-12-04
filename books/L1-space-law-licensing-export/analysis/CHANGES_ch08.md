# L1 Chapter 8 — Changes

Pass of 2026-12-01 to 2026-12-03 (drafting agent for Chapters 5–8). Read: DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 Ch 10 and Ch 19, configs (mission, orbit, ttc, payload, prop, aocs, eps, simulation, planning/ground_stations, tc_catalog, EOL procedures, separation scenario), sim/docs/LINK_BUDGET_AND_RATES.md §9. Skills loaded: systems-engineering, aerospace-phd-space-uk, aerospace-finalyear-space-uk (requirements-eng reference read). No tools/compliance package exists; all numbers come from the chapter scripts. No new EOSAT-1 extensions: E-1, E-2, E-3, E-5 used as proposed; no EXTENSIONS_chNN file was needed. No files outside the volume edited; no commits.

Written: `chapters/08_export_control.md` (≈7 780 words); `analysis/ch08_export.py` (+ json); `NUMBERS_ch08.md`; `SOURCES_ch08.md` (new key CA-DPA-SCHED; ECL Guide, ITAR and EAR texts re-read from primary downloads); figures `fig_L1_08_1_regimes`, `fig_L1_08_2_classification_tree`, `fig_L1_08_3_export_events`.

Results: EOSAT-1 would be ECCN 9A515.a.5 if US-origin (aperture 16.7× below 0.50 m, 11.7× below 0.35 m; VNIR, 4 bands; geolocation ≥35.8 m CE90 vs 5 m; thruster 2 022× below 667.23 N, 9A515.h); ECL 1-9.A.4.b and 5504.2.a.ii as a Canadian export; not a CGP controlled good unless it carries ITAR parts or 5504.2.g microcircuits (DPA schedule reads 5504.2.a.ii as launch vehicles only). Open simulator: functions match 1-9.A.4.f / 9A515.b; released once published without restriction (General Software Note); "specially designed" question for a notional spacecraft left to a GAC advisory opinion (author question Q7). Launch from a US site: integration support by the provider is an ITAR defence service.

Findings:
- **L1-DR-81 (provisional)** — detector cooler technology unspecified (15 W, 20 K lift); a mechanical cryocooler would be USML XV(e)(4) if US-origin. Recommend specifying a thermoelectric cooler (P1).
- **L1-DR-82 (provisional)** — E-4 part origins/classifications unverified; star tracker (6″ cross, 40″ roll) vs ECL 1-7.A.4.a 20″ depends on the maker's specification.
Unverified and therefore not cited or hedged in text: EAR de minimis rules, handbook D.5 item list, Controlled Goods Regulations, MTCR annex.
