# CHANGES — Chapter 12 (drafting pass, 2026-12-01)

- Wrote `chapters/12_propulsion_fundamentals.md` (≈5 200 words): sections 12.1–12.7 plus 12.4.1 (thrust and Isp through
  the blowdown), two worked examples (capability and total impulse; what the datasheet implies about the chamber),
  Tables 12.1–12.3, Figures 12.1–12.2, 8 problems with answers.
- Scripts: `ch12_rocket_eq.py`, `ch12_nozzle.py`, `ch12_problems.py`; `NUMBERS_ch12.md`.
- Plan deviation: worked example (b) (ideal Isp of LMP-103S products) could not use published chamber temperature and molar
  mass (no verified open source); it is run backwards from the ECAPS datasheet (effective c* 1042–1219 m/s) and forwards
  with clearly labelled illustrative assumptions (Tc 1900 K, M 21.5 g/mol → 258 s ideal, EOSAT-1 at 85 %).
- New verified facts from existing sources (fetched 2026-12-01): ECAPS 1N area ratio 100:1, min impulse bit ≤ 70 mN s,
  density impulse 2480–2815 N s/L (implies 1.24 kg/L, confirming prop.yaml's 1240 kg/m³), 25 h / 60 000 pulses / 1.5 h
  longest firing; Busek BGT-X5: ASCENT "45 % greater density" and "10 % higher Isp" than hydrazine. SOURCES.md entries
  [ECAPS-1N] and [BUSEK-BGTX5] can add these to their "Supports" lines.
- Open items: densities of R134a and butane, Isp of water resistojet and butane in Table 12.2 are labelled assumptions;
  verify against an open property database (e.g. NIST WebBook) before the final edition. Blowdown integrated total impulse
  is 803 N s (mass-averaged Isp 204.6 s) against H2c's 816 N s at mean Isp; both are quoted and the difference explained.
