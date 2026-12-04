# S8 — Extension changes from Chapters 13–15 (for the editor)

## E11 — EMC baseline: numerical value corrected (proposed)

- **Current text (EOSAT1_EXTENSIONS.md):** "in-band interference ≤ −10 dB relative to receiver noise floor, i.e. ≤ −135 dBm in the 4 kHz TC bandwidth".
- **Problem:** E5's noise floor in 4 kHz is −134.5 dBm (`analysis/ch13_desense.py`, also `ch06_receiver_spec.py`), so −135 dBm is the floor itself. Interference at −135 dBm gives I/N = −0.5 dB and 2.7 dB of desense, not the 0.4 dB the words intend.
- **Proposed value:** in-band interference ≤ −144.5 dBm in any 4 kHz within the TC channel (noise floor − 10 dB; 0.41 dB desense).
- **Consistency:** uses E5 unchanged; no configuration change. Design-review finding S8-DR-20.

## No new extensions

Chapters 13–15 add no new EOSAT-1 values. The values they assume (DC/DC 500 kHz, transmit-chain gain and noise figure, coupling losses, CE limit placeholder, test-equipment uncertainties, 9 m dish efficiency) are assumptions labelled in NUMBERS_ch13/14/15.md, not extensions, because they belong to suppliers (S8, S3) or to test equipment rather than to the spacecraft baseline.

## Note for L1 and the editor (E12, L1 E-5)

Chapter 15 agrees with L1's Article 21 analysis (excess 24.8 / 15.2 / 12.2 dB) and records two additions to L1's proposed power caps: (1) the reference EnduroSat radio's 24 dBm minimum output cannot reach any of the caps without an external attenuator step of about 16 dB; (2) the caps are computed on the 3.0 dBi budget gain, and with E2's 6.5 dBic boresight towards nadir they would need a further 3.5 dB.
