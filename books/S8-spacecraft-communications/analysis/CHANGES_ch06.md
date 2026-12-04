# S8 Chapter 6 — drafting log

## 2026-12-01 — first full draft (agent S8b)

- Wrote `chapters/06_transceivers.md` (about 6 600 words): sections 6.1–6.6, five worked examples (6.1–6.5 as PLAN), 8 problems with answers, specification table 6.2.
- Scripts: `ch06_receiver_spec.py`, `ch06_acquisition.py`, `ch06_phase_noise.py` (also ranging and redundancy numbers), `ch06_problems.py`. Numbers in NUMBERS_ch06.md.
- Figures: `fig_s8_06_1_architectures.py`, `fig_s8_06_2_level_diagram.py`, `fig_s8_06_3_acquisition.py`, `fig_s8_06_4_phase_noise_loss.py` (fourth figure added).
- No new references. Proposed extensions in EXTENSIONS_ch06.md (E5a–E5d).

### Findings / notes (no new DR)
- E5 quotes the TCXO offset as ±4.4 kHz (2200 MHz); the receiver-window figure is ±4.05 kHz at 2025 MHz. With 1 ppm/yr ageing the ±60 kHz window guard is 2.49 kHz at 3 years and negative at 5 years: recommend EOL specification, ageing requirement, or ±65 kHz.
- NUMBERS.md N3's 649 K is the receiver-input value (728.5 K at antenna port); same G/T −25.6 dB/K.
- rfsim 10 Hz Wiener linewidth requires B_L ≳ 300 Hz at 4 kbit/s (0.15 dB loss); 100 Hz loop costs 1.39 dB; small-angle formula under-predicts (0.34 dB).
- Non-coherent pair (E6, N5) retained; coherent option documented (2025.833 MHz).
- For Ch 13 author: E11 quotes −135 dBm as −10 dB below the receiver noise floor in 4 kHz; the floor computed here is −134.46 dBm, so −10 dB would be −144.5 dBm (ch13_desense.py appears to address this).
