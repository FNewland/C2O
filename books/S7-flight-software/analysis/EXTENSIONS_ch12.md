# S7 Chapter 12 — proposed EOSAT-1 extension details

Design details of the companion FPGA (E-1) and its watchdog (E-5) that Chapter 12 fixes. No configuration value is changed.

## E-1a FPGA register map (TC decoder)

As Table 12.1 of Chapter 12: identification register at offset 0x00 (design identifier and version), control, status, frame length, codeblock counters, RW1C interrupt status and mask, and a 1024-octet frame buffer at 0x400–0x7FF. The TM encoder and watchdog maps follow the same pattern.

**Reasoning.** Chapter 12 §12.5 needs a concrete interface for the driver and test bench; Chapter 13 refers to it. The 1024-octet buffer is the CCSDS 232.0-B-4 maximum TC frame.

## E-5a FPGA watchdog behaviour

| Item | Proposed value |
|---|---|
| Kick | Write of an expected 16-bit key, alternating 0xA55A / 0x5AA5; any other value expires the timer at once |
| Timeout | 60 s (E-5), counted as 60 000 ms by a 15-bit prescaler (20 000 clocks at 20 MHz) and a 16-bit ms counter |
| Unit switch | After 3 watchdog resets the FPGA requests the OBC-A/B switch and holds until power-on reset |
| Reset source | The watchdog is reset only by power-on, never by the processor |
| Size | 51 flip-flops with binary state encoding (Listing 12.4); Chapter 13 states 40 for its TMR estimate: editor to reconcile |

**Reasoning.** Independence from the supervised processor (Chapter 9 §9.3.2) and protection against a runaway write loop. The unit-switch count of 3 mirrors the three-reset rule of manual/04_obdh.md §2.2 at FPGA level.

**Consistency check.** Longer than the 30 s software watchdog, so the two never race (E-5). Listing 12.4 was simulated in GHDL with scaled generics (`analysis/ch12_reference_check.py`).

## E-1b Short randomiser selected

Chapter 12 implements the CCSDS short (255-bit) pseudo-randomiser, which the simulator models; CCSDS 131.0-B-5 §10 prefers the long (131 071-bit) sequence and makes the choice a managed parameter. The series should decide which EOSAT-1 flies (S8 and O2 interface).
