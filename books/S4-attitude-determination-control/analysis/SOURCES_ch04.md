# S4 Chapter 4 — sources added in this pass (for the editor to merge into SOURCES.md)

Format as SOURCES.md: **key** — full citation. URL. Open/closed. Checked date. What it supports.

**PYMSIS** — Lucas, G., *pymsis*: a minimal Python wrapper of the NRLMSIS models (MSISE-00, NRLMSIS 2.0, NRLMSIS 2.1), version 0.13.0 (released 8 September 2026), University of Colorado SWx TREC; MIT licence for the wrapper, the NRLMSIS 2.x code under NRL's terms (no commercial use without contacting NRL). https://pypi.org/project/pymsis/. Open. Checked 2026-12-01 (PyPI page fetched: maintainer, licence, wrapped versions and version number confirmed). Density at 513 km for the three solar cases (Chapter 4, E3); run with `version=2.0` so that it implements EMMERT-2021.

**NOAA-IGRF14 (coefficient file)** — addition to the existing NOAA-IGRF14 entry: IAGA Working Group V-MOD / NOAA NCEI, *14th Generation International Geomagnetic Reference Field Schmidt semi-normalised spherical harmonic coefficients, degree n = 1, 13*, file `igrf14coeffs.txt`. https://www.ngdc.noaa.gov/IAGA/vmod/coeffs/igrf14coeffs.txt. Open. Checked 2026-12-01 (file downloaded; header and degree-1 values g₁⁰ = −29350.0 nT, g₁¹ = −1410.3 nT, h₁¹ = 4545.5 nT at 2025.0 read). The 2025.0 main-field and 2025–30 secular-variation columns are transcribed in `analysis/ch04_igrf14_coeffs.py` for WE4.2.

**SGP4-PY** — see `SOURCES_ch02.md`.
