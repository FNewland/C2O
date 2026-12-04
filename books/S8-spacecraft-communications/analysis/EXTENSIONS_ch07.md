# S8 Chapter 7 — proposed EOSAT-1 extensions

Provisional; no configured value changes.

| ID (prov.) | Item | Proposed value | Reasoning | Consistency |
|---|---|---|---|---|
| E9a | PA thermal path | Final-stage dissipation 6.0 W at 2 W RF (E9 breakdown 2.0/1.0/8.0 W); θjc 6 K/W, θcase-node 2 K/W; derated Tj limit 150 °C pending ECSS-Q-ST-30-11 line for the chosen part. | Ch 7 WE 7.4: Tj 103 °C at the 55 °C yellow limit. | Uses tcs.yaml node and mcs/limits.yaml 0x050F. **Flag S2.** |
| E9b | Harmonic requirement | ≤ −60 dBc (2nd, 3rd); 6th-order 0.1 dB Chebyshev transmit filter (or diplexer TX filter) with fc 2500 MHz. | Ch 7 §7.5; to be reconciled with the ITU-R SM.329 space-service limit in Ch 13. | **Flag Ch 12, 13.** |
| E9c | Linearity design target | HIGH-rung QPSK at ≥ 3 dB output back-off for ACPR ≤ −30 dBc (illustrative Rapp p = 2 model). | Ch 7 §7.3.3. | Supplier AM/AM-AM/PM data to replace the model. |
| E9d | DC by PA level (if S8-DR-71 option a adopted) | 0.25 / 1.0 / 2.0 W RF → 4.0 / 7.0 / 11.0 W DC (first approximation). | Ch 7 §7.6.4. | Changes eps_basic keying (simulator owner, S3). **Flag S3.** |
