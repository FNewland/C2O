# S7 Chapter 10 — change log

## 2026-12-01 — first draft (agent S7c)

Written: `chapters/10_storage_memory.md` (about 7 100 words); `analysis/ch10_contacts.py`, `ch10_store_fill.py`,
`ch10_edac_scrub.py` (+ json), `NUMBERS_ch10.md`; figures `fig_s7_10_1_memmap`, `fig_s7_10_2_storefill`,
`fig_s7_10_3_scrub`.

Plan deviations: worked examples renumbered in text order (10.1 store endurance, 10.2 S13 transfer [new],
10.3 gain patch, 10.4 EDAC). Contact windows computed with the simulator's propagator (read-only library use, as
`sim/tools/pass_gap_analysis.py`); O1 statistics reproduced. A second gap convention (merged coverage) is
reported beside O1's.

Corrections to volume files (for the editor, not edited here):
- NUMBERS.md H2 gives the HK packet rate as 2.3083 packet/s; the sum over the 11 SIDs is exactly 2.3000. The
  endurance (2.17 h, 1.38 orbits) is unchanged.
- The packet fraction including the 4-octet ASM is 1107/1279 = 0.8655; H1c's (1107/1115)(223/255) = 0.8682 omits
  it (0.31 %). No conclusion changes.
- `ttc.yaml` comments (0.82 orbits played per 514 s pass) predate the HK growth; with 1755.4 bit/s and the 570 s
  longest pass, a LOW dump plays back 0.62 orbits.

Design-review findings (provisional):
- **S7-DR-34** HK store (18 000 packets, 2.17 h at all SIDs) cannot bridge the longest Iqaluit + Troll gap
  (2.44 h, 20 240 packets); 4.727 h of HK overwritten in 48 h in simulation. Options: 25 300 packets (fits the
  existing 4 MiB partition, recommended); reduce stored set during commissioning; add a station.
- **S7-DR-35** Ground-driven S13 with one TC per 1024-octet block: 994.6 s stop-and-wait (2.56 mean passes),
  344.1 s pipelined, 309.1 s if streamed on board. Options: pipeline on ground; on-board-driven block-range mode
  (recommended); CFDP.
- **S7-DR-36** S6 limits declared twice and inconsistent: `memory_map.yaml` max_dump_bytes 1024 vs
  `pus_services.yaml` s6.max_dump_bytes 4096; max_check_bytes 1 MiB cannot be expressed in TC(6,9)'s uint16
  length. Options: single declaration + consistency test (recommended); 32-bit length fields.

Assumptions: SEC-DED (72,64) layout; target 1e-3 uncorrectable words per mission; 10 cycles per scrubbed word.
