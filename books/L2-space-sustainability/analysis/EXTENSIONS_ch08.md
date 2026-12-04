# EOSAT-1 extensions proposed in Chapter 8 (for the editor to reconcile)

These are additional to X-3 (tank), X-4 (optics) and X-5 (flywheels) of EOSAT1_EXTENSIONS.md, which
Chapter 8 uses unchanged (X-5 checked: a 0.10 kg disc of radius 32.2 mm reproduces I = 5.2 × 10⁻⁵ kg·m²).

### X-ch8-1 Magnetorquer cores: 3 × 0.03 kg soft-iron rods, 8 mm × 75.8 mm [ASSUMPTION]
- **Reasoning.** The demise screen needs a core mass; aocs.yaml gives the dipole (1.6 A·m²) and a product class but no mass. 0.03 kg is far below ESSBHBU003's 1.5 kg survival class, so the verdict is insensitive to it.
- **Owner.** S4 to replace with the datasheet value.

### X-ch8-2 Battery cells: 8 × 0.045 kg 18650 cells with 0.008 kg steel cans [ASSUMPTION]
- **Reasoning.** eps.yaml gives the pack (~0.5 kg, 8S-1P 18650) but not the cell mass. Used only for the demise screen.
- **Owner.** S3.

### X-ch8-3 Optics split into three 0.10 kg glass elements of 50 mm diameter [ASSUMPTION]
- **Reasoning.** X-4 gives 0.30 kg of glass in total; the screen needs element sizes. P1 should replace with the imager's optical prescription.

### X-ch8-4 Titanium tank variant (WE 8.3 only): 1.0 mm and 2.0 mm Ti-6Al-4V walls, 0.146 and 0.291 kg [ASSUMPTION]
- **Reasoning.** Trade case only; not a configuration value.
