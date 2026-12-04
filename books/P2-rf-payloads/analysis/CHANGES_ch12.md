# P2 Chapter 12 — changes log

## 2026-12-01 — first draft (agent for chapters 9–12)

- Wrote `chapters/12_sar_fundamentals.md` (about 5300 words): sections 12.1–12.11, derivations of range and
  azimuth resolution (with the v_g/v_s spaceborne correction), the SAR radar equation and NESZ (derived in
  the text and checked by a second route), PRF limits, minimum antenna area, timing diagram, modes,
  range-Doppler processing with RCM, interferometry and polarimetry, data volume, verification table.
- WE12.1 (ICEYE-class radar from EOP-ICEYE at EOSAT-1's 513 km): NESZ −17.8 dB at 30° (published "better
  than −17 dB"); B_D 4760 Hz; PRF floor 5474 Hz; timing diagram leaves windows 5245–5295 and 5500–5545 Hz;
  selected 5520 Hz (oversampling 1.16, τ 27.2 µs); 30 km of the 52.5 km beam swath usable; A_min 1.07 m²
  vs 1.28 m². WE12.2 Sentinel-1 IW swath 274.3 km vs published 250 km (+9.7 %).
- Point-target simulation (`ch12_point_target.py`): range 1.328 m and azimuth 1.418 m −3 dB widths equal to
  0.886 c/2B and 0.886 L/2; PSLR −13.29 dB.
- Scripts `ch12_sar.py`, `ch12_point_target.py` (+ JSON); `NUMBERS_ch12.md`.
- Figures 12.1 SAR geometry (schematic), 12.2 timing (zebra) diagram, 12.3 point-target response.
- Plan deviations: PLAN's `12_sar_timing.py` / `12_point_target.py` / `12_nesz.py` merged into
  `ch12_sar.py` and `ch12_point_target.py`. The plan's check "azimuth resolution L/2 = 1.6 m" is given with the
  spaceborne correction (1.48 m). Transmit duty 15 % chosen to match Chapter 13's WE13.1 assumption.
- Note for the Chapter 13 author: the 513 km PRF windows are only about 45 Hz wide at 30° incidence and
  the raw rate (384 Mbit/s average for 100 MHz, 20 % window) is 3000 × EOSAT-1's HIGH rate.
- No new extensions; no design-review finding against the baseline (the radar is a what-if). House-style
  pass done.
