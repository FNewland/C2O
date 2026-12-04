# S4 Chapter 8 — Changes log

## 2026-12-01 — First drafting pass (agent, chapters 5–8 batch)

- Wrote `chapters/08_mekf.md` (about 5 600 words): MEKF derivation (error state, F, Φ, Q, tracker and vector updates, Joseph form, reset), steady-state accuracy by three routes, NEES Monte Carlo, gate, outage growth with an exact Gauss–Markov closed form, line-by-line reading of `MEKF6`, other filters; five worked examples, 5 figures (one more than planned: Fig 8.5), 5 tables, 8 problems with answers.
- Script `analysis/ch08_mekf.py` (imports `MEKF6` read-only; 50-run Monte Carlo against an independent truth model; full-model runs via `ch06_simrun.py`; the corrected vector update is patched in memory only, `sim/` is not edited); figures `fig_S4_08_{1..5}_*.py`. Numbers in `analysis/NUMBERS_ch08.md`.
- Plan deviations: the planned `sim_mekf_montecarlo.py` / `sim_eclipse_coast.py` are folded into `ch08_mekf.py`; the Farrenkopf-type steady state is derived in the chapter (continuous closed form) and checked by DARE and by iterating MEKF6 instead of being deferred to Appendix D.

### Design-review findings (provisional numbers)

- **S4-DR-81** MEKF6 covariance optimistic against the simulator's own truth: 50-run NEES 10.45 (band 2.36–3.72); matched-truth case 2.99. Cause: static ST misalignment (19.3″) and correlated LF error treated as white and averaged; gyro floor (S4-DR-53) adds NEES 4.49 on its own. 15 % of axis samples outside 3σ in a full-model orbit. Budget still met (99.73 % actual 0.0171° < 0.05°). Options: calibrate misalignment, consider-term knowledge (0.0263° with the floor), LF states.
- **S4-DR-82** `MEKF6.update_vector` innovation (b̂ × b̃) is inconsistent with H = [b̂×]: corrections are rotated 90° about the observed vector (1° about X gives 1° about Y). Static two-vector test diverges to 137° (corrected: 0.022°). In COARSE_SUN without a tracker the eclipse knowledge error is 37.14° RMS, max 57.9° (corrected: 1.05°, 13.4°); sunlit arcs are rescued by TRIAD snaps. One-line fix: innovation b̃ − b̂ with the same H. Highest-priority finding of the batch for the simulator owner and for O1 (knowledge in eclipse without a tracker should be treated as invalid until fixed).
- Minor (in text, no DR): MEKF6 does not rotate the NEA matrix for ST2's canted boresight; omits Q cross terms (4.4e-7 relative, negligible) and the reset Jacobian (negligible).
- Figure numbers follow order of appearance in the text; the script's internal WE labels (WE8.2 coast, WE8.3 NEES) differ from the text's (WE8.2 NEES, WE8.3 gate, WE8.4 outage); NUMBERS_ch08.md maps them.
