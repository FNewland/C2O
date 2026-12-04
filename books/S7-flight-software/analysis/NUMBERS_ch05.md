# S7 Chapter 5 — Number log (The space link seen from software)

Script: `analysis/ch05_link_overheads.py` (run 2026-12-01; Python 3, PyYAML; imports the simulator's
`smo_common.protocol.ecss_packet.build_tc_packet`, `smo_common.telemetry.tm_builder.TMBuilder` and
`smo_rfsim.ccsds.tc_cltu/tm_frame` as second routes only). Output: `analysis/ch05_link_overheads.json`.
Labels: C calculated from configuration; A assumed.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 5-1 | TC[17,1] packet | `18 01 C0 01 00 04 20 11 01 7A 41`, 11 | octets | C | APID 1 (`mission.yaml`), seq 1 [A], TC sec. hdr 0x20/17/1 | Identical octets from simulator `build_tc_packet` |
| 5-2 | Packet data length field / CRC | 4 / 0x7A41 | — | C | CCSDS 133.0-B-2; CRC-16 0x1021 preset FFFF | Length identity $N = 6 + L + 1 = 11$ |
| 5-3 | TC frame (Type-AD), length field | 18 octets, 17 | — | C | SCID 1 (`rfsim.yaml`), VC 0, N(S)=0 [A]; CCSDS 232.0-B-4 §4.1 | Field = octets − 1 |
| 5-4 | FECF AD / BD | 0x432E / 0x053A | — | C | as 5-3 | Different bypass bit gives different FECF (expected) |
| 5-5 | CLTU | 34 octets, 3 fill, 3 codeblocks | octets | C | CCSDS 231.0-B-4 §3, §5 | Each codeblock divisible by g(x) after un-complementing (polynomial division) |
| 5-6 | BCH parity octets (CCSDS) | 0xC2, 0xEC, 0x58 | — | C | g(x)=x^7+x^6+x^2+1, complemented, filler 0 | Simulator gives 0x3D, 0x12, 0xA6: bits 7–1 complementary (S7-DR-51) |
| 5-7 | CLTU time at 4000 bit/s; efficiency | 68.0 ms; 0.324 | ms; — | C | `ttc.yaml tc_uplink_rate_bps` | 34×8/4000 |
| 5-8 | Simulator bridge CLTU of bare packet | 26 | octets | C | `bridge.py` passes the packet | 2+2×8+8 |
| 5-9 | HK packets / parameters / header share | 1755.4 / 1405.8 / 19.9 % | bit/s | C | `hk_structures.yaml` | H1a; TMBuilder route in 00_baseline_check |
| 5-10 | RS interleave depth; CADU | 5; 1279 | —; octets | C | 1115 = 5×223; ASM 4 | Exact division asserted in script |
| 5-11 | Channel rate: H1c / +ASM / +ASM+OCF | 2021.8 / 2028.1 / 2035.5 | bit/s | C | factors 1.1518 / 1.1554 / 1.1596 | Frame-count method 0.1989 frame/s × 1279 × 8 = 2035.5 |
| 5-12 | Duty SAFE / LOW / HIGH (ASM+OCF) | 203.55 / 12.72 / 1.59 | % | C | rungs 1/16/128 kbit/s | HIGH = LOW/8 |
| 5-13 | Packets per frame (avg) | 11.56 | — | C | 1103-octet data field | — |
| 5-14 | Boot set SAFE duty: baseline / +ASM / +ASM+OCF | 97.6 / 97.9 / 98.3 | % | C | 847.7 bit/s (H1b) | 847.7/862.4 = 98.3 % |
| 5-15 | SAFE packet capacity (ASM+OCF); spare | 862.4; 14.7 (17.8 no OCF) | bit/s | C | | SID 3 at 6.7 bit/s fits (H1b note too strict) |
| 5-16 | Simulator-paced boot duty; pacing optimism | 84.8; 15.5 | % | C | `engine._tick_rt_emission` paces packet octets | factor 1.1554 − 1 |
| 5-17 | Frame period SAFE / LOW / HIGH | 10.232 / 0.6395 / 0.0799 | s | C | 1279×8/rate | |
| 5-18 | MEM_LOAD(512) frame / CLTU / time | 535 / 626 / 1.252 s | octets | C | `memory_map.yaml max_load_bytes` | Equals H4b |
| 5-19 | Slant range 5°; RTT; nadir one-way | 2111.7 km; 14.09 ms; 1.71 ms | | C | 513 km (`mission.yaml`), R_E 6378.137 km | Nadir 513 km / c = 1.711 ms (rfsim.yaml `delay_ms: 1.71`) |
| 5-20 | FOP K_min SAFE / LOW / HIGH | 18 / 3 / 2 | frames | C | $t_{loop}=t_{CLTU}+t_{RT}+2\,t_{frame}$ | Limiting case: $t_{frame}\to0$ gives 2 |
| 5-21 | Max MEM_LOAD in one frame; its CLTU | 1001 octets; 1186 octets (2.372 s) | | C | 1024-octet frame maximum | Efficiency 0.844 vs 0.818; gap 2.6 points |
| 5-22 | APID-1 packet rate, all SIDs; seq wrap | 2.3000 /s; 1.98 h | | C | sum 1/interval | NUMBERS.md H2 text says 2.3083 (minor typo; script value 2.3000) |
| 5-23 | 118-octet event at SAFE | 0.944 s raw; 1.09 s coded | s | C | | ×1.1596 |
| 5-24 | Beacon SID 11 rate | 7.7 | bit/s | C | 29 octets / 30 s | |
| 5-25 | P(CLTU has ≥1 bit error), BER 1e-5 / 1e-6 | 0.049 / 5.0e-3 | — | C | 5008 bits | Binomial |
| 5-26 | P(≥2 errors in a codeblock / in CLTU), BER 1e-6 | 2.0e-9 / 1.6e-7 | — | C | C(64,2)p², 77 blocks | First-order approximation |
| 5-27 | SID 11 problem dump | `08 02 C0 01 00 16 10 03 19 32 9F 79 00 80 00 00 0B 0B 90 18 C4 00 00 02 00 00 01 3D 15` | — | C | TMBuilder, APID 2, CUC 849312000.5, 29.6 V, 63.4 % | Built by the simulator's own builder |
| 5-28 | APID plan problem: used / remaining; SID 1 wrap | 9 / 2038; 4.55 h | | C | 2047 usable APIDs | 16384 s |
