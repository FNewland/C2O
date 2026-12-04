# S7 Chapter 1 — changes log

## 2026-12-01 — first draft

Written: `chapters/01_role_and_requirements.md` (about 7 200 words); `analysis/ch01_budgets.py` and `ch01_budgets.json`;
`analysis/NUMBERS_ch01.md`; figures `fig_s7_01_1_context`, `fig_s7_01_2_layers`, `fig_s7_01_3_hk_per_sid` (scripts in
`figures/scripts/`, shared helper `_s7fig.py`).

Worked examples: 1.1 function allocation (15 services, each with one on-board owner); 1.2 resource budget (CPU 35/25/55 %
by mode; RAM 4.03 MiB of 256 MiB; flash 13.88 MiB of 2 GiB); 1.3 HK budget (1755.4 bit/s, 12.64 % of LOW, boot set 97.6 % of SAFE).

Design-review findings (provisional numbers; the last agent of the volume renumbers):
- **S7-DR-01** OBDH manual §5 (and §3.5) telemetry table (2048 / 102.4 / 5.12 bit/s, 0.1 Hz SAFE rate) disagrees with
  `hk_structures.yaml` (1755.4 bit/s; beacon SID 11, 29 octets / 30 s) and with the 1378.5 bit/s config comments; no
  configured SAFE-mode HK reduction exists although the full set is 202 % of the SAFE rung.
- **S7-DR-02** EMERGENCY mode adds +20 points of CPU load (`obdh_basic.py`): 61 % at +3σ, margin 39 %, fails the
  assumed E-9 PDR step (50 %); NOMINAL and SAFE pass.

Plan deviations: problem 6 of the plan (comparison with D1 Table 12.3.4) replaced by a margin problem (1.6), because this pass
did not verify D1's table; problems 1.7 (stored-command slot sizing) and 1.8 (boot-loader command set) added. Script name
`ch01_budgets.py` instead of reusing only `00_baseline_check.py`; H1 values are reused from the baseline JSON and re-derived.
RAM consumer sizes are assumptions (62 % of the RAM total); the conclusion (RAM is not a driver) holds with them doubled.

Sources: no new references added; every citation is a key already in SOURCES.md. Re-checked on 2026-12-01 by direct fetch: NPR-7150 Appendix D (class titles; Class C examples include 'CubeSat mission software; SmallSat mission software') and FPRIME-UM (standard Svc component list, including CCSDS TcDeframer/TmFramer, SpacePacketFramer, CfdpManager and SDLS components). No new EOSAT-1 extensions; assumptions are labelled in NUMBERS_chNN.md. Not edited: PLAN.md, SOURCES.md, NUMBERS.md, EOSAT1_EXTENSIONS.md (outside this pass's file list); sim/ untouched. Style pass: books/kit/style/ai_tells_scan.py over chapters 1-4 reports zero hits in categories A-I and K; the single J hit is the word 'robust' inside a deliberately vague example requirement (Problem 1.2c). Prose em dashes outside the mandated heading and caption formats: none.
