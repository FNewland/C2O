# P2 Chapter 3 — changes log

## 2026-12-01 — first draft (agent for chapters 1–4)

- Wrote `chapters/03_payload_antennas.md` (about 5900 words): sections 3.1–3.8, WE3.1 monopole sizing,
  WE3.2 FOV and coupling, WE3.3 footprint patterns and diversity; 10 problems with answers.
- Scripts `ch03_antennas.py` (footprint grid NPZ) and `ch03_fov_clearance.py` (+ JSON); numbers in
  `NUMBERS_ch03.md`. NUMBERS S1 reproduced by an independent implementation.
- Figures 3.1 monopole patterns over footprint, 3.2 isoflux vs patterns, 3.3 gain vs aperture, 3.4 FOV.
- Design-review finding (provisional number):
  - **P2-DR-03** Zenith monopole inside st1's 25° baffle exclusion cone (min 19.5°, top 0.112 m). No root
    position fixes a vertical element; tilt toward −X costs along-track coverage; recommended 12° tilt toward
    +Y (29.4°/29.8° from st1/st2, no coverage loss, 0.123 m from the +Y wing sweep), plus stray-light check.
    Proposed E2 change in `EXTENSIONS_ch03.md`.
- Modelling assumption: monopole = half-wave-dipole pattern along its axis (2.15 dBi); body effects need
  a NEC-class model (verification item, Table 3.4).
- Plan deviations: PLAN problem "effective area of the TROPICS reflector from its beamwidth" replaced (beam-
  width not in a verified source) by a 0.10 m, 183 GHz reflector what-if; helix sizing uses the end-fire
  approximation D ≈ 4L/λ instead of a closed-source helix formula. Script names `ch03_antennas.py` instead of
  `03_antenna_patterns.py` per the drafting instruction's chNN naming.
- Open item for S8: zenith monopole 0.091 m from the zenith S-band patch (pattern ripple not computed).
