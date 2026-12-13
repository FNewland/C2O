# S6 Chapter 14 and appendices — number log

Scripts: `ch14_injection_campaign.py` (simulator, seed 20260731, BreakpointManager restore per case), `ch14_memory_check.py`, `ch14_test_levels.py` (uses `tools/testlevels`), `ch14_problems.py`, `A_datasheet.py`, `B_codes.py`; results `results_ch14_*.json`. Run 2026-12-01.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| MPE / workmanship / protoflight random | 5.57 / 6.79 / 8.19 | grms | T | SpaceX RPUG v11 breakpoints; GEVS | testlevels benchmarks (App. C) |
| PF random duration | 60 | s/axis | T | GEVS | |
| OBC thermal ranges acc / PF / qual | −17.6…+38.0 / −22.6…+43.0 / −27.6…+48.0 | °C | T | predicted −12.6…+33.0 [V1-X06] | V1 H3.2 |
| PF cold vs MCS red-low | −2.6 | K | C | −20 °C (`mcs/limits.yaml`) | V1 H3.4 |
| GEVS cycles total / before system / system | 12 / 8 / 4 | – | T | testlevels standard file | |
| Zero-event factor 95 % | 3.00 | – | C | −ln 0.05 | |
| Fluence for σ_UL 1e-10 cm² | 3.00e10 | /cm² | C | | |
| Fluence and beam time for 100 events at 1e-10 cm², 1e8 /cm²/s | 1e12; 1e4 s = 2.78 h | – | C/A | illustrative σ and flux | |
| Zero-failure n, 99 % / 99.9 % at 95 % | 299 / 2 995 | – | C | | MC pass prob 0.0491 at p = 0.99 |
| Campaign: watchdog_reset NOMINAL | bootloader at 1 s, cause 2, no auto-boot in 60 s | – | T | | control run: no change |
| Campaign: boot cmd → application | 10 | s | T | | CRC window 10 s (Ch 4) |
| Campaign: watchdog_reset SAFE | no reboot in 120 s | – | T | | confirms S6-DR-07 |
| Campaign: memory_corruption | reboot, cause 3, mem_errors +10, no 0x0302 event | – | T | | |
| Campaign: segment fail | mem_errors +1, mmm_used +6.25 points | – | T | | |
| Campaign: bus A | emergency, no switch; with OBC_SELECT_BUS B: recovered | – | T | | confirms S6-DR-02 |
| Campaign: five crashes | reboot_count 1–5, emergency on 5th; sw_image 0,1,0,1,0; auto-boot from bootloader 10 s | – | T | | |
| Campaign: clock drift 500 ppm, 3 600 s | 500.0 ppm, 1.800 s | – | T | | closed form 1.8 s |
| MEM_CHECK CRC on board / ground | 0x578A / 0x578A | – | T/C | 65 535 bytes, patch at 0x00180100 | binascii.crc_hqx; one-bit flip → 0xCFE6 |
| Checks per 512 KiB image (u16 length) | 9 | – | C | | |
| MEM_LOAD commands per image | 1 024 | – | C | 512 B max | |
| CRC-16 primitive factor, order | 0xF01F, 32 767 | – | C | | |
| HD-4 data length | 32 751 bits (4 093 bytes) | – | C | order − 16 | |
| Undetected double pairs in 65 535 B | 3 932 168 (2.86e-5) | – | C | pairs k·32 767 apart | demonstration flip: CRC unchanged; CRC-32 detects |
| Bring-up current at 24 V | 0.104 | A | C | 2.49 W | |
| Problem answers | `results_ch14_problems.json` (14.2: 12.19 h per cycle, 48.7 h; 14.6: 2 302) | | C | | testlevels 12.19 h benchmark |
| App. B vectors (SEC-DED, CRC, CUC) | Tables B.4–B.7 | – | C | `B_codes.py` | crc_hqx; ch05 codeword assertion |
