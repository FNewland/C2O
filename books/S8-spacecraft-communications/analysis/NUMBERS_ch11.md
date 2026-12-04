# NUMBERS — Chapter 11 (Accommodation)

Run 2026-12-01. Element model E2; positions geometry.yaml; 2200 MHz.

| Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| Patch separation 0.3735 m = 2.74λ; XY projection 0.0743 m (0.545λ) | | C | ch11_two_patch.py, ch11_coverage_stats.py | geometry.yaml | |
| E2 normalisation 1.051 (+0.22 dB) | — | C | ch11_two_patch.py | | |
| Splitter mean / element mean 1.001; cross-pol 0 | — | C | ch11_two_patch.py | | energy conservation |
| Switch: boresight 6.50 dBic, belt min −10.0; splitter boresight 2.08–4.70, belt −87.8 to −2.8 | dBi | C | ch11_two_patch.py | | |
| Exceedance switch/splitter/single: ≥3 dBi 47.9/12.4/24.0 %; ≥0 70.1/49.1/35.1; ≥−10 100/93.0/100; ≥−23 100/99.0/100 | % | C | ch11_two_patch.py | | 2 × 24.0 ≈ 47.9 |
| Mean gain switch 2.00, splitter 1.05 | linear | C | ch11_two_patch.py | | |
| Margin check HIGH Troll 5° 3 dBi: 25.97 | dB | C | ch11_pass_switching.py | ttc.yaml, ground_stations.yaml | N2 26.0 |
| Nadir patch: 1.42 dBi at 5°, 3.00 at 22.7° (58.6°), 6.5 at 90°; zenith patch ≤ −10 dBi | dBi | C | ch11_pass_switching.py | | N6 cone 58.6° |
| Table 11.2 margins (budget/switch/splitter) 5° 26.0/24.4/18.7 … 90° 42.1/45.6/41.2 | dB | C | ch11_pass_switching.py | | |
| Overhead pass 560 s, min margin 24.5 (switch) 19.9 (splitter), ripple 4.3 dB pp; 10° pass 336 s, 24.4/18.8 | | C | ch11_pass_switching.py | non-rotating Earth | closed form 562 s (17.8° half-angle) |
| Coarse-Sun: ψ 0° −10 dBi; ψ 90° mean 4.2 dBi, 65 % ≥ 3 dBi; splitter HIGH dropout ≤ 2.2 % | | C | ch11_pass_switching.py | aocs.yaml | |
| Tumble P(close) switch 100 % all rungs; splitter HIGH 99.0, LOW 99.75, SAFE 99.94 % | % | C | ch11_pass_switching.py | thresholds −23.0/−33.5/−45.5 dBi | |
| Wing blockage: forward hemisphere 0 %, ≤ 1.1 % of power | | C | ch11_coverage_stats.py | [A: wing root at face centre] | |
| Wings 3.07 × 2.51 λ | | C | ch11_coverage_stats.py | | |
| Equator nulls (< −20 dBi) 4, expected 4.2 (2.2 path + 2 polarisation); depth −93 dBi; meridian lobe spacing 21.3°, 3 minima in ±30° | | C | ch11_coverage_stats.py | | |
| Dipole–zenith patch coupling at 2187.5 MHz: d 52 mm, 130°, −10 dBi, path 13.5 dB, −23.5 dB | | C | ch11_problems.py | [A: dipole 0 dBi at harmonic] | Ch 13 assumed 30 dB |
| Three switched patches ≥3 dBi 64.4 %, ≥−3 90.5 % | % | C | ch11_problems.py | | |
