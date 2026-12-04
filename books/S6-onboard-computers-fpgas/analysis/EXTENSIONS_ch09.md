# S6 Chapter 9 — proposed EOSAT-1 extensions (for the editor)

Status: proposed 2026-12-01, awaiting the author's ruling. None changes a configuration value.

| ID (provisional) | Value | Reasoning | Consistency check |
|---|---|---|---|
| E9-1 GPS PPS to OBC | The GPS receiver delivers a PPS signal to a hardware capture input of the OBC timer, with the time message on the AOCS/OBC bus; PPS error 1 µs (assumption A9.2) | The configuration abstracts GPS discipline (`clock_gps_discipline: true`, manual 12 §6) without naming the hardware path; Ch 9 §9.3.2 needs one for the time-error budget | No config value affected; `aocs.gps_fix ≥ 2` precondition unchanged |
| E9-2 Ground time-correlation accuracy | 10 ms per correlation point after light-time correction (assumption A9.1) | Needed for the ground-sync rows of Table 9.3 and Problem 9.7; MCS performs the correlation (manual 12 §9–10) | Light time at 5° elevation is 7.04 ms, so the 10 ms figure presumes light time is corrected |
| E9-3 Payload line time stamp | Image line start latched in the payload FPGA (E8) against a counter aligned to the PPS; software stamping (1 ms, A9.3) is the fallback used in Table 9.3 | Removes the largest term of the GPS-disciplined budget | Interfaces with E8 and with P1 |
