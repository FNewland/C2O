# P1 — sources added in Chapters 5–8 (pass 1, for the editor to merge into SOURCES.md)

Format as SOURCES.md. Both entries were opened with WebFetch on 2026-12-01 and their title, authors and
identifier confirmed. They are used in Chapter 5 only; Chapters 6–8 cite only keys already in SOURCES.md.

## D. Detectors, optics and open software (additions)

60. **PVEDU-SI** — C. Honsberg and S. Bowden, "Optical Properties of Silicon," *PVEducation* (online textbook), tabulating the absorption coefficient of intrinsic silicon at 300 K from M. A. Green and M. J. Keevers, "Optical properties of intrinsic silicon at 300 K," *Progress in Photovoltaics* 3, 189–192 (1995), and citing M. A. Green, "Self-consistent optical parameters of intrinsic silicon at 300 K including temperature coefficients," *Solar Energy Materials and Solar Cells* 92, 1305–1310 (2008). https://www.pveducation.org/pvcdrom/materials/optical-properties-of-silicon. Open (free to read; no licence statement on the page, so values are used as data and the figure is redrawn). 2026-12-01. *Supports:* absorption coefficient and absorption depth of silicon at the EOSAT-1 bands (Table 5.1, Figure 5.1, `analysis/ch05_detector.py` block D1); the existence of temperature coefficients for silicon's optical constants (Section 5.4.1). The two Green papers are the primary data and are cited through this page; they were not opened themselves.
61. **EMBERGER2024** — V. Emberger, R. Andritschke, P. Azhdarzadeh, G. Hauser, A. Mayr, J. Müller-Seidlitz, A. Rezaei, W. Treberer-Treberspurg, "Low temperature proton irradiation with DEPFETs for Athena's Wide Field Imager," arXiv:2406.19942 (v2, 2 July 2024; submitted 28 June 2024). https://arxiv.org/abs/2406.19942. Open. 2026-12-01. *Supports:* current-related damage rate α = 8.2 × 10⁻¹⁷ A/cm at 20 °C for silicon detectors irradiated with protons at low temperature, the comparison value 1.11 × 10⁻¹⁶ A/cm (Segneri et al., 10 MeV protons at 223 K, as quoted), the relation ΔI = α Φ_eq V, and temperature scaling with E_g = 1.12 eV (Section 5.5.2, Worked example 5.4, `analysis/ch05_detector.py` block D7).

## Sought but not verified (not cited)

- The universal dark-current damage factor of Srour and Lo (IEEE TNS 47(6), 2000): a search found only catalogue records (closed). Not cited; the open EMBERGER2024 damage rate is used instead.
- The 1 MeV neutron NIEL in silicon (95 MeV mb, ASTM E722 normalisation): used as an ASSUMPTION in Worked example 5.4 and flagged as such; a verified open source (for example the ECSS-E-HB-10-12A NIEL tables that D3 uses) should replace it.
