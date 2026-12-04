# S7 Chapter 13 — proposed EOSAT-1 extension values

These refine extension E-1 (companion FPGA) for the radiation analysis of WE13.3; they change no configuration value.

| ID | Item | Value | Reasoning | Status |
|---|---|---|---|---|
| X-ch13-1 | User flip-flops in the FPGA design | 2 000 in total; 51 in the watchdog and reconfiguration module (Ch. 12 Listing 12.4 count) | Order-of-magnitude count for a bit-serial BCH decoder, CLTU search, VC multiplexer, randomiser, RS encoder (Ch. 12 counts the RS registers), register interface and FIFOs; the watchdog figure is the count of Chapter 12's listing | 2 000 [ASSUMPTION], to be replaced by synthesis results (S6/S7); 51 from Ch. 12 |
| X-ch13-2 | Per-bit upset rate of user flip-flops | equal to the RAM cell rate of E-6: 4.66×10^-10 /bit/day | No part cross-section available; E-6 is the volume's flight estimate | [ASSUMPTION] pending D3 and S6 |
| X-ch13-3 | Mitigation policy | selective TMR with per-clock feedback voting on the watchdog/reconfiguration module and the TC decoder control FSM; CRC on frame buffers; no TMR on the TM encoder datapath; safe FSM encoding with recovery to a function-safe state | WE13.3: 1.02×10^-3 expected design upsets in 3 years at the estimated rate | proposed |
