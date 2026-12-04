# Appendix E — Glossary and acronyms

The book uses ECSS terminology and gives the NASA equivalent once, in Chapter 1. This appendix collects both. The first table lists terms that differ between the two communities; the second lists acronyms; the third defines the EOSAT-1 identifiers that appear throughout. Definitions are the book's working definitions; the governing texts are ECSS-E-ST-60-10C for the performance indices, ECSS-E-ST-60-20C Rev.2 for star-sensor terms, ECSS-E-ST-60-21C for gyro terms, ECSS-E-ST-60-30C for AOCS requirements, ECSS-E-ST-10-02C Rev.1 for verification, and the NASA Systems Engineering Handbook for the NASA terms [ECSS-E-ST-60-10C; ECSS-E-ST-60-20C-R2; ECSS-E-ST-60-21C; ECSS-E-ST-60-30C; ECSS-E-ST-10-02C-R1; NASA-SEH-2016].

---

## E.1 ECSS and NASA terms side by side

**Table E.1** — ECSS terms and their usual NASA or US equivalents.

| ECSS term | NASA / US usage | Meaning in this book |
|---|---|---|
| AOCS (attitude and orbit control system) | ADCS (attitude determination and control system); GN&C (guidance, navigation and control) when orbit functions are included | The subsystem that determines and controls attitude and supports orbit control (Chapter 1) |
| Absolute performance error (APE) | pointing accuracy | Instantaneous difference between the actual and the required pointing (Chapter 11) |
| Absolute knowledge error (AKE) | attitude knowledge, determination accuracy | Difference between the estimated and the actual attitude |
| Relative performance error (RPE) | pointing stability, jitter (over a window) | Variation of the pointing error within a time window |
| Mean performance error (MPE) | pointing bias (over a window) | Mean of the pointing error over a window |
| Performance drift error (PDE), performance reproducibility error (PRE) | drift, repeatability | Change of the window mean between windows, and between separate occasions |
| Statistical interpretation (temporal, ensemble, mixed) | — (usually implicit) | How a 3σ or 99 % figure is to be read across time and across cases (Chapter 11) |
| Verification by test, analysis, review of design, inspection | test, analysis, demonstration, inspection (TADI) | The four methods of closing a requirement (Chapters 13–14) |
| Validation | validation | Showing the product meets the need in its operational context (ECSS-E-ST-40C usage for software) |
| Protoflight model (PFM) | protoflight | A single unit tested to qualification levels for reduced durations and then flown |
| Engineering model (EM) | engineering development unit (EDU) | A representative unit used for development tests, not flown |
| Design review finding (DR) | review item discrepancy (RID) / action item | A problem raised at a review with its analysis and options (Appendix F) |
| Mode | mode | A configuration of sensors, actuators and laws with defined entry and exit conditions (Chapter 12) |
| FDIR (failure detection, isolation and recovery) | fault management, FDIR | On-board and ground logic that detects, isolates and recovers from faults |
| Noise-equivalent angle (NEA) | random error, noise | Temporal noise of a star sensor's attitude output, 1σ per axis (ECSS-E-ST-60-20C) |
| Low-frequency error | low-frequency spatial / thermoelastic error | Star sensor error correlated over minutes to an orbit |
| Angle random walk (ARW) | angle random walk | White rate noise integrated into angle, in ° s⁻¹ᐟ² or ° h⁻¹ᐟ² (ECSS-E-ST-60-21C) |
| Bias instability | bias stability, flicker floor | The minimum of the Allan deviation curve |
| Rate random walk | rate random walk | Random walk of the gyro bias |
| Space segment operability | operability | Observability and commandability of the spacecraft from the ground (ECSS-E-ST-70-11C) |
| Packet Utilisation Standard (PUS) service 8 | command function management | Telecommand service for invoking on-board functions |

## E.2 Acronyms

**Table E.2** — Acronyms used in the book.

| Acronym | Expansion |
|---|---|
| ADCS | Attitude determination and control system (NASA usage) |
| AKE | Absolute knowledge error |
| AOCS | Attitude and orbit control system |
| APE | Absolute performance error |
| ARW | Angle random walk |
| AST | Analysis step (ESSB-HB-E-003) |
| B-dot | Rate-damping law using the time derivative of the measured field |
| CARE / DARE | Continuous / discrete algebraic Riccati equation |
| CDS | CubeSat Design Specification |
| CoM | Centre of mass |
| CSS | Coarse sun sensor |
| DCM | Direction cosine matrix |
| DR | Design-review finding |
| ECEF | Earth-centred, Earth-fixed frame |
| ECI | Earth-centred inertial frame |
| ECSS | European Cooperation for Space Standardization |
| EKF | Extended Kalman filter |
| EM | Engineering model |
| FDIR | Failure detection, isolation and recovery |
| FMECA | Failure modes, effects and criticality analysis |
| FOG | Fibre-optic gyroscope |
| GEVS | General Environmental Verification Standard (GSFC-STD-7000) |
| GM | Gauss–Markov (process) |
| GMST | Greenwich mean sidereal time |
| GNSS / GPS | Global navigation satellite system / Global Positioning System |
| GSD | Ground sample distance |
| HIL | Hardware in the loop |
| HK / SID | Housekeeping / structure identifier |
| IFOV | Instantaneous field of view |
| IGRF | International Geomagnetic Reference Field |
| LEOP | Launch and early orbit phase |
| LTAN | Local time of the ascending node |
| LVLH | Local vertical, local horizontal frame |
| MEKF | Multiplicative extended Kalman filter |
| MEMS | Micro-electro-mechanical system |
| MIL | Model in the loop |
| MPE | Mean performance error |
| MRP | Modified Rodrigues parameters |
| MTQ | Magnetorquer (torque rod) |
| NEA | Noise-equivalent angle |
| NEES / NIS | Normalised estimation error squared / normalised innovation squared |
| NRLMSIS | Naval Research Laboratory mass spectrometer and incoherent scatter radar model of the atmosphere |
| OBC | On-board computer |
| PD / PID | Proportional–derivative / proportional–integral–derivative |
| PEET | Pointing Error Engineering Tool (ESA) |
| PFM | Protoflight model |
| PIL | Processor in the loop |
| PUS | Packet Utilisation Standard (ECSS telemetry and telecommand packet services) |
| QUEST | Quaternion estimator |
| RK4 | Fourth-order Runge–Kutta integration |
| RPE | Relative performance error |
| RSS | Root sum square |
| RW | Reaction wheel |
| SADA | Solar array drive assembly |
| SIL | Software in the loop |
| SLERP | Spherical linear interpolation |
| SRP | Solar radiation pressure |
| SSO | Sun-synchronous orbit |
| ST | Star tracker |
| SVD | Singular value decomposition |
| TC / TM | Telecommand / telemetry |
| TEME | True equator, mean equinox frame (SGP4) |
| TLE | Two-line element set |
| TRIAD | Three-axis attitude determination from two vectors |
| UKF | Unscented Kalman filter |
| WMM | World Magnetic Model |

## E.3 EOSAT-1 identifiers

**Table E.3** — EOSAT-1 names that appear throughout the book.

| Identifier | Meaning |
|---|---|
| Modes 0–9 | OFF, SAFE_BOOT, DETUMBLE, COARSE_SUN, NOMINAL, FINE_POINT, SLEW, DESAT, ECLIPSE, INERTIAL (`aocs/aocs_mode_codes.yaml`) |
| `AOCS_SET_MODE` … | PUS S8.1 AOCS functions; Table 13.1 lists them |
| `aocs.att_error` (0x0217) | True pointing error in the wheel modes; a rate proxy in DETUMBLE |
| `aocs.knowledge_err_3sig` (0x02A7) | The filter's own 3σ knowledge figure |
| `aocs.est_source` (0x02C1) | Bit mask of the sensors that fed the last estimator update (bit 0 star tracker, bit 3 gyro) |
| `aocs.fine_ready` (0x02C5) | Bit mask of unmet FINE_POINT preconditions; zero means ready |
| 0x02C6 / event 0x020D | SECULAR fast-forward path active / entered or left |
| LEOP-nnn, COM-nnn, NOM-nnn, CTG-nnn, EMG-nnn | Operations cards of O1, *Spacecraft Mission Operations*: launch and early orbit, commissioning, nominal, contingency, emergency |
| E1–E6 | This volume's EOSAT-1 extensions (`EOSAT1_EXTENSIONS.md`) |
| B1–B8 | Configuration inconsistencies found in the planning pass (`EOSAT1_EXTENSIONS.md` §B) |
| S4-DR-nn | Design-review findings of this volume (Appendix F) |
| H1–H8 | Headline numbers of the planning pass (`NUMBERS.md`) |
| Ruling Q4, Q16 … | The author's configuration rulings cited in the configuration files (Q4: body frame; Q16: COM-004 before COM-003) |
