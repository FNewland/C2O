# Chapter 8 — Mission Architecture: Segments, Interfaces and Engineering Budgets

> **Recommended background.** NASA Systems Engineering Handbook §4.4 (Design Solution Definition) and §6.3 (Interface Management); ECSS-E-ST-10-24C Rev.1 (Interface management); ECSS-E-ST-10C Rev.1 §5.4.1.2 and ESA's margin philosophy for assessment studies (SRE-PA/2011.097); SMAD4 §6.2 and Ch. 14. This chapter assumes requirements (Chapter 5), functions (Chapter 6) and an orbit (Chapter 7) have been defined.

## Learning objectives

By the end of this chapter, you will be able to:

1. Decompose a space mission into its constituent segments (space, ground, launch, user)
2. Construct a system architecture block diagram with subsystem boundaries
3. Identify and classify all subsystem-to-subsystem interfaces using an N² matrix, and detect interface conflicts
4. Write formal interface requirements for critical subsystem pairs
5. Construct a mass budget with the two-level ECSS margin policy and a mode-based power budget
6. Read a set of budget indicators (margin by budget, margin by mode) and decide whether a design closes

---

## 8.1 Mission segment decomposition

*[Source: NASA SEH Sec. 4.4; ECSS-E-ST-10C Rev.1 Sec. 5.4. Further reading: SMAD4, §4.1.]*

Every space mission decomposes into segments, each with distinct functions and interfaces. Chapter 4 §4.8.1 introduced the segments at the ConOps level; this section is the canonical treatment. Figure 8.1 shows the four segments and the links between them.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 300" style="max-width:540px; font-family: Montserrat, sans-serif;">
  <rect x="6" y="6" width="230" height="104" rx="8" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>
  <text x="121" y="28" text-anchor="middle" font-size="14" font-weight="bold" fill="#1e40af">Space segment</text>
  <text x="121" y="48" text-anchor="middle" font-size="12" fill="#1e40af">Spacecraft bus</text>
  <text x="121" y="64" text-anchor="middle" font-size="12" fill="#1e40af">Payload instrument(s)</text>
  <text x="121" y="80" text-anchor="middle" font-size="12" fill="#1e40af">Subsystems (EPS, AOCS, TT&amp;C…)</text>
  <text x="121" y="96" text-anchor="middle" font-size="12" fill="#1e40af">Flight software</text>
  <rect x="304" y="6" width="230" height="72" rx="8" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
  <text x="419" y="28" text-anchor="middle" font-size="14" font-weight="bold" fill="#92400e">Launch segment</text>
  <text x="419" y="48" text-anchor="middle" font-size="12" fill="#92400e">Launch vehicle</text>
  <text x="419" y="64" text-anchor="middle" font-size="12" fill="#92400e">Deployer (e.g. ISIPOD)</text>
  <rect x="6" y="190" width="230" height="104" rx="8" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
  <text x="121" y="212" text-anchor="middle" font-size="14" font-weight="bold" fill="#166534">Ground segment</text>
  <text x="121" y="232" text-anchor="middle" font-size="12" fill="#166534">Ground station(s)</text>
  <text x="121" y="248" text-anchor="middle" font-size="12" fill="#166534">Mission control centre</text>
  <text x="121" y="264" text-anchor="middle" font-size="12" fill="#166534">Data processing</text>
  <text x="121" y="280" text-anchor="middle" font-size="12" fill="#166534">Operations team</text>
  <rect x="304" y="190" width="230" height="72" rx="8" fill="#fce7f3" stroke="#db2777" stroke-width="2"/>
  <text x="419" y="212" text-anchor="middle" font-size="14" font-weight="bold" fill="#9d174d">User segment</text>
  <text x="419" y="232" text-anchor="middle" font-size="12" fill="#9d174d">End users</text>
  <text x="419" y="248" text-anchor="middle" font-size="12" fill="#9d174d">Data products, applications</text>
  <line x1="304" y1="42" x2="246" y2="42" stroke="#d97706" stroke-width="2"/>
  <path d="M237.0,42.0 L246.0,37.5 L246.0,46.5 Z" fill="#d97706"/>
  <text x="270" y="34" text-anchor="middle" font-size="12" fill="#b45309">deploys</text>
  <line x1="121" y1="120" x2="121" y2="180" stroke="#64748b" stroke-width="2" stroke-dasharray="6,3"/>
  <path d="M121.0,111.0 L125.5,120.0 L116.5,120.0 Z" fill="#64748b"/>
  <path d="M121.0,189.0 L116.5,180.0 L125.5,180.0 Z" fill="#64748b"/>
  <text x="132" y="146" font-size="12" fill="#475569">RF link: TM, TC</text>
  <text x="132" y="161" font-size="12" fill="#475569">and payload data</text>
  <line x1="236" y1="228" x2="294" y2="228" stroke="#64748b" stroke-width="2"/>
  <path d="M303.0,228.0 L294.0,232.5 L294.0,223.5 Z" fill="#64748b"/>
  <text x="270" y="220" text-anchor="middle" font-size="12" fill="#475569">data</text>
</svg>

**Figure 8.1** — The four mission segments and their principal links: the launch segment deploys the space segment; space and ground segments exchange telemetry, telecommands and data over RF; the ground segment delivers data products to the user segment.

| Segment | Elements | Key interfaces |
|---------|----------|---------------|
| **Space** | Spacecraft bus, payload, flight software | To ground (RF), to launch (mechanical/electrical) |
| **Ground** | Ground station, MCC, data processing | To space (RF), to user (network) |
| **Launch** | Launch vehicle, deployer, adapter | To space (mechanical, electrical inhibits) |
| **User** | End users, applications, data consumers | To ground (data products) |

The ground segment is designed in Chapter 17 and operated in Chapter 18; the launch interface (deployer, inhibits, the CubeSat Design Specification) is treated with the structure in Chapter 12.

---

## 8.2 System architecture block diagram

The system block diagram shows the internal architecture of the space segment: all subsystems and their data, power and mechanical connections. Figure 8.2 is the reference CubeSat architecture used for the 3U EO CubeSat running example (EOSat-3U) throughout Chapters 9–12.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 430" style="max-width:540px; font-family: Montserrat, sans-serif;">
  <rect x="6" y="6" width="528" height="372" rx="10" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="8,4"/>
  <line x1="20" y1="104" x2="520" y2="104" stroke="#dc2626" stroke-width="2.5"/>
  <line x1="95" y1="70" x2="95" y2="104" stroke="#dc2626" stroke-width="2.5" stroke-dasharray="none"/>
  <line x1="445" y1="70" x2="445" y2="104" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="4,3"/>
  <line x1="95" y1="104" x2="95" y2="262" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="4,3"/>
  <line x1="445" y1="104" x2="445" y2="262" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="4,3"/>
  <line x1="300" y1="104" x2="300" y2="156" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="4,3"/>
  <line x1="170" y1="70" x2="215" y2="156" stroke="#64748b" stroke-width="1.6"/>
  <line x1="370" y1="70" x2="325" y2="156" stroke="#64748b" stroke-width="1.6"/>
  <line x1="170" y1="278" x2="200" y2="212" stroke="#64748b" stroke-width="1.6"/>
  <line x1="370" y1="278" x2="340" y2="212" stroke="#64748b" stroke-width="1.6"/>
  <line x1="270" y1="318" x2="270" y2="212" stroke="#64748b" stroke-width="1.6"/>
  <rect x="148" y="82" width="244" height="17" fill="white"/>
  <text x="270" y="95" text-anchor="middle" font-size="12" font-weight="bold" fill="#dc2626">power bus (3.3 V, 5 V, battery)</text>
  <rect x="14" y="20" width="196" height="50" rx="6" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>
  <text x="112.0" y="41" text-anchor="middle" font-size="13" font-weight="bold" fill="#1e40af">EPS</text>
  <text x="112.0" y="59" text-anchor="middle" font-size="12" fill="#1e40af">SA + battery + regulator</text>
  <rect x="344" y="20" width="182" height="50" rx="6" fill="#fce7f3" stroke="#db2777" stroke-width="2"/>
  <text x="435.0" y="41" text-anchor="middle" font-size="13" font-weight="bold" fill="#9d174d">Payload</text>
  <text x="435.0" y="59" text-anchor="middle" font-size="12" fill="#9d174d">telescope / sensor</text>
  <rect x="160" y="156" width="220" height="56" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
  <text x="270.0" y="177" text-anchor="middle" font-size="13" font-weight="bold" fill="#92400e">OBC / data handling</text>
  <text x="270.0" y="195" text-anchor="middle" font-size="12" fill="#92400e">I²C / SPI / CAN bus</text>
  <rect x="20" y="262" width="150" height="50" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
  <text x="95.0" y="283" text-anchor="middle" font-size="13" font-weight="bold" fill="#166534">AOCS</text>
  <text x="95.0" y="301" text-anchor="middle" font-size="12" fill="#166534">RW + MTQ + ST + SS</text>
  <rect x="370" y="262" width="150" height="50" rx="6" fill="#e0e7ff" stroke="#4f46e5" stroke-width="2"/>
  <text x="445.0" y="283" text-anchor="middle" font-size="13" font-weight="bold" fill="#3730a3">TT&amp;C (comms)</text>
  <text x="445.0" y="301" text-anchor="middle" font-size="12" fill="#3730a3">TX + RX + antenna</text>
  <rect x="170" y="318" width="200" height="50" rx="6" fill="#fef9c3" stroke="#ca8a04" stroke-width="2"/>
  <text x="270.0" y="339" text-anchor="middle" font-size="13" font-weight="bold" fill="#854d0e">Thermal</text>
  <text x="270.0" y="357" text-anchor="middle" font-size="12" fill="#854d0e">heaters, MLI, radiators</text>
  <line x1="10" y1="396" x2="34" y2="396" stroke="#dc2626" stroke-width="2.5"/><text x="40" y="400" font-size="12" fill="#333">power bus</text>
  <line x1="10" y1="414" x2="34" y2="414" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="4,3"/><text x="40" y="418" font-size="12" fill="#333">power feed</text>
  <line x1="200" y1="396" x2="224" y2="396" stroke="#64748b" stroke-width="1.6"/><text x="230" y="400" font-size="12" fill="#333">data link</text>
  <rect x="200" y="408" width="24" height="12" fill="none" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4,2"/><text x="230" y="418" font-size="12" fill="#333">structure (primary + secondary)</text>
</svg>

**Figure 8.2** — Reference CubeSat system block diagram: the OBC at the centre of the data bus, the EPS feeding a regulated power bus to every subsystem, and the structure enclosing all of them.

### 8.2.1 Subsystem roles (CubeSat reference)

| Subsystem | Abbreviation | Primary function | Typical mass fraction |
|-----------|-------------|-----------------|----------------------|
| **Payload** | PL | Mission-specific sensing or communication | 25–40 % |
| **Electrical Power System** | EPS | Generate, store, distribute electrical power | 15–25 % |
| **Attitude & Orbit Control** | AOCS | Determine and control attitude; orbit knowledge | 8–15 % |
| **Communications (TTC)** | LINK / TTC | Telemetry downlink, telecommand uplink, data downlink | 5–10 % |
| **On-Board Computer** | OBC / C&DH | Command execution, data handling, flight software | 2–5 % |
| **Thermal Control** | TCS | Maintain all components within temperature limits | 1–5 % |
| **Structure** | STR | Mechanical support, launch load path, CDS compliance | 15–25 % |
| **Propulsion** | PROP | Orbit manoeuvres, deorbit (if required) | 0–15 % |
| **Harness** | HAR | Electrical interconnections | 3–7 % |

*[Source: indicative ranges compiled for this book and consistent with the EOSat-3U and UniSat-1 budgets of §8.4.2 and §8.5; they are not taken from a published table, and a real design replaces them with its own bottom-up budget.]*

---

## 8.3 The N² interface matrix

*[Source: NASA SEH Sec. 6.3 — Interface Management; ECSS-E-ST-10-24C Rev.1]*

Interface problems are a frequent cause of integration failures, which is why the NASA SEH treats interface management as a process in its own right: "The definition, management, and control of interfaces are crucial to successful programs or projects." The N² matrix, widely used in NASA and ESA concurrent-design practice, is the standard tool for listing every interface early, before integration exposes the ones that were missed. This section is the book's canonical treatment; Chapter 15 returns to interfaces as a source of risk.

### 8.3.1 N² matrix structure

For a system with $N$ subsystems, the N² matrix is an $N \times N$ grid where:

- **Diagonal cells** contain the subsystem names (EPS, AOCS, Comms, Thermal, Structure, Propulsion, OBC, Payload)
- **Off-diagonal cells** contain the interfaces between subsystems
- **Cell $(i, j)$** = outputs FROM subsystem $i$ TO subsystem $j$ (read across the row)
- **Cell $(j, i)$** = outputs FROM subsystem $j$ TO subsystem $i$ (read down the column)

For 8 subsystems there are $8 \times 7 / 2 = 28$ potential interface pairs (56 directed cells). A typical CubeSat has 18–22 active pairs.

### 8.3.2 A six-subsystem example

The table below is a complete N² matrix for a six-subsystem CubeSat. Each cell is read as "what the row subsystem delivers to the column subsystem".

| FROM ↓ / TO → | EPS | OBC | AOCS | TTC | Payload | Structure |
|---|---|---|---|---|---|---|
| **EPS** | *[EPS]* | 28 V bus; 5 V reg; I²C HK | 28 V bus; 5 V reg; I²C HK | 28 V bus; 5 V reg; I²C HK | 28 V bus; 5 V reg; I²C HK | Mounting bolts |
| **OBC** | Power commands; telemetry | *[OBC]* | Commands (I²C/SPI) | TC data (UART) | Commands (SPI/UART) | — |
| **AOCS** | Power request | Attitude data; AOCS HK | *[AOCS]* | Attitude for antenna pointing | Attitude data for pointing | Mount; vibration |
| **TTC** | Power request | RX data; command forwarding | — | *[TTC]* | — | Antenna mount |
| **Payload** | Power request | Science data; payload HK | Pointing request | — | *[Payload]* | FOV clearance |
| **Structure** | — | — | Sensor mounting | Antenna mounting | Payload mounting | *[Structure]* |

**Table 8.1** — N² matrix for a six-subsystem CubeSat. Row = source, column = destination.

### 8.3.3 Interface types

Every entry in the matrix is tagged with one or more interface types. The letter codes below are used throughout the book (Chapter 15 uses the same codes in the interface-risk register).

| Type | Code | Description | Examples |
|------|------|-------------|----------|
| **Mechanical** | M | Physical attachment, loads, alignment tolerances, thermal straps, alignment pins | Payload mounting to structure face |
| **Electrical / power** | E | Power connections, bus voltage, switched lines | 28 V bus, 5 V regulated, switched lines to all subsystems |
| **Thermal** | T | Heat transfer paths, conductive and radiative coupling | Transponder waste heat to radiator panel |
| **Data** | D | Digital bus (I²C, SPI, UART, CAN, RS-422) | OBC commands to AOCS controller |
| **RF** | R | Intentional RF paths (coaxial cable, waveguide) and electromagnetic coupling | TX emissions coupling into payload receiver |
| **Optical** | O | Light paths, field-of-view clearance, stray light | Star tracker FOV clearance from solar array |
| **Software** | S | Command interfaces, telemetry packet definitions, mode transitions | OBC-to-AOCS command dictionary |

**Table 8.2** — Interface-type codes used throughout this book.

Figure 8.3 shows a colour-coded N² matrix for an eight-subsystem 6U CubeSat using these codes. Notice how the Power row is almost entirely E (every subsystem draws power), the Data/OBC row and column are mostly D, and the sparse M, T, R and O entries are the ones most likely to be forgotten.

![N² interface matrix for a 6U CubeSat.](../assets/figures/fig_n2_matrix.png)

**Figure 8.3** — Illustrative N² interface matrix for an eight-subsystem 6U CubeSat, colour-coded by interface type (M mechanical, E electrical, T thermal, D data, R RF, O optical, S software; Table 8.2). Diagonal cells name the subsystems; off-diagonal cells are read row → column.

### 8.3.4 Common CubeSat interface concerns

| Interface pair | Types | Key concern |
|----------------|-------|-------------|
| EPS ↔ AOCS | E | Bus voltage compatibility; reaction-wheel peak power draw |
| EPS ↔ Comms | E | TX peak power demand (~6–10 W); switched-line allocation |
| EPS ↔ Thermal | E, T | SA thermal coupling; radiator vs SA area competition on external faces |
| EPS ↔ Payload | E | Peak power switching; duty-cycle coordination |
| Structure ↔ AOCS | M | Reaction wheel and star tracker mounting alignment; vibration isolation |
| Structure ↔ Payload | M, O | Payload alignment stability; optical FOV clearance |
| OBC ↔ AOCS | D, S | Attitude data for payload pointing; mode-transition commands |
| OBC ↔ Comms | D, S | Telemetry packet routing; telecommand distribution |
| OBC ↔ Payload | D, S | Science-data acquisition trigger; instrument commanding |
| Comms ↔ Payload | R | **EMC:** TX conducted/radiated emissions vs payload receiver sensitivity |
| Comms ↔ AOCS | R, O | Antenna pattern vs star tracker FOV; antenna pointing coordination |
| Thermal ↔ Payload | T | Detector cooling requirement; operating temperature limits |
| AOCS ↔ Payload | M | Reaction-wheel micro-vibration vs payload pointing stability (jitter) |

### 8.3.5 Conflict detection and resolution

An **interface conflict** exists when two subsystems have incompatible expectations at their shared boundary. Typical cases:

- Subsystem A expects to send 28 V but subsystem B only accepts 5 V (E)
- Subsystem A uses I²C but subsystem B only has SPI or RS-422 (D)
- Subsystem A transmits in S-band but subsystem B's antenna is X-band (R)
- Subsystem A mounts on the +Z face but the structure has no mounting provision on +Z (M)

Many of these are mechanical checks (compare the two sides of every cell for voltage, protocol, band and location), and a concurrent-design tool with a constraint engine will flag them automatically as equipment is selected. The remainder require engineering judgement, which is where the severity classification helps.

**Severity classification:**

| Severity | Description | Example | Required action |
|----------|-------------|---------|----------------|
| **Critical** | Design cannot close without resolution | EMC: TX radiation prevents payload operation | Must resolve before PDR |
| **Major** | Significant impact on design margin | Radiator area competes with SA area | Mitigation plan required by PDR |
| **Minor** | Manageable with minor adjustment | Star tracker FOV partially blocked by stowed antenna | Accommodation analysis |

**Resolution options:**

1. **Relocate:** Move a component to avoid the conflict (e.g., star tracker to a different face)
2. **Shield/isolate:** Add EMC shielding, vibration isolators, thermal insulation
3. **Time-division:** Schedule conflicting activities to avoid simultaneity (e.g., no TX during imaging)
4. **Accept risk:** Document residual risk and margin impact in the risk register (Chapter 15)

> **Worked example — detecting a data-protocol conflict**
>
> *Problem:* The OBC sends commands to the reaction wheels via I²C. The selected reaction-wheel unit (a Blue Canyon Technologies RWp100, cited as a representative example without endorsement) uses RS-422. Cell (OBC → AOCS) of the N² matrix therefore reads "commands, I²C" on one side of the boundary and "commands, RS-422" on the other: a D-type interface conflict.
>
> *Resolution options:*
> 1. Select a different reaction wheel that supports I²C
> 2. Add an I²C-to-RS-422 bridge (additional component, mass, cost and failure point)
> 3. Select a different OBC that supports RS-422
>
> *Severity:* Major. The design can close with option 2, but at a cost in mass, harness and reliability. The conflict is recorded in the interface register with its resolution and owner, and the resolution becomes an interface requirement (below). In a concurrent-design tool with equipment-level protocol data this conflict appears as a warning the moment the wheel is selected.

### 8.3.6 Writing interface requirements

For each significant interface, write formal requirements in the "shall" form of Chapter 5. Table 8.3 gives examples for three interfaces; the last records the resolution of the worked example of §8.3.5.

| ID | Interface (type) | Requirement | Verification |
|---|---|---|---|
| IR-PWR-001 | EPS ↔ all subsystems (E) | "The EPS shall provide regulated bus voltages of 3.3 V ± 0.1 V and 5.0 V ± 0.25 V to all subsystems." | Test |
| IR-PWR-002 | EPS ↔ all subsystems (E) | "Each subsystem shall not exceed its allocated power draw without EPS coordination." | Analysis (power budget), then test |
| IR-EMC-001 | Comms ↔ Payload, EMC (R) | "TX conducted emissions shall be below −60 dBm in the payload receiver band (1.5–1.6 GHz) during imaging mode." | Test |
| IR-EMC-002 | Comms ↔ Payload, EMC (R) | "TX and payload acquisition shall not operate simultaneously unless IR-EMC-001 is verified by test." | Review of design (operating rules) |
| IR-DAT-003 | OBC ↔ AOCS, data (D, E) | "The OBC shall command the reaction-wheel assembly over RS-422 at 115.2 kbit/s via the I²C-to-RS-422 bridge; the bridge shall be powered from the AOCS switched line." | Test |

**Table 8.3** — Example interface requirements, with the interface-type codes of Table 8.2 and a suggested verification method (Chapter 14).

---

## 8.4 Engineering budgets: mass and power

*[Source: ECSS-E-ST-10C Rev.1 Sec. 5.4.1.2; ESA SRE-PA/2011.097 (margin philosophy); NASA GSFC-STD-1000I Table 1.06-1. Further reading: SMAD4, §6.2 and §14.5.]*

Engineering budgets are the quantitative backbone of the design. They answer: **"Will this design close?"**

### 8.4.1 Mass budget

> **Key equations — mass budget**
>
> **Mass margin:**
> $$\text{Margin}_{\%} = \frac{M_{\text{allocation}} - M_{\text{MEV}}}{M_{\text{allocation}}} \times 100\,\%$$
>
> where MEV = Maximum Expected Value = CBE + maturity margins (equipment level), to which the system-level margin is added before comparison with the allocation.
>
> **Status thresholds:** Green: > 20 % | Amber: 10–20 % | Red: < 10 % | Exceeded: < 0 %

| Term | Definition |
|------|-----------|
| **CBE** (Current Best Estimate) | Best estimate of actual mass based on current knowledge |
| **MEV** (Maximum Expected Value) | CBE + equipment maturity margin = worst-case expected mass |
| **Equipment maturity margin** | Applied per component based on design maturity (TRL / heritage) |
| **System margin** | Applied at system level as management reserve, decreasing with project phase |

### 8.4.2 The ESA/ECSS margin policy — two levels

The margin philosophy used on ESA and ECSS projects has **two levels**, and both must be applied. First, each piece of equipment carries a **maturity margin** that depends on how well its mass is known; second, the project carries a **system-level margin** on the summed MEV that depends on the lifecycle phase (Chapter 1 §1.4). Table 8.4 is the single statement of the policy used throughout this book; Part IV and later chapters refer to it rather than restating the numbers.

| Level | Basis | Margin |
|-------|-------|--------|
| **Equipment maturity** | Off-the-shelf, flown, unmodified | 5 % |
| | Off-the-shelf with minor modification | 10 % |
| | New design or major modification | 20 % |
| **System level, by phase** | Phase 0 / A (concept, feasibility) | 20 % |
| | Phase B (preliminary definition; at PDR) | 10 % |
| | Phase C (detailed definition; at CDR) | 5 % (2 % at system integration review) |
| | Phase D (qualification and production; masses measured) | 0 % (margin must stay ≥ 0) |

**Table 8.4** — Canonical mass-margin schedule used in this book: equipment maturity margins (applied per item to obtain MEV) plus a system-level margin by phase (applied to the summed MEV). The 5/10/20 % maturity margins and the 20 % system margin follow ESA's margin philosophy for assessment studies (SRE-PA/2011.097), which ties the maturity classes to the ECSS-E-ST-10-02C equipment categories; the Phase B–D values are the mission-level mass margins of NASA GSFC-STD-1000I Table 1.06-1 (> 10 % at PDR, > 5 % at CDR, > 2 % at SIR, 0 in Phase D; a US government work), which also asks for power margins against end-of-life capacity of > 25 / 20 / 15 / 10 / 5 % from pre-Phase A to Phase D. GSFC measures mass margin as (allowable − predicted)/basic mass, whereas this book applies the system margin to the summed MEV; at CubeSat scale the difference is small. ECSS-E-ST-10C Rev.1 §5.4.1.2 leaves the margin policy to agreement between customer and supplier.

The two levels compound. For a Phase A design in which most equipment is new (20 % maturity margin), the total allowance above CBE is $1.20 \times 1.20 - 1 \approx 44\,\%$; by Phase C with largely flight-proven equipment it falls to roughly $1.05 \times 1.05 - 1 \approx 10\,\%$, and in Phase D, when masses are measured, the allowance above the measured mass is used up and only a non-negative margin to the allocation remains. Figure 8.4 shows this shrinking envelope alongside a typical dry-mass distribution.

![Mass distribution and ECSS margin policy by phase.](../assets/figures/fig_mass_budget.png)

**Figure 8.4** — Top: typical dry-mass distribution for an 8.5 kg CubeSat-class spacecraft (structure, power and payload dominate). Bottom: the compound equipment-plus-system margin envelope by phase, illustrating how the allowance above CBE shrinks as the design matures (Table 8.4).

> **Worked example — EOSat-3U mass budget (Phase A)**
>
> All equipment is treated as new design (20 % maturity margin); system margin 20 % (Phase A).
>
> | Subsystem | CBE (kg) | Equipment margin (20 %) | MEV (kg) |
> |-----------|---------|---------------------|---------|
> | Payload | 1.50 | 0.30 | 1.80 |
> | EPS | 0.75 | 0.15 | 0.90 |
> | AOCS | 0.55 | 0.11 | 0.66 |
> | Comms (TTC) | 0.25 | 0.05 | 0.30 |
> | OBC | 0.08 | 0.02 | 0.10 |
> | Thermal | 0.05 | 0.01 | 0.06 |
> | Structure | 0.35 | 0.07 | 0.42 |
> | Harness | 0.15 | 0.03 | 0.18 |
> | **Dry total** | **3.68** | | **4.42** |
> | System margin (20 %) | | | **0.88** |
> | **Dry MEV + system margin** | | | **5.30** |
> | Propellant | | | 0.00 |
> | **Wet mass** | | | **5.30** |
> | **Launcher allocation** | | | **6.00** (3U limit) |
> | **Mass margin** | | | **0.70 kg (11.7 %)**, Amber |
>
> The 3.68 kg CBE is the parametric estimate that Chapter 12 later replaces with a bottom-up equipment list.

### 8.4.3 Mode-based power budget

The power budget is computed **per operational mode** because not all subsystems draw power simultaneously. The modes are those of the ConOps (Chapter 4 §4.8.3; the full mode table with transitions and FDIR triggers is in Chapter 18). The table below is the per-subsystem breakdown for EOSat-3U; its totals (Safe 4 W, Nominal 5 W, Imaging 13.5 W, Downlink 10 W) are the values used in Chapters 4, 9 and 18.

| Subsystem | Safe (W) | Nominal (W) | Imaging (W) | Downlink (W) | Eclipse (W) |
|-----------|---------|---------|-------------|-------------|-------------|
| OBC | 1.0 | 1.0 | 2.3 | 1.0 | 1.0 |
| EPS (own consumption) | 0.2 | 0.2 | 0.2 | 0.2 | 0.2 |
| AOCS | 2.0 | 2.5 | 3.2 | 2.5 | 2.5 |
| Payload | 0 | 0 | 7.0 | 0 | 0 |
| Comms (RX always on; TX in downlink) | 0.3 | 0.3 | 0.3 | 5.3 | 0.3 |
| Thermal (heaters) | 0.5 | 1.0 | 0.5 | 1.0 | 0.5 |
| **Total** | **4.0** | **5.0** | **13.5** | **10.0** | **4.5** |

**Table 8.5** — EOSat-3U mode-based power budget. The eclipse column is the nominal mode with the thermal and AOCS loads of the eclipse arc; it is the $P_{\text{ecl}}$ used for battery sizing in Chapter 9. The allocations were set from the product classes of the second CDF iteration (a 7 W COTS imager, a 1 W RF S-band transmitter drawing about 5 W, a UHF telecommand receiver) and the operating rules of Chapter 12 §12.5.3, which checks the datasheet values against them.

### 8.4.4 Orbit-average power

> **Key equation — orbit-average power**
>
> $$P_{\text{avg}} = \sum_{\text{modes}} \left(P_{\text{mode}} \times \text{duty}_{\text{mode}}\right)$$
>
> **Example for the 94.6-min, 500 km orbit of Chapter 7 (58.8 min sunlight, 35.8 min eclipse):**
>
> | Mode | Power (W) | Duty (%) | Contribution (W) |
> |------|----------|----------|-------------------|
> | Nominal (sunlit) | 5.0 | 45 % | 2.25 |
> | Imaging | 13.5 | 10 % | 1.35 |
> | Downlink | 10.0 | 7 % | 0.70 |
> | Eclipse | 4.5 | 38 % | 1.71 |
> | **Total** | | **100 %** | **6.01 W** |

The orbit-average demand is what the solar array must deliver on average; the peak sunlit mode (13.5 W, imaging) and the eclipse load (4.5 W) are what size the array and the battery respectively (Chapter 9 §9.2–§9.3).

### 8.4.5 Other budget types (preview)

Each of the remaining budgets is developed in its own chapter:

| Budget | Key equation | Chapter |
|--------|-------------|---------|
| **Link** | $\text{Margin} = \text{EIRP} - \text{FSPL} + G/T - k - 10\log_{10}(R_b) - E_b/N_0$ | 11 |
| **Pointing** | $\theta_{\text{total}} = \sqrt{\sum \theta_i^2}$ (RSS) | 10 |
| **ΔV** | $\Delta V = I_{sp} \cdot g_0 \cdot \ln(m_0/m_f)$ (Tsiolkovsky) | 12 |
| **Data** | Daily downlink capacity ≥ daily generation | 11 |

---

## 8.5 Worked example: UniSat-1 architecture

Returning to UniSat-1, the 1U demonstrator of Chapter 1 §1.7: it shows that a 1U CubeSat can be built with a radically simplified architecture compared with the 3U EO mission. Several subsystems are eliminated entirely.

| Subsystem | EOSat-3U | UniSat-1 (1U) | Rationale for elimination |
|-----------|--------------|---------------|--------------------------|
| **EPS** | Required | **Required** | Always needed |
| **OBC** | Required | **Required** | Always needed (minimal: MSP430 or ARM Cortex-M class) |
| **Comms** | S-band downlink + UHF TT&C | **UHF only** | 9600 bps is sufficient for < 1 kbps payload data |
| **Structure** | Required | **Required** | Always needed (COTS 1U frame) |
| **Payload** | Telescope (complex) | **MEMS magnetometer** (simple: 50 g, 0.2 W) | — |
| **AOCS** | Star tracker + RWs + MTQs | **Eliminated** | Passive magnetic only (permanent magnet + hysteresis rods, treated as structure, not a subsystem) |
| **Thermal** | MLI + heaters | **Eliminated** | Passive coatings only; 400 km LEO thermal environment is benign for a 6-month mission |
| **Propulsion** | May be needed | **Eliminated** | 400 km orbit decays naturally in under a year (Chapter 7 §7.7); no orbit maintenance needed |
| **Harness** | Significant | **Minimal** | Only 3–4 board-to-board connections via PC/104 stack |

**N² matrix, drastically reduced:** For UniSat-1 the interface matrix shrinks from 28 potential pairs (8 subsystems) to just 10 pairs (5 subsystems). The active interfaces are:

| Interface pair | Types | Key concern |
|----------------|-------|-------------|
| EPS ↔ OBC | E, D | Power regulation, housekeeping telemetry |
| EPS ↔ Comms | E | TX peak power (≈ 2.6 W DC — the largest load; supplied from the battery during passes) |
| EPS ↔ Payload | E | Payload switching (0.2 W — trivial) |
| OBC ↔ Comms | D, S | TM/TC packet routing |
| OBC ↔ Payload | D | Magnetometer data acquisition (I²C or SPI) |
| Structure ↔ All | M | Mounting, CDS rail compliance |

**Mass budget (Phase A):**

| Subsystem | CBE (g) | Equipment margin (20 %) | MEV (g) |
|-----------|---------|---------------------|---------|
| Payload (MEMS magnetometer) | 50 | 10 | 60 |
| EPS (board + battery + body-mounted cells) | 250 | 50 | 300 |
| OBC (MSP430/Cortex-M board) | 30 | 6 | 36 |
| Comms (UHF transceiver + antenna) | 80 | 16 | 96 |
| Structure (1U frame) | 200 | 40 | 240 |
| Passive magnetic AOCS (magnet + rods) | 30 | 6 | 36 |
| Harness | 50 | 10 | 60 |
| **Dry total** | **690** | | **828** |
| System margin (20 %) | | | **166** |
| **Dry MEV + system margin** | | | **994** |
| **Deployer allocation** (1U; see Chapter 12) | | | **1330** |
| **Mass margin** | | | **336 g (25.3 %)**, Green |

**Power budget (all modes use the same simple duty cycle):**

| Mode | Power (W) | Duty (%) | Contribution (W) |
|------|----------|----------|-------------------|
| Idle (OBC + EPS + UHF RX) | 0.64 | 50 % | 0.32 |
| Science (+ magnetometer) | 0.84 | 10 % | 0.08 |
| Downlink (+ UHF TX, 2.6 W DC) | 3.10 | 5 % | 0.16 |
| Eclipse (OBC only) | 0.5 | 35 % | 0.18 |
| **Orbit average** | | **100 %** | **0.73 W** |

With ~2 W available from body-mounted cells, the power margin is substantial (~1.3 W, or 63 %), a luxury that a simple payload on a 1U bus allows; the 3.1 W downlink peak exceeds the array output and is carried by the battery for the few minutes of each pass.

The UniSat-1 architecture is simple enough for a small team (3–5 people) to design, build, test and operate, which makes it well suited to a university or educational programme. The concurrent-design process still applies, with shorter design loops and a narrower trade space.

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| Mission segments | Space, Ground, Launch, User; each with defined interfaces |
| System architecture | Block diagram shows subsystems, data buses, power distribution |
| N² matrix | Maps all 28 potential interface pairs; 7 types (M, E, T, D, R, O, S); read row → column |
| Interface conflicts | Detect by comparing both sides of every cell; severity (critical/major/minor); 4 resolution options |
| Interface requirements | Formal boundary agreements; must be verifiable |
| Mass budget | CBE + equipment maturity margin = MEV; + system margin; compare to allocation |
| ECSS margins | Two levels: equipment 5/10/20 % by maturity; system 20/10/5/0 % by phase (Table 8.4) |
| Power budget | Mode-based; duty cycling gives orbit-average; SA must cover peak + recharge |
| Budget closure | Negative margin = design does not close; reduce demand or increase allocation |

## Problems

1. **Segments and interfaces.** For a 3U Earth-observation CubeSat that delivers imagery to agricultural users through a commercial ground-station network, list every segment, the elements in each, and the interface between each pair of segments with its type code (Table 8.2). Which segment interface is governed by a document the mission team does not control?

2. **Build an N² matrix.** Construct the full 8 × 8 N² matrix for the reference architecture of Figure 8.2 (Payload, EPS, AOCS, Comms, OBC, Thermal, Structure, Harness). Fill every active cell with the item delivered and its type code(s). Count the active pairs and compare with the 18–22 typical range.

3. **Conflict detection.** In your matrix from Problem 2, introduce three conflicts: a voltage mismatch, a protocol mismatch and a field-of-view obstruction. For each, classify the severity, choose a resolution option, and write the interface requirement that records the resolution.

4. **EMC interface.** The comms transmitter radiates 2 W at 2.2 GHz and the payload includes a GNSS receiver at 1.575 GHz. Explain why this is an R-type conflict even though the frequencies differ, propose two resolution options from §8.3.5, and write a verifiable interface requirement for the one you select.

5. **Mass budget by phase.** Take the EOSat-3U CBE values of §8.4.2 and recompute the mass margin against a 6.0 kg allocation for Phase B (assume the payload and AOCS are now off-the-shelf with minor modification, the rest new design) and for Phase C (all equipment off-the-shelf unmodified). At which phase does the budget turn green?

6. **Allocation sensitivity.** The launch provider reduces the 3U allocation from 6.0 kg to 5.5 kg. Using the Phase A budget of §8.4.2, compute the new margin and status. Identify the two subsystems whose CBE reduction would most quickly restore a 10 % margin and state how much each must lose.

7. **Mode-based power.** Using Table 8.5, compute the orbit-average power for a 92.6-min ISS-type orbit (36 min eclipse) in which imaging occupies 15 % and downlink 5 % of the orbit. Then recompute for a dawn–dusk Sun-synchronous orbit with no eclipse. By how much does the average demand change, and which subsystem rows are affected?

8. **UniSat-1 interfaces.** Write the complete 5 × 5 N² matrix for UniSat-1 (§8.5), including the Structure row and column, and tag every cell with type codes. Identify the single interface you would verify by test rather than by inspection, and justify.

9. **Budget tightness.** A design shows mass margin 12 %, power margin in imaging mode 4 %, link margin 6 dB and pointing margin 60 %. Which budget is tightest, what single design change would most improve it, and which other budgets would that change affect (trace the coupling through the N² matrix)?

## References

1. NASA, *Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §4.4 (Design Solution Definition) and §6.3 (Interface Management). [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
2. ECSS, *Interface Management* (ECSS-E-ST-10-24C Rev.1), ESA-ESTEC, 2024 (replaces the 2015 issue). [https://ecss.nl/standard/ecss-e-st-10-24c-rev-1-interface-management-15-november-2024/](https://ecss.nl/standard/ecss-e-st-10-24c-rev-1-interface-management-15-november-2024/)
3. ESA, *Margin Philosophy for Science Assessment Studies* (SRE-PA/2011.097, Issue 1 Rev 3), ESA-ESTEC, 2012. [https://sci.esa.int/documents/34375/36249/1567260131067-Margin_philosophy_for_science_assessment_studies_1.3.pdf](https://sci.esa.int/documents/34375/36249/1567260131067-Margin_philosophy_for_science_assessment_studies_1.3.pdf)
4. ECSS, *Verification* (ECSS-E-ST-10-02C Rev.1), ESA-ESTEC, 2018. [https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/](https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/)
5. Wertz, J. R., Everett, D. F. & Puschell, J. J. (eds.), *Space Mission Engineering: The New SMAD*, Microcosm Press, 2011, §4.1, §6.2 and Ch. 14. Further reading. [https://search.worldcat.org/oclc/747731146](https://search.worldcat.org/oclc/747731146)
6. ECSS, *Electrical and Electronic* (ECSS-E-ST-20C Rev.2), ESA-ESTEC, 2022. [https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/](https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/)
7. ECSS, *System Engineering General Requirements* (ECSS-E-ST-10C Rev.1), ESA-ESTEC, 2017, §5.4 (incl. §5.4.1.2, technical budgets and margin policy). [https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/](https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/)
8. Blue Canyon Technologies (now MDA Space), *Reaction Wheels* (product data sheet), 2025 (representative example). [https://mdaspaceusa.com/components/](https://mdaspaceusa.com/components/)
9. NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000 Rev I), NASA GSFC, 2025, Rule 1.06 and Table 1.06-1. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000)
