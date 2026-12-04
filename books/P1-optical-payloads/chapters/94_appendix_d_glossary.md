# Appendix D — Symbols, units and glossary

## D.1 Symbols

The book uses SI units throughout, with radiance in W m⁻² µm⁻¹ sr⁻¹ (the IOCCG convention); 1 mW cm⁻² µm⁻¹ sr⁻¹ equals 10 W m⁻² µm⁻¹ sr⁻¹ (Chapter 6). Temperatures are given in °C where the configuration does and converted to K in equations.

Table D.1 lists the symbols.

**Table D.1** — Principal symbols.

| Symbol | Quantity | Unit |
|---|---|---|
| $A_d$ | detector pixel area, $p^2$ | m² |
| $c$ | speed of light | m s⁻¹ |
| $D$ | entrance-pupil (aperture) diameter | m |
| $D_f$ | front-element diameter | m |
| $D(T)$ | dark signal rate at temperature $T$ | e⁻ s⁻¹ |
| $E$ | irradiance | W m⁻² |
| $f$ | effective focal length | m |
| $f_{line}$ | line rate of a pushbroom | Hz |
| $f_n$ | natural frequency | Hz |
| $F$ | coverage fraction per day | — |
| $g_{rms}$ | root-mean-square acceleration | g |
| $GM$ | Earth's gravitational parameter | m³ s⁻² |
| $h$ | altitude; Planck's constant (from context) | m; J s |
| $K$ | system gain (EMVA 1288) | DN e⁻¹ |
| $L$, $L_\lambda$ | radiance, spectral radiance | W m⁻² sr⁻¹, W m⁻² µm⁻¹ sr⁻¹ |
| $L_{typ}$, $L_{max}$ | typical and maximum TOA radiance (IOCCG-13) | W m⁻² µm⁻¹ sr⁻¹ |
| $N$ | working f-number, $f/D$ | — |
| $N_p$ | pixels across track | — |
| $P$ | electrical power | W |
| $p$ | pixel pitch | m |
| $Q$ | sampling parameter $\lambda N/p$; amplification factor (from context) | — |
| $Q_c$, $Q_L$ | cooler heat lift; heat load on the cold stage | W |
| $R_E$ | Earth's mean radius (6371 km in the configuration) | m |
| $S$ | signal electrons per pixel | e⁻ |
| $s$ | normalised spatial frequency $\nu/\nu_c$ | — |
| $T_d$ | dark-current doubling temperature | K |
| $t$ | integration time | s |
| $UA$ | thermal conductance (parasitic) | W K⁻¹ |
| $v$, $v_g$ | orbital speed; ground speed of the sub-satellite point | m s⁻¹ |
| $W(f)$ | acceleration spectral density | g² Hz⁻¹ |
| $W_{020}$ | defocus wavefront coefficient | m (or waves) |
| $\alpha_b$, $\alpha_g$ | expansion coefficient of barrel, glass | K⁻¹ |
| $\Delta\lambda$ | band width (FWHM) | nm |
| $\Delta z$ | focus displacement | m |
| $\eta$ | nadir angle; Carnot fraction of a cooler (from context) | rad; — |
| $\eta_q$ | quantum efficiency | — |
| $\kappa$ | thermal focal coefficient of a lens, $(1/f)\,\mathrm{d}f/\mathrm{d}T$ | K⁻¹ |
| $\lambda$ | wavelength; Earth-central angle (from context) | m; rad |
| $\nu$, $\nu_c$, $\nu_N$ | spatial frequency; optical cut-off $1/(\lambda N)$; detector Nyquist $1/(2p)$ | cycles mm⁻¹ |
| $\rho$ | slant range; normalised pupil radius (from context) | m; — |
| $\sigma_r$, $\sigma_d$, $\sigma_q$ | read noise; dark noise; quantisation noise | e⁻ or DN |
| $\sigma_j$ | rms line-of-sight jitter in the image plane | m or pixels |
| $\tau$ | optical transmittance; time constant (from context) | —; s |

## D.2 Glossary

ECSS terms are used throughout; where NASA practice uses a different term it is given once here.

**Absolute pointing error (APE).** The angle between the desired and the actual pointing direction at a given instant (ECSS-E-ST-60-10). It sets geolocation; compare relative pointing error.

**Acceptance.** Verification that a manufactured unit conforms to its qualified design, at levels representing the flight environment plus a margin (ECSS-E-ST-10-03). NASA: acceptance testing.

**Aggregation.** Averaging blocks of pixels into larger output samples (for example 9 × 9 pixels for a 300 m product) to raise SNR at the cost of resolution.

**Allowable flight temperature (AFT).** The temperature range a unit may experience in flight while meeting its requirements (GEVS); ECSS builds an equivalent ladder of predicted, design, acceptance and qualification ranges.

**Athermal design.** An optical design whose focus does not change with bulk temperature because the barrel's expansion matches the lens's thermal focal coefficient.

**Atmospheric correction.** Removal of the atmosphere's contribution (Rayleigh and aerosol scattering) from the top-of-atmosphere radiance to recover the water-leaving radiance (Chapter 9).

**Bake-out.** Heating of a unit or of the whole instrument in vacuum to drive off volatile species before or during test, or in flight to remove a deposit (decontamination).

**Band-to-band registration.** The alignment between the images of the different spectral bands of one scene, expressed in pixels.

**Butcher-block filter.** A set of strip filters bonded side by side over a single area or multi-line detector, one strip per band.

**Calibration (radiometric).** Determination of the relation between the instrument's digital output and the incident radiance, with its uncertainty (Chapter 10).

**Capture gate.** The on-board condition that must hold for EOSAT-1 to accept an image capture: AOCS FINE_POINT with total pointing error below 0.05°, payload in IMAGING, `fpa_ready` = 1.

**Cold finger.** The conductive path from the cooler's cold end to the detector package.

**Commissioning.** The mission phase in which each unit is switched on and verified in orbit and the baselines for routine operations are recorded (ECSS-E-ST-70). NASA: in-orbit checkout.

**Contamination control plan.** The document that allocates end-of-life contamination budgets to programme phases and surfaces and defines the controls that meet them (ECSS-Q-ST-70-01).

**CVCM, RML.** Collected volatile condensable material and recovered mass loss, the two results of the thermal-vacuum outgassing screening test (ECSS-Q-ST-70-02).

**Dark signal non-uniformity (DSNU).** The pixel-to-pixel variation of the dark signal, a fixed pattern removed with dark frames.

**Depth of focus.** The range of focal-plane positions over which the image quality stays within a stated criterion; here the quarter-wave criterion $\pm 2\lambda N^2$.

**Design-review finding.** In this book, a place where the analysis of the EOSAT-1 baseline exposes a margin violation, an inconsistency or a missing element, presented with its options and recorded in Appendix F with an identifier of the form P1-DR-nn.

**Detector-limited.** An imaging system whose optics pass spatial frequencies above the detector Nyquist frequency ($Q$ < 2), so that pixel sampling limits resolution.

**EMVA 1288.** The European Machine Vision Association standard for characterising image sensors and cameras, defining the linear camera model and the photon-transfer method.

**Etendue.** The product of area and projected solid angle of a beam; conserved through a lossless optical system.

**Extension.** In this series, a value EOSAT-1's configuration does not define and a volume adds, recorded in the volume's `EOSAT1_EXTENSIONS.md` and marked [EXTENSION X-nn] at first use.

**Flat field.** The relative response of each pixel to uniform illumination, measured with a lamp or a uniform source and used to remove photo-response non-uniformity.

**Focal-plane array (FPA).** The detector and its mount, filters and immediate electronics at the focus of the optics.

**FPA readiness.** EOSAT-1's science condition for imaging (`fpa_ready`, 0x0610): settled within −1/+5 K of the active setpoint and at or below −3 °C, held for 60 s.

**Full well.** The largest charge a pixel holds before saturation; 40 000 e⁻ for EOSAT-1's detector model (X-04).

**Geolocation.** Assigning a ground position to each pixel from the orbit, attitude, time and line of sight.

**Ground control point (GCP).** A small image chip of a precisely located ground feature used to measure and correct geolocation error.

**Ground sample distance (GSD).** The distance on the ground between the centres of adjacent samples; at nadir $h p/f$.

**Guard band.** A margin applied to a requirement in a pass/fail test so that measurement uncertainty does not lead to accepting an out-of-tolerance item.

**Instantaneous field of view (IFOV).** The angle subtended by one pixel, $p/f$.

**Integrating sphere.** A hollow sphere with a diffusely reflecting interior that produces uniform, Lambertian radiance at its exit port, used for radiometric calibration.

**Interface control document (ICD).** The configuration-controlled record of an interface between two items, with each side's provisions and needs (ECSS-E-ST-10).

**Kinematic mount.** A mount that constrains exactly the six rigid-body degrees of freedom, so that distortions of the supporting structure do not stress the instrument.

**Lunar calibration.** Trending of an instrument's response by viewing the Moon, whose reflectance is stable over the mission (Chapter 10).

**Maximum predicted environment (MPE).** The highest launch environment expected, statistically defined (for random vibration, P95/50), from which test levels are built by adding margins.

**Modulation transfer function (MTF).** The magnitude of the optical transfer function: the fraction of a sinusoidal object's contrast that the system transfers to the image at each spatial frequency.

**Nyquist frequency.** Half the sampling frequency; for pixel pitch $p$, $1/(2p)$, 90.91 cycles/mm for EOSAT-1.

**Photon-transfer curve.** The plot of temporal variance against mean signal from which the system gain and noise of a camera are derived (EMVA 1288).

**Protoflight.** A model philosophy in which the flight unit is tested at levels between acceptance and qualification (ECSS-E-ST-10-03; GEVS); EOSAT-1's series baseline.

**Pushbroom.** An imager with a line of detectors across track that builds the image line by line as the spacecraft moves.

**Qualification.** Verification that a design meets its requirements with margin, at levels above the flight environment (ECSS-E-ST-10-03). NASA: qualification testing.

**Quantum efficiency (QE).** The fraction of incident photons that produce a collected photo-electron.

**RadCalNet.** The Radiometric Calibration Network of instrumented land sites that publish top-of-atmosphere reflectance for vicarious calibration.

**Relative pointing error (RPE).** The variation of pointing within a time window (ECSS-E-ST-60-10); it sets smear and jitter.

**Review of design (R).** An ECSS verification method: verification by examining design documentation (ECSS-E-ST-10-02). NASA uses analysis or inspection of documentation.

**Slanted-edge method.** MTF estimation from an image of a straight edge tilted slightly to the pixel grid, which yields a super-sampled edge-spread function.

**Smear.** Image blur from the motion of the scene across the detector during integration.

**Spectral response function (SRF).** The relative response of a band as a function of wavelength.

**Stray light.** Signal reaching a pixel by paths other than the designed image path from its own footprint.

**Strip filter.** A narrow interference filter bonded over one line of a multi-line detector.

**Test-uncertainty ratio (TUR).** The ratio of a tolerance to the uncertainty of the measurement that verifies it.

**Thermal vacuum (TVAC).** Testing in vacuum at controlled temperatures to verify performance and survival over the thermal range.

**Time-delay integration (TDI).** A detector mode that accumulates the signal of a ground point over several lines as it moves, raising SNR.

**Top of atmosphere (TOA).** The radiance or reflectance at the top of the atmosphere, as seen by the instrument.

**Verification matrix, verification control document (VCD).** The table that assigns each requirement its verification method, level and evidence, and tracks its status to close-out (ECSS-E-ST-10-02).

**Vicarious calibration.** Calibration against ground or atmospheric targets of known radiance, as opposed to on-board sources.

**Water-leaving radiance.** The radiance emerging from below the sea surface, which carries the ocean-colour signal; a small fraction of the TOA radiance.

**Witness plate.** A sample surface exposed beside flight optics during AIT so that the contamination deposited on them can be measured.
