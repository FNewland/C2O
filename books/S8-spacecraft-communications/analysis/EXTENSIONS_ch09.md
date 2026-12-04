# EOSAT-1 extensions proposed in Chapters 9–12 (for the editor to merge)

| ID | Item | Proposed value | Reasoning | Consistency with configs |
|---|---|---|---|---|
| X9-1 | UHF dipole orientation and standoff | Arms deploy along ±Y across the −X face, centred at geometry.yaml (−0.05, 0, 0.15) m, 15 mm standoff; tape width 5 mm (equivalent radius 1.25 mm, assumption) | geometry.yaml gives position, "boresight" −X and arm length only; a body model needs the arm direction | No config change; geometry.yaml could add `axis: [0, 1, 0]` |
| X9-2 | UHF dipole matching network | Low-pass L-section on the antenna board, 9.2 nH series / 14.3 pF shunt (design start), final values tuned on a winged mock-up | MoM gives 10.3 − j5.1 Ω on the body (VSWR 4.9) | Inside the beacon's 2.0 dB implementation loss |
| X10-1 (amends E1) | S-band patch shape | 36.0 mm square (closed form; 36.35 mm after line-model retune), dual probe 13.3–13.4 mm from adjacent edges, 90° hybrid | E1's 45.2 × 35.8 mm rectangle has its orthogonal mode at 1767 MHz and cannot be dual-fed for CP (S8-DR-42) | Fits the ±Z faces; final trim by measurement (S8-DR-63) |
| X12-1 (amends E4) | Diplexer in the implementation loss | Full-band diplexer, RX arm N = 8, TX arm N = 6 (0.1 dB Chebyshev); TX-arm loss 0.48 dB (cavity) to 1.93 dB (ceramic) to be added to E4 | E4 omits the diplexer (S8-DR-61) | Would raise `implementation_loss_db` once measured |
| X12-2 (amends E5) | Receiver front-end loss | 1.68 dB ahead of the LNA (switch, cable, connectors, cavity diplexer RX arm); sensitivity −123.7 dBm at the antenna port | E5's 0.5 dB covers less than the chain (S8-DR-62) | Uplink margin absorbs it |

Assumptions (not extensions) used: wing root at the ±Y face centres (x = 0, z = 0) — S1/S3 to confirm; RO4003C tanδ 0.0027, TCεr +40 ppm/K, CTE 11 ppm/K; coax 1.0 dB/m, SMA 0.1 dB, switch/SMA/transceiver VSWR 1.2/1.05/1.3; resonator Qu 500/2000; X-band successor station G/T 30 dB/K.
