# EOSAT-1 extension notes from Chapter 5 (for the editor to merge into EOSAT1_EXTENSIONS.md)

## X6 — Joint-by-joint basis of the configured conductances (refined; no configured value changes)

The X6 proposal read each conductor as joints × per-joint conductance in the 0.1–0.5 W/K range of THERMAL_MODEL.md §4,
for which SOURCES.md listed no open source. Chapter 5 supplies the source and the decomposition:

- Per-fastener conductance: SOA-2026 Table 7-6 (Table 7-3 of the 2022 edition, same values), 4-40 class (nearest unified size to M3): 0.26 W/K on small stiff
  surfaces, 0.132 W/K on large thin surfaces.
- ±X panels, 1.5 W/K: twelve M3 fasteners at ≈ 100 mm pitch, in series with the panel's own in-plane conduction
  (1 mm 6061 skin [ASSUMPTION], lumped 3.00 W/K), give 1.53 W/K with stiff-surface joints and 1.04 W/K with thin-surface
  joints. The configured value therefore implies flat, well-torqued interfaces (a mechanical requirement) and is the first
  correlation target. Previous X6 wording ("six joints at 0.25 W/K") is replaced by this reading.
- ±Y 1.0 W/K and +Z 0.6 W/K: 4/8 and 3/5 fasteners (stiff/thin) without spreading; same caveat.
- Imager island: panel_mz–structure 0.04 W/K = eight Ti-6Al-4V standoffs 5.0/3.2 mm × 15 mm (0.0436 W/K) or four 7.9 mm
  long; payload–structure 0.02 W/K ≈ two G-10 washers 8/3.2 × 2 mm (0.023 W/K). [ASSUMPTION: hardware dimensions typical of M3.]
- Battery 0.25 + 0.05 W/K = four 6061 standoffs 5.0/3.2 × 10 mm with joints (0.301 W/K).
- OBC 0.6 W/K = 4.7 PC/104 boards with two 1 oz planes and corner standoffs (0.127 W/K each), or 2.7 boards with four
  planes. Implies a multi-board stack with each board's own path to the frame.

Consistency: by construction the decomposition reproduces the configured values within 3 %; materials from NIST-CRYO.

## Assumption used (not an extension value)

- Body panel in-plane conduction carried by a 1.0 mm 6061 skin (`tcs.yaml` gives ≈ 5 kg/m² areal mass but no build-up).
  Used only in Chapter 5's fin analysis; flagged in the text.
