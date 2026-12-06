# L2 *Space Sustainability* — EOSAT-1 extensions

Values the volume needs that `sim/configs/eosat1/` does not define. Each is defined once here,
marked `[EXTENSION]` where first used in a chapter, and kept consistent with the configuration.
They are kept few; where a value belongs to another volume (D4 reliability, S1 materials,
S3 battery, V2 launch) it is proposed here for the editor to reconcile and is flagged.

Status: **proposed** (2026-12-01), all in use in the chapters as of 2026-12-03 (X-1 to X-13; see
the merged section at the end and Appendix A, Table A.3). X-1 and X-7 are derived from or stated by the
configuration; the others are assumptions awaiting the owning volume. The text marks each `[EXTENSION]`
where it is first used.

---

### X-1 Tumbling-average cross-section after passivation: 0.214 m²

- **Proposed value.** 0.214 m² (mean projected area over random orientations), so
  B_tumble = 25.5 kg/m² with the dry mass and C_D = 2.2.
- **Reasoning.** Needed for the collision cross-section in Chapters 9–10 (debris flux ×
  area × time) and as a lifetime sensitivity after EOL-001, when attitude control is off.
  For a convex body the mean projected area is a quarter of its surface area (Cauchy); a thin
  plate averages half its one-sided area.
- **Source.** Computed from geometry.yaml `bus.size_m` and `wings` (NUMBERS.md S1a, Monte Carlo
  check 0.214 m²).
- **Consistency.** Derived only from configuration geometry. It does **not** replace the
  B = 77.9 kg/m² used for all compliance numbers (see NUMBERS.md N-1, PLAN open question 1).

### X-2 Hard-body radius for conjunction screening: 0.5 m

- **Proposed value.** Combined hard-body radius 0.5 m for EOSAT-1 against a small debris
  object; 1.0 m against an intact spacecraft (to be set with O3).
- **Reasoning.** Collision probability in Chapter 9 needs a hard-body radius. The deployed
  span is 0.226 + 2 × 2 × 0.209 = 1.06 m along Y (wings fold out 2 × 209 mm each side), so
  the circumscribing radius of EOSAT-1 alone is about 0.56 m. [ASSUMPTION: rounded and
  combined with a 10 cm-class object as 0.5–0.6 m; the chapter shows the sensitivity.]
- **Source.** geometry.yaml (bus and wing dimensions); method per NASACAHB2026.
- **Consistency.** O3 Chapter 6 defines hard-body radius conventions; the editor should make
  O3 and L2 use one value for EOSAT-1.

### X-3 Propellant tank material and mass: aluminium alloy liner, 0.18 kg [ASSUMPTION]

> **Status 2026-12-04.** The iodine baseline has no propellant tank, so X-3 now applies only to the former monopropellant module used in Worked Example 8.3. The iodine thruster (1.2 kg wet, about 0.82 kg dry by estimate) is not in the demise screen because its materials are not published; an extension for it waits on supplier data.

- **Proposed value.** Aluminium-alloy tank of 560 cm³ (prop.yaml `tank_volume_cm3`), about
  0.18 kg, inside the 1.15 kg propulsion dry mass (prop.yaml comment).
- **Reasoning.** Chapter 8's demise screening needs a tank material; ESSBHBU003 names titanium
  and composite-overwrapped tanks as the most frequently recovered re-entry fragments and
  recommends aluminium. A titanium tank of the same volume becomes the design-for-demise
  trade of Worked Example 8.3.
- **Source.** To be replaced by the published datasheet of a real 1U ADN/LMP-103S module
  (not yet found; see SOURCES.md "still to verify"). Until then it is an assumption and is
  labelled as such in the text.
- **Consistency.** Volume and pressure from prop.yaml (22 bar BOL); mass inside the stated
  propulsion dry mass; S5 should confirm.

### X-4 Imager optics: fused-silica/glass elements, 0.30 kg [ASSUMPTION]

- **Proposed value.** Glass optical elements of 0.30 kg in total, inside the imager's 1.1 kg
  (eps.yaml/payload.yaml analogue mass).
- **Reasoning.** Optical glass is one of the materials ESSBHBU003 lists as hard to demise; the
  demise screen needs a mass and an envelope. The imager's focal length (84.5 mm) and pixel
  geometry come from geometry.yaml/payload.yaml; the optics mass does not.
- **Source.** Assumption; P1 (*Optical Payloads*) owns the imager and should replace it.
- **Consistency.** Within the 1.1 kg imager mass; does not affect power or pointing values.

### X-5 Reaction-wheel flywheel: steel, 0.10 kg per wheel [ASSUMPTION]

- **Proposed value.** Four steel flywheels of about 0.10 kg each, inside the ~185 g wheel
  units described in aocs.yaml.
- **Reasoning.** ESSBHBU003 treats steel flywheels above about 1 kg as likely survivors;
  EOSAT-1's are an order of magnitude lighter, so the screen should show them demising.
  The chapter needs the flywheel mass to demonstrate the verdict.
- **Source.** aocs.yaml comment ("~185 g, steel flywheel", rotor inertia 5.2 × 10⁻⁵ kg·m²);
  0.10 kg is consistent with that inertia for a disc of about 64 mm diameter [ASSUMPTION: thin
  disc, I = m r²/2 → r = 32 mm at 0.10 kg; the Chapter 8 script will log the check].
- **Consistency.** S4 should confirm against its wheel datasheet.

### X-6 Probability of successful disposal: 0.92 at end of life [ASSUMPTION]

- **Proposed value.** P_disposal = 0.92 for the NOM-014 chain (propulsion, AOCS inertial
  hold, EPS, TT&C commanding) assessed at the end of a 2-year active phase.
- **Reasoning.** Chapter 6 must show a reliability argument against the 0.9 floor
  (IADC2025, ESSBSTU007, ISED D11). The value is a placeholder until D4 (*Product Assurance and
  Reliability*) provides unit reliabilities; Chapter 6 derives it from a series model with
  stated unit values so the student can redo it.
- **Source.** Method from ESSBHBU002 (disposal probability) and ESSBSTU007 5.4.1.1; unit
  reliabilities to come from D4.
- **Consistency.** Must stay above 0.90; O1's disposal cards assume the chain works.

### X-7 Laser retroreflector: none fitted

- **Proposed value.** EOSAT-1 carries no laser retroreflector; trackability relies on its
  0.366 m largest dimension and on operator ephemerides from GPS.
- **Reasoning.** Chapter 9 and the SSR's detectability module (SSR2021) need the answer.
  The configuration lists no retroreflector, and stating the fact avoids readers assuming one.
- **Source.** Absence in subsystems/*.yaml and geometry.yaml; ESSBSTU007 5.3.3.5 (10 cm
  guideline, 100 m accuracy).
- **Consistency.** Consistent with the configuration; adding one is an option discussed, not
  a change.

### X-8 Surface optical properties for brightness: diffuse albedo from tcs.yaml, specular fraction 0.2 [ASSUMPTION]

- **Proposed value.** Diffuse reflectance per face = 1 − α from tcs.yaml surface entries (wing
  backs α = 0.75 → 0.25); solar-cell faces specular fraction 0.2.
- **Reasoning.** Chapter 11 estimates EOSAT-1's apparent magnitude against the 7.0 Vmag
  target at 513 km (the 7 Vmag floor governs; the formula alone gives 6.92; NUMBERS.md N-4). Absorptivities exist in tcs.yaml; specular
  behaviour does not.
- **Source.** tcs.yaml (α, ε per surface node); specular fraction is an assumption flagged in
  the text; method after ESADQS2026 (early-phase primitive-shape models).
- **Consistency.** Uses configuration absorptivities unchanged.

### X-9 Launch allocation for the LCA: rideshare, mass-allocated share of a launch [ASSUMPTION]

- **Proposed value.** EOSAT-1 (12.4 kg wet) plus a 6U dispenser share flown as a rideshare;
  launch emissions allocated by mass fraction of the payload stack. Launcher class TBD with V2.
- **Reasoning.** Chapter 12's screening LCA needs a functional unit and an allocation rule;
  the configuration says nothing about launch.
- **Source.** Allocation choices per ESALCAHB (method); emission factors from Barker2024's open
  inventory.
- **Consistency.** V2 (*Launch Interfaces and Procurement*) owns the launcher; L2 uses only the
  allocation method and a sensitivity band until V2 fixes the vehicle.

---

**Not extensions** (already in the configuration and used as they are): altitude, inclination,
masses, propellant, Isp, B = 77.9 kg/m², disposal perigee 390 km, Δv budget, 38 m/s reserve,
residual pressurant 9.33 bar, battery 100 Wh with no disconnect, active phase 2 years, the
end-of-life cards NOM-014 and EOL-001 to EOL-003.

---

# Extensions and refinements from the chapters (merged 2026-12-03 by the reviewer)

Chapter-local identifiers were renumbered on merging: X-ch7-1 → X-10, X-ch8-1 → X-11, X-ch8-2 → X-12, X-ch13-1 → X-13; X-ch8-3 is a refinement of X-4 and X-ch8-4 a trade variant of X-3. The chapters and Appendix A use the new identifiers.

## From Chapter 6

### X-6 refinement — unit reliabilities behind P_disposal = 0.92 [ASSUMPTION]
- Propulsion 0.960, AOCS inertial hold 0.980, EPS 0.990, OBC pair 0.995, TT&C pair 0.995, no disabling impact 0.998 (all at the end of the 2-year mission; constant failure rates). Product 0.920.
- Consequences logged in NUMBERS_ch06.md: 0.883 at 3 yr; 0.90 reached at 2.54 yr.
- D4 to replace. No new extension otherwise; the drag-sail classes are trade inputs, not EOSAT-1 values.

## From Chapter 7

### X-10 Pressurant gas: nitrogen [ASSUMPTION]

> **Status 2026-12-04.** The iodine baseline has no pressurant; X-10 applies only to the former module's worked examples in Chapter 7.

- **Proposed value.** Nitrogen (γ = 1.4); helium (γ = 5/3) shown as the alternative.
- **Reasoning.** The stored-energy bound pV/(γ−1) needs γ. prop.yaml gives pressures and volumes but not the gas.
- **Source.** Assumption; S5 (*Orbit Determination, Control and Propulsion*) owns the propulsion module and should replace it with the module datasheet.
- **Consistency.** Does not change any configuration value; pV = 522 J is gas-independent.

## From Chapter 8

These are additional to X-3 (tank), X-4 (optics) and X-5 (flywheels) of EOSAT1_EXTENSIONS.md, which
Chapter 8 uses unchanged (X-5 checked: a 0.10 kg disc of radius 32.2 mm reproduces I = 5.2 × 10⁻⁵ kg·m²).

### X-11 Magnetorquer cores: 3 × 0.03 kg soft-iron rods, 8 mm × 75.8 mm [ASSUMPTION]
- **Reasoning.** The demise screen needs a core mass; aocs.yaml gives the dipole (1.6 A·m²) and a product class but no mass. 0.03 kg is far below ESSBHBU003's 1.5 kg survival class, so the verdict is insensitive to it.
- **Owner.** S4 to replace with the datasheet value.

### X-12 Battery cells: 8 × 0.045 kg 18650 cells with 0.008 kg steel cans [ASSUMPTION]
- **Reasoning.** eps.yaml gives the pack (~0.5 kg, 8S-1P 18650) but not the cell mass. Used only for the demise screen.
- **Owner.** S3.

### X-4 (refinement) Optics split into three 0.10 kg glass elements of 50 mm diameter [ASSUMPTION]
- **Reasoning.** X-4 gives 0.30 kg of glass in total; the screen needs element sizes. P1 should replace with the imager's optical prescription.

### X-3 (trade variant) Titanium tank variant (WE 8.3 only): 1.0 mm and 2.0 mm Ti-6Al-4V walls, 0.146 and 0.291 kg [ASSUMPTION]
- **Reasoning.** Trade case only; not a configuration value.

## From Chapter 13

### X-13 Launch date: the TLE epoch, 2026-08-20 [ASSUMPTION]

- **Proposed value.** Launch (and start of the active phase) on 20 August 2026, the epoch of orbit.yaml's TLE
  (`t0_epoch`).
- **Reasoning.** Chapter 13's obligations timeline (WE 13.1) and Chapter 15's timeline need a launch date; the
  configuration defines only the element-set epoch, which orbit.yaml keeps at mission start deliberately.
- **Consequence.** The launch falls 20 months before ISED's updated conditions apply (Decision D19, about April
  2028) and after the FCC's 29 September 2024 applicability date. Dates move one-for-one with the launch date.
- **Owner.** V2 (*Launch Interfaces and Procurement*) owns the launch.

No other extension is introduced in Chapters 13–15. The scenario value of 41 m/s remaining in WE 15.2 is a
problem input, not an EOSAT-1 value.
