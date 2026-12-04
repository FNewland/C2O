# S7 Chapter 7 — changes log

## 2026-12-01 — first draft

Written: `chapters/07_time.md` (about 5714 words); `analysis/ch07_clock_budget.py` (uses the simulator's CucTime and
TCScheduler as second routes) and its JSON; `analysis/NUMBERS_ch07.md`; `analysis/SOURCES_ch07.md` (IERS-LS, verified
by download 2026-12-01); figures `fig_s7_07_1_cuc`, `fig_s7_07_2_offset`, `fig_s7_07_3_s11`.

Worked examples: WE7.1 drift budget (1.037 / 2.074 / 43.2 s/day; 23.1 h / 11.57 h to 1 s); WE7.2 CUC (15.259 µs,
roll-over 2136-02-07, P-field 0x2E, encoded instant checked against CucTime); WE7.3 missed NOM-008, 6.22 s early (6.0 s
by TCScheduler route). Also: correlation budget, leap seconds, clock-step behaviour of S11.

Design-review findings (provisional):
- **S7-DR-71** S11: whole-second tags; capacity 256 not enforced (300 of 300 accepted); due activities released in insertion order; no time-shift or expiry.
- **S7-DR-72** Autonomous GPS re-acquisition steps the clock with no AOCS 5 s guard and no event threshold; the guard's event reuses 0x020F (catalogued AOCS_MODE_RESTORED, INFO). The time manual §7 also names 0x020F for the forced SAFE_BOOT.
- **S7-DR-73** Wire epoch labelled J2000 is 12:00 UTC, 64.184 s after J2000.0 (TT); CUC arithmetic ignores the 5 leap seconds since the epoch; time scale undeclared.
- **S7-DR-74** Reboot resets the clock to the epoch; the S11 schedule survives the reboot and fires overdue activities in one burst at the next set.

Plan deviations: script `ch07_clock_budget.py` (plan: `07_clock_budget.py`); WE7.3's plan check "sign convention of O1
Ch. 3 §3.6.4" is met through the time manual §10 and O1 Ch. 3; the WE numbering follows the plan.
