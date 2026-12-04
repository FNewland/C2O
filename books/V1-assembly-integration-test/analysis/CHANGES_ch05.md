# V1 — Changes, Chapter 5 (Cleanliness, contamination control and ESD)

## 2026-12-01 — First draft (pass 1)

- Read DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, an O1 chapter for voice;
  loaded the systems-engineering, aerospace-phd and aerospace-finalyear skills and read `se-skill/references/lifecycle/phase-integration.md` and the space-environment reference. Configs used: `mcs/limits.yaml`, `subsystems/tcs.yaml` (fpa_envelope), `eps.yaml`, `simulation.yaml`, `mission.yaml`, `payload.yaml`, `commands/tc_catalog.yaml` (TCS_DECONTAMINATION_START), `manual/03_tcs.md`.
- Wrote `chapters/05_cleanliness_contamination_esd.md` (≈ 6 800 words), sections 5.1–5.6 as planned; three worked
  examples (molecular deposit budget, bake-out plan, ESD-test decision); 8 problems with answers.
- Analysis: `analysis/ch05_contamination.py` → `analysis/NUMBERS_ch05.md` (bake margins, Arrhenius equivalence with
  closed-loop check, deposit budget with limiting case, thin-film check and sensitivity, HBM values, bus-voltage
  threshold). Shared helper `analysis/v1b_common.py`.
- Figures: `fig_v1_05_1_contam_paths.py`, `fig_v1_05_2_bakeout.py` (data from the script's JSON), `fig_v1_05_3_epa.py`;
  PNGs at 200 dpi in `figures/out/`; shared style `figures/scripts/_v1b_style.py` (bundled Montserrat).
- Plan deviations: worked example numbering puts the molecular budget (5.1) before the bake-out (5.2) to follow the
  section order; a third worked example (ESD-test decision) added for learning outcome 4. Clause readings of GEVS
  App. B §§2.6.1, 2.6.2, 2.8.1 verified this pass (see SOURCES_ch06.md notes).
- Design-review findings (provisional numbers, last agent renumbers):
  - **V1-DR-51** — 70 °C battery-out bake (V1-X08) exceeds the imager's 65 °C survival rating by 5 K and PA/gyro
    MCS red-high by 5/10 K; recommended 60 °C / 6 h battery-out with TQCM (EXTENSIONS_ch05).
  - **V1-DR-52** — battery-direct bus exceeds the ECSS-E-ST-20 30 V ESD-test omission threshold above 62.5 % SoC
    (32.64 V at separation); recommended S3 arc-free justification, else test.
- House-style pass done (reversal frames, colon reveals, stock words, em dashes, repeated lines).
