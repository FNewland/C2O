# EOSAT-1 extensions proposed by Chapter 3 (for merge into EOSAT1_EXTENSIONS.md)

## X1 amendment (proposed) — degraded-imaging clause in the mission-success definition

- **Value.** Mission success = imaging and downlink available at 3.0 years; after the loss of one solar wing, imaging continues at the reduced duty that keeps the worst-beta EOL generation-to-load ratio at or above 1.10 (the `sim/tools/power_budget.py` default design margin).
- **Reasoning.** `power_budget.py` with one wing (−Y area set to zero) gives 27.67 W worst-beta EOL generation: nominal ratio 1.208, nominal-with-imaging 1.045, manoeuvre 1.071 (analysis/ch03_one_wing_power.py). Without the clause the wings must be counted 2-of-2 and R(3 y) = 0.7972 < 0.80. With it the 1-of-2 block of the baseline RBD is valid and R(3 y) = 0.830. Design-review finding D4-DR-01.
- **Source.** Analysis in this volume; method ECSS-Q-ST-30C Rev.1.
- **Consistency.** No config defines mission success. The planner's `planning/planner.yaml imaging.sustainable_duty_pct` is the natural place for the reduced duty; owner S3/D2.

## X4 note — coverage of the OBC pair

- The OBC switchover is a ground command (`04_obdh.md` §2.2, `08_fdir.md` OBDH-02, `OBC_SWITCH_UNIT`), contrary to `00_mission_overview.md` §4.3 ("FDIR after 3 watchdog resets"). Until resolved (D4-DR-02), the X4 coverage sensitivity for the OBC pair should be read as the probability of successful ground diagnosis and switchover: c = 0.90–0.99 gives R(3 y) = 0.99538–0.99879 for the pair.

## Assumptions introduced (not new EOSAT-1 values)

- UHF beacon lifeline: UHF transmitter at the C2O transceiver rate (2000 FIT); UHF antenna release at the antenna rate with one-shot 0.98; OBC pair included because the beacon carries HK SID 11.
- Undeployed wing generates nothing and does not shade the −Y body panel.
