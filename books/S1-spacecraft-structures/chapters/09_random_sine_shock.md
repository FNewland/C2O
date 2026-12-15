# Chapter 9 — Random vibration, sine and shock response

> **Recommended background.** Chapter 2 (the launch and deployer environments, the g_rms of a breakpoint spectrum, the sine crossover and the shock response spectrum as a specification), Chapter 4 (factors of safety and the 3σ convention), Chapter 6 (the stowed wing panel and its hold-down grid) and Chapter 8 (single and multiple degree-of-freedom dynamics, modal participation and effective mass). GEVS (GSFC-STD-7000B) Tables 2.2-3 and 2.4-4; NASA-HDBK-7005 for the statistics of dynamic environments; ECSS-E-HB-32-26 for loads analysis and ECSS-E-HB-32-25 for shock.

Chapter 2 described what the launcher and the dispenser put into EOSAT-1's rails. Chapter 8 described how the spacecraft's structure resonates. This chapter joins the two: it takes an input spectrum and turns it into the acceleration of a unit, the force in a bracket, the load on a hold-down point and the fatigue damage in a bolt. For a CubeSat these numbers usually set the design of everything inside the frame. The quasi-static factors of Chapter 2 size the rails; the random response sizes the unit brackets, the fasteners and the stowed panels, because a unit on a bracket with a resonance in the 80–500 Hz plateau of the test spectrum sees accelerations several times the quasi-static factors.

The chapter first sets out the statistical description of a random vibration that every response calculation relies on. It then derives the response of a single oscillator to a random base input, exactly and by Miles' equation, and of a structure with many modes by modal superposition. It turns those responses into design loads and fatigue damage. Finally it treats the two deterministic environments, sine and shock, with the same oscillator. The EOSAT-1 examples are the imager on its bracket, the stowed wing panel on its twelve hold-down points, the fatigue of a wing hinge-bracket bolt, and the shock response spectrum of a synthetic separation shock.

## Learning objectives

By the end of this chapter, you will be able to:

1. Compute the response PSD and g_rms of a single- or multiple-degree-of-freedom system to a base PSD, by Miles' equation and by exact integration, and state when the two differ
2. Turn an rms response into a design load with the 3σ convention, and estimate fatigue damage with Rice's zero-crossing rate and Miner's rule
3. Compute the response of a mode to a swept sine and judge whether the sweep rate lets it reach steady state
4. Compute a shock response spectrum, check it against a closed form, and use it to argue whether a shock test is needed
5. Assemble unit loads for EOSAT-1 from these methods and state how each is verified

---

## 9.1 Random processes for engineers

### 9.1.1 What a PSD describes

The random vibration at a dispenser interface is the sum of many contributions: acoustic pressure on the fairing, turbulent flow, engine vibration carried through the structure. No two flights produce the same time history, so a specification describes the statistics of the motion. The description rests on assumptions about the process. It is taken as **stationary**: its statistics do not change over the time considered, which for a test of one minute per axis is true by construction and for a launch phase of a few tens of seconds is a reasonable idealisation. It is taken as **Gaussian**: the instantaneous acceleration follows a normal distribution with zero mean. And it is taken as **ergodic**: averages over time on one record equal averages over many records, so a single test run is representative.

Under these assumptions a single function describes the process: the acceleration spectral density $P(f)$, in g²/Hz, which gives the mean-square acceleration per unit bandwidth. Its integral over frequency is the mean square, and its square root the rms value, which for a zero-mean process is also the standard deviation $\sigma$:

$$\sigma^2 = \int_0^\infty P(f)\,df$$

Chapter 2 integrated EOSAT-1's spectra exactly: 5.57 g rms for the SpaceX rideshare MPE, 6.79 g rms for the GEVS workmanship spectrum and 8.19 g rms for the protoflight envelope of E-03 (NUMBERS H3) [SPX-RPUG; GEVS].

*[Source: NASA-HDBK-7005, definitions of stationary random environments and spectral density.]*

### 9.1.2 Moments, zero crossings and peaks

A PSD carries more than the rms. Its spectral moments $m_k = \int f^k P(f)\,df$ describe how fast the process oscillates. The rate of zero crossings with positive slope, from Rice's analysis of Gaussian noise, is

$$\nu_0^+ = \sqrt{\frac{m_2}{m_0}}$$

For the response of a lightly damped mode, almost all the energy sits near the natural frequency and $\nu_0^+ \approx f_n$. Such a response is called **narrow-band**: it looks like a sine wave at $f_n$ whose amplitude wanders slowly. The instantaneous values of a narrow-band Gaussian process are normally distributed, but its peaks (the local maxima, one per cycle) follow a Rayleigh distribution. The probability that a given peak exceeds $a\sigma$ is

$$P(\mathrm{peak} > a\sigma) = e^{-a^2/2}$$

so 1.11 % of the peaks exceed 3σ and 0.034 % exceed 4σ. In a duration $T$ there are about $\nu_0^+ T$ peaks, and the expected value of the largest of them, in multiples of $\sigma$, is approximately (Davenport's result for large $\nu_0^+ T$)

$$\frac{a_{max}}{\sigma} \approx \sqrt{2\ln(\nu_0^+ T)} + \frac{0.5772}{\sqrt{2\ln(\nu_0^+ T)}}$$

For a mode at 300 Hz in a one-minute test, $\nu_0^+ T$ = 18 000. The expected largest peak is 4.56σ; about 200 peaks exceed 3σ and about 6 exceed 4σ (`analysis/ch09_random_response.py`). Figure 9.1 shows the two distributions.

![Figure 9.1](figures/out/fig_s1_09_1_peaks.png)

**Figure 9.1** — Distribution of instantaneous acceleration (one-sided Gaussian) and of the peaks of a narrow-band response (Rayleigh), in multiples of σ. The shaded tail is the 1.1 % of peaks above the 3σ design convention; the dash-dot line is the expected largest peak in 60 s for a 300 Hz mode.

The design convention of Section 9.4 uses 3σ. It is a convention for an equivalent static load, agreed between the people who write the factors of safety and the people who use them; the largest peak in a test is higher. Section 9.4 returns to why that is acceptable.

---

## 9.2 Response of a single oscillator to base random excitation

### 9.2.1 The exact integral

Chapter 8 derived the absolute-acceleration transmissibility of a mass $m$ on a spring $k$ and damper $c$ whose base moves with acceleration $\ddot{x}_b$. With $r = f/f_n$ and $\zeta = 1/(2Q)$,

$$|H(f)|^2 = \frac{1 + (2\zeta r)^2}{(1 - r^2)^2 + (2\zeta r)^2}$$

For a linear system driven by a stationary random input, the output PSD is the input PSD multiplied by the squared modulus of the transfer function, frequency by frequency. The response mean square of the mass is therefore

$$\sigma_x^2 = \int_{f_1}^{f_2} |H(f)|^2\, P_{in}(f)\,df$$

where $f_1$ and $f_2$ are the limits of the input spectrum. This is the **exact** SDOF result: no approximation beyond linearity and the idealisation of the item as one mode. It is evaluated numerically, on a logarithmic frequency grid fine enough to resolve the resonance peak (its half-power bandwidth is $f_n/Q$, 30 Hz for a Q = 10 mode at 300 Hz).

Figure 9.2 shows the three curves for EOSAT-1's imager on its bracket: the input envelope, the squared transmissibility and their product. The product is concentrated in a band about the resonance, so most of the response comes from a narrow strip of the input.

![Figure 9.2](figures/out/fig_s1_09_2_response_psd.png)

**Figure 9.2** — WE 9.1: input PSD (EOSAT-1 protoflight envelope, 8.19 g rms), squared transmissibility of a 300 Hz, Q = 10 oscillator (right axis) and the response PSD at the imager's centre of gravity (13.73 g rms).

### 9.2.2 Miles' equation and its assumptions

If the input PSD is flat at the level $P_n$ around the resonance, the integral can be taken over all frequencies. The integral of $|H|^2$ from zero to infinity is $\pi f_n (1 + 4\zeta^2)/(4\zeta)$ (Appendix C derives it), and with $1/(4\zeta) = Q/2$,

$$\sigma_x^2 = \frac{\pi}{2} f_n Q P_n (1 + 4\zeta^2)$$

Dropping the $4\zeta^2$ term, which is 1 % of the result at Q = 10, gives **Miles' equation**:

$$\sigma_x = \sqrt{\frac{\pi}{2} f_n Q P_n}$$

It is the most used formula in spacecraft random vibration, and its assumptions should be stated whenever it is used:

1. the item behaves as a single mode, with the mass that moves in that mode equal to the item's mass;
2. damping is viscous and small, so the response is narrow-band;
3. the input PSD is flat across the half-power band $f_n \pm f_n/(2Q)$, at the value $P_n = P(f_n)$;
4. the response is dominated by the resonant band, so the band limits of the input do not matter.

Assumptions 3 and 4 fail in known places. Near a step or a steep slope of the input spectrum, $P(f_n)$ is not representative of the band. Near the ends of the input band, the exact integral loses the part of the resonance that lies outside the band while Miles' equation keeps it. Assumption 1 fails for an item that participates in several modes, which Section 9.3 treats.

Figure 9.3 maps the error of Miles' equation against the exact integral over EOSAT-1's two spectra, for Q = 10. On the SpaceX MPE, between 100 and 1500 Hz, the error lies between −7.3 % (at 700 Hz, just below the step from 0.015 to 0.030 g²/Hz) and +8.9 % (at 804 Hz, just above it). It exceeds 10 % only below 21.9 Hz and at 2000 Hz, where half of the resonance falls outside the specified band. On the envelope the plateau from 80 to 500 Hz is flat, and for modes between 150 and 450 Hz the error is below 0.4 %; it grows to about 1 % at 100 Hz and to 2.8 % at 81 Hz, where part of the resonance band lies on the rising slope.

![Figure 9.3](figures/out/fig_s1_09_3_miles_error.png)

**Figure 9.3** — Error of Miles' equation relative to the exact SDOF integral, Q = 10, for natural frequencies across the SpaceX MPE and the EOSAT-1 protoflight envelope. The shaded band is ±10 %. The excursions at 700–800 Hz are the MPE's step; the large positive errors at the band edges come from the part of the resonance outside 20–2000 Hz.

The practical rule is to use Miles' equation for a first estimate and for checks by hand, and to integrate exactly whenever the mode sits near a breakpoint, near a band edge, or in a spectrum that changes by more than about 3 dB across the half-power band. The integral takes a few lines of code (`analysis/ch09_psd.py`) and removes the question.

*[Source: GEVS §2.4.2 for the spectra; the derivation is standard and repeated in Appendix C.]*

### 9.2.3 Worked example 9.1: the imager on its bracket

**Inputs.**

- Imager mass 1.10 kg (`tcs.yaml` payload node; the current datasheet value of 1.26 kg is finding S1-DR-10).
- First mode of the imager on its bracket and deck: 300 Hz, the E-13 design target `[EXTENSION E-13]`; Chapter 6 showed that the 12 mm ribbed −Z deck allows it if the bracket alone reaches 384.7 Hz.
- Damping Q = 10 `[EXTENSION E-12]`, with Q = 25 as the sensitivity case.
- Input: the EOSAT-1 protoflight envelope, 8.19 g rms, 1 min per axis `[EXTENSION E-03]`; at 300 Hz the envelope is set by the GEVS workmanship plateau, 0.0400 g²/Hz (NUMBERS H3.6).

**Method.** Miles' equation; exact integration of $|H|^2 P_{in}$ over 20–2000 Hz on a 20 001-point logarithmic grid; Rice's $\nu_0^+$ from the response moments; 3σ equivalent static load $F = 3\sigma_x m g_0$ (`analysis/ch09_random_response.py`; baseline values reproduced from NUMBERS H5).

**Results.** Miles' equation gives

$$\sigma_x = \sqrt{\frac{\pi}{2}\times 300 \times 10 \times 0.0400} = 13.73\ \mathrm{g\ rms}$$

and the exact integral gives 13.74 g rms, a difference of −0.08 %. The response's zero-crossing rate is 300.0 Hz. The 3σ acceleration is 41.2 g and the equivalent static interface force

$$F_{3\sigma} = 1.10 \times 41.2 \times 9.80665 = 444\ \mathrm{N}$$

Table 9.1 shows how the result moves with the two assumed inputs.

**Table 9.1** — WE 9.1 sensitivity: imager response to the protoflight envelope for three natural frequencies, two damping values and the Chapter 6/8 bracket allocation.

| $f_n$ (Hz) | Q | $P(f_n)$ (g²/Hz) | Miles (g rms) | Exact (g rms) | 3σ (g) | $F_{3\sigma}$ (N) |
|---|---|---|---|---|---|---|
| 150 | 10 | 0.0400 | 9.71 | 9.67 | 29.1 | 314 |
| 150 | 25 | 0.0400 | 15.35 | 15.31 | 46.0 | 497 |
| 300 | 10 | 0.0400 | 13.73 | 13.74 | 41.2 | 444 |
| 300 | 25 | 0.0400 | 21.71 | 21.69 | 65.1 | 703 |
| 384.7 | 10 | 0.0400 | 15.55 | 15.56 | 46.6 | 503 |
| 600 | 10 | 0.0334 | 17.73 | 18.23 | 53.2 | 574 |
| 600 | 25 | 0.0334 | 28.03 | 28.33 | 84.1 | 907 |

*[Source: `analysis/ch09_random_response.py`; NUMBERS_ch09 R9.1–R9.12.]*

**Sanity check.** The response scales as $\sqrt{f_n Q}$ on a flat plateau, so doubling $f_n$ from 150 to 300 Hz multiplies it by $\sqrt{2}$: 9.71 × 1.414 = 13.73, as tabulated. Raising Q from 10 to 25 multiplies it by $\sqrt{2.5}$ = 1.581: 13.73 × 1.581 = 21.71, as tabulated. At 600 Hz the mode sits above the end of the plateau at 500 Hz, where the envelope falls and then rises again into the MPE + 3 dB step, and Miles' equation is 2.7 % low against the integral, as Figure 9.3 predicts. Dimensionally, $\sqrt{\mathrm{Hz}\cdot \mathrm{g^2/Hz}}$ = g.

**Interpretation.** The imager's random load, 444 N at 3σ, is 2.4 times its quasi-static lateral limit load (Chapter 1, WE 1.1) and sets the design of its bracket, fasteners and deck. On the plateau a stiffer bracket raises the load instead of reducing it: 384.7 Hz gives 503 N against 444 N at 300 Hz, because the response grows as $\sqrt{f_n}$. The damping assumption is worth 58 % in load between Q = 10 and Q = 25, and the test of Chapter 13 measures Q in the low-level runs before going to full level for that reason. If the editor adopts the datasheet mass of 1.26 kg (S1-DR-10), the 3σ force becomes 509 N. With the SpaceX MPE alone (no test margin), the same mode responds at 8.41 g rms, 25.2 g at 3σ; the factor of 1.63 between the two is the cost of testing to the envelope instead of the launcher's minimum (open question 2 of the plan).

---

## 9.3 MDOF random response by modal superposition

### 9.3.1 Modal superposition

A structure with many modes responds in all of them. Chapter 8 showed that, for a base-excited structure in the relative coordinates $\mathbf{u} = \boldsymbol{\Phi}\mathbf{q}$ with mass-normalised modes, each modal coordinate obeys

$$\ddot q_i + 2\zeta_i\omega_i \dot q_i + \omega_i^2 q_i = -\Gamma_i\,\ddot x_b, \qquad \Gamma_i = \boldsymbol{\phi}_i^T \mathbf{M}\mathbf{r}$$

where $\mathbf{r}$ is the rigid-body vector of the excitation direction and $\Gamma_i^2$ is the effective mass of mode $i$. In the frequency domain, with $\Omega = 2\pi f$, the relative displacement per unit base acceleration at degree of freedom $j$ is

$$H_{u,j}(f) = \sum_i \frac{-\phi_{ji}\Gamma_i}{\omega_i^2 - \Omega^2 + 2i\zeta_i\omega_i\Omega}$$

and the absolute acceleration is $H_{a,j} = 1 - \Omega^2 H_{u,j}$. Any other response that is a linear function of the displacements (a spring force, a stress, a bolt load) has a transfer function built the same way from the modal values of that quantity. The response PSD is $|H|^2 P_{in}$ and its integral the mean square, exactly as for one mode.

The modes add with their phases inside $H$, before squaring. Adding the rms responses of individual modes by root-sum-square is a common shortcut that assumes the modes are uncorrelated; it is close when the modes are well separated and wrong when two modes are close in frequency and of opposite sign at the point of interest.

### 9.3.2 Truncation and checks

A model keeps a finite number of modes, and the analyst has to show that enough are kept. The cumulative effective mass of the retained modes should approach the mass free to move; the remainder sits at the supports or in high modes. The response quantity should converge as modes are added. And a second route should agree: a direct frequency-response solution of the full model, which uses no modal truncation, or a closed form for a simple case. Problem 9.8 does this for a two-mass chain, where modal superposition and direct solution agree to machine precision when the damping matrix is built to be exactly modal.

### 9.3.3 Worked example 9.2: the stowed wing panel on its hold-down grid

Chapter 6 found that the stowed wing panel, a 1.6 mm FR-4 plate of 0.535 kg held at its four corners as E-06 proposed, has its first mode at 13.98 Hz, and recorded finding S1-DR-04. The adopted repair is a 3 × 4 grid of twelve hold-down points, 10 mm in from the edges, which gives 127.97 Hz (Chapter 6, Table 6.1). Chapter 8 carries that panel in the system model. This example computes what the twelve points carry in the random test, which is the load the tie line and snubbers of Chapter 11 must hold.

**Inputs.**

- Panel 209 × 342 mm, 7.48 kg/m² including cells and hardware share (NUMBERS H4); FR-4 1.6 mm, $E$ = 20 GPa, $\nu$ = 0.13 `[EXTENSION E-06]`; $D$ = 6.94 N·m.
- Hold-down points on a 3 × 4 grid, 10 mm from the edges (Chapter 6, WE 6.3); points modelled as linear springs of $10^8$ N/m (effectively rigid) for the baseline and $10^6$ N/m for a compliant-snubber sensitivity [ASSUMPTION: snubber stiffness].
- Out-of-plane base input: the protoflight envelope; Q = 10 for every mode, Q = 25 as sensitivity.

**Method.** Ritz model of a free Kirchhoff plate with a Legendre-product basis of degree 14 (225 functions), the hold-down springs added to the stiffness; mass-normalised modes by `scipy.linalg.eigh`; participation factors with the rigid translation $w = 1$; support forces $F_k = k_s w(x_k, y_k)$ by modal superposition of 60 modes (to 1563 Hz) over 20–2000 Hz. Independent checks: the rigid-support first frequency against Chapter 6's separate implementation, a degree-12 basis, and a direct frequency-response solution in the full Ritz space with structural damping $\eta = 2\zeta$ (`analysis/ch09_random_response.py`).

**Results.** Table 9.2 lists the modes and support loads, and Figure 9.4 compares the first mode on four and on twelve points.

**Table 9.2** — WE 9.2: modes and support loads of the stowed wing panel on twelve hold-down points, protoflight envelope.

| Quantity | Value |
|---|---|
| First mode (rigid points) | 127.96 Hz (Chapter 6: 127.97 Hz) |
| Effective mass of mode 1 | 0.062 kg (11.6 % of 0.535 kg) |
| Mode with the largest effective mass | 189.5 Hz, 0.364 kg (67.9 %) |
| Cumulative effective mass, 60 modes | 87.7 % |
| Largest support force, rms / 3σ | 9.62 N / 28.9 N (centre column, second row) |
| Same, direct solution (independent route) | 9.63 N rms |
| Same, Q = 25 | 15.2 N / 45.7 N |
| Same, compliant snubbers ($10^6$ N/m) | 9.74 N rms; first mode 127.5 Hz |
| Same, SpaceX MPE input | 5.91 N rms |
| Sum of all support forces (base reaction), rms | 39.7 N |
| Hinge-side row of four points, rms | 7.88 N |
| Panel centre acceleration | 18.5 g rms |

*[Source: `analysis/ch09_random_response.py`; NUMBERS_ch09 R9.13–R9.27.]*

![Figure 9.4](figures/out/fig_s1_09_4_panel_mode.png)

**Figure 9.4** — First mode of the stowed wing panel held at four corner points (E-06, 13.98 Hz) and on the twelve-point grid of Chapter 6 (127.96 Hz), from the Ritz model of WE 9.2. Triangles mark the hold-down points; the black contour is the nodal line.

**Sanity check.** The first frequency matches Chapter 6's independent Ritz implementation to 0.01 Hz, and the degree-12 basis gives 128.05 Hz and 9.60 N, so the basis has converged for this purpose. The modal and direct solutions agree to 0.1 %. As a bound, if the whole 0.535 kg panel moved in one Q = 10 mode at 189.5 Hz on the 0.04 g²/Hz plateau, Miles' equation would give 10.9 g rms and a total base reaction of 57 N rms; the computed 39.7 N is lower because only 68 % of the mass participates in that mode and the rest is spread over others or sits at the supports. Twelve points sharing 39.7 N would average 3.3 N each if they shared equally; the interior points carry more than the edge points because the panel's curvature is largest away from its edges, and the largest is 9.62 N.

**Interpretation.** The 28.9 N 3σ force at the most loaded point, 45.7 N if Q = 25, is the dynamic load a snubber must carry without the stack lifting off it; Chapter 11 turns it into the tie-line preload. And the panel's first mode carries little effective mass: the mode that loads the supports and couples with the spacecraft is the sixth, at 189.5 Hz, with two-thirds of the panel's mass. Chapter 8's lumped model represents each wing by one oscillator at 127.97 Hz carrying the whole wing mass, which places all the wing's mass at the lowest frequency and is conservative for the system's first-mode requirement. The finite element model of Chapter 10 makes the same choice, so its first wing-dominated mode will sit near 128 Hz with more effective mass than the real panel would give it.

---

## 9.4 Design loads from random response

### 9.4.1 The 3σ convention

The response of Section 9.2 is a random process with a known σ. Design needs a number to put into a stress analysis, with the factors of safety of Chapter 4 applied to it. The convention used at GSFC, and by this book, is the **3σ** value: the stress analysis applies three times the rms acceleration as an equivalent static load. GEVS requires at least 3σ peaks for random-vibration loads and applies its random-vibration factors of safety to them [GEVS, Table 2.2-3, note 4]. ECSS treats the random response as one of the load cases of the loads cycle and leaves the statistical level to the project [ECSS-E-HB-32-26]; this book uses 3σ throughout, so that the factors of Chapter 4 apply in the same way to every load case (Table 4.5).

Section 9.1.2 showed that the largest peak of a one-minute test at 300 Hz is about 4.6σ, so a 3σ load is exceeded about 200 times in the test. That is consistent with how the convention is used. The 3σ load is a design load, multiplied by a yield factor and an ultimate factor before it is compared with the material's strength. With the Phase B ultimate multiplier of 1.875 (NUMBERS H6.2), the design ultimate load is 5.6σ, above the expected largest peak. The convention also assumes linear behaviour; a joint that gaps or a part that yields under the largest peaks changes the response, and those are checked separately (Chapter 7 for gapping).

For an item whose response is not narrow-band, such as a deck responding in several modes, the 3σ value of each response quantity is taken separately, from its own transfer function. Combining 3σ accelerations from separate axes into a simultaneous load is a project decision; this book applies the three axes as separate load cases, as the test does.

### 9.4.2 Fatigue under random loading

A random test or a launch accumulates damage at every stress cycle, including the many small ones. For metals the damage is counted with Miner's rule, $D = \sum n_i/N_i$, where $n_i$ is the number of cycles at stress amplitude $S_i$ and $N_i$ the number to failure at that amplitude from an S–N curve. Failure is predicted at $D = 1$; a design is accepted when the damage of the specified exposure, multiplied by a life (scatter) factor set by the project, stays below 1.

For a narrow-band Gaussian stress with rms $\sigma_s$ and zero-crossing rate $\nu_0^+$, and an S–N curve of the Basquin form $N S^b = C$, the Rayleigh distribution of peak amplitudes gives the damage in time $T$ in closed form:

$$D = \frac{\nu_0^+ T}{C}\left(\sqrt{2}\,\sigma_s\right)^b \,\Gamma\!\left(1 + \frac{b}{2}\right)$$

A coarser and widely used approximation, Steinberg's three-band method, puts 68.3 % of the cycles at 1σ, 27.1 % at 2σ and 4.33 % at 3σ and sums the three Miner terms. The two methods agree within 6 % in the examples of this chapter, and the agreement is the cross-check used below.

### 9.4.3 Worked example 9.3: fatigue of a wing hinge-bracket bolt

**Inputs.**

- Hinge brackets: two per wing, each fixed by two M2.5 A286 bolts (Chapter 7, `[EXTENSION S1-X7-02]`); tensile stress area 3.39 mm².
- External load: the summed out-of-plane reactions of the hinge-side row of four hold-down points from WE 9.2, doubled for the two panels of the stack [ASSUMPTION: both panels load the root brackets equally; conservative], shared equally by the four bolts.
- Bolt load factor $\Phi$ = 0.2, the share of the external load that reaches a preloaded bolt [ASSUMPTION: Chapter 7 method; replace with the joint's computed value].
- S–N curve for the bolt thread: $N = 10^6 (100\ \mathrm{MPa}/S)^5$ in alternating stress [ASSUMPTION: illustrative curve for a rolled thread; take the curve for the actual fastener and preload from the project's materials database].
- Exposures: protoflight test, 60 s per axis on the envelope, counted for the out-of-plane axis only; an integrated acceptance run of the loaded dispenser, 60 s at the MPE [ASSUMPTION]; flight, 120 s at the MPE [ASSUMPTION].
- Life factor 4 on the total exposure [ASSUMPTION: take the project's value].

**Method.** Bolt stress PSD from the WE 9.2 modal model; $\sigma_s$ and $\nu_0^+$ from its moments; damage by the Rayleigh closed form and by the three-band method (`analysis/ch09_fatigue.py`).

**Results.** Table 9.3 gives the damage for each exposure.

**Table 9.3** — WE 9.3: random-vibration damage in one hinge-bracket bolt.

| Exposure | Hinge load (N rms) | Bolt stress (MPa rms) | $\nu_0^+$ (Hz) | Cycles | $D$ (Rayleigh) | $D$ (three-band) |
|---|---|---|---|---|---|---|
| Protoflight test, envelope, 60 s | 15.76 | 0.232 | 221 | 13 280 | 1.69 × 10⁻¹⁴ | 1.79 × 10⁻¹⁴ |
| Dispenser acceptance, MPE, 60 s | 9.73 | 0.144 | 231 | 13 862 | 1.58 × 10⁻¹⁵ | 1.67 × 10⁻¹⁵ |
| Flight, MPE, 120 s | 9.73 | 0.144 | 231 | 27 725 | 3.17 × 10⁻¹⁵ | 3.35 × 10⁻¹⁵ |
| Total | | | | | 2.17 × 10⁻¹⁴ | 2.29 × 10⁻¹⁴ |

*[Source: `analysis/ch09_fatigue.py`; NUMBERS_ch09 R9.28–R9.36.]*

With the life factor of 4 the damage is 8.7 × 10⁻¹⁴. Holding the shape of the exposure fixed, the bolt's rms stress in the protoflight test could rise to 95.2 MPa before the factored damage reached 1, 410 times the computed 0.232 MPa. If the joint lost its preload and the bolt carried the whole external load ($\Phi$ = 1), the stress would be 1.16 MPa rms and the factor 82.

**Sanity check.** The two damage methods agree within 6 %. The bolt's zero-crossing rate, 221 Hz, lies between the panel's first mode and its mass-dominant sixth mode, as it should for a response fed by several modes. A 15.76 N rms load on four bolts of 3.39 mm² is 1.16 MPa rms of external stress, and the load factor of 0.2 gives 0.232 MPa: the arithmetic of the bolt is that of Chapter 7.

**Interpretation.** Random fatigue does not size a preloaded fastener carrying a panel's inertia, by a factor of several hundred, and it would not even if the joint gapped. The result is still worth having. It shows where fatigue does matter: in parts with no preload to protect them and with large dynamic stress, such as the leads of tall components on a board, where Chapter 7 found peaks of 160 MPa of alternating bending in an unstaked capacitor lead; Problem 9.4 shows how quickly a stress of that order uses up a fatigue life. And it establishes the method, which a reviewer will expect to see, with its number, for every part whose fatigue is claimed to be negligible.

---

## 9.5 Sine response and sweep effects

### 9.5.1 Steady-state sine response

A sine input at a single frequency produces a steady-state response equal to the input amplitude times $|H(f)|$. At resonance the amplification is $\sqrt{1 + (2\zeta)^2}/(2\zeta)$, which is 10.05 for Q = 10. Away from resonance it falls quickly: below the mode, a structure follows its base with an amplification $1/(1 - r^2)$, and a mode well above the input band responds almost quasi-statically.

EOSAT-1's sine environment is the RPUG MPE of 1.4 g axial and 1.5 g lateral from 5 to 100 Hz, used here for teaching only, since the guide does not require sine testing of a containerised CubeSat `[EXTENSION E-04]` [SPX-RPUG, Table 6-2]. A unit whose first mode is 300 Hz sees, at the top of that band ($r$ = 1/3), an amplification of 1.125: the imager would respond to the 1.5 g lateral sine with 1.69 g. Sine loads matter for an item whose mode lies inside the sine band. Launch providers set minimum frequencies (Chapter 8) to keep spacecraft modes out of it, and a spacecraft whose first mode sits near 100 Hz, as EOSAT-1's goal allows, would need its sine response checked if a launcher required a sine test.

### 9.5.2 Sweep rate

A sine test does not dwell at each frequency; it sweeps, usually logarithmically, at a rate $R$ in octaves per minute. ECSS-E-ST-10-03 specifies protoflight sine at $K_Q$ times the limit level, 4 oct/min, over 5–100 Hz, and GEVS sweeps at the same rate [ECSS-E-ST-10-03, Table 6-6; GEVS §2.4.3]. A resonance needs some cycles to build up to its steady amplitude, of order $Q$ cycles. If the sweep passes the half-power band faster than that, the peak response is lower than the steady-state value and appears at a slightly higher frequency than $f_n$ on an upward sweep.

The time spent inside the half-power band of a logarithmic sweep is

$$t_{hp} = \frac{60}{R}\log_2\!\left(\frac{f_n + f_n/(2Q)}{f_n - f_n/(2Q)}\right)\ \mathrm{s}$$

and a convenient measure of the sweep's speed is the dimensionless rate $\eta = Q^2 \dot f / f_n^2$, with $\dot f = f_n R \ln 2/60$ at the resonance. For $\eta$ well below 1 the response reaches steady state; as $\eta$ approaches 1 the peak falls and shifts. Table 9.4 applies these measures to four EOSAT-1 cases.

**Table 9.4** — Sweep-rate effects on four EOSAT-1 cases (exact time-domain response to a logarithmic chirp).

| Case | $f_n$ (Hz), Q | Input, rate | Cycles in half-power band | $\eta$ | Peak / steady |
|---|---|---|---|---|---|
| Imager in the signature survey | 300, 10 | 0.25 g, 2 oct/min | 1 300 | 0.0077 | 1.0002 |
| Spacecraft mode at the 100 Hz goal | 100, 10 | 1.75 g, 4 oct/min | 217 | 0.046 | 0.9997 |
| Same, higher damping assumption | 100, 25 | 1.75 g, 4 oct/min | 87 | 0.289 | 0.987 |
| Lightly damped item at 80 Hz | 80, 25 | 1 g, 4 oct/min | 69 | 0.361 | 0.982 |

*[Source: `analysis/ch09_sine.py`; NUMBERS_ch09 R9.37–R9.41.]*

**Sanity check.** The steady-state values are $Q$-amplified inputs: 0.25 × 10.05 = 2.51 g for the survey and 1.75 × 10.05 = 17.59 g for the 100 Hz mode, and the computed peaks match them to 0.03 %. The 1.75 g level is $K_Q$ × 1.4 g, the protoflight factor of 1.25 on the axial sine MPE.

**Interpretation.** At EOSAT-1's rates and frequencies the sweep is slow enough that every mode reaches steady state within 2 %. The survey's peaks are therefore the structure's transmissibility, which is what the post-test comparison of Chapter 13 needs. The effect grows as $Q^2/f_n$: a lightly damped mode at low frequency (a deployed appendage, a large antenna) is where a fast sweep under-tests, and a sine test specification for such an item states the sweep rate as well as the level. The 100 Hz row also shows why a spacecraft whose first mode lies at the top of the sine band can be driven hard by a sine test: 17.6 g at the mode's centre of gravity from a 1.75 g input. Notching, which limits the input near a resonance so that the interface force does not exceed the design load, is the remedy; Chapter 13 applies it.

---

## 9.6 Shock response spectra

### 9.6.1 Definition

A shock is a short transient: the firing of a separation system, the release of a clamp band, a pyrotechnic bolt cutter on a neighbouring payload. Its time history is too short and too irregular to describe by a PSD, and its effect on a structure depends on the structure's natural frequencies. The **shock response spectrum** (SRS) describes it by its effect: for each natural frequency $f_n$, the maximum absolute acceleration of a base-excited single oscillator with that frequency and a fixed Q, usually 10 [NASA-STD-7003; ECSS-E-HB-32-25]. Chapter 2 used the RPUG interface SRS as EOSAT-1's specification: 30 g at 100 Hz rising to 1000 g at 1000 Hz and flat to 10 000 Hz `[EXTENSION E-05]`.

Computing an SRS is the oscillator of Section 9.2 run in the time domain for each frequency of a list. The response is obtained exactly for a sampled input by discretising the oscillator's transfer function with a zero-order hold, which `scipy.signal.lsim` does, and the record is extended by a few periods of free decay so that the residual response after the shock is captured (`analysis/ch09_srs.py`). The **maximax** SRS takes the largest absolute value over the whole record.

### 9.6.2 Two limits and a closed form

The limiting cases explain the shape of every SRS. An oscillator much stiffer than the shock is fast enough to follow its base, and its SRS tends to the peak acceleration of the input. An oscillator much softer than the shock sees an impulse: the base changes velocity by $\Delta v$ before the oscillator can respond, and the oscillator then vibrates with velocity amplitude $\Delta v$ and acceleration amplitude $\omega_n \Delta v$. The low-frequency part of an SRS therefore rises at 6 dB per octave with a level set by the velocity change, and its pseudo-velocity $PV = SRS/(2\pi f_n)$ is a measure of the shock's severity for the structure. For the RPUG specification the pseudo-velocity is 0.47 m/s at 100 Hz and 1.56 m/s at 1000 Hz.

For a half-sine pulse of amplitude $A$ and duration $T$, the residual (after-pulse) response of an undamped oscillator has the closed form

$$A_{res} = \omega_n A \frac{\pi}{T}\,\frac{2\left|\cos(\omega_n T/2)\right|}{\left|(\pi/T)^2 - \omega_n^2\right|}$$

whose low-frequency limit is $4ATf_n$, the velocity-change asymptote with $\Delta v = 2AT/\pi$. For a 100 g, 1 ms half-sine the SRS routine gives 19.953 g at 50 Hz with negligible damping, against 19.953 g from the closed form and 20.0 g from the asymptote; at 1000 Hz, where the oscillator responds during the pulse, the undamped SRS is 173.2 g, 1.73 times the input peak. With Q = 10 the 50 Hz value is 18.58 g. These values validate the routine before it is applied.

### 9.6.3 Worked example 9.4: a synthetic separation shock

**Inputs.** The interface SRS of E-05 (Q = 10) [SPX-RPUG, Table 4-5].

**Method.** Build a time history from 25 wavelets $A_k \sin(2\pi f_k t/N_k)\sin(2\pi f_k t)$ at frequencies spaced logarithmically from 100 Hz to 10 kHz, each lasting $N_k$ half-cycles ($N_k$ = 5, 11 or 21, odd, so that each wavelet has zero net velocity and displacement), with random start times within 3 ms. Adjust the amplitudes iteratively until the SRS of the sum matches the specification at the 25 frequencies, then check it at 41 frequencies (`analysis/ch09_srs.py`).

**Results.** Figure 9.5 shows the record and its SRS. After 20 iterations the SRS lies within −2.4 dB and +3.4 dB of the specification at all 41 check frequencies. The record's peak acceleration is 517 g, its peak velocity 0.76 m/s and its residual velocity at the end 6 × 10⁻⁷ m/s.

![Figure 9.5](figures/out/fig_s1_09_5_srs.png)

**Figure 9.5** — WE 9.4: a synthetic separation-type shock built from wavelets (left) and its maximax SRS at Q = 10 against the interface specification used for EOSAT-1 (right), with a ±3 dB band for reference.

**Sanity check.** The wavelets' zero net velocity shows in the residual velocity, which is zero to numerical precision; a record built from plain decaying sinusoids, tried first, left 1.2 m/s of residual velocity and overshot the low-frequency end of the specification by more than 7 dB, because a net velocity change raises the SRS at low frequency by the asymptote of Section 9.6.2. The SRS exceeds the record's peak acceleration at high frequency (1000 g against 517 g), as it should for Q = 10 oscillators driven near resonance by several cycles of a wavelet.

**Interpretation.** A synthetic record of this kind is how a shock specification becomes a test input on a shaker, and how an analyst runs a shock through a finite element model when only an SRS is given. Such a record has to be used with care. Many different time histories have the same SRS, and they do not all load a structure the same way; an SRS says nothing about the number of cycles or the phase between frequencies. And the low-frequency end of a pyroshock SRS is where the velocity, and therefore the damage potential for lightly damped structure, lives. For EOSAT-1, Chapter 2 recorded finding S1-DR-02: applied without attenuation to the imager's 300 Hz mode, the interface SRS gives a load far above the random 3σ load, so the claim that shock does not size EOSAT-1's units rests on the dispenser's attenuation, which the open documents do not quantify. The analysis here does not close that finding; it gives the tool that closes it once the dispenser's measured transfer data are available (option (a) of S1-DR-02), and it supports the verification argument of Problem 9.7.

*[Source: ECSS-E-HB-32-25 for shock environments, SRS and attenuation with distance and joints; NASA-STD-7003A for Q = 10 and the margin of 3 dB over the maximum expected flight environment for protoflight.]*

---

## 9.7 EOSAT-1 unit loads

The results of this chapter, with the quasi-static loads of Chapter 2, make the dynamic part of EOSAT-1's loads specification. Table 9.5 collects them. Each row is a limit load; the factors of Chapter 4 are applied in the stress analyses that use them.

**Table 9.5** — Dynamic limit loads for EOSAT-1 items from this chapter (protoflight envelope, Q = 10 unless stated).

| Item | Basis | Limit load | Used in |
|---|---|---|---|
| Imager on bracket, 300 Hz | WE 9.1, Miles and exact | 41.2 g at 3σ; 444 N at the interface | Chapters 6, 7, 13 |
| Same, bracket at its 384.7 Hz allocation | WE 9.1 | 46.6 g; 503 N | Chapter 13 test prediction |
| Same, Q = 25 | WE 9.1 | 65.1 g; 703 N | Sensitivity, Chapter 13 |
| Stowed wing panel, most loaded hold-down point | WE 9.2 | 28.9 N at 3σ (45.7 N at Q = 25) | Chapter 11 tie-line preload |
| Stowed wing panel, total base reaction | WE 9.2 | 119 N at 3σ per panel | Chapter 11, ±X wall lands |
| Wing hinge-bracket bolts | WE 9.3 | 0.232 MPa rms in the bolt; fatigue factor 410 | Chapter 7 |
| Sine, unit at 300 Hz under 1.5 g lateral | §9.5.1 | 1.69 g | Not sizing |
| Shock at the interface | E-05, WE 9.4 | SRS 30–1000 g, Q = 10 | S1-DR-02 open |

*[Source: `analysis/ch09_random_response.py`, `ch09_fatigue.py`, `ch09_sine.py`, `ch09_srs.py`; NUMBERS_ch09.]*

The loads of electronic units without their own computed mode, such as the battery, the OBC stack, the TT&C and the AOCS units, are bounded by the same method once their bracket frequencies are known. For a unit whose mode lies on the 80–500 Hz plateau, Miles' equation at 0.04 g²/Hz and Q = 10 gives

$$\sigma_x = \sqrt{\frac{\pi}{2}\times 0.04 \times 10 \times f_n} = 0.793\sqrt{f_n}\ \mathrm{g\ rms}$$

which is 7.9 g rms at 100 Hz, 11.2 g rms at 200 Hz and 15.9 g rms at 400 Hz; three times these values is a first design load for a bracket of that frequency. Chapter 10 replaces the assumed frequencies by the modes of the finite element model and computes the response of the imager in the assembled spacecraft, and Chapter 13 measures the transmissibility in the test.

**Verification.** The methods of this chapter are verified by analysis with independent routes recorded in NUMBERS_ch09: Miles' equation against exact integration (WE 9.1), modal superposition against a direct solution and a second implementation (WE 9.2), two fatigue methods (WE 9.3), the sweep response against its steady-state limit (Table 9.4), and the SRS routine against the half-sine closed form (§9.6.2). The loads themselves are verified by test: the low-level random runs of the protoflight test (Chapter 13) measure the transmissibility and damping at the imager and at a wing panel, and the predicted loads are rescaled to the measured Q before the full-level run. The released series tool `testlevels` (T5, `tools/testlevels/`) already carries Miles' equation, the exact SDOF integral and the SRS routine with their benchmarks; the modal-superposition and fatigue methods belong to the planned tool `struct` (T3), and until it is released the scripts in `analysis/` stand in for it.

---

## Summary

Table 9.6 summarises the chapter's methods and EOSAT-1 results.

**Table 9.6** — Summary of Chapter 9.

| Topic | Key results |
|---|---|
| Random processes | Stationary, Gaussian, ergodic; PSD integrates to σ²; Rice's $\nu_0^+ = \sqrt{m_2/m_0}$; Rayleigh peaks: 1.11 % above 3σ; largest peak in 60 s at 300 Hz about 4.56σ |
| SDOF response | Exact: $\int \lvert H\rvert^2 P\,df$; Miles: $\sqrt{(\pi/2) f_n Q P_n}$; error on the EOSAT-1 spectra below 9 % except at the band edges and the MPE's step |
| WE 9.1 imager | 13.73 g rms (exact 13.74), 41.2 g at 3σ, 444 N; 503 N at the 384.7 Hz bracket allocation; 703 N at Q = 25; 509 N with the datasheet mass |
| MDOF response | Modal superposition with complex addition before squaring; check effective mass, convergence and a direct solution |
| WE 9.2 wing panel | 127.96 Hz on twelve points; mass-dominant mode 189.5 Hz with 68 % of the mass; most loaded point 28.9 N at 3σ; base reaction 39.7 N rms |
| Design loads | 3σ equivalent static load with the Chapter 4 factors; fatigue by Miner's rule, Rayleigh closed form or three bands |
| WE 9.3 bolt fatigue | Damage 2.2 × 10⁻¹⁴ for test plus flight; allowable rms stress 410 times the actual; fatigue does not size preloaded fasteners |
| Sine | Steady state at Q times input; sweep effect governed by $Q^2\dot f/f_n^2$; EOSAT-1's rates reach steady state within 2 % |
| Shock | SRS validated on a half-sine; synthetic record within −2.4/+3.4 dB of the E-05 specification; S1-DR-02 remains open pending dispenser data |

---

## Problems

1. **Miles from the exact integral.** Starting from $|H|^2$ for a base-excited SDOF, show that a flat input $P_n$ from zero to infinity gives $\sigma^2 = (\pi/2) f_n Q P_n (1 + 4\zeta^2)$. Evaluate Miles' equation, the infinite-band result and the exact integral over 20–2000 Hz for $f_n$ = 300 Hz, Q = 10 and $P_n$ = 0.04 g²/Hz, and explain the order of the three numbers.
   *Answer:* 13.73, 13.80 and 13.77 g rms. Miles omits the $4\zeta^2$ term (0.5 % in σ); the band-limited integral loses part of the high-frequency tail, which moves it back towards Miles.

2. **Where Miles fails.** For Q = 10 on the SpaceX MPE, find the natural frequencies at which Miles' equation is more than 10 % from the exact integral, and the largest errors between 100 and 1500 Hz.
   *Answer:* only below 21.9 Hz and at the 2000 Hz band edge; between 100 and 1500 Hz the error runs from −7.3 % at 700 Hz to +8.9 % at 804 Hz, either side of the step at 700–800 Hz.

3. **A small unit.** A 0.3 kg unit has its first mode at 500 Hz with Q = 15. Compute its rms and 3σ response to the EOSAT-1 protoflight envelope and its 3σ equivalent static interface force.
   *Answer:* $P$ = 0.0400 g²/Hz; 21.71 g rms; 65.1 g; 191.6 N.

4. **Fatigue damage.** A bracket's stress response is narrow-band with 40 MPa rms and $\nu_0^+$ = 250 Hz. With the S–N curve $N = 10^6(100\ \mathrm{MPa}/S)^5$, compute the damage in a 60 s test by the Rayleigh closed form and by the three-band method, and the time to predicted failure.
   *Answer:* $D$ = 2.89 × 10⁻³ (Rayleigh) and 3.05 × 10⁻³ (three-band); about 20 800 s, so even with a life factor of 4 a one-minute test uses 1.2 % of the life.

5. **Sweep rate.** A sweep at 4 oct/min passes a Q = 25 mode at 80 Hz. Compute the time and the number of cycles spent in the half-power band and the dimensionless rate $\eta$, and state whether the response reaches steady state.
   *Answer:* 0.87 s, 69 cycles, $\eta$ = 0.361; the peak is 98.2 % of the steady-state value (time-domain solution), close enough for a test but a sign that faster sweeps or higher Q would under-test.

6. **Half-sine SRS.** Compute the SRS of a 100 g, 1 ms half-sine at 50 Hz for an undamped oscillator and for Q = 10, and compare with the closed-form residual spectrum and the low-frequency asymptote.
   *Answer:* 19.95 g undamped, equal to the closed form; asymptote $4ATf_n$ = 20.0 g; 18.58 g at Q = 10.

7. **No shock test.** Write the argument for not shock-testing EOSAT-1 at system level, using E-05, ECSS-E-ST-10-03 Table 6-6, NASA-STD-7003A and the CDS. State what evidence finding S1-DR-02 still requires, and compute the pseudo-velocity of the interface SRS at 1000 Hz as a measure of its severity.
   *Answer guide:* no shock-producing device of its own (burn-wire releases); ECSS protoflight shock is actuation of the spacecraft's own devices; CDS 3.3.1.1 notes shock testing is typically not required; the dispenser's attenuation must be shown with supplier transfer data or the ECSS-E-HB-32-25 method, and shock-sensitive units must carry their own qualification. The launcher's guide lists the test as advised and does not accept analysis alone or similarity as qualification, so the argument is recorded as a decision not to run an advised test, with its evidence (§13.7). Pseudo-velocity 1.56 m/s.

8. **Two-mass chain.** A base drives a chain base–$k_1$–$m_1$–$k_2$–$m_2$ with $m_1$ = 1.0 kg, $m_2$ = 0.5 kg, $k_1$ = 4 × 10⁶ N/m and $k_2$ = 1 × 10⁶ N/m, modal damping ζ = 0.05 and a flat input of 0.04 g²/Hz from 20 to 2000 Hz. Compute the natural frequencies and effective masses, check their sum, and compute the rms acceleration of $m_2$ by modal superposition and by direct frequency response with the modal damping matrix $\mathbf{C} = \mathbf{M}\boldsymbol\Phi\,\mathrm{diag}(2\zeta\omega_i)\,\boldsymbol\Phi^T\mathbf{M}$.
   *Answer:* 190.9 Hz and 375.3 Hz; 1.053 kg and 0.447 kg, summing to 1.500 kg; 15.62 g rms by both routes.

---

## References

1. NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000B, 28 April 2021, Tables 2.2-2, 2.2-3 and 2.4-4, §2.4.3. [GEVS]
2. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026, §4.1.1, Tables 4-2, 4-5, 4-6 and 6-2. [SPX-RPUG]
3. NASA, *Dynamic Environmental Criteria*, NASA-HDBK-7005, 13 March 2001. [NASA-HDBK-7005]
4. ECSS, *Space engineering — Spacecraft mechanical loads analysis handbook*, ECSS-E-HB-32-26A, 19 February 2013. [ECSS-E-HB-32-26]
5. ECSS, *Space engineering — Mechanical shock design and verification handbook*, ECSS-E-HB-32-25A, 14 July 2015. [ECSS-E-HB-32-25]
6. NASA, *Pyroshock Test Criteria*, NASA-STD-7003A, 20 December 2011, Table 1. [NASA-STD-7003]
7. ECSS, *Space engineering — Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 1 August 2019. [ECSS-E-ST-32-10]
8. ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022, Table 6-6. [ECSS-E-ST-10-03]
9. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 9 February 2022, §3.3.1.1. [CDS-14.1]
