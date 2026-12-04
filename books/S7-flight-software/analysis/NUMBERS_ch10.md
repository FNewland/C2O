# S7 Chapter 10 — number log (storage, files and memory)

Run 2026-12-01: `python3 ch10_contacts.py`, `python3 ch10_store_fill.py`, `python3 ch10_edac_scrub.py`.

| Quantity | Value | Unit | Label | Script | Inputs / note | Independent check |
|---|---|---|---|---|---|---|
| HK packet rate, all SIDs | 2.3 | packet/s | C | `ch10_store_fill.py` | sum 1/interval over 11 SIDs | sum of 1/interval = 2.3000 exactly; NUMBERS.md H2 inputs say 2.3083 (typo, endurance unchanged) |
| HK octet rate | 219.43 | octet/s | C | `ch10_store_fill.py` | = H1a/8 | x 8 = 1755.4 bit/s (H1a, two routes in 00_baseline_check) |
| HK store endurance, all SIDs | 2.17 | h | C | `ch10_store_fill.py` | 18000 packets / packet rate | = H2; byte route 219.43 B/s x 7826 s |
| in orbits | 1.38 | orbits | C | `ch10_store_fill.py` |  | 94.49 min period (O1) |
| HK store endurance, boot set | 4.84 | h | C | `ch10_store_fill.py` | boot set [1, 11] | 18000 / (1 + 1/30) |
| 18000 x largest packet | 2.63 | MiB | C | `ch10_store_fill.py` | 18000 x largest packet | <= 4 MiB partition (pus_services comment agrees: 2.7 MB) |
| Endurance if byte-limited | 5.31 | h | C | `ch10_store_fill.py` | if the store were limited by bytes instead of packet count | 4 MiB / 219.43 B/s |
| Packet octets per channel octet incl. ASM | 0.8655 | - | C | `ch10_store_fill.py` | 1107/1279 | 1107/1279 |
| ASM overhead not in H1c | 0.31 | % | C | `ch10_store_fill.py` | ASM not in H1c overhead | 4/1275 |
| Net playback at LOW | 1511.6 | octet/s | C | `ch10_store_fill.py` | minus real-time HK | 16000/8 x 0.8655 - 219.43 |
| Net playback at HIGH | 13628.9 | octet/s | C | `ch10_store_fill.py` | minus real-time HK | = 8 x LOW capacity - HK |
| Drain ratio LOW | 6.9 | - | C | `ch10_store_fill.py` | store seconds emptied per pass second | 1511.6 / 219.43 |
| Orbits of HK played in 570 s pass at LOW | 0.62 | orbits | C | `ch10_store_fill.py` | A10.1: 60 s set-up | 510 s x 6.9 / 5669 s |
| Peak fill, routine, all SIDs | 60.9 | % of 18000 | C | `ch10_store_fill.py` | 48 h, A10.1-A10.3 | below 100 %: consistent with max gap 1.31 h < 2.17 h |
| Peak fill, LEOP, all SIDs | 100.0 | % of 18000 | C | `ch10_store_fill.py` | 48 h, A10.1-A10.3 | limiting case: max gap 2.44 h > 2.17 h endurance, so 100 % expected |
| HK overwritten, LEOP, all SIDs, 48 h | 4.727 | h of HK overwritten | C | `ch10_store_fill.py` |  |  |
| Peak fill, LEOP, boot set | 61.8 | % of 18000 | C | `ch10_store_fill.py` | 48 h, A10.1-A10.3 | 2.44 h < 4.84 h endurance |
| Packets in longest LEOP gap | 20240 | packet | C | `ch10_store_fill.py` | > 18000: circular store overwrites during the longest LEOP gap with all SIDs on | 2.44 h x 3600 x 2.3 |
| TM(13,131) packet | 1045 | octet | C | `ch10_store_fill.py` | TM(13,131) packet | 6+9+2+2+1024+2 from service_dispatch.py |
| CLTU of TC(13,130) | 42 | octet | C | `ch10_store_fill.py` | CLTU of one TC(13,130) | 22-octet frame -> 4 codeblocks |
| S13 stop-and-wait, 4 MiB | 994.6 | s | C | `ch10_store_fill.py` | request, wait for block: CLTU + light time + one-frame latency + block | bracketed: raw 262.1 < streamed 309.1 < pipelined 344.1 < 994.6 |
| S13 pipelined | 344.1 | s | C | `ch10_store_fill.py` | requests streamed, uplink-bound |  |
| S13 on-board streaming | 309.1 | s | C | `ch10_store_fill.py` | spacecraft streams, ground NAKs | = raw x (1045/1024)/0.8655 |
| 4 MiB at 128 kbit/s raw | 262.1 | s | C | `ch10_store_fill.py` | ttc.yaml comment: 262.1 s | ttc.yaml comment 262.1 s |
| Mean passes, stop-and-wait | 2.56 | mean passes | C | `ch10_store_fill.py` |  |  |
| EDAC codewords in 256 MiB | 33554432 | codewords | C | `ch10_edac_scrub.py` | 256 MiB / 8 octets | 2^28 x 8 / 64 |
| Upsets per 20 min interval, 1/day | 0.01389 | upset | C | `ch10_edac_scrub.py` | lambda T over the array | 1/72 |
| Uncorrectable words/year, 1/day, 20 min | 7.56e-08 | words/year | E | `ch10_edac_scrub.py` | 20 min scrub | approx lambda^2 T / 2N agrees to 7.45e-9 rel. |
| Over 3 years | 2.27e-07 | words | C | `ch10_edac_scrub.py` | 3 years, 20 min scrub | x 3 |
| No scrub, 3 years, 1/day | 0.0179 | words | C | `ch10_edac_scrub.py` | no scrub, 3 years: expected words with >=2 upsets | limiting case |
| Uncorrectable words/year, training rate | 1.27e-05 | words/year | C | `ch10_edac_scrub.py` | 20 min scrub | ratio to flight = 168.0 = 12.96^2 |
| No scrub, 3 years, training rate | 3.0 | words | C | `ch10_edac_scrub.py` | no scrub, 3 years: expected words with >=2 upsets |  |
| Scrub period for 1e-3 per life, 1/day | 1470.0 | h | C | `ch10_edac_scrub.py` | closed form | closed form; ratio to 20 min = 4410 |
| Same, training rate | 8.75 | h | C | `ch10_edac_scrub.py` | closed form | /168 |
| MC double-upset words, mu = 0.02, N = 4096 | 0.802 | words/interval | C | `ch10_edac_scrub.py` | N=4096, mu=0.02, 400 trials | closed form 0.808 |
| Scrub bandwidth | 0.2133 | MiB/s | C | `ch10_edac_scrub.py` | 256 MiB per 20 min | 256 MiB / 1200 s |
| Scrub CPU share | 0.35 | % | A | `ch10_edac_scrub.py` | [ASSUMPTION: 10 cycles per word] at 80 MHz | [ASSUMPTION 10 cycles/word] |
| Rate needing 1 min scrub | 297.0 | upset/day | C | `ch10_edac_scrub.py` | same 1e-3 per life target | sqrt scaling; 1 GiB gives 594 |
| Y gain address | 0x20100004 |  | C | `ch10_edac_scrub.py` | aocs_gains start + offset 4 | memory_map.yaml start + 4 |
| TC(6,2) application data | 00201000043F800000 |  | C | `ch10_edac_scrub.py` | TC(6,2) application data | IEEE 754: 1.0 = 0x3F800000 |
| TM(6,10) CRC, gains 1,1,1 | 0xB0FA |  | C | `ch10_edac_scrub.py` | TM(6,10) CRC of gains 1,1,1 | CRC routine = simulator _crc16_ccitt (check value 0x29B1, ch12) |
| TM(6,10) CRC, gains 1,10,1 | 0x5BE8 |  | C | `ch10_edac_scrub.py` | TM(6,10) CRC of gains 1,10,1 |  |
| P10.1 capacity with 25 % margin | 25300 | packet | C | `ch10_store_fill.py` | with 25 % margin |  |
| P10.1 worst bytes | 3.69 | MiB | C | `ch10_store_fill.py` | x largest packet | < 4 MiB |
| P10.2 full store dump at LOW | 1136.0 | s | C | `ch10_store_fill.py` | net playback at LOW |  |
| P10.2 at HIGH | 126.0 | s | C | `ch10_store_fill.py` | net playback at HIGH |  |
| Passes in 48 h, routine | 103 | pass | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 NUMBER_LOG 103 |
| Mean pass, routine | 7.49 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 7.5 |
| Longest pass | 570.0 | s | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 9.5 min; ttc.yaml comment 514 s |
| Median gap, O1 convention | 33.3 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 33.3 |
| Max gap, O1 convention | 79.3 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 79.3 |
| Median gap, merged coverage, routine | 34.2 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | second convention |
| Max gap, merged coverage, routine | 78.5 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s |  |
| Passes in 48 h, Iqaluit + Troll | 40 | pass | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 40 |
| Median gap, LEOP pair | 84.3 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s |  |
| Max gap, LEOP pair | 146.7 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | 2.44 h |
| Passes with max el >= 10 deg, routine | 42.5 | per day | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 42.5 |

## Assumptions in force

- A10.1 playback starts 60 s after AOS; A10.2 HIGH rung for passes with max elevation >= 10 deg, else LOW; A10.3 real-time HK continues during playback.
- [ASSUMPTION: SEC-DED (72,64) EDAC layout]; manual says only 'EDAC protected'.
- SEU rate 1/day for analysis (extension E-6, ESTIMATE); simulator training rate 12.96/day (H5c).
- [ASSUMPTION: target of 1e-3 expected uncorrectable words per 3-year mission] for illustration.
- Contact windows from smo_common OrbitPropagator (48 h, 10 s step) run read-only; O1 statistics reproduced (ch10_contacts.json check_vs_O1).
