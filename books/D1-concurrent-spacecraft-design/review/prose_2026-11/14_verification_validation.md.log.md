# Prose rewrite log: 14_verification_validation.md (P1c, 2026-11-29)

Changes in document order. BEFORE is the original English; AFTER is the rewritten English. Each entry gives the whole sentence(s) affected; list items and short lines are given whole. Section labels of the form "A > B" give the H2 and H3 headings.

### Learning objectives
- BEFORE: Assign an appropriate verification method — analysis, test, inspection, review of design or demonstration, ATIR(D) — to each requirement using a decision logic
- AFTER: Assign an appropriate ATIR(D) verification method (analysis, test, inspection, review of design or demonstration) to each requirement using a decision logic

### 14.1 Verification versus validation: precise definitions > 14.1.2 Example
- BEFORE: This is why the stakeholder analysis and the MoE/MoP/TPM hierarchy of Chapter 4 matter: validation is only as good as the needs that were captured at the start.*
- AFTER: The stakeholder analysis and the MoE/MoP/TPM hierarchy of Chapter 4 exist to capture those needs at the start, and validation can be no better than what they captured.*

### 14.2 The ATIR(D) verification methods in detail
- BEFORE: ECSS-E-ST-10-02C Rev. 1 §5.2.2.1 defines four verification methods — **test, analysis, review of design and inspection** — and NASA practice adds **demonstration** as a fifth.
- AFTER: ECSS-E-ST-10-02C Rev. 1 §5.2.2.1 defines four verification methods (**test, analysis, review of design and inspection**), and NASA practice adds **demonstration** as a fifth.

### 14.2 The ATIR(D) verification methods in detail > 14.2.1 Analysis (A)
- BEFORE: > **Margin of safety (structural)** — the canonical form is Chapter 12 §12.1.6:
- AFTER: > **Margin of safety (structural)**, in the canonical form of Chapter 12 §12.1.6:

### 14.2 The ATIR(D) verification methods in detail > 14.2.1 Analysis (A)
- BEFORE: An analysis report that verifies a structural requirement reports the MoS for every load case, not just the worst.
- AFTER: An analysis report that verifies a structural requirement reports the MoS for every load case; the worst case alone is not enough.

### 14.2 The ATIR(D) verification methods in detail > 14.2.2 Test (T)
- BEFORE: - Performance must be measured, not just observed
- AFTER: - Performance must be measured quantitatively; observation alone is not enough

### 14.2 The ATIR(D) verification methods in detail > 14.2.2 Test (T)
- BEFORE: **Rationale:** Qualification duration is longer and more stressful — this is acceptable for a dedicated qualification model that will not fly.
- AFTER: **Rationale:** Qualification duration is longer and more stressful, which is acceptable for a dedicated qualification model that will not fly.

### 14.2 The ATIR(D) verification methods in detail > 14.2.4 Review of design (R)
- BEFORE: **Definition:** Verification by examination of design documentation — drawings, schematics, software design, analyses already performed, process records — to confirm that the design as documented satisfies the requirement.
- AFTER: **Definition:** Verification by examination of design documentation (drawings, schematics, software design, analyses already performed, process records) to confirm that the design as documented satisfies the requirement.

### 14.3 Environmental test programme > 14.3.2 Sine vibration test levels
- BEFORE: > **Why there is no displacement band — the crossover frequency:**
- AFTER: > **The crossover frequency, and why there is no displacement band:**

### 14.4 Compliance verification matrix construction > 14.4.3 Multiple methods
- BEFORE: | Structural survival under launch loads | FEA with positive MoS | Vibration test — no damage |
- AFTER: | Structural survival under launch loads | FEA with positive MoS | Vibration test, no damage |

### 14.5 Returning to UniSat-1: a verification matrix
- BEFORE: Two features of this table are worth noting. First, the only requirements that need the environmental facilities of §14.3 are US-STR-002 and US-THM-001 — a single vibration and TVAC campaign of about two weeks verifies both, which is why those tests dominate the schedule and cost of a small mission's verification. Second, the two "make" items of Chapter 13 §13.6 (the OBC and the magnetometer board) carry the unit-level test and the fault-injection demonstration; the TRL risk identified there is retired by evidence here.
- AFTER: In this table, the only requirements that need the environmental facilities of §14.3 are US-STR-002 and US-THM-001. A single vibration and TVAC campaign of about two weeks verifies both, and those two tests dominate the schedule and cost of a small mission's verification. The two "make" items of Chapter 13 §13.6 (the OBC and the magnetometer board) carry the unit-level test and the fault-injection demonstration; the TRL risk identified there is retired by evidence here.
