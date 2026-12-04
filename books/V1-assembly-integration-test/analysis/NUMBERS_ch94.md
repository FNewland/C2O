# V1 Appendix D — Number log

Script: `python3 books/V1-assembly-integration-test/analysis/ch94_derivations.py` (writes `ch94_derivations.json`).
Spacecraft inputs read from `00_baseline_check.json`. Run 2026-12-01.

| ID | Derivation | Closed form | Independent route | Agreement |
|---|---|---|---|---|
| D.1 | Log–log ASD integration, GEVS workmanship | 6.789 grms (segments 1.50, 16.80, 27.79 g²) | numerical 200 001-pt log grid 6.789 grms | exact to 4 figures; n = −1 special case 27.73 g² |
| D.2 | +3 dB | ASD × 1.995, grms × 1.4125 | convention ×2 → √2 = 1.4142 | 0.1 % |
| D.3 | Miles, f_n 150 Hz, Q 10, 0.04 g²/Hz | 9.708 grms; 3σ 29.1 g; z_rms 0.107 mm | numerical SDOF 9.715 (20–2000 Hz), 9.757 (unbounded); z_rms 0.107 mm | 0.5 % (numerator term) |
| D.4 | Sine displacement 1.875 g at 5 Hz; crossover 12.7 mm | 18.63 mm; 6.056 Hz | velocity route 18.63 mm; back-substitution 12.70 mm | exact |
| D.5 | Radiative τ; settle 1 K of 10 K | 2.15 h; linear τ ln 10 = 4.71 h | nonlinear ODE 4.57 h | 3 %; reproduces H4.4, H4.5 |
| D.6 | Dipole field 0.01118 A·m² at 1 m; torque at 30 µT | 2.236 nT axial, 1.118 nT equatorial; 3.35 × 10⁻⁷ N·m | finite-difference gradient 2.236 nT | exact; reproduces H6.4–H6.6 |
| D.7 | Doppler-rate at TCA, overhead pass, 513 km | ρ̈ = 104.459 m/s²; 766.6 Hz/s at 2200 MHz | central difference of ρ(t) 104.459 m/s² | exact to 5 figures |
| D.8 | Zero-error bits for 10⁻⁵ at 95 % | 2.9957 × 10⁵ (Poisson) | exact binomial 2.9957 × 10⁵ | fifth figure |
| D.9 | Timer setting 1 % | 45 min: 2727.3 s; 30 min: 1818.2 s | T/(1 − δ) | – |
