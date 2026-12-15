# D3 — Changes

## 2026-12-01 — Planning pass (v0.1)

- Read the drafting brief, the series README, O1 front and back matter, D1 Ch. 7, the O1 anomaly and end-of-life
  chapters, the EOSAT-1 configuration (orbit, mission, OBDH, EPS, FDIR, prop, AOCS, TCS, geometry) and O1's
  NUMBER_LOG; loaded the systems-engineering, aerospace PhD and final-year skills and their on-disk references.
- Wrote `PLAN.md`: 16 chapters in five parts plus appendices A–F, about 120 000 words; outcomes, outlines to ###,
  EOSAT-1 worked examples with config inputs, figures with scripts and data, problems, sources, interfaces with
  all volumes, eight open questions.
- Wrote `SOURCES.md`: 53 references checked on 2026-12-01 (51 open, 2 closed as further reading), plus a list of
  wanted references not yet verified because the shared web-search budget ran out during the pass.
- Wrote `TOOLS.md`: existing `sim/` modules used, five new tools proposed (`raddose`, `seerate`, `neutralenv`,
  `geomag`, `debrisflux`) and an optional `charging`, each with an open validation benchmark.
- Wrote `EOSAT1_EXTENSIONS.md`: X-1 to X-11 (shielding, OBC part, EDAC/scrub, TID level, activity cases, simulator
  SEU proposal, external polymers, contamination allocation, AOCS density proposal, coverglass, altitude reference).
- Wrote and ran `analysis/00_baseline_check.py`; results and checks in `NUMBERS.md` (H1–H6), raw output in
  `analysis/00_baseline_check.out.json`. Findings for the editor: the simulator's altitude reference reads about
  7 km high against WGS-84; the simulator SEU rate is uniform although described as an SAA model; the AOCS aero
  density still refers to the retired 450 km orbit; the configuration's CIRA-72 lifetimes reproduce (4.95/14.15 yr).
- No chapters drafted. Nothing written outside `books/D3-space-environment/`; no git operations.


## 2026-12-04 — Review and integration pass

- All 87 scripts rerun from a clean shell (all pass; outputs reproduce); `/tmp` read fallback removed from
  `ch13_orbitlib.py`; `ch01_activity_cases.py` eccentricity aligned with Ch. 12 (perihelion/aphelion 1407.7/1316.6 W/m²).
- Numbers: 2 303 numbers scanned against outputs and number logs; one cross-chapter mismatch fixed; 20 independent
  recomputations in `analysis/review_independent_checks.py`, all within tolerance.
- Final finding IDs D3-DR-01…15 applied throughout; Appendix G provisional column removed.
- Worked-example tables captioned and tables renumbered (Ch. 5–10, 12); every chapter figure and table now cited in
  order; Ch. 9/10 cross-references to the altitude explanation corrected to §1.1.2.
- ALENA2022 value removed from Ch. 6 (unverifiable); FCC 22-74 and NIST-XRAY re-verified.
- Style: 10 reversal frames, 6 "which is why" closers and one stock word rewritten; front-matter dashes reduced.
- Ch. 10 seasonal bias of the one-day AO fluence stated (factor about 1.25).
- Per-chapter NUMBERS/SOURCES/EXTENSIONS/CHANGES merged into the volume files; PLAN.md status section added.
  Full report in REVIEW.md.


---

## 2026-12-04 — Iodine propulsion baseline

- Chapter 14 §14.x: the low-solar-activity perigee options re-read on the iodine thruster (both fit in ΔV; 518 and 546 arcs over 34.0 and 35.8 days, above the 500-start disposal reserve; former-module reading kept). Front matter wet mass 12.378 kg. Chapter 13 mention of latch valves is generic and stays. Draft PDF rebuilt 2026-12-04.

# Merged per-chapter change logs (review pass, December 2026)

The drafting agents wrote per-chapter files in `analysis/`; they are appended here by chapter and left in place. Provisional design-review numbers in them have been replaced by the final identifiers of Appendix G.

## 2026-12-15 — GenCube review applied (owner rulings of 15 December 2026)

Findings of `15a_books_D1_D2_D3_D4.md` applied to D3. English only; no French copy exists yet. No analysis script
was changed and no computed number moved.

- **Legal notice** in the front matter (`# Notice`, between the `legal-notice:v1` markers); pointer at §14.7.1.
- **Tools.** Front matter, TOOLS.md and Appendix C: `tools/radenv`, `tools/orbenv` and `tools/mmod` exist.
- **§6.7** cross-reference to D4-DR-09: the condition D4 set (at most 10 krad(Si) behind 2.5 mm) is met at
  6.82 krad(Si), margin 2.93; the 1.88 mm minimum (10.6 krad(Si)) remains with D3-DR-02.
- **New §8.4.5**, a bought board with a radiation statement (about 500 words); DES-TID-01 annotated in Appendix D.
- **§9.4.3** the path from electronics 0 V to structure with bought boards (three kinds of hole tie); DES-CHG-02
  annotated.
- **§10.7 surface table** points to D4-DR-12 for the two coatings' outgassing records.
- **§11.6.1** bake-out of bought units at the vendor's limit; **CON-02** marked: the criterion the baseline launch
  applies (TML or RML) is to be confirmed against the provider's documents.
- **§12.5.2** the 0.6 W/K joint value flagged as the S2 design-review finding (value kept).
- **§13.4.1** residual dipole: published units reached the 0.011 A·m² level only after demagnetisation; DES-MAG-01
  annotated.
- **§14.1.2** 12.40 kg → 12.378 kg (ballistic coefficient unchanged at about 21 kg/m²); **§14.7.1** ISED decisions
  D9, D15 and D19 added, D1 and D8 pointed to L2 and O3.
- **Appendix G** G.1 lists the cross-volume links added.
- **To be confirmed (SOURCES.md section H).** Vendor radiation statements and hole-tie values; LSP-REQ-317 bake-out
  figures; INTA magnetic measurements; ISED decisions D1, D8, D9, D15, D19; the launch provider's mass-loss
  criterion.
- Not done: D3-11 (optional DMSP statistics) was left; D3-16 and D3-17 need no change.

## From `analysis/CHANGES_ch01.md` (Chapter 1)

## CHANGES — Chapter 1 (drafting pass, 2026-12-01)

- Wrote `chapters/01_sun_solar_cycle.md` (about 7 400 words): §1.1–1.6 per PLAN, summary, 8 problems with answers.
- Data cached once in `analysis/data/`: GFZ Kp/ap/Ap/SN/F10.7 file, NRCan fluxtable, SWPC predicted and observed
  solar-cycle JSON (all downloaded 2026-12-01). CelesTrak SW-All.csv could not be fetched (proxy tunnel closed);
  the GFZ file carries the same F10.7 and Ap series and replaces it for Chapter 1.
- Read the ECSS-E-ST-10-04C Rev.1 PDF in full for clauses 5, 6, 8, 9 and Annexes A, B, I (see SOURCES_ch01.md); the
  chapter quotes its Tables 6-2, 6-3, 6-4, eq. 6-1/6-2, Table B-2 and eq. B-1.
- Analysis `analysis/ch01_activity_cases.py` (+ shared `analysis/ch01_04_common.py`); numbers in NUMBERS_ch01.md.
  Checks: NRCan vs GFZ epoch value; obs/adj ratio vs inverse-square geometry; cycle dates vs ECSS Table B-2;
  TSI perihelion/aphelion vs ECSS Table 6-2.
- Figures: `fig_d3_01_1_chain`, `fig_d3_01_2_cycle`, `fig_d3_01_3_kp_hist` (renumbered in order of first citation) (scripts in `figures/scripts/`, shared style
  `style_d3_ch01_04.py`; Montserrat is installed only as a variable font, which matplotlib renders at its thinnest
  weight, so DejaVu Sans is used).
- New source KOPP2011 (SOURCES_ch01.md).
- **Design-review finding D3-DR-01:** X-5 activity cases 70/140/200 sfu, Ap 15 (series baseline)
  differ from ECSS-E-ST-10-04 cl. 6.2.2b / Table 6-3 fixed values (65/140/250, Ap 0/15/45). Options in §1.6:
  (a) adopt Table 6-3 for fixed-value analyses plus a forecast sequence for lifetime; (b) record a tailoring;
  (c) use Table A-1 sequence. Baseline kept; 250 sfu to be shown as sensitivity where high activity drives a result
  (Chapters 10, 14 — other agents). For the editor.
- Observation: September–November 2026 observed monthly F10.7 ran at or below the lower edge of the SWPC 75 % band.
- House-style pass done (reversal frames, announced counts, "which is why" closers removed; no em dashes in prose).

## From `analysis/CHANGES_ch02.md` (Chapter 2)

## CHANGES — Chapter 2 (drafting pass, 2026-12-01)

- Wrote `chapters/02_geomagnetic_field.md` (about 6 000 words): §2.1–2.5 per PLAN, summary, 8 problems with answers.
- Installed open packages for the analysis: `ppigrf` 2.1.0 (IGRF-14 coefficients), SpacePy 0.7.0 (IRBEM), cartopy
  (Natural Earth coastlines for maps). IRBEM's internal IGRF ends at 2025.0 (54 nT rms from IGRF-14 on the track).
- Analysis `analysis/ch02_igrf_track.py`; caches `ch02_track_cache.npz`, `ch02_bmap513.npz`, `ch02_lmap513.npz`
  (the last written by `figures/scripts/fig_d3_02_2_lmap.py` and read by Fig. 4.1). Numbers in NUMBERS_ch02.md.
  Checks: dipole pole/equator ratio; 33.1 % time above 60° invariant latitude vs 33.3 % geometric; 31 vs 30.5
  high-latitude passes; station Lm vs traced field-line apex; bounce-period small-angle limit.
- Figures `fig_d3_02_1_magnetosphere`, `fig_d3_02_2_lmap`, `fig_d3_02_3_bmap`, `fig_d3_02_4_saa_drift` (renumbered in order of first citation).
- SAA working boundary |B| < 23 µT introduced (below the centred-dipole minimum 23.66 µT at the mean radius);
  an analysis convention, not an EOSAT-1 parameter.
- Findings for other chapters/editor (no new DR number): simulator dipole B₀ 5.4 % above the IGRF-14 dipole and no
  SAA (largest error 18.2 µT) — Ch. 13 owns (PLAN Q7); ECSS 0.3°/yr SAA drift approximation exceeds the IGRF-14
  minimum drift (0.24°/yr 2000–2025).
- ECSS-E-ST-10-04 names IGRF-12; the chapter uses IGRF-14 and says so.
- Plan problem 2.6 answered with invariant latitudes; plan problem on 30 MeV gyroradius moved here from Ch. 3.

## From `analysis/CHANGES_ch03.md` (Chapter 3)

## CHANGES — Chapter 3 (drafting pass, 2026-12-01)

- Wrote `chapters/03_trapped_radiation.md` (about 5 600 words): §3.1–3.6 per PLAN, summary, 8 problems with answers.
- Analysis `analysis/ch03_trapped_spectra.py` using batch IRBEM wrappers in `ch01_04_common.py`
  (`aep8_fly` = fly_in_nasa_aeap1 with Table 9-1 fields; `aep8_flux` = get_ae8_ap8_flux with user B/B₀, L).
- Method aligned with ECSS-E-ST-10-04 9.2.1.1 b/c/e and with `analysis/ch06_orbit_spectra.py` (other agent):
  AP-8 MIN + AE-8 MAX, Table 9-1 fields, 0.3°/yr eastward translation (20.0° for 2026.64). Results agree with ch06 to
  the printed precision.
- Figures `fig_d3_03_1_spectra`, `fig_d3_03_2_ap8_map`, `fig_d3_03_3_ae8_map` (shared helper `_trapped_map_d3_ch03.py`),
  `fig_d3_03_4_timeline` (renumbered in order of first citation).
- **Plan deviations:** (1) Fig. 3.3 shows AP-8/AE-8 MIN/MAX and the modern-field error case instead of AP9/AE9, which
  needs an AFRL account (PLAN Q5 unresolved); AE9/AP9 described qualitatively. (2) The SPENVIS benchmark (±10 %,
  Appendix C) was not run (account needed) — **open item**. (3) `tools/raddose` does not exist; scripts compute
  directly.
- Key result: SAA share of > 10 MeV proton fluence 99.998 % (plan expectation > 90 % confirmed); 78.5 % of
  > 1 MeV electron fluence collected outside the SAA box; modern-field misuse overstates p > 10 by 3.15×.

## From `analysis/CHANGES_ch04.md` (Chapter 4)

## CHANGES — Chapter 4 (drafting pass, 2026-12-01)

- Wrote `chapters/04_sep_gcr.md` (about 6 500 words): §4.1–4.6 per PLAN, summary, 8 problems with answers.
- Analysis `analysis/ch04_cutoff_transmission.py` (cutoff, transmission, ESP, JPL-type MC, King and S3 cases,
  shielding trade, GCR force field) and `analysis/ch04_let_spectra.py` (PSTAR/ASTAR LET, Barkas Z_eff, worst-day and
  worst-5-minute ion LET flux behind 1 g/cm² Al). ECSS Tables B-10 to B-12 extracted to
  `analysis/data/ch04_ecss_tables_B10_B12.json`.
- Baseline aligned with ECSS-E-ST-10-04 and with `analysis/ch06_orbit_spectra.py`: ESP (Tables B-8/B-9, Table I-4
  reproduced within 0.30 %), active years by eq. B-1 (2.0 and 2.36), cutoff 16/L² (eq. B-14), storm eq. B-15.
- **Plan deviations:** (1) PLAN's vertical Størmer constant 14.9 GV replaced by the ECSS 16 GV (the pure-dipole
  constant is 14.19 GV for 2026, 14.86 GV for 1955; shown as sensitivity, +4.9 %). (2) CRÈME96 GCR and SEP exports and
  the CRÈME geomagnetic-shielding comparison not run (account needed); the ECSS-published CREME-96 ion tables used
  instead. (3) ISO 15390 (closed ISO text) replaced for teaching by the force field with the Corti et al. (2016) LIS,
  protons only; a full Z = 1–92 GCR LET spectrum is an **open item** for Ch. 7/Appendix C. (4) Fig. 4.3 is LET vs
  energy per nucleon instead of a CRÈME LET spectrum; Figs 4.4 (proton spectra) and 4.5 (worst-case ion LET flux)
  added. (5) JPL-type Monte Carlo (SPENVIS parameters) kept as a second statistical route.
- New source CORTI2016 (SOURCES_ch04.md). Assumptions flagged: 3.6 eV per pair; Barkas effective charge.
- No design-review finding. Shielding trade noted for Ch. 6: 90 % → 95 % confidence costs 2.28 kg of Al skin.

## From `analysis/CHANGES_ch05.md` (Chapter 5)

## D3 Chapter 5 — change log

### 2026-12-01 — first draft (agent D3b, chapters 5–8)

- Wrote `chapters/05_radiation_interactions.md` (about 6 200 words): Bethe derivation and PSTAR check, CSDA range,
  straggling, electrons (collision, bremsstrahlung, scattering), nuclear interactions, fluence/dose/LET/NIEL with
  conversions, range–energy method, worked example (EOSAT-1 wall: 21.9 MeV protons, 1.18 MeV electrons; 50 MeV →
  43.16 MeV), verification, summary, 8 problems with answers.
- Script `analysis/ch05_range_energy.py` (also the range–energy library for Ch. 6–8); NIST tables cached in
  `analysis/data/nist/`; numbers in `analysis/NUMBERS_ch05.md`.
- Figures: `fig_d3_05_1_stopping`, `fig_d3_05_2_bragg`, `fig_d3_05_3_range` (scripts in `figures/scripts/`, shared
  style helper `_style_ch05_08.py`).
- **Plan deviation:** figure numbering changed so figures appear in text order (PLAN had 5.1 range, 5.2 stopping,
  5.3 Bragg); PLAN.md should be updated by the editor. Tantalum (Problem 6 of the plan) replaced by tungsten, since
  PSTAR has no tantalum.
- House-style pass done (reversal frames, announced counts, stock words, em dashes).

## From `analysis/CHANGES_ch06.md` (Chapter 6)

## D3 Chapter 6 — change log

### 2026-12-01 — first draft (agent D3b)

- Wrote `chapters/06_total_ionising_dose.md` (about 7 900 words), 8 problems with answers.
- Scripts: `ch06_orbit_spectra.py` (SGP4 7 d × 60 s; AP-8 MIN/AE-8 MAX via IRBEM `fly_in_nasa_aeap1` with the ECSS
  SAA drift shift; McIlwain L; Størmer 16/L²; ESP with Table I-4 benchmark; writes `data/ch06_spectra.json`),
  `ch06_dose_depth.py`, `ch06_sector.py` (10 000 rays), `ch06_problems.py`. Figures 6.1–6.3.
- Software installed in the workspace: `spacepy` 0.7.0 (pip; provides IRBEM). Its IGRF table ends at 2025.
- Headline: OBC sector dose 2.91 krad(Si), 3 yr, ESP 95 %; RDM 6.9 for 20 krad parts.
- **Design-review finding D3-DR-02**: minimum shielding to the OBC is 1.88 mm Al-eq through the
  ±X panels, below X-1's 2.5 mm; options A (0.43 kg walls), B (0.066 kg enclosure), C (restate X-1). See
  EXTENSIONS_ch06.md.
- **Plan deviations:** sector analysis uses 10 000 Fibonacci rays (ECSS-E-ST-10-12 6.2.3a.8 requires ≥ 1800; the
  plan's 12 × 24 = 288 sectors would not comply). Plan problem "recompute for 600 km" replaced by the 2-yr/90 %
  sensitivity problem (a new altitude needs a new IRBEM run; left for a later pass). Tungsten replaces tantalum for
  the spot shield (no PSTAR Ta). Sizing uses the 3-yr design life (series baseline) with 2-yr values reported.
  SPENVIS/OMERE benchmark (check b of the plan) not run here: no access from the workspace; listed as open for
  Appendix C. The H6 published value (ALENA2022) is still unverified; the text says so.
- **Consistency items for the editor:** (1) Ch. 4 uses a computed Størmer constant 14.19 GV (2026 dipole) with a
  shadow factor; Ch. 6–7 use ECSS eq. B-14 (16/L²). Transmission differs by 5–13 % at 10–100 MeV. (2) Ch. 3's
  AP-8/AE-8 orbit averages are identical to Ch. 6's (same method), so Ch. 6 could import Ch. 3's file in a later pass.
- ECSS-Q-ST-60-15 Rev.1 TID MRDM 1.2 noted against X-4's RDM 2 (§6.4.1).

## From `analysis/CHANGES_ch07.md` (Chapter 7)

## D3 Chapter 7 — change log

### 2026-12-01 — first draft (agent D3b)

- Wrote `chapters/07_single_event_effects.md` (about 7 300 words), 8 problems with answers.
- Scripts: `ch07_see_rate.py` (trapped-proton, GCR and CREME96 worst-week rates; thin-RPP heavy-ion integral with
  step and Monte Carlo checks; Weibull fit demo on labelled synthetic data; SEL probability), `ch07_edac_scrub.py`
  (generalises H5; Monte Carlo check). Figures 7.1–7.3.
- Headline: 10.7 (GCR LIS bound) / 5.2 (force field 400 MV) upsets per day in 256 MB against the simulator's 12.96;
  worst week 248/day; 24 h scrub → 3.1 × 10⁻⁴ uncorrectable words/yr; P(≥1 SEL in 2 yr) = 4.6 %.
- **Design-review findings** (provisional numbers): **D3-DR-03** simulator SEU model right size, wrong time structure
  (supports X-6); **D3-DR-04** scrub is commanded only; autonomous 24 h scrub (X-3) recommended with commanded backup.
- **Plan deviations / open items:** (1) Device parameters are an assumption (PLAN Q4 open): proposed X-12 in
  EXTENSIONS_ch07.md. (2) GCR spectra from the BON2020 LIS (NTRS preprint, verified) instead of CRÈME exports; the
  published j0 needed a unit reinterpretation and a ×2.24 normalisation fixed against the paper's Figure 15,
  confirmed within 8 % above 1 GeV by Ch. 4's Corti et al. proton LIS; flagged for the editor. Modulation by force
  field at an assumed 400 MV (illustrative). (3) Heavy-ion LET by Z² scaling of PSTAR without effective charge
  (conservative). (4) CRÈME96/OMERE rate benchmark not run (no access): open for Appendix C. (5) Bendel proton form
  not used (closed source); Weibull in energy instead.
- An attempt to install a further GCR package was refused by the environment's permission system; not pursued.

## From `analysis/CHANGES_ch08.md` (Chapter 8)

## D3 Chapter 8 — change log

### 2026-12-01 — first draft (agent D3b)

- Wrote `chapters/08_displacement_damage_rha.md` (about 6 300 words), 8 problems with answers.
- Script `ch08_ddd_solar.py` (NIEL from ECSS-E-HB-10-12 Tables 8–10; DDD through coverglass and wing substrate in
  slab geometry; AZUR data-sheet remaining factors; proton-weight sensitivity; CCD 10 MeV and 50 MeV equivalent
  fluences). Figures 8.1–8.3.
- Headline: DDD 1.26 × 10⁸ MeV/g (GaAs, 3 yr), Φ_eq 5.26 × 10¹² e/cm², remaining factor 0.996 (0.964 with proton
  weight 10) against eps.yaml 0.9175.
- **Design-review finding D3-DR-05**: the 2.75 %/yr array degradation is not a radiation number;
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

## From `analysis/CHANGES_ch09.md` (Chapter 9)

## Changes — Chapters 9–12 drafting pass (2026-12-01)

One pass by a drafting agent; chapters 9–12 of PLAN.md (Part III, Plasma, atmosphere and surfaces). Files written
only under `books/D3-space-environment/` as listed below; no git operations; `sim/` read only.

### Written

| Chapter | File | Words (wc) | Worked example and headline result |
|---|---|---|---|
| 9 | `chapters/09_plasma_charging.md` | ≈ 7 600 | Floating potential −0.70 V (body); negatively grounded array worst case −30.6 V at 33.6 V, margin 2.46 to −75 V; max string voltage 82.7 V; 56 auroral crossings/day (6 in umbra, 47 dark min/day, August); internal charging behind 2.5 mm Al 7.3 × 10⁻⁵ pA/cm² orbit average (1 373 × below 0.1 pA/cm²) |
| 10 | `chapters/10_neutral_atmosphere_ao_uv.md` | ≈ 5 800 | 2-yr ram AO fluence 1.2 × 10²⁰ / 7.7 × 10²⁰ / 1.8 × 10²¹ (F70/140/200), 5.4 × 10²⁰ on the SWPC forecast; Kapton 3.5/23/54 µm, 16.3 µm forecast; side faces 3.7–4.8 % of ram; wing back 34 % of ram; UV 0–9 867 ESH over 2 yr |
| 11 | `chapters/11_vacuum_outgassing_contamination.md` | ≈ 5 300 | FPA-window deposit 6.0 nm (0.60 % at 443 nm) unbaked at Ed 100 kJ/mol; 23 nm (2.3 %) at 110; parts bake keeps ≤ 1.15 nm in every case; threshold Ed 101.4 kJ/mol; proposed X-8 = 1 % / 10 nm |
| 12 | `chapters/12_thermal_environment.md` | ≈ 5 200 | β −31.2° to −20.8°, eclipse 33.4–35.1 min, β* 68.1°; body single node 0.0 / +5.8 / +12.9 °C (cold/nominal/hot); wing sunlit 62.6–68.4 °C bracketing eps.yaml 65 °C |

Scripts (all run): `analysis/ch09_12_orbitlib.py` (shared: SGP4 via 00_baseline_check, Sun ephemeris, conical
shadow, body frame, vectorised IRBEM AE-8/AP-8 wrapper, IRBEM Lm), `ch09_charging.py`, `ch09_problems.py`,
`ch10_ao_fluence.py`, `ch10_uv_esh.py`, `ch10_problems.py`, `ch11_contamination.py`, `ch11_problems.py`,
`ch12_thermal_env.py`, `ch12_problems.py`, `ch09_12_numbers.py` (generates NUMBERS_ch09–12.md from the JSON
outputs). Data: `analysis/data/ch09_estar_aluminium.txt` (NIST ESTAR Al table), `ch09_*.npy`, `ch10_*.np[yz]`,
`ch11_*.npy`, `ch12_*.npy`.

Figures (200 dpi, `figures/out/`; scripts in `figures/scripts/`, shared style `ch09_12_style.py`):
fig_d3_09_1_ne_track, fig_d3_09_2_iv, fig_d3_09_3_internal, fig_d3_10_1_msis_profiles, fig_d3_10_2_ao_track,
fig_d3_10_3_fluence, fig_d3_11_1_residence, fig_d3_11_2_deposit, fig_d3_12_1_face_flux, fig_d3_12_2_equilibrium.

Number logs: `analysis/NUMBERS_ch09.md` … `NUMBERS_ch12.md`. New source: `analysis/SOURCES_ch09.md`
(FORSYTHE2024, plus facts read from NASA-STD-4005A, NASA-HDBK-4006A, NASA-HDBK-4002B, BANKS2004, GSFC-OUTGAS).
New extension value: `analysis/EXTENSIONS_ch11.md` (X-8).

### Independent checks run

- Ch 9: Debye length two routes (SI vs HDBK-4006A form, 0.05 %); floating potential closed form = numeric;
  stationary-sphere limit closed = numeric (−1.03 V); array fraction closed form 0.907 vs HDBK rule 0.90 and full
  numeric −30.6 vs −30.5 V; ESTAR 1 MeV value reproduced exactly; AE-8 MAX >1.5 MeV orbit average 1 067 vs
  Chapter 3's independent run 1 068 cm⁻² s⁻¹; umbra fraction 0.352 vs O1 0.351–0.372.
- Ch 10: drifting-Maxwellian flux vs Monte Carlo (≤ 0.06 %); cold-beam limit (0.11 %); H4 baseline reproduced
  (7.74 vs 7.75 × 10²⁰); CIRA-72 route within 21 %; ρ(513, F140) equals baseline H3 exactly; ESH script β range
  and eclipse fraction match O1 / power_budget.py; wing ESH/full-Sun 0.882 vs mean cos β 0.895.
- Ch 11: no-re-evaporation closed form 2.349 vs numeric 2.348 µg/cm²; mass-balance bound 23.5 nm; dimensional
  checks.
- Ch 12: plate view factor numerical integration vs closed form (5.6 × 10⁻⁶) and vs the simulator function run in a
  subprocess (identical); cylindrical vs conical eclipse (0.370 vs 0.371); β range vs O1 (0.1°); single-node body
  vs simulator network unit temperatures (2–16 K below, expected direction).

### Design-review findings (provisional numbers; the last agent renumbers)

- **D3-DR-06** (Ch 9) No conductive cover glass and no auroral surface-charging analysis; 47 dark auroral minutes
  per day. Options: analysis with ECSS-E-HB-20-06 auroral environment (recommended), ITO cover glass, grouting.
- **D3-DR-07** (Ch 9) X-1 2.5 mm vs NASA-HDBK-4002B's GEO-derived 110–130 mil rule: analysis shows internal
  charging ~1 000 × below the guideline, X-1 adequate; recorded so the GEO rule is not imposed by default.
- **D3-DR-08** (Ch 10) Wing backs modelled as bare PCB (`tcs.yaml`): exposed organic surface, 34 % of ram AO flux,
  7.8 µm (F140) / 17.3 µm (F200) proxy erosion; conflicts with X-7. Options: confirm supplier back finish (first),
  AO-resistant coating, coupon test.
- **D3-DR-09** (Ch 11) Imager contamination budget closes only for volatile condensables (Ed < 101 kJ/mol at
  −15 °C; fails at −20 °C for 100 kJ/mol) unless organics are parts-baked; decontamination duration/period not
  specified in the configuration. Options: parts bake (recommended), scheduled decontamination ≥ 5 days at +50 °C
  for the least volatile species, setpoint restriction.

Editorial observations (not findings): `simulation.yaml` comment quotes ~1 414 / ~1 322 W/m² for the
distance-scaled solar flux, which corresponds to S0 = 1 367 W/m², while the configured base value is 1 361 W/m²
(comment only). The array string voltage relation to the bus is S3's open finding; Ch 9 gives S3 the 82.7 V limit.
The imager cold survival case is S2's finding; Ch 12 cites it.

### Deviations from PLAN.md

- File slugs chosen: `09_plasma_charging`, `10_neutral_atmosphere_ao_uv`, `11_vacuum_outgassing_contamination`,
  `12_thermal_environment` (PLAN gives titles only).
- Ch 9 uses PyIRI (IRI electron density) because IRI-2020 Fortran builds need gfortran, absent here; PyIRI gives no
  temperature, so Te is an assumption (0.2 eV, 0.1–0.3 eV sensitivity). Internal charging uses AE-8 via IRBEM
  (SpacePy) directly, since `tools/raddose` does not exist; script names `ch09_charging.py` (covers the planned
  `09_floating_potential.py` and `09_internal_charging.py`).
- Ch 11 Figure 11.1 is a residence-time vs temperature plot instead of the planned TML/CVCM scatter: the GSFC
  database serves results through a reCAPTCHA-protected query and no export was available, and the volume does not
  invent database entries. Problem 11.1 uses data explicitly labelled as invented for the exercise. The planned
  "two bake-out plans" in Fig 11.2 became three plans plus a sensitivity case.
- Ch 12's simulator comparison uses the simulator's own view-factor function (run in a subprocess) and the
  network temperatures recorded in `docs/plan_2026-11/THERMAL_MODEL.md`, not a fresh simulator run.
- Ch 12 is 5 200 words, near the plan's 5 500; Ch 10 and 11 near their plan sizes.

### Open items for the author or editor

- PyIRI (FORSYTHE2024) to be merged into SOURCES.md; BANKS2004 Kapton-yield note can be closed.
- X-8 value (1 % at 443 nm) needs P1's confirmation; contamination-budget inputs (organic mass, CVCM per item,
  view factors, film absorption) are assumptions until the imager materials list exists.
- Wing back-side material (D3-DR-08) needs the array supplier's data.
- AE9 high-percentile check of the internal-charging margin (Ch 3 open question Q5).

## From `analysis/CHANGES_ch10.md` (Chapter 10)

## Changes — Chapter 10

See `analysis/CHANGES_ch09.md`, which logs the single drafting pass for chapters 9–12 together (2026-12-01): files, scripts, checks, findings and plan deviations.

## From `analysis/CHANGES_ch11.md` (Chapter 11)

## Changes — Chapter 11

See `analysis/CHANGES_ch09.md`, which logs the single drafting pass for chapters 9–12 together (2026-12-01): files, scripts, checks, findings and plan deviations.

## From `analysis/CHANGES_ch12.md` (Chapter 12)

## Changes — Chapter 12

See `analysis/CHANGES_ch09.md`, which logs the single drafting pass for chapters 9–12 together (2026-12-01): files, scripts, checks, findings and plan deviations.

## From `analysis/CHANGES_ch13.md` (Chapter 13)

## Changes — Chapters 13–16, appendices A–G, front and back matter (drafting pass, 2026-12-01)

One pass by the last drafting agent of the volume. Files written only under `books/D3-space-environment/` as listed;
no git operations; `sim/` and `books/kit/` read only.

### Written

| File | Words (wc) | Worked example and headline result |
|---|---|---|
| `chapters/13_geomagnetic_field_attitude.md` | ≈ 6 400 | IGRF-14 |B| 18.33–51.76 µT on the track; simulator dipole reversed in sign (mean angle 171.3°), 5.37 % strong, direction error 8.73° mean / 35.08° max (= degree-1 truncation); MTQ 2.93–8.28 × 10⁻⁵ N·m; residual torque ≤ 5.20 × 10⁻⁷ N·m; Z-axis momentum hardest to dump (field within 30° of Z 55 % of the day) |
| `chapters/14_drag_lifetime.md` | ≈ 6 100 | NRLMSIS 2.1 lifetimes from 505.8 km: 24.09 / 4.70 / 2.12 yr (F70/140/200), 9.91 yr on the SWPC forecast, 2.37 yr with S5's B = 21; drag make-up 7.50 m/s (median) / 10.65 m/s (upper quartile) over 2 yr vs 15.1 budgeted; May 2024 storm density × 2.83, 6.55 km along-track in 24 h; disposal 513 × 390 km from Aug 2028: 5.00 / 5.19 / 5.81 yr (median / low quartile / weak Cycle 26) |
| `chapters/15_meteoroids_debris.md` | ≈ 5 200 | Grün + NASA-90 screening, Cour-Palais BLE: PNP 0.938 (1.5 mm), 0.965 (1.88 mm), 0.983 (2.5 mm) over 2 yr; 3.11 mm for 0.99; ram face 61 % of risk; P(debris ≥ 1 mm) 0.0151 |
| `chapters/16_environment_specification_operations.md` | ≈ 5 300 | Space-weather response table; synthetic one-week SEU capture: SAA 2.29 % of time holds 34 % of upsets (z = 13.1 vs 0.6 for the simulator's uniform rate); memory-error FDIR chain 37.7 scrubs/day (52 %) at the worst-week rate |
| `chapters/00_front_matter.md` | ≈ 1 700 | Title page, preface, using the book with the C2O tools, conventions |
| `chapters/91_appendix_a_constants.md` … `97_appendix_g_findings_register.md` | ≈ 9 800 | A constants; B derivations; C tool validation cases (9 benchmarks open); D environment specification (generated); E glossary; F open data; G findings register |
| `chapters/99_back_matter.md` | ≈ 1 700 | About, Licence, Acknowledgement of generative AI, Colophon (modelled on O1) |

### Scripts (all run 2026-12-01)

`ch13_orbitlib.py` (shared: SGP4 track, WGS-84, own IGRF-14 synthesis, simulator dipole, NOMINAL frame, GFZ/SWPC
readers), `ch13_igrf14_coeffs.py` (data, from the NOAA coefficient file), `ch13_igrf_vs_dipole.py`,
`ch13_mtq_authority.py`, `ch13_problems.py`, `ch14_lifetime.py` (density cache `ch14_density_table.npz`),
`ch14_disposal.py`, `ch14_storm_drag.py`, `ch14_problems.py`, `ch15_mmod.py`, `ch15_problems.py`,
`ch16_swx_attribution.py`, `ch16_problems.py`, `ch16_spec_table.py` (writes Appendix D and the Figure 16.1 data),
`ch91_constants.py` (Appendices A and B values). Data used from `analysis/data/` (cached by Chapter 1): GFZ Kp/ap/F10.7
file, SWPC predicted solar cycle JSON.

Number logs: `NUMBERS_ch13.md`, `NUMBERS_ch14.md`, `NUMBERS_ch15.md` (tables generated from the JSON outputs by a
one-off generator run in this pass; rows R14.60 and R15.T1.88 appended after the final runs), `NUMBERS_ch16.md`.
New sources: `SOURCES_ch14.md` (ISED-SMSE-009-26 fetched; US-FCC-22-74 from L1/L2 verification;
EOSAT1_SERIES_BASELINE), `SOURCES_ch15.md` (NASA-MMOD-HB fetched and read; SPENVIS-ECSS-MET and SPENVIS-METDEB
fetched). Two web searches and five page fetches used in total.

Figures (200 dpi, `figures/out/`, scripts in `figures/scripts/`, style `tools/c2o_core` plotting):
fig_d3_13_1_igrf_vs_dipole, fig_d3_13_2_direction_error, fig_d3_13_3_mtq, fig_d3_14_1_decay,
fig_d3_14_2_lifetime_alt, fig_d3_14_3_storm, fig_d3_15_1_flux, fig_d3_15_2_faces, fig_d3_15_3_png,
fig_d3_16_1_trace, fig_d3_16_2_swx_timeline, fig_d3_16_3_attribution.

### Independent checks run

- Ch 13: own IGRF vs ppigrf (0.11 nT); −∇V vs B (< 10⁻⁶ nT); div B; degree-1 vs closed-form dipole (ratio 2);
  residual torque vs aocs.yaml comment and bound; MTQ torque at 30 µT vs aocs.yaml.
- Ch 14: CIRA-72 method reproduces prop.yaml (4.955 vs 5.0 yr; disposal 1.46/4.17 vs 1.5/4.2 yr); eccentric
  integrator at e = 0 vs circular (4.951 vs 4.955 yr); closed form +6.7 %; NRLMSIS 2.1 vs NRLMSISE-00 (0.894);
  LTAN-orbit average vs global mean over four seasons (0.949); along-track error closed form vs numerical.
- Ch 15: Earth-shielding sphere average vs closed form; Cour-Palais t/d = 3.2 vs handbook t/d = 3; ESA-SER2025
  particle-in-a-box vs NASA-90 (factor 1.74); t^-2.4 scaling.
- Ch 16: Poisson counts vs integrated rates; null case (uniform rate) shows no location signal; FDIR replay ratio.

### Design-review findings: final register (Appendix G)

Final identifiers D3-DR-01 … D3-DR-15 in chapter order. Mapping from provisional numbers:
01 ← 01 (Ch 1), 02 ← 21 (Ch 6), 03 ← 22 (Ch 7), 04 ← 23 (Ch 7), 05 ← 24 (Ch 8), 06 ← 40 (Ch 9), 07 ← 41 (Ch 9),
08 ← 50 (Ch 10), 09 ← 60 (Ch 11), 10 ← 61 (Ch 13, simulator field sign and B0), 11 ← 62 (Ch 13, aero density),
12 ← 64 (Ch 14, disposal perigee meets the 5-yr rule only on the median forecast), 13 ← 63 (Ch 14, prop.yaml NRLMSIS
cross-checks not reproducible), 14 ← 65 (Ch 15, small-debris collision probability vs ISED D6), 15 ← 66 (Ch 16,
memory-error FDIR chain). Chapters 13–16 use the final numbers; Chapters 1–11 still print their provisional numbers
(outside this agent's write permission) — the editor should apply the mapping.

### Plan deviations

- Ch 13: an own IGRF-14 implementation (`ch13_orbitlib.py`) is used, checked against ppigrf; no IRBEM needed.
  Problem on "500 nT storm perturbation" kept as an assumption, now supported by the ECSS electrojet statement that
  Chapter 2 cites.
- Ch 14: lifetimes start from the WGS-84 mean altitude 505.8 km and from 513 km side by side; Cycle 26 analogue
  (Cycle 24 shifted +22 yr) is an assumption; a 250 sfu sensitivity added for D3-DR-01. Figure 14.3 uses the May 2024
  storm. CelesTrak was unreachable (proxy); GFZ indices used throughout.
- Ch 15: ORDEM/MASTER not available; flux from the analytic Grün (ECSS) and NASA-90 (SPENVIS) models as screening
  tools, stated as such. Figure 15.1 shows NASA-90 debris vs Grün meteoroids instead of ORDEM vs MASTER; Figure 15.2
  shows perforations per face instead of impact directions. Directional model (horizontal, ±90° about ram) is an
  assumption. Wall material properties (6061-T6 BHN 95, Ct 5.1 km/s) are assumptions.
- Ch 16: simulator capture replaced by a synthetic Poisson capture built from the Chapter 7 rate (the simulator cannot
  produce position-dependent upsets, X-6). Appendix D generated by `ch16_spec_table.py`: 18 lines read from script
  outputs, 24 quoted from chapter text where no JSON key was readable.
- Appendix G (findings register) added; PLAN lists appendices A–F only. Appendix B is about 1 800 words (plan
  3 500).
- Figure file names use the PLAN's lowercase `fig_d3_…` (c2o_core's strict name check is uppercase-only; saved with
  `strict=False`).

### Observations for the editor (not findings)

- `obdh_basic.py` names the scrub command `OBDH_MEMORY_SCRUB` (func 60) while `tc_catalog.yaml` and `s19_rules.yaml`
  use `OBC_MEMORY_SCRUB` (func 51) — noted inside D3-DR-15.
- Ch 9 text says Chapter 2 explains the 513 / 505.8 km difference; it is Chapter 1 (§1.1.2).
- aocs.yaml gravity-gradient comment uses 3μ/R³·ΔI (4.5 × 10⁻⁷ N·m); the standard form 3μ/(2r³)ΔI sin 2θ gives
  2.2 × 10⁻⁷ N·m at 45°.
- X-9 is supported by D3-DR-11; X-6 by D3-DR-03 and the Chapter 16 attribution exercise.

### Open items

- Nine validation benchmarks open (Appendix C §C.7): SPENVIS trapped and SHIELDOSE-2, CRÈME/OMERE SEE rate, OMERE
  solar cells, WMM2025 test values, decay hindcast, DRAMA, ORDEM and MASTER sample cases.
- ISED's lower size bound for "small debris" (D3-DR-14) needs L1's interpretation.
- The disposal result (D3-DR-12) must be rerun after S5's drag-area ruling.

## From `analysis/CHANGES_ch14.md` (Chapter 14)

## Changes — Chapter 14

See `analysis/CHANGES_ch13.md`, which logs the single drafting pass for Chapters 13–16, the appendices and the front and back matter (2026-12-01): files, scripts, checks, the final findings register and plan deviations.

## From `analysis/CHANGES_ch15.md` (Chapter 15)

## Changes — Chapter 15

See `analysis/CHANGES_ch13.md`, which logs the single drafting pass for Chapters 13–16, the appendices and the front and back matter (2026-12-01): files, scripts, checks, the final findings register and plan deviations.

## From `analysis/CHANGES_ch16.md` (Chapter 16)

## Changes — Chapter 16

See `analysis/CHANGES_ch13.md`, which logs the single drafting pass for Chapters 13–16, the appendices and the front and back matter (2026-12-01): files, scripts, checks, the final findings register and plan deviations.
