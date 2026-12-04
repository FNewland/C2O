# Chapter 7 — Single-Event Effects and Rate Estimation

> **Recommended background.** ECSS-E-ST-10-12C clauses 5.1.3 and 5.5.3 (margins for single events) and 9 (single-event effects, including the rate methods of 9.5.2 and 9.5.3); ECSS-E-HB-10-12A section 8; ECSS-Q-HB-60-02A for mitigation in ASICs and FPGAs. This chapter uses the LET and charge conversions of Chapter 5, the shield distribution of Chapter 6 (§6.3), the trapped spectra of Chapter 3 and the solar-particle, cosmic-ray and cutoff material of Chapter 4. Its results feed S6, *Onboard Computers and FPGAs*, S7, *Flight Software*, and the anomaly trending of O1, *Spacecraft Mission Operations*, Chapters 11 and 17.

A single particle can change the state of a circuit. A heavy ion from a distant supernova, or the recoiling nucleus left by a proton collision in the South Atlantic Anomaly, deposits a dense column of charge in a few micrometres of silicon; if enough of that charge reaches a sensitive node, a memory cell flips, a logic gate emits a spurious pulse, a processor hangs, or a parasitic thyristor in the substrate turns on and draws current until the power is cycled or the part burns out. Unlike total ionising dose, single-event effects do not accumulate. They are random events with a rate, and a design deals with them by estimating that rate and making sure the system tolerates it: correcting the errors, resetting the lost state, limiting the current.

EOSAT-1's onboard computer carries 256 MB of EDAC-protected memory per side (`manual/04_obdh.md`), and its simulator counts single-event upsets at a constant 1.5 × 10⁻⁴ s⁻¹ (`obdh_basic.py`; NUMBERS.md H5). This chapter asks where such a number should come from. It describes how charge is collected, classifies the effects, fits cross-section curves to test data, derives the rate integrals of ECSS-E-ST-10-12 and computes the upset rate of a generic commercial SDRAM along EOSAT-1's orbit from trapped protons, galactic cosmic rays and a worst-case solar event. It then sizes the memory scrub and the latch-up protection. The device parameters are an explicit assumption, because the choice of a named memory part is an open question for the author (PLAN Q4); the method is general and the numbers move in proportion when real test data replace the assumption.

## Learning objectives

By the end of this chapter, you will be able to:

1. Classify SEU, MBU/MCU, SET, SEFI, SEL, SEB and SEGR, name the device technologies prone to each, and apply the ECSS immunity thresholds
2. Fit a Weibull cross-section curve to heavy-ion test data and describe the proton cross-section curve and its relation to heavy-ion data
3. Compute an on-orbit upset rate from an LET spectrum by the rectangular-parallelepiped method and from a proton spectrum by direct integration, and check the computation against closed-form limiting cases
4. Size EDAC and scrubbing from an upset rate and compute the residual rate of uncorrectable words
5. Specify single-event latch-up protection from a latch-up rate and state the probability of at least one event in a mission

---

## 7.1 Charge deposition, collection and critical charge

### 7.1.1 From track to node

A heavy ion crossing silicon leaves a column of electron–hole pairs whose line density is set by its LET: 0.01037 pC per micrometre for every MeV cm²/mg (Chapter 5 §5.4.3). The column is narrow, tens of nanometres to a micrometre across, and very dense. What happens next depends on where it lies relative to the reverse-biased junctions of the circuit.

Charge generated inside or near the depletion region of a reverse-biased junction is collected within picoseconds by drift in the junction's field. The dense track also distorts that field, extending the collecting region down along the track for a short time, an effect called funnelling, which can collect charge from well below the original depletion depth. Charge generated further away diffuses and is collected over nanoseconds, partly by the struck node and partly by its neighbours. The current pulse at the struck node therefore has a fast drift peak and a slower diffusion tail, and the total collected charge is some fraction of the charge deposited along the part of the track that lies within reach.

### 7.1.2 Critical charge and the sensitive volume

A memory cell or latch holds its state through a feedback loop. If the struck node collects more than a certain charge before the loop can restore it, the cell flips. That threshold is the **critical charge** $Q_c$. ECSS-E-HB-10-12 section 8.2.4 relates it to the critical energy $E_c$ deposited in the sensitive volume by $Q_c\,[\mathrm{pC}] = E_c\,[\mathrm{MeV}]/22.5$, which follows from the 3.6 eV per electron–hole pair of Chapter 5.

For rate calculations the complex collection process is replaced by a **sensitive volume (SV)**, usually a rectangular parallelepiped: charge deposited inside it is collected, charge outside is not. Its lateral dimensions follow from the measured saturation cross section, and its thickness is often taken as about 2 µm, a historical value that the handbook warns is not always valid for modern small-geometry devices and new mechanisms; angle-of-incidence tests can measure it better. For a thin SV of thickness $h$, an ion at angle $\theta$ to the normal crosses a path $h/\cos\theta$ and deposits $\mathrm{LET}\times\rho\,h/\cos\theta$, so it acts as if its LET were

$$\mathrm{LET}_{eff} = \frac{\mathrm{LET}}{\cos\theta}$$

(ECSS-E-HB-10-12 eq. 16). This **effective LET** is used both to analyse tilted-beam test data and to compute rates in space.

The critical charge links device physics to the threshold LET seen in a test. If a device's threshold LET is $L_0$ and its sensitive depth is $h$, then $Q_c = L_0 \times 0.01037\ \mathrm{pC/\mu m} \times h$. For the generic SDRAM assumed in Section 7.7, $L_0 = 0.5$ MeV cm²/mg and $h = 1$ µm give 5.2 fC: a few tens of thousands of electrons, typical of commercial dynamic memory and well within reach of a proton-induced nuclear recoil.

*[Source: ECSS-E-HB-10-12 section 8.2.4, eq. 15 and 16]*

## 7.2 The single-event family

ECSS-E-ST-10-12 clause 9.1 divides single-event effects into destructive and non-destructive groups. Table 7.1 gives the members a spacecraft engineer meets most often, with the technologies that suffer them (after ECSS-E-ST-10-12 Table 9-1) and the usual response.

**Table 7.1** — Single-event effects, susceptible technologies and the design response.

| Effect | What happens | Typical technologies | Design response |
|---|---|---|---|
| SEU, single-event upset | A stored bit changes state | SRAM, DRAM/SDRAM, registers, FPGA configuration and user memory | EDAC, scrubbing, TMR |
| MBU/MCU, multiple-bit or multiple-cell upset | One particle flips several bits; SMU if in the same word | Dense SRAM and SDRAM | Interleaving bits of a word across distant cells; symbol codes |
| SET, single-event transient | A spurious pulse in combinational logic or an analogue output | Logic, comparators, op-amps, ADCs, DACs | Filtering, temporal sampling, circuit analysis |
| SEFI, single-event functional interrupt | Device enters a test mode, hangs or loses configuration | Processors, FPGAs, flash, SDRAM control logic | Watchdog, reset, power cycle, reload |
| SEL, single-event latch-up | Parasitic thyristor in bulk CMOS turns on; high current until power removed | Bulk CMOS (not SOI), mixed-signal | Latch-up–immune parts; current detection and power cycling |
| SEB, single-event burnout | Destructive current in a power transistor | Power MOSFETs, bipolar power devices | Voltage derating, part selection |
| SEGR, single-event gate rupture | Gate oxide breakdown | Power MOSFETs | Voltage derating, part selection |
| SEHE, single-event hard error | A cell permanently stuck | SRAM, SDRAM | Spare rows, error logging |

*[Source: ECSS-E-ST-10-12 cl. 9.1 and Table 9-1; ECSS-E-HB-10-12 section 8]*

ECSS-E-ST-10-12 gives thresholds above which an effect may be treated as negligible. For heavy-ion SEL and single-event snapback, a normal-incidence LET threshold of at least 60 MeV cm²/mg (clause 9.4.1.4b); for SEGR, SEDR and SEB, the same 60 MeV cm²/mg for ions (9.4.1.6b). For protons and neutrons, a device whose heavy-ion threshold is at least 15 MeV cm²/mg, or whose proton or neutron threshold is at least 150 MeV, may be assumed free of SEL and snapback (9.4.1.5b); for upsets, functional interrupts and multiple-cell upsets, a heavy-ion threshold above 15 MeV cm²/mg allows the customer to agree proton immunity (9.4.1.3a). The standard notes that these are approximations that weaken as high-Z materials (tungsten plugs, for instance) enter device stacks and raise the energy of nuclear recoils.

Test data must cover the right range to be usable (clause 9.4.2): below the threshold at the low end; up to the device saturation cross section, the maximum LET of the environment or 60 MeV cm²/mg for ions; up to saturation, the environment maximum or 150 MeV for protons; with particles whose range penetrates the whole sensitive volume. Memory tests must be run at the voltage, clock and refresh conditions of the application; latch-up tests at maximum power and temperature; burnout tests at minimum temperature.

## 7.3 Cross-section curves

### 7.3.1 The Weibull curve

The result of a heavy-ion test is a set of points: for each beam of known LET (and tilt angle), the number of events divided by the fluence, the **cross section** $\sigma$ in cm² per device or per bit. Plotted against effective LET, the points rise from a threshold and level off at a saturation value (Figure 7.1). The rise is gradual because the sensitive nodes of a real device do not share one critical charge; ECSS-E-HB-10-12 section 8.5.2 explains that Petersen's observation of this spread led to fitting the curve with a Weibull function and to the integrated RPP method of Section 7.4.

The four-parameter Weibull form is

$$\sigma(L) = \sigma_{sat}\left\{1 - \exp\!\left[-\left(\frac{L - L_0}{W}\right)^{s}\right]\right\}, \qquad L > L_0$$

and zero below $L_0$, with $\sigma_{sat}$ the saturation cross section, $L_0$ the threshold, $W$ a width and $s$ a shape parameter. As $s \to \infty$ it becomes a step from 0 to $\sigma_{sat}$ at $L_0 + W$, the single-threshold model of the early RPP methods.

Fitting is a least-squares problem, best done on the logarithm of $\sigma$ because the points span several decades. Figure 7.1 shows a fit to ten **synthetic** points generated for teaching from a known curve ($\sigma_{sat} = 2.0\times10^{-9}$ cm², $L_0 = 1.2$, $W = 18$, $s = 1.6$) with 15 per cent random scatter; they are not test data from any real part. The fit (`analysis/ch07_see_rate.py`) returns $\sigma_{sat} = 1.99\times10^{-9}$ cm², $L_0 = 1.04$, $W = 16.1$ and $s = 1.77$: the saturation value is recovered to half a per cent, while the threshold, width and shape trade off against one another within the scatter. That trade-off is typical of real data, so a rate calculation should be repeated across the plausible range of fitted parameters.

![Figure 7.1](figures/out/fig_d3_07_1_weibull.png)

**Figure 7.1** — Least-squares Weibull fit to ten synthetic heavy-ion test points generated for teaching from a known curve (dotted) with 15 per cent scatter. Effective LET on the horizontal axis.

*[Source: `analysis/ch07_see_rate.py`; `figures/scripts/fig_d3_07_1_weibull.py`]*

### 7.3.2 Protons: direct and indirect ionisation

A proton's own LET in silicon is at most 0.549 MeV cm²/mg, and at the tens of MeV of trapped protons behind a spacecraft wall it is about 0.01 MeV cm²/mg (Chapter 5). For most devices that is far below threshold. Protons cause upsets mainly by indirect ionisation: a nuclear reaction in or near the sensitive volume produces a recoiling nucleus or light fragments with LETs of several MeV cm²/mg over a few micrometres. The proton cross section is therefore a property of nuclear reaction probabilities as well as of the circuit, and it is measured directly against proton energy. It rises from a threshold of a few to tens of MeV and saturates at a value typically four to five orders of magnitude below the heavy-ion saturation cross section per bit, because only a small fraction of protons react close enough to the node. ECSS-E-ST-10-12 clause 9.5.3a requires the saturation value and at least two further points between 10 and 200 MeV; a Weibull in energy is a common fit.

Devices with very low critical charge, such as the most advanced SRAMs, can also be upset by direct ionisation from low-energy protons near the end of their range, which shows up as a rise in cross section below a few MeV. Behind EOSAT-1's walls the trapped-proton spectrum still contains such protons (Chapter 6 transports protons down to the range-table floor), so a real part with that sensitivity would need low-energy proton test data as well. When only heavy-ion data exist, clause 9.5.3b allows the proton cross section to be estimated by simulation of energy deposition from nuclear reactions, correlated with the ion data, and ECSS-E-HB-10-12 section 8.5.5 warns that this route carries errors of a factor of three to ten.

## 7.4 Rate prediction

### 7.4.1 Heavy ions: the RPP and integral-chord methods

In space the ions arrive from all directions with a spectrum of LETs, and the question is how many of them deposit more than the critical energy in the sensitive volume. For an isotropic omnidirectional flux $\Phi$, the number of particles hitting a convex body of surface area $A$ per unit time is $\Phi A/4$. A hit causes an upset if the chord length $s$ through the volume satisfies $\mathrm{LET}\times\rho\times s \ge E_c$, that is, if $s > D(\mathrm{LET}) = E_c/(\rho\,\mathrm{LET})$. The upset rate is therefore

$$N = \frac{A}{4}\int_{L_{min}}^{L_{max}}\frac{d\Phi}{dL}(L)\, P_{CL}\big(>D(L)\big)\, dL$$

where $d\Phi/dL$ is the differential LET spectrum (omnidirectional) and $P_{CL}(>s)$ the **integral chord-length distribution**: the probability that a random isotropic track through the parallelepiped has a chord longer than $s$. This is the Bradford form of the rectangular parallelepiped (RPP) method in ECSS-E-ST-10-12 clause 9.5.2a.2, with $A = 2(lw + lh + hw)$. The Pickel form integrates the integral LET spectrum against the differential chord distribution instead; the two are equivalent by integration by parts. The chord distribution of a parallelepiped is known analytically or by Monte Carlo (ECSS-E-HB-10-12 section 8.5.7).

Because the sensitive nodes of a real device do not share a single threshold, clause 9.5.2a.3 gives the **integrated RPP (IRPP)** method, which applies the formula above to each slice of the measured cross-section curve, treating the differential cross section $d\sigma/dL_i$ at each threshold $L_i$ as a population of volumes with that threshold and summing. When the cross-section curve is known, clause 9.4.1.2 asks for IRPP.

For a memory cell whose sensitive volume is much thinner than it is wide, the IRPP reduces to a compact form. A track at polar angle $\theta$ through a thin plate of area $S$ and thickness $h$ has chord $h/\cos\theta$, so the critical condition becomes $\mathrm{LET}/\cos\theta \ge L_i$, the effective-LET condition of §7.1.2, and the projected area seen by the track is $S\cos\theta$. The flux per unit solid angle is $\Phi/4\pi$; integrating over both faces with $\mu = \cos\theta$,

$$N = \int \frac{d\Phi}{dL}(L)\left[\int_0^1 \sigma\!\left(\frac{L}{\mu}\right)\mu\, d\mu\right] dL$$

where $\sigma(L)$ is the measured Weibull curve per bit. The bracket is an angle-averaged effective cross section. Limiting cases confirm the formula. For a constant cross section $\sigma_0$ the bracket is $\sigma_0/2$, which equals $A/4$ for a flat plate with $A = 2S$ as the general RPP expression requires. For a step at $L_0$ and a single LET $L < L_0$, only tracks with $\mu < L/L_0$ count, and the bracket becomes $\tfrac{1}{2}\sigma_0 (L/L_0)^2$ in closed form. The rate code reproduces that closed form exactly at $L/L_0$ = 0.2, 0.5 and 2 (0.0200, 0.125, 0.500 per unit flux), and a Monte Carlo of 400 000 isotropic tracks through a plate of aspect ratio 100 gives 0.1251 against the closed-form 0.125 (NUMBERS_ch07 7-16, 7-17). This thin-RPP form is what `analysis/ch07_see_rate.py` uses; it is the RPP method in the limit $h \ll l, w$, and it grows optimistic at grazing angles where real cells are not thin plates, which is one reason test data at large tilts are treated with caution (clause 9.4.2d).

*[Source: ECSS-E-ST-10-12 cl. 9.4.1.2, 9.5.2; ECSS-E-HB-10-12 eq. 16 and sections 8.5.2–8.5.4, 8.5.7]*

### 7.4.2 Protons: direct integration

For protons the angular dependence is weaker and the chord-length argument less meaningful, because the charge comes from nuclear reaction products. ECSS-E-ST-10-12 clause 9.5.3a.2 gives the rate as

$$N = \int_{E_{min}}^{E_{max}}\frac{d\Phi}{dE}(E)\,\sigma_p(E)\,dE$$

with the differential omnidirectional proton spectrum at the device and the measured proton cross section, optionally with an angular term or with the maximum cross section over angles applied to the angle-averaged flux. The spectrum at the device is the external spectrum transported through the shielding, which for EOSAT-1 means the Chapter 6 sector distribution: for each ray, the proton energies are reduced by the range–energy method, and the cross section is evaluated at the residual energy and averaged over rays.

### 7.4.3 Figure-of-merit estimates

Before test data or detailed environments are available, engineers sometimes use a figure of merit that combines a device's saturation cross section and threshold LET into a single number and multiplies it by an orbit-dependent constant. Such estimates, developed by Petersen and described in the IEEE short course cited by ECSS-E-ST-10-12 [6], are useful for comparing parts at Phase 0/A. This book does not reproduce the orbit constants, which come from closed sources; the full rate calculation below is open and repeatable, and ECSS-E-ST-10-12 asks for it once the cross-section curve is known.

## 7.5 The environment for single-event effects

ECSS-E-ST-10-12 clause 9.2a lists three environments for SEE analysis: trapped protons, solar protons and heavier ions, and galactic cosmic-ray protons and heavier ions. Each must be brought to the device as an LET spectrum (ions) or energy spectrum (protons), through the geomagnetic field and the spacecraft shielding.

### 7.5.1 Galactic cosmic rays

ECSS-E-ST-10-04 clause 9.2.3 specifies the ISO 15390 model for galactic cosmic-ray fluxes, a closed standard, and Chapter 4 discusses the open alternatives. For this chapter the cosmic-ray spectra of all elements from hydrogen to nickel are taken from the local interstellar spectra (LIS) of the Badhwar–O'Neill 2020 model [BON2020], whose three parameters per element are published in its Table B1:

$$f_{LIS}(T) = j_0\,\beta^{\delta}\,(T + m)^{-\gamma}$$

with $T$ the kinetic energy per nucleon, $m$ the proton rest mass and $\beta$ the ion speed over $c$. Read literally with $T$ and $m$ in MeV, the tabulated $j_0$ give fluxes many orders of magnitude below the paper's own plotted LIS. With $T + m$ in GeV and the flux read per cm², the spectral shapes and the hydrogen-to-helium ratio match the paper's Figure 15, and a single factor of 2.24 brings the proton curve onto it: the code reproduces $E^{2.7}$ times the flux at the peak, $1.69\times10^9$ against $1.75\times10^9$ read from the figure, at 1 GeV $3.11\times10^8$ against $3.1\times10^8$, and the helium peak $1.05\times10^8$ against $0.99\times10^8$ (NUMBERS_ch07 7-3). This normalisation was fixed by reading a published figure. An independent route confirms it: the proton LIS of Corti and co-workers that Chapter 4 uses agrees with the normalised BON proton LIS to within 8 per cent between 1 and 30 GeV (ratios 0.92 to 1.03), although the two differ below 1 GeV, where the BON LIS is lower (0.42 of Corti's at 0.3 GeV) and where the geomagnetic field removes most protons at EOSAT-1's latitudes anyway (NUMBERS_ch07 7-3a). The unit discrepancy in the published parameters has been reported for the editor.

The LIS is the spectrum outside the heliosphere. Inside it, the solar wind decelerates and excludes cosmic rays, most strongly at low energy and near solar maximum. Using the LIS without modulation therefore gives, within the BON model, an **upper bound** on the cosmic-ray flux at Earth at any time. A simple representation of modulation is the force-field approximation, in which the flux at Earth equals the LIS evaluated at an energy higher by $\Phi = (Z/A)\phi$ per nucleon, times the ratio of momenta squared:

$$J(T) = J_{LIS}(T + \Phi)\,\frac{T(T + 2m)}{(T + \Phi)(T + \Phi + 2m)}$$

where $\phi$ is the modulation potential in MV. As an illustration of a quiet-Sun period this chapter uses $\phi = 400$ MV, an assumed value; it is not taken from the BON model, which uses its own diffusion formalism and potential. EOSAT-1 flies on the declining side of Cycle 25 towards the minimum expected around 2030, so its cosmic-ray flux will rise through the mission and lie between the two cases.

### 7.5.2 Solar energetic particles

For solar-event peak fluxes, ECSS-E-ST-10-04 clause 9.2.2.3a specifies CREME96 or its Tables B-10 to B-12, which give the worst five-minute, worst-day and worst-week fluxes of hydrogen, helium, carbon, nitrogen, oxygen and iron in interplanetary space, all ions to be treated as fully ionised for geomagnetic shielding (9.2.2.3b). The worst-week table (B-12) is used here as the solar-event design case.

### 7.5.3 Geomagnetic shielding, shielding and LET

Each ion's transmission through the geomagnetic field depends on its rigidity, momentum per unit charge. For a fully stripped ion of mass number $A$, charge $Z$ and kinetic energy $T$ per nucleon,

$$R = \frac{A}{Z}\,\frac{\sqrt{T(T + 2m_u c^2)}}{1000}\ \mathrm{GV}$$

with $T$ in MeV. A heavy ion has $A/Z \approx 2$, so at the same energy per nucleon its rigidity is twice a proton's and it penetrates further into the field. The orbit-averaged transmission at each energy is the fraction of time the local cutoff $16/L^2$ GV lies below $R$, as in Chapter 6.

Behind the spacecraft wall, ions are slowed by the range–energy method using proton tables scaled to the ion. At the same energy per nucleon, an ion's stopping power is $Z^2$ times a proton's and its range is $(A/Z^2)$ times a proton's (the Bethe scaling of Chapter 5 §5.1.2); its LET in silicon is $Z^2$ times the proton LET at the same energy per nucleon. This ignores the reduced effective charge of an ion at low speed, when it picks up electrons, so the LET is slightly overstated at the end of the range: a conservative error for rate.

Figure 7.2 shows how the resulting rate, together with the trapped-proton rate, varies along one day of EOSAT-1's orbit.

## 7.6 Mitigation

### 7.6.1 EDAC, interleaving and scrubbing

The standard defence against upsets in memory is an error detection and correction (EDAC) code: extra check bits stored with each word allow the controller to correct a limited number of erroneous bits on every read. A single-error-correcting, double-error-detecting (SEC-DED) Hamming code with 7 check bits per 32 data bits corrects any single-bit error and flags double errors. A Reed-Solomon code works on multi-bit symbols and corrects a whole symbol in error, whatever the number of wrong bits inside it, which makes it effective against multiple-bit upsets in adjacent cells. The GR712RC proposed for EOSAT-1 protects its SDRAM with a Reed-Solomon EDAC and its SRAM and PROM with a BCH code [GR712RC] `[EXTENSION X-2]`; EOSAT1_EXTENSIONS X-3 takes the SDRAM word as 32 data bits with 16 check bits.

EDAC corrects errors only when a word is read. A word that is not read accumulates upsets, and once it holds more errors than the code can correct, the data are lost. **Scrubbing**, reading and rewriting every word periodically, removes single errors before a second can arrive. The required scrub period follows from Poisson statistics. Let the whole memory of $W$ codewords suffer upsets at total rate $\lambda$, spread uniformly, and let the scrub period be $T$. In one period a given codeword receives on average $\lambda T/W$ upsets, and the probability that it receives two or more is $(\lambda T/W)^2/2$ when this is small. Over $W$ words and $Y/T$ periods per year, the expected number of uncorrectable codewords per year is

$$U = W\cdot\frac{1}{2}\left(\frac{\lambda T}{W}\right)^2\cdot\frac{Y}{T} = \frac{\lambda^2\,T\,Y}{2W}$$

with $Y$ the number of seconds in a year. The result is quadratic in the rate and linear in the scrub period, so halving the scrub period halves the uncorrectable rate, while an underestimated upset rate by a factor of three makes it nine times worse. Treating any two upsets in a codeword as uncorrectable is pessimistic for a symbol code, which corrects two upsets falling in the same symbol. **Interleaving**, placing the bits of one logical word in physically separated cells, ensures that a multiple-cell upset from one particle lands in different words, where each is correctable.

### 7.6.2 TMR, watchdogs and functional interrupts

Registers and state machines in logic cannot use a memory code. **Triple modular redundancy (TMR)** keeps three copies of each flip-flop and a majority voter, so a single upset in one copy is outvoted; ECSS-Q-HB-60-02 describes TMR, EDAC and scrubbing as the main mitigation techniques for ASICs and FPGAs.

Functional interrupts and processor hangs need a system response. EOSAT-1's onboard computer has a hardware watchdog with a 30 s timeout in `obdh.yaml` (the manual's 10 s is a documented mismatch, series baseline), which resets the processor when the software stops servicing it, and the onboard software and FDIR of S7 and O1 decide what state to restore. The single-event analysis contributes the expected rate of such events, which sets how often operations should expect an unplanned reset; a SEFI rate requires SEFI test data from the operating modes used in flight (ECSS-E-ST-10-12 clause 9.4.1.2b).

### 7.6.3 Latch-up detection and recovery

A latch-up turns on a parasitic p-n-p-n structure in bulk CMOS and connects the supply to ground through a low resistance. The current rises within microseconds and stays high until the supply is removed; if it persists, local heating can destroy metallisation or junctions. The preferred response is to choose parts with a latch-up threshold above 60 MeV cm²/mg, which ECSS-E-ST-10-12 allows to be treated as immune, or parts on silicon-on-insulator processes, which cannot latch. When a susceptible part must be used, a protection circuit monitors its supply current, trips when it exceeds a threshold above the highest normal operating current, removes power within a time short enough to prevent damage (typically well under a millisecond for small parts, as established by the part's latch-up test), and restores power after a delay, after which the software reinitialises the device. ECSS-E-ST-10-12 clause 5.5.3.2 asks that the probability of destructive failure be assessed over the whole mission, including periods outside the worst-case environment.

## 7.7 Worked example: EOSAT-1 memory upset rate and scrub period

**Problem.** Estimate the single-event upset rate of the 256 MB SDRAM of one EOSAT-1 onboard computer in quiet conditions and during a worst-case solar event, compare it with the simulator's constant rate, size the background scrub, and estimate the probability of a latch-up over the two-year active phase.

**Inputs.** Table 7.2 lists them.

**Table 7.2** — Inputs to the EOSAT-1 memory upset-rate worked example.

| Input | Value | Source |
|---|---|---|
| Memory | 256 MB = 2 147 483 648 bits per OBC; 2²⁶ codewords of 32 data + 16 check bits | `manual/04_obdh.md`; X-3 |
| Device | Generic commercial SDRAM, two 1 Gb devices | [ASSUMPTION, PLAN Q4] |
| Heavy-ion SEU cross section per bit | Weibull: σ_sat 1.0 × 10⁻¹⁰ cm², L₀ 0.5, W 15, s 1.5 | [ASSUMPTION] |
| Proton SEU cross section per bit | Weibull in energy: σ_sat 2.0 × 10⁻¹⁵ cm², E₀ 5 MeV, W 30 MeV, s 1.2 | [ASSUMPTION] |
| Heavy-ion SEL cross section per device | Weibull: σ_sat 1.0 × 10⁻⁵ cm², L₀ 8, W 30, s 2 | [ASSUMPTION] |
| Trapped protons | AP-8 MIN, orbit average and along track | Chapter 6 (Table 6.1) |
| Cosmic rays | BON2020 LIS, Z = 1–28 (upper bound); force field φ = 400 MV (illustrative) | BON2020; [ASSUMPTION φ] |
| Solar event | CREME96 worst week, H, He, C, N, O, Fe | ECSS-E-ST-10-04 Table B-12 |
| Geomagnetic shielding | $P_c = 16/L^2$ GV along the 7-day track | ECSS-E-ST-10-04 eq. B-14 |
| Shielding at the device | Chapter 6 sector distribution from the OBC (300 of the 10 000 rays) | `analysis/data/ch06_sector_sigma.npy` |
| Simulator rate | 1.5 × 10⁻⁴ s⁻¹ (12.96 per day) | `obdh_basic.py`; NUMBERS.md H5 |

The cross sections are representative of commercial SDRAM in order of magnitude but describe no specific part; they stand in until the author rules on PLAN Q4 and real test data are chosen.

**Method.** (1) Trapped protons: transport the orbit-averaged and along-track spectra through each sampled ray, evaluate the proton cross section at the residual energy, average over rays and integrate (§7.4.2). (2) Ions: for each element, multiply the omnidirectional spectrum by the orbit-averaged geomagnetic transmission at its rigidity, transport through each ray by range scaling, histogram the residual LET in silicon, and apply the thin-RPP integral (§7.4.1). (3) Sum quiet-time contributions; add the worst-week contributions for the solar case. (4) Apply the scrub formula of §7.6.1. (5) Compute the latch-up rate with the same ion spectra and the SEL cross section, and the Poisson probability of at least one event.

**Results: upset rates.** Table 7.3 gives the per-bit rates and the daily upsets for 256 MB.

**Table 7.3** — Predicted SDRAM upset rates for EOSAT-1 (generic device of Section 7.7, OBC shielding of Chapter 6).

| Contribution | Rate (bit⁻¹ day⁻¹) | Upsets per day, 256 MB |
|---|---|---|
| Trapped protons (AP-8 MIN), orbit average | 1.71 × 10⁻⁹ | 3.7 |
| Galactic cosmic rays, LIS upper bound | 3.25 × 10⁻⁹ | 7.0 |
| Galactic cosmic rays, force field 400 MV | 7.06 × 10⁻¹⁰ | 1.5 |
| **Quiet total, LIS bound** | **4.97 × 10⁻⁹** | **10.7** |
| Quiet total, force field 400 MV | 2.42 × 10⁻⁹ | 5.2 |
| Worst week: solar heavy ions | 2.96 × 10⁻⁸ | 63.6 |
| Worst week: solar protons | 8.11 × 10⁻⁸ | 174 |
| **Worst-week total (with quiet LIS)** | 1.16 × 10⁻⁷ | **248** |
| Simulator constant | 6.03 × 10⁻⁹ | 12.96 |

*[Source: `analysis/ch07_see_rate.py`, NUMBERS_ch07 7-4 to 7-15]*

In quiet conditions the predicted rate lies between 5.2 and 10.7 upsets per day, depending on cosmic-ray modulation. Trapped protons contribute 34 per cent of the upper-bound total and 71 per cent of the modulated case. Within the cosmic-ray contribution, hydrogen and helium give 9.0 per cent of the rate and the iron group (calcium to nickel) 51.8 per cent, because the device's low threshold makes every ion with an LET above 0.5 MeV cm²/mg effective and the iron group dominates the flux at LETs above about 10 MeV cm²/mg. Behind the onboard computer's shielding, the upper-bound cosmic-ray flux with LET above 1 MeV cm²/mg is 4.75 × 10⁻³ cm⁻² s⁻¹, above 10 MeV cm²/mg 7.35 × 10⁻⁵ and above 30 MeV cm²/mg 6.31 × 10⁻⁶.

A CREME96 worst week multiplies the rate by 23, to about 248 upsets per day; solar protons dominate it, which reflects the strong transmission of solar particles to a polar orbit. The geomagnetic field still cuts the solar flux sharply at low latitudes, and almost all the worst-week upsets occur on the polar segments of each orbit.

**Results: time structure.** Figure 7.2 shows the rate along the first day of the orbit. The trapped-proton rate is zero for most of the day and rises to more than 10 upsets per hour during the deepest passes through the South Atlantic Anomaly; its peak is 116 times its daily mean, and it exceeds its mean during only 3.9 per cent of the day. The cosmic-ray rate swings by two orders of magnitude between the equator, where the cutoff is high, and the polar caps, where it vanishes; at zero cutoff the rate is 2.86 times its orbit average. The simulator's constant line has neither structure.

![Figure 7.2](figures/out/fig_d3_07_2_rate_track.png)

**Figure 7.2** — Predicted SDRAM upset rate (256 MB) along the first day of EOSAT-1's orbit: trapped protons in the South Atlantic Anomaly and galactic cosmic rays (BON2020 LIS bound) modulated by the geomagnetic cutoff, against the simulator's constant rate.

*[Source: `analysis/ch07_see_rate.py`; `figures/scripts/fig_d3_07_2_rate_track.py`]*

**Results: scrubbing.** With $W = 2^{26}$ codewords, Table 7.4 gives the expected uncorrectable codewords per year for several scrub periods. Figure 7.3 plots the same quantity continuously against the scrub period.

**Table 7.4** — Expected uncorrectable codewords per year (any two upsets in a 48-bit codeword between scrubs), with the scrub period that keeps the rate below 10⁻³ per year.

| Rate case | Upsets/day | 1 h | 24 h | 7 d | 30 d | No scrub, 2 yr (expected) | Period for 10⁻³/yr |
|---|---|---|---|---|---|---|---|
| Quiet, LIS bound | 10.7 | 1.29 × 10⁻⁵ | 3.10 × 10⁻⁴ | 2.17 × 10⁻³ | 9.29 × 10⁻³ | 0.452 | 77.5 h |
| Quiet, force field | 5.19 | 3.06 × 10⁻⁶ | 7.34 × 10⁻⁵ | 5.13 × 10⁻⁴ | 2.20 × 10⁻³ | 0.107 | 327 h |
| Simulator | 12.96 | 1.90 × 10⁻⁵ | 4.57 × 10⁻⁴ | 3.20 × 10⁻³ | 1.37 × 10⁻² | 0.668 | 52.5 h |
| Worst week, sustained | 248 | 7.0 × 10⁻³ | 0.168 | 1.18 | 5.04 | — | 0.14 h |

*[Source: `analysis/ch07_edac_scrub.py`, NUMBERS_ch07 7-19 to 7-22]*

![Figure 7.3](figures/out/fig_d3_07_3_scrub.png)

**Figure 7.3** — Expected uncorrectable SDRAM codewords per year against scrub period for the predicted quiet rates, the simulator's rate and a sustained worst-week rate; the dashed line marks the 24 h background scrub of EXTENSION X-3.

*[Source: `analysis/ch07_edac_scrub.py`; `figures/scripts/fig_d3_07_3_scrub.py`]*

A daily background scrub `[EXTENSION X-3]` gives 3.1 × 10⁻⁴ uncorrectable words per year at the upper-bound quiet rate, about one in 3200 years, and the scrub takes 20 minutes of every 24 hours (1.39 per cent of the time, `obdh_basic.py`). The worst week is short: one such week with daily scrubbing gives an expected 3.2 × 10⁻³ uncorrectable words, and even without any scrubbing during the week 0.023. A sustained worst-week rate would need scrubbing every 8.6 minutes to meet 10⁻³ per year, but a solar event does not last a year, and the right response is operational: on a radiation-storm alert (Chapter 16), operations can command extra scrubs with `OBDH_MEMORY_SCRUB` or defer writing critical tables.

**Results: latch-up.** With the assumed SEL cross section, the two devices latch up at 6.19 × 10⁻⁵ per day under the cosmic-ray upper bound; over the two-year active phase with one worst week, the expected number is 0.0476 and the probability of at least one latch-up is 4.6 per cent. This is too high to leave unprotected on a mission whose onboard computer is a single point of failure for each side, and too low to justify a hardware redesign on its own: it argues for a current-sensing latch-up protection on the SDRAM supply (Problem 7.8), or for selecting an SDRAM with a latch-up threshold above 60 MeV cm²/mg.

**Sanity checks.** The orbit-averaged trapped rate computed over seven days (1.71 × 10⁻⁹) agrees with the mean of the one-day along-track series (1.68 × 10⁻⁹) to 1.7 per cent. The modulated cosmic-ray rate is lower than the LIS bound, as it must be. The simulator row of Table 7.4 reproduces NUMBERS.md H5 (4.6 × 10⁻⁴ per year at 24 h, 0.67 with no scrub over two years). The Monte Carlo check of the scrub formula gives 0.460 uncorrectable words over two years without scrubbing against 0.452 analytically, and 9.0 × 10⁻⁴ per 30-day interval against 7.6 × 10⁻⁴, within its statistical spread of about 24 per cent. The thin-RPP rate code reproduces the step-function closed form exactly.

### 7.7.1 Design-review finding D3-DR-03: the simulator's upset model has the right size and the wrong shape

**Finding.** The simulator's constant rate, 12.96 upsets per day, lies within a factor 1.22 of the upper-bound quiet rate computed here (10.7 per day) and 2.5 times the modulated case (5.2 per day), for a generic SDRAM whose parameters are themselves uncertain by a factor of several. As an orbit average it is plausible. Its time structure is not: the predicted rate is concentrated in South Atlantic Anomaly passes (trapped protons, peak 116 times the mean) and on the polar segments (cosmic rays and solar particles), while the simulator applies a uniform rate, although its code comment calls the model an SAA model. A uniform rate cannot reproduce the "single-event effects by location" trending of O1 Chapter 11 or the anomaly attribution exercise of Chapter 16.

**Options.** (A) Keep the constant rate and document it as a training acceleration (the series baseline already treats it so). (B) Adopt the position-dependent model proposed in EOSAT1_EXTENSIONS X-6: an SAA term scaled from the trapped-proton flux map and a high-latitude term scaled from the cutoff, normalised to an orbit average of 1.5 × 10⁻⁴ s⁻¹ so that no O1 number moves, with an optional storm multiplier of about 23 for radiation-storm scenarios. (C) As B, but normalised to the computed rate once a real part is chosen (PLAN Q4).

**Recommendation.** Option B now, C after the part choice. The simulator lies outside this volume's write permission; the proposal is for the editor.

### 7.7.2 Design-review finding D3-DR-04: the configured scrub is commanded only

**Finding.** The simulator implements `OBDH_MEMORY_SCRUB` as a commanded 20-minute operation and has no autonomous background scrub. At the simulator's own rate, no scrubbing over the two-year active phase gives an expected 0.67 uncorrectable words, roughly even odds of one; keeping the uncorrectable rate below 10⁻³ per year requires a scrub at least every 52.5 hours.

**Options.** (A) An autonomous 24-hour background scrub in flight software, as EOSAT1_EXTENSIONS X-3 proposes (1.39 per cent duty; 4.6 × 10⁻⁴ uncorrectable words per year at the simulator rate). (B) A commanded scrub in the routine operations plan at least every two days, with extra scrubs on radiation-storm alerts. (C) Both, with B as the backup if the autonomous task is disabled.

**Recommendation.** Option C. The numbers confirm X-3; S7, *Flight Software*, owns the scrub task and O1 the operational fallback.

## 7.8 Verification

The single-event analysis is verified by analysis at design time and by flight data afterwards.

- **Implementation checks.** The thin-RPP integral reproduces its step-function closed form exactly and a Monte Carlo of isotropic tracks to 0.1 per cent; the scrub formula agrees with Monte Carlo within statistics; the trapped rate agrees between orbit average and along-track mean.
- **Input checks.** The cosmic-ray normalisation reproduces the published LIS figure to within 6 per cent and Chapter 4's independent proton LIS to within 8 per cent above 1 GeV; the CREME96 worst-week fluxes are entered from ECSS-E-ST-10-04 Table B-12 and the trapped spectra are those verified in Chapter 6.
- **External benchmark (to complete).** For a stated Weibull device and orbit, CRÈME-MC or CREME96 [CREME] and OMERE [OMERE] give heavy-ion and proton rates that the C2O rate tool should reproduce within 20 per cent (TOOLS.md); the inputs and outputs become a test fixture in Appendix C.
- **Device data.** The assumed cross sections must be replaced by test data for the flight part, taken under the application's voltage, clock and refresh conditions (ECSS-E-ST-10-12 clause 9.4.2c), from the project's own tests or open databases such as those of NASA GSFC's Radiation Effects and Analysis Group [GSFC-REAG].
- **Flight validation.** EOSAT-1's EDAC corrected-error counter (`seu_count`, parameter 0x0319) gives the in-flight rate. With 5 to 11 upsets per day expected, a month of data gives a few hundred events, enough to measure the average to about 6 per cent and, if the counter is time-tagged against position, to separate the SAA and polar contributions. O1 Chapter 11 trends exactly that.

ECSS-E-ST-10-12 clause 5.5.3.1 notes that SEE predictions can be wrong by a factor of 10 in some circumstances and asks that reliability requirements allow for it. EOSAT-1's daily scrub keeps the uncorrectable rate below 10⁻³ per year even if the true quiet rate is three times the upper-bound prediction (the formula scales as $\lambda^2$: 9 × 3.1 × 10⁻⁴ = 2.8 × 10⁻³ per year, still small against a two-year mission).

## 7.9 Summary

A single particle upsets a circuit when the charge it deposits in a sensitive volume exceeds the critical charge; heavy ions do so by direct ionisation, protons mostly through nuclear reactions. Test data give the cross section as a function of effective LET (ions) or energy (protons), fitted with a Weibull curve. The on-orbit rate is the LET spectrum integrated against the chord-length probability of the sensitive volume (RPP and IRPP methods of ECSS-E-ST-10-12 clause 9.5.2), which for thin cells reduces to an angle-averaged effective cross section, and the proton spectrum integrated against the proton cross section (clause 9.5.3).

For a generic commercial SDRAM behind the onboard computer's shielding, EOSAT-1 should see 5 to 11 upsets per day in 256 MB in quiet conditions, a third to two-thirds from trapped protons in the South Atlantic Anomaly and the rest from cosmic rays on the polar segments, and about 248 per day in a CREME96 worst week. The simulator's 12.96 per day is a plausible average with the wrong time structure (finding D3-DR-03). A daily background scrub keeps uncorrectable words to about one in 3200 years and confirms extension X-3 (finding D3-DR-04). With the assumed latch-up cross section, the probability of at least one SDRAM latch-up in two years is 4.6 per cent, which argues for latch-up protection or a latch-up-immune part.

## Problems

**7.1** A memory cell has a heavy-ion threshold LET of 3 MeV cm²/mg and a sensitive depth of 2 µm. Compute its critical charge in fC and the critical energy in MeV.

**7.2** Fit the four-parameter Weibull function to the synthetic data below (LET in MeV cm²/mg, σ in cm²/device), fitting the logarithm of σ. Compare your parameters with those of Section 7.3.1.

| LET | 1.8 | 2.8 | 5.0 | 8.0 | 12 | 20 | 28 | 40 | 60 | 80 |
|---|---|---|---|---|---|---|---|---|---|---|
| σ | 8.93e-12 | 3.97e-11 | 1.55e-10 | 3.83e-10 | 8.96e-10 | 1.43e-9 | 1.68e-9 | 1.77e-9 | 1.82e-9 | 2.54e-9 |

**7.3** Using Table 7.3, compute the quiet-time upsets per day for 256 MB with the unmodulated and the modulated cosmic-ray spectra. Which case corresponds more closely to solar minimum, and why does EOSAT-1's rate rise through its mission?

**7.4** What fraction of the quiet-time upset rate comes from trapped protons in each cosmic-ray case? What operational signature in the EDAC counter would distinguish the two populations?

**7.5** Find the scrub period that keeps uncorrectable codewords below 10⁻³ per year for each quiet rate case and for the simulator rate. Is the 24 h scrub of X-3 adequate in all three?

**7.6** Using the latch-up rate of Section 7.7, compute the expected number of latch-ups and the probability of at least one over the two-year active phase including one worst week. What would the probability be if the part's SEL threshold exceeded 60 MeV cm²/mg?

**7.7** During a CREME96 worst week the upset rate is 248 per day. With a daily scrub, how many uncorrectable codewords are expected during the week? Without any scrub during the week? What operational response would you put in the space-weather plan?

**7.8** The SDRAM supply of one onboard computer draws at most 0.25 A in normal operation `[ASSUMPTION for this problem]`; latch-up tests on the part show a latched current of at least 0.8 A and no damage if power is removed within 10 ms `[ASSUMPTION]`. Specify the trip threshold, response time and recovery sequence of a latch-up protection circuit, and say what the software must do after a trip.

## Answers

**7.1** 3 × 0.01037 pC/µm × 2 µm = 0.0622 pC = 62 fC; critical energy 0.0622 × 22.47 = 1.40 MeV.

**7.2** σ_sat ≈ 1.99 × 10⁻⁹ cm², L₀ ≈ 1.04, W ≈ 16.1, s ≈ 1.77 (generating values 2.0 × 10⁻⁹, 1.2, 18, 1.6); L₀, W and s are correlated and scatter between fits.

**7.3** 10.7 per day (LIS bound) and 5.2 per day (force field 400 MV). Solar minimum is closer to the upper bound, because modulation is weakest then; EOSAT-1 flies from the declining phase of Cycle 25 towards the minimum expected around 2030, so its cosmic-ray flux rises.

**7.4** 34 % (LIS) and 71 % (force field). Trapped-proton upsets cluster in South Atlantic Anomaly passes at low and mid southern latitudes; cosmic-ray upsets cluster on the polar segments of every orbit. A time-tagged counter mapped against position separates them.

**7.5** 77.5 h (LIS), 327 h (force field), 52.5 h (simulator). Yes: 24 h is shorter than all three.

**7.6** Expected 0.0476; P(≥1) = 1 − e^(−0.0476) = 4.6 %. Above 60 MeV cm²/mg, ECSS-E-ST-10-12 cl. 9.4.1.4b allows heavy-ion SEL to be treated as negligible: probability effectively zero (proton SEL also negligible, threshold above 15 MeV cm²/mg).

**7.7** 3.2 × 10⁻³ with daily scrub; 0.023 without. Response: on an S3 or higher alert, command additional scrubs (for example every few hours), defer uploads of critical tables, and log EDAC counts for attribution.

**7.8** Example: trip at about 1.5 × the maximum operating current (0.375 A), comfortably below the latched current; detect and remove power within 1 ms, well inside the 10 ms damage limit; hold off for 10–100 ms so the latch extinguishes; restore power; flag the event. Software must reinitialise the SDRAM controller, re-load or re-verify memory contents from EDAC-protected copies or flash, increment a latch-up counter in telemetry, and trend repeated trips as a possible hard failure.
