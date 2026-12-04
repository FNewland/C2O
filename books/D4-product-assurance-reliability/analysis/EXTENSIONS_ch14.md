# EOSAT-1 extension amendments proposed in Chapter 14

## X6 (amendment) — Software criticality categories

- **Proposed value.** Category B: FDIR engine and rule table (`subsystems/fdir.yaml`), S12 and S19 tables, safe-mode logic, **OBCP 2 safe-mode entry** and **S19 propulsion rules 8001–8006**. Category C: OBCP 1 (pass preparation), OBCP 3 (payload checkout), OBCP 4 (orbit manoeuvre), payload processing. Category D: ground tools, except tools that generate on-board data, which take the category of the data they generate.
- **Reasoning.** ECSS-Q-ST-80C Rev.2 Annex D Table D-1: software that is itself the compensating provision for a category II function is category B. OBCP 2 and rules 8001–8006 compensate for failures of the power, attitude and manoeuvre functions, which are category II (loss of mission). OBCP 4 serves a category II function with a software compensating provision (the S19 aborts, category B), so it is C. The Hitomi investigation (JAXA 2016, §5.1.4) supports the rule for data-generating tools.
- **Consistency check.** No config defines categories. OBCP contents read from `obcp/*.yaml`; rules from `monitoring/s19_rules.yaml`. Linked to finding D4-DR (Chapter 14, OBCP 2 category).
