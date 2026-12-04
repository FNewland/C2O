# Chapter 7 — Technical Budgets and Margins through the Lifecycle

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 8 §8.4 (mass and power budgets, the two-level margin policy of Table 8.4); ECSS-E-ST-10C Rev.1 §5.4.1.2 and Annex I (technical budget DRD); ESA, *Margin philosophy for science assessment studies*, SRE-PA/2011.097; GSFC-STD-1000, Rule 1.06. Chapter 6 of this book supplies the EOSAT-1 change history used for the margin history in §7.7.

QR, 19 January 2026. The EOSAT-1 qualification review opens with the budget page, and the board reads four numbers before anything else: the predicted wet mass against the launch allocation, the end-of-life power margin, the ΔV margin, and the worst-case link margin. Two of them are comfortable. The power margin is 41.2 % of end-of-life capability, above every threshold in the phase ladder; the link closes with 26.0 dB at 5° elevation. The other two are not. The mass is over the CubeSat Design Specification figure and depends on a deviation, and the ΔV margin is +2.8 m/s under the project's own rule and −7.2 m/s under the rule ESA applies to its assessment studies. The scripts that produced these numbers run on every change, so the board does not spend time on their arithmetic. It asks which policy the project is bound by, and what happens to the thinnest margin if the atmosphere is denser than the design case.

This chapter treats technical budgets as controlled requirements and margins as the project's protection against what it does not yet know. It sets out the ECSS budget structure, compares three margin policies, carries EOSAT-1's mass, power and ΔV budgets from SRR to the acceptance review, treats data, link and pointing in brief, and shows how a margin history is read against its policy envelope. The Mars Program Independent Assessment Team's finding about margins under fixed cost and schedule closes the argument.

## Learning objectives

By the end of this chapter, you will be able to:

1. Build a technical budget to ECSS-E-ST-10C Annex I with current best estimate, maturity margin, maximum expected value, system margin and allocation.
2. Apply and compare margin policies (ESA SRE-PA/2011.097, D1 Table 8.4, GSFC-STD-1000 Rule 1.06) to mass, power, ΔV, data and link.
3. Track margin history and judge the burn rate against the policy envelope.
4. Decide when a negative margin needs a design change, an allocation change or a waiver.
5. Verify a budget by analysis in a script that runs with every configuration change.

---

## 7.1 Budgets as controlled requirements

A technical budget is the allocation of a limited resource (mass, power, energy, propellant, data volume, memory, processor time, link margin, pointing error) among the elements that consume it, together with the margin held against uncertainty. ECSS-E-ST-10C Rev.1 makes the technical budget a document with its own DRD in Annex I, and leaves the margin policy to agreement between customer and supplier, recorded in the system engineering plan (§5.4.1.2) [ECSS-E-ST-10].

Once the allocated baseline is set at PDR, each allocation is a requirement on the element that receives it. The imager team does not design to "about a kilogram"; it designs to an allocation with a stated margin policy, and any growth beyond it is a change that the system engineer approves or rejects. The budget is therefore controlled exactly like the specifications and ICDs of Chapters 5 and 6: it has an issue number, an owner (the system engineer), a baseline at each review, and change control.

Every budget has the same structure, whatever the resource.

**Table 7.1** — Terms of a technical budget, as used in this book.

| Term | Meaning | EOSAT-1 mass example (PDR) |
|---|---|---|
| Current best estimate (CBE) | The best current value for each item, without margin | Payload 1.100 kg |
| Maturity margin | Per-item allowance for growth, by maturity category | Payload category D: +20 % |
| Maximum expected value (MEV) | CBE plus maturity margin, per item and summed | Payload 1.320 kg; dry MEV 13.218 kg |
| System margin | Allowance on the summed MEV, held by the system engineer, by phase | +10 % at PDR, +1.322 kg |
| Predicted value | MEV plus system margin, plus fixed items (propellant and its residual) | Wet 14.947 kg |
| Allocation | The limit the resource must fit (launcher, array capability, tank) | 12.00 kg (CDS) |
| Margin | (allocation − predicted)/allocation | −24.6 % |

*[Source: ECSS-E-ST-10C Rev.1 Annex I (budget content); ESA SRE-PA/2011.097 (maturity and system margins); D1 §8.4.2; values from `analysis/ch07_margins.py`]*

A budget is useful when every item has an owner and a source: a datasheet, a measurement, an analysis, or an estimate with its basis. It must also be produced by a script that reads the controlled configuration and is run on every change (§7.8), so that the budget page at a review is the output of the current baseline, with no hand-maintained spreadsheet in between.

---

## 7.2 Margin policies

### 7.2.1 Maturity and system margins (ESA)

ESA's margin philosophy for science assessment studies, SRE-PA/2011.097 (Issue 1 Rev 3, 15 June 2012), is a widely used open statement of a margin policy [ESA-MARGIN]. It applies margins at the level of each item and again at the level of the system.

The **maturity margin** is applied item by item according to how well the item's value is known: 5 % for an item that is off the shelf, 10 % for one that is off the shelf but modified, and 20 % for a new design or a major modification. D2 assigns EOSAT-1's units to categories A/B (5 %), C (10 %) and D (20 %) per phase (X-03).

The **system margin** is applied to the summed MEV and held by the system engineer: 20 % on mass and on power in an assessment study. The two compound. For an item at the maturity margin $m_i$ and a system margin $s$,

$$M_{pred} = (1 + s)\sum_i (1 + m_i)\,M_{CBE,i}$$

so the total allowance above the CBE for an all-new design in Phase A is $(1.20)(1.20) - 1 = 44$ %, and for an all-catalogue design $(1.05)(1.20) - 1 = 26$ %.

The same document sets several smaller rules that a budget must carry: a harness allowance of at least 5 %, a propellant residual of 2 %, a ΔV margin of 5 % on manoeuvres that can be calculated accurately and 100 % on orbit maintenance and attitude manoeuvres, and 50 % margins on memory and processor load [ESA-MARGIN].

### 7.2.2 Phase ladders (D1 Table 8.4, GSFC Rule 1.06)

ESA's system margin is an assessment-study value. As the design matures, the system margin should shrink, and the ladder of values by phase is where policies differ most.

D1's Table 8.4, which this series uses, keeps ESA's maturity margins and sets the system margin to 20 % in Phases 0 and A, 10 % in Phase B, 5 % in Phase C (2 % at the system integration review) and 0 % in Phase D, when masses are measured and the margin to the allocation must simply stay non-negative [D1]. The Phase B to D values come from NASA Goddard's GSFC-STD-1000, Rule 1.06 (Table 1.06-1), which asks for more than 15 % at SRR, 10 % at PDR, 5 % at CDR and 2 % at SIR, and which also sets power margins against end-of-life capability of more than 25, 20, 15, 10 and 5 % from pre-Phase A to Phase D [GSFC-1000; D1].

**Table 7.2** — Margin policies compared, as used in this chapter.

| Resource | ESA SRE-PA/2011.097 (assessment study) | D1 Table 8.4 / GSFC-STD-1000 Rule 1.06 | EOSAT-1's own rule (`prop.yaml`) |
|---|---|---|---|
| Mass, per item | 5 / 10 / 20 % by maturity | Same | n/a |
| Mass, system | 20 % | 20 % (A), 10 % (B), 5 % (C), 0 % (D) | n/a |
| Power, system | 20 % on top of maturity | > 25 / 20 / 15 / 10 / 5 % of EOL capability (pre-A … D) | Margin ratio ≥ 1.10 in nominal operations (`power_budget.py`) |
| ΔV | +5 % on calculated manoeuvres, +100 % on orbit maintenance | n/a | +5 % Phase C margin, then +10 % operations reserve on the total |
| Propellant residual | 2 % | n/a | Within the blowdown model |
| Memory, processor | 50 % | n/a | n/a |
| Link | n/a | n/a | ≥ 3 dB at 5° (SR-LNK-001) |

*[Source: ESA-MARGIN; GSFC-1000 Rule 1.06, Table 1.06-1; D1 Table 8.4; prop.yaml; sim/tools/power_budget.py; X-04]*

Two cautions apply. GSFC measures mass margin as (allowable − predicted)/basic mass, while this book applies the system margin to the summed MEV and reports the margin against the allocation; the two percentages differ by the ratio of the allocation to the basic mass, which changes a margin by a few per cent of its own value when the allocation is close to the basic mass, as it is for EOSAT-1, and a reviewer comparing numbers across projects must know which definition each uses [GSFC-1000; D1]. And ECSS does not impose any of these ladders; the project chooses one in its SEP and is then bound by it. Section 7.5 shows that the choice can decide whether a budget closes.

### 7.2.3 ΔV, data, memory and processor margins

For the consumables and capacities other than mass and power, the policy is set line by line.

- **ΔV.** ESA separates manoeuvres that can be calculated accurately (a perigee-lowering burn of known size) from those that depend on an uncertain environment (drag make-up, which scales with atmospheric density). The first take 5 %; the second take 100 %, because a factor of two in density over a solar cycle is ordinary [ESA-MARGIN].
- **Data volume.** The margin is on the downlink capacity per day against the volume generated, with the pass statistics from a propagator (O1 gives EOSAT-1's).
- **Memory and processor.** ESA's 50 % allows for software growth, which is consistently underestimated early.
- **Link.** A link margin in decibels is already a margin; the policy sets its minimum at the worst geometry (EOSAT-1: 3 dB at 5°).

---

## 7.3 The mass budget from PDR to launch

### 7.3.1 Worked Example 7A: EOSAT-1's mass budget at SRR, PDR, CDR and AR

**Inputs.** The current best estimates are the thermal-node masses of `tcs.yaml` (structure 3.20, body panels 1.49, wings 2.14, OBC 0.35, battery 0.60, TT&C 0.30, payload 1.10, AOCS 0.90, propulsion dry 1.150 kg), with the 0.77 kg unallocated line of Chapter 6 (X-01), summing to the configured dry mass of 12.0 kg; propellant 0.400 kg (`prop.yaml`). Maturity categories by phase from X-03. System margin from D1 Table 8.4. Propellant residual 2 % [ESA-MARGIN]. Allocation: the CDS 6U typical maximum, 12.00 kg [CDS-14.1].

**Method.** Apply the two-level policy at each review: MEV per item at the phase's category, summed; system margin on the sum; propellant with residual added; margin against the allocation. At AR (Phase D) the masses are measured, so the CBE is the measured value with no maturity or system margin.

**Result.** Table 7.3 gives the per-item maturity treatment and Table 7.4 the budget by review.

**Table 7.3** — EOSAT-1 mass items, maturity categories (X-03) and maximum expected values.

| Item | CBE (kg) | Category A/B → C | MEV at SRR/PDR (kg) | MEV at CDR (kg) |
|---|---|---|---|---|
| Primary structure | 3.200 | C → C | 3.520 | 3.520 |
| Body panels (6) | 1.490 | C → C | 1.639 | 1.639 |
| Deployable wings (2) | 2.140 | A → A | 2.247 | 2.247 |
| OBC | 0.350 | B → A | 0.367 | 0.367 |
| Battery | 0.600 | A → A | 0.630 | 0.630 |
| TT&C | 0.300 | A → A | 0.315 | 0.315 |
| Imager | 1.100 | D → C | 1.320 | 1.210 |
| AOCS suite | 0.900 | C → B | 0.990 | 0.945 |
| Propulsion (dry) | 1.150 | C → B | 1.265 | 1.207 |
| Unallocated (X-01) | 0.770 | D → D | 0.925 | 0.925 |
| **Dry total** | **12.000** | | **13.218** | **13.005** |

*[Source: `analysis/ch07_margins.py` §7A; tcs.yaml; X-01, X-03]*

**Table 7.4** — EOSAT-1 mass budget by review against the CDS 6U figure of 12.00 kg.

| Review (phase) | Dry MEV (kg) | System margin | Dry predicted (kg) | Propellant + 2 % (kg) | Wet predicted (kg) | Margin vs 12.00 kg |
|---|---|---|---|---|---|---|
| SRR (A) | 13.218 | 20 %, 2.644 kg | 15.861 | 0.408 | 16.269 | −4.269 kg (−35.6 %) |
| PDR (B) | 13.218 | 10 %, 1.322 kg | 14.539 | 0.408 | 14.947 | −2.947 kg (−24.6 %) |
| CDR (C) | 13.005 | 5 %, 0.650 kg | 13.655 | 0.408 | 14.063 | −2.063 kg (−17.2 %) |
| AR (D, measured) | 12.000 | 0 % | 12.000 | 0.408 | 12.408 | −0.408 kg (−3.4 %) |

*[Source: `analysis/ch07_margins.py` §7A]*

![Figure 7.1](figures/out/fig_d2_07_1_mass_envelope.png)

**Figure 7.1** — Left: compound allowance above the CBE dry mass by phase for an all-category-A, all-C and all-D spacecraft, with EOSAT-1's mix (X-03). Right: EOSAT-1 wet mass by review, without and with the system margin, against the CDS 6U figure of 12.00 kg.

*[Source: `analysis/ch07_margins.py`; `figures/scripts/fig_d2_07_1_mass_envelope.py`]*

**Sanity check.** The four wet masses equal those computed by the volume's baseline script, `00_baseline_check.py`, which the analysis asserts. Two limiting cases bracket the SRR value: an all-category-A spacecraft would predict 15.528 kg and an all-D spacecraft 17.688 kg, and EOSAT-1's 16.269 kg lies between them, nearer the all-C value because most of its mass is in category C. The AR value can be checked by hand: $12.00 + 0.400 \times 1.02 = 12.408$ kg.

EOSAT-1's mix gives a compound allowance of 32.2 % above the CBE at SRR, 21.2 % at PDR and 13.8 % at CDR. The allowance falls faster between PDR and CDR than the system margin alone would suggest because the imager, the AOCS suite and the propulsion module move to lower maturity categories as their designs are confirmed.

### 7.3.2 Reading the result

The margin is negative at every review, and the reason is visible without the policy: the configured wet mass, 12.40 kg, already exceeds 12.00 kg. The policy shows how large the problem looked earlier in the project and how large an allocation the project should have asked for. For zero margin the allocation would have had to be 16.27 kg at SRR, 14.95 kg at PDR, 14.06 kg at CDR and 12.41 kg at AR; for the +10 % margin a prudent project would want at CDR, it would have had to be 15.63 kg.

A negative margin calls for one of three responses, and the budget's job is to say which.

1. **Change the design** when the excess can be removed at acceptable cost: lighter units, less propellant, a smaller structure. For EOSAT-1 this fails: the configuration offers no unit whose removal keeps every function, and propellant costs 1.64 m/s of ΔV per 10 g (Chapter 5).
2. **Change the allocation** when the limit itself can move: a different dispenser, a mission-specific agreement. For EOSAT-1 this is the answer, through the request for deviation of Chapter 6 and the dispenser slot limit owned by V2.
3. **Accept the departure with a waiver** when neither is possible and the risk is tolerable. For a launch mass this is not available to the project: the launch provider decides.

> **Design-review finding D2-DR-04.** *Mass margin negative at every review against the controlling allocation.* EOSAT-1's predicted wet mass exceeds the CDS 6U figure at every review (−35.6 %, −24.6 %, −17.2 %, −3.4 %), and the bare wet mass exceeds it by 0.40 kg. **Options.** (a) Replace the allocation with the dispenser slot limit through the RFD and requirement change of Chapter 6 (preferred), and report margins against it; (b) carry a mass reduction plan, for which no candidate exists without losing a function; (c) re-categorise the maturity of units with evidence (this changes the predicted value but not the 0.40 kg excess). **Owner:** system engineer with V2.

---

## 7.4 The power budget: modes, beta, end of life

A power budget differs from a mass budget in three ways. It is computed per **mode**, because a spacecraft that closes on average may fail in its most demanding mode. It is computed over the **orbit**, as energy in and energy out, because a battery-on-bus spacecraft can draw more than it generates for part of each orbit. And it is computed at the **worst case of the environment and the hardware**: the beta angle that gives the least generation, and the end-of-life array.

GSFC Rule 1.06 states the power margin against end-of-life capability [GSFC-1000; D1]:

$$m_P = \frac{P_{gen,EOL} - P_{load}}{P_{gen,EOL}}$$

and requires it to exceed 25 % before Phase A, falling to 5 % in Phase D. The alternative form, the margin over the load, $(P_{gen} - P_{load})/P_{load}$, is larger for the same numbers; a budget must state which it uses.

### 7.4.1 Worked Example 7B: EOSAT-1 at end of life

**Inputs.** The EOL orbit-average generation and loads come from `sim/tools/power_budget.py --profile all`, via O1's number log: at the worst-generation beta angle ($\beta = -31.2°$) the generation is 45.1 W, the nominal-imaging load 26.5 W, the nominal (no imaging) load 22.9 W and the continuous-imaging load 46.1 W; at the longest-eclipse beta ($\beta = -20.8°$) the generation is 47.0 W and the nominal-imaging load 26.4 W. From `eps.yaml`: cell efficiency 0.295, inherent degradation 0.85, temperature coefficient −0.0020 per °C from 28 °C to an array temperature of 65 °C, MPPT 0.97, harness 0.95, annual degradation 2.75 % over the three-year design life, wing cell area 2 × 0.120 m². Eclipse fraction 0.351 (O1).

**Method.** (i) Margin against capability, and against the GSFC ladder. (ii) The ESA rule, applied as required generation = load × (1 + mean maturity) × (1 + system margin), with an assumed load-weighted mean maturity of 10 %. (iii) A lower bound on generation from the wings alone, independent of the simulator, from the loss stack:

$$K = S\,\eta_{cell}\,\eta_{inh}\,[1 + \alpha_T (T - T_{ref})]\,\eta_{MPPT}\,\eta_{harn}, \quad P_{wings} \geq K_{EOL}\,A_w \cos\beta\,(1 - f_{ecl})$$

with $S = 1361$ W/m² and the drive tracking the Sun in the orbit plane, so only the out-of-plane angle $\beta$ costs power.

**Result.** The nominal-imaging margin is **41.2 %** of EOL capability (70.2 % over the load, a ratio of 1.70). It exceeds the GSFC threshold in every phase, including the 25 % of pre-Phase A. The ESA rule requires 26.5 × 1.10 × 1.20 = **35.0 W**, below the 45.1 W available. At the longest-eclipse beta the margin is 43.8 %. Continuous imaging at the worst beta gives **−2.2 %**: it does not close.

**Sanity check.** The loss stack gives $K_{BOL} = 291.2$ W/m² and, with ageing 1 − 0.0275 × 3 = 0.9175, $K_{EOL} = 267.2$ W/m² (the comment in `eps.yaml` quotes 292 and 267.9 W/m² after rounding its factors). The wings alone then deliver at least $267.2 \times 0.240 \times \cos 31.2° \times (1 - 0.351) = 35.6$ W on orbit average, so the simulator's 45.1 W needs about 9.5 W from the body-mounted cells, which is plausible for 0.198 m² of body cells partly lit through the orbit. The two routes agree in order and in sign.

![Figure 7.2](figures/out/fig_d2_07_2_power.png)

**Figure 7.2** — Left: EOSAT-1 EOL power margin in nominal imaging (41.2 %) and continuous imaging (−2.2 %) against the GSFC-STD-1000 Rule 1.06 ladder. Right: orbit-average loads against the 45.1 W EOL generation at the worst beta angle, with the ESA-rule requirement and the analytic wings-only lower bound.

*[Source: `analysis/ch07_margins.py` §7B; O1 numbers.json from sim/tools/power_budget.py; eps.yaml; `figures/scripts/fig_d2_07_2_power.py`]*

### 7.4.2 A margin closed by an operating rule

The continuous-imaging case is a design that does not close in one mode and is accepted with a rule. The simulator's power tool interpolates linearly between the nominal profile (no imaging, 22.9 W) and continuous imaging (46.1 W) to find the largest imaging duty for which the orbit-average budget still closes with the design ratio of 1.10:

$$d_{max} = \frac{P_{gen}/1.10 - P_{nom}}{P_{cont} - P_{nom}} = \frac{45.1/1.10 - 22.9}{46.1 - 22.9} = 78.0\ \%$$

(the tool, using unrounded loads, reports 77.9 %, the value quoted in SR-PWR-002). Imaging up to that duty closes the budget; beyond it, the battery discharges orbit by orbit until the payload line is shed at 28.4 V. The requirement is therefore verified by analysis plus an operating rule in the planner and the procedures, and the departure from "positive margin in every mode" is recorded as a waiver (Problem 7.9). The register carries the residual risk as R-06, continuous imaging by operator error.

---

## 7.5 ΔV and propellant

### 7.5.1 Worked Example 7C: two policies, two answers

**Inputs.** From `prop.yaml`: dry mass 12.0 kg, propellant 0.400 kg, specific impulse 220 s at BOL falling to 196 s at EOL in blowdown (208 s mean); the blowdown-integrated capability quoted in the file, 65.8 m/s. ΔV lines, classified as ESA does: calculated (disposal 34.3, SMA/LTAN biasing 3.0, collision avoidance for six events 0.6, commissioning 1.0 m/s; total 38.9 m/s) and orbit maintenance (drag make-up for two years at the design density 15.1, eccentricity control 1.5 m/s; total 16.6 m/s).

**Method.** Capability by the rocket equation,

$$\Delta v = I_{sp}\,g_0 \ln\frac{m_0}{m_f}$$

at the mean specific impulse. Requirement under the EOSAT-1 rule: (38.9 + 16.6) × 1.05 × 1.10. Requirement under ESA's rule: 38.9 × 1.05 + 16.6 × 2.

**Result.** The capability is **66.9 m/s** at 208 s (70.7 m/s at the BOL specific impulse, 63.0 m/s at EOL). The EOSAT-1 rule requires **64.1 m/s**, a margin of **+2.8 m/s (+4.3 %)**, or +1.7 m/s against the blowdown-integrated 65.8 m/s. ESA's rule requires 40.8 + 33.2 = **74.0 m/s**, a margin of **−7.2 m/s**.

![Figure 7.3](figures/out/fig_d2_07_3_dv.png)

**Figure 7.3** — EOSAT-1 ΔV requirement stack under the EOSAT-1 rule (+5 % then +10 % on the total) and under ESA SRE-PA/2011.097 (+5 % on calculated manoeuvres, +100 % on orbit maintenance), against the capability at the mean specific impulse and the blowdown-integrated capability.

*[Source: `analysis/ch07_margins.py` §7C; prop.yaml; ESA-MARGIN; `figures/scripts/fig_d2_07_3_dv.py`]*

**Sanity check.** The EOSAT-1 requirement equals the "TOTAL REQUIRED 64.1 m/s" printed in `prop.yaml`; the BOL capability, 70.7 m/s, equals O1's number log. The ESA requirement can be done by hand: 38.9 × 1.05 = 40.8 and 16.6 × 2 = 33.2. The propellant needed for 64.1 m/s at 208 s is $12.0\,[\exp(64.1/(208 \times 9.807)) - 1] = 0.383$ kg, below the 0.400 kg load.

### 7.5.2 Reading the result

The two policies agree on the calculated manoeuvres and disagree on the uncertain one. ESA doubles drag make-up because the density at 513 km varies by more than a factor of two over a solar cycle; EOSAT-1's rule applies 15.5 % to everything. The question for the board is how sensitive the margin is to the drag line. Two sensitivity cases answer it:

- With drag 1.5 times the design case, the EOSAT-1 rule requires 72.8 m/s and the margin is −5.9 m/s.
- The margin under the EOSAT-1 rule reaches zero when drag is **1.16 times** the design case.

A 16 % excess over the design density is well inside the variation of a solar cycle; `prop.yaml` accordingly describes the budget as closing "but thinly" and sets a policy to keep at least 38 m/s (the disposal burn plus 10 %, 37.7 m/s) in reserve from mid-mission, unavailable for drag make-up. That reserve turns an uncertain margin into a decision rule for operations: if drag runs high, the project spends less on orbit maintenance and accepts a lower orbit and shorter life, but never spends the disposal propellant. Two further details tighten the picture. With ESA's 2 % residual treated as unusable, the capability falls to 65.5 m/s and the margin to +1.4 m/s. And the series baseline notes that the configured drag area (0.07 m²) is below the body ram face (0.0827 m²), so the design case itself may be optimistic; S5 owns the corrected value [EOSAT1_SERIES_BASELINE].

> **Design-review finding D2-DR-02.** *ΔV budget closes under the project's own rule only.* Margin +2.8 m/s (+4.3 %) under the EOSAT-1 rule; −7.2 m/s under ESA SRE-PA/2011.097; zero under the EOSAT-1 rule at 1.16 times the design drag. **Options.** (a) Record in the SEP that the EOSAT-1 rule governs, with the 38 m/s disposal reserve as the protection against high drag, and accept the residual risk (R-02) at QR; (b) raise the orbit-maintenance margin to 100 % and reduce the planned drag make-up, accepting a lower operational orbit late in the mission; (c) increase the propellant load, which needs tank volume (237 cm³ of ullage at 22 bar) and makes the mass finding D2-DR-04 worse by every gram added. **Owner:** system engineer with S5 and O3.

---

## 7.6 Data, link and pointing budgets in brief

**Data.** One EOSAT-1 image of 4 MiB takes 262.1 s to downlink at 128 kbit/s, 58 % of the 450 s mean pass in O1's contact statistics; two images take 524.3 s, 117 % of a mean pass and close to the 570 s longest pass, and the HIGH rung is allowed only above 10° elevation, which is a fraction of each pass. The data budget therefore supports one image per good pass, which is how SR-DAT-001 is written. Storage does not bind: the 20 000 MB store holds 5000 raw images, or 3333 with ESA's 50 % memory margin. Chapter 5 records that the 4 MiB image is a courseware value (D2-DR-01), so this budget serves operations training and says little about the physical instrument.

**Link.** The worst-case downlink margin is 26.0 dB on the HIGH rung at 5° from Troll (Chapter 5), 23.0 dB above the 3 dB requirement. The margin protects the open power flux density finding more than the link.

**Pointing.** In NOMINAL mode the AOCS holds a closed-loop pointing error of 0.020° (1σ) (`aocs.yaml`). From 513 km that moves the nadir point by 179 m (1σ), 5.4 pixels of 33.4 m, and 537 m at 3σ, 0.20 % of the 273.5 km swath. For ocean-colour mapping at this ground sample distance the pointing budget is comfortable; a geolocation requirement would be met by knowledge (star tracker and GPS) more than by control.

*[Source: `analysis/ch07_margins.py` §7.6; payload.yaml; ttc.yaml; aocs.yaml; O1 number log]*

---

## 7.7 Margin history and the MPIAT finding

A single margin is a snapshot. A margin history, plotted against the policy envelope at each review, shows whether the design is converging or eroding, and a board that sees only the snapshot cannot tell the difference between a margin that has been stable for a year and one that has halved since the last review.

The Mars Program Independent Assessment Team, chaired by Thomas Young, reviewed the losses of Mars Climate Orbiter and Mars Polar Lander and reported in March 2000 [MPIAT]. One of its findings speaks directly to margins: with cost and schedule fixed and the content of the missions fixed, the only variable left to the project was its margin, and the projects spent it. The team also found that the Mars '98 projects had been underfunded by at least 30 % against what their content needed [MPIAT]. For a budget owner the consequence is that margin is what a constrained project consumes first, without anyone deciding to, unless someone tracks it and makes each use of it a decision.

### 7.7.1 Worked Example 7D: EOSAT-1's margin history SRR → AR

**Inputs.** The mass budget by review (Table 7.4); the power and ΔV states after each change of Chapter 6 (Table 6.5), assigned to reviews as the changes were approved: SRR at state S0, PDR at S2 (ECR-001 and ECR-002 approved before PDR), CDR at S4 (ECR-003 and DCR-004 closed in the CDR pack), QR and AR at S5 (ECR-005 approved after CDR).

**Method.** Plot each margin by review against its required floor: mass margin ≥ 0 (the system margin is already inside the predicted value); power margin above the GSFC ladder; ΔV margin ≥ 0 under the governing rule.

**Result.**

**Table 7.5** — EOSAT-1 margin history by review.

| Review | Mass margin vs 12.00 kg | EOL power margin | ΔV margin (EOSAT-1 rule) |
|---|---|---|---|
| SRR | −35.6 % | 23.8 % | +10.6 m/s (+18.9 %) |
| PDR | −24.6 % | 23.8 % | +42.4 m/s (+173.2 %) |
| CDR | −17.2 % | 41.2 % | +42.4 m/s (+173.2 %) |
| QR | −17.2 % | 41.2 % | +2.8 m/s (+4.3 %) |
| AR | −3.4 % | 41.2 % | +2.8 m/s (+4.3 %) |

*[Source: `analysis/ch07_margins.py` §7D, from `ch06_results.json`]*

![Figure 7.4](figures/out/fig_d2_07_4_history.png)

**Figure 7.4** — EOSAT-1 margin history from SRR to AR for mass (against 12.00 kg), EOL power, and ΔV under the EOSAT-1 rule, with the required floor of each.

*[Source: `analysis/ch07_margins.py`; `figures/scripts/fig_d2_07_4_history.py`]*

**Sanity check.** The AR column reproduces NUMBERS H1 (−3.4 %), H2 (41.2 %) and H3 (+2.8 m/s), which come from a different script.

The three histories tell three different stories, and none of them follows the textbook burn-down of a margin that shrinks smoothly as the design matures.

- **Mass** improves at every review only because the policy's allowances shrink; the configured mass never changes. The downward trend comes from the margin policy alone; the information the board needs is the constant 0.40 kg excess.
- **Power** jumps at CDR when the OBC line is rebalanced (ECR-003) and gives back a little when the cooler error is corrected (DCR-004). A margin that rises after a review deserves the same scrutiny as one that falls: it may mean an earlier value was wrong.
- **ΔV** rises fourfold with the orbit change and then collapses when the disposal burn is added. Both the rise and the collapse followed from decisions about the mission taken outside the propulsion design. The PDR value of +42.4 m/s was spare only because a requirement (SR-EOL-001) had stopped being met without anyone noticing (Chapter 6, D2-DR-05).

The practical rule for a review board is to ask, for every margin that changed by more than a few points since the last review, which change caused it, and to check that the change's impact analysis named it.

---

## 7.8 EOSAT-1's budgets across the lifecycle

A budget that is verified by analysis should be verified on every change, by a script that reads the controlled configuration and fails when the margin falls below its policy. EOSAT-1's simulator repository has two such scripts already. `sim/tools/power_budget.py` sweeps the beta angle over a year, ticks the production power and thermal models at end of life, and exits with a non-zero status if the worst-beta margin ratio in nominal operations falls below 1.10 or if the nominal profile sheds load; `sim/tools/link_budget_ladder.py` computes the margin per rung and station and reports "OK" only if every rung closes with at least 3 dB. D2's `analysis/ch07_margins.py` adds the mass and ΔV budgets in the same pattern and asserts its results against the volume's baseline script.

**Table 7.6** — EOSAT-1 budgets, their policies and their automated checks.

| Budget | Policy (governing) | Value at AR | Status | Automated check |
|---|---|---|---|---|
| Mass (wet, predicted) | D1 Table 8.4; allocation 12.00 kg pending RFD | 12.408 kg, −3.4 % | Deviation required (D2-DR-04) | `analysis/ch07_margins.py` |
| Power, nominal imaging, EOL | GSFC Rule 1.06; ratio ≥ 1.10 | 41.2 % of capability | Met | `sim/tools/power_budget.py` (exit status) |
| Power, continuous imaging | Operating rule, duty ≤ 77.9 % | −2.2 % | Waiver with operating rule | Same tool, sustainable-duty table |
| ΔV | EOSAT-1 rule; 38 m/s disposal reserve | +2.8 m/s (+4.3 %) | Met; ESA rule not met (D2-DR-02) | `analysis/ch07_margins.py` |
| Link, HIGH rung, 5° | ≥ 3 dB | 26.0 dB | Met | `sim/tools/link_budget_ladder.py` |
| Data | One image per good pass | 262.1 s per image, 58 % of mean pass | Met (courseware image size) | `analysis/ch07_margins.py` |
| Pointing | none set | 179 m (1σ) on ground | Comfortable | `analysis/ch07_margins.py` |

*[Source: `analysis/ch07_margins.py`; sim/tools/power_budget.py; sim/tools/link_budget_ladder.py; O1 number log]*

TOOLS.md proposes `margintrack`, a small C2O tool that would hold these budgets per phase with their maturity categories and plot the history against the policy; the tool map lists the same function under `se_trace`. Neither exists yet, so this chapter computes with its own script; its validation cases (D1's EOSat-3U Phase A budget and the H1–H3 numbers of this volume) are listed for the appendix.

---

## Summary

A technical budget allocates a limited resource among its consumers and holds a margin against what is not yet known. ECSS-E-ST-10C Rev.1 gives the budget a DRD (Annex I) and leaves the margin policy to the SEP. The policy has two levels: a maturity margin per item (5, 10 or 20 %) and a system margin on the sum that falls by phase (D1: 20, 10, 5, 0 %; GSFC power: more than 25 to 5 % of EOL capability). ΔV, data, memory and link margins are set line by line, and ESA's rule of 100 % on orbit maintenance reflects the variability of the atmosphere.

EOSAT-1's mass margin is negative at every review against the CDS figure (−24.6 % at PDR, −3.4 % at AR), because the configured wet mass already exceeds 12.00 kg; the remedy is an allocation change through a deviation. Its power margin is 41.2 % of EOL capability in nominal imaging, above every threshold, and continuous imaging (−2.2 %) is closed by an operating rule at 77.9 % duty. Its ΔV margin is +2.8 m/s under its own rule and −7.2 m/s under ESA's, reaches zero at 1.16 times the design drag, and is protected by a 38 m/s disposal reserve. The margin history shows that margins move with decisions as much as with design maturity, and MPIAT shows that under fixed cost and schedule margin is what a project spends first. Every one of these numbers comes from a script that runs on the controlled configuration.

---

## Problems

**7.1** Redo Worked Example 7A at PDR with every item in maturity category C. What is the predicted wet mass and the margin against 12.00 kg? Compare with EOSAT-1's mix and explain the small difference.

**7.2** What allocation would give EOSAT-1 a +10 % mass margin at CDR under D2's policy?

**7.3** Compute the EOL power margin in nominal imaging at the longest-eclipse beta angle ($\beta = -20.8°$, generation 47.0 W, load 26.4 W). Why is the worst-generation case and not the longest-eclipse case the sizing case for the margin?

**7.4** Treat ESA's 2 % propellant residual as unusable. What is EOSAT-1's ΔV capability at 208 s, and its margin under the EOSAT-1 rule?

**7.5** Recompute Worked Example 7C with the drag make-up at 1.5 times the design case. What is the required ΔV under the EOSAT-1 rule and the margin? At what multiple of the design drag does the margin reach zero?

**7.6** The operations team asks to downlink two images per pass. Using a mean pass of 7.5 min and a longest pass of 9.5 min, does the data budget allow it? What would have to change?

**7.7** Apply ESA's 50 % memory margin to EOSAT-1's 20 000 MB payload store with 4 MB images. How many images may the plan hold in store?

**7.8** A project's EOL power margin was 30.0 % at month 0, 27.0 % at month 4, 24.5 % at month 8 and 21.0 % at month 12. Fit a straight line. What is the burn rate, what margin do you predict at CDR in month 14, and in which month does the trend cross the 10 % Phase C threshold?

**7.9** Write the request for waiver for EOSAT-1's continuous-imaging mode: the requirement, the departure, the analysis, the operating rule (with its number), the residual risk and the verification of the rule.

## Answers

**7.1** 14.928 kg; −24.4 %. EOSAT-1's mix (14.947 kg) differs by 0.019 kg because its category-D items (imager, unallocated) outweigh its category-A items' savings by a little.

**7.2** 15.63 kg.

**7.3** 43.8 %. The worst-generation beta gives the least energy per orbit for the same loads, so the margin is smallest there (41.2 %).

**7.4** 65.5 m/s; margin +1.4 m/s.

**7.5** 72.8 m/s required; margin −5.9 m/s; zero margin at 1.16 times the design drag.

**7.6** No: two images take 524.3 s, 117 % of a mean pass and close to the 570 s longest pass, and the HIGH rung is allowed only above 10°. It would need a higher rate, more stations or on-board compression credited in the budget.

**7.7** 3333 images (5000 raw capacity divided by 1.5).

**7.8** Burn rate −0.738 percentage points per month; 19.7 % at month 14; crosses 10 % at month 27.2.

**7.9** Requirement SR-PWR-001 (positive EOL margin in imaging at worst beta); departure −2.2 % in continuous imaging; analysis by `power_budget.py`; rule: imaging duty ≤ 77.9 % per orbit at worst beta, enforced by the planner and procedures; residual risk R-06; verified by planner tests and a simulator demonstration before ORR.

---

## References

[CDS-14.1], [D1], [ECSS-E-ST-10], [EOSAT1_SERIES_BASELINE] (`books/kit/EOSAT1_SERIES_BASELINE.md`), [ESA-MARGIN], [GSFC-1000], [MPIAT], [O1]; EOSAT-1 configuration `sim/configs/eosat1/` (prop.yaml, eps.yaml, tcs.yaml, aocs.yaml, payload.yaml, ttc.yaml); `sim/tools/power_budget.py`, `sim/tools/link_budget_ladder.py`; analysis scripts `analysis/00_baseline_check.py`, `analysis/ch07_margins.py`.
