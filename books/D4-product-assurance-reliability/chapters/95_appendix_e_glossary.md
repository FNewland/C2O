# Appendix E — Glossary and Acronyms

Terms are given as this book uses them, following ECSS usage, with the NASA equivalent where it differs. Definitions are paraphrased; the standards cited in each chapter are authoritative.

## E.1 Terms

**Acceptance review (AR).** The review at which the customer accepts a flight item on the evidence of its end item data package. NASA's nearest equivalents are the pre-ship review and the flight readiness review.

**Alert.** A notice circulated beyond one project that an item, part, material or process has a non-random problem that may affect other users (ECSS-Q-ST-10C Rev.1 cl. 5.2.9).

**Availability.** The probability that an item is able to perform its function at a given time; for a single spacecraft without repair it reduces to reliability and the time spent in safe modes.

**Bathtub curve.** The hazard rate of a population plotted against age: falling (infant mortality), roughly constant (random failures), then rising (wear-out).

**Category (software criticality).** A to D, assigned under ECSS-Q-ST-80C Rev.2 Annex D from the category of the function the software serves (I to IV) and the compensating provisions available.

**Cold standby (cold redundancy).** A spare that is switched off until needed; it may fail while dormant at a fraction $d$ of its operating rate.

**Common-cause failure (CCF).** A single event or condition that fails several redundant items at once; modelled in this book by the β-factor.

**Compensating provision.** A design feature or operational procedure that prevents a failure mode from producing its effect, or reduces the effect; it must be independent of the failure it compensates.

**Configurable code.** Code executed only in certain configurations, including configurations set by parameters in a file or database (ECSS-Q-ST-80C Rev.2 cl. 3.2.6). This book treats on-board tables as configurable code.

**Coverage (switching).** The probability $c$ that a failure is detected and the switch to the spare succeeds.

**Coverage (code).** The fraction of statements, decisions or condition–decision combinations executed by tests (ECSS-E-ST-40C Rev.1).

**Critical item.** An item that needs special attention because of its criticality: for example a single-point failure, a fracture-critical item, a limited-life item, an item not meeting derating requirements (ECSS-Q-ST-10-04C Annex C).

**Criticality number (CN).** In the FMECA, the product of the severity number and the probability number (ECSS-Q-ST-30-02C).

**Declared lists.** The declared components list (DCL), materials list (DML), mechanical parts list (DMPL) and processes list (DPL): the lists of everything used in the flight product, with its approval status.

**Dependability.** The collective term for reliability, availability and maintainability, and the ECSS discipline that analyses them (ECSS-Q-ST-30C Rev.1). NASA groups the same work under reliability and maintainability.

**Derating.** Operating a part at stresses (voltage, current, power, temperature) below its rating, by a stated factor, to lower its failure rate and protect against variation.

**Disposition.** The decision on a nonconforming item: return to supplier, use as is, rework, repair or scrap (ECSS-Q-ST-10-09C Rev.1).

**End item data package (EIDP).** The collection of manufacturing, assembly, integration and test records that accompanies a deliverable item and supports its acceptance (ECSS-Q-ST-20C Rev.2 Annex B).

**Failure.** The termination of an item's ability to perform a required function.

**Failure mode.** The manner in which an item fails (for example open circuit, short, no output, drift).

**Fault tree analysis (FTA).** A top-down analysis from an undesired top event through logic gates to basic events (ECSS-Q-ST-40-12C, adopting IEC 61025).

**FIT.** Failures in $10^9$ device-hours.

**FMEA / FMECA.** Failure modes and effects (and criticality) analysis: a bottom-up analysis of each failure mode, its effects, detection and compensating provisions, with a criticality ranking in the FMECA (ECSS-Q-ST-30-02C).

**Functional integration failure.** Swartwout's term for a failure caused by a configuration or interface error between subsystems that a flight-like system test would have found.

**Hardware–software interaction analysis (HSIA).** The analysis of how software responds to each hardware failure and how software faults affect hardware (ECSS-Q-ST-30-02C; ECSS-Q-ST-80C Rev.2 cl. 6.2.2.8).

**Hazard (safety).** A condition with the potential to cause harm to people, property or the environment (ECSS-Q-ST-40C Rev.1).

**Hazard rate.** The instantaneous failure rate of survivors, $h(t) = f(t)/R(t)$.

**Infant mortality.** Early failures from defects present at delivery; indicated by a Weibull shape parameter below one.

**Inhibit.** An independent physical break in a hazardous function's path (for example an RF transmitter or a deployment actuator) that prevents it operating inadvertently.

**k-of-n system.** A redundant arrangement that works while at least $k$ of its $n$ units work.

**Limited-life item.** An item prone to wear-out, drift or degradation below its required performance within the storage plus mission time.

**Logbook.** The chronological record of integration and test events for a configuration item (ECSS-Q-ST-20C Rev.2 Annex C).

**Mandatory inspection point (MIP).** A point in a manufacturing or integration flow at which inspection is required before work continues, recorded on the traveller.

**MTBF / MTTF.** Mean time between failures (repairable items) / mean time to failure (non-repairable items). For a constant hazard both equal $1/\lambda$, and the probability of surviving one MTBF is $e^{-1} = 0.368$.

**Nonconformance.** A departure of an item from its specified requirements. NASA: discrepancy or problem report for the record of one.

**Nonconformance review board (NRB).** The board that classifies and disposes of nonconformances; internal (supplier) and customer NRBs (ECSS-Q-ST-10-09C Rev.1). NASA: material review board.

**Off-the-shelf (OTS) item.** An item bought from a catalogue rather than developed for the project (ECSS-Q-ST-20-10C).

**On-board control procedure (OBCP).** A sequence of commands stored and executed on board (PUS service 18).

**Product assurance (PA).** The discipline that assures a product meets its requirements through quality assurance, dependability, safety, parts, materials, processes and software assurance (ECSS-Q branch). NASA: safety and mission assurance (S&MA).

**Protoflight model (PFM).** A flight model tested to qualification levels for acceptance durations, used where no separate qualification model is built.

**Reliability.** The probability that an item performs its required function under stated conditions for a stated time, $R(t)$.

**Reliability block diagram (RBD).** A diagram of the success logic of a function in series, parallel, k-of-n and standby blocks.

**Request for waiver (RFW) / deviation (RFD).** A request to accept a departure from a requirement after (waiver) or before (deviation) the item is built.

**Retention rationale.** The documented justification for keeping a critical item in the design without change (ECSS-Q-ST-10-04C).

**Rework / repair.** Rework restores full conformance; repair makes an item usable although it no longer conforms to its original requirement.

**Severity category.** Catastrophic, critical, major, minor or negligible, the classification of the worst consequence of a failure (ECSS-Q-ST-30C Rev.1, ECSS-Q-ST-40C Rev.1).

**Single-point failure (SPF).** A failure of one item that alone causes loss of the mission or a catastrophic or critical consequence, with no compensating provision.

**Success run.** A test of $n$ trials with no failures; it demonstrates $R \ge (1 - C)^{1/n}$ at confidence $C$.

**Tailoring.** Adapting a standard's requirements to a project by keeping, changing or dropping each, with a recorded reason.

**Weibull distribution.** $R(t) = \exp[-(t/\eta)^\beta]$, with shape $\beta$ and scale (characteristic life) $\eta$.

## E.2 Acronyms

| Acronym | Meaning |
|---|---|
| AIT | Assembly, integration and test |
| AR | Acceptance review |
| AWG | American wire gauge |
| BOL / EOL | Beginning / end of life |
| CCF | Common-cause failure |
| CDR | Critical design review |
| CDS | CubeSat Design Specification |
| CIL | Critical-item list |
| CN / PN / SN | Criticality / probability / severity number |
| CoC | Certificate of conformity |
| COTS | Commercial off-the-shelf |
| CRC | Cyclic redundancy check |
| DCL / DML / DMPL / DPL | Declared components / materials / mechanical parts / processes list |
| DoD | Depth of discharge |
| DRD | Document requirement definition |
| ECSS | European Cooperation for Space Standardization |
| EEE | Electrical, electronic and electromechanical |
| EIDP | End item data package |
| EM | Engineering model |
| EPA | ESD protected area |
| ESD | Electrostatic discharge |
| FDIR | Fault detection, isolation and recovery |
| FIT | Failures in 10⁹ hours |
| FMECA | Failure modes, effects and criticality analysis |
| FTA | Fault tree analysis |
| HSIA | Hardware–software interaction analysis |
| ISVV | Independent software verification and validation |
| LLIS | Lessons Learned Information System (NASA) |
| LRR | Launch readiness review |
| MC/DC | Modified condition and decision coverage |
| MIP | Mandatory inspection point |
| MPPT | Maximum power point tracker |
| MTBF / MTTF | Mean time between failures / to failure |
| NCR | Nonconformance report |
| NCTS | Nonconformance Tracking System (ESA) |
| NRB | Nonconformance review board |
| OBC / OBCP | On-board computer / on-board control procedure |
| OTS | Off-the-shelf |
| PA | Product assurance |
| PDM | Power distribution module |
| PDR | Preliminary design review |
| PFM | Protoflight model |
| PUS | Packet utilisation standard (ECSS-E-ST-70-41C) |
| QR | Qualification review |
| RBD | Reliability block diagram |
| RBF | Remove before flight |
| RFD / RFW | Request for deviation / waiver |
| RHA | Radiation hardness assurance |
| RPN | Risk priority number |
| SEE / SEL / SEU | Single-event effect / latch-up / upset |
| SPAP | Software product assurance plan |
| SPF | Single-point failure |
| SRR | System requirements review |
| SSRI | Small Satellite Reliability Initiative (NASA) |
| TID | Total ionising dose |
| TVAC | Thermal vacuum |
