# EOSAT-1 debris-mitigation compliance evidence (ISED, ESA, IADC, FCC)

*Method status: evidence table: limits come from rule files with clause and status; a verdict is only as good as its evidence row.*

**Evidence table**

| Rule | Clause | Requirement | Limit | Value | Statistic | Method | Imported result | Verdict | Source status |
|---|---|---|---|---|---|---|---|---|---|
| ISED-D10 | D10 | De-orbit as soon as practicable and no later than five years after the end of operational life | <= 5 yr | 5.19 yr | worst case (forecast weak (cycle 25/26)) | lifetime case, orbit disposal (activity cases and solar-cycle ensemble) | - | FAIL | V |
| ISED-D11 | D11 | Probability of successful post-mission disposal at least 0.90 (0.99 encouraged) | >= 0.9 | 0.92 | value | declared: books/L2 EOSAT1_EXTENSIONS X-6 [EXTENSION], pending D4 FMECA | - | pass | V |
| ISED-D6-L | D6 | Probability of collision with large objects (10 cm and above) over the operational life below 0.001 | < 0.001 | 5.13e-05 | value | flux x area x time, phase operations catalogued 10 cm | - | pass | V |
| ISED-D6-S | D6 | Probability of collision with small debris (below 10 cm) over the operational life below 0.01 | < 0.01 | 0.000178 | value | flux x area x time, phase operations 1 cm | - | pass | V |
| ISED-D9 | D9 | Smallest dimension of a LEO satellite 10 cm or larger (trackability) | >= 10 cm | 10 cm | value | declared: geometry.yaml bus.size_m (0.100 m) | - | pass | V |
| ISED-D15 | D15 | Capability to perform collision-avoidance manoeuvres when the apogee is above 600 km | == yes | - | worst case | apogee = 513 km, not > 600 km | - | not applicable | V |
| ESA-5.4.2.3a1 | ESSB-ST-U-007 5.4.2.3 a.1; 6.2 f-g | Orbital lifetime after end of life below 5 years, median of a probabilistic assessment over a solar cycle | < 5 yr | 1.63 yr | median (p50) | lifetime case, orbit disposal (activity cases and solar-cycle ensemble) | - | pass | V |
| ESA-5.4.2.3a2 | ESSB-ST-U-007 5.4.2.3 a.2 | Cumulative collision probability with objects larger than 1 cm after end of life below 0.001 | < 0.001 | 0.000371 | value | flux x area x time, phase post-EOL disposal solar minimum | - | pass | V |
| ESA-5.4.1.1 | ESSB-ST-U-007 5.4.1.1 | Probability of successful disposal above 0.9, impacts included, kept to end of life | > 0.9 | 0.92 | value | declared: books/L2 EOSAT1_EXTENSIONS X-6 [EXTENSION], pending D4 FMECA | - | pass | V |
| ESA-5.3.2.2 | ESSB-ST-U-007 5.3.2.2 | Probability of successful passivation at least 0.90 (0.95 when natural decay exceeds 25 years) | >= 0.9 | - | worst case | - | - | open | V |
| ESA-5.5 | ESSB-ST-U-007 5.5; ESSB-ST-U-004 | Casualty risk of an uncontrolled re-entry below 1e-4 (fragments of 15 J or more, 0.36 m2 human cross-section) | < 0.0001 | 2.66e-05 | value | casualty area 1.65 m² x population 16.1 per km² | - | pass | V |
| ESA-5.3.3.5 | ESSB-ST-U-007 5.3.3.5 | Trackable from the ground (10 cm guideline in LEO) | >= 10 cm | 10 cm | value | declared: geometry.yaml bus.size_m (0.100 m) | - | pass | V |
| ESA-5.3.3.3h | ESSB-ST-U-007 5.3.3.3 h | Collision-avoidance manoeuvre capability (within two days) when natural decay exceeds 5 years | == yes | - | worst case | lifetime_natural = 4.83 yr, not > 5 yr | - | not applicable | V |
| IADC-5.3.2-LT | 5.3.2 | LEO post-mission lifetime 25 years or less, as short as practicable | <= 25 yr | 5.19 yr | worst case (forecast weak (cycle 25/26)) | lifetime case, orbit disposal (activity cases and solar-cycle ensemble) | - | pass | V |
| IADC-5.3.2-PD | 5.3.2 | Probability of successful disposal at least 0.90 (goal 0.99) | >= 0.9 | 0.92 | value | declared: books/L2 EOSAT1_EXTENSIONS X-6 [EXTENSION], pending D4 FMECA | - | pass | V |
| IADC-5.3.2-CAS | 5.3.2 | Re-entry casualty risk 1e-4 or less (recommended) | <= 0.0001 | 2.66e-05 | value | casualty area 1.65 m² x population 16.1 per km² | - | pass | V |
| FCC-25.283e | 47 CFR 25.283(e) | Post-mission disposal within five years after the end of the mission (LEO below 2 000 km) | <= 5 yr | 5.19 yr | worst case (forecast weak (cycle 25/26)) | lifetime case, orbit disposal (activity cases and solar-cycle ensemble) | - | FAIL | V |

## Notes

- SpaceCDF assess_disposal (Phase A screening, ISED checks) is listed in the result beside this table; a licence application quotes DRAMA/OSCAR or DAS.

## Checks

- **FAIL** ISED-D10: lifetime_post_mission <= 5 yr (5.19 yr (worst))
- **pass** ISED-D11: disposal_probability >= 0.9 (0.92 (worst))
- **pass** ISED-D6-L: collision_probability_large_ops < 0.001 (5.13e-05 (worst))
- **pass** ISED-D6-S: collision_probability_small_ops < 0.01 (0.000178 (worst))
- **pass** ISED-D9: smallest_dimension >= 10 cm (10 cm (worst))
- **pass** ESA-5.4.2.3a1: lifetime_post_mission < 5 yr (1.63 yr (p50))
- **pass** ESA-5.4.2.3a2: cumulative_pc_1cm_post_eol < 0.001 (0.000371 (worst))
- **pass** ESA-5.4.1.1: disposal_probability > 0.9 (0.92 (worst))
- **pass** ESA-5.5: casualty_expectation < 0.0001 (2.66e-05 (worst))
- **pass** ESA-5.3.3.5: smallest_dimension >= 10 cm (10 cm (worst))
- **pass** IADC-5.3.2-LT: lifetime_post_mission <= 25 yr (5.19 yr (worst))
- **pass** IADC-5.3.2-PD: disposal_probability >= 0.9 (0.92 (worst))
- **pass** IADC-5.3.2-CAS: casualty_expectation <= 0.0001 (2.66e-05 (worst))
- **FAIL** FCC-25.283e: lifetime_post_mission <= 5 yr (5.19 yr (worst))
- **pass** lifetime analysis checks pass
- **pass** casualty analysis checks pass
- **pass** collision analysis checks pass

## Result

```yaml
rules:
- set: ised
  rule: ISED-D10
  clause: D10
  measure: lifetime_post_mission
  requirement: De-orbit as soon as practicable and no later than five years after
    the end of operational life
  limit: <= 5 yr
  status: V
  value: 163813797.4896
  value_text: 5.19 yr
  statistic: worst case (forecast weak (cycle 25/26))
  method: lifetime case, orbit disposal (activity cases and solar-cycle ensemble)
  verdict: FAIL
  kind: computed
  imported: []
- set: ised
  rule: ISED-D11
  clause: D11
  measure: disposal_probability
  requirement: Probability of successful post-mission disposal at least 0.90 (0.99
    encouraged)
  limit: '>= 0.9'
  status: V
  value: 0.92
  value_text: '0.92'
  statistic: value
  method: 'declared: books/L2 EOSAT1_EXTENSIONS X-6 [EXTENSION], pending D4 FMECA'
  verdict: pass
  kind: declared
  imported: []
- set: ised
  rule: ISED-D6-L
  clause: D6
  measure: collision_probability_large_ops
  requirement: Probability of collision with large objects (10 cm and above) over
    the operational life below 0.001
  limit: < 0.001
  status: V
  value: 5.130484176924387e-05
  value_text: '5.13e-05'
  statistic: value
  method: flux x area x time, phase operations catalogued 10 cm
  verdict: pass
  kind: computed
  imported: []
- set: ised
  rule: ISED-D6-S
  clause: D6
  measure: collision_probability_small_ops
  requirement: Probability of collision with small debris (below 10 cm) over the operational
    life below 0.01
  limit: < 0.01
  status: V
  value: 0.0001777839638976908
  value_text: '0.000178'
  statistic: value
  method: flux x area x time, phase operations 1 cm
  verdict: pass
  kind: computed
  imported: []
- set: ised
  rule: ISED-D9
  clause: D9
  measure: smallest_dimension
  requirement: Smallest dimension of a LEO satellite 10 cm or larger (trackability)
  limit: '>= 10 cm'
  status: V
  value: 0.1
  value_text: 10 cm
  statistic: value
  method: 'declared: geometry.yaml bus.size_m (0.100 m)'
  verdict: pass
  kind: declared
  imported: []
- set: ised
  rule: ISED-D15
  clause: D15
  measure: collision_avoidance_capability
  requirement: Capability to perform collision-avoidance manoeuvres when the apogee
    is above 600 km
  limit: == yes
  status: V
  value: null
  value_text: '-'
  statistic: worst
  method: apogee = 513 km, not > 600 km
  verdict: n/a
  imported: []
- set: esa
  rule: ESA-5.4.2.3a1
  clause: ESSB-ST-U-007 5.4.2.3 a.1; 6.2 f-g
  measure: lifetime_post_mission
  requirement: Orbital lifetime after end of life below 5 years, median of a probabilistic
    assessment over a solar cycle
  limit: < 5 yr
  status: V
  value: 51537032.136
  value_text: 1.63 yr
  statistic: p50
  method: lifetime case, orbit disposal (activity cases and solar-cycle ensemble)
  verdict: pass
  kind: computed
  imported: []
- set: esa
  rule: ESA-5.4.2.3a2
  clause: ESSB-ST-U-007 5.4.2.3 a.2
  measure: cumulative_pc_1cm_post_eol
  requirement: Cumulative collision probability with objects larger than 1 cm after
    end of life below 0.001
  limit: < 0.001
  status: V
  value: 0.00037057014298670605
  value_text: '0.000371'
  statistic: value
  method: flux x area x time, phase post-EOL disposal solar minimum
  verdict: pass
  kind: computed
  imported: []
- set: esa
  rule: ESA-5.4.1.1
  clause: ESSB-ST-U-007 5.4.1.1
  measure: disposal_probability
  requirement: Probability of successful disposal above 0.9, impacts included, kept
    to end of life
  limit: '> 0.9'
  status: V
  value: 0.92
  value_text: '0.92'
  statistic: value
  method: 'declared: books/L2 EOSAT1_EXTENSIONS X-6 [EXTENSION], pending D4 FMECA'
  verdict: pass
  kind: declared
  imported: []
- set: esa
  rule: ESA-5.3.2.2
  clause: ESSB-ST-U-007 5.3.2.2
  measure: passivation_probability
  requirement: Probability of successful passivation at least 0.90 (0.95 when natural
    decay exceeds 25 years)
  limit: '>= 0.9'
  status: V
  value: null
  value_text: '-'
  statistic: worst
  method: ''
  verdict: open
  imported: []
- set: esa
  rule: ESA-5.5
  clause: ESSB-ST-U-007 5.5; ESSB-ST-U-004
  measure: casualty_expectation
  requirement: Casualty risk of an uncontrolled re-entry below 1e-4 (fragments of
    15 J or more, 0.36 m2 human cross-section)
  limit: < 0.0001
  status: V
  value: 2.6572015548394666e-05
  value_text: '2.66e-05'
  statistic: value
  method: casualty area 1.65 m² x population 16.1 per km²
  verdict: pass
  kind: computed
  imported: []
- set: esa
  rule: ESA-5.3.3.5
  clause: ESSB-ST-U-007 5.3.3.5
  measure: smallest_dimension
  requirement: Trackable from the ground (10 cm guideline in LEO)
  limit: '>= 10 cm'
  status: V
  value: 0.1
  value_text: 10 cm
  statistic: value
  method: 'declared: geometry.yaml bus.size_m (0.100 m)'
  verdict: pass
  kind: declared
  imported: []
- set: esa
  rule: ESA-5.3.3.3h
  clause: ESSB-ST-U-007 5.3.3.3 h
  measure: collision_avoidance_capability
  requirement: Collision-avoidance manoeuvre capability (within two days) when natural
    decay exceeds 5 years
  limit: == yes
  status: V
  value: null
  value_text: '-'
  statistic: worst
  method: lifetime_natural = 4.83 yr, not > 5 yr
  verdict: n/a
  imported: []
- set: iadc
  rule: IADC-5.3.2-LT
  clause: 5.3.2
  measure: lifetime_post_mission
  requirement: LEO post-mission lifetime 25 years or less, as short as practicable
  limit: <= 25 yr
  status: V
  value: 163813797.4896
  value_text: 5.19 yr
  statistic: worst case (forecast weak (cycle 25/26))
  method: lifetime case, orbit disposal (activity cases and solar-cycle ensemble)
  verdict: pass
  kind: computed
  imported: []
- set: iadc
  rule: IADC-5.3.2-PD
  clause: 5.3.2
  measure: disposal_probability
  requirement: Probability of successful disposal at least 0.90 (goal 0.99)
  limit: '>= 0.9'
  status: V
  value: 0.92
  value_text: '0.92'
  statistic: value
  method: 'declared: books/L2 EOSAT1_EXTENSIONS X-6 [EXTENSION], pending D4 FMECA'
  verdict: pass
  kind: declared
  imported: []
- set: iadc
  rule: IADC-5.3.2-CAS
  clause: 5.3.2
  measure: casualty_expectation
  requirement: Re-entry casualty risk 1e-4 or less (recommended)
  limit: <= 0.0001
  status: V
  value: 2.6572015548394666e-05
  value_text: '2.66e-05'
  statistic: value
  method: casualty area 1.65 m² x population 16.1 per km²
  verdict: pass
  kind: computed
  imported: []
- set: fcc
  rule: FCC-25.283e
  clause: 47 CFR 25.283(e)
  measure: lifetime_post_mission
  requirement: Post-mission disposal within five years after the end of the mission
    (LEO below 2 000 km)
  limit: <= 5 yr
  status: V
  value: 163813797.4896
  value_text: 5.19 yr
  statistic: worst case (forecast weak (cycle 25/26))
  method: lifetime case, orbit disposal (activity cases and solar-cycle ensemble)
  verdict: FAIL
  kind: computed
  imported: []
rule_sets:
  ised:
    document: Innovation, Science and Economic Development Canada, Decision on Changes
      to Licensing Requirements and Conditions of Licence for Space Debris Mitigation,
      SMSE-009-26, April 2026
    url: https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486
    note: Decision number SMSE-009-26 read on the ISED page on 2026-12-04 (title,
      April 2026, decisions D4-D6, D9-D11, D15). SpaceCDF's disposal.py still flags
      the number as SMSE-009-26 or SMSE-005-26 "to be confirmed"; the page settles
      it as SMSE-009-26. Applies to NGSO licensees in LEO. The updated conditions
      apply to satellites launched two years after publication (books/L2 SOURCES.md,
      2026-12-03).
  esa:
    document: ESA, ESA Space Debris Mitigation Requirements, ESSB-ST-U-007, Issue
      1 Rev. 0, 30 October 2023; re-entry casualty per ESA Re-entry Safety Requirements,
      ESSB-ST-U-004, Issue 1 Rev. 0, 4 December 2017
    url: https://technology.esa.int/upload/media/DGHKMZ_6542582e18e33.pdf
    note: 'Clauses as read for books/L2-space-sustainability (SOURCES.md entries ESSBSTU007
      and ESSBSTU004, status V, 2026-12-01). Issue 1 Rev. 1 (23 October 2025) is listed
      by ESA but was not opened: check its change log before a filing quotes these
      clauses. The lifetime is the median (p50) of a probabilistic assessment over
      a solar cycle when e < 0.3 (6.2 f-g); the natural-decay condition of 5.3.3.3
      h is judged on the same statistic (a C2O reading).'
  iadc:
    document: Inter-Agency Space Debris Coordination Committee, IADC Space Debris
      Mitigation Guidelines, IADC-02-01 Rev. 4, January 2025 (UN document A/AC.105/C.1/2025/CRP.9)
    url: https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf
    note: Clauses as read for books/L2-space-sustainability (SOURCES.md IADC2025,
      status V, 2026-12-01). Guidelines, not law.
  fcc:
    document: Federal Communications Commission, Space Innovation; Mitigation of Orbital
      Debris in the New Space Age, Second Report and Order, FCC 22-74, adopted 29
      September 2022
    url: https://docs.fcc.gov/public/attachments/FCC-22-74A1_Rcd.pdf
    note: 47 CFR 25.283(e) and 25.114(d)(14)(vii)(D)(1) as read for books/L2-space-sustainability
      (SOURCES.md FCC2274, status V, 2026-12-01). Applies to satellites launched after
      29 September 2024 below 2 000 km.
imported: []
analyses_passed:
  lifetime: true
  casualty: true
  collision: true
summary:
  pass: 12
  FAIL: 2
  open: 1
  n/a: 2
spacecdf_assess_disposal:
  altitude_km: 513.0
  apogee_km: 513.0
  mass_kg: 12.0
  mass_basis: ''
  start_year: 2026.64
  end_of_ops_year: 2028.64
  sail: null
  area_stowed_m2: 0.07
  area_deployed_effective_m2: null
  scenarios:
  - case: no_device
    scenario: strong
    start_year: 2026.64
    area_m2: 0.07
    lifetime_years: 8.5
  - case: no_device
    scenario: nominal
    start_year: 2026.64
    area_m2: 0.07
    lifetime_years: 9.6
  - case: no_device
    scenario: weak
    start_year: 2026.64
    area_m2: 0.07
    lifetime_years: 12.2
  lifetime_with_sail_y: {}
  lifetime_without_sail_y:
    strong: 8.5
    nominal: 9.6
    weak: 12.2
  without_sail_range_y:
  - 9.6
  - 22.4
  highest_start_altitude_5y_km: {}
  disposal_reliability: null
  collision_probability_large: 7.252e-07
  collision_probability_small: 3.626e-05
  collision_probability_disposal_large: 2.25e-06
  casualty_risk: 1.0e-05
  smallest_dimension_cm: 10.0
  checks:
  - id: ISED-DM-01
    rule: Disposal within 5 years of the end of operational life
    value: 12.2
    limit: 5.0
    unit: y
    pass: false
    basis: worst solar scenario, decay from launch (early-failure case)
  - id: ISED-DM-02
    rule: Probability of successful disposal >= 90 %
    value: 0.0
    limit: 0.9
    unit: ''
    pass: false
    basis: natural decay
  - id: ISED-DM-03
    rule: Collision probability with objects >= 10 cm < 0.001 (operational life)
    value: 7.25e-07
    limit: 0.001
    unit: ''
    pass: true
    basis: screening flux; DRAMA/ARES or DAS to confirm
  - id: ISED-DM-04
    rule: Collision probability with objects < 10 cm < 0.01 (operational life)
    value: 3.63e-05
    limit: 0.01
    unit: ''
    pass: true
    basis: screening flux; DRAMA/MASTER to confirm
  - id: ISED-DM-05
    rule: Active propulsion if the apogee is above 600 km
    value: 513.0
    limit: 600.0
    unit: km
    pass: true
    basis: orbit definition
  - id: ISED-DM-06
    rule: 'Trackable: smallest dimension >= 10 cm (deployables excluded)'
    value: 10.0
    limit: 10.0
    unit: cm
    pass: true
    basis: form factor
  compliant: false
  rules:
    disposal_max_years: 5.0
    disposal_probability_min: 0.9
    collision_probability_max_large: 0.001
    collision_probability_max_small: 0.01
    apogee_without_propulsion_max_km: 600.0
    trackable_min_dimension_cm: 10.0
    environment_assessment_km: 30.0
    decision: 'ISED decision on space debris mitigation, April 2026 (number SMSE-009-26
      or SMSE-005-26: to be confirmed)'
    conditions: ISED CPC-2-6-02 Issue 7 (April 2026) and the N2 space station licence
      conditions
  model: NRLMSIS 2.1 global mean table; SWPC cycle-25 prediction; Hathaway cycle 26
    (SSN 160/115/80); Cd 2.2; sail effective area 0.38 x deployed (CanX-7 calibration)
    + 0.05 m2 bus
  notes:
  - Screening model (NRLMSIS 2.1 table, SWPC cycle-25 prediction, Hathaway cycle 26);
    quote a DRAMA/OSCAR or DAS result in the licence application.
  - 'Mass for decay: 12.00 kg (as given). A higher mass gives a longer lifetime.'
```
