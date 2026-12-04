# D3 Chapter 8 — number log

Script: `analysis/ch08_ddd_solar.py` (run 2026-12-01; `ch08_ddd_solar.out.json`), inputs from Chapter 6
spectra. NIEL: ECSS-E-HB-10-12A Tables 8–10, worst-case columns (GaAs 40 MeV entry corrected from the printed
0.0422 to 0.00422). Cells: AZUR SPACE 3G30-Advanced CIC data sheet DB 00010893-02 (100 µm coverglass).
Coverglass treated as NIST "Glass, Pyrex", 2.23 g/cm³ `[ASSUMPTION]`; wing rear shield 0.625 g/cm² Al-eq
(wing mass 1.07 kg over 0.143 m² minus 0.123 g/cm² of CIC) with a 0.15 g/cm² sensitivity `[ASSUMPTION]`.

| # | Quantity | Value | Unit | Check |
|---|---|---|---|---|
| 8-1 | Data-sheet Pmp remaining factor at 5e13 / 2.5e14 / 5e14 / 1e15 / 1e16 e/cm² | 0.963 / 0.946 / 0.928 / 0.889 / 0.630 | — | Vmp × Imp ratios (C) |
| 8-2 | Log fit 1 − C log10(1 + Φ/Φx) | C = 0.308, Φx = 6.8 × 10¹⁴; max residual 0.027 | | Poor below 10¹⁴; interpolation used instead (C) |
| 8-3 | Coverglass areal density | 0.0223 | g/cm² | 100 µm × 2.23 (C) |
| 8-4 | DDD in GaAs, 3 yr, ESP 95 %, rear 0.625 | 1.26 × 10⁸ | MeV/g | Second route for front trapped p at normal incidence (no angle average) 2.77 × 10⁷ vs angle-averaged 1.52 × 10⁷ MeV/g: oblique paths add shielding ✓ |
| 8-5 | DDD shares: trapped p / solar p / electrons | 14.6 / 78.2 / 7.2 | % | (C) |
| 8-6 | Equivalent 1 MeV electron fluence (linear NIEL) | 5.26 × 10¹² | cm⁻² | DDD ÷ 2.40 × 10⁻⁵ MeV cm²/g (C) |
| 8-7 | Remaining factor, 3 yr / 2 yr (data-sheet interpolation) | 0.9961 / 0.9968 | — | Log fit gives 0.9990 / 0.9991 (C) |
| 8-8 | eps.yaml linear model, 3 yr / 2 yr | 0.9175 / 0.945 | — | 1 − 0.0275 t |
| 8-9 | Rear 0.15 g/cm² sensitivity, 3 yr: DDD; RF | 1.49 × 10⁸ MeV/g; 0.9954 | | (C) |
| 8-10 | 90 % confidence, 3 yr: RF | 0.9970 | | (C) |
| 8-11 | Proton-weight sensitivity ×1 / ×3 / ×10 / ×30: Φ_eq; RF 3 yr | 5.3e12, 1.5e13, 4.9e13, 1.5e14; 0.996 / 0.989 / 0.964 / 0.951 | | Bounding the GaAs departure from linear NIEL (E) |
| 8-12 | 10 MeV proton / 1 MeV electron NIEL ratio in GaAs | 275 | — | 0.00659 / 2.40 × 10⁻⁵ (C) |
| 8-13 | Front trapped-proton DDD with no coverglass / with 100 µm | 1.86 × 10⁹ / 1.52 × 10⁷ | MeV/g | factor 122 (C) |
| 8-14 | Coverglass thickness halving the front-side DDD | 307 | µm | interpolated in thickness (C) |
| 8-15 | Front-side DDD vs coverglass 100/150/200/300/500/1000 µm | 11.4 / 9.0 / 7.6 / 5.8 / 4.1 / 2.4 × 10⁷ | MeV/g | Monotonic (C) |
| 8-16 | Imager CCD (Si) 10 MeV-equivalent proton fluence, 2 yr, 2.5 / 5 / 10 mm sphere | 3.74 × 10⁹ / 1.94 × 10⁹ / 1.01 × 10⁹ | cm⁻² | TNID ÷ NIEL_p(Si, 10 MeV) = 0.00962 (C) |
| 8-17 | Same, 3 yr | 4.63 × 10⁹ / 2.43 × 10⁹ / 1.30 × 10⁹ | cm⁻² | (C) |
| 8-18 | DDD for 10¹¹ p/cm² at 10 MeV: Si / GaAs | 9.62 × 10⁸ / 6.59 × 10⁸ | MeV/g | Hand (C) |
| 8-19 | 50 MeV-equivalent proton fluence (Si), 3 yr, 2.5 mm sphere | 1.15 × 10¹⁰ | cm⁻² | TNID 4.45 × 10⁷ MeV/g ÷ 0.00388; against the 2 × 10¹¹ screening level of ECSS-Q-ST-60-15 Table 5-2 (C) |
