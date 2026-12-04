# P2 Chapter 13 — changes log

## 2026-12-03 — first draft (agent P2d, chapters 13–15, appendices, front and back matter)

- Wrote `chapters/13_small_satellite_sar.md` (≈7200 words): sections 13.1–13.7 per PLAN, derivations (NESZ scaling
  with aperture, take energy, battery source resistance and maximum power transfer, pulse buffer, raw SAR rate,
  multipactor voltage), WE13.1 energy and power of a 60 s ICEYE-class take on the EOSAT-1 battery, WE13.2 one scene
  against the S-band downlink; verdict table; 8 problems with answers.
- Script `ch13_sar_feasibility.py` (+ JSON, NPZ); `NUMBERS_ch13.md`. Figures 13.1 needs-vs-bus ratios, 13.2 take timeline.
- Headline: energy fits (34.2 Wh, 1.2 orbits to recharge) but the 0.05 Ω internal resistance (`eps.yaml`) drops the bus
  below the 28.4 V load-shed level 5 s into a 2 kW take; 13.3 kW peak is 2.5× the battery's maximum transfer; one
  10 s scene = 843 MB = 4.3 days of HIGH; X-band ≈9.4 Mbit/s for 20 scenes/day.
- Plan deviations: Fig 13.1 "mass–power map of small SARs" replaced by a needs-vs-resources ratio chart (only one small
  SAR, ICEYE, is in the verified sources). Problem 4 made quantitative (peak RF voltages). Receive window computed from
  the swath's echo spread (70 %), not the 20 % assumed in Ch. 12 P12.5; the difference is explained in the text.
- No baseline finding (the radar is a what-if). No new sources or extensions.
