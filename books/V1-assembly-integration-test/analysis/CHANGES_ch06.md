# V1 — Changes, Chapter 6 (Handling, storage and transport)

## 2026-12-01 — First draft (pass 1)

- Wrote `chapters/06_handling_storage_transport.md` (≈ 6 100 words), sections 6.1–6.5 plus §6.2.4 (hazardous
  procedure writing, learning outcome 5); two worked examples (hoisting with sling-loss case; transport shock with
  and without isolators); 7 problems with answers.
- Analysis: `analysis/ch06_handling_transport.py` → `analysis/NUMBERS_ch06.md` (closed-form sling-loss tension
  checked by numerical pendulum integration; SDOF base-excitation shock response checked against the impulsive
  bound; Magnus dew point with the 100 % RH check; inhibit timing; battery drain).
- Figures: `fig_v1_06_1_inhibits.py` (separation timer read from `simulation.yaml`), `fig_v1_06_2_transport_log.py`
  (SYNTHETIC data, labelled on the figure and in the caption), `fig_v1_06_3_shock_response.py`.
- Sources: ECSS-E-ST-32-10 Table 4-2 and clause 4.1.2a read from the open PDF (factors apply to the flight structure,
  not GSE); NOAA-N Prime MIB report verified and added (`SOURCES_ch06.md`, key NOAA-NP-MIB-2004), closing the
  "not yet verified" item. No UN 38.3 / dangerous-goods source was verified (search budget); §6.4.2 states the
  requirement in general terms and assigns it to V2 and L1.
- Plan deviation: the plan's "hoisting factor 2 on limit load; bolt sizing" became a two-question treatment (flight
  structure KQ vs GSE rules) because the standard excludes GSE; the planned propellant question (PLAN Q5) is handled
  by stating the assumption (module loaded and sealed by its supplier) and the effect of the alternative.
- Design-review findings (provisional):
  - **V1-DR-61** — separation timer 1800 s equals the CDS 30 min deployable minimum (zero margin); options
    lengthen to 31 min, demonstrate and accept, or a single ≥ 45 min timer that also removes the RF deviation.
  - Carried, not new: UHF beacon ≈ 31 min, 14 min before the CDS 45 min RF limit (V1-X16, series baseline finding).
- New extension proposed: V1-X61 (provisional) battery storage SoC 50 %, S3 owner (`EXTENSIONS_ch06.md`).
- House-style pass done.
