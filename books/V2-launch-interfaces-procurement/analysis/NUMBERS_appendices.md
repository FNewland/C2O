# V2 Appendices A, C, D — numbers log

Scripts: `analysis/appA_icd.py` (ICD and compliance matrix, from `ch05_icd.py` and `ch02_users_guide.py`), `analysis/appC_checks.py` (derivation checks), `analysis/appD_validation.py` (validation cases). Run 2026-12-03.

## Appendix C

| Key | Value | Unit | Note |
|---|---|---|---|
| C1.ode_residual_max | 5.05e-10 | m/s^2 | finite-difference residual of the CW ODEs (should be ~0) |
| C1.closed_vs_numeric | 0.0 | m | position difference at 5000 s, closed form vs numerical CW |
| C2.E_isentropic_N2 | 862 | J | H2d gives 863 J from unrounded p and V |
| C2.E_isentropic_He | 628 | J | H2d gives 628 J |
| C2.E_vacuum_N2 | 1439 | J | pa -> 0 limit |
| C2.E_isen_N2_pa_1e-4 | 1438 | J | isentropic with pa = 1e-4 Pa approaches the vacuum limit |
| C2.E_isothermal | 1842 | J | g -> 1 limit |
| C2.E_isen_g_1.0001 | 1842 | J | approaches the isothermal value |
| C3.flat_0.04 | 8.899 | grms | sqrt(0.04 x 1980) = 8.899 |
| C3.slope_minus1_closed | 3.0349 | grms | a1 f1 ln(f2/f1) branch |
| C3.slope_minus1_trap | 3.0349 | grms | trapezoid on log grid |
| C3.MPE_closed | 5.568 | grms | SXRPUG 5.57 |
| C3.MPE_trap | 5.568 | grms |  |
| C4.box[unit cube] | 0.9999 | - | Monte Carlo mean projected area / (A/4); A = 6.0000 |
| C4.box[EOSAT-1 bus 0.100x0.226x0.366 m] | 1.0003 | - | Monte Carlo mean projected area / (A/4); A = 0.2838 |
| C4.one_sided_plate | 0.2496 | - | mean of max(cos theta, 0) over the sphere; exact 1/4 |
| C4.MC_std_error | 0.00051 | - |  |

## Appendix D

| Module | Case | Expected | Obtained | Tolerance | Pass |
|---|---|---|---|---|---|
| dispenser | EOSAT-1 margin to CDS Rev 14.1 6U (12.00 kg) | -0.4 | -0.4 | 0.005 kg | True |
| dispenser | EOSAT-1 margin to EXOpod Nova 6UXL (16.0 kg) | 3.6 | 3.6 | 0.005 kg | True |
| dispenser | EOSAT-1 margin to J-SSOD W6U, 366.0 mm (10.8 kg) | -1.578 | -1.578 | 0.005 kg | True |
| dispenser | J-SSOD W6U 366.0 mm limit from the 115 kg/m2 ballistic number, truncated | 10.8 | 10.8 | 0.001 kg | True |
| dispenser | Z length minus 6UXL rail (365.9 mm), within +-0.5 mm | 0.1 | 0.1 | 0.05 mm | True |
| dispenser | CG offset in EOSAT-1 Y (5.1 mm) against the mapped +-45 mm box, utilisation | 11.3 | 11.3 | 0.05 % | True |
| pressure | Blowdown end pressure reproduces prop.yaml 9.33 bar | 9.33 | 9.33 | 0.005 bar | True |
| pressure | Isentropic energy below the expansion-to-vacuum bound pV/(g-1) | 1.0 | 1.0 | 0.0 - | True |
| pressure | Isentropic energy below the isothermal bound pV ln(p/pa) | 1.0 | 1.0 | 0.0 - | True |
| pressure | RPUG Table 5-7 threshold logic on three cases | 3 | 3 | 0 cases | True |
| pressure | Load pressure giving MEOP = 100 psid at 50 degC | 7.0 | 7.0 | 0.05 bar abs | True |
| sepgeo | CW vs two-body, along-track 1.5 m/s at 45 min, relative difference | 0.0 | 0.032 | 0.1 % | True |
| sepgeo | Along-track drift per orbit = 6 pi dv / n (two-body check) | 25.51 | 25.53 | 0.05 km | True |
| sepgeo | Period change per m/s against O1 ch. 14 (2.2 s) | 2.2 | 2.23 | 0.05 s | True |
| sepgeo | Radial impulse: return after one period (two-body minimum range) | 0.0 | 2.5 | 3.0 m | True |
| sepgeo | Pass list vs simulator propagator (max AOS difference, 12 h) | 0.0 | 12 | 20.0 s | True |
| levels | SpaceX RPUG v11 MPE overall level | 5.57 | 5.568 | 0.005 grms | True |
| levels | GEVS workmanship overall level | 6.8 | 6.784 | 0.05 grms | True |
| levels | Protoflight envelope (MPE + 3 dB with GEVS workmanship minimum) | 8.19 | 8.189 | 0.005 grms | True |
| levels | Own log-log integration of the MPE (baseline script) | 5.57 | 5.57 | 0.005 grms | True |
| levels | Closed form vs trapezoid, same MPE | 5.57 | 5.57 | 0.01 grms | True |

## Appendix A

ICD lines 36; status {'value': 22, 'TBC': 11, 'TBD': 2, 'non-compliant': 1}; compliance-matrix lines 20. Lines changed from Chapter 5:

- Centre of gravity (stowed, wet): TBD / TBD → 0.0 / -5.1 / 0.4 / TBC (Ch 4 analysis value)
- Stowed protrusions (wings, UHF dipole): TBD / TBD → wings 14.85 beyond the +-Y rail planes; dipole TBD / TBC (V2-DR-05) (Ch 4 analysis value)
- SoC at final charge / at separation: TBC / 90 / TBC → 93 / 90 / TBC (V2-DR-09) (final charge 93 % for 90 % at separation after 60 d)
- Charging through the dispenser: none / value → access windows only, by a person (no umbilical) / value (Ch 12 campaign)
- First RF emission after separation: 31.67 / non-compliant (V2-DR-16), unchanged; source now names the Ch 10 timer analysis
