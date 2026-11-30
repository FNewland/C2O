# Chapter 6 — Functional Decomposition and Allocation

> **Recommended background.** NASA Systems Engineering Handbook §4.3 (Logical Decomposition); ECSS-E-ST-10C Rev.1 §5.3.1 and Annex H; INCOSE Systems Engineering Handbook 5th ed. §2.3.5 (further reading, not open access). This chapter assumes a validated requirement set exists (Chapter 5) and builds on the V-model of Chapter 1.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain the purpose of functional decomposition in bridging requirements to design
2. Decompose mission objectives into a hierarchical function tree (three or more levels)
3. Categorise functions by type (observe, communicate, navigate, point, power, protect, store, process, support)
4. Allocate functions to subsystem domains, including multi-allocation for shared responsibilities
5. Derive requirements from functional analysis
6. Identify and resolve coverage gaps (leaf functions without linked requirements)
7. Build and validate a function architecture for a small spacecraft, whether in a concurrent-design tool or a spreadsheet

---

## 6.1 What is functional decomposition?

*[Source: NASA SEH Sec. 4.3 — Process 3: Logical Decomposition]*

Functional decomposition answers one question: **"What must the system DO to satisfy the requirements?"**

It creates a bridge between requirements (WHAT the system must achieve) and physical design (HOW it will be built). Functions describe *actions* the system must perform, without specifying the physical hardware or software that will perform them. In the V-model of Chapter 1 (Figure 1.1) this is the step between the system requirements and the architecture: the requirements of Chapter 5 are decomposed here into functions, and the functions are allocated to the subsystems whose boundaries and interfaces are defined in Chapter 8.

### 6.1.1 The decomposition flow

Figure 6.1 shows the three layers and the direction of flow. Objectives and requirements state what is needed; functional analysis states what the system must do; the physical architecture states what will do it.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 404" style="max-width:540px; font-family: Montserrat, sans-serif;">
  <!-- Decomposition flow -->
  <rect x="80" y="6" width="300" height="38" rx="6" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>
  <text x="230" y="30" text-anchor="middle" font-size="13" fill="#1e40af" font-weight="bold">Objectives &amp; requirements</text>
  <line x1="230" y1="44" x2="230" y2="56" stroke="#64748b" stroke-width="2"/>
  <path d="M225,55 L230,64 L235,55 Z" fill="#64748b"/>
  <rect x="80" y="64" width="300" height="38" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
  <text x="230" y="88" text-anchor="middle" font-size="13" fill="#92400e" font-weight="bold">Functional analysis (WHAT)</text>
  <line x1="230" y1="102" x2="230" y2="114" stroke="#64748b" stroke-width="2"/>
  <path d="M225,113 L230,122 L235,113 Z" fill="#64748b"/>
  <rect x="80" y="122" width="300" height="38" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
  <text x="230" y="146" text-anchor="middle" font-size="13" fill="#166534" font-weight="bold">Physical architecture (HOW)</text>
  <text x="392" y="80" font-size="12" fill="#64748b" font-style="italic">bridges the need</text>
  <text x="392" y="96" font-size="12" fill="#64748b" font-style="italic">and the hardware</text>
  <!-- Function tree (top of an EO mission) -->
  <rect x="150" y="190" width="240" height="32" rx="4" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
  <text x="270" y="211" text-anchor="middle" font-size="12.5" fill="#92400e" font-weight="bold">F-001: Acquire imagery</text>
  <line x1="270" y1="222" x2="270" y2="236" stroke="#d97706" stroke-width="1.5"/>
  <line x1="91.0" y1="236" x2="449.0" y2="236" stroke="#d97706" stroke-width="1.5"/>
  <line x1="91.0" y1="236" x2="91.0" y2="248" stroke="#d97706" stroke-width="1.5"/>
  <rect x="6" y="248" width="170" height="44" rx="4" fill="#fff7ed" stroke="#d97706" stroke-width="1.5"/>
  <text x="91.0" y="266" text-anchor="middle" font-size="12" fill="#92400e" font-weight="bold">F-002</text>
  <text x="91.0" y="283" text-anchor="middle" font-size="12" fill="#92400e">Point at target</text>
  <line x1="270.0" y1="236" x2="270.0" y2="248" stroke="#d97706" stroke-width="1.5"/>
  <rect x="185" y="248" width="170" height="44" rx="4" fill="#fff7ed" stroke="#d97706" stroke-width="1.5"/>
  <text x="270.0" y="266" text-anchor="middle" font-size="12" fill="#92400e" font-weight="bold">F-003</text>
  <text x="270.0" y="283" text-anchor="middle" font-size="12" fill="#92400e">Capture image data</text>
  <line x1="449.0" y1="236" x2="449.0" y2="248" stroke="#d97706" stroke-width="1.5"/>
  <rect x="364" y="248" width="170" height="44" rx="4" fill="#fff7ed" stroke="#d97706" stroke-width="1.5"/>
  <text x="449.0" y="266" text-anchor="middle" font-size="12" fill="#92400e" font-weight="bold">F-004</text>
  <text x="449.0" y="283" text-anchor="middle" font-size="12" fill="#92400e">Store data onboard</text>
  <!-- Universal functions -->
  <rect x="6" y="310" width="528" height="88" rx="4" fill="#e0e7ff" stroke="#4f46e5" stroke-width="1.5"/>
  <text x="18" y="329" font-size="12.5" fill="#3730a3" font-weight="bold">Universal functions (every spacecraft)</text>
  <text x="18" y="348" font-size="12" fill="#3730a3"><tspan font-weight="bold">F-010</tspan>  Generate power</text>
  <text x="18" y="365" font-size="12" fill="#3730a3"><tspan font-weight="bold">F-020</tspan>  Maintain thermal environment</text>
  <text x="18" y="382" font-size="12" fill="#3730a3"><tspan font-weight="bold">F-030</tspan>  Survive launch</text>
  <text x="282" y="348" font-size="12" fill="#3730a3"><tspan font-weight="bold">F-040</tspan>  TT&amp;C with ground</text>
  <text x="282" y="365" font-size="12" fill="#3730a3"><tspan font-weight="bold">F-050</tspan>  Dispose at end of life</text>
</svg>

**Figure 6.1** — The decomposition flow from objectives and requirements, through functional analysis (WHAT), to the physical architecture (HOW). Below: the top of an Earth-observation function tree and the five universal functions every spacecraft performs.

### 6.1.2 Function types

Every spacecraft function falls into one of these categories:

| Type | Verb | Description | Example |
|------|------|-------------|---------|
| **Observe** | Sense/measure | Acquire data from the environment | Capture multispectral imagery, receive AIS signals |
| **Communicate** | Transfer | Move information between elements | Downlink science data, uplink telecommands |
| **Navigate** | Determine/control position | Know or change the orbit | Perform orbit maintenance manoeuvre |
| **Point** | Orient | Control spacecraft attitude | Nadir pointing during imaging, target tracking |
| **Power** | Generate/store/distribute | Provide electrical energy | Solar power generation, battery charge management |
| **Protect** | Maintain environment | Keep components within limits | Thermal control, radiation shielding |
| **Store** | Record | Buffer data for later use | On-board solid-state data recording |
| **Process** | Transform | Convert data between forms | On-board image compression, L0 framing |
| **Support** | Provide structure | Mechanical integrity | Survive launch loads, deploy mechanisms |

### 6.1.3 Universal functions

Regardless of mission type, **every spacecraft** must perform these five functions:

1. **Generate electrical power** (solar, RTG, battery)
2. **Maintain thermal environment** (passive/active thermal control)
3. **Survive the launch environment** (structural loads, vibration, shock)
4. **Communicate with ground for TTC** (telemetry, tracking, command)
5. **Dispose of the spacecraft at end of life** (deorbit, graveyard, passivation)

Because they are universal, these five functions should appear in every function tree before any mission-specific analysis begins; a concurrent-design tool will typically generate them automatically for every mission.

---

## 6.2 Mission-type-specific function trees

Different mission types produce fundamentally different primary function trees. The universal functions remain the same, and the differences lie in the mission-specific branch.

### 6.2.1 Earth observation (optical/SAR)

![Function tree: F-001 Acquire imagery of target area, with sub-functions F-002 point instrument at target, F-003 capture image data, F-004 store acquired data onboard and F-005 downlink data to ground station](../assets/figures/fig_ftree_eo.png)

**Figure 6.2** — Mission-specific branch of an Earth-observation (optical or SAR) function tree. F-003 covers exposing a detector or transmitting a SAR pulse.

**Real example (Planet SuperDove):** F-001 decomposes into 8-band frame acquisition, on-board storage and compression, and X-band downlink, with radiometric correction done on the ground. Each sub-function traces to a published SuperDove characteristic: a ground sample distance of about 3–4 m, 8 spectral bands, and an X-band downlink of the order of 200 Mbit/s.

*[Source: Planet, "PlanetScope" product documentation; Devaraj et al., "Dove High Speed Downlink System," SSC 2017]*

### 6.2.2 Communications relay (store-and-forward or bent-pipe)

![Function tree: F-001 Relay communications between users, with sub-functions F-002 receive uplink signal from user terminal, F-003 process and route data, F-004 transmit downlink signal to destination terminal or gateway](../assets/figures/fig_ftree_relay.png)

**Figure 6.3** — Mission-specific branch of a communications-relay function tree; F-003 is either store-and-forward or bent-pipe.

**Real example (Astrocast, IoT):** F-001 decomposes into L-band receive (from IoT devices), on-board store-and-forward, and downlink to gateway ground stations. A user uplink message carries at most 160 bytes of data.

*[Source: eoPortal, "Astrocast"]*

### 6.2.3 AIS/IoT receiver (passive)

![Function tree: F-001 Receive and process signals of interest, with sub-functions F-002 receive AIS/IoT signals, F-003 decode and validate messages, F-004 store processed data onboard and F-005 downlink to ground for distribution](../assets/figures/fig_ftree_ais.png)

**Figure 6.4** — Mission-specific branch of a passive AIS/IoT-receiver function tree. The receiver makes no uplink transmission.

### 6.2.4 Ground segment functions

Missions that include ground-side processing need ground-domain functions:

- **F-G01:** Receive satellite data at ground station
- **F-G02:** Process data pipeline (L0 → L1 → L2 products)
- **F-G03:** Archive and distribute data products to users
- **F-G04:** Operate mission control centre (planning, commanding, monitoring)

Ground functions are allocated to ground domains (ground station, ground processing, ground sensor) in exactly the same way that space functions are allocated to subsystems; the ground segment architecture that hosts them is developed in Chapter 17.

---

## 6.3 Allocation to subsystems

Each function must be **allocated** to one or more responsible subsystem domains. This allocation defines system boundaries and, critically, identifies **interfaces** wherever a function is shared. Those interfaces are the entries of the N² matrix built in Chapter 8 §8.3.

### 6.3.1 Allocation rules

| Function | Typical allocation | Multi-allocation? |
|----------|-------------------|-------------------|
| Acquire imagery | Payload | No (single owner) |
| Point at target | AOCS | No |
| Store data | OBC/Data Handling | No |
| Downlink data | Comms + AOCS | **Yes** — comms for RF chain, AOCS for antenna pointing |
| Generate power | EPS | No |
| Maintain thermal | Thermal | No |
| Relay communications | Payload + Comms | **Yes** — boundary depends on architecture |
| Survive launch | Structure | No |
| Dispose at EOL | Propulsion (or Ops) | No (or multi if drag-sail) |

### 6.3.2 Multi-allocation and interface identification

When a function is allocated to more than one subsystem, it creates an **interface** that must be explicitly managed.

**Example ("Downlink data to ground station"):**

| Responsible subsystem | Contribution | Interface created |
|-----------------------|-------------|-------------------|
| Comms (Link) | Transponder, antenna, modulation, RF chain | Comms ↔ AOCS (antenna pointing) |
| AOCS | Antenna pointing towards ground station during pass | Comms ↔ Data Handling (packet routing) |
| Data Handling | Data packaging, prioritisation, CCSDS framing | Data Handling ↔ AOCS (pass scheduling) |

In a function table, multi-allocation is recorded simply by listing every contributing domain against the function; the discipline lies in then naming one **owner** and treating the others as **contributors**.

Every multi-allocated function in a design raises the question of where the system boundary is drawn: who "owns" the function and who is a "contributor". The answer determines who writes the interface requirement and who is accountable when the interface fails at integration.

### 6.3.3 Derived requirements from functions

Each allocated function generates **derived requirements**: requirements that no stakeholder stated explicitly and that the function needs in order to work:

| Function | Derived requirement | Derivation logic |
|----------|-------------------|------------------|
| "Point instrument at target" | "AOCS shall provide ≤ 0.1° pointing accuracy during imaging" | From GSD requirement + optical geometry |
| "Store data onboard" | "OBDH shall provide ≥ 32 GB solid-state storage" | From data rate × orbit period × missed-pass margin |
| "Downlink within daily contact window" | "TX shall provide ≥ 50 Mbps effective data rate" | From daily data volume / total contact time |
| "Generate power in all modes" | "SA shall produce ≥ 15 W EOL" | From worst-case sunlit power demand + recharge |

*[Source: NASA SEH Sec. 4.3.1.2 — Logical Decomposition process activities]*

---

## 6.4 Performance criteria and coverage analysis

Each leaf function (a function with no sub-functions) must have **performance criteria**, quantitative thresholds that define "how well" the function must be performed:

| Function | Performance criteria |
|----------|---------------------|
| Acquire imagery | GSD ≤ 10 m; SNR ≥ 100:1; ≥ 4 spectral bands |
| Point at target | Accuracy ≤ 0.1°; stability ≤ 0.01°/s; slew rate ≥ 1°/s |
| Downlink data | Link margin ≥ 3 dB; daily throughput ≥ 5 GB |
| Generate power | Positive margin in all modes; battery DoD ≤ 30 % |
| Maintain thermal env | All components within operating range with ≥ 5 °C margin |

Performance criteria form the quantitative basis for subsystem-level requirements.

### 6.4.1 Coverage analysis

**Every leaf function** must trace to at least one requirement. If it does not, there is a **coverage gap**: the function is defined but has no verification path.

A coverage check classifies each leaf function into one of three states:

- **Covered:** the function has at least one linked requirement
- **Gap:** no requirement is linked, so a coverage gap has been detected
- **Conflict:** the function conflicts with an existing requirement

A concurrent-design tool will usually display these states as badges on the function tree; in a spreadsheet, a simple count of linked requirement IDs per leaf function achieves the same thing.

### 6.4.2 Mission example: attitude control during manoeuvres (CAPSTONE)

Functions that are only active for short periods are the easiest to leave uncovered. "Maintain attitude during a trajectory-correction manoeuvre" is a typical case: it is not obviously a pointing function, and a requirement set written around the cruise and science modes can omit it. NASA's CAPSTONE cubesat shows why it matters. After a planned trajectory-correction manoeuvre on 8 September 2022, the spacecraft began to spin faster than its reaction wheels could control; the likely cause was a partly open thruster valve. The team regained three-axis control on 7 October 2022.

The published reports do not describe CAPSTONE's requirement set, so the following is illustrative only. A function tree that lists "maintain attitude during propulsive manoeuvres" as a leaf function, and a coverage check that flags it, would lead to a derived requirement such as SSR-AOCS-007: "The AOCS shall maintain pointing accuracy ≤ 2° during all propulsive manoeuvres", together with a companion requirement on the momentum capacity available to absorb thruster disturbance torques.

*[Source: NASA, "CAPSTONE Team Stops Spacecraft Spin, Clearing Hurdle to Recovery," 2022]*

---

## 6.5 Worked example: 3U EO CubeSat function tree

![EOSat-3U function tree: mission branch F-001 to F-005 and universal functions F-010 to F-050, each box tagged with its allocated subsystem](../assets/figures/fig_ftree_eosat.png)

**Figure 6.5** — Function tree for EOSat-3U, an agricultural-monitoring 3U CubeSat: the mission-specific branch F-001 (orange) and the universal functions F-010 to F-050 (blue), each tagged at the right with the subsystem or unit it is allocated to.

> **Function tree for an agricultural-monitoring 3U CubeSat (EOSat-3U)**
>
> The tree is drawn in Figure 6.5, with the allocated subsystem of each function at the right of its box.
>
> **Derived requirements from F-002 (Point telescope at target):**
> - SSR-AOCS-001: "The AOCS shall achieve ≤ 0.5° pointing accuracy during imaging mode"
> - SSR-AOCS-002: "The AOCS shall achieve pointing stability ≤ 0.01°/s during imaging"
>
> **Multi-allocation for F-005 (Downlink data):**
> - Comms subsystem: owns RF chain (transponder, antenna, modulation)
> - AOCS subsystem: provides antenna pointing towards ground station
> - Interface: AOCS must receive pass-schedule triggers from OBC to initiate slew to ground-station pointing

Returning to UniSat-1, the 1U magnetometer demonstrator of Chapter 1 §1.7: its tree has the same five universal functions, but the mission branch reduces to "F-001: Measure the geomagnetic field vector" with sub-functions to sample the MEMS magnetometer, time-stamp and store the samples, and downlink them over UHF. There is no "point" function at all, and for that reason UniSat-1 needs no active attitude control in Chapter 10.

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| Functional decomposition | Bridges requirements (WHAT) to design (HOW) by identifying system actions |
| Function types | Observe, Communicate, Navigate, Point, Power, Protect, Store, Process, Support |
| Universal functions | Power, thermal, launch survival, TTC, disposal; every spacecraft needs all five |
| Mission-specific trees | EO: acquire/point/store/downlink; Comms: receive/route/transmit; AIS: receive/decode/store |
| Allocation | Each function assigned to subsystem domain(s); multi-allocation creates interfaces |
| Derived requirements | Functions generate new requirements not stated by stakeholders |
| Coverage analysis | Every leaf function must trace to at least one requirement; no gaps allowed |

## Problems

1. **Three-level tree.** For a 3U Earth-observation CubeSat whose mission objective is to map crop health over a mid-latitude agricultural region, build a function tree with at least three levels of decomposition and at least twelve leaf functions. Include the five universal functions. Classify every leaf function by type using the table of §6.1.2.

2. **Derived requirements.** For each leaf function in your tree from Problem 1, write one derived requirement with a measurable threshold and a one-line derivation logic in the style of §6.3.3. Identify which of your thresholds you can justify from physics now and which must wait for a subsystem sizing calculation (Chapters 9–12).

3. **Traceability table.** Construct a function-to-requirement traceability table with at least eight entries. Then deliberately remove two requirements and show how a coverage check would flag the resulting gaps.

4. **Multi-allocation boundary.** The function "Downlink stored data to ground station" is allocated to Comms, AOCS and Data Handling. Propose an owner and contributors, name the three interfaces created, and write one interface requirement (in the "shall" form of Chapter 5) for the interface you consider most likely to cause an integration problem. Explain why.

5. **Mission-type contrast.** Write the mission-specific branch of the function tree for (a) a store-and-forward IoT relay and (b) a passive AIS receiver. Which functions appear in one but not the other, and what hardware does the difference eliminate from the AIS mission?

6. **UniSat-1.** Returning to UniSat-1 (Chapter 1 §1.7), write its complete function tree. Identify which universal function is satisfied without a dedicated subsystem, and explain how the absence of a "point" function propagates to the attitude-control architecture (anticipating Chapter 10).

7. **Coverage gap case.** The manoeuvre-attitude case in §6.4.2 shows a function that is easily left with no requirement. Give two further examples of functions on a small Earth-observation satellite that are easily left without a requirement, and for each write the requirement that closes the gap.

## References

1. NASA, *Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §4.3 (Logical Decomposition). [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
2. ECSS, *System Engineering General Requirements* (ECSS-E-ST-10C Rev.1), ESA-ESTEC, 2017, §5.3.1 and Annex H (function tree). [https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/](https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/)
3. INCOSE (Walden, D. D. et al., eds.), *INCOSE Systems Engineering Handbook*, 5th ed., Wiley, 2023, §2.3.5.3–2.3.5.4 (further reading; not open access). [https://www.oreilly.com/library/view/incose-systems-engineering/9781119814290/](https://www.oreilly.com/library/view/incose-systems-engineering/9781119814290/)
4. Wertz, J. R., Everett, D. F. & Puschell, J. J. (eds.), *Space Mission Engineering: The New SMAD*, Microcosm Press, 2011, Ch. 4 and §6.2 (further reading; not open access). [https://search.worldcat.org/oclc/747731146](https://search.worldcat.org/oclc/747731146)
5. Blanchard, B. S. & Fabrycky, W. J., *Systems Engineering and Analysis*, 5th ed., Pearson Prentice Hall, 2011, Ch. 3 (further reading; not open access). [https://www.pearson.com/store/p/systems-engineering-and-analysis/P100001307397](https://www.pearson.com/store/p/systems-engineering-and-analysis/P100001307397)
6. NASA, *CAPSTONE Team Stops Spacecraft Spin, Clearing Hurdle to Recovery* (mission blog), NASA, 2022. [https://www.nasa.gov/blogs/missions/2022/10/07/capstone-team-stops-spacecraft-spin-clearing-hurdle-to-recovery](https://www.nasa.gov/blogs/missions/2022/10/07/capstone-team-stops-spacecraft-spin-clearing-hurdle-to-recovery)
7. eoPortal, *Astrocast* (satellite mission page), ESA eoPortal. [https://www.eoportal.org/satellite-missions/astrocast](https://www.eoportal.org/satellite-missions/astrocast)
8. Planet, *PlanetScope* (product documentation), Planet Labs PBC. [https://docs.planet.com/data/imagery/planetscope/](https://docs.planet.com/data/imagery/planetscope/)
9. Devaraj, K. et al., "Dove High Speed Downlink System," *Small Satellite Conference*, Utah State University, 2017. [https://digitalcommons.usu.edu/smallsat/2017/TS7AdvTech2/8/](https://digitalcommons.usu.edu/smallsat/2017/TS7AdvTech2/8/)
