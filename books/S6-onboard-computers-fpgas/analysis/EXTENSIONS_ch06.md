# S6 Chapter 6 — EOSAT-1 extension proposals

## E6-a — CAN bit timing
- **Value.** GR712RC CAN prescaler 8 at 80 MHz → 10 tq of 100 ns per 1 Mbit/s bit; Sync 1, Prop_Seg 5, Phase 2 + 2 tq; sample point 80 %.
- **Reasoning.** Gives 20 m maximum bus length with 5 ns/m cable and 150 ns node delay `[ASSUMPTION, replace with transceiver data]`, against < 2 m harness.
- **Consistency.** E6 bit rate unchanged.

## E6-b — Bus-load ceiling 30 % for periodic traffic `[ASSUMPTION]`
EOSAT-1 worst-case HK load is 0.31 % at 1 Mbit/s (all SIDs) and 2.4 % at 125 kbit/s. Chapter 6 recommends that the review asks for the 1 Mbit/s rate to be justified; a lower rate (250–500 kbit/s) would add timing margin. No change proposed to E6 until the author rules.

## E6-c — CAN traffic model `[ASSUMPTION]`
Every HK parameter byte crosses the bus once per structure cycle in 8-byte PDOs plus a 1 Hz SYNC (conservative: counts OBC-internal parameters).
