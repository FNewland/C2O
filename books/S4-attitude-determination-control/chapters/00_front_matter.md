---
title: "Attitude Determination and Control — An Open Textbook on the AOCS of a Small Spacecraft"
authors: "Franz Newland"
series: "Open space book series, volume S4"
version: "OER edition 1.0, first draft — 2026"
licence: "CC BY 4.0"
language: en
toc: true
---

## Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# How to Use This Book

This is an open textbook on the attitude and orbit control subsystem (AOCS) of a small spacecraft. It teaches a reader to do the work of an AOCS engineer: write the subsystem's requirements, model the spacecraft's attitude and the torques that disturb it, select and size the sensors and actuators, design the estimator and the control laws, budget the pointing, design the modes and the fault protection, verify all of it on the ground and in simulation, and commission and operate it in orbit. NASA calls the same subsystem ADCS, or GN&C when orbit functions are included; the book uses the ECSS term and gives the NASA equivalents once, in Chapter 1 and in Appendix E.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design, the level of volume D1, *Concurrent Spacecraft Design*, whose Chapter 10 treats the AOCS at concept level. A reader who has met rigid-body dynamics, linear control and a little probability will be able to follow every derivation; the quaternion algebra is developed from the start in Chapter 2 and collected in Appendix A.

### How the book is organised

**Foundations (Chapters 1–4).** Chapter 1 states what an AOCS does, derives EOSAT-1's pointing requirements from its imager in the indices of ECSS-E-ST-60-10C, and selects an architecture by trade. Chapter 2 sets out the reference frames and attitude representations and fixes the EOSAT-1 quaternion convention once. Chapter 3 derives the kinematics and the rigid-body and gyrostat dynamics, including the stowed and deployed inertia and gravity-gradient stability. Chapter 4 computes the geomagnetic field, the thermospheric density and the four environmental torques at 513 km, and the momentum they deliver to the wheels each orbit.

**Hardware and determination (Chapters 5–8).** Chapter 5 models the sensors (magnetometer, sun sensors, star trackers, gyros, GNSS) and their error terms, with Allan-variance analysis and the star trackers' sun blinding. Chapter 6 models reaction wheels and magnetorquers, the momentum envelope of the four-wheel pyramid, and the signatures of wheel degradation. Chapter 7 solves the attitude from vector observations (TRIAD, Davenport's q-method, QUEST, SVD) and fuses the two star trackers. Chapter 8 derives the multiplicative extended Kalman filter, tunes it, tests its consistency and reads the simulator's filter line by line.

**Control and budgets (Chapters 9–12).** Chapter 9 covers magnetic control: B-dot detumble, magnetic sun acquisition and cross-product momentum dumping. Chapter 10 designs three-axis control with reaction wheels, from the quaternion PD law to large-angle manoeuvres and the loop in the frequency domain. Chapter 11 builds the pointing and stability budget by the method of the ESA pointing error engineering handbook. Chapter 12 designs the mode set, the mode transitions and the AOCS fault detection, isolation and recovery.

**Verification and operations (Chapters 13–15).** Chapter 13 structures the AOCS flight software, climbs the model-, software-, processor- and hardware-in-the-loop ladder, validates the simulator's model against closed forms and an independent model, runs a Monte Carlo campaign and builds the verification matrix. Chapter 14 plans the ground tests: wheel, rod, gyro and tracker unit tests, the Helmholtz cage, the air bearing and the polarity chain. Chapter 15 takes the AOCS through commissioning, in-flight calibration, trending and anomaly response.

**Appendices.** A, the quaternion and rotation toolkit; B, the EOSAT-1 AOCS data sheet, generated from the configuration; C, the validation cases for the analysis methods and the planned C2O tool; D, the longer derivations; E, a glossary of ECSS and NASA terms; F, the register of design-review findings.

Every chapter opens with a short paragraph and a list of learning objectives, derives the equations an AOCS engineer uses, works at least one full numerical example on EOSAT-1 (inputs with their sources, method, result with units, and an independent check), shows how the result is verified, and closes with a summary and problems with numerical answers.

### The flight example: EOSAT-1

One spacecraft carries the book, as it carries every volume of the series. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg (12.378 kg wet, with 0.378 kg of iodine for its electric thruster), flying a Sun-synchronous orbit at a mean altitude of 513 km and an inclination of 97.39°, with a local time of ascending node of about 10:00 and a period of 94.49 minutes. Its payload is a pushbroom ocean-colour imager on the −Z face with an instantaneous field of view of 13.4″ and a ground sample distance of 33.4 m.

Its AOCS is the one flown on the author's open-source simulator: four 30 mN m s reaction wheels in a 30° pyramid, three 1.6 A m² magnetorquer rods, two nano-class star trackers on the zenith face (one looking at the zenith, one canted 45° towards the orbit normal), three single-axis gyros, one magnetometer on a short boom, six coarse sun-sensor heads and a GPS receiver. It runs ten modes, from DETUMBLE on B-dot through magnetic sun pointing to NOMINAL nadir tracking and gated FINE_POINT for imaging, with a six-state multiplicative Kalman filter and quaternion PD control. Appendix B lists every value.

The simulator is the reference for every closed-loop example. This book documents its AOCS model from the source code and the configuration, names the function and the configuration key wherever it uses one, and checks the model independently before relying on it; its operator screens stay in O1, *Spacecraft Mission Operations*, Appendix C.

### Design-review findings

Where an analysis in this book exposes a problem in the EOSAT-1 baseline, in its documentation or in the simulator's model (a margin that is smaller than believed, a comment that disagrees with the code, a guard that reads the wrong quantity), the chapter presents it as a design-review finding: what was observed, the analysis behind it, the options and a recommendation. The configuration is not changed to suit the book. Findings are numbered S4-DR-nn and collected, with their owners and status, in Appendix F; cross-volume references use the same form, as the series baseline requires. The findings are part of the teaching: a working AOCS engineer spends much of a review doing exactly this.

### How this book connects to the rest of the series

The AOCS touches every other subsystem, and the series divides the work so that each topic is taught once. This book takes the concept-level methods of D1, *Concurrent Spacecraft Design*, and replaces them with detailed ones; it gives D2 (space systems engineering) a worked AOCS requirement set and verification matrix; it takes its geomagnetic and atmospheric models from D3 (space environment) and gives D4 (product assurance and reliability) the AOCS failure modes, including the single-string magnetometer. It gives S1, *Spacecraft Structures*, the deployed-wing inertia need and the wheel frequencies to keep clear of; S2, *Spacecraft Thermal Control*, the dissipation per mode and the thermoelastic line of the pointing budget; S3, *Spacecraft Power Systems*, the mode powers and the sun-pointing accuracy of the safe mode; S5 (orbit determination, control and propulsion) the attitude needs and the momentum load of a burn; S6, *On-board Computers*, and S7, *Flight Software*, the AOCS rates, timing and software functions; P1, *Optical Payloads*, the pointing capability and jitter spectrum; V1 (assembly, integration and test) the cage, air-bearing and polarity test specifications; and O1, *Spacecraft Mission Operations*, the design reasoning behind its AOCS cards. Other volumes are cited by number and title only.

### Numbers

Every EOSAT-1 number in this book comes from the simulator configuration frozen for this edition (`sim/configs/eosat1/`), from the series baseline (`books/kit/EOSAT1_SERIES_BASELINE.md`), or is computed from them by a script in the volume's `analysis/` folder. The number logs (`NUMBERS.md` and one `NUMBERS_chNN.md` per chapter) record each computed value with its inputs, the script that produced it and an independent check: a limiting case, a second method, a dimensional check or a published benchmark. Inputs are labelled as configured, calculated, estimated (with basis) or assumed; assumptions are stated in the text where they are used. Values the configuration does not define are added as extensions E1 to E6 and marked `[EXTENSION]` where first used: the deployed-wing inertia (E1), the pointing requirement set (E2), the density cases at 513 km (E3), the star-tracker sun exclusion of the datasheet (E4), the gyro's datasheet bias (E5) and the wheel imbalance (E6).

### Conventions

The book uses SI units and British spelling. Attitude quaternions are scalar last, multiplied with the Hamilton product and mapping ECI to body (Chapter 2 §2.6 and Appendix A). The body frame is that of the EOSAT-1 ruling Q4: +X close to the velocity, +Y along the orbit normal, +Z to the zenith, −Z the imager boresight in NOMINAL. Telecommands and telemetry of the ECSS Packet Utilisation Standard are written TC[service, subtype] and TM[service, subtype], as in O1; parameter names (such as `aocs.att_error`), command mnemonics (such as `AOCS_SET_MODE`) and configuration keys (such as `aocs.yaml control.modes`) are EOSAT-1 identifiers and are printed in a fixed-width face. References are cited by key in square brackets, matching the volume's `SOURCES.md`; a line *[Source: …]* after a paragraph, table or figure names the source it rests on. Times are UTC.

# Using This Book with the C2O Tools

The book is meant to be worked as well as read. Three kinds of software come with it, all in the series repository [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O).

**The EOSAT-1 simulator.** The simulator (`sim/`, GPL-3.0) flies the spacecraft whose AOCS this book describes. Its AOCS model is `AOCSBasicModel` in `sim/packages/smo-simulator/src/smo_simulator/models/aocs_basic.py`, with the filter `MEKF6` in `aocs_estimator.py` and the attitude functions in `sim/packages/smo-common/src/smo_common/attitude.py`; its configuration is `sim/configs/eosat1/subsystems/aocs.yaml` with the mode table, the FDIR rules, the geometry and the operations procedures beside it. The model's own tests (`sim/tests/test_simulator/test_aocs_*.py`) check it against closed forms, and Chapter 13 shows what they prove and where they are weak. A reader can fly the operations cards that Chapter 15 discusses on the full simulator, as O1 describes; the problems marked as simulator exercises can be done that way.

**The analysis and figure scripts.** Every number and every figure in the book is produced by a Python script kept with the book's sources: `analysis/` for numbers (one or more scripts per chapter, named `chNN_<topic>.py`) and `figures/scripts/` for figures (one per figure). They need only the standard scientific Python stack (numpy, scipy, matplotlib, PyYAML; a few chapters also use sgp4 and the NRLMSIS 2.0 package). Scripts that run the simulator's AOCS model use it as an unmodified library, exactly as its unit tests do, through `analysis/ch13_sim_harness.py`, with fixed random seeds so that every run reproduces the printed numbers. A reader who changes an input (a gain, a sensor noise, an inertia) and reruns the script sees the consequence at once, which is the quickest way to learn what each parameter does.

**The C2O engineering tools.** The series is building small open engineering tools (`tools/`, MIT licence), listed in `tools/TOOL_MAP.md`. The shared core, `c2o_core`, exists and provides the EOSAT-1 configuration reader, constants, orbit utilities and the figure style the book uses. The AOCS tool planned for this volume, `adcsbud` (disturbance torques, momentum and actuator sizing, pointing budget), is not built yet; the worked examples therefore use the volume's own scripts, and Appendix C lists the validation cases that the tool will have to reproduce when it is built, with the results the scripts give today. Where the plan for this volume called for an external cross-check with Basilisk, an open astrodynamics framework, the book uses an independently written model instead and says so (Chapter 13); the Basilisk scenarios are part of the tool's validation plan.

**Working the problems.** Most problems need a calculator or a few lines of Python; some ask for a change to an analysis script and a rerun; a few ask for a simulator run. Numerical answers are given at the end of each chapter. Where an answer depends on an assumption, the assumption is in the problem statement or the answer.
