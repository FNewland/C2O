# CHANGES — Chapters 9–12 drafting pass (2026-12-01)

Applies to `chapters/09_wire_deployable_antennas.md` (≈8 100 words), `10_patches_helices_horns_arrays.md` (≈6 100), `11_accommodation.md` (≈6 100), `12_feeds.md` (≈5 700). Extensions for all four are in `EXTENSIONS_ch09.md`. No new references were added (no SOURCES_chNN file); all citations are keys already in SOURCES.md. Nothing outside the volume folder was edited; no git commit.

## Scripts and checks
- `ch09_mom.py`: thin-wire moment-method solver written for this volume (numpy only). Validated by power balance (0.9998), short-dipole limit (1.77 dBi), induced-EMF resonant length (0.6 mm), two-element Yagi benchmark (6.4 dBi), grid refinement on the body model.
- `ch09_dipole.py`, `ch09_body_dipole.py`, `ch09_beacon_coverage.py`, `ch09_body_match.py`, `ch09_deploy_energy.py`, `ch09_problems.py`.
- `ch10_patch_design.py` (closed form + transmission-line model, Q-route efficiency check), `ch10_helix.py`, `ch10_array.py`, `ch10_apertures.py`, `ch10_problems.py`.
- `ch11_two_patch.py` (vector CP superposition, energy-conservation check), `ch11_pass_switching.py` (rebuilds N2: 25.97 dB), `ch11_coverage_stats.py`, `ch11_problems.py`.
- `ch12_feed_cascade.py` (T and ABCD cascades agree to 1e-16; Monte Carlo of mismatch phases), `ch12_matching.py`, `ch12_diplexer_isolation.py`, `ch12_multipactor.py` (closed form checked by trajectory integration), `ch12_problems.py`.
- Figures: 14 scripts `figures/scripts/fig_s8_09_*`–`fig_s8_12_*`, PNG at 200 dpi in `figures/out/` (DejaVu Sans; the installed Montserrat is a variable font that matplotlib renders at weight 100).

## Plan deviations
- Ch 9 body pattern computed with the in-volume MoM (NEC not installed). Ch 10 openEMS check not run (not installed); replaced by the transmission-line model as second method. scikit-rf not installed; cascades written directly (Ch 12).
- Ch 10 Fig 10.4 plots aperture gain against area with published gains as reference lines instead of NASA_SOA9 Table 9-2 data (table values not fetched).
- Ch 12 worked example 12.3 uses Chapter 13's criteria (−60 dBm blocking, −118 dBm/Hz TX noise, −144.5 dBm) so the two chapters agree.

## Design-review findings (provisional numbers; last agent renumbers)
- S8-DR-31 UHF dipole on the body presents ~10 Ω (VSWR 4.9, 2.5 dB); needs a match tuned on the spacecraft.
- S8-DR-32 Beacon pattern depends on the array drive angle (nadir gain +4.6 to −14.7 dBi); worst pass margin 14.9 dB (closes). Wing hinge position missing from geometry.yaml (S1/S3).
- S8-DR-33 Which antenna the single burn wire releases (patches vs UHF tape spring) — author Q1.
- S8-DR-41 One thin patch cannot serve 2025 and 2200 MHz (1 % BW vs 8.3 % separation; 16.2 dB uplink mismatch). Stacked patch recommended.
- S8-DR-42 E1 rectangle cannot be dual-fed for CP (orthogonal mode 1767 MHz); 36.0 mm square.
- S8-DR-51 Specify the two-patch feed as a latching switch with nadir default (splitter: 3 dB loss, nulls, HIGH fails in 1 % of attitudes) — author Q2.
- S8-DR-52 Replace "attitude-independent 3.0 dBi" by a verifiable coverage requirement (≥3.0 dBi over ≥45 %, ≥−10 dBi over 100 %).
- S8-DR-53 Dipole-to-zenith-patch coupling at the beacon's 5th harmonic ≈ −23.5 dB (Friis), 6.5 dB worse than Ch 13's 30 dB assumption.
- S8-DR-61 E4 omits the diplexer (0.48–1.93 dB) and its 0.3 dB mismatch is a mean (exceeded in 44 % of phase cases).
- S8-DR-62 E5's 0.5 dB front-end loss too small (1.68–3.73 dB); sensitivity at antenna port −123.7/−121.7 dBm.
- S8-DR-63 Closed-form patch is 22.6 MHz off resonance in the line model (1.72 dB at 2200 MHz); trim by measurement.

## Notes for other chapters
- Ch 13 §13.7.3 assumed 30 dB dipole-to-patch coupling; Ch 11 estimates ~23.5 dB (S8-DR-53).
- Ch 8 / Ch 3: E2's 6.5 dBic peak is ~1.5 dB above the two-slot model's realised ~5.0 dBic; the 3.0 dBi cone is insensitive (58.6° → 63.1°).
