# L1 — Changes

## 2026-12-01 — Planning pass 1 (research plan; no chapters)

Written: `PLAN.md` (14 chapters + 5 appendices, ≈109 000 words), `SOURCES.md` (62 entries: 49 fetched and confirmed on 2026-12-01, 12 inherited from the D1/O1 November 2026 reviews and marked for re-check, 1 unchecked; plus a list of candidates still to verify), `TOOLS.md`, `EOSAT1_EXTENSIONS.md` (E-1 to E-6 and one consistency note), `analysis/00_baseline_check.py` with its output `analysis/00_baseline_check.json`, and `NUMBERS.md`.

Read for context: `books/kit/DRAFTING_BRIEF.md`, `books/README.md`, O1 front and back matter, O1 Ch 10 §10.6 and Ch 19 §§19.3–19.8, D1 Ch 2 and Ch 3, `sim/configs/eosat1/` (mission, orbit, ttc, payload, prop, aocs), O1 `NUMBER_LOG.md`. Skills loaded: systems-engineering, aerospace-phd-space-uk, aerospace-finalyear-space-uk; on-disk references methods/requirements-eng.md, methods/impact-assessment.md and funding-ecosystem-and-advanced-SE.md.

Findings to carry into drafting:

- **Article 21 PFD.** EOSAT-1's S-band downlink at NOMINAL power exceeds RR Table 21-4 (2 200-2 300 MHz) by 12.2 dB (HIGH rung) to 24.8 dB (SAFE rung); worst case 28.8 dB at 5 W. O1's link margins leave room for compliant power caps (≥13.8 dB margin remaining). Proposed extension E-5; author question Q2.
- **UHF beacon in the amateur-satellite band.** Under the RR definitions and the IARU's published criteria, a TT&C beacon of an Earth-observation mission whose other links use space-operation/EESS allocations does not qualify as amateur without an administration's written direction. Author question Q3.
- **ISED debris decision.** The decision page carries SMSE-009-26; CPC-2-6-02 Issue 7 cites it as SMSE-005-26. L1 uses SMSE-009-26 and notes the discrepancy. Its updated conditions bind satellites launched two years after publication (2028), so EOSAT-1 (T-0 2026-08-20) is not bound but plans against the five-year rule, as O1 does.
- **Disposal numbers reproduced.** The baseline script reproduces prop.yaml's 5.0/14.2-year natural decay, 34.3 m/s disposal and 1.5/4.2-year residual lifetimes to within 0.03 yr and 0.02 m/s.
- **Export control.** ECL 1-9.A.4.f.2 and ECCN 9A515.b both name simulators for verification of operational procedures and training: the open EOSAT-1 simulator is a worked example for the publication release (author question Q7).
- **D1 corrections for the editor.** D1 Ch 2 §2.8.2 lists ECL Groups 1, 2, 4, 6, 7 only (Groups 3, 5 with item 5504, and 9 are missing); D1's spectrum table lists S-band TT&C licensing at 6–12 months, which predates CPC-2-6-02 Issue 7's 126-day service standard; D1 Ch 3 gives the FCC rule but not ISED's equivalent five-year LEO condition.

Limits of this pass: the shared web-search budget ran out after the first searches, and the hourly fetch limit was reached late in the pass. The remaining candidates (UN resolutions 59/115, 62/217, 68/74, 41/65; Cosmos 954 documents; Controlled Goods Regulations; EU Space Act proposal; SmallSat Conference papers; university export procedures; SFCG and SM.1138) are listed in SOURCES.md §G and must be verified before the chapters that use them are drafted. Nothing outside `books/L1-space-law-licensing-export/` was changed; no commits.

---

## 2026-12-01 to 2026-12-03 — Chapter drafting passes (merged from analysis/CHANGES_chNN.md)

Merged by the integrating review of 2026-12-03. The per-chapter files stay in `analysis/`; finding identifiers here are the final ones of Appendix F, and values have been updated where the review corrected a script (see REVIEW.md). These are the drafting agents' logs; the review's changes are in the entry that follows and in REVIEW.md.

### From `analysis/CHANGES_ch01.md` (Chapter 1)

### L1 — Changes, Chapter 1 (drafting pass L1a, 2026-12-01)

- Wrote `chapters/01_regulation_engineering_input.md` (≈8 400 words): outcomes; §1.1 authorities (Table 1.1); §1.2 hierarchy (Fig 1.1); §1.3 reading documents (SMSE-013-24 vs SMSE-009-26, Table 1.2; SMSE-005-26/009-26 numbering; 83-day D19 window); §1.4 obligations as requirements (Table 1.3, REG-DC-01..04); §1.5 lifecycle (Table 1.4); §1.6 worked example, authorisation map and calendar (Table 1.5, Fig 1.2); §1.7 limits (Table 1.6); summary; 8 problems with answers.
- Script `analysis/ch01_authorisation_map.py` (new; reproduces H5 dates, asserted); `NUMBERS_ch01.md`; figures `fig_L1_01_1_hierarchy.py`, `fig_L1_01_2_phase_map.py` (PNG 200 dpi in figures/out).
- Plan deviation: the plan's `03_reg_calendar.py` is implemented as `ch01_authorisation_map.py`; Ch 14 may reuse its JSON. Uses D2's X-07 review schedule instead of inventing one.
- **Finding L1-DR-01 :** RR No. 9.1's preferred API date (T-0 − 2 yr, 2024-08-20) and CPC-2-6-02 s. 5.2's six-month application window force the ISED application by 2025-02-19 (547 d before launch, 26 d before CDR); following the 126-day service standard to the last day (2026-02-15) delays the ITU filing to ≥2025-08-16 (12.1 months before BIU). Options: plan A, plan B, or freeze the radio baseline at PDR (recommended). Open, to the author.
- Sources: ISED CPC-2-6-02, N2, SMSE-009-26, SMSE-013-24 re-fetched and read; N2 condition numbers recorded (SOURCES_ch01.md).

### From `analysis/CHANGES_ch02.md` (Chapter 2)

### L1 — Changes, Chapter 2 (drafting pass L1a, 2026-12-01)

- Wrote `chapters/02_international_space_law.md` (≈7 400 words): COPUOS/UNOOSA; OST Arts I–XI (Table 2.1); Liability Convention (launching State, absolute/fault, joint launches, claims procedure with 42-month longest path, Cosmos 954 settlement); Rescue Agreement Art. 5; Registration in brief; Moon Agreement; resolutions 41/65, 59/115, 62/101, 68/74 and LTS 2019 (Fig 2.1); status at 1 Jan 2026 (Table 2.2); worked example on launching States for six arrangements (Table 2.3, Fig 2.2) and four damage cases (Table 2.4); check against D1 Problem 3.8; 8 problems with answers.
- Script `analysis/ch02_launching_states.py`; `NUMBERS_ch02.md`; figures `fig_L1_02_1_treaties.py`, `fig_L1_02_2_launching_state.py`.
- Sources: verified and moved from T to V: UN-RES59-115, UN-RES68-74, UN-RES41-65, CA-COSMOS954; new UN-STATUS-26 (counts updated: OST 118, REG 77), UNOOSA-STATUS-WEB, UNOOSA-WEB (SOURCES_ch02.md). One WebSearch used (Cosmos 954 protocol); all other checks by direct download.
- Editor notes: D1 §3.7 quotes 116 OST parties (correct at 1 Jan 2025; now 118). D1's summary that Canada "as launching state" is liable for Canadian satellites needs the qualification of Art. V joint liability and of the contestable *procures* test. The REG total rose by 1 between compilations while UNOOSA's notices list 2 accessions: unresolved discrepancy recorded.
- Plan deviation: the plan's `01_launching_states.py` is implemented as `ch02_launching_states.py`.

### From `analysis/CHANGES_ch03.md` (Chapter 3)

### L1 — Changes, Chapter 3 (drafting pass L1a, 2026-12-01)

- Wrote `chapters/03_registration.md` (≈6 000 words): purposes of registration; UN Register and national registries; resolution 62/101 and the model form; Canada's practice from ST/SG/SER.E/1221 (Transporter-9 payloads incl. HERON Mk. II; latencies 317–578 days); single State of registry; changes over life; UN Register vs ITU MIFR (Fig 3.1); worked example: EOSAT-1 record (Tables 3.1, 3.2; Fig 3.2); 7 problems with answers.
- Script `analysis/ch03_registration.py` (SGP4 + J₂ theory; nodal period by two routes); `NUMBERS_ch03.md`; figures `fig_L1_03_1_registration_flow.py`, `fig_L1_03_2_altitude_routes.py`.
- Sources: CA-REGISTRY (T) replaced by verified CA-REGISTRY-UN and CA-SER-E-1221 (SOURCES_ch03.md); Canada's route to registration confirmed in CPC-2-6-02 s. 8.8 (contact the CSA).
- **Finding L1-DR-02 :** EOSAT-1's stated altitude depends on an unstated method: 513 km (config) vs 493–495 km (route A, registration), 496–523 km osculating geodetic, 505.8 km geodetic mean; apogee spread 31.4 km across routes. Recommendation: every filing states its element set and method; reconciliation held in the compliance register. Shared with D3 (owner of the 513 vs 505.8 km explanation).

### From `analysis/CHANGES_ch04.md` (Chapter 4)

### L1 — Changes, Chapter 4 (drafting pass L1a, 2026-12-01)

- Wrote `chapters/04_radio_regulations.md` (≈7 300 words): ITU and RR structure; services (Nos. 1.23–1.57); allocations at 2 200–2 290 MHz and 432–438 MHz with Region 2 status and No. 5.282 (Fig 4.1); primary/secondary/non-interference status; Article 21 derivation (slant range, worst-4-kHz fraction η₄); design responses; No. 22.1 as requirement REG-ITU-01; Appendix 1 designators (worked example 1, Table 4.1); Appendices 2 and 3; worked example 2 (Tables 4.2–4.4, Figs 4.2–4.3); 8 problems with answers.
- Script `analysis/ch04_radio.py` (continuous sweep, exact η₄ integration, antenna-pattern sensitivity, margins from `sim/tools/link_budget_ladder.py`, spreading alternative, App. 2/3 numbers); `NUMBERS_ch04.md`; figures `fig_L1_04_1_allocation.py`, `fig_L1_04_2_pfd.py`, `fig_L1_04_3_pfd_pattern.py`. The C2O tool `tools/compliance` does not exist; the sim's link tool is used for margins and the text says so.
- RR 2024 re-downloaded and every cited provision read (SOURCES_ch04.md). New fact for the series: in Region 2 (Canada) 432–438 MHz is RADIOLOCATION primary / Amateur secondary, and there is no space-operation allocation at 437.5 MHz (relevant to Ch 6 and O1's IARU framing).
- **Finding L1-DR-03 (provisional; baseline shared finding with S8):** S-band PFD exceeds Table 21-4 by 24.8 / 15.2 / 12.2 dB (SAFE/LOW/HIGH, 2 W, at nadir), 28.8 dB worst at 5 W; real patch patterns add up to ~5 dB at nadir. Options: per-rung power table (25/16/13 dB steps; margins 23.5/20.5/13.0 dB at 5°) recommended; single 25 dB attenuator (HIGH margin 1.0 dB, rejected); spreading ≥1.212 Mchip/s; isoflux antenna. FDIR rule ea 4001 (TX power HIGH after uplink dropout) would breach any cap and needs review. E-5 refinement in `EXTENSIONS_ch04.md`.

### From `analysis/CHANGES_ch05.md` (Chapter 5)

### L1 Chapter 5 — Changes

Pass of 2026-12-01 to 2026-12-03 (drafting agent for Chapters 5–8). Read: DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 Ch 10 and Ch 19, configs (mission, orbit, ttc, payload, prop, aocs, eps, simulation, planning/ground_stations, tc_catalog, EOL procedures, separation scenario), sim/docs/LINK_BUDGET_AND_RATES.md §9. Skills loaded: systems-engineering, aerospace-phd-space-uk, aerospace-finalyear-space-uk (requirements-eng reference read). No tools/compliance package exists; all numbers come from the chapter scripts. No new EOSAT-1 extensions: E-1, E-2, E-3, E-5 used as proposed; no EXTENSIONS_chNN file was needed. No files outside the volume edited; no commits.

Written: `chapters/05_filing_licensing_space_station.md` (≈7 860 words); `analysis/ch05_filing.py` (+ json); `NUMBERS_ch05.md`; `SOURCES_ch05.md`; figures `fig_L1_05_1_itu_flow`, `fig_L1_05_2_calendar` (scripts in figures/scripts, PNG 200 dpi in figures/out).

Findings:
- **L1-DR-04 ** — `ttc.yaml` comment quotes a "5.00 MHz per-mission allocation" that exists in no instrument; EOSAT-1's widest emission is 99.5 kHz (1.99 % of 5 MHz). Recommend filing 100 kHz (Doppler ±51.5 kHz at 5° to be resolved by S8) and correcting the comment.
- Article 21 excess (Ch 4 finding, E-5) shown to block the API and ISED application as configured.
- Coupling of RR No. 9.1's "preferably 2 years" with CPC-2-6-02's 6-month window: filing the API on 2024-08-20 forces the ISED application by 2025-02-19, 361 days early; plan uses API in Aug 2025 (1.01-yr lead).
- Res. 32 numerically eligible but design life sits at the 3-year limit; standard API route recommended.
Plan deviations: none in structure; Appendix E specimen referenced, not written (other agent's scope).
Unverified and therefore not cited: ISED fee order SMSE-001-23 (no fee computed); current ITU cost-recovery schedule (UNOOSA handout figures quoted as stale); Radiocommunication Regulations text (cited through CPC-2-6-02).

### From `analysis/CHANGES_ch06.md` (Chapter 6)

### L1 Chapter 6 — Changes

Pass of 2026-12-01 to 2026-12-03 (drafting agent for Chapters 5–8). Read: DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 Ch 10 and Ch 19, configs (mission, orbit, ttc, payload, prop, aocs, eps, simulation, planning/ground_stations, tc_catalog, EOL procedures, separation scenario), sim/docs/LINK_BUDGET_AND_RATES.md §9. Skills loaded: systems-engineering, aerospace-phd-space-uk, aerospace-finalyear-space-uk (requirements-eng reference read). No tools/compliance package exists; all numbers come from the chapter scripts. No new EOSAT-1 extensions: E-1, E-2, E-3, E-5 used as proposed; no EXTENSIONS_chNN file was needed. No files outside the volume edited; no commits.

Written: `chapters/06_amateur_experimental_developmental.md` (≈5 780 words); `analysis/ch06_beacon.py` (+ json); `NUMBERS_ch06.md`; `SOURCES_ch06.md` (CDS-14.1 re-verified); figures `fig_L1_06_1_route_tree`, `fig_L1_06_2_shutdown`.

Findings:
- **L1-DR-05 ** — UHF beacon at 437.5 MHz fails the amateur test (purpose, mixing); options A (administration-directed), B (401.5 MHz space operation), C (amateur payload); weighted trade B 3.45, A 3.25, C 3.15 (assumed weights; crossover at licensing weight 0.278). Recommendation B unless ISED supports A in writing. Author question Q3. The ttc.yaml "IARU-coordinated" comment and O1 Ch 10/19 wording need review.
- **L1-DR-06 ** — beacon comes up on at boot (bootloader state); no non-volatile beacon-off state, so a power reset after EOL-002 would re-enable it (IARU-CTRL). S7/S3.
- **L1-DR-07 ** — beacon has one cessation path (software TC on a non-switchable line); a dead OBC could leave it keying (RR 22.1). Recommend a beacon watchdog.
- Cross-volume: separation timer 1 800 s → beacon at 30 min, 15 min before CDS 2.4.5 (V2/V1-owned finding in the series baseline), documented here as licensing evidence.
Unverified and therefore not cited: ISED amateur documents (RIC-3, RBR-4); FCC Parts 5/97 texts (only FCC 22-74's applicability cited).

### From `analysis/CHANGES_ch07.md` (Chapter 7)

### L1 Chapter 7 — Changes

Pass of 2026-12-01 to 2026-12-03 (drafting agent for Chapters 5–8). Read: DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 Ch 10 and Ch 19, configs (mission, orbit, ttc, payload, prop, aocs, eps, simulation, planning/ground_stations, tc_catalog, EOL procedures, separation scenario), sim/docs/LINK_BUDGET_AND_RATES.md §9. Skills loaded: systems-engineering, aerospace-phd-space-uk, aerospace-finalyear-space-uk (requirements-eng reference read). No tools/compliance package exists; all numbers come from the chapter scripts. No new EOSAT-1 extensions: E-1, E-2, E-3, E-5 used as proposed; no EXTENSIONS_chNN file was needed. No files outside the volume edited; no commits.

Written: `chapters/07_remote_sensing_licensing.md` (≈6 880 words); `analysis/ch07_rsssa.py` (+ json, footprint npz); `NUMBERS_ch07.md`; `SOURCES_ch07.md` (RSSSA, RSSSR and GAC guide re-fetched, with section-level detail); figures `fig_L1_07_1_rsssa_flow`, `fig_L1_07_2_ground_segment`, `fig_L1_07_3_swath_gsd`, `fig_L1_07_4_footprint`.

Plan deviation: the plan's `05_footprint_jurisdiction.py` is implemented inside `ch07_rsssa.py` (section C7.4), with SGP4 propagation and coarse hand-coded Canada/USA outlines (labelled approximate) checked against an analytic latitude-dwell estimate (47.2 vs 47.0 min/day).

Findings:
- **L1-DR-08 ** — courseware 240 km swath vs 273.5/274.3 km computed at 513 km (+14.0 %); the RSSSA statement must use the computed value unless the author re-derives the FOV.
- **L1-DR-09 ** — 4 MB image is 25.2× smaller than the 100.7 MB physical frame; data protection plan and s. 17 archive must use the physical size.
- 64.2 % of EOSAT-1 contact time is at foreign stations: System Participant agreements and an encrypted payload downlink (not in the configuration) recommended.
Unverified and therefore not cited: Norwegian station rules (NO-SPACE), UN Res. 41/65, the 2022 RSSSA review report; NOAA tier definitions given only in outline.

### From `analysis/CHANGES_ch08.md` (Chapter 8)

### L1 Chapter 8 — Changes

Pass of 2026-12-01 to 2026-12-03 (drafting agent for Chapters 5–8). Read: DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 Ch 10 and Ch 19, configs (mission, orbit, ttc, payload, prop, aocs, eps, simulation, planning/ground_stations, tc_catalog, EOL procedures, separation scenario), sim/docs/LINK_BUDGET_AND_RATES.md §9. Skills loaded: systems-engineering, aerospace-phd-space-uk, aerospace-finalyear-space-uk (requirements-eng reference read). No tools/compliance package exists; all numbers come from the chapter scripts. No new EOSAT-1 extensions: E-1, E-2, E-3, E-5 used as proposed; no EXTENSIONS_chNN file was needed. No files outside the volume edited; no commits.

Written: `chapters/08_export_control.md` (≈7 780 words); `analysis/ch08_export.py` (+ json); `NUMBERS_ch08.md`; `SOURCES_ch08.md` (new key CA-DPA-SCHED; ECL Guide, ITAR and EAR texts re-read from primary downloads); figures `fig_L1_08_1_regimes`, `fig_L1_08_2_classification_tree`, `fig_L1_08_3_export_events`.

Results: EOSAT-1 would be ECCN 9A515.a.5 if US-origin (aperture 16.7× below 0.50 m, 11.7× below 0.35 m; VNIR, 4 bands; geolocation ≥35.8 m CE90 vs 5 m; thruster 2 022× below 667.23 N, 9A515.h); ECL 1-9.A.4.b and 5504.2.a.ii as a Canadian export; not a CGP controlled good unless it carries ITAR parts or 5504.2.g microcircuits (DPA schedule reads 5504.2.a.ii as launch vehicles only). Open simulator: functions match 1-9.A.4.f / 9A515.b; released once published without restriction (General Software Note); "specially designed" question for a notional spacecraft left to a GAC advisory opinion (author question Q7). Launch from a US site: integration support by the provider is an ITAR defence service.

Findings:
- **L1-DR-10 ** — detector cooler technology unspecified (15 W, 20 K lift); a mechanical cryocooler would be USML XV(e)(4) if US-origin. Recommend specifying a thermoelectric cooler (P1).
- **L1-DR-11 ** — E-4 part origins/classifications unverified; star tracker (6″ cross, 40″ roll) vs ECL 1-7.A.4.a 20″ depends on the maker's specification.
Unverified and therefore not cited or hedged in text: EAR de minimis rules, handbook D.5 item list, Controlled Goods Regulations, MTCR annex.

### From `analysis/CHANGES_ch09.md` (Chapter 9)

### L1 — Changes, Chapter 9 drafting pass (2026-12-01 to 2026-12-03)

Written: `chapters/09_launch_licensing_national_regimes.md` (≈8 400 words); `analysis/ch09_regimes.py` (+ json); `analysis/NUMBERS_ch09.md`; `analysis/SOURCES_ch09.md` (UK-SIA-IND-25, US-15CFR960, EPRS-EUSPACEACT); figures `fig_L1_09_1_c28_timeline` and `fig_L1_09_2_regime_matrix` (scripts in `figures/scripts/`, PNG 200 dpi in `figures/out/`).

Primary texts re-read on 2026-12-01: 47 CFR §25.122 and §25.283 (eCFR API), 14 CFR §450.43, TC-LAUNCH-REQ v0.4, LOP-C28, UK-CAA-CAP2602, UK-CAA-INS, SIA ss. 3, 12, 34–36, OSA ss. 1, 10, Space Industry (Indemnities) Act 2025, 15 CFR §§960.4, 960.6, EPRS briefing on the EU Space Act.

Plan deviations:
- Figure order swapped from PLAN (9.1 is the Bill C-28 timeline, 9.2 the regime matrix), so the figures appear in text order.
- FR-LOS (French space operations act) not described: not verified. US-FAA-440 replaced by verified key US-14CFR440 (SOURCES_ch10.md). US-51USC not used.
- Added a documented jurisdiction trade (Table 9.3) and a launch-provider evidence package table (Table 9.4).
- The plan's "€60 m baseline" applies under the OSA only; text says so.

Design-review finding:
- **L1-DR-12** — With the configured disposal, EOSAT-1's total in-orbit lifetime at solar minimum is 6.23 yr (2-yr active phase) / 7.23 yr (3-yr design life), and its screening casualty expectation is 3.239 × 10⁻⁵ (non-zero): it would not qualify for the FCC streamlined process (§25.122(c)(2), (c)(8)). Meets every rule binding it in Canada. Options: accept and record; lower disposal perigee to 385.3 km (35.65 m/s, Ch 12) for a 4.0-yr residual; design for demise. Recommendation: accept, keep open in the register (C-15).

Open for the editor: the EU Space Act status is as of the EPRS briefing (September 2025); later progress not verified. NOAA tier reasoning for EOSAT-1 (Tier 1) is the book's own, needs named comparators.

### From `analysis/CHANGES_ch10.md` (Chapter 10)

### L1 — Changes, Chapter 10 drafting pass (2026-12-01 to 2026-12-03)

Written: `chapters/10_liability_insurance.md` (≈5 700 words); `analysis/ch10_insurance_mpl.py` (+ json; serves PLAN's `04_insurance_mpl.py`); `analysis/NUMBERS_ch10.md`; `analysis/SOURCES_ch10.md` (US-14CFR440 verified, replacing US-FAA-440 (T); CA-COSMOS954 verified from the Canada Treaty Information site); figures `fig_L1_10_1_liability_chain`, `fig_L1_10_2_expected_loss`.

Method choices:
- Casualty expectation from SpaceCDF `reentry_casualty()` on Chapter 12's assumed component list (read from `ch12_debris.json` D8) so the volume quotes one screening value: 3.239 × 10⁻⁵ (1 in 30 873). E-6 (L2) still owns the real value.
- Value per casualty V = €10 m is an explicit, unsourced illustrative assumption. A Canadian Treasury Board VSL could not be verified (guide PDF not retrievable); every result scales linearly with V.
- MPL-style bound borrows the FAA §440.3 one-in-ten-million threshold for a satellite re-entry; stated as a yardstick, not a regulatory requirement.

Plan deviations: the second case ("a re-entry fragment case (T)") is omitted (no verified source). Cosmos 954 described only from the 1981 Protocol text (C$3 000 000 settlement); Canada's original claim amount not stated (not verified).

Design-review finding:
- **L1-DR-13** — The EOSAT-1 baseline contains no casualty expectation, required by RSSSA Schedule 1 item 12 and ISED's debris decision; the screening value rests on an assumed component list (lens assembly and titanium thruster body masses/materials not defined by any config). Options: wait for L2 (E-6); run DAS before the RSSSA application (2025-12-23); specify demisable items. Recommendation: DAS run for the project, L2 owns the book's number. Register item C-15.

Statement to check with counsel/editor: "no general Canadian instrument requiring insurance or indemnity from a satellite operator in orbit was found" rests only on the instruments as summarised in SOURCES.md; the chapter labels it as such.

### From `analysis/CHANGES_ch11.md` (Chapter 11)

### L1 — Changes, Chapter 11 drafting pass (2026-12-01 to 2026-12-03)

Written: `chapters/11_university_compliance.md` (≈6 600 words); `analysis/ch11_compliance.py` (+ `ch11_compliance.json`, `ch11_register.csv`); `analysis/NUMBERS_ch11.md`; `analysis/EXTENSIONS_ch11.md` (X11-1 team composition, proposed); figures `fig_L1_11_1_raci`, `fig_L1_11_2_release_review`.

Primary texts read 2026-12-01: ECL Guide (January 2026) General Technology Note, General Software Note and the definitions of "in the public domain" and "basic scientific research" (PDF downloaded); EAR §§734.7, 734.8, 734.13, 762.6; ITAR §§120.34, 126.5 (eCFR API).

Plan deviations:
- `tools/compliance` does not exist in `tools/` (checked); `ch11_compliance.py` stands in for `c2o-compliance register` and says so.
- UNI-EXPORT and SSC-PAPERS (T) not cited; the chapter describes the university offices generically. Controlled Goods Regulations not verified; the chapter says so and treats CGP registration as a written determination (C-04).
- The 26-item register is the university-process subset; gates aligned with Chapter 14's 44-item register (API at PDR, operational licence at ORR).
- Retention dates use Chapter 8's shipment date (2026-07-06) and Chapter 13's re-entry date (2032-11-25).

Design-review finding:
- **L1-DR-14** — The simulator repository has no recorded export review: no written decision that EOSAT-1's configurations contain no unpublished controlled technology, no rule for what may be merged into the public repository. Options: one-time ECO review plus release review per configuration merge; private-by-default configurations; rely on the publication release only. Recommendation: option 1 (PLAN Q7). Register item C-08.

### From `analysis/CHANGES_ch12.md` (Chapter 12)

### L1 — Changes, Chapter 12 (drafting pass L1d, 2026-12-01 to 2026-12-03)

- Wrote `chapters/12_debris_licence_condition.md` (≈9 000 words incl. tables): §12.1 instruments (Table 12.1); §12.2 SMSE-009-26 D1–D19 as requirements (Table 12.2), D10 vs N2 s. 15 wording, para. 99, D19; §12.3 RSSSR Sch. 1 item 12 (Table 12.3); §12.4 decay method with closed-form check, solar activity and a second model (SpaceCDF NRLMSIS 2.1), Worked example 12.1 (Table 12.4), disposal reliability (Table 12.5); §12.5 collision probability, D8, SSA registration; §12.6 casualty screening; §12.7 comparison (Table 12.6); §12.8 findings; §12.9 verification (Table 12.7); 8 problems with answers.
- Script `analysis/ch12_debris.py` (reproduces H4 by assertion; adds lifetime curve, disposal sizing, SpaceCDF second model, P_c, block reliability, casualty screening); `NUMBERS_ch12.md`; `SOURCES_ch12.md` (SMSE-009-26 and N2 re-fetched, content notes extended; no new keys). Figures `fig_L1_12_1_lifetime`, `fig_L1_12_2_disposal_decay`, `fig_L1_12_3_model_spread` (new; not in PLAN).
- Assumptions: end of operations at T-0 + 2 yr (prop.yaml active phase, D2 X-07/X-08); illustrative unit reliabilities (Table 12.5); screening component list (shared with Ch 10).
- Findings (final IDs): **L1-DR-15** five-year margin (0.77 yr) smaller than model spread (SpaceCDF weak cycle ≈4.94 yr; NRLMSIS sustained F10.7 = 70: 7.2 yr). **L1-DR-16** disposal probability 0.8552 < 0.90 with illustrative data. **L1-DR-17** N2 s. 15 "controlled re-entry" vs D10 "de-orbit". **L1-DR-18** smallest dimension 10.0 cm at D9's limit.
- Editor notes: this book's integrator gives 5.01/14.22/1.51/4.23 yr; L2's quadrature gives 4.95/14.15/1.46/4.17 yr for the same case (0.7 % step-size error here; time-rescaling check 2.836 vs exact 2.857). The volumes should quote one set. ESA-SDM-CVG content (probabilistic lifetime) is cited through L2, not re-read. Ch 10's statement that ISED's decision asks for a re-entry assessment should be checked: the decision text read on 2026-12-01 has no casualty limit.

### From `analysis/CHANGES_ch13.md` (Chapter 13)

### L1 — Changes, Chapter 13 (drafting pass L1d, 2026-12-01 to 2026-12-03)

- Wrote `chapters/13_operating_under_licence.md` (≈6 600 words): §13.1 conditions to artefacts (Table 13.1) and flight rules FR-1 to FR-6; §13.2 Worked example 13.1, the licence-driven operations calendar (Table 13.2, Fig 13.1), review-plan clash, event-driven reports (Table 13.3) and RSSSR Schedule 2 penalties; §13.3 amendments (sixth-station example); §13.4 interference card; §13.5 close-out (Table 13.4, extends O1 Table 19.2); §13.6 findings; §13.7 verification; 7 problems with answers.
- Script `analysis/ch13_ops_calendar.py`; `NUMBERS_ch13.md`; `SOURCES_ch13.md` (RSSSR re-fetched; ss. 12, 15–17, 20–23 and Schedule 2 notes added). Figure `fig_L1_13_1_ops_calendar`.
- Assumptions: operational at T-0 + 28 d (= D2 CRR); end of operational life T-0 + 2 yr; EOL planning decision 6 months earlier; decommissioning 14 days after.
- Findings (final IDs): **L1-DR-19** D2's ELR (2028-08-21) is 183 days after the ISED notice must go; MCR precedes the final report by 17 days and the removal notice by ~4 years. **L1-DR-20** O1's EOL-003 omits RSSSR ss. 16–17 retention (earliest raw-data deletion 2029-11-20). The "no compliant PA setting" result (1 W still +9.2 to +21.8 dB) is merged into **L1-DR-03**.
- Cross-chapter note: Ch 7 Problem 7.8 assumes commissioning ends at T-0 + 60 d (operational report 2026-11-09); Ch 13 uses T-0 + 28 d (2026-10-08). Both are labelled assumptions; the editor may align them.

### From `analysis/CHANGES_ch14.md` (Chapter 14)

### L1 — Changes, Chapter 14, front and back matter, appendices (drafting pass L1d, 2026-12-01 to 2026-12-03)

- Wrote `chapters/14_eosat1_compliance_case.md` (≈5 100 words; the full register and findings are in Appendices B and F): register (Tables 14.1, 14.2), plan A/B and critical path (Table 14.3, Fig 14.1), evidence index (Table 14.4), resolution classes for the 20 findings (Table 14.5), the four plan issues, review presentation; 7 problems with answers.
- Wrote `00_front_matter.md`, `99_back_matter.md` (modelled on O1, adapted), appendices `91_appendix_a_primary_sources.md`, `92_appendix_b_compliance_register.md` (generated from the script), `93_appendix_c_computation_reference.md`, `94_appendix_d_glossary.md`, `95_appendix_e_specimen_filings.md`, `96_appendix_f_design_review_findings.md`.
- Script `analysis/ch14_compliance_case.py` (+ json, register md/csv); `NUMBERS_ch14.md`. Figure `fig_L1_14_1_gantt`.
- Plan deviations: Appendix C is a computation reference for the analysis scripts (tools/compliance does not exist; TOOL_MAP assigns T20 `compliance` to L2). New Appendix F (design-review findings register). Volume subtitle "An Open Textbook on Authorising and Operating a Small Spacecraft" is proposed (L1 is not yet in books/series.yaml). Glossary French terms are proposed and marked for checking against the French texts before the French edition.
- Final finding IDs L1-DR-01 … L1-DR-20 assigned in Appendix F (Table F.1 maps provisional to final). Chapters 1–11 still carry their provisional numbers (L1-DR-01, 03, 04, 09, 10, 11, 51, 61–63, 71, 72, 81, 82); the editor should renumber them per Table F.1 (not done here: those files belong to other agents).
- Cross-chapter inconsistencies for the editor: (1) Ch 1 recommends the hybrid filing plan, Ch 5's calendar uses plan B (L1-DR-01, to the author); Ch 14 draws plan B. (2) Ch 3 registers apogee/perigee 495/493 km (Kepler), Ch 5 files 503–530 km (geodetic range); Appendix E explains both (L1-DR-02). (3) Ch 7 Problem 7.8 commissioning T-0 + 60 d vs Ch 13 T-0 + 28 d.

---

## 2026-12-03 — Integrating review

Full record in `REVIEW.md`. In short: all 47 scripts pass from a clean shell, none writes outside the volume, and no stray figure scripts remain. The lifetime integrator in `00_baseline_check.py` and `ch12_debris.py` was replaced (explicit Euler → RK45), removing a 1.3 % overstatement; L1 lifetimes now equal L2's (4.95 / 14.15 / 1.46 / 4.17 yr) and every dependent number was corrected, including the reversed 30 m/s conclusion in Chapter 12. Final finding IDs L1-DR-01 to L1-DR-20 applied in all chapters; Appendix F's provisional table removed. Filing plan presented as an open author choice in Chapters 1, 5, 14 and Appendix F. Figure order fixed in Chapters 2 and 12 (files renamed); a missing table caption added in Chapter 6; twelve uncited tables given in-text references. Per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES merged; PLAN updated to the chapters as written. Seven inherited sources re-checked; none removed. Sixteen house-style hits rewritten. Technical additions: unmodulated-carrier case for Article 21 (Ch 4), corrected Figure 3.2 caption, corrected basis of L1-DR-13 (Ch 10). New script `analysis/review_independent_checks.py` (25 independent recomputations, all pass).

## 2026-12-04 — Controlled-goods corrections (edits E1–E3 of `docs/compliance/CGP_EXPORT_REVIEW.md`)

The author approved the screening review's edits and chose its propulsion option 2: EOSAT-1 moves from the LMP-103S monopropellant module to an iodine electric thruster (S5 owns the design).

- Chapter 8 §8.3.4 (E1): the schedule now reads as four routes; s. 4(2)(a) keeps 1-9.A.5 to 1-9.A.11 (1-9.A.5 liquid rocket propulsion, 1-9.A.6.f capillary or positive-expulsion storage) and s. 5 keeps the Group 6 propellants (hydrazine, MMH, UDMH, DMAZ, MON, ADN, HNF) and their tanks (6-3.A.8), with no size or thrust threshold. The vague "above MTCR thresholds" sentence is replaced.
- Chapter 8 §8.7.1, Table 8.1, Summary, answers 8.1(e) and 8.5 (E2): Table 8.1's thruster rows now test the iodine thruster against USML XV(e)(11)(iv) and the CGP entries; the old monopropellant is kept as the worked case of a design that enters the schedule (module 1-9.A.5, tank 1-9.A.6.f and 6-3.A.8, ADN 6-4.C.4.b.2). New finding **L1-DR-21** in §8.7.2 and Appendix F. Conclusion: EOSAT-1 as now specified contains no controlled goods unless it carries ITAR (USML) parts or 5504.2.g microcircuits.
- `analysis/ch08_export.py`: C8.4 now compares the iodine thruster (prop.yaml operating point and NPT30-I2-1U maxima) with XV(e)(11)(iv); the monopropellant numbers are kept as C8.4m with frozen inputs. Rerun on 2026-12-04; only C8.4 changed. NUMBERS.md and NUMBERS_ch08.md updated.
- L1-DR-10 closed: `payload.yaml` specifies `fpa_cooler_type: thermoelectric` (E8 of the review; consistent with P1-DR-15). Updated in Chapter 8, Appendix F, Appendix B (R35), Chapter 14 (Tables 14.4 and 14.6) and `ch14_compliance_case.py` / `ch14_register.*`.
- Chapter 11 §11.2.2 and §11.2.3 (E3): thruster classification corrected (9A515.x, below XV(e)(11)(iv)); "neither of which was verified for this edition" replaced by the Chapter 8 reading with dates; register item C-04's determination is to cite the screening review.
- SOURCES.md: CA-DPA-SCHED re-read 2026-12-04 for ss. 4(2)(a) and 5.
- Not changed here (design facts and numbers owned by S5 and the propulsion pass): Chapter 1 Table 1.2 "Propulsion" row; Chapter 5 Table row 5.1.6 ("thruster, 0.33 N"); Chapter 9 payload-description row (LMP-103S/ADN, 22.0 bar tank), inputs (wet mass 12.40 kg, 66.9 m/s) and §25.122(c)(12) row; Chapter 10 fragment table row "Thruster and valve body"; Chapter 12 hazardous-materials row (LMP-103S/ADN), Worked example 12.1 inputs and results, Table 12.5 (latch-valve branches, catalyst bed), the avoidance budget (0.6 m/s) and Problems 1 and 4 with answers; Chapter 13 EOL-003 content (propellant residue, pressurant). `book.md` was not rebuilt.

## 2026-12-04 — Iodine propulsion baseline (passages of `docs/compliance/EOSAT1_IODINE_BASELINE.md` §11.7)

EOSAT-1 now flies an NPT30-I2-class iodine electric thruster (0.80 mN, 1165 s, 0.378 kg of iodine, wet mass 12.378 kg; `prop.yaml`). The former monopropellant numbers are kept only where a passage teaches with them, and the scripts hold them as named constants.

- `analysis/ch12_debris.py`: D3 now gives the disposal as arcs (34.32 m/s impulsive, 35.60 m/s flown at η_apsis 0.964, 459.1 arcs of 0.0776 m/s, 30.1 days, 38.4 g of iodine by the rocket equation from 12.351 kg, 97.8 g at the simulator's 213 mg per arc), the 4.0-year option (36.63 m/s, 472.3 arcs, 39.5 / 100.6 g), the reserve 1.1 × 35.60 = 39.16 m/s against the 40 m/s policy, capability 354.3 m/s (disposal fraction 0.10), and 401 arcs for the 30 m/s early stop. Former propellant figures kept as `former_*` keys. D7 blocks renamed (two neutraliser filaments in parallel; thruster, power unit and grids); unit values unchanged, so 0.8552 stands. D8: the 0.10 kg titanium thruster body leaves the fragment list, giving 5 counted pieces, DCA 1.9189 m², E_c 2.686 × 10⁻⁵ (1 in 37 224), surviving mass 0.225 kg.
- Rerun: `ch12_debris.py`, `ch10_insurance_mpl.py` (margin 3.72, E[L] €269, P(N ≥ 2) 3.607 / 2.886 × 10⁻¹⁰, UK baseline / E[L] 223 380), `ch09_regimes.py` (wet 12.378 kg, ratio 0.0688), `ch14_compliance_case.py` (R29 2.7 × 10⁻⁵), `00_baseline_check.py`, `review_independent_checks.py` (total impulse record: iodine 4319 N s, former 816 N s), figures 10.2 and 12.3 (axis label "after the disposal campaign").
- Chapter 5: Table row 5.1.6 (iodine ion thruster, 0.80 mN; 0.1 m/s is a 26 min arc); answer 5.6 (34.32 m/s impulsive, 35.60 m/s as arcs, 38.06 m/s fixed-attitude).
- Chapter 9: payload-description row (wet mass 12.378 kg; 0.378 kg solid iodine and Li-ion battery; no pressure vessel, 12.1 kPa at the iodine melting point per S5 Chapter 16), inputs list, casualty value in five places, §25.122(c)(12) row and mass check (ratio 0.0688), casualty check (1.919 m², 5 × 0.36 = 1.80 m²), option 2 margin sentence (13 more arcs, about 1.1 g; cycles and campaign time limit the option).
- Chapter 10: fragment list, Table 10.2, E_c, expected loss, Poisson check, L1-DR-13 text, summary, answers 10.3 and 10.8.
- Chapter 12: D16 row and discussion (two neutraliser filaments), item (a) and (b) rows (arcs, about 460 over 30 days), item (f) (19 g iodine residue, sublimes on re-entry), Worked example 12.1 inputs, method step 4 (arc efficiency), Table 12.4 rows, reading, early-stop paragraph, Table 12.5 and its text (the 0.96 thruster value and the attitude and power blocks need a new basis for a 30-day campaign of about 460 starts), D8 evidence (13 min warm-up, 26 min arc, commit point about an orbit earlier; S5-DR-19), §12.6 casualty paragraph and check, Table 12.8 row, evidence row (`dv_remaining` ≥ 40 m/s with 170 h and 500 starts), Problems 1 and 8 and answers 1, 3, 4, 8.
- Chapter 13: flight-rule example (19 g iodine residue, `prop_min_g`), NOM-014 flies about 460 arcs over about 30 days, EOL-003 passivation items (battery, wheels, iodine reservoir with heater and power unit off).
- Appendix B R29, Appendix C casualty row, Appendix F L1-DR-12 and L1-DR-13.
- NUMBERS.md and `NUMBERS_ch09/10/12.md` updated to the reruns.

Differences from the note, for the author: the note's ch 9 row says the reservoir stays "below 6 kPa when heated"; that is the vapour pressure at 100 °C, and the text quotes S5's 10.0 kPa at the 110 °C limit bound instead (12.1 kPa at the melting point). The Table 12.5 unit reliabilities are carried over from the former design and are marked as needing a new basis (L1-DR-16 stands).

## 2026-12-15 — GenCube review, findings L1-101 to L1-117 and the shared legal notice

Applied from `research/15d_books_V1_V2_L1_L2_P1_P2_O1.md` under the change brief of 15 December 2026. English only (no French copy of this draft volume exists). Primary sources were read on 2026-12-15 and are recorded in SOURCES.md §J.

- **Notice (L1-116, ruling 2).** Front matter: the shared legal notice between `<!-- legal-notice:v1 -->` markers at the head of "An engineering guide and its limits"; the section's own wording is kept and now adds that no university legal, research or export-control office has reviewed the book and explains the "to be confirmed" marker. Chapter 8 opening refers to the notice.
- **L1-101 (missing; one sentence wrong).** §5.3.5 rewritten with ISED's 2026–27 fees and EOSAT-1's annual figure ($981.39 on three bands, band count to be confirmed). The sentence that a few hundred kilohertz costs less than several megahertz is corrected: the minimum of $327.13 per band applies below 2.40 MHz. §5.5.4 (L1-DR-04 options) and the Chapter 9 comparison table brought into line. `analysis/ch05_filing.py` gains block C5.7; rerun, no other output changed.
- **L1-102.** §5.2.5 cites the Bureau's December 2024 cost-recovery slides and adds the free-network and six-month payment rules; the caution on current amounts stays.
- **L1-103.** §5.2.6: paragraph on Space Explorer (replaces SNL and SNS online), access and the BR IFIC distribution.
- **L1-104.** §5.3.4: CPC-2-6-01 Issue 6 (TT&C stations licensed even in amateur bands, engineer's certification, 77 and 49 days, two-year limit); §1.6.3 back-schedules it; Chapter 13 table row points to it.
- **L1-105, L1-106.** §5.3.3 and §6.4: developmental licences not available for TT&C spectrum (SMSE-008-22 para. 173), with the uncertainty stated and UNB's VIOLET as a public example; an amateur satellite still needs the space station spectrum licence and a licensed control station.
- **L1-107, L1-108.** Pending law with dates: new §5.3.7 (2 GHz framework consultation SMSE-010-26; Space Act consultation SPB-007-26), new §9.1.4, new §12.2.5, sentences in §4.2.2, §10.1.2 and §9.8. Bill C-28 re-read on 15 December 2026 (unchanged, at committee).
- **L1-109.** New §8.6.1 "Buying from vendors in the European Union".
- **L1-110.** §8.4.3: ECL item 5400 and General Export Permit No. 12 beside item 5504.2.i.
- **L1-111.** §8.6: GAC Notice to Exporters No. 1159 on cloud storage.
- **L1-115.** §7.2.3: star trackers, horizon sensors and incidental Earth views referred to GAC.
- **L1-112, L1-113, L1-117:** fine, no change. **L1-114 (check):** no change; SOURCES entry ITU-RR-24 records Resolution 32 (Rev. WRC-23) as read in the 2024 edition, and §5.2.4 already tells the filer to read that text.

To be confirmed (marked in the text): see the closing paragraph of SOURCES.md §J. Not done: the second compliance register for the planned GenCube example (ruling 8); Appendix B register rows and the Chapter 14 script were not changed, so the end-user statement and the two consultations are not yet register entries.
- Added after the first entry above: §12.2.2 notes Decision D20 (case-by-case waivers), read on 15 December 2026 while the decision was re-read for L2.
- **Second pass, 15 December: Appendix B brought into line.** Eight register rows changed through `analysis/ch14_compliance_case.py` (rerun, exit 0; `ch14_register.csv` and `.md` regenerated; no number in `ch14_compliance_case.json` changed) and copied into Table B.1: R01 (the two consultations as pending law, §5.3.7), R03 (an amateur route still needs the space station licence and a licensed control station, §6.4), R13 (CPC-2-6-01 Issue 6: TT&C stations licensed also in amateur bands, 77 and 49 days, engineer's certification), R15 (fee $981.39 on three bands, band count to be confirmed), R25 (the two candidate dates of D19), R35 (ECL item 5400; sellers' end-user statements, which §8.6.1 already said are filed with R35 to R38), R37 (General Export Permit No. 12 for a launch outside the United States), R38 (Notice to Exporters No. 1159 on cloud storage). The register keeps 44 entries and the same classes, so the counts in Chapter 14 and the Appendix B summary stand. Not changed: R20 stays "closed" on the simulator's avoidance procedure, although §12.5.2 says the application must add the decision rule and L2 holds the same item open (L2-DR-10); listed for the owner. The second register for the planned GenCube example is still not written (ruling 8).

## 2026-12-15 — Owner rulings of 15 December 2026: findings recorded between volumes

- **L1-DR-22.** Appendix F: register row R20 marks the D8 avoidance procedure closed while L2 holds it open (L2-DR-10; L2-DR-14 is L2's record of the disagreement). Appendix B row R20 unchanged.
