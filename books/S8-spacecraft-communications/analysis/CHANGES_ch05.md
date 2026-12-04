# S8 Chapter 5 — drafting log

## 2026-12-01 — first full draft (agent S8b)

- Wrote `chapters/05_coding_and_framing.md` (about 7 000 words): sections 5.1–5.7 per PLAN, three worked examples, 8 problems with answers.
- Scripts: `ch05_frame_expansion.py` (uses smo_rfsim.ccsds encoders as route 2), `ch05_coding_gain.py` (union bound, own soft-decision Viterbi Monte Carlo, RS formula, BI-AWGN capacity), `ch05_cltu.py`, `ch05_problems.py`. Numbers in NUMBERS_ch05.md.
- Figures: `fig_s8_05_1_tm_path.py`, `fig_s8_05_2_cltu_rejection.py` (added beyond PLAN), `fig_s8_05_3_ber_curves.py` (PLAN figure 5.2, renumbered by order of first reference).
- Plan deviations: analysis file names follow the `chNN_` convention; LDPC/turbo BER curves are not computed (no decoder simulated); capacity limits shown instead.
- No new references (all keys from SOURCES.md). BALDI13 abstract re-fetched to confirm the claim made about it.

### Design-review finding
- **S8-DR-50 (provisional)** — HIGH-rung coding gain. `ttc.yaml` credits RS(255,223) alone with 6.0 dB; computed hard-decision gain at 1e-5 is 3.43 dB (required 6.16 dB vs 3.6 dB). HIGH worst margin (Troll, 5°) 26.0 → 23.4 dB. Options: (a) set 3.4 dB and regenerate manual §3.2 / link_budget_ladder (recommended); (b) fly conv+RS on HIGH (199.6 kHz QPSK, +3.91 dB); (c) LDPC. Concatenated gain agrees (7.34 vs 7.5 dB).

### Notes for the volume editor
- NUMBERS.md S1 omits the 4-byte ASM: symbol rates are 0.31 % higher (2310.7 / 36 972.0 / 73 944.0 sym/s; 3.12 / 49.91 / 99.82 kHz). Chapter 4's values unaffected at its precision.
- Open check: overlay concatenated curve on CCSDS130_1 published I = 5 curve.

### Notes for the simulator owner (not spacecraft findings)
- rfsim.yaml `convolutional_enabled: false`: simulated bit stream is RS-only on SAFE/LOW while ttc_basic credits the concatenated gain.
- tx_chain encodes the 5 RS codewords sequentially (no I = 5 interleaving); no pseudo-randomiser applied; RS field is reedsolo default (not CCSDS generator / dual basis); conv encoder lacks the CCSDS G2 output inversion. Each would fail a compatibility test against a CCSDS ground decoder.
