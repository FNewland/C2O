# EOSAT-1 extensions proposed in Chapter 8

Status: proposed 2026-12-01.

## X-08a Product tree and CI numbering
1000 system; 1100 structure and mechanisms, 1200 EPS, 1300 OBDH, 1400 AOCS, 1500 TT&C, 1600 TCS, 1700 propulsion,
1800 payload; 31 level-3 items (list in `analysis/ch08_disposal_trade.py`). CI identifier = node number + model
(e.g. `1230-PFM`). Chapter 11's WBS should reuse the numbers.

## X-08b Ground sample distance design-to value (under SR-PL-001)
GSD at nadir ≤ 35 m as a TPM design-to value [EXTENSION], inside SR-PL-001's 40 m (Chapter 2). Reviewer note 2026-12-01: originally proposed as a separate requirement SR-IMG-002, merged into SR-PL-001 for consistency with Chapters 2 and 13. Needed because a TPM needs a threshold; the configuration leaves the FOV/GSD as an
owner decision after the 513 km ruling (payload.yaml). Current value 33.4 m (headroom 1.6 m). Owner P1.

## X-08c TPM alarm policy
Watch levels: power threshold + 5 points; ΔV 5 % of the 64.1 m/s requirement (3.2 m/s); link threshold + 3 dB;
GSD threshold − 2 m. [ASSUMPTION]

## X-08d Drag-sail candidate for the disposal trade
Deployed area 4.0 m² (CanX-7 class), effective fraction 0.38 (SpaceCDF disposal.py calibration), module mass
0.80 kg, 0.5U volume. [ASSUMPTION] Replace with a real module datasheet if the accommodation study (D2-DR-07)
finds the volume.
