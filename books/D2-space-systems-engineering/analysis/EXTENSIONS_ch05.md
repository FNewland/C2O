# EOSAT-1 extensions proposed in Chapter 5 (for the editor to merge into EOSAT1_EXTENSIONS.md)

Status: proposed 2026-12-01.

## X-05a Interface register and identifier scheme
- Identifier `IF-<from>-<to>-nn` (direction encoded); internal register of 30 interfaces over 22 of 28 subsystem
  pairs (D 11, E 7, M 6, T 5, R 1) and 7 external interfaces (dispenser 3, ground 4), each derived from a
  configuration key (list `REG`/`EXT` in `analysis/ch05_interfaces.py`). **Consistency:** no config value changes.
- Reconcile with the `IR-xxx` interface requirement identifiers of X-04 (Chapter 2): an `IF-` item is the
  interface; `IR-` items are requirements on it.

## X-05b Point-of-load converter efficiency for the imager rail
- η = 0.85 [ASSUMPTION], used only to bound the bus-side input current (193–270 mA). S3 owns the converter;
  replace with its datasheet value.

## X-05c ICD TBD items
- TBD-01 imager rail tolerance (closure CDR, EPS lead); TBD-02 imager inrush (closure CDR, payload lead).
