# Chapter 3 — Materials and processes for small-spacecraft structures

> **Recommended background.** Chapters 1 and 2 of this book; second-year materials (elastic constants, yield and ultimate strength, thermal expansion) and an introduction to composite laminates. Standards used: the CubeSat Design Specification Rev. 14.1 (materials clauses 2.1.7, 2.2.12, 2.2.13), ECSS-E-ST-32-08C Rev.1 (materials), ECSS-Q-ST-70-02C (outgassing screening), ECSS-Q-ST-70-36C (stress-corrosion cracking), ECSS-Q-ST-70-71C Rev.1 (materials and processes selection) and NASA RP-1228 (fastener design manual).

EOSAT-1's frame is aluminium for the same reason almost every CubeSat frame is aluminium: the CDS lists the alloys the rails may be made of, aluminium machines quickly and cheaply, its stiffness per unit mass equals that of steel and titanium, and its thermal expansion matches the dispenser's. That choice is only the beginning of the materials work. The temper must resist stress-corrosion cracking, the rails must be hard anodised, the fasteners must be compatible with the frame galvanically and thermally, every polymer on board must pass an outgassing screen, and the whole list must be declared and approved before the flight hardware is built. A materials error is cheap to avoid at design time and expensive afterwards, because it is usually found when the hardware already exists.

This chapter teaches how to choose and control the materials of a small-spacecraft structure. It starts with the selection indices that show which property governs a stiffness-limited or a strength-limited part, then works through aluminium alloys and their tempers, titanium and steels for fittings and fasteners, fibre composites and laminates (with the classical lamination theory a structural engineer needs), and additive manufacturing. It then explains the difference between typical properties and design allowables, the space-environment screens a material must pass, and the declared materials list that closes the process. EOSAT-1's materials are chosen and checked along the way.

All material property values in this chapter are **typical** room-temperature values for the named alloy and temper, used to teach the methods. They are not design allowables. They are recorded as assumptions in NUMBERS_ch03, and Appendix A replaces them with values from a controlled source. The FR-4 values are those of extension E-06.

## Learning objectives

By the end of this chapter, you will be able to:

1. Compare aluminium alloys, titanium, steels, FR-4, CFRP and sandwich panels by specific stiffness, specific strength, thermal expansion, conductivity, cost and manufacturability
2. Distinguish typical properties from design allowables (A- and B-basis) and explain where allowables come from
3. Apply outgassing (TML/CVCM), stress-corrosion and galvanic-compatibility screening to a materials list
4. Specify surface treatments for rails (hard anodise) and explain the risk of cold welding
5. Assess additively manufactured parts for structural use

---

## 3.1 Selection criteria for small-spacecraft structures

### 3.1.1 Stiffness-limited and strength-limited design

A structural part is either limited by stiffness (it must not deflect too much, or its natural frequency must stay above a value) or limited by strength (it must not yield or break). For each case and each geometry there is a combination of material properties, called a material index, that minimises mass. Deriving the index takes three lines, and doing so once shows why some materials win in one application and lose in another.

Take a tie of length $L$ carrying a force $F$. Its mass is $m = \rho A L$. If the tie is limited by strength, the area must satisfy $A = F/\sigma$, so $m = F L \rho / \sigma$, and the lightest tie maximises $\sigma/\rho$, the specific strength. If it is limited by stiffness (a maximum extension $\delta$), $A = F L/(E \delta)$, so $m = F L^2 \rho/(E \delta)$, and the lightest tie maximises $E/\rho$, the specific stiffness.

Bending changes the indices because the stiffness of a beam or panel depends on its thickness more strongly than its mass does. For a panel of fixed length and width whose bending stiffness $D \propto E t^3$ must reach a target, the thickness scales as $t \propto E^{-1/3}$ and the mass as $m \propto \rho t \propto \rho / E^{1/3}$. The lightest stiff panel maximises

$$M_{panel} = \frac{E^{1/3}}{\rho}$$

and the same argument for a beam of fixed proportions in bending, or a column against buckling, gives

$$M_{beam} = \frac{E^{1/2}}{\rho}$$

These indices explain the materials map of small spacecraft (Figure 3.1). Steel, titanium and aluminium alloys all have a specific stiffness of about 25 MJ/kg, so for a tie there is nothing to choose between them on stiffness. For a panel, the low-density material wins strongly, because the panel can be made thicker for a small mass penalty: aluminium scores about 1.5 on $E^{1/3}/\rho$ (in units of Pa$^{1/3}$·m³/kg), titanium about 1.1 and steel about 0.7. A CubeSat deck, side panel or bracket is a plate in bending; aluminium dominates them for that reason.

**Table 3.1** — Typical properties and material indices of candidate materials. Typical values for teaching only (see the chapter opening); FR-4 from E-06. Strength index uses yield strength, or ultimate for FR-4.

| Material | ρ (kg/m³) | E (GPa) | σ_y (MPa) | σ_u (MPa) | α (10⁻⁶/K) | k (W/m·K) | E/ρ (MJ/kg) | σ/ρ (kN·m/kg) | E^(1/3)/ρ | α/k (10⁻⁶ m/W) |
|---|---|---|---|---|---|---|---|---|---|---|
| Al 7075-T7351 | 2810 | 72.0 | 435 | 505 | 23.4 | 155 | 25.6 | 154.8 | 1.48 | 0.151 |
| Al 7075-T6 | 2810 | 71.7 | 503 | 572 | 23.4 | 130 | 25.5 | 179.0 | 1.48 | 0.180 |
| Al 6061-T6 | 2700 | 68.9 | 276 | 310 | 23.6 | 167 | 25.5 | 102.2 | 1.52 | 0.141 |
| Al 6082-T6 | 2700 | 70.0 | 260 | 310 | 23.4 | 170 | 25.9 | 96.3 | 1.53 | 0.138 |
| Al 5052-H32 | 2680 | 70.3 | 193 | 228 | 23.8 | 138 | 26.2 | 72.0 | 1.54 | 0.172 |
| Ti-6Al-4V | 4430 | 114 | 880 | 950 | 8.6 | 6.7 | 25.7 | 198.6 | 1.09 | 1.284 |
| A286 (fastener grade) | 7940 | 201 | 827 | 1103 | 16.5 | 12.7 | 25.3 | 104.2 | 0.74 | 1.299 |
| Stainless 304 | 8000 | 193 | 215 | 505 | 17.3 | 16.2 | 24.1 | 26.9 | 0.72 | 1.068 |
| FR-4 (in-plane) | 1850 | 20.0 | — | 310 | 14.0 | 0.3 | 10.8 | 167.6 | 1.47 | 46.7 |

*[Source: typical values recorded as assumptions in NUMBERS_ch03 N3.1; A286 ultimate strength of 160 ksi from NASA-RP-1228; FR-4 from E-06; indices by analysis/ch03_materials.py]*

![Figure 3.1](figures/out/fig_s1_03_1_material_chart.png)

**Figure 3.1** — Specific stiffness against specific strength for the materials of Table 3.1, with a quasi-isotropic CFRP laminate added. The metals sit on a horizontal band at about 25 MJ/kg: their strengths differ widely while their stiffness per unit mass is nearly the same.

Within the metals, the choice between alloys is a choice of strength, corrosion behaviour, machinability and cost, because their specific stiffness is the same to within a few per cent. Only a fibre composite moves off the metal band in stiffness, and it does so in the fibre direction, at the price of anisotropy, joining difficulty and a process that is harder to control.

### 3.1.2 Thermal and electrical properties as structural requirements

A spacecraft structure is also a thermal and electrical component. Its conductivity sets how well it spreads heat from a dissipating unit to a radiator, and its expansion sets how much it distorts when that heat flows. The ratio $\alpha/k$ in Table 3.1 is a thermal-distortion index: the lower it is, the less a part bends under a given heat flux, because high conductivity flattens the temperature gradient and low expansion reduces the strain the gradient produces. Aluminium alloys score about 0.15 × 10⁻⁶ m/W, titanium about 1.3, and FR-4 almost 47, so a printed circuit board warps under a hot component while an aluminium deck stays flat. Optical benches use materials with very low $\alpha/k$; EOSAT-1's imager mount, analysed for thermo-elastic pointing error in Chapter 12, uses 6061-T6, whose index is among the best of the metals in the table.

The expansion coefficient also governs every joint between dissimilar materials, through the mismatch strain of Section 3.7.4, and the match between the CubeSat's rails and the dispenser's guide rails: both are aluminium, so they expand together over the launch and early-orbit temperature range and the rail fit does not change.

Electrical conductivity matters for grounding and electrostatic discharge. An aluminium frame is the spacecraft's ground reference, and every structural part must be bonded to it; anodised surfaces are insulating, so bonding points must be masked from the anodise or prepared after it. A carbon-fibre composite conducts along its fibres but poorly through its thickness, and a glass-fibre laminate such as FR-4 is an insulator, so composite panels need dedicated grounding paths.

---

## 3.2 Aluminium alloys

### 3.2.1 2xxx, 6xxx and 7xxx alloys and tempers

Wrought aluminium alloys are classified by their main alloying element. The 2xxx series (copper) and 7xxx series (zinc, with magnesium and copper) are the high-strength, heat-treatable aerospace alloys; the 6xxx series (magnesium and silicon) are medium-strength, heat-treatable alloys with good corrosion resistance and weldability; the 5xxx series (magnesium) are non-heat-treatable alloys strengthened by cold work, with very good corrosion resistance. The CDS lists 7075, 6061, 6082, 5005 and 5052 as the alloys commonly used for CubeSat rails and structure, and asks that any other rail material be agreed with the dispenser provider [CDS-14.1, 2.2.12].

The temper designation after the alloy number describes the heat treatment. T6 is solution heat-treated and artificially aged to peak strength. T73 and T7351 are overaged: aged beyond peak strength, which costs about 10 to 15 % of the yield strength in 7075 but greatly improves resistance to stress-corrosion cracking. The suffix 51 means the plate was stress-relieved by stretching after quenching, which reduces residual stresses and so reduces the distortion of a part machined from it, a valuable property for a frame machined from thick plate. H32 on 5052 denotes strain hardening and stabilisation.

### 3.2.2 Stress-corrosion cracking and temper choice

Stress-corrosion cracking (SCC) is cracking under a sustained tensile stress in a mildly corrosive environment, at stresses well below yield. In aluminium alloys it runs along grain boundaries, and it is most severe when the stress acts in the short-transverse direction of a plate or forging, across the flattened grains. A spacecraft is exposed to humid air for months to years during integration, storage and launch campaign, and its structure carries sustained stresses from bolt preload, interference fits and residual stresses from machining, so SCC is a real failure mode on the ground even though the orbit is dry.

ECSS-Q-ST-70-36 classifies alloys and tempers by their SCC resistance and requires a justification for any use of a low-resistance material in a stressed application [ECSS-Q-ST-70-36]. 7075 in the T73-type tempers is in the high-resistance class, while 7075-T6 in the short-transverse direction is not; 6061-T6 and the 5xxx alloys are in the high-resistance class. For design, the rule is to specify 7075-T7351 (or T73 for forgings and bar) for any 7075 part that carries a sustained stress, and accept the lower strength. NASA RP-1228 makes the parallel point for fasteners: A286 is not susceptible to stress corrosion, while the high-strength precipitation-hardening stainless steels used for the strongest fasteners are [NASA-RP-1228].

### 3.2.3 Anodising, conversion coatings and the CDS rail rule

Aluminium forms a thin natural oxide that protects it in dry air. Two treatments thicken or replace it for spacecraft use. Chemical conversion coatings (chromate or newer trivalent-chromium and chromium-free types) leave a thin, electrically conductive film that improves corrosion resistance and paint adhesion; they are used where electrical bonding is needed. Anodising grows a much thicker oxide electrochemically. Sulphuric anodise (Type II) gives a decorative and protective layer that can be dyed or left clear; hard anodise (Type III) gives a dense layer a few tens of micrometres thick, very hard and wear-resistant, and electrically insulating.

The CDS requires the rails, and the other surfaces that contact the dispenser, to be hard anodised [CDS-14.1, 2.2.13]. The reasons are wear and cold welding. During integration the spacecraft slides in and out of test pods and the flight dispenser several times, and during launch the rails rub against the guide rails under vibration; bare aluminium galls under these conditions. In vacuum, two clean metal surfaces pressed together can bond by atomic diffusion across the contact, because no oxide or adsorbed layer separates them, and the bond can prevent the spacecraft from sliding out of its dispenser. A hard oxide layer on one surface prevents metal-to-metal contact. Section 3.7.3 returns to cold welding and shows the rail section.

Specifying hard anodise has consequences elsewhere. The layer is an insulator, so the rails cannot be used as grounding paths and any bonding point must be masked. It is brittle compared with the substrate and adds a few tens of micrometres per surface, so rail dimensions must be specified after anodise and the drawing must say so. It also reduces the fatigue strength of the substrate somewhat, which matters little for rails but would matter for a highly loaded fitting. For those reasons the hard anodise is limited to the contact faces and rail ends, and the rest of the frame takes a conversion coating.

---

## 3.3 Titanium and steels for fasteners and fittings

Titanium alloy Ti-6Al-4V has the highest specific strength of the metals in Table 3.1 and a low expansion coefficient, close to that of CFRP. It is used for highly loaded fittings, for inserts and fittings in composite structures (where its expansion and galvanic behaviour match carbon fibre better than aluminium does), for flexures and for some fasteners. It is expensive, slow to machine and a poor thermal conductor, so a CubeSat uses it only where a specific property demands it.

Fasteners are the main use of steels in a CubeSat. The choice is governed by strength, SCC resistance, magnetic properties and galvanic compatibility with the frame. A286, an iron-nickel-chromium precipitation-hardened alloy, is the common choice: it is non-magnetic, it does not stress-corrode, and it is produced in fastener grades up to 160 ksi (about 1 100 MPa) ultimate strength [NASA-RP-1228]. Austenitic stainless steels (300 series) are non-magnetic and corrosion-resistant but weak in the annealed state and used for low-load hardware. Precipitation-hardening stainless steels such as 17-4PH reach higher strengths but RP-1228 notes that they are susceptible to stress corrosion at the highest strength levels. EOSAT-1 uses A286 fasteners in M2.5 and M3 sizes, and stainless helical-coil inserts in the aluminium frame and decks `[EXTENSION E-09]`, so that repeated assembly at integration does not wear the threads in the soft aluminium.

Magnetic cleanliness is a reason to avoid ferromagnetic steels near EOSAT-1's magnetometer, which sits at the tip of a short boom (O1 Chapter 2), and near its magnetorquers. A286 and the 300-series stainless steels are essentially non-magnetic; martensitic and precipitation-hardening steels are magnetic.

---

## 3.4 Fibre composites and laminates

### 3.4.1 Laminate stiffness by classical lamination theory

A fibre composite ply is stiff and strong along its fibres and weak across them. A typical carbon-fibre/epoxy unidirectional ply of the T300 class has a fibre-direction modulus $E_1$ around 135 GPa and a transverse modulus $E_2$ around 10 GPa, with in-plane shear modulus $G_{12}$ around 5 GPa and major Poisson's ratio $\nu_{12}$ around 0.30 at a fibre volume fraction near 60 % (typical values, recorded as an assumption in NUMBERS_ch03). A laminate stacks plies at different angles to obtain the stiffness the part needs in each direction. Classical lamination theory (CLT) gives the laminate's stiffness from the ply properties, angles and positions through the thickness [MIT-16.20].

The reduced stiffness matrix of a ply in its own axes is

$$\mathbf{Q} = \begin{bmatrix} \frac{E_1}{1-\nu_{12}\nu_{21}} & \frac{\nu_{12}E_2}{1-\nu_{12}\nu_{21}} & 0 \\ \frac{\nu_{12}E_2}{1-\nu_{12}\nu_{21}} & \frac{E_2}{1-\nu_{12}\nu_{21}} & 0 \\ 0 & 0 & G_{12} \end{bmatrix}$$

with $\nu_{21} = \nu_{12}E_2/E_1$. Rotating it to the laminate axes through the ply angle $\theta$ gives the transformed matrix $\bar{\mathbf{Q}}(\theta)$. The laminate's in-plane stiffness $\mathbf{A}$, coupling stiffness $\mathbf{B}$ and bending stiffness $\mathbf{D}$ are the thickness integrals over the $N$ plies, each between heights $z_{k-1}$ and $z_k$ from the mid-plane:

$$\mathbf{A} = \sum_{k=1}^{N} \bar{\mathbf{Q}}_k (z_k - z_{k-1})$$

$$\mathbf{B} = \frac{1}{2}\sum_{k=1}^{N} \bar{\mathbf{Q}}_k (z_k^2 - z_{k-1}^2)$$

$$\mathbf{D} = \frac{1}{3}\sum_{k=1}^{N} \bar{\mathbf{Q}}_k (z_k^3 - z_{k-1}^3)$$

They relate the force and moment resultants to the mid-plane strains and curvatures. A laminate symmetric about its mid-plane has $\mathbf{B} = 0$, so stretching and bending uncouple and the laminate does not warp when it cools from its cure temperature; spacecraft laminates are almost always symmetric. The effective in-plane modulus in the $x$ direction is $E_x = 1/(h\,a_{11})$, where $a_{11}$ is the first term of $\mathbf{A}^{-1}$ and $h$ the laminate thickness.

Figure 3.2 shows how strongly $E_x$ depends on ply angle for a $[+\theta/-\theta]_s$ laminate: it falls from 135 GPa at 0° to below 50 GPa at 30° and to the transverse value of 10 GPa at 90°. A quasi-isotropic $[0/45/-45/90]_s$ laminate, which has the same in-plane stiffness in every direction, has $E_x = 52.40$ GPa and $\nu = 0.311$ with these ply properties (Problem 2), less than aluminium's 72 GPa but at 57 % of its density.

![Figure 3.2](figures/out/fig_s1_03_2_clt.png)

**Figure 3.2** — Effective axial modulus of a $[+\theta/-\theta]_s$ CFRP laminate against ply angle, computed by classical lamination theory with typical T300-class ply properties, compared with a quasi-isotropic laminate, aluminium 7075 and the FR-4 of E-06.

> **Worked example 3.1 — Laminate stiffness of the stowed wing substrate**
>
> **Inputs.** Stowed wing panel 209 × 342 mm (`geometry.yaml`), panel mass 0.535 kg including cells and hardware share (`tcs.yaml` wing 1.07 kg / 2). Baseline substrate FR-4, 1.6 mm, E = 20 GPa, ν = 0.13, density 1 850 kg/m³ `[EXTENSION E-06]`. Alternative substrate: CFRP $[0/90/0/90]_s$, eight plies of 0.2 mm (1.6 mm total), typical T300-class ply properties as above, density 1 600 kg/m³ (assumptions recorded in NUMBERS_ch03).
>
> **Method.** Compute $\mathbf{A}$, $\mathbf{B}$ and $\mathbf{D}$ by CLT with `analysis/ch03_materials.py`. Check the routine by its isotropic limit: giving every ply the FR-4 properties must return $D = Eh^3/12(1-\nu^2)$. Then compute the first mode of the panel as a simply supported orthotropic plate,
>
> $$\omega_{11}^2\,\rho h = \pi^4 \left[\frac{D_{11}}{a^4} + \frac{2(D_{12}+2D_{66})}{a^2 b^2} + \frac{D_{22}}{b^4}\right]$$
>
> keeping the non-substrate mass (cells, wiring, hinge share) unchanged.
>
> **Result.** The CFRP laminate has $D_{11} = 32.966$, $D_{22} = 16.859$, $D_{12} = 1.031$ and $D_{66} = 1.707$ N·m, with $\mathbf{B} = 0$ to rounding (largest term 1.5 × 10⁻¹¹), and in-plane moduli $E_x = E_y = 72.86$ GPa. The FR-4 substrate has $D = 6.944$ N·m, and the isotropic check returns 6.9440 N·m from both routes. Per unit areal mass, the CFRP laminate's $D_{11}$ is 12.878 N·m per kg/m² against 2.346 for FR-4, 5.5 times more.
>
> The FR-4 substrate weighs 0.2116 kg, so the panel carries 0.3234 kg of other hardware. With a CFRP substrate the panel mass falls to 0.5064 kg. The first mode of the simply supported panel rises from 47.57 Hz with FR-4 to 83.98 Hz with CFRP when the 0° fibres run along the 209 mm side, and to 67.25 Hz when they run along the 342 mm side.
>
> **Sanity check.** The FR-4 frequency equals the closed form of NUMBERS H4.5 (47.6 Hz), so the orthotropic formula reduces correctly to the isotropic case. Putting the stiffer direction across the short span gives the higher frequency, as it must, because a simply supported rectangular plate's first mode bends mostly across its short span.
>
> *[Source: analysis/ch03_materials.py; NUMBERS_ch03 N3.10–N3.20]*

A CFRP substrate would lift the unsupported panel from 47.6 Hz to 84 Hz, still below the 100 Hz stowed-wing requirement of E-07, so the hold-down points that Chapter 6 sizes are needed either way. And the commercial array that EOSAT-1's wings are modelled on uses a printed-circuit substrate, because the cells, their interconnects and the deployment and sensor wiring are laid on it directly; a CFRP substrate would need an insulating layer and separate wiring. Material choice for a panel is therefore a system decision involving S3, *Spacecraft Power Systems*, and the stiffness gain must be weighed against the manufacturing change.

### 3.4.2 FR-4 as a structural material in CubeSats

FR-4 is a woven glass-fibre/epoxy laminate made in large volume for printed circuit boards. It appears in CubeSat structures as solar-panel substrates, as the boards of the avionics stack (which are structural plates in random vibration, Chapter 6) and occasionally as lightweight covers. Its in-plane modulus is low (the 20 GPa of E-06 is a typical value; datasheets give somewhat different values along the warp and weft of the weave) and its thermal-distortion index is poor, but it is cheap, available with copper layers, easy to machine and electrically insulating. Its outgassing must be checked for the specific product and cure, and its glass transition temperature limits its use near hot components. A PCB-based solar panel is a sensible choice for a CubeSat provided its frequency is raised by adequate hold-down points.

### 3.4.3 Sandwich panels

A sandwich panel places two thin, stiff face sheets far apart on a light core, usually aluminium honeycomb. The bending stiffness grows with the square of the distance between the faces while the core adds little mass, so a sandwich is the most mass-efficient way to make a stiff panel. Its failure modes are specific to the construction: face-sheet yield or fracture, core shear failure, face wrinkling (a short-wavelength local buckling of the face into or away from the core), intracell dimpling of the face over the honeycomb cells, and failure of the inserts through which loads enter the panel [ECSS-E-HB-32-20; ECSS-E-HB-32-22]. Chapter 6 analyses these modes and compares a sandwich −Z deck with a machined ribbed plate for EOSAT-1's imager. For a 6U CubeSat the panels are small and the load introduction points many, so a machined aluminium plate with pockets is often competitive with sandwich once the inserts and edge closures are counted.

---

## 3.5 Additive manufacturing

Additive manufacturing (AM) builds parts layer by layer from powder, wire or filament. Metal powder-bed fusion of aluminium (AlSi10Mg and similar), titanium and nickel alloys, and polymer processes such as fused filament fabrication and selective laser sintering, are used increasingly for small-spacecraft brackets, antenna supports and even complete frames, because they allow shapes that machining cannot make and reduce part counts [NASA-SOA-6].

An AM part is structurally different from a machined part of the same alloy. Its properties depend on build orientation, layer thickness, scan strategy, post-processing (heat treatment, hot isostatic pressing, machining of critical surfaces) and surface finish, and its population of internal defects (porosity, lack of fusion) controls fatigue life. Polymer AM parts add outgassing, creep and moisture absorption. Before an AM part can carry flight loads, the project needs evidence that the process produces the properties used in the analysis: test coupons from the same build and orientation, a qualified process with controlled parameters, non-destructive inspection of the part (computed tomography is common for small parts), and an analysis that uses properties knocked down for build direction and defects. Problem 6 asks what evidence an AM bracket for EOSAT-1's GPS antenna would need.

---

## 3.6 Allowables, statistics and material data sources

A typical property, such as the yield strengths of Table 3.1, is a representative value: the mean of a test population, or a figure from a supplier's brochure. A design allowable is a statistically based value that a stated fraction of the material population is expected to exceed, with a stated confidence. Two levels are in common use. An A-basis value is exceeded by at least 99 % of the population with 95 % confidence; a B-basis value is exceeded by at least 90 % of the population with 95 % confidence. A-basis values are used for single load paths, where one part's failure fails the structure; B-basis values may be used for redundant structure, where the load can redistribute [ECSS-E-ST-32-08].

The allowable for a given alloy depends on its product form (plate, extrusion, forging, sheet), thickness, grain direction and temper, because each affects the microstructure. A 7075-T7351 plate 25 mm thick has different allowables in its longitudinal, long-transverse and short-transverse directions, and different again from a 75 mm plate. ECSS-E-ST-32-08 requires that design allowables come from controlled sources or be derived by testing with a defined statistical method, and that the material actually procured be traceable to the specification behind the allowable [ECSS-E-ST-32-08]. ECSS-E-HB-32-20 compiles material data and design methods for metals, composites and sandwich structures [ECSS-E-HB-32-20]. The historical open source of A- and B-basis allowables for metals is the US handbook MIL-HDBK-5J of January 2003 [MIL-HDBK-5J], now cancelled and replaced by a commercial successor; open copies remain available, but a flight project should obtain current allowables from a controlled source.

For EOSAT-1, the consequence is that every margin of safety in this book computed from a typical property is a teaching margin. Where it is large, as for the rail ends (Chapter 4), the difference between typical and allowable does not change the conclusion. Where it is small, the analysis must be repeated with an allowable before it is used for verification.

---

## 3.7 Space-environment screening

### 3.7.1 Outgassing

In vacuum, polymers release absorbed water, solvents and low-molecular-weight fractions. The released molecules can condense on cold surfaces, and on EOSAT-1 the most sensitive surfaces are the imager's optics and its focal plane. A few nanometres of contaminant can reduce transmission in the blue band where ocean colour is measured. Outgassing screening identifies materials that release too much.

The screening test heats a sample to 125 °C in vacuum for 24 hours, collects condensable products on a plate held at 25 °C, and reports the total mass loss (TML), the collected volatile condensable materials (CVCM) and the water vapour regained (WVR), each as a percentage of the initial mass. The method is defined by ASTM E595 in the United States and by ECSS-Q-ST-70-02 in Europe, which reports the recovered mass loss (RML, the TML less the water regained) as its mass criterion [ECSS-Q-ST-70-02]. The CDS requires CubeSat materials to have TML ≤ 1.0 % and CVCM ≤ 0.1 % [CDS-14.1, 2.1.7], and NASA Goddard maintains a public database of test results for thousands of products [NASA-OUTGAS].

> **Worked example 3.2 — Outgassing screen of EOSAT-1's non-metallic materials**
>
> **Inputs.** CDS limits TML ≤ 1.0 %, CVCM ≤ 0.1 %. EOSAT-1 non-metallic inventory (estimated, recorded as an assumption in NUMBERS_ch03): FR-4 substrates of the wings and body panels 1.40 kg, polyimide film and tape 0.05 kg, staking and potting adhesives 0.03 kg, fluoropolymer wire insulation 0.12 kg, conformal coating 0.02 kg, UHMWPE tie lines for the wing releases 0.002 kg.
>
> **Method.** (1) For each material, record the specific product, its cure or processing condition, and its TML, CVCM and data reference from the NASA outgassing database; compare with the limits. (2) Compute the bound on the mass that could outgas and condense if every material sat exactly at the limits.
>
> **Result.** Step (1) is a record, Table 3.2, to be completed with the database entries for the products actually procured: the database is searched interactively by product name and manufacturer, and the entries must match the exact product and cure, so a generic value is not recorded here. Step (2): the non-metallic inventory totals 1.622 kg, 13.5 % of the dry mass. At the limits it could lose at most 16.22 g in total and deposit at most 1.622 g of condensable material.
>
> **Sanity check.** The bound scales linearly with the inventory; FR-4 is 86 % of the non-metallic mass, so its database entry dominates the outcome. A CVCM bound of 1.6 g, if even a small fraction reached the imager's aperture, would be far more than the few nanometres that degrade its blue band; the screen alone is not sufficient for an optical payload, which needs bake-out of the flight hardware and a contamination control plan (P1, *Optical Payloads*).
>
> *[Source: analysis/ch03_materials.py; NUMBERS_ch03 N3.30–N3.33]*

**Table 3.2** — EOSAT-1 non-metallic materials screening record (template; database entries to be recorded for the procured products with retrieval date).

| Material | Use | Mass (kg) | Product and cure | TML (%) | CVCM (%) | Data reference | Pass? |
|---|---|---|---|---|---|---|---|
| FR-4 laminate | Wing and body-panel substrates | 1.40 | per procurement | ≤ 1.0 required | ≤ 0.1 required | NASA-OUTGAS entry | open |
| Polyimide film and pressure-sensitive tape | Insulation, harness wrap | 0.05 | per procurement | | | | open |
| Staking and potting adhesives | Component staking (Ch. 6) | 0.03 | per procurement, cured per datasheet | | | | open |
| Fluoropolymer wire insulation | Harness | 0.12 | per procurement | | | | open |
| Conformal coating | Avionics boards | 0.02 | per procurement | | | | open |
| UHMWPE braided line | Wing hold-down tie lines (E-11) | 0.002 | per procurement | | | | open |

*[Source: CDS-14.1 2.1.7 (limits); NASA-OUTGAS (database); masses estimated in NUMBERS_ch03]*

Pressure-sensitive adhesive tapes and room-temperature-vulcanising silicones are the usual offenders; several common products exceed the CVCM limit and space-grade, low-outgassing versions exist for each. A material that fails can sometimes be accepted after vacuum bake-out of the part, with the bake-out recorded as a process on the declared list.

### 3.7.2 Atomic oxygen, ultraviolet and radiation

At 513 km, atomic oxygen erodes exposed polymers such as polyimide and some adhesives, ultraviolet radiation darkens and embrittles polymers and changes the optical properties of coatings, and the radiation dose from trapped protons and electrons degrades polymers over years. Metals are essentially unaffected. For EOSAT-1's structure, the exposed polymers are the solar-cell cover adhesives and the wing tie lines (which are cut at deployment and no longer structural), the FR-4 edges of the panels and any exposed tape. D3, *Space Environment*, computes the atomic-oxygen fluence and the dose; the structural engineer's task is to keep exposed polymers off load paths that matter after deployment.

### 3.7.3 Galvanic couples and cold welding

When two different metals are in electrical contact in the presence of an electrolyte (condensed moisture is enough), the more active metal corrodes. The farther apart the two metals lie in the galvanic series, the stronger the effect, and a small anode in contact with a large cathode corrodes fastest. NASA RP-1228 gives a galvanic ranking of common engineering materials, from magnesium (most active) to gold (least active), and states that the anode should be the larger mass of the couple [NASA-RP-1228]. Figure 3.3 places the pairs found on EOSAT-1 in that ranking.

![Figure 3.3](figures/out/fig_s1_03_3_galvanic.png)

**Figure 3.3** — Separation in the NASA RP-1228 galvanic ranking for material pairs found in EOSAT-1 (position in the list in brackets; 1 is the most active). A286 is not in the list and is placed with passive stainless steel, an assumption. Larger separation means a stronger galvanic couple.

*[Source: ranking positions from NASA-RP-1228; matrix computed by figures/scripts/fig_s1_03_3_galvanic.py]*

On EOSAT-1, the pair that matters most is the A286 fastener in the aluminium frame. Aluminium 7075 is ninth in the RP-1228 list and passive stainless steels are thirty-second, a large separation; but the aluminium frame is the large anode and the fastener the small cathode, which is the favourable arrangement, and the parts are protected on the ground by conversion coating, by dry storage and by wet installation of fasteners or the use of sealant where the design calls for it. A carbon-fibre composite against aluminium (graphite is thirty-fifth) is a much stronger couple, which is why CFRP parts joined to aluminium carry an insulating glass-fibre ply or film at the interface. Cadmium-plated fasteners, common in aircraft, are excluded from spacecraft for a different reason: cadmium and zinc have high vapour pressures and sublime in vacuum, as the 2008 errata to RP-1228 notes, and the deposits can short-circuit electronics.

Cold welding, introduced in Section 3.2.3, is the vacuum adhesion of clean metal surfaces in contact. It is a risk for any pair of like metals pressed together and moved in vacuum: rails in guide rails, hinge pins in bushes, latches. The defences are a hard non-metallic surface on one side (hard anodise on the rails), dissimilar materials, dry lubricants such as molybdenum disulphide, which RP-1228 lists among the lubricants usable in vacuum where oils and greases are not, and design that avoids sliding contact under load [NASA-RP-1228]. Figure 3.4 shows how the hard-anodised rail faces meet the dispenser's guide rail. Chapter 11 applies these defences to EOSAT-1's wing hinges.

![Figure 3.4](figures/out/fig_s1_03_4_rail.png)

**Figure 3.4** — EOSAT-1 rail cross-section with the hard-anodised contact faces against the dispenser guide rail (left), and the 6.5 × 6.5 mm minimum rail-end contact (right). Schematic; the anodise layer, a few tens of micrometres thick, is drawn exaggerated.

### 3.7.4 Thermal mismatch at joints

Where two materials with different expansion coefficients are joined, a temperature change from the assembly temperature strains the joint. In a bolted joint the effect appears as a change of preload, which Chapter 7 analyses in full; the first estimate needs only the stiffnesses of the bolt and the clamped parts.

The free mismatch strain over a temperature change $\Delta T$ is $(\alpha_b - \alpha_c)\Delta T$ for a bolt of expansion $\alpha_b$ clamping parts of expansion $\alpha_c$ over a grip length $L_g$. Bolt and clamped parts act as springs in series, of stiffness $k_b$ and $k_c$, so the preload change is

$$\Delta F = -(\alpha_b - \alpha_c)\,\Delta T\,L_g\,\frac{k_b k_c}{k_b + k_c}$$

A bolt that expands less than the parts it clamps (A286 in aluminium) gains preload when hot and loses it when cold.

> **Worked example 3.3 — A286 fastener in a 7075 frame**
>
> **Inputs.** M3 A286 bolt, nominal diameter 3.0 mm, tensile stress area 5.03 mm², E = 201 GPa, α = 16.5 × 10⁻⁶/K. Clamped 7075-T7351, E = 72 GPa, α = 23.4 × 10⁻⁶/K, grip 6.0 mm, hole 3.2 mm, bearing diameter under the head 5.5 mm. Effective clamped area by a simplified pressure-cone rule, $D_{eff} = d_w + L_g/2$. Assembly at 20 °C; temperature extremes −20 °C and +60 °C, assumed for the example pending S2's survival range. Installation torque 1.0 N·m with nut factor 0.2 [NASA-RP-1228 notes 0.2 is commonly assumed and should not be used blindly]. All joint details are assumptions for the example; Chapter 7 replaces them.
>
> **Method.** Bolt stiffness $k_b = E_b A / L_g$ with the nominal area; clamp stiffness $k_c = E_c A_c / L_g$ with $A_c = \frac{\pi}{4}(D_{eff}^2 - d_h^2)$; preload change from the formula above; nominal preload $F_0 = T/(K d)$.
>
> **Result.** $k_b = 2.37 \times 10^8$ N/m and, with $A_c = 48.70$ mm², $k_c = 5.84 \times 10^8$ N/m. The expansion difference is −6.9 × 10⁻⁶/K, and over ±40 K the mismatch strain is 2.76 × 10⁻⁴. The preload changes by ±279.1 N: a loss of 279.1 N at −20 °C and a gain of 279.1 N at +60 °C. The nominal preload is 1 667 N, so the cold case loses 16.7 % of it. At nominal preload the bolt stress on its stress area is 331.3 MPa, 40 % of the typical yield strength of 827 MPa.
>
> **Sanity check.** If the clamp were rigid ($k_c \to \infty$) the change would be the mismatch strain times $E_b A$, 2.76 × 10⁻⁴ × 201 GPa × 7.07 mm² = 392 N; the series spring reduces it to 279 N, as it must. The sign follows from the physics: aluminium shrinks more than steel on cooling, so the clamped stack becomes thinner than the bolt's free length and the preload falls.
>
> *[Source: analysis/ch03_materials.py; NUMBERS_ch03 N3.40–N3.48]*

A 17 % loss of preload is significant for a joint that must not gap or slip under random vibration, and Chapter 7 includes it in the minimum preload against which joint separation is checked. The size of the change also explains why spacecraft designers avoid steel–aluminium joints in thermally cycled, preload-critical locations where they can, or use long, compliant bolts that reduce the stiffness ratio.

---

## 3.8 The declared materials and processes list

Every material and process used on flight hardware is listed, with its specification, its use, and its qualification status, in a declared materials list and a declared processes list (DML and DPL). The lists are reviewed by the customer's materials and processes specialists at PDR and CDR, and any material that does not meet the project's requirements (an outgassing exceedance, a low SCC resistance class, a non-qualified process) needs a formal request for approval with its justification. ECSS-Q-ST-70-71 sets the rules for selecting materials and processes and for the data that support them [ECSS-Q-ST-70-71]; NASA-STD-6016 is the NASA counterpart, with its material usage agreement for exceptions [NASA-STD-6016].

For a CubeSat team, the declared lists are often a spreadsheet with one row per material and process. The list's value comes from the discipline it imposes: every adhesive, tape, lubricant, coating and fastener appears on it before it appears on the hardware, with its outgassing data, its SCC class where relevant and its process specification. A list compiled after integration, from what was actually used, often finds an unchecked tape or adhesive already on the flight hardware.

---

## 3.9 EOSAT-1's materials

> **Worked example 3.4 — Frame and rail material trade**
>
> **Inputs.** Candidates 7075-T7351, 7075-T6, 6061-T6 and 6082-T6, all listed by the CDS [CDS-14.1, 2.2.12]. Typical properties of Table 3.1. SCC classification per ECSS-Q-ST-70-36. Weights: specific strength 0.30, SCC resistance 0.25, machinability 0.15, cost and availability 0.15, specific stiffness 0.15. The weights and the judgement scores for SCC, machinability and cost (1 to 5) are assumptions of the trade, recorded in NUMBERS_ch03.
>
> **Method.** Apply SCC as a gate first: a material in a low-resistance class is rejected for sustained-stress parts unless justified. Score specific strength linearly between the lowest and highest $\sigma_y/\rho$ of the candidates. Specific stiffness lies between 25.5 and 25.9 MJ/kg for all four alloys, a spread of 1.6 %, so it does not discriminate and every candidate scores 3. Compute the weighted totals and test their sensitivity with equal weights.
>
> **Result.** Table 3.3.

**Table 3.3** — Weighted trade for the EOSAT-1 frame and rails (scores 1 to 5; weights in the header).

| Candidate | Specific strength (0.30) | SCC (0.25) | Machinability (0.15) | Cost (0.15) | Specific stiffness (0.15) | Weighted total | Equal weights |
|---|---|---|---|---|---|---|---|
| 7075-T7351 | 3.83 | 5 | 4 | 3 | 3 | **3.90** | 3.77 |
| 7075-T6 | 5.00 | 1 (fails gate) | 4 | 4 | 3 | 3.40 (rejected) | 3.40 |
| 6061-T6 | 1.29 | 5 | 4 | 5 | 3 | 3.44 | 3.66 |
| 6082-T6 | 1.00 | 5 | 4 | 4 | 3 | 3.20 | 3.40 |

*[Source: analysis/ch03_materials.py; property values typical (NUMBERS_ch03 N3.1); SCC classes per ECSS-Q-ST-70-36]*

> 7075-T7351 ranks first under both weightings. 7075-T6, the strongest alloy, fails the SCC gate for a frame whose rails and corner joints carry sustained preload. 6061-T6 comes second, close behind under equal weights, because it is cheaper and more widely available.
>
> **Sanity check.** The ranking depends mainly on the strength score, because the gate removes T6 and stiffness does not discriminate. Strength matters for the rails less through the quasi-static stress, which is tiny (Chapter 4), than through wear, bearing at the rail ends and clamping, and the stiffness of thin rail sections in local bending. A team without access to 7075 plate loses little by choosing 6061-T6.
>
> *[Source: analysis/ch03_materials.py; NUMBERS_ch03 N3.21–N3.29]*

The trade supports the baseline of extension E-09, which this book adopts and Table 3.4 lists part by part.

**Table 3.4** — EOSAT-1 structural materials `[EXTENSION E-09]`.

| Part | Material | Treatment | Reason |
|---|---|---|---|
| Frame and rails | Al 7075-T7351 plate | Hard anodise (Type III) on rail contact faces and ends; conversion coating elsewhere | Strength and SCC resistance (Table 3.3); CDS 2.2.12, 2.2.13 |
| Decks, brackets, imager mount | Al 6061-T6 | Conversion coating; bonding points masked | Machinability, conductivity, low α/k for the imager mount |
| Body-panel and wing substrates | FR-4, 1.6 mm (E-06) | Per PCB process | Cells and wiring on the substrate; frequencies raised by hold-downs (Ch. 6) |
| Fasteners | A286, M2.5 and M3 | Passivated; locking per Ch. 7 | Non-magnetic, no SCC, 160 ksi grade available |
| Thread inserts | Stainless helical coil | Installed in all tapped aluminium | Thread wear at repeated integration |
| Wing tie lines | UHMWPE braid (E-11) | — | Cut by burn wire; low creep at preload to be checked (Ch. 11) |

*[Source: EOSAT1_EXTENSIONS.md E-06, E-09, E-11; this chapter]*

---

## 3.10 Verification statement for this chapter

Materials requirements are verified mainly by review of design and inspection. At PDR and CDR the declared materials and processes lists are reviewed against the CDS outgassing limits, the SCC classification and the galvanic rules of this chapter; at manufacture, material certificates are inspected against the drawing's specification, and the hard anodise of the rails is checked by thickness measurement and inspection (STR-05 and STR-09 of Chapter 1). The property values used in analyses are verified by review against a controlled source of allowables before any margin is reported for verification. The CLT routine is verified by its isotropic limit and by reproducing the closed-form plate frequency of NUMBERS H4.5; the thermal-mismatch estimate by its rigid-clamp limit.

---

## Summary

Material choice for a small-spacecraft structure follows from what limits each part. Steel, titanium and aluminium have the same specific stiffness, about 25 MJ/kg, so for stiffness-limited plates and beams the low-density material wins: aluminium's panel index $E^{1/3}/\rho$ is 2.05 times that of stainless steel. EOSAT-1's frame and rails are 7075-T7351, chosen over 7075-T6 because the overaged temper resists stress-corrosion cracking, and over 6061-T6 and 6082-T6 for strength; the rails are hard anodised to resist wear and prevent cold welding in the dispenser. Decks and brackets are 6061-T6, fasteners A286, which is non-magnetic and does not stress-corrode, in helical-coil inserts.

Classical lamination theory gives the stiffness of a laminate from its plies; a 1.6 mm CFRP cross-ply substrate would raise the unsupported stowed wing panel from 47.6 Hz to 84.0 Hz, still short of the 100 Hz requirement, so hold-down points are needed whatever the substrate. Typical properties teach methods; design allowables (A- and B-basis) come from controlled sources and depend on product form and direction. Every polymer must pass the CDS outgassing limits; EOSAT-1's 1.62 kg of non-metallics could release at most 16.2 g at those limits, so the optical payload also needs bake-out and contamination control. A286 fasteners in aluminium lose about 17 % of their preload between assembly and −20 °C in the example joint. The declared materials and processes lists close the process; they work only when written before the hardware is built.

---

## Problems

1. **Ranking alloys.** Using Table 3.1, rank 7075-T7351, 6061-T6, 6082-T6, 5052-H32 and Ti-6Al-4V by $E/\rho$ and by $\sigma_y/\rho$. Which index governs a stiffness-driven frame member, and does it discriminate between the alloys?
   *Answer: by E/ρ, 5052-H32 26.2, 6082-T6 25.9, Ti-6Al-4V 25.7, 7075-T7351 25.6, 6061-T6 25.5 MJ/kg (spread under 3 %); by σ_y/ρ, Ti-6Al-4V 198.6, 7075-T7351 154.8, 6061-T6 102.2, 6082-T6 96.3, 5052-H32 72.0 kN·m/kg. E/ρ (for ties) or E^(1/3)/ρ (for panels) governs; E/ρ does not discriminate.*

2. **Quasi-isotropic laminate.** Compute the ABD matrices of a $[0/45/-45/90]_s$ laminate of 0.125 mm plies with the ply properties of Section 3.4.1, and its effective in-plane modulus and Poisson's ratio. Why is $D_{16}$ not zero although the laminate is quasi-isotropic in-plane?
   *Answer: A₁₁ = A₂₂ = 57.99 MN/m, A₁₂ = 18.01 MN/m, A₆₆ = 19.99 MN/m, B = 0; D₁₁ = 8.017, D₂₂ = 2.118, D₁₂ = 1.267, D₆₆ = 1.432, D₁₆ = D₂₆ = 0.492 N·m; E_x = 52.40 GPa, ν = 0.311. In-plane isotropy depends only on the ply angles; bending depends also on their order through the thickness, and the ±45° plies at different heights do not cancel in D.*

3. **Rejecting 7075-T6.** Why might 7075-T6 be rejected for a preloaded fitting? Give the stress-corrosion rationale and the alternative.
   *Answer guide: sustained tensile stress from preload, humid ground environment, low SCC resistance of T6 in the short-transverse direction (ECSS-Q-ST-70-36); use 7075-T7351 or T73 and accept about 13 % lower yield strength (Table 3.1: 435 against 503 MPa).*

4. **Outgassing screen.** A tape has TML 1.2 % and CVCM 0.05 %; an adhesive TML 0.6 % and CVCM 0.15 %; a potting compound TML 0.4 % and CVCM 0.02 %. Screen each against the CDS limits and state what you would do with the failures.
   *Answer: tape fails TML, adhesive fails CVCM, potting passes; replace with low-outgassing grades or justify after vacuum bake-out, recorded on the declared lists.*

5. **Titanium in aluminium.** Compute the free thermal strain between Ti-6Al-4V and Al 6061-T6 over 80 K, and the stress it would cause if fully restrained in the aluminium alone, and in the titanium alone.
   *Answer: 1.20 × 10⁻³; 82.7 MPa in aluminium; 136.8 MPa in titanium.*

6. **AM bracket.** A polymer AM bracket is proposed for EOSAT-1's GPS antenna on the +Z face. List the evidence you would require before accepting it for flight.
   *Answer guide: outgassing data for the printed and post-processed material; coupon strength and modulus in the build orientation used; creep at the preload and temperatures of S2; moisture absorption; process control and inspection; frequency and random-vibration margins with knocked-down properties; atomic-oxygen and UV exposure on the +Z face.*

7. **Anodise only where needed.** Explain why hard anodise is specified on the rail contact faces and ends only, and not on the whole frame.
   *Answer guide: it is required only where the spacecraft contacts the dispenser (CDS 2.2.13); it insulates, so bonding paths need bare or conversion-coated surfaces; it adds thickness that must be controlled on toleranced faces; it reduces fatigue strength; it costs more.*

8. **CFRP substrate.** For Worked example 3.1, by how much must the stowed wing panel's first mode still rise to meet 100 Hz with a CFRP substrate oriented for the highest frequency? Which design change is cheaper: the substrate change or hold-down points?
   *Answer: from 83.98 Hz, a further 19 %; hold-down points (Chapter 6), since they are needed in either case and leave the PCB-based panel unchanged.*

---

## References

1. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 9 February 2022. [CDS-14.1]
2. ECSS, *Space engineering — Materials*, ECSS-E-ST-32-08C Rev.1, 15 October 2014. [ECSS-E-ST-32-08]
3. ECSS, *Space engineering — Structural materials handbook*, ECSS-E-HB-32-20 Parts 1A–8A, 20 March 2011. [ECSS-E-HB-32-20]
4. ECSS, *Space engineering — Insert design handbook*, ECSS-E-HB-32-22A, 20 March 2011. [ECSS-E-HB-32-22]
5. ECSS, *Space product assurance — Thermal vacuum outgassing test for the screening of space materials*, ECSS-Q-ST-70-02C, 15 November 2008. [ECSS-Q-ST-70-02]
6. ECSS, *Space product assurance — Material selection for controlling stress-corrosion cracking*, ECSS-Q-ST-70-36C, 6 March 2009. [ECSS-Q-ST-70-36]
7. ECSS, *Space product assurance — Materials, processes and their data selection*, ECSS-Q-ST-70-71C Rev.1, 15 October 2019. [ECSS-Q-ST-70-71]
8. NASA, *Standard Materials and Processes Requirements for Spacecraft*, NASA-STD-6016C w/Change 1, 2021/2023. [NASA-STD-6016]
9. NASA Goddard, *Outgassing Database* (ASTM E595 screening data). [NASA-OUTGAS]
10. R. T. Barrett, *Fastener Design Manual*, NASA Reference Publication 1228, NASA Lewis Research Center, March 1990 (with 2008 errata). [NASA-RP-1228]
11. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 6 "Structures, Materials, and Mechanisms", 2026 edition. [NASA-SOA-6]
12. P. A. Lagace, *16.20 Structural Mechanics*, MIT OpenCourseWare, Fall 2002 (cited only; no content reproduced). [MIT-16.20]
13. US Department of Defense, *Metallic Materials and Elements for Aerospace Vehicle Structures*, MIL-HDBK-5J, 31 January 2003 (cancelled; superseded by MMPDS). [MIL-HDBK-5J]
