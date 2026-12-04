# EOSAT-1 extensions proposed in Chapter 13 (for the editor to merge into EOSAT1_EXTENSIONS.md)

## X-04 addendum: further requirement IDs used in the Chapter 13 VCD

The VCD sample also uses Chapter 2's SR-AOCS-001 (pointing 0.10° 3σ) and SR-PL-001 (GSD ≤ 40 m; 33.4 m achieved), MR-003 and SR-THM-001 with Chapter 2's wording. The following are new.

Each threshold is a configuration value or a series-baseline value; only the IDs and wording are D2's.

| ID | Requirement (abridged) | Threshold / basis | Method |
|---|---|---|---|
| SR-LCH-001 | Survive the launch environment | protoflight random 8.19 grms (series baseline) | T |
| SR-RAD-001 | TID with shielding | 2.5 mm Al-equivalent (series baseline, D3) | A |
| SR-WDG-001 | OBC watchdog period | 30 s (obdh.yaml; manual says 10 s) | I, T |
| SR-CLK-001 | OBC clock drift | 12 ppm (obdh.yaml; manual says < 1 ms/day) | A, T |
| SR-FDIR-001 | Protection rules armed per phase | 17 rules (fdir.yaml) | T, D |
| SR-ITU-001 | S-band PFD within ITU RR Article 21 | L1/S8 finding | A |
| SR-CDS-001 | No RF transmission for 45 min after deployment | CDS Rev 14.1; V2/V1 finding | I, T |
| SR-DRAG-001 | Drag area used in lifetime and drag analyses consistent with geometry | 0.0827 m² ram face vs 0.07 m² configured; S5 finding | A |
| SR-PROP-001 | Propulsion arm interlocks | prop.yaml interlocks (min_phase 6, att_err ≤ 2°, SoC ≥ 45 %, catbed ≥ 180 °C) | T, D |

## X-07 addendum: verification closure stage per requirement

Planned closure stage (CDR, QR, AR, ORR, in orbit at CRR) per VCD line as listed in `ch13_verification.py` `VCD`. [ASSUMPTION]
