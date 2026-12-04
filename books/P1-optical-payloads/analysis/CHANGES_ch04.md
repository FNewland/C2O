# P1 Chapter 4 — Changes

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/04_image_quality.md` (≈5 100 words): wave aberration and ray error, Seidel terms with
  spot sizes, longitudinal/lateral colour, distortion, RMS WFE/Strehl/Maréchal, WFE budget, Airy/OTF,
  obscuration (exact circle-overlap formula), sampling and aliasing, depth of focus by two criteria,
  thermal defocus, MTF across the field for the allocation. WE 4.1–4.4; 8 problems with answers.
- Scripts `ch04_diffraction.py`, `ch04_wfe_budget.py`, `ch04_focus.py`; numbers in `NUMBERS_ch04.md`;
  refinements in `EXTENSIONS_ch04.md`.
- Figures `fig_P1_04_1_seidel_spots`, `fig_P1_04_2_psf_mtf`, `fig_P1_04_3_defocus`, `fig_P1_04_4_mtf_field`.

**A-01.** Kept at 0.75 (not replaced): a 60.4 nm RMS allocation gives mean factors 0.82–0.88 and ≥ 0.757 at
the field edge in the allocation model, so 0.75 is a conservative, budget-backed value.

**Design-review finding P1-DR-04 (provisional).** Colour correction: a crown/flint achromat corrected at 443
and 865 nm leaves a 235 µm secondary spectrum (560 nm), 34 × the 443 nm quarter-wave DOF. Options:
(a) apochromatic lens (anomalous-dispersion glasses) as the supplier requirement; (b) per-band strip-filter
substrate thickness (≈745 µm difference); (c) stepped focal plane (incompatible with X-03). Proposed (a) with
(b) as fallback. Owners: P1 Ch. 4/8, lens supplier. Note: computed with assumed Sellmeier coefficients.

**Unresolved.** Glass data (Sellmeier, dn/dT, CTE) and metal CTEs are labelled assumptions: the open
catalogue page could not be fetched (approval unavailable). The next pass should verify them and add the
catalogue to SOURCES. prysm, POPPY and RayOptics are not installed; the pupil-function calculations are done
directly in NumPy and Fig. 4.4 evaluates the WFE allocation (a model lens), not a ray-traced prescription.
