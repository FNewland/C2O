# P2 Chapter 3 — EOSAT-1 extension notes

## Proposed change to E2 (from finding P2-DR-03)

| Item | E2 now | Proposed |
|---|---|---|
| Monopole Z direction | +Z (vertical) from root (−0.04, 0.09, 0.183) m | Tilted 12° toward +Y: unit vector (0, sin 12°, cos 12°) = (0, 0.208, 0.978), same root |

**Reasoning.** The vertical element enters star tracker st1's 25° baffle exclusion cone (geometry.yaml
star_tracker_earth_exclusion_deg) over its top 0.112 m (minimum angle 19.5°). No root position on the +Z
face clears the cone for a vertical element (needs 0.216 m lateral offset; 0.189 m available). Tilting
toward −X clears it from 10.6° but moves the monopole's null into the along-track region where the +X
monopole is weak (20° tilt: diversity worst point 1.39 dB below the 0 dBi horizon level, 71 % of area at
≥ 0 dBi). Tilting toward +Y clears it from 6.8°; 12° gives 29.4° (st1) and 29.8° (st2), diversity worst
point +0.16 dB, 93.6 % of area at ≥ 0 dBi, and 0.123 m clearance from the +Y wing's swept volume.
Fields of view remain clear. Scripts: `analysis/ch03_fov_clearance.py`, `analysis/ch03_antennas.py`
(tilt_cases).
The chapter text uses the E2 layout as it stands and presents the
tilt as the recommended option; the editor decides.

## Modelling assumption recorded (not an extension)

Monopole patterns are modelled as half-wave-dipole patterns along each axis (2.15 dBi peak); the budget
value stays 0 dBi. To be replaced by a NEC-class model of the body.
