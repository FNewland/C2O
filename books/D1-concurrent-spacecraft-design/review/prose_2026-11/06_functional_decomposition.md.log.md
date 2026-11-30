# Prose rewrite log: 06_functional_decomposition.md

Agent P1a, 29 Nov 2026. 12 changes, in document order. Apply the matching change to `fr/chapters/06_functional_decomposition.md`. Each entry quotes the whole sentence (or list item / table row) that changed.

### 6.2 Mission-type-specific function trees
- BEFORE: The universal functions remain the same; it is the mission-specific branch that differentiates.
- AFTER: The universal functions remain the same, and the differences lie in the mission-specific branch.

### 6.2.1 Earth observation (optical/SAR)
- BEFORE: **Real example — Planet SuperDove:** F-001 decomposes into 8-band frame acquisition, on-board storage and compression, and X-band downlink, with radiometric correction done on the ground.
- AFTER: **Real example (Planet SuperDove):** F-001 decomposes into 8-band frame acquisition, on-board storage and compression, and X-band downlink, with radiometric correction done on the ground.

### 6.2.2 Communications relay (store-and-forward or bent-pipe)
- BEFORE: **Real example — Astrocast (IoT):** F-001 decomposes into L-band receive (from IoT devices), on-board store-and-forward, and downlink to gateway ground stations.
- AFTER: **Real example (Astrocast, IoT):** F-001 decomposes into L-band receive (from IoT devices), on-board store-and-forward, and downlink to gateway ground stations.

### 6.3.2 Multi-allocation and interface identification
- BEFORE: **Example — "Downlink data to ground station":**
- AFTER: **Example ("Downlink data to ground station"):**

### 6.3.2 Multi-allocation and interface identification
- BEFORE: **Think about it.** For each multi-allocated function in a design, where should the system boundary be drawn? Who "owns" the function, and who is a "contributor"? The answer determines who writes the interface requirement — and who is accountable when the interface fails at integration.
- AFTER: Every multi-allocated function in a design raises the question of where the system boundary is drawn: who "owns" the function and who is a "contributor". The answer determines who writes the interface requirement and who is accountable when the interface fails at integration.

### 6.3.3 Derived requirements from functions
- BEFORE: Each allocated function generates **derived requirements** — requirements not explicitly stated by stakeholders but necessary for the function to work:
- AFTER: Each allocated function generates **derived requirements**: requirements that no stakeholder stated explicitly and that the function needs in order to work:

### 6.4 Performance criteria and coverage analysis
- BEFORE: Each leaf function (a function with no sub-functions) must have **performance criteria** — quantitative thresholds that define "how well" the function must be performed:
- AFTER: Each leaf function (a function with no sub-functions) must have **performance criteria**, quantitative thresholds that define "how well" the function must be performed:

### 6.4.1 Coverage analysis
- BEFORE: If it does not, there is a **coverage gap** — the function is defined but has no verification path.
- AFTER: If it does not, there is a **coverage gap**: the function is defined but has no verification path.

### 6.4.1 Coverage analysis
- BEFORE: - **Gap:** no requirement is linked — a coverage gap has been detected
- AFTER: - **Gap:** no requirement is linked, so a coverage gap has been detected

### 6.5 Worked example: 3U EO CubeSat function tree
- BEFORE: There is no "point" function at all — which is why, in Chapter 10, UniSat-1 needs no active attitude control.
- AFTER: There is no "point" function at all, and for that reason UniSat-1 needs no active attitude control in Chapter 10.

### Summary
- BEFORE: | Universal functions | Power, thermal, launch survival, TTC, disposal — every spacecraft needs all five |
- AFTER: | Universal functions | Power, thermal, launch survival, TTC, disposal; every spacecraft needs all five |

### Summary
- BEFORE: | Coverage analysis | Every leaf function must trace to at least one requirement — no gaps allowed |
- AFTER: | Coverage analysis | Every leaf function must trace to at least one requirement; no gaps allowed |

