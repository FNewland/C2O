# Chapter 3 — The Launch Environment as an Interface

> **Recommended background.** Chapter 2 of this volume. Single-degree-of-freedom vibration (natural frequency, damping, transmissibility) and random signals (mean square, power spectral density). S1, *Spacecraft Structures*, chapters 2, 9 and 13, derives the structural response that this chapter only estimates; V1, *Assembly, Integration and Test*, chapters 3 and 9, runs the tests. Open references: the SpaceX rideshare guide, section 4 [SXRPUG]; NASA GSFC's *General Environmental Verification Standard* [GEVS]; ECSS-E-ST-10-03C Rev.1, *Testing* [E1003]; NASA-STD-5001B, *Structural Design and Test Factors of Safety* [NSTD5001]; and the Vega C manual, section 3.2 [VEGACUM].

Launch is the most violent few minutes in a spacecraft's life. For about ten minutes it is pushed, shaken, deafened, depressurised and heated; then a spring or a pyrotechnic device kicks it free. Most of the mechanical design of a small spacecraft exists to survive those minutes, and most of its environmental testing exists to prove that it will.

For the launch interface the important point is that each of these environments is defined by the launch provider at a stated place, with a stated statistic, and that the provider decides what evidence it will accept that the spacecraft can take it. The environment is therefore an interface requirement like any other, with numbers, a verification method and a compliance line. This chapter names the environments and where they come from, explains how test levels are derived from them, works the arithmetic of random vibration in enough depth to check any test specification, and shows what evidence a dispenser provider and a launch provider expect. The worked example derives EOSAT-1's random-vibration levels with the C2O test-level tool and checks EOSAT-1's rail loads.

## Learning objectives

By the end of this chapter you will be able to:

1. Name the launch environments (quasi-static, sine, random, acoustic, shock, pressure decay, thermal, electromagnetic) and the physical source of each.
2. Compute the overall root-mean-square acceleration (grms) of any break-point acceleration spectral density, and the protoflight and qualification levels derived from a maximum predicted environment.
3. Check whether one spectrum envelopes another and quantify any shortfall in decibels.
4. Apply Miles' equation to estimate the response of a single-degree-of-freedom system, and check it against the exact integral.
5. State what evidence a dispenser provider and a launch provider accept for each environment.

---

## 3.1 Environments and where they come from

A launch vehicle subjects its payloads to loads from four physical sources: the engines and the vehicle's acceleration, the vehicle's structural dynamics, the air (while the vehicle is in the atmosphere) and the separation events. Each produces a different kind of environment, and each kind is specified and verified differently.

**Quasi-static loads** are the steady and slowly varying accelerations of the vehicle: the thrust-to-weight ratio, which grows as propellant burns and peaks near the end of a stage, combined with lateral loads from wind, manoeuvres and low-frequency structural response. They are stated as load factors in g at the payload's CG, as combinations of axial and lateral values. The rideshare guide gives 10 g axial and 17 g lateral for CubeSat dispenser assemblies [SXRPUG Table 4-1].

**Sine vibration** is the low-frequency, quasi-periodic response of the vehicle structure to engine transients, thrust oscillation and the coupled modes of the vehicle and its payloads, typically up to 100 Hz. The rideshare guide gives 1.4 g axial and 1.5 g lateral from 5 to 100 Hz [SXRPUG Table 4-2].

**Random vibration** is the broadband vibration transmitted through the structure from the engines and from aerodynamic noise and turbulence on the vehicle's surface, over 20 to 2 000 Hz. It is stated as an acceleration spectral density (ASD) in g²/Hz against frequency. The rideshare guide's MPE has an overall level of 5.57 grms [SXRPUG Table 4-6].

**Acoustic noise** is the pressure fluctuation inside the fairing, highest at lift-off, when the engine exhaust reflects from the ground, and in the transonic region. The rideshare guide gives an overall sound pressure level of 139.3 dB, with the highest third-octave band at 250 Hz [SXRPUG Tables 4-3, 4-4]. A CubeSat inside a dispenser is shielded from direct acoustic loading; the dispenser and its port feel the noise and pass it on as random vibration.

**Shock** is the short, high-frequency transient from stage separation, fairing separation and the release of payloads, including the CubeSat's own release. It is described by a shock response spectrum (SRS), the peak response of a family of single-degree-of-freedom oscillators at a stated damping. The rideshare guide gives both a launch-vehicle and co-payload environment and a maximum that a separation system may impose [SXRPUG Table 4-5].

**Pressure decay** is the fall of ambient pressure in the fairing during ascent, from one atmosphere to near vacuum in a minute or two. The rideshare guide limits the nominal rate to 2.8 kPa/s, with brief periods of up to 5 s at up to 4.5 kPa/s [SXRPUG 4.1.8]. Any volume inside the spacecraft that cannot vent fast enough sees a pressure difference across its walls.

**Thermal** environments include the processing and pad conditions before launch and the heating of the fairing and adapter during ascent. The rideshare guide gives processing and hangar conditions of 15–25 °C and 30–65 % relative humidity, transport and pad conditions of 15–30 °C and 0–65 %, and bounding conductive boundary temperatures from 40/−5 °C at lift-off rising to 69/−20 °C (hot/cold) by 3 000 s, through a conductance of up to 7.7 W/°C [SXRPUG Tables 4-11, 4-12].

**Electromagnetic** compatibility covers the vehicle's own transmitters and the range radars, and the spacecraft's emissions. A CubeSat that is dormant until separation, as the CDS requires, emits nothing during ascent, so its EMC compliance line is mostly a statement of the inhibit design (Chapter 10) plus the susceptibility of its dormant electronics to the vehicle's fields.

Table 3.1 lists the environments of the SpaceX rideshare guide with the physical source of each, the form in which it is specified and the usual verification.

**Table 3.1** — Launch environments of the SpaceX rideshare guide for a CubeSat dispenser, with the physical source, the form in which each is specified and the usual verification. Values from [SXRPUG]; re-tabulated as numbers.

| Environment | Source | Specified as | Value for CubeSat dispensers | Usual CubeSat verification |
|---|---|---|---|---|
| Quasi-static | Thrust, steady accelerations, low-frequency response | Load factors at the CG | 10 g axial, 17 g lateral (Table 4-1) | Analysis with factors; sometimes static or sine-burst test |
| Sine | Engine transients, coupled vehicle modes | Acceleration vs frequency, 5–100 Hz | 1.4 g axial, 1.5 g lateral (Table 4-2) | Analysis of first mode; low-level survey |
| Random | Structure-borne engine and aerodynamic noise | ASD, 20–2 000 Hz | 5.57 grms MPE, P95/50 (Table 4-6) | Test, protoflight or qualification |
| Acoustic | Lift-off and transonic noise | Sound pressure level by band | 139.3 dB overall (Tables 4-3, 4-4) | Covered by random test for a dispensed CubeSat |
| Shock | Separation events | SRS at Q = 10 | 1 000 g above 1 kHz (vehicle); 2 850 g above 1.95 kHz (separation-system maximum) (Table 4-5) | Test advised by the guide for a containerised CubeSat; EOSAT-1 plans none and compares its random-test spectrum, as an equivalent SRS, with the interface spectrum; supplier data for sensitive units |
| Pressure decay | Ascent | Rate of change of pressure | 2.8 kPa/s nominal; 4.5 kPa/s for up to 5 s (4.1.8) | Venting analysis |
| Thermal | Pad, fairing, adapter | Temperatures, conductance, humidity | Tables 4-11, 4-12 | Analysis; thermal vacuum test of the spacecraft |
| EMC | Vehicle and range RF | Field strengths, emission limits | per guide | Inhibit design; dormant spacecraft |

*[Source: SpaceX Rideshare Payload User's Guide v11, section 4 and Tables 4-1 to 4-12.]*

---

## 3.2 Maximum predicted environment, acceptance, protoflight and qualification

### 3.2.1 The maximum predicted environment

The launch provider derives each environment from flight measurements and analysis and publishes it as a maximum predicted environment, the highest level a payload is expected to see with a stated probability. The rideshare guide's random MPE is a P95/50 level [SXRPUG Table 4-6]: a level that 95 % of flights are expected not to exceed, estimated with 50 % confidence from the data available.

### 3.2.2 Test levels from the MPE

Test standards define three kinds of test on the MPE.

- **Qualification** tests a unit that will not fly, at a level above the MPE and for longer, to show design margin. GEVS puts qualification random vibration at the limit level plus 3 dB, for longer than the flight exposure [GEVS], and the ECSS testing standard applies a margin of the same kind over the acceptance level [E1003].
- **Acceptance** tests every flight unit at the MPE (or at a workmanship minimum, whichever is higher) to find manufacturing defects, without consuming much life.
- **Protoflight** tests the flight unit itself at qualification level for acceptance duration, when there is no separate qualification unit. GEVS sets protoflight random vibration at the limit level plus 3 dB for one minute per axis [GEVS Table 2.2-2], and the ECSS testing standard likewise asks for the MPE plus 3 dB for a protoflight element [E1003].

The launch provider may accept less. The SpaceX rideshare guide asks containerised CubeSats for random vibration at no less than the MPE, and lists levels for a unit that is not flown (MPE plus 3 dB for two minutes per axis) and for a flown unit (the MPE for one minute per axis) [SXRPUG Table 6-2]. The guide's minimum protects the launcher and its other customers. The spacecraft team's own test standard protects the mission, and is usually stricter.

"Plus 3 dB" on an ASD means a factor of two in g²/Hz. The C2O test-level tool and volumes S1 and V1 all use the factor 2; the literal $10^{0.3}=1.995$ gives an overall level 0.05 % lower.

### 3.2.3 The workmanship floor

A low MPE can produce a test too gentle to find bad solder joints, loose fasteners and poorly staked cables. GEVS therefore sets a minimum workmanship random-vibration spectrum, rising from 0.01 g²/Hz at 20 Hz at +3 dB per octave to 0.04 g²/Hz at 80 Hz, flat to 500 Hz and falling at −3 dB per octave to 0.01 g²/Hz at 2 000 Hz, with an overall level of 6.8 grms [GEVS Table 2.4-4]. For CubeSats the test level is the envelope of the MPE plus margin and this workmanship spectrum.

The series baseline adopts that envelope for EOSAT-1's protoflight random test: the larger of MPE + 3 dB and GEVS workmanship at every frequency, one minute per axis, giving 8.19 grms (series baseline; S1 extension E-03). Section 3.8 derives it.

### 3.2.4 Factors on quasi-static loads

Quasi-static loads are verified by analysis with factors of safety, and sometimes by test at a factor above the limit load. Volume S1 gives the full treatment; for the launch interface it is enough to know the factors the providers' standards use. NASA-STD-5001B sets a protoflight test factor of 1.2 on limit load and factors of safety of 1.25 on yield and 1.4 on ultimate for a test-verified metallic structure [NSTD5001], as tabulated by S1 (NUMBERS H6.6). GEVS uses a protoflight test factor of 1.25 [GEVS], and the ECSS structural standard builds its design factor from separate qualification, project and model factors (S1, NUMBERS H6.1–H6.4).

---

## 3.3 Quasi-static loads and the dispenser

A CubeSat in a rail dispenser carries its quasi-static loads through its rails. Axial load, along the deployment direction, goes through the rail ends into the dispenser's pusher plate at one end and its door at the other. Lateral load goes through the rail faces into the dispenser's guide surfaces, which most modern dispensers preload by clamping the rails. EXOpod Nova clamps a 6U on two rails, and the clamping force depends on the actual rail dimensions: 1 431 N for a 6U at 99.9 × 226.2 mm and up to 4 365 N at 100.1 × 226.4 mm [EXONOVA 4.2.1].

The inertial forces on EOSAT-1 at the rideshare guide's factors are

$$F_{ax}=m\,n_{ax}\,g_0=12.378\times10\times9.80665=1\,214\ \mathrm{N}$$

$$F_{lat}=m\,n_{lat}\,g_0=12.378\times17\times9.80665=2\,064\ \mathrm{N}$$

(`ch03_env_levels.py`). If the axial load is shared equally by four rail ends, each 6.5 × 6.5 mm, the bearing stress is

$$\sigma_b=\frac{F_{ax}}{4A_{end}}=\frac{1\,216}{4\times(6.5\times10^{-3})^2}=7.20\ \mathrm{MPa}$$

Against an assumed yield strength of 503 MPa for 7075 aluminium, a typical handbook value used here only for illustration and not as a design allowable, with the yield design factor of 1.65 from S1 (ECSS, Phase B, test-verified), the margin of safety is $503/(1.65\times7.20)-1=41$, which reproduces S1's NUMBERS H6.7. Rail-end bearing never sizes a CubeSat structure; the quasi-static loads matter for the internal brackets, the stowed wings and the heavy units, which S1 analyses.

Two cautions belong in the compliance line. First, the guide's factors are stated for dispenser assemblies at their interface and are not intended for components inside a payload, whose loads depend on the payload's own dynamics [SXRPUG 4.1.2, as read by S1 extension E-02]; S1 uses them for EOSAT-1's internal design only as a conservative starting point. Second, the lateral limit load of 2 067 N exceeds the dispenser's clamping force at the small end of the rail tolerance (ratio 1.44) and is about half the force at the large end (ratio 0.47). The clamp is a preload; the guide surfaces react the lateral load. The question of how lateral load is shared between clamp preload and guide contact, and whether the rail tolerance matters to EOSAT-1's own loads, goes to the dispenser provider, and the answer goes in the ICD.

---

## 3.4 Random vibration: ASD, grms, enveloping

### 3.4.1 Integrating a log-log spectrum

Random-vibration specifications are given as straight-line segments on log-log axes between break points. Between break points $(f_1, A_1)$ and $(f_2, A_2)$ the ASD is a power law,

$$A(f)=A_1\left(\frac{f}{f_1}\right)^{m}$$

with exponent

$$m=\frac{\ln(A_2/A_1)}{\ln(f_2/f_1)}$$

Specifications usually state the slope in decibels per octave, $N=10\log_{10}(A_2/A_1)/\log_2(f_2/f_1)$, so that $m=N/(10\log_{10}2)=N/3.0103$; a slope of +3 dB per octave is $m\approx1$ and −6 dB per octave is $m\approx-2$.

The mean square acceleration in the segment is the area under the ASD:

$$\int_{f_1}^{f_2}A\,df=\frac{A_1f_1}{m+1}\left[\left(\frac{f_2}{f_1}\right)^{m+1}-1\right],\quad m\neq-1$$

$$\int_{f_1}^{f_2}A\,df=A_1f_1\ln\frac{f_2}{f_1},\quad m=-1$$

The overall level is the square root of the sum over all segments, $g_{rms}=\sqrt{\sum\int A\,df}$. Appendix C derives the formulas; Table 3.2 applies them to the rideshare MPE.

**Table 3.2** — Hand integration of the SpaceX rideshare random MPE [SXRPUG Table 4-6], segment by segment (`ch03_env_levels.py`).

| Segment (Hz) | Slope (dB/oct) | Exponent *m* | Mean square (g²) |
|---|---|---|---|
| 20–50 | +1.33 | 0.443 | 0.381 |
| 50–700 | 0 | 0 | 9.750 |
| 700–800 | +15.63 | 5.191 | 2.181 |
| 800–925 | 0 | 0 | 3.750 |
| 925–2 000 | −6.01 | −1.995 | 14.939 |
| Total | | | 31.001 |

The overall level is $\sqrt{31.001}=5.568$ grms, which rounds to the guide's published 5.57 grms. Almost half the mean square sits in the roll-off above 925 Hz, a reminder that the high-frequency end of a spectrum carries much of its energy even though it looks small on a log plot.

Two other integrals matter in the test laboratory. The rms velocity and displacement follow from dividing the ASD by $(2\pi f)^2$ and $(2\pi f)^4$ before integrating; the C2O tool gives 40.0 mm/s and 0.172 mm rms for the MPE. These set the shaker's velocity and stroke demand and are dominated by the lowest frequencies.

### 3.4.2 Enveloping and notching

One spectrum envelopes another if it is at least as high at every frequency. Comparing overall grms values is not enough: a spectrum with a higher overall level can still fall below another in a narrow band, and that band may contain a resonance of the unit under test. The check is the ratio of the two ASDs in decibels across the band, $10\log_{10}(A_1/A_2)$, and its minimum. The worked example applies this check to GEVS workmanship and the protoflight level.

A **notch** is a deliberate reduction of the input spectrum in a narrow band around a resonance of the test article, made so that the test does not overload the article more than flight would. On a shaker, a CubeSat bolted to a rigid fixture sees no mechanical impedance from the dispenser and vehicle, so at its own resonances the shaker drives harder than flight would. Notching corrects this, either by limiting the measured response at a critical point or by limiting the force at the interface. It must be justified by analysis, typically a coupled-loads result or a force-limit calculation, and accepted by the launch provider; the rideshare guide's version history shows that its notching rules have been revised [SXRPUG]. A guide that requires the test to be no less than the MPE also limits how deep a notch can go: on a protoflight test at MPE + 3 dB, a notch of more than 3 dB takes the input below the MPE at that frequency (Problem 3.2).

### 3.4.3 Miles' equation

The response of a lightly damped single-degree-of-freedom (SDOF) oscillator, natural frequency $f_n$ and amplification $Q=1/(2\zeta)$, to a base input with ASD $A(f)$ is

$$g_{rms}^2=\int_0^\infty|H(f)|^2A(f)\,df,\quad |H(f)|^2=\frac{1+(2\zeta f/f_n)^2}{\left(1-(f/f_n)^2\right)^2+(2\zeta f/f_n)^2}$$

If the input ASD is nearly flat across the resonance, the integral of $|H|^2$ alone is $\frac{\pi}{2}f_nQ$ (for light damping), and

$$g_{rms}\approx\sqrt{\frac{\pi}{2}f_nQ\,A(f_n)}$$

This is Miles' equation. Its assumptions are a single mode, light damping, and an input that varies little over the half-power bandwidth $f_n/Q$. Its dimensional check is simple: $f_n$ in Hz times $A$ in g²/Hz gives g². Its limiting case is reassuring: as $f_n$ falls towards the bottom of the band, the response falls towards a small value, because the oscillator then follows the base almost rigidly; at 20 Hz under the MPE Miles gives 1.77 grms.

Peak responses are usually taken as three times the rms value, the "3σ" load, on the assumption of a Gaussian response; the factor covers 99.73 % of a Gaussian distribution, and S1 discusses when it is not enough.

Table 3.3 compares Miles' estimate with the exact single-mode integral for EOSAT-1's cases.

**Table 3.3** — Miles' equation against the exact SDOF integral for EOSAT-1 cases, Q = 10 (S1 extension E-12). Computed with the C2O test-level tool (`ch03_env_levels.py`).

| Case | Input | $f_n$ (Hz) | Miles (grms) | Exact (grms) | 3σ (g) |
|---|---|---|---|---|---|
| Panel | MPE | 150 | 5.94 | 5.94 | 17.8 |
| Stowed wing (S1) | Protoflight envelope | 47.6 | 4.68 | 4.61 | 14.1 |
| Imager on bracket (S1) | Protoflight envelope | 300 | 13.73 | 13.74 | 41.2 |
| Mode near the peak | MPE | 924 | 20.87 | 19.71 | 62.6 |
| Mode near the peak | Protoflight envelope | 924 | 29.51 | 28.01 | 88.5 |

Miles' equation agrees with the exact integral where the input is flat around the mode (150 Hz and 300 Hz). It overestimates by about 6 % at 924 Hz, where the mode sits at the corner of the 800–925 Hz plateau and the input falls off steeply just above it, and by 1.5 % at 47.6 Hz on a rising slope. Both deviations are conservative here; a mode just below a sharp rise in the spectrum would be underestimated by Miles, and the exact integral is the safer habit.

---

## 3.5 Shock at separation

A shock response spectrum is the peak absolute acceleration of a set of SDOF oscillators of different natural frequencies, all with the same Q (usually 10), when their common base is subjected to the transient. It describes what the transient does to structures and components of each frequency, which is what the designer needs, and it allows transients of different shapes to be compared.

The rideshare guide gives two spectra at Q = 10 [SXRPUG Table 4-5]. The launch-vehicle and co-payload environment rises from 30 g at 100 Hz to 1 000 g at 1 000 Hz and stays at 1 000 g to 10 kHz. The maximum a payload's separation system may impose on the vehicle rises from 30 g at 100 Hz to 2 850 g at 1 950 Hz and stays there to 10 kHz. Both ramps climb at about 9.2 dB per octave (9.17 and 9.23), and at 1 950 Hz the separation-system limit is 9.1 dB above the vehicle environment. The ramps correspond to nearly constant pseudo-velocity, $PV=SRS\cdot g_0/(2\pi f)$, of 1.56 m/s at the vehicle spectrum's knee and 2.28 m/s at the separation-system knee; pseudo-velocity is proportional to the stress a shock induces in a structure, and is the quantity S1 uses to judge severity.

Figure 3.1 plots the two shock spectra against frequency.

![Figure 3.1](figures/out/fig_v2_03_1_shock.png)

**Figure 3.1** — Shock response spectra at Q = 10: the launch-vehicle and co-payload maximum predicted environment and the maximum a separation system may impose, re-tabulated from [SXRPUG Table 4-5] and redrawn, with lines of constant pseudo-velocity.

For a CubeSat in a spring-driven rail dispenser, the shock of its own release is mild: the door releases (EXOpod Nova uses magnetic locks, two per door, each able to trigger deployment on its own [EXONOVA 4.2.2]) and the spring pushes the spacecraft out along the rails. The more severe transients come from the vehicle's own events and from neighbouring payloads' separation systems, attenuated through the vehicle structure, the port and the dispenser. Shock attenuates with distance and across each joint, which is why a component far from the source, inside a dispenser, usually sees much less than the interface spectrum.

EOSAT-1's shock verification follows the series baseline in running no system shock test (S1 extension E-05). The guide lists a shock test as advised for a containerised CubeSat, at MPE + 3 dB with two actuations per axis for a protoflight unit (Chapter 11), and its test-approach section, as read for this edition, does not accept standalone analysis or similarity as qualification. The basis EOSAT-1 records therefore rests on tests it does run: the random-vibration spectrum, converted to an equivalent shock response spectrum, is compared with the interface spectrum, and the deployment releases are observed with accelerometers fitted (V1 Chapter 9). The decision not to run an advised test, with that basis, is put to the provider. `[TO BE CHECKED against SXRPUG 6.1 and Table 6-2]` The compliance line stays open until the dispenser provider supplies the shock its dispenser passes to the spacecraft (Table 2.1, L-15); EXOpod Nova's manual shows example shock data for specific configurations without stating a general level [EXONOVA Fig. 24]. Units known to be shock-sensitive, such as the star trackers, reaction wheels and crystal oscillators, are checked against their suppliers' qualification levels.

---

## 3.6 Pressure decay, venting, acoustics and thermal on the pad

### 3.6.1 Venting under pressure decay

As the fairing pressure falls, gas trapped inside the spacecraft must escape through whatever paths exist. A volume $V$ venting through an orifice of area $A$ and discharge coefficient $C_d$ has an internal pressure $p_i$ governed, for isothermal gas, by

$$\frac{dp_i}{dt}=-\frac{\dot m\,R\,T}{V}$$

where $\dot m$ is the compressible orifice flow, choked when the outside-to-inside pressure ratio falls below $\left(2/(\gamma+1)\right)^{\gamma/(\gamma-1)}=0.528$ for air. With the outside pressure falling at a constant rate, `ch03_env_levels.py` integrates this equation for a free gas volume of 4.14 L, half of EOSAT-1's 8.27 L envelope [ASSUMPTION: 50 % free volume; the real figure comes from the CAD model], at $C_d=0.6$ and 20 °C.

Table 3.4 gives the peak pressure difference for a range of vent sizes and the guide's two decay rates.

**Table 3.4** — Peak pressure difference across the walls of a 4.14 L internal volume vented through a single orifice, under the rideshare guide's pressure decay rates.

| Vent area | Volume/area ratio | Peak Δp at 2.8 kPa/s | Peak Δp at 4.5 kPa/s |
|---|---|---|---|
| 1 mm² | 4 136 m | 42 591 Pa | 57 868 Pa |
| 5 mm² | 827 m | 9 100 Pa | 14 627 Pa |
| 10 mm² | 414 m | 4 547 Pa | 7 310 Pa |
| 50 mm² | 83 m | 905 Pa | 1 456 Pa |

The peak pressure difference occurs late in the ascent, when the outside pressure is low and the volume flow needed to keep up with a fixed rate of pressure fall, $V|dp/dt|/p$, is large. An incompressible estimate at lift-off conditions for the 10 mm² vent gives only 218 Pa, twenty times less than the full calculation, which is why venting analyses that check only the start of ascent are not conservative. A sealed volume ends the ascent with a full atmosphere, 101 kPa, across its walls; any enclosure that is not designed as a pressure vessel must therefore vent. CubeSat structures are open frames that vent freely; the volumes that need attention are closed electronics boxes, the space between blankets and panels, cable conduits, and the imager's optical cavity, where a pressure difference can move a lens or tear a filter.

### 3.6.2 Acoustics

The overall sound pressure level of 139.3 dB corresponds to an rms pressure of $20\ \mu\mathrm{Pa}\times10^{139.3/20}=185$ Pa. On the 366 × 226 mm ±X face of EOSAT-1, even fully in phase, that is an rms force of 15.3 N, small beside the inertial loads; acoustic loading matters for large, light panels such as deployed antennas and solar wings, and EOSAT-1's wings are stowed and held down during launch. Inside a dispenser the CubeSat is further shielded. For a dispensed CubeSat the random-vibration test covers the acoustic environment, which is why the rideshare guide asks containerised CubeSats for random vibration and not for an acoustic test [SXRPUG Table 6-2].

### 3.6.3 Thermal on the pad and during ascent

EOSAT-1 is dormant from dispenser close-out until 30 minutes after separation: no heaters, no electronics running. Its temperatures during that time are set by the processing and pad environment (15–30 °C [SXRPUG Table 4-12]), by the dispenser's own thermal behaviour, and by the conductive boundary of the vehicle, which in the guide's hot case rises to 69 °C by 3 000 s and in the cold case falls to −20 °C [SXRPUG Table 4-11]. Two EOSAT-1 consequences follow, both owned by other volumes but recorded on the launch interface. The propulsion tank's hot case sets its MEOP: this volume uses 50 °C [EXTENSION X3], for S2 to confirm against the guide's boundary, and Chapter 9 shows how the MEOP follows. The battery's temperature at separation sets its usable capacity in LEOP (Chapter 8). EXOpod Nova's own operational qualification range of −34 to +71 °C [EXONOVA Table 8] brackets the guide's boundary, but the spacecraft's temperatures inside it depend on the coupling, which S2 models.

---

## 3.7 What the launch provider accepts as evidence

A launch provider and a dispenser provider ask for evidence in proportion to the hazard each environment presents to the vehicle and the other passengers. Table 3.5 summarises what the SpaceX rideshare guide and a typical dispenser provider require, and what EOSAT-1 plans.

**Table 3.5** — Evidence accepted for each environment and EOSAT-1's planned evidence.

| Environment | Provider's requirement | EOSAT-1 planned evidence | Volume that produces it |
|---|---|---|---|
| Quasi-static | Analysis with factors against Table 4-1 | Structural analysis, margins ≥ 0 (S1) | S1 |
| Sine | First mode above the guide's band; analysis | Modal survey before and after random test | S1, V1 |
| Random | Test not below the MPE, 1 min per axis for a flown unit (Table 6-2); inhibits verified during the test (6.7.7) | Protoflight test at the 8.19 grms envelope, 1 min per axis, three axes, with inhibit monitoring | V1 |
| Acoustic | Covered by the random test for a dispensed CubeSat | Random test | V1 |
| Shock | Test advised for a containerised CubeSat (Table 6-2); standalone analysis and similarity not accepted as qualification (6.1), to be checked | No system shock test; random-test spectrum as an equivalent SRS against the interface spectrum; deployment releases observed; supplier data for sensitive units (S1 E-05); decision put to the provider | S1, V1 |
| Pressure decay | Venting adequate | Venting analysis (section 3.6.1) | S1, V2 |
| Thermal | Compatible with the guide's ranges | Thermal analysis and thermal vacuum test | S2, V1 |
| EMC | Dormant during launch | Inhibit design and day-in-the-life test | V2 Ch 10 |

The random-vibration test also serves the safety case: the guide asks for proof, during the test, that the separation switches keep the spacecraft unpowered while the battery is charged to its flight state and the remove-before-flight items are out [SXRPUG 6.7.7]. Chapter 10 designs the measurement and Chapter 11 closes the line.

---

## 3.8 Worked example: random-vibration levels and quasi-static check for EOSAT-1

This example uses the C2O test-level tool, `tools/testlevels` (tool T5 of `tools/TOOL_MAP.md`, MIT licence), which S1 and V1 also use, so the three volumes quote the same numbers. The analysis script `ch03_env_levels.py` calls the tool and repeats the grms integration with its own code as an independent route.

**Inputs.**

- Random MPE, SpaceX rideshare guide v11 Table 4-6 (P95/50): 0.01 g²/Hz at 20 Hz; 0.015 at 50 and 700 Hz; 0.03 at 800 and 925 Hz; 0.00644 at 2 000 Hz; published overall level 5.57 grms [SXRPUG].
- GEVS workmanship spectrum: 0.01 g²/Hz at 20 Hz, +3 dB/oct to 0.04 at 80 Hz, flat to 500 Hz, −3 dB/oct to 0.01 at 2 000 Hz; published 6.8 grms [GEVS Table 2.4-4].
- Protoflight rule: envelope of MPE + 3 dB (factor 2 on ASD) and workmanship, one minute per axis (series baseline; S1 E-03; [GEVS Table 2.2-2]).
- Quasi-static factors 10 g axial, 17 g lateral [SXRPUG Table 4-1]; wet mass 12.378 kg (`prop.yaml`).

**Method.** `PSD.grms()` for each spectrum (closed-form log-log integration); `random_level(mpe, "protoflight", "gevs")` for the envelope; the decibel ratio of workmanship to MPE + 3 dB on 20 001 log-spaced frequencies for the enveloping check; `miles()` and `sdof_grms()` for the responses in Table 3.3; the inertial forces and rail stress of section 3.3.

**Results.** Table 3.6 collects the overall levels and their checks.

**Table 3.6** — EOSAT-1 random-vibration levels (`ch03_env_levels.py`, `tools/testlevels`).

| Spectrum | grms (tool) | Independent route | Published |
|---|---|---|---|
| SpaceX rideshare MPE | 5.57 | 5.568 (own log-log); 5.57 (trapezoid, NUMBERS H6a) | 5.57 |
| MPE + 3 dB | 7.87 | 5.568 × √2 = 7.874 | — |
| GEVS workmanship | 6.78 | 6.784 (own log-log) | 6.8 |
| Protoflight envelope | 8.19 | 8.19 (trapezoid, 20 001 points) | 8.19 (series baseline) |

The envelope follows MPE + 3 dB except between 59.9 and 667.3 Hz, where workmanship is higher. Its break points are (20 Hz, 0.02 g²/Hz), (50, 0.03), (59.9, 0.03), (80, 0.04), (500, 0.04), (667.3, 0.03), (700, 0.03), (800, 0.06), (925, 0.06) and (2 000, 0.01288). Its rms velocity and displacement are 59.2 mm/s and 0.245 mm, well within a laboratory shaker's capability.

The enveloping check shows where workmanship alone falls short. GEVS workmanship is at least as high as MPE + 3 dB only between 60.0 and 666.5 Hz, and exceeds it by at most 1.25 dB (at 80 Hz). At 925 Hz workmanship has rolled off to $0.04\times500/925=0.0216$ g²/Hz while MPE + 3 dB is 0.06 g²/Hz, a shortfall of

$$10\log_{10}\frac{0.0216}{0.06}=-4.43\ \mathrm{dB}$$

the worst in the band. A unit tested only to GEVS workmanship has therefore not seen the rideshare protoflight level above 667 Hz or below 60 Hz, although its overall level, 6.78 grms, looks comfortably above the MPE's 5.57.

Figure 3.2 overlays the four spectra, and Figure 3.3 shows each one's level relative to MPE + 3 dB against frequency.

![Figure 3.2](figures/out/fig_v2_03_2_asd.png)

**Figure 3.2** — The SpaceX rideshare random MPE, MPE + 3 dB, the GEVS workmanship spectrum and EOSAT-1's protoflight envelope (shaded). The envelope is the series baseline test level, 8.19 grms.

![Figure 3.3](figures/out/fig_v2_03_3_margin.png)

**Figure 3.3** — Level difference relative to MPE + 3 dB. GEVS workmanship (green) covers the protoflight requirement only between 60 and 667 Hz and falls 4.43 dB short at 925 Hz; the envelope (blue) is never below it by construction.

**Design-review finding V2-DR-03: bought units with workmanship-only test evidence do not cover the rideshare protoflight level.** Commercial CubeSat units are often sold with acceptance test reports at GEVS workmanship. For EOSAT-1's rideshare environment, such a report leaves the bands below 60 Hz and above 667 Hz uncovered, by up to 4.43 dB at 925 Hz. Because EOSAT-1 follows a protoflight philosophy with a system-level random test at the 8.19 grms envelope (series baseline), every unit sees the full level in the system test, attenuated or amplified by its mounting; the finding concerns units whose response in the 700–2 000 Hz band could exceed what their own tests demonstrated, and the procurement specifications for units still to be bought. Options: (a) specify the 8.19 grms envelope, or the unit-level equivalent S1 derives, in every unit procurement (Chapter 6); (b) for units already bought, compare their test spectrum with the predicted unit-level input from the system test and the S1 transmissibility, and accept by analysis where it is covered; (c) delta-test uncovered units on a shaker before integration. The analysis behind the finding is Table 3.6 and Figure 3.3.

**Quasi-static check.** At 10 g axial and 17 g lateral EOSAT-1's inertial forces are 1 214 N and 2 064 N. The rail-end bearing stress is 7.18 MPa, with a margin of safety of 41 on an illustrative 7075 yield strength and S1's yield design factor 1.65, matching S1 (NUMBERS H6.7). The rail interface is not critical. The open question for the dispenser provider is how the lateral load is reacted at the extremes of the rail tolerance (section 3.3).

**Sanity checks.**

1. *Published benchmarks.* The tool reproduces the rideshare guide's 5.57 grms and GEVS's 6.8 grms (to 0.3 %), and S1 and V1 reach the same 8.19 grms independently.
2. *Bounds.* The envelope must be at least as large as each of its parts (7.87 and 6.78 grms) and no larger than their quadrature sum, 10.39 grms; 8.19 grms satisfies both.
3. *Dimensional check.* g²/Hz × Hz = g² in every integral; Miles' equation has the same units.
4. *Limiting case.* Miles' response falls to 1.77 grms at 20 Hz, approaching the rigid-body limit of a low-frequency oscillator.

---

## Summary

The launch environment reaches a dispensed CubeSat as quasi-static loads through its rails, sine and random vibration through the dispenser, acoustic noise filtered by the dispenser into vibration, shock from separation events, pressure decay that its internal volumes must vent, and the thermal conditions of the pad and the ascent. The launch provider publishes each as a maximum predicted environment at a stated place and with a stated statistic, and asks for evidence: analysis for quasi-static loads, shock and venting; a random-vibration test not below the MPE; proof of the inhibits during that test.

A test level is derived from the MPE by adding margin and enveloping with a workmanship minimum. For EOSAT-1 the rideshare MPE of 5.57 grms becomes a protoflight test at the 8.19 grms envelope of MPE + 3 dB and GEVS workmanship. Overall levels cannot show whether one spectrum covers another. GEVS workmanship (6.78 grms) is well above the MPE's 5.57 grms overall and exceeds MPE + 3 dB between 60 and 667 Hz, yet it falls 4.43 dB short of MPE + 3 dB at 925 Hz, which matters for units bought with workmanship-only evidence (V2-DR-03). Miles' equation estimates single-mode responses within a few per cent of the exact integral when the input is flat near the mode, and the exact integral should be used near steep slopes.

---

## Problems

**3.1** (a) Compute the overall level of a flat ASD of 0.04 g²/Hz from 20 to 2 000 Hz. (b) Integrate the SpaceX rideshare MPE by hand, segment by segment, and compare with the published value.
*Answer: (a) $\sqrt{0.04\times1\,980}=8.90$ grms. (b) Segments 0.381, 9.750, 2.181, 3.750 and 14.939 g², total 31.001 g², 5.57 grms (Table 3.2).*

**3.2** EOSAT-1 has a mode at 924 Hz with Q = 10. (a) Find its Miles response under the protoflight envelope. (b) The test team proposes a 6 dB notch at the mode. What response results, and what is the notched input relative to the MPE at that frequency? (c) Is the notch acceptable under a rule that the test must not fall below the MPE?
*Answer: (a) 29.51 grms (exact 28.01), 3σ 88.5 g. (b) 14.79 grms; the input becomes 0.0151 g²/Hz, 2.99 dB below the MPE of 0.03 g²/Hz. (c) No; the deepest notch that keeps the input at the MPE is 3 dB, and a deeper notch needs the launch provider's agreement on a force-limit or coupled-loads justification.*

**3.3** A 150 Hz panel mode with Q = 10 is excited by the rideshare MPE. Find its rms and 3σ response, and check Miles' equation against the exact SDOF integral.
*Answer: 5.94 grms by both routes; 3σ 17.8 g.*

**3.4** Compute EOSAT-1's axial and lateral quasi-static limit loads at the rideshare guide's factors, the axial load per rail end if four ends share it equally, and the ratio of the lateral load to EXOpod Nova's clamping force at the small and large ends of the rail tolerance.
*Answer: 1 214 N and 2 064 N; 303 N per rail end; 1.44 and 0.47.*

**3.5** A team wants one random test level that envelopes two candidate launchers: the SpaceX rideshare MPE and a second MPE with break points (20 Hz, 0.005 g²/Hz), (100, 0.02), (1 000, 0.02), (2 000, 0.005). Find the grms of the second spectrum and of the envelope of the two MPEs. What would the protoflight level then be built on?
*Answer: 5.39 grms and 5.85 grms (C2O tool `psd_envelope`). The protoflight level is the envelope of (enveloped MPE + 3 dB) and workmanship; the second spectrum's plateau raises the 100–700 Hz region.*

**3.6** Explain why a closed volume inside a dispensed CubeSat needs a vent path, and use Table 3.4 to state the peak pressure difference across a 4.14 L enclosure with a 10 mm² vent at the nominal and the brief maximum decay rates. Why does an incompressible calculation at lift-off underestimate it?
*Answer: 4 547 Pa and 7 310 Pa; a sealed enclosure would reach 101 kPa. The required volume flow $V|dp/dt|/p$ grows as the outside pressure falls, so the peak difference occurs late in the ascent; at lift-off the incompressible estimate gives 218 Pa.*

**3.7** A shaker has a stroke of 25.4 mm peak to peak. (a) What peak displacement does a 1.5 g sine input need at 5 Hz? (b) Above what frequency can the shaker deliver the full 1.4 g axial and 1.5 g lateral sine levels?
*Answer: (a) 14.9 mm, beyond the 12.7 mm half-stroke. (b) 5.23 Hz for 1.4 g and 5.42 Hz for 1.5 g; below these the profile must be displacement-limited.*

**3.8** Convert the rideshare guide's overall sound pressure level of 139.3 dB into an rms pressure and estimate the rms force on EOSAT-1's largest face if the pressure acted in phase over it. Why does a dispensed CubeSat not need an acoustic test?
*Answer: 185 Pa; 15.3 N rms. The dispenser shields the spacecraft, which receives the acoustic energy as structure-borne random vibration, and the random test covers it [SXRPUG Table 6-2].*

---

## References

Keys refer to `SOURCES.md`.

- [E1003] ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022.
- [EXONOVA] Exolaunch GmbH, *EXOpod Nova User Manual — Advanced Cubesat Deployment System*, Rev. 1.2, June 2024.
- [GEVS] NASA GSFC, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000B, 28 April 2021.
- [NSTD5001] NASA, *Structural Design and Test Factors of Safety for Spaceflight Hardware*, NASA-STD-5001B with Change 3, 6 August 2014 (change 24 October 2022).
- [SXRPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026.
- [VEGACUM] Arianespace, *Vega C User's Manual*, Issue 0 Revision 0, May 2018.
