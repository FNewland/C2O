# S8 Chapter 8 — drafting log

## 2026-12-01 — first full draft (agent S8b)

- Wrote `chapters/08_antenna_fundamentals.md` (about 6 000 words): sections 8.1–8.9, three worked examples per PLAN, 8 problems with answers.
- Scripts: `ch08_directivity.py`, `ch08_polarisation_loss.py` (closed form + Jones vectors; Faraday per ITU-R P.531; VSWR), `ch08_far_field.py`, `ch08_patch_bandwidth.py` (transmission-line patch model, added), `ch08_problems.py`.
- Figures: `fig_s8_08_1_patch_vs_hemisphere.py` (added), `fig_s8_08_2_dipole_pattern.py`, `fig_s8_08_3_polarisation.py`, `fig_s8_08_4_smith.py` (drawn with matplotlib; scikit-rf not installed); numbered by order of first reference.
- No new references.

### Design-review finding
- **S8-DR-80 (provisional)** — E1 single-layer patch (RO4003C, 1.524 mm) has ~1.6 % impedance bandwidth (VSWR ≤ 2), resonance 2220 MHz in the TL model; each patch must serve 2025 and 2200 MHz (8.28 % span). At 2025 MHz: VSWR 73, mismatch 12.75 dB; uplink margin 39.7 → 26.9 dB, and the uplink gain/polarisation values lose their basis. Even 6.35 mm single-layer gives 5.5 %. Options: (a) stacked / dual-band / thick-foam patch covering 2025–2290 MHz (recommended; Ch 10 to design); (b) separate RX and TX patches per face; (c) accept and verify by test. **Flag Ch 10–12 authors, E1 owner.**

### Notes for other chapters
- E4: 0.3 dB mismatch corresponds to VSWR 1.70 at one interface (VSWR 1.5 gives 0.177 dB; two 1.5 interfaces in worst phase give 0.695 dB). Ch 12 to clarify.
- E2: adding the −10 dBi back floor to a 6.5 dBi cos^q pattern without renormalising is inconsistent; renormalised boresight is 6.28 dBi. Ch 11 coverage statistics should renormalise.
- S-band 0.3 dB polarisation allowance holds for spacecraft AR ≤ 3.64 dB vs 1 dB ground AR; off-boresight AR growth should be carried in Ch 11 as angle-dependent loss.
- Cross-check: `ch10_patch_design.py` (Ch 10 agent) independently finds 1.2 % bandwidth and 15.0 dB mismatch at 2025 MHz for the same patch. S8-DR-80 and any Ch 10 finding on the same issue should be merged under one ID when renumbered.
