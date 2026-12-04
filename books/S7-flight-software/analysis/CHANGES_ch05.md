# S7 Chapter 5 — changes log

## 2026-12-01 — first draft

Written: `chapters/05_space_link.md` (about 7731 words); `analysis/ch05_link_overheads.py` and its JSON;
`analysis/NUMBERS_ch05.md`; `analysis/EXTENSIONS_ch05.md` (X-ch05-1 TC link parameters, X-ch05-2 CLCW in every
frame); figures `fig_s7_05_1_nesting`, `fig_s7_05_2_farm`, `fig_s7_05_3_duty` (scripts in figures/scripts/).

Worked examples: WE5.1 TC[17,1] to a 34-octet CLTU by hand (packet identical to the simulator's; BCH checked by
polynomial division; simulator parity octets differ); WE5.2 HK channel budget 2021.8 / 2028.1 / 2035.5 bit/s
(baseline / +ASM / +ASM+OCF), LOW duty 12.72 %; WE5.3 boot set at SAFE 98.3 %, capacity 862.4 bit/s.
Additional: FOP window K_min 18 / 3 / 2 by rung; largest MEM_LOAD in one frame 1001 octets.

Design-review findings (provisional numbers; last agent renumbers):
- **S7-DR-51** Simulator BCH: parity not complemented, filler bit not zero (same finding as Ch. 13 WE13.1; merge).
- **S7-DR-52** No TC transfer-frame layer in the simulator (CLTU wraps the bare packet): no FARM-1, CLCW, SCID or VC check.
- **S7-DR-53** TM first-header-pointer special values 0x7FE/0x7FF exchanged; frame tails filled with 0xFE instead of an idle packet.
- **S7-DR-54** Master channel frame count kept per virtual channel (one TMFrameBuilder per VC).
- **S7-DR-55** Simulator paces real-time TM on packet octets (frame/RS/ASM factor 1.1554 omitted); NUMBERS H1c omits
  the ASM (+0.31 %); the H1b check note "any further SID does not [fit SAFE]" is too strict: SID 3 (6.7 bit/s) fits.

Notes for NUMBERS.md (not edited, outside this pass): H1c/H1d/H1e exclude the 4-octet ASM (with it 2028.1 bit/s, LOW
12.68 %, SAFE 202.81 %); H2 inputs quote 2.3083 packets/s where the sum of 1/interval is 2.3000 (the JSON is right).

Plan deviations: script named `ch05_link_overheads.py` (plan: `05_link_overheads.py`); `tools/linkbudget-fsw` does
not exist (TOOL_MAP T18 `fsw_kit` not built), so the volume's own script is used. The plan's WE5.1 check "simulator
build_tc_packet and tc_cltu.py produce the same octets" holds for the packet only; the CLTU differs (S7-DR-51, -52).
Problem 5.5 (APID plan) uses a plan invented for the problem because `mission.yaml` has no `hk_apids` key.
Style: books/kit/style/ai_tells_scan.py zero hits in A–K after the pass; no prose em dashes.
