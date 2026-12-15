# Chapter 11 — Vacuum, Outgassing and Contamination

> **Recommended background.** Chapter 10 (the neutral atmosphere and ultraviolet exposure). Open references used throughout: ECSS-Q-ST-70-02C, *Thermal vacuum outgassing test for the screening of space materials*; ECSS-Q-ST-70-71C Rev.1, *Materials, processes and their data selection*; the NASA Goddard Outgassing Database and its user guide; ECSS-E-ST-10-04 for the induced environment. The ASTM E595 test method that the Goddard database uses is a closed standard and is named here as further reading only. P1, *Optical Payloads*, carries the radiometric budget that the contamination allocation of this chapter must fit.

The vacuum of orbit does little to metals and glass, but it draws volatile material out of everything else. Adhesives, potting compounds, conformal coatings, cable insulation, circuit-board laminates, lubricants and paints all hold absorbed water, solvents, unreacted monomers and low-molecular-weight fractions that diffuse out once the surrounding pressure drops. Most of that gas leaves the spacecraft. Some of it lands on other surfaces, and the molecules that land on a cold surface stay there. An imager whose focal plane is cooled below the rest of the spacecraft is a cold trap with a lens in front of it, and a film a few tens of nanometres thick on its window can absorb several per cent of the blue light that ocean-colour science depends on.

This chapter covers the vacuum effects a CubeSat designer meets (sublimation, cold welding and, above all, outgassing), the kinetics of outgassing and the screening test that controls it, the use of the outgassing database, and the transport of molecules from sources to sensitive surfaces. It then builds a molecular-contamination budget for the EOSAT-1 imager, whose cooled focal-plane window and 443 nm blue band make it the spacecraft's most contamination-sensitive item, and uses it to choose between bake-out, on-orbit decontamination and material selection.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain outgassing kinetics and read TML, RML, CVCM and WVR from screening data.
2. Select materials from the Goddard outgassing database against the ECSS-Q-ST-70-02 and NASA screening limits.
3. Build a molecular-contamination budget for an optical instrument with a cold focal plane, and state how sensitive it is to its assumptions.
4. Plan bake-out, venting and on-orbit decontamination to meet the budget.

---

## 11.1 Vacuum effects

### 11.1.1 How empty is the vacuum

At EOSAT-1's altitude the total neutral number density at F10.7 = 140 is about 2.5 × 10¹³ m⁻³ (NRLMSIS 2.1, Chapter 10). With a molecular collision diameter of about 0.3 nm the mean free path,

$$\lambda = \frac{1}{\sqrt{2}\,n\,\pi d^2}$$

is about 100 km. A molecule leaving a spacecraft surface therefore travels in a straight line until it hits another surface or escapes, and collisions with the ambient gas play almost no part in contamination transport inside or near a small spacecraft. This free-molecular regime makes contamination a problem of geometry: which surfaces can see which sources, and how long a molecule stays when it arrives.

The pressure inside a spacecraft is set by outgassing and by the size of the vents; the ambient atmosphere outside is far thinner. In the first days after launch the interior of a closed box can stay well above ambient pressure, which matters for high-voltage equipment (Paschen breakdown, Chapter 9) and for the rate at which the contaminants inside reach the outside.

### 11.1.2 Sublimation and evaporation

Every material has a vapour pressure. For structural metals and glasses at spacecraft temperatures it is negligibly small. A few materials evaporate at a useful rate: cadmium and zinc platings, which can sublime and redeposit as conductive films, and some lubricants and plasticisers. Material lists for flight hardware exclude cadmium and zinc platings for that reason, and ECSS-Q-ST-70-71 is the standard under which such material data and restrictions are selected [ECSS-Q-ST-70-71].

### 11.1.3 Cold welding

On the ground every metal surface carries an oxide film and adsorbed gas. In vacuum, two clean metal surfaces in contact under load or sliding can lose these films and bond. Cold welding threatens mechanisms that must release or move after a long period of contact: hold-down and release mechanisms, hinges, latches and the contacts of separation switches. EOSAT-1's two deployable wings, released by burn wire and deployed by springs 30 s after command (`subsystems/eps.yaml`), are the obvious case. The mitigations are dissimilar or coated mating surfaces, dry lubricants and deployment testing in thermal vacuum after a representative dwell; S1, *Spacecraft Structures and Mechanisms*, and V1, *Assembly, Integration and Test*, carry them.

### 11.1.4 Outgassing

Outgassing is the release of gas from a material in vacuum. Three populations contribute, with very different behaviour:

1. **Surface-adsorbed gas**, mostly water, which leaves within hours to days.
2. **Absorbed water** in the bulk of polymers and composites, which diffuses out over days to months and can be regained in air.
3. **Organic volatiles**: solvents, unreacted monomers, plasticisers, low-molecular-weight fractions of silicones and hydrocarbons. These diffuse out over months to years, and their heavier fractions condense on cool surfaces.

Water matters mostly because it freezes on cold surfaces and because it is the bulk of the early mass loss. Organic condensables matter because they stay on optical surfaces at normal temperatures, darken under ultraviolet and are hard to remove.

---

## 11.2 Outgassing kinetics and screening tests

### 11.2.1 Kinetics

Outgassing from the bulk is controlled by diffusion. For a slab, the early release goes as the square root of time and the late release decays exponentially with a time constant proportional to the square of the thickness divided by the diffusion coefficient. Engineering contamination models usually represent each species by a first-order law,

$$\frac{dm_c}{dt} = -\frac{m_c}{\tau_s(T)}$$

so that the remaining outgassable mass decays as $m_c(t) = m_{c0}\,e^{-t/\tau_s}$, with $m_{c0}$ the initial reservoir and $\tau_s$ a time constant. The diffusion coefficient, and hence $1/\tau_s$, follows an Arrhenius law,

$$\tau_s(T) = \tau_s(T_{ref})\,\exp\!\left[\frac{E_a}{R}\left(\frac{1}{T} - \frac{1}{T_{ref}}\right)\right]$$

with activation energy $E_a$. This temperature dependence is the basis of bake-out: heating a part shortens its time constant, so a few days in a warm vacuum oven removes what would otherwise come out over years in orbit.

The dimensions check: $\tau_s$ is a time, the exponent is dimensionless when $E_a$ is in J/mol and $RT$ in J/mol, and the release rate has units of mass per time.

For the EOSAT-1 budget this chapter takes $E_a$ = 80 kJ/mol and a time constant of 8 hours at 125 °C, both assumptions chosen to represent a typical organic condensable; at 125 °C a 24-hour exposure then extracts 95 % of the reservoir, which is the purpose of the screening test below. The same parameters give time constants of 174 hours at 80 °C, 893 hours at 60 °C, 5 650 hours at 40 °C and 13.2 years at the +12 °C of the imager structure. Over the two-year mission a source at +12 °C releases only 14.1 % of its condensable reservoir, at a nearly constant rate, so the imager structure is a slow and steady source for the whole mission and whatever reaches a cold trap accumulates there.

### 11.2.2 The screening test

The thermal vacuum outgassing screening test heats a small sample of the material in vacuum and collects what comes off on a cooled plate. The NASA Goddard database describes its conditions: the sample is heated to 125 °C for 24 hours, and a chromium-plated collector 12.7 mm from the exit port is held at 25 °C [GSFC-OUTGAS]. ECSS-Q-ST-70-02 specifies the equivalent European test [ECSS-Q-ST-70-02]. Four quantities come out of it:

- **TML**, total mass loss: the sample's mass loss as a percentage of its initial mass.
- **CVCM**, collected volatile condensable material: the mass gained by the collector as a percentage of the sample's initial mass.
- **WVR**, water vapour regained: the mass the sample takes back after 24 hours in air at 25 °C, an optional measurement.
- **RML**, recovered mass loss: TML minus WVR, the mass loss excluding the water that a material will regain on the ground anyway. ECSS uses RML in place of TML for the mass-loss criterion.

The screening limits used throughout the industry are TML (or RML) ≤ 1.0 % and CVCM ≤ 0.10 %. The Goddard database lists materials meeting a maximum TML of 1.0 % and a maximum CVCM of 0.10 % in its low-outgassing section [GSFC-OUTGAS]. The ECSS screening test applies the same pair of limits with RML in place of TML.

*[Source: GSFC-OUTGAS user guide; ECSS-Q-ST-70-02.]*

The screening limits are a filter. They exclude grossly outgassing materials; they do not show that a material is acceptable next to a cold optic. A material at exactly 0.10 % CVCM still carries a condensable reservoir of a milligram per gram, and an imager compartment with a hundred grams of such material holds a hundred milligrams of potential contaminant, enough in principle to coat about ten square metres with a 10 nm film. The budget of §11.7 shows what fraction actually arrives.

### 11.2.3 Reading the numbers

A material with high TML and low CVCM loses mostly water or light volatiles that do not condense at 25 °C; it may be acceptable near optics at room temperature but will deposit ice on a very cold surface. A material with low TML and CVCM near the limit loses little mass, but what it loses condenses; it is the more dangerous of the two near a cold optic. WVR tells how much of the TML is water. A material that passes RML but fails TML (because most of its loss is water) passes ECSS screening and fails the NASA listing criterion; Problem 11.1 has one.

---

## 11.3 Using the outgassing database

The Goddard Outgassing Database holds TML, CVCM and WVR for many thousands of materials, by trade name, manufacturer and cure condition, accumulated over decades of testing [GSFC-OUTGAS]. Its user guide makes three warnings that every user should repeat in their materials list. The data were collected over many years and some materials will have changed. The data guide selection with a fair degree of confidence but are not a guarantee, because manufacturing changes can produce different results for nominally identical materials; for critical applications each lot should be tested. And the cure conditions matter: an adhesive tested after a high-temperature cure can outgas far more if cured at room temperature.

A practical selection procedure for a CubeSat:

1. List every non-metallic material in the spacecraft with its mass, location and temperature: adhesives, potting, conformal coatings, laminates, cable insulation, connectors, tapes, paints, lubricants, labels.
2. Look up each in the database for the exact product and cure. Record TML, CVCM, WVR and the test reference.
3. Reject materials that fail the screening limits unless no alternative exists, in which case raise a request for deviation with a mitigation (bake-out, enclosure, relocation).
4. For materials inside or near the optical path or the cold focal plane, apply the contamination budget as well as the screening limit: what matters there is mass times CVCM times the fraction that can reach the cold surface.
5. Identify the materials that dominate the condensable reservoir (usually a few adhesives and coatings) and target them for substitution or bake-out.

ECSS-Q-ST-70-71 frames this as the materials and processes selection and data activity, and requires the evidence to be recorded [ECSS-Q-ST-70-71].

---

## 11.4 Molecular and particulate contamination

### 11.4.1 Molecular transport

In the free-molecular regime, a molecule leaving a source surface travels until it hits another surface. Where outgassed material ends up depends on line of sight, re-emission and return flux.

**Line of sight.** The fraction of molecules leaving a diffuse source that strike a target directly is the radiation view factor from source to target, because diffuse emission of molecules follows the same cosine law as diffuse emission of radiation. The thermal model's view factors therefore double as contamination transport factors.

**Re-emission.** A molecule hitting a warm surface stays for a residence time and then leaves again in a random direction. Warm walls act as diffuse re-emitters, and after enough bounces molecules end up on the surfaces where they stay longest: the coldest ones in view.

**Return flux.** Outside the spacecraft, outgassed molecules can collide with ambient atoms and be scattered back, and molecules ionised by sunlight can be drawn back to a charged surface. At 500 km the return flux is a small effect for a CubeSat; ECSS-E-ST-10-04 treats contamination as part of the induced environment [ECSS-E-ST-10-04].

### 11.4.2 Residence time

The time a molecule stays adsorbed on a surface at temperature $T$ follows the Frenkel relation,

$$\tau_r = \tau_0\,\exp\!\left(\frac{E_d}{RT}\right)$$

with $\tau_0$ about 10⁻¹³ s (a lattice vibration period) and $E_d$ the desorption energy of the species on that surface. Because the temperature sits in an exponent, a modest temperature difference makes a large difference to residence time. For a species with $E_d$ = 100 kJ/mol the residence time is 2.4 days at +12 °C, 198 days at −15 °C and 24 minutes at +50 °C. The −15 °C focal-plane window holds such a molecule 82 times longer than the +12 °C imager structure around it. Figure 11.1 plots the residence time against temperature.

![Figure 11.1](figures/out/fig_d3_11_1_residence.png)

**Figure 11.1** — Residence time of an adsorbed molecule against surface temperature for desorption energies of 60, 80 and 100 kJ/mol ($\tau_0$ = 10⁻¹³ s), with the EOSAT-1 focal-plane setpoint (−15 °C), the imager structure (+12 °C) and the decontamination temperature (+50 °C) marked, and reference lines at one orbit, one day and two years.

*[Source: computed, `figures/scripts/fig_d3_11_1_residence.py` from `analysis/ch11_contamination.py`.]*

Figure 11.1 explains why the coldest surface collects most. Light species with $E_d$ around 60 kJ/mol leave every surface in under a second and never accumulate. Heavy species with $E_d$ around 100 kJ/mol stay for months on the focal-plane window, days on the warmer structure and minutes at +50 °C. The window is the place in the imager where molecules arrive and do not leave, and the warm walls hand their deposit on to it. The same figure shows why heating the window clears it: at +50 °C even the 100 kJ/mol species leaves within hours.

### 11.4.3 Particulate contamination

Particles (fibres, paint flakes, dust from integration, debris from mechanism wear and release devices) block light and scatter it. They arrive mostly before launch and during launch, when vibration and depressurisation shake loose whatever the cleanroom did not remove, and from release events in orbit. Particulate control is a matter of cleanroom practice, covers over optics until late in integration, purges, and inspection; this chapter treats the molecular budget, which is the one a cold focal plane makes critical.

---

## 11.5 Contamination of optics and cold surfaces

### 11.5.1 From deposit to transmission loss

A molecular film of thickness $d$ on a transmitting window absorbs light by an amount set by its absorption coefficient $\alpha_\lambda$:

$$T_\lambda = \exp(-\alpha_\lambda\,d)$$

Organic contaminant films absorb most strongly in the ultraviolet and blue, and their absorption grows when solar ultraviolet photopolymerises them, which fixes them more firmly to the surface as well. A deposit therefore costs most in the shortest band. EOSAT-1's bands are 443, 560, 665 and 865 nm (`mission.yaml`); the 443 nm band is the chlorophyll-a channel and the primary science band (`manual/06_payload.md`), and it is the first to suffer.

The absorption coefficient of a real contaminant film at 443 nm depends on its chemistry and its ultraviolet history and must come from measurement on the materials in question. This chapter takes $\alpha_{443}$ = 1 × 10⁴ cm⁻¹ as an assumption, a value that makes the arithmetic transparent: a 10 nm film absorbs 0.995 % of the light at 443 nm, and the loss scales almost linearly with thickness for thin films. A film density of 1 g/cm³ converts mass per area to thickness, so 1 µg/cm² is 10 nm.

### 11.5.2 The cold focal plane

EOSAT-1's imager has a cooled focal-plane array (FPA). The cooler, drawing 15 W (`subsystems/eps.yaml`), holds the FPA at a commandable setpoint between −20 and 0 °C with a default of −15 °C (`subsystems/tcs.yaml fpa_envelope`), while the imager structure sits near +12 °C. The window in front of the detector is assumed here to be at the FPA temperature. The imager is a thermal island on low-conductance mounts with its own nadir radiator (`subsystems/tcs.yaml`), so its organic materials see the cold window through the optical cavity.

The configuration already provides a decontamination function: the command `TCS_DECONTAMINATION_START` heats the FPA to a target temperature, typically +50 °C, and telemetry flag 0x0418 shows it running (`manual/09_command_reference.md`, `manual/03_tcs.md`). The TCS manual notes that a bake-out at +50 °C deliberately breaches the FPA's red-high limit. What the configuration does not say is how long a decontamination must last or how often it must run. The budget below supplies both.

---

## 11.6 Bake-out, venting and cleanliness plans

### 11.6.1 Bake-out

Bake-out removes the outgassable reservoir before launch by heating hardware in vacuum, accelerating the kinetics of §11.2.1. It happens at two levels.

**Parts and materials level.** Adhesive-bonded assemblies, harnesses, boards and coated parts are baked in a vacuum oven at as high a temperature as they tolerate, often near the screening test temperature. Because the time constant falls steeply with temperature, this is where most of the reservoir can be removed. With the assumed kinetics, 24 hours at 125 °C leaves 5.0 % of the condensable reservoir. A bought unit cannot be baked at 125 °C: a battery pack is typically limited to about +45 °C on charge and many boards to +85 °C, so the unit is baked at the vendor's stated limit for a correspondingly longer time, or at the bake-out condition the launch provider specifies (one NASA launch-services requirement gives at least 70 °C for 3 hours, or 60 °C for 6 hours where 70 °C cannot be reached [LSP-REQ-317]). The team also has no materials list for such a unit; the vendor's outgassing statement, with its test standard and limits, stands in for one and is filed with the unit's dossier (D4, Chapter 12).

**Assembled unit or spacecraft level.** The integrated payload or spacecraft is baked in thermal vacuum at the highest temperature its most sensitive part allows, typically 40–60 °C, with a temperature-controlled quartz-crystal microbalance (TQCM) measuring the outgassing rate until it falls below a criterion. At these temperatures the time constant is long. With the assumed kinetics, 72 hours at 60 °C removes 7.7 % of the reservoir and 72 hours at 40 °C removes 1.3 %; removing 90 % would take 2 056 hours at 60 °C and 13 000 hours at 40 °C. Each 20 K of bake temperature between 40 and 60 °C is worth a factor of 6.3 in time.

A system-level bake therefore verifies cleanliness and removes surface water and light volatiles, but cannot by itself empty the reservoir of heavy condensables that a materials-level bake can. The TQCM measurement, read against the budget, is the evidence that the reservoir is small enough.

### 11.6.2 Venting

Vents let outgassed material leave enclosures. A vent path should point away from optics, radiators and the cold focal plane, and towards the wake if possible. For an imager, the optical cavity should vent through a path that does not cross the window, and the electronics enclosures should vent away from the aperture. Vent openings must also stay below the Debye length (NASA-STD-4005A, Chapter 9) where high voltage is present.

### 11.6.3 Operations

Operations complement the hardware.

**Delay cooling.** In the first weeks after launch the spacecraft releases most of its water. A cold focal plane switched on during that time collects water ice. Keeping the FPA warm, cooler off, through the early commissioning weeks, and running a decontamination before the first science acquisition, avoids it. This is a recommendation to O1's commissioning sequence.

**Decontaminate periodically.** On-orbit heating of the FPA drives off the accumulated film. Its duration must exceed several residence times of the heaviest species at the decontamination temperature, and its period must keep the peak deposit between decontaminations inside the allocation.

### 11.6.4 Cleanliness requirement

A cleanliness requirement states the allocation at the sensitive surface, the verification method, and the budget that flows down to materials and processes. For EOSAT-1 it follows from §11.7.

---

## 11.7 Worked example: EOSAT-1 imager contamination budget

**Purpose.** Determine the molecular deposit on the EOSAT-1 FPA window over the two-year mission for three contamination-control plans, compare each with a transmission-loss allocation at 443 nm, and set the bake-out and decontamination requirements.

### 11.7.1 Allocation

The configuration defines no contamination allocation; `[EXTENSION X-8]` reserves one. This chapter proposes a value: **at most 1 % transmission loss at 443 nm at the FPA window from molecular contamination over the two-year phase**, which with the assumed film absorption is a maximum deposit of 10 nm (1.0 µg/cm²). The 1 % is a share of the 443 nm radiometric budget, which P1 owns and must confirm. The value and its reasoning are recorded in `analysis/EXTENSIONS_ch11.md`.

### 11.7.2 Inputs

Table 11.1 lists the inputs; the contamination-source values are assumptions until the imager materials list exists.

**Table 11.1** — Inputs to the EOSAT-1 imager contamination budget.

| Input | Value | Basis |
|---|---|---|
| Science band most sensitive to films | 443 nm | `mission.yaml payload.bands`; `manual/06_payload.md` |
| FPA (window) temperature | −15 °C default; −20 °C commandable minimum | `subsystems/tcs.yaml` `fpa_cooler_target_c`, `fpa_envelope` |
| Imager structure temperature | +12 °C | `subsystems/tcs.yaml` payload node |
| Decontamination temperature | +50 °C | `manual/09_command_reference.md` `TCS_DECONTAMINATION_START` |
| Organic mass in the imager compartment | 100 g | Assumption |
| Condensable fraction | 0.10 % (screening limit) | ECSS-Q-ST-70-02, GSFC-OUTGAS |
| Source kinetics | $\tau_s$ = 8 h at 125 °C, $E_a$ = 80 kJ/mol | Assumption |
| Desorption energy | 100 kJ/mol (90–110 sensitivity) | Assumption |
| Fraction of released condensables reaching the window | 1 × 10⁻³ | Assumption |
| Window area | 6 cm² | Assumption |
| Film density, absorption at 443 nm | 1 g/cm³, 1 × 10⁴ cm⁻¹ | Assumption |

The assumed values are placeholders that a real project replaces with its materials list (mass and CVCM of each item), a view-factor calculation from the thermal model, and measured film absorption. The point of the budget is its structure and sensitivity.

### 11.7.3 Method

The window deposit $D$ (mass per area) obeys

$$\frac{dD}{dt} = \frac{f_w}{A_w}\,\frac{m_c(t)}{\tau_s(T_s)} - \frac{D}{\tau_r(T_w)}$$

where the first term is the arrival rate from the decaying source and the second the re-evaporation. The script `analysis/ch11_contamination.py` integrates it over two years in one-hour steps, using the exact solution of the linear equation over each step. During a decontamination the window is at +50 °C with its short residence time and is no longer the cold trap, so its arrival term is set to zero.

Plan A has no bake-out. Plan B bakes all organic parts of the imager compartment for 24 hours at 125 °C before integration, leaving 5.0 % of the condensable reservoir. Plan C has no bake-out but runs a 6-hour decontamination at +50 °C every 90 days.

### 11.7.4 Result

Table 11.2 gives the peak deposit for each plan, and Figure 11.2 shows the deposit history.

**Table 11.2** — Peak deposit and 443 nm transmission loss on the FPA window over two years.

| Desorption energy | Window | Plan A, no bake | Plan B, parts bake | Plan C, decontamination every 90 days |
|---|---|---|---|---|
| 90 kJ/mol | −15 °C | 0.06 nm, 0.006 % | 0.003 nm, < 0.001 % | 0.06 nm, 0.006 % |
| 100 kJ/mol | −15 °C | 6.0 nm, 0.60 % | 0.30 nm, 0.030 % | 2.5 nm, 0.25 % |
| 100 kJ/mol | −20 °C | 12.1 nm, 1.20 % | 0.60 nm, 0.060 % | 2.8 nm, 0.28 % |
| 105 kJ/mol | −15 °C | 19.6 nm, 1.95 % | 0.98 nm, 0.098 % | 3.2 nm, 0.32 % |
| 110 kJ/mol | −15 °C | 23.1 nm, 2.28 % | 1.15 nm, 0.115 % | 8.7 nm, 0.86 % |
| Allocation | | 10 nm, 1 % | 10 nm, 1 % | 10 nm, 1 % |

*[Source: `analysis/ch11_contamination.py`, NUMBERS_ch11 §11c.]*

![Figure 11.2](figures/out/fig_d3_11_2_deposit.png)

**Figure 11.2** — Molecular deposit on the EOSAT-1 FPA window over the two-year phase for the three plans at a desorption energy of 100 kJ/mol (solid) and for plans A and C at 110 kJ/mol (dashed), against the proposed X-8 allocation of 1 % loss at 443 nm.

*[Source: computed, `figures/scripts/fig_d3_11_2_deposit.py`.]*

The budget turns on the volatility of the condensables. For a species with $E_d$ = 90 kJ/mol the window re-emits faster than molecules arrive and nothing accumulates. At 100 kJ/mol, the baseline, Plan A reaches a quasi-steady deposit of 6.0 nm, inside the allocation by a factor of 1.67. But the same species with the window at the −20 °C commandable minimum doubles its residence time and Plan A reaches 12.1 nm, outside the allocation. The desorption energy at which Plan A just reaches the allocation at −15 °C is 101.4 kJ/mol, and for less volatile species the deposit simply grows with the released mass, 23 nm at 110 kJ/mol. Plan B, the parts bake, keeps the deposit below 1.2 nm, a tenth of the allocation, for every case. Plan C, periodic decontamination, works well up to 100 kJ/mol, where a 6-hour heat clears the window (2.8 hours clears it to a thousandth); at 110 kJ/mol the residence time at +50 °C is 16.7 hours, clearing to a thousandth would take 116 hours, and the 6-hour heat removes only part of the film each time.

### 11.7.5 Checks

1. **Limiting case, no re-evaporation.** With the window so cold that $\tau_r \to \infty$, the deposit after two years equals $f_w\,m_{c0}\,(1 - e^{-t/\tau_s})/A_w$. The closed form gives 2.349 µg/cm² and the numerical integration 2.348 µg/cm².
2. **Steady-state limit.** With a constant source, the deposit tends to arrival rate times residence time; as the source is exhausted, the deposit tends to zero. Plan A at 100 kJ/mol flattens as the arrival rate and the re-evaporation balance, as the equation predicts.
3. **Dimensions.** Arrival rate (g s⁻¹ cm⁻²) times residence time (s) gives g cm⁻², and $\alpha d$ is dimensionless.
4. **Mass balance.** The reservoir is 100 mg; at +12 °C 14.1 mg is released in two years; at most a thousandth of that, 14 µg, can reach the 6 cm² window, 2.35 µg/cm² or 23.5 nm, which bounds every case in Table 11.2.

### 11.7.6 Design-review finding

**D3-DR-09: the imager contamination budget closes only for volatile condensables unless the imager's organic parts are baked.** With no bake-out the FPA window's two-year deposit exceeds the proposed 1 % allocation at 443 nm for any condensable species with desorption energy above 101 kJ/mol at the default −15 °C setpoint, and for 100 kJ/mol species at the −20 °C commandable minimum. The configuration provides on-orbit decontamination at +50 °C but specifies neither its duration nor its period, and a 6-hour decontamination does not clear the least volatile species. Options: (a) require a parts-level vacuum bake of all organic materials in the imager compartment (Plan B), which keeps the deposit below 0.12 % in every case analysed, verified by a TQCM-monitored system-level bake; (b) rely on scheduled decontamination, with a duration of at least five days at +50 °C for the least volatile species, which costs imaging time and heater power; (c) restrict the FPA setpoint to −15 °C or warmer and select imager materials for CVCM well below the screening limit. The recommendation is (a), with decontamination kept as a contingency and run once before first light. The analysis rests on assumed source mass, transport fraction and film absorption; a project replaces them with its materials list and thermal-model view factors before closing the finding.

### 11.7.7 Requirements written from the analysis

- CON-01: Molecular contamination of the FPA window shall cause no more than 1 % transmission loss at 443 nm over the two-year phase (proposed X-8; P1 to confirm), corresponding to a deposit not exceeding 1.0 µg/cm² for the film properties assumed in the budget.
- CON-02: All non-metallic materials shall meet RML ≤ 1.0 % and CVCM ≤ 0.10 % per ECSS-Q-ST-70-02; deviations require a contamination-budget assessment. The criterion the baseline launch applies is to be confirmed against the provider's documents: the CubeSat Design Specification states its limit on total mass loss (TML ≤ 1.0 %), while the rideshare user's guide is understood to state it on recovered mass loss (RML ≤ 1.0 %, CVCM ≤ 0.1 %, ASTM E595). D4 Chapter 12 screens against both.
- CON-03: All organic materials in the imager compartment shall be vacuum baked at the highest temperature they tolerate, nominally 125 °C for 24 hours, before integration.
- CON-04: The integrated payload shall be baked in thermal vacuum with TQCM monitoring until the measured outgassing rate implies a two-year window deposit below half the CON-01 allocation.
- CON-05: The FPA cooler shall remain off until the end of the early outgassing period defined by O1, and a decontamination at +50 °C shall run before first light; thereafter decontamination shall run whenever the trended 443 nm response has fallen by 0.5 %.
- CON-06: Vents shall be oriented away from the imager aperture and radiators.

CON-05's trigger is a radiometric trend, which O1's trending function can provide from the calibration data.

---

## 11.8 Summary

In orbit the mean free path is about 100 km, so outgassed molecules travel in straight lines and contamination is a matter of geometry and surface temperature. Outgassing follows first-order, Arrhenius-type kinetics; the screening test at 125 °C for 24 hours gives TML, RML, CVCM and WVR, and the limits of 1.0 % mass loss and 0.10 % CVCM filter out the worst materials. Residence time on a surface grows exponentially as the surface cools, so the coldest surface in view collects what every warmer surface releases. EOSAT-1's FPA window at −15 °C is that surface. A contamination budget for it shows that the outcome depends strongly on the volatility of the condensables: without bake-out the deposit exceeds a 1 % loss allocation at 443 nm for heavy species, while a parts-level bake keeps it below an eighth of the allocation in every case. The chapter proposes the allocation as X-8, raises the bake-out and decontamination scheduling as a finding, and gives O1 a commissioning rule: keep the cooler off until the early outgassing is over.

---

## Problems

**11.1** Five adhesives have the following screening results (invented for this exercise). A: TML 0.85 %, CVCM 0.02 %, WVR 0.10 %. B: TML 1.20 %, CVCM 0.05 %, WVR 0.35 %. C: TML 0.45 %, CVCM 0.12 %, WVR 0.05 %. D: TML 0.30 %, CVCM 0.01 %, WVR 0.02 %. E: TML 0.95 %, CVCM 0.09 %, WVR 0.40 %. Compute RML for each and say which pass the NASA (TML, CVCM) listing criteria and which pass the ECSS (RML, CVCM) criteria. Which would you put near the cold focal plane?

**11.2** A material loses 0.30 % of its mass in the first 24 hours at 125 °C and 0.40 % in total. Assuming first-order kinetics, find its time constant at 125 °C.

**11.3** With the film absorption assumed in §11.5.1, what transmission loss at 443 nm does each 10 nm of deposit cause?

**11.4** With the kinetics of §11.2.1, by what factor does a bake at 60 °C shorten the time to remove a given fraction compared with 40 °C? How long would it take to remove 90 % of the reservoir at 60 °C and at 80 °C?

**11.5** For a species with $E_d$ = 100 kJ/mol, what is the ratio of its residence time on the −15 °C FPA window to that on the +12 °C imager structure? Use the answer to explain why the coldest surface collects most.

**11.6** Write the cleanliness requirement for the EOSAT-1 imager, giving the maximum window deposit in nm and in µg/cm².

**11.7** How long must the FPA be held at +50 °C to reduce a deposit to a thousandth of its initial value, for $E_d$ = 100 kJ/mol and for $E_d$ = 110 kJ/mol?

**11.8** Compute the molecular mean free path at EOSAT-1's altitude for a total density of 2.5 × 10¹³ m⁻³ and a collision diameter of 0.3 nm. What does the answer imply for contamination transport?

**Answers.** 11.1 RML: A 0.75 %, B 0.85 %, C 0.40 %, D 0.28 %, E 0.55 %. NASA criteria: A, D, E pass; B fails TML; C fails CVCM. ECSS criteria: A, B, D, E pass; C fails CVCM. D is the choice near the cold focal plane (lowest CVCM); E passes but sits near the CVCM limit. 11.2 17.3 h. 11.3 0.995 %, about 1 %. 11.4 Factor 6.3; 2 056 h at 60 °C and 401 h at 80 °C. 11.5 82. 11.6 Not more than 1 % loss at 443 nm, 10 nm or 1.0 µg/cm². 11.7 2.8 h and 116 h. 11.8 About 100 km; molecules travel in straight lines between spacecraft surfaces, so transport is governed by view factors and residence times.

*[Source: `analysis/ch11_problems.py`, NUMBERS_ch11 rows P11.1–P11.8.]*
