# Chapter 14 — changes log

## 2026-12-01 — drafting pass (last agent of the volume)

- Wrote `chapters/14_software_pa.md` (≈6 700 words; 8 problems with answers): software as a failure source and configuration data as configurable code (ECSS-Q-ST-80C Rev.2 cl. 3.2.6, 6.2.6.6); Hitomi parameter chain from the JAXA report §5.1.4; Q-ST-80C Rev.2 / E-ST-40C Rev.1 structure; Table D-1 category logic with compensating provisions; E-ST-40C Rev.1 coverage table; verification evidence; single-source pattern and an eight-step upload chain; software problem reports and metrics; EOSAT-1 S19 correction history as a nonconformance record; EOSAT-1 category assignment, FDIR table audit, verification plan and SPAP summary.
- Script `analysis/ch14_sw_audit.py`; numbers in `NUMBERS_ch14.md`; new source NASA-STD-8739.8B verified (`SOURCES_ch14.md`, moves a SOURCES.md §C item to verified); amendment to X6 in `EXTENSIONS_ch14.md`.
- Figures: `fig_d4_14_1_sw_category`, `fig_d4_14_2_upload_chain`, `fig_d4_14_3_s19_history` (14.3 added).
- **Plan deviations.** (1) `14_fdir_table_audit.py` became `ch14_sw_audit.py` and also audits the S19 table and the OBCPs. (2) X6 assignment refined (OBCP 2 and S19 rules 8001–8006 to category B).
- **Design-review findings** (final numbers): **D4-DR-14** OBCP 2 and S19 propulsion rules are compensating provisions → category B under Table D-1 (provisional P14A); **D4-DR-15** S19 rules 1001 and 2004 keep triggers that contradict their descriptions (provisional P14B). Owners S7, O1.
- House-style pass done.
