# V1 — EOSAT-1 extensions proposed in Chapter 5 (for the editor to merge into EOSAT1_EXTENSIONS.md)

## Amendment proposed to V1-X08 Bake-out (via finding V1-DR-05)

**Proposed.** Spacecraft bake-out without the battery at **60 °C for ≥ 6 h** after stabilisation (the LSP-REQ-317.01
Table 1 alternative), with a TQCM fitted as a second end criterion, replacing the 70 °C / 3 h of V1-X08. Battery baked
separately at 40 °C (unchanged) for about **28 h** (Arrhenius equivalent of 70 °C / 3 h is 27.4 h with
Ea = 65.9 kJ/mol implied by the LSP pair; doubling rule gives 24 h), ended by a TQCM rate criterion.

**Reasoning.** With the battery removed, 70 °C still exceeds the TriScape100-class imager survival maximum (65 °C,
SIMERA-TS100) by 5 K and the S-band PA (65 °C) and gyro (60 °C) MCS red-high limits by 5 K and 10 K
(`analysis/ch05_contamination.py`, NUMBERS_ch05 C5.1). At 60 °C every known rating has a non-negative margin (gyro
0 K against an alarm limit; non-operating rating to be obtained).

**Consistency.** No configuration value changes. Owner of the decision: editor with P1 (imager rating), S6/S8 (PA,
gyro ratings), V2 (launch provider acceptance).

## Molecular contamination budget inputs (assumptions, not extensions)

The molecular deposit example uses stated assumptions (40 g of material with a view of the window, F = 0.02,
k = 0.2 µm⁻¹ at 443 nm, 2 % allowable loss, 90 % removal by bake). They are labelled as assumptions in NUMBERS_ch05
and are not proposed as EOSAT-1 values; P1 owns the optical allowable.
