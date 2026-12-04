# Change log — Chapter 11 (drafting pass 2026-12-01 to 2026-12-03)

- Wrote `chapters/11_dark_quiet_skies.md` (about 5 300 words): §11.1–11.5; WE 11.1 (limit), WE 11.2
  (facet-model magnitude, screening bound, physical bound, one-year statistics from ESA's six reference
  observatories), WE 11.3 (carrier pfd and unwanted-emission attenuation vs ITU-R RA.769-2); 8 problems.
- New analysis: `analysis/ch11_brightness.py` → `ch11_brightness.out.json`, `ch11_brightness_samples.npz`
  (SGP4 on the orbit.yaml TLE, 365 days at 30 s); `NUMBERS_ch11.md`.
- Figures: fig_l2_11_1_mag_alt, fig_l2_11_2_passes (histogram of yearly samples in place of a single night,
  because EOSAT-1 is almost never sunlit against a dark sky from the reference sites).
- Correction to NUMBERS N-4: the governing brightness limit at 513 km is 7.0 Vmag (floor in DQSCRP17 and
  ESSB-ST-U-007 5.6 a Note), not 6.92 (formula only). Editor to update N-4 and PLAN WE 11.1.
- New sources (SOURCES_ch11.md): RA769 (ITU-R RA.769-2, fetched and read), Willmer2018 (Sun V magnitude).
- Plan deviations: T4 `tools/brightness/` does not exist; script used. Cultural/Indigenous sky content left
  out pending open question 6 (stated in §11.1).
- Design-review finding: **L2-DR-11** radio-astronomy protection unverifiable (unwanted-emission levels of the
  S-band and UHF transmitters not in the configuration; 57.8 and 63.8 dB needed at zenith) and no 5.6 d
  data-sharing/radio-quiet-zone provision; options: datasheet + EMC test (S8/V1), nominal-phase beacon masking
  (O1), SDMP data-sharing statement (L2). The ITU Art. 21 S-band pfd and UHF band findings remain with L1/S8.
- Style pass done.
