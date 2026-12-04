# CHANGES — Chapter 1 (drafting pass, 2026-12-01)

- Wrote `chapters/01_sun_solar_cycle.md` (about 7 400 words): §1.1–1.6 per PLAN, summary, 8 problems with answers.
- Data cached once in `analysis/data/`: GFZ Kp/ap/Ap/SN/F10.7 file, NRCan fluxtable, SWPC predicted and observed
  solar-cycle JSON (all downloaded 2026-12-01). CelesTrak SW-All.csv could not be fetched (proxy tunnel closed);
  the GFZ file carries the same F10.7 and Ap series and replaces it for Chapter 1.
- Read the ECSS-E-ST-10-04C Rev.1 PDF in full for clauses 5, 6, 8, 9 and Annexes A, B, I (see SOURCES_ch01.md); the
  chapter quotes its Tables 6-2, 6-3, 6-4, eq. 6-1/6-2, Table B-2 and eq. B-1.
- Analysis `analysis/ch01_activity_cases.py` (+ shared `analysis/ch01_04_common.py`); numbers in NUMBERS_ch01.md.
  Checks: NRCan vs GFZ epoch value; obs/adj ratio vs inverse-square geometry; cycle dates vs ECSS Table B-2;
  TSI perihelion/aphelion vs ECSS Table 6-2.
- Figures: `fig_d3_01_1_chain`, `fig_d3_01_2_cycle`, `fig_d3_01_3_kp_hist` (renumbered in order of first citation) (scripts in `figures/scripts/`, shared style
  `style_d3_ch01_04.py`; Montserrat is installed only as a variable font, which matplotlib renders at its thinnest
  weight, so DejaVu Sans is used).
- New source KOPP2011 (SOURCES_ch01.md).
- **Design-review finding D3-DR-01 (provisional):** X-5 activity cases 70/140/200 sfu, Ap 15 (series baseline)
  differ from ECSS-E-ST-10-04 cl. 6.2.2b / Table 6-3 fixed values (65/140/250, Ap 0/15/45). Options in §1.6:
  (a) adopt Table 6-3 for fixed-value analyses plus a forecast sequence for lifetime; (b) record a tailoring;
  (c) use Table A-1 sequence. Baseline kept; 250 sfu to be shown as sensitivity where high activity drives a result
  (Chapters 10, 14 — other agents). For the editor.
- Observation: September–November 2026 observed monthly F10.7 ran at or below the lower edge of the SWPC 75 % band.
- House-style pass done (reversal frames, announced counts, "which is why" closers removed; no em dashes in prose).
