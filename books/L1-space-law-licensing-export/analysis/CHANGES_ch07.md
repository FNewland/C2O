# L1 Chapter 7 — Changes

Pass of 2026-12-01 to 2026-12-03 (drafting agent for Chapters 5–8). Read: DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 Ch 10 and Ch 19, configs (mission, orbit, ttc, payload, prop, aocs, eps, simulation, planning/ground_stations, tc_catalog, EOL procedures, separation scenario), sim/docs/LINK_BUDGET_AND_RATES.md §9. Skills loaded: systems-engineering, aerospace-phd-space-uk, aerospace-finalyear-space-uk (requirements-eng reference read). No tools/compliance package exists; all numbers come from the chapter scripts. No new EOSAT-1 extensions: E-1, E-2, E-3, E-5 used as proposed; no EXTENSIONS_chNN file was needed. No files outside the volume edited; no commits.

Written: `chapters/07_remote_sensing_licensing.md` (≈6 880 words); `analysis/ch07_rsssa.py` (+ json, footprint npz); `NUMBERS_ch07.md`; `SOURCES_ch07.md` (RSSSA, RSSSR and GAC guide re-fetched, with section-level detail); figures `fig_L1_07_1_rsssa_flow`, `fig_L1_07_2_ground_segment`, `fig_L1_07_3_swath_gsd`, `fig_L1_07_4_footprint`.

Plan deviation: the plan's `05_footprint_jurisdiction.py` is implemented inside `ch07_rsssa.py` (section C7.4), with SGP4 propagation and coarse hand-coded Canada/USA outlines (labelled approximate) checked against an analytic latitude-dwell estimate (47.2 vs 47.0 min/day).

Findings:
- **L1-DR-71 (provisional)** — courseware 240 km swath vs 273.5/274.3 km computed at 513 km (+14.0 %); the RSSSA statement must use the computed value unless the author re-derives the FOV.
- **L1-DR-72 (provisional)** — 4 MB image is 25.2× smaller than the 100.7 MB physical frame; data protection plan and s. 17 archive must use the physical size.
- 64.2 % of EOSAT-1 contact time is at foreign stations: System Participant agreements and an encrypted payload downlink (not in the configuration) recommended.
Unverified and therefore not cited: Norwegian station rules (NO-SPACE), UN Res. 41/65, the 2022 RSSSA review report; NOAA tier definitions given only in outline.
