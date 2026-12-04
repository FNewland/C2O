# V1 Chapter 4 — changes log

## 2026-12-01 — first draft (pass 1)

- Wrote `chapters/04_ait_flow_facilities.md` (about 5 800 words): sections 4.1–4.5, worked example 4.1 (shaker sizing: 2.01 kN rms / 6.02 kN 3σ random; sine displacement-limited below 6.06 Hz on a 25.4 mm stroke), worked example 4.2 (CPM schedule: 85 working days, critical path through FlatSat and flight software then the environmental chain), Tables 4.1–4.3, Figures 4.1–4.3, 8 problems with answers.
- Scripts `analysis/ch04_shaker_sizing.py` and `analysis/ch04_ait_schedule.py` (prototype of optional `tools/aitplan`); numbers in `NUMBERS_ch04.md`.
- **Deviation from PLAN.md.** The plan gave the shaker result as "≥ 6 kN, ≥ 25.4 mm p-p". The chapter confirms ≥ 6 kN (3σ random, governing) and shows that 25.4 mm p-p suffices for random (1.47 mm p-p at 3σ) but a full 5 Hz sine needs 37.3 mm p-p; with 25.4 mm the sine is displacement-limited below 6.06 Hz.
- Activity durations are stated planning assumptions; the TVAC activity uses the 104.7 h chamber time of Ch. 3.
- Integration tree data are held in `ch04_ait_schedule.py` (`INTEGRATION_TREE`), not in `analysis/data/eosat1_integration.yaml`.
- Facilities kept generic (PLAN.md Q7 open).
- Nothing outside the named files was changed. No git commit.
