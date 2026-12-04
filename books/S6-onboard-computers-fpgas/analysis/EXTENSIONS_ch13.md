# S6 Chapters 13–14 — EOSAT-1 extensions proposed (status: proposed 2026-12-01, awaiting the author's ruling)

| ID (provisional) | Value | Reasoning | Consistency check |
|---|---|---|---|
| E10-a Core supply | The GR712RC 1.8 V core is fed by a switching regulator from 3.3 V, not an LDO | With an LDO the board draws 3.46 W, 0.46 W over the 3 W allocation; with a buck 2.49 W (WE13.2, `ch13_derating.py`) | `tcs.yaml` OBC 3 W and `eps.yaml obc_power_w` 6.0 W unchanged |
| E10-b OBC unit temperature rating | −40 °C to +85 °C board, set by industrial-grade commercial parts; GR712RC −55…+125 °C case | Answers V1's request (V1 H3.2) to confirm the +85 °C hot rating; R-OBC-06 (−20…+70 °C) inside it | PF range −22.6…+43.0 °C leaves 17.4 K / 42.0 K |
| E10-c Processor mounting | CQFP-240 with thermally conductive pad and via field to internal planes, θcb ≈ 8 K/W `[ASSUMPTION]` | Tj 88.0 °C at +70 °C board, 22.0 K margin; leads only would leave 4.0 K | `ch13_junction_temp.py` |
| E10-d Stack-up | 8 copper layers as Figure 13.3 `[ASSUMPTION: representative]` | controlled impedance for the 80 MHz SDRAM bus, solid reference planes, heavy ground plane to card edge | E10 (8-layer) unchanged |
| E2 (confirmation) | SDRAM EDAC is the GR712RC's 16-bit Reed–Solomon code (32 + 16 bits; three ×16 devices for 256 MiB in the parts list) | [GR712RC-DS] | as EXTENSIONS_ch04 refinement |
| A-12 Lab watchdog window | kick valid ≥ 0.5 s after the previous one (assumption for Ch 12, not a flight value) | catches a runaway loop kicking every pass; S7 owns the kick schedule | 30 s timeout from `obdh.yaml` |

Parts list for the parts count (Ch 13 WE13.3) is an assumption recorded in `ch13_parts_count.py`, not an extension.
