# Chapter 7 — Life Testing, Weibull Analysis and Reliability Demonstration

> **Recommended background.** Chapter 2 (reliability functions, the exponential and Weibull models, the GSFC CubeSat fit) and Chapter 4 (prediction and the gap between prediction and the flight record). Basic statistics: the binomial and Poisson distributions, likelihood, and confidence intervals. Volume V1, *Assembly, Integration and Test*, owns EOSAT-1's environmental test programme; this chapter is about what tests can say about reliability.

Every reliability number so far in this book has been a prediction: a failure rate from a planning table, combined through a block diagram or a fault tree. A prediction is an argument about the future. A test produces evidence, and product assurance engineers are asked, at every review, how much evidence the project has. The answers come from a small set of statistical tools: the success-run formula for one-shot devices, the χ² bound for units tested for a fixed time, Weibull analysis for life data that include units still working, and acceleration models that let a short test stand in for a long mission. Each has assumptions that decide whether its answer means anything.

This chapter derives those tools, applies them to EOSAT-1's deployment mechanisms and to the published CubeSat life data, and then asks the question that matters most for a small spacecraft: given that a large fraction of CubeSats fail early, how many hours of powered system testing would EOSAT-1 need before launch to move its first-month survival to a target, and what does the answer depend on?

## Learning objectives

By the end of this chapter, you will be able to:

1. Plan a zero-failure reliability demonstration test and compute the test time for a target reliability and confidence.
2. Fit Weibull parameters to complete and censored life data by rank regression and by maximum likelihood.
3. Use the Arrhenius model to plan an accelerated test and state its assumptions.
4. Explain burn-in and functional test time as defences against infant mortality, with the CubeSat evidence.
5. Estimate the functional test hours EOSAT-1 needs to demonstrate a first-month survival target.

---

## 7.1 What a test can and cannot demonstrate

A reliability test observes a sample and infers a property of the population the sample came from. Its reach is limited by sample size, by representativeness and by the model behind it.

**Sample size.** A test of a few units can only bound a reliability from below, and the bound is weak. A project that deploys a mechanism ten times without a failure has shown, at 90 % confidence, that its reliability exceeds 0.79 (Section 7.2.1). That is useful evidence against a gross design error and almost no evidence about a requirement of 0.98.

**Representativeness.** The units tested must be built like the flight units, and the test must load them the way the mission will. A deployment test on the bench at room temperature says little about a deployment after months in vacuum at −20 °C; a burn-in at 25 °C in air says nothing about radiation. When the test does not reproduce a mechanism, it does not test it, however many hours it runs.

**The model.** Every inference from test to mission rests on a model of how failures happen: constant rate, Weibull wear-out or infant mortality, temperature-driven chemistry. The model carries the result from the test conditions to the mission conditions, and if it is wrong the result is wrong, with confidence intervals that look as precise as before.

ECSS-Q-ST-30C Rev.1 asks the dependability programme to define how each reliability requirement is verified, by analysis, test or a combination [ECSS-Q-ST-30C-R1]. For most spacecraft-level requirements the answer is analysis, because no realistic test can demonstrate them. Tests then play three other parts: they find design and workmanship faults (the main job of the functional and environmental test programme), they demonstrate the reliability of devices that can be tested in numbers (one-shot mechanisms, parts), and they produce the life data from which models are built.

## 7.2 Demonstration tests

### 7.2.1 Zero-failure (success-run) tests

A one-shot device (a burn-wire release, a deployment hinge, a pyrotechnic valve) succeeds on a demand with probability $R$. If $n$ independent and representative trials all succeed, the probability of that outcome is $R^n$. The **success-run** argument asks for which values of $R$ that outcome would be unlikely: at confidence level $C$, the lower bound $R_L$ is the value at which $n$ successes in a row has probability $1 - C$,

$$R_L^{\,n} = 1 - C \quad\Longrightarrow\quad R_L = (1-C)^{1/n} .$$

Turned round, the number of failure-free trials needed to demonstrate $R$ at confidence $C$ is

$$n = \frac{\ln(1 - C)}{\ln R} .$$

For high reliabilities $\ln R \approx -(1-R)$, so $n \approx -\ln(1-C)/(1-R)$, and at 90 % confidence $n \approx 2.3/(1-R)$: demonstrating a failure probability of one in a hundred takes about 230 clean trials.

If the plan allows $r$ failures, the bound comes from the binomial distribution: the smallest $n$ for which observing $r$ or fewer failures has probability at most $1-C$ when the true reliability is $R$,

$$\sum_{i=0}^{r} \binom{n}{i} (1-R)^i R^{\,n-i} \le 1 - C .$$

Allowing one failure lengthens the test, but it means a single failure does not end the demonstration; plans are often written this way for that reason.

Figure 7.1 plots the zero-failure sample size against $R$ for three confidence levels.

![Figure 7.1](figures/out/fig_d4_07_1_success_run.png)

**Figure 7.1** — Number of failure-free trials needed to demonstrate a one-shot reliability at 60 %, 90 % and 95 % confidence.

*[Source: analytic, $n = \ln(1-C)/\ln R$; `figures/scripts/fig_d4_07_1_success_run.py`]*

### 7.2.2 χ² bounds for time-terminated tests

For a unit with a constant failure rate $\lambda$, the number of failures in a total test time $T_{\mathrm{tot}}$ (summed over all units, with failed units repaired or replaced) is Poisson with mean $\lambda T_{\mathrm{tot}}$. If $r$ failures are seen, the one-sided upper confidence bound on $\lambda$ at confidence $C$ is

$$\lambda_U = \frac{\chi^2_{C,\,2r+2}}{2\,T_{\mathrm{tot}}} ,$$

where $\chi^2_{C,\nu}$ is the $C$ quantile of the χ² distribution with $\nu$ degrees of freedom. The identity behind it is the link between the Poisson cumulative distribution and the χ² distribution; the zero-failure case shows it directly. With no failures, the bound is the rate at which seeing none has probability $1 - C$:

$$e^{-\lambda_U T_{\mathrm{tot}}} = 1 - C \quad\Longrightarrow\quad \lambda_U = \frac{-\ln(1-C)}{T_{\mathrm{tot}}} ,$$

and since $\chi^2_{C,2} = -2\ln(1-C)$ the two forms agree. The corresponding lower bound on the mean time between failures (MTBF) is $1/\lambda_U$.

The formula is the source of the most common misuse of test data in small-satellite proposals. A supplier who has run ten units for 1000 h each without a failure has $T_{\mathrm{tot}} = 10^4$ h. At 60 % confidence that demonstrates an MTBF of at least 10 914 h; at 90 % confidence, at least 4343 h. To demonstrate an MTBF of $10^6$ h with no failures takes $9.16 \times 10^5$ unit-hours at 60 % confidence and $2.30 \times 10^6$ at 90 %. A claim of "MTBF one million hours, demonstrated" on the strength of $10^4$ unit-hours is a prediction presented as a test result (Problem 7.7).

The same arithmetic applied to a mission-level requirement shows why such requirements are verified by analysis. A unit whose 3-year reliability must be 0.98 has $\lambda = -\ln 0.98 / 26\,298\ \mathrm{h} = 7.682 \times 10^{-7}$ per hour. A zero-failure demonstration at a modest 60 % confidence needs

$$T_{\mathrm{tot}} = \frac{-\ln(0.40)}{7.682 \times 10^{-7}} = 1.193 \times 10^6\ \mathrm{unit{-}hours} ,$$

about 45 units for three years each, and $2.632 \times 10^6$ unit-hours if one failure is to be allowed.

*[Source: standard results for Poisson and binomial sampling; values from `analysis/ch07_life_test.py`]*

## 7.3 Weibull analysis

When units are run until they fail, or until the test or the observation period ends, the result is life data: a list of times, each marked as a failure or a **suspension** (a unit removed or still running, also called a right-censored observation). Life data of this kind are what the CubeSat survival studies of Chapter 4 analyse, and what a project gets from its own engineering-model running hours. The Weibull distribution of Chapter 2,

$$F(t) = 1 - \exp\left[-\left(\frac{t}{\eta}\right)^{\beta}\right] ,$$

is the usual model, because its shape parameter $\beta$ covers falling hazard ($\beta < 1$, infant mortality), constant hazard ($\beta = 1$) and rising hazard ($\beta > 1$, wear-out) in one form. Two methods fit it.

### 7.3.1 Median ranks and probability plots

Taking logarithms twice turns the Weibull distribution function into a straight line,

$$\ln\left[-\ln\left(1 - F(t)\right)\right] = \beta \ln t - \beta \ln \eta ,$$

so a plot of $y = \ln[-\ln(1-F)]$ against $x = \ln t$ has slope $\beta$ and crosses $y = 0$ (where $F = 0.632$) at $t = \eta$. To place observed failures on the plot, each needs an estimate of $F$ at its time. For a complete sample of $n$ ordered failures, the usual estimate is Benard's approximation to the median rank of the $i$-th failure,

$$\hat F_i = \frac{i - 0.3}{n + 0.4} .$$

Suspensions are handled by adjusting the rank of each failure for the units that were removed before it. Johnson's method, used in most reliability software, computes for each failure an adjusted rank

$$i_{\mathrm{adj}} = i_{\mathrm{prev}} + \frac{n + 1 - i_{\mathrm{prev}}}{1 + n_{\mathrm{after}}} ,$$

where $i_{\mathrm{prev}}$ is the adjusted rank of the previous failure and $n_{\mathrm{after}}$ is the number of units (failed or suspended) at or beyond the present time in the ordered list. The adjusted rank replaces $i$ in Benard's formula. A straight line fitted by least squares to the points gives $\beta$ and $\eta$; this is **rank regression**. It is quick, it shows the data, and a curved plot warns at once that a single Weibull does not fit (a mixture of failure populations, for instance).

### 7.3.2 Maximum likelihood with censoring

Maximum likelihood estimation (MLE) chooses the parameters that make the observed data most probable. A failure at $t_i$ contributes the density $f(t_i)$; a suspension at $t_j$ contributes the probability of surviving that long, $R(t_j)$. With $\delta_i = 1$ for failures and 0 for suspensions, the Weibull log-likelihood is

$$\ln L(\beta,\eta) = \sum_i \delta_i \left[ \ln\frac{\beta}{\eta} + (\beta - 1)\ln\frac{t_i}{\eta} \right] - \sum_i \left(\frac{t_i}{\eta}\right)^{\beta} .$$

Setting $\partial \ln L / \partial \eta = 0$ gives $\eta$ in closed form for any $\beta$,

$$\hat\eta = \left( \frac{1}{r} \sum_i t_i^{\beta} \right)^{1/\beta}, \qquad r = \sum_i \delta_i ,$$

and substituting it into $\partial \ln L / \partial \beta = 0$ leaves one equation in $\beta$ alone,

$$\frac{\sum_i t_i^{\beta} \ln t_i}{\sum_i t_i^{\beta}} - \frac{1}{\beta} - \frac{1}{r}\sum_i \delta_i \ln t_i = 0 ,$$

which a bracketing root-finder solves reliably. MLE uses the suspensions properly, has known large-sample properties, and is the usual choice for censored data. Rank regression is often better with very few failures, where MLE is biased (in particular towards high $\beta$). A careful analyst runs both and investigates any disagreement.

### 7.3.3 Confidence on β and η

For large samples the MLE is approximately normal with covariance equal to the inverse of the observed information matrix, the matrix of second derivatives of $-\ln L$ at the estimate. Because $\beta$ and $\eta$ are positive and their distributions skewed, the interval is better computed on $\ln\beta$ and $\ln\eta$ and transformed back:

$$\beta_{L,U} = \hat\beta \exp\left(\mp z\, \sigma_{\ln\beta}\right) ,$$

with $z$ the normal quantile (1.645 for a two-sided 90 % interval) and $\sigma_{\ln\beta}$ from the inverse information matrix. The approximation is adequate for tens of failures and poor for a handful, where likelihood-ratio intervals or a Bayesian treatment should replace it.

## 7.4 EOSAT-1 and the CubeSat record: a Weibull fit to censored data

### 7.4.1 Inputs and method

The GSFC study of launched CubeSats fitted a Weibull distribution with $\beta = 0.54$ and $\eta = 200.25$ d to their times from launch to failure, with a goodness of fit $R^2 = 0.92$, and reported a Kaplan–Meier median life of 110 d [KAMINSKIY-GSFC-2015]. Chapter 2 used those parameters (NUMBERS.md H3: first-year survival 0.251, Weibull median 101.6 d). The raw data are not reproduced here, so the worked example tests the fitting machinery on synthetic data drawn from the published fit, with censoring like that of a real fleet study.

- **Data.** 120 lifetimes drawn from Weibull($\beta = 0.54$, $\eta = 200.25$ d) with a fixed seed. Each spacecraft is observed for a period drawn uniformly between 0 and 2500 days, standing for staggered launch dates and a fixed study end; if it has not failed by then, it is a suspension. The censoring scheme is this chapter's assumption.
- **Methods.** MLE with censoring (Section 7.3.2) and rank regression with Johnson-adjusted median ranks (Section 7.3.1), both in `analysis/ch07_life_test.py`.
- **Checks.** (1) On the uncensored lifetimes, the script's MLE is compared with `scipy.stats.weibull_min.fit` with the location fixed at zero. (2) The 90 % confidence intervals are checked for coverage of the seeded values. (3) The fit is repeated on 400 independent synthetic data sets to see how often the nominal 90 % interval on $\beta$ actually covers the true value.

### 7.4.2 Results

The synthetic fleet has 106 failures and 14 suspensions. Table 7.1 gives the fits.

**Table 7.1** — Weibull fits to 120 synthetic CubeSat lifetimes drawn from the GSFC fit (106 failures, 14 suspensions).

| Method | $\beta$ | $\eta$ (d) | 90 % interval on $\beta$ | 90 % interval on $\eta$ (d) |
|---|---|---|---|---|
| Seeded values (GSFC fit) | 0.54 | 200.25 | | |
| Maximum likelihood with censoring | 0.566 | 167.0 | [0.497, 0.644] | [125.2, 222.8] |
| Rank regression, Johnson ranks | 0.584 | 159.6 | | |

*[Source: `analysis/ch07_life_test.py` (seed 20261207)]*

Both seeded values lie inside the MLE intervals. On the uncensored lifetimes, the script's MLE and SciPy's both return $\beta = 0.5730$ and $\eta = 165.54$ d, so the implementation of the likelihood equations is correct. Over 400 repetitions the nominal 90 % interval on $\beta$ covered the true value in 88.0 % of cases, close to nominal, which is what the large-sample approximation should give with around a hundred failures. The derived quantities from the MLE fit, a first-year survival of 0.211 and a median of 87.4 d, differ from the population values (0.251 and 101.6 d) by amounts consistent with the width of the $\eta$ interval: a sample of 120 pins the shape well and the scale only to about ±30 %.

![Figure 7.2](figures/out/fig_d4_07_2_weibull_plot.png)

**Figure 7.2** — Weibull probability plot of the synthetic lifetimes with the MLE and rank-regression lines and the seeded GSFC line. The straight alignment over three decades of time is the signature of a single Weibull population with $\beta$ well below 1.

*[Source: synthetic data and fits from `analysis/ch07_life_test.py`; drawn by `figures/scripts/fig_d4_07_2_weibull_plot.py`]*

The exercise carries over to real data in two ways. The fitted shape is stable across methods and samples, and it is the shape, $\beta \approx 0.55$, that says the CubeSat fleet's hazard falls steeply with time in orbit: by Chapter 2's H3, the hazard at 30 days is 3.2 times the hazard at one year. And a real fleet study is not a random sample from one population. Langer and Bouwmeester found that a mixture of two Weibull populations fitted their 178-CubeSat data set better than a single one, and they looked separately at spacecraft that were dead on arrival [LANGER-BOUWMEESTER-2016]. On a probability plot a mixture shows as a bend, which is one reason to plot the data even when the numbers come from MLE.

## 7.5 Accelerated life testing

A mission lasts years and a test lasts weeks. Accelerated testing raises a stress (temperature, voltage, cycling rate) so that failure mechanisms advance faster, and uses a model to translate test time into mission time. For mechanisms governed by a thermally activated chemical rate (diffusion, corrosion, many semiconductor degradation processes) the model is the **Arrhenius** equation: the rate is proportional to $\exp(-E_a / k T)$, with activation energy $E_a$, Boltzmann's constant $k = 8.617 \times 10^{-5}$ eV/K and absolute temperature $T$. The ratio of rates at a test temperature $T_t$ and a use temperature $T_u$ is the **acceleration factor**

$$AF = \exp\left[ \frac{E_a}{k} \left( \frac{1}{T_u} - \frac{1}{T_t} \right) \right] .$$

One hour at $T_t$ is worth $AF$ hours at $T_u$, provided the mechanism is the same at both temperatures.

The factor is very sensitive to the activation energy. From 25 °C to 85 °C, $AF$ = 13.6 at 0.4 eV, 96.0 at 0.7 eV and 678.9 at 1.0 eV. At 0.7 eV, EOSAT-1's 26 298-hour design life corresponds to 274 h at 85 °C. A plan that assumes 0.7 eV for a mechanism whose real activation energy is 0.4 eV overstates the equivalent mission time by a factor of seven; the activation energy must come from the part's failure-mechanism data, and if it is not known the test demonstrates very little.

Every accelerated test rests on assumptions:

1. **One mechanism, or known mechanisms.** The acceleration factor applies to one mechanism. If the high stress introduces a mechanism that does not occur in use (a material phase change, outgassing, a solder reflow), the test produces failures that the mission never will; if the mission has a mechanism the stress does not accelerate, the test misses it.
2. **The stress accelerates the mechanism of interest.** Temperature does not accelerate mechanical wear in a reaction-wheel bearing in the Arrhenius sense (lubricant chemistry does, but the fatigue of the races depends on revolutions and load), nor does it reproduce radiation damage or thermal-cycling fatigue. Those need their own tests: run-in by revolutions, radiation testing (Chapter 11), thermal cycling with a cycling-fatigue model.
3. **The parts are from the flight population.** An accelerated test on a different lot, date code or package tells the project about that lot.

For EOSAT-1 the obvious candidate is a powered burn-in of the avionics at an elevated ambient temperature. The OBC's nominal temperature band is +10 to +20 °C (`tcs.yaml`, OBC heater comment). A burn-in at 50 °C ambient against a mid-band use temperature of 15 °C gives $AF$ = 21.2 at an assumed 0.7 eV, so 500 h of hot burn-in corresponds to about 10 600 h, some 14.5 months, of thermally driven ageing of the board's semiconductor parts. It corresponds to nothing at all for the solder joints' cycling fatigue, the connectors' fretting or the wheels' bearings, and the plan must say so.

*[Source: Arrhenius model, standard; temperatures from `tcs.yaml`; values from `analysis/ch07_life_test.py`]*

## 7.6 Burn-in, run-in and system-level functional test

**Burn-in** runs parts or assemblies under power, often hot, long enough for the weak members of the population (those with latent manufacturing defects) to fail on the ground. **Run-in** does the same for mechanisms, by operating them for a number of cycles or revolutions. **System-level functional test** operates the integrated spacecraft, in its flight configuration and software, through its modes and sequences. All three are defences against the falling-hazard branch of the bathtub curve, the part that the CubeSat Weibull fit says dominates early mission failures.

Their effect on a Weibull population with $\beta < 1$ follows from the conditional reliability. If a unit has already survived an equivalent age $a$, its probability of surviving a further interval $\tau$ is

$$R(\tau \mid a) = \frac{R(a + \tau)}{R(a)} = \exp\left[ -\left(\frac{a+\tau}{\eta}\right)^{\beta} + \left(\frac{a}{\eta}\right)^{\beta} \right] .$$

For $\beta < 1$ this rises with $a$: the population that survives a test is better than the one that entered it. For $\beta = 1$ it is independent of $a$, which is the memoryless property, and burn-in buys nothing. For $\beta > 1$ it falls with $a$, and burn-in consumes useful life.

The flight record gives reasons to think that functional test time matters for CubeSats. Langer and Bouwmeester's analysis of 178 CubeSats compared the statistical data with developers' beliefs about why their spacecraft failed and gave particular attention to spacecraft that never worked after deployment [LANGER-BOUWMEESTER-2016]. A later paper by Langer, Weisgerber, Bouwmeester and Hoehn proposed a Bayesian tool for estimating how much functional testing a CubeSat needs to reduce infant mortality [LANGER-ET-AL-2017]. The publicly available record of that paper is the repository abstract; this chapter does not draw on its method, and builds a simpler model of its own for the EOSAT-1 example.

## 7.7 EOSAT-1: how many hours on the flatsat

### 7.7.1 Model and inputs

The question is how many hours of powered system-level testing EOSAT-1 should accumulate before launch to raise its probability of surviving its first 30 days in orbit to a target. The model is the conditional Weibull reliability of Section 7.6 with three inputs and one assumption.

- **Population hazard.** The GSFC fleet fit, $\beta = 0.54$, $\eta = 200.25$ d [KAMINSKIY-GSFC-2015], taken as the hazard of a CubeSat of EOSAT-1's class with no special test programme. This is a strong assumption: the fleet includes spacecraft with very different test programmes, so the fit already contains some testing.
- **Window.** $\tau$ = 30 days after launch.
- **Equivalent age from test.** One hour of powered system test is credited as $k$ hours of orbit age, so $a = k\,t_{\mathrm{test}}$. The **test effectiveness** $k$ is the assumption. $k = 1$ would mean that a ground test hour exposes latent defects exactly as fast as an orbit hour, which is optimistic: the ground test lacks vacuum (unless in a thermal-vacuum chamber), radiation, the launch environment and the orbital thermal cycle, and it may not exercise every mode. The example uses $k$ = 1, 0.5 and 0.25.
- **Reference.** With no test credit, the model gives a first-month survival of 0.699.

For comparison, the constant-rate prediction of Chapter 3 gives a first-month survival of 0.9940 (from the 1-year value 0.930, H1). The gap between 0.994 and 0.699 is the infant mortality that the prediction does not model and that the test programme is meant to remove.

### 7.7.2 Results

Table 7.2 gives the first-month survival for three values of $k$.

**Table 7.2** — First-month survival of EOSAT-1 against hours of powered system test, for three test effectivenesses $k$ (conditional Weibull on the GSFC fit).

| Test hours | $k$ = 1.0 | $k$ = 0.5 | $k$ = 0.25 |
|---|---|---|---|
| 0 | 0.699 | 0.699 | 0.699 |
| 100 | 0.770 | 0.750 | 0.736 |
| 300 | 0.811 | 0.784 | 0.761 |
| 500 | 0.833 | 0.804 | 0.777 |
| 1000 | 0.864 | 0.833 | 0.804 |
| 2000 | 0.894 | 0.864 | 0.833 |

*[Source: `analysis/ch07_life_test.py`]*

The hours needed to reach a first-month survival of 0.90 are 2358 at $k$ = 1, 4716 at $k$ = 0.5 and 9431 at $k$ = 0.25; to reach 0.95 they are 12 583, 25 167 and 50 333 h. Because $a$ enters only as $k\,t_{\mathrm{test}}$, halving the effectiveness doubles the hours, which the table confirms. Figure 7.3 plots the curves.

![Figure 7.3](figures/out/fig_d4_07_3_test_hours.png)

**Figure 7.3** — First-month survival of EOSAT-1 against hours of powered system test, for test effectivenesses of 1, 0.5 and 0.25 (conditional Weibull on the GSFC fit).

*[Source: model and values from `analysis/ch07_life_test.py`; drawn by `figures/scripts/fig_d4_07_3_test_hours.py`]*

### 7.7.3 Sanity checks and interpretation

The limiting cases behave as they should. At zero test hours the result is the unconditional $R(30\ \mathrm{d}) = \exp[-(30/200.25)^{0.54}] = 0.699$. As test hours grow the gain per hour falls, because for $\beta < 1$ the hazard falls with age; the first 100 h at $k$ = 1 add 0.071 to the first-month survival, the step from 1000 to 2000 h adds 0.030. With $\beta = 1$ the curves would be flat. The first-year survival behaves the same way: from 0.251 with no test credit to 0.301 after 500 h at $k$ = 0.5.

The interpretation needs more care than the arithmetic. Several hundred hours of system test is achievable for a CubeSat team that plans for it from the start: 1000 h is 6.0 weeks of continuous running, or 25 weeks of eight-hour days five days a week, and the flatsat and the flight model can share it. On this model, 500 to 1000 h buys a first-month survival in the range 0.78 to 0.86 across the three effectivenesses, an improvement of 0.08 to 0.17 over no credited testing. Reaching 0.95 is not credible by test hours alone: tens of thousands of hours would be needed. The model says that the fleet's early hazard cannot be burned out by running the spacecraft longer, and that most of it must come from causes that hours of operation do not expose quickly: design errors that only the mission environment triggers, deployment failures, launch damage, and operational errors in the first days. Those are addressed by other parts of the product assurance programme, which is the argument of Chapters 5, 8, 13 and 14.

A recommendation for EOSAT-1 follows, and it is the kind of output a PA engineer should give a project manager: plan at least 500 h of powered system test on the flight model, of which a defined part is in thermal vacuum (raising $k$ for that part), run with the flight software in its flight configuration; log every anomaly as a nonconformance (Chapter 15); and do not claim more for the test hours than the conditional model with a stated $k$ supports. With $k$ = 0.5, 500 h moves the model's first-month survival from 0.699 to 0.804.

### 7.7.4 Deployment mechanisms: what a qualification campaign demonstrates

The C2O planning table gives EOSAT-1's S-band patch release a one-shot reliability of 0.98 and the solar-wing release 0.99 (X2). To demonstrate 0.98 at 90 % confidence with no failures takes 114 trials; with one failure allowed, 194. At 60 % confidence it takes 46. The wing figure of 0.99 needs 230 clean trials at 90 %.

A CubeSat project does not deploy its flight mechanisms a hundred times. If EOSAT-1's qualification campaign deploys the engineering-model release and its spare 20 times in total without a failure, it demonstrates $R \ge 0.891$ at 90 % confidence; 50 deployments would demonstrate 0.955. The 0.98 in the reliability block diagram is therefore a planning value supported by heritage and by the design's margins (the redundant burn-wire circuit, spring force against friction), and the 20-trial campaign is evidence that there is no gross design error. A PA engineer should say so in the reliability report, and should make sure the trials are representative: the flight restraint wire, the flight hinge type, the deployment after a thermal-vacuum soak at the cold qualification temperature, and the burn-wire current at the minimum bus voltage the PDM can deliver.

## Summary

- A zero-failure test of $n$ one-shot trials demonstrates $R_L = (1-C)^{1/n}$; demonstrating 0.98 at 90 % confidence takes 114 trials, so most one-shot reliabilities in a CubeSat RBD are planning values with test evidence against gross errors.
- For a constant rate, $\lambda_U = \chi^2_{C,2r+2}/(2T_{\mathrm{tot}})$. Ten units for 1000 h without failure demonstrate an MTBF of 4343 h at 90 % confidence, and a 3-year reliability of 0.98 would need $1.193 \times 10^6$ unit-hours at 60 %.
- Weibull analysis fits life data with suspensions by MLE or by Johnson-adjusted rank regression. On synthetic data from the GSFC fit, MLE recovers $\beta$ = 0.566 [0.497, 0.644] around the seeded 0.54, and agrees with SciPy on complete data.
- Arrhenius acceleration is exponential in the activation energy (AF from 13.6 to 678.9 between 0.4 and 1.0 eV for 25 to 85 °C) and applies only to the mechanisms the stress accelerates.
- On a conditional Weibull model of the CubeSat fleet hazard, 500 h of system test at half effectiveness raises EOSAT-1's first-month survival from 0.699 to 0.804; test hours alone cannot reach 0.95.

## Problems

**7.1** A constant-rate unit must have $R(3\,\mathrm{y}) \ge 0.98$. Compute the total unit-hours of a zero-failure demonstration test at 60 % confidence, and the test duration if 20 units are available.

**7.2** Six units fail at 16, 34, 53, 75, 93 and 120 h (complete data). Compute Benard's median ranks, plot the data on Weibull paper (or as $\ln[-\ln(1-F)]$ against $\ln t$), and estimate $\beta$ and $\eta$ by least squares.

**7.3** Compute the Arrhenius acceleration factor for an activation energy of 0.7 eV from 25 °C to 85 °C. How many hours at 85 °C correspond to EOSAT-1's 3-year design life?

**7.4** Explain why a test at 85 °C does not accelerate the wear-out of a reaction-wheel bearing in the way it accelerates a semiconductor degradation mechanism. Propose a test that does.

**7.5** Eight units are tested: failures at 150, 340, 560, 800 and 1130 h, and three units still running at 1500 h. Fit a Weibull distribution by MLE with censoring and by rank regression with Johnson's adjusted ranks. Is the hazard rising or falling?

**7.6** Plan the EOSAT-1 flatsat and flight-model burn-in: how many calendar weeks does 1000 h take at 24 h a day, seven days a week, and at 8 h a day, five days a week? Which parts of the test would you run in thermal vacuum, and why?

**7.7** A supplier's datasheet claims "MTBF 1 000 000 h, demonstrated" from 10 units each tested for 1000 h without failure. Compute the MTBF actually demonstrated at 60 % and 90 % confidence, and the unit-hours needed to support the claim at each confidence.

**7.8** How many failure-free deployments demonstrate a release reliability of 0.98 at 90 % confidence? How many if one failure is allowed? What reliability do 20 failure-free deployments demonstrate?

**7.9** Using the model of Section 7.7, compute the test hours needed for a first-month survival of 0.90 with $k$ = 0.5. Show that the hours scale as $1/k$ and explain why.

### Answers

**7.1** $\lambda = 7.682 \times 10^{-7}$/h; $T_{\mathrm{tot}} = 1.193 \times 10^6$ unit-hours; 59 637 h (6.8 years) with 20 units.

**7.2** Rank regression: $\beta$ = 1.427, $\eta$ = 76.3 h.

**7.3** $AF$ = 96.0; 274 h.

**7.4** Bearing wear depends on revolutions, load and lubricant state; temperature changes lubricant viscosity and chemistry but does not scale race fatigue by an Arrhenius factor. A run-in or life test by revolutions at flight speed and load, with lubricant condition monitored (current, friction torque, vibration), is the appropriate test.

**7.5** MLE: $\beta$ = 1.146, $\eta$ = 1444 h; rank regression: $\beta$ = 1.114, $\eta$ = 1319 h. $\beta > 1$: a slowly rising hazard.

**7.6** 6.0 weeks continuous; 25 weeks at 8 × 5. Thermal vacuum for the part that exercises the thermal cycle and the deployment sequence, which raises the test effectiveness $k$.

**7.7** 10 914 h at 60 %; 4343 h at 90 %. Needed: $9.16 \times 10^5$ unit-hours at 60 % and $2.30 \times 10^6$ at 90 %.

**7.8** 114; 194 with one failure; $R \ge 0.891$.

**7.9** 4716 h. The test enters only through the equivalent age $a = k\,t_{\mathrm{test}}$, so a target that needs age $a^*$ needs $t_{\mathrm{test}} = a^*/k$ (2358 h at $k$ = 1).

## References

1. Kaminskiy, M. (ARES Corporation, for NASA GSFC Code 371), *CubeSat Data Analysis*, November 2015. [KAMINSKIY-GSFC-2015] https://sma.nasa.gov/docs/default-source/News-Documents/cubesat-data-analysis.pdf?sfvrsn=0
2. Langer, M. & Bouwmeester, J., "Reliability of CubeSats — Statistical Data, Developers' Beliefs and the Way Forward", SSC16-X-2, 30th Annual AIAA/USU Conference on Small Satellites, 2016. [LANGER-BOUWMEESTER-2016] https://digitalcommons.usu.edu/smallsat/2016/TS10AdvTech2/4
3. Langer, M., Weisgerber, M., Bouwmeester, J. & Hoehn, A., "A reliability estimation tool for reducing infant mortality in Cubesat missions", 2017 IEEE Aerospace Conference, doi:10.1109/AERO.2017.7943598. [LANGER-ET-AL-2017] https://repository.tudelft.nl/record/uuid:3ff397f6-67f2-4dcd-bcfa-a75bd4966319
4. ECSS, *Space product assurance — Dependability*, ECSS-Q-ST-30C Rev.1, 15 February 2017. [ECSS-Q-ST-30C-R1] https://ecss.nl/standard/ecss-q-st-30c-rev-1-space-product-assurance-dependability-15-february-2017/
