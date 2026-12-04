# P2 Chapter 4 — changes log

## 2026-12-01 — first draft (agent for chapters 1–4)

- Wrote `chapters/04_rf_front_ends.md` (about 5700 words): sections 4.1–4.8, WE4.2 spur search, WE4.1
  blocking with pre-LNA filter sizing and level diagram; 8 problems with answers.
- Script `ch04_front_end.py` (+ JSON); numbers in `NUMBERS_ch04.md`. IM3 formula checked against a
  numerical two-tone simulation (agreement 10⁻⁷ dB); spur search checked by brute force and by the 12.5 MHz
  gcd lattice argument.
- Figures 4.1 architectures, 4.2 SFDR, 4.3 spur chart.
- New source (SOURCES_ch04.md): ECSS-Q-ST-30-11C Rev.2 (derating). MC-PSA4 data sheet re-fetched for OP1dB,
  OIP3 and absolute maxima.
- Design-review findings (provisional numbers):
  - **P2-DR-04** UHF beacon (1.0 W, 20 dB assumed isolation) drives the unprotected AIS LNA 12.0 dB into
    compression 2880 times a day; S-band at 5 W within 2.3 dB of compression. Recommended: seventh-order LC
    low-pass (230 MHz) ahead of the LNA; costs 0.30 dB, T_sys 397.9 K (meets IR-RF-01's 400 K with 2.1 K
    to spare); proposed E3 change in `EXTENSIONS_ch04.md`; measure isolations.
  - **P2-DR-05** OBC 80 MHz clock 2nd harmonic at 160.000 MHz, 1.975 MHz from AIS 1 inside the preselector
    passband; recommended: radiated-emission limit IR-EMC-01, verified on the integrated spacecraft.
- Plan deviations: PLAN's WE4.1 check "two-tone simulation in smo_rfsim" done with an own numpy simulation
  (no GPL import). PLAN problem 6 ("lowest IM order within 2 MHz of 1090 MHz") has no answer below order 30;
  reframed as the lattice problem (nearest grid point 1087.5 MHz at order 100).
- Note for Chapter 1/IR-RF-01: with the recommended filter the T_sys margin to 400 K is only 2.1 K
  (max filter loss 0.32 dB); the editor may relax IR-RF-01 to 420 K.
