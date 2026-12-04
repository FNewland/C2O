# Sources added by the Chapter 9–12 drafting pass (for the editor to merge into SOURCES.md)

Format as SOURCES.md. Checked 2026-12-01.

## B. Environment models, data and their reference papers

54. **FORSYTHE2024** — Forsythe, V. V., Bilitza, D., Burrell, A. G., Dymond, K. F., Fritz, B. A. and McDonald, S. E.,
    "PyIRI: Whole-globe approach to the International Reference Ionosphere modeling implemented in Python,"
    *Space Weather* 22(4), 2024. https://doi.org/10.1029/2023SW003739 ; software https://pypi.org/project/PyIRI/
    (documentation https://pyiri.readthedocs.io/). Open access (record in DOAJ). Checked 2026-12-01 [S; F: DOAJ
    record via library.kab.ac.ug giving authors, journal, volume 22, year 2024, DOI]. The IRI electron-density
    implementation used for the EOSAT-1 plasma along the track (Ch. 9). PyIRI 0.1.7 used; it returns electron
    density only, so electron temperature is an assumption in Ch. 9.

## Notes on existing entries (facts read during this pass, for SOURCES.md "what it supports")

- **NASA-STD-4005** — fetched the PDF (A w/Change 1, revalidated 2021-11-17): scope > 55 V power systems in LEO,
  latitudes −50° to +50° (§1.1–1.2); SCR 1–14 (arc prevention, Debye-length vents SCR 7, test-only verification
  SCR 13–14); snapover measured as low as 80 V (SCR 3).
- **NASA-HDBK-4006** — fetched the PDF (A, revalidated 2024-01-26): Debye length 743√(Te/n) cm (Eq. 3); F2 peak
  1e6 cm⁻³ noon, 1e5 midnight; Te 0.1–0.2 eV (§4.1.2); negatively grounded array floats ≈ 90 % of bias (§5.2.1.2,
  Eq. 17); arcing below about −100 V, inception as low as −75 V (§5.1(a), §6.1.1); 28 V exceptions at high
  inclination during substorms (§6.1.1); internal charging mainly in auroral zones, belts, SAA (§4.2.5).
- **NASA-HDBK-4002B** — fetched: 0.1 pA/cm² and 2 × 10¹⁰ e/cm² in 10 h (§4.1.7); auroral charging to −3 000 V,
  ADEOS-II failure (§1); differential < 100 V no ESD problem (§4.2.2); grounding R < 2 × 10⁹/A (Eq. 11), 10⁷ Ω
  visible surfaces (§5.2.1.3.1), 3 cm² / 25 cm floating conductors and ECSS 1 cm² (§5.2.3.2.1); internal
  dielectrics 10⁴–10¹¹ Ω cm (§5.2.1.5); 110/130 mil shielding for GEO (§5.2.1.2); Bodeau 0.01 pA/cm² (§5.2.3.2.2).
- **BANKS2004** — fetched the PDF: Kapton H yield 3.0 × 10⁻²⁴ cm³/atom confirmed (Table 1; other measurements
  2.89 ± 0.6, 1.5–3.1); Mylar D 3.0; polyethylene 3.97; FEP 0.03–0.05 and 0.037; metals and silicones have no
  meaningful yield; ~14 % initial reaction probability; LDEF ram fluence 9.09 × 10²¹ atoms/cm²; 1 300 Å SiOx on
  ISS array blankets. The "to be confirmed" note in SOURCES.md entry 44 can be closed.
- **GSFC-OUTGAS** — fetched the user guide: 125 °C, 24 h, collector at 25 °C, 12.7 mm from the port; listing
  criteria TML ≤ 1.0 %, CVCM ≤ 0.10 %; caveats on data age, lot variation and batch testing.
- **NIST-STAR** — the ESTAR aluminium table was retrieved and stored as
  `analysis/data/ch09_estar_aluminium.txt` (kinetic energy, collision, radiative, total stopping power, CSDA range,
  radiation yield, density effect).
