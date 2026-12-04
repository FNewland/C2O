# S7 Chapter 3 — changes log

## 2026-12-01 — first draft

Written: `chapters/03_real_time.md` (about 6 100 words); `analysis/ch03_rta.py` (RTA, hyperperiod simulation, limits,
watchdog analysis, problem numbers) and `analysis/ch03_inversion.py` (priority inversion simulation); JSON outputs;
`analysis/NUMBERS_ch03.md`; figures `fig_s7_03_1_llbound`, `fig_s7_03_2_gantt`, `fig_s7_03_3_inversion`.

Worked examples: 3.1 schedulability of E-3 (U = 0.29; R = 70/190/490 ms; simulation identical; breakdown factor 3.448, harmonic
set to U ≈ 1); 3.2 priority inversion (H response 34.0 ms without protocol, 9.0 ms with PIP or IPCP; closed-form check);
3.3 watchdog period check (worst kick interval 1.13 s; 25 missed kicks tolerated; 31.13 s blind interval; overload with
C_A = 460 ms misses RG-1 deadlines without tripping the watchdog).

Design-review finding (provisional number):
- **S7-DR-03** `obdh_basic.py` arms the watchdog only in mode 0 (NOMINAL): it is held in SAFE and EMERGENCY, so a hang in
  SAFE (the mode after every reboot and FDIR action) is never detected by the processor watchdog. Options: arm in all modes
  with a health-monitor kick; rely on the E-5 FPGA watchdog; hold only in EMERGENCY with a timeout; document as training.

Plan deviations: worked examples renumbered in order of appearance (plan WE3.3 inversion is now 3.2; plan WE3.2 watchdog is
now 3.3); figures renumbered likewise (bound is Fig 3.1, Gantt Fig 3.2). `tools/rtsched` does not exist (TOOL_MAP lists a
planned `fsw_kit`, T18); the chapter's own scripts provide the RTA and the event simulation. Liu–Layland bound derived for
n = 2 from first principles; general n stated with the limit derived. Pathfinder task timings are illustrative and labelled so.

Sources: no new references added; every citation is a key already in SOURCES.md. Re-checked on 2026-12-01 by direct fetch: NPR-7150 Appendix D (class titles; Class C examples include 'CubeSat mission software; SmallSat mission software') and FPRIME-UM (standard Svc component list, including CCSDS TcDeframer/TmFramer, SpacePacketFramer, CfdpManager and SDLS components). No new EOSAT-1 extensions; assumptions are labelled in NUMBERS_chNN.md. Not edited: PLAN.md, SOURCES.md, NUMBERS.md, EOSAT1_EXTENSIONS.md (outside this pass's file list); sim/ untouched. Style pass: books/kit/style/ai_tells_scan.py over chapters 1-4 reports zero hits in categories A-I and K; the single J hit is the word 'robust' inside a deliberately vague example requirement (Problem 1.2c). Prose em dashes outside the mandated heading and caption formats: none.
