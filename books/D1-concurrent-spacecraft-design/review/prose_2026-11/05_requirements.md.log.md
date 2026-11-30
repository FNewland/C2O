# Prose rewrite log: 05_requirements.md

Agent P1a, 29 Nov 2026. 22 changes, in document order. Apply the matching change to `fr/chapters/05_requirements.md`. Each entry quotes the whole sentence (or list item / table row) that changed.

### Learning objectives
- BEFORE: 2. Write requirements that satisfy the SMART criteria and express WHAT, not HOW
- AFTER: 2. Write requirements that satisfy the SMART criteria and state WHAT is needed without prescribing HOW

### 5.1 Requirements on the System-V
- BEFORE: The left branch decomposes stakeholder needs into mission, system and subsystem requirements at increasing levels of detail; the right branch integrates and verifies at the corresponding levels, so that every horizontal row of the V is a matched pair — a requirement and the test or analysis campaign that confirms it.
- AFTER: The left branch decomposes stakeholder needs into mission, system and subsystem requirements at increasing levels of detail; the right branch integrates and verifies at the corresponding levels, so that every horizontal row of the V is a matched pair: a requirement and the test or analysis campaign that confirms it.

### 5.2.3 Requirements versus design choices
- BEFORE: **Key principle:** Requirements constrain the solution space without specifying the solution. This preserves design freedom for the trade studies of Chapter 4 and the architecture decisions of Chapter 8.
- AFTER: Requirements constrain the solution space without specifying the solution, which preserves design freedom for the trade studies of Chapter 4 and the architecture decisions of Chapter 8.

### 5.3.1 NASA SEH Appendix C: full quality checklist
- BEFORE: 1. **Single requirement per statement** — no compound "and" requirements
- AFTER: 1. **Single requirement per statement**: no compound "and" requirements

### 5.3.1 NASA SEH Appendix C: full quality checklist
- BEFORE: 2. **Positive form** — state what the system SHALL DO, not what it shall NOT do
- AFTER: 2. **Positive form**: state what the system SHALL DO rather than what it shall NOT do

### 5.3.1 NASA SEH Appendix C: full quality checklist
- BEFORE: 3. **Active voice** — "The system shall…" not "It is required that…"
- AFTER: 3. **Active voice**: "The system shall…" rather than "It is required that…"

### 5.3.1 NASA SEH Appendix C: full quality checklist
- BEFORE: 4. **No implementation** — avoid naming specific hardware, software, or methods
- AFTER: 4. **No implementation**: avoid naming specific hardware, software, or methods

### 5.3.1 NASA SEH Appendix C: full quality checklist
- BEFORE: 5. **Verifiable** — must be provable by analysis, test, inspection, review of design or demonstration
- AFTER: 5. **Verifiable**: must be provable by analysis, test, inspection, review of design or demonstration

### 5.3.1 NASA SEH Appendix C: full quality checklist
- BEFORE: 6. **Minimise TBDs** — give every threshold a value; where it is not yet known, use a best estimate marked TBR (to be reviewed) rather than TBD
- AFTER: 6. **Minimise TBDs**: give every threshold a value; where it is not yet known, use a best estimate marked TBR (to be reviewed) rather than TBD

### 5.3.1 NASA SEH Appendix C: full quality checklist
- BEFORE: 7. **Consistent** — no contradictions with other requirements in the set
- AFTER: 7. **Consistent**: no contradictions with other requirements in the set

### 5.3.1 NASA SEH Appendix C: full quality checklist
- BEFORE: 8. **Bounded** — tolerance or range specified where appropriate
- AFTER: 8. **Bounded**: tolerance or range specified where appropriate

### 5.3.2 Common anti-patterns
- BEFORE: This is acceptable because bus voltage is a negotiated interface agreement, not a unilateral design choice.
- AFTER: This is acceptable because the bus voltage is negotiated between the two sides of the interface, whereas a design choice is made by one party alone.

### 5.4.3 Traceability rules
- BEFORE: There are no equations in requirements engineering per se, but one relationship governs traceability completeness — the same metric introduced as $T_c$ in Chapter 1 §1.2.4:
- AFTER: There are no equations in requirements engineering per se, but one relationship governs traceability completeness, and it is the same metric introduced as $T_c$ in Chapter 1 §1.2.4:

### 5.4.3 Traceability rules
- BEFORE: Target: 100 % coverage — every requirement must have at least one assigned verification method and one parent traceability link.
- AFTER: The target is 100 % coverage: every requirement must have at least one assigned verification method and one parent traceability link.

### 5.4.4 Splitting compound requirements
- BEFORE: **Rationale:** Each split requirement can be verified independently. If GSD passes but revisit fails, the team knows exactly what to fix without ambiguity.
- AFTER: Each split requirement can be verified independently, so if GSD passes but revisit fails, the team knows without ambiguity what to fix.

### 5.5 Verification methods — ATIR(D)
- BEFORE: ECSS-E-ST-10-02C §5.2.2.1 defines four methods — analysis, test, inspection and review of design — and counts demonstration as part of test, while NASA practice lists demonstration as a separate method; this book abbreviates the set as ATIR(D).
- AFTER: ECSS-E-ST-10-02C §5.2.2.1 defines four methods (analysis, test, inspection and review of design) and counts demonstration as part of test, while NASA practice lists demonstration as a separate method; this book abbreviates the set as ATIR(D).

### 5.5.1 Verification method selection guide
- BEFORE: | Data latency ≤ 24 h | **D** (end-to-end ops exercise) | Pipeline is procedural — demonstrate it works |
- AFTER: | Data latency ≤ 24 h | **D** (end-to-end ops exercise) | Pipeline is procedural; demonstrate it works |

### 5.6.2 Returning to UniSat-1
- BEFORE: > **Key difference from 3U:** The 1U requirement set is much smaller (~15–20 requirements vs ~40–60 for a 3U EO mission). There are no pointing requirements, no imaging requirements, and no propulsion requirements. This makes the verification campaign significantly simpler and cheaper.
- AFTER: > **Key difference from 3U:** The 1U requirement set is much smaller (~15–20 requirements vs ~40–60 for a 3U EO mission). It contains no pointing, imaging or propulsion requirements, so the verification campaign is much simpler and cheaper.

### Summary
- BEFORE: | ATIR(D) | Analysis, Test, Inspection, Review of design (+ Demonstration) — assigned per requirement per phase |
- AFTER: | ATIR(D) | Analysis, Test, Inspection, Review of design (+ Demonstration), assigned per requirement per phase |

### Problems
- BEFORE: 1. **WHAT, not HOW.** Each of the following statements prescribes an implementation.
- AFTER: 1. **WHAT before HOW.** Each of the following statements prescribes an implementation.

### Problems
- BEFORE: **Verification assignment.** For a 3U EO CubeSat with a 90 mm aperture multispectral imager and an S-band downlink, write five requirements — one at mission level, two at system level and two at subsystem level — and assign to each a verification method (A, T, I, R or D) and a target phase (B, C, D or E).
- AFTER: **Verification assignment.** For a 3U EO CubeSat with a 90 mm aperture multispectral imager and an S-band downlink, write five requirements (one at mission level, two at system level and two at subsystem level) and assign to each a verification method (A, T, I, R or D) and a target phase (B, C, D or E).

### Problems
- BEFORE: Write two further interface requirements for the 3U EO CubeSat — one data interface between payload and OBC and one mechanical interface between the spacecraft and its deployer — and identify which positions in Table 1.4 must agree each one.
- AFTER: Write two further interface requirements for the 3U EO CubeSat (one data interface between payload and OBC and one mechanical interface between the spacecraft and its deployer), and identify which positions in Table 1.4 must agree each one.

