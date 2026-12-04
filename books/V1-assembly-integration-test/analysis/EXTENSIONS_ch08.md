# V1 — EOSAT-1 extensions proposed in Chapter 8 (for the editor to merge into EOSAT1_EXTENSIONS.md)

## V1-X19 Bonding and isolation criteria

**Proposed.**

| Measurement | Criterion |
|---|---|
| Unit case to structure, each unit | ≤ 10 mΩ (four-wire) |
| Each structural joint in the bonding path | ≤ 10 mΩ |
| Primary power return to structure, single-point link open | ≥ 1 MΩ at ≤ 50 V test voltage |
| Each unit's power return to its case (isolated-return units) | ≥ 1 MΩ at ≤ 50 V |
| Single-point ground, link closed | ≤ 10 mΩ |

**Reasoning.** EOSAT-1's configuration defines no bonding or isolation values; ECSS-E-ST-20 sets the general
requirements. The values are engineering starting points for a single-point-ground CubeSat and the low test voltage
protects commercial units' input protection. **Owners: the EMC control plan (V1 Ch. 11) and S3**, who replace these
values.

**Consistency.** No configuration value affected.

## Power-on pass band and campaign hours (assumptions, not extensions)

±10 % pass band on each power-on step; CPT unit times (60 min set-up, 1 min per TC, 0.5 min per verification); the
campaign schedule of Table 8.9. Labelled assumptions in NUMBERS_ch08.
