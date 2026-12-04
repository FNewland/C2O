# EOSAT-1 extensions and findings proposed in Chapter 6

No new EOSAT-1 parameter. Two existing items are refined.

- **EXT-S3-05 (battery ECM), refined.** Pack DC resistance range 0.32–0.82 Ω: 8 × 40 mΩ (the 1 kHz datasheet bound,
  ohmic part only) to 8 × 40 mΩ × (Re + Rct)/Re with Re, Rct from the NASA PCoE cell B0005 (0.0447 Ω, 0.0695 Ω). The
  book keeps 0.32 Ω for sag and heat and uses 0.82 Ω as the sensitivity case. Slow RC time constant 86 s (B0005
  relaxation fit) `[ASSUMPTION for the EOSAT-1 cell]`. Replace with a measured 10 s DC resistance of flight cells.
- **Datasheet-anchored OCV curve** for the GomSpace 3500 mAh cell (three-parameter form; a = 1.013 V, b = 0.628 V,
  σ = 0.150), proposed for analysis only, not as a config change.

## Findings for the editor

| ID | Finding | Evidence | Book's handling |
|---|---|---|---|
| F2 (refined) | `internal_r_ohm: 0.05` is 1/6 to 1/16 of the plausible pack DC resistance. | ch06_cell_fit.py | as before; range stated. |
| F3 (extended) | The datasheet's 87 Wh in the 23.6–32.0 V window is not reproduced by an OCV curve that meets the datasheet's 3.6 V nominal and both capacity points (69.4–71.0 Wh); 87 Wh implies 4.0 V per cell only at about 96 % SoC. One of the datasheet's figures is defined differently or optimistic. | ch06_ocv_compare.py | Book keeps 100 Wh (as O1) with 87 Wh as sensitivity; asks for a measured C/20 OCV curve of flight cells before setting the ladder in SoC. |
| F9 (cycle life) | On the NMC fit, cycle life is 1.63 × the 3-year need at nameplate but 0.83 × with the 87 Wh window and 20 % EOL fade together. | ch06_cycle_life.py | Ch. 6/7: governing sizing case; no downsizing possible; in-orbit capacity trending (Ch. 15). |
| — | A borrowed OCV curve (PCoE B0005) fails the GomSpace capacity check (98.7–99.3 % vs 88.6 % above 2.95 V). | ch06_cell_fit.py | Teaching point only. |
