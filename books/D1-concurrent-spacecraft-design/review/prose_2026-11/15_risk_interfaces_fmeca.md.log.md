# Prose rewrite log: 15_risk_interfaces_fmeca.md (P1c, 2026-11-29)

Changes in document order. BEFORE is the original English; AFTER is the rewritten English. Each entry gives the whole sentence(s) affected; list items and short lines are given whole. Section labels of the form "A > B" give the H2 and H3 headings.

### Learning objectives
- BEFORE: Vendor products named in this chapter are representative examples, not endorsements.
- AFTER: Vendor products named in this chapter are representative examples, and naming one does not endorse it.

### 15.1 Risk management process > 15.1.1 The four-step process
- BEFORE: **Identify** — What can go wrong?
- AFTER: **Identify.** What can go wrong?

### 15.1 Risk management process > 15.1.1 The four-step process
- BEFORE: **Assess** — How likely is it?
- AFTER: **Assess.** How likely is it?

### 15.1 Risk management process > 15.1.1 The four-step process
- BEFORE: **Mitigate** — What can we do to reduce the likelihood or the consequence?
- AFTER: **Mitigate.** What can we do to reduce the likelihood or the consequence?

### 15.1 Risk management process > 15.1.1 The four-step process
- BEFORE: **Monitor** — Is the risk increasing, decreasing or stable?
- AFTER: **Monitor.** Is the risk increasing, decreasing or stable?

### 15.3 Interfaces as a source of risk
- BEFORE: What this section adds is the link from the interface register to the risk register.
- AFTER: This section adds the link from the interface register to the risk register.

### 15.3 Interfaces as a source of risk
- BEFORE: Every off-diagonal cell of the N² matrix is a place where two subsystems — and usually two engineers, and often two suppliers — must agree.
- AFTER: Every off-diagonal cell of the N² matrix is a place where two subsystems (and usually two engineers, and often two suppliers) must agree.

### 15.3 Interfaces as a source of risk
- BEFORE: **Undocumented interfaces.** A cell that the N² matrix shows as active but for which no interface requirement or ICD entry exists is a risk in its own right, typically $L$ = 3, $C$ = 3 ("significant performance loss; mission degraded") — the classic case is the R-type coupling between the transmitter and the payload receiver, which no supplier datasheet covers.
- AFTER: **Undocumented interfaces.** A cell that the N² matrix shows as active but for which no interface requirement or ICD entry exists is a risk in its own right, typically $L$ = 3, $C$ = 3 ("significant performance loss; mission degraded"); the classic case is the R-type coupling between the transmitter and the payload receiver, which no supplier datasheet covers.

### 15.3 Interfaces as a source of risk
- BEFORE: **Interface-driven failure modes.** The FMECA of §15.4 asks, for each item, "what happens at the boundary?" — a connector that unmates under vibration (M), a bus that is pulled low by one failed device (D), a radiator face that is shadowed by a deployed panel (T). Each of these is tagged with its letter code so that the owner of the interface, not just the owner of the item, sees it.
- AFTER: **Interface-driven failure modes.** The FMECA of §15.4 asks, for each item, what happens at the boundary: a connector that unmates under vibration (M), a bus that is pulled low by one failed device (D), a radiator face that is shadowed by a deployed panel (T). Each of these is tagged with its letter code so that the owner of the interface sees it as well as the owner of the item.

### 15.4 FMEA/FMECA > 15.4.3 Criticality categories
- BEFORE: Where a numerical ranking is wanted — in automotive and some commercial space practice — the **risk priority number** is used:
- AFTER: Where a numerical ranking is wanted, as in automotive and some commercial space practice, the **risk priority number** is used:

### 15.4 FMEA/FMECA > 15.4.5 Key equations: reliability
- BEFORE: > **Parallel reliability (at least one must work — redundancy):**
- AFTER: > **Parallel reliability (redundancy: at least one must work):**

### 15.4 FMEA/FMECA > 15.4.6 Worked example: reaction-wheel redundancy
- BEFORE: *Configuration A — 3 wheels (no redundancy):*
- AFTER: *Configuration A (3 wheels, no redundancy):*

### 15.4 FMEA/FMECA > 15.4.6 Worked example: reaction-wheel redundancy
- BEFORE: *Configuration B — 4 wheels in 3-of-4 redundancy (1 spare), using the $k$-of-$n$ formula:*
- AFTER: *Configuration B (4 wheels in 3-of-4 redundancy, 1 spare), using the $k$-of-$n$ formula:*

### 15.4 FMEA/FMECA > 15.4.6 Worked example: reaction-wheel redundancy
- BEFORE: *Adding one spare wheel improves the reliability from 0.941 to 0.998 — a significant improvement for a modest mass and cost increase.
- AFTER: *Adding one spare wheel raises the reliability from 0.941 to 0.998 for a modest increase in mass and cost.

### 15.4 FMEA/FMECA > 15.4.7 Real mission example: Hitomi (ASTRO-H)
- BEFORE: When wheel momentum reached its limit, safe mode switched to thrusters — but a thruster-control parameter set uploaded weeks earlier contained sign errors and had never been checked on a simulator, so the firings accelerated the spin
- AFTER: When wheel momentum reached its limit, safe mode switched to thrusters, but a thruster-control parameter set uploaded weeks earlier contained sign errors and had never been checked on a simulator, so the firings accelerated the spin

### 15.4 FMEA/FMECA > 15.4.7 Real mission example: Hitomi (ASTRO-H)
- BEFORE: *Lesson: FMECA must consider cascading failures and common-cause failures, not just single-component failures. Software errors are failure modes too — and so are interfaces: the S-type interface between the ground-prepared thruster parameters and the on-board safe-mode controller is where the fatal step began.*
- AFTER: An FMECA has to consider cascading and common-cause failures as well as single-component failures. Software errors are failure modes too, and so are interfaces: the fatal step began at the S-type interface between the ground-prepared thruster parameters and the on-board safe-mode controller.

### 15.5 Returning to UniSat-1: risk register and single-point failures
- BEFORE: A series reliability estimate for the accepted chain — EPS 0.97, battery 0.98, transceiver 0.97 over one year — gives $R = 0.97 \times 0.98 \times 0.97 = 0.92$, which, combined with the 0.9975 of the redundant deployment, sets the mission's one-year success probability near 0.92. For a technology demonstration of about 134 kCAD that is acceptable; for the EOSat-3U mission the same calculation is what justifies the fourth reaction wheel.
- AFTER: A series reliability estimate for the accepted chain (EPS 0.97, battery 0.98, transceiver 0.97 over one year) gives $R = 0.97 \times 0.98 \times 0.97 = 0.92$, which, combined with the 0.9975 of the redundant deployment, sets the mission's one-year success probability near 0.92. For a technology demonstration of about 134 kCAD that is acceptable; for the EOSat-3U mission the same calculation justifies the fourth reaction wheel.

### 15.5 Returning to UniSat-1: risk register and single-point failures
- BEFORE: > **Think about it.** R-02 is the only risk in the register that was created by a budget, not by hardware. Which chapter's calculation would have to change for it to disappear, and what would that change cost?
- AFTER: R-02 is the only risk in the register that a budget created rather than the hardware. Making it disappear would mean changing the calculation of an earlier chapter, and it is worth working out which one, and what that change would cost.
