# CHANGES — Chapter 4 (drafting pass 2026-12-01 to 2026-12-03)

- Wrote `chapters/04_mitigation_rules.md` (≈6 500 words): lineage and binding routes; measures one by one with
  clause numbers (IADC Rev. 4 and ESSB-ST-U-007 Issue 1 Rev. 0 read in full from local copies; ESA policy read in
  full); protected regions; GEO re-orbit formula and WE 4.1; Zero Debris changes; compliance-matrix method;
  WE 4.2 (Tables 4.1, 4.2); 8 problems with answers.
- Script `ch04_rules_matrix.py`; figures 4.1 (dated list of instruments), 4.2 (protected regions to scale),
  4.3 (lifetimes against limits).
- Limits of the sources: ISO 24113 (closed) and ECSS-U-AS-10C described only as summarised in O1 Ch. 19;
  NASA-STD-8719.14C used as comparator without quoting clause values; FCC and ISED content limited to what
  SOURCES.md and O1 Ch. 19 confirm. ESSB-ST-U-007 Issue 1 Rev. 1 (Oct 2025) change log still not read; clause
  numbers are Rev. 0.
- Brightness: ESSB-ST-U-007 5.6 NOTE gives a floor of 7 Vmag, so the governing target at 513 km is 7.0, not the
  6.92 of the bare formula (NUMBERS.md N-4); Chapter 11 should note this.
- ISED D19 (as read in O1): a 2026 launch would formally fall under the earlier conditions; EOSAT-1 is still
  planned against five years.
- Table 4.2 natural-decay row aligned with Chapter 5's full-cycle median (4.83 yr, model-dependent).

## Design-review finding L2-DR-03 (provisional number; editor to renumber)

Series baseline design life 3 years vs prop.yaml Δv budget sized for a 2-year active phase. With one more year
of design-case drag make-up (7.56 m/s, H5) and prop.yaml's own 5 % + 10 % margins: 72.8 m/s required vs 66.9 m/s
capability (−5.9 m/s; −7.0 m/s against the 65.8 m/s blowdown-integrated value). Closes only if the third year's
drag make-up is ≤ 2.4 m/s. Options (§4.6): two-year active phase in the mission requirements; let the orbit decay
in year 3; reduce margins with justification; more propellant (ullage-limited); extension decision at two years
with disposal reassessment. Owner: Chapter 6 / S5.
