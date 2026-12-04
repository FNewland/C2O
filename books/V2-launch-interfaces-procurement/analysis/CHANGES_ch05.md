# Changes — Chapter 05

## 2026-12-03 — Drafting pass (agent V2b)

- Chapter 5 — ICDs and the launch documentation set (chapters/05_interface_control_documents.md, 7 027 words). Script ch05_icd.py generates the 29-line EOSAT-1 ICD (Table 5.3) from configs: 4 TBD, 6 TBC, 1 non-compliance; closure rate 1.67 items/month. Figures fig_v2_05_1_document_tree, fig_v2_05_2_deliverables. Finding **V2-DR-51** (provisional): configuration states separation SoC twice (simulation.yaml 90 % vs engine.py 95 %) and the timer-period power state twice (simulator all off vs manual OBC+RX on), so two ICD lines cannot be filled with one value; options in §5.7.6. Plan deviation: none of substance; IID expanded as Interface Identification Document after checking the ECSS page.
- Read DRAFTING_BRIEF, series baseline, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, O1 ch. 12; loaded the three skills and the SE references (requirements, configuration management, specialty engineering, cost estimation, ECSS SE). Verified against [SXRPUG] v11 and [CDS14] text by WebFetch on 2026-12-01.
- Numbers in NUMBERS_ch05.md; text checked against script output. House-style pass done (reversal frames, announced counts, stock words, em dashes ≤ 1 per 1 000 words in prose).
- No files outside the volume touched; no git operations.
