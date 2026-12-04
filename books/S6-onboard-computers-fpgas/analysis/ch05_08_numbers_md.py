#!/usr/bin/env python3
"""Write analysis/NUMBERS_chNN.md (NN = 05..08) from the scripts' .out.json files plus the
per-chapter header (inputs, labels) and independent-check summary below.  Rerun after any script."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
CH = {
 "05": (["ch05_secded", "ch05_memory_map", "ch05_problems"], """Inputs: `subsystems/memory_map.yaml`, `memory/memory_map.yaml`, `mcs/pus_services.yaml`, `telemetry/hk_structures.yaml`, `simulation.yaml` (default SIDs [1, 11]); simulator protocol overheads (6 + 9 + 2 + 2 octets) and `MAX_TM_PACKET_OCTETS` 256; O1 NUMBER_LOG max contact gap 79.3 min; design life 3 yr (series baseline). Labels: C = from configuration; X = extension E2/E3; A = assumption.

Assumptions: `[ASSUMPTION: wear-out margin factor 2 on P/E cycles]`; `[ASSUMPTION: S1/S8 reports to store 1 neglected in retention]`; `[ASSUMPTION: config table rewritten once a day for the endurance illustration]`.

Independent checks (summary):
- SEC-DED: exhaustive enumeration of 7 839 single and 148 941 double errors over 201 words, zero failures; hand syndrome 53 = 20^21^22^34 matches the script's check bits 101011.
- CRC-16/CCITT-FALSE: standard check value 0x29B1 reproduced; second implementation `binascii.crc_hqx` agrees on every CRC quoted.
- Packet lengths: recomputed from formats and by the simulator's own `TMBuilder` (identical for all 11 SIDs).
- Retention: closed form N/r vs discrete-event ring simulation (4.8387 vs 4.8386 h).
- Endurance: slot model vs byte model with ideal wear levelling over 16 MiB (12 097 vs 1 238 cycles) brackets the design.
- Map: overlap test on both maps; alignment of every region start to min(size, 64 KiB).
"""),
 "06": (["ch06_can_load", "ch06_problems"], """Inputs: `telemetry/hk_structures.yaml`, `simulation.yaml`; E6 (1 Mbit/s CAN, 2 Mbit/s RS-422); GR712RC 80 MHz (E1).

Assumptions: `[ASSUMPTION: each HK parameter byte crosses the bus once per structure cycle in 8-byte frames, plus a 1 Hz SYNC]`; `[ASSUMPTION: 5 ns/m cable, 150 ns one-way node delay]`; `[ASSUMPTION: 10 tq per bit, Prop_Seg 5 tq, SP 80 %]`; `[ASSUMPTION: 30 % bus-load ceiling]`; I2C VDD 3.3 V, VOL 0.4 V at 3 mA (UM10204 limits).

Independent checks (summary):
- Worst-case stuffing bound vs constructed frames with real CRC-15 and stuffing (20 000 frames, max 129 bits <= 135-bit bound); Fig 6.1 frame 60 bits <= 65 bound.
- Bus load: frame model vs direct byte sum; efficiency 0.46 below the 64/135 = 0.474 limit.
- Bus length: dimensional check (ns / (ns/m)); limiting case t_node -> 0 gives 50 m at 1 Mbit/s (250 ns / 5 ns per m).
- RMAP: header sizes per ECSS-E-ST-50-52C; efficiency bounded by 256/(12+256+1) on the reply path.
- I2C: Rp_max < Rp_min at 400 pF fast mode flags the infeasible case (consistent with UM10204 Fm+ purpose).
"""),
 "07": (["ch07_radiation", "ch07_problems"], """Inputs: D3 `ch06_dose_depth.out.json` (AP-8 MIN, AE-8 MAX, ESP 95 %, 3 yr), D3 `ch06_sector.out.json`, D3 `ch07_see_rate.out.json` (LET spectra at OBC, generic SDRAM rates), D3 `data/ch06_spectra.json` (along-track series); [Sturesson-2011] sigma_sat 1.6e-8 cm2/bit over 432 128 bits, SEL-free to 118 MeV cm2/mg, 300 krad TID; simulator 1.5e-4 /s.

Assumptions: `[ASSUMPTION: GR712RC SRAM Weibull L0 = 1 (0.5, 3), W = 15, s = 1.5]` (E5); RDM 2 (ECSS-E-ST-10-12C policy, series value); check bits counted as sensitive (39/32).

Independent checks (summary):
- LET-to-charge 0.010365 pC/um vs D3's 96.48 MeV cm2/mg per pC/um (same physics, separate code).
- D3 generic-SDRAM GCR rate reproduced to 4 figures by this script's spectrum reconstruction and thin-RPP integral.
- Step cross-section closed form upper-bounds every Weibull rate (ratio 0.061 at L0 = 1).
- Device cross section from bit value 6.9e-3 cm2 vs published 6.6e-3 cm2/device.
- 2.5 mm dose 6.82 krad inside D1 rule 3-9 krad over 3 yr; electron share falls with depth (1 mm/4 mm ratio 7.8).
- SAA share and time fraction from the 1-day series (99.9 %, 6.5 %) vs D3 7-day values (99.8 %, 6.8 %).
"""),
 "08": (["ch08_mitigation", "ch08_problems"], """Inputs: W = 2^26 39-bit words (E2); rates from `ch07_radiation.out.json` and simulator 1.5e-4 /s; scrub 20 min (E2) and 24 h (D3 X-3); 3-yr design life, 2-yr active phase; `tcs.yaml` OBC 3 W; `eps.yaml` obc line unswitchable; battery 24.0-33.6 V (O1 NUMBER_LOG); `fdir.yaml` reboot_count > 4; `mcs/limits.yaml` seu_count 10/50.

Assumptions: `[ASSUMPTION: module 2000 FIT, voter 100 FIT]`; `[ASSUMPTION: MBU fraction 0.1 %/1 %]`; `[ASSUMPTION: flip-flop upset rate = GR712RC SRAM estimate 4.15e-7 /bit/day]`; `[ASSUMPTION: power tree 1.8 V 1.0 W, 3.3 V 1.6 W, efficiency 0.87; SDRAM branch 100 mA +/-30 %; SEL >= +200 mA; 47 uF; 1 ms soft start; 100 ohm bleed; 0.5 V holding; 10 us filter + 5 us switch]`; `[ASSUMPTION: isolated reboot rates 1/2/4 per year]`; SDRAM peak 320 MB/s (baseline assumption).

Independent checks (summary):
- Exact Poisson vs lambda^2 T/(2W): agree to 4 figures in every scrubbed case; ratio 24 h/20 min = 72 = period ratio (T^2 law).
- Monte Carlo (400 x 2e5 words, x = 1e-2): P(>=2) 5.10e-5 vs analytic 4.97e-5 (~4 000 events, 1.6 % statistical).
- Published benchmark [Sturesson-2011] MBE 4e-13 /device/day: pair term gives 2.1e-13, same expression without 1/2 gives 4.2e-13.
- 20-min simulator MTBUE 1.575e5 yr equals baseline H3d (1.58e5 yr); 2-yr no-scrub 0.668 equals H3e (0.7).
- TMR: beta -> 1 returns simplex; crossover ln2/lambda; R_TMR = 0.5 at crossover.
- SEL: I = C dV/dt dimensional; limiting case of zero spread; windows -91 mA (rail) vs +140 mA (branch).
- Poisson P(N>=5) computed by series; limiting case mean -> 0 gives 0.
"""),
}
for ch, (scripts, head) in CH.items():
    out = [f"# S6 Chapter {int(ch)} — number log", "",
           f"Scripts (run 2026-12-01, Python 3, numpy/scipy/pyyaml): " + ", ".join(f"`analysis/{s}.py`" for s in scripts) +
           f". Machine-readable output: the matching `.out.json` files. This file is regenerated by `analysis/ch05_08_numbers_md.py`.", "", head, "",
           "## All values", "", "| Script | Quantity | Value | Unit | Check / note |", "|---|---|---|---|---|"]
    for s in scripts:
        d = json.loads((HERE / f"{s}.out.json").read_text())
        for k, v in d.items():
            val = v["value"]
            if isinstance(val, float):
                val = f"{val:.6g}"
            out.append(f"| {s} | {k} | {val} | {v['unit']} | {v['check']} |".replace("\n", " "))
    (HERE / f"NUMBERS_ch{ch}.md").write_text("\n".join(out) + "\n")
    print("wrote", f"NUMBERS_ch{ch}.md")
