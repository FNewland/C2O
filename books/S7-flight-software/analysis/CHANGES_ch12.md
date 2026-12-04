# S7 Chapter 12 — change log

## 2026-12-01 — first draft (agent S7c)

Written: `chapters/12_fpga_hdl.md` (about 8 500 words); `analysis/ch12_encoder_timing.py`,
`ch12_reference_check.py` (+ json, `ch12_vhdl_listings.json` holding the exact listings), `NUMBERS_ch12.md`,
`EXTENSIONS_ch12.md`; figures `fig_s7_12_1_fpga`, `fig_s7_12_2_cdc`, `fig_s7_12_3_rs`, `fig_s7_12_4_wdfsm`
(CDC and RS figure numbers swapped relative to the plan to follow text order).

Verification run: every listing (CRC-16 VHDL and Verilog, short randomiser VHDL, watchdog VHDL with test benches)
compiled and simulated by the script with GHDL 4.1.0 and Icarus Verilog 12.0; all checks pass. CCSDS 131.0-B-5
(§4.3 RS, §9 ASM, §10.4 randomisers incl. printed first 40 bits) and CCSDS 231.0-B-4 (§3 BCH complemented parity
and zero filler, §5 start/tail sequences) were re-fetched on 2026-12-01 to confirm the definitions used; no new
references added.

Plan deviations: worked examples renumbered in text order (12.1 CRC-16, 12.2 RS resources, 12.3 encoder timing).
A watchdog VHDL listing and a TC-decoder register map (Table 12.1) were added. Verilog twin given for the CRC only.

Design-review finding (provisional):
- **S7-DR-38** Three of the simulator's link-layer models do not follow CCSDS: the randomiser sequence differs
  from the standard from the second octet (FF 5A EA ... vs FF 48 0E ...); the BCH encoder omits the parity
  complement and does not hold the filler bit at 0 (0 of 1000 codeblocks agree); the RS codec uses reedsolo's
  default field 0x11D and roots, no dual basis (codewords fail the CCSDS roots). CRC-16 is correct. The models
  cannot be golden references for `tools/hdlkit` (TOOLS.md assumption). Chapter 13 found the BCH part
  independently; the two chapters should share one register entry. Options: correct models + standard-property
  tests (recommended); document as training approximation; selectable coding.

Notes for the editor: Chapter 13 quotes 40 flip-flops for the watchdog; Listing 12.4 has 51 (binary state).
The series should decide whether EOSAT-1 flies the short or the long CCSDS randomiser (EXTENSIONS_ch12.md E-1b).
