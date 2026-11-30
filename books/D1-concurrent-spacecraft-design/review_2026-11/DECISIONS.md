# Author decisions — 27 Nov 2026 (binding for the follow-up pass)

Read BRIEF.md first; all its rules still apply (minimal Edit-tool replacements, EN+FR mirrored, never run build_oer.py, re-read a file immediately before editing it because other agents work in the same tree, report in review_2026-11/<ID>.md).

## Rulings
1. **Factors of safety** — keep 1.25 yield / 1.5 ultimate as the book's own conservative values, shown beside the ECSS-E-ST-32-10C values. No attribution to ECSS.
2. **UniSat-1 mass** — keep 1.33 kg as a *deployer* limit (CDS Rev 14.1 allows 2.00 kg).
3. **Equipment** — re-baseline named products to their current datasheets (agent E) and re-run every dependent budget.
4. **Copyright (author's rule):** the book is CC BY 4.0, so **no table or figure may be reproduced or "adapted" from a non-CC / non-public-domain source without the rightsholder's permission.** US federal government works (NASA handbooks, GSFC standards, NASA cost handbook) are public domain in the US; ECSS (ESA), SMAD (Microcosm), CCSDS, ISO, IEEE, textbooks and vendor material are not. Facts, numbers, equations and published model *forms* may be stated with a citation, in our own arrangement and words; a table whose selection/arrangement follows a copyrighted source must be rebuilt from facts in our own structure, replaced by public-domain/open material, or flagged for permission. Agent C audits the whole book.
5. **Cost S-curve** — element "±x %" is **1σ**; re-run the Monte Carlo accordingly.
6. **Battery cycle-life** — find an open, citable dataset and re-fit tables + Fig 9.4.
7. **TID table (Ch 7 §7.6.1, Fig 7.x tid_altitude)** — rebuild from open published dose-depth data and cite it.
8. **TVAC** — keep the CubeSat example, add a note that GEVS recommends ≤ 1 °C/min and longer plateaus for larger systems.
9. **Doppler (Ch 21)** — replace ±55 kHz with the computed maximum line-of-sight Doppler at 437 MHz for a 500 km orbit (show the computation in your report).
10. **Deployment window** — keep "no earlier than 30 min (CDS) and within 60 min" labelled as a project requirement.
11. **Margin taper (Table 8.3)** — find a citable open source and align the values to it.
12. **Figure mismatches** — align Fig 5.1 with §5.6.1; correct the Ch 4 15 cm aperture to a 3U-feasible value; redraw Fig 7.1 (orbital elements SVG) at i = 97.4°.
13. **PROBA-2** rewrite accepted.
14. **AI label** — switch to **AIA** (AI-aided) per Peters (2023); the logo goes on the credits page (lead wires it into the build; agent R2 fetches the logo file and its licence terms).
15. **Draft documents** (ECSS-S-ST-00-02C, NASA-HDBK-1002) — replace with approved documents; drafts may remain only as "see also", labelled draft.
16. **SMAD chapter numbers** that cannot be verified — cite New SMAD by title only.
17. **Ch 2** — star-tracker row → Sinclair Interplanetary (now part of Rocket Lab), sourced; **drop** the tier revenue-share column; verify the remaining Ch 2 facts (see agent R1 brief).
18. **Prices** — verify against public sources where possible and **switch the whole book from EUR to CAD**: convert at the Bank of Canada 2025 annual average, **1 EUR = 1.5782 CAD** (state "CAD, converted at the Bank of Canada 2025 annual average of 1.5782 CAD/EUR" once, in Ch 16 and in the front matter note on units if there is one); round sensibly; label unverifiable prices "illustrative". USD figures stay USD unless they are part of a budget being summed with CAD.
19. **TRL formula** (Ch 13 §13.2.2) — delete; keep the TRL discussion. "Stack height ≤ 83 mm per U" (§13.5.3) — reword or delete (not a CDS requirement).
20. **Ch 17 §17.3.1–17.3.2** — correct protocol layers and TM/TC frame and space-packet header fields against CCSDS 132.0-B, 133.0-B, 232.0-B, 732.0-B.
21. uOttawa stays in the canadian_sector figure. Repo FNewland/C2O is public. Cover = generated ground-tracks (cream). Leading stays 1.72.

## Ownership (to avoid edit collisions)
| Agent | Owns (may edit) |
|---|---|
| E — budgets | ch 08, 09, 10, 12, 13, 22 (+FR); figures power_modes, mass_budget, battery_dod, solar_array, bom_tree, data_volume; numeric knock-on values elsewhere (single-number edits only, listed in report) |
| C — copyright & cost | ch 16 (+FR); fig_cost_scurve, fig_cost_funnel; book-wide copyright audit — in other chapters may only add/fix "adapted from"/source lines and rebuild tables flagged by the audit *after checking no other agent is editing that line* |
| R1 — facts | ch 02, 03, 04, 05, 07 (+FR) incl. the Ch 7 inline SVG; fig_tid_altitude; fig_canadian_sector only if a fact changes (report any fig_regulatory_framework change for F/lead) |
| R2 — ops & back matter | ch 14, 17, 18, 19, 21, 23, 24, 00, 01, 06, 11, 15 (+FR) text |
| F — figures | the 12 figures below 6 pt: moe_mop_tpm, n2_matrix, ops_timeline, pointing_tree, regulatory_framework, requirement_hierarchy, risk_matrix, rw_momentum, system_v, thermal_schematic, trl, wbs_tree (+ Fig 5.1 alignment) |
