# S7 Chapter 13 — change log

## 2026-12-01 — first draft (agent S7d, last agent of the volume)

Written: `chapters/13_hdl_verification.md`; `analysis/ch13_bch_golden.py` with `ch13_bch_enc.vhd` (bit-serial BCH
encoder, VHDL-2008), `ch13_tb_bch.vhd` (self-checking testbench) and `ch13_bch_vectors.txt`; `ch13_coverage.py`,
`ch13_wd_formal.py`, `ch13_tmr_reliability.py`, `ch13_problems.py` (+ json); `NUMBERS_ch13.md`, `EXTENSIONS_ch13.md`;
figures `fig_s7_13_1_cocotb`, `fig_s7_13_2_coverage`, `fig_s7_13_3_tmr` (scripts use the shared `_s7fig.py`).

Worked examples: WE13.1 BCH encoder/decoder against a CCSDS 231.0-B-4 reference and against the simulator model
(VHDL 1 000/1 000 pass under GHDL 4.1.0; 12 600/12 600 single errors corrected; 390 600/390 600 double errors detected;
simulator encoder differs on 10 006/10 006 blocks, its corrector turns 241/500 standard blocks into wrong data);
WE13.2 watchdog reset property, plain k-induction depth T+1 (ge) / T+2 (eq), 1 with the invariant cnt = mon;
WE13.3 TMR benefit at the E-6 rate: 1.02e-3 expected upsets in 2 000 user flip-flops over 3 years; selective TMR on the
51 watchdog flip-flops.

Design-review finding: BCH non-conformance, merged with Ch. 5 S7-DR-51 and Ch. 12 S7-DR-38 as final **S7-DR-05**.

Plan deviations: cocotb and SymbiYosys are not installed on the build machine. WE13.1 uses a VHDL self-checking
testbench run with GHDL (the cocotb test is shown as a listing); WE13.2 performs the bounded check and k-induction by
explicit-state enumeration in Python, with the SymbiYosys property shown as a listing. Fig 13.2 is drawn from the
Python model's coverage run (no `hdlkit` exists). Watchdog flip-flop count changed from 40 to 51 after reading Ch. 12
Listing 12.4 (editor's note in CHANGES_ch12.md).

Sources: no new references. Checked by direct fetch on 2026-12-01: CCSDS 231.0-B-4 §3.2.2, §3.2.3, §3.3.1–3.3.2,
§3.4, §5.2.2.2, §5.2.4.1 (complemented parity, filler bit zero, fill pattern, start and tail sequences).
Style: `books/kit/style/ai_tells_scan.py` zero hits A–K; no prose em dashes outside headings and captions.
