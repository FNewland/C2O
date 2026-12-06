# Appendix E — Review Criteria Cross-reference

This appendix collects in one place the reviews of the ECSS and NASA lifecycles that the book uses, with their placement, their objectives in brief, the nearest equivalent in the other system, the systems engineering evidence each expects and EOSAT-1's date for it. Chapter 9 develops the review process and the post-Phase-A objectives in full (Table 9.2); Chapters 13 and 14 add the verification and operations content of the later reviews. Objectives are paraphrased from ECSS-M-ST-10C Rev.1 §4.4.3 and NPR 7123.1D Appendix G; the pairing of ECSS and NASA reviews is this book's reading of the two documents, and readers working under either system should go to the documents themselves for the exact criteria.

## E.1 Names that mean different things

Three acronyms are used by both systems for different reviews, and a team that mixes the vocabularies should spell them out.

**Table E.1** — Review acronyms with different meanings in ECSS and NASA usage.

| Acronym | ECSS meaning | NASA meaning |
|---|---|---|
| MDR | Mission definition review (end of Phase 0) | Mission definition review (robotic missions, Phase B, before PDR; also called system definition review, SDR) |
| PRR | Preliminary requirements review (end of Phase A) | Production readiness review (for multiple or series production, Phase C) |
| MCR | Mission close-out review (end of Phase F) | Mission concept review (end of Pre-Phase A) |

*[Source: ECSS-M-ST-10 §4.4.3; NPR-7123 Appendix G; Chapter 9]*

The book uses the ECSS meanings throughout and writes the NASA reviews out in full where confusion is possible.

## E.2 ECSS reviews and their NASA counterparts

**Table E.2** — ECSS project reviews from Phase 0 to Phase F, with the nearest NASA review, the systems engineering evidence and EOSAT-1's date. NASA table numbers are those of NPR 7123.1D Appendix G as cited in Chapter 9.

| ECSS review | Phase | Objective in brief | Nearest NASA review | SE evidence | EOSAT-1 |
|---|---|---|---|---|---|
| MDR | end of 0 | Mission statement and need confirmed; mission requirements released | Mission concept review (KDP A) | Mission statement, stakeholder needs, concept options | D1 study |
| PRR | end of A | Concept feasible; preliminary technical specification and plans; concepts, model philosophy and verification approach selected | System requirements review (end of NASA Phase A) | Preliminary requirements, function tree, Phase A budgets, risk register, cost estimate | D1 study, before 2024-01-08 |
| SRR | during B | Updated technical specification released; preliminary design and verification programme assessed | Mission or system definition review (G-5) | Requirement baseline with rationale and methods; specification tree; first budgets | 2024-03-18 |
| PDR | end of B | Preliminary design verified against requirements; plans, product tree, WBS, specification tree and verification plan released | PDR (G-6); KDP C follows | Allocated baseline; ICDs issue 1; budgets with Phase B margins; trade-off reports; TRL assessment; risk register; SEP; verification plan | 2024-07-15 |
| CDR | end of C | Design final; qualification status of critical processes; AIT and manufacturing planning released | CDR (G-7); production readiness review (G-8) for series | Design baseline; final ICDs; Phase C margins; VCD with planned closure; AIT plan | 2025-03-17 |
| QR | during D | Verification shows design meets requirements with margin; waivers acceptable | No direct equivalent; system integration (G-9) and test readiness (G-10) reviews cover parts | Qualification test and analysis reports; VCD for qualification; NCR and RFW status | 2026-01-19 |
| AR | end of D | Product free of workmanship errors; acceptance data complete; delivery authorised | System acceptance review (G-11) | As-built configuration; FCA/PCA; acceptance test reports; VCD with open lines classified | 2026-05-11 |
| ORR | end of D | Operations procedures validated; teams ready; ground segment accepted | ORR (G-12) | Validated cards; training records; operations requirements verified; operational baseline | 2026-06-22 |
| FRR | E, before launch | Flight and ground segments ready for launch | Flight readiness review (G-13) | Changes since ORR with board decisions; open items closed | 2026-07-27 |
| LRR | E, just before launch | Readiness of launcher, space and ground segments declared; launch authorised | Part of FRR and the launch provider's process | Final status poll | 2026-08-18 |
| CRR | E, after commissioning | Routine operations may start | Post-launch assessment review (G-14) | In-orbit VCD lines closed; commissioning report; baselines | 2026-09-17 |
| ELR | E, end of mission | Useful mission complete; disposal ready | Decommissioning review (G-17) | Thruster starts, firing hours and ΔV remaining against their reserves; lifetime from flight data; disposal and passivation plan | 2028-08-21 (D2 proposes a split, Appendix G) |
| MCR | end of F | Disposal activities complete | Disposal readiness review (G-18) comes before disposal; no NASA review after it | Disposal report; loss-of-signal confirmation; archive and long-tail owner | 2028-10-16 |

*[Source: ECSS-M-ST-10 §4.4.3; NPR-7123 Appendix G; Chapter 9 Table 9.2; dates EOSAT1_EXTENSIONS.md X-07]*

## E.3 NASA reviews with no fixed ECSS counterpart

NASA's life cycle has some reviews that ECSS leaves to project-specific definition (ECSS-M-ST-10C allows a project to add reviews to its own plan).

- **Critical event readiness review (CERR).** Held before a critical event in flight, such as a deployment, an orbit insertion or a disposal burn. For EOSAT-1 the closest practice is the GO/NO-GO poll that precedes each disposal burn on card NOM-014 (O1 Chapter 19).
- **Post-flight assessment review (PFAR).** After a flight event, to assess anomalies and performance. EOSAT-1 covers this in its anomaly reports and periodic in-orbit reviews (O1 Chapters 11 and 17).
- **Test readiness review (TRR).** Before a major test; in ECSS practice the test readiness review is part of the AIT process that V1 describes.
- **Key decision points (KDP A to F).** NPR 7120.5F places management decisions after the life-cycle reviews; a KDP authorises the project to proceed to the next phase. ECSS has no separate decision event: the review board's decision and the customer's acceptance of it play that part.

## E.4 What every review asks of systems engineering

Across both systems, five questions recur at every review from SRR to MCR, and a data pack that answers them with records is most of what a systems engineer brings.

1. **Is the baseline under review identified?** A configuration tag, its contents and its differences from the previous review's baseline (Chapter 6).
2. **Do the requirements still hold?** Requirement status, TBD/TBC count, volatility since the last review, open deviations (Chapter 2).
3. **Do the budgets close with the margins this phase requires?** Mass, power, ΔV, thruster life, data and link against the policy, with history (Chapter 7).
4. **What has been verified, and what remains?** The VCD with planned and achieved closure (Chapter 13).
5. **What could still go wrong, and who owns it?** The risk register, open findings, nonconformances and waivers (Chapter 10).

Appendix D describes how the planned review-pack tool assembles these five answers from the controlled files.
