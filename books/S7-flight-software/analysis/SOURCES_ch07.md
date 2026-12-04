# S7 Chapter 7 — new source (for the editor to merge into SOURCES.md)

| Key | Full citation | URL | Open? | Checked | Supports |
|---|---|---|---|---|---|
| IERS-LS | IERS Earth Orientation Centre (Paris Observatory), *Leap_Second.dat*: TAI − UTC from 1972, "Updated through IERS Bulletin 72 issued in July 2026", file expires 28 June 2027. | https://hpiers.obspm.fr/iers/bul/bulc/Leap_Second.dat | Open | 2026-12-01 F (downloaded; entries from 1999: 32 s; 2006-01-01 33; 2009-01-01 34; 2012-07-01 35; 2015-07-01 36; 2017-01-01 37). Cross-checked against IANA tzdb `leap-seconds.list` (https://data.iana.org/time-zones/tzdb/leap-seconds.list), same values. | Ch. 7 §7.2.3: five leap seconds since the EOSAT-1 wire epoch; TAI − UTC 32 s at the epoch; J2000.0 TT = 11:58:55.816 UTC (S7-DR-73) |

No other new references: every other citation in Chapters 5–8 uses a key already in SOURCES.md (CCSDS-133, -132,
-232, -232.1, -231, -131, -732, -301, -660; ECSS-PUS, ECSS-OBCP, ECSS-E-70-11, ECSS-E-70-31, ECSS-AS-50-25; SOA-2026;
MCO). Facts about the CCSDS first-header-pointer values (132.0-B-3 §4.1.2.7.6.4–5, master channel frame count
§4.1.2.5) and the BCH codeblock (231.0-B-4 §3.2–3.4: parity complemented, filler bit zero, fill 0x55, tail
C5C5C5C5C5C5C579) were re-read from the CCSDS PDFs on 2026-12-01.
