# L1 Chapter 6 — Changes

Pass of 2026-12-01 to 2026-12-03 (drafting agent for Chapters 5–8). Read: DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 Ch 10 and Ch 19, configs (mission, orbit, ttc, payload, prop, aocs, eps, simulation, planning/ground_stations, tc_catalog, EOL procedures, separation scenario), sim/docs/LINK_BUDGET_AND_RATES.md §9. Skills loaded: systems-engineering, aerospace-phd-space-uk, aerospace-finalyear-space-uk (requirements-eng reference read). No tools/compliance package exists; all numbers come from the chapter scripts. No new EOSAT-1 extensions: E-1, E-2, E-3, E-5 used as proposed; no EXTENSIONS_chNN file was needed. No files outside the volume edited; no commits.

Written: `chapters/06_amateur_experimental_developmental.md` (≈5 780 words); `analysis/ch06_beacon.py` (+ json); `NUMBERS_ch06.md`; `SOURCES_ch06.md` (CDS-14.1 re-verified); figures `fig_L1_06_1_route_tree`, `fig_L1_06_2_shutdown`.

Findings:
- **L1-DR-61 (provisional)** — UHF beacon at 437.5 MHz fails the amateur test (purpose, mixing); options A (administration-directed), B (401.5 MHz space operation), C (amateur payload); weighted trade B 3.45, A 3.25, C 3.15 (assumed weights; crossover at licensing weight 0.278). Recommendation B unless ISED supports A in writing. Author question Q3. The ttc.yaml "IARU-coordinated" comment and O1 Ch 10/19 wording need review.
- **L1-DR-62 (provisional)** — beacon comes up on at boot (bootloader state); no non-volatile beacon-off state, so a power reset after EOL-002 would re-enable it (IARU-CTRL). S7/S3.
- **L1-DR-63 (provisional)** — beacon has one cessation path (software TC on a non-switchable line); a dead OBC could leave it keying (RR 22.1). Recommend a beacon watchdog.
- Cross-volume: separation timer 1 800 s → beacon at 30 min, 15 min before CDS 2.4.5 (V2/V1-owned finding in the series baseline), documented here as licensing evidence.
Unverified and therefore not cited: ISED amateur documents (RIC-3, RBR-4); FCC Parts 5/97 texts (only FCC 22-74's applicability cited).
