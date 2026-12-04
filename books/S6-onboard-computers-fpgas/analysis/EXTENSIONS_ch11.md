# S6 Chapter 11 — proposed EOSAT-1 extensions (for the editor)

Status: proposed 2026-12-01, awaiting the author's ruling. Supports finding S6-DR-93.

| ID (provisional) | Value | Reasoning | Consistency check |
|---|---|---|---|
| E11-1 Payload FPGA health parameters | Three payload HK parameters: `payload.fpga_corr_err` (uint16, corrected EDAC/TMR-disagreement count, saturating), `payload.fpga_uncorr_err` (uint16, uncorrectable count, saturating), `payload.fpga_reset_cause` (uint8: 0 power-on, 1 watchdog, 2 commanded, 3 configuration CRC/integrity); plus an S5 event when `fpga_uncorr_err` increments. Parameter IDs to be allocated by the editor from the payload block after 0x0609 | Operators need to see the upset rate and tell radiation events from design faults (Ch 11 §11.5.2); readback counts are the in-orbit measurement that closes the radiation analysis | No existing ID used; payload `param_ids` end at 0x0609 `checksum_errors` |
| E11-2 Analysis values for an SRAM alternative (not flight) | N_c = 1e8 configuration bits; f_e = 0.10 (0.05–0.30); configuration port 32 bit at 100 MHz | Used only in Worked example 11.1 to evaluate the rejected trade option; kept as assumptions A10.1, A11.1, A11.2 rather than EOSAT-1 values | Not flight values; listed so the editor does not treat them as baseline |
