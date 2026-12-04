# EXTENSIONS proposed in Chapter 10 (for the editor to merge into EOSAT1_EXTENSIONS.md)

Pass 1, 2026-12-01. These refine X-09 (on-board calibration set); they add no hardware.

| ID (provisional) | Item | Proposed value | Status | Basis |
|---|---|---|---|---|
| X-09a | In-flight calibration calendar | Dark lines (one 15 s dark phase) at the start of every imaging session or daily; lamp flat field weekly and after any payload thermal/power event; lunar scan monthly at a fixed phase angle; vicarious match-ups at every opportunity; lamp linearity steps quarterly | EXTENSION | Ch. 10 §10.5; IOCCG-13 §4.10.2 (gain trending mandatory) |
| X-09b | Lunar scan profile (interface requirement to S4) | Constant body rate about the cross-track axis, 0.1–0.91 deg/s (0.910 deg/s gives square sampling at 244 Hz), held over a 1–6 s crossing, with a rate-stability figure derived from a 1 % per-view repeatability goal | EXTENSION / interface to S4 (P1-DR-37) | Ch. 10 WE 10.2, §10.5.1 |
| X-09c | Commissioning linearity set | 0.35 / 0.7 / 1.4 ms over a bright site (all bands 6.5–86.4 % of full well at 0.40 reflectance, 30 deg SZA), replacing 1.0 / 2.0 / 4.0 ms in COM-011 Step 8 | EXTENSION, proposed change to O1/sim procedure (P1-DR-34) | Ch. 10 WE 10.4 |
| X-09d | Dark acceptance criterion | Temporal std within 20 % of the pre-flight photon-transfer read noise; mean within a stated tolerance of the pre-flight offset; the existing 100 DN / 10 DN limits kept as gross-failure screens | EXTENSION, proposed change to COM-011 Step 4 (P1-DR-35) | Ch. 10 WE 10.1 |

Consistency: uses only commands and modes in the configuration, except X-09b, which needs an AOCS scan
capability that `aocs.yaml` does not list (S4 owns).
