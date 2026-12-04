# Chapter 2 — Probability of Failure: the Reliability Functions

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 15 §15.4.5 (exponential reliability, series and parallel); first-year probability (distributions, expectation, conditional probability). Primary documents: ECSS-Q-ST-30C Rev.1, *Dependability*; Kaminskiy, *CubeSat Data Analysis* (NASA GSFC, 2015); Langer and Bouwmeester, "Reliability of CubeSats" (SmallSat 2016).

Reliability engineering rests on four functions of time and the relations between them. Once they are in hand, every later tool in this book (block diagrams, fault trees, life testing, prediction) is a way of computing one of them for a more complicated system. This chapter defines the functions, derives each from the others, and introduces the three distributions that cover most spacecraft failure behaviour: the exponential, the Weibull and the lognormal. It explains why a mean time between failures describes a rate and says nothing about lifetime, and why the "bathtub curve" of textbooks is worth taking seriously for CubeSats only in its first part. It ends by computing EOSAT-1 reliabilities from the planning failure rates that Chapters 3 to 6 use, and by reading the published survival curve of launched CubeSats in the same terms.

## Learning objectives

By the end of this chapter, you will be able to:

1. Define reliability, unreliability, failure density and hazard rate, and derive each from the others.
2. Use the exponential, Weibull and lognormal distributions, and say which failure mechanisms each describes.
3. Explain why MTBF describes a rate rather than a lifetime, and compute the probability of surviving one MTBF.
4. Interpret the bathtub curve and relate a Weibull shape parameter below 1 to infant mortality, using the CubeSat record.
5. Convert between FIT, failures per $10^6$ h and MTBF, and between operating time and calendar time with a duty cycle and a dormant failure rate.

---

## 2.1 Reliability as a probability

### 2.1.1 The four functions

ECSS-Q-ST-30C Rev.1 treats reliability as one attribute of dependability, alongside availability and maintainability, and expresses it as the probability that an item performs a required function under given conditions for a given time interval [ECSS-Q-ST-30C-R1]. The definition has three parts, and each matters in practice. "Required function" means that reliability is always the reliability *of a function*: a spacecraft whose imager has failed is unreliable for imaging and may be perfectly reliable as a beacon. "Given conditions" means the environment and the operating profile are part of the statement. "Time interval" means a reliability number without a time attached is meaningless.

Let $\tau$ be the random time to failure of an item, measured from the start of the interval. The four functions are defined from its distribution.

The **unreliability**, or cumulative distribution function, is the probability that the item has failed by time $t$:

$$F(t)=P(\tau\le t)$$

The **reliability**, or survival function, is its complement:

$$R(t)=P(\tau>t)=1-F(t)$$

The **failure density** is the derivative of the unreliability, so that $f(t)\,dt$ is the probability of failure in the short interval from $t$ to $t+dt$:

$$f(t)=\frac{dF}{dt}=-\frac{dR}{dt}$$

The **hazard rate**, also called the instantaneous failure rate, is the probability of failure in that interval *given survival to* $t$, per unit time:

$$h(t)=\lim_{\Delta t\to 0}\frac{P(t<\tau\le t+\Delta t\mid\tau>t)}{\Delta t}=\frac{f(t)}{R(t)}$$

The last step uses the definition of conditional probability, $P(A\mid B)=P(A\cap B)/P(B)$, with $A$ the failure in the interval and $B$ survival to $t$.

The difference between $f$ and $h$ is the difference between two questions an engineer asks. The failure density answers "of the units we launch today, what fraction will fail in month 30?". The hazard rate answers "of the units still working at month 30, what fraction will fail in the following month?". The second question is the one an operations team cares about, and the one that a constant "failure rate" in a handbook is a model of.

The hazard rate determines the other three functions. Writing $h=-R'/R=-\frac{d}{dt}\ln R$ and integrating from 0, with $R(0)=1$:

$$R(t)=\exp\left[-\int_0^t h(u)\,du\right]$$

The integral $H(t)=\int_0^t h(u)\,du$ is the **cumulative hazard**. Then $F=1-R$ and $f=hR$. The **mean time to failure** follows by integrating the survival function, a result obtained from $E[\tau]=\int_0^\infty t f(t)\,dt$ by parts:

$$\mathrm{MTTF}=\int_0^\infty R(t)\,dt$$

These relations hold for any distribution. They are what lets a reliability engineer move between a failure rate quoted by a supplier, a probability of mission success, and the life-test data of Chapter 7.

### 2.1.2 Mission time, operating time and duty cycle

The time in $R(t)$ must be the time during which the failure mechanism acts. For a unit powered continuously it is calendar time since launch. For a unit powered only part of the time it depends on whether the unit can fail while switched off.

Let a unit operate for a fraction $D$ of calendar time (its duty cycle), fail at hazard $\lambda$ while operating, and fail at a dormant hazard $d\lambda$ while off, with $0\le d\le 1$. Over a calendar interval $T$ it accumulates $DT$ operating hours and $(1-D)T$ dormant hours, so for constant hazards its effective calendar hazard and reliability are

$$\lambda_{\mathrm{eff}}=\lambda\left[D+(1-D)\,d\right]$$

$$R(T)=\exp\left(-\lambda_{\mathrm{eff}}T\right)$$

Two limits check the expression. With $d=0$ the unit cannot fail when off and $R=e^{-\lambda DT}$, which is reliability in operating time. With $d=1$ the switch makes no difference and $R=e^{-\lambda T}$. The C2O planning table used throughout this book sets the dormant ratio at $d=0.1$ for switched-off units [EXTENSION X3], a planning value with no claim to precision; Chapter 3 shows that the result for a cold-redundant pair is insensitive to it in the range that matters. Thermal cycling, radiation dose and some chemical mechanisms act whether a unit is powered or not, which is why $d$ is not zero, and why switching a unit on and off can itself add failure mechanisms (inrush current, connector and solder-joint cycling) that a simple duty-cycle model leaves out.

### 2.1.3 Events on demand

Some functions are needed once, or a few times, at moments set by the mission: a burn-wire release, a deployment hinge, a separation switch, a pyrotechnic valve. Their reliability is better expressed as a probability of success per demand, $p$, than as a function of time. If the item must also survive the time before the demand, its reliability is the product of the two,

$$R=p\,e^{-\lambda t_d}$$

where $t_d$ is the time from launch to the demand. For a release fired in the first hours after separation, $\lambda t_d$ is negligible and $Rpprox p$. For an item demanded $n$ times with independent outcomes, the probability that every demand succeeds is $p^n$. A probability per demand cannot be converted into an equivalent failure rate without saying how often the demand occurs, which is why the planning table of §2.6.4 carries one-shot probabilities in a separate column and Chapter 3 treats them as their own block type. How such a probability is demonstrated by a finite number of qualification firings is the success-run problem of Chapter 7.

## 2.2 The exponential model

### 2.2.1 Constant hazard and memorylessness

The simplest model sets the hazard rate constant, $h(t)=\lambda$. The relations of §2.1.1 give at once

$$R(t)=e^{-\lambda t}$$

$$f(t)=\lambda e^{-\lambda t}$$

$$\mathrm{MTTF}=\int_0^\infty e^{-\lambda t}\,dt=\frac{1}{\lambda}$$

The exponential distribution is **memoryless**: the probability of surviving a further interval $s$, given survival to $t$, does not depend on $t$,

$$P(\tau>t+s\mid\tau>t)=\frac{e^{-\lambda(t+s)}}{e^{-\lambda t}}=e^{-\lambda s}$$

A used unit is as good as a new one. This is a strong physical claim. It describes failures caused by events that arrive at random and do not depend on the unit's history, such as a single-event burnout from a heavy ion or an overstress from an external transient. It does not describe wear, fatigue or the slow growth of a manufacturing defect. The exponential model became the default in electronics reliability because, in a large population of mixed parts each with its own mechanisms, the aggregate failure rate after the early failures have been weeded out can be roughly constant, and because it makes the arithmetic of complex systems easy (§3.2). Chapter 4 looks at what the convenience costs.

### 2.2.2 MTBF, FIT and what $R(\mathrm{MTBF})=e^{-1}$ means

For a repairable item the mean time between failures (MTBF) is the mean operating time between successive failures; for a non-repairable item, which every unit on a spacecraft is, the correct term is mean time to failure. Suppliers quote MTBF either way, and for a constant hazard both equal $1/\lambda$. Failure rates of electronic parts are usually quoted in FIT, failures per $10^9$ device-hours, or in failures per $10^6$ hours. The conversions are

$$\lambda\,[\mathrm{h^{-1}}]=\mathrm{FIT}\times10^{-9}$$

$$\mathrm{MTBF}\,[\mathrm{h}]=\frac{10^{9}}{\mathrm{FIT}}$$

The OBC planning rate of 1500 FIT is 1.5 failures per $10^6$ h, $\lambda=1.5\times10^{-6}\,\mathrm{h^{-1}}$, and an MTBF of 666 667 h, which is 76.1 years (analysis/ch02_distributions.py, 2A).

An MTBF of 76 years does not mean the OBC will work for 76 years, nor that it will probably work for EOSAT-1's three. At $t=\mathrm{MTBF}$,

$$R(\mathrm{MTBF})=e^{-1}=0.3679$$

so an exponentially distributed unit has a 63 % chance of having failed by its MTBF (2B). MTBF is a parameter of the distribution, the reciprocal of the hazard rate, and carries no information about wear-out life at all; the exponential model has no wear-out. Quoting a unit as having "an MTBF of 76 years" to a project manager invites the inference that it will last the mission with room to spare. The useful statement is the reliability over the mission: 0.9613 for one OBC over three years (§2.6.1). Problem 2.3 asks you to put this into words a manager would not misread.

For small $\lambda t$ the exponential is well approximated by its first-order expansion,

$$R(t)\approx1-\lambda t\qquad(\lambda t\ll1)$$

which is how many engineers estimate reliabilities in their heads. The relative error of the approximation is about $(\lambda t)^2/2$; for the OBC over three years, $\lambda T=0.0394$ and the error is 0.080 % (2A). The approximation always underestimates $R$, so it is conservative.

## 2.3 The Weibull model

### 2.3.1 Shape and scale

The Weibull distribution generalises the exponential with a hazard that is a power of time:

$$h(t)=\frac{\beta}{\eta}\left(\frac{t}{\eta}\right)^{\beta-1}$$

Integrating gives the cumulative hazard $(t/\eta)^\beta$, and so

$$R(t)=\exp\left[-\left(\frac{t}{\eta}\right)^{\beta}\right]$$

$$f(t)=\frac{\beta}{\eta}\left(\frac{t}{\eta}\right)^{\beta-1}\exp\left[-\left(\frac{t}{\eta}\right)^{\beta}\right]$$

The **shape parameter** $\beta$ sets how the hazard changes with time, and the **scale parameter** $\eta$, called the characteristic life, sets the time scale. The exponent $\beta-1$ sets the regime:

- $\beta<1$: the hazard falls with time. Weak units fail early and the survivors are stronger than the population was at the start. This is **infant mortality**, and it is the signature of manufacturing defects, workmanship escapes and design errors that show up in the first hours of operation.
- $\beta=1$: the hazard is constant at $1/\eta$ and the Weibull reduces to the exponential.
- $\beta>1$: the hazard rises with time. This is **wear-out**: bearing lubricant depletion, fatigue, battery capacity fade, the slow growth of a crack.

Figure 2.1 plots the four functions for $\beta$ = 0.5, 1 and 3 on a time axis scaled by $\eta$.

![Figure 2.1](figures/out/fig_d4_02_1_reliability_functions.png)

**Figure 2.1** — Failure density, unreliability, reliability and hazard rate for Weibull distributions with shape $\beta$ = 0.5, 1 (exponential) and 3, time in units of the characteristic life $\eta$. All three curves pass through $R=e^{-1}$ at $t=\eta$. The $\beta$ = 0.5 density is infinite at $t=0$ and its hazard falls throughout; the $\beta$ = 3 density peaks near $0.87\eta$ and its hazard grows as $t^2$.

*[Source: figures/scripts/fig_d4_02_1_reliability_functions.py, analytic]*

### 2.3.2 Characteristic life, median and mean

At $t=\eta$, $R(\eta)=e^{-1}=0.368$ for every value of $\beta$, which is why $\eta$ is called the characteristic life: it is the time by which 63.2 % of a population has failed, whatever the shape. The **median life**, at which half has failed, follows from $R(t_{50})=0.5$:

$$t_{50}=\eta\,(\ln2)^{1/\beta}$$

The **mean life** follows from the MTTF integral, which for the Weibull evaluates to a gamma function:

$$\mathrm{MTTF}=\eta\,\Gamma\!\left(1+\frac{1}{\beta}\right)$$

For $\beta<1$ the mean lies well above the median, because a few survivors live for a long time and pull the mean up. That skew is the first thing to remember when reading CubeSat statistics, where $\beta$ is well below 1.

## 2.4 The lognormal model and wear-out

Many wear-out mechanisms are the product of many small multiplicative effects: a crack that grows by a fraction of its length each cycle, a diffusion process whose rate depends exponentially on a scattered activation energy. The logarithm of the life is then a sum of many small terms and tends, by the central limit theorem, to a normal distribution. The life itself is **lognormal**, with

$$F(t)=\Phi\left(\frac{\ln t-\mu}{\sigma}\right)$$

where $\Phi$ is the standard normal distribution function, $e^{\mu}$ is the median life and $\sigma$ is the standard deviation of $\ln t$. The mean is $e^{\mu+\sigma^2/2}$. The lognormal hazard rises from zero, peaks and then falls slowly; over the range that matters for a mission (well before the median) it behaves like a rising hazard.

An illustrative example shows the character of a wear-out distribution. Take a mechanism with a median life of 10 years and $\sigma=0.5$ (illustrative values; no EOSAT-1 unit is claimed to follow them). Its reliability is 0.9920 at three years, 0.9172 at five and 0.500 at ten; its mean life is 11.33 years; and its hazard rises from 0.0148 per year at three years to 0.160 per year at ten (2G). A mission of three years sees almost nothing of this mechanism; one of eight years sees a hazard more than ten times larger. Wear-out reliability is therefore governed by margin between the mission duration and the onset of wear, which is set by design and demonstrated by life testing (Chapter 7), and a constant failure rate cannot describe it.

Spacecraft wear-out mechanisms of this kind include reaction wheel bearings, solar array drive slip rings, battery capacity fade with cycling, and the depletion of a consumable such as propellant or lubricant. For EOSAT-1 over three years in a 513 km orbit, the battery's cycle count is the wear-out item most likely to matter; S3, *Spacecraft Power Systems*, sizes it, and Chapter 7 returns to life testing of such items.

## 2.5 The bathtub curve, and the evidence for its first part in CubeSats

Reliability textbooks draw the hazard rate of a population over its life as a bathtub: a falling infant-mortality branch, a flat region of random failures, and a rising wear-out branch. It is a useful picture with a caveat. The curve is the sum of the hazards of different mechanisms in a mixed population, and a given unit type may show only one or two of the three regions over the time that matters. For a spacecraft the time that matters is the mission, and the evidence is that small spacecraft spend much of it in the first region.

NASA Goddard's 2015 analysis of the Saint Louis University CubeSat database fitted a two-parameter Weibull distribution to the times to failure of launched CubeSats and obtained $\beta\approx0.54$ and $\eta\approx200.25$ days, with a coefficient of determination $R^2=0.92$ that the author describes as a poor fit [KAMINSKIY-GSFC-2015, §6.3.2]. The same report gives a non-parametric Kaplan–Meier median life of 110 days and a survival curve whose values at 30, 365 and 1000 days are approximately 0.60, 0.34 and 0.19 [KAMINSKIY-GSFC-2015, §6.3.1, Table 6-1]. The data set is small (96 records with a mission end date, 62 with usable time-to-failure values) and the report itself stresses that missing design-life data make reliability estimation difficult. Langer and Bouwmeester analysed 178 launched CubeSats with non-parametric and parametric methods, including single and mixture Weibull fits, and addressed spacecraft that were dead on arrival as a separate question [LANGER-BOUWMEESTER-2016].

*[Source: KAMINSKIY-GSFC-2015, §3, §6.3.1–6.3.2; LANGER-BOUWMEESTER-2016, abstract]*

The numbers that follow from the GSFC fit are computed in analysis/ch02_distributions.py (2C). The Weibull median is $200.25\times(\ln2)^{1/0.54}=101.6$ days, 7.7 % below the Kaplan–Meier median of 110 days, which is consistent with the report's comment on fit quality. The Weibull mean is $200.25\,\Gamma(1+1/0.54)=350.9$ days, three and a half times the median, the skew of §2.3.2 at work. The fitted survival is 0.699 at 30 days, 0.251 at one year and 0.092 at 1000 days; at one year the Kaplan–Meier estimate is higher, about 0.34, and at 1000 days higher still, about 0.19, so the single Weibull underestimates the long-term survivors. A straight-line fit of $\ln(-\ln R)$ against $\ln t$ through the three Kaplan–Meier points gives $\beta=0.329$ and $\eta=243$ days (2D), an even more strongly falling hazard. The two fits differ because they rest on different data (the regression uses survival estimates that include censored spacecraft still working at the cut-off; the GSFC fit uses times to failure), and both say the same thing qualitatively: $\beta$ well below 1.

The falling hazard has a direct reading. At 30 days the GSFC Weibull hazard is $6.46\times10^{-3}$ per day; at one year it is $2.05\times10^{-3}$ per day, a factor of 3.16 lower. A CubeSat that has survived its first month is, on this evidence, three times less likely to fail in a given day than it was at the start of that month.

Figure 2.2 places the GSFC hazard on a bathtub. The constant branch shown is EOSAT-1's single-string prediction from Chapter 3, expressed as an equivalent constant hazard: $R=0.629$ at three years corresponds to $4.23\times10^{-4}$ per day, or 17 610 FIT for the whole spacecraft (2H). The GSFC hazard at one year is 4.8 times that value, and at three years still 2.9 times. The wear-out branch is drawn for illustration only.

![Figure 2.2](figures/out/fig_d4_02_2_bathtub.png)

**Figure 2.2** — A bathtub hazard built from three terms: the GSFC Weibull hazard of launched CubeSats ($\beta$ = 0.54, $\eta$ = 200.25 d), EOSAT-1's single-string prediction as an equivalent constant hazard ($4.23\times10^{-4}$ per day), and an illustrative wear-out term. Over a three-year mission the infant-mortality term dominates the sum; the constant term that prediction methods compute is the smallest of the three until well after the mission.

*[Source: figures/scripts/fig_d4_02_2_bathtub.py; KAMINSKIY-GSFC-2015; analysis/ch02_distributions.py (2C, 2H)]*

Some caution is needed before reading too much into this. The data set mixes very different missions, from student 1U spacecraft to commercial constellations, and the GSFC report notes that one commercial operator accounts for a large share of its records. And a Weibull with $\beta<1$ fitted to a population can arise from a mixture of a sub-population that fails almost at once (dead on arrival) and one that is nearly constant-rate, which is why Langer and Bouwmeester also fitted mixtures. The practical conclusion for a CubeSat project survives these cautions. The failures that end CubeSat missions come early, they are not described by the constant-rate models of prediction handbooks, and the defences against them are workmanship, screening and functional test time, the subjects of Chapters 7, 9 and 13.

## 2.6 EOSAT-1: from FIT to three-year reliability

### 2.6.1 Worked example: one OBC over the design life

**Inputs.**

- Design life $T$ = 3.0 years from `sim/configs/eosat1/subsystems/eps.yaml: array_losses.design_life_years`, which is the sizing case for end-of-life power; with 365.25 days per year, $T$ = 26 298 h. The book uses this design life as the mission-success horizon [EXTENSION X1].
- OBC failure rate: 1500 FIT, the `obc` entry of the C2O planning table `design/configs/reliability_rates.yaml` [EXTENSION X2]. The table describes itself as order-of-magnitude CubeSat planning values rather than quotations of a handbook or a datasheet; Chapter 4 discusses what that means.
- Assumption: constant hazard (exponential model), OBC powered continuously. Both OBCs are fed from the non-switchable `obc` power line (`manual/04_obdh.md` §2.1); the active unit runs all the time.

**Method.** Convert FIT to a rate, multiply by the mission time and apply $R=e^{-\lambda T}$.

$$\lambda=1500\times10^{-9}\,\mathrm{h^{-1}}=1.5\times10^{-6}\,\mathrm{h^{-1}}$$

$$\lambda T=1.5\times10^{-6}\times26\,298=0.0394$$

$$R(T)=e^{-0.0394}=0.9613$$

**Result.** One OBC survives the three-year design life with probability 0.9613; its unreliability is 0.0387 (analysis/ch02_distributions.py, 2A; the same value appears as H2 in NUMBERS.md).

**Sanity checks.** The first-order approximation gives $1-\lambda T=0.9606$, 0.080 % below the exact value, as expected for $\lambda T=0.04$. The MTBF of 76.1 years is 25 times the mission, so the unit should survive with a probability near $1-T/\mathrm{MTBF}=1-1/25.4$, which it does. Dimensionally, FIT × $10^{-9}$ is per hour and $T$ is in hours.

Figure 2.3 plots $R(t)$ for the single OBC over five years, together with the cold-redundant pair OBC-A/B that EOSAT-1 actually flies. The pair is the subject of Chapter 3 (§3.4); its three-year reliability is 0.99917, so the spare reduces the probability of losing the OBC function by a factor of 46.5.

![Figure 2.3](figures/out/fig_d4_02_3_obc_rt.png)

**Figure 2.3** — Reliability of the EOSAT-1 OBC over five years at the planning rate of 1500 FIT: a single unit (exact and first-order) and the cold-standby pair OBC-A/B with dormant ratio 0.1. At the three-year design life the single unit reaches 0.9613 and the pair 0.99917.

*[Source: figures/scripts/fig_d4_02_3_obc_rt.py; analysis/ch03_rbd_eosat1.py (3B)]*

### 2.6.2 Worked example: reading the CubeSat survival curve

**Inputs.** The GSFC Weibull parameters $\beta$ = 0.54 and $\eta$ = 200.25 d, and the Kaplan–Meier median of 110 d and approximate survival values at 30, 365 and 1000 d [KAMINSKIY-GSFC-2015].

**Method.** Apply $R(t)=\exp[-(t/\eta)^\beta]$, the median and mean formulas of §2.3.2, and the hazard ratio $h(t_1)/h(t_2)=(t_1/t_2)^{\beta-1}$, which does not depend on $\eta$.

**Results** (analysis/ch02_distributions.py, 2C).

- First-year survival after launch: $R(365.25\,\mathrm{d})=\exp[-(365.25/200.25)^{0.54}]=0.251$.
- Median life 101.6 d; mean life 350.9 d.
- Hazard at 30 d relative to the hazard at 365 d: $(30/365)^{-0.46}=3.16$.

**Checks.** The mean was also obtained by numerical integration of $R(t)$ from 0 to infinity (350.9 d, agreeing to the digits shown), and the unreliability at one year by numerical integration of $f=hR$ (0.7493, equal to $1-R$ from the closed form). The median of 101.6 d sits 7.7 % below the independent Kaplan–Meier median of 110 d. As a contrast, an exponential model forced through the same 110-day median ($\lambda=\ln2/110$ per day) predicts survival of 0.828 at 30 days and 0.100 at one year (2C). It overpredicts early survival and underpredicts later survival, which is exactly the error a constant hazard makes when the true hazard falls. Chapter 4 (Problem 4.2) asks you to show that no constant-rate model can match both the median and the one-year survival.

### 2.6.3 Worked example: duty cycle of the S-band transmitter

**Inputs.**

- Transceiver planning rate 2000 FIT (C2O table, `transceiver`).
- Transmitter duty: EOSAT-1's S-band transmitter is on the switchable `ttc_tx` line, default off and commanded on for passes (`eps.yaml: power_lines`). Running `sim/tools/power_budget.py` on the flying configuration, with its five-station contact statistics and the auto-transmit hold of `simulation.yaml`, gives a transmit duty of 0.332 (analysis/data/ch03_power_budget.json, written by analysis/ch03_one_wing_power.py).
- Dormant ratio $d$ = 0.1 [EXTENSION X3].
- Assumption, for this example only: the whole transceiver rate applies to the transmit chain and only while it transmits. In reality the receiver runs all the time on the non-switchable `ttc_rx` line; Chapter 3 keeps the conservative always-on rate for the transponder block.

**Method.** Compare three models over $T$ = 26 298 h: always on ($R=e^{-\lambda T}$), operating time only ($R=e^{-\lambda DT}$) and operating time plus dormant hazard ($R=e^{-\lambda[D+(1-D)d]T}$).

**Results** (2E). Always on: 0.9488. Operating time only, 8737 operating hours: 0.9827. With the dormant hazard: effective rate 798 FIT, $R$ = 0.9792.

**Checks.** The dormant model lies between the two limits, as it must. The effective rate equals $2000\times(0.332+0.668\times0.1)$ FIT. The choice of model moves the unreliability from 0.0512 to 0.0208, a factor of 2.47, which is larger than many of the design changes a team will argue about. Stating the time base of every reliability number is part of the job; a reliability requirement or a supplier figure without it cannot be compared with anything.

### 2.6.4 The planning-rate table as MTBF and three-year reliability

Table 2.1 converts the whole C2O planning table to MTBF and three-year reliability, with the one-shot probabilities of deployable items applied once. Chapter 3 assembles these numbers into the EOSAT-1 block diagram.

**Table 2.1** — C2O planning failure rates (`design/configs/reliability_rates.yaml`) as MTBF and reliability over EOSAT-1's 3.0-year design life (26 298 h). Planning values, explicitly not handbook or supplier figures [EXTENSION X2].

| Unit type | FIT | MTBF (h) | MTBF (years) | $R$(3 y) | One-shot | $R$(3 y) with one-shot |
|---|---|---|---|---|---|---|
| battery | 800 | 1 250 000 | 142.6 | 0.9792 | none | 0.9792 |
| eps | 1500 | 666 667 | 76.1 | 0.9613 | none | 0.9613 |
| solar_array | 400 | 2 500 000 | 285.2 | 0.9895 | 0.99 | 0.9796 |
| obc | 1500 | 666 667 | 76.1 | 0.9613 | none | 0.9613 |
| transceiver | 2000 | 500 000 | 57.0 | 0.9488 | none | 0.9488 |
| antenna | 100 | 10 000 000 | 1140.8 | 0.9974 | 0.98 | 0.9774 |
| reaction_wheel | 1500 | 666 667 | 76.1 | 0.9613 | none | 0.9613 |
| star_tracker | 1500 | 666 667 | 76.1 | 0.9613 | none | 0.9613 |
| magnetorquer | 100 | 10 000 000 | 1140.8 | 0.9974 | none | 0.9974 |
| sun_sensor | 300 | 3 333 333 | 380.3 | 0.9921 | none | 0.9921 |
| gnss | 1000 | 1 000 000 | 114.1 | 0.9740 | none | 0.9740 |
| thruster | 2000 | 500 000 | 57.0 | 0.9488 | none | 0.9488 |
| thermal | 100 | 10 000 000 | 1140.8 | 0.9974 | none | 0.9974 |
| structure | 10 | 100 000 000 | 11 407.7 | 0.9997 | none | 0.9997 |
| payload | 1000 | 1 000 000 | 114.1 | 0.9740 | none | 0.9740 |
| harness | 50 | 20 000 000 | 2281.5 | 0.9987 | none | 0.9987 |
| default (unlisted types) | 1000 | 1 000 000 | 114.1 | 0.9740 | none | 0.9740 |

*[Source: analysis/ch02_distributions.py (2F); design/configs/reliability_rates.yaml]*

The table repays a second look. The MTBFs run from 57 years to over 11 000 years, numbers no one would claim as lifetimes, which shows again that an MTBF expresses a rate. And the one-shot deployment probabilities (0.98 for an antenna release, 0.99 for a solar array) cost more reliability than three years of operation does for the same item. For the antenna type the three-year operating unreliability is 0.0026 and the deployment unreliability 0.02, 7.6 times larger. Chapter 3 shows that the S-band patch release is the fourth-largest contributor to EOSAT-1's predicted unreliability for this reason.

---

## Summary

- Reliability $R(t)$, unreliability $F(t)$, failure density $f(t)$ and hazard rate $h(t)$ are linked by $F=1-R$, $f=-R'$, $h=f/R$ and $R=\exp(-\int h)$; MTTF is the integral of $R$.
- The exponential model has a constant hazard and no memory. Its MTBF is $1/\lambda$, and a unit has only a 0.368 chance of surviving to its MTBF, so MTBF should be read as a rate parameter.
- The Weibull hazard falls ($\beta<1$, infant mortality), stays constant ($\beta=1$) or rises ($\beta>1$, wear-out). Its characteristic life $\eta$ is where $R=e^{-1}$; its median is $\eta(\ln 2)^{1/\beta}$ and its mean $\eta\,\Gamma(1+1/\beta)$.
- Lognormal lives describe multiplicative wear-out; over a mission well short of the median they behave as a rising hazard, and margin to the onset of wear is what matters.
- Launched CubeSats show a strongly falling hazard: the GSFC Weibull fit has $\beta$ = 0.54, first-year survival 0.251 and a hazard at 30 days 3.16 times that at one year. EOSAT-1's constant-rate prediction is the smallest term in its own bathtub.
- EOSAT-1's OBC has $R(3\,\mathrm{y})$ = 0.9613 at the planning rate; the time base (calendar, operating, with dormant hazard) can move a unit's unreliability by a factor of 2.47, as the S-band transmitter example shows.

## Problems

**2.1** Starting from $h(t)=f(t)/R(t)$, show that $R(t)=\exp[-\int_0^t h(u)\,du]$. Derive $R(t)$, $f(t)$ and the MTTF for a constant hazard $\lambda$, and show that the exponential distribution is memoryless.

**2.2** A reaction wheel supplier quotes an MTBF of 120 000 h. Assuming a constant hazard and continuous operation, compute the wheel's reliability at 1, 3 and 5 years (365.25 days per year). After how many hours, and years, does the reliability fall to 0.95?

**2.3** Compute the probability that an exponentially distributed unit survives to its MTBF. Write two sentences for a project manager explaining why "the OBC has an MTBF of 76 years" does not mean the OBC will last the mission with room to spare, and what number you would quote instead.

**2.4** For the GSFC CubeSat Weibull ($\beta$ = 0.54, $\eta$ = 200.25 d), compute the median life, the mean life and the reliability at 30 days. Explain why the mean is so much larger than the median.

**2.5** Convert the C2O planning rates for the battery, transceiver and payload to failures per $10^6$ h, MTBF in hours and in years, and reliability over three years. Check your answers against Table 2.1.

**2.6** A 1000 FIT unit operates at 25 % duty over three years (26 298 h). Compute its reliability (a) assuming it is always on, (b) counting operating time only, and (c) counting operating time plus a dormant hazard of 0.1 of the operating rate. Which would you use in a block diagram, and why?

**2.7** The approximate Kaplan–Meier survival of launched CubeSats is 0.60 at 30 d, 0.34 at 365 d and 0.19 at 1000 d. Plot $\ln(-\ln R)$ against $\ln t$, fit a straight line, and recover the Weibull shape and characteristic life. Compare your shape with the GSFC value of 0.54 and suggest why they differ.

**2.8** For the lognormal wear-out example of §2.4 (median 10 years, $\sigma$ = 0.5), compute the reliability at 3 and 5 years. By what factor does the hazard grow between 3 and 10 years? What does this imply for a decision to extend EOSAT-1's mission from three years to eight?

### Answers

**2.1** $R(t)=e^{-\lambda t}$, $f(t)=\lambda e^{-\lambda t}$, MTTF $=1/\lambda$; $P(\tau>t+s\mid\tau>t)=e^{-\lambda s}$, independent of $t$.

**2.2** $R$ = 0.9296 (1 y), 0.8032 (3 y), 0.6940 (5 y). $R$ = 0.95 at 6155 h = 0.70 y.

**2.3** $R(\mathrm{MTBF})=e^{-1}=0.3679$. Quote the reliability over the mission: 0.9613 over three years for one OBC, 0.99917 for the cold pair.

**2.4** Median 101.6 d; mean 350.9 d; $R(30\,\mathrm{d})$ = 0.699. With $\beta<1$ a few long-lived survivors pull the mean far above the median.

**2.5** Battery 0.8 per $10^6$ h, 1 250 000 h, 142.6 y, 0.9792; transceiver 2.0 per $10^6$ h, 500 000 h, 57.0 y, 0.9488; payload 1.0 per $10^6$ h, 1 000 000 h, 114.1 y, 0.9740.

**2.6** (a) 0.9740; (b) 0.99345; (c) 0.99149. Use (c) unless the unit's off-state failure mechanisms are known; (a) is the conservative bound.

**2.7** $\beta$ = 0.329, $\eta$ = 243 d ($r^2$ = 0.9924). The Kaplan–Meier points include spacecraft still working at the data cut-off, and the long-lived survivors flatten the curve; the GSFC fit uses times to failure only.

**2.8** $R(3\,\mathrm{y})$ = 0.9920, $R(5\,\mathrm{y})$ = 0.9172. The hazard grows from 0.0148 to 0.160 per year, a factor of 10.8. A mission extension to eight years moves operations into the wear-out region of such a mechanism, and the extension decision needs life-test evidence or in-orbit trending; the constant-rate prediction says nothing about this mechanism.

## References

- [ECSS-Q-ST-30C-R1] ECSS, *Space product assurance — Dependability*, ECSS-Q-ST-30C Rev.1, 15 February 2017.
- [KAMINSKIY-GSFC-2015] Kaminskiy, M., *CubeSat Data Analysis*, NASA GSFC Code 371, November 2015.
- [LANGER-BOUWMEESTER-2016] Langer, M. and Bouwmeester, J., "Reliability of CubeSats — Statistical Data, Developers' Beliefs and the Way Forward", SSC16-X-2, 30th Annual AIAA/USU Conference on Small Satellites, 2016.
- C2O planning failure rates: `design/configs/reliability_rates.yaml` (unverified planning values, see EOSAT1_EXTENSIONS.md X2).
