# CHANGES — Chapter 3, The launch environment as an interface

**2026-12-03, first drafting pass.** Wrote `chapters/03_launch_environment.md` (about 6 350 words), sections 3.1–3.7 and worked example 3.8. Script `analysis/ch03_env_levels.py` uses the C2O tool `tools/testlevels` (T5) for PSD integration, the protoflight envelope, Miles/exact SDOF and spectrum enveloping, with an independent log-log integration of its own. Figures 3.1–3.3.

Series baseline applied: protoflight random level is the 8.19 grms envelope of MPE + 3 dB and GEVS workmanship (series baseline / S1 E-03), which supersedes the plan's headline "7.87 grms protoflight" (H6c); 7.87 grms is kept as the MPE + 3 dB component. Plan's H6d location corrected: the worst shortfall (−4.43 dB) is at exactly 925 Hz (break point); the volume NUMBERS.md 924 Hz is a frequency-grid artefact — editor to update H6d.

Added content not in the plan: venting under the RPUG pressure-decay rate (compressible orifice model, Table 3.4) with a 50 % free-volume assumption; acoustic rms pressure; shock pseudo-velocity; lateral QSL against EXOpod clamping force (question for the dispenser provider, recorded in text).

Design-review finding (provisional):
- **V2-DR-04 — Bought units with GEVS-workmanship-only evidence do not cover the rideshare protoflight level** below 60 Hz and above 667 Hz (−4.43 dB at 925 Hz). Options: specify the envelope in unit procurement (Ch 6); accept by analysis with S1 transmissibility; delta-test.
