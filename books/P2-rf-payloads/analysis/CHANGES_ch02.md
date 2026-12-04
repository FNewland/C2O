# P2 Chapter 2 — changes log

## 2026-12-01 — first draft (agent for chapters 1–4)

- Wrote `chapters/02_signals_noise_sensitivity.md` (about 5900 words): sections 2.1–2.6, WE2.1 footprint,
  WE2.2 AIS budget (Table 2.3), WE2.3 Doppler (three routes incl. SGP4 with Earth rotation), WE2.4 cascade;
  8 problems with answers.
- Scripts `ch02_link_budget.py`, `ch02_cascade.py`, `ch02_doppler.py` (+ JSON, Doppler curves NPZ);
  numbers in `NUMBERS_ch02.md`. All H1–H3 values reproduced.
- Figures 2.1 footprint geometry, 2.2 AIS budget, 2.3 cascade, 2.4 Doppler.
- New source (SOURCES_ch02.md): ITU-R P.372-18 (2026), cited qualitatively only.
- Plan deviation: PLAN named `02_doppler_pass.py` using `smo_common.orbit.propagator`; the script uses the
  `sgp4` library directly with a GMST rotation on the sim's 6371 km sphere, to avoid importing GPL sim code
  into the CC BY volume's analysis. Ship site 60° N 20° W chosen (North Atlantic).
- Added an antenna-temperature sensitivity (Table 2.1): horizon margin reaches zero at T_ant = 2848 K. Not a
  design-review finding; flagged as a risk to be closed by an orbital VHF noise measurement source.
- WE2.4 shows SAW-first costs 1.99 dB; Chapter 4 resolves the linearity side with a pre-LNA LC low-pass.
