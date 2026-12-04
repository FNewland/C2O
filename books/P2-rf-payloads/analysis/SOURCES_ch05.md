# P2 Chapters 5–8 — sources to merge into SOURCES.md

No new reference keys. Two existing keys gain supported facts, checked 2026-12-01 by WebFetch of the documents themselves.

| Key | Addition to "Supports" | URL fetched | Checked |
|---|---|---|---|
| AD9361 | Data sheet Rev. G (11/26/2024): Table 5 receive currents at 800 MHz (2RX 5 MHz 265 mA on 1.3 V); IIP3 −18 dBm at 800 MHz, max gain; RX gain range 0–74.5 dB at 800 MHz, 1 dB steps; RSSI range 100 dB; CMOS data clock max 61.44 MHz; −40 to +85 °C (Ch. 5) | https://www.analog.com/media/en/technical-documentation/data-sheets/ad9361.pdf | 2026-12-01 |
| ERIKSEN2019 | Table 3 (6 Aug 2017: NorSat-1 1 472 273 messages, 50 864 MMSIs); Table 4 one/two-antenna and long-range factors (Mediterranean messages 1383→2525→5053, ships 649→983→1580; N. Atlantic ships 491→496→497.5); long-range ≈5 % of messages, ≈20 % more ships; four-channel ASR x50; 590–630 km SSO (Ch. 5, 6) | https://publications.ffi.no/en/component/jcar/asset/dspace:6476/1753297.pdf | 2026-12-01 |
| ITU-M2084 | Capacity model details: Class A only, ΔT ≈ 7 s, τ 26.7 ms, k ≈ 1.6, 818 s visibility at 40° N, 950 km / 82.5°, footprint radius 3281 km, 1420 ships at 80 % (Table 8), 738 at 99.9 % (Ch. 6) | https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-M.2084-2007-PDF-E.pdf | 2026-12-01 |

ITU-M1371 slot facts (2250 slots/min, 256-bit slot, 24-bit buffer, BT 0.4, NRZI/HDLC, message 27 on channels 75/76 via
ITU-M2169) were taken from the standards as listed in SOURCES.md without a fresh fetch in this pass (search quota); the editor
should spot-check them against the PDF at merge. SUN2021 (NC) is cited and paraphrased only; the three example frames are
reproduced as data and checked by CRC in `ch07_adsb.py`.
