# Chapter 3 — International Standards for Space Systems

> **Recommended background.** ECSS-S-ST-00C (the ECSS system description); NASA Systems Engineering Handbook §6.5; the CubeSat Design Specification Rev 14; IADC Space Debris Mitigation Guidelines. This chapter builds on the SE framework of Chapter 1 and the Canadian regulatory context of Chapter 2.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the ECSS standard framework and its hierarchical structure (Management, Engineering, Product Assurance, Sustainability)
2. Compare ECSS and NASA standards and identify equivalences
3. Explain the CDS Rev 14 interface standard and its role in launch vehicle integration
4. Apply space debris mitigation guidelines (IADC, ISO 24113, FCC 5-year rule) to mission design
5. Describe the role of COPUOS and the Outer Space Treaty framework
6. Set up compliance tracking for a small spacecraft mission and identify which checks can be automated

---

## 3.1 Why standards matter in space engineering

### 3.1.1 The cost of non-compliance

Space missions operate in an environment where failures are catastrophic, repair is impossible, and the consequences of interference or debris affect all space users. Standards exist to:

1. **Ensure mission safety and reliability**, by codifying lessons learned from decades of space operations
2. **Enable interoperability**, by defining common interfaces, data formats, and protocols
3. **Reduce cost**, by providing proven design approaches rather than re-inventing solutions
4. **Satisfy regulatory requirements**, by demonstrating compliance with national and international obligations
5. **Facilitate technology transfer**, by establishing a common engineering language

> **Industry practice.** The loss of the Mars Climate Orbiter (1999) is the canonical example of an interface-control failure. A ground software file supplied by the spacecraft contractor reported thruster impulse in pound-force seconds, whereas the interface specification and the navigation software required newton-seconds [16]. The accumulated trajectory error brought the spacecraft to an estimated 57 km periapsis instead of the planned 226 km, and it was lost at Mars orbit insertion [16]. The orbiter and its sister Mars Polar Lander had cost $235.9M to develop and operate, excluding launch [17]. Interface control of exactly this kind is now Process 12 (Interface Management) of NPR 7123.1D. Standards and interface control can look like bureaucratic overhead, but on Mars Climate Orbiter one unchecked unit cost the whole mission.

### 3.1.2 The major standard frameworks

Three major standard frameworks govern space activities globally:

| Framework | Scope | Typical adopter | Document count |
|-----------|-------|----------------|---------------|
| **ECSS** (European Cooperation for Space Standardization) | Full lifecycle, all disciplines | ESA, European industry; the CSA is an ECSS associated member [25] | About 140 active standards, plus handbooks and technical memoranda (ecss.nl, 2026) |
| **NASA Technical Standards** | NASA programmes and projects | NASA centres, US contractors | NPR/NPD/NASA-STD series |
| **ISO TC 20/SC 14** | Space systems and operations | International (reference standard) | Large catalogue (debris, environment, interfaces, operations) |

These frameworks are not mutually exclusive. Many missions (including Canadian ones) adopt a tailored combination: ECSS for systems engineering and product assurance, NASA standards for specific technical domains, and ISO for debris mitigation.

---

## 3.2 ECSS standard hierarchy

### 3.2.1 Structure

The ECSS system organises standards into four branches, each with three levels. Figure 3.1 shows the hierarchy and the principal standards in each branch.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 578 572" style="max-width:578px; font-family: Montserrat, sans-serif;">
  <!-- System level and the four branches -->
  <rect x="171" y="6" width="236" height="34" rx="6" fill="#37474f"/>
  <text x="289" y="28" text-anchor="middle" font-size="13" fill="white" font-weight="bold">ECSS-S · system level</text>
  <line x1="289" y1="40" x2="289" y2="54" stroke="#555" stroke-width="1.5"/>
  <line x1="73.0" y1="54" x2="505.0" y2="54" stroke="#555" stroke-width="1.5"/>
  <line x1="73.0" y1="54" x2="73.0" y2="64" stroke="#555" stroke-width="1.5"/>
  <rect x="4" y="64" width="138" height="46" rx="6" fill="#1565c0"/>
  <text x="73.0" y="83" text-anchor="middle" font-size="14" fill="white" font-weight="bold">M</text>
  <text x="73.0" y="101" text-anchor="middle" font-size="12" fill="white">Management</text>
  <text x="8" y="132" font-size="12" font-weight="bold" fill="#1565c0">ECSS-M-ST-10C</text>
  <text x="8" y="147" font-size="12" fill="#444">Project planning and</text>
  <text x="8" y="162" font-size="12" fill="#444">implementation</text>
  <text x="8" y="186" font-size="12" font-weight="bold" fill="#1565c0">ECSS-M-ST-40C</text>
  <text x="8" y="201" font-size="12" fill="#444">Configuration and</text>
  <text x="8" y="216" font-size="12" fill="#444">information mgmt</text>
  <text x="8" y="240" font-size="12" font-weight="bold" fill="#1565c0">ECSS-M-ST-80C</text>
  <text x="8" y="255" font-size="12" fill="#444">Risk management</text>
  <line x1="217.0" y1="54" x2="217.0" y2="64" stroke="#555" stroke-width="1.5"/>
  <rect x="148" y="64" width="138" height="46" rx="6" fill="#2e7d32"/>
  <text x="217.0" y="83" text-anchor="middle" font-size="14" fill="white" font-weight="bold">E</text>
  <text x="217.0" y="101" text-anchor="middle" font-size="12" fill="white">Engineering</text>
  <text x="152" y="132" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-10C</text>
  <text x="152" y="147" font-size="12" fill="#444">System engineering</text>
  <text x="152" y="171" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-20C</text>
  <text x="152" y="186" font-size="12" fill="#444">Electrical, electronic</text>
  <text x="152" y="210" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-31C</text>
  <text x="152" y="225" font-size="12" fill="#444">Thermal control</text>
  <text x="152" y="249" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-32C</text>
  <text x="152" y="264" font-size="12" fill="#444">Structures</text>
  <text x="152" y="288" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-33-01C</text>
  <text x="152" y="303" font-size="12" fill="#444">Mechanisms</text>
  <text x="152" y="327" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-35C</text>
  <text x="152" y="342" font-size="12" fill="#444">Propulsion</text>
  <text x="152" y="366" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-40C</text>
  <text x="152" y="381" font-size="12" fill="#444">Software</text>
  <text x="152" y="405" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-50C</text>
  <text x="152" y="420" font-size="12" fill="#444">Communications</text>
  <text x="152" y="444" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-60C</text>
  <text x="152" y="459" font-size="12" fill="#444">Control engineering</text>
  <text x="152" y="483" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-70C</text>
  <text x="152" y="498" font-size="12" fill="#444">Ground systems, ops</text>
  <line x1="361.0" y1="54" x2="361.0" y2="64" stroke="#555" stroke-width="1.5"/>
  <rect x="292" y="64" width="138" height="46" rx="6" fill="#d84315"/>
  <text x="361.0" y="83" text-anchor="middle" font-size="14" fill="white" font-weight="bold">Q</text>
  <text x="361.0" y="101" text-anchor="middle" font-size="12" fill="white">Product assurance</text>
  <text x="296" y="132" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-10C</text>
  <text x="296" y="147" font-size="12" fill="#444">PA management</text>
  <text x="296" y="171" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-20C</text>
  <text x="296" y="186" font-size="12" fill="#444">Quality assurance</text>
  <text x="296" y="210" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-30C</text>
  <text x="296" y="225" font-size="12" fill="#444">Dependability</text>
  <text x="296" y="249" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-40C</text>
  <text x="296" y="264" font-size="12" fill="#444">Safety</text>
  <text x="296" y="288" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-60C</text>
  <text x="296" y="303" font-size="12" fill="#444">EEE components</text>
  <text x="296" y="327" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-70C</text>
  <text x="296" y="342" font-size="12" fill="#444">Materials, parts,</text>
  <text x="296" y="357" font-size="12" fill="#444">processes</text>
  <line x1="505.0" y1="54" x2="505.0" y2="64" stroke="#555" stroke-width="1.5"/>
  <rect x="436" y="64" width="138" height="46" rx="6" fill="#6a1b9a"/>
  <text x="505.0" y="83" text-anchor="middle" font-size="14" fill="white" font-weight="bold">U</text>
  <text x="505.0" y="101" text-anchor="middle" font-size="12" fill="white">Sustainability</text>
  <text x="440" y="132" font-size="12" font-weight="bold" fill="#6a1b9a">ECSS-U-AS-10C</text>
  <text x="440" y="147" font-size="12" fill="#444">Adoption of</text>
  <text x="440" y="162" font-size="12" fill="#444">ISO 24113 (space</text>
  <text x="440" y="177" font-size="12" fill="#444">debris mitigation;</text>
  <text x="440" y="192" font-size="12" fill="#444">Rev. 2)</text>
  <rect x="292" y="444" width="282" height="122" rx="5" fill="#fff9c4" stroke="#f9a825" stroke-width="1"/>
  <text x="300" y="463" font-size="12" fill="#333" font-weight="bold">Document types</text>
  <text x="300" y="480" font-size="12" fill="#333" font-weight="bold">ST</text>
  <text x="328" y="480" font-size="12" fill="#333">standard (requirements, &#8220;shall&#8221;)</text>
  <text x="300" y="497" font-size="12" fill="#333" font-weight="bold">HB</text>
  <text x="328" y="497" font-size="12" fill="#333">handbook (guidance)</text>
  <text x="300" y="514" font-size="12" fill="#333" font-weight="bold">TM</text>
  <text x="328" y="514" font-size="12" fill="#333">technical memorandum</text>
  <text x="300" y="531" font-size="12" fill="#333" font-weight="bold">AS</text>
  <text x="328" y="531" font-size="12" fill="#333">adoption notice (e.g. of an ISO)</text>
  <text x="300" y="548" font-size="12" fill="#333">Final letter = issue: E-ST-10C is issue C</text>
</svg>

**Figure 3.1** — The ECSS standard hierarchy: the system-level ECSS-S documents, the four branches (M, E, Q, U), the document types (ST, HB, TM and the AS adoption notices), the principal standards in each branch and the meaning of the final letter (the issue).

### 3.2.2 The four branches

| Branch | Code | Scope | Example standard |
|--------|------|-------|-----------------|
| **Management** | M | Project management, planning, reviews, configuration management, risk management | ECSS-M-ST-10C Rev.1 (Space Project Management) |
| **Engineering** | E | Technical disciplines: systems, structures, thermal, EPS, comms, AOCS, software, ground | ECSS-E-ST-10C (Systems Engineering General Requirements) |
| **Product Assurance** | Q | Quality, reliability, safety, EEE components, materials, contamination | ECSS-Q-ST-10C (Product Assurance Management) |
| **Sustainability** | U | Space debris mitigation, end-of-life disposal, space environment protection | ECSS-U-AS-10C Rev.2 (adoption of ISO 24113) |

### 3.2.3 Document types

| Type | Code | Meaning | Obligation |
|------|------|---------|-----------|
| **Standard** | ST | Contains "shall" requirements — mandatory when invoked | Must comply or formally request a waiver |
| **Handbook** | HB | Contains guidance, best practices, worked examples | Advisory — not mandatory but strongly recommended |
| **Technical Memorandum** | TM | Contains background information, state of the art | Informative only |

### 3.2.4 Tailoring

**Tailoring**, the process of selecting which standards and which requirements within those standards apply to a given project, is a central concept in ECSS and in every other standard framework.

ECSS-S-ST-00C Rev.2 describes tailoring as a seven-step process that runs from identifying the project's characteristics and risks to selecting the applicable standards and requirements; its result is recorded in an ECSS applicable requirements matrix (EARM) [1]. For each partially applicable standard, the EARM gives the status of every requirement (applicable without modification, applicable with modification, or not applicable) and lists any additional requirements in full (ECSS-S-ST-00C Rev.2 §9.2) [1]. The detailed method belongs to the tailoring standard ECSS-S-ST-00-02, which is still available only as Draft 1 (2020) pending a pilot case (see also [24], draft). At the level of a whole standard, the outcome can be summarised in three broad levels:

| Tailoring level | Description | Typical application |
|----------------|-------------|-------------------|
| **Full application** | All requirements of the invoked standard apply | Large ESA missions (Sentinel, JUICE) |
| **Partial application** | Selected clauses apply; others are waived with rationale | Medium missions; projects that invoke ECSS selectively |
| **Not applicable** | Standard is not invoked for this project | CubeSat missions, technology demonstrators |

The EARM becomes part of the project requirements documents; the supplier's response, and the rationale for any tailoring it proposes, is then carried in the project plans, such as the **Product Assurance and Safety Plan (PASP)** and the **Systems Engineering Management Plan (SEMP)**.

> **Key equation.** The cost of standards compliance scales non-linearly with mission class. An illustrative scaling relationship (an author's heuristic for discussion, not a published ESA result) is:
>
> $$C_{\text{compliance}} \approx k \cdot M_{SC}^{0.7} \cdot N_{\text{standards}}^{0.3}$$
>
> where $M_{SC}$ is the spacecraft dry mass (kg), $N_{\text{standards}}$ is the number of invoked standards, and $k$ is a constant dependent on the organisation's maturity. For a 10 kg CubeSat invoking 5 standards, compliance costs are roughly 5–10 % of mission cost. For a 1000 kg satellite invoking 40 standards, compliance costs can reach 15–20 %.

---

## 3.3 Key ECSS engineering standards

### 3.3.1 Systems engineering (ECSS-E-ST-10C)

This is the master engineering standard, equivalent to NASA's NPR 7123.1D. It defines:

- System engineering processes and activities
- Requirements engineering (writing, verification, traceability)
- Functional analysis and decomposition
- Interface management
- Configuration management (technical aspects)

| ECSS-E-ST-10C concept | NASA equivalent | Key difference |
|----------------------|----------------|----------------|
| System requirements specification | Technical requirements baseline | ECSS specifies the form and content of a technical requirements specification (TS) in ECSS-E-ST-10-06C |
| Functional analysis | Logical decomposition (Process 3) | Similar scope |
| Verification matrix | Requirements verification matrix | ECSS uses a formal DRD (Document Requirements Definition) |
| Design justification file | Design solution baseline | ECSS requires a DJF that traces every design decision |

### 3.3.2 Key subsystem standards

| Standard | Discipline | Key requirements | NASA equivalent |
|----------|-----------|-----------------|----------------|
| ECSS-E-ST-20C | Electrical and Electronic | EPS design, grounding, EMC, harness | NASA-STD-4003A (electrical bonding), NASA-HDBK-4001 (grounding) |
| ECSS-E-ST-31C | Thermal Control | Thermal design, analysis, testing | — (thermal testing per GEVS, GSFC-STD-7000) |
| ECSS-E-ST-32C | Structures | Structural design, factors of safety, testing | NASA-STD-5001B, GEVS (GSFC-STD-7000A) |
| ECSS-E-ST-33-01C | Mechanisms | Mechanism design, testing, lubrication | NASA-STD-5017 |
| ECSS-E-ST-35C | Propulsion | Propulsion system design, testing | — |
| ECSS-E-ST-40C | Software | SW development, verification, FDIR | NPR 7150.2 (software engineering); NASA-STD-8739.8 (software assurance) |
| ECSS-E-ST-50C | Communications | Comms system design, link budget, protocols | CCSDS standards |
| ECSS-E-ST-60C | Control | AOCS design, pointing, navigation | — |
| ECSS-E-ST-70C | Ground Systems | Ground segment design, operations | CCSDS standards |

### 3.3.3 Structural design requirements (example)

To illustrate the depth of ECSS standards, consider the structural factors of safety of ECSS-E-ST-32-10C, the companion to ECSS-E-ST-32C [3, 15]:

| Requirement | Value | Rationale |
|-------------|-------|-----------|
| Yield factor of safety (FOSY), satellite metallic parts | 1.1 if verified by test; 1.25 if verified by analysis only | Prevent permanent deformation under design limit loads |
| Ultimate factor of safety (FOSU), satellite metallic parts | 1.25 if verified by test; 2.0 if verified by analysis only | Prevent structural failure |
| Qualification test factor $K_Q$ (satellite, system level) | $1.25 \times$ limit loads | Demonstrate margin beyond expected environment |
| First natural frequency (axial) | $> 25$ Hz typical (set by the launcher user's manual, not by ECSS) | Avoid coupling with launcher modes |
| First natural frequency (lateral) | $> 10$ Hz typical (set by the launcher user's manual, not by ECSS) | Avoid coupling with launcher modes |

The worked examples in this book use the more conservative design factors of 1.25 (yield) and 1.5 (ultimate) (Chapter 12 §12.1.6); in practice, use the factors that your customer and launch provider actually impose.

> **Key equation.** The margin of safety (MoS) is defined as
>
> $$MoS = \frac{\sigma_{\text{allowable}}}{FoS \times \sigma_{\text{applied}}} - 1$$
>
> A positive MoS ($MoS > 0$) indicates the structure meets the requirement. A MoS of 0.0 means the structure exactly meets the requirement with no margin to spare.
>
> Example: If the allowable stress is 280 MPa, the applied stress is 150 MPa, and the FoS is 1.5:
>
> $$MoS = \frac{280}{1.5 \times 150} - 1 = \frac{280}{225} - 1 = 0.244$$
>
> The structural use of this margin, and its derivation, are developed in Chapter 12 §12.1.6 and Part V §V.13.

---

## 3.4 NASA standards comparison

### 3.4.1 NASA technical standards architecture

NASA's standards are organised differently from ECSS. Key document types:

| Type | Code | Example | Obligation |
|------|------|---------|-----------|
| **NASA Policy Directive** | NPD | NPD 8700.1 (Safety and Mission Assurance) | Mandatory for all NASA programmes |
| **NASA Procedural Requirement** | NPR | NPR 7123.1D (SE Processes) | Mandatory; defines processes and requirements |
| **NASA Technical Standard** | NASA-STD | NASA-STD-5001B (Structural Design) | Mandatory when invoked |
| **NASA Handbook** | NASA-HDBK | NASA-HDBK-4001 (Electrical Grounding Architecture for Unmanned Spacecraft) | Advisory guidance |
| **Special Publication** | SP | SP-2016-6105 (SEH) | Reference text |

### 3.4.2 Cross-reference table

| Domain | ECSS standard | NASA standard | ISO standard |
|--------|--------------|--------------|-------------|
| Systems Engineering | ECSS-E-ST-10C | NPR 7123.1D, SP-2016-6105 | ISO 15288 |
| Project Management | ECSS-M-ST-10C | NPR 7120.5F | ISO 21500 |
| Configuration Management | ECSS-M-ST-40C | NPR 7123.1D §3.2.15 | ISO 10007 |
| Risk Management | ECSS-M-ST-80C | NPR 8000.4C | ISO 31000 |
| Structural Design | ECSS-E-ST-32C | NASA-STD-5001B | — |
| Debris Mitigation | ECSS-U-AS-10C | NASA-STD-8719.14C | ISO 24113 |
| Cleanliness | ECSS-Q-ST-70-01C | NASA-SN-C-0005 | ISO 14644 |
| Software | ECSS-E-ST-40C | NPR 7150.2; NASA-STD-8739.8 | ISO 12207 |

---

## 3.5 CDS Rev 14 — launch vehicle interface standard

### 3.5.1 What is the CDS?

The **CubeSat Design Specification (CDS)**, maintained by the California Polytechnic State University (Cal Poly) and updated by the CubeSat community, defines the mechanical, electrical, and operational interfaces between CubeSats and their deployment systems (P-PODs, ISIPOD, etc.).

[Source: CDS Rev 14 (2020); current issue Rev 14.1 (2022), which Cal Poly classifies as public domain [7]]

### 3.5.2 Key CDS requirements

| Parameter | CDS Rev 14 requirement | Rationale |
|-----------|----------------------|-----------|
| **Unit dimensions** | $100 \times 100 \times 113.5$ mm per U | Standard deployer rail spacing |
| **Mass per U** | Typical maximum 2.00 kg per U (Table 1); larger masses evaluated mission by mission with the dispenser provider | Deployer spring mechanism limits |
| **Rail material** | Aluminium alloy recommended (typically 7075, 6061, 6082, 5005 or 5052); surfaces in contact with the dispenser rails hard-anodised | Prevent cold welding in the dispenser |
| **Centre of gravity** | Within ±2 cm of the geometric centre in X and Y; in Z within ±2 cm (1U) to ±7 cm (3U) | Deployment dynamics, tumble rate control |
| **Deployables** | Constrained during launch; no component more than 6.5 mm proud of the rail plane; deployment no earlier than 30 minutes after ejection | Protect adjacent payloads in the dispenser |
| **Separation mechanism** | Required when the CubeSat shares a dispenser with others (e.g. separation springs on the –Z standoffs) | Ensure clean separation from neighbouring CubeSats |
| **RF silence** | No RF signal generated or transmitted earlier than 45 minutes after on-orbit deployment; at least three independent RF inhibits | Avoid interference with the launch vehicle and other payloads |
| **Deployment switches** | At least one deployment switch that disconnects power while integrated; at least three independent inhibits on deployables | Prevent premature activation and deployment |
| **Battery protection** | Battery charge/discharge protection circuitry; remove-before-flight pin that cuts all power | Safety during integration and launch |
| **Propulsion** | If present: at least 3 inhibits to activation; designed, integrated and tested to AFSPCMAN 91-710 Vol. 3 | Safety of primary payload and deployer |

### 3.5.3 Form factors

| Form factor | Dimensions (mm) | Mass limit | Typical applications |
|------------|-----------------|------------|---------------------|
| 1U | 100 × 100 × 113.5 | 2.0 kg | Technology demonstrators, IoT nodes |
| 1.5U | 100 × 100 × 170.2 | 3.0 kg | Enhanced technology demonstrators |
| 2U | 100 × 100 × 227.0 | 4.0 kg | Simple instruments, store-and-forward |
| 3U | 100 × 100 × 340.5 | 6.0 kg | Standard EO/science missions |
| 6U | 100 × 226.3 × 366.0 | 12.0 kg | Advanced EO, communications |
| 12U | 226.3 × 226.3 × 366.0 | 24.0 kg | High-performance missions |
| 16U | 226.3 × 226.3 × 454.0 | 32.0 kg | Near-microsatellite capability (not in CDS Rev 14; dispenser-specific) |

### 3.5.4 Rideshare launch interfaces

For non-CubeSat smallsats (microsatellites 10–200 kg), the interface standard depends on the launch provider (the providers listed are representative examples and are not endorsed):

| Launch provider | Interface standard | Adapter type | Key document |
|----------------|-------------------|-------------|-------------|
| SpaceX (Rideshare) | ESPA-class | 15" or 24" ESPA port | SpaceX Rideshare User's Guide |
| Rocket Lab (Electron) | Custom separation system | Rocket Lab-provided | Electron Payload User's Guide |
| Arianespace (Vega-C) | SSMS (Small Spacecraft Mission Service) dispenser | Multi-payload dispenser | Vega-C User's Manual |
| ISRO (PSLV) | Custom adapter | ISRO-provided | PSLV User Manual |

> **Industry practice.** Planet has launched more than 360 Dove 3U CubeSats, each of about 5.8 kg, imaging at a ground sample distance of about 3 m from sun-synchronous orbits between 474 and 524 km; the SuperDove generation carries an eight-band imager [22]. Building and launching satellites in such numbers is practical partly because the CDS gives every satellite the same stable mechanical interface with its dispenser.

---

## 3.6 Space debris mitigation

### 3.6.1 The debris problem

As of November 2026, ESA estimates [18]:

- about **47,000** objects regularly tracked and catalogued by space surveillance networks
- about **68,000** objects larger than 10 cm (statistical model)
- about **1,500,000** objects of 1–10 cm (mostly untracked, lethal to spacecraft)
- about **230,000,000** objects of 1 mm–1 cm (can damage components)

The debris population is growing due to collisions (the Kessler Syndrome), anti-satellite tests (e.g., the 2007 Chinese ASAT test, which produced thousands of catalogued fragments), and the rapid growth of mega-constellations.

[Source: ESA Space Debris Office, "Space debris by the numbers" [18]; NASA ODPO Orbital Debris Quarterly News]

### 3.6.2 Debris mitigation guidelines hierarchy

| Level | Document | Scope | Status |
|-------|----------|-------|--------|
| **International voluntary** | IADC Space Debris Mitigation Guidelines (IADC-02-01 Rev. 4, 2025) | Global best practice | Advisory; basis of the COPUOS guidelines |
| **International standard** | ISO 24113:2023 | Requirements for debris mitigation | Standard; invoked by many agencies |
| **European standard** | ECSS-U-AS-10C Rev.2 | ECSS adoption notice for ISO 24113 | Mandatory for ESA missions |
| **US regulation** | FCC 47 CFR Part 25 (five-year rule, FCC 22-74) | Post-mission disposal for US-licensed or US-market satellites | Legally binding for FCC licensees and grantees |
| **NASA standard** | NASA-STD-8719.14C | NASA process for limiting orbital debris | Mandatory for NASA missions |
| **ESA requirement** | ESA/ADMIN/IPOL(2023)1 and ESSB-ST-U-007 | ESA Space Debris Mitigation Policy and Requirements | Mandatory for ESA missions (2023+) |

### 3.6.3 Key debris mitigation requirements

| Requirement | Source | Value | Notes |
|-------------|--------|-------|-------|
| **Post-mission disposal** | IADC, ISO 24113 | $\leq 25$ years | Voluntary guideline; being tightened |
| **Post-mission disposal** | FCC (2024+) | $\leq 5$ years | Legally binding for FCC-licensed satellites |
| **Probability of successful disposal** | ISO 24113, IADC | $\geq 0.9$ | Must demonstrate reliability of deorbit mechanism |
| **Casualty risk on re-entry** | NASA-STD-8719.14C, IADC | $\leq 1:10{,}000$ per event | Drives material selection and design-for-demise |
| **Collision probability** | IADC | Estimate and limit (no numerical value set by IADC; agencies set their own thresholds) | Drives orbit selection and manoeuvre capability |
| **Passivation** | ISO 24113, ECSS-U-AS-10C | All stored energy sources depleted at EOL | Batteries, pressure vessels, wheels, RF |

### 3.6.4 Post-mission disposal options

| Method | Applicable orbit | Mechanism | Time to re-entry |
|--------|-----------------|-----------|------------------|
| **Atmospheric drag (natural)** | LEO < 600 km | Natural orbital decay | Months to years |
| **Atmospheric drag (augmented)** | LEO < 700 km | Drag sail, drag tether | Weeks to years |
| **Propulsive deorbit** | LEO | Thrusters lower perigee to ~200 km | Days |
| **Graveyard orbit** | GEO | Raise orbit ~300 km above GEO | Indefinite (not re-entry) |
| **Heliocentric disposal** | Beyond GEO | Escape Earth orbit | N/A |

[Source: IADC-02-01 Rev. 4 [6] (disposal options for LEO and GEO); NASA, *State-of-the-Art of Small Spacecraft Technology*, Deorbit Systems, §13.1–§13.3 [27] (natural decay, drag devices and propulsive deorbit for small spacecraft)]

The decisive parameter is orbital lifetime. Figure 3.2 shows how lifetime varies with altitude for representative ballistic coefficients, together with the IADC 25-year and FCC 5-year limits; the equations below give a first estimate, and Chapter 7 treats the atmospheric-drag environment in detail.

![Orbital lifetime versus altitude for representative ballistic coefficients, with the FCC 5-year and IADC 25-year limits.](../assets/figures/fig_orbital_lifetime.png)

**Figure 3.2** — Orbital lifetime versus initial circular altitude for representative ballistic coefficients $B = m/(C_D A)$ at mean solar activity, computed with the drag-decay method of Chapter 7 §7.3.3 (at solar maximum these lifetimes are several times shorter, at solar minimum several times longer). The horizontal lines mark the FCC 5-year and IADC 25-year post-mission disposal limits; the altitude at which a given spacecraft's curve crosses each line is the highest orbit it may occupy without active deorbit capability.

> **Key equation.** The orbital lifetime of a satellite in LEO due to atmospheric drag is approximately
>
> $$\tau \approx \frac{C_D \cdot A \cdot \rho \cdot a^2}{2m} \cdot \text{(complex integral)}$$
>
> A simpler rule of thumb for circular orbits:
>
> $$\tau_{\text{years}} \approx \frac{h - 200}{30} \cdot \frac{m / A}{50}$$
>
> where $h$ is altitude in km, $m$ is mass in kg, and $A$ is the cross-sectional area in m². Treat it as no more than an order-of-magnitude guide: the real lifetime is set by solar activity (through the upper-atmosphere density), by the drag coefficient and by the eccentricity, none of which the formula contains. For a compliance case, run a lifetime tool such as NASA's Debris Assessment Software (DAS) or ESA's DRAMA.
>
> More precisely, the ballistic coefficient is
>
> $$B = \frac{m}{C_D \cdot A}$$
>
> Lower $B$ (lighter, larger area) means faster re-entry. A 3U CubeSat ($m \approx 4$ kg, $A \approx 0.03$ m², $C_D \approx 2.2$) at 400 km has $B \approx 61$ kg/m² and re-enters in roughly 9 months (between about 3 months and 2 years across the solar cycle; Chapter 7 §7.3.3); the rule of thumb above overestimates this by more than ten times.

### 3.6.5 Practical implications for mission design

| Design decision | Debris mitigation impact |
|----------------|--------------------------|
| Orbit altitude selection | Altitudes > 600 km require active deorbit; > 700 km strongly discouraged for non-manoeuvrable spacecraft |
| Propulsion system | Required for altitudes > 500–600 km to meet 25-year (or 5-year FCC) rule |
| Passivation design | Must design battery disconnect, pressure relief, wheel spin-down circuits |
| Material selection | Aluminium structures preferred for design-for-demise; titanium and carbon fibre survive re-entry |
| Collision avoidance | Manoeuvre capability or conjunction assessment service (e.g., 18th SDS, ESA SSA) needed |

> **Industry practice.** OneWeb's first-generation constellation (648 satellites at about 1,200 km) carries xenon electric propulsion on every satellite, used to climb from a ~450 km injection orbit to the operating altitude [23]. Natural decay from 1,200 km would take centuries, so end-of-life disposal must be active, using either the satellite's own propulsion or a servicing vehicle, and propulsion reliability becomes the central question in large-constellation debris compliance.

---

## 3.7 International space law and COPUOS

### 3.7.1 The UN space treaties

The legal framework for space activities is established by five UN treaties negotiated under the Committee on the Peaceful Uses of Outer Space (COPUOS):

| Treaty | Year | Key provisions | Parties (1 January 2025) [19] |
|--------|------|----------------|-------------|
| **Outer Space Treaty (OST)** | 1967 | Space is free for exploration; no national appropriation; states responsible for national activities; liability for damage | 116 parties (incl. Canada) |
| **Rescue Agreement** | 1968 | Return astronauts and space objects | 100 parties |
| **Liability Convention** | 1972 | Launching state liable for damage on Earth (absolute) and in space (fault-based) | 100 parties |
| **Registration Convention** | 1976 | States must register space objects with UN | 76 parties |
| **Moon Agreement** | 1979 | Moon and celestial bodies are "common heritage of mankind" | 17 parties (NOT US, Russia, China) |

### 3.7.2 Key legal principles for mission design

| Principle | Source | Implication |
|-----------|--------|------------|
| **State responsibility** | OST Art. VI | The Government of Canada is internationally responsible for all Canadian space activities, including private/university missions |
| **Authorisation and supervision** | OST Art. VI | Canada must authorise and continuously supervise all non-governmental space activities (this is why RSSSA exists; see Chapter 2 §2.6) |
| **Liability** | Liability Convention | Canada (as launching state) is liable for damage caused by Canadian satellites; absolute liability on Earth, fault-based in space |
| **Registration** | Registration Convention | Canada must register its space objects with the UN; the CSA maintains Canada's national registry of space objects and passes the data to Global Affairs Canada, which transmits them to the UN Secretary-General through the Permanent Mission in Vienna [26] |
| **Non-contamination** | OST Art. IX | Must avoid harmful contamination of space and celestial bodies (planetary protection) |
| **Due regard** | OST Art. IX | Must conduct activities with "due regard" for other states' interests (debris mitigation) |

### 3.7.3 COPUOS Long-Term Sustainability Guidelines (2019)

In 2019, COPUOS adopted 21 guidelines for the long-term sustainability of outer space activities. These are voluntary but politically significant:

| Guideline category | Count | Key points |
|--------------------|----|------------|
| A. Policy and regulatory framework | 5 | National regulatory frameworks and supervision, spectrum and orbit use, registration of space objects |
| B. Safety of space operations | 10 | Contact and orbital-data sharing, debris monitoring, conjunction assessment (including pre-launch), space weather, design for safety, uncontrolled re-entry, lasers |
| C. International cooperation, capacity-building and awareness | 4 | Cooperation, sharing experience, capacity-building, public awareness |
| D. Scientific and technical research and development | 2 | Research for sustainable use of space; new measures to manage the debris population |

[Source: A/74/20, Report of COPUOS, 2019, Annex II]

---

## 3.8 Compliance tracking in a concurrent-design study

In a concurrent-design team the **Compliance Engineer** position (Chapter 1, Table 1.4; Part IV) owns the standards, licensing and export-control status of the design. The position maintains a compliance register with, at minimum, the items in Table 3.1. Some of these checks can be computed directly from the shared parametric model (orbital lifetime from altitude, mass and area; CDS mass, dimensions and centre-of-gravity limits), and a concurrent-design tool can flag them automatically whenever a parameter changes. Others are inherently manual: licence filings, export classifications and the applicability of a standard are matters of judgement and paperwork that the register records but cannot decide.

**Table 3.1** — Items in a mission compliance register and the degree to which each can be automated.

| Item | What it tracks | Automation level |
|---------|---------------|-----------------|
| **Standard applicability matrix** | Which ECSS/NASA/ISO standards apply to this mission, and at what tailoring level | Semi-automated (suggested from mission type; confirmed by judgement) |
| **Debris mitigation compliance** | Post-mission lifetime, passivation plan, casualty risk | Automated (calculated from orbit and mass) |
| **RSSSA checklist** | Licence requirements for Canadian remote sensing missions | Manual (checklist with guidance) |
| **Spectrum filing status** | ISED/ITU filing progress | Manual (status tracking) |
| **Export control classification** | ECCN/USML classification of key components | Manual (per component) |
| **CDS compliance** | Mechanical/electrical interface compliance with CDS Rev 14 | Semi-automated (checks mass, dimensions, CG) |

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| ECSS framework | Four branches (M, E, Q, U); three document types (ST, HB, TM); tailoring is essential |
| NASA standards | Organised as NPD/NPR/NASA-STD/NASA-HDBK; broadly equivalent to ECSS |
| CDS Rev 14 | Defines CubeSat mechanical/electrical/operational interfaces; compliance is required for rideshare launch |
| Debris mitigation | IADC 25-year rule; FCC 5-year rule (2024+); passivation required; drives orbit and propulsion design |
| International law | OST establishes state responsibility; Canada liable for all Canadian space activities |
| COPUOS | 21 sustainability guidelines (2019); voluntary but increasingly influential |
| Compliance tracking | Owned by the Compliance Engineer position; automated where the check is numerical, manual where it is a filing or a judgement |

---

## Problems

1. **Interfaces and the Mars Climate Orbiter.** Identify which of the 17 common technical processes of Chapter 1 §1.3 failed in the Mars Climate Orbiter loss, and write the interface requirement (in the "shall" form of Chapter 5) that, had it been in the interface control document and verified, would have prevented the loss. Which verification method (ATIR(D)) would you assign to it?

2. **Tailoring a standards set.** For a 3U Earth-observation CubeSat built by a university team with a modest budget, select five ECSS standards from Figure 3.1 to invoke. For each, state the tailoring level (full, partial, not applicable), give a one-sentence rationale, and name the document (PASP or SEMP) in which the rationale would be recorded. Identify one standard you deliberately did *not* invoke and explain the risk you accept by omitting it.

3. **Compliance cost scaling.** Using the relationship in §3.2.4, compute the ratio of compliance cost between a 1000 kg satellite invoking 40 standards and a 10 kg CubeSat invoking 5 standards, assuming the same $k$. If mission cost scales roughly as $M_{SC}^{0.9}$, is the quoted rise in compliance cost from 5–10 % to 15–20 % of mission cost consistent with the equation? Comment on what the exponents imply about where compliance effort should be concentrated for small missions.

4. **Margin of safety.** A CubeSat rail is machined from aluminium 7075-T6 (yield allowable 503 MPa, ultimate allowable 572 MPa). Analysis gives an applied stress of 310 MPa at limit load. Compute the margin of safety against yield (FoS 1.25) and against ultimate (FoS 1.5) using §3.3.3. Which case governs? What applied stress would reduce the governing margin to zero, and what qualification load (in multiples of limit load) would the structure then have to survive?

5. **CDS compliance audit.** Returning to UniSat-1 (Chapter 1 §1.7): the design has a mass of 1.0 kg, a centre of gravity 1.5 cm from the geometric centre along the long axis, a deployable UHF tape antenna, and a transmitter that must remain silent after deployment. Check each row of §3.5.2 against the design and state whether it is compliant, non-compliant or needs a design feature added. Repeat for a 3U EO CubeSat of 4.2 kg with deployable solar panels and a cold-gas propulsion module.

6. **Orbital lifetime and the 5-year rule.** (a) Use the rule of thumb in §3.6.4 to estimate the orbital lifetime of a 3U CubeSat ($m = 4$ kg, $A = 0.03$ m²) at 400, 500 and 600 km, and of UniSat-1 ($m = 1$ kg, $A = 0.01$ m²) at 400 km. (b) Compare your 400 km result with the ballistic-coefficient statement in the same section ("roughly 9 months, between about 3 months and 2 years across the solar cycle") and with Figure 3.2. The estimates disagree; explain why a rule of thumb that ignores solar activity and atmospheric density can be wrong by a large factor, and state which source you would rely on at a design review (the physics-based calculation of Chapter 7 §7.3.3 gives ≈ 9 months at 400 km and ≈ 5 yr at 500 km for the 3U case). (c) Estimate, from Figure 3.2, the highest circular altitude at which the 3U CubeSat could operate without propulsion and still meet the FCC 5-year rule.

7. **Passivation.** List every stored-energy source on a 3U EO CubeSat that carries a lithium-ion battery, three reaction wheels, a cold-gas propulsion module and an S-band transmitter. For each, state the passivation action required by ISO 24113 at end of life and the design feature (circuit, valve, command) that enables it. Which of these actions must still work after the primary flight computer has failed?

8. **Launching state and liability.** A Canadian university CubeSat is launched on an Indian PSLV under a contract brokered by a Dutch company and, three years later, collides with a defunct Russian upper stage. Using §3.7, identify which states are "launching states" under the Liability Convention, whether absolute or fault-based liability applies, and which state must have registered the CubeSat. What does OST Art. VI imply about the university's obligations to the Government of Canada before launch?

9. **Building a compliance register.** For the 3U EO CubeSat, build a compliance register in the format of Table 3.1 with at least eight rows, covering standards applicability, debris mitigation, RSSSA, spectrum, export control and CDS. For each row, state the parameter(s) in the shared design model it depends on, whether the check can be automated, and the lifecycle phase (Chapter 1 §1.4) by which it must be closed.

---

## References

1. ECSS, *ECSS-S-ST-00C Rev.2 — ECSS system: Description, implementation and general requirements*, 2025. [https://ecss.nl/standard/ecss-s-st-00c-rev-2-description-implementation-and-general-requirements-21-november-2025/](https://ecss.nl/standard/ecss-s-st-00c-rev-2-description-implementation-and-general-requirements-21-november-2025/)
2. ECSS, *ECSS-E-ST-10C Rev.1 — System Engineering General Requirements*, 2017. [https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/](https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/)
3. ECSS, *ECSS-E-ST-32C Rev.1 — Structural General Requirements*, 2008. [https://ecss.nl/standard/ecss-e-st-32c-rev-1-structural-general-requirements/](https://ecss.nl/standard/ecss-e-st-32c-rev-1-structural-general-requirements/)
4. ECSS, *ECSS-U-AS-10C Rev.2 — Adoption Notice of ISO 24113: Space systems — Space debris mitigation requirements*, 2024. [https://ecss.nl/standard/ecss-u-as-10c-rev-2-adoption-notice-of-iso-24113-space-systems-space-debris-mitigation-requirements-9-february-2024/](https://ecss.nl/standard/ecss-u-as-10c-rev-2-adoption-notice-of-iso-24113-space-systems-space-debris-mitigation-requirements-9-february-2024/)
5. ISO, *ISO 24113:2023 — Space Systems: Space Debris Mitigation Requirements*, 2023. [https://www.iso.org/standard/83494.html](https://www.iso.org/standard/83494.html)
6. IADC, *IADC-02-01 Rev. 4 — IADC Space Debris Mitigation Guidelines*, 2025 (reproduced as UN document A/AC.105/C.1/2025/CRP.9). [https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf](https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf)
7. Cal Poly, *CubeSat Design Specification (CDS) Rev 14.1*, 2022. [https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf](https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf)
8. NASA, *Systems Engineering Handbook* (SP-2016-6105 Rev 2), 2016. [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
9. NASA, *NASA-STD-8719.14C — Process for Limiting Orbital Debris*, 2021. [https://standards.nasa.gov/standard/NASA/NASA-STD-871914](https://standards.nasa.gov/standard/NASA/NASA-STD-871914)
10. UNOOSA, *A/74/20 — Report of COPUOS*, 2019. [https://www.unoosa.org/oosa/en/ourwork/copuos/2019/index.html](https://www.unoosa.org/oosa/en/ourwork/copuos/2019/index.html)
11. UNOOSA, *Outer Space Treaty*, 1967. [https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/outerspacetreaty.html](https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/outerspacetreaty.html)
12. UNOOSA, *COPUOS Guidelines for the Long-term Sustainability of Outer Space Activities*, 2019. [https://www.unoosa.org/oosa/en/ourwork/topics/long-term-sustainability-of-outer-space-activities.html](https://www.unoosa.org/oosa/en/ourwork/topics/long-term-sustainability-of-outer-space-activities.html)
13. ESA, *ESA Space Debris Mitigation Compliance Verification Guidelines* (ESSB-HB-U-002 Issue 3), 2025. [https://sdup.esoc.esa.int/documents/download/ESA_Space_Debris_Mitigation_Compliance_Verification_Guidelines.pdf](https://sdup.esoc.esa.int/documents/download/ESA_Space_Debris_Mitigation_Compliance_Verification_Guidelines.pdf)
14. FCC, *47 CFR Part 25 — Satellite Communications* (including the five-year post-mission disposal rule adopted in FCC 22-74, applicable to satellites launched after 29 September 2024). [https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25](https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25)
15. ECSS, *ECSS-E-ST-32-10C Rev.2 Corr.1 — Structural Factors of Safety for Spaceflight Hardware*, 2019. [https://ecss.nl/standard/ecss-e-st-32-10c-rev-2-corr-1-structural-factors-of-safety-for-spaceflight-hardware-1-august-2019/](https://ecss.nl/standard/ecss-e-st-32-10c-rev-2-corr-1-structural-factors-of-safety-for-spaceflight-hardware-1-august-2019/)
16. NASA, *Mars Climate Orbiter Mishap Investigation Board Phase I Report*, 1999. [https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf](https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf)
17. NASA/JPL, *Mars Climate Orbiter Arrival* (press kit), 1999. [https://www.jpl.nasa.gov/news/press_kits/mcoarrivehq.pdf](https://www.jpl.nasa.gov/news/press_kits/mcoarrivehq.pdf)
18. ESA Space Debris Office, "Space debris by the numbers" (DISCOS statistics, updated 17 November 2026). [https://sdup.esoc.esa.int/discosweb/statistics/](https://sdup.esoc.esa.int/discosweb/statistics/)
19. UNOOSA, *Status of International Agreements relating to Activities in Outer Space as at 1 January 2025* (A/AC.105/C.2/2025/CRP.9/Corr.1), 2025. [https://www.unoosa.org/documents/pdf/copuos/lsc/wg-tre/AC105_C2_2025_CRP09Corr01E.pdf](https://www.unoosa.org/documents/pdf/copuos/lsc/wg-tre/AC105_C2_2025_CRP09Corr01E.pdf)
20. ESA, *ESA Space Debris Mitigation Policy* (ESA/ADMIN/IPOL(2023)1), 2023. [https://technology.esa.int/upload/media/ESA-ADMIN-IPOL-2023-1-Space-Debris-Mitigation-Policy-Final.pdf](https://technology.esa.int/upload/media/ESA-ADMIN-IPOL-2023-1-Space-Debris-Mitigation-Policy-Final.pdf)
21. ESA, *ESA Space Debris Mitigation Requirements* (ESSB-ST-U-007 Issue 1), 2023. [https://technology.esa.int/upload/media/DGHKMZ_6542582e18e33.pdf](https://technology.esa.int/upload/media/DGHKMZ_6542582e18e33.pdf)
22. USGS, *System Characterization Report on Planet's SuperDove* (Open-File Report 2021–1030–F), US Geological Survey, 2022. [https://pubs.usgs.gov/publication/ofr20211030F](https://pubs.usgs.gov/publication/ofr20211030F)
23. eoPortal, "OneWeb Minisatellite Constellation", ESA eoPortal Directory. [https://eoportal.org/satellite-missions/oneweb](https://eoportal.org/satellite-missions/oneweb)
24. ECSS, *ECSS system — Tailoring* (ECSS-S-ST-00-02C Draft 1; draft, not approved, see also), 2020. [https://ecss.nl/standard/ecss-s-st-00-02c-draft-1-tailoring-15-june-2020/](https://ecss.nl/standard/ecss-s-st-00-02c-draft-1-tailoring-15-june-2020/)
25. ECSS, "Members" (CSA listed as associated member), ecss.nl, accessed November 2026. [https://ecss.nl/organization/members/](https://ecss.nl/organization/members/)
26. UN COPUOS Legal Subcommittee, *Schematic overview of national regulatory frameworks for space activities* (A/AC.105/C.2/2025/CRP.6), UNOOSA, 2 May 2025, entry "Canada", column "Registration". [https://www.unoosa.org/documents/pdf/copuos/lsc/wg-tre/AC105_C2_2025_CRP06E.pdf](https://www.unoosa.org/documents/pdf/copuos/lsc/wg-tre/AC105_C2_2025_CRP06E.pdf)
27. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 13 "Deorbit Systems", NASA Ames Research Center, 2026 edition. [https://www.nasa.gov/smallsat-institute/sst-soa/deorbit-systems/](https://www.nasa.gov/smallsat-institute/sst-soa/deorbit-systems/)
