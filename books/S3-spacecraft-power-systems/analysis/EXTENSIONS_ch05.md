# EOSAT-1 extensions and findings proposed in Chapter 5

## Extensions

### EXT-S3-09 Open-circuit voltage and short-circuit current temperature coefficients
- **Proposed value:** dVoc/dT = −6.0 mV/K per cell; dJsc/dT = +0.010 mA/cm²/K `[ASSUMPTION: typical TJ GaAs values,
  to verify against a public 3G30-Advanced datasheet]`.
- **Reasoning:** needed for the cold-string open-circuit voltage (converter input rating, Ch. 5 and 9) and for
  translating the single-diode model in temperature (Ch. 5, 8). EXT-S3-02 gives only the Vmp and Jmp coefficients.
- **Consistency check:** with the fixed-ideality translation of `ch05_cell_model.py`, the model's Vmp at 65 °C is
  2.175 V against EXT-S3-02's linear 2.182 V (0.3 %); the model's power ratio 65/28 °C is 0.9155 against the
  config's 0.926 (the same −0.00228 /K that ch03_cell.py reports).
- **Note for the editor:** ch03_cell.py adopts this definition; `ch09_cell_model.py` (another chapter's script) is
  reported by Chapter 3 to use −6.2 mV/K under the same ID. Reconcile to one value.

### EXT-S3-10 Body-face string layout and MPPT channel types
- **Proposed value:** ±X faces: one 18-cell string each (19 positions) on a buck MPPT channel; ±Y faces: one 9-cell
  string each and +Z: one 5-cell string, on boost MPPT channels; wings: two 18-cell strings each, one buck channel
  per string (EXT-S3-03). −Z carries no cells.
- **Reasoning:** a buck channel needs the hot end-of-life string Vmp above 36.12 V (Ch. 5 §5.5.1); 9 and 5 cells give
  18.51 V and 10.28 V, below the 24.0 V bus minimum, so they need boost channels.
- **Consistency check:** cell counts from the configured cell areas (eps.yaml) divided by 30.18 cm²; no generation
  figure changes because generation uses configured areas and K.

## Findings for the editor

| ID | Finding | Evidence | Book's handling |
|---|---|---|---|
| F8 | eps_basic's non-tracking (stuck/disabled SADA) branch rotates the wing normal about body Z, (−sin θ, cos θ, 0), with cells on both faces, although `sada_axis: y` and the tracking branch use (cos θ, 0, sin θ). The stuck case therefore gives 20.7–22.8 W (50–55 % loss) regardless of the physical seize angle; the physical range for one-sided wing cells is 11.95–27.79 W (39–74 % loss). The manual's "~36 %" (01_eps.md §2.1) matches neither. | ch05_string_loss_sada.py: quadrature of the coded law agrees with simulator runs to 1 % (20.74 vs 20.97 W; 22.81 vs 22.84 W) | Ch. 5 WE5.3 design-review finding; recommend using `_wing_normal()` in the stuck branch, one-sided cells, and updating the manual figure. |
| F8b | A stuck SADA leaves generation below the 22.9 W nominal load for 51 % of seize angles. | as above | Ch. 5: attitude response (rotate about Y to put the frozen wing normal on the Sun, 41.2 W) for O1's contingency cards; park function for a successor. |
| — | The configured wings (0.240 m²) are 2.1 × the area the imaging budget needs at the worst β (0.114 m²); they carry 44.65 W orbit-average at EOL. | ch05_inverse_sizing.py | Reported as margin; no change proposed. |
| — | The 18-cell string has 0.91 V of buck headroom at hot EOL; it vanishes at a wing temperature of about 76 °C. | ch05_string_design.py | Requirement passed to S2: wing hot case below 76 °C. |
