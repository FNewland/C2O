# S8 Chapter 14 — Changes

## 2026-12-01 — Pass 1: first draft (agent S8d)

- Wrote `chapters/14_rf_verification.md` (about 7 900 words): sections 14.1–14.7 as PLAN.md; Worked examples 14.1 (RVM using Chapter 1's RF-01…RF-16 plus derived requirements), 14.2 (conducted sensitivity chain, uncertainty ±0.46 dB, guard-banded levels −120.5 / −125.3 dBm), 14.3 (far-field distances and chamber size), 14.4 (compatibility test: levels, symbol rates, numpy BPSK test-set check); 8 problems with answers.
- Scripts: `ch14_test_uncertainty.py`, `ch14_chamber_size.py`, `ch14_problems.py`. Numbers in `NUMBERS_ch14.md`.
- Figures: `fig_s8_14_1_test_flow.py`, `fig_s8_14_2_sensitivity_setup.py`, `fig_s8_14_3_chamber.py`, `fig_s8_14_4_compat.py`.
- Reconciled with Chapter 8: adopted its far-field rule max(2D²/λ, 10λ, 10D) (first draft used 3λ); whole-6U S-band 4.42 m (chamber ≈ 6.4 m), UHF 6.85 m; script cross-checks ch08_far_field.json to 1 mm. Frequency spare cited from Chapter 2 (8.1 kHz BOL, 2.0 kHz EOL).
- Plan deviations: compatibility test demodulation with satlink-rx / gr-satellites described, not run (satlink-rx absent; gr-satellites not installed); test-set check simulated instead. CCSDS 412.0-G-1 not cited (unverified).
- No new finding.
