# NUMBERS — Chapter 9 (Wire and deployable antennas)

Run 2026-12-01, Python 3, numpy/scipy. Labels: C calculated, A assumed, X extension. Scripts in `analysis/`; outputs in the matching `.json`.

| Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| λ 0.685, λ/4 0.171, λ/2 0.343 | m | C | ch09_dipole.py | 437.5 MHz (ttc.yaml beacon) | equals N6 |
| Induced-EMF Z at λ/2: 73.08 + j42.52 | Ω | C | ch09_dipole.py | thin wire | textbook 73.1 + j42.5 |
| MoM Z at 0.343 m: 87.8 + j44.2 (20/40/80 seg: 85.7/87.8/89.6) | Ω | C | ch09_dipole.py | a = 1.25 mm [A: tape 5 mm] | convergence; diverges at ≥160 seg (Δ ≲ a) |
| Resonant length MoM 0.3245 (0.4735λ); induced EMF 0.3251 (0.4744λ) | m | C | ch09_dipole.py | | two methods agree within 0.6 mm |
| R at resonance 72.1 (MoM); trim 9.3 per arm; free resonance of 0.343 m: 414.2 MHz | Ω, mm | C | ch09_dipole.py, ch09_body_dipole.py | | 437.5×0.3245/0.343 = 413.9 MHz |
| D 2.18 (0.343 m), short dipole 1.77, HPBW λ/2 78.1° | dBi | C | ch09_dipole.py | | limits 2.15 and 1.76 dBi |
| Prad/Pin 0.9998 (dipole), 0.987–1.002 (body cases) | — | C | ch09_dipole.py, ch09_body_dipole.py | | power balance |
| Yagi benchmark 6.4 dBi forward, −4.2 dBi back | dBi | C | ch09_dipole.py | 0.47/0.50λ, 0.15λ | published 6–7 dBi, F/B ~10 dB |
| VSWR 2.34 / 0.76 dB (0.343 m in 50 Ω); 1.44 / 0.14 dB resonant | —, dB | C | ch09_dipole.py | | |
| 2:1 BW 52.5 MHz (12 %), Q 5.9 | MHz | C | ch09_dipole.py | | Q = (S−1)/(BW√S) |
| Monopole 36.5 + j21.3 Ω, 5.16 dBi | | C | ch09_dipole.py | image theory | half / double of dipole |
| Dipole 0.095λ over infinite plane: 20.2 + j23.0 Ω, 8.8 dBi | | C | ch09_dipole.py | image pair | checks wings-0° case |
| On body (wings stowed, 15 mm): Z 10.3 − j5.1 (grid 0.02 m: 11.3 − j4.4); 25 mm: 14.6 + j11.9 | Ω | C | ch09_body_dipole.py | X9-1 | grid refinement ≤1 Ω, ≤0.2 dB |
| Body resonance 441.5 MHz | MHz | C | ch09_body_dipole.py | | |
| Gains (stowed): max 5.43, nadir 4.55, −X −6.6; wings 0°: 7.98 max, −X 7.9, nadir −2.6, Z 5.0 + j1.3; 45°: 2.54, nadir −1.0, Z 15.6 − j18.0; 90°: 7.79, zenith 7.6, nadir −14.7, Z 16.9 − j2.1 | dBi, Ω | C | ch09_body_dipole.py | [A: wing root at face centre] | power balance |
| Beacon margin 0 dBi: 29.1 (5°) … 43.8 (90°) | dB | C | ch09_beacon_coverage.py | ttc.yaml beacon | equals N4 29.1 |
| Worst nadir-attitude margin: body 21.3, wings 0° 14.9, 45° 20.0, 90° 22.5 | dB | C | ch09_beacon_coverage.py | | |
| Off-nadir 67.2° at 5°, 53.3° at 30° | deg | C | ch09_beacon_coverage.py | orbit.yaml | |
| Tumbling ≥ −10 dBi: dipole 95.2 %, into circular 90.5 %; turnstile into circular 76.4 %; turnstile Dmax 2.15 dBi | % | C | ch09_beacon_coverage.py | | dipole normalisation 0.99999 |
| Body cases ≥ −10 dBi into circular 93.6/85.4/98.2/81.3 % | % | C | ch09_beacon_coverage.py | | |
| Mismatch no match: 2.50 / 4.81 / 1.71 / 1.23 dB; VSWR 4.9 stowed | dB | C | ch09_body_match.py | | |
| L-section 9.22 nH, 14.3 pF, Q 1.97; VSWR ≤ 1.40 in 435–438 MHz; BW 10.3 MHz; antenna Q 30; loss 0.21 dB | | C | ch09_body_match.py | [A: inductor Q 50] | ABCD route gives 50.0 + j0.0 Ω |
| Matched net on other configs: VSWR 3.03 (1.27 dB) wings 0°, 2.85 (1.14) 45°, 1.72 (0.32) 90°, 3.79 (1.80) 25 mm | | C | ch09_body_match.py | | |
| Deployment 120 J/attempt, 240 J worst = 0.067 Wh = 0.067 % battery; wing 1728 J; knife 0.63 A, 3.16 V; first TX T+31.67 min, 13.33 min short of CDS (V2 H4b timeline; changed 2026-12-15) | | C | ch09_deploy_energy.py | ISIS_ANT 2 W, manual 09_leop, eps.yaml, [A: 5 Ω] | |
| Problems: see ch09_problems.json | | C | ch09_problems.py | | P9.5 closed form √(2/3) |
