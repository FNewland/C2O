# Appendix B — Derivations

This appendix collects the derivations that the chapters use and cite, each with the independent check that the volume's scripts run on it. The numbers are those of `NUMBERS.md` (headline results H1–H6) and of the chapter number files `analysis/NUMBERS_chNN.md`; the scripts named in each section reproduce them. Symbols follow Appendix D.

## B.1 Imaging geometry on a spherical Earth

### B.1.1 Ground sample distance and the flat-Earth swath

A detector element of pitch $p$ behind optics of focal length $f$ subtends the instantaneous field of view $\mathrm{IFOV} = p/f$. At nadir from altitude $h$ it samples the ground at

$$\mathrm{GSD} = h\,\frac{p}{f}$$

and a line of $N_p$ pixels spans the full field $\mathrm{FOV} = 2\arctan(N_p p / 2f)$. On a flat Earth the swath is $2h\tan(\mathrm{FOV}/2)$. Because $\tan(\mathrm{FOV}/2) = N_p p/2f$ exactly, the flat-Earth swath equals $N_p \times \mathrm{GSD}$ identically, which is why SpaceCDF's camera geometry and the flat formula agree to the metre (Chapter 1, Worked Example 1.2).

For EOSAT-1 ($p$ = 5.5 µm, $f$ = 84.5 mm, $N_p$ = 8192, $h$ = 513 km): IFOV 65.09 µrad, GSD 33.39 m, FOV 29.856°, flat swath 273.5 km [H1].

### B.1.2 Spherical Earth

Place the Earth's centre O, the satellite S at distance $R_E + h$ and a ground point P at distance $R_E$. Let $\eta$ be the nadir angle at S and $\lambda$ the Earth-central angle between the sub-satellite point and P. The law of sines in triangle OSP gives the angle $\varepsilon$ at P between the local vertical and the line of sight, measured from the zenith:

$$\sin\varepsilon = \frac{R_E + h}{R_E}\,\sin\eta$$

and the angles of the triangle sum to π, so

$$\lambda = \varepsilon - \eta$$

The ground distance from nadir is $R_E\lambda$ and the swath is $2R_E\lambda$ evaluated at the half-field $\eta$ = 14.928°. The slant range follows from the law of sines again, $\rho = R_E\sin\lambda/\sin\eta$.

The cross-track GSD at the edge of the swath grows for two reasons: the range is longer than $h$, and the line of sight meets the ground obliquely. The footprint of one IFOV across track is

$$\mathrm{GSD}_{edge} = \mathrm{IFOV}\,\frac{\rho}{\cos\varepsilon}$$

For EOSAT-1: $\varepsilon$ = 16.16°, $\lambda$ = 1.234°, swath 274.3 km, slant range 532.4 km, edge cross-track GSD 36.1 m [H1; `00_baseline_check.py`].

**Check.** The spherical swath exceeds the flat one by 0.3 %, the expected curvature correction at a 15° half-angle; as $h/R_E \to 0$ the expression reduces to the flat formula (expand $\arcsin$ to first order).

## B.2 Line rate and along-track sampling

A circular orbit of radius $r = R_E + h$ has speed $v = \sqrt{GM/r}$, and its sub-satellite point moves over a non-rotating Earth at

$$v_g = v\,\frac{R_E}{r}$$

A pushbroom whose line period equals the time to move one GSD along track has the velocity-matched line rate $f_{line} = v_g/\mathrm{GSD}$. For EOSAT-1, $v$ = 7.6094 km/s, $v_g$ = 7.0423 km/s and the matched rate is 210.9 Hz; the configured 244 Hz, sized at a retired 450 km altitude, oversamples by 1.157, giving along-track samples of 28.9 m [H2]. Earth rotation adds or subtracts the eastward ground speed $\omega_E R_E\cos\phi$ projected on the track; at the equator the combined ground speed is 7.1170 km/s, a 1.1 % change (Chapter 2).

**Check.** Recomputing the configuration's data rate from its own line rate, $8192 \times 4 \times 12 \times 244$ = 95.9 Mbit/s, reproduces `payload.yaml data_rate_mbps: 96` [H2].

## B.3 Revisit from the coverage fraction

On each pass the swath covers a length of the equator equal to the swath width divided by the sine of the angle between the ground track and the equator, $w_{eq} = w/\sin\psi$. With $n$ daylight passes per day, the fraction of the equator covered per day is

$$F = \frac{n\,w_{eq}}{2\pi R_E}$$

and if the passes fall at uncorrelated longitudes the mean revisit is $1/F$ days. For EOSAT-1 the ground-track angle at the node, including Earth rotation, is 101.09°, so $w_{eq}$ = 279.6 km; with 15.24 daylight passes per day $F$ = 0.1064 and the mean revisit 9.40 days [H5].

**Check.** A ground-track simulation over 720 equatorial targets for 50 days gives 9.39 days (0.1 % difference); its 4-day minimum and 21-day maximum gaps sum to the 25-day repeat cycle of the 381-revolution track [H5; Chapter 2].

## B.4 The camera equation and the cone factor

### B.4.1 Etendue route

A Lambertian scene of spectral radiance $L_\lambda$ fills the field of a pixel of area $A_d = p^2$. The optics collect light within a cone of half-angle $\theta$ set by the working f-number, $\sin\theta \approx 1/(2N)$ for a paraxial lens. Radiance is conserved along a ray through a lossless system, so the power reaching the pixel is the radiance times the etendue $A_d\,\Omega_{proj}$, where the projected solid angle of a cone of half-angle $\theta$ is $\pi\sin^2\theta$. With transmittance $\tau$, band width $\Delta\lambda$, integration time $t$ and quantum efficiency $\eta_q$, the photo-electrons per pixel are

$$S = L_\lambda\,\Delta\lambda\;\frac{\pi}{4N^2}\;\tau\,p^2\,t\;\frac{\lambda}{hc}\;\eta_q$$

### B.4.2 Irradiance route and the exact cone factor

The image-plane irradiance from a uniform scene behind an aplanatic lens obeying the sine condition is $E = \pi L\tau\sin^2\theta$, where $\sin\theta = 1/(2N_w)$ with the working f-number defined from the sine of the marginal-ray angle. If instead $N$ is defined from the paraxial ratio $f/D$, so that $\tan\theta = 1/(2N)$, then $\sin^2\theta = 1/(1+4N^2)$ and

$$E = \frac{\pi L \tau}{1 + 4N^2}$$

The ratio of this to the paraxial $\pi L\tau/(4N^2)$ is $4N^2/(1+4N^2)$, 0.9691 at $N$ = 2.8.

**Checks.** (1) At 443 nm, $L_\lambda\Delta\lambda$ = 70.2 × 0.020 = 1.404 W m⁻² sr⁻¹ and the chain of factors gives 11 375 e⁻ by hand against the script's 11 374 e⁻. (2) The two routes differ by exactly the cone factor in every band [H3; Chapter 6].

## B.5 Signal-to-noise ratio of the linear camera model

EMVA 1288 models a linear camera by a quantum efficiency, a system gain $K$ (DN per electron), a dark noise $\sigma_d$ (electrons) and the quantisation noise of an ideal ADC, $\sigma_q^2 = 1/12$ DN² [EMVA1288-L, Eq. 21]. In electrons, with signal $S$, dark signal $D$ and read noise $\sigma_r$,

$$\mathrm{SNR} = \frac{S}{\sqrt{S + D + \sigma_r^2 + \sigma_q^2/K^2}}$$

The shot-noise limit is $\sqrt{S}$ and the read-noise limit $S/\sigma_r$. Averaging $n$ pixels with uncorrelated noise raises the SNR by $\sqrt{n}$; EOSAT-1's 300 m and 1 km aggregates use $n$ = 81 and 897 [H3].

**Check.** With read noise and dark set to zero the expression tends to $\sqrt{S}$: 106.7 at 443 nm against the full model's 103.8, and 45.2 against 39.5 at 865 nm, where read noise matters [H3]. Chapter 14 shows that the √n law holds for instrument noise but not for scene texture correlated over several pixels (Worked Example 14.2).

## B.6 Transfer functions of the imaging chain

### B.6.1 Diffraction by a circular pupil

The optical transfer function of an aberration-free circular pupil is the normalised autocorrelation of the pupil. For two unit discs displaced by $2s$ (with $s = \nu/\nu_c$ and cut-off $\nu_c = 1/(\lambda N)$), the overlap area is that of two circular segments, and normalising by π gives

$$\mathrm{MTF}_{diff}(s) = \frac{2}{\pi}\left[\arccos s - s\sqrt{1 - s^2}\right]$$

At EOSAT-1's detector Nyquist frequency $\nu_N = 1/(2p)$ = 90.91 cycles/mm the normalised frequency is $s = \lambda N/(2p) = Q/2$; the MTF is 0.857, 0.819, 0.786 and 0.722 at 443, 560, 665 and 865 nm [H4].

**Check.** A numerical autocorrelation of a sampled pupil agrees to 10⁻⁴ [H4]; Chapter 13's direct overlap integral gives 0.8568 and 0.7220 against 0.8567 and 0.7219 [NUMBERS_ch13 U1].

### B.6.2 Defocus

A focal-plane displacement $\Delta z$ adds a wavefront error $W(\rho) = W_{020}\rho^2$ over the normalised pupil radius $\rho$, with

$$W_{020} = \frac{\Delta z}{8N^2}$$

in units of length (divide by λ for waves). The quarter-wave criterion $W_{020} \le \lambda/4$ gives the depth of focus $\Delta z \le \pm 2\lambda N^2$: ±6.95 µm at 443 nm and ±13.56 µm at 865 nm. The MTF with defocus is the magnitude of the overlap integral of two displaced pupils carrying the phase $2\pi W(\rho)/\lambda$; the phase difference across the overlap is linear in the pupil coordinate, which is why defocus removes contrast at mid frequencies first.

**Check.** At the quarter-wave depth of focus the script finds $W_{020}$ = 0.250 waves in both bands, and the Nyquist MTF falls to 0.952 (443 nm) and 0.865 (865 nm) of its in-focus value [NUMBERS_ch13 U1].

### B.6.3 Detector aperture, smear and jitter

A square pixel of width $p$ integrates the image over its area; its transfer function is the Fourier transform of a rectangle,

$$\mathrm{MTF}_{det}(\nu) = \left|\frac{\sin(\pi p\nu)}{\pi p\nu}\right|$$

equal to 2/π = 0.637 at Nyquist. Linear motion of the image by a distance $d$ during the integration is a second rectangle along the motion, $\mathrm{MTF}_{smear} = |\sin(\pi d\nu)/(\pi d\nu)|$; EOSAT-1's 4.098 ms integration at the matched ground speed smears 0.864 pixel and gives 0.720 at Nyquist along track [H4]. Random line-of-sight jitter with a Gaussian distribution of standard deviation $\sigma_j$ (in image-plane length) blurs with a Gaussian point spread whose transform is

$$\mathrm{MTF}_{jit}(\nu) = \exp\left(-2\pi^2\sigma_j^2\nu^2\right)$$

At $\sigma_j$ = 0.1 pixel and Nyquist this is $\exp(-2\pi^2 \times 0.01 \times 0.25)$ = 0.952 [H4; assumption A-02].

**Checks.** The detector MTF at Nyquist is exactly 2/π; the smear MTF tends to 1 as $t \to 0$; the jitter MTF tends to 1 as $\sigma_j \to 0$ [H4].

### B.6.4 The system MTF

For a linear, shift-invariant chain the system MTF is the product of the component MTFs. Across track at Nyquist EOSAT-1's product is diffraction × detector × jitter × aberration (0.75, assumption A-01), 0.389 to 0.328 from 443 to 865 nm; along track the smear term lowers it to 0.280–0.236 [H4; Chapter 7].

## B.7 Geolocation from pointing

A pointing error $\delta$ moves the nadir image by $h\tan\delta$ on the ground. For FINE_POINT's 0.007° (1σ) this is 62.7 m, 1.88 GSD; the ratio to the GSD equals $\delta/\mathrm{IFOV}$, as it must [H6]. The capture gate of 0.05° gives 447.7 m and the manual's 0.5° imaging constraint 4476.9 m [NUMBERS_ch14 G1].

**Check.** The small-angle form $h\delta$ and the tangent agree to 0.1 m at these angles.

## B.8 Cooler authority

A cooler that delivers a fixed fraction $\eta$ of the Carnot coefficient of performance lifts $Q_c = \eta P\,T_c/\Delta T$ with input $P$ at cold temperature $T_c = T_h - \Delta T$. In steady state it carries a parasitic leak $UA\,\Delta T$ and a load $Q_L$. Equating,

$$\eta P\,\frac{T_h - \Delta T}{\Delta T} = UA\,\Delta T + Q_L$$

and multiplying by $\Delta T$ gives the quadratic $UA\,\Delta T^2 + (Q_L + \eta P)\Delta T - \eta P T_h = 0$, whose positive root is the achievable lift, as implemented in the simulator's `tcs_basic._fpa_achievable_lift_k`. For EOSAT-1 it gives 32.35 K at a +12 °C sink idle and 31.24 K imaging [NUMBERS_ch12 T1].

The optimum-current coefficient of performance of a thermoelectric module with figure of merit $ZT$ is

$$\mathrm{COP_{max}} = \frac{T_c}{\Delta T}\,\frac{\sqrt{1+ZT} - T_h/T_c}{\sqrt{1+ZT} + 1}$$

0.870 at $ZT$ = 0.73 across 27 K below +12 °C.

**Checks.** Substituting each root back into the heat balance leaves a residual below 10⁻¹⁴ W; as $ZT \to \infty$ the thermoelectric COP tends to the Carnot value (ratio 0.998 at $ZT$ = 10⁶) [NUMBERS_ch12 T1–T2].

## B.9 Thermal defocus of a lens in a barrel

The barrel's expansion $\alpha_b$ moves the detector by $\alpha_b f\,\Delta T$; the lens's thermal focal coefficient $\kappa = (1/f)\,\mathrm{d}f/\mathrm{d}T$ moves the focus by $\kappa f\,\Delta T$. For a thin element of glass with expansion $\alpha_g$ and index $n$, differentiating the lensmaker's equation $1/f = (n-1)(1/R_1 - 1/R_2)$ with radii that scale as $1 + \alpha_g\Delta T$ gives

$$\kappa = \alpha_g - \frac{\mathrm{d}n/\mathrm{d}T}{n - 1}$$

The defocus is $\Delta z = f(\alpha_b - \kappa)\Delta T$, zero for a matched barrel. Chapter 12 finds that EOSAT-1's focus budget leaves a thermal remainder of 5.31 µm at 443 nm and so requires $|\alpha_b - \kappa| \le$ 4.66 ppm/K over the predicted 27 K range [NUMBERS_ch12 D1–D3].

## B.10 Baffle length for a given exclusion angle

A straight baffle of length $L$ in front of a front element of diameter $D_f$ passes the full field of half-angle $\theta_h$ if its aperture radius is $D_f/2 + L\tan\theta_h$. A parallel beam at angle $\theta_s$ entering at the far edge of the aperture shifts sideways by $L\tan\theta_s$ before reaching the lens plane; it misses the front element if that shift exceeds the aperture radius plus the element radius:

$$L\tan\theta_s \ge D_f + L\tan\theta_h \quad\Longrightarrow\quad L \ge \frac{D_f}{\tan\theta_s - \tan\theta_h}$$

For EOSAT-1 ($D_f$ = 56.3 mm from the Chapter 3 layout, $\theta_h$ = 14.928°) the length is 181.2 mm at 30°, 76.8 mm at 45°, 53.6 mm at 52.81° and 25.9 mm at the Earth's limb, 67.74° [NUMBERS_ch12 B3–B4].

**Check.** Sampling rays across the aperture in the plane of incidence finds the element lit at 0.99 $L$ and dark at 1.01 $L$ at every angle tested.

## B.11 Random-vibration response (Miles' equation)

A single-degree-of-freedom system of natural frequency $f_n$ and amplification $Q = 1/(2\zeta)$, base-excited by a random acceleration of spectral density $W(f)$ that is flat near $f_n$, responds with mean-square acceleration

$$\overline{\ddot x^2} = \int_0^\infty |H(f)|^2\,W(f)\,\mathrm{d}f \approx W(f_n)\,f_n\,\frac{\pi Q}{2}$$

because the integral of the transmissibility squared over frequency is $\pi f_n Q/2$ for light damping. Hence $g_{rms} = \sqrt{(\pi/2) f_n Q W(f_n)}$. At EOSAT-1's protoflight level (0.04 g²/Hz from the GEVS workmanship spectrum near 300 Hz) and $Q$ = 10, the imager's response at 300 Hz is 13.73 grms, 41.2 g at 3σ [NUMBERS_ch12 S2].

**Check.** The exact integral of the SDOF transmissibility over the full spectrum, computed by the C2O tool `testlevels`, gives 13.74 grms; the two agree to 0.1 % at 200 and 300 Hz and to 1.2 % at 100 Hz, where the spectrum is not flat across the resonance.

## B.12 Precision of a fitted trend

A degradation is estimated as the slope of a least-squares straight line through $N$ measurements $y_i$ at times $t_i$, each with independent noise $\sigma_1$. The slope estimator is $\hat b = \sum (t_i - \bar t)(y_i - \bar y)/\sum (t_i - \bar t)^2$, a linear combination of the $y_i$ with weights $(t_i - \bar t)/\sum(t_i - \bar t)^2$, so its variance is

$$\sigma_b^2 = \frac{\sigma_1^2}{\sum_i (t_i - \bar t)^2}$$

For monthly views over $T$ years the sum grows as $N T^2/12$, so the slope uncertainty falls as $T^{-3/2}$. With $\sigma_1$ = 1 % it is 1.003, 0.354 and 0.193 % per year after one, two and three years, and a 0.5 % per year degradation is detected at 2σ after 31 months [NUMBERS_ch14 C3; Chapter 10 §10.5.1].

**Check.** A Monte Carlo of 4000 synthetic series gives 0.993, 0.354 and 0.193 % per year.

## B.13 Guard-banded acceptance

A measured value $M$ with relative standard uncertainty $u$ is accepted against a lower limit $M_{req}$ with a guard band of $k$ standard uncertainties if

$$M \ge M_{req}(1 + k u)$$

The probability of accepting an item whose true value lies at the limit is then the one-sided tail beyond $k$ standard deviations, 2.28 % for $k$ = 2 (`ch13_test_uncertainty.py` U4). For a bench MTF with 2 % measurement and 1 % collimator uncertainty, $u$ = 2.24 % and the static bench requirement of 0.2919 derived from PLR-08 becomes an acceptance limit of 0.3049 [NUMBERS_ch13 U4].

## B.14 Variance from an image pair

EMVA 1288 estimates the temporal variance of a pixel population from two images $y_A$ and $y_B$ taken at the same exposure, so that fixed-pattern non-uniformity cancels in the difference [EMVA1288-L, §2.5]:

$$\sigma_y^2 = \frac{1}{2M}\sum_{m=1}^{M}(y_A - y_B)_m^2 - \frac{1}{2}(\bar y_A - \bar y_B)^2$$

For Gaussian noise the relative standard deviation of this estimate from $M$ pixels is $\sqrt{2/(M-1)}$: 0.01563 for 8192 pixels and 0.00195 for a block of 524 288. The photon-transfer method plots $\sigma_y^2$ (less the dark variance) against the mean signal; the slope over 0–70 % of saturation is the system gain $K$.

**Check.** A Monte Carlo with Poisson shot noise, Gaussian read noise and 12-bit quantisation gives 0.01592 for 8192 pixels and recovers $K$ to −0.039 % [NUMBERS_ch13 P2].
