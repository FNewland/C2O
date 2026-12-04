# S6 Chapter 10 — proposed EOSAT-1 extensions (for the editor)

Status: proposed 2026-12-01, awaiting the author's ruling.

| ID (provisional) | Value | Reasoning | Consistency check |
|---|---|---|---|
| E8 refinement: payload FPGA interface rate | The E8 payload-interface FPGA receives the focal-plane stream at the configured 244 Hz line rate: 7.995 Mpixel/s, 95.94 Mbit/s (12-bit pixels), 11.99 MB/s sustained into the 20 GB payload memory | Worked example 10.1; sized at the configured 244 Hz, which `payload.yaml` notes was set at 450 km (velocity-matched 211 Hz at 513 km), so the sizing is conservative | Matches `payload.yaml data_rate_mbps: 96`; FPGA power 1.5 W (E8) is 27 % of `payload_power_w 5.5` |
| E8 refinement: selection rationale | Flash FPGA of the RTG4 class preferred over an SRAM FPGA with scrubbing, weighted score 3.90 vs 3.35 (Table 10.2) | Records the trade so that E8 rests on an analysis, not only on a choice | Finding S6-DR-92 asks for E8 to enter the baseline |
