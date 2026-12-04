# CHANGES — Chapter 8, Radiators and heat transport

## 2026-12-01 — Drafting pass 1 (chapters 5–8 agent)

- Wrote `chapters/08_radiators_heat_transport.md` (≈ 6 000 words): sections 8.1–8.7 as PLAN.md. WE8.1 (with an added
  heat-pipe example WE8.1a), WE8.2, WE8.3; 7 problems with answers.
- Script `ch08_imager_radiator.py`; numbers `NUMBERS_ch08.md`. Figures `fig_S2_08_1_radiator`, `fig_S2_08_2_hp_limits`,
  `fig_S2_08_3_island`.
- Island model reproduces the simulator's imager and −Z panel within 0.15 K in three cases; lift law reproduces the three
  values quoted in tcs.yaml.
- **Design-review finding S2-DR-52 (provisional): imager below its −25 °C survival limit in the cold-season load shed**
  (simulator mean −26.7 °C, min −30.8 °C; book network −29.0 °C). This is the S2-owned finding named in the series baseline.
  Options: 1.89 W survival heater (holds −15 °C); keep the imager in standby during load shed (2.4 W, −11.4 °C;
  recommended); couple to frame (0.64 W/K); variable-ε radiator (Ch. 10); waiver. Configuration not changed.
- **Design-review finding S2-DR-53 (provisional): FPA cooler heat not routed in the thermal network.** The FPA node exchanges
  only C dT/dt with the imager, while the lift law assumes 26.2 W pumped through UA 0.833 W/K. Routed physically the imager
  would sit at −10.0 °C (26 K colder); with a physical parasitic (0.05 W/K, assumed) at +9.3 °C. Options: keep as a
  documented teaching abstraction (recommended now); route with configured UA; physical cold-finger model (P1 to own).
- Assumptions: ammonia properties at 20 °C rounded and unsourced (labelled in text and NUMBERS; a property source is a
  SOURCES gap); X3 EOL Δα still the +0.05 placeholder, used only as a labelled sensitivity (Problem 8.4).
- Open: ECSS-E-ST-31-02C Rev.1 (2015) page not checked; text cites the listed edition and says Rev.1 replaces it.

- Note for the renumbering agent: S2-DR-52 is the same finding as Chapter 1's provisional S2-DR-02 and Chapter 11's
  S2-DR-94 (imager survival); merge them under one number. Chapter 8 holds the sizing of the options.
