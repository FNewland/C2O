# Change log — Chapter 12 (drafting pass 2026-12-01 to 2026-12-03)

- Wrote `chapters/12_lifecycle_impacts.md` (about 5 100 words): §12.1–12.7; WE 12.1 (goal, scope, FU,
  boundary), WE 12.2 (launch share over five Transporter missions, two allocation rules, dedicated Electron),
  §12.7.3 re-entry products, WE 12.3 (ground segment energy; reproduces the 103 passes in 48 h of orbit.yaml);
  8 problems.
- New analysis: `analysis/ch12_lca_screen.py` → `ch12_lca_screen.out.json`; `NUMBERS_ch12.md`. Launch data
  from the Barker2024 Zenodo dataset (Falcon 9 / Electron propellant, kerosene primary EIs); payload masses
  from GCAT (new source GCAT2026 in SOURCES_ch12.md).
- Figures: fig_l2_12_1_boundary (diagram), fig_l2_12_2_screening (ranges by phase).
- Plan deviations: T5 `tools/lca_screen/` does not exist; script used. Launcher fixed to the series
  baseline (Falcon 9 Transporter rideshare) pending V2. X-9 dispenser share assumed 5 kg (0–10 kg sensitivity);
  no new extension proposed. Manufacturing not quantified (no open inventory; open question 5 stands).
  Ferreira2024, Gainska2026 and Zabeo2025 could not be fetched (publisher blocks) and are cited only for what
  SOURCES.md records; ISO 14040/14044 named as further reading only, not verified.
- No design-review finding raised.
- Style pass done.
