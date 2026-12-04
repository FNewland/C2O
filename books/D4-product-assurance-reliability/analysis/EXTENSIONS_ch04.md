# EOSAT-1 extensions proposed by Chapter 4 (for merge into EOSAT1_EXTENSIONS.md)

## X2 note (proposed) — reference temperature of the planning rates

- **Value.** The C2O planning rates are taken to apply at an avionics temperature of 25 °C.
- **Reasoning.** `design/configs/reliability_rates.yaml` states no reference temperature. A temperature-adjusted prediction (Chapter 4 §4.3.3) needs one; 25 °C is the conventional reference of handbook temperature factors and lies above the avionics-stack nominal range (+10 to +20 °C, `tcs.yaml` obc node), so the unadjusted planning rates are mildly conservative at nominal temperature.
- **Source.** Assumption of this volume; to be agreed with S2 (avionics temperature predictions) and replaced by supplier data where available.
- **Consistency.** `mcs/limits.yaml` 0x0406 yellow-high 60 °C, red-high 70 °C used only as sensitivity points.
