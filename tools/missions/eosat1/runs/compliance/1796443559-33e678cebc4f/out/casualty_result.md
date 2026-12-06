# EOSAT-1 re-entry casualty, survivors of the heating x0.6 sensitivity case (books/L2 Chapter 8)

*Method status: validated: closed form (point-fragment limit 0.36 m²) and a published order-of-magnitude case (HST, NASA-HDBK-8719.14). The survivor list itself is an engineering estimate unless it comes from DAS or DRAMA/SARA.*

**Surviving fragments**

| Fragment | n | Mass each (kg) | Area (m²) | Impact speed (m/s) | Impact energy (J) | Counted (>= 15 J) | Casualty area (m²) |
|---|---|---|---|---|---|---|---|
| reaction-wheel flywheel X-5 | 4 | 0.1 | 0.00183 | 29.6 | 43.7 | yes | 1.653 |

## Notes

- SpaceCDF reentry_casualty screen (material rules, inclination band): casualty area 1.516 m², expectation 2.12e-05.

## Result

```yaml
casualty_area_m2: 1.6526497475221074
population_density_km2: 16.07843137254902
population_basis: world mean 8.2e9 people / 5.10e8 km2 [ASSUMPTION]
casualty_expectation: 2.6572015548394666e-05
one_in: 37634
ke_threshold_j: 15.0
human_area_m2: 0.36
inclination_deg: 97.39
fragments:
  reaction-wheel flywheel X-5:
    name: reaction-wheel flywheel X-5
    n: 4
    mass_kg: 0.1
    area_m2: 0.0018298827198984999
    impact_speed_m_s: 29.57982928918288
    impact_energy_j: 43.74831503886006
    counted: true
    casualty_area_m2: 1.6526497475221074
    radius_m: 0.032249
    thickness_m: 0.003874275779129698
    surface_m2: 0.0073195308795939995
    shape: disc
spacecdf_screen:
  fragments:
  - component: reaction wheel (steel flywheel)
    material: stainless steel (wheel rotor)
    pieces: 4
    piece_mass_kg: 0.03
    piece_area_m2: 0.000243
    impact_energy_j: 29.6
    counted: true
    dca_m2: 1.5159
  surviving_mass_kg: 0.12
  dca_m2: 1.5159
  population_density_km2: 14.0
  casualty_expectation: 2.122e-05
  one_in: 47120
  limit: 0.0001
  compliant: true
  method: 'DAS-like screening: material survival rules, 15 J energy threshold, DCA
    with the 0.36 m^2 human area, orbit-averaged population density by inclination
    (2030)'
```
