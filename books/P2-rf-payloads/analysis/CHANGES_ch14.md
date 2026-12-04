# P2 Chapter 14 — changes log

## 2026-12-03 — first draft (agent P2d)

- Wrote `chapters/14_calibration_test_verification.md` (≈7800 words): sections 14.1–14.8; WE14.1 verification matrix
  for Table 1.5 (Table 14.1); WE14.2 Y-factor with uncertainty budget; WE14.3 PER curve from synthesised AIS with
  Doppler, oscillator error and IQ imbalance; antenna range, EMC/self-compatibility, TVAC via `tools/testlevels`,
  radiometer and radar calibration, in-orbit calibration; 9 problems with answers.
- Scripts `ch14_yfactor.py`, `ch14_per_curve.py` (+ JSON); `NUMBERS_ch14.md`. Figures 14.1 verification flow,
  14.2 Y-factor set-up, 14.3 PER curve.
- Closes assumption A3: 20 % PER at C/N 9.9 dB (sensitivity −118.8 dBm, horizon margin 8.7 dB).
- Plan deviations: PER simulation in numpy (no `smo_rfsim` GPL import), as Chapters 2, 4 and 6. Theoretical-GMSK check
  replaced by the MSK limiting case against Q(√(2Eb/N0)) plus a paired-error PER check. Tool used: `tools/testlevels`
  (T5) for TVAC ranges and cycle counts.
- New design-review findings (final numbers): **P2-DR-09** IR-RF-01 (400 K) unverifiable by Y-factor with the
  P2-DR-04 filter (2.1 K margin vs ±18 K for ±0.2 dB ENR); recommend 420 K + end-to-end sensitivity requirement.
  **P2-DR-10** protoflight TVAC range −30..+60 °C equals IR-THM-01 non-operating limits (zero margin); owner S2.
- No new sources (GEVS, MIL-STD-461, ECSS-E-10-02/-03, -20-07, AISCATCHER, PYMODES, BLACKWELL2018 already verified).
