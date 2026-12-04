# V1 Chapters 1–4 — proposed EOSAT-1 extensions

For the editor to merge into `EOSAT1_EXTENSIONS.md`. Only one new extension is needed; the others the chapters use (V1-X01 to V1-X16) are unchanged.

## V1-X17 Heritage categories for units not listed in V1-X01

**Proposed.** Extend the V1-X01 table (ECSS-E-ST-10-02 Table 5-1 categories) with:

| Unit (config source) | Category | Basis |
|---|---|---|
| UHF beacon and tape-spring dipole (`ttc.yaml` beacon; `geometry.yaml` uhf_dipole) | B | off-the-shelf amateur-band beacon class `[ASSUMPTION]`; deployment re-verified on EOSAT-1 |
| AOCS sensors: star trackers (Blue Canyon NST class per `geometry.yaml`), gyros, magnetometer, coarse Sun sensors, GPS receiver (`aocs.yaml`) | B | off-the-shelf; qualified by suppliers for other environments |
| Magnetorquer rods, NCTR-M016 class (`aocs.yaml`) | B | off-the-shelf |
| Body panels (`eps.yaml` solar_panels) | B | project assembly of commercial cells on commercial substrates `[ASSUMPTION]`; S3 may move to C |

**Reasoning.** Chapter 1 Table 1.3 and Chapter 3 Table 3.1 need a category for every inventory item. All are named commercial classes in the configuration, unmodified, so category B by the ECSS rule; none qualifies as A because no supplier qualification is known to envelop the EOSAT-1 protoflight levels.

**Consistency.** No configuration value is involved. With V1-X01, EOSAT-1 has seven category B and four category C inventory items and no category A or D unit.
