# S7 Chapter 14 — number log

Scripts (run 2026-12-01): `ch14_saturation.py` (calls the simulator's `TMBuilder`), `ch14_gps_plausibility.py`,
`ch14_p10_review.py` (ast parse of `service_dispatch.py`), `ch14_problems.py`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| HK structures / fields | 11 / 335 | — | C | `telemetry/hk_structures.yaml` | 11 = NUMBERS inventory |
| Fields by format | H 116, h 75, B 112, I 20, i 12 | — | C | same | sum 335 |
| 0x0217 range / resolution | 0–655.35 / 0.01 | deg | C | H, scale 100 | 65535/100 |
| 0x0217 range at historical scale 1 000 | 0–65.535 | deg | C | tm_builder comment | — |
| Packed 700 / 1e9 | 655.35 | deg | C | TMBuilder | saturation at format limit |
| Packed NaN / +inf / −inf / −1 | 0.00 | deg | C | TMBuilder | reproduced directly; Python int(round(nan)) raises, handler packs 0 |
| Drift nominal / +3σ / failed | 1.0368 / 2.0736 / 43.2 | s/day | C | 12, 4, 500 ppm (`obdh.yaml`) | NUMBERS H3a, H3b, H3d |
| Holdover to a 5 s step, nominal / +3σ | 4.82 / 2.41 | days | C | 5 s (manual §7) | 5/1.0368, 5/2.0736 |
| Failed oscillator to 5 s | 2.78 | h | C | — | — |
| Bound B(t_h) at 1 h, 1 orbit, 12 h, 1 d, 3 d, 7 d | 1.086, 1.136, 2.037, 3.074, 7.221, 15.515 | s | C | (12+12) ppm·t + 1 s [A: e0 = 1 s] | B(0) = e0 |
| Failed osc. offset after 1 h | 1.8 | s | C | — | above bound 1.086 |
| Failed osc. exceeds bound after | 2 101 | s | C | e0/(500−24 ppm) | — |
| service_dispatch.py lines / functions / >60 lines | 3 438 / 69 / 19 | — | C | ast | `wc -l` |
| Longest function | 253 | lines | C | `_route_payload_cmd` | — |
| `_handle_s6` / `_decode_mem_request` / `_crc16_ccitt` | 107 / 30 / 11 | lines | C | ast | — |
| Broad except handlers / asserts / while loops | 5 / 0 / 0 | — | C | ast | — |
| Explicit failure reports in S6 path | 13 | — | C | calls to generate_s1_exec_fail | — |
| CRC-16 implementations in sim packages | 3 | — | C | regex `def _?crc16` | — |
| P14.2 S11 static storage | 1 023 octets × 256 = 261 888 octets (255.75 KiB) | octets | C | 6 + (1024 − 5 − 2) | — |
| P14.3 voted failure, independent / correlated / ratio | 3.00×10^-6 / 2.0×10^-4 / 66.7 | — | C | p = 10^-3, 0.1, 0.5 [A] | first order 3p² |
| P14.4 shift / scaled / resolution | 1 / 20 000 / 2 | — | C | 40 000 into int16 | — |
| P14.7 best integer scale / resolution | 364 / 0.00275 deg | — | C | 65535/180 | max 180.04 deg |
