# S7 Chapter 4 — changes log

## 2026-12-01 — first draft

Written: `chapters/04_os_frameworks.md` (about 6 100 words); `analysis/ch04_platform_trade.py`, `ch04_service_map.py`,
`ch04_boot_timeline.py` (the last runs the simulator engine and the OBDH model as its check); JSON outputs;
`analysis/NUMBERS_ch04.md`; figures `fig_s7_04_1_trade`, `fig_s7_04_2_cfs`, `fig_s7_04_3_fprime`, `fig_s7_04_4_boot`.

Worked examples: 4.1 platform trade (RTEMS 4.25 vs FreeRTOS 3.55; robust to ± 20 % weights; 74.4 % of Dirichlet draws);
4.2 PUS service mapping (cFS 8 full / 5 partial / 2 gaps, F Prime 6 / 5 / 4; neither provides S1); 4.3 boot timeline
(single watchdog reset 41.13 s; lockout at 111.13 s by the manual; engine worst case 4768 s in the boot loader).

Design-review finding (provisional number):
- **S7-DR-04** Three different post-reset behaviours: manual (auto-boot after 10 s, lockout after three consecutive
  watchdog resets); OBDH model (auto-boot always, no consecutive-reset counter: endless 40 s cycle, 141.7 resets per orbit
  under a persistent 30 s hang; 28 resets in 300 s in the injection test); full engine (any reboot reverts to
  BOOTLOADER_OPS and cancels the pending boot: waits for ground, up to 79.3 min + 10 s with no AOCS). Recommended: auto-boot
  with a non-volatile consecutive-reset counter for watchdog/exception resets, ground-only for commanded reboots.

Plan deviations: worked examples and figures renumbered in order of appearance (trade study first, in §4.1); script names
`ch04_*` replace `04_boot_timeline.py`; the plan's check "simulator run of test_obc_startup_bootloader.py scenario" is
replaced by a direct engine run (the test file is cited for the S19 boot-loader guard). Problem 4.5 proposes that MEM_LOAD
and MEM_CHECK be accepted in the boot loader (restricted to image regions) to make E-7's double-CRC-failure case
recoverable; this belongs with E-7 / Ch. 11.

Sources: no new references added; every citation is a key already in SOURCES.md. Re-checked on 2026-12-01 by direct fetch: NPR-7150 Appendix D (class titles; Class C examples include 'CubeSat mission software; SmallSat mission software') and FPRIME-UM (standard Svc component list, including CCSDS TcDeframer/TmFramer, SpacePacketFramer, CfdpManager and SDLS components). No new EOSAT-1 extensions; assumptions are labelled in NUMBERS_chNN.md. Not edited: PLAN.md, SOURCES.md, NUMBERS.md, EOSAT1_EXTENSIONS.md (outside this pass's file list); sim/ untouched. Style pass: books/kit/style/ai_tells_scan.py over chapters 1-4 reports zero hits in categories A-I and K; the single J hit is the word 'robust' inside a deliberately vague example requirement (Problem 1.2c). Prose em dashes outside the mandated heading and caption formats: none.
