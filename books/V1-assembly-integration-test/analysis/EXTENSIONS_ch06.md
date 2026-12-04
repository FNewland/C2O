# V1 — EOSAT-1 extensions proposed in Chapter 6 (for the editor to merge into EOSAT1_EXTENSIONS.md)

## V1-X18 Battery storage state of charge

**Proposed.** The BPX battery is stored and transported at **50 % state of charge** (open-circuit voltage 28.8 V on
the linear EOSAT-1 curve, 50 Wh), checked monthly, and charged to the flight state of charge only at the launch site.

**Reasoning.** Lithium-ion cells age fastest when held fully charged; 50 % leaves margin against self-discharge; it must be
checked against the air-transport state-of-charge limit in force (V2, L1). ECSS-E-HB-20-02 covers battery handling in
AIT; the specific window must come from the battery supplier. **S3 owns the value**; V1 uses it until S3 publishes.

**Consistency.** `simulation.yaml eps.initial.soc_pct = 90` is the separation state of charge and is unchanged.

## Handling and transport assumptions (not extensions)

Handling fixture 4.0 kg, sling angle 60°, fixture rating 25 kg, GSE design factor 3 on yield and proof at 2 × rated
load, container isolators 15 Hz / ζ 0.10, design floor shock 15 g / 6 ms: all labelled assumptions in NUMBERS_ch06.
