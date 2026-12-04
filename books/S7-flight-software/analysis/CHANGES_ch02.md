# S7 Chapter 2 — changes log

## 2026-12-01 — first draft

Written: `chapters/02_software_engineering.md` (about 5 900 words); `analysis/ch02_criticality.py` and JSON;
`analysis/NUMBERS_ch02.md`; figures `fig_s7_02_1_vmodel`, `fig_s7_02_2_class_map`, `fig_s7_02_3_cm`.

Worked examples: 2.1 criticality classification (16 components: 9 B, 6 C, 1 D; every safe-mode-chain component B; adds
AOCS control law and EPS load shed to the E-4 category B list, with reasons); 2.2 tailored review plan (four merged review
pairs, entry products per review); 2.3 reuse assessment of RTEMS and cFS against the ECSS-Q-HB-80-01A question groups.

Plan deviations: the plan listed no analysis script for Ch. 2; `ch02_criticality.py` was added so the counts drawn from
`fault_propagation.yaml`, OBCP 2 and `s19_rules.yaml` are scripted. E-4 is extended in the text (AOCS control law, EPS load
shed in category B); the editor should reflect this in EOSAT1_EXTENSIONS.md E-4 if accepted. The point that the absence of
memory partitioning pulls category C code to category B rules is raised as an open question for Ch. 4/14, not as a finding.
ECSS-Q-ST-80C coverage percentages per category are deliberately not stated (left to Ch. 15, which should quote them from
the standard after reading it).

Sources: no new references added; every citation is a key already in SOURCES.md. Re-checked on 2026-12-01 by direct fetch: NPR-7150 Appendix D (class titles; Class C examples include 'CubeSat mission software; SmallSat mission software') and FPRIME-UM (standard Svc component list, including CCSDS TcDeframer/TmFramer, SpacePacketFramer, CfdpManager and SDLS components). No new EOSAT-1 extensions; assumptions are labelled in NUMBERS_chNN.md. Not edited: PLAN.md, SOURCES.md, NUMBERS.md, EOSAT1_EXTENSIONS.md (outside this pass's file list); sim/ untouched. Style pass: books/kit/style/ai_tells_scan.py over chapters 1-4 reports zero hits in categories A-I and K; the single J hit is the word 'robust' inside a deliberately vague example requirement (Problem 1.2c). Prose em dashes outside the mandated heading and caption formats: none.
