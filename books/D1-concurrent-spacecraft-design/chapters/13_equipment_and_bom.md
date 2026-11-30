# Part III — Integration, Verification and Operations

# Chapter 13 — Equipment Selection and Bill of Materials

> **Recommended background.** SMAD4 Ch. 14 (Overview of spacecraft design) and Ch. 11 (Cost estimating); NASA NPR 7123.1D Appendix E (Technology readiness levels); ECSS-E-HB-11A (TRL guidelines); ECSS-Q-ST-20C (Quality assurance); ECSS-E-ST-10-24C (Interface management); NASA SEH Rev 2 §6.8 (Decision analysis). This chapter assumes the subsystems have been sized (Chapters 9–12) and that candidate components have been identified for each; it turns those candidates into a procurable, traceable bill of materials. The trade-study method is that of Chapter 4 §4.5 and the interface codes are those of Chapter 8 Table 8.2.

## Learning objectives

By the end of this chapter, you will be able to:

1. Apply a structured make/buy/reuse decision framework to component selection
2. Evaluate COTS components against requirements using TRL and heritage criteria
3. Construct a bill of materials (BOM) with full traceability to requirements
4. Identify export-control constraints (ITAR, EAR, Canadian Controlled Goods) for selected equipment
5. Verify interface compatibility (RF, electrical, mechanical) during component selection
6. Track cumulative mass, power and cost budgets as selections are made

Vendor products named in this chapter are representative examples, and naming one does not endorse it; prices are illustrative (2026) and given in Canadian dollars (CAD; kCAD = thousand CAD), converted from euro estimates at the Bank of Canada 2025 annual average of 1.5782 CAD/EUR and rounded. Masses and powers of named products are datasheet values (see Chapter 12 §12.5.2 and its references).

---

## 13.1 The make/buy/reuse decision

Before selecting any hardware, the project must decide the procurement strategy for each subsystem. This is a fundamental systems-engineering decision that affects cost, schedule, risk and performance.

*[Source: NASA SEH Rev 2 §6.8 "Decision Analysis"; ECSS-M-ST-10C Rev. 1 §5.4]*

### 13.1.1 Decision framework

For each subsystem or component, three questions are asked in order (Figure 13.1); the first "yes" fixes the procurement strategy, and only a component that fails all three is made.

![Make/buy decision flow: COTS product exists, buy; else flight-proven hardware exists, reuse; else existing hardware can be modified, modify; else make](../assets/figures/fig_make_buy_flow.png)

**Figure 13.1** — The make/buy/reuse/modify decision. Each "yes" exits to the strategy on the right, ordered from lowest to highest risk, schedule and cost.

### 13.1.2 Make/buy/reuse trade matrix

| Factor | Buy (COTS) | Reuse (heritage) | Modify | Make (custom) |
|--------|-----------|-------------------|--------|---------------|
| **Cost (NRE)** | None | None–low | Moderate | High |
| **Cost (recurring)** | Vendor price | Reproduction cost | Vendor + delta | Full development |
| **Schedule** | 4–16 weeks lead | 8–24 weeks | 12–36 weeks | 12–48 months |
| **Risk** | Low (if TRL ≥ 7) | Low (flight-proven) | Medium | High |
| **Performance** | Fixed by vendor | Fixed by heritage | Tuneable | Fully customisable |
| **IP ownership** | Vendor retains | May be shared | Negotiated | Full ownership |
| **Qualification** | Vendor-provided data | Delta-qualification only | Partial re-qualification | Full qualification |

### 13.1.3 Non-recurring engineering cost

> **Key equation — non-recurring engineering (NRE) cost estimate:**
>
> $$C_{\text{NRE}} = N_{\text{hours}} \cdot r_{\text{hour}} + C_{\text{material}} + C_{\text{facility}} + C_{\text{test}}$$
>
> where $N_{\text{hours}}$ is the engineering labour, $r_{\text{hour}}$ the loaded hourly rate, and the remaining terms the material, facility and test costs of the development.
>
> For COTS: NRE is near zero (the vendor absorbs the development cost).
> For custom: NRE can be 3–10× the unit recurring cost. Chapter 16 develops the cost-estimating relationships that put this in context.

### 13.1.4 Worked example

*Problem:* A 6U CubeSat mission needs a fine sun sensor with 0.1° accuracy. Three options:

| Option | Type | Accuracy | Mass | Cost (CAD, illustrative, 2026) | TRL | Lead time |
|--------|------|----------|------|------|-----|-----------|
| COTS fine sun sensor (representative) | COTS | 0.1° | 35 g | 24 kCAD | 9 | 8 weeks |
| In-house photodiode array | Custom | 0.05° | 20 g | 13 kCAD + 400 h NRE | 4 | 12 months |
| Modified heritage sensor | Reuse | 0.08° | 40 g | 9 kCAD + 80 h delta-qualification | 7 | 16 weeks |

*Decision:* The COTS option meets the requirement, has TRL 9, the lowest schedule risk, and a total cost of 24 kCAD versus 13 kCAD + ~63 kCAD NRE (400 h at a loaded rate of ~158 CAD/h) for the custom option. **Buy.**

---

## 13.2 Technology readiness level (TRL) assessment

TRL is the standard metric for technology maturity. It was developed by NASA in the 1970s and is now used universally in space programmes. Figure 13.2 shows the nine-step ladder.

*[Source: TRL definitions from NASA NPR 7123.1D Appendix E (a US government work, public domain); see also ECSS-E-HB-11A "Technology Readiness Level (TRL) Guidelines"]*

![Technology readiness level ladder.](../assets/figures/fig_trl.png)

**Figure 13.2** — The nine technology readiness levels, from basic principles observed (TRL 1) to flight-proven (TRL 9), with the environment in which each level's evidence must be produced. The gap between TRL 6 and TRL 7 (from a relevant environment on the ground to the operational environment in space) is the one that costs the most to cross.

### 13.2.1 TRL scale with decision criteria

| TRL | Definition | Evidence required | CubeSat decision |
|-----|-----------|-------------------|-----------------|
| 1 | Basic principles observed | Published research | Do not select |
| 2 | Technology concept formulated | Analytical studies | Do not select |
| 3 | Experimental proof of concept | Laboratory measurements | Do not select |
| 4 | Component validated in laboratory | Breadboard tested | High risk — avoid unless no alternative |
| 5 | Component validated in relevant environment | Engineering model tested | Acceptable for technology-demonstrator missions |
| 6 | System/subsystem model demonstrated in relevant environment | Prototype in relevant environment | Acceptable with risk mitigation |
| 7 | System prototype demonstrated in operational environment | Prototype tested in space | Preferred minimum for CubeSats |
| 8 | Actual system completed and qualified | Flight-qualified hardware | Strong preference |
| 9 | Actual system flight-proven | Successful on-orbit operation | Lowest risk |

### 13.2.2 TRL and risk relationship

TRL is a maturity scale: it says where the evidence for a component was produced, and it does not give the probability that the component will fail. What it does predict, in the experience recorded across NASA and ESA programmes, is the *shape* of the risk: an item below TRL 6 still has to cross the relevant-environment test, and that crossing is where redesigns, schedule slips and cost growth concentrate. For that reason TRL ≥ 6 at PDR is the usual threshold for mission-critical components, and every item below it should carry a technology-development plan and an entry in the risk register (Chapter 15), with the test that will raise it named and scheduled.

### 13.2.3 Real mission example: MarCO (Mars Cube One)

NASA's MarCO A and B (launched 5 May 2018 with InSight) were the first interplanetary CubeSats. They combined bought-in equipment with new JPL developments:
- Iris X-band/UHF radio (JPL; new, the first deep-space CubeSat radio)
- Deployable X-band reflectarray high-gain antenna (JPL; new)
- XACT attitude-control system (Blue Canyon Technologies; a commercial product)
- R-236fa cold-gas thrusters (VACCO)

The new JPL items were the technology demonstration and drew most of the development and test effort; buying the attitude control and propulsion let a small team concentrate on them. Both spacecraft relayed InSight's landing data in November 2018.

If you must fly a low-TRL component, expect it to dominate your schedule and risk register, and buy mature equipment everywhere else.

*[Source: Klesh, A. T., Baker, J. & Krajewski, J., "MarCO: Flight Review and Lessons Learned", SSC19-III-04, 33rd Annual AIAA/USU Conference on Small Satellites, 2019; NASA JPL, InSight launch press kit, MarCO appendix]*

---

## 13.3 Bill of materials (BOM) construction

The BOM is the definitive list of all hardware, software and consumables required to build the satellite. Procurement works from it, and it is where the design passes to purchasing.

### 13.3.1 BOM structure

A properly structured BOM follows the work-breakdown-structure hierarchy in five levels: spacecraft (level 0, S/C-001), subsystem (level 1, e.g. EPS-000), assembly (level 2, e.g. EPS-SA-000 Solar array assembly), component (level 3, e.g. EPS-SA-001 Solar cell string) and part (level 4, e.g. EPS-SA-001-01 Azur 3G30C cell). Figure 13.3 shows these levels with the roll-up columns that each parent node carries.

![BOM hierarchy tree with roll-up columns](../assets/figures/fig_bom_tree.png)

**Figure 13.3** — The BOM as an indented tree from spacecraft (level 0) to part (level 4), illustrated for the EPS branch of a 3U CubeSat with representative values. Each parent row rolls up its children: mass, power and cost are quantity-weighted sums, the TRL column carries the lowest TRL beneath it and the lead-time column the longest, so the spacecraft row shows at a glance which item (here the TRL 6 payload, 26 weeks) drives the risk and the schedule.

### 13.3.2 BOM fields

| Field | Description | Example |
|-------|------------|---------|
| **Item ID** | Unique hierarchical identifier | EPS-BAT-001 |
| **Description** | Component name and model | GomSpace NanoPower P31u |
| **Manufacturer** | Vendor name | GomSpace A/S |
| **Part number** | Manufacturer part number or order code | (from the vendor quotation) |
| **Quantity** | Number required | 1 |
| **Unit mass (g)** | Per-item mass | 100 |
| **Unit power (W)** | Peak / average power draw | 0.16 (own consumption) |
| **Unit cost (CAD)** | Procurement cost | 13 400 (illustrative) |
| **TRL** | Technology readiness level | 9 |
| **Heritage** | Previous mission(s) flown | GOMX-3, GOMX-4 |
| **Lead time** | Procurement lead time | 12 weeks |
| **ECCN/USML** | Export classification | EAR99 |
| **Status** | Selected / ordered / received / tested | Selected |

In a concurrent-design tool the BOM is generated automatically from the equipment selections: each selected component becomes a BOM entry with its quantity, and the export carries both the parametric estimate and the actual COTS data side by side for comparison. Built by hand, the same table is the single source from which the mass, power and cost budgets are re-totalled (Chapter 12 §12.5).

### 13.3.3 BOM mass total

> **Key equation — BOM mass total:**
>
> $$M_{\text{BOM}} = \sum_i m_i\, q_i + M_{\text{harness}} + M_{\text{fasteners}} + M_{\text{margin}}$$
>
> where:
> - $m_i$ = unit mass of component $i$
> - $q_i$ = quantity of component $i$
> - $M_{\text{harness}}$ = harness mass (typically 5–8 % of dry mass for CubeSats)
> - $M_{\text{fasteners}}$ = mechanical fasteners, standoffs, thermal hardware (~3–5 %)
> - $M_{\text{margin}}$ = equipment and system margins per the two-level schedule of Chapter 8 Table 8.4 (20 % system margin at Phase A)

### 13.3.4 Worked example — 6U CubeSat BOM summary

The subsystem-level roll-up below is for a 6U Earth-observation CubeSat (the allocation line is the 6U deployer limit of Chapter 12 §12.1.1). Compare it with the 3U equipment list of Chapter 12 §12.5.2.

| Subsystem | Components | Total mass (g) | Total power (W) | Total cost (kCAD, illustrative) |
|-----------|-----------|----------------|-----------------|-------------------|
| Structure | Rails, panels, fasteners | 350 | 0 | 12.6 |
| EPS | Solar array + battery + board | 420 | 0.5 | 28.4 |
| OBC | Flight computer + storage | 80 | 1.2 | 15.8 |
| AOCS | Star tracker + magnetorquers + reaction wheels | 550 | 4.5 | 71.0 |
| TTC | S-band transceiver + patch antenna | 180 | 8.0 (TX) | 34.7 |
| Thermal | MLI + heaters | 60 | 2.0 (peak) | 4.7 |
| Payload | Multispectral imager | 800 | 12.0 | 102.6 |
| Harness | Cables, connectors | 180 | 0 | 3.9 |
| **Total** | | **2620** | **28.2 (peak)** | **273.7** |
| Allocation (6U) | | 12 000 | 40.0 (array EOL) | 395 |
| Margin | | 9380 (78 %) | 11.8 (30 %) | 121 (31 %) |

The 78 % mass margin is typical of an early 6U design with a 3U-class payload, where the form factor was chosen for its volume and power and mass is far from the limit. The margins to watch are power (30 % with every load at peak simultaneously, which the mode table of Chapter 18 will show never happens) and cost (31 %, before the margins of Chapter 16 are applied).

---

## 13.4 Export control and procurement

Export control is one of the most commonly overlooked aspects of CubeSat missions, especially for international teams. Violations carry severe penalties (criminal prosecution, programme cancellation). Chapter 2 §2.8 describes the Canadian regime; this section gives the engineer's view of what it means for component selection.

*[Source: ITAR — 22 CFR Parts 120–130; EAR — 15 CFR Parts 730–774; Canadian Controlled Goods Program — Defence Production Act]*

### 13.4.1 Export control regimes

| Regime | Governing law | Applies to | Key concern for CubeSats |
|--------|-------------|-----------|-------------------------|
| **ITAR** | US Arms Export Control Act | Defence articles (USML Categories IV, XI, XV) | Star trackers, rad-hard processors, some GPS receivers |
| **EAR** | US Export Control Reform Act of 2018 (formerly the Export Administration Act) | Dual-use items (CCL) | Most COTS space components (ECCN 9A515) |
| **Canadian CGP** | Defence Production Act | Controlled goods in Canada | Handling US-origin ITAR items in Canadian facilities |
| **Wassenaar** | Wassenaar Arrangement | Multilateral export controls | Encryption, high-accuracy GNSS, imaging sensors |

### 13.4.2 Component classification decision

Classification starts with the US Munitions List and only then turns to the Commerce Control List (Figure 13.4).

![Export classification flow: on the USML, ITAR-controlled; else classified under an ECCN on the CCL, EAR-controlled; else likely EAR99](../assets/figures/fig_export_classification.png)

**Figure 13.4** — Export-control classification of a component. An item subject to the EAR that matches no entry of the Commerce Control List is EAR99, so a component outside ECCN 9A515 can still be controlled under another ECCN (encryption under 5A002, for example).

### 13.4.3 Common ITAR-controlled CubeSat components

| Component type | Why controlled | Alternative |
|---------------|---------------|------------|
| Radiation-hardened processors | Military-grade radiation tolerance | COTS processors with software mitigation (Chapter 12 §12.3.2) |
| High-accuracy star trackers (< 1 arcsec) | Missile-guidance applicability | Lower-accuracy models (> 5 arcsec) |
| Certain GPS/GNSS receivers | Above COCOM limits (> 18 km altitude, > 515 m/s) | Space-rated receivers with COCOM compliance |
| Propulsion systems (some) | Missile technology | Cold-gas or water-based systems |
| Encryption modules | Signals intelligence | Open-source encryption (may still need EAR review) |

### 13.4.4 Procurement workflow

1. **Requirements**: derive the component specification.
2. **Market survey**: identify candidate COTS products.
3. **Export classification**: request the ECCN from the vendor.
4. **Trade study**: score and rank candidates.
5. **Request for quote**: obtain pricing and lead times.
6. **Purchase order**: commit to procurement.
7. **Incoming inspection**: verify against the purchase order and datasheet.
8. **Integration**: install and functionally test.

### 13.4.5 Illustrative example: export-control impact

BRITE-Constellation (Austria, Canada and Poland) is a fleet of six nanosatellites for stellar photometry built on the generic nanosatellite bus of the Space Flight Laboratory (SFL) of the University of Toronto. The two Austrian satellites, UniBRITE and BRITE-Austria, were built at SFL in Toronto with support from TU Graz; the two Canadian satellites are BRITE-Toronto and BRITE-Montréal. A multinational project of this kind shows where export control bites. If any unit contained a US-origin ITAR item, the project would typically need:
- Technical Assistance Agreements (TAAs) before technical data could be shared with the foreign partners
- Controlled Goods registration for the Canadian team handling the item
- Export permits for each shipment between the partner countries and the launch site
- Months of lead time and a named person to manage the paperwork

The published BRITE accounts do not report the project's own compliance effort; the list describes what such a configuration generally entails.

Start export classification as soon as components are identified, because a single ITAR component can add 6–12 months to the schedule.

*[Source: Weiss, W. W. et al., "BRITE-Constellation: Nanosatellites for Precision Photometry of Bright Stars", *PASP* 126, 573, 2014]*

---

## 13.5 Interface compatibility verification

As components are selected, every interface must be verified for compatibility. The three interface categories that most often bite at selection time are RF (R), electrical (E) and mechanical (M), in the letter codes of Chapter 8 Table 8.2.

### 13.5.1 RF chain compatibility

The RF chain (transponder, cable, antenna) must be frequency-matched. This is the most common equipment incompatibility for CubeSat newcomers.

| Rule | Correct example | Incorrect example |
|------|----------------|-------------------|
| **Band match** | S-band transponder + S-band patch antenna | S-band transponder + X-band horn |
| **Impedance match** | 50 Ω transponder + 50 Ω cable + 50 Ω antenna | Mixed impedances cause reflections |
| **Connector match** | SMA on transponder + SMA–SMA cable + SMA on antenna | SMA to N-type needs an adapter (loss) |
| **Polarisation** | RHCP antenna + RHCP ground station | RHCP to LHCP causes > 20 dB cross-polarisation loss (Chapter 11 §11.8.2) |

> **Key equations — impedance mismatch loss:**
>
> $$\Gamma = \frac{Z_{\text{load}} - Z_{\text{source}}}{Z_{\text{load}} + Z_{\text{source}}}$$
>
> $$\text{Return loss (dB)} = -20 \log_{10} |\Gamma|$$
>
> $$\text{Mismatch loss (dB)} = -10 \log_{10}\!\left(1 - |\Gamma|^2\right)$$
>
> For a 50 Ω source into a 75 Ω load:
> $\Gamma = (75 - 50)/(75 + 50) = 0.2$; return loss $= -20 \log_{10}(0.2) = 14$ dB; mismatch loss $= -10 \log_{10}(1 - 0.04) = 0.18$ dB.
>
> A mismatch loss of this size is absorbed by the line-loss term $L_{TX}$ of the link budget (Chapter 11 §11.2); the return loss matters more, because the reflected power can damage a transmitter's output stage.

A concurrent-design tool with band data on each component will flag a transponder and antenna in different bands as soon as the second one is selected; by hand, the check is one column in the BOM.

### 13.5.2 Electrical interface verification

| Parameter | Typical CubeSat | What to verify |
|-----------|----------------|----------------|
| Bus voltage | 3.3 V, 5 V, or unregulated (6–8.4 V Li-ion) | Component input-voltage range covers the bus voltage |
| Peak current | Per switched-line limit (typically 1–3 A) | Component inrush current does not exceed the limit |
| Data protocol | I²C, SPI, UART, CAN, RS-422 | All devices on the same bus use a compatible protocol (Chapter 8 §8.3.5 worked example) |
| Connector | PC/104, Hirose, Harwin | Physical connector type matches or an adapter is planned |

### 13.5.3 Mechanical interface verification

| Parameter | CDS 3U requirement | Verification |
|-----------|--------------------|----|
| Dimensions | 100.0 ± 0.1 mm × 100.0 ± 0.1 mm × 340.5 ± 0.3 mm | Calliper measurement |
| Rail width | ≥ 8.5 mm (CDS 2.2.5) | Profile gauge |
| Internal stack envelope | No CDS limit applies inside the frame: board outline and stack height must fit the structure vendor's internal envelope (PC/104 boards are about 90 × 96 mm) | 3D model check against the structure ICD |
| CG location | Within ±2 cm (X, Y) and ±7 cm (Z) of the geometric centre (CDS Table 2) | Mass-properties measurement |

---

## 13.6 Returning to UniSat-1: bill of materials and cost

UniSat-1's BOM has only nine line items (eight components plus the harness), which suits a small team with limited procurement experience. The equipment list itself was assembled in Chapter 12 §12.6; here it is restated in BOM form with the procurement fields added.

> **UniSat-1 BOM (Phase B, representative examples; masses from datasheets where a product is named; costs illustrative 2026, CAD):**
>
> | Item ID | Component | Manufacturer | Part number | Qty | Unit mass (g) | Unit cost (kCAD) | TRL | ECCN | Lead (weeks) |
> |---------|-----------|-------------|-------------|-----|---------------|-----------------|-----|------|-----------|
> | STR-001 | 1U CubeSat structure | ISIS | ISIS-1U-STR | 1 | 200 | 6.3 | 9 | EAR99 | 8 |
> | EPS-001 | NanoPower P31u + two 2.6 Ah 18650 cells (2S1P, ≈ 19 Wh) | GomSpace | (from the vendor quotation) | 1 | 196 | 18.9 | 9 | EAR99 | 12 |
> | EPS-SA-001 | Body-mounted GaAs solar cells | AzurSpace | 3G30C | 5 | 10 | 2.4 | 9 | EAR99 | 10 |
> | OBC-001 | Custom flight computer (Cortex-M) | In-house | UNISAT-OBC-01 | 1 | 30 | 4.7 | 5 | EAR99 | — |
> | COM-001 | UHF transceiver | GomSpace | NanoCom AX100 | 1 | 25 | 12.6 | 8 | EAR99 | 12 |
> | COM-ANT-001 | UHF deployable monopole (nitinol) | In-house | UNISAT-ANT-01 | 1 | 20 | 3.2 | 8 | EAR99 | 8 |
> | PL-001 | MEMS magnetometer board | In-house | UNISAT-MAG-01 | 1 | 50 | 7.9 | 4 | EAR99 | — |
> | AOCS-001 | Passive magnetic kit (magnet + rods) | NewSpace | PMAG-1U | 1 | 30 | 1.6 | 9 | EAR99 | 6 |
> | HAR-001 | Internal harness | Custom | — | 1 | 50 | 1.6 | N/A | EAR99 | — |
> | | **TOTALS** | | | | **651 g** | **≈ 69 kCAD** | | | |

**Cost summary (total mission, hardware + services; illustrative 2026, CAD):**

| WBS element | Cost (kCAD) | Notes |
|-------------|------------|-------|
| Hardware (BOM) | 69.4 | All COTS except OBC and payload |
| OBC software | 7.9 | Student labour (costed at stipend rate) |
| Payload calibration | 4.7 | University magnetometer laboratory |
| Integration and test | 12.6 | Assembly + vibration test (university facility) |
| Ground station | 7.9 | SatNOGS (free) + dedicated Yagi antenna purchase |
| Launch (ISS deployment) | 23.7 | 1U ISS deployment fee (illustrative; not a published price) |
| PM/SE/QA | 7.9 | Faculty supervision |
| **TOTAL** | **≈ 134 kCAD** | |

**Comparison with the 3U EO mission:**

| Metric | UniSat-1 (1U) | EOSat-3U |
|--------|--------------|---------------|
| BOM line items | 9 | ~15–20 |
| Hardware cost | ≈ 69 kCAD | ≈ 376 kCAD (Chapter 12 §12.5.2, the bottom-up hardware subtotal of Chapter 16 §16.1.6) |
| Total mission cost | ≈ 134 kCAD | ≈ 889 kCAD bottom-up (≈ 777 kCAD parametric, Chapter 16 §16.1.6) |
| Development time | 6–12 months | 18–24 months |
| Team size | 3–5 people | 8–15 people |

**Export control:** All UniSat-1 components are classified EAR99 (no licence required). There are no ITAR-controlled items because the mission uses no star trackers, no radiation-hardened processors and no propulsion with ITAR-restricted technology. This makes international university collaborations much simpler to run.

**Make/buy/reuse decisions:**

| Component | Decision | Rationale |
|-----------|----------|-----------|
| Structure | Buy (COTS) | ISIS 1U frame is flight-proven, TRL 9, low cost |
| EPS | Buy (COTS) | GomSpace P31u is a de facto standard, TRL 9 |
| OBC | Make (custom) | Minimal board using the university laboratory; lower cost than a COTS OBC for this simple application |
| Comms | Buy (COTS) | GomSpace AX100, TRL 8, well documented |
| Payload | Make (custom) | Novel MEMS sensor — this *is* the technology demonstration |
| Passive AOCS | Buy (COTS) | Standard magnetic-stabilisation kit |

The two "make" items on UniSat-1 are also the two lowest-TRL items (5 and 4), both below the TRL 6 threshold of §13.2.2, so the project has to decide where in the schedule the first end-to-end test of these two boards should go.

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| Make/buy/reuse | Buy COTS first; reuse heritage second; make custom only when necessary |
| NRE | $C_{\text{NRE}} = N_{\text{hours}} r_{\text{hour}} + C_{\text{material}} + C_{\text{facility}} + C_{\text{test}}$; custom NRE is 3–10× the unit cost |
| TRL | Minimum TRL 6 for mission-critical components; TRL 7+ preferred for CubeSats; items below TRL 6 need a development plan and a risk-register entry |
| BOM | Hierarchical list: subsystem → assembly → component → part, with full traceability |
| Export control | Classify every component (EAR99 / ECCN / ITAR); start early — delays the programme |
| RF compatibility | Band, impedance, connector and polarisation must all match across the RF chain |
| Electrical | Bus voltage, data protocol and connector type verified per component |
| Budget tracking | Running totals during selection; stop and resolve if an allocation is exceeded (Chapter 12 §12.5) |

---

## Problems

1. **Make/buy/reuse.** A 3U Earth-observation CubeSat needs a reaction wheel delivering 10 mN m s. Options: a COTS wheel (TRL 9, 13 kCAD, 10 weeks); a wheel flown on a previous mission by the same team that needs a new bearing qualification (TRL 7, 6 kCAD + 60 h delta-qualification, 16 weeks); and an in-house design (TRL 3, 3 kCAD + 600 h NRE, 14 months). At a loaded rate of 158 CAD/h, compute the total cost of each option, apply the decision framework of §13.1.1, and state the decision. Then state the one circumstance in which the in-house option could be the right answer.

2. **TRL and risk.** List the TRL of every item of the UniSat-1 BOM (§13.6), identify the items below the TRL 6 threshold of §13.2.2, and state for each the relevant-environment test that would raise it. Propose a development-test plan that raises each of them by one TRL before CDR, and estimate the calendar time.

3. **BOM roll-up.** Build the level-1 BOM roll-up for the EOSat-3U equipment list of Chapter 12 §12.5.2: group the components by subsystem, total mass, peak power and cost, add harness (6 %) and fasteners (4 %) to the mass, and apply the Phase A margins of Chapter 8 Table 8.4. Compare the resulting MEV with the 6 kg CDS limit and with the 4.84 kg of Chapter 12 §12.5.2, and explain the difference.

4. **Lead time as the critical path.** From the UniSat-1 BOM, identify the longest procurement lead time, then add 8 weeks of incoming inspection and integration and 6 weeks of environmental test. If the launch integration date is 40 weeks away, by which week must every purchase order be placed? Which two items, if late by four weeks, would miss the launch?

5. **Export classification.** Classify each of the following for a Canadian university mission with a Polish partner: (a) a 5-arcsec COTS star tracker made in the USA; (b) a European-built GNSS receiver without COCOM limits removed; (c) a rad-hard LEON3 processor; (d) an open-source AES encryption library; (e) a Canadian-built magnetometer. For each, state the likely regime (ITAR, EAR 9A515, EAR99, or non-US), the licensing action, and the schedule impact.

6. **RF chain check.** A 3U CubeSat selects an S-band transmitter (50 Ω, SMA, 2 W) and, by mistake, a 75 Ω cable assembly. Compute the reflection coefficient, return loss and mismatch loss at the cable input. Then, for the EOSat-3U link budget of Chapter 11 §11.8.1, state how much margin the mismatch costs and whether the error would have been caught by the link budget alone.

7. **Electrical interface.** The chosen OBC provides a single I²C bus at 3.3 V and switched 5 V lines limited to 1.5 A. The candidate star tracker needs 5 V at 2.0 A inrush and talks RS-422. List every incompatibility, propose a fix for each (component change, adapter, or wiring), and identify which fixes add mass to the harness line of the BOM.

8. **Interface audit from the N² matrix.** Using Chapter 8 Table 8.1 and the letter codes of Table 8.2, list every E, D and R interface of the TTC subsystem in the EOSat-3U equipment list of Chapter 12 §12.5.2 and, for each, write the single BOM field (voltage, protocol, connector, band or polarisation) that must agree on both sides.

9. **Cost comparison.** Using the UniSat-1 cost summary of §13.6 and the EOSat-3U hardware cost of Chapter 12 §12.5.2, estimate the EOSat-3U total mission cost by scaling each non-hardware line (software, calibration, integration and test, ground station, launch, management) with a justified factor, and compare the result with the ≈ 889 kCAD quoted. Which non-hardware line is most sensitive to your assumptions?

10. **Design-for-procurement.** A rideshare opportunity moves the EOSat-3U launch forward by six months. Which selections in Chapter 12 §12.5.2 would you change to a shorter-lead or higher-TRL alternative, what performance would you give up, and how would the closure table of Chapter 12 §12.5.3 change?

---

## References

1. NASA, *NASA Systems Engineering Processes and Requirements* (NPR 7123.1D), Appendix E (Technology Readiness Levels), NASA, 2020. [https://nodis3.gsfc.nasa.gov/displayDir.cfm?t=NPR&c=7123&s=1D](https://nodis3.gsfc.nasa.gov/displayDir.cfm?t=NPR&c=7123&s=1D)
2. ECSS, *Space engineering — Technology readiness level (TRL) guidelines* (ECSS-E-HB-11A), ECSS Secretariat, ESA-ESTEC, 2017. [https://ecss.nl/home/ecss-e-hb-11a-technology-readiness-level-trl-guidelines-1-march-2017/](https://ecss.nl/home/ecss-e-hb-11a-technology-readiness-level-trl-guidelines-1-march-2017/)
3. ECSS, *Space product assurance — Quality assurance* (ECSS-Q-ST-20C Rev. 2), ECSS Secretariat, ESA-ESTEC, 2018. [https://ecss.nl/standard/ecss-q-st-20c-rev-2-quality-assurance-1-february-2018/](https://ecss.nl/standard/ecss-q-st-20c-rev-2-quality-assurance-1-february-2018/)
4. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev. 1), ECSS Secretariat, ESA-ESTEC, 2009. [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
5. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §6.8. [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
6. US Department of State, Directorate of Defense Trade Controls, *International Traffic in Arms Regulations* (22 CFR Parts 120–130). [https://www.pmddtc.state.gov/](https://www.pmddtc.state.gov/)
7. US Department of Commerce, Bureau of Industry and Security, *Export Administration Regulations* (15 CFR Parts 730–774). [https://www.bis.gov/](https://www.bis.gov/)
8. Public Services and Procurement Canada, *Controlled Goods Program* (web page), accessed November 2026. [https://www.tpsgc-pwgsc.gc.ca/pmc-cgp/index-eng.html](https://www.tpsgc-pwgsc.gc.ca/pmc-cgp/index-eng.html)
9. Cal Poly, *CubeSat Design Specification (1U–12U)* (CDS Rev. 14.1), The CubeSat Program, California Polytechnic State University, 2022. [https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf](https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf)
10. Wertz, J. R., Everett, D. F. & Puschell, J. J. (eds.), *Space Mission Engineering: The New SMAD* (SMAD4), Microcosm Press, 2011, Ch. 11 (Cost estimating) and Ch. 14 (Overview of spacecraft design). Further reading. [https://search.worldcat.org/oclc/747731146](https://search.worldcat.org/oclc/747731146)
11. Klesh, A. T., Baker, J. & Krajewski, J., "MarCO: Flight Review and Lessons Learned" (SSC19-III-04), 33rd Annual AIAA/USU Conference on Small Satellites, Utah State University, 2019. [https://digitalcommons.usu.edu/smallsat/2019/all2019/276/](https://digitalcommons.usu.edu/smallsat/2019/all2019/276/)
12. Weiss, W. W. et al., "BRITE-Constellation: Nanosatellites for Precision Photometry of Bright Stars", *Publications of the Astronomical Society of the Pacific* 126, 573, 2014. [https://ui.adsabs.harvard.edu/abs/2014PASP..126..573W](https://ui.adsabs.harvard.edu/abs/2014PASP..126..573W)
13. NASA Jet Propulsion Laboratory, *InSight launch press kit — Mars Cube One (MarCO)*, NASA JPL, 2018. [https://www.jpl.nasa.gov/news/press_kits/insight/launch/appendix/mars-cube-one](https://www.jpl.nasa.gov/news/press_kits/insight/launch/appendix/mars-cube-one)
