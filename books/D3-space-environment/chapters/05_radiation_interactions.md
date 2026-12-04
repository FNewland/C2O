# Chapter 5 — Radiation Interactions with Matter

> **Recommended background.** ECSS-E-ST-10-12C, *Methods for the calculation of radiation received and its effects, and a policy for design margins*, clauses 3 (definitions), 6 (shielding) and 7–9 (effects); ECSS-E-HB-10-12A, the handbook behind it, sections 4 and 7. This chapter uses the particle environment of Chapters 3 and 4 and prepares Chapters 6 to 8, which turn the interactions described here into dose, single-event rates and displacement damage. It assumes the reader has met the radiation-belt and solar-particle overview of *Concurrent Spacecraft Design* (D1) Chapter 7.

A proton from the inner belt arrives at EOSAT-1 with tens of megaelectronvolts of kinetic energy. Whether it matters depends on what happens next: how much energy it gives up in the aluminium wall, how much it still carries when it reaches a memory chip, how densely it ionises the silicon as it passes, and whether it knocks a silicon atom out of its lattice site on the way. Every effect treated in Part II of this book, from the slow build-up of total ionising dose to a single bit flipping in the onboard computer, starts with one of a small number of interactions between a charged particle and the atoms of the material it crosses.

This chapter describes those interactions with the equations an engineer actually uses. It derives the Bethe stopping-power formula and checks it against the NIST tables, explains why electrons behave so differently from protons, defines the quantities in which radiation effects are specified (fluence, absorbed dose, linear energy transfer and non-ionising energy loss) and converts between their units. It then sets out the range–energy method, the simplest shielding calculation there is and the foundation of the dose–depth curves of Chapter 6, and applies it to EOSAT-1's wall.

## Learning objectives

By the end of this chapter, you will be able to:

1. Compute the stopping power, CSDA range and energy loss of protons and electrons in aluminium and silicon from the NIST PSTAR and ESTAR tables, and check a table value against the Bethe formula
2. Define fluence, absorbed dose, linear energy transfer (LET) and non-ionising energy loss (NIEL) with their units, and convert between rad(Si), Gy, MeV cm²/mg and pC/µm
3. Explain which interaction drives total ionising dose, displacement damage and single-event effects, and why
4. Compute, by the range–energy method, the minimum energy a particle needs to cross a shield and the energy it keeps after crossing it
5. State the limits of the continuous-slowing-down approximation for protons and for electrons, and say when a result built on it is conservative

---

## 5.1 Charged particles in matter

### 5.1.1 Energy loss to atomic electrons

A fast charged particle moving through a solid interacts through the Coulomb force with everything nearby, but most of its energy goes to atomic electrons. Each passing particle exerts a brief electric impulse on the electrons along its track; some are lifted into excited states, others are freed, and the freed electrons (delta rays) carry part of the energy a short distance away from the track. The particle loses a tiny fraction of its energy in each collision and undergoes an enormous number of them, so for engineering purposes the loss is effectively continuous. Its rate, energy lost per unit path length, is the **stopping power**.

Engineers almost always quote the **mass stopping power**, the linear stopping power divided by density:

$$S = -\frac{1}{\rho}\frac{dE}{dx}$$

in MeV cm²/g. Dividing by density removes most of the dependence on the material's physical state and makes materials of similar composition interchangeable per unit of areal density. A shield is then described by its areal density $x = \rho t$ in g/cm², which is the habit throughout this book: EOSAT-1's 2.5 mm aluminium wall `[EXTENSION X-1]` is 0.675 g/cm² at 2.70 g/cm³.

Other channels also take energy from a proton. **Nuclear stopping**, elastic Coulomb collisions with whole atoms, matters only at the very end of the track, below a few hundred keV, where it displaces lattice atoms; it is the origin of the displacement damage of Chapter 8 for low-energy recoils. **Nuclear reactions**, in which the proton enters a nucleus, are rare per unit path but produce short-range, densely ionising fragments; they are the reason protons can cause single-event upsets even though their direct ionisation is weak (Section 5.3).

*[Source: NIST-STAR, introduction to the PSTAR, ESTAR and ASTAR programs; ECSS-E-HB-10-12, section 4]*

### 5.1.2 The Bethe formula

The stopping power of a heavy charged particle (a proton, an alpha particle or a heavier ion) can be derived with a short classical argument, and the result, corrected by quantum mechanics, is the formula every stopping-power table starts from.

Consider a particle of charge $ze$ moving at speed $v$ past a free electron at impact parameter $b$. If the electron barely moves during the encounter, the momentum it receives is the time integral of the perpendicular component of the Coulomb force. By Gauss's law applied to a cylinder of radius $b$ around the track, that integral is

$$\Delta p = \frac{2 z e^2}{4\pi\varepsilon_0\, b\, v}$$

and the energy transferred is $\Delta p^2/2m_e$. Integrating over a cylindrical shell of radius $b$, thickness $db$ and unit length, in a material with $n_e$ electrons per unit volume, gives the energy lost per unit path:

$$-\frac{dE}{dx} = \frac{4\pi n_e z^2 e^4}{(4\pi\varepsilon_0)^2 m_e v^2}\ln\frac{b_{max}}{b_{min}}$$

The logarithm needs limits. Close collisions are bounded by the largest energy that can be transferred to an electron in a head-on collision, $T_{max}$; distant collisions are bounded by the requirement that the impulse be short compared with the orbital period of the bound electron, which brings in the mean excitation energy $I$ of the material. Doing the quantum-mechanical calculation properly, and including relativistic kinematics, gives the Bethe formula for the electronic mass stopping power:

$$S_e = K \frac{Z}{A}\frac{z^2}{\beta^2}\left[\frac{1}{2}\ln\frac{2 m_e c^2 \beta^2\gamma^2 T_{max}}{I^2} - \beta^2\right]$$

with $K = 4\pi N_A r_e^2 m_e c^2 = 0.307075$ MeV cm²/mol, $Z/A$ the ratio of atomic number to atomic mass of the target, $\beta = v/c$, $\gamma$ the Lorentz factor and

$$T_{max} = \frac{2 m_e c^2 \beta^2 \gamma^2}{1 + 2\gamma m_e/M + (m_e/M)^2}$$

for a projectile of mass $M$. The full treatment adds a shell correction (important below about 10 MeV for protons, where the projectile is no faster than inner-shell electrons) and a density-effect correction (important only far above the energies of interest here). The mean excitation energies used by NIST, from ICRU Reports 37 and 49, are 166 eV for aluminium and 173 eV for silicon.

Four features of the formula carry most of the engineering intuition:

- **$1/\beta^2$.** A slow particle loses energy faster. The stopping power rises as the particle slows, so energy loss accelerates towards the end of the track. This produces the Bragg peak (Section 5.1.4) and makes a proton that has been slowed by a shield more damaging per unit path.
- **$z^2$.** At the same speed, an alpha particle loses four times the energy per unit path of a proton, and a fully stripped iron nucleus 676 times. The heavy-ion LET of Chapter 7 is built on this scaling.
- **$Z/A$.** For most light and medium elements $Z/A$ is close to 0.5; for hydrogen it is 1, and for heavy elements it falls towards 0.4. Per gram per square centimetre, hydrogen-rich materials stop protons best and high-Z materials worst.
- **The logarithm.** Material dependence enters mostly through $I$, inside a logarithm, so the stopping power changes slowly from one material to another. Approximating a mixed structure by its aluminium-equivalent areal density, as ECSS-E-ST-10-12 clause 6.2.2.1 allows for first-order shielding estimates, relies on this.

*[Source: NIST-STAR (ICRU 37/49 I-values); ECSS-E-ST-10-12 cl. 6.2.2.1]*

### 5.1.3 Checking the formula against the NIST tables

The NIST PSTAR program tabulates proton stopping powers and ranges for 74 materials, using the Bethe formula with shell and density corrections at high energy and fitted experimental data at low energy. A first exercise in any radiation analysis is to reproduce a few table entries independently. Table 5.1 compares the uncorrected Bethe formula (computed in `analysis/ch05_range_energy.py`) with PSTAR's electronic stopping power.

**Table 5.1** — Bethe formula without shell or density corrections against NIST PSTAR electronic stopping power.

| Material | Energy (MeV) | Bethe (MeV cm²/g) | PSTAR (MeV cm²/g) | Difference |
|---|---|---|---|---|
| Al | 10 | 34.28 | 33.75 | +1.6 % |
| Al | 100 | 5.687 | 5.676 | +0.19 % |
| Si | 10 | 35.16 | 34.58 | +1.7 % |
| Si | 100 | 5.849 | 5.836 | +0.22 % |

*[Source: NIST-STAR; calculation `analysis/ch05_range_energy.py`, NUMBERS_ch05 5-1 to 5-3]*

The agreement at 100 MeV is within a quarter of a per cent; at 10 MeV the bare formula overestimates by about 1.6 per cent, which is the size of the shell correction it omits. Below a few MeV the uncorrected formula fails, and below about 0.5 MeV for protons the table relies on fitted data. For the shielding problems in this book, where the protons that matter have 20 to 300 MeV on arrival, the bare formula is good to a few per cent and the tables are better still. The habit to take away is the cross-check itself: a dose–depth tool that cannot reproduce PSTAR at 10 and 100 MeV has a problem in its stopping-power layer, and that layer underlies every later number.

Figure 5.1 shows the electronic stopping power in silicon, expressed as LET (Section 5.4.3), for protons, alpha particles and electrons over six decades of energy, with the Bethe curve overlaid for protons above 3 MeV.

![Figure 5.1](figures/out/fig_d3_05_1_stopping.png)

**Figure 5.1** — Electronic (collision) stopping power in silicon, as LET in MeV cm²/mg, for protons, alpha particles and electrons from NIST PSTAR, ASTAR and ESTAR, with the uncorrected Bethe formula for protons. The proton curve peaks at 0.549 MeV cm²/mg near 55 keV; the alpha curve at 1.417 MeV cm²/mg near 0.5 MeV.

*[Source: NIST-STAR; `figures/scripts/fig_d3_05_1_stopping.py`]*

### 5.1.4 Range, the CSDA and straggling

If energy loss is treated as continuous, the distance a particle travels before stopping follows by integrating the reciprocal of the stopping power:

$$R(E_0) = \int_0^{E_0} \frac{dE}{S(E)}$$

This is the **continuous-slowing-down approximation (CSDA) range**, in g/cm². NIST tabulates it alongside the stopping power. Because $S \propto 1/\beta^2 \approx 1/E$ at non-relativistic energies, the range grows roughly as $E^{1.75}$ over the energies that matter for shielding: doubling a proton's energy more than triples its range. Table values for aluminium are 0.1705 g/cm² at 10 MeV, 1.18 g/cm² at 30 MeV, 2.928 g/cm² at 50 MeV and 10.01 g/cm² at 100 MeV.

The CSDA range needs refining in two respects. First, the path is not straight: multiple small-angle scattering makes the depth reached along the initial direction, the **projected range**, slightly shorter than the path length. For protons the ratio (the detour factor) is close to 1 above a few MeV; at the 21.9 MeV that just crosses EOSAT-1's wall it is 0.996. ECSS-E-ST-10-12 clause 6.2.3a.7 asks sector-shielding calculations to use the projected range for protons and heavier ions. Second, energy loss is statistical, so identical protons stop at slightly different depths. This **range straggling** has a spread of roughly one per cent of the range for protons in light materials.

The Bragg curve of Figure 5.2 shows both effects for a 50 MeV proton in aluminium. In the CSDA the stopping power climbs from 9.59 MeV cm²/g at entry to a sharp peak just before the 10.85 mm end of range, a peak 45 times the entry value. Spreading the end point over a Gaussian of 1.2 per cent of the range, an estimate of the straggling width, cuts the peak to about 6.5 times the entry value. The CSDA peak is an artefact of treating every proton as identical; the integrated energy deposited is the same in both curves.

![Figure 5.2](figures/out/fig_d3_05_2_bragg.png)

**Figure 5.2** — Stopping power along the track of a 50 MeV proton in aluminium: CSDA (single proton) and with an estimated range straggling of 1.2 per cent of the range. The dashed line marks EOSAT-1's 2.5 mm wall, where the proton has lost 6.84 MeV and its stopping power has risen by 12 per cent.

*[Source: NIST-STAR; `figures/scripts/fig_d3_05_2_bragg.py`]*

For shielding, the important reading of Figure 5.2 is at the left. A 50 MeV proton crossing 2.5 mm of aluminium is barely changed: it loses 6.84 MeV and leaves with 43.16 MeV. A thin wall stops the low-energy part of a spectrum completely and hardly touches the high-energy part; dose–depth curves therefore flatten at large depths (Chapter 6).

## 5.2 Electrons

### 5.2.1 Collision losses

Electrons lose energy to atomic electrons as protons do, but the kinematics differ. The projectile and the target have the same mass, so a single collision can transfer up to half the energy (the two outgoing electrons are indistinguishable), and the electron is relativistic already at about 1 MeV. The collision stopping power of an electron in aluminium falls steeply up to a few hundred keV and then flattens at 1.46 to 1.64 MeV cm²/g between 1 and 10 MeV: the minimum-ionising plateau. A trapped electron of 1 MeV therefore deposits roughly the same energy per gram per square centimetre as a proton of several GeV. Its CSDA range is long for its energy: 0.555 g/cm² (2.1 mm of aluminium) at 1 MeV, against 0.0039 g/cm² for a 1 MeV proton.

### 5.2.2 Radiative losses and bremsstrahlung

An electron deflected by a nucleus radiates. This **bremsstrahlung** loss grows roughly in proportion to the electron's energy and to $Z^2$ of the target, while the collision loss grows only logarithmically, so above some **critical energy** the radiative loss dominates. From the ESTAR tables, the radiative and collision stopping powers are equal at 50.8 MeV in aluminium and 10.6 MeV in tungsten. Trapped electrons at 513 km rarely exceed 5 MeV, so for EOSAT-1 radiative loss is a small fraction of the total.

The photons still matter for shielding, because they travel much further than the electrons that made them. ESTAR tabulates the **radiation yield**, the fraction of an electron's initial energy converted to bremsstrahlung as it slows to rest. In aluminium it is 0.76 per cent at 1 MeV, 1.45 per cent at 2 MeV and 3.68 per cent at 5 MeV; in tungsten 6.0, 9.9 and 19.0 per cent. Behind a thick shield, after the primary electrons have all stopped, the dose that remains in an electron environment is bremsstrahlung. ECSS-E-ST-10-12 Table 6-1 lists X-rays from electrons as the important secondary radiation for total ionising dose in every orbit type, and clause 7.5.1c asks the analyst either to include it or to show that it is negligible. Chapter 6 does the latter for EOSAT-1.

### 5.2.3 Scattering and the limits of the CSDA range

The largest difference between electrons and protons in a shield is scattering. A light electron is deflected through large angles by nuclei and by other electrons; after crossing a fraction of its range it has lost all memory of its initial direction, and a significant share is turned back out of the shield altogether (backscatter, stronger in high-Z materials). The CSDA range is therefore the total path length of a very crooked track. The depth an electron actually reaches is considerably less, and the transmitted fraction through a slab falls gradually with thickness, with no sharp edge at the range.

For the engineer this has two consequences. A calculation that treats electrons as travelling straight ahead to their CSDA range overestimates penetration, so the electron dose it predicts behind a shield is too high: conservative, sometimes by a large factor at depths approaching the range. Chapter 6 uses that approach, states it, and reads its electron dose as an upper bound. Second, the comparison of materials per unit areal density by CSDA range is misleading for electrons. One gram per square centimetre of aluminium stops (by CSDA range) electrons up to 1.66 MeV, while the same areal density of tungsten stops only up to 1.26 MeV, because tungsten's lower $Z/A$ reduces the collision loss per gram. In practice tungsten transmits fewer electrons than this comparison suggests, because scattering and backscatter in a high-Z material shorten the real penetration, but it converts more of their energy to bremsstrahlung. Codes of the SHIELDOSE family capture both effects with Monte Carlo-derived transport data; ECSS-E-ST-10-12 clause 7.5.2 names SHIELDOSE and SHIELDOSE-2 as examples of the tabulation method.

*[Source: NIST-STAR (ESTAR radiation yields); ECSS-E-ST-10-12 cl. 6.2.1.2, 7.5.1, 7.5.2, Table 6-1]*

## 5.3 Nuclear interactions of protons

A proton with enough energy to overcome the Coulomb barrier can enter a nucleus. The reaction may knock out neutrons, protons or alpha particles, leave a heavy recoil nucleus moving slowly, or break the nucleus into fragments. The cross section for these non-elastic reactions is roughly geometric above about 100 MeV. A simple estimate takes the nuclear radius as $r_0 A^{1/3}$ with $r_0 = 1.2$ fm, giving $\sigma \approx \pi r_0^2 A^{2/3}$, about 0.41 barn for aluminium; the corresponding mean free path is about 110 g/cm². On this estimate a proton has a 0.61 per cent chance of a nuclear reaction while crossing EOSAT-1's wall and an 8.7 per cent chance before a 100 MeV proton stops in aluminium. The estimate is crude (the true cross section depends on energy and is smaller near threshold), but it gives the right order and two lessons.

First, nuclear reactions are a small correction to the primary proton flux behind a spacecraft wall. Ignoring them in a dose–depth calculation slightly overstates the transmitted protons, by a few per cent at the depths of interest, so the CSDA calculation remains conservative. Second, nuclear reactions in or near a sensitive volume are the dominant way protons cause single-event upsets. A 50 MeV proton has an LET in silicon of only 0.00985 MeV cm²/mg (Section 5.6), too little to upset most memory cells by direct ionisation. The recoiling silicon or magnesium nucleus produced by a nuclear reaction, however, has an LET of several MeV cm²/mg over a few micrometres, enough to upset a cell with a modest critical charge. Chapter 7 handles this through a proton cross section measured directly as a function of energy, as ECSS-E-ST-10-12 clause 9.5.3 requires, and notes the clause 9.4.1.3 rule of thumb that devices whose heavy-ion threshold exceeds 15 MeV cm²/mg may, by agreement with the customer, be treated as immune to proton-induced upset.

*[Source: ECSS-E-ST-10-12 cl. 9.4.1.3, 9.5.3; nuclear-radius estimate is textbook physics, labelled E in NUMBERS_ch05 5-27]*

## 5.4 Dose, LET and NIEL

### 5.4.1 Fluence and flux

The particle environment of Chapters 3 and 4 is given as flux and fluence. **Flux** is the number of particles crossing unit area per unit time (cm⁻² s⁻¹); **fluence** is its time integral (cm⁻²). Both are usually **omnidirectional**: the number of particles entering a small sphere of unit cross-sectional area, from any direction. Spectra are given either **integral**, the flux of particles above energy $E$, written $\Phi(>E)$, or **differential**, $d\Phi/dE$ in cm⁻² s⁻¹ MeV⁻¹. Transport calculations need the differential form; models usually supply integral values, and the conversion is a numerical derivative on a logarithmic grid, which is how `analysis/ch06_dose_depth.py` does it.

An equivalent definition of omnidirectional fluence is the total track length of particles per unit volume. That definition explains why dose in a small sample is simply fluence times stopping power, whatever the directions of the particles: the energy deposited per unit volume is track length per unit volume times energy lost per unit track length.

### 5.4.2 Absorbed dose

**Absorbed dose** is energy deposited per unit mass. The SI unit is the gray, 1 Gy = 1 J/kg; the rad, 1 rad = 0.01 Gy = 1 cGy, is deprecated but remains the working unit of the radiation-effects community, and part ratings are almost always given in krad. ECSS-E-ST-10-12 clause 7.2a requires the target material to be stated with every dose (rad(Si), Gy(Si)), because the same fluence deposits different doses in silicon, silicon dioxide and gallium arsenide.

For a fluence $\Phi$ of particles of a single energy crossing a thin sample with mass stopping power $S$ (MeV cm²/g),

$$D = \Phi\, S \times 1.602\times10^{-13}\ \mathrm{J/MeV} \times 10^{3}\ \mathrm{g/kg}$$

which, expressed in rad, is

$$D\,[\mathrm{rad}] = 1.602\times10^{-8}\ \Phi\,[\mathrm{cm^{-2}}]\ S\,[\mathrm{MeV\,cm^2/g}]$$

As an example, 10¹⁰ protons/cm² at 50 MeV (total stopping power in silicon 9.86 MeV cm²/g) deliver 1579 rad(Si), 15.8 Gy; a 1 g silicon die absorbs 0.0158 J. The same fluence at 10 MeV delivers 5542 rad(Si) because the slower protons lose energy faster. For a spectrum, the dose is the integral of the differential fluence times the stopping power at each energy.

### 5.4.3 LET and deposited charge

**Linear energy transfer (LET)** is the energy a particle deposits by ionisation per unit path, expressed per unit areal density: MeV cm²/mg is the usual unit, numerically the electronic stopping power in MeV cm²/g divided by 1000. For single-event effects the quantity that matters is the charge an ion liberates along its track in a sensitive volume. In silicon an electron–hole pair costs on average 3.6 eV, and silicon's density is 2.329 g/cm³, so

$$\frac{dQ}{dx} = \frac{\mathrm{LET}\times 10^3 \times \rho \times 10^{-4}\,\mathrm{cm/\mu m}}{3.6\times10^{-6}\,\mathrm{MeV}}\times e$$

which gives 0.01037 pC/µm for every MeV cm²/mg. An ion with an LET of 40 MeV cm²/mg (an iron nucleus near the peak of its LET) liberates 0.415 pC per micrometre of silicon. The same conversion, written as deposited energy per collected charge, is 22.47 MeV/pC, which reproduces the 22.5 MeV/pC used in equation 15 of ECSS-E-HB-10-12 to relate critical charge to critical energy. The two routes agree to 0.1 per cent, the difference being rounding in the handbook.

LET is not a constant along a track. A proton's LET in silicon peaks at 0.549 MeV cm²/mg near 55 keV and an alpha particle's at 1.417 MeV cm²/mg near 0.5 MeV; at the energies with which trapped protons reach a part behind 2.5 mm of aluminium, a proton's LET is of order 0.01 MeV cm²/mg. Protons upset memory cells mainly through nuclear reactions (Section 5.3), heavy ions through direct ionisation.

*[Source: ECSS-E-HB-10-12 eq. 15 and section 8.2.4; NIST-STAR; conversion computed in `analysis/ch05_range_energy.py`, NUMBERS_ch05 5-14 and 5-15]*

### 5.4.4 NIEL and displacement damage dose

A small fraction of a particle's energy loss goes into moving whole atoms. If the recoil energy exceeds the displacement threshold (about 21 eV for silicon in the tables used here), the atom leaves its lattice site, creating a vacancy and an interstitial that later rearrange into stable defects. The rate of energy loss to such displacements, per unit areal density, is the **non-ionising energy loss (NIEL)**, in MeV cm²/g. It is three to four orders of magnitude smaller than the ionising stopping power: a 10 MeV proton in silicon has a NIEL of 0.00962 MeV cm²/g in the worst-case column of ECSS-E-HB-10-12 Table 9, against an electronic stopping power of 34.6 MeV cm²/g.

The product of NIEL and fluence, integrated over the spectrum, is the **total non-ionising dose (TNID)** or **displacement damage dose (DDD)**. ECSS-E-ST-10-12 clause 8.2 allows it to be expressed in Gy or rad of the target material but recommends MeV/g, precisely to avoid confusing it with ionising dose. The alternative expression, also in clause 8.2, is a displacement-damage-equivalent fluence of a reference particle, typically 10 MeV protons or 1 MeV electrons, obtained by dividing the DDD by the NIEL of the reference particle. Chapter 8 develops both for EOSAT-1's solar cells and imager detector.

### 5.4.5 Which interaction drives which effect

Table 5.2 summarises how the interactions of this chapter map onto the three classes of radiation effect in Part II.

**Table 5.2** — Interactions, the quantity that measures them and the effect they cause, with EOSAT-1 orders of magnitude.

| Interaction | Measured by | Effect | Dominant particles for EOSAT-1 | Chapter |
|---|---|---|---|---|
| Ionisation and excitation, integrated over a mission | Absorbed dose, rad(Si) | Total ionising dose: charge trapped in oxides, threshold shifts, leakage | Trapped electrons and solar protons behind thin walls; trapped and solar protons behind thick walls | 6 |
| Ionisation by a single particle in a small volume | LET, MeV cm²/mg; charge, pC/µm | Single-event effects: upset, latch-up, transients | Galactic and solar heavy ions (direct); protons (through nuclear reactions) | 7 |
| Atomic displacements | NIEL, MeV cm²/g; DDD, MeV/g | Displacement damage: minority-carrier lifetime, dark current, charge-transfer loss, solar-cell power | Protons, trapped and solar; electrons for solar cells | 8 |
| Bremsstrahlung from electrons | Photon dose | Residual TID behind thick or high-Z shields | Trapped electrons | 6 |

*[Source: ECSS-E-ST-10-12 Table 6-1 and clauses 7–9; quantities from NUMBERS_ch05]*

## 5.5 The range–energy method for shielding

The CSDA range table converts directly into a shielding calculation. A particle of energy $E$ crossing a path of areal density $x$ emerges with residual energy $E'$ given by

$$R(E') = R(E) - x$$

and is stopped if $R(E) \le x$. The shield's threshold energy and the residual energy of a transmitted particle follow at once. The **threshold energy** for a shield is the energy whose range equals the shield: $E_{th} = R^{-1}(x)$. The **residual energy** of any particle above threshold is $E' = R^{-1}(R(E) - x)$. Because the range table is smooth and monotonic, both are found by log–log interpolation, which is what `Table.energy()` and `Table.residual()` do in `analysis/ch05_range_energy.py`.

The method extends to a whole spectrum: each part of the differential fluence at energy $E$ appears behind the shield at $E'$, carrying the same number of particles, and the dose in a sample behind the shield is

$$D(x) = 1.602\times10^{-8}\int_{E_{th}(x)}^{\infty}\frac{d\Phi}{dE}(E)\, S_{Si}\big(E'(E,x)\big)\, dE$$

for a point at the centre of a uniform spherical shield, where every direction sees the same $x$. This is the solid-sphere dose–depth curve of Chapter 6. Other geometries follow by averaging over directions: for a point behind a semi-infinite slab, a particle arriving at polar angle $\theta$ crosses $x/\cos\theta$.

The method makes three simplifications, each of which has a known direction:

1. **Straight-ahead transport.** Particles keep their initial direction. For protons the detour factor is close to 1 and the error is small; for electrons it overstates penetration (Section 5.2.3), so electron doses come out high.
2. **No nuclear attenuation.** Primary protons removed by nuclear reactions are counted as transmitted; the error is a few per cent and conservative for dose (Section 5.3), although the secondaries matter for single-event effects.
3. **Continuous slowing down.** Straggling is ignored; for a broad spectrum this averages out.

Because all three simplifications push the dose upwards or leave it unchanged, a range–energy calculation is a defensible first-order estimate of the kind ECSS-E-ST-10-12 clause 6.2.1.1a asks for: if the part tolerates the result, no further analysis is needed; if not, a more detailed method follows.

## 5.6 Worked example: what gets through EOSAT-1's walls

**Problem.** EOSAT-1's avionics sit behind at least 2.5 mm of aluminium-equivalent shielding `[EXTENSION X-1]`. Find (a) the minimum energy a proton and an electron need to reach the onboard computer through the thinnest wall at normal incidence; (b) the energy and LET in silicon of a 50 MeV proton after crossing the wall; (c) how both answers change for a 1 mm and a 5 mm wall. Check each result by a second route.

**Inputs.** Table 5.3 lists them.

**Table 5.3** — Inputs to the Chapter 5 worked example.

| Input | Value | Source |
|---|---|---|
| Wall thickness | 2.5 mm Al-equivalent | EOSAT1_EXTENSIONS X-1 |
| Aluminium density | 2.70 g/cm³ (NIST uses 2.699) | X-1; NIST-STAR |
| Wall areal density | 0.675 g/cm² | calculated |
| Proton and electron ranges in Al; stopping powers in Al and Si | PSTAR, ESTAR tables | NIST-STAR |

**Method.** Invert the CSDA range at the wall's areal density for the thresholds; apply $R(E') = R(E) - x$ for the residual energy; read the LET of the residual proton from the PSTAR electronic stopping power in silicon. As a second route, integrate $dE/dx = -\rho S(E)$ through the wall in 20 000 steps.

**Results.**

(a) The proton whose CSDA range in aluminium is 0.675 g/cm² has **21.9 MeV**. Starting a numerical integration of the stopping power at 21.9 MeV, the proton stops at 0.67497 g/cm², agreeing with the table inversion to 0.005 per cent. Using the projected range instead, as ECSS-E-ST-10-12 clause 6.2.3a.7 asks for sector calculations, the threshold is 21.9 MeV to three figures (detour factor 0.996). For electrons the CSDA threshold is **1.18 MeV**; because electrons scatter (Section 5.2.3), an electron of 1.18 MeV is in practice very unlikely to arrive, and electrons of somewhat higher energy are attenuated as well. The 1.18 MeV figure is therefore a lower bound on the energy needed, and treating every electron above it as transmitted is conservative.

Figure 5.3 shows the two range curves with the wall marked.

![Figure 5.3](figures/out/fig_d3_05_3_range.png)

**Figure 5.3** — CSDA range in aluminium of protons and electrons (NIST PSTAR and ESTAR), expressed in millimetres of aluminium, with EOSAT-1's 2.5 mm wall `[X-1]`: protons need 21.9 MeV and electrons 1.18 MeV to cross it at normal incidence.

*[Source: NIST-STAR; `figures/scripts/fig_d3_05_3_range.py`]*

(b) A 50 MeV proton has a CSDA range of 2.928 g/cm²; after the wall, the remaining range is 2.253 g/cm², which corresponds to **43.16 MeV**. The step integration gives 43.157 MeV. Its LET in silicon rises from 0.00985 MeV cm²/mg at 50 MeV to **0.0110 MeV cm²/mg** behind the wall, an increase of 12 per cent that follows the $1/\beta^2$ dependence.

(c) Table 5.4 gives the thresholds for three wall thicknesses.

**Table 5.4** — Threshold energies for normal incidence through aluminium walls (CSDA, NIST tables).

| Wall (mm Al) | Areal density (g/cm²) | Proton threshold (MeV) | Electron threshold (MeV) |
|---|---|---|---|
| 1.0 | 0.270 | 13.0 | 0.57 |
| 2.5 | 0.675 | 21.9 | 1.18 |
| 5.0 | 1.350 | 32.4 | 2.19 |

*[Source: NIST-STAR; `analysis/ch05_range_energy.py`, NUMBERS_ch05 5-8, 5-9]*

**Sanity checks.** Range scales roughly as $E^{1.75}$ for protons: doubling the wall from 2.5 to 5 mm should raise the threshold by about $2^{1/1.75} = 1.49$; the table gives 32.4/21.9 = 1.48. The electron thresholds near 1–2 MeV scale almost linearly with thickness, as expected on the minimum-ionising plateau where the stopping power is nearly constant: 2.19/1.18 = 1.86 for a doubling. The residual energy of the 50 MeV proton agrees by two independent routes to 0.003 MeV.

**Reading the result.** Doubling the wall from 2.5 to 5 mm removes protons between 21.9 and 32.4 MeV and electrons between 1.18 and 2.19 MeV. The trapped proton spectrum at 513 km is hard: in the AP-8 MIN orbit average of Chapter 6, 18.4 protons cm⁻² s⁻¹ exceed 30 MeV out of 25.1 above 10 MeV, so extra aluminium buys little against protons. The trapped electron spectrum is soft: 2470 electrons cm⁻² s⁻¹ exceed 1 MeV but only 461 exceed 2 MeV. Extra aluminium buys a great deal against electrons. This asymmetry, visible already in two range tables, is the main lesson of Chapter 6's dose–depth curve.

## 5.7 Verification

Every calculation in this chapter rests on the NIST stopping-power and range tables, and each one was checked by an independent route (NUMBERS_ch05):

- **Formula against table.** The uncorrected Bethe formula reproduces PSTAR to 0.2 per cent at 100 MeV and 1.7 per cent at 10 MeV in aluminium and silicon (Table 5.1). The residual difference has the size and sign of the omitted shell correction.
- **Inversion against integration.** Threshold and residual energies from range-table inversion agree with direct numerical integration of the stopping power to better than 0.01 MeV.
- **Unit conversion against a published constant.** The LET-to-charge conversion reproduces the 22.5 MeV/pC of ECSS-E-HB-10-12 to 0.1 per cent.
- **Dimensional check of the dose formula.** 1.602 × 10⁻⁸ rad per (cm⁻² × MeV cm²/g) follows from 1 MeV = 1.602 × 10⁻¹³ J and 1 rad = 0.01 J/kg; the 50 MeV example (1579 rad for 10¹⁰ cm⁻²) can be checked on a calculator.

A tool that implements the range–energy method, such as the planned `tools/radenv` package of the C2O tool map (T10, still to be built), should carry these four checks as unit tests; the NIST tables themselves are the benchmark. Until the tool exists, `analysis/ch05_range_energy.py` provides the functions used by Chapters 6 to 8.

## 5.8 Summary

Charged particles lose energy mainly by ionising the material they cross. For protons and heavier ions the Bethe formula describes the loss well above a few MeV; it scales as $z^2/\beta^2$, so slow and highly charged particles ionise densely, and its weak material dependence justifies aluminium-equivalent shielding. Integrating the stopping power gives the CSDA range, and the range–energy relation $R(E') = R(E) - x$ is the basis of every simple shielding calculation. Electrons share the ionisation physics but scatter strongly and radiate bremsstrahlung, so straight-ahead CSDA calculations overstate their penetration and must be read as upper bounds. Nuclear reactions slightly attenuate a proton beam and, more importantly, give protons a route to single-event upsets that direct ionisation does not.

Radiation effects are specified through four quantities: fluence, absorbed dose (rad(Si)), LET (MeV cm²/mg, 0.01037 pC/µm per unit in silicon) and NIEL (MeV cm²/g), whose integral with fluence is the displacement damage dose in MeV/g. EOSAT-1's 2.5 mm wall stops protons below 21.9 MeV and electrons below 1.18 MeV at normal incidence; a 50 MeV proton crosses it with 43.16 MeV. The hard trapped-proton spectrum and the soft trapped-electron spectrum respond very differently to extra aluminium, which Chapter 6 quantifies.

## Problems

**5.1** Evaluate the Bethe formula without corrections for protons of 10 MeV and 100 MeV in aluminium (Z/A = 0.4818, I = 166 eV) and compare with the PSTAR electronic stopping powers of 33.75 and 5.676 MeV cm²/g. Explain the sign and size of the difference at 10 MeV.

**5.2** Using the NIST tables, find the minimum proton and electron energies (CSDA, normal incidence) that cross 1, 2.5 and 5 mm of aluminium. By what factor does the proton threshold rise for each doubling of thickness, and why does it not double?

**5.3** A silicon die of mass 1 g is exposed to 10¹⁰ protons/cm² at 50 MeV, with the die thin enough that the protons lose little energy in it. Compute the absorbed dose in rad(Si) and Gy(Si) and the energy absorbed in joules. Repeat for 10 MeV protons.

**5.4** From the ASTAR table, find the maximum LET of an alpha particle in silicon and the energy at which it occurs. Compare with the maximum LET of a proton. Could an alpha particle at its Bragg peak upset a memory cell whose threshold LET is 0.5 MeV cm²/mg?

**5.5** Convert an LET of 40 MeV cm²/mg in silicon into charge per micrometre (pC/µm). If a sensitive volume is 2 µm deep, what charge does such an ion deposit at normal incidence?

**5.6** A designer proposes replacing 1 g/cm² of aluminium spot shielding by 1 g/cm² of tungsten. Using the NIST CSDA ranges, compare the proton and electron energies each stops, and the electron radiation yields at 2 MeV. Explain why high-Z spot shielding helps less against protons than against electrons, and what the CSDA comparison misses for electrons.

**5.7** A 30 MeV and a 100 MeV proton each cross EOSAT-1's 2.5 mm wall at normal incidence. Find the residual energy and the LET in silicon of each.

**5.8** From the ESTAR tables, find the critical energy at which radiative and collision stopping powers are equal in aluminium and in tungsten. Why is bremsstrahlung a minor contributor to EOSAT-1's dose behind 2.5 mm of aluminium, yet the dominant contributor behind a very thick shield in a geostationary orbit?

## Answers

**5.1** 34.28 and 5.687 MeV cm²/g; +1.6 % and +0.19 %. The bare formula omits the shell correction, which reduces the stopping power when the proton is not much faster than inner-shell electrons; it matters at 10 MeV and is negligible at 100 MeV.

**5.2** Protons 13.0, 21.9, 32.4 MeV; electrons 0.57, 1.18, 2.19 MeV. Ratios for protons 1.68 (1 → 2.5 mm, a factor 2.5 in thickness) and 1.48 (2.5 → 5 mm): range grows roughly as E^1.75, so energy grows roughly as thickness^0.57.

**5.3** 1579 rad(Si) = 15.8 Gy(Si); 0.0158 J. At 10 MeV: 5542 rad(Si) = 55.4 Gy(Si); 0.0554 J.

**5.4** 1.417 MeV cm²/mg at 0.5 MeV, against 0.549 MeV cm²/mg for a proton at 55 keV. Yes: 1.417 exceeds the 0.5 MeV cm²/mg threshold (ignoring track length and angle).

**5.5** 0.415 pC/µm; 0.83 pC in 2 µm.

**5.6** Protons: Al stops up to 27.3 MeV, W up to 19.3 MeV. Electrons by CSDA: Al 1.66 MeV, W 1.26 MeV. Radiation yield at 2 MeV: Al 1.45 %, W 9.86 %. Per unit areal density W has lower Z/A, so it stops protons less well; for electrons the CSDA comparison ignores scattering and backscatter, which shorten real penetration in W, but W converts more energy to bremsstrahlung that then needs its own shielding.

**5.7** 30 MeV: 18.6 MeV, 0.0214 MeV cm²/mg. 100 MeV: 96.1 MeV, 0.00601 MeV cm²/mg.

**5.8** 50.8 MeV in Al, 10.6 MeV in W. Trapped electrons at 513 km rarely exceed 5 MeV, where the Al radiation yield is under 4 %, and trapped and solar protons deposit far more dose behind 2.5 mm; in geostationary orbit the dose is electron-dominated and, behind enough shielding to stop all primary electrons, only the bremsstrahlung remains.
