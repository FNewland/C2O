# S1 Chapter 6 — Number log (plates, panels and sandwich structures)

Run: `python3 books/S1-spacecraft-structures/analysis/ch06_plates.py` (writes `analysis/out/ch06_plates.json`; about 12 s).
Date run: 2026-12-01. Shared inputs in `ch05_common.py`. Labels as `NUMBERS.md`.

| # | Quantity | Value | Unit | Label | Script block / inputs | Independent check |
|---|---|---|---|---|---|---|
| N6.1 | Wing panel: size; mass; D; ρh | 0.209 × 0.342; 0.535; 6.94; 7.48 | m, kg, N·m, kg/m² | C, A | 6A; `geometry.yaml`, `tcs.yaml`, E-06 FR-4 1.6 mm, 20 GPa, 0.13 | Same as NUMBERS H4.1–H4.4 |
| N6.2 | SSSS f11 closed form | 47.57 | Hz | C | 6A | FD 47.50 / 47.55 / 47.57 Hz (20/40/80), Richardson 47.572; Ritz 47.5726245 (same as closed form to 10 figures); reproduces H4.5 |
| N6.3 | Margin to 40 Hz | 19 | % | C | 6A | H4.6 |
| N6.4 | Ritz free-free: first six frequencies | 0, 0, 0, 29.10, 31.71, 70.45 | Hz | C | 6B | Three rigid-body modes at zero: correct count |
| N6.5 | SSSS + centre point: Ritz; FD 21/41/81; Richardson | 86.38; 85.64 / 86.33 / 86.37; 86.38 | Hz | C | 6B | Two independent methods agree to 0.001 % |
| N6.6 | Ritz convergence, 6-point panel, degree 8/10/12/14/16 | 39.28 / 39.17 / 39.05 / 39.02 / 38.99 | Hz | C | 6B | Monotone from above (Ritz upper bound); degree 14 within 0.1 % of 16 |
| N6.12 | Hold-down inset | 10 | mm | A | 6C | — |
| N6.13 | 4 corners: f1, f2, f3 | 13.98, 36.93, 46.24 | Hz | C | 6C | Mode 2 of the 4-corner case has zero displacement at the centre, so it reappears unchanged as mode 1 of the 4 + centre case (36.93 Hz): symmetry check |
| N6.14 | 4 + centre | 36.93, 46.24, 55.48 | Hz | C | 6C | — |
| N6.15 | 6 (2 × 3) | 39.02, 46.24, 85.67 | Hz | C | 6C | — |
| N6.16 | 7 (2 × 3 + centre) | 46.24, 58.91, 85.67 | Hz | C | 6C | 46.24 Hz mode has node lines on both centrelines: unaffected by supports on them |
| N6.17 | 8 (2 × 4) | 41.59, 54.42, 86.49 | Hz | C | 6C | — |
| N6.18 | 9 (3 × 3) | 57.67, 86.55, 87.89 | Hz | C | 6C | — |
| N6.19 | 12 (3 × 4) | 127.97, 151.40, 152.10 | Hz | C | 6C | Only pattern ≥ 100 Hz |
| N6.20 | Hinge edge + 2 / + 3 / + 3 + centre: f1 | 21.24 / 36.87 / 46.96 | Hz | C | 6C | Bounded above by SSSS 47.57 Hz |
| N6.21 | D for 100 Hz at 7.48 kg/m²: 4 corners / 2 × 3 / 3 × 3 | 355.5 / 45.6 / 20.9 | N·m | C | 6C | f ∝ √D at fixed ρh |
| N6.22 | FR-4 thickness for 100 Hz on 4 corners | 5.94 | mm | C | 6C | D ∝ h³ |
| N6.23 | Honeycomb substrate 0.3/5/0.3 mm 6061/5052: D; f on 4 / 6 / 9 points (ρh held 7.48) | 325.8; 95.7 / 267.3 / 395.0 | N·m; Hz | C, A | 6C | Scaling √(325.8/6.94) = 6.85 × FR-4 values |
| N6.24 | Substrate areal density: FR-4 1.6 mm / honeycomb 0.3/5/0.3 incl. 2 × 0.15 adhesive | 2.96 / 2.17 | kg/m² | C, A | 6C | Hand |
| N6.27 | Deck inputs: clear span 210 × 92 mm SS; patches 8 × 8 mm on 70 mm square; 3σ load 444 N (H5.4) | — | — | A, X | 6D | S1-X6-01 |
| N6.28 | Design ultimate per patch | 208.3 | N | C | 6D | 1.875·444.3/4 (rerun 2026-12-03, GEVS plateau fix) |
| N6.30 | Plain 3 mm: mass; translation k; f translation; rocking about body Y / X; σ_u; MoS_u; MoS_y | 0.156; 1.253 × 10⁷; 487.6; 290.1 / 229.1; 36.1; +7.58; +7.68 | kg, N/m, Hz, Hz, MPa | C | 6D Navier 151 × 151 | σ = 6M/t² |
| N6.33 | Ribbed 1.5 + 6.5: mass; f translation; rocking Y / X; σ_u; MoS_u | 0.112; 648.3; 384.0 / 265.8; 70.8; +3.38 | kg, Hz, Hz, MPa | C | 6D | — |
| N6.36 | Ribbed 1.5 + 10.5: mass; D11; k; f translation; rocking Y / X; σ_u; MoS_u | 0.133; 1316; 6.94 × 10⁷; 1164.0; 697.6 / 479.3; 31.9; +8.72 | kg, N·m, N/m, Hz, Hz, MPa | C, X | 6D | Deflection at foot 14 nm/N of imager load |
| N6.40 | Sandwich 0.5/8/0.5: mass; D; f translation; rocking Y / X | 0.066; 1397; 556.4; 202.1 / 194.8 | kg, N·m, Hz | C, A | 6D with shear term S = G_c d²/t_c | Limit: S → ∞ would recover the bending-only plate |
| N6.41 | Sandwich: face σ_u; MoS; core τ_u; MoS; wrinkling σ; MoS; intracell σ; MoS | 12.8; +23.3; 0.210; +3.29; 919; +71; 3775; +295 | MPa, — | C, A | 6D; core G_c 0.15 GPa, τ 0.90 MPa, E_c 0.60 GPa, cell 3.2 mm | Formulas in §6.3.1 |
| N6.42 | Insert load at ultimate (K_LD 1.2); assumed allowable; MoS | 249.9; 1000; +3.00 | N, N, — | C, A | 6D | 2.25·444.3/4 |
| N6.45 | Bracket frequency needed for 300 Hz with the 12 mm ribbed deck | 384.7 | Hz | C | 6D Dunkerley | 1/300² − 1/479.3² |
| N6.46 | Translation / rocking frequency ratios | 2.13, 2.44, 2.43, 2.86 | — | C | 6D | — |
| N6.50 | OBC board: 90.17 × 95.89 × 1.6 mm, 0.100 kg, ρh 11.57, D 6.94, pinned at the PC/104 holes (5.08, 5.08), (85.09, 5.08), (8.89, 90.805), (82.55, 90.805) mm (rerun 2026-12-15; was a symmetric 5 mm inset) | — | — | A, X | 6E | S1-X6-02; hole pairs 80.01 and 73.66 mm apart |
| N6.51 | 4 standoffs: f1; Γ at centre; m_eff fraction; ASD at f1 | 139.8; 1.398; 0.823; 0.0400 | Hz, —, —, g²/Hz | C | 6E | ASD on envelope plateau (0.04); symmetric 5 mm inset gave 134.1 Hz |
| N6.52 | 4 standoffs: Miles; 3σ accel; 3σ deflection; 3σ strain | 9.37; 39.3; 0.499; 2.98 × 10⁻⁴ | g rms, g, mm, — | C | 6E | z = a/ω²: 39.3·9.807/(2π·139.8)² = 0.50 mm |
| N6.53 | 4 + centre (project-designed board only): f1; dominant mode f; m_eff fraction; 3σ accel; deflection; strain | 292.8; 431.6; 0.777; 101.6; 0.136; 2.30 × 10⁻⁴ | Hz, Hz, —, g, mm, — | C | 6E | Modes at 292.8, 301.6, 330.3 Hz carry 0.0, 0.5, 5.4 % of the mass; response point at the middle of the connector-end edge |
| N6.60 | P6.1 SSSS 200 × 300 × 2 6061 closed form; CCCC FD 20/40/80; Richardson; ratio | 175.3; 329.0 / 331.2 / 331.8; 332.0; 1.89 | Hz | C | 6F | Ghost-node clamped operator converges O(h²) |
| N6.61 | P6.2 modal mass at centre; Rayleigh; Ritz with point mass | 0.134; 30.1; 29.1 | kg, Hz, Hz | C | 6F | Rayleigh ≥ Ritz (3 % high) |
| N6.62 | P6.3 face thickness required (factor 2.25, M 50 N·m/m, d 8.5 mm) | 0.043 | mm | C | 6F | Hand |
| N6.63 | P6.7 intracell 0.3 mm face, 6.4 mm / 9.5 mm cell | 340 / 154 | MPa | C | 6F | ∝ (t/s)² |
