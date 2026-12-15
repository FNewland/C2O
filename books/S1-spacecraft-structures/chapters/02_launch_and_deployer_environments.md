# Chapter 2 — Launch and deployer environments

> **Recommended background.** Chapter 1 of this book; *Concurrent Spacecraft Design* (D1) Chapter 12 §12.1.5 (launch load environment) and Chapter 14 §14.3 (test levels). An introduction to vibration: the single-degree-of-freedom oscillator, resonance and damping. The documents used throughout are the SpaceX *Rideshare Payload User's Guide* v11, the EXOpod Nova user manual, GEVS (GSFC-STD-7000B) and the ECSS mechanical loads handbook ECSS-E-HB-32-26A.

Every structural number in this book traces back to a few pages of a launcher's user's guide and a dispenser manual. Those pages compress the launcher's flight history, its coupled loads analyses and its measured flight data into a handful of load factors and spectra, and the structural engineer's first task on a new project is to read them correctly. Reading them correctly means knowing where each number applies (at the payload's centre of gravity, at a separation plane, at a dispenser foot), what physical event it represents, which frequency band it covers, and whether it already contains a margin.

This chapter follows EOSAT-1 from lift-off to separation. It describes the physical sources of the quasi-static, sine, random, acoustic and shock environments, extracts EOSAT-1's limit loads and spectra from the SpaceX rideshare guide and the EXOpod Nova manual, and shows how to compute and check the numbers a structural engineer uses every day: interface forces, the root-mean-square acceleration of a random spectrum, the frequency at which a shaker's stroke runs out, and the meaning of a shock response spectrum. It then explains what the dispenser does to the environment between the launcher and the CubeSat, and why a dispensed CubeSat relies on envelope spectra instead of a coupled loads analysis. It closes with EOSAT-1's environment specification, which the rest of the book uses.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the physical sources of the quasi-static, sine, random, acoustic and shock environments and the frequency band of each
2. Read a rideshare user's guide and a deployer manual and extract EOSAT-1's limit loads and spectra
3. Compute the g_rms of an acceleration spectral density from its breakpoints exactly, and check it numerically
4. Explain the loads cycle and coupled loads analysis, and why a dispensed CubeSat relies on envelope spectra instead
5. Convert between acceleration spectral density, g_rms, sine amplitude and displacement, and compute sine crossover frequencies
6. Explain how a dispenser filters the environment and why the EXOpod manual recommends test-derived transfer functions over coupled models

---

## 2.1 The launch timeline as a load history

A launch is a sequence of events, each with its own mechanical signature, and the environments of a user's guide are envelopes over that sequence. Figure 2.1 places them on a common frequency axis.

![Figure 2.1](figures/out/fig_s1_02_1_envmap.png)

**Figure 2.1** — Frequency bands of the launch environments, with the EOSAT-1 values derived in this chapter. The bands are schematic; each user's guide defines its own limits.

At **lift-off** the engines ignite, the vehicle is released and the acoustic field from the exhaust reflecting off the pad is at its most intense. The structure sees a sudden change of thrust (a transient at the vehicle's low-frequency modes) and broadband noise. During the **transonic and maximum dynamic pressure** phase the turbulent boundary layer and shock oscillations on the fairing generate further acoustic and random vibration, and wind gusts load the vehicle laterally. Through **powered flight** the steady acceleration grows as propellant burns and mass falls, reaching its maximum just before engine cut-off. **Stage separation**, **fairing jettison** and **engine shutdown and restart** each produce a transient, and the pyrotechnic or pneumatic devices that release a fairing or a stage produce shock. Finally, the **dispenser opening** and **ejection** load the CubeSat through its own spring and release mechanism, and set the separation rates the attitude system inherits.

The structural engineer does not analyse this timeline event by event; the launcher authority has done that. What reaches the CubeSat team is a set of envelopes: quasi-static load factors that cover the steady and low-frequency events, a sine spectrum for the low-frequency transients, a random spectrum for the broadband vibration, an acoustic spectrum and a shock response spectrum. Each envelope covers many events and many flights, and each is defined at a particular place in the stack, which the next sections identify.

---

## 2.2 Quasi-static loads

### 2.2.1 Steady acceleration and low-frequency transients

A quasi-static load factor $n$ is an acceleration, expressed in multiples of standard gravity $g_0 = 9.806\,65\ \mathrm{m/s^2}$, that is applied to the payload as if it were steady. It combines the true steady acceleration of powered flight with the low-frequency dynamic response of the vehicle to transients such as lift-off, gusts and engine cut-off, whose frequencies lie well below the payload's first natural frequency. Below its first mode, a payload moves as a rigid body, so a slowly varying acceleration loads it in the same way a steady one does, and the dynamic part can be added to the steady part as an equivalent static load. That approximation holds only while the payload's own modes are well above the forcing frequencies, which is the reason the launcher guide places a minimum frequency requirement beside its load factors: the SpaceX guide asks for no elastic modes below 40 Hz in a fixed-base analysis, and states that its environments cover payloads whose dynamic amplification lies between 10 and 50 [SPX-RPUG §4.1.1].

The force on the payload's interface is the mass times the load factor times $g_0$:

$$F = m\,n\,g_0$$

The load factors are usually given for the axial direction (along the launcher's thrust axis or, for a dispensed CubeSat, along the deployment axis) and the lateral direction, with signs and combinations.

### 2.2.2 Load factors at the centre of gravity: interface net loads and component loads

A load factor applied at a payload's centre of gravity gives the net force at its interface. It does not give the load on every component inside it, because a component mounted on a flexible deck responds dynamically to the deck's motion and can see a much higher acceleration than the payload's centre of gravity. The usual way to express this is a mass–acceleration curve, in which light components carry higher design load factors than heavy ones. Using the payload's net factor for an internal bracket can therefore be unconservative.

The SpaceX guide makes this distinction explicit: its quasi-static factors apply to the payload as a whole and its documents warn that they are not intended for the design of internal components `[EXTENSION E-02]`. For EOSAT-1 the internal loads of the units are set by the random vibration response of Chapter 9 (for example, the imager's 3σ equivalent load of 41.2 g, NUMBERS H5.3), which exceeds the quasi-static factors by a wide margin. The quasi-static factors size the rails, the frame and its connection to the dispenser.

A second subtlety is the place at which the factors are defined. A large payload's factors are given at its separation plane on the launcher adaptor. A dispensed CubeSat sits inside a dispenser, which sits on a rideshare plate, which sits on the launcher; each layer can amplify the motion. SpaceX gives separate factors for dispenser assemblies carrying CubeSats, much higher than those for a large payload, and the factors are applicable to dispenser assemblies of at least 20 kg that meet the frequency requirement [SPX-RPUG, Table 4-1].

### 2.2.3 EOSAT-1 limit load factors

S1 adopts the SpaceX factors for CubeSat dispensers as EOSAT-1's limit load factors: 10 g along the deployment axis (body Z) and 17 g lateral, the latter being the root-sum-square of the two lateral components `[EXTENSION E-02]`. An EXOpod Nova with EOSAT-1 inside exceeds 20 kg, so the factors apply to the assembly, and using the assembly factors for the CubeSat within it is the only open, published choice. These are limit loads: they represent the maximum expected environment, without factors of safety, which Chapter 4 applies.

> **Worked example 2.1 — Quasi-static limit loads on EOSAT-1**
>
> **Inputs.** Wet mass 12.40 kg (12.0 kg dry + 0.400 kg propellant, the former monopropellant module; with the iodine unit of 4 December 2026 the wet mass is 12.378 kg and the two forces below are 0.18 % lower, 1 213.9 N and 2 063.6 N). Limit load factors 10 g axial and 17 g lateral `[EXTENSION E-02]`, from SPX-RPUG Table 4-1. EXOpod Nova rail clamping force for a 6U: 1 431 to 4 365 N [EXOPOD-NOVA §4.2.1].
>
> **Method.** $F = m\,n\,g_0$ for each case, applied at the centre of gravity; the axial and lateral cases are taken separately (Chapter 4 discusses combination).
>
> **Result.**
>
> $$F_{ax} = 12.40 \times 10 \times 9.806\,65 = 1\,216.0\ \mathrm{N}$$
>
> $$F_{lat} = 12.40 \times 17 \times 9.806\,65 = 2\,067.2\ \mathrm{N}$$
>
> With the Phase B yield multiplier of 1.65 (Chapter 4), the design yield loads are 2 006 N axial and 3 411 N lateral.
>
> **Comparison with the clamp.** The lateral limit load is 1.44 times the minimum clamping force and 0.47 times the maximum. The comparison shows that the lateral launch load and the clamp preload are of the same order, so the rail interface behaves as a preloaded joint: the lateral load is carried in bearing between the rails and the dispenser guide rails, and the clamp keeps those contacts closed so that the spacecraft does not rattle and hammer the guide rails during random vibration. Whether contact is maintained under the dynamic loads depends on the dispenser's design and is the dispenser supplier's verification; the CubeSat team's part is to keep the rails within the CDS tolerances so that the clamp acts as designed.
>
> **Sanity check.** Dimensions: kg × m/s² = N. The axial force equals 12.40 kg × 98.07 m/s², about 1.2 kN, which is the weight of a 124 kg mass on Earth. The lateral force exceeds the axial by the ratio 17/10.
>
> *[Source: analysis/ch02_environments.py; NUMBERS_ch02 N2.1–N2.5]*

It is worth comparing these factors with the 6.0 g axial and 2.0 g lateral that SpaceCDF's `launch_loads("falcon_9")` returns. Those are the order of magnitude a large primary payload sees at its separation plane, where the payload's own mass and the adaptor's stiffness keep the response low. A 12 kg CubeSat at the end of a chain of plate, dispenser and rails sees the higher factors, and the lateral factor in particular grows because the rideshare plate's local modes and the dispenser's cantilevered mounting amplify lateral motion. The parametric values suit a large primary payload; for a dispensed CubeSat the guide's dispenser factors apply (Chapter 1, Section 1.5).

---

## 2.3 Sine environment

### 2.3.1 Low-frequency transients and pogo-like vibration

Between the quasi-static band and the random band lies a region, roughly 5 to 100 Hz, where the launcher's structural modes respond to transients and to oscillating thrust. A liquid-propellant stage can develop a coupling between its structure and its propellant feed system (pogo), and engine ignition, cut-off and stage separation excite the vehicle's lower modes. These responses are narrowband and are enveloped in user's guides by a sine spectrum: a peak acceleration amplitude as a function of frequency, which the payload must survive at a sweep rate that represents the short duration of each event.

The SpaceX guide gives a sine maximum predicted environment of 1.4 g in the axial direction and 1.5 g laterally from 5 to 100 Hz `[EXTENSION E-04]` [SPX-RPUG, Table 4-2]. For a containerised CubeSat it does not require a sine test [SPX-RPUG, Table 6-2]; EOSAT-1 uses a low-level sine sweep only as a signature survey to detect changes in its natural frequencies before and after random vibration `[EXTENSION E-04]`. The sine environment is still taught here because it governs larger spacecraft, because the conversion between sine acceleration and displacement is needed to understand shaker limits, and because Chapter 9 uses the sine MPE to teach notching.

### 2.3.2 Displacement, velocity, acceleration and the crossover frequency

For harmonic motion at angular frequency $\omega = 2\pi f$, displacement $x$, velocity $v$ and acceleration $a$ amplitudes are related by

$$v = \omega\,x$$

$$a = \omega^2\,x$$

At low frequency a given acceleration needs a large displacement, because $x = a/\omega^2$ grows with the inverse square of frequency. A shaker has a fixed stroke, so below some frequency it cannot reach the specified acceleration. That frequency, the crossover, follows from setting the displacement amplitude equal to the available half-stroke $d$:

$$f_c = \frac{1}{2\pi}\sqrt{\frac{a}{d}}$$

Test specifications often state the low-frequency part of a sine test as a constant displacement up to the crossover and a constant acceleration above it, which is exactly the shape the shaker can deliver.

> **Worked example 2.2 — Sine crossover against a shaker stroke**
>
> **Inputs.** Sine MPE 1.4 g axial and 1.5 g lateral, 5–100 Hz `[EXTENSION E-04]`. A shaker with a 25 mm peak-to-peak stroke, so a half-stroke $d = 12.5$ mm. The stroke is an assumption for the example; real shakers range widely and V1, *Assembly, Integration and Test*, describes the facilities.
>
> **Method.** Compute the crossover with the formula above and the displacement the specification demands at its lowest frequency, 5 Hz.
>
> **Result.** For 1.4 g, $a = 13.73\ \mathrm{m/s^2}$:
>
> $$f_c = \frac{1}{2\pi}\sqrt{\frac{13.73}{0.0125}} = 5.27\ \mathrm{Hz}$$
>
> At 5 Hz the demanded displacement is $x = a/(2\pi \cdot 5)^2 = 13.91$ mm peak, 27.82 mm peak-to-peak, which exceeds the 25 mm stroke; the peak velocity at 5 Hz is 0.437 m/s. The lateral case at 1.5 g gives a crossover of 5.46 Hz. At 100 Hz the displacement is only 0.035 mm. Figure 2.2 plots both levels against the shaker's reach.
>
> **Sanity check.** Doubling the frequency at fixed acceleration divides the displacement by four; from 5 Hz to 100 Hz the factor is 400, and 13.91 mm / 400 = 0.035 mm, as computed. The crossover lies just above 5 Hz because the demanded peak-to-peak displacement at 5 Hz (27.82 mm) is only slightly above the stroke.
>
> *[Source: analysis/ch02_environments.py; NUMBERS_ch02 N2.15–N2.21]*

![Figure 2.2](figures/out/fig_s1_02_2_sine_crossover.png)

**Figure 2.2** — Sine MPE levels and the acceleration a shaker with a 12.5 mm half-stroke can reach. Below the 5.27 Hz crossover the shaker's stroke limits the test.

In practice the first fraction of a hertz of a sine test is often run at reduced level, by agreement, because the facility cannot do otherwise. For EOSAT-1 the point is moot, since no sine qualification is required, but the same arithmetic tells a test engineer whether a signature survey at 0.25 g from 5 Hz is feasible (it is: 0.25 g at 5 Hz needs 2.48 mm peak displacement).

---

## 2.4 Random vibration and acoustics

### 2.4.1 Acceleration spectral density, g_rms and the log-log segment integral

Random vibration is broadband motion whose instantaneous value cannot be predicted but whose statistics can. It is described by its acceleration spectral density (ASD, also called power spectral density, PSD), $W(f)$, in g²/Hz: the mean-square acceleration per unit bandwidth. The mean-square acceleration in a band is the area under the ASD, and the root-mean-square (rms) acceleration over the whole spectrum is

$$g_{rms} = \sqrt{\int_{f_1}^{f_2} W(f)\,df}$$

User's guides specify an ASD by breakpoints: pairs of frequency and level, joined by straight lines on log-log axes, with slopes given in decibels per octave. A straight line in log-log coordinates is a power law. Between breakpoints $(f_1, W_1)$ and $(f_2, W_2)$,

$$W(f) = W_1 \left(\frac{f}{f_1}\right)^{n}$$

$$n = \frac{\log(W_2/W_1)}{\log(f_2/f_1)}$$

A slope of $N$ dB/oct corresponds to $n = N/(10\log_{10}2) = N/3.0103$, so +3 dB/oct is very nearly $n = 1$ and −6 dB/oct very nearly $n = -2$. The area of the segment integrates exactly:

$$A = \frac{W_1 f_1}{n+1}\left[\left(\frac{f_2}{f_1}\right)^{n+1} - 1\right]$$

valid for $n \neq -1$; for $n = -1$ the integral is $A = W_1 f_1 \ln(f_2/f_1)$. Appendix C derives these forms. A common error is to join the breakpoints with straight lines in linear coordinates (as a spreadsheet trapezoid does), which overestimates the area of every sloped segment.

A level change in decibels on an ASD is $10\log_{10}$ of the ratio of ASDs. Adding 3 dB to an ASD multiplies it by $10^{0.3} = 1.995$, very nearly two, and multiplies the g_rms by $\sqrt{2}$; 6 dB multiplies the ASD by four and the g_rms by two.

> **Worked example 2.3 — g_rms of the SpaceX MPE, exactly and numerically**
>
> **Inputs.** The SpaceX rideshare random MPE, all axes, from its breakpoints [SPX-RPUG, Table 4-6]: 0.01 g²/Hz at 20 Hz, 0.015 at 50 Hz, 0.015 at 700 Hz, 0.03 at 800 Hz, 0.03 at 925 Hz and 0.00644 at 2 000 Hz. The guide's stated overall level is 5.57 g rms.
>
> **Method.** For each segment compute the log-log slope and the exact area, sum the areas and take the square root. Check by integrating the log-log-interpolated spectrum numerically on a fine logarithmic grid with the trapezoid rule.
>
> **Result.** Table 2.1.

**Table 2.1** — Segment-by-segment integration of the SpaceX rideshare random MPE.

| Segment (Hz) | Levels (g²/Hz) | Slope $n$ | Slope (dB/oct) | Area (g²) |
|---|---|---|---|---|
| 20–50 | 0.01 → 0.015 | 0.4425 | +1.33 | 0.3813 |
| 50–700 | 0.015 → 0.015 | 0 | 0 | 9.7500 |
| 700–800 | 0.015 → 0.03 | 5.1909 | +15.63 | 2.1806 |
| 800–925 | 0.03 → 0.03 | 0 | 0 | 3.7500 |
| 925–2000 | 0.03 → 0.00644 | −1.9954 | −6.01 | 14.9387 |
| **Total** | | | | **31.001** |

*[Source: breakpoints from SPX-RPUG Table 4-6 (values only); integration by analysis/ch02_environments.py]*

> The total area is 31.001 g², so $g_{rms} = \sqrt{31.001} = 5.568$ g rms. The numerical integration on 200 001 logarithmically spaced points gives 5.568 g rms, and the guide states 5.57 g rms. Joining the breakpoints with straight lines in linear coordinates instead gives 5.976 g rms, 7.33 % too high, an error concentrated in the 925–2000 Hz roll-off where the linear chord lies far above the power-law curve.
>
> **Second spectrum.** The GEVS minimum workmanship spectrum [GEVS, Table 2.4-4] is 0.01 g²/Hz at 20 Hz rising at +3 dB/oct to 0.04 g²/Hz at 80 Hz, flat to 500 Hz, then falling at −3 dB/oct to 2 000 Hz. With the slopes taken as exactly ±3 dB/oct from the 0.04 g²/Hz plateau (which puts the end values at 0.01005 g²/Hz, the convention of the series tool `testlevels`), the same method gives 6.789 g rms against the published 6.8 g rms; D1's hand calculation, which used the rounded end values, gave 6.78 g rms.
>
> **Sanity check.** The 50–700 Hz plateau alone is $0.015 \times 650 = 9.75$ g², exactly the tabulated area, as a flat segment must be. The area of the 925–2000 Hz segment, which falls at very nearly −6 dB/oct ($n \approx -2$), can be checked with the $n = -2$ form $W_1 f_1 (1 - f_1/f_2) = 0.03 \times 925 \times (1 - 925/2000) = 14.92$ g², within 0.15 % of the exact 14.94 g².
>
> *[Source: analysis/ch02_environments.py; NUMBERS_ch02 N2.6–N2.13]*

The reader will meet the same integral in reverse when deriving a test level: a specification is often written as a g_rms and a shape, and the breakpoint levels follow by scaling. The series tool `testlevels` (tool T5 of `tools/TOOL_MAP.md`, released in `tools/testlevels/`) carries the same exact segment integral, and its benchmark set reproduces the SpaceX MPE, the GEVS spectra and EOSAT-1's envelope. In this book the chapter's script `analysis/ch02_environments.py` does the work, and it is reusable for any breakpoint table.

### 2.4.2 From acoustic field to structural vibration

Inside the fairing, the payload sits in an acoustic field whose overall sound pressure level may reach 140 dB. The pressure fluctuations load every surface directly, and they also vibrate the fairing and the launcher structure, which pass the vibration mechanically to the payload through its mounts. For a large spacecraft with big, light panels (solar arrays, antenna reflectors) the direct acoustic loading dominates at medium and high frequencies, and such spacecraft are tested in reverberant acoustic chambers. For a small, compact, dense spacecraft the direct acoustic loading is weak, because the surfaces are small and stiff, and the mechanically transmitted random vibration dominates. A dispensed CubeSat adds a further shield: it sits inside a closed metal box.

For these reasons the CDS asks CubeSats to be tested to the launch provider's levels, with random vibration as the principal test, and the SpaceX guide's test table for containerised CubeSats calls for a random vibration test and no acoustic test [CDS-14.1 §3; SPX-RPUG, Table 6-2]. A sound pressure level converts to an rms pressure through $p_{rms} = p_{ref}\,10^{L/20}$ with $p_{ref} = 20\ \mu\mathrm{Pa}$; Problem 5 asks for the value at 139.3 dB.

### 2.4.3 The SpaceX MPE and the GEVS workmanship spectrum

The spectra that matter for EOSAT-1 serve different purposes.

The **SpaceX MPE** (5.57 g rms) is the maximum predicted environment at the CubeSat dispenser interface: the level the launcher authority expects, statistically enveloped over flights, not to be exceeded. It is a limit environment in the sense of Chapter 4.

The **GEVS workmanship spectrum** (6.8 g rms) is a minimum test level, chosen to expose workmanship faults (poorly staked components, cold solder joints, loose fasteners, chafed harness) whatever the expected environment. It carries no information about any launcher. GEVS requires that protoflight and acceptance random tests never fall below it [GEVS, Table 2.2-2].

S1 sets EOSAT-1's protoflight random test level as the envelope of the MPE plus 3 dB and the workmanship spectrum, frequency by frequency, 1 minute per axis in each of three axes `[EXTENSION E-03]`. The MPE plus 3 dB is the ECSS protoflight requirement for a space segment element [ECSS-E-ST-10-03, Table 6-6] and the GEVS protoflight rule [GEVS, Table 2.2-2]; the workmanship floor follows GEVS. Figure 2.3 shows the result. The workmanship plateau governs from 59.9 to 667.3 Hz, and the MPE plus 3 dB governs below and above that band, including the 800–925 Hz peak where it reaches 0.06 g²/Hz. The envelope integrates to 8.19 g rms (NUMBERS H3.5).

![Figure 2.3](figures/out/fig_s1_02_3_psd.png)

**Figure 2.3** — Random vibration spectra redrawn from their breakpoints: SpaceX rideshare MPE and MPE + 3 dB, GEVS workmanship, GEVS generalised qualification level, and the EOSAT-1 protoflight envelope (8.19 g rms).

*[Source: SPX-RPUG Table 4-6; GEVS Tables 2.4-3 and 2.4-4; NUMBERS H3; redrawn from breakpoint values]*

The SpaceX guide itself allows a containerised CubeSat to be protoflight-tested at the MPE [SPX-RPUG, Table 6-2]. The book's choice is stricter, so that the protoflight test demonstrates a margin over the expected environment, which is the purpose ECSS and GEVS give the protoflight test. D1 used the workmanship spectrum plus 3 dB (about 9.6 g rms) for its EOSat-3U example; EOSAT-1's level is lower because it is derived from a named launcher's MPE and only floored by workmanship. The series baseline records this as an editorial default pending the author's confirmation. The envelope figure can be bounded: it must exceed both of its components (7.87 and 6.79 g rms) and be less than their quadrature sum (10.40 g rms), which 8.19 g rms satisfies.

GEVS also gives a generalised random spectrum for components, Table 2.4-3, at 14.1 g rms for qualification and 10.0 g rms for acceptance. The script reproduces 14.12 and 9.99 g rms (slopes of exactly ±6 dB/oct from the plateaus), and the two differ by 3.01 dB, as the standard intends. This spectrum is for components whose own environment is unknown; EOSAT-1's units are tested inside the spacecraft at its envelope level, and S6, *Onboard Computers and FPGAs*, discusses board-level tests.

---

## 2.5 Shock

### 2.5.1 Pyrotechnic, separation and release shock

Shock is a short, high-acceleration, high-frequency transient. On a launcher it comes from pyrotechnic separation of stages and fairings, from the release of clamp bands, and on the payload from its own release devices. Shock travels as stress waves through the structure and loses amplitude at each joint and with distance from the source, so an interface far from the source sees much less than one near it [ECSS-E-HB-32-25]. Its energy lies mostly above a few hundred hertz, where few structural modes of a small spacecraft live, so shock damages mainly electronic parts (relays that chatter, crystals that crack, solder joints on heavy parts) and brittle materials, rather than the primary structure.

EOSAT-1's own release devices are nichrome burn wires that cut a polymer tie line `[EXTENSION E-11]`. They release a stored spring force over milliseconds without an explosive charge, and generate negligible shock compared with a pyrotechnic device.

### 2.5.2 The shock response spectrum

A shock time history is too irregular to specify directly, so it is described by its effect on a family of single-degree-of-freedom oscillators. The shock response spectrum (SRS) plots, against natural frequency, the peak acceleration response of an oscillator of a given damping (conventionally $Q = 10$, a damping ratio of 5 %) mounted on the shocked interface [NASA-HDBK-7005; NASA-STD-7003]. A unit with a mode at frequency $f$ and amplification close to 10 will see roughly the SRS value at $f$ as its peak acceleration.

A useful companion quantity is the pseudo-velocity, $V = A/(2\pi f)$, where $A$ is the SRS acceleration in m/s². Lines of constant pseudo-velocity are straight lines of slope +1 on log-log SRS axes, and pseudo-velocity is proportional to the peak modal stress in a structure, so it is a better guide to damage potential than acceleration alone.

> **Worked example 2.4 — The interface shock SRS and EOSAT-1's imager**
>
> **Inputs.** Interface SRS ($Q = 10$) for launch vehicle and co-payload events: 30 g at 100 Hz, rising to 1 000 g at 1 000 Hz and flat to 10 000 Hz `[EXTENSION E-05]`, from SPX-RPUG Table 4-5. Imager mass 1.10 kg, imager-on-bracket mode 300 Hz with $Q = 10$ (`[EXTENSION E-13]`, NUMBERS H5.1). Imager 3σ random response 41.2 g, 444 N (NUMBERS H5.3–H5.4).
>
> **Method.** Compute the slope of the rising segment, the pseudo-velocity at the breakpoints and the SRS value at 300 Hz by log-log interpolation; compare the equivalent static load on the imager with the random-vibration load.
>
> **Result.** The rising segment has a log-log slope of 1.5229, or 9.17 dB/oct. The pseudo-velocity is 0.468 m/s at 100 Hz, 1.561 m/s at 1 000 Hz and 0.156 m/s at 10 000 Hz: the spectrum's damage potential peaks at the knee. At 300 Hz the SRS is
>
> $$A_{300} = 30 \times 3^{1.5229} = 159.9\ \mathrm{g}$$
>
> which applied to the 1.10 kg imager gives an equivalent static force of 1 724 N, 3.88 times the 444 N of the random 3σ case. Figure 2.4 shows the spectrum with its lines of constant pseudo-velocity.
>
> **Sanity check.** The relative displacement of a 100 Hz oscillator at 30 g is $A/(2\pi f)^2 = 0.745$ mm, a plausible value for a lightly damped mode. The 1.561 m/s pseudo-velocity at the knee equals $1000 \times 9.806\,65 / (2\pi \times 1000)$.
>
> *[Source: analysis/ch02_environments.py; NUMBERS_ch02 N2.22–N2.28]*

![Figure 2.4](figures/out/fig_s1_02_4_srs_spec.png)

**Figure 2.4** — Interface shock response spectrum ($Q = 10$) with lines of constant pseudo-velocity. At the imager's 300 Hz mode the interface SRS (160 g) is almost four times the imager's 3σ random response.

*[Source: SPX-RPUG Table 4-5 breakpoints as recorded in E-05; NUMBERS H5.3]*

The plan for EOSAT-1 (E-05) runs no system-level shock test, on the argument that the dispenser attenuates high-frequency shock and that EOSAT-1's own releases are benign. The launcher's guide lists a shock test for a containerised CubeSat as advised, and its verification approach does not accept analysis alone or similarity as qualification [SPX-RPUG, §6.1 and Table 6-2; to be checked against the guide], so the plan is a decision not to run an advised test and has to stand on its evidence (§13.7). The worked example shows how much that evidence has to carry. If the full interface SRS reached the imager mount, the shock case would exceed the random case by a factor of 3.88 at the imager's mode. The concern is reduced by the path and the duration of the shock. The RPUG spectrum is defined at the dispenser's interface with the launcher, and the shock must cross the dispenser's base, walls, guide rails and clamps, and then EOSAT-1's rails, frame and deck before it reaches the bracket, losing amplitude at each joint [ECSS-E-HB-32-25]. A shock peak also lasts a few cycles, so a ductile metallic bracket that is sized for many cycles of random vibration is not necessarily threatened by a single peak of higher amplitude. Neither effect is quantified in open data for the EXOpod Nova. The dispenser manual reports its transmission trend qualitatively and recommends test-derived transfer functions [EXOPOD-NOVA §3.5–3.6].

This is recorded as design-review finding **S1-DR-02** (register in Appendix E): *the claim that shock does not drive EOSAT-1's internal units rests on dispenser attenuation that is not quantified in the open documents; at the imager's 300 Hz mode the unattenuated interface SRS gives 1 724 N against the 444 N random 3σ load. Options: (a) obtain the dispenser's measured shock transfer data from the supplier and show the attenuated SRS at the CubeSat rails below the random equivalent; (b) apply the handbook's distance-and-joint attenuation method of ECSS-E-HB-32-25 and document it as analysis; (c) size the imager bracket and its fasteners for the unattenuated 160 g with the ultimate factor of Chapter 4, at some mass cost; (d) require the imager supplier's unit-level shock qualification to envelope the interface SRS. Recommended: (a) with (d) as the fallback.* Chapter 9 returns to the shock response of the imager mount, and Chapter 13 to whether a system shock test is needed.

---

## 2.6 The dispenser between launcher and CubeSat

### 2.6.1 Rails, clamps and preload

The EXOpod Nova is a closed box with a spring-loaded pusher plate at one end and a door at the other. EOSAT-1's four rails slide in the dispenser's guide rails; when the door is closed, the rail ends bear on the door and the pusher plate holds the spacecraft against it. The Nova clamps the rails laterally with a force of 1 431 to 4 365 N for a 6U [EXOPOD-NOVA §4.2.1], so that the spacecraft is held without play during launch. Figure 2.5 shows the arrangement schematically.

![Figure 2.5](figures/out/fig_s1_02_5_dispenser.png)

**Figure 2.5** — Dispenser and CubeSat interface, schematic side view: pusher plate and spring, guide rails, rail clamping, door. Not to scale.

This arrangement is the boundary condition for every structural analysis of EOSAT-1 in launch configuration. The rails are supported along their length by the guide rails and clamps and at their ends by the door and pusher plate. A fixed-base analysis that clamps the rail ends only, as the launcher's 40 Hz requirement asks, is a conservative idealisation of that support; Chapter 5 discusses the choice and Chapter 8 the frequencies it gives. The rail faces and ends are the only places where EOSAT-1 touches the dispenser, which is why the CDS controls their dimensions, flatness, material and surface treatment so closely [CDS-14.1, 2.2.12–2.2.13].

### 2.6.2 Transmissibility and isolation

A dispenser does not pass the launcher's vibration unchanged. Its walls, guide rails and clamps have their own modes, and the spacecraft inside, which is a mass on the dispenser's compliance, forms a coupled system with it. At low frequency the CubeSat moves with the dispenser; near the coupled modes the motion is amplified; above them it is attenuated. Measurements and models of this transmissibility have been published for CubeSat dispensers, and they show that the response inside depends on the dispenser design, the CubeSat's mass and stiffness and the clamping arrangement [PIGNATELLI-2018].

In practice, therefore, the environment at the CubeSat's rails differs from the environment at the dispenser's foot. Launcher MPEs are defined at the dispenser's interface with the launcher, and a CubeSat tested at that level, mounted directly on a shaker by its rails or in a test pod, is tested without the dispenser's filtering. Near the coupled modes that can be unconservative; away from them it is conservative. The EXOpod Nova manual reports local amplification near the dispenser's own modes [EXOPOD-NOVA §3.5], which is the reason S1 asks for a stowed first mode of at least 100 Hz as a design goal `[EXTENSION E-07]`: a spacecraft whose modes lie well above the dispenser's first modes stays away from the amplification region.

### 2.6.3 Ejection and tip-off

When the door opens, the pusher spring drives the spacecraft along the guide rails and out. The separation velocity follows from an energy balance: the spring's stored energy, less losses in friction and in accelerating the pusher plate, becomes the kinetic energy of the spacecraft. The rotation rates at separation, called tip-off rates, come from asymmetric friction on the rails, from the offset between the pusher force and the centre of gravity and from the last rail to leave the guide. Validation work on canisterised dispensers has compared measured and modelled ejection dynamics and tip-off [TULLINO-2021].

The EXOpod Nova manual expects tip-off rates below 10 °/s [EXOPOD-NOVA §2.5]. EOSAT-1's simulator starts its detumble analysis from 14 °/s (`aocs.yaml`, also quoted in O1 Chapter 14), which is conservative for the attitude system `[EXTENSION E-16]`. For the structure, tip-off matters through the centre of gravity: the CDS and the dispenser limit the centre-of-gravity offset (Chapter 1, Table 1.3, STR-03) partly to limit the moment of the pusher force about it. Chapter 11 develops the separation dynamics.

---

## 2.7 The loads cycle and coupled loads analysis

For a large spacecraft, the quasi-static factors of a user's guide are only the starting point. The design loads come from a coupled loads analysis (CLA): a dynamic analysis of the launcher and the spacecraft together, using a reduced finite element model of the spacecraft supplied by its builder, driven by forcing functions for each flight event that the launcher authority has derived from flight data. The CLA returns the spacecraft's interface forces and internal loads for each event, and these replace the preliminary factors. Because the spacecraft design changes as it matures, the analysis is repeated: a preliminary cycle at PDR with a preliminary model, a final cycle near CDR with a test-verified or near-final model, and sometimes a verification cycle after the spacecraft's modal survey. NASA-STD-5002 sets the requirements for this process, and ECSS-E-HB-32-26 describes the methods, including load combination, recovery of internal loads and the notching of test inputs against the loads the CLA predicts [NASA-STD-5002; ECSS-E-HB-32-26].

A dispensed CubeSat is outside this process. The launcher's CLA includes the rideshare plate and the dispensers as mass and stiffness, but the individual CubeSats are not modelled, and the launcher authority instead publishes envelope environments at the dispenser interface which cover any CubeSat that meets the frequency and mass rules. The EXOpod Nova manual goes further and advises against building coupled CubeSat–dispenser finite element models to derive loads, because the contact conditions in the rails and clamps are hard to model reliably, and recommends using transfer functions derived from tests instead [EXOPOD-NOVA §3.6].

For EOSAT-1, the quasi-static factors of Section 2.2 are therefore used directly as limit loads, without a CLA. The random MPE is used directly at the rails, enveloped as in Section 2.4.3, and the margin against dispenser amplification is provided by the frequency goal and the protoflight test. And the "loads cycle" of a CubeSat project shrinks to a review of the environment specification at each phase: if the launch changes, or the launcher authority revises its guide (the SpaceX guide reached version 11 in August 2026), the specification is updated and every margin recomputed. The scripts in `analysis/` exist so that this recomputation takes minutes.

---

## 2.8 EOSAT-1's environment specification

Table 2.2 collects the environments that the rest of the book uses. It is the loads specification for EOSAT-1 in the sense of Chapter 1, Table 1.4: the single place where each environment is stated, with its source.

**Table 2.2** — EOSAT-1 mechanical environment specification (limit environments; factors of safety and test factors are applied in Chapter 4 and Chapter 13).

| Environment | Value | Applies at | Source |
|---|---|---|---|
| Quasi-static, axial (deployment axis Z) | 10 g limit; 1 213.9 N at 12.378 kg (1 216.0 N at the former 12.40 kg, WE 2.1) | Spacecraft CG | E-02; SPX-RPUG Table 4-1 |
| Quasi-static, lateral (RSS of X and Y) | 17 g limit; 2 063.6 N (2 067.2 N at the former 12.40 kg) | Spacecraft CG | E-02; SPX-RPUG Table 4-1 |
| Minimum first elastic mode (fixed at rails) | 40 Hz requirement; 100 Hz design goal | Spacecraft | SPX-RPUG §4.1.1; E-07 |
| Sine MPE (teaching and notching only) | 1.4 g axial, 1.5 g lateral, 5–100 Hz | Dispenser interface | E-04; SPX-RPUG Table 4-2 |
| Sine signature survey | 0.25 g, 5–2 000 Hz, 2 oct/min | Shaker interface | E-04 |
| Random MPE | 5.57 g rms (breakpoints of Table 2.1) | Dispenser interface | E-03; SPX-RPUG Table 4-6 |
| Random protoflight test | max(MPE + 3 dB, GEVS workmanship), 8.19 g rms, 1 min per axis, 3 axes | Rails (shaker interface) | E-03; NUMBERS H3.5 |
| Shock | SRS ($Q = 10$) 30 g at 100 Hz to 1 000 g at 1–10 kHz; no system-level test planned; basis in §13.7 and S1-DR-02 [to be checked against SPX-RPUG §6.1 and Table 6-2] | Dispenser interface | E-05; SPX-RPUG Table 4-5 |
| Dynamic amplification for analysis | $Q = 10$ unless test data exist | All response analyses | E-12 |
| Tip-off rate (for separation analysis) | below 10 °/s | At separation | EXOPOD-NOVA §2.5; E-16 |

*[Source: EOSAT1_EXTENSIONS.md E-02 to E-05, E-07, E-12, E-16; NUMBERS H3; analysis/ch02_environments.py]*

---

## 2.9 Verification statement for this chapter

The numbers of this chapter are verified by analysis: each g_rms by the exact segment integral and an independent numerical integration, the quasi-static forces by hand and by dimensional check, the crossover by the inverse-square scaling check and the SRS values by the pseudo-velocity identity (NUMBERS_ch02). The environment specification itself is verified by review of design at SRR and PDR against the issue of the launcher guide and dispenser manual then current; the reviewers check each line of Table 2.2 against its source clause. The protoflight test of Chapter 13 verifies by test that EOSAT-1 survives the random envelope. Finding S1-DR-02 is closed by supplier data or by the analysis of option (b).

---

## Summary

A launcher's mechanical environment reaches a CubeSat as envelopes: quasi-static load factors below the first mode, a sine spectrum from 5 to 100 Hz, a random spectrum from 20 to 2 000 Hz, an acoustic spectrum and a shock response spectrum. Each is defined at a particular interface and represents a maximum expected environment without factors of safety. For EOSAT-1 in an EXOpod Nova on a SpaceX rideshare, the quasi-static limit loads are 10 g axial and 17 g lateral, giving interface forces of 1 216.0 N and 2 067.2 N; the lateral force is of the same order as the dispenser's clamping force, so the rail interface behaves as a preloaded joint.

The g_rms of a breakpoint spectrum is computed exactly by integrating each log-log segment as a power law; the SpaceX MPE gives 5.568 g rms, and a linear-coordinate trapezoid overestimates it by 7.33 %. EOSAT-1's protoflight random level is the envelope of the MPE plus 3 dB and the GEVS workmanship spectrum, 8.19 g rms. The sine crossover of a shaker with a 25 mm stroke against the 1.4 g sine MPE is 5.27 Hz. The interface shock SRS reaches 160 g at the imager's 300 Hz mode, almost four times its random load, and the open documents do not quantify the dispenser's attenuation (S1-DR-02). The dispenser filters and amplifies the launcher's vibration near its own modes, which is the reason for EOSAT-1's 100 Hz frequency goal, and its manual recommends test-derived transfer functions over coupled CubeSat–dispenser models. A dispensed CubeSat therefore uses the published envelopes directly in place of a coupled loads analysis.

---

## Problems

1. **GEVS levels.** Compute the g_rms of the GEVS Table 2.4-3 qualification spectrum (0.16 g²/Hz from 50 to 800 Hz, with slopes of +6 dB/oct below 50 Hz from 20 Hz and −6 dB/oct above 800 Hz to 2 000 Hz, which give about 0.026 g²/Hz at both ends) and the acceptance spectrum (half the ASD everywhere). Show that the ratio of the two is exactly 3 dB.
   *Answer: 14.12 and 9.99 g rms (14.14 and 10.00 if the rounded end values 0.026 and 0.013 g²/Hz are used as breakpoints); 20 log₁₀(14.12/9.99) = 3.01 dB, the ratio of ASDs being 2.*

2. **Exact and approximate integration.** A spectrum is 0.02 g²/Hz flat from 20 to 1 000 Hz and then falls at −6 dB/oct to 2 000 Hz. Compute its g_rms exactly and with a straight-line approximation in linear ASD between 1 000 and 2 000 Hz. Quantify the error.
   *Answer: ASD at 2 000 Hz is 0.00502 g²/Hz; exact 5.443 g rms; linear 5.667 g rms; error +4.1 %.*

3. **Shaker stroke.** For a 1.5 g lateral sine at 5 Hz, find the peak-to-peak displacement. Can a shaker with 25.4 mm peak-to-peak stroke run it? Find its crossover frequency.
   *Answer: 29.81 mm; no; 5.42 Hz.*

4. **Which factors apply to the battery bracket?** Do the SpaceX quasi-static factors of Table 4-1 apply to the design of EOSAT-1's internal battery bracket? Explain the guide's warning, and say which analysis of this book sets the bracket's design load.
   *Answer guide: no; the factors are net loads at the CG of the assembly and do not cover the dynamic amplification of internal components; the random response analysis (Miles' equation and its exact SDOF check, Chapter 9) with the bracket's frequency sets the load.*

5. **Acoustic pressure.** Convert an overall sound pressure level of 139.3 dB (reference 20 µPa) to an rms pressure.
   *Answer: 184.5 Pa.*

6. **Coupled models.** Explain why the EXOpod Nova manual advises against coupled CubeSat–dispenser finite element models for load derivation. What would you do instead to establish the environment at EOSAT-1's rails?
   *Answer guide: rail and clamp contact conditions are nonlinear and hard to model; use the supplier's test-derived transfer functions, or measure with an instrumented test pod on the shaker, and keep the CubeSat's modes away from the dispenser's.*

7. **A different launcher.** If EOSAT-1 flew on a launcher whose MPE is 0.04 g²/Hz flat from 20 to 2 000 Hz, what would the MPE, the MPE plus 3 dB, and the protoflight envelope (with the GEVS workmanship floor) be? By how much would the protoflight g_rms change from 8.19 g rms?
   *Answer: 8.90, 12.59 and 12.59 g rms (the MPE plus 3 dB lies above workmanship everywhere); +53.7 %.*

8. **Separation velocity.** A dispenser spring stores 7.0 J, of which 85 % reaches EOSAT-1 as kinetic energy (the rest goes into the pusher plate and friction; both figures are assumptions for this problem). Estimate the separation velocity of the 12.40 kg spacecraft.
   *Answer: 0.980 m/s.*

---

## References

1. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026. [SPX-RPUG]
2. Exolaunch GmbH, *EXOpod Nova User Manual*, Revision 1.2, June 2024. [EXOPOD-NOVA]
3. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 9 February 2022. [CDS-14.1]
4. NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS)*, GSFC-STD-7000B, 28 April 2021. [GEVS]
5. ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. [ECSS-E-ST-10-03]
6. ECSS, *Space engineering — Spacecraft mechanical loads analysis handbook*, ECSS-E-HB-32-26A, 19 February 2013. [ECSS-E-HB-32-26]
7. ECSS, *Space engineering — Mechanical shock design and verification handbook*, ECSS-E-HB-32-25A, 14 July 2015. [ECSS-E-HB-32-25]
8. NASA, *Load Analyses of Spacecraft and Payloads*, NASA-STD-5002 Revision B, 10 March 2026. [NASA-STD-5002]
9. NASA, *Dynamic Environmental Criteria*, NASA-HDBK-7005, 13 March 2001. [NASA-HDBK-7005]
10. NASA, *Pyroshock Test Criteria*, NASA-STD-7003A, 20 December 2011. [NASA-STD-7003]
11. D. Pignatelli, R. Nugent, J. Puig-Suari and J. Carnahan, "Update on Improving Launch Vibration Environments for CubeSats", AIAA/USU Conference on Small Satellites, 2018. [PIGNATELLI-2018]
12. S. K. Tullino, E. D. Swenson and J. L. M. Tullino, "Validating Deployment Dynamics of the Canisterized Satellite Dispenser (CSD)", AIAA/USU Conference on Small Satellites, 2021. [TULLINO-2021]
