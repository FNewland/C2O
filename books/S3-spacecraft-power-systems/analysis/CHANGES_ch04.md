# CHANGES — Chapter 4 drafting pass (2026-12-01)

- Wrote `chapters/04_array_degradation.md` (≈6500 words): environment, displacement damage, annealing, JPL
  equivalent-fluence method, NRL DDD method, WE4.1 (EOSAT-1 fluence from the open JPL tables), coverglass trade,
  EOL I–V, non-radiation losses, charging and secondary arcing, WE4.2 (ageing laws), EOL factor build-up; 7 problems
  with answers.
- Script `analysis/ch04_array_fluence.py`. Table values transcribed from Anspaugh (1996) (NTRS 19970010878, already
  in SOURCES.md): Tables 9-44..9-48 (80°) and 9-49..9-53 (90°) at 277/463/555/833 km, eight shield thicknesses, read
  from the page images 9-49 to 9-58; Tables 6-1 and 6-2 fit coefficients (page 6-3). No new reference added.
- Figures fig_s3_04_1..4. Plan deviation: Figure 4.1 shows fluence versus altitude from the JPL tables instead of
  AE9/AP9 spectra (AE9/AP9 and SPENVIS were not available in this environment; open question 7 remains).
  Figure 4.2 redraws the JPL fits rather than digitised plots.
- **Design-review finding (new, F10):** the configuration's 2.75 %/yr array degradation is not supported by the
  trapped-radiation environment of EOSAT-1's orbit: three years of AE8/AP8 trapped radiation give at most 1.3 % Pmp
  loss (1.61e12 e/cm² on the wings); the config factor would need 1.5e14 e/cm² (93×). Options (§4.6.2): keep as a
  documented conservative allowance (recommended now), build up from D3 solar-proton fluence + manufacturer
  remaining factors + explicit UV/contamination allowances (recommended Phase C), or lower the rate. Book keeps
  2.75 %/yr pending the author's ruling.
- Requests: D3 to supply the solar-proton fluence for the mission dates through the geomagnetic cutoff of a 97.4°
  orbit; S2 to supply wing eclipse-exit temperature (EXT-S3-07) used in the arcing voltage.
