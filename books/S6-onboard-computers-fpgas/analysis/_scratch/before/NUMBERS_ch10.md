# S6 Chapter 10 — Number log (FPGA technology for space)

Script, run 2026-12-01: `analysis/ch10_fpga_trade.py` → `ch10_fpga_trade_output.txt`, `results_ch10.json`.
HDL: `analysis/hdl_ch10/parity32.v`, `analysis/hdl_ch11/tmr_counter.v`. Synthesis: Yosys 0.71 (YoWASP build `yowasp-yosys`), `synth_ice40 -noabc` (the YoWASP build has no ABC binary; recorded as a tool setting).

Rerun: `python3 books/S6-onboard-computers-fpgas/analysis/ch10_fpga_trade.py` (uses cached `.stat` files if Yosys is absent).

## Inputs and assumptions

| ID | Input | Value | Source | Label |
|---|---|---|---|---|
| — | Pixels, bands, bits, line rate, lines per strip | 8 192, 4, 12, 244 Hz, 2 048 | `payload.yaml` | C |
| — | Configured image size, payload store | 4 MB, 20 000 MB | `payload.yaml` | C |
| — | Payload imaging power | 5.5 W | `eps.yaml payload_power_w` | C |
| — | OBC capacity | 100 DMIPS (1.25 DMIPS/MHz × 80 MHz) | E1 | X |
| — | CPU baseline | 35 % | `obdh.yaml` | C |
| — | CAN, RS-422 rates | 1 Mbit/s, 2 Mbit/s | E6 | X |
| — | FPGA power | 1.5 W | E8 | X/A |
| A10.1 | SRAM FPGA configuration memory | 1.0e8 bit | [ASSUMPTION: mid-range device; replace with selected bitstream size] | A |
| — | Per-bit upset rates | 1.25e-10, 1.25e-9 (D1 rule), 4.95e-9 /bit/day (simulator) | S6 NUMBERS H3b | C/X |
| — | Design life | 3 years | EOSAT1_SERIES_BASELINE | C |
| A10.2 | Trade weights and scores | Table 10.2 | [ASSUMPTION: author's engineering judgement, weights set before scoring] | A |

## Results

| Quantity | Value | Unit | Script key | Independent check | Result |
|---|---|---|---|---|---|
| Pixel rate | 7.995 | Mpixel/s | pixel_rate_Mpix_s | 8 192 × 4 × 244 | pass |
| Bit rate | 95.94 | Mbit/s | bit_rate_Mbit_s | `payload.yaml data_rate_mbps 96` | pass |
| Byte rate | 11.99 | MB/s | byte_rate_MB_s | /8 | pass |
| Readout of 4 MB frame | 0.3335 | s | readout_4MB_s | payload.yaml comment "~0.33 s" | pass |
| Physical frame / readout | 100.66 MB / 8.393 s | – | physical_frame_MB / readout_physical_s | 2 048 / 244 Hz = 8.393 s; payload.yaml "100.7 MB" | pass |
| Raw images in store | 5 000 | – | store_images_raw | payload.yaml comment "~5000" | pass |
| OBC free capacity | 65 | DMIPS | obc_dmips_free | 100 × 0.65 | pass |
| Instructions per pixel: free / whole core / 3× processor | 8.130 / 12.51 / 24.39 | – | instr_per_pixel_* | DMIPS / pixel rate | pass |
| Stream vs CAN / RS-422 | 95.9× / 48.0× | – | can_ratio / rs422_ratio | bit rate / link rate | pass |
| FPGA share of imaging power | 27.3 | % | fpga_share_of_payload | 1.5/5.5 | pass |
| Configuration upsets per day: D1 low / high / simulator | 0.0125 / 0.125 / 0.495 | 1/day | cfg_upsets_per_day_* | N_c × λ | pass |
| Configuration upsets over 3 yr | 13.7 / 137.0 / 542.4 | – | cfg_upsets_3yr_* | × 1 095.75 d | pass |
| Trade totals A / B | 3.90 / 3.35 | – | trade.totals | Hand sum of weight × score | pass |
| One-at-a-time ±20 % weight flips | none | – | trade.oat_flips | 12 cases enumerated | pass |
| Break-even weight on upset handling | 0.143 | – | trade.breakeven_upset_weight | Analytic solution 1/7 = 0.1429 (note below) | pass |
| Monte Carlo A wins (Dirichlet, concentration 50) | 98.7 | % | trade.mc_A_wins_fraction | 20 000 draws | pass |
| Monte Carlo A wins (uniform weights) | 46.6 | % | trade.mc_uniform_A_wins_fraction | 20 000 draws | pass |
| 32-bit parity, Yosys -noabc | 21 | LUT4 | yosys_parity32 | Lower bound ⌈31/3⌉ = 11 | pass (tool above bound) |
| 16-bit counter, Yosys -noabc | 16 LUT4, 16 DFF, 14 carry | – | yosys_counter16 | One LUT and one FF per bit; carry chain 14 | pass |
| Problem 10.1: 64-bit parity bound | 21 LUT4 / 13 LUT6 | – | p1_lut4_64 / p1_lut6_64 | ⌈63/3⌉, ⌈63/5⌉ | pass |
| Problem 10.6: instructions per pixel at 400 DMIPS | 50.0 | – | p6_instr_per_pixel_400dmips | 400e6/7.995e6 | pass |

Break-even check: with upset weight $x$ and the other weights scaled by $(1-x)/0.7$, $A-B = 3x + (1-x)/0.7 \times (-0.35) = 3x - (1-x)(0.35/0.7) = 3x - 0.5(1-x)$, zero at $x = 1/7 = 0.1429$.
