# Appendix B — EOSAT-1 Verification Control Document

This appendix is the verification control document (VCD) of EOSAT-1 as it stands at the acceptance review. It takes the thirty system requirements of Chapter 2, adds the thirty-first that Chapter 2's coverage check showed was missing (R31, correlation of the thermal model to the thermal balance data), and gives each one its verification methods, level, stage, verification events and status at the acceptance review (AR). The content follows the VCD document requirements definition of ECSS-E-ST-10-02 Annex B, held as data rather than as a document: the table is printed by `analysis/ch92_vcd_status.py` from the requirement records of `analysis/ch02_vcd_eosat1.py`, which is the prototype of the verification tool the C2O tool map assigns to D2 with V1 as a user [ECSS-E-ST-10-02].

## B.1 How to read the table

**Methods** are T (test), A (analysis), R (review of design) and I (inspection) [ECSS-E-ST-10-02]. **Level** is the product level at which the requirement is closed, equipment or system. **Stage** is qualification (for a protoflight spacecraft, the protoflight tests), acceptance, pre-launch or in orbit. **Events** are the verification events of Table B.1, in campaign order. **Status at AR** is one of four values:

- *Closed*: every event is complete before the AR and no finding is open against it;
- *Open, launch site*: the ground events are complete except a launch-site check (V14), which closes before the launch readiness review;
- *Open, in orbit*: the ground events are complete and the requirement closes in orbit with the O1 card named, as the last stage of verification (Chapter 13 §13.6);
- *Finding*: a design-review finding of Appendix F governs the status, and the note says how.

**Table B.1** — EOSAT-1 verification events.

| Event | Description | Chapter |
|---|---|---|
| V01 | CDR analyses and design review | 2 |
| V02 | Supplier data and unit acceptance review | 2, 3 |
| V03 | FlatSat (engineering model) tests | 7, 8 |
| V04 | Incoming inspection and mass properties | 4, 12 |
| V05 | Initial comprehensive performance test, with the solar-array illumination test added by Chapter 2 | 8 |
| V06 | Deployment tests | 12 |
| V07 | Sine and random vibration, signature sweeps | 9 |
| V08 | Bake-out and thermal vacuum | 5, 10 |
| V09 | Thermal balance | 10 |
| V10 | Magnetic dipole measurement | 11 |
| V11 | RF self-compatibility and RF compatibility | 11, 13 |
| V12 | System validation test with the operations team | 13 |
| V13 | Final comprehensive performance test and inhibit verification | 8, 12, 15 |
| V14 | Launch-site checks | 15 |
| V15 | In-orbit commissioning | O1 Ch. 14–15 |

*[Source: analysis/ch02_vcd_eosat1.py EVENTS]*

## B.2 The VCD

**Table B.2** — EOSAT-1 verification control document with status at the acceptance review.

| ID | Requirement | Methods | Level | Stage | Events | Status at AR | Note |
|---|---|---|---|---|---|---|---|
| R01 | Wet mass at launch <= 12.378 kg | I, A | System | Pre-launch | V01, V04, V14 | Open, launch site | Measured mass closed at AR; final weighing at the launch site (V14); CDS 6U 12.00 kg exceedance carried as a waiver by V2 |
| R02 | Stowed envelope within 100 x 226 x 366 mm | I, T | System | Qualification/PF | V04, V07 | Closed |  |
| R03 | CG within the CDS 6U box (+/-45, +/-20, +/-70 mm) | A, T | System | Pre-launch | V01, V04 | Closed |  |
| R04 | Battery energy >= 100 Wh at BOL | R, T | Equipment | Acceptance | V02, V05 | Closed | Closed against the 100 Wh floor; the 6U specification states the same figure as a ceiling and S3 computes 100.8 Wh (V1-DR-20) |
| R05 | EOL orbit-average generation > 28.8 W nominal load | A | System | Qualification/PF | V01 | Closed | Closed by analysis validated by the solar-array illumination test added to V05 (Chapter 2 revision) |
| R06 | Downlink rates 1/16/128 kbit/s | T | System | Pre-launch | V03, V11 | Closed |  |
| R07 | S-band uplink 2025.0 MHz, downlink 2200.0 MHz | T, I | System | Acceptance | V02, V11 | Closed |  |
| R08 | 128 kbit/s rung closes at elevation >= 10 deg | A, T | System | In-orbit | V01, V11, V15 | Open, in orbit | Ground events complete; closes in orbit with COM-006 |
| R09 | Telecommand acceptance at 4 kbit/s | T | System | Pre-launch | V03, V05, V11 | Closed |  |
| R10 | UHF beacon 437.5 MHz, 1 kbit/s, 1 W | T | System | Acceptance | V05, V11 | Closed |  |
| R11 | FPA held at -15 C while imaging | T, A | System | Qualification/PF | V01, V08 | Closed | Set points demonstrated in the hot thermal balance case, not at the hot cycling plateau (V1-DR-15) |
| R12 | Imager bands 443/560/665/865 nm | R, T | Equipment | Acceptance | V02 | Closed |  |
| R13 | Wheel momentum >= 30 mN m s each | R, T | Equipment | Acceptance | V02, V05 | Closed |  |
| R14 | Pointing 1-sigma <= 0.020 deg in NOMINAL | A | System | In-orbit | V01, V15 | Open, in orbit | Ground events complete; closes in orbit with COM-005 |
| R15 | Detumble from 14 deg/s within one orbit | A | System | In-orbit | V01, V15 | Open, in orbit | Ground events complete; closes in orbit with LEOP-005 |
| R16 | Residual dipole <= 0.02 A m2 | T, A | System | Acceptance | V01, V10 | Closed |  |
| R17 | No deployment or power-on before 30 min after separation | T, I | System | Pre-launch | V06, V13 | Finding | Closed by test with zero margin to the CDS 30 min rule, or timer changed (V1-DR-07) |
| R18 | No RF transmission before 45 min after separation (CDS) | T, R | System | Pre-launch | V01, V13 | Finding | Non-compliant: beacon at about 31 min; modified configuration or launch-provider waiver (V1-X16, V1-DR-02) |
| R19 | Each wing deploys and latches within 30 s | T | System | Qualification/PF | V06, V15 | Open, in orbit | Ground events complete; closes in orbit with LEOP-004 |
| R20 | Survive protoflight random 8.19 grms, 1 min/axis | T | System | Qualification/PF | V07 | Closed |  |
| R21 | Quasi-static 10 g axial, 17 g lateral with positive margins | A | System | Qualification/PF | V01 | Closed |  |
| R22 | First mode in dispenser > 150 Hz | A, T | System | Qualification/PF | V01, V07 | Finding | S1's stowed first-mode goal is 100 Hz, below 150 Hz: the requirement may not be met and the sine test is restored (V1-DR-12); closes on the measured signature |
| R23 | Operate across protoflight TVAC ranges | T | System | Qualification/PF | V08 | Finding | Closed at the capped test temperatures, with the OBC cold shortfall (V1-DR-04), the two-zone chamber condition (V1-DR-13) and the cycle-count decision (V1-DR-14) recorded |
| R24 | Materials TML <= 1.0 %, CVCM <= 0.1 % | R, I | System | Qualification/PF | V01, V04 | Closed |  |
| R25 | Bake-out >= 70 C for >= 3 h (LSP-317) | T | System | Acceptance | V08 | Finding | Closed by the alternative of V1-X08 (battery-out system bake + separate battery bake) with a deviation from LSP-317 for the battery (V1-DR-03) |
| R26 | Battery not charged below 0 C | R, T | System | Qualification/PF | V01, V08 | Closed |  |
| R27 | Three independent inhibits on RF transmission | R, T, I | System | Pre-launch | V01, V13, V14 | Finding | Open: UHF beacon has two physical RF inhibits unless the deployment switches count as three (V1-DR-18) |
| R28 | RBF pin and deployment switches remove all power | I, T | System | Pre-launch | V04, V13, V14 | Open, launch site | Ground events complete except launch-site check (V14) |
| R29 | All 73 procedures validated against the flight database | T | System | Pre-launch | V03, V12 | Closed |  |
| R30 | Iodine 0.378 kg on board as delivered, propulsion inhibits in place | I, T | System | Pre-launch | V14 | Open, launch site | Ground events complete except launch-site check (V14) |
| R31 | Thermal model correlated to balance test data | T | System | Qualification/PF | V09 | Closed |  |

*[Source: analysis/ch92_vcd_status.py; analysis/ch02_vcd_eosat1.py; Appendix F]*

## B.3 Status summary

Of the 31 requirements, 18 are closed at the AR, 3 remain open for launch-site checks (final mass, the RBF pin and deployment switches in the dispenser configuration, and the propulsion inhibits), 4 close in orbit (the 128 kbit/s rung at 10° elevation with COM-006, the pointing accuracy with COM-005, detumbling with LEOP-005 and the wing deployment with LEOP-004), and 6 carry a design-review finding. The six are the reason the AR is a decision and not a formality.

- **R17 and R18, timers.** The 30-minute deployable rule is met with zero margin by the 1800 s separation timer for any automatically released deployable (V1-DR-07); the 45-minute RF rule is not met by the UHF beacon at about 31 minutes (V1-DR-02). Either the configuration changes and the inhibit test of Chapter 12 is repeated on it, or the launch provider's waiver is in the acceptance data package.
- **R22, first mode.** With S1's stowed first-mode goal at 100 Hz, the 150 Hz requirement may not be met; the requirement as written is really the condition for deleting the sine test, and V1-DR-12 restores the sine test until the measured signature shows otherwise.
- **R23, thermal vacuum.** The test closes the requirement at the temperatures Chapter 10 recommends, with the shortfalls of V1-DR-04 and V1-DR-13 and the cycle decision of V1-DR-14 recorded.
- **R25, bake-out.** Closed by the tailored bake of V1-X08 and Chapter 5, which needs a recorded deviation from LSP-317 for the battery (V1-DR-03) and the reduced temperature that protects the imager (V1-DR-05).
- **R27, RF inhibits.** Open until the deployment switches are shown to count as three independent inhibits for the UHF beacon, or the design or a waiver closes it (V1-DR-18).

One closed requirement carries a finding of a different kind. R04 is closed as written, against a floor of 100 Wh, while the 6U specification states the same figure as a ceiling and S3 computes 100.8 Wh for the pack; the requirement is to be reworded as a band once the launch provider has said which clause it applies (V1-DR-20, Chapter 8).

The status counts are computed by the script, which checks that each requirement has exactly one status and that every requirement closing in orbit names its O1 card.

---

## References

1. ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018, Annex B. [https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/](https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/)
2. Newland, F., *Spacecraft Mission Operations*, open textbook (CC BY 4.0), 2027, Chapters 14 and 15.
