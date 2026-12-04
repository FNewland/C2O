# S6 Chapter 8 — change log

## 2026-12-01 — First draft
- Wrote `chapters/08_radiation_mitigation.md` (≈ 6 500 words): protection hierarchy, EDAC/scrub Poisson model and T² law, MBU/interleaving, TMR with voter and common cause, latch-up protection sizing, watchdog/reboot ladder, fault-to-telemetry map; 3 worked examples, 4 figures, 8 problems.
- Script `ch08_mitigation.py` (PLAN's `08_scrub`, `08_tmr`, `08_sel_threshold` merged), `ch08_problems.py`. Baseline H3d (1.58e5 yr) and H3e (0.7 words, 2 yr) reproduced.
- **Plan deviations.** `tools/seu-scrub` does not exist; own scripts. WE8.2 uses an assumed power tree (no OBC board design yet); assumptions listed in NUMBERS_ch08.md and EXTENSIONS_ch08.md (E11).
- **Design-review findings (provisional numbers):**
  - S6-DR-27 The OBC needs its own latch-up protection: `obc` line unswitchable, and a 200 mA latch-up is a 26 mA step at the line, inside the 36 mA spread from battery voltage.
  - S6-DR-28 `reboot_count > 4` emergency counts since deployment; P(emergency from accumulation over 3 yr) = 0.71 at 2 isolated reboots/yr. Relates to inconsistency I3, which the chapter explains as two compatible mechanisms.
  - S6-DR-29 `seu_count` limits yellow 10 / red 50 on a never-reset counter go red 3.86 days after boot at the simulator rate.
- **Cross-volume item.** Scrub period 20 min (S6 E2) vs 24 h (D3 X-3): both acceptable on the analysis; editor to pick one value for the series.
- **Observation.** `last_reboot_cause` has no code for a power-protection trip; proposed in E11.
