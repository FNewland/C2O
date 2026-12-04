# S6 Chapter 5 — EOSAT-1 extension proposals

Proposed 2026-12-01 for the editor to merge into EOSAT1_EXTENSIONS.md.

## E2 (clarification) — EDAC code for the SDRAM
Chapter 5 derives (39,32) extended-Hamming SEC-DED as E2 states. D3 extension X-2/X-3 reads the GR712RC SDRAM EDAC as the Reed–Solomon option (32 data + 16 check bits) and proposes a 24 h scrub. The chapter treats SEC-DED uncorrectable rates as an upper bound for the RS option. **Editor to settle the flight code with D3** once the GR712RC user manual (SOURCES §9) is verified.

## E3-a — HK store flash endurance requirement
- **Value.** NOR flash holding the S15 HK store rated for ≥ 2.5 × 10⁴ program/erase cycles at the upper board temperature (or a store layout that wear-levels over the device).
- **Reasoning.** Slot model: all 11 HK structures enabled for the 3-yr design life → 12 097 cycles; × 2 wear-out margin `[ASSUMPTION]` → 24 194. Default SIDs give 5 435 cycles.
- **Source.** `analysis/ch05_memory_map.py`; finding S6-DR-24.
- **Consistency.** No configuration value changes.

## A-5.1 — Wear-out margin factor 2 on P/E cycles (assumption, author to rule).
