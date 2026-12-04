# CHANGES — Chapter 7, Insulation: MLI and low-emittance finishes

## 2026-12-01 — Drafting pass 1 (chapters 5–8 agent)

- Wrote `chapters/07_insulation_mli.md` (≈ 5 300 words): sections 7.1–7.7 as PLAN.md plus §7.2.1 (representing a blanket
  in a network). WE7.1–WE7.3; 6 problems with answers.
- Script `ch07_mli.py`; numbers `NUMBERS_ch07.md`. Figures `fig_S2_07_1_blanket`, `fig_S2_07_2_eps_eff`,
  `fig_S2_07_3_battery_duty`.
- Sources: CR-134477 Eq. (4-14) and TP-1999-209263 read in full (`SOURCES_ch07.md`).
- **Design-review finding S2-DR-51 (provisional nn; to be renumbered by the volume's last agent): battery radiative coupling
  missing from `tcs.yaml`.** With the BPX's own radiation (εA ≈ 0.0245 m², ε 0.80 assumed) the cold-season load-shed heater
  duty rises from 53.6 % to 68.9 % against the GEVS 70 % worst-cold limit. Options in §7.5.2: add the coupling; low-ε
  finish on the battery (recommended, with the coupling added to the model); blanket (52.6 %); more heater power.
  Proposed extension X8 in `EXTENSIONS_ch07.md`. Configuration not changed.
- Interface item (already in PLAN.md): D1 §9.4.7 ε* 0.002 vs ideal 7.25e-4; noted that 0.002 is close to the correlated
  value at ≈ 30 layers/cm.
- Plan deviation: Problem 4 (vent area on ascent) replaced by a penetration problem, because no open source read in this
  pass gives vent-sizing data beyond TP-1999-209263's 48 h requirement; a vent problem can return when a source is found.
- The book's configured battery duty (53.6 %) differs from the simulator's 49.0 %: same origin as the Chapter 6 residuals
  (array extraction under the tumbling model); stated in the text.
