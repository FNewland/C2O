# P1 Optical Payloads — EOSAT-1 extensions

EOSAT-1's configuration defines the imager's **geometry** (8192 px × 5.5 µm on an 84.5 mm focal length,
12 bit, four bands at 443/560/665/865 nm), its **thermal** behaviour (FPA cooled to −15 °C by a 15 W
cooler), its **power, mass and envelope** (Simera Sense TriScape100 analogue: 5.5 W / 2.4 W, 1.1 kg),
its **modes, calibration hardware** (shutter, lamp, filter wheel) and its **data handling** (CCSDS-123
default, 20 000 MB store). It does not define an aperture, an optical form, detector noise, optical
transmittance or an image-quality budget, so a textbook on optical payloads must add them. Each value
below is defined once here, marked `[EXTENSION X-nn]` where first used in the text, and kept
consistent with `sim/configs/eosat1/`. Numbers computed from them come from
`analysis/00_baseline_check.py` (see `NUMBERS.md`).

Values that are only analysis allocations (not hardware properties) are labelled ASSUMPTION and stay
inside the volume; they are not proposed for the simulator.

| ID | Item | Proposed value | Status |
|---|---|---|---|
| X-01 | Optical form | Refractive, wide-field lens, ~10 elements in 2 groups, image-space near-telecentric, radiation-tolerant glasses | EXTENSION |
| X-02 | Working f-number, aperture | N = 2.8, D = 30.2 mm (f = 84.5 mm from config) | EXTENSION |
| X-03 | Detector architecture | One silicon die, four parallel linear arrays (one per band) of 8192 × 5.5 µm pixels, strip filters bonded over the die, line-to-line spacing to be set in Ch. 8 | EXTENSION |
| X-04 | Detector parameters | QE 0.45 / 0.60 / 0.58 / 0.30 at 443/560/665/865 nm; read noise 25 e⁻ rms; full well 40 000 e⁻; dark signal 200 e⁻/s at −15 °C | EXTENSION |
| X-05 | In-band optical transmittance (lens × filter) | 0.65 / 0.72 / 0.72 / 0.70 | EXTENSION |
| X-06 | Band widths | 20 / 35 / 30 / 40 nm (manual 06 §2.1) | reconciliation |
| X-07 | Nominal integration time | Full line period at the configured 244 Hz = 4.098 ms; the simulator's commanded default of 2.0 ms is treated as a reduced-dwell setting | reconciliation |
| X-08 | Dynamic-range policy | Linear to full well at Ltyp-class radiances; saturation accepted above about 2.7 × Ltyp(443) on clouds and bright land at the nominal dwell | EXTENSION (open question Q3) |
| X-09 | On-board calibration set | Use the existing shutter (dark), lamp (relative flat field) and filter wheel; no solar diffuser; lunar views by spacecraft manoeuvre as the long-term stability reference | EXTENSION |
| A-01 | Residual aberration + fabrication MTF factor at Nyquist | 0.75 | ASSUMPTION |
| A-02 | High-frequency line-of-sight jitter within one dwell | 0.10 px rms (6.5 µrad) | ASSUMPTION |

## X-01 Optical form

**Proposed.** A refractive lens of the wide-angle photographic class: about ten elements, a central
stop, near-telecentric image space (chief-ray angle on the focal plane kept small so that the bonded
strip filters see near-normal incidence across the 29.856° field), radiation-tolerant ("cerium-doped"
class) glasses for the elements that face the space environment, titanium or invar-matched barrel for
athermal focus.

**Reasoning.** The config fixes f = 84.5 mm and a 45.06 mm line image (8192 × 5.5 µm), so the
instrument needs a full field of 29.856° with a working f-number near 3 (X-02). That combination is
the field of a medium-telephoto lens covering a full-frame (43 mm diagonal) sensor, a class with many
commercial designs. Reflective telescopes (Cassegrain, three-mirror anastigmat as on Landsat OLI
[KNIGHT2014]) make sense for long focal lengths and narrow fields; at 84.5 mm and 30° a three-mirror
off-axis design would be larger than the 1.5U envelope that the TriScape100 analogue occupies, and an
on-axis two-mirror design cannot correct a 30° field. Chapter 3 carries this as a weighted trade
(refractive / catadioptric / off-axis TMA) with sensitivity, so the choice is argued in the text.

**Source.** Paraxial and aberration background [MIT-2.71], [OPENSTAX-UP3]; the design itself is
built and checked in the open ray-tracer [RAYOPTICS]; trade criteria from the series' trade-study
method (D1 Ch. 4).

**Consistency.** Uses only the config's f, pitch and pixel count. Fits within the
98.3 × 98.3 × 176.5 mm envelope of the TriScape100 analogue named in `eps.yaml`/`tcs.yaml`
[SIMERA-TS100]; a 30.2 mm aperture lens with a 45 mm image field and the FPA/cooler is expected to
fit, to be confirmed by the layout in Ch. 3 (open question Q2 if not).

## X-02 Working f-number and aperture

**Proposed.** N = 2.8, entrance-pupil diameter D = f/N = 30.2 mm.

**Reasoning.** At the nominal dwell (X-07) the four bands reach SNR 40–132 at the IOCCG typical
radiance at full resolution, and the 1 km aggregate exceeds the IOCCG-13 SNR specification in every
band (`NUMBERS.md` H3). At N = 4 the signal falls to (2.8/4)² = 0.49 of these values: the 1 km
aggregates would still meet the specification, but the full-resolution SNR, already read-noise
affected at 865 nm, falls by roughly a third and the 300 m aggregates move further below the
1000-class target. The N = 2.0–5.6 sweep in `analysis/03_fnumber_trade.py` (Ch. 3) will put numbers
on this. Diffraction at N = 2.8 still leaves 0.72–0.86 of
contrast at the detector Nyquist frequency (H4), so the system is detector-limited (Q = λN/p =
0.23–0.44), which is the normal regime for a wide-field ocean imager. Chapter 3 shows the SNR–MTF–size
trade over N = 2.0–5.6.

**Source.** IOCCG-13 Table 4.1 for Ltyp and SNR-spec; diffraction MTF of a circular pupil
[OPENSTAX-UP3], cross-checked numerically in the script.

**Consistency.** f is unchanged; the FOV, GSD and swath in `payload.yaml`, `geometry.yaml` and
`planning/planner.yaml` are unaffected by the aperture.

## X-03 Detector architecture

**Proposed.** One silicon die carrying four parallel linear arrays of 8192 pixels at 5.5 µm, one per
band, with strip interference filters bonded over the arrays, read out as a pushbroom.

**Reasoning.** The manual (06 §2) calls the detector a "CCD linear array" and the model treats the
four bands as simultaneous lines (`data_rate = 8192 × 4 × 12 × line_rate`). Four arrays on one die
with strip filters is the simplest arrangement that matches both and keeps band-to-band registration
a fixed, calibratable along-track offset. The filter wheel commanded by `PAYLOAD_SELECT_FILTER` is
then read as a calibration/neutral-density wheel ahead of the lens, not as the band selector, which
is consistent with all four bands being captured at once. The line-to-line spacing, and the time
delay it implies between bands, is a Chapter 8 design result. Whether the die is CCD (as the manual
says) or CMOS is left as open question Q4; no public datasheet for an 8192 × 5.5 µm multi-line sensor
was verified in this pass, so no part is named.

**Consistency.** Pixel count, pitch and bit depth unchanged. The manual's 4-band, simultaneous
pushbroom description is preserved.

## X-04 Detector parameters

**Proposed.** QE 0.45 (443 nm), 0.60 (560 nm), 0.58 (665 nm), 0.30 (865 nm); read noise 25 e⁻ rms;
full well 40 000 e⁻; dark signal 200 e⁻/s per pixel at −15 °C.

**Reasoning.** Representative of front-illuminated silicon linear sensors with 5.5 µm pixels: QE peaks
in the green-red and falls in the NIR because the absorption depth exceeds the epitaxial thickness.
At 4.1 ms the dark signal is under 1 e⁻ and its shot noise is negligible against 25 e⁻ read noise;
this is consistent with EOSAT-1's choice to cool to −15 °C (the cooler's main benefit is the
temperature stability of dark offset and gain, and margin against radiation-induced dark-current
growth over life, which Chapter 5 computes). The SNR model and the photon-transfer method used to
measure these parameters are those of [EMVA1288-L].

**Consistency.** The quantisation step (40 000 e⁻ / 4096 DN ≈ 9.8 e⁻/DN) fits the 12-bit
`bits_per_pixel`. FPA temperature and its −1 K/+5 K readiness band are the config's (`tcs.yaml`
`fpa_envelope`); nothing here changes them.

## X-05 Optical transmittance

**Proposed.** Lens × filter in-band transmittance 0.65 / 0.72 / 0.72 / 0.70.

**Reasoning.** Reflection losses at about twenty AR-coated surfaces, internal glass absorption
higher in the blue, and interference-filter peak transmittance of 0.8–0.9. Kept as an extension
because Chapter 6 derives it as a budget.

**Consistency.** No config value is affected.

## X-06 Band widths (reconciliation, not new)

The manual (06 §2.1) gives 20 / 35 / 30 / 40 nm. `payload_basic.py` (`_BANDS`) carries
20 / 20 / 20 / 40 nm. P1 uses the manual values, which are the published instrument description, and
records the disagreement in `NUMBERS.md` for the editor. The 560 nm centre is close to the 555 nm band
of IOCCG-13; P1 uses the 555 nm Ltyp for it and says so.

## X-07 Nominal integration time (reconciliation)

The configured line rate is 244 Hz (line period 4.098 ms), set at the retired 450 km altitude. The
velocity-matched rate at 513 km is 210.9 Hz (dwell 4.741 ms). P1 takes the full configured line
period, 4.098 ms, as the nominal integration: it uses the config's own line rate and gives 0.86 px of
along-track smear. The simulator's commanded default of 2.0 ms (`PAYLOAD_SET_INTEGRATION_TIME`) is
discussed as a reduced-dwell setting; its SNR is also reported (H3). If the owner re-derives the line
rate for 513 km (the open item in `payload.yaml`), the nominal dwell becomes 4.741 ms and every H3
signal scales by 1.157.

## X-08 Dynamic-range policy

**Proposed.** The gain is set so that Ltyp-class ocean radiances use 20–45 % of full well at the
nominal dwell; radiances above about 2.7 × Ltyp at 443 nm (and lower multiples in the other bands)
saturate. At IOCCG-13's Lmax the signal would be 2.7–8.5 × full well (H3), so clouds and bright land
saturate.

**Reasoning.** An ocean-colour instrument must not saturate on the ocean; meeting Lmax without
saturation at this dwell would cost a factor 3–9 in full well or a dual-gain readout. Accepting
saturation over clouds is a design decision with operational consequences (stray light and
"bright-target recovery" next to clouds), so it is raised as open question Q3 rather than settled
here.

## X-09 On-board calibration set

**Proposed.** Dark frames with the existing shutter, relative flat field with the existing lamp
(`PAYLOAD_CAL_LAMP`), the filter wheel as a neutral-density/closed position, no solar diffuser, and
monthly lunar views by spacecraft pitch manoeuvre as the long-term stability reference.

**Reasoning.** Lamp, lunar, diffuser and spectral methods are reviewed in [IOCCG-14]; the large
missions use lamps plus diffusers [MARKHAM2014], [GASCON2017]. A diffuser does not fit a 6U payload
of this envelope without a mechanism; the lunar method needs no hardware and uses the attitude modes
EOSAT-1 already has (INERTIAL). Absolute calibration then rests on pre-flight calibration and
vicarious sites [BOUVET2019].

**Consistency.** Uses only commands and modes already in the config (`PAYLOAD_START_CALIBRATION`
modes 0–2, `PAYLOAD_CYCLE_SHUTTER`, `PAYLOAD_CAL_LAMP`, `PAYLOAD_SELECT_FILTER`, AOCS INERTIAL).

## A-01 and A-02 (analysis allocations)

A-01: residual aberration and fabrication MTF factor 0.75 at Nyquist, to be replaced by the
ray-traced design value in Ch. 4. A-02: 0.10 px rms jitter within one dwell, an allocation that
Chapter 7 passes to S4 as a requirement; it is not derived from `aocs.yaml`, whose
`pointing_sigma_deg` describes the closed-loop pointing error (used in H6 for geolocation), not
high-frequency jitter.


---

# Chapter extension notes (merged at review, 2026-12-03)


The chapter passes proposed refinements and additions in `analysis/EXTENSIONS_ch02.md` … `EXTENSIONS_ch12.md`, appended below by chapter (headings demoted, finding identifiers converted to final numbers). Appendix A, Table A.2, gathers them under final identifiers: Chapter 11's provisional X-10 to X-12 and A-11 are kept as X-10 to X-12 and A-05, and Chapter 12's X-12a to X-12d become X-13 to X-16. The per-chapter files stay in `analysis/`.


## Chapter 2 (from `analysis/EXTENSIONS_ch02.md`)

## P1 Chapter 2 — EOSAT-1 values introduced (for the editor)

No new hardware extension. Two analysis assumptions used in the geolocation budget (WE 2.5), proposed as
interface values for the owning volumes; they stay ASSUMPTIONS inside P1 until those volumes confirm them.

| ID (provisional) | Item | Value | Basis | Owner |
|---|---|---|---|---|
| A-03 | Orbit position knowledge used for geolocation | 10 m (1σ) | GPS-class on-board navigation; `aocs.yaml`/`obdh.yaml` give no position accuracy | S5 |
| A-04 | Line time-tag error | 1 ms (1σ), GPS-disciplined clock | a free-running 12 ppm clock (`obdh.yaml clock_drift_ppm_nominal`) reaches one GSD of along-track error 395 s after a correction | S6, S7 |

Consistency: neither changes a config value. The star-tracker terms are taken from `aocs.yaml` as configured.


## Chapter 3 (from `analysis/EXTENSIONS_ch03.md`)

## P1 Chapter 3 — EOSAT-1 values introduced (for the editor)

Refinements of existing extensions; no new IDs.

| ID | Refinement | Value | Where argued |
|---|---|---|---|
| X-01 | Paraxial layout behind the refractive form | Two positive groups, f1 = 120 mm, f2 = 60 mm, 94.79 mm apart, stop 34.79 mm behind group 1 at the front focal plane of group 2 (image-space telecentric); BFD 17.75 mm; track 112.5 mm; clear apertures 56.3 / 51.4 mm; stop Ø 21.4 mm for a 30.2 mm entrance pupil | Ch. 3 §3.2, Fig. 3.1; `ch03_first_order.py` |
| X-01 | Chief-ray angle requirement on the lens | ≤ 5° over the field (665 nm filter shift ≤ 1.91 nm over the F/2.8 cone with n* = 2.0) | Ch. 3 §3.2.3, Table 3.2 |
| X-01 | Trade record | R 4.10, C 2.95, T 2.95; R wins under all ±20 % weight changes | Ch. 3 §3.4, `ch03_trade.py` |
| X-02 | Lower bound on N from PLR-06 | N ≥ 2.65 at 4.098 ms (Ltyp(560) at half full well) | Ch. 3 §3.5, `ch03_fnumber_trade.py` |

Assumptions used (P1-internal): interference-filter effective index n* = 2.0 (Ch. 8 replaces with the vendor
value); last-element-to-image distance 20 mm; Cassegrain comparison with an F/1 primary and the image 15 mm
behind the primary vertex.


## Chapter 4 (from `analysis/EXTENSIONS_ch04.md`)

## P1 Chapter 4 — EOSAT-1 values introduced (for the editor)

| ID | Item | Value | Status | Where argued |
|---|---|---|---|---|
| X-01 (refinement) | Lens wavefront-error budget | ≤ 60 nm RMS total over the field, all bands: design 30, fabrication 35, alignment 30, environment 25 nm (RSS 60.4) | EXTENSION (requirement on the lens supplier) | Ch. 4 §4.3.2, `ch04_wfe_budget.py` |
| X-01 (refinement) | Barrel material | Titanium (Ti-6Al-4V class); aluminium allows only ±2.1 K for half the 443 nm DOF | EXTENSION | Ch. 4 §4.5.2 |
| X-01 (refinement) | Colour correction | Apochromatic over 443–865 nm; fallback: per-band strip-filter substrate thickness (≈745 µm difference for a 235 µm achromat secondary spectrum) | EXTENSION, finding P1-DR-04 | Ch. 4 §4.2.2 |
| A-01 | Aberration MTF factor at Nyquist | Kept at 0.75: the 60.4 nm budget gives mean factors 0.82–0.88 and, in the field-dependent allocation model, ≥ 0.757 at the field edge | ASSUMPTION retained, now backed by a budget | Ch. 4 §4.3.2, §4.6 |
| — | Focus tolerance | ±10.1 µm for ≤ 10 % MTF loss at Nyquist in all bands; ±3.45 µm allocated to thermal defocus (half the 443 nm quarter-wave DOF) | P1 allocation | Ch. 4 §4.5 |
| — | Lens bulk temperature stability (to S2) | ±8.6 K about the focus-setting temperature (titanium barrel) | interface requirement | Ch. 4 WE 4.4 |
| — | Distortion | Known to 0.1 px and stable to 0.1 px over the field (0.0244 % at the edge = 1 px) | interface requirement to ground processing | Ch. 4 §4.2.3 |

Assumptions used (P1-internal, to be verified against an open glass catalogue): crown α = 7.1e−6 /K,
dn/dT = 1.7e−6 /K, n = 1.517; Sellmeier coefficients of N-BK7 / F2 type; aluminium 23.6e−6 /K, titanium
8.6e−6 /K; filter substrate index 1.46. The open catalogue page could not be fetched in this pass (the
request needed approval that was not available).


## Chapter 6 (from `analysis/EXTENSIONS_ch06.md`)

## P1 — EOSAT-1 extension changes from Chapter 6 (pass 1, for the editor)

### X-08 Dynamic-range policy — correction of the saturation multiple

**Current text (EOSAT1_EXTENSIONS.md X-08).** "saturation accepted above about 2.7 × Ltyp(443) on clouds and
bright land"; "radiances above about 2.7 × Ltyp at 443 nm (and lower multiples in the other bands) saturate";
"Ltyp-class ocean radiances use 20–45 % of full well".

**Finding.** 2.69 is the IOCCG Lmax signal expressed in full wells at 443 nm (`NUMBERS.md` H3 "Lmax / full
well"), not a multiple of Ltyp. Computed in `ch06_radiometry.py` block R4, the saturation radiance at the
4.098 ms dwell is 246.9 / 75.6 / 76.8 / 88.1 W m⁻² µm⁻¹ sr⁻¹, i.e. **3.52 / 2.23 / 4.80 / 19.57 × Ltyp** at
443/560/665/865 nm, and 2.44 / 1.45 / 2.02 / 5.50 × IOCCG-13 Lhigh. Well fill at Ltyp is 28.4 / 44.9 / 20.8 /
5.1 %, so "20–45 %" holds for the visible bands only.

**Proposed replacement text.** "Linear to full well at Ltyp-class radiances (well fill 21–45 % in the visible,
5 % at 865 nm). Saturation at the nominal dwell occurs above 3.5 / 2.2 / 4.8 / 19.6 × Ltyp (443/560/665/865 nm);
no band saturates below IOCCG-13 Lhigh (margin ≥ 1.45), all bands saturate at Lmax (2.7–8.5 full wells)."

**Consistency.** No config value changes; open question Q3 stands.


## Chapter 8 (from `analysis/EXTENSIONS_ch08.md`)

## P1 — EOSAT-1 extension values defined in Chapter 8 (pass 1, for the editor)

All values below complete extension X-03 (detector architecture), which left the line spacing "to be set
in Ch. 8", and add two filter requirements to X-01/X-03. None changes `sim/`.

| ID (proposed) | Item | Value | Status | Basis |
|---|---|---|---|---|
| X-03a | Band-line spacing on the die | 165.0 µm = 30 px (four lines span 500.5 µm) | EXTENSION | s ≥ g/N + w_dead = 107.1 + 50 = 157.1 µm, rounded up to a multiple of 5 px (`ch08_spectral.py` S4) |
| X-03b | Filter-to-die air gap | 0.30 mm | EXTENSION (design assumption) | Typical bonded strip-filter assembly; sets the 107 µm footprint at f/2.8 |
| X-03c | Masked dead zone between strips | 50 µm, blackened | EXTENSION (design assumption) | Bond line / coating edge; also limits inter-band stray light |
| X-01a | Image-space chief-ray angle at the field edge | ≤ 5° | EXTENSION (requirement on the lens) | Keeps the across-swath filter shift ≤ 2 % of band width and ≤ 0.35 % in radiance (Table 8.2); Ch. 3's paraxial model is telecentric (0°) |
| X-03d | 865 nm strip-filter blocking, 400–700 nm | average transmittance ≤ 1.3 × 10⁻⁴ (≤ 1.55 × 10⁻⁴ of peak) | EXTENSION (requirement) | 1 % radiometric error for an ocean Ltyp spectrum (Worked example 8.3) |
| — | Band order on the die (along track) | 443, 560, 665, 865 nm | EXTENSION (layout choice) | Fig 8.3; any order works, delays scale with separation |

**Consequences recorded.** Band delay 142.2 ms per spacing (34.71 lines at 244 Hz, non-integer: resampling
required); Earth-rotation cross-track offset 1.94 px per spacing at the equator, removed in processing or by
yaw steering; registration residual 0.121 px (1σ) with GPS altitude, 0.213 px with TLE altitude only.

**Interaction with other extensions.** X-06 band widths are unchanged pending finding P1-DR-07. The filter
wheel commanded by `PAYLOAD_SELECT_FILTER` remains a calibration/neutral-density wheel (X-03, X-09); Ch. 8
§8.2.3 shows why it cannot select bands (14.08 km of ground motion per 2 s step).


## Chapter 10 (from `analysis/EXTENSIONS_ch10.md`)

## EXTENSIONS proposed in Chapter 10 (for the editor to merge into EOSAT1_EXTENSIONS.md)

Pass 1, 2026-12-01. These refine X-09 (on-board calibration set); they add no hardware.

| ID (provisional) | Item | Proposed value | Status | Basis |
|---|---|---|---|---|
| X-09a | In-flight calibration calendar | Dark lines (one 15 s dark phase) at the start of every imaging session or daily; lamp flat field weekly and after any payload thermal/power event; lunar scan monthly at a fixed phase angle; vicarious match-ups at every opportunity; lamp linearity steps quarterly | EXTENSION | Ch. 10 §10.5; IOCCG-13 §4.10.2 (gain trending mandatory) |
| X-09b | Lunar scan profile (interface requirement to S4) | Constant body rate about the cross-track axis, 0.1–0.91 deg/s (0.910 deg/s gives square sampling at 244 Hz), held over a 1–6 s crossing, with a rate-stability figure derived from a 1 % per-view repeatability goal | EXTENSION / interface to S4 (P1-DR-11) | Ch. 10 WE 10.2, §10.5.1 |
| X-09c | Commissioning linearity set | 0.35 / 0.7 / 1.4 ms over a bright site (all bands 6.5–86.4 % of full well at 0.40 reflectance, 30 deg SZA), replacing 1.0 / 2.0 / 4.0 ms in COM-011 Step 8 | EXTENSION, proposed change to O1/sim procedure (P1-DR-12) | Ch. 10 WE 10.4 |
| X-09d | Dark acceptance criterion | Temporal std within 20 % of the pre-flight photon-transfer read noise; mean within a stated tolerance of the pre-flight offset; the existing 100 DN / 10 DN limits kept as gross-failure screens | EXTENSION, proposed change to COM-011 Step 4 (P1-DR-10) | Ch. 10 WE 10.1 |

Consistency: uses only commands and modes in the configuration, except X-09b, which needs an AOCS scan
capability that `aocs.yaml` does not list (S4 owns).


## Chapter 11 (from `analysis/EXTENSIONS_ch11.md`)

## EXTENSIONS proposed in Chapter 11 (for the editor to merge into EOSAT1_EXTENSIONS.md)

Pass 1, 2026-12-01.

| ID (provisional) | Item | Proposed value | Status | Basis |
|---|---|---|---|---|
| X-10 | Definition of the 4 MiB courseware image (open question Q6) | A four-band 300 m aggregate (9 x 9 binning, 910 px across, 16-bit samples) of 576 binned lines, 150 km x 273 km; alternative definition a 836 x 836 px full-resolution crop (27.9 km square). `image_size_mb` unchanged | EXTENSION (proposal for Q6) | Ch. 11 Table 11.1 |
| X-11 | Default compression mode | CCSDS 123 near-lossless with absolute error limit 1 DN (about 0.4 x read noise): ratio about 2.8 over ocean, 1.9 over land, 4.6 over saturated cloud; SNR loss 0.26 % at 443 nm, 1.17 % at 865 nm. Larger limits for quick-look products only | EXTENSION, proposed change to manual 06 §2.3 and the simulator's scene ratio model (P1-DR-14) | Ch. 11 WE 11.1 |
| X-12 | Payload data interface | SpaceWire at >= 120 Mbit/s for packed 12-bit samples (200 Mbit/s link suggested) | EXTENSION | Ch. 11 §11.1.2; ECSS-E-ST-50-12; SIMERA-TS100 offers SpaceWire |
| A-11 | Image-product packetisation (analysis assumption, S7 owns) | 1024-octet packet data field, 10-octet secondary header, CFDP 2-octet entity IDs and sequence number, 32-bit offsets: 3.00 % overhead | ASSUMPTION | Ch. 11 WE 11.2 |


## Chapter 12 (from `analysis/EXTENSIONS_ch12.md`)

## P1 Ch. 12 — Proposed EOSAT-1 extensions and refinements (for the editor to merge)

Chapters 13 and 14 add no EOSAT-1 values; their inputs beyond the configuration are labelled analysis
assumptions in `NUMBERS_ch13.md` and `NUMBERS_ch14.md`.

| ID (proposed) | Item | Value | Status | Basis |
|---|---|---|---|---|
| X-01 (refinement) | Lens–barrel athermalisation | Residual thermal focal coefficient \|α_b − κ\| ≤ 4.66 ppm/K over the lens–barrel system; with the Ch. 4 singlet (κ = 3.81 ppm/K) titanium leaves 4.79 ppm/K, just outside (P1-DR-16); athermal glass set or Invar-compensated mount required | EXTENSION (refines X-01's "titanium or invar-matched barrel") | `ch12_defocus.py` D3: 443 nm DoF ±6.95 µm, 5.31 µm thermal remainder, S2 imager range +10.9…+37.9 °C with focus set at +24.4 °C |
| X-12a | Physical cold-stage parasitic conductance (design value) | 0.05 W/K (bottom-up estimate 2.28 × 10⁻³ W/K, ×21.9 allowance) | EXTENSION, proposed as the hardware baseline behind finding P1-DR (cooler allocation); the simulator keeps UA = 0.833 W/K unless the author rules otherwise | `ch12_thermal_interface.py` T3; same value as S2 NUMBERS_ch08 C3 |
| X-12b | Instrument mount | First mode ≥ 300 Hz hard-mounted (agrees with S1 E-13); design load 41.2 g (3σ) per axis at protoflight random; foot-to-foot ΔT ≤ 2.8 K (Al) / 7.6 K (Ti) for 0.25 IFOV line-of-sight stability | EXTENSION | `ch12_structure.py` S2–S3; `tools/testlevels` |
| X-12c | External baffle | 53.6 mm straight baffle, aperture 84.9 mm (Sun exclusion 52.81°, the Earth limb during a 14.928° roll); front element 56.3 mm (Ch. 3 layout) | EXTENSION | `ch12_baffle.py` B3–B4 |
| X-12d | Contamination allocation | End-of-life transmittance loss ≤ 2 % at 443 nm over two sensitive surfaces (front element, cold filter/die window); outgassing screening RML < 1.0 %, CVCM < 0.10 % | EXTENSION | `ch12_contamination.py` K2; ECSS-Q-ST-70-02 |

Assumptions used (analysis only, not proposed for the simulator): CTE 23.6 / 8.6 / 1.3 ppm/K (Al 6061 / Ti-6Al-4V /
Invar 36); lens κ = +3.81 ppm/K (Ch. 4 singlet); launch focus shift 2.0 µm, detector flatness 3.0 µm, field-curvature residual 2.0 µm;
film extinction 0.01 and density 1 g/cm³; Q = 10; mount baseline 80 mm and foot height 20 mm; doubling temperature
7 K (as Chapter 5).
