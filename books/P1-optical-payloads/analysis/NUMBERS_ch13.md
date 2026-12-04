# P1 Ch. 13 — Numbers

Run 2026-12-01. Scripts: `ch13_test_uncertainty.py` (uses `tools/testlevels`), `ch13_ptc_plan.py`, `ch13_problems.py`.

| ID | Quantity | Value | Inputs | Independent check |
|---|---|---|---|---|
| U1.1 | Nyquist; normalised frequency 443 / 865 nm | 90.91 cy/mm; 0.1128 / 0.2202 | C: 5.5 µm; E: N 2.8 | — |
| U1.2 | Diffraction MTF at Nyquist, numerical overlap vs closed form | 0.8568 / 0.8567 (443); 0.7220 / 0.7219 (865) | — | agree to 1e-4 (H4) |
| U1.3 | W020 at ±2λN²; MTF at DoF edge; ratio to in-focus | 0.250 waves; 0.8157 / 0.6243; 0.952 / 0.865 | — | quarter-wave by construction |
| U2 | Through-focus fit, 9 positions ±12 µm, σ_M 0.005: σ_focus; bias; requirement | 0.301 µm; −0.024 µm; 1.74 µm | A: σ_M; A-01 0.75; detector 2/π | doubling σ_M → 0.626 µm (×2.08, P13.7) |
| U2.1 | Peak system MTF; drop across DoF | 0.4091; 0.0196 | — | — |
| U2.2 | Shift detectable at 2σ (two determinations) | 0.85 µm | — | 2√2 × 0.301 |
| U3 | Collimator f for 50 µm slit; angular Nyquist | 768.2 mm; 7681.8 cy/rad | — | f w / p |
| U3.1 | Collimator MTF (D 100 mm) diffraction / with λ/20 rms, 443 and 865 nm | 0.9567 / 0.9543; 0.9155 / 0.9073 | A: D_c, WFE | infinite-aperture limit → 1 |
| U4 | Bench requirement = PLR-08 0.2 / (smear 0.7199 × jitter 0.9518); example measured 0.373 → UUT 0.3909 ± 2.24 % (0.0087); acceptance limit (k 2) | 0.2919; 0.3049 | ch07_mtf_budget.json; A: σ 2 %, 1 % | H4 across-track 0.389 |
| U4.1 | Probability of accepting an item at the limit, k = 2 | 2.28 % | normal tail | — |
| U5 | Sphere stability for 0.5 % linearity, TUR 4 | 0.125 % | — | — |
| U6 | TVAC GEVS: acceptance / protoflight / qualification | +5.9…+42.9 / +0.9…+47.9 / −4.1…+52.9 °C | S2 predicted +10.9…+37.9 °C as AFT | ECSS route: protoflight +0.9…+47.9 °C; inside −10…+50 °C rating |
| U6.1 | Defocus at PF extremes, Invar / Ti / Al | ±4.98 / ±9.52 / ±39.29 µm | ch12_defocus.json D2 | — |
| P1 | PTC plan: images; MB per image; total; time | 200; 3.15 MB; 629.1 MB; 25.0 min | EMVA1288-L §6.5; A: 64 lines, 30 s settle | — |
| P2 | Variance precision full block (524 288 px); 8192 px analytic / MC | 0.00195; 0.01563 / 0.01592 | — | agree 2 % |
| P2.1 | K true / MC; per-run scatter (8192 px); scaled to block; bias | 0.1024 / 0.10236; 0.579 %; 0.0724 %; −0.039 % | X-04, 12 bit | unbiased within scatter |

Problems (`ch13_problems.py`): P13.1 768.2 / 1536.4 mm; P13.3 (measured 0.275) UUT 0.3031, limit 0.3049, fails guarded, passes unguarded;
P13.5 0.125 %; P13.6 80 001 px, 10 lines; P13.7 0.626 µm; P13.8 0.85 µm; P13.2 plateaus as U6.
