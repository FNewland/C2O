# P2 Chapter 11 — changes log

## 2026-12-01 — first draft (agent for chapters 9–12)

- Wrote `chapters/11_gnss_reflectometry.md` (about 5450 words): sections 11.1–11.8, WE11.1 specular points
  under EOSAT-1 for one orbit (3.34 mean with incidence < 45°, 2–5; analytic cap estimate 3.52; Snell residual
  0.0003°), iso-delay/iso-Doppler geometry (1-chip radius 17.34 km flat, 16.09 km spherical), glistening zone
  (145 km at mss 0.02), first-principles geometric-optics DDM, WE11.2 SNR (−5.6 dB per 1 ms, 9.4 dB after
  1000 looks with 6 dBi) with energy-conservation check (0.18 dB from the flat-mirror limit) and CYGNSS
  scaling check (+8.0 dB for 14 dBi at 510 km); altitude scaling (waveform −1.91 dB vs 1/h −1.93 dB; peak bin
  −1.10 dB); DDM calibration section (Table 11.1); accommodation and data volume; 8 problems.
- Script `ch11_gnssr.py` (+ JSON); `NUMBERS_ch11.md`.
- Figures 11.1 geometry and iso-delay/iso-Doppler contours, 11.2 simulated DDM, 11.3 specular tracks.
- Plan deviations: DDM computed for the nadir geometry only (flat local plane, receiver Doppler only); the
  ZV-type model is coded from the geometric-optics σ0 with Gaussian slopes, with |R|² and mss as assumptions.
  Added Section 11.5.1 (calibration) and verification table (Table 11.2).
- Observations for a future variant (not baseline findings): a 6 dBi L1 nadir antenna needs 85 % of the
  −Z face (imager, radiator and nadir S-band patch already there); full DDMs (258.5 MB/day) would take 70 %
  of the HIGH daily capacity.
- No new extensions; no design-review finding against the baseline. House-style pass done.
