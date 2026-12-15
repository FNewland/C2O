# Appendix C — Margin Tracker: User Guide and Validation Cases

This appendix specifies the margin-tracking function of the series' systems engineering tool and the validation cases it must reproduce. TOOLS.md of this volume proposed it as a separate tool, `margintrack`; the C2O tool map of the series places it inside `se_trace` (tool T1), next to the requirements functions of Appendix B, and the shared core package `c2o_core` carries the margin helpers it uses (`margin_vs_allocation`, `margin_pct`, `MarginPolicy`). The tracker was built in December 2026 as part of `tools/se_trace`, after this appendix was written as its specification. Chapters 7 and 8 compute every budget and margin with the volume's analysis scripts, which the tool's tests must reproduce; the tool's `README.md` governs the command line where it differs from section C.4.

## C.1 Purpose

The margin tracker holds a project's technical budgets (mass, power, ΔV, data, link, pointing) as snapshots per phase, with each item's current best estimate and maturity category; applies a margin policy chosen by name; reports the margin against the allocation in the layout of the ECSS-E-ST-10C technical budget DRD (Annex I); and plots each budget's margin history against the policy envelope, the "margin burn-down" a review board reads (Chapter 7).

## C.2 Definitions

For an item $i$ with current best estimate $\mathrm{CBE}_i$ and maturity margin $c_i$ (by category), the maximum expected value is

$$\mathrm{MEV}_i = \mathrm{CBE}_i\,(1 + c_i)$$

The system total adds a system margin $s$ (by phase) to the sum of the MEVs, and for a wet-mass budget the propellant with its residual $r$:

$$M_{tot} = (1 + s)\sum_i \mathrm{MEV}_i + m_p\,(1 + r)$$

The margin against an allocation $A$ is

$$\mathrm{margin} = \frac{A - M_{tot}}{A}$$

and the allocation needed for zero margin is $M_{tot}$ itself. For capability budgets (power, ΔV) the margin is stated against the capability, $(C - D)/C$, or over the demand, $(C - D)/D$, and the tool states which. The equations follow Chapter 7, ECSS-E-ST-10C Rev.1 Annex I and ESA's margin philosophy for science assessment studies [ECSS-E-ST-10] [ESA-MARGIN].

## C.3 Inputs

```yaml
schema: c2o.se_trace.budget/1
budget: mass
phase: B                         # A | B | C | D
review: PDR
allocation: {value: 12.00, unit: kg, source: "CDS Rev 14.1 Table 1 (SR-MASS-001)"}
policy: d1_table_8_4             # named policy file
items:
  - {name: primary structure,  cbe: {eosat1: tcs.yaml#network.nodes.structure.mass}, category: C}
  - {name: deployable wings,   cbe: {eosat1: tcs.yaml#network.nodes.wings.mass},     category: A}
  - {name: unallocated (X-01), cbe: 1.10, category: D}
propellant: {value: {eosat1: prop.yaml#propellant_mass_kg}, residual: 0.02}
```

Policy files carry their own source per row, as `c2o_core.margins.MarginPolicy` requires:

```yaml
schema: c2o.margin_policy/1
name: d1_table_8_4
source: "D1 Table 8.4 (ESA SRE-PA/2011.097 maturity categories; system margin by phase)"
budgets:
  mass:
    contingency: {A: 0.05, B: 0.05, C: 0.10, D: 0.20}
    system_margin: {A: 0.20, B: 0.10, C: 0.05, D: 0.00}
```

## C.4 Command line (proposed)

```
c2o-se_trace margins  --input budgets/ --policy policies/d1_table_8_4.yaml --format md
c2o-se_trace history  --input budgets/ --budget mass --plot
c2o-se_trace margins  --input budgets/ --policy policies/esa_sre_pa.yaml --budget dv
```

## C.5 Validation cases

**Table C.1** — Validation cases for the margin tracker, with the script that produces the expected result today.

| Case | Inputs | Expected result | Produced today by |
|---|---|---|---|
| C-1 EOSAT-1 mass, Phase A (SRR) | tcs.yaml nodes, X-01, X-03 categories, D1 Table 8.4, CDS 12.00 kg | wet 16.29 kg; margin −35.7 % | `analysis/00_baseline_check.py` (H1); `analysis/ch07_margins.py` (7A) |
| C-2 EOSAT-1 mass, Phase B (PDR) | as C-1, 10 % system margin | wet 14.96 kg; margin −24.7 %; allocation for zero margin 14.96 kg | as C-1 |
| C-3 EOSAT-1 mass, Phase C (CDR) | as C-1, Phase C categories, 5 % | wet 14.09 kg; margin −17.4 % | as C-1 |
| C-4 EOSAT-1 mass, Phase D (measured) | 12.00 kg dry, 0 % system, 2 % residual | wet 12.39 kg; margin −3.2 % | as C-1 |
| C-5 Equipment allowance, Phase A/B | as C-1 | 10.4 % over CBE; bounded by all-A (5 %) and all-D (20 %) | `analysis/00_baseline_check.py` (H1) |
| C-6 EOSAT-1 power at EOL, worst beta | generation 45.1 W, nominal-imaging load 26.5 W | 41.2 % against capability; 70.2 % over load; above GSFC-STD-1000 thresholds at every phase | `analysis/00_baseline_check.py` (H2); `sim/tools/power_budget.py` |
| C-7 EOSAT-1 ΔV, EOSAT-1 rule | capability 354.3 m/s; 40.20 m/s calculated, 16.73 m/s maintenance | required 65.75 m/s; margin +288.6 m/s | `analysis/00_baseline_check.py` (H3); `analysis/ch07_margins.py` (7C) |
| C-8 EOSAT-1 ΔV, ESA rule | as C-7, 5 % on calculated, 100 % on maintenance | required 75.67 m/s; margin +278.7 m/s | as C-7 |
| C-9 D1 EOSat-3U Phase A mass | D1 §8.4.2 inputs | CBE 3.68 kg → 5.30 kg; margin 11.7 % against 6.00 kg | D1 §8.4.2 (published result) |
| C-10 D1 UniSat-1 Phase A mass | D1 §8.4.2 inputs | margin 25.3 % | D1 §8.4.2 (published result) |
| C-11 Reserve rule at ELR | Chapter 14 inputs | 333.0 m/s at ELR; 40 m/s reserve met to 20.4 × design drag | `analysis/ch14_operations_eol.py` (14B) |

*[Source: the scripts named in the table; NUMBERS.md H1–H3; D1 §8.4.2]*

Cases C-7 and C-8 are the pair that gives the margin tracker its reason to take the policy as an input. With the former monopropellant module they gave +2.8 and −7.2 m/s: the same ΔV budget closed under the spacecraft's own rule and failed under ESA's assessment-study rule, and a review board needed to see both. With the iodine thruster both close by a wide margin, and case C-11 shows the limit of a ΔV-only tracker: the binding reserve at the ELR is the 500 thruster starts, met only to 1.38 times design drag (Chapter 14), and the tracker has no start budget yet.

## C.6 Limits

The tracker computes what its inputs and its policy imply. It does not decide the maturity category of an item (Chapter 7 and X-03 argue those), it does not know that a capability has been computed with an optimistic model (the iodine capability assumes a constant specific impulse and leaves out the iodine lost on each start and while the reservoir cools, 213 mg per arc in all in the simulator), and it cannot tell an allocation agreed with a launch provider from one assumed by the team. Each input therefore carries its source, and the tracker prints the sources in its report.
