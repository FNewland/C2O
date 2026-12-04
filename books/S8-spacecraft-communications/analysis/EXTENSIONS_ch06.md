# S8 Chapter 6 — proposed EOSAT-1 extensions

Proposed for the editor to merge into EOSAT1_EXTENSIONS.md (provisional IDs; no configured value changes).

| ID (prov.) | Item | Proposed value | Reasoning | Consistency |
|---|---|---|---|---|
| E5a | E5 reference plane | T_sys 649 K is referred to the receiver input (after the 0.5 dB front-end loss); at the antenna port it is 728.5 K. G/T −25.6 dB/K at either plane. | Avoids quoting 649 K against the antenna-port gain (0.5 dB error). | Same G/T both planes; manual 800 K kept in budgets as conservative (−26.0 dB/K). |
| E5b | Acquisition window basis | ±60 kHz at end of life: Doppler ±47.4 kHz + TCXO ±2 ppm at 2025 MHz (±4.05 kHz, not the ±4.4 kHz at 2200 MHz) + ageing ≤ 1 ppm/yr over 3 years; ground Doppler pre-compensation used in routine passes. | Ch 6 WE 6.2: guard 8.56 kHz BOL, 2.49 kHz EOL. | No config change. |
| E5c | Carrier loop | Costas loop, B_L ≈ 300 Hz at 4 kbit/s; FFT acquisition (10 ms, 100 Hz bins). | Tracks 705.6 Hz/s with 0.8° error; 0.15 dB phase-noise loss with rfsim 10 Hz linewidth. | Uses `rfsim.yaml` `phase_noise_linewidth_hz`. |
| E5d | Transmit rejection at receiver port | ≥ 63 dB at 2200 MHz (blocking; LNA input P1dB −20 dBm assumed); receive-band TX noise per Ch 12/13. | Ch 6 §6.2.4. | Flag Ch 12, 13. |
