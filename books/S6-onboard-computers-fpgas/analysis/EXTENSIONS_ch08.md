# S6 Chapter 8 — EOSAT-1 extension proposals

## E2 (confirmation) — scrub period 20 min
Kept: at quiet rates MTBUE 1.58 × 10⁵ yr; expected 6.6 × 10⁻⁵ uncorrectable words per worst-week SEP event; 0.070 % of SDRAM bandwidth. D3 X-3's 24 h gives 4.8 × 10⁻³ per worst-week event (also acceptable). Editor to reconcile with D3.

## E11 — OBC power tree and latch-up protection (new)
- **Value.** `[ASSUMPTION]` 1.8 V core rail 1.0 W and 3.3 V rail 1.6 W from point-of-load converters (η = 0.87, 3.0 W in); every commercial non-SEL-immune part (SDRAM, flash, transceivers) on its own current-limited switched branch; SDRAM branch trip 200 mA (normal 70–130 mA, latch-up ≥ 270 mA), detection blanked 2 ms at switch-on or soft-start ≥ 3.1 ms, response ≤ 15 µs, off time 20 ms; trip reported as a new `last_reboot_cause` code.
- **Reasoning.** The `obc` line is unswitchable (`eps.yaml`) and a latch-up is invisible at the line (26 mA step vs 36 mA spread over 24–33.6 V); finding S6-DR-27.
- **Interfaces.** S3 (*Spacecraft Power Systems*) for option (c), an EPS heartbeat-driven cycle of the obc line; S7 and O1 for the new reboot cause.

## E12 — Reliability placeholders `[ASSUMPTION]`
Module 2 000 FIT (as Ch 2 WE2.1), voter 100 FIT; replace with D4 parts-count values.
