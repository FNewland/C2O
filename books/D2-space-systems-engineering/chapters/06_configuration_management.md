# Chapter 6 — Configuration Management and Change Control

> **Recommended background.** ECSS-M-ST-40C Rev.1, *Configuration and information management*; ECSS-Q-ST-10-09C Rev.1, *Nonconformance control system*; NASA Systems Engineering Handbook, §6.5 (Configuration Management). Chapter 5 of this book (interfaces as controlled documents) and Chapter 2 (the requirement baseline). For the operations side of configuration control, *Spacecraft Mission Operations* (O1), Chapters 7 and 12.

CDR, 17 March 2025. Among the review item discrepancies on the EOSAT-1 table is one that a reviewer from the propulsion team wrote almost as an aside: the natural decay lifetime that justified the project's "no deorbit capability" decision was computed at 450 km, and the spacecraft has been designed for a 513 km orbit since June 2024. The orbit change went through the change board nine months earlier, with an impact analysis that looked at the ΔV budget (it improved), the imager's ground sample distance (it degraded slightly) and the link (it lost under a decibel). Nobody re-ran the disposal analysis. At 513 km the spacecraft would take about 14 years to re-enter at solar minimum.

Configuration management is the discipline that would have caught that, and the discipline that makes it possible to say, at any moment, what the spacecraft is: which requirements, which design, which software, which parameter values, and which approved departures from them. This chapter sets out what configuration management controls, how a change moves from a request to a new baseline, how deviations, waivers and nonconformances differ, how status accounting and audits keep the record honest, and how the same discipline applies to models, software and YAML files kept in Git. It closes with the Hitomi loss, an in-flight configuration change that bypassed every check, and with EOSAT-1's own configuration history: five real rulings recorded in the simulator's configuration files, replayed here as change requests with their effect on every budget.

## Learning objectives

By the end of this chapter, you will be able to:

1. Identify the configuration items of a spacecraft project and define the baseline established at each review from SRR to ORR.
2. Run a change through request, impact analysis, board decision and baseline update, and distinguish a deviation, a waiver and a nonconformance.
3. Keep configuration status accounting and plan functional and physical configuration audits.
4. Apply configuration management to models, software and YAML configuration under Git, including generated documents and number logs.
5. Quantify the impact of a change on the mass, power and ΔV budgets and identify the analyses a change must trigger.

---

## 6.1 What configuration management controls

### 6.1.1 Configuration items and the configuration item list

ECSS-M-ST-40C Rev.1 organises configuration management into identification, control, status accounting and verification (audit), supported by information and documentation management [ECSS-M-ST-40]. NASA's handbook describes the same four activities as part of its configuration management process [NASA-SEH, §6.5]. They answer four questions:

- **Identification.** What is under control, and how is each item and each version of it named?
- **Control.** How does an item change, who decides, and how is the decision recorded?
- **Status accounting.** What is the approved configuration now, which changes are open, and which departures have been accepted?
- **Verification and audit.** Does the product, as built and tested, match the documented configuration?

A **configuration item** (CI) is an element whose uncontrolled change would affect another element or the project's ability to meet its requirements. The test is practical: if changing it without telling anyone could break something someone else owns, it is a CI. For EOSAT-1 the CIs fall into five groups.

**Table 6.1** — EOSAT-1 configuration item groups, with examples and the identifier each carries.

| Group | Examples | Identifier |
|---|---|---|
| Requirements and specifications | Mission and system requirements (MR, SR), subsystem specifications, IRDs | Document number and issue |
| Interface documents | ICDs of Chapter 5 (IF-EPS-PL-01 …) | Document number and issue; both signatures |
| Hardware | The product-tree items of Chapter 8 (1210 deployable wings, 1230 battery …) | Part number, serial number, model (EM, PFM); for a bought unit also the option-sheet issue as ordered and the firmware version |
| Software and data | Flight software, ground software, TM/TC database, on-board parameter tables, `sim/configs/eosat1/**` | Version tag; file digest |
| Analyses and models | Budgets, thermal model, link budget scripts, SysML model, number log | Script version and the configuration digest it ran on |

*[Source: ECSS-M-ST-40C Rev.1; NASA SEH §6.5; grouping is this book's]*

The **configuration item data list** records, for each CI, its identifier, its current version and the documents that define it. On a student project this is a table in the repository, generated where possible. Granularity is a decision: a CI list that names every resistor drowns the team, and one that names only "the spacecraft" controls nothing. A useful rule for a CubeSat is one CI per product-tree item at level 3 (Chapter 8), one per controlled document, and one per software build.

A bought unit needs more than its part number to be identified. Catalogue boards are sold by option sheet: the same part number covers variants that differ in which supply pins are populated, the address on a shared bus, whether pull-up resistors and a termination are fitted, and how the mounting holes are tied to 0 V. Two boards with one part number and different option sheets are different configuration items, and so are two boards that differ only in firmware. The CI record of a bought unit therefore holds the as-ordered configuration (the option sheet, with its issue), the firmware version as delivered and as flown, and the vendor ICD revision the options refer to. A change to any of them after the baseline, including a firmware update offered by the vendor, is a change request like any other, because it can alter an interface another unit depends on. The physical configuration audit before acceptance checks the as-built unit against that record: the label, the option sheet, the measured state of the options that can be measured without powering the board (D4 §15.5.1), and the firmware version read back.

### 6.1.2 Baselines from SRR to ORR

A **baseline** is the set of CI versions approved at a review, against which later work is measured. D2 uses five (X-10), and Figure 6.3 shows the items each one brings under control.

![Figure 6.3](figures/out/fig_d2_06_3_baselines.png)

**Figure 6.3** — The five EOSAT-1 baselines and examples of the configuration items each brings under control: functional (SRR), allocated (PDR), design (CDR), as-built (AR) and operational (ORR).

*[Source: EOSAT1_EXTENSIONS.md X-10; `figures/scripts/fig_d2_06_3_baselines.py`]*

- **Functional baseline, at SRR.** What the system must do: mission and system requirements, the launch mass requirement, the interface identification. A change to it changes the agreement with the customer.
- **Allocated baseline, at PDR.** How the requirements are divided among the subsystems: specifications, IRDs, budgets and allocations, ICDs at issue 1.
- **Design baseline, at CDR.** The build-to definition: drawings, models, the subsystem configuration files, ICDs at issue 2, flight software requirements. After CDR a change costs hardware.
- **As-built baseline, at AR.** What was built and tested: measured mass and power, the flight software build, the accepted deviations and waivers, closed nonconformances.
- **Operational baseline, at ORR.** What the operations team will fly with: procedures (73 cards for EOSAT-1), the TM/TC database, the on-board parameter tables, the number log.

Between baselines the design evolves under a lighter regime, sometimes called the developmental configuration. Changes there are still recorded and assessed, but they are approved by the system engineer and need not go to the full board unless they touch a baselined item.

---

## 6.2 Change control

### 6.2.1 Change request, change proposal, impact analysis

A change to a baselined CI starts with a **change request**: what is to change (the CI and its current version), why (the problem, the opportunity or the external event) and who raises it. This book numbers EOSAT-1's requests ECR-nnn. The request becomes a **change proposal** when the affected parties have worked out the change itself and its impact. ECSS-M-ST-40C Rev.1 defines the change control process that both documents serve [ECSS-M-ST-40].

The impact analysis is the part that decides whether change control works. It answers, for each change:

1. **Which requirements** are affected, upward and downward through the trace (Chapter 2).
2. **Which interfaces**: every ICD line whose value moves (Chapter 5).
3. **Which budgets**: mass, power, ΔV, data, link, pointing, with the new margin of each against its policy (Chapter 7).
4. **Which analyses** must be re-run because their inputs changed, even if their outputs are expected to be unaffected.
5. **Which verification** must be repeated or added, and which evidence already collected is invalidated.
6. **Cost and schedule**, including hardware already bought and tests already run.

Item 4 is where the EOSAT-1 orbit change failed. The impact analysis listed the budgets that obviously depend on altitude and missed one that depends on it through a chain: altitude sets atmospheric density, density sets decay lifetime, and lifetime was the evidence for an earlier decision. A check that would have caught it is mechanical. Every analysis in the project records its inputs, and a change to any input flags every analysis that used it. Worked Example 6A shows the result for all five EOSAT-1 changes, and Section 6.4 shows how a Git repository with scripted analyses makes the flagging automatic.

Changes are classified by their effect. A change that affects form, fit, function, an interface, safety, cost or a contractual commitment is a major change and goes to the change control board; a change that affects none of these (a corrected typing error in a drawing title block, an internal process improvement) is a minor change and can be approved at a lower level. The classification is itself recorded, so that an auditor can check that nothing major was waved through as minor.

### 6.2.2 The change control board

The **change control board** (CCB) decides on major changes. On EOSAT-1 it is chaired by the system engineer, with the subsystem leads affected by the change, the product assurance manager and, for any change with cost or schedule impact, the project manager. Figure 6.1 shows the path of a change through the roles.

![Figure 6.1](figures/out/fig_d2_06_1_change_flow.png)

**Figure 6.1** — EOSAT-1 change process as a swim-lane: the originator raises a request; the configuration manager logs, numbers and classifies it; the affected leads analyse its impact; the board (system engineer in the chair, with the product assurance and project managers) approves, rejects or defers it; the configuration manager updates the baseline and the status record; the leads implement and verify; the request is closed and every holder of an affected document notified.

*[Source: ECSS-M-ST-40C Rev.1 change process; roles from EOSAT-1's SEP (Chapter 3); `figures/scripts/fig_d2_06_1_change_flow.py`]*

The board can approve, approve with conditions, reject or defer. Each decision is minuted with its reason, the conditions, the owner of each action and the baseline version that results. A board that controls the configuration before changes are made, instead of recording them afterwards, keeps the following habits.

- **The board sees the impact analysis before the meeting**, and the analysis lists the analyses re-run as well as the budgets affected.
- **The product assurance manager has a voice independent of the project manager** (Chapter 3), so that a change with a safety or quality effect cannot be approved on schedule grounds alone.
- **Implementation is verified and the request closed**, with every holder of an affected document notified. A change approved but not implemented, or implemented in one file and not in its copies, is a configuration error waiting to be found. EOSAT-1's cooler line (DCR-004 below) is that case.

### 6.2.3 Deviations, waivers and nonconformances

Not every departure from a requirement is a change to it. ECSS distinguishes three cases that a student team often merges.

**Table 6.2** — Deviation, waiver and nonconformance: when each arises, what is decided, and the EOSAT-1 example.

| Term | When it arises | What is decided | Record | EOSAT-1 example |
|---|---|---|---|---|
| Deviation (request for deviation, RFD) | Before the item is built: the design will not meet a requirement, and the project proposes to accept the departure | Accept a planned departure for a stated item, quantity or period; the requirement stays | RFD with rationale, risk and any compensating measure | Wet mass 12.378 kg against SR-MASS-001 at 12.00 kg (Worked Example 6C) |
| Waiver (request for waiver, RFW) | After the item is built or tested: it does not conform, and the project proposes to accept it as it is | Accept an as-built departure for a stated item | RFW, normally arising from a nonconformance disposition | Continuous imaging fails the power balance (−2.2 %), accepted with an operating rule (Chapter 7, Problem 7.9) |
| Nonconformance (NCR) | A product, process or document is found not to meet its requirement | Disposition: for example use as is, rework, repair or scrap; root cause and corrective action | NCR through the nonconformance review board | An eps.yaml value that disagreed with payload.yaml and tcs.yaml (DCR-004) |

*[Source: ECSS-M-ST-40C Rev.1 (RFD, RFW); ECSS-Q-ST-10-09C Rev.1 (nonconformance control, review board, dispositions)]*

A deviation or waiver leaves the requirement in place and records an accepted exception to it. A change alters the requirement for everyone, from then on. When the same departure would be needed on every unit and for the whole mission, the honest instrument is usually a change to the requirement; a deviation that never expires is a change that nobody wanted to argue for. ECSS-Q-ST-10-09C Rev.1 runs nonconformances through a review board that decides the disposition and, where the disposition is "use as is" or "repair" against a requirement, leads to a waiver request [ECSS-Q-ST-10-09]. D4, *Product Assurance and Reliability*, treats the nonconformance system in depth.

---

## 6.3 Status accounting and audits

**Status accounting** is the running record of the approved configuration: for each CI, its current version, the changes incorporated, the changes open, and the deviations and waivers that apply. It is an active record, consulted before every review and every test, and it answers the question "what version of what is authorised today?" in minutes. A status record that has to be reconstructed before each review is only an archive.

The most useful status-accounting check on a small project is reconciliation: sums that must agree, copies that must match, references that must resolve. Three examples on EOSAT-1:

- The **mass budget's items must sum to its total**. Worked Example 6B shows that they do not.
- **Every copy of a value must equal its source.** The configuration's own consistency tests check that the bus-protection voltages in five files equal the single source in `simulation.yaml`, and that every quoted ground sample distance equals the value computed from the optics and the orbit.
- **Every document reference must name an existing issue.** An ICD that cites a superseded specification is a status-accounting defect even if no value differs.

**Audits** confirm that the product matches its documentation. The NASA handbook describes two [NASA-SEH, §6.5]. The **functional configuration audit** (FCA) checks that the product has met its functional and performance requirements: every requirement in the verification control document is closed with evidence (Chapter 13). The **physical configuration audit** (PCA) checks the product against its as-built documentation: part and serial numbers, software versions and checksums, drawings against hardware. On EOSAT-1 the FCA and PCA are evidence items for the acceptance review; Problem 6.5 asks you to write the checklist.

---

## 6.4 Configuration management of models, software and data

### 6.4.1 Git as a configuration system: tags, branches, reviews

A Git repository provides most of the mechanics of configuration management without extra tools. Every file has a full history; every state of the repository has a unique identifier (the commit hash); a **tag** gives a name to the state approved at a review; a **branch** holds a proposed change; a **merge request** (or pull request) holds the change proposal with its discussion and approvals. Mapped onto the ECSS activities:

**Table 6.3** — Configuration management activities and their Git mechanics, as EOSAT-1 uses them.

| Activity | Git mechanism | EOSAT-1 rule |
|---|---|---|
| Identification | File paths, commit hashes, tags | One tag per baseline: `eosat1-SRR`, `eosat1-PDR`, `eosat1-CDR`, `eosat1-AR`, `eosat1-ORR` |
| Change request and proposal | Issue, branch, merge request | Branch `ecr-nnn-<slug>`; the merge request carries the impact analysis |
| Board decision | Approvals on the merge request; protected main branch | Merge only with the approvals of the affected owners and the system engineer |
| Status accounting | Log, diff between tags, generated reports | Number log and budget reports regenerated on every merge |
| Verification | Continuous integration: tests and analysis scripts | Consistency tests and budget closures must pass before merge |

The rule that turns version control into configuration management is that **the main branch only changes through approved merge requests**, and that the continuous-integration checks include the analyses whose inputs the change touched. EOSAT-1's simulator repository already does part of this. `sim/tools/power_budget.py` exits with a non-zero status if the worst-beta margin ratio falls below 1.10 or if the nominal profile sheds load, so that, in its own words, continuous integration and not a person owns the closure claim; `tests/test_content/test_sim_consistency.py` fails when a copied value drifts from its source. Chapter 13 develops this into continuous verification.

### 6.4.2 Generated documents and number logs

A document that quotes a number copied by hand from an analysis is a second source of that number, and the two will drift. The defence is to generate: the analysis writes its results to a file, the document reads them, and both carry the identifier of the configuration they were produced from.

O1 does this with its number log. `books/O1-spacecraft-mission-operations/scripts/number_log.py` walks the configuration, computes every derived number the book quotes, and writes `numbers.json` and `NUMBER_LOG.md` stamped with the commit they came from (2373ae0 for the log D2 uses). Every number in O1, and every EOSAT-1 number in this book that comes from O1, can therefore be traced to a file, a key and a commit.

For the same reason, every analysis script in this book's `analysis/` folder reads the configuration directly and writes its results to a JSON file, and the chapter text quotes the script's output. A configuration manifest completes the record. Worked Example 6D builds one.

---

## 6.5 Configuration in flight: on-board parameters and the Hitomi loss

Configuration management does not end at launch. In operations, the configuration items that change most often are on-board software patches and parameter tables, and they change under time pressure, often while the spacecraft is out of contact. JAXA's report on the loss of the X-ray astronomy satellite Hitomi (ASTRO-H) on 26 March 2016 is the clearest public account of what an uncontrolled parameter change can do [HITOMI].

The sequence, as the report gives it, began with an attitude determination problem: after a manoeuvre, the star tracker's data were rejected and the inertial reference unit's bias estimate stayed wrong, so the attitude control system believed the spacecraft was rotating when it was not. Its attempts to correct the false rate built up momentum in the reaction wheels; magnetic unloading could not remove it; and when the momentum passed its limit the spacecraft entered a thruster-based safe hold. The thruster control parameters used in that mode were wrong. They had been updated after the extensible optical bench was deployed, because the mass properties had changed; the report states that this update was not in the pre-launch operational documents, that the parameters were generated with developer tools that had no operational manuals or training, that a sign conversion was skipped during manual entry, and that the parameters were not checked on the simulator before they were uploaded on 28 February [HITOMI]. Firing in unintended directions, the thrusters accelerated the rotation until the solar array paddles and the optical bench broke away.

Read as configuration management, the report describes a CI (the safe-hold thruster parameters) that was changed:

- **without a change request**, because the need for the change was not anticipated in the operational documents;
- **without an impact analysis or independent verification**, because the simulator check was not performed and there was no final operational-readiness check;
- **with tools that were not themselves under control**, because the developer tools had no manuals or training;
- **into a mode that is used only in an emergency**, so the error stayed dormant for a month.

The countermeasures are the ones this chapter has built. On-board parameter tables are configuration items of the operational baseline. A change to one is a change request with an impact analysis, a generated table (never one typed by hand), a check on the simulator or a high-fidelity model with the new values, an independent review of the numbers and of the sign conventions, and a record in the status accounting. Chapter 14 turns this into EOSAT-1's in-flight parameter change procedure; the risk appears in the register as R-07 (X-09).

*[Source: HITOMI (JAXA, 24 May 2016)]*

---

## 6.6 EOSAT-1's configuration history

### 6.6.1 Worked Example 6A: the six rulings as change requests

The EOSAT-1 configuration files record real design changes, each in a comment next to the key it changed, with the reason and the ruling. D2 dates them inside the project schedule (X-07) as change requests (Table 6.4; the dating is a D2 extension, EOSAT1_EXTENSIONS.md). The SRR state is reconstructed from the values the comments say were replaced.

**Table 6.4** — EOSAT-1 configuration changes as change requests, dated inside the X-07 schedule.

| ID | Change (configuration evidence) | Raised | Board | Class |
|---|---|---|---|---|
| ECR-001 | Imager re-ruled to a wide-field 8192-pixel pushbroom, 84.5 mm focal length, for the 240 km swath; image size 800 MB → 4 MiB (`payload.yaml`, defect #82) | 2024-04-22 | 2024-05-06 | Major (function, interfaces) |
| ECR-002 | Declared orbit 450 km → 513 km, the mean altitude of the rideshare orbit (`mission.yaml`, `prop.yaml`) | 2024-06-03 | 2024-06-24 | Major (mission) |
| ECR-003 | OBC line 15 W → 6 W (OBC 3 W + PDU/EPS housekeeping 3 W) (`eps.yaml`) | PDR RID, 2024-07-15 | 2024-09-09 | Major (budget, interface) |
| DCR-004 | FPA cooler line restored 10 W → 15 W in `eps.yaml` after a consistency check found it differed from `payload.yaml`, `tcs.yaml` and the manual | CDR pack check, 2025-02-17 | 2025-02-24 | Documentation correction through an NCR |
| ECR-005 | "No deorbit capability" reversed: a 34.3 m/s disposal burn added to the ΔV budget (`prop.yaml`, ruling of 2026-10-30 in the as-flown history) | CDR RID, 2025-03-17 | 2025-04-28 | Major (requirements, budgets, operations) |
| ECR-006 | LMP-103S monopropellant module (a controlled good in Canada) replaced by an NPT30-I2-class iodine gridded-ion thruster: 0.378 kg of solid iodine, 0.80 mN, 1165 s, about 0.82 kg dry against 1.15 kg (`prop.yaml`, `tcs.yaml`, ruling of 2026-12-04 in the as-flown history) | Export-control review, 2025-05-19 | 2025-06-23 | Major (requirements, budgets, interfaces, operations) |

*[Source: comments in sim/configs/eosat1/subsystems/payload.yaml, eps.yaml, prop.yaml, tcs.yaml, mission.yaml; docs/compliance/EOSAT1_IODINE_BASELINE.md; dates: D2 extension (EOSAT1_EXTENSIONS.md)]*

**Inputs.** For states S0 to S5, the former module as `prop.yaml` described it before ECR-006 (`analysis/_former_prop.py`): dry mass 12.0 kg, propellant 0.400 kg, mean specific impulse 208 s; impulsive ΔV lines (disposal 34.3, SMA/LTAN biasing 3.0, collision avoidance 0.6, commissioning 1.0, eccentricity control 1.5, drag make-up 15.1 m/s for two years at 513 km and 42.6 m/s at 450 km); the project's rule of +5 % Phase C margin followed by +10 % operations reserve; natural decay 1.7 yr (mean) and 4.8 yr (solar minimum) from 450 km, 5.0 and 14.2 yr from 513 km, 1.5 and 4.2 yr after the disposal burn. For S6, the iodine thruster of the current `prop.yaml`: 0.378 kg of iodine at 1165 s and the low-thrust ΔV lines, in which eccentricity control (1.62 m/s) and disposal (35.60 m/s) carry the losses of flying them as 20-minute arcs. From O1's number log: EOL generation 45.1 W at the worst beta angle and the nominal-imaging load of 26.5 W. From `power_budget.py`: in the nominal-imaging profile the cooler runs from 300 s to 1600 s of each orbit. From `payload.yaml`: the old imager (5000 pixels of 20 µrad) and the new optics.

**Method.** Recompute every budget for seven states: S0 at SRR and S1 to S6 after each change, holding everything else at its value in that state. The ΔV required is

$$\Delta v_{req} = 1.05 \times 1.10 \times \sum \Delta v_i$$

the capability is $I_{sp} g_0 \ln(m_{wet}/m_{dry})$, 66.9 m/s for S0 to S5 and 354.3 m/s for S6, and the power margin is $(P_{gen} - P_{load})/P_{gen}$. A line that is always on changes the orbit-average load by its full value; the cooler changes it by its power times its duty, $1300/5669 = 0.2293$ of an orbit.

**Result.** Table 6.5 and Figure 6.2.

**Table 6.5** — EOSAT-1 budgets after each change. ΔV under the EOSAT-1 rule; power margin against EOL capability at the worst beta angle; decay lifetime from `prop.yaml`.

| State | ΔV required (m/s) | ΔV margin (m/s) | Load (W) | Power margin (%) | GSD (m) | Swath (km) | Image dump at 128 kbit/s (s) | Life, mean / solar min (yr) | SR-EOL-001 (< 5 yr) |
|---|---|---|---|---|---|---|---|---|---|
| S0 SRR | 56.2 | +10.6 | 34.35 | 23.8 | 9.0 | 45.0 | 50 000 | 1.7 / 4.8 | met |
| S1 ECR-001 | 56.2 | +10.6 | 34.35 | 23.8 | 29.3 | 239.9 | 262.1 | 1.7 / 4.8 | met |
| S2 ECR-002 | 24.5 | +42.4 | 34.35 | 23.8 | 33.4 | 273.5 | 262.1 | 5.0 / 14.2 | **not met** |
| S3 ECR-003 | 24.5 | +42.4 | 25.35 | 43.8 | 33.4 | 273.5 | 262.1 | 5.0 / 14.2 | **not met** |
| S4 DCR-004 | 24.5 | +42.4 | 26.50 | 41.2 | 33.4 | 273.5 | 262.1 | 5.0 / 14.2 | **not met** |
| S5 ECR-005 | 64.1 | +2.8 | 26.50 | 41.2 | 33.4 | 273.5 | 262.1 | 1.5 / 4.2 | met |
| S6 ECR-006 | 65.75 | +288.6 | 26.50 | 41.2 | 33.4 | 273.5 | 262.1 | 1.5 / 4.2 | met |

*[Source: `analysis/ch06_change_impact.py`]*

![Figure 6.2](figures/out/fig_d2_06_2_change_timeline.png)

**Figure 6.2** — EOSAT-1 change history against the reviews: ΔV margin (top) and EOL power margin (bottom) after each change. The orbit change multiplies the ΔV margin by four; the disposal change takes it to +2.8 m/s and the propulsion change to +288.6 m/s, drawn at the top of the scale. The OBC rebalance adds 20 points of power margin; the cooler correction gives back 2.5.

*[Source: `analysis/ch06_change_impact.py`; `figures/scripts/fig_d2_06_2_change_timeline.py`]*

Reading the table change by change:

- **ECR-001** fixed a function (the old imager's 45 km swath could not meet the 240 km requirement) and a data interface: an 800 MB image would have needed 50 000 s, nearly 14 hours, of HIGH-rate contact to downlink. The GSD went from 9.0 m to 29.3 m, the price of the swath.
- **ECR-002** removed 27.5 m/s of drag make-up (42.6 to 15.1 m/s), which raised the ΔV margin from +10.6 to +42.4 m/s, and moved the GSD to 33.4 m. It also raised the natural lifetime at solar minimum from 4.8 to 14.2 years, so the evidence for SR-EOL-001 disappeared. The impact analysis did not see this.
- **ECR-003** removed 9 W from an always-on line. The power margin rose by exactly $9/45.1 = 20.0$ points, a check that the script asserts.
- **DCR-004** corrects a record and leaves the design as it was: the cooler had always drawn 15 W, and `eps.yaml` alone billed it at 10 W. The budget had been 1.15 W optimistic on orbit average for as long as the error stood (5 W × 0.2293).
- **ECR-005** restored compliance with SR-EOL-001 (4.2 years at solar minimum after the burn) at the cost of 39.6 m/s of required ΔV, leaving +2.8 m/s (+4.3 %). The disposal burns used 0.211 kg of the 0.400 kg load, after 0.145 kg for the active phase, leaving 0.044 kg.
- **ECR-006** replaced the propulsion module. The required ΔV rose by 1.65 m/s, to 65.75 m/s, because two lines are now flown as arcs that lose part of their effect (arc efficiencies 0.928 for eccentricity and 0.964 for disposal), and the capability rose from 66.9 to 354.3 m/s. The propellant record changed in kind. At 213 mg of iodine per arc, the simulator's figure with start-up and cool-down losses (design note §11), the active phase takes 58.6 g in 275 arcs and disposal 97.8 g in 459 arcs; with the 19 g residual, 202.6 g of the 378 g remain. ΔV stopped being the quantity to watch. The impact analysis had to cover the 848 thruster starts against the 109 of the published qualification, the 82 W propulsion line and its harness, the module temperature in an arc and the 113 mm unit in a 100 mm body (Chapter 7; findings S5-DR-16, S2-DR-19, S3-DR-27, S1-DR-11). It changed SR-DV-001 and missed the two child requirements written for the former module (D2-DR-20, Chapter 2), the same kind of gap as D2-DR-05 below.

**Sanity check.** State S5 reproduces the former module's budget (ΔV required 64.1 m/s, margin +2.8 m/s), and S6 reproduces the numbers computed independently on the current configuration by `00_baseline_check.py` (65.75 m/s required, +288.6 m/s; power margin 41.2 %); the script asserts all three. The 513 km drag line was re-derived from the inputs in `prop.yaml`: $a_D = \rho v^2/(2B) = 6.45\times10^{-13} \times 7605^2 / (2 \times 77.9) = 2.394\times10^{-7}$ m/s², which over two years gives 15.1 m/s. The disposal line was re-derived by vis-viva for a perigee lowered from 513 km to 390 km (34.32 m/s), and the ballistic coefficient as $12.0/(2.2\times0.07) = 77.9$ kg/m².

> **Design-review finding D2-DR-05.** *Impact analysis of ECR-002 did not re-run the disposal analysis.* The orbit change moved the natural lifetime at solar minimum from 4.8 to 14.2 years, invalidating the evidence for SR-EOL-001 and for the "no deorbit capability" decision, and the gap stood for nine months until a CDR RID found it (in the as-flown configuration history it was found only after launch, by the ruling of 2026-10-30). It also missed the imager line rate (D2-DR-03, Chapter 5). **Options.** (a) Make every analysis script declare its configuration inputs and have continuous integration flag every analysis whose inputs a merge request touches (preferred; implemented in D2's `analysis/` scripts by reading the configuration directly); (b) add a mandatory "analyses re-run" section to the change proposal template; (c) both. **Owner:** system engineer.

### 6.6.2 Worked Example 6B: the status-accounting audit finds 1.10 kg

**Inputs.** `prop.yaml` and `aocs.yaml` give the dry mass as 12.0 kg. `tcs.yaml` splits it into thermal nodes and states in a comment that the structure node is the 12 kg budget minus every unit listed. The battery node is given as a heat capacity, from which its mass is recovered: 0.5 kg of cells at 900 J/(kg·K) plus 0.1 kg of aluminium at 896 J/(kg·K) (539.6 J/K against the configured 540). The iodine propulsion unit is taken as its brochure wet mass, 1.2 kg, less the 0.378 kg of iodine in `prop.yaml`, 0.822 kg dry. `tcs.yaml` gives it two nodes, a 600 J/K body and a 200 J/K reservoir holding the iodine at 145 J/(kg·K), which give (600 + 200 − 0.378 × 145)/896 = 0.832 kg as a check.

**Method.** Sum the nodes and compare the sum with the configured total.

**Result.** Structure 3.20, body panels 1.49, wings 2.14, OBC 0.35, battery 0.60, TT&C 0.30, payload 1.10, AOCS 0.90 and propulsion 0.822 kg sum to **10.90 kg**. The configured dry mass is 12.0 kg, so **1.10 kg (9.1 %)** is not assigned to any item. Of this, 0.77 kg is the gap the nodes already had with the former 1.150 kg module, and 0.33 kg is the mass the iodine unit saves, which `prop.yaml` holds as unallocated margin so that the 12.0 kg dry allocation, the ballistic coefficient and every decay figure stay as they were. If the structure node were really the remainder, as its comment says, it would be 4.30 kg.

**Sanity check.** The two routes to the propulsion dry mass agree within 0.01 kg (0.822 and 0.832 kg; the 200 J/K reservoir node is a rounded value), and the recovered battery mass agrees with the 500 g BPX figure quoted in `eps.yaml`. Apart from the 0.33 kg saving, the gap lies in what the nodes omit (UHF beacon and antenna, GPS receiver, magnetometer, fasteners, balance mass).

D2 carries the 1.10 kg as an explicit "unallocated" line at maturity category D (X-01), so the budget sums to its total and the line is visible at every review until it is itemised. The series baseline adopts the same reading and teaches it as a mass-accounting finding [EOSAT1_SERIES_BASELINE].

> **Design-review finding D2-DR-06.** *Mass budget items do not sum to the configured dry mass.* The thermal-node masses sum to 10.90 kg against 12.0 kg; the comment that the structure is the remainder is false by 1.10 kg (0.77 kg before ECR-006). **Options.** (a) Carry an unallocated line of 1.10 kg at category D and itemise it by CDR (D2's choice, X-01), keeping the 0.33 kg propulsion saving visible as its own sub-line; (b) raise the structure node to 4.30 kg, which hides the unknown items inside the structure and changes the thermal model's capacitance; (c) itemise now from the unit datasheets. **Owner:** system engineer, with S1 and S2 for the thermal-model consequence.

*[Source: `analysis/ch06_change_impact.py` §6B; tcs.yaml, prop.yaml, aocs.yaml, eps.yaml; ThrustMe NPT30-I2-1U brochure via the design note EOSAT1_IODINE_BASELINE.md §2.1]*

### 6.6.3 Worked Example 6C: request for deviation on SR-MASS-001

**Inputs.** SR-MASS-001: wet mass ≤ 12.00 kg, the CDS 6U typical maximum, placed in the functional baseline at SRR. Predicted wet mass 12.378 kg; CDS Rev 14.1 §2.2.10.1 allows a mission-specific evaluation of larger masses by the launch provider [CDS-14.1]; the series baseline's dispenser slot limit is above the CDS figure (V2 owns the value).

**Method and result.** The RFD, raised at PDR, contains:

1. **Requirement and item**: SR-MASS-001; the EOSAT-1 PFM; the whole mission.
2. **Departure**: wet mass 12.378 kg, exceeding the requirement by 0.378 kg (3.2 %); with the PDR system margin the predicted mass is 14.96 kg (Chapter 7).
3. **Reason**: the propulsion module and the custom imager added in Phase B; no dry mass can be removed without losing a function; iodine can be off-loaded only down to the 69 g that SR-DV-001 needs, which still leaves the wet mass above 12.00 kg (Chapter 5).
4. **Risk**: R-01 in the register (likelihood 5, consequence 4, score 20, X-09); effect on the launch environment and the dispenser's mass-properties box, to be confirmed by the launch provider.
5. **Compensating measures**: request a mission-specific allocation from the provider; measure mass and centre of mass on the PFM; hold a mass reserve against the allocation once known.
6. **Disposition sought**: accept the departure pending the launch-service agreement; then change SR-MASS-001 to the agreed allocation, closing the RFD.

**Sanity check.** The excess, 0.378 kg, follows from the configuration alone; the RFD does not depend on the margin policy, which only sets how large an allocation the project must ask for.

The last step is the important one. A deviation is the right instrument at PDR, while the allocation is unknown. Once the launch-service agreement fixes a value, the requirement itself changes through ECR, and the RFD closes. Leaving SR-MASS-001 at 12.00 kg with a permanent deviation would make every later mass report show a violation that everyone has agreed to ignore.

### 6.6.4 Worked Example 6D: a baseline manifest and the number log

**Inputs.** The controlled configuration files: `subsystems/*.yaml` (nine files), `orbit.yaml`, `mission.yaml`, `simulation.yaml`.

**Method.** Compute the SHA-256 digest of each file and a combined digest over the sorted list of names and file digests; record it, with the date, in the status record. Any change to any byte of any controlled file changes the combined digest.

**Result.** On the date of this pass (2026-12-04) the 12 controlled files give the combined digest beginning `ed672bcb669c`. The whole configuration tree contains 101 YAML files; the 12 controlled files contain 25 occurrences of the word "ruling", each next to a value that a decision changed. In a Git repository the commit hash plays the same role for the whole tree, and the tag `eosat1-CDR` names the commit approved at CDR; the manifest is useful where the files leave the repository (a review pack, a delivery to a supplier), because it lets a recipient confirm that the files are the baselined ones.

**Sanity check.** The digest is reproducible: rerunning `analysis/ch06_change_impact.py` on an unchanged tree gives the same value, and editing any controlled file changes it.

O1's number log is the same idea applied to the derived numbers: a generated file, stamped with the commit, that every document quotes. D2's analysis scripts follow the pattern, and the chapter texts quote their output; a reviewer who reruns them on the same configuration must get the same numbers.

*[Source: `analysis/ch06_change_impact.py` §6D; O1 `scripts/number_log.py`]*

---

## Summary

Configuration management keeps the description of a spacecraft consistent with the spacecraft through identification, control, status accounting and audit. Configuration items are whatever, if changed unannounced, could break something someone else owns; baselines fix their approved versions at SRR (functional), PDR (allocated), CDR (design), AR (as-built) and ORR (operational). A change moves from request to proposal to board decision to an updated baseline, and its impact analysis must list the analyses re-run as well as the budgets affected. A deviation accepts a planned departure before build and a waiver an as-built one, both leaving the requirement in place; a nonconformance is dispositioned by a review board and may lead to a waiver. Status accounting reconciles sums and copies; the functional and physical configuration audits confirm that the product meets its requirements and matches its documentation.

Git supplies the mechanics: tags for baselines, branches and merge requests for change proposals, protected branches for board approval, continuous integration for the checks, generated number logs for status accounting. Hitomi shows what happens when a configuration item in flight is changed without any of these.

EOSAT-1's six real rulings, replayed as change requests, show every kind of effect: a function restored (ECR-001), a margin multiplied by four and a compliance lost without anyone noticing (ECR-002), 20 points of power margin from one line (ECR-003), a copy that drifted from its source (DCR-004), a ΔV margin reduced from +42.4 to +2.8 m/s to restore disposal compliance (ECR-005), and a propulsion change that raised it to +288.6 m/s and moved the binding limit to the thruster's starts (ECR-006). The status-accounting audit finds 1.10 kg unassigned in the mass budget, and the launch mass needs a deviation that should end in a changed requirement.

---

## Problems

**6.1** Classify each event as a change request, a deviation, a waiver or a nonconformance, and say who decides: (a) the star tracker supplier announces a 20 g heavier baffle before delivery; (b) a solder joint fails inspection on the flight OBC; (c) the battery is delivered with a capacity of 97 Wh against a 100 Wh specification and the project proposes to fly it; (d) the project decides to add a second ground station; (e) the thermal vacuum test shows the imager 2 °C above its qualification limit at one point and the project proposes to accept it; (f) a typing error is found in an ICD title block; (g) the launch provider moves the orbit by 10 km; (h) before PDR it becomes clear that the magnetometer will not meet its noise requirement and the project proposes to accept the higher noise for the whole mission; (i) a flight software patch changes a telemetry identifier; (j) the as-built harness is found to use a connector different from the drawing.

**6.2** At CDR the imager mass rises by 0.2 kg. Using D2's policy (payload category C at CDR, 10 % maturity margin; 5 % system margin), compute the change in predicted wet mass and the new margin against 12.00 kg. List the other analyses and interfaces the change proposal must address.

**6.3** Write the CCB minute for ECR-005: attendees, the change, the impact analysis summary (with numbers from Table 6.5), the decision, conditions, actions and the resulting baseline version.

**6.4** Design a configuration item list for a 3U CubeSat with a camera, an S-band radio and no propulsion. State your granularity rule and give the identifier scheme.

**6.5** Write the FCA and PCA checklists for EOSAT-1's acceptance review. For each item, name the evidence and its source.

**6.6** Propose a Git branching and approval policy for a student team of eight, including baseline tags, the protection of the main branch and the checks that must pass before a merge.

**6.7** After AR weighing, the EOSAT-1 items are measured as: structure 3.31, panels 1.52, wings 2.12, OBC 0.36, battery 0.59, TT&C 0.31, payload 1.14, AOCS 0.93, propulsion dry 0.84 and the itemised former unallocated items 0.52 kg. The spacecraft dry mass is weighed at 11.74 kg. Reconcile the record: what is the sum of the items, what is unexplained, and what do you do about it?

**6.8** Write a parameter-change control procedure for EOSAT-1's on-board parameter tables that answers each of the configuration management failures in the Hitomi report.

## Answers

**6.1** (a) change request to the ICD and mass budget (CCB); (b) nonconformance (review board: rework or repair); (c) nonconformance leading to a waiver (review board, then CCB); (d) change request (CCB); (e) nonconformance leading to a waiver; (f) minor change (configuration manager); (g) change request to the mission requirement (CCB, with the launch provider's document governing); (h) deviation, or better a change to the requirement if it applies for the whole mission; (i) change request to an interface (flight software and operations owners); (j) nonconformance (review board), then a drawing update or rework.

**6.2** Wet mass +0.231 kg, to 14.323 kg; margin −19.4 % against 12.00 kg (was −17.4 %). Also: centre of mass, inertia and AOCS sizing, structural model, thermal model, the RFD on SR-MASS-001, the payload ICD mass line.

**6.3** The minute records the ΔV required rising from 24.5 to 64.1 m/s, the margin falling from +42.4 to +2.8 m/s, the lifetime at solar minimum falling from 14.2 to 4.2 years, approval with a condition to hold a disposal reserve of at least 38 m/s from mid-mission, and a new allocated baseline issue.

**6.4** One CI per level-3 product-tree item, per controlled document and per software build; identifiers such as `3U-1230-PFM` for hardware, document number plus issue for documents, semantic version plus tag for software.

**6.5** FCA: VCD fully closed, test reports, analyses at their final configuration, RFDs and RFWs approved. PCA: serial numbers and part numbers against the CIDL, software checksums against the tagged build, measured mass against the budget, drawings against hardware.

**6.6** Protected main branch; branches `ecr-nnn-*`; merge with approvals from every affected owner and the system engineer; consistency tests, budget closures and number-log regeneration in continuous integration; tags at each review.

**6.7** Sum 11.64 kg; unexplained 0.10 kg. Find it before AR closes: weigh the harness and fasteners as installed, check scale calibration, and update the CIDL; if it cannot be found, carry it as a measured unallocated line and note it in the PCA.

**6.8** The procedure includes: the parameter table as an operational-baseline CI; a change request for every update, including those that follow a planned event; generation by a controlled, documented tool; independent review of values and sign conventions; simulator test of the mode that uses the table; approval by the flight director and the system engineer; upload verification by dump and compare; status-accounting record.

---

## References

[CDS-14.1], [ECSS-M-ST-40], [ECSS-Q-ST-10-09], [EOSAT1_SERIES_BASELINE] (`books/kit/EOSAT1_SERIES_BASELINE.md`), [HITOMI], [NASA-SEH], [O1]; EOSAT-1 configuration `sim/configs/eosat1/` (payload.yaml, eps.yaml, prop.yaml, mission.yaml, tcs.yaml, aocs.yaml); `sim/tools/power_budget.py`; analysis script `analysis/ch06_change_impact.py`.
