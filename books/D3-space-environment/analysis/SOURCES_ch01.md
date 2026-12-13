# SOURCES — additions and verification notes from the Chapter 1–4 drafting pass (2026-12-01)

Format as SOURCES.md. Editor: merge into SOURCES.md.

## New references

- **KOPP2011** — Kopp, G. and Lean, J. L., "A new, lower value of total solar irradiance: Evidence and climate
  significance," *Geophysical Research Letters* 38, L01706, 2011. https://doi.org/10.1029/2010GL045777 (record
  https://espo.nasa.gov/node/30086). Open (AGU journal article; abstract and citation read). Checked 2026-12-01 [S, F:
  citation, DOI and abstract value 1360.8 ± 0.5 W/m² at the 2008 minimum, against 1365.4 ± 1.3 previously].
  Supports the TSI value and its revision (Ch. 1).

## Verification notes on existing entries

- **ECSS-E-ST-10-04** — the full PDF was downloaded on 2026-12-01 from
  https://ecss.nl/wp-content/uploads/2020/07/ECSS-E-ST-10-04C-Rev.1(15June2020).pdf (MD5
  1e96f645a5e7806ca4b2c978ac2b38f2, matching the checksum on the ecss.nl standard page) and read [F]. Clauses used in
  Ch. 1–4: 5.1–5.3 (geomagnetic field; IGRF-12 requirement, AE-8/AP-8 own-field rule, external field models,
  dipole tailoring); 6.1–6.3 with Tables 6-1 to 6-4 (TSI 1361 W/m², aphelion 1316, perihelion 1407; eq. 6-1, 6-2;
  Kp/ap; fixed index values 65/140/250 long-term, 65/140/300 short-term, Ap 0/15/45 and 0/15/240; ap storm profile;
  "worst-case values without additional margin"); 8.1.2–8.1.7 (ionosphere, auroral zone 60–77° magnetic latitude,
  plasmasphere L 3–6, magnetopause ~10 R_E, bow shock, magnetotail ≥ 500 R_E, solar wind 95 % p / 4 % α / 1 % minor,
  468 km/s typical); 9.1–9.3 (radiation belts, SEP, GCR "a few particles cm⁻² s⁻¹", shielding; AE-8/AP-8 with
  Table 9-1 fields; MIN/MAX choice and conservative pair; SAA drift 0.3°/yr since 1960; ESP for ≥ 1 yr; CREME96 or
  Tables B-10 to B-12; ISO 15390 for GCR; shielding methods; specification contents); Annex A Table A-1 (cycle 23
  sequence), Annex B.1 and eq. B-1, Table B-2, Annex B.6–B.8 with Tables B-8 to B-12 and eq. B-10 to B-15; Annex I.1.3
  (AE-8/AP-8 accuracy factor 2, up to 4.5); Table I-4 (ESP benchmark). The Tables B-10 to B-12 values used in
  `analysis/ch04_let_spectra.py` are extracted to `analysis/data/ch04_ecss_tables_B10_B12.json` with provenance.
- **SPENVIS** — the solar-proton background page (SPENVIS help, Background, solar proton models; reached from
  https://www.spenvis.oma.be/) and the GCR background page https://www.spenvis.oma.be/help/background/gcr/gcr.html were read on 2026-12-01 [F]. Content
  used: King (1974) spectra and the August 1972 anomalously large event; JPL model description with the Rosenqvist
  et al. parameters for > 10 and > 30 MeV (log₁₀ mean 8.07 and 7.42, log₁₀ σ 1.10 and 1.2, w 6.15 and 5.40 events per
  active year); Tranquille and Daly confidence levels (2 and 3 yr: 95 %); ESP worst-case > 30 MeV event 1.32 × 10¹⁰
  cm⁻²; solar maximum as 7 of 11 years (−2.5 to +4.5 yr); proton rigidity R = (E² + 1862E)^{1/2}/1000 GV; Earth
  shadowing in the attenuation factor; ISO 15390/CREME96/force-field descriptions.
- **SWPC-CYCLE** — the page was re-read on 2026-12-01 [F]: updated prediction since February 2025, nonlinear fit
  refreshed monthly, bands = first three quartiles (25/50/75 %) of past-cycle deviations; Cycle 26 expected to begin
  January 2029–December 2032. The JSON files used were downloaded the same day.
- **GFZ-KP** — the data file header (CC BY 4.0; SN from WDC-SILSO under CC BY-NC 4.0, described by Clette and Lefèvre
  2016; F10.7 from DRAO/NRCan, described by Tapping 2013; recommendation to use observed F10.7 for atmospheric
  studies; ap × 2 nT at 50° geomagnetic latitude) was read on 2026-12-01 [F]. Clette and Lefèvre (2016) and Tapping
  (2013) are named only as credited in that header and are not cited as separate sources.
