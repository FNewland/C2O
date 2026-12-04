# D3 Chapter 8 — change log

## 2026-12-01 — first draft (agent D3b)

- Wrote `chapters/08_displacement_damage_rha.md` (about 6 300 words), 8 problems with answers.
- Script `ch08_ddd_solar.py` (NIEL from ECSS-E-HB-10-12 Tables 8–10; DDD through coverglass and wing substrate in
  slab geometry; AZUR data-sheet remaining factors; proton-weight sensitivity; CCD 10 MeV and 50 MeV equivalent
  fluences). Figures 8.1–8.3.
- Headline: DDD 1.26 × 10⁸ MeV/g (GaAs, 3 yr), Φ_eq 5.26 × 10¹² e/cm², remaining factor 0.996 (0.964 with proton
  weight 10) against eps.yaml 0.9175.
- **Design-review finding D3-DR-24** (provisional number): the 2.75 %/yr array degradation is not a radiation number;
  options: document as total ageing allowance, split into radiation + other terms, obtain AZUR proton data.
- X-10 resolved (100 µm coverglass, AZUR data sheet).
- **Errata found in a source:** ECSS-E-HB-10-12A Table 10 prints the GaAs proton worst-case NIEL at 40 MeV as 0.0422;
  corrected to 0.00422 in the script and noted in the figure caption.
- **Plan deviations:** JPL equivalent-fluence handbooks not verified (SOURCES §E), so the NIEL/DDD route is used with
  manufacturer 1 MeV electron data; OMERE solar-cell cross-check not run (open for Appendix C). Figure numbering
  changed to text order (8.2 RHA flow, 8.3 EOL; PLAN had the reverse). Plan problem on detector dark current replaced
  by a 10 MeV-equivalent test-fluence problem (no verified open damage-factor source).
- RHA section rests on ECSS-Q-ST-60-15C Rev.1 (full text read): TID/TNID MRDM 1.2, 90/90 statistical sensitivity,
  bipolar tests < 360 rad/h, TNID screening at 2 × 10¹¹ p/cm² 50 MeV equivalent.
