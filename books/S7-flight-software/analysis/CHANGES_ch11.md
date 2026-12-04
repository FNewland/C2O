# S7 Chapter 11 — change log

## 2026-12-01 — first draft (agent S7c)

Written: `chapters/11_maintenance.md` (about 6 100 words); `analysis/ch11_patch_uplink.py` (+ json),
`NUMBERS_ch11.md`, `EXTENSIONS_ch11.md`; figures `fig_s7_11_1_chain`, `fig_s7_11_2_images`,
`fig_s7_11_3_segment` (figure numbers 11.2/11.3 swapped relative to the plan to follow text order).

Plan deviations: worked examples renumbered in text order (11.1 ops-card skeleton, 11.2 full image at line rate
= H4, 11.3 realistic upload with real passes). H4c reproduced (1282.0 s); the 514 s maximum pass of the
`ttc.yaml` comment is replaced by the propagator's 570 s (O1 NUMBER_LOG 9.5 min), as NUMBERS.md asked.
Stop-and-wait discipline added because EOSAT-1's TM frames carry no CLCW (no COP-1 streaming without an OCF).
The simulator's encode_cltu and build_tc_packet confirm the 626/528-octet figures.

Design-review findings (provisional):
- **S7-DR-37** The only on-board image integrity check is MEM_CHECK's CRC-16 over at most 65 535 octets
  (16 requests for an image, 1.53e-5 miss probability per slice); boot-loader CRC algorithm unspecified.
  Options: E-7 CRC-32 at boot plus a CRC-32 check subtype (recommended).
- **S7-DR-39** The boot loader's command subset (manual §3.2; engine boot-loader gate) contains no S6, yet the
  manual's crash-recovery workflow (§3.4) and the memory_map comment assume uploads in the boot loader. With two
  bad images the spacecraft cannot be recovered by upload. Options: admit S6 load/dump/check for app_a/app_b/config
  in the boot loader, with an arm step (recommended); document the limitation.

Open question Q4 of the plan (OBC_SELECT_IMAGE): written as [EXTENSION] per E-7, with details in EXTENSIONS_ch11.md.
