# CHANGES — Chapter 5, Conduction and contact conductance

## 2026-12-01 — Drafting pass 1 (chapters 5–8 agent)

- Wrote `chapters/05_conduction_contact.md` (≈ 6 200 words): sections 5.1–5.7 as PLAN.md, plus §5.1.3 (board spreading,
  added because the OBC decomposition needs it). Worked examples WE5.1–WE5.4 as planned; 7 problems with answers.
- Scripts: `ch05_conductance.py`, `ch05_fin_panel.py` (run; JSON outputs). Numbers: `NUMBERS_ch05.md`. Time constants
  come from `ch06_network.Model.taus` via `ch06_stiffness.py` so Chapters 5 and 6 share one model.
- Figures: `fig_S2_05_1_network_graph`, `fig_S2_05_2_fin`, `fig_S2_05_3_tau` (scripts in `figures/scripts/`, PNG 200 dpi).
- Sources: new key NIST-CRYO (`SOURCES_ch05.md`); SOA-2022-TH Table 7-3 read and used for per-fastener conductance,
  closing the SOURCES.md gap on joint conductance.
- Extension: X6 basis refined (`EXTENSIONS_ch05.md`); no configured value changed.
- Plan deviations: script names follow the brief's `chNN_` form (plan had `05_conductance.py`); WE5.3 adds a PCB-only
  contrast and a lumped spreading conductance; X6's "six joints at 0.25 W/K" reading replaced by twelve fasteners in series
  with panel spreading.
- Findings (not numbered as design-review findings; conditions passed to the mechanical design): the ±X panel's 1.5 W/K
  needs stiff-surface joints (else ≈ 1.0 W/K); the OBC's 0.6 W/K needs a stack of ≈ 5 boards (or ≈ 3 four-plane boards)
  each with its own path. Both listed for Chapter 11's Monte Carlo and Chapter 14's correlation.
