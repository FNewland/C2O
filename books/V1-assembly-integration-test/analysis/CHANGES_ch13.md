# V1 — Changes, Chapters 13–15, appendices, front and back matter (last agent of the volume)

## 2026-12-01 — First draft (pass 1)

### Written
- `chapters/13_end_to_end_validation.md` (≈ 7 700 words incl. tables/references): §13.1–13.6 per PLAN; worked examples
  13.1 RF compatibility test matrix (Doppler 52.06 kHz / 790.7 Hz/s DL, 47.92 kHz / 727.8 Hz/s UL; 60 test points,
  5.2 h), 13.2 SVT of the seven LEOP cards (50 steps: 30 as flown, 17 with stimuli, 3 orbit only; closes ORR lines 2
  and 5 with the compatibility test), 13.3 software upload (512 KiB at 4000 bit/s: 23.95 min, five passes, 16 CRC
  checks of 32 KiB); 9 problems with answers.
- `chapters/14_anomalies_nonconformances_reviews.md` (≈ 7 000 words): §14.1–14.6; worked example 14.1 OBC watchdog reset at
  the TVAC cold plateau (teaching case: fault tree, NCR, GEVS rework rule; option C, 9 unit + 3 system cycles, 97.9 h),
  14.2 TRR package from the 14 ECSS-E-ST-10-03 topics; 8 problems with answers.
- `chapters/15_shipping_launch_site_handover.md` (≈ 6 000 words): §15.1–15.5; worked example 15.1 SoC budget (86.6 % at
  launch after 90 days; last charge ≤ 55.1–67.3 days before launch; enable-line error empties the battery in
  18.1–28.9 days), 15.2 launch-site timeline (PPF 6.0 days, last charge L−23 d, 96.6 % at launch); 8 problems with answers.
- Appendices: `91_appendix_a_test_level_tool.md`, `92_appendix_b_vcd.md`, `93_appendix_c_templates.md`,
  `94_appendix_d_derivations.md`, `95_appendix_e_glossary.md`, `96_appendix_f_design_review_register.md` (new, not in PLAN:
  the volume's finding register). `00_front_matter.md`, `99_back_matter.md` (modelled on O1, facts adapted).
- Scripts: `ch13_doppler.py` (SGP4, five stations, 48 h), `ch13_rf_test_matrix.py` (re-implements the ladder link equation;
  checked against `sim/tools/link_budget_ladder.py` run as a separate process, max 0.048 dB over 60 cases),
  `ch13_svt_coverage.py`, `ch13_upload.py`, `ch14_retest_cycles.py`, `ch15_soc_budget.py`, `ch15_launch_timeline.py`,
  `ch91_testlevels_validation.py` (14/14 benchmarks; cross-check against `tools/testlevels`, max rel. diff 1e-10),
  `ch92_vcd_status.py`, `ch94_derivations.py`. Number logs `NUMBERS_ch13/14/15/91/92/94.md`.
- Figures (200 dpi, Montserrat): fig_v1_13_1_e2e, 13_2_doppler, 14_1_ncr_flow, 14_2_fault_tree, 14_3_documents,
  15_1_soc, 15_2_launch_site, 15_3_handover.
- Source added (verified, `SOURCES_ch13.md`): CCSDS 231.0-B-4 (CLTU structure). Clauses read this pass listed there.

### Agreement with the other chapters (made in my files)
- Ch. 14 follows Ch. 10: OBC targets −25.0/+48.0 °C, two-zone chamber, 22.0 h network cycle (read from `ch10_tvac.json`),
  144 h for four cycles; CPT first cycle, reduced test others. Ch. 15 follows Ch. 6 (propulsion module delivered loaded and
  sealed; storage SoC 50 %; top-up at the launch site) and Ch. 12 (timer/inhibit test, ground-commanded deployables).
- FFT/RFT (ECSS) paired with CPT/LPT (GEVS) as Ch. 8 does; glossary pairs them.

### Design-review findings: final register (Appendix F)
- Eighteen findings, final IDs V1-DR-01…18. Merged: Ch. 3 DR-04 + Ch. 10 DR-92 → V1-DR-04; Ch. 2 DR-02 + Ch. 12 DR-96 →
  V1-DR-02; Ch. 1 DR-01 + Ch. 12 DR-97 → V1-DR-01. Mapping table in Appendix F §F.3.
- New from this pass: **V1-DR-16** (provisional 13a) uplink baselines spread over 35.5 dB (manual 49.3 dB Eb/N0 at 5°,
  S8 50.2, planning file 60.5, simulator constant 25.0; no receiver noise temperature in `ttc.yaml`), owner S8 and simulator;
  **V1-DR-17** AIT red-low −25 °C (Ch. 7, V1-X15) equals the Ch. 10 cold target, zero margin; **V1-DR-18** (provisional
  15a) UHF beacon on the non-switchable line has two physical RF inhibits where CDS/LSP ask for three, owners S3/S8/V2.
- My chapters, appendices and `ch92_vcd_status.py` use the final IDs. **Chapters 2, 3, 5–10 and 12 still carry
  provisional numbers** (DR-51, 52, 61, 71, 72, 81, 82, 91–97); I could not edit them; the editor should apply Table F.2.

### Inconsistencies found for the editor (not fixed: outside my files)
- Ch. 7 Table 7.2 and V1-X15 use the V1-X06 plateaus (OBC −22.6 °C); Ch. 10 recommends −25.0 °C → V1-DR-17.
- Ch. 11 uplink margin 42.1 dB uses 0.5 dB atmosphere at 5°; the configured cosec rule gives 39.7 dB (= S8 N3).
- EPS manual §2.5 says the OBC commands antenna deployment at timer expiry and that OBC + RX are on during the timer;
  O1 Ch. 14 and Ch. 12 say everything is off during the timer and deployables are ground-commanded. Affects V1-DR-07.
- NUMBERS.md H3.2, H4.7, H4.8 are superseded by Ch. 10 (as Ch. 10's log says); PLAN Ch. 13–15 worked examples hold.
- `tools/testlevels/` appeared during this pass (built by another agent); Appendix A now documents it and cross-checks it.

### Plan deviations
- Appendix F added. Ch. 13 adds the software-upload worked example and a third script; Ch. 15 adds Figure 15.1 (SoC) and a
  timeline script; the SVT check uses parsed card counts and a per-step G/S/O classification (author judgement, stated
  per step in the script). PLAN's "expected BER via smo-rfsim" computed with the same uncoded-BPSK-plus-coding-gain
  convention, re-implemented (no GPL import).
- Teaching anomaly (Ch. 14) is a constructed case and says so; its 38 s outage and CPU-load figure are scenario inputs.

### Incident
- An early run of `sim/tools/procedure_audit.py` (default output) overwrote the tracked `sim/workspace/audit/procedure_audit.{html,json}`;
  restored at once with `git checkout`; `git status sim/` clean afterwards. Not re-run.

### House style
- Scanned with `books/kit/style/ai_tells_scan.py`; all reversal frames, colon reveals, stock words and summary closers in
  my files removed; no prose em dashes (format-mandated heading and caption dashes only).
- Nothing outside the named files changed apart from the restored audit files. No git commit.
