# V1 — EOSAT-1 extension proposals from Chapter 10

Proposed changes to `EOSAT1_EXTENSIONS.md` for the editor to merge; values computed in `analysis/ch10_tvac.py`.

## Revision of V1-X06 (Chapter 10, findings V1-DR-04 to V1-DR-14)

- Test temperatures: calculated range ± 15 °C (GEVS Table 2.6-1 note 5) capped at the S2 X1 AFT. OBC −25/+48 °C;
  battery heater-controlled when operating, −10 °C non-operating, +37 °C hot target (+42.1 °C reached in the two-zone
  set-up, 2.9 K inside its charge limit).
- Chamber: two controlled zones (main shroud and baseplate; −Z face zone or plate). Settings from `ch10_tvac.py`: hot
  +32.4 °C / +5.1 °C; cold operational −45.3 °C / −14.6 °C, battery charging inhibited; cold non-operating soak
  −10 °C.
- Structure-to-baseplate conductance 2 W/K `[ASSUMPTION, facility to confirm]`.
- Dwell starts when units are within 2 °C of plateau (GEVS system criterion) — replaces the "< 1 °C/h" assumption.
- Cycle duration 22.0 h (full-network transient); campaign 144 h for 4 cycles, 320 h for 12. Cycle count per V1-DR-14.

## Revision of V1-X07 (Chapter 10, finding V1-DR-15)

FPA cooler set-point demonstrations (−15 °C and −20 °C) move to the hot thermal-balance case; at the cycling hot
plateau the FPA criterion is agreement of the achievable floor (0x0424) with the model.

## Revision of V1-X15 (Chapter 10)

The OBC reaches −25.0 °C at the cold plateau, exactly at the proposed widened red-low of −25 °C. Propose the AIT
red-low for `tcs.temp_obc` at −28 °C (3 K below the plateau) and keep the battery AIT red-low at −10 °C (plateau
−5.3 °C).

## V1-X08 (Chapter 10)

No separate change: the imager limit during the battery-out bake is V1-DR-05 (Chapter 5), which Chapter 10 cites.

