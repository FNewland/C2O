# D4 — Sources added in the Chapter 11 pass

Both NASA reports were already verified by D3 (keys ALENA2022 and STEINER2025 in D3's SOURCES.md). D3 noted that the ALENA2022 PDF fetch failed; this pass downloaded both PDFs through the NTRS API on 2026-12-01 and read the values used.

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| ALENA2022 | Alena, R. L., *Mission Radiation Environment Modeling and Analysis: Avionics Trade Study for GCD Rad-Neuro Project*, NASA/TM-20220011775, NASA Ames Research Center, August 2022 | https://ntrs.nasa.gov/citations/20220011775 | Open | 2026-12-01 (full PDF read) | Ch. 11: Table 3, LEO polar 500 km × 89°, 5 mm Al, 1 y: 208 trapped + 120 SPE + 5 GCR = 333 rad(Si); Table 1, LEO ISS 1 mm Al: 6735 rad(Si)/y (SPENVIS); "more than 10:1" between 2 and 5 mm |
| STEINER2025 | Steiner, T. R., Caffrey, J. A. and Barth, J. D., *Coalescence of Designed and Natural Space Radiological Environments*, NASA/TM-20250006822, NASA Glenn Research Center, July 2025 | https://ntrs.nasa.gov/citations/20250006822 | Open | 2026-12-01 (full PDF read) | Ch. 11: 800 km × 98°, 2.54 mm Al solid sphere, 95 % confidence, solar maximum: 5.57 krad(Si)/y (IRENE/FASTRAD) |

Also used: GR712RC-PAGE, TI-INA901-SP (SOURCES_ch09.md); EEE-INST-002 §M4 note 1.3 (RLAT of PEMs).

## Content now read for existing keys

ECSS-Q-ST-60-15C-R1 (§3.2 RDM and RVT definitions; §5.1 TID requirements g–cc; Table 5-6 LETth; §5.3 l–dd SEE); ECSS-E-ST-10-12C (§5.1–5.2 margin policy; §5.5.3 SEE margins incl. factor-of-ten prediction error; §9.5 RPP rate formulas).

## Named but not cited independently

ESCC 22900, MIL-STD-883 TM 1019, MIL-STD-750 TM 1019, MIL-HDBK-814 (named in ECSS-Q-ST-60-15C-R1); ECSS-E-ST-10-04 (named in ECSS-Q-ST-60-15C-R1 and -E-ST-10-12C); ECSS-Q-ST-70-61 X-ray dose limit (quoted in a note of ECSS-Q-ST-60-15C-R1).
