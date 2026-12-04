# S6 Chapter 9 — additional source (for the editor to merge into SOURCES.md)

Format as SOURCES.md: Key — citation — URL — access — checked — supports.

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| BIPM-LEAPTAB | Bureau International des Poids et Mesures (BIPM), Time Department, *Leap seconds in UTC until 31 December 2018* (table of leap seconds introduced in UTC and TAI−UTC), file `leaptab.txt`. | https://webtai.bipm.org/ftp/pub/tai/other-products/leaptab/leaptab.txt | Open | 2026-12-01 (WebSearch + WebFetch) | Ch 9 §9.2.2: leap seconds at 2006-01-01, 2009-01-01, 2012-07-01, 2015-07-01, 2017-01-01; TAI−UTC = 37 s after 2017-01-01 (32 s from 1999); five leap seconds between the EOSAT-1 epoch and T-0. |

Chapters 10 and 11 use only references already in SOURCES.md. Two checks made in this pass, recorded for the editor:

- [ECSS-E-ST-20-40C]: the ecss.nl page (fetched 2026-12-01) confirms the scope used in Ch 10 §10.5 (engineering requirements for ASIC, FPGA and IP core development; applies per monolithic die; excludes selection, procurement and use of devices). The page does not give the standard's phase or review names, so Ch 10 presents the review mapping in Figure 10.3 as a small-mission tailoring, not as the standard's text.
- [AMD-PG036]: the docs.amd.com landing page (fetched 2026-12-01) confirms only the title, version 4.1, date 2023-11-01 and that the controller detects and corrects soft errors in configuration memory. Ch 11 §11.2.1 also describes its use of the internal configuration access port and the frame error-correcting code; those details are in the product guide body, which the fetch tool could not read. The editor may wish to confirm them against the PDF.
