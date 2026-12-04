# S4 Chapter 11 — Proposed EOSAT-1 values (for the editor to merge into EOSAT1_EXTENSIONS.md)

Each value is used only in the Chapter 11 pointing budget and is marked in the chapter as an assumption (X11-n). None overrides a configuration value.

### X11-1 — Imager line-of-sight to star-tracker alignment knowledge

- **Proposed value.** 15″ (1σ per axis) before in-flight calibration; 3″ residual after calibration against ground control points.
- **Reasoning.** The configuration gives the star tracker's own mounting misalignment (15″, `aocs.yaml sensors.star_tracker.misalign_arcsec`) but nothing for the imager-to-tracker alignment, which the knowledge budget needs. Taking the same figure is the simplest consistent choice; the 3″ residual is the value the chapter uses to show the effect of calibration.
- **Source.** Configuration analogy; to be replaced by the alignment measurement plan of volume V1 and the payload interface of P1.
- **Consistency check.** With these values the AKE is 0.0266° radial (3σ) against the configured 0.05° knowledge budget (manual §7).

### X11-2 — Thermoelastic distortion between star tracker and imager

- **Proposed value.** Orbit-periodic, 5″ amplitude per cross-boresight axis.
- **Reasoning.** Needed for the APE/AKE budget; the configuration models the tracker's internal low-frequency error (3″ 1σ) but no structural distortion between the tracker and the imager. Volume S2 owns the thermal input and S1 the structural path.
- **Source.** Placeholder pending S2/S1 analysis.
- **Consistency check.** 3.54″ temporal σ, a small line in the budget; doubling it changes the AKE by under 1 %.

### X11-3 — GPS position-error dilution

- **Proposed value.** PDOP = 2 with the simulator's 5 m × PDOP per-axis model (`aocs_basic._publish_gps_pvt`).
- **Reasoning.** The simulator multiplies a 5 m base by PDOP; a value is needed to express orbit knowledge as an equivalent angle (4.02″ at 513 km).
- **Source.** Simulator model; PDOP 2 is a typical open-sky value for a zenith antenna [ASSUMPTION].

### X11-4 — Time-tag agreement between image lines and attitude samples

- **Proposed value.** 1 ms.
- **Reasoning.** Converts to 0.23″ at the orbit rate; included to show that it is negligible. S6/S7 own the on-board time distribution (12 ppm clock drift, series baseline).

### X11-5 — Wheel-to-centre-of-mass lever arm for static imbalance

- **Proposed value.** 0.05 m.
- **Reasoning.** Needed to turn the jitter allocation into a static-imbalance limit; half the 0.100 m short dimension of the 6U bus (`geometry.yaml bus.size_m`).
- **Consistency check.** The dynamic-imbalance limit (1454 g mm² for a 2″ allocation) does not depend on it.

Note: extension E6 (wheel imbalance) remains unsourced; Chapter 11 states the jitter line as an allocation on the wheel instead of a property of it.
