# Appendix D — EOSAT-1 structural data sheet

This sheet collects, on one page, the structural facts about EOSAT-1 that the book derives. Every value is written by `analysis/chApp_D_datasheet.py` from the configuration and from the outputs of the chapter scripts, and the chapter or source of each is given in Table D.1. Values marked † are proposals of this volume (extensions) or depend on a design-review finding (Appendix E).

**Table D.1** — EOSAT-1 structural data sheet.

| Group | Item | Value | Source |
|---|---|---|---|
| Configuration | Envelope X × Y × Z | 100 × 226 × 366 mm (366.0 mm is the CDS 6U rail length; Exolaunch 6UXL 365.9 ± 0.5 mm) | `geometry.yaml`; CDS-14.1 drawing CDS-14-007; EXOPOD-NOVA Table 1 |
| | Propulsion unit envelope | 96 × 96 × 113 mm along X in a body 100 mm deep in X; a 13 mm protrusion on −X lies under the stowed −Y wing stack† | ThrustMe brochure via S5; Ch. 12; S1-DR-11 |
| | Dry / propellant / wet mass | 12.00 / 0.378 (iodine) / 12.378 kg | `prop.yaml` |
| | Launch | SpaceX rideshare, EXOpod Nova 6UXL slot (16.0 kg limit; margin 22.6 %) | Series baseline; E-01 |
| Mass breakdown | Structure node (frame and rails / decks and brackets / fasteners, inserts, standoffs / harness / hinges, HDRMs, snubbers / balance and miscellany) | 3.20 kg (1.20 / 0.80 / 0.35 / 0.60 / 0.10 / 0.15) | `tcs.yaml`; E-08 |
| | Unallocated dry mass | 1.10 kg† (0.77 kg + 0.33 kg saved by the iodine unit) | Ch. 12 WE 12.2; NUMBERS H1.6; S1-DR-03 |
| Mass properties | CG wet / dry | (0.00, −5.15, −1.07) / (0.00, −5.31, −2.74) mm; CDS box ±20, ±45, ±70 mm | Ch. 12 WE 12.2; E-10 |
| | Inertia, stowed (configured / unit model) | diag(0.180, 0.150, 0.060) / diag(0.203, 0.163, 0.079) kg·m² | `aocs.yaml`; Ch. 12 |
| | Inertia, deployed | diag(0.448, 0.157, 0.318) kg·m²† | Ch. 12; S1-DR-08 |
| | Thrust-line offset | 5.26 (wet) to 5.98 (dry) mm; configured 5.0 mm; 4.2 µN·m at 0.80 mN | Ch. 12 WE 12.3; S1-DR-09 (closed) |
| Environment | Quasi-static limit loads | 10 g axial (Z), 17 g lateral | E-02; RPUG Table 4-1 |
| | Random MPE / protoflight level | 5.57 / 8.19 g rms, 1 min per axis† | E-03; Ch. 13 WE 13.1 |
| | Sine MPE | 1.4 g axial, 1.5 g lateral, 5–100 Hz (teaching; not tested) | E-04 |
| | Shock | Interface SRS 30 g at 100 Hz to 1000 g at 1–10 kHz (Q = 10); no system-level test (advised by the launcher's guide); unit qualifications and analysis as evidence† | E-05; S1-DR-02 |
| | Damping for analysis | Q = 10 (ζ = 0.05); Q = 25 sensitivity | E-12 |
| Factors | ECSS yield / ultimate multipliers on limit load, Phase B (K_M 1.2) | 1.650 / 1.875 | NUMBERS H6; Ch. 4 |
| | Same, correlated (K_M 1.0) | 1.375 / 1.5625 | Ch. 14 |
| | Joint factor K_LD | 1.2 | ECSS-E-ST-32-10; Ch. 7 |
| Frequencies | Requirement / goal, stowed, fixed at the rails | ≥ 40 Hz / ≥ 100 Hz | RPUG §4.1.1; E-07 |
| | First modes, lumped model X / Y | 122.5 / 290.8 Hz | Ch. 8 WE 8.1 |
| | First mode, finite element model | 123.5 Hz | Ch. 10 |
| | Stowed wing (twelve points) | 128.0 Hz† | Ch. 6; S1-DR-04 |
| | OBC board, bought PC/104, pinned at its four holes | 139.8 Hz (lower bound; allocation ≥ 200 Hz)† | Ch. 6 WE 6.1; S1-DR-12 |
| | Imager mount target / allocation | 300 Hz (E-13) / ≥ 384.7 Hz | Ch. 8 Table 8.3 |
| | Propulsion module on struts | 462.5 Hz (former 1.55 kg module; to rerun for the 1.2 kg iodine unit) | Ch. 5 WE 5.1 |
| | Deployed wing on latched hinges | 1.36 Hz (5 N·m/rad assumed) | Ch. 8 WE 8.4 |
| Materials | Frame and rails / decks, brackets / fasteners / inserts / wing substrate | 7075-T7351, Type III anodise on rails / 6061-T6 / A286 M2.5, M3 / stainless helical coil / FR-4 1.6 mm | E-09; E-06; Ch. 3 |
| Pressure | Pressure vessels | None since 4 December 2026 (iodine vapour ≤ 12.1 kPa); former tank MDP / proof / burst 26.0 / 32.5 / 39.0 bar, lines 104 bar (worked example) | Ch. 12 WE 12.1; S1-DR-07 (closed) |
| Mechanisms | Wing hinge motorisation margin (minimum, root / fold hinge line) | +0.20 / +0.16 | Ch. 11 WE 11.1 |
| | Tie line margin (factor 2 on break) | +1.17 | Ch. 11 WE 11.2 |
| | Burn-wire cut time at 1.5 A | 0.85 s (lumped model) | Ch. 11 WE 11.2 |
| | Detumble from 10 / 14 °/s | 3886 / 4322 s | Ch. 11 WE 11.5; `aocs.yaml` |
| Margins | Smallest margin after correlation | +1.12 (Wing tie line, factor 2 on breaking load (no K_M)) | Ch. 14 Table 14.4 |

*[Source: `analysis/chApp_D_datasheet.py` and the chapter scripts named in the last column. The board row, the length note, the protrusion note and the shock wording were added by hand on 15 December 2026.]*

**Table D.2** — CubeSat mechanical numbers by size: the CubeSat Design Specification beside the EXOpod Nova dispenser.

| Size | CDS rail length Z (mm) | CDS cross-section (mm) | CDS mass (kg) | Nova rail length Z, ±0.5 (mm) | Nova maximum mass (kg) |
|---|---|---|---|---|---|
| 1U | 113.5 [to be confirmed against the CDS drawing] | 100 × 100 | 2.00 | 113.5 | 2.5 |
| 2U | 227.0 [to be confirmed against the CDS drawing] | 100 × 100 | 4.00 | 227.0 | 4.5 |
| 3U | 340.5 | 100.0 × 100.0 | 6.00 | 340.5 | 7.0 |
| 6U | 366.0 | 100.0 × 226.3 | 12.00 | 340.5 ("6U"); 365.9 ("6UXL") | 14.0; 16.0 |
| 12U | 366.0 | 226.3 × 226.3 | 24.00 | 340.5 ("12U"); 365.9 ("12UXL") | 26.0; not listed |

*[Source: CDS-14.1 Table 1 (mass) and Appendix B drawings CDS-14-004, -007 and -008 (3U, 6U and 12U lengths and cross-sections, general tolerance ±0.1 mm); EXOPOD-NOVA Table 1. The CDS has no "XL" size: its 6U and 12U are 366.0 mm long. Rail-end contact of 6.5 × 6.5 mm, the centre-of-gravity limits and the anodising rule are in Table 1.3.]*
