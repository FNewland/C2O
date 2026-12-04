# S2 Chapter 12 — change log

## 2026-12-01 — Drafting pass 1 (chapters 9–12 agent)

- Wrote `chapters/12_obc_thermal_case.md` (about 6 200 words): the OBC study as a design story — zone model and hand
  checks, single-node mode balance, the network and an independent check of it, re-based limits, survival heater,
  cold soak and heater authority, operations consequences, lessons for simulator fidelity; WE12.1–WE12.4; 7 problems.
- New scripts: `analysis/ch12_obc_zone.py`, `analysis/ch12_obc_modes.py`, `analysis/ch12_obc_soak.py`; numbers in
  `analysis/NUMBERS_ch12.md`. Figures `fig_S2_12_1_obc_models`, `fig_S2_12_2_k_per_w`, `fig_S2_12_3_soak`.
- Fig 12.1 uses this volume's harness traces (independent reproduction) instead of the study's `summary.json`
  traces; the zone-model trace is recomputed from its equation.
- Soak sequence uses whole orbits (3 off = 4.7 h, 4 on = 6.3 h) vs the study's 4 h / 6 h; stated in the text.
- The zone-model orbit swing is 1.64 K by closed form and integration; the study's 1.8 K was an estimate.

### Design-review findings (provisional numbers)

- **S2-DR-93 — the simulator discards the array's surplus electrical power.** `tcs_basic` subtracts each face's full
  MPP output (published by `eps_basic`) from its absorbed heat regardless of load; orbit-average surplus leaving the
  model: 27.1 W nominal, 40.0 W safe, 12.9 W shed, 11.0 W hot. An energy-conserving convention makes the structure
  4.1–5.8 K warmer (cold/nominal cases) and 1.6 K (hot). The engine's energy check closes because it counts absorbed
  heat after the subtraction. Options: curtail array output in EPS and leave the remainder as panel heat (physical
  fix); document as a deliberate cold bias; use sim convention for cold and energy-conserving for hot cases (as Ch 11)
  until TB correlation. Owner S2 with S3; relevant to PLAN.md Q7.
- **S2-DR-96 — OBC red-high limit above the iOBC rating** (series-baseline item; PLAN.md Q3). Red +70 / yellow +60 °C
  vs +65 °C AFT; worst design temperature +50.2 °C (pred +40.2 + 10 K). Recommended red +60 / yellow +55 °C
  (affects `mcs/limits.yaml` 0x0406, S12 0x0406, `tcs.yaml event_thresholds.obc`, manual 03/08, EN/FR cards); or
  name a part rated ≥ +75 °C and re-base the envelope.
- Open item (not numbered): harness vs engine safe-mode difference of 8 K (structure/OBC warmer, imager colder in the
  harness) attributed to the COARSE_SUN roll; to be resolved from `aocs_basic` before SAFE-C is used at CDR.
