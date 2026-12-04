# S6 — EOSAT-1 extension updates from the Chapters 1–4 drafting pass

No new extension is proposed. One existing extension is refined from device data, and two drafting assumptions are recorded so the editor can see them.

## E2 (refinement) — SDRAM EDAC code

- **Finding.** The GR712RC product page [GR712RC] (read 2026-12-01) gives the external-memory EDAC as an 8-bit BCH code for SRAM and PROM and a 16-bit Reed–Solomon code for SDRAM, with a 32 + 16-bit data bus option. E2's working assumption of a (39,32) SEC-DED Hamming code is therefore not the flight code of the device E1 names. This settles the open item in E2 ("BCH SEC-DED, or the Reed–Solomon option for SDRAM").
- **Proposed wording for E2.** "256 MiB of SDRAM per OBC on a 48-bit bus (32 data + 16 check bits), protected by the GR712RC memory controller's 16-bit Reed–Solomon EDAC; boot PROM and any SRAM protected by its 8-bit BCH code. Chapter 5 derives the (39,32) SEC-DED code as the teaching case and adds the Reed–Solomon code as the flight case."
- **Consequences.** (a) Memory devices: a 48-bit-wide SDRAM array means 1.5 × the data capacity in devices (384 MiB of raw SDRAM for 256 MiB of data); Chapter 13's parts list and power budget should use that. (b) NUMBERS.md H3b, H3d–H3f were computed with 39 stored bits per 32 data bits; with 48 stored bits the per-bit rate implied by the simulator's 12.96 upsets/day falls by 39/48 and the uncorrectable-word model changes (Reed–Solomon corrects symbol errors). Chapter 8's author should recompute. Chapters 1–4 quote no number that depends on the code.
- **Used in.** Chapter 3 Table 3.1; Chapter 4 §4.1 and Figure 4.1.

## Drafting assumptions recorded (not extensions)

| Item | Value | Where | Basis |
|---|---|---|---|
| CPU-load design target at PDR | 50 % | Ch 1 R-OBC-01, Ch 3 WE3.1 | NUMBERS.md H8 assumption, pending author's margin policy |
| OBC active failure rate, dormant factor, coverage | 2 000 FIT, 0.1, 0.99 | Ch 2 WE2.1 | PLAN.md WE2.1 assumption; D4 / Ch 13 to replace |
| Selection-circuit failure rate | 100 FIT | Ch 2 WE2.1 | Illustrative, one-twentieth of the board |
| Number of CAN nodes | 7 (EPS/PDU, AOCS, TCS, TT&C, payload, propulsion, GPS) | Ch 2 trade, Figure 1.1 | Manual 04 §3.6 says "all subsystems"; HK SIDs list these units |
| Kick task 1 s / 2 ms, blocking 2 s, safety factor 2, \|B\| ≤ 50 µT | — | Ch 4 WE4.2 | Illustrative; flash timing (Ch 5) and S4 field model to confirm |
| POR hold 200 ms, NOR 4 wait states, CRC 10 instr/byte | — | Ch 4 §4.3.2 | Illustrative boot-step estimates |
| Converter efficiency 85 %, drop-out 18 V, hold-up 10 ms | — | Ch 4 §4.2 | Illustrative; S3 owns the bus transient specification |
| Brown-out example: device ±5 %, regulator ±2 %, supervisor ±1 % | — | Ch 4 §4.2, P4.4 | Illustrative values for the method |
| OBC survival range | −30 °C to +80 °C | Ch 1 R-OBC-06 | 10 K outside operating range; S2 to confirm |
