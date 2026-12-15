# Chapter 7 — EGSE and Test Software

> **Recommended background.** ECSS-E-ST-70C (Ground systems and operations), on system validation tests; ECSS-E-ST-70-32C (Test and operations procedure language); ECSS-E-ST-70-41C (Telemetry and telecommand packet utilization); ECSS-M-ST-40C Rev.1 (Configuration and information management); CCSDS 133.0-B-2, 132.0-B-3 and 660.0-B-2. O1, *Spacecraft Mission Operations*, Chapters 3, 6 and 7 describe the packet services, the mission control system and the procedures this chapter reuses; this chapter assumes them. The EOSAT-1 open simulator and mission control system are in `sim/`; their use as EGSE is summarised in this volume's TOOLS.md, Part A.

Every test in Chapters 8 to 13 is run through electrical ground support equipment (EGSE): the power supplies that stand in for the solar array, the cables that reach the spacecraft through its umbilical connector, the RF equipment that talks to its radio, the stimuli that give its sensors something to see, and the computer that sends telecommands, receives telemetry, checks limits and records what happened. The last of these, the check-out terminal, is the one that shapes the evidence. Whatever it decodes, displays, alarms and archives is what the test report will say.

The argument of this chapter, and one of the threads of the book, is that the check-out terminal should be the operations mission control system, running the operations database and, wherever possible, the operations procedures. The reasons are practical. A database that has been used for months of AIT has been tested against the real spacecraft; a database written separately for operations has been tested against nothing. A procedure that has run on the flight hardware is validated in the sense ECSS-E-ST-70 means; one that has only run on a simulator is not. EOSAT-1's open simulator suite is built to make this possible: its MCS speaks CCSDS packets and ECSS PUS services over real sockets, so the same software can face the simulator, a FlatSat or the protoflight model.

The chapter describes the EGSE of a small spacecraft, explains what it takes to run AIT and operations from one database and one procedure language, configures the open MCS as a check-out terminal, works two EOSAT-1 examples (converting a commissioning card into an automated test procedure, and deriving the AIT limit set for thermal vacuum), and closes with the configuration control of test software and a short comparison with two other open tools.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the EGSE of a small spacecraft (power, umbilical and RF special check-out equipment, the check-out terminal, stimuli) and draw its block diagram
2. Explain why the test database and procedures should be the operations database and procedures, and what it takes to make that true
3. Configure the open MCS of `sim/` as a check-out terminal: database, limit sets, procedure runner, archive
4. Convert an operations procedure into an automated test procedure with step verification, and audit it before use
5. Put test software under configuration control and validate it before it is used on flight hardware

Vendor products and open-source projects are named in this chapter as representative examples; no endorsement is implied.

---

## 7.1 What EGSE does

### 7.1.1 Power, umbilical and RF special check-out equipment

The EGSE is divided by function into special check-out equipment (SCOE, the ECSS term; NASA usage says ground support equipment or test sets) for each physical interface, plus the check-out terminal that controls them. Figure 7.1 shows the EOSAT-1 arrangement.

![Figure 7.1](figures/out/fig_v1_07_1_egse.png)

**Figure 7.1** — EGSE block diagram for EOSAT-1. The check-out terminal is the operations MCS; the SCOEs reach the spacecraft through its power, umbilical and RF interfaces; the simulator runs the same database as the software validation facility.

**Power SCOE.** On the ground a CubeSat's solar arrays see room light, so the power SCOE supplies the energy the arrays would. For EOSAT-1 it has three parts: a solar array simulator (SAS) able to reproduce the current-voltage curve of each wing and body panel and to switch it to zero for a simulated eclipse; a battery charge and discharge unit used to bring the BPX battery to its storage or flight state of charge through the umbilical; and a bench supply, current-limited, for first power-on and for powering the FlatSat. The SAS matters more than its cost suggests: Chapter 8 shows that 8 of the 14 verifications in the EPS commissioning card need it (Worked example 7.1).

**Umbilical SCOE.** CubeSats usually have a small external connector, accessible through the dispenser's access port or only before integration, that carries a debug or test link to the OBC, battery monitoring and sometimes a charge line. The umbilical SCOE bridges that link to the check-out terminal and reads the hardware status signals: RBF pin, deployment switch state, battery voltage. On EOSAT-1 the umbilical carries the same CCSDS frames as the RF link at the LOW-tier rate, which keeps the decommutation identical on both paths.

**RF SCOE.** The radio is tested over a cable from the antenna port through calibrated attenuators and a coupler to a modem that plays the role of the ground station, and later over the air through an RF hat (a small shielded enclosure placed over the antenna) or in a shielded room. For EOSAT-1 the RF SCOE covers the S-band uplink at 2025.0 MHz and downlink at 2200.0 MHz (`ttc.yaml`), at all three rate tiers, and a UHF receiver for the 437.5 MHz beacon. Radiating in the open lab is a licence question (L1); Chapter 11 sets the shielding needed.

**Special check-out equipment.** Sensors need stimuli: a star field projector or a covered tracker for the star trackers, a GPS signal simulator, a Helmholtz cage or field generator for the magnetometer and magnetorquer polarity tests, a collimated source or target for the imager, and a light source for the sun sensors. Chapter 8 shows that the stimuli decide how much of the commissioning sequence can be run on the ground.

### 7.1.2 The check-out terminal

The check-out terminal is a ground control system on a bench. It must:

- encode telecommands from a catalogue, send them on the umbilical or RF path, and track their acceptance and execution reports (PUS service 1);
- decommutate telemetry packets into parameters using the packet structures, calibrate them and check them against limits;
- run procedures step by step with verification, holds and operator decisions;
- archive everything (raw packets, decoded parameters, events, commands sent, operator actions) with time stamps from a stated clock;
- produce test reports from the archive.

This is the specification of a mission control system. The only functions a check-out terminal adds are control of the SCOEs (setting the SAS curve, reading the umbilical status lines) and a test-specific limit set. Building a separate check-out system duplicates the MCS and, worse, duplicates its database.

*[Source: ECSS-E-ST-70 (ground systems; EGSE and its relation to the mission control system); ECSS-E-ST-70-41 (PUS services); EOSAT-1 `ttc.yaml`, TOOLS.md Part A]*

---

## 7.2 One database, one language

### 7.2.1 ECSS-E-ST-70-32 and test-as-you-fly

ECSS-E-ST-70-32 [ECSS-E-ST-70-32] defines a single procedure language, PLUTO, for test and operations procedures, with the explicit aim that procedures written for AIT can be carried into operations and vice versa. The structure it imposes (preconditions, main body, watchdog, confirmation) is the one O1 Chapter 7 uses for EOSAT-1's operations cards. GSFC's "Gold Rules" [GSFC-STD-1000] express the same idea as a principle of test-as-you-fly: test the flight system in the configuration, with the commands and the software, that will be used in flight, and record every exception.

For a CubeSat team, the language matters less than the data behind it. What has to be shared is:

1. **The telecommand catalogue**: names, service and subtype, function identifiers, argument types and ranges.
2. **The telemetry catalogue and packet structures**: parameter names, identifiers, types, calibrations, the housekeeping structures (SIDs) that carry them and their periods.
3. **The event catalogue** (PUS service 5) and the on-board monitoring definitions (service 12).
4. **The limit sets**, with a clear distinction between flight limits and test limits.
5. **The procedures**.

EOSAT-1 keeps all five as configuration files in `sim/configs/eosat1/`: `commands/tc_catalog.yaml` (220 commands plus quick commands), `telemetry/parameters.yaml` (458 parameters), `telemetry/hk_structures.yaml`, `events/event_catalog.yaml`, `monitoring/s12_definitions.yaml`, `mcs/limits.yaml` and 73 procedures indexed in `procedures/procedure_index.yaml`. The MCS, the simulator and the flight software build (in the intended design) all read the same files. A change to a parameter identifier is one change, visible in one configuration-controlled place.

The cost of this arrangement falls early. The database has to exist, in a form good enough for operations, by the time the first unit is powered on the FlatSat, which is earlier than an operations team would naturally write it. The return comes late: by launch, every command and every parameter has been exercised against hardware, and the operations team receives a database with a test history.

### 7.2.2 XTCE and moving a database between tools

A team may need its database in another tool: a test centre with its own EGSE, a ground station network with its own software, a second MCS used for comparison. CCSDS 660.0-B-2, XTCE [CCSDS-660], is the open exchange format for telemetry and command definitions. The simulator suite exports EOSAT-1's database to XTCE (`sim/tools/generate_xtce.py`), and the exported file is kept in the configuration (`xtce/eosat1.xml`).

An export is only useful if it matches its source. A check that costs one script line compares the two: EOSAT-1's XTCE file contains 220 MetaCommands against 220 commands in the catalogue, with no name in one that is absent from the other, and 471 Parameter elements, of which 13 are packet-header fields (CCSDS primary header, PUS secondary header, SID), leaving 458, the number in `parameters.yaml` (C7.14, C7.15). This check belongs in the test readiness review checklist for any test that uses an imported database, because an export generated before a catalogue change is the commonest way for two tools to disagree about the same spacecraft.

XTCE carries the structure of packets and commands well. What it does not carry, or carries only through extensions, are the things that make a database usable for operations and test: the limit sets and their validity conditions (EOSAT-1's `valid_when` rules), procedure references, display layouts, the mapping of a parameter to the procedure steps that check it, and the operational notes that explain why a limit has the value it has. Problem 2 asks for a list.

*[Source: ECSS-E-ST-70-32; GSFC-STD-1000; CCSDS-660; EOSAT-1 configuration and `xtce/eosat1.xml`]*

---

## 7.3 The open MCS as EGSE

The EOSAT-1 mission control system (`sim/packages/smo-mcs`) is the check-out terminal in this book. Figure 7.2 shows the path of a test telecommand through it and back as telemetry to the test report.

![Figure 7.2](figures/out/fig_v1_07_2_dataflow.png)

**Figure 7.2** — Data flow from a test step to the test report through the EOSAT-1 MCS modules. The procedure runner sends through the TC manager; telemetry returns through the TM processor, which feeds both the archive and the runner's verification.

### 7.3.1 Commanding and verification

The TC manager (`smo_mcs/tc_manager.py`) encodes telecommands from the catalogue into PUS packets (CCSDS 133.0-B-2 [CCSDS-133]), sends them on the link, and tracks the PUS service 1 reports: acceptance (1.1), start, progress, and execution complete (1.7) or failure. A telecommand is "verified" in two senses that a test procedure must not confuse. Service 1 tells you the OBC accepted and executed the command; only the telemetry tells you the spacecraft did what the command asked. A power-line command can complete with a 1.7 report while the line's current stays at zero because the load is not connected. Every test step therefore verifies on housekeeping telemetry as well as on service 1, the same rule O1 Chapter 7 applies to operations.

### 7.3.2 Monitoring, limits and the AIT limit set

The TM processor (`smo_mcs/tm_processor.py`) decodes packets into parameters using `hk_structures.yaml` and checks each parameter against its yellow and red bands in `mcs/limits.yaml`, honouring validity conditions. The FPA temperature limit, for example, is checked only while `tcs.fpa_limits_valid` (0x0426) is 1, that is, when the payload is powered or the cooler or decontamination heater is running; otherwise the parameter is unchecked and raises no alarm.

Flight limits are set for operations, and a test campaign deliberately takes the spacecraft outside some of them. In thermal vacuum, the cold plateaus are below the flight red-low limits of some units by design (Chapter 10). An EGSE running the flight limit set in TVAC raises alarms that everyone has been told to ignore, and a team that ignores alarms for four days will ignore the one that matters. The answer is a separate, configuration-controlled AIT limit set (V1-X15), selected explicitly at test start, recorded in the test report, and removed at test end. Worked example 7.2 derives it for EOSAT-1.

The MCS has no AIT limit-set selector today. TOOLS.md records it as a request to the simulator owner (with a hardware-in-the-loop link profile and a test-report export); until it exists, the AIT set is a copy of `limits.yaml` loaded in place of the flight file, and the substitution is a configuration event recorded in the test log.

### 7.3.3 The procedure runner

The procedure runner (`smo_mcs/procedure_runner.py`) executes procedures in the canonical schema documented in `sim/docs/PROCEDURE_SCHEMA.md`: steps of type `command`, `wait`, `tlm_check`, `go_nogo` and `note`, where a command step may carry its own post-command verification. The runner supports pause, step-by-step advance, skip and abort, and logs every event. It loads procedures from three dialects; the one that matters for reuse is the Markdown adapter (`from_markdown`, implemented by `markdown_steps`), which reads the `**TC:**` lines of an operations card and turns them into command steps.

The schema documentation states plainly what the adapter does not do: it extracts telecommands in document order but does not interpret the prose, the verification text or the GO/NO-GO wording. An operations card run through the adapter becomes a command sequence with operator decisions. Its `**Verify:**` lines, which are the test's pass criteria, are left to the operator. For operations that is a defensible level of automation (O1 Chapter 7, §7.3). For a test whose report must say which criteria passed, it is not enough, and the conversion in Worked example 7.1 adds the telemetry checks.

### 7.3.4 Archive and test reports

The archive (`smo_mcs/tm_archive.py`, an SQLite store) keeps raw packets and decoded values. It is the primary test record: the test report is derived from it, and any later question about what happened during a test is answered from it. Three rules follow.

1. **The archive is never edited.** Corrections and annotations go in a separate log that references archive times.
2. **Every test run has an identifier** that appears in the archive, the as-run procedure log and the test report, together with the configuration identifiers (database version, limit set, procedure revision, flight software version) in force.
3. **Retention is planned.** The raw telemetry archive for EOSAT-1's thermal vacuum test, 143 h of chamber time (Chapter 10) at the 16 kbit/s LOW-tier rate, is 1028 MB (C7.12), and 8221 MB if the link ran at the 128 kbit/s HIGH tier throughout (C7.13). Neither is large; both must be kept, with copies, for the life of the mission, because an anomaly in orbit sends the team back to the ground test data.

The `sim/tools/tm_report.py` tool already produces between-pass summaries from an archive (packet counts, event log, housekeeping trends, flags for step changes and gaps), which is most of the raw material of a test report. What it lacks is the per-step result with time stamps, operator identity and configuration identifiers in the form ECSS-E-ST-10-03 expects of a test report; this is the third request in TOOLS.md.

---

## 7.4 Converting operations procedures into test procedures

### Worked example 7.1 — The EPS commissioning card as an automated test

**Question.** Can COM-001, the EOSAT-1 EPS power system checkout, be run as an automated functional test on the protoflight model, and what has to change?

**Inputs.** The procedure file `procedures/commissioning/eps_checkout.md` (COM-001), the telecommand catalogue, `telemetry/parameters.yaml`, and the MCS Markdown adapter `markdown_steps` from `smo_common.procedures`.

**Method.** (1) Run the adapter on COM-001 and count what it produces. (2) Parse the `**Verify:**` lines; for each, check that the parameter name and identifier agree with the telemetry catalogue, and convert the ones that state a numerical criterion and a timeout into `tlm_check` steps. (3) Classify each verification by where it can be run: on the bench with the EGSE as it is (G), on the bench with a stimulus, here the solar array simulator (S), or only in orbit (O). (4) Audit the full procedure set with `sim/tools/procedure_audit.py`. The script is `analysis/ch07_egse.py`.

**Result.**

**Table 7.1** — COM-001 converted for AIT (C7.1–C7.5).

| Quantity | Value |
|---|---|
| Steps produced by the adapter: commands / GO-NO-GO | 10 / 7 |
| `**Verify:**` lines in COM-001 | 14 |
| Verify lines convertible to `tlm_check` / left as operator checks | 7 / 7 |
| `tlm_check` steps generated (a range gives two checks) | 11 |
| Verifications on the bench / with SAS / orbit only | 6 / 8 / 0 |

Figure 7.3 shows the resulting test procedure, AIT-EPS-001.

![Figure 7.3](figures/out/fig_v1_07_3_procedure.png)

**Figure 7.3** — AIT-EPS-001, the COM-001 card rendered as canonical runner steps (CMD, GO?) with the derived telemetry checks (CHK). Generated by `figures/scripts/fig_v1_07_3_procedure.py` from `analysis/out_v1b/com001_ait.json`.

Every parameter name and identifier pair in the card agrees with the catalogue, and every verification can be run on the ground: none is orbit-only. But more than half (8 of 14) need the SAS, because they concern array output, eclipse discharge, eclipse-exit recovery and the orbit-average energy balance. With a SAS programmed with an orbit profile, the card becomes the "power balance test" of a CubeSat AIT flow; without one, only steps 1, 2 and 7 can be run.

The audit of the full set reports 73 procedures scanned and 0 findings, against a catalogue of 233 telecommand entries and 459 telemetry parameters, of which 324 are carried in housekeeping and 129 are available on demand (C7.6, C7.7).

**What the conversion exposes.** Reading the listing line by line, three problems appear that the audit did not report.

1. **Approximate criteria become exact.** COM-001 step 4 verifies `eps.power_gen` "= ~0W" at eclipse entry. A literal conversion gives `eps.power_gen == 0` (line 17 of Figure 7.3), which fails on the first noisy sample. The test procedure needs a tolerance: `eps.power_gen < 1.0` W, say, with the tolerance justified from the telemetry resolution.
2. **Order inside a step is lost.** Step 7 commands the battery heater on, verifies the bus within 5 s, commands it off and verifies again. The adapter places both commands together and the checks after them (lines 24–27), so the "under load" verification is made after the load has been removed. The test procedure must interleave the checks with the commands, which the canonical schema supports through the `verify` field of a command step.
3. **A mislabelled request.** Step 6 sends `GET_PARAM(param_id=0x0108)` with the comment "total load power". Parameter 0x0108 is `eps.eclipse_flag`, a boolean; total consumption is `eps.power_cons`, 0x0106. The same mislabelling was found and corrected earlier in COM-010, whose text records that it "read 0x0108 ... a boolean, not a wattage". The audit passes it because 0x0108 exists and is reachable: a static audit checks that references resolve, and only a reader can check that they mean what the author intended.

> **Design-review finding V1-DR-08.** COM-001 step 6 requests parameter 0x0108 (`eps.eclipse_flag`) as "total load power"; the intended parameter is 0x0106 (`eps.power_cons`). The procedure audit does not detect it.
> **Options.** (a) Correct COM-001 (owner: O1 and the simulator procedure set) and re-run its validation. (b) Add to `procedure_audit.py` a check that compares a GET_PARAM's comment or units with the catalogue entry (owner: simulator). (c) Both.
> **Recommendation.** (c). The correction is trivial; the audit rule prevents recurrence in the 72 other procedures and in the AIT procedures derived from them.

> **Design-review finding V1-DR-09.** Half of COM-001's verifications (7 of 14) are written in a form that cannot be converted into telemetry checks, and the Markdown adapter does not convert any. AIT procedures derived from operations cards therefore need a manual conversion step that is itself a source of error (items 1 and 2 above).
> **Options.** (a) Write the verification lines of operations cards in a constrained form (parameter, operator, value, tolerance, timeout) that both a person and a parser can read, and extend the adapter to emit `tlm_check` steps. (b) Keep cards as they are and maintain separate AIT procedures, accepting two documents per activity. (c) Convert by hand for AIT only and review each conversion.
> **Recommendation.** (a) for new and revised cards, (c) in the meantime; (b) defeats the purpose of one procedure set.

**Checks.** The counts are made by regular expressions on the Markdown text and by the MCS's own adapter, so they reproduce the runner's view; the classifications sum to the 14 verify lines; every parameter name-identifier pair was asserted against `parameters.yaml`. The audit was run with its output redirected to `analysis/out_v1b/procedure_audit/` because its default output path is inside `sim/`, which this volume must not modify.

### 7.4.1 A conversion procedure

Worked example 7.1 suggests a routine for every operations card that becomes a test:

1. Run the adapter and the audit; resolve every finding.
2. For each `**Verify:**` line, write the `tlm_check` (parameter, condition, value with tolerance, timeout) and place it immediately after the command it verifies.
3. Classify each step (G, S, O) and write the stimulus set-up for S steps; mark O steps as "not tested on the ground" in the verification control document, so the commissioning card that closes them in orbit is recorded (Chapter 2).
4. Add the AIT preconditions: EGSE configuration, SCOE settings, limit set, archive run identifier.
5. Run the converted procedure on the simulator first, then on the FlatSat, then on the protoflight model (§7.5).
6. Feed every change back to the operations card, so that the card and the test procedure remain one procedure.

---

## 7.5 The simulator as software validation facility, and the AIT limit set

ECSS uses "software validation facility" for the environment in which on-board and ground software are validated without flight hardware. For EOSAT-1 the simulator (`sim/packages/smo-simulator`) running the flight database plays that role. It runs every procedure before the procedure touches hardware, and its failure manager (`failure_manager.py`, `failure_catalog.py`, `scenarios/*.yaml`) injects the faults that Chapter 8 uses for FDIR tests, so that a fault-injection procedure is debugged on a model before it is repeated, where safe, on the FlatSat.

The simulator is also where the AIT limit set is checked before the thermal vacuum test.

### Worked example 7.2 — The AIT limit set for thermal vacuum

**Question.** Which EOSAT-1 flight limits will the thermal vacuum plateaus cross, and what test limits should replace them?

**Inputs.** The protoflight TVAC ranges derived in Chapter 3 from the predicted ranges (NUMBERS H3.1, H3.2): battery −5.0 °C to +32.0 °C, OBC −22.6 °C to +43.0 °C. The flight limits from `mcs/limits.yaml`: battery temperature (0x0407) red 0 °C to 45 °C, yellow 2 °C to 40 °C; OBC temperature (0x0406) red −20 °C to 70 °C, yellow −10 °C to 60 °C. On the hot side these two OBC values disagree with `tcs.yaml`, which owns the limit at +50 °C warning and +60 °C limit by the author's ruling of 15 December 2026 (S2-DR-21); the worked example keeps the `mcs/limits.yaml` values it was computed with. The AIT red-low values proposed in V1-X15: battery −10 °C, OBC −25 °C. A chamber control tolerance of ±2 K on a plateau (assumption).

**Method.** For each unit, compute the margin of each plateau against the flight limits and against the proposed AIT limits. A plateau inside the flight yellow band needs no change; a plateau outside the flight red band needs an AIT limit that sits beyond the plateau by more than the chamber tolerance, and no further than the unit's rating.

**Result.**

**Table 7.2** — TVAC plateaus against flight and AIT limits (C7.8–C7.10).

| Unit | Cold plateau | Cold minus flight red-low / yellow-low | Margin to AIT red-low | Hot plateau | Margin to flight yellow-high |
|---|---|---|---|---|---|
| Battery | −5.0 °C | −5.0 / −7.0 K | +5.0 K (AIT red-low −10 °C) | +32.0 °C | +8.0 K |
| OBC | −22.6 °C | −2.6 / −12.6 K | +2.4 K (AIT red-low −25 °C) | +43.0 °C | +17.0 K |

Both cold plateaus fall below their flight red-low limits, by 5.0 K for the battery and 2.6 K for the OBC, so the flight limit set would raise red alarms at every cold plateau. The proposed AIT red-low limits put the battery plateau 5.0 K and the OBC plateau 2.4 K inside the test band, both more than the 2 K chamber tolerance. Both hot plateaus stay inside the flight yellow band, so the high limits are unchanged.

The OBC's AIT red-low of −25 °C equals the cold rating of the iOBC-class board quoted in the limit file's own comment. The AIT limit therefore sits exactly at the rating: a reading below it is a real exceedance that stops the test. The battery's AIT red-low of −10 °C is inside the BPX discharge rating of −20 °C [GS-BPX]; the battery is held non-charging at its cold plateau because the plateau is below its 0 °C charge limit (Chapter 10).

One alarm remains expected in the TVAC campaign. If the FPA decontamination heater is exercised in the chamber, the FPA temperature exceeds its red-high of 17.5 °C by 32.5 K (C7.11). The AIT procedure for that step states the expected alarm and its duration, so that the test conductor acknowledges it against a written expectation.

**Checks.** Each margin is a subtraction of two values traced to their files; the cold-plateau shortfalls (−5.0 K battery, −2.6 K OBC) reproduce NUMBERS H3.3 and H3.4 from Chapter 3. The OBC margin of 2.4 K against a 2 K tolerance is small: if the chamber's control on that plateau is worse than ±2 K, the plateau target must move up, and that changes the test level, which is a decision for the TVAC test review (Chapter 10). Chapter 10 does move it: once the uncertainty allowance of V1-DR-04 is added, the OBC cold target becomes −25.0 °C, equal to this AIT red-low, and the 2.4 K margin falls to zero. Finding V1-DR-17 (Appendix F) records the conflict, and Chapter 14 resolves it at the TVAC test readiness review.

**Using the AIT set.** The set is a file under configuration control with its own identifier; the TVAC procedure loads it in its preconditions and restores the flight set in its close-out; the test report states which set was in force for each test run; and the AIT set never leaves the test facility. A flight-limit set modified in place for a test and forgotten is a classic way to launch with the wrong limits.

*[Source: EOSAT-1 `mcs/limits.yaml`; NUMBERS H3 (Chapter 3); V1-X15; GS-BPX]*

---

## 7.6 Configuration control of test software

A test result is evidence about the spacecraft only if the test system that produced it is known. ECSS-M-ST-40 [ECSS-M-ST-40] treats configuration identification, control and status accounting for all configuration items, and test software is one. The configuration items of the EOSAT-1 check-out terminal are:

- the MCS software version (a repository commit);
- the database files (catalogues, structures, limit sets), each with a version or hash;
- the procedure files and their revision;
- the SCOE configuration files (SAS curves, attenuator settings);
- the flight software version on the spacecraft, read back by telemetry at the start of each test.

The test report records all of them. EOSAT-1's XTCE export already carries a version string in its header (`version="1.0+fec7240fb8e6"`), the pattern to follow: a version generated from the repository state.

**How an unrecorded change invalidates a result.** Suppose the calibration of the battery temperature thermistor is corrected in `parameters.yaml` between two TVAC cycles, without a record. The archived raw counts are unchanged, but every decoded temperature from the second cycle onwards is on a different scale. A comparison between cycles, or with the thermal model, is then wrong by the size of the correction, and nobody will know unless the database version was recorded with each test run. Problem 4 asks for the full chain of consequences.

**Validating the test software.** Before a procedure or a database change is used on flight hardware it is validated in three stages:

1. **Desk check and static audit** (`procedure_audit.py`, the XTCE consistency check, and a review by a second engineer).
2. **Run on the simulator** with the flight database, including the off-nominal branches, and archive the run.
3. **Run on the FlatSat**, which exercises the real OBC, EPS and radio interfaces with engineering-model hardware.

Only then is it run on the protoflight model. The record of the three stages is the procedure's validation record, the same record O1 Chapter 7 §7.5 asks for an operations procedure.

**Redlines during a test.** A procedure that does not match the hardware on the day is changed by redline: a written, signed change to the as-run copy, approved by the test conductor and the quality representative before execution. The redline rules for EOSAT-1 are those of O1 Chapter 7 §7.6.3, with one addition for AIT: a redline that changes a safety step or a hold point needs the quality representative's signature before it is executed (Chapter 6, §6.5, shows what happens otherwise). Every redline is fed back into the master procedure, and through it into the operations card, before the next run.

---

## 7.7 Other open tools: Yamcs and COSMOS

Two open-source systems are widely used by small-satellite teams as EGSE and as mission control systems, and a reader should know where they fit.

**Yamcs**, from Space Applications Services, is a mission control framework whose mission database can be loaded from XTCE files [YAMCS-MDB]. A team that keeps its database as the controlled item, and exports it to XTCE as EOSAT-1 does, can run Yamcs against the same spacecraft for comparison or at a test centre that prefers it.

**OpenC3 COSMOS** is a command and control system used for test and operations by small-satellite teams [OPENC3-DOCS]. It uses its own definition files for commands and telemetry; moving a database into it means a conversion, with the consistency check of §7.2.2 repeated on the converted files.

The EOSAT-1 MCS is used in this book because it is the operations system of the book series, so using it as EGSE demonstrates the reuse argument directly. For a real project the choice depends on the team's skills, the support available and, above all, on whether one database can serve both AIT and operations. Problem 5 asks for a comparison against those criteria.

*[Source: YAMCS-MDB; OPENC3-DOCS]*

---

## Summary

| Topic | Main points |
|---|---|
| EGSE | Power SCOE (SAS, battery unit, current-limited supply), umbilical SCOE, RF SCOE (2025.0/2200.0 MHz, 437.5 MHz beacon), stimuli, check-out terminal |
| One database | Catalogues, structures, events, limits and procedures shared by MCS, simulator and test; XTCE export checked against source: 220/220 commands, 459 + 13 header parameters |
| MCS as EGSE | TC manager with service 1 tracking plus telemetry verification; TM processor with validity-conditioned limits; procedure runner (command, wait, tlm_check, go_nogo, note); SQLite archive |
| Conversion example | COM-001: adapter gives 10 commands and 7 GO/NO-GO; 7 of 14 verifies convertible to 11 checks; 8 of 14 need the SAS; audit 73 procedures, 0 findings; three problems found by reading (V1-DR-08, V1-DR-09) |
| AIT limit set | Cold plateaus 5.0 K (battery) and 2.6 K (OBC) below flight red-low; AIT red-low −10 °C and −25 °C give 5.0 K and 2.4 K margins; FPA decontamination alarm expected (+32.5 K) |
| Configuration control | Record MCS, database, limit set, procedure and flight software versions with every run; validate test software on simulator then FlatSat before flight hardware |
| Archive | 1038 MB for the TVAC test at 16 kbit/s; never edited; kept for the mission |

---

## Problems

1. **No umbilical.** Draw the EGSE for a CubeSat with no umbilical connector, tested only over RF. Which tests in Chapters 8 to 12 become harder, and what would you add to the RF SCOE to compensate?

2. **XTCE limits.** Export the EOSAT-1 database to XTCE (or read `xtce/eosat1.xml`) and list three items another tool would need to run AIT that XTCE does not carry in its core schema. For one of them, propose how you would carry it alongside the XTCE file and keep the two consistent.

3. **Wheel response procedure.** Write a test procedure in the canonical schema that commands a reaction-wheel torque on the FlatSat and verifies the wheel-speed response. Define the pass criteria (speed change, time, tolerance) from the 30 mN·m·s wheel momentum capacity in `aocs.yaml` and justify each.

4. **Invalidated result.** A thermistor calibration in `parameters.yaml` is corrected between two TVAC cycles without a record. Trace the consequences through the archive, the test report, the thermal model correlation and the verification control document. Which configuration record would have prevented the error?

5. **Tool choice.** Compare the EOSAT-1 MCS, Yamcs and COSMOS as EGSE for a university team, using these criteria: one database for AIT and operations, procedure automation, archive and reporting, support and documentation, and effort to adopt. Present a weighted scoring table and test the ranking's sensitivity to your weights.

6. **Archive plan.** Propose the archive naming and retention rules for EOSAT-1's TVAC campaign. Size the archive for a 14-day campaign recorded continuously at 16 kbit/s with three copies.

7. **Conversion count.** In COM-001, how many verify lines were convertible and how many `tlm_check` steps did they produce? Why is the number of checks larger than the number of convertible lines?

8. **Limit margins.** The chamber's demonstrated control on the OBC cold plateau turns out to be ±3 K. Using Table 7.2, decide whether the AIT red-low of −25 °C still works, and if not, state the two options and which owner decides.

### Answers

1. Open answer: add an RF hat or shielded enclosure for all functional tests, a battery monitor read through telemetry only, and a way to charge the battery (through the solar array simulator or a charge connector). Tests needing an unpowered spacecraft to be monitored (storage, transport) lose their status lines.
2. Examples: limit sets with validity conditions (`valid_when`), procedure references, display definitions, rationale notes. Carry them in a sidecar file keyed by parameter name and check its keys against the XTCE parameter list in the TRR checklist.
3. Open answer; the criteria should be derived from the wheel's inertia and torque in `aocs.yaml`, with a tolerance from telemetry resolution and a timeout from the HK period.
4. Decoded temperatures from cycle 2 shift by the correction; the test report compares inconsistent data; the thermal correlation in S2 is biased; a VCD item may be closed on wrong evidence. Recording the database version (hash) with each run, and treating a database change during a test as a configuration change needing approval, prevents it.
5. Open answer; the sensitivity check should show whether the ranking changes when the weight on "one database" is halved.
6. 7.3 GB for 14 days at 16 kbit/s with three copies (P7.6). Naming: test identifier, run number, date, configuration hash.
7. 7 convertible lines produced 11 checks (C7.3, C7.4); a range criterion produces two checks (lower and upper bound).
8. With ±3 K tolerance the 2.4 K margin (C7.9o) is insufficient. Either raise the OBC cold plateau target by at least 0.6 K (a test-level change, decided at the TVAC test review with S2 and S6), or move the AIT red-low below −25 °C, which is not acceptable because −25 °C is the OBC rating.

---

## References

1. ECSS, *Space engineering — Ground systems and operations*, ECSS-E-ST-70C, 31 July 2008. https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/ [ECSS-E-ST-70]
2. ECSS, *Space engineering — Test and operations procedure language*, ECSS-E-ST-70-32C, 31 July 2008. [ECSS-E-ST-70-32]
3. ECSS, *Space engineering — Telemetry and telecommand packet utilization*, ECSS-E-ST-70-41C, 15 April 2016. [ECSS-E-ST-70-41]
4. ECSS, *Space project management — Configuration and information management*, ECSS-M-ST-40C Rev.1, 6 March 2009. [ECSS-M-ST-40]
5. CCSDS, *Space Packet Protocol*, CCSDS 133.0-B-2, June 2020. [CCSDS-133]
6. CCSDS, *TM Space Data Link Protocol*, CCSDS 132.0-B-3, October 2021. [CCSDS-132]
7. CCSDS, *XML Telemetric and Command Exchange (XTCE)*, CCSDS 660.0-B-2, February 2020. [CCSDS-660]
8. NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev. I, 19 August 2025. [GSFC-STD-1000]
9. Yamcs project, *Yamcs Server Manual: Mission Database*. https://docs.yamcs.org/yamcs-server-manual/mdb/ [YAMCS-MDB]
10. OpenC3, *COSMOS documentation*. https://docs.openc3.com/docs/getting-started/requirements [OPENC3-DOCS]
11. GomSpace, *NanoPower BPX 100 Wh datasheet*, document 1076870 v1.1.0, 2025. [GS-BPX]
