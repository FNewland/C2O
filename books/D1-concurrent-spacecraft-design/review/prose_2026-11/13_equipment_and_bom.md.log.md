# Prose rewrite log: 13_equipment_and_bom.md (P1c, 2026-11-29)

Changes in document order. BEFORE is the original English; AFTER is the rewritten English. Each entry gives the whole sentence(s) affected; list items and short lines are given whole. Section labels of the form "A > B" give the H2 and H3 headings.

### Learning objectives
- BEFORE: Vendor products named in this chapter are representative examples, not endorsements; prices are illustrative (2026) and given in Canadian dollars (CAD; kCAD = thousand CAD), converted from euro estimates at the Bank of Canada 2025 annual average of 1.5782 CAD/EUR and rounded.
- AFTER: Vendor products named in this chapter are representative examples, and naming one does not endorse it; prices are illustrative (2026) and given in Canadian dollars (CAD; kCAD = thousand CAD), converted from euro estimates at the Bank of Canada 2025 annual average of 1.5782 CAD/EUR and rounded.

### 13.2 Technology readiness level (TRL) assessment
- BEFORE: The gap between TRL 6 and TRL 7 — from a relevant environment on the ground to the operational environment in space — is the one that costs the most to cross.
- AFTER: The gap between TRL 6 and TRL 7 (from a relevant environment on the ground to the operational environment in space) is the one that costs the most to cross.

### 13.2 Technology readiness level (TRL) assessment > 13.2.2 TRL and risk relationship
- BEFORE: TRL is a maturity scale, not a probability: it says where the evidence for a component was produced, not how likely the component is to fail.
- AFTER: TRL is a maturity scale: it says where the evidence for a component was produced, and it does not give the probability that the component will fail.

### 13.2 Technology readiness level (TRL) assessment > 13.2.3 Real mission example: MarCO (Mars Cube One)
- BEFORE: - Iris X-band/UHF radio (JPL; new — the first deep-space CubeSat radio)
- AFTER: - Iris X-band/UHF radio (JPL; new, the first deep-space CubeSat radio)

### 13.2 Technology readiness level (TRL) assessment > 13.2.3 Real mission example: MarCO (Mars Cube One)
- BEFORE: *Lesson: if you must fly a low-TRL component, expect it to dominate your schedule and risk register, and buy mature equipment everywhere else.*
- AFTER: If you must fly a low-TRL component, expect it to dominate your schedule and risk register, and buy mature equipment everywhere else.

### 13.3 Bill of materials (BOM) construction
- BEFORE: It is the bridge between design and procurement.
- AFTER: Procurement works from it, and it is where the design passes to purchasing.

### 13.3 Bill of materials (BOM) construction > 13.3.2 BOM fields
- BEFORE: In a concurrent-design tool the BOM is generated automatically from the equipment selections — each selected component becomes a BOM entry with its quantity, and the export carries both the parametric estimate and the actual COTS data side by side for comparison.
- AFTER: In a concurrent-design tool the BOM is generated automatically from the equipment selections: each selected component becomes a BOM entry with its quantity, and the export carries both the parametric estimate and the actual COTS data side by side for comparison.

### 13.3 Bill of materials (BOM) construction > 13.3.4 Worked example — 6U CubeSat BOM summary
- BEFORE: The 78 % mass margin is typical of an early 6U design with a 3U-class payload: the form factor was chosen for volume and power, not mass. The two margins that matter are power (30 % with every load at peak simultaneously, which the mode table of Chapter 18 will show never happens) and cost (31 %, before the margins of Chapter 16 are applied).
- AFTER: The 78 % mass margin is typical of an early 6U design with a 3U-class payload, where the form factor was chosen for its volume and power and mass is far from the limit. The margins to watch are power (30 % with every load at peak simultaneously, which the mode table of Chapter 18 will show never happens) and cost (31 %, before the margins of Chapter 16 are applied).

### 13.4 Export control and procurement > 13.4.4 Procurement workflow
- BEFORE: **Requirements** — derive the component specification.
- AFTER: **Requirements**: derive the component specification.

### 13.4 Export control and procurement > 13.4.4 Procurement workflow
- BEFORE: **Market survey** — identify candidate COTS products.
- AFTER: **Market survey**: identify candidate COTS products.

### 13.4 Export control and procurement > 13.4.4 Procurement workflow
- BEFORE: **Export classification** — request the ECCN from the vendor.
- AFTER: **Export classification**: request the ECCN from the vendor.

### 13.4 Export control and procurement > 13.4.4 Procurement workflow
- BEFORE: **Trade study** — score and rank candidates.
- AFTER: **Trade study**: score and rank candidates.

### 13.4 Export control and procurement > 13.4.4 Procurement workflow
- BEFORE: **Request for quote** — obtain pricing and lead times.
- AFTER: **Request for quote**: obtain pricing and lead times.

### 13.4 Export control and procurement > 13.4.4 Procurement workflow
- BEFORE: **Purchase order** — commit to procurement.
- AFTER: **Purchase order**: commit to procurement.

### 13.4 Export control and procurement > 13.4.4 Procurement workflow
- BEFORE: **Incoming inspection** — verify against the purchase order and datasheet.
- AFTER: **Incoming inspection**: verify against the purchase order and datasheet.

### 13.4 Export control and procurement > 13.4.4 Procurement workflow
- BEFORE: **Integration** — install and functionally test.
- AFTER: **Integration**: install and functionally test.

### 13.4 Export control and procurement > 13.4.5 Illustrative example: export-control impact
- BEFORE: *Lesson: start export classification immediately when components are identified. A single ITAR component can add 6–12 months to the schedule.*
- AFTER: Start export classification as soon as components are identified, because a single ITAR component can add 6–12 months to the schedule.

### 13.6 Returning to UniSat-1: bill of materials and cost
- BEFORE: UniSat-1's BOM is remarkably short — only nine line items (eight components plus the harness). This simplicity is a major advantage for small teams with limited procurement experience.
- AFTER: UniSat-1's BOM has only nine line items (eight components plus the harness), which suits a small team with limited procurement experience.

### 13.6 Returning to UniSat-1: bill of materials and cost
- BEFORE: > **UniSat-1 BOM (Phase B — representative examples; masses from datasheets where a product is named; costs illustrative 2026, CAD):**
- AFTER: > **UniSat-1 BOM (Phase B, representative examples; masses from datasheets where a product is named; costs illustrative 2026, CAD):**

### 13.6 Returning to UniSat-1: bill of materials and cost
- BEFORE: This is a significant advantage for international university collaborations.
- AFTER: This makes international university collaborations much simpler to run.

### 13.6 Returning to UniSat-1: bill of materials and cost
- BEFORE: > **Think about it.** The two "make" items on UniSat-1 are also the two lowest-TRL items (5 and 4), both below the TRL 6 threshold of §13.2.2. Where in the schedule should the project place the first end-to-end test of these two boards?
- AFTER: The two "make" items on UniSat-1 are also the two lowest-TRL items (5 and 4), both below the TRL 6 threshold of §13.2.2, so the project has to decide where in the schedule the first end-to-end test of these two boards should go.
