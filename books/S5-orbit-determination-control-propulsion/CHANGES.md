# S5 — Changes

## 2026-12-15 — Review against the GenCube research and the owner rulings of 15 December

Findings of `15c_books_S5_S6_S7_S8.md` (S5 rows) applied. English only: no French copy of this volume exists.

- **Legal notice (S5-05).** Series notice added to `00_front_matter.md` between the `legal-notice:v1` markers, under `# Notice`; one-sentence pointers at the head of §13.7, §15.1 and §11.5.1 and in §14.8.1 and §6.2.4.
- **ISED decision (S5-06, S5-07, S5-08, S5-09).** §15.1: new Table 15.1 of the decisions that touch orbit and propulsion design, after L1 Table 12.2 (D1, D4–D11, D13–D16, D18, D19), with D15 marked to be confirmed against the decision text. D11 now cited as the Canadian 90 % requirement in §15.1, §15.3.3 and the summary. §15.4: paragraph on what D15 means for a drag sail alone (admissible on altitude grounds only at or below a 600 km apogee; CanX-7's orbit would need propulsion or a waiver). §11.5.1 (new): what the licence asks of conjunction assessment. Tables 15.1–15.5 renumbered 15.2–15.6 in the chapter, `NUMBERS.md` and `analysis/NUMBERS_ch15.md`.
- **Controlled goods and export (S5-02, S5-04).** Table 13.4: the screening column split into Controlled Goods registration and export permit; both electric thrusters "not confirmed". §13.7, §14.8.1, §14.9 and the chapter summaries no longer rest the electric thrusters' status on the US Munitions List threshold; the two open questions (domestic schedule sub-entries of item 5504; Guide entries 1-9.A.4 to 1-9.A.11) are named with a to-be-confirmed marker. The public-domain sentence is reworded as the screening's reading, not confirmed for the domestic schedule. Table D.4 carries the status row.
- **Supply range (S5-01), new finding S5-DR-20.** §14.8.5 and Appendix F: the unit's published 12–28 V against the 24.0–33.6 V bus; with the 45 % arm interlock the bus is at 28.3 V or more whenever the thruster may be armed. Options as text; configuration unchanged (owner ruling). Table D.4 row added.
- **Command set (S5-03).** Sentence in §14.8.1 and row in Table D.4.
- **Interface classes (S5-13, S5-12), new §14.10 and Table 14.5.** Supply class, data interface and launch-hazard class of purchased propulsion units, from public product sheets; the FEEP comparison now names its supply and data interface.
- **GNSS receivers (S5-10).** §6.2.4: the entries a team checks and the seller's side for an EU-made receiver, with a to-be-confirmed marker.
- **Launch provider's pressure-vessel definition (S5-14).** One sentence in §16.2, marked to be confirmed against the issue of the guide in force.
- **Battery class (S5-17).** Table D.4: the product class is to be confirmed against the maker's datasheet; value unchanged.
- **Extension X4 (S5-18).** Detail section rewritten for the iodine baseline; former module kept as a labelled paragraph.
- **Wet mass (S5-19).** Chapter 8 and `analysis/ch08_bstar.py` now use 12.378 kg (result 7.2 cm², unchanged; script rerun). Chapter 5's Worked example 5.1 keeps 12.40 kg and says so: recomputing would move every geometry-based figure of S5-DR-04 by 0.18 %, and is left for the owner.
- **Appendix F.** S5-DR-20 added. Six register rows (S5-DR-14 re-scoped to S5-DR-19) that an earlier pass had left inside Table F.1 were moved to Table F.2, where the re-scoped S5-DR-14 replaces the former-module row; Table F.1 gained the S5-DR-14 mapping row. Front matter count of findings corrected to twenty.
- **Not changed.** S5-11, S5-15, S5-16 (fine). S5-20: the 366.0 mm rail length is the settled value, so the bus dimensions stand. The second, buildable example is not mentioned in this volume. `sim/` untouched.
- **To be confirmed (markers in the text).** D15 wording and the waiver decision (SMSE-009-26); Guide entries 1-9.A.4 to 1-9.A.11 and 1-7.A.5, Group 6; schedule guidance for item 5504; public-domain release under the domestic schedule; SpaceX guide §5.5 in the issue in force; current ThrustMe datasheet (input range, absolute maximum); current NANO R3 supply option; BPX capacity.

## 2026-12-04 — Iodine propulsion baseline (revision pass)

EOSAT-1 moved from the LMP-103S (ADN) monopropellant blowdown module to an NPT30-I2-class iodine gridded-ion
thruster (`docs/compliance/EOSAT1_IODINE_BASELINE.md`; `prop.yaml` after commit 5cc6af0). This pass brings S5 onto
the new baseline and keeps chemical propulsion as teaching, with the former module as a labelled worked example.

- **Scripts.** `analysis/ch09_common.py` now holds the former module's values explicitly (FORMER_MONOPROP, copied
  from `prop.yaml` at 300f32c) and iodine helpers (`iodine()`, arc half-angle, arc efficiencies). Every script that
  read a retired key (note §11.6: 00_baseline_check, ch01_baseline, ch09_common, ch09_execution_error,
  ch09_finite_burn, ch09_impulsive, ch10_budget, ch11_cam_sizing, ch11_problems, ch12_nozzle, ch12_problems,
  ch12_rocket_eq, ch13_blowdown, ch13_interfaces, ch15_disposal, ch16_pressure_levels, ch16_verification_matrix)
  now runs: former values from FORMER_MONOPROP, iodine values from `prop.yaml`. Also retargeted: ch01_problems,
  ch04_problems, ch08_problems, ch09_problems, ch10_deadband, ch10_problems, ch10_sensitivity,
  ch11_commitment_point, ch14_ep_sizing (new block E8), ch14_problems, ch15_problems, ch16_problems,
  review_independent_checks (new checks 19a–c). The catalyst-bed node values (50 J/K, 0.0417 W/K) are held in
  ch13_interfaces from `tcs.yaml` at 300f32c. All rerun on 2026-12-04; former-baseline outputs reproduce the
  3 December values exactly (ch13, ch15 lifetimes, ch12 nozzle unchanged).
- **Figures rerun/changed:** 9.2 (iodine arcs), 9.3 (iodine activity timeline), 10.1 (low-thrust waterfall),
  10.2 (now arcs against drag factor), 12.1, 12.2, 13.1/13.2 (labelled former), 14.1 (EOSAT-1 point), 15.1,
  16.2 (iodine test flow); all ch9–16 figure scripts run.
- **Chapters.** Ch 9: arcs of 20 min (0.0776 m/s, 76°), arc efficiencies 0.928/0.964 verified by integration,
  disposal as 459 arcs over 30.1 days with the burn centre tracking the apogee (35.60 m/s), former six-burn
  disposal kept as Worked example 9.4, execution errors per arc, block calibration, new interlocks and activity
  timeline. Ch 10: low-thrust budget (65.76 m/s), capability 354/336.3/326.9 m/s, budget against the ratings
  (814 N s, 283 h, 848 cycles), iodine check at 213 mg/arc, new break-even and S5-DR-04 options; former budget as
  comparison. Ch 11: CAM as arcs, commitment-point chain with warm-up and half the arc. Ch 12: iodine exhaust
  velocity, capability and total impulse; nozzle and pulse sections on the former module; iodine in Table 12.2.
  Ch 13: §13.6 relabelled as the former module's worked design; trade with the NPT30-I2 and a controlled-goods
  column; new §13.7 on why the baseline changed (pointing to L1 Chapter 8). Ch 14: new §14.8 on EOSAT-1's iodine
  thruster (unit and export threshold, operating point and efficiency, storage and sublimation, warm-up, plume,
  power per arc, module temperature, life, packaging); FEEP kept as §14.9 comparison. Ch 15: campaign disposal,
  campaign reliability, iodine passivation; former tank passivation kept as a closed finding. Ch 16: reservoir
  not a pressure vessel; former pressurised-hardware example kept; life test to 1270 cycles; inhibits, handling,
  range safety, FDIR (S19 8001–8006), handover and a 19-row matrix generated from `prop.yaml`. Ch 1, 3, 4, 5, 7,
  8 and front matter: baseline statements and problems. Appendices A, B (new B.5a arc efficiency), C, D (new
  Tables D.4, D.4a, D.5), E, F.
- **Findings.** Closed: S5-DR-08, -10, -11, -13 (kept as worked findings). Re-scoped: S5-DR-14 (inhibit
  independence of the iodine unit), S5-DR-04 (closes on propellant, needs ~1450 cycles), S5-DR-12 (cheap fix with
  iodine). New: S5-DR-15 (cycle reserve 500 < 505), S5-DR-16 (848 starts against 109 qualified; 1270-cycle life
  test), S5-DR-17 (retrograde arcs need velocity tracking; INERTIAL gives 0.931), S5-DR-18 (module 50.6 °C
  against +50 °C), S5-DR-19 (CAM commitment point: one orbit in the note, 1–11 min in this chain).
- **Differences from the design note, for the author.** Capability after residual and start-up losses 326.9 m/s
  (note 328: the note removes the residual from the initial mass). Sunlit arc 232° at eclipse fraction 0.356
  (note 229°). Cycle reserve basis 505 (note and `prop.yaml` 500). S19 rule 8003 switches the heater off above
  110 °C only (note §11.2 says it does so at the end of every arc). The paper gives 800–1300 V across the grids
  (note 900–1300 V). The thrust-vector accuracy "< 1°" of note §2.1 is not in the brochure or the satsearch
  listing read today; X4 takes 1° (3σ) pending the supplier. The geometric B of S5-DR-04 stays on 12.40 kg
  (the iodine wet mass would lower it 0.2 %, inside the rounding of 21.3 kg/m²).
- **Sources added/updated:** RAFALSKYI-2021 (full author list, issue, DOI, PMC, values), THRUSTME-NPT30,
  SATSEARCH-NPT30, RSC-IODINE, CGP-REVIEW, EOSAT1-IODINE; all fetched 2026-12-04.
- Not revised: REVIEW.md and `analysis/review_tools/` (records of the 3 December review, left as written);
  `analysis/CHANGES_chNN.md`, `EXTENSIONS_chNN.md` (drafting logs).

## 2026-12-03 — Editorial review and integration (independent reviewer)

- Reran all 113 analysis and figure runs from a clean shell: all pass, outputs deterministic. Two figure scripts that
  wrote to a system temporary directory now write inside `analysis/`. Review tooling and logs in `analysis/review_tools/`;
  independent recomputations (25, all within 0.1 %) in `analysis/review_independent_checks.py`.
- Numbers: 3 830 decimal numbers searched against the script outputs, 3 771 traced and the rest checked by hand; 85-number
  stratified sample and all summary numbers traced. Fixed: Ch 8 quadratic along-track law (126.3 → 126.8 km, script used
  R_E + 513 km), Ch 14 spiral altitude (442.8/442.7 km), Ch 10 S5-DR-04 shortfall (43.7–44.8 m/s), Appendix B Pc agreement
  (ten figures).
- Technical: Ch 5 closed-form lifetime sign error corrected and derivation step added; Appendix B J₂ disturbing-function
  sign statement corrected and Lagrange step added; Ch 11 TraCSS paraphrase tightened; front and back matter claims
  corrected.
- Structure: figures renumbered in order of first reference in Ch 2–5 (files and scripts renamed), Tables and Worked
  examples 2.1/2.2 swapped; Figure 3.2 and Figure 14.2, drawn but missing from the text, inserted; worked-example headings
  and problem/answer format harmonised across chapters.
- Findings: provisional IDs replaced by S5-DR-01 to S5-DR-14 throughout; register and text agree.
- Merged `analysis/NUMBERS_ch*`, `SOURCES_ch*`, `EXTENSIONS_ch*` and `CHANGES_ch*` into the volume files; PLAN.md given
  an "As written" section; two dead source URLs replaced; eight sources re-verified; no citation removed.
- House style: 15 hits rewritten (announced counts, label-colon, reversal frames, closers, stock words).
- Details and open items: `REVIEW.md`.

## 2026-12-01 — Research plan (pass 1)

- Read the drafting brief, the series README, O1 front and back matter, D1 Ch 7 and Ch 12, O1 Ch 9 and
  Ch 19, O3's chapter list, the EOSAT-1 configuration (`orbit.yaml`, `subsystems/prop.yaml`,
  `subsystems/aocs.yaml`, `geometry.yaml`, `eps.yaml` array drive, `planning/activity_types.yaml`,
  `manual/07_orbit_ops.md`), the simulator's orbit, GPS and propulsion code, and O1's NUMBER_LOG.
- Wrote `PLAN.md` (16 chapters in five parts, five appendices, ~120 000 words, interfaces with all other
  volumes, eight open questions), `SOURCES.md` (51 references verified on 2026-12-01, plus a list of
  wanted sources not yet verified because the session's web-search allowance ran out), `TOOLS.md`
  (simulator modules used; proposed `tools/orbitdyn`, `tools/odkit`, `tools/deltav`, shared
  `tools/lifetime`; conjunction Pc reused from Orrery), `EOSAT1_EXTENSIONS.md` (X1–X7).
- Wrote and ran `analysis/00_baseline_check.py`; results in `NUMBERS.md` (H1–H6) and
  `analysis/baseline_out.json`. All six headline numbers reproduce the configuration's own figures and pass
  an independent check (SGP4 node drift, blowdown integration, numerical drag and two-body integrations,
  small-burn linearisation).
- Found and recorded for the editor: the configured drag area (0.07 m², B = 77.9 kg/m²) is below the bus's
  own ram face and far below the orbit-mean area with Sun-tracking wings (≈ 0.265 m²), which would raise
  drag make-up to ≈ 27.6 m/s per year; EOSAT-1's thruster matches no catalogue LMP-103S unit; MEOP is
  undefined (22 or 24 bar).
- No chapters written. Nothing outside this folder was changed.

---

<!-- merged-per-chapter -->
## Drafting passes by chapter, 1 December 2026 (merged 3 December 2026)

Appended by the editorial review from `analysis/CHANGES_ch01.md` to `CHANGES_ch16.md`. Provisional finding numbers in these logs were replaced in the chapters by the final numbers of Appendix F (Table F.1).

<!-- from analysis/CHANGES_ch01.md -->
### S5 Chapter 1 — drafting log

#### 2026-12-01 — first draft (agent S5a, chapters 1–4)

- Wrote `chapters/01_orbit_engineers_job.md` (about 6 300 words): outcomes, §1.1–1.5 as PLAN.md, worked examples
  1.1 (orbit from the TLE) and 1.2 (capability bounds), Tables 1.1–1.3, Figures 1.1–1.2, 8 problems with answers.
- Scripts: `analysis/ch02_astro.py` (shared library), `analysis/ch01_baseline.py`, `analysis/ch01_problems.py`;
  figures `fig_s5_01_1_lifecycle.py`, `fig_s5_01_2_groundtrack.py` with the shared helper
  `figures/scripts/s5_fig_ch01_04_common.py`. Numbers in `NUMBERS_ch01.md`.
- New source `[ECSS-M-10]` in `SOURCES_ch01.md` (phases and reviews verified in the fetched ECSS-M-ST-10C text).
- File slug chosen: `01_orbit_engineers_job.md` (PLAN.md gives titles, not slugs).

##### Deviations from PLAN.md
- Problems: 8 instead of 6 (added capability with 0.5 kg and burn times, so that most problems have numerical answers).
- The plan states the simulator's LLA uses "a spherical 6371 km Earth". It uses the WGS-84 flattening on a 6371 km
  equatorial radius (`smo_common/orbit/propagator.py _eci_to_lla`). Reproducing orbit.yaml's "513 km (503–530)"
  confirms this; the chapter states it. The Ch 2 problem on the spherical LLA was adjusted accordingly.

##### Design-review finding
- **S5-DR-01 (provisional)**: the drag line's design density (6.45 × 10⁻¹³ kg/m³) is quoted "at 513 km", which is the
  simulator-convention altitude; the WGS-84 mean altitude is 505.8 km. Density there is 1.118× higher (NRLMSIS 2.1
  scale height 64.7 km at F10.7 = 140), drag make-up 8.45 instead of 7.56 m/s per year, +2.07 m/s on the 2-year
  requirement with margins, which removes the +1.6 m/s blowdown margin. Options in §1.4.1; to be closed in Ch 5/10.

##### Observations for other owners (no change made)
- `tools/c2o_core/VALIDATION.md` §3 and `tests/test_orbit.py` treat 513 km as a WGS-84 mean geodetic altitude
  (a = 6880.6 km, i_SSO 97.411°). The simulator's 513 km is 7.1 km above the WGS-84 mean (505.8 km), so a = 6873.6 km
  on that reading; for the c2o_core maintainer.
- The manual `07_orbit_ops.md` quotes a = 6873.7 km, a third value beside 6871.9 (Kepler) and 6868.9 (Brouwer); it is
  close to the mean geocentric distance (6873.4 km).

<!-- from analysis/CHANGES_ch02.md -->
### S5 Chapter 2 — drafting log

#### 2026-12-01 — first draft (agent S5a)

- Wrote `chapters/02_two_body_frames_time.md` (about 5 600 words): §2.1–2.5 as PLAN.md plus §2.1.3 (elements to
  state), §2.3.4 (frame/time table for EOSAT-1 products) and §2.4.3 (time-tag accuracy); worked examples 2.1 (T-0
  state in TEME, ITRF, geodetic, checked against astropy to 12.5 m) and 2.2 (osculating vs mean a); Tables 2.1–2.2;
  Figures 2.1–2.3; 8 problems with answers.
- Scripts: `ch02_astro.py`, `ch02_frames_time.py`, `ch02_osculating_vs_mean.py`, `ch02_problems.py`; figures
  `fig_s5_02_1_frames.py`, `fig_s5_02_2_osculating.py`, `fig_s5_02_3_timescales.py`. Numbers in `NUMBERS_ch02.md`.
- New source `[IERS-BULC]` in `SOURCES_ch02.md`.
- Analysis scripts are named `chNN_<topic>.py` as the drafting instructions require, not `02_frames_time.py` as in
  PLAN.md.

##### Deviations from PLAN.md
- Problem 2.5: the plan's "spherical LLA differs from WGS 84 by up to about 14 km" is true for a true 6371 km sphere
  (+7.1 km at the equator, −14.2 km at the pole); the simulator's convention differs by a nearly constant 7.1 km. The
  problem asks for both.
- Worked example 2.1 compares with the simulator's convention as re-implemented from its description, not by
  importing `smo_common` (GPL boundary of TOOL_MAP §1.8).

##### Observation for S6/S7 (no change made)
- `mission.yaml` labels the CUC epoch "J2000.0 = 2000-01-01T12:00:00 UTC". J2000.0 is 12:00:00 TT = 11:58:55.816 UTC;
  software assuming one and receiving the other is off by 64.184 s (489 km along-track). Stated in §2.4.2.

<!-- from analysis/CHANGES_ch03.md -->
### S5 Chapter 3 — drafting log

#### 2026-12-01 — first draft (agent S5a)

- Wrote `chapters/03_perturbations.md` (about 5 900 words): §3.1–3.6 as PLAN.md; worked examples 3.1 (J₂ rates and
  the J₄ correction, six routes), 3.2 (acceleration ladder), 3.3 (position error from each omitted force);
  Tables 3.1–3.3; Figures 3.1–3.3; 8 problems with answers.
- Scripts: `ch03_forces.py` (Cowell propagator standing in for tools/orbitdyn), `ch03_density.py` (NRLMSIS 2.1 via
  pymsis), `ch03_j2_rates.py`, `ch03_magnitude_ladder.py`, `ch03_force_model_errors.py`, `ch03_problems.py`;
  figures `fig_s5_03_1_ladder.py`, `fig_s5_03_2_drifts.py`, `fig_s5_03_3_rsw_gauss.py`. Numbers in `NUMBERS_ch03.md`.
- Corrected during checking: the sign of the closed-form J₄ node term (now derived by Lagrange's equation in the text,
  agreeing with Cowell to 0.04 %); a draft statement that atmospheric co-rotation changes the relative speed by less
  than 0.3 % (it is 0.85 % for EOSAT-1's retrograde orbit, 1.7 % in drag force).

##### Deviations from PLAN.md
- Worked example (a) plan text "0.987 °/day with Kepler a … difference explained by J₄ and Brouwer a": confirmed and
  extended to six routes; the J₂² remainder (−0.0009 °/day) is identified as well.
- Worked example (b) plan values: J₂ ≈ 1e-2 (now 1.6e-2 RMS, 2.3e-2 max), SRP 1.9e-7 (1.87e-7), Sun and Moon "of order
  1e-6" (4.7e-7 and 8.2e-7 maxima).
- Figure 3.2 plots node drift and inclination change instead of node and perigee drift: with e ≈ 0.001 the perigee
  is ill-defined; the eccentricity vector is shown in Figure 4.5 instead.
- Problem "Encke versus Cowell step count" replaced by the along-track effect of a 20 % density error (Problem 3.7),
  which the chapter's analysis supports numerically.
- Tesseral harmonics are described but not modelled (the stand-in propagator has zonal terms only); tools/orbitdyn
  should add them (TOOLS.md specifies degree 8).
- μ_Sun and μ_Moon are standard values (IAU 2015 nominal, DE430) used without a separate SOURCES entry; recorded as
  an assumption in NUMBERS_ch03.md. The editor may wish to add a constants source in Appendix A.

<!-- from analysis/CHANGES_ch04.md -->
### S5 Chapter 4 — drafting log

#### 2026-12-01 — first draft (agent S5a)

- Wrote `chapters/04_orbit_design_eo.md` (about 6 900 words): §4.1–4.5 as PLAN.md; worked examples 4.1 (SSO
  inclination, five routes), 4.2 (β and eclipse with c2o_core), 4.3 (solar and lunar inclination drift), 4.4 (repeat
  ground tracks), 4.5 (frozen eccentricity), 4.6 (coverage of the target regions); Tables 4.1–4.4; Figures 4.1–4.5;
  8 problems with answers.
- Scripts: `ch04_sso.py`, `ch04_third_body_inclination.py`, `ch04_frozen.py`, `ch04_beta_eclipse.py`,
  `ch04_rgt_search.py`, `ch04_injection.py`, `ch04_coverage.py`, `ch04_problems.py`; figures `fig_s5_04_1_sso.py` to
  `fig_s5_04_5_frozen.py`. Numbers in `NUMBERS_ch04.md`. tools/c2o_core is used for β, eclipse, LTAN and the SSO
  formula.

##### Deviations from PLAN.md
- Plan example (a) quotes "LTAN drift over the 2-year mission −0.15 min/yr (H1d)". The SGP4 secular rate gives
  −0.19 min/yr; the 60-day fit of H1d gives −0.15. Both are shown as negligible next to the third-body drift
  (S5-DR-02), which the plan does not mention.
- Plan example (b) "a 16-day cycle": the nearest repeat is 198 revolutions in 13 days (Δa −0.19 km, 0.10 m/s); the
  search covers all cycles up to 30 days.
- Plan example (c) eclipse 33.2–35.2 min: reproduced as 33.5–34.8 min (conical, circular at a); the difference from
  NUMBER_LOG is explained by the simulator's propagated, height-varying orbit.
- Added Figure 4.5 (eccentricity vector) and worked example 4.6 (coverage), not in the plan.
- Plan Problem "Revisit of a 20 km swath at 45°": answered as 92.9 days (mean, daylit passes only).

##### Design-review findings
- **S5-DR-02 (provisional)**: solar and lunar gravity lower EOSAT-1's inclination by 0.047–0.051° per year (Cowell
  60 d −0.0505 °/yr; analytic annual Sun + 60-d Moon −0.0465 °/yr; Sun term confirmed to 0.7 % by two routes). The
  LTAN drifts −18 to −20 min over the 2-year active phase. orbit.yaml and manual 07 claim < 0.5 min (J₂/J₄ only); the
  SGP4-based simulator cannot show the effect. Options in §4.1.3: accept and document (recommended, with a third-body
  option for the simulator); inclination bias +0.046° at injection; in-orbit correction 12.4 m/s (not affordable).
- **S5-DR-03 (provisional)**: EOSAT-1 can change altitude but not inclination; a ±0.1° rideshare dispersion
  (assumption, V2 to confirm) drifts the LTAN ±19.4 min/yr, and the 3.0 m/s SMA/LTAN line offsets only 0.021°.
  Proposed: an injection requirement of 0.008° to 0.085° above 97.39° for ±15 min LTAN over two years.

##### Observations for other owners (no change made)
- Manual 07 §2.2 says the ground track "repeats approximately every 5 days" with a 525 km grid; after 5 days the
  track is 398 km from its start. The orbit is close to a 13-day repeat (track within 18.7 km after 13 days).
- The planner's `revisit_days` values (3–10 days) are minimum spacings between captures; with a 273 km nadir swath a
  mid-latitude point is imaged on average every 6.5 days, so the 3- and 5-day values are never the binding limit.
  P1 owns any coverage requirement.
- The eccentricity vector is near-frozen (circle radius = TLE e about e_f = 0.00108); worth recording in orbit.yaml.

<!-- from analysis/CHANGES_ch05.md -->
### S5 Chapter 5 — changes log

#### 2026-12-01 — drafting pass (chapters 5–8 agent)

- Wrote `chapters/05_drag_and_lifetime.md` (about 6350 words): thermosphere drivers, density models,
  ballistic coefficient from geometry, circular and eccentric decay, Monte Carlo lifetime band, along-track
  error from density error; three worked examples; 8 problems with answers.
- Scripts: `ch05_lifetime.py`, `ch05_density.py`, `ch05_projected_area.py`, `ch05_lifetime_band.py`,
  `ch05_density_error_alongtrack.py`, `ch05_problems.py`. Figures 5.1–5.4 (`fig_s5_05_1_density.py`,
  `fig_s5_05_2_decay.py`, `fig_s5_05_3_area.py`, `fig_s5_05_4_band.py`). Numbers in `NUMBERS_ch05.md`.
- Density: NRLMSIS 2.1 via pymsis (run locally, nothing vendored) and the MIT spacecdf-common global-mean
  table; the configuration's CIRA-72-based exponential table is carried in the script only to reproduce
  `prop.yaml` (not reprinted in the book; source listed as closed further reading).
- **Design-review finding S5-DR-51 (provisional).** Configured drag area 0.070 m² (B 77.9 kg/m²) is below the
  bus ram face 0.0827 m²; Sun-tracking wings give 0.265 m², B 21.3 kg/m², drag make-up 27.65 m/s per year,
  natural lifetime about 3.3 yr. Options (a)–(d) in §5.3.2. **Duplicates S5-DR-31 of Chapter 10** (budget side)
  and relates to S5-DR-01 of Chapter 1 (altitude of the design density); the renumbering agent should merge
  S5-DR-51 into S5-DR-31 or keep both with cross-references.
- **Discrepancy for the editor (not a DR).** `prop.yaml`'s NRLMSIS cross-check (4.7 yr at F10.7 = 140; 33 yr
  sustained F10.7 = 70) could not be reproduced: this book gets 5.45 and 29.2 yr with the same model family
  (global mean, Ap 12); the densities agree with an independent pymsis run to 3 %. The book quotes its own
  values. The configuration comment should state its Ap, averaging and stop altitude, or be updated.
- Plan deviations: script names follow the drafting instruction (`chNN_<topic>.py`) instead of PLAN's
  `05_<topic>.py`; tools/lifetime does not exist, so the integrators live in the scripts. PLAN's example (b)
  is presented as a finding instead of "after the author's ruling", since Q1 is open; the configured B stays
  the book's working value.
- No new references; no new extensions. Nothing outside the named files was changed.

<!-- from analysis/CHANGES_ch06.md -->
### S5 Chapter 6 — changes log

#### 2026-12-01 — drafting pass (chapters 5–8 agent)

- Wrote `chapters/06_od_measurements.md` (about 5800 words): measurement models and partials (GNSS PVT and
  pseudorange, range, range-rate, angles), UERE budget, GNSS geometry from orbit, receivers and operating
  constraints, ranging and Doppler, media, TLE as a priori, EOSAT-1's measurement set; two worked examples;
  8 problems with answers.
- Scripts: `ch06_gps_error_budget.py`, `ch06_tracking_geometry.py` (imports the simulator's
  `OrbitPropagator.contact_windows` and reproduces O1's 103 passes / 48 h), `ch06_problems.py`.
  Figures 6.1 (`fig_s5_06_1_pdop.py`) and 6.2 (`fig_s5_06_2_tracking.py`). Numbers in `NUMBERS_ch06.md`.
- Read [GPS-SPS-PS] Tables 3.4-1 and 3.4-2 (WebFetch, 2026-12-01): SIS URE 7.0 m 95 % (all AOD, global),
  3.8 m (zero AOD), 9.7 m (any AOD); URRE 0.006 m/s 95 %. Position standards (Table 3.8-3) not used.
  Read [TraCSS-OMM] (2026-12-01): its wording is "not recommended for assessing mutual physical or
  electromagnetic interference" and not suitable for numerical integration; the PLAN/SOURCES summary
  "unsuitable for collision assessment" is a paraphrase that the editor may wish to tighten in SOURCES.md.
- **Design-review finding S5-DR-61 (provisional), low severity.** Simulator GPS errors are white and PDOP
  is redrawn at random each update, not from geometry; noise is 2.26× the open UERE budget (conservative).
  Options (a) keep and teach, (b) add Gauss–Markov SIS error, (c) almanac-driven PDOP. Owner: editor / S4.
- Observation: the simulator's PDOP after a fix is 1.2 ± 0.3 (σ ≈ 6 m per axis), not the 1.8 initial value
  that NUMBERS.md "supporting values" uses for 9 m; both are quoted in the chapter.
- Plan deviations: PLAN Fig 6.3 (PN code schematic) omitted (described in text); the PDOP figure uses an
  idealised Walker constellation [ASSUMPTION] instead of a committed almanac (no web budget to fetch one);
  export-control speed/altitude limits named but not quantified (no verified source; L1 owns them).
- No new references; extensions X1 and X2 used as defined. Nothing outside the named files was changed.

<!-- from analysis/CHANGES_ch07.md -->
### S5 Chapter 7 — changes log

#### 2026-12-01 — drafting pass (chapters 5–8 agent)

- Wrote `chapters/07_estimation.md` (about 6400 words): state-transition matrix, normal equations, a priori,
  consider parameters, EKF with Joseph update, SNC and DMC, the lag rule for white-acceleration filters,
  smoothing, consistency tests, covariance analysis, on-board navigation; five worked examples; 10 problems.
- Library `ch07_odlib.py` (stand-in for tools/orbitdyn + tools/odkit): J2–J4 + drag with co-rotating
  exponential atmosphere referenced to 6.45e-13 kg/m³ at the TLE orbit's mean WGS-84 geodetic altitude of
  505.8 km (series baseline), so that the orbit-mean density equals the design value (consistent with
  Ch 1's S5-DR-01); variational STM; Gauss–Newton batch with a priori. Checked: acceleration against the
  potential gradient (5e-9 m/s²), STM against finite differences (4.4e-9 relative).
- Scripts: `ch07_batch_gps.py`, `ch07_ekf_gps.py`, `ch07_range_only.py`, `ch07_burn_calibration.py`,
  `ch07_covariance.py`, `ch07_problems.py`. Figures 7.1–7.4. Numbers in `NUMBERS_ch07.md`.
- Plan deviation: PLAN example (a) asked for simulator telemetry exported and committed. A full simulator
  run was not made; instead the truth is the simulator's own orbit (SGP4 of the TLE) and the noise is the
  simulator's GPS model re-implemented exactly (aocs_basic `_publish_gps_pvt`, PDOP draw). The chapter says so.
- Findings exposed and reported in other chapters: drag on the simulator's orbit is ~1/30 of configured
  (S5-DR-81, Ch 8); formal covariance 18.5× smaller than actual for SGP4 truth (teaching point, not a DR).
- X3 now backed by analysis (see EXTENSIONS_ch07.md). With the geometric B of S5-DR-51 the 24 h X3 limit fails.
- No new references. Nothing outside the named files was changed.

<!-- from analysis/CHANGES_ch08.md -->
### S5 Chapter 8 — changes log

#### 2026-12-01 — drafting pass (chapters 5–8 agent)

- Wrote `chapters/08_orbit_products.md` (about 5700 words): SGP4 theory, TEME, WGS-72; B* and what it absorbs;
  SGP4 accuracy against a numerical orbit; TLE format, Alpha-5, OMM; differential correction and the
  simulator's burn re-fit; CCSDS ODM messages; screening ephemeris with covariance; orbit uplink;
  four worked examples; 8 problems with answers.
- Scripts: `ch08_bstar.py`, `ch08_sgp4_vs_numerical.py`, `ch08_tle_fit.py` (calls the simulator's
  `OrbitPropagator.apply_delta_v` directly), `ch08_write_oem.py` (prints an OEM excerpt; `--out` writes the
  full 72 h message, not committed), `ch08_problems.py`. Figures 8.1 and 8.2. Numbers in `NUMBERS_ch08.md`.
- **Design-review finding S5-DR-81 (provisional).** The `orbit.yaml` TLE's B* = 1.0e-5 ER⁻¹ is equivalent to
  B = 7848 kg/m²; SGP4 decays 1.45 m/day against the configuration's 37.49 m/day (×25.8). B* = 2.58e-4 would
  match. Options (a) change B*, (b) add a drag-decay term with re-fit, (c) document. Owner: author, simulator, O1.
- **Design-review finding S5-DR-82 (provisional).** `sim/tools/orbit_tools.py` uplinks the state as six
  float32 SET_PARAM commands (0x0231–0x0236) with no epoch: 0.5 m / 0.49 mm/s quantisation (≤ 63 m/day drift)
  and 7.6 km per second of execution-time error. Options (a) epoch + double precision, (b) uplink mean
  elements, (c) time-tagged execution. Owner: S7 / simulator. (Semantics of how the on-board software consumes
  the parameters were not traced; the finding is stated "as the tool stands".)
- Read [TraCSS-OMM] for Alpha-5 (letters A–Z without I and O for 10–33, numbers 100 000–339 999) and OMM fields.
- Removed an unverified "further reading" item (Spacetrack Report No. 3) to respect the brief.
- No new references; no new extensions. Nothing outside the named files was changed.

<!-- from analysis/CHANGES_ch09.md -->
### CHANGES — Chapter 9 (drafting pass, 2026-12-01)

- Wrote `chapters/09_manoeuvre_design.md` (≈7 200 words): sections 9.1–9.6 as PLAN.md, four worked examples
  (1 km raise and burn times; finite-burn loss checked by integration; out-of-plane error of the disposal; cost of a
  0.05° inclination change), Tables 9.1–9.5, Figures 9.1–9.3, verification note, summary, 9 problems with answers.
- Scripts: `ch09_common.py` (shared constants, config reader, blowdown model; also used by Ch 10–12),
  `ch09_impulsive.py`, `ch09_finite_burn.py`, `ch09_execution_error.py`, `ch09_problems.py`; results in `NUMBERS_ch09.md`.
- Figures: `fig_s5_09_1_burn_geometry`, `fig_s5_09_2_finite_burn`, `fig_s5_09_3_timeline` (scripts in figures/scripts).
- Plan deviations: script names follow the drafting instruction `chNN_<topic>.py` (PLAN lists `09_impulsive.py` etc.).
  Section 9.3 split into 9.3.1 arc losses, 9.3.2 disposal burns, 9.3.3 attitude. `tools/deltav` and `tools/orbitdyn`
  do not exist; the scripts carry their own implementations.
- Findings (not raised as DR): the six disposal burns (329–450 s) all exceed the 300 s default `abort.t_burn_max_s`;
  prop.yaml already notes the PROP_SET_LIMITS step, and the chapter states it as a procedure requirement. The apsidal drift
  of the disposal orbit (−3.60 °/day) means burns must be re-timed to the current apogee; for O1 NOM-014.
- Reconfirmed prop.yaml's 0.005 % gravity loss for a 32 s burn: it corresponds to inertially fixed thrust; velocity-tracking
  thrust has no loss in a.
- New source: [EDELBAUM-1961] (closed, further reading), see `SOURCES_ch09.md`.
- Open: σ_a = 5 m per OD solution in the calibration example is an assumption pending Ch 7's covariance analysis.

<!-- from analysis/CHANGES_ch10.md -->
### CHANGES — Chapter 10 (drafting pass, 2026-12-01)

- Wrote `chapters/10_dv_budgets_station_keeping.md` (≈5 600 words): sections 10.1–10.6, four worked examples
  (capability with the 5 g floor; ±2 km ground-track deadband; ±1 km altitude deadband; propellant check in mission order),
  Tables 10.1–10.5, Figures 10.1–10.3, 8 problems with answers.
- Scripts: `ch10_budget.py`, `ch10_sensitivity.py`, `ch10_deadband.py`, `ch10_problems.py`; `NUMBERS_ch10.md`.
  `ch10_sensitivity.py` reads Chapter 5's `ch05_lifetime_out.json` for the NRLMSIS densities at F10.7 = 70/140/200 (if present).
- Reproduced prop.yaml's budget exactly (64.14 m/s; margins +2.74/+1.64 m/s unrounded vs prop.yaml's +2.8/+1.7 rounded).

#### Design-review findings (provisional numbers; the last agent renumbers)

- **S5-DR-31 — Drag area and the Δv budget.** Configured A = 0.070 m² (B = 77.9) is below the bus ram face (0.0827 m²);
  orbit-mean area with Sun-tracking wings 0.265 m² (B = 21.3) gives 27.6 m/s/yr drag make-up and a two-year requirement of
  110.6 m/s against 65.8 m/s. Options quantified (Table 10.3): keep configured value (needs an attitude/array justification);
  passive disposal (C, fails by 4–5 m/s); wings parked edge-on (D, closes by +0.2 m/s on mean Isp, fails by 0.9 m/s on
  blowdown, power roughly halves — S3 to confirm); one-year maintenance then passive decay (E, closes). Break-even B is
  67.3/71.2/74.3 kg/m² (mean/blowdown/floor capability). Natural lifetime with tracking wings scales to 1.37 yr (mean) —
  shorter than the two-year mission. Author decision needed (PLAN open question 1). The book keeps B = 77.9 elsewhere.
- **S5-DR-32 — Unusable propellant.** The capability (65.8 m/s) counts the 5 g that the `prop_min_g` interlock refuses to
  burn; removing it costs 0.80 m/s and halves the blowdown margin to +0.84 m/s. Remedy: unusable-propellant line, or a
  justified lower floor.

- Plan deviations: worked example (b) uses the drag scale factor k (density × 77.9/B) for one sensitivity figure covering
  both 1.5× density and geometry-based B. Ch 10 is ≈5 600 words against the plan's 6 500.
- Open: the drag make-up figures for the F10.7 cases (section 10.2) depend on Chapter 5's script output; rerun if Ch 5 changes.

<!-- from analysis/CHANGES_ch11.md -->
### CHANGES — Chapter 11 (drafting pass, 2026-12-01)

- Wrote `chapters/11_conjunction_assessment.md` (≈6 100 words): sections 11.1–11.6, four worked examples (Pc of a
  synthetic CDM by three methods; 500 m along-track separation checked with two-body and J₂ integration; avoidance burn
  to 3e-6 vs lead time; EOSAT-1 commitment point), Tables 11.1–11.4, Figures 11.1–11.4, 9 problems with answers.
- Scripts: `ch11_cam_sizing.py`, `ch11_pc.py` (main-guarded so figure scripts import its functions),
  `ch11_commitment_point.py`, `ch11_problems.py`; `NUMBERS_ch11.md`.
- J₂ correction to H6a computed (NUMBERS assumption closed): 498.17 m vs 500.0 m after one orbit (−0.37 %).
- Plan deviations: synthetic CDM uses combined HBR 1.0 m (X5 0.6 m + assumed 0.4 m secondary); CARA SDK test cases and
  Orrery not run (Orrery not on disk; CARA is MATLAB) — Appendix C validation item. Commitment point includes the
  activity's `requires_contact` constraint, which makes the worst case 5.9 h before TCA for a one-orbit burn.

#### Design-review finding (provisional number)

- **S5-DR-33 — Minimum CAM lead time in O1 NOM-004.** The card's "lead time < 1 orbit is ineffective" excludes the
  half-orbit tangential burn that acts through its radial displacement (4Δv/n); for the synthetic near-crossing geometry it
  needs 17.0 mm/s retrograde versus 41.0 mm/s at one orbit. Recommend O1 state the minimum burn-to-TCA lead as half an orbit
  for radially designed burns, with the 180° yaw counted in the preparation time. Owner: O1, with S5.
- Also noted: the 500 m along-track rule (O1 §9.6.5) gives only a ×11 Pc reduction for the synthetic CDM (needs ×80);
  the text explains why (cos(φ/2) projection) without changing O1.

<!-- from analysis/CHANGES_ch12.md -->
### CHANGES — Chapter 12 (drafting pass, 2026-12-01)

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

<!-- from analysis/CHANGES_ch13.md -->
### CHANGES — Chapter 13 (drafting pass, 2026-12-01, agent S5d)

- Wrote `chapters/13_chemical_propulsion_systems.md`: sections 13.1–13.6 as PLAN.md (13.6.4 trade added), five worked examples
  (blowdown isothermal/adiabatic; preheat time and energy; thrust-offset momentum; tank pressure against temperature; trade for
  64.1 m/s), Tables 13.1–13.4, Figures 13.1–13.3, verification note, summary, 9 problems with answers.
- Scripts: `ch13_blowdown.py`, `ch13_interfaces.py` (preheat, momentum, trade), `ch13_problems.py`; NUMBERS_ch13.md.
  Figures: `fig_s5_13_1_schematic`, `fig_s5_13_2_blowdown`, `fig_s5_13_3_momentum` (PLAN's 13.3 trade figure replaced by
  Table 13.4 and the momentum figure, which teaches more).
- Plan deviations: PLAN script names `13_blowdown.py`, `13_trade.py`, `13_preheat_energy.py` → `ch13_blowdown.py` and
  `ch13_interfaces.py` (preheat and trade together). Preheat example uses the `tcs.yaml` RC node (C 50 J/K, G 0.0417 W/K) instead
  of the flat 12 W × 20 min only. Trade uses the ENPULSION NANO R3 instead of ECAPS 1N alone (ECAPS 1N is a thruster, not a module).
- New extension X8 (diaphragm) and X6 update in `EXTENSIONS_ch13.md`.

#### Design-review findings (final numbers; register in Appendix F)
- **S5-DR-10** Thrust offset 5 mm: momentum d·m·Δv exceeds the 36.7 mN m s X/Y wheel authority for burns above 0.59 m/s
  (0.85 m/s planner default 1.43×; 5.72 m/s disposal burn 9.5×; whole disposal 2.08 N m s). Options: offset ≤ 0.53 mm;
  segmented burns with pre-bias and dumps (~29 segments); larger wheels/gimbal. Owner S5 + S4, O1.
- **S5-DR-11** MEOP undefined: with 22.0 bar at 20 °C [A], 24 bar arm interlock reached at 41.9 °C, 24.76 bar at 50 °C.
  Options: MEOP at hot case and interlock above it; load at 21.3 bar; hold tank < 40 °C. Owner S5 + S2.
- Observations: configured 20 min preheat is short of the 21.6 min needed from a −10 °C module; adiabatic thrust sag up to 3 %
  within a long burn lengthens disposal burns beyond the isothermal prediction.

<!-- from analysis/CHANGES_ch14.md -->
### CHANGES — Chapter 14 (drafting pass, 2026-12-01, agent S5d)

- Wrote `chapters/14_electric_propulsion.md`: sections 14.1–14.8 as PLAN.md (14.1.1 optimum specific impulse added), two worked
  examples (numerical check of the spiral result; EOSAT-1 with an ENPULSION NANO R3), Tables 14.1–14.3, Figures 14.1–14.2,
  verification note, summary, 8 problems with answers.
- Scripts: `ch14_ep_sizing.py`, `ch14_problems.py`; NUMBERS_ch14.md. Figures `fig_s5_14_1_thrust_power`, `fig_s5_14_2_ep_types`.
- Plan deviations: the EP disposal is computed as a spiral to the circular altitude with the same residual lifetime as
  513 × 390 km (442.8 km, 39.1 m/s), not as the impulsive 34.3 m/s, since a low-thrust system cannot lower only the perigee;
  power duty from the simulator-verified 16.3 W EOL orbit-average surplus (TOOL_MAP §0) instead of NUMBER_LOG battery figures.
- PLAN open question 8 (keep Ch 14 as a full chapter): kept, at about 5 300 words.
- No findings. Handbook values used as labelled assumptions (iodine density, indium melting point, xenon storage density).

<!-- from analysis/CHANGES_ch15.md -->
### CHANGES — Chapter 15 (drafting pass, 2026-12-01, agent S5d)

- Wrote `chapters/15_end_of_life_disposal.md`: sections 15.1–15.7 as PLAN.md, four worked examples (disposal and residual life in
  six scenarios; partial disposal and success probability; what-if sail X7; CanX-7 benchmark), Tables 15.1–15.5, Figures
  15.1–15.3, verification note, summary, 9 problems with answers.
- Scripts: `ch15_disposal.py` (orbit-averaged eccentric decay with time-varying NRLMSIS density; runs about 4 min),
  `ch15_disposal_scan.py` (Figure 15.1 data, about 1.5 min), `ch15_sail_sizing.py`, `ch15_problems.py`; NUMBERS_ch15.md.
  Figures `fig_s5_15_1_disposal`, `fig_s5_15_2_sail`, `fig_s5_15_3_rules`.
- Reproduced prop.yaml: 34.32 m/s, 1.46/4.18 yr (1.5/4.2), 405.7 km/29.90 m/s (405/30.1). Not reproduced: prop.yaml's NRLMSIS
  F10.7-70 disposal figure 7.2 yr (this book 6.59 yr) and 360 km/42.8 m/s (371.6 km/39.51 m/s); consistent with Ch 5's finding
  that the configuration's NRLMSIS cross-check does not state its averaging.
- Plan deviations: tools/lifetime does not exist; spacecdf-common disposal module (MIT) used. CanX-7 "validation" presented
  honestly as a reproduction (the 0.38 factor is calibrated on CanX-7) plus an independent tumbling-plate check (4–11 % short).
  PLAN open question 6: the X7 what-if sail is used; the Northern Fire and Ice sail is not brought in.

#### Design-review findings (final numbers)
- **S5-DR-12** Disposal perigee 390 km has no margin against the solar-cycle forecast: NRLMSIS 2.1 with NOAA cycle 25 + cycle 26
  from 2028.63 gives 4.94 yr (nominal), 5.20 yr (weak); weak case needs 385.2 km, 35.68 m/s (+1.36; +1.57 with margins).
  Options: 385 km and 39.3 m/s reserve; declare and re-run at end of active phase; time disposal. Owner S5, L1, O1.
- **S5-DR-13** Pressurant cannot be passivated: diaphragm [X8] traps 9.33 bar/1306 J after depletion (above 0.69 MPa PV
  threshold). Options: gas-side vent valve; surface-tension PMD; justify residual. Owner S5, L2, L1.

<!-- from analysis/CHANGES_ch16.md -->
### CHANGES — Chapter 16, appendices, front and back matter (drafting pass, 2026-12-01, agent S5d)

#### Chapter 16
- Wrote `chapters/16_propulsion_verification_safety.md`: sections 16.1–16.7 as PLAN.md, five worked examples (pressure levels;
  leak allowances; inhibit probability; leak detection time; verification matrix), Tables 16.1–16.3, Figures 16.1–16.2,
  verification note, summary, 7 problems with answers.
- Scripts: `ch16_pressure_levels.py`, `ch16_verification_matrix.py` (generated from prop.yaml), `ch16_problems.py`; NUMBERS_ch16.md.
- Read ECSS-E-ST-32-02C Rev.2 full text (WebFetch, 2026-12-01): factors, PV definition, test requirements; recorded in
  `SOURCES_ch16.md`. X6's placeholder for factors is now filled (`EXTENSIONS_ch13.md`).
- PLAN open question 4 (MEOP 22 or 24 bar): answered by analysis as neither; MEOP should be the hot-case pressure (24.76 bar at
  50 °C) pending S2 (S5-DR-11). Chapter 16 uses 24.76 bar.
- **S5-DR-14** The two latch valves are parallel branches (one inhibit), and latch A is open at power-on in `prop_basic`; hardware
  inhibits in series are the EPS prop-line switch and the FCV (two of three). Options: launch with both latches closed and open A
  in LEOP, show independence; dedicated inhibit switch on deployment switches. Owner S5, V2, O1.

#### Appendices (new files)
- `91_appendix_a_constants.md`, `92_appendix_b_derivations.md` (Gauss, J₂ rates, CW and 3Δv·t, 2D Pc, blowdown, spiral,
  preheat, offset momentum, optimum v_e), `93_appendix_c_tool_validation.md` (benchmarks per proposed tool with what the
  stand-in scripts achieved), `94_appendix_d_datasheet.md`, `95_appendix_e_glossary.md`, and `96_appendix_f_findings_register.md`
  (not in PLAN: the register of all findings with final IDs).

#### Design-review finding renumbering (final IDs, Appendix F)
| Final | Provisional (chapter) |
|---|---|
| S5-DR-01 | S5-DR-01 (Ch 1) |
| S5-DR-02 | S5-DR-02 (Ch 4) |
| S5-DR-03 | S5-DR-03 (Ch 4) |
| S5-DR-04 | S5-DR-51 (Ch 5) + S5-DR-31 (Ch 10), merged |
| S5-DR-05 | S5-DR-61 (Ch 6) |
| S5-DR-06 | S5-DR-81 (Ch 8) |
| S5-DR-07 | S5-DR-82 (Ch 8) |
| S5-DR-08 | S5-DR-32 (Ch 10) |
| S5-DR-09 | S5-DR-33 (Ch 11, change log only) |
| S5-DR-10–14 | new in Ch 13, 15, 16 |
Chapters 1–12 were not edited by this agent (instructions: write only the named files); their in-text provisional numbers must
be replaced with the final ones by the editor (search for "S5-DR-" in chapters 01–12; Ch 11 should add "S5-DR-09" to its
NOM-004 discussion in §11.5).

#### Front and back matter
- `00_front_matter.md`: title block, How to Use This Book (parts, EOSAT-1, findings, numbers, sources, conventions), Using This
  Book with the C2O Tools (simulator, scripts, tools status, licence boundary). Agrees with chapters 1–16 as drafted.
- `99_back_matter.md`: About, Licence, Acknowledgement of Generative AI, Colophon, adapted from O1 (no cards, no cover
  description; tools and spacecdf-common licences added).

#### For the editor
- PLAN.md lists five appendices; the volume now has six (F added). PLAN.md not edited (not a named file).
- Chapter words (wc): Ch 13 7 400, Ch 14 5 300, Ch 15 6 100, Ch 16 6 000; appendices A–F 9 700; front 1 800, back 1 500.
