# D3 — Tools

> Review note (December 2026): `tools/TOOL_MAP.md` now exists and assigns this volume T10 `radenv` (covering the
> `raddose` and `seerate` proposals below), T11 `orbenv` (covering `neutralenv`) and T12 `mmod` (covering
> `debrisflux`); the chapters use the tool-map names. All three are now built (15 December 2026): `tools/radenv`, `tools/orbenv` and `tools/mmod` exist with source,
> tests, a README and a VALIDATION file. The chapters still compute directly in `analysis/`; the proposals below
> are kept as the record of what the volume asked for.

What *The Space Environment and Its Effects* needs from software: the simulator capabilities that already exist in
`sim/`, and the new C2O engineering tools proposed under `tools/<name>/` (MIT licence, YAML inputs, CLI, tests that
reproduce open benchmarks; brief §8). (When this file was first written `tools/TOOL_MAP.md` did not exist and `tools/` held only `LICENSE`; the tool
map has since settled the names and ownership, as the review note above records.)

## 1. Existing simulator capabilities used by D3

| Module | What it does that D3 uses | Chapters | Note for D3 |
|---|---|---|---|
| `smo_common.orbit.propagator` (`OrbitPropagator`, SGP4 WGS-72, `contact_windows`, `_eci_to_lla`) | Propagates the EOSAT-1 TLE; ground track; pass and eclipse windows | 2–4, 9–15 | `_eci_to_lla` uses a 6371 km equatorial radius with WGS-84 flattening, so its altitudes read about 7 km above WGS-84 geodetic (NUMBERS.md H1, PLAN Q1). D3 scripts use their own WGS-84 conversion. |
| `smo_common.orbit.eclipse` | Umbra test and eclipse windows | 10, 12 | β and eclipse values via `sim/tools/power_budget.py` (O1 NUMBER_LOG) |
| `smo_common.attitude.igrf_dipole_eci` | Tilted-dipole field (B₀ 31.2 µT, pole colatitude 9.41°, longitude −72.7°) | 2, 13 | Teaching contrast with IGRF-14; no SAA (PLAN Q7) |
| `smo_simulator.models.aocs_basic` | Disturbance torques: gravity gradient, aero (fixed ρ = 2.0 × 10⁻¹² kg/m³, C_D 2.2, 0.06 m²), SRP, residual dipole; magnetometer = dipole field + bias + noise; magnetorquers 1.6 A·m² | 13, 14 | The fixed density in `aocs.yaml` was set for the retired 450 km case; at 513 km NRLMSIS gives 0.9–14 × 10⁻¹³ kg/m³ (H3); see X-9 |
| `smo_simulator.models.obdh_basic` | SEU counter (`seu_count`, param 0x0319) at a uniform 1.5 × 10⁻⁴ s⁻¹; `OBDH_MEMORY_SCRUB` (~20 min, clears errors); watchdog and reboot logic | 7, 16 | Rate is uniform despite the "SAA model" comment (X-6) |
| `smo_simulator.models.eps_basic` | Array degradation from `annual_degradation` 0.0275/yr | 8 | Ch. 8 checks the 2.75 %/yr assumption by the DDD method |
| `smo_simulator.models.thermal_network` / `tcs_basic` | Absorbed solar, albedo (0.30), Earth IR (237 W/m²) per face, solar 1361 W/m² (`simulation.yaml`) | 12 | Ch. 12 hot/cold cases compared with this network |
| `smo_simulator.failure_manager`, `failure_catalog`, instructor scenarios | Failure injection (reboots, memory errors, clock drift) | 16 | Anomaly-attribution exercise |
| `sim/tools/power_budget.py`, `sim/tools/pass_gap_analysis.py`, `sim/tools/orbit_tools.py` | β-angle, eclipse fraction, pass statistics | 1, 12, 16 | Read-only use |

D3 does not modify `sim/`. Proposed simulator changes are listed in `EOSAT1_EXTENSIONS.md` for the editor.

## 2. New C2O tools

Common conventions: Python ≥ 3.10, numpy/scipy, YAML input naming the EOSAT-1 config directory, JSON/CSV output,
`pytest` benchmarks in `tests/`, README with the method and its limits. Models that cannot be redistributed
(IRENE AE9/AP9, ORDEM, MASTER, CRÈME) are not bundled; the tools read their exported output files instead.

### 2.1 `tools/raddose/` — trapped and solar fluence on orbit, dose–depth, sector dose

- **Purpose.** Orbit-averaged trapped proton/electron spectra and mission fluence; solar-proton fluence at a
  confidence level; dose–depth curves (slab, semi-infinite slab, solid sphere); sector/ray-trace dose at a point in
  a box geometry; DDD for solar cells (with Ch. 8).
- **Inputs.** TLE or Keplerian elements; mission duration; trapped model (`ae8ap8` via IRBEM, or an IRENE output
  file); solar fluence model output (tabulated); shield material and thickness grid; box geometry (from
  `geometry.yaml`) and evaluation point.
- **Method.** SGP4 propagation; IRBEM for (B, L) and AE-8/AP-8 fluxes; transport by the range–energy
  (continuous-slowing-down) method with NIST PSTAR/ESTAR ranges, electron transmission with an empirical
  transmission function and bremsstrahlung term as published for SHIELDOSE-type codes (exact formulation chosen when
  SHIELDOSE-2 documentation is verified, SOURCES §E); sector integration Σ ΔΩ/4π · D(tᵢ).
- **Validation benchmark (open).** (a) SPENVIS run (free account) for the EOSAT-1 TLE: AP-8 MIN/AE-8 MAX integral
  fluxes > 10 MeV p and > 1 MeV e⁻ to within 10 %, and SHIELDOSE-2 solid-sphere dose at 1, 2.5, 5, 10 mm Al to
  within 25 %; the input deck and outputs are committed as the test fixture. (b) OMERE (freeware) as a second
  route. (c) Range limiting case: PSTAR CSDA range table reproduced exactly.
- **Chapters.** 3, 5, 6, 8, 9 (internal charging flux), Appendix C.

### 2.2 `tools/seerate/` — SEE cross sections, rates and EDAC/scrub analysis

- **Purpose.** Weibull and Bendel fits; heavy-ion SEE rate by RPP integral-chord; proton SEE rate from a spectrum;
  SEL probability over a mission; EDAC/scrubbing uncorrectable-error analysis (analytic and Monte Carlo).
- **Inputs.** Test data (LET vs σ, energy vs σ); device sensitive-volume dimensions; LET spectrum (CRÈME output file
  or computed); proton spectrum (from raddose); memory size, word width, code (SEC-DED, RS), scrub interval.
- **Method.** Least-squares Weibull fit; integral-chord rate per ECSS-E-ST-10-12 cl. 9.5.2; proton rate per
  cl. 9.5.3; scrub analysis as `analysis/00_baseline_check.py` H5 generalised to symbol codes.
- **Validation benchmark (open).** (a) A CRÈME96 rate for a stated Weibull device and orbit (inputs and output
  committed as fixture), agreement within 20 %. (b) Step-function cross section: integral-chord result equals the
  closed form. (c) OMERE Weibull rate for the same device. (d) Scrub Monte Carlo vs analytic (as H5).
- **Chapters.** 7, 16, Appendix C.

### 2.3 `tools/neutralenv/` — density, drag lifetime and atomic oxygen

- **Purpose.** NRLMSIS 2.x density and composition along an orbit; global-mean density tables; circular and
  eccentric decay integration; drag make-up ΔV; AO flux and fluence per face; erosion depth from yields; activity
  input from CelesTrak/NRCan/SWPC files.
- **Inputs.** TLE, ballistic coefficient (77.9 kg/m² from `prop.yaml`), F10.7/Ap cases or a time series, face
  normals and areas (`geometry.yaml`), material erosion yields.
- **Method.** pymsis (NRLMSIS 2.1; MSIS2 code under NRL's non-commercial licence, downloaded at install, not
  bundled); RK4 integration of $da/dt = -\sqrt{\mu a}\,\rho/B$; orbit-averaged Gauss equations for $a, e$ for the
  disposal orbit; flux $n_O\,\mathbf{v}_{rel}\cdot\hat{n}$.
- **Validation benchmark (open).** (a) Reproduce `subsystems/prop.yaml` decay results (5.0/14.2 yr) with the
  configuration's own method (done in H3: 4.95/14.15 yr). (b) pymsis test vectors (the package's published checks).
  (c) Lifetime of a decayed object with archived TLEs and observed indices (CelesTrak) as a hindcast, chosen with O3.
  (d) ESA DRAMA/OSCAR lifetime for the EOSAT-1 case (registered users), as cross-check.
- **Chapters.** 1, 10, 14, Appendix C. **Coordination:** O3 (*Space Situational Awareness Analysis*, ch. 9–10) and
  Orrery already treat drag and re-entry; share the density layer rather than duplicate it (PLAN Q6).

### 2.4 `tools/geomag/` — IGRF-14, magnetic coordinates and SAA maps

- **Purpose.** IGRF-14 (and WMM2025) field along an orbit in ECI/body frames; L and invariant latitude via IRBEM;
  SAA and auroral-crossing statistics; magnetorquer authority and residual-dipole torque envelopes; dipole-vs-IGRF
  error.
- **Inputs.** TLE; epoch; attitude law (nadir, body frame per `geometry.yaml`); magnetorquer and residual dipoles
  (`aocs.yaml`).
- **Method.** Spherical-harmonic synthesis to degree 13 from the IGRF-14 coefficient file; IRBEM for L.
- **Validation benchmark (open).** WMM2025 technical report test values (Chulliat et al. 2025) for the WMM path;
  NOAA NCEI IGRF calculator values at three points for the IGRF path; dipole limiting case (pole/equator ratio 2).
- **Chapters.** 2, 4 (cutoff rigidity), 13, Appendix C.

### 2.5 `tools/debrisflux/` — MMOD impact risk from model output

- **Purpose.** Read ORDEM 3.x and MASTER-8 flux tables (exported by the user), compute face-resolved impacts,
  probability of no penetration with a single-wall ballistic-limit equation, and compare models.
- **Inputs.** Flux table files; face normals/areas from `geometry.yaml`; wall material and thickness; exposure time.
- **Method.** Directional flux × projected area; Poisson statistics; ballistic limit equation chosen at drafting
  from an open NASA source (to verify; SOURCES §E).
- **Validation benchmark (open).** The ORDEM user's-guide sample case shipped with the software (user agreement);
  MASTER sample run; order-of-magnitude check against ESA-SER2025 population counts.
- **Chapters.** 15, Appendix C. **Coordination:** O3/Orrery population work.

### 2.6 Optional: `tools/charging/` — LEO floating potential and internal-charging screen

- **Purpose.** Current-balance floating potential with IRI plasma; internal-charging current behind a shield
  against the NASA-HDBK-4002B 0.1 pA/cm² guideline.
- **Method.** Orbit-motion-limited and thin-sheath probe currents; electron flux from raddose.
- **Validation benchmark (open).** Worked cases in NASA-HDBK-4006A and NASA-HDBK-4002B.
- **Chapters.** 9. May live as a module in `analysis/` if the editor prefers fewer tools.

## 3. Analysis scripts in this volume (not tools)

`analysis/00_baseline_check.py` (done) and the per-chapter scripts listed in PLAN.md. Each imports the tools
above once they exist; until then, Chapter drafts may use the baseline script's functions.

## 4. External software and data the reader installs

pymsis (NRLMSIS 2.x), sgp4, IRBEM (Fortran build, LGPL) or SpacePy, pyIGRF14 coefficients; optional accounts:
SPENVIS, CRÈME, AFRL VDL (IRENE), ESA SDUP (MASTER/DRAMA), NASA ODPO (ORDEM). Appendix F gives the steps.
