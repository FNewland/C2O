# NUMBERS — Chapter 10 (Patches, helices, horns, arrays)

Run 2026-12-01. [A] = assumption.

| Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| E1 closed form: W 45.2, εeff 3.351, ΔL 0.728, L 35.77; λ0 136.3, λg 74.4 | mm | C/X | ch10_patch_design.py | RO4003C εr 3.55, h 1.524 (E1), 2200 MHz | reproduces N6; L/Lair 0.525 vs 0.546 |
| TL-model resonance 2222.2 MHz (+1.0 %); R_edge 226 Ω (TL), 289 Ω (two-slot) | | C | ch10_patch_design.py | | two methods within 1 % |
| G1 1.138 mS (narrow-slot limit 1.221), G12 0.594 mS | mS | C | ch10_patch_design.py | | small-W limit |
| Inset 12.2 mm (cos² rule 12.3) | mm | C | ch10_patch_design.py | | |
| 2:1 BW 26.7 MHz (1.2 %); η 0.794 (TL), 0.787 (Q route: Qt 58.9, Qd 370, Qc 1087) | | C | ch10_patch_design.py | [A: tanδ 0.0027] | two efficiency routes |
| At 2025 MHz: VSWR 124 (rect.), 166 / 16.2 dB (square); separation 8.3 % | | C | ch10_patch_design.py | | |
| Orthogonal mode of E1 rectangle 1767 MHz (433 MHz low) | MHz | C | ch10_patch_design.py, ch10_apertures.py | | |
| Square patch 35.98 mm, εeff 3.313, TL res 2222.6 MHz, R_edge 331 Ω, inset 13.3 mm, BW 22.8 MHz (1.0 %), η 0.756 | | C | ch10_patch_design.py | | |
| Thickness study (square, centre 2112.5 MHz): 1.524/3.048/6.0 mm → 21.3/35.5/65.4 MHz | MHz | C | ch10_patch_design.py | | |
| Two-slot D 6.25 dBi, HPBW E 131°, H 83.8°; E2 q 1.233, HPBW 110.5°; realised ≈ 5.0 dBic | | C | ch10_patch_design.py | | E2 6.5 dBic comparison |
| 5.0 dBic cos^q: q 0.581, 3.0 dBi cone 63.1° | | C | ch10_apertures.py | | |
| Thermal drift −30 ppm/K; +4.0 MHz at −40 °C, −4.0 MHz at +80 °C | | C | ch10_patch_design.py | [A: TCεr +40 ppm/K, CTE 11 ppm/K, −40…+80 °C] | |
| Face in λ: 0.73 × 1.66; h/λ0 0.011 | | C | ch10_apertures.py | | |
| Helix 3 turns S: Ø 43.4, pitch 30.2, length 90.6 mm, 10.0 dBi, 63.8°, 140 Ω; 10 turns 302 mm, 15.2 dBi, 34.9°; UHF 3 turns Ø 218, 456 mm; N for 10 dBi 3.01; N for 7 dBi 1.5 | | C | ch10_helix.py | C = λ, α 12.5° | CASTRO23: bound 10.6 vs 7 dBi (3.6 dB) |
| Horn X 15 dBi 92.6 × 71.2 mm (R1 78); Ka 20 dBi 51.9 × 39.9; S 10 dBi 194 × 149 | mm | C | ch10_helix.py | G = 0.51·4πAB/λ² | |
| Arrays (8.2 GHz): 2×2 d0.5 11.2 dBi/53.8°; 2×2 d0.7 13.5/39.8°; 4×4 d0.5 17.1/26.0°; 4×4 d0.7 19.5/18.8° | | C | ch10_array.py | E2 element | N×element 12.5 / 18.5 dBi |
| Scan 45°: d0.5 peak 40.6°, loss 1.03 dB, other lobe −5.5 dB; d0.7 loss 3.69 dB, grating lobe −0.1 dB; limit 0.586λ; element loss 1.86 dB | | C | ch10_array.py | | 1/(1+sin θ0) |
| Pointing for 1 dB: 11.5° (2×2), 5.4° (4×4); AOCS σ 0.020° | deg | C | ch10_array.py | aocs.yaml | |
| X-band: FSPL 177.2 dB; 2×2 EIRP 15.5 dBW, C/N0 95.6 dB-Hz, 730 Mbit/s; 4×4 21.6 dBW, 101.6, 2.9 Gbit/s; BW limit 278 Mbit/s | | C | ch10_array.py | [A: feed 1.0, atm 1.0, G/T 30, Eb/N0 4.0, margin 3] | DEVARAJ19 >1 Gbit/s order |
| Aperture gains (η 0.55 [A]): ±Z face S 9.2, X 20.7; ±X face 14.9, 26.3; 0.5 m 18.6, 30.1; UHF ±Z −4.8; 25 dBi X needs 0.061 m² | dBi | C | ch10_apertures.py | | |
| Problems: ch10_problems.json (FR-4 W 41.5, L 32.1, BW 51.5 MHz, η 0.36; Q 69, split 32.2 MHz; etc.) | | C | ch10_problems.py | | |
