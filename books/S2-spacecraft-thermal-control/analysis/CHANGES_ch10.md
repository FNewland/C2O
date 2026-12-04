# S2 Chapter 10 — change log

## 2026-12-01 — Drafting pass 1 (chapters 9–12 agent)

- Wrote `chapters/10_variable_storage_devices.md` (about 5 500 words): PCM energy balance and melt fraction,
  enhancers and cycling, louvres and variable-emittance radiators with the emittance-ratio equation, thermal switches,
  cooler COP/Carnot/TEC limit and the lift quadratic, the cooler's bus cost, and the imager device trade;
  WE10.1–WE10.3, survival-heater sizing, weighted trade with weight sensitivity; 6 problems.
- New scripts: `analysis/ch10_cooler.py`, `analysis/ch10_pcm.py`, `analysis/ch10_vardevice.py`; numbers in
  `analysis/NUMBERS_ch10.md`. Figures `fig_S2_10_1_cooler`, `fig_S2_10_2_pcm`, `fig_S2_10_3_trade`.
- Source use: SSC21-P2-06 re-fetched (one WebFetch of the open PDF) to read the PCM melt temperatures and latent heats;
  no new reference added (see `SOURCES_ch10.md`).
- Plan deviations: WE10.2 uses octadecane/eicosane published latent heats quoted by SSC21-P2-06 and concludes no PCM
  is needed; WE10.3 is a parametric emittance study (device-specific ε values were not taken from SSC19-Carvey,
  whose page was not re-read; only its ~25 °C switching temperature is used).
- Findings: the imager survival trade feeds S2-DR-94 (Ch 11). Design guidance (not a baseline problem): a passive
  variable-emittance radiator switching near 25 °C would be closed in nominal operations and cost the FPA cooler its
  setpoint (floor −11.3 °C at ε_white 0.5).
