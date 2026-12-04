# Chapter 2 — The Debris Environment and its Growth

> **Recommended background.** Chapter 1 of this volume. O3, *Space Situational Awareness Analysis*, Chapter 5 (population and flux) covers the same ground in more depth with the open tool Orrery. ESA's *Annual Space Environment Report* [ESASER2026] and the DISCOSweb "space debris by the numbers" page [DISCOS2026] are free and short; look at both before reading on, and note the date on each.

Before a team can argue that its mission is sustainable it has to know what the mission is flying into. This chapter describes the population of objects in Earth orbit, where it comes from and how it is known, and then turns the description into numbers an engineer uses: spatial density, flux, the expected number of collisions over a mission, and the probability of at least one. It derives the simplest model of how a shell's population grows or shrinks, a one-shell balance of sources and sinks, and uses it to explain the cascade argument that sits behind every debris rule. It ends by placing EOSAT-1's 513 km shell in the population and computing the spacecraft's collision exposure over its active life and its decay, with and without the planned disposal.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the catalogued and estimated population by size class and orbital regime, with dated values from ESA's statistics, and explain how each class is known (tracked or modelled).
2. Compute spatial density, flux and the expected number of collisions for a spacecraft in a shell from a population table, including the effect of the other objects' size.
3. Derive the source and sink balance of a single shell, and explain critical density and the cascade argument.
4. Interpret the trend indicators of ESA's environment report and say what each can and cannot show.
5. Place EOSAT-1's shell in the population and estimate its collision exposure from launch to re-entry.

---

## 2.1 What is up there

### 2.1.1 Catalogued objects and the size–detectability limit

Every number about the debris population comes with a date and a size class, because the population changes every week and because objects of different sizes are known in different ways.

The objects that surveillance radars and telescopes track regularly, and whose orbits are maintained in a catalogue, are the *catalogued* population. In LEO the practical tracking limit of the main surveillance networks is about 5 to 10 cm; in GEO it is about 0.3 to 1 m. ESA's Space Debris Office counted about 47 450 objects regularly tracked by surveillance networks and maintained in their catalogue as of 17 November 2026 [DISCOS2026]. Not all of these appear in the public catalogue: some are tracked but not attributed to a launch, and some are withheld.

Below the tracking limit the population is *modelled*. ESA's MASTER model, calibrated against radar beam-park campaigns, returned spacecraft surfaces and the catalogue, gives the following estimates on the same DISCOSweb page: about 68 450 objects larger than 10 cm, about 1.5 million between 1 and 10 cm, and about 230 million between 1 mm and 1 cm [DISCOS2026]. The same page counts more than 660 break-ups, explosions, collisions or anomalous events resulting in fragmentation, and more than 17 600 tonnes of material in orbit. Figure 2.1 shows the size classes on a logarithmic scale.

![Figure 2.1](figures/out/fig_l2_2_1_population.png)

**Figure 2.1** — Left: the population by size class, catalogued objects and MASTER-model estimates for the smaller classes (ESA DISCOSweb, updated 17 November 2026). Right: the public catalogue of objects in Earth orbit by type, from the open GCAT catalogue on 1 December 2026.

*[Source: DISCOS2026 (values quoted with their date; they move every month); GCAT2026 via analysis/ch02_population.py]*

The size classes matter because damage depends on size. A catalogued object (above about 10 cm) that hits a spacecraft at LEO speeds will, in most cases, destroy it and create a debris cloud; it can be avoided, because it is tracked. An object between 1 and 10 cm is too small to track but large enough to end a mission, and nothing can be done about it in operations except shielding and accepting the risk. ESA's requirements adopt 1 cm as the size above which an impact can disable a spacecraft and generate more debris [ESSBSTU007, 4.1]. Objects below 1 mm erode surfaces and can damage exposed components, and they set the design of shielding.

For worked examples this book uses an open catalogue so that every number can be reproduced: GCAT, the General Catalog of Artificial Space Objects maintained by J. C. McDowell and released under CC BY 4.0 [GCAT2026]. Its derived file `currentcat.tsv` gives the current perigee, apogee and inclination of every object. The extract made for this chapter (`analysis/ch02_gcat_extract.py`, file dated 1 December 2026) lists 34 624 objects in Earth orbit, of which 34 505 have orbital elements: 20 248 payloads, 10 681 fragmentation debris, 2 122 rocket bodies and 1 454 mission-related components such as adapters and covers. Of these, 29 028 have their apogee below 2 000 km. The public catalogue therefore holds 72.7 % of the objects that ESA counts as tracked.

GCAT also contains the orbit at registration in a separate file; for recent launches that is the injection orbit, often a few hundred kilometres below the operational shell. Using it for shell densities puts thousands of active satellites in the wrong place. The first version of this chapter's script made that mistake and was caught by comparison with O3's published density for the 450–475 km band; §2.5 shows the check.

### 2.1.2 Estimated populations: 10 cm, 1 cm, 1 mm

The modelled classes are estimates with uncertainties that the models themselves report, and they should be quoted as such. The ratio of the classes is still instructive. For each catalogued object there are about 31.6 objects between 1 and 10 cm (1.5 million against 47 450) and about 4 850 between 1 mm and 1 cm. Collision risk for a small spacecraft is dominated by the untracked population whenever the tracked one can be avoided, which is why ESA's disposal requirement counts the cumulative probability of collision with objects larger than 1 cm, tracked or not [ESSBSTU007, 5.4.2.3].

### 2.1.3 Regimes and families: LEO shells, SSO, constellations, GEO

The population is not spread evenly. Figure 2.2 shows the residence-weighted spatial density of catalogued objects in 25 km bands from 150 to 2 000 km, computed from the GCAT extract by the method of §2.3.1.

![Figure 2.2](figures/out/fig_l2_2_2_density.png)

**Figure 2.2** — Spatial density of catalogued objects against altitude in 25 km bands, by group, on 1 December 2026. EOSAT-1's operational shell (503 to 530 km over an orbit) is shaded; its disposal perigee is the dotted line at 390 km.

*[Source: GCAT2026 (CC BY 4.0) processed by analysis/ch02_population.py; figures/scripts/fig_l2_2_2_density.py]*

The features of the profile that matter for EOSAT-1 are these.

- **The constellation shells.** Between about 340 and 570 km the profile is dominated by payloads, almost all of them belonging to one large constellation, in narrow shells. The densest band, 450 to 475 km, holds 5 707 residence-weighted objects in a volume of 1.47 × 10¹⁰ km³, a density of 3.88 × 10⁻⁷ km⁻³. That is 8.1 times the density of EOSAT-1's own band.
- **The debris peak.** Fragmentation debris peaks between 775 and 800 km at 4.02 × 10⁻⁸ km⁻³, the legacy of break-ups and collisions in the sun-synchronous region, where drag is too weak to clear fragments within decades.
- **EOSAT-1's band.** The band from 500 to 525 km holds 713.5 residence-weighted objects, 56.0 of them debris, a total density of 4.78 × 10⁻⁸ km⁻³ and a debris density of 3.75 × 10⁻⁹ km⁻³. EOSAT-1 sits just above the densest constellation shells and well below the debris peak.

The inclination distribution matters as much as the altitude distribution, because the relative speed of two objects depends on the angle between their orbital planes. Sun-synchronous orbits near 97 to 98° form one large family; the constellation shells sit at a few discrete inclinations such as 43°, 53° and 70°. O3 Chapter 5 shows the inclination histogram and the latitude dependence of density in detail.

GEO, the geostationary ring at 35 786 km, has its own population of active satellites, re-orbited ones in the graveyard above it, and fragments of several break-ups. Relative speeds there are a few hundred metres per second, and the regulatory regime is re-orbiting instead of re-entry (Chapter 4 §4.3.2).

---

## 2.2 Where debris comes from

### 2.2.1 Mission-related objects, fragmentations, collisions, solid-motor slag and ejecta

The sources of debris can be grouped by mechanism.

- **Mission-related objects.** Objects released on purpose during normal operations: lens covers, separation bolts, adapters, yo-yo despin masses, dispensers. Of the public catalogue, 1 454 objects are in this class. The IADC asks that spacecraft be designed not to release debris during normal operations [IADC2025, 5.1], and ESA limits the number of objects released by a launch [ESSBSTU007, 5.2].
- **Fragmentations.** Break-ups of spacecraft and rocket bodies caused by stored energy: residual propellant reacting, overpressure in tanks, battery failures. These have been the largest source of catalogued debris. Chapter 7 treats their prevention.
- **Collisions.** Accidental collisions between catalogued objects have been rare but each produces a large cloud; collisions with small debris are frequent and cause damage without fragmentation in most cases. Intentional destruction, such as anti-satellite tests, is a separate and avoidable source [IADC2025, 5.2.3].
- **Solid rocket motor slag and dust.** Aluminium oxide particles from solid motors, mainly in the millimetre and smaller range.
- **Ejecta and degradation products.** Paint flakes and surface fragments released by ageing and by small impacts.
- **Historical sources** specific to particular programmes, such as the coolant droplets released by some nuclear-powered spacecraft.

### 2.2.2 Fragmentation statistics and their causes

ESA's DISCOS database records every known fragmentation event with its date, object and assessed cause; ESA's annual report summarises them by cause and by year [ESASER2026]. The DISCOSweb statistics page counts more than 660 events by November 2026 [DISCOS2026]. The statistics drive design in two ways. First, most fragmentations have been caused by on-board energy sources, with collisions a small minority, which makes passivation one of the most effective single measures (Chapter 7 shows the breakdown by cause). Second, events keep happening years after the end of mission, because stored energy remains in derelict objects; a rocket body or spacecraft that is not passivated stays a fragmentation risk until it re-enters.

What the statistics cannot tell you is the risk of your own spacecraft. Fragmentation counts are dominated by large rocket bodies and old designs, and the rate per object depends on design and operation. For a design, the useful question is the one the IADC asks: show by failure mode analysis that no probable failure mode leads to an explosive break-up, and keep the probability below 10⁻³ during all operational phases [IADC2025, 5.2.2].

---

## 2.3 Density, flux and collision rate

### 2.3.1 Spatial density in a shell

The basic quantity is the *spatial density*, the expected number of objects per unit volume at a given place. For a shell between radii $r_\mathrm{lo}$ and $r_\mathrm{hi}$, the mean density is the expected number of objects in the shell at a random instant divided by its volume:

$$\bar n = \frac{N_h}{V_h}$$

$$V_h = \frac{4}{3}\pi\left(r_\mathrm{hi}^3 - r_\mathrm{lo}^3\right) \approx 4\pi r_h^2\,\Delta r$$

An object in an eccentric orbit spends only part of its time in a given shell, so it contributes its *residence fraction*, the fraction of the orbital period it spends between the two radii. The fraction of the period spent below a radius $R$, for an orbit of semi-major axis $a$ and eccentricity $e$ with $a(1-e) < R < a(1+e)$, follows from Kepler's equation. With the eccentric anomaly $E_R$ at which $r = R$,

$$\cos E_R = \frac{1 - R/a}{e}$$

the mean anomaly swept while below $R$ on both sides of perigee is $2(E_R - e\sin E_R)$, so the fraction of the period is

$$f(r<R) = \frac{E_R - e \sin E_R}{\pi}$$

The residence fraction in a band is the difference of this function at its two edges, and $N_h$ is the sum of the fractions of all objects. The script `analysis/ch02_population.py` evaluates it for every object of the GCAT extract; a check confirms that each object's fractions sum to 1.000. The band volume from the exact formula and from the thin-shell approximation agree to five significant figures (1.4917 × 10¹⁰ km³ for 500 to 525 km).

As an external benchmark, O3 Chapter 5 reports 6 226 residence-weighted objects in the 450–475 km band on 13 November 2026, a density of 4.2 × 10⁻⁷ km⁻³, from a different catalogue snapshot processed by Orrery. This chapter's script gives 5 707 objects and 3.88 × 10⁻⁷ km⁻³ on 1 December 2026, 8 % lower. Re-entries and orbit raising in a constellation shell change counts by that much in a few weeks, and the two catalogues differ in coverage, so the agreement is as good as can be expected. Using the registration orbits instead of the current ones gave 609 objects in that band, a factor of ten too few; the benchmark comparison is what exposed the error.

### 2.3.2 Flux through a cross-section and the kinetic theory estimate

Treat the objects in a shell like molecules of a gas. A target of cross-section $\sigma$ moving at relative speed $v_\mathrm{rel}$ through objects of density $n$ sweeps a volume $\sigma v_\mathrm{rel}\,\mathrm{d}t$ in time $\mathrm{d}t$ and meets every object whose centre lies in it. The *flux*, the number of objects crossing unit area per unit time, is

$$F = n\,v_\mathrm{rel}$$

and the rate of collisions with the target is

$$\lambda = F\,\sigma = n\,\sigma\,v_\mathrm{rel}$$

A real spacecraft needs the formula refined for size and for geometry.

**The other object has a size too.** Two spheres collide when their centres pass within the sum of their radii, so the collision cross-section is $\pi(r_t + r_j)^2$. Writing each object's mean projected area as $A = \pi r^2$, the effective cross-section for a target of area $a$ meeting an object of area $A_j$ is

$$\sigma_j = \left(\sqrt{a} + \sqrt{A_j}\right)^2$$

For a small spacecraft this matters a great deal. EOSAT-1's flight drag area is 0.07 m²; against an intact object of 10 m² the effective cross-section is $(\sqrt{0.07}+\sqrt{10})^2$ = 11.74 m², 167.8 times the spacecraft's own area. Against a 10 cm fragment it barely changes. A small spacecraft's collision risk with intact objects is set almost entirely by the size of the objects it meets.

**The relative speed depends on geometry.** Two circular orbits of the same radius always intersect (two great circles meet at two points), and at an intersection both velocity vectors lie in the local horizontal plane. The angle $\gamma$ between them equals the angle between the two orbit normals:

$$\cos\gamma = \cos i_1 \cos i_2 + \sin i_1 \sin i_2 \cos\Delta\Omega$$

where $\Delta\Omega$ is the difference in the right ascensions of the ascending nodes. With equal speeds $v$, the relative speed is

$$v_\mathrm{rel} = 2v\sin\frac{\gamma}{2}$$

Head-on encounters ($\gamma$ = 180°) give $2v$, about 15 km/s at 513 km; co-planar orbits give zero. The script averages $v_\mathrm{rel}$ over a uniform distribution of $\Delta\Omega$ and the inclinations of the objects in each band, weighted by their residence fractions. For a polar orbit against polar objects the average has the closed form $4v/\pi$; the Monte Carlo gives 9 663 m/s against the closed form's 9 677 m/s for $v$ = 7 600 m/s, a check of the sampling. For EOSAT-1 at 97.39° the mean relative speed is 9 923 m/s in the 500–525 km band and 10 439 m/s in the 375–400 km band, consistent with the "about 10 km/s" usually quoted for LEO.

This estimate leaves out the latitude dependence of encounters. Orbits of a given inclination concentrate their density near the latitudes of their turning points, and sun-synchronous orbits meet each other mostly at high latitude. O3 Chapter 5 includes that factor; for a screening estimate of the kind needed here the uniform-node average is adequate, and its error is small next to the uncertainty in the cross-sections.

### 2.3.3 Expected collisions and the Poisson probability

Over a time $T$ in a shell of constant density the expected number of collisions is

$$N_c = n\,\sigma\,v_\mathrm{rel}\,T$$

and when the density changes along the trajectory (as the spacecraft decays through lower shells) it is the integral

$$N_c = \int_0^T n\big(h(t)\big)\,\sigma\,v_\mathrm{rel}\big(h(t)\big)\,\mathrm{d}t$$

Collisions in non-overlapping intervals are independent to a very good approximation, so the number of collisions is Poisson-distributed and the probability of at least one is

$$P(\geq 1) = 1 - e^{-N_c}$$

For $N_c \ll 1$, $P \approx N_c$. When the population has several classes with different sizes, the rates add class by class:

$$\lambda = \sum_j n_j\left(\sqrt{a}+\sqrt{A_j}\right)^2 v_{\mathrm{rel},j}$$

A dimensional check is worth making once: density in km⁻³ must be multiplied by 10⁻⁹ to give m⁻³ before it is multiplied by an area in m², a speed in m/s and a time in s.

---

## 2.4 Growth and stability

### 2.4.1 A one-shell source–sink model

The question behind every debris rule is whether the population of a region will stay bounded. The simplest model that answers it treats one shell as a single well-mixed box with three processes.

- **Sources** add objects at a rate $S$ per year: launches, released objects, explosions, and objects decaying in from the shell above.
- **Drag** removes objects. If an object spends on average a time $\tau$ in the shell before falling out of its lower edge, the removal rate is $N/\tau$.
- **Collisions** between objects in the shell occur at a rate $\frac{1}{2}N^2\sigma v_\mathrm{rel}/V$, and each produces on average $F$ fragments that stay in the shell.

The balance is

$$\frac{\mathrm{d}N}{\mathrm{d}t} = S - \frac{N}{\tau} + \alpha N^2$$

$$\alpha = \frac{F\,\sigma\,v_\mathrm{rel}}{2V}$$

With no collisions ($\alpha$ = 0) the population settles to $N = S\tau$, the limit that every check of this model must reproduce. The residence time is what drag buys: for a circular orbit decaying at rate $\mathrm{d}h/\mathrm{d}t = \rho\sqrt{\mu a}/B$ (Chapter 3), the time to cross a band of width $\Delta h$ is $\tau \approx \Delta h/|\mathrm{d}h/\mathrm{d}t|$. For a 25 km band centred at 512.5 km, mean solar activity and $B$ = 77.9 kg/m², the decay rate is 12.16 km per year and $\tau$ = 2.056 years; at solar minimum (density × 0.35) it is 5.874 years. A fragment with $B$ = 20 kg/m² crosses the same band in 0.528 years.

A useful rule for problems is the time to fall by one density scale height $H$, which follows from the same equation with $\rho$ evaluated at the starting altitude:

$$t_H \approx \frac{H\,B}{\rho\sqrt{\mu a}}$$

With the CIRA-72 exponential table of Chapter 3 and $B$ = 77.9 kg/m², $t_H$ is 0.746 years at 400 km, 5.289 years at 513 km and 491.6 years at 800 km. The factor of a hundred between 513 and 800 km is the reason the debris peak sits where it does.

### 2.4.2 Critical and runaway densities

Setting $\mathrm{d}N/\mathrm{d}t$ = 0 gives a quadratic with roots

$$N_\pm = \frac{1 \pm \sqrt{1 - 4\alpha\tau^2 S}}{2\alpha\tau}$$

When $4\alpha\tau^2S < 1$ there are two equilibria. The lower, $N_-$, is stable: a small increase raises drag removal more than collisional production, and the population returns. The upper, $N_+$, is unstable: above it, collisions produce fragments faster than drag removes them, and the population grows without bound. $N_+$ is the separatrix between bounded and runaway behaviour. When the source rate exceeds the critical value

$$S_c = \frac{1}{4\alpha\tau^2}$$

the two roots merge at $N_c = 1/(2\alpha\tau)$ and disappear: there is no equilibrium at all, and the population grows whatever its starting value. Figure 2.3 shows the three regimes in non-dimensional form.

![Figure 2.3](figures/out/fig_l2_2_3_sourcesink.png)

**Figure 2.3** — The one-shell source–sink model. Left: growth rate against population for three source rates; below the critical rate $S_c$ there is a stable equilibrium (filled) and an unstable one (open). Right: the population from three starting values at $S$ = 0.6 $S_c$; above the separatrix it runs away. Non-dimensional: population in units of $1/(\alpha\tau)$, time in units of $\tau$.

*[Source: analytic; figures/scripts/fig_l2_2_3_sourcesink.py]*

This is the content of the "cascade" argument that Kessler and Cour-Palais made in 1978 [Kessler1978, further reading]. Kessler and Anz-Meador later used fragmentation data to estimate, for the 1999 environment, a region between about 600 and 1 000 km where the population was already above the stable equilibrium (unstable) and a region between about 800 and 970 km where it was above the critical level (runaway) [KesslerAnzMeador2001]. Their result illustrates the structure of the model: the unstable and runaway regions sit where drag is weak (large $\tau$) and density is already high.

**Worked Example 2.2 — A one-shell balance for EOSAT-1's band.**

*Inputs.* Band 500–525 km: residence-weighted population $N_0$ = 713.5 objects (GCAT, 1 December 2026), volume 1.4917 × 10¹⁰ km³ = 1.4917 × 10¹⁹ m³; mean relative speed 9 923 m/s (§2.3.2); residence time $\tau$ = 2.056 years for $B$ = 77.9 kg/m² at mean activity (§2.4.1). Illustrative, labelled as assumptions: all objects interact with a pair cross-section $\sigma$ = 4 m² (two objects of 1 m² each) and each collision leaves $F$ = 100 fragments in the band.

*Method.* If today's population is in equilibrium without collisions, the source rate that sustains it is $S = N_0/\tau$. The collision coefficient follows from $\alpha = F\sigma v_\mathrm{rel}/(2V)$, and the critical source and population from the formulas above.

*Result.* The equilibrium source rate is $S$ = 347 objects per year entering the band. The collision coefficient is $\alpha$ = 4.20 × 10⁻⁶ per object per year. The critical source rate is $S_c$ = 1.41 × 10⁴ per year, 41 times the current one, and the critical population is 5.79 × 10⁴ objects. Today's collision rate among the 714 objects, with the same cross-section, is 0.0214 per year.

*Check.* With $\alpha$ = 0 the model gives $N = S\tau$ = 713 objects, the starting population. Dimensionally, $\alpha N^2$ has units of objects per year, as required.

*Discussion.* With these inputs EOSAT-1's band is far from runaway, because drag clears it in about two years at mean activity. The model's answer depends on three numbers it cannot supply: the fragments retained per collision, the cross-section, and the residence time of the fragments (four times shorter than that of an EOSAT-1-like object). It also ignores the coupling between shells: fragments from the debris peak at 800 km decay through 513 km on their way down, and a collision at 470 km in a constellation shell sends fragments upward on eccentric orbits. The single shell teaches the structure of the cascade argument; it cannot forecast a real shell.

### 2.4.3 What the evolutionary models say, and what they cannot

Agencies forecast the population with evolutionary models that propagate the catalogue and the small-size population forward for 100 to 200 years under assumed launch traffic, compliance with disposal rules, explosion rates and solar activity, and that sample collisions statistically. ESA's annual report shows such forecasts under several scenarios and concludes that, even with no further launches, collisions would keep increasing the population in parts of LEO [ESASER2026]. The IADC's own studies of the stability of the LEO environment are listed among the sources of its guidelines [IADC2025, Foreword]. Lewis [Lewis2020, further reading] and D'Ambrosio and colleagues [DAmbrosio2023, further reading] discuss how source and sink models and full evolutionary models relate.

What these models can show is the *relative* effect of measures: how much a 90 % disposal success rate improves the 200-year outcome compared with 50 %, or how much difference a five-year rule makes compared with 25 years. What they cannot show is an absolute capacity of a shell with the precision of a design margin, because their inputs about future human behaviour are scenarios. An engineer quoting "the capacity of LEO" should quote the model, its scenario and its date.

### 2.4.4 The trend indicators of the ESA report

ESA's annual space environment report tracks the environment with a set of indicators: the number of objects and mass by orbit class, the launch traffic per year by mission type, the number of fragmentation events per year, the fraction of payloads and rocket bodies that comply with post-mission disposal guidelines, and, since 2025, a space environment health index with 1 as the sustainability threshold and a current value of about 4 [ESASER2026; ESAHealthIndex2025]. The 2026 report finds that between 86 and 99 % of payloads under 1 000 kg launched since 2020 were placed in orbits whose natural decay meets the 25-year rule [ESASER2026].

Each indicator answers a specific question and leaves others open. The compliance fraction shows whether operators meet the rule they are judged against; it does not show whether that rule is adequate. The fragmentation count per year shows how many events occurred and says nothing of their severity or of the altitude of the fragments. Launch traffic counts objects and mass and is silent on the area-time product they leave behind. A design team uses the report to justify its rules and its environment model, and the next section shows how to turn the population into a number for one spacecraft.

---

## 2.5 EOSAT-1 in its shell

**Worked Example 2.1 — Collision exposure of EOSAT-1 against catalogued objects.**

*Purpose.* Estimate the expected number of collisions between EOSAT-1 and catalogued objects over its life, from launch to re-entry, with and without the planned disposal, and see which assumptions drive the answer.

*Inputs.*

- Altitude profile: two years of operations at 513 km [`orbit.yaml`; active phase from `prop.yaml`], then either natural decay from 513 km or the 513 × 390 km disposal orbit, at mean solar activity and at solar minimum, from the decay integrator of `analysis/00_baseline_check.py` with $B$ = 77.9 kg/m². The four decay histories end after 4.95, 14.15, 1.46 and 4.17 years, as in NUMBERS.md H1 and H3.
- Population: residence-weighted densities in 25 km bands from the GCAT extract of 1 December 2026, split into fragmentation debris and intact objects (payloads, rocket bodies and mission-related components).
- Relative speed: band by band from §2.3.2 (9 923 m/s at 500–525 km).
- Target area: the flight drag area of 0.07 m² while attitude is controlled, and the tumbling mean cross-section of 0.214 m² [EXTENSION X-1] after passivation.
- Representative sizes of the other objects, as assumptions: 0.01 m² for a catalogued fragment (about 10 cm), and 10 m² for an intact object, with 1 and 30 m² as the sensitivity range. The intact population in the shells EOSAT-1 decays through is dominated by constellation satellites with deployed arrays, which is why the central value is well above 1 m².

*Method.* Rates by band, $\lambda_h = \sum_j n_{h,j}(\sqrt{a}+\sqrt{A_j})^2 v_{\mathrm{rel},h}$, are integrated along each trajectory with the residence fractions of the (possibly eccentric) orbit at each time; the two years at 513 km are added. $P(\geq 1) = 1 - e^{-N_c}$.

*Result.* Table 2.1 gives the central case with the flight area; the full set is in `analysis/ch02_population.out.json`.

**Table 2.1** — Expected collisions of EOSAT-1 with catalogued objects, flight area 0.07 m², intact objects 10 m², fragments 0.01 m².

| Case | Operations, 2 yr at 513 km | Decay phase | Total $N_c$ | $P(\geq 1)$ | Constant-shell estimate |
|---|---|---|---|---|---|
| No disposal, mean activity | 3.25 × 10⁻⁴ | 3.19 × 10⁻³ | 3.52 × 10⁻³ | 3.51 × 10⁻³ | 1.13 × 10⁻³ |
| No disposal, solar minimum | 3.25 × 10⁻⁴ | 9.13 × 10⁻³ | 9.45 × 10⁻³ | 9.41 × 10⁻³ | 2.62 × 10⁻³ |
| Disposal, mean activity | 3.25 × 10⁻⁴ | 4.61 × 10⁻⁴ | 7.85 × 10⁻⁴ | 7.85 × 10⁻⁴ | 5.61 × 10⁻⁴ |
| Disposal, solar minimum | 3.25 × 10⁻⁴ | 1.32 × 10⁻³ | 1.64 × 10⁻³ | 1.64 × 10⁻³ | 1.00 × 10⁻³ |

*[Source: analysis/ch02_population.py, keys P3 "A0.07_Aint10"; GCAT2026]*

The rate at 513 km is 1.62 × 10⁻⁴ collisions per year. The table supports the following observations.

First, the decay phase dominates. Without disposal, the years spent drifting down through the constellation shells between 570 and 340 km contribute ten to thirty times the exposure of the two operational years. A constant-shell estimate, which multiplies the 513 km rate by the total time in orbit, understates the natural-decay exposure by a factor of three to four because it ignores those denser shells.

Second, disposal reduces the exposure by a factor of 4.5 at mean activity and 5.8 at solar minimum, more than the area-time product would suggest (factors 2.0 and 2.6, NUMBERS.md H6c), because the eccentric disposal orbit both shortens the time and spends less of it in the densest bands: its apogee stays near 513 km and its perigee passes quickly through 390 km, where the catalogue density is 1.42 × 10⁻⁸ km⁻³.

Third, the cross-section of the *other* objects drives everything. With intact objects of 1 m² the no-disposal solar-minimum figure drops to 1.29 × 10⁻³; with 30 m² it rises to 2.62 × 10⁻². Treating both objects as points (σ = 0.07 m² for every encounter) gives 1.05 × 10⁻⁶ per year at 513 km and 1.69 × 10⁻⁵ over 16.15 years, two to three orders of magnitude below the values above. The plan's first-order formula $N = n\,v_\mathrm{rel}\,A\,T$ is correct only for point-like debris.

*Check.* The debris-only term at 513 km can be computed by hand: $n$ = 3.754 × 10⁻⁹ km⁻³ = 3.754 × 10⁻¹⁸ m⁻³, $\sigma = (\sqrt{0.07}+\sqrt{0.01})^2$ = 0.1329 m², $v_\mathrm{rel}$ = 9 923 m/s, one year = 3.156 × 10⁷ s, so $\lambda_\mathrm{debris}$ = 1.56 × 10⁻⁷ per year; the script gives 1.562 × 10⁻⁷. The decay histories reproduce the baseline lifetimes exactly (4.95, 14.15, 1.46, 4.17 years). The order of magnitude agrees with O3's estimate for a much larger satellite in the 450–475 km band (about 10⁻² per year for a 30 m² target, scaling with area).

*What this does not include.* Active satellites with manoeuvre capability avoid conjunctions with catalogued objects, and the constellation operator in these shells screens against EOSAT-1 because EOSAT-1 is catalogued. The real collision probability with intact objects during and after EOSAT-1's mission is therefore lower than Table 2.1 by a factor that depends on the other operators' avoidance practice. Chapter 9 treats avoidance and what EOSAT-1 itself must provide.

**Collision probability after the end of life (design-review finding L2-DR-01).** ESA's requirement for clearing the LEO protected region has two parts: the orbit lifetime must be below five years, and the cumulative probability of collision with objects larger than 1 cm, from end of life to re-entry, must be below 10⁻³ [ESSBSTU007, 5.4.2.3 a]. The verification guideline asks for this to be computed with a model compliant with ECSS-E-ST-10-04 (MASTER, for ESA) and with the spacecraft tumbling or in its long-term attitude [ESSBSTU007, 6.2 a, e; ECSSE100004]. EOSAT-1's configuration and O1 do not assess this requirement.

An order-of-magnitude estimate can be made from the open catalogue. The 1–10 cm population is assumed to follow the altitude distribution of catalogued fragmentation debris, scaled by the ratio of ESA's estimate of 1.5 million such objects to the 10 681 catalogued fragments, a factor of 140.4. This is a strong assumption: small debris is spread by the larger velocity changes of small fragments and includes sources (slag, ejecta) with their own distributions, which is exactly what MASTER models. Using the tumbling area of 0.214 m², the catalogued intact objects at 10 m² and the scaled small debris, the cumulative probability from end of life is:

**Table 2.2** — Order-of-magnitude cumulative collision probability with objects larger than 1 cm, end of life to re-entry, tumbling area 0.214 m². Requirement: below 10⁻³.

| Case | All classes, intact 10 m² | 1–10 cm part alone | Intact 1 m² | Intact 30 m² |
|---|---|---|---|---|
| Disposal orbit, mean activity | 5.30 × 10⁻⁴ | 1.39 × 10⁻⁵ | 9.80 × 10⁻⁵ | 1.40 × 10⁻³ |
| Disposal orbit, solar minimum | 1.51 × 10⁻³ | 3.98 × 10⁻⁵ | 2.80 × 10⁻⁴ | 3.99 × 10⁻³ |
| Natural decay, mean activity | 3.67 × 10⁻³ | 9.94 × 10⁻⁵ | 6.82 × 10⁻⁴ | 9.65 × 10⁻³ |
| Natural decay, solar minimum | 1.04 × 10⁻² | 2.84 × 10⁻⁴ | 1.95 × 10⁻³ | 2.73 × 10⁻² |

*[Source: analysis/ch02_population.py, keys P4 and P4_sensitivity_intact_area; DISCOS2026; GCAT2026]*

The estimate brackets the 10⁻³ limit in the disposal case: below it at mean activity with every cross-section assumption except 30 m², and above it at solar minimum unless the intact objects are as small as 1 m². The small debris contributes little at these altitudes, because the fragmentation debris is concentrated near 800 km; the result is driven by the large constellation satellites in the shells the disposal orbit passes through. Without disposal the requirement is not met in any case.

The finding, for the design review, is that the second part of ESA's LEO clearance requirement has not been verified for EOSAT-1 and that a screening estimate does not show compliance with margin. Options are: (a) run the assessment with MASTER and DRAMA, as the requirement intends, before any compliance claim (the action Chapter 5 plans); (b) argue, with the approving agent, how manoeuvrable objects that screen against EOSAT-1 should be counted; (c) shorten the post-mission phase, which Chapter 6 shows is limited by propellant; or (d) for a mission not under ESA's requirements, record the estimate and its basis in the debris mitigation plan, since ISED and the FCC do not set this limit. The finding is registered as L2-DR-01 in Appendix F.

---

## Summary

| Topic | Main points |
|---|---|
| Population (ESA, 17 Nov 2026) | ~47 450 catalogued; ~68 450 > 10 cm; ~1.5 million 1–10 cm; ~230 million 1 mm–1 cm; > 660 fragmentation events; > 17 600 t |
| Public catalogue (GCAT, 1 Dec 2026) | 34 505 objects with orbits: 20 248 payloads, 10 681 debris, 2 122 rocket bodies, 1 454 components |
| Profile | Constellation shells 340–570 km, densest 450–475 km at 3.88 × 10⁻⁷ km⁻³; debris peak 775–800 km; EOSAT-1's band 4.78 × 10⁻⁸ km⁻³ |
| Method | Residence-weighted density; $\lambda = n\sigma v_\mathrm{rel}$ with $\sigma = (\sqrt a + \sqrt{A_j})^2$; $v_\mathrm{rel} = 2v\sin(\gamma/2)$; $P = 1 - e^{-N_c}$ |
| Source and sink | $\mathrm{d}N/\mathrm{d}t = S - N/\tau + \alpha N^2$; stable and unstable equilibria; critical $S_c = 1/(4\alpha\tau^2)$ |
| EOSAT-1 exposure | Decay phase dominates; disposal cuts catalogued-collision exposure by 4.5–5.8; result set by the size of intact objects |
| Finding L2-DR-01 | ESA's 10⁻³ cumulative collision probability (> 1 cm, end of life to re-entry) not verified; screening estimate 5.30 × 10⁻⁴ to 1.51 × 10⁻³ for the disposal orbit |

---

## Problems

1. **Flux at two altitudes.** Using the densities of §2.1.3 (4.783 × 10⁻⁸ km⁻³ at 500–525 km, 1.420 × 10⁻⁸ km⁻³ at 375–400 km) and relative speeds of 9 923 and 10 439 m/s, compute the flux of catalogued objects in m⁻² yr⁻¹ at each altitude, and the point-target collision rate for a 0.07 m² spacecraft. *Answer: 1.50 × 10⁻⁵ and 4.68 × 10⁻⁶ m⁻² yr⁻¹; 1.05 × 10⁻⁶ and 3.28 × 10⁻⁷ per year.*

2. **Residence time.** Show that the time to fall one scale height from a circular orbit is about $HB/(\rho\sqrt{\mu a})$, and evaluate it for $B$ = 77.9 kg/m² at 400, 513 and 800 km with the CIRA-72 table (H = 58.5, 63.8 and 124.6 km; ρ = 3.725 × 10⁻¹², 5.683 × 10⁻¹³ and 1.170 × 10⁻¹⁴ kg/m³). *Answer: 0.746, 5.289 and 491.6 years.*

3. **Critical density.** Derive the condition for the two equilibria of the one-shell model to merge, and show that at that point $N = 1/(2\alpha\tau)$ and $S = 1/(4\alpha\tau^2)$. For the inputs of Worked Example 2.2, what fragment count $F$ would make today's source rate critical? *Answer: $S_c$ scales as $1/F$, so $F$ = 100 × 40.6 = 4 060 fragments retained per collision.*

4. **Reading the trend.** Using ESA's latest environment report, describe the trend of fragmentation events per year over the last two decades. Name two things the trend cannot tell a design team about its own spacecraft. *Answer: open; the trend does not give the fragmentation probability of a given design, nor the altitude and lifetime of the fragments.*

5. **Small debris on the wings.** Suppose the flux of objects larger than 1 cm at 513 km is 1.5 × 10⁻⁵ m⁻² yr⁻¹ [ASSUMPTION for this problem]. EOSAT-1's wings have a one-sided area of 0.286 m². What is the probability that at least one such object strikes a wing in two years if the wings face the flux with half their area on average? *Answer: N = 1.5 × 10⁻⁵ × 0.143 × 2 = 4.29 × 10⁻⁶; P ≈ 4.29 × 10⁻⁶.*

6. **Tracked density understates risk.** Explain in one paragraph why the density of tracked objects understates the collision risk of a CubeSat, giving two separate reasons. *Answer: the untracked 1–10 cm population, about 32 times larger, can disable a spacecraft and cannot be avoided; and the catalogue does not include all tracked objects (GCAT lists 72.7 % of ESA's count).*

7. **Which area?** Repeat the disposal-orbit rows of Table 2.1 with the tumbling area of 0.214 m² (results in the script output, key "A0.214_Aint10"). When is each area the right one to use? *Answer: total $N_c$ 8.79 × 10⁻⁴ (mean) and 1.84 × 10⁻³ (solar minimum). The flight area applies while attitude is controlled with the wings edge-on to the flow; the tumbling mean area applies after passivation and is the one ESA's verification method asks for in free drift.*

8. **Disposal as a collision measure.** From Table 2.1, compute the factor by which disposal reduces EOSAT-1's expected collisions with catalogued objects, at mean activity and at solar minimum, and explain why it is larger than the reduction in the area-time product. *Answer: 3.52 × 10⁻³/7.85 × 10⁻⁴ = 4.5 and 9.45 × 10⁻³/1.64 × 10⁻³ = 5.8; the disposal orbit spends less time in the dense constellation shells below 500 km than natural decay does.*

---

## References

Keys refer to `SOURCES.md` of this volume.

DAmbrosio2023 (further reading); DISCOS2026; ECSSE100004; ESAHealthIndex2025; ESASER2026; ESSBSTU007; GCAT2026; IADC2025; Kessler1978 (further reading); KesslerAnzMeador2001; Lewis2020 (further reading); series volume O3.
