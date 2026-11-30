# Prose rewrite log: 01_concurrent_design.md

Agent P1a, 29 Nov 2026. 23 changes, in document order. Apply the matching change to `fr/chapters/01_concurrent_design.md`. Each entry quotes the whole sentence (or list item / table row) that changed.

### 1.1.1 The problem with sequential design
- BEFORE: - **Long iteration cycles** — months between design reviews with limited inter-discipline feedback
- AFTER: - **Long iteration cycles**: months between design reviews with limited inter-discipline feedback

### 1.1.1 The problem with sequential design
- BEFORE: - **Knowledge silos** — critical design rationale locked in individual engineers' notes
- AFTER: - **Knowledge silos**: critical design rationale locked in individual engineers' notes

### 1.1.1 The problem with sequential design
- BEFORE: - **Rework costs** — the later a mistake is found, the more it costs to put right.
- AFTER: - **Rework costs**: the later a mistake is found, the more it costs to put right.

### 1.1.1 The problem with sequential design
- BEFORE: The shorthand "1-10-100 rule" — roughly a tenfold rise at each phase boundary — is a simplified reading of that trend
- AFTER: The shorthand "1-10-100 rule" (roughly a tenfold rise at each phase boundary) is a simplified reading of that trend

### 1.1.1 The problem with sequential design
- BEFORE: The core idea: bring all disciplines together to work simultaneously on a shared parametric model, resolving conflicts in real time rather than discovering them in review.
- AFTER: Its central idea is to bring all disciplines together to work simultaneously on a shared parametric model, so that conflicts are resolved in real time instead of being discovered in review.

### 1.1.3 Key principles of concurrent design
- BEFORE: When the power engineer changes the solar array area, the structures engineer immediately sees the mass impact, and the thermal engineer sees the changed radiator view factor. This eliminates the "frozen interface document" problem.
- AFTER: When the power engineer changes the solar array area, the structures engineer immediately sees the mass impact and the thermal engineer sees the changed radiator view factor, so nobody works from a "frozen interface document".

### 1.1.3 Key principles of concurrent design
- BEFORE: Only the power engineer can modify EPS parameters; only the AOCS engineer can modify attitude control parameters. This prevents conflicting edits while maintaining concurrent access.
- AFTER: Only the power engineer can modify EPS parameters, and only the AOCS engineer can modify attitude control parameters, which prevents conflicting edits while keeping concurrent access.

### 1.1.4 Concurrent design in software
- BEFORE: **Think about it.** Concurrent design accelerates convergence, but speed has a cost. Where might a tightly coupled team converge *too* quickly — on an architecture nobody questioned, or on a budget that only closed because everyone adjusted their numbers at once? Problem 1 asks you to weigh these risks against the advantages.
- AFTER: Concurrent design accelerates convergence, but speed has a cost. A tightly coupled team can converge *too* quickly, on an architecture nobody questioned or on a budget that only closed because everyone adjusted their numbers at once. Problem 1 asks you to weigh these risks against the advantages.

### 1.2.1 Origin and purpose
- BEFORE: It is not a project schedule — it is a **logical model** showing the relationship between decomposition (breaking the problem down) and integration (building and verifying the solution).
- AFTER: It is a **logical model** of the relationship between decomposition (breaking the problem down) and integration (building and verifying the solution), and should not be read as a project schedule.

### 1.2.1 Origin and purpose
- BEFORE: The key insight is **horizontal traceability**: every element on the left side has a corresponding verification or validation activity on the right side, connected at the same level of abstraction.
- AFTER: The model rests on **horizontal traceability**: every element on the left side has a corresponding verification or validation activity on the right side, connected at the same level of abstraction.

### 1.2.4 Horizontal traceability
- BEFORE: The horizontal links in Figure 1.1 represent **horizontal traceability** — the principle that every element on the left must have a corresponding verification or validation activity on the right:
- AFTER: The horizontal links in Figure 1.1 represent **horizontal traceability**, the principle that every element on the left must have a corresponding verification or validation activity on the right:

### 1.2.4 Horizontal traceability
- BEFORE: - Each **requirement** (left) has a **verification method** (right): analysis, test, inspection or review of design, plus the demonstration that NASA practice adds — abbreviated ATIR(D) throughout this book (Chapter 14 treats the methods in detail)
- AFTER: - Each **requirement** (left) has a **verification method** (right): analysis, test, inspection or review of design, plus the demonstration that NASA practice adds, abbreviated ATIR(D) throughout this book (Chapter 14 treats the methods in detail)

### 1.2.4 Horizontal traceability
- BEFORE: **Key insight:** the V is not a timeline — it is a *correspondence map*. The left branch asks "what must be done?" at increasing levels of detail. The right branch asks "did we do it?" at corresponding levels. Each horizontal row is a matched pair.
- AFTER: Read this way, the V is a *correspondence map* rather than a timeline. The left branch asks "what must be done?" at increasing levels of detail, the right branch asks "did we do it?" at the corresponding levels, and each horizontal row is a matched pair.

### 1.2.7 Iteration and the SE engine
- BEFORE: Real design iterates — requirements change as design constraints are discovered, and design parameters feed back to refine requirements.
- AFTER: Real design iterates: requirements change as design constraints are discovered, and design parameters feed back to refine requirements.

### 1.3.1 Overview
- BEFORE: These processes are not sequential — they execute concurrently and iteratively, which is precisely what a CDF facilitates.
- AFTER: These processes run concurrently and iteratively, which is the way of working a CDF is set up to support.

### 1.3.5 Recursion across the system hierarchy
- BEFORE: In a CDF environment, multiple levels are often worked concurrently — the systems engineer manages the mission and system levels while subsystem engineers work their respective domains.
- AFTER: In a CDF environment, multiple levels are often worked concurrently: the systems engineer manages the mission and system levels while subsystem engineers work their respective domains.

### 1.4.2 Phase details
- BEFORE: They are distinct from technical reviews — KDPs are management decisions informed by technical review outcomes.
- AFTER: They are distinct from technical reviews: a KDP is a management decision informed by the outcomes of the technical reviews.

### 1.5.1 Position overview
- BEFORE: Part IV gives a full briefing for each position — the decisions it owns, the equations it uses and the pitfalls it should watch for.
- AFTER: Part IV gives a full briefing for each position: the decisions it owns, the equations it uses and the pitfalls it should watch for.

### 1.6 Working the lifecycle in a concurrent-design study
- BEFORE: A typical Phase 0/A study takes the mission from a stated need to a converged concept with closed mass, power, link and cost budgets — the evidence required at MCR and SRR in Table 1.3 — and a well-run Phase B study carries the same model forward to the PDR evidence.
- AFTER: A typical Phase 0/A study takes the mission from a stated need to a converged concept with closed mass, power, link and cost budgets (the evidence required at MCR and SRR in Table 1.3), and a well-run Phase B study carries the same model forward to the PDR evidence.

### 1.6 Working the lifecycle in a concurrent-design study
- BEFORE: - **Chapters 9–12** size the subsystems — power and thermal, attitude control, communications, and structures, propulsion and data handling.
- AFTER: - **Chapters 9–12** size the subsystems: power and thermal, attitude control, communications, and structures, propulsion and data handling.

### 1.7 The running examples
- BEFORE: The primary example is a **3U Earth-observation (EO) CubeSat** — a multispectral imager for agricultural monitoring, sized in detail from Chapter 4 onwards.
- AFTER: The primary example is a **3U Earth-observation (EO) CubeSat** carrying a multispectral imager for agricultural monitoring, sized in detail from Chapter 4 onwards.

### 1.7 The running examples
- BEFORE: **UniSat-1**, a 1U CubeSat technology demonstrator designed by a university team. This is the simplest realistic spacecraft design.
- AFTER: **UniSat-1**, a 1U CubeSat technology demonstrator designed by a university team and about the simplest spacecraft design that is still realistic.

### 1.7 The running examples
- BEFORE: CDS Rev 14 allows up to 2.00 kg, but many deployers limit a 1U to 1.33 kg — see Chapter 12) is the smallest standard CubeSat and the entry point for many university and educational missions. It forces extreme design discipline — every gram, every milliwatt, and every cubic centimetre matters.
- AFTER: CDS Rev 14 allows up to 2.00 kg, but many deployers limit a 1U to 1.33 kg; see Chapter 12) is the smallest standard CubeSat and the entry point for many university and educational missions. It forces strict design discipline, since the whole spacecraft must fit within 1.33 kg, about 2 W orbit average and just over a litre of volume.

