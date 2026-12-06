# Chapter 8 — Design Definition, Justification and Technical Performance Measurement

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 4 (trade studies in Phase A) and Chapter 13 (equipment selection and the bill of materials); ECSS-M-ST-10C Rev.1 §4.3.4 (product tree); ECSS-E-ST-10C Rev.1 Annexes G (design definition file), K (design justification file) and L (trade-off report); NASA Systems Engineering Handbook, §6.7 (Technical Assessment) and §6.8 (Decision Analysis). Chapters 6 and 7 of this book supply the change history and the budgets that the technical performance measures track.

CDR, 17 March 2025, the afternoon session. The board has accepted the RID that found the disposal analysis out of date (Chapter 6), and the propulsion lead proposes the fix: use the propulsion module, already on board for collision avoidance and drag make-up, to lower the perigee at end of life. A reviewer asks the question that every design decision should be able to answer: what else was considered, on what criteria, and how sure is the team that the choice would survive a different weighting? The project has a design definition file that describes the propulsion module down to the valve part numbers. It has no document that says why a propulsive disposal was chosen over a drag sail, or over doing nothing.

This chapter is about the files that hold a design and its reasons, and about the measures that tell a team whether the design is converging. It starts from the product tree, the structure on which the design files, the budgets and the work breakdown hang; sets out what goes in the design definition file and the design justification file at PDR and CDR; runs a Phase B/C trade-off to ECSS-E-ST-10C Annex L with its sensitivity analysis, using EOSAT-1's disposal decision; and defines a set of technical performance measures with planned profiles and alarm bands.

## Learning objectives

By the end of this chapter, you will be able to:

1. Assemble a design definition file and a design justification file and state what each contains at PDR and CDR.
2. Select technical performance measures, set their planned profiles and tolerance bands, and detect a measure that has left its band.
3. Run a trade-off to ECSS-E-ST-10C Annex L, with criteria derived from requirements, weights agreed before scoring, a sensitivity analysis and a decision record.
4. Use the product tree to anchor design files, budgets, configuration items and the work breakdown structure.
5. Quantify the effect of a design option on lifetime, mass and ΔV from first principles and from the configuration.

---

## 8.1 The product tree as the backbone

ECSS-M-ST-10C Rev.1 makes the **product tree** the first breakdown of a project: the hierarchical list of all the products that make up the system, down to the level at which each is procured, built or delivered [ECSS-M-ST-10, §4.3.4]. The same standard builds the work breakdown structure on it, so that every product has the work packages that design, build and verify it. The product tree is therefore the common index of almost everything the systems engineer controls:

- each **configuration item** of Chapter 6 is a product-tree node or a document attached to one;
- each line of the **mass and power budgets** of Chapter 7 is a node, so that the budget sums over the tree;
- each **specification** applies to a node, and each **ICD** of Chapter 5 sits between two nodes;
- each **verification** is planned at a node's level (unit, subsystem, system), as Chapter 13 sets out;
- each **work package** of Chapter 11 delivers one or more nodes.

A product tree lists products. A subsystem in it is the set of hardware and software that delivers a function, and the tree carries functions only through the products that perform them; the function tree of D1 Chapter 6 is a separate structure, linked to the product tree by allocation. A flight software build is a product and belongs in the tree; "data handling" as an activity does not.

### 8.1.1 Worked Example 8A: EOSAT-1's product tree with CI numbering

**Inputs.** One branch per subsystem configuration file in `sim/configs/eosat1/subsystems/` (EPS, OBDH, AOCS, TT&C, TCS, propulsion, payload) plus the structure, which the configuration describes through `tcs.yaml`'s nodes and `eps.yaml`'s envelope; level-3 items named by the configuration (the four reaction wheels and the star tracker in `aocs.yaml`, the BPX-class battery and the two wings in `eps.yaml`, the S-band patches and UHF beacon in `ttc.yaml`, the 84.5 mm telescope and 8192-pixel focal plane in `payload.yaml`, the iodine reservoir, ion thruster with its two neutralisers and the power processing unit in `prop.yaml`).

**Method.** Number the system 1000, the level-2 elements 1100 to 1800 and the level-3 items within each, so that the identifier encodes the parent. Each number is the stem of the configuration item identifier (for example `1230-PFM` for the flight battery).

**Result.** The tree has 1 system node, 8 level-2 elements and 31 level-3 items, 40 nodes in all (Figure 8.1).

![Figure 8.1](figures/out/fig_d2_08_1_product_tree.png)

**Figure 8.1** — EOSAT-1 product tree with configuration-item numbers, built from the subsystem configuration files: structure and mechanisms (1100), electrical power (1200), data handling (1300), AOCS (1400), TT&C (1500), thermal control (1600), propulsion (1700) and payload (1800).

*[Source: `analysis/ch08_disposal_trade.py` §8A; sim/configs/eosat1/subsystems/*.yaml; `figures/scripts/fig_d2_08_1_product_tree.py`]*

**Sanity check.** Every level-3 item that carries mass in Chapter 7's budget maps to a branch: the thermal-node masses sum by branch to the budget lines, and the 1.10 kg unallocated line (Chapter 6, X-01) is the mass of level-3 items that appear in the tree but not in the thermal model (UHF beacon and antenna 1530, GPS receiver 1460, magnetometer 1440, and the fasteners and brackets under 1110), plus the 0.33 kg that the iodine thruster saved against the former module and that `prop.yaml` holds as margin. The tree therefore tells the team where to look to itemise the unallocated mass.

Two choices in the tree are worth explaining. The flight software (1330) is a product under data handling, because it is delivered, versioned and verified like hardware. The FPA cooler appears twice, as the cooler itself under the payload (1830) and as its drive electronics under thermal control (1630), because two teams own them and an ICD connects them; Chapter 6's DCR-004 was a disagreement about the power of exactly this pair.

---

## 8.2 Design definition file and design justification file

ECSS-E-ST-10C Rev.1 defines two companion files with DRDs in Annexes G and K [ECSS-E-ST-10].

The **design definition file** (DDF) holds the design itself: the technical description of a product at its level of the product tree, sufficient to build, integrate and operate it. It collects or references the specifications and ICDs, the architecture and its drawings or models, the budgets, the lists of parts and materials, the software definition and the operating modes. At PDR it describes the preliminary design to the level needed to commit to long-lead items and to the allocated baseline; at CDR it is the build-to definition of the design baseline.

The **design justification file** (DJF) holds the reasons and the evidence: why this design, and how the team knows it meets its requirements. It collects or references the trade-off reports, the analyses and their results, the test results available so far, the requirements justification, the requirement-to-evidence trace and the verification status. At PDR it shows that the preliminary design can meet the requirements, with analyses and early test results; at CDR it shows that the detailed design will, with the qualification evidence planned.

**Table 8.1** — Contents of the EOSAT-1 DDF and DJF at PDR and CDR.

| File | At PDR (allocated baseline) | At CDR (design baseline) |
|---|---|---|
| DDF | Product tree to level 3 (Figure 8.1); subsystem specifications and IRDs; ICDs at issue 1 with TBD list; preliminary configuration files (`subsystems/*.yaml`); mode definitions; budgets of Chapter 7 at Phase B categories | Product tree with part numbers; ICDs at issue 2, no TBD; configuration files at the CDR tag; drawings and models; flight software requirements and architecture; parts and materials lists; budgets at Phase C categories |
| DJF | Trade-off reports for architecture choices (orbit, imager type, propulsion); budget analyses with margins; link, power, thermal and ΔV analyses; engineering-model test plans; requirement-to-analysis trace | Trade-off reports updated (including the disposal trade, §8.3); detailed analyses at the design baseline; engineering-model test results (imager EM, FlatSat); verification plan and VCD status; RFDs with their justification |

*[Source: ECSS-E-ST-10C Rev.1 Annexes G and K (DRD scope); content for EOSAT-1 is this book's]*

The test of a DJF is the reviewer's question from the opening of the chapter. For every requirement, the DJF should point to the evidence that the design meets it; for every significant choice, it should point to the trade that made it. A DJF that holds analyses but no trade-off reports justifies the design that was chosen without showing that a better one was not passed over, and a board cannot judge a change proposal against alternatives it never saw.

---

## 8.3 Trade-offs after SRR

### 8.3.1 The trade-off report

D1 Chapter 4 teaches the Phase A trade study, in which whole architectures are compared. After SRR the trades are narrower, the criteria are fixed by baselined requirements, and the cost of reversing a decision rises with every review. ECSS-E-ST-10C Rev.1 gives the **trade-off report** a DRD in Annex L [ECSS-E-ST-10]. A report that a board can rely on records:

1. **The decision to be made**, in one sentence, with the requirement that forces it.
2. **The candidates**, generated before the criteria, including the do-nothing option where it is admissible; candidates excluded before scoring, with the reason.
3. **Must criteria**, which every candidate passes or fails (a requirement threshold, an interface limit), applied before scoring.
4. **Want criteria with weights**, derived from requirements and project risks, agreed and recorded before any candidate is scored.
5. **Scores with evidence**: for each candidate and criterion, the number or fact behind the score.
6. **Sensitivity**: whether the ranking survives plausible changes to the weights and to the uncertain inputs.
7. **The decision and its consequences**: the risks it creates, the requirements or interfaces it changes, the margins it consumes.

The NASA handbook's decision analysis process covers the same ground and stresses that the criteria and the evaluation method should be established before alternatives are evaluated [NASA-SEH, §6.8].

### 8.3.2 Sensitivity of a decision

A weighted score is a sum, $S_j = \sum_i w_i s_{ij}$, with weights normalised to $\sum_i w_i = 1$. Its sensitivity to a single weight is easy to state. If weight $w_k$ is scaled by a factor $f$ and the weights are renormalised, the new weights are $w'_k = f w_k / W$ and $w'_i = w_i / W$ for $i \neq k$, with $W = 1 + (f-1) w_k$. The lead of candidate $a$ over candidate $b$ becomes

$$\Delta S' = \frac{\Delta S + (f - 1)\,w_k\,(s_{ka} - s_{kb})}{1 + (f - 1)\,w_k}$$

so a weight change can reverse the ranking only through a criterion on which the two candidates differ, and only if $(f-1) w_k (s_{ka} - s_{kb})$ exceeds $-\Delta S$ in magnitude with the right sign. Solving $\Delta S' = 0$ for the weight gives the **threshold weight** at which the decision flips, which is a more useful number for a board than any number of tornado bars: it says how much the team would have to change its mind about one criterion before the answer changes.

Sensitivity to the inputs matters as much as sensitivity to the weights. A score that rests on an uncertain input (a mass not yet measured, a lifetime that depends on solar activity) should be tested at the ends of the input's range.

### 8.3.3 Worked Example 8B: EOSAT-1's disposal trade

**Decision.** Select the means by which EOSAT-1 meets SR-EOL-001: residual orbital lifetime after the end of the mission below 5 years, assessed at solar minimum (X-04).

**Inputs.** From `prop.yaml`: natural decay from 513 km, 5.0 years at mean solar activity and 14.2 years at solar minimum, with ballistic coefficient $B = m/(C_D A) = 77.9$ kg/m² (12.0 kg, $C_D$ = 2.2, $A$ = 0.07 m²); propulsive disposal by the iodine thruster, 34.32 m/s impulsive flown as about 459 arcs of 20 minutes over 30 days (35.60 m/s with the arc losses), lowering the perigee to 390 km and leaving 1.5 years (mean) and 4.2 years (solar minimum); at 213 mg per arc it uses 97.8 g of the 378 g of iodine, 10 % of the 354.3 m/s capability and 54 % of the mission's 848 starts (Chapters 6 and 7). ECR-005 chose propulsive disposal while the former monopropellant module was fitted (six burns, 0.211 kg of 0.400 kg, ΔV margin +2.8 m/s); the trade is scored here on the current design, and three scores that the change of thruster moves are marked in Table 8.2. Drag sail: deployed area 4.0 m², of the class flown on CanX-7; tumble-averaged effective area 0.38 times the deployed area, the calibration on CanX-7's re-entry that SpaceCDF's disposal model uses (`design/.../physics/disposal.py`); module mass 0.80 kg and a volume of 0.5U. The sail's area, mass and volume are plain assumptions for this trade, to be replaced by a real module's datasheet. Launch mass: 12.40 kg against 12.00 kg (R-01, score 20).

**Method.** (i) Lifetimes. For a circular orbit decaying under drag, $\mathrm{d}a/\mathrm{d}t = -\rho(a)\,v\,a/B$. For a fixed atmosphere and the same starting altitude, the time to decay scales exactly with $B$, so the configured natural-decay figures can be rescaled for any other ballistic coefficient:

$$t_{sail} = t_{nat}\,\frac{B_{sail}}{B_{nat}}, \qquad B_{sail} = \frac{m + m_{sail}}{C_D\,(A + 0.38\,A_{sail})}$$

The scaling ignores the change in solar activity during the decay, so both the mean and the solar-minimum figures are carried. (ii) Screen on the must criterion. (iii) Score the feasible candidates on seven weighted criteria, with weights set before scoring. (iv) Sensitivity: each weight ±20 %, the threshold weight for the launch-mass criterion, and the sail parameters at which the sail would fail the must criterion.

**Lifetimes.** With the sail deployed, $A_{eff} = 0.07 + 0.38 \times 4.0 = 1.59$ m² and $B_{sail} = 12.80/(2.2 \times 1.59) = 3.66$ kg/m², 0.047 of the natural value. The residual lifetime falls to 0.23 years at mean activity and 0.67 years at solar minimum.

**Must criterion.** Propulsive disposal (4.2 years) and the drag sail (0.67 years) pass SR-EOL-001. Natural decay (14.2 years) fails it and leaves the trade; it is kept in the tables as the do-nothing reference.

**Table 8.2** — Disposal trade: criteria, weights (agreed before scoring) and scores (1 = poor, 5 = good), with the evidence for each score.

| Criterion | Weight | Propulsive | Drag sail | Natural decay | Evidence |
|---|---|---|---|---|---|
| Compliance margin at solar minimum | 0.25 | 3 | 5 | 1 | 4.2 yr (16 % below the limit) vs 0.67 yr vs 14.2 yr |
| Launch-mass impact (R-01) | 0.20 | 5 | 1 | 5 | No added mass vs +0.80 kg on a spacecraft already 0.378 kg over |
| ΔV, propellant and thruster-life impact | 0.15 | 2 (was 1) | 5 | 5 | 35.60 of 354.3 m/s (10 %) and 98 g of 378 g of iodine, but 459 of 848 starts (54 %) against 109 qualified, vs none |
| Dependence on spacecraft health at EOL | 0.15 | 2 | 4 | 5 | Needs AOCS (180° yaw, error ≤ 2°), SoC ≥ 45 %, the reservoir heater, one of two neutralisers and the grids for 459 arcs vs one deployment |
| Readiness of the added function | 0.10 | 3 (was 4) | 3 | 5 | Thruster class flown in orbit (2020) but its cycle life not qualified for 848 starts (D2-DR-14) vs a new deployable at CDR |
| Operations effort and risk | 0.10 | 1 (was 2) | 4 | 5 | About 459 arming sequences over 30 days with daily contact checks vs one command or timer |
| Cost and volume | 0.05 | 5 | 2 | 5 | No new hardware vs a new module in a full 6U |
| **Weighted score** | 1.00 | **3.00** | **3.60** | 4.00 (fails must) | |

*[Source: `analysis/ch08_disposal_trade.py` §8B; prop.yaml; design note EOSAT1_IODINE_BASELINE.md §5, §11; X-04, X-05, X-09. "Was": the score with the former monopropellant module, 3.05 in total]*

**Result.** Among the feasible candidates, the **drag sail leads the propulsive disposal by 0.60** points (0.55 with the former module). No single weight changed by ±20 % reverses the ranking (Figure 8.2): the smallest lead, 0.423, occurs when the launch-mass weight is multiplied by 1.2. The launch-mass weight at which the decision flips, with the other weights scaled in proportion, is **0.304**, against 0.20 in the baseline (0.297 with the former module). The sail meets the must criterion with a wide margin: even with 0.80 kg of mass, a deployed area of 0.374 m² would reach 5 years at solar minimum, so the assumed 4.0 m² is not close to a limit, and no plausible module mass makes the sail fail.

![Figure 8.2](figures/out/fig_d2_08_2_tornado.png)

**Figure 8.2** — EOSAT-1 disposal trade. Left: weighted scores (natural decay fails the must criterion SR-EOL-001). Right: lead of the drag sail over the propulsive disposal when each weight is multiplied by 0.8 or 1.2 and the weights are renormalised; no single change reverses the ranking.

*[Source: `analysis/ch08_disposal_trade.py`; `figures/scripts/fig_d2_08_2_tornado.py`]*

**Sanity check.** The lifetime scaling reproduces the configured natural lifetime when $B_{sail} \to B_{nat}$, and the ballistic coefficient computed from the configuration (12.0/(2.2 × 0.07) = 77.9 kg/m²) equals the value in `prop.yaml`. The sensitivity follows the formula of §8.3.2: the launch-mass criterion carries the largest score difference (4 points, against the sail) and the largest weight of the criteria that favour the propulsive option, so it moves the lead most, as the tornado shows. The scores sum correctly: for the propulsive option, 0.25 × 3 + 0.20 × 5 + 0.15 × 2 + 0.15 × 2 + 0.10 × 3 + 0.10 × 1 + 0.05 × 5 = 3.00.

### 8.3.4 Reading the trade

The as-flown EOSAT-1 configuration chose propulsive disposal, and on these weights the trade prefers the sail. Three readings of that result are possible, and the trade-off report must say which applies.

1. **The weights do not reflect the project's priorities.** R-01 (launch mass) is the highest-scored risk in the register, at 20. A team that took it at its register value might weight launch mass at 0.31 or above, past the threshold of 0.304, and the decision would flip. If that is the team's view, it should be written down before scoring; inferring it afterwards to rescue the chosen option is post-hoc weighting.
2. **A must criterion is missing.** The 6U envelope already holds a 1U propulsion unit 113 mm long in a body 100 mm deep (S1-DR-11), a 1.1 kg imager, the AOCS suite and the avionics. If an accommodation study finds no 0.5U for a sail module, the sail fails a must criterion ("fits the envelope without moving a unit") and the propulsive option is the only feasible one. That study has not been done.
3. **The trade is incomplete.** A criterion L2, *Space Sustainability*, would add is the collision exposure during decay, measured by the area-time product: at solar minimum, $0.07 \times 4.2 = 0.29$ m²·yr for the propulsive option, $1.59 \times 0.67 = 1.06$ m²·yr for the sail, and $0.07 \times 14.2 = 0.99$ m²·yr for natural decay. On that measure the sail is the worst of the three, because a large area spends less time in orbit but sweeps more of it.

The propulsive option also has a cost the scores capture only in part. With the former module it took the ΔV margin from +42.4 to +2.8 m/s. With the iodine thruster it takes 459 of the 848 starts, so the start reserve rather than the ΔV margin is what high drag erodes (Chapter 7), and it ties the end of the mission to a 30-day campaign of daily operations.

> **Design-review finding D2-DR-07.** *Disposal approach adopted without a recorded trade.* ECR-005 chose propulsive disposal. A trade to ECSS-E-ST-10C Annex L, with weights set before scoring, prefers a drag sail by 0.60 points on the current design (0.55 with the former module), a lead that survives any single ±20 % weight change; the choice reverses if the launch-mass weight exceeds 0.304, if the sail cannot be accommodated, or if collision exposure during decay is added as a criterion (0.29 m²·yr propulsive against 1.06 m²·yr sail). **Options.** (a) Run the accommodation study and add the area-time criterion; record the propulsive choice in the DJF with the result (preferred; likely outcome given the full 6U); (b) carry a sail as a back-up disposal means if accommodation allows, which protects SR-EOL-001 against a propulsion failure during the 30-day campaign at the cost of 0.80 kg and a worse mass finding; (c) reopen the weights with the stakeholders and re-score. **Owner:** system engineer, with S5 and L2.

---

## 8.4 Technical performance measures

### 8.4.1 Choosing TPMs

A **technical performance measure** (TPM) is a parameter tracked through the lifecycle to show whether the design is converging on its requirements. The NASA handbook places TPMs in the technical assessment process: a small set of measures, chosen because they are critical to mission success and likely to change, each compared at regular intervals with a planned profile [NASA-SEH, §6.7]. A good TPM has four properties.

- **It is tied to a requirement** with a threshold the design must meet at the end.
- **It is at risk.** A parameter with a hundredfold margin need not be tracked as a TPM; one that could plausibly end on the wrong side of its threshold must be.
- **It is measurable at every review**, first by analysis and later by test, from the controlled configuration.
- **It summarises.** One TPM per resource, at the level where trades are made, is better than twenty sub-measures nobody reads.

For EOSAT-1 the candidates come straight from Chapter 7's budget table and from the payload requirement. Five are selected (Table 8.3). Pointing is not, because its margin is large (179 m 1σ on the ground against a 273.5 km swath); data volume is not, because the image size on the interface is a courseware value (D2-DR-01).

**Table 8.3** — EOSAT-1 technical performance measures.

| TPM | Requirement | Threshold | Why at risk |
|---|---|---|---|
| Wet mass (MEV wet, kg) | SR-MASS-001 | ≤ allocation (12.00 kg pending RFD) | Over the CDS figure at every review |
| EOL power margin (% of capability), nominal imaging, worst beta | SR-PWR-001 | GSFC ladder 20 / 15 / 10 / 5 % (A–D) | Load growth; array ageing assumptions |
| ΔV margin (m/s), EOSAT-1 rule | SR-DV-001 | ≥ 0 | +288.6 m/s since ECR-006 (+2.8 m/s with the former module); zero at 17.5 × design drag |
| Downlink margin at 5° (dB), HIGH rung, worst station | SR-LNK-001 | ≥ 3 dB | Possible EIRP reduction for the PFD finding |
| Ground sample distance at nadir (m) | SR-PL-001 (≤ 40 m) | design-to value ≤ 35 m [EXTENSION] | Changed by orbit and optics decisions (ECR-001, ECR-002) |

*[Source: X-04; Chapter 7; GSD threshold proposed in EOSAT1_EXTENSIONS.md]*

The GSD threshold is a D2 proposal. SR-PL-001 (Chapter 2) requires at most 40 m at nadir, and the configured 33.4 m meets it with 6.6 m to spare. The configuration records an owner ruling on the swath (240 km) and leaves the field of view, and hence the GSD, as an open owner decision, so the optics can still move. D2 therefore tracks the GSD against a tighter design-to value of 35 m, which keeps 5 m of the requirement in reserve for optical and pointing degradations the geometric figure does not include, and marks the value as an extension.

### 8.4.2 Planned profiles, bands and alarms

Each TPM has three lines drawn against the review calendar.

- The **planned profile**: the value the TPM is expected to have at each review if the design converges as planned. For a margin it is the policy floor at each phase (the GSFC ladder for power); for a performance it is the requirement threshold, possibly tightened early to leave room for growth.
- The **threshold**: the value beyond which the TPM is non-compliant. Crossing it is a red flag and requires a recovery plan, a change or a waiver.
- The **alarm (watch) level**: a value between the planned profile and the threshold, or a band around the profile, at which the TPM is put on watch and its owner reports a trend and a plan. EOSAT-1 uses the threshold plus 5 points for power, 5 % of the requirement (3.3 m/s) for ΔV, threshold plus 3 dB for the link, and threshold minus 2 m for GSD.

The value of the alarm level is that it forces a conversation before the threshold is crossed. A TPM that goes straight from "comfortable" to "red" between two reviews gives the board no time to act; one that enters its watch band at PDR and stays there gives two reviews in which to decide.

### 8.4.3 Worked Example 8C: EOSAT-1's TPMs by review

**Inputs.** Wet MEV by review from Table 7.4 (without the system margin, because the TPM tracks the design; the margin policy is applied in the comparison); power and ΔV margins after each change (Table 6.5), assigned to reviews as in Chapter 7; link margin at 5° from Chapter 5 (26.7 dB at 450 km before ECR-002, 26.0 dB at 513 km after); GSD from the optics and the altitude (9.0 m with the old imager at SRR, 33.4 m after ECR-001 and ECR-002).

**Method.** Tabulate each TPM by review, compare with its threshold and its alarm level, and flag RED (threshold crossed), WATCH (inside the alarm band) or OK.

**Result.** Table 8.4 and Figure 8.3.

**Table 8.4** — EOSAT-1 TPMs by review, with status against the threshold and the alarm level.

| Review | MEV wet (kg) | Power margin (%) | ΔV margin (m/s) | Link at 5° (dB) | GSD (m) |
|---|---|---|---|---|---|
| SRR | 13.64 RED | 23.8 WATCH (alarm 25) | +10.6 OK | 26.7 OK | 9.0 OK (swath 45 km fails MR) |
| PDR | 13.64 RED | 23.8 OK | +42.4 OK | 26.0 OK | 33.4 WATCH (alarm 33) |
| CDR | 13.44 RED | 41.2 OK | +42.4 OK | 26.0 OK | 33.4 WATCH |
| QR | 13.44 RED | 41.2 OK | +288.6 OK | 26.0 OK | 33.4 WATCH |
| AR | 12.39 RED | 41.2 OK | +288.6 OK | 26.0 OK | 33.4 WATCH |

*[Source: `analysis/ch08_disposal_trade.py` §8C, from `ch05_results.json`, `ch06_results.json` and `ch07_results.json`]*

![Figure 8.3](figures/out/fig_d2_08_3_tpm.png)

**Figure 8.3** — EOSAT-1 TPMs by review against their planned profiles: EOL power margin against the GSFC ladder, ΔV margin against zero, link margin at 5° against 3 dB, and GSD against the proposed 35 m threshold. Dashed lines are thresholds, dotted lines alarm levels, shaded regions non-compliant.

*[Source: `analysis/ch08_disposal_trade.py`; `figures/scripts/fig_d2_08_3_tpm.py`]*

**Sanity check.** The AR column equals the as-built configuration's values computed by independent scripts: 12.39 kg (NUMBERS 1.8), 41.2 % (H2), +288.6 m/s (H3), 26.0 dB (`link_budget_ladder.py`) and 33.4 m (`payload.yaml` comment and `test_sim_consistency.py`).

Table 8.4 sets the review board's agenda. The mass TPM is red throughout and is handled by the deviation of Chapter 6, which should change the threshold once the allocation is known. The power TPM was on watch at SRR, with the OBC line at 15 W, and left the band when ECR-003 removed 9 W. With the former module the ΔV TPM would have entered its watch band after ECR-005 (+2.8 m/s against an alarm of 3.2 m/s), but ECR-006 lifted it to +288.6 m/s before QR. It no longer tracks anything at risk. Its place should go to a starts TPM, 848 starts planned against 109 qualified until the life test reports and against the 500-start disposal reserve after launch, whose owner reports a drag trend at every operations review (Chapter 7, D2-DR-02). The GSD TPM has sat in its watch band since PDR, because the orbit change took it from 29.3 m to 33.4 m, within 1.6 m of the proposed threshold; any further altitude increase or optical change must be checked against it. The link TPM is the one measure that never needed attention, and its 23 dB above threshold is the room S8 and L1 have for the power flux density finding.

> **Design-review finding D2-DR-08.** *GSD measure in its watch band with an unconfirmed threshold.* The GSD has been 33.4 m since ECR-002, 1.6 m inside the proposed 35 m threshold, and the configuration leaves the field of view and hence the GSD as an owner decision after the 513 km ruling. **Options.** (a) Confirm the 35 m design-to value under SR-PL-001 and keep the measure on watch (D2's proposal); (b) re-derive the optics to restore the 240 km swath at 513 km, which also changes the GSD; (c) set the threshold from the ocean-colour product requirement once P1 states it. **Owner:** payload lead with P1.

TOOLS.md proposes `margintrack` to hold these measures with their snapshots and plot them; the tool map's `se_trace` covers the same need. Neither exists yet, so this chapter computes the TPMs with its own scripts, which read the results of Chapters 5 to 7 and therefore change when the configuration does.

---

## 8.5 EOSAT-1's design files and TPMs

At CDR the EOSAT-1 design files are organised on the product tree. Each level-2 element (1100 to 1800) has a section of the DDF with its specification, its ICDs at issue 2, its configuration file at the CDR tag and its share of the budgets, and a section of the DJF with its analyses and trade-off reports. The system-level DJF holds the trades that cut across elements: the orbit (ECR-002), the imager concept (ECR-001) and the disposal approach (§8.3.3), each with its decision record. The TPM report of Table 8.4 is part of every review data pack (Chapter 9) and is regenerated from the scripts at each tag.

Two gaps in the EOSAT-1 files are open at the end of this chapter, both recorded as findings: the disposal decision needs its trade and accommodation study (D2-DR-07), and the GSD needs a confirmed threshold (`EOSAT1_EXTENSIONS.md`). Both are typical of a real project at CDR, where the design is described in detail and some of its reasons are still in people's heads.

---

## Summary

The product tree is the index of the technical baseline: configuration items, budget lines, specifications, ICDs, verification levels and work packages all hang on its nodes. EOSAT-1's tree has 40 nodes (1 system, 8 elements, 31 items), and the items missing from the thermal model point to where most of the unallocated 1.10 kg lies. The design definition file holds the design and the design justification file holds its reasons and evidence; a DJF without trade-off reports cannot answer a board's question about alternatives.

A trade-off report to ECSS-E-ST-10C Annex L sets its candidates and must criteria first, its weights before scoring, records the evidence for each score, and tests the decision's sensitivity. The threshold weight at which a decision flips is the most useful single sensitivity number. EOSAT-1's disposal trade, with lifetimes rescaled exactly by ballistic coefficient from the configured decay figures, prefers a drag sail (3.60) over propulsive disposal with the iodine thruster (3.00) on the stated weights, and the ranking survives ±20 % changes to any one weight; the as-flown choice holds only if launch mass is weighted above 0.304, if the sail cannot be accommodated, or if collision exposure during decay is counted. The finding is recorded with its options.

Technical performance measures track the few parameters that are tied to requirements and at risk. EOSAT-1 tracks wet mass (red throughout, pending the deviation), EOL power margin (on watch at SRR, comfortable after ECR-003), ΔV margin (+288.6 m/s since the iodine thruster, to be replaced by a starts measure), link margin (comfortable at 26.0 dB) and GSD (on watch since PDR at 33.4 m against a proposed 35 m). The planned profile, the threshold and the alarm level turn each into a decision rule for the review board.

---

## Problems

**8.1** Write the DJF entry for EOSAT-1's choice of an S-band TT&C link with a separate UHF beacon. State the requirement, the alternatives (for example UHF only, S-band only, X-band payload downlink), the criteria, the evidence (use the link margins of Chapter 5), and the risks the choice creates.

**8.2** Select four to six TPMs for a 6U communications CubeSat with a deployable reflector and no propulsion. For each, give the requirement, the threshold, the planned profile from SRR to AR and the reason it is at risk.

**8.3** Rerun Worked Example 8B with the weights of three stakeholders (criteria in the order of Table 8.2): the operations lead (0.20, 0.10, 0.10, 0.25, 0.05, 0.25, 0.05), the launch and mass lead (0.20, 0.40, 0.10, 0.10, 0.10, 0.05, 0.05) and a regulator's view (0.50, 0.05, 0.05, 0.25, 0.05, 0.05, 0.05). Which option does each prefer? What does the result tell you about how to set weights?

**8.4** A power-margin TPM has the values 30.0, 22.0, 12.5, 9.0 and 4.0 % at SRR, PDR, CDR, QR and AR, against GSFC thresholds of 20, 15, 10, 5 and 5 % and an alarm level of threshold plus 5 points. At which review does it first enter its watch band, and at which is it first red? What should the board have asked at the first watch?

**8.5** Draw the product tree of D1's UniSat-1 to level 3 with a CI numbering scheme, and list the items whose mass you would expect to be missing from a first thermal model.

**8.6** Critique this trade summary: "We compared three star trackers on accuracy, mass, power and cost, with weights 40/20/20/20. Tracker B scored highest, 4.1 against 3.9 and 3.2. The weights were adjusted after the first scoring because accuracy seemed under-weighted." List every defect against §8.3.1 and say what the corrected report must contain.

## Answers

**8.1** The entry cites SR-LNK-001 and the 26.0 dB worst-case HIGH-rung margin at 5° (36.5 dB on LOW), the 262.1 s image dump at 128 kbit/s, the UHF beacon as an independent lifeline that survives the S-band amplifier being off, and the open PFD and beacon-band findings (L1, S8) as risks.

**8.2** Typical set: reflector surface accuracy, EOL power margin, link margin at edge of coverage, pointing accuracy, wet mass, with thresholds from the requirements and planned profiles that tighten towards AR.

**8.3** Operations lead: sail 3.85, propulsive 2.45. Launch and mass lead: propulsive 3.60, sail 2.90. Regulator: sail 4.25, propulsive 2.80. Natural decay scores 4.20, 4.20 and 3.00 but fails the must criterion in every case. The ranking depends on whose weights are used, so the weights must be agreed with the stakeholders and recorded before scoring.

**8.4** First WATCH at CDR (12.5 % against an alarm of 15 %); first RED at AR (4.0 % against 5 %). At CDR the board should have asked for the burn rate since PDR (9.5 points in one phase), its cause and a recovery plan.

**8.5** Expect missing from a first thermal model: harness, fasteners and brackets, small sensors (sun sensors, magnetometer), antennas, deployment mechanisms and balance mass.

**8.6** Defects: no must criteria; criteria not traced to requirements; no evidence for scores; weights changed after scoring (post-hoc); no sensitivity; no record of excluded candidates or consequences. The corrected report restores the original weights, states the scores' evidence, gives the threshold weight at which B and the runner-up swap, and records the decision's risks.

---

## References

[D1], [ECSS-E-ST-10], [ECSS-M-ST-10], [NASA-SEH], [O1]; EOSAT-1 configuration `sim/configs/eosat1/subsystems/*.yaml`; SpaceCDF disposal model `design/packages/spacecdf-common/src/spacecdf_common/physics/disposal.py`; analysis script `analysis/ch08_disposal_trade.py`.
