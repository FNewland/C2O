# Prose rewrite log: 08_architecture_interfaces_budgets.md

Agent P1a, 29 Nov 2026. 12 changes, in document order. Apply the matching change to `fr/chapters/08_architecture_interfaces_budgets.md`. Each entry quotes the whole sentence (or list item / table row) that changed.

### 8.2 System architecture block diagram
- BEFORE: The system block diagram shows the internal architecture of the space segment — all subsystems and their data, power and mechanical connections.
- AFTER: The system block diagram shows the internal architecture of the space segment: all subsystems and their data, power and mechanical connections.

### 8.3 The N² interface matrix
- BEFORE: "The definition, management, and control of interfaces are crucial to successful programs or projects." The N² matrix, widely used in NASA and ESA concurrent-design practice, is the standard tool for finding every interface before it finds you.
- AFTER: "The definition, management, and control of interfaces are crucial to successful programs or projects." The N² matrix, widely used in NASA and ESA concurrent-design practice, is the standard tool for listing every interface early, before integration exposes the ones that were missed.

### 8.3.3 Interface types
- BEFORE: **Figure 8.3** — Illustrative N² interface matrix for an eight-subsystem 6U CubeSat, colour-coded by interface type (M mechanical, E electrical, T thermal, D data, R RF, O optical, S software — Table 8.2).
- AFTER: **Figure 8.3** — Illustrative N² interface matrix for an eight-subsystem 6U CubeSat, colour-coded by interface type (M mechanical, E electrical, T thermal, D data, R RF, O optical, S software; Table 8.2).

### 8.3.5 Conflict detection and resolution
- BEFORE: Many of these are mechanical checks — compare the two sides of every cell for voltage, protocol, band and location — and a concurrent-design tool with a constraint engine will flag them automatically as equipment is selected.
- AFTER: Many of these are mechanical checks (compare the two sides of every cell for voltage, protocol, band and location), and a concurrent-design tool with a constraint engine will flag them automatically as equipment is selected.

### 8.3.5 Conflict detection and resolution
- BEFORE: The selected reaction-wheel unit (a Blue Canyon Technologies RWp100 — a representative example, not an endorsement) uses RS-422.
- AFTER: The selected reaction-wheel unit (a Blue Canyon Technologies RWp100, cited as a representative example without endorsement) uses RS-422.

### 8.3.5 Conflict detection and resolution
- BEFORE: > *Severity:* Major — the design can close with option 2, but at a cost in mass, harness and reliability.
- AFTER: > *Severity:* Major. The design can close with option 2, but at a cost in mass, harness and reliability.

### 8.4.2 The ESA/ECSS margin policy — two levels
- BEFORE: > | **Mass margin** | | | **0.70 kg (11.7 %)** — Amber |
- AFTER: > | **Mass margin** | | | **0.70 kg (11.7 %)**, Amber |

### 8.5 Worked example: UniSat-1 architecture
- BEFORE: **N² matrix — drastically reduced:** For UniSat-1 the interface matrix shrinks from 28 potential pairs (8 subsystems) to just 10 pairs (5 subsystems).
- AFTER: **N² matrix, drastically reduced:** For UniSat-1 the interface matrix shrinks from 28 potential pairs (8 subsystems) to just 10 pairs (5 subsystems).

### 8.5 Worked example: UniSat-1 architecture
- BEFORE: | **Mass margin** | | | **336 g (25.3 %)** — Green |
- AFTER: | **Mass margin** | | | **336 g (25.3 %)**, Green |

### 8.5 Worked example: UniSat-1 architecture
- BEFORE: With ~2 W available from body-mounted cells, the power margin is substantial (~1.3 W, or 63 %); the 3.1 W downlink peak exceeds the array output and is carried by the battery for the few minutes of each pass. This is one of the luxuries of a simple payload on a 1U bus.
- AFTER: With ~2 W available from body-mounted cells, the power margin is substantial (~1.3 W, or 63 %), a luxury that a simple payload on a 1U bus allows; the 3.1 W downlink peak exceeds the array output and is carried by the battery for the few minutes of each pass.

### 8.5 Worked example: UniSat-1 architecture
- BEFORE: **Key architectural insight:** The UniSat-1 architecture is so simple that a small team (3–5 people) can design, build, test and operate it. This makes it ideal for a university or educational programme. The concurrent-design process still applies — but the design loops are shorter and the trade space is narrower.
- AFTER: The UniSat-1 architecture is simple enough for a small team (3–5 people) to design, build, test and operate, which makes it well suited to a university or educational programme. The concurrent-design process still applies, with shorter design loops and a narrower trade space.

### Summary
- BEFORE: | Mission segments | Space, Ground, Launch, User — each with defined interfaces |
- AFTER: | Mission segments | Space, Ground, Launch, User; each with defined interfaces |

