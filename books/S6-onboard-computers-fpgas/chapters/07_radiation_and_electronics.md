# Chapter 7 — Radiation and electronics

A sun-synchronous orbit at 513 km sits below the heart of the Van Allen belts, and an engineer meeting radiation for the first time might conclude that it can be ignored at that height. The OBC designer cannot afford to. Every day EOSAT-1 crosses the South Atlantic Anomaly about ten times, where the inner proton belt dips to the orbit's altitude; four times an orbit it passes through the high-latitude horns of the outer electron belt; and near the poles the geomagnetic field no longer screens it from galactic cosmic rays and solar particles. The dose accumulated over the 3-year design life behind thin shielding exceeds what many commercial parts tolerate, and the heavy ions are enough to flip bits in memory every day.

This chapter turns the environment into the numbers a hardware designer needs. It describes the particle populations seen at 513 km, the mechanisms by which they damage electronics (total ionising dose, displacement damage and the single-event effects), how a single-event rate is computed from a device's measured cross section and an orbit's particle spectrum, and how radiation hardness assurance turns the results into part requirements. The environment physics and the transport calculations belong to D3, *The Space Environment and Its Effects*, whose computed spectra and dose–depth curves this chapter uses as inputs; the emphasis here is on what the OBC designer does with them. The mitigation measures follow in Chapter 8.

**Learning outcomes.** After this chapter the reader can:

1. Describe the trapped, solar and galactic particle populations seen at 513 km SSO, including the South Atlantic Anomaly and polar-cap exposure.
2. Explain total ionising dose, displacement damage and the single-event effects (SEU, MBU, SET, SEFI, SEL, SEB, SEGR) at device level.
3. Compute an SEU rate from a Weibull cross-section curve and an LET spectrum, and a proton upset rate from a proton cross section.
4. Apply a radiation design margin and a radiation hardness assurance flow to a parts list.

## 7.1 The particle environment of a sun-synchronous LEO

### 7.1.1 Trapped protons and electrons; the SAA

The geomagnetic field traps charged particles in two belts. The inner belt is dominated by protons with energies from a few MeV to several hundred MeV; the outer belt by electrons of up to a few MeV. Because the Earth's magnetic dipole is offset from the Earth's centre and tilted, the inner belt reaches down to LEO altitudes over the South Atlantic and South America, the region called the South Atlantic Anomaly (SAA). The standard models for engineering are the AP-8 and AE-8 trapped-particle models, which ECSS-E-ST-10-04C specifies for design together with newer alternatives [ECSS-E-ST-10-04C-R1].

D3 has flown EOSAT-1's orbit through AP-8 (solar minimum) and AE-8 (solar maximum), the conservative pairing. Averaged over the orbit, the proton flux above 10 MeV is 25.1 cm⁻² s⁻¹; 99.8 % of it is collected inside a box around the SAA (latitude −55° to 10°, longitude −110° to 30°), and the spacecraft spends 6.8 % of its time where the flux above 10 MeV exceeds 1 cm⁻² s⁻¹. Trapped electrons above 1 MeV come mostly from the outer-belt horns: 74.7 % of their flux is collected at latitudes beyond 55°.

*[Source: D3, *The Space Environment and Its Effects*, Chapter 6 (AP-8 MIN and AE-8 MAX via IRBEM along the `orbit.yaml` TLE, 7 days at 60 s).]*

Figure 7.1 plots one day of that track coloured by proton flux. The SAA appears as about ten short passes a day, each a few minutes long, with the flux rising by more than two orders of magnitude above the orbit average at the centre of the anomaly. For electronics this concentration matters in practice. Single-event upsets driven by protons cluster in those minutes, so a memory error counter climbs in steps; and any proton-sensitive device that suffers a single-event functional interrupt or latch-up will tend to do so over the South Atlantic, which is useful knowledge for an operator correlating an anomaly with position.

![Figure 7.1](figures/out/fig_S6_07_1_saa_track.png)

**Figure 7.1** — One day of EOSAT-1's ground track coloured by the AP-8 MIN integral proton flux above 10 MeV at the spacecraft; grey points have less than 0.1 cm⁻² s⁻¹. The dashed box is the SAA region used to compute the share of flux. Data from D3's IRBEM run (`books/D3-space-environment/analysis/data/ch06_spectra.json`); drawn by `figures/scripts/fig_S6_07_1_saa_track.py`.

In the one-day sample drawn here, 99.9 % of the flux above 10 MeV falls in the box and the flux exceeds 1 cm⁻² s⁻¹ for 6.5 % of the time, in ten passes; the 7-day figures above are the design values.

### 7.1.2 Solar particle events and galactic cosmic rays at high latitude

Other populations come from outside the magnetosphere. Galactic cosmic rays (GCR) are nuclei of every element, mostly protons and helium but including iron and heavier ions, at energies up to many GeV per nucleon; their flux is low but steady, modulated by the solar cycle (highest at solar minimum). Solar energetic particles (SEP) arrive in events lasting hours to days after solar flares and coronal mass ejections; they are mostly protons, with heavy ions in the largest events, and their fluence over a mission is described statistically at a stated confidence level.

The geomagnetic field deflects charged particles with a strength measured by the cutoff rigidity, the momentum per unit charge a particle needs to reach a given point. Near the equator only particles of many GV get in; near the magnetic poles the cutoff falls towards zero and the full interplanetary flux arrives. A polar orbit therefore samples the GCR and SEP environment for part of every orbit. D3 finds that the GCR upset rate at the poles is 2.86 times the orbit average, and that geomagnetic transmission of solar protons averages 0.14 at 10 MeV and 0.24 at 100 MeV over the orbit (D3, Chapter 6).

### 7.1.3 Models and tools (ECSS-E-ST-10-04C, SPENVIS)

ECSS-E-ST-10-04C Rev.1 names the models to be used for each population (trapped particles, solar particle fluence and peak flux, GCR) and the conditions under which they apply [ECSS-E-ST-10-04C-R1]. ECSS-E-ST-10-12C then gives the methods to turn an environment into a dose, a displacement damage dose or a single-event rate and sets the policy for design margins [ECSS-E-ST-10-12C]; its companion handbook ECSS-E-HB-10-12A works through the methods [ECSS-E-HB-10-12A].

SPENVIS, the Space Environment Information System operated by the Royal Belgian Institute for Space Aeronomy for ESA, implements most of those models behind a web interface and is free after registration [SPENVIS]. A student can reproduce the spectra and dose–depth curve used in this chapter there. D3 computed its own values with open libraries (IRBEM for the trapped models, the ECSS solar-proton model, the Badhwar–O'Neill 2020 GCR spectra) and documents its benchmarks against ECSS tables; S6 uses D3's products directly and does not repeat the transport.

## 7.2 Cumulative effects

### 7.2.1 Total ionising dose and shielding

Ionising radiation deposits energy in matter; the absorbed dose is energy per unit mass, in gray (1 Gy = 1 J/kg) or in the older rad (1 rad = 0.01 Gy, so 1 krad = 10 Gy), always stated for a material, here silicon: krad(Si). In a MOS transistor the dose creates electron–hole pairs in the gate and field oxides. Electrons are mobile and leave; holes are trapped in the oxide and at the silicon interface. The trapped positive charge shifts transistor threshold voltages and, in the thick field oxides between transistors, opens leakage paths, so that a part's supply current rises and its timing and analogue parameters drift until it fails its specification [LaBel-RE101].

Total ionising dose (TID) handling is shaped by the spread between parts and by test conditions. Parts differ by orders of magnitude: a radiation-hardened processor such as the GR712RC was tested to 300 krad(Si) [GR712RC] [Sturesson-2011], while some commercial parts fail below 10 krad(Si). The response also depends on the dose rate and on bias and temperature during and after exposure; some bipolar parts degrade more at the low dose rates of orbit than in a fast ground test (enhanced low-dose-rate sensitivity), and test methods therefore specify rates and annealing.

Shielding reduces the dose because most of it at LEO comes from particles that a few millimetres of aluminium stop. Electrons dominate behind thin shields; as the shield thickens they are stopped and the remaining dose comes from high-energy protons, which penetrate any reasonable shield. The relationship between shield thickness and dose, the dose–depth curve, is computed for a solid sphere of aluminium around the point of interest (conservative) and then refined for the real geometry by sector analysis, which traces rays from the part through the actual structure and units.

**Worked example 7.1. Dose budget and radiation design margin for the OBC.**

*Inputs.* D3's dose–depth curve for EOSAT-1 (AP-8 MIN, AE-8 MAX, ECSS solar-proton model at 95 % confidence, 3-year design life, solid aluminium sphere); D3's sector analysis at the OBC location (2.91 krad(Si), 3 years, 95 %); the series shielding cases 1, 2.5 and 4 mm aluminium (`books/kit/EOSAT1_SERIES_BASELINE.md`, radiation shielding row, after D3 extension X-1); GR712RC TID test level 300 krad(Si) [GR712RC] [Sturesson-2011]; S6 interim requirement of 12 krad(Si) for OBC parts [EXTENSION E4]; required radiation design margin (RDM) of 2.

*Method.* The RDM of a part is its demonstrated TID capability divided by the dose at its location [ECSS-E-ST-10-12C]:

$$\mathrm{RDM} = \frac{D_\mathrm{part}}{D_\mathrm{mission}}$$

and the part requirement for a required margin $m$ is $D_\mathrm{req} = m\,D_\mathrm{mission}$. Read the dose at each shielding case, compute the requirement and the RDM of example parts. Script `analysis/ch07_radiation.py`. Table 7.1 gives the results.

**Table 7.1** — OBC dose over the 3-year design life and the resulting part requirements.

| Shielding case | Dose, 3 yr (krad(Si)) | Part rating for RDM 2 (krad(Si)) | RDM of GR712RC (300 krad) | RDM of a 20 krad part |
|---|---|---|---|---|
| 1 mm Al sphere | 24.5 | 49.0 | 12.3 | 0.82 |
| 2.5 mm Al sphere | 6.82 | 13.6 | 44.0 | 2.93 |
| 4 mm Al sphere | 3.15 | 6.31 | 95.1 | 6.34 |
| D3 sector dose at the OBC | 2.91 | 5.81 | 103 | 6.88 |

*[Source: dose values from D3, *The Space Environment and Its Effects*, Chapter 6; margins computed in `analysis/ch07_radiation.py`.]*

*Result.* The processor is nowhere near the dose limit: its RDM is above 12 even behind 1 mm of aluminium. The parts that set the requirement are the commercial ones around it (oscillator, CAN transceivers, point-of-load regulators, SDRAM and flash). Behind the series minimum of 2.5 mm, a part needs a demonstrated 13.6 krad(Si) for a margin of 2; a 20 krad(Si) part has a margin of 2.93. Behind only 1 mm the requirement rises to 49 krad(Si), and a 20 krad part fails it with a margin below 1. The D3 sector analysis, which counts the shielding that the structure, battery, payload and other boards actually provide, gives 2.91 krad(Si) and a requirement of 5.81 krad(Si).

*Checks.* D1's rule of thumb of 1 to 3 krad(Si) per year behind 2 to 3 mm of aluminium in LEO gives 3 to 9 krad(Si) over 3 years; the 2.5 mm value of 6.82 krad(Si) lies inside it. The dose falls by a factor of 7.8 from 1 mm to 4 mm, as expected when electrons, which make up 72 % of the dose at 2.5 mm, are being stopped. The 2-year active phase gives 4.85 krad(Si) at 2.5 mm, 71 % of the 3-year value, which shows why the design life and not the active phase sizes the requirement.

![Figure 7.2](figures/out/fig_S6_07_2_dose_depth.png)

**Figure 7.2** — EOSAT-1 dose–depth curve over the 3-year design life (solid aluminium sphere, solar protons at 95 % confidence) with its components, the three series shielding cases, D3's sector dose at the OBC and two part ratings. Data from D3 (`ch06_dose_depth.out.json`, `ch06_sector.out.json`); drawn by `figures/scripts/fig_S6_07_2_dose_depth.py`.

The interim requirement of 12 krad(Si) that E4 proposed from D1's two-year rule of thumb is 0.88 of the 13.6 krad(Si) that the 3-year design life and the series minimum shielding now give. It becomes a design-review finding.

> **S6-DR-12. The interim TID requirement for OBC parts is below twice the design-life dose.** *Finding:* E4 set ≥ 12 krad(Si) from a 2-year D1 estimate; the 3-year dose behind the 2.5 mm solid-sphere minimum is 6.82 krad(Si), so RDM 2 needs 13.6 krad(Si). *Options:* (a) raise the requirement to ≥ 14 krad(Si) for every OBC part, conservative while the layout is open; (b) adopt the sector-analysis value (≥ 5.8 krad(Si)) once the OBC location and internal layout are frozen and D3's sector model is confirmed against the CAD model, accepting the risk of layout changes; (c) as (a), with parts that fall between 5.8 and 14 krad(Si) accepted by a spot shield and a part-level sector analysis. Option (a) now and (c) at CDR is the usual sequence. D3's extension X-4 (≥ 20 krad(Si) at RDM 2 for every EEE part on EOSAT-1) already satisfies (a).

### 7.2.2 Displacement damage

Protons, neutrons and energetic electrons also knock silicon atoms out of their lattice sites. The defects act as recombination and trapping centres, reducing minority-carrier lifetime. The effect is measured as a displacement damage dose, computed with the non-ionising energy loss (NIEL) of each particle, and the devices that suffer from it are those that rely on minority carriers or on very low dark current: bipolar transistors (gain falls), optocouplers (current transfer ratio falls), light-emitting diodes, solar cells and image sensors [ECSS-E-ST-10-12C]. CMOS digital logic is largely immune.

On an OBC board the parts to check are optocouplers used for isolation (a common choice on discrete command and telemetry interfaces), any bipolar voltage references and the oscillator if it uses bipolar circuitry. The design rule is to size the circuit with the end-of-life transfer ratio: an optocoupler whose current transfer ratio may fall by half over the mission is driven with twice the LED current needed at the start, inside the derating limits of Chapter 13.

## 7.3 Single-event effects

### 7.3.1 LET, charge collection and critical charge

A single energetic ion passing through silicon leaves a dense track of electron–hole pairs. The energy it loses per unit path length, normalised by density, is its linear energy transfer (LET), in MeV·cm²/mg. With 3.6 eV needed per pair in silicon and a density of 2.33 g/cm³, an LET of 1 MeV·cm²/mg deposits

$$Q' = \frac{L\,\rho}{E_\mathrm{pair}}\,q = 0.0104\ \mathrm{pC/\mu m}$$

so 96.5 MeV·cm²/mg corresponds to 1 pC per micrometre of track. If a track crosses a reverse-biased junction, the field collects the charge from a depth set by the depletion region and by "funnelling" along the track. When the collected charge at a sensitive node exceeds that node's critical charge $Q_\mathrm{crit}$, the node changes state.

Critical charge falls as feature sizes and supply voltages shrink, so modern dense memories upset at lower LET than older ones. Sturesson and colleagues assumed a sensitive depth of 0.35 µm plus 1 µm of funnelling for the GR712RC's memories [Sturesson-2011]; with an onset LET of 1 MeV·cm²/mg that corresponds to a critical charge between 3.6 fC (0.35 µm) and 14.0 fC (1.35 µm). Protons have LETs below about 0.5 MeV·cm²/mg in silicon and rarely deposit enough charge directly; they cause upsets mainly through nuclear reactions that produce short-range, high-LET recoil fragments. A proton cross section is therefore measured against proton energy.

### 7.3.2 The single-event effects

Figure 7.3 arranges the radiation effects by whether they are cumulative or caused by a single particle, and whether a single-event effect is recoverable.

![Figure 7.3](figures/out/fig_S6_07_3_see_taxonomy.png)

**Figure 7.3** — Radiation effects on electronics, with the hardware response that Chapter 8 develops for each. Drawn by `figures/scripts/fig_S6_07_3_see_taxonomy.py`.

- **Single-event upset (SEU).** A stored bit changes state. The device is undamaged and the bit can be rewritten. Memories, registers and FPGA configuration cells are all subject to it.
- **Multiple-bit and multiple-cell upset (MBU, MCU).** One particle upsets several cells, physically adjacent. When the cells belong to the same logical word the error defeats a single-error-correcting code, and bit interleaving (§8.2.3) exists to prevent it.
- **Single-event transient (SET).** A voltage glitch on a combinational node or an analogue output. It causes an error only if it is latched by a flip-flop or reaches a sensitive input (a comparator, a reset line, a regulator's enable).
- **Single-event functional interrupt (SEFI).** An upset in a control register or state machine puts a device into a test mode, a halt or a wrong configuration. The device stops working correctly until it is reset or power-cycled. Memories, processors and flash controllers all show SEFIs.
- **Single-event latch-up (SEL).** The particle triggers the parasitic thyristor formed by the n- and p-wells of a CMOS circuit, which then conducts a large current between supply and ground and keeps doing so until the supply is removed. It can destroy the device by heating if not cleared within a time set by the device and its packaging.
- **Single-event burnout (SEB) and gate rupture (SEGR).** Destructive failures of power MOSFETs and other high-voltage devices, avoided by derating the voltage across the device as its test data require.

The GR712RC was tested for latch-up with xenon ions at an effective LET of up to 118 MeV·cm²/mg at 125 °C and showed none [Sturesson-2011]; the processor can be treated as immune. Commercial SDRAM, flash and regulators are not, and the latch-up protection of Chapter 8 exists for them.

### 7.3.3 Cross sections and the Weibull fit

A single-event effect is characterised on the ground by exposing the device to a beam of ions of known LET and counting events. The cross section is the number of events per unit fluence:

$$\sigma(L) = \frac{N_\mathrm{events}}{\Phi}$$

measured in cm² per device or, for memories, per bit. Plotted against LET, the cross section is zero below an onset (threshold) LET, rises, and levels off at a saturation value $\sigma_\mathrm{sat}$ when every particle through the sensitive area causes an event. The four-parameter Weibull function fits the shape [ECSS-E-HB-10-12A]:

$$\sigma(L) = \sigma_\mathrm{sat}\left\{1 - \exp\left[-\left(\frac{L - L_0}{W}\right)^{s}\right]\right\} \quad (L > L_0)$$

with onset $L_0$, width $W$ and shape $s$. The fit is made to the measured points with their statistical uncertainties (a cross section from 10 events has a 1σ relative error of about 30 %), and the onset is the least certain parameter because few events are counted near it.

The heavy-ion test of the GR712RC at the Louvain-la-Neuve cyclotron used ion cocktails covering LETs from 1.1 to 67.7 MeV·cm²/mg and measured a saturation cross section of $6.6 \times 10^{-3}$ cm² per device for the on-chip memories, from which the authors derived $1.6 \times 10^{-8}$ cm² per bit over 432 128 bits including check bits [Sturesson-2011]. The two figures are consistent: $1.6 \times 10^{-8} \times 432\,128 = 6.9 \times 10^{-3}$ cm². The paper does not publish Weibull parameters; corrected upsets were counted at every LET tested, so the onset lies below 1.1 MeV·cm²/mg.

### 7.3.4 Rate prediction for heavy ions and protons

The upset rate in orbit combines the device's cross section with the environment's LET spectrum. For a thin sensitive volume and an isotropic flux, an ion arriving at angle θ to the surface normal crosses a longer path and deposits charge as if its LET were $L/\cos\theta$, while presenting a projected area reduced by $\cos\theta$. Writing $\mu = \cos\theta$ and $\mathrm{d}\Phi/\mathrm{d}L$ for the differential omnidirectional LET spectrum, the heavy-ion rate per bit is

$$R_\mathrm{HI} = \int_0^\infty \frac{\mathrm{d}\Phi}{\mathrm{d}L} \int_0^1 \sigma\!\left(\frac{L}{\mu}\right) \mu \,\mathrm{d}\mu \,\mathrm{d}L$$

which is the thin-volume limit of the rectangular-parallelepiped methods of ECSS-E-ST-10-12C [ECSS-E-ST-10-12C] [ECSS-E-HB-10-12A]. For protons, whose cross section is measured against energy, the rate is the direct integral

$$R_\mathrm{p} = \int_0^\infty \frac{\mathrm{d}\Phi_\mathrm{p}}{\mathrm{d}E}\,\sigma_\mathrm{p}(E)\,\mathrm{d}E$$

with the proton spectrum transported through the shielding to the device.

Limiting cases bound the heavy-ion integral and make good checks. If the cross section is a step (zero below $L_0$, $\sigma_\mathrm{sat}$ above), the inner integral has the closed form $\tfrac{1}{2}\sigma_\mathrm{sat}\min[1, (L/L_0)^2]$, and since the Weibull curve never exceeds the step, the step rate is an upper bound. Ignoring the angular enhancement altogether gives the cruder bound $\tfrac{1}{2}\sigma_\mathrm{sat}\,\Phi(>L_0)$, often used for a first look.

**Worked example 7.2. Physics SEU rate of the GR712RC on-chip memory, and the simulator's SDRAM rate.**

*Inputs.* GR712RC on-chip SRAM: $\sigma_\mathrm{sat} = 1.6 \times 10^{-8}$ cm²/bit over 432 128 bits [Sturesson-2011]; Weibull shape `[ASSUMPTION: L₀ = 1 MeV·cm²/mg (below the lowest LET tested), W = 15 MeV·cm²/mg, s = 1.5, typical of SRAM fits; sensitivity on L₀ = 0.5 and 3 MeV·cm²/mg]` [EXTENSION E5]. Environment: D3's orbit-averaged GCR LET spectrum at the OBC, behind the sector shielding of the OBC location, with geomagnetic cutoffs along the EOSAT-1 track, for the unmodulated Badhwar–O'Neill 2020 local interstellar spectrum (an upper bound) and for a force-field modulation of 400 MV (illustrative of moderate solar activity) (D3, Chapter 7). Simulator: 1.5 × 10⁻⁴ upsets per second over the OBC's 256 MiB (`obdh_basic.py`). D3's physics rate for a generic commercial SDRAM of 256 MiB (D3, Chapter 7).

*Method.* Rebuild the differential LET spectrum from D3's integral spectrum, evaluate the double integral above numerically (400 angular points), multiply by the number of bits. Check the implementation by reproducing D3's own generic-SDRAM GCR rate with D3's device parameters, and bound the result with the step cross section. Script `analysis/ch07_radiation.py`; cross sections and spectra in Figure 7.4.

*Result.* With $L_0 = 1$ MeV·cm²/mg and the interstellar spectrum, the on-chip memory upsets at $4.15 \times 10^{-7}$ per bit per day, 0.18 upsets per day for the device, or 65 per year. With the 400 MV modulated spectrum the rate falls to 0.037 per day. Moving the onset to 0.5 or 3 MeV·cm²/mg changes the interstellar-spectrum rate to 0.23 or 0.10 per day. Across the cases the device sees between 0.018 and 0.23 upsets per day from GCR. Trapped protons are not included: the on-chip memories were not proton-tested [Sturesson-2011], and for D3's generic SDRAM they add 34 % to the quiet-time rate, so a proton test or a proton cross section estimated from the heavy-ion data would be needed to close the number.

*Checks.* The implementation reproduces D3's generic-SDRAM GCR rate to four significant figures ($3.2549 \times 10^{-9}$ per bit per day). The step-function bound for $L_0 = 1$ is $6.76 \times 10^{-6}$ per bit per day, sixteen times the Weibull result, which shows how much of the rate the slow Weibull rise ($W = 15$) removes, and therefore how much the assumed width matters. The per-device saturation cross section implied by the per-bit value agrees with the measured one (§7.3.3).

![Figure 7.4](figures/out/fig_S6_07_4_weibull.png)

**Figure 7.4** — Assumed Weibull cross sections for the GR712RC on-chip memory (measured saturation, three assumed onsets), with the LET range of the heavy-ion test shaded and D3's integral LET spectra at the OBC on the right-hand axis. Drawn by `figures/scripts/fig_S6_07_4_weibull.py`.

The second half of the example compares the simulator with physics for the main 256 MiB SDRAM. D3 computes 10.7 upsets per day for its generic commercial SDRAM over the 2³¹ data bits in quiet conditions with the unmodulated GCR spectrum, and 5.19 per day with 400 MV modulation. The EDAC check bits are memory cells too; including them (39 bits stored per 32 data bits) raises the figures to 13.0 and 6.33 upsets per day. The simulator's training rate is 12.96 per day. The agreement with the unmodulated case, a ratio of 0.997, is a coincidence of D3's assumed device parameters: a real SDRAM part's cross section could move the physics rate by an order of magnitude either way. It does show that the simulator's rate is a plausible order of magnitude for a commercial SDRAM at 513 km in quiet conditions. The simulator leaves out features of the real environment: the clustering of the proton-driven third of the rate in the SAA passes (D3 finds the trapped-proton upset rate at its peak 116 times its orbit average), and solar particle events, during which D3's worst-week rate is 23 times the quiet rate. Chapter 8 sizes the scrub for both.

## 7.4 Radiation hardness assurance

### 7.4.1 Design margins (ECSS-E-ST-10-12C)

ECSS-E-ST-10-12C makes the radiation design margin the central quantity of TID and displacement-damage assurance: each part's capability, established by test or by data, is compared with the dose at its location, and the customer sets the minimum margin the project must show [ECSS-E-ST-10-12C]. A margin of 2 is the common choice for TID and is what this book and D3 use. The margin covers the uncertainty of the environment models, the part-to-part and lot-to-lot spread of radiation response, and the difference between the ground test conditions and orbit.

For single-event effects the margin idea takes another form. An SEU rate is a design input to EDAC and scrubbing (Chapter 8), so it is computed for the worst credible environment (a solar particle event as well as quiet time) and the design shows that the consequences are acceptable in both. A destructive effect (SEL, SEB, SEGR) is either excluded by test to a high enough LET (the GR712RC's 118 MeV·cm²/mg), or its rate is computed and the hardware is designed to survive it (current limiting and power cycling, §8.4), or the part is rejected.

### 7.4.2 Part categories, lot testing and COTS (ECSS-Q-ST-60-15C)

ECSS-Q-ST-60-15C Rev.1 defines the radiation hardness assurance process for EEE components [ECSS-Q-ST-60-15C-R1]. In outline:

1. Establish the radiation environment and requirements at part level (dose at each location from the sector analysis, LET threshold for destructive effects, SEU rates acceptable to the design).
2. Categorise each part by its sensitivity relative to the requirement: parts with large margins on proven technology need only existing data; parts with small margins need radiation lot acceptance testing of the flight lot, because the response of commercial parts can change between production lots.
3. Assess single-event effects by test data or analysis, with destructive effects treated separately from soft ones.
4. Document the result per part in the parts list and declare any deviations as non-conformances for the project to accept or reject.

Commercial-off-the-shelf parts sit uneasily in this process because their manufacturers do not control the radiation response and may change the die or process without notice. Small missions accept that risk in exchange for performance and cost, and the NASA small-spacecraft survey describes the common mitigations: radiation-tested COTS from a known lot, system-level protection (watchdogs, EDAC, power cycling) and shielding [NASA-SOA-AVIONICS]. For EOSAT-1 the GR712RC carries the processing with ample margin, and the commercial parts around it need lot data or lot testing to at least the requirement of finding S6-DR-12 and SEL data to a stated LET, with latch-up protection on every rail that feeds a part without it. Table 7.2 gives the status of each part class.

**Table 7.2** — RHA status of EOSAT-1 OBC part classes (illustrative; part names are fixed in Chapter 13).

| Part class | TID need (RDM 2, 2.5 mm case) | SEL | SEU/SEFI | Evidence required |
|---|---|---|---|---|
| GR712RC processor | 13.6 krad(Si); tested to 300 | none to 118 MeV·cm²/mg | on-chip EDAC; test data | existing data [Sturesson-2011] |
| SDRAM (commercial) | 13.6 krad(Si) | possible | SEU, SEFI | lot TID test, heavy-ion SEL and SEFI test or heritage data |
| NOR flash | 13.6 krad(Si), charge pump | possible | SEFI in write state machine | lot TID test including program/erase function |
| CAN transceivers | 13.6 krad(Si) | possible | SET on receiver output | lot TID test; SET filtering in the controller |
| Point-of-load regulators | 13.6 krad(Si) | possible; SEB on power switch | SET on output | TID test; SEL/SEB test or rejection; output SET filtering |
| TCXO oscillator | 13.6 krad(Si) | possible | frequency jumps | TID test; Chapter 9 checks the drift budget at end of life |

*[Source: requirements from Worked example 7.1; process from [ECSS-Q-ST-60-15C-R1]; GR712RC data from [Sturesson-2011].]*

Internal charging is the remaining radiation hazard for an OBC board, and it comes from the same outer-belt electrons. Electrons of a few MeV penetrate thin shielding and stop in insulators: ungrounded copper areas, cable insulation, PCB laminate. Over hours they charge them until a discharge damages a nearby input. The design rules (ground every conductor including unused copper, limit the area of floating metal, bleed charge from dielectrics) are given in NASA-HDBK-4002B [NASA-HDBK-4002B] and applied to the board layout in Chapter 13.

## Summary

EOSAT-1 meets trapped protons almost only in the South Atlantic Anomaly, which collects 99.8 % of the flux above 10 MeV in about ten short passes a day; outer-belt electrons at high latitude; and galactic cosmic rays and solar particles near the poles. Total ionising dose shifts transistor thresholds and raises leakage; displacement damage degrades minority-carrier devices such as optocouplers. Over the 3-year design life the dose is 24.5, 6.82 and 3.15 krad(Si) behind 1, 2.5 and 4 mm of aluminium, and D3's sector analysis gives 2.91 krad(Si) at the OBC. The GR712RC has a margin above 12 in every case; the commercial parts set the requirement, 13.6 krad(Si) at RDM 2 behind the series minimum, which is above the interim 12 krad(Si) of E4 (finding S6-DR-12).

A single ion deposits about 10 fC per micrometre per unit of LET; when the collected charge exceeds a node's critical charge the node upsets, and the effects range from recoverable (SEU, MBU, SET, SEFI) to destructive (SEL, SEB, SEGR). Rates follow from the measured Weibull cross section integrated against the LET spectrum. With the measured saturation cross section and an assumed Weibull shape, the GR712RC's on-chip memory sees 0.02 to 0.23 GCR upsets a day; for the 256 MiB SDRAM, D3's physics rate including check bits is 13.0 a day in quiet conditions with the unmodulated spectrum, close to the simulator's 12.96, and 23 times higher in a worst-week solar event. Radiation hardness assurance turns these numbers into part requirements, lot tests and the mitigation design of Chapter 8.

## Problems

**7.1** Convert 5 krad(Si) to gray. Convert an LET of 37 MeV·cm²/mg to pC/µm in silicon, and a deposited charge of 0.1 pC/µm to LET.
*Answer:* 50 Gy; 0.384 pC/µm; 9.65 MeV·cm²/mg.

**7.2** Using D3's 3-year dose–depth curve (Figure 7.2), find the dose behind 3 mm and 5 mm of aluminium, and the part rating for an RDM of 2 in each case.
*Answer:* 5.63 and 1.95 krad(Si); ratings 11.3 and 3.91 krad(Si).

**7.3** The omnidirectional flux of ions with LET above 1 MeV·cm²/mg at the OBC is $4.75 \times 10^{-3}$ cm⁻² s⁻¹ (D3, unmodulated GCR). Using the crude bound $\tfrac{1}{2}\sigma_\mathrm{sat}\Phi(>L_0)$, estimate the upper-bound upset rate per bit per day of a memory with $\sigma_\mathrm{sat} = 1.6 \times 10^{-8}$ cm²/bit and $L_0 = 1$ MeV·cm²/mg. Compare it with the Weibull result of Worked example 7.2.
*Answer:* $3.28 \times 10^{-6}$ per bit per day, about eight times the Weibull value of $4.15 \times 10^{-7}$.

**7.4** For a memory whose quiet-time upset rate is 34.5 % trapped protons and 65.5 % GCR, and with the trapped part confined to the 6.5 % of the day spent in the SAA, how much higher than the daily average is the upset rate during SAA passes, and what share of the day's upsets occur in them?
*Answer:* 5.96 times the average; 38.8 % of the daily upsets.

**7.5** A commercial point-of-load regulator is rated for 20 krad(Si). What is its RDM behind the 2.5 mm series minimum and behind 1 mm? Is it acceptable in each case?
*Answer:* 2.93 (acceptable at RDM ≥ 2); 0.82 (not acceptable).

**7.6** A commercial SDRAM draws 50 mA nominal, varying by up to ±30 % with temperature and activity, and a latch-up adds at least 150 mA. Between what limits must a latch-up detection threshold lie, and what value would you choose?
*Answer:* above 65 mA and below 200 mA; a value near 100 mA leaves 35 mA above the highest normal current and 100 mA below the lowest latch-up current. Chapter 8 adds in-rush blanking.

**7.7** List the radiation tests you would ask for before accepting a new commercial microcontroller as an EOSAT-1 payload interface controller, and state what each establishes.
*Answer:* TID on the flight lot to at least 13.6 krad(Si) under bias (parametric and functional limits); heavy-ion SEL test to a stated LET at maximum temperature and supply (destructive-event exclusion); heavy-ion SEU/SEFI test (cross sections for the rate and for the watchdog/reset design); proton SEU/SEFI test if heavy-ion onset is low (SAA rate).

**7.8** The GR712RC test gives $1.6 \times 10^{-8}$ cm² per bit over 432 128 bits. Compute the device cross section and compare it with the published $6.6 \times 10^{-3}$ cm² per device. Why must a rate calculation state which of the two it uses?
*Answer:* $6.9 \times 10^{-3}$ cm²; agreement within 5 %. A per-bit rate multiplied by the wrong bit count (data bits only, or a different memory size) gives a device rate wrong by that ratio, as the 39/32 check-bit factor in Worked example 7.2 shows.

---

*Sources cited in this chapter:* [ECSS-E-ST-10-04C-R1], [ECSS-E-ST-10-12C], [ECSS-E-HB-10-12A], [ECSS-Q-ST-60-15C-R1], [SPENVIS], [LaBel-RE101], [Sturesson-2011], [GR712RC], [NASA-SOA-AVIONICS], [NASA-HDBK-4002B]; D3, *The Space Environment and Its Effects*, Chapters 6 and 7 (environment products). EOSAT-1 files: `orbit.yaml`, `subsystems/eps.yaml` (design life), `obdh_basic.py` (simulator SEU rate). Numbers: `analysis/NUMBERS_ch07.md`.
