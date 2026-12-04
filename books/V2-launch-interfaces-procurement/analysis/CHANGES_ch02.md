# CHANGES — Chapter 2, Reading a launch vehicle user's guide

**2026-12-03, first drafting pass.** Wrote `chapters/02_reading_a_users_guide.md` (about 5 600 words), sections 2.1–2.8 as planned plus the worked example 2.9. Script `analysis/ch02_users_guide.py` generates the 20-line compliance matrix (Table 2.1) from `sim/configs/eosat1/` and all checks. Figures 2.1, 2.2.

Sources: no new reference. Additional clauses of [SXRPUG] v11 were read on 2026-12-01/03 by WebFetch and used: 3.3.2 (separation 0.3–1.0 m/s, MicroSat tip-off 5°/s), 3.3.4 (120 s, hard-body radius within 24 h, 7 days), 4.1.8 (2.8 / 4.5 kPa/s), Table 4-10 1 W rows and Bands 1–6 (2206–2387.5 MHz), Tables 4-11, 4-12, 6-2, 6.7.7, 5.5.7. The editor may wish to add these to the SXRPUG "supports" column of SOURCES.md. The column mapping of Table 6-2 (qualification MPE+3 dB 2 min; flown unit MPE 1 min) should be confirmed against the PDF table.

Design-review findings (provisional):
- **V2-DR-01 — Propulsion phase gate does not enforce the 7-day rule.** `prop.yaml interlocks.min_phase` = 6 (NOMINAL) is reached at T+48–72 h, leaving 96–120 h before the RPUG 3.3.4 seven-day limit with no on-board block. Options: flight rule (interim), time-since-separation arm interlock in FSW (recommended, S7), or delaying NOMINAL. 
- The CDS 45-min RF non-compliance (H4) appears as line L-20 and is left to Chapter 10 to number.

Other results: deployed hard-body radius 564 mm (UHF dipole to be added); UHF beacon delay 4.5 s (6 s conservative) vs 1 900 s actual; S-band upper edge 5.95 MHz below RPUG Band 1.
